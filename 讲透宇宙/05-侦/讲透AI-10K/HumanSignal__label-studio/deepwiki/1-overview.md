<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/source/guide/FAQ.md](docs/source/guide/FAQ.md)
- [docs/source/guide/active_learning.md](docs/source/guide/active_learning.md)
- [docs/source/guide/export.md](docs/source/guide/export.md)
- [docs/source/guide/frontend.md](docs/source/guide/frontend.md)
- [docs/source/guide/frontend_reference.md](docs/source/guide/frontend_reference.md)
- [docs/source/guide/index.md](docs/source/guide/index.md)
- [docs/source/guide/install.md](docs/source/guide/install.md)
- [docs/source/guide/labeling.md](docs/source/guide/labeling.md)
- [docs/source/guide/ml.md](docs/source/guide/ml.md)
- [docs/source/guide/ml_create.md](docs/source/guide/ml_create.md)
- [docs/source/guide/predictions.md](docs/source/guide/predictions.md)
- [docs/source/guide/project_settings.md](docs/source/guide/project_settings.md)
- [docs/source/guide/setup.md](docs/source/guide/setup.md)
- [docs/source/guide/signup.md](docs/source/guide/signup.md)
- [docs/source/guide/start.md](docs/source/guide/start.md)
- [docs/source/guide/storage.md](docs/source/guide/storage.md)
- [docs/source/guide/tasks.md](docs/source/guide/tasks.md)
- [images/logo.png](images/logo.png)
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

Label Studio is an open-source, flexible data labeling and annotation platform designed to convert raw data into structured datasets for machine learning workflows. It supports a variety of data types including audio, text, images, videos, and time series. The tool is primarily aimed at human-in-the-loop annotation workflows that can be enhanced with integrated machine learning (ML) support and extensive project management.

Key features include:  
- **Multi-modal annotation support** with an XML-based labeling interface configurable for diverse data types and annotation workflows.  
- **Project-centric workspaces** that provide task sampling strategies, overlap controls, and annotation quality parameters to coordinate labeling efforts.  
- **Machine Learning integration** allowing external ML backends to supply predictions for pre-annotation and active learning.  
- **Cloud storage integration** supporting popular providers like Amazon S3, Google Cloud Storage, Azure Blob Storage, Redis, and local file systems for syncing data and exporting results.  
- **Multi-user collaboration**, including organizations, roles, and permission systems to control access and annotation workflows.

This overview describes the main technical components, data flows, and corresponding code entities to give a comprehensive understanding of Label Studio’s architecture and functionality.

**Sources:** [README.md:8-22](), [label_studio/projects/models.py:165-172](), [docs/source/guide/storage.md:14-52]()

---

## Technology Stack

Label Studio is implemented as a modular Django web application with a RESTful API layer and React-based frontend. It leverages a number of libraries and tools across its stack:

| Component          | Technology / Tool                 | Functionality                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Backend Framework  | Django 5.2                      | Core web framework, ORM for database, middleware, and routing [pyproject.toml:25-27]()       |
| REST API Layer     | Django REST Framework (DRF) 3.17 | Provides serialization, filtering, pagination, and permissions [pyproject.toml:37-39]()      |
| Database           | PostgreSQL or SQLite             | Stores persistent data: projects, tasks, annotations, predictions, users [base.py:158-184]()  |
| Background Jobs    | Redis + RQ                      | Queues and workers for asynchronous processes like imports, exports, and ML predictions [pyproject.toml:59-61]() |
| Frontend           | React + MobX-State-Tree          | Implements user interfaces for labeling editor, data manager, and shared UI components       |
| Dependency Manager | Poetry                         | Manages Python environment and dependencies [pyproject.toml:10-73]()                         |

**Sources:** [pyproject.toml:15-73](), [label_studio/core/settings/base.py:12-184]()

---

## High-Level System Architecture

Label Studio’s architecture spans backend Django apps, a React frontend, external services, background workers, and cloud integration:

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser (React Frontend)"]
    end
    
    subgraph "Application Layer (Django Backend)"
        Core["label_studio.core<br/>Settings, Middleware, Logging"]
        API["DRF API Layer<br/>projects.api.py, tasks.api.py, data_manager.api.py"]
        FSM["fsm app<br/>FsmHistoryStateModel, State Machine for Entities"]
    end
    
    subgraph "Domain Logic Apps"
        Projects["projects app<br/>Project model: Project"]
        Tasks["tasks app<br/>Task and Annotation models: Task, Annotation, Prediction"]
        DM["data_manager app<br/>DataManager API, Filtering, Views"]
        Storage["io_storages app<br/>Cloud Storage Integrations"]
        ML["ml app<br/>ML Backend Integration"]
    end
    
    subgraph "Persistence & Queues"
        DB["PostgreSQL / SQLite<br/>Django ORM Managed Database"]
        Redis["Redis Server<br/>RQ task queues"]
        Workers["RQ Worker Processes<br/>Background Job Workers"]
    end
    
    subgraph "External Services"
        Cloud["Cloud Storage (S3, GCS, Azure, Redis)"]
        MLHost["External ML Backend HTTP Service"]
    end
    
    Browser -->|REST API| API
    API --> Projects
    API --> Tasks
    API --> DM
    Projects --> DB
    Tasks --> DB
    DM --> DB
    Tasks --> FSM
    FSM --> DB
    Storage --> Cloud
    ML --> MLHost
    Projects --> Redis
    Tasks --> Redis
    Storage --> Redis
    Redis --> Workers
    Workers --> DB
```

This layered architecture supports modular extensibility, concurrent processing, and smooth communication between frontend, backend, external services, and workers.

**Sources:** [label_studio/core/settings/base.py:12-184](), [label_studio/projects/api.py:1-165](), [label_studio/tasks/api.py:1-154](), [label_studio/tasks/models.py:51-181]()

---

## Core Domain Model

The data modeling reflects the core labeling workflow entities and their relationships:

```mermaid
erDiagram
    "organizations.Organization" ||--o{ "users.User" : "has_members"
    "organizations.Organization" ||--o{ "projects.Project" : "contains"
    "projects.Project" ||--o{ "tasks.Task" : "has_tasks"
    "projects.Project" ||--o{ "data_manager.View" : "defines_views"
    "projects.Project" ||--o{ "ml.MLBackend" : "connects_to_ml_backends"
    
    "tasks.Task" ||--o{ "tasks.Annotation" : "has_annotations"
    "tasks.Task" ||--o{ "tasks.Prediction" : "has_predictions"
    "tasks.Task" }o--o| "data_import.FileUpload" : "originates_from_upload"
    
    "tasks.Annotation" ||--o{ "fsm.FsmHistoryStateModel" : "tracks_state_history"
    "users.User" ||--o{ "tasks.Annotation" : "creates_annotations"
    
    "projects.Project" {
        string title
        text label_config
        string sampling_strategy
        int maximum_annotations
    }
    
    "tasks.Task" {
        json data
        boolean is_labeled
        int overlap
        int inner_id
        int total_annotations
    }
    
    "tasks.Annotation" {
        json result
        boolean ground_truth
        boolean was_cancelled
        string state
    }
    
    "tasks.Prediction" {
        json result
        string model_version
    }
```

### Key Classes and Responsibilities

| Model/Class     | Location                                  | Description                                                        |
|-----------------|-------------------------------------------|------------------------------------------------------------------|
| `Project`       | [label_studio/projects/models.py:165-363]()| Project definition including labeling config, sampling, settings  |
| `Task`          | [label_studio/tasks/models.py:51-181]()   | Individual data point to label with data payload and metadata     |
| `Annotation`    | [label_studio/tasks/models.py:255-450]()  | Human annotations linked to tasks, with FSM state and history     |
| `Prediction`    | [label_studio/tasks/models.py:224-254]()  | ML-generated predictions attached to tasks                        |
| `View`          | [label_studio/data_manager/models.py]()*  | Data Manager saved filtered views and column settings             |
| `User`          | [users/models.py]()*                        | Users who annotate and collaborate within organizations           |
| `Organization`  | [organizations/models.py]()*                | Logical group owning projects and users for multi-tenancy         |

**Sources:** [label_studio/projects/models.py:165-363](), [label_studio/tasks/models.py:51-450](), [label_studio/data_manager/api.py:1-168]()

---

## High-Level Capabilities

### 1. Machine Learning (ML) Integration

Label Studio integrates external ML backends to provide automated predictions and active learning:

- `Prediction` model instances store ML output linked to tasks with optional model version tags.
- ML backends communicate over HTTP APIs exchanging JSON data for tasks and predictions.
- Predictions can be imported in bulk or fetched interactively during annotation sessions.
- This facilitates human-in-the-loop improvements by combining human and machine-generated labels.

**Sources:** [label_studio/tasks/models.py:224-254](), [label_studio/ml/api.py:1-4]()

---

### 2. Cloud Storage Support

Label Studio connects to popular cloud storage providers to manage data ingress and egress:

- Supports source storage connection to sync task data from buckets, containers, or directories without duplicating large media files.
- Target storage connections enable exporting annotation results back to cloud storages asynchronously.
- Supports Amazon S3, Google Cloud Storage, Microsoft Azure Blob Storage, Redis, and local filesystem storage with presigned URLs and proxy modes to securely serve media files.
- Provides granular import methods like "Tasks" and "Files" modes for flexible data ingestion.

**Sources:** [docs/source/guide/storage.md:14-55]()

---

### 3. Multi-User Collaboration & Permissions

Label Studio supports collaboration with multi-user organizations and access control:

- Users belong to `Organization` entities owning projects.
- Role-based permissions are enforced by `ViewClassPermission` and underlying Django permissions middleware.
- Task locking and concurrency controls prevent conflicts when multiple users annotate.
- Annotations and tasks track "updated_by" user information.

**Sources:** [label_studio/core/settings/base.py:210-230](), [label_studio/projects/api.py:140-165]()

---

### 4. Data Manager and Bulk Operations

The Data Manager app provides enhanced filtration, ordering, and bulk actions:

- Uses specialized `PreparedTaskManager` for optimized queries with filters and ordering.
- Supports saved views, column selection, and complex filters to explore tasks.
- Bulk updates and import/export flows facilitate scale in data preparation.

**Sources:** [label_studio/data_manager/api.py:1-168](), [label_studio/tasks/models.py:178-181]()

---

### 5. Task Sampling and Distribution Algorithms

Project APIs implement sophisticated task assignment and sampling:

- Supports multiple sampling strategies: sequential, random uniform, uncertainty-based, and others.
- Incorporates ground truth priority, task overlap (multiple annotators), and skip queue logic.
- The `get_next_task` function driven by project settings determines next task for an annotator.
- Helps optimize annotation efficiency and quality.

**Sources:** [label_studio/projects/api.py:30-50]()

---

## Bridging Natural Language Concepts to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_Project["Project (Label Config, Sampling, Settings)"]
        NL_Task["Labeling Task (Data + Annotations)"]
        NL_Annotation["Annotation (User Labels + State)"]
        NL_Prediction["Automated Prediction (ML Backend)"]
        NL_User["User & Organization"]
        NL_Storage["Cloud Storage Input & Export"]
        NL_ML["Machine Learning Backend"]
        NL_DataManager["Data Manager (Filtering, Views)"]
    end
    
    subgraph "Code Entities"
        Code_Project["projects.models.Project"]
        Code_Task["tasks.models.Task"]
        Code_Annotation["tasks.models.Annotation"]
        Code_Prediction["tasks.models.Prediction"]
        Code_User["users.models.User"]
        Code_Organization["organizations.models.Organization"]
        Code_Storage["io_storages app"]
        Code_ML["ml app"]
        Code_DataManager["data_manager app"]
    end
    
    NL_Project --> Code_Project
    NL_Task --> Code_Task
    NL_Annotation --> Code_Annotation
    NL_Prediction --> Code_Prediction
    NL_User --> Code_User
    NL_User --> Code_Organization
    NL_Storage --> Code_Storage
    NL_ML --> Code_ML
    NL_DataManager --> Code_DataManager
    
    Code_Project --> Code_Task
    Code_Task --> Code_Annotation
    Code_Task --> Code_Prediction
```

**Sources:** [label_studio/projects/models.py:165-363](), [label_studio/tasks/models.py:51-450](), [label_studio/data_manager/api.py:1-168](), [docs/source/guide/storage.md:14-55]()

---

## Data Flow for Annotating a Task

This sequence illustrates the flow of data from user interaction through backend processing and ML integration:

```mermaid
sequenceDiagram
    participant User as Annotator (Frontend)
    participant Frontend as React UI
    participant API as Django REST API (tasks.api)
    participant DB as Database (PostgreSQL/SQLite)
    participant MLBackend as External ML Backend
    participant RedisWorker as Background Job Worker

    User->>Frontend: Requests Task List
    Frontend->>API: GET /api/tasks?project=ID
    API->>DB: Query Tasks, Annotations, Predictions
    DB-->>API: Task data + Pre-annotations
    API-->>Frontend: JSON task payload with pre-annotations
    
    User->>Frontend: Submit Annotation
    Frontend->>API: POST /api/annotations
    API->>DB: Save Annotation; update Task status
    API->>RedisWorker: Queue ML backend update job (optional)
    RedisWorker->>MLBackend: Send annotation data
    MLBackend-->>RedisWorker: Return new predictions
    RedisWorker->>DB: Save predictions linked to tasks
    API-->>Frontend: Confirm Annotation Saved
```

**Sources:** [label_studio/tasks/api.py:1-154](), [label_studio/tasks/models.py:51-181]()

---

## Conclusion

Label Studio is a complete, extensible data labeling system architected as a Django application with a modern React frontend. It supports complex project-driven workflows, diverse data types, cloud storage integration, and machine learning backend connectivity. The core domain revolves around projects, tasks, annotations, and predictions, with robust state and permission management to support multi-user operations. This overview provides a technical foundation to understand the key components and system design for customization and further development.

---

# End of Overview

---

