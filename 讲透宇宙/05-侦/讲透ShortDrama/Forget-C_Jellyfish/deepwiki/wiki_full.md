# Page: Jellyfish AI Short Drama Studio — Overview

# Jellyfish AI Short Drama Studio — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/README.md
- backend/pyproject.toml
- backend/uv.lock
- docs/README.en.md
- docs/img/logo.svg
- docs/img/project.png
- front/.prettierrc
- front/GETTING_STARTED.md
- front/PROJECT_SUMMARY.md
- front/index.html
- front/logo.svg

</details>



Jellyfish is an end-to-end production platform designed for creating AI-generated short dramas, specifically optimized for vertical/micro-drama formats [README.md:1-13](). It streamlines the workflow from initial script ingestion to final video export, focusing on maintaining character and scene consistency across multiple AI-generated segments [docs/README.en.md:12-26]().

## Key Capabilities

The platform provides a suite of tools to manage the entire lifecycle of a digital production:

*   **Industrialized Workflow**: Automated transitions from raw scripts to structured storyboards and shot lists [README.md:21-26]().
*   **Consistency Management**: Utilizes global seeds, unified style enforcement, and a centralized asset library to prevent "character drift" [README.md:23-23]().
*   **Asset Reuse**: Dedicated systems for managing Actors, Scenes, Props, and Costumes across different chapters and projects [README.md:36-36]().
*   **Fine-Grained Control**: A visual storyboard editor allowing control over shot angles, camera movement, emotions, and lip-sync [README.md:33-35]().
*   **AI Orchestration**: Integration with multiple LLM and media generation providers (OpenAI, Claude, Tongyi, etc.) via a unified management interface [README.md:40-41]().

**Sources:** [README.md:1-42](), [docs/README.en.md:1-42]()

---

## High-Level Architecture

Jellyfish is built as a monorepo consisting of a high-performance Python backend and a modern React frontend.

### System Context Diagram
The following diagram illustrates how the core system components interact with external AI providers and the local development environment.

**System Context: Code to Service Mapping**
```mermaid
graph TD
    subgraph "Client Space"
        User["User Browser"]
        CLI["Developer CLI (pnpm/uv)"]
    end

    subgraph "Jellyfish Platform"
        FE["React Frontend (front/src/)"]
        BE["FastAPI Backend (backend/app/)"]
        DB[("SQLAlchemy / SQLite (jellyfish.db)")]
        S3["Object Storage (S3/Local)"]
    end

    subgraph "AI Provider Space"
        LLM["LLM Providers (OpenAI/Claude)"]
        Gen["Media Gen (Video/Image)"]
    end

    User -->|"HTTP/HTTPS"| FE
    FE -->|"OpenAPI Client (services/generated/)"| BE
    BE -->|"Async Engine"| DB
    BE -->|"Boto3"| S3
    BE -->|"LangChain / HTTPX"| LLM
    BE -->|"Async Tasks"| Gen
    CLI -->|"uv run uvicorn"| BE
    CLI -->|"pnpm run dev"| FE
```
**Sources:** [backend/README.md:4-11](), [front/PROJECT_SUMMARY.md:7-21](), [backend/pyproject.toml:7-23](), [backend/.env.example:11-46]()

---

## Core Subsystems

### Backend (FastAPI)
The backend serves as the orchestration layer, managing data persistence via **SQLAlchemy** and AI logic via **LangChain** [backend/README.md:8-11](). It provides a RESTful API structured around the `/api/v1` prefix [backend/.env.example:9-9]().
*   **Studio API**: Manages the relational data for projects, chapters, and shots.
*   **Film API**: Handles the heavy lifting of AI extraction and generation tasks [backend/README.md:101-109]().
*   **LLM & Task Management**: An asynchronous pipeline for polling status and managing model configurations.

### Frontend (React)
A **Vite**-powered React 18 application using **Ant Design** for UI components and **Tailwind CSS** for styling [front/PROJECT_SUMMARY.md:7-21](). It uses a generated OpenAPI client to ensure type-safe communication with the backend [front/GETTING_STARTED.md:84-97]().

### AI Skill Pipeline
The "Skills" system translates natural language scripts into structured film data. This involves two primary processes:
1.  **Entity Extraction**: Identifying characters, props, and scenes from text [backend/README.md:106-106]().
2.  **Shotlist Generation**: Converting narrative descriptions into technical camera instructions [backend/README.md:107-107]().

**Subsystem Interaction: Script to Video Pipeline**
```mermaid
sequenceDiagram
    participant UI as "React ChapterStudio"
    participant API as "FastAPI routes/film.py"
    participant SK as "SkillRegistry / Agent"
    participant TM as "TaskManager"
    participant LLM as "LLM (GPT-4o/etc)"

    UI->>API: POST /extract/shotlist (script_text)
    API->>SK: invoke(FilmShotlistStoryboarder)
    SK->>LLM: PromptTemplate + script
    LLM-->>SK: JSON Shotlist
    SK-->>API: FilmShotlistResult
    API-->>UI: Structured Shots

    UI->>API: POST /generate/video (shot_id)
    API->>TM: submit_task(VideoGenTask)
    TM-->>API: task_id
    API-->>UI: 202 Accepted (task_id)
    
    loop Polling
        UI->>API: GET /tasks/{task_id}
        API->>TM: get_status()
        TM-->>UI: Status (Pending/Success)
    end
```
**Sources:** [backend/README.md:101-109](), [backend/app/api/v1/routes/](), [backend/pyproject.toml:10-12]()

---

## Child Pages

For detailed technical information on specific areas of the codebase, please refer to the following sections:

*   **[Getting Started](#1.1)**: Step-by-step setup guide for the monorepo, including `uv` for backend and `pnpm` for frontend.
*   **[Repository Structure](#1.2)**: A breakdown of the file organization, including the `backend/`, `front/`, and `docs/` directories.

**Sources:** [backend/README.md:39-90](), [front/GETTING_STARTED.md:1-20](), [backend/README.md:13-37]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/.env.example
- backend/README.md
- backend/app/config.py
- backend/app/core/db.py
- backend/app/core/storage.py
- backend/app/schemas/studio/files.py
- backend/init_db.py
- backend/init_storage.py
- backend/pyproject.toml
- backend/uv.lock
- docs/README.en.md
- front/.env.example
- front/.prettierrc
- front/GETTING_STARTED.md
- front/PROJECT_SUMMARY.md
- front/index.html
- front/logo.svg
- front/src/main.tsx
- front/src/pages/aiStudio/project/ProjectLobby.tsx
- front/src/services/http.ts
- front/src/services/openapi.ts
- front/src/vite-env.d.ts

</details>



This page provides a comprehensive guide to setting up the Jellyfish AI Short Drama Studio development environment. Jellyfish is a full-stack application consisting of a **FastAPI** backend and a **React** frontend.

## System Architecture Overview

The following diagram illustrates the high-level data flow and the primary code entities involved during the initialization and startup phase.

**System Initialization Flow**
```mermaid
graph TD
    subgraph "Backend Space (Python/uv)"
        A["init_db.py"] -- "calls" --> B["app.core.db.init_db()"]
        B -- "imports" --> C["app.models.*"]
        C -- "registers" --> D["SQLAlchemy Base"]
        D -- "syncs schema" --> E[(".jellyfish.db (SQLite)")]
        
        F["init_storage.py"] -- "calls" --> G["app.core.storage.init_storage()"]
        G -- "uses" --> H["boto3.client('s3')"]
        H -- "provisions" --> I["S3 Bucket"]
        
        J["uvicorn"] -- "runs" --> K["app.main:app"]
    end

    subgraph "Frontend Space (Node/pnpm)"
        L["pnpm openapi:update"] -- "fetches" --> M["/openapi.json"]
        M -- "generates" --> N["front/src/services/generated/"]
        O["Vite Dev Server"] -- "serves" --> P["App.tsx"]
        P -- "configures" --> Q["initOpenAPI()"]
    end

    K -- "provides spec" --> L
    Q -- "targets" --> K
```
Sources: `backend/init_db.py`, `backend/app/core/db.py`, `backend/init_storage.py`, `backend/app/core/storage.py`, `docs/README.en.md`

---

## Backend Setup (Python)

The backend uses `uv` for lightning-fast dependency management and virtual environments.

### 1. Prerequisites
Install `uv` if you haven't already:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
[backend/README.md:41-45]()

### 2. Dependency Installation
Navigate to the `backend` directory and sync the environment:
```bash
cd backend
uv sync
```
[backend/README.md:49-52]()

### 3. Environment Configuration
Copy the template and adjust your settings:
```bash
cp .env.example .env
```
[backend/README.md:56-59]()

**Key Configuration Variables:**
| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `DATABASE_URL` | SQLAlchemy connection string | `sqlite+aiosqlite:///./jellyfish.db` |
| `OPENAI_API_KEY` | Required for AI extraction skills | `sk-xxxx` |
| `S3_BUCKET_NAME` | Bucket for storing assets | `jellyfish-assets` |
| `IMAGE_API_PROVIDER` | Provider for image generation | `openai` |

Sources: `backend/app/config.py:6-59()`, `backend/.env.example:1-47()`

### 4. Database Initialization
Jellyfish uses **SQLAlchemy** with an asynchronous driver. By default, it uses SQLite via `aiosqlite`.

To create the 27+ business tables defined in `app.models`:
```bash
uv run python init_db.py
```
[backend/README.md:82-86]()

This script calls `init_db()` in `app/core/db.py`, which imports all models to register them with `Base.metadata` before calling `create_all`.
[backend/app/core/db.py:34-44]()

### 5. Object Storage Setup
Jellyfish abstracts storage via an S3-compatible interface in `app/core/storage.py`. To ensure your bucket exists:
```bash
uv run python init_storage.py
```
[backend/init_storage.py:6-13]()

### 6. Running the Server
Start the FastAPI application with Uvicorn:
```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
[backend/README.md:92-94]()

---

## Frontend Setup (React)

The frontend is a React 18 application built with Vite and managed by `pnpm`.

### 1. Dependency Installation
```bash
cd front
pnpm install
```

### 2. OpenAPI Code Generation
Jellyfish uses a schema-first approach for API communication. The frontend services and TypeScript types are generated directly from the backend's OpenAPI specification.

**Requirement:** The backend server must be running at `http://127.0.0.1:8000`.

Run the following to update the generated client:
```bash
pnpm run openapi:update
```
[docs/README.en.md:65-70]()

This process:
1. Fetches `openapi.json` from the backend.
2. Updates `front/src/services/generated/` with fresh API clients like `StudioProjectsService`.
[docs/README.en.md:74-75](), [front/src/pages/aiStudio/project/ProjectLobby.tsx:31-32]()

### 3. Running the Dev Server
```bash
pnpm run dev
```

The application will be available at `http://localhost:7788` (default configured in `backend/app/config.py` for CORS).
[backend/app/config.py:25-30]()

---

## Environment Variable Mapping

The following diagram bridges the "Natural Language" configuration concepts to the specific `Settings` class entities and `.env` keys.

**Configuration Entity Mapping**
```mermaid
classDiagram
    class Settings {
        +app_name: str
        +database_url: str
        +api_v1_prefix: str
        +openai_api_key: str
        +s3_bucket_name: str
        +image_api_provider: str
    }
    
    note for Settings "Mapped from .env keys"
    
    Settings --|> ".env : APP_NAME"
    Settings --|> ".env : DATABASE_URL"
    Settings --|> ".env : OPENAI_API_KEY"
    Settings --|> ".env : S3_BUCKET_NAME"
    Settings --|> ".env : IMAGE_API_PROVIDER"
```
Sources: `backend/app/config.py:15-56()`, `backend/.env.example:5-42()`

## Verification Steps

1. **Health Check**: Visit `http://localhost:8000/health`.
2. **API Docs**: Visit `http://localhost:8000/docs` to see the Swagger UI.
3. **Frontend Mocking**: If the backend is not ready, set `VITE_USE_MOCK=true` in the frontend `.env` to use the **MSW (Mock Service Worker)** layer.
[front/src/pages/aiStudio/project/ProjectLobby.tsx:56-57]()

Sources: `backend/README.md:96-99()`, `front/src/pages/aiStudio/project/ProjectLobby.tsx:98-100()`

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/.python-version
- backend/README.md
- backend/app/__init__.py
- backend/app/api/__init__.py
- backend/app/api/v1/routes/__init__.py
- backend/app/chains/__init__.py
- backend/pyproject.toml
- backend/pyrightconfig.json
- backend/uv.lock
- pyrightconfig.json

</details>



This page describes the monorepo layout of the Jellyfish AI Short Drama Studio. The repository is organized to separate the FastAPI backend, the React frontend, and shared documentation or assets.

## Top-Level Organization

The repository follows a clear separation of concerns between the API services, the user interface, and the AI skill definitions.

| Directory | Description | Key Technologies |
| :--- | :--- | :--- |
| `backend/` | The core API service handling business logic, database ORM, and AI agent orchestration. | FastAPI, SQLAlchemy, LangChain, uv |
| `front/` | The web-based studio interface for creators. | React 18, TypeScript, Vite, Tailwind |
| `skills/` | Documentation and specifications for AI capabilities (Entity extraction, shotlisting). | Markdown |
| `docs/` | System-level documentation and architectural diagrams. | Markdown, Mermaid |

### Root Configuration Files
*   `pyrightconfig.json`: Configures the Pyright static type checker for the monorepo, specifically pointing to the `backend` directory and its virtual environment [pyrightconfig.json:1-9]().
*   `.python-version`: Specifies the required Python version (3.12) for the project [backend/.python-version:1-1]().

---

## Backend Structure (`backend/`)

The backend is a FastAPI application managed by `uv`. It uses a modular architecture where routes, models, and services are decoupled.

### Directory Layout
```text
backend/
├── app/                    # Main application package
│   ├── api/v1/routes/      # Endpoint definitions (Studio, Film, LLM)
│   ├── core/               # Core utilities (DB engine, Storage, Config)
│   ├── models/             # SQLAlchemy ORM models
│   ├── schemas/            # Pydantic request/response models
│   ├── services/           # Complex business logic
│   └── chains/             # LangChain/LangGraph AI workflows
├── tests/                  # Pytest suite (Unit & Integration)
├── pyproject.toml          # Dependency management (uv)
└── .env.example            # Environment variable template
```

### Key Components
*   **Entry Point**: `app/main.py` initializes the FastAPI application and includes routers from `app/api/v1/routes/` [backend/README.md:21-27]().
*   **Database Layer**: `app/core/db.py` manages the SQLAlchemy engine. Models in `app/models/` define the schema for 27 business tables [backend/README.md:29-30, 88-88]().
*   **AI Logic**: `app/chains/` contains `PromptTemplates` and `StateGraph` definitions for AI-driven tasks like script analysis [backend/README.md:33-33, 156-157]().
*   **Configuration**: `app/config.py` uses `pydantic-settings` to load variables from `.env` [backend/README.md:22-22]().

### Backend Dependency Flow
The following diagram illustrates how a request flows through the backend entities.

**Request Processing Flow**
```mermaid
graph TD
    subgraph "FastAPI Layer"
        R["api/v1/routes/"] --> D["dependencies.py"]
    end

    subgraph "Logic Layer"
        D --> S["services/"]
        S --> C["chains/ (AI Agents)"]
    end

    subgraph "Data Layer"
        S --> M["models/ (ORM)"]
        M --> DB[("SQLAlchemy Engine (db.py)")]
    end

    subgraph "External"
        C --> LLM["LLM Provider (OpenAI/Volcengine)"]
        S --> S3["Object Storage (S3)"]
    end
```
Sources: [backend/README.md:19-37](), [backend/app/api/v1/routes/__init__.py:1-1](), [backend/app/chains/__init__.py:1-12]()

---

## Frontend Structure (`front/`)

The frontend is a modern React application that communicates with the backend via an OpenAPI-generated client.

### Directory Layout
```text
front/
├── src/
│   ├── components/         # Shared UI components
│   ├── modules/            # Major feature areas (Studio, Assets, Editor)
│   ├── services/           # API client and polling helpers
│   ├── store/              # State management
│   └── mocks/              # MSW (Mock Service Worker) handlers
├── public/                 # Static assets and MSW worker
└── package.json            # Node.js dependencies
```

### Key Components
*   **Module-Based UI**: Features like the "Chapter Studio" or "Asset Manager" are encapsulated within `src/modules/` to maintain scalability.
*   **Generated Client**: The frontend does not write raw `fetch` calls; it uses a service layer generated from the backend's OpenAPI schema [backend/README.md:96-96]().
*   **Mocking**: For development without a running backend, `src/mocks/` provides MSW handlers that simulate API responses [backend/README.md:125-125]().

---

## AI Skills & Prompting (`skills/`)

The `skills/` directory serves as the source of truth for AI capabilities. While the code implementation lives in `backend/app/chains/`, the logic and prompt engineering are documented here.

### Skill Categories
1.  **Extraction Skills**: Logic for turning raw script text into structured entities (Characters, Scenes) and shotlists.
2.  **Generation Agents**: Logic for prompt engineering for Image (Stable Diffusion/Flux) and Video (Sora/Kling) generation.

---

## Tooling & Configuration

The repository utilizes modern tooling to ensure developer productivity and type safety.

### Backend Tooling (`uv`)
The project uses `uv` for lightning-fast dependency resolution and virtual environment management [backend/pyproject.toml:1-23]().
*   **Syncing**: `uv sync` ensures the `.venv` matches the `uv.lock` file [backend/README.md:115-115]().
*   **Execution**: `uv run` is used to execute scripts like `init_db.py` or start the server via `uvicorn` [backend/README.md:85-85, 93-93]().

### Environment Management
Configuration is handled via `.env` files. A template is provided in `backend/.env.example` covering:
*   **Database**: `DATABASE_URL` (supports SQLite, MySQL, PostgreSQL) [backend/.env.example:12-16]().
*   **LLM Providers**: API keys and base URLs for OpenAI-compatible services [backend/.env.example:22-24]().
*   **Storage**: S3-compatible credentials for asset hosting [backend/.env.example:38-42]().

### Testing Architecture
The `backend/tests/` directory contains:
*   **Mock Tests**: Fast tests that simulate AI agents to verify logic without API costs [backend/README.md:124-124]().
*   **Integration Tests**: Tests marked with `@pytest.mark.integration` that hit real LLM endpoints [backend/pyproject.toml:49-51]().

**Testing Entity Association**
```mermaid
graph LR
    subgraph "Code Entity Space"
        T1["test_skills_runtime_runners.py"]
        T2["test_skills_integration.py"]
        A1["app.chains.agents"]
        R1["app.api.v1.routes"]
    end

    subgraph "Natural Language Space"
        S1["Unit Testing"]
        S2["Integration Testing"]
        S3["Mocking"]
    end

    T1 -- "verifies" --> A1
    T2 -- "verifies" --> R1
    S1 -- "implemented by" --> T1
    S2 -- "implemented by" --> T2
    S3 -- "used in" --> T1
```
Sources: [backend/README.md:120-152](), [backend/pyproject.toml:48-51]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/v1/__init__.py
- backend/app/config.py
- backend/app/core/storage.py
- backend/app/dependencies.py
- backend/app/main.py
- backend/app/schemas/studio/files.py
- backend/init_storage.py

</details>



The Jellyfish backend is a high-performance, asynchronous **FastAPI** application designed to handle complex film production workflows, AI-driven entity extraction, and multi-modal asset generation. It serves as the orchestration layer between the React frontend, the relational database, and various AI model providers.

### Application Lifecycle & Configuration

The application lifecycle is managed via a FastAPI `lifespan` context manager [backend/app/main.py:54-60](). Configuration is strictly driven by environment variables using `pydantic-settings`, allowing for seamless transitions between local development and production environments [backend/app/config.py:6-59]().

Key configuration areas include:
- **Database**: Async SQLite/PostgreSQL support via `database_url` [backend/app/config.py:22]().
- **CORS**: Configurable origins for frontend communication [backend/app/config.py:25-30]().
- **AI Providers**: API keys and base URLs for LLM, Image, and Video generation [backend/app/config.py:33-45]().
- **Storage**: S3-compatible credentials for object storage [backend/app/config.py:48-56]().

### Routing Structure

The API is versioned under `/api/v1` and organized into functional domains. The `APIRouter` in `backend/app/api/v1/__init__.py` aggregates these modules into a single tree [backend/app/api/v1/__init__.py:7-12]().

| Prefix | Subsystem | Description |
| :--- | :--- | :--- |
| `/studio` | **Studio API** | Project management, chapter editing, shotlists, and asset CRUD. |
| `/film` | **Film API** | AI-powered extraction (entities, shots) and generation tasks. |
| `/llm` | **LLM API** | Management of model providers, configurations, and settings. |
| `/health` | **Health** | Basic system status check [backend/app/main.py:88-92](). |

### System Entry Point & Middleware

The `FastAPI` instance is initialized in `backend/app/main.py` [backend/app/main.py:63-69](). It incorporates standard middleware for CORS and specialized exception handlers to ensure a consistent API response format.

**Error Handling Strategy**:
The backend implements a unified response schema: `{ "code": int, "message": str, "data": null | object }` [backend/app/main.py:42]().
- `validation_exception_handler`: Catches Pydantic 422 errors and flattens them into readable messages [backend/app/main.py:46-51]().
- `http_exception_handler`: Handles standard `HTTPException` and unexpected 500 errors [backend/app/main.py:32-43]().

### Architecture Overview

The following diagram illustrates the flow from a request through the FastAPI routing layer into the core business logic and infrastructure.

**Request Flow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Frontend/Client)"
        "UserRequest" --> "API_Endpoint"
    end

    subgraph "Code Entity Space (FastAPI Backend)"
        "API_Endpoint" --> "router[APIRouter]"
        "router[APIRouter]" --> "deps[dependencies.py]"
        
        subgraph "Logic & Storage"
            "deps[dependencies.py]" -- "get_db()" --> "Session[AsyncSession]"
            "deps[dependencies.py]" -- "get_llm()" --> "LLM[ChatOpenAI]"
            "Session[AsyncSession]" --> "DB[(jellyfish.db)]"
        end

        subgraph "Subsystems"
            "router[APIRouter]" -- "/studio" --> "StudioAPI"
            "router[APIRouter]" -- "/film" --> "FilmAPI"
            "router[APIRouter]" -- "/llm" --> "LLM_Mgmt"
        end
    end

    "StudioAPI" --> "Storage[core/storage.py]"
    "Storage[core/storage.py]" --> "S3[S3/MinIO Bucket]"
```
Sources: [backend/app/main.py:63-84](), [backend/app/api/v1/__init__.py:1-13](), [backend/app/dependencies.py:13-47](), [backend/app/core/storage.py:34-46]()

---

### Major Subsystems

#### 1. Data Models & Database Layer
Uses **SQLAlchemy 2.0** with `aiosqlite` for asynchronous database operations. The schema covers the hierarchical project structure (Project → Chapter → Shot) and the management of AI providers.
*For details, see [Data Models & Database Layer](#2.1).*

#### 2. Studio API
Handles the core "Studio" logic: managing scripts, characters, scenes, and the storyboard. It provides the relational integrity required to link assets (like a character image) to specific shots.
*For details, see [Studio API Routes](#2.2).*

#### 3. Film API & AI Generation
The "Intelligence" hub. It manages synchronous LLM extraction tasks and asynchronous generation tasks (Image/Video). It utilizes a `TaskManager` to track long-running AI jobs.
*For details, see [Film API Routes & AI Generation](#2.3).*

#### 4. LLM Provider Management
Allows dynamic configuration of LLM providers (OpenAI, DeepSeek, etc.) and specific models. It enforces a "singleton" configuration for default models used across the platform.
*For details, see [LLM Provider & Model Management API](#2.4).*

#### 5. Object Storage (S3)
A thin abstraction layer over `boto3` that uses `anyio.to_thread` to prevent blocking the FastAPI event loop during file I/O [backend/app/core/storage.py:113-144](). It manages file uploads, downloads, and metadata for all project assets.
*For details, see [Object Storage & File Management](#2.5).*

### Infrastructure Mapping

This diagram maps the primary code components to their infrastructure roles.

**System Component Map**
```mermaid
graph LR
    subgraph "Infrastructure"
        "SQLAlchemy_Base[Base]" --- "SQLite_DB[jellyfish.db]"
        "S3_Client[boto3.client]" --- "Object_Store[S3_Bucket]"
    end

    subgraph "Core Components"
        "get_db[get_db]" --> "SQLAlchemy_Base[Base]"
        "upload_file[upload_file]" --> "S3_Client[boto3.client]"
        "get_llm[get_llm]" --> "LangChain[langchain_openai]"
    end

    subgraph "API Routes"
        "studio_router[studio.router]"
        "film_router[film.router]"
        "llm_router[llm.router]"
    end

    "studio_router[studio.router]" --> "get_db[get_db]"
    "film_router[film.router]" --> "get_llm[get_llm]"
    "film_router[film.router]" --> "upload_file[upload_file]"
```
Sources: [backend/app/dependencies.py:13-24](), [backend/app/core/storage.py:113-127](), [backend/app/api/v1/routes/studio.py](), [backend/app/api/v1/routes/film.py]()

---

# Page: Data Models & Database Layer

# Data Models & Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/app/api/v1/routes/film/task_status.py
- backend/app/api/v1/routes/studio/files.py
- backend/app/core/db.py
- backend/app/models/__init__.py
- backend/app/models/llm.py
- backend/app/models/studio.py
- backend/app/models/task_links.py
- backend/app/schemas/studio/__init__.py
- backend/app/schemas/studio/assets.py
- backend/app/schemas/studio/projects.py
- backend/init_db.py

</details>



This page details the Jellyfish database architecture, covering the SQLAlchemy ORM models, the asynchronous engine configuration, and the hierarchical data structure used to manage short drama production.

## Database Infrastructure

Jellyfish uses **SQLAlchemy 2.0** with an asynchronous driver (typically `aiosqlite` for local development or `asyncpg` for production) to handle database operations.

### Engine and Session Management
The core database configuration is managed in `backend/app/core/db.py`.
- **Async Engine**: Created using `create_async_engine` with `future=True` [backend/app/core/db.py:13-17]().
- **Session Factory**: `async_session_maker` provides `AsyncSession` instances. It is configured with `expire_on_commit=False` to allow accessing object attributes after a session is committed [backend/app/core/db.py:19-25]().
- **Dependency Injection**: FastAPI endpoints obtain database access via the `get_db` dependency, which yields a session from the maker.

### Schema Initialization
Schema creation is handled through `init_db()`. This function imports all models to ensure they are registered with the `Base.metadata` before calling `conn.run_sync(Base.metadata.create_all)` [backend/app/core/db.py:34-43](). A standalone script `backend/init_db.py` is provided for manual initialization [backend/init_db.py:1-15]().

**Sources:**
- [backend/app/core/db.py:1-49]()
- [backend/init_db.py:1-15]()

---

## Core Data Model Hierarchy

The Jellyfish "Studio" domain follows a strict hierarchical structure: **Project → Chapter → Shot**.

### 1. Project Layer
The `Project` model represents a single short drama series. It stores global metadata such as `style` (e.g., Sci-Fi, Urban Comedy) and `visual_style` (Live Action vs. Anime) [backend/app/models/studio.py:180-202]().
- **Aggregated Stats**: A `stats` JSON field stores summary data (e.g., total shot counts) to avoid expensive joins during lobby rendering [backend/app/models/studio.py:202]().

### 2. Chapter Layer
A `Chapter` belongs to a `Project`. It contains the narrative content, including `raw_text` (the original script) and `condensed_text` [backend/app/models/studio.py:242-263]().
- **Constraints**: A unique constraint on `project_id` and `index` ensures sequential chapter numbering within a project [backend/app/models/studio.py:245-247]().

### 3. Shot Layer
The `Shot` model represents an individual storyboard frame. It contains technical cinematography data:
- **Cinematography**: Fields for `shot_type` (ECU, MCU, etc.), `camera_angle`, and `camera_movement` [backend/app/models/studio.py:284-300]().
- **Content**: Links to `ShotDetail` for visual descriptions and `ShotDialogLine` for spoken dialogue [backend/app/models/studio.py:313-324]().

### Domain Entity Relationship
The following diagram bridges the Natural Language concepts to the Code Entity space.

**Diagram: Studio Domain Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Project["Drama Series"]
        NL_Chapter["Episode / Script"]
        NL_Shot["Storyboard Frame"]
        NL_Asset["Characters & Props"]
    end

    subgraph "Code Entity Space (app.models.studio)"
        Project["class Project"]
        Chapter["class Chapter"]
        Shot["class Shot"]
        Asset["class Actor / class Prop"]
    end

    NL_Project --- Project
    NL_Chapter --- Chapter
    NL_Shot --- Shot
    NL_Asset --- Asset

    Project -- "1:N" --> Chapter
    Chapter -- "1:N" --> Shot
    Project -- "1:N" --> Asset
```
**Sources:**
- [backend/app/models/studio.py:180-324]()

---

## AI & LLM Configuration Models

Jellyfish manages LLM providers and models dynamically through the database rather than static config files.

### Providers and Models
- **Provider**: Stores API credentials (`api_key`, `api_secret`) and `base_url` for services like OpenAI or Volcengine [backend/app/models/llm.py:54-75]().
- **Model**: Specific model instances (e.g., "gpt-4o", "stable-diffusion-xl"). Each model is categorized as `text`, `image`, or `video` [backend/app/models/llm.py:89-107]().
- **Params**: A `params` JSON field stores model-specific hyperparameters like temperature or top_p [backend/app/models/llm.py:104]().

### Global Settings (Singleton)
The `ModelSettings` table uses a singleton pattern (typically only row `id=1` is used) to define the system-wide default models for each category [backend/app/models/llm.py:116-151]().

**Sources:**
- [backend/app/models/llm.py:1-151]()

---

## Task Management & Linking

The system separates the execution of AI tasks from the business entities that requested them using a "Link" pattern.

### Generation Tasks
The `GenerationTask` model (defined in `task.py`) tracks the lifecycle of an asynchronous AI request (status, progress, result) [backend/app/models/task.py]().

### Task Links
The `GenerationTaskLink` model connects a `GenerationTask` to a specific business entity (e.g., a `Prop` or a `Shot`) [backend/app/models/task_links.py:28-35]().
- **Resource/Relation Type**: Uses strings like `resource_type="image"` and `relation_type="prop"` to identify what was generated and for whom [backend/app/models/task_links.py:51-62]().
- **Status**: Tracks if a generated result has been `accepted`, `rejected`, or is still `todo` [backend/app/models/task_links.py:75-80]().

**Diagram: Task-to-Entity Binding**
```mermaid
graph LR
    subgraph "Task Execution Space"
        GT["GenerationTask"]
    end

    subgraph "Binding Layer"
        GTL["GenerationTaskLink"]
    end

    subgraph "Studio Entity Space"
        Prop["Prop Entity"]
        Shot["Shot Entity"]
        Scene["Scene Entity"]
    end

    GT -- "task_id" --- GTL
    GTL -- "relation_entity_id" --- Prop
    GTL -- "relation_entity_id" --- Shot
    GTL -- "relation_entity_id" --- Scene

    note right of GTL
        status: accepted | todo | rejected
        resource_type: image | video | text
    end
```
**Sources:**
- [backend/app/models/task_links.py:1-107]()
- [backend/app/api/v1/routes/film/task_status.py:103-144]()

---

## Assets and File Management

Assets are categorized into four primary types: **ActorImage**, **Scene**, **Prop**, and **Costume**.

### Asset Data Structure
Each asset type has a primary record and a related "Image" table (e.g., `ActorImage` and `ActorImageImage`) to support multiple view angles (Front, Back, Side) and quality levels (Low, High) [backend/app/models/studio.py:8-13]().

### File Storage Integration
The `FileItem` model acts as the metadata layer for physical files stored in S3-compatible storage.
- **Storage Key**: `storage_key` points to the actual path in the object store [backend/app/models/studio.py:753]().
- **Relationship**: Business entities (like `ShotFrameImage` or `PropImage`) reference `FileItem.id` via a foreign key [backend/app/models/studio.py:515]().

**Sources:**
- [backend/app/models/studio.py:1-16]()
- [backend/app/api/v1/routes/studio/files.py:75-144]()
- [backend/app/schemas/studio/assets.py:49-57]()

---

# Page: Studio API Routes

# Studio API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/utils.py
- backend/app/api/v1/routes/studio/__init__.py
- backend/app/api/v1/routes/studio/assets.py
- backend/app/api/v1/routes/studio/cast.py
- backend/app/api/v1/routes/studio/chapters.py
- backend/app/api/v1/routes/studio/files.py
- backend/app/api/v1/routes/studio/projects.py
- backend/app/api/v1/routes/studio/prompts.py
- backend/app/api/v1/routes/studio/shots.py
- backend/app/api/v1/routes/studio/timeline.py
- backend/app/schemas/studio/__init__.py
- backend/app/schemas/studio/assets.py
- backend/app/schemas/studio/cast.py
- backend/app/schemas/studio/projects.py
- backend/app/schemas/studio/shots.py
- front/src/pages/aiStudio/prompts/PromptTemplateManager.tsx

</details>



The Studio API constitutes the core CRUD and orchestration layer for the Jellyfish drama production workflow. It provides endpoints for managing the hierarchical project structure, asset libraries, prompt templates, and the production timeline. All routes are prefixed with `/api/v1/studio/` and are aggregated in `backend/app/api/v1/routes/studio/__init__.py`.

## Overview of Studio Resources

The Studio API manages a deeply nested relational model centered around the production of short dramas.

### Core Entity Hierarchy
1.  **Project**: The top-level container for a drama series.
2.  **Chapter**: Individual episodes within a project.
3.  **Shot**: Discrete camera takes within a chapter.
4.  **ShotDetail**: Extended metadata for a shot (camera angles, movement, prompts).

### Supporting Resources
*   **Cast**: Actors (real-world performers) and Characters (in-story personas).
*   **Assets**: Scenes (locations), Props (objects), and Costumes (clothing).
*   **Files**: Binary storage management for images and videos.
*   **Prompts**: Versioned templates used for AI generation.

### Entity Relationship Mapping
The following diagram maps the Natural Language concepts to the specific SQLAlchemy models and API route modules.

"Studio Entity Space to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Project_NL["Project"]
        Chapter_NL["Chapter / Episode"]
        Shot_NL["Shot / Storyboard"]
        Asset_NL["Assets (Scene/Prop)"]
        Cast_NL["Cast (Actor/Character)"]
    end

    subgraph "Code Entity Space (Models & Routes)"
        M_Project["Model: Project<br/>Route: studio/projects.py"]
        M_Chapter["Model: Chapter<br/>Route: studio/chapters.py"]
        M_Shot["Model: Shot & ShotDetail<br/>Route: studio/shots.py"]
        M_Asset["Models: Scene, Prop, Costume<br/>Route: studio/assets.py"]
        M_Cast["Models: Actor, Character<br/>Route: studio/cast.py"]
    end

    Project_NL --> M_Project
    Chapter_NL --> M_Chapter
    Shot_NL --> M_Shot
    Asset_NL --> M_Asset
    Cast_NL --> M_Cast

    M_Project -- "1:N" --> M_Chapter
    M_Chapter -- "1:N" --> M_Shot
    M_Shot -- "1:1" --> M_ShotDetail["Model: ShotDetail"]
```
Sources: [backend/app/api/v1/routes/studio/__init__.py:5-32](), [backend/app/models/studio.py:1-200]() (inferred from imports in routes).

---

## Shared Utilities & Pagination

Studio routes utilize a set of common helpers in `app.api.utils` to ensure consistent behavior for listing endpoints.

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `apply_keyword_filter` | Multi-field search | Uses `ilike` with `%query%` patterns across provided columns. |
| `apply_order` | Dynamic sorting | Validates requested field against an `allow_fields` set. |
| `paginate` | Async pagination | Executes a `count()` subquery followed by a `limit/offset` query. |

Sources: [backend/app/api/utils.py:22-66]()

---

## Resource Detail: Cast & Assets

The Cast and Asset modules manage the "Library" of entities that can be referenced across projects or chapters.

### Relational Integrity Helpers
To maintain data consistency, the Studio API implements internal "ensure" functions that verify foreign key existence before mutations:
*   `_ensure_project_exists` [backend/app/api/v1/routes/studio/cast.py:50-52]()
*   `_ensure_actor_exists` [backend/app/api/v1/routes/studio/cast.py:55-57]()
*   `_ensure_shot_exists` [backend/app/api/v1/routes/studio/cast.py:70-72]()

### Thumbnail Resolution
Since assets (Scenes, Props, Characters) can have multiple generated images, the API uses a "best image" logic to resolve thumbnails for list views. It prioritizes:
1.  Images marked as `is_primary`.
2.  Images with a `front` view angle.
3.  The most recently created image.

Sources: [backend/app/api/v1/routes/studio/cast.py:96-126](), [backend/app/api/v1/routes/studio/assets.py:71-105]()

---

## Resource Detail: Prompt Templates

The Prompt API manages the templates used by AI Agents. It enforces strict business logic to prevent system breakage.

### Business Rules
*   **System Protection**: Records where `is_system=True` cannot be modified or deleted (returns 403). [backend/app/api/v1/routes/studio/prompts.py:194-195]()
*   **Default Uniqueness**: Only one template per `category` can be `is_default`. Setting a new default triggers `_clear_category_default` to unset previous defaults. [backend/app/api/v1/routes/studio/prompts.py:55-68]()
*   **Categories**: Managed via the `PromptCategory` enum, covering everything from `actor_image_front` to `bgm` and `vfx`. [backend/app/api/v1/routes/studio/prompts.py:33-52]()

---

## Resource Detail: Files & Storage

The `/api/v1/studio/files` endpoints provide an abstraction over S3-compatible storage.

### Data Flow: File Upload
1.  **Request**: Multipart upload to `/upload`. [backend/app/api/v1/routes/studio/files.py:75-85]()
2.  **Inference**: System detects `FileType` (image/video) based on file extension. [backend/app/api/v1/routes/studio/files.py:92-99]()
3.  **Storage**: Binary data is sent to `core.storage.upload_file`. [backend/app/api/v1/routes/studio/files.py:112-117]()
4.  **Database**: A `FileItem` record is created with a unique UUID and the `storage_key`. [backend/app/api/v1/routes/studio/files.py:124-131]()

### Streaming Downloads
The download endpoint `/api/v1/studio/files/{file_id}/download` uses `StreamingResponse` to serve content. It handles RFC 5987 compliant `Content-Disposition` headers to ensure filenames with non-ASCII characters (like Chinese) download correctly.

Sources: [backend/app/api/v1/routes/studio/files.py:146-189]()

---

## Resource Detail: Shots & Storyboards

The Shot API is the most complex Studio module, split into multiple sub-routers to handle the detailed storyboard data.

### Router Structure
| Prefix | Purpose | Key Model |
| :--- | :--- | :--- |
| `/shots` | Basic shot metadata (title, index, status) | `Shot` |
| `/shot-details` | Technical specs (camera angle, movement, prompts) | `ShotDetail` |
| `/shot-dialog-lines` | Scripted lines and speaker assignments | `ShotDialogLine` |
| `/shot-links` | Associations between shots and Assets/ActorImages | `ShotAssetLink` |
| `/shot-frame-images` | Specific generated frames (First, Last, Key) | `ShotFrameImage` |

Sources: [backend/app/api/v1/routes/studio/__init__.py:22-26](), [backend/app/api/v1/routes/studio/shots.py:49-53]()

### Relational Schema Diagram
The following diagram illustrates how a `Shot` is composed of multiple technical sub-entities.

"Shot Composition Architecture"
```mermaid
classDiagram
    class Shot {
        +String id
        +String chapter_id
        +Int index
        +ShotStatus status
    }
    class ShotDetail {
        +String id (FK Shot.id)
        +CameraShotType camera_shot
        +String first_frame_prompt
    }
    class ShotDialogLine {
        +Int id
        +String text
        +String speaker_character_id
    }
    class ShotFrameImage {
        +Int id
        +ShotFrameType frame_type
        +String file_id
    }
    class ShotActorImageLink {
        +Int id
        +String actor_image_id
    }

    Shot "1" -- "1" ShotDetail : shared_pk
    ShotDetail "1" -- "N" ShotDialogLine : contains
    ShotDetail "1" -- "N" ShotFrameImage : has_frames
    Shot "1" -- "N" ShotActorImageLink : references_actor
```
Sources: [backend/app/schemas/studio/shots.py:18-213](), [backend/app/api/v1/routes/studio/shots.py:1-47]()

---

# Page: Film API Routes & AI Generation

# Film API Routes & AI Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/v1/routes/film/__init__.py
- backend/app/api/v1/routes/film/common.py
- backend/app/api/v1/routes/film/extract.py
- backend/app/api/v1/routes/film/generated_image.py
- backend/app/api/v1/routes/film/generated_video.py
- backend/app/api/v1/routes/film/image_generation_request.py
- backend/app/api/v1/routes/film/image_requests.py
- backend/app/api/v1/routes/film/task_status.py
- backend/app/api/v1/routes/film/tasks_entities.py
- backend/app/api/v1/routes/film/tasks_images.py
- backend/app/api/v1/routes/film/video_request.py
- backend/app/api/v1/routes/studio/image_tasks.py
- backend/app/models/task_links.py
- backend/app/schemas/studio/prompts.py
- backend/tests/test_studio_prompts_categories.py

</details>



This page documents the `/api/v1/film/*` endpoints, which serve as the bridge between raw script text and structured AI-generated content. These routes handle heavy computational tasks including entity extraction, shotlist generation, and multi-modal asset creation (images and video).

## Overview of Generation Pattern

The Film API utilizes a **Fire-and-Forget Task Pattern** for long-running AI operations [backend/app/api/v1/routes/film/generated_image.py:143-145](). This ensures the web server remains responsive while background runners handle LLM and Diffusion model calls.

### Key Components
1.  **Synchronous Routes**: Used for lightweight extraction or testing.
2.  **Asynchronous Task Routes**: Create a `GenerationTask` and return a `task_id` immediately [backend/app/api/v1/routes/film/common.py:16-19]().
3.  **Task Manager**: Orchestrates task lifecycle and persistence using `SqlAlchemyTaskStore` [backend/app/api/v1/routes/film/task_status.py:72-76]().
4.  **GenerationTaskLink**: A binding entity that connects a background task to a specific Project, Chapter, or Shot [backend/app/models/task_links.py:28-35]().

---

## Entity & Shotlist Extraction

Extraction routes transform natural language scripts into structured JSON data.

### Extraction Flow
The system supports two modes: synchronous (direct response) and asynchronous (task-based).

| Endpoint | Logic Class | Output Schema |
| :--- | :--- | :--- |
| `/extract/entities` | `FilmEntityExtractor` | `FilmEntityExtractionResult` |
| `/extract/shotlist` | `FilmShotlistStoryboarder` | `FilmShotlistResult` |
| `/tasks/entities` | `FilmEntityExtractor` | `TaskCreated` (Async) |
| `/tasks/shotlist` | `FilmShotlistStoryboarder` | `TaskCreated` (Async) |

**Extraction Implementation Mapping**
The following diagram illustrates how natural language requests are routed to specific agent classes and skills.

```mermaid
graph TD
    subgraph "Natural Language Space (API)"
        REQ_E["POST /extract/entities"]
        REQ_S["POST /extract/shotlist"]
    end

    subgraph "Code Entity Space (Backend)"
        FE["FilmEntityExtractor [app.chains.agents]"]
        FS["FilmShotlistStoryboarder [app.chains.agents]"]
        SK_E["film_entity_extractor [SKILL_REGISTRY]"]
        SK_S["film_shotlist [SKILL_REGISTRY]"]
    end

    REQ_E --> FE
    REQ_S --> FS
    FE -- "load_skill" --> SK_E
    FS -- "load_skill" --> SK_S
```
Sources: [backend/app/api/v1/routes/film/extract.py:18-70](), [backend/app/api/v1/routes/film/tasks_entities.py:68-136]()

---

## Image & Video Generation Tasks

Generation tasks involve calling external providers like OpenAI or Volcengine (Doubao).

### Provider Abstraction
The API abstracts provider differences through `ProviderConfig` and `_provider_key_from_db_name` [backend/app/api/v1/routes/studio/image_tasks.py:75-89]().
- **OpenAI**: Uses standard DALL-E 3 or Image Edits API.
- **Volcengine**: Supports Doubao image generation with specific `seed` and `image[]` reference parameters [backend/app/api/v1/routes/film/image_generation_request.py:41-48]().

### Image Generation Lifecycle
1.  **Request**: Client sends `ImageGenerationTaskRequest` containing prompt and reference image URLs [backend/app/api/v1/routes/film/image_generation_request.py:21-39]().
2.  **Creation**: `TaskManager` creates a record in `generation_tasks` table [backend/app/api/v1/routes/film/generated_image.py:77-81]().
3.  **Binding**: If a `project_id` or `shot_id` is provided, a `GenerationTaskLink` is created [backend/app/api/v1/routes/film/generated_image.py:87-94]().
4.  **Execution**: An `asyncio.create_task` runner invokes `ImageGenerationTask.run()` [backend/app/api/v1/routes/film/generated_image.py:111-119]().
5.  **Persistence**: Results are saved to the DB and associated with `FileItem` if applicable [backend/app/api/v1/routes/film/generated_image.py:130-132]().

### Video Generation
Video generation follows a similar pattern but includes specific fields for `first_frame_url` and `last_frame_url` to support image-to-video workflows [backend/app/api/v1/routes/film/video_request.py:15-55]().

Sources: [backend/app/api/v1/routes/film/generated_image.py:25-145](), [backend/app/api/v1/routes/film/generated_video.py:20-126]()

---

## Task Binding & Status Polling

Because tasks are asynchronous, the system uses a polling mechanism and a relational link table to manage state.

### GenerationTaskLink Entity
This model tracks the relationship between a task and the business entity it serves.

| Field | Description |
| :--- | :--- |
| `task_id` | Foreign key to `generation_tasks.id` [backend/app/models/task_links.py:45-50]() |
| `resource_type` | `image`, `video`, or `text` [backend/app/models/task_links.py:51-56]() |
| `relation_type` | `prop`, `actor`, `scene`, `shot_first_frame` etc. [backend/app/models/task_links.py:57-62]() |
| `status` | `accepted`, `todo`, or `rejected` [backend/app/models/task_links.py:75-80]() |

### Task State Flow
The diagram below shows how the `TaskManager` interacts with the database to transition task states.

```mermaid
sequenceDiagram
    participant C as Client (Frontend)
    participant API as Film API Route
    participant TM as TaskManager [app.core.task_manager]
    participant DB as SqlAlchemyTaskStore [generation_tasks]

    C->>API: POST /tasks/images
    API->>TM: create(mode=async_polling)
    TM->>DB: Insert Task (Status: pending)
    API-->>C: 201 Created (task_id)
    
    Note over API, TM: Background Runner Starts
    
    TM->>DB: set_status(running)
    TM->>DB: set_progress(10)
    TM->>TM: ImageGenerationTask.run()
    TM->>DB: set_result(json_data)
    TM->>DB: set_status(succeeded)

    loop Polling
        C->>API: GET /tasks/{id}/status
        API->>DB: get_status_view()
        DB-->>C: {status: "succeeded", progress: 100}
    end
```
Sources: [backend/app/api/v1/routes/film/task_status.py:63-76](), [backend/app/core/task_manager/types.py:11-21](), [backend/app/models/task_links.py:20-25]()

### Adoption Mechanism
Once a task succeeds, the user can "adopt" a specific result (e.g., choosing one of four generated actor images). The `PATCH /task-links/adopt` endpoint updates the `GenerationTaskLink.status` to `accepted` [backend/app/api/v1/routes/film/task_status.py:103-144](). This is a one-way state transition; once accepted, it cannot be reverted to `todo` via this endpoint [backend/app/api/v1/routes/film/task_status.py:126-130]().

Sources: [backend/app/api/v1/routes/film/task_status.py:103-144](), [backend/app/models/task_links.py:75-80]()

---

# Page: LLM Provider & Model Management API

# LLM Provider & Model Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/v1/routes/health.py
- backend/app/api/v1/routes/llm.py
- backend/app/schemas/common.py
- backend/app/schemas/llm.py
- front/src/pages/aiStudio/models/ModelsTab.tsx

</details>



The LLM Management API provides a structured interface for configuring Large Language Model (LLM) backends, specific model deployments, and global generation settings. It ensures that the Jellyfish platform can abstract different AI providers (e.g., OpenAI, Volcengine) and enforce system-wide defaults for text, image, and video generation tasks.

## 1. System Architecture & Data Flow

The LLM management system is built on a hierarchical structure: **Providers** host multiple **Models**, and a singleton **ModelSettings** object determines which models are currently active for specific system categories.

### 1.1 Code Entity Mapping
The following diagram bridges the natural language concepts to the specific classes and routes in the codebase.

**Entity Relationship & Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P_NL["LLM Provider"]
        M_NL["AI Model"]
        S_NL["Global Settings"]
    end

    subgraph "Code Entity Space (backend/app/)"
        P_CE["Model: Provider<br/>Schema: ProviderRead<br/>Routes: /providers/*"]
        M_CE["Model: Model<br/>Schema: ModelRead<br/>Routes: /models/*"]
        S_CE["Model: ModelSettings<br/>Schema: ModelSettingsRead<br/>Routes: /settings/*"]
    end

    P_NL --> P_CE
    M_NL --> M_CE
    S_NL --> S_CE

    P_CE -- "1:N" --> M_CE
    M_CE -- "References" --> S_CE
```
Sources: [backend/app/models/llm.py:12-12](), [backend/app/api/v1/routes/llm.py:12-23]()

### 1.2 Data Flow: Provider to Generation
When a generation task is initiated, the system resolves the model through the following logic:
1.  The `ModelSettings` table (usually ID 1) identifies the `default_text_model_id` or other category defaults [backend/app/schemas/llm.py:94-102]().
2.  The `Model` table provides the `params` JSON (hyperparameters like temperature) and the associated `provider_id` [backend/app/schemas/llm.py:56-66]().
3.  The `Provider` table provides the `base_url` and credentials (`api_key`) required to execute the request [backend/app/schemas/llm.py:12-23]().

## 2. LLM Providers (`/api/v1/llm/providers`)

Providers represent the API endpoints for AI services. The system supports a lifecycle for providers defined by the `ProviderStatus` enum: `active`, `testing`, or `disabled` [backend/app/schemas/llm.py:18-21]().

### 2.1 Provider Lifecycle & Security
*   **Creation**: When creating a provider via `POST /providers`, sensitive fields like `api_key` and `api_secret` are accepted [backend/app/api/v1/routes/llm.py:72-101]().
*   **Reading**: The `ProviderRead` schema explicitly excludes `api_key` and `api_secret` to prevent leaking credentials to the frontend [backend/app/schemas/llm.py:47-54]().
*   **Update**: Partial updates are supported via `PATCH /providers/{provider_id}`, using `model_dump(exclude_unset=True)` to only modify provided fields [backend/app/api/v1/routes/llm.py:119-139]().

Sources: [backend/app/api/v1/routes/llm.py:37-157](), [backend/app/schemas/llm.py:12-54]()

## 3. Model Management (`/api/v1/llm/models`)

Models are specific deployments (e.g., `gpt-4o`, `stable-diffusion-xl`) associated with a provider.

### 3.1 Model Categories
Models must be assigned to a `ModelCategoryKey`:
*   `text`: For script analysis and entity extraction.
*   `image`: For character and scene asset generation.
*   `video`: For final shot rendering.

### 3.2 The "One Default Per Category" Rule
The system enforces a "one-default-per-category" constraint. When a model is set as `is_default=True`, the backend automatically unsets the default flag for all other models in that same category [backend/app/api/v1/routes/llm.py:236-248]().

**Default Model Resolution Logic**
```mermaid
sequenceDiagram
    participant FE as Frontend (ModelsTab)
    participant API as LlmService (FastAPI)
    participant DB as SQLAlchemy (Model Table)

    FE->>API: PATCH /models/{id} {is_default: true}
    API->>DB: SELECT models WHERE category=current AND is_default=true
    DB-->>API: Existing default model
    API->>DB: UPDATE models SET is_default=false WHERE id=old_id
    API->>DB: UPDATE models SET is_default=true WHERE id=new_id
    API-->>FE: 200 OK (Model Updated)
```
Sources: [backend/app/api/v1/routes/llm.py:228-255](), [front/src/pages/aiStudio/models/ModelsTab.tsx:172-186]()

### 3.3 Hyperparameters (`params` field)
The `params` field is a flexible JSON object stored in the database [backend/app/schemas/llm.py:62-62](). The frontend provides a JSON editor for these values, validating the format before submission [front/src/pages/aiStudio/models/ModelsTab.tsx:118-125](). These parameters are passed directly to the LLM driver during inference.

## 4. Global Model Settings (`/api/v1/llm/settings`)

The `ModelSettings` entity is a singleton (enforced by convention, usually ID 1) that stores global configuration.

| Field | Description |
| :--- | :--- |
| `default_text_model_id` | Global fallback for text-based skills. |
| `default_image_model_id` | Global fallback for image generation. |
| `api_timeout` | Global timeout in seconds for LLM requests (default 30s). |
| `log_level` | Controls verbosity of LLM logs (`debug`, `info`, `warn`, `error`). |

Sources: [backend/app/schemas/llm.py:94-102](), [backend/app/api/v1/routes/llm.py:313-333]()

## 5. API Implementation Details

### 5.1 Route Definition
The routes are implemented in `backend/app/api/v1/routes/llm.py` using FastAPI's `APIRouter`.

| Endpoint | Method | Function | Description |
| :--- | :--- | :--- | :--- |
| `/providers` | GET | `list_providers` | Paginated list with filtering by name/description. |
| `/models` | GET | `list_models` | Paginated list with filtering by `provider_id` or `category`. |
| `/models/{id}` | PATCH | `update_model` | Updates model info and handles default logic. |
| `/settings` | GET | `get_settings` | Retrieves the singleton settings object. |

Sources: [backend/app/api/v1/routes/llm.py:42-49](), [backend/app/api/v1/routes/llm.py:168-177](), [backend/app/api/v1/routes/llm.py:228-234](), [backend/app/api/v1/routes/llm.py:313-317]()

### 5.2 Pagination and Filtering
List endpoints use common utilities for standardized responses.
*   **Sorting**: Restricted to allowed fields (e.g., `PROVIDER_ORDER_FIELDS`) to prevent SQL injection [backend/app/api/v1/routes/llm.py:28-29]().
*   **Response Structure**: Wrapped in `ApiResponse[PaginatedData[T]]` [backend/app/schemas/common.py:29-34]().

Sources: [backend/app/api/v1/routes/llm.py:60-69](), [backend/app/schemas/common.py:54-65]()

---

# Page: Object Storage & File Management

# Object Storage & File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/v1/routes/studio/files.py
- backend/app/config.py
- backend/app/core/storage.py
- backend/app/schemas/studio/__init__.py
- backend/app/schemas/studio/assets.py
- backend/app/schemas/studio/files.py
- backend/init_storage.py

</details>



This section describes the Jellyfish system's approach to managing binary assets, such as images and videos generated by AI or uploaded by users. The system uses an S3-compatible abstraction layer to decouple the application logic from specific storage providers (e.g., AWS S3, MinIO, or Alibaba Cloud OSS).

## Storage Abstraction Layer

The core storage logic is encapsulated in `backend/app/core/storage.py`. It provides a unified interface for file operations while handling the complexities of asynchronous execution for the underlying synchronous `boto3` library.

### Key Components
- **`StoredFileInfo`**: A dataclass used to pass file metadata (key, URL, size, ETag) between the storage layer and the API layer [[backend/app/core/storage.py:22-31]]().
- **S3 Client Management**: The `_build_s3_client` function initializes the `boto3` client using settings from `app.config.settings` [[backend/app/core/storage.py:34-46]]().
- **Async Execution**: Since `boto3` is a synchronous library, all storage operations (upload, download, list) are wrapped in `anyio.to_thread.run_sync` to prevent blocking the FastAPI event loop [[backend/app/core/storage.py:6-7]](), [[backend/app/core/storage.py:144]]().

### Configuration & Path Normalization
The system supports a global `s3_base_path` to isolate environments (e.g., `jellyfish/dev/`) [[backend/app/config.py:53-54]](). The `_normalize_key` function ensures all keys are correctly prefixed before interacting with the S3 bucket [[backend/app/core/storage.py:49-55]]().

### Data Flow: Storage Operations
The following diagram illustrates how the `storage.py` module bridges the FastAPI application with the S3 Service.

**Storage Layer Bridge**
```mermaid
graph LR
    subgraph "FastAPI Context"
        [upload_file_api] --> [storage.upload_file]
        [download_file_api] --> [storage.download_file]
    end

    subgraph "Code Entity Space (storage.py)"
        [storage.upload_file] --> [to_thread.run_sync]
        [storage.download_file] --> [to_thread.run_sync]
        [to_thread.run_sync] -.-> [boto3_client]
        [boto3_client] -- "put_object" --> [S3_Service]
        [boto3_client] -- "get_object" --> [S3_Service]
    end

    subgraph "External"
        [S3_Service]
    end
```
**Sources:** [[backend/app/core/storage.py:113-168]](), [[backend/app/api/v1/routes/studio/files.py:81-189]]()

---

## File Management & Database Integration

Files are tracked in the database via the `FileItem` model. This allows the system to store searchable metadata (names, tags, types) while the actual binary data resides in object storage.

### The FileItem Model
The `FileItem` links a unique UUID to a `storage_key` used by the S3 provider [[backend/app/api/v1/routes/studio/files.py:119-131]](). 
- **File Types**: Supported types are restricted to `image` and `video` via `FileTypeEnum` [[backend/app/schemas/studio/files.py:9-11]]().
- **MIME Type Handling**: The system infers the file type and MIME type based on the file extension during upload and download [[backend/app/api/v1/routes/studio/files.py:92-99]](), [[backend/app/api/v1/routes/studio/files.py:164-180]]().

### CRUD Endpoints (`/api/v1/studio/files/*`)
The following routes in `backend/app/api/v1/routes/studio/files.py` manage file lifecycle:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Paginated list of files with keyword filtering on `name` [[backend/app/api/v1/routes/studio/files.py:28-57]](). |
| `/{file_id}` | `GET` | Retrieve metadata for a specific file [[backend/app/api/v1/routes/studio/files.py:60-72]](). |
| `/upload` | `POST` | Uploads binary data to S3 and creates a `FileItem` record [[backend/app/api/v1/routes/studio/files.py:75-143]](). |
| `/{file_id}/download` | `GET` | Streams the file content from S3 to the client [[backend/app/api/v1/routes/studio/files.py:146-189]](). |
| `/{file_id}/storage-info`| `GET` | Returns low-level S3 metadata (ETag, Size) via `head_object` [[backend/app/api/v1/routes/studio/files.py:192-214]](). |

### Upload and Download Flow
When a file is uploaded, it is assigned a logical key `files/{filename}` [[backend/app/api/v1/routes/studio/files.py:111]](). For downloads, the system uses `StreamingResponse` to pipe data from S3, setting the `Content-Disposition` header with RFC 5987 encoding to handle non-ASCII filenames [[backend/app/api/v1/routes/studio/files.py:182-189]]().

**Code-to-Entity Mapping: File Upload**
```mermaid
sequenceDiagram
    participant Client
    participant API as "studio/files.py:upload_file_api"
    participant Storage as "core/storage.py:upload_file"
    participant DB as "SQLAlchemy (FileItem)"
    participant S3 as "S3 Bucket"

    Client->>API: POST /upload (Multipart)
    API->>API: Infer FileType (image/video)
    API->>Storage: upload_file(key, data, content_type)
    Storage->>S3: put_object / upload_fileobj
    S3-->>Storage: ETag / URL
    Storage-->>API: StoredFileInfo
    API->>DB: Create FileItem(id=UUID, storage_key=key)
    DB-->>API: Saved Record
    API-->>Client: ApiResponse[FileRead]
```
**Sources:** [[backend/app/api/v1/routes/studio/files.py:81-143]](), [[backend/app/core/storage.py:113-151]]()

---

## Initialization

Before the application can store files, the target S3 bucket must exist and be accessible.

### `init_storage.py`
The `backend/init_storage.py` script is a utility meant to be run during deployment or setup. It calls `storage.init_storage()` [[backend/init_storage.py:3-9]]().

### Initialization Logic
The `init_storage` function in `storage.py` performs the following steps [[backend/app/core/storage.py:72-111]]():
1. **Check Existence**: Calls `head_bucket` to see if the bucket defined in `settings.s3_bucket_name` already exists.
2. **Create Bucket**: If the bucket is missing (404/NotFound), it attempts to create it using `create_bucket`.
3. **Region Handling**: Specifically handles `LocationConstraint` for non-`us-east-1` regions to ensure compatibility with standard S3 behavior.
4. **Error Handling**: Gracefully handles `BucketAlreadyOwnedByYou` or `BucketAlreadyExists` errors that may occur in concurrent environments.

**Sources:** [[backend/app/core/storage.py:72-111]](), [[backend/init_storage.py:1-15]]()

---

# Page: AI Skills & Agent Pipeline

# AI Skills & Agent Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/chains/agents/__init__.py
- backend/app/core/skills_runtime/__init__.py
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py

</details>



The AI Skills & Agent Pipeline is the core intelligence layer of Jellyfish. It transforms raw narrative text into structured cinematic data and visual assets. This system is built on a "Skill" abstraction that decouples prompt engineering and schema definition from the execution logic of LangChain agents and the asynchronous task management system.

## Skills Framework & Registry

A **Skill** in Jellyfish is a combination of a `PromptTemplate` and a Pydantic `BaseModel` that defines the expected structured output. All available skills are centralized in the `SKILL_REGISTRY`.

### Skill Registration
The `SKILL_REGISTRY` serves as a lookup table for the system to identify which prompt and output schema to use for a specific operation [backend/app/core/skills_runtime/__init__.py:40-47]().

| Skill ID | Prompt Template | Output Schema |
| :--- | :--- | :--- |
| `film_entity_extractor` | `FILM_ENTITY_EXTRACTION_PROMPT` | `FilmEntityExtractionResult` |
| `film_shotlist` | `FILM_SHOTLIST_PROMPT` | `FilmShotlistResult` |
| `shot_first_frame_prompt` | `SHOT_FIRST_FRAME_PROMPT` | `ShotFramePromptResult` |
| `shot_last_frame_prompt` | `SHOT_LAST_FRAME_PROMPT` | `ShotFramePromptResult` |
| `shot_key_frame_prompt` | `SHOT_KEY_FRAME_PROMPT` | `ShotFramePromptResult` |

### SkillAgentBase
The `SkillAgentBase` class provides the foundational logic for loading a skill from the registry, formatting prompts with input variables, and parsing LLM responses into structured objects [backend/app/chains/agents/base.py:3-4](). It supports both synchronous `extract`/`generate` and asynchronous `aextract`/`agenerate` patterns [backend/tests/test_skills_runtime_runners.py:95-116]().

**Sources:** [backend/app/core/skills_runtime/__init__.py:40-47](), [backend/app/chains/agents/__init__.py:1-4](), [backend/skills/README.md:21-32]().

## Extraction Skills: Entity & Shotlist

Extraction skills are responsible for "Natural Language Processing" (NLP) tasks that convert novel text into the project's relational database entities.

*   **Film Entity Extractor**: Identifies characters, locations, and props from text chunks while maintaining `EvidenceSpan` traceability back to the source [backend/skills/film_entity_extractor.md:1-6]().
*   **Film Shotlist Storyboarder**: Breaks down narrative scenes into individual shots, assigning technical attributes like `ShotType` (e.g., MCU, LS), `CameraAngle`, and `CameraMovement` [backend/skills/film_shotlist_storyboarder.md:1-12]().

For a deep dive into prompt design, schema validation, and evidence tracking, see **[Extraction Skills: Entity & Shotlist](#3.1)**.

**Sources:** [backend/skills/film_entity_extractor.md:21-27](), [backend/skills/film_shotlist_storyboarder.md:22-29]().

## Image & Video Generation Agents

Generation agents handle the "Visual Space" of the pipeline. Unlike extraction agents that return structured data, these agents primarily produce visual prompts or trigger external generative APIs.

*   **Asset Generators**: Specialized agents for `Actor`, `Prop`, `Scene`, and `Costume` images [backend/skills/README.md:11-15]().
*   **Shot Frame Agents**: Generate optimized prompts for the first, last, and key frames of a shot to ensure visual consistency during video generation [backend/app/chains/agents/shot_frame_prompt_agents.py:5-9]().

For details on reference image resolution and asset persistence, see **[Image & Video Generation Agents](#3.2)**.

**Sources:** [backend/skills/README.md:55-70](), [backend/app/core/skills_runtime/__init__.py:30-36]().

## Task Manager & Async Execution

Because AI generation (especially video and high-res images) is time-consuming, Jellyfish uses a `TaskManager` to handle long-running operations.

*   **Task Wrapping**: Skills are wrapped in `BaseTask` implementations (e.g., `FilmEntityExtractionTask`) [backend/app/core/tasks/extra_tasks.py:8-8]().
*   **Lifecycle**: Tasks transition through states (Pending, Running, Done, Error) and are tracked via a `TaskStore` [backend/tests/test_skills_runtime_tasks.py:35-48]().
*   **Binding**: The `GenerationTaskLink` associates an background task ID with a specific database entity (like a `Shot` or `Asset`) [backend/app/core/tasks/extra_tasks.py:8-8]().

For details on polling vs. streaming and task storage implementations, see **[Task Manager & Async Execution](#3.3)**.

**Sources:** [backend/tests/test_skills_runtime_tasks.py:27-48](), [backend/app/core/tasks/extra_tasks.py:8-8]().

## Pipeline Architecture Diagrams

### From Text to Structured Entities
This diagram shows how natural language novel text is transformed into code entities via the `SkillAgentBase` and `SKILL_REGISTRY`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel Text Chunks"]
        B["System Prompts (Markdown)"]
    end

    subgraph "Code Entity Space"
        C["FilmEntityExtractor (Agent)"]
        D["SKILL_REGISTRY"]
        E["FilmEntityExtractionResult (Pydantic)"]
        F["SQLAlchemy Models (Character, Location, Prop)"]
    end

    A --> C
    B --> D
    D -- "loads prompt/schema" --> C
    C -- "parses JSON to" --> E
    E -- "persisted as" --> F
```
**Sources:** [backend/app/core/skills_runtime/__init__.py:40-47](), [backend/skills/film_entity_extractor.md:43-48](), [backend/app/chains/agents/extra_agents.py:4-4]().

### Async Task Execution Flow
This diagram illustrates the bridge between a user request and the background execution of an AI Skill.

```mermaid
graph TD
    subgraph "API Layer"
        R["FastAPI Route"]
    end

    subgraph "Execution Pipeline"
        TM["TaskManager"]
        T["FilmShotlistTask (BaseTask)"]
        A["FilmShotlistStoryboarder (Agent)"]
    end

    subgraph "Data Persistence"
        TS["SqlAlchemyTaskStore"]
        DB["PostgreSQL / SQLite"]
    end

    R -- "submit_task()" --> TM
    TM -- "persist state" --> TS
    TM -- "run()" --> T
    T -- "invoke" --> A
    A -- "update result" --> T
    T -- "mark done" --> TS
    TS --> DB
```
**Sources:** [backend/tests/test_skills_runtime_tasks.py:51-63](), [backend/app/core/tasks/extra_tasks.py:8-8]().

---

# Page: Extraction Skills: Entity & Shotlist

# Extraction Skills: Entity & Shotlist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/chains/agents/base.py
- backend/app/chains/agents/extra_agents.py
- backend/app/core/skills_runtime/__init__.py
- backend/app/core/skills_runtime/film_entity_extractor.py
- backend/app/core/skills_runtime/film_shotlist_storyboarder.py
- backend/app/core/skills_runtime/schemas.py
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/conftest.py
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py

</details>



The Extraction Skills represent the core intelligence of the Jellyfish AI Short Drama Studio, responsible for transforming raw literary text into structured cinematic data. This page details the `film_entity_extractor` and `film_shotlist_storyboarder` skills, which power the first two stages of the chapter preparation workflow.

## Overview and Skill Registry

Skills are defined as a combination of a LangChain `PromptTemplate` and a Pydantic `BaseModel` for output validation [backend/app/core/skills_runtime/__init__.py:41-47](). They are centrally managed in the `SKILL_REGISTRY`.

### Skill Registry Mapping
| Skill ID | Prompt Template | Output Schema |
| :--- | :--- | :--- |
| `film_entity_extractor` | `FILM_ENTITY_EXTRACTION_PROMPT` | `FilmEntityExtractionResult` |
| `film_shotlist` | `FILM_SHOTLIST_PROMPT` | `FilmShotlistResult` |

Sources: [backend/app/core/skills_runtime/__init__.py:41-47](), [backend/skills/README.md:21-31]()

## Core Extraction Logic: SkillAgentBase

The `SkillAgentBase` class provides the execution framework for all extraction skills. It handles prompt formatting, LLM invocation, and the parsing of raw LLM strings into validated Pydantic models [backend/app/chains/agents/base.py:34-49]().

### Data Flow: From Text to Object
The system follows a "Structured Output" priority. If the underlying LLM provider supports `with_structured_output`, the agent uses it directly. Otherwise, it falls back to raw string parsing and regex-based JSON extraction [backend/app/chains/agents/base.py:122-133]().

"Natural Language to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel Text Chunks (JSON)"] --> B["PromptTemplate Rendering"]
    end

    subgraph "LLM Processing"
        B --> C["LLM (OpenAI/Volcengine)"]
        C --> D["Raw JSON String / Tool Call"]
    end

    subgraph "Code Entity Space"
        D --> E["SkillAgentBase.format_output()"]
        E --> F["_extract_json_from_text()"]
        F --> G["Pydantic model_validate()"]
        G --> H["FilmEntityExtractionResult / FilmShotlistResult"]
    end

    style A fill:none
    style H fill:none
```
Sources: [backend/app/chains/agents/base.py:25-31](), [backend/app/chains/agents/base.py:112-120](), [backend/app/chains/agents/base.py:122-133]()

---

## 1. Film Entity Extractor (`film_entity_extractor`)

This skill identifies and extracts **Characters**, **Locations**, and **Props** from novel chunks.

### Prompt Design & Principles
The `FILM_ENTITY_EXTRACTION_PROMPT` enforces several "hard rules":
*   **Fidelity**: No fabrication of names or traits not present in the text [backend/app/core/skills_runtime/film_entity_extractor.py:51-52]().
*   **ID Stability**: Entities must use prefixed IDs (`char_001`, `loc_001`, `prop_001`) [backend/app/core/skills_runtime/film_entity_extractor.py:55]().
*   **Traceability**: Every entity should include an `EvidenceSpan` (quote and chunk ID) for its first appearance [backend/app/core/skills_runtime/film_entity_extractor.py:53]().

### Schema: FilmEntityExtractionResult
The result includes lists of entities and an `uncertainties` array for items the LLM could not confidently identify [backend/app/core/skills_runtime/film_entity_extractor.py:27-45]().

| Entity | Key Fields |
| :--- | :--- |
| `Character` | `name`, `aliases`, `description`, `costume_note`, `traits`, `first_appearance` |
| `Location` | `name`, `type`, `description`, `first_appearance` |
| `Prop` | `name`, `category`, `owner_character_id`, `description` |

Sources: [backend/app/core/skills_runtime/film_entity_extractor.py:47-82](), [backend/app/core/skills_runtime/schemas.py:43-89](), [backend/skills/film_entity_extractor.md:9-11]()

---

## 2. Film Shotlist Storyboarder (`film_shotlist`)

This skill converts narrative text into a technical **Shot List**, breaking down scenes into specific camera instructions.

### Prompt Design & Cinematic Terminology
The `FILM_SHOTLIST_PROMPT` instructs the LLM to act as a professional storyboard artist, using industry-standard enums [backend/app/core/skills_runtime/film_shotlist_storyboarder.py:24-40]():
*   **ShotType**: ECU, CU, MCU, MS, MLS, LS, ELS [backend/app/core/skills_runtime/schemas.py:115]().
*   **CameraAngle**: EYE_LEVEL, HIGH_ANGLE, LOW_ANGLE, BIRD_EYE, etc [backend/app/core/skills_runtime/schemas.py:116-118]().
*   **CameraMovement**: STATIC, PAN, TILT, DOLLY_IN, TRACK, etc [backend/app/core/skills_runtime/schemas.py:119-121]().

### Schema: FilmShotlistResult
This model wraps a `ProjectCinematicBreakdown`, which contains the relational structure of the film [backend/app/core/skills_runtime/film_shotlist_storyboarder.py:16-21]().

"Cinematic Relational Model"
```mermaid
classDiagram
    class FilmShotlistResult {
        +ProjectCinematicBreakdown breakdown
    }
    class ProjectCinematicBreakdown {
        +List~Scene~ scenes
        +List~Shot~ shots
        +List~Transition~ transitions
    }
    class Scene {
        +String id
        +String location_id
        +SceneInterior interior
        +SceneTime time_of_day
    }
    class Shot {
        +String id
        +String scene_id
        +ShotType shot_type
        +CameraAngle camera_angle
        +List~DialogueLine~ dialogue_lines
    }
    FilmShotlistResult *-- ProjectCinematicBreakdown
    ProjectCinematicBreakdown *-- Scene
    ProjectCinematicBreakdown *-- Shot
    Shot -- Scene : scene_id
```
Sources: [backend/app/core/skills_runtime/film_shotlist_storyboarder.py:16-21](), [backend/app/core/skills_runtime/schemas.py:95-138]()

---

## Traceability: EvidenceSpan

The `EvidenceSpan` class is critical for human-in-the-loop verification. It links extracted data back to the source text [backend/app/core/skills_runtime/schemas.py:13-22]().

*   `chunk_id`: References the specific input block [backend/app/core/skills_runtime/schemas.py:18]().
*   `quote`: A direct excerpt (max 200 chars) from the source [backend/app/core/skills_runtime/schemas.py:21]().
*   `uncertainties`: A structured list of fields the model was unsure about, including the reason and supporting evidence [backend/app/core/skills_runtime/schemas.py:236-243]().

Sources: [backend/app/core/skills_runtime/schemas.py:13-22](), [backend/skills/film_entity_extractor.md:5]()

---

## Testing Modes

The extraction skills are validated through three distinct testing tiers:

### 1. Mock Agent Tests
Tests `FilmEntityExtractor` and `FilmShotlistStoryboarder` using a `RunnableLambda` that returns static JSON. This validates the Pydantic parsing and `SkillAgentBase` logic without calling an LLM [backend/tests/test_skills_runtime_runners.py:20-32]().

### 2. Pipeline Integration Tests
Uses a `Mock Agent` but passes in real `PromptTemplate` formatted inputs to ensure the end-to-end transformation logic (Prompt + Agent + Parser) is sound [backend/tests/test_skills_integration.py:138-140]().

### 3. Real LLM Tests
Integration tests marked with `@pytest.mark.integration` that call actual providers (e.g., GPT-4o). These verify that the prompts effectively guide the LLM to follow the schema and cinematic rules [backend/tests/test_skills_integration.py:210-218]().

Sources: [backend/tests/test_skills_runtime_runners.py:1-15](), [backend/tests/test_skills_integration.py:138-165](), [backend/tests/test_skills_runtime_tasks.py:26-48]()

---

# Page: Image & Video Generation Agents

# Image & Video Generation Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/v1/routes/studio/image_tasks.py
- backend/app/chains/agents/shot_frame_prompt_agents.py
- backend/app/core/skills_runtime/shot_frame_prompt_generator.py
- backend/app/schemas/studio/prompts.py
- backend/tests/test_studio_prompts_categories.py

</details>



The Jellyfish platform utilizes specialized agents to handle the transition from textual descriptions to visual assets. This subsystem encompasses agents that generate descriptive prompts for shot frames and agents that interface with external providers (e.g., OpenAI, Volcengine) to generate images for actors, props, scenes, and costumes.

## Shot Frame Prompt Agents

Shot frame prompt agents are responsible for translating high-level shot information (script excerpts, camera angles, movement) into detailed visual descriptions (prompts) suitable for image generation models.

### Implementation and Skills
These agents inherit from `SkillAgentBase` and are registered in the `SKILL_REGISTRY` [backend/app/chains/agents/shot_frame_prompt_agents.py:8-10](). They use LangChain `PromptTemplate` objects to structure the input data into a format the LLM can process.

Key classes include:
*   **`ShotFirstFramePromptAgent`**: Generates a description for the starting frame of a shot [backend/app/chains/agents/shot_frame_prompt_agents.py:27-30]().
*   **`ShotLastFramePromptAgent`**: Generates a description for the ending frame of a shot [backend/app/chains/agents/shot_frame_prompt_agents.py:61-64]().
*   **`ShotKeyFramePromptAgent`**: Captures the most representative moment of a shot [backend/app/chains/agents/shot_frame_prompt_agents.py:95-98]().

### Data Flow: Text to Prompt
The agents process a `ShotFramePromptInput` which aligns with `Shot` and `ShotDetail` database fields [backend/app/core/skills_runtime/shot_frame_prompt_generator.py:14-31]().

| Field | Description |
| :--- | :--- |
| `script_excerpt` | The raw text from the screenplay |
| `camera_shot` | Shot size (e.g., ECU, CU, MS) |
| `movement` | Camera movement (e.g., Pan, Tilt, Dolly) |
| `mood_tags` | List of emotional descriptors |

**Sources:** [backend/app/chains/agents/shot_frame_prompt_agents.py:1-127](), [backend/app/core/skills_runtime/shot_frame_prompt_generator.py:1-115]()

---

## Image Generation Agents

Image generation agents facilitate the creation of visual assets by interacting with the `TaskManager` and external Image Generation APIs. Unlike prompt agents, these agents result in a physical file (image) stored in the system.

### Asset-Specific Agents
The system defines several routes and logic paths for different asset types [backend/app/api/v1/routes/studio/image_tasks.py:26-44]():
*   **ActorImageGenerator**: Creates images for `ActorImage` entities.
*   **PropImageGenerator**: Creates images for `Prop` entities.
*   **SceneImageGenerator**: Creates images for `Scene` entities.
*   **CostumeImageGenerator**: Creates images for `Costume` entities.
*   **CharacterImageGenerator**: Creates images for `Character` entities.
*   **ShotFrameImageGenerator**: Generates the actual storyboard frame based on a prompt.

### Prompt Rendering and View Angles
Before sending a request to a provider, the system renders a final prompt using `PromptTemplate` stored in the database [backend/app/api/v1/routes/studio/image_tasks.py:173-186](). It maps specific `AssetViewAngle` values to descriptive strings to ensure visual consistency [backend/app/api/v1/routes/studio/image_tasks.py:160-171]().

| View Angle | Rendered Prompt Fragment |
| :--- | :--- |
| `RIGHT` | "纯右側面,严格右侧面，90度纯侧面轮廓..." |
| `LEFT` | "纯左侧面,严格左侧面，90度纯侧面轮廓..." |
| `BACK` | "正后方,正后方视角，完全背对镜头..." |

**Sources:** [backend/app/api/v1/routes/studio/image_tasks.py:1-200](), [backend/tests/test_studio_prompts_categories.py:25-49]()

---

## System Architecture: Generation Workflow

The following diagram bridges the Natural Language concepts (Prompts/Descriptions) to the Code Entities (Models/Tasks).

### Natural Language to Code Entity Mapping
"This diagram illustrates how a user's intent is transformed into a managed task and eventually a database record."

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Description / Script"]
        B["Prompt Category (e.g., actor_image)"]
    end

    subgraph "Code Entity Space"
        C["PromptTemplate (DB Model)"]
        D["LcPromptTemplate (LangChain)"]
        E["StudioImageTaskRequest (Pydantic)"]
        F["ImageGenerationTask (Core Task)"]
        G["GenerationTaskLink (DB Model)"]
        H["FileItem (S3 Reference)"]
    end

    A --> E
    B --> C
    C --> D
    D --> F
    E --> F
    F --> G
    F --> H
```
**Sources:** [backend/app/api/v1/routes/studio/image_tasks.py:53-73](), [backend/app/models/studio.py:35](), [backend/app/models/task_links.py:45](), [backend/app/core/tasks.py:22]()

---

## Technical Implementation Details

### Provider Resolution
The system resolves the AI provider by checking the `Model` associated with the request or the system default in `ModelSettings` [backend/app/api/v1/routes/studio/image_tasks.py:92-116](). It currently supports `openai` and `volcengine` (火山引擎) for image generation [backend/app/api/v1/routes/studio/image_tasks.py:75-90]().

### Asset Persistence
After an image is successfully generated:
1.  The image is downloaded and stored via the `storage` abstraction [backend/app/api/v1/routes/studio/image_tasks.py:18-24]().
2.  A `FileItem` record is created in the database.
3.  A `GenerationTaskLink` binds the asynchronous `ImageGenerationTask` to the specific Studio entity (e.g., `ActorImageImage`, `ShotFrameImage`) [backend/app/api/v1/routes/studio/image_tasks.py:5-7]().

### Image Generation Sequence
"The interaction between the API routes, the TaskManager, and the Database."

```mermaid
sequenceDiagram
    participant API as "studio/image_tasks.py"
    participant TM as "TaskManager"
    participant DB as "SqlAlchemyTaskStore"
    participant S3 as "Storage Service"

    API->>API: _resolve_image_model()
    API->>API: _build_prompt_with_template()
    API->>TM: submit(ImageGenerationTask)
    TM->>DB: create(GenerationTaskLink)
    TM->>API: return task_id
    Note over TM: Async Generation...
    TM->>S3: upload(generated_image)
    TM->>DB: update(TaskStatus.SUCCESS)
```
**Sources:** [backend/app/api/v1/routes/studio/image_tasks.py:50-150](), [backend/app/core/task_manager/manager.py:20](), [backend/app/core/tasks.py:22]()

### Prompt Categories
The system uses a strict set of categories to manage prompt templates, ensuring that the right template is used for the right asset type and view angle [backend/tests/test_studio_prompts_categories.py:25-49]().

| Category | Purpose |
| :--- | :--- |
| `actor_image` | Frontal view of an actor |
| `actor_image_back` | Rear view of an actor |
| `frame_head` | First frame of a shot |
| `scene_side` | Side profile of a scene environment |

**Sources:** [backend/app/schemas/studio/prompts.py:12-53](), [backend/tests/test_studio_prompts_categories.py:7-49]()

---

# Page: Task Manager & Async Execution

# Task Manager & Async Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/v1/routes/film/task_status.py
- backend/app/core/task_manager/__init__.py
- backend/app/core/task_manager/manager.py
- backend/app/core/task_manager/stores.py
- backend/app/core/task_manager/strategies.py
- backend/app/core/task_manager/types.py
- backend/app/models/task.py
- backend/app/models/task_links.py
- backend/app/schemas/task.py
- backend/tests/test_task_manager.py

</details>



The Task Manager is a core architectural component designed to handle long-running AI generation tasks (image, video, and complex LLM processing) while providing a unified interface for different delivery modes. It decouples the execution of AI "Skills" from the storage and communication strategies required by the frontend.

## 1. Architecture Overview

The system is built around the `TaskManager` class, which acts as a central coordinator. It utilizes pluggable "Stores" for persistence and "Strategies" for execution flow.

### Task Manager Components
*   **TaskManager**: The entry point for creating, starting, and monitoring tasks [backend/app/core/task_manager/manager.py:11-21]().
*   **TaskStore**: A protocol defining how task state (status, progress, results) is persisted [backend/app/core/task_manager/stores.py:45-54]().
*   **DeliveryStrategy**: An abstract base for handling different execution patterns like SSE streaming or background polling [backend/app/core/task_manager/strategies.py:16-21]().
*   **BaseTask**: A protocol that actual AI agents or skills must implement to be compatible with the manager [backend/app/core/task_manager/types.py:30-43]().

### System Architecture Diagram
The following diagram bridges the high-level Task Management concepts to the specific code entities implemented in the backend.

**Task Management Entity Map**
```mermaid
graph TD
    subgraph "Request Layer"
        R1["/tasks/{task_id}/status (task_status.py)"]
        R2["/tasks/{task_id}/result (task_status.py)"]
    end

    subgraph "Core Logic"
        TM["TaskManager (manager.py)"]
        TS["TaskStore Protocol (stores.py)"]
        DS["DeliveryStrategy (strategies.py)"]
    end

    subgraph "Storage Implementations"
        IMS["InMemoryTaskStore"]
        SAS["SqlAlchemyTaskStore"]
        DB[("GenerationTask Table (task.py)")]
    end

    subgraph "Execution Strategies"
        SDS["StreamingDeliveryStrategy"]
        APDS["AsyncPollingDeliveryStrategy"]
    end

    R1 --> TM
    R2 --> TM
    TM --> TS
    TM --> DS
    TS -- "implements" --> IMS
    TS -- "implements" --> SAS
    SAS --> DB
    DS -- "specializes" --> SDS
    DS -- "specializes" --> APDS
```
Sources: [backend/app/core/task_manager/manager.py:11-26](), [backend/app/core/task_manager/stores.py:45-54](), [backend/app/core/task_manager/strategies.py:16-21](), [backend/app/api/v1/routes/film/task_status.py:63-100]()

---

## 2. Delivery Modes

Jellyfish supports two primary `DeliveryMode` types to accommodate different AI model behaviors [backend/app/core/task_manager/types.py:18-28]():

| Mode | Description | Implementation Class |
| :--- | :--- | :--- |
| `streaming` | Used for LLM text generation or incremental updates. Uses an `AsyncIterator` to yield chunks [backend/app/models/task.py:31](). | `StreamingDeliveryStrategy` |
| `async_polling` | Used for image/video generation where the process takes seconds/minutes. Returns a `task_id` immediately [backend/app/models/task.py:32](). | `AsyncPollingDeliveryStrategy` |

### Execution Flow: Async Polling
When a task is started via `AsyncPollingDeliveryStrategy`, it wraps the execution in `asyncio.create_task` to run in the background without blocking the FastAPI request [backend/app/core/task_manager/strategies.py:81-94]().

**Background Execution Sequence**
```mermaid
sequenceDiagram
    participant API as Film API Route
    participant TM as TaskManager
    participant APDS as AsyncPollingDeliveryStrategy
    participant Store as SqlAlchemyTaskStore
    participant Worker as Background Worker

    API->>TM: create(task, mode=async_polling)
    TM->>Store: create(payload)
    Store-->>TM: TaskRecord(id=123)
    API->>TM: start(task_id=123)
    TM->>APDS: start(task)
    APDS->>Store: set_status(running)
    APDS->>Worker: asyncio.create_task(_run)
    APDS-->>TM: None
    TM-->>API: Task Started
    Note over Worker, Store: Worker updates progress 0-100
    Worker->>Store: set_result(data)
    Worker->>Store: set_status(succeeded)
```
Sources: [backend/app/core/task_manager/strategies.py:69-95](), [backend/app/core/task_manager/manager.py:53-58]()

---

## 3. Task Storage & Lifecycle

### Task Lifecycle States
Tasks progress through the following `TaskStatus` values [backend/app/core/task_manager/types.py:7-15]():
1.  **`pending`**: Task created but not yet started.
2.  **`running`**: Task is currently being processed by a worker.
3.  **`streaming`**: Active data transmission (specific to streaming mode).
4.  **`succeeded`**: Completed successfully with a result.
5.  **`failed`**: Execution halted due to an error.
6.  **`cancelled`**: Terminated by user or system.

### Storage Implementations
*   **SqlAlchemyTaskStore**: Uses the `GenerationTask` model to persist state in the database. It provides a lightweight `get_status_view` method that selects only necessary columns (`id`, `status`, `progress`, `result`, `error`, `updated_at`) to optimize high-frequency polling [backend/app/core/task_manager/stores.py:169-182]().
*   **InMemoryTaskStore**: A thread-safe dictionary-based store using `asyncio.Lock`, primarily used for unit testing [backend/app/core/task_manager/stores.py:57-61]().

Sources: [backend/app/models/task.py:21-27](), [backend/app/core/task_manager/stores.py:121-195]()

---

## 4. GenerationTaskLink Binding

To maintain a clean separation between the generic Task module and the Studio domain (Projects, Chapters, Shots), the system uses `GenerationTaskLink` [backend/app/models/task_links.py:1-7]().

### Data Structure
The `GenerationTaskLink` table acts as a bridge between a `GenerationTask` and a business entity [backend/app/models/task_links.py:28-35]():
*   **`task_id`**: Foreign key to the task [backend/app/models/task_links.py:45-50]().
*   **`resource_type`**: Type of output (e.g., `image`, `video`).
*   **`relation_type`**: Domain context (e.g., `prop`, `scene`, `shot_first_frame_prompt`).
*   **`relation_entity_id`**: The ID of the specific business object (e.g., a `Shot` ID).
*   **`status`**: Adoption status (`accepted`, `todo`, `rejected`) [backend/app/models/task_links.py:20-26]().

### Adoption Logic
The system allows "adopting" a task result via the `/task-links/adopt` endpoint. This is a one-way state transition: once a task link is marked as `accepted`, it cannot be reverted to `todo` [backend/app/api/v1/routes/film/task_status.py:103-135]().

Sources: [backend/app/models/task_links.py:37-80](), [backend/app/api/v1/routes/film/task_status.py:109-144]()

---

## 5. Extension Points

The Task Manager is designed for extensibility in three dimensions:

1.  **New Tasks**: Implement the `BaseTask` protocol (methods: `run`, `status`, `is_done`, `get_result`) [backend/app/core/task_manager/types.py:30-51]().
2.  **New Delivery Modes**: 
    *   Add a value to the `DeliveryMode` enum [backend/app/core/task_manager/types.py:18-28]().
    *   Implement a new `DeliveryStrategy` class [backend/app/core/task_manager/strategies.py:16-21]().
    *   Register the strategy in the `TaskManager` initialization [backend/app/core/task_manager/manager.py:23-25]().
3.  **New Storage Backends**: Implement the `TaskStore` protocol (e.g., for Redis or NoSQL) [backend/app/core/task_manager/stores.py:45-54]().

Sources: [backend/app/core/task_manager/manager.py:27-31](), [backend/app/core/task_manager/types.py:21-23]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- front/.env.example
- front/openapi.json
- front/src/App.tsx
- front/src/main.tsx
- front/src/mocks/handlers.ts
- front/src/pages/aiStudio/chapter/ChapterStudio.tsx
- front/src/pages/aiStudio/project/ProjectLobby.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts
- front/src/services/generated/index.ts
- front/src/services/generated/services/FilmService.ts
- front/src/services/http.ts
- front/src/services/openapi.ts
- front/src/vite-env.d.ts

</details>



The Jellyfish frontend is a modern **React 18** application built with **TypeScript** and **Ant Design**. It serves as the visual orchestration layer for the AI film production pipeline, providing specialized interfaces for project management, automated asset extraction, storyboard editing, and AI model configuration.

## Core Architecture

The application is structured as a Single Page Application (SPA) using `react-router-dom` for navigation [front/src/App.tsx:2-20](). It utilizes a centralized `MainLayout` to provide a consistent sidebar and header across all functional modules [front/src/App.tsx:27]().

### Routing & Module Hierarchy
The application is divided into several high-level modules mapped to specific URL patterns:

| Route Pattern | Component | Purpose |
|:---|:---|:---|
| `/projects` | `ProjectLobby` | High-level project list and creation [front/src/App.tsx:29](). |
| `/projects/:id` | `ProjectWorkbench` | Tabbed dashboard for a specific project [front/src/App.tsx:30](). |
| `.../chapters/:id/prep` | `ChapterPrep` | 5-step AI extraction wizard [front/src/App.tsx:31](). |
| `.../chapters/:id/studio` | `ChapterStudio` | Professional shot & storyboard editor [front/src/App.tsx:32](). |
| `/assets` | `AssetManager` | Global library for Actors, Scenes, and Props [front/src/App.tsx:34](). |
| `/models` | `ModelManagement` | AI Provider and Model configuration [front/src/App.tsx:43](). |

**Sources:** [front/src/App.tsx:23-50](), [front/src/main.tsx:13-30]()

## Code Entity Mapping

The following diagram bridges the user interface concepts to the underlying React components and Backend API services.

### UI to Code Mapping
```mermaid
graph TD
    subgraph "Browser View"
        Lobby["Project Lobby"]
        Prep["Chapter Prep Wizard"]
        Studio["Chapter Studio"]
    end

    subgraph "React Components (Code Space)"
        LobbyComp["ProjectLobby.tsx"]
        PrepComp["ChapterPrep.tsx"]
        StudioComp["ChapterStudio.tsx"]
    end

    subgraph "Backend Services (API Space)"
        ProjSvc["StudioProjectsService"]
        ChapSvc["StudioChaptersService"]
        FilmSvc["FilmService (AI Tasks)"]
    end

    Lobby --> LobbyComp
    Prep --> PrepComp
    Studio --> StudioComp

    LobbyComp -.-> ProjSvc
    PrepComp -.-> FilmSvc
    StudioComp -.-> ChapSvc
```
**Sources:** [front/src/App.tsx:6-20](), [front/src/services/generated/services/FilmService.ts:27-150]()

## Communication & Data Flow

The frontend communicates with the FastAPI backend primarily through an auto-generated TypeScript client.

1.  **OpenAPI Generation**: The client is generated from the backend's `openapi.json` using `openapi-typescript-codegen` [front/src/services/generated/index.ts:1-10]().
2.  **Service Layer**: Specific services like `FilmService` and `StudioProjectsService` provide type-safe methods for API calls [front/src/services/generated/services/FilmService.ts:27-172]().
3.  **Mocking Strategy**: For development and demonstration, the application uses **Mock Service Worker (MSW)**. When `VITE_USE_MOCK=true` is set in `.env`, MSW intercepts network requests and returns data from `front/src/mocks/data.ts` [front/src/main.tsx:72-84](), [front/.env.example:4]().

### API Integration Flow
```mermaid
sequenceDiagram
    participant UI as React Component
    participant SVC as Generated Service (e.g., FilmService)
    participant HTTP as Axios Wrapper (http.ts)
    participant MSW as MSW (Mock Layer)
    participant BE as FastAPI Backend

    UI->>SVC: Call extractEntities(...)
    SVC->>HTTP: request('/api/v1/film/...')
    
    alt is VITE_USE_MOCK == true
        HTTP->>MSW: Intercept Request
        MSW-->>UI: Return mock JSON
    else is VITE_USE_MOCK == false
        HTTP->>BE: Actual XHR/Fetch
        BE-->>UI: Return Real Data
    end
```
**Sources:** [front/src/services/http.ts:1-24](), [front/src/mocks/handlers.ts:101-155](), [front/src/services/generated/core/request.ts:26]()

## Functional Modules

### Project & Chapter Management
The **Project Management UI** handles the lifecycle of a film project, from the initial `ProjectLobby` to the `ProjectWorkbench`. It manages metadata like visual style and seed values used for consistent AI generation.
*   For details, see [Project Management UI](#4.1).

### AI Production Workflow
The core of the application is the **Chapter Preparation & Studio Workbench**. This module guides users through converting raw text into structured screenplays and visual storyboards using the `FilmService` for entity extraction and shot generation.
*   For details, see [Chapter Preparation & Studio Workbench](#4.2).

### Asset & Model Administration
Jellyfish provides extensive UIs for managing the "World Building" aspects of a project.
*   **Asset Management**: CRUD operations for characters, props, and locations. See [Asset Management UI](#4.3).
*   **AI Infrastructure**: Configuration for LLM providers (OpenAI, etc.) and prompt templates. See [Model Management, Prompt Templates & Agent Workflow UI](#4.4).

### Media Assembly
The **Video Editor & File Manager** allows users to assemble generated clips into a final sequence and manage the underlying storage.
*   For details, see [Video Editor & File Manager UI](#4.5).

### Technical Integration
The plumbing of the application, including the Axios interceptors and the OpenAPI client configuration, is detailed in the services section.
*   For details, see [Frontend Services & OpenAPI Integration](#4.6).

**Sources:** [front/src/App.tsx:6-20](), [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:164-203]()

---

# Page: Project Management UI

# Project Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- front/.env.example
- front/src/App.tsx
- front/src/main.tsx
- front/src/mocks/handlers.ts
- front/src/pages/aiStudio/chapter/ChapterStudio.tsx
- front/src/pages/aiStudio/project/ProjectLobby.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/hooks/useProjectData.ts
- front/src/pages/aiStudio/project/ProjectWorkbench/index.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/DashboardTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/EditTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/FilesTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/PlaceholderTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/PropsTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/RolesTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ScenesTab.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/tabs/SettingsTab.tsx
- front/src/services/http.ts
- front/src/services/openapi.ts
- front/src/vite-env.d.ts

</details>



The Project Management UI serves as the central hub for the Jellyfish platform, facilitating the transition from high-level project organization to granular chapter production. It is primarily composed of the `ProjectLobby` for cross-project management and the `ProjectWorkbench`, a tabbed dashboard for deep-diving into specific film projects.

## Project Lobby

The `ProjectLobby` is the entry point of the application, mapped to the `/projects` route [front/src/App.tsx:29-29](). It displays a list of all existing film projects and provides the interface for initializing new ones.

## Project Workbench

The `ProjectWorkbench` [front/src/pages/aiStudio/project/ProjectWorkbench/index.tsx:27-27]() is the primary workspace for a selected project. It uses a tabbed navigation system to organize various aspects of film production, from asset management to final editing.

### URL-Synced Tab State
The workbench implements a robust state synchronization mechanism between the UI and the browser's URL using `useSearchParams` [front/src/pages/aiStudio/project/ProjectWorkbench/index.tsx:30-33]().
- **Persistence**: The `tab` query parameter determines the active view (e.g., `?tab=chapters`).
- **Initialization**: If no tab is specified, it defaults to the `dashboard` [front/src/pages/aiStudio/project/ProjectWorkbench/index.tsx:32-33]().
- **Navigation**: Switching tabs updates the URL via `setTabInUrl`, ensuring that the browser's back/forward buttons work as expected [front/src/pages/aiStudio/project/ProjectWorkbench/index.tsx:58-67]().

### Workbench Tab Architecture

| Tab Key | Component | Purpose |
| :--- | :--- | :--- |
| `dashboard` | `DashboardTab` | High-level statistics, project progress, and quick-start actions. |
| `chapters` | `ChaptersTab` | CRUD for episodes/chapters and entry points to "Prep" and "Studio" workflows. |
| `roles` | `RolesTab` | Shortcut to Character/Actor asset management. |
| `scenes` | `ScenesTab` | Shortcut to Scene/Location asset management. |
| `props` | `PropsTab` | Shortcut to Prop/Costume asset management. |
| `files` | `FilesTab` | Shortcut to generated media assets. |
| `edit` | `EditTab` | Shortcut to the multi-track video editor. |
| `settings` | `SettingsTab` | Project-specific configurations and style settings. |

**Sources**: [front/src/pages/aiStudio/project/ProjectWorkbench/index.tsx:101-109](), [front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx:12-12]()

### Data Flow & Optimistic Updates
The workbench utilizes custom hooks to manage data fetching from the `StudioProjectsService` and `StudioChaptersService`.

- **useProject**: Fetches metadata for the current project [front/src/pages/aiStudio/project/ProjectWorkbench/hooks/useProjectData.ts:61-61]().
- **useChapters**: Manages the list of chapters and provides `patchChapterLocal` for optimistic UI updates [front/src/pages/aiStudio/project/ProjectWorkbench/hooks/useProjectData.ts:94-100]().

#### Data Synchronization Diagram
This diagram illustrates how the Workbench components interact with the generated service layer and the backend API.

```mermaid
graph TD
    subgraph "Frontend UI (React)"
        PW["ProjectWorkbench [index.tsx]"]
        CT["ChaptersTab [ChaptersTab.tsx]"]
        DT["DashboardTab [DashboardTab.tsx]"]
    end

    subgraph "Hooks & State"
        UP["useProject()"]
        UC["useChapters()"]
        PCL["patchChapterLocal()"]
    end

    subgraph "Generated Services"
        SPS["StudioProjectsService"]
        SCS["StudioChaptersService"]
    end

    subgraph "Backend (FastAPI)"
        API["/api/v1/studio/*"]
    end

    PW --> UP
    PW --> UC
    CT --> UC
    UC -- "Calls" --> SCS
    UP -- "Calls" --> SPS
    SCS -- "HTTP GET/POST" --> API
    SPS -- "HTTP GET" --> API
    CT -- "Optimistic Update" --> PCL
```
**Sources**: [front/src/pages/aiStudio/project/ProjectWorkbench/hooks/useProjectData.ts:1-133](), [front/src/pages/aiStudio/project/ProjectWorkbench/index.tsx:35-36]()

## Chapter Management Workflow

The `ChaptersTab` [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx:15-15]() is the core of the production pipeline. It manages the lifecycle of individual episodes.

### Chapter Creation
Chapters can be created via a modal that accepts a title and optional raw script text [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx:145-174]().
1. **ID Generation**: A unique ID is generated using `newId('c')` [front/src/pages/aiStudio/project/ProjectWorkbench/hooks/useProjectData.ts:8-13]().
2. **Index Calculation**: The system automatically increments the chapter index based on existing chapters [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx:54-54]().
3. **API Submission**: Data is sent to `StudioChaptersService.createChapterApiV1StudioChaptersPost` [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx:55-66]().

### Chapter Transitions
From the chapter list, users can navigate to two specialized interfaces:
- **Prep Mode**: Navigates to `/projects/:projectId/chapters/:chapterId/prep` [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx:116-116](). This is for AI-assisted script analysis and entity extraction.
- **Studio Mode**: Navigates to `/projects/:projectId/chapters/:chapterId/studio` [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx:124-124](). This is for shot generation and frame direction.

### Workflow State Diagram
This diagram maps the UI navigation to the underlying code routes and components.

```mermaid
stateDiagram-v2
    [*] --> ProjectLobby: "/projects"
    ProjectLobby --> ProjectWorkbench: "/projects/:projectId"
    
    state ProjectWorkbench {
        [*] --> DashboardTab: "?tab=dashboard"
        DashboardTab --> ChaptersTab: "onSelectTab('chapters')"
        ChaptersTab --> PrepMode: "navigate(getChapterPrepPath)"
        ChaptersTab --> StudioMode: "navigate(getChapterStudioPath)"
    }

    state "ChapterPrep [ChapterPrep.tsx]" as PrepMode
    state "ChapterStudio [ChapterStudio.tsx]" as StudioMode

    PrepMode --> StudioMode: "Next Step"
    StudioMode --> ProjectWorkbench: "Return"
```
**Sources**: [front/src/App.tsx:29-32](), [front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts:1-10](), [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/ChaptersTab.tsx:108-130]()

## Dashboard and Analytics

The `DashboardTab` [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/DashboardTab.tsx:9-9]() provides a snapshot of the project's health using `Ant Design` statistics components.

- **Progress Tracking**: Displays overall project progress as a percentage, calculated from completed shots versus total storyboard counts [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/DashboardTab.tsx:30-31]().
- **Asset Health**: Shows coverage for Roles, Scenes, and Props [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/DashboardTab.tsx:149-172]().
- **Quick Actions**: Dynamically identifies the `latestInProgressChapter` (status: `shooting`) to provide a one-click "Continue Shooting" button [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/DashboardTab.tsx:17-17](), [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/DashboardTab.tsx:49-59]().

**Sources**: [front/src/pages/aiStudio/project/ProjectWorkbench/tabs/DashboardTab.tsx:30-91]()

---

# Page: Chapter Preparation & Studio Workbench

# Chapter Preparation & Studio Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- front/src/App.tsx
- front/src/mocks/handlers.ts
- front/src/pages/aiStudio/chapter/ChapterPrep.tsx
- front/src/pages/aiStudio/chapter/ChapterStudio.tsx
- front/src/pages/aiStudio/chapter/components/ChapterRawTextEditorModal.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts

</details>



The Chapter workflow in Jellyfish is divided into two primary phases: **Chapter Preparation**, a wizard-based pipeline for transforming raw text into structured cinematic entities, and **Chapter Studio**, a high-fidelity workbench for shot-level editing and asset generation.

## Chapter Preparation Wizard

The `ChapterPrep` component implements a five-step pipeline designed to bridge the gap between a literary script and a structured storyboard. It utilizes the `StudioChaptersService` to persist text and entity data.

### Five-Step Pipeline Implementation
1.  **Text Ingestion**: Users input or edit the `raw_text`. The `ChapterRawTextEditorModal` [front/src/pages/aiStudio/chapter/components/ChapterRawTextEditorModal.tsx:22-32]() allows for "Smart Simplify" (condensing text for LLM efficiency) and provides a "Compare Mode" to view raw vs. condensed versions [front/src/pages/aiStudio/chapter/components/ChapterRawTextEditorModal.tsx:208-220]().
2.  **Entity Extraction**: Invokes AI skills to identify roles, scenes, and props. The UI manages state for `extracting` and displays results in a review tab [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:196-199]().
3.  **Asset Drafting**: Users review and refine the extracted entities (e.g., `SceneDraft`, `RoleDraft`). This step allows binding extracted entities to existing project assets via `pickFromAssetsOpen` [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:230-231]().
4.  **Storyboard Generation**: Converts the refined script into a sequence of `StoryboardSuggestion` items, each containing actions, duration, and associated entities [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:47-59]().
5.  **Finalization**: Converts the drafts into permanent `Shot` and `ShotDetail` records in the database, transitioning the chapter status from `draft` to `shooting` [front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx:52-56]().

### Data Flow: Text to Entities
The following diagram illustrates how natural language text is transformed into code entities through the `ChapterPrep` state machine.

**Diagram: Script to Entity Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["raw_text (Script)"]
        B["condensed_text (Simplified)"]
    end

    subgraph "Frontend State (ChapterPrep.tsx)"
        C["ExtractResults"]
        D["RoleDraft / SceneDraft"]
        E["StoryboardDraft"]
    end

    subgraph "Backend API (StudioChaptersService)"
        F["updateChapterApiV1StudioChaptersChapterIdPatch"]
        G["ChapterRead (Persistence)"]
    end

    A -->|"ChapterRawTextEditorModal"| B
    B -->|"extractMock / AI Skill"| C
    C -->|"Mapping"| D
    D -->|"User Review"| E
    E -->|"handleSave"| F
    F --> G
```
Sources: [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:92-97](), [front/src/pages/aiStudio/chapter/components/ChapterRawTextEditorModal.tsx:112-142]()

---

## Chapter Studio Workbench

The `ChapterStudio` component [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:164]() is a three-column interface for granular control over a chapter's visual production.

### Layout & Interface Logic
The workbench uses a flexible layout managed by `useLocalStoragePrefs` [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:122-162](), which persists panel widths and inspector states to `localStorage` under the key `jellyfish_chapter_studio_layout_v1`.

*   **Left Column (Shot List)**: A vertical list of `StudioShot` items. Supports drag-and-drop reordering via the `reorder` utility [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:94-99]().
*   **Center Column (Preview/Stage)**: Displays the primary visual for the selected shot. It includes a video player with `playbackRate` control and `loopCurrent` toggles [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:183-185]().
*   **Right Column (Inspector)**: Detailed editing of `ShotDetail`. It features two modes: `push` (resizes center) and `overlay` (floats over center) [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:69-70]().

### Shot Management & Multi-Version Images
`ChapterStudio` tracks both a single `selectedShotId` and a selection array `selectedShotIds` for batch operations [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:171-172]().
*   **Version Management**: The `frameTab` state [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:182]() allows switching between `head` (first frame), `keyframes`, and `tail` (last frame) for video generation consistency.
*   **Auto-Save Throttle**: To prevent excessive API calls, changes in the Inspector are managed via `saveTimerRef` [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:180](). Updates are debounced before calling the backend.

### Technical Entity Mapping
This diagram bridges the UI concepts in the Studio to the underlying data models defined in the mock and service layers.

**Diagram: Studio Workbench Entity Mapping**
```mermaid
graph LR
    subgraph "UI Component (ChapterStudio.tsx)"
        U1["ShotList Column"]
        U2["Inspector Panel"]
        U3["Preview Area"]
    end

    subgraph "Data Entities (data.ts / generated)"
        E1["StudioShot (Enriched Shot)"]
        E2["ShotDetail"]
        E3["ChapterRead"]
    end

    subgraph "Service Layer"
        S1["api.shots.list"]
        S2["StudioChaptersService.getChapter..."]
    end

    U1 -->|"Maps to"| E1
    U2 -->|"Edits"| E2
    U3 -->|"Displays"| E3
    
    E1 -.->|"Fetched by"| S1
    E3 -.->|"Fetched by"| S2
```
Sources: [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:72-77](), [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:204-209](), [front/src/mocks/handlers.ts:204-225]()

### Key Functions & State
| Feature | Function/State | File Reference |
| :--- | :--- | :--- |
| **Shot Reordering** | `reorder(shots, start, end)` | [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:94-99]() |
| **Persistence** | `LAYOUT_STORAGE_KEY` | [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:88]() |
| **Data Fetching** | `loadShots()` | [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:204-224]() |
| **Status Mapping** | `chapterStatusMap` | [front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx:52-56]() |

Sources: [front/src/pages/aiStudio/chapter/ChapterStudio.tsx](), [front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx]()

---

# Page: Asset Management UI

# Asset Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- front/.eslintrc.json
- front/package.json
- front/src/pages/aiStudio/assets/ActorAssetEditPage.tsx
- front/src/pages/aiStudio/assets/AssetManager.tsx
- front/src/pages/aiStudio/assets/CostumeAssetEditPage.tsx
- front/src/pages/aiStudio/assets/PropAssetEditPage.tsx
- front/src/pages/aiStudio/assets/SceneAssetEditPage.tsx
- front/src/pages/aiStudio/assets/assetAdapters.ts
- front/src/pages/aiStudio/assets/components/AssetEditPageBase.tsx
- front/src/pages/aiStudio/assets/components/DisplayImageCard.tsx
- front/src/pages/aiStudio/assets/tabs/ActorsTab.tsx
- front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx
- front/src/pages/aiStudio/assets/tabs/CostumesTab.tsx
- front/src/pages/aiStudio/assets/tabs/PropsTab.tsx
- front/src/pages/aiStudio/assets/tabs/ScenesTab.tsx
- front/src/pages/aiStudio/assets/utils.ts

</details>



The Asset Management UI provides a centralized interface for managing the visual entities used across film projects, including Actors, Scenes, Props, and Costumes. It supports full CRUD (Create, Read, Update, Delete) operations, image previewing, and deep integration with the AI generation pipeline through dedicated asset edit pages.

## AssetManager Overview

The `AssetManager` component serves as the primary entry point for asset administration. It uses a tabbed interface to organize different asset categories and synchronizes the active tab state with the URL query parameters for persistence and deep linking [front/src/pages/aiStudio/assets/AssetManager.tsx:16-46]().

### Tab State Management
The UI supports four primary asset types, mapped to the following keys:
- `actor`: Actor images and character profiles.
- `scene`: Environmental settings and backgrounds.
- `prop`: Objects and items.
- `costume`: Clothing and wearable assets.

The `AssetManager` uses `useSearchParams` to ensure that refreshing the page or sharing the link preserves the user's current view [front/src/pages/aiStudio/assets/AssetManager.tsx:17-20]().

**Sources:**
- [front/src/pages/aiStudio/assets/AssetManager.tsx:9-68]()

---

## Generic AssetTypeTab Component

The `AssetTypeTab` is a highly reusable higher-order component that standardizes the management workflow for any asset type [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:44-58](). It abstracts away pagination, searching, and modal-based editing.

### Data Flow and Normalization
Before display, assets are processed by `normalizeAsset`, which ensures that thumbnail paths are converted into full URLs using `resolveAssetUrl` [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:24-29]().

Tags are handled as a comma-separated string in the UI and normalized into a clean string array before being sent to the backend via `normalizeTags` [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:8-13]().

### Pagination and Search
The component maintains local state for `page`, `pageSize`, and `search` [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:61-64](). 
- **Search**: Triggered via `Input.Search`. It resets the page to 1 and calls the provided `listAssets` function [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:205-215]().
- **Pagination**: Uses Ant Design's `Pagination` component to trigger the `load` function when page indices change [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:94-97]().

### CRUD Implementation
The component delegates actual API calls to the parent through a set of functional props:

| Prop | Purpose |
| :--- | :--- |
| `listAssets` | Fetches a paginated list of assets based on query and page params [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:53](). |
| `createAsset` | Sends a POST request to create a new asset record [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:54](). |
| `updateAsset` | Sends a PATCH request to modify an existing asset [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:55](). |
| `deleteAsset` | Sends a DELETE request and refreshes the list [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:56](). |

**Sources:**
- [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:1-202]()
- [front/src/pages/aiStudio/assets/utils.ts]()

---

## Asset Type Implementations

Each specific asset tab (Actors, Scenes, Props, Costumes) wraps the `AssetTypeTab` and provides the specific `StudioAssetsService` calls.

### Entity Relationship Diagram (UI to Service)

The following diagram illustrates how the generic UI components map to the generated API client services.

```mermaid
graph TD
    subgraph "UI Layer"
        AM["AssetManager"]
        AT["AssetTypeTab"]
    end

    subgraph "Concrete Tabs"
        ActorsTab["ActorsTab"]
        ScenesTab["ScenesTab"]
        PropsTab["PropsTab"]
        CostumesTab["CostumesTab"]
    end

    subgraph "API Service (generated)"
        SAS["StudioAssetsService"]
    end

    AM --> ActorsTab
    AM --> ScenesTab
    AM --> PropsTab
    AM --> CostumesTab

    ActorsTab --> AT
    ScenesTab --> AT
    PropsTab --> AT
    CostumesTab --> AT

    ActorsTab -- "listActorImagesApiV1..." --> SAS
    ScenesTab -- "listScenesApiV1..." --> SAS
    PropsTab -- "listPropsApiV1..." --> SAS
    CostumesTab -- "listCostumesApiV1..." --> SAS
```

**Sources:**
- [front/src/pages/aiStudio/assets/tabs/ActorsTab.tsx:13-35]()
- [front/src/pages/aiStudio/assets/tabs/ScenesTab.tsx:13-31]()
- [front/src/pages/aiStudio/assets/tabs/PropsTab.tsx:13-31]()
- [front/src/pages/aiStudio/assets/tabs/CostumesTab.tsx:13-31]()

---

## Asset Edit Pages

While the `AssetTypeTab` handles basic metadata (name, description, tags), the system provides dedicated edit pages for deep asset configuration, such as managing multiple generated image versions or fine-tuning AI generation parameters.

### Component Structure
The edit pages are built upon `AssetEditPageBase`, which provides the layout and state management for individual asset entities. Each page uses an "adapter" from `assetAdapters.ts` to map specific asset fields to the base component [front/src/pages/aiStudio/assets/assetAdapters.ts]().

| Page Component | Route | Adapter Key |
| :--- | :--- | :--- |
| `ActorAssetEditPage` | `/assets/actors/:actorImageId/edit` | `actor` [front/src/pages/aiStudio/assets/ActorAssetEditPage.tsx:12]() |
| `SceneAssetEditPage` | `/assets/scenes/:sceneId/edit` | `scene` [front/src/pages/aiStudio/assets/SceneAssetEditPage.tsx:12]() |
| `PropAssetEditPage` | `/assets/props/:propId/edit` | `prop` [front/src/pages/aiStudio/assets/PropAssetEditPage.tsx:9]() |
| `CostumeAssetEditPage` | `/assets/costumes/:costumeId/edit` | `costume` [front/src/pages/aiStudio/assets/CostumeAssetEditPage.tsx:9]() |

### Workflow Diagram: Asset Edit Navigation

```mermaid
sequenceDiagram
    participant User
    participant Tab as AssetTypeTab
    participant Nav as useNavigate
    participant EditPage as AssetEditPageBase

    User->>Tab: Click "Edit" Icon
    Tab->>Tab: onEditAsset(asset)
    Note over Tab: e.g., in ActorsTab.tsx
    Tab->>Nav: navigate("/assets/actors/{id}/edit")
    Nav->>EditPage: Mount ActorAssetEditPage
    EditPage->>EditPage: Load data using assetAdapters.actor
```

**Sources:**
- [front/src/pages/aiStudio/assets/ActorAssetEditPage.tsx:9-21]()
- [front/src/pages/aiStudio/assets/SceneAssetEditPage.tsx:9-21]()
- [front/src/pages/aiStudio/assets/PropAssetEditPage.tsx:6-18]()
- [front/src/pages/aiStudio/assets/CostumeAssetEditPage.tsx:6-18]()
- [front/src/pages/aiStudio/assets/components/AssetEditPageBase.tsx]()

---

## Key Functions and Helpers

### Tag Normalization
`normalizeTags(input: string)`: Splits input by commas (English/Chinese) or newlines, trims whitespace, and removes empty strings to ensure clean data for the backend [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:8-13]().

### View Count Clamping
`clampViewCount(value: number | null)`: Ensures the `view_count` (used for priority or visual weighting) stays within a valid range of 0 to 4 and is always an integer [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:31-34]().

### Image Preview
The UI includes a `previewOpen` state and a `Modal` containing the full-resolution image. This is triggered by clicking on the asset thumbnail in the card view [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:73-76, 191-200]().

**Sources:**
- [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:8-34]()
- [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:191-200]()

---

# Page: Model Management, Prompt Templates & Agent Workflow UI

# Model Management, Prompt Templates & Agent Workflow UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/v1/routes/health.py
- backend/app/api/v1/routes/llm.py
- backend/app/api/v1/routes/studio/prompts.py
- backend/app/schemas/common.py
- backend/app/schemas/llm.py
- front/src/mocks/data.ts
- front/src/pages/aiStudio/models/ModelManagement.tsx
- front/src/pages/aiStudio/models/ModelsTab.tsx
- front/src/pages/aiStudio/models/ProvidersTab.tsx
- front/src/pages/aiStudio/models/SettingsTab.tsx
- front/src/pages/aiStudio/models/constants.ts
- front/src/pages/aiStudio/prompts/PromptTemplateManager.tsx
- front/src/services/aiStudioApi.ts

</details>



This page documents the administrative and configuration interfaces for the Jellyfish AI platform. These modules allow technical users to manage LLM providers, configure specific AI models, maintain a library of prompt templates, and define the workflows for AI agents.

## Model Management

The Model Management interface is a centralized hub for configuring the LLM backbone of the studio. It is implemented as a tabbed interface within `ModelManagement.tsx` [front/src/pages/aiStudio/models/ModelManagement.tsx:7-35]().

### 1. Providers Tab
This section manages the API connectivity to different LLM vendors (e.g., OpenAI, Volcengine). 
- **Data Flow**: The UI interacts with `LlmService.listProvidersApiV1LlmProvidersGet` [backend/app/api/v1/routes/llm.py:37-69]() to fetch and display provider status, base URLs, and metadata.
- **Security**: Sensitive fields like `api_key` and `api_secret` are accepted during creation/update [backend/app/schemas/llm.py:25-31]() but are explicitly excluded from the `ProviderRead` schema [backend/app/schemas/llm.py:47-54]() to prevent exposure in the frontend.

### 2. Models Tab
The `ModelsTab` [front/src/pages/aiStudio/models/ModelsTab.tsx:46-52]() provides a categorized view of available models (Text, Image, Video).
- **Default Logic**: Each category (defined by `ModelCategoryKey` [backend/app/models/llm.py:12]()) can have exactly one default model. Setting a model as default via the UI triggers a backend operation that clears existing defaults for that category [front/src/pages/aiStudio/models/ModelsTab.tsx:172-186]().
- **Hyperparameters**: Models support a `params` JSON field [backend/app/schemas/llm.py:62](), allowing users to specify model-specific settings like temperature or top_p directly in the UI [front/src/pages/aiStudio/models/ModelsTab.tsx:118-125]().

### 3. Settings Tab
The `SettingsTab` [front/src/pages/aiStudio/models/SettingsTab.tsx:6-117]() manages singleton global configurations stored in the `ModelSettings` table [backend/app/models/llm.py:12]().
- **Global Defaults**: Allows selecting system-wide default models for text, image, and video tasks [front/src/pages/aiStudio/models/SettingsTab.tsx:75-95]().
- **Execution Params**: Configures `api_timeout` and system `log_level` [backend/app/schemas/llm.py:94-102]().

**Sources:** `front/src/pages/aiStudio/models/ModelManagement.tsx`, `front/src/pages/aiStudio/models/ModelsTab.tsx`, `front/src/pages/aiStudio/models/SettingsTab.tsx`, `backend/app/api/v1/routes/llm.py`, `backend/app/schemas/llm.py`.

---

## Prompt Template Manager

The `PromptTemplateManager` [front/src/pages/aiStudio/prompts/PromptTemplateManager.tsx:113]() is a specialized CRUD interface for managing the natural language instructions used by the AI agents.

### Category Tree & Organization
Templates are organized into a hierarchical tree based on their `PromptCategory` [backend/app/api/v1/routes/studio/prompts.py:33-52]().
- **Grouping**: The frontend maps raw categories (e.g., `actor_image_front`) into logical groups like "Character Appearance" or "Frame Generation" using `getGroupKey` [front/src/pages/aiStudio/prompts/PromptTemplateManager.tsx:100-111]().
- **System Constraints**: Templates marked as `is_system=True` represent core platform logic. The backend enforces a strict "read-only" policy for these records, returning a `403 Forbidden` on update or delete attempts [backend/app/api/v1/routes/studio/prompts.py:194-195]().

### Data Interaction Diagram

Title: Prompt Template Lifecycle and Constraints
```mermaid
graph TD
    subgraph "Frontend (React)"
        PTM["PromptTemplateManager"]
        Form["Template Editor Form"]
    end

    subgraph "Backend API (FastAPI)"
        Route["/api/v1/studio/prompts"]
        ClearDef["_clear_category_default"]
    end

    subgraph "Database (SQLAlchemy)"
        Table["PromptTemplate Table"]
    end

    PTM -- "GET list" --> Route
    Form -- "POST/PATCH (is_default=true)" --> Route
    Route -- "Update siblings" --> ClearDef
    ClearDef -- "SQL UPDATE" --> Table
    Route -- "Enforce is_system check" --> Table
```
**Sources:** `front/src/pages/aiStudio/prompts/PromptTemplateManager.tsx`, `backend/app/api/v1/routes/studio/prompts.py`, `backend/app/models/studio.py`.

---

## Agent Workflow UI

The Agent Management interface allows users to configure high-level AI behaviors, bridging the gap between raw models and specific studio tasks (like plot extraction or storyboard generation).

### Agent Configuration
Agents are defined by their `AgentTypeKey` [front/src/mocks/data.ts:125](), which dictates their role in the pipeline (e.g., `plot`, `character`, `scene`).
- **Persistence**: Managed via `front/src/services/aiStudioApi.ts` [front/src/services/aiStudioApi.ts:43-50](), agents are stored as entities that link specific prompt templates to execution logic.
- **Workflow Binding**: In the UI, an agent is often associated with a "Default" status. When a studio task (e.g., "Extract Entities") is triggered, the system looks up the default agent for that `AgentTypeKey` to determine which prompt and model to use.

### Code Entity Association

Title: Agent to Model/Prompt Mapping
```mermaid
graph LR
    subgraph "UI Component Space"
        AM["AgentManagement"]
        AE["AgentEdit"]
    end

    subgraph "Code Entity Space (Backend)"
        direction TB
        S_Agent["Agent (Schema/Model)"]
        S_Prompt["PromptTemplate (Model)"]
        S_Model["Model (Model)"]
        S_Prov["Provider (Model)"]
    end

    AM -- "uses" --> S_Agent
    AE -- "configures" --> S_Agent
    S_Agent -- "references" --> S_Prompt
    S_Agent -- "references" --> S_Model
    S_Model -- "belongs to" --> S_Prov
```

### Implementation Details
- **CRUD Operations**: Handled via `StudioPromptsService` for prompts and a generic agent service for agents [front/src/pages/aiStudio/prompts/PromptTemplateManager.tsx:5-6]().
- **Validation**: The backend ensures that only one template per category is marked as default using `_clear_category_default` [backend/app/api/v1/routes/studio/prompts.py:55-68](). Similarly, the `LlmService` manages the singleton `ModelSettings` to ensure system-wide consistency [backend/app/api/v1/routes/llm.py:228-245]().

**Sources:** `front/src/services/aiStudioApi.ts`, `front/src/mocks/data.ts`, `backend/app/api/v1/routes/llm.py`, `backend/app/api/v1/routes/studio/prompts.py`.

---

# Page: Video Editor & File Manager UI

# Video Editor & File Manager UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/utils.py
- backend/app/api/v1/routes/studio/chapters.py
- backend/app/api/v1/routes/studio/projects.py
- backend/app/api/v1/routes/studio/timeline.py
- front/src/App.tsx
- front/src/mocks/handlers.ts
- front/src/pages/aiStudio/chapter/ChapterStudio.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts
- front/src/services/generated/services/StudioFilesService.ts

</details>



The Video Editor and File Manager components provide the final assembly and asset management capabilities of the Jellyfish AI Short Drama Studio. While the **Chapter Studio** focuses on individual shot generation and refinement, the **Video Editor** facilitates project-wide multi-track assembly, and the **File Manager** acts as a centralized repository for all generated and uploaded assets.

## Video Editor Interface

The Video Editor is accessible via the Project Workbench under the "Edit" tab or through a direct project route [front/src/App.tsx:33-33](). It is designed for multi-track assembly of clips generated during the AI production pipeline.

### Timeline & Clip Data Model
The editor operates on a timeline structure where assets (video, audio, images) are represented as `TimelineClip` entities. Although the backend implementation for timeline persistence is currently a shell [backend/app/api/v1/routes/studio/timeline.py:1-7](), the frontend utilizes a structured data model for client-side state and mock interactions.

| Entity | Role | Key Properties |
| :--- | :--- | :--- |
| **Timeline** | Container for all tracks. | `projectId`, `duration`, `tracks[]` |
| **Track** | Vertical layer for clips. | `id`, `type` (Video/Audio/Text), `index` |
| **TimelineClip** | Atomic unit of media on the timeline. | `id`, `assetId`, `startTime`, `duration`, `trackId` |

### Editor Workflow
1.  **Asset Loading**: The editor fetches generated assets (shots from various chapters) to populate the clip library.
2.  **Assembly**: Users drag clips onto the multi-track timeline.
3.  **Preview**: A real-time preview player allows for scrubbing through the assembled sequence.
4.  **Export**: The final sequence can be exported, triggering a backend process to render the composition.

**Sources:** [front/src/pages/aiStudio/editor/VideoEditor.tsx:1-20](), [front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx:48-48](), [front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts:13-15]()

---

## File Manager

The File Manager provides a centralized interface for managing all project-related binary assets, including generated AI videos, uploaded reference images, and background music.

### Implementation & API Integration
The File Manager UI [front/src/pages/aiStudio/files/FileManager.tsx:1-20]() communicates with the backend via the `StudioFilesService` [front/src/services/generated/services/StudioFilesService.ts:14-14]().

Key functionalities include:
*   **File Listing**: Displays files with metadata (name, MIME type, size, creation date) using pagination [front/src/services/generated/services/StudioFilesService.ts:20-50]().
*   **Tag Filtering**: Supports filtering files by keywords or categories [front/src/services/generated/services/StudioFilesService.ts:30-30]().
*   **Upload/Download**: Direct integration with S3-compatible storage for binary data [front/src/services/generated/services/StudioFilesService.ts:123-163]().
*   **Metadata Management**: Updating file names or descriptions [front/src/services/generated/services/StudioFilesService.ts:77-96]().

### Data Flow: Asset to File Manager
Generated video assets from the `ChapterStudio` workflow [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:164-200]() flow into the File Manager as `FileItem` records once the generation task completes and the asset is persisted to object storage.

**Sources:** [front/src/services/generated/services/StudioFilesService.ts:1-186](), [front/src/App.tsx:40-40]()

---

## System Architecture: Editor & File Flow

The following diagram illustrates how generated video assets move from the AI generation pipeline into the File Manager and subsequently into the Video Editor timeline.

### Asset Lifecycle Diagram
```mermaid
graph TD
    subgraph "Generation Space"
        A["ChapterStudio (UI)"] -- "Triggers Task" --> B["Film API /tasks"]
        B -- "Saves Asset" --> C["S3 Object Storage"]
    end

    subgraph "Storage & Metadata"
        C -- "Links to" --> D["FileItem (DB Model)"]
        E["StudioFilesService"] -- "Reads" --> D
    end

    subgraph "Editor Space"
        F["FileManager (UI)"] -- "Lists" --> E
        G["VideoEditor (UI)"] -- "Import Asset" --> F
        G -- "Timeline State" --> H["TimelineClip Model"]
    end

    [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:164-200] --> A
    [front/src/services/generated/services/StudioFilesService.ts:14-14] --> E
    [front/src/pages/aiStudio/editor/VideoEditor.tsx:1-20] --> G
```
**Sources:** [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:164-200](), [front/src/services/generated/services/StudioFilesService.ts:14-14](), [front/src/pages/aiStudio/editor/VideoEditor.tsx:1-20]()

---

## Code Entities & UI Mapping

The following table and diagram bridge the UI components to their corresponding backend services and data models.

### UI to Code Mapping
| UI Component | Route Pattern | Service Class | Backend Router |
| :--- | :--- | :--- | :--- |
| **Project Lobby** | `/projects` | `StudioProjectsService` | `studio/projects.py` |
| **File Manager** | `/files` | `StudioFilesService` | `studio/files.py` |
| **Video Editor** | `/projects/:id/editor` | N/A (Client-side/Shell) | `studio/timeline.py` |

### Code Entity Relationship Diagram
```mermaid
classDiagram
    class "StudioFilesService" {
        +listFilesApiApiV1StudioFilesGet()
        +uploadFileApiApiV1StudioFilesUploadPost()
        +downloadFileApiApiV1StudioFilesFileIdDownloadGet()
    }
    class "FileRead" {
        +string id
        +string name
        +string mime_type
        +integer size
    }
    class "VideoEditor" {
        +projectId: string
        +clips: TimelineClip[]
        +loadAssets()
    }
    class "TimelineClip" {
        +string id
        +string assetId
        +number startTime
        +number duration
    }

    "StudioFilesService" ..> "FileRead" : returns
    "VideoEditor" --> "TimelineClip" : manages
    "TimelineClip" ..> "FileRead" : references asset
```
**Sources:** [front/src/services/generated/services/StudioFilesService.ts:14-185](), [front/src/pages/aiStudio/editor/VideoEditor.tsx:1-20](), [front/src/App.tsx:23-50]()

---

## Technical Details: File Management Utilities

The backend utilizes standardized utilities for filtering and paginating file and project lists, ensuring consistent UI behavior across the File Manager and Project Lobby.

*   **Keyword Filtering**: The `apply_keyword_filter` function [backend/app/api/utils.py:22-36]() uses SQL `ILIKE` patterns to search through file names or project descriptions.
*   **Pagination**: The `paginate` helper [backend/app/api/utils.py:53-67]() calculates offsets and total counts for the `ApiResponse_PaginatedData_FileRead__` schema [front/src/services/generated/services/StudioFilesService.ts:8-8]().
*   **Sorting**: The `apply_order` function [backend/app/api/utils.py:39-50]() dynamically applies `ORDER BY` clauses based on allowed fields defined in the routers (e.g., `PROJECT_ORDER_FIELDS` [backend/app/api/v1/routes/studio/projects.py:21-21]()).

**Sources:** [backend/app/api/utils.py:1-68](), [backend/app/api/v1/routes/studio/projects.py:21-41](), [backend/app/api/v1/routes/studio/chapters.py:17-52]()

---

# Page: Frontend Services & OpenAPI Integration

# Frontend Services & OpenAPI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- front/.env.example
- front/openapi.json
- front/src/main.tsx
- front/src/pages/aiStudio/project/ProjectLobby.tsx
- front/src/services/filmTaskLinks.ts
- front/src/services/generated/index.ts
- front/src/services/generated/models/ActorImageImageRead.ts
- front/src/services/generated/models/AssetImageCreate.ts
- front/src/services/generated/models/AssetImageUpdate.ts
- front/src/services/generated/models/CharacterImageRead.ts
- front/src/services/generated/models/CostumeImageRead.ts
- front/src/services/generated/models/PropImageRead.ts
- front/src/services/generated/models/SceneImageRead.ts
- front/src/services/generated/models/StudioImageTaskRequest.ts
- front/src/services/generated/services/FilmService.ts
- front/src/services/generated/services/StudioCastService.ts
- front/src/services/generated/services/StudioImageTasksService.ts
- front/src/services/generated/services/StudioShotFrameImagesService.ts
- front/src/services/http.ts
- front/src/services/openapi.ts
- front/src/vite-env.d.ts

</details>



This page documents the communication layer between the Jellyfish React frontend and the FastAPI backend. The system utilizes a generated service layer based on the OpenAPI specification, supplemented by custom wrappers for HTTP handling, task polling, and development-time mocking.

## Architecture Overview

The frontend service layer is structured to provide type-safe access to all backend endpoints while abstracting away the complexities of manual fetch/axios calls.

### Data Flow & Entity Mapping

The following diagram illustrates how a frontend request flows from a React component through the generated services to the backend, and how entities are mapped.

**Frontend Request Flow**
```mermaid
graph TD
    subgraph "React UI Space"
        A["ProjectLobby.tsx"] -- "calls" --> B["StudioProjectsService"]
    end

    subgraph "Generated Service Space"
        B -- "uses" --> C["OpenAPI Configuration"]
        B -- "executes" --> D["__request (axios wrapper)"]
    end

    subgraph "Backend API Space"
        E["/api/v1/studio/projects"] -- "returns" --> F["ProjectRead (JSON)"]
    end

    D -- "HTTP GET" --> E
    F -- "Type Cast" --> G["ProjectRead (TS Interface)"]
    G -- "toUIProject()" --> H["UI Project State"]
```
Sources: [front/src/pages/aiStudio/project/ProjectLobby.tsx:101-106](), [front/src/services/generated/services/FilmService.ts:39-47]()

## Generated Service Layer

The core of the frontend communication is located in `front/src/services/generated/`. This code is automatically generated from the backend's `openapi.json` using `openapi-typescript-codegen`.

### Key Components
- **`services/`**: Contains static classes for each API tag (e.g., `FilmService`, `StudioProjectsService`, `StudioCastService`). These classes contain methods corresponding to backend routes [front/src/services/generated/services/FilmService.ts:27-191]().
- **`models/`**: Contains TypeScript interfaces for every Pydantic schema defined in the backend (e.g., `ActorRead`, `ProjectRead`, `TaskStatusRead`) [front/src/services/generated/index.ts:10-80]().
- **`core/OpenAPI.ts`**: Holds the global configuration for the API client, including the base URL [front/src/services/generated/index.ts:7-8]().

### Configuration (`openapi.ts`)
The `initOpenAPI` function initializes the generated client. By default, it uses the `VITE_BACKEND_URL` environment variable. If this is empty, it defaults to an empty string, implying the API is served from the same origin as the frontend [front/src/services/openapi.ts:10-14]().

Sources: [front/src/services/openapi.ts:1-14](), [front/src/services/generated/index.ts:1-80]()

## HTTP & Axios Wrapper

While the generated services use an internal `__request` helper, a custom `http.ts` wrapper is provided for manual requests or specific interceptor logic.

### Axios Instance (`http.ts`)
The `http` instance is configured with:
- **Base URL**: Defaults to `/api` or the value of `VITE_API_BASE_URL` [front/src/services/http.ts:3-8]().
- **Interceptors**: Includes request interceptors for token injection and response interceptors to flatten the Axios response to `response.data` [front/src/services/http.ts:10-24]().

### Utility Methods
Exported helpers like `get`, `post`, `put`, and `del` provide a clean interface for standard HTTP verbs [front/src/services/http.ts:27-37]().

Sources: [front/src/services/http.ts:1-40](), [front/.env.example:12-13]()

## Task Polling & Film Task Helpers

Because many AI operations (image generation, video generation, entity extraction) are asynchronous, the frontend implements polling logic.

### Film Service Integration
The `FilmService` provides endpoints to create tasks and query their status:
- `createImageGenerationTask...`: Starts an async task [front/src/services/generated/services/FilmService.ts:137-151]().
- `getTaskStatus...`: Used to poll for `PENDING`, `STARTED`, `SUCCESS`, or `FAILURE` states [front/src/services/generated/services/FilmService.ts:177-181]().
- `getTaskResult...`: Retrieves the final payload once the status is `SUCCESS` [front/openapi.json:1-10]().

### `filmTaskLinks.ts`
This helper module manages the relationship between tasks and domain entities (e.g., linking a generated image task to a specific Shot or Actor). It handles the adoption of task results into the project database.

Sources: [front/src/services/generated/services/FilmService.ts:137-191](), [front/openapi.json:1-10]()

## Mocking Layer (MSW)

For development without a running backend, Jellyfish uses **Mock Service Worker (MSW)**.

### Activation Logic
The mocking layer is controlled by the `VITE_USE_MOCK` environment variable [front/.env.example:4](). In `main.tsx`, if this flag is true, the service worker is started before the app renders [front/src/main.tsx:72-84]().

### Entity Space Mapping
The MSW layer intercepts requests to the generated service paths and returns data from `front/src/mocks/data.ts`.

**Mock Data Interaction**
```mermaid
graph LR
    subgraph "Frontend Code"
        A["ProjectLobby.load()"] -- "VITE_USE_MOCK=true" --> B["mockProjects (local data)"]
        A -- "VITE_USE_MOCK=false" --> C["StudioProjectsService.listProjects()"]
    end

    subgraph "Network Layer"
        C -- "HTTP Request" --> D["MSW Interceptor"]
        D -- "Match Found" --> E["Handlers.ts"]
        E -- "Return" --> F["Mock Data JSON"]
    end
```
Sources: [front/src/pages/aiStudio/project/ProjectLobby.tsx:95-113](), [front/src/main.tsx:72-84](), [front/.env.example:4]()

## Summary of Key Service Files

| File Path | Responsibility |
|:---|:---|
| `front/src/services/generated/services/` | API classes for Projects, Cast, Film, and LLM models. |
| `front/src/services/openapi.ts` | Configures `OpenAPI.BASE` URL. |
| `front/src/services/http.ts` | Axios instance with global interceptors. |
| `front/src/services/filmTaskLinks.ts` | Logic for polling and adopting async AI task results. |
| `front/src/mocks/` | MSW handlers and mock data objects. |

Sources: [front/src/services/generated/index.ts:1-80](), [front/src/services/http.ts:1-40](), [front/src/services/openapi.ts:1-14]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/core/skills_runtime/__init__.py
- backend/app/core/skills_runtime/film_entity_extractor.py
- backend/app/core/skills_runtime/film_shotlist_storyboarder.py
- backend/app/core/skills_runtime/schemas.py
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/conftest.py
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py
- backend/tests/test_task_manager.py

</details>



The Jellyfish codebase employs a multi-tiered testing strategy to ensure the reliability of its AI-driven film production pipeline. This approach spans from low-level unit tests of core logic to high-level integration tests involving real Large Language Models (LLMs) and frontend service mocking.

## Overview of Testing Tiers

The testing infrastructure is designed to balance execution speed with real-world accuracy. The strategy is divided into four primary layers:

1.  **Backend Unit Tests (Mock Agents)**: Tests individual components like `FilmEntityExtractor` or `FilmShotlistStoryboarder` by replacing the LLM with a `RunnableLambda` that returns predefined `AIMessage` content [backend/tests/test_skills_runtime_runners.py:20-32]().
2.  **Integration Tests (Mock LLM)**: Tests the full skill pipeline (Prompt → Agent → Parser) using realistic JSON responses but without calling external APIs [backend/tests/test_skills_integration.py:42-45]().
3.  **Real LLM Integration Tests**: Validates the effectiveness of prompts against actual providers (e.g., OpenAI). These are marked with `@pytest.mark.integration` and require an `OPENAI_API_KEY` [backend/tests/test_skills_integration.py:210-215]().
4.  **Frontend Mocking (MSW)**: Uses Mock Service Worker to simulate backend API responses, allowing UI development and testing in isolation from the FastAPI server.

### System Test Flow: Natural Language to Code Validation

The following diagram illustrates how natural language requirements (Skills) are validated through the code's testing infrastructure.

**Skill Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Skill Docs (.md)"] -- "Defines" --> B["Prompt Templates"]
    end

    subgraph "Code Entity Space"
        B -- "Injected into" --> C["SkillAgentBase"]
        C -- "Produces" --> D["Pydantic Schemas"]
        
        subgraph "Testing Infrastructure"
            E["test_skills_runtime_runners.py"] -- "Unit Tests" --> C
            F["test_skills_integration.py"] -- "Integration Tests" --> C
            G["test_task_manager.py"] -- "Async Logic" --> H["TaskManager"]
        end
    end

    E -- "Uses" --> I["RunnableLambda (Mock)"]
    F -- "Uses" --> J["ChatOpenAI (Real)"]
```
Sources: [backend/tests/test_skills_runtime_runners.py:1-15](), [backend/tests/test_skills_integration.py:1-15](), [backend/tests/test_task_manager.py:10-18]()

---

## Backend Testing

The backend uses `pytest` as its primary test runner. A central `conftest.py` provides a `client` fixture for `TestClient` based integration tests [backend/tests/conftest.py:11-14]().

### Skill and Agent Testing
The system tests the `SKILL_REGISTRY` components by ensuring that prompts and output models (like `FilmEntityExtractionResult`) correctly interact with the agents [backend/app/core/skills_runtime/__init__.py:41-47](). 

*   **Task Runners**: Tests in `test_skills_runtime_tasks.py` verify that `FilmEntityExtractionTask` and `FilmShotlistTask` correctly manage state, progress, and error recording [backend/tests/test_skills_runtime_tasks.py:27-81]().
*   **Task Manager**: The `TaskManager` is tested across different `DeliveryMode` types, including `async_polling` and `streaming`, using both `InMemoryTaskStore` and `SqlAlchemyTaskStore` [backend/tests/test_task_manager.py:44-148]().

For details on running these tests and configuring the environment, see **[Backend Testing](#5.1)**.

**Task Lifecycle Verification**
```mermaid
sequenceDiagram
    participant T as "test_task_manager.py"
    participant TM as "TaskManager"
    participant S as "SqlAlchemyTaskStore"
    participant DT as "DummyTask (BaseTask)"

    T->>TM: create(DummyTask, mode=async_polling)
    TM->>S: save_task_record()
    T->>TM: start(task_id)
    TM->>DT: run()
    DT-->>S: set_progress(100)
    DT-->>S: set_status(succeeded)
    T->>TM: get_status(task_id)
    TM-->>T: TaskStatus.succeeded
```
Sources: [backend/tests/test_task_manager.py:44-77](), [backend/app/core/task_manager/types.py:18-18]()

---

## Frontend Mocking

The frontend utilizes **Mock Service Worker (MSW)** to intercept network requests at the browser level. This allows the UI to be developed against stable "contract" data even when the backend is unavailable or the LLM is slow.

*   **Mock Data**: Located in `front/src/mocks/data.ts`, these objects mirror the Pydantic models used in the backend (e.g., `Character`, `Shot`, `Scene`).
*   **Handlers**: Defined in `front/src/mocks/handlers.ts`, these intercept specific API routes like `/api/v1/studio/projects`.
*   **Environment Control**: The mocking layer is toggled via the `VITE_USE_MOCK` environment variable.

For details on the MSW setup and data shapes, see **[Frontend Mocking with MSW](#5.2)**.

---

## Key Test Files

| File | Purpose | Key Symbols |
| :--- | :--- | :--- |
| `test_skills_runtime_runners.py` | Unit tests for extraction agents. | `FilmEntityExtractor`, `FilmShotlistStoryboarder` |
| `test_skills_integration.py` | Full pipeline and real LLM tests. | `TestRealLLMIntegration`, `ENTITY_RESPONSE_WITH_DATA` |
| `test_task_manager.py` | Tests async task orchestration. | `TaskManager`, `SqlAlchemyTaskStore`, `DeliveryMode` |
| `test_skills_runtime_tasks.py` | Tests specific AI task wrappers. | `FilmEntityExtractionTask`, `FilmShotlistTask` |

Sources: [backend/tests/test_skills_runtime_runners.py:9-12](), [backend/tests/test_skills_integration.py:138-142](), [backend/tests/test_task_manager.py:10-18](), [backend/tests/test_skills_runtime_tasks.py:7-8]()

---

# Page: Backend Testing

# Backend Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/README.md
- backend/app/core/skills_runtime/__init__.py
- backend/app/core/skills_runtime/film_entity_extractor.py
- backend/app/core/skills_runtime/film_shotlist_storyboarder.py
- backend/app/core/skills_runtime/schemas.py
- backend/pyproject.toml
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/conftest.py
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py
- backend/tests/test_task_manager.py
- backend/uv.lock

</details>



This page documents the testing infrastructure, strategy, and implementation for the Jellyfish backend. The system employs a multi-tiered testing approach to ensure reliability across internal logic, prompt formatting, and external LLM integrations.

## Testing Strategy and Tiers

The backend testing suite is divided into three distinct tiers based on their dependencies and execution speed. This separation allows for fast local development while maintaining rigorous checks for AI-generated outputs.

| Tier | Focus | Dependencies | Marker |
|:---|:---|:---|:---|
| **Unit / Mock** | Logic, Schema Validation, Agent behavior | None (Pytest + Mocks) | Standard |
| **Integration (Mock-LLM)** | End-to-end pipeline, FastAPI routes | Local DB (SQLite) | Standard |
| **Integration (Real-LLM)** | Prompt effectiveness, LLM consistency | OpenAI API Key, Network | `@pytest.mark.integration` |

Sources: [backend/tests/test_skills_integration.py:1-15](), [backend/pyproject.toml:48-51]()

## Pytest Configuration

The testing environment is managed via `backend/pyproject.toml` and `backend/tests/conftest.py`.

### Configuration Details
- **Async Support**: Uses `pytest-asyncio` for testing asynchronous FastAPI routes and SQLAlchemy operations [backend/pyproject.toml:28-28]().
- **Custom Markers**: Defines the `integration` marker for tests requiring external API access [backend/pyproject.toml:49-51]().
- **Fixtures**: `conftest.py` provides shared resources like the `TestClient` for FastAPI and mock database sessions.

### Execution Commands
```bash
# Run all non-integration tests
uv run pytest

# Run real LLM integration tests (requires OPENAI_API_KEY)
OPENAI_API_KEY=sk-xxx uv run pytest -m integration
```
Sources: [backend/README.md:120-152](), [backend/pyproject.toml:48-51]()

## Core Test Suites

### 1. Skill Runtime Runners (`test_skills_runtime_runners.py`)
This suite validates the `SkillAgentBase` implementations, specifically `FilmEntityExtractor` and `FilmShotlistStoryboarder`. It ensures that agents correctly load skills from the `SKILL_REGISTRY` and handle output formatting.

- **Implementation**: Uses `RunnableLambda` to simulate LLM responses [backend/tests/test_skills_runtime_runners.py:7-24]().
- **Key Checks**:
    - `load_skill` validation: Ensures only valid `skill_id` keys can be loaded [backend/tests/test_skills_runtime_runners.py:41-54]().
    - `format_output`: Verifies that raw strings or Markdown-wrapped JSON from LLMs are correctly parsed into Pydantic models like `FilmEntityExtractionResult` [backend/tests/test_skills_runtime_runners.py:67-87]().

Sources: [backend/tests/test_skills_runtime_runners.py:1-130](), [backend/app/core/skills_runtime/__init__.py:40-47]()

### 2. Skill Runtime Tasks (`test_skills_runtime_tasks.py`)
Tests the asynchronous task wrappers used by the `TaskManager`.

- **Data Flow**:
    1. A `FilmEntityExtractionTask` is initialized with an agent and input [backend/tests/test_skills_runtime_tasks.py:30-33]().
    2. `task.run()` executes the underlying agent logic [backend/tests/test_skills_runtime_tasks.py:38-38]().
    3. `task.get_result()` retrieves the structured Pydantic output [backend/tests/test_skills_runtime_tasks.py:40-42]().
- **Error Handling**: Verifies that invalid skill IDs result in recorded task errors rather than unhandled exceptions [backend/tests/test_skills_runtime_tasks.py:66-81]().

Sources: [backend/tests/test_skills_runtime_tasks.py:27-82]()

### 3. Task Manager Integration (`test_task_manager.py`)
Focuses on the lifecycle of background tasks and the persistence layer.

#### Task Lifecycle Diagram
This diagram illustrates how the `TaskManager` coordinates between the `TaskStore` (Database) and `DeliveryStrategy`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        TM["TaskManager"]
        STORE["SqlAlchemyTaskStore"]
        STRAT["AsyncPollingDeliveryStrategy"]
        DT["DummyTask"]
    end

    subgraph "Task Lifecycle"
        START["tm.create()"] --> PENDING["TaskStatus.pending"]
        PENDING --> RUN["tm.start()"]
        RUN --> WORKER["Background Worker"]
        WORKER --> PROG["store.set_progress()"]
        WORKER --> RES["store.set_result()"]
        RES --> SUCC["TaskStatus.succeeded"]
    end

    TM -- "manages" --> STORE
    TM -- "delegates to" --> STRAT
    STRAT -- "executes" --> DT
    STORE -- "writes to" --> DB[("generation_tasks table")]
```
Sources: [backend/tests/test_task_manager.py:44-78](), [backend/app/core/task_manager/__init__.py:10-17]()

### 4. Pipeline Integration (`test_skills_integration.py`)
Bridges the gap between raw LLM responses and the FastAPI application.

- **App Integration**: Validates `/health` and example routes using `TestClient` [backend/tests/test_skills_integration.py:19-40]().
- **Mock Pipeline**: Uses complex, multi-entity JSON strings (e.g., `ENTITY_RESPONSE_WITH_DATA`) to ensure the `extract` methods correctly populate nested objects like `EvidenceSpan` and `Character` [backend/tests/test_skills_integration.py:46-193]().
- **Real LLM Tests**: When `OPENAI_API_KEY` is present, it constructs a real `ChatOpenAI` instance to verify that the prompts in `backend/skills/` actually elicit the correct schema from a live model [backend/tests/test_skills_integration.py:199-217]().

Sources: [backend/tests/test_skills_integration.py:1-217]()

## LLM Skill Validation Logic

The skills defined in the `SKILL_REGISTRY` are tested for schema compliance. The following diagram shows the relationship between the natural language skill definitions and the code entities that validate them.

#### Skill Translation Diagram
```mermaid
graph LR
    subgraph "Natural Language Space (skills/*.md)"
        FE_DOC["film_entity_extractor.md"]
        FS_DOC["film_shotlist_storyboarder.md"]
    end

    subgraph "Code Entity Space (app.core.skills_runtime)"
        REG["SKILL_REGISTRY"]
        FE_PROMPT["FILM_ENTITY_EXTRACTION_PROMPT"]
        FE_RES["FilmEntityExtractionResult"]
        FS_PROMPT["FILM_SHOTLIST_PROMPT"]
        FS_RES["FilmShotlistResult"]
    end

    FE_DOC -. "defines requirements for" .-> FE_PROMPT
    FS_DOC -. "defines requirements for" .-> FS_PROMPT
    
    REG --> FE_PROMPT
    REG --> FE_RES
    REG --> FS_PROMPT
    REG --> FS_RES
```
Sources: [backend/app/core/skills_runtime/__init__.py:40-47](), [backend/skills/film_entity_extractor.md:43-49](), [backend/skills/film_shotlist_storyboarder.md:55-61]()

## Key Testing Utilities

| Function / Class | File | Purpose |
|:---|:---|:---|
| `_mock_entity_response` | `tests/test_skills_runtime_runners.py` | Returns a minimal valid JSON `AIMessage` for entity extraction. |
| `_build_real_llm` | `tests/test_skills_integration.py` | Factory that builds `ChatOpenAI` using env vars `OPENAI_BASE_URL` and `OPENAI_MODEL`. |
| `DummyTask` | `tests/test_task_manager.py` | Minimal implementation of `BaseTask` for testing manager logic without AI. |
| `SqlAlchemyTaskStore` | `app/core/task_manager` | Tested using an in-memory SQLite database to verify ORM mapping for tasks. |

Sources: [backend/tests/test_skills_runtime_runners.py:20-25](), [backend/tests/test_skills_integration.py:199-207](), [backend/tests/test_task_manager.py:21-41](), [backend/tests/test_task_manager.py:111-129]()

---

# Page: Frontend Mocking with MSW

# Frontend Mocking with MSW

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- front/src/App.tsx
- front/src/mocks/handlers.ts
- front/src/pages/aiStudio/chapter/ChapterStudio.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts

</details>



The Jellyfish frontend utilizes **Mock Service Worker (MSW)** to provide a robust development environment independent of the backend API. This setup allows developers to simulate complex API behaviors, stateful data interactions, and error conditions directly in the browser by intercepting network requests at the Service Worker level.

## Purpose and Scope

MSW is used to:
1.  **Enable Frontend-Only Development**: Develop UI components and complex workflows (like the `ChapterStudio` or `ChapterPrep` wizard) without needing a running FastAPI backend.
2.  **Prototype API Contracts**: Test how the UI handles specific data shapes before the backend implementation is finalized.
3.  **Stateful Mocking**: Maintain a local "in-memory database" during a browser session, allowing for CRUD operations (creating projects, updating shots) that persist across page navigations.

Sources: `front/src/mocks/handlers.ts` [1-25](), `front/src/mocks/data.ts` [1-20]()

---

## Implementation Architecture

The mocking layer consists of three primary components: the Service Worker registration, the request handlers, and the mock data store.

### Data Flow Diagram
This diagram illustrates how MSW intercepts requests from the React application before they reach the network.

**MSW Interception Lifecycle**
```mermaid
graph TD
    subgraph "Browser Context"
        A["React Component (e.g. ChapterStudio)"] -- "Calls api.shots.list()" --> B["OpenAPI Generated Client"]
        B -- "Fetch Request (/api/v1/...) " --> C["Service Worker (MSW)"]
        
        subgraph "MSW Layer"
            C -- "Match Route" --> D["handlers.ts"]
            D -- "Read/Write" --> E["data.ts (In-memory Store)"]
            E -- "JSON Response" --> D
        end
        
        D -- "Mocked HttpResponse" --> B
        B -- "Typed Data" --> A
    end
```
Sources: `front/src/pages/aiStudio/chapter/ChapterStudio.tsx` [204-215](), `front/src/mocks/handlers.ts` [100-118]()

### Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Service Worker** | `public/mockServiceWorker.js` | The standard MSW worker script that intercepts browser `fetch` events. |
| **Mock Store** | `front/src/mocks/data.ts` | Defines TypeScript interfaces and initial seed data for projects, chapters, shots, and assets. |
| **Request Handlers** | `front/src/mocks/handlers.ts` | Contains the logic for matching URL patterns and generating `HttpResponse` objects. |

---

## Environment Configuration

The mocking layer is conditionally activated based on the `VITE_USE_MOCK` environment variable. When enabled, the application initializes the worker before rendering the React tree.

*   **Flag**: `VITE_USE_MOCK=true`
*   **Activation**: Usually handled in the entry point (e.g., `main.tsx`) to ensure the worker is ready before any service calls are made.

---

## Mock Data and State Management

The mock layer maintains an internal state to simulate a real database. This is achieved by copying initial data from `data.ts` into mutable variables within `handlers.ts`.

### Entity Mapping
This diagram bridges the natural language concepts to the code entities used within the mock store.

**Mock Entity Relationship**
```mermaid
classDiagram
    class "Project (initialProjects)" {
        +String id
        +String name
        +String style
        +Object stats
    }
    class "Chapter (chapters)" {
        +String id
        +String projectId
        +String title
        +String status
    }
    class "Shot (shots)" {
        +String id
        +String chapterId
        +Number index
        +String content
    }
    class "Agent (initialAgents)" {
        +String id
        +String name
        +String category
    }

    "Project (initialProjects)" "1" -- "*" "Chapter (chapters)" : contains
    "Chapter (chapters)" "1" -- "*" "Shot (shots)" : contains
```
Sources: `front/src/mocks/data.ts` [1-16](), `front/src/mocks/handlers.ts` [18-24]()

### State Persistence
Within `handlers.ts`, lists like `projectsList` and `chaptersList` are initialized as copies of the static data. Functions like `nextProjectId()` [front/src/mocks/handlers.ts:26-32]() simulate auto-incrementing primary keys.

---

## Request Handling Logic

Handlers are defined using `http.get`, `http.post`, `http.patch`, and `http.delete` to mirror the FastAPI backend routes.

### Common Utilities
- **`ok<T>(data: T)`**: Wraps data in the standard envelope `{ code: 200, message: 'OK', data: T }` [front/src/mocks/handlers.ts:52-61]().
- **`makePagination<T>(...)`**: Simulates backend pagination logic including `page_size`, `total`, and `max_page` [front/src/mocks/handlers.ts:34-50]().
- **`notFound(message)`**: Returns a 404 error response [front/src/mocks/handlers.ts:63-72]().

### Example: Project CRUD
The handler for `GET /api/v1/studio/projects` implements filtering and pagination:
1.  Extracts `q` (query), `page`, and `page_size` from `URLSearchParams` [front/src/mocks/handlers.ts:102-105]().
2.  Filters the `projectsList` based on the name or description [front/src/mocks/handlers.ts:107-114]().
3.  Returns a paginated slice of the data [front/src/mocks/handlers.ts:116-117]().

Sources: `front/src/mocks/handlers.ts` [101-118]()

---

## Mirroring API Schemas

To ensure the frontend remains compatible with the real backend, the mock handlers often use transformation functions to map internal mock objects to the generated OpenAPI types.

- **`toProjectRead(p: Project)`**: Maps the internal `Project` mock type to the schema expected by the frontend services, converting camelCase to snake_case where necessary (e.g., `unifyStyle` to `unify_style`) [front/src/mocks/handlers.ts:74-85]().
- **`toChapterRead(c: Chapter)`**: Maps internal `Chapter` mocks to the `ChapterRead` schema [front/src/mocks/handlers.ts:87-97]().

This mirroring ensures that when `VITE_USE_MOCK` is turned off, the frontend components (like `ChapterStudio`) which rely on `api.shots.list()` [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:208]() continue to function seamlessly.

Sources: `front/src/mocks/handlers.ts` [74-97](), `front/src/pages/aiStudio/chapter/ChapterStudio.tsx:109-120]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/app/api/v1/routes/studio/__init__.py
- backend/app/api/v1/routes/studio/assets.py
- backend/app/api/v1/routes/studio/cast.py
- backend/app/api/v1/routes/studio/image_tasks.py
- backend/app/api/v1/routes/studio/shots.py
- backend/app/core/skills_runtime/__init__.py
- backend/app/core/task_manager/__init__.py
- backend/app/core/task_manager/manager.py
- backend/app/core/task_manager/stores.py
- backend/app/core/task_manager/strategies.py
- backend/app/core/task_manager/types.py
- backend/app/models/__init__.py
- backend/app/models/llm.py
- backend/app/models/studio.py
- backend/app/models/task.py
- backend/app/schemas/studio/cast.py
- backend/app/schemas/studio/prompts.py
- backend/app/schemas/studio/shots.py
- backend/skills/README.md
- backend/skills/film_entity_extractor.md
- backend/skills/film_shotlist_storyboarder.md
- backend/tests/test_skills_integration.py
- backend/tests/test_skills_runtime_runners.py
- backend/tests/test_skills_runtime_tasks.py
- backend/tests/test_studio_prompts_categories.py
- docs/img/logo.svg
- docs/img/project.png
- front/src/pages/aiStudio/assets/tabs/ActorsTab.tsx
- front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx
- front/src/pages/aiStudio/assets/tabs/CostumesTab.tsx
- front/src/pages/aiStudio/assets/tabs/PropsTab.tsx
- front/src/pages/aiStudio/assets/tabs/ScenesTab.tsx
- front/src/pages/aiStudio/chapter/ChapterPrep.tsx
- front/src/pages/aiStudio/chapter/components/ChapterRawTextEditorModal.tsx

</details>



This page defines the technical terminology, domain-specific concepts, and Chinese film industry jargon used throughout the Jellyfish AI Short Drama Studio codebase.

## 1. Core Domain Entities

These terms represent the primary data hierarchy within the studio.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Project (项目)** | The top-level container for a short drama series. Defines global styles and random seeds to ensure consistency. | `Project` [backend/app/models/studio.py:180-203]() |
| **Chapter (章节/集)** | A single episode or chapter within a project. Contains the script (raw/condensed) and resulting shots. | `Chapter` [backend/app/models/studio.py:242-260]() |
| **Shot (镜头/分镜)** | The smallest unit of production. Represents a single camera take with specific visual and audio properties. | `Shot` [backend/app/models/studio.py:295-310]() |
| **Asset (资产)** | Reusable visual elements including Actors, Scenes, Props, and Costumes. | `ActorImage`, `Scene`, `Prop`, `Costume` [backend/app/models/studio.py:8-9]() |

### Data Hierarchy Diagram
The following diagram illustrates the relationship between high-level project concepts and the underlying SQLAlchemy models.

"Project Data Hierarchy"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Drama Series"]
        B["Episode"]
        C["Storyboard"]
        D["Visual Assets"]
    end

    subgraph "Code Entity Space (SQLAlchemy Models)"
        A --> Project["class Project (projects)"]
        B --> Chapter["class Chapter (chapters)"]
        C --> Shot["class Shot (shots)"]
        D --> Assets["ActorImage, Scene, Prop, Costume"]
    end

    Project -- "1:N" --> Chapter
    Chapter -- "1:N" --> Shot
    Project -- "1:N" --> Assets
    Shot -- "Link Tables" --> Assets
```
Sources: [backend/app/models/studio.py:180-310](), [backend/app/models/__init__.py:9-37]()

---

## 2. Film Industry Jargon (Camera & Composition)

Jellyfish uses standard cinematography terms to control AI generation. These are mapped to specific Enums in the backend.

### Camera Shot Type (景别)
Defines the distance between the camera and the subject.
*   **ECU (大特写)**: Extreme Close-Up.
*   **CU (特写)**: Close-Up.
*   **MCU (中近景)**: Medium Close-Up.
*   **MS (中景)**: Medium Shot.
*   **MLS (中远景)**: Medium Long Shot.
*   **LS (远景)**: Long Shot.
*   **ELS (大远景)**: Extreme Long Shot.
*   **Source**: `CameraShotType` [backend/app/models/studio.py:71-80]()

### Camera Angle (机位角度)
*   **Eye Level (平视)**: Neutral height.
*   **High Angle (俯拍)**: Camera looks down.
*   **Low Angle (仰拍)**: Camera looks up.
*   **Bird Eye (鸟瞰)**: Directly from above.
*   **Dutch (荷兰式)**: Tilted horizon.
*   **Over Shoulder (过肩)**: Looking over a character's shoulder.
*   **Source**: `CameraAngle` [backend/app/models/studio.py:83-92]()

### Camera Movement (运镜)
*   **Pan (平移)**: Horizontal rotation.
*   **Tilt (倾斜)**: Vertical rotation.
*   **Dolly In/Out (推/拉)**: Physical camera movement toward/away from subject.
*   **Track (轨道)**: Moving alongside the subject.
*   **Source**: `CameraMovement` [backend/app/models/studio.py:94-108]()

---

## 3. AI & Task System Concepts

### Skill (技能)
A "Skill" is a packaged LLM capability consisting of a `PromptTemplate` and a Pydantic output schema.
*   **Implementation**: Registered in the `SKILL_REGISTRY`.
*   **Examples**: `film_entity_extractor`, `film_shotlist`.
*   **Source**: `SKILL_REGISTRY` [backend/app/core/skills_runtime/__init__.py:41-47]()

### Generation Task Link
A bridge entity that connects a generic background `GenerationTask` to a specific business entity (e.g., linking an image generation task to a `ShotFrameImage`).
*   **Source**: `GenerationTaskLink` [backend/app/models/task_links.py:45]()

### Task Manager Flow
The `TaskManager` handles asynchronous execution of AI skills and asset generation.

"Task Execution Flow"
```mermaid
sequenceDiagram
    participant API as "StudioImageTaskRequest (API)"
    participant TM as "TaskManager"
    participant Store as "SqlAlchemyTaskStore"
    participant Agent as "ImageGenerationTask"

    API->>TM: submit(task_input)
    TM->>Store: create_task(status=pending)
    TM->>Agent: run(input)
    Agent-->>TM: result (URL/Base64)
    TM->>Store: update_task(status=ready, result)
    TM->>API: return task_id
```
Sources: [backend/app/api/v1/routes/studio/image_tasks.py:53-74](), [backend/app/core/task_manager/manager.py:20]()

---

## 4. Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VFX** | Visual Effects | Particles, fog, magic, etc. [backend/app/models/studio.py:162-178]() |
| **LLM** | Large Language Model | Used for script analysis and prompt generation. |
| **S3** | Simple Storage Service | The protocol used for object storage (images/videos). [backend/app/core/storage.py:18]() |
| **ORM** | Object-Relational Mapping | SQLAlchemy classes mapping to DB tables. |
| **MSW** | Mock Service Worker | Frontend tool for intercepting API calls during dev. [front/src/mocks/data.ts:40]() |

---

## 5. Frontend Specific Concepts

### Chapter Prep (章节准备)
A multi-step wizard in the UI that handles the transition from raw script text to structured storyboard data.
*   **Steps**: Script Ingestion → Entity Extraction → Asset Drafts → Storyboard Generation.
*   **Source**: `ChapterPrep` [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:181]()

### Workbench (工作台)
The main editing interface for a Project or Chapter.
*   **Project Workbench**: High-level dashboard.
*   **Chapter Studio**: The "Three-column" layout for editing shots. [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:33]()

### Asset Type Tab
A generic UI component used to provide CRUD operations for different asset types (Actors, Scenes, etc.).
*   **Source**: `AssetTypeTab` [front/src/pages/aiStudio/assets/tabs/AssetTypeTab.tsx:44]()

Sources: [front/src/pages/aiStudio/chapter/ChapterPrep.tsx:1-181](), [front/src/pages/aiStudio/assets/tabs/ActorsTab.tsx:1-42]()