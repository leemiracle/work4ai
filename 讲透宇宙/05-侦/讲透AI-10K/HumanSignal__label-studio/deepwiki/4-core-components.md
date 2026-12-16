<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 4 Core Components · fetched 2026-11-19 -->

# Core Components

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



This document provides a detailed overview of Label Studio's main functional components and their implementation. Each core component is implemented as a Django app encapsulating specific models, API views, serializers, business logic, and integration with other parts of the system.

The core components interact through defined interfaces, shared utilities, and model relationships to form a comprehensive data labeling platform. This page offers a high-level summary and references child pages for in-depth component details.

## Component Overview

Label Studio consists of several primary Django apps that together implement the platform’s core functionality. These apps provide domain models, business rules, APIs, and integrations such as ML backend support and external storage.

### Django Application Architecture

```mermaid
graph TB
    subgraph "Django Apps (INSTALLED_APPS)"
        PROJECTS["projects<br/>Project, ProjectImport<br/>ProjectSerializer"]
        TASKS["tasks<br/>Task, Annotation, Prediction<br/>TaskSerializer, AnnotationSerializer"]
        USERS["users<br/>User<br/>UserSerializer"]
        ORGS["organizations<br/>Organization<br/>OrganizationSerializer"]
        DATA_MANAGER["data_manager<br/>View, PrepareParams<br/>ViewSerializer"]
        DATA_IMPORT["data_import<br/>FileUpload<br/>ImportAPI"]
        ML["ml<br/>MLBackend<br/>MLBackendSerializer"]
    end
    
    subgraph "Core Framework"
        CORE["core<br/>settings.base<br/>all_permissions"]
        REST_FRAMEWORK["rest_framework<br/>DRF ViewSets<br/>ModelSerializer"]
        DJANGO_DB["django.db<br/>models.Model<br/>QuerySet"]
    end
    
    PROJECTS --> TASKS
    PROJECTS --> USERS
    TASKS --> DATA_MANAGER
    TASKS --> ML
    DATA_IMPORT --> PROJECTS
    DATA_IMPORT --> TASKS
    
    PROJECTS --> REST_FRAMEWORK
    TASKS --> REST_FRAMEWORK
    USERS --> REST_FRAMEWORK
    ORGS --> REST_FRAMEWORK
    DATA_MANAGER --> REST_FRAMEWORK
    
    REST_FRAMEWORK --> DJANGO_DB
    CORE --> DJANGO_DB
```

This diagram highlights the main Django apps and their pivotal entities, as well as connections between them and to the core Django and REST framework layers.

Sources: [label_studio/core/settings/base.py:157-191](), [label_studio/projects/models.py:165-280](), [label_studio/tasks/models.py:51-180]()

## Core Model Relationships

The Django models and their database relationships form the core data architecture of Label Studio. Below is an overview capturing key domain models and their foreign key relationships.

### Model Class Hierarchy and Relationships

```mermaid
erDiagram
    Project ||--o{ Task : "ForeignKey('projects.Project')"
    Project ||--o{ Annotation : "ForeignKey('projects.Project')"
    Project ||--o{ Prediction : "ForeignKey('projects.Project')"
    Task ||--o{ Annotation : "ForeignKey('tasks.Task')"
    Task ||--o{ Prediction : "ForeignKey('tasks.Task')"
    Task ||--|| FileUpload : "ForeignKey('data_import.FileUpload')"
    User ||--o{ Annotation : "ForeignKey(settings.AUTH_USER_MODEL)"
    User ||--o{ Task : "updated_by"
    
    Project {
        int id "AutoField"
        string title "CharField"
        text label_config "TextField"
        int organization_id "ForeignKey"
        int maximum_annotations "IntegerField"
        string sampling "CharField"
    }
    
    Task {
        int id "AutoField"
        json data "JSONField"
        json meta "JSONField"
        int project_id "ForeignKey"
        int inner_id "BigIntegerField"
        boolean is_labeled "BooleanField"
        int overlap "IntegerField"
        int total_annotations "IntegerField"
    }
    
    Annotation {
        int id "AutoField"
        json result "JSONField"
        int task_id "ForeignKey"
        int completed_by_id "ForeignKey"
        boolean was_cancelled "BooleanField"
        boolean ground_truth "BooleanField"
    }
```

This entity-relationship summary clarifies the linkage of `Project`, `Task`, `Annotation`, `Prediction`, and `User` entities in the system.

Sources: [label_studio/projects/models.py:165-280](), [label_studio/tasks/models.py:51-180](), [label_studio/tasks/models.py:584-696]()

## Component Implementation Highlights

### Settings and Model Mixins

Label Studio employs a modular design by loading model behavior mixins dynamically through Django settings. This allows customization and extensions without modifying core code.

| Component  | Setting Name       | Default Mixin Class                 | Description                                |
|------------|--------------------|-----------------------------------|--------------------------------------------|
| Project    | `PROJECT_MIXIN`    | `'projects.mixins.ProjectMixin'`  | Extendable Project model behavior          |
| Task       | `TASK_MIXIN`       | `'tasks.mixins.TaskMixin'`        | Extendable Task model behavior             |
| Annotation | `ANNOTATION_MIXIN` | `'tasks.mixins.AnnotationMixin'` | Extendable Annotation model behavior       |

For example, in `tasks/models.py`, the `TaskMixin` is loaded dynamically:

```python
TaskMixin = load_func(settings.TASK_MIXIN)
```

This results in base model classes being extended by injected mixins to provide pluggable functionality.

Sources: [label_studio/tasks/models.py:48-50](), [label_studio/projects/models.py:158-160](), [label_studio/core/utils/common.py:45]()

### API Request Flow and Critical Business Logic

The core interactions in Label Studio happen via Django REST Framework views defined in various apps. These coordinate creation, querying, updates, and business rules for projects, tasks, annotations, and next task assignment.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant ProjectAPI as "projects.api.ProjectListAPI"
    participant ImportAPI as "data_import.api.ImportAPI"
    participant TaskModel as "tasks.models.Task"
    participant NextTaskFn as "projects.functions.next_task.get_next_task"
    participant AnnotationAPI as "tasks.api.AnnotationAPI"

    Note over Client, ProjectAPI: Create Project
    Client->>ProjectAPI: POST /api/projects/
    ProjectAPI->>ProjectAPI: perform_create(serializer)

    Note over Client, ImportAPI: Import Tasks
    Client->>ImportAPI: POST /api/projects/{pk}/import
    ImportAPI->>ImportAPI: load_tasks(project, files)
    ImportAPI->>TaskModel: bulk_create(tasks)

    Note over Client, NextTaskFn: Get Next Task
    Client->>ProjectAPI: GET /api/projects/{pk}/next/
    ProjectAPI->>NextTaskFn: get_next_task(user, tasks, project)

    Note over Client, AnnotationAPI: Create Annotation
    Client->>AnnotationAPI: POST /api/tasks/{id}/annotations/
    AnnotationAPI->>TaskModel: task.update_is_labeled()
```

This illustrates typical flows such as project creation, task import, fetching the next task for annotation, and annotation submission.

Sources: [label_studio/projects/api.py:145-180](), [label_studio/data_import/api.py:42-55](), [label_studio/projects/api.py:30-50](), [label_studio/tasks/api.py:27-47]()

## Subsystems and Child Pages

Label Studio divides its core functionality into distinct subsystems, each implemented as a dedicated Django application with clear boundaries. These subsystems are documented in their own pages for technical depth.

| Subsystem                 | Description                                                                                                                                           | Child Page                                   |
|---------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------|
| Project Management        | Manages `Project` entity, labeling configuration (XML-based UI definition), validation, sampling strategies, max annotations, and project settings.    | [Project Management](#4.1)                   |
| Task and Annotation System | Handles `Task` and `Annotation` models, lifecycle states, annotation overlap and ground truth management, annotation history, and counters.            | [Task and Annotation System](#4.2)           |
| Next Task Algorithm       | Implements the next-task assignment logic, including sampling methods, ground truth prioritization, task locking, breadth-first optimization, skip queue | [Next Task Algorithm](#4.3)                   |
| User and Organization Management | Provides User and Organization models, membership control, permissions, JWT/auth tokens, and multi-tenancy support.                                    | [User and Organization Management](#4.4)     |
| Data Manager              | Implements task filtering, saved views, ordering, and bulk operations with optimized querying strategies.                                             | [Data Manager](#4.5)                         |
| ML Integration            | Covers ML backend architecture, prediction flow, active learning, interactive pre-annotation, and model version management.                          | [ML Integration](#4.6)                       |
| Storage Integration       | Abstracts storage layers for S3/GCS/Azure/Redis/local, supports import/export storage, presigned URL and proxy modes, and URI resolution.              | [Storage Integration](#4.7)                  |

For further technical details, each subsystem can be explored in its dedicated wiki page.

## Model Managers and Querying Enhancements

Several components provide custom Django model managers that add domain-specific query capabilities, annotations, and optimized querysets.

Notable examples include:

| Model   | Manager Class          | Description                                  |
|---------|-----------------------|----------------------------------------------|
| Project | `ProjectManager`       | Supports user-scoped filtering, counter annotations for project stats, FSM state annotation |
| Task    | `TaskManager`          | Basic task retrieval and random sampling    |
| Task    | `PreparedTaskManager`  | Advanced filtering and ordering for Data Manager subsystem |

These managers push aggregate statistics computation into DB annotations to avoid inefficient queries and enable high-performance API responses.

Sources: [label_studio/projects/models.py:77-143](), [label_studio/tasks/models.py:179-180]()

## Background Processing

Label Studio offloads long-running or resource-intensive tasks (e.g., bulk import, ML prediction evaluation) to background jobs using Redis Queue (RQ).

The function `start_job_async_or_sync` from `core.redis` controls whether to execute jobs synchronously or enqueue them asynchronously, configurable for performance tuning.

Common background jobs include:

| Job Function               | Module                      | Purpose                    |
|----------------------------|-----------------------------|----------------------------|
| `async_import_background`  | `data_import.functions`      | Handles bulk task import   |
| `evaluate_predictions`     | `data_manager.functions`     | Evaluates ML predictions   |

This design ensures the responsiveness of core request paths and better scalability.

Sources: [label_studio/core/settings/base.py:60-63](), [label_studio/data_import/api.py:42-55](), [label_studio/data_manager/api.py:1-60]()

---

This page outlines the major core components of Label Studio with emphasis on their roles, interactions, and key code entities. Detailed descriptions, API references, and implementation specifics are provided in the individual subsystem wiki pages.

### Child Pages for Core Components

- [Project Management](#4.1)
- [Task and Annotation System](#4.2)
- [Next Task Algorithm](#4.3)
- [User and Organization Management](#4.4)
- [Data Manager](#4.5)
- [ML Integration](#4.6)
- [Storage Integration](#4.7)

Sources:  
[label_studio/core/settings/base.py:157-191](),  
[label_studio/projects/models.py:51-186](),  
[label_studio/projects/api.py:145-180](),  
[label_studio/tasks/models.py:51-180](),  
[label_studio/tasks/api.py:27-47](),  
[label_studio/data_import/api.py:42-55](),  
[label_studio/core/utils/common.py:45](),  
[label_studio/data_manager/api.py:1-60]()

---

