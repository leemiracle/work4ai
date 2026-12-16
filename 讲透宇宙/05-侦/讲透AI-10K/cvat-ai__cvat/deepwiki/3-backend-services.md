<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 3 Backend Services · fetched 2026-11-19 -->

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [cvat-sdk/gen/requirements.txt](cvat-sdk/gen/requirements.txt)
- [cvat/apps/engine/backup.py](cvat/apps/engine/backup.py)
- [cvat/apps/engine/cache.py](cvat/apps/engine/cache.py)
- [cvat/apps/engine/cloud_provider.py](cvat/apps/engine/cloud_provider.py)
- [cvat/apps/engine/frame_provider.py](cvat/apps/engine/frame_provider.py)
- [cvat/apps/engine/media_extractors.py](cvat/apps/engine/media_extractors.py)
- [cvat/apps/engine/models.py](cvat/apps/engine/models.py)
- [cvat/apps/engine/serializers.py](cvat/apps/engine/serializers.py)
- [cvat/apps/engine/task.py](cvat/apps/engine/task.py)
- [cvat/apps/engine/tests/test_rest_api.py](cvat/apps/engine/tests/test_rest_api.py)
- [cvat/apps/engine/utils.py](cvat/apps/engine/utils.py)
- [cvat/apps/engine/views.py](cvat/apps/engine/views.py)
- [cvat/apps/profiler.py](cvat/apps/profiler.py)
- [cvat/asgi.py](cvat/asgi.py)
- [cvat/requirements/all.txt](cvat/requirements/all.txt)
- [cvat/requirements/base.in](cvat/requirements/base.in)
- [cvat/requirements/base.txt](cvat/requirements/base.txt)
- [cvat/requirements/development.in](cvat/requirements/development.in)
- [cvat/requirements/development.txt](cvat/requirements/development.txt)
- [cvat/requirements/production.in](cvat/requirements/production.in)
- [cvat/requirements/production.txt](cvat/requirements/production.txt)
- [cvat/requirements/testing.in](cvat/requirements/testing.in)
- [cvat/requirements/testing.txt](cvat/requirements/testing.txt)
- [cvat/rqworker.py](cvat/rqworker.py)
- [cvat/settings/base.py](cvat/settings/base.py)
- [cvat/utils/http.py](cvat/utils/http.py)
- [cvat/utils/remote_debugger.py](cvat/utils/remote_debugger.py)
- [cvat/utils/version.py](cvat/utils/version.py)
- [manage.py](manage.py)
- [site/requirements.txt](site/requirements.txt)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/requirements.in](utils/dataset_manifest/requirements.in)
- [utils/dataset_manifest/requirements.txt](utils/dataset_manifest/requirements.txt)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



This page provides an overview of the CVAT backend services architecture, their responsibilities, and how they interact. It covers the server components, worker processes, task management, and data processing pipeline. For information about specific API endpoints, see [Engine API](#3.1).

## Overview

The CVAT backend is a Django application that uses Django REST Framework (DRF) to expose a RESTful API. It consists of multiple Django apps that handle different aspects of the system, from processing media files to managing annotations and integrating with external services. The backend follows a distributed worker architecture using Redis Queue (RQ) for asynchronous task processing.

**Django Backend Architecture**

```mermaid
flowchart TB
    subgraph "Django Application (manage.py)"
        subgraph "Installed Apps"
            EngineApp["cvat.apps.engine"]
            DatasetApp["cvat.apps.dataset_manager"]
            LambdaApp["cvat.apps.lambda_manager"]
            QualityApp["cvat.apps.quality_control"]
            IAMApp["cvat.apps.iam"]
            OrgsApp["cvat.apps.organizations"]
            WebhooksApp["cvat.apps.webhooks"]
            EventsApp["cvat.apps.events"]
            ConsensusApp["cvat.apps.consensus"]
            RedisHandlerApp["cvat.apps.redis_handler"]
            AccessTokensApp["cvat.apps.access_tokens"]
        end

        subgraph "Django REST Framework"
            ViewSets["ViewSets<br/>(ProjectViewSet, TaskViewSet, JobViewSet)"]
            Serializers["Serializers<br/>(ProjectReadSerializer, TaskWriteSerializer)"]
            Permissions["Permission Classes<br/>(ProjectPermission, TaskPermission)"]
        end

        subgraph "Background Job System"
            DjangoRQ["django_rq"]
            RQScheduler["rq_scheduler"]
        end
    end

    subgraph "Worker Processes (RQ Workers)"
        ImportWorker["cvat_worker_import<br/>(IMPORT_DATA queue)"]
        ExportWorker["cvat_worker_export<br/>(EXPORT_DATA queue)"]
        AnnotationWorker["cvat_worker_annotation<br/>(AUTO_ANNOTATION queue)"]
        ChunksWorker["cvat_worker_chunks<br/>(CHUNKS queue)"]
        QualityWorker["cvat_worker_quality_reports<br/>(QUALITY_REPORTS queue)"]
        WebhooksWorker["cvat_worker_webhooks<br/>(WEBHOOKS queue)"]
        ConsensusWorker["cvat_worker_consensus<br/>(CONSENSUS queue)"]
        UtilsWorker["cvat_worker_utils<br/>(CLEANING, NOTIFICATIONS)"]
    end

    subgraph "Databases"
        PostgreSQL["PostgreSQL<br/>(CVAT_POSTGRES_HOST)"]
        RedisInMem["Redis In-Memory<br/>(CVAT_REDIS_INMEM_HOST)"]
        RedisOnDisk["Kvrocks<br/>(CVAT_REDIS_ONDISK_HOST)"]
        ClickHouse["ClickHouse<br/>(CLICKHOUSE_HOST)"]
    end

    ViewSets --> EngineApp
    ViewSets --> DatasetApp
    ViewSets --> QualityApp

    EngineApp --> DjangoRQ
    DjangoRQ --> ImportWorker
    DjangoRQ --> ExportWorker
    DjangoRQ --> AnnotationWorker
    DjangoRQ --> ChunksWorker
    DjangoRQ --> QualityWorker
    DjangoRQ --> WebhooksWorker
    DjangoRQ --> ConsensusWorker
    DjangoRQ --> UtilsWorker

    EngineApp --> PostgreSQL
    EngineApp --> RedisInMem
    EngineApp --> RedisOnDisk
    EventsApp --> ClickHouse

    ImportWorker --> PostgreSQL
    ExportWorker --> PostgreSQL
    ChunksWorker --> RedisOnDisk
    QualityWorker --> PostgreSQL
```
Sources: [cvat/settings/base.py:111-151](), [cvat/apps/engine/views.py:188-189](), [Dockerfile:110-112]()

## Core Django Applications

The CVAT backend is organized into multiple Django applications, each responsible for a specific domain.

### cvat.apps.engine

The core application that implements the main business logic. Key components include:

**Models** ([cvat/apps/engine/models.py]()):
- `Project`: Top-level organizational unit [cvat/apps/engine/models.py:85]()
- `Task`: Represents an annotation task with associated data [cvat/apps/engine/models.py:90]()
- `Job`: Individual work unit within a task segment [cvat/apps/engine/models.py:81]()
- `Segment`: Defines frame ranges for jobs [cvat/apps/engine/models.py:217]()
- `Data`: Stores task data configuration and media metadata [cvat/apps/engine/models.py:78]()
- `Label`, `AttributeSpec`: Define annotation schemas [cvat/apps/engine/models.py:83]()
- `CloudStorage`: Cloud storage configuration [cvat/apps/engine/models.py:76]()
- `AnnotationGuide`, `Asset`: Annotation guidelines and resources [cvat/apps/engine/models.py:72-73]()

**ViewSets** ([cvat/apps/engine/views.py]()):
- `ProjectViewSet`: CRUD operations for projects (`/api/projects/`) [cvat/apps/engine/views.py:135-137]()
- `TaskViewSet`: Task management (`/api/tasks/`) [cvat/apps/engine/views.py:139-143]()
- `JobViewSet`: Job operations (`/api/jobs/`) [cvat/apps/engine/views.py:128-131]()
- `ServerViewSet`: Server information endpoints (`/api/server/`) [cvat/apps/engine/views.py:189]()
- `CloudStorageViewSet`: Cloud storage management [cvat/apps/engine/views.py:115-117]()

**Serializers** ([cvat/apps/engine/serializers.py]()):
- `ProjectReadSerializer`, `ProjectWriteSerializer`: Project serialization [cvat/apps/engine/serializers.py:136-137]()
- `TaskReadSerializer`, `TaskWriteSerializer`: Task serialization with nested data [cvat/apps/engine/serializers.py:140-143]()
- `JobReadSerializer`, `JobWriteSerializer`: Job serialization [cvat/apps/engine/serializers.py:128-131]()
- `DataSerializer`: Data configuration serialization [cvat/apps/engine/serializers.py:122]()
- `LabelSerializer`, `AttributeSerializer`: Annotation schema serialization [cvat/apps/engine/serializers.py:133]()

**Background Task Processing** ([cvat/apps/engine/task.py](), [cvat/apps/engine/backup.py]()):
- `create_thread()`: Main task creation logic.
- `_create_segments_and_jobs()`: Job generation based on segment configuration [cvat/apps/engine/task.py:205]()
- `TaskCreator`, `DatasetImporter`, `BackupImporter`: RQ job classes [cvat/apps/engine/views.py:49]()

For details, see [Engine API](#3.1).

### cvat.apps.dataset_manager

Handles import/export of annotations in 30+ formats using the Datumaro library.

**Key Components**:
- Format registry: Maps format names to importers/exporters.
- `TaskAnnotation`: Annotation data access layer.
- `CvatDataExtractor`: Converts CVAT annotations to Datumaro format.

For details, see [Dataset Import/Export](#3.3).

### cvat.apps.lambda_manager

Integrates with Nuclio serverless platform for AI/ML model inference.

**Key Components**:
- Function invocation interface.
- Result conversion to CVAT annotation format.
- Gateway to Nuclio deployment methods (direct/dashboard).

For details, see [AI/ML Integration](#3.4).

### cvat.apps.quality_control

Implements quality assessment and validation features.

**Key Components**:
- Quality report generation.
- Ground truth job management.
- Annotation comparison algorithms.
- Conflict detection and metrics calculation.

For details, see [Quality Control](#3.5).

### cvat.apps.iam

Identity and Access Management module integrating with Open Policy Agent (OPA).

**Key Components**:
- Authentication backends.
- Permission classes that query OPA for authorization decisions [cvat/apps/engine/views.py:92-105]().
- IAM context builders that provide user/organization context to OPA.

**Configuration** ([cvat/settings/base.py:223-243]()):
- `IAM_OPA_HOST`: OPA server URL (default: `http://opa:8181`).
- `IAM_ROLES`: Role definitions.

For details, see [Authentication and Authorization](#3.6).

## Worker Services Architecture

CVAT uses Redis Queue (RQ) for distributed background task processing. Each worker type monitors a specific queue and processes jobs asynchronously.

**RQ Queue Configuration and Workers**

```mermaid
flowchart TB
    subgraph "Django Application"
        ViewSets["DRF ViewSets"]
        DjangoRQ["django_rq.enqueue()"]
    end

    subgraph "Redis Queues (CVAT_QUEUES)"
        ImportQ["IMPORT_DATA<br/>timeout: 4h"]
        ExportQ["EXPORT_DATA<br/>timeout: 4h"]
        AnnotationQ["AUTO_ANNOTATION<br/>timeout: 24h"]
        WebhooksQ["WEBHOOKS<br/>timeout: 1h"]
        NotificationsQ["NOTIFICATIONS<br/>timeout: 1h"]
        QualityQ["QUALITY_REPORTS<br/>timeout: 1h"]
        CleaningQ["CLEANING<br/>timeout: 2h"]
        ChunksQ["CHUNKS<br/>timeout: 5m"]
        ConsensusQ["CONSENSUS<br/>timeout: 1h"]
    end

    subgraph "Worker Processes"
        ImportWorker["cvat_worker_import"]
        ExportWorker["cvat_worker_export"]
        AnnotationWorker["cvat_worker_annotation"]
        WebhooksWorker["cvat_worker_webhooks"]
        UtilsWorker["cvat_worker_utils"]
        QualityWorker["cvat_worker_quality_reports"]
        ChunksWorker["cvat_worker_chunks"]
        ConsensusWorker["cvat_worker_consensus"]
    end

    subgraph "Job Classes"
        TaskCreator["TaskCreator"]
        DatasetImporter["DatasetImporter"]
        BackupImporter["BackupImporter"]
        ChunkPrep["prepare_chunk_buff()"]
    end

    ViewSets --> DjangoRQ

    DjangoRQ --> ImportQ
    DjangoRQ --> ExportQ
    DjangoRQ --> AnnotationQ
    DjangoRQ --> WebhooksQ
    DjangoRQ --> NotificationsQ
    DjangoRQ --> QualityQ
    DjangoRQ --> CleaningQ
    DjangoRQ --> ChunksQ
    DjangoRQ --> ConsensusQ

    ImportQ --> ImportWorker
    ExportQ --> ExportWorker
    AnnotationQ --> AnnotationWorker
    WebhooksQ --> WebhooksWorker
    NotificationsQ --> UtilsWorker
    QualityQ --> QualityWorker
    CleaningQ --> UtilsWorker
    ChunksQ --> ChunksWorker
    ConsensusQ --> ConsensusWorker

    ImportWorker --> TaskCreator
    ImportWorker --> DatasetImporter
    ImportWorker --> BackupImporter
    ChunksWorker --> ChunkPrep
```
Sources: [cvat/settings/base.py:214-343](), [Dockerfile:110-112]()

### Queue Definitions

All queues are defined in `CVAT_QUEUES` enum ([cvat/settings/base.py:269-278]()):

| Queue Name | Purpose | Timeout |
|-----------|---------|---------|
| `IMPORT_DATA` | Task creation, dataset imports | 4h |
| `EXPORT_DATA` | Dataset/annotation exports | 4h |
| `AUTO_ANNOTATION` | AI model inference | 24h |
| `WEBHOOKS` | HTTP webhook delivery | 1h |
| `NOTIFICATIONS` | Email/system notifications | 1h |
| `QUALITY_REPORTS` | Quality metrics generation | 1h |
| `CLEANING` | Periodic cleanup tasks | 2h |
| `CHUNKS` | Video/image chunk preparation | 5m |
| `CONSENSUS` | Annotation consensus calculation | 1h |

### Worker Types and Responsibilities

**Import Worker** (`cvat_worker_import`):
- Enqueued by: `TaskCreator`, `DatasetImporter`, `BackupImporter` [cvat/apps/engine/views.py:49]().
- Processes: Task creation from uploaded files, dataset imports, backup restoration.
- Key functions: `create_thread()` in [cvat/apps/engine/task.py]().

**Export Worker** (`cvat_worker_export`):
- Processes: Dataset format conversion and export.
- Output location: Export cache directory (`settings.EXPORT_CACHE_ROOT`).

**Chunks Worker** (`cvat_worker_chunks`):
- Processes: On-demand video chunk preparation and compression.
- Stores in: Kvrocks (Redis on-disk) cache.

**Quality Reports Worker** (`cvat_worker_quality_reports`):
- Processes: Annotation comparison, conflict detection, metric calculation.

**Utils Worker** (`cvat_worker_utils`):
- Processes both `CLEANING` and `NOTIFICATIONS` queues.
- Handles periodic maintenance tasks and notifications.

For details, see [Background Jobs and Workers](#3.7).

## RQ Job Lifecycle

Redis Queue (RQ) manages background job execution with status tracking and result storage.

**RQ Job ID Patterns** ([cvat/apps/engine/rq.py]()):
Jobs use structured IDs for tracking and coordination:
- `ImportRequestId`: Tracking for data/dataset imports [cvat/apps/engine/rq.py:106]().
- `ImportRQMeta`: Import progress and status messages [cvat/apps/engine/rq.py:106]().

For details, see [Background Jobs and Workers](#3.7).

## Data Storage and Caching

CVAT uses multiple storage systems:

1. **PostgreSQL**: Main relational database for metadata, annotations, and system state [cvat/settings/base.py:135-136]().
2. **Redis In-Memory**: Fast in-memory store for queue management and transient data [cvat/settings/base.py:281-285]().
3. **Redis On-Disk (Kvrocks)**: Persistent storage for caching [cvat/settings/base.py:287-291]().
4. **File Storage**: Local or shared file system for media files, exports, and imports.
5. **Cloud Storage**: Optional integration with AWS S3, Azure Blob Storage, or Google Cloud Storage [cvat/apps/engine/models.py:265-269]().

### Media Cache

The Media Cache system optimizes the delivery of image and video frames to the client by caching processed chunks.

For details, see [Caching Strategy](#4.2).

## Key Workflows

### Task Creation Process

Task creation is a multi-step process involving ViewSet actions, background jobs, and media processing.

**Key Functions in Task Creation** ([cvat/apps/engine/task.py]()):
1. `_generate_segment_params(db_task, ...)`: Calculates segment/job boundaries [cvat/apps/engine/task.py:136-203]().
2. `_create_segments_and_jobs(db_task, ...)`: Creates Segment and Job models [cvat/apps/engine/task.py:205-217]().

**Media Processing Classes** ([cvat/apps/engine/media_extractors.py]()):
- `VideoReader`: Processes video files [cvat/apps/engine/media_extractors.py:41]().
- `ImageListReader`: Handles image sequences [cvat/apps/engine/media_extractors.py:35]().
- `Mpeg4ChunkWriter`, `ZipChunkWriter`: Chunk generation for efficient streaming [cvat/apps/engine/media_extractors.py:37-42]().

Sources: [cvat/apps/engine/task.py:136-217](), [cvat/apps/engine/views.py:722-1076]().

### Annotation Workflow

Annotation involves retrieving media chunks and synchronizing annotation changes.

**Key Components**:
- `JobViewSet.annotations()`: CRUD for annotations (GET/POST/PUT/PATCH/DELETE `/api/jobs/{id}/annotations`) [cvat/apps/engine/views.py:38]().
- `LabeledDataSerializer`: Main annotation serializer [cvat/apps/engine/serializers.py:132]().
- `LabeledShape`, `LabeledTrack`, `Tag`: Annotation storage models [cvat/apps/engine/models.py:87-94]().

For details, see [Annotation Management](#3.2).

### Dataset Import/Export Process

Dataset format conversion uses the Datumaro library and background workers.

**Key Classes**:
- `ExportCacheManager`: Manages cached exports [cvat/apps/engine/backup.py:36]().
- `DatasetImporter`: Background job for importing datasets [cvat/apps/engine/views.py:49]().

For details, see [Dataset Import/Export](#3.3).

## Configuration

Backend services are configured via environment variables and Django settings modules.

### Django Settings

**Settings Modules** ([cvat/settings/]()):
- `base.py`: Common settings for all environments [cvat/settings/base.py:1-16]().
- `production.py`: Production-specific settings.
- `development.py`: Development tools [cvat/requirements/development.txt:1-18]().
- `testing.py`: Test configuration.

### Key Configuration Options

**Database Configuration** ([cvat/settings/base.py:711-732]()):
Includes `CVAT_POSTGRES_HOST`, `CVAT_POSTGRES_DBNAME`, etc.

**Redis Configuration** ([cvat/settings/base.py:281-296]()):
Includes `CVAT_REDIS_INMEM_HOST` and `CVAT_REDIS_ONDISK_HOST`.

Sources: [cvat/settings/base.py:111-151](), [Dockerfile:110-112]().

## Authentication and Authorization

The backend supports multiple authentication methods defined in `REST_FRAMEWORK['DEFAULT_AUTHENTICATION_CLASSES']` [cvat/settings/base.py:188-193]():
- `TokenAuthentication`
- `AccessTokenAuthentication`
- `SessionAuthentication`
- `BasicAuthenticationEx`

For details, see [Authentication and Authorization](#3.6).

## Cloud Storage Integration

CVAT supports reading from and writing to cloud storage for both task data and exports.

**Cloud Storage Provider Architecture**

```mermaid
classDiagram
    class CloudStorage {
        <<Django Model>>
        +provider_type: CloudProviderChoice
        +resource: str
        +credentials_type: CredentialsTypeChoice
    }

    class ICloudStorage {
        <<Interface>>
        +get_status() Status
        +download_fileobj(key, file_obj)
        +upload_fileobj(key, file_obj)
    }

    class AWS_S3_BUCKET {
        +_client: boto3.client
    }

    class AZURE_CONTAINER {
        +_container_client: ContainerClient
    }

    class GOOGLE_CLOUD_STORAGE {
        +_bucket: storage.Bucket
    }

    CloudStorage --> ICloudStorage
    ICloudStorage <|-- AWS_S3_BUCKET
    ICloudStorage <|-- AZURE_CONTAINER
    ICloudStorage <|-- GOOGLE_CLOUD_STORAGE

    class CloudProviderChoice {
        <<Enum>>
        AWS_S3_BUCKET
        AZURE_CONTAINER
        GOOGLE_CLOUD_STORAGE
    }
```

**Supported Providers** ([cvat/apps/engine/models.py:265-269]()):
- `AMAZON_S3` (AWS_S3_BUCKET)
- `AZURE_BLOB_STORAGE` (AZURE_CONTAINER)
- `GOOGLE_CLOUD_STORAGE`

Sources: [cvat/apps/engine/cloud_provider.py:43-47](), [cvat/apps/engine/models.py:265-269]().

## Conclusion

The CVAT backend services provide a robust and scalable foundation for the computer vision annotation tool. The distributed architecture with specialized workers allows for efficient processing of different types of tasks, while the various storage options support flexibility in deployment and data management.

---

