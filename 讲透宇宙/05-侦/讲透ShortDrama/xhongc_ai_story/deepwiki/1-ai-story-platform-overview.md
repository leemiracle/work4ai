<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 1 AI Story Platform Overview · fetched 2026-11-12 -->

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

