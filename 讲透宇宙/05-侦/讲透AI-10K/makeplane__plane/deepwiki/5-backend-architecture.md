<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · page 5 Backend Architecture · fetched 2026-11-19 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/plane/api/rate_limit.py](apps/api/plane/api/rate_limit.py)
- [apps/api/plane/api/views/base.py](apps/api/plane/api/views/base.py)
- [apps/api/plane/db/migrations/0125_reset_project_deploy_board_identity.py](apps/api/plane/db/migrations/0125_reset_project_deploy_board_identity.py)
- [apps/api/plane/license/api/views/base.py](apps/api/plane/license/api/views/base.py)
- [apps/api/plane/settings/common.py](apps/api/plane/settings/common.py)
- [apps/api/plane/settings/redis.py](apps/api/plane/settings/redis.py)
- [apps/api/plane/space/views/base.py](apps/api/plane/space/views/base.py)
- [apps/api/plane/tests/contract/api/test_non_object_json_body.py](apps/api/plane/tests/contract/api/test_non_object_json_body.py)
- [apps/api/plane/tests/contract/app/test_deploy_board_identity_readonly_app.py](apps/api/plane/tests/contract/app/test_deploy_board_identity_readonly_app.py)
- [apps/api/plane/tests/unit/settings/test_num_proxies.py](apps/api/plane/tests/unit/settings/test_num_proxies.py)
- [apps/api/plane/tests/unit/utils/test_redis.py](apps/api/plane/tests/unit/utils/test_redis.py)
- [apps/api/plane/tests/unit/views/__init__.py](apps/api/plane/tests/unit/views/__init__.py)
- [apps/api/plane/tests/unit/views/test_base_dispatch.py](apps/api/plane/tests/unit/views/test_base_dispatch.py)
- [apps/api/plane/tests/unit/views/test_non_object_json_body.py](apps/api/plane/tests/unit/views/test_non_object_json_body.py)
- [deployments/aio/community/README.md](deployments/aio/community/README.md)
- [deployments/aio/community/start.sh](deployments/aio/community/start.sh)
- [deployments/aio/community/variables.env](deployments/aio/community/variables.env)
- [deployments/cli/community/README.md](deployments/cli/community/README.md)
- [deployments/cli/community/build.yml](deployments/cli/community/build.yml)
- [deployments/cli/community/docker-compose.yml](deployments/cli/community/docker-compose.yml)
- [deployments/cli/community/variables.env](deployments/cli/community/variables.env)

</details>



## Purpose and Scope

This document provides a high-level overview of Plane's backend architecture, encompassing the Django REST API, background task processing, database schema, authentication mechanisms, object storage, and real-time collaboration servers. 

The backend is built using Django and Django REST Framework, orchestrated via Docker Compose or Kubernetes, and supported by PostgreSQL, Redis, RabbitMQ, and S3-compatible object storage.

For detailed information on specific backend subsystems, refer to the respective child pages:
- For Django REST Framework setup, settings modules, middleware, rate limiting, and URL namespaces, see [Django API Overview](#5.1).
- For database models, relationships, and the migration system, see [Data Models and Database Schema](#5.2).
- For API endpoints, serializers, filtering, and domain-specific layers, see [API Views and Serializers](#5.3).
- For session, magic-link, OAuth authentication, API tokens, and permission classes, see [Authentication, Permissions and Security](#5.4).
- For the Celery task system, webhooks, email notifications, and background workers, see [Background Tasks and Workers](#5.5).
- For the `FileAsset` model, presigned upload flow, and S3/MinIO storage backend, see [File Assets and Object Storage](#5.6).
- For pytest layout, factories, fixtures, and test harnesses, see [Backend Testing](#5.7).
- For the Express-based live collaboration server with Hocuspocus, see [Live Collaboration Server](#5.8).

Sources: `[apps/api/plane/settings/common.py:98-136]()`, `[deployments/cli/community/docker-compose.yml:115-164]()`

## Backend Service Components

Plane's backend deployment decomposes services into specialized container workloads. All Python services (`api`, `worker`, `beat-worker`, `migrator`) share a common Django settings foundation defined in `plane.settings.common` [apps/api/plane/settings/common.py:1-27]() and environment variables managed via configuration files [deployments/cli/community/docker-compose.yml:1-69]().

### Core Django Services

- **`api` Container**: Runs the primary Django REST Framework application using Gunicorn. It handles incoming HTTP requests, processes serializers, executes viewsets, and interacts with PostgreSQL [deployments/cli/community/docker-compose.yml:115-130]().
- **`worker` Container**: Executes asynchronous background tasks via Celery, handling heavy or non-blocking operations like email dispatch, webhooks, and data exports [deployments/cli/community/docker-compose.yml:131-147]().
- **`beat-worker` Container**: Runs Celery Beat to trigger scheduled periodic tasks using `django_celery_beat` [apps/api/plane/settings/common.py:118-118](), [deployments/cli/community/docker-compose.yml:148-164]().

### Real-time Collaboration Service

- **`live` Container**: An Express.js server running Hocuspocus and Redis extensions to handle real-time document editing states via WebSockets [deployments/cli/community/docker-compose.yml:102-114](). For details, see [Live Collaboration Server](#5.8).

Sources: `[deployments/cli/community/docker-compose.yml:102-164]()`, `[apps/api/plane/settings/common.py:98-136]()`

## Infrastructure Components

The backend relies on several backing data stores and services:

- **PostgreSQL Database (`plane-db`)**: Serves as the primary relational persistence layer for workspaces, projects, issues, users, and metadata [deployments/cli/community/docker-compose.yml:181-192]().
- **Redis Cache (`plane-redis`)**: Provides caching, session management, and the message broker backend for Celery [deployments/cli/community/docker-compose.yml:193-201]().
- **RabbitMQ (`plane-mq`)**: Acts as the AMQP message broker for task distribution across Celery workers [deployments/cli/community/docker-compose.yml:202-211]().
- **S3 / MinIO (`plane-minio`)**: Provides S3-compatible object storage for file assets, user uploads, and document attachments [deployments/cli/community/docker-compose.yml:214-225]().

Sources: `[deployments/cli/community/docker-compose.yml:181-225]()`

## System Entity Map

The following diagram bridges high-level backend architectural concepts to their underlying Django code entities, mapping namespaces and base classes.

```mermaid
graph TD
    subgraph "API Namespaces"
        API_APP["plane.app"]
        API_REST["plane.api"]
        API_SPACE["plane.space"]
    end

    subgraph "Base View Classes"
        API_BASE["plane.api.views.base.BaseAPIView"]
        API_VSET["plane.api.views.base.BaseViewSet"]
        SPACE_VSET["plane.space.views.base.BaseViewSet"]
    end

    subgraph "Core Data Models"
        MODELS["plane.db.models"]
        DEPLOY_BOARD["DeployBoard"]
    end

    API_APP --> API_BASE
    API_REST --> API_VSET
    API_SPACE --> SPACE_VSET
    
    API_BASE --> MODELS
    API_VSET --> MODELS
    SPACE_VSET --> DEPLOY_BOARD
    SPACE_VSET --> MODELS
```

Sources: `[apps/api/plane/api/views/base.py:52-162]()`, `[apps/api/plane/space/views/base.py:62-65]()`, `[apps/api/plane/settings/common.py:98-119]()`

## Request Flow Architecture

The following diagram outlines the lifecycle of an API request entering the Django backend through middleware, authentication classes, base view controllers, and response finalization.

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "CorsMiddleware / SessionMiddleware"
    participant View as "BaseAPIView / BaseViewSet"
    participant Serializer as "DRF Serializer"
    participant DB as "PostgreSQL Database"

    Client->>Middleware: HTTP Request (JSON Payload)
    Middleware->>View: Dispatch & Authenticate (APIKeyAuthentication)
    View->>View: initial() & Parse Check
    View->>Serializer: is_valid() & Save
    Serializer->>DB: SQL Query / Integrity Check
    DB-->>Serializer: Model Instance
    Serializer-->>View: Serialized Data
    View-->>Client: HTTP Response & RateLimit Headers
```

Sources: `[apps/api/plane/api/views/base.py:52-161]()`, `[apps/api/plane/settings/common.py:122-136]()`

---

