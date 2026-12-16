<!-- source: DeepWiki mcp.deepwiki.com · repo Forget-C/Jellyfish · page 2 Backend Architecture · fetched 2026-11-12 -->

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

