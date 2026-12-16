<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [label_studio/core/all_urls.json](label_studio/core/all_urls.json)
- [label_studio/core/settings/base.py](label_studio/core/settings/base.py)
- [label_studio/core/utils/common.py](label_studio/core/utils/common.py)
- [label_studio/data_import/api.py](label_studio/data_import/api.py)
- [label_studio/data_import/functions.py](label_studio/data_import/functions.py)
- [label_studio/fsm/functions.py](label_studio/fsm/functions.py)
- [label_studio/fsm/utils.py](label_studio/fsm/utils.py)
- [label_studio/projects/api.py](label_studio/projects/api.py)
- [label_studio/projects/mixins.py](label_studio/projects/mixins.py)
- [label_studio/projects/models.py](label_studio/projects/models.py)
- [label_studio/projects/serializers.py](label_studio/projects/serializers.py)
- [label_studio/projects/urls.py](label_studio/projects/urls.py)
- [label_studio/projects/views.py](label_studio/projects/views.py)
- [label_studio/tasks/api.py](label_studio/tasks/api.py)
- [label_studio/tasks/models.py](label_studio/tasks/models.py)
- [label_studio/tasks/serializers.py](label_studio/tasks/serializers.py)
- [label_studio/tests/data_import/test_streaming_import.py](label_studio/tests/data_import/test_streaming_import.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [web/libs/core/src/lib/utils/feature-flags/flags.ts](web/libs/core/src/lib/utils/feature-flags/flags.ts)

</details>







## Purpose and Scope

This document provides a comprehensive overview of Label Studio's architecture, including system components, design patterns, and technology stack. It describes how the Django backend, React frontend, database layer, and external integrations work together to provide a data labeling platform.

For specific implementation details, see:
- Frontend implementation: [Frontend Architecture](#3.2)
- Backend API structure: [Backend Architecture](#3.3)
- Database schema: [Data Model](#3.4)
- Feature management: [Feature Flag System](#3.5)
- State tracking: [FSM State Management](#3.6)


## High-Level System Architecture

Label Studio is designed as a **three-tier web application** separating concerns among the frontend user interface, backend service logic, and data storage facilities. The system enables multi-user collaboration, supports machine learning integration, and connects to various cloud storage services for input and output data management.

### System Components Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser<br/>(React Frontend)"]
    end

    subgraph "Application Server"
        Django["Django Application<br/>label_studio.server"]
        DRF["Django REST Framework<br/>rest_framework"]
        
        subgraph "Django Apps"
            Projects["projects<br/>Project and Task Management"]
            Tasks["tasks<br/>Task, Annotation, Prediction Models"]
            DataManager["data_manager<br/>Filtering, Views, Querying"]
            ML["ml<br/>ML Backend Integration"]
            DataImport["data_import<br/>Import and Upload Management"]
            Users["users<br/>User Management"]
            Orgs["organizations<br/>Organization Model"]
            FSM["fsm<br/>Finite State Machine"]
            Webhooks["webhooks<br/>Webhook Handling"]
        end
    end

    subgraph "Data Layer"
        DB[("PostgreSQL / SQLite<br/>DATABASES['default']")]
        Redis[("Redis Instance<br/>RQ_QUEUES")]
        FileStorage[("File Storage Directory<br/>BASE_DATA_DIR")]
    end

    subgraph "Background Processing"
        RQWorkers["RQ Workers<br/>django-rq"]
    end
    
    subgraph "External Services"
        MLBackend["ML Backend<br/>MLBackend Model"]
        CloudStorage["Cloud Storage<br/>S3, GCS, Azure, Redis"]
        LaunchDarkly["LaunchDarkly<br/>Feature Flags"]
        Sentry["Sentry<br/>Error Tracking"]
    end

    Browser -->|HTTP/HTTPS| Django
    Django --> DRF
    DRF --> Projects
    DRF --> Tasks
    DRF --> DataManager
    DRF --> ML
    DRF --> DataImport
    DRF --> Users
    DRF --> Orgs
    DRF --> FSM
    DRF --> Webhooks

    Projects --> DB
    Tasks --> DB
    Users --> DB
    Orgs --> DB
    DataManager --> DB
    FSM --> DB
    Webhooks --> DB

    ML --> Redis
    DataImport --> Redis
    RQWorkers --> Redis
    RQWorkers --> DB

    DataImport --> FileStorage
    DataImport --> CloudStorage
    ML --> MLBackend
    
    Django -.-> LaunchDarkly
    Django -.-> Sentry
```

**Sources:** [label_studio/core/settings/base.py:155-247](), [pyproject.toml:16-77](), [label_studio/tasks/models.py:19-29]()


## Technology Stack

| Layer               | Technology                     | Notes/Configuration                                   |
|---------------------|--------------------------------|------------------------------------------------------|
| Web Framework       | Django 5.2 (specified in pyproject.toml) | Main backend web framework and ORM                    |
| API Framework       | Django REST Framework 3.17      | REST API implementation                              |
| Database (Production)| PostgreSQL                     | Recommended for production (configurable in settings) |
| Database (Local)    | SQLite                        | Default for local development and testing             |
| Task Queue          | RQ (Redis Queue)               | Asynchronous background jobs                          |
| Cache/Queue Backend | Redis 5.2                      | Used by RQ queue                                      |
| Feature Flags       | LaunchDarkly SDK 8.2.1          | Feature management and toggles                        |
| Error Tracking      | Sentry SDK 2.16.0               | Error monitoring                                     |
| Frontend Framework  | React.js (monorepo)             | Label Studio Frontend (LSF library + Data Manager UI) |

**Sources:** [pyproject.toml:1-77](), [label_studio/core/settings/base.py:155-190]()


## Core Component Architecture

The backend is organized modularly into Django apps reflecting domain concerns and features. The core domain models include Organization, User, Project, Task, Annotation, and Prediction.

### Django Apps and Their Roles

```mermaid
graph LR
    subgraph "Domain Models"
        Orgs["organizations<br/>Organization model"]
        Users["users<br/>User model"]
        Projects["projects<br/>Project model & label config"]
        Tasks["tasks<br/>Task, Annotation, Prediction models"]
    end

    subgraph "Business Logic and APIs"
        DataManager["data_manager<br/>Task filtering, views, prepared queries"]
        DataImport["data_import<br/>File uploads, import jobs"]
        ML["ml<br/>ML Backend integration, predictions"]
        ProjectsAPI["projects.api<br/>Project APIs & business logic"]
        TasksAPI["tasks.api<br/>Task APIs & business logic"]
    end

    subgraph "Support Services"
        FSM["fsm<br/>FSM state tracking for entities"]
        Webhooks["webhooks<br/>Webhook processing & triggers"]
        FeatureFlags["feature_flags<br/>LaunchDarkly integration"]
    end

    Orgs -->|own| Projects
    Users -->|members of| Orgs
    Projects -->|contain| Tasks
    Tasks -->|have| Annotation
    Tasks -->|have| Prediction
    
    DataManager -->|queries| Tasks
    DataImport -->|creates| Tasks and Annotations
    ML -->|predicts| Tasks and Annotations
    
    FSM -->|tracks state| Projects
    FSM -->|tracks state| Tasks
    
    Webhooks -->|listens to events| Projects, Tasks
```

This organization supports a clean separation between:

- **Domain Models:** Data schema objects with database representation.
- **Business Logic:** APIs and processing that operate on domain data.
- **Support Services:** Feature flags, state machines, notifications, and webhooks.

**Sources:** [label_studio/projects/models.py:165-176](), [label_studio/tasks/models.py:51-178](), [label_studio/data_manager/api.py:50-100]()


## Request Flow Architecture

The backend uses layered request handling with middleware, REST framework views, serializers, managers, and models working together.

### API Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Middleware["Django Middleware Stack"]
    participant DRF["Django REST Framework View"]
    participant Serializer["Serializer"]
    participant Manager["Model Manager"]
    participant Model["Django ORM Model"]
    participant DB["Database Query"]

    Client->>Middleware: HTTP Request
    Middleware->>DRF: Authenticated & Processed Request
    DRF->>DRF: Check Permissions
    DRF->>Serializer: Deserialize & Validate Input
    Serializer->>Manager: Query or Mutate Data
    Manager->>Model: ORM Query/Insert/Update/Delete
    Model->>DB: Execute SQL
    DB-->>Model: Return Data
    Model-->>Manager: Return Model Instance(s)
    Manager-->>Serializer: Provide Data
    Serializer-->>DRF: Serialize Response
    DRF-->>Client: JSON Response
```

Middleware chain includes:

- CORS headers handling
- Security and session management
- API key support
- Authentication
- Request logging
- Database retry logic for locks

**Sources:** [label_studio/core/settings/base.py:249-266](), [label_studio/projects/api.py:120-160](), [label_studio/tasks/api.py:50-90]()


## REST API Architecture

Label Studio exposes a rich REST API using Django REST Framework with clearly defined views and serializers for domain entities.

| Endpoint                           | View Class         | Serializer                | Description                        |
|----------------------------------|--------------------|---------------------------|----------------------------------|
| `/api/projects`                  | `ProjectListAPI`   | `ProjectSerializer`       | Create/list projects             |
| `/api/tasks`                    | `TaskListAPI`      | `TaskSerializer`          | Task CRUD and querying           |
| `/api/dm/views`                 | `ViewAPI`          | `ViewSerializer`          | Data Manager views management    |
| `/api/projects/{id}/import`     | `ImportAPI`         | `ImportApiSerializer`     | Import tasks into project        |
| `/api/annotations`              | Annotation API      | `AnnotationSerializer`    | CRUD for annotations             |
| `/api/predictions`              | Prediction API      | `PredictionSerializer`    | CRUD for ML predictions          |

These APIs implement filtering, ordering, pagination, feature flag-based conditional logic, and permission checks.

**Sources:** [label_studio/projects/api.py:120-160](), [label_studio/tasks/api.py:50-100](), [label_studio/data_manager/api.py:50-150]()


## Background Job Processing

Label Studio performs asynchronous tasks using Redis Queue (RQ) workers wrapped with the `django-rq` integration.

- Background jobs include data import, export, active learning predictions, and ML backend tasks.
- The utility `start_job_async_or_sync()` triggers jobs asynchronously if Redis is available; otherwise, it runs synchronously.
- `RQ_QUEUES` configuration defines the queue names and Redis connections.

This allows scaling long-running jobs without blocking API responsiveness.

**Sources:** [label_studio/tasks/models.py:18-29](), [label_studio/core/settings/base.py:60-63]()


## Database Architecture

Label Studio supports multiple database backends for flexibility, defaulting to:

- **PostgreSQL:** Recommended for production deployments.
- **SQLite:** Default for local development and testing.

Database connections are configured dynamically via environment variables and Django settings.

```python
DATABASES = {
    'default': DATABASES_ALL.get(get_env('DJANGO_DB', 'default'))
}
```

### Key Domain Models

| Model Name | Role and Description                                        | File Reference                   |
|------------|-------------------------------------------------------------|---------------------------------|
| Project    | Holds project-level metadata, labeling configuration, and task linkage | [label_studio/projects/models.py:165]() |
| Task       | Represents individual data items for annotation in projects | [label_studio/tasks/models.py:51]()    |
| Annotation | User-generated labeling results linked to tasks            | [label_studio/tasks/models.py]()         |
| Prediction | ML model output predictions attached to tasks              | [label_studio/tasks/models.py]()         |

These models support deep query optimizations, Finite State Machine (FSM) state tracking, and relationship indexing.

**Sources:** [label_studio/core/settings/base.py:180-187](), [label_studio/projects/models.py:165](), [label_studio/tasks/models.py:51-144]() 


## Bridging Natural Language to Code Entity Space

Below two diagrams associate key user-facing concepts with primary backend code entities and modules. This supports engineers tracing concepts in documentation to code.

### System Component to Code Entities Map

```mermaid
graph TD
    subgraph "Frontend"
        Frontend["React Frontend<br/>web"]
    end

    subgraph "Backend"
        LabelStudioServer["label_studio.server<br/>Django entrypoint"]
        ProjectsApp["projects<br/>Project/Task models & APIs"]
        TasksApp["tasks<br/>Task/Annotation/Prediction models & APIs"]
        DataManagerApp["data_manager<br/>Filtering & View management"]
        DataImportApp["data_import<br/>Uploading & Import APIs"]
        MLApp["ml<br/>ML Backend integration"]
        UsersApp["users<br/>User models"]
        OrgsApp["organizations<br/>Organization models"]
        FSMApp["fsm<br/>FSM state management"]
    end

    subgraph "Storage"
        DB["PostgreSQL / SQLite"]
        Redis["Redis Queue"]
        FileStorage["File Storage (BASE_DATA_DIR)"]
    end

    Frontend -->|REST API| LabelStudioServer
    LabelStudioServer --> ProjectsApp
    LabelStudioServer --> TasksApp
    LabelStudioServer --> DataManagerApp
    LabelStudioServer --> DataImportApp
    LabelStudioServer --> MLApp
    LabelStudioServer --> UsersApp
    LabelStudioServer --> OrgsApp
    LabelStudioServer --> FSMApp

    ProjectsApp --> DB
    TasksApp --> DB
    UsersApp --> DB
    OrgsApp --> DB
    FSMApp --> DB

    MLApp --> Redis
    DataImportApp --> Redis
    DataImportApp --> FileStorage

    MLApp -->|Model Providers| MLBackend

    FSMMiddleware["FSM Middleware"] -.-> FSMApp
    FeatureFlags["Feature Flags (LaunchDarkly)"] -.-> LabelStudioServer
```

**Sources:** [label_studio/core/settings/base.py:155-247](), [label_studio/projects/models.py:165-176](), [label_studio/tasks/models.py:51-178]()


### Domain Concept to Model and API Class Mapping

```mermaid
graph TD
    Project_NL["Project (labeling config, tasks)"]
    Task_NL["Task (data item to label)"]
    Annotation_NL["Annotation (user label result)"]
    Prediction_NL["Prediction (ML output)"]

    Project_Model["projects.models.Project"]
    Task_Model["tasks.models.Task"]
    Annotation_Model["tasks.models.Annotation"]
    Prediction_Model["tasks.models.Prediction"]

    Project_API["projects.api.ProjectListAPI"]
    Task_API["tasks.api.TaskListAPI"]
    Annotation_API["tasks.api.AnnotationAPI"]
    Prediction_API["tasks.api.PredictionAPI"]

    Project_NL --> Project_Model --> Project_API
    Task_NL --> Task_Model --> Task_API
    Annotation_NL --> Annotation_Model --> Annotation_API
    Prediction_NL --> Prediction_Model --> Prediction_API
```

**Sources:** [label_studio/projects/models.py:165](), [label_studio/projects/api.py:145-155](), [label_studio/tasks/models.py:51-144](), [label_studio/tasks/api.py:54-90]()


## Detailed Component Documentation

For detailed implementation documentation, visit the following child pages:

- [System Architecture](#3.1) — Detailed description of backend, frontend, database, Redis, and integrations
- [Frontend Architecture](#3.2) — React frontend monorepo structure, state management, UI components
- [Backend Architecture](#3.3) — Django REST Framework setup, serializers, permissions, middleware
- [Data Model](#3.4) — Core models and their relationships
- [Feature Flag System](#3.5) — LaunchDarkly integration and feature flag usage
- [FSM State Management](#3.6) — Finite State Machine state and transition tracking

---

This overview bridges conceptual understanding of Label Studio's architecture with codebase entities to aid onboarding and contribution.

**Sources:**  
- [label_studio/core/settings/base.py:155-247]()  
- [label_studio/projects/models.py:165-176]()  
- [label_studio/projects/api.py:120-160]()  
- [label_studio/tasks/models.py:51-178]()  
- [label_studio/tasks/api.py:50-90]()  
- [label_studio/data_manager/api.py:50-150]()  
- [pyproject.toml:1-77]()

---

