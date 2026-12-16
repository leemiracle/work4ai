# Page: AICON Platform Overview

# AICON Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.production.example
- README.md
- backend/Dockerfile
- backend/src/core/config.py
- docker-compose.prod.yml
- docker-compose.yml
- docs/build-and-publish.md
- frontend/.gitignore
- frontend/Dockerfile
- frontend/package.json
- frontend/src/App.vue
- frontend/src/assets/styles/main.css
- frontend/src/components/project/ProjectCard.vue
- frontend/src/components/project/ProjectCreator.vue
- frontend/src/components/project/ProjectDetail.vue
- frontend/src/components/project/ProjectGridView.vue
- frontend/src/components/project/ProjectList.vue
- frontend/src/components/project/ProjectTableView.vue
- frontend/src/router/index.js
- frontend/src/services/projects.js
- frontend/src/stores/projects.js
- frontend/src/views/Dashboard.vue
- frontend/src/views/Projects.vue
- frontend/src/views/Settings.vue
- frontend/vite.config.js
- specs/001-aicg-platform/checklists/requirements.md
- specs/001-aicg-platform/contracts/api-contracts.md
- specs/001-aicg-platform/data-model.md
- specs/001-aicg-platform/plan.md
- specs/001-aicg-platform/quickstart.md
- specs/001-aicg-platform/research.md
- specs/001-aicg-platform/spec.md

</details>



AICON is a full-stack AI content creation workbench designed to streamline the transition from natural language scripts to visual media [README.md:9-11](). It provides a unified workflow for text understanding, prompt engineering, asset generation (image/audio/video), and automated content distribution [README.md:44-51]().

## System Purpose

The platform serves as a technical bridge between creative writing and automated media production. It is optimized for scenarios such as AI-generated movies, picture narration (slideshow videos), and non-linear creative workflows [README.md:96-100]().

### Core Workflows
*   **Movie Studio**: A structured pipeline that decomposes long-form text into characters, scenes, and shots to produce cinematic video content [README.md:39]().
*   **Picture Narration**: A high-throughput workflow for converting chapters into narrated slideshows with synchronized subtitles and AI-generated imagery [README.md:40]().
*   **Infinite Canvas**: A node-based visual workspace where users can organize prompts, reference images, and generation tasks using an AI Agent assistant [README.md:41, 72-86]().
*   **Distribution**: Automated publishing of finished assets to platforms like Bilibili [README.md:42, 87-93]().

## High-Level Architecture

AICON utilizes a modern distributed architecture to handle long-running media generation tasks.

### Logical Component Relationship
The following diagram illustrates how high-level system concepts map to the underlying code entities.

**AICON System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel/Script (TXT/DOCX)"] --> B["Chapter Parsing"]
        B --> C["Character/Scene Extraction"]
    end

    subgraph "Code Entity Space"
        C --> D["SQLAlchemy Models"]
        D --> D1["Project [backend/src/models/project.py]"]
        D --> D2["Chapter [backend/src/models/chapter.py]"]
        D --> D3["Sentence [backend/src/models/sentence.py]"]
        
        E["FastAPI Routers"] --> D
        E1["ProjectRouter [backend/src/api/v1/endpoints/projects.py]"]
        
        F["Celery Workers [backend/src/tasks/app.py]"] --> G["AI Providers"]
        G --> G1["BaseLLMProvider [backend/src/services/provider/base.py]"]
    end

    subgraph "Infrastructure"
        H["PostgreSQL"] --- D
        I["Redis"] --- F
        J["MinIO"] --- K["StorageClient [backend/src/services/storage.py]"]
    end
```
Sources: [README.md:15](), [backend/src/core/config.py:13-104](), [frontend/src/services/projects.js:10-120]()

## Key Modules

### 1. Backend Infrastructure
The backend is built with **FastAPI**, utilizing **PostgreSQL** for relational data, **Redis** as a task broker, and **MinIO** for object storage [README.md:15](). It employs an asynchronous task architecture via **Celery** to manage long-link generation and media processing tasks [README.md:48]().
*   **Details**: See [Backend Architecture](#2) (and child pages).

### 2. AI Provider Layer
AICON abstracts AI capabilities through a provider factory pattern, supporting multiple LLM, image, and video generation backends (e.g., OpenAI, DeepSeek, SiliconFlow) [README.md:47, 186-190]().
*   **Details**: See [AI Provider System](#3).

### 3. Production Studios
The platform offers specialized interfaces for different production styles:
*   **Director Engine**: Sentence-level control for picture narration [frontend/src/router/index.js:100]().
*   **Movie Studio**: Multi-step pipeline for cinematic consistency [frontend/src/router/index.js:106]().
*   **Infinite Canvas**: Node-based non-linear workflow [frontend/src/router/index.js:127]().

### 4. Frontend Application
The frontend is a **Vue 3** application using **Element Plus** for the UI components [README.md:5, 15](). It manages state through **Pinia** [frontend/src/stores/projects.js:12]().

**Frontend Component to Route Mapping**
```mermaid
graph LR
    subgraph "User Interface"
        UI1["DashboardView [frontend/src/views/Dashboard.vue]"]
        UI2["ProjectDetail [frontend/src/components/project/ProjectDetail.vue]"]
        UI3["CanvasEditor [frontend/src/views/canvas/CanvasEditor.vue]"]
    end

    subgraph "API Integration"
        S1["projectsService [frontend/src/services/projects.js]"]
        ST1["useProjectsStore [frontend/src/stores/projects.js]"]
    end

    UI1 --> ST1
    UI2 --> ST1
    ST1 --> S1
    S1 --> API["/api/v1/projects/"]
```
Sources: [frontend/src/router/index.js:22-223](), [frontend/src/stores/projects.js:12-114]()

## Project Lifecycle
Projects move through a state machine from initial upload to final media completion.

| Status | Description | Code Constant |
| :--- | :--- | :--- |
| **Uploaded** | File received and stored in MinIO | `uploaded` |
| **Parsing** | LLM extracting chapters and sentences | `parsing` |
| **Parsed** | Structure ready for generation | `parsed` |
| **Generating** | AI tasks (image/video/audio) in progress | `generating` |
| **Completed** | Final video rendered and ready | `completed` |
| **Failed** | Error encountered during task execution | `failed` |

Sources: [frontend/src/services/projects.js:131-142](), [frontend/src/components/project/ProjectDetail.vue:24-33]()

---

## Child Sections
- **[Getting Started & Deployment](#1.1)**: Environment setup and Docker configuration.
- **[Project & Content Management](#1.2)**: Managing the project lifecycle and document parsing.

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.production.example
- README.md
- backend/Dockerfile
- backend/Makefile
- backend/pyproject.toml
- backend/src/core/config.py
- backend/src/main.py
- backend/src/services/provider/vector_engine_provider.py
- backend/src/utils/image_utils.py
- backend/uv.lock
- build-docker.bat
- build-docker.sh
- docker-compose.prod.yml
- docker-compose.yml
- docs/PROMOTION.md
- docs/build-and-publish.md
- docs/deployment-guide.md
- frontend/Dockerfile
- frontend/nginx.conf
- scripts/build-and-push.ps1

</details>



This page provides a technical guide for setting up and deploying the AICON platform. AICON is a full-stack AI content creation workbench utilizing a distributed architecture comprising a FastAPI backend, a Vue 3 frontend, and several infrastructure dependencies for storage, caching, and task orchestration.

## Architecture Overview

AICON's deployment model relies on containerization to manage its multi-service architecture. The system data flow transitions from user requests at the frontend to the backend API, which coordinates long-running AI generation tasks via Celery workers.

### System Component Diagram
The following diagram illustrates the relationship between the deployment services defined in `docker-compose.prod.yml` and their corresponding roles in the codebase.

```mermaid
graph TD
    subgraph "Public_Network"
        User["Browser/Client"]
    end

    subgraph "AICON_Docker_Network"
        NGINX["frontend (Nginx)"]
        API["backend (FastAPI)"]
        Worker["celery-worker (Celery)"]
        Beat["celery-beat (Scheduler)"]
        
        DB[("aicon-postgres (PostgreSQL)")]
        Cache[("aicon-redis (Redis)")]
        S3[("aicon-minio (MinIO)")]
    end

    User -- "HTTP/80" --> NGINX
    NGINX -- "Proxy /api" --> API
    API -- "Async Task" --> Cache
    Cache -- "Fetch Task" --> Worker
    Beat -- "Schedule" --> Cache
    
    API -- "ORM (SQLAlchemy)" --> DB
    Worker -- "ORM (SQLAlchemy)" --> DB
    
    API -- "S3 API" --> S3
    Worker -- "S3 API" --> S3
```
**Sources:** [docker-compose.prod.yml:6-188](), [README.md:145-157]()

---

## Prerequisites

Before deployment, ensure the following environment is available:
- **Docker & Docker Compose**: Required for container orchestration.
- **Python 3.12+**: For local development and utility scripts [README.md:4]().
- **FFmpeg**: Essential for video synthesis tasks handled by the backend workers [docs/PROMOTION.md:191]().
- **Network Access**: Ability to reach Docker Hub and external AI Provider APIs (e.g., OpenAI, SiliconFlow, VectorEngine) [backend/src/services/provider/vector_engine_provider.py:14-16]().

---

## Environment Configuration

AICON uses Pydantic-based settings management. Configuration is primarily driven by the `.env.production` file, which maps to the `Settings` class in the backend.

### Key Environment Variables

| Variable | Description | Default/Example |
| :--- | :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection string (asyncpg) | `postgresql+asyncpg://user:pass@postgres:5432/db` |
| `REDIS_URL` | Redis connection for cache/sessions | `redis://:pass@redis:6379/0` |
| `CELERY_BROKER_URL` | Message broker for background tasks | `redis://:pass@redis:6379/0` |
| `JWT_SECRET_KEY` | Secret for signing auth tokens | (Generate a random string) |
| `API_KEY_ENCRYPTION_KEY` | Key for encrypting provider keys at rest | (Use `generate_encryption_key.py`) |
| `MINIO_ENDPOINT` | Internal endpoint for MinIO | `minio:9000` |
| `MINIO_PUBLIC_URL` | External URL for file access | `localhost:9000` |

**Sources:** [.env.production.example:7-104](), [backend/src/core/config.py:13-104]()

---

## Deployment Steps

### 1. Clone and Initialize
```bash
git clone https://github.com/869413421/aicon.git
cd aicon
cp .env.production.example .env.production
```
**Sources:** [README.md:136-140]()

### 2. Configure Secrets
Edit `.env.production`. It is critical to change `JWT_SECRET_KEY` and `API_KEY_ENCRYPTION_KEY`. The encryption key is used by the backend to store user-provided AI keys securely in the database.
> **Warning**: Changing `API_KEY_ENCRYPTION_KEY` after keys have been saved will render existing keys unreadable [backend/src/core/config.py:73-76]().

### 3. Launch Services
The production environment is launched using the optimized `docker-compose.prod.yml` file.

```bash
docker-compose -f docker-compose.prod.yml up -d
```
**Sources:** [README.md:143](), [docs/deployment-guide.md:32]()

### 4. Database Migrations
The backend container is configured to automatically run migrations on startup via `alembic upgrade head` [docker-compose.prod.yml:121]().

---

## Service Infrastructure

### PostgreSQL (Database)
- **Image**: `postgres:15-alpine`
- **Role**: Stores users, project metadata, chapter structures, and generated asset references.
- **Health Check**: Uses `pg_isready` to ensure the database is accepting connections before dependent services start [docker-compose.prod.yml:12-31]().

### Redis (Cache & Broker)
- **Image**: `redis:7-alpine`
- **Role**: Acts as the Celery message broker and the backend for task results.
- **Configuration**: Persistence is enabled via `--appendonly yes` [docker-compose.prod.yml:34-49]().

### MinIO (Object Storage)
- **Image**: `minio/minio:latest`
- **Role**: Stores all media assets (images, audio clips, video segments).
- **Buckets**: Default bucket is `aicg-files` [backend/src/core/config.py:86](). A separate bucket `aicg-avatars` is used for user profile images [backend/src/core/config.py:92]().
- **Internal/External Routing**: The backend includes logic to detect if a URL points to the internal MinIO service to optimize downloads within the Docker network [backend/src/utils/image_utils.py:171-205]().

---

## Health Checks & Monitoring

The deployment includes built-in health checks for infrastructure components to ensure high availability and proper startup sequencing.

| Service | Check Method | Interval |
| :--- | :--- | :--- |
| **Postgres** | `pg_isready -U ${POSTGRES_USER}` | 10s |
| **Redis** | `redis-cli incr ping` | 10s |
| **MinIO** | `curl -f http://localhost:9000/minio/health/live` | 30s |

**Sources:** [docker-compose.prod.yml:27-31](), [docker-compose.prod.yml:45-49](), [docker-compose.prod.yml:67-71]()

---

## Code Entity Mapping

The following diagram bridges the deployment configuration to the internal code structures that handle the initialization and execution.

```mermaid
classDiagram
    class DockerCompose {
        +backend_service
        +celery_worker_service
        +minio_service
    }
    class Settings {
        +DATABASE_URL
        +REDIS_URL
        +MINIO_ENDPOINT
        +is_production()
    }
    class MainApp {
        +app: FastAPI
        +setup_middleware()
    }
    class CeleryApp {
        +app: Celery
        +task_modules
    }

    DockerCompose ..> Settings : "Injects Env Vars"
    Settings ..> MainApp : "Configures src.main"
    Settings ..> CeleryApp : "Configures src.tasks.app"
    MainApp ..> CeleryApp : "Dispatches tasks"
```
**Sources:** [backend/src/core/config.py:13-182](), [backend/src/main.py:1-20](), [docker-compose.prod.yml:78-152]()

---

## Production Maintenance

### Updating Images
To update to the latest version of AICON:
```bash
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d
```
**Sources:** [docs/deployment-guide.md:55-57]()

### Logs
Logs are persisted in `./backend/logs` as configured in the volume mappings [docker-compose.prod.yml:118](). Use `docker logs aicon-backend` for real-time API troubleshooting.

### Backup
Critical data is stored in Docker volumes:
- `postgres_data`: Database records.
- `minio_data`: All generated media files.
- `redis_data`: Cached sessions and task metadata.

**Sources:** [docker-compose.prod.yml:202-209]()

---

# Page: Project & Content Management

# Project & Content Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/settings.local.json
- backend/migrations/versions/002_create_projects_table.py
- backend/migrations/versions/004_create_content_tables.py
- backend/src/api/schemas/chapter.py
- backend/src/api/schemas/paragraph.py
- backend/src/api/schemas/project.py
- backend/src/api/v1/files.py
- backend/src/api/v1/paragraphs.py
- backend/src/api/v1/projects.py
- backend/src/api/v1/users.py
- backend/src/models/chapter.py
- backend/src/models/paragraph.py
- backend/src/models/project.py
- backend/src/models/sentence.py
- backend/src/services/paragraph.py
- backend/src/services/project.py
- backend/src/services/project_processing.py
- backend/src/services/text_parser.py
- backend/src/utils/__init__.py
- backend/src/utils/file_handlers.py
- backend/src/utils/text_utils.py
- backend/tests/unit/test_text_parser.py
- frontend/src/components/project/ProjectCard.vue
- frontend/src/components/project/ProjectCreator.vue
- frontend/src/components/project/ProjectDetail.vue
- frontend/src/components/project/ProjectList.vue
- frontend/src/router/index.js
- frontend/src/services/projects.js
- frontend/src/stores/projects.js
- frontend/src/views/Projects.vue

</details>



This page details the technical implementation of the project lifecycle and content hierarchy in the AICON platform. It covers how documents are ingested, parsed into a structured hierarchy, and managed through a state machine.

## Project Lifecycle & State Machine

Projects in AICON follow a strict state machine defined by the `ProjectStatus` enum. The lifecycle begins with a file upload or text submission and proceeds through parsing before entering the generation phase.

### Project Status Transitions
| Status | Description | Transition Trigger |
| :--- | :--- | :--- |
| `uploaded` | Project record created, file stored in MinIO. | `ProjectService.create_project` |
| `parsing` | Background task is extracting chapters and sentences. | `process_uploaded_file.delay()` |
| `parsed` | Content hierarchy is fully persisted to the database. | `ProjectProcessingService.process_uploaded_file` |
| `generating` | AI assets (images, audio, video) are being produced. | Triggered by Studio/Director engines. |
| `completed` | All assets generated and final video synthesized. | `Project.mark_as_completed()` |
| `failed` | An error occurred during parsing or generation. | `Project.mark_as_failed()` |
| `archived` | Project is read-only and hidden from active lists. | `Project.archive_project()` |

### Data Flow: Upload to Parsed
The following diagram illustrates the flow from a user action to a structured database state.

**Project Ingestion Sequence**
```mermaid
sequenceDiagram
    participant UI as ProjectCreator.vue
    participant API as projects.py (FastAPI)
    participant Task as project.py (Celery)
    participant PPS as ProjectProcessingService
    participant TP as TextParserService
    participant DB as PostgreSQL

    UI->>API: POST /api/v1/projects/ (metadata)
    API->>DB: Create Project (status='uploaded')
    API->>Task: process_uploaded_file.delay(project_id)
    API-->>UI: 200 OK (task_id)
    
    Task->>PPS: process_uploaded_file(project_id)
    PPS->>PPS: _update_project_status('parsing', 10%)
    PPS->>TP: parse_text_content(file_content)
    TP-->>PPS: (chapters, paragraphs, sentences)
    PPS->>DB: _save_parsed_content (Bulk Insert)
    PPS->>PPS: _update_project_status('parsed', 100%)
    PPS-->>Task: Success
```
**Sources:**
- `backend/src/models/project.py:16-25` (Status Enum)
- `backend/src/api/v1/projects.py:88-134` (API Entry)
- `backend/src/services/project_processing.py:77-152` (Processing Orchestration)

---

## Content Hierarchy

AICON organizes content into a four-level hierarchy to facilitate granular AI generation and editing.

1.  **Project**: The root container, holding metadata and file references [backend/src/models/project.py:33-60]().
2.  **Chapter**: Logical divisions (e.g., "Chapter 1"). This is the primary unit for Movie Studio workflows [backend/src/models/chapter.py:33-60]().
3.  **Paragraph**: Structural segments used for context window management [backend/src/models/paragraph.py:22-55]().
4.  **Sentence**: The **atomic unit** of generation. Each sentence maps to one image and one audio clip [backend/src/models/sentence.py:32-62]().

### Entity Relationship Mapping
The diagram below bridges the database models to their functional roles in the UI.

**System Entity Relationship**
```mermaid
classDiagram
    class Project {
        +UUID id
        +String title
        +String status
        +can_be_processed()
    }
    class Chapter {
        +UUID id
        +String title
        +Integer chapter_number
        +is_confirmed
    }
    class Paragraph {
        +UUID id
        +Text content
        +Integer order_index
    }
    class Sentence {
        +UUID id
        +Text content
        +String image_url
        +String audio_url
        +mark_material_updated()
    }

    Project "1" -- "*" Chapter : has
    Chapter "1" -- "*" Paragraph : contains
    Paragraph "1" -- "*" Sentence : splits into
```
**Sources:**
- `backend/src/models/project.py:61-63`()
- `backend/src/models/chapter.py:59-60`()
- `backend/src/models/paragraph.py:50-51`()
- `backend/src/models/sentence.py:61-62`()

---

## Document Parsing & Processing

The `ProjectProcessingService` coordinates the transformation of raw text into the hierarchy described above.

### Text Parsing Logic
The `TextParserService` utilizes specialized detectors to identify chapter boundaries:
- **Regex Detection**: Identifies patterns like "第[一二三...]章", "Chapter 1", or "1." [backend/src/services/text_parser.py:84-140]().
- **Recursive Splitting**: Paragraphs are split using `RecursiveCharacterTextSplitter` with a default chunk size of 500 characters [backend/src/utils/text_utils.py:17-26]().
- **Sentence Refinement**: The `SentenceSplitter` ensures sentences meet length requirements (target 80-120 characters) for optimal TTS and image generation timing [backend/src/utils/text_utils.py:29-41]().

### Data Persistence Implementation
To ensure performance, the system uses bulk insertion for the hierarchy:
- `Chapter.batch_create`: Generates UUIDs and inserts multiple chapters in one transaction [backend/src/models/chapter.py:75-120]().
- `Sentence.batch_create`: Maps sentences to their parent paragraphs and inserts them [backend/src/models/sentence.py:113-147]().

**Sources:**
- `backend/src/services/project_processing.py:233-275` (Parsing flow)
- `backend/src/utils/text_utils.py:86-127` (Sentence merging logic)

---

## Project Management UI

The frontend provides a comprehensive interface for managing these entities via `ProjectDetail.vue` and `Projects.vue`.

### Key Components
- **ProjectList.vue**: Displays projects with filtering by status (`uploaded`, `parsing`, `failed`, etc.) [frontend/src/views/Projects.vue:22-37]().
- **ProjectDetail.vue**: Shows content statistics (word count, chapter count) and provides entry points to the **Content Studio** and **Director Engine** [frontend/src/components/project/ProjectDetail.vue:57-85]().
- **ProjectCreator.vue**: Handles file uploads (TXT, DOCX, EPUB) and "Create from Text" submissions [frontend/src/views/Projects.vue:101-115]().

### Navigation Routes
Project-related navigation is defined in `frontend/src/router/index.js`:
- List View: `/projects`
- Detail View: `/projects/:projectId`
- Content Studio: `/projects/:projectId/studio`
- Director Engine: `/projects/:projectId/director`
- Movie Studio: `/projects/:projectId/chapters/:chapterId/movie-studio` [frontend/src/router/index.js:75-112]().

**Sources:**
- `frontend/src/components/project/ProjectDetail.vue:128-163` (Action buttons)
- `frontend/src/stores/projects.js` (State management for project lists)

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/senior-architect-coder.md
- backend/migrations/versions/007_create_bgm_table.py
- backend/src/api/schemas/generation_history.py
- backend/src/api/v1/__init__.py
- backend/src/api/v1/auth.py
- backend/src/api/v1/chapters.py
- backend/src/core/database.py
- backend/src/main.py
- backend/src/middleware/auth.py
- backend/src/middleware/error.py
- backend/src/middleware/logging.py
- backend/src/models/__init__.py
- backend/src/models/bgm.py
- backend/src/models/user.py
- backend/src/services/base.py
- backend/src/services/bgm_service.py
- backend/src/services/chapter.py
- build-docker.bat
- build-docker.sh
- frontend/nginx.conf

</details>



The AICON platform backend is a high-performance, asynchronous system built with **FastAPI**. It is designed to handle long-running AI generation workflows, multi-modal asset management (text, image, audio, video), and complex project hierarchies. The architecture follows a layered approach, separating the API presentation, business logic (services), data persistence (ORM), and background execution (Celery).

### System Overview Diagram

The following diagram illustrates the relationship between the entry point, the middleware stack, and the core internal layers.

**Backend Service Flow**
```mermaid
graph TD
    subgraph "Request Entry"
        "main.py"["main.py (FastAPI App)"]
    end

    subgraph "Middleware Stack (Execution Order)"
        "main.py" --> "error_middleware"["error_handler_middleware"]
        "error_middleware" --> "perf_middleware"["performance_monitoring_middleware"]
        "perf_middleware" --> "log_middleware"["logging_middleware"]
        "log_middleware" --> "sec_middleware"["security_middleware"]
    end

    subgraph "Routing & Logic"
        "sec_middleware" --> "api_router"["api_router (v1)"]
        "api_router" --> "services"["Service Layer (e.g., ChapterService)"]
        "services" --> "models"["SQLAlchemy Models"]
    end

    subgraph "Infrastructure"
        "services" --> "db"["PostgreSQL (AsyncSessionLocal)"]
        "services" --> "celery"["Celery Workers"]
        "services" --> "minio"["MinIO (StorageClient)"]
    end
```
**Sources:** [backend/src/main.py:29-86](), [backend/src/api/v1/__init__.py:8-75](), [backend/src/core/database.py:49-56]()

---

### Application Entry Point & Middleware

The application is initialized in `backend/src/main.py`. It utilizes a non-blocking asynchronous architecture powered by `uvicorn` [backend/src/main.py:171-181]().

The middleware stack is registered in a specific order to ensure that error handling wraps all other operations, while performance monitoring and logging capture the full request lifecycle [backend/src/main.py:64-69](). Key components include:
*   **CORS & Security**: Managed via `CORSMiddleware` and a custom `security_middleware` [backend/src/main.py:48-55]().
*   **Exception Handling**: A global `error_handler_middleware` and specific `AICGException` handlers ensure consistent JSON responses for both business logic errors and system failures [backend/src/main.py:115-142]().
*   **Process Timing**: Every response includes an `X-Process-Time` header [backend/src/main.py:73-80]().

For details on request lifecycle and security, see [API Layer & Authentication](#2.1).

---

### API Routing & Dependency Injection

Routing is centralized in `api_router`, which aggregates modules for projects, chapters, AI generation, and canvas operations [backend/src/api/v1/__init__.py:22-47](). 

The system relies heavily on **FastAPI Dependency Injection** for:
1.  **Database Sessions**: Using `get_db` to provide an `AsyncSession` to routes [backend/src/core/database.py:84-97]().
2.  **Authentication**: Using `get_current_user_required` to inject the authenticated `User` model [backend/src/api/v1/chapters.py:35]().

**Route to Service Mapping**
```mermaid
graph LR
    subgraph "API Routes (v1)"
        "R_Chapters"["/chapters/"]
        "R_BGM"["/bgms/"]
    end

    subgraph "Service Entities"
        "S_Chapter"["ChapterService"]
        "S_BGM"["BGMService"]
    end

    subgraph "Data Access"
        "M_Chapter"["Chapter (Model)"]
        "M_BGM"["BGM (Model)"]
    end

    "R_Chapters" -- "uses" --> "S_Chapter"
    "R_BGM" -- "uses" --> "S_BGM"
    "S_Chapter" -- "queries" --> "M_Chapter"
    "S_BGM" -- "queries" --> "M_BGM"
```
**Sources:** [backend/src/api/v1/chapters.py:48-49](), [backend/src/services/bgm_service.py:23-30](), [backend/src/models/bgm.py:28-31]()

---

### Service Layer & Database Management

Business logic is encapsulated in a **Service Layer**. All services inherit from `BaseService`, which provides a unified interface for database session management, including `commit()`, `rollback()`, and `execute()` [backend/src/services/base.py:18-71]().

*   **Async Persistence**: The system uses `SQLAlchemy` with an `AsyncEngine` and `async_sessionmaker` [backend/src/core/database.py:32-56]().
*   **Transaction Integrity**: Complex operations, such as `create_chapter`, use atomic transactions to ensure that the chapter, its paragraphs, and its sentences are created successfully or rolled back entirely [backend/src/services/chapter.py:115-173]().

For details on schemas and migrations, see [Data Models & Database Migrations](#2.3).

---

### Asynchronous Infrastructure

Because AI media generation (video synthesis, LLM prompt chaining) is time-intensive, the backend offloads these tasks to **Celery**.

*   **Task Dispatch**: Services trigger tasks (e.g., `VideoTask`) which are picked up by distributed workers.
*   **Asset Storage**: All generated media and uploaded files are managed via a `StorageClient` abstraction that interfaces with **MinIO** [backend/src/services/bgm_service.py:72-77]().
*   **State Tracking**: Task progress is tracked in the database via status enums (e.g., `VideoTaskStatus`, `BGMStatus`) [backend/src/models/bgm.py:20-25]().

For details on background processing, see [Celery Task Infrastructure](#2.2).
For details on object storage, see [Storage & File Handling](#2.4).

---

### Subsystem Documentation

| Subsystem | Description |
| :--- | :--- |
| **[API Layer & Authentication](#2.1)** | JWT auth flow, Pydantic schemas, and v1 router details. |
| **[Celery Task Infrastructure](#2.2)** | Worker configuration, background task modules, and scheduling. |
| **[Data Models & Database Migrations](#2.3)** | SQLAlchemy ORM definitions and Alembic migration management. |
| **[Storage & File Handling](#2.4)** | MinIO integration, presigned URLs, and file lifecycle. |

**Sources:** [backend/src/main.py](), [backend/src/api/v1/__init__.py](), [backend/src/services/base.py](), [backend/src/core/database.py]()

---

# Page: API Layer & Authentication

# API Layer & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- backend/README.md
- backend/src/api/dependencies.py
- backend/src/api/health.py
- backend/src/api/schemas/__init__.py
- backend/src/api/schemas/auth.py
- backend/src/api/schemas/base.py
- backend/src/api/schemas/file.py
- backend/src/api/schemas/generation_history.py
- backend/src/api/schemas/user.py
- backend/src/api/v1/__init__.py
- backend/src/api/v1/auth.py
- backend/src/api/v1/chapters.py
- backend/src/assistant/__init__.py
- backend/src/core/database.py
- backend/src/middleware/auth.py
- backend/src/middleware/error.py
- backend/src/middleware/logging.py
- backend/src/models/user.py
- backend/src/services/chapter.py
- frontend/src/components/layout/AuthLayout.vue
- frontend/src/views/APIKeys.vue
- frontend/src/views/Login.vue
- frontend/src/views/Register.vue
- frontend/src/views/settings/APIKeysSettings.vue

</details>



The API Layer serves as the primary entry point for the AICON platform, built on the **FastAPI** framework [backend/README.md:21-21](). It provides a high-performance, asynchronous RESTful interface for project management, AI content generation, and system administration. Security is enforced through a robust JWT-based authentication system and encrypted storage for sensitive third-party credentials.

## API Architecture & Routing

The application follows a modular routing structure. The main application instance includes a versioned router `api_router` [backend/src/api/v1/__init__.py:8-8](), which aggregates specialized sub-routers for different domain entities.

### V1 Router Modules
The `api_router` in `src.api.v1` registers over 20 sub-routers [backend/src/api/v1/__init__.py:50-74]():

| Prefix | Tags | Responsibility |
| :--- | :--- | :--- |
| `/auth` | 认证 | User registration, login, and token verification. |
| `/users` | 用户管理 | Profile updates, password changes, and avatar management. |
| `/projects`| 项目管理 | CRUD for projects and lifecycle state transitions. |
| `/chapters`| 章节管理 | Content parsing, structure management, and confirmation. |
| `/api-keys`| API密钥管理 | Encrypted storage of LLM/Image/Video provider keys. |
| `/prompt` | AI导演引擎 | LLM-based prompt engineering for visual assets. |
| `/movie` | 电影生成 | Specialized routes for characters, scenes, and shots. |
| `/canvas` | Canvas | Infinite canvas node graph and state management. |

### Data Flow: Request to Service
A typical request flows from the FastAPI route through dependency injection (for DB and Auth) into a dedicated Service class.

**Example: Chapter Creation Flow**
1.  **Route**: `POST /api/v1/chapters/` [backend/src/api/v1/chapters.py:112-112]() receives `ChapterCreate` schema.
2.  **Dependencies**: `get_current_user_required` validates the JWT [backend/src/api/v1/chapters.py:115-115](); `get_db` provides an `AsyncSession` [backend/src/api/v1/chapters.py:116-116]().
3.  **Service**: `ChapterService.create_chapter` [backend/src/services/chapter.py:56-58]() handles business logic, including content parsing and database transactions.

### Code Entity Mapping: API Routing
The following diagram illustrates how URL paths map to specific code entities within the FastAPI application.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        R1["User Authentication"]
        R2["Chapter Management"]
        R3["AI Key Storage"]
    end

    subgraph "Code_Entity_Space"
        APP["FastAPI(app)"]
        V1["api_router (v1/__init__.py)"]
        
        AUTH_R["auth_router (v1/auth.py)"]
        CHAP_R["chapters_router (v1/chapters.py)"]
        KEY_R["api_keys_router (v1/api_keys.py)"]
        
        LOGIN["login()"]
        GET_CHAP["get_chapters()"]
        
        AUTH_S["AuthService"]
        CHAP_S["ChapterService (services/chapter.py)"]
    end

    APP --> V1
    V1 -- "/auth" --> AUTH_R
    V1 -- "/chapters" --> CHAP_R
    V1 -- "/api-keys" --> KEY_R
    
    AUTH_R --> LOGIN
    CHAP_R --> GET_CHAP
    
    LOGIN -.-> AUTH_S
    GET_CHAP -.-> CHAP_S
    
    R1 === AUTH_R
    R2 === CHAP_R
    R3 === KEY_R
```
Sources: [backend/src/api/v1/__init__.py:50-74](), [backend/src/api/v1/chapters.py:29-46](), [backend/src/services/chapter.py:35-41]()

## Authentication & Security

AICON implements **JWT (JSON Web Token)** authentication using the `HS256` algorithm [backend/README.md:273-274]().

### Authentication Flow
1.  **Login**: Users post credentials to `/api/v1/auth/login` [backend/README.md:231-231]().
2.  **Token Generation**: Upon successful validation, the server returns a `TokenResponse` [backend/src/api/schemas/auth.py:8-8]() containing the `access_token`.
3.  **Authorization**: Subsequent requests must include the token in the `Authorization: Bearer <token>` header.
4.  **Verification**: The `get_current_user_required` dependency [backend/src/api/dependencies.py]() decodes the JWT using the `JWT_SECRET_KEY` [backend/src/core/config.py]() and retrieves the `User` model from the database.

### API Key Encryption
To protect third-party AI provider keys (OpenAI, SiliconFlow, etc.), the system uses an `API_KEY_ENCRYPTION_KEY` [backend/.env.example:41-41](). Keys are encrypted at rest in the PostgreSQL database and only decrypted in memory when making requests to providers.

Sources: [backend/README.md:15-15](), [backend/.env.example:33-36](), [backend/src/api/schemas/auth.py:6-13]()

## Request Middleware

The FastAPI application utilizes a middleware stack to handle cross-cutting concerns:

1.  **CORS Middleware**: Configured via `CORS_ORIGINS` [backend/.env.example:14-14]() to allow frontend access from specified domains.
2.  **Logging Middleware**: Uses `structlog` for structured, color-coded logging [backend/README.md:315-348](). It records request paths, method types, and execution time.
3.  **Error Handling Middleware**: Catches `BusinessLogicError` or `NotFoundError` [backend/src/services/chapter.py:22-22]() and converts them into standardized JSON error responses with appropriate HTTP status codes.

Sources: [backend/src/middleware/logging.py](), [backend/src/middleware/error.py](), [backend/src/middleware/auth.py]()

## Pydantic Schemas & Validation

All API inputs and outputs are strictly typed using Pydantic models located in `src.api.schemas` [backend/src/api/schemas/__init__.py:1-3]().

### Key Schema Categories
*   **Response Schemas**: Standardized wrappers like `ChapterListResponse` [backend/src/api/schemas/chapter.py:46-46]() which include pagination metadata (`total`, `page`, `size`).
*   **Request Schemas**: Input validation models like `ChapterCreate` [backend/src/api/schemas/chapter.py:44-44]() or `ProjectUpdate`.
*   **Conversion Logic**: Many schemas include `field_validator` methods to handle UUID to string conversions [backend/src/api/schemas/generation_history.py:23-29]() and `from_attributes = True` for ORM compatibility.

### Data Flow: Schema Validation
```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI Router
    participant Schema as Pydantic Model
    participant Service as ChapterService
    participant DB as PostgreSQL

    Client->>API: POST /chapters/ (JSON Body)
    API->>Schema: Validate ChapterCreate
    alt Invalid Data
        Schema-->>Client: 422 Unprocessable Entity
    else Valid Data
        API->>Service: create_chapter(data)
        Service->>DB: INSERT INTO chapters
        DB-->>Service: Chapter Object
        Service-->>API: Chapter Object
        API->>Schema: Transform to ChapterResponse
        Schema-->>Client: 200 OK (JSON)
    end
```
Sources: [backend/src/api/v1/chapters.py:112-135](), [backend/src/api/schemas/chapter.py:42-50](), [backend/src/services/chapter.py:56-173]()

## Health Monitoring

The API layer provides several health check endpoints to monitor the infrastructure [backend/src/api/health.py:17-17]():

*   `/health/`: Basic service availability [backend/src/api/health.py:25-25]().
*   `/health/db`: Verifies PostgreSQL connectivity via a `SELECT 1` query [backend/src/api/health.py:36-36]().
*   `/health/redis`: Pings the Redis instance used for caching and Celery [backend/src/api/health.py:58-58]().
*   `/health/celery`: Inspects the task queue for active workers [backend/src/api/health.py:85-85]().
*   `/health/system`: Returns CPU, Memory, and Disk usage statistics [backend/src/api/health.py:119-119]().

Sources: [backend/src/api/health.py:1-242]()

---

# Page: Celery Task Infrastructure

# Celery Task Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/settings.local.json
- backend/src/api/schemas/task.py
- backend/src/api/v1/files.py
- backend/src/api/v1/projects.py
- backend/src/api/v1/tasks.py
- backend/src/api/v1/users.py
- backend/src/services/__init__.py
- backend/src/services/project.py
- backend/src/tasks/__init__.py
- backend/src/tasks/app.py
- backend/src/tasks/base.py
- backend/src/tasks/bilibili_task.py
- backend/src/tasks/generate.py
- backend/src/tasks/project.py
- backend/src/tasks/transition_sync.py
- backend/tests/conftest.py
- backend/tests/integration/test_projects.py
- backend/tests/integration/test_upload.py
- backend/tests/unit/test_tasks_base.py
- docs/media/agent.png
- frontend/package-lock.json
- frontend/src/composables/useTaskPoller.js
- frontend/src/main.js
- specs/001-aicg-platform/tasks.md

</details>



The AICON platform utilizes **Celery** as its primary asynchronous task engine to handle long-running operations such as document parsing, AI image/audio generation, video synthesis, and automated publishing to Bilibili. This infrastructure ensures that the FastAPI web server remains responsive while heavy computational or I/O-bound tasks are processed in the background.

## Celery Application Configuration

The Celery application is initialized in `backend/src/tasks/app.py`. It uses **Redis** as both the message broker and the result backend [backend/src/tasks/app.py:11-15]().

### Key Configuration Parameters
- **Task Modules**: The app includes specialized modules for different business domains: `project`, `generate`, `canvas`, `movie`, and `bilibili_task` [backend/src/tasks/app.py:15-22]().
- **Reliability**: Tasks are configured with `task_acks_late=True` and `task_reject_on_worker_lost=True` to ensure that tasks are re-queued if a worker crashes during execution [backend/src/tasks/app.py:45-46]().
- **Concurrency**: `worker_prefetch_multiplier` is set to `1` to prevent a single worker from hoarding tasks, which is critical for long-running AI generation jobs [backend/src/tasks/app.py:44]().
- **Timeouts**: Global hard and soft time limits are enforced via `CELERY_TASK_TIME_LIMIT` (default 600s) and `CELERY_TASK_SOFT_TIME_LIMIT` (default 480s) [backend/src/tasks/app.py:42-43]().

### Worker Lifecycle Management
The infrastructure uses Celery signals to manage the database connection lifecycle within worker processes:
- `@worker_process_init`: Initializes the SQLAlchemy database engine when a worker process starts [backend/src/tasks/app.py:25-28]().
- `@worker_process_shutdown`: Ensures all database connections are gracefully closed when the worker exits [backend/src/tasks/app.py:30-33]().

**Sources:** [backend/src/tasks/app.py:1-55]().

## The Base Task Pattern

Since the core backend logic is built on `asyncio` and `SQLAlchemy` (Async), but Celery workers traditionally run in a synchronous execution context, a bridge is required.

### `run_async_task` and `async_task_decorator`
The system implements a custom pattern in `backend/src/tasks/base.py` to execute coroutines within Celery tasks:
1. **Global Worker Loop**: A dedicated background thread `celery-worker-async-loop` is started per worker process to host a persistent `asyncio` event loop [backend/src/tasks/base.py:23-42]().
2. **Task Decoration**: The `@async_task_decorator` wraps asynchronous functions. It automatically acquires an asynchronous database session from `get_async_db()` and injects it into the task [backend/src/tasks/base.py:74-93]().
3. **Thread-Safe Execution**: `asyncio.run_coroutine_threadsafe` is used to submit the task to the background loop and wait for the result synchronously [backend/src/tasks/base.py:63-72]().

**Diagram: Async Bridge Architecture**
```mermaid
graph TD
    subgraph "Celery Worker Process"
        A["Celery Task (Sync)"] -- "calls" --> B["@async_task_decorator"]
        B -- "submits to" --> C["Background Event Loop Thread"]
        subgraph "Async Thread"
            C -- "executes" --> D["Async Service Logic"]
            D -- "uses" --> E["AsyncSession (SQLAlchemy)"]
        end
        D -- "returns result" --> B
        B -- "unwraps" --> A
    end
```
**Sources:** [backend/src/tasks/base.py:1-95](), [backend/tests/unit/test_tasks_base.py:31-57]().

## Task Domain Modules

The infrastructure is divided into functional domains, each mapping to specific background services.

| Module | Purpose | Key Tasks |
| :--- | :--- | :--- |
| **Project** | Content Ingestion | `process_uploaded_file`: Parses TXT/DOCX into chapters/sentences [backend/src/api/v1/projects.py:122-123](). |
| **Generate** | Asset Production | `generate_prompts`, `generate_images`, `generate_audio`, `synthesize_video` [backend/src/tasks/generate.py:12-121](). |
| **Movie** | Cinematic Pipeline | Transition video generation and status synchronization [backend/src/tasks/app.py:19-20](). |
| **Bilibili** | Distribution | Automated video upload and metadata publishing [backend/src/tasks/app.py:21](). |

### Video Synthesis Routing
The `synthesize_video` task acts as a router. It inspects the `Project.type` to decide whether to use the `MovieVideoService` (for cinematic transition-based synthesis) or `VideoSynthesisService` (for standard slideshow synthesis) [backend/src/tasks/generate.py:86-121]().

**Sources:** [backend/src/tasks/generate.py:1-122](), [backend/src/api/v1/projects.py:88-134]().

## Beat Scheduler & Polling

The **Celery Beat** scheduler handles periodic maintenance and synchronization tasks.

- **Transition Sync**: The task `movie.sync_transition_video_status` runs every 30 seconds to poll external AI video providers (like Google Veo) for the status of pending transition renders [backend/src/tasks/app.py:48-53]().

### Frontend Integration
The frontend tracks these background tasks using `useTaskPoller.js`. It communicates with the `tasks.py` API router, which provides safe serialization of Celery `AsyncResult` objects, ensuring that Python exceptions are converted into JSON error messages rather than causing 500 errors [backend/src/api/v1/tasks.py:19-41]().

**Diagram: Task Lifecycle Flow**
```mermaid
sequenceDiagram
    participant API as "FastAPI (projects.py)"
    participant Broker as "Redis Broker"
    participant Worker as "Celery Worker"
    participant DB as "PostgreSQL"
    
    API->>DB: "Create Project (Status: UPLOADED)"
    API->>Broker: "Delay process_uploaded_file"
    API-->>User: "Return task_id"
    
    Worker->>Broker: "Fetch Task"
    Worker->>DB: "Update Project (Status: PARSING)"
    Note over Worker: "Run FileHandler & TextParser"
    Worker->>DB: "Save Chapters & Sentences"
    Worker->>DB: "Update Project (Status: COMPLETED)"
    Worker->>Broker: "Store Result"
```
**Sources:** [backend/src/tasks/app.py:48-54](), [backend/src/api/v1/tasks.py:44-66](), [backend/src/api/v1/projects.py:122-134]().

---

# Page: Data Models & Database Migrations

# Data Models & Database Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/senior-architect-coder.md
- backend/migrations/versions/001_create_users_table.py
- backend/migrations/versions/002_create_projects_table.py
- backend/migrations/versions/003_add_archived_status.py
- backend/migrations/versions/004_create_content_tables.py
- backend/migrations/versions/007_create_bgm_table.py
- backend/migrations/versions/009_create_bilibili_tables.py
- backend/migrations/versions/010_fix_publish_task_relation.py
- backend/src/api/schemas/chapter.py
- backend/src/api/schemas/paragraph.py
- backend/src/api/schemas/project.py
- backend/src/api/v1/auth.py
- backend/src/api/v1/paragraphs.py
- backend/src/core/database.py
- backend/src/middleware/auth.py
- backend/src/middleware/error.py
- backend/src/middleware/logging.py
- backend/src/models/__init__.py
- backend/src/models/bgm.py
- backend/src/models/chapter.py
- backend/src/models/paragraph.py
- backend/src/models/project.py
- backend/src/models/sentence.py
- backend/src/models/user.py
- backend/src/services/base.py
- backend/src/services/bgm_service.py
- backend/src/services/paragraph.py

</details>



This section details the persistence layer of the AICON platform. The system utilizes **SQLAlchemy** as the Object-Relational Mapper (ORM) and **Alembic** for database migration management. The data architecture follows a hierarchical structure where content is decomposed from projects down to individual sentences for granular AI processing.

## Base Model & Service Pattern

All database models inherit from a common `BaseModel`, which provides standardized tracking fields such as `id` (UUID), `created_at`, and `updated_at` [backend/src/models/base.py](). This ensures consistency across the schema and simplifies audit logging.

The backend implements a `BaseService` pattern to encapsulate database operations. Services are initialized with an `AsyncSession` and provide helper methods for transaction management [backend/src/services/base.py:18-70]().

### Data Access Flow
The following diagram illustrates how the API layer interacts with the Service layer and the underlying PostgreSQL database.

**Entity Interaction: API to Database**
```mermaid
graph TD
    subgraph "FastAPI Layer"
        R["Route (e.g., /paragraphs)"]
        S["Pydantic Schema (ParagraphCreate)"]
    end

    subgraph "Service Layer (ParagraphService)"
        PS["ParagraphService.create_paragraph"]
        BS["BaseService.commit()"]
    end

    subgraph "Code Entity Space (SQLAlchemy)"
        M["Model: Paragraph"]
        DB[("PostgreSQL DB")]
    end

    R -->|Validates| S
    R -->|Invokes| PS
    PS -->|Instantiates| M
    PS -->|Calls| BS
    BS -->|Executes SQL| DB
```
Sources: [backend/src/services/base.py:18-70](), [backend/src/services/paragraph.py:31-152](), [backend/src/api/schemas/paragraph.py:13-26]()

## Core Content Entities

The platform's content hierarchy is strictly structured to support the AI generation pipeline.

| Entity | Role | Key Relationships |
| :--- | :--- | :--- |
| **Project** | Root container for a video project. Stores file metadata and overall processing status [backend/src/models/project.py:33-71](). | One-to-Many with `Chapter` |
| **Chapter** | Logical division of a document. Tracks video duration and confirmation status [backend/src/models/chapter.py:33-67](). | Many-to-One with `Project`, One-to-Many with `Paragraph` |
| **Paragraph** | Intermediate text block used for editorial control (Keep/Edit/Delete) [backend/src/models/paragraph.py:28-55](). | Many-to-One with `Chapter`, One-to-Many with `Sentence` |
| **Sentence** | The atomic unit of generation. Stores prompts, image URLs, and audio assets [backend/src/models/sentence.py:32-70](). | Many-to-One with `Paragraph` |

### Content State Machines
Entities transition through various statuses as background Celery tasks process them.

*   **ProjectStatus**: `UPLOADED` → `PARSING` → `PARSED` → `GENERATING` → `COMPLETED` [backend/src/models/project.py:16-24]().
*   **SentenceStatus**: `PENDING` → `PROCESSING` → `GENERATED_PROMPTS` → `GENERATED_IMAGE` → `GENERATED_AUDIO` → `COMPLETED` [backend/src/models/sentence.py:22-29]().

**Natural Language to Code Entity Mapping**
```mermaid
flowchart LR
    subgraph "Natural Language Concepts"
        Doc["Uploaded Document"]
        Part["Story Part"]
        Text["Text Block"]
        Line["Individual Line"]
    end

    subgraph "Code Entity Space (SQLAlchemy Models)"
        Project["Project Model"]
        Chapter["Chapter Model"]
        Paragraph["Paragraph Model"]
        Sentence["Sentence Model"]
    end

    Doc <==> Project
    Part <==> Chapter
    Text <==> Paragraph
    Line <==> Sentence

    Project -- "has_many" --> Chapter
    Chapter -- "has_many" --> Paragraph
    Paragraph -- "has_many" --> Sentence
```
Sources: [backend/src/models/project.py:62](), [backend/src/models/chapter.py:60](), [backend/src/models/paragraph.py:47](), [backend/src/models/sentence.py:62]()

## Supporting Entities

Beyond the core content hierarchy, the database manages auxiliary entities for system functionality:

*   **User**: Handles authentication and ownership [backend/src/models/user.py]().
*   **APIKey**: Manages external AI provider credentials (LLM, TTS, Image Gen) [backend/src/models/api_key.py]().
*   **BGM**: Stores background music metadata and MinIO object keys [backend/src/models/bgm.py]().
*   **Canvas**: Complex models for the infinite workspace, including `CanvasDocument`, `CanvasItem`, and `CanvasConnection` [backend/src/models/canvas.py]().
*   **Movie**: Specific models for the cinematic pipeline, including `MovieCharacter`, `MovieScene`, and `MovieShot` [backend/src/models/movie.py]().

## Database Migrations (Alembic)

The system uses Alembic to manage schema evolution. Migrations are located in `backend/migrations/versions/`.

### Migration History Key Points
*   **001-002**: Initial setup for `users` and `projects` tables.
*   **004**: Implementation of core content tables (`chapters`, `paragraphs`, `sentences`) with PostgreSQL triggers for `updated_at` timestamps [backend/migrations/versions/004_create_content_tables.py:21-138]().
*   **007**: Addition of the `bgm` table for audio asset management [backend/migrations/versions/007_create_bgm_table.py]().
*   **009-010**: Integration of `bilibili_accounts` and `publish_tasks` for content distribution [backend/migrations/versions/009_create_bilibili_tables.py]().

### Trigger Implementation
For high-precision timestamping, the migration `004` defines PL/pgSQL functions and triggers that automatically update the `updated_at` column before any row modification [backend/migrations/versions/004_create_content_tables.py:86-138]().

Sources: [backend/migrations/versions/004_create_content_tables.py:1-155](), [backend/src/models/__init__.py:1-61]()

---

# Page: Storage & File Handling

# Storage & File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/settings.local.json
- backend/src/api/v1/files.py
- backend/src/api/v1/projects.py
- backend/src/api/v1/users.py
- backend/src/services/project.py
- backend/src/services/project_processing.py
- backend/src/services/provider/vector_engine_provider.py
- backend/src/services/text_parser.py
- backend/src/utils/__init__.py
- backend/src/utils/file_handlers.py
- backend/src/utils/image_utils.py
- backend/src/utils/storage.py
- backend/src/utils/text_utils.py
- backend/tests/unit/test_text_parser.py
- docs/PROMOTION.md
- docs/deployment-guide.md

</details>



This page details the integration of MinIO object storage within the AICON platform. It covers the abstraction layer used for file operations, bucket management, presigned URL generation, and the patterns for handling media assets across the backend services.

## StorageClient Abstraction

The platform uses a centralized `MinIOStorage` class to interface with the object storage server. This class wraps the official MinIO Python SDK to provide asynchronous-friendly wrappers and standardized path generation.

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `MinIOStorage` | Primary client class for all MinIO operations. | [backend/src/utils/storage.py:26-29]() |
| `get_storage_client` | Factory function to initialize and return a singleton storage instance. | [backend/src/utils/storage.py:284-293]() |
| `StorageError` | Custom exception for storage-related failures. | [backend/src/utils/storage.py:21-23]() |

### Code Entity Mapping: Storage Infrastructure

The following diagram illustrates how high-level storage requirements map to specific code entities within the `src.utils.storage` module.

"Storage Infrastructure Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Upload a file'"]
        B["'Get a temporary link'"]
        C["'Check if bucket exists'"]
    end

    subgraph "Code Entity Space (src.utils.storage)"
        A --> U["MinIOStorage.upload_file()"]
        A --> UP["MinIOStorage.upload_file_from_path()"]
        B --> P["MinIOStorage.get_presigned_url()"]
        C --> E["MinIOStorage.ensure_bucket_exists()"]
    end

    U -- "Uses" --> G["MinIOStorage.generate_object_key()"]
    UP -- "Uses" --> G
```
Sources: [backend/src/utils/storage.py:26-293]()

## Bucket & Key Management

### Bucket Initialization
The system ensures the required bucket (defined by `MINIO_BUCKET_NAME` in settings) exists upon the first storage operation. If missing, it creates the bucket and applies a public read policy for the `public/` prefix to facilitate direct asset access where appropriate [backend/src/utils/storage.py:40-66]().

### Object Key Generation
To prevent collisions and organize data, object keys follow a structured hierarchy:
`uploads/{user_id}/{date_str}/{uuid}.{ext}`

This is implemented in `generate_object_key`, which ensures every file has a unique identifier regardless of the original filename [backend/src/utils/storage.py:67-85]().

## File Handling Patterns

### Upload Workflows
AICON supports three primary upload patterns:
1.  **Direct Stream Upload**: Used in API endpoints where a `FastAPI.UploadFile` is received [backend/src/utils/storage.py:87-161]().
2.  **Local Path Upload**: Used by background tasks (e.g., FFmpeg processing) to move locally generated files to permanent storage [backend/src/utils/storage.py:162-231]().
3.  **Text-to-File Upload**: The `ProjectService` converts raw text input into a `.txt` file via a `tempfile`, which is then uploaded to MinIO [backend/src/services/project.py:164-202]().

### Presigned URL Generation
For security, files are not generally public. The system generates presigned URLs with a configurable expiration (defaulting to 7 days) to allow the frontend to display images and videos [backend/src/utils/storage.py:233-255]().

### Data Flow: Text-to-Project Storage
This diagram tracks the flow of data from a raw text string to a stored object in MinIO and a record in PostgreSQL.

"Text-to-Project Storage Flow"
```mermaid
sequenceDiagram
    participant P as ProjectService
    participant T as tempfile
    participant S as MinIOStorage
    participant DB as PostgreSQL

    P->>P: Calculate MD5 Hash
    P->>T: Write content to .txt
    P->>S: upload_file(temp_path)
    S->>S: generate_object_key()
    S-->>P: Return object_key
    P->>DB: Create Project(file_path=object_key)
    P->>T: Delete temp file
```
Sources: [backend/src/services/project.py:127-226](), [backend/src/utils/storage.py:87-153]()

## Image & Media Specific Handling

The `image_utils.py` module provides specialized logic for handling AI-generated imagery which may arrive as URLs, Base64 strings, or Data URLs.

*   **Extraction & Upload**: `extract_and_upload_image` identifies the format from an AI provider response, downloads/decodes it if necessary, and persists it to MinIO [backend/src/utils/image_utils.py:57-99]().
*   **Internal Optimization**: When downloading images, if the URL is detected as an internal MinIO URL, the system attempts to read directly from the storage client to bypass potential networking issues within Docker environments [backend/src/utils/image_utils.py:171-205]().

## Cleanup and Integrity

### Orphaned File Cleanup
During project re-parsing or deletion, the system manages data integrity:
*   **Project Re-processing**: `ProjectProcessingService._clean_existing_data` deletes database records for chapters, paragraphs, and sentences but maintains the original uploaded file in MinIO to allow for retries [backend/src/services/project_processing.py:171-206]().
*   **File Deletion**: The `MinIOStorage.delete_file` method is used to remove objects from the bucket when projects or assets are explicitly deleted [backend/src/utils/storage.py:257-273]().

### Integrity Checks
The `ProjectService` calculates and stores a `file_hash` (MD5) for uploaded content [backend/src/services/project.py:108](). This hash is used to verify content consistency and could be used for future de-duplication efforts.

Sources: [backend/src/services/project.py:63-121](), [backend/src/services/project_processing.py:171-206](), [backend/src/utils/storage.py:257-273](), [backend/src/utils/image_utils.py:57-214]()

---

# Page: AI Provider System

# AI Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/services/api_key.py
- backend/src/services/provider/base.py
- backend/src/services/provider/custom_provider.py
- backend/src/services/provider/deepseek_provider.py
- backend/src/services/provider/factory.py
- backend/src/services/provider/openai_provider.py
- backend/src/services/provider/siliconflow_provider.py
- backend/src/services/provider/volcengine_provider.py
- frontend/src/services/api.js
- frontend/src/stores/auth.js
- frontend/src/tests/unit/services/api-auth.test.js

</details>



The **AI Provider System** is a unified abstraction layer designed to decouple the platform's business logic from specific AI model vendors. It provides a standardized interface for text generation (LLM), image synthesis, and audio production, allowing the platform to route requests across multiple backends such as SiliconFlow, DeepSeek, OpenAI, and Volcengine.

### System Architecture

The system is built on a factory pattern that instantiates provider-specific wrappers. These wrappers implement a common interface, ensuring that higher-level services (like the Director Engine or Movie Studio) can remain agnostic of the underlying API protocols.

#### Provider Entity Mapping
The following diagram illustrates how the abstract provider concepts map to specific classes and factory logic within the codebase.

**Provider Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Request"]
        B["Image Request"]
        C["Audio Request"]
    end

    subgraph "Code Entity Space (backend/src/services/provider/)"
        D["ProviderFactory"]
        E["BaseLLMProvider (ABC)"]
        
        F["SiliconFlowProvider"]
        G["OpenAIProvider"]
        H["DeepSeekProvider"]
        I["VolcengineProvider"]
        J["CustomProvider"]
        K["VectorEngineProvider"]

        D -- "creates" --> F
        D -- "creates" --> G
        D -- "creates" --> H
        D -- "creates" --> I
        D -- "creates" --> J
        D -- "creates" --> K

        F & G & H & I & J & K -- "implements" --> E
    end

    A --> D
    B --> D
    C --> D
```
**Sources:** [backend/src/services/provider/factory.py:11-34](), [backend/src/services/provider/base.py:94-138]()

### Core Components

#### 1. Provider Abstraction
All providers inherit from `BaseLLMProvider` [backend/src/services/provider/base.py:94](), which enforces three primary asynchronous methods:
*   `completions()`: For chat and text generation [backend/src/services/provider/base.py:103-112]().
*   `generate_image()`: For text-to-image tasks [backend/src/services/provider/base.py:115-124]().
*   `generate_audio()`: For text-to-speech (TTS) tasks [backend/src/services/provider/base.py:126-137]().

This layer also includes a `log_provider_call` decorator that automatically records request parameters, base URLs, and response latencies for debugging [backend/src/services/provider/base.py:13-61]().

For a deep dive into specific implementations like Gemini support or concurrency handling, see **[Provider Abstraction & Implementations](#3.1)**.

#### 2. API Key & Configuration Management
The system supports multi-tenancy by allowing users to provide their own API keys. Keys are managed via the `APIKeyService` [backend/src/services/api_key.py:20](), which handles:
*   **Encryption at Rest**: Keys are encrypted before being stored in the database [backend/src/services/api_key.py:55]().
*   **Usage Tracking**: The system increments `usage_count` every time a key is successfully utilized [backend/src/services/api_key.py:213-231]().
*   **Dynamic Model Discovery**: Certain providers (like SiliconFlow) support fetching available models directly from their `/v1/models` endpoint [backend/src/services/api_key.py:258-270]().

For details on encryption, CRUD operations, and the frontend settings view, see **[API Key Management](#3.2)**.

### Request Routing Flow
The platform uses a `ProviderFactory` to resolve which concrete class to use based on the user's selected configuration.

**Request Lifecycle**
```mermaid
sequenceDiagram
    participant App as Task/Service
    participant Factory as ProviderFactory
    participant DB as APIKey Table
    participant Prov as ConcreteProvider
    participant External as External AI API

    App->>DB: Fetch APIKey (provider, key, base_url)
    DB-->>App: Key Data
    App->>Factory: create(provider, key, base_url)
    Factory->>Prov: __init__(api_key, base_url)
    Prov-->>Factory: Instance
    Factory-->>App: BaseLLMProvider Instance
    App->>Prov: completions(model, messages)
    Prov->>External: POST /v1/chat/completions
    External-->>Prov: JSON Response
    Prov-->>App: Normalized Result
```
**Sources:** [backend/src/services/provider/factory.py:14-31](), [backend/src/services/api_key.py:233-255](), [backend/src/services/provider/siliconflow_provider.py:39-56]()

### Key Implementation Details

| Feature | Description | File Reference |
|:---|:---|:---|
| **Concurrency Control** | Uses `asyncio.Semaphore` to limit simultaneous requests per provider instance. | [backend/src/services/provider/custom_provider.py:35]() |
| **Response Normalization** | The `CustomProvider` wraps non-standard responses (like Gemini) into OpenAI-compatible objects. | [backend/src/services/provider/custom_provider.py:93-162]() |
| **Sanitized Logging** | Logs are automatically truncated and sensitive info is scrubbed via `_sanitize_for_log`. | [backend/src/services/provider/base.py:64-75]() |
| **Timeout Policy** | Default 300-second (5-minute) timeout for long-running generation tasks. | [backend/src/services/provider/volcengine_provider.py:28]() |

**Sources:** [backend/src/services/provider/custom_provider.py:35-162](), [backend/src/services/provider/base.py:64-75](), [backend/src/services/provider/volcengine_provider.py:28]()

---
*   **Next: [Provider Abstraction & Implementations](#3.1)** — Detailed look at class hierarchies and specific vendor logic.
*   **Next: [API Key Management](#3.2)** — Security, storage, and frontend configuration of provider credentials.

---

# Page: Provider Abstraction & Implementations

# Provider Abstraction & Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/services/api_key.py
- backend/src/services/provider/base.py
- backend/src/services/provider/custom_provider.py
- backend/src/services/provider/deepseek_provider.py
- backend/src/services/provider/factory.py
- backend/src/services/provider/openai_provider.py
- backend/src/services/provider/siliconflow_provider.py
- backend/src/services/provider/vector_engine_provider.py
- backend/src/services/provider/volcengine_provider.py
- backend/src/utils/image_utils.py
- backend/tests/unit/test_custom_provider.py
- docs/PROMOTION.md
- docs/deployment-guide.md
- frontend/src/components/canvas/CanvasGenerationHistoryDrawer.vue
- frontend/src/services/api.js
- frontend/src/stores/auth.js
- frontend/src/tests/unit/services/api-auth.test.js

</details>



The AI Provider System in AICON is designed around a strict abstraction layer that separates business logic (like prompt engineering or content parsing) from the technicalities of communicating with various AI backends. This architecture allows the platform to support a wide range of LLM, image, and video generation providers while maintaining a consistent interface for the rest of the application.

## Core Abstraction: BaseLLMProvider

All LLM and multi-modal providers must inherit from the `BaseLLMProvider` abstract base class. This interface ensures that every implementation provides a standard set of asynchronous methods for text completions, image generation, and audio synthesis [backend/src/services/provider/base.py:94-137]().

### Key Interface Methods
| Method | Description |
| :--- | :--- |
| `completions` | Standard chat completion interface (OpenAI compatible) [backend/src/services/provider/base.py:103-112](). |
| `generate_image` | Text-to-image generation interface [backend/src/services/provider/base.py:115-124](). |
| `generate_audio` | Text-to-speech (TTS) generation interface [backend/src/services/provider/base.py:126-137](). |

### Logging and Decorators
The system utilizes a `log_provider_call` decorator to wrap all provider methods. This decorator automatically records request parameters (sanitized to remove sensitive data), base URLs, and execution timing, which is critical for debugging distributed AI tasks [backend/src/services/provider/base.py:13-61]().

**Sources:**
- [backend/src/services/provider/base.py:1-138]()

---

## Provider Factory & Concurrency Control

The `ProviderFactory` is the central entry point for instantiating provider clients based on user configuration. It maps provider strings (e.g., "openai", "siliconflow") to their respective concrete classes [backend/src/services/provider/factory.py:11-34]().

### Concurrency Management
To prevent API rate-limiting and manage system load, every provider implementation utilizes an `asyncio.Semaphore`. This limits the number of simultaneous outgoing requests per provider instance, typically defaulting to 5 concurrent tasks [backend/src/services/provider/siliconflow_provider.py:37](), [backend/src/services/provider/custom_provider.py:35]().

### System Entity Relationship
The following diagram illustrates how the `ProviderFactory` bridges the configuration space (API Keys) to the execution space (Provider Classes).

**Provider Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserConfig["User API Key Config"]
    end

    subgraph "Code Entity Space"
        Factory["ProviderFactory.create()"]
        KeyService["APIKeyService"]
        Base["BaseLLMProvider"]
        
        Silicon["SiliconFlowProvider"]
        Custom["CustomProvider"]
        Volc["VolcengineProvider"]
        Vector["VectorEngineProvider"]
    end

    UserConfig -- "provider_name, api_key" --> KeyService
    KeyService -- "instantiate" --> Factory
    Factory -- "match 'siliconflow'" --> Silicon
    Factory -- "match 'custom'" --> Custom
    Factory -- "match 'volcengine'" --> Volc
    Factory -- "match 'vectorengine'" --> Vector
    
    Silicon -- "inherits" --> Base
    Custom -- "inherits" --> Base
    Volc -- "inherits" --> Base
```

**Sources:**
- [backend/src/services/provider/factory.py:1-34]()
- [backend/src/services/api_key.py:20-63]()
- [backend/src/services/provider/siliconflow_provider.py:13-38]()

---

## Concrete Implementations

### SiliconFlow & OpenAI-Compatible Providers
Most providers (SiliconFlow, DeepSeek, Volcengine/Doubao) are implemented as "pure" wrappers around the `AsyncOpenAI` client. They perform no prompt modification or business logic, acting solely as a pass-through with concurrency control [backend/src/services/provider/siliconflow_provider.py:13-23]().

- **SiliconFlowProvider**: Connects to `https://api.siliconflow.cn/v1` [backend/src/services/provider/siliconflow_provider.py:25]().
- **DeepSeekProvider**: Connects to `https://api.deepseek.com` [backend/src/services/provider/deepseek_provider.py:21]().
- **VolcengineProvider**: Connects to the Ark OpenAI-compatible endpoint `https://ark.cn-beijing.volces.com/api/v3` [backend/src/services/provider/volcengine_provider.py:27]().

### CustomProvider (Gemini & Multi-Protocol)
The `CustomProvider` is a specialized implementation that supports standard OpenAI-compatible endpoints but includes custom logic for **Google Gemini** models.

- **Response Normalization**: Gemini returns image data in a nested `candidates[0].content.parts` structure. `CustomProvider` includes a `_wrap_gemini_response` method to convert this into a standard OpenAI-like object containing either a URL or `b64_json` [backend/src/services/provider/custom_provider.py:93-162]().
- **Persona Support**: The `generate_image_gemini` method handles "reference_images" for character consistency, downloading images from MinIO or external URLs and converting them to Base64 for the Gemini multi-modal prompt [backend/src/services/provider/custom_provider.py:164-200]().

### VectorEngineProvider (Veo)
Unlike the LLM providers, `VectorEngineProvider` is dedicated to video generation via the `api.vectorengine.ai` service. It handles a task-based lifecycle:
1. `create_video`: Submits a prompt and reference images to start a generation task [backend/src/services/provider/vector_engine_provider.py:23-58]().
2. `get_task_status`: Polls for task completion [backend/src/services/provider/vector_engine_provider.py:60-73]().
3. `get_video_content`: Retrieves the final download URL [backend/src/services/provider/vector_engine_provider.py:75-88]().

**Sources:**
- [backend/src/services/provider/custom_provider.py:14-162]()
- [backend/src/services/provider/vector_engine_provider.py:8-89]()
- [backend/src/services/provider/volcengine_provider.py:12-30]()

---

## Response Normalization & Image Handling

Since different providers return images in varying formats (direct URLs, Base64 strings, or Data URLs), the system uses `image_utils.py` to normalize these into internal storage keys.

**Image Data Flow**
```mermaid
graph LR
    subgraph "Provider Output"
        Raw["Raw Provider Response"]
    end

    subgraph "Normalization Logic (image_utils.py)"
        Extract["_extract_image_bytes"]
        Download["_download_image_from_url"]
        Upload["extract_and_upload_image"]
    end

    subgraph "Internal Storage"
        MinIO["MinIO Object Storage"]
    end

    Raw --> Extract
    Extract -- "If Base64" --> Upload
    Extract -- "If URL" --> Download
    Download --> Upload
    Upload -- "object_key" --> MinIO
```

### Key Utilities
- **`extract_and_upload_image`**: The high-level function that takes a raw response and ensures the image is persisted in the system's MinIO bucket, returning a stable `object_key` [backend/src/utils/image_utils.py:57-99]().
- **`_download_image_from_url`**: Smart downloader that detects if a URL points to the internal MinIO instance. If it does, it bypasses the network and reads directly from the filesystem to avoid "localhost" resolution issues within Docker containers [backend/src/utils/image_utils.py:146-205]().

**Sources:**
- [backend/src/utils/image_utils.py:17-214]()

---

# Page: API Key Management

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- backend/README.md
- backend/src/api/schemas/api_key.py
- backend/src/api/schemas/generation_history.py
- backend/src/api/schemas/image.py
- backend/src/api/schemas/prompt.py
- backend/src/api/v1/__init__.py
- backend/src/api/v1/api_keys.py
- backend/src/api/v1/chapters.py
- backend/src/api/v1/image.py
- backend/src/services/api_key.py
- backend/src/services/chapter.py
- backend/src/services/provider/custom_provider.py
- frontend/src/components/studio/BatchGenerateImagesDialog.vue
- frontend/src/components/studio/GeneratePromptsDialog.vue
- frontend/src/components/studio/RegeneratePromptsDialog.vue
- frontend/src/components/studio/SentenceCard.vue
- frontend/src/composables/useDirectorEngine.js
- frontend/src/services/apiKeys.js
- frontend/src/views/APIKeys.vue
- frontend/src/views/settings/APIKeysSettings.vue

</details>



The API Key Management system provides a centralized infrastructure for managing external AI provider credentials. It handles secure storage, lifecycle management (CRUD), and dynamic model discovery, ensuring that other subsystems (Director Engine, Movie Studio, Infinite Canvas) can securely access LLM, Image, and Video generation services.

## System Architecture & Data Flow

The system follows a tiered architecture where the `APIKeyService` acts as the primary orchestrator between the FastAPI controllers and the encrypted database layer.

### Key Management Data Flow
The following diagram illustrates the flow of an API key from creation to usage in a generation task.

**API Key Lifecycle and Usage Flow**
```mermaid
graph TD
    subgraph "Frontend (Vue 3)"
        A["APIKeysSettings.vue"] -- "CRUD Requests" --> B["apiKeysService.js"]
    end

    subgraph "Backend API Layer (FastAPI)"
        B -- "POST/GET/PUT/DELETE" --> C["api_v1.api_keys.router"]
        C -- "Dependency Injection" --> D["APIKeyService"]
    end

    subgraph "Service & Model Layer"
        D -- "Encrypt/Decrypt" --> E["APIKey Model"]
        E -- "SQLAlchemy ORM" --> F[("PostgreSQL")]
        D -- "Dynamic Discovery" --> G["SiliconFlow /v1/models"]
    end

    subgraph "Consumer Services"
        H["PromptService"] -- "Get Active Key" --> D
        I["ImageService"] -- "Get Active Key" --> D
        J["CustomProvider"] -- "Execute Request" --> K["External AI API"]
    end

    D -.-> J
```
**Sources:** [backend/src/api/v1/api_keys.py:29-64](), [backend/src/services/api_key.py:20-63](), [frontend/src/services/apiKeys.js:10-86]()

## Security and Encryption at Rest

API keys are never stored in plain text. The system utilizes a symmetric encryption strategy defined in the `APIKey` model.

- **Encryption Key**: Loaded from the `API_KEY_ENCRYPTION_KEY` environment variable [backend/.env.example:41-41]().
- **Implementation**: The `APIKey` model uses `set_api_key()` to encrypt the raw string before persisting to the database and `get_api_key()` to decrypt it for provider use [backend/src/services/api_key.py:55-55]().
- **Masking**: When returning keys to the frontend, the `to_dict(mask_key=True)` method ensures only the prefix and suffix are visible (e.g., `sk-sh...9f2`) [backend/src/api/v1/api_keys.py:52-54]().

## Provider Abstraction & Model Discovery

The platform supports both static and dynamic model discovery to adapt to frequently updated provider offerings.

### Static vs. Dynamic Discovery
- **Static Discovery**: Hardcoded mappings for standard providers (OpenAI, DeepSeek).
- **Dynamic Discovery**: For providers like SiliconFlow, the system queries the `/v1/models` endpoint using the user's specific key to fetch available models in real-time [backend/src/services/api_key.py:258-265]().

### API Key Service Functions
| Function | Description | Source |
| :--- | :--- | :--- |
| `create_api_key` | Validates, encrypts, and persists a new provider key. | [backend/src/services/api_key.py:23-63]() |
| `get_user_api_keys` | Retrieves paginated keys for a specific user with filtering. | [backend/src/services/api_key.py:65-114]() |
| `update_usage` | Increments `usage_count` and updates `last_used_at` timestamp. | [backend/src/services/api_key.py:213-231]() |
| `get_models` | Routes to specific provider logic to list available LLM/Image/Video models. | [backend/src/services/api_key.py:258-270]() |

## Backend implementation: APIKeyService

The `APIKeyService` inherits from `BaseService` and manages the database session lifecycle.

**Code Entity Relationship**
```mermaid
classDiagram
    class APIKeyService {
        +create_api_key(user_id, name, provider, api_key)
        +get_user_api_keys(user_id, provider, status)
        +update_usage(key_id, user_id)
        +get_models(key_id, user_id, model_type)
    }
    class APIKey {
        +String id
        +String encrypted_key
        +String provider
        +Integer usage_count
        +set_api_key(raw_key)
        +get_api_key()
    }
    class CustomProvider {
        +AsyncOpenAI client
        +completions()
        +generate_image()
    }
    APIKeyService --> APIKey : Manages
    CustomProvider ..> APIKey : Uses Decrypted Key
```
**Sources:** [backend/src/services/api_key.py:20-30](), [backend/src/services/provider/custom_provider.py:14-35]()

### Deletion Logic
When an API key is deleted, the system performs a "soft reference cleanup":
1. It identifies all `MovieGenerationHistory` records linked to the key [backend/src/services/api_key.py:201-205]().
2. It sets the `api_key_id` in those records to `NULL` to preserve history while allowing the key to be removed from the `api_keys` table [backend/src/services/api_key.py:208-211]().

## Frontend: API Keys Settings View

The frontend provides a management interface within the Settings module.

- **Component**: `APIKeysSettings.vue` (and `APIKeys.vue` for dedicated management).
- **Service**: `apiKeysService.js` wraps the Axios calls to the `/api/v1/api-keys/` endpoints [frontend/src/services/apiKeys.js:10-10]().
- **Utilities**: `apiKeyUtils.js` provides UI helpers for mapping provider IDs (e.g., `siliconflow`) to display names and icons [frontend/src/services/apiKeys.js:91-156]().

### Supported Providers
The UI currently supports a curated list of providers via `getProviderOptions()`:
- **SiliconFlow**: Primary provider for high-concurrency image and LLM tasks [frontend/src/services/apiKeys.js:198-198]().
- **Custom**: For OpenAI-compatible endpoints [frontend/src/services/apiKeys.js:199-199]().

**Sources:** [frontend/src/services/apiKeys.js:189-201](), [backend/src/api/v1/api_keys.py:26-30]()

---

# Page: Picture Narration Studio (Director Engine)

# Picture Narration Studio (Director Engine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/sentence.py
- backend/src/api/v1/prompt.py
- backend/src/api/v1/sentences.py
- backend/src/services/prompt.py
- backend/src/services/sentence.py
- frontend/src/components/studio/ChapterFormDialog.vue
- frontend/src/components/studio/ChapterNav.vue
- frontend/src/components/studio/ParagraphStream.vue
- frontend/src/components/studio/PromptDialog.vue
- frontend/src/components/studio/SentenceInspector.vue
- frontend/src/services/chapters.js
- frontend/src/services/paragraphs.js
- frontend/src/services/sentences.js
- frontend/src/views/studio/ContentStudio.vue
- frontend/src/views/studio/DirectorEngine.vue

</details>



The **Picture Narration Studio** is the core workflow for transforming static text (novels, scripts, or articles) into synchronized multimedia content. It operates on a hierarchical data model where a Project is divided into Chapters, Paragraphs, and finally Sentences, which serve as the atomic unit for AI generation.

## Overview

The workflow is split into two primary phases:
1.  **Content Studio**: A refinement stage where raw parsed text is edited, restructured, and "confirmed" for production.
2.  **Director Engine**: An AI-driven production stage where confirmed text is used to generate visual prompts, images, audio, and final video assets.

### System Flow Diagram

The following diagram illustrates the transition from text parsing to asset synthesis, mapping high-level steps to their respective code entities.

**Text to Asset Workflow**
```mermaid
graph TD
    subgraph "Content Studio (Refinement)"
        A["Raw Text"] --> B["ContentStudio.vue"]
        B --> C["ChapterNav.vue"]
        B --> D["ParagraphStream.vue"]
        B --> E["SentenceInspector.vue"]
        E --> F["Chapter Confirmation"]
    end

    subgraph "Director Engine (Production)"
        F --> G["DirectorEngine.vue"]
        G --> H["PromptService (LLM)"]
        H --> I["ImageService (Diffusion)"]
        H --> J["AudioService (TTS)"]
        I & J --> K["VideoSynthesisService (FFmpeg)"]
    end

    style F stroke-width:4px
```
**Sources:** [frontend/src/views/studio/ContentStudio.vue:1-54](), [frontend/src/views/studio/DirectorEngine.vue:25-78](), [backend/src/services/prompt.py:102-117]()

---

## 4.1 Director Engine & Prompt Generation
The **Director Engine** is the "AI Director" interface. Its primary responsibility is converting Chinese narrative sentences into descriptive English prompts suitable for Stable Diffusion or Midjourney.

*   **Logic**: It uses the `PromptService` to interface with LLMs (DeepSeek, Doubao, etc.).
*   **Styles**: Supports presets like `cinematic`, `anime`, and `ink` defined in `STYLE_TEMPLATES`.
*   **Task Management**: Generations are dispatched as asynchronous Celery tasks (`generate_prompts` or `generate_prompts_by_ids`).

For details, see [Director Engine & Prompt Generation](#4.1).

**Sources:** [backend/src/services/prompt.py:112-130](), [backend/src/api/v1/prompt.py:27-64](), [frontend/src/views/studio/DirectorEngine.vue:81-94]()

---

## 4.2 Content Studio & Chapter Editing
Before generation begins, users utilize the **Content Studio** to ensure the text structure is correct. This view provides a three-column layout for navigating chapters, editing paragraph flow, and inspecting individual sentences.

*   **ChapterNav**: Manages the chapter hierarchy and filtering [frontend/src/components/studio/ChapterNav.vue:2-41]().
*   **ParagraphStream**: Allows users to "Keep", "Edit", or "Delete" paragraphs to control the narrative pacing [frontend/src/components/studio/ParagraphStream.vue:48-58]().
*   **SentenceInspector**: Provides granular control over the specific sentences that will eventually trigger image/audio generation [frontend/src/components/studio/SentenceInspector.vue:45-101]().

For details, see [Content Studio & Chapter Editing](#4.2).

**Sources:** [frontend/src/views/studio/ContentStudio.vue:97-188](), [backend/src/services/sentence.py:21-80]()

---

## 4.3 Image & Audio Generation
Once prompts are finalized, the system moves to asset generation. This phase handles the heavy lifting of calling external APIs for visual and auditory content.

*   **Image Generation**: Uses the generated `image_prompt` to create visuals. Users can regenerate specific images or batch-process entire chapters.
*   **Audio Generation**: Converts sentence content into speech via TTS providers. It also manages the generation of subtitles and their timing.
*   **Status Tracking**: Sentences track their own `SentenceStatus` (e.g., `PENDING`, `COMPLETED`) to manage the UI state in `DirectorEngine.vue`.

For details, see [Image & Audio Generation](#4.3).

**Sources:** [backend/src/api/schemas/sentence.py:47-63](), [frontend/src/views/studio/DirectorEngine.vue:97-112](), [backend/src/services/sentence.py:95-133]()

---

## 4.4 Video Synthesis & Export
The final stage aggregates all sentence-level assets (Image + Audio + Subtitles) into a cohesive video file.

*   **Synthesis**: The `VideoSynthesisService` uses FFmpeg to stitch assets together, applying transitions and background music.
*   **Export**: Supports direct video export or generating a project file for **JianYing (CapCut)**, allowing for further manual post-production.
*   **Material Check**: Before synthesis, the system runs a check via `checkChapterMaterials` to ensure no sentences are missing required assets.

For details, see [Video Synthesis & Export](#4.4).

**Sources:** [frontend/src/views/studio/DirectorEngine.vue:69-76](), [frontend/src/services/chapters.js:88-98]()

---

## Code Entity Mapping

This diagram bridges the gap between the UI components and the backend services/models they interact with.

**System Entity Relationship**
```mermaid
classDiagram
    class DirectorUI["DirectorEngine.vue"] {
        +selectedChapterId
        +handleGeneratePrompts()
        +handleExportToJianYing()
    }
    class PromptSvc["PromptService"] {
        +STYLE_TEMPLATES
        +generate_prompts()
    }
    class SentenceModel["Sentence (DB Model)"] {
        +id: UUID
        +content: String
        +image_prompt: String
        +image_url: String
        +audio_url: String
    }
    class ChapterSvc["ChapterService"] {
        +confirmChapter()
        +checkChapterMaterials()
    }

    DirectorUI --> PromptSvc : Triggers Tasks
    DirectorUI --> ChapterSvc : Validates State
    PromptSvc --> SentenceModel : Updates Prompts
    ChapterSvc --> SentenceModel : Aggregates Assets
```
**Sources:** [frontend/src/views/studio/DirectorEngine.vue:185-200](), [backend/src/services/prompt.py:102-110](), [backend/src/api/schemas/sentence.py:47-61](), [backend/src/services/sentence.py:21-25]()

---

# Page: Director Engine & Prompt Generation

# Director Engine & Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/api_key.py
- backend/src/api/schemas/image.py
- backend/src/api/schemas/prompt.py
- backend/src/api/schemas/sentence.py
- backend/src/api/v1/api_keys.py
- backend/src/api/v1/image.py
- backend/src/api/v1/prompt.py
- backend/src/api/v1/sentences.py
- backend/src/services/prompt.py
- backend/src/services/sentence.py
- frontend/src/components/studio/BatchGenerateImagesDialog.vue
- frontend/src/components/studio/GeneratePromptsDialog.vue
- frontend/src/components/studio/PromptDialog.vue
- frontend/src/components/studio/RegeneratePromptsDialog.vue
- frontend/src/components/studio/SentenceCard.vue
- frontend/src/composables/useDirectorEngine.js
- frontend/src/services/apiKeys.js
- frontend/src/views/studio/DirectorEngine.vue

</details>



The Director Engine serves as the central orchestration hub for converting literary text into visual and auditory assets. It provides a sentence-level interface where users can manage the transformation of raw narrative into structured AI prompts, images, and audio clips. The core of this engine is the **Prompt Generation** system, which utilizes Large Language Models (LLMs) to translate descriptive Chinese text into optimized English Stable Diffusion prompts.

## 1. Director Engine Architecture

The Director Engine is implemented as a high-level UI layer (`DirectorEngine.vue`) supported by a specialized backend service (`PromptService`). It operates on the `Sentence` entity level, allowing for granular control over the creative output of each narrative unit.

### 1.1 UI Components & Interactions
The frontend provides a card-based grid where each `SentenceCard` represents a unit of the story. Users can trigger batch operations for an entire chapter or target specific sentences for regeneration.

*   **DirectorEngine.vue**: The main view container that manages chapter selection, filtering (by asset status), and task polling [frontend/src/views/studio/DirectorEngine.vue:1-158]().
*   **SentenceCard.vue**: Displays the source text and provides action buttons for generating prompts, images, and audio. It visualizes the current state (loading, success, or missing) of assets [frontend/src/components/studio/SentenceCard.vue:1-101]().
*   **Dialogs**: Specialized components like `GeneratePromptsDialog` and `BatchGenerateImagesDialog` handle the configuration (API keys, models, styles) before dispatching tasks [frontend/src/views/studio/DirectorEngine.vue:81-112]().

### 1.2 Data Flow: UI to Code Entity
The following diagram illustrates how user actions in the Director Engine UI translate into backend service calls and database updates.

**UI to Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend (Vue.js)"
        UI["DirectorEngine.vue"]
        SC["SentenceCard.vue"]
        GPD["GeneratePromptsDialog.vue"]
    end

    subgraph "API Layer (FastAPI)"
        R_P["/api/v1/prompt/generate-prompts"]
        R_S["/api/v1/sentences/{id}"]
    end

    subgraph "Backend Services"
        PS["PromptService"]
        SS["SentenceService"]
    end

    subgraph "Database (PostgreSQL)"
        DB_S[("Sentence Table")]
        DB_C[("Chapter Table")]
    end

    UI -->|selectChapterId| R_S
    SC -->|handlePromptSave| R_S
    GPD -->|handleGenerate| R_P
    
    R_P --> PS
    R_S --> SS
    
    PS -->|update image_prompt| DB_S
    PS -->|update status| DB_C
    SS -->|CRUD| DB_S
```
Sources: [frontend/src/views/studio/DirectorEngine.vue:185-200](), [backend/src/api/v1/prompt.py:27-64](), [backend/src/services/sentence.py:95-133]()

---

## 2. Prompt Generation Logic

The `PromptService` is responsible for the "AI Director" logic. It transforms Chinese novel sentences into high-quality English prompts suitable for image generation models.

### 2.1 Style Presets
To ensure visual consistency, the system uses `STYLE_TEMPLATES`. These templates append specific keywords to the LLM's system instructions to influence the output's aesthetic [backend/src/services/prompt.py:112-117]().

| Style | Description / Keywords |
| :--- | :--- |
| **Cinematic** | Cinematic lighting, 8k resolution, photorealistic, movie still. |
| **Anime** | Anime style, Makoto Shinkai style, vibrant colors. |
| **Illustration** | Digital illustration, artstation, concept art, fantasy. |
| **Ink** | Chinese ink painting style, watercolor, traditional art. |

### 2.2 Prompt Engineering Pipeline
The service uses a multi-step prompt construction process:
1.  **System Prompt Construction**: Combines `BASE_SYSTEM_PROMPT` (defining the AI Director role) with the selected `STYLE_TEMPLATE` [backend/src/services/prompt.py:135-146]().
2.  **LLM Dispatch**: Calls the configured provider (SiliconFlow, Volcengine, DeepSeek, etc.) using `BaseLLMProvider.completions` [backend/src/services/prompt.py:79-85]().
3.  **Refinement**: The LLM is instructed to output pure text without markdown, focusing on structure: *Subject, Action, Background, Lighting, Style, Quality* [backend/src/services/prompt.py:120-130]().

### 2.3 Concurrent Processing
To handle large chapters efficiently, the service uses `asyncio.Semaphore(20)` to limit concurrent LLM requests, preventing rate-limiting issues while maintaining high throughput [backend/src/services/prompt.py:194-212]().

Sources: [backend/src/services/prompt.py:102-146](), [backend/src/services/prompt.py:33-91]()

---

## 3. Task Dispatch & Celery Integration

Prompt generation is an asynchronous process managed by Celery. This ensures the web server remains responsive during long-running LLM batches.

### 3.1 Batch vs. Targeted Generation
The system supports two primary dispatch modes:
1.  **Chapter Batch**: Triggered via `/generate-prompts`, it processes all sentences within a chapter and updates the `Chapter.status` to `generating_prompts` [backend/src/api/v1/prompt.py:27-64]().
2.  **Targeted (ID List)**: Triggered via `/generate-prompts-ids`, it allows users to select specific sentences for regeneration (e.g., after editing the source text) [backend/src/api/v1/prompt.py:67-84]().

### 3.2 Execution Flow
The following diagram shows the lifecycle of a prompt generation task from the API request to the background worker.

**Prompt Generation Task Lifecycle**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant A as FastAPI (Prompt Router)
    participant C as Celery Broker (Redis)
    participant W as Celery Worker
    participant L as LLM Provider (API)
    participant D as Database

    U->>A: POST /generate-prompts (chapter_id, api_key_id)
    A->>D: Set Chapter.status = "generating_prompts"
    A->>C: generate_prompts.delay(...)
    A-->>U: Return task_id
    
    W->>C: Fetch task
    W->>D: Load Sentences & APIKey
    W->>L: completions(system_prompt, sentence_content)
    L-->>W: Return English Prompt
    W->>D: Update Sentence.image_prompt & status
    W->>D: Update Chapter.status = "completed"
```
Sources: [backend/src/api/v1/prompt.py:55-64](), [backend/src/tasks/generate.py:20-21](), [backend/src/services/prompt.py:177-224]()

---

## 4. PromptService Internals

### 4.1 Model Selection Logic
The service dynamically determines which model to use based on the `APIKey.provider` if a specific model isn't provided in the request [backend/src/services/prompt.py:58-69]():
*   **DeepSeek**: Defaults to `deepseek-chat`.
*   **Volcengine**: Defaults to `doubao-pro`.
*   **SiliconFlow**: Defaults to `deepseek-ai/DeepSeek-V3.1-Terminus`.

### 4.2 Error Handling & Persistence
If an individual sentence fails during batch processing, the error is logged, and the failure is tracked in the results. Successful prompts are persisted to the `image_prompt` field of the `Sentence` model [backend/src/services/prompt.py:221-224]().

### 4.3 Sentence Management
The `SentenceService` handles manual updates to prompts. When a user manually edits a prompt in the `PromptDialog.vue`, the backend resets the sentence status to ensure the UI reflects that the content has changed [backend/src/services/sentence.py:111-128]().

Sources: [backend/src/services/prompt.py:33-91](), [backend/src/services/sentence.py:95-133](), [backend/src/api/v1/sentences.py:104-122]()

---

# Page: Content Studio & Chapter Editing

# Content Studio & Chapter Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/generation_history.py
- backend/src/api/v1/__init__.py
- backend/src/api/v1/chapters.py
- backend/src/services/chapter.py
- backend/src/services/project_processing.py
- backend/src/services/text_parser.py
- backend/src/utils/__init__.py
- backend/src/utils/file_handlers.py
- backend/src/utils/text_utils.py
- backend/tests/unit/test_text_parser.py
- frontend/src/components/studio/ChapterFormDialog.vue
- frontend/src/components/studio/ChapterNav.vue
- frontend/src/components/studio/ParagraphStream.vue
- frontend/src/components/studio/SentenceInspector.vue
- frontend/src/services/chapters.js
- frontend/src/services/paragraphs.js
- frontend/src/services/sentences.js
- frontend/src/views/studio/ContentStudio.vue

</details>



The Content Studio is the central workspace for reviewing and refining parsed text content. After a project is uploaded and processed, the system decomposes the document into a hierarchical structure: Chapters, Paragraphs, and Sentences. This view allows users to manually adjust the AI's parsing results, ensuring the narrative flow and segmentation are optimal before proceeding to asset generation (audio, images, or video).

## System Overview & Data Flow

The Content Studio operates as a three-column editor. It synchronizes state between the frontend UI and the backend services to maintain data integrity across the project hierarchy.

### Text Parsing to Code Entities
The following diagram illustrates how raw document text is transformed into the code entities managed within the Content Studio.

**Text Parsing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Raw Document (TXT/DOCX/EPUB)"]
        RawText["Unstructured String"]
    end

    subgraph "Code Entity Space (Backend)"
        PPS["ProjectProcessingService"]
        TP["text_parser_service"]
        CS["ChapterService"]
        
        M_Chapter["src.models.chapter.Chapter"]
        M_Para["src.models.paragraph.Paragraph"]
        M_Sent["src.models.sentence.Sentence"]
    end

    Doc -->|Upload| PPS
    PPS -->|Extract| RawText
    RawText -->|parse_text_content| TP
    TP -->|RegexChapterDetector| M_Chapter
    TP -->|ParagraphSplitter| M_Para
    TP -->|SentenceSplitter| M_Sent
    M_Chapter -->|batch_create| CS
```
**Sources:** [backend/src/services/project_processing.py:77-145](), [backend/src/services/text_parser.py:84-153](), [backend/src/services/chapter.py:93-160]()

## Frontend Architecture

The Content Studio is implemented in `ContentStudio.vue`, which coordinates three primary sub-components.

### Component Hierarchy
| Component | File Path | Role |
| :--- | :--- | :--- |
| **ChapterNav** | `frontend/src/components/studio/ChapterNav.vue` | Navigation sidebar for selecting, creating, and confirming chapters. |
| **ParagraphStream** | `frontend/src/components/studio/ParagraphStream.vue` | The main editor area for managing paragraph actions (Keep, Edit, Delete). |
| **SentenceInspector** | `frontend/src/components/studio/SentenceInspector.vue` | Detail panel for sentence-level refinement and audio generation. |
| **ChapterFormDialog** | `frontend/src/components/studio/ChapterFormDialog.vue` | Modal for editing chapter metadata (title, number). |

### Component Interaction Logic
```mermaid
sequenceDiagram
    participant UI as ContentStudio.vue
    participant Nav as ChapterNav
    participant Stream as ParagraphStream
    participant Insp as SentenceInspector
    participant API as chaptersService

    Nav->>UI: @select(chapter_id)
    UI->>API: getChapter(id)
    API-->>UI: Chapter Data
    UI->>Stream: Update :paragraphs
    Stream->>UI: @select(paragraph_id)
    UI->>Insp: Update :paragraph
    Insp->>UI: @generate-audio(sentence)
```
**Sources:** [frontend/src/views/studio/ContentStudio.vue:106-187](), [frontend/src/components/studio/ChapterNav.vue:61-63](), [frontend/src/components/studio/ParagraphStream.vue:44-45](), [frontend/src/components/studio/SentenceInspector.vue:172-178]()

## Chapter Management

Chapters are the top-level containers. The `ChapterService` handles their lifecycle, including a critical "Confirmation" step.

### Key Functions
- **`create_chapter`**: Uses `chapter_content_parser` to split content into paragraphs and sentences immediately upon creation [backend/src/services/chapter.py:56-170]().
- **`confirm_chapter`**: Transitions a chapter from `pending` to `confirmed`. This locks the text structure, enabling the "Director Engine" for asset generation [backend/src/api/v1/chapters.py:176-200]().
- **`RegexChapterDetector`**: Employs multiple patterns (e.g., `^第[一二三...]章`) to automatically identify chapter boundaries in uploaded text [backend/src/services/text_parser.py:84-139]().

**Sources:** [backend/src/services/chapter.py:35-170](), [backend/src/services/text_parser.py:84-153]()

## Paragraph & Sentence Editing

The Content Studio allows granular control over the text flow.

### Paragraph Actions
In `ParagraphStream.vue`, users assign an `action` to each paragraph:
- **Keep**: The paragraph is included as-is [frontend/src/components/studio/ParagraphStream.vue:55]().
- **Edit**: Users provide `edited_content`, which overrides the original text [frontend/src/components/studio/ParagraphStream.vue:56]().
- **Delete**: The paragraph is marked for exclusion [frontend/src/components/studio/ParagraphStream.vue:57]().

### Sentence Refinement
The `SentenceInspector` provides the final layer of editing. It communicates with `sentencesService` to update individual lines.
- **`SentenceSplitter`**: Backend utility that uses `RecursiveCharacterTextSplitter` to ensure sentences meet length requirements (target 80-120 characters) for optimal TTS and visual pacing [backend/src/utils/text_utils.py:29-131]().
- **Audio Generation**: Users can trigger `generate-audio` for a specific sentence directly from the inspector, which opens the `GenerateAudioDialog` [frontend/src/views/studio/ContentStudio.vue:198-204]().

**Sources:** [frontend/src/components/studio/ParagraphStream.vue:35-81](), [frontend/src/components/studio/SentenceInspector.vue:45-101](), [backend/src/utils/text_utils.py:86-127]()

## API Integration

The Content Studio interacts with the backend via the following REST endpoints:

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/chapters/` | Fetches project chapters with filtering/sorting [backend/src/api/v1/chapters.py:32-91](). |
| `PUT` | `/api/v1/chapters/{id}/confirm` | Marks a chapter as ready for the Director Engine [backend/src/api/v1/chapters.py:176-200](). |
| `GET` | `/api/v1/paragraphs/` | Retrieves paragraphs for a specific chapter [backend/src/api/v1/__init__.py:55](). |
| `POST` | `/api/v1/sentences/` | Adds a new sentence to a paragraph [frontend/src/services/sentences.js:25-30](). |

**Sources:** [backend/src/api/v1/chapters.py:1-200](), [frontend/src/services/chapters.js:6-99](), [frontend/src/services/sentences.js:1-40]()

---

# Page: Image & Audio Generation

# Image & Audio Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/audio.py
- backend/src/api/schemas/image.py
- backend/src/api/v1/api_keys.py
- backend/src/api/v1/audio.py
- backend/src/api/v1/image.py
- backend/src/services/audio.py
- backend/src/services/faster_whisper_service.py
- backend/src/services/image.py
- backend/src/services/material_service.py
- backend/src/services/subtitle_service.py
- backend/src/services/video_composition_service.py
- docs/DEVELOPMENT.md
- docs/FEATURES.md
- docs/INSTALLATION.md
- frontend/src/components/studio/BatchGenerateImagesDialog.vue
- frontend/src/components/studio/GenerateAudioDialog.vue
- frontend/src/components/studio/SentenceCard.vue
- frontend/src/composables/useDirectorEngine.js

</details>



This page details the technical implementation of individual asset generation for sentences within the Picture Narration Studio. It covers the backend services for image and audio creation, batch processing workflows, and advanced subtitle processing including Whisper-based transcription and LLM-driven correction.

## 1. System Overview

The generation of images and audio is a sentence-level operation triggered after text parsing and prompt engineering are complete. The system utilizes a provider-agnostic architecture, allowing users to select different AI backends (OpenAI, SiliconFlow, Gemini, etc.) for each asset type.

### Asset Generation Workflow

The following diagram illustrates the flow from a user request in the frontend to the final storage of assets in MinIO.

**Diagram: Asset Generation Flow**
```mermaid
graph TD
    subgraph "Frontend (Vue.js)"
        UI["SentenceCard / Batch Dialogs"] -- "POST /api/v1/image/generate-images" --> API_IMG["Image API"]
        UI -- "POST /api/v1/audio/generate-audio" --> API_AUD["Audio API"]
    end

    subgraph "Task Queue (Celery)"
        API_IMG -- "generate_images.delay()" --> T_IMG["generate_images Task"]
        API_AUD -- "generate_audio.delay()" --> T_AUD["generate_audio Task"]
    end

    subgraph "Backend Services"
        T_IMG -- "ImageService.generate_images()" --> IMG_S["ImageService"]
        T_AUD -- "AudioService.generate_audio()" --> AUD_S["AudioService"]
        
        IMG_S -- "Provider.generate_image()" --> P_IMG["AI Image Provider"]
        AUD_S -- "Provider.generate_audio()" --> P_AUD["AI Audio Provider"]
    end

    subgraph "Storage & Data"
        P_IMG -- "Image URL/Base64" --> SC["StorageClient (MinIO)"]
        P_AUD -- "Binary Content" --> SC
        SC -- "Object Key" --> DB[("PostgreSQL (Sentence Table)")]
    end
```
**Sources:** [backend/src/api/v1/image.py:23-67](), [backend/src/services/image.py:158-213](), [backend/src/services/audio.py:159-213](), [frontend/src/components/studio/BatchGenerateImagesDialog.vue:132-159]().

---

## 2. Image Generation (ImageService)

The `ImageService` handles the conversion of sentence prompts into visual assets. It supports both URL-based responses (standard for DALL-E) and Base64-encoded responses (used by Gemini).

### Key Implementation Details
- **Concurrency Control**: Uses an `asyncio.Semaphore` (default limit 20) to prevent overwhelming provider APIs during batch generation [backend/src/services/image.py:194-194]().
- **Resilience**: Implements `retry_with_backoff` to handle `429 Rate Limit` errors with exponential backoff and jitter [backend/src/services/image.py:24-41]().
- **Data Normalization**: 
    - For URL responses: Downloads the image via `aiohttp` [backend/src/services/image.py:105-116]().
    - For Base64 (Gemini): Decodes the string directly to binary [backend/src/services/image.py:83-97]().
- **State Management**: After successful upload to MinIO, the sentence `status` is updated to `GENERATED_IMAGE` and `mark_material_updated()` is called to invalidate existing video cached segments [backend/src/services/image.py:142-145]().

**Sources:** [backend/src/services/image.py:47-151](), [backend/src/services/image.py:158-213]().

---

## 3. Audio Generation (AudioService)

The `AudioService` manages Text-to-Speech (TTS) generation. Unlike images, TTS providers usually return binary streams directly.

### TTS Voice Selection
The system supports multiple provider formats:
- **Standard (OpenAI)**: Simple voice names like `alloy`, `echo`, `nova` [frontend/src/components/studio/GenerateAudioDialog.vue:105-112]().
- **SiliconFlow**: Uses a composite format `model:voice_name` (e.g., `FunAudioLLM/CosyVoice2-0.5B:alex`) [backend/src/services/audio.py:87-87](), [frontend/src/components/studio/GenerateAudioDialog.vue:115-127]().

### Duration Calculation
Crucial for video synchronization, the service downloads the generated audio to a temporary file and uses `get_audio_duration` (via FFmpeg) to update the `audio_duration` field in the database [backend/src/services/audio.py:119-140]().

**Sources:** [backend/src/services/audio.py:59-152](), [frontend/src/components/studio/GenerateAudioDialog.vue:138-192]().

---

## 4. Subtitle Processing Pipeline

The `SubtitleService` bridges the gap between raw audio and high-quality video subtitles. It involves two main stages: Whisper transcription and LLM correction.

### 4.1. Whisper Transcription
The `WhisperTranscriptionService` uses `faster-whisper` for efficient local inference.
- **Word-level Timestamps**: Enabled via `word_timestamps=True` to allow for precise subtitle highlighting [backend/src/services/faster_whisper_service.py:51-51]().
- **Prompting**: Uses the original sentence text as an `initial_prompt` to guide Whisper, improving accuracy for specialized vocabulary [backend/src/services/subtitle_service.py:39-43]().
- **Normalization**: Automatically converts Traditional Chinese to Simplified Chinese using `OpenCC` [backend/src/services/faster_whisper_service.py:17-17]().

### 4.2. LLM Subtitle Correction
To fix common "homophone" errors in AI speech, the `SubtitleService` sends the Whisper JSON output to an LLM for refinement.

**Diagram: Subtitle Correction Logic**
```mermaid
sequenceDiagram
    participant S as SubtitleService
    participant W as Whisper (faster_whisper)
    participant L as LLM Provider (DeepSeek/GPT)
    
    S->>W: transcribe(audio_path, original_text)
    W-->>S: Raw JSON (segments + timestamps)
    S->>L: correct_subtitle_with_llm(Raw JSON, original_text)
    Note over L: System Prompt: "Do not change word count,<br/>only fix typos based on original text"
    L-->>S: Corrected JSON
    S->>S: validate_word_counts()
    Note over S: Rejects correction if word count<br/>mismatch to prevent sync drift
```

### Correction Constraints
The system uses a strict system prompt to ensure the LLM only fixes typos without altering the timing structure:
1. **Word Count Invariance**: The number of words in the `segments` must remain identical to the original Whisper output [backend/src/services/subtitle_service.py:116-117]().
2. **JSON Structure**: The LLM must return a specific `json_object` containing the corrected `text` and `word` fields [backend/src/services/subtitle_service.py:183-184]().

**Sources:** [backend/src/services/subtitle_service.py:23-55](), [backend/src/services/subtitle_service.py:57-220](), [backend/src/services/faster_whisper_service.py:47-92]().

---

## 5. UI Components

The frontend provides specialized dialogs for managing batch generation tasks.

| Component | Purpose | Key Functionality |
| :--- | :--- | :--- |
| `SentenceCard.vue` | Individual control | Buttons for prompt, image, and audio generation for a single sentence [frontend/src/components/studio/SentenceCard.vue:62-100](). |
| `BatchGenerateImagesDialog.vue` | Bulk Image | Selects API Key and fetches available models (e.g., DALL-E 3) via `/api-keys/{id}/models?type=image` [frontend/src/components/studio/BatchGenerateImagesDialog.vue:85-110](). |
| `GenerateAudioDialog.vue` | Bulk Audio | Handles voice selection presets and model fetching for TTS [frontend/src/components/studio/GenerateAudioDialog.vue:138-181](). |

**Sources:** [frontend/src/components/studio/SentenceCard.vue:1-102](), [frontend/src/components/studio/BatchGenerateImagesDialog.vue:1-48](), [frontend/src/components/studio/GenerateAudioDialog.vue:1-70]().

---

# Page: Video Synthesis & Export

# Video Synthesis & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/migrations/versions/013_add_audio_duration.py
- backend/migrations/versions/026_add_video_task_type.py
- backend/scripts/test_video_concatenation.py
- backend/src/api/schemas/bgm.py
- backend/src/api/schemas/export.py
- backend/src/api/schemas/video_task.py
- backend/src/api/v1/bgms.py
- backend/src/api/v1/export.py
- backend/src/api/v1/video_tasks.py
- backend/src/models/video_task.py
- backend/src/services/jianying_export.py
- backend/src/services/movie_video_service.py
- backend/src/services/video_synthesis.py
- backend/src/services/video_task.py
- backend/src/tasks/movie_composition.py
- backend/src/utils/ffmpeg_utils.py
- frontend/src/components/bgm/UploadBGMDialog.vue
- frontend/src/components/video/CreateVideoTaskDialog.vue
- frontend/src/components/video/VideoTaskDetailDialog.vue
- frontend/src/composables/useBGM.js
- frontend/src/composables/useVideoTasks.js
- frontend/src/services/bgm.js
- frontend/src/services/export.js
- frontend/src/views/BGMManagement.vue
- frontend/src/views/VideoTasks.vue

</details>



The Video Synthesis & Export system is responsible for the final stage of the content creation pipeline, transforming sentence-level assets (images, audio, subtitles) or movie-style transition videos into a cohesive final video file. It leverages a robust service layer to manage the lifecycle of `VideoTask` entities and uses FFmpeg for high-performance media processing.

## VideoTask Lifecycle & Management

Video generation is handled asynchronously through the `VideoTask` model. This model tracks the entire synthesis process from initial validation to final upload.

### Task States
The system defines a state machine for video tasks via `VideoTaskStatus` [backend/src/models/video_task.py:21-31]():
- `PENDING`: Task created, awaiting worker.
- `VALIDATING`: Checking if all sentence assets (images/audio) exist.
- `DOWNLOADING_MATERIALS`: Fetching assets from MinIO to local worker storage.
- `GENERATING_SUBTITLES`: Aligning text with audio timestamps.
- `SYNTHESIZING_VIDEOS`: Creating individual .mp4 segments for each sentence.
- `CONCATENATING`: Merging segments into a single file.
- `UPLOADING`: Pushing the final file back to MinIO.
- `COMPLETED` / `FAILED`: Terminal states.

### Service Layer
The `VideoTaskService` provides CRUD operations and status updates for these tasks [backend/src/services/video_task.py:18-33](). It manages progress reporting (0-100%) and error logging, including the specific `sentence_id` where a failure occurred [backend/src/models/video_task.py:69]().

**Sources:** [backend/src/models/video_task.py:21-75](), [backend/src/services/video_task.py:35-82](), [backend/src/api/v1/video_tasks.py:33-75]()

## VideoSynthesisService Orchestration

The `VideoSynthesisService` acts as the orchestrator for the "Picture Narration" (图文解说) workflow. It coordinates several specialized services to assemble the final product.

### Synthesis Workflow
1.  **Validation**: `_validate_chapter_materials` ensures the chapter is in `MATERIALS_PREPARED` status and every sentence has an `image_url` and `audio_url` [backend/src/services/video_synthesis.py:51-87]().
2.  **Sentence Synthesis**: Individual sentence videos are synthesized in parallel using `asyncio.Semaphore` to control concurrency [backend/src/services/video_synthesis.py:89-128]().
3.  **Caching**: To optimize performance, the service can upload individual sentence videos as cache in MinIO (`_upload_sentence_video_cache`), allowing for reuse if only part of a chapter changes [backend/src/services/video_synthesis.py:163-192]().
4.  **Final Assembly**: Once all segments are ready, it calls `concatenate_videos` to merge them and optionally `mix_bgm_with_video` for background music [backend/src/services/video_synthesis.py:36-37]().

**Sources:** [backend/src/services/video_synthesis.py:29-128](), [backend/src/services/video_synthesis.py:163-192]()

## FFmpeg Utilities & Visual Effects

The system encapsulates complex FFmpeg commands into reusable Python utilities in `ffmpeg_utils.py`.

### Ken Burns Effect
For static images, the system applies a "Ken Burns" effect to create motion. This is implemented in `build_sentence_video_command` using the `zoompan` filter [backend/src/utils/ffmpeg_utils.py:217-268]().
- **Zoom**: Gradually scales from 1.0 to 1.15.
- **Pan**: Moves the camera slightly to add dynamism.
- **Parameters**: Controlled by `zoom_speed` in `gen_setting` [backend/src/utils/ffmpeg_utils.py:248]().

### Video Concatenation Modes
The `concatenate_videos` function supports three distinct modes [backend/src/utils/ffmpeg_utils.py:330-345]():
| Mode | Implementation | Best For |
| :--- | :--- | :--- |
| `fast` | Uses FFmpeg `concat` demuxer. | Quick merging of identical stream formats. |
| `trim` | Removes overlapping frames at segment boundaries. | Preventing "stutter" in AI-generated loops. |
| `crossfade` | Applies complex filter complexes (e.g., `xfade`). | Cinematic transitions (fade, wipe, dissolve). |

### BGM Mixing
Background music is mixed with the primary audio track (narration) using the `amix` filter [backend/src/utils/ffmpeg_utils.py:550-570](). It supports volume weighting to ensure the BGM does not overpower the narration.

**Sources:** [backend/src/utils/ffmpeg_utils.py:217-300](), [backend/src/utils/ffmpeg_utils.py:330-400](), [backend/src/utils/ffmpeg_utils.py:550-570]()

## Movie Video Composition

The `MovieVideoService` handles the "Movie Studio" pipeline, which differs from standard narration by using AI-generated transition videos instead of static images.

### Transition Logic
Instead of processing sentences, it fetches `MovieShotTransition` entities [backend/src/services/movie_video_service.py:61-83](). It downloads these 8-second video segments and joins them using professional-grade transitions like `crossfade` [backend/src/services/movie_video_service.py:188-199]().

**Sources:** [backend/src/services/movie_video_service.py:42-113](), [backend/src/services/movie_video_service.py:168-206]()

## JianYing (CapCut) Export

For users who want manual control over the final edit, the `JianYingExportService` generates a native CapCut project folder.

### Export Structure
The service creates a ZIP package containing:
1.  **Materials**: Local copies of all images and audio files [backend/src/services/jianying_export.py:148-164]().
2.  **draft_content.json**: Defines the timeline, track positions, and asset links [backend/src/services/jianying_export.py:83-89]().
3.  **draft_meta_info.json**: Metadata like project name and duration [backend/src/services/jianying_export.py:92-97]().

This allows users to open the project directly in CapCut for fine-tuning.

**Sources:** [backend/src/services/jianying_export.py:30-115](), [frontend/src/services/export.js:7-15]()

## Data Flow Diagrams

### Video Synthesis Process Flow
This diagram maps the logical synthesis steps to the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["User clicks 'Start Generation'"]
    end

    subgraph "Code Entity Space (Backend Logic)"
        VT_API["POST /api/v1/video_tasks/"]
        CELERY["synthesize_video.delay()"]
        VSS["VideoSynthesisService"]
        VCS["VideoCompositionService"]
        FFMPEG["FFmpeg Utility Functions"]
        MINIO["StorageClient (MinIO)"]

        VT_API -->|Create| VT_MODEL["VideoTask (Model)"]
        VT_API -->|Trigger| CELERY
        CELERY -->|Executes| VSS
        VSS -->|Orchestrates| VCS
        VCS -->|Generates Command| FFMPEG
        FFMPEG -->|Upload Result| MINIO
        MINIO -->|Update Key| VT_MODEL
    end

    UI --> VT_API
```
**Sources:** [backend/src/api/v1/video_tasks.py:33-69](), [backend/src/services/video_synthesis.py:29-43](), [backend/src/utils/ffmpeg_utils.py:176-215]()

### Video Assembly Pipeline
Detailing the asset flow from database to final file.

```mermaid
graph LR
    subgraph "Asset Sources"
        SENT["Sentence (DB)"]
        IMG["Image URL (MinIO)"]
        AUD["Audio URL (MinIO)"]
    end

    subgraph "Processing Service (VideoCompositionService)"
        KB["Ken Burns Effect"]
        SUB["Subtitle Overlay"]
        SC["Synthesize Sentence Video"]
    end

    subgraph "Final Assembly (FFmpeg)"
        CONCAT["concatenate_videos()"]
        MIX["mix_bgm_with_video()"]
        FINAL["final_video.mp4"]
    end

    SENT --> IMG & AUD
    IMG --> KB
    AUD --> SUB
    KB & SUB --> SC
    SC -->|Multiple .mp4| CONCAT
    CONCAT --> MIX
    MIX --> FINAL
```
**Sources:** [backend/src/services/video_synthesis.py:116-123](), [backend/src/utils/ffmpeg_utils.py:217-268](), [backend/src/utils/ffmpeg_utils.py:330-345]()

---

# Page: Movie Studio Pipeline

# Movie Studio Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/v1/movie_characters.py
- backend/src/services/movie_character_service.py
- backend/src/tasks/movie.py
- docs/movie_generation_workflow.md
- docs/movie_prompts.md
- frontend/src/components/studio/CastManager.vue
- frontend/src/components/studio/ChapterSelector.vue
- frontend/src/components/studio/CharacterPanel.vue
- frontend/src/components/studio/MovieHeader.vue
- frontend/src/components/studio/StudioDialogs.vue
- frontend/src/composables/useCharacterWorkflow.js
- frontend/src/services/movie.js
- frontend/src/views/studio/MovieStudio.vue

</details>



The **Movie Studio** is a sophisticated 7-step cinematic production pipeline designed to transform raw novel chapters into high-quality, structured movie assets. Unlike the simpler [Picture Narration Studio (Director Engine)](#4), the Movie Studio focuses on cinematic continuity, character consistency, and advanced video interpolation.

The pipeline transitions from **Natural Language Space** (novel text) to **Structured Script Space** (scenes and shots), then to **Visual Asset Space** (characters, keyframes), and finally to **Temporal Video Space** (transitions and final composition).

## Pipeline Overview

The workflow is managed by the `MovieStudio.vue` component [frontend/src/views/studio/MovieStudio.vue:1-115](), which orchestrates the following stages:

| Step | Stage | Primary Service | Description |
| :--- | :--- | :--- | :--- |
| **0** | **Character Extraction** | `MovieCharacterService` | Extracts personas and generates consistent 3-view avatars. |
| **1** | **Scene Extraction** | `SceneService` | Breaks chapter text into distinct locations and time blocks. |
| **2** | **Shot Extraction** | `StoryboardService` | Decomposes scenes into 8-second cinematic shots (分镜). |
| **3** | **Scene Image Generation** | `SceneImageService` | Generates environmental establishing shots (no characters). |
| **4** | **Keyframe Generation** | `VisualIdentityService` | Generates per-shot keyframes using sequential visual chaining. |
| **5** | **Transition Generation** | `TransitionService` | Interpolates between keyframes to create 8s video segments. |
| **6** | **Final Composition** | `MovieVideoService` | Stitches segments, removes duplicate frames, and mixes BGM. |

### System Architecture Diagram
This diagram illustrates how the high-level production steps map to specific backend services and asynchronous Celery tasks.

**Movie Production Flow: Code Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend (Vue 3)"
        UI["MovieStudio.vue"]
        MS["movieService.js"]
    end

    subgraph "Celery Workers (Tasks)"
        T0["movie.extract_characters"]
        T1["movie.extract_scenes"]
        T2["movie.extract_shots"]
        T4["movie.generate_keyframes"]
        T5["movie.generate_transition_videos"]
        T6["movie.compose_video"]
    end

    subgraph "Backend Services (Logic)"
        S0["MovieCharacterService"]
        S1["SceneService"]
        S2["StoryboardService"]
        S4["VisualIdentityService"]
        S5["TransitionService"]
        S6["MovieVideoService"]
    end

    UI --> MS
    MS -- "API POST" --> T0 & T1 & T2 & T4 & T5 & T6
    T0 --> S0
    T1 --> S1
    T2 --> S2
    T4 --> S4
    S4 -- "Sequential Reference" --> S4
    T5 --> S5
    T6 --> S6
```
Sources: [docs/movie_generation_workflow.md:32-43](), [backend/src/tasks/movie.py:12-200](), [frontend/src/views/studio/MovieStudio.vue:35-115]()

---

## 5.1 Character Extraction & Avatar Generation
The pipeline begins with **Step 0**, where the system identifies all major characters within a chapter [backend/src/tasks/movie.py:87-99](). The `MovieCharacterService` uses the `EXTRACT_CHARACTERS_PROMPT` to parse names, era backgrounds, and visual traits [backend/src/services/movie_character_service.py:125-166](). 

To ensure visual consistency, the `CharacterThreeViewPromptBuilder` generates a specialized "Three-View" prompt (front, side, back) for image generation [backend/src/services/movie_character_service.py:25-71](). Users can also upload reference images via the `CharacterPanel` to further guide the AI [frontend/src/components/studio/CharacterPanel.vue:51-82]().

For details, see [Character Extraction & Avatar Generation](#5.1).

---

## 5.2 Scene & Shot Extraction
**Steps 1 and 2** transform the narrative into a structured screenplay.
- **Scene Extraction**: The `SceneService` splits text into `MovieScene` entities based on time and location shifts [backend/src/tasks/movie.py:18-30]().
- **Shot Extraction**: The `StoryboardService` further breaks each scene into `MovieShot` entities [backend/src/tasks/movie.py:38-47](). Each shot is designed to be approximately 8 seconds long and includes specific descriptions of character movement, camera angles, and dialogue [docs/movie_prompts.md:242-313]().

For details, see [Scene & Shot Extraction](#5.2).

---

## 5.3 Keyframe & Scene Image Generation
**Steps 3 and 4** focus on visual continuity.
- **Scene Images**: The system first generates "Establishing Shots" (environment only) for each scene to set the lighting and atmosphere [docs/movie_generation_workflow.md:157-179]().
- **Keyframes**: The `VisualIdentityService` uses a "Sequential Chaining" strategy [docs/movie_generation_workflow.md:186-213](). The first shot of a scene references the Scene Image; subsequent shots reference the keyframe of the *previous* shot to maintain visual lock. The `KeyframePromptBuilder` applies the **Veo 3.1 formula**: `[Cinematography] + [Subject] + [Action] + [Context] + [Style]` [docs/movie_generation_workflow.md:223-231]().

For details, see [Keyframe & Scene Image Generation](#5.3).

---

## 5.4 Transition Video Generation & Final Composition
**Steps 5 and 6** handle the temporal assembly of the movie.
- **Transition Generation**: The `TransitionService` calls the `VectorEngineProvider` (Google Veo) to interpolate 8-second videos between the start and end keyframes of a shot [backend/src/tasks/movie.py:171-189]().
- **Final Composition**: The `MovieVideoService` uses FFmpeg to stitch all segments [backend/src/tasks/movie_composition.py:1-50](). A critical optimization is the **Duplicate Frame Removal** logic, which trims overlapping frames (approx. 1.5s per segment) to ensure smooth motion at 24fps [docs/movie_generation_workflow.md:317-332]().

For details, see [Transition Video Generation & Final Composition](#5.4).

---

## Data Model & Task Relationship
This diagram bridges the **Code Entity Space** by showing how the database models (SQLAlchemy) relate to the production steps.

**Movie Studio Entity Relationship**
```mermaid
erDiagram
    CHAPTER ||--o| MOVIE_SCRIPT : "generates"
    PROJECT ||--o{ MOVIE_CHARACTER : "owns"
    MOVIE_SCRIPT ||--o{ MOVIE_SCENE : "contains"
    MOVIE_SCENE ||--o{ MOVIE_SHOT : "decomposed into"
    MOVIE_SHOT ||--o| MOVIE_SHOT_TRANSITION : "has next"
    
    MOVIE_CHARACTER {
        string name
        string avatar_url
        json reference_images
    }
    MOVIE_SCENE {
        string scene_description
        string scene_image_url
    }
    MOVIE_SHOT {
        string shot_description
        string keyframe_url
        string dialogue
    }
    MOVIE_SHOT_TRANSITION {
        string video_url
        string video_task_id
        string status
    }
```
Sources: [backend/src/models/movie.py:12](), [backend/src/api/v1/movie_characters.py:138-169](), [docs/movie_generation_workflow.md:103-145]()

---

# Page: Character Extraction & Avatar Generation

# Character Extraction & Avatar Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/migrations/versions/027_add_generation_history_table.py
- backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py
- backend/src/api/schemas/movie.py
- backend/src/api/v1/movie_characters.py
- backend/src/api/v1/movie_shots.py
- backend/src/models/movie.py
- backend/src/services/generation_history_service.py
- backend/src/services/keyframe_prompt_builder.py
- backend/src/services/movie.py
- backend/src/services/movie_character_service.py
- backend/src/services/scene_image_service.py
- backend/src/services/visual_identity_service.py
- backend/src/tasks/movie.py
- backend/tests/integration/test_api_key_deletion.py
- frontend/src/components/studio/CharacterPanel.vue
- frontend/src/components/studio/KeyframePanel.vue
- frontend/src/components/studio/ShotPanel.vue
- frontend/src/components/studio/WorkflowStepper.vue
- frontend/src/composables/useCharacterWorkflow.js
- frontend/src/composables/useMovieWorkflow.js
- frontend/src/composables/useSceneWorkflow.js
- frontend/src/composables/useShotWorkflow.js
- frontend/src/composables/useTransitionWorkflow.js
- frontend/src/services/movie.js
- frontend/src/views/studio/MovieStudio.vue

</details>



Step 0 of the Movie Studio pipeline focuses on transforming raw chapter text into structured character identities. This stage involves LLM-driven entity extraction, visual trait modeling, and the generation of consistent character "Three-View" reference sheets to ensure visual continuity in subsequent movie production steps.

## System Overview

The character workflow bridges the gap between natural language descriptions in a novel and concrete visual assets required for cinematic generation. It utilizes a combination of Large Language Models (LLMs) for semantic parsing and Image Generation models (e.g., Flux, SDXL) for visual synthesis.

### Data Flow Diagram

The following diagram illustrates the flow from chapter text to a generated character avatar:

**Character Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Text (Chapter.content)"]
    end

    subgraph "Backend Processing (Code Entity Space)"
        B["MovieCharacterService.extract_characters_from_chapter"]
        C["LLM Provider (completions)"]
        D["MovieCharacter Model"]
        E["VisualIdentityService.generate_character_references"]
        F["Image Provider (generate_image)"]
    end

    subgraph "Storage & Database"
        G[("PostgreSQL: movie_characters")]
        H[("MinIO: character_avatars/")]
    end

    A --> B
    B -- "Prompt: EXTRACT_CHARACTERS_PROMPT" --> C
    C -- "JSON Response" --> B
    B --> G
    G --> D
    D --> E
    E -- "Prompt: CharacterThreeViewPromptBuilder" --> F
    F -- "Image Stream" --> E
    E --> H
    H -- "Object Key" --> G
```
Sources: [backend/src/services/movie_character_service.py:120-168](), [backend/src/services/visual_identity_service.py:174-196](), [backend/src/models/movie.py:176-210]()

## Character Extraction

The extraction process uses a specialized prompt to identify major characters, their roles, and visual traits from the text.

### Implementation Details
- **Service**: `MovieCharacterService.extract_characters_from_chapter` [backend/src/services/movie_character_service.py:168-212]()
- **Task**: Executed asynchronously via Celery task `movie_extract_characters` [backend/src/tasks/movie.py:87-99]()
- **Logic**: 
    1. Loads chapter content and any existing script/scene data [backend/src/services/movie_character_service.py:172-198]().
    2. Sends the text to an LLM with `EXTRACT_CHARACTERS_PROMPT`, which enforces a strict JSON schema [backend/src/services/movie_character_service.py:125-166]().
    3. The schema includes fields like `era_background`, `occupation`, `visual_traits`, and `key_visual_traits` (3-4 core features) [backend/src/services/movie_character_service.py:133-140]().
    4. Results are persisted as `MovieCharacter` records linked to the project [backend/src/services/movie_character_service.py:220-240]().

## Avatar Generation & Consistency Lock

To maintain visual consistency across different shots, the system generates a "Three-View" character sheet (frontal, profile, and back view) as a reference.

### Three-View Prompt Engineering
The `CharacterThreeViewPromptBuilder` generates complex prompts designed to produce professional film-grade character references.
- **Template**: Uses a "Cinematic Live-Action" instruction set [backend/src/services/movie_character_service.py:32-71]().
- **Constraints**: Explicitly forbids 3D renders, CGI, and game aesthetics to ensure a photorealistic "Live-Action" look [backend/src/services/movie_character_service.py:60-66]().
- **Consistency**: Requests "ONE real human actor" in "SAME costume, SAME makeup" across all views [backend/src/services/movie_character_service.py:45-51]().

### Visual Identity Service
The `VisualIdentityService` manages the actual image generation and storage:
- **Function**: `generate_character_references` [backend/src/services/visual_identity_service.py:174-200]()
- **Reference Selection**: Users can upload manual reference images or select generated ones to be used as `reference_images` in subsequent `generate_image` calls [frontend/src/components/studio/CharacterPanel.vue:50-82]().
- **API Integration**: Calls `ProviderFactory` to interface with image generation backends [backend/src/services/visual_identity_service.py:185-189]().

## Frontend Architecture: CharacterPanel

The UI is managed by `CharacterPanel.vue` and the `useCharacterWorkflow` composable.

### Component Structure
| Feature | Implementation |
| :--- | :--- |
| **Extraction Trigger** | `handleExtractClick` calling `movieService.extractCharacters` [frontend/src/components/studio/CharacterPanel.vue:6-13]() |
| **Reference Gallery** | Displays `char.reference_images` with upload/delete capabilities [frontend/src/components/studio/CharacterPanel.vue:51-82]() |
| **Batch Generation** | Triggers `batchGenerateAvatars` for all characters in a project [frontend/src/composables/useCharacterWorkflow.js:82-108]() |
| **History View** | `handleShowHistory` allows users to pick from previous generations [frontend/src/components/studio/CharacterPanel.vue:114-121]() |

### Workflow Controller
The `useCharacterWorkflow` composable encapsulates the state for the character management step:
- **`generatingIds`**: A `Set` that tracks which characters are currently in the generation process to provide per-card loading states [frontend/src/composables/useCharacterWorkflow.js:13-14]().
- **Polling**: Uses `useTaskPoller` to monitor Celery task status for extraction and generation [frontend/src/composables/useCharacterWorkflow.js:37-46]().

Sources: [frontend/src/views/studio/MovieStudio.vue:37-50](), [frontend/src/composables/useCharacterWorkflow.js:10-131](), [frontend/src/components/studio/CharacterPanel.vue:1-131]()

## Key Models & Schemas

### MovieCharacter Model
Stored in PostgreSQL via SQLAlchemy.
- `project_id`: Links character to the project [backend/src/models/movie.py:180]().
- `visual_traits`: Full text description for LLM/Image prompts [backend/src/models/movie.py:188]().
- `avatar_url`: The selected primary image [backend/src/models/movie.py:195]().
- `reference_images`: JSON list of MinIO object keys used for visual consistency [backend/src/models/movie.py:196]().

### API Schemas
`MovieCharacterBase` handles the serialization and URL signing for the frontend:
- **Presigned URLs**: `from_orm_with_signed_urls` ensures that MinIO object keys are converted to accessible URLs for the browser [backend/src/api/schemas/movie.py:126-154]().

Sources: [backend/src/models/movie.py:176-200](), [backend/src/api/schemas/movie.py:90-154]()

---

# Page: Scene & Shot Extraction

# Scene & Shot Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/migrations/versions/021_refactor_movie_models.py
- backend/migrations/versions/023_add_scene_image_fields.py
- backend/src/api/v1/movie_scenes.py
- backend/src/api/v1/movie_shots.py
- backend/src/services/movie_prompts.py
- backend/src/services/scene_service.py
- backend/src/services/storyboard_service.py
- backend/src/services/transition_service.py
- docs/movie_generation_workflow.md
- docs/movie_prompts.md
- frontend/src/components/studio/ChapterSelector.vue
- frontend/src/components/studio/KeyframePanel.vue
- frontend/src/components/studio/ScenePanel.vue
- frontend/src/components/studio/ShotPanel.vue
- frontend/src/components/studio/TransitionPanel.vue
- frontend/src/components/studio/WorkflowStepper.vue
- frontend/src/composables/useMovieWorkflow.js
- frontend/src/composables/useSceneWorkflow.js
- frontend/src/composables/useShotWorkflow.js
- frontend/src/composables/useTransitionWorkflow.js

</details>



The Scene and Shot Extraction phase represents Steps 1 and 2 of the Movie Studio pipeline. This stage transforms raw chapter text into a structured cinematic hierarchy: **Chapter → MovieScript → MovieScene → MovieShot**. The process is LLM-driven, utilizing specialized prompt templates to ensure high information density and visual clarity required for subsequent image and video generation steps.

## 1. Scene Extraction (Step 1)

Scene extraction is the process of partitioning a long-form novel chapter into distinct cinematic units defined by a specific time and location.

### Backend Implementation
The `SceneService` coordinates the interaction between the database and LLM providers to parse text into `MovieScene` entities [docs/movie_generation_workflow.md:87-95](). It uses the `SCENE_EXTRACTION` prompt template which enforces strict JSON output and character name consistency [backend/src/services/movie_prompts.py:10-44]().

**Key logic in `SceneService`:**
1.  **Context Loading**: Retrieves chapter text and the list of existing project characters to ensure the LLM only references valid entities [docs/movie_generation_workflow.md:98-101]().
2.  **LLM Dispatch**: Sends the formatted prompt to the selected LLM provider via `ProviderFactory` [backend/src/services/movie_prompts.py:98-110]().
3.  **Persistence**: Maps the JSON response to the `MovieScene` model, including the `order_index`, a high-density scene description, and a list of associated character names [docs/movie_generation_workflow.md:103-109]().

### Scene Extraction Flow
The following diagram illustrates the transformation from natural language chapter text to structured code entities.

**Diagram: Chapter to Scene Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Text (Novel Content)"]
        B["Project Characters List"]
    end

    subgraph "Code Entity Space"
        C["MoviePromptTemplates.SCENE_EXTRACTION"]
        D["SceneService.extract_scenes()"]
        E[("DB: MovieScene Table")]
    end

    A --> D
    B --> D
    C -.->|"Prompt Template"| D
    D -->|"SQLAlchemy INSERT"| E
    E -->|"Fields"| F["scene_description, order_index, characters"]
```
Sources: [backend/src/services/movie_prompts.py:10-44](), [docs/movie_generation_workflow.md:87-109]()

---

## 2. Shot Extraction (Step 2)

Shot extraction (分镜) further decomposes each scene into 8-second segments. This granularity is specifically designed to match the capabilities of video generation models (like Google Veo), which perform best with discrete, action-oriented prompts.

### Implementation Details
The `StoryboardService` handles this stage, often processing multiple scenes in parallel (default `max_concurrent: 3`) [backend/src/services/storyboard_service.py:161-164]().

**Core Functions:**
*   `extract_shots_from_scene`: Extracts shots for a single scene [backend/src/services/storyboard_service.py:25-30]().
*   `batch_extract_shots_from_script`: Iterates through an entire script, deleting existing shots and regenerating them to maintain state consistency [backend/src/services/storyboard_service.py:156-164]().

### Prompting Strategy
The `SHOT_EXTRACTION` prompt template emphasizes "First Frame + Last Frame" logic. Since the video model performs visual interpolation over 8 seconds, the LLM is instructed to describe the starting state (pose, composition) and the ending state (action result, emotional resolution) [backend/src/services/movie_prompts.py:113-134]().

**Shot Writing Constraints:**
*   **Duration**: Exactly 8 seconds per shot [backend/src/services/movie_prompts.py:122]().
*   **Dialogue**: Maximum 1-2 key sentences per shot to ensure sync [backend/src/services/movie_prompts.py:195-198]().
*   **No Abstractions**: Prohibits psychological monologues; all emotions must be visible through movement or posture [backend/src/services/movie_prompts.py:187-189]().

### Shot Data Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| `order_index` | Integer | Sequence within the scene [backend/src/services/storyboard_service.py:105](). |
| `shot` | Text | Visual description (First frame to last frame) [backend/src/services/storyboard_service.py:106](). |
| `dialogue` | Text | Spoken lines (empty if silent) [backend/src/services/storyboard_service.py:107](). |
| `characters` | List[String] | Names of characters appearing in this specific frame [backend/src/services/storyboard_service.py:108](). |

Sources: [backend/src/services/movie_prompts.py:113-200](), [backend/src/services/storyboard_service.py:101-114]()

---

## 3. Frontend Components & Workflow

The extraction workflow is managed by the `useMovieWorkflow` composable, which orchestrates specialized sub-composables for scenes and shots.

### Component Architecture
*   **ScenePanel**: Displays extracted scenes. Users can trigger extraction and view the resulting high-density descriptions.
*   **ShotPanel**: Displays shots grouped by their parent scene.
*   **WorkflowStepper**: Controls the progression through the 7-step pipeline [frontend/src/composables/useMovieWorkflow.js:19-21]().

### Workflow Logic
The system uses `useTaskPoller` to handle the asynchronous nature of LLM extraction tasks [frontend/src/composables/useShotWorkflow.js:42-43]().

**Diagram: UI to Backend Task Flow**
```mermaid
sequenceDiagram
    participant UI as ScenePanel/ShotPanel
    participant UC as useShotWorkflow.js
    participant API as movieService.js
    participant Task as Celery Worker (movie.extract_shots)

    UI->>UC: handleExtractClick(apiKey, model)
    UC->>API: post("/extract-shots")
    API-->>UC: {task_id: "abc-123"}
    UC->>UC: startPolling("abc-123")
    loop Every 2 seconds
        UC->>API: getTaskStatus("abc-123")
        API-->>UC: {status: "PENDING"}
    end
    Task->>Task: StoryboardService.batch_extract_shots_from_script()
    Task-->>API: {status: "SUCCESS", result: {success: 5}}
    UC->>UI: refreshScriptData()
```
Sources: [frontend/src/composables/useMovieWorkflow.js:31-33](), [frontend/src/composables/useShotWorkflow.js:32-54](), [docs/movie_generation_workflow.md:127-136]()

### Workflow State Transitions
The current step in the UI is automatically determined by the presence of data in the script [frontend/src/composables/useMovieWorkflow.js:70-85]():
1.  **Step 1 (Scenes)**: Active if `script` exists but `scenes` are empty.
2.  **Step 2 (Shots)**: Active if `scenes` exist but `shots` are empty.

Sources: [frontend/src/composables/useMovieWorkflow.js:70-85](), [frontend/src/composables/useSceneWorkflow.js:28-52]()

---

# Page: Keyframe & Scene Image Generation

# Keyframe & Scene Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/migrations/versions/027_add_generation_history_table.py
- backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py
- backend/src/api/schemas/movie.py
- backend/src/api/v1/generation_history.py
- backend/src/api/v1/movie_shots.py
- backend/src/api/v1/movie_transitions.py
- backend/src/models/movie.py
- backend/src/services/generation_history_service.py
- backend/src/services/keyframe_prompt_builder.py
- backend/src/services/movie.py
- backend/src/services/scene_image_service.py
- backend/src/services/visual_identity_service.py
- backend/tests/integration/test_api_key_deletion.py
- frontend/src/components/GenerationHistoryPanel.integration.md
- frontend/src/components/GenerationHistoryPanel.vue
- frontend/src/components/studio/KeyframePanel.vue
- frontend/src/components/studio/SceneImagePanel.vue
- frontend/src/components/studio/ShotPanel.vue
- frontend/src/components/studio/WorkflowStepper.vue
- frontend/src/composables/useMovieWorkflow.js
- frontend/src/composables/useSceneWorkflow.js
- frontend/src/composables/useShotWorkflow.js
- frontend/src/composables/useTransitionWorkflow.js
- frontend/src/utils/taskPoller.js

</details>



Steps 3 and 4 of the Movie Studio pipeline focus on transforming the structural storyboard (scenes and shots) into high-fidelity visual assets. This involves generating environment-only establishing shots (**Scene Images**) and character-inclusive, sequentially consistent **Keyframes** for every shot.

## Overview of Visual Generation

The generation process is orchestrated by the `VisualIdentityService`, which leverages a specialized `KeyframePromptBuilder` to ensure cinematic quality and visual continuity.

### Core Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `VisualIdentityService` | Backend service managing image generation tasks and character consistency. | [backend/src/services/visual_identity_service.py:165-171]() |
| `KeyframePromptBuilder` | Static utility for constructing complex, multi-layered cinematic prompts. | [backend/src/services/keyframe_prompt_builder.py:8-12]() |
| `MovieGenerationHistory` | ORM model tracking all generated iterations for a specific shot or scene. | [backend/src/models/movie.py:30-68]() |
| `KeyframePanel` | Frontend UI for batch and individual keyframe generation. | [frontend/src/components/studio/KeyframePanel.vue:1-15]() |
| `SceneImagePanel` | Frontend UI for generating environment-establishing shots. | [frontend/src/components/studio/SceneImagePanel.vue:1-15]() |

---

## Technical Workflow: Visual Continuity Chaining

A critical feature of the Movie Studio is **Visual Continuity**. Unlike standard image generation, each keyframe in a scene is aware of the preceding frame to maintain a "seamless flow."

### Keyframe Generation Logic
1.  **Context Gathering**: The system retrieves the current `MovieShot`, its parent `MovieScene`, and the `MovieCharacter` metadata [backend/src/services/visual_identity_service.py:68-76]().
2.  **Sequential Chaining**: If a shot is not the first in a scene, the `previous_keyframe_url` is passed to the AI provider as a reference image [backend/src/services/visual_identity_service.py:82-84]().
3.  **Prompt Engineering**: The `KeyframePromptBuilder` injects strict cinematic requirements (e.g., "LIVE-ACTION PHOTOGRAPH", "ARRI/RED cameras") and forbids "CGI/3D render" styles [backend/src/services/keyframe_prompt_builder.py:15-30]().
4.  **Reference Image Injection**:
    *   **Environment**: Uses the `scene_image_url` for the first shot [backend/src/services/visual_identity_service.py:87-89]().
    *   **Characters**: Automatically attaches `avatar_url` references for characters identified in the shot [backend/src/services/visual_identity_service.py:95-104]().

### Data Flow Diagram: Keyframe Generation
This diagram bridges the Natural Language Space (User Prompts) to the Code Entity Space (Backend Services).

"Keyframe Generation Pipeline"
```mermaid
graph TD
    subgraph "Frontend (Vue 3)"
        KF_UI["KeyframePanel.vue"] -- "Trigger Batch" --> KF_COMP["useShotWorkflow.js"]
        KF_COMP -- "POST /scripts/{id}/keyframes" --> API_ROUTE["v1/movie_shots.py"]
    end

    subgraph "Backend (FastAPI & Celery)"
        API_ROUTE -- "Dispatch Task" --> CELERY["tasks/movie.py"]
        CELERY -- "Invoke" --> VIS_SERVICE["VisualIdentityService.generate_keyframes"]
        VIS_SERVICE -- "Build Prompt" --> PROMPT_BUILDER["KeyframePromptBuilder.build_prompt"]
        
        subgraph "Sequential Logic"
            PROMPT_BUILDER -- "Lookup Previous" --> PREV_SHOT["shot.order_index - 1"]
            PREV_SHOT -- "Ref Image" --> IMG_GEN["Provider.generate_image"]
        end
    end

    subgraph "Storage & Persistence"
        IMG_GEN -- "Upload" --> MINIO["StorageClient (MinIO)"]
        MINIO -- "Object Key" --> DB_UPDATE["MovieShot.keyframe_url"]
        DB_UPDATE -- "Log History" --> GEN_HIST["MovieGenerationHistory"]
    end
```
**Sources:** [backend/src/services/visual_identity_service.py:32-158](), [frontend/src/composables/useShotWorkflow.js:61-94](), [backend/src/services/keyframe_prompt_builder.py:206-218]()

---

## Step 3: Scene Image Generation

Scene images serve as "establishing shots." They are environment-focused and typically exclude characters to provide a clean visual reference for the lighting and atmosphere of a scene.

*   **Implementation**: Handled by `SceneImageService` (or `VisualIdentityService.generate_scene_images`).
*   **Prompt Strategy**: Uses `MoviePromptTemplates.get_scene_image_prompt` which emphasizes "no people, human figures, or characters" to ensure the environment is the sole focus [backend/src/services/keyframe_prompt_builder.py:62-77]().
*   **UI Interaction**: The `SceneImagePanel` allows users to regenerate prompts before sending them to the provider [frontend/src/components/studio/SceneImagePanel.vue:176-187]().

---

## Step 4: Keyframe Generation

Keyframes are the primary visual assets used for subsequent video interpolation.

### Prompt Construction Implementation
The `KeyframePromptBuilder` uses a layered approach to ensure the LLM generates a frame suitable for video animation:

| Layer | Content | Purpose |
| :--- | :--- | :--- |
| **Core Style** | Live-action film photography, 35mm, cinematic color grading. | Eliminates "AI-look" or "3D render" artifacts [backend/src/services/keyframe_prompt_builder.py:15-22](). |
| **Visual Continuity** | Description of the previous shot and consistency instructions. | Ensures the transition between shots is not jarring [backend/src/services/keyframe_prompt_builder.py:215-218](). |
| **Technical Specs** | Depth layers (foreground/background), breathing room for camera movement. | Prepares the image for the Ken Burns effect or Veo video generation [backend/src/services/keyframe_prompt_builder.py:33-48](). |
| **Character Context** | Specific traits of characters present in the shot. | Maintains character identity across the scene [backend/src/services/keyframe_prompt_builder.py:181-204](). |

### Sequential Chaining Logic
The `VisualIdentityService` uses a `_generate_keyframe_worker` to process shots in a scene. If `previous_keyframe_url` exists, it is appended to the `reference_images` list [backend/src/services/visual_identity_service.py:82-84]().

**Sources:** [backend/src/services/visual_identity_service.py:64-105](), [backend/src/services/keyframe_prompt_builder.py:80-168]()

---

## Data Models & Persistence

All generation results are stored in the `MovieGenerationHistory` table, allowing users to browse and "rollback" to previous versions of a keyframe or scene image.

### Database Relationship Diagram
"Visual Asset Entity Relationships"
```mermaid
erDiagram
    MovieScript ||--o{ MovieScene : "contains"
    MovieScene ||--o{ MovieShot : "decomposes into"
    MovieScene ||--o{ MovieGenerationHistory : "has scene_image versions"
    MovieShot ||--o{ MovieGenerationHistory : "has keyframe versions"
    MovieCharacter ||--o{ MovieGenerationHistory : "has avatar versions"

    MovieShot {
        uuid id
        string keyframe_url
        int order_index
    }
    MovieGenerationHistory {
        uuid id
        string resource_type
        uuid resource_id
        string result_url
        text prompt
        boolean is_selected
    }
```
**Sources:** [backend/src/models/movie.py:30-110](), [backend/src/models/movie.py:112-133]()

### Generation History Service
The `GenerationHistoryService` records every successful API call. When a user selects a historical image in the `KeyframePanel`, the `is_selected` flag is updated, and the `keyframe_url` on the `MovieShot` model is synchronized [backend/src/services/generation_history_service.py:1-20]().

---

## Frontend Integration

The workflow is managed by `useMovieWorkflow.js`, which determines if the user can proceed based on asset availability.

*   **State Check**: `canGenerateKeyframes` returns true only if all characters have an `avatar_url` [frontend/src/composables/useMovieWorkflow.js:55-59]().
*   **Polling**: Since image generation is asynchronous, the `useTaskPoller` is used to monitor Celery tasks and refresh the script data upon completion [frontend/src/composables/useShotWorkflow.js:72-82]().
*   **UI Components**:
    *   **KeyframePanel**: Displays shots grouped by scene in a collapse component [frontend/src/components/studio/KeyframePanel.vue:21-34]().
    *   **Overlay Actions**: Provides "Regenerate" (with prompt editing) and "History" (viewing previous versions) [frontend/src/components/studio/KeyframePanel.vue:56-74]().

**Sources:** [frontend/src/composables/useMovieWorkflow.js:13-85](), [frontend/src/composables/useShotWorkflow.js:10-131]()

---

# Page: Transition Video Generation & Final Composition

# Transition Video Generation & Final Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/migrations/versions/026_add_video_task_type.py
- backend/scripts/test_video_concatenation.py
- backend/src/api/schemas/video_task.py
- backend/src/api/v1/video_tasks.py
- backend/src/models/video_task.py
- backend/src/services/movie_prompts.py
- backend/src/services/movie_video_service.py
- backend/src/services/transition_service.py
- backend/src/services/video_synthesis.py
- backend/src/services/video_task.py
- backend/src/tasks/app.py
- backend/src/tasks/bilibili_task.py
- backend/src/tasks/generate.py
- backend/src/tasks/movie_composition.py
- backend/src/tasks/project.py
- backend/src/tasks/transition_sync.py
- backend/src/utils/ffmpeg_utils.py
- frontend/src/components/studio/TransitionPanel.vue
- frontend/src/components/video/CreateVideoTaskDialog.vue
- frontend/src/components/video/VideoTaskDetailDialog.vue
- frontend/src/composables/useVideoTasks.js
- frontend/src/views/VideoTasks.vue

</details>



This page covers Steps 5 and 6 of the Movie Studio pipeline. After generating static keyframes for each shot, the system generates 8-second interpolation videos (transitions) between them and finally assembles these segments into a complete cinematic movie.

## 1. Transition Video Generation (Step 5)

The transition phase bridges the visual gap between shots. Unlike standard image-to-video, this process uses the **VectorEngineProvider (Google Veo)** to perform "visual interpolation" between a starting keyframe and an ending keyframe.

### 1.1 Transition Logic & Prompting
The `TransitionService` manages the lifecycle of these video segments. It uses an LLM to generate a specific video prompt based on the descriptions of two adjacent shots.

*   **Service**: `TransitionService` [backend/src/services/transition_service.py:19-24]()
*   **Prompt Formula**: The prompt focuses on the "from-to" state change. It specifically avoids detailed visual traits of characters (which are handled by the video model's consistency) and instead focuses on the 8-second motion sequence [backend/src/services/transition_service.py:53-57]().
*   **Template**: The system uses `MoviePromptTemplates.get_transition_video_prompt` to format the request [backend/src/services/transition_service.py:84-84]().

### 1.2 Transition Generation Flow
The generation process is asynchronous and involves polling for status updates.

| Stage | Entity/Function | Description |
| :--- | :--- | :--- |
| **Creation** | `batch_create_transitions` | Scans all shots in a script and creates `MovieShotTransition` records for adjacent pairs [backend/src/services/transition_service.py:190-208](). |
| **Dispatch** | `generate_transition_video` | Calls the `VectorEngineProvider` (Veo) to start the video generation task [backend/src/services/transition_service.py:321-330](). |
| **Polling** | `sync_transition_video_status` | A Celery beat task that runs every 30 seconds to check for completed videos [backend/src/tasks/app.py:49-53](). |
| **Completion** | `MovieShotTransition.video_url` | Once finished, the MinIO URL of the 8-second segment is stored in the database. |

Sources: `[backend/src/services/transition_service.py:19-105]()`, `[backend/src/tasks/app.py:48-54]()`, `[backend/src/services/movie_prompts.py:113-134]()`

### 1.3 Transition Architecture Diagram

The following diagram bridges the UI actions to the backend service entities.

"Transition Generation Architecture"
```mermaid
graph TD
    subgraph "Frontend (Vue 3)"
        TP["TransitionPanel.vue"] -- "handleBatchGenerateClick()" --> API["POST /api/v1/movie/transitions/batch-generate"]
    end

    subgraph "Backend Services"
        API --> TS["TransitionService"]
        TS -- "create_transition()" --> DB[("PostgreSQL (MovieShotTransition)")]
        TS -- "generate_video_prompt()" --> LLM["LLM Provider (Prompt Gen)"]
        TS -- "generate_transition_video()" --> VEO["VectorEngineProvider (Google Veo)"]
    end

    subgraph "Background Tasks"
        CB["Celery Beat"] -- "sync_transition_video_status()" --> TS
        TS -- "Check Task Status" --> VEO
        TS -- "Update video_url" --> DB
    end

    VEO -- "Upload Video" --> S3[("MinIO Storage")]
```
Sources: `[frontend/src/components/studio/TransitionPanel.vue:14-22]()`, `[backend/src/services/transition_service.py:142-188]()`, `[backend/src/tasks/app.py:48-54]()`

## 2. Final Movie Composition (Step 6)

The final step assembles all generated transition videos into a single cohesive movie file, adds background music (BGM), and applies cinematic effects.

### 2.1 MovieVideoService Pipeline
The `MovieVideoService` is a specialized service for movie projects that does not rely on speech-to-text (Whisper), focusing instead on high-quality video stitching [backend/src/services/movie_video_service.py:42-47]().

1.  **Validation**: Ensures all transition segments are generated and available in storage [backend/src/services/movie_video_service.py:85-94]().
2.  **Download**: Concurrent downloading of segments (limited to 5 simultaneous downloads) to a temporary directory [backend/src/services/movie_video_service.py:115-166]().
3.  **Concatenation**: Uses FFmpeg to join segments. The system supports a `crossfade` mode for professional-grade transitions [backend/src/services/movie_video_service.py:168-205]().
4.  **Audio Mixing**: Overlays the selected BGM onto the combined video track [backend/src/services/movie_video_service.py:207-223]().

### 2.2 Video Task Infrastructure
Movie composition is treated as a `VideoTask` with type `movie_composition` [backend/src/models/video_task.py:37-37]().

*   **Task Creation**: Triggered via `create_video_task` in the API [backend/src/api/v1/video_tasks.py:34-40]().
*   **Worker Execution**: The `movie_compose_video` Celery task handles the heavy lifting of FFmpeg processing [backend/src/api/v1/video_tasks.py:64-65]().

Sources: `[backend/src/services/movie_video_service.py:1-40]()`, `[backend/src/models/video_task.py:34-38]()`, `[backend/src/api/v1/video_tasks.py:63-65]()`

### 2.3 Composition Data Flow

"Movie Composition Data Flow"
```mermaid
graph LR
    subgraph "Assets"
        T1["Transition 1 (.mp4)"]
        T2["Transition 2 (.mp4)"]
        BGM["BGM (.mp3)"]
    end

    subgraph "MovieVideoService"
        VC["_concatenate_videos()"]
        MX["_mix_bgm()"]
        FF["FFmpeg Utility"]
    end

    T1 --> VC
    T2 --> VC
    VC --> MX
    BGM --> MX
    MX -- "Final Export" --> S3[("MinIO (movie_final.mp4)")]

    subgraph "Database Entities"
        VT["VideoTask (movie_composition)"]
        MS["MovieScript"]
        MST["MovieShotTransition"]
    end

    VT -.-> MS
    MS -.-> MST
    MST -.-> T1
```
Sources: `[backend/src/services/movie_video_service.py:168-205]()`, `[backend/src/services/movie_video_service.py:207-223]()`, `[backend/src/models/video_task.py:41-51]()`

## 3. FFmpeg Implementation Details

The system relies on `ffmpeg_utils.py` for low-level video operations. Key functions used in the movie pipeline include:

*   **`concatenate_videos`**: Supports `fast` (direct copy) and `crossfade` (re-encoding with visual fades) modes [backend/src/utils/ffmpeg_utils.py:192-199]().
*   **`mix_bgm_with_video`**: Handles volume adjustments and looping of BGM to match video duration [backend/src/services/movie_video_service.py:207-223]().
*   **Ken Burns Effect**: While primarily used in Step 4 for static images, the `build_sentence_video_command` provides a reference for the cinematic `zoompan` filters used to add motion [backend/src/utils/ffmpeg_utils.py:217-268]().

### 3.1 Concatenation Modes
| Mode | Description | Pros/Cons |
| :--- | :--- | :--- |
| `fast` | Uses FFmpeg concat demuxer | Extremely fast; no quality loss; requires identical stream parameters. |
| `crossfade` | Re-encodes with `xfade` filter | Professional look; handles parameter mismatches; slower processing [backend/src/services/movie_video_service.py:188-199](). |

Sources: `[backend/src/utils/ffmpeg_utils.py:153-215]()`, `[backend/src/services/movie_video_service.py:188-205]()`, `[backend/scripts/test_video_concatenation.py:122-140]()`

---

# Page: Infinite Canvas & AI Assistant

# Infinite Canvas & AI Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/v1/canvas.py
- backend/src/api/v1/canvas_assistant.py
- backend/src/services/canvas.py
- backend/tests/integration/test_canvas_api.py
- frontend/src/components/canvas/CanvasWorkbenchLayout.vue
- frontend/src/components/canvas/KonvaCanvasStage.vue
- frontend/src/components/canvas/assistant/CanvasAssistant.vue
- frontend/src/components/canvas/assistant/CanvasAssistantMessageItem.vue
- frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue
- frontend/src/components/layout/AppSidebar.vue
- frontend/src/components/layout/MainLayout.vue
- frontend/src/composables/useCanvasEditor.js
- frontend/src/services/canvasAssistant.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistant.test.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistantMessageItem.test.js
- frontend/src/tests/unit/composables/useCanvasEditor.test.js
- frontend/src/tests/unit/utils/canvasStageMedia.test.js
- frontend/src/tests/unit/views/canvas/CanvasEditor.test.js
- frontend/src/utils/canvasStageMedia.js
- frontend/src/views/canvas/CanvasEditor.vue
- frontend/src/views/canvas/CanvasList.vue

</details>



The Infinite Canvas is a node-based visual workspace designed for non-linear AI generation workflows. Unlike the linear "Director Engine" or "Movie Studio" pipelines, the Canvas allows users to branch ideas, connect nodes for context-aware generation, and interact with an autonomous AI Agent to orchestrate the creative process.

## System Architecture

The workspace is built on a high-performance visual layer using **Konva.js** for rendering the node graph, integrated with a **FastAPI** backend and **Celery** for asynchronous task execution.

### High-Level Component Relationship
The following diagram illustrates how the frontend editor components interact with the backend services and the AI Assistant.

```mermaid
graph TD
    subgraph "Frontend (Vue 3 + Konva)"
        A["CanvasEditor.vue"] --> B["KonvaCanvasStage.vue"]
        A --> C["Studio Panels (Text/Image/Video)"]
        A --> D["CanvasAssistant.vue"]
        B -- "Node Events" --> E["useCanvasEditor.js"]
        C -- "Trigger Task" --> F["useCanvasGeneration.js"]
    end

    subgraph "Backend (FastAPI + Celery)"
        G["CanvasService (Python)"]
        H["CanvasAssistant (SSE)"]
        I["Celery Workers"]
        J["MinIO / Redis"]
    end

    E <--> G
    F -- "POST /generate-*" --> G
    G -- "Delay Task" --> I
    D <--> H
    H -- "Tools" --> G
    I -- "Updates" --> J
    G -- "Poll/Refresh" --> J
```
**Sources:** [frontend/src/views/canvas/CanvasEditor.vue:1-145](), [frontend/src/composables/useCanvasEditor.js:1-105](), [backend/src/api/v1/canvas.py:45-168]()

---

## 6.1 Canvas Editor & Node Graph
The **Canvas Editor** is the primary interface for managing the infinite workspace. It utilizes the `KonvaCanvasStage` component to render nodes as visual entities (Text, Image, Video) and connections as Bezier curves.

### Key Technical Features:
*   **Hybrid Rendering:** Uses Konva for the graph and lines, but overlays standard HTML/Vue components for rich text rendering and status chips to maintain performance while supporting complex UI [frontend/src/components/canvas/KonvaCanvasStage.vue:42-77]().
*   **State Persistence:** Implements a debounced persistence strategy in `useCanvasEditor` to save node positions and content changes to the `CanvasService` backend [frontend/src/composables/useCanvasEditor.js:168-181]().
*   **Media Rehydration:** Since the backend stores MinIO object keys, the frontend rehydrates these into presigned URLs during document loading via `resolve_canvas_media_fields` [backend/src/api/v1/canvas.py:48-110]().
*   **Z-Index & Selection:** Supports multi-node selection (marquee selection) and z-index management to ensure the active node is always visible [frontend/src/composables/useCanvasEditor.js:77-79]().

For implementation details on the rendering engine and persistence, see **[Canvas Editor & Node Graph](#6.1)**.

**Sources:** [frontend/src/views/canvas/CanvasEditor.vue:4-18](), [frontend/src/components/canvas/KonvaCanvasStage.vue:150-169](), [backend/src/services/canvas.py:119-180]()

---

## 6.2 Canvas Generation Studios
Each node type has a dedicated **Studio Panel** (Text, Image, Video) that slides out when a node is selected. These panels manage the specific AI configuration for that node.

| Node Type | Primary Content | Key Functionality |
| :--- | :--- | :--- |
| **Text** | Rich Text / Prompt | LLM-based expansion and rewriting. |
| **Image** | Image Preview | T2I generation with style reference support. |
| **Video** | Video Player | I2V and T2V generation with multi-frame reference. |

### Generation Workflow
The `useCanvasGeneration` composable handles the lifecycle of an AI task. When a user clicks "Generate", the system:
1.  Resolves "Mentions" (links to other nodes) in the prompt [backend/src/services/canvas.py:70-89]().
2.  Submits a task to the backend via `CanvasService`.
3.  Dispatches a Celery task (e.g., `generate_canvas_image`) [backend/src/api/v1/canvas.py:157-166]().
4.  Polls for status updates until the node transitions from `pending` to `completed` or `failed`.

For details on prompt resolution and generation configuration, see **[Canvas Generation Studios](#6.2)**.

**Sources:** [frontend/src/views/canvas/CanvasEditor.vue:49-129](), [backend/tests/integration/test_canvas_api.py:132-149](), [backend/src/api/v1/canvas.py:113-141]()

---

## 6.3 Canvas AI Assistant Agent
The **Canvas Assistant** is an autonomous agent capable of manipulating the canvas on behalf of the user. It operates via a Server-Sent Events (SSE) stream to provide real-time feedback and tool execution.

### Agent Capabilities
The agent uses an LLM planner to determine which tools to execute based on natural language input:
*   **Inspection Tools:** Searching for nodes by title or content.
*   **Execution Tools:** Creating new nodes, establishing connections, and deleting items.
*   **Workflow Chaining:** Automatically setting up sequences (e.g., "Create a script node, then an image node for the first scene").

### Human-in-the-Loop
The assistant includes an **Interrupt/Confirmation** system. For sensitive actions (like bulk deletion or expensive generation), the agent pauses and presents a `CanvasAssistantConfirmationCard` to the user [frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue:27-34]().

```mermaid
sequenceDiagram
    participant U as User
    participant A as CanvasAssistant (FE)
    participant S as AssistantService (BE)
    participant T as Tools (CanvasService)

    U->>A: "Create a scene about a desert"
    A->>S: POST /chat (SSE)
    S->>S: LLM Planner decides tool
    S-->>A: event: tool_call (create_item)
    S->>T: execute create_item()
    T-->>S: Success
    S-->>A: event: message ("I've created the node")
    A->>U: Display updated canvas
```

For details on the agent's tool system and SSE protocol, see **[Canvas AI Assistant Agent](#6.3)**.

**Sources:** [frontend/src/components/canvas/assistant/CanvasAssistant.vue:59-82](), [frontend/src/tests/unit/components/canvas/assistant/CanvasAssistant.test.js:33-70](), [frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue:38-44]()

---

# Page: Canvas Editor & Node Graph

# Canvas Editor & Node Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/canvas.py
- backend/src/api/v1/canvas.py
- backend/src/services/canvas.py
- backend/tests/integration/test_canvas_api.py
- frontend/src/components/canvas/CanvasWorkbenchLayout.vue
- frontend/src/components/canvas/KonvaCanvasStage.vue
- frontend/src/components/layout/AppSidebar.vue
- frontend/src/components/layout/MainLayout.vue
- frontend/src/composables/useCanvasEditor.js
- frontend/src/services/canvas.js
- frontend/src/tests/unit/composables/useCanvasEditor.test.js
- frontend/src/tests/unit/utils/canvasStageMedia.test.js
- frontend/src/utils/canvasGenerationHistory.js
- frontend/src/utils/canvasGenerationPayload.js
- frontend/src/utils/canvasImageNodeLayout.js
- frontend/src/utils/canvasStageMedia.js
- frontend/src/utils/canvasVideoNodeLayout.js
- frontend/src/views/canvas/CanvasEditor.vue
- frontend/src/views/canvas/CanvasList.vue

</details>



The Infinite Canvas is a node-based visual workspace designed for non-linear AI generation workflows. It allows users to orchestrate text, image, and video generation in a free-form spatial environment, managing complex dependencies through visual connections and persistent state.

## System Architecture Overview

The Canvas system follows a client-heavy architecture where the frontend manages the immediate visual state (Konva.js) and debounces persistence to the backend.

### Component Hierarchy & Responsibilities

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `CanvasEditor.vue` | Main view container, coordinates between the stage and side panels (Studios). | [frontend/src/views/canvas/CanvasEditor.vue:1-144]() |
| `KonvaCanvasStage.vue` | The rendering engine. Handles high-performance node/line drawing and user interactions (pan/zoom/drag). | [frontend/src/components/canvas/KonvaCanvasStage.vue:1-78]() |
| `useCanvasEditor.js` | Core business logic: CRUD for nodes/connections, z-index management, and persistence logic. | [frontend/src/composables/useCanvasEditor.js:53-230]() |
| `CanvasService` (BE) | Backend service managing SQLAlchemy models (`CanvasItem`, `CanvasConnection`) and asset rehydration. | [backend/src/services/canvas.py:119-180]() |

### Natural Language to Code Entity Mapping (Backend)

The following diagram bridges user-facing concepts to the specific Python classes and database models used in the backend.

"Backend Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Infinite Canvas"]
        B["Node / Box"]
        C["Arrow / Link"]
        D["AI Generation History"]
    end

    subgraph "Code Entity Space (SQLAlchemy Models)"
        A1["CanvasDocument"]
        B1["CanvasItem"]
        C1["CanvasConnection"]
        D1["CanvasItemGeneration"]
    end

    subgraph "API Routes (v1/canvas.py)"
        R1["/canvas-documents/{id}/graph"]
        R2["/canvas-documents/{id}/items"]
        R3["/canvas-items/{id}/generations"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.-> R1
    B1 -.-> R2
    D1 -.-> R3
```
Sources: [backend/src/models/canvas.py:20-27](), [backend/src/api/v1/canvas.py:45-168]()

---

## Canvas Stage Rendering & Node Types

The `KonvaCanvasStage` uses the `vue-konva` wrapper to render the graph. It separates concerns into multiple `v-layer` blocks to manage performance and z-ordering.

### Supported Node Types
Nodes are categorized by `item_type` [frontend/src/composables/useCanvasEditor.js:24-28]():
1.  **Text**: Renders rich text or markdown as HTML overlays [frontend/src/components/canvas/KonvaCanvasStage.vue:45-53]().
2.  **Image**: Displays generated results or uploaded references [frontend/src/components/canvas/KonvaCanvasStage.vue:31]().
3.  **Video**: Provides video playback capabilities for generated 8-second clips.

### Z-Index Management
The system maintains a `z_index` for every item. When an item is clicked, the `useCanvasEditor` composable calculates the `maxZIndex` and updates the selected item to `maxZIndex + 1` to bring it to the front [frontend/src/composables/useCanvasEditor.js:77-79]().

### Connection Handles & Bezier Curves
Connections are rendered as Cubic Bezier curves.
-   **Handles**: Each node has a `left` (target) and `right` (source) handle [frontend/src/components/canvas/KonvaCanvasStage.vue:34-35]().
-   **Curve Logic**: The `buildConnectionLineConfig` function calculates control points based on the horizontal distance (`dx`) between nodes to ensure smooth curves [frontend/src/components/canvas/KonvaCanvasStage.vue:213-225]().

Sources: [frontend/src/components/canvas/KonvaCanvasStage.vue:128-148](), [frontend/src/composables/useCanvasEditor.js:81-105]()

---

## Data Flow & State Persistence

The Canvas employs a "Dirty State Persistence" strategy to minimize API traffic while ensuring data safety.

### Persistence Lifecycle
1.  **Mutation**: User moves a node or edits text.
2.  **Dirty Flag**: `dirty.value` is set to `true` [frontend/src/composables/useCanvasEditor.js:180-181]().
3.  **Debounced Save**: `schedulePersist` waits for `PERSIST_DEBOUNCE_MS` (300ms) of inactivity before calling `canvasService.updateItem` [frontend/src/composables/useCanvasEditor.js:168-181]().
4.  **Backend Sync**: The backend updates the `CanvasItem` record in PostgreSQL [backend/src/services/canvas.py:182-200]().

"Frontend State Synchronization"
```mermaid
sequenceDiagram
    participant User
    participant Stage as KonvaCanvasStage
    participant Comp as useCanvasEditor
    participant BE as CanvasService (FastAPI)

    User->>Stage: Drag Node
    Stage->>Comp: handleItemDragEnd
    Comp->>Comp: schedulePersist(itemId)
    Note over Comp: Wait 300ms (Debounce)
    Comp->>BE: patchSelected({ position_x, position_y })
    BE->>BE: updateItem() in DB
    BE-->>Comp: HTTP 200 (Success)
    Comp->>Comp: dirty.value = false
```
Sources: [frontend/src/composables/useCanvasEditor.js:147-181](), [frontend/src/views/canvas/CanvasEditor.vue:12-18]()

---

## Media Rehydration & Presigned URLs

Because media assets (images/videos) are stored in MinIO with short-lived presigned URLs, the system must "rehydrate" these URLs every time the canvas is loaded or updated.

### Rehydration Logic
-   **Storage vs. Display**: The database stores `result_image_object_key` (e.g., `uploads/abc.png`). The frontend requires a full `result_image_url` [backend/src/services/canvas.py:47-51]().
-   **Backend Resolver**: The `resolve_canvas_media_fields` function in the API layer intercepts node payloads, detects object keys, and generates fresh MinIO URLs via `storage_client.get_presigned_url` [backend/src/api/v1/canvas.py:48-110]().
-   **Frontend Stripping**: Before saving, the frontend calls `stripTransientMediaUrls` to remove the temporary URLs, ensuring only persistent object keys are sent to the DB [frontend/src/composables/useCanvasEditor.js:37-51]().

### Lite Snapshot Loading
To speed up initial load, the `getLite` method fetches a snapshot of the document with `has_detail: false`. Full node content (like large text blocks or prompt tokens) is lazily loaded via `hydrateItemDetail` only when a node is selected or specifically requested [frontend/src/composables/useCanvasEditor.js:183-220]().

Sources: [backend/src/api/v1/canvas.py:113-141](), [backend/src/services/canvas.py:54-67]()

---

## Backend CanvasService Internals

The `CanvasService` handles the complex relational logic of the graph.

### Key Functions

| Function | Logic | Source |
| :--- | :--- | :--- |
| `get_graph` | Fetches all items and connections for a document in a single session. | [backend/src/services/canvas.py:218-225]() |
| `save_graph` | Performs a bulk update of item positions and z-indices. | [backend/src/api/v1/canvas.py:67-69]() |
| `update_generation` | Updates the status of an AI task (`pending`, `processing`, `completed`, `failed`) and stores the result payload. | [backend/tests/integration/test_canvas_api.py:20-35]() |
| `sanitize_prompt_tokens` | Cleans up mention tokens to ensure snapshots of referred nodes are correctly mapped to object keys. | [backend/src/services/canvas.py:70-89]() |

### Integration Testing
The system is verified using integration tests that perform a full "Graph Roundtrip":
1.  Create a document.
2.  Add a node via `PUT /graph`.
3.  Verify node content and position via `GET /graph` [backend/tests/integration/test_canvas_api.py:41-94]().

Sources: [backend/src/services/canvas.py:119-141](), [backend/tests/integration/test_canvas_api.py:96-159]()

---

# Page: Canvas Generation Studios

# Canvas Generation Studios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/canvas.py
- backend/src/api/v1/canvas.py
- backend/src/services/canvas.py
- backend/tests/integration/test_canvas_api.py
- frontend/src/components/canvas/CanvasImageStudio.vue
- frontend/src/components/canvas/CanvasPromptMentionEditor.vue
- frontend/src/components/canvas/CanvasTextStudio.vue
- frontend/src/components/canvas/CanvasVideoStudio.vue
- frontend/src/components/canvas/KonvaCanvasStage.vue
- frontend/src/composables/useCanvasEditor.js
- frontend/src/composables/useCanvasGeneration.js
- frontend/src/services/canvas.js
- frontend/src/tests/unit/composables/useCanvasEditor.test.js
- frontend/src/tests/unit/composables/useCanvasGeneration.test.js
- frontend/src/tests/unit/utils/canvasGenerationPayload.test.js
- frontend/src/views/canvas/CanvasEditor.vue

</details>



The **Canvas Generation Studios** represent the specialized interaction layer of the Infinite Canvas, providing dedicated interfaces for configuring and triggering AI generations for Text, Image, and Video nodes. These studios bridge the gap between the visual node graph and the underlying AI services via a unified generation composable and a sophisticated mention-based prompt editor.

## Studio Architecture & UI Components

Each node type on the canvas is associated with a specific "Studio" component that handles its internal state, configuration, and preview. These components are dynamically rendered in `CanvasEditor.vue` based on the `selectedItem.item_type` [frontend/src/views/canvas/CanvasEditor.vue:49-129]().

### 1. CanvasTextStudio
Dedicated to Large Language Model (LLM) interactions. It features a rich-text editor for the node's main content and a docked generation panel.
- **Key Functionality**: Real-time synchronization of `content.text` via `contenteditable` [frontend/src/components/canvas/CanvasTextStudio.vue:40-47]().
- **Events**: Emits `submit-generation` to trigger the LLM workflow [frontend/src/components/canvas/CanvasTextStudio.vue:148-151]().

### 2. CanvasImageStudio
Focused on Text-to-Image and Image-to-Image workflows.
- **Media Handling**: Supports direct image uploads to serve as reference or static content [frontend/src/components/canvas/CanvasImageStudio.vue:23-37]().
- **Style Reference**: Includes a specialized "Style Reference" slot for visual consistency [frontend/src/components/canvas/CanvasImageStudio.vue:142-178]().

### 3. CanvasVideoStudio
Manages video generation tasks, often requiring multiple upstream references (images or text).
- **Status Monitoring**: Displays a `status-banner` to track long-running video generation tasks (polling/SSE states) [frontend/src/components/canvas/CanvasVideoStudio.vue:79-86]().
- **Preview**: Uses a standard HTML5 `<video>` tag for generated results [frontend/src/components/canvas/CanvasVideoStudio.vue:45-52]().

### Component Relationships

```mermaid
graph TD
    subgraph "CanvasEditor (View)"
        CE["CanvasEditor.vue"]
    end

    subgraph "Studio Panels"
        TS["CanvasTextStudio.vue"]
        IS["CanvasImageStudio.vue"]
        VS["CanvasVideoStudio.vue"]
    end

    subgraph "Shared Components"
        CPME["CanvasPromptMentionEditor.vue"]
        CGO["CanvasGeneratingOverlay.vue"]
    end

    CE -->|renders based on item_type| TS
    CE -->|renders based on item_type| IS
    CE -->|renders based on item_type| VS

    TS & IS & VS --> CPME
    IS & VS --> CGO
```
**Sources:** [frontend/src/views/canvas/CanvasEditor.vue:49-129](), [frontend/src/components/canvas/CanvasTextStudio.vue:51-61](), [frontend/src/components/canvas/CanvasImageStudio.vue:77-87](), [frontend/src/components/canvas/CanvasVideoStudio.vue:87-98]().

---

## Generation Lifecycle (`useCanvasGeneration`)

The `useCanvasGeneration` composable is the central engine for executing AI tasks. It manages Server-Sent Events (SSE) for streaming text and handles the complex polling/completion logic for media assets.

### SSE Stream Handling
The system uses a custom SSE parser to handle different event types returned by the backend:
- `start`: Initializes the node's `last_run_status` to `processing` [frontend/src/composables/useCanvasGeneration.js:162-167]().
- `delta`: Updates the text content incrementally for LLM streaming [frontend/src/composables/useCanvasGeneration.js:170-179]().
- `complete`: Finalizes the node state and persists the result to the database [frontend/src/composables/useCanvasGeneration.js:181-196]().
- `fail`: Captures errors and updates the node's `last_run_error` [frontend/src/composables/useCanvasGeneration.js:198-200]().

### Media Generation Workflow
For Image and Video, the composable dispatches requests to `canvasService.generateImageStream` or `generateVideoStream`. It ensures that transient URLs (presigned S3 links) are kept in the local state for immediate preview while the backend persists the `object_key` [frontend/src/composables/useCanvasGeneration.js:229-232]().

```mermaid
sequenceDiagram
    participant UI as Studio UI
    participant UC as useCanvasGeneration
    participant CS as CanvasService (Frontend)
    participant API as Canvas API (Backend)
    participant Worker as Celery Worker

    UI->>UC: generate(item, payload)
    UC->>CS: generateTextStream/ImageStream
    CS->>API: POST /api/v1/canvas-items/{id}/generate-text
    API->>Worker: dispatch_canvas_text_generation.delay()
    API-->>UC: SSE Stream Connection
    Worker-->>API: Task Progress/Result
    API-->>UC: event: delta { text: "..." }
    UC->>UI: updateItem(id, { content: { text } })
    API-->>UC: event: complete { generation, item }
    UC->>UI: syncItemFromGeneration()
```
**Sources:** [frontend/src/composables/useCanvasGeneration.js:131-227](), [backend/src/api/v1/canvas.py:157-167](), [frontend/src/tests/unit/composables/useCanvasGeneration.test.js:71-155]().

---

## Prompt & Mention Resolution

The `CanvasPromptMentionEditor` allows users to reference other nodes using the `@` symbol. This creates a structured `promptTokens` array rather than a simple string.

### Token Structure
A prompt is stored as a list of tokens:
- **Text Tokens**: Standard string segments.
- **Mention Tokens**: Objects containing the `nodeId`, `nodeType`, and snapshots of the referenced content [backend/src/services/canvas.py:79-88]().

### Backend Resolution
When a generation is triggered, the `CanvasService` on the backend resolves these tokens into a final prompt for the AI provider:
1. **Text Nodes**: The content of the referenced node is injected into the prompt context.
2. **Image Nodes**: The `object_key` of the referenced image is extracted and passed to multimodal models [backend/src/services/canvas.py:54-67]().
3. **Storage Sanitization**: Before saving to the DB, `sanitize_prompt_tokens_for_storage` converts presigned URLs back into MinIO object keys to prevent storing expired links [backend/src/services/canvas.py:70-89]().

### Media Field Resolution
The API layer uses `resolve_canvas_media_fields` to re-hydrate `object_key` fields into valid `presigned_url` values whenever a node or generation history is fetched [backend/src/api/v1/canvas.py:48-110]().

| Field in DB | Field in Frontend | Purpose |
| :--- | :--- | :--- |
| `result_image_object_key` | `result_image_url` | Generated image path vs. accessible URL |
| `reference_image_object_key` | `reference_image_url` | Input reference image |
| `promptTokens` | `promptTokens` | JSON array of text and mentions |

**Sources:** [backend/src/services/canvas.py:70-116](), [backend/src/api/v1/canvas.py:48-110](), [frontend/src/composables/useCanvasEditor.js:31-51]().

---

## Data Flow: Node Configuration to Persistence

The configuration of a node (API keys, models, parameters) is managed via a "Draft" system in the `useCanvasEditor` composable.

1. **Local Update**: Studio components emit `update:tokens` or `update:api-key-id` [frontend/src/views/canvas/CanvasEditor.vue:66-68]().
2. **Merging**: `useCanvasEditor` updates the local `items` array using `mergeItem` [frontend/src/composables/useCanvasEditor.js:115-137]().
3. **Debounced Persistence**: Changes trigger `schedulePersist`, which waits for `PERSIST_DEBOUNCE_MS` (300ms) before calling `canvasService.updateItem` [frontend/src/composables/useCanvasEditor.js:168-181]().
4. **Sanitization**: During persistence, `stripTransientMediaUrls` removes any generated URLs to ensure only durable object keys are sent to the backend [frontend/src/composables/useCanvasEditor.js:37-51]().

**Sources:** [frontend/src/composables/useCanvasEditor.js:115-181](), [frontend/src/views/canvas/CanvasEditor.vue:89-94]().

---

# Page: Canvas AI Assistant Agent

# Canvas AI Assistant Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/schemas/canvas_assistant.py
- backend/src/api/v1/canvas_assistant.py
- backend/src/assistant/agent_factory.py
- backend/src/assistant/service.py
- backend/src/assistant/session_store.py
- backend/src/assistant/tools/canvas_tools.py
- backend/src/assistant/tools/generation_tools.py
- backend/src/assistant/workflow_service.py
- backend/tests/unit/test_canvas_assistant_agent_factory.py
- backend/tests/unit/test_canvas_assistant_service.py
- backend/tests/unit/test_canvas_assistant_tools.py
- backend/tests/unit/test_canvas_assistant_workflow_service.py
- frontend/src/components/canvas/assistant/CanvasAssistant.vue
- frontend/src/components/canvas/assistant/CanvasAssistantHeader.vue
- frontend/src/components/canvas/assistant/CanvasAssistantMessageItem.vue
- frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue
- frontend/src/composables/useCanvasAssistant.js
- frontend/src/composables/useCanvasAssistantTimeline.js
- frontend/src/services/canvasAssistant.js
- frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistant.test.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistantMessageItem.test.js
- frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js
- frontend/src/tests/unit/views/canvas/CanvasEditor.test.js

</details>



The **Canvas AI Assistant Agent** is a specialized LLM-powered agent designed to orchestrate video creation workflows within the Infinite Canvas. Unlike a general-purpose chatbot, this agent is deeply integrated with the canvas entity system, allowing it to inspect, create, and modify nodes (text, image, video) and their connections through a sophisticated tool-calling mechanism [backend/src/assistant/agent_factory.py:25-57]().

## 1. System Architecture

The assistant operates as a stateful agent using `langgraph` to manage conversation flow and tool execution. It utilizes Server-Sent Events (SSE) for real-time streaming of thoughts, tool calls, and final responses to the frontend [backend/src/api/v1/canvas_assistant.py:34-75]().

### Data Flow Diagram: User Intent to Canvas Mutation

This diagram illustrates how a natural language request (e.g., "Split this script into 8 shots") is transformed into code-level mutations on the canvas.

```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        A["CanvasAssistant.vue"] -- "sendMessage(text)" --> B["useCanvasAssistant.js"]
        B -- "POST /v1/canvas-assistant/chat" --> C["SSE Stream"]
    end

    subgraph "Agent Logic Space (Backend)"
        D["CanvasAssistantService"] -- "invoke" --> E["Agent (langgraph)"]
        E -- "LLM Planner" --> F{"Tool Selection"}
        
        F -- "canvas_create_items" --> G["CanvasAssistantCanvasExecutionTools"]
        F -- "workflow_prepare_script" --> H["CanvasAssistantWorkflowService"]
        
        G -- "DB Commit" --> I[("PostgreSQL / SQLAlchemy")]
        H -- "Batch Create" --> I
    end

    subgraph "Code Entity Space"
        I --> J["CanvasItem (ORM Model)"]
        I --> K["CanvasConnection (ORM Model)"]
    end

    C -. "Event Log (kind: tool)" .-> B
    B -. "refreshCanvas()" .-> L["CanvasEditor.vue"]
```
**Sources:** [frontend/src/components/canvas/assistant/CanvasAssistant.vue:59-82](), [backend/src/assistant/agent_factory.py:13-57](), [backend/src/assistant/tools/canvas_tools.py:10-50](), [backend/src/assistant/workflow_service.py:127-145]()

## 2. The Agent System

### Agent Factory & LLM Planner
The `CanvasAssistantAgentFactory` is responsible for assembling the agent's "brain." It configures the `SYSTEM_PROMPT` which enforces strict JSON output and prioritizes canvas operations over conversation [backend/src/assistant/agent_factory.py:25-57]().

Key components:
*   **LLM Planner**: A `CanvasAssistantToolCallingChatModel` that maps user intents to specific tool schemas [backend/src/assistant/agent_factory.py:236-250]().
*   **Tool Registry**: A collection of Python functions decorated with `@tool` that provide the agent with "hands" to manipulate the system [backend/src/assistant/agent_factory.py:10-15]().

### Tool Categories
The agent has access to three primary toolsets:
1.  **Inspection Tools**: `canvas_get_graph`, `canvas_find_items`. Used to "see" the current state of the canvas before making changes [backend/src/assistant/agent_factory.py:20-21]().
2.  **Execution Tools**: `canvas_create_item`, `canvas_update_items`, `canvas_delete_items`. Used for direct manipulation of nodes and connections [backend/src/assistant/agent_factory.py:93-130]().
3.  **Workflow Tools**: High-level tools like `workflow_prepare_script` and `workflow_generate_keyframes` that chain multiple operations (e.g., creating a script, extracting characters, and generating storyboard nodes in one go) [backend/src/assistant/workflow_service.py:175-196]().

**Sources:** [backend/src/assistant/agent_factory.py:9-23](), [backend/src/assistant/workflow_service.py:127-145]()

## 3. Workflow Service & Automated Chaining

The `CanvasAssistantWorkflowService` implements the core logic for the "Movie Studio" pipeline within the canvas. It handles the transition between different creation stages [backend/src/assistant/workflow_service.py:147-173]().

| Stage | Code Entity / Tool | Output |
| :--- | :--- | :--- |
| **Script** | `prepare_script` | Text node with `workflow_step: "script"` [backend/src/assistant/workflow_service.py:175-196]() |
| **Characters** | `prepare_workflow_from_script` | Multiple image nodes with character metadata [backend/src/assistant/workflow_service.py:218-240]() |
| **Storyboard** | `prepare_workflow_from_script` | Sequential text nodes linked to the script [backend/src/assistant/workflow_service.py:250-280]() |
| **Keyframes** | `workflow_generate_keyframes` | Image nodes connected to storyboard shots [backend/src/assistant/workflow_service.py:310-330]() |

**Sources:** [backend/src/assistant/workflow_service.py:18-28](), [backend/tests/unit/test_canvas_assistant_workflow_service.py:163-180]()

## 4. Frontend Integration & SSE Flow

The `CanvasAssistant.vue` component acts as the primary interface. It uses two key composables:
*   `useCanvasAssistant`: Manages the SSE connection, session state, and model selection [frontend/src/composables/useCanvasAssistant.js:1-50]().
*   `useCanvasAssistantTimeline`: Transforms the raw `eventLog` from the backend into a renderable list of messages, tool summaries, and confirmation cards [frontend/src/composables/useCanvasAssistantTimeline.js:71-125]().

### Timeline Item Types
| Type | Purpose | Component |
| :--- | :--- | :--- |
| `user_message` | Displays user input | `CanvasAssistantMessageItem.vue` |
| `assistant_message` | Displays AI text with typewriter effect | `CanvasAssistantMessageItem.vue` |
| `tool_summary` | Shows "thinking" buffer and active tool calls | `CanvasAssistantToolSummary.vue` |
| `interrupt_card` | Handles user confirmation for high-risk actions | `CanvasAssistantConfirmationCard.vue` |

**Sources:** [frontend/src/components/canvas/assistant/CanvasAssistant.vue:58-84](), [frontend/src/composables/useCanvasAssistantTimeline.js:11-69]()

## 5. State Management & Interrupts

### Session Persistence
Sessions are managed via `CanvasAssistantSessionStore`. In production, this typically uses Redis to maintain the `langgraph` checkpoints, allowing users to resume conversations across page reloads [backend/src/assistant/session_store.py:10-30]().

### Interrupt/Confirmation Flow
High-risk operations (like `canvas_delete_items`) or steps requiring model selection trigger an `interrupt`. The backend pauses execution and sends an `interrupt` event via SSE [backend/src/assistant/agent_factory.py:14-15]().

```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant A as Agent (Backend)
    participant L as LLM
    
    U->>A: "Delete all image nodes"
    A->>L: Plan next step
    L-->>A: tool_call: canvas_delete_items
    A->>U: SSE kind: interrupt (confirm_delete)
    Note over U: Renders Confirmation Card
    U->>A: POST /v1/canvas-assistant/resume {decision: "approve"}
    A->>A: Execute canvas_delete_items
    A->>U: SSE kind: message_completed "Nodes deleted."
```

**Sources:** [frontend/src/components/canvas/assistant/CanvasAssistant.vue:104-108](), [frontend/src/composables/useCanvasAssistantTimeline.js:170-184](), [backend/tests/unit/test_canvas_assistant_agent_factory.py:57-71]()

## 6. Implementation Details

### SSE Event Structure
The backend emits a stream of JSON objects. The frontend reducer `reduceCanvasAssistantEventLog` processes these to update the UI state [frontend/src/composables/useCanvasAssistantTimeline.js:71-125]().

```python
# Example Backend SSE Payload
{
    "kind": "tool",
    "toolCall": {
        "id": "call_abc123",
        "toolName": "canvas_create_items",
        "status": "completed",
        "effect": {"needs_refresh": True, "mutated": True}
    }
}
```

### Typewriter Effect
The `CanvasAssistantMessageItem.vue` implements a typewriter animation for AI responses. It uses `requestAnimationFrame` to sync `displayedContent` with the `queuedContent` arriving from the SSE stream [frontend/src/components/canvas/assistant/CanvasAssistantMessageItem.vue:92-125]().

**Sources:** [frontend/src/components/canvas/assistant/CanvasAssistantMessageItem.vue:144-152](), [frontend/src/composables/useCanvasAssistantTimeline.js:127-169]()

---

# Page: Content Distribution (Bilibili Publishing)

# Content Distribution (Bilibili Publishing)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/migrations/versions/012_add_account_id_to_publish_tasks.py
- backend/src/api/schemas/bilibili.py
- backend/src/api/v1/bilibili.py
- backend/src/models/publish_task.py
- backend/src/services/bilibili.py
- backend/src/tasks/app.py
- backend/src/tasks/bilibili_task.py
- backend/src/tasks/generate.py
- backend/src/tasks/project.py
- backend/src/tasks/transition_sync.py
- frontend/.gitignore
- frontend/package.json
- frontend/src/App.vue
- frontend/src/assets/styles/main.css
- frontend/src/components/project/ProjectGridView.vue
- frontend/src/components/project/ProjectTableView.vue
- frontend/src/services/bilibili.js
- frontend/src/views/Dashboard.vue
- frontend/src/views/Publish.vue
- frontend/src/views/Settings.vue
- frontend/vite.config.js

</details>



The Content Distribution module provides an automated bridge between the AICON video generation pipeline and external video platforms, specifically Bilibili. It manages account authentication via cookie persistence, coordinates metadata generation, and handles the asynchronous upload process using the `biliup` CLI tool.

## System Overview

The publishing architecture is divided into account management (for persistent authentication) and task orchestration (for the actual upload process).

### Publishing Workflow

The following diagram illustrates the lifecycle of a video from completion in the Movie Studio or Picture Narration Studio to successful publication on Bilibili.

**Video Publication Lifecycle**
```mermaid
sequenceDiagram
    participant UI as Publish.vue
    participant API as Bilibili API (v1/bilibili)
    participant DB as PostgreSQL
    participant Service as BilibiliService
    participant Celery as Celery Worker (bilibili_task.py)
    participant CLI as biliup CLI

    UI->>API: POST /publish (PublishRequest)
    API->>DB: Create PublishTask (status=pending)
    API->>Celery: Delay upload_chapter_to_bilibili
    API-->>UI: Return PublishResponse (task_id)
    
    Note over Celery, CLI: Asynchronous Upload Phase
    Celery->>Service: upload_chapter_task()
    Service->>DB: Update status=uploading
    Service->>CLI: subprocess_exec(biliup upload <video_path>)
    CLI-->>Service: Return bvid/aid
    Service->>DB: Update status=published & bvid
    Celery-->>UI: Status Update (via polling)
```
Sources: [backend/src/api/v1/bilibili.py:205-240](), [backend/src/tasks/bilibili_task.py:15-40](), [backend/src/services/bilibili.py:157-172](), [backend/src/models/publish_task.py:86-96]()

## Account & Authentication Management

AICON uses `biliup-rs` (a Rust-based Bilibili tool) for high-performance uploads. Authentication is handled by storing Bilibili cookies in JSON files on the server.

### BilibiliAccount Model
The `BilibiliAccount` entity tracks the relationship between a system user and their Bilibili credentials.

| Field | Type | Description |
| :--- | :--- | :--- |
| `account_name` | String | User-defined name for the account |
| `cookie_path` | String | Local path to the `cookies.json` file |
| `is_default` | Boolean | Whether this account is pre-selected for publishing |
| `login_status` | String | Current state: `pending`, `success`, or `failed` |

Sources: [backend/src/models/publish_task.py:108-118]()

### Login Flow
Users initiate a login by executing a CLI command generated by the `BilibiliService`. The service monitors the filesystem for the resulting cookie file to verify successful authentication.

*   **Command Generation**: `BilibiliService.get_login_command` provides the exact shell command to run on the server terminal [backend/src/services/bilibili.py:40-58]().
*   **Verification**: `BilibiliService.check_cookie_exists` parses the JSON file to ensure valid `access_token` or `cookie_info` fields are present [backend/src/services/bilibili.py:60-98]().

## Publish Task Infrastructure

A `PublishTask` represents a single attempt to upload a generated video. It captures all metadata required by the Bilibili API.

### Task Data Mapping
The `PublishRequest` schema maps frontend inputs to the backend service.

| Schema Field | Code Entity | Bilibili API Parameter |
| :--- | :--- | :--- |
| `tid` | `PublishTask.tid` | Partition ID (e.g., 171 for Knowledge) |
| `copyright` | `PublishTask.copyright` | 1 for Original, 2 for Repost |
| `upload_line` | `PublishTask.upload_line` | CDN line (default: `bda2`) |
| `dtime` | `PublishTask.dtime` | Scheduled release timestamp |

Sources: [backend/src/api/schemas/bilibili.py:11-25](), [backend/src/models/publish_task.py:44-58]()

### Celery Integration
The publishing process is offloaded to Celery to prevent blocking the web server during large file uploads.

*   **Task Definition**: `upload_chapter_to_bilibili` in `src.tasks.bilibili_task` [backend/src/tasks/bilibili_task.py:15-26]().
*   **App Registration**: The module is included in the main Celery app configuration [backend/src/tasks/app.py:21-21]().

## Backend Service Implementation

The `BilibiliService` class (extending `BaseService`) encapsulates the logic for interacting with the `biliup` binary and managing the local cookie repository.

### Key Methods
*   `upload_video`: Constructs the complex CLI command using arguments like `--title`, `--desc`, `--tid`, and `--cover`. It uses `asyncio.create_subprocess_exec` to run the command and captures `stdout` for progress monitoring [backend/src/services/bilibili.py:157-232]().
*   `get_cookie_file`: Logic to resolve which cookie file to use, prioritizing the user's default active account [backend/src/services/bilibili.py:117-154]().

**Code Entity Mapping: Service to CLI**
```mermaid
graph TD
    subgraph "AICON Code Space"
        S["BilibiliService.upload_video"]
        P["PublishRequest Schema"]
        T["upload_chapter_to_bilibili (Task)"]
    end

    subgraph "External Execution Space"
        B["biliup executable (bin/biliup)"]
        C["Cookie JSON (data/bilibili_cookies/)"]
    end

    P -->|Validates| T
    T -->|Calls| S
    S -->|Executes| B
    S -->|Reads| C
    B -->|Uploads to| Bili["Bilibili Servers"]
```
Sources: [backend/src/services/bilibili.py:24-39](), [backend/src/api/schemas/bilibili.py:11-25](), [backend/src/tasks/bilibili_task.py:21-37]()

## Frontend Interface

The publishing interface is primarily contained within `Publish.vue`, which utilizes `bilibiliService.js` for API communication.

### UI Components
*   **Video Grid**: Displays completed `VideoTask` entities that are eligible for publishing. It shows the project title, chapter title, and a video preview [frontend/src/views/Publish.vue:27-59]().
*   **Publish Dialog**: A form to input Bilibili-specific metadata, including a cover uploader and partition (`tid`) selector [frontend/src/views/Publish.vue:109-190]().
*   **Task Monitor**: A list of active and historical publishing tasks showing real-time upload progress and BVID links upon completion [frontend/src/views/Publish.vue:63-106]().

### Frontend Service Layer
The `bilibiliService` object in `frontend/src/services/bilibili.js` abstracts the REST endpoints:
*   `getPublishableVideos()`: Fetches completed video tasks [frontend/src/services/bilibili.js:74-76]().
*   `publishVideo(data)`: Triggers the backend publishing flow [frontend/src/services/bilibili.js:18-20]().
*   `checkAccountLogin(id)`: Verifies if the server has a valid cookie for the selected account [frontend/src/services/bilibili.js:89-91]().

Sources: [frontend/src/views/Publish.vue:1-190](), [frontend/src/services/bilibili.js:1-100]()

---

# Page: Testing & Quality Assurance

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/docs/async_processing_setup_guide.md
- backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py
- backend/src/api/schemas/movie.py
- backend/src/assistant/agent_factory.py
- backend/src/assistant/service.py
- backend/src/assistant/tools/canvas_tools.py
- backend/src/assistant/workflow_service.py
- backend/src/models/movie.py
- backend/src/services/__init__.py
- backend/src/services/visual_identity_service.py
- backend/src/tasks/__init__.py
- backend/tests/conftest.py
- backend/tests/integration/test_api_key_deletion.py
- backend/tests/integration/test_projects.py
- backend/tests/integration/test_upload.py
- backend/tests/test_async_file_processing.py
- backend/tests/test_validation_script.py
- backend/tests/unit/test_canvas_assistant_agent_factory.py
- backend/tests/unit/test_canvas_assistant_service.py
- backend/tests/unit/test_canvas_assistant_tools.py
- backend/tests/unit/test_canvas_assistant_workflow_service.py
- frontend/package-lock.json
- frontend/src/components/canvas/assistant/CanvasAssistantHeader.vue
- frontend/src/composables/useCanvasAssistantTimeline.js
- frontend/src/main.js
- frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js
- frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js
- frontend/src/tests/unit/services/canvasAssistant.test.js
- frontend/src/tests/unit/stores/auth.test.js
- specs/001-aicg-platform/tasks.md

</details>



This page provides a high-level overview of the testing infrastructure and quality assurance patterns used in the AICON platform. The project employs a multi-layered testing strategy, covering backend logic with `pytest` and frontend behavior with `Vitest`.

## Backend Test Infrastructure

The backend testing environment is built on **pytest**, utilizing asynchronous fixtures to manage database sessions and external service mocks. Tests are categorized into unit tests for isolated logic and integration tests for API endpoints and complex service workflows.

### Key Backend Testing Components
*   **Fixtures & Configuration**: Centralized in `backend/tests/conftest.py` (), providing `AsyncSession` instances and mocked storage clients.
*   **Unit Tests**: Focused on specific logic such as the `TextParser`, `CustomProvider` implementations, and the `CanvasAssistant` logic [backend/tests/unit/test_canvas_assistant_agent_factory.py:15-40]().
*   **Integration Tests**: Validate full API cycles, such as project creation [backend/tests/integration/test_projects.py](), file uploads [backend/tests/integration/test_upload.py](), and API key lifecycle management [backend/tests/integration/test_api_key_deletion.py]().
*   **Quality Metrics**: The `specs/001-aicg-platform/tasks.md` tracks testing progress, showing a 100% completion rate for Phase 1 and 2 infrastructure tests [specs/001-aicg-platform/tasks.md:68-74]().

For detailed implementation details, see **[Backend Tests](#8.1)**.

### Backend Testing Entities
The following diagram maps backend testing concepts to specific code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database State Management"]
        B["AI Agent Logic Validation"]
        C["API Endpoint Security"]
    end

    subgraph "Code Entity Space"
        A --> DB["backend/tests/conftest.py"]
        B --> AG["CanvasAssistantAgentFactory"]
        C --> AT["backend/tests/integration/test_auth.py"]
        
        DB -- "provides" --> AS["AsyncSession"]
        AG -- "tested in" --> UT["test_canvas_assistant_agent_factory.py"]
    end
```
**Sources:** [backend/tests/conftest.py](), [backend/tests/unit/test_canvas_assistant_agent_factory.py:9-11](), [backend/tests/integration/test_auth.py:129-129]()

---

## Frontend Test Infrastructure

The frontend uses **Vitest** as its primary test runner, focusing on unit testing for Vue composables, Pinia stores, and utility functions.

### Key Frontend Testing Areas
*   **Composables**: Testing reactive logic in `useCanvasEditor`, `useCanvasGeneration`, and the complex timeline reduction logic in `useCanvasAssistantTimeline` [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:8-51]().
*   **Store Testing**: Validating state transitions in `auth` and `projects` stores [frontend/src/tests/unit/stores/auth.test.js]().
*   **Service Validation**: Ensuring SSE (Server-Sent Events) parsing from the `canvasAssistant` service correctly updates the UI state [frontend/src/tests/unit/services/canvasAssistant.test.js]().
*   **UI Components**: Using `jsdom` environments to test component rendering and event emission for critical elements like the `KonvaCanvasStage` [frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js]().

For detailed implementation details, see **[Frontend Tests](#8.2)**.

### Frontend Testing Entities
The following diagram maps frontend testing concepts to specific code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["State Management Tests"]
        B["Streaming UI Logic"]
        C["Canvas Rendering Logic"]
    end

    subgraph "Code Entity Space"
        A --> PS["Pinia Stores"]
        B --> TL["useCanvasAssistantTimeline"]
        C --> KC["KonvaCanvasStage"]
        
        PS -- "verified by" --> ST["auth.test.js"]
        TL -- "verified by" --> TT["useCanvasAssistantTimeline.test.js"]
        KC -- "verified by" --> CT["KonvaCanvasStage.test.js"]
    end
```
**Sources:** [frontend/src/tests/unit/stores/auth.test.js](), [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:6-6](), [frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js]()

---

## Core Test Patterns

### Canvas & Assistant Testing
Testing the `CanvasAssistant` involves mocking the `BaseChatModel` from LangChain to simulate tool calls and agent responses. Tests verify that the `AgentFactory` correctly binds tools without corrupting the `AsyncSession` [backend/tests/unit/test_canvas_assistant_agent_factory.py:15-23]().

### AI Provider Testing
Provider tests focus on the `ProviderFactory` and individual implementations (e.g., `SiliconFlow`, `CustomProvider`). They ensure that prompt normalization and image/video generation calls handle retries and backoff correctly [backend/src/services/visual_identity_service.py:125-127]().

### Authentication & Security
Integration tests verify the JWT flow, ensuring that `AuthGuard` and backend middleware correctly restrict access to protected resources like projects and API keys [specs/001-aicg-platform/tasks.md:15-22]().

**Sources:** [backend/tests/unit/test_canvas_assistant_agent_factory.py:15-40](), [backend/src/assistant/agent_factory.py:9-13](), [backend/src/services/visual_identity_service.py:125-130](), [specs/001-aicg-platform/tasks.md:15-22]()

---

# Page: Backend Tests

# Backend Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/docs/async_processing_setup_guide.md
- backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py
- backend/src/api/schemas/movie.py
- backend/src/assistant/agent_factory.py
- backend/src/assistant/service.py
- backend/src/assistant/tools/canvas_tools.py
- backend/src/assistant/workflow_service.py
- backend/src/models/movie.py
- backend/src/services/__init__.py
- backend/src/services/visual_identity_service.py
- backend/src/tasks/__init__.py
- backend/tests/conftest.py
- backend/tests/integration/test_api_key_deletion.py
- backend/tests/integration/test_projects.py
- backend/tests/integration/test_upload.py
- backend/tests/test_async_file_processing.py
- backend/tests/test_validation_script.py
- backend/tests/unit/test_canvas_assistant_agent_factory.py
- backend/tests/unit/test_canvas_assistant_service.py
- backend/tests/unit/test_canvas_assistant_tools.py
- backend/tests/unit/test_canvas_assistant_workflow_service.py
- frontend/package-lock.json
- frontend/src/components/canvas/assistant/CanvasAssistantHeader.vue
- frontend/src/composables/useCanvasAssistantTimeline.js
- frontend/src/main.js
- frontend/src/tests/unit/components/canvas/KonvaCanvasStage.test.js
- frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js
- specs/001-aicg-platform/tasks.md

</details>



This page details the backend testing infrastructure for the AICON platform. The test suite is built on `pytest` and utilizes asynchronous fixtures to handle database interactions and external service mocking. It covers everything from low-level text parsing to high-level AI Agent orchestration.

## 1. Test Infrastructure & Configuration

The backend testing environment is configured to support asynchronous execution and database isolation.

### 1.1. Pytest & Async Fixtures
The testing suite uses `pytest-asyncio` to manage asynchronous tests. Core fixtures are defined in `backend/tests/conftest.py` to provide:
*   **Database Isolation**: Each test run typically uses an in-memory SQLite database or a dedicated PostgreSQL test schema to ensure side-effects do not persist.
*   **Mocked Services**: Providers and storage clients are mocked to prevent actual API calls and cloud storage costs during unit testing.

### 1.2. Integration Test Patterns
Integration tests verify the interaction between multiple layers (API, Service, and Database).

*   **Canvas API**: Tests verify the lifecycle of canvas documents, including node creation, connection persistence, and snapshot rehydration.
*   **API Key Management**: Tests like `test_api_key_deletion.py` ensure that deleting a provider key correctly handles cascading effects, such as setting `api_key_id` to `NULL` in `movie_generation_history` [backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py:1-20]().

**Sources:** [backend/tests/conftest.py:1-50](), [backend/tests/integration/test_api_key_deletion.py:1-40]()

---

## 2. Canvas Assistant Testing

The Canvas Assistant is a complex system involving a LangGraph-based Agent, a tool-calling LLM, and a workflow orchestrator. Testing focuses on the deterministic behavior of the Agent's decision-making and tool execution.

### 2.1. Agent Factory & Tool Binding
The `CanvasAssistantAgentFactory` is responsible for assembling the LangGraph agent with the correct set of tools. Tests ensure that:
*   **Memory Management**: The `CanvasAssistantToolCallingChatModel` does not perform deep copies of the `AsyncSession`, which would break database transactions [backend/tests/unit/test_canvas_assistant_agent_factory.py:15-39]().
*   **Serialization**: UUIDs in the observation summary are correctly serialized to strings before being sent to the LLM to prevent payload errors [backend/tests/unit/test_canvas_assistant_agent_factory.py:42-90]().

### 2.2. Workflow Service Tests
The `CanvasAssistantWorkflowService` manages the high-level cinematic pipeline (Script -> Character -> Storyboard -> Keyframe -> Video).

| Test Case | Purpose | File Reference |
| :--- | :--- | :--- |
| `test_prepare_script_requires_old_workflow_fields` | Validates that the script generation fails if required fields (idea, style, etc.) are missing. | [backend/tests/unit/test_canvas_assistant_workflow_service.py:28-48]() |
| `test_prepare_script_generates_script_node` | Verifies that a successful LLM response results in a "script" node being created on the canvas. | [backend/tests/unit/test_canvas_assistant_workflow_service.py:51-101]() |
| `test_prepare_workflow_from_script_creates_chain` | Ensures that the service can automatically derive characters and storyboards from an existing script node. | [backend/tests/unit/test_canvas_assistant_workflow_service.py:163-195]() |

**Workflow Data Flow Diagram**

```mermaid
graph TD
    subgraph "CanvasAssistantWorkflowService"
        A["prepare_script()"] --> B{"Check Missing Fields"}
        B -- "Missing" --> C["Return Error + missing_fields"]
        B -- "Complete" --> D["Call ProviderFactory.create()"]
        D --> E["Extract JSON via _extract_json_payload()"]
        E --> F["CanvasService.create_item()"]
        F --> G["CanvasService.create_connection()"]
    end
    
    subgraph "Entities"
        H["MovieScript"]
        I["MovieCharacter"]
        J["MovieShot"]
    end

    F -.-> H
    G -.-> I
```
**Sources:** [backend/src/assistant/workflow_service.py:127-196](), [backend/tests/unit/test_canvas_assistant_workflow_service.py:1-163]()

---

## 3. Visual Identity & Provider Tests

Tests for visual consistency ensure that the AI Director can generate stable characters and environment-matched keyframes.

### 3.1. Visual Identity Service
The `VisualIdentityService` is tested for its ability to build complex prompts that include character references and previous shot context.
*   **Keyframe Worker**: Tests verify `_generate_keyframe_worker` correctly fetches `previous_keyframe_url` to maintain visual continuity [backend/src/services/visual_identity_service.py:32-85]().
*   **History Logging**: Every generation must result in a `MovieGenerationHistory` record with the correct `resource_type` (e.g., `shot_keyframe`) [backend/src/services/visual_identity_service.py:141-155]().

### 3.2. Custom Provider Implementation
Unit tests for `CustomProvider` (used for Gemini and other OpenAI-compatible APIs) focus on:
*   **Prompt Formatting**: Ensuring system prompts and user messages are correctly mapped to the provider's specific API schema.
*   **Error Handling**: Verifying retry logic and backoff strategies when AI providers return rate limits or transient errors.

**Sources:** [backend/src/services/visual_identity_service.py:1-165](), [backend/src/models/movie.py:18-69]()

---

## 4. Frontend-Backend Contract Tests

While technically frontend tests, these Vitest suites validate the backend's event-stream contract for the Canvas Assistant.

### 4.1. Event Log Reducer
The `reduceCanvasAssistantEventLog` function in `useCanvasAssistantTimeline.js` is tested to ensure it can parse SSE (Server-Sent Events) from the backend into a UI-renderable timeline.

*   **Thinking Buffers**: Verifies that `thinking` chunks from the LLM are concatenated correctly [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:13-24]().
*   **Tool Execution**: Ensures that `tool` events update the status of activity items and trigger `refreshRequest` if the backend indicates the canvas state has mutated [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:59-68]().
*   **Interrupt Handling**: Validates that `interrupt` events correctly pause the UI and display confirmation cards [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:26-34]().

**Agent SSE to UI State Mapping**

```mermaid
graph LR
    subgraph "Backend: CanvasAssistantService"
        SSE["SSE Stream"] -- "kind: thinking" --> P1["_extract_message_content"]
        SSE -- "kind: tool" --> P2["Tool Result"]
        SSE -- "kind: interrupt" --> P3["AgentInterrupt"]
    end

    subgraph "Frontend: useCanvasAssistantTimeline"
        P1 --> T["thinkingBuffer"]
        P2 --> A["activities[]"]
        P3 --> I["pendingInterrupt"]
    end

    T --> UI["CanvasAssistantTimeline.vue"]
    A --> UI
    I --> UI
```
**Sources:** [frontend/src/composables/useCanvasAssistantTimeline.js:71-190](), [frontend/src/tests/unit/composables/useCanvasAssistantTimeline.test.js:1-140]()

---

## 5. Summary of Test Coverage

| Component | Test Type | Key Entity / Function |
| :--- | :--- | :--- |
| **Auth** | Integration | `JWT Authentication Middleware` |
| **Project** | Integration | `Project CRUD & MinIO Storage` |
| **Canvas** | Unit/Integration | `CanvasAssistantAgentFactory`, `CanvasService` |
| **Movie** | Unit | `VisualIdentityService`, `MovieGenerationHistory` |
| **Assistant** | Contract | `reduceCanvasAssistantEventLog` |

**Sources:** [specs/001-aicg-platform/tasks.md:128-131](), [backend/src/models/movie.py:30-65]()

---

# Page: Frontend Tests

# Frontend Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/v1/canvas.py
- backend/src/services/canvas.py
- backend/tests/integration/test_canvas_api.py
- frontend/src/components/canvas/KonvaCanvasStage.vue
- frontend/src/composables/useCanvasEditor.js
- frontend/src/tests/unit/composables/useCanvasEditor.test.js
- frontend/src/tests/unit/services/canvasAssistant.test.js
- frontend/src/tests/unit/stores/auth-session.test.js
- frontend/src/tests/unit/stores/auth.test.js
- frontend/src/tests/unit/utils/canvasGenerationHistory.test.js
- frontend/src/tests/unit/utils/canvasGenerationPayload.test.js
- frontend/src/views/canvas/CanvasEditor.vue

</details>



The frontend testing suite for the AICON platform is built on **Vitest** and utilizes the `jsdom` environment to simulate browser behavior. The tests focus on core business logic encapsulated in Vue composables, state management in Pinia stores, and complex data transformations in utility functions. This ensures the reliability of the Infinite Canvas, AI Assistant, and authentication flows.

## Test Infrastructure Setup

The frontend uses Vitest with a focus on unit testing composables and services.
*   **Environment**: `jsdom` is used for DOM-related tests [frontend/src/tests/unit/composables/useCanvasEditor.test.js:2]().
*   **Mocking**: Extensive use of `vi.mock` for external services like `canvasService` [frontend/src/tests/unit/composables/useCanvasEditor.test.js:10-21]() and `authService` [frontend/src/tests/unit/stores/auth.test.js:10-19]().
*   **Mounting Pattern**: Composables are tested by mounting them within a dummy Vue component to ensure they correctly interact with the Vue lifecycle [frontend/src/tests/unit/composables/useCanvasEditor.test.js:23-41]().

## Canvas Editor & Generation Composables

The `useCanvasEditor` composable is the primary state manager for the Infinite Canvas. Tests verify its ability to handle complex node operations and state persistence.

### Key Logic Tested
*   **Item Merging**: Ensuring that updating a node correctly replaces state without leaving stale data (e.g., clearing old error messages when a generation succeeds) [frontend/src/tests/unit/composables/useCanvasEditor.test.js:48-93]().
*   **Batch Operations**: Verifying that `removeItems` triggers a single API call and cleans up associated connections in the local state [frontend/src/tests/unit/composables/useCanvasEditor.test.js:95-185]().
*   **Default State Initialization**: Ensuring new nodes (Image/Video) are created with correct default aspect ratios and generation configurations [frontend/src/tests/unit/composables/useCanvasEditor.test.js:187-234]().

### Data Flow: Canvas Editor State Management
The following diagram illustrates how `useCanvasEditor` interacts with the API and local state.

Title: Canvas Editor State Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User deletes multiple nodes"]
    end

    subgraph "Code Entity Space"
        Composable["useCanvasEditor.js"]
        Service["canvasService.js"]
        API["/api/v1/canvas-documents/{id}/items/batch-delete"]
        
        UserAction --> Composable
        Composable -- "setSelections(['item-1', 'item-2'])" --> Composable
        Composable -- "removeItems(['item-1', 'item-2'])" --> Service
        Service -- "deleteItems(docId, itemIds)" --> API
        API -- "Success" --> Composable
        Composable -- "Filter items.value & connections.value" --> LocalState["Vue Reactive State"]
    end
```
Sources: [frontend/src/composables/useCanvasEditor.js:53-235](), [frontend/src/tests/unit/composables/useCanvasEditor.test.js:95-185]().

## Canvas Assistant & SSE Parsing

The `canvasAssistantService` handles real-time communication with the AI Agent via Server-Sent Events (SSE). Tests validate the normalization of the agent protocol into frontend-friendly event types.

### Event Normalization
Tests verify that raw SSE strings are parsed into structured objects:
*   `agent.session.started` -> `kind: 'session'` [frontend/src/tests/unit/services/canvasAssistant.test.js:41-67]().
*   `agent.thinking.delta` -> `kind: 'thinking'` [frontend/src/tests/unit/services/canvasAssistant.test.js:42-71]().
*   `agent.tool.call` -> `kind: 'tool'` [frontend/src/tests/unit/services/canvasAssistant.test.js:43-75]().
*   `agent.interrupt.requested` -> `kind: 'interrupt'` [frontend/src/tests/unit/services/canvasAssistant.test.js:45-86]().

### Tool Effects
The service preserves "effects" (e.g., `mutated: true`) from tool results, which signals the UI to refresh the canvas graph [frontend/src/tests/unit/services/canvasAssistant.test.js:90-122]().

Sources: [frontend/src/tests/unit/services/canvasAssistant.test.js:31-150]().

## Store & Session Tests

### Auth Store
The `authStore` manages user sessions and JWT tokens. Tests cover:
*   **Persistence**: Recovery of tokens from `localStorage` on initialization [frontend/src/tests/unit/stores/auth.test.js:50-59]().
*   **Error Handling**: Automatic logout and state clearing upon receiving a `401 Unauthorized` response from `getCurrentUser` [frontend/src/tests/unit/stores/auth.test.js:187-202]().
*   **Loading States**: Proper toggling of the `loading` flag during asynchronous login/register actions [frontend/src/tests/unit/stores/auth.test.js:117-133]().

### Session Utilities
A dedicated test suite for `shouldLogoutOnCurrentUserError` ensures that only specific HTTP status codes (401) trigger a session termination, while network errors or 500 errors preserve the current token [frontend/src/tests/unit/stores/auth-session.test.js:8-24]().

Sources: [frontend/src/tests/unit/stores/auth.test.js:30-242](), [frontend/src/tests/unit/stores/auth-session.test.js:1-25]().

## Utility & Payload Tests

These tests focus on pure functions that transform data between the UI and the API.

### Canvas Generation History
`buildCanvasHistoryEntries` is tested to ensure it filters out failed generations from the history drawer, providing a clean list of "active" or "selectable" past results for the user [frontend/src/tests/unit/utils/canvasGenerationHistory.test.js:4-50]().

### Canvas Generation Payload
`buildCanvasGenerationPayload` ensures that the configuration sent to the backend is complete:
*   **Aspect Ratio**: Defaults to `16:9` if not specified for images or videos [frontend/src/tests/unit/utils/canvasGenerationPayload.test.js:5-24](), [frontend/src/tests/unit/utils/canvasGenerationPayload.test.js:79-98]().
*   **Reference Resolution**: Correctly maps resolved "mentions" (links to other nodes) into `reference_image_urls` for multi-modal generation [frontend/src/tests/unit/utils/canvasGenerationPayload.test.js:48-77]().

Title: Generation Payload Construction
```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["'A camera push in'"]
        Mention["@ImageNode1"]
    end

    subgraph "Code Entity Space"
        Util["buildCanvasGenerationPayload.js"]
        Item["CanvasItem (Video)"]
        Resolved["ResolvedMention"]
        Payload["API Request Payload"]

        Item -- "prompt: Prompt" --> Util
        Resolved -- "object_key: 'uploads/ref.png'" --> Util
        Util -- "options.aspect_ratio: '16:9'" --> Payload
        Util -- "options.reference_image_urls: ['uploads/ref.png']" --> Payload
    end
```
Sources: [frontend/src/tests/unit/utils/canvasGenerationPayload.test.js:1-100](), [frontend/src/utils/canvasGenerationPayload.js:1-50]().

## Summary of Frontend Test Coverage

| Category | File / Module | Key Functions Tested |
| :--- | :--- | :--- |
| **Composables** | `useCanvasEditor.js` | `loadDocument`, `removeItems`, `updateItem`, `createItem` |
| **Services** | `canvasAssistant.js` | `chat` (SSE parsing), `resume` (interrupt handling) |
| **Stores** | `auth.js` | `login`, `getCurrentUser`, `logout`, `token` persistence |
| **Utilities** | `canvasGenerationPayload.js` | `buildCanvasGenerationPayload` (aspect ratio & mentions) |
| **Utilities** | `canvasGenerationHistory.js` | `buildCanvasHistoryEntries` (filtering failed tasks) |

Sources: [frontend/src/tests/unit/composables/useCanvasEditor.test.js:1-235](), [frontend/src/tests/unit/services/canvasAssistant.test.js:1-150](), [frontend/src/tests/unit/stores/auth.test.js:1-242](), [frontend/src/tests/unit/utils/canvasGenerationPayload.test.js:1-100]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.production.example
- README.md
- backend/Dockerfile
- backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py
- backend/scripts/test_video_concatenation.py
- backend/src/api/schemas/movie.py
- backend/src/api/v1/canvas.py
- backend/src/api/v1/canvas_assistant.py
- backend/src/api/v1/movie_characters.py
- backend/src/api/v1/prompt.py
- backend/src/core/config.py
- backend/src/models/movie.py
- backend/src/services/api_key.py
- backend/src/services/canvas.py
- backend/src/services/movie_character_service.py
- backend/src/services/movie_prompts.py
- backend/src/services/movie_video_service.py
- backend/src/services/project_processing.py
- backend/src/services/prompt.py
- backend/src/services/provider/custom_provider.py
- backend/src/services/text_parser.py
- backend/src/services/transition_service.py
- backend/src/services/video_synthesis.py
- backend/src/services/visual_identity_service.py
- backend/src/tasks/movie.py
- backend/src/utils/__init__.py
- backend/src/utils/ffmpeg_utils.py
- backend/src/utils/file_handlers.py
- backend/src/utils/text_utils.py
- backend/tests/integration/test_api_key_deletion.py
- backend/tests/integration/test_canvas_api.py
- backend/tests/unit/test_text_parser.py
- docker-compose.prod.yml
- docker-compose.yml
- docs/build-and-publish.md
- frontend/Dockerfile
- frontend/src/components/canvas/KonvaCanvasStage.vue
- frontend/src/components/canvas/assistant/CanvasAssistant.vue
- frontend/src/components/canvas/assistant/CanvasAssistantMessageItem.vue
- frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue
- frontend/src/components/studio/CharacterPanel.vue
- frontend/src/components/studio/TransitionPanel.vue
- frontend/src/composables/useCanvasEditor.js
- frontend/src/composables/useCharacterWorkflow.js
- frontend/src/services/canvasAssistant.js
- frontend/src/services/movie.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistant.test.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistantMessageItem.test.js
- frontend/src/tests/unit/composables/useCanvasEditor.test.js
- frontend/src/tests/unit/views/canvas/CanvasEditor.test.js
- frontend/src/views/canvas/CanvasEditor.vue
- frontend/src/views/studio/DirectorEngine.vue
- frontend/src/views/studio/MovieStudio.vue

</details>



This page provides a comprehensive technical glossary of terms, domain-specific vocabulary, and architectural concepts used within the AICON platform. It serves as a bridge between high-level functional requirements and the underlying code implementation.

## 1. Domain Vocabulary (Chinese to English)

| Chinese Term | English Translation | Code Entity / Context | Definition |
| :--- | :--- | :--- | :--- |
| **分镜 (Fēnjìng)** | **Shot** | `MovieShot` [backend/src/models/movie.py:102-125]() | A discrete cinematic unit, usually 8 seconds in length, representing a specific camera view and action. |
| **关键帧 (Guānjiànzhì)** | **Keyframe** | `keyframe_url` [backend/src/models/movie.py:117-117]() | A static image generated to represent the visual state of a Shot, used as a reference for video interpolation. |
| **过渡视频 (Guòdù)** | **Transition** | `MovieShotTransition` [backend/src/models/movie.py:127-147]() | An AI-generated video segment that smoothly interpolates between two consecutive Shots. |
| **三视图 (Sānshìtú)** | **Three-View Sheet** | `generate_character_references` [backend/src/services/visual_identity_service.py:174-200]() | A character design sheet showing the front, profile, and back views to maintain visual consistency. |
| **图文说 (Túwénshuō)** | **Picture Narration** | `DirectorEngine.vue` [frontend/src/views/studio/DirectorEngine.vue:1-10]() | A workflow where text is converted into a slideshow-style video with AI-generated images and TTS audio. |
| **角色一致性** | **Character Consistency** | `VisualIdentityService` [backend/src/services/visual_identity_service.py:165-173]() | The technical process of using reference images (avatars/sheets) to ensure characters look the same across shots. |

---

## 2. Core Architectural Concepts

### 2.1. Movie Studio Pipeline (7-Step Production)
The Movie Studio follows a linear progression of tasks to transform text into a final cinematic video. This is managed primarily via `MovieStudio.vue` [frontend/src/views/studio/MovieStudio.vue:35-115]() and coordinated by the `movie` Celery tasks.

1.  **Character Extraction**: LLM identifies characters and their traits from the chapter text.
2.  **Scene Extraction**: Chapter text is split into high-density cinematic scenes based on time/location shifts.
3.  **Shot Decomposition**: Scenes are broken down into 8-second segments with start/end visual states.
4.  **Scene Image Generation**: Establishing shots for environments (no humans).
5.  **Keyframe Generation**: Visualizing the specific action/characters within a shot.
6.  **Transition Synthesis**: Generating the video motion between keyframes.
7.  **Final Composition**: Merging all assets into a single MP4 with BGM and subtitles.

### 2.2. Infinite Canvas Graph
A non-linear workspace where content is represented as nodes (`CanvasItem`) and dependencies as edges (`CanvasConnection`).

*   **Lite Snapshot**: To optimize performance, the canvas initially loads a "lite" version of nodes [frontend/src/composables/useCanvasEditor.js:206-213](), fetching full details (like large prompts) only when a node is selected [frontend/src/composables/useCanvasEditor.js:183-200]().
*   **Dirty State & Persistence**: Changes are debounced and automatically persisted to the backend via `schedulePersist` [frontend/src/composables/useCanvasEditor.js:168-181]().

---

## 3. Key Technical Components

### 3.1. Provider Abstraction Layer
AICON uses a factory pattern to handle multiple AI backends (OpenAI, SiliconFlow, Google Veo, etc.).

*   **BaseLLMProvider**: The interface defining `completions`, `generate_image`, and `generate_audio` [backend/src/services/provider/custom_provider.py:14-24]().
*   **CustomProvider**: A "pure" wrapper for SiliconFlow and compatible gateways, handling concurrency via semaphores [backend/src/services/provider/custom_provider.py:35-50]().
*   **API Key Encryption**: API keys are encrypted at rest and managed via `APIKeyService` [backend/src/services/api_key.py:46-55]().

### 3.2. Data Flow: From Prompt to Asset
This diagram illustrates how a user request in the "Natural Language Space" flows through the "Code Entity Space" to become a stored asset.

**Diagram: Prompt Generation & Asset Storage Flow**
```mermaid
graph TD
    User["User (UI)"] -- "Triggers Generation" --> CE["CanvasEditor.vue / DirectorEngine.vue"]
    CE -- "POST /v1/generate" --> AS["ImageService / AudioService"]
    AS -- "Uses" --> PF["ProviderFactory"]
    PF -- "Instantiates" --> CP["CustomProvider (SiliconFlow/OpenAI)"]
    CP -- "API Call" --> ExternalAI["External AI Provider (LLM/SDXL/TTS)"]
    ExternalAI -- "Returns Base64/URL" --> CP
    CP -- "Returns Data" --> AS
    AS -- "extract_and_upload_image" --> SC["StorageClient (MinIO)"]
    SC -- "Stores" --> MinIO[("MinIO Object Storage")]
    AS -- "Saves Metadata" --> DB[("PostgreSQL (GenerationHistory)")]
```
**Sources:** [backend/src/services/provider/custom_provider.py:51-78](), [backend/src/services/visual_identity_service.py:129-140](), [frontend/src/composables/useCanvasGeneration.js]()

---

### 3.3. Movie Studio State Machine
The production of a movie involves complex dependencies. The following diagram maps the code entities involved in the transition from raw text to video shots.

**Diagram: Movie Studio Data Dependency Graph**
```mermaid
graph LR
    subgraph "Text Parsing"
        Chapter["Chapter (Model)"] -- "SceneService.extract_scenes" --> Scene["MovieScene (Model)"]
    end

    subgraph "Visual Identity"
        Scene -- "StoryboardService.extract_shots" --> Shot["MovieShot (Model)"]
        Shot -- "KeyframePromptBuilder" --> KFP["Keyframe Prompt"]
        KFP -- "VisualIdentityService" --> KF["Keyframe (URL)"]
    end

    subgraph "Video Synthesis"
        KF -- "TransitionService" --> MST["MovieShotTransition (Model)"]
        MST -- "VideoSynthesisService" --> FinalVideo["Final MP4"]
    end

    Character["MovieCharacter"] -- "Reference" --> KF
```
**Sources:** [backend/src/services/scene_service.py](), [backend/src/services/storyboard_service.py](), [backend/src/services/transition_service.py](), [backend/src/models/movie.py:102-147]()

---

## 4. Abbreviations & Symbols

| Abbreviation | Full Name | Context |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Used in `CanvasAssistant` for streaming AI chat responses [backend/src/api/v1/canvas_assistant.py](). |
| **BGM** | Background Music | Audio tracks managed in `MovieVideoService` for final composition. |
| **TTS** | Text-to-Speech | Audio generation via `AudioService` using providers like OpenAI `tts-1`. |
| **ASR** | Automatic Speech Recognition | Used for generating subtitles (Whisper) in the Picture Narration workflow. |
| **JWT** | JSON Web Token | Authentication mechanism for API access (7-day expiry) [README.md:209-209](). |
| **ORM** | Object-Relational Mapping | SQLAlchemy usage for mapping Python classes to PostgreSQL tables. |

---

## 5. Implementation Pointers

*   **Task Management**: Background tasks are defined in `backend/src/tasks/` (e.g., `movie.py` [backend/src/tasks/movie.py:12-18]()).
*   **Storage Abstraction**: All file interactions go through `StorageClient` [backend/src/utils/storage.py](), which handles MinIO buckets and presigned URLs.
*   **Prompt Management**: Complex LLM prompts for movie logic are centralized in `MoviePromptTemplates` [backend/src/services/movie_prompts.py:6-96]().
*   **Canvas State**: The frontend uses `useCanvasEditor` [frontend/src/composables/useCanvasEditor.js:53-64]() to manage the reactive state of nodes and connections before syncing to the database.

**Sources:**
*   [README.md:35-93]()
*   [backend/src/services/provider/custom_provider.py:14-36]()
*   [backend/src/services/api_key.py:20-63]()
*   [backend/src/models/movie.py:102-147]()
*   [frontend/src/views/studio/MovieStudio.vue:35-115]()
*   [frontend/src/composables/useCanvasEditor.js:5-51]()