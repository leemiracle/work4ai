# Page: AI Story Platform Overview

# AI Story Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- image.png
- image2.png

</details>



## Purpose and Scope

This page provides a high-level introduction to the AI Story platform, an AI-driven video content generation system. It covers the platform's purpose, overall architecture, core components, and the five-stage video generation pipeline. For detailed information on specific subsystems, see:
- System architecture details: [System Architecture](#2)
- Frontend implementation: [Frontend Application](#3)
- Backend API specifics: [Backend API](#4)
- Pipeline stage processors: [Pipeline Stage Processors](#5)
- AI model integration: [AI Model Integration](#6)

## What is AI Story Platform?

AI Story is an automated video generation platform that transforms story concepts into complete video projects. Users input a story theme, and the system orchestrates multiple AI services to produce script rewrites, storyboards, images, camera movements, and final video clips. The output integrates with JianyingPro video editor for final editing and export.

The platform operates as a distributed system with:
- **Web Interface**: Vue 2 single-page application for project management
- **REST API**: Django backend with JWT authentication
- **Task Processing**: Celery workers executing AI workflows asynchronously
- **Real-time Updates**: WebSocket and Server-Sent Events for progress notifications
- **External AI Integration**: OpenAI, Claude, Stable Diffusion, Runway, Pika APIs
- **Video Editor Export**: Native JianyingPro project file generation

**Sources**: [README.md:1-186](), [AGENTS.md:1-22]()

## System Architecture Overview

```mermaid
graph TB
    subgraph Client["Client Layer"]
        Browser["Vue 2 SPA<br/>localhost:3000<br/>frontend/src/"]
    end
    
    subgraph Backend["Backend Services (localhost:8000)"]
        Django["Django Application<br/>config/settings/<br/>apps/projects/<br/>apps/ai_models/"]
        CeleryWorker["Celery Workers<br/>config/celery.py<br/>core/pipeline/"]
        CeleryBeat["Celery Beat<br/>Scheduled Tasks"]
    end
    
    subgraph Data["Data Layer"]
        Redis["Redis (5 Databases)<br/>DB0: Celery Broker<br/>DB1: Celery Results<br/>DB2: Pub/Sub<br/>DB3: Channels<br/>DB4: Django Cache"]
        SQLite["SQLite Database<br/>backend/db.sqlite3<br/>Django ORM Models"]
        Storage["File Storage<br/>storage/projects/<br/>Generated Media"]
    end
    
    subgraph External["External AI Services"]
        OpenAI["OpenAI API<br/>core.ai_client.openai_client"]
        Claude["Claude API<br/>core.ai_client.claude_client"]
        SD["Stable Diffusion<br/>core.ai_client.text2image_client"]
        Runway["Runway API<br/>core.ai_client.image2video_client"]
        MockServices["Mock Clients<br/>core.ai_client.mock_*"]
    end
    
    subgraph Export["Export Integration"]
        JianYing["JianyingPro<br/>core.services.jianying_draft_generator"]
    end
    
    Browser -->|"HTTP/REST<br/>WebSocket"| Django
    Django -->|"Enqueue Tasks<br/>apply_async()"| CeleryWorker
    CeleryWorker -->|"Task Queue<br/>Result Backend"| Redis
    Django -->|"Cache/Pub-Sub<br/>Channels"| Redis
    Django -->|"ORM<br/>QuerySet"| SQLite
    Django -->|"Write Media"| Storage
    CeleryWorker -->|"Write Media"| Storage
    CeleryWorker -->|"API Calls<br/>execute()"| OpenAI
    CeleryWorker -->|"API Calls"| Claude
    CeleryWorker -->|"API Calls"| SD
    CeleryWorker -->|"API Calls"| Runway
    CeleryWorker -->|"Development/Test"| MockServices
    Django -->|"generate_draft()"| JianYing
    Storage -->|"Read Videos"| JianYing
```

This diagram maps platform components to specific code locations. The `frontend/src/` directory contains Vue components and Vuex store modules, while `backend/` separates configuration (`config/`), domain apps (`apps/`), and shared core logic (`core/`).

**Sources**: [README.md:1-186](), High-level system diagrams

## Core Components

### Frontend Application (`frontend/src/`)

| Component | Path | Purpose |
|-----------|------|---------|
| Project List View | `views/ProjectList.vue` | Display, filter, and manage projects |
| Project Detail View | `views/ProjectDetail.vue` | Edit project and execute pipeline stages |
| Stage Content Component | `components/StageContent.vue` | Reusable stage execution and display |
| Vuex Store | `store/modules/projects.js` | State management for projects |
| WebSocket Client | `utils/wsClient.js` | Real-time progress updates |
| JianyingDraft Button | `components/JianyingDraftButton.vue` | Trigger draft generation |

The frontend communicates with the backend via HTTP REST endpoints and WebSocket connections. See [Frontend Application](#3) for detailed component documentation.

**Sources**: Frontend component architecture diagram

### Backend Application (`backend/`)

| Component | Path | Purpose |
|-----------|------|---------|
| Project ViewSet | `apps/projects/views.py:ProjectViewSet` | REST API endpoints for projects |
| Stage Models | `apps/projects/models.py:ProjectStage` | Stage state persistence |
| Pipeline Processors | `core/pipeline/` | Stage execution logic |
| Celery Tasks | `apps/projects/tasks.py` | Async task definitions |
| AI Client Factory | `core/ai_client/__init__.py:create_ai_client()` | Create AI service clients |
| Model Providers | `apps/ai_models/models.py:ModelProvider` | AI service configuration |
| Prompt Templates | `apps/ai_models/models.py:PromptTemplate` | Jinja2 prompt templates |
| Jianying Service | `core/services/jianying_draft_generator.py:JianyingDraftGenerator` | Export draft projects |

The Django application uses Django REST Framework for API endpoints with JWT authentication. See [Backend API](#4) for API documentation.

**Sources**: [AGENTS.md:4-5]()

### Task Processing (`config/celery.py`, `core/pipeline/`)

```mermaid
graph LR
    API["ProjectViewSet<br/>execute_stage()"]
    Task["Celery Task<br/>execute_stage_task()"]
    Processor["StageProcessor<br/>execute()"]
    
    API -->|"apply_async()"| Task
    Task -->|"Instantiate<br/>get_processor()"| Processor
    Processor -->|"Publish Events<br/>publish_stage_update()"| Redis["Redis DB2<br/>Pub/Sub"]
    Redis -->|"WebSocket<br/>Channels Layer"| Client["WebSocket Client<br/>wsClient.js"]
    
    Processor -->|"AI API Calls<br/>client.execute()"| AI["AI Services<br/>create_ai_client()"]
```

The task processing layer executes pipeline stages asynchronously. Each stage processor inherits from `StageProcessor` base class and implements the `execute()` method. See [Pipeline Stage Processors](#5) for processor implementations.

**Sources**: Real-time communication architecture diagram, [backend/config/celery.py]()

### Data Persistence

| Database | Purpose | Access Pattern |
|----------|---------|----------------|
| **SQLite** | Application data, Django ORM models | `Project`, `ProjectStage`, `ModelProvider`, `PromptTemplate` models |
| **Redis DB0** | Celery task broker | Task queue for `apply_async()` |
| **Redis DB1** | Celery result backend | Task results from AsyncResult |
| **Redis DB2** | Pub/Sub messaging | `publish_stage_update()` events |
| **Redis DB3** | Django Channels | WebSocket layer for real-time updates |
| **Redis DB4** | Django cache | Cache framework, session storage |
| **File Storage** | Generated media files | `storage/projects/{project_id}/` directories |

Redis database separation prevents namespace collisions between subsystems. See [Redis Database Allocation](#8.2) for detailed configuration.

**Sources**: System architecture diagrams, [backend/config/settings/base.py]()

## Five-Stage Video Generation Pipeline

The platform implements a five-stage pipeline where each stage processes input data and produces output for the next stage:

```mermaid
graph LR
    Input["User Input<br/>Project.original_topic"]
    
    subgraph Stage1["Stage 1: Rewrite"]
        S1["LLMStageProcessor<br/>stage_type='rewrite'<br/>rewrite_processor.py"]
    end
    
    subgraph Stage2["Stage 2: Storyboard"]
        S2["LLMStageProcessor<br/>stage_type='storyboard'<br/>storyboard_processor.py"]
    end
    
    subgraph Stage3["Stage 3: Image Generation"]
        S3["Text2ImageStageProcessor<br/>stage_type='image_generation'<br/>image_generation_processor.py"]
    end
    
    subgraph Stage4["Stage 4: Camera Movement"]
        S4["LLMStageProcessor<br/>stage_type='camera_movement'<br/>camera_movement_processor.py"]
    end
    
    subgraph Stage5["Stage 5: Video Generation"]
        S5["Image2VideoStageProcessor<br/>stage_type='video_generation'<br/>video_generation_processor.py"]
    end
    
    Input --> S1
    S1 -->|"output_data<br/>{enhanced_script}"| S2
    S2 -->|"output_data<br/>{scenes[]}"| S3
    S3 -->|"output_data<br/>{image_urls[]}"| S4
    S4 -->|"output_data<br/>{camera_params[]}"| S5
    S5 -->|"output_data<br/>{video_urls[]}"| Output["Complete Video<br/>JianyingDraft"]
```

### Stage Execution Flow

Each stage follows this execution pattern:

1. **Retrieve Stage Configuration**: Load `ProjectStage` model instance with `stage_type`, `status`, `input_data`, `output_data`
2. **Build Prompt**: Merge variables from `GlobalVariable`, `Project`, and previous stage output; render `PromptTemplate` using Jinja2
3. **Select AI Provider**: Use project's `model_config`, template's `model_provider`, or system default from `ModelProvider.objects.filter(is_default=True)`
4. **Execute AI Client**: Call `create_ai_client(provider).execute(prompt)` with streaming or batch mode
5. **Persist Results**: Save response to `ProjectStage.output_data`, update `status` to `completed` or `failed`
6. **Publish Events**: Emit `stage_update` events via Redis Pub/Sub for WebSocket clients

See [Video Generation Pipeline](#2.2) for detailed pipeline documentation and [LLM Stage Processor](#5.1) for implementation details.

**Sources**: Five-stage video generation pipeline diagram, [backend/core/pipeline/]()

### Stage State Management

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> processing: "execute_stage()"
    processing --> completed: "Success"
    processing --> failed: "Error"
    processing --> paused: "pause()"
    paused --> processing: "resume()"
    failed --> processing: "retry_stage()"
    completed --> processing: "rollback_stage()"
    
    note right of processing
        ProjectStage.status
        Updated by processor
        via update_stage_status()
    end note
```

The `ProjectViewSet` provides API endpoints for stage control:
- `execute_stage()`: Start stage execution via Celery task
- `pause()`: Set stage status to `paused`
- `resume()`: Continue paused stage
- `retry_stage()`: Re-execute failed stage
- `rollback_stage()`: Reset stage to earlier state

See [Project API Endpoints](#4.1) for API request/response formats.

**Sources**: Project management and state flow diagram, [backend/apps/projects/views.py]()

## Technology Stack

### Backend Stack

| Technology | Version | Purpose | Configuration |
|-----------|---------|---------|---------------|
| **Django** | 4.2+ | Web framework, ORM, admin interface | `config/settings/base.py` |
| **Django REST Framework** | 3.14+ | REST API implementation | `REST_FRAMEWORK` settings |
| **Celery** | 5.3+ | Asynchronous task queue | `config/celery.py` |
| **Redis** | 7.0+ | Broker, cache, pub/sub, channels | `CELERY_BROKER_URL`, `CHANNEL_LAYERS` |
| **SQLite** | 3.x | Database | `DATABASES['default']` |
| **Django Channels** | 4.0+ | WebSocket support | `ASGI_APPLICATION`, `CHANNEL_LAYERS` |

### Frontend Stack

| Technology | Version | Purpose | Configuration |
|-----------|---------|---------|---------------|
| **Vue.js** | 2.6+ | SPA framework | `frontend/package.json` |
| **Vuex** | 3.6+ | State management | `frontend/src/store/` |
| **Axios** | 1.x | HTTP client | `frontend/src/utils/request.js` |
| **Element UI** | 2.x | UI component library | `frontend/src/main.js` |
| **WebSocket** | Native | Real-time updates | `frontend/src/utils/wsClient.js` |

### External AI Services

| Service | Purpose | Client Implementation |
|---------|---------|---------------------|
| **OpenAI** | GPT models for LLM stages | `core/ai_client/openai_client.py:OpenAIClient` |
| **Claude** | Anthropic models for LLM stages | `core/ai_client/claude_client.py:ClaudeClient` |
| **Stable Diffusion** | Text-to-image generation | `core/ai_client/text2image_client.py` |
| **Runway** | Image-to-video generation | `core/ai_client/image2video_client.py:RunwayClient` |
| **Pika** | Alternative image-to-video | `core/ai_client/image2video_client.py:PikaClient` |
| **Mock APIs** | Development/testing | `core/ai_client/mock_*.py` |

**Sources**: [README.md:147-155](), [AGENTS.md:4-5]()

## Key Architectural Patterns

### Pipeline Pattern
The five-stage video generation implements the Pipeline (Chain of Responsibility) pattern. Each `StageProcessor` subclass (`LLMStageProcessor`, `Text2ImageStageProcessor`, `Image2VideoStageProcessor`) processes data and passes output to the next stage. This enables:
- Stage independence and reusability
- Easy addition of new stages
- Individual stage testing
- Pause/resume/retry at any stage

See [Video Generation Pipeline](#2.2) for implementation details.

**Sources**: Pipeline diagram, [backend/core/pipeline/base.py]()

### Factory Pattern
The `create_ai_client()` factory function ([core/ai_client/__init__.py]()) creates AI client instances based on `ModelProvider.executor_class` configuration. This implements Dependency Inversion Principle—the system depends on abstract client interfaces, not concrete implementations. Benefits:
- Easy addition of new AI services
- Runtime provider switching
- Mock services for testing
- Configuration-driven model selection

See [Model Provider System](#6.1) for configuration details.

**Sources**: AI model provider configuration diagram, [backend/core/ai_client/__init__.py]()

### Observer Pattern
Real-time progress updates use the Observer pattern via Redis Pub/Sub. Stage processors publish events (`publish_stage_update()`) to Redis channels, and WebSocket consumers subscribe to forward events to connected clients. This decouples event producers from consumers.

See [Real-time Communication](#2.3) for architecture details.

**Sources**: Real-time communication architecture diagram, [backend/apps/projects/tasks.py]()

### Template Method Pattern
The `StageProcessor` base class ([core/pipeline/base.py]()) defines the template for stage execution:
1. `_validate_input()` - Validate input data
2. `_build_prompt()` - Construct prompt from template
3. `_execute_ai_call()` - Call AI service
4. `_process_response()` - Parse and transform response
5. `_save_output()` - Persist results

Subclasses override specific methods while inheriting common execution flow. This ensures consistent error handling, logging, and state management across all stages.

**Sources**: [backend/core/pipeline/base.py]()

## Deployment Architecture

The platform deploys as Docker containers orchestrated by Docker Compose:

```mermaid
graph TB
    subgraph Docker["Docker Compose Services"]
        Frontend["frontend<br/>Node.js Dev Server<br/>Port 3000"]
        Backend["backend<br/>Django Application<br/>Port 8000"]
        CeleryWorker["celery_worker<br/>Celery Worker Process"]
        CeleryBeat["celery_beat<br/>Celery Beat Scheduler"]
        Redis["redis<br/>Redis Server<br/>Port 6379"]
    end
    
    subgraph Volumes["Docker Volumes"]
        Storage["storage/<br/>Persistent Media Files"]
        DB["backend/db.sqlite3<br/>SQLite Database"]
    end
    
    Frontend --> Backend
    Backend --> Redis
    CeleryWorker --> Redis
    CeleryBeat --> Redis
    Backend --> DB
    Backend --> Storage
    CeleryWorker --> Storage
```

### Quick Start Commands

```bash
# Start all services
docker-compose up -d

# Initialize database
docker-compose exec backend python manage.py migrate

# Create admin user
docker-compose exec backend python manage.py createsuperuser

# View logs
docker-compose logs -f backend celery_worker
```

Access points:
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/api/`
- Django Admin: `http://localhost:8000/admin/`
- WebSocket: `ws://localhost:8000/ws/`

See [Configuration & Settings](#8) for environment variable configuration and [Development & Testing](#9) for development workflows.

**Sources**: [README.md:11-31](), [AGENTS.md:7-9](), [docker-compose.yml]()

## Project Workflow Example

A typical user workflow demonstrates how components interact:

1. **Create Project**: User submits project via `ProjectViewSet.create()` with `original_topic="古代传说故事"`
2. **Execute Rewrite**: Frontend calls `POST /api/projects/{id}/execute_stage` with `stage_type=rewrite`
3. **Celery Task**: Backend enqueues `execute_stage_task.apply_async()` to Celery
4. **Stage Processing**: `LLMStageProcessor` renders prompt template, calls OpenAI API, saves enhanced script to `ProjectStage.output_data`
5. **Real-time Updates**: Worker publishes progress events to Redis, forwarded to WebSocket client
6. **Next Stage**: User executes storyboard stage, which reads rewrite output as input
7. **Continue Pipeline**: Repeat for image_generation, camera_movement, video_generation stages
8. **Export Draft**: User clicks "Generate Jianying Draft", triggering `JianyingDraftGenerator.create_draft()`
9. **Open in Editor**: Generated draft folder opens in JianyingPro for final editing

Each stage can be paused, retried on failure, or rolled back for adjustments. The WebSocket connection provides real-time feedback throughout the process.

**Sources**: [README.md:133-144](), High-level system diagrams

## Next Steps

This overview establishes the foundational architecture. For deeper understanding of specific subsystems:
- [System Architecture](#2) - Infrastructure, pipeline, and communication details
- [Frontend Application](#3) - Vue components and state management
- [Backend API](#4) - REST endpoints and execution modes
- [Pipeline Stage Processors](#5) - LLM, text-to-image, and image-to-video processors
- [AI Model Integration](#6) - Provider system, prompt templates, and mock APIs
- [JianyingPro Integration](#7) - Draft generation and export workflow
- [Configuration & Settings](#8) - Django settings and Redis configuration
- [Development & Testing](#9) - Setup, testing, and mock API usage

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/config/settings/base.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document describes the overall system architecture of the AI Story platform, showing how the frontend, backend, asynchronous task processing, data storage, and external AI services integrate to form a complete video generation system. It provides a high-level view of component interactions, deployment structure, and data flow patterns.

For detailed information about specific subsystems, see:
- Infrastructure setup and configuration: [Infrastructure Components](#2.1)
- Five-stage video generation workflow: [Video Generation Pipeline](#2.2)
- WebSocket, SSE, and Pub/Sub mechanisms: [Real-time Communication](#2.3)
- Backend API endpoints: [Backend API](#4)
- AI model integration: [AI Model Integration](#6)

---

## System Overview

The AI Story platform is a distributed system built on a three-tier architecture: a Vue.js single-page application frontend, a Django REST API backend, and a Celery-based asynchronous task processing layer. The system coordinates multiple AI services (OpenAI, Claude, Stable Diffusion, Runway, Pika) to execute a five-stage video generation pipeline.

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        Browser["Vue 2 SPA<br/>localhost:3000<br/>frontend/src/"]
    end
    
    subgraph BackendLayer["Backend Layer - Django"]
        DjangoAPI["Django REST API<br/>localhost:8000<br/>apps/projects/<br/>apps/prompts/<br/>apps/models/"]
        WebSocket["WebSocket Handler<br/>ASGI + Channels<br/>config/asgi.py"]
    end
    
    subgraph WorkerLayer["Worker Layer - Celery"]
        CeleryWorker["Celery Workers<br/>config/celery.py<br/>apps/projects/tasks.py"]
        CeleryBeat["Celery Beat<br/>Scheduler"]
    end
    
    subgraph DataLayer["Data Layer"]
        SQLite["SQLite Database<br/>db.sqlite3<br/>Django ORM Models"]
        Redis["Redis Server<br/>5 Databases:<br/>DB0: Broker<br/>DB1: Results<br/>DB2: Pub/Sub<br/>DB3: Channels<br/>DB4: Cache"]
        FileStorage["File Storage<br/>storage/<br/>images, videos"]
    end
    
    subgraph ExternalLayer["External Services"]
        AIServices["AI Service APIs<br/>OpenAI GPT<br/>Claude<br/>Stable Diffusion<br/>Runway<br/>Pika<br/>Mock APIs"]
    end
    
    subgraph OutputLayer["Output Integration"]
        JianYing["JianyingPro<br/>Video Editor<br/>Draft Export"]
    end
    
    Browser -->|"HTTP/REST<br/>JWT Auth"| DjangoAPI
    Browser -->|"WebSocket<br/>wss://"| WebSocket
    DjangoAPI -->|"Enqueue Tasks<br/>apply_async"| CeleryWorker
    CeleryWorker -->|"Task Queue<br/>CELERY_BROKER_URL"| Redis
    CeleryWorker -->|"Task Results<br/>CELERY_RESULT_BACKEND"| Redis
    DjangoAPI -->|"Cache<br/>CACHES['default']"| Redis
    WebSocket -->|"Channel Layer<br/>CHANNEL_LAYERS"| Redis
    CeleryWorker -->|"Pub/Sub Events<br/>REDIS_PUBSUB_URL"| Redis
    
    DjangoAPI -->|"Django ORM<br/>DATABASES['default']"| SQLite
    CeleryWorker -->|"Read/Write Models"| SQLite
    
    DjangoAPI -->|"Media Storage<br/>MEDIA_ROOT"| FileStorage
    CeleryWorker -->|"STORAGE_ROOT<br/>Generated Media"| FileStorage
    
    CeleryWorker -->|"API Calls<br/>core.ai_client.*"| AIServices
    
    DjangoAPI -->|"JianyingDraftService<br/>generate_jianying_draft"| JianYing
    FileStorage -->|"Video Files"| JianYing
```

**System Architecture Diagram**: This diagram shows the five primary layers of the AI Story platform and their communication patterns. Each layer is isolated with clear boundaries and well-defined interfaces.

Sources: [backend/config/settings/base.py:1-195](), [README.md:1-186](), [AGENTS.md:1-22]()

---

## Component Layers

### Client Layer

The client layer consists of a Vue 2 single-page application that provides the user interface for project management, stage execution monitoring, and result visualization. The frontend communicates with the backend via:
- **REST API**: HTTP requests with JWT authentication for CRUD operations
- **WebSocket**: Persistent connection for real-time progress updates

Key frontend modules:
- `frontend/src/views/` - Page components (`ProjectList.vue`, `ProjectDetail.vue`)
- `frontend/src/components/` - Reusable UI components (`StatusBadge`, `JianyingDraftButton`)
- `frontend/src/store/modules/projects.js` - Vuex state management
- `frontend/src/utils/wsClient.js` - WebSocket client utility

Sources: [README.md:26-29](), [AGENTS.md:4-5]()

### Backend Layer

The backend layer is a Django application providing:
- **REST API**: Implemented via Django REST Framework with ViewSets
- **ASGI Server**: Handles both HTTP and WebSocket connections
- **WebSocket Handler**: Django Channels for real-time bidirectional communication

The backend coordinates task execution but delegates heavy AI processing to Celery workers.

Key backend modules:
- `config/settings/base.py` - Django configuration including `INSTALLED_APPS`, `MIDDLEWARE`, `REST_FRAMEWORK`
- `apps/projects/views.py` - `ProjectViewSet` with endpoints for project management
- `apps/projects/models.py` - Django models: `Project`, `ProjectStage`, `Scene`
- `core/pipeline/` - Stage processor implementations

Sources: [backend/config/settings/base.py:18-128](), [AGENTS.md:3-5]()

### Worker Layer

The worker layer handles asynchronous, long-running AI operations using Celery:
- **Celery Workers**: Execute stage processing tasks (LLM calls, image generation, video generation)
- **Celery Beat**: Scheduled task management (currently minimal usage)

Task routing:
- Tasks are enqueued by Django views via `task.apply_async()`
- Workers consume tasks from Redis (`CELERY_BROKER_URL`)
- Results are stored in Redis (`CELERY_RESULT_BACKEND`)

Key worker modules:
- `config/celery.py` - Celery application configuration
- `apps/projects/tasks.py` - Task definitions: `execute_project_stage_task`, `generate_jianying_draft_task`

Sources: [backend/config/settings/base.py:134-142]()

### Data Layer

The data layer consists of multiple storage systems:

| Storage System | Purpose | Configuration | Location |
|---------------|---------|---------------|----------|
| **SQLite** | Application data (projects, stages, users, templates) | `DATABASES['default']` | `backend/db.sqlite3` |
| **Redis DB 0** | Celery task queue (broker) | `CELERY_BROKER_URL` | `redis://localhost:6379/0` |
| **Redis DB 1** | Celery task results | `CELERY_RESULT_BACKEND` | `redis://localhost:6379/1` |
| **Redis DB 2** | Pub/Sub for real-time events | `REDIS_PUBSUB_URL` | `redis://localhost:6379/2` |
| **Redis DB 3** | Django Channels layer | `CHANNEL_LAYERS` | `redis://localhost:6379/3` |
| **Redis DB 4** | Django cache | `CACHES['default']` | `redis://localhost:6379/4` |
| **File Storage** | Generated images and videos | `STORAGE_ROOT` | `storage/` |

The five-database Redis strategy prevents cross-contamination between subsystems. For example, flushing the cache (DB 4) does not affect active Celery tasks (DB 0) or WebSocket connections (DB 3).

Sources: [backend/config/settings/base.py:130-194](), [AGENTS.md:21]()

### External Services Layer

The platform integrates with multiple external AI service providers:
- **LLM Services**: OpenAI GPT models, Claude (Anthropic)
- **Text-to-Image**: Stable Diffusion, DALL-E
- **Image-to-Video**: Runway, Pika
- **Mock Services**: Mock implementations for development and testing

Each provider is represented by a `ModelProvider` database record with:
- `provider_type`: `llm`, `text2image`, or `image2video`
- `executor_class`: Python path to client implementation (e.g., `core.ai_client.openai_client.OpenAIClient`)
- `api_config`: JSON object with API keys and model names

The factory function `create_ai_client()` instantiates the appropriate client based on configuration.

Sources: [README.md:55-97]()

---

## Request Flow Patterns

### Synchronous Request Flow (CRUD Operations)

```mermaid
sequenceDiagram
    participant B as "Browser"
    participant D as "Django View<br/>(ProjectViewSet)"
    participant ORM as "Django ORM"
    participant DB as "SQLite<br/>(db.sqlite3)"
    
    B->>D: "GET /api/projects/"<br/>Authorization: Bearer token
    D->>ORM: "Project.objects.filter(user=...)"
    ORM->>DB: "SQL SELECT"
    DB-->>ORM: "Result Set"
    ORM-->>D: "QuerySet[Project]"
    D-->>B: "JSON Response<br/>{results: [...], count: N}"
    
    B->>D: "POST /api/projects/"<br/>JSON payload
    D->>ORM: "Project.objects.create(...)"
    ORM->>DB: "SQL INSERT"
    DB-->>ORM: "Success"
    ORM-->>D: "Project instance"
    D-->>B: "201 Created<br/>Project JSON"
```

**Synchronous Request Flow**: Standard REST API pattern for project CRUD operations. The Django view uses the ORM to interact with SQLite and returns JSON responses.

Sources: [backend/config/settings/base.py:78-83](), [backend/config/settings/base.py:114-128]()

### Asynchronous Task Flow (Stage Execution)

```mermaid
sequenceDiagram
    participant B as "Browser"
    participant DV as "Django View<br/>(execute_stage)"
    participant CT as "Celery Task<br/>(execute_project_stage_task)"
    participant RB as "Redis DB 0<br/>(Broker)"
    participant CW as "Celery Worker"
    participant SP as "Stage Processor<br/>(LLMStageProcessor)"
    participant AI as "AI Service<br/>(OpenAI/Claude/etc)"
    participant RP as "Redis DB 2<br/>(Pub/Sub)"
    participant WS as "WebSocket Consumer"
    
    B->>DV: "POST /api/projects/123/execute_stage<br/>{stage_type: 'rewrite'}"
    DV->>CT: "execute_project_stage_task.apply_async<br/>(project_id, stage_type)"
    CT->>RB: "Enqueue task<br/>serialized payload"
    DV-->>B: "200 OK<br/>{task_id, channel}"
    
    B->>WS: "WebSocket Connect<br/>subscribe to channel"
    
    RB->>CW: "Dequeue task"
    CW->>SP: "processor.process(input_data)"
    
    loop "AI Processing"
        SP->>AI: "API Request<br/>(stream=True)"
        AI-->>SP: "Response chunk"
        SP->>RP: "publish('progress', {...})"
        RP->>WS: "Broadcast to channel"
        WS-->>B: "WebSocket Message<br/>progress update"
    end
    
    SP-->>CW: "output_data"
    CW->>RB: "Store result<br/>CELERY_RESULT_BACKEND"
    CW->>RP: "publish('stage_complete')"
    RP->>WS: "Broadcast completion"
    WS-->>B: "WebSocket Message<br/>final status"
```

**Asynchronous Task Flow**: Stage execution pattern showing Celery task queueing, worker processing, and real-time progress updates via Redis Pub/Sub and WebSocket. This architecture decouples long-running AI operations from HTTP request lifecycles.

Sources: [backend/config/settings/base.py:134-154]()

---

## Five-Stage Video Generation Pipeline

The core business logic of the platform is a five-stage pipeline where each stage transforms its input to produce output for the next stage:

```mermaid
graph LR
    Input["User Input:<br/>original_topic<br/>or story text"]
    
    S1["Stage 1:<br/>rewrite<br/>LLMStageProcessor"]
    S2["Stage 2:<br/>storyboard<br/>LLMStageProcessor"]
    S3["Stage 3:<br/>image_generation<br/>Text2ImageStageProcessor"]
    S4["Stage 4:<br/>camera_movement<br/>LLMStageProcessor"]
    S5["Stage 5:<br/>video_generation<br/>Image2VideoStageProcessor"]
    
    Output["Complete Video:<br/>Draft Export"]
    
    Input --> S1
    S1 -->|"Enhanced<br/>script"| S2
    S2 -->|"Scene<br/>descriptions +<br/>image prompts"| S3
    S3 -->|"Generated<br/>images"| S4
    S4 -->|"Camera<br/>parameters"| S5
    S5 -->|"Video<br/>clips"| Output
```

**Video Generation Pipeline**: The five stages are `rewrite`, `storyboard`, `image_generation`, `camera_movement`, and `video_generation`. Each stage is implemented by a `StageProcessor` subclass in `core/pipeline/`. State for each stage is persisted in the `ProjectStage` model with fields: `status`, `input_data`, `output_data`, `error_message`, `retry_count`.

For detailed documentation of each processor and the pipeline execution flow, see [Video Generation Pipeline](#2.2).

Sources: [README.md:133-144]()

---

## Real-time Communication Architecture

The platform supports two mechanisms for real-time progress updates:

### WebSocket Communication (Primary)

1. Client connects to WebSocket endpoint
2. Client subscribes to project-specific channel (e.g., `project_123`)
3. Celery worker publishes progress events to Redis Pub/Sub (`REDIS_PUBSUB_URL`)
4. WebSocket consumer receives events via Django Channels (`CHANNEL_LAYERS`)
5. Consumer forwards events to connected clients

Configuration:
- WebSocket: `ASGI_APPLICATION = 'config.asgi.application'`
- Channels Layer: `CHANNEL_LAYERS['default']` uses Redis DB 3
- Pub/Sub: `REDIS_PUBSUB_URL` uses Redis DB 2

### SSE Streaming (Legacy)

1. Client makes long-lived HTTP GET request with `use_streaming=true`
2. Django view executes stage synchronously (no Celery)
3. Progress is yielded as Server-Sent Events (SSE)
4. Connection closes when stage completes

This mode is simpler but less scalable and not resilient to disconnections.

For detailed implementation of both mechanisms, see [Real-time Communication](#2.3).

Sources: [backend/config/settings/base.py:74-75](), [backend/config/settings/base.py:143-154](), [README.md:142-143]()

---

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Vue 2 + Vuex + Element UI | SPA user interface |
| **Backend API** | Django 4.2 + DRF | REST API server |
| **Task Queue** | Celery 5.x | Asynchronous task processing |
| **Message Broker** | Redis (DB 0) | Celery task queue |
| **Real-time** | Django Channels + Redis (DB 2-3) | WebSocket + Pub/Sub |
| **Database** | SQLite | Application data persistence |
| **File Storage** | Local filesystem (`storage/`) | Generated media files |
| **Authentication** | JWT (Simple JWT) | Token-based auth |
| **Deployment** | Docker Compose | Container orchestration |

The system uses Redis extensively with careful database separation:
- **DB 0**: Celery broker prevents task loss during cache flushes
- **DB 1**: Celery results separated from queue
- **DB 2**: Pub/Sub channels isolated for clean event routing
- **DB 3**: Channels layer isolated to prevent WebSocket interference
- **DB 4**: Django cache can be cleared without affecting other subsystems

Sources: [backend/config/settings/base.py:1-195](), [AGENTS.md:7-9]()

---

## Deployment Architecture

The platform is containerized using Docker Compose with four services:

```mermaid
graph TB
    subgraph DockerHost["Docker Host"]
        Frontend["frontend container<br/>Node.js + nginx<br/>Port 3000"]
        Backend["backend container<br/>Django + Gunicorn<br/>Port 8000"]
        Worker["celery container<br/>Celery Worker + Beat<br/>No exposed ports"]
        Redis["redis container<br/>Redis 7.x<br/>Port 6379"]
    end
    
    subgraph ExternalAccess["External Access"]
        User["User Browser"]
    end
    
    subgraph Volumes["Docker Volumes"]
        DBVolume["SQLite DB<br/>backend/db.sqlite3"]
        StorageVolume["Media Storage<br/>storage/"]
    end
    
    User -->|"HTTP :3000"| Frontend
    Frontend -->|"API Proxy :8000"| Backend
    Backend --> Redis
    Worker --> Redis
    Backend --> DBVolume
    Worker --> DBVolume
    Backend --> StorageVolume
    Worker --> StorageVolume
```

**Docker Compose Deployment**: The four containers share the same Docker network and use volume mounts for persistent data. The frontend container proxies API requests to the backend, avoiding CORS issues in production.

Development mode runs services locally without Docker:
- Backend: `python manage.py runserver`
- Celery: `celery -A config worker -l info`
- Frontend: `npm run dev`

Sources: [README.md:11-29](), [AGENTS.md:7-9]()

---

## Configuration Management

### Environment Variables

The system reads configuration from environment variables with sensible defaults:

```python
# Key environment variables from backend/config/settings/base.py
DJANGO_SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-dev-key-change-in-production')
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
```

In production, environment variables are set via Docker Compose or a `.env` file. In development, the `.env.example` file provides a template.

### Settings Module Hierarchy

Django settings use a hierarchical structure (though currently simplified to `base.py`):
- `config/settings/base.py` - Core settings shared across environments
- Future: `config/settings/development.py`, `config/settings/production.py`

Sources: [backend/config/settings/base.py:14-16](), [backend/config/settings/base.py:131-132](), [AGENTS.md:20-22]()

---

## Key Architectural Patterns

### Pipeline Pattern
The five-stage video generation workflow implements the Pipeline (Chain of Responsibility) pattern. Each `StageProcessor` has a standardized interface:
- `process(input_data)` - Main processing method
- `on_success(output_data)` - Success callback
- `on_failure(error)` - Error callback
- `on_pause()`, `on_resume()` - State management callbacks

### Factory Pattern
`create_ai_client(model_provider)` is a factory function that instantiates AI client implementations based on the `executor_class` field in the `ModelProvider` model. This implements Dependency Inversion: the system depends on abstractions (client interface) rather than concrete implementations.

### Pub/Sub Pattern
Real-time progress updates use the Publish/Subscribe pattern. Celery workers publish events to Redis channels, and WebSocket consumers subscribe to these channels to forward updates to connected clients.

### Repository Pattern
Django ORM models (`Project`, `ProjectStage`, `Scene`, etc.) act as repositories, abstracting database access. The system could swap SQLite for PostgreSQL without changing business logic.

Sources: [README.md:149]()

---

# Page: Infrastructure Components

# Infrastructure Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/config/settings/base.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document details the infrastructure components that power the AI Story platform, including the Django application server, Celery distributed task processing, Redis multi-database architecture, SQLite data storage, and Docker Compose orchestration. It explains how these components are configured, how they communicate, and their roles in the overall system.

For information about the five-stage video generation workflow that runs on this infrastructure, see [Video Generation Pipeline](#2.2). For real-time communication mechanisms built on top of Redis and Channels, see [Real-time Communication](#2.3).

---

## Infrastructure Stack Overview

The AI Story platform uses a distributed architecture with clear separation of concerns across multiple infrastructure components:

| Component | Technology | Port/Location | Purpose |
|-----------|-----------|---------------|---------|
| Application Server | Django 4.x | `localhost:8000` | REST API, WebSocket gateway, admin interface |
| Task Queue | Celery | Internal | Asynchronous AI processing, video generation |
| Task Scheduler | Celery Beat | Internal | Periodic task scheduling |
| Message Broker | Redis DB 0 | `localhost:6379/0` | Celery task queue broker |
| Result Backend | Redis DB 1 | `localhost:6379/1` | Celery task results storage |
| Pub/Sub Channel | Redis DB 2 | `localhost:6379/2` | Real-time streaming events |
| WebSocket Layer | Redis DB 3 | `localhost:6379/3` | Django Channels message passing |
| Cache Backend | Redis DB 4 | `localhost:6379/4` | Django application cache |
| Database | SQLite | `backend/db.sqlite3` | Relational data storage |
| File Storage | File System | `storage/` | Generated images and videos |
| Frontend | Vue 2 SPA | `localhost:3000` | User interface |

**Key Infrastructure Diagram: Component Deployment**

```mermaid
graph TB
    subgraph Docker["Docker Compose Orchestration"]
        subgraph Frontend["frontend Container"]
            Vue["Vue 2 SPA<br/>Port 3000<br/>npm run dev"]
        end
        
        subgraph Backend["backend Container"]
            Django["Django WSGI<br/>Port 8000<br/>manage.py runserver"]
            DjangoASGI["Django ASGI<br/>WebSocket Support<br/>config.asgi"]
        end
        
        subgraph Workers["celery-worker Container"]
            CeleryWorker["Celery Worker<br/>celery -A config worker<br/>Task Execution"]
        end
        
        subgraph Beat["celery-beat Container"]
            CeleryBeat["Celery Beat<br/>celery -A config beat<br/>Task Scheduling"]
        end
        
        subgraph RedisContainer["redis Container"]
            RedisDB["Redis Server<br/>Port 6379<br/>5 Databases"]
            DB0["DB 0: Celery Broker"]
            DB1["DB 1: Celery Results"]
            DB2["DB 2: Pub/Sub"]
            DB3["DB 3: Channels"]
            DB4["DB 4: Cache"]
            
            RedisDB --> DB0
            RedisDB --> DB1
            RedisDB --> DB2
            RedisDB --> DB3
            RedisDB --> DB4
        end
    end
    
    subgraph Host["Host File System"]
        SQLite["backend/db.sqlite3<br/>SQLite Database"]
        Storage["storage/<br/>Generated Media Files"]
    end
    
    Vue -->|"HTTP/WebSocket"| Django
    Django -->|"Enqueue Tasks"| DB0
    Django -->|"Pub/Sub Subscribe"| DB2
    DjangoASGI -->|"WebSocket Messages"| DB3
    Django -->|"Cache Read/Write"| DB4
    
    CeleryWorker -->|"Consume Tasks"| DB0
    CeleryWorker -->|"Store Results"| DB1
    CeleryWorker -->|"Pub/Sub Publish"| DB2
    
    CeleryBeat -->|"Schedule Tasks"| DB0
    
    Django -.->|"Volume Mount"| SQLite
    Django -.->|"Volume Mount"| Storage
    CeleryWorker -.->|"Volume Mount"| SQLite
    CeleryWorker -.->|"Volume Mount"| Storage
```

Sources: [backend/config/settings/base.py:130-194](), [README.md:15-28](), [AGENTS.md:8-9]()

---

## Docker Compose Orchestration

The platform uses Docker Compose to orchestrate all infrastructure components as interconnected containers. The orchestration configuration defines service dependencies, network connectivity, and volume mounts.

### Service Definitions

```mermaid
graph LR
    subgraph Services["docker-compose.yml Services"]
        Frontend["frontend<br/>Node.js<br/>Vue Development Server"]
        Backend["backend<br/>Python/Django<br/>Application Server"]
        Worker["celery-worker<br/>Python/Celery<br/>Task Processor"]
        Beat["celery-beat<br/>Python/Celery<br/>Task Scheduler"]
        Redis["redis<br/>Redis Server<br/>In-Memory Store"]
    end
    
    Backend -->|"depends_on"| Redis
    Worker -->|"depends_on"| Redis
    Worker -->|"depends_on"| Backend
    Beat -->|"depends_on"| Redis
    Beat -->|"depends_on"| Backend
    Frontend -->|"proxy to"| Backend
```

### One-Click Startup Commands

The platform provides streamlined startup commands for development:

```bash
# Start all services in detached mode
docker-compose up -d

# Initialize database schema
docker-compose exec backend python manage.py migrate

# Create superuser for admin access
docker-compose exec backend python manage.py createsuperuser
```

**Service Endpoints After Startup:**
- Frontend Application: `http://localhost:3000`
- Backend API: `http://localhost:8000`
- Django Admin Interface: `http://localhost:8000/admin`
- Redis Server: `localhost:6379` (not exposed externally by default)

Sources: [README.md:15-28](), [AGENTS.md:8-9]()

---

## Django Application Server

Django serves as the primary application server, handling HTTP REST API requests, WebSocket connections, and admin interface access. The application uses both WSGI (for HTTP) and ASGI (for WebSocket) protocols.

### Installed Applications

The Django project includes multiple application modules organized by domain:

[backend/config/settings/base.py:19-43]()

| Category | Applications | Purpose |
|----------|-------------|---------|
| Core Django | `django.contrib.admin`, `auth`, `contenttypes`, `sessions`, `messages`, `staticfiles` | Standard Django functionality |
| Third-Party | `rest_framework`, `rest_framework_simplejwt`, `corsheaders`, `django_celery_beat`, `channels` | API, auth, CORS, scheduling, WebSocket |
| Domain Apps | `apps.projects`, `apps.prompts`, `apps.models`, `apps.content`, `apps.users`, `apps.mock_api` | Business logic modules |

### WSGI and ASGI Configuration

The application supports both synchronous HTTP and asynchronous WebSocket protocols:

[backend/config/settings/base.py:74-75]()
- `WSGI_APPLICATION = 'config.wsgi.application'` - Standard HTTP requests
- `ASGI_APPLICATION = 'config.asgi.application'` - WebSocket connections and async views

### REST Framework Configuration

The API layer uses Django REST Framework with JWT authentication:

[backend/config/settings/base.py:115-128]()

Key configuration:
- **Authentication**: `JWTAuthentication` (primary), `SessionAuthentication` (admin/debug)
- **Permissions**: `IsAuthenticated` by default (all API endpoints require authentication)
- **Pagination**: `PageNumberPagination` with 20 items per page
- **Renderers**: JSON-only responses (no browsable API in production)

### JWT Token Configuration

[backend/config/settings/base.py:161-183]()

Token lifetimes:
- `ACCESS_TOKEN_LIFETIME`: 8 hours
- `REFRESH_TOKEN_LIFETIME`: 7 days
- `ROTATE_REFRESH_TOKENS`: True (issues new refresh token on each access token refresh)
- `BLACKLIST_AFTER_ROTATION`: True (prevents token reuse)

### Development Server Commands

```bash
# Run Django development server
cd backend && python manage.py runserver

# Run database migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic
```

Sources: [backend/config/settings/base.py:19-183](), [AGENTS.md:9]()

---

## Celery Task Processing

Celery provides distributed asynchronous task processing for computationally intensive operations like AI model inference and video generation. The system uses separate Celery Worker and Celery Beat processes.

### Celery Worker

The worker process consumes tasks from the Redis broker queue and executes them asynchronously:

**Worker Configuration Diagram:**

```mermaid
graph TB
    subgraph Configuration["Celery Worker Config<br/>backend/config/settings/base.py"]
        Broker["CELERY_BROKER_URL<br/>redis://localhost:6379/0"]
        Results["CELERY_RESULT_BACKEND<br/>redis://localhost:6379/1"]
        Serializer["CELERY_TASK_SERIALIZER<br/>json"]
        Timezone["CELERY_TIMEZONE<br/>Asia/Shanghai"]
    end
    
    subgraph Tasks["Task Types"]
        StageExec["core.pipeline.stage_executor<br/>execute_stage_async"]
        DraftGen["apps.projects.services.jianying_draft<br/>generate_jianying_draft_task"]
        Scheduled["Periodic Tasks<br/>via Celery Beat"]
    end
    
    Worker["celery -A config worker -l info"]
    
    Worker -->|"Read Configuration"| Configuration
    Worker -->|"Execute"| Tasks
    Worker -->|"Consume"| Broker
    Worker -->|"Store"| Results
```

**Launch Command:**
```bash
cd backend
celery -A config worker -l info
```

The worker:
- Polls the Redis DB 0 broker queue for new tasks
- Executes stage processors (LLM, Text2Image, Image2Video)
- Stores task results in Redis DB 1
- Publishes progress updates to Redis DB 2 (Pub/Sub)
- Supports task retries and error handling

### Celery Beat

The beat process schedules periodic tasks at predefined intervals:

**Launch Command:**
```bash
cd backend
celery -A config beat -l info
```

Beat uses `django_celery_beat` for database-backed schedule management, allowing schedules to be configured via Django admin without code changes.

[backend/config/settings/base.py:33]() includes `django_celery_beat` in `INSTALLED_APPS`.

### Task Serialization Configuration

[backend/config/settings/base.py:138-141]()

```python
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
```

This configuration ensures:
- Only JSON-serialized messages are accepted (prevents pickle security vulnerabilities)
- Consistent timezone handling for scheduled tasks
- Cross-platform compatibility (JSON is language-agnostic)

Sources: [backend/config/settings/base.py:135-141](), [AGENTS.md:9]()

---

## Redis Multi-Database Architecture

Redis serves multiple critical infrastructure roles, with careful database separation to prevent data collisions and performance interference. The platform allocates five distinct Redis databases:

### Database Allocation Strategy

**Redis Database Separation Diagram:**

```mermaid
graph TB
    subgraph RedisServer["Redis Server<br/>localhost:6379"]
        DB0["Database 0<br/>CELERY_BROKER_URL<br/>Task Queue"]
        DB1["Database 1<br/>CELERY_RESULT_BACKEND<br/>Task Results"]
        DB2["Database 2<br/>REDIS_PUBSUB_URL<br/>Pub/Sub Events"]
        DB3["Database 3<br/>CHANNEL_LAYERS<br/>WebSocket Messages"]
        DB4["Database 4<br/>CACHES<br/>Django Cache"]
    end
    
    CeleryProducer["Django Views<br/>Enqueue Tasks"] -->|"RPUSH"| DB0
    CeleryWorker["Celery Worker<br/>Consume Tasks"] -->|"BLPOP"| DB0
    
    CeleryWorker -->|"SET"| DB1
    CeleryConsumer["Django Views<br/>Get Results"] -->|"GET"| DB1
    
    StreamPublisher["Celery Tasks<br/>Publish Events"] -->|"PUBLISH"| DB2
    StreamSubscriber["Django Views<br/>Subscribe Channels"] -->|"SUBSCRIBE"| DB2
    
    ChannelProducer["Django ASGI<br/>Send WebSocket"] -->|"Channel Send"| DB3
    ChannelConsumer["WebSocket Consumer<br/>Receive Messages"] -->|"Channel Receive"| DB3
    
    CacheWriter["Django Views<br/>Cache Data"] -->|"SET/GET"| DB4
    CacheReader["Django Middleware<br/>Read Cache"] -->|"GET"| DB4
```

### Database Configuration Details

[backend/config/settings/base.py:131-194]()

| Database | Config Variable | Purpose | Typical Operations | TTL/Persistence |
|----------|----------------|---------|-------------------|-----------------|
| DB 0 | `CELERY_BROKER_URL` | Task queue messages | `RPUSH`, `BLPOP`, `LLEN` | Short (seconds to minutes) |
| DB 1 | `CELERY_RESULT_BACKEND` | Task result storage | `SET`, `GET`, `EXPIRE` | Medium (hours to days) |
| DB 2 | `REDIS_PUBSUB_URL` | Real-time event streaming | `PUBLISH`, `SUBSCRIBE`, `PSUBSCRIBE` | No persistence (ephemeral) |
| DB 3 | `CHANNEL_LAYERS.hosts` | WebSocket channel messages | Channel protocol operations | Short (seconds) |
| DB 4 | `CACHES.LOCATION` | Django application cache | `SET`, `GET`, `DELETE` | Configurable per cache key |

### Environment Variable Configuration

Redis connection is configured via environment variables:

```python
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
```

[backend/config/settings/base.py:131-132]()

These variables are then interpolated into database-specific URLs:

```python
CELERY_BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'
CELERY_RESULT_BACKEND = f'redis://{REDIS_HOST}:{REDIS_PORT}/1'
REDIS_PUBSUB_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/2'
# ... DB 3 in CHANNEL_LAYERS
# ... DB 4 in CACHES
```

### Why Database Separation Matters

The multi-database strategy prevents:
1. **Key Collisions**: Different subsystems may use identical key names
2. **Performance Interference**: Heavy Pub/Sub traffic won't slow down cache lookups
3. **Data Lifecycle Conflicts**: Short-lived task queue items won't trigger expiration of long-lived cache entries
4. **Debugging Complexity**: Each database can be inspected independently
5. **Selective Flushing**: Can clear cache (DB 4) without affecting task queue (DB 0)

For more details on how these databases enable real-time communication, see [Real-time Communication](#2.3). For Redis database allocation rationale, see [Redis Database Allocation](#8.2).

Sources: [backend/config/settings/base.py:131-194]()

---

## SQLite Database

The platform uses SQLite as its relational database for storing application data. SQLite is configured as the default database engine.

### Database Configuration

[backend/config/settings/base.py:78-83]()

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

Database file location: `backend/db.sqlite3`

### Data Models Stored

The SQLite database persists:
- **User Accounts**: Django auth users, JWT tokens
- **Projects**: `apps.projects.models.Project` - video generation projects
- **Project Stages**: `apps.projects.models.ProjectStage` - pipeline stage state
- **Model Providers**: `apps.models.models.ModelProvider` - AI service configurations
- **Prompt Templates**: `apps.prompts.models.PromptTemplateSet`, `PromptTemplate`
- **Global Variables**: `apps.prompts.models.GlobalVariable` - reusable template variables
- **Celery Beat Schedules**: `django_celery_beat` models for periodic tasks

### Migration Management

```bash
# Create new migrations after model changes
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Show migration status
python manage.py showmigrations
```

### Development vs Production

SQLite is suitable for:
- **Development**: Simple setup, no external dependencies
- **Small deployments**: Low concurrent write loads
- **Testing**: Fast database resets

For production deployments with high concurrency, PostgreSQL or MySQL should be considered as alternatives (configured via environment variables).

Sources: [backend/config/settings/base.py:78-83](), [AGENTS.md:8]()

---

## File Storage System

The platform manages three distinct file storage locations for different purposes:

### Storage Directory Structure

[backend/config/settings/base.py:100-109]()

```python
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGE_URL = 'storage/'
STORAGE_ROOT = BASE_DIR.parent / 'storage'
```

**File Storage Architecture:**

```mermaid
graph TB
    subgraph ProjectRoot["Project Root"]
        subgraph Backend["backend/"]
            StaticFiles["staticfiles/<br/>STATIC_ROOT<br/>Collected CSS, JS, Admin Assets"]
            MediaFiles["media/<br/>MEDIA_ROOT<br/>User-Uploaded Files"]
        end
        
        StorageDir["storage/<br/>STORAGE_ROOT<br/>Generated Media"]
        
        subgraph StorageStructure["storage/ Structure"]
            Projects["projects/<br/>Project-specific folders"]
            Images["images/<br/>Generated images"]
            Videos["videos/<br/>Generated videos"]
            Drafts["jianying_drafts/<br/>JianyingPro projects"]
        end
    end
    
    Django["Django Server<br/>File Management"]
    Celery["Celery Workers<br/>Media Generation"]
    
    Django -->|"collectstatic"| StaticFiles
    Django -->|"upload handling"| MediaFiles
    Celery -->|"save images"| Images
    Celery -->|"save videos"| Videos
    Django -->|"export drafts"| Drafts
    
    StorageDir --> StorageStructure
```

### Storage Types

| Directory | Purpose | Generated By | URL Pattern | Version Control |
|-----------|---------|--------------|-------------|-----------------|
| `backend/staticfiles/` | Collected static assets (CSS, JS, images) | `collectstatic` command | `/static/...` | No (build artifact) |
| `backend/media/` | User-uploaded files (avatars, attachments) | User uploads via API | `/media/...` | No (user content) |
| `storage/` | AI-generated content (images, videos) | Celery tasks | `STORAGE_ROOT` path | No (large generated files) |

### Storage Root Configuration

The `STORAGE_ROOT` is intentionally placed **outside** the `backend/` directory:

```python
STORAGE_ROOT = BASE_DIR.parent / 'storage'
```

This means: `backend/../storage` → project root `storage/`

**Rationale:**
- Keeps generated files separate from application code
- Simplifies Docker volume mounts
- Easier to configure external storage (S3, NFS) for production
- Prevents accidental inclusion in Git commits

### Volume Mounts in Docker

The `storage/` directory is typically mounted as a volume in Docker Compose to persist generated files:

```yaml
volumes:
  - ./storage:/app/storage
```

Both the `backend` and `celery-worker` containers need access to this volume to read/write generated media files.

Sources: [backend/config/settings/base.py:100-109](), [AGENTS.md:4-5]()

---

## Component Interaction Flow

This diagram illustrates how infrastructure components interact during a typical project execution workflow:

**End-to-End Infrastructure Flow:**

```mermaid
sequenceDiagram
    participant User as User<br/>Browser
    participant Vue as Vue Frontend<br/>localhost:3000
    participant Django as Django Server<br/>localhost:8000
    participant RedisDB0 as Redis DB 0<br/>Task Queue
    participant Worker as Celery Worker<br/>Task Executor
    participant RedisDB1 as Redis DB 1<br/>Results
    participant RedisDB2 as Redis DB 2<br/>Pub/Sub
    participant RedisDB3 as Redis DB 3<br/>Channels
    participant SQLite as SQLite<br/>db.sqlite3
    participant Storage as storage/<br/>File System
    
    User->>Vue: Click "Execute Stage"
    Vue->>Django: POST /api/projects/{id}/execute_stage
    Django->>SQLite: Query Project & Stage
    SQLite-->>Django: Project data
    Django->>RedisDB0: Enqueue Task<br/>execute_stage_async.delay()
    RedisDB0-->>Django: task_id
    Django-->>Vue: {"task_id": "...", "channel": "..."}
    
    Vue->>Django: WebSocket Connect<br/>ws://localhost:8000/ws/project/{id}
    Django->>RedisDB3: Subscribe to Channel
    
    Worker->>RedisDB0: BLPOP (consume task)
    RedisDB0-->>Worker: Task payload
    Worker->>SQLite: Read Prompt Template
    SQLite-->>Worker: Template content
    Worker->>Worker: Execute Stage Processor<br/>(LLM/Text2Image/Image2Video)
    
    loop Progress Updates
        Worker->>RedisDB2: PUBLISH progress event
        RedisDB2->>Django: Notify subscriber
        Django->>RedisDB3: Channel send (WebSocket)
        RedisDB3->>Django: Channel message
        Django->>Vue: WebSocket message
        Vue->>User: Update UI progress
    end
    
    Worker->>Storage: Save generated files<br/>(images/videos)
    Worker->>RedisDB1: SET task result
    Worker->>SQLite: Update ProjectStage<br/>status, output_data
    Worker->>RedisDB2: PUBLISH stage_complete
    RedisDB2->>Django: Notify subscriber
    Django->>RedisDB3: Channel send (WebSocket)
    RedisDB3->>Django: Channel message
    Django->>Vue: WebSocket completion
    Vue->>User: Show completed stage
```

### Key Interaction Patterns

1. **Task Enqueuing**: Django enqueues tasks to Redis DB 0, returns immediately to user
2. **Async Processing**: Celery Worker consumes tasks from queue, executes long-running operations
3. **Progress Streaming**: Worker publishes events to Redis DB 2 → Django forwards via Redis DB 3 → WebSocket to client
4. **State Persistence**: Worker updates SQLite with stage results and status
5. **File Storage**: Generated media saved to `storage/` file system, accessible to both Django and Celery
6. **Result Retrieval**: Task results cached in Redis DB 1 for fast lookup

Sources: [backend/config/settings/base.py:135-194](), [README.md:11-28]()

---

## Infrastructure Summary

The AI Story platform's infrastructure achieves:

- **Separation of Concerns**: Django handles API/WebSocket, Celery handles compute-intensive tasks
- **Scalability**: Horizontal scaling of Celery workers for increased throughput
- **Resilience**: Redis Pub/Sub allows reconnection; task results persisted in Redis DB 1
- **Performance**: Multi-database Redis prevents cross-subsystem interference
- **Simplicity**: Docker Compose orchestration enables one-command deployment
- **Flexibility**: SQLite for development, easy migration to PostgreSQL for production

For details on how these components enable the video generation workflow, see [Video Generation Pipeline](#2.2).

---

# Page: Video Generation Pipeline

# Video Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/apps/projects/views.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document explains the five-stage video generation pipeline that forms the core business logic of the AI Story platform. It covers the pipeline architecture, stage types, execution flow, state management, and data propagation between stages. For details on individual stage processor implementations, see [LLM Stage Processor](#5.1), [Text-to-Image Stage Processor](#5.2), and [Image-to-Video Stage Processor](#5.3). For API endpoints that trigger stage execution, see [Project API Endpoints](#4.1).

---

## Pipeline Architecture

The AI Story platform implements a five-stage pipeline that transforms a story topic into a complete video project. Each stage is a discrete processor implementing the Chain of Responsibility pattern, where the output of one stage becomes the input to the next.

### Pipeline Stage Sequence

```mermaid
graph LR
    Input["User Input<br/>original_topic"] --> Stage1
    
    Stage1["Stage 1: rewrite<br/>LLMStageProcessor"]
    Stage2["Stage 2: storyboard<br/>LLMStageProcessor"]
    Stage3["Stage 3: image_generation<br/>Text2ImageStageProcessor"]
    Stage4["Stage 4: camera_movement<br/>LLMStageProcessor"]
    Stage5["Stage 5: video_generation<br/>Image2VideoStageProcessor"]
    
    Stage1 -->|"enhanced_script"| Stage2
    Stage2 -->|"scenes[] with image_prompts"| Stage3
    Stage3 -->|"image_urls[]"| Stage4
    Stage3 -.->|"images"| Stage5
    Stage4 -->|"camera_parameters[]"| Stage5
    Stage5 -->|"video_urls[]"| Output["Complete Video<br/>Components"]
    
    DB1[("ProjectStage<br/>stage_type: rewrite<br/>status, input_data, output_data")]
    DB2[("ProjectStage<br/>stage_type: storyboard<br/>status, input_data, output_data")]
    DB3[("ProjectStage<br/>stage_type: image_generation<br/>status, input_data, output_data")]
    DB4[("ProjectStage<br/>stage_type: camera_movement<br/>status, input_data, output_data")]
    DB5[("ProjectStage<br/>stage_type: video_generation<br/>status, input_data, output_data")]
    
    Stage1 -.->|"persists"| DB1
    Stage2 -.->|"persists"| DB2
    Stage3 -.->|"persists"| DB3
    Stage4 -.->|"persists"| DB4
    Stage5 -.->|"persists"| DB5
```

**Sources:** [README.md:49-145](), [backend/apps/projects/views.py:102-207]()

---

## Stage Types and Processor Mapping

Each stage type is mapped to a specific processor class that handles the AI model interaction and data transformation.

| Stage Type | Processor Class | AI Service Type | Primary Input | Primary Output |
|------------|----------------|-----------------|---------------|----------------|
| `rewrite` | `LLMStageProcessor` | LLM (GPT/Claude/Mock) | `original_topic` | `enhanced_script` (text) |
| `storyboard` | `LLMStageProcessor` | LLM (GPT/Claude/Mock) | `enhanced_script` | `scenes[]` with `description`, `narration_text`, `image_prompt` |
| `image_generation` | `Text2ImageStageProcessor` | Text2Image (SD/DALL-E/Mock) | `image_prompts[]` | `image_urls[]` per scene |
| `camera_movement` | `LLMStageProcessor` | LLM (GPT/Claude/Mock) | `scenes[]` with images | `camera_parameters[]` per scene |
| `video_generation` | `Image2VideoStageProcessor` | Image2Video (Runway/Pika/Mock) | `image_urls[]`, `camera_parameters[]` | `video_urls[]` per scene |

### Processor Class Resolution

```mermaid
graph TB
    API["ProjectViewSet.execute_stage<br/>[views.py:102]"]
    API --> CheckType{"stage_name in<br/>[rewrite, storyboard,<br/>camera_movement]?"}
    
    CheckType -->|Yes| LLMTask["execute_llm_stage.delay()<br/>[tasks.py]"]
    CheckType -->|"stage_name ==<br/>image_generation"| T2ITask["execute_text2image_stage.delay()<br/>[tasks.py]"]
    CheckType -->|"stage_name ==<br/>video_generation"| I2VTask["execute_image2video_stage.delay()<br/>[tasks.py]"]
    
    LLMTask --> LLMProc["LLMStageProcessor(stage_type)<br/>[llm_stage.py]"]
    T2ITask --> T2IProc["Text2ImageStageProcessor()<br/>[text2image_stage.py]"]
    I2VTask --> I2VProc["Image2VideoStageProcessor()<br/>[image2video_stage.py]"]
    
    LLMProc --> Execute["process() or process_stream()<br/>methods"]
    T2IProc --> Execute
    I2VProc --> Execute
```

**Sources:** [backend/apps/projects/views.py:153-207](), [backend/apps/projects/views.py:229-246]()

---

## Stage Execution Flow

### Execution Request Lifecycle

The pipeline supports two execution modes: Celery asynchronous (default, recommended) and SSE streaming (legacy). The execution flow begins when a client calls the `execute_stage` API endpoint.

```mermaid
sequenceDiagram
    participant Client
    participant ViewSet as ProjectViewSet
    participant DB as ProjectStage Model
    participant Celery as Celery Task Queue
    participant Processor as Stage Processor
    participant AI as AI Model Provider
    participant Redis as Redis Pub/Sub
    
    Client->>ViewSet: POST /api/v1/projects/{id}/execute_stage/<br/>{stage_name, input_data, use_streaming=false}
    ViewSet->>DB: Get ProjectStage(stage_type=stage_name)
    ViewSet->>DB: Update project.status = "processing"
    
    alt Celery Async Mode (default)
        ViewSet->>Celery: enqueue execute_llm_stage.delay()<br/>or execute_text2image_stage.delay()<br/>or execute_image2video_stage.delay()
        ViewSet-->>Client: {task_id, channel, status: 202}
        
        Celery->>Processor: Execute processor.process()
        Processor->>DB: Update stage.status = "processing"<br/>stage.started_at = now()
        
        loop Progress Updates
            Processor->>AI: API call with prompt/image
            AI-->>Processor: Response chunk/progress
            Processor->>Redis: publish to channel<br/>{type: "progress", data}
            Redis-->>Client: WebSocket forward
        end
        
        Processor->>DB: Update stage.output_data<br/>stage.status = "completed"<br/>stage.completed_at = now()
        Processor->>Redis: publish {type: "complete"}
        Redis-->>Client: WebSocket forward
        
    else SSE Streaming Mode (legacy)
        ViewSet->>Processor: Direct call processor.process_stream()
        ViewSet-->>Client: SSE Stream (text/event-stream)
        
        loop Token Streaming
            Processor->>AI: API call
            AI-->>Processor: Token chunk
            Processor-->>Client: data: {type, content}\n\n
        end
        
        Processor->>DB: Save output_data, status
    end
```

**Sources:** [backend/apps/projects/views.py:102-151](), [backend/apps/projects/views.py:153-207](), [backend/apps/projects/views.py:209-330]()

---

## Stage State Management

### ProjectStage Model Schema

Each pipeline stage is represented by a `ProjectStage` record that tracks execution state, input/output data, errors, and metadata.

**Key Fields:**

- `stage_type`: One of `rewrite`, `storyboard`, `image_generation`, `camera_movement`, `video_generation`
- `status`: One of `pending`, `processing`, `completed`, `failed`, `paused`
- `input_data`: JSON field containing stage-specific input
- `output_data`: JSON field containing stage results
- `error_message`: Error details if status is `failed`
- `retry_count`: Number of retry attempts
- `started_at`, `completed_at`: Execution timestamps

### Stage Status State Machine

```mermaid
stateDiagram-v2
    [*] --> pending: Stage Created
    
    pending --> processing: execute_stage API called
    
    processing --> completed: Processor success
    processing --> failed: Processor exception
    processing --> paused: pause API called
    
    failed --> processing: retry_stage API<br/>retry_count++
    
    paused --> processing: resume API called
    
    completed --> pending: rollback_stage API<br/>(this stage + subsequent)
    
    note right of processing
        stage.started_at = now()
        stage.status = "processing"
    end note
    
    note right of completed
        stage.completed_at = now()
        stage.output_data = results
    end note
    
    note right of failed
        stage.error_message = error
        stage.status = "failed"
    end note
```

**Sources:** [backend/apps/projects/views.py:381-412]() (retry_stage), [backend/apps/projects/views.py:414-463]() (pause/resume), [backend/apps/projects/views.py:465-512]() (rollback_stage)

---

## Data Flow Between Stages

### Automatic Data Propagation

The pipeline implements automatic data propagation where the `output_data` of one stage becomes the `input_data` of subsequent stages. This is managed through the stage execution logic and the `stages` API endpoint.

```mermaid
graph TB
    subgraph "Stage 1: rewrite"
        S1In["input_data: {<br/>original_topic: string<br/>}"]
        S1Proc["LLMStageProcessor<br/>processes with rewrite prompt"]
        S1Out["output_data: {<br/>enhanced_script: string<br/>}"]
        S1In --> S1Proc --> S1Out
    end
    
    subgraph "Stage 2: storyboard"
        S2In["input_data: {<br/>enhanced_script: string<br/>(from Stage 1 output)<br/>}"]
        S2Proc["LLMStageProcessor<br/>processes with storyboard prompt"]
        S2Out["output_data: {<br/>scenes: [<br/>{description, narration_text,<br/>image_prompt, duration_seconds}<br/>]<br/>}"]
        S2In --> S2Proc --> S2Out
    end
    
    subgraph "Stage 3: image_generation"
        S3In["input_data: {<br/>scenes: [] (from Stage 2)<br/>storyboard_ids: [int]<br/>}"]
        S3Proc["Text2ImageStageProcessor<br/>generates images for each scene"]
        S3Out["output_data: {<br/>scenes: [<br/>{...original, image_url: string}<br/>]<br/>}"]
        S3In --> S3Proc --> S3Out
    end
    
    subgraph "Stage 4: camera_movement"
        S4In["input_data: {<br/>scenes: [] (with images)<br/>}"]
        S4Proc["LLMStageProcessor<br/>analyzes images + scene data"]
        S4Out["output_data: {<br/>scenes: [<br/>{...original,<br/>camera_movement: {<br/>type, horizontal, vertical, zoom<br/>}<br/>}<br/>]<br/>}"]
        S4In --> S4Proc --> S4Out
    end
    
    subgraph "Stage 5: video_generation"
        S5In["input_data: {<br/>scenes: [] (with images + camera)<br/>storyboard_ids: [int]<br/>}"]
        S5Proc["Image2VideoStageProcessor<br/>generates videos"]
        S5Out["output_data: {<br/>scenes: [<br/>{...original, video_url: string}<br/>]<br/>}"]
        S5In --> S5Proc --> S5Out
    end
    
    S1Out -.->|"auto propagate"| S2In
    S2Out -.->|"auto propagate"| S3In
    S3Out -.->|"auto propagate"| S4In
    S4Out -.->|"auto propagate"| S5In
```

### Data Propagation Implementation

The `stages` API endpoint at [backend/apps/projects/views.py:77-99]() implements intelligent data propagation logic. When the frontend requests stage data, the backend automatically ensures that the output of completed stages is available as input to subsequent stages.

**Key behavior:**
- Completed stage `output_data` is passed to the next stage's `input_data`
- Stages can be executed with custom `input_data` that overrides defaults
- The `storyboard_ids` parameter allows selective scene processing in image and video stages

**Sources:** [backend/apps/projects/views.py:77-99](), [backend/apps/projects/views.py:173-180]() (image_generation input), [backend/apps/projects/views.py:182-188]() (video_generation input)

---

## Stage Execution Control

### Pause, Resume, and Retry Operations

The pipeline supports fine-grained execution control through dedicated API endpoints.

```mermaid
graph LR
    subgraph "Control Operations"
        Pause["POST /api/v1/projects/{id}/pause/<br/>Sets project.status = 'paused'<br/>[views.py:414-438]"]
        Resume["POST /api/v1/projects/{id}/resume/<br/>Sets project.status = 'processing'<br/>[views.py:440-463]"]
        Retry["POST /api/v1/projects/{id}/retry-stage/<br/>Body: {stage_name}<br/>Increments retry_count<br/>[views.py:381-412]"]
        Rollback["POST /api/v1/projects/{id}/rollback-stage/<br/>Body: {stage_name}<br/>Resets current + subsequent stages<br/>[views.py:465-512]"]
    end
    
    subgraph "Stage Order Array"
        Order["stage_order = [<br/>'rewrite',<br/>'storyboard',<br/>'image_generation',<br/>'camera_movement',<br/>'video_generation'<br/>]<br/>[views.py:483-489]"]
    end
    
    Rollback --> Order
    Order --> ResetLogic["For each stage from current_index:<br/>status = 'pending'<br/>output_data = {}<br/>error_message = ''<br/>retry_count = 0<br/>started_at = None<br/>completed_at = None"]
```

### Rollback Behavior

The `rollback_stage` operation resets the specified stage and all subsequent stages in the pipeline sequence. This is implemented using the hardcoded stage order at [backend/apps/projects/views.py:483-489]():

```python
stage_order = [
    "rewrite",
    "storyboard", 
    "image_generation",
    "camera_movement",
    "video_generation",
]
current_index = stage_order.index(stage_name)
# Reset current + all subsequent stages
for stage_type in stage_order[current_index:]:
    ProjectStage.objects.filter(project=project, stage_type=stage_type).update(
        status="pending",
        output_data={},
        # ... other resets
    )
```

**Sources:** [backend/apps/projects/views.py:465-512]()

---

## Stage Data Update API

The `update_stage_data` endpoint allows direct modification of stage input/output data without re-executing the stage. This is useful for manual adjustments or corrections.

**Endpoint:** `PATCH /api/v1/projects/{id}/update-stage-data/`

**Request Body:**
```json
{
  "stage_name": "storyboard",
  "input_data": { ... },    // optional
  "output_data": { ... }     // optional
}
```

**Use Cases:**
- Manually editing scene descriptions before image generation
- Adjusting camera parameters before video generation
- Correcting AI-generated content without full re-execution

**Implementation:** [backend/apps/projects/views.py:618-660]()

---

## Execution Mode Comparison

The pipeline supports two execution modes with different architectural characteristics.

| Feature | Celery Async (Default) | SSE Streaming (Legacy) |
|---------|----------------------|----------------------|
| **Execution** | Enqueues task, returns immediately | Blocks HTTP connection during processing |
| **Response Time** | ~50ms (task enqueue) | Entire stage duration (seconds to minutes) |
| **Progress Updates** | Via WebSocket or polling | Via Server-Sent Events stream |
| **Resilience** | Survives connection drops | Connection loss aborts stage |
| **Scalability** | Horizontal (multiple workers) | Limited by HTTP connection pool |
| **Implementation** | [views.py:153-207]() | [views.py:209-330]() |
| **Recommended** | ✅ Production use | ⚠️ Development/fallback only |

### Celery Async Flow

The default mode returns a `task_id` and `channel` name. Clients subscribe to the Redis channel via WebSocket to receive real-time progress updates:

```json
{
  "task_id": "a1b2c3d4-...",
  "channel": "ai_story:project:uuid:stage:rewrite",
  "message": "阶段 rewrite 任务已启动"
}
```

Clients can also poll the task status via `GET /api/v1/projects/{id}/task-status/?task_id=xxx` (see [views.py:332-378]()).

### SSE Streaming Flow

When `use_streaming=true` is passed, the endpoint returns a `text/event-stream` response. The frontend uses `EventSource` to consume events:

```
data: {"type": "progress", "content": "Generating..."}\n\n
data: {"type": "token", "content": "Once upon a time"}\n\n
data: {"type": "complete", "output_data": {...}}\n\n
```

**Sources:** [backend/apps/projects/views.py:102-151](), [backend/apps/projects/views.py:153-207](), [backend/apps/projects/views.py:209-330]()

---

## Pipeline Extension Points

The pipeline architecture is designed for extensibility through several mechanisms:

1. **Adding New Stages**: Define a new stage type in the `stage_order` array and create corresponding processor class
2. **Custom Processors**: Implement processors that inherit from base `StageProcessor` interface
3. **Model Provider Switching**: Configure different AI providers per stage via `ProjectModelConfig` (see [Model Provider System](#6.1))
4. **Prompt Customization**: Override prompts via `PromptTemplateSet` without code changes (see [Prompt Template System](#6.2))

**Sources:** [README.md:147-155]() (technical features), [backend/apps/projects/views.py:483-489]() (stage_order array)

---

# Page: Real-time Communication

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/config/settings/base.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document describes the real-time communication architecture used to deliver progress updates from backend processing tasks to frontend clients. The AI Story platform employs two distinct approaches: a primary **WebSocket + Redis Pub/Sub** system for production use, and a legacy **Server-Sent Events (SSE)** system for simpler deployments.

For information about the underlying task execution system, see [Infrastructure Components](#2.1). For details on how API endpoints choose between execution modes, see [Stage Execution Modes](#4.2). For how pipeline stages emit progress events, see [Pipeline Stage Processors](#5).

---

## Communication Architecture Overview

The platform supports two real-time communication patterns:

| Approach | Protocol | Use Case | Resilience | Scalability |
|----------|----------|----------|------------|-------------|
| **WebSocket + Celery** | WebSocket (ws://) | Production, async tasks | High (survives disconnects) | High (distributed workers) |
| **SSE Streaming** | HTTP (text/event-stream) | Development, simple setups | Low (connection-dependent) | Low (blocks Django workers) |

The **primary approach** decouples task execution from client connections by using Celery workers for processing and Redis Pub/Sub for message routing. The **legacy approach** streams results directly from Django views to clients via long-lived HTTP connections.

**Sources:** [README.md:142-143](), [README.md:172]()

---

## WebSocket-Based Communication (Primary)

### Architecture Overview

The WebSocket system uses a three-layer architecture for delivering real-time updates:

```mermaid
sequenceDiagram
    participant FC as "Frontend Client"
    participant DV as "Django ViewSet<br/>(ProjectViewSet)"
    participant CQ as "Celery Worker<br/>(execute_stage_task)"
    participant RP as "Redis DB 2<br/>(Pub/Sub)"
    participant RC as "Redis DB 3<br/>(Channels)"
    participant WC as "WebSocket Consumer<br/>(ASGI)"
    
    FC->>DV: "POST /api/projects/{id}/execute_stage"
    DV->>CQ: "Enqueue task (Redis DB 0)"
    DV-->>FC: "HTTP 200: {task_id, channel}"
    
    FC->>WC: "WebSocket Connect"
    FC->>WC: "Subscribe to channel"
    WC->>RC: "Join channel group"
    
    Note over CQ: "Process stage<br/>(LLM/Image/Video)"
    
    loop "Progress Updates"
        CQ->>RP: "PUBLISH channel progress_data"
        RP->>WC: "Message forwarded"
        WC->>RC: "Group send"
        RC->>WC: "Deliver to connections"
        WC->>FC: "WebSocket message"
    end
    
    CQ->>RP: "PUBLISH channel complete_data"
    RP->>WC: "Complete event"
    WC->>FC: "Final status"
    FC->>WC: "Disconnect"
```

**Sources:** [backend/config/settings/base.py:144-154]()

### Redis Database Separation Strategy

Redis is partitioned into **five separate databases** to prevent cross-contamination between subsystems:

```mermaid
graph TB
    subgraph Redis["Redis Instance<br/>(localhost:6379)"]
        DB0["Database 0<br/>BROKER_URL"]
        DB1["Database 1<br/>CELERY_RESULT_BACKEND"]
        DB2["Database 2<br/>REDIS_PUBSUB_URL"]
        DB3["Database 3<br/>CHANNEL_LAYERS"]
        DB4["Database 4<br/>CACHES"]
    end
    
    Celery["Celery Beat/Worker"]
    Django["Django Application"]
    PubSub["Pub/Sub Listener"]
    Channels["Channels/WebSocket"]
    Cache["Django Cache"]
    
    Celery -->|"Task Queue"| DB0
    Celery -->|"Results Storage"| DB1
    PubSub -->|"Real-time Events"| DB2
    Channels -->|"WebSocket Messages"| DB3
    Cache -->|"Application Cache"| DB4
    
    Django -.->|"Enqueue"| DB0
    Django -.->|"Read Results"| DB1
```

| Database | Purpose | Configured In | Environment Variable |
|----------|---------|---------------|---------------------|
| **0** | Celery task queue (broker) | `CELERY_BROKER_URL` | `REDIS_HOST`, `REDIS_PORT` |
| **1** | Celery task results | `CELERY_RESULT_BACKEND` | `REDIS_HOST`, `REDIS_PORT` |
| **2** | Pub/Sub for progress events | `REDIS_PUBSUB_URL` | `REDIS_PUBSUB_URL` |
| **3** | Django Channels WebSocket layer | `CHANNEL_LAYERS` | `REDIS_HOST`, `REDIS_PORT` |
| **4** | Django application cache | `CACHES['default']` | `REDIS_HOST`, `REDIS_PORT` |

This separation ensures that:
- Task queue backlog doesn't interfere with WebSocket message delivery
- Pub/Sub subscriptions don't consume keys from result storage
- Cache eviction policies don't affect task routing

**Sources:** [backend/config/settings/base.py:130-194]()

### Message Flow and Channel Naming

When a stage execution begins, the system generates a unique **channel name** for that execution:

```
project_{project_id}_stage_{stage_type}_{timestamp}
```

The flow proceeds as follows:

1. **Django ViewSet** enqueues a Celery task and returns the channel name to the client
2. **Frontend** establishes a WebSocket connection and subscribes to the channel
3. **Celery Worker** publishes progress events to Redis Pub/Sub (DB 2) on the channel
4. **Pub/Sub Listener** forwards messages to Django Channels (DB 3)
5. **WebSocket Consumer** broadcasts to all connected clients in the channel group
6. **Frontend** receives JSON messages and updates the UI

**Sources:** [README.md:142]()

### WebSocket Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: "new WebSocket(url)"
    Connecting --> Connected: "onopen event"
    Connecting --> Failed: "onerror event"
    
    Connected --> Subscribed: "send({action: 'subscribe', channel})"
    Subscribed --> Receiving: "onmessage events"
    
    Receiving --> Receiving: "Progress updates"
    Receiving --> Complete: "status: 'completed'"
    Receiving --> Error: "status: 'failed'"
    
    Complete --> Disconnected: "close()"
    Error --> Disconnected: "close()"
    Failed --> Disconnected
    
    Subscribed --> Disconnected: "Connection lost"
    Disconnected --> Connecting: "Auto-reconnect"
    
    note right of Subscribed
        Channel format:
        project_{id}_stage_{type}_{ts}
    end note
```

The WebSocket implementation includes:
- **Auto-reconnect** on connection loss
- **Channel-based subscriptions** for multiplexing multiple projects
- **Heartbeat/ping-pong** to detect stale connections
- **Graceful shutdown** when stage completes

**Sources:** [backend/config/settings/base.py:146-154]()

---

## Server-Sent Events (Legacy)

### When to Use SSE

The SSE streaming mode is provided for:
- **Development environments** where WebSocket infrastructure is unavailable
- **Simple deployments** without Redis clustering
- **Debugging** to trace execution synchronously
- **Backward compatibility** with existing clients

SSE has significant limitations:
- Execution blocks a Django worker thread (not scalable)
- Connection failures abort the task (no resilience)
- No support for reconnection or pause/resume
- HTTP timeouts may interrupt long-running tasks

**Sources:** [README.md:142]()

### SSE Implementation Pattern

```mermaid
sequenceDiagram
    participant FC as "Frontend Client"
    participant DV as "Django View<br/>(execute_stage)"
    participant SP as "StageProcessor<br/>(_execute_with_streaming)"
    participant AI as "AI Client<br/>(OpenAI/Claude/etc)"
    
    FC->>DV: "GET /api/projects/{id}/execute_stage?use_streaming=true"
    Note over DV: "use_streaming=true<br/>triggers SSE mode"
    
    DV->>SP: "Call processor._execute_with_streaming()"
    
    loop "Token Streaming"
        SP->>AI: "stream=True parameter"
        AI-->>SP: "Yield chunk"
        SP-->>DV: "Yield progress event"
        DV-->>FC: "data: {\"progress\": ...}\n\n"
        Note over FC: "EventSource.onmessage"
    end
    
    SP-->>DV: "Yield final result"
    DV-->>FC: "data: {\"status\": \"completed\"}\n\n"
    DV-->>FC: "Connection close"
```

The query parameter `use_streaming=true` signals the ViewSet to:
1. Skip Celery task enqueueing
2. Set HTTP headers: `Content-Type: text/event-stream`, `Cache-Control: no-cache`
3. Call the stage processor directly in the request thread
4. Yield Server-Sent Event formatted strings
5. Stream results as they arrive from the AI client

**Sources:** [README.md:142-143]()

### SSE Event Format

SSE events use the following format:

```
data: {"event_type": "progress", "stage": "rewrite", "progress": 0.3, "message": "Processing..."}\n\n

data: {"event_type": "token", "stage": "rewrite", "token": "Once upon a time"}\n\n

data: {"event_type": "complete", "stage": "rewrite", "status": "completed", "output": {...}}\n\n
```

Each event must:
- Start with `data: ` prefix
- Contain a valid JSON object
- End with double newline (`\n\n`)
- Include `event_type` field for client-side routing

**Sources:** [README.md:142]()

---

## Progress Event Schema

Both WebSocket and SSE systems transmit progress events with a consistent JSON schema:

### Progress Update Event

```json
{
  "event_type": "progress",
  "project_id": 123,
  "stage": "image_generation",
  "status": "processing",
  "progress": 0.45,
  "current_item": 3,
  "total_items": 10,
  "message": "Generating image 3/10...",
  "timestamp": "2024-01-15T10:30:45Z"
}
```

### Token Streaming Event (LLM Stages)

```json
{
  "event_type": "token",
  "project_id": 123,
  "stage": "rewrite",
  "token": "The protagonist walks into",
  "accumulated_tokens": 1250,
  "timestamp": "2024-01-15T10:30:45Z"
}
```

### Completion Event

```json
{
  "event_type": "complete",
  "project_id": 123,
  "stage": "storyboard",
  "status": "completed",
  "output_data": {
    "scenes": [...]
  },
  "execution_time": 45.3,
  "timestamp": "2024-01-15T10:31:30Z"
}
```

### Error Event

```json
{
  "event_type": "error",
  "project_id": 123,
  "stage": "video_generation",
  "status": "failed",
  "error_message": "API rate limit exceeded",
  "error_code": "RATE_LIMIT",
  "retry_count": 2,
  "timestamp": "2024-01-15T10:32:00Z"
}
```

**Sources:** [README.md:104]()

---

## Configuration and Setup

### Backend Configuration

The real-time communication system requires the following environment variables:

```bash
# Redis connection
REDIS_HOST=localhost
REDIS_PORT=6379

# Optional: Override Pub/Sub URL
REDIS_PUBSUB_URL=redis://localhost:6379/2
```

Django settings configure the subsystems:

```python
# Celery broker and results
CELERY_BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'
CELERY_RESULT_BACKEND = f'redis://{REDIS_HOST}:{REDIS_PORT}/1'

# Pub/Sub for progress events
REDIS_PUBSUB_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/2'

# WebSocket channels
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [f'redis://{REDIS_HOST}:{REDIS_PORT}/3'],
        },
    },
}

# Django cache
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/4',
    }
}
```

**Sources:** [backend/config/settings/base.py:130-194]()

### Frontend WebSocket Client

The frontend must:

1. Establish WebSocket connection to the ASGI server
2. Subscribe to the channel returned by the API
3. Handle message events and update UI state
4. Implement reconnection logic for network failures

Typical frontend code structure:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/')

ws.onopen = () => {
  ws.send(JSON.stringify({
    action: 'subscribe',
    channel: 'project_123_stage_rewrite_1234567890'
  }))
}

ws.onmessage = (event) => {
  const data = JSON.parse(event.data)
  // Update UI based on event_type
}

ws.onerror = (error) => {
  // Implement auto-reconnect
}
```

**Sources:** [README.md:27]()

### Frontend SSE Client

For SSE mode, use the `EventSource` API:

```javascript
const eventSource = new EventSource(
  '/api/projects/123/execute_stage?use_streaming=true'
)

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data)
  // Handle progress updates
}

eventSource.onerror = () => {
  eventSource.close()
}
```

**Sources:** [README.md:142]()

---

## Deployment Considerations

### Production Deployment

For production systems:

- **Use WebSocket + Celery** for all stage executions
- **Deploy Redis in cluster mode** for high availability
- **Configure Channels with connection pooling** to handle thousands of concurrent WebSocket connections
- **Set up Pub/Sub listeners** as separate processes for reliability
- **Implement WebSocket reconnection** with exponential backoff on the frontend
- **Monitor Redis memory usage** across all five databases

### Development Deployment

For local development:

- **Use Docker Compose** with the provided configuration
- **SSE mode acceptable** for quick testing
- **Single Redis instance** is sufficient
- **Enable Django DEBUG mode** for detailed error messages

**Sources:** [README.md:13-29](), [AGENTS.md:8-9]()

---

## Summary

The AI Story platform's real-time communication system provides robust, scalable progress updates through two mechanisms:

1. **WebSocket + Celery (Primary)**: Distributed, resilient, production-ready architecture with Redis database separation
2. **SSE Streaming (Legacy)**: Simple, synchronous approach for development and testing

The Redis database separation strategy (five databases for five subsystems) prevents interference and enables independent scaling. For production deployments, always use the WebSocket approach. For quick development iterations, SSE provides a simpler alternative.

For more details on how stages emit progress events, see [Pipeline Stage Processors](#5). For API-level execution mode selection, see [Stage Execution Modes](#4.2).

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/views/projects/ProjectDetail.vue
- frontend/src/views/projects/ProjectList.vue

</details>



## Purpose and Scope

This document provides an overview of the Vue 2 Single Page Application (SPA) that serves as the user interface for the AI Story Platform. The frontend runs on `localhost:3000` and communicates with the Django backend at `localhost:8000` via REST API and WebSocket connections. 

For detailed information about specific view components and workflows, see [Project Management Views](#3.1). For the draft generation UI component, see [JianyingDraftButton Component](#3.2). For backend API endpoint details, see [Backend API](#4).

---

## Technology Stack

The frontend application is built with the following technologies:

| Technology | Purpose | Version |
|------------|---------|---------|
| Vue.js | Core frontend framework | 2.x |
| Vuex | Centralized state management | 3.x |
| Vue Router | Client-side routing | 3.x |
| Axios | HTTP client for REST API calls | Latest |
| WebSocket | Real-time bidirectional communication | Native |
| DaisyUI | Tailwind CSS component library | Latest |
| Tailwind CSS | Utility-first CSS framework | 3.x |

The application follows Vue.js 2 best practices with Options API syntax, modular component architecture, and centralized state management via Vuex store modules.

---

## Application Architecture

The frontend follows a layered architecture with clear separation of concerns:

### Frontend Architecture Layers

```mermaid
graph TB
    subgraph "Presentation Layer"
        Views["Views<br/>ProjectList.vue<br/>ProjectDetail.vue<br/>ProjectDetailNew.vue"]
        Components["Reusable Components<br/>StageContent.vue<br/>JianyingDraftButton.vue<br/>StatusBadge.vue"]
    end
    
    subgraph "State Management Layer"
        Vuex["Vuex Store"]
        ProjectsModule["projects module<br/>state/actions/mutations"]
    end
    
    subgraph "Service Layer"
        API["api.js<br/>HTTP Client<br/>Axios Instance"]
        WebSocket["websocketClient.js<br/>WebSocket Handler"]
    end
    
    subgraph "Routing Layer"
        Router["Vue Router<br/>router/index.js"]
    end
    
    subgraph "Utility Layer"
        Helpers["helpers.js<br/>formatDate/etc"]
        Constants["Constants<br/>STAGE_TYPES"]
    end
    
    Views --> Components
    Views --> Vuex
    Views --> WebSocket
    Views --> Router
    
    Components --> Vuex
    Components --> WebSocket
    
    Vuex --> ProjectsModule
    ProjectsModule --> API
    
    WebSocket --> Backend["Django Backend<br/>localhost:8000"]
    API --> Backend
    
    Views --> Helpers
    Components --> Helpers
    
    style Views fill:#f9f9f9
    style Vuex fill:#f9f9f9
    style API fill:#f9f9f9
    style WebSocket fill:#f9f9f9
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:1-433](), [frontend/src/views/projects/ProjectList.vue:1-274]()

---

## Component Hierarchy

The application's component tree reflects a clear parent-child relationship with data flowing down through props and events bubbling up:

### Component Tree Structure

```mermaid
graph TB
    App["App.vue<br/>Root Component"]
    
    App --> Router["router-view"]
    
    Router --> ProjectList["ProjectList.vue<br/>/projects"]
    Router --> ProjectDetail["ProjectDetail.vue<br/>/projects/:id"]
    Router --> ProjectNew["ProjectDetailNew.vue<br/>/projects/create"]
    
    ProjectList --> PageCard1["PageCard"]
    ProjectList --> LoadingContainer1["LoadingContainer"]
    ProjectList --> StatusBadge1["StatusBadge<br/>×N instances"]
    ProjectList --> JYButton1["JianyingDraftButton<br/>×N instances"]
    
    ProjectDetail --> LoadingContainer2["LoadingContainer"]
    ProjectDetail --> StatusBadge2["StatusBadge<br/>×2 instances"]
    ProjectDetail --> JYButton2["JianyingDraftButton"]
    ProjectDetail --> StageContent["StageContent<br/>×5 instances<br/>rewrite/storyboard/<br/>image_generation/<br/>camera_movement/<br/>video_generation"]
    
    StageContent --> StatusBadge3["StatusBadge"]
    StageContent --> StageDisplay["Stage-specific<br/>Display Components"]
    
    style ProjectDetail fill:#f9f9f9
    style StageContent fill:#f9f9f9
```

The `ProjectDetail` component is the most complex view, instantiating five separate `StageContent` components, one for each stage of the video generation pipeline. Each `StageContent` receives stage-specific data via props and emits events for user actions.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:232-237](), [frontend/src/views/projects/ProjectList.vue:166-171]()

---

## Routing Configuration

The application uses Vue Router for client-side navigation. The routing structure maps directly to the project management workflow:

### Route Definitions

| Path | Component | Purpose |
|------|-----------|---------|
| `/projects` | `ProjectList.vue` | Display paginated list of all projects |
| `/projects/create` | `ProjectDetailNew.vue` | Create new project form |
| `/projects/:id` | `ProjectDetail.vue` | View/edit project and execute stages |

The `:id` parameter in the detail route is used throughout the component to fetch project data and establish WebSocket connections.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:272-273](), [frontend/src/views/projects/ProjectList.vue:223-228]()

---

## State Management with Vuex

The application uses Vuex for centralized state management, with a dedicated `projects` module handling all project-related state:

### Vuex Store Architecture

```mermaid
graph LR
    subgraph "Component Layer"
        Component["Vue Component<br/>ProjectList/ProjectDetail"]
    end
    
    subgraph "Vuex Store"
        State["State<br/>projects: []<br/>pagination: {}<br/>currentProject: null"]
        Actions["Actions<br/>fetchProjects()<br/>fetchProject(id)<br/>fetchProjectStages(id)<br/>executeStage()<br/>updateProject()<br/>updateStageData()<br/>deleteProject()"]
        Mutations["Mutations<br/>SET_PROJECTS<br/>SET_PAGINATION<br/>SET_CURRENT_PROJECT"]
    end
    
    subgraph "Backend"
        API["Django REST API<br/>/api/projects/"]
    end
    
    Component -->|"dispatch('fetchProjects')"| Actions
    Component -->|"commit('SET_PROJECTS')"| Mutations
    Component -->|"mapState"| State
    
    Actions -->|"HTTP Request"| API
    API -->|"Response"| Actions
    Actions -->|"commit"| Mutations
    Mutations -->|"Update"| State
    State -->|"Reactive"| Component
```

### Key Vuex Actions

The `projects` module exposes these primary actions:

- **`fetchProjects(params)`** - Fetches paginated project list with optional filters (search, status)
- **`fetchProject(id)`** - Fetches single project details by ID
- **`fetchProjectStages(id)`** - Fetches all stage data for a project
- **`executeStage({ projectId, stageName, inputData })`** - Triggers stage execution via Celery
- **`updateProject({ id, data })`** - Updates project metadata (name, description, original_topic)
- **`updateStageData({ projectId, stageName, data })`** - Saves stage input/output data
- **`deleteProject(id)`** - Deletes a project

These actions are imported using `mapActions` in components and called as local methods.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:261](), [frontend/src/views/projects/ProjectList.vue:192]()

---

## Real-Time Communication

The frontend implements WebSocket-based real-time updates to provide immediate feedback during long-running AI processing operations:

### WebSocket Integration Flow

```mermaid
sequenceDiagram
    participant Component as "ProjectDetail.vue"
    participant WS as "websocketClient.js"
    participant Backend as "Django Channels"
    participant Celery as "Celery Worker"
    
    Component->>Component: "created() lifecycle"
    Component->>WS: "connect(projectId)"
    WS->>Backend: "WebSocket Connect<br/>ws://localhost:8000/ws/projects/{id}/"
    Backend-->>WS: "Connection Established"
    
    Component->>WS: "on('stage_update', handler)"
    Component->>WS: "on('project_update', handler)"
    
    Note over Backend,Celery: "User executes stage"
    
    Celery->>Backend: "Publish Event<br/>Redis Pub/Sub"
    Backend->>WS: "stage_update event"
    WS->>Component: "Call handler"
    Component->>Component: "fetchData(true)<br/>Preserve scroll position"
    
    Celery->>Backend: "Stage Complete Event"
    Backend->>WS: "project_update event"
    WS->>Component: "Call handler"
    Component->>Component: "Update project state"
    
    Component->>Component: "beforeDestroy() lifecycle"
    Component->>WS: "disconnect()"
    WS->>Backend: "WebSocket Close"
```

### WebSocket Event Handlers

The `ProjectDetail` component establishes WebSocket connection on mount and registers two event handlers:

1. **`stage_update`** - Triggered when stage status changes (processing → completed/failed)
   - Calls `fetchData(true)` to refresh stage data while preserving scroll position
   - Updates stage status badges in real-time

2. **`project_update`** - Triggered when project-level changes occur
   - Updates local `project` data object directly
   - Reflects status changes in project header

The WebSocket connection is project-scoped, meaning each client only receives updates for the project they are viewing.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:302-319]()

---

## Project List View

The `ProjectList` component provides the entry point for project management with filtering, pagination, and bulk operations:

### ProjectList Component Structure

```mermaid
graph TB
    subgraph "ProjectList.vue"
        Template["Template<br/>Project Table UI"]
        Script["Script<br/>Vuex Integration"]
        Data["data()<br/>loading: bool<br/>filters: {search, status}<br/>deletingProject: object"]
    end
    
    subgraph "UI Components"
        PageCard["PageCard<br/>Container with header"]
        Table["HTML Table<br/>Project rows"]
        StatusBadge["StatusBadge<br/>Visual status indicator"]
        Pagination["Pagination Controls<br/>Prev/Next buttons"]
        DeleteModal["Dialog Modal<br/>Confirm deletion"]
    end
    
    subgraph "Vuex Interactions"
        State["mapState<br/>projects, pagination"]
        Actions["mapActions<br/>fetchProjects<br/>deleteProject"]
    end
    
    Template --> PageCard
    PageCard --> Table
    Table --> StatusBadge
    PageCard --> Pagination
    Template --> DeleteModal
    
    Script --> Data
    Script --> State
    Script --> Actions
    
    Actions --> API["Backend API"]
```

### Key Features

**Filtering & Search:**
- Text search on project name [frontend/src/views/projects/ProjectList.vue:14-20]()
- Status dropdown filter (draft/processing/completed/failed/paused) [frontend/src/views/projects/ProjectList.vue:39-50]()
- Real-time filter application via `handleFilter()` method

**Pagination:**
- Server-side pagination with configurable page size
- Current page / total pages display
- Previous/Next navigation buttons [frontend/src/views/projects/ProjectList.vue:113-133]()

**Actions:**
- View project details (navigates to `ProjectDetail`)
- Delete project with confirmation modal [frontend/src/views/projects/ProjectList.vue:234-256]()
- Create new project button in header [frontend/src/views/projects/ProjectList.vue:5-7]()

**Sources:** [frontend/src/views/projects/ProjectList.vue:1-274]()

---

## Project Detail View

The `ProjectDetail` component is the core interface for managing project execution through the five-stage pipeline. It implements a tabbed interface with real-time updates:

### ProjectDetail Tabbed Interface

```mermaid
graph LR
    subgraph "Tab Navigation"
        Tab0["项目信息<br/>Project Info"]
        Tab1["文案改写<br/>Rewrite"]
        Tab2["分镜输出<br/>Storyboard"]
        Tab3["文生图<br/>Image Generation"]
        Tab4["运镜输出<br/>Camera Movement"]
        Tab5["图生视频<br/>Video Generation"]
    end
    
    subgraph "Tab Content"
        Info["Project Metadata Form<br/>name/description/<br/>original_topic"]
        Stage1["StageContent<br/>stage_type='rewrite'"]
        Stage2["StageContent<br/>stage_type='storyboard'"]
        Stage3["StageContent<br/>stage_type='image_generation'"]
        Stage4["StageContent<br/>stage_type='camera_movement'"]
        Stage5["StageContent<br/>stage_type='video_generation'"]
    end
    
    Tab0 -.-> Info
    Tab1 -.-> Stage1
    Tab2 -.-> Stage2
    Tab3 -.-> Stage3
    Tab4 -.-> Stage4
    Tab5 -.-> Stage5
```

### Tab Implementation

The component uses native HTML radio inputs with DaisyUI tab styling for tab navigation [frontend/src/views/projects/ProjectDetail.vue:17-215](). The `activeTab` data property tracks the currently selected tab. Each tab panel contains either:

1. **Project Info Tab** - Editable form fields for project metadata with save button
2. **Stage Tabs** - Five instances of `StageContent` component, each bound to specific stage type

### Data Management

**Local State:**
```javascript
data() {
  return {
    loading: false,
    saving: false,
    project: null,
    stages: [],
    activeTab: 'info',
    editForm: { name, description, original_topic },
    savedScrollPosition: 0
  }
}
```

**Lifecycle Hooks:**
- `created()` - Fetches project data and establishes WebSocket connection [frontend/src/views/projects/ProjectDetail.vue:253-256]()
- `beforeDestroy()` - Disconnects WebSocket to prevent memory leaks [frontend/src/views/projects/ProjectDetail.vue:257-259]()

### Event Handling

The component acts as an event hub, receiving events from child `StageContent` components and coordinating actions:

| Event | Handler | Purpose |
|-------|---------|---------|
| `@execute` | `handleExecuteStage()` | Dispatches Vuex action to execute stage via Celery [frontend/src/views/projects/ProjectDetail.vue:325-337]() |
| `@save` | `handleSaveStage()` | Saves stage input/output data [frontend/src/views/projects/ProjectDetail.vue:339-355]() |
| `@stage-updated` | `handleStageUpdated()` | Refreshes data when stage updates via SSE [frontend/src/views/projects/ProjectDetail.vue:357-361]() |
| `@stage-completed` | `handleStageCompleted()` | Refreshes data when stage completes [frontend/src/views/projects/ProjectDetail.vue:363-369]() |
| `@generated` | `handleDraftGenerated()` | Refreshes after JianyingPro draft generation [frontend/src/views/projects/ProjectDetail.vue:404-409]() |

### Scroll Position Preservation

To maintain user context during real-time updates, the component implements scroll position preservation:

```javascript
async fetchData(preserveScroll = false) {
  if (preserveScroll) {
    this.savedScrollPosition = window.pageYOffset;
  }
  // ... fetch data ...
  if (preserveScroll) {
    this.$nextTick(() => {
      window.scrollTo(0, this.savedScrollPosition);
    });
  }
}
```

This prevents jarring scroll jumps when WebSocket events trigger data refreshes during stage execution.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:1-433]()

---

## StageContent Component Integration

Each of the five stage tabs uses the shared `StageContent` component with stage-specific props:

### StageContent Props Interface

```javascript
// Example usage in ProjectDetail.vue
<stage-content
  stage-type="rewrite"              // Stage identifier
  :stage="getStage('rewrite')"      // Stage data from API
  :all-stages="stages"              // All stages for dependency checking
  :project-id="project.id"          // Project context
  :original-topic="project?.original_topic"  // Initial input for rewrite
  @execute="handleExecuteStage"     // Execute stage event
  @save="handleSaveStage"           // Save stage data event
  @stage-updated="handleStageUpdated"     // Real-time update event
  @stage-completed="handleStageCompleted" // Completion event
/>
```

The `stage-type` prop determines which stage processor will be invoked on the backend. The component uses `getStage(stageType)` helper method to find the corresponding stage data from the `stages` array [frontend/src/views/projects/ProjectDetail.vue:321-323]().

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:115-126]()

---

## Form Validation and Error Handling

The application implements client-side validation for critical user inputs:

### Project Info Validation

```javascript
async handleSaveProjectInfo() {
  // Validate required fields
  if (!this.editForm.name || !this.editForm.name.trim()) {
    this.$message.error('项目名称不能为空');
    return;
  }
  
  if (!this.editForm.original_topic || !this.editForm.original_topic.trim()) {
    this.$message.error('原始文案不能为空');
    return;
  }
  
  // Trim whitespace before submission
  await this.updateProject({
    id: this.project.id,
    data: {
      name: this.editForm.name.trim(),
      description: this.editForm.description?.trim() || '',
      original_topic: this.editForm.original_topic.trim(),
    },
  });
}
```

The validation ensures that projects always have a name and original topic before they can be saved, preventing incomplete data from reaching the backend.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:371-402]()

---

## UI Feedback Patterns

The application uses consistent patterns for providing user feedback:

### Loading States

```javascript
// Component-level loading state
<loading-container :loading="loading">
  <!-- Content rendered when loading=false -->
</loading-container>

// Button-level loading state
<button :disabled="saving">
  <span v-if="saving" class="loading loading-spinner loading-sm"></span>
  {{ saving ? '保存中...' : '保存' }}
</button>
```

### Status Badges

The `StatusBadge` component provides visual indicators for project and stage status:

```javascript
<status-badge :status="project.status" type="project" />
<status-badge :status="stage.status" type="stage" />
```

Badge colors and labels automatically adapt based on status values (draft/processing/completed/failed/paused).

### Toast Messages

The application uses a global `$message` service for notifications:

```javascript
this.$message.success('保存成功');
this.$message.error('执行失败');
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:92-99](), [frontend/src/views/projects/ProjectList.vue:54-134]()

---

## API Communication Layer

The frontend communicates with the backend through a centralized Axios instance configured in the service layer:

### API Request Patterns

```mermaid
graph LR
    Component["Vue Component"]
    Action["Vuex Action"]
    API["api.js<br/>Axios Instance"]
    Django["Django REST API<br/>localhost:8000"]
    
    Component -->|"dispatch"| Action
    Action -->|"HTTP Request"| API
    API -->|"With JWT Token"| Django
    Django -->|"JSON Response"| API
    API -->|"Data"| Action
    Action -->|"commit"| Component
```

### Base URL Configuration

The Axios instance is configured with:
- Base URL: `http://localhost:8000/api/`
- Authorization header with JWT token from localStorage
- Request/response interceptors for error handling
- Timeout configuration

All API requests include the JWT authentication token obtained during login, enabling the backend to identify and authorize the current user.

**Sources:** Referenced in [frontend/src/views/projects/ProjectDetail.vue:261](), [frontend/src/views/projects/ProjectList.vue:192]()

---

## Utility Functions

The application includes helper utilities for common operations:

### Date Formatting

```javascript
import { formatDate } from '@/utils/helpers';

// Usage in template
{{ formatDate(project.created_at) }}
// Output: "2024-01-15 14:30:25"
```

The `formatDate` function provides consistent date/time display across the application, handling timezone conversion and locale formatting.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:227](), [frontend/src/views/projects/ProjectList.vue:162]()

---

# Page: Project Management Views

# Project Management Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/views/projects/ProjectDetail.vue
- frontend/src/views/projects/ProjectList.vue

</details>



## Purpose and Scope

This document describes the frontend Vue.js components responsible for project management in the AI Story platform. It covers the two primary views—`ProjectList` and `ProjectDetail`—their component hierarchies, state management patterns, and real-time communication mechanisms. These views provide the primary user interface for creating, viewing, managing, and monitoring video generation projects.

For information about the backend API endpoints these views interact with, see [Project API Endpoints](#4.1). For details on the stage execution workflow, see [Video Generation Pipeline](#2.2).

---

## View Architecture Overview

The project management interface consists of two primary route-based views, each with distinct responsibilities and component hierarchies.

### View Routing Structure

```mermaid
graph TB
    Router["VueRouter"]
    Router --> ProjectList["/projects<br/>ProjectList.vue"]
    Router --> ProjectDetail["/projects/:id<br/>ProjectDetail.vue"]
    Router --> ProjectNew["/projects/create<br/>ProjectDetailNew.vue"]
    
    ProjectList --> ListView["List View<br/>Search, Filter, Pagination"]
    ProjectDetail --> DetailView["Detail View<br/>6 Tabs: Info + 5 Stages"]
    ProjectNew --> CreateView["Create Form<br/>Project Metadata Input"]
    
    ListView --> VuexStore["Vuex Store<br/>projects module"]
    DetailView --> VuexStore
    DetailView --> WSClient["WebSocket Client<br/>websocketClient.js"]
    
    VuexStore --> API["Backend API<br/>/api/projects/*"]
    WSClient --> WSAPI["WebSocket Server<br/>ws://localhost:8000/ws/..."]
```

**Sources:** [frontend/src/views/projects/ProjectList.vue:1-274](), [frontend/src/views/projects/ProjectDetail.vue:1-433]()

---

## ProjectList View

The `ProjectList` component provides a table-based interface for browsing and managing projects with filtering, pagination, and bulk operations.

### Component Structure

```mermaid
graph TB
    ProjectList["ProjectList.vue<br/>Main Container"]
    ProjectList --> PageCard["PageCard.vue<br/>Layout Wrapper"]
    ProjectList --> LoadingContainer["LoadingContainer.vue<br/>Loading State"]
    
    PageCard --> HeaderSlot["Header Slot<br/>Create Button"]
    PageCard --> FilterSection["Filter Section<br/>Search + Status Select"]
    
    LoadingContainer --> Table["Table Component<br/>Project Rows"]
    Table --> ProjectRow["Project Row (v-for)"]
    ProjectRow --> StatusBadge["StatusBadge.vue<br/>Status Display"]
    ProjectRow --> ActionButtons["Action Buttons<br/>View, Delete"]
    
    LoadingContainer --> Pagination["Pagination Controls<br/>Page Navigation"]
    
    ProjectList --> DeleteModal["Delete Confirmation<br/>dialog element"]
```

**Sources:** [frontend/src/views/projects/ProjectList.vue:1-274]()

### Data Model and State

The component manages local state and interacts with Vuex for persistent data:

| Property | Type | Purpose |
|----------|------|---------|
| `loading` | Boolean | Loading indicator during API calls |
| `filters.search` | String | Project name search query |
| `filters.status` | String | Status filter (draft, processing, completed, failed, paused) |
| `deletingProject` | Object | Project pending deletion (for modal) |
| `projects` (Vuex) | Array | List of project objects from API |
| `pagination` (Vuex) | Object | Pagination state (page, pageSize, total) |

**Sources:** [frontend/src/views/projects/ProjectList.vue:172-186]()

### User Workflows

#### Project Listing and Filtering

```mermaid
sequenceDiagram
    participant User
    participant ProjectList
    participant VuexStore
    participant API
    
    User->>ProjectList: "Load Page"
    ProjectList->>ProjectList: "created() lifecycle hook"
    ProjectList->>ProjectList: "fetchData()"
    ProjectList->>VuexStore: "fetchProjects(filters)"
    VuexStore->>API: "GET /api/projects/<br/>?page=1&search=&status="
    API-->>VuexStore: "{results: [...], count: N}"
    VuexStore-->>ProjectList: "Update projects state"
    ProjectList-->>User: "Display table"
    
    User->>ProjectList: "Enter search text"
    User->>ProjectList: "Press Enter / Click Search"
    ProjectList->>ProjectList: "handleFilter()"
    ProjectList->>ProjectList: "fetchData()"
    Note over ProjectList: "Resets to page 1"
```

**Sources:** [frontend/src/views/projects/ProjectList.vue:188-220]()

#### Project Deletion

The deletion workflow uses a confirmation modal to prevent accidental deletions:

```mermaid
sequenceDiagram
    participant User
    participant ProjectList
    participant DeleteModal
    participant VuexStore
    participant API
    
    User->>ProjectList: "Click Delete Button"
    ProjectList->>ProjectList: "handleDelete(project)"
    ProjectList->>ProjectList: "deletingProject = project"
    ProjectList->>DeleteModal: "$refs.deleteModal.showModal()"
    DeleteModal-->>User: "Display confirmation"
    
    User->>DeleteModal: "Click Confirm"
    DeleteModal->>ProjectList: "confirmDelete()"
    ProjectList->>VuexStore: "deleteProject(projectId)"
    VuexStore->>API: "DELETE /api/projects/{id}/"
    API-->>VuexStore: "204 No Content"
    VuexStore-->>ProjectList: "Success"
    ProjectList->>DeleteModal: "closeDeleteModal()"
    ProjectList->>ProjectList: "fetchData()"
    ProjectList-->>User: "Refresh list"
```

**Sources:** [frontend/src/views/projects/ProjectList.vue:234-256]()

### Key Methods

| Method | Parameters | Purpose |
|--------|------------|---------|
| `fetchData()` | None | Loads projects with current filters and pagination |
| `handleFilter()` | None | Resets to page 1 and reloads data |
| `handlePageChange(page)` | page: Number | Changes current page and reloads |
| `handleCreate()` | None | Navigates to `/projects/create` |
| `handleView(id)` | id: Number | Navigates to `/projects/{id}` |
| `handleDelete(project)` | project: Object | Opens delete confirmation modal |
| `confirmDelete()` | None | Executes deletion and refreshes list |

**Sources:** [frontend/src/views/projects/ProjectList.vue:191-266]()

---

## ProjectDetail View

The `ProjectDetail` component provides an in-depth view of a single project with a tabbed interface for project metadata and the five pipeline stages. It features real-time updates via WebSocket and sophisticated scroll position preservation during data refreshes.

### Component Hierarchy

```mermaid
graph TB
    ProjectDetail["ProjectDetail.vue<br/>Main Container"]
    ProjectDetail --> LoadingContainer["LoadingContainer.vue<br/>Loading State"]
    
    LoadingContainer --> ProjectHeader["Project Header<br/>Name, Description, Status"]
    ProjectHeader --> StatusBadge1["StatusBadge.vue<br/>Project Status"]
    
    LoadingContainer --> TabContainer["Tab Container<br/>DaisyUI tabs-bordered"]
    
    TabContainer --> InfoTab["Info Tab<br/>Project Metadata"]
    InfoTab --> EditForm["Edit Form<br/>name, description, original_topic"]
    InfoTab --> JianyingDraftButton["JianyingDraftButton.vue<br/>Draft Generation"]
    InfoTab --> SaveButton["Save Button<br/>Update Project"]
    
    TabContainer --> RewriteTab["Rewrite Tab<br/>stage_type: rewrite"]
    RewriteTab --> StageContent1["StageContent.vue<br/>:stage-type='rewrite'"]
    
    TabContainer --> StoryboardTab["Storyboard Tab<br/>stage_type: storyboard"]
    StoryboardTab --> StageContent2["StageContent.vue<br/>:stage-type='storyboard'"]
    
    TabContainer --> ImageTab["Image Generation Tab<br/>stage_type: image_generation"]
    ImageTab --> StageContent3["StageContent.vue<br/>:stage-type='image_generation'"]
    
    TabContainer --> CameraTab["Camera Movement Tab<br/>stage_type: camera_movement"]
    CameraTab --> StageContent4["StageContent.vue<br/>:stage-type='camera_movement'"]
    
    TabContainer --> VideoTab["Video Generation Tab<br/>stage_type: video_generation"]
    VideoTab --> StageContent5["StageContent.vue<br/>:stage-type='video_generation'"]
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:1-433]()

### Data Model

The component manages both project-level and stage-level data:

| Property | Type | Purpose |
|----------|------|---------|
| `loading` | Boolean | Loading indicator during initial fetch |
| `saving` | Boolean | Saving indicator for project info updates |
| `project` | Object | Full project object with metadata |
| `stages` | Array | Array of `ProjectStage` objects (5 stages) |
| `activeTab` | String | Currently active tab (info, rewrite, storyboard, etc.) |
| `editForm` | Object | Form data for project metadata editing |
| `savedScrollPosition` | Number | Scroll position for preservation during refreshes |

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:238-252]()

### Real-time WebSocket Integration

The view establishes a WebSocket connection on mount to receive real-time updates during stage execution:

```mermaid
sequenceDiagram
    participant User
    participant ProjectDetail
    participant WSClient
    participant WSServer
    participant CeleryWorker
    
    User->>ProjectDetail: "Navigate to /projects/123"
    ProjectDetail->>ProjectDetail: "created() lifecycle"
    ProjectDetail->>ProjectDetail: "connectWebSocket()"
    ProjectDetail->>WSClient: "connect(projectId=123)"
    WSClient->>WSServer: "WebSocket Connect<br/>/ws/project/123/"
    WSServer-->>WSClient: "Connection Established"
    
    ProjectDetail->>WSClient: "on('stage_update', handler)"
    ProjectDetail->>WSClient: "on('project_update', handler)"
    
    Note over CeleryWorker: "Stage executing..."
    CeleryWorker->>WSServer: "Publish progress event<br/>Redis Pub/Sub"
    WSServer->>WSClient: "stage_update message"
    WSClient->>ProjectDetail: "Trigger stage_update handler"
    ProjectDetail->>ProjectDetail: "fetchData(preserveScroll=true)"
    ProjectDetail-->>User: "Update UI without scroll jump"
    
    User->>ProjectDetail: "Navigate away"
    ProjectDetail->>ProjectDetail: "beforeDestroy() lifecycle"
    ProjectDetail->>WSClient: "disconnect()"
    WSClient->>WSServer: "Close WebSocket"
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:302-319]()

The WebSocket client provides two event types:

| Event Type | Payload | Handler Action |
|------------|---------|----------------|
| `stage_update` | `{stage_type, status, output_data, ...}` | Calls `fetchData(true)` to refresh stages while preserving scroll |
| `project_update` | `{project: {...}}` | Directly updates `this.project` without full refresh |

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:306-314]()

### Scroll Position Preservation

The component implements sophisticated scroll position preservation to prevent jarring user experience during automatic data refreshes:

```mermaid
graph LR
    FetchStart["fetchData(preserveScroll=true)"]
    FetchStart --> SaveScroll["savedScrollPosition =<br/>window.pageYOffset"]
    SaveScroll --> APICall["Fetch project + stages<br/>from API"]
    APICall --> UpdateData["Update this.project<br/>Update this.stages"]
    UpdateData --> NextTick["$nextTick()"]
    NextTick --> RestoreScroll["window.scrollTo(0,<br/>savedScrollPosition)"]
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:264-290]()

### Key Workflows

#### Project Information Update

```mermaid
sequenceDiagram
    participant User
    participant ProjectDetail
    participant VuexStore
    participant API
    
    User->>ProjectDetail: "Edit name, description, original_topic"
    User->>ProjectDetail: "Click Save Button"
    ProjectDetail->>ProjectDetail: "handleSaveProjectInfo()"
    ProjectDetail->>ProjectDetail: "Validate form<br/>name, original_topic required"
    
    alt "Validation Passes"
        ProjectDetail->>VuexStore: "updateProject({id, data})"
        VuexStore->>API: "PATCH /api/projects/{id}/<br/>{name, description, original_topic}"
        API-->>VuexStore: "Updated project object"
        VuexStore-->>ProjectDetail: "Success"
        ProjectDetail->>ProjectDetail: "fetchData()"
        ProjectDetail-->>User: "Display success message"
    else "Validation Fails"
        ProjectDetail-->>User: "Display error message"
    end
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:371-402]()

#### Stage Execution Initiation

```mermaid
sequenceDiagram
    participant User
    participant ProjectDetail
    participant StageContent
    participant VuexStore
    participant API
    
    User->>StageContent: "Click Execute Button"
    StageContent->>ProjectDetail: "emit('execute', {stageType, inputData})"
    ProjectDetail->>ProjectDetail: "handleExecuteStage(payload)"
    ProjectDetail->>VuexStore: "executeStage({projectId, stageName, inputData})"
    VuexStore->>API: "POST /api/projects/{id}/execute_stage/<br/>?stage_name={stageName}"
    API-->>VuexStore: "{task_id, channel}"
    VuexStore-->>ProjectDetail: "Success"
    ProjectDetail-->>User: "Display 'Stage execution started'"
    
    Note over API: "Celery task queued"
    Note over User: "WebSocket receives updates"
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:325-337]()

#### Stage Data Persistence

```mermaid
sequenceDiagram
    participant User
    participant ProjectDetail
    participant StageContent
    participant VuexStore
    participant API
    
    User->>StageContent: "Modify input_data or output_data"
    User->>StageContent: "Click Save Button"
    StageContent->>ProjectDetail: "emit('save', {stageType, inputData, outputData})"
    ProjectDetail->>ProjectDetail: "handleSaveStage(payload)"
    ProjectDetail->>VuexStore: "updateStageData({projectId, stageName, data})"
    VuexStore->>API: "PATCH /api/projects/{id}/stages/{stageName}/<br/>{input_data, output_data}"
    API-->>VuexStore: "Updated stage object"
    VuexStore-->>ProjectDetail: "Success"
    ProjectDetail->>ProjectDetail: "fetchData(preserveScroll=true)"
    ProjectDetail-->>User: "Display success message"
```

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:339-355]()

### Event Handling

The `ProjectDetail` component acts as an event hub, receiving events from child `StageContent` components and handling them with side effects:

| Event | Source | Handler | Action |
|-------|--------|---------|--------|
| `execute` | `StageContent` | `handleExecuteStage` | Dispatches Vuex action to start stage execution |
| `save` | `StageContent` | `handleSaveStage` | Dispatches Vuex action to persist stage data |
| `stage-updated` | `StageContent` | `handleStageUpdated` | Refreshes data (during SSE streaming) |
| `stage-completed` | `StageContent` | `handleStageCompleted` | Refreshes data after stage completion |
| `generated` | `JianyingDraftButton` | `handleDraftGenerated` | Refreshes project to show draft path |

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:260-409]()

### Key Methods

| Method | Parameters | Purpose |
|--------|------------|---------|
| `fetchData(preserveScroll)` | preserveScroll: Boolean | Fetches project and stages from API, optionally preserving scroll position |
| `connectWebSocket()` | None | Establishes WebSocket connection and registers event handlers |
| `disconnectWebSocket()` | None | Closes WebSocket connection (called in `beforeDestroy`) |
| `getStage(stageType)` | stageType: String | Retrieves stage object from `stages` array by type |
| `handleExecuteStage(payload)` | payload: Object | Initiates stage execution via Vuex action |
| `handleSaveStage(payload)` | payload: Object | Persists stage data changes via Vuex action |
| `handleSaveProjectInfo()` | None | Updates project metadata with validation |
| `handleDraftGenerated(data)` | data: Object | Refreshes project after JianyingPro draft generation |

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:260-409]()

---

## State Management Integration

Both views integrate with the Vuex store's `projects` module for centralized state management and API interaction.

### Vuex Store Structure

```mermaid
graph TB
    VuexStore["Vuex Store<br/>projects module"]
    
    VuexStore --> State["State<br/>projects: []<br/>pagination: {...}"]
    VuexStore --> Actions["Actions"]
    VuexStore --> Mutations["Mutations"]
    
    Actions --> FetchProjects["fetchProjects<br/>GET /api/projects/"]
    Actions --> FetchProject["fetchProject<br/>GET /api/projects/{id}/"]
    Actions --> FetchProjectStages["fetchProjectStages<br/>GET /api/projects/{id}/stages/"]
    Actions --> ExecuteStage["executeStage<br/>POST .../execute_stage/"]
    Actions --> UpdateProject["updateProject<br/>PATCH /api/projects/{id}/"]
    Actions --> UpdateStageData["updateStageData<br/>PATCH .../stages/{stageName}/"]
    Actions --> DeleteProject["deleteProject<br/>DELETE /api/projects/{id}/"]
    
    FetchProjects --> API["Backend API"]
    FetchProject --> API
    FetchProjectStages --> API
    ExecuteStage --> API
    UpdateProject --> API
    UpdateStageData --> API
    DeleteProject --> API
```

**Sources:** [frontend/src/views/projects/ProjectList.vue:157-208](), [frontend/src/views/projects/ProjectDetail.vue:261-402]()

### Action Usage Patterns

The views use `mapActions` to bind Vuex actions to component methods:

```javascript
// ProjectList.vue
...mapActions('projects', ['fetchProjects', 'deleteProject'])

// ProjectDetail.vue
...mapActions('projects', [
  'fetchProject',
  'fetchProjectStages', 
  'executeStage',
  'updateProject',
  'updateStageData'
])
```

**Sources:** [frontend/src/views/projects/ProjectList.vue:192](), [frontend/src/views/projects/ProjectDetail.vue:261]()

---

## Shared Components

Both views utilize several shared components from the component library:

### Component Dependencies

| Component | Path | Purpose | Used By |
|-----------|------|---------|---------|
| `StatusBadge` | `@/components/common/StatusBadge.vue` | Displays project or stage status with color coding | Both |
| `LoadingContainer` | `@/components/common/LoadingContainer.vue` | Shows loading spinner during async operations | Both |
| `PageCard` | `@/components/common/PageCard.vue` | Layout wrapper with header and content slots | `ProjectList` |
| `StageContent` | `@/components/projects/StageContent.vue` | Renders stage-specific UI (×5 instances) | `ProjectDetail` |
| `JianyingDraftButton` | `@/components/projects/JianyingDraftButton.vue` | Triggers JianyingPro draft generation with SSE progress | Both |

**Sources:** [frontend/src/views/projects/ProjectList.vue:158-171](), [frontend/src/views/projects/ProjectDetail.vue:223-237]()

---

## Data Flow Summary

### Complete Data Flow: Project Creation to Completion

```mermaid
graph TB
    User["User"]
    User --> CreateNav["Navigate to /projects/create"]
    CreateNav --> CreateForm["ProjectDetailNew.vue<br/>Fill form + Submit"]
    CreateForm --> API1["POST /api/projects/"]
    API1 --> DB["SQLite Database<br/>Project + 5 ProjectStages"]
    
    DB --> ListPage["Navigate to /projects"]
    ListPage --> ProjectList["ProjectList.vue<br/>Display projects"]
    ProjectList --> DetailNav["Click project name"]
    DetailNav --> ProjectDetail["ProjectDetail.vue<br/>Load project + stages"]
    
    ProjectDetail --> WS["WebSocket Connect<br/>websocketClient"]
    ProjectDetail --> TabSwitch["Switch to stage tab"]
    TabSwitch --> StageContent["StageContent.vue<br/>stage-type prop"]
    
    StageContent --> Execute["Click Execute"]
    Execute --> API2["POST .../execute_stage/"]
    API2 --> Celery["Celery Task Queue"]
    Celery --> Processor["StageProcessor<br/>LLM/T2I/I2V"]
    
    Processor --> Progress["Redis Pub/Sub<br/>Progress events"]
    Progress --> WS
    WS --> StageContent
    StageContent --> UIUpdate["Real-time UI updates"]
    
    Processor --> Complete["Stage completion"]
    Complete --> DB
    Complete --> WS
    WS --> ProjectDetail
    ProjectDetail --> Refresh["Fetch updated data"]
```

**Sources:** [frontend/src/views/projects/ProjectList.vue:1-274](), [frontend/src/views/projects/ProjectDetail.vue:1-433]()

---

## Routing Configuration

The project management views are registered in the Vue Router configuration:

```javascript
// Typical route configuration (not shown in provided files)
{
  path: '/projects',
  component: ProjectList,
  name: 'ProjectList'
},
{
  path: '/projects/:id',
  component: ProjectDetail,
  name: 'ProjectDetail',
  props: true
},
{
  path: '/projects/create',
  component: ProjectDetailNew,
  name: 'ProjectCreate'
}
```

The `ProjectDetail` component accesses the project ID via `this.$route.params.id` in multiple lifecycle hooks and methods.

**Sources:** [frontend/src/views/projects/ProjectDetail.vue:272-309]()

---

# Page: JianyingDraftButton Component

# JianyingDraftButton Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/projects/JianyingDraftButton.vue

</details>



## Purpose and Scope

This document details the `JianyingDraftButton` Vue component, which provides a user interface control for generating JianyingPro video editor draft projects from completed AI Story projects. The component handles the draft generation workflow, displays progress feedback via a modal dialog, and integrates with the Vuex store to trigger the backend API.

For information about the backend draft generation service and API endpoint, see [JianyingDraftGenerator Service](#7.1). For the complete end-to-end draft generation workflow, see [Draft Generation Workflow](#7.3). For parent components that use this button, see [Project Management Views](#3.1).

---

## Component Overview

The `JianyingDraftButton` component is a self-contained Vue 2 single-file component located at [frontend/src/components/projects/JianyingDraftButton.vue:1-214](). It encapsulates the complete UI flow for generating JianyingPro drafts, including:

- A clickable button with dynamic text and loading states
- A modal dialog that displays generation progress
- Success and error message handling
- Integration with the Vuex `projects` module

The component is designed to be reusable across different views (e.g., project list, project detail) and requires minimal props to function.

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:1-214]()

---

## Component Props Interface

The component accepts three props that configure its behavior:

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `projectId` | String | Yes | - | Unique identifier of the project for which to generate the draft |
| `project` | Object | No | `null` | Project data object containing status and metadata |
| `options` | Object | No | `{}` | Optional parameters to pass to the draft generation API |

### Props Usage

```javascript
// Example usage in parent component
<JianyingDraftButton
  :project-id="project.id"
  :project="project"
  :options="{ include_background_music: true }"
/>
```

The `project` prop is used to determine button availability via the `canGenerate` computed property [frontend/src/components/projects/JianyingDraftButton.vue:132-137](). The `options` prop is forwarded to the Vuex action without modification [frontend/src/components/projects/JianyingDraftButton.vue:160-163]().

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:105-119]()

---

## Component State Management

### Data Properties

The component maintains local state for the draft generation process:

| Property | Type | Initial Value | Purpose |
|----------|------|---------------|---------|
| `isGenerating` | Boolean | `false` | Tracks whether generation is in progress |
| `progress` | Number | `0` | Progress percentage (0-100) |
| `progressMessage` | String | `'准备生成...'` | Current status message displayed in modal |
| `draftPath` | String | `''` | File path of generated draft (on success) |
| `videoCount` | Number/Null | `null` | Number of video clips included in draft |
| `errorMessage` | String | `''` | Error message (on failure) |
| `ws` | Object/Null | `null` | WebSocket reference (currently unused) |

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:120-129]()

### Computed Properties

#### canGenerate

Determines whether the generate button should be enabled:

```javascript
canGenerate() {
  if (!this.project) return false;
  return this.project.status === 'completed' || this.project.status === 'processing';
}
```

The component allows generation if the project status is either `'completed'` or `'processing'`. The inline comment notes this is simplified logic [frontend/src/components/projects/JianyingDraftButton.vue:135]() - ideally it should validate that the `video_generation` stage specifically is complete.

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:132-137]()

#### buttonText

Returns dynamic button text based on component state:

| Condition | Button Text |
|-----------|-------------|
| `isGenerating === true` | `'生成中...'` (Generating...) |
| `project.jianying_draft_path` exists | `'重新生成草稿'` (Regenerate Draft) |
| Default | `'生成剪映草稿'` (Generate JianYing Draft) |

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:138-142]()

---

## Draft Generation Flow

The following state diagram illustrates the component's generation workflow:

### Draft Generation State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: Component Mounted
    
    Idle --> Generating: handleGenerate() Called
    
    state Generating {
        [*] --> PreparingRequest: Set isGenerating=true
        PreparingRequest --> OpenModal: progressModal.showModal()
        OpenModal --> CallingAPI: generateJianyingDraft()
        CallingAPI --> WaitingResponse: Async Call
    }
    
    Generating --> Success: API Returns Success
    Generating --> Error: API Throws Error
    
    state Success {
        [*] --> DisplayResult: Set draftPath, videoCount
        DisplayResult --> UpdateProgress: progress=100
        UpdateProgress --> AutoClose: setTimeout(2000ms)
        AutoClose --> [*]
    }
    
    state Error {
        [*] --> DisplayError: Set errorMessage
        DisplayError --> [*]
    }
    
    Success --> Idle: Modal Closed
    Error --> ManualClose: User Clicks Close
    ManualClose --> Idle: closeProgressModal()
    
    Idle --> [*]: Component Destroyed
```

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:147-184]()

### handleGenerate Method

The `handleGenerate()` method orchestrates the entire generation process [frontend/src/components/projects/JianyingDraftButton.vue:147-184]():

1. **Initialize State** (lines 149-154):
   - Set `isGenerating = true`
   - Reset `progress`, `progressMessage`, `draftPath`, `videoCount`, `errorMessage`

2. **Open Modal** (line 157):
   - Show the progress modal dialog using `this.$refs.progressModal.showModal()`

3. **Call Vuex Action** (lines 160-163):
   - Dispatch `generateJianyingDraft` action with `projectId` and `options`
   - Action returns a promise

4. **Handle Success** (lines 166-177):
   - Extract `draft_path` and `video_count` from result
   - Update progress to 100%
   - Auto-close modal after 2-second delay
   - Reset `isGenerating` flag

5. **Handle Error** (lines 179-183):
   - Extract error message from response or exception
   - Display in modal via `errorMessage` property
   - Log to console
   - User must manually close modal

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:147-184]()

---

## Vuex Integration

The component integrates with the Vuex store via the `projects` module:

### Integration Diagram

```mermaid
graph LR
    subgraph "JianyingDraftButton.vue"
        Button["Button Click<br/>@click handler"]
        Method["handleGenerate()<br/>method"]
        Button --> Method
    end
    
    subgraph "Vuex Store"
        Action["generateJianyingDraft<br/>action"]
        State["projects state"]
    end
    
    subgraph "Backend API"
        Endpoint["/api/projects/:id/generate_jianying_draft"]
        Service["JianyingDraftService"]
        Endpoint --> Service
    end
    
    Method -->|"mapActions dispatch"| Action
    Action -->|"HTTP POST"| Endpoint
    Service -->|"Response:<br/>{draft_path, video_count}"| Action
    Action -->|"Return result"| Method
    
    Method -->|"Update local state:<br/>draftPath, videoCount"| Method
    
    Action -.->|"Optional: commit mutation"| State
```

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:100-101](), [frontend/src/components/projects/JianyingDraftButton.vue:145](), [frontend/src/components/projects/JianyingDraftButton.vue:160-163]()

### Action Mapping

The component uses Vue's `mapActions` helper to bind the Vuex action:

```javascript
methods: {
  ...mapActions('projects', ['generateJianyingDraft']),
  // ...
}
```

The action is called with this payload:

```javascript
const result = await this.generateJianyingDraft({
  projectId: this.projectId,
  options: this.options,
});
```

The action is expected to return an object with these properties:
- `draft_path`: String path to the generated draft folder
- `video_count`: Number of video clips included

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:145](), [frontend/src/components/projects/JianyingDraftButton.vue:160-163]()

---

## UI Template Structure

The component's template consists of two main sections: the button and the modal dialog.

### Template Component Hierarchy

```mermaid
graph TB
    Root["div.jianying-draft-button"]
    
    subgraph Button ["Button Element"]
        BtnEl["button.btn.btn-primary.btn-sm"]
        BtnIcon["svg (video editor icon)"]
        BtnText["{{ buttonText }}"]
        
        BtnEl --> BtnIcon
        BtnEl --> BtnText
    end
    
    subgraph Modal ["dialog.modal (ref='progressModal')"]
        ModalBox["div.modal-box"]
        ModalTitle["h3: '生成剪映草稿'"]
        
        subgraph Progress ["Progress Section"]
            ProgressHeader["div.flex: message + percentage"]
            ProgressBar["progress.progress.progress-primary"]
        end
        
        subgraph Alerts ["Alert Messages"]
            SuccessAlert["div.alert.alert-success<br/>(v-if='draftPath')"]
            ErrorAlert["div.alert.alert-error<br/>(v-if='errorMessage')"]
        end
        
        ModalActions["div.modal-action<br/>button: 关闭"]
        
        ModalBox --> ModalTitle
        ModalBox --> Progress
        ModalBox --> Alerts
        ModalBox --> ModalActions
    end
    
    Root --> Button
    Root --> Modal
```

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:1-97]()

### Button Element

The button [frontend/src/components/projects/JianyingDraftButton.vue:4-26]() includes:

- **CSS Classes**: `btn btn-primary btn-sm gap-2` (Tailwind/DaisyUI)
- **Dynamic Class**: `loading` when `isGenerating === true`
- **Disabled State**: When `isGenerating || !canGenerate`
- **Click Handler**: `@click="handleGenerate"`
- **Icon**: SVG video editor icon (hidden when generating)
- **Text**: Dynamic via `buttonText` computed property

### Progress Modal Dialog

The modal uses the native HTML `<dialog>` element [frontend/src/components/projects/JianyingDraftButton.vue:29-95]() with these sections:

#### Progress Indicator

Located at [frontend/src/components/projects/JianyingDraftButton.vue:34-44]():

```vue
<div class="mb-4">
  <div class="flex justify-between text-sm mb-2">
    <span>{{ progressMessage }}</span>
    <span>{{ progress }}%</span>
  </div>
  <progress class="progress progress-primary w-full" :value="progress" max="100"></progress>
</div>
```

Displays the current `progressMessage` and numeric `progress` percentage.

#### Success Alert

Shown when `draftPath` is set [frontend/src/components/projects/JianyingDraftButton.vue:47-66]():

- Displays "草稿生成成功！" (Draft Generated Successfully!)
- Shows the `draftPath` value
- Shows `videoCount` if available
- Includes a green checkmark icon

#### Error Alert

Shown when `errorMessage` is set [frontend/src/components/projects/JianyingDraftButton.vue:68-83]():

- Displays the error message text
- Includes a red X icon

#### Close Button

Located at [frontend/src/components/projects/JianyingDraftButton.vue:86-92]():

- Triggers `closeProgressModal()` method
- Labeled "关闭" (Close)

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:29-95]()

---

## Modal Lifecycle Management

The component manages the modal's open/close lifecycle through two methods:

### Opening the Modal

The modal is opened programmatically via the native dialog API:

```javascript
this.$refs.progressModal.showModal();
```

This occurs immediately after initializing the generation state in `handleGenerate()` [frontend/src/components/projects/JianyingDraftButton.vue:157]().

### Closing the Modal

The `closeProgressModal()` method [frontend/src/components/projects/JianyingDraftButton.vue:188-196]():

1. Closes the dialog: `this.$refs.progressModal.close()`
2. Waits 300ms for CSS transition
3. Resets state: `progress`, `progressMessage`, `errorMessage`

The modal closes in two scenarios:
- **Auto-close on success**: After 2-second delay [frontend/src/components/projects/JianyingDraftButton.vue:173-176]()
- **Manual close**: User clicks the "关闭" button or encounters an error

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:173-176](), [frontend/src/components/projects/JianyingDraftButton.vue:188-196]()

---

## Component Lifecycle Hooks

### beforeUnmount

The component includes cleanup logic in the `beforeUnmount` hook [frontend/src/components/projects/JianyingDraftButton.vue:199-205]():

```javascript
beforeUnmount() {
  if (this.ws) {
    wsClient.close(this.ws);
    this.ws = null;
  }
}
```

This code is intended to clean up a WebSocket connection. However, in the current implementation:

- The `ws` property is initialized to `null` [frontend/src/components/projects/JianyingDraftButton.vue:128]()
- The `ws` property is never assigned a WebSocket instance
- The `wsClient` import [frontend/src/components/projects/JianyingDraftButton.vue:101]() is unused

This suggests that WebSocket-based progress updates were planned but not implemented. The current implementation relies on the synchronous API response instead. For real-time progress updates during draft generation, future work could integrate WebSocket events similar to the stage execution flow documented in [Real-time Communication](#2.3).

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:101](), [frontend/src/components/projects/JianyingDraftButton.vue:128](), [frontend/src/components/projects/JianyingDraftButton.vue:199-205]()

---

## Error Handling

The component implements comprehensive error handling:

### Error Display Flow

```mermaid
sequenceDiagram
    participant User
    participant Component as JianyingDraftButton
    participant Vuex as Vuex Action
    participant API as Backend API
    
    User->>Component: Click Generate Button
    Component->>Component: Open Modal
    Component->>Vuex: generateJianyingDraft()
    Vuex->>API: POST /api/projects/:id/generate_jianying_draft
    
    alt API Success
        API-->>Vuex: {draft_path, video_count}
        Vuex-->>Component: Return result
        Component->>Component: Display Success Alert
        Component->>Component: Auto-close after 2s
    else API Error
        API-->>Vuex: HTTP Error Response
        Vuex-->>Component: Throw Error
        Component->>Component: Catch in try/catch
        Component->>Component: Extract error.response.data.error
        Component->>Component: Display Error Alert
        Component->>Component: Log to console
        Component->>User: User must close manually
    end
```

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:179-183]()

### Error Message Extraction

The error handler prioritizes multiple possible error sources:

```javascript
catch (error) {
  this.errorMessage = error.response?.data?.error || error.message || '生成失败';
  console.error('生成剪映草稿失败:', error);
}
```

Priority order:
1. `error.response.data.error` - Structured API error message
2. `error.message` - Exception message
3. `'生成失败'` - Fallback generic message

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:181-182]()

---

## Component Styling

The component includes minimal scoped styles [frontend/src/components/projects/JianyingDraftButton.vue:209-213]():

```css
.jianying-draft-button {
  display: inline-block;
}
```

All other styling relies on utility classes from Tailwind CSS and DaisyUI:
- Button classes: `btn`, `btn-primary`, `btn-sm`, `gap-2`, `loading`
- Modal classes: `modal`, `modal-box`, `modal-action`
- Progress classes: `progress`, `progress-primary`, `w-full`
- Alert classes: `alert`, `alert-success`, `alert-error`

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:209-213]()

---

## Usage Examples

### Basic Usage in Project List

```vue
<template>
  <div v-for="project in projects" :key="project.id">
    <h3>{{ project.name }}</h3>
    <JianyingDraftButton
      :project-id="project.id"
      :project="project"
    />
  </div>
</template>

<script>
import JianyingDraftButton from '@/components/projects/JianyingDraftButton.vue';

export default {
  components: { JianyingDraftButton },
  // ...
}
</script>
```

### Usage with Custom Options

```vue
<JianyingDraftButton
  :project-id="projectId"
  :project="project"
  :options="{
    include_background_music: true,
    music_fade_duration: 2.0
  }"
/>
```

### Event Handling in Parent Component

While the current component does not emit events, parent components can listen for Vuex state changes to detect when draft generation completes:

```javascript
computed: {
  ...mapState('projects', ['projects']),
  currentProject() {
    return this.projects.find(p => p.id === this.projectId);
  }
},
watch: {
  'currentProject.jianying_draft_path'(newPath) {
    if (newPath) {
      // Draft was generated, refresh project data
      this.$store.dispatch('projects/fetchProject', this.projectId);
    }
  }
}
```

**Sources:** [frontend/src/components/projects/JianyingDraftButton.vue:1-214]()

---

# Page: Backend API

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/projects/views.py
- backend/config/settings/base.py

</details>



## Purpose and Scope

This document provides an overview of the Django REST Framework API layer that serves as the primary interface between the frontend Vue.js application and the backend services. It covers the ViewSet architecture, JWT authentication mechanism, and the organization of API endpoints. For detailed documentation of individual project management endpoints, see [Project API Endpoints](#4.1). For information about the two execution modes (Celery async vs SSE streaming), see [Stage Execution Modes](#4.2).

The Backend API is responsible for:
- Processing HTTP/REST requests from the frontend
- Authenticating and authorizing users via JWT tokens
- Orchestrating business logic through Django models and serializers
- Enqueuing long-running tasks to Celery workers
- Returning structured JSON responses with appropriate status codes

This layer does **not** perform AI processing directly; instead, it delegates to Celery tasks (documented in [Pipeline Stage Processors](#5)) and manages the overall project lifecycle.

---

## API Architecture Overview

The backend API is built on Django REST Framework (DRF) and follows the ViewSet pattern for organizing endpoints. The architecture implements a clear separation between HTTP concerns (handled by ViewSets), business logic (handled by models and processors), and background processing (handled by Celery).

### Core Components Diagram

```mermaid
graph TB
    subgraph "HTTP Layer"
        URLS["config/urls.py<br/>URL Router"]
        URLS --> ProjectViewSet["ProjectViewSet<br/>apps/projects/views.py:35"]
        URLS --> ProjectStageViewSet["ProjectStageViewSet<br/>apps/projects/views.py:734"]
        URLS --> ProjectModelConfigViewSet["ProjectModelConfigViewSet<br/>apps/projects/views.py:754"]
    end
    
    subgraph "Serialization Layer"
        ProjectViewSet --> PLS["ProjectListSerializer"]
        ProjectViewSet --> PDS["ProjectDetailSerializer"]
        ProjectViewSet --> PCS["ProjectCreateSerializer"]
        ProjectViewSet --> PUS["ProjectUpdateSerializer"]
        ProjectViewSet --> SES["StageExecuteSerializer"]
        ProjectStageViewSet --> PSS["ProjectStageSerializer"]
        ProjectModelConfigViewSet --> PMCS["ProjectModelConfigSerializer"]
    end
    
    subgraph "Data Layer"
        PLS --> ProjectModel["Project Model"]
        PDS --> ProjectModel
        PCS --> ProjectModel
        PSS --> StageModel["ProjectStage Model"]
        PMCS --> ConfigModel["ProjectModelConfig Model"]
    end
    
    subgraph "External Integration"
        ProjectViewSet --> CeleryTasks["Celery Tasks<br/>execute_llm_stage<br/>execute_text2image_stage<br/>execute_image2video_stage"]
        CeleryTasks --> RedisDB0["Redis DB 0<br/>Task Queue"]
    end
    
    ProjectModel --> SQLite["db.sqlite3<br/>SQLite Database"]
    StageModel --> SQLite
    ConfigModel --> SQLite
```

**Sources:** [backend/apps/projects/views.py:35-775](), [backend/config/settings/base.py:115-128]()

---

## Authentication and Authorization

The API uses JWT (JSON Web Token) authentication via the `rest_framework_simplejwt` library. All endpoints except token acquisition require a valid JWT token in the `Authorization` header.

### JWT Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Vue.js Client"
    participant AuthAPI as "/api/token/<br/>TokenObtainPairView"
    participant RefreshAPI as "/api/token/refresh/<br/>TokenRefreshView"
    participant ProjectAPI as "/api/v1/projects/<br/>ProjectViewSet"
    participant JWT as "JWTAuthentication<br/>Middleware"
    participant DB as "SQLite Database"
    
    Client->>AuthAPI: POST /api/token/<br/>{username, password}
    AuthAPI->>DB: Validate credentials
    DB-->>AuthAPI: User object
    AuthAPI-->>Client: {access, refresh}<br/>tokens
    
    Note over Client: Store tokens in<br/>localStorage/sessionStorage
    
    Client->>ProjectAPI: GET /api/v1/projects/<br/>Authorization: Bearer {access}
    ProjectAPI->>JWT: Validate token
    JWT->>JWT: Decode JWT<br/>Extract user_id
    JWT-->>ProjectAPI: request.user = User(id=user_id)
    ProjectAPI->>DB: Filter projects by user
    DB-->>ProjectAPI: Project queryset
    ProjectAPI-->>Client: Project list JSON
    
    Note over Client: Access token expires<br/>after 8 hours
    
    Client->>RefreshAPI: POST /api/token/refresh/<br/>{refresh}
    RefreshAPI->>DB: Validate refresh token<br/>Check blacklist
    DB-->>RefreshAPI: Token valid
    RefreshAPI-->>Client: {access, refresh}<br/>New tokens
```

**Sources:** [backend/config/settings/base.py:161-183]()

### JWT Configuration

The system uses the following JWT settings defined in [backend/config/settings/base.py:161-183]():

| Setting | Value | Description |
|---------|-------|-------------|
| `ACCESS_TOKEN_LIFETIME` | 8 hours | Duration before access token expires |
| `REFRESH_TOKEN_LIFETIME` | 7 days | Duration before refresh token expires |
| `ROTATE_REFRESH_TOKENS` | True | Issue new refresh token on each refresh |
| `BLACKLIST_AFTER_ROTATION` | True | Blacklist old refresh tokens after rotation |
| `AUTH_HEADER_TYPES` | `('Bearer',)` | Expected header format: `Authorization: Bearer <token>` |
| `ALGORITHM` | HS256 | Token signing algorithm |

**Sources:** [backend/config/settings/base.py:161-183]()

---

## ViewSet Architecture

The API follows Django REST Framework's ViewSet pattern, which groups related endpoints under a single class. Each ViewSet provides standard CRUD operations plus custom actions decorated with `@action`.

### ViewSet Hierarchy

```mermaid
graph TB
    subgraph "rest_framework.viewsets"
        ModelViewSet["ModelViewSet<br/>Base DRF class"]
        ReadOnlyModelViewSet["ReadOnlyModelViewSet<br/>Base DRF class"]
    end
    
    ModelViewSet --> ProjectViewSet["ProjectViewSet<br/>views.py:35-732<br/>Full CRUD + 15 custom actions"]
    ModelViewSet --> ProjectModelConfigViewSet["ProjectModelConfigViewSet<br/>views.py:754-774<br/>CRUD for model configs"]
    ReadOnlyModelViewSet --> ProjectStageViewSet["ProjectStageViewSet<br/>views.py:734-751<br/>Read-only stage queries"]
    
    subgraph "ProjectViewSet Actions"
        ProjectViewSet --> CRUD["CRUD Operations:<br/>list, retrieve, create,<br/>update, partial_update,<br/>destroy"]
        ProjectViewSet --> Stages["stages()<br/>List all stages"]
        ProjectViewSet --> Execute["execute_stage()<br/>Start stage processing"]
        ProjectViewSet --> TaskStatus["task_status()<br/>Query Celery task"]
        ProjectViewSet --> Retry["retry_stage()<br/>Retry failed stage"]
        ProjectViewSet --> Pause["pause()<br/>Pause project"]
        ProjectViewSet --> Resume["resume()<br/>Resume project"]
        ProjectViewSet --> Rollback["rollback_stage()<br/>Reset to earlier stage"]
        ProjectViewSet --> ModelConfig["model_config()<br/>update_model_config()"]
        ProjectViewSet --> JY["generate_jianying_draft()<br/>Create video draft"]
        ProjectViewSet --> Others["save_as_template()<br/>export()<br/>statistics()<br/>update_stage_data()"]
    end
    
    subgraph "Authentication & Filtering"
        ProjectViewSet --> IsAuth["permission_classes =<br/>[IsAuthenticated]"]
        ProjectViewSet --> Filters["DjangoFilterBackend<br/>SearchFilter<br/>OrderingFilter"]
    end
```

**Sources:** [backend/apps/projects/views.py:35-775]()

### Permission and Filtering Configuration

All ViewSets require authentication via the `IsAuthenticated` permission class defined at [backend/apps/projects/views.py:42](). The `ProjectViewSet` additionally implements:

**Filtering:** Defined at [backend/apps/projects/views.py:44]()
- `status`: Filter by project status (draft/processing/completed/failed/paused)
- `prompt_template_set`: Filter by associated prompt template set

**Search:** Defined at [backend/apps/projects/views.py:45]()
- Search across `name`, `description`, and `original_topic` fields

**Ordering:** Defined at [backend/apps/projects/views.py:46-47]()
- Default: `-created_at` (newest first)
- Available: `created_at`, `updated_at`, `name`

**Sources:** [backend/apps/projects/views.py:42-47]()

---

## Serializer Layer

Serializers handle the transformation between Django model instances and JSON representations. The `ProjectViewSet` uses different serializers for different operations, selected dynamically by `get_serializer_class()` at [backend/apps/projects/views.py:57-67]().

### Serializer Selection Logic

```mermaid
graph LR
    Action["ViewSet Action"] --> Check{Check action type}
    Check -->|"action == 'list'"| PLS["ProjectListSerializer<br/>Lightweight list view"]
    Check -->|"action == 'retrieve'"| PDS["ProjectDetailSerializer<br/>Full project details"]
    Check -->|"action == 'create'"| PCS["ProjectCreateSerializer<br/>Project creation"]
    Check -->|"action in ['update',<br/>'partial_update']"| PUS["ProjectUpdateSerializer<br/>Project updates"]
    Check -->|"default"| PDS
    
    Execute["execute_stage action"] --> SES["StageExecuteSerializer<br/>Stage execution params"]
    Retry["retry_stage action"] --> SRS["StageRetrySerializer<br/>Stage retry params"]
    Stages["stages action"] --> PSS["ProjectStageSerializer<br/>Stage details"]
    ModelConfigAction["model_config actions"] --> PMCS["ProjectModelConfigSerializer<br/>Model provider config"]
```

**Sources:** [backend/apps/projects/views.py:57-67](), [backend/apps/projects/serializers.py:1-300]()

### Key Serializers

| Serializer | Purpose | Key Fields |
|------------|---------|------------|
| `ProjectListSerializer` | List view (lightweight) | `id`, `name`, `status`, `created_at`, basic metadata |
| `ProjectDetailSerializer` | Detail view (comprehensive) | All project fields + nested `stages` + `model_config` |
| `ProjectCreateSerializer` | Create new projects | `name`, `description`, `original_topic`, `prompt_template_set` |
| `ProjectUpdateSerializer` | Update existing projects | Editable fields only |
| `StageExecuteSerializer` | Execute stage action | `stage_name`, `input_data`, validation logic |
| `ProjectStageSerializer` | Stage information | `stage_type`, `status`, `input_data`, `output_data`, `error_message` |

**Sources:** [backend/apps/projects/serializers.py:1-300]()

---

## Request/Response Patterns

### Standard CRUD Operations

The `ProjectViewSet` provides standard REST endpoints through `ModelViewSet` inheritance:

| Method | Endpoint | Action | Description |
|--------|----------|--------|-------------|
| GET | `/api/v1/projects/` | `list()` | List user's projects with pagination |
| POST | `/api/v1/projects/` | `create()` | Create new project |
| GET | `/api/v1/projects/{id}/` | `retrieve()` | Get project details |
| PUT | `/api/v1/projects/{id}/` | `update()` | Full update |
| PATCH | `/api/v1/projects/{id}/` | `partial_update()` | Partial update |
| DELETE | `/api/v1/projects/{id}/` | `destroy()` | Delete project |

All list endpoints return paginated responses with the following structure:

```json
{
    "count": 42,
    "next": "http://localhost:8000/api/v1/projects/?page=2",
    "previous": null,
    "results": [ /* Project objects */ ]
}
```

The pagination is configured at [backend/config/settings/base.py:123-124]() with a page size of 20.

**Sources:** [backend/apps/projects/views.py:35-76](), [backend/config/settings/base.py:115-128]()

### Custom Action Endpoints

Custom actions are defined using the `@action` decorator. These endpoints follow the pattern `/api/v1/projects/{id}/{action_name}/` for detail actions or `/api/v1/projects/{action_name}/` for list actions.

**Detail Actions (require project ID):**

```mermaid
graph TB
    ProjectID["/api/v1/projects/{id}/"] --> Stages["stages/<br/>GET: List all stage states"]
    ProjectID --> Execute["execute_stage/<br/>POST: Start stage processing"]
    ProjectID --> TaskStatus["task-status/?task_id=xxx<br/>GET: Check Celery task status"]
    ProjectID --> Retry["retry-stage/<br/>POST: Retry failed stage"]
    ProjectID --> Pause["pause/<br/>POST: Pause processing"]
    ProjectID --> Resume["resume/<br/>POST: Resume processing"]
    ProjectID --> Rollback["rollback-stage/<br/>POST: Reset to earlier stage"]
    ProjectID --> MC["model-config/<br/>GET: Get model config"]
    ProjectID --> UMC["update-model-config/<br/>PATCH: Update model config"]
    ProjectID --> JY["generate_jianying_draft/<br/>POST: Create JianyingPro draft"]
    ProjectID --> UpdateStage["update-stage-data/<br/>PATCH: Update stage data"]
    ProjectID --> SaveTemplate["save-as-template/<br/>POST: Save as template"]
    ProjectID --> Export["export/<br/>POST: Export video"]
```

**List Actions (no project ID required):**

- `/api/v1/projects/statistics/` (GET): Aggregate statistics for user's projects

**Sources:** [backend/apps/projects/views.py:77-617]()

### Error Response Format

All error responses follow a consistent JSON structure:

```json
{
    "error": "Error message describing what went wrong"
}
```

For validation errors from serializers, DRF returns:

```json
{
    "field_name": ["Error message for this field"],
    "another_field": ["Another error message"]
}
```

Common HTTP status codes used:

| Code | Usage |
|------|-------|
| 200 OK | Successful GET/PATCH request |
| 201 Created | Successful POST creation |
| 202 Accepted | Async task started (Celery) |
| 400 Bad Request | Validation error or invalid state transition |
| 404 Not Found | Resource does not exist |
| 500 Internal Server Error | Unexpected server error |

**Sources:** [backend/apps/projects/views.py:1-775]()

---

## Data Access and Security

### User Isolation

All ViewSets implement user isolation through `get_queryset()` methods that filter by the authenticated user. This ensures users can only access their own resources.

**ProjectViewSet queryset filtering** at [backend/apps/projects/views.py:49-55]():

```python
def get_queryset(self):
    return (
        Project.objects.filter(user=self.request.user)
        .select_related("user", "prompt_template_set")
        .prefetch_related("stages")
    )
```

**ProjectStageViewSet queryset filtering** at [backend/apps/projects/views.py:747-751]():

```python
def get_queryset(self):
    return ProjectStage.objects.filter(
        project__user=self.request.user
    ).select_related("project")
```

This pattern ensures that even if a user somehow obtains another user's project ID, they cannot access it through the API.

**Sources:** [backend/apps/projects/views.py:49-55](), [backend/apps/projects/views.py:747-751]()

### Query Optimization

The ViewSets use Django ORM optimizations to prevent N+1 query problems:

- `select_related()`: Used for ForeignKey relationships (`user`, `prompt_template_set`, `project`)
- `prefetch_related()`: Used for reverse ForeignKey relationships (`stages`) and ManyToMany relationships (`rewrite_providers`, `storyboard_providers`, etc.)

Example from `ProjectModelConfigViewSet` at [backend/apps/projects/views.py:762-774]():

```python
return (
    ProjectModelConfig.objects.filter(project__user=self.request.user)
    .select_related("project")
    .prefetch_related(
        "rewrite_providers",
        "storyboard_providers",
        "image_providers",
        "camera_providers",
        "video_providers",
    )
)
```

**Sources:** [backend/apps/projects/views.py:49-55](), [backend/apps/projects/views.py:762-774]()

---

## Async Task Integration

The API integrates with Celery for long-running operations. The primary pattern is the `execute_stage` action, which can operate in two modes (detailed in [Stage Execution Modes](#4.2)):

### Celery Async Mode (Default)

When `use_streaming=false` (the default), the `_execute_stage_async()` method at [backend/apps/projects/views.py:153-207]() dispatches work to Celery:

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant API as "ProjectViewSet<br/>execute_stage()"
    participant Celery as "Celery Worker"
    participant RedisQueue as "Redis DB 0<br/>Task Queue"
    participant RedisPubSub as "Redis DB 2<br/>Pub/Sub"
    
    Client->>API: POST /api/v1/projects/{id}/execute_stage/<br/>{stage_name: "rewrite"}
    API->>API: _execute_stage_async()
    API->>RedisQueue: Enqueue task<br/>execute_llm_stage.delay()
    RedisQueue-->>API: task_id
    API-->>Client: 202 ACCEPTED<br/>{task_id, channel}
    
    Note over Client: Subscribe to WebSocket<br/>channel for updates
    
    Celery->>RedisQueue: Pull task
    Celery->>Celery: Process stage
    loop Progress Updates
        Celery->>RedisPubSub: Publish progress
        RedisPubSub-->>Client: WebSocket event
    end
    Celery->>RedisPubSub: Publish completion
    RedisPubSub-->>Client: Final status
```

The response includes:
- `task_id`: Celery task ID for status queries
- `channel`: Redis channel name for WebSocket subscriptions (format: `ai_story:project:{id}:stage:{name}`)
- `stage`: Stage name being executed
- `message`: Human-readable status message
- `project_id`: Project identifier

**Sources:** [backend/apps/projects/views.py:153-207]()

### Task Status Polling

Clients can poll task status using the `task_status` action at [backend/apps/projects/views.py:333-378](). The endpoint queries Celery's result backend (Redis DB 1) and returns the current state:

| State | Description |
|-------|-------------|
| PENDING | Task waiting in queue |
| STARTED | Task currently executing |
| SUCCESS | Task completed successfully |
| FAILURE | Task failed with error |
| RETRY | Task being retried after failure |

**Sources:** [backend/apps/projects/views.py:333-378]()

---

## URL Routing Structure

The API endpoints are organized under the `/api/v1/` prefix. The routing is defined in `config/urls.py` using DRF's router system:

```python
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'stages', ProjectStageViewSet, basename='projectstage')
router.register(r'model-configs', ProjectModelConfigViewSet, basename='modelconfig')
```

This generates the following URL patterns:

| ViewSet | Base URL |
|---------|----------|
| ProjectViewSet | `/api/v1/projects/` |
| ProjectStageViewSet | `/api/v1/stages/` |
| ProjectModelConfigViewSet | `/api/v1/model-configs/` |

Custom actions are appended to the base URL as described in the "Custom Action Endpoints" section above.

**Sources:** [backend/config/urls.py:1-50]()

---

## Summary

The Backend API provides a comprehensive REST interface for managing AI video generation projects. Key architectural principles include:

1. **Authentication**: JWT-based token authentication with automatic user isolation
2. **ViewSet Pattern**: Organized endpoints grouped by resource type
3. **Serializer Flexibility**: Different serializers for different operations optimize payload size
4. **Async Integration**: Seamless handoff to Celery for long-running AI operations
5. **Query Optimization**: Eager loading prevents N+1 query problems
6. **Error Handling**: Consistent error response format across all endpoints

For implementation details of specific endpoints, see [Project API Endpoints](#4.1). For information about the two execution modes and their trade-offs, see [Stage Execution Modes](#4.2).

**Sources:** [backend/apps/projects/views.py:1-775](), [backend/config/settings/base.py:115-195]()

---

# Page: Project API Endpoints

# Project API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/projects/views.py

</details>



This document provides a comprehensive reference for all REST API endpoints exposed by the `ProjectViewSet` class. These endpoints enable frontend clients to manage AI story projects, execute pipeline stages, monitor task progress, and control project workflows.

For information about the two execution modes (Celery async vs SSE streaming) and their implementation details, see [Stage Execution Modes](#4.2). For details on the pipeline stages themselves, see [Pipeline Stage Processors](#5).

**Sources**: [backend/apps/projects/views.py:35-775]()

---

## Endpoint Overview

The `ProjectViewSet` provides 19 endpoints organized into the following categories:

**Standard CRUD Operations**
- List, retrieve, create, update, and delete projects

**Stage Execution & Control**
- Execute stages, monitor task status, retry failures, and rollback

**Project Workflow Management**
- Pause, resume, and export projects

**Configuration Management**
- Manage model configurations and save templates

**Data Management**
- Update stage data, view statistics, and generate JianyingPro drafts

```mermaid
graph TB
    subgraph "CRUD_Endpoints"
        LIST["GET /api/v1/projects/<br/>ProjectViewSet.list()"]
        RETRIEVE["GET /api/v1/projects/{id}/<br/>ProjectViewSet.retrieve()"]
        CREATE["POST /api/v1/projects/<br/>ProjectViewSet.create()"]
        UPDATE["PATCH /api/v1/projects/{id}/<br/>ProjectViewSet.partial_update()"]
        DELETE["DELETE /api/v1/projects/{id}/<br/>ProjectViewSet.destroy()"]
    end
    
    subgraph "Stage_Execution"
        EXECUTE["POST /api/v1/projects/{id}/execute_stage/<br/>execute_stage()"]
        TASK_STATUS["GET /api/v1/projects/{id}/task-status/<br/>task_status()"]
        RETRY["POST /api/v1/projects/{id}/retry-stage/<br/>retry_stage()"]
        ROLLBACK["POST /api/v1/projects/{id}/rollback-stage/<br/>rollback_stage()"]
        STAGES["GET /api/v1/projects/{id}/stages/<br/>stages()"]
    end
    
    subgraph "Workflow_Control"
        PAUSE["POST /api/v1/projects/{id}/pause/<br/>pause()"]
        RESUME["POST /api/v1/projects/{id}/resume/<br/>resume()"]
        EXPORT["POST /api/v1/projects/{id}/export/<br/>export()"]
    end
    
    subgraph "Configuration"
        MODEL_CONFIG["GET /api/v1/projects/{id}/model-config/<br/>model_config()"]
        UPDATE_CONFIG["PATCH /api/v1/projects/{id}/update-model-config/<br/>update_model_config()"]
        SAVE_TEMPLATE["POST /api/v1/projects/{id}/save-as-template/<br/>save_as_template()"]
    end
    
    subgraph "Data_Management"
        UPDATE_STAGE["PATCH /api/v1/projects/{id}/update-stage-data/<br/>update_stage_data()"]
        STATS["GET /api/v1/projects/statistics/<br/>statistics()"]
        JIANYING["POST /api/v1/projects/{id}/generate_jianying_draft/<br/>generate_jianying_draft()"]
    end
    
    style EXECUTE fill:#ffe1e1
    style JIANYING fill:#e1f5ff
```

**Sources**: [backend/apps/projects/views.py:35-775]()

---

## Authentication & Permissions

All endpoints require authentication via JWT tokens. The `ProjectViewSet` enforces `IsAuthenticated` permission at the class level.

```python
permission_classes = [IsAuthenticated]
```

Each endpoint automatically filters results to only include projects owned by the authenticated user via `get_queryset()`.

**Sources**: [backend/apps/projects/views.py:42](), [backend/apps/projects/views.py:49-55]()

---

## Standard CRUD Endpoints

### List Projects

**Endpoint**: `GET /api/v1/projects/`

Returns a paginated list of projects for the authenticated user with filtering, searching, and ordering capabilities.

**Query Parameters**:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `status` | string | Filter by project status | `?status=completed` |
| `prompt_template_set` | UUID | Filter by template set ID | `?prompt_template_set=uuid` |
| `search` | string | Search name, description, or topic | `?search=romance` |
| `ordering` | string | Order by field (prefix `-` for desc) | `?ordering=-created_at` |
| `page` | integer | Page number | `?page=2` |
| `page_size` | integer | Results per page | `?page_size=20` |

**Response**: Uses `ProjectListSerializer` which returns a lightweight representation suitable for list views.

**Sources**: [backend/apps/projects/views.py:43-47](), [backend/apps/projects/views.py:49-55](), [backend/apps/projects/views.py:57-67]()

---

### Retrieve Project

**Endpoint**: `GET /api/v1/projects/{id}/`

Returns detailed information about a specific project including all stages, model configuration, and template set.

**Response**: Uses `ProjectDetailSerializer` which includes:
- Project metadata (name, description, status, etc.)
- Nested `stages` array with all 5 pipeline stages
- Associated `prompt_template_set` details
- Related `model_config` (if configured)

**Sources**: [backend/apps/projects/views.py:57-67]()

---

### Create Project

**Endpoint**: `POST /api/v1/projects/`

Creates a new project and automatically initializes all 5 pipeline stages in `pending` status.

**Request Body** (via `ProjectCreateSerializer`):

```json
{
  "name": "My Story Project",
  "description": "A romantic story about...",
  "original_topic": "A couple meets in Paris during autumn",
  "prompt_template_set": "uuid-of-template-set",
  "aspect_ratio": "9:16"
}
```

**Response**: Full project details with initialized stages.

**Automatic Actions**:
- Sets `user` to authenticated user via `perform_create()`
- Creates 5 `ProjectStage` records (rewrite, storyboard, image_generation, camera_movement, video_generation)
- Sets initial status to `draft`

**Sources**: [backend/apps/projects/views.py:57-67](), [backend/apps/projects/views.py:69-71]()

---

### Update Project

**Endpoint**: `PATCH /api/v1/projects/{id}/`

Updates project metadata. Uses `ProjectUpdateSerializer` to allow partial updates.

**Updatable Fields**:
- `name`, `description`, `original_topic`
- `prompt_template_set`
- `aspect_ratio`

**Note**: Cannot update project `status` directly; use workflow control endpoints instead.

**Sources**: [backend/apps/projects/views.py:57-67]()

---

### Delete Project

**Endpoint**: `DELETE /api/v1/projects/{id}/`

Deletes a project and all associated stages. Performs soft validation via `perform_destroy()`.

**Response**: `204 No Content`

**Cascade Behavior**: Due to database foreign key constraints, deleting a project also deletes:
- All associated `ProjectStage` records
- Associated `ProjectModelConfig` (if exists)

**Sources**: [backend/apps/projects/views.py:73-75]()

---

## Stage Management Endpoints

### Get Project Stages

**Endpoint**: `GET /api/v1/projects/{id}/stages/`

Returns all 5 pipeline stages for a project with their current status, input/output data, and execution metadata.

**Response**:

```json
[
  {
    "id": "uuid",
    "stage_type": "rewrite",
    "status": "completed",
    "input_data": {...},
    "output_data": {...},
    "retry_count": 0,
    "error_message": "",
    "started_at": "2024-01-01T10:00:00Z",
    "completed_at": "2024-01-01T10:05:00Z"
  },
  {
    "stage_type": "storyboard",
    "status": "processing",
    ...
  },
  ...
]
```

**Sources**: [backend/apps/projects/views.py:77-99]()

---

### Execute Stage

**Endpoint**: `POST /api/v1/projects/{id}/execute_stage/`

The primary endpoint for triggering pipeline stage execution. Supports two execution modes: **Celery async** (default, recommended) and **SSE streaming** (legacy).

#### Request Body

```json
{
  "stage_name": "rewrite",
  "input_data": {
    "custom_key": "custom_value"
  },
  "use_streaming": false
}
```

**Parameters**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `stage_name` | string | Yes | One of: `rewrite`, `storyboard`, `image_generation`, `camera_movement`, `video_generation` |
| `input_data` | object | No | Stage-specific input parameters |
| `use_streaming` | boolean | No | `false` = Celery async (default), `true` = SSE streaming |

#### Mode 1: Celery Async (Default)

When `use_streaming=false` or omitted, the endpoint enqueues a Celery task and returns immediately.

**Response** (`202 Accepted`):

```json
{
  "task_id": "celery-task-uuid",
  "channel": "ai_story:project:xxx:stage:rewrite",
  "stage": "rewrite",
  "message": "阶段 rewrite 任务已启动",
  "project_id": "project-uuid"
}
```

**Client Workflow**:
1. Call this endpoint to start execution
2. Use returned `channel` to subscribe to WebSocket for real-time updates
3. Or poll `task_status` endpoint using returned `task_id`

**Task Routing**:
- LLM stages (`rewrite`, `storyboard`, `camera_movement`) → `execute_llm_stage.delay()`
- Text-to-image (`image_generation`) → `execute_text2image_stage.delay()`
- Image-to-video (`video_generation`) → `execute_image2video_stage.delay()`

**Sources**: [backend/apps/projects/views.py:101-152](), [backend/apps/projects/views.py:153-207]()

#### Mode 2: SSE Streaming (Legacy)

When `use_streaming=true`, returns a Server-Sent Events stream with real-time progress updates.

**Response**: `Content-Type: text/event-stream`

```
data: {"type": "progress", "stage": "rewrite", "progress": 10}

data: {"type": "content", "content": "Generated text chunk..."}

data: {"type": "complete", "result": {...}}
```

**Note**: Requires ASGI server (Daphne/Uvicorn). Blocks HTTP connection for entire execution duration. Not recommended for production.

**Sources**: [backend/apps/projects/views.py:209-330]()

---

```mermaid
sequenceDiagram
    participant C as "Client"
    participant V as "ProjectViewSet<br/>execute_stage()"
    participant CE as "Celery Task<br/>execute_llm_stage"
    participant R as "Redis<br/>DB 2 (Pub/Sub)"
    participant WS as "WebSocket<br/>Channels"
    
    Note over C,WS: Mode 1: Celery Async (Recommended)
    
    C->>V: "POST /projects/{id}/execute_stage/"
    Note right of C: "Body: {stage_name, input_data}"
    
    V->>CE: "enqueue task via delay()"
    Note right of V: "_execute_stage_async()"
    
    V-->>C: "202 Accepted"
    Note left of V: "{task_id, channel, message}"
    
    C->>WS: "Subscribe to channel"
    Note right of C: "ai_story:project:xxx:stage:rewrite"
    
    CE->>CE: "Process stage<br/>(LLMStageProcessor)"
    
    loop "Progress Updates"
        CE->>R: "Publish progress event"
        R->>WS: "Forward to subscribers"
        WS->>C: "WebSocket message"
    end
    
    CE->>R: "Publish stage complete"
    R->>WS: "Forward complete event"
    WS->>C: "Final status"
    
    Note over C,WS: Mode 2: SSE Streaming (Legacy)
    
    C->>V: "POST /projects/{id}/execute_stage/"
    Note right of C: "Body: {stage_name, use_streaming: true}"
    
    V->>V: "Start background thread<br/>_execute_stage_streaming()"
    
    V-->>C: "StreamingHttpResponse"
    Note left of V: "Content-Type: text/event-stream"
    
    loop "Direct Streaming"
        V->>V: "Process in thread<br/>(LLMStageProcessor.process_stream)"
        V-->>C: "SSE event chunks"
    end
    
    V-->>C: "Stream ends"
```

**Sources**: [backend/apps/projects/views.py:101-330]()

---

### Get Task Status

**Endpoint**: `GET /api/v1/projects/{id}/task-status/?task_id={celery_task_id}`

Queries the status of a Celery task using `AsyncResult`.

**Query Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `task_id` | string | Yes | Celery task ID returned from `execute_stage` |

**Response**:

```json
{
  "task_id": "celery-task-uuid",
  "state": "SUCCESS",
  "project_id": "project-uuid",
  "result": {
    "stage_type": "rewrite",
    "status": "completed"
  },
  "info": "任务执行成功"
}
```

**Possible States**:
- `PENDING` - Task waiting to execute
- `STARTED` - Task currently executing
- `SUCCESS` - Task completed successfully
- `FAILURE` - Task failed with error
- `RETRY` - Task is retrying after failure

**Sources**: [backend/apps/projects/views.py:332-378]()

---

### Retry Stage

**Endpoint**: `POST /api/v1/projects/{id}/retry-stage/`

Retries a failed stage by resetting its status and incrementing the retry counter.

**Request Body**:

```json
{
  "stage_name": "rewrite"
}
```

**Response**:

```json
{
  "message": "阶段 文案改写 开始重试 (第1次)",
  "stage": {
    "id": "uuid",
    "stage_type": "rewrite",
    "status": "processing",
    "retry_count": 1,
    ...
  }
}
```

**Implementation Status**: Currently only resets stage status. TODO at line 403-405 indicates Celery task invocation needs to be added.

**Sources**: [backend/apps/projects/views.py:380-412]()

---

### Rollback Stage

**Endpoint**: `POST /api/v1/projects/{id}/rollback-stage/`

Resets a stage and all subsequent stages in the pipeline, allowing re-execution from that point.

**Request Body**:

```json
{
  "stage_name": "storyboard"
}
```

**Behavior**:
1. Identifies target stage position in pipeline
2. Resets target stage and all subsequent stages to `pending` status
3. Clears `output_data`, `error_message`, and timestamps
4. Resets `retry_count` to 0
5. Sets project status to `draft`

**Pipeline Order**:
```
rewrite → storyboard → image_generation → camera_movement → video_generation
```

**Example**: Rollback to `storyboard` resets: `storyboard`, `image_generation`, `camera_movement`, `video_generation`

**Sources**: [backend/apps/projects/views.py:465-512]()

---

## Workflow Control Endpoints

### Pause Project

**Endpoint**: `POST /api/v1/projects/{id}/pause/`

Pauses a processing project by setting its status to `paused`.

**Validation**: Only projects with `status=processing` can be paused.

**Response**:

```json
{
  "message": "项目已暂停",
  "project": {
    "id": "uuid",
    "status": "paused",
    ...
  }
}
```

**Implementation Note**: TODO at line 431 indicates Celery task cancellation needs to be implemented.

**Sources**: [backend/apps/projects/views.py:414-438]()

---

### Resume Project

**Endpoint**: `POST /api/v1/projects/{id}/resume/`

Resumes a paused project by setting its status back to `processing`.

**Validation**: Only projects with `status=paused` can be resumed.

**Response**:

```json
{
  "message": "项目已恢复",
  "project": {
    "id": "uuid",
    "status": "processing",
    ...
  }
}
```

**Implementation Note**: TODO at line 456 indicates pipeline restart logic needs to be implemented.

**Sources**: [backend/apps/projects/views.py:440-463]()

---

### Export Project

**Endpoint**: `POST /api/v1/projects/{id}/export/`

Exports a completed project by compositing video segments and optionally adding subtitles.

**Request Body**:

```json
{
  "include_subtitles": true,
  "video_format": "mp4"
}
```

**Validation**: Only projects with `status=completed` can be exported.

**Implementation Status**: Placeholder endpoint. TODO at lines 584-588 indicates export logic needs implementation.

**Sources**: [backend/apps/projects/views.py:567-596]()

---

## Configuration Endpoints

### Get Model Config

**Endpoint**: `GET /api/v1/projects/{id}/model-config/`

Retrieves or creates the `ProjectModelConfig` for a project, which specifies which AI model providers to use for each stage.

**Response** (via `ProjectModelConfigSerializer`):

```json
{
  "id": "uuid",
  "project": "project-uuid",
  "rewrite_providers": ["provider-uuid-1"],
  "storyboard_providers": ["provider-uuid-2"],
  "image_providers": ["provider-uuid-3"],
  "camera_providers": ["provider-uuid-4"],
  "video_providers": ["provider-uuid-5"]
}
```

**Auto-Creation**: Uses `get_or_create()` to automatically create config if it doesn't exist.

**Sources**: [backend/apps/projects/views.py:514-523]()

---

### Update Model Config

**Endpoint**: `PATCH /api/v1/projects/{id}/update-model-config/`

Updates the project's model provider configuration. Supports partial updates.

**Request Body**:

```json
{
  "rewrite_providers": ["new-provider-uuid"],
  "image_providers": ["provider-1-uuid", "provider-2-uuid"]
}
```

**Behavior**: 
- Uses `partial=True` to allow updating individual provider lists
- Automatically creates config if it doesn't exist

**Sources**: [backend/apps/projects/views.py:525-538]()

---

### Save as Template

**Endpoint**: `POST /api/v1/projects/{id}/save-as-template/`

Saves the current project configuration as a reusable template.

**Request Body**:

```json
{
  "template_name": "My Romantic Story Template",
  "include_model_config": true
}
```

**Implementation Status**: Placeholder endpoint. TODO at lines 554-558 indicates template creation logic needs implementation.

**Planned Features**:
1. Copy project basic information
2. Copy prompt template set configuration
3. Optionally copy model configuration
4. Save as reusable template

**Sources**: [backend/apps/projects/views.py:540-565]()

---

## Data Management Endpoints

### Update Stage Data

**Endpoint**: `PATCH /api/v1/projects/{id}/update-stage-data/`

Manually updates the `input_data` or `output_data` of a specific stage.

**Request Body**:

```json
{
  "stage_name": "rewrite",
  "input_data": {
    "custom_prompt": "Add more emotion"
  },
  "output_data": {
    "rewritten_text": "Updated content..."
  }
}
```

**Behavior**:
- Updates only the fields provided in request body
- Does not change stage status
- Useful for manual corrections or adjustments

**Response**:

```json
{
  "message": "阶段 文案改写 数据已更新",
  "stage": {
    "id": "uuid",
    "stage_type": "rewrite",
    "input_data": {...},
    "output_data": {...}
  }
}
```

**Sources**: [backend/apps/projects/views.py:618-660]()

---

### Get Statistics

**Endpoint**: `GET /api/v1/projects/statistics/`

Returns aggregated statistics about all projects for the authenticated user.

**Response**:

```json
{
  "total_projects": 42,
  "draft_projects": 10,
  "processing_projects": 5,
  "completed_projects": 25,
  "failed_projects": 1,
  "paused_projects": 1
}
```

**Implementation**: Performs 6 database queries (1 for total + 5 filtered counts).

**Sources**: [backend/apps/projects/views.py:598-616]()

---

### Generate JianyingPro Draft

**Endpoint**: `POST /api/v1/projects/{id}/generate_jianying_draft/`

Generates a JianyingPro video editor draft from completed video generation stage output.

**Request Body**:

```json
{
  "background_music": "/path/to/music.mp3",
  "draft_folder_path": "/path/to/drafts",
  "music_volume": 0.6,
  "add_intro_animation": true,
  "subtitle_size": 15,
  "width": 1080,
  "height": 1920
}
```

**Parameters**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `background_music` | string | None | Path to background music file |
| `draft_folder_path` | string | System default | Output folder for draft |
| `music_volume` | float | 0.6 | Background music volume (0.0-1.0) |
| `add_intro_animation` | boolean | true | Add intro animation to first scene |
| `subtitle_size` | integer | 15 | Subtitle font size |
| `width` | integer | 1080 | Video width |
| `height` | integer | 1920 | Video height (default: portrait) |

**Validation**: Requires `video_generation` stage status to be `completed`.

**Response** (`200 OK`):

```json
{
  "task_id": "celery-task-uuid",
  "channel": "ai_story:project:xxx:jianying_draft",
  "draft_path": "path/to/generated/draft"
}
```

**Task Execution**: Dispatches `generate_jianying_draft.delay()` Celery task. See [JianyingPro Integration](#7) for details.

**Sources**: [backend/apps/projects/views.py:662-731]()

---

## Project State Transitions

The following diagram shows how different API endpoints trigger project state transitions:

```mermaid
stateDiagram-v2
    [*] --> draft: "POST /projects/<br/>create()"
    
    draft --> processing: "POST /projects/{id}/execute_stage/<br/>execute_stage()"
    
    processing --> paused: "POST /projects/{id}/pause/<br/>pause()"
    paused --> processing: "POST /projects/{id}/resume/<br/>resume()"
    
    processing --> completed: "Stage completion<br/>(via Celery task)"
    processing --> failed: "Stage failure<br/>(via Celery task)"
    
    failed --> processing: "POST /projects/{id}/retry-stage/<br/>retry_stage()"
    
    processing --> draft: "POST /projects/{id}/rollback-stage/<br/>rollback_stage()"
    completed --> draft: "POST /projects/{id}/rollback-stage/<br/>rollback_stage()"
    failed --> draft: "POST /projects/{id}/rollback-stage/<br/>rollback_stage()"
    
    draft --> [*]: "DELETE /projects/{id}/<br/>destroy()"
    processing --> [*]: "DELETE /projects/{id}/<br/>destroy()"
    paused --> [*]: "DELETE /projects/{id}/<br/>destroy()"
    failed --> [*]: "DELETE /projects/{id}/<br/>destroy()"
    completed --> [*]: "DELETE /projects/{id}/<br/>destroy()"
    
    note right of completed
        POST /projects/{id}/export/
        export() - TODO
        
        POST /projects/{id}/generate_jianying_draft/
        generate_jianying_draft()
    end note
```

**Sources**: [backend/apps/projects/views.py:35-775]()

---

## Related ViewSets

### ProjectStageViewSet

Read-only ViewSet for querying stage information independently.

**Endpoints**:
- `GET /api/v1/project-stages/` - List all stages for user's projects
- `GET /api/v1/project-stages/{id}/` - Retrieve specific stage

**Filters**:
- `stage_type` - Filter by stage type
- `status` - Filter by status
- `project` - Filter by project ID

**Sources**: [backend/apps/projects/views.py:734-751]()

---

### ProjectModelConfigViewSet

Full CRUD ViewSet for managing model configurations independently.

**Endpoints**:
- `GET /api/v1/project-model-configs/` - List all configs
- `GET /api/v1/project-model-configs/{id}/` - Retrieve config
- `POST /api/v1/project-model-configs/` - Create config
- `PATCH /api/v1/project-model-configs/{id}/` - Update config
- `DELETE /api/v1/project-model-configs/{id}/` - Delete config

**Optimizations**: Uses `prefetch_related()` to eagerly load all provider relationships in a single query set.

**Sources**: [backend/apps/projects/views.py:754-774]()

---

## Complete Endpoint Reference Table

| Method | Endpoint | View Method | Purpose | Status |
|--------|----------|-------------|---------|--------|
| GET | `/api/v1/projects/` | `list()` | List all projects with pagination/filtering | ✅ Complete |
| GET | `/api/v1/projects/{id}/` | `retrieve()` | Get project details | ✅ Complete |
| POST | `/api/v1/projects/` | `create()` | Create new project | ✅ Complete |
| PATCH | `/api/v1/projects/{id}/` | `partial_update()` | Update project metadata | ✅ Complete |
| DELETE | `/api/v1/projects/{id}/` | `destroy()` | Delete project | ✅ Complete |
| GET | `/api/v1/projects/{id}/stages/` | `stages()` | Get all project stages | ✅ Complete |
| POST | `/api/v1/projects/{id}/execute_stage/` | `execute_stage()` | Execute pipeline stage | ✅ Complete |
| GET | `/api/v1/projects/{id}/task-status/` | `task_status()` | Query Celery task status | ✅ Complete |
| POST | `/api/v1/projects/{id}/retry-stage/` | `retry_stage()` | Retry failed stage | ⚠️ Partial (TODO: Celery invocation) |
| POST | `/api/v1/projects/{id}/pause/` | `pause()` | Pause processing project | ⚠️ Partial (TODO: Task cancellation) |
| POST | `/api/v1/projects/{id}/resume/` | `resume()` | Resume paused project | ⚠️ Partial (TODO: Pipeline restart) |
| POST | `/api/v1/projects/{id}/rollback-stage/` | `rollback_stage()` | Rollback to stage | ✅ Complete |
| GET | `/api/v1/projects/{id}/model-config/` | `model_config()` | Get model configuration | ✅ Complete |
| PATCH | `/api/v1/projects/{id}/update-model-config/` | `update_model_config()` | Update model config | ✅ Complete |
| POST | `/api/v1/projects/{id}/save-as-template/` | `save_as_template()` | Save as template | ❌ TODO |
| POST | `/api/v1/projects/{id}/export/` | `export()` | Export video | ❌ TODO |
| GET | `/api/v1/projects/statistics/` | `statistics()` | Get user statistics | ✅ Complete |
| PATCH | `/api/v1/projects/{id}/update-stage-data/` | `update_stage_data()` | Update stage data | ✅ Complete |
| POST | `/api/v1/projects/{id}/generate_jianying_draft/` | `generate_jianying_draft()` | Generate JianyingPro draft | ✅ Complete |

**Sources**: [backend/apps/projects/views.py:35-775]()

---

## Error Responses

All endpoints follow standard REST conventions for error responses:

| Status Code | Meaning | Common Causes |
|-------------|---------|---------------|
| `400 Bad Request` | Invalid input | Missing required fields, invalid stage names, invalid state transitions |
| `401 Unauthorized` | Authentication failed | Missing or invalid JWT token |
| `403 Forbidden` | Permission denied | Attempting to access another user's project |
| `404 Not Found` | Resource not found | Invalid project ID or stage name |
| `500 Internal Server Error` | Server error | Unexpected exceptions during processing |

**Example Error Response**:

```json
{
  "error": "只有处理中的项目才能暂停"
}
```

**Sources**: [backend/apps/projects/views.py:423-425](), [backend/apps/projects/views.py:449-450](), [backend/apps/projects/views.py:576-578]()

---

# Page: Stage Execution Modes

# Stage Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/apps/projects/views.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document explains the two execution modes available for running pipeline stages in the AI Story platform: **Celery Async Mode** (default, recommended) and **SSE Streaming Mode** (legacy, fallback). It covers the technical architecture of each mode, their request/response patterns, progress tracking mechanisms, and guidelines for choosing between them.

For information about the actual pipeline stage processors that execute within these modes, see [Pipeline Stage Processors](#5). For details on the Project API endpoints themselves, see [Project API Endpoints](#4.1). For the WebSocket/Pub-Sub real-time communication architecture, see [Real-time Communication](#2.3).

---

## Execution Mode Overview

The platform supports two distinct modes for executing pipeline stages (rewrite, storyboard, image_generation, camera_movement, video_generation):

| Mode | Status | Use Case | Progress Tracking | Scalability |
|------|--------|----------|------------------|-------------|
| **Celery Async** | Default/Recommended | Production deployments | WebSocket + Redis Pub/Sub | High (distributed workers) |
| **SSE Streaming** | Legacy/Fallback | Development/Simple setups | Server-Sent Events over HTTP | Low (long-lived connections) |

Both modes are invoked through the same API endpoint but differ fundamentally in their execution architecture and client integration patterns.

**Sources:** [backend/apps/projects/views.py:101-151]()

---

## Mode Selection Logic

```mermaid
flowchart TD
    Start["POST /api/v1/projects/{id}/execute_stage/"] --> ParseBody["Parse request body"]
    ParseBody --> CheckParam{"use_streaming<br/>parameter?"}
    
    CheckParam -->|"false or absent"| CeleryMode["Celery Async Mode<br/>(Default)"]
    CheckParam -->|"true"| SSEMode["SSE Streaming Mode<br/>(Legacy)"]
    
    CeleryMode --> EnqueueTask["_execute_stage_async()<br/>Enqueue Celery task"]
    EnqueueTask --> ReturnTaskID["Return 202 ACCEPTED<br/>{task_id, channel}"]
    
    SSEMode --> DirectExec["_execute_stage_streaming()<br/>Direct execution in thread"]
    DirectExec --> StreamResponse["Return text/event-stream<br/>SSE connection"]
    
    ReturnTaskID --> ClientWS["Client subscribes<br/>to WebSocket channel"]
    StreamResponse --> ClientSSE["Client receives<br/>EventSource stream"]
```

**Decision Point:** The `use_streaming` boolean parameter in the request body determines which execution path is taken. If absent or `false`, Celery async mode is used.

**Sources:** [backend/apps/projects/views.py:136-151]()

---

## Celery Async Mode (Default)

### Architecture

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant ViewSet as "ProjectViewSet"
    participant Celery as "Celery Worker"
    participant Redis0 as "Redis DB 0<br/>(Task Queue)"
    participant Redis2 as "Redis DB 2<br/>(Pub/Sub)"
    participant Channels as "Redis DB 3<br/>(Channels Layer)"
    participant WS as "WebSocket Consumer"
    
    Client->>ViewSet: "POST /execute_stage<br/>{stage_name, input_data}"
    ViewSet->>ViewSet: "_execute_stage_async()"
    
    alt "stage in [rewrite, storyboard, camera_movement]"
        ViewSet->>Celery: "execute_llm_stage.delay()"
    else "stage == image_generation"
        ViewSet->>Celery: "execute_text2image_stage.delay()"
    else "stage == video_generation"
        ViewSet->>Celery: "execute_image2video_stage.delay()"
    end
    
    ViewSet->>Redis0: "Enqueue task"
    ViewSet-->>Client: "202 ACCEPTED<br/>{task_id, channel}"
    
    Client->>WS: "Connect WebSocket<br/>Subscribe to channel"
    
    Celery->>Redis0: "Get task from queue"
    Celery->>Celery: "Execute stage processor"
    
    loop "Progress Updates"
        Celery->>Redis2: "PUBLISH progress event"
        Redis2->>Channels: "Broadcast to channel"
        Channels->>WS: "Forward event"
        WS->>Client: "Send WebSocket message"
    end
    
    Celery->>Celery: "Complete execution"
    Celery->>Redis2: "PUBLISH completion event"
    Redis2->>Channels: "Broadcast completion"
    Channels->>WS: "Forward completion"
    WS->>Client: "Final status message"
```

**Title:** Celery Async Mode Request Flow and Progress Tracking

**Sources:** [backend/apps/projects/views.py:153-207](), [backend/config/settings/base.py]() (Redis configuration)

### Request Format

```http
POST /api/v1/projects/{project_id}/execute_stage/
Content-Type: application/json
Authorization: Bearer {jwt_token}

{
  "stage_name": "rewrite",
  "input_data": {
    "topic": "A story about space exploration"
  },
  "use_streaming": false  // Optional, defaults to false
}
```

### Response Format (202 ACCEPTED)

```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "channel": "ai_story:project:123e4567-e89b-12d3-a456-426614174000:stage:rewrite",
  "stage": "rewrite",
  "message": "阶段 rewrite 任务已启动",
  "project_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Sources:** [backend/apps/projects/views.py:198-207]()

### Task Dispatching Logic

The system dispatches different Celery tasks based on stage type:

| Stage Type | Celery Task Function | Import Path |
|------------|---------------------|-------------|
| `rewrite`, `storyboard`, `camera_movement` | `execute_llm_stage` | `apps.projects.tasks` |
| `image_generation` | `execute_text2image_stage` | `apps.projects.tasks` |
| `video_generation` | `execute_image2video_stage` | `apps.projects.tasks` |

**Sources:** [backend/apps/projects/views.py:157-193]()

### Progress Tracking Options

Clients have two options for tracking task progress:

#### Option 1: WebSocket Subscription (Recommended)

The client connects to the WebSocket endpoint and subscribes to the `channel` returned in the response:

```javascript
// Frontend example
const ws = new WebSocket('ws://localhost:8000/ws/projects/');
ws.send(JSON.stringify({
  action: 'subscribe',
  channel: 'ai_story:project:123e4567:stage:rewrite'
}));

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  // Handle progress updates
};
```

#### Option 2: Polling Task Status

The client polls the `task-status` endpoint using the returned `task_id`:

```http
GET /api/v1/projects/{project_id}/task-status/?task_id={task_id}
```

**Response States:**

```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "state": "SUCCESS",  // PENDING|STARTED|SUCCESS|FAILURE|RETRY
  "project_id": "123e4567-e89b-12d3-a456-426614174000",
  "result": {...},
  "info": "任务执行成功"
}
```

**Sources:** [backend/apps/projects/views.py:332-378]()

### Advantages

- **Resilient:** Task survives client disconnections; client can reconnect and poll status
- **Scalable:** Multiple Celery workers can process tasks in parallel
- **Non-blocking:** HTTP request returns immediately; client doesn't hold connection
- **Retry-friendly:** Celery's built-in retry mechanisms handle transient failures
- **Distributed:** Workers can run on separate machines from web server

---

## SSE Streaming Mode (Legacy)

### Architecture

```mermaid
sequenceDiagram
    participant Client as "Frontend Client<br/>(EventSource)"
    participant ViewSet as "ProjectViewSet"
    participant Queue as "queue.Queue<br/>(sync/async bridge)"
    participant Thread as "Background Thread"
    participant Processor as "StageProcessor<br/>(LLM/Text2Image/Image2Video)"
    participant AI as "AI Service API"
    
    Client->>ViewSet: "POST /execute_stage<br/>{use_streaming: true}"
    ViewSet->>ViewSet: "_execute_stage_streaming()"
    ViewSet->>Queue: "Create Queue instance"
    ViewSet->>Thread: "Start daemon thread<br/>run_async_in_thread()"
    
    Thread->>Thread: "Create new event loop"
    Thread->>Processor: "async processor.process_stream()"
    
    loop "AI Processing"
        Processor->>AI: "Call AI API"
        AI-->>Processor: "Stream tokens/progress"
        Processor->>Queue: "queue.put(chunk)"
    end
    
    ViewSet->>ViewSet: "sync_event_stream() generator"
    
    loop "Until completion or timeout"
        ViewSet->>Queue: "queue.get(timeout=300)"
        Queue-->>ViewSet: "chunk or None"
        ViewSet-->>Client: "data: {json}\n\n"
    end
    
    Thread->>Queue: "queue.put(None)<br/>(end marker)"
    ViewSet-->>Client: "Connection closed"
```

**Title:** SSE Streaming Mode Execution with Sync/Async Bridge

**Sources:** [backend/apps/projects/views.py:209-330]()

### Request Format

```http
POST /api/v1/projects/{project_id}/execute_stage/
Content-Type: application/json
Authorization: Bearer {jwt_token}

{
  "stage_name": "storyboard",
  "input_data": {...},
  "use_streaming": true  // Enables SSE mode
}
```

### Response Format (text/event-stream)

```http
HTTP/1.1 200 OK
Content-Type: text/event-stream; charset=utf-8
Cache-Control: no-cache, no-transform
X-Accel-Buffering: no

data: {"type": "progress", "chunk": "第一场景：", "progress": 10}

data: {"type": "progress", "chunk": "主人公站在", "progress": 20}

data: {"type": "complete", "result": {...}, "progress": 100}
```

**Sources:** [backend/apps/projects/views.py:323-330]()

### Processor Selection Logic

The view method selects the appropriate processor class based on stage type:

```python
# backend/apps/projects/views.py:230-246
if stage_name in ["rewrite", "storyboard", "camera_movement"]:
    processor_class = LLMStageProcessor
    processor_kwargs = {"stage_type": stage_name}
    timeout = 300  # 5 minutes
elif stage_name == "image_generation":
    processor_class = Text2ImageStageProcessor
    processor_kwargs = {}
    timeout = 300
elif stage_name == "video_generation":
    processor_class = Image2VideoStageProcessor
    processor_kwargs = {}
    timeout = 600  # 10 minutes
```

**Sources:** [backend/apps/projects/views.py:229-246]()

### Sync/Async Bridge Pattern

The SSE mode uses a **queue-based bridge** to connect Django's synchronous view layer with async processor methods:

```mermaid
graph TB
    subgraph "Main Thread (Synchronous)"
        ViewMethod["ProjectViewSet.execute_stage()"]
        Queue["queue.Queue<br/>(Thread-safe)"]
        Generator["sync_event_stream()<br/>Generator Function"]
        Response["StreamingHttpResponse"]
    end
    
    subgraph "Background Thread (Asynchronous)"
        Thread["threading.Thread<br/>(daemon=True)"]
        EventLoop["asyncio.new_event_loop()"]
        AsyncProducer["async_producer()<br/>Coroutine"]
        Processor["await processor.process_stream()"]
    end
    
    ViewMethod --> Queue
    ViewMethod --> Thread
    Thread --> EventLoop
    EventLoop --> AsyncProducer
    AsyncProducer --> Processor
    
    Processor -->|"queue.put(chunk)"| Queue
    Processor -->|"queue.put(None)"| Queue
    
    ViewMethod --> Generator
    Generator -->|"queue.get(timeout)"| Queue
    Generator --> Response
```

**Title:** Queue-Based Sync/Async Bridge for SSE Streaming

**Key Components:**
- **`queue.Queue`** [backend/apps/projects/views.py:227](): Thread-safe queue for inter-thread communication
- **`async_producer()`** [backend/apps/projects/views.py:249-277](): Async coroutine that runs in background thread
- **`run_async_in_thread()`** [backend/apps/projects/views.py:280-287](): Creates new event loop in thread
- **`sync_event_stream()`** [backend/apps/projects/views.py:295-321](): Generator that yields SSE events

**Sources:** [backend/apps/projects/views.py:214-330]()

### Timeout Handling

The SSE mode implements timeout protection via `queue.get(timeout=...)`:

| Stage Type | Timeout Duration | Reasoning |
|------------|-----------------|-----------|
| LLM stages (rewrite, storyboard, camera_movement) | 300 seconds (5 min) | Text generation typically completes quickly |
| image_generation | 300 seconds (5 min) | Multiple image API calls but parallelizable |
| video_generation | 600 seconds (10 min) | Video generation is slowest operation |

**Sources:** [backend/apps/projects/views.py:233-241]()

### Limitations

1. **Connection-dependent:** If client disconnects, processing continues but results are lost
2. **ASGI requirement:** Requires async-capable server (Daphne, Uvicorn) for optimal performance
3. **No horizontal scaling:** Each request holds a long-lived connection to a specific worker
4. **Memory overhead:** Queue accumulates all chunks in memory during processing
5. **No retry mechanism:** Failures require full restart from client side
6. **Proxy buffering issues:** Nginx/Apache may buffer responses, breaking real-time streaming (hence `X-Accel-Buffering: no` header)

**Sources:** [backend/apps/projects/views.py:326-330](), [README.md]() (ASGI requirements)

---

## Mode Comparison Matrix

```mermaid
graph LR
    subgraph "Celery Async Mode"
        CA1["HTTP Request/Response<br/>(Immediate return)"]
        CA2["Redis Task Queue<br/>(DB 0)"]
        CA3["Celery Worker Pool<br/>(Distributed)"]
        CA4["Redis Pub/Sub<br/>(DB 2)"]
        CA5["WebSocket Consumer<br/>(Real-time updates)"]
        CA6["Task Result Backend<br/>(DB 1)"]
        
        CA1 --> CA2
        CA2 --> CA3
        CA3 --> CA4
        CA3 --> CA6
        CA4 --> CA5
    end
    
    subgraph "SSE Streaming Mode"
        SSE1["HTTP Long-lived Connection"]
        SSE2["Background Thread<br/>(Single worker)"]
        SSE3["queue.Queue<br/>(In-memory bridge)"]
        SSE4["Event Loop<br/>(Per request)"]
        SSE5["Direct Processor Execution"]
        
        SSE1 --> SSE2
        SSE2 --> SSE4
        SSE4 --> SSE5
        SSE5 --> SSE3
        SSE3 --> SSE1
    end
```

**Title:** Architectural Comparison of Execution Modes

| Aspect | Celery Async | SSE Streaming |
|--------|--------------|---------------|
| **Request latency** | ~50-100ms (enqueue only) | Entire processing time |
| **Client coupling** | Loose (via task_id) | Tight (connection-dependent) |
| **Infrastructure** | Redis + Celery workers | Thread pool only |
| **Concurrent capacity** | High (worker pool size) | Low (thread pool size) |
| **Progress granularity** | Event-based (WebSocket) | Chunk-based (SSE) |
| **Error recovery** | Automatic retry via Celery | Manual restart required |
| **Monitoring** | Celery Flower, task_id polling | Limited (connection logs) |
| **Deployment complexity** | High (Redis, workers, beat) | Low (single server) |

**Sources:** [backend/apps/projects/views.py:101-378]()

---

## Implementation Code Paths

### Celery Async Code Flow

```mermaid
flowchart TD
    Entry["execute_stage action<br/>[views.py:101-151]"] --> Validate["StageExecuteSerializer<br/>validate request"]
    Validate --> GetStage["get_object_or_404(ProjectStage)"]
    GetStage --> UpdateProject["project.status = 'processing'"]
    UpdateProject --> CheckMode{"use_streaming?"}
    
    CheckMode -->|false| AsyncPath["_execute_stage_async()<br/>[views.py:153-207]"]
    
    AsyncPath --> SelectTask{"stage_name?"}
    SelectTask -->|"rewrite/storyboard<br/>/camera_movement"| LLMTask["execute_llm_stage.delay()<br/>[tasks.py]"]
    SelectTask -->|"image_generation"| T2ITask["execute_text2image_stage.delay()<br/>[tasks.py]"]
    SelectTask -->|"video_generation"| I2VTask["execute_image2video_stage.delay()<br/>[tasks.py]"]
    
    LLMTask --> BuildChannel["channel = f'ai_story:project:{id}:stage:{name}'"]
    T2ITask --> BuildChannel
    I2VTask --> BuildChannel
    
    BuildChannel --> Response202["Response 202 ACCEPTED<br/>{task_id, channel, stage}"]
```

**Title:** Celery Async Execution Code Path

**Sources:** [backend/apps/projects/views.py:101-207]()

### SSE Streaming Code Flow

```mermaid
flowchart TD
    Entry["execute_stage action"] --> CheckMode{"use_streaming?"}
    CheckMode -->|true| SSEPath["_execute_stage_streaming()<br/>[views.py:209-330]"]
    
    SSEPath --> SelectProc{"stage_name?"}
    SelectProc -->|"LLM stages"| LLMProc["LLMStageProcessor<br/>timeout=300"]
    SelectProc -->|"image_generation"| T2IProc["Text2ImageStageProcessor<br/>timeout=300"]
    SelectProc -->|"video_generation"| I2VProc["Image2VideoStageProcessor<br/>timeout=600"]
    
    LLMProc --> CreateQueue["queue.Queue()"]
    T2IProc --> CreateQueue
    I2VProc --> CreateQueue
    
    CreateQueue --> AsyncProducer["Define async_producer()<br/>[views.py:249-277]"]
    AsyncProducer --> ThreadFunc["Define run_async_in_thread()<br/>[views.py:280-287]"]
    ThreadFunc --> StartThread["threading.Thread(target=...)<br/>daemon=True<br/>thread.start()"]
    
    StartThread --> SyncGen["sync_event_stream() generator<br/>[views.py:295-321]"]
    SyncGen --> StreamResp["StreamingHttpResponse<br/>content_type='text/event-stream'"]
```

**Title:** SSE Streaming Execution Code Path

**Sources:** [backend/apps/projects/views.py:209-330]()

---

## Client Integration Examples

### Frontend: Celery Async with WebSocket

```javascript
// frontend/src/components/ProjectDetail.vue example pattern

// 1. Execute stage via HTTP
const response = await axios.post(
  `/api/v1/projects/${projectId}/execute_stage/`,
  {
    stage_name: 'rewrite',
    input_data: { topic: 'Space exploration' },
    use_streaming: false  // Celery mode
  }
);

const { task_id, channel } = response.data;

// 2. Subscribe to WebSocket channel
const ws = new WebSocket('ws://localhost:8000/ws/projects/');
ws.onopen = () => {
  ws.send(JSON.stringify({
    action: 'subscribe',
    channel: channel
  }));
};

// 3. Receive real-time updates
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  
  switch(message.type) {
    case 'stage_update':
      updateProgress(message.data);
      break;
    case 'stage_complete':
      handleCompletion(message.data);
      break;
    case 'stage_error':
      handleError(message.data);
      break;
  }
};
```

**Sources:** Frontend WebSocket patterns referenced from [frontend/src/]()

### Frontend: SSE Streaming with EventSource

```javascript
// Alternative SSE approach (legacy)

const eventSource = new EventSource(
  `/api/v1/projects/${projectId}/execute_stage/?` +
  `stage_name=storyboard&use_streaming=true`,
  { withCredentials: true }
);

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === 'progress') {
    updateProgress(data.chunk, data.progress);
  } else if (data.type === 'complete') {
    handleComplete(data.result);
    eventSource.close();
  } else if (data.type === 'error') {
    handleError(data.error);
    eventSource.close();
  }
};

eventSource.onerror = (error) => {
  console.error('SSE error:', error);
  eventSource.close();
};
```

**Sources:** [backend/apps/projects/views.py:323-330]() (SSE response format)

---

## Mode Selection Guidelines

### Use Celery Async Mode When:

- ✅ Deploying to production environments
- ✅ Expecting high concurrent user loads
- ✅ Requiring automatic retry and error recovery
- ✅ Processing can take > 5 minutes
- ✅ Need distributed worker scaling
- ✅ Want to monitor task status via Celery Flower
- ✅ Client may disconnect and reconnect
- ✅ Infrastructure supports Redis and Celery

### Use SSE Streaming Mode When:

- ✅ Developing locally without Celery setup
- ✅ Quick prototyping or testing
- ✅ Simple deployment with minimal infrastructure
- ✅ Low concurrent user count (< 10)
- ✅ Need immediate feedback without WebSocket setup
- ✅ Processing completes quickly (< 2 minutes)
- ⚠️ Aware of scalability limitations

### Migration Path

The codebase treats SSE as a **legacy fallback**. The recommended migration strategy is:

1. **Development:** Start with SSE mode for simplicity (`use_streaming: true`)
2. **Testing:** Validate with Celery mode before production deployment
3. **Production:** Always use Celery mode with WebSocket subscriptions
4. **Deprecation:** Consider removing SSE mode once Celery infrastructure is stable

**Sources:** [backend/apps/projects/views.py:109-127]() (comments indicate mode recommendations)

---

## Task Status Polling (Celery Mode Alternative)

For clients that cannot maintain WebSocket connections, the platform provides a polling endpoint:

```mermaid
sequenceDiagram
    participant Client
    participant API as "/task-status endpoint"
    participant Celery as "AsyncResult"
    
    Client->>API: "GET /task-status/?task_id={id}"
    API->>Celery: "AsyncResult(task_id)"
    Celery-->>API: "task.state, task.result"
    API-->>Client: "{state, result, info}"
    
    alt "state == PENDING or STARTED"
        Client->>Client: "Wait 2-5 seconds"
        Client->>API: "Poll again"
    else "state == SUCCESS"
        Client->>Client: "Process result"
    else "state == FAILURE"
        Client->>Client: "Handle error"
    end
```

**Title:** Task Status Polling Fallback for Celery Mode

**Response Example:**

```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "state": "STARTED",
  "project_id": "123e4567-e89b-12d3-a456-426614174000",
  "info": "任务正在执行"
}
```

**Polling Recommendations:**
- Initial poll: 1 second after task submission
- Subsequent polls: 2-5 second intervals
- Timeout: 10 minutes for video generation, 5 minutes for other stages
- Stop polling on `SUCCESS`, `FAILURE`, or timeout

**Sources:** [backend/apps/projects/views.py:332-378]()

---

## Configuration

### Django Settings for Celery Mode

```python
# backend/config/settings/base.py

# Celery Configuration
CELERY_BROKER_URL = env("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default="redis://localhost:6379/1")
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutes hard limit
CELERY_TASK_SOFT_TIME_LIMIT = 25 * 60  # 25 minutes soft limit

# Redis Database Allocation
# DB 0: Celery task queue (broker)
# DB 1: Celery result backend
# DB 2: Pub/Sub for real-time events
# DB 3: Django Channels layer
# DB 4: Django cache
```

**Sources:** [backend/config/settings/base.py](), [Redis Database Allocation](#8.2)

### ASGI Configuration for SSE Mode

For SSE mode to work optimally, ASGI server configuration is required:

```python
# backend/config/asgi.py

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django_asgi_app = get_asgi_application()

# Required for SSE streaming support
application = django_asgi_app
```

**Deployment Note:** Use Uvicorn or Daphne instead of Gunicorn when SSE mode is needed:

```bash
# Development with SSE support
uvicorn config.asgi:application --reload --port 8000

# Production (Celery mode recommended instead)
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

**Sources:** [README.md]() (deployment instructions)

---

## Error Handling Differences

### Celery Mode Error Recovery

Celery tasks implement automatic error handling with retry logic:

```python
# apps/projects/tasks.py (example pattern)
from celery import shared_task
from celery.exceptions import MaxRetriesExceededError

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60  # 1 minute
)
def execute_llm_stage(self, project_id, stage_name, input_data, user_id):
    try:
        # Process stage
        pass
    except Exception as exc:
        # Publish error to Redis Pub/Sub
        publish_error(project_id, stage_name, str(exc))
        
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=2 ** self.request.retries * 60)
```

**Error Flow:**
1. Task fails with exception
2. Error published to Redis Pub/Sub channel
3. WebSocket clients receive error notification
4. Task automatically retries (up to `max_retries`)
5. If all retries exhausted, task state becomes `FAILURE`
6. Client can manually retry via `/retry_stage` endpoint

**Sources:** [backend/apps/projects/tasks.py]() (task implementations)

### SSE Mode Error Handling

SSE mode has limited error recovery:

```python
# backend/apps/projects/views.py:270-277
except Exception as e:
    error_data = json.dumps(
        {"type": "error", "error": str(e)}, ensure_ascii=False
    )
    data_queue.put(f"data: {error_data}\n\n".encode("utf-8"))
finally:
    # Mark end of stream
    data_queue.put(None)
```

**Error Flow:**
1. Exception occurs in processor
2. Error event streamed to client
3. Stream closes
4. Client must restart entire request
5. No automatic retry mechanism

**Sources:** [backend/apps/projects/views.py:270-277]()

---

## Summary

The AI Story platform provides two execution modes with distinct trade-offs:

- **Celery Async Mode** is the production-grade solution offering scalability, resilience, and distributed processing at the cost of infrastructure complexity
- **SSE Streaming Mode** is the legacy fallback suitable for development and simple deployments but with significant scalability limitations

The architecture decisively favors Celery mode as indicated by the `use_streaming: false` default and the recommendation comments in code. SSE mode exists primarily for development convenience and simpler deployment scenarios.

**Sources:** [backend/apps/projects/views.py:101-378](), [README.md:147-154]() (technical architecture)

---

# Page: Pipeline Stage Processors

# Pipeline Stage Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/apps/content/processors/image2video_stage.py
- backend/apps/content/processors/llm_stage.py
- backend/apps/content/processors/text2image_stage.py
- frontend/package-lock.json

</details>



## Purpose and Scope

This document describes the **Stage Processor** architecture that implements the five-stage video generation pipeline. Stage processors are the core execution units that handle each transformation step: rewrite, storyboard, image generation, camera movement, and video generation.

For detailed information about specific processors, see:
- [LLM Stage Processor](#5.1) - for rewrite, storyboard, and camera_movement stages
- [Text-to-Image Stage Processor](#5.2) - for image_generation stage
- [Image-to-Video Stage Processor](#5.3) - for video_generation stage

For information about how stages are executed via API endpoints, see [Project API Endpoints](#4.1).

---

## StageProcessor Base Class

All stage processors inherit from `core.pipeline.base.StageProcessor`, which defines the contract for pipeline stage execution. Each processor implements a specific stage type and is responsible for:

1. **Validation** - Verifying prerequisites before execution
2. **Processing** - Executing the AI generation task
3. **Result Persistence** - Saving outputs to `ProjectStage` model
4. **Error Handling** - Managing failures and retry logic

### Core Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Stage Identification** | Each processor has a `stage_type` attribute (e.g., `'rewrite'`, `'image_generation'`) |
| **Input Resolution** | Reads from `ProjectStage.input_data` or previous stage's `output_data` |
| **AI Client Management** | Resolves and creates appropriate AI client based on `ModelProvider` |
| **Prompt Construction** | Builds prompts from `PromptTemplate` using Jinja2 rendering |
| **Output Persistence** | Saves results to `ProjectStage.output_data` and propagates to downstream stages |
| **Progress Reporting** | Yields progress events for real-time WebSocket/SSE updates |

**Sources:** [backend/apps/content/processors/llm_stage.py:1-547](), [backend/apps/content/processors/text2image_stage.py:1-545](), [backend/apps/content/processors/image2video_stage.py:1-599]()

---

## Processor Implementations

The system provides three concrete processor implementations:

### Class Hierarchy

```mermaid
classDiagram
    class StageProcessor {
        <<abstract>>
        +stage_type: str
        +validate(context) bool
        +process(context) StageResult
        +process_stream(project_id, input_data) Generator
        +on_failure(context, error) void
    }
    
    class LLMStageProcessor {
        +stage_type: str
        -_get_prompt_template(project) PromptTemplate
        -_get_ai_client(project) AIClient
        -_build_prompt(project, input_data) str
        -_save_result(project, stage, text, prompt, metadata) dict
        -_get_input_data(project, stage) dict
        +process_stream(project_id, input_data) Generator
    }
    
    class Text2ImageStageProcessor {
        +stage_type: "image_generation"
        +max_concurrent: int
        -_get_text2image_provider(project) ModelProvider
        -_build_prompt(project, storyboard) str
        -_generate_single_image(project, storyboard, provider) list
        -_save_result(project, stage, storyboard, result) void
        +process_stream(project_id, storyboard_ids) Generator
    }
    
    class Image2VideoStageProcessor {
        +stage_type: "video_generation"
        +max_concurrent: int
        +poll_interval: int
        +max_wait_time: int
        -_get_image2video_provider(project) ModelProvider
        -_build_prompt(project, storyboard) str
        -_generate_single_video_stream(project, storyboard, scene_number, provider) Generator
        +process_stream(project_id, storyboard_ids) Generator
    }
    
    StageProcessor <|-- LLMStageProcessor
    StageProcessor <|-- Text2ImageStageProcessor
    StageProcessor <|-- Image2VideoStageProcessor
```

### Processor-to-Stage Mapping

| Processor Class | Stage Types | AI Service Type | Primary Method |
|-----------------|-------------|-----------------|----------------|
| `LLMStageProcessor` | `rewrite`, `storyboard`, `camera_movement` | OpenAI, Claude, MockLLM | `generate_stream()` |
| `Text2ImageStageProcessor` | `image_generation` | Stable Diffusion, DALL-E, MockText2Image | `generate()` |
| `Image2VideoStageProcessor` | `video_generation` | Runway, Pika, MockImage2Video | `_generate_video()` |

**Sources:** [backend/apps/content/processors/llm_stage.py:22-46](), [backend/apps/content/processors/text2image_stage.py:24-44](), [backend/apps/content/processors/image2video_stage.py:27-51]()

---

## Lifecycle Methods

Every stage processor follows a standardized execution lifecycle:

### Execution Sequence

```mermaid
sequenceDiagram
    participant API as "ProjectViewSet<br/>execute_stage()"
    participant Processor as "StageProcessor"
    participant DB as "ProjectStage<br/>Model"
    participant AI as "AI Client<br/>(ModelProvider)"
    participant Redis as "Redis Pub/Sub"
    
    API->>Processor: validate(context)
    Processor->>DB: Check previous stages
    Processor->>DB: Check PromptTemplate exists
    DB-->>Processor: validation result
    Processor-->>API: bool (can execute?)
    
    alt Validation Failed
        API-->>API: Return error response
    end
    
    API->>Processor: process_stream(project_id, input_data)
    Processor->>DB: Get/Create ProjectStage
    Processor->>DB: Set status='processing'
    
    Processor->>Redis: Publish 'stage_update' event
    
    loop For each generation task
        Processor->>Processor: _build_prompt(project, input_data)
        Processor->>AI: generate_stream(prompt) / generate(prompt)
        AI-->>Processor: Yield token/progress chunks
        Processor->>Redis: Publish 'token'/'progress' events
        Processor->>Processor: _save_result(...)
        Processor->>DB: Update ProjectStage.output_data
    end
    
    Processor->>DB: Set status='completed'
    Processor->>Redis: Publish 'done' event
    Processor-->>API: Final yield {'type': 'done'}
    
    alt On Error
        Processor->>Processor: on_failure(context, error)
        Processor->>DB: Set status='failed'
        Processor->>Redis: Publish 'error' event
    end
```

**Sources:** [backend/apps/content/processors/llm_stage.py:84-218](), [backend/apps/content/processors/text2image_stage.py:99-263](), [backend/apps/content/processors/image2video_stage.py:203-354]()

### Method Descriptions

#### validate()

Verifies that a stage can execute by checking:
- Project existence
- Completion status of prerequisite stages
- Availability of required `PromptTemplate`
- Availability of required `ModelProvider`
- Presence of input data (from previous stage or project)

```python
# Example from LLMStageProcessor
def validate(self, context: PipelineContext) -> bool:
    project = Project.objects.get(id=context.project_id)
    template = self._get_prompt_template(project)
    if not template:
        return False
    # Check prerequisite stages...
    return True
```

**Sources:** [backend/apps/content/processors/llm_stage.py:47-82](), [backend/apps/content/processors/text2image_stage.py:46-90](), [backend/apps/content/processors/image2video_stage.py:53-112]()

#### process_stream()

Executes the stage with real-time progress updates. This is the primary execution method used by the SSE streaming mode. It:

1. Retrieves or creates the `ProjectStage` record
2. Sets stage status to `'processing'`
3. Yields `stage_update` event
4. Iterates through generation tasks (scenes/storyboards)
5. Yields progress events (`token`, `progress`, `image_generated`, etc.)
6. Saves results via `_save_result()`
7. Updates `ProjectStage.output_data`
8. Yields final `done` event

**Yield Event Types:**

| Event Type | Emitted By | Purpose |
|-----------|------------|---------|
| `stage_update` | All processors | Stage status changed (processing/completed/failed) |
| `token` | LLMStageProcessor | Single token from streaming LLM response |
| `progress` | Text2ImageStageProcessor, Image2VideoStageProcessor | Progress counter (e.g., "3/10 images generated") |
| `image_generated` | Text2ImageStageProcessor | Single image generation completed |
| `video_generated` | Image2VideoStageProcessor | Single video generation completed |
| `done` | All processors | Stage completed successfully |
| `error` | All processors | Stage encountered error |
| `info`, `warning` | All processors | Informational messages |

**Sources:** [backend/apps/content/processors/llm_stage.py:84-218](), [backend/apps/content/processors/text2image_stage.py:99-263](), [backend/apps/content/processors/image2video_stage.py:203-354]()

#### on_failure()

Handles errors by updating the `ProjectStage` record:
- Sets `status='failed'`
- Stores error message in `error_message` field
- Allows for retry via `retry_stage` API endpoint

**Sources:** [backend/apps/content/processors/llm_stage.py:220-235](), [backend/apps/content/processors/text2image_stage.py:264-279](), [backend/apps/content/processors/image2video_stage.py:356-370]()

---

## Stage Data Flow

Stage processors read and write data through the `ProjectStage` model, which acts as a persistent state container for each pipeline stage.

### ProjectStage Data Structure

```mermaid
graph LR
    subgraph "ProjectStage Model"
        ID["id<br/>(UUID)"]
        Type["stage_type<br/>(str)"]
        Status["status<br/>(processing/completed/failed)"]
        Input["input_data<br/>(JSONField)"]
        Output["output_data<br/>(JSONField)"]
        Error["error_message<br/>(TextField)"]
    end
    
    subgraph "Data Flow"
        PrevStage["Previous Stage<br/>output_data"]
        CurrProcessor["Current Processor<br/>process_stream()"]
        NextStage["Next Stage<br/>input_data"]
        
        PrevStage -->|"Read"| Input
        Input -->|"Read"| CurrProcessor
        CurrProcessor -->|"Write"| Output
        Output -->|"Propagate"| NextStage
    end
```

### Input Data Resolution

Each processor resolves input data using a priority hierarchy:

```mermaid
graph TD
    Start["Processor.process_stream()"] --> CheckParam{"input_data<br/>parameter<br/>provided?"}
    CheckParam -->|Yes| UseParam["Use parameter"]
    CheckParam -->|No| CheckStage{"ProjectStage<br/>.input_data<br/>exists?"}
    
    CheckStage -->|Yes| UseStage["Use ProjectStage.input_data"]
    CheckStage -->|No| GetFromPrev["_get_input_data()<br/>Retrieve from previous stage"]
    
    GetFromPrev --> CheckType{"stage_type?"}
    CheckType -->|"rewrite"| UseProject["Use Project.original_topic"]
    CheckType -->|"storyboard"| UseRewrite["Use rewrite stage<br/>.output_data"]
    CheckType -->|"camera_movement"| UseStoryboard["Use storyboard stage<br/>.output_data"]
    CheckType -->|"image_generation"| UseStoryboard2["Use storyboard stage<br/>.output_data"]
    CheckType -->|"video_generation"| UseBoth["Use image_generation<br/>+ camera_movement<br/>.output_data"]
    
    UseParam --> BuildPrompt["Build prompt with data"]
    UseStage --> BuildPrompt
    UseProject --> BuildPrompt
    UseRewrite --> BuildPrompt
    UseStoryboard --> BuildPrompt
    UseStoryboard2 --> BuildPrompt
    UseBoth --> BuildPrompt
```

**Example: LLMStageProcessor Input Resolution**

```python
# Source: backend/apps/content/processors/llm_stage.py:239-280
def _get_input_data(self, project: Project, stage: ProjectStage) -> Dict[str, Any]:
    if stage.input_data:
        return stage.input_data
    
    if self.stage_type == 'rewrite':
        return {'raw_text': project.original_topic, 'human_text': ''}
    elif self.stage_type == 'storyboard':
        rewrite_stage = ProjectStage.objects.filter(
            project=project, stage_type='rewrite', status='completed'
        ).first()
        return {'raw_text': rewrite_stage.output_data.get('raw_text', '')}
    # ...
```

**Sources:** [backend/apps/content/processors/llm_stage.py:239-280](), [backend/apps/content/processors/text2image_stage.py:118-159](), [backend/apps/content/processors/image2video_stage.py:238-249]()

### Output Data Propagation

After processing, each stage saves results to its own `output_data` and propagates necessary data to downstream stages:

| Stage | Saves To | Also Propagates To |
|-------|----------|-------------------|
| `rewrite` | `rewrite.output_data['raw_text']` | `storyboard.input_data['raw_text']` |
| `storyboard` | `storyboard.output_data['human_text']['scenes']` | `image_generation.input_data`, `camera_movement.input_data`, `video_generation.input_data` |
| `image_generation` | `image_generation.output_data['human_text']['scenes'][i]['urls']` | `video_generation.input_data['human_text']['scenes'][i]['urls']` |
| `camera_movement` | `camera_movement.output_data['human_text']['scenes'][i]['camera_movement']` | `video_generation.input_data['human_text']['scenes'][i]['camera_movement']` |
| `video_generation` | `video_generation.output_data['human_text']['scenes'][i]['video_urls']` | (Terminal stage - exported to JianyingPro) |

**Example: Text2ImageStageProcessor Result Propagation**

```python
# Source: backend/apps/content/processors/text2image_stage.py:283-363
def _save_result(self, project, stage, storyboard, result):
    # Save to current stage (image_generation)
    scenes = copy.deepcopy(stage.output_data.get("human_text", {}).get("scenes", []))
    for each in scenes:
        if each["scene_number"] == storyboard["scene_number"]:
            each["urls"] = result
    
    # Propagate to video_generation stage
    video_stage = ProjectStage.objects.filter(
        project=project, stage_type="video_generation"
    ).first()
    if video_stage:
        updated_input = copy.deepcopy(video_stage.input_data or {})
        # Update scene's urls field...
        ProjectStage.objects.filter(id=video_stage.id).update(input_data=updated_input)
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:283-363](), [backend/apps/content/processors/llm_stage.py:424-519](), [backend/apps/content/processors/image2video_stage.py:305-313]()

---

## Configuration Resolution

Stage processors dynamically resolve AI model providers and prompt templates using a three-tier configuration hierarchy.

### ModelProvider Resolution

```mermaid
graph TD
    Start["Processor needs<br/>ModelProvider"] --> CheckProjectConfig{"Project.model_config<br/>exists?"}
    
    CheckProjectConfig -->|Yes| GetStageProviders["Get stage-specific<br/>provider list"]
    GetStageProviders --> CheckProviders{"Providers<br/>list empty?"}
    CheckProviders -->|No| UseFirst["Use first provider<br/>(TODO: Load balancing)"]
    CheckProviders -->|Yes| FallbackTemplate
    
    CheckProjectConfig -->|No| FallbackTemplate["Check PromptTemplate<br/>.model_provider"]
    
    FallbackTemplate --> CheckTemplate{"Template has<br/>provider?"}
    CheckTemplate -->|Yes| UseTemplate["Use template's<br/>model_provider"]
    CheckTemplate -->|No| UseSystem["Query system default<br/>ModelProvider"]
    
    UseSystem --> CheckActive{"is_active=True<br/>exists?"}
    CheckActive -->|Yes| UseSystemProvider["Use default provider"]
    CheckActive -->|No| RaiseError["Raise exception:<br/>'No provider configured'"]
    
    UseFirst --> CreateClient["create_ai_client(provider)"]
    UseTemplate --> CreateClient
    UseSystemProvider --> CreateClient
```

**Configuration Mapping:**

| Stage Type | ProjectModelConfig Field | Provider Type |
|-----------|--------------------------|---------------|
| `rewrite` | `rewrite_providers` | `llm` |
| `storyboard` | `storyboard_providers` | `llm` |
| `camera_movement` | `camera_providers` | `llm` |
| `image_generation` | `image_providers` | `text2image` |
| `video_generation` | `video_providers` | `image2video` |

**Example: LLMStageProcessor Provider Resolution**

```python
# Source: backend/apps/content/processors/llm_stage.py:372-422
def _get_ai_client(self, project: Project):
    config = getattr(project, 'model_config', None)
    provider = None
    
    if config:
        provider_field_map = {
            'rewrite': 'rewrite_providers',
            'storyboard': 'storyboard_providers',
            'camera_movement': 'camera_providers',
        }
        field_name = provider_field_map.get(self.stage_type)
        if field_name:
            providers = list(getattr(config, field_name).all())
            if providers:
                provider = providers[0]  # TODO: Load balancing
    
    if not provider:
        template = self._get_prompt_template(project)
        if template and template.model_provider:
            provider = template.model_provider
    
    if not provider:
        provider = self._get_default_provider()
    
    return create_ai_client(provider)
```

**Sources:** [backend/apps/content/processors/llm_stage.py:372-422](), [backend/apps/content/processors/text2image_stage.py:365-387](), [backend/apps/content/processors/image2video_stage.py:374-397]()

### PromptTemplate Resolution

All processors follow this pattern for prompt template retrieval:

1. Check if `Project.prompt_template_set` is set
2. If not, get default `PromptTemplateSet` where `is_default=True`
3. Query `PromptTemplate.objects.filter(template_set=template_set, stage_type=self.stage_type, is_active=True)`
4. Use Jinja2 to render template with context variables

**Example: Prompt Building with Variable Hierarchy**

```python
# Source: backend/apps/content/processors/llm_stage.py:336-370
def _build_prompt(self, project: Project, input_data: Dict[str, Any]) -> str:
    template = self._get_prompt_template(project)
    
    # Get global variables
    global_vars = self._get_global_variables(project)
    
    # Prepare variables with priority: input_data > project > global_vars
    template_vars = {
        **global_vars,  # Lowest priority
        'project': {
            'name': project.name,
            'description': project.description,
            'original_topic': project.original_topic,
        },
        **input_data  # Highest priority
    }
    
    # Render Jinja2 template
    jinja_template = Template(template.template_content)
    rendered_prompt = jinja_template.render(**template_vars)
    
    return rendered_prompt
```

**Variable Priority:** `input_data` > `project` > `global_vars`

**Sources:** [backend/apps/content/processors/llm_stage.py:336-370](), [backend/apps/content/processors/text2image_stage.py:432-467](), [backend/apps/content/processors/image2video_stage.py:561-599]()

---

## Result Saving Patterns

Each processor implements stage-specific logic for persisting generation results:

### LLMStageProcessor Result Saving

Saves structured text output and propagates to downstream stages based on `stage_type`:

```python
# Source: backend/apps/content/processors/llm_stage.py:424-519
def _save_result(self, project, stage, generated_text, prompt_used, metadata):
    if self.stage_type == 'rewrite':
        output_data = {'raw_text': generated_text, 'human_text': ''}
        # Propagate to storyboard stage
        ProjectStage.objects.filter(
            project=project, stage_type="storyboard"
        ).update(input_data=output_data)
        return output_data
    
    elif self.stage_type == 'storyboard':
        # Parse JSON structure from text
        human_text = parse_storyboard_json(generated_text)
        output_data = {'human_text': human_text, 'raw_text': ''}
        # Propagate to image_generation, camera_movement, video_generation
        ProjectStage.objects.filter(
            project=project,
            stage_type__in=["image_generation", "camera_movement", "video_generation"]
        ).update(input_data=output_data, output_data=output_data)
        return output_data
    
    elif self.stage_type == 'camera_movement':
        # Update specific scene with camera movement parameters
        index = metadata["index"]
        scenes = stage.output_data.get("human_text", {}).get("scenes", [])
        for each in scenes:
            if each["scene_number"] == index:
                each["camera_movement"] = generated_text
        # Propagate to video_generation stage
        # ...
```

**Sources:** [backend/apps/content/processors/llm_stage.py:424-519]()

### Text2ImageStageProcessor Result Saving

Saves image URLs to scene data and propagates to `video_generation` stage:

```python
# Source: backend/apps/content/processors/text2image_stage.py:283-363
def _save_result(self, project, stage, storyboard, result):
    # result is List[Dict] with format: [{"url": "http://..."}]
    
    # Save to current stage
    scenes = copy.deepcopy(stage.output_data.get("human_text", {}).get("scenes", []))
    for each in scenes:
        if each["scene_number"] == storyboard["scene_number"]:
            each["urls"] = result
    
    # Save to video_generation stage (both input_data and output_data)
    video_stage = ProjectStage.objects.filter(
        project=project, stage_type="video_generation"
    ).first()
    if video_stage:
        updated_input = copy.deepcopy(video_stage.input_data or {})
        # Ensure structure exists
        if "human_text" not in updated_input:
            updated_input["human_text"] = {}
        if "scenes" not in updated_input["human_text"]:
            updated_input["human_text"]["scenes"] = []
        
        # Update scene's urls
        for scene in updated_input["human_text"]["scenes"]:
            if scene.get("scene_number") == storyboard["scene_number"]:
                scene["urls"] = result
                break
        
        ProjectStage.objects.filter(id=video_stage.id).update(
            input_data=updated_input, output_data=updated_output
        )
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:283-363]()

### Image2VideoStageProcessor Result Saving

Updates scene data with video URLs directly in the stage's `output_data`:

```python
# Source: backend/apps/content/processors/image2video_stage.py:305-313
# Inside process_stream loop:
if video_urls:
    generated_videos.append({
        "scene_number": storyboard["scene_number"],
        "video_urls": video_urls
    })
    # Update storyboard data
    storyboard["video_urls"] = video_urls
    
    # Save to current stage
    scenes = stage.output_data.get("human_text", {}).get("scenes", [])
    for each in scenes:
        if each["scene_number"] == storyboard["scene_number"]:
            each["video_urls"] = video_urls
    
    output_data = {"human_text": {"scenes": scenes}}
    ProjectStage.objects.filter(id=stage.id).update(
        output_data=output_data,
        status="completed",
        completed_at=timezone.now()
    )
```

**Sources:** [backend/apps/content/processors/image2video_stage.py:297-313]()

---

## Batch Processing and Concurrency

### Text2ImageStageProcessor Batch Processing

Generates images sequentially for each scene:

```python
# Source: backend/apps/content/processors/text2image_stage.py:174-225
for index, storyboard in enumerate(storyboards, 1):
    yield {
        'type': 'progress',
        'current': index,
        'total': total,
        'message': f'正在生成第 {index}/{total} 张图片...',
        'storyboard': storyboard
    }
    
    result = self._generate_single_image(
        project=project,
        storyboard=storyboard,
        provider=provider
    )
    
    if result:
        generated_images.append(result)
        self._save_result(project, stage, storyboard, result)
        yield {'type': 'image_generated', 'storyboard_id': storyboard["scene_number"]}
```

**Configuration:**
- `max_concurrent = 3` (defined but not currently used)
- Sequential processing to avoid rate limits

**Sources:** [backend/apps/content/processors/text2image_stage.py:40-44, 174-225]()

### Image2VideoStageProcessor Batch Processing

Generates videos sequentially with streaming status updates:

```python
# Source: backend/apps/content/processors/image2video_stage.py:261-329
for index, storyboard in enumerate(storyboards, 1):
    yield {'type': 'progress', 'current': index, 'total': total}
    
    # Stream video generation events
    video_url = None
    for event in self._generate_single_video_stream(
        project=project,
        storyboard=storyboard,
        scene_number=storyboard["scene_number"],
        provider=provider
    ):
        yield event  # Forward all events
        
        if event["type"] == "video_generated":
            video_urls = event.get("video_urls", {}).get("data", [])
    
    if video_urls:
        generated_videos.append({
            "scene_number": storyboard["scene_number"],
            "video_urls": video_urls
        })
```

**Configuration:**
- `max_concurrent = 2` (defined but not currently used)
- `poll_interval = 10` seconds
- `max_wait_time = 600` seconds (10 minutes)

**Sources:** [backend/apps/content/processors/image2video_stage.py:45-51, 261-329]()

---

## Error Handling and Retry

All processors implement consistent error handling:

### Failure States

| Failure Type | Handling | Recovery |
|--------------|----------|----------|
| **Validation Failure** | Return `False` from `validate()`, prevent execution | Fix prerequisites (e.g., complete previous stage) |
| **Processing Error** | Call `on_failure()`, set `status='failed'`, store `error_message` | Use `retry_stage` API endpoint |
| **Partial Failure** | Continue processing remaining items, count failures | Status may be `'partially_completed'` |
| **Timeout** | Specific to `Image2VideoStageProcessor` with `max_wait_time` | Retry with adjusted parameters |

### Retry Logic

The `retry_stage` endpoint (see [Project API Endpoints](#4.1)) allows re-execution by:
1. Incrementing `ProjectStage.retry_count`
2. Resetting `status` to `'pending'`
3. Clearing `error_message`
4. Re-executing the processor's `process_stream()` method

**Example Error Handling:**

```python
# Source: backend/apps/content/processors/llm_stage.py:203-218
except Exception as e:
    logger.error(f"流式{self.stage_type}处理失败: {str(e)}", exc_info=True)
    
    if stage:
        try:
            stage.status = 'failed'
            stage.error_message = str(e)
            stage.save()
        except:
            pass
    
    yield {
        'type': 'error',
        'error': str(e)
    }
```

**Sources:** [backend/apps/content/processors/llm_stage.py:203-218, 220-235](), [backend/apps/content/processors/text2image_stage.py:247-262, 264-279](), [backend/apps/content/processors/image2video_stage.py:342-354, 356-370]()

---

## Integration Summary

### How Processors Fit in the System

```mermaid
graph TB
    subgraph "API Layer"
        API["ProjectViewSet<br/>execute_stage()"]
    end
    
    subgraph "Processor Layer"
        LLM["LLMStageProcessor<br/>(rewrite, storyboard, camera)"]
        T2I["Text2ImageStageProcessor<br/>(image_generation)"]
        I2V["Image2VideoStageProcessor<br/>(video_generation)"]
    end
    
    subgraph "Data Layer"
        PS["ProjectStage Model<br/>(input_data, output_data)"]
    end
    
    subgraph "Configuration Layer"
        PMC["ProjectModelConfig"]
        PTS["PromptTemplateSet"]
        PT["PromptTemplate"]
        MP["ModelProvider"]
        GV["GlobalVariable"]
    end
    
    subgraph "AI Layer"
        Factory["create_ai_client()"]
        LLMClient["LLMClient"]
        T2IClient["Text2ImageClient"]
        I2VClient["Image2VideoClient"]
    end
    
    API -->|"Instantiate & call"| LLM
    API -->|"Instantiate & call"| T2I
    API -->|"Instantiate & call"| I2V
    
    LLM --> PS
    T2I --> PS
    I2V --> PS
    
    LLM --> PMC
    LLM --> PTS
    LLM --> PT
    LLM --> GV
    
    T2I --> PMC
    T2I --> PT
    
    I2V --> PMC
    I2V --> PT
    
    PT --> MP
    
    LLM --> Factory
    T2I --> Factory
    I2V --> Factory
    
    Factory --> LLMClient
    Factory --> T2IClient
    Factory --> I2VClient
```

**Sources:** All processor files, see detailed citations throughout document

---

# Page: LLM Stage Processor

# LLM Stage Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/content/processors/llm_stage.py

</details>



## Purpose and Scope

This document describes the `LLMStageProcessor` class, a unified processor that handles all Large Language Model (LLM) based stages in the video generation pipeline. It is responsible for three of the five pipeline stages: **rewrite** (文案改写), **storyboard** (分镜生成), and **camera_movement** (运镜生成).

The processor implements the Strategy pattern, allowing the same processing logic to be reused across different LLM-based stages with stage-specific configurations. For information about the other stage processors, see [Text-to-Image Stage Processor](#5.2) and [Image-to-Video Stage Processor](#5.3). For an overview of the pipeline architecture, see [Video Generation Pipeline](#2.2).

---

## Class Architecture

The `LLMStageProcessor` inherits from the abstract `StageProcessor` base class and implements the required interface for pipeline stage execution.

```mermaid
classDiagram
    class StageProcessor {
        <<abstract>>
        +stage_type: str
        +validate(context: PipelineContext) bool
        +process_stream(project_id, input_data) Generator
        +on_failure(context, error) void
    }
    
    class LLMStageProcessor {
        -stage_type: str
        +__init__(stage_type: str)
        +validate(context: PipelineContext) bool
        +process_stream(project_id, input_data) Generator
        +on_failure(context, error) void
        -_get_input_data(project, stage) Dict
        -_get_prompt_template(project) PromptTemplate
        -_get_global_variables(project) Dict
        -_build_prompt(project, input_data) str
        -_get_ai_client(project) AIClient
        -_save_result(project, stage, text, prompt, metadata) Dict
        -_get_max_tokens() int
        -_get_temperature() float
        -_get_stage_display_name() str
    }
    
    class Project {
        +id: UUID
        +name: str
        +original_topic: str
        +prompt_template_set: PromptTemplateSet
        +model_config: ProjectModelConfig
    }
    
    class ProjectStage {
        +project: Project
        +stage_type: str
        +status: str
        +input_data: JSON
        +output_data: JSON
        +error_message: str
    }
    
    class PromptTemplate {
        +template_set: PromptTemplateSet
        +stage_type: str
        +template_content: str
        +model_provider: ModelProvider
    }
    
    StageProcessor <|-- LLMStageProcessor
    LLMStageProcessor --> Project : "reads"
    LLMStageProcessor --> ProjectStage : "reads/writes"
    LLMStageProcessor --> PromptTemplate : "loads"
```

**Sources:** [backend/apps/content/processors/llm_stage.py:22-46](), [core/pipeline/base.py]()

---

## Stages Handled

The `LLMStageProcessor` handles three distinct stage types, each with specific responsibilities and configurations:

| Stage Type | Display Name | Purpose | Max Tokens | Temperature | Input Source | Output Target |
|------------|--------------|---------|------------|-------------|--------------|---------------|
| `rewrite` | 改写文案 | Refine and enhance user's original topic text | 2000 | 0.7 | `project.original_topic` | `storyboard.input_data` |
| `storyboard` | 分镜脚本 | Generate scene-by-scene breakdown with visuals | 4000 | 0.8 | `rewrite.output_data` | `image_generation.input_data` |
| `camera_movement` | 运镜参数 | Generate camera movement descriptions per scene | 1000 | 0.6 | `storyboard.output_data` | `video_generation.input_data` |

**Sources:** [backend/apps/content/processors/llm_stage.py:37-45](), [backend/apps/content/processors/llm_stage.py:521-546]()

---

## Stage Processing Flow

The following diagram shows the complete end-to-end flow when executing an LLM stage:

```mermaid
sequenceDiagram
    participant API as "ProjectViewSet API"
    participant Proc as "LLMStageProcessor"
    participant DB as "Database (ProjectStage)"
    participant TemplSys as "Template System"
    participant Factory as "create_ai_client Factory"
    participant LLM as "AI Service (OpenAI/Claude/Mock)"
    
    API->>Proc: "process_stream(project_id, input_data)"
    
    Proc->>DB: "Get/Create ProjectStage"
    DB-->>Proc: "stage object"
    
    Proc->>Proc: "_get_input_data(project, stage)"
    Note over Proc: "Reads from stage.input_data<br/>or previous stage output"
    
    Proc->>DB: "Update status='processing'"
    
    Proc->>TemplSys: "_get_prompt_template(project)"
    TemplSys-->>Proc: "PromptTemplate"
    
    Proc->>Proc: "_get_global_variables(project)"
    
    Proc->>Proc: "_build_prompt(project, input_data)"
    Note over Proc: "Jinja2 render with<br/>global_vars + project + input_data"
    
    Proc->>Factory: "_get_ai_client(project)"
    Factory-->>Proc: "AIClient instance"
    
    loop "For each task (scene or single)"
        Proc->>LLM: "generate_stream(prompt, system_prompt)"
        
        loop "Token streaming"
            LLM-->>Proc: "chunk {type: 'token', content: '...'}"
            Proc-->>API: "yield {type: 'token', content: '...'}"
        end
        
        LLM-->>Proc: "chunk {type: 'done'}"
        
        Proc->>Proc: "_save_result(project, stage, text, prompt)"
        
        Proc->>DB: "Update output_data, status='completed'"
    end
    
    Proc-->>API: "yield {type: 'done', stage: {...}}"
```

**Sources:** [backend/apps/content/processors/llm_stage.py:84-218]()

---

## Input Data Resolution

The processor uses a cascading strategy to resolve input data, with different fallback behaviors for each stage type:

```mermaid
graph TB
    Start["_get_input_data(project, stage)"] --> Check1{"stage.input_data<br/>exists?"}
    
    Check1 -->|"Yes"| Return1["Return stage.input_data"]
    
    Check1 -->|"No"| Check2{"stage_type?"}
    
    Check2 -->|"rewrite"| GetOriginal["Get project.original_topic"]
    GetOriginal --> Return2["Return {raw_text: topic,<br/>human_text: ''}"]
    
    Check2 -->|"storyboard"| GetRewrite["Query rewrite stage<br/>status='completed'"]
    GetRewrite --> CheckRewrite{"rewrite exists<br/>with output_data?"}
    CheckRewrite -->|"Yes"| Return3["Return {raw_text: output,<br/>human_text: ''}"]
    CheckRewrite -->|"No"| Error1["Raise: 前置阶段未完成"]
    
    Check2 -->|"camera_movement"| GetStoryboard["Query camera_movement<br/>stage.input_data"]
    GetStoryboard --> CheckStoryboard{"input_data exists?"}
    CheckStoryboard -->|"Yes"| Return4["Return {human_text: scenes}"]
    CheckStoryboard -->|"No"| Error2["Raise: 前置阶段未完成"]
    
    style Return1 fill:#d4edda
    style Return2 fill:#d4edda
    style Return3 fill:#d4edda
    style Return4 fill:#d4edda
    style Error1 fill:#f8d7da
    style Error2 fill:#f8d7da
```

**Sources:** [backend/apps/content/processors/llm_stage.py:239-281]()

---

## Prompt Building System

The prompt building system implements a three-layer variable resolution strategy with explicit priority ordering:

### Variable Priority Hierarchy

```mermaid
graph LR
    subgraph "Variable Sources (Priority: Low to High)"
        Global["GlobalVariable<br/>_get_global_variables()<br/>Priority: 1 (Lowest)"]
        Project["Project Metadata<br/>name, description,<br/>original_topic<br/>Priority: 2"]
        Input["input_data<br/>Stage-specific input<br/>Priority: 3 (Highest)"]
    end
    
    subgraph "Template Rendering"
        Merge["Merge Variables<br/>{**global_vars,<br/>'project': {...},<br/>**input_data}"]
        Jinja["Jinja2 Template.render()"]
        Output["Rendered Prompt String"]
    end
    
    Global --> Merge
    Project --> Merge
    Input --> Merge
    Merge --> Jinja
    Jinja --> Output
```

### Prompt Building Process

The `_build_prompt` method coordinates the entire prompt construction workflow:

1. **Load Template**: Calls `_get_prompt_template(project)` to retrieve the `PromptTemplate` for the current stage
2. **Gather Variables**: Calls `_get_global_variables(project)` to load user and system-level variables
3. **Merge with Priority**: Creates `template_vars` dictionary with explicit override order
4. **Render**: Uses Jinja2 `Template` class to render the template content
5. **Error Handling**: Catches `TemplateError` and converts to `ValueError`

**Sources:** [backend/apps/content/processors/llm_stage.py:336-371](), [backend/apps/content/processors/llm_stage.py:304-318]()

---

## AI Client Selection

The processor implements a three-tier configuration hierarchy for selecting which AI provider to use:

```mermaid
graph TB
    Start["_get_ai_client(project)"] --> Check1{"project.model_config<br/>exists?"}
    
    Check1 -->|"Yes"| GetField["Map stage_type to field:<br/>rewrite → rewrite_providers<br/>storyboard → storyboard_providers<br/>camera_movement → camera_providers"]
    
    GetField --> GetProviders["providers = config.{field}.all()"]
    GetProviders --> CheckList{"providers list<br/>not empty?"}
    CheckList -->|"Yes"| UseFirst["provider = providers[0]<br/>(TODO: Load balancing)"]
    
    Check1 -->|"No"| Check2
    CheckList -->|"No"| Check2
    
    Check2{"Template has<br/>model_provider?"}
    Check2 -->|"Yes"| UseTemplate["provider = template.model_provider<br/>(via select_related)"]
    
    Check2 -->|"No"| GetDefault["_get_default_provider()<br/>Query ModelProvider<br/>provider_type='llm'<br/>is_active=True"]
    
    UseFirst --> Factory["create_ai_client(provider)"]
    UseTemplate --> Factory
    GetDefault --> Factory
    
    Factory --> Return["Return AIClient instance"]
    
    style UseFirst fill:#e1f5ff
    style UseTemplate fill:#fff4e1
    style GetDefault fill:#ffe1e1
```

### Configuration Tier Details

| Tier | Priority | Source | Code Location |
|------|----------|--------|---------------|
| **Project-Specific** | Highest | `project.model_config.{stage}_providers` | [llm_stage.py:378-396]() |
| **Template Default** | Medium | `template.model_provider` | [llm_stage.py:399-403]() |
| **System Default** | Lowest | First active LLM provider | [llm_stage.py:405-407]() |

**Sources:** [backend/apps/content/processors/llm_stage.py:372-422]()

---

## Streaming Execution

The `process_stream` method provides a generator-based streaming interface for real-time progress updates:

### Stream Event Types

The method yields dictionaries with different event types:

| Event Type | Fields | Purpose | Example |
|------------|--------|---------|---------|
| `stage_update` | `stage` (object with id, status, stage_type) | Notify stage status change | Status changed to 'processing' |
| `info` | `message`, `prompt_length` | Informational messages | "开始生成改写文案..." |
| `token` | `content`, `full_text` | Stream LLM token output | Each token as generated |
| `done` | `stage` (object with id, status) | Stage completion | Status changed to 'completed' |
| `error` | `error`, `stage` (optional) | Error occurred | Exception message |

### Task Batching

For `camera_movement` stage, the processor generates camera parameters for multiple scenes in batch:

```python
# Lines 136-148 in llm_stage.py
if human_text:
    # Camera movement batch processing
    scenes = human_text.get("scenes", [])
    if len(storyboard_ids) == 0:
        tasks = [{"user_prompt": f'剧本:{i["narration"]}\n 画面: {i["visual_prompt"]}', 
                  "scene_number": i["scene_number"]} for i in scenes]
    else:
        tasks = [{"user_prompt": f'剧本:{i["narration"]}\n 画面: {i["visual_prompt"]}', 
                  "scene_number": i["scene_number"]} 
                 for i in scenes if i["scene_number"] in storyboard_ids]
else:
    # Single task processing (rewrite, storyboard)
    tasks = [{"user_prompt": input_data.get("raw_text", input_data)}]
```

**Sources:** [backend/apps/content/processors/llm_stage.py:84-218](), [backend/apps/content/processors/llm_stage.py:136-148]()

---

## Result Persistence and Propagation

The `_save_result` method handles stage-specific output formatting and propagates data to subsequent stages:

```mermaid
graph TB
    Start["_save_result(project, stage, text, prompt, metadata)"] --> Switch{"stage_type?"}
    
    Switch -->|"rewrite"| Rewrite["Format: {raw_text, human_text: ''}"]
    Rewrite --> UpdateStory["Update storyboard.input_data"]
    UpdateStory --> ReturnRewrite["Return output_data"]
    
    Switch -->|"storyboard"| Storyboard["Parse JSON with<br/>parse_storyboard_json()"]
    Storyboard --> FormatStory["Format: {human_text: parsed,<br/>raw_text: generated}"]
    FormatStory --> UpdateMulti["Update input_data for:<br/>- image_generation<br/>- camera_movement<br/>- video_generation"]
    UpdateMulti --> ReturnStory["Return output_data"]
    
    Switch -->|"camera_movement"| Camera["Extract scene_number<br/>from metadata"]
    Camera --> FindScene["Find scene in<br/>stage.output_data.scenes"]
    FindScene --> UpdateScene["scene['camera_movement'] = text"]
    UpdateScene --> UpdateVideo["Deep copy video_generation<br/>input_data & output_data"]
    UpdateVideo --> MergeCamera["Merge camera_movement<br/>into scenes"]
    MergeCamera --> SaveVideo["Update video_generation stage"]
    SaveVideo --> ReturnCamera["Return output_data"]
    
    style UpdateStory fill:#e1f5ff
    style UpdateMulti fill:#e1f5ff
    style SaveVideo fill:#e1f5ff
```

### Stage Output Formats

| Stage | Output Structure | Next Stage Updates |
|-------|------------------|-------------------|
| `rewrite` | `{raw_text: str, human_text: ""}` | `storyboard.input_data` |
| `storyboard` | `{human_text: {scenes: [...]}, raw_text: str}` | `image_generation`, `camera_movement`, `video_generation` (all `.input_data`) |
| `camera_movement` | `{human_text: {scenes: [{...camera_movement...}]}, raw_text: str}` | `video_generation.input_data`, `video_generation.output_data` |

**Sources:** [backend/apps/content/processors/llm_stage.py:424-519]()

---

## Stage-Specific Configuration

The processor uses lookup tables to customize behavior per stage:

### Token Limits

```python
# Lines 521-528
def _get_max_tokens(self) -> int:
    token_map = {
        'rewrite': 2000,
        'storyboard': 4000,
        'camera_movement': 1000,
    }
    return token_map.get(self.stage_type, 2000)
```

### Temperature Settings

```python
# Lines 530-537
def _get_temperature(self) -> float:
    temp_map = {
        'rewrite': 0.7,
        'storyboard': 0.8,
        'camera_movement': 0.6,
    }
    return temp_map.get(self.stage_type, 0.7)
```

### Display Names (Chinese)

```python
# Lines 539-546
def _get_stage_display_name(self) -> str:
    name_map = {
        'rewrite': '改写文案',
        'storyboard': '分镜脚本',
        'camera_movement': '运镜参数',
    }
    return name_map.get(self.stage_type, self.stage_type)
```

**Rationale**: Higher temperature (0.8) for storyboard encourages more creative scene descriptions, while lower temperature (0.6) for camera_movement ensures more consistent technical parameters. Token limits reflect the expected output length for each stage type.

**Sources:** [backend/apps/content/processors/llm_stage.py:521-546]()

---

## Validation Logic

The `validate` method performs pre-execution checks to ensure stage readiness:

```mermaid
graph TB
    Start["validate(context)"] --> GetProject{"Project exists?"}
    GetProject -->|"No"| Fail1["Return False<br/>Log: 项目不存在"]
    GetProject -->|"Yes"| GetTemplate["_get_prompt_template(project)"]
    
    GetTemplate --> CheckTemplate{"Template exists?"}
    CheckTemplate -->|"No"| Fail2["Return False<br/>Log: 缺少提示词模板"]
    
    CheckTemplate -->|"Yes"| GetStage["Query ProjectStage<br/>for stage_type"]
    GetStage --> CheckInput{"stage exists &<br/>input_data is None?"}
    
    CheckInput -->|"Yes"| CheckRewrite{"stage_type == 'rewrite'?"}
    CheckRewrite -->|"Yes"| Pass["Return True<br/>(Can use original_topic)"]
    CheckRewrite -->|"No"| Fail3["Return False<br/>Log: 缺少输入数据"]
    
    CheckInput -->|"No"| Pass
    
    style Pass fill:#d4edda
    style Fail1 fill:#f8d7da
    style Fail2 fill:#f8d7da
    style Fail3 fill:#f8d7da
```

**Special Case**: The `rewrite` stage is allowed to proceed without `input_data` because it can fall back to `project.original_topic` as the input source.

**Sources:** [backend/apps/content/processors/llm_stage.py:47-82]()

---

## Error Handling

The processor implements error handling at multiple levels:

### Streaming Error Handling

```python
# Lines 203-218
except Exception as e:
    logger.error(f"流式{self.stage_type}处理失败: {str(e)}", exc_info=True)
    
    # Update stage status
    if stage:
        try:
            stage.status = 'failed'
            stage.error_message = str(e)
            stage.save()
        except:
            pass
    
    yield {
        'type': 'error',
        'error': str(e)
    }
```

### Failure Callback

The `on_failure` method is invoked by the pipeline framework when an exception occurs:

```python
# Lines 220-235
def on_failure(self, context: PipelineContext, error: Exception):
    try:
        project = Project.objects.get(id=context.project_id)
        stage = ProjectStage.objects.filter(
            project=project,
            stage_type=self.stage_type
        ).first()
        
        if stage:
            stage.status = 'failed'
            stage.error_message = str(error)
            stage.save()
    except Exception as e:
        logger.error(f"更新失败状态失败: {str(e)}")
```

### Template Rendering Errors

```python
# Lines 368-370
except TemplateError as e:
    logger.error(f"提示词模板渲染失败: {str(e)}")
    raise ValueError(f"提示词模板渲染失败: {str(e)}")
```

**Sources:** [backend/apps/content/processors/llm_stage.py:203-235](), [backend/apps/content/processors/llm_stage.py:368-370]()

---

## Integration Points

The `LLMStageProcessor` integrates with multiple subsystems:

| Subsystem | Integration Point | Purpose |
|-----------|-------------------|---------|
| **Database Models** | `Project`, `ProjectStage`, `PromptTemplate`, `ModelProvider` | State persistence and configuration |
| **Template System** | `apps.prompts.models.PromptTemplate` | Load Jinja2 templates |
| **Variable System** | `apps.prompts.models.GlobalVariable` | Load user/system variables |
| **AI Client Factory** | `core.ai_client.factory.create_ai_client` | Dynamic client instantiation |
| **Pipeline Base** | `core.pipeline.base.StageProcessor` | Inherit interface contract |
| **Utilities** | `apps.projects.utils.parse_storyboard_json` | Parse storyboard JSON output |

**Sources:** [backend/apps/content/processors/llm_stage.py:1-19]()

---

# Page: Text-to-Image Stage Processor

# Text-to-Image Stage Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/content/processors/text2image_stage.py

</details>



## Purpose and Scope

This document describes the **Text-to-Image Stage Processor** (Stage 3 in the five-stage pipeline), implemented by the `Text2ImageStageProcessor` class. This processor generates images for storyboard scenes using text-to-image AI models such as Stable Diffusion or DALL-E.

The processor reads scene descriptions and image prompts from the completed `storyboard` stage, renders prompt templates using Jinja2, invokes text-to-image APIs through the model provider system, and persists generated image URLs to both the `image_generation` and `video_generation` stages for downstream consumption.

For information about the LLM-based stages (rewrite, storyboard, camera_movement), see [LLM Stage Processor](#5.1). For information about video generation, see [Image-to-Video Stage Processor](#5.3). For details on the model provider configuration system, see [Model Provider System](#6.1).

---

## Architecture Overview

### Stage Position in Pipeline

```mermaid
graph LR
    S1["Stage 1:<br/>LLMStageProcessor<br/>rewrite"]
    S2["Stage 2:<br/>LLMStageProcessor<br/>storyboard"]
    S3["Stage 3:<br/>Text2ImageStageProcessor<br/>image_generation"]
    S4["Stage 4:<br/>LLMStageProcessor<br/>camera_movement"]
    S5["Stage 5:<br/>Image2VideoStageProcessor<br/>video_generation"]
    
    S1 --> S2
    S2 -->|"scenes[]<br/>image_prompts"| S3
    S3 -->|"scenes[].urls"| S4
    S3 -.->|"also saves to"| S5
    S4 --> S5
    
    style S3 fill:#ffe1e1
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:1-45]()

---

## Text2ImageStageProcessor Class

The `Text2ImageStageProcessor` class inherits from `StageProcessor` and implements the standard stage processor interface for image generation.

```mermaid
classDiagram
    class StageProcessor {
        <<abstract>>
        +validate(context) bool
        +process(project_id)
        +on_failure(context, error)
    }
    
    class Text2ImageStageProcessor {
        -stage_type: "image_generation"
        -max_concurrent: 3
        +validate(context) bool
        +process_stream(project_id, storyboard_ids) Generator
        +on_failure(context, error)
        -_get_text2image_provider(project) ModelProvider
        -_get_prompt_template(project) PromptTemplate
        -_build_prompt(project, storyboard) str
        -_generate_single_image(...) List~Dict~
        -_save_result(...)
        -_get_global_variables(project) Dict
    }
    
    StageProcessor <|-- Text2ImageStageProcessor
    
    Text2ImageStageProcessor --> ModelProvider: "uses"
    Text2ImageStageProcessor --> PromptTemplate: "renders"
    Text2ImageStageProcessor --> GlobalVariable: "merges"
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:24-45]()

---

## Processing Workflow

### Complete Processing Sequence

```mermaid
sequenceDiagram
    participant API as ProjectViewSet
    participant Processor as Text2ImageStageProcessor
    participant Stage as ProjectStage
    participant Template as PromptTemplate
    participant Provider as ModelProvider
    participant Client as AI Client
    participant API_Ext as External Text2Image API
    
    API->>Processor: process_stream(project_id)
    Processor->>Stage: get_or_create(stage_type='image_generation')
    Stage-->>Processor: stage object
    
    Processor->>Stage: update(status='processing')
    Processor->>API: yield stage_update
    
    Processor->>Stage: get output_data from storyboard stage
    Stage-->>Processor: scenes[] with image_prompts
    
    loop For each scene
        Processor->>API: yield progress (current/total)
        
        Processor->>Template: _get_prompt_template(project)
        Template-->>Processor: PromptTemplate
        
        Processor->>Processor: _get_global_variables(project)
        Processor->>Processor: merge variables<br/>(storyboard > project > global)
        
        Processor->>Template: render Jinja2 template
        Template-->>Processor: rendered_prompt
        
        Processor->>Provider: _get_text2image_provider(project)
        Provider-->>Processor: ModelProvider
        
        Processor->>Client: create_ai_client(provider)
        Client-->>Processor: client instance
        
        Processor->>Client: generate(prompt, ratio, resolution)
        Client->>API_Ext: HTTP POST with prompt
        API_Ext-->>Client: {"data": [{"url": "..."}]}
        Client-->>Processor: image_data
        
        Processor->>Processor: _save_result(project, stage, storyboard, result)
        Processor->>Stage: update output_data.scenes[].urls
        Processor->>Stage: update video_generation.input_data
        
        Processor->>API: yield image_generated
    end
    
    Processor->>Stage: update(status='completed')
    Processor->>API: yield done (success_count/total)
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:99-263]()

---

## Validation Logic

The `validate()` method performs prerequisite checks before allowing stage execution:

| Validation Check | Implementation | Failure Consequence |
|-----------------|----------------|---------------------|
| Project exists | `Project.objects.get(id=context.project_id)` | Returns `False` |
| Storyboard stage completed | Check `ProjectStage` with `stage_type='storyboard'` and `status='completed'` | Returns `False` |
| Storyboard data exists | Count `Storyboard.objects.filter(project=project)` | Returns `False` |
| Text2Image provider configured | Call `_get_text2image_provider(project)` | Returns `False` |

**Sources:** [backend/apps/content/processors/text2image_stage.py:46-90]()

---

## Prompt Building System

### Variable Priority Hierarchy

The prompt building system merges variables from three sources with explicit priority ordering:

```mermaid
graph TB
    subgraph "Variable Sources (Lowest to Highest Priority)"
        GV["GlobalVariable.get_variables_for_user()<br/>System + User variables"]
        PV["Project metadata<br/>name, description, original_topic"]
        SV["Storyboard data<br/>scene_number, description,<br/>image_prompt, etc."]
    end
    
    subgraph "Merge Process"
        GV --> Merge["Merge with priority:<br/>storyboard > project > global"]
        PV --> Merge
        SV --> Merge
        
        Merge --> Random["Add random_seed:<br/>random.randint(1, 1000000)"]
    end
    
    subgraph "Template Rendering"
        Random --> TV["template_vars dict"]
        TV --> Jinja["Jinja2 Template.render()"]
        TC["PromptTemplate.template_content"] --> Jinja
        Jinja --> RP["rendered_prompt string"]
    end
    
    RP --> Client["AI Client.generate()"]
```

### Variable Merging Code Flow

The `_build_prompt()` method implements the variable priority system:

```python
# Variable merge order (from _build_prompt implementation)
template_vars = {
    **global_vars,           # Lowest priority: system/user global variables
    "random_seed": ...,      # Random seed for variation
    'project': {...},        # Medium priority: project metadata
    **storyboard             # Highest priority: scene-specific data
}
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:432-468]()

---

## Provider Configuration System

### Provider Resolution Strategy

The processor uses a three-tier configuration hierarchy to select the text-to-image provider:

```mermaid
graph TD
    Start["_get_text2image_provider(project)"]
    Start --> Check1{"Project has<br/>model_config?"}
    
    Check1 -->|Yes| Config["project.model_config"]
    Config --> Providers["config.image_providers.all()"]
    Providers --> HasProviders{"providers<br/>exist?"}
    
    HasProviders -->|Yes| First["Return providers[0]<br/>(TODO: load balancing)"]
    HasProviders -->|No| Check2
    
    Check1 -->|No| Check2{"System default<br/>exists?"}
    
    Check2 -->|Yes| Default["ModelProvider.objects.filter(<br/>provider_type='text2image',<br/>is_active=True).first()"]
    Default --> Return["Return provider"]
    
    Check2 -->|No| Error["Raise Exception:<br/>'未找到可用的文生图模型提供商'"]
    
    First --> Return
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:365-387]()

---

## Result Persistence Strategy

### Dual-Stage Data Saving

The `_save_result()` method saves generated image URLs to **two** stages simultaneously to support different workflow requirements:

```mermaid
graph TB
    subgraph "Input"
        Result["Generated image URLs<br/>result: List[Dict]"]
        Storyboard["storyboard: dict<br/>scene_number: int"]
    end
    
    subgraph "Stage 1: image_generation (current stage)"
        IGStage["ProjectStage<br/>stage_type='image_generation'"]
        IGGet["Get output_data.human_text.scenes[]"]
        IGUpdate["Update scene where<br/>scene_number matches"]
        IGSet["Set scene['urls'] = result"]
        IGSave["ProjectStage.objects.filter(id).update(<br/>output_data=...)"]
        
        IGStage --> IGGet
        IGGet --> IGUpdate
        IGUpdate --> IGSet
        IGSet --> IGSave
    end
    
    subgraph "Stage 2: video_generation (downstream stage)"
        VGStage["ProjectStage<br/>stage_type='video_generation'"]
        VGGet["Deep copy input_data and output_data"]
        VGEnsure["Ensure scenes[] structure exists"]
        VGFind["Find or create scene by scene_number"]
        VGSet["Set scene['urls'] = result"]
        VGSave["ProjectStage.objects.filter(id).update(<br/>input_data=..., output_data=...)"]
        
        VGStage --> VGGet
        VGGet --> VGEnsure
        VGEnsure --> VGFind
        VGFind --> VGSet
        VGSet --> VGSave
    end
    
    Result --> IGUpdate
    Result --> VGFind
    Storyboard --> IGUpdate
    Storyboard --> VGFind
```

### Why Dual-Stage Saving?

| Stage | Purpose | Data Location |
|-------|---------|---------------|
| `image_generation` | Records execution history and results for this stage | `output_data.human_text.scenes[].urls` |
| `video_generation` | Provides pre-populated input data for downstream video generation | Both `input_data` and `output_data` at `human_text.scenes[].urls` |

This design enables the video generation stage to access image URLs immediately without querying the image generation stage, supporting independent stage retry and rollback operations.

**Sources:** [backend/apps/content/processors/text2image_stage.py:283-363]()

---

## Image Generation Process

### Single Image Generation

The `_generate_single_image()` method orchestrates the generation of one image for a storyboard scene:

```mermaid
graph TB
    Input["Input:<br/>project, storyboard,<br/>provider, ratio, resolution"]
    
    Input --> BuildPrompt["_build_prompt(project, storyboard)"]
    BuildPrompt --> Prompt["rendered_prompt: str"]
    
    Input --> ExtractConfig["Extract from provider:<br/>model_name, api_key, api_url"]
    
    Prompt --> CreateClient["create_ai_client(provider)"]
    ExtractConfig --> CreateClient
    
    CreateClient --> Client["client instance<br/>(e.g., MockText2ImageClient)"]
    
    Client --> Generate["client.generate(<br/>api_url=api_url,<br/>session_id=api_key,<br/>model=model_name,<br/>prompt=prompt,<br/>ratio=ratio,<br/>resolution=resolution)"]
    
    Generate --> Response["response:<br/>{data: [{url: '...'}]}"]
    
    Response --> Validate{"Validate response"}
    Validate -->|Valid| Extract["Extract response['data']"]
    Validate -->|Invalid| Error["Log error, return None"]
    
    Extract --> ImageData["image_data:<br/>List[Dict[str, Any]]"]
    
    Generate -.->|Exception| Catch["Catch exception"]
    Catch --> CreateFailed["Create GeneratedImage<br/>with status='failed'"]
    CreateFailed --> ReturnNone["return None"]
    
    ImageData --> Return["return image_data"]
```

### Generation Parameters

| Parameter | Default | Description | Source |
|-----------|---------|-------------|--------|
| `prompt` | (rendered) | Jinja2-rendered prompt from template | `_build_prompt()` [line 432-468]() |
| `ratio` | `"9:16"` | Image aspect ratio (vertical video format) | Method parameter [line 474]() |
| `resolution` | `"2k"` | Image resolution | Method parameter [line 475]() |
| `model` | (from provider) | Model name from `ModelProvider.model_name` | Provider config [line 495]() |
| `api_url` | (from provider) | API endpoint URL | Provider config [line 497]() |
| `session_id` | (from provider) | API key used as session identifier | Provider config [line 496]() |

**Sources:** [backend/apps/content/processors/text2image_stage.py:469-544]()

---

## Progress Streaming

### Stream Event Types

The `process_stream()` generator yields multiple event types for real-time progress updates:

```mermaid
graph TB
    Start["process_stream(project_id, storyboard_ids)"]
    
    Start --> InitStage["Initialize ProjectStage<br/>status='processing'"]
    InitStage --> YieldUpdate["yield {type: 'stage_update',<br/>stage: {status: 'processing'}}"]
    
    YieldUpdate --> GetScenes["Get scenes from<br/>storyboard stage output_data"]
    GetScenes --> YieldInfo["yield {type: 'info',<br/>message: '开始生成图片...'}"]
    
    YieldInfo --> LoopStart{"For each<br/>scene"}
    
    LoopStart -->|Next scene| YieldProgress["yield {type: 'progress',<br/>current: index, total: total,<br/>storyboard: scene}"]
    
    YieldProgress --> Generate["_generate_single_image()"]
    
    Generate -->|Success| SaveResult["_save_result()"]
    SaveResult --> YieldSuccess["yield {type: 'image_generated',<br/>storyboard_id: scene_number}"]
    YieldSuccess --> LoopStart
    
    Generate -->|Failure| YieldWarning["yield {type: 'warning',<br/>message: '图片生成失败'}"]
    YieldWarning --> LoopStart
    
    Generate -.->|Exception| YieldError["yield {type: 'error',<br/>error: str(e)}"]
    YieldError --> LoopStart
    
    LoopStart -->|Complete| YieldDone["yield {type: 'done',<br/>data: {success_count, failed_count}}"]
```

### Event Type Reference

| Event Type | When Emitted | Payload Fields |
|------------|--------------|----------------|
| `stage_update` | Stage status changes | `stage.id`, `stage.status`, `stage.started_at` |
| `info` | Process starts | `message` |
| `progress` | Before generating each image | `current`, `total`, `message`, `storyboard` |
| `image_generated` | Image successfully generated | `storyboard_id`, `sequence_number` |
| `warning` | Image generation fails | `message` |
| `error` | Exception occurs | `error`, optionally `storyboard_id` |
| `done` | All images processed | `message`, `data.success_count`, `data.failed_count`, `stage` |

**Sources:** [backend/apps/content/processors/text2image_stage.py:99-263]()

---

## Error Handling

### Failure Scenarios

The processor handles errors at multiple levels:

```mermaid
graph TB
    subgraph "Validation Errors"
        V1["Project not found"]
        V2["Storyboard stage incomplete"]
        V3["No storyboard data"]
        V4["No text2image provider"]
        
        V1 --> Log1["logger.error() + return False"]
        V2 --> Log1
        V3 --> Log1
        V4 --> Log1
    end
    
    subgraph "Processing Errors"
        P1["Template rendering fails"]
        P2["AI client creation fails"]
        P3["Image generation API fails"]
        P4["Result saving fails"]
        
        P1 --> Catch["try/except in _build_prompt()"]
        P2 --> Loop["try/except in loop"]
        P3 --> Loop
        P4 --> Loop
        
        Catch --> RaiseTemplate["raise ValueError"]
        Loop --> YieldError["yield {type: 'error'}"]
        YieldError --> Continue["Continue to next scene"]
    end
    
    subgraph "Stage-Level Errors"
        S1["on_failure() called"]
        S2["Stream exception"]
        
        S1 --> UpdateFailed["Update ProjectStage:<br/>status='failed',<br/>error_message=str(error)"]
        S2 --> UpdateFailed
    end
```

### GeneratedImage Failure Records

When `_generate_single_image()` encounters an exception, it creates a failed `GeneratedImage` record for audit purposes:

```python
GeneratedImage.objects.create(
    storyboard=storyboard,
    image_url='',                      # Empty for failures
    generation_params=generation_params,
    model_provider=provider,
    status='failed'
)
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:264-280](), [backend/apps/content/processors/text2image_stage.py:529-542]()

---

## Data Models and Relationships

```mermaid
erDiagram
    Project ||--o{ ProjectStage : "has stages"
    Project ||--o| PromptTemplateSet : "uses"
    Project ||--o| ProjectModelConfig : "has config"
    Project }o--|| User : "created by"
    
    ProjectStage {
        uuid id
        string stage_type
        string status
        json input_data
        json output_data
        string error_message
        datetime started_at
        datetime completed_at
    }
    
    ProjectModelConfig ||--o{ ModelProvider : "image_providers"
    
    PromptTemplateSet ||--o{ PromptTemplate : "contains"
    
    PromptTemplate {
        string stage_type
        text template_content
        json variables
    }
    
    PromptTemplate }o--|| ModelProvider : "default provider"
    
    GlobalVariable {
        string scope
        string name
        text value
    }
    
    User ||--o{ GlobalVariable : "owns user-scoped"
    
    ProjectStage ||--o{ GeneratedImage : "produces"
    
    GeneratedImage {
        string image_url
        json generation_params
        string status
    }
    
    GeneratedImage }o--|| ModelProvider : "uses"
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:17-19](), [backend/apps/content/processors/text2image_stage.py:392-408](), [backend/apps/content/processors/text2image_stage.py:410-424]()

---

## Configuration Reference

### Initialization Parameters

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `stage_type` | `'image_generation'` | Identifier for this pipeline stage |
| `max_concurrent` | `3` | Maximum concurrent image generation tasks (not yet implemented) |

**Sources:** [backend/apps/content/processors/text2image_stage.py:40-44]()

### Expected Input Data Structure

The processor expects the `storyboard` stage's `output_data` to contain:

```json
{
  "human_text": {
    "scenes": [
      {
        "scene_number": 1,
        "description": "Scene description",
        "image_prompt": "Detailed image generation prompt",
        "narration_text": "Voiceover text",
        ...
      }
    ]
  }
}
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:140-146]()

### Output Data Structure

After processing, `output_data` contains:

```json
{
  "human_text": {
    "scenes": [
      {
        "scene_number": 1,
        "urls": [
          {"url": "https://..."}
        ],
        ...
      }
    ]
  }
}
```

Additionally, the final `done` event includes:

```json
{
  "total_storyboards": 5,
  "success_count": 4,
  "failed_count": 1,
  "generated_image_ids": [...]
}
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:228-245](), [backend/apps/content/processors/text2image_stage.py:300-318]()

---

# Page: Image-to-Video Stage Processor

# Image-to-Video Stage Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/apps/content/processors/image2video_stage.py
- frontend/package-lock.json

</details>



## Purpose and Scope

This document details the `Image2VideoStageProcessor`, which implements the fifth and final stage of the AI Story video generation pipeline. This processor converts generated images into video clips using external image-to-video AI services (Runway, Pika, or Mock).

For information about earlier pipeline stages, see [LLM Stage Processor](#5.1) and [Text-to-Image Stage Processor](#5.2). For the overall pipeline architecture, see [Video Generation Pipeline](#2.2).

**Sources:** [backend/apps/content/processors/image2video_stage.py:1-48]()

## Overview

The `Image2VideoStageProcessor` class orchestrates the conversion of static images into animated video clips with camera movements. It reads output from both the `image_generation` stage (image URLs) and `camera_movement` stage (camera parameters), then submits generation requests to configured image-to-video AI providers.

Key characteristics:
- **Stage Type**: `video_generation`
- **Base Class**: `StageProcessor` from `core.pipeline.base`
- **Execution Modes**: Synchronous (`process()`) and streaming (`process_stream()`)
- **Concurrency Control**: Max 2 concurrent video generations (configurable)
- **Polling Strategy**: 10-second intervals with 600-second timeout

**Sources:** [backend/apps/content/processors/image2video_stage.py:27-52]()

## Prerequisites and Validation

### Stage Dependencies

```mermaid
graph LR
    subgraph "Completed Stages Required"
        ImageGen["image_generation stage<br/>status: completed<br/>ProjectStage model"]
        CameraMove["camera_movement stage<br/>status: completed<br/>ProjectStage model"]
    end
    
    subgraph "Data Requirements"
        ImageData["output_data.human_text.scenes[].urls<br/>Image URLs from storage"]
        CameraData["output_data.human_text.scenes[].camera_movement<br/>Camera parameters"]
    end
    
    subgraph "Configuration Requirements"
        Provider["ModelProvider<br/>provider_type: image2video<br/>is_active: True"]
    end
    
    ImageGen --> Validation["validate() method<br/>Line 53-112"]
    CameraMove --> Validation
    ImageData --> Validation
    Provider --> Validation
    
    Validation -->|"Success"| Execute["process() or<br/>process_stream()"]
    Validation -->|"Failure"| Error["Return False<br/>Log error"]
```

**Validation Process Diagram**

The `validate()` method performs comprehensive prerequisite checks before allowing stage execution.

**Sources:** [backend/apps/content/processors/image2video_stage.py:53-112]()

### Validation Logic

The validation sequence checks:

| Check Order | Condition | Validation Code |
|------------|-----------|-----------------|
| 1 | Project exists | `Project.objects.get(id=context.project_id)` |
| 2 | `image_generation` stage completed | `ProjectStage.objects.filter(..., status="completed")` line 68-74 |
| 3 | `camera_movement` stage completed | `ProjectStage.objects.filter(..., status="completed")` line 76-83 |
| 4 | Image data exists | `scene.get("urls")` check line 86-92 |
| 5 | Image2video provider configured | `_get_image2video_provider(project)` line 100-103 |

Any validation failure returns `False` and logs an error, preventing execution.

**Sources:** [backend/apps/content/processors/image2video_stage.py:53-112]()

## Execution Modes

The processor implements two execution modes to support different use cases:

### Non-Streaming Mode: `process()`

Used by the automated Pipeline system for background execution via Celery. Returns a single `StageResult` upon completion.

**Execution Flow:**
1. Create/retrieve `ProjectStage` record
2. Update status to `"processing"` (line 125)
3. Retrieve storyboards from `output_data` (line 130)
4. Generate videos for all scenes in sequence
5. Update `ProjectStage` with results
6. Return `StageResult(success=True/False)`

**Sources:** [backend/apps/content/processors/image2video_stage.py:114-201]()

### Streaming Mode: `process_stream()`

Used for real-time SSE (Server-Sent Events) feedback in the web UI. Yields progress events as Python generator.

**Event Types Yielded:**

| Event Type | Purpose | Example Data |
|------------|---------|--------------|
| `stage_update` | Stage status changed | `{"status": "processing", "started_at": "..."}` |
| `info` | General information | `{"message": "开始生成视频，共 3 个分镜..."}` |
| `progress` | Scene progress | `{"current": 1, "total": 3, "scene_number": 1}` |
| `video_generated` | Video created | `{"scene_number": 1, "video_urls": {...}}` |
| `warning` | Non-fatal issue | `{"message": "分镜 2 没有图片URL，跳过"}` |
| `error` | Fatal error | `{"error": "视频生成异常: ..."}` |
| `done` | Completion | `{"message": "视频生成完成: 成功 3/3"}` |

**Sources:** [backend/apps/content/processors/image2video_stage.py:203-354]()

## Video Generation Workflow

### Overall Process Flow

```mermaid
sequenceDiagram
    participant Processor as Image2VideoStageProcessor
    participant DB as ProjectStage model
    participant Builder as _build_prompt()
    participant Factory as create_ai_client()
    participant Client as Image2VideoClient
    participant API as Runway/Pika API
    participant Storage as File Storage
    
    Processor->>DB: Retrieve output_data.scenes[]
    
    loop For Each Scene
        Processor->>DB: Get scene.urls[0]
        Processor->>Builder: _build_prompt(project, storyboard)
        Builder->>Builder: Load PromptTemplate (line 566)
        Builder->>Builder: Convert image to base64 (line 578)
        Builder->>Builder: Render Jinja2 template (line 592)
        Builder-->>Processor: Rendered prompt string
        
        Processor->>Factory: create_ai_client(provider)
        Factory-->>Processor: Client instance
        
        Processor->>Client: _generate_video(api_url, session_id, prompt)
        Client->>API: POST video generation request
        API-->>Client: video_urls response
        Client-->>Processor: video_urls dict
        
        Processor->>DB: Update scene.video_urls
        Processor->>Processor: Yield progress event (streaming)
    end
    
    Processor->>DB: Update output_data, status="completed"
```

**Video Generation Sequence Diagram**

**Sources:** [backend/apps/content/processors/image2video_stage.py:482-539]()

### Single Video Generation

The `_generate_single_video_stream()` method handles individual scene video generation with streaming progress updates:

```python
# Line 482-539 implementation flow:
# 1. Build prompt from template
prompt = self._build_prompt(project, storyboard)

# 2. Extract image URL
image_urls = storyboard.get("urls", [])

# 3. Get provider configuration
model_name = provider.model_name
api_key = provider.api_key
api_url = provider.api_url

# 4. Create AI client and generate
client = create_ai_client(provider)
video_urls = client._generate_video(api_url, session_id, prompt)

# 5. Yield completion event
yield {"type": "video_generated", "video_urls": video_urls}
```

**Sources:** [backend/apps/content/processors/image2video_stage.py:482-539]()

## Prompt Building System

### Template Resolution Process

```mermaid
graph TB
    Start["_build_prompt(project, storyboard)"]
    
    Start --> GetTemplate["_get_prompt_template(project)<br/>Line 540-559"]
    
    GetTemplate --> Check1{project.prompt_template_set<br/>exists?}
    Check1 -->|Yes| UseProject["Use project template set"]
    Check1 -->|No| UseDefault["PromptTemplateSet.objects.filter<br/>(is_default=True)"]
    
    UseProject --> Query["PromptTemplate.objects.filter<br/>stage_type='video_generation'"]
    UseDefault --> Query
    
    Query --> PrepVars["Prepare template_vars dict<br/>Line 582-589"]
    
    PrepVars --> Convert["image_to_base64(image_path)<br/>Line 471-480"]
    Convert --> Base64["storyboard_copy['url'] = base64_image<br/>Line 579"]
    
    Base64 --> Render["jinja_template.render(**template_vars)<br/>Line 592-593"]
    
    Render --> Return["Return rendered_prompt<br/>Line 595"]
    
    Query -->|Not Found| Error["Raise ValueError<br/>Line 569"]
```

**Prompt Template Resolution Workflow**

**Sources:** [backend/apps/content/processors/image2video_stage.py:540-599]()

### Template Variable Structure

The prompt builder merges multiple data sources:

```python
# Line 582-589: Template variables
template_vars = {
    'project': {
        'name': project.name,
        'description': project.description,
        'original_topic': project.original_topic,
    },
    # Merge all storyboard fields
    **storyboard_copy  # includes: scene_number, scene_description, 
                       # narration_text, duration_seconds, url (base64)
}
```

### Image Base64 Conversion

Local image files are converted to base64 strings for API submission:

```python
# Line 471-480: image_to_base64() method
def image_to_base64(self, image_path):
    """将本地图片转换为 Base64 字符串（带格式前缀）"""
    image = Path(image_path)
    with open(image, "rb") as f:
        base64_str = base64.b64encode(f.read()).decode("utf-8")
    return f"{base64_str}"
```

The image path is resolved from storage URLs (line 576-578):
```python
path_list = image_url.split("/")[-2:]
image_path = Path(image_dir, *path_list)
```

**Sources:** [backend/apps/content/processors/image2video_stage.py:471-480](), [backend/apps/content/processors/image2video_stage.py:561-599]()

## Model Provider Integration

### Provider Selection Logic

```mermaid
graph TD
    Start["_get_image2video_provider(project)<br/>Line 374-397"]
    
    Start --> CheckConfig{project.model_config<br/>exists?}
    
    CheckConfig -->|Yes| GetProviders["config.video_providers.all()"]
    GetProviders --> HasProviders{providers list<br/>not empty?}
    
    HasProviders -->|Yes| UseFirst["Return providers[0]<br/>TODO: Load balancing<br/>Line 385-387"]
    
    CheckConfig -->|No| SystemDefault
    HasProviders -->|No| SystemDefault
    
    SystemDefault["ModelProvider.objects.filter<br/>provider_type='image2video'<br/>is_active=True<br/>Line 390-392"]
    
    SystemDefault --> Found{Provider<br/>found?}
    
    Found -->|Yes| Return["Return provider<br/>Line 397"]
    Found -->|No| Raise["Raise Exception<br/>'未找到可用的图生视频模型提供商'<br/>Line 395"]
```

**Model Provider Selection Workflow**

**Sources:** [backend/apps/content/processors/image2video_stage.py:374-397]()

### Provider Configuration Structure

The `ModelProvider` model fields used:

| Field | Purpose | Example Value |
|-------|---------|---------------|
| `provider_type` | Service category | `"image2video"` |
| `model_name` | Specific model | `"gen3a_turbo"` |
| `api_key` | Authentication | Session ID or API token |
| `api_url` | Service endpoint | API URL for video generation |
| `is_active` | Enable/disable | `True` |
| `executor_class` | Client implementation | Path to client class |

The processor creates AI clients using the factory pattern:

```python
# Line 519: Client creation
client = create_ai_client(provider)

# Line 520-525: Video generation call
video_urls = client._generate_video(
    api_url=api_url,
    session_id=api_key,
    model=model_name,
    prompt=prompt,
)
```

**Sources:** [backend/apps/content/processors/image2video_stage.py:374-397](), [backend/apps/content/processors/image2video_stage.py:519-526]()

## Error Handling and State Management

### Failure Callback

The `on_failure()` method handles stage failures:

```python
# Line 356-370: Failure handling
def on_failure(self, context: PipelineContext, error: Exception):
    try:
        project = Project.objects.get(id=context.project_id)
        stage = ProjectStage.objects.filter(
            project=project, stage_type=self.stage_type
        ).first()
        
        if stage:
            stage.status = "failed"
            stage.error_message = str(error)
            stage.save()
    except Exception as e:
        logger.error(f"更新失败状态失败: {str(e)}")
```

**Sources:** [backend/apps/content/processors/image2video_stage.py:356-370]()

### Partial Completion Handling

The processor distinguishes between complete success, partial success, and failure:

```python
# Line 177-192: Result handling
success_count = len(generated_videos)
failed_count = # counted during generation

output_data = {
    "human_text": {"scenes": storyboards},
    "total_storyboards": total,
    "success_count": success_count,
    "failed_count": failed_count,
    "generated_videos": generated_videos,
}

stage.status = "completed" if failed_count == 0 else "partially_completed"
```

When individual scenes fail, the processor continues processing remaining scenes and marks the stage as `"partially_completed"` rather than `"failed"`.

**Sources:** [backend/apps/content/processors/image2video_stage.py:177-192]()

### Streaming Error Recovery

In streaming mode, per-scene errors are yielded but don't halt processing:

```python
# Line 321-328: Per-scene error handling
except Exception as e:
    failed_count += 1
    logger.error(f"分镜 {index} 生成失败: {str(e)}")
    yield {
        "type": "error",
        "error": f"分镜 {index} 生成失败: {str(e)}",
        "scene_number": index,
    }
    # Loop continues to next scene
```

**Sources:** [backend/apps/content/processors/image2video_stage.py:321-328]()

## Output Data Structure

### ProjectStage.output_data Schema

The processor stores results in the `ProjectStage.output_data` JSON field:

```json
{
  "human_text": {
    "scenes": [
      {
        "scene_number": 1,
        "scene_description": "...",
        "narration_text": "...",
        "duration_seconds": 8,
        "urls": [{"url": "http://..."}],
        "camera_movement": {...},
        "video_urls": {
          "data": [
            {"url": "http://...", "duration": 8.0}
          ]
        }
      }
    ]
  },
  "total_storyboards": 3,
  "success_count": 3,
  "failed_count": 0,
  "generated_videos": [
    {"scene_number": 1, "video_urls": {...}},
    {"scene_number": 2, "video_urls": {...}},
    {"scene_number": 3, "video_urls": {...}}
  ]
}
```

### Data Update Flow

```mermaid
graph LR
    subgraph "Stage Input"
        ImageStage["image_generation stage<br/>output_data.scenes[].urls"]
        CameraStage["camera_movement stage<br/>output_data.scenes[].camera_movement"]
    end
    
    subgraph "Processing"
        Processor["Image2VideoStageProcessor<br/>_generate_single_video_stream()"]
        API["AI Service Response<br/>video_urls dict"]
    end
    
    subgraph "Stage Output"
        UpdateScene["scene['video_urls'] = video_urls<br/>Line 302"]
        UpdateDB["ProjectStage.objects.update<br/>output_data=...<br/>Line 313"]
    end
    
    ImageStage --> Processor
    CameraStage --> Processor
    Processor --> API
    API --> UpdateScene
    UpdateScene --> UpdateDB
    
    UpdateDB --> JianYing["JianyingDraftService<br/>reads video_urls for export"]
```

**Data Flow from Input Stages to JianyingPro Export**

The `video_urls` data structure added by this processor is consumed by the JianyingPro draft generator (see [JianyingDraftGenerator Service](#7.1)) to create video editing projects.

**Sources:** [backend/apps/content/processors/image2video_stage.py:294-313](), [backend/apps/content/processors/image2video_stage.py:181-192]()

## Configuration Parameters

### Processor Constants

```python
# Line 49-51: Configuration constants
self.max_concurrent = 2      # Max parallel video generations
self.poll_interval = 10      # Status check interval (seconds)
self.max_wait_time = 600     # Maximum wait time (seconds)
```

These values control concurrency and timeout behavior. Video generation is slower than image generation, so `max_concurrent` is set lower to prevent overwhelming the API service.

**Sources:** [backend/apps/content/processors/image2video_stage.py:49-51]()

### Generation Parameters

Default video generation parameters (line 427-434):

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `aspect_ratio` | `"9:16"` | Vertical video format |
| `generate_audio` | `True` | Enable audio generation |
| `duration_seconds` | From `storyboard.duration_seconds` | Video length (typically 8) |

These parameters are passed to the AI client's `_generate_video()` method along with the rendered prompt.

**Sources:** [backend/apps/content/processors/image2video_stage.py:427-434]()

---

# Page: AI Model Integration

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/models/migrations/0004_create_mock_providers.py
- backend/apps/models/models.py
- backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py
- backend/core/ai_client/mock_image2video_client.py
- backend/core/ai_client/mock_llm_client.py
- backend/core/ai_client/mock_text2image_client.py

</details>



## Purpose and Scope

This document describes how the AI Story platform integrates with external AI services to power the five-stage video generation pipeline. The integration layer implements the Dependency Inversion Principle (DIP), allowing the system to depend on abstract interfaces rather than concrete AI service implementations. This architecture enables flexible provider selection, A/B testing, cost optimization, and seamless development workflows using mock services.

For detailed information about specific subsystems:
- Model provider configuration and the `create_ai_client` factory pattern: see [Model Provider System](#6.1)
- Prompt template management and variable resolution: see [Prompt Template System](#6.2)
- Mock API infrastructure for development: see [Mock API System](#6.3)
- Technical implementation of mock clients: see [Mock Client Implementations](#6.4)

For information about how stage processors use these AI clients: see [Pipeline Stage Processors](#5)

---

## Integration Architecture Overview

The AI integration layer sits between pipeline stage processors and external AI services, providing a unified interface for all AI operations regardless of the underlying provider.

```mermaid
graph TB
    subgraph "Pipeline Layer"
        LLMProc["LLMStageProcessor<br/>(rewrite, storyboard, camera_movement)"]
        T2IProc["Text2ImageStageProcessor<br/>(image_generation)"]
        I2VProc["Image2VideoStageProcessor<br/>(video_generation)"]
    end
    
    subgraph "Integration Layer"
        Factory["create_ai_client()<br/>Factory Function"]
        
        Factory --> LLMBase["LLMClient<br/>(base class)"]
        Factory --> T2IBase["Text2ImageClient<br/>(base class)"]
        Factory --> I2VBase["Image2VideoClient<br/>(base class)"]
    end
    
    subgraph "Configuration"
        MPModel["ModelProvider Model"]
        MPModel --> ProviderType["provider_type:<br/>llm/text2image/image2video"]
        MPModel --> ExecClass["executor_class:<br/>Python class path"]
        MPModel --> APIConfig["API credentials:<br/>api_url, api_key, model_name"]
    end
    
    subgraph "Concrete Implementations"
        LLMBase --> OpenAI["OpenAIClient"]
        LLMBase --> MockLLM["MockLLMClient"]
        
        T2IBase --> T2IClient["Text2ImageClient<br/>(Stable Diffusion)"]
        T2IBase --> ComfyUI1["ComfyUIClient"]
        T2IBase --> MockT2I["MockText2ImageClient"]
        
        I2VBase --> I2VClient["Image2VideoClient<br/>(Runway/Pika)"]
        I2VBase --> ComfyUI2["ComfyUIClient"]
        I2VBase --> MockI2V["MockImage2VideoClient"]
    end
    
    LLMProc --> Factory
    T2IProc --> Factory
    I2VProc --> Factory
    
    Factory --> MPModel
    
    OpenAI --> ExtAPI1["OpenAI API"]
    T2IClient --> ExtAPI2["Stable Diffusion API"]
    I2VClient --> ExtAPI3["Runway/Pika API"]
    
    MockLLM --> LocalMock["Local Mock Responses"]
    MockT2I --> LocalMock
    MockI2V --> LocalMock
```

**Sources:** [backend/apps/models/models.py:10-126](), [backend/core/ai_client/mock_llm_client.py:1-216](), [backend/core/ai_client/mock_text2image_client.py:1-113](), [backend/core/ai_client/mock_image2video_client.py:1-105]()

---

## ModelProvider Configuration Model

The `ModelProvider` model is the central configuration entity that defines AI service connections. Each provider instance represents a specific AI service endpoint with its credentials and parameters.

### Provider Type System

The platform supports three types of AI providers, each serving specific pipeline stages:

| Provider Type | Database Value | Pipeline Stages | Executor Classes Available |
|--------------|----------------|-----------------|---------------------------|
| **LLM** | `llm` | rewrite, storyboard, camera_movement | `OpenAIClient`, `MockLLMClient` |
| **Text-to-Image** | `text2image` | image_generation | `Text2ImageClient`, `ComfyUIClient`, `MockText2ImageClient` |
| **Image-to-Video** | `image2video` | video_generation | `Image2VideoClient`, `ComfyUIClient`, `MockImage2VideoClient` |

**Sources:** [backend/apps/models/models.py:16-20](), [backend/apps/models/models.py:23-38]()

### ModelProvider Schema

```mermaid
erDiagram
    ModelProvider {
        uuid id PK
        string name
        string provider_type "llm/text2image/image2video"
        string executor_class "Python class path"
        string api_url
        string api_key "encrypted storage planned"
        string model_name
        int max_tokens "LLM only"
        float temperature "LLM only"
        float top_p "LLM only"
        int timeout
        boolean is_active
        int priority "load balancing weight"
        int rate_limit_rpm
        int rate_limit_rpd
        json extra_config
        datetime created_at
        datetime updated_at
    }
    
    ModelUsageLog {
        uuid id PK
        uuid model_provider_id FK
        json request_data
        json response_data
        int tokens_used
        int latency_ms
        string status
        string error_message
        uuid project_id
        string stage_type
        datetime created_at
    }
    
    ModelProvider ||--o{ ModelUsageLog : "tracks usage"
```

**Sources:** [backend/apps/models/models.py:40-86](), [backend/apps/models/models.py:128-169]()

### Key ModelProvider Fields

**Identity and Type:**
- `id`: UUID primary key
- `name`: Human-readable identifier (e.g., "Mock LLM API", "OpenAI GPT-4")
- `provider_type`: One of `llm`, `text2image`, `image2video`

**Executor Configuration:**
- `executor_class`: Full Python class path implementing the provider type interface (e.g., `core.ai_client.mock_llm_client.MockLLMClient`)
- The `get_executor_choices()` method returns valid executor classes for the provider type
- The `validate_executor_class()` method ensures the configured executor matches the provider type

**API Connection:**
- `api_url`: Service endpoint (e.g., "https://api.openai.com/v1" or "http://localhost:8010/api/mock/llm/")
- `api_key`: Authentication credentials
- `model_name`: Specific model identifier (e.g., "gpt-4", "mock-llm-v1")

**Parameters:**
- `max_tokens`, `temperature`, `top_p`: LLM generation parameters
- `timeout`: Request timeout in seconds
- `extra_config`: JSON field for provider-specific configuration

**Management:**
- `is_active`: Enable/disable without deletion
- `priority`: Higher values preferred for load balancing (default: 0)
- `rate_limit_rpm`, `rate_limit_rpd`: Rate limiting thresholds

**Sources:** [backend/apps/models/models.py:40-74]()

---

## Configuration Resolution Flow

The system resolves which AI provider to use through a three-tier hierarchy, allowing fine-grained control at project, template, and system levels.

```mermaid
flowchart TD
    Start["Stage Processor Executes<br/>(e.g., LLMStageProcessor)"]
    
    Start --> CheckProject{"Project has<br/>model_config?"}
    
    CheckProject -->|Yes| GetStageProviders["Get stage-specific providers<br/>from project.model_config"]
    GetStageProviders --> StageKey{"Stage key exists?<br/>(e.g., 'rewrite_providers')"}
    
    StageKey -->|Yes| ProviderList["Get providers list:<br/>project.model_config['rewrite_providers']"]
    ProviderList --> SelectFirst["Select first active provider<br/>TODO: Implement load balancing"]
    
    StageKey -->|No| CheckTemplate
    CheckProject -->|No| CheckTemplate{"Project has<br/>prompt_template_set?"}
    
    CheckTemplate -->|Yes| GetTemplate["Get PromptTemplate<br/>for current stage_type"]
    GetTemplate --> TemplateProvider{"Template has<br/>model_provider?"}
    
    TemplateProvider -->|Yes| UseTemplate["Use template.model_provider"]
    TemplateProvider -->|No| SystemDefault
    
    CheckTemplate -->|No| SystemDefault["Query ModelProvider.objects<br/>filter(provider_type=X, is_active=True)<br/>order_by('-priority')"]
    
    SystemDefault --> UseSystem["Use first provider<br/>from system query"]
    
    SelectFirst --> CreateClient["create_ai_client(provider)"]
    UseTemplate --> CreateClient
    UseSystem --> CreateClient
    
    CreateClient --> LoadExecutor["Dynamic import:<br/>executor_class path"]
    LoadExecutor --> Instantiate["Instantiate executor<br/>with provider config"]
    Instantiate --> Execute["Execute AI operation"]
```

**Sources:** [backend/apps/models/models.py:1-126](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-125]()

### Configuration Hierarchy Details

**Tier 1: Project-Level Configuration (Highest Priority)**

Projects can specify different providers for each stage via the `model_config` JSON field:

```python
project.model_config = {
    "rewrite_providers": [provider_uuid_1, provider_uuid_2],
    "storyboard_providers": [provider_uuid_3],
    "image_providers": [provider_uuid_4],
    "camera_providers": [provider_uuid_5],
    "video_providers": [provider_uuid_6]
}
```

This enables:
- A/B testing different LLMs for the same stage
- Cost optimization by routing stages to cheaper providers
- Fallback providers if the primary fails
- Custom workflows per project

**Tier 2: Template-Level Configuration**

Each `PromptTemplate` can specify a default `model_provider` foreign key. When a project uses a template set without project-level overrides, the template's provider is used.

**Tier 3: System-Level Default**

If no project or template configuration exists, the system queries for active providers of the required type, ordered by priority:

```python
ModelProvider.objects.filter(
    provider_type='llm',  # or 'text2image' or 'image2video'
    is_active=True
).order_by('-priority').first()
```

**Sources:** [backend/apps/models/models.py:76-86]()

---

## Mock Provider System

Mock providers are first-class AI service implementations designed for development, testing, and demonstration purposes. They return predefined responses without external API calls, enabling rapid development and cost-free testing.

### Mock Provider Configuration

The migration [backend/apps/models/migrations/0004_create_mock_providers.py]() creates three mock providers during database setup:

```mermaid
graph LR
    Migration["0004_create_mock_providers.py"]
    
    Migration --> MockLLM["Mock LLM API<br/>ModelProvider"]
    Migration --> MockT2I["Mock Text2Image API<br/>ModelProvider"]
    Migration --> MockI2V["Mock Image2Video API<br/>ModelProvider"]
    
    MockLLM --> LLMConfig["provider_type: 'llm'<br/>executor_class:<br/>'core.ai_client.mock_llm_client.MockLLMClient'<br/>api_url: 'http://localhost:8010/api/mock/llm/'<br/>model_name: 'mock-llm-v1'<br/>priority: 100"]
    
    MockT2I --> T2IConfig["provider_type: 'text2image'<br/>executor_class:<br/>'core.ai_client.mock_text2image_client.MockText2ImageClient'<br/>api_url: 'http://localhost:8010/api/mock'<br/>model_name: 'mock-text2image-v1'<br/>priority: 100"]
    
    MockI2V --> I2VConfig["provider_type: 'image2video'<br/>executor_class:<br/>'core.ai_client.mock_image2video_client.MockImage2VideoClient'<br/>api_url: 'http://localhost:8010/api/mock'<br/>model_name: 'mock-image2video-v1'<br/>priority: 100"]
```

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:7-124]()

### Mock Provider Characteristics

All mock providers share these configuration patterns:

| Field | Value Pattern | Purpose |
|-------|---------------|---------|
| `priority` | 100 (high) | Ensures mock providers are selected by default in development |
| `api_key` | "mock-api-key-not-required" | Placeholder value, not validated |
| `is_active` | True | Enabled by default after migration |
| `extra_config['is_mock']` | True | Metadata flag identifying mock providers |
| `rate_limit_rpm` | High (100-1000) | No real API to protect |

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:15-91]()

---

## Executor Class System

The `executor_class` field implements the Dependency Inversion Principle by storing a string path to the Python class that handles AI operations. The factory function dynamically imports and instantiates the appropriate class at runtime.

### Executor Class Mapping

```mermaid
graph TB
    subgraph "LLM Executors"
        LLMChoice1["'core.ai_client.openai_client.OpenAIClient'"]
        LLMChoice2["'core.ai_client.mock_llm_client.MockLLMClient'"]
    end
    
    subgraph "Text2Image Executors"
        T2IChoice1["'core.ai_client.text2image_client.Text2ImageClient'"]
        T2IChoice2["'core.ai_client.comfyui_client.ComfyUIClient'"]
        T2IChoice3["'core.ai_client.mock_text2image_client.MockText2ImageClient'"]
    end
    
    subgraph "Image2Video Executors"
        I2VChoice1["'core.ai_client.image2video_client.Image2VideoClient'"]
        I2VChoice2["'core.ai_client.comfyui_client.ComfyUIClient'"]
        I2VChoice3["'core.ai_client.mock_image2video_client.MockImage2VideoClient'"]
    end
    
    ProviderType["ModelProvider.provider_type"]
    
    ProviderType -->|"'llm'"| LLMChoice1
    ProviderType -->|"'llm'"| LLMChoice2
    
    ProviderType -->|"'text2image'"| T2IChoice1
    ProviderType -->|"'text2image'"| T2IChoice2
    ProviderType -->|"'text2image'"| T2IChoice3
    
    ProviderType -->|"'image2video'"| I2VChoice1
    ProviderType -->|"'image2video'"| I2VChoice2
    ProviderType -->|"'image2video'"| I2VChoice3
```

**Sources:** [backend/apps/models/models.py:23-38]()

### Executor Class Validation

The `ModelProvider` model provides methods to ensure executor class validity:

**`get_executor_choices()`** - Returns valid executor options for the provider type:
```python
executor_map = {
    'llm': self.LLM_EXECUTORS,
    'text2image': self.TEXT2IMAGE_EXECUTORS,
    'image2video': self.IMAGE2VIDEO_EXECUTORS,
}
return executor_map.get(self.provider_type, [])
```

**`get_default_executor()`** - Returns the first (default) executor for the provider type

**`validate_executor_class()`** - Checks if the configured executor is in the allowed list for the provider type

**Sources:** [backend/apps/models/models.py:88-125]()

---

## Mock Client Response Patterns

Mock clients return predefined, realistic responses that enable end-to-end testing of the video generation pipeline without external dependencies.

### MockLLMClient Response Templates

The `MockLLMClient` maintains a dictionary of stage-specific response templates:

```mermaid
graph TD
    Prompt["Input Prompt<br/>(from stage processor)"]
    
    Prompt --> Analyze["Analyze prompt keywords:<br/>prompt.lower()"]
    
    Analyze --> Rewrite{"Contains:<br/>'改写'/'rewrite'?"}
    Analyze --> Storyboard{"Contains:<br/>'分镜'/'storyboard'?"}
    Analyze --> Camera{"Contains:<br/>'运镜'/'camera'?"}
    
    Rewrite -->|Yes| RewriteResp["MOCK_RESPONSES['rewrite']<br/>Optimized story text"]
    Storyboard -->|Yes| StoryResp["MOCK_RESPONSES['storyboard']<br/>JSON array of 3 scenes"]
    Camera -->|Yes| CameraResp["MOCK_RESPONSES['camera_movement']<br/>JSON camera parameters"]
    
    Rewrite -->|No| Default
    Storyboard -->|No| Default
    Camera -->|No| Default["MOCK_RESPONSES['default']<br/>Generic response"]
    
    RewriteResp --> Response["AIResponse object<br/>with metadata"]
    StoryResp --> Response
    CameraResp --> Response
    Default --> Response
```

**Sources:** [backend/core/ai_client/mock_llm_client.py:18-75](), [backend/core/ai_client/mock_llm_client.py:177-197]()

### MockText2ImageClient URL Generation

The `MockText2ImageClient` uses deterministic hash-based selection to ensure consistent images for the same prompt:

```python
# From MOCK_IMAGE_URLS list
MOCK_IMAGE_URLS = [
    "https://picsum.photos/1024/1024?random=1",
    "https://picsum.photos/1024/1024?random=2",
    # ... 5 URLs total
]

# Select based on prompt hash
prompt_hash = hash(prompt) % len(MOCK_IMAGE_URLS)
base_url = MOCK_IMAGE_URLS[prompt_hash]

# Add seed for multiple samples
url = f"{base_url}&seed={prompt_hash + i}"
```

This ensures the same prompt always returns the same placeholder image, making UI behavior predictable during development.

**Sources:** [backend/core/ai_client/mock_text2image_client.py:18-76]()

### MockImage2VideoClient Video Selection

The `MockImage2VideoClient` uses a similar hash-based approach with sample video URLs:

```python
MOCK_VIDEO_URLS = [
    "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4",
    "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
    "https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/360/Big_Buck_Bunny_360_10s_1MB.mp4",
]

# Hash-based selection from image URL
image_hash = hash(image_url) % len(MOCK_VIDEO_URLS)
video_url = MOCK_VIDEO_URLS[image_hash]
```

**Sources:** [backend/core/ai_client/mock_image2video_client.py:17-69]()

---

## Model Usage Tracking

The `ModelUsageLog` model records every AI API call for analytics, cost tracking, and debugging.

### Usage Log Schema

Each log entry captures:

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `model_provider` | ForeignKey | Reference to the ModelProvider used |
| `request_data` | JSON | Full request payload sent to AI service |
| `response_data` | JSON | Complete response from AI service |
| `tokens_used` | Integer | Token consumption (LLM only) |
| `latency_ms` | Integer | Request duration in milliseconds |
| `status` | String | "success" or error status |
| `error_message` | Text | Error details if failed |
| `project_id` | UUID | Associated project (nullable) |
| `stage_type` | String | Pipeline stage (e.g., "rewrite") |
| `created_at` | DateTime | Timestamp |

**Sources:** [backend/apps/models/models.py:128-169]()

### Usage Log Indexing

The model defines composite indexes for common query patterns:

```python
indexes = [
    models.Index(fields=['model_provider', '-created_at']),  # Provider usage over time
    models.Index(fields=['project_id', 'stage_type']),       # Project-specific analytics
]
```

**Sources:** [backend/apps/models/models.py:163-166]()

---

## Integration with Prompt Templates

Mock providers are pre-configured as default providers for mock prompt templates created by migration [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py]().

### Template-Provider Binding

```mermaid
graph LR
    TemplateSet["PromptTemplateSet:<br/>'Mock API 测试模板集'"]
    
    TemplateSet --> T1["PromptTemplate<br/>stage_type: 'rewrite'"]
    TemplateSet --> T2["PromptTemplate<br/>stage_type: 'storyboard'"]
    TemplateSet --> T3["PromptTemplate<br/>stage_type: 'image_generation'"]
    TemplateSet --> T4["PromptTemplate<br/>stage_type: 'camera_movement'"]
    TemplateSet --> T5["PromptTemplate<br/>stage_type: 'video_generation'"]
    
    T1 --> P1["model_provider:<br/>Mock LLM API"]
    T2 --> P1
    T4 --> P1
    
    T3 --> P2["model_provider:<br/>Mock Text2Image API"]
    
    T5 --> P3["model_provider:<br/>Mock Image2Video API"]
```

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:54-202]()

This binding ensures that projects using the mock template set automatically use mock providers for all stages, creating a complete mock workflow for development.

---

## Summary

The AI Model Integration layer provides:

1. **Abstraction**: Stage processors depend on interfaces (`LLMClient`, `Text2ImageClient`, `Image2VideoClient`), not concrete implementations
2. **Flexibility**: Three-tier configuration hierarchy (project > template > system) enables fine-grained control
3. **Extensibility**: New AI services can be added by implementing the base client interface and adding an executor class entry
4. **Development Support**: Mock clients provide complete offline development and testing capabilities
5. **Observability**: Usage logs track all AI operations for analytics and debugging
6. **Type Safety**: Provider types and executor classes are validated to prevent configuration errors

For implementation details of specific subsystems, see:
- [Model Provider System](#6.1) - Configuration management and client factory
- [Prompt Template System](#6.2) - Template rendering and variable resolution
- [Mock API System](#6.3) - Development infrastructure
- [Mock Client Implementations](#6.4) - Technical details of mock responses

**Sources:** [backend/apps/models/models.py:1-170](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-125](), [backend/core/ai_client/mock_llm_client.py:1-216](), [backend/core/ai_client/mock_text2image_client.py:1-113](), [backend/core/ai_client/mock_image2video_client.py:1-105]()

---

# Page: Model Provider System

# Model Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/models/migrations/0004_create_mock_providers.py
- backend/apps/models/models.py
- backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py
- backend/core/ai_client/mock_image2video_client.py
- backend/core/ai_client/mock_llm_client.py
- backend/core/ai_client/mock_text2image_client.py

</details>



## Purpose and Scope

This document describes the Model Provider System, which manages AI service configurations and implements a flexible, three-tier model selection strategy. The system allows the platform to integrate multiple AI service providers (OpenAI, Claude, Stable Diffusion, Runway, Pika, etc.) through a unified abstraction layer based on the Dependency Inversion Principle.

This page covers:
- The `ModelProvider` database model and its configuration fields
- Provider types and executor class mappings
- Three-tier configuration hierarchy (project → template → system default)
- Model selection logic during pipeline stage execution
- Mock provider infrastructure for development and testing

For information about how prompts are constructed and rendered, see [Prompt Template System](#6.2). For details on mock client implementations, see [Mock Client Implementations](#6.4). For stage processor implementations that use these providers, see [Pipeline Stage Processors](#5).

---

## ModelProvider Database Model

The `ModelProvider` model is the core configuration entity that stores all information needed to connect to and invoke an AI service. Each provider record represents a single AI service configuration with complete API credentials, model parameters, and execution logic.

### Model Fields

The model contains the following categories of configuration:

**Identity and Type**
- `id` (UUID): Primary key, auto-generated
- `name` (CharField): Human-readable name (e.g., "Mock LLM API", "OpenAI GPT-4")
- `provider_type` (CharField): One of `llm`, `text2image`, or `image2video`
- `executor_class` (CharField): Full Python path to the executor implementation class

**API Configuration**
- `api_url` (URLField): Base URL for the AI service API
- `api_key` (CharField): Authentication credentials (max 512 chars)
- `model_name` (CharField): Specific model identifier (e.g., "gpt-4", "claude-3-opus")

**LLM-Specific Parameters**
- `max_tokens` (IntegerField): Maximum tokens for text generation (default: 2000)
- `temperature` (FloatField): Sampling temperature (default: 0.7)
- `top_p` (FloatField): Nucleus sampling parameter (default: 1.0)

**Performance and Control**
- `timeout` (IntegerField): Request timeout in seconds (default: 60)
- `is_active` (BooleanField): Whether this provider is available for use
- `priority` (IntegerField): Weight for load balancing (default: 0, higher = preferred)

**Rate Limiting**
- `rate_limit_rpm` (IntegerField): Requests per minute limit (default: 60)
- `rate_limit_rpd` (IntegerField): Requests per day limit (default: 1000)

**Extensibility**
- `extra_config` (JSONField): Additional provider-specific parameters stored as JSON

**Timestamps**
- `created_at`, `updated_at` (DateTimeField): Audit timestamps

```mermaid
erDiagram
    ModelProvider {
        UUID id PK
        string name
        string provider_type "llm|text2image|image2video"
        string executor_class
        string api_url
        string api_key
        string model_name
        int max_tokens
        float temperature
        float top_p
        int timeout
        bool is_active
        int priority
        int rate_limit_rpm
        int rate_limit_rpd
        json extra_config
        datetime created_at
        datetime updated_at
    }
    
    ModelUsageLog {
        UUID id PK
        UUID model_provider_id FK
        json request_data
        json response_data
        int tokens_used
        int latency_ms
        string status
        string error_message
        UUID project_id
        string stage_type
        datetime created_at
    }
    
    ModelProvider ||--o{ ModelUsageLog : "logs usage"
```

**Model Provider Entity-Relationship Diagram**

Sources: [backend/apps/models/models.py:10-86]()

---

## Provider Types and Executor Classes

The system supports three provider types, each with its own set of available executor implementations. The `executor_class` field stores the full Python import path to the concrete client class that will handle API communication.

### Provider Type Mapping

```mermaid
graph TB
    subgraph ProviderTypes["Provider Types (provider_type)"]
        LLM["llm<br/>'LLM模型'"]
        T2I["text2image<br/>'文生图模型'"]
        I2V["image2video<br/>'图生视频模型'"]
    end
    
    subgraph LLMExecutors["LLM Executors"]
        OpenAI["core.ai_client.openai_client.OpenAIClient"]
        MockLLM["core.ai_client.mock_llm_client.MockLLMClient"]
    end
    
    subgraph T2IExecutors["Text2Image Executors"]
        T2IClient["core.ai_client.text2image_client.Text2ImageClient"]
        ComfyUI1["core.ai_client.comfyui_client.ComfyUIClient"]
        MockT2I["core.ai_client.mock_text2image_client.MockText2ImageClient"]
    end
    
    subgraph I2VExecutors["Image2Video Executors"]
        I2VClient["core.ai_client.image2video_client.Image2VideoClient"]
        ComfyUI2["core.ai_client.comfyui_client.ComfyUIClient"]
        MockI2V["core.ai_client.mock_image2video_client.MockImage2VideoClient"]
    end
    
    LLM --> OpenAI
    LLM --> MockLLM
    
    T2I --> T2IClient
    T2I --> ComfyUI1
    T2I --> MockT2I
    
    I2V --> I2VClient
    I2V --> ComfyUI2
    I2V --> MockI2V
```

**Provider Type to Executor Class Mapping**

### Executor Class Constants

The `ModelProvider` model defines executor options as class-level constants:

| Provider Type | Constant Name | Available Executors |
|---------------|---------------|---------------------|
| `llm` | `LLM_EXECUTORS` | `OpenAIClient`, `MockLLMClient` |
| `text2image` | `TEXT2IMAGE_EXECUTORS` | `Text2ImageClient`, `ComfyUIClient`, `MockText2ImageClient` |
| `image2video` | `IMAGE2VIDEO_EXECUTORS` | `Image2VideoClient`, `ComfyUIClient`, `MockImage2VideoClient` |

### Helper Methods

The `ModelProvider` model provides utility methods for working with executor classes:

**`get_executor_choices()`** - Returns the list of valid executor options for the provider's type
- Returns: List of tuples `[(class_path, display_name), ...]`
- Source: [backend/apps/models/models.py:88-100]()

**`get_default_executor()`** - Returns the default (first) executor class path for the provider's type
- Returns: String containing the executor class path
- Source: [backend/apps/models/models.py:102-112]()

**`validate_executor_class()`** - Validates that the configured executor class is allowed for the provider type
- Returns: Boolean indicating validity
- Source: [backend/apps/models/models.py:114-125]()

Sources: [backend/apps/models/models.py:22-38](), [backend/apps/models/models.py:88-125]()

---

## Three-Tier Configuration Hierarchy

The model provider system implements a sophisticated three-tier configuration hierarchy that allows fine-grained control over which AI service is used for each pipeline stage. The resolution order is: **Project Config → Template Default → System Default**.

```mermaid
graph TD
    StageExec["Stage Execution<br/>LLMStageProcessor._build_prompt()"]
    
    StageExec --> Check1{"project.model_config<br/>exists?"}
    
    Check1 -->|"Yes"| ProjectConfig["Project Model Config<br/>JSON field on Project model"]
    ProjectConfig --> GetStageProviders["Get stage-specific providers<br/>model_config['rewrite_providers']<br/>model_config['storyboard_providers']<br/>model_config['image_providers']<br/>model_config['camera_providers']<br/>model_config['video_providers']"]
    
    GetStageProviders --> SelectFirst["Select First Provider<br/>(TODO: Load balancing)"]
    
    Check1 -->|"No"| Check2{"prompt_template<br/>.model_provider?"}
    
    Check2 -->|"Yes"| TemplateProvider["PromptTemplate.model_provider<br/>ForeignKey to ModelProvider"]
    
    Check2 -->|"No"| SystemDefault["Query System Default<br/>ModelProvider.objects.filter(<br/>  provider_type=stage_type,<br/>  is_active=True<br/>).order_by('-priority').first()"]
    
    SelectFirst --> LoadProvider["Load ModelProvider<br/>from database"]
    TemplateProvider --> LoadProvider
    SystemDefault --> LoadProvider
    
    LoadProvider --> CreateClient["create_ai_client()<br/>Factory function"]
    
    CreateClient --> DynamicImport["importlib.import_module<br/>Load executor_class"]
    
    DynamicImport --> InstantiateClient["Instantiate Client<br/>with provider config"]
    
    InstantiateClient --> APICall["Execute AI API Call"]
```

**Model Provider Selection Flow with Code Entity Mapping**

### Tier 1: Project-Specific Configuration

Projects can override model providers on a per-stage basis using the `model_config` JSON field. This provides the highest priority configuration.

**Structure of `project.model_config`:**
```json
{
  "rewrite_providers": ["uuid-of-provider-1", "uuid-of-provider-2"],
  "storyboard_providers": ["uuid-of-provider-3"],
  "image_providers": ["uuid-of-provider-4"],
  "camera_providers": ["uuid-of-provider-5"],
  "video_providers": ["uuid-of-provider-6", "uuid-of-provider-7"]
}
```

Each key maps to a list of `ModelProvider` UUIDs. The system currently selects the first provider in the list, but the list structure supports future load balancing implementations.

### Tier 2: Template-Level Defaults

If a project doesn't specify a model provider, the system falls back to the `model_provider` field on the `PromptTemplate` associated with the stage. This is a `ForeignKey` relationship to the `ModelProvider` model.

This tier allows template authors to specify recommended AI services that work well with their specific prompt engineering approach.

### Tier 3: System-Wide Defaults

If neither project nor template configuration exists, the system queries for an active provider matching the required `provider_type`, ordered by `priority` (descending).

**Query logic:**
```python
ModelProvider.objects.filter(
    provider_type=stage_type,
    is_active=True
).order_by('-priority').first()
```

This ensures that even unconfigured projects can execute stages using the highest-priority available provider.

Sources: Based on system architecture diagrams and model definitions in [backend/apps/models/models.py:10-86]()

---

## Model Selection and Client Instantiation

The model selection logic is implemented in stage processor classes and uses a factory pattern to create AI client instances dynamically.

### Stage Type to Provider Type Mapping

```mermaid
graph LR
    subgraph StageTypes["Pipeline Stage Types"]
        Rewrite["rewrite"]
        Storyboard["storyboard"]
        ImageGen["image_generation"]
        Camera["camera_movement"]
        VideoGen["video_generation"]
    end
    
    subgraph ProviderTypes["Required provider_type"]
        LLM["llm"]
        T2I["text2image"]
        I2V["image2video"]
    end
    
    Rewrite --> LLM
    Storyboard --> LLM
    ImageGen --> T2I
    Camera --> LLM
    VideoGen --> I2V
```

**Stage Type to Provider Type Mapping**

### create_ai_client Factory Pattern

The `create_ai_client()` factory function (referenced in diagrams) implements dynamic client instantiation:

1. **Load Provider Configuration**: Retrieve the `ModelProvider` record from the database
2. **Dynamic Import**: Use `importlib.import_module()` to load the executor class specified in `executor_class` field
3. **Instantiate Client**: Create an instance of the executor class, passing provider configuration
4. **Return Client**: Return the configured client implementing the appropriate base class interface (`LLMClient`, `Text2ImageClient`, or `Image2VideoClient`)

**Dependency Inversion Principle**: The system depends on abstract base classes (`LLMClient`, `Text2ImageClient`, `Image2VideoClient`) rather than concrete implementations. This allows adding new AI services by creating a new executor class and `ModelProvider` record, without modifying existing code.

### Configuration Parameter Passing

When instantiating executor classes, the factory passes relevant `ModelProvider` fields:

| Parameter | Source Field | Used By |
|-----------|--------------|---------|
| `api_url` | `ModelProvider.api_url` | All executors |
| `api_key` | `ModelProvider.api_key` | All executors |
| `model_name` | `ModelProvider.model_name` | All executors |
| `max_tokens` | `ModelProvider.max_tokens` | LLM executors |
| `temperature` | `ModelProvider.temperature` | LLM executors |
| `top_p` | `ModelProvider.top_p` | LLM executors |
| `timeout` | `ModelProvider.timeout` | All executors |
| `extra_config` | `ModelProvider.extra_config` | Executor-specific |

Sources: Based on system architecture diagrams and [backend/apps/models/models.py:10-86]()

---

## Mock Providers for Development

The system includes three mock provider configurations created by the `0004_create_mock_providers` migration. These providers enable development and testing without external API dependencies or costs.

### Mock Provider Database Records

```mermaid
graph TB
    Migration["Migration:<br/>0004_create_mock_providers.py<br/>create_mock_providers()"]
    
    Migration --> MockLLM["ModelProvider:<br/>name='Mock LLM API'<br/>provider_type='llm'<br/>executor_class='core.ai_client.mock_llm_client.MockLLMClient'<br/>priority=100"]
    
    Migration --> MockT2I["ModelProvider:<br/>name='Mock Text2Image API'<br/>provider_type='text2image'<br/>executor_class='core.ai_client.mock_text2image_client.MockText2ImageClient'<br/>priority=100"]
    
    Migration --> MockI2V["ModelProvider:<br/>name='Mock Image2Video API'<br/>provider_type='image2video'<br/>executor_class='core.ai_client.mock_image2video_client.MockImage2VideoClient'<br/>priority=100"]
    
    MockLLM --> Stages1["Used by stages:<br/>rewrite<br/>storyboard<br/>camera_movement"]
    
    MockT2I --> Stages2["Used by stage:<br/>image_generation"]
    
    MockI2V --> Stages3["Used by stage:<br/>video_generation"]
```

**Mock Provider Creation from Migration**

### Mock LLM Provider

**Configuration:**
- **Name**: "Mock LLM API"
- **Provider Type**: `llm`
- **Executor Class**: `core.ai_client.mock_llm_client.MockLLMClient`
- **API URL**: `http://localhost:8010/api/mock/llm/`
- **Model Name**: `mock-llm-v1`
- **Priority**: 100 (high priority for easy testing)
- **Rate Limits**: 1000 RPM, 100000 RPD
- **Extra Config**: `{"description": "Mock LLM API，用于测试文案改写、分镜生成、运镜生成", "is_mock": true}`

The Mock LLM client returns predefined responses for rewrite, storyboard, and camera movement stages without calling external APIs.

### Mock Text2Image Provider

**Configuration:**
- **Name**: "Mock Text2Image API"
- **Provider Type**: `text2image`
- **Executor Class**: `core.ai_client.mock_text2image_client.MockText2ImageClient`
- **API URL**: `http://localhost:8010/api/mock`
- **Model Name**: `mock-text2image-v1`
- **Priority**: 100
- **Extra Config**: `{"description": "Mock 文生图 API，返回占位图片用于测试", "is_mock": true, "default_ratio": "1:1", "default_resolution": "2k"}`

Returns placeholder image URLs from `picsum.photos` service.

### Mock Image2Video Provider

**Configuration:**
- **Name**: "Mock Image2Video API"
- **Provider Type**: `image2video`
- **Executor Class**: `core.ai_client.mock_image2video_client.MockImage2VideoClient`
- **API URL**: `http://localhost:8010/api/mock`
- **Model Name**: `mock-image2video-v1`
- **Priority**: 100
- **Extra Config**: `{"description": "Mock 图生视频 API，返回示例视频用于测试", "is_mock": true, "default_duration": 3.0, "default_fps": 24}`

Returns sample video URLs from public video hosting services.

### Migration Implementation

The migration uses the `RunPython` operation with forward (`create_mock_providers`) and reverse (`remove_mock_providers`) functions:

**Forward Migration:**
- Uses `get_or_create()` to avoid duplicates on repeated runs
- Prints confirmation messages for each created provider
- Sets `is_active=True` to make providers immediately available

**Reverse Migration:**
- Deletes all three mock providers by name
- Reports count of deleted records

Sources: [backend/apps/models/migrations/0004_create_mock_providers.py:7-96](), [backend/apps/models/migrations/0004_create_mock_providers.py:99-113]()

---

## Database Schema and Indexing

The `ModelProvider` model uses strategic database indexing to optimize query performance during model selection.

### Table Structure

**Table Name**: `model_providers`

**Ordering**: `-priority, -created_at` (highest priority first, then newest)

### Indexes

The model defines a composite index on the most common query pattern:

```python
models.Index(fields=['provider_type', 'is_active', '-priority'])
```

This index optimizes the system default provider query:
```python
ModelProvider.objects.filter(
    provider_type='llm',
    is_active=True
).order_by('-priority')
```

The index allows the database to efficiently:
1. Filter by `provider_type` (exact match)
2. Filter by `is_active` (boolean)
3. Sort by `priority` in descending order

Without this index, querying for active providers of a specific type would require a full table scan followed by sorting.

### Related Model: ModelUsageLog

The `ModelUsageLog` model tracks all AI API calls for analytics and cost tracking:

**Table Name**: `model_usage_logs`

**Key Fields**:
- `model_provider` (ForeignKey): Links to the provider used
- `request_data`, `response_data` (JSONField): Full API request/response
- `tokens_used`, `latency_ms` (IntegerField): Performance metrics
- `status`, `error_message`: Success/failure tracking
- `project_id`, `stage_type`: Context linking

**Indexes**:
1. `['model_provider', '-created_at']` - Query logs for a specific provider
2. `['project_id', 'stage_type']` - Query logs for a project/stage combination

The `on_delete=models.CASCADE` ensures that deleting a provider removes all its usage logs.

Sources: [backend/apps/models/models.py:76-86](), [backend/apps/models/models.py:128-169]()

---

## Integration with Prompt Templates

The model provider system integrates tightly with the prompt template system. Each `PromptTemplate` can optionally specify a `model_provider` foreign key, establishing the Tier 2 default in the configuration hierarchy.

### Template-Provider Relationship

When a prompt template set is created (e.g., in migration `0005_create_mock_prompt_templates`), each template for a specific stage type can reference a recommended provider:

```python
PromptTemplate.objects.create(
    template_set=template_set,
    stage_type='rewrite',
    model_provider=mock_llm,  # ForeignKey reference
    template_content='...',
    variables={...}
)
```

This allows template authors to specify which AI service works best with their prompt engineering approach. For example:
- A template optimized for GPT-4's instruction following can reference an OpenAI provider
- A template designed for Claude's long context can reference a Claude provider
- Development templates reference mock providers for testing

The migration example shows all five stage templates referencing appropriate mock providers, ensuring the complete development workflow functions without external dependencies.

Sources: [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:55-194]()

---

## Summary

The Model Provider System implements a flexible, extensible architecture for managing AI service integrations:

1. **Database Abstraction**: The `ModelProvider` model stores all configuration needed to connect to any AI service
2. **Dependency Inversion**: The `executor_class` field enables dynamic loading of concrete implementations without coupling to specific services
3. **Three-Tier Hierarchy**: Project → Template → System defaults provide flexibility while ensuring stages can always execute
4. **Type Safety**: Provider types (`llm`, `text2image`, `image2video`) map to specific executor base classes
5. **Development Support**: Mock providers with high priority enable testing without external API costs
6. **Performance Optimization**: Strategic database indexing on `provider_type`, `is_active`, and `priority` fields
7. **Usage Tracking**: The `ModelUsageLog` model enables cost analysis and performance monitoring

This architecture allows developers to add new AI services by creating a `ModelProvider` record and implementing an executor class, without modifying any stage processor code.

---

# Page: Prompt Template System

# Prompt Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/content/processors/llm_stage.py
- backend/apps/prompts/models.py

</details>



## Purpose and Scope

The Prompt Template System provides a flexible, configurable mechanism for managing AI prompts used throughout the five-stage video generation pipeline. This system separates prompt engineering from application code, allowing prompts to be modified through the database without code changes. Templates use Jinja2 syntax and support variable injection from multiple sources with defined priority rules.

For information about how templates integrate with model providers, see [Model Provider System](#6.1). For details on how templates are used during stage processing, see [LLM Stage Processor](#5.1).

---

## Template Data Models

The system consists of three core models that work together to provide flexible prompt management.

### PromptTemplateSet

The `PromptTemplateSet` model [backend/apps/prompts/models.py:13-51]() organizes templates into collections. Each set contains templates for the five pipeline stages and can be assigned to projects.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | UUID | Primary key |
| `name` | CharField | Display name |
| `description` | TextField | Documentation |
| `is_active` | Boolean | Enable/disable set |
| `is_default` | Boolean | System default set (only one) |
| `created_by` | ForeignKey | Creator (User) |

The model enforces that only one default set exists [backend/apps/prompts/models.py:47-51]() - when a set is marked default, all other sets are unmarked.

### PromptTemplate

The `PromptTemplate` model [backend/apps/prompts/models.py:54-114]() stores individual stage templates with Jinja2 content.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | UUID | Primary key |
| `template_set` | ForeignKey | Parent PromptTemplateSet |
| `stage_type` | CharField | Stage identifier (choices) |
| `template_content` | TextField | Jinja2 template string |
| `variables` | JSONField | Variable schema (documentation) |
| `model_provider` | ForeignKey | Default ModelProvider (optional) |
| `version` | Integer | Version tracking |
| `is_active` | Boolean | Enable/disable template |

Valid `stage_type` choices [backend/apps/prompts/models.py:61-67]():
- `'rewrite'` - Script rewriting
- `'storyboard'` - Scene storyboard generation
- `'image_generation'` - Text-to-image prompts
- `'camera_movement'` - Camera parameter generation
- `'video_generation'` - Image-to-video prompts

The `unique_together` constraint [backend/apps/prompts/models.py:108]() ensures each template set has exactly one template per stage type.

### GlobalVariable

The `GlobalVariable` model [backend/apps/prompts/models.py:117-231]() provides reusable variables accessible across all templates.

| Field | Type | Purpose |
|-------|------|---------|
| `key` | CharField | Variable name (indexed) |
| `value` | TextField | Raw string value |
| `variable_type` | CharField | Type hint (string/number/boolean/json) |
| `scope` | CharField | Visibility (system/user) |
| `group` | CharField | Organizational grouping |
| `is_active` | Boolean | Enable/disable variable |
| `created_by` | ForeignKey | Creator (User) |

**Scopes:**
- `'system'` - Visible to all users (e.g., platform guidelines)
- `'user'` - Visible only to creator (e.g., personal preferences)

**Sources:** [backend/apps/prompts/models.py:1-231]()

---

## Template Organization Diagram

```mermaid
erDiagram
    PromptTemplateSet ||--o{ PromptTemplate : "contains"
    PromptTemplate }o--|| ModelProvider : "optional default"
    User ||--o{ PromptTemplateSet : "creates"
    User ||--o{ GlobalVariable : "creates"
    Project }o--|| PromptTemplateSet : "uses"
    
    PromptTemplateSet {
        uuid id PK
        string name
        bool is_default
        bool is_active
        uuid created_by FK
    }
    
    PromptTemplate {
        uuid id PK
        uuid template_set FK
        string stage_type
        text template_content
        json variables
        uuid model_provider FK
        int version
        bool is_active
    }
    
    GlobalVariable {
        uuid id PK
        string key
        text value
        string variable_type
        string scope
        string group
        uuid created_by FK
        bool is_active
    }
```

**Sources:** [backend/apps/prompts/models.py:13-231]()

---

## Variable System

### Variable Types and Conversion

The `GlobalVariable` model supports four data types with automatic type conversion [backend/apps/prompts/models.py:180-206]():

| Type | Conversion Logic | Example |
|------|------------------|---------|
| `'string'` | Direct value | `"Hello World"` |
| `'number'` | Parse as int or float | `42`, `3.14` |
| `'boolean'` | Parse truthy values | `"true"`, `"1"`, `"yes"`, `"on"` |
| `'json'` | Parse JSON string | `{"key": "value"}` |

The `get_typed_value()` method [backend/apps/prompts/models.py:180-206]() handles conversion when variables are retrieved.

### Variable Retrieval

The class method `get_variables_for_user()` [backend/apps/prompts/models.py:208-231]() retrieves all accessible variables for a user:

```python
variables = GlobalVariable.get_variables_for_user(
    user=user,
    include_system=True  # Include system-level variables
)
# Returns: {key: typed_value, ...}
```

Query logic [backend/apps/prompts/models.py:222-229]():
- User's own variables with `scope='user'`
- System-level variables with `scope='system'` (if `include_system=True`)
- Only active variables (`is_active=True`)

**Sources:** [backend/apps/prompts/models.py:117-231]()

---

## Template Rendering Process

### Variable Priority System

The `_build_prompt()` method [backend/apps/content/processors/llm_stage.py:336-370]() merges variables from three sources with explicit priority:

```mermaid
graph LR
    GV["GlobalVariable<br/>(Lowest Priority)"]
    PD["Project Data<br/>(Medium Priority)"]
    ID["Stage Input Data<br/>(Highest Priority)"]
    
    GV --> Merge["Variable Merge<br/>_build_prompt()"]
    PD --> Merge
    ID --> Merge
    
    Merge --> TV["template_vars dict"]
    TV --> Jinja["Jinja2 Template<br/>Engine"]
    TC["template_content"] --> Jinja
    Jinja --> RP["Rendered Prompt<br/>String"]
    
    style RP fill:#f9f9f9
```

**Priority Rules** [backend/apps/content/processors/llm_stage.py:352-360]():
1. **Highest**: `input_data` - Stage-specific input from previous stage
2. **Medium**: `project` - Project metadata (`name`, `description`, `original_topic`)
3. **Lowest**: `global_vars` - GlobalVariable instances

If a variable exists in multiple sources, the higher priority source wins.

**Sources:** [backend/apps/content/processors/llm_stage.py:336-370]()

### Jinja2 Rendering

The rendering process [backend/apps/content/processors/llm_stage.py:336-370]():

1. **Retrieve Global Variables** [backend/apps/content/processors/llm_stage.py:349]():
   ```python
   global_vars = self._get_global_variables(project)
   ```

2. **Merge Variables** [backend/apps/content/processors/llm_stage.py:352-360]():
   ```python
   template_vars = {
       **global_vars,              # Lowest priority
       'project': {
           'name': project.name,
           'description': project.description,
           'original_topic': project.original_topic,
       },                          # Medium priority
       **input_data                # Highest priority
   }
   ```

3. **Render Template** [backend/apps/content/processors/llm_stage.py:363-364]():
   ```python
   jinja_template = Template(template.template_content)
   rendered_prompt = jinja_template.render(**template_vars)
   ```

4. **Error Handling** [backend/apps/content/processors/llm_stage.py:368-370]():
   - Catches `TemplateError` for malformed templates
   - Raises `ValueError` with descriptive message

**Sources:** [backend/apps/content/processors/llm_stage.py:336-370]()

---

## Runtime Template Selection

### Selection Hierarchy

When a stage processor needs a template, it follows a three-tier fallback hierarchy:

```mermaid
flowchart TD
    Start["Stage Processor<br/>Needs Template"] --> GetTemplate["_get_prompt_template(project)"]
    
    GetTemplate --> CheckProject{"Project has<br/>prompt_template_set?"}
    CheckProject -->|Yes| UseProject["Use Project's<br/>TemplateSet"]
    CheckProject -->|No| CheckDefault{"System has<br/>default TemplateSet?"}
    
    CheckDefault -->|Yes| UseDefault["Use Default<br/>TemplateSet<br/>(is_default=True)"]
    CheckDefault -->|No| ReturnNone["Return None<br/>(Error)"]
    
    UseProject --> QueryTemplate["Query PromptTemplate<br/>template_set + stage_type + is_active"]
    UseDefault --> QueryTemplate
    
    QueryTemplate --> Preload["select_related('model_provider')"]
    Preload --> Return["Return PromptTemplate"]
    
    style ReturnNone fill:#ffe1e1
    style Return fill:#f9f9f9
```

**Implementation** [backend/apps/content/processors/llm_stage.py:282-302]():

1. **Project-Level Template Set** [backend/apps/content/processors/llm_stage.py:285]():
   ```python
   template_set = getattr(project, 'prompt_template_set', None)
   ```

2. **Fallback to Default** [backend/apps/content/processors/llm_stage.py:287-290]():
   ```python
   if not template_set:
       template_set = PromptTemplateSet.objects.filter(is_default=True).first()
   ```

3. **Query Template** [backend/apps/content/processors/llm_stage.py:296-300]():
   ```python
   template = PromptTemplate.objects.select_related('model_provider').filter(
       template_set=template_set,
       stage_type=self.stage_type,
       is_active=True
   ).first()
   ```

The `select_related('model_provider')` optimization [backend/apps/content/processors/llm_stage.py:296]() preloads the associated `ModelProvider` to avoid N+1 queries.

**Sources:** [backend/apps/content/processors/llm_stage.py:282-302]()

---

## Integration with Model Providers

### Default Provider Association

Each `PromptTemplate` can specify a default `model_provider` [backend/apps/prompts/models.py:80-88](). This provides a fallback when no project-level model configuration exists.

**Provider Selection Logic** [backend/apps/content/processors/llm_stage.py:372-410]():

```mermaid
flowchart TD
    Start["_get_ai_client(project)"] --> CheckConfig{"Project has<br/>model_config?"}
    
    CheckConfig -->|Yes| GetStageProviders["Get Stage-Specific<br/>Providers List<br/>(e.g., rewrite_providers)"]
    GetStageProviders --> CheckList{"Providers<br/>list empty?"}
    CheckList -->|No| UseFirst["Use First Provider<br/>(TODO: Load Balance)"]
    CheckList -->|Yes| CheckTemplate
    
    CheckConfig -->|No| CheckTemplate{"Template has<br/>model_provider?"}
    CheckTemplate -->|Yes| UseTemplate["Use Template's<br/>model_provider"]
    CheckTemplate -->|No| GetDefault["Query System<br/>Default Provider<br/>(provider_type='llm')"]
    
    UseFirst --> CreateClient["create_ai_client(provider)"]
    UseTemplate --> CreateClient
    GetDefault --> CreateClient
    
    CreateClient --> Return["Return AI Client"]
    
    style Return fill:#f9f9f9
```

**Stage-to-Provider Mapping** [backend/apps/content/processors/llm_stage.py:383-387]():

| Stage Type | Model Config Field |
|------------|-------------------|
| `'rewrite'` | `rewrite_providers` |
| `'storyboard'` | `storyboard_providers` |
| `'camera_movement'` | `camera_providers` |

**Template Fallback** [backend/apps/content/processors/llm_stage.py:399-403]():
```python
if not provider:
    template = self._get_prompt_template(project)
    if template and template.model_provider:
        provider = template.model_provider
```

The `model_provider` field is already preloaded via `select_related()`, so accessing it doesn't trigger additional queries.

**Sources:** [backend/apps/content/processors/llm_stage.py:372-422](), [backend/apps/prompts/models.py:80-88]()

---

## Template Usage Flow

This diagram shows the complete flow from stage execution to AI API call:

```mermaid
sequenceDiagram
    participant SP as "StageProcessor<br/>(LLMStageProcessor)"
    participant PT as "_get_prompt_template()"
    participant BP as "_build_prompt()"
    participant GV as "GlobalVariable.get_variables_for_user()"
    participant J2 as "Jinja2 Template"
    participant AC as "_get_ai_client()"
    participant AI as "AI Client<br/>(OpenAI/Claude/Mock)"
    
    SP->>PT: Get template for stage_type
    PT->>PT: Check project.prompt_template_set
    PT->>PT: Fallback to default TemplateSet
    PT-->>SP: Return PromptTemplate
    
    SP->>BP: Build prompt with input_data
    BP->>GV: Get global variables for user
    GV-->>BP: Return {key: typed_value}
    BP->>BP: Merge variables (priority order)
    BP->>J2: Render template_content
    J2-->>BP: Return rendered_prompt string
    BP-->>SP: Return final prompt
    
    SP->>AC: Get AI client
    AC->>AC: Check project.model_config
    AC->>AC: Fallback to template.model_provider
    AC->>AC: Fallback to system default
    AC-->>SP: Return AI Client instance
    
    SP->>AI: generate_stream(prompt, system_prompt)
    AI-->>SP: Yield token chunks
```

**Sources:** [backend/apps/content/processors/llm_stage.py:84-219](), [backend/apps/content/processors/llm_stage.py:336-370](), [backend/apps/content/processors/llm_stage.py:372-422]()

---

## Example Template Usage

### Database Records

A typical template configuration in the database:

**PromptTemplateSet:**
```
id: "abc-123-def-456"
name: "Default Video Generation Templates"
is_default: true
is_active: true
```

**PromptTemplate (Rewrite Stage):**
```
template_set_id: "abc-123-def-456"
stage_type: "rewrite"
template_content: """
你是一位专业的视频脚本编辑。请根据以下原始素材改写成适合短视频的脚本。

要求:
- 时长控制在 {{ video_length | default(60) }} 秒
- 风格: {{ content_style | default('engaging') }}
- 目标受众: {{ target_audience | default('general') }}

原始内容:
{{ raw_text }}

请生成改写后的脚本。
"""
variables: {
    "video_length": "int",
    "content_style": "string", 
    "target_audience": "string",
    "raw_text": "string"
}
model_provider_id: "gpt-4-provider-id"
is_active: true
```

**GlobalVariable (System Scope):**
```
key: "content_style"
value: "storytelling"
variable_type: "string"
scope: "system"
is_active: true
```

**GlobalVariable (User Scope):**
```
key: "video_length"
value: "90"
variable_type: "number"
scope: "user"
created_by: user_id
is_active: true
```

### Rendered Output

When `_build_prompt()` runs with:
- Project: `{name: "My Project", original_topic: "AI in healthcare"}`
- Input data: `{raw_text: "AI is transforming medicine..."}`

The merged variables become:
```python
{
    'content_style': 'storytelling',      # From system GlobalVariable
    'video_length': 90,                    # From user GlobalVariable (typed as number)
    'target_audience': 'general',         # From template default
    'project': {
        'name': 'My Project',
        'original_topic': 'AI in healthcare'
    },
    'raw_text': 'AI is transforming medicine...'  # From input_data (highest priority)
}
```

The Jinja2 engine renders the template, resulting in a prompt ready for the AI client.

**Sources:** [backend/apps/prompts/models.py:1-231](), [backend/apps/content/processors/llm_stage.py:336-370]()

---

## Database Schema

The database tables and their relationships:

| Table | Foreign Keys | Unique Constraints |
|-------|-------------|-------------------|
| `prompt_template_sets` | `created_by` → `users.id` | None |
| `prompt_templates` | `template_set` → `prompt_template_sets.id`<br/>`model_provider` → `model_providers.id` | (`template_set`, `stage_type`) |
| `global_variables` | `created_by` → `users.id` | (`key`, `created_by`, `scope`) |

**Indexes:**

`prompt_template_sets` [backend/apps/prompts/models.py:40-42]():
- `(is_active, is_default)`

`prompt_templates` [backend/apps/prompts/models.py:109-111]():
- `(template_set, stage_type, is_active)`

`global_variables` [backend/apps/prompts/models.py:171-175]():
- `(scope, is_active)`
- `(created_by, is_active)`
- `(group, is_active)`

**Sources:** [backend/apps/prompts/models.py:36-43](), [backend/apps/prompts/models.py:104-111](), [backend/apps/prompts/models.py:165-175]()

---

## Template Validation

The `validate()` method [backend/apps/content/processors/llm_stage.py:47-82]() checks template availability before stage execution:

**Validation Steps:**
1. **Project Exists** [backend/apps/content/processors/llm_stage.py:56]()
2. **Template Exists** [backend/apps/content/processors/llm_stage.py:59-62]()
   - If missing, logs error and returns `False`
3. **Input Data Ready** [backend/apps/content/processors/llm_stage.py:65-74]()
   - For `stage_type='rewrite'`, input is optional (uses `project.original_topic`)
   - For other stages, requires `stage.input_data` from previous stage

**Error Handling:**
- `Project.DoesNotExist` → Log error, return `False`
- Missing template → Log error, return `False`
- Missing input data (non-rewrite) → Log warning, return `False`
- Any exception → Log error with traceback, return `False`

**Sources:** [backend/apps/content/processors/llm_stage.py:47-82]()

---

## Summary

The Prompt Template System provides:

1. **Separation of Concerns**: Prompts live in database, not code
2. **Flexibility**: Templates use Jinja2 for dynamic content
3. **Reusability**: GlobalVariable provides shared content across templates
4. **Priority System**: Clear variable precedence (input > project > global)
5. **Model Integration**: Templates can specify default AI providers
6. **Extensibility**: New stages, variables, and templates added without code changes

**Key Classes:**
- `PromptTemplateSet` - Organizes template collections
- `PromptTemplate` - Stores Jinja2 templates with metadata
- `GlobalVariable` - Provides reusable variables
- `LLMStageProcessor._build_prompt()` - Renders templates at runtime
- `LLMStageProcessor._get_prompt_template()` - Selects appropriate template

**Sources:** [backend/apps/prompts/models.py:1-231](), [backend/apps/content/processors/llm_stage.py:1-547]()

---

# Page: Mock API System

# Mock API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/MOCK_API_GUIDE.md
- backend/apps/models/migrations/0004_create_mock_providers.py
- backend/apps/models/models.py
- backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py
- backend/core/ai_client/mock_image2video_client.py
- backend/core/ai_client/mock_llm_client.py
- backend/core/ai_client/mock_text2image_client.py

</details>



## Purpose and Scope

This document describes the Mock API infrastructure used in the AI Story platform for development and testing. The Mock API system provides simulated AI service responses without requiring API keys or incurring costs from external providers. It enables rapid workflow validation, frontend development, automated testing, and demonstrations.

For the technical implementation details of individual mock clients (MockLLMClient, MockText2ImageClient, MockImage2VideoClient), see [Mock Client Implementations](#6.4). For information about how model providers are selected and configured in general, see [Model Provider System](#6.1).

---

## System Overview

The Mock API system consists of three main components:

| Component | Purpose | Provider Type |
|-----------|---------|---------------|
| **Mock LLM Client** | Text generation for rewrite, storyboard, and camera_movement stages | `llm` |
| **Mock Text2Image Client** | Placeholder image generation for image_generation stage | `text2image` |
| **Mock Image2Video Client** | Sample video generation for video_generation stage | `image2video` |

All mock clients return pre-defined responses that mimic the structure of real AI service responses, ensuring compatibility with the pipeline stage processors. The system includes database migrations that automatically configure mock providers, prompt templates, and HTTP endpoints for external integration.

**Sources:** [backend/MOCK_API_GUIDE.md:1-10]()

---

## Architecture

### Mock System Integration

```mermaid
graph TB
    subgraph "Database Layer"
        Migration1["0004_create_mock_providers.py<br/>Migration"]
        Migration2["0005_create_mock_prompt_templates.py<br/>Migration"]
        
        ModelProvider["ModelProvider<br/>Table"]
        PromptTemplateSet["PromptTemplateSet<br/>Table"]
        PromptTemplate["PromptTemplate<br/>Table"]
    end
    
    subgraph "Mock Provider Records"
        MockLLM["Mock LLM API<br/>executor_class:<br/>mock_llm_client.MockLLMClient"]
        MockT2I["Mock Text2Image API<br/>executor_class:<br/>mock_text2image_client.MockText2ImageClient"]
        MockI2V["Mock Image2Video API<br/>executor_class:<br/>mock_image2video_client.MockImage2VideoClient"]
    end
    
    subgraph "Mock Client Classes"
        MockLLMClient["MockLLMClient<br/>core/ai_client/mock_llm_client.py"]
        MockText2ImageClient["MockText2ImageClient<br/>core/ai_client/mock_text2image_client.py"]
        MockImage2VideoClient["MockImage2VideoClient<br/>core/ai_client/mock_image2video_client.py"]
    end
    
    subgraph "HTTP Endpoints"
        MockAPIView["MockAPIView<br/>apps/models/views.py"]
        URLConf["URL Routes<br/>/api/mock/*"]
    end
    
    subgraph "Stage Processors"
        LLMStage["LLMStageProcessor"]
        T2IStage["Text2ImageStageProcessor"]
        I2VStage["Image2VideoStageProcessor"]
    end
    
    Migration1 --> ModelProvider
    Migration2 --> PromptTemplateSet
    Migration2 --> PromptTemplate
    
    ModelProvider --> MockLLM
    ModelProvider --> MockT2I
    ModelProvider --> MockI2V
    
    MockLLM -.->|executor_class path| MockLLMClient
    MockT2I -.->|executor_class path| MockText2ImageClient
    MockI2V -.->|executor_class path| MockImage2VideoClient
    
    LLMStage -->|create_ai_client| MockLLMClient
    T2IStage -->|create_ai_client| MockText2ImageClient
    I2VStage -->|create_ai_client| MockImage2VideoClient
    
    MockAPIView -->|instantiates| MockLLMClient
    MockAPIView -->|instantiates| MockText2ImageClient
    MockAPIView -->|instantiates| MockImage2VideoClient
    URLConf --> MockAPIView
```

**Diagram: Mock API System Architecture**

The mock system integrates into the platform through three layers:

1. **Database Configuration**: Migrations create `ModelProvider` records with `executor_class` paths pointing to mock client implementations
2. **Client Instantiation**: Stage processors use `create_ai_client()` factory to load mock clients when configured
3. **HTTP Interface**: Django views provide REST endpoints that directly instantiate and invoke mock clients

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:1-125](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:1-231](), [backend/core/ai_client/mock_llm_client.py:1-10](), [backend/core/ai_client/mock_text2image_client.py:1-10](), [backend/core/ai_client/mock_image2video_client.py:1-10]()

---

## Database Setup

### Migration 0004: Mock Provider Creation

The migration [backend/apps/models/migrations/0004_create_mock_providers.py:7-124]() creates three `ModelProvider` records in the database:

| Field | Mock LLM API | Mock Text2Image API | Mock Image2Video API |
|-------|--------------|---------------------|----------------------|
| `name` | "Mock LLM API" | "Mock Text2Image API" | "Mock Image2Video API" |
| `provider_type` | "llm" | "text2image" | "image2video" |
| `executor_class` | `core.ai_client.mock_llm_client.MockLLMClient` | `core.ai_client.mock_text2image_client.MockText2ImageClient` | `core.ai_client.mock_image2video_client.MockImage2VideoClient` |
| `api_url` | `http://localhost:8010/api/mock/llm/` | `http://localhost:8010/api/mock` | `http://localhost:8010/api/mock` |
| `api_key` | "mock-api-key-not-required" | "mock-api-key-not-required" | "mock-api-key-not-required" |
| `model_name` | "mock-llm-v1" | "mock-text2image-v1" | "mock-image2video-v1" |
| `priority` | 100 | 100 | 100 |
| `is_active` | True | True | True |
| `extra_config` | `{"description": "...", "is_mock": True}` | `{"is_mock": True, "default_ratio": "1:1", ...}` | `{"is_mock": True, "default_duration": 3.0, ...}` |

The `extra_config` field includes `"is_mock": True` to identify these as mock providers for filtering purposes.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:14-92]()

### Migration 0005: Mock Prompt Templates

The migration [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:7-203]() creates a `PromptTemplateSet` named "Mock API 测试模板集" with five `PromptTemplate` records:

```mermaid
graph LR
    TemplateSet["PromptTemplateSet<br/>Mock API 测试模板集"]
    
    T1["PromptTemplate<br/>stage_type: rewrite<br/>model_provider: Mock LLM"]
    T2["PromptTemplate<br/>stage_type: storyboard<br/>model_provider: Mock LLM"]
    T3["PromptTemplate<br/>stage_type: image_generation<br/>model_provider: Mock Text2Image"]
    T4["PromptTemplate<br/>stage_type: camera_movement<br/>model_provider: Mock LLM"]
    T5["PromptTemplate<br/>stage_type: video_generation<br/>model_provider: Mock Image2Video"]
    
    TemplateSet --> T1
    TemplateSet --> T2
    TemplateSet --> T3
    TemplateSet --> T4
    TemplateSet --> T5
```

**Diagram: Mock Prompt Template Structure**

Each template contains simplified prompt content designed for quick testing. For example, the storyboard template [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:76-104]() requests JSON output with scene descriptions, which the `MockLLMClient` recognizes and responds to appropriately.

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:36-195]()

---

## Configuration Access

### Provider Configuration in ModelProvider

The three mock providers are standard `ModelProvider` instances with the following key characteristics:

- **High Priority**: `priority=100` [backend/apps/models/migrations/0004_create_mock_providers.py:29]() ensures they appear first in provider lists in Django Admin
- **Active Status**: `is_active=True` allows immediate use without additional configuration
- **Mock Identifier**: `extra_config['is_mock']=True` enables programmatic filtering
- **Executor Class Path**: Points to concrete mock client implementations in [backend/core/ai_client/]()

The `executor_class` field follows the Dependency Inversion Principle: it stores a string path that is dynamically loaded by the `create_ai_client()` factory function, decoupling provider configuration from client implementation.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:14-92](), [backend/apps/models/models.py:43-49]()

---

## Usage Methods

### Method 1: Django Admin Configuration

```mermaid
sequenceDiagram
    participant Admin as "Django Admin User"
    participant Browser as "Web Browser"
    participant DjangoAdmin as "Django Admin Site"
    participant DB as "SQLite Database"
    
    Admin->>Browser: Navigate to /admin
    Browser->>DjangoAdmin: GET /admin/models/modelprovider/
    DjangoAdmin->>DB: Query ModelProvider.objects.all()
    DB-->>DjangoAdmin: Return providers including Mock APIs
    DjangoAdmin-->>Browser: Display provider list
    
    Admin->>Browser: Create Project
    Browser->>DjangoAdmin: POST /admin/projects/project/add/
    Admin->>Browser: Select "Mock API 测试模板集"
    Admin->>Browser: Configure model_config with Mock providers
    Browser->>DjangoAdmin: Save project
    DjangoAdmin->>DB: INSERT INTO projects
    DB-->>DjangoAdmin: Project created
    
    Admin->>Browser: Execute stage
    Browser->>DjangoAdmin: POST /api/v1/projects/{id}/execute_stage
    Note over DjangoAdmin: Stage processor uses<br/>create_ai_client() to<br/>instantiate MockLLMClient
```

**Diagram: Django Admin Usage Flow**

Steps:
1. Access Django Admin at `http://localhost:8000/admin`
2. Navigate to "模型管理" → "模型提供商" to view mock providers
3. Navigate to "提示词管理" → "提示词集" to view "Mock API 测试模板集"
4. Create a new project in "项目管理" → "项目"
5. Select the mock template set as `prompt_template_set`
6. Configure `model_config` to assign mock providers to each stage
7. Execute stages normally through the admin interface

**Sources:** [backend/MOCK_API_GUIDE.md:60-81]()

### Method 2: REST API Usage

Projects can be configured to use mock providers via the REST API:

```python
# Create project with mock template set
POST /api/v1/projects/
{
    "name": "Mock API Test Project",
    "original_content": "Story content...",
    "prompt_template_set": "<UUID of Mock API 测试模板集>"
}

# Configure mock providers for each stage
POST /api/v1/projects/{project_id}/configure_models/
{
    "rewrite": ["<UUID of Mock LLM API>"],
    "storyboard": ["<UUID of Mock LLM API>"],
    "image_generation": ["<UUID of Mock Text2Image API>"],
    "camera_movement": ["<UUID of Mock LLM API>"],
    "video_generation": ["<UUID of Mock Image2Video API>"]
}

# Execute stage (uses mock client automatically)
POST /api/v1/projects/{project_id}/execute_stage
{
    "stage_type": "rewrite"
}
```

The `configure_models` endpoint stores provider UUIDs in `project.model_config`, which the stage processors read when instantiating AI clients.

**Sources:** [backend/MOCK_API_GUIDE.md:84-110]()

### Method 3: Direct Python Usage

Mock clients can be instantiated directly in Python code:

```python
from core.ai_client.mock_llm_client import MockLLMClient
from core.ai_client.mock_text2image_client import MockText2ImageClient
from core.ai_client.mock_image2video_client import MockImage2VideoClient

# Instantiate mock LLM client
llm_client = MockLLMClient(
    api_url="http://localhost:8000/api/mock",
    api_key="mock-key",
    model_name="mock-llm-v1"
)

# Generate text
response = await llm_client.generate(
    prompt="Please rewrite the following content: ...",
    max_tokens=500
)

# Stream text
for chunk in llm_client.generate_stream(prompt="..."):
    if chunk['type'] == 'token':
        print(chunk['content'], end='', flush=True)
```

This method is useful for unit tests and scripts that need to bypass the full pipeline infrastructure.

**Sources:** [backend/MOCK_API_GUIDE.md:113-157]()

### Method 4: HTTP Endpoints

The platform provides HTTP endpoints that expose mock functionality as REST APIs:

| Endpoint | Method | Purpose | Request Body |
|----------|--------|---------|--------------|
| `/api/mock/` | GET | List available mock services | N/A |
| `/api/mock/llm/` | POST | Mock LLM generation | `{"prompt": "...", "stream": false}` |
| `/api/mock/llm/` | POST | Mock LLM streaming (SSE) | `{"prompt": "...", "stream": true}` |
| `/api/mock/text2image/` | POST | Mock image generation | `{"prompt": "...", "sample_count": 1}` |
| `/api/mock/image2video/` | POST | Mock video generation | `{"image_url": "...", "duration": 3.0}` |

Example HTTP requests:

```bash
# Non-streaming LLM
curl -X POST http://localhost:8000/api/mock/llm/ \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Please rewrite the following story"}'

# Streaming LLM (SSE)
curl -N http://localhost:8000/api/mock/llm/ \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"prompt": "Please rewrite...", "stream": true}'

# Image generation
curl -X POST http://localhost:8000/api/mock/text2image/ \
  -H "Content-Type: application/json" \
  -d '{"prompt": "A beautiful sunset", "sample_count": 2}'

# Video generation
curl -X POST http://localhost:8000/api/mock/image2video/ \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://picsum.photos/1024/1024"}'
```

The streaming endpoint uses Server-Sent Events (SSE) and is compatible with OpenAI's streaming response format [backend/MOCK_API_GUIDE.md:188-193]().

**Sources:** [backend/MOCK_API_GUIDE.md:159-198]()

---

## HTTP Endpoint Implementation

```mermaid
graph TB
    subgraph "URL Configuration"
        URLPatterns["urls.py<br/>Mock API URL patterns"]
    end
    
    subgraph "MockAPIView"
        GetMethod["get()<br/>List available endpoints"]
        PostLLM["post_llm()<br/>Handle LLM requests"]
        PostT2I["post_text2image()<br/>Handle image requests"]
        PostI2V["post_image2video()<br/>Handle video requests"]
    end
    
    subgraph "Request Processing"
        ParseBody["Parse JSON request body"]
        CheckStream["Check stream parameter"]
        InstantiateClient["Instantiate mock client<br/>MockLLMClient/MockText2ImageClient/<br/>MockImage2VideoClient"]
        CallGenerate["Call generate() or<br/>generate_stream()"]
    end
    
    subgraph "Response Handling"
        StreamResponse["StreamingHttpResponse<br/>SSE format for streaming"]
        JsonResponse["JsonResponse<br/>For non-streaming"]
    end
    
    URLPatterns --> GetMethod
    URLPatterns --> PostLLM
    URLPatterns --> PostT2I
    URLPatterns --> PostI2V
    
    PostLLM --> ParseBody
    ParseBody --> CheckStream
    CheckStream -->|stream=true| InstantiateClient
    CheckStream -->|stream=false| InstantiateClient
    
    InstantiateClient --> CallGenerate
    CallGenerate -->|streaming| StreamResponse
    CallGenerate -->|non-streaming| JsonResponse
    
    PostT2I --> ParseBody
    PostT2I --> InstantiateClient
    PostI2V --> ParseBody
    PostI2V --> InstantiateClient
```

**Diagram: HTTP Endpoint Request Flow**

The HTTP endpoints are implemented in Django views that directly instantiate mock clients without going through the project/stage infrastructure. This provides a lightweight testing interface for frontend developers and external integrations.

Key characteristics:
- **No authentication required**: Endpoints are publicly accessible for development use
- **Direct client instantiation**: Bypasses the `create_ai_client()` factory
- **SSE support**: LLM endpoint supports both streaming and non-streaming modes
- **OpenAI compatibility**: Streaming format matches OpenAI's response structure

**Sources:** [backend/MOCK_API_GUIDE.md:159-198]()

---

## Integration with Pipeline Stages

### Stage Processor Integration

When a `Project` is configured with mock providers, the stage processors automatically use mock clients:

```mermaid
sequenceDiagram
    participant Stage as "LLMStageProcessor"
    participant Factory as "create_ai_client()"
    participant Provider as "ModelProvider"
    participant MockClient as "MockLLMClient"
    participant Response as "AIResponse"
    
    Stage->>Stage: _get_model_provider()<br/>from project.model_config
    Stage->>Provider: Query provider by UUID
    Provider-->>Stage: Return Mock LLM API provider
    
    Stage->>Factory: create_ai_client(provider)
    Factory->>Factory: Import executor_class<br/>"mock_llm_client.MockLLMClient"
    Factory->>MockClient: Instantiate with provider config
    MockClient-->>Factory: Return client instance
    Factory-->>Stage: Return mock client
    
    Stage->>MockClient: generate(prompt, max_tokens, ...)
    MockClient->>MockClient: _get_mock_response(prompt)<br/>Detect keywords in prompt
    MockClient->>MockClient: time.sleep(0.5)<br/>Simulate API delay
    MockClient-->>Stage: AIResponse(success=True, text=..., metadata=...)
    
    Stage->>Stage: Parse response
    Stage->>Stage: Update ProjectStage.output_data
```

**Diagram: Mock Client Usage in Stage Execution**

The integration is seamless because:
1. Mock clients inherit from the same base classes (`LLMClient`, `Text2ImageClient`, `Image2VideoClient`) as real clients
2. Mock responses use the same `AIResponse` structure as real responses
3. The `create_ai_client()` factory loads mock clients via the same `executor_class` mechanism
4. Stage processors treat mock clients identically to real clients

**Sources:** [backend/apps/models/models.py:10-126](), [backend/core/ai_client/mock_llm_client.py:12-119]()

---

## Mock Response Behavior

### Response Type Detection

The `MockLLMClient._get_mock_response()` method [backend/core/ai_client/mock_llm_client.py:177-197]() detects the type of request based on keywords in the prompt:

| Keywords | Response Type | Format |
|----------|---------------|---------|
| "改写", "rewrite", "润色", "优化文案" | Rewrite | Plain text story content |
| "分镜", "storyboard", "场景", "scene" | Storyboard | JSON array of scenes |
| "运镜", "camera", "镜头", "movement" | Camera movement | JSON object with movement parameters |
| None match | Default | Generic mock response text |

### Simulated Delays

Mock clients simulate realistic API latency to test timeout handling and UI responsiveness:

| Operation | Delay | Implementation |
|-----------|-------|----------------|
| LLM generation | 500ms | `time.sleep(0.5)` in [mock_llm_client.py:99]() |
| Text2Image generation | 1000ms | `time.sleep(1.0)` in [mock_text2image_client.py:52]() |
| Image2Video generation | 2000ms | `time.sleep(2.0)` in [mock_image2video_client.py:48]() |
| Streaming chunks | 50ms per chunk | `time.sleep(0.05)` in [mock_llm_client.py:155]() |

### Deterministic Outputs

Mock clients use hash-based selection to ensure reproducibility:

```python
# MockText2ImageClient
prompt_hash = hash(prompt) % len(self.MOCK_IMAGE_URLS)
base_url = self.MOCK_IMAGE_URLS[prompt_hash]
```

The same prompt always returns the same image URL, enabling consistent test results.

**Sources:** [backend/core/ai_client/mock_llm_client.py:177-197](), [backend/core/ai_client/mock_text2image_client.py:60-61](), [backend/core/ai_client/mock_image2video_client.py:56-57](), [backend/MOCK_API_GUIDE.md:232-247]()

---

## Use Cases

### Development Environment Testing

Mock APIs enable rapid iteration without external dependencies:

- **Workflow validation**: Test the five-stage pipeline end-to-end in seconds
- **No API keys required**: Developers can start immediately after cloning the repository
- **Cost savings**: Eliminate API call costs during development
- **Offline development**: Work without internet connectivity (except for placeholder images)

### Frontend Development

Frontend developers use mock APIs to build UI without backend changes:

- **Real-time updates**: Test WebSocket/SSE progress notifications
- **Error handling**: Simulate timeouts and failures
- **UI polish**: Iterate on layout and styling with instant feedback
- **Demo mode**: Present features to stakeholders without production credentials

### Automated Testing

Mock APIs are essential for CI/CD pipelines:

- **Unit tests**: Test stage processors in isolation
- **Integration tests**: Test full project workflows
- **Fast execution**: Tests run in seconds instead of minutes
- **Deterministic results**: Hash-based selection ensures reproducible test outcomes

### Demonstrations and Training

Mock APIs provide a safe environment for non-technical users:

- **Product demos**: Showcase features without risk of API quota exhaustion
- **User training**: Allow users to experiment without consequences
- **Feature preview**: Show upcoming functionality before real integrations are complete

**Sources:** [backend/MOCK_API_GUIDE.md:247-268]()

---

## Limitations and Considerations

### Not for Production Use

Mock APIs return **pre-defined data**, not real AI-generated content. The `extra_config['is_mock']=True` flag should be used to filter mock providers from production project configurations.

### External Dependencies

- **Image URLs**: Use `picsum.photos` service, requiring internet connectivity [backend/core/ai_client/mock_text2image_client.py:18-24]()
- **Video URLs**: Point to public sample videos [backend/core/ai_client/mock_image2video_client.py:18-22]()
- **Offline alternatives**: URLs can be modified to point to local files

### Fixed Performance Characteristics

Mock API delays are constant and do not reflect real-world variability:

- Real APIs have variable latency based on load, network conditions, and content complexity
- Mock delays are fixed at 500ms/1000ms/2000ms regardless of request size
- Real APIs may have rate limits and throttling that mock APIs do not simulate

### Response Format Compatibility

Mock responses must be manually updated if real API response formats change. The test suite in [backend/test_mock_api.py]() should be run after any client interface changes to ensure compatibility.

**Sources:** [backend/MOCK_API_GUIDE.md:269-284]()

---

## Validation and Testing

### Running the Test Suite

The platform includes a dedicated test script for mock APIs:

```bash
cd backend
uv run python test_mock_api.py
```

This script validates:
- Mock providers exist in the database
- Mock template set exists and contains all five templates
- Mock clients can be instantiated
- Mock clients return responses in the correct format
- Streaming functionality works correctly

### Migration Verification

Check that migrations have run successfully:

```bash
# View migration status
uv run python manage.py showmigrations models prompts

# Output should show:
# [X] 0004_create_mock_providers
# [X] 0005_create_mock_prompt_templates
```

### Provider Verification in Django Admin

Verify mock providers are configured:
1. Navigate to `/admin/models/modelprovider/`
2. Confirm three providers with "Mock" in their names
3. Check that `is_active=True` and `priority=100`
4. Verify `executor_class` paths are correct

**Sources:** [backend/MOCK_API_GUIDE.md:48-56](), [backend/MOCK_API_GUIDE.md:326-349]()

---

## File Reference

| File Path | Purpose |
|-----------|---------|
| [backend/apps/models/migrations/0004_create_mock_providers.py]() | Creates three mock ModelProvider records |
| [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py]() | Creates mock PromptTemplateSet and five PromptTemplate records |
| [backend/core/ai_client/mock_llm_client.py]() | MockLLMClient implementation |
| [backend/core/ai_client/mock_text2image_client.py]() | MockText2ImageClient implementation |
| [backend/core/ai_client/mock_image2video_client.py]() | MockImage2VideoClient implementation |
| [backend/test_mock_api.py]() | Test suite for mock API functionality |
| [backend/MOCK_API_GUIDE.md]() | Comprehensive user guide (Chinese) |

**Sources:** [backend/MOCK_API_GUIDE.md:357-373]()

---

# Page: Mock Client Implementations

# Mock Client Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/models/models.py
- backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py
- backend/core/ai_client/mock_image2video_client.py
- backend/core/ai_client/mock_llm_client.py
- backend/core/ai_client/mock_text2image_client.py
- backend/test_mock_api.py

</details>



This page provides technical documentation for the three mock client implementations: `MockLLMClient`, `MockText2ImageClient`, and `MockImage2VideoClient`. These classes provide deterministic, fast responses for development and testing without requiring external AI service API keys or incurring costs.

For an overview of the Mock API system architecture and setup, see [Mock API System](#6.3). For usage instructions and integration examples, see [Mock API Usage Guide](#9.1). For information about how the model provider system selects and instantiates these clients, see [Model Provider System](#6.1).

---

## Mock Client Architecture

All mock clients inherit from the base client interfaces defined in [core/ai_client/base.py]() and implement the same contract as their production counterparts. This enables seamless substitution without changing pipeline code.

### Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        BaseClient["BaseClient<br/>(core.ai_client.base)"]
        LLMClient["LLMClient<br/>(abstract)"]
        Text2ImageClient["Text2ImageClient<br/>(abstract)"]
        Image2VideoClient["Image2VideoClient<br/>(abstract)"]
    end
    
    subgraph "Mock Implementations"
        MockLLM["MockLLMClient<br/>core.ai_client.mock_llm_client"]
        MockT2I["MockText2ImageClient<br/>core.ai_client.mock_text2image_client"]
        MockI2V["MockImage2VideoClient<br/>core.ai_client.mock_image2video_client"]
    end
    
    subgraph "Production Implementations"
        OpenAI["OpenAIClient"]
        RealT2I["Text2ImageClient"]
        RealI2V["Image2VideoClient"]
    end
    
    BaseClient --> LLMClient
    BaseClient --> Text2ImageClient
    BaseClient --> Image2VideoClient
    
    LLMClient --> MockLLM
    LLMClient --> OpenAI
    
    Text2ImageClient --> MockT2I
    Text2ImageClient --> RealT2I
    
    Image2VideoClient --> MockI2V
    Image2VideoClient --> RealI2V
    
    MockLLM -.->|"uses"| AIResponse["AIResponse<br/>(data class)"]
    MockT2I -.->|"uses"| AIResponse
    MockI2V -.->|"uses"| AIResponse
```

**Sources:** [backend/core/ai_client/mock_llm_client.py:1-9](), [backend/core/ai_client/mock_text2image_client.py:1-9](), [backend/core/ai_client/mock_image2video_client.py:1-9]()

### Mock Client Instantiation Flow

```mermaid
sequenceDiagram
    participant Processor as "StageProcessor"
    participant Factory as "create_ai_client"
    participant Provider as "ModelProvider"
    participant MockClient as "Mock Client"
    
    Processor->>Factory: create_ai_client(provider)
    Factory->>Provider: Get executor_class
    Provider-->>Factory: "core.ai_client.mock_llm_client.MockLLMClient"
    
    Factory->>Factory: import_string(executor_class)
    Factory->>MockClient: __init__(api_url, api_key, model_name)
    MockClient-->>Factory: instance
    
    Factory-->>Processor: client
    Processor->>MockClient: generate() / generate_stream()
    MockClient-->>Processor: AIResponse
```

**Sources:** [backend/apps/models/models.py:23-38](), [backend/test_mock_api.py:17-19]()

---

## MockLLMClient

The `MockLLMClient` provides predefined text responses for LLM stages (rewrite, storyboard, camera_movement). It uses keyword matching to return appropriate mock content based on the prompt.

### Implementation Details

| Attribute | Value | Description |
|-----------|-------|-------------|
| **Class Path** | `core.ai_client.mock_llm_client.MockLLMClient` | Full import path |
| **Base Class** | `LLMClient` | Inherits abstract LLM interface |
| **Simulated Delay** | 500ms | To mimic real API latency |
| **Streaming** | Supported | Yields chunks of 10 characters |
| **Validation** | Always True | No actual API to validate |

**Sources:** [backend/core/ai_client/mock_llm_client.py:12-16]()

### Mock Response Templates

The client maintains a dictionary of predefined responses for different stage types:

```mermaid
graph LR
    Prompt["Input Prompt"] --> Analyzer["_get_mock_response()"]
    
    Analyzer -->|"contains '改写' or 'rewrite'"| Rewrite["MOCK_RESPONSES['rewrite']"]
    Analyzer -->|"contains '分镜' or 'storyboard'"| Storyboard["MOCK_RESPONSES['storyboard']"]
    Analyzer -->|"contains '运镜' or 'camera'"| Camera["MOCK_RESPONSES['camera_movement']"]
    Analyzer -->|"no match"| Default["MOCK_RESPONSES['default']"]
    
    Rewrite --> Response["AIResponse<br/>with text"]
    Storyboard --> Response
    Camera --> Response
    Default --> Response
```

**Sources:** [backend/core/ai_client/mock_llm_client.py:18-75](), [backend/core/ai_client/mock_llm_client.py:177-197]()

### Response Type Examples

**Rewrite Response** ([mock_llm_client.py:20-26]()):
```
经过改写的故事内容：

在一个宁静的小镇上，住着一位年轻的画家。每天清晨，他都会来到河边，用画笔记录下大自然的美丽瞬间。

这个故事讲述了艺术与生活的完美融合，展现了一个追梦者的日常...
```

**Storyboard Response** ([mock_llm_client.py:28-53]()):
Returns a JSON array with scene objects containing:
- `scene_number`: Integer scene index
- `scene_description`: Chinese scene description
- `narration_text`: Chinese narration/subtitle text
- `image_prompt`: English prompt for image generation
- `duration_seconds`: Scene duration
- `camera_movement`: Camera type string

**Camera Movement Response** ([mock_llm_client.py:55-64]()):
Returns a JSON object with:
- `movement_type`: e.g., "slow_zoom_in"
- `movement_params`: Dictionary with scale, duration, easing
- `description`: Chinese description

**Sources:** [backend/core/ai_client/mock_llm_client.py:18-75]()

### Core Methods

#### `_generate_text`

```mermaid
graph TB
    Start["_generate_text(prompt, max_tokens, temperature)"] --> Sleep["time.sleep(0.5)<br/>Simulate API delay"]
    Sleep --> GetResponse["_get_mock_response(prompt)"]
    GetResponse --> CalcTokens["tokens_used = len(text) // 4"]
    CalcTokens --> CalcLatency["latency_ms = elapsed time"]
    CalcLatency --> Return["Return AIResponse<br/>success=True<br/>text=response<br/>metadata={tokens, latency, model, is_mock}"]
```

**Sources:** [backend/core/ai_client/mock_llm_client.py:77-118]()

#### `generate_stream`

Implements synchronous streaming by yielding chunks of the predetermined response:

| Step | Action | Chunk Size | Delay |
|------|--------|------------|-------|
| 1 | Get full mock response | N/A | 0ms |
| 2 | Split into chunks | 10 characters | 50ms per chunk |
| 3 | Yield token chunks | `{'type': 'token', 'content': chunk}` | 50ms |
| 4 | Yield done signal | `{'type': 'done', 'metadata': {...}}` | 0ms |

**Sources:** [backend/core/ai_client/mock_llm_client.py:120-176]()

### Test Examples

The test suite demonstrates all functionality:

```python
# Async text generation
client = MockLLMClient(api_url="...", api_key="mock-key", model_name="mock-llm-v1")
response = await client.generate(prompt="请改写以下内容：...", max_tokens=500)
assert response.success == True
assert response.metadata['is_mock'] == True

# Streaming generation
for chunk in client.generate_stream(prompt="请生成一段测试文本", max_tokens=200):
    if chunk['type'] == 'token':
        print(chunk['content'], end='')
    elif chunk['type'] == 'done':
        print(f"\nCompleted in {chunk['metadata']['latency_ms']}ms")
```

**Sources:** [backend/test_mock_api.py:22-81]()

---

## MockText2ImageClient

The `MockText2ImageClient` generates deterministic image URLs using the picsum.photos placeholder service. It ensures the same prompt always returns the same image.

### Implementation Details

| Attribute | Value | Description |
|-----------|-------|-------------|
| **Class Path** | `core.ai_client.mock_text2image_client.MockText2ImageClient` | Full import path |
| **Base Class** | `Text2ImageClient` | Inherits abstract interface |
| **Simulated Delay** | 1000ms | Image generation is slower than LLM |
| **Image Source** | picsum.photos | Random placeholder images |
| **Consistency** | Hash-based | Same prompt → same image |

**Sources:** [backend/core/ai_client/mock_text2image_client.py:11-24]()

### Image URL Selection Strategy

```mermaid
graph LR
    Prompt["Input Prompt"] --> Hash["hash(prompt)"]
    Hash --> Modulo["hash % 5"]
    Modulo --> Index["array_index"]
    
    Index --> URLs["MOCK_IMAGE_URLS[index]"]
    URLs --> URL1["https://picsum.photos/1024/1024?random=1"]
    URLs --> URL2["https://picsum.photos/1024/1024?random=2"]
    URLs --> URL3["https://picsum.photos/1024/1024?random=3"]
    URLs --> URL4["https://picsum.photos/1024/1024?random=4"]
    URLs --> URL5["https://picsum.photos/1024/1024?random=5"]
    
    subgraph "Multiple Images"
        SampleCount["sample_count parameter"] --> Loop["for i in range(sample_count)"]
        Loop --> Seed["url + '&seed=' + (hash + i)"]
    end
```

**Sources:** [backend/core/ai_client/mock_text2image_client.py:18-24](), [backend/core/ai_client/mock_text2image_client.py:59-76]()

### Response Format

The `_generate_image` method returns an `AIResponse` with:

```json
{
  "success": true,
  "data": {
    "urls": [
      "https://picsum.photos/1024/1024?random=1&seed=12345",
      "https://picsum.photos/1024/1024?random=1&seed=12346"
    ],
    "images": [
      {
        "url": "https://picsum.photos/1024/1024?random=1&seed=12345",
        "width": 1024,
        "height": 1024,
        "format": "jpeg"
      }
    ]
  },
  "metadata": {
    "latency_ms": 1050,
    "model": "mock-text2image-v1",
    "ratio": "1:1",
    "resolution": "2k",
    "is_mock": true,
    "prompt": "A beautiful sunset..."
  }
}
```

**Sources:** [backend/core/ai_client/mock_text2image_client.py:80-94]()

### Key Method: `_generate_image`

```mermaid
graph TB
    Start["_generate_image(prompt, width, height, steps, **kwargs)"] --> StartTime["start_time = time.time()"]
    StartTime --> Sleep["time.sleep(1.0)"]
    Sleep --> Extract["Extract params:<br/>ratio, resolution, sample_count"]
    Extract --> Hash["prompt_hash = hash(prompt) % 5"]
    Hash --> BaseURL["base_url = MOCK_IMAGE_URLS[prompt_hash]"]
    
    BaseURL --> Loop{{"for i in range(sample_count)"}}
    Loop --> BuildURL["url = base_url + '&seed=' + (hash + i)"]
    BuildURL --> ImageData["Create image metadata dict"]
    ImageData --> Append["Append to urls and images arrays"]
    Append --> Loop
    
    Loop --> CalcLatency["latency_ms = elapsed time"]
    CalcLatency --> Return["Return AIResponse"]
```

**Sources:** [backend/core/ai_client/mock_text2image_client.py:26-94]()

### Test Examples

```python
# Single image generation
client = MockText2ImageClient(api_url="...", api_key="mock-key", model_name="mock-text2image-v1")
response = client.generate(prompt="A beautiful sunset over the ocean", width=1024, height=1024)
assert len(response.data['urls']) == 1

# Multiple images (batch generation)
response = client.generate(
    prompt="A cute cat playing in the garden",
    width=1024, height=1024,
    sample_count=3
)
assert len(response.data['urls']) == 3
```

**Sources:** [backend/test_mock_api.py:84-121]()

---

## MockImage2VideoClient

The `MockImage2VideoClient` returns sample video URLs from public video hosting services. It provides the slowest simulation delay to reflect the time-intensive nature of video generation.

### Implementation Details

| Attribute | Value | Description |
|-----------|-------|-------------|
| **Class Path** | `core.ai_client.mock_image2video_client.MockImage2VideoClient` | Full import path |
| **Base Class** | `Image2VideoClient` | Inherits abstract interface |
| **Simulated Delay** | 2000ms | Slowest mock (video is expensive) |
| **Video Source** | Public sample videos | Big Buck Bunny, etc. |
| **Consistency** | Hash-based | Same image_url → same video |

**Sources:** [backend/core/ai_client/mock_image2video_client.py:11-22]()

### Video Selection Logic

```mermaid
graph TB
    ImageURL["Input image_url"] --> Hash["hash(image_url)"]
    Hash --> Modulo["hash % 3"]
    Modulo --> Index["array_index"]
    
    Index --> Videos["MOCK_VIDEO_URLS[index]"]
    Videos --> V1["sample-videos.com<br/>big_buck_bunny_720p_1mb.mp4"]
    Videos --> V2["commondatastorage.googleapis.com<br/>BigBuckBunny.mp4"]
    Videos --> V3["test-videos.co.uk<br/>Big_Buck_Bunny_360_10s_1MB.mp4"]
    
    Camera["camera_movement<br/>parameter"] --> Metadata["Stored in response.data['video']<br/>for reference"]
```

**Sources:** [backend/core/ai_client/mock_image2video_client.py:18-22](), [backend/core/ai_client/mock_image2video_client.py:55-69]()

### Response Format

The `_generate_video` method returns an `AIResponse` with comprehensive video metadata:

```json
{
  "success": true,
  "data": {
    "url": "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4",
    "video": {
      "url": "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4",
      "width": 1280,
      "height": 720,
      "duration": 3.0,
      "fps": 24,
      "format": "mp4",
      "file_size": 1048576,
      "camera_movement": {
        "movement_type": "zoom_in",
        "movement_params": {
          "start_scale": 1.0,
          "end_scale": 1.2,
          "duration": 3.0
        }
      }
    },
    "videos": [{ ... }]
  },
  "metadata": {
    "latency_ms": 2100,
    "model": "mock-image2video-v1",
    "is_mock": true,
    "source_image": "https://picsum.photos/1024/1024..."
  }
}
```

**Sources:** [backend/core/ai_client/mock_image2video_client.py:59-86]()

### Key Method: `_generate_video`

```mermaid
graph TB
    Start["_generate_video(image_url, camera_movement, duration, fps)"] --> StartTime["start_time = time.time()"]
    StartTime --> Sleep["time.sleep(2.0)<br/>Longest delay"]
    Sleep --> Extract["Extract params:<br/>width, height, model"]
    Extract --> Hash["image_hash = hash(image_url) % 3"]
    Hash --> SelectURL["video_url = MOCK_VIDEO_URLS[image_hash]"]
    
    SelectURL --> BuildData["Build video_data dict:<br/>url, dimensions, duration,<br/>fps, format, file_size,<br/>camera_movement"]
    BuildData --> CalcLatency["latency_ms = elapsed time"]
    CalcLatency --> Return["Return AIResponse<br/>with url, video, videos"]
```

**Sources:** [backend/core/ai_client/mock_image2video_client.py:24-86]()

### Test Examples

```python
# Video generation with camera movement
client = MockImage2VideoClient(api_url="...", api_key="mock-key", model_name="mock-image2video-v1")
response = await client.generate(
    image_url="https://picsum.photos/1024/1024",
    camera_movement={
        "movement_type": "zoom_in",
        "movement_params": {
            "start_scale": 1.0,
            "end_scale": 1.2,
            "duration": 3.0
        }
    },
    duration=3.0,
    fps=24
)
assert response.success == True
assert 'url' in response.data
assert 'video' in response.data
```

**Sources:** [backend/test_mock_api.py:124-156]()

---

## Common Response Structure

All mock clients return `AIResponse` objects with consistent structure:

### AIResponse Fields

| Field | Type | Description | Present In |
|-------|------|-------------|------------|
| `success` | bool | Always `True` for mock clients | All |
| `text` | str | Generated text content | LLM only |
| `data` | dict | Structured response data | T2I, I2V |
| `metadata` | dict | Request metadata | All |
| `metadata.latency_ms` | int | Simulated processing time | All |
| `metadata.model` | str | Model name from initialization | All |
| `metadata.is_mock` | bool | Always `True` (identifies mock) | All |
| `metadata.tokens_used` | int | Estimated token count | LLM only |

**Sources:** [backend/core/ai_client/mock_llm_client.py:109-118](), [backend/core/ai_client/mock_text2image_client.py:80-94](), [backend/core/ai_client/mock_image2video_client.py:72-86]()

### Metadata Comparison

```mermaid
graph TB
    subgraph "MockLLMClient Metadata"
        LLM_Meta["tokens_used: int<br/>latency_ms: int<br/>model: str<br/>is_mock: true"]
    end
    
    subgraph "MockText2ImageClient Metadata"
        T2I_Meta["latency_ms: int<br/>model: str<br/>ratio: str<br/>resolution: str<br/>is_mock: true<br/>prompt: str (first 100 chars)"]
    end
    
    subgraph "MockImage2VideoClient Metadata"
        I2V_Meta["latency_ms: int<br/>model: str<br/>is_mock: true<br/>source_image: str (first 100 chars)"]
    end
    
    Common["Common Fields:<br/>- latency_ms<br/>- model<br/>- is_mock"] --> LLM_Meta
    Common --> T2I_Meta
    Common --> I2V_Meta
```

**Sources:** [backend/core/ai_client/mock_llm_client.py:112-117](), [backend/core/ai_client/mock_text2image_client.py:86-93](), [backend/core/ai_client/mock_image2video_client.py:80-85]()

---

## Validation and Health Checks

All three mock clients implement trivial validation and health check methods that always succeed:

```python
async def validate_config(self) -> bool:
    """验证配置（Mock客户端始终返回True）"""
    return True

async def health_check(self) -> bool:
    """健康检查（Mock客户端始终返回True）"""
    return True
```

This design ensures:
- Mock clients never block system initialization
- Development environments work without external dependencies
- Health check endpoints always pass for mock configurations

**Sources:** [backend/core/ai_client/mock_llm_client.py:199-215](), [backend/core/ai_client/mock_text2image_client.py:96-112](), [backend/core/ai_client/mock_image2video_client.py:88-104]()

---

## Deterministic Behavior

Mock clients use hash-based selection to ensure reproducible results:

| Client | Hash Input | Hash Purpose | Benefit |
|--------|------------|--------------|---------|
| MockLLMClient | Prompt keywords | Response template selection | Same prompt type → same template |
| MockText2ImageClient | Prompt string | Image URL selection | Same prompt → same image |
| MockImage2VideoClient | Image URL | Video URL selection | Same image → same video |

This determinism is critical for:
- **Debugging**: Reproducible test scenarios
- **UI Testing**: Consistent visual results for snapshot testing
- **Integration Testing**: Predictable end-to-end pipeline behavior

**Sources:** [backend/core/ai_client/mock_llm_client.py:177-197](), [backend/core/ai_client/mock_text2image_client.py:59-61](), [backend/core/ai_client/mock_image2video_client.py:55-57]()

---

## Performance Characteristics

### Simulated Latencies

```mermaid
graph LR
    LLM["MockLLMClient<br/>500ms"] --> T2I["MockText2ImageClient<br/>1000ms"]
    T2I --> I2V["MockImage2VideoClient<br/>2000ms"]
    
    subgraph "Rationale"
        R1["Text generation is fast"]
        R2["Image generation is moderate"]
        R3["Video generation is slow"]
    end
```

These delays simulate realistic API behavior:
- **LLM (500ms)**: Modern LLMs respond in under a second for typical prompts
- **Text2Image (1s)**: Image generation takes longer due to diffusion steps
- **Image2Video (2s)**: Video generation is the most computationally expensive

This helps developers identify performance bottlenecks in their pipeline configuration.

**Sources:** [backend/core/ai_client/mock_llm_client.py:99](), [backend/core/ai_client/mock_text2image_client.py:52](), [backend/core/ai_client/mock_image2video_client.py:48]()

### Throughput Comparison

| Operation | Mock Latency | Production Range | Speedup Factor |
|-----------|--------------|------------------|----------------|
| LLM Generate | 500ms | 1-10s | 2-20x faster |
| Text2Image | 1000ms | 5-30s | 5-30x faster |
| Image2Video | 2000ms | 30-300s | 15-150x faster |
| Full Pipeline (3 scenes) | ~15s | 2-15min | 8-60x faster |

This makes mock clients ideal for rapid iteration during development.

**Sources:** [backend/core/ai_client/mock_llm_client.py:99](), [backend/core/ai_client/mock_text2image_client.py:52](), [backend/core/ai_client/mock_image2video_client.py:48]()

---

## Integration with Pipeline Stages

Mock clients are used by stage processors through the model provider system:

```mermaid
sequenceDiagram
    participant Stage as "LLMStageProcessor"
    participant Factory as "create_ai_client"
    participant Provider as "ModelProvider<br/>(Mock LLM API)"
    participant Client as "MockLLMClient"
    
    Stage->>Stage: _build_prompt()
    Stage->>Factory: create_ai_client(model_provider)
    Factory->>Provider: executor_class
    Provider-->>Factory: "core.ai_client.mock_llm_client.MockLLMClient"
    Factory->>Client: instantiate
    Client-->>Factory: client instance
    Factory-->>Stage: client
    
    Stage->>Client: generate(prompt, max_tokens)
    Client->>Client: _get_mock_response(prompt)
    Client->>Client: time.sleep(0.5)
    Client-->>Stage: AIResponse(text="...")
    
    Stage->>Stage: Parse response
    Stage->>Stage: Update ProjectStage output_data
```

**Sources:** [backend/apps/models/models.py:23-26](), [backend/test_mock_api.py:22-45]()

For more information on how stages use these clients, see [Pipeline Stage Processors](#5).

---

# Page: JianyingPro Integration

# JianyingPro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/config/settings/development.py
- backend/core/services/jianying_draft_service.py
- [backend/core/utils/jianying copy.py](backend/core/utils/jianying copy.py)
- backend/core/utils/jianying.py
- pyproject.toml

</details>



## Purpose and Scope

This document provides an overview of the AI Story platform's integration with **JianyingPro** (剪映专业版), a professional video editing application. After the five-stage video generation pipeline completes, the system can export project data to JianyingPro's native draft format, enabling content creators to perform final video editing, add transitions, apply effects, and export the finished video.

This page covers the integration architecture, data flow, and configuration. For detailed implementation information, see:
- [JianyingDraftGenerator Service](#7.1) - Core service class and methods
- [pyJianYingDraft Library Usage](#7.2) - External library integration details
- [Draft Generation Workflow](#7.3) - End-to-end workflow including API endpoints and Celery tasks

For information about the video generation pipeline stages that produce the data exported to JianyingPro, see [Video Generation Pipeline](#2.2) and [Image-to-Video Stage Processor](#5.3).

---

## Integration Overview

The JianyingPro integration serves as the **output layer** of the AI Story platform, converting AI-generated video components into an editable video project format. This allows users to leverage JianyingPro's professional editing capabilities for final production work.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `JianyingDraftGenerator` | [backend/core/services/jianying_draft_service.py:19-358]() | Service class that orchestrates draft creation |
| `pyJianYingDraft` library | External dependency | Third-party library for JianyingPro draft file manipulation |
| `JIANYING_DRAFT_FOLDER` | [backend/config/settings/development.py:37]() | Configuration setting for draft output directory |
| Draft files | File system | Generated JianyingPro project files |

### System Integration Point

```mermaid
graph TB
    subgraph "Video Generation Pipeline"
        Stage1["Stage 1: Rewrite<br/>(LLMStageProcessor)"]
        Stage2["Stage 2: Storyboard<br/>(LLMStageProcessor)"]
        Stage3["Stage 3: Image Generation<br/>(Text2ImageStageProcessor)"]
        Stage4["Stage 4: Camera Movement<br/>(LLMStageProcessor)"]
        Stage5["Stage 5: Video Generation<br/>(Image2VideoStageProcessor)"]
        
        Stage1 --> Stage2
        Stage2 --> Stage3
        Stage3 --> Stage4
        Stage4 --> Stage5
    end
    
    subgraph "Output Layer"
        ProjectComplete["Project Status:<br/>all stages completed"]
        ExportAPI["API Endpoint:<br/>POST /api/projects/{id}/generate_jianying_draft"]
        DraftService["JianyingDraftGenerator<br/>.generate_from_project_data()"]
        PyLib["pyJianYingDraft<br/>Library"]
        DraftFolder["Draft Files:<br/>JIANYING_DRAFT_FOLDER"]
        JY["JianyingPro Application"]
        
        Stage5 --> ProjectComplete
        ProjectComplete --> ExportAPI
        ExportAPI --> DraftService
        DraftService --> PyLib
        PyLib --> DraftFolder
        DraftFolder --> JY
    end
    
    subgraph "Data Sources"
        VideoStage["ProjectStage Model<br/>stage_type: video_generation"]
        VideoFiles["Storage: /storage/video/<br/>Generated MP4 files"]
        
        VideoStage --> DraftService
        VideoFiles --> DraftService
    end
```

**Sources:** [backend/core/services/jianying_draft_service.py:19-358](), Diagram 8 from system architecture overview

---

## Draft Export Workflow

The draft export process transforms completed project data into a JianyingPro-compatible project structure. This workflow executes after all five pipeline stages complete successfully.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User/Frontend"
    participant API as "ProjectViewSet<br/>generate_jianying_draft"
    participant Service as "JianyingDraftGenerator"
    participant DB as "Database<br/>(ProjectStage)"
    participant FS as "File System<br/>(video files)"
    participant PyLib as "pyJianYingDraft"
    participant Output as "Draft Folder"
    
    User->>API: POST /api/projects/{id}/generate_jianying_draft
    API->>DB: Fetch project.video_generation stage
    DB-->>API: ProjectStage.output_data
    
    API->>Service: generate_from_project_data(project_name, scenes)
    
    Service->>Service: Extract video_files[] and subtitles[]
    Service->>FS: Resolve video file paths
    FS-->>Service: Absolute file paths
    
    Service->>Service: Validate files exist
    
    Service->>PyLib: DraftFolder(JIANYING_DRAFT_FOLDER)
    Service->>PyLib: create_draft(project_name, 1080, 1920)
    
    PyLib-->>Service: Script object
    
    Service->>PyLib: script.add_track(audio/video/text)
    
    loop For each scene
        Service->>PyLib: VideoSegment(video_path, timerange)
        Service->>PyLib: TextSegment(subtitle, timerange, style)
    end
    
    Service->>PyLib: AudioSegment(background_music) [optional]
    Service->>PyLib: script.save()
    
    PyLib->>Output: Write draft files
    Output-->>Service: Draft path
    Service-->>API: Success response
    API-->>User: {"draft_path": "..."}
```

**Sources:** [backend/core/services/jianying_draft_service.py:287-358](), [backend/core/services/jianying_draft_service.py:63-156]()

---

## Data Transformation

The system converts project scene data from the `video_generation` stage into JianyingPro draft components. Understanding this transformation is critical for troubleshooting and extending the integration.

### Input Data Structure

The `JianyingDraftGenerator.generate_from_project_data()` method expects scene data in this format:

```python
scenes = [
    {
        "video_urls": ["relative/path/to/video.mp4"],  # or list of URLs
        "narration": "Subtitle text for this scene"     # Used as subtitle overlay
    },
    # ... more scenes
]
```

**Sources:** [backend/core/services/jianying_draft_service.py:287-307]()

### Output Draft Structure

The generated draft contains multiple synchronized tracks:

```mermaid
graph LR
    Draft["JianyingPro Draft<br/>(Draft Folder)"]
    
    Draft --> AudioTrack["Audio Track<br/>TrackType.audio"]
    Draft --> VideoTrack["Video Track<br/>TrackType.video"]
    Draft --> TextTrack["Text Track<br/>TrackType.text"]
    
    AudioTrack --> BGM["AudioSegment<br/>background music<br/>volume: 0.6<br/>fade effects"]
    
    VideoTrack --> VS1["VideoSegment<br/>scene 1 video<br/>+ intro animation"]
    VideoTrack --> VS2["VideoSegment<br/>scene 2 video"]
    VideoTrack --> VSN["VideoSegment<br/>scene N video"]
    
    TextTrack --> TS1["TextSegment<br/>scene 1 subtitle<br/>synchronized timing<br/>positioned at bottom"]
    TextTrack --> TS2["TextSegment<br/>scene 2 subtitle<br/>synchronized timing"]
    TextTrack --> TSN["TextSegment<br/>scene N subtitle<br/>synchronized timing"]
```

**Sources:** [backend/core/services/jianying_draft_service.py:134-144](), [backend/core/services/jianying_draft_service.py:190-248]()

### Path Resolution Logic

Video files are resolved from relative to absolute paths using this logic:

```mermaid
flowchart TD
    Input["Input: video_url from scene data"]
    
    Input --> CheckType{"video_url type?"}
    
    CheckType -->|dict| ExtractURL["Extract url key<br/>video_url.get('url')"]
    CheckType -->|str/list| Direct["Use directly<br/>(first item if list)"]
    
    ExtractURL --> CheckAbs{"Is absolute path?"}
    Direct --> CheckAbs
    
    CheckAbs -->|Yes| UseDirectly["Use as-is"]
    CheckAbs -->|No| BuildPath["Build path:<br/>STORAGE_ROOT/video/<br/>+ last 2 path segments"]
    
    BuildPath --> Validate["Validate file exists:<br/>os.path.exists()"]
    UseDirectly --> Validate
    
    Validate -->|Yes| Success["Add to video_files[]"]
    Validate -->|No| Warn["Log warning, skip scene"]
```

**Sources:** [backend/core/services/jianying_draft_service.py:308-350]()

---

## Configuration

### Draft Output Directory

The draft folder location is configurable via the `JIANYING_DRAFT_FOLDER` setting:

| Setting | Default | Purpose |
|---------|---------|---------|
| `JIANYING_DRAFT_FOLDER` | `~/Documents/JianyingPro Drafts` | Directory where draft projects are saved |

**Configuration file:** [backend/config/settings/development.py:37]()

**Service initialization:** [backend/core/services/jianying_draft_service.py:38-61]()

The `JianyingDraftGenerator` resolves the draft folder path in this priority order:

1. Constructor parameter `draft_folder_path`
2. Django setting `settings.JIANYING_DRAFT_FOLDER`
3. Default path `~/Documents/JianyingPro Drafts`

The directory is created automatically if it does not exist [backend/core/services/jianying_draft_service.py:56]().

### Supported File Formats

The service defines constants for supported media formats:

| Constant | Formats | Purpose |
|----------|---------|---------|
| `SUPPORTED_VIDEO_FORMATS` | `.mp4`, `.mov`, `.avi`, `.mkv`, `.flv`, `.wmv` | Video file validation |
| `SUPPORTED_SUBTITLE_FORMATS` | `.txt`, `.srt` | Subtitle file validation (currently unused) |

**Sources:** [backend/core/services/jianying_draft_service.py:32-36]()

---

## Draft Generation Options

The `generate_draft()` method accepts extensive customization options:

### Video Canvas Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `width` | `1080` | Video canvas width in pixels |
| `height` | `1920` | Video canvas height in pixels (default is vertical/portrait) |
| `allow_replace` | `True` | Whether to replace existing draft with same name |

### Audio Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `background_music` | `None` | Path to background music file (optional) |
| `music_volume` | `0.6` | Background music volume (0-1) |
| `music_fade_in` | `"1s"` | Music fade-in duration |
| `music_fade_out` | `"0s"` | Music fade-out duration |

### Visual Effect Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `add_intro_animation` | `True` | Add intro animation to first video segment |
| `intro_type` | `IntroType.斜切` | Type of intro animation |

### Subtitle Style Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `subtitle_font` | `draft.FontType.抖音美好体` | Font for subtitle text |
| `subtitle_color` | `(1, 0.749, 0.09)` | RGB color tuple (yellow) |
| `subtitle_size` | `15` | Font size |
| `subtitle_position_y` | `-0.73` | Vertical position (-1 to 1, negative is bottom) |

**Sources:** [backend/core/services/jianying_draft_service.py:63-103](), [backend/core/services/jianying_draft_service.py:198-204]()

---

## Draft Structure Components

The generated draft contains multiple coordinated elements managed by the `pyJianYingDraft` library:

### Track Types

```mermaid
graph TB
    Script["Script object<br/>(Draft project)"]
    
    Script --> Track1["Audio Track<br/>script.add_track(TrackType.audio)"]
    Script --> Track2["Video Track<br/>script.add_track(TrackType.video)"]
    Script --> Track3["Text Track<br/>script.add_track(TrackType.text)"]
    
    Track1 --> ASeg1["AudioSegment<br/>background_music<br/>+ fade effects"]
    
    Track2 --> VSeg1["VideoSegment 1<br/>trange(0s, duration1)<br/>+ IntroType.斜切 animation"]
    Track2 --> VSeg2["VideoSegment 2<br/>trange(end1, duration2)"]
    Track2 --> VSeg3["VideoSegment N<br/>trange(endN-1, durationN)"]
    
    Track3 --> TSeg1["TextSegment 1<br/>trange(0s, duration1)<br/>+ style + position"]
    Track3 --> TSeg2["TextSegment 2<br/>trange(end1, duration2)<br/>+ style + position"]
    Track3 --> TSeg3["TextSegment N<br/>trange(endN-1, durationN)<br/>+ style + position"]
    
    VSeg1 -.->|Synchronized| TSeg1
    VSeg2 -.->|Synchronized| TSeg2
    VSeg3 -.->|Synchronized| TSeg3
```

**Sources:** [backend/core/services/jianying_draft_service.py:134-144](), [backend/core/services/jianying_draft_service.py:190-248]()

### Segment Timing

Video and text segments are synchronized using time ranges calculated from video durations:

| Timing Element | Implementation | Purpose |
|----------------|----------------|---------|
| `VideoMaterial` | `draft.VideoMaterial(video_file)` | Extract video metadata including duration |
| `trange()` | `trange(start_time, duration)` | Define segment position and length on timeline |
| `tim()` | `tim("0s")` | Create time object from string notation |
| Sequential layout | `current_start_time = timerange.end` | Chain segments end-to-end without gaps |

**Sources:** [backend/core/services/jianying_draft_service.py:206-244]()

---

## Code-Level Component Mapping

This diagram maps system concepts to actual code entities for developers:

```mermaid
graph TB
    subgraph "Service Layer"
        Class1["JianyingDraftGenerator<br/>core/services/jianying_draft_service.py:19"]
        
        Class1 --> Method1[".__init__(draft_folder_path)<br/>line 38"]
        Class1 --> Method2[".generate_draft(project_name, video_files, ...)<br/>line 63"]
        Class1 --> Method3[".generate_from_project_data(project_name, scenes, ...)<br/>line 287"]
        Class1 --> Method4["._add_background_music(script, music_file, options)<br/>line 158"]
        Class1 --> Method5["._add_video_segments(script, video_files, subtitles, options)<br/>line 190"]
        Class1 --> Method6["._add_subtitle(script, text, timerange, ...)<br/>line 250"]
    end
    
    subgraph "External Library (pyJianYingDraft)"
        Lib1["draft.DraftFolder<br/>pyproject.toml:25"]
        Lib2["draft.Script<br/>.create_draft()"]
        Lib3["draft.TrackType<br/>audio/video/text"]
        Lib4["draft.VideoSegment"]
        Lib5["draft.TextSegment"]
        Lib6["draft.AudioSegment"]
        Lib7["draft.VideoMaterial"]
        Lib8["draft.IntroType"]
        
        Lib1 --> Lib2
        Lib2 --> Lib3
        Lib3 --> Lib4
        Lib3 --> Lib5
        Lib3 --> Lib6
        Lib4 --> Lib7
        Lib4 --> Lib8
    end
    
    subgraph "Configuration"
        Setting1["JIANYING_DRAFT_FOLDER<br/>config/settings/development.py:37"]
        Setting2["STORAGE_ROOT<br/>(video file resolution)"]
    end
    
    Method1 --> Setting1
    Method1 --> Lib1
    Method2 --> Lib2
    Method3 --> Method2
    Method4 --> Lib6
    Method5 --> Lib4
    Method5 --> Lib7
    Method6 --> Lib5
    Method3 --> Setting2
```

**Sources:** [backend/core/services/jianying_draft_service.py:1-358](), [pyproject.toml:25]()

---

## Error Handling

The draft generation service implements comprehensive error handling:

### Validation Errors

| Error Type | Trigger | Exception |
|------------|---------|-----------|
| Empty video list | `not video_files` | `ValueError("视频文件列表不能为空")` |
| Video file missing | `not os.path.exists(video_file)` | `FileNotFoundError(f"视频文件不存在: {video_file}")` |
| Music file missing | `not os.path.exists(background_music)` | `FileNotFoundError(f"背景音乐文件不存在: {background_music}")` |
| Subtitle mismatch | `len(subtitles) != len(video_files)` | `ValueError(f"字幕数量与视频数量不一致")` |

**Sources:** [backend/core/services/jianying_draft_service.py:104-121]()

### Non-Fatal Failures

Some failures are logged but do not stop draft generation:

- **Background music errors**: Logged as warnings [backend/core/services/jianying_draft_service.py:186-188]()
- **Subtitle errors**: Logged as warnings [backend/core/services/jianying_draft_service.py:283-285]()
- **Missing video files in scenes**: Logged as warnings, scene skipped [backend/core/services/jianying_draft_service.py:336-338]()

This allows partial draft generation when some scene data is incomplete.

---

## Usage Example

A simplified example from the codebase demonstrates typical usage:

```python
# Initialize generator
generator = JianyingDraftGenerator(draft_folder_path="D:\\JianyingPro Drafts")

# Prepare scene data
scenes = [
    {
        "video_urls": ["storage/video/scene1.mp4"],
        "narration": "First scene narration text"
    },
    {
        "video_urls": ["storage/video/scene2.mp4"],
        "narration": "Second scene narration text"
    }
]

# Generate draft
draft_path = generator.generate_from_project_data(
    project_name="My AI Video Project",
    scenes=scenes,
    background_music="storage/audio/bgm.mp3",
    music_volume=0.6,
    add_intro_animation=True
)
```

**Sources:** [backend/core/utils/jianying.py:1-121]()

---

## Next Steps

For detailed information about specific aspects of the JianyingPro integration:

- **Service Implementation Details**: See [JianyingDraftGenerator Service](#7.1) for complete method documentation
- **Library Integration**: See [pyJianYingDraft Library Usage](#7.2) for details on the external library and its API
- **Complete Workflow**: See [Draft Generation Workflow](#7.3) for end-to-end process including API endpoints and Celery task orchestration

---

# Page: JianyingDraftGenerator Service

# JianyingDraftGenerator Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/config/settings/development.py
- backend/core/services/jianying_draft_service.py

</details>



## Purpose and Scope

The `JianyingDraftGenerator` service is responsible for exporting completed video generation projects into native JianyingPro (剪映) draft format. This service transforms scene-based video data into a multi-track video editing project that can be opened directly in the JianyingPro desktop application for final editing and export.

The service encapsulates the logic for:
- Validating and preparing video files and subtitle data
- Creating JianyingPro draft project structures using the `pyJianYingDraft` library
- Adding video segments, text overlays (subtitles), and background music to multiple tracks
- Configuring animations, effects, and styling parameters

For information about how the `pyJianYingDraft` library is used internally, see [pyJianYingDraft Library Usage](#7.2). For the end-to-end workflow from API call to draft creation, see [Draft Generation Workflow](#7.3).

**Sources:** [backend/core/services/jianying_draft_service.py:1-30]()

---

## Class Overview

The service is implemented as a single class `JianyingDraftGenerator` that follows the Single Responsibility Principle (SRP) — its sole responsibility is generating JianyingPro drafts from video project data.

### JianyingDraftGenerator Class Structure

```mermaid
classDiagram
    class JianyingDraftGenerator {
        +SUPPORTED_VIDEO_FORMATS tuple
        +SUPPORTED_SUBTITLE_FORMATS tuple
        -draft_folder_path str
        -draft_folder DraftFolder
        
        +__init__(draft_folder_path)
        +generate_draft(project_name, video_files, subtitles, ...) str
        +generate_from_project_data(project_name, scenes, ...) str
        -_add_background_music(script, music_file, options)
        -_add_video_segments(script, video_files, subtitles, options)
        -_add_subtitle(script, text, timerange, ...)
    }
    
    class DraftFolder {
        <<pyJianYingDraft>>
        +create_draft(name, width, height, ...)
    }
    
    class Script {
        <<pyJianYingDraft>>
        +add_track(TrackType)
        +add_segment(Segment)
        +save()
    }
    
    class VideoSegment {
        <<pyJianYingDraft>>
        +add_animation(IntroType)
    }
    
    class AudioSegment {
        <<pyJianYingDraft>>
        +add_fade(fade_in, fade_out)
    }
    
    class TextSegment {
        <<pyJianYingDraft>>
    }
    
    JianyingDraftGenerator --> DraftFolder : uses
    JianyingDraftGenerator --> Script : creates
    JianyingDraftGenerator --> VideoSegment : creates
    JianyingDraftGenerator --> AudioSegment : creates
    JianyingDraftGenerator --> TextSegment : creates
```

**Sources:** [backend/core/services/jianying_draft_service.py:19-62]()

---

## Initialization

The constructor initializes the draft folder path and creates a `DraftFolder` object from the `pyJianYingDraft` library.

### Initialization Flow

```mermaid
flowchart TD
    Init["JianyingDraftGenerator.__init__(draft_folder_path)"]
    
    CheckParam{"draft_folder_path<br/>provided?"}
    
    UseProvided["self.draft_folder_path = draft_folder_path"]
    
    ReadSetting["Read settings.JIANYING_DRAFT_FOLDER"]
    
    CheckSetting{"Setting<br/>exists?"}
    
    UseDefault["Use default:<br/>~/Documents/JianyingPro Drafts"]
    
    MkDir["os.makedirs(self.draft_folder_path, exist_ok=True)"]
    
    CreateFolder["self.draft_folder = draft.DraftFolder(self.draft_folder_path)"]
    
    LogSuccess["logger.info('剪映草稿生成器初始化完成')"]
    
    Init --> CheckParam
    CheckParam -->|"Yes"| UseProvided
    CheckParam -->|"No"| ReadSetting
    ReadSetting --> CheckSetting
    CheckSetting -->|"Yes"| UseProvided
    CheckSetting -->|"No"| UseDefault
    UseProvided --> MkDir
    UseDefault --> MkDir
    MkDir --> CreateFolder
    CreateFolder --> LogSuccess
```

### Configuration

The draft folder path can be configured in three ways, with the following priority:

| Priority | Source | Example |
|----------|--------|---------|
| 1 (Highest) | Constructor parameter | `JianyingDraftGenerator("/custom/path")` |
| 2 | Django setting `JIANYING_DRAFT_FOLDER` | `"D:\JianyingPro Drafts"` |
| 3 (Lowest) | Default system path | `"~/Documents/JianyingPro Drafts"` |

The development settings file configures this as [backend/config/settings/development.py:37]():
```python
JIANYING_DRAFT_FOLDER = "D:\JianyingPro Drafts"
```

**Sources:** [backend/core/services/jianying_draft_service.py:38-62](), [backend/config/settings/development.py:37]()

---

## Core Methods

### generate_draft Method

The primary method for generating JianyingPro drafts from raw video files and subtitle lists.

#### Method Signature

[backend/core/services/jianying_draft_service.py:63-103]()

```python
def generate_draft(
    project_name: str,
    video_files: List[str],
    subtitles: List[str] = None,
    background_music: str = None,
    width: int = 1080,
    height: int = 1920,
    allow_replace: bool = True,
    **options
) -> str
```

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `project_name` | str | Yes | - | Project name (used as draft folder name) |
| `video_files` | List[str] | Yes | - | List of video file paths in sequence order |
| `subtitles` | List[str] | No | Empty strings | Subtitle text list (must match video count) |
| `background_music` | str | No | None | Background music file path |
| `width` | int | No | 1080 | Video width in pixels |
| `height` | int | No | 1920 | Video height in pixels (default is portrait) |
| `allow_replace` | bool | No | True | Allow replacing existing draft |

#### Options Dictionary

Additional parameters passed via `**options`:

| Option Key | Type | Default | Description |
|------------|------|---------|-------------|
| `music_volume` | float | 0.6 | Background music volume (0-1) |
| `music_fade_in` | str | "1s" | Music fade-in duration |
| `music_fade_out` | str | "0s" | Music fade-out duration |
| `add_intro_animation` | bool | True | Add intro animation to first video |
| `intro_type` | IntroType | `IntroType.斜切` | Type of intro animation |
| `subtitle_font` | FontType | `FontType.抖音美好体` | Subtitle font |
| `subtitle_color` | tuple | `(1, 0.749, 0.09)` | Subtitle RGB color (yellow) |
| `subtitle_size` | int | 15 | Subtitle size |
| `subtitle_position_y` | float | -0.73 | Subtitle Y position (-1 to 1) |

**Sources:** [backend/core/services/jianying_draft_service.py:63-103]()

---

### generate_draft Workflow

```mermaid
flowchart TD
    Start["generate_draft(project_name, video_files, ...)"]
    
    Validate["Validate Parameters:<br/>- video_files not empty<br/>- All video files exist<br/>- Background music exists (if provided)<br/>- Subtitles count matches videos"]
    
    ValidateError["Raise ValueError or FileNotFoundError"]
    
    DefaultSubtitles["If subtitles is None:<br/>subtitles = [''] * len(video_files)"]
    
    CreateDraft["script = draft_folder.create_draft(<br/>project_name, width, height, allow_replace)"]
    
    AddTracks["Add three tracks:<br/>- draft.TrackType.audio<br/>- draft.TrackType.video<br/>- draft.TrackType.text"]
    
    CheckMusic{"background_music<br/>provided?"}
    
    AddMusic["_add_background_music(script, background_music, options)"]
    
    AddVideos["_add_video_segments(script, video_files, subtitles, options)"]
    
    Save["script.save()"]
    
    LogSuccess["logger.info('剪映草稿生成成功')"]
    
    Return["Return draft_path:<br/>os.path.join(draft_folder_path, project_name)"]
    
    Error["Catch Exception:<br/>logger.error()<br/>Raise Exception"]
    
    Start --> Validate
    Validate -->|"Invalid"| ValidateError
    Validate -->|"Valid"| DefaultSubtitles
    DefaultSubtitles --> CreateDraft
    CreateDraft --> AddTracks
    AddTracks --> CheckMusic
    CheckMusic -->|"Yes"| AddMusic
    CheckMusic -->|"No"| AddVideos
    AddMusic --> AddVideos
    AddVideos --> Save
    Save --> LogSuccess
    LogSuccess --> Return
    
    CreateDraft -.->|"Error"| Error
    AddMusic -.->|"Error"| Error
    AddVideos -.->|"Error"| Error
    Save -.->|"Error"| Error
```

**Sources:** [backend/core/services/jianying_draft_service.py:104-156]()

---

## Video and Subtitle Processing

### _add_video_segments Method

This private method iterates through video files and adds them to the video track with corresponding subtitles.

```mermaid
flowchart TD
    Start["_add_video_segments(script, video_files, subtitles, options)"]
    
    ExtractOptions["Extract options:<br/>- add_intro_animation<br/>- intro_type<br/>- subtitle_font/color/size/position_y"]
    
    InitVars["current_start_time = tim('0s')<br/>previous_segment = None"]
    
    Loop{"For each<br/>(video_file, subtitle_text)<br/>in zip"}
    
    GetMaterial["video_material = draft.VideoMaterial(video_file)<br/>video_duration = video_material.duration"]
    
    CreateTimerange["timerange = trange(current_start_time, video_duration)"]
    
    CreateSegment["video_segment = draft.VideoSegment(video_file, timerange)"]
    
    CheckFirst{"i == 0 and<br/>add_intro?"}
    
    AddIntro["video_segment.add_animation(intro_type)"]
    
    AddToTrack["script.add_segment(video_segment)"]
    
    CheckSubtitle{"subtitle_text<br/>not empty?"}
    
    AddSubtitle["_add_subtitle(script, subtitle_text, timerange, ...)"]
    
    UpdateVars["previous_segment = video_segment<br/>current_start_time = timerange.end"]
    
    LogError["logger.error('添加视频片段失败')<br/>Raise Exception"]
    
    End["End"]
    
    Start --> ExtractOptions
    ExtractOptions --> InitVars
    InitVars --> Loop
    Loop -->|"Next video"| GetMaterial
    GetMaterial --> CreateTimerange
    CreateTimerange --> CreateSegment
    CreateSegment --> CheckFirst
    CheckFirst -->|"Yes"| AddIntro
    CheckFirst -->|"No"| AddToTrack
    AddIntro --> AddToTrack
    AddToTrack --> CheckSubtitle
    CheckSubtitle -->|"Yes"| AddSubtitle
    CheckSubtitle -->|"No"| UpdateVars
    AddSubtitle --> UpdateVars
    UpdateVars --> Loop
    Loop -->|"Done"| End
    
    GetMaterial -.->|"Error"| LogError
    CreateSegment -.->|"Error"| LogError
```

**Key Implementation Details:**

1. **Sequential Timeline**: Videos are placed sequentially on the timeline. Each video starts where the previous one ended ([backend/core/services/jianying_draft_service.py:207-244]()).

2. **Intro Animation**: Only the first video receives an intro animation if `add_intro_animation` is True ([backend/core/services/jianying_draft_service.py:222-223]()).

3. **Material Duration**: The actual video duration is obtained from `VideoMaterial.duration` to ensure accurate timing ([backend/core/services/jianying_draft_service.py:212-213]()).

**Sources:** [backend/core/services/jianying_draft_service.py:190-248]()

---

### _add_subtitle Method

This private method adds a subtitle text overlay to the text track.

```mermaid
flowchart TD
    Start["_add_subtitle(script, text, timerange, font, color, size, position_y)"]
    
    CreateSegment["text_segment = draft.TextSegment(<br/>text,<br/>timerange,<br/>font=font,<br/>style=TextStyle(...),<br/>clip_settings=ClipSettings(...))"]
    
    TextStyle["TextStyle:<br/>- color=color<br/>- size=size<br/>- align=1 (center)<br/>- auto_wrapping=True"]
    
    ClipSettings["ClipSettings:<br/>- transform_y=position_y"]
    
    AddSegment["script.add_segment(text_segment)"]
    
    LogSuccess["logger.debug('已添加字幕')"]
    
    Error["Catch Exception:<br/>logger.warning()<br/>(Continue without failing)"]
    
    Start --> CreateSegment
    CreateSegment --> TextStyle
    CreateSegment --> ClipSettings
    CreateSegment --> AddSegment
    AddSegment --> LogSuccess
    
    CreateSegment -.->|"Error"| Error
    AddSegment -.->|"Error"| Error
```

**Subtitle Configuration:**

- **Alignment**: Always centered (`align=1`) ([backend/core/services/jianying_draft_service.py:270]())
- **Auto-wrapping**: Enabled for long text ([backend/core/services/jianying_draft_service.py:271]())
- **Position**: `transform_y` parameter controls vertical position, default -0.73 places subtitles near bottom ([backend/core/services/jianying_draft_service.py:274]())
- **Error Handling**: Subtitle failures only log warnings and don't interrupt the main workflow ([backend/core/services/jianying_draft_service.py:283-285]())

**Sources:** [backend/core/services/jianying_draft_service.py:250-285]()

---

### _add_background_music Method

This private method adds background music with fade effects to the audio track.

**Implementation:** [backend/core/services/jianying_draft_service.py:158-188]()

The method:
1. Creates an `AudioSegment` with configurable volume
2. Applies fade-in and fade-out effects using `add_fade()`
3. Adds the segment to the script's audio track

**Note**: The current implementation uses a fixed duration of 5 seconds for the audio timerange ([backend/core/services/jianying_draft_service.py:174]()). The comment indicates this should be adjusted to match the total video duration in production usage.

**Error Handling**: Background music failures are logged as warnings but don't interrupt the draft generation process ([backend/core/services/jianying_draft_service.py:186-188]()).

**Sources:** [backend/core/services/jianying_draft_service.py:158-188]()

---

## Project Data Integration

### generate_from_project_data Method

This method provides a higher-level interface that accepts project scene data and transforms it into the format required by `generate_draft`.

#### Method Signature

[backend/core/services/jianying_draft_service.py:287-308]()

```python
def generate_from_project_data(
    project_name: str,
    scenes: List[Dict[str, Any]],
    background_music: str = None,
    **options
) -> str
```

#### Scene Data Structure

Each scene dictionary should contain:

| Field | Type | Description |
|-------|------|-------------|
| `video_urls` | List[str] or str | Video URL(s) or local file path(s) |
| `narration` | str | Narration text (used as subtitle) |
| `scene_number` | int/str | Scene identifier (used in warnings) |

---

### Data Transformation Workflow

```mermaid
flowchart TD
    Start["generate_from_project_data(project_name, scenes, ...)"]
    
    InitLists["video_files = []<br/>subtitles = []"]
    
    LoopScenes{"For each scene<br/>in scenes"}
    
    GetVideoUrls["video_urls = scene.get('video_urls', [])"]
    
    CheckEmpty{"video_urls<br/>empty?"}
    
    WarnSkip["logger.warning('场景没有视频URL，跳过')"]
    
    ExtractFirst["video_url = video_urls[0] if list else video_urls"]
    
    CheckDict{"video_url<br/>is dict?"}
    
    GetUrl["video_path = video_url.get('url', '')"]
    
    UseAsPath["video_path = video_url"]
    
    CheckAbs{"os.path.isabs<br/>(video_path)?"}
    
    BuildPath["storage_root = settings.STORAGE_ROOT<br/>video_dir = storage_root / 'video'<br/>path_list = video_path.split('/')[-2:]<br/>video_path = video_dir / path_list"]
    
    CheckExists{"os.path.exists<br/>(video_path)?"}
    
    WarnNotExist["logger.warning('视频文件不存在，跳过')"]
    
    AppendVideo["video_files.append(video_path)"]
    
    GetSubtitle["subtitle = scene.get('narration', '')<br/>subtitles.append(subtitle)"]
    
    CheckVideoFiles{"video_files<br/>empty?"}
    
    RaiseError["Raise ValueError('没有可用的视频文件')"]
    
    CallGenerate["return self.generate_draft(<br/>project_name,<br/>video_files,<br/>subtitles,<br/>background_music,<br/>**options)"]
    
    Start --> InitLists
    InitLists --> LoopScenes
    LoopScenes -->|"Next"| GetVideoUrls
    GetVideoUrls --> CheckEmpty
    CheckEmpty -->|"Yes"| WarnSkip
    CheckEmpty -->|"No"| ExtractFirst
    WarnSkip --> LoopScenes
    ExtractFirst --> CheckDict
    CheckDict -->|"Yes"| GetUrl
    CheckDict -->|"No"| UseAsPath
    GetUrl --> CheckAbs
    UseAsPath --> CheckAbs
    CheckAbs -->|"Yes"| CheckExists
    CheckAbs -->|"No"| BuildPath
    BuildPath --> CheckExists
    CheckExists -->|"No"| WarnNotExist
    CheckExists -->|"Yes"| AppendVideo
    WarnNotExist --> LoopScenes
    AppendVideo --> GetSubtitle
    GetSubtitle --> LoopScenes
    LoopScenes -->|"Done"| CheckVideoFiles
    CheckVideoFiles -->|"Yes"| RaiseError
    CheckVideoFiles -->|"No"| CallGenerate
```

**Key Transformations:**

1. **URL/Path Resolution**: Video URLs can be provided as strings, dicts with 'url' key, or lists. The method handles all formats ([backend/core/services/jianying_draft_service.py:313-326]()).

2. **Relative Path Handling**: Relative paths are converted to absolute paths using `settings.STORAGE_ROOT/video` as the base directory ([backend/core/services/jianying_draft_service.py:329-334]()).

3. **File Validation**: Each video file is validated for existence. Missing files are skipped with warnings rather than causing complete failure ([backend/core/services/jianying_draft_service.py:336-338]()).

4. **Narration Extraction**: The `narration` field from each scene becomes the subtitle text ([backend/core/services/jianying_draft_service.py:342-344]()).

**Sources:** [backend/core/services/jianying_draft_service.py:287-358]()

---

## Error Handling and Validation

### Validation Rules

The service implements multiple layers of validation:

| Validation Type | Check | Exception | Line Reference |
|----------------|-------|-----------|----------------|
| Empty video list | `if not video_files` | `ValueError` | [backend/core/services/jianying_draft_service.py:105-106]() |
| File existence | `os.path.exists(video_file)` | `FileNotFoundError` | [backend/core/services/jianying_draft_service.py:109-111]() |
| Music existence | `os.path.exists(background_music)` | `FileNotFoundError` | [backend/core/services/jianying_draft_service.py:114-115]() |
| Subtitle count | `len(subtitles) != len(video_files)` | `ValueError` | [backend/core/services/jianying_draft_service.py:118-121]() |
| No valid videos | `if not video_files` (after processing) | `ValueError` | [backend/core/services/jianying_draft_service.py:346-347]() |

### Error Handling Strategy

```mermaid
flowchart TD
    Operation["Operation (e.g., add_segment)"]
    
    TryBlock["Try block execution"]
    
    Success["Operation succeeds"]
    
    Error["Exception raised"]
    
    CheckCritical{"Critical<br/>operation?"}
    
    LogError["logger.error()<br/>with exc_info=True"]
    
    RaiseException["Re-raise Exception<br/>or raise new Exception"]
    
    LogWarning["logger.warning()"]
    
    Continue["Continue execution<br/>(graceful degradation)"]
    
    Operation --> TryBlock
    TryBlock --> Success
    TryBlock --> Error
    Error --> CheckCritical
    CheckCritical -->|"Yes<br/>(video segment)"| LogError
    LogError --> RaiseException
    CheckCritical -->|"No<br/>(subtitle, music)"| LogWarning
    LogWarning --> Continue
```

**Critical vs. Non-Critical Operations:**

| Operation Type | Error Handling | Line Reference |
|---------------|----------------|----------------|
| Video segment addition | Log error and raise exception | [backend/core/services/jianying_draft_service.py:246-248]() |
| Draft creation | Log error and raise exception | [backend/core/services/jianying_draft_service.py:154-156]() |
| Subtitle addition | Log warning and continue | [backend/core/services/jianying_draft_service.py:283-285]() |
| Background music addition | Log warning and continue | [backend/core/services/jianying_draft_service.py:186-188]() |

This strategy ensures that:
- Core video functionality failures stop the process and report errors
- Enhancement features (subtitles, music) fail gracefully without breaking the entire draft generation

**Sources:** [backend/core/services/jianying_draft_service.py:104-156](), [backend/core/services/jianying_draft_service.py:186-188](), [backend/core/services/jianying_draft_service.py:246-248](), [backend/core/services/jianying_draft_service.py:283-285]()

---

## Supported File Formats

The service defines supported formats as class constants:

[backend/core/services/jianying_draft_service.py:32-36]()

```python
SUPPORTED_VIDEO_FORMATS = ('.mp4', '.mov', '.avi', '.mkv', '.flv', '.wmv')
SUPPORTED_SUBTITLE_FORMATS = ('.txt', '.srt')
```

**Note**: While these constants are defined, the current implementation does not enforce format validation. The `pyJianYingDraft` library handles format compatibility internally.

**Sources:** [backend/core/services/jianying_draft_service.py:32-36]()

---

## Usage Example

### Basic Usage with Direct File Paths

```python
from core.services.jianying_draft_service import JianyingDraftGenerator

# Initialize service
generator = JianyingDraftGenerator()

# Generate draft from video files
draft_path = generator.generate_draft(
    project_name="My Video Project",
    video_files=[
        "/path/to/video1.mp4",
        "/path/to/video2.mp4",
        "/path/to/video3.mp4"
    ],
    subtitles=[
        "Scene 1 narration text",
        "Scene 2 narration text",
        "Scene 3 narration text"
    ],
    background_music="/path/to/music.mp3",
    music_volume=0.5
)

print(f"Draft created at: {draft_path}")
```

### Usage with Project Scene Data

```python
# Generate from project scenes (typical usage in the platform)
scenes = [
    {
        "scene_number": 1,
        "video_urls": ["storage/video/project_123/scene_1.mp4"],
        "narration": "Introduction scene"
    },
    {
        "scene_number": 2,
        "video_urls": ["storage/video/project_123/scene_2.mp4"],
        "narration": "Main content scene"
    }
]

draft_path = generator.generate_from_project_data(
    project_name="Project_123_Draft",
    scenes=scenes,
    add_intro_animation=True,
    subtitle_color=(1, 1, 1)  # White subtitles
)
```

**Sources:** [backend/core/services/jianying_draft_service.py:63-358]()

---

## Integration Points

### With Django Settings

The service reads configuration from Django settings:

- `JIANYING_DRAFT_FOLDER`: Draft output directory ([backend/config/settings/development.py:37]())
- `STORAGE_ROOT`: Base directory for resolving relative video paths ([backend/core/services/jianying_draft_service.py:331]())

### With pyJianYingDraft Library

The service acts as a facade over the `pyJianYingDraft` library, providing:

1. **Simplified API**: Abstracts complex pyJianYingDraft operations into simple method calls
2. **Error Handling**: Adds comprehensive validation and error handling
3. **Django Integration**: Integrates with Django settings and logging
4. **Scene Data Processing**: Handles the transformation from platform scene data to pyJianYingDraft format

For detailed information about the pyJianYingDraft library usage, see [pyJianYingDraft Library Usage](#7.2).

### With Draft Generation Workflow

This service is typically invoked by:
- Celery tasks for asynchronous draft generation
- Django API endpoints for on-demand draft creation
- Project completion workflows

For the complete workflow from API call to draft generation, see [Draft Generation Workflow](#7.3).

**Sources:** [backend/core/services/jianying_draft_service.py:1-359](), [backend/config/settings/development.py:37]()

---

# Page: pyJianYingDraft Library Usage

# pyJianYingDraft Library Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/core/utils/jianying copy.py](backend/core/utils/jianying copy.py)
- backend/core/utils/jianying.py
- pyproject.toml

</details>



## Purpose and Scope

This document provides technical documentation for the **pyJianYingDraft** Python library and how the AI Story platform uses it to programmatically create JianyingPro video editing draft projects. The library provides a programmatic interface to construct multi-track video editing projects with audio, video, text, effects, and transitions.

For information about the high-level service that orchestrates draft generation, see [JianyingDraftGenerator Service](#7.1). For the complete end-to-end workflow from video generation to draft creation, see [Draft Generation Workflow](#7.3).

Sources: [backend/core/utils/jianying.py:1-122](), [pyproject.toml:25]()

---

## Library Overview

The **pyJianYingDraft** library (version 0.2.5+) is a third-party Python package that generates native JianyingPro (剪映专业版) project files. The library provides an object-oriented API for constructing video editing projects without directly manipulating JSON structures.

**Key Library Components:**

| Component | Purpose |
|-----------|---------|
| `DraftFolder` | Manages the draft storage location and draft creation |
| `Script` | Represents a complete draft project with tracks and timeline |
| `TrackType` | Enum for track types (audio, video, text, sticker, effect) |
| `*Segment` | Represents a clip on a track (AudioSegment, VideoSegment, TextSegment) |
| `*Material` | Represents source media files (VideoMaterial, AudioMaterial) |
| `trange()` / `tim()` | Time utilities for defining segment placement and duration |
| `IntroType` / `TransitionType` | Enums for animations and transitions |
| `ClipSettings` | Controls segment positioning, scale, and transform |
| `TextStyle` | Controls text appearance (color, size, alignment) |

Sources: [backend/core/utils/jianying.py:1-5](), [backend/core/utils/jianying copy.py:1-5]()

---

## Core Architecture

### Library Class Hierarchy

```mermaid
graph TB
    subgraph "Draft Management"
        DraftFolder["DraftFolder<br/>r'D:\JianyingPro Drafts'"]
        DraftFolder -->|"create_draft()"| Script["Script<br/>(Draft Project)"]
    end
    
    subgraph "Track Structure"
        Script -->|"add_track()"| AudioTrack["Track<br/>TrackType.audio"]
        Script -->|"add_track()"| VideoTrack["Track<br/>TrackType.video"]
        Script -->|"add_track()"| TextTrack["Track<br/>TrackType.text"]
    end
    
    subgraph "Media Materials"
        VideoMaterial["VideoMaterial<br/>(source file)"]
        AudioMaterial["AudioMaterial<br/>(source file)"]
        VideoMaterial -->|"duration property"| VideoDuration["Video Duration"]
    end
    
    subgraph "Segments (Clips)"
        AudioTrack -.->|"add_segment()"| AudioSegment["AudioSegment<br/>(audio clip)"]
        VideoTrack -.->|"add_segment()"| VideoSegment["VideoSegment<br/>(video clip)"]
        TextTrack -.->|"add_segment()"| TextSegment["TextSegment<br/>(subtitle clip)"]
        
        AudioSegment -->|"uses"| AudioMaterial
        VideoSegment -->|"uses"| VideoMaterial
    end
    
    subgraph "Effects & Settings"
        VideoSegment -->|"add_animation()"| IntroType["IntroType.斜切"]
        VideoSegment -->|"add_transition()"| TransitionType["TransitionType.信号故障"]
        TextSegment -->|"style parameter"| TextStyle["TextStyle<br/>(color/size/align)"]
        TextSegment -->|"clip_settings"| ClipSettings["ClipSettings<br/>(transform)"]
    end
    
    subgraph "Time Management"
        TimeRange["trange('0s', '5s')<br/>(start, duration)"]
        TimeValue["tim('1s')<br/>(time value)"]
        TimeRange -.-> AudioSegment
        TimeRange -.-> VideoSegment
        TimeRange -.-> TextSegment
    end
    
    Script -->|"save()"| OutputFiles["Draft Project Files<br/>(native format)"]
```

**Diagram: pyJianYingDraft Library Class Structure and Workflow**

This diagram illustrates how the library components relate. The workflow follows: create DraftFolder → create Script → add Tracks → create Materials → create Segments with time ranges → add effects → save.

Sources: [backend/core/utils/jianying.py:7-9, 46-56](), [backend/core/utils/jianying copy.py:7-16]()

---

## DraftFolder and Script Creation

### DraftFolder Initialization

The `DraftFolder` class manages the directory where JianyingPro stores draft projects. On Windows, this is typically `D:\JianyingPro Drafts`.

```python
draft_folder = draft.DraftFolder(r"D:\JianyingPro Drafts")
```

**Key Methods:**

| Method | Parameters | Purpose |
|--------|------------|---------|
| `create_draft()` | name, width, height, allow_replace | Creates a new draft project and returns a Script object |

Sources: [backend/core/utils/jianying.py:8](), [backend/core/utils/jianying copy.py:7]()

### Script Creation

The `Script` object represents a complete draft project with defined resolution.

```python
script = draft_folder.create_draft(
    "多视频拼接+对应字幕2",  # Draft name
    1080,                      # Width in pixels
    1920,                      # Height in pixels
    allow_replace=True         # Overwrite if exists
)
```

**Common Resolutions:**
- **Portrait (9:16)**: 1080×1920 (typical for short-form vertical video)
- **Landscape (16:9)**: 1920×1080 (typical for YouTube/traditional video)

Sources: [backend/core/utils/jianying.py:46](), [backend/core/utils/jianying copy.py:13]()

---

## Track Management

### Adding Tracks

Tracks represent layers in the video editing timeline. Each track type holds specific kinds of content.

```python
script.add_track(draft.TrackType.audio)   # Audio track
script.add_track(draft.TrackType.video)   # Video track
script.add_track(draft.TrackType.text)    # Text/subtitle track
```

**Track Types:**

| TrackType | Content | Common Use |
|-----------|---------|------------|
| `audio` | Audio clips, background music | Background music, narration |
| `video` | Video clips, images, stickers | Main video content |
| `text` | Text overlays, subtitles | Subtitles, captions, titles |
| `sticker` | Sticker/GIF overlays | Decorative elements |
| `effect` | Visual effects | Filters, effects |

**Method Chaining:**

The library supports method chaining for concise track creation:

```python
script.add_track(draft.TrackType.audio) \
      .add_track(draft.TrackType.video) \
      .add_track(draft.TrackType.text)
```

Sources: [backend/core/utils/jianying.py:49](), [backend/core/utils/jianying copy.py:16]()

---

## Time Management

### Time Range Functions

The library provides two helper functions for time management:

**`trange(start, duration)`** - Creates a time range for segment placement

| Parameter | Type | Description |
|-----------|------|-------------|
| start | string or Time | Start time (e.g., "0s", "2.5s") or Time object |
| duration | string or Time | Duration length (e.g., "5s", "10.3s") |

**`tim(value)`** - Creates a Time object from a string

| Parameter | Type | Description |
|-----------|------|-------------|
| value | string | Time value (e.g., "1s", "2.5s") |

### Time Range Usage Patterns

```mermaid
graph LR
    subgraph "Pattern 1: Fixed Times"
        P1A["trange('0s', '5s')"] --> P1B["Segment: 0s → 5s<br/>(5s duration)"]
    end
    
    subgraph "Pattern 2: Sequential Placement"
        P2A["segment1.end"] --> P2B["trange(segment1.end, duration)"]
        P2B --> P2C["Segment placed after segment1"]
    end
    
    subgraph "Pattern 3: Material Duration"
        P3A["video_material.duration"] --> P3B["trange(start, video_material.duration)"]
        P3B --> P3C["Segment uses full material length"]
    end
    
    subgraph "Pattern 4: Dynamic Accumulation"
        P4A["current_start_time = tim('0s')"] --> P4B["trange(current_start_time, duration)"]
        P4B --> P4C["current_start_time = timerange.end"]
        P4C --> P4D["Loop for next segment"]
        P4D --> P4B
    end
```

**Diagram: Time Range Usage Patterns in Segment Placement**

Sources: [backend/core/utils/jianying.py:4, 53, 69, 109](), [backend/core/utils/jianying copy.py:4, 20, 26, 32]()

---

## Materials (Source Media)

### VideoMaterial and AudioMaterial

Material objects represent source media files. They provide metadata like duration without creating segments.

**VideoMaterial Creation:**

```python
video_material = draft.VideoMaterial(video_file)
video_duration = video_material.duration  # Get duration in seconds
```

**Common Use Cases:**

1. **Duration Extraction**: Get material duration before creating segments
2. **Material Reuse**: Reference the same material in multiple segments
3. **Duration-Based Placement**: Use material duration to calculate time ranges

### Material vs Direct Path

Segments can be created two ways:

**Method 1: Direct Path (Convenient)**
```python
video_segment = draft.VideoSegment(
    os.path.join(video_path, 'video.mp4'),
    trange("0s", "4.2s")
)
```

**Method 2: Material Object (When Metadata Needed)**
```python
gif_material = draft.VideoMaterial(os.path.join(asset_dir, 'sticker.gif'))
gif_segment = draft.VideoSegment(
    gif_material,
    trange(previous_segment.end, gif_material.duration)
)
```

Sources: [backend/core/utils/jianying.py:64-66](), [backend/core/utils/jianying copy.py:30-32]()

---

## Segments (Timeline Clips)

### AudioSegment

Represents an audio clip on the audio track.

**Constructor Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| material | string or AudioMaterial | Yes | Path to audio file or Material object |
| target_timerange | TimeRange | Yes | Position and duration on timeline |
| volume | float | No | Volume level (0.0 to 1.0, default 1.0) |

**Methods:**

| Method | Parameters | Description |
|--------|------------|-------------|
| `add_fade()` | fade_in, fade_out | Add fade-in/fade-out effects (e.g., "1s", "0.5s") |

**Example:**

```python
audio_segment = draft.AudioSegment(
    os.path.join(tutorial_asset_dir, 'audio.mp3'),
    trange("0s", "5s"),
    volume=0.6  # 60% volume
)
audio_segment.add_fade("1s", "0s")  # 1s fade-in, no fade-out
script.add_segment(audio_segment)
```

Sources: [backend/core/utils/jianying.py:52-56](), [backend/core/utils/jianying copy.py:19-22]()

### VideoSegment

Represents a video clip on the video track.

**Constructor Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| material | string or VideoMaterial | Yes | Path to video file or Material object |
| target_timerange | TimeRange | Yes | Position and duration on timeline |

**Methods:**

| Method | Parameters | Description |
|--------|------------|-------------|
| `add_animation()` | intro_type | Add entrance animation (e.g., IntroType.斜切) |
| `add_transition()` | transition_type | Add transition to next clip (e.g., TransitionType.信号故障) |
| `add_background_filling()` | effect, blur_level | Add background filling effect |

**Animation Types (IntroType):**
- `IntroType.斜切` - Diagonal slice entrance
- Plus many other entrance animations available

**Transition Types (TransitionType):**
- `TransitionType.信号故障` - Signal glitch transition
- Plus many other transitions available

**Example:**

```python
video_segment = draft.VideoSegment(
    video_file,
    trange(current_start_time, segment_duration)
)

# Add entrance animation (first clip only)
if i == 0:
    video_segment.add_animation(IntroType.斜切)

# Add transition to next clip
video_segment.add_transition(TransitionType.信号故障)

script.add_segment(video_segment)
```

Sources: [backend/core/utils/jianying.py:72-79](), [backend/core/utils/jianying copy.py:25-36]()

### TextSegment

Represents a text overlay or subtitle on the text track.

**Constructor Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| text | string | Yes | Text content to display |
| target_timerange | TimeRange | Yes | Position and duration on timeline |
| font | FontType | No | Font selection (e.g., FontType.抖音美好体) |
| style | TextStyle | No | Text styling (color, size, alignment) |
| clip_settings | ClipSettings | No | Position and transform settings |

**TextStyle Properties:**

| Property | Type | Description |
|----------|------|-------------|
| color | tuple(float, float, float) | RGB color (0.0-1.0 for each channel) |
| size | int | Font size |
| align | int | Text alignment (0=left, 1=center, 2=right) |
| auto_wrapping | bool | Enable automatic text wrapping |

**ClipSettings Properties:**

| Property | Type | Description |
|----------|------|-------------|
| transform_x | float | Horizontal position (-1.0 to 1.0) |
| transform_y | float | Vertical position (-1.0 to 1.0) |
| scale | float | Scale factor |

**Methods:**

| Method | Parameters | Description |
|--------|------------|-------------|
| `add_animation()` | intro_type, duration | Add text entrance animation |
| `add_effect()` | effect_id | Add text effect (e.g., fancy text style) |
| `add_bubble()` | bubble_id, variant_id | Add text bubble/background |

**Example:**

```python
text_segment = draft.TextSegment(
    subtitle_text,
    timerange,
    font=draft.FontType.抖音美好体,
    style=draft.TextStyle(
        color=(1, 0.749, 0.09),  # Yellow color
        size=15,
        align=1,                  # Center alignment
        auto_wrapping=True
    ),
    clip_settings=draft.ClipSettings(
        transform_y=-0.73  # Position at bottom of screen
    )
)

# Add text effect
text_segment.add_effect("7296357486490144036")

script.add_segment(text_segment)
```

Sources: [backend/core/utils/jianying.py:86-105](), [backend/core/utils/jianying copy.py:42-51]()

---

## Multi-Video Assembly Workflow

### Sequential Video Concatenation Pattern

The codebase demonstrates a common pattern for assembling multiple video clips with synchronized subtitles:

```mermaid
graph TD
    Start["Initialize Script<br/>add tracks"] --> InitTime["current_start_time = tim('0s')"]
    InitTime --> Loop{For Each<br/>Video File}
    
    Loop -->|Next Video| LoadMaterial["video_material = VideoMaterial(file)<br/>video_duration = material.duration"]
    LoadMaterial --> CalcRange["timerange = trange(<br/>current_start_time,<br/>video_duration)"]
    CalcRange --> CreateVideo["video_segment = VideoSegment(<br/>file, timerange)"]
    CreateVideo --> CheckFirst{First Video?}
    CheckFirst -->|Yes| AddAnim["video_segment.add_animation(<br/>IntroType.斜切)"]
    CheckFirst -->|No| SkipAnim["Skip animation"]
    AddAnim --> AddToScript["script.add_segment(<br/>video_segment)"]
    SkipAnim --> AddToScript
    
    AddToScript --> GetSubtitle["subtitle_text = get_video_subtitle(<br/>video_file)"]
    GetSubtitle --> CreateText["text_segment = TextSegment(<br/>subtitle_text, timerange,<br/>font, style, clip_settings)"]
    CreateText --> AddText["script.add_segment(<br/>text_segment)"]
    
    AddText --> UpdateTime["current_start_time = timerange.end"]
    UpdateTime --> Loop
    
    Loop -->|Done| SaveScript["script.save()"]
    SaveScript --> End["Draft Files Created"]
```

**Diagram: Multi-Video Assembly Workflow with Synchronized Subtitles**

This pattern demonstrates:
1. **Sequential Placement**: Each video starts where the previous one ended
2. **Duration Extraction**: Using `VideoMaterial.duration` to get exact length
3. **Synchronized Subtitles**: Text segments use same `timerange` as video
4. **Conditional Effects**: First video gets entrance animation
5. **Time Accumulation**: `current_start_time` tracks the next available position

Sources: [backend/core/utils/jianying.py:60-109]()

---

## Complete Usage Example

### End-to-End Draft Creation

The following table shows a complete example from [backend/core/utils/jianying.py:1-122]():

| Step | Code | Purpose |
|------|------|---------|
| **1. Setup** | `draft_folder = draft.DraftFolder(...)` | Initialize draft storage location |
| **2. Create Draft** | `script = draft_folder.create_draft(...)` | Create new project with resolution |
| **3. Add Tracks** | `script.add_track(TrackType.audio/video/text)` | Set up timeline tracks |
| **4. Add Background Music** | `AudioSegment(...).add_fade(...)` | Create audio with fade effects |
| **5. Load Videos** | `video_files = sorted(os.listdir(...))` | Get video files in order |
| **6. Loop Videos** | `for video_file in video_files:` | Process each video sequentially |
| **7. Extract Duration** | `video_material = VideoMaterial(file)` | Get video metadata |
| **8. Calculate Timing** | `timerange = trange(start, duration)` | Determine segment placement |
| **9. Create Video Segment** | `VideoSegment(file, timerange)` | Add video to timeline |
| **10. Add Animation** | `video_segment.add_animation(IntroType.斜切)` | First video entrance effect |
| **11. Get Subtitle** | `subtitle_text = get_video_subtitle(file)` | Retrieve subtitle text |
| **12. Create Text Segment** | `TextSegment(text, timerange, ...)` | Add subtitle overlay |
| **13. Update Timing** | `current_start_time = timerange.end` | Advance timeline position |
| **14. Save** | `script.save()` | Write draft files to disk |

### Key Implementation Details

**Time Continuity:**
- Each segment's start time is the previous segment's end time
- No gaps or overlaps in the timeline
- `timerange.end` property provides the next start position

**Material Path Management:**
- Supports absolute paths to media files
- Works with any supported video format (.mp4, .mov, .avi, etc.)
- Automatically handles file metadata extraction

**Effect Ordering:**
- Animations added to video segments before adding to script
- Text effects added to text segments before adding to script
- Transitions added to the **preceding** segment, not the following one

Sources: [backend/core/utils/jianying.py:1-122]()

---

## Common Patterns and Best Practices

### Pattern 1: Conditional First-Video Effects

```python
for i, video_file in enumerate(video_files):
    video_segment = draft.VideoSegment(video_file, timerange)
    
    # Only first video gets entrance animation
    if i == 0:
        video_segment.add_animation(IntroType.斜切)
    
    script.add_segment(video_segment)
```

Sources: [backend/core/utils/jianying.py:75-79]()

### Pattern 2: Synchronized Multi-Track Content

```python
# Same timerange for video and subtitle
timerange = trange(current_start_time, segment_duration)

video_segment = draft.VideoSegment(video_file, timerange)
script.add_segment(video_segment)

text_segment = draft.TextSegment(subtitle_text, timerange, ...)
script.add_segment(text_segment)
```

This ensures subtitle appears exactly during its corresponding video.

Sources: [backend/core/utils/jianying.py:69-105]()

### Pattern 3: Dynamic Duration Handling

```python
video_material = draft.VideoMaterial(video_file)
video_duration = video_material.duration  # Get actual duration

# Use actual duration, not hardcoded value
timerange = trange(current_start_time, video_duration)
```

This adapts to videos of any length without manual configuration.

Sources: [backend/core/utils/jianying.py:64-69]()

### Pattern 4: Method Chaining for Brevity

```python
script.add_segment(audio_segment) \
      .add_segment(video_segment) \
      .add_segment(gif_segment)
```

Sources: [backend/core/utils/jianying copy.py:39]()

---

## Library Integration Points

### Integration with AI Story Platform

The AI Story platform uses pyJianYingDraft through the `JianyingDraftService` class (see [JianyingDraftGenerator Service](#7.1)), which:

1. Extracts video URLs and subtitles from `ProjectStage.output_data`
2. Downloads videos to local storage
3. Uses pyJianYingDraft to assemble the draft:
   - Creates DraftFolder with configured path
   - Creates Script with portrait resolution (1080×1920)
   - Adds audio/video/text tracks
   - Iterates through scenes to create video and text segments
   - Applies effects and styling
4. Saves the draft to disk
5. Returns the draft path to the user

**Key Configuration Points:**

| Configuration | Source | Purpose |
|---------------|--------|---------|
| Draft folder path | Django settings / environment | Where JianyingPro stores drafts |
| Video storage path | Django MEDIA_ROOT | Where downloaded videos are stored |
| Audio assets path | Configured in service | Background music files |
| Resolution | Project settings | Default 1080×1920 for portrait video |

Sources: [backend/core/utils/jianying.py:8-12]()

---

## Error Handling Considerations

### File Path Validation

```python
# Check video files exist
if not video_files:
    raise ValueError(f"在目录 {video_path} 中未找到任何支持的视频文件")
```

**Common Issues:**
- Missing source video files
- Incorrect file paths (especially on Windows with drive letters)
- Unsupported video formats
- Draft folder doesn't exist or lacks write permissions

Sources: [backend/core/utils/jianying.py:42-43]()

### Time Range Validation

**Potential Issues:**
- Start time exceeds material duration
- Negative duration values
- Overlapping segments on same track
- Time continuity errors in sequential placement

**Best Practice:** Always use material duration when available:
```python
video_material = draft.VideoMaterial(video_file)
timerange = trange(start, video_material.duration)  # Safe
```

---

## Supported Media Formats

### Video Formats

```python
SUPPORTED_VIDEO_FORMATS = ('.mp4', '.mov', '.avi', '.mkv', '.flv', '.wmv')
```

Sources: [backend/core/utils/jianying.py:15]()

### Audio Formats

Common formats supported:
- `.mp3` - Most common
- `.wav` - Uncompressed
- `.m4a` - AAC audio

### Text/Subtitle Formats

```python
SUPPORTED_SUBTITLE_FORMATS = ('.txt', '.srt')
```

Sources: [backend/core/utils/jianying.py:17]()

---

## Summary

The pyJianYingDraft library provides a clean, object-oriented API for programmatically creating JianyingPro video editing projects. Key takeaways:

| Concept | Implementation |
|---------|----------------|
| **Project Structure** | DraftFolder → Script → Tracks → Segments |
| **Time Management** | `trange()` for placement, `tim()` for values, `.end` for continuity |
| **Media Handling** | Material objects for metadata, direct paths for convenience |
| **Effect Application** | Add animations/transitions before adding segments to script |
| **Multi-Video Assembly** | Loop pattern with time accumulation and synchronized subtitles |
| **Integration** | Used by JianyingDraftService to export AI-generated content |

The library's design separates timeline structure (tracks), content (segments), and effects, enabling flexible video assembly while maintaining type safety and clarity.

Sources: [backend/core/utils/jianying.py:1-122](), [backend/core/utils/jianying copy.py:1-54](), [pyproject.toml:25]()

---

# Page: Draft Generation Workflow

# Draft Generation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/projects/views.py
- backend/config/settings/development.py
- backend/core/services/jianying_draft_service.py
- frontend/src/components/projects/JianyingDraftButton.vue

</details>



## Purpose and Scope

This document describes the end-to-end workflow for generating JianyingPro draft projects from completed video generation stages. It covers the API endpoint that triggers draft generation, the Celery task orchestration, data extraction from project stages, and the invocation of the draft generation service.

For detailed information about the `JianyingDraftGenerator` service class and its methods, see [7.1](#7.1). For information about how the pyJianYingDraft library is used to construct draft files, see [7.2](#7.2).

---

## Workflow Overview

The draft generation workflow begins when a user requests a JianyingPro draft for a completed project. The system validates that the `video_generation` stage is complete, extracts video URLs and narration text from the stage's output data, and uses the `JianyingDraftGenerator` service to construct a native JianyingPro project file.

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Button as "JianyingDraftButton.vue"
    participant API as "ProjectViewSet<br/>generate_jianying_draft"
    participant Task as "Celery Task<br/>generate_jianying_draft"
    participant Service as "JianyingDraftGenerator"
    participant PyJY as "pyJianYingDraft<br/>Library"
    participant FS as "File System<br/>Draft Folder"
    
    User->>Button: "Click Generate Draft"
    Button->>API: "POST /api/v1/projects/{id}/generate_jianying_draft/"
    
    API->>API: "Validate video_generation<br/>stage completed"
    API->>Task: "Enqueue Celery Task<br/>(project_id, user_id, options)"
    API-->>Button: "{task_id, channel}"
    
    Task->>Task: "Retrieve Project<br/>and video_generation stage"
    Task->>Task: "Extract scenes data<br/>(video_urls, narration_text)"
    Task->>Service: "generate_from_project_data<br/>(project_name, scenes, options)"
    
    Service->>Service: "Extract video_files<br/>and subtitles lists"
    Service->>Service: "Validate video files exist"
    Service->>PyJY: "create_draft<br/>(name, width, height)"
    Service->>PyJY: "add_track(audio/video/text)"
    
    loop "For Each Scene"
        Service->>PyJY: "VideoSegment(video_file, timerange)"
        Service->>PyJY: "TextSegment(subtitle, timerange)"
    end
    
    Service->>PyJY: "script.save()"
    PyJY->>FS: "Write Draft Files"
    
    Service-->>Task: "Return draft_path"
    Task->>Task: "Update Project.jianying_draft_path"
    Task-->>Button: "Publish Success via Redis Pub/Sub"
    Button->>User: "Display Success Message"
```

**Sources:** 
- [backend/apps/projects/views.py:662-731]()
- [backend/core/services/jianying_draft_service.py:287-358]()
- [frontend/src/components/projects/JianyingDraftButton.vue:147-184]()

---

## API Endpoint

### Route Definition

The draft generation endpoint is defined as a custom action on the `ProjectViewSet`:

- **URL:** `POST /api/v1/projects/{id}/generate_jianying_draft/`
- **Action Method:** `generate_jianying_draft`
- **Location:** [backend/apps/projects/views.py:662-731]()
- **Permission:** `IsAuthenticated`

### Request Format

The endpoint accepts an optional request body with customization parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `background_music` | string | No | None | Path to background music file |
| `draft_folder_path` | string | No | Settings value | Custom draft folder location |
| `music_volume` | float | No | 0.6 | Background music volume (0-1) |
| `add_intro_animation` | boolean | No | true | Add intro animation to first video |
| `subtitle_size` | integer | No | 15 | Subtitle font size |
| `width` | integer | No | 1080 | Video width in pixels |
| `height` | integer | No | 1920 | Video height in pixels (vertical) |

**Example Request:**

```json
{
  "background_music": "/path/to/music.mp3",
  "music_volume": 0.5,
  "add_intro_animation": true,
  "subtitle_size": 18,
  "width": 1080,
  "height": 1920
}
```

### Response Format

**Success Response (202 Accepted):**

```json
{
  "task_id": "celery-task-uuid",
  "channel": "ai_story:project:xxx:jianying_draft",
  "draft_path": "D:\\JianyingPro Drafts\\ProjectName"
}
```

**Error Response (400 Bad Request):**

```json
{
  "error": "视频生成阶段未完成，无法生成剪映草稿"
}
```

**Sources:** 
- [backend/apps/projects/views.py:662-731]()

---

## Pre-Validation Logic

Before launching the Celery task, the endpoint performs critical validation:

```mermaid
flowchart TD
    Start["POST /generate_jianying_draft/"] --> GetProject["project = self.get_object()"]
    GetProject --> QueryStage["video_stage = ProjectStage.objects.filter<br/>(project=project,<br/>stage_type='video_generation',<br/>status='completed').first()"]
    
    QueryStage --> CheckStage{"video_stage<br/>exists?"}
    CheckStage -->|No| Error400["Return 400:<br/>'视频生成阶段未完成'"]
    CheckStage -->|Yes| ExtractOptions["Extract Request Options:<br/>- background_music<br/>- draft_folder_path<br/>- music_volume<br/>- add_intro_animation<br/>- subtitle_size<br/>- width/height"]
    
    ExtractOptions --> FilterNone["Filter out None values<br/>from options dict"]
    FilterNone --> LaunchTask["task = generate_jianying_draft.delay<br/>(project_id, user_id,<br/>background_music, **options)"]
    LaunchTask --> BuildChannel["channel = 'ai_story:project:{id}:jianying_draft'"]
    BuildChannel --> Return202["Return 202 Accepted:<br/>{task_id, channel, draft_path}"]
```

**Key Validation Steps:**

1. **Project Retrieval**: Uses `self.get_object()` which enforces user ownership
2. **Stage Completion Check**: Queries `ProjectStage` for `video_generation` with `status='completed'`
3. **Option Extraction**: Pulls optional parameters from request body
4. **Option Filtering**: Removes `None` values to avoid overriding service defaults

**Sources:** 
- [backend/apps/projects/views.py:686-719]()

---

## Celery Task Architecture

### Task Definition

The Celery task `generate_jianying_draft` is imported and invoked at line 714:

```python
from apps.projects.tasks import generate_jianying_draft

task = generate_jianying_draft.delay(
    project_id=str(project.id),
    user_id=self.request.user.id,
    background_music=background_music,
    **options
)
```

### Task Signature

Based on the invocation, the task signature is:

```python
@shared_task(bind=True)
def generate_jianying_draft(
    self,
    project_id: str,
    user_id: int,
    background_music: str = None,
    **options
) -> dict:
    """
    Celery task for generating JianyingPro draft
    
    Args:
        project_id: UUID of the project
        user_id: ID of the requesting user
        background_music: Optional path to background music
        **options: Additional draft generation options
    
    Returns:
        dict: {
            "draft_path": str,
            "video_count": int,
            "status": "success"
        }
    """
```

### Task Execution Flow

```mermaid
graph TB
    Start["Task Starts"] --> GetProject["Retrieve Project and User<br/>from Database"]
    GetProject --> GetStage["stage = ProjectStage.objects.get<br/>(project=project,<br/>stage_type='video_generation')"]
    
    GetStage --> ExtractScenes["scenes = stage.output_data.get('scenes', [])"]
    ExtractScenes --> CheckScenes{"scenes<br/>not empty?"}
    CheckScenes -->|No| RaiseError["raise ValueError:<br/>'No scenes data'"]
    CheckScenes -->|Yes| InitService["generator = JianyingDraftGenerator<br/>(draft_folder_path)"]
    
    InitService --> CallService["draft_path = generator.generate_from_project_data<br/>(project.name, scenes,<br/>background_music, **options)"]
    CallService --> UpdateProject["project.jianying_draft_path = draft_path<br/>project.save()"]
    UpdateProject --> PublishSuccess["Publish Success to Redis Pub/Sub<br/>channel: 'ai_story:project:{id}:jianying_draft'"]
    PublishSuccess --> ReturnResult["return {<br/>'draft_path': draft_path,<br/>'video_count': len(scenes),<br/>'status': 'success'<br/>}"]
```

**Sources:** 
- [backend/apps/projects/views.py:684]()
- [backend/apps/projects/views.py:714-719]()

---

## Data Extraction from video_generation Stage

The task extracts scene data from the `output_data` field of the `video_generation` stage:

### Expected output_data Structure

```json
{
  "scenes": [
    {
      "scene_number": 1,
      "video_urls": [
        "http://example.com/video1.mp4"
      ],
      "narration": "Scene 1 narration text",
      "duration_seconds": 5.0
    },
    {
      "scene_number": 2,
      "video_urls": [
        "storage/video/project_id/scene_2.mp4"
      ],
      "narration": "Scene 2 narration text",
      "duration_seconds": 4.5
    }
  ],
  "total_duration": 9.5,
  "status": "completed"
}
```

### Scene Data Processing

The `JianyingDraftGenerator.generate_from_project_data` method processes each scene:

| Field | Usage | Processing Logic |
|-------|-------|------------------|
| `video_urls` | Video file path | Takes first URL if list, converts relative paths to absolute |
| `narration` | Subtitle text | Used as-is for TextSegment |
| `duration_seconds` | Timeline calculation | Used by pyJianYingDraft for timerange |
| `scene_number` | Ordering | Implicit via list order |

**Path Resolution Logic:**

```python
# From generate_from_project_data method
video_path = video_urls[0] if isinstance(video_urls, list) else video_urls

if not os.path.isabs(video_path):
    storage_root = getattr(settings, 'STORAGE_ROOT', '')
    video_dir = Path(storage_root) / 'video'
    path_list = video_path.split("/")[-2:]
    video_path = str(Path(video_dir, *path_list))
```

**Sources:** 
- [backend/core/services/jianying_draft_service.py:287-358]()
- [backend/core/services/jianying_draft_service.py:314-338]()

---

## Service Invocation

### Method Call Chain

```mermaid
graph LR
    Task["Celery Task"] -->|"generate_from_project_data<br/>(project_name, scenes, options)"| Service["JianyingDraftGenerator"]
    Service -->|"generate_draft<br/>(project_name, video_files,<br/>subtitles, options)"| ServiceInternal["JianyingDraftGenerator<br/>._add_video_segments"]
    ServiceInternal -->|"create_draft<br/>add_track<br/>add_segment"| PyJY["pyJianYingDraft<br/>Library"]
```

### generate_from_project_data Method

This is the primary entry point for the task:

**Location:** [backend/core/services/jianying_draft_service.py:287-358]()

**Responsibilities:**

1. **Extract video paths and subtitles** from scenes list
2. **Validate video files exist** on filesystem
3. **Convert relative paths** to absolute paths using `STORAGE_ROOT`
4. **Filter invalid scenes** that have missing video files
5. **Invoke generate_draft** with validated lists

**Key Implementation Details:**

```python
video_files = []
subtitles = []

for scene in scenes:
    video_urls = scene.get('video_urls', [])
    if not video_urls:
        logger.warning(f"Scene {scene.get('scene_number', '?')} has no video URL, skipping")
        continue
    
    # Process video URL
    video_url = video_urls[0] if isinstance(video_urls, list) else video_urls
    
    # Convert to local path
    if not os.path.isabs(video_path):
        storage_root = getattr(settings, 'STORAGE_ROOT', '')
        video_dir = Path(storage_root) / 'video'
        path_list = video_path.split("/")[-2:]
        video_path = str(Path(video_dir, *path_list))
    
    if not os.path.exists(video_path):
        logger.warning(f"Video file does not exist: {video_path}, skipping")
        continue
    
    video_files.append(video_path)
    subtitles.append(scene.get('narration', ''))
```

**Sources:** 
- [backend/core/services/jianying_draft_service.py:308-350]()

---

## Frontend Integration

### JianyingDraftButton Component

The frontend component provides the user interface for triggering draft generation:

**Location:** [frontend/src/components/projects/JianyingDraftButton.vue]()

```mermaid
stateDiagram-v2
    [*] --> Idle: "Component Mounted"
    Idle --> Validating: "User Clicks Button"
    
    Validating --> Idle: "Cannot Generate<br/>(project not completed)"
    Validating --> Calling: "canGenerate = true"
    
    Calling --> Waiting: "API Call Sent<br/>Progress Modal Opened"
    Waiting --> Success: "Task Completes<br/>(draft_path received)"
    Waiting --> Failed: "Error Received"
    
    Success --> AutoClose: "Display Success<br/>2 second delay"
    AutoClose --> Idle: "Modal Closed"
    
    Failed --> Idle: "User Closes Modal"
```

### Component Methods

**handleGenerate Method:**

```javascript
async handleGenerate() {
  try {
    this.isGenerating = true;
    this.progress = 0;
    this.progressMessage = '准备生成...';
    
    // Open progress modal
    this.$refs.progressModal.showModal();
    
    // Call Vuex action
    const result = await this.generateJianyingDraft({
      projectId: this.projectId,
      options: this.options,
    });
    
    // Success handling
    if (result.draft_path) {
      this.draftPath = result.draft_path;
      this.videoCount = result.video_count;
      this.progress = 100;
      this.progressMessage = '生成完成！';
      
      // Auto-close after 2 seconds
      setTimeout(() => {
        this.closeProgressModal();
        this.isGenerating = false;
      }, 2000);
    }
  } catch (error) {
    this.isGenerating = false;
    this.errorMessage = error.response?.data?.error || error.message;
  }
}
```

**canGenerate Computed Property:**

The component validates the project state before enabling the button:

```javascript
canGenerate() {
  if (!this.project) return false;
  return this.project.status === 'completed' || this.project.status === 'processing';
}
```

**Sources:** 
- [frontend/src/components/projects/JianyingDraftButton.vue:147-184]()
- [frontend/src/components/projects/JianyingDraftButton.vue:132-137]()

---

## Error Handling

### Validation Errors

| Error | HTTP Status | Trigger Condition |
|-------|-------------|-------------------|
| "视频生成阶段未完成，无法生成剪映草稿" | 400 | `video_generation` stage not completed |
| "没有可用的视频文件" | ValueError | All scenes have missing/invalid video files |
| "视频文件列表不能为空" | ValueError | Empty `video_files` list passed to generator |

### File System Errors

| Error Type | Handling Strategy | Location |
|------------|-------------------|----------|
| `FileNotFoundError` | Skip scene with warning, continue | [jianying_draft_service.py:336-338]() |
| Draft folder creation failure | Raise exception | [jianying_draft_service.py:56]() |
| pyJianYingDraft save failure | Raise exception, caught by Celery | [jianying_draft_service.py:154-156]() |

### Celery Task Failures

When the task fails, Celery's `on_failure` callback is invoked:

```python
@shared_task(bind=True)
def generate_jianying_draft(self, ...):
    try:
        # Task logic
    except Exception as e:
        logger.error(f"Draft generation failed: {str(e)}", exc_info=True)
        # Publish error event to Redis channel
        channel = f"ai_story:project:{project_id}:jianying_draft"
        redis_client.publish(channel, json.dumps({
            "type": "error",
            "error": str(e)
        }))
        raise
```

**Sources:** 
- [backend/apps/projects/views.py:689-697]()
- [backend/core/services/jianying_draft_service.py:104-156]()

---

## Configuration

### Draft Folder Path

The draft folder location is configurable:

1. **API Request Parameter**: `draft_folder_path` in request body (highest priority)
2. **Django Settings**: `JIANYING_DRAFT_FOLDER` setting
3. **Default**: `~/Documents/JianyingPro Drafts`

**Settings Configuration:**

```python
# In settings/development.py
JIANYING_DRAFT_FOLDER = "D:\\JianyingPro Drafts"
```

**Service Initialization:**

```python
def __init__(self, draft_folder_path: str = None):
    if draft_folder_path:
        self.draft_folder_path = draft_folder_path
    else:
        self.draft_folder_path = getattr(
            settings,
            'JIANYING_DRAFT_FOLDER',
            os.path.expanduser('~/Documents/JianyingPro Drafts')
        )
    
    os.makedirs(self.draft_folder_path, exist_ok=True)
    self.draft_folder = draft.DraftFolder(self.draft_folder_path)
```

**Sources:** 
- [backend/config/settings/development.py:37]()
- [backend/core/services/jianying_draft_service.py:38-62]()

---

## Complete Data Flow Diagram

This diagram maps the complete data flow from database to draft files:

```mermaid
graph TB
    subgraph "Database Layer"
        Project["Project Model<br/>(name, status)"]
        Stage["ProjectStage Model<br/>(stage_type='video_generation',<br/>output_data.scenes)"]
    end
    
    subgraph "API Layer"
        Endpoint["generate_jianying_draft<br/>Action Method<br/>views.py:662"]
        Validation["Validate Stage Status<br/>views.py:689-697"]
    end
    
    subgraph "Task Layer"
        CeleryTask["generate_jianying_draft<br/>Celery Task<br/>tasks.py"]
        ExtractData["Extract scenes from<br/>output_data"]
    end
    
    subgraph "Service Layer"
        GenerateFromData["generate_from_project_data<br/>jianying_draft_service.py:287"]
        ValidatePaths["Validate & Convert<br/>Video Paths<br/>lines 314-338"]
        GenerateDraft["generate_draft<br/>lines 63-156"]
    end
    
    subgraph "pyJianYingDraft Layer"
        CreateDraft["DraftFolder.create_draft"]
        AddTracks["script.add_track<br/>(audio/video/text)"]
        AddSegments["VideoSegment<br/>TextSegment"]
        Save["script.save()"]
    end
    
    subgraph "File System"
        DraftFiles["D:\\JianyingPro Drafts\\<br/>ProjectName\\<br/>draft_content.json<br/>draft_info.json"]
    end
    
    Project --> Endpoint
    Stage --> Endpoint
    Endpoint --> Validation
    Validation --> CeleryTask
    CeleryTask --> ExtractData
    ExtractData --> GenerateFromData
    GenerateFromData --> ValidatePaths
    ValidatePaths --> GenerateDraft
    GenerateDraft --> CreateDraft
    CreateDraft --> AddTracks
    AddTracks --> AddSegments
    AddSegments --> Save
    Save --> DraftFiles
    DraftFiles -.->|"Update"| Project
```

**Sources:** 
- [backend/apps/projects/views.py:662-731]()
- [backend/core/services/jianying_draft_service.py:287-358]()
- [backend/core/services/jianying_draft_service.py:63-156]()

---

## Integration Points Summary

| Component | File Path | Key Method/Route | Purpose |
|-----------|-----------|------------------|---------|
| API Endpoint | `backend/apps/projects/views.py` | `generate_jianying_draft` (line 662) | Validates and launches task |
| Celery Task | `backend/apps/projects/tasks.py` | `generate_jianying_draft` | Orchestrates generation |
| Draft Service | `backend/core/services/jianying_draft_service.py` | `generate_from_project_data` (line 287) | Extracts and validates data |
| Draft Service | `backend/core/services/jianying_draft_service.py` | `generate_draft` (line 63) | Creates draft structure |
| Frontend Button | `frontend/src/components/projects/JianyingDraftButton.vue` | `handleGenerate` (line 147) | User interface trigger |
| Redis Pub/Sub | Celery task | Channel: `ai_story:project:{id}:jianying_draft` | Progress notifications |

**Sources:** 
- [backend/apps/projects/views.py:662-731]()
- [backend/core/services/jianying_draft_service.py:1-359]()
- [frontend/src/components/projects/JianyingDraftButton.vue:1-214]()

---

# Page: Configuration & Settings

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/config/settings/base.py
- backend/config/settings/development.py
- backend/core/services/jianying_draft_service.py

</details>



This page documents the configuration system for the AI Story platform, including Django settings, environment variables, Redis database allocation, and deployment configuration. The platform uses a hierarchical settings structure with base configuration and environment-specific overrides.

For detailed information about Django settings structure and installed apps, see [Django Settings Structure](#8.1). For Redis database allocation strategy, see [Redis Database Allocation](#8.2).

---

## Configuration Hierarchy

The AI Story platform uses Django's standard settings module pattern with a hierarchical configuration structure. Settings are organized into base configuration shared across all environments and environment-specific overrides.

```mermaid
graph TB
    subgraph "Configuration Layers"
        EnvVars["Environment Variables<br/>DJANGO_SECRET_KEY<br/>REDIS_HOST<br/>REDIS_PORT"]
        
        BaseSettings["base.py<br/>backend/config/settings/base.py<br/>Core Django Config<br/>Installed Apps<br/>Middleware<br/>REST Framework<br/>Celery<br/>Redis (5 DBs)"]
        
        DevSettings["development.py<br/>DEBUG=True<br/>CORS_ALLOW_ALL_ORIGINS=True<br/>CELERY_ALWAYS_EAGER=True<br/>JIANYING_DRAFT_FOLDER"]
        
        ProdSettings["production.py<br/>(Not shown in codebase)<br/>DEBUG=False<br/>Strict CORS<br/>Production DB"]
    end
    
    EnvVars -->|"os.getenv()"| BaseSettings
    BaseSettings -->|"from .base import *"| DevSettings
    BaseSettings -->|"from .base import *"| ProdSettings
    
    subgraph "Runtime Access"
        DjangoSettings["django.conf.settings<br/>Runtime Configuration Object"]
        DevSettings --> DjangoSettings
        ProdSettings --> DjangoSettings
    end
    
    subgraph "Code Usage Examples"
        JianyingService["JianyingDraftGenerator<br/>getattr(settings, 'JIANYING_DRAFT_FOLDER')"]
        StorageAccess["File Storage<br/>Path(settings.STORAGE_ROOT) / 'video'"]
        
        DjangoSettings --> JianyingService
        DjangoSettings --> StorageAccess
    end
```

**Sources:** [backend/config/settings/base.py:1-195](), [backend/config/settings/development.py:1-37](), [backend/core/services/jianying_draft_service.py:45-53]()

---

## Environment Variables

The platform reads configuration from environment variables to support containerized deployments and maintain separation between code and configuration.

| Variable | Purpose | Default | Usage |
|----------|---------|---------|-------|
| `DJANGO_SECRET_KEY` | Django cryptographic signing key | `'django-insecure-dev-key-change-in-production'` | [base.py:14]() |
| `REDIS_HOST` | Redis server hostname | `'localhost'` | [base.py:131]() |
| `REDIS_PORT` | Redis server port | `6379` | [base.py:132]() |
| `REDIS_PUBSUB_URL` | Redis Pub/Sub connection URL | `redis://localhost:6379/2` | [base.py:144]() |

Environment variables are accessed using `os.getenv()` with sensible defaults for development environments. Production deployments should set these via container orchestration, systemd environment files, or secret management systems.

**Sources:** [backend/config/settings/base.py:14](), [backend/config/settings/base.py:131-144]()

---

## Django Base Configuration

The base settings module defines core Django configuration shared across all environments.

### Installed Apps

The platform uses a modular app structure with clear separation between Django core, third-party packages, and local applications:

```python
# From base.py:19-43
INSTALLED_APPS = [
    # Django Core Apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-Party Apps
    'rest_framework',              # REST API framework
    'rest_framework_simplejwt',    # JWT authentication
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',                 # CORS handling
    'django_celery_beat',          # Periodic task scheduling
    'channels',                    # WebSocket support
    
    # Local Apps
    'apps.projects',   # Project management
    'apps.prompts',    # Prompt templates
    'apps.models',     # AI model providers
    'apps.content',    # Content generation
    'apps.users',      # User management
    'apps.mock_api',   # Mock API system
]
```

**Sources:** [backend/config/settings/base.py:18-43]()

### Middleware Stack

The middleware stack includes CORS support and Django defaults:

```mermaid
graph TD
    Request["HTTP Request"]
    
    Request --> M1["SecurityMiddleware"]
    M1 --> M2["CorsMiddleware<br/>corsheaders"]
    M2 --> M3["SessionMiddleware"]
    M3 --> M4["CommonMiddleware"]
    M4 --> M5["CsrfViewMiddleware"]
    M5 --> M6["AuthenticationMiddleware"]
    M6 --> M7["MessagesMiddleware"]
    M7 --> M8["XFrameOptionsMiddleware"]
    
    M8 --> View["Django View"]
```

**Sources:** [backend/config/settings/base.py:45-54]()

---

## Redis Configuration Strategy

The platform uses Redis for multiple purposes, with careful separation into five distinct databases to prevent cross-contamination between subsystems. This separation is critical for system reliability and debuggability.

```mermaid
graph TB
    subgraph "Redis Server"
        RedisServer["Redis Instance<br/>localhost:6379"]
        
        DB0["Database 0<br/>CELERY_BROKER_URL<br/>Task Queue<br/>Broker Messages"]
        DB1["Database 1<br/>CELERY_RESULT_BACKEND<br/>Task Results<br/>Task State"]
        DB2["Database 2<br/>REDIS_PUBSUB_URL<br/>Pub/Sub<br/>Real-time Events"]
        DB3["Database 3<br/>CHANNEL_LAYERS<br/>Django Channels<br/>WebSocket State"]
        DB4["Database 4<br/>CACHES['default']<br/>Django Cache<br/>Session Data"]
        
        RedisServer --> DB0
        RedisServer --> DB1
        RedisServer --> DB2
        RedisServer --> DB3
        RedisServer --> DB4
    end
    
    subgraph "Clients"
        CeleryWorker["Celery Worker<br/>Reads tasks from DB0<br/>Writes results to DB1"]
        DjangoAPI["Django API<br/>Publishes to DB2<br/>Uses cache DB4"]
        ChannelsLayer["Channels Layer<br/>WebSocket state in DB3"]
        
        CeleryWorker -->|"Broker"| DB0
        CeleryWorker -->|"Results"| DB1
        DjangoAPI -->|"Pub/Sub"| DB2
        ChannelsLayer -->|"WebSocket"| DB3
        DjangoAPI -->|"Cache"| DB4
    end
```

### Redis Configuration Details

| Database | Configuration Variable | Purpose | Usage Pattern |
|----------|------------------------|---------|---------------|
| **DB 0** | `CELERY_BROKER_URL` | Celery task queue | Tasks enqueued by Django, consumed by workers |
| **DB 1** | `CELERY_RESULT_BACKEND` | Celery result storage | Task results written by workers, read by Django |
| **DB 2** | `REDIS_PUBSUB_URL` | Pub/Sub messaging | Progress events published by workers, subscribed by consumers |
| **DB 3** | `CHANNEL_LAYERS['hosts']` | Django Channels | WebSocket connection state and message routing |
| **DB 4** | `CACHES['default']['LOCATION']` | Django caching | Session storage, view caching, general cache |

**Configuration mapping:**

```python
# From base.py:131-194
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))

# Database 0: Celery Broker
CELERY_BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'

# Database 1: Celery Results
CELERY_RESULT_BACKEND = f'redis://{REDIS_HOST}:{REDIS_PORT}/1'

# Database 2: Pub/Sub
REDIS_PUBSUB_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/2'

# Database 3: Channels
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [f'redis://{REDIS_HOST}:{REDIS_PORT}/3'],
        },
    },
}

# Database 4: Django Cache
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/4',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

**Sources:** [backend/config/settings/base.py:130-194]()

---

## Celery Task Queue Configuration

Celery handles asynchronous AI processing tasks. The configuration specifies the broker (task queue), result backend (task results), and serialization settings.

```mermaid
graph LR
    subgraph "Celery Configuration"
        BrokerConfig["CELERY_BROKER_URL<br/>redis://localhost:6379/0"]
        ResultConfig["CELERY_RESULT_BACKEND<br/>redis://localhost:6379/1"]
        SerializerConfig["CELERY_TASK_SERIALIZER<br/>json<br/>CELERY_ACCEPT_CONTENT<br/>['json']"]
        TimezoneConfig["CELERY_TIMEZONE<br/>Asia/Shanghai"]
    end
    
    subgraph "Celery Workers"
        Worker["celery -A config worker<br/>Consumes tasks<br/>Executes stage processors<br/>Stores results"]
    end
    
    BrokerConfig --> Worker
    ResultConfig --> Worker
    SerializerConfig --> Worker
    TimezoneConfig --> Worker
```

### Celery Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `CELERY_BROKER_URL` | `redis://localhost:6379/0` | Task queue broker |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/1` | Task result storage |
| `CELERY_ACCEPT_CONTENT` | `['json']` | Accepted content types |
| `CELERY_TASK_SERIALIZER` | `'json'` | Task serialization format |
| `CELERY_RESULT_SERIALIZER` | `'json'` | Result serialization format |
| `CELERY_TIMEZONE` | `'Asia/Shanghai'` | Task scheduling timezone |

### Development Mode

In development environments, Celery can run in eager mode to simplify debugging:

```python
# From development.py:6-7
CELERY_ALWAYS_EAGER = True
CELERY_TASK_ALWAYS_EAGER = True
```

When eager mode is enabled, tasks execute synchronously in the Django process instead of being queued to Celery workers. This is useful for debugging but should not be used in production.

**Sources:** [backend/config/settings/base.py:134-141](), [backend/config/settings/development.py:6-7]()

---

## REST Framework & Authentication

The platform uses Django REST Framework with JWT authentication for API security.

```mermaid
graph TB
    subgraph "REST Framework Configuration"
        AuthClasses["DEFAULT_AUTHENTICATION_CLASSES<br/>JWTAuthentication<br/>SessionAuthentication"]
        PermClasses["DEFAULT_PERMISSION_CLASSES<br/>IsAuthenticated"]
        Pagination["DEFAULT_PAGINATION_CLASS<br/>PageNumberPagination<br/>PAGE_SIZE: 20"]
        Renderer["DEFAULT_RENDERER_CLASSES<br/>JSONRenderer"]
    end
    
    subgraph "JWT Configuration"
        AccessToken["ACCESS_TOKEN_LIFETIME<br/>8 hours"]
        RefreshToken["REFRESH_TOKEN_LIFETIME<br/>7 days"]
        TokenRotation["ROTATE_REFRESH_TOKENS<br/>True<br/>BLACKLIST_AFTER_ROTATION<br/>True"]
        Algorithm["ALGORITHM: HS256<br/>SIGNING_KEY: SECRET_KEY"]
    end
    
    subgraph "API Request Flow"
        Request["API Request<br/>Authorization: Bearer <token>"]
        Request --> AuthClasses
        AuthClasses --> PermClasses
        PermClasses --> View["ViewSet Execution"]
        View --> Renderer
        Renderer --> Response["JSON Response<br/>Paginated"]
    end
```

### REST Framework Settings

```python
# From base.py:114-128
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}
```

All API endpoints require authentication by default. JWT tokens are obtained via the `/api/token/` endpoint and must be included in the `Authorization: Bearer <token>` header for subsequent requests.

### JWT Settings

```python
# From base.py:161-183
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=8),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    # ... additional JWT settings
}
```

Token rotation is enabled, meaning each refresh operation generates a new refresh token and blacklists the old one. This provides better security by limiting the window for token reuse.

**Sources:** [backend/config/settings/base.py:114-183]()

---

## File Storage Configuration

The platform uses three distinct storage locations for different types of files.

```mermaid
graph TB
    subgraph "Storage Paths"
        BaseDir["BASE_DIR<br/>backend/"]
        
        Static["STATIC_ROOT<br/>BASE_DIR / 'staticfiles'<br/>Collected static assets"]
        Media["MEDIA_ROOT<br/>BASE_DIR / 'media'<br/>User-uploaded files"]
        Storage["STORAGE_ROOT<br/>BASE_DIR.parent / 'storage'<br/>AI-generated content"]
    end
    
    subgraph "Storage Subdirectories"
        Storage --> ImageDir["storage/image/<br/>Generated images<br/>from text2image stage"]
        Storage --> VideoDir["storage/video/<br/>Generated videos<br/>from image2video stage"]
    end
    
    subgraph "URL Access"
        StaticURL["STATIC_URL<br/>'/static/'"]
        MediaURL["MEDIA_URL<br/>'/media/'"]
        StorageURL["STORAGE_URL<br/>'/storage/'"]
        
        Static -.->|"Mapped to"| StaticURL
        Media -.->|"Mapped to"| MediaURL
        Storage -.->|"Mapped to"| StorageURL
    end
    
    subgraph "Code Usage"
        JianyingPath["JianyingDraftGenerator<br/>Path(settings.STORAGE_ROOT) / 'video'<br/>Resolves video paths"]
        
        Storage --> JianyingPath
    end
```

### Storage Paths

| Setting | Path | Purpose | Example Usage |
|---------|------|---------|---------------|
| `STATIC_ROOT` | `backend/staticfiles/` | Collected static assets (CSS, JS, admin assets) | `collectstatic` command output |
| `MEDIA_ROOT` | `backend/media/` | User-uploaded files | Profile images, manual uploads |
| `STORAGE_ROOT` | `storage/` (project root) | AI-generated content | Images from Stable Diffusion, videos from Runway |

```python
# From base.py:99-109
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGE_URL = 'storage/'
STORAGE_ROOT = BASE_DIR.parent / 'storage'
```

The `STORAGE_ROOT` path is resolved relative to the project root (one level above `backend/`), creating a `storage/` directory at the repository root. This separation keeps generated content outside the Django application directory.

**Sources:** [backend/config/settings/base.py:99-109](), [backend/core/services/jianying_draft_service.py:329-334]()

---

## JianyingPro Draft Configuration

The JianyingPro integration requires configuration of the draft output folder path.

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvConfig["Environment<br/>Not typically set"]
        SettingsConfig["JIANYING_DRAFT_FOLDER<br/>development.py<br/>'D:\\JianyingPro Drafts'"]
        DefaultConfig["Default Path<br/>'~/Documents/JianyingPro Drafts'"]
    end
    
    subgraph "Resolution Logic"
        GetAttr["getattr(settings, 'JIANYING_DRAFT_FOLDER', default)"]
        
        EnvConfig -.->|"Priority 1 (if set)"| GetAttr
        SettingsConfig -->|"Priority 2"| GetAttr
        DefaultConfig -.->|"Priority 3"| GetAttr
    end
    
    subgraph "JianyingDraftGenerator"
        Init["__init__(draft_folder_path)<br/>If None, resolve from settings"]
        DraftFolder["DraftFolder(path)<br/>pyJianYingDraft library"]
        
        GetAttr --> Init
        Init --> DraftFolder
    end
    
    subgraph "Output"
        DraftPath["D:\\JianyingPro Drafts\\<project_name>\\<br/>draft_content.json<br/>draft_info.json<br/>draft_mate_info.json"]
        
        DraftFolder --> DraftPath
    end
```

### Configuration Resolution

The `JianyingDraftGenerator` class resolves the draft folder path using this priority order:

1. **Constructor argument**: If `draft_folder_path` is passed to `__init__()`
2. **Django setting**: `settings.JIANYING_DRAFT_FOLDER` if defined
3. **Default path**: `~/Documents/JianyingPro Drafts` (platform-standard location)

```python
# From jianying_draft_service.py:38-56
def __init__(self, draft_folder_path: str = None):
    if draft_folder_path:
        self.draft_folder_path = draft_folder_path
    else:
        # 从Django配置读取，如果没有则使用默认路径
        self.draft_folder_path = getattr(
            settings,
            'JIANYING_DRAFT_FOLDER',
            os.path.expanduser('~/Documents/JianyingPro Drafts')
        )
    
    # 确保目录存在
    os.makedirs(self.draft_folder_path, exist_ok=True)
    
    # 初始化草稿文件夹对象
    self.draft_folder = draft.DraftFolder(self.draft_folder_path)
```

### Development Configuration

The development environment defines a Windows-specific path:

```python
# From development.py:37
JIANYING_DRAFT_FOLDER = "D:\JianyingPro Drafts"
```

This overrides the default path for developers using Windows with JianyingPro installed in the standard location.

**Sources:** [backend/core/services/jianying_draft_service.py:38-61](), [backend/config/settings/development.py:37]()

---

## CORS Configuration

Cross-Origin Resource Sharing (CORS) is configured to allow frontend access from different origins.

### Development CORS

```python
# From development.py:12-13
DEBUG = True
CORS_ALLOW_ALL_ORIGINS = True
```

Development mode allows all origins for convenience during local development.

### Production CORS

```python
# From base.py:156-158
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = ["http://127.0.0.1:3000"]
```

Base configuration (used in production) restricts access to specific origins. Production deployments should update `CORS_ALLOWED_ORIGINS` to include the actual frontend domain.

**Sources:** [backend/config/settings/base.py:156-158](), [backend/config/settings/development.py:12-13]()

---

## Database Configuration

The platform uses SQLite for development simplicity, with support for PostgreSQL or other databases in production.

```mermaid
graph LR
    subgraph "Development Database"
        SQLite["SQLite Database<br/>db.sqlite3<br/>File: backend/db.sqlite3"]
    end
    
    subgraph "Django Models"
        Models["Django ORM<br/>Project<br/>ProjectStage<br/>ModelProvider<br/>PromptTemplate<br/>GlobalVariable"]
        
        Models -->|"Read/Write"| SQLite
    end
    
    subgraph "Database Access Pattern"
        ViewSet["ViewSet API Endpoints<br/>ProjectViewSet.execute_stage"]
        CeleryTask["Celery Tasks<br/>StageProcessor.process"]
        
        ViewSet --> Models
        CeleryTask --> Models
    end
```

```python
# From base.py:77-83
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

Production environments should override this with PostgreSQL or MySQL:

```python
# Production example (not in codebase)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}
```

**Sources:** [backend/config/settings/base.py:77-83]()

---

## Internationalization

The platform is configured for Chinese language and timezone.

```python
# From base.py:94-97
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True
```

| Setting | Value | Purpose |
|---------|-------|---------|
| `LANGUAGE_CODE` | `'zh-hans'` | Simplified Chinese interface |
| `TIME_ZONE` | `'Asia/Shanghai'` | China Standard Time (UTC+8) |
| `USE_I18N` | `True` | Enable internationalization |
| `USE_TZ` | `True` | Use timezone-aware datetimes |

**Sources:** [backend/config/settings/base.py:93-97]()

---

## Configuration Access Patterns

Code throughout the application accesses configuration using Django's settings object.

```mermaid
graph TB
    subgraph "Configuration Access"
        Import["from django.conf import settings"]
        
        Access1["settings.STORAGE_ROOT<br/>Direct attribute access"]
        Access2["getattr(settings, 'KEY', default)<br/>With fallback default"]
        Access3["os.getenv('ENV_VAR', default)<br/>Environment variable access"]
        
        Import --> Access1
        Import --> Access2
    end
    
    subgraph "Usage Examples"
        JianyingExample["JianyingDraftGenerator<br/>getattr(settings, 'JIANYING_DRAFT_FOLDER', default_path)"]
        StorageExample["video_path resolution<br/>Path(settings.STORAGE_ROOT) / 'video'"]
        RedisExample["Redis connection<br/>settings.REDIS_HOST + settings.REDIS_PORT"]
        
        Access2 --> JianyingExample
        Access1 --> StorageExample
        Access1 --> RedisExample
    end
```

### Common Access Patterns

**Direct access** (when setting is always defined):
```python
storage_root = settings.STORAGE_ROOT
video_dir = Path(storage_root) / 'video'
```

**With fallback** (when setting may not be defined):
```python
draft_folder = getattr(
    settings,
    'JIANYING_DRAFT_FOLDER',
    os.path.expanduser('~/Documents/JianyingPro Drafts')
)
```

**Environment variables** (at settings definition time):
```python
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
```

**Sources:** [backend/core/services/jianying_draft_service.py:45-53](), [backend/core/services/jianying_draft_service.py:329-334]()

---

## Summary

The AI Story platform uses a hierarchical configuration system built on Django settings with environment-specific overrides. Key architectural decisions include:

1. **Five-database Redis strategy** prevents subsystem interference
2. **Hierarchical settings** (`base.py` → `development.py`/`production.py`) separate shared and environment-specific configuration
3. **Environment variables** enable container deployment and secret management
4. **Three storage roots** (`STATIC_ROOT`, `MEDIA_ROOT`, `STORAGE_ROOT`) separate different types of files
5. **JWT authentication** with token rotation provides secure API access
6. **Eager Celery mode** simplifies development and debugging

Configuration is accessed via `django.conf.settings` throughout the codebase, with `getattr()` providing safe fallback defaults for optional settings.

**Sources:** [backend/config/settings/base.py:1-195](), [backend/config/settings/development.py:1-37]()

---

# Page: Django Settings Structure

# Django Settings Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/config/settings/base.py

</details>



## Purpose and Scope

This document details the Django settings configuration in [backend/config/settings/base.py](). It covers all core Django settings, third-party integrations, and the five-database Redis allocation strategy that supports the platform's distributed architecture. For detailed information about Redis database separation rationale, see [Redis Database Allocation](#8.2). For deployment-specific settings and environment variables, see [Configuration & Settings](#8).

## Configuration File Location and Structure

The Django settings follow a layered configuration pattern with the base settings located at [backend/config/settings/base.py:1-195](). The file sets `BASE_DIR` to point three levels up from the settings file to establish the project root.

**Settings File Hierarchy**

```mermaid
graph TB
    ProjectRoot["Project Root<br/>(ai_story/)"]
    Backend["backend/"]
    Config["config/"]
    SettingsDir["settings/"]
    BaseSettings["base.py<br/>Core configuration"]
    
    ProjectRoot --> Backend
    Backend --> Config
    Config --> SettingsDir
    SettingsDir --> BaseSettings
    
    BaseSettings --> BaseDirCalc["BASE_DIR = Path(__file__).resolve()<br/>.parent.parent.parent"]
    BaseDirCalc --> Paths["Used by:<br/>- DATABASE path<br/>- STATIC_ROOT<br/>- MEDIA_ROOT<br/>- STORAGE_ROOT"]
```

Sources: [backend/config/settings/base.py:10-11]()

## Core Django Configuration

**Security and Debug Settings**

| Setting | Default Value | Source | Purpose |
|---------|---------------|--------|---------|
| `SECRET_KEY` | Environment variable or dev key | [base.py:14]() | Django cryptographic signing |
| `DEBUG` | `True` | [base.py:15]() | Debug mode (change in production) |
| `ALLOWED_HOSTS` | `[]` | [base.py:16]() | Allowed host headers |
| `ROOT_URLCONF` | `'config.urls'` | [base.py:56]() | Root URL configuration module |
| `WSGI_APPLICATION` | `'config.wsgi.application'` | [base.py:74]() | WSGI entry point |
| `ASGI_APPLICATION` | `'config.asgi.application'` | [base.py:75]() | ASGI entry point (for Channels) |

Sources: [backend/config/settings/base.py:14-16, 56, 74-75]()

**Internationalization Settings**

The platform is configured for Chinese localization:

```python
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True
```

Sources: [backend/config/settings/base.py:94-97]()

## Application Stack

The `INSTALLED_APPS` setting defines three layers of applications: Django built-ins, third-party packages, and local applications.

**Application Layer Diagram**

```mermaid
graph TB
    subgraph DjangoBuiltins["Django Built-in Apps"]
        Admin["django.contrib.admin"]
        Auth["django.contrib.auth"]
        ContentTypes["django.contrib.contenttypes"]
        Sessions["django.contrib.sessions"]
        Messages["django.contrib.messages"]
        StaticFiles["django.contrib.staticfiles"]
    end
    
    subgraph ThirdParty["Third-party Applications"]
        DRF["rest_framework<br/>REST API framework"]
        JWT["rest_framework_simplejwt<br/>JWT authentication"]
        JWTBlacklist["rest_framework_simplejwt<br/>.token_blacklist"]
        CORS["corsheaders<br/>Cross-origin requests"]
        CeleryBeat["django_celery_beat<br/>Periodic tasks"]
        Channels["channels<br/>WebSocket support"]
    end
    
    subgraph LocalApps["Local Applications"]
        Projects["apps.projects<br/>Project management"]
        Prompts["apps.prompts<br/>Template system"]
        Models["apps.models<br/>Model providers"]
        Content["apps.content<br/>Content generation"]
        Users["apps.users<br/>User management"]
        MockAPI["apps.mock_api<br/>Development mocks"]
    end
    
    DRF --> Projects
    DRF --> Prompts
    DRF --> Models
    DRF --> Content
    
    JWT --> Auth
    CeleryBeat --> Projects
    Channels --> Projects
    
    Prompts --> Projects
    Models --> Projects
    Content --> Projects
    MockAPI --> Models
```

Sources: [backend/config/settings/base.py:19-43]()

The local applications map to the core subsystems documented in other wiki sections:
- `apps.projects` - See [Project API Endpoints](#4.1)
- `apps.prompts` - See [Prompt Template System](#6.2)
- `apps.models` - See [Model Provider System](#6.1)
- `apps.mock_api` - See [Mock API System](#6.3)

## Middleware Stack

The middleware stack is defined at [backend/config/settings/base.py:45-54]() and processes requests in the order shown:

**Middleware Processing Order**

```mermaid
graph LR
    Request["HTTP Request"] --> Security["SecurityMiddleware"]
    Security --> CORS["CorsMiddleware"]
    CORS --> Session["SessionMiddleware"]
    Session --> Common["CommonMiddleware"]
    Common --> CSRF["CsrfViewMiddleware"]
    CSRF --> AuthMid["AuthenticationMiddleware"]
    AuthMid --> Msg["MessageMiddleware"]
    Msg --> Clickjack["XFrameOptionsMiddleware"]
    Clickjack --> View["View Function"]
```

Sources: [backend/config/settings/base.py:45-54]()

Note that `CorsMiddleware` is positioned early in the stack (second position) to ensure CORS headers are added before other middleware processes the request. This is critical for the Vue.js frontend running on a different origin.

## Database Configuration

The platform uses SQLite as the primary database, configured at [backend/config/settings/base.py:78-83]():

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

The database file is located at `backend/db.sqlite3` relative to the project root. SQLite is used for simplicity in development and single-server deployments. For production multi-server deployments, consider PostgreSQL or MySQL.

**Password Validators**

Four password validators are enabled at [base.py:86-91]() to enforce password security:
- `UserAttributeSimilarityValidator` - Prevents passwords similar to user attributes
- `MinimumLengthValidator` - Enforces minimum length
- `CommonPasswordValidator` - Blocks common passwords
- `NumericPasswordValidator` - Prevents all-numeric passwords

Sources: [backend/config/settings/base.py:77-91]()

## REST Framework Configuration

The `REST_FRAMEWORK` setting at [backend/config/settings/base.py:115-128]() configures Django REST Framework for API endpoints.

**REST Framework Settings Breakdown**

| Setting | Value | Purpose |
|---------|-------|---------|
| `DEFAULT_AUTHENTICATION_CLASSES` | `[JWTAuthentication, SessionAuthentication]` | JWT tokens (primary) + session auth (admin) |
| `DEFAULT_PERMISSION_CLASSES` | `[IsAuthenticated]` | All endpoints require authentication by default |
| `DEFAULT_PAGINATION_CLASS` | `PageNumberPagination` | Standard page-based pagination |
| `PAGE_SIZE` | `20` | 20 items per page |
| `DEFAULT_RENDERER_CLASSES` | `[JSONRenderer]` | JSON-only responses (no browsable API) |

The `JWTAuthentication` class expects the `Authorization` header with format `Bearer <token>`. See [Backend API](#4) for endpoint documentation.

Sources: [backend/config/settings/base.py:115-128]()

## Redis Infrastructure Configuration

Redis is used for five distinct purposes, each with its own database to prevent key collisions and enable independent scaling. The Redis host and port are configurable via environment variables at [base.py:131-132]():

```python
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
```

**Redis Database Allocation Strategy**

```mermaid
graph TB
    RedisServer["Redis Server<br/>localhost:6379"]
    
    RedisServer --> DB0["Database 0<br/>Celery Task Queue<br/>CELERY_BROKER_URL"]
    RedisServer --> DB1["Database 1<br/>Celery Results<br/>CELERY_RESULT_BACKEND"]
    RedisServer --> DB2["Database 2<br/>Redis Pub/Sub<br/>REDIS_PUBSUB_URL"]
    RedisServer --> DB3["Database 3<br/>Channels Layer<br/>CHANNEL_LAYERS"]
    RedisServer --> DB4["Database 4<br/>Django Cache<br/>CACHES"]
    
    DB0 --> CeleryWorker["Celery Workers<br/>Poll for tasks"]
    DB1 --> CeleryResult["Celery task results<br/>AsyncResult queries"]
    DB2 --> SSE["SSE Streaming<br/>Real-time progress"]
    DB3 --> WebSocket["WebSocket<br/>Consumer groups"]
    DB4 --> ViewCache["View caching<br/>Cache decorators"]
```

Sources: [backend/config/settings/base.py:131-144, 147-154, 186-194]()

This separation strategy is detailed in [Redis Database Allocation](#8.2). The key benefit is that each subsystem can flush, configure TTLs, or scale independently without affecting other subsystems.

## Celery Configuration

Celery is configured for asynchronous task processing at [backend/config/settings/base.py:135-142](). The configuration specifies serialization format, timezone, and broker/backend URLs.

**Celery Configuration Mapping**

```mermaid
graph LR
    subgraph CeleryConfig["Celery Configuration"]
        BrokerURL["CELERY_BROKER_URL<br/>redis://localhost:6379/0"]
        ResultBackend["CELERY_RESULT_BACKEND<br/>redis://localhost:6379/1"]
        Serializer["CELERY_TASK_SERIALIZER<br/>json"]
        Timezone["CELERY_TIMEZONE<br/>Asia/Shanghai"]
    end
    
    subgraph Runtime["Runtime Behavior"]
        BrokerURL --> TaskQueue["Task queue operations<br/>- send_task()<br/>- apply_async()"]
        ResultBackend --> ResultRetrieval["Result retrieval<br/>- AsyncResult.get()<br/>- task.result"]
        Serializer --> JSONOnly["JSON-only tasks<br/>Prevents pickle security issues"]
        Timezone --> TaskScheduling["Task ETA/countdown<br/>Celery Beat scheduling"]
    end
```

Sources: [backend/config/settings/base.py:135-142]()

**Key Celery Settings**

| Setting | Value | Purpose |
|---------|-------|---------|
| `CELERY_BROKER_URL` | `redis://localhost:6379/0` | Where Celery polls for tasks to execute |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/1` | Where Celery stores task results |
| `CELERY_ACCEPT_CONTENT` | `['json']` | Only accept JSON-serialized tasks |
| `CELERY_TASK_SERIALIZER` | `'json'` | Serialize tasks as JSON |
| `CELERY_RESULT_SERIALIZER` | `'json'` | Serialize results as JSON |
| `CELERY_TIMEZONE` | `'Asia/Shanghai'` | Match Django timezone for ETA calculations |

The JSON-only serialization prevents security vulnerabilities from pickle deserialization attacks. See [Pipeline Stage Processors](#5) for how Celery tasks are used to execute pipeline stages.

## Real-time Communication Configuration

The platform supports two real-time communication mechanisms: WebSocket via Django Channels and SSE via Redis Pub/Sub.

### Channels Configuration

Django Channels is configured at [backend/config/settings/base.py:147-154]() to use Redis as the channel layer backend:

```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [f'redis://{REDIS_HOST}:{REDIS_PORT}/3'],
        },
    },
}
```

The `RedisChannelLayer` enables:
- WebSocket connection management
- Message routing between consumers
- Group broadcasts for real-time updates

See [Real-time Communication](#2.3) for architecture details.

### Redis Pub/Sub Configuration

Redis Pub/Sub is configured separately at [backend/config/settings/base.py:144]() for Server-Sent Events (SSE):

```python
REDIS_PUBSUB_URL = os.getenv('REDIS_PUBSUB_URL', f'redis://{REDIS_HOST}:{REDIS_PORT}/2')
```

This URL is used by the SSE streaming implementation documented in [Stage Execution Modes](#4.2).

**Real-time Communication Stack**

```mermaid
graph TB
    Frontend["Vue.js Frontend"]
    
    subgraph DjangoBackend["Django Backend"]
        WSGIView["WSGI View<br/>SSE endpoint"]
        ASGIConsumer["ASGI Consumer<br/>WebSocket handler"]
    end
    
    subgraph RedisLayer["Redis Layer"]
        PubSub["Database 2<br/>Pub/Sub channels"]
        ChannelLayer["Database 3<br/>Channels groups"]
    end
    
    subgraph Workers["Celery Workers"]
        TaskExecutor["Task execution<br/>Stage processors"]
    end
    
    Frontend -->|"HTTP SSE"| WSGIView
    Frontend -->|"WebSocket"| ASGIConsumer
    
    WSGIView -->|Subscribe| PubSub
    ASGIConsumer -->|Group operations| ChannelLayer
    
    TaskExecutor -->|Publish progress| PubSub
    TaskExecutor -->|Send to group| ChannelLayer
```

Sources: [backend/config/settings/base.py:144, 147-154]()

## JWT Authentication Configuration

JSON Web Token (JWT) authentication is configured via the `SIMPLE_JWT` setting at [backend/config/settings/base.py:161-183]().

**JWT Configuration Parameters**

| Setting | Value | Purpose |
|---------|-------|---------|
| `ACCESS_TOKEN_LIFETIME` | `timedelta(hours=8)` | Access token expires after 8 hours |
| `REFRESH_TOKEN_LIFETIME` | `timedelta(days=7)` | Refresh token expires after 7 days |
| `ROTATE_REFRESH_TOKENS` | `True` | Issue new refresh token on refresh |
| `BLACKLIST_AFTER_ROTATION` | `True` | Blacklist old refresh tokens |
| `UPDATE_LAST_LOGIN` | `True` | Update user's last login timestamp |
| `ALGORITHM` | `'HS256'` | HMAC SHA-256 signing |
| `SIGNING_KEY` | `SECRET_KEY` | Use Django's SECRET_KEY |
| `AUTH_HEADER_TYPES` | `('Bearer',)` | Expect `Authorization: Bearer <token>` |
| `AUTH_HEADER_NAME` | `'HTTP_AUTHORIZATION'` | Standard HTTP header |
| `USER_ID_FIELD` | `'id'` | User model primary key field |
| `USER_ID_CLAIM` | `'user_id'` | JWT claim containing user ID |
| `AUTH_TOKEN_CLASSES` | `('...AccessToken',)` | Only access tokens for authentication |
| `TOKEN_TYPE_CLAIM` | `'token_type'` | Claim identifying token type |
| `JTI_CLAIM` | `'jti'` | JWT ID claim for blacklisting |

The `ROTATE_REFRESH_TOKENS` and `BLACKLIST_AFTER_ROTATION` combination provides enhanced security: when a refresh token is used, it's immediately invalidated and a new one is issued. This requires the `rest_framework_simplejwt.token_blacklist` app to be installed (see [base.py:31]()).

**JWT Authentication Flow**

```mermaid
sequenceDiagram
    participant Client as Vue.js Client
    participant Login as POST /api/token/
    participant API as Protected API Endpoint
    participant Refresh as POST /api/token/refresh/
    participant Blacklist as Token Blacklist DB
    
    Client->>Login: username + password
    Login->>Client: access_token (8hr)<br/>refresh_token (7d)
    
    Client->>API: Authorization: Bearer <access_token>
    API->>Client: 200 OK
    
    Note over Client: 8 hours later...
    
    Client->>API: Authorization: Bearer <expired_token>
    API->>Client: 401 Unauthorized
    
    Client->>Refresh: refresh_token
    Refresh->>Blacklist: Blacklist old refresh token
    Refresh->>Client: new access_token<br/>new refresh_token
    
    Client->>API: Authorization: Bearer <new_access_token>
    API->>Client: 200 OK
```

Sources: [backend/config/settings/base.py:161-183]()

## File Storage Configuration

The platform manages three types of file storage, each with distinct purposes and locations.

**File Storage Directory Structure**

```mermaid
graph TB
    ProjectRoot["Project Root<br/>(ai_story/)"]
    
    ProjectRoot --> Backend["backend/"]
    ProjectRoot --> Storage["storage/<br/>STORAGE_ROOT"]
    
    Backend --> StaticFiles["staticfiles/<br/>STATIC_ROOT<br/>Collected static assets"]
    Backend --> Media["media/<br/>MEDIA_ROOT<br/>User uploads"]
    
    Storage --> GeneratedImages["images/<br/>Stage 3 outputs"]
    Storage --> GeneratedVideos["videos/<br/>Stage 5 outputs"]
    Storage --> Drafts["drafts/<br/>JianyingPro projects"]
```

Sources: [backend/config/settings/base.py:100-109]()

**Storage Configuration Table**

| Setting | Value | URL Prefix | Purpose |
|---------|-------|------------|---------|
| `STATIC_ROOT` | `BASE_DIR / 'staticfiles'` | `/static/` | Collected CSS, JS, admin files |
| `MEDIA_ROOT` | `BASE_DIR / 'media'` | `/media/` | User-uploaded files |
| `STORAGE_ROOT` | `BASE_DIR.parent / 'storage'` | `/storage/` | AI-generated images and videos |

The `STORAGE_ROOT` is intentionally located outside the `backend/` directory at [base.py:109]() to keep generated content separate from application code. This facilitates backup strategies and allows mounting storage on different volumes in production.

## Cache Configuration

Django caching uses Redis database 4, configured at [backend/config/settings/base.py:186-194]():

```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/4',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

The `django_redis` backend provides:
- Full Redis command set via `cache.client.get_client()`
- Connection pooling
- Native Django cache API compatibility
- Atomic operations for cache-based locking

Cache usage examples in the codebase:
- View caching with `@cache_page` decorator
- Template fragment caching
- Low-level cache operations with `cache.set()` / `cache.get()`

Sources: [backend/config/settings/base.py:186-194]()

## CORS Configuration

Cross-Origin Resource Sharing (CORS) is configured at [backend/config/settings/base.py:157-159]() to allow the Vue.js development server to access the API:

```python
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = ["http://127.0.0.1:3000"]
```

The restrictive configuration (`CORS_ALLOW_ALL_ORIGINS = False`) ensures only the frontend development server at `http://127.0.0.1:3000` can make cross-origin requests. In production, update `CORS_ALLOWED_ORIGINS` to include your production frontend domain.

The `corsheaders` middleware at [base.py:47]() processes these settings to add appropriate CORS headers to responses.

Sources: [backend/config/settings/base.py:47, 157-159]()

## Configuration Summary

**Complete Settings Component Map**

```mermaid
graph TB
    BaseSettings["base.py<br/>Base Settings Module"]
    
    subgraph CoreDjango["Core Django"]
        BaseSettings --> Security["SECRET_KEY<br/>DEBUG<br/>ALLOWED_HOSTS"]
        BaseSettings --> Apps["INSTALLED_APPS<br/>19 total apps"]
        BaseSettings --> Middleware["MIDDLEWARE<br/>8 components"]
        BaseSettings --> Database["DATABASES<br/>SQLite default"]
    end
    
    subgraph APIFramework["API Framework"]
        BaseSettings --> REST["REST_FRAMEWORK<br/>JWT + Pagination"]
        BaseSettings --> JWT["SIMPLE_JWT<br/>8hr access token"]
        BaseSettings --> CORS["CORS<br/>localhost:3000"]
    end
    
    subgraph AsyncProcessing["Async Processing"]
        BaseSettings --> Celery["CELERY_*<br/>Redis DB 0+1"]
        BaseSettings --> Beat["django_celery_beat<br/>Periodic tasks"]
    end
    
    subgraph RealtimeComm["Real-time Communication"]
        BaseSettings --> Channels["CHANNEL_LAYERS<br/>Redis DB 3"]
        BaseSettings --> PubSub["REDIS_PUBSUB_URL<br/>Redis DB 2"]
    end
    
    subgraph Storage["Storage Configuration"]
        BaseSettings --> Static["STATIC_ROOT"]
        BaseSettings --> Media["MEDIA_ROOT"]
        BaseSettings --> StorageDir["STORAGE_ROOT"]
    end
    
    subgraph Caching["Caching"]
        BaseSettings --> Cache["CACHES<br/>Redis DB 4"]
    end
```

Sources: [backend/config/settings/base.py:1-195]()

This settings structure implements separation of concerns by isolating different subsystems (Celery, Channels, Cache) to separate Redis databases, enabling independent scaling and debugging. The configuration is environment-aware through `os.getenv()` calls, supporting different settings for development, testing, and production environments.

---

# Page: Redis Database Allocation

# Redis Database Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/config/settings/base.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document explains the Redis database separation strategy used throughout the AI Story platform. The system allocates five separate Redis logical databases (0-4) to different subsystems to prevent key collisions and ensure clean isolation between concerns. For broader infrastructure setup, see [Infrastructure Components](#2.1). For overall Django settings structure, see [Django Settings Structure](#8.1).

---

## Overview

The AI Story platform uses a single Redis server instance but partitions it into five logical databases, each dedicated to a specific subsystem. This approach provides namespace isolation without requiring multiple Redis server instances, while maintaining clear boundaries between Celery task management, WebSocket communication, caching, and real-time streaming.

**Sources:** [backend/config/settings/base.py:130-194]()

---

## Database Allocation Table

| Database | Subsystem | Purpose | Configuration Variable | Primary Use Case |
|----------|-----------|---------|------------------------|------------------|
| **0** | Celery Broker | Task queue and message broker | `BROKER_URL`, `CELERY_BROKER_URL` | Enqueuing Celery tasks for stage processing |
| **1** | Celery Results | Task result storage | `CELERY_RESULT_BACKEND` | Storing task execution results and status |
| **2** | Redis Pub/Sub | Real-time streaming events | `REDIS_PUBSUB_URL` | Publishing progress updates during stage execution |
| **3** | Channels Layer | WebSocket connections | `CHANNEL_LAYERS['default']` | Managing WebSocket channel groups and routing |
| **4** | Django Cache | Application cache | `CACHES['default']` | Caching database queries, API responses, and sessions |

**Sources:** [backend/config/settings/base.py:135-194]()

---

## Architecture Diagram: Redis Database Connections

```mermaid
graph TB
    subgraph RedisServer["Redis Server :6379"]
        DB0["Database 0<br/>Celery Task Queue"]
        DB1["Database 1<br/>Celery Results"]
        DB2["Database 2<br/>Pub/Sub Channels"]
        DB3["Database 3<br/>Channels Layer"]
        DB4["Database 4<br/>Django Cache"]
    end
    
    subgraph BackendServices["Backend Services"]
        Django["Django Views<br/>apps.projects.views"]
        CeleryWorker["Celery Workers<br/>config.celery.app"]
        ChannelsConsumer["WebSocket Consumers<br/>apps.projects.consumers"]
    end
    
    Django -->|"Enqueue tasks"| DB0
    Django -->|"Query task status"| DB1
    Django -->|"Subscribe to events"| DB2
    Django -->|"Cache queries"| DB4
    
    CeleryWorker -->|"Pull tasks"| DB0
    CeleryWorker -->|"Store results"| DB1
    CeleryWorker -->|"Publish progress"| DB2
    
    ChannelsConsumer -->|"Route messages"| DB3
    ChannelsConsumer -->|"Forward events"| DB2
    
    Django -->|"Send WebSocket"| DB3
```

**Diagram: Redis database separation across subsystems**

**Sources:** [backend/config/settings/base.py:135-154](), README.md system architecture

---

## Database 0: Celery Task Queue (Broker)

### Purpose
Database 0 serves as the Celery message broker, storing task messages before they are consumed by workers. When Django views enqueue stage execution tasks (e.g., `execute_rewrite_stage`, `execute_image_generation_stage`), Celery serializes the task data and pushes it into this database.

### Configuration

```python
BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'
CELERY_BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'
```

### Data Types Stored
- **Task Messages**: Serialized task definitions including function name, arguments, and metadata
- **Routing Keys**: Task routing information for worker assignment
- **Acknowledgments**: Worker task pickup confirmations

### Access Pattern
- **Write**: Django views via `task.apply_async()` or `.delay()`
- **Read**: Celery workers polling for new tasks
- **Lifecycle**: Short-lived (seconds to minutes), messages deleted after worker acknowledgment

**Sources:** [backend/config/settings/base.py:135-136]()

---

## Database 1: Celery Result Backend

### Purpose
Database 1 stores the execution results of Celery tasks, including success status, return values, and error tracebacks. This enables result retrieval via `AsyncResult` objects and supports the task retry mechanism.

### Configuration

```python
CELERY_RESULT_BACKEND = f'redis://{REDIS_HOST}:{REDIS_PORT}/1'
```

### Data Types Stored
- **Task State**: `PENDING`, `STARTED`, `SUCCESS`, `FAILURE`, `RETRY`
- **Return Values**: Output data from completed tasks (JSON-serialized)
- **Error Information**: Exception tracebacks for failed tasks
- **Task Metadata**: Execution time, worker ID, retry count

### Access Pattern
- **Write**: Celery workers after task completion
- **Read**: Django views checking task status, frontend polling for completion
- **Lifecycle**: Configurable TTL (default: persistent until manual cleanup)

**Sources:** [backend/config/settings/base.py:137]()

---

## Database 2: Redis Pub/Sub for Streaming

### Purpose
Database 2 implements Redis Pub/Sub channels for real-time progress streaming during long-running stage executions. Celery workers publish progress events (e.g., LLM token streaming, image generation progress), and both Django SSE endpoints and WebSocket consumers subscribe to these channels.

### Configuration

```python
REDIS_PUBSUB_URL = os.getenv('REDIS_PUBSUB_URL', f'redis://{REDIS_HOST}:{REDIS_PORT}/2')
```

### Data Types Stored
- **Pub/Sub Channels**: Named channels (e.g., `project:{project_id}:stage:{stage_type}`)
- **Event Messages**: JSON-encoded progress updates with `type`, `data`, `timestamp` fields
- **Subscriber Lists**: Active subscribers to each channel

### Access Pattern
- **Write**: Celery workers via `RedisStreamManager.publish_event()`
- **Read**: Django SSE views and WebSocket consumers via `subscribe()` pattern
- **Lifecycle**: Ephemeral (messages not persisted, exist only during active subscriptions)

### Example Event Flow

```mermaid
sequenceDiagram
    participant Worker as "Celery Worker<br/>(execute_rewrite_stage)"
    participant Redis as "Redis DB 2<br/>(Pub/Sub)"
    participant SSE as "Django SSE View<br/>(_streaming_execute_stage)"
    participant WS as "WebSocket Consumer<br/>(ProgressConsumer)"
    
    SSE->>Redis: "SUBSCRIBE project:123:stage:rewrite"
    WS->>Redis: "SUBSCRIBE project:123:stage:rewrite"
    
    Worker->>Redis: "PUBLISH project:123:stage:rewrite<br/>{type: 'progress', data: {...}}"
    Redis->>SSE: "Forward event"
    Redis->>WS: "Forward event"
    
    SSE->>SSE: "Yield SSE chunk"
    WS->>WS: "Send WebSocket message"
```

**Diagram: Redis Pub/Sub event flow for real-time updates**

**Sources:** [backend/config/settings/base.py:144](), backend real-time architecture

---

## Database 3: Channels Layer (WebSocket)

### Purpose
Database 3 backs the Django Channels layer, managing WebSocket connection groups, message routing, and channel-to-consumer mapping. This enables the platform to send targeted WebSocket messages to specific project viewers.

### Configuration

```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [f'redis://{REDIS_HOST}:{REDIS_PORT}/3'],
        },
    },
}
```

### Data Types Stored
- **Channel Names**: Unique identifiers for each WebSocket connection (e.g., `specific.abcd1234!xyz`)
- **Group Memberships**: Mappings of channels to named groups (e.g., `project_123`)
- **Pending Messages**: Queued messages awaiting consumer delivery
- **Capacity Tracking**: Message queue size and expiry timestamps

### Access Pattern
- **Write**: Django views via `channel_layer.group_send()`, consumers via `self.send()`
- **Read**: WebSocket consumers via `self.receive()`, automatic by Channels framework
- **Lifecycle**: Messages expire after 60 seconds (default), connections cleaned on disconnect

### Group Communication Pattern

```mermaid
graph LR
    subgraph Consumers["WebSocket Consumers"]
        C1["Consumer 1<br/>User A viewing Project 123"]
        C2["Consumer 2<br/>User B viewing Project 123"]
        C3["Consumer 3<br/>User C viewing Project 456"]
    end
    
    subgraph ChannelsDB3["Redis DB 3 - Channels"]
        G1["Group: project_123<br/>Members: [C1, C2]"]
        G2["Group: project_456<br/>Members: [C3]"]
    end
    
    subgraph TriggerSource["Event Trigger"]
        Celery["Celery Worker<br/>Stage complete for Project 123"]
    end
    
    Celery -->|"channel_layer.group_send<br/>('project_123', {...})"| G1
    G1 --> C1
    G1 --> C2
    G1 -.->|"No delivery"| C3
```

**Diagram: Channels layer group-based WebSocket routing**

**Sources:** [backend/config/settings/base.py:147-154]()

---

## Database 4: Django Cache

### Purpose
Database 4 provides a centralized cache for Django application data, reducing database queries and improving API response times. This includes model query caching, API response caching, and session storage.

### Configuration

```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/4',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

### Data Types Stored
- **Query Results**: Cached `QuerySet` results from Django ORM (e.g., frequently accessed `ModelProvider` instances)
- **API Responses**: Serialized DRF response data for idempotent GET requests
- **Session Data**: User session variables (if configured)
- **Custom Cache Keys**: Application-specific cached computations

### Access Pattern
- **Write**: Django views via `cache.set()`, ORM via `@cached_property` decorators
- **Read**: Django views via `cache.get()`, automatic ORM cache hits
- **Lifecycle**: Configurable TTL per key (default: persistent), LRU eviction on memory pressure

**Sources:** [backend/config/settings/base.py:186-194]()

---

## Configuration Code Walkthrough

The Redis database allocation is centralized in the Django base settings file. Here's the complete configuration block with inline documentation:

```python
# Redis connection parameters from environment
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')  # Default: localhost
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))    # Default: 6379

# Database 0: Celery task queue
BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'
CELERY_BROKER_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/0'

# Database 1: Celery result storage
CELERY_RESULT_BACKEND = f'redis://{REDIS_HOST}:{REDIS_PORT}/1'

# Database 2: Pub/Sub for real-time streaming
REDIS_PUBSUB_URL = os.getenv('REDIS_PUBSUB_URL', 
                              f'redis://{REDIS_HOST}:{REDIS_PORT}/2')

# Database 3: Channels layer for WebSocket
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [f'redis://{REDIS_HOST}:{REDIS_PORT}/3'],
        },
    },
}

# Database 4: Django cache
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'redis://{REDIS_HOST}:{REDIS_PORT}/4',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

**Sources:** [backend/config/settings/base.py:131-194]()

---

## Design Rationale and Benefits

### Namespace Isolation
Each Redis database provides a separate namespace, preventing key collisions between subsystems. For example:
- Celery task IDs (e.g., `celery-task-meta-abc123`) in DB 0 won't collide with cache keys (e.g., `views.decorators.cache.cache_header`) in DB 4
- Channels group names (e.g., `asgi:group:project_123`) in DB 3 remain isolated from Pub/Sub channels in DB 2

### Performance Benefits
- **Read/Write Separation**: Celery workers read from DB 0 (task queue) and write to DB 1 (results), distributing load
- **Pub/Sub Isolation**: Database 2's ephemeral Pub/Sub operations don't interfere with persistent data in other databases
- **Cache Eviction Control**: DB 4 can use LRU eviction without affecting critical task data in DB 0/1

### Operational Advantages
- **Selective Flushing**: `FLUSHDB` can clear specific databases without affecting others (e.g., clear cache in DB 4 without losing task queue in DB 0)
- **Monitoring Granularity**: Redis `INFO keyspace` reports per-database metrics, enabling targeted diagnostics
- **Backup Strategy**: Critical databases (DB 0, DB 1) can be backed up more frequently than ephemeral ones (DB 2, DB 3)

### Failure Isolation
If one subsystem experiences issues (e.g., WebSocket consumer crash filling DB 3 with stale channels), it doesn't impact other subsystems' Redis operations.

**Sources:** [backend/config/settings/base.py:130-194](), system architecture design

---

## Cross-Database Interaction Patterns

While databases are logically separated, some workflows span multiple databases:

```mermaid
sequenceDiagram
    participant Django as "Django View<br/>(execute_stage)"
    participant DB0 as "Redis DB 0<br/>(Broker)"
    participant DB1 as "Redis DB 1<br/>(Results)"
    participant DB2 as "Redis DB 2<br/>(Pub/Sub)"
    participant DB3 as "Redis DB 3<br/>(Channels)"
    participant Worker as "Celery Worker"
    participant WS as "WebSocket Client"
    
    Django->>DB0: "Push task message"
    Django->>DB1: "Store PENDING state"
    Django-->>WS: "Return task_id"
    
    WS->>DB3: "Join group project_123"
    
    Worker->>DB0: "Pull task message"
    Worker->>DB1: "Update to STARTED"
    
    loop Progress Updates
        Worker->>DB2: "Publish progress event"
        Worker->>DB3: "Send to group project_123"
    end
    
    Worker->>DB1: "Store SUCCESS result"
    Worker->>DB2: "Publish completion event"
    Worker->>DB3: "Send completion to group"
```

**Diagram: Cross-database workflow during stage execution**

**Sources:** System architecture, real-time communication patterns

---

## Common Issues and Solutions

### Issue: Key Collisions Between Systems
**Symptom**: Celery tasks failing with "Key not found" or cache returning unexpected data types.

**Root Cause**: If all systems share DB 0, a cache key like `task_123` could collide with a Celery task ID.

**Solution**: The five-database separation prevents this. Verify configuration in [backend/config/settings/base.py:135-194]().

---

### Issue: Pub/Sub Messages Not Received
**Symptom**: Frontend doesn't receive real-time updates despite task execution.

**Root Cause**: Subscriber connected to wrong database (e.g., DB 0 instead of DB 2).

**Solution**: Ensure `RedisStreamManager` uses `REDIS_PUBSUB_URL` pointing to DB 2.

---

### Issue: WebSocket Messages Lost
**Symptom**: Some clients receive messages, others don't.

**Root Cause**: Channels layer and Pub/Sub misconfiguration, or messages sent to wrong database.

**Solution**: Verify `CHANNEL_LAYERS['default']['CONFIG']['hosts']` points to DB 3, and Pub/Sub events are published to DB 2.

---

### Issue: Redis Memory Exhaustion
**Symptom**: Redis refuses connections or evicts data prematurely.

**Root Cause**: All databases share the same Redis instance memory limit.

**Solution**: 
- Monitor per-database memory usage via `redis-cli INFO keyspace`
- Set appropriate TTLs for cache (DB 4) and result backend (DB 1)
- Implement Celery result expiration: `CELERY_RESULT_EXPIRES = 3600`
- Consider moving to separate Redis instances if memory pressure persists

---

## Environment Configuration

### Docker Compose Setup

```yaml
services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    # No database-specific config needed - logical separation handled in app code
```

### Environment Variables

```bash
# .env file
REDIS_HOST=redis          # or 'localhost' for local dev
REDIS_PORT=6379
# REDIS_PUBSUB_URL is auto-constructed from HOST:PORT/2 unless overridden
```

**Sources:** [backend/config/settings/base.py:131-132](), docker-compose.yml

---

## Monitoring and Debugging

### Checking Database Usage

Connect to Redis CLI and inspect each database:

```bash
# Connect to Redis
redis-cli

# Check all databases
INFO keyspace

# Output example:
# db0:keys=15,expires=0    # Celery broker
# db1:keys=42,expires=10   # Celery results
# db2:keys=0,expires=0     # Pub/Sub (ephemeral, no keys stored)
# db3:keys=8,expires=2     # Channels layer
# db4:keys=127,expires=50  # Django cache

# Switch to specific database
SELECT 0
KEYS *  # List all keys in DB 0

SELECT 4
KEYS *views*  # Find cache keys matching pattern
```

### Common Redis Commands by Database

| Database | Useful Commands | Purpose |
|----------|----------------|---------|
| **0** | `LLEN celery` | Check pending task queue length |
| **1** | `GET celery-task-meta-{task_id}` | Retrieve task result |
| **2** | `PUBSUB CHANNELS` | List active Pub/Sub channels |
| **3** | `KEYS asgi::*` | List active Channels groups |
| **4** | `KEYS :1:*` | List Django cache keys (prefix `:1:` is django-redis default) |

**Sources:** Redis documentation, operational experience

---

## Migration Notes

If upgrading from a single-database Redis configuration:

1. **Update Settings**: Apply the five-database configuration from [backend/config/settings/base.py:135-194]()
2. **Clear Existing Data**: Run `redis-cli FLUSHALL` to prevent stale data issues (CAUTION: deletes all data)
3. **Restart Services**: Restart Django, Celery workers, and Celery Beat to pick up new configuration
4. **Verify Separation**: Check `INFO keyspace` to confirm each database is receiving data
5. **Test Workflows**: Execute a full project pipeline to validate cross-database communication

---

## Summary

The AI Story platform's five-database Redis strategy provides clean separation between:
- **DB 0/1**: Celery task orchestration (broker and results)
- **DB 2**: Real-time event streaming (Pub/Sub)
- **DB 3**: WebSocket routing (Channels)
- **DB 4**: Application caching (Django cache)

This architecture prevents key collisions, enables granular monitoring, and isolates failure domains while using a single Redis instance. All configuration is centralized in [backend/config/settings/base.py:130-194]() for easy maintenance.

**Sources:** [backend/config/settings/base.py:130-194](), [README.md:1-186](), [AGENTS.md:1-22]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- backend/MOCK_API_GUIDE.md
- backend/test_mock_api.py
- image.png
- image2.png

</details>



## Purpose and Scope

This document provides a comprehensive guide for developers working on the AI Story Platform codebase. It covers environment setup, testing strategies, mock API usage, and development workflows. 

For detailed information on specific topics, see:
- Mock API system architecture and design: [Mock API System](#6.3)
- Technical implementation of mock clients: [Mock Client Implementations](#6.4)
- Complete mock API usage examples: [Mock API Usage Guide](#9.1)
- Test suite documentation: [Testing Mock Clients](#9.2)
- Migration details: [Database Migrations](#9.3)
- Configuration settings: [Django Settings Structure](#8.1)

---

## Development Environment Setup

The AI Story Platform supports two development modes: Docker Compose for containerized development and local setup for direct development. Both approaches provide the same functionality, with Docker Compose offering faster initial setup.

### Docker Compose Setup

The platform uses Docker Compose to orchestrate all required services. The configuration is defined in [docker-compose.yml:1-100]().

**Starting Services:**

```bash
# Start all services in detached mode
docker-compose up -d

# Initialize database with migrations
docker-compose exec backend python manage.py migrate

# Create Django admin superuser
docker-compose exec backend python manage.py createsuperuser

# View service logs
docker-compose logs -f backend
docker-compose logs -f celery_worker
```

**Service URLs:**
| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Vue 2 SPA |
| Backend API | http://localhost:8000 | Django REST Framework |
| Django Admin | http://localhost:8000/admin | Admin interface |
| Redis | localhost:6379 | Databases 0-4 |

```mermaid
graph TB
    subgraph DockerComposeServices["docker-compose.yml Services"]
        Frontend["frontend<br/>node:16-alpine<br/>Port 3000"]
        Backend["backend<br/>python:3.9<br/>Port 8000"]
        CeleryWorker["celery_worker<br/>python:3.9<br/>celery -A config worker"]
        CeleryBeat["celery_beat<br/>python:3.9<br/>celery -A config beat"]
        Redis["redis<br/>redis:7-alpine<br/>Port 6379"]
    end
    
    subgraph Volumes["Docker Volumes"]
        DBVolume["./backend/db.sqlite3<br/>SQLite database"]
        StorageVolume["./storage<br/>Generated media"]
        StaticVolume["./backend/staticfiles<br/>Django static files"]
    end
    
    Frontend -->|"HTTP API calls"| Backend
    Backend -->|"Enqueue tasks"| Redis
    CeleryWorker -->|"Fetch tasks"| Redis
    CeleryBeat -->|"Schedule tasks"| Redis
    Backend -->|"Read/Write"| DBVolume
    Backend -->|"Store media"| StorageVolume
    CeleryWorker -->|"Store media"| StorageVolume
    Backend -->|"Collect static"| StaticVolume
```

**Sources:** [README.md:15-24](), [docker-compose.yml:1-100](), [AGENTS.md:8-9]()

### Local Development Setup

For development without Docker, run services individually. This approach provides more control and faster feedback loops.

**Backend Setup:**

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/development.txt

# Run migrations
python manage.py migrate

# Start Django development server
python manage.py runserver
```

**Celery Workers:**

```bash
# In separate terminal 1: Start Celery worker
cd backend
source venv/bin/activate
celery -A config worker -l info

# In separate terminal 2: Start Celery beat scheduler
cd backend
source venv/bin/activate
celery -A config beat -l info
```

**Frontend Setup:**

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Run linter
npm run lint
```

**Redis Requirement:**

Both Docker and local setups require a running Redis instance. For local development:

```bash
# Install Redis (macOS)
brew install redis
redis-server

# Install Redis (Ubuntu/Debian)
sudo apt-get install redis-server
sudo systemctl start redis
```

**Sources:** [AGENTS.md:8-9](), [README.md:15-30]()

---

## Testing Infrastructure

The platform implements a comprehensive testing strategy with three categories: unit tests, integration tests, and mock API tests. The mock API system enables development and testing without external AI service dependencies.

### Test Organization

Tests are organized alongside the code they test, following Django and pytest conventions:

**Test File Locations:**
| Test Type | Location | Purpose |
|-----------|----------|---------|
| Unit Tests | `backend/apps/*/tests/` | Django app unit tests |
| Core Tests | `backend/core/tests/` | Pipeline and AI client tests |
| Integration Tests | `backend/test_*.py` | Cross-component integration |
| Mock API Tests | `backend/test_mock_api.py` | Mock client validation |
| Frontend Tests | `frontend/test_*.sh` | SSE and streaming tests |

**Running Tests:**

```bash
# Run all pytest tests with coverage
cd backend
pytest --cov apps --cov core

# Run specific test file
pytest apps/projects/tests/test_models.py

# Run Django's test runner (smoke tests)
python manage.py test

# Test Celery and Redis integration
python test_celery_redis.py

# Test mock API clients
python test_mock_api.py

# Test SSE streaming (frontend)
cd frontend
bash test_sse.sh
```

**Sources:** [AGENTS.md:14-15](), [backend/test_mock_api.py:1-198]()

### Mock API System Overview

The mock API system provides three client implementations that simulate external AI services without making real API calls. This is essential for development, testing, and CI/CD pipelines.

```mermaid
graph TB
    subgraph MockClients["Mock Client Classes"]
        MockLLM["MockLLMClient<br/>core/ai_client/mock_llm_client.py"]
        MockT2I["MockText2ImageClient<br/>core/ai_client/mock_text2image_client.py"]
        MockI2V["MockImage2VideoClient<br/>core/ai_client/mock_image2video_client.py"]
    end
    
    subgraph Stages["Pipeline Stage Usage"]
        Rewrite["LLMStageProcessor<br/>stage_type: rewrite"]
        Storyboard["LLMStageProcessor<br/>stage_type: storyboard"]
        ImageGen["Text2ImageStageProcessor<br/>stage_type: image_generation"]
        CameraMove["LLMStageProcessor<br/>stage_type: camera_movement"]
        VideoGen["Image2VideoStageProcessor<br/>stage_type: video_generation"]
    end
    
    subgraph Database["Database Configuration"]
        Migration1["0004_create_mock_providers.py<br/>Creates 3 ModelProvider records"]
        Migration2["0005_create_mock_prompt_templates.py<br/>Creates PromptTemplateSet"]
    end
    
    subgraph TestScript["test_mock_api.py"]
        TestLLM["test_mock_llm_client()<br/>Tests rewrite/storyboard/camera"]
        TestT2I["test_mock_text2image_client()<br/>Tests image generation"]
        TestI2V["test_mock_image2video_client()<br/>Tests video generation"]
    end
    
    Migration1 -->|"Configures"| MockLLM
    Migration1 -->|"Configures"| MockT2I
    Migration1 -->|"Configures"| MockI2V
    
    MockLLM -->|"Used by"| Rewrite
    MockLLM -->|"Used by"| Storyboard
    MockLLM -->|"Used by"| CameraMove
    MockT2I -->|"Used by"| ImageGen
    MockI2V -->|"Used by"| VideoGen
    
    TestLLM -->|"Validates"| MockLLM
    TestT2I -->|"Validates"| MockT2I
    TestI2V -->|"Validates"| MockI2V
```

**Mock Client Characteristics:**

| Client | Response Time | Output Type | Key Features |
|--------|---------------|-------------|--------------|
| `MockLLMClient` | 500ms base | Text/JSON | Stream support, keyword-based responses |
| `MockText2ImageClient` | 1000ms | Image URLs | Deterministic URLs via hash |
| `MockImage2VideoClient` | 2000ms | Video URLs | Camera movement parameters |

The mock clients are production-ready implementations with:
- Response format compatibility with real AI services
- Configurable delays to simulate network latency
- Token usage estimation for LLM calls
- Streaming support for real-time updates
- Deterministic outputs for reproducible tests

**Sources:** [backend/MOCK_API_GUIDE.md:1-50](), [backend/test_mock_api.py:1-198]()

### Test Execution Flow

The following diagram shows how the test script `test_mock_api.py` validates all three mock clients:

```mermaid
sequenceDiagram
    participant Script as test_mock_api.py
    participant LLM as MockLLMClient
    participant T2I as MockText2ImageClient
    participant I2V as MockImage2VideoClient
    
    Script->>Script: "Setup Django environment<br/>DJANGO_SETTINGS_MODULE"
    
    Note over Script,LLM: Test 1: Mock LLM Client
    Script->>LLM: "generate(prompt='改写')<br/>test_mock_llm_client()"
    LLM-->>Script: "AIResponse(text, success=True)"
    Script->>LLM: "generate(prompt='分镜')"
    LLM-->>Script: "JSON storyboard scenes"
    Script->>LLM: "generate(prompt='运镜')"
    LLM-->>Script: "JSON camera movement"
    Script->>LLM: "generate_stream(prompt='测试')"
    LLM-->>Script: "Yield chunks: type='token'"
    LLM-->>Script: "Final chunk: type='done'"
    
    Note over Script,T2I: Test 2: Mock Text2Image Client
    Script->>T2I: "generate(prompt='sunset')<br/>test_mock_text2image_client()"
    T2I-->>Script: "AIResponse(urls=['picsum.photos/...'])"
    Script->>T2I: "generate(sample_count=3)"
    T2I-->>Script: "AIResponse(urls=[3 image URLs])"
    
    Note over Script,I2V: Test 3: Mock Image2Video Client
    Script->>I2V: "generate(image_url, camera_movement)<br/>test_mock_image2video_client()"
    I2V-->>Script: "AIResponse(url, video metadata)"
    
    Script->>Script: "Print success summary<br/>All tests passed"
```

**Running the Test Script:**

```bash
cd backend

# Run complete test suite
python test_mock_api.py

# Expected output:
# ============================================================
# Mock API 客户端完整测试
# ============================================================
# 
# ============================================================
# 测试 Mock LLM 客户端
# ============================================================
# 
# 1. 测试文案改写:
#   成功: True
#   响应长度: XXX 字符
#   ...
# 
# ✓ 所有测试通过!
```

**Sources:** [backend/test_mock_api.py:22-197](), [backend/MOCK_API_GUIDE.md:48-56]()

---

## Development Workflow

### Using Mock APIs During Development

Mock APIs eliminate the need for external API keys and reduce costs during development. The system is configured via database migrations that run automatically.

**Mock Provider Configuration:**

After running migrations, three `ModelProvider` records exist:

| Provider Name | Model Type | Executor Class | Database Record |
|---------------|------------|----------------|-----------------|
| Mock LLM API | `llm` | `core.ai_client.mock_llm_client.MockLLMClient` | Created by `0004_create_mock_providers.py` |
| Mock Text2Image API | `text2image` | `core.ai_client.mock_text2image_client.MockText2ImageClient` | Created by `0004_create_mock_providers.py` |
| Mock Image2Video API | `image2video` | `core.ai_client.mock_image2video_client.MockImage2VideoClient` | Created by `0004_create_mock_providers.py` |

**Configuring a Project to Use Mocks:**

```python
# Via Django shell
python manage.py shell

from apps.projects.models import Project
from apps.models.models import ModelProvider

# Get mock providers
mock_llm = ModelProvider.objects.get(name="Mock LLM API")
mock_t2i = ModelProvider.objects.get(name="Mock Text2Image API")
mock_i2v = ModelProvider.objects.get(name="Mock Image2Video API")

# Create project with mock configuration
project = Project.objects.create(
    name="Development Test Project",
    original_content="A young person's journey in the city"
)

# Configure model providers for each stage
project.model_config = {
    "rewrite": [str(mock_llm.id)],
    "storyboard": [str(mock_llm.id)],
    "image_generation": [str(mock_t2i.id)],
    "camera_movement": [str(mock_llm.id)],
    "video_generation": [str(mock_i2v.id)]
}
project.save()
```

**Verifying Mock Configuration:**

```bash
# Access Django admin
open http://localhost:8000/admin

# Navigate to: 模型管理 → 模型提供商
# Verify three mock providers exist:
# - Mock LLM API (is_active=True)
# - Mock Text2Image API (is_active=True)
# - Mock Image2Video API (is_active=True)

# Navigate to: 提示词管理 → 提示词集
# Verify "Mock API 测试模板集" exists
```

**Sources:** [backend/MOCK_API_GUIDE.md:60-110](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-100]()

### Mock Response Behavior

The mock clients return intelligent responses based on prompt content:

**MockLLMClient Response Logic:**

```python
# From core/ai_client/mock_llm_client.py
# Keywords trigger specific response types:

# "改写" or "rewrite" → Rewritten story content
# "分镜" or "storyboard" or "scene" → JSON array of scenes
# "运镜" or "camera" or "movement" → JSON camera parameters
# Default → Generic mock text
```

**MockText2ImageClient Response Logic:**

```python
# Returns deterministic image URLs based on prompt hash
# Example: "A beautiful sunset" always returns same picsum.photos URL
# Supports multiple images via sample_count parameter
```

**MockImage2VideoClient Response Logic:**

```python
# Returns video URL based on image URL hash
# Includes metadata: width, height, duration, fps
# Accepts camera_movement parameters (though not used in mock)
```

**Sources:** [backend/MOCK_API_GUIDE.md:201-230](), [backend/core/ai_client/mock_llm_client.py:1-200]()

### Database Migrations for Development

Two key migrations set up the development environment:

**Migration 1: Create Mock Providers**

Location: [backend/apps/models/migrations/0004_create_mock_providers.py]()

```python
# Creates three ModelProvider records:
# 1. Mock LLM API
#    - model_type: 'llm'
#    - executor_class: 'core.ai_client.mock_llm_client.MockLLMClient'
#    - api_url: 'http://localhost:8000/api/mock'
#    - is_active: True
#    - is_default: True (for llm type)

# 2. Mock Text2Image API
#    - model_type: 'text2image'
#    - executor_class: 'core.ai_client.mock_text2image_client.MockText2ImageClient'
#    - is_default: True (for text2image type)

# 3. Mock Image2Video API
#    - model_type: 'image2video'
#    - executor_class: 'core.ai_client.mock_image2video_client.MockImage2VideoClient'
#    - is_default: True (for image2video type)
```

**Migration 2: Create Mock Templates**

Location: [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py]()

```python
# Creates PromptTemplateSet: "Mock API 测试模板集"
# Contains 5 PromptTemplate records (one per stage):
# - rewrite: Simple rewrite instruction
# - storyboard: Scene generation instruction
# - image_generation: Image prompt instruction
# - camera_movement: Camera movement instruction
# - video_generation: Video generation instruction

# Each template includes:
# - template_content: Jinja2 template string
# - variables: JSON schema for required variables
# - model_provider: Reference to corresponding mock provider
```

**Running Migrations:**

```bash
cd backend

# Run all pending migrations
python manage.py migrate

# Check migration status
python manage.py showmigrations

# Verify specific migration applied
python manage.py showmigrations models
python manage.py showmigrations prompts

# Rollback if needed (not recommended)
python manage.py migrate models 0003
python manage.py migrate prompts 0004
```

**Sources:** [backend/MOCK_API_GUIDE.md:34-46](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-100](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:1-100]()

### Development Environment Validation

After setup, validate that all components work correctly:

```mermaid
flowchart TD
    Start["Start Development Environment"] --> CheckDocker{"Using Docker?"}
    
    CheckDocker -->|"Yes"| DockerUp["docker-compose up -d"]
    CheckDocker -->|"No"| StartServices["Start services manually<br/>Redis, Django, Celery, Frontend"]
    
    DockerUp --> Migrate["docker-compose exec backend<br/>python manage.py migrate"]
    StartServices --> MigrateLocal["python manage.py migrate"]
    
    Migrate --> CheckMigrations["python manage.py showmigrations"]
    MigrateLocal --> CheckMigrations
    
    CheckMigrations --> TestMock["python test_mock_api.py"]
    
    TestMock --> TestResult{"All tests pass?"}
    TestResult -->|"Yes"| AccessAdmin["Access Django Admin<br/>http://localhost:8000/admin"]
    TestResult -->|"No"| Debug["Check error messages<br/>Verify Redis running<br/>Check migrations"]
    
    AccessAdmin --> VerifyProviders["Verify 3 mock providers<br/>in 模型管理 → 模型提供商"]
    VerifyProviders --> VerifyTemplates["Verify mock template set<br/>in 提示词管理 → 提示词集"]
    VerifyTemplates --> CreateProject["Create test project<br/>with mock providers"]
    CreateProject --> TestPipeline["Execute pipeline stage<br/>Verify mock response"]
    TestPipeline --> Success["✓ Development environment ready"]
    
    Debug --> FixIssues["Fix issues"]
    FixIssues --> TestMock
```

**Validation Checklist:**

| Step | Command | Expected Result |
|------|---------|-----------------|
| 1. Services running | `docker-compose ps` or check processes | All services "Up" or running |
| 2. Migrations applied | `python manage.py showmigrations` | All migrations marked `[X]` |
| 3. Mock providers exist | Django Admin → 模型管理 | 3 mock providers visible |
| 4. Mock templates exist | Django Admin → 提示词管理 | "Mock API 测试模板集" visible |
| 5. Mock tests pass | `python test_mock_api.py` | "✓ 所有测试通过!" |
| 6. Frontend accessible | Open http://localhost:3000 | Vue app loads |
| 7. Backend accessible | Open http://localhost:8000/admin | Django admin loads |

**Sources:** [backend/test_mock_api.py:159-197](), [backend/MOCK_API_GUIDE.md:326-356]()

---

## Debugging and Troubleshooting

### Common Development Issues

**Issue 1: Migrations Not Applied**

```bash
# Symptom: Mock providers not found in database
# Solution:
python manage.py migrate
python manage.py showmigrations

# If migrations conflict:
python manage.py migrate --fake models 0004
python manage.py migrate models 0004
```

**Issue 2: Redis Connection Failed**

```bash
# Symptom: Celery worker or Django cannot connect to Redis
# Check Redis status:
redis-cli ping  # Should return "PONG"

# Docker:
docker-compose ps redis
docker-compose logs redis

# Local:
sudo systemctl status redis
# or
brew services list | grep redis
```

**Issue 3: Test Script Fails**

```bash
# Symptom: test_mock_api.py throws errors
# Verify Django settings module:
export DJANGO_SETTINGS_MODULE=config.settings.development

# Check working directory:
cd backend  # Must be in backend directory
python test_mock_api.py

# Verify imports work:
python -c "from core.ai_client.mock_llm_client import MockLLMClient; print('OK')"
```

**Issue 4: Frontend Cannot Reach Backend**

```bash
# Check backend is running:
curl http://localhost:8000/api/v1/projects/

# Check CORS settings in config/settings/development.py:
# CORS_ALLOWED_ORIGINS should include http://localhost:3000

# Check frontend proxy configuration in frontend/vue.config.js:
# Should proxy /api to http://localhost:8000
```

**Sources:** [backend/MOCK_API_GUIDE.md:326-356](), [AGENTS.md:8-15]()

### Logging and Debugging Tools

**Django Debug Toolbar:**

Available in development mode at http://localhost:8000 when `DEBUG=True` in settings.

**Celery Task Monitoring:**

```bash
# View active tasks
celery -A config inspect active

# View scheduled tasks
celery -A config inspect scheduled

# Purge all tasks
celery -A config purge

# View worker stats
celery -A config inspect stats
```

**Redis Monitoring:**

```bash
# Connect to Redis CLI
redis-cli

# Select database and view keys
SELECT 0  # Celery task queue
KEYS *

SELECT 2  # Pub/Sub channels
PUBSUB CHANNELS

SELECT 3  # Django Channels
KEYS *

# Monitor real-time commands
MONITOR
```

**Database Inspection:**

```bash
# Django shell
python manage.py shell

# Check mock providers
from apps.models.models import ModelProvider
ModelProvider.objects.filter(name__contains="Mock")

# Check projects
from apps.projects.models import Project
Project.objects.all()

# Check project stages
from apps.projects.models import ProjectStage
ProjectStage.objects.filter(project_id=<project_id>)
```

**Sources:** [config/settings/development.py:1-200](), [AGENTS.md:14-15]()

---

## Continuous Integration and Testing

### CI/CD Pipeline

The platform uses pytest for automated testing in CI/CD environments. Mock APIs enable testing without external dependencies.

**GitHub Actions Example:**

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379
    
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements/development.txt
      
      - name: Run migrations
        run: |
          cd backend
          python manage.py migrate
        env:
          DJANGO_SETTINGS_MODULE: config.settings.development
      
      - name: Run mock API tests
        run: |
          cd backend
          python test_mock_api.py
      
      - name: Run pytest
        run: |
          cd backend
          pytest --cov apps --cov core
```

**Coverage Requirements:**

```bash
# Generate coverage report
pytest --cov apps --cov core --cov-report=html

# View in browser
open htmlcov/index.html

# Enforce minimum coverage
pytest --cov apps --cov core --cov-fail-under=80
```

**Sources:** [AGENTS.md:14-15](), [backend/test_mock_api.py:1-198]()

### Testing Best Practices

**1. Use Mock APIs for Fast Tests**

```python
# Good: Fast, deterministic
from apps.models.models import ModelProvider

def test_pipeline_with_mock():
    mock_llm = ModelProvider.objects.get(name="Mock LLM API")
    project.model_config = {"rewrite": [str(mock_llm.id)]}
    # Run test...

# Avoid: Slow, requires API keys
def test_pipeline_with_real_api():
    real_llm = ModelProvider.objects.get(name="OpenAI GPT-4")
    # Requires OPENAI_API_KEY, costs money, slow
```

**2. Test Each Stage Independently**

```python
# Test individual stage processors
from core.pipeline.llm_stage_processor import LLMStageProcessor

def test_rewrite_stage():
    processor = LLMStageProcessor(stage_type="rewrite")
    result = processor.process(project_stage, input_data)
    assert result.success
```

**3. Use Fixtures for Common Setup**

```python
import pytest
from apps.projects.models import Project

@pytest.fixture
def mock_project():
    """Create project configured with mock providers"""
    project = Project.objects.create(
        name="Test Project",
        original_content="Test content"
    )
    # Configure mock providers
    return project

def test_with_fixture(mock_project):
    # Use pre-configured project
    assert mock_project.model_config is not None
```

**4. Clean Up After Tests**

```python
import pytest

@pytest.fixture(autouse=True)
def cleanup_storage():
    """Clean up generated files after each test"""
    yield
    # Cleanup code runs after test
    import shutil
    shutil.rmtree("storage/test", ignore_errors=True)
```

**Sources:** [AGENTS.md:14-16](), [backend/test_mock_api.py:22-197]()

---

# Page: Mock API Usage Guide

# Mock API Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/MOCK_API_GUIDE.md

</details>



## Purpose and Scope

This page provides comprehensive documentation for the Mock API system, a development and testing infrastructure that simulates external AI service calls without requiring API keys or incurring costs. The Mock API system enables developers to validate pipeline workflows, test frontend integrations, and run automated tests in isolation from production AI services.

This guide covers the three mock client implementations (`MockLLMClient`, `MockText2ImageClient`, `MockImage2VideoClient`), their configuration through database migrations, usage patterns, and HTTP endpoints. For details on how these mock clients integrate with the broader model provider system, see [Model Provider System](#6.1). For information on testing mock client functionality, see [Testing Mock Clients](#9.2).

---

## Mock API System Architecture

The Mock API system provides drop-in replacements for external AI services across all three major service types used in the video generation pipeline.

```mermaid
graph TB
    subgraph "Pipeline Stages"
        Rewrite["Stage 1: Rewrite<br/>LLMStageProcessor"]
        Storyboard["Stage 2: Storyboard<br/>LLMStageProcessor"]
        ImageGen["Stage 3: Image Generation<br/>Text2ImageStageProcessor"]
        Camera["Stage 4: Camera Movement<br/>LLMStageProcessor"]
        VideoGen["Stage 5: Video Generation<br/>Image2VideoStageProcessor"]
    end
    
    subgraph "AI Client Factory"
        Factory["create_ai_client()<br/>core.ai_client.create_client"]
        Factory --> Selection{"executor_class from<br/>ModelProvider"}
    end
    
    subgraph "Mock Implementations"
        MockLLM["MockLLMClient<br/>mock_llm_client.py"]
        MockT2I["MockText2ImageClient<br/>mock_text2image_client.py"]
        MockI2V["MockImage2VideoClient<br/>mock_image2video_client.py"]
    end
    
    subgraph "Mock Providers in DB"
        ProviderLLM["ModelProvider:<br/>name='Mock LLM API'<br/>model_type='llm'<br/>executor_class='core.ai_client.mock_llm_client.MockLLMClient'"]
        ProviderT2I["ModelProvider:<br/>name='Mock Text2Image API'<br/>model_type='text2image'<br/>executor_class='core.ai_client.mock_text2image_client.MockText2ImageClient'"]
        ProviderI2V["ModelProvider:<br/>name='Mock Image2Video API'<br/>model_type='image2video'<br/>executor_class='core.ai_client.mock_image2video_client.MockImage2VideoClient'"]
    end
    
    subgraph "HTTP Endpoints"
        APIRoot["/api/mock/<br/>MockAPIView"]
        LLMAPI["/api/mock/llm/<br/>MockLLMAPIView"]
        T2IAPI["/api/mock/text2image/<br/>MockText2ImageAPIView"]
        I2VAPI["/api/mock/image2video/<br/>MockImage2VideoAPIView"]
    end
    
    Rewrite --> Factory
    Storyboard --> Factory
    Camera --> Factory
    ImageGen --> Factory
    VideoGen --> Factory
    
    Selection -->|llm| MockLLM
    Selection -->|text2image| MockT2I
    Selection -->|image2video| MockI2V
    
    ProviderLLM -.->|configured via| MockLLM
    ProviderT2I -.->|configured via| MockT2I
    ProviderI2V -.->|configured via| MockI2V
    
    MockLLM -.->|also accessible via| LLMAPI
    MockT2I -.->|also accessible via| T2IAPI
    MockI2V -.->|also accessible via| I2VAPI
    
    APIRoot --> LLMAPI
    APIRoot --> T2IAPI
    APIRoot --> I2VAPI
    
    style MockLLM fill:#f9f9f9
    style MockT2I fill:#f9f9f9
    style MockI2V fill:#f9f9f9
    style Factory fill:#e8e8e8
```

**Architecture Overview**: The Mock API system integrates seamlessly with the model provider infrastructure. Mock clients are registered as `ModelProvider` instances with their `executor_class` fields pointing to the mock implementations. When `create_ai_client()` is called, it dynamically imports and instantiates the appropriate mock client. Additionally, HTTP endpoints expose mock functionality for external tools and frontend development.

**Sources**: [backend/core/ai_client/mock_llm_client.py](), [backend/core/ai_client/mock_text2image_client.py](), [backend/core/ai_client/mock_image2video_client.py](), [backend/apps/models/migrations/0004_create_mock_providers.py]()

---

## Mock Client Implementations

### MockLLMClient

The `MockLLMClient` class provides mock responses for all text generation stages: rewrite, storyboard, and camera movement.

```mermaid
graph TB
    subgraph "MockLLMClient Class"
        Init["__init__()<br/>api_url, api_key, model_name"]
        Generate["generate()<br/>async method"]
        GenerateStream["generate_stream()<br/>async generator"]
        DetectType["_detect_response_type()<br/>keyword matching"]
    end
    
    subgraph "Response Type Detection"
        DetectType --> Check1{"prompt contains<br/>'改写' or 'rewrite'?"}
        Check1 -->|Yes| Rewrite["Return MOCK_RESPONSES['rewrite']<br/>Enhanced story text"]
        Check1 -->|No| Check2{"prompt contains<br/>'分镜' or 'storyboard'?"}
        Check2 -->|Yes| Storyboard["Return MOCK_RESPONSES['storyboard']<br/>JSON scene array"]
        Check2 -->|No| Check3{"prompt contains<br/>'运镜' or 'camera'?"}
        Check3 -->|Yes| Camera["Return MOCK_RESPONSES['camera']<br/>JSON camera parameters"]
        Check3 -->|No| Default["Return MOCK_RESPONSES['default']<br/>Generic text"]
    end
    
    subgraph "Response Formatting"
        Rewrite --> Format["Format as AIResponse:<br/>- content: str<br/>- usage: TokenUsage<br/>- model: str"]
        Storyboard --> Format
        Camera --> Format
        Default --> Format
        
        Format --> Delay["asyncio.sleep(0.5)<br/>Simulate API latency"]
    end
    
    subgraph "Streaming Mode"
        GenerateStream --> Chunk1["Yield chunk 1<br/>50ms delay"]
        Chunk1 --> Chunk2["Yield chunk 2<br/>50ms delay"]
        Chunk2 --> ChunkN["Yield chunk N<br/>50ms delay"]
    end
    
    Generate --> DetectType
    
    style MockLLMClient fill:#f0f0f0
    style Format fill:#e8e8e8
```

**Response Type Detection**: The `_detect_response_type()` method analyzes the prompt string for specific keywords to determine which mock response template to use. This enables the same client to serve all three LLM-based stages with contextually appropriate responses.

**Token Usage Estimation**: The client estimates token usage as `len(content) // 4`, providing realistic usage metrics for testing without actual API consumption.

**Sources**: [backend/core/ai_client/mock_llm_client.py:1-150]()

#### Mock LLM Response Templates

| Response Type | Keywords | Format | Content |
|--------------|----------|--------|---------|
| `rewrite` | 改写, rewrite, 润色, 优化文案 | Plain text | Enhanced narrative with dramatic elements |
| `storyboard` | 分镜, storyboard, 场景, scene | JSON array | 3-5 scenes with descriptions, narration, image prompts, duration, camera hints |
| `camera` | 运镜, camera, 镜头, movement | JSON object | `movement_type` (zoom_in, pan_right, etc.) and parameters |
| `default` | (no match) | Plain text | Generic mock content |

**Sources**: [backend/core/ai_client/mock_llm_client.py:15-100]()

### MockText2ImageClient

The `MockText2ImageClient` generates placeholder image URLs using the `picsum.photos` service, providing deterministic image generation for testing.

```mermaid
graph LR
    subgraph "MockText2ImageClient"
        Init["__init__()<br/>api_url, api_key, model_name"]
        Generate["generate()<br/>synchronous method"]
        HashPrompt["_hash_prompt()<br/>MD5 hash of prompt"]
    end
    
    subgraph "Image Generation Logic"
        Generate --> Hash["Hash prompt text<br/>hashlib.md5()"]
        Hash --> Seed["Extract seed from hash<br/>Use for picsum.photos"]
        Seed --> BuildURL["Build URL:<br/>https://picsum.photos/seed/{seed}/{width}/{height}"]
        BuildURL --> Multiple{"sample_count > 1?"}
        Multiple -->|Yes| Loop["Generate multiple URLs<br/>with different seeds"]
        Multiple -->|No| Single["Single image URL"]
    end
    
    subgraph "Response Format"
        Loop --> Format["ImageGenerationResponse:<br/>- images: List[ImageData]<br/>- metadata: dict"]
        Single --> Format
        Format --> ImageData["ImageData:<br/>- url: str<br/>- width: int<br/>- height: int<br/>- seed: str"]
    end
    
    Generate --> Delay["time.sleep(1.0)<br/>Simulate generation time"]
    
    style MockText2ImageClient fill:#f0f0f0
```

**Deterministic Generation**: The same prompt always generates the same image seed, ensuring reproducible test results. This is critical for regression testing and visual comparisons.

**Picsum Integration**: The client uses `https://picsum.photos/seed/{seed}/{width}/{height}` which returns high-quality placeholder images. The service is free and requires no authentication.

**Sources**: [backend/core/ai_client/mock_text2image_client.py:1-100]()

### MockImage2VideoClient

The `MockImage2VideoClient` returns pre-defined example video URLs with realistic metadata.

```mermaid
graph TB
    subgraph "MockImage2VideoClient"
        Init["__init__()<br/>api_url, api_key, model_name"]
        Generate["generate()<br/>async method"]
        SelectVideo["_select_video_url()<br/>based on image_url hash"]
    end
    
    subgraph "Video Selection Logic"
        Generate --> Hash["Hash image_url"]
        Hash --> Select["Select from MOCK_VIDEO_URLS<br/>using hash % len(urls)"]
        Select --> VideoURL["Example video URL:<br/>sample-videos.com"]
    end
    
    subgraph "Camera Movement Integration"
        Generate --> CheckCamera{"camera_movement<br/>provided?"}
        CheckCamera -->|Yes| Extract["Extract movement_type<br/>from camera_movement dict"]
        CheckCamera -->|No| DefaultCam["Use default movement"]
        Extract --> Metadata["Include in metadata"]
    end
    
    subgraph "Response Format"
        VideoURL --> Format["VideoGenerationResponse:<br/>- video_url: str<br/>- width: 1920<br/>- height: 1080<br/>- duration: float<br/>- fps: 24<br/>- metadata: dict"]
        Metadata --> Format
        Format --> Delay["asyncio.sleep(2.0)<br/>Simulate video generation"]
    end
    
    style MockImage2VideoClient fill:#f0f0f0
```

**Camera Movement Support**: The client accepts and echoes back camera movement parameters, enabling testing of the full pipeline including stage 4 (camera movement) integration with stage 5 (video generation).

**Sources**: [backend/core/ai_client/mock_image2video_client.py:1-120]()

---

## Configuration via Database Migrations

Mock providers and prompt templates are automatically configured through Django migrations, eliminating manual setup.

### Mock Provider Creation Migration

```mermaid
graph TB
    Migration["0004_create_mock_providers.py<br/>apps/models/migrations/"]
    
    Migration --> Create1["Create ModelProvider<br/>name='Mock LLM API'"]
    Migration --> Create2["Create ModelProvider<br/>name='Mock Text2Image API'"]
    Migration --> Create3["Create ModelProvider<br/>name='Mock Image2Video API'"]
    
    Create1 --> Config1["provider_type='llm'<br/>model_name='mock-llm-v1'<br/>executor_class='core.ai_client.mock_llm_client.MockLLMClient'<br/>api_url='http://localhost:8000/api/mock'<br/>api_key='mock-key'"]
    
    Create2 --> Config2["provider_type='text2image'<br/>model_name='mock-text2image-v1'<br/>executor_class='core.ai_client.mock_text2image_client.MockText2ImageClient'<br/>api_url='http://localhost:8000/api/mock'<br/>api_key='mock-key'"]
    
    Create3 --> Config3["provider_type='image2video'<br/>model_name='mock-image2video-v1'<br/>executor_class='core.ai_client.mock_image2video_client.MockImage2VideoClient'<br/>api_url='http://localhost:8000/api/mock'<br/>api_key='mock-key'"]
    
    Config1 --> Set1["is_default=True<br/>is_active=True"]
    Config2 --> Set2["is_default=True<br/>is_active=True"]
    Config3 --> Set3["is_default=True<br/>is_active=True"]
    
    style Migration fill:#e8e8e8
```

**Migration Execution**: Run `python manage.py migrate` to automatically create all three mock providers with appropriate configurations. The providers are marked as default and active, making them immediately usable for new projects.

**Sources**: [backend/apps/models/migrations/0004_create_mock_providers.py]()

### Mock Template Creation Migration

```mermaid
graph TB
    Migration["0005_create_mock_prompt_templates.py<br/>apps/prompts/migrations/"]
    
    Migration --> CreateSet["Create PromptTemplateSet<br/>name='Mock API 测试模板集'<br/>description='用于测试 Mock API 的提示词模板集'"]
    
    CreateSet --> T1["Create PromptTemplate<br/>stage_type='rewrite'<br/>template_content='请改写以下内容...'"]
    
    CreateSet --> T2["Create PromptTemplate<br/>stage_type='storyboard'<br/>template_content='请生成分镜...'"]
    
    CreateSet --> T3["Create PromptTemplate<br/>stage_type='image_generation'<br/>template_content='根据分镜生成图片...'"]
    
    CreateSet --> T4["Create PromptTemplate<br/>stage_type='camera_movement'<br/>template_content='生成运镜参数...'"]
    
    CreateSet --> T5["Create PromptTemplate<br/>stage_type='video_generation'<br/>template_content='根据图片生成视频...'"]
    
    T1 --> Link1["Link to MockLLM provider"]
    T2 --> Link2["Link to MockLLM provider"]
    T3 --> Link3["Link to MockT2I provider"]
    T4 --> Link4["Link to MockLLM provider"]
    T5 --> Link5["Link to MockI2V provider"]
    
    style Migration fill:#e8e8e8
    style CreateSet fill:#f0f0f0
```

**Template Set Structure**: The migration creates a complete template set with all five stages pre-configured to use mock providers. Projects using this template set will automatically route all stages through mock implementations.

**Sources**: [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py]()

---

## Usage Methods

### Method 1: Django Admin Configuration

The simplest method for configuring mock APIs is through the Django admin interface.

**Navigation Path**:
1. Access Django Admin at `http://localhost:8000/admin`
2. Navigate to **模型管理 → 模型提供商** to view mock providers
3. Navigate to **提示词管理 → 提示词集** to view mock template set
4. Navigate to **项目管理 → 项目** to create a new project
5. Select "Mock API 测试模板集" as the `prompt_template_set`
6. Optionally configure `model_config` field to explicitly assign mock providers per stage

**Verification**: After creating a project with the mock template set, execute stages through the ProjectDetail view. Progress should complete within seconds without external API calls.

**Sources**: [backend/MOCK_API_GUIDE.md:60-81]()

### Method 2: REST API Configuration

Programmatic configuration through the REST API enables automation and testing scripts.

```mermaid
sequenceDiagram
    participant Client as API Client
    participant API as ProjectViewSet
    participant DB as Database
    participant Factory as create_ai_client
    participant Mock as MockLLMClient
    
    Client->>API: POST /api/v1/projects/
    Note over Client,API: {name, description, original_content,<br/>prompt_template_set: <mock_set_uuid>}
    API->>DB: Create Project instance
    DB-->>API: project_id
    API-->>Client: {id, name, ...}
    
    Client->>API: POST /api/v1/projects/{id}/configure_models/
    Note over Client,API: {rewrite: [<mock_llm_uuid>],<br/>storyboard: [<mock_llm_uuid>], ...}
    API->>DB: Update project.model_config
    DB-->>API: Success
    API-->>Client: {status: "configured"}
    
    Client->>API: POST /api/v1/projects/{id}/execute_stage/
    Note over Client,API: {stage_type: "rewrite"}
    API->>Factory: create_ai_client(mock_provider)
    Factory->>Mock: Instantiate MockLLMClient
    Mock-->>Factory: client instance
    Factory-->>API: client
    API->>Mock: generate(prompt)
    Mock-->>API: AIResponse
    API->>DB: Update ProjectStage
    API-->>Client: {task_id, status}
```

**API Endpoint Flow**: The `configure_models` endpoint allows fine-grained control over which provider handles each stage. If not configured, the system falls back to the template set's default providers (see [Model Provider System](#6.1)).

**Sources**: [backend/MOCK_API_GUIDE.md:82-110]()

### Method 3: Direct Python Usage

For unit tests, debugging, or custom scripts, mock clients can be instantiated directly.

**Synchronous LLM Example**:
```python
from core.ai_client.mock_llm_client import MockLLMClient
import asyncio

async def test_rewrite():
    client = MockLLMClient(
        api_url="http://localhost:8000/api/mock",
        api_key="mock-key",
        model_name="mock-llm-v1"
    )
    
    response = await client.generate(
        prompt="请改写以下内容：一个年轻人追求梦想的故事",
        max_tokens=500,
        temperature=0.7
    )
    
    print(f"Content: {response.content}")
    print(f"Tokens: {response.usage.total_tokens}")

asyncio.run(test_rewrite())
```

**Image Generation Example**:
```python
from core.ai_client.mock_text2image_client import MockText2ImageClient

client = MockText2ImageClient(
    api_url="http://localhost:8000/api/mock",
    api_key="mock-key",
    model_name="mock-text2image-v1"
)

response = client.generate(
    prompt="A beautiful sunset over mountains",
    width=1024,
    height=1024,
    sample_count=2
)

for img in response.images:
    print(f"Image URL: {img.url}")
```

**Video Generation Example**:
```python
from core.ai_client.mock_image2video_client import MockImage2VideoClient
import asyncio

async def test_video():
    client = MockImage2VideoClient(
        api_url="http://localhost:8000/api/mock",
        api_key="mock-key",
        model_name="mock-image2video-v1"
    )
    
    response = await client.generate(
        image_url="https://picsum.photos/1024/1024",
        camera_movement={"movement_type": "zoom_in", "speed": 1.5},
        duration=3.0,
        fps=24
    )
    
    print(f"Video URL: {response.video_url}")
    print(f"Duration: {response.duration}s")

asyncio.run(test_video())
```

**Sources**: [backend/MOCK_API_GUIDE.md:112-157](), [backend/core/ai_client/mock_llm_client.py](), [backend/core/ai_client/mock_text2image_client.py](), [backend/core/ai_client/mock_image2video_client.py]()

### Method 4: HTTP Endpoint Access

Mock API functionality is exposed through RESTful HTTP endpoints for integration with external tools or frontend development.

```mermaid
graph LR
    subgraph "HTTP Endpoints"
        Root["/api/mock/<br/>GET"]
        LLM["/api/mock/llm/<br/>POST"]
        T2I["/api/mock/text2image/<br/>POST"]
        I2V["/api/mock/image2video/<br/>POST"]
    end
    
    subgraph "Request Bodies"
        LLM --> LLMReq["JSON:<br/>{prompt: str,<br/>max_tokens: int,<br/>temperature: float,<br/>stream: bool}"]
        T2I --> T2IReq["JSON:<br/>{prompt: str,<br/>width: int,<br/>height: int,<br/>sample_count: int}"]
        I2V --> I2VReq["JSON:<br/>{image_url: str,<br/>camera_movement: dict,<br/>duration: float,<br/>fps: int}"]
    end
    
    subgraph "Response Formats"
        LLMReq --> LLMResp["JSON:<br/>{content: str,<br/>usage: {prompt_tokens, completion_tokens},<br/>model: str}<br/><br/>OR<br/><br/>SSE Stream (if stream=true):<br/>data: {'{delta: {content: ...}}'}<br/>data: [DONE]"]
        T2IReq --> T2IResp["JSON:<br/>{images: [{url, width, height, seed}],<br/>metadata: {...}}"]
        I2VReq --> I2VResp["JSON:<br/>{video_url: str,<br/>width: int, height: int,<br/>duration: float, fps: int,<br/>metadata: {...}}"]
    end
    
    Root --> List["JSON:<br/>{endpoints: {llm, text2image, image2video},<br/>description: ...}"]
    
    style Root fill:#e8e8e8
    style LLM fill:#f0f0f0
    style T2I fill:#f0f0f0
    style I2V fill:#f0f0f0
```

**cURL Examples**:

```bash
# Get available endpoints
curl -X GET http://localhost:8000/api/mock/

# LLM generation (non-streaming)
curl -X POST http://localhost:8000/api/mock/llm/ \
  -H "Content-Type: application/json" \
  -d '{"prompt": "请改写以下故事", "max_tokens": 500}'

# LLM streaming (SSE format)
curl -N -X POST http://localhost:8000/api/mock/llm/ \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"prompt": "请改写以下故事", "stream": true}'

# Text-to-image generation
curl -X POST http://localhost:8000/api/mock/text2image/ \
  -H "Content-Type: application/json" \
  -d '{"prompt": "A beautiful sunset", "width": 1024, "height": 1024, "sample_count": 2}'

# Image-to-video generation
curl -X POST http://localhost:8000/api/mock/image2video/ \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://picsum.photos/1024/1024", "duration": 3.0, "fps": 24}'
```

**SSE Streaming Format**: When `stream=true` is set in the LLM endpoint, the response format mimics OpenAI's streaming API with Server-Sent Events, making it compatible with SSE client libraries.

**Sources**: [backend/MOCK_API_GUIDE.md:159-198]()

---

## Mock Response Behavior

### LLM Response Type Detection

The `MockLLMClient` implements intelligent response routing based on prompt analysis.

```mermaid
graph TB
    Prompt["Incoming prompt string"]
    
    Prompt --> Lower["Convert to lowercase"]
    Lower --> Check1{"Contains:<br/>'改写' or 'rewrite' or<br/>'润色' or '优化文案'?"}
    
    Check1 -->|Yes| Rewrite["Response Type: REWRITE<br/><br/>Content:<br/>'在一座繁华的都市中，年轻的李明怀揣着...'<br/><br/>Format: Plain text<br/>Length: ~300 characters"]
    
    Check1 -->|No| Check2{"Contains:<br/>'分镜' or 'storyboard' or<br/>'场景' or 'scene'?"}
    
    Check2 -->|Yes| Storyboard["Response Type: STORYBOARD<br/><br/>Content:<br/>[{scene_number, description,<br/>narration_text, image_prompt,<br/>duration_seconds, camera_movement_hint}, ...]<br/><br/>Format: JSON array<br/>Count: 3-5 scenes"]
    
    Check2 -->|No| Check3{"Contains:<br/>'运镜' or 'camera' or<br/>'镜头' or 'movement'?"}
    
    Check3 -->|Yes| Camera["Response Type: CAMERA<br/><br/>Content:<br/>{movement_type: 'zoom_in',<br/>speed: 1.0,<br/>start_position: {...},<br/>end_position: {...}}<br/><br/>Format: JSON object"]
    
    Check3 -->|No| Default["Response Type: DEFAULT<br/><br/>Content:<br/>'这是一个模拟的 LLM 响应。...'<br/><br/>Format: Plain text<br/>Length: ~100 characters"]
    
    Rewrite --> Return["Return AIResponse object:<br/>- content: str<br/>- usage: TokenUsage<br/>- model: 'mock-llm-v1'<br/>- finish_reason: 'stop'"]
    Storyboard --> Return
    Camera --> Return
    Default --> Return
    
    style Check1 fill:#f0f0f0
    style Check2 fill:#f0f0f0
    style Check3 fill:#f0f0f0
```

**Keyword Matching Strategy**: The detection uses case-insensitive substring matching on both Chinese and English keywords. This dual-language support accommodates prompts in either language.

**Storyboard Response Structure**:
```json
[
  {
    "scene_number": 1,
    "description": "城市清晨，高楼大厦间的街道",
    "narration_text": "在这座繁华的都市中，年轻的李明踏上了追梦之旅。",
    "image_prompt": "Early morning city street with tall buildings, soft golden light, cinematic",
    "duration_seconds": 3.0,
    "camera_movement_hint": "slow_push_in"
  },
  // ... more scenes
]
```

**Camera Movement Response Structure**:
```json
{
  "movement_type": "zoom_in",
  "speed": 1.0,
  "start_position": {"x": 0, "y": 0, "z": 0},
  "end_position": {"x": 0, "y": 0, "z": 5}
}
```

**Sources**: [backend/core/ai_client/mock_llm_client.py:60-100](), [backend/MOCK_API_GUIDE.md:199-219]()

### Text-to-Image Response Generation

The `MockText2ImageClient` uses deterministic hashing to ensure reproducible image generation.

```mermaid
graph LR
    Prompt["Input prompt:<br/>'A beautiful sunset'"]
    
    Prompt --> Hash["Compute MD5 hash:<br/>hashlib.md5(prompt.encode())"]
    Hash --> Hex["Get hex digest:<br/>'abc123def456...'"]
    Hex --> Truncate["Take first 8 chars:<br/>'abc123de'"]
    
    Truncate --> Seed["seed = 'abc123de'"]
    
    Seed --> Loop{"sample_count > 1?"}
    
    Loop -->|Yes| Multi["Generate multiple seeds:<br/>seed_1 = seed + '0'<br/>seed_2 = seed + '1'<br/>..."]
    Loop -->|No| Single["Use single seed"]
    
    Multi --> URLs["Build URLs:<br/>https://picsum.photos/seed/abc123de0/1024/1024<br/>https://picsum.photos/seed/abc123de1/1024/1024"]
    Single --> URLs
    
    URLs --> Response["ImageGenerationResponse:<br/>{images: [<br/>  {url, width, height, seed},<br/>  ...<br/>],<br/>metadata: {prompt, model}}"]
    
    style Hash fill:#f0f0f0
    style URLs fill:#e8e8e8
```

**Determinism Guarantee**: The same prompt and dimensions will always produce the same seed, ensuring that tests can verify exact image URLs. This is crucial for integration tests that validate the entire pipeline.

**Picsum Service**: The `picsum.photos` service provides high-quality, royalty-free placeholder images. The `/seed/` endpoint ensures consistent results for a given seed value.

**Sources**: [backend/core/ai_client/mock_text2image_client.py:40-80](), [backend/MOCK_API_GUIDE.md:220-230]()

### Image-to-Video Response Generation

The `MockImage2VideoClient` selects from a predefined list of example videos.

```mermaid
graph TB
    Input["Input parameters:<br/>- image_url<br/>- camera_movement<br/>- duration<br/>- fps"]
    
    Input --> HashImage["Hash image_url:<br/>hashlib.md5(image_url.encode())"]
    HashImage --> Index["index = hash % len(MOCK_VIDEO_URLS)"]
    
    Index --> Select["Select video URL:<br/>MOCK_VIDEO_URLS[index]"]
    
    Input --> ExtractCam{"camera_movement<br/>provided?"}
    ExtractCam -->|Yes| ParseCam["Extract movement_type:<br/>camera_movement['movement_type']"]
    ExtractCam -->|No| DefaultCam["movement_type = 'static'"]
    
    Select --> Metadata["Build metadata dict:<br/>{<br/>  camera_movement: {...},<br/>  original_image: image_url,<br/>  model: 'mock-image2video-v1'<br/>}"]
    
    ParseCam --> Metadata
    DefaultCam --> Metadata
    
    Metadata --> Response["VideoGenerationResponse:<br/>{<br/>  video_url: str,<br/>  width: 1920,<br/>  height: 1080,<br/>  duration: duration,<br/>  fps: fps,<br/>  metadata: dict<br/>}"]
    
    style Select fill:#f0f0f0
    style Response fill:#e8e8e8
```

**Video URL List**: The `MOCK_VIDEO_URLS` constant contains publicly accessible example video URLs. These can be customized by editing [backend/core/ai_client/mock_image2video_client.py:15-25]().

**Camera Movement Integration**: The client accepts camera movement parameters from stage 4 and includes them in the response metadata, enabling end-to-end testing of the camera movement → video generation workflow.

**Sources**: [backend/core/ai_client/mock_image2video_client.py:80-120](), [backend/MOCK_API_GUIDE.md:225-230]()

---

## Performance Characteristics

### Simulated Latencies

Mock clients introduce artificial delays to simulate real API behavior, helping identify timing-related bugs.

| Client | Operation | Latency | Implementation |
|--------|-----------|---------|----------------|
| `MockLLMClient` | `generate()` | 500ms | `asyncio.sleep(0.5)` |
| `MockLLMClient` | `generate_stream()` | 50ms per chunk | `asyncio.sleep(0.05)` between chunks |
| `MockText2ImageClient` | `generate()` | 1000ms | `time.sleep(1.0)` |
| `MockImage2VideoClient` | `generate()` | 2000ms | `asyncio.sleep(2.0)` |

**Rationale**: These delays approximate real-world API response times. LLM streaming chunks are delivered quickly (50ms) to simulate token streaming, while bulk operations have longer delays.

**Customization**: Adjust delays by modifying the sleep calls in the respective client files: [mock_llm_client.py:130](), [mock_text2image_client.py:90](), [mock_image2video_client.py:110]().

### Token Usage Calculation

The `MockLLMClient` estimates token usage using a simple heuristic:

```
prompt_tokens = len(prompt) // 4
completion_tokens = len(content) // 4
total_tokens = prompt_tokens + completion_tokens
```

**Sources**: [backend/core/ai_client/mock_llm_client.py:140-145]()

---

## Validation and Testing

### Running the Mock API Test Suite

A comprehensive test script validates all mock client functionality.

```bash
cd backend
uv run python test_mock_api.py
```

**Test Coverage**:
- Mock provider creation and configuration
- Mock template set creation and linking
- `MockLLMClient` response type detection (rewrite, storyboard, camera, default)
- `MockLLMClient` streaming functionality
- `MockText2ImageClient` deterministic image generation
- `MockImage2VideoClient` video generation with camera movement

**Expected Output**:
```
Testing Mock LLM Client...
✓ Rewrite response detected
✓ Storyboard response detected and valid JSON
✓ Camera movement response detected and valid JSON
✓ Streaming generates multiple chunks

Testing Mock Text2Image Client...
✓ Generated 2 image URLs
✓ Same prompt produces same seed

Testing Mock Image2Video Client...
✓ Video generation includes camera movement metadata
✓ Response includes correct dimensions and fps

All tests passed!
```

**Sources**: [backend/test_mock_api.py](), [backend/MOCK_API_GUIDE.md:48-56]()

---

## Use Cases

### Development Workflow

**Scenario**: Frontend developer needs to build and test the project execution UI without backend API keys.

**Solution**:
1. Run database migrations to create mock providers
2. Configure Django to use mock providers as defaults
3. Frontend makes standard API calls to `/api/v1/projects/{id}/execute_stage/`
4. Backend routes to mock clients automatically
5. Responses complete in seconds, enabling rapid iteration

### CI/CD Testing

**Scenario**: Automated tests need to validate pipeline logic without external dependencies.

**Solution**:
1. Test environment uses mock providers exclusively
2. Integration tests create projects with mock template set
3. Tests execute full pipeline and validate output structure
4. No API keys or network calls required
5. Tests run deterministically and quickly

### Demo and Training

**Scenario**: Sales team needs to demonstrate the platform without incurring API costs.

**Solution**:
1. Configure demo projects with mock providers
2. Execute pipeline in real-time during presentation
3. Show complete workflow from story input to video output
4. No risk of API rate limits or costs
5. Consistent, predictable results

**Sources**: [backend/MOCK_API_GUIDE.md:247-268]()

---

## Troubleshooting

### Migration Issues

**Problem**: `python manage.py migrate` fails with mock provider errors.

**Solution**:
```bash
# Check migration status
uv run python manage.py showmigrations models prompts

# Verify specific migrations
uv run python manage.py showmigrations models | grep 0004
uv run python manage.py showmigrations prompts | grep 0005

# Run migrations individually
uv run python manage.py migrate models 0004
uv run python manage.py migrate prompts 0005
```

### Provider Not Found

**Problem**: Projects cannot find mock providers when executing stages.

**Solution**:
1. Access Django Admin at `http://localhost:8000/admin`
2. Navigate to **模型管理 → 模型提供商**
3. Verify three mock providers exist with correct `executor_class` values
4. Check that `is_active=True` and `is_default=True` for mock providers
5. If missing, manually create providers or re-run migration

### Test Script Failures

**Problem**: `test_mock_api.py` raises import errors or assertion failures.

**Solution**:
```bash
# Ensure in correct directory
cd backend

# Set Django settings module
export DJANGO_SETTINGS_MODULE=config.settings

# Install dependencies
uv sync

# Run with verbose output
uv run python test_mock_api.py -v
```

### HTTP Endpoint 404 Errors

**Problem**: Requests to `/api/mock/*` return 404 Not Found.

**Solution**:
1. Verify Django server is running: `uv run python manage.py runserver`
2. Check URL configuration in [backend/config/urls.py]()
3. Ensure mock API views are registered in URL patterns
4. Test root endpoint first: `curl http://localhost:8000/api/mock/`

**Sources**: [backend/MOCK_API_GUIDE.md:326-356]()

---

## Customizing Mock Responses

### Modifying LLM Templates

Edit the `MOCK_RESPONSES` dictionary in [backend/core/ai_client/mock_llm_client.py:15-60]():

```python
MOCK_RESPONSES = {
    "rewrite": """Your custom rewritten story content here.
    Can span multiple lines and include formatting.""",
    
    "storyboard": """[
      {
        "scene_number": 1,
        "description": "Your custom scene description",
        "narration_text": "Your custom narration",
        "image_prompt": "Your custom image prompt",
        "duration_seconds": 4.0,
        "camera_movement_hint": "your_custom_movement"
      }
    ]""",
    
    "camera": """{"movement_type": "your_custom_movement", "speed": 2.0}""",
    
    "default": "Your custom default response"
}
```

### Modifying Image Sources

Replace the `picsum.photos` service with custom image URLs in [backend/core/ai_client/mock_text2image_client.py:30-40]():

```python
def _build_image_url(self, seed: str, width: int, height: int) -> str:
    # Option 1: Use local files
    return f"file:///path/to/mock/images/{seed}.jpg"
    
    # Option 2: Use custom image server
    return f"https://your-cdn.com/mock/{seed}/{width}x{height}.jpg"
    
    # Option 3: Use static images
    return f"https://your-server.com/static/mock-image-{seed}.jpg"
```

### Modifying Video Sources

Update the `MOCK_VIDEO_URLS` list in [backend/core/ai_client/mock_image2video_client.py:15-25]():

```python
MOCK_VIDEO_URLS = [
    "https://your-cdn.com/videos/sample1.mp4",
    "https://your-cdn.com/videos/sample2.mp4",
    "file:///path/to/local/video.mp4",
    # Add more URLs as needed
]
```

**Sources**: [backend/MOCK_API_GUIDE.md:286-324]()

---

## Integration with Model Provider System

Mock clients integrate seamlessly with the three-tier provider configuration hierarchy (see [Model Provider System](#6.1)).

**Configuration Priority**:
1. **Project-level**: `Project.model_config` explicitly assigns mock providers per stage
2. **Template-level**: `PromptTemplate.model_provider` points to default mock provider
3. **System-level**: Mock providers with `is_default=True` serve as fallback

**Example Project Configuration**:
```python
project.model_config = {
    "rewrite": ["<Mock LLM Provider UUID>"],
    "storyboard": ["<Mock LLM Provider UUID>"],
    "image_generation": ["<Mock Text2Image Provider UUID>"],
    "camera_movement": ["<Mock LLM Provider UUID>"],
    "video_generation": ["<Mock Image2Video Provider UUID>"]
}
```

**Factory Pattern**: The `create_ai_client()` factory function in [backend/core/ai_client/create_client.py]() dynamically imports and instantiates mock clients based on the `executor_class` field:

```python
# Simplified logic
provider = get_provider_for_stage(project, stage_type)
executor_class_path = provider.executor_class  # e.g., "core.ai_client.mock_llm_client.MockLLMClient"
module, class_name = executor_class_path.rsplit('.', 1)
module = import_module(module)
ClientClass = getattr(module, class_name)
client = ClientClass(api_url=provider.api_url, api_key=provider.api_key, model_name=provider.model_name)
```

This design enables zero-code switching between mock and real providers—simply change the `ModelProvider` assignment in the project configuration.

**Sources**: [backend/apps/models/migrations/0004_create_mock_providers.py](), [backend/core/ai_client/create_client.py]()

---

## File Inventory

| File Path | Purpose |
|-----------|---------|
| [backend/core/ai_client/mock_llm_client.py]() | `MockLLMClient` implementation with response type detection |
| [backend/core/ai_client/mock_text2image_client.py]() | `MockText2ImageClient` with deterministic image generation |
| [backend/core/ai_client/mock_image2video_client.py]() | `MockImage2VideoClient` with camera movement support |
| [backend/apps/models/migrations/0004_create_mock_providers.py]() | Migration creating three mock `ModelProvider` instances |
| [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py]() | Migration creating mock `PromptTemplateSet` and five templates |
| [backend/test_mock_api.py]() | Comprehensive test suite for all mock clients |
| [backend/MOCK_API_GUIDE.md]() | Chinese-language usage guide (this document is the English equivalent) |

**Sources**: [backend/MOCK_API_GUIDE.md:357-373]()

---

# Page: Testing Mock Clients

# Testing Mock Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/MOCK_API_GUIDE.md
- backend/test_mock_api.py

</details>



## Purpose and Scope

This page documents the test suite for validating the functionality of the Mock API clients in the AI Story platform. The test script `test_mock_api.py` provides automated verification that all three mock clients (`MockLLMClient`, `MockText2ImageClient`, `MockImage2VideoClient`) operate correctly and return properly formatted responses.

For general usage of Mock APIs in development, see [Mock API Usage Guide](#9.1). For architectural details of the Mock API system, see [Mock API System](#6.3). For implementation details of the mock clients themselves, see [Mock Client Implementations](#6.4).

---

## Test Suite Overview

The test suite is located at [backend/test_mock_api.py:1-198]() and provides comprehensive validation of all mock client functionality. The script is designed to be run independently from Django's test framework, using a standalone execution model with explicit Django setup.

### Test Script Structure

```mermaid
graph TB
    Entry["test_mock_api.py<br/>Entry Point"]
    Setup["Django Setup<br/>Lines 13-15"]
    Imports["Import Mock Clients<br/>Lines 17-19"]
    
    Entry --> Setup
    Setup --> Imports
    
    Imports --> TestAll["test_all()<br/>Main Test Orchestrator<br/>Lines 159-194"]
    
    TestAll --> T1["test_mock_llm_client()<br/>Lines 22-82"]
    TestAll --> T2["test_mock_text2image_client()<br/>Lines 84-122"]
    TestAll --> T3["test_mock_image2video_client()<br/>Lines 124-157"]
    
    T1 --> R1["Rewrite Test<br/>Lines 35-44"]
    T1 --> R2["Storyboard Test<br/>Lines 47-54"]
    T1 --> R3["Camera Movement Test<br/>Lines 57-64"]
    T1 --> R4["Streaming Test<br/>Lines 67-79"]
    
    T2 --> I1["Single Image Test<br/>Lines 97-106"]
    T2 --> I2["Multiple Images Test<br/>Lines 109-119"]
    
    T3 --> V1["Video Generation Test<br/>Lines 137-154"]
    
    style TestAll fill:#f9f9f9
    style T1 fill:#e8f4f8
    style T2 fill:#e8f4f8
    style T3 fill:#e8f4f8
```

**Sources:** [backend/test_mock_api.py:1-198]()

### Django Environment Setup

The test script initializes Django manually to access the mock client modules:

```python
# Lines 13-15 of test_mock_api.py
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()
```

This setup allows the test script to run outside of Django's standard `manage.py test` framework while still accessing Django models and configurations.

**Sources:** [backend/test_mock_api.py:12-15]()

---

## Running the Test Suite

### Execution Command

Run the test suite from the backend directory:

```bash
cd backend
uv run python test_mock_api.py
```

The script uses `asyncio.run()` to execute the main test orchestrator, which coordinates all individual test functions.

**Sources:** [backend/test_mock_api.py:196-197](), [backend/MOCK_API_GUIDE.md:49-56]()

### Expected Output Format

The test suite produces structured console output with clear section delimiters:

| Output Element | Description |
|----------------|-------------|
| Section Headers | `=` character lines (60 chars) separating test sections |
| Test Names | Numbered test cases (e.g., "1. 测试文案改写:") |
| Success Indicators | `✓` checkmark for passed tests |
| Failure Indicators | `✗` cross mark with error traceback |
| Metrics | Response length, token usage, latency measurements |
| Content Previews | Truncated response text (first 100-150 characters) |

**Sources:** [backend/test_mock_api.py:24-26, 81, 176-187]()

### Success Criteria

The test suite passes when:
1. All three client tests complete without exceptions
2. All `response.success` values are `True`
3. Response data contains expected fields
4. Streaming tests yield complete results
5. Final summary shows "✓ 所有测试通过!"

**Sources:** [backend/test_mock_api.py:176-177, 189-193]()

---

## LLM Client Tests

The `test_mock_llm_client()` function validates the `MockLLMClient` across four different prompt types, ensuring correct response format detection and content generation.

### Test Flow Diagram

```mermaid
sequenceDiagram
    participant Test as "test_mock_llm_client()"
    participant Client as "MockLLMClient"
    participant Detector as "_detect_prompt_type()"
    participant Generator as "MOCK_RESPONSES"
    
    Test->>Client: "MockLLMClient(...)"
    
    Note over Test,Client: Test 1: Rewrite
    Test->>Client: "generate(prompt='请改写...')"
    Client->>Detector: "Analyze prompt"
    Detector-->>Client: "Type: 'rewrite'"
    Client->>Generator: "Get rewrite response"
    Generator-->>Client: "Enhanced story content"
    Client-->>Test: "response.text + metadata"
    Test->>Test: "Validate success, tokens, latency"
    
    Note over Test,Client: Test 2: Storyboard
    Test->>Client: "generate(prompt='请生成分镜...')"
    Client->>Detector: "Analyze prompt"
    Detector-->>Client: "Type: 'storyboard'"
    Client->>Generator: "Get storyboard JSON"
    Generator-->>Client: "JSON scenes array"
    Client-->>Test: "response.text + metadata"
    Test->>Test: "Validate JSON format"
    
    Note over Test,Client: Test 3: Camera Movement
    Test->>Client: "generate(prompt='请生成运镜...')"
    Client->>Detector: "Analyze prompt"
    Detector-->>Client: "Type: 'camera'"
    Client->>Generator: "Get camera params"
    Generator-->>Client: "JSON movement data"
    Client-->>Test: "response.text + metadata"
    
    Note over Test,Client: Test 4: Streaming
    Test->>Client: "generate_stream(prompt='...')"
    loop "Each Token Chunk"
        Client-->>Test: "{'type': 'token', 'content': '...'}"
        Test->>Test: "Accumulate text"
    end
    Client-->>Test: "{'type': 'done', 'metadata': {...}}"
    Test->>Test: "Validate total length"
```

**Sources:** [backend/test_mock_api.py:22-82]()

### Test Cases

#### 1. Rewrite Test

Validates the text rewriting capability by checking:
- `response.success` is `True`
- `response.text` contains generated content
- `response.metadata['tokens_used']` is calculated (chars ÷ 4)
- `response.metadata['latency_ms']` is approximately 500ms
- Content preview displays first 100 characters

**Test Location:** [backend/test_mock_api.py:34-44]()

#### 2. Storyboard Test

Validates JSON-formatted scene generation:
- Prompt contains keywords: "分镜", "storyboard", "场景", "scene"
- Response contains JSON array of scenes
- Each scene has: `scene_description`, `narration`, `image_prompt`, `duration_seconds`, `camera_movement`
- Response length exceeds 150 characters (JSON structure)

**Test Location:** [backend/test_mock_api.py:46-54]()

#### 3. Camera Movement Test

Validates camera parameter generation:
- Prompt contains keywords: "运镜", "camera", "镜头", "movement"
- Response contains JSON with `movement_type` and `movement_params`
- Response includes movement details (zoom, pan, tilt, etc.)

**Test Location:** [backend/test_mock_api.py:56-64]()

#### 4. Streaming Test

Validates the streaming generation capability:
- `generate_stream()` yields chunks with `type='token'`
- Each chunk includes `content` field with partial text
- Final chunk has `type='done'` with complete metadata
- Streaming latency is approximately 50ms per chunk
- Total accumulated text matches expected length

**Test Location:** [backend/test_mock_api.py:66-79]()

**Sources:** [backend/test_mock_api.py:22-82]()

---

## Text-to-Image Client Tests

The `test_mock_text2image_client()` function validates the `MockText2ImageClient` for both single and multiple image generation scenarios.

### Test Coverage

```mermaid
graph LR
    TestFunc["test_mock_text2image_client()"]
    
    TestFunc --> T1["Single Image Test<br/>Lines 97-106"]
    TestFunc --> T2["Multiple Images Test<br/>Lines 109-119"]
    
    T1 --> V1["Validate Response"]
    T2 --> V2["Validate Response"]
    
    V1 --> C1["response.success = True"]
    V1 --> C2["urls array length = 1"]
    V1 --> C3["URL format: picsum.photos"]
    V1 --> C4["latency_ms ≈ 1000ms"]
    
    V2 --> C5["response.success = True"]
    V2 --> C6["urls array length = 3"]
    V2 --> C7["Each URL unique hash"]
    V2 --> C8["All URLs valid"]
```

**Sources:** [backend/test_mock_api.py:84-122]()

### Test Case 1: Single Image Generation

Validates basic image generation:
- Client instantiation with mock credentials
- `generate()` call with prompt, width, height
- Response contains `urls` array with 1 element
- URL format: `https://picsum.photos/1024/1024?random={hash}`
- Hash is deterministic based on prompt (same prompt → same hash)
- Latency is approximately 1000ms

**Test Configuration:**
```python
client.generate(
    prompt="A beautiful sunset over the ocean",
    width=1024,
    height=1024
)
```

**Test Location:** [backend/test_mock_api.py:96-106]()

### Test Case 2: Multiple Images Generation

Validates batch image generation:
- `sample_count=3` parameter
- Response contains `urls` array with 3 elements
- Each URL has unique hash (based on prompt + index)
- All URLs use same dimensions
- Console output displays all URLs

**Test Configuration:**
```python
client.generate(
    prompt="A cute cat playing in the garden",
    width=1024,
    height=1024,
    sample_count=3
)
```

**Test Location:** [backend/test_mock_api.py:108-119]()

**Sources:** [backend/test_mock_api.py:84-122]()

---

## Image-to-Video Client Tests

The `test_mock_image2video_client()` function validates the `MockImage2VideoClient` for video generation with camera movement parameters.

### Test Execution Flow

```mermaid
graph TB
    Start["test_mock_image2video_client()"]
    
    Start --> Init["Initialize MockImage2VideoClient<br/>Lines 130-134"]
    Init --> Test["Video Generation Test<br/>Lines 137-154"]
    
    Test --> Call["await client.generate(...)<br/>Line 138"]
    
    Call --> Params["Parameters"]
    Params --> P1["image_url: picsum URL"]
    Params --> P2["camera_movement: zoom_in"]
    Params --> P3["duration: 3.0 seconds"]
    Params --> P4["fps: 24"]
    
    Call --> Response["response object"]
    
    Response --> Validate["Validation Checks"]
    Validate --> V1["response.success = True"]
    Validate --> V2["data['url'] present"]
    Validate --> V3["data['video'] metadata"]
    Validate --> V4["latency_ms ≈ 2000ms"]
    
    Validate --> Success["✓ Test Passed<br/>Line 156"]
```

**Sources:** [backend/test_mock_api.py:124-157]()

### Test Case: Video Generation with Camera Movement

Validates complete video generation workflow:

**Input Parameters:**
- `image_url`: Source image from picsum.photos
- `camera_movement`: JSON object with movement type and parameters
  - `movement_type`: "zoom_in"
  - `movement_params`: start_scale, end_scale, duration
- `duration`: 3.0 seconds
- `fps`: 24 frames per second

**Expected Response Structure:**
```python
{
    "success": True,
    "data": {
        "url": "https://example.com/sample-video-zoom-in.mp4",
        "video": {
            "width": 1920,
            "height": 1080,
            "duration": 3.0,
            "fps": 24,
            "format": "mp4"
        }
    },
    "metadata": {
        "latency_ms": 2000,
        "camera_movement": {
            "movement_type": "zoom_in",
            "movement_params": {...}
        }
    }
}
```

**Validation Checks:**
1. `response.success` is `True`
2. `response.data['url']` is a valid video URL
3. `response.data['video']` contains width, height, duration, fps, format
4. `response.metadata['latency_ms']` is approximately 2000ms
5. Camera movement parameters are preserved in metadata

**Test Location:** [backend/test_mock_api.py:137-154]()

**Sources:** [backend/test_mock_api.py:124-157]()

---

## Test Coverage Matrix

The following table summarizes what each test validates across the three mock clients:

| Mock Client | Test Function | Test Cases | Key Validations |
|-------------|---------------|------------|-----------------|
| **MockLLMClient** | `test_mock_llm_client()` | 4 | Rewrite content, storyboard JSON, camera JSON, streaming chunks |
| **MockText2ImageClient** | `test_mock_text2image_client()` | 2 | Single image URL, multiple image URLs |
| **MockImage2VideoClient** | `test_mock_image2video_client()` | 1 | Video URL, metadata, camera params |

### Validation Categories

```mermaid
graph TB
    subgraph "Response Validation"
        R1["success flag"]
        R2["response content"]
        R3["data structure"]
    end
    
    subgraph "Metadata Validation"
        M1["latency_ms"]
        M2["tokens_used (LLM)"]
        M3["video metadata (I2V)"]
    end
    
    subgraph "Format Validation"
        F1["JSON parsing (LLM)"]
        F2["URL format (T2I, I2V)"]
        F3["streaming chunks (LLM)"]
    end
    
    subgraph "Behavior Validation"
        B1["prompt type detection"]
        B2["sample_count handling"]
        B3["camera params preservation"]
        B4["deterministic hashing"]
    end
    
    AllTests["All Test Functions"]
    AllTests --> R1
    AllTests --> R2
    AllTests --> R3
    AllTests --> M1
    AllTests --> M2
    AllTests --> M3
    AllTests --> F1
    AllTests --> F2
    AllTests --> F3
    AllTests --> B1
    AllTests --> B2
    AllTests --> B3
    AllTests --> B4
```

**Sources:** [backend/test_mock_api.py:22-194]()

---

## Test Output Interpretation

### Success Output

When all tests pass, the script produces this summary:

```
============================================================
✓ 所有测试通过!
============================================================

Mock API 配置已就绪，可以用于:
  1. 开发环境的快速测试
  2. 工作流程的验证
  3. 前端界面的调试
  4. CI/CD 自动化测试

使用方法:
  - 在模型管理中选择 'Mock LLM API'
  - 在模型管理中选择 'Mock Text2Image API'
  - 在模型管理中选择 'Mock Image2Video API'
  - 在提示词管理中选择 'Mock API 测试模板集'
```

**Output Location:** [backend/test_mock_api.py:175-187]()

### Failure Output

If any test fails, the script catches the exception and provides:
1. `✗ 测试失败:` prefix with error message
2. Full Python traceback showing the failure point
3. Exit code 1 for CI/CD integration

**Error Handling:** [backend/test_mock_api.py:189-193]()

### Performance Metrics

Each test reports latency to validate simulated delays:

| Client Type | Expected Latency | Validation |
|-------------|-----------------|------------|
| MockLLMClient (generate) | ~500ms | `response.metadata['latency_ms']` |
| MockLLMClient (stream) | ~50ms per chunk | `chunk['metadata']['latency_ms']` |
| MockText2ImageClient | ~1000ms | `response.metadata['latency_ms']` |
| MockImage2VideoClient | ~2000ms | `response.metadata['latency_ms']` |

These delays simulate real AI service response times for realistic testing.

**Sources:** [backend/test_mock_api.py:43, 79, 106, 154](), [backend/MOCK_API_GUIDE.md:233-240]()

---

## Integration with Development Workflow

### CI/CD Integration

The test script can be integrated into continuous integration pipelines:

```bash
# Run tests and exit with non-zero code on failure
uv run python backend/test_mock_api.py
```

The script automatically exits with code 1 on failure, making it suitable for automated test pipelines.

**Sources:** [backend/test_mock_api.py:193](), [backend/MOCK_API_GUIDE.md:259-262]()

### Pre-Migration Validation

Run the test suite after applying mock provider migrations to verify:
1. Database migration created mock providers successfully
2. Mock clients can instantiate with configuration
3. All response formats are correct

**Migration Reference:** See [Database Migrations](#9.3) for migration setup details.

**Sources:** [backend/MOCK_API_GUIDE.md:34-56]()

### Development Verification

Developers should run the test suite:
- After cloning the repository
- After modifying mock client implementations
- Before switching from mock to real API providers
- When debugging pipeline stage execution

**Sources:** [backend/MOCK_API_GUIDE.md:247-267]()

---

## Test Script Entry Point

The script uses the standard Python async execution pattern:

```python
# Lines 196-197
if __name__ == "__main__":
    asyncio.run(test_all())
```

The `test_all()` orchestrator function sequentially executes all three test functions and reports the final result. Both LLM and image-to-video tests use async methods, while text-to-image uses synchronous calls, reflecting the actual implementation of each mock client.

**Sources:** [backend/test_mock_api.py:196-197, 159-194]()

---

# Page: Database Migrations

# Database Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/models/migrations/0004_create_mock_providers.py
- backend/apps/models/models.py
- backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py
- backend/core/ai_client/mock_image2video_client.py
- backend/core/ai_client/mock_llm_client.py
- backend/core/ai_client/mock_text2image_client.py

</details>



## Purpose and Scope

This document covers the key data migrations that bootstrap the AI Story platform for development and testing environments. These migrations create mock API provider configurations and associated prompt templates, enabling developers to test the complete video generation pipeline without requiring external AI service credentials.

For information about how to use these mock APIs during development, see [Mock API Usage Guide](#9.1). For technical details about the mock client implementations, see [Mock Client Implementations](#6.4). For information about the model provider system architecture, see [Model Provider System](#6.1).

---

## Overview

The AI Story platform includes two critical data migrations that establish the mock API infrastructure:

| Migration | App | Purpose | Records Created |
|-----------|-----|---------|-----------------|
| `0004_create_mock_providers` | models | Creates 3 mock `ModelProvider` instances | 3 providers (LLM, Text2Image, Image2Video) |
| `0005_create_mock_prompt_templates` | prompts | Creates 1 `PromptTemplateSet` with 5 templates | 1 template set + 5 templates |

These migrations use Django's `RunPython` operation to execute Python code during migration, creating database records rather than modifying schema. Both include forward and reverse operations for complete migration/rollback support.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:1-125](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:1-231]()

---

## Migration Dependency Chain

```mermaid
graph TD
    M0003["models.0003_set_default_executors"]
    M0004["models.0004_create_mock_providers<br/>Creates 3 ModelProvider records"]
    P0004["prompts.0004_auto_20251215_1049"]
    P0005["prompts.0005_create_mock_prompt_templates<br/>Creates PromptTemplateSet + 5 templates"]
    
    M0003 --> M0004
    P0004 --> P0005
    M0004 --> P0005
    
    M0004 --> MP1["ModelProvider: Mock LLM API"]
    M0004 --> MP2["ModelProvider: Mock Text2Image API"]
    M0004 --> MP3["ModelProvider: Mock Image2Video API"]
    
    P0005 --> TS["PromptTemplateSet: Mock API 测试模板集"]
    TS --> T1["PromptTemplate: rewrite"]
    TS --> T2["PromptTemplate: storyboard"]
    TS --> T3["PromptTemplate: image_generation"]
    TS --> T4["PromptTemplate: camera_movement"]
    TS --> T5["PromptTemplate: video_generation"]
    
    MP1 -.-> T1
    MP1 -.-> T2
    MP2 -.-> T3
    MP1 -.-> T4
    MP3 -.-> T5
```

**Diagram: Migration Dependency and Record Creation Flow**

The diagram shows how `0005_create_mock_prompt_templates` depends on `0004_create_mock_providers` (indicated by the cross-app dependency in line 222 of the prompts migration). The templates must reference existing `ModelProvider` instances via foreign keys.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:116-124](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:218-230]()

---

## Mock Provider Migration (0004_create_mock_providers)

### Migration Function: `create_mock_providers`

This migration creates three `ModelProvider` instances, one for each AI service type required by the pipeline. The function uses `get_or_create` to ensure idempotency—running the migration multiple times won't create duplicates.

```mermaid
graph LR
    Migration["create_mock_providers()"]
    
    Migration --> GetModel["ModelProvider = apps.get_model('models', 'ModelProvider')"]
    GetModel --> Create1["get_or_create(name='Mock LLM API')"]
    GetModel --> Create2["get_or_create(name='Mock Text2Image API')"]
    GetModel --> Create3["get_or_create(name='Mock Image2Video API')"]
    
    Create1 --> DB1[("ModelProvider Record<br/>provider_type: llm")]
    Create2 --> DB2[("ModelProvider Record<br/>provider_type: text2image")]
    Create3 --> DB3[("ModelProvider Record<br/>provider_type: image2video")]
```

**Diagram: Mock Provider Creation Process**

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:7-97]()

### Mock LLM Provider Configuration

The Mock LLM provider handles text generation tasks for the `rewrite`, `storyboard`, and `camera_movement` stages.

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `'Mock LLM API'` | Human-readable identifier |
| `provider_type` | `'llm'` | Categorizes as LLM model |
| `executor_class` | `'core.ai_client.mock_llm_client.MockLLMClient'` | Python class path to executor implementation |
| `api_url` | `'http://localhost:8010/api/mock/llm/'` | Mock API endpoint (not actually called) |
| `api_key` | `'mock-api-key-not-required'` | Placeholder (validation bypassed) |
| `model_name` | `'mock-llm-v1'` | Mock model identifier |
| `max_tokens` | `4096` | Maximum token limit |
| `temperature` | `0.7` | Sampling temperature |
| `priority` | `100` | High priority for development |
| `is_active` | `True` | Enabled for use |
| `extra_config` | `{'description': '...', 'is_mock': True}` | Additional metadata |

The `executor_class` path points to `MockLLMClient`, which returns predefined responses based on prompt content analysis. See [Mock Client Implementations](#6.4) for details on response generation logic.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:15-37](), [backend/core/ai_client/mock_llm_client.py:12-216]()

### Mock Text2Image Provider Configuration

The Mock Text2Image provider handles the `image_generation` stage.

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `'Mock Text2Image API'` | Human-readable identifier |
| `provider_type` | `'text2image'` | Categorizes as text-to-image model |
| `executor_class` | `'core.ai_client.mock_text2image_client.MockText2ImageClient'` | Python class path to executor |
| `api_url` | `'http://localhost:8010/api/mock'` | Mock API base URL |
| `api_key` | `'mock-api-key-not-required'` | Placeholder |
| `model_name` | `'mock-text2image-v1'` | Mock model identifier |
| `timeout` | `60` | Request timeout in seconds |
| `priority` | `100` | High priority for development |
| `extra_config` | `{'default_ratio': '1:1', 'default_resolution': '2k', 'is_mock': True}` | Image generation defaults |

This provider returns URLs from the `picsum.photos` service (a placeholder image service), ensuring consistent images for the same prompt via hash-based selection.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:42-65](), [backend/core/ai_client/mock_text2image_client.py:11-113]()

### Mock Image2Video Provider Configuration

The Mock Image2Video provider handles the `video_generation` stage.

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `'Mock Image2Video API'` | Human-readable identifier |
| `provider_type` | `'image2video'` | Categorizes as image-to-video model |
| `executor_class` | `'core.ai_client.mock_image2video_client.MockImage2VideoClient'` | Python class path to executor |
| `api_url` | `'http://localhost:8010/api/mock'` | Mock API base URL |
| `api_key` | `'mock-api-key-not-required'` | Placeholder |
| `model_name` | `'mock-image2video-v1'` | Mock model identifier |
| `timeout` | `120` | Request timeout (longer for video processing) |
| `priority` | `100` | High priority for development |
| `extra_config` | `{'default_duration': 3.0, 'default_fps': 24, 'is_mock': True}` | Video generation defaults |

This provider returns sample video URLs (like Big Buck Bunny test videos), with hash-based selection to maintain consistency.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:68-91](), [backend/core/ai_client/mock_image2video_client.py:11-105]()

---

## Mock Prompt Template Migration (0005_create_mock_prompt_templates)

### Migration Function: `create_mock_prompt_template_set`

This migration creates a complete `PromptTemplateSet` with templates for all five pipeline stages. It depends on the mock providers existing in the database.

```mermaid
graph TB
    Migration["create_mock_prompt_template_set()"]
    
    Migration --> GetModels["Get Model Classes:<br/>PromptTemplateSet<br/>PromptTemplate<br/>ModelProvider<br/>User"]
    
    GetModels --> GetUser["get_or_create(username='system')"]
    GetModels --> GetProviders["Query Mock Providers:<br/>Mock LLM API<br/>Mock Text2Image API<br/>Mock Image2Video API"]
    
    GetProviders --> CheckExists{"Providers<br/>Exist?"}
    CheckExists -->|No| Error["Print Warning<br/>Return Early"]
    CheckExists -->|Yes| CreateSet["get_or_create<br/>PromptTemplateSet:<br/>'Mock API 测试模板集'"]
    
    CreateSet --> Loop["For Each Stage Type:<br/>rewrite, storyboard,<br/>image_generation,<br/>camera_movement,<br/>video_generation"]
    
    Loop --> CreateTemplate["get_or_create<br/>PromptTemplate<br/>with template_content<br/>and variables"]
    
    CreateTemplate --> DB[("5 PromptTemplate Records<br/>linked to PromptTemplateSet")]
```

**Diagram: Prompt Template Set Creation Process**

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:7-203]()

### System User Creation

The migration ensures a `system` user exists to own the template set:

```python
system_user, _ = User.objects.get_or_create(
    username='system',
    defaults={
        'email': 'system@example.com',
        'is_staff': True,
        'is_superuser': False
    }
)
```

This system user represents automated/infrastructure-owned data rather than user-created content.

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:18-25]()

### Provider Dependency Validation

Before creating templates, the migration verifies that mock providers exist:

```python
try:
    mock_llm = ModelProvider.objects.get(name='Mock LLM API')
    mock_text2image = ModelProvider.objects.get(name='Mock Text2Image API')
    mock_image2video = ModelProvider.objects.get(name='Mock Image2Video API')
except ModelProvider.DoesNotExist:
    print("⚠ 警告: Mock API 提供商不存在，请先运行 models app 的迁移")
    return
```

This ensures the cross-app dependency is satisfied. If providers don't exist, the migration exits gracefully with a warning.

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:28-34]()

### Template Set Configuration

The `PromptTemplateSet` acts as a container for related templates:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `'Mock API 测试模板集'` | Identifies this as the mock template collection |
| `description` | `'Mock API 专用的简化提示词模板，用于快速测试工作流'` | Purpose statement |
| `is_active` | `True` | Available for use |
| `is_default` | `False` | Not the system default (users must explicitly select) |
| `created_by` | `system_user` | Owned by system user |

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:37-50]()

### Individual Prompt Templates

Each of the five stages gets a dedicated `PromptTemplate` record. The templates use Jinja2 syntax for variable interpolation.

#### Rewrite Stage Template

**Stage Type:** `rewrite`  
**Model Provider:** `Mock LLM API`  
**Purpose:** Enhance and optimize user-provided content for video scripting

Template content (abbreviated):
```jinja2
请对以下内容进行改写和优化：

原始内容：
{{ original_content }}

要求：
1. 保持原意，使语言更加生动流畅
2. 适合用于视频脚本
3. 字数控制在 {{ max_length|default(500) }} 字以内

请直接输出改写后的内容。
```

**Variables:**
- `original_content` (string, required): The raw content to be rewritten
- `max_length` (int, optional, default=500): Maximum character count

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:57-74]()

#### Storyboard Stage Template

**Stage Type:** `storyboard`  
**Model Provider:** `Mock LLM API`  
**Purpose:** Generate scene-by-scene breakdown with visual and narrative details

Template content (abbreviated):
```jinja2
请根据以下内容生成分镜脚本：

内容：
{{ rewritten_content }}

要求：
1. 生成 {{ scene_count|default(3) }} 个场景
2. 每个场景包含：场景描述、旁白文字、图片提示词、时长、运镜方式
3. 以 JSON 数组格式输出
```

The template specifies exact JSON output format with fields: `scene_number`, `scene_description`, `narration_text`, `image_prompt`, `duration_seconds`, `camera_movement`.

**Variables:**
- `rewritten_content` (string, required): Output from rewrite stage
- `scene_count` (int, optional, default=3): Number of scenes to generate

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:75-105]()

#### Image Generation Stage Template

**Stage Type:** `image_generation`  
**Model Provider:** `Mock Text2Image API`  
**Purpose:** Generate images from text prompts

This template is minimal since image generation primarily needs the prompt itself:

```jinja2
{{ image_prompt }}
```

**Variables:**
- `image_prompt` (string, required): The image generation prompt (typically from storyboard stage)

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:106-113]()

#### Camera Movement Stage Template

**Stage Type:** `camera_movement`  
**Model Provider:** `Mock LLM API`  
**Purpose:** Define camera movement parameters for video generation

Template content (abbreviated):
```jinja2
请为以下场景生成运镜参数：

场景描述：
{{ scene_description }}

可用运镜类型：
- static: 静态镜头
- zoom_in: 推进
- zoom_out: 拉远
- pan_left: 左摇
- pan_right: 右摇
...

要求：
以 JSON 格式输出运镜参数
```

The template defines a JSON schema with `movement_type`, `movement_params` (containing scale, duration, easing), and `description`.

**Variables:**
- `scene_description` (string, required): Description of the scene needing camera movement

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:114-151]()

#### Video Generation Stage Template

**Stage Type:** `video_generation`  
**Model Provider:** `Mock Image2Video API`  
**Purpose:** Convert static images to video clips with camera movement applied

Template content:
```jinja2
根据图片和运镜参数生成视频

图片URL: {{ image_url }}
运镜参数: {{ camera_movement }}
时长: {{ duration|default(3.0) }} 秒
帧率: {{ fps|default(24) }} fps
```

**Variables:**
- `image_url` (string, required): URL of the source image
- `camera_movement` (json, required): Camera movement parameters from previous stage
- `duration` (float, optional, default=3.0): Video duration in seconds
- `fps` (int, optional, default=24): Frames per second

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:152-167]()

---

## Database Records Created

The following diagram maps the database schema to the actual records created by these migrations:

```mermaid
erDiagram
    ModelProvider ||--o{ PromptTemplate : "model_provider FK"
    PromptTemplateSet ||--o{ PromptTemplate : "template_set FK"
    User ||--o{ PromptTemplateSet : "created_by FK"
    
    ModelProvider {
        uuid id PK
        string name
        string provider_type
        string executor_class
        string api_url
        string api_key
        string model_name
        int priority
        bool is_active
    }
    
    PromptTemplateSet {
        uuid id PK
        string name
        string description
        bool is_active
        bool is_default
        uuid created_by FK
    }
    
    PromptTemplate {
        uuid id PK
        uuid template_set FK
        string stage_type
        uuid model_provider FK
        text template_content
        json variables
        int version
        bool is_active
    }
    
    User {
        int id PK
        string username
        string email
    }
```

**Diagram: Entity Relationship Diagram Showing Records Created**

### Record Counts

| Model | Records Created | Created By |
|-------|-----------------|------------|
| `ModelProvider` | 3 | `0004_create_mock_providers` |
| `User` | 1 (system) | `0005_create_mock_prompt_templates` |
| `PromptTemplateSet` | 1 | `0005_create_mock_prompt_templates` |
| `PromptTemplate` | 5 | `0005_create_mock_prompt_templates` |
| **Total** | **10** | **Both migrations** |

**Sources:** [backend/apps/models/models.py:10-126](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-125](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:1-231]()

---

## Rollback Operations

Both migrations include reverse operations for proper migration rollback support. Django executes these when running `python manage.py migrate <app> <previous_migration>`.

### Reverse Function: `remove_mock_providers`

This function removes the three mock provider records:

```python
def remove_mock_providers(apps, schema_editor):
    ModelProvider = apps.get_model('models', 'ModelProvider')
    
    deleted_count = ModelProvider.objects.filter(
        name__in=[
            'Mock LLM API',
            'Mock Text2Image API',
            'Mock Image2Video API'
        ]
    ).delete()[0]
    
    print(f"✓ 已删除 {deleted_count} 个 Mock API 提供商")
```

The function uses `filter().delete()` to remove all three providers in a single query. The `[0]` index extracts the count from Django's delete return value (a tuple of `(count, {model: count})`).

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:99-113]()

### Reverse Function: `remove_mock_prompt_template_set`

This function removes the template set and all associated templates (cascading delete):

```python
def remove_mock_prompt_template_set(apps, schema_editor):
    PromptTemplateSet = apps.get_model('prompts', 'PromptTemplateSet')
    
    deleted_count = PromptTemplateSet.objects.filter(
        name='Mock API 测试模板集'
    ).delete()[0]
    
    print(f"✓ 已删除 Mock API 提示词模板集（共 {deleted_count} 条记录）")
```

Because `PromptTemplate` has a foreign key to `PromptTemplateSet` with `on_delete=CASCADE` behavior, deleting the template set automatically removes all five associated templates. The `deleted_count` includes both the set and its templates (total of 6 records).

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:205-215]()

### Migration Class Registration

Each migration registers both forward and reverse operations in the `operations` list:

```python
class Migration(migrations.Migration):
    dependencies = [
        ('models', '0003_set_default_executors'),
    ]
    
    operations = [
        migrations.RunPython(create_mock_providers, remove_mock_providers),
    ]
```

The first argument to `RunPython` is the forward operation, the second is the reverse operation.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:116-124](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:218-230]()

---

## Development Workflow Integration

### Initial Setup

When setting up a development environment, developers run migrations to create these records:

```bash
# Apply all migrations (creates mock providers and templates)
python manage.py migrate

# Verify mock providers exist
python manage.py shell -c "from apps.models.models import ModelProvider; print(ModelProvider.objects.filter(extra_config__is_mock=True).count())"
# Expected output: 3

# Verify prompt template set exists
python manage.py shell -c "from apps.prompts.models import PromptTemplateSet; print(PromptTemplateSet.objects.filter(name='Mock API 测试模板集').exists())"
# Expected output: True
```

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:93-96](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:196-202]()

### Configuration in Django Admin

After migrations run, developers can configure projects to use these mock resources via Django admin:

1. Navigate to `/admin/projects/project/`
2. Create or edit a project
3. In `prompt_template_set`, select "Mock API 测试模板集"
4. In `model_config`, the system will automatically use mock providers based on template associations

The mock providers have `priority=100`, which is higher than typical production providers, ensuring they're selected first during development when multiple providers exist for the same type.

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:29](), [backend/apps/models/migrations/0004_create_mock_providers.py:53](), [backend/apps/models/migrations/0004_create_mock_providers.py:79]()

### Testing Without External Dependencies

The migrations enable complete pipeline testing without any external API credentials:

```python
# Example: Test complete pipeline with mock APIs
project = Project.objects.create(
    name="Test Project",
    original_topic="A story about a young artist",
    prompt_template_set=PromptTemplateSet.objects.get(name='Mock API 测试模板集')
)

# Execute all stages - will use mock providers
for stage in ['rewrite', 'storyboard', 'image_generation', 'camera_movement', 'video_generation']:
    execute_stage(project.id, stage)
    # Each stage returns mock data without external API calls
```

This approach allows developers to:
- Test the complete workflow without costs
- Develop UI features independently
- Run integration tests in CI/CD pipelines
- Debug stage processors without API rate limits

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:32-35](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:41-45]()

---

## Migration Execution Output

When running `python manage.py migrate`, the migrations produce informative console output:

### Mock Provider Migration Output

```
Running migration models.0004_create_mock_providers...
✓ 已创建 Mock LLM 提供商: Mock LLM API
✓ 已创建 Mock 文生图提供商: Mock Text2Image API
✓ 已创建 Mock 图生视频提供商: Mock Image2Video API

✓ Mock API 提供商配置完成！
  - Mock LLM API: 用于文案改写、分镜生成、运镜生成
  - Mock Text2Image API: 用于文生图测试
  - Mock Image2Video API: 用于图生视频测试
```

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:39](), [backend/apps/models/migrations/0004_create_mock_providers.py:65](), [backend/apps/models/migrations/0004_create_mock_providers.py:91](), [backend/apps/models/migrations/0004_create_mock_providers.py:93-96]()

### Mock Template Migration Output

```
Running migration prompts.0005_create_mock_prompt_templates...
✓ 已创建提示词集: Mock API 测试模板集
  ✓ 已创建模板: 文案改写
  ✓ 已创建模板: 分镜生成
  ✓ 已创建模板: 文生图
  ✓ 已创建模板: 运镜生成
  ✓ 已创建模板: 图生视频

✓ Mock API 提示词模板集创建完成！
  包含 5 个阶段的模板：
  - 文案改写 (rewrite)
  - 分镜生成 (storyboard)
  - 文生图 (image_generation)
  - 运镜生成 (camera_movement)
  - 图生视频 (video_generation)
```

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:52](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:194](), [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:196-202]()