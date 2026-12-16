<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 4 Backend API · fetched 2026-11-12 -->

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

