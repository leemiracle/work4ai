<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/guide/access_tokens.md](docs/source/guide/access_tokens.md)
- [docs/source/guide/admin_auth.md](docs/source/guide/admin_auth.md)
- [docs/source/guide/admin_logs.md](docs/source/guide/admin_logs.md)
- [docs/source/guide/admin_manage.md](docs/source/guide/admin_manage.md)
- [docs/source/guide/admin_manage_lse.md](docs/source/guide/admin_manage_lse.md)
- [docs/source/guide/admin_permissions.md](docs/source/guide/admin_permissions.md)
- [docs/source/guide/admin_roles.md](docs/source/guide/admin_roles.md)
- [docs/source/guide/admin_usage.md](docs/source/guide/admin_usage.md)
- [docs/source/guide/admin_user.md](docs/source/guide/admin_user.md)
- [docs/source/guide/api.md](docs/source/guide/api.md)
- [docs/source/guide/saas.md](docs/source/guide/saas.md)
- [docs/source/guide/scim_setup.md](docs/source/guide/scim_setup.md)
- [docs/source/guide/scim_workflow.md](docs/source/guide/scim_workflow.md)
- [docs/source/guide/sdk.md](docs/source/guide/sdk.md)
- [docs/source/guide/service-accounts.md](docs/source/guide/service-accounts.md)
- [docs/source/guide/user_account.md](docs/source/guide/user_account.md)
- [docs/source/guide/webhook_create.md](docs/source/guide/webhook_create.md)
- [docs/source/guide/webhooks.md](docs/source/guide/webhooks.md)
- [docs/themes/v2/source/images/admin/assign_role.png](docs/themes/v2/source/images/admin/assign_role.png)
- [docs/themes/v2/source/images/admin/tags-apply.png](docs/themes/v2/source/images/admin/tags-apply.png)
- [docs/themes/v2/source/images/admin/token-settings.png](docs/themes/v2/source/images/admin/token-settings.png)

</details>





This document provides comprehensive reference documentation for Label Studio's REST API. The API enables programmatic access to all Label Studio functionality including project management, task creation and retrieval, annotation operations, user management, and cloud storage integration.

For information about the backend architecture that implements these APIs, see [Backend Architecture](#3.3). For details on the frontend components that consume these APIs, see [Frontend Architecture](#3.2).

---

## 8.1 API Overview

Label Studio exposes a REST API built on Django REST Framework (DRF). The API endpoints follow RESTful conventions with JSON request and response bodies.

### Base Configuration

The global REST framework settings, including authentication and permission classes, are configured in `label_studio/core/settings/base.py`, lines 242-276.

### Authentication Methods

- **Token Authentication:** The primary method for programmatic API access. Clients include the token in the request header as `Authorization: Token <token>` for legacy tokens or `Authorization: Bearer <token>` for personal access tokens.
- **Session Authentication:** Used mainly for browser-based sessions after login.

See the detailed token distinction and usage in [API Overview](#8.1) and [API Overview](#8.1).

### Middleware Stack

API requests traverse a middleware chain managing CORS, security, authentication, session management, logging, and database retry logic before reaching the API view handlers.

```mermaid
flowchart TD
    Request["HTTP Request"] --> CorsMiddleware["CorsMiddleware"]
    CorsMiddleware --> SecurityMiddleware["SecurityMiddleware"]
    SecurityMiddleware --> SessionMiddleware["SessionMiddleware"]
    SessionMiddleware --> LocaleMiddleware["LocaleMiddleware"]
    LocaleMiddleware --> CsrfMiddleware["CsrfViewMiddleware"]
    CsrfMiddleware --> XApiKeyMiddleware["XApiKeySupportMiddleware"]
    XApiKeyMiddleware --> AuthMiddleware["AuthenticationMiddleware"]
    AuthMiddleware --> MessageMiddleware["MessageMiddleware"]
    MessageMiddleware --> CommonMiddleware["CommonMiddleware (AppendSlashWithoutRedirect)"]
    CommonMiddleware --> UserAgentMiddleware["UserAgentMiddleware"]
    UserAgentMiddleware --> SessionUIDMiddleware["SetSessionUIDMiddleware"]
    SessionUIDMiddleware --> ContextLogMiddleware["ContextLogMiddleware"]
    ContextLogMiddleware --> DBRetryMiddleware["DatabaseIsLockedRetryMiddleware"]
    DBRetryMiddleware --> ThreadLocalMiddleware["ThreadLocalMiddleware"]
    ThreadLocalMiddleware --> JWTMiddleware["JWTAuthenticationMiddleware"]
    JWTMiddleware --> APIView["API View Handler"]
```

### Exception Handling

Custom exception handler `custom_exception_handler` intercepts errors to provide detailed, structured JSON responses including an exception UUID for tracing. It integrates with Sentry for server-side error monitoring.

```mermaid
flowchart TD
    Exception["Exception Raised"] --> StatusCheck{"Status Code < 500?"}
    StatusCheck -->|Yes| SkipSentry["Skip Sentry Logging"]
    StatusCheck -->|No| LogSentry["Log Exception to Sentry"]
    SkipSentry --> GenerateID["Generate Exception UUID"]
    LogSentry --> GenerateID
    GenerateID --> BuildResponse["Build JSON Response Body"]
    BuildResponse --> ReturnResp["Return JSON Response"]

    subgraph "Response Body Fields"
        Id["id: Exception UUID"]
        StatusCode["status_code: HTTP Status Code"]
        Version["version: Label Studio Version"]
        Detail["detail: Error Message"]
        ValidationErrors["validation_errors: Validation Details (if any)"]
    end
```

### OpenAPI Schema Generation

Label Studio uses `drf-spectacular` for dynamically generating OpenAPI 3.0 schema documents that describe available endpoints, parameters, and response schemas. This enables client generation and interactive exploration.

For more details, see [API Overview](#8.1).

**Sources:**  
[label_studio/core/settings/base.py:242-276]()  
[label_studio/core/utils/common.py:83-161]()

---

## 8.2 Projects API

The Projects API domain handles management of projects including creation, retrieval, updating, deletion, validation of label configs, and task assignment.

### Key API Endpoints and Classes

- `ProjectListAPI` — List all projects or create a new project.
- `ProjectAPI` — Retrieve, update, or delete project by ID.
- `ProjectImportAPI` — Import data asynchronously into a project.
- `ProjectNextTaskAPI` — Get the next task to assign in a specific project.

```mermaid
classDiagram
    class ProjectListAPI {
        +GET /api/projects/
        +POST /api/projects/
        -serializer_class: ProjectSerializer
        -permission_required: ViewClassPermission
        -pagination_class: ProjectListPagination
    }
    
    class ProjectAPI {
        +GET /api/projects/:pk
        +PATCH /api/projects/:pk
        +DELETE /api/projects/:pk
        -serializer_class: ProjectSerializer
    }
    
    class ProjectImportAPI {
        +POST /api/projects/:id/import
        -serializer_class: ImportApiSerializer
    }
    
    class ProjectNextTaskAPI {
        +GET /api/projects/:id/next
        -serializer_class: NextTaskSerializer
    }
    
    ProjectListAPI --> ProjectSerializer
    ProjectAPI --> ProjectSerializer
    ProjectNextTaskAPI --> NextTaskSerializer
```

### Project Statistics

Project endpoints provide aggregated statistics such as:

- Total tasks count, finished tasks count
- Total annotations and prediction counts
- Counts of useful annotations and ground truth annotations
- Skipped annotations count

These metrics are optimized through annotated queryset methods in the `ProjectManager`.

### Task Assignment and Sampling

The next task endpoint leverages Label Studio's sophisticated next task assignment logic involving various sampling strategies (sequential, uniform, uncertainty sampling), task locking, overlap controls, and skip queue mechanisms.

For full endpoint details and payload specifications, see [Projects API](#8.2).

**Sources:**  
[label_studio/projects/api.py:1-180]()  
[label_studio/projects/models.py:77-107,165-175]()  
[label_studio/projects/serializers.py:37-68]()

---

## 8.3 Tasks API

The Tasks API supports task lifecycle operations, including creation, filtering and listing, retrieval, updating, deletion, and bulk management.

### Task Model Structure

- Core `Task` model contains the data JSON to be annotated.
- Supports ML integration metadata, inner IDs, and advanced properties.
- State tracked through FSM (Finite State Machine) for lifecycle management.

### Task Creation Workflow

```mermaid
flowchart TD
    Request["POST /api/tasks/"] --> Serializer["TaskSerializer"]
    Serializer --> Validator["TaskValidator"]
    Validator --> ProjectCheck{"Project Exists?"}
    ProjectCheck -->|Yes| DataValidation["Validate data against label config"]
    DataValidation --> CreateTask["Create Task instance in DB"]
    CreateTask --> AssignInnerID["Assign inner_id for task"]
    AssignInnerID --> Response201["201 Created Response"]
```

### URI Resolution for Storage

Tasks data can include URIs such as `s3://`, `gs://`, or others which are resolved using configured storage backends to accessible URLs. These URLs enable frontend task display and preview.

For detailed parameters and endpoint description, see [Tasks API](#8.3).

**Sources:**  
[label_studio/tasks/models.py:52-176,438-484]()  
[label_studio/tasks/api.py:1-154]()  
[label_studio/tasks/serializers.py:182-234]()

---

## 8.4 Annotations API

This domain manages annotation and prediction lifecycle operations: creation, retrieval, update, deletion, draft handling, and predictions management.

### Annotation Creation Flow

```mermaid
flowchart TD
    Request["POST /api/tasks/:id/annotations"] --> Serializer["AnnotationSerializer"]
    Serializer --> ValidateResult["Validate annotation result against labeling config"]
    ValidateResult --> CheckUniqueID{"Is unique_id provided and exists?"}
    CheckUniqueID -->|No| CreateAnnotation["Create and Save Annotation Object"]
    CreateAnnotation --> UpdateTaskCounters["Update task annotation statistics"]
    UpdateTaskCounters --> Response201["Return 201 Created Response"]
```

### Prediction Handling

- Predictions created by ML backends are validated with the project’s label config for consistency.
- Predictions support version tagging and filtering in API requests.

For comprehensive details on annotation and prediction endpoints, see [Annotations API](#8.4).

**Sources:**  
[label_studio/tasks/models.py:682-805,1013-1064]()  
[label_studio/tasks/serializers.py:61-124,136-175]()

---

## 8.5 Users and Organizations API

This API domain manages user profiles, authentication, organization membership, session management, and token lifecycle.

- Supports login/logout flows.
- Provides current user ("whoami") information endpoints.
- Allows organization membership listing and role assignments.
- Manages token creation, revocation, and usage.

Detailed user and organization API operations are described in [Users and Organizations API](#8.5).

**Sources:**  
[label_studio/core/settings/base.py:609-609]()  
(users/models.py files and implied code)

---

## 8.6 Storage API

The Storage API manages connections to external storage backends including AWS S3, Google Cloud Storage, Azure Blob Storage, Redis, and local filesystems.

It provides:

- Storage connection management endpoints.
- Sync operations to import/export data from/to storage.
- Proxy endpoints for secure data access.
- Storage link management for tasks and projects.

```mermaid
flowchart TD
    Request["POST /api/storages/:type/:id/sync"] --> StartJob["start_job_async_or_sync()"]
    StartJob --> BackgroundSync["Background Job: import_sync_background"]
    BackgroundSync --> ScanStorage["storage.scan_and_create_links()"]
    ScanStorage --> CreateTasks["Bulk Create Task Records for new inputs"]
```

For complete API usage and configuration instructions, see [Storage API](#8.6).

**Sources:**  
[label_studio/io_storages/api.py:1-267]()  
[label_studio/core/redis.py:12-12]()

---

## 8.7 Data Manager API

The Data Manager API facilitates advanced filtering, sorting, saved views management, columns configuration, and bulk actions on tasks in the Data Manager frontend.

- Manages `View` objects which store saved filter and order criteria.
- Uses `PrepareParams` to generate optimized queryset calls.
- Supports detailed column visibility and ordering adjustments.

For detailed information on views, filters, bulk operations, and task queries, see [Data Manager API](#8.7).

**Sources:**  
[label_studio/data_manager/api.py:50-168]()  
(label_studio/data_manager/functions.py only referred)

---

## 8.8 Import and Export API

This API domain supports importing new tasks and predictions, uploading files, exporting annotated data, and exporting project snapshots.

### Import API Features

- Supports multiple input formats: JSON, CSV, TSV, and others.
- Allows asynchronous import jobs in non-community editions.
- Incorporates prediction import capabilities.
- Returns import job IDs for status polling.

### Export API Features

- Creates snapshot exports in various annotation formats including JSON, CSV, COCO, and YOLO.
- Allows filtering by tasks or annotations during export.
- Runs export jobs asynchronously for large data.
- Supports export artifact downloads.

For detailed endpoint specs with examples, see [Import and Export API](#8.8).

**Sources:**  
[label_studio/data_import/api.py:1-319]()  
[label_studio/data_import/uploader.py:52]()  
[label_studio/projects/api.py:700-864]()  

---

# Bridging Natural Language Space to Code Entity Space

### Diagram 1: Mapping API Domain Names to Primary Code Entities

```mermaid
flowchart TD
    subgraph "API Domains"
        Projects["Projects API"]
        Tasks["Tasks API"]
        Annotations["Annotations API"]
        UsersOrgs["Users and Organizations API"]
        Storage["Storage API"]
        DataManager["Data Manager API"]
        ImportExport["Import and Export API"]
    end

    subgraph "Primary Code Entities"
        ProjectListAPI["ProjectListAPI (projects/api.py)"]
        ProjectModel["Project Model (projects/models.py)"]
        TaskModel["Task Model (tasks/models.py)"]
        TaskAPI["Task API (tasks/api.py)"]
        AnnotationAPI["Annotations Serializers & API (tasks/serializers.py, tasks/api.py)"]
        UserModel["User Model (users/models.py)"]
        StorageAPI["Storage API (io_storages/api.py)"]
        DataManagerAPI["DataManager API (data_manager/api.py)"]
        ImportAPI["Import API (data_import/api.py)"]
        ExportAPI["Export Functions (projects/api.py)"]
    end

    Projects --> ProjectListAPI
    ProjectListAPI --> ProjectModel

    Tasks --> TaskAPI
    TaskAPI --> TaskModel

    Annotations --> AnnotationAPI
    AnnotationAPI --> TaskModel
    AnnotationAPI --> ProjectModel

    UsersOrgs --> UserModel

    Storage --> StorageAPI

    DataManager --> DataManagerAPI

    ImportExport --> ImportAPI
    ImportExport --> ExportAPI
```

### Diagram 2: Core REST API Handling Flow

```mermaid
flowchart TD
    Client["API Client HTTP Request"] --> MiddlewareStack["Django Middleware Stack"]
    MiddlewareStack --> Routing["DRF URL Routing"]
    Routing --> Viewset["ViewSet or APIView"]
    
    Viewset --> Serializer["Request Serializer (Validation)"]
    Serializer --> BusinessLogic["Business Logic / Model Operations"]
    BusinessLogic --> Database["Database Models"]
    
    Database --> SerializerResponse["Response Serializer"]
    SerializerResponse --> Client["API Client HTTP Response"]

    subgraph "Middleware Stack"
        direction TB
        Cors["CorsMiddleware"]
        Auth["AuthenticationMiddleware"]
        CSRF["CsrfViewMiddleware"]
        DBRetry["DatabaseIsLockedRetryMiddleware"]
        JWT["JWTAuthenticationMiddleware"]

        Client --> Cors --> Auth --> CSRF --> DBRetry --> JWT --> Routing
    end
```

---

This high-level API reference outlines the modular design and main concepts of Label Studio's REST API. For detailed endpoint specifications, parameter descriptions, request/response examples, and advanced usage, please refer to the respective child pages listed below:

- [API Overview](#8.1)  
- [Projects API](#8.2)  
- [Tasks API](#8.3)  
- [Annotations API](#8.4)  
- [Users and Organizations API](#8.5)  
- [Storage API](#8.6)  
- [Data Manager API](#8.7)  
- [Import and Export API](#8.8)

---

**Sources:**  
[label_studio/core/settings/base.py:242-276,381-405]()  
[label_studio/core/utils/common.py:83-161]()  
[label_studio/projects/api.py:1-180,700-864]()  
[label_studio/projects/models.py:77-107,165-175]()  
[label_studio/projects/serializers.py:37-68]()  
[label_studio/tasks/api.py:1-154]()  
[label_studio/tasks/models.py:52-176,438-484,682-805,1013-1064]()  
[label_studio/tasks/serializers.py:61-124,136-175,182-234]()  
[label_studio/data_manager/api.py:50-168]()  
[label_studio/data_import/api.py:1-319]()  
[label_studio/io_storages/api.py:1-267]()  
[label_studio/core/redis.py:12-12]()

---

