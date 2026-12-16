<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 2 System Architecture · fetched 2026-11-12 -->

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

