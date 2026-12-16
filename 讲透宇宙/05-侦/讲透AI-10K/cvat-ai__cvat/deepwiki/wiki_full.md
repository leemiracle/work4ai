# Page: CVAT Overview

# CVAT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yaml](.github/ISSUE_TEMPLATE/bug.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [changelog.d/fragment.j2](changelog.d/fragment.j2)
- [changelog.d/scriv.ini](changelog.d/scriv.ini)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/apps/dataset_manager/formats/registry.py](cvat/apps/dataset_manager/formats/registry.py)
- [cvat/apps/dataset_manager/tests/assets/annotations.json](cvat/apps/dataset_manager/tests/assets/annotations.json)
- [cvat/apps/dataset_manager/tests/assets/tasks.json](cvat/apps/dataset_manager/tests/assets/tasks.json)
- [cvat/apps/dataset_manager/tests/test_formats.py](cvat/apps/dataset_manager/tests/test_formats.py)
- [cvat/apps/dataset_manager/tests/test_rest_api_formats.py](cvat/apps/dataset_manager/tests/test_rest_api_formats.py)
- [cvat/schema.yml](cvat/schema.yml)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)

</details>



## Purpose and Scope

This document provides a high-level introduction to CVAT (Computer Vision Annotation Tool), explaining its purpose, key features, target users, and overall system architecture. For detailed information about specific subsystems, refer to:
- System architecture details - see [System Architecture](#1.1)
- Data model entities and relationships - see [Core Data Model](#1.2)
- REST API structure and patterns - see [REST API Overview](#1.3)
- Frontend implementation - see [Frontend Architecture](#2)
- Backend services - see [Backend Services](#3)
- Deployment configurations - see [Deployment](#5)

---

## What is CVAT?

CVAT is an open-source, web-based annotation platform for computer vision datasets. It provides a comprehensive environment for creating, managing, and exporting annotated image, video, and 3D point cloud datasets used in machine learning model training. The system is designed for collaborative annotation workflows, supporting multiple users, organizations, and projects.

**Current Version**: 2.73.1
**License**: MIT
**Core Technology Stack**:
- **Frontend**: React 18.2.0 with Redux state management [cvat-ui/package.json:51-62]()
- **Backend**: Django REST Framework (Python) [cvat/schema.yml:5]()
- **Databases**: PostgreSQL 15, Redis 7.2.11, Kvrocks 2.15.0, ClickHouse [docker-compose.yml:43-70,331]()
- **API Gateway**: Traefik [docker-compose.yml:106]()
- **AI/ML Integration**: Nuclio serverless functions [README.md:152]()
- **Authorization**: Open Policy Agent (OPA) [docker-compose.yml:92]()

Sources: [cvat/__init__.py:7](), [cvat-ui/package.json:1-69](), [docker-compose.yml:1-431](), [helm-chart/Chart.yaml:1-62]()

---

## Key Features

### Annotation Capabilities
- **2D Annotations**: Bounding boxes, polygons, polylines, points, ellipses, cuboids, masks, tags, skeletons, and audio intervals [CHANGELOG.md:38-60]()
- **3D Annotations**: Point cloud annotation for LiDAR datasets with cuboid support.
- **Video Annotation**: Frame-by-frame annotation with object tracking and interpolation.
- **Audio Tasks**: Support for audio annotation with waveform visualization and interval creation [CHANGELOG.md:38-49,88-95]()

### Workflow Management
- **Hierarchical Organization**: Organizations → Projects → Tasks → Jobs structure.
- **Job Assignment**: Multi-user collaboration with job assignment and review workflows [README.md:43-44]()
- **Quality Control**: Ground truth jobs, quality reports, and consensus workflows [README.md:118-119]()
- **Review Workflow**: Issue tracking and flag resolution.

### AI-Assisted Annotation
- **Auto-annotation**: Serverless AI functions via Nuclio for automatic detection and segmentation [README.md:111-113]()
- **Interactive Annotation**: Support for interactor models (e.g., SAM) with mask previews [CHANGELOG.md:41-42]()
- **AI Agents**: Interface and agent support for interaction auto-annotation functions [CHANGELOG.md:174-177]()

### Data Management
- **Cloud Storage Integration**: AWS S3, Azure Blob Storage, Google Cloud Storage [README.md:123-124]()
- **Format Support**: 20+ import/export formats via Datumaro (COCO, YOLO, Pascal VOC, KITTI, etc.) [README.md:142-145]()
- **Webhooks**: Async request webhooks for operations like exports and backups [CHANGELOG.md:28-36,67-70]()

Sources: [CHANGELOG.md:1-200](), [cvat/schema.yml:1-198](), [docker-compose.yml:38-431](), [README.md:23-155]()

---

## Target Users

| User Role | Typical Use Cases |
|-----------|------------------|
| **Annotators** | Create annotations using manual and AI-assisted tools; edit audio intervals [CHANGELOG.md:58-60]() |
| **Project Managers** | Organize projects, assign work to annotators, and track progress [README.md:114-115]() |
| **ML Engineers** | Prepare training datasets, integrate custom AI models, and automate via SDK/CLI [README.md:132-139]() |
| **Data Scientists** | Analyze quality reports and validate dataset integrity [README.md:118-121]() |
| **System Administrators** | Deploy CVAT via Docker/Kubernetes and manage user access [README.md:95-107]() |

Sources: [cvat/schema.yml:1-198](), [README.md:1-155]()

---

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        WebBrowser["Web Browser (Chrome/Edge)"]
        PythonSDK["cvat-sdk<br/>Python Library"]
        CLI["cvat-cli<br/>Terminal Tool"]
    end
    
    subgraph "API Gateway"
        Traefik["Traefik<br/>Reverse Proxy<br/>:8080"]
        NginxUI["Nginx (in cvat_server)<br/>Static Assets"]
    end
    
    subgraph "Frontend Application"
        ReactApp["cvat-ui<br/>React 18.2.0"]
        CvatCore["cvat-core<br/>API Client Library"]
        Canvas2D["cvat-canvas<br/>2D Rendering"]
        Canvas3D["cvat-canvas3d<br/>3D Rendering"]
    end
    
    subgraph "Backend Services (Django)"
        DjangoServer["cvat_server<br/>REST API & WSGI"]
        WorkerUtils["cvat_worker_utils<br/>notifications, cleaning"]
        WorkerImport["cvat_worker_import<br/>RQ: import"]
        WorkerExport["cvat_worker_export<br/>RQ: export"]
        WorkerAnnotation["cvat_worker_annotation<br/>RQ: annotation"]
        WorkerChunks["cvat_worker_chunks<br/>RQ: chunks"]
        WorkerQuality["cvat_worker_quality_reports<br/>RQ: quality_reports"]
        WorkerWebhooks["cvat_worker_webhooks<br/>RQ: webhooks"]
        WorkerConsensus["cvat_worker_consensus<br/>RQ: consensus"]
    end
    
    subgraph "Data Layer"
        PostgreSQL[("cvat_db<br/>PostgreSQL 15")]
        RedisInmem[("cvat_redis_inmem<br/>Redis 7.2")]
        RedisOndisk[("cvat_redis_ondisk<br/>Kvrocks 2.15")]
        ClickHouse[("cvat_clickhouse<br/>Analytics DB")]
    end
    
    WebBrowser --> NginxUI
    WebBrowser --> ReactApp
    PythonSDK --> Traefik
    CLI --> Traefik
    
    ReactApp --> CvatCore
    CvatCore --> Traefik
    
    Traefik --> DjangoServer
    
    DjangoServer --> PostgreSQL
    DjangoServer --> RedisInmem
    DjangoServer --> RedisOndisk
    DjangoServer --> ClickHouse
    
    RedisInmem --> WorkerImport
    RedisInmem --> WorkerExport
    RedisInmem --> WorkerChunks
    
    WorkerImport --> PostgreSQL
    WorkerExport --> PostgreSQL
    WorkerChunks --> RedisOndisk
```

**Architecture Overview**:

CVAT follows a **multi-tier microservices architecture**:

1.  **Client Layer**: Web browsers (Chrome/Edge recommended), Python SDK, and CLI [README.md:72-74, 132-137]()
2.  **API Gateway**: Traefik routes requests to `cvat_server`; Nginx serves the UI assets [docker-compose.yml:106, 267]()
3.  **Application Layer**: A Django REST API server and a set of specialized Redis Queue (RQ) workers for asynchronous processing [docker-compose.yml:86-250]()
4.  **Data Layer**: Uses PostgreSQL for metadata, Redis for in-memory caching/queues, Kvrocks for persistent media chunk caching, and ClickHouse for analytics [docker-compose.yml:41-85, 331]()

Sources: [docker-compose.yml:1-431](), [helm-chart/values.yaml:1-250]()

---

## Core Components

### Frontend Stack (cvat-ui)

The frontend is a **single-page application** (SPA) built with:
- **cvat-ui**: The main React application [cvat-ui/package.json:2-4]()
- **cvat-core**: The library providing the data model and API communication logic [cvat-ui/package.json:42]()
- **cvat-canvas / cvat-canvas3d**: Specialized components for 2D and 3D annotation rendering [cvat-ui/package.json:40-41]()
- **Redux**: Used for global state management [cvat-ui/package.json:58-65]()

Sources: [cvat-ui/package.json:1-69]()

### Backend Stack (cvat-server)

The backend is a **Django** application utilizing **Redis Queue (RQ)** for background tasks:
- **cvat_server**: Handles REST API requests, authentication, and authorization via OPA [docker-compose.yml:86-121]()
- **RQ Workers**: Specialized workers for different task types:
    - `cvat_worker_import`: Handles dataset and annotation imports [docker-compose.yml:139-153]()
    - `cvat_worker_export`: Manages dataset, annotation, and backup exports [docker-compose.yml:155-170]()
    - `cvat_worker_chunks`: Processes media into chunks for efficient web delivery [docker-compose.yml:219-234]()
    - `cvat_worker_webhooks`: Delivers event notifications to external systems [docker-compose.yml:187-202]()

Sources: [docker-compose.yml:86-250](), [CHANGELOG.md:28-36]()

### Data Storage Strategy

| Technology | Role | Persistence |
|------------|------|-------------|
| **PostgreSQL 15** | Primary database for Tasks, Jobs, Annotations, and Users [docker-compose.yml:43-50]() | Persistent |
| **Redis 7.2** | RQ job queues and short-term session caching [docker-compose.yml:54-66]() | In-memory with snapshots |
| **Kvrocks 2.15** | Persistent cache for media chunks (Redis-compatible) [docker-compose.yml:68-85]() | Persistent on disk |
| **ClickHouse** | Storage for analytics events and user activity [docker-compose.yml:331-343]() | Persistent |

Sources: [docker-compose.yml:41-343]()

---

## API Structure

The CVAT REST API follows standard RESTful principles and is documented via OpenAPI:

- **Base URL**: `/api/`
- **Authentication**: Supports Token (PAT), Session, and Basic authentication [cvat/schema.yml:27-33]()
- **Key Resources**:
    - `/api/projects`: Project management
    - `/api/tasks`: Task management and media upload
    - `/api/jobs`: Individual annotation jobs
    - `/api/webhooks`: Integration with external services [CHANGELOG.md:34-36]()
- **Filtering**: Supports complex filtering using **JSON Logic** [cvat/schema.yml:97-105]()

Sources: [cvat/schema.yml:1-198](), [CHANGELOG.md:28-36]()

---

## Deployment Topologies

### Docker Compose
The standard way to deploy CVAT Community for local or small-team use. It orchestrates all necessary microservices including the database, cache, and analytics stack [docker-compose.yml:40-431]().

### Kubernetes (Helm)
For production-grade deployments, a Helm chart is provided, allowing for horizontal scaling of the server and workers [helm-chart/Chart.yaml:1-62](). It supports external databases and cloud storage integrations [helm-chart/values.yaml:10-183]().

---

## Client Libraries

### Python SDK
A high-level library to automate CVAT workflows.
- **Package**: `cvat-sdk`
- **Generation**: Generated from the OpenAPI schema [cvat-sdk/gen/generate.sh:28-35]()

### Command-Line Interface (CLI)
A terminal-based tool for common operations like task creation and profile management.
- **Package**: `cvat-cli`
- **Key Commands**: `cvat-cli profile`, `cvat-cli task`, `cvat-cli config` [CHANGELOG.md:116-118, 171-172]()

Sources: [cvat-sdk/gen/generate.sh:1-54](), [cvat-cli/pyproject.toml:1-43]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [backend_entrypoint.sh](backend_entrypoint.sh)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-sdk/gen/requirements.txt](cvat-sdk/gen/requirements.txt)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat-ui/react_nginx.conf](cvat-ui/react_nginx.conf)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/apps/profiler.py](cvat/apps/profiler.py)
- [cvat/asgi.py](cvat/asgi.py)
- [cvat/nginx.conf](cvat/nginx.conf)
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
- [cvat/schema.yml](cvat/schema.yml)
- [cvat/utils/http.py](cvat/utils/http.py)
- [cvat/utils/remote_debugger.py](cvat/utils/remote_debugger.py)
- [cvat/utils/version.py](cvat/utils/version.py)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [manage.py](manage.py)
- [site/requirements.txt](site/requirements.txt)
- [supervisord/server.conf](supervisord/server.conf)
- [supervisord/worker-pool.conf](supervisord/worker-pool.conf)
- [utils/dataset_manifest/requirements.in](utils/dataset_manifest/requirements.in)
- [utils/dataset_manifest/requirements.txt](utils/dataset_manifest/requirements.txt)

</details>



## Purpose and Scope

This document describes the high-level system architecture of CVAT, a web-based computer vision annotation platform. It focuses on the layered design and interactions between components, including the client-server model, microservices-style workers, multi-tier data storage, and integration with external services. It emphasizes process management using `supervisord`, Traefik routing, and the analytics stack.

For reference on core database entities, see [Core Data Model](#1.2). For API design and authentication details, see [REST API Overview](#1.3).

---

## Architectural Overview

CVAT is designed as a scalable, multi-tier web application. It follows the client-server model complemented by microservices in the form of background worker containers processing asynchronous jobs. Data storage is multi-tiered, mixing relational DBMS, distributed in-memory and on-disk caches, and columnar analytical databases.

### System Components Diagram

```mermaid
graph TB
    subgraph ClientTier["Client Tier"]
        Browser["Web Browser (React UI)"]
        SDK["cvat_sdk (Python SDK)"]
        CLI["cvat-cli (CLI Tool)"]
    end

    subgraph PresentationTier["Presentation Tier"]
        UIServer["Nginx UI Server<br/>(cvat-ui:8000)"]
        Traefik["Traefik Reverse Proxy<br/>(traefik:8080)"]
    end

    subgraph ApplicationTier["Application Tier"]
        DjangoServer["Django Application Server<br/>(cvat_server:8080)"]
        Workers["Background Workers (RQ Queues)"]
    end

    subgraph DataTier["Data Tier"]
        PostgreSQL[("PostgreSQL Metadata Database<br/>(cvat_db:5432)")]
        Redis[("Redis In-Memory Cache & RQ<br/>(cvat_redis_inmem:6379)")]
        Kvrocks[("Kvrocks Persistent Chunk Cache<br/>(cvat_redis_ondisk:6666)")]
        ClickHouse[("ClickHouse Analytics Database<br/>(cvat_clickhouse:8123)")]
        FileStorage[/"File Storage<br/>(/home/django/data)"/]
    end

    subgraph ExternalServices["External Services"]
        CloudStorage["Cloud Storage (S3, Azure Blob, GCS)"]
        Nuclio["Nuclio Serverless AI Functions"]
        OPA["Open Policy Agent (Authorization)"]
    end

    Browser --> UIServer
    Browser --> Traefik
    SDK --> Traefik
    CLI --> Traefik

    UIServer -.serves.-> Browser
    Traefik --> DjangoServer

    DjangoServer --> Workers
    DjangoServer --> PostgreSQL
    DjangoServer --> Redis
    DjangoServer --> Kvrocks
    DjangoServer --> ClickHouse
    DjangoServer --> FileStorage
    DjangoServer --> OPA

    Workers --> PostgreSQL
    Workers --> Redis
    Workers --> Kvrocks
    Workers --> FileStorage

    DjangoServer --> CloudStorage
    DjangoServer --> Nuclio
    FileStorage -.backup.-> CloudStorage
```

**Sources:** [docker-compose.yml:1-431](), [helm-chart/values.yaml:1-555](), [cvat/__init__.py:1-9]()

---

## Deployment Models

### Docker Compose Deployment

The typical single-host deployment orchestrates all containers via Docker Compose. The `cvat_server` and `cvat_worker_*` containers are built from the same base `Dockerfile` [Dockerfile:1-213]().

| Service             | Container Name       | Image                          | Role                                            |
|---------------------|----------------------|--------------------------------|-------------------------------------------------|
| `cvat_server`       | cvat_server          | cvat/server:${CVAT_VERSION}    | Django application server running `nginx` and `gunicorn` |
| `cvat_ui`           | cvat_ui              | cvat/ui:${CVAT_VERSION}        | Frontend UI static assets served by Nginx        |
| `cvat_db`           | cvat_db              | postgres:15-alpine             | PostgreSQL database for metadata storage         |
| `cvat_redis_inmem`  | cvat_redis_inmem     | redis:7.2.11-alpine            | In-memory cache and RQ job queue broker          |
| `cvat_redis_ondisk` | cvat_redis_ondisk    | apache/kvrocks:2.15.0          | Persistent chunk cache using Redis protocol      |
| `cvat_clickhouse`   | cvat_clickhouse      | clickhouse/clickhouse-server:23.11-alpine | Analytics OLAP database                    |
| `traefik`           | traefik              | traefik:v3.6                   | Reverse proxy and dynamic router                 |
| `cvat_opa`          | cvat_opa             | openpolicyagent/opa:1.12.2     | Centralized authorization policy engine          |
| `cvat_worker_*`     | various              | cvat/server:${CVAT_VERSION}    | Background workers for specific async tasks      |

**Process Management:**  
Backend containers use `supervisord` to manage internal processes. For example, `cvat_server` runs Django via `mod_wsgi` (or gunicorn depending on config) and Nginx [supervisord/server.conf:1-14](). Workers run `rqworker` instances [supervisord/worker-pool.conf:1-11]().

**Traefik Routing:**  
Traefik uses Docker labels to route traffic [docker-compose.yml:105-112]():
- `/api/`, `/static/`, `/admin`, `/django-rq` → `cvat_server` (port 8080)
- Default path `/` → `cvat_ui` (port 8000)

**Sources:** [docker-compose.yml:8-431](), [Dockerfile:135-201](), [supervisord/server.conf:1-14]()

### Kubernetes/Helm Deployment

The Helm chart provides production-grade orchestration [helm-chart/Chart.yaml:1-62]().

- **Replicas:** Configurable replicas for `server` [helm-chart/values.yaml:41-61]() and various `worker` types [helm-chart/values.yaml:62-156]().
- **Probes:** Uses `readinessProbe` and `livenessProbe` to monitor backend health [helm-chart/values.yaml:53-67]().
- **Ingress:** Traefik Ingress controller manages external traffic routing [helm-chart/values.yaml:526-555]().

**Sources:** [helm-chart/Chart.yaml:1-62](), [helm-chart/values.yaml:10-555]()

---

## Client Layer

### Web Browser Client
A React 18 SPA [cvat-ui/package.json:51]() that uses `cvat-canvas` for 2D drawing and `cvat-canvas3d` for 3D point cloud annotation [cvat-ui/package.json:40-41](). It communicates with the backend via the `cvat-core` library [cvat-ui/package.json:42]().

### Python SDK & CLI
The `cvat-sdk` is generated from the OpenAPI `cvat/schema.yml` [cvat-sdk/gen/generate.sh:18](). The `cvat-cli` provides a command-line interface for automation [cvat-cli/src/cvat_cli/version.py:1]().

---

## Worker Layer

CVAT uses Redis Queue (RQ) for background processing [cvat/requirements/base.txt:283](). Workers are specialized by the type of queue they consume.

```mermaid
graph LR
    subgraph Queues["Redis Queues (cvat_redis_inmem)"]
        Q_Export["export"]
        Q_Import["import"]
        Q_Chunks["chunks"]
        Q_Annot["annotation"]
        Q_Webhooks["webhooks"]
    end

    subgraph Workers["RQ Workers"]
        W_Export["cvat_worker_export"]
        W_Import["cvat_worker_import"]
        W_Chunks["cvat_worker_chunks"]
        W_Annot["cvat_worker_annotation"]
        W_Webhooks["cvat_worker_webhooks"]
    end

    Q_Export --> W_Export
    Q_Import --> W_Import
    Q_Chunks --> W_Chunks
    Q_Annot --> W_Annot
    Q_Webhooks --> W_Webhooks
```

- **cvat_worker_export:** Processes dataset/annotation exports [docker-compose.yml:155-169]().
- **cvat_worker_import:** Processes dataset/annotation imports [docker-compose.yml:139-153]().
- **cvat_worker_chunks:** Handles media chunking and transcoding [docker-compose.yml:219-233]().
- **cvat_worker_webhooks:** Dispatches outgoing webhook notifications [docker-compose.yml:187-201]().
- **cvat_worker_annotation:** Handles auto-annotation tasks [docker-compose.yml:171-185]().

**Sources:** [docker-compose.yml:120-247](), [cvat/rqworker.py:1-20]()

---

## Data Layer

### Multi-Tier Storage Strategy

1.  **PostgreSQL (Metadata):** Durable storage for core entities defined in `cvat/apps/engine/models.py`.
2.  **Redis (Hot Cache):** In-memory storage for RQ job states and session data [docker-compose.yml:54-66]().
3.  **Kvrocks (Persistent Cache):** Disk-based Redis-compatible storage for large binary chunks (e.g., video frames) [docker-compose.yml:68-84]().
4.  **ClickHouse (Analytics):** OLAP database for event logging [docker-compose.yml:33-38]().
5.  **Local/Cloud Storage:** Media files are stored in `/home/django/data` [docker-compose.yml:114]() or external providers like S3 [cvat/requirements/base.txt:20]().

**Sources:** [docker-compose.yml:41-85](), [cvat/requirements/base.txt:1-30]()

---

## External Integrations

### Open Policy Agent (OPA)
Enforces authorization rules. The backend provides a bundle of Rego policies, and OPA evaluates requests based on the user's role and organization [helm-chart/values.yaml:235-275]().

### Analytics Stack
- **Vector:** Collects logs and events from the backend [docker-compose.yml:376-395]().
- **ClickHouse:** Stores events for long-term analysis [docker-compose.yml:345-364]().
- **Grafana:** Visualizes the metrics stored in ClickHouse [docker-compose.yml:397-417]().

**Sources:** [docker-compose.yml:345-417](), [helm-chart/Chart.yaml:39-52]()

---

## Versioning Policy

CVAT uses a synchronized versioning scheme across its components [cvat/__init__.py:7]().

| Component | Version File |
| :--- | :--- |
| Core Backend | [cvat/__init__.py:7]() |
| UI Frontend | [cvat-ui/package.json:3]() |
| Python SDK | [cvat-sdk/gen/generate.sh:11]() |
| CLI Tool | [cvat-cli/src/cvat_cli/version.py:1]() |
| Helm Chart | [helm-chart/Chart.yaml:19]() |

**Sources:** [cvat/__init__.py:7-9](), [cvat-ui/package.json:3](), [cvat-sdk/gen/generate.sh:11](), [cvat-cli/src/cvat_cli/version.py:1](), [helm-chart/Chart.yaml:19]()

---

# Page: Core Data Model

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-core/src/annotations-collection.ts](cvat-core/src/annotations-collection.ts)
- [cvat-core/src/annotations-objects/annotation-common.ts](cvat-core/src/annotations-objects/annotation-common.ts)
- [cvat-core/src/annotations-objects/audio-interval.ts](cvat-core/src/annotations-objects/audio-interval.ts)
- [cvat-core/src/annotations-objects/drawn.ts](cvat-core/src/annotations-objects/drawn.ts)
- [cvat-core/src/annotations-objects/mask-shape.ts](cvat-core/src/annotations-objects/mask-shape.ts)
- [cvat-core/src/annotations-objects/scored.ts](cvat-core/src/annotations-objects/scored.ts)
- [cvat-core/src/annotations-objects/shape.ts](cvat-core/src/annotations-objects/shape.ts)
- [cvat-core/src/annotations-objects/skeleton-shape.ts](cvat-core/src/annotations-objects/skeleton-shape.ts)
- [cvat-core/src/annotations-objects/skeleton-track.ts](cvat-core/src/annotations-objects/skeleton-track.ts)
- [cvat-core/src/annotations-objects/tag.ts](cvat-core/src/annotations-objects/tag.ts)
- [cvat-core/src/annotations-objects/track.ts](cvat-core/src/annotations-objects/track.ts)
- [cvat-core/src/annotations-objects/types.ts](cvat-core/src/annotations-objects/types.ts)
- [cvat-core/src/annotations.ts](cvat-core/src/annotations.ts)
- [cvat-core/src/api-implementation.ts](cvat-core/src/api-implementation.ts)
- [cvat-core/src/api.ts](cvat-core/src/api.ts)
- [cvat-core/src/enums.ts](cvat-core/src/enums.ts)
- [cvat-core/src/frames.ts](cvat-core/src/frames.ts)
- [cvat-core/src/index.ts](cvat-core/src/index.ts)
- [cvat-core/src/object-state.ts](cvat-core/src/object-state.ts)
- [cvat-core/src/server-proxy.ts](cvat-core/src/server-proxy.ts)
- [cvat-core/src/server-response-types.ts](cvat-core/src/server-response-types.ts)
- [cvat-core/src/session-implementation.ts](cvat-core/src/session-implementation.ts)
- [cvat-core/src/session.ts](cvat-core/src/session.ts)
- [cvat-ui/src/actions/annotation-actions.ts](cvat-ui/src/actions/annotation-actions.ts)
- [cvat-ui/src/cvat-core-wrapper.ts](cvat-ui/src/cvat-core-wrapper.ts)
- [cvat-ui/src/reducers/annotation-reducer.ts](cvat-ui/src/reducers/annotation-reducer.ts)
- [cvat-ui/src/reducers/index.ts](cvat-ui/src/reducers/index.ts)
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
- [cvat/settings/base.py](cvat/settings/base.py)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



This page documents the fundamental entities and their relationships within the CVAT ecosystem. The data model is designed to handle hierarchical project organization, multi-stage annotation workflows, and diverse computer vision data types.

## Overview

CVAT's data model follows a strict hierarchy. Organizations act as top-level tenants, containing Projects. Projects group related Tasks that share a common label specification. Tasks are subdivided into Segments to facilitate parallel work, and each Segment is assigned one or more Jobs.

```mermaid
graph TD
    subgraph "Hierarchy [Natural Language to Code]"
        ORG["Organization (iam.models.Organization)"]
        PROJ["Project (engine.models.Project)"]
        TASK["Task (engine.models.Task)"]
        SEG["Segment (engine.models.Segment)"]
        JOB["Job (engine.models.Job)"]
        DATA["Data (engine.models.Data)"]
        
        ORG -->|contains| PROJ
        PROJ -->|contains| TASK
        TASK -->|has| DATA
        TASK -->|partitioned into| SEG
        SEG -->|instantiates| JOB
    end
```
Sources: [cvat/apps/engine/models.py:490-558](), [cvat/apps/engine/models.py:791-855](), [cvat/apps/engine/models.py:686-692](), [cvat/apps/engine/models.py:695-744]()

## Entity Relationships

The following diagram details the database relationships and key attributes defined in the Django models.

```mermaid
erDiagram
    "engine.Project" ||--o{ "engine.Task" : "contains"
    "engine.Project" ||--o{ "engine.Label" : "defines"
    "engine.Task" ||--|| "engine.Data" : "references"
    "engine.Task" ||--o{ "engine.Label" : "defines"
    "engine.Task" ||--o{ "engine.Segment" : "partitioned into"
    "engine.Segment" ||--o{ "engine.Job" : "assigned as"
    
    "engine.Data" ||--o{ "engine.ClientFile" : "tracks"
    "engine.Job" ||--o{ "engine.LabeledShape" : "contains"
    "engine.Job" ||--o{ "engine.LabeledTrack" : "contains"
    "engine.Job" ||--o{ "engine.LabeledImage" : "contains"
    "engine.Job" ||--o{ "engine.LabeledAudioInterval" : "contains"
    
    "engine.Label" ||--o{ "engine.AttributeSpec" : "has"
    "engine.LabeledShape" }o--|| "engine.Label" : "uses"

    "engine.Project" {
        string name
        int owner_id
        int organization_id
    }
    "engine.Task" {
        string name
        string mode
        int segment_size
    }
    "engine.Job" {
        string state
        string stage
        string type
    }
    "engine.Data" {
        int size
        string media_type
        string storage
    }
```
Sources: [cvat/apps/engine/models.py:490-558](), [cvat/apps/engine/models.py:791-855](), [cvat/apps/engine/models.py:686-744](), [cvat/apps/engine/models.py:1001-1057]()

## Core Entities

### Organization
The `Organization` model (located in the `iam` app) provides multi-tenancy. All projects, tasks, and cloud storages can be associated with an organization via an `organization_id`.
Sources: [cvat/apps/organizations/models.py:1-100]()

### Project
A `Project` serves as a template for labels. If a task belongs to a project, it inherits the project's label set.
- **Class**: `Project` [cvat/apps/engine/models.py:490-558]()
- **Serializer**: `ProjectReadSerializer` [cvat/apps/engine/serializers.py:153-166]()

### Task and Data
A `Task` represents the primary unit of work. It is associated with a `Data` object, which describes the underlying media.
- **Dimension**: Supports `2d` or `3d` via `DimensionType` [cvat/apps/engine/models.py:51-62]().
- **Mode**: Defined by `TaskMode` (e.g., `annotation` or `interpolation`) [cvat/apps/engine/models.py:77]().
- **Media Types**: Defined by `MediaType` (e.g., `image`, `video`, `audio`) [cvat/apps/engine/models.py:68]().
Sources: [cvat/apps/engine/models.py:791-855](), [cvat/apps/engine/models.py:288-401]()

### Segment and Job
Tasks are split into `Segments` based on the `segment_size` and `overlap` parameters [cvat/apps/engine/task.py:141-202](). Each segment creates a `Job`.
- **Job States**: `new`, `in progress`, `completed`, `rejected` (via `StateChoice`) [cvat/apps/engine/models.py:121-134]().
- **Job Stages**: `annotation`, `validation`, `acceptance` (via `StageChoice`) [cvat/apps/engine/models.py:108-120]().
- **Job Types**: `annotation`, `ground_truth`, `consensus_replica` [cvat/apps/engine/models.py:187-198]().
Sources: [cvat/apps/engine/models.py:686-744](), [cvat/apps/engine/task.py:205-230]()

## Label System
Labels define what can be annotated. They are polymorphic and support various geometric types.

| Label Type | Description | Enum Value |
| :--- | :--- | :--- |
| **Rectangle** | Bounding box | `rectangle` |
| **Polygon** | Closed set of points | `polygon` |
| **Polyline** | Open set of points | `polyline` |
| **Points** | Set of individual points | `points` |
| **Cuboid** | 3D bounding box | `cuboid` |
| **Mask** | RLE or bitmask | `mask` |
| **Skeleton** | Hierarchical set of points | `skeleton` |
| **Tag** | Image-level classification | `tag` |

Sources: [cvat/apps/engine/models.py:83-106]()

### Attributes
Each `Label` can have multiple `AttributeSpec` objects. These define metadata for annotations (e.g., "occluded", "color").
- **Input Types**: `select`, `number`, `text`, `radio`, `checkbox` [cvat/apps/engine/models.py:993]().
Sources: [cvat/apps/engine/models.py:990-997]()

## Annotation Type Hierarchy

CVAT distinguishes between single-frame objects and multi-frame tracks.

```mermaid
classDiagram
    class AnnotationObject {
        +int label_id
        +int frame
        +string source
    }
    class LabeledShape {
        +string type
        +float[] points
        +float rotation
        +bool occluded
    }
    class LabeledTrack {
        +TrackedShape[] shapes
    }
    class LabeledImage {
        +AttributeVal[] attributes
    }
    class LabeledAudioInterval {
        +int end_frame
    }

    AnnotationObject <|-- LabeledShape
    AnnotationObject <|-- LabeledTrack
    AnnotationObject <|-- LabeledImage
    AnnotationObject <|-- LabeledAudioInterval
```
Sources: [cvat/apps/engine/models.py:1001-1057](), [cvat-core/src/annotations-objects/types.ts]()

## Storage Model

CVAT supports multiple storage backends for media and backups.
- **Storage Choice**: `local`, `share`, `cloud_storage` [cvat/apps/engine/models.py:160-172]().
- **Cloud Providers**: `AWS_S3_BUCKET`, `AZURE_CONTAINER`, `GOOGLE_CLOUD_STORAGE` [cvat/apps/engine/models.py:265-269]().
- **Storage Methods**: `cache` (Redis-based) or `file_system` [cvat/apps/engine/models.py:148-158]().

### Data Flow for Chunks
When a task is created, media is processed into chunks for efficient delivery to the client.
1. `TaskCreator` enqueues a job in Redis [cvat/apps/engine/background.py:49]().
2. `MediaCache` manages the lifecycle of compressed and original chunks [cvat/apps/engine/cache.py:192-230]().
3. `TaskFrameProvider` serves specific frames to the frontend [cvat/apps/engine/media_io/frame_provider.py]().

Sources: [cvat/apps/engine/models.py:148-172](), [cvat/apps/engine/cache.py:192-230](), [cvat/apps/engine/media_io/frame_provider.py]()

---

# Page: REST API Overview

# REST API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/apps/engine/backup.py](cvat/apps/engine/backup.py)
- [cvat/apps/engine/cache.py](cvat/apps/engine/cache.py)
- [cvat/apps/engine/cloud_provider.py](cvat/apps/engine/cloud_provider.py)
- [cvat/apps/engine/filters.py](cvat/apps/engine/filters.py)
- [cvat/apps/engine/frame_provider.py](cvat/apps/engine/frame_provider.py)
- [cvat/apps/engine/location.py](cvat/apps/engine/location.py)
- [cvat/apps/engine/media_extractors.py](cvat/apps/engine/media_extractors.py)
- [cvat/apps/engine/mixins.py](cvat/apps/engine/mixins.py)
- [cvat/apps/engine/models.py](cvat/apps/engine/models.py)
- [cvat/apps/engine/serializers.py](cvat/apps/engine/serializers.py)
- [cvat/apps/engine/task.py](cvat/apps/engine/task.py)
- [cvat/apps/engine/tests/test_rest_api.py](cvat/apps/engine/tests/test_rest_api.py)
- [cvat/apps/engine/utils.py](cvat/apps/engine/utils.py)
- [cvat/apps/engine/view_utils.py](cvat/apps/engine/view_utils.py)
- [cvat/apps/engine/views.py](cvat/apps/engine/views.py)
- [cvat/apps/events/serializers.py](cvat/apps/events/serializers.py)
- [cvat/apps/events/views.py](cvat/apps/events/views.py)
- [cvat/apps/organizations/views.py](cvat/apps/organizations/views.py)
- [cvat/apps/quality_control/apps.py](cvat/apps/quality_control/apps.py)
- [cvat/apps/quality_control/default_settings.py](cvat/apps/quality_control/default_settings.py)
- [cvat/apps/quality_control/signals.py](cvat/apps/quality_control/signals.py)
- [cvat/apps/quality_control/urls.py](cvat/apps/quality_control/urls.py)
- [cvat/apps/webhooks/event_type.py](cvat/apps/webhooks/event_type.py)
- [cvat/apps/webhooks/signals.py](cvat/apps/webhooks/signals.py)
- [cvat/apps/webhooks/views.py](cvat/apps/webhooks/views.py)
- [cvat/schema.yml](cvat/schema.yml)
- [cvat/settings/base.py](cvat/settings/base.py)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



## Purpose and Scope

This document provides an overview of CVAT's REST API architecture, covering its structure, authentication mechanisms, common request patterns, and versioning approach. The REST API is the primary interface for programmatic access to CVAT, used by the web frontend, Python SDK, and CLI tools.

For detailed information about specific API endpoints and their behavior, refer to the OpenAPI schema at [cvat/schema.yml:1-14](). For information about authentication and authorization policies, see the **Authentication and Authorization** page.

## API Architecture

The CVAT REST API is built on **Django REST Framework (DRF)** and follows REST architectural principles. All API endpoints are prefixed with `/api/` and are accessed through the Traefik reverse proxy on port 8080.

### Technology Stack

```mermaid
graph TB
    Client["Client<br/>(Browser/SDK/CLI)"]
    Traefik["Traefik Reverse Proxy<br/>Port 8080"]
    DRF["Django REST Framework<br/>ViewSets & Serializers"]
    Django["Django ORM<br/>Models & Queries"]
    PostgreSQL["PostgreSQL Database"]
    
    Client -->|"HTTP/HTTPS<br/>/api/*"| Traefik
    Traefik -->|"Routes to backend"| DRF
    DRF -->|"Serialization<br/>Validation"| Django
    Django -->|"SQL Queries"| PostgreSQL
```

**Sources:** [cvat/settings/base.py:176-206](), [docker-compose.yml:105-112](), [cvat/apps/engine/views.py:188-212]()

### Request Processing Pipeline

```mermaid
graph LR
    Request["HTTP Request"]
    Middleware["Django Middleware"]
    Auth["Authentication"]
    Perms["Permission Check"]
    View["ViewSet Action"]
    Serializer["Serializer"]
    Response["HTTP Response"]
    
    Request --> Middleware
    Middleware --> Auth
    Auth --> Perms
    Perms --> View
    View --> Serializer
    Serializer --> Response
```

The request flows through Django middleware layers defined in `MIDDLEWARE` configuration, including:
- `SessionMiddleware` - Session management
- `CorsMiddleware` - Cross-origin resource sharing
- `AuthenticationMiddleware` - User authentication
- `cvat.apps.iam.middleware.ContextMiddleware` - IAM context injection
- `cvat.apps.events.middleware.RequestTrackingMiddleware` - Request logging

**Sources:** [cvat/settings/base.py:188-193](), [cvat/apps/engine/views.py:92-105]()

## API Endpoints Structure

CVAT's API is organized into resource-based endpoints following RESTful conventions. The primary resources include:

| Resource | Base Path | Primary ViewSet |
|----------|-----------|----------------|
| Projects | `/api/projects` | `ProjectViewSet` |
| Tasks | `/api/tasks` | `TaskViewSet` |
| Jobs | `/api/jobs` | `JobViewSet` |
| Labels | `/api/labels` | `LabelViewSet` |
| Comments | `/api/comments` | `CommentViewSet` |
| Issues | `/api/issues` | `IssueViewSet` |
| Cloud Storages | `/api/cloudstorages` | `CloudStorageViewSet` |
| Users | `/api/users` | `UserViewSet` |
| Organizations | `/api/organizations` | `OrganizationViewSet` |
| Webhooks | `/api/webhooks` | `WebhookViewSet` |
| Quality Reports | `/api/quality/reports` | `QualityReportViewSet` |
| Access Tokens | `/api/auth/access_tokens` | N/A |

### ViewSet Actions Pattern

All resource ViewSets follow a standard CRUD pattern provided by DRF mixins:

```mermaid
graph TB
    List["list()<br/>GET /api/resource"]
    Retrieve["retrieve()<br/>GET /api/resource/{id}"]
    Create["create()<br/>POST /api/resource"]
    Update["partial_update()<br/>PATCH /api/resource/{id}"]
    Delete["destroy()<br/>DELETE /api/resource/{id}"]
    Custom["Custom Actions<br/>@action decorator"]
    
    ViewSet["viewsets.GenericViewSet<br/>+mixins.ListModelMixin<br/>+mixins.RetrieveModelMixin<br/>+mixins.CreateModelMixin<br/>+mixins.DestroyModelMixin"] --> List
    ViewSet --> Retrieve
    ViewSet --> Create
    ViewSet --> Update
    ViewSet --> Delete
    ViewSet --> Custom
```

**Example ViewSet Structure:**

The `ProjectViewSet` class demonstrates this pattern:
- `list()` - List all projects with filtering/pagination.
- `retrieve(pk)` - Get project details.
- `create()` - Create new project.
- `partial_update(pk)` - Update project fields.
- `destroy(pk)` - Delete project.
- `@action(detail=True, methods=['GET']) annotations()` - Custom action for project annotations.

**Sources:** [cvat/apps/engine/views.py:37-43](), [cvat/apps/engine/views.py:188-212]()

## Authentication Methods

CVAT supports four authentication methods that can be used interchangeably:

### Authentication Methods Overview

```mermaid
graph TB
    subgraph "Authentication Classes"
        TokenAuth["TokenAuthentication<br/>rest_framework.authentication"]
        AccessTokenAuth["AccessTokenAuthentication<br/>cvat.apps.access_tokens.authentication"]
        SessionAuth["SessionAuthentication<br/>rest_framework.authentication"]
        BasicAuth["BasicAuthenticationEx<br/>cvat.apps.iam.authentication"]
    end
    
    subgraph "Token Storage"
        AuthToken["authtoken_token table<br/>(deprecated)"]
        AccessToken["access_tokens_apitoken table"]
        Session["django_session table"]
    end
    
    TokenAuth -.reads.-> AuthToken
    AccessTokenAuth -.reads.-> AccessToken
    SessionAuth -.reads.-> Session
    BasicAuth -.verifies.-> UserDB["iam_user table"]
    
    Client["API Client"] -->|"Authorization: Token"| TokenAuth
    Client -->|"Authorization: ApiAccessToken"| AccessTokenAuth
    Client -->|"Cookie: sessionid"| SessionAuth
    Client -->|"Authorization: Basic"| BasicAuth
```

**Sources:** [cvat/settings/base.py:188-193](), [cvat/schema.yml:27-33, 56-62]()

### 1. Session Authentication

Used primarily by the web frontend. After logging in via `/api/auth/login`, a session cookie is set.

**Usage:**
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "user@example.com",
  "password": "password"
}
```

**Sources:** [cvat/schema.yml:279-314]()

### 2. Token Authentication (Deprecated)

Legacy authentication method using Django REST Framework tokens. Still functional but deprecated in favor of Access Tokens.

**Sources:** [cvat/settings/base.py:189]()

### 3. Access Token Authentication

Recommended method for API access. Supports Personal Access Tokens (PATs) with scoped permissions and expiration dates.

**Creating a token:**
```http
POST /api/auth/access_tokens
Content-Type: application/json

{
  "name": "My API Token",
  "expiry_date": "2026-12-31T23:59:59Z",
  "read_only": false
}
```

**Usage:**
```http
GET /api/tasks
Authorization: ApiAccessToken cvat_abcdef1234567890abcdef1234567890
```

**Sources:** [cvat/schema.yml:88-260](), [CHANGELOG.md:116-118]()

### 4. Basic HTTP Authentication

Supports direct username/password authentication for simple integrations, implemented via `BasicAuthenticationEx`.

**Sources:** [cvat/settings/base.py:192]()

## Request and Response Format

### Content Type

CVAT uses a custom content type for API responses:

**Request:**
```http
Accept: application/vnd.cvat+json
Content-Type: application/json
```

**Response:**
```http
Content-Type: application/vnd.cvat+json
```

The custom renderer `cvat.apps.engine.renderers.CVATAPIRenderer` handles serialization.

**Sources:** [cvat/settings/base.py:180-183]()

### Pagination

All list endpoints support pagination via `cvat.apps.engine.pagination.CustomPagination`.

**Query Parameters:**
- `page`: Page number (1-indexed).
- `page_size`: Number of results per page (default: 10).

**Sources:** [cvat/settings/base.py:198-199](), [cvat/schema.yml:114-125]()

### Filtering

CVAT provides a robust filtering system defined in `REST_FRAMEWORK['DEFAULT_FILTER_BACKENDS']`:

1.  **SimpleFilter**: Direct field equality filters via query parameters (e.g., `?owner=username`).
2.  **SearchFilter**: Full-text search across designated fields (e.g., `?search=object`).
3.  **OrderingFilter**: Sort results by specified fields (e.g., `?sort=created_date`).
4.  **JsonLogicFilter**: Advanced filtering using [JSON Logic](https://jsonlogic.com/) expressions.
5.  **OrganizationFilterBackend**: Scopes results to the active organization.

**Sources:** [cvat/settings/base.py:200-206](), [cvat/schema.yml:94-106]()

## Common API Patterns

### Background Job Pattern

Long-running operations (dataset export, task creation, annotation import) are handled asynchronously using **Redis Queue (RQ)**.

```mermaid
sequenceDiagram
    participant Client
    participant API as Django API
    participant RQ as Redis Queue
    participant Worker as RQ Worker
    
    Client->>API: POST /api/tasks/{id}/dataset/export
    API->>RQ: Enqueue job
    API-->>Client: 202 Accepted<br/>{rq_id: "abc123"}
    
    loop Poll Status
        Client->>API: GET /api/requests/{rq_id}
        API-->>Client: {status: "queued|started|finished|failed"}
    end
    
    Worker->>RQ: Fetch job
    Worker->>Worker: Process export
    Worker->>RQ: Update status
    
    Client->>API: GET /api/requests/{rq_id}
    API-->>Client: {status: "finished", result_url: "..."}
    
    Client->>API: GET {result_url}
    API-->>Client: Download file
```

**Sources:** [cvat/apps/engine/views.py:21-44](), [cvat/apps/engine/rq.py:106-107](), [CHANGELOG.md:28-32]()

### TUS Protocol for File Uploads

Large file uploads use the TUS resumable upload protocol, handled by `cvat.apps.engine.tus.TusFile`.

**Sources:** [cvat/apps/engine/views.py:147](), [cvat/apps/engine/view_utils.py:124]()

## API Versioning

CVAT uses **Accept Header Versioning**.

**Current Version:** `2.0` (default)
**Header:** `Accept: application/vnd.cvat+json; version=2.0`

**Sources:** [cvat/settings/base.py:194-197](), [cvat/__init__.py:7-9]()

## OpenAPI Schema

The complete API specification is available in OpenAPI 3.0.3 format.

**Schema Location:** [cvat/schema.yml:1-14]()
**Generation:** The schema is used by `cvat-sdk/gen/generate.sh` to produce the Python SDK and API documentation.

**Sources:** [cvat/schema.yml:1-5](), [cvat-sdk/gen/generate.sh:18-35]()

## Rate Limiting and Throttling

Throttling is configured via `rest_framework.throttling.AnonRateThrottle` and `ScopedRateThrottle`.

**Configuration:**
- `anon`: `100/minute`
- Scoped throttling is used for resource-intensive actions like annotation retrieval via `AnnotationGetThrottleMixin`.

**Sources:** [cvat/settings/base.py:210-216](), [cvat/apps/engine/views.py:174-185]()

---

**Related Pages:**
- **1.2 Core Data Model** - Understanding API resource relationships.
- **3.6 Authentication and Authorization** - Detailed authentication and OPA integration.
- **3.7 Background Jobs and Workers** - Async processing with RQ.
- **7.1 Python SDK** - Programmatic access using the generated client.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.ui](Dockerfile.ui)
- [cvat-core/src/annotations-collection.ts](cvat-core/src/annotations-collection.ts)
- [cvat-core/src/annotations.ts](cvat-core/src/annotations.ts)
- [cvat-core/src/api-implementation.ts](cvat-core/src/api-implementation.ts)
- [cvat-core/src/api.ts](cvat-core/src/api.ts)
- [cvat-core/src/enums.ts](cvat-core/src/enums.ts)
- [cvat-core/src/frames.ts](cvat-core/src/frames.ts)
- [cvat-core/src/index.ts](cvat-core/src/index.ts)
- [cvat-core/src/object-state.ts](cvat-core/src/object-state.ts)
- [cvat-core/src/server-proxy.ts](cvat-core/src/server-proxy.ts)
- [cvat-core/src/server-response-types.ts](cvat-core/src/server-response-types.ts)
- [cvat-core/src/session-implementation.ts](cvat-core/src/session-implementation.ts)
- [cvat-core/src/session.ts](cvat-core/src/session.ts)
- [cvat-ui/src/actions/annotation-actions.ts](cvat-ui/src/actions/annotation-actions.ts)
- [cvat-ui/src/actions/auth-actions.ts](cvat-ui/src/actions/auth-actions.ts)
- [cvat-ui/src/actions/plugins-actions.ts](cvat-ui/src/actions/plugins-actions.ts)
- [cvat-ui/src/components/cvat-app.tsx](cvat-ui/src/components/cvat-app.tsx)
- [cvat-ui/src/components/header/header.tsx](cvat-ui/src/components/header/header.tsx)
- [cvat-ui/src/components/login-page/login-page.tsx](cvat-ui/src/components/login-page/login-page.tsx)
- [cvat-ui/src/components/project-page/details.tsx](cvat-ui/src/components/project-page/details.tsx)
- [cvat-ui/src/components/project-page/styles.scss](cvat-ui/src/components/project-page/styles.scss)
- [cvat-ui/src/components/register-page/register-page.tsx](cvat-ui/src/components/register-page/register-page.tsx)
- [cvat-ui/src/components/reset-password-confirm-page/reset-password-confirm-page.tsx](cvat-ui/src/components/reset-password-confirm-page/reset-password-confirm-page.tsx)
- [cvat-ui/src/components/reset-password-page/reset-password-page.tsx](cvat-ui/src/components/reset-password-page/reset-password-page.tsx)
- [cvat-ui/src/components/task-page/details.tsx](cvat-ui/src/components/task-page/details.tsx)
- [cvat-ui/src/components/task-page/job-list.tsx](cvat-ui/src/components/task-page/job-list.tsx)
- [cvat-ui/src/components/task-page/styles.scss](cvat-ui/src/components/task-page/styles.scss)
- [cvat-ui/src/components/task-page/user-selector.tsx](cvat-ui/src/components/task-page/user-selector.tsx)
- [cvat-ui/src/components/tasks-page/styles.scss](cvat-ui/src/components/tasks-page/styles.scss)
- [cvat-ui/src/components/tasks-page/task-item.tsx](cvat-ui/src/components/tasks-page/task-item.tsx)
- [cvat-ui/src/cvat-core-wrapper.ts](cvat-ui/src/cvat-core-wrapper.ts)
- [cvat-ui/src/index.tsx](cvat-ui/src/index.tsx)
- [cvat-ui/src/reducers/annotation-reducer.ts](cvat-ui/src/reducers/annotation-reducer.ts)
- [cvat-ui/src/reducers/auth-reducer.ts](cvat-ui/src/reducers/auth-reducer.ts)
- [cvat-ui/src/reducers/index.ts](cvat-ui/src/reducers/index.ts)
- [cvat-ui/src/reducers/notifications-reducer.ts](cvat-ui/src/reducers/notifications-reducer.ts)
- [cvat-ui/src/reducers/plugins-reducer.ts](cvat-ui/src/reducers/plugins-reducer.ts)
- [cvat-ui/src/reducers/root-reducer.ts](cvat-ui/src/reducers/root-reducer.ts)
- [cvat-ui/src/utils/hooks.ts](cvat-ui/src/utils/hooks.ts)
- [cvat-ui/webpack.config.js](cvat-ui/webpack.config.js)

</details>



## Purpose and Scope

This document describes the frontend architecture of CVAT, including the multi-package structure, state management, component organization, canvas rendering system, and data flow patterns. It covers the React application (`cvat-ui`), core business logic (`cvat-core`), and rendering layers (`cvat-canvas`, `cvat-canvas3d`).

For details on specific subsystems, see the following child pages:
- [Application Structure](#2.1) — Detailed Redux state, routing, and component organization.
- [Canvas System](#2.2) — MVC architecture of 2D and 3D annotation engines.
- [Build and Deployment](#2.3) — Webpack build process and Docker/Nginx configuration.

---

## Architecture Overview

CVAT's frontend follows a **strict layered architecture** where UI components interact with business logic through Redux state management, which in turn communicates with the backend via the `cvat-core` library. This separation ensures clean boundaries and testability.

```mermaid
graph TB
    subgraph "Presentation Layer (cvat-ui)"
        [ReactComponents] -->|dispatch actions| [ReduxStore]
        [ReduxStore] -->|select state| [ReactComponents]
    end
    
    subgraph "Business Logic Layer (cvat-core)"
        [CVATCore] --> [AnnotationsManager]
        [CVATCore] --> [FrameProvider]
    end
    
    subgraph "Rendering Layer"
        [Canvas2D]
        [Canvas3D]
    end
    
    subgraph "Data Layer"
        [CVATData]
        [ServerProxy]
    end
    
    [ReduxStore] -->|call methods| [CVATCore]
    [ReactComponents] --> [Canvas2D]
    [ReactComponents] --> [Canvas3D]
    [FrameProvider] --> [CVATData]
    [CVATCore] --> [ServerProxy]
    
    [ReactComponents] --- [cvat-ui/src/components/cvat-app.tsx]
    [ReduxStore] --- [cvat-ui/src/reducers/index.ts]
    [CVATCore] --- [cvat-core/src/api-implementation.ts]
    [ServerProxy] --- [cvat-core/src/server-proxy.ts]
```

Sources: [cvat-ui/src/components/cvat-app.tsx:6-90](), [cvat-ui/src/reducers/index.ts:1-17]()

---

## Multi-Package Structure

CVAT is managed as a **Yarn workspace** with five interdependent packages. Each package has a specific responsibility and dependency hierarchy defined in `Dockerfile.ui` [Dockerfile.ui:12-16]().

| Package | Location | Purpose |
|---------|----------|---------|
| **cvat-ui** | `cvat-ui/` | React application, Redux state, and UI components. |
| **cvat-core** | `cvat-core/` | Business logic, API client, and session management. |
| **cvat-canvas** | `cvat-canvas/` | 2D annotation canvas (Fabric.js based). |
| **cvat-canvas3d** | `cvat-canvas3d/` | 3D point cloud annotation canvas. |
| **cvat-data** | `cvat-data/` | Frame decoding and chunk management. |

Sources: [Dockerfile.ui:12-16](), [cvat-ui/webpack.config.js:104-115]()

---

## cvat-core: Business Logic Layer

The `cvat-core` package provides a unified API for interacting with the CVAT backend. It abstracts away HTTP communication via `server-proxy.ts` [cvat-core/src/server-proxy.ts:72-112]() and manages client-side sessions.

### Core Entities
- **Session**: Base class for `Task` and `Job`, managing annotations and frames [cvat-core/src/session.ts:33-192]().
- **ObjectState**: Represents the state of an annotation object at a specific frame [cvat-core/src/cvat-core-wrapper.ts:86]().
- **FramesMetaData**: Manages metadata for video/image sequences, including deleted frames and chunks [cvat-core/src/frames.ts:107-130]().

For details on core integration, see [Application Structure](#2.1).

Sources: [cvat-core/src/session.ts:33-192](), [cvat-core/src/frames.ts:107-130](), [cvat-core/src/server-proxy.ts:7-26]()

---

## State Management

CVAT uses **Redux** for global state management. The `CombinedState` [cvat-ui/src/reducers/index.ts:280-300]() interface defines the structure of the application state.

### Key State Slices
- **Auth**: User authentication status and API tokens [cvat-ui/src/reducers/index.ts:52-63]().
- **Annotation**: The most complex slice, managing the current `Job` instance, `Canvas` state, and annotation `history` [cvat-ui/src/reducers/annotation-reducer.ts:68-193]().
- **Tasks/Projects/Jobs**: Lists and query parameters for resource management [cvat-ui/src/reducers/index.ts:98-182]().
- **Notifications**: Centralized error and message handling [cvat-ui/src/reducers/notifications-reducer.ts:57-216]().

```mermaid
graph TD
    [CombinedState] --> [AuthState]
    [CombinedState] --> [AnnotationState]
    [CombinedState] --> [TasksState]
    [CombinedState] --> [NotificationsState]
    
    [AnnotationState] --> [JobInstance]
    [AnnotationState] --> [CanvasInstance]
    [AnnotationState] --> [PlayerState]
    
    [JobInstance] --- [cvat-core/src/session.ts]
    [CanvasInstance] --- [cvat-canvas-wrapper]
```

Sources: [cvat-ui/src/reducers/index.ts:280-300](), [cvat-ui/src/reducers/annotation-reducer.ts:68-193](), [cvat-ui/src/actions/annotation-actions.ts:85-172]()

---

## Component Organization and Routing

The `CVATApplication` component [cvat-ui/src/components/cvat-app.tsx:143]() acts as the root, managing high-level routing via `react-router`.

### Major Routes
- `/tasks`: `TasksPageContainer` [cvat-ui/src/components/cvat-app.tsx:38]()
- `/projects`: `ProjectsPageComponent` [cvat-ui/src/components/cvat-app.tsx:42]()
- `/tasks/:tid/jobs/:jid`: `AnnotationPageContainer` [cvat-ui/src/components/cvat-app.tsx:64]()
- `/models`: `ModelsPageComponent` [cvat-ui/src/components/cvat-app.tsx:36]()

For details on the component tree, see [Application Structure](#2.1).

Sources: [cvat-ui/src/components/cvat-app.tsx:18-91]()

---

## Canvas and Rendering

The annotation interface relies on specialized canvas packages. Both 2D and 3D canvases use an MVC pattern to handle complex interactions like drawing, editing, and AI-assisted annotation.

- **cvat-canvas**: Handles 2D shapes (rectangles, polygons, masks) using Fabric.js.
- **cvat-canvas3d**: Handles point cloud visualization and cuboid placement.

For details on the rendering pipeline and interaction handlers, see [Canvas System](#2.2).

Sources: [cvat-ui/src/reducers/annotation-reducer.ts:72-91](), [cvat-ui/src/actions/annotation-actions.ts:9-17]()

---

## Build and Deployment

CVAT uses **Webpack** for bundling and **Yarn** for dependency management. The build process is containerized using a multi-stage `Dockerfile.ui` [Dockerfile.ui:1-40]().

- **Webpack**: Configured to handle TypeScript, SCSS, and a dynamic plugin system [cvat-ui/webpack.config.js:46-66]().
- **Nginx**: Serves the static assets and provides a reverse proxy for the API [Dockerfile.ui:35-40]().

For details on build configurations and environment variables, see [Build and Deployment](#2.3).

Sources: [cvat-ui/webpack.config.js:13-66](), [Dockerfile.ui:1-40]()

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-core/src/common.ts](cvat-core/src/common.ts)
- [cvat-core/src/organization.ts](cvat-core/src/organization.ts)
- [cvat-core/src/request.ts](cvat-core/src/request.ts)
- [cvat-core/src/requests-manager.ts](cvat-core/src/requests-manager.ts)
- [cvat-ui/src/actions/auth-actions.ts](cvat-ui/src/actions/auth-actions.ts)
- [cvat-ui/src/actions/export-actions.ts](cvat-ui/src/actions/export-actions.ts)
- [cvat-ui/src/actions/jobs-actions.ts](cvat-ui/src/actions/jobs-actions.ts)
- [cvat-ui/src/actions/projects-actions.ts](cvat-ui/src/actions/projects-actions.ts)
- [cvat-ui/src/actions/tasks-actions.ts](cvat-ui/src/actions/tasks-actions.ts)
- [cvat-ui/src/components/cloud-storages-page/cloud-storage-item.tsx](cvat-ui/src/components/cloud-storages-page/cloud-storage-item.tsx)
- [cvat-ui/src/components/common/preview.tsx](cvat-ui/src/components/common/preview.tsx)
- [cvat-ui/src/components/create-cloud-storage-page/cloud-storage-form.tsx](cvat-ui/src/components/create-cloud-storage-page/cloud-storage-form.tsx)
- [cvat-ui/src/components/create-cloud-storage-page/manifests-manager.tsx](cvat-ui/src/components/create-cloud-storage-page/manifests-manager.tsx)
- [cvat-ui/src/components/create-cloud-storage-page/styles.scss](cvat-ui/src/components/create-cloud-storage-page/styles.scss)
- [cvat-ui/src/components/create-job-page/create-job-page.tsx](cvat-ui/src/components/create-job-page/create-job-page.tsx)
- [cvat-ui/src/components/create-job-page/job-form.tsx](cvat-ui/src/components/create-job-page/job-form.tsx)
- [cvat-ui/src/components/create-task-page/advanced-configuration-form.tsx](cvat-ui/src/components/create-task-page/advanced-configuration-form.tsx)
- [cvat-ui/src/components/create-task-page/basic-configuration-form.tsx](cvat-ui/src/components/create-task-page/basic-configuration-form.tsx)
- [cvat-ui/src/components/create-task-page/create-task-content.tsx](cvat-ui/src/components/create-task-page/create-task-content.tsx)
- [cvat-ui/src/components/create-task-page/create-task-page.tsx](cvat-ui/src/components/create-task-page/create-task-page.tsx)
- [cvat-ui/src/components/cvat-app.tsx](cvat-ui/src/components/cvat-app.tsx)
- [cvat-ui/src/components/export-backup/export-backup-modal.tsx](cvat-ui/src/components/export-backup/export-backup-modal.tsx)
- [cvat-ui/src/components/export-dataset/export-dataset-modal.tsx](cvat-ui/src/components/export-dataset/export-dataset-modal.tsx)
- [cvat-ui/src/components/file-manager/cloud-storages-tab.tsx](cvat-ui/src/components/file-manager/cloud-storages-tab.tsx)
- [cvat-ui/src/components/file-manager/file-manager.tsx](cvat-ui/src/components/file-manager/file-manager.tsx)
- [cvat-ui/src/components/file-manager/remote-browser.tsx](cvat-ui/src/components/file-manager/remote-browser.tsx)
- [cvat-ui/src/components/file-manager/styles.scss](cvat-ui/src/components/file-manager/styles.scss)
- [cvat-ui/src/components/header/header.tsx](cvat-ui/src/components/header/header.tsx)
- [cvat-ui/src/components/import-dataset/import-dataset-modal.tsx](cvat-ui/src/components/import-dataset/import-dataset-modal.tsx)
- [cvat-ui/src/components/job-item/job-item.tsx](cvat-ui/src/components/job-item/job-item.tsx)
- [cvat-ui/src/components/job-item/styles.scss](cvat-ui/src/components/job-item/styles.scss)
- [cvat-ui/src/components/jobs-page/job-card.tsx](cvat-ui/src/components/jobs-page/job-card.tsx)
- [cvat-ui/src/components/jobs-page/jobs-content.tsx](cvat-ui/src/components/jobs-page/jobs-content.tsx)
- [cvat-ui/src/components/jobs-page/jobs-page.tsx](cvat-ui/src/components/jobs-page/jobs-page.tsx)
- [cvat-ui/src/components/jobs-page/styles.scss](cvat-ui/src/components/jobs-page/styles.scss)
- [cvat-ui/src/components/login-page/login-page.tsx](cvat-ui/src/components/login-page/login-page.tsx)
- [cvat-ui/src/components/models-page/actions-menu.tsx](cvat-ui/src/components/models-page/actions-menu.tsx)
- [cvat-ui/src/components/models-page/deployed-model-item.tsx](cvat-ui/src/components/models-page/deployed-model-item.tsx)
- [cvat-ui/src/components/organization-page/member-item.tsx](cvat-ui/src/components/organization-page/member-item.tsx)
- [cvat-ui/src/components/organization-page/styles.scss](cvat-ui/src/components/organization-page/styles.scss)
- [cvat-ui/src/components/organization-page/top-bar.tsx](cvat-ui/src/components/organization-page/top-bar.tsx)
- [cvat-ui/src/components/project-page/project-page.tsx](cvat-ui/src/components/project-page/project-page.tsx)
- [cvat-ui/src/components/project-page/top-bar.tsx](cvat-ui/src/components/project-page/top-bar.tsx)
- [cvat-ui/src/components/projects-page/project-item.tsx](cvat-ui/src/components/projects-page/project-item.tsx)
- [cvat-ui/src/components/projects-page/project-list.tsx](cvat-ui/src/components/projects-page/project-list.tsx)
- [cvat-ui/src/components/projects-page/projects-page.tsx](cvat-ui/src/components/projects-page/projects-page.tsx)
- [cvat-ui/src/components/projects-page/styles.scss](cvat-ui/src/components/projects-page/styles.scss)
- [cvat-ui/src/components/projects-page/top-bar.tsx](cvat-ui/src/components/projects-page/top-bar.tsx)
- [cvat-ui/src/components/register-page/register-page.tsx](cvat-ui/src/components/register-page/register-page.tsx)
- [cvat-ui/src/components/requests-page/actions-menu.tsx](cvat-ui/src/components/requests-page/actions-menu.tsx)
- [cvat-ui/src/components/requests-page/request-card.tsx](cvat-ui/src/components/requests-page/request-card.tsx)
- [cvat-ui/src/components/requests-page/request-status.tsx](cvat-ui/src/components/requests-page/request-status.tsx)
- [cvat-ui/src/components/requests-page/requests-list.tsx](cvat-ui/src/components/requests-page/requests-list.tsx)
- [cvat-ui/src/components/reset-password-confirm-page/reset-password-confirm-page.tsx](cvat-ui/src/components/reset-password-confirm-page/reset-password-confirm-page.tsx)
- [cvat-ui/src/components/reset-password-page/reset-password-page.tsx](cvat-ui/src/components/reset-password-page/reset-password-page.tsx)
- [cvat-ui/src/components/task-page/task-page.tsx](cvat-ui/src/components/task-page/task-page.tsx)
- [cvat-ui/src/components/task-page/top-bar.tsx](cvat-ui/src/components/task-page/top-bar.tsx)
- [cvat-ui/src/components/tasks-page/tasks-page.tsx](cvat-ui/src/components/tasks-page/tasks-page.tsx)
- [cvat-ui/src/components/tasks-page/top-bar.tsx](cvat-ui/src/components/tasks-page/top-bar.tsx)
- [cvat-ui/src/components/webhooks-page/actions-menu.tsx](cvat-ui/src/components/webhooks-page/actions-menu.tsx)
- [cvat-ui/src/components/webhooks-page/webhook-item.tsx](cvat-ui/src/components/webhooks-page/webhook-item.tsx)
- [cvat-ui/src/config.tsx](cvat-ui/src/config.tsx)
- [cvat-ui/src/containers/create-task-page/create-task-page.tsx](cvat-ui/src/containers/create-task-page/create-task-page.tsx)
- [cvat-ui/src/containers/tasks-page/task-item.tsx](cvat-ui/src/containers/tasks-page/task-item.tsx)
- [cvat-ui/src/containers/tasks-page/tasks-page.tsx](cvat-ui/src/containers/tasks-page/tasks-page.tsx)
- [cvat-ui/src/index.tsx](cvat-ui/src/index.tsx)
- [cvat-ui/src/reducers/auth-reducer.ts](cvat-ui/src/reducers/auth-reducer.ts)
- [cvat-ui/src/reducers/jobs-reducer.ts](cvat-ui/src/reducers/jobs-reducer.ts)
- [cvat-ui/src/reducers/notifications-reducer.ts](cvat-ui/src/reducers/notifications-reducer.ts)
- [cvat-ui/src/reducers/projects-reducer.ts](cvat-ui/src/reducers/projects-reducer.ts)
- [cvat-ui/src/reducers/requests-reducer.ts](cvat-ui/src/reducers/requests-reducer.ts)
- [cvat-ui/src/reducers/root-reducer.ts](cvat-ui/src/reducers/root-reducer.ts)
- [cvat-ui/src/reducers/tasks-reducer.ts](cvat-ui/src/reducers/tasks-reducer.ts)
- [cvat-ui/src/utils/preview-queue.ts](cvat-ui/src/utils/preview-queue.ts)
- [cvat/apps/redis_handler/tests/test_views.py](cvat/apps/redis_handler/tests/test_views.py)

</details>



## Purpose and Scope

This document details the frontend React application structure of CVAT, focusing on Redux state management, action creators, reducers, and integration with the `cvat-core` business logic layer. It also covers routing, notifications, authentication workflows, the plugin system, and key page-level components, including Tasks, Projects, Jobs, and Organizations.

For complementary information on the annotation canvas system and interaction patterns, refer to the separate [Canvas System](#2.2) documentation. Build and deployment details are described in [Build and Deployment](#2.3).

---

## High-Level Architecture

The CVAT frontend employs a layered architecture to separate concerns:

Title: Frontend Layered Architecture
```mermaid
graph TB
    subgraph "Presentation Layer"
        Components["React Components<br/>(cvat-app.tsx, header.tsx)"]
    end
    
    subgraph "State Management Layer"
        Store["Redux Store<br/>(CombinedState)"]
        Actions["Action Creators<br/>(tasks-actions.ts, auth-actions.ts)"]
        Reducers["Reducers<br/>(tasks-reducer.ts, auth-reducer.ts)"]
    end
    
    subgraph "Business Logic Layer"
        CoreWrapper["cvat-core-wrapper"]
        CoreAPI["cvat-core API<br/>(api.ts)"]
        Models["Domain Models<br/>(Job, Task, Project)"]
    end
    
    subgraph "Communication Layer"
        ServerProxy["server-proxy.ts"]
        HTTP["HTTP/REST API"]
    end
    
    Components -->|dispatch| Actions
    Components -->|useSelector| Store
    Actions -->|dispatch| Reducers
    Reducers -->|update| Store
    Actions -->|call| CoreAPI
    CoreAPI -->|uses| Models
    Models -->|uses| ServerProxy
    ServerProxy -->|requests| HTTP
```

The "Presentation Layer" is composed of React components that render UI and receive state via the Redux store. The "State Management Layer" manages application state, async operations, and side effects through action creators, thunks, and reducers. The "Business Logic Layer" leverages `cvat-core` to encapsulate domain logic and data models for annotation jobs, tasks, projects, and annotations. Communication with the backend is abstracted through `server-proxy.ts`.

**Sources**: [cvat-ui/src/components/cvat-app.tsx:6-92](), [cvat-ui/src/index.tsx:45-47](), [cvat-ui/src/actions/tasks-actions.ts:1-36](), [cvat-core/src/common.ts:1-50]()

---

## Application Entry Point

The application root is initialized in `cvat-ui/src/index.tsx`, which sets up the Redux provider and React Router. The core logic resides in `CVATApplication` defined in `cvat-app.tsx`.

Title: Application Initialization Flow
```mermaid
sequenceDiagram
    participant App as "CVATApplication"
    participant Core as "cvat-core"
    participant Redux as "Redux Store"
    participant Server as "Backend API"
    
    App->>Server: "healthCheck()"
    Server-->>App: "Status OK"
    App->>Redux: "verifyAuthenticated()"
    Redux->>Core: "server.authenticated()"
    Core->>Server: "GET /api/users/self"
    Server-->>Core: "User data"
    Core-->>Redux: "User object"
    Redux-->>App: "User initialized"
    App->>Redux: "loadFormats()"
    App->>Redux: "initPlugins()"
    App->>Redux: "loadOrganization()"
    App-->>App: "Render application"
```

### Core Responsibilities of `CVATApplication`:
| Responsibility | Implementation Detail |
|----------------|----------------------|
| **Health Check** | Validates backend connectivity on mount using `HEALTH_CHECK_RETRIES` and `HEALTH_CHECK_PERIOD` [cvat-ui/src/components/cvat-app.tsx:159-175](). |
| **Authentication** | Calls `verifyAuthenticated()` to check session status [cvat-ui/src/components/cvat-app.tsx:96](). |
| **Plugin Loading** | Triggers `initPlugins()` to load registered frontend extensions [cvat-ui/src/components/cvat-app.tsx:98](). |
| **Route Configuration** | Defines main React Router `<Switch>` for all top-level pages [cvat-ui/src/components/cvat-app.tsx:477-650](). |

**Sources**: [cvat-ui/src/index.tsx:164-174](), [cvat-ui/src/components/cvat-app.tsx:155-220](), [cvat-ui/src/config.tsx:93-95]()

---

## State Management

### Redux State Shape
The global state `CombinedState` aggregates slices from various reducers.

| State Slice | Description | Key File |
|-------------|-------------|----------|
| `auth` | User identity, login status, and API tokens. | [cvat-ui/src/reducers/auth-reducer.ts]() |
| `tasks` | List of tasks, query parameters, and task-specific activities (deletes/updates). | [cvat-ui/src/reducers/tasks-reducer.ts]() |
| `projects` | Project management state and metadata. | [cvat-ui/src/reducers/projects-reducer.ts]() |
| `jobs` | Job listings and specific job instance activities. | [cvat-ui/src/components/jobs-page/jobs-page.tsx]() |
| `notifications` | Global error and message tracking for UI alerts. | [cvat-ui/src/reducers/notifications-reducer.ts]() |

### Action Creators and Thunks
CVAT uses `redux-thunk` for asynchronous operations. For example, `getTasksAsync` handles the lifecycle of fetching tasks from the server.

Title: Task Fetching Data Flow
```mermaid
graph LR
    UI["TaskPageComponent"] -->|dispatch| AsyncAction["getTasksAsync()"]
    AsyncAction -->|call| Core["cvat.tasks.get()"]
    Core -->|request| API["/api/tasks"]
    API -->|response| Core
    Core -->|success| SuccessAction["getTasksSuccess()"]
    SuccessAction -->|update| Reducer["tasks-reducer.ts"]
    Reducer -->|new state| Store["Redux Store"]
```

**Sources**: [cvat-ui/src/actions/tasks-actions.ts:72-101](), [cvat-ui/src/reducers/tasks-reducer.ts:16-41](), [cvat-ui/src/reducers/notifications-reducer.ts:57-216]()

---

## Page-Level Components

### Tasks and Jobs
The frontend organizes annotation work into Projects, Tasks, and Jobs.

- **Task Page**: `TaskPageComponent` displays task details, metadata, and a list of associated jobs (`JobListComponent`) [cvat-ui/src/components/task-page/task-page.tsx:33-162]().
- **Job Item**: `JobItem` represents a single unit of work, showing its stage (e.g., `validation`, `annotation`) and state (e.g., `completed`, `in progress`) [cvat-ui/src/components/job-item/job-item.tsx:109-250]().
- **Creation Flow**: `CreateTaskContent` manages the complex multi-step form for task creation, including file uploads via `FileManagerComponent` and advanced configuration like `sortingMethod` or `storageLocation` [cvat-ui/src/components/create-task-page/create-task-content.tsx:167-250]().

### Cloud Storage
The `CreateCloudStorageForm` enables integration with external providers (AWS S3, Azure Blob, Google Cloud Storage). It handles credentials such as `account_name`, `SAS_token`, or `key_file` [cvat-ui/src/components/create-cloud-storage-page/cloud-storage-form.tsx:59-151]().

**Sources**: [cvat-ui/src/components/task-page/task-page.tsx:21-28](), [cvat-ui/src/components/job-item/job-item.tsx:23-32](), [cvat-ui/src/components/create-task-page/advanced-configuration-form.tsx:30-55]()

---

## Notifications and Error Handling

The `notifications-reducer.ts` tracks errors across all application domains (auth, tasks, projects, cloud storages, etc.).

- **Error Logging**: The `shouldLog` function filters common client-side errors (401, 403, 404) to avoid noise in server logs while still displaying them in the UI [cvat-ui/src/reducers/notifications-reducer.ts:37-55]().
- **UI Integration**: Errors in the Redux state are watched by the `CVATApplication` component, which triggers Ant Design `notification.error()` calls [cvat-ui/src/components/cvat-app.tsx:420-450]().

**Sources**: [cvat-ui/src/reducers/notifications-reducer.ts:58-216](), [cvat-ui/src/components/cvat-app.tsx:12-16]()

---

## Plugin System

CVAT includes a plugin system to extend core functionality. The initialization happens in `cvat-app.tsx` via `initPlugins()`, which populates the `plugins` slice of the Redux state. Components can then conditionally render or modify behavior based on the `list` of active plugins (e.g., `ANALYTICS`) [cvat-ui/src/components/header/header.tsx:98-123]().

**Sources**: [cvat-ui/src/components/cvat-app.tsx:98](), [cvat-ui/src/index.tsx:145](), [cvat-ui/src/components/header/header.tsx:207-215]()

---

# Page: Canvas System

# Canvas System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-canvas/README.md](cvat-canvas/README.md)
- [cvat-canvas/package.json](cvat-canvas/package.json)
- [cvat-canvas/src/scss/canvas.scss](cvat-canvas/src/scss/canvas.scss)
- [cvat-canvas/src/typescript/canvas.ts](cvat-canvas/src/typescript/canvas.ts)
- [cvat-canvas/src/typescript/canvasModel.ts](cvat-canvas/src/typescript/canvasModel.ts)
- [cvat-canvas/src/typescript/canvasView.ts](cvat-canvas/src/typescript/canvasView.ts)
- [cvat-canvas/src/typescript/drawHandler.ts](cvat-canvas/src/typescript/drawHandler.ts)
- [cvat-canvas/src/typescript/editHandler.ts](cvat-canvas/src/typescript/editHandler.ts)
- [cvat-canvas/src/typescript/masksHandler.ts](cvat-canvas/src/typescript/masksHandler.ts)
- [cvat-canvas/src/typescript/shared.ts](cvat-canvas/src/typescript/shared.ts)
- [cvat-canvas/src/typescript/svg.patch.ts](cvat-canvas/src/typescript/svg.patch.ts)
- [cvat-canvas/tsconfig.json](cvat-canvas/tsconfig.json)
- [cvat-canvas3d/README.md](cvat-canvas3d/README.md)
- [cvat-canvas3d/package.json](cvat-canvas3d/package.json)
- [cvat-canvas3d/src/typescript/canvas3d.ts](cvat-canvas3d/src/typescript/canvas3d.ts)
- [cvat-canvas3d/src/typescript/canvas3dController.ts](cvat-canvas3d/src/typescript/canvas3dController.ts)
- [cvat-canvas3d/src/typescript/canvas3dModel.ts](cvat-canvas3d/src/typescript/canvas3dModel.ts)
- [cvat-canvas3d/src/typescript/canvas3dView.ts](cvat-canvas3d/src/typescript/canvas3dView.ts)
- [cvat-canvas3d/src/typescript/consts.ts](cvat-canvas3d/src/typescript/consts.ts)
- [cvat-canvas3d/src/typescript/controlPointTexture.ts](cvat-canvas3d/src/typescript/controlPointTexture.ts)
- [cvat-canvas3d/src/typescript/cuboid.ts](cvat-canvas3d/src/typescript/cuboid.ts)
- [cvat-canvas3d/src/typescript/utils.ts](cvat-canvas3d/src/typescript/utils.ts)
- [cvat-core/src/annotations-actions/base-action.ts](cvat-core/src/annotations-actions/base-action.ts)
- [cvat-core/src/annotations-actions/base-collection-action.ts](cvat-core/src/annotations-actions/base-collection-action.ts)
- [cvat-core/src/annotations-actions/base-shapes-action.ts](cvat-core/src/annotations-actions/base-shapes-action.ts)
- [cvat-ui/src/actions/settings-actions.ts](cvat-ui/src/actions/settings-actions.ts)
- [cvat-ui/src/components/annotation-page/annotation-page.tsx](cvat-ui/src/components/annotation-page/annotation-page.tsx)
- [cvat-ui/src/components/annotation-page/annotations-actions/annotations-actions-modal.tsx](cvat-ui/src/components/annotation-page/annotations-actions/annotations-actions-modal.tsx)
- [cvat-ui/src/components/annotation-page/canvas/views/canvas2d/canvas-wrapper.tsx](cvat-ui/src/components/annotation-page/canvas/views/canvas2d/canvas-wrapper.tsx)
- [cvat-ui/src/components/annotation-page/canvas/views/canvas3d/canvas-wrapper3D.tsx](cvat-ui/src/components/annotation-page/canvas/views/canvas3d/canvas-wrapper3D.tsx)
- [cvat-ui/src/components/annotation-page/review/conflict-label.tsx](cvat-ui/src/components/annotation-page/review/conflict-label.tsx)
- [cvat-ui/src/components/annotation-page/review/create-issue-dialog.tsx](cvat-ui/src/components/annotation-page/review/create-issue-dialog.tsx)
- [cvat-ui/src/components/annotation-page/review/hidden-issue-label.tsx](cvat-ui/src/components/annotation-page/review/hidden-issue-label.tsx)
- [cvat-ui/src/components/annotation-page/review/issue-dialog.tsx](cvat-ui/src/components/annotation-page/review/issue-dialog.tsx)
- [cvat-ui/src/components/annotation-page/review/styles.scss](cvat-ui/src/components/annotation-page/review/styles.scss)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/controls-side-bar.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/controls-side-bar.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/cursor-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/cursor-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-cuboid-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-cuboid-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-points-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-points-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-polygon-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-polygon-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-polyline-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-polyline-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-rectangle-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-rectangle-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-shape-popover.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/draw-shape-popover.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/fit-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/fit-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/group-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/group-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/merge-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/merge-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/move-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/move-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/resize-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/resize-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/rotate-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/rotate-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/setup-tag-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/setup-tag-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/setup-tag-popover.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/setup-tag-popover.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/split-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/split-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/issues-list.tsx](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/issues-list.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/object-item-basics.tsx](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/object-item-basics.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/object-item-menu.tsx](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/object-item-menu.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/object-item.tsx](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/object-item.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/objects-list-header.tsx](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/objects-list-header.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/objects-side-bar.tsx](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/objects-side-bar.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/styles.scss](cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/styles.scss)
- [cvat-ui/src/components/annotation-page/standard3D-workspace/controls-side-bar/controls-side-bar.tsx](cvat-ui/src/components/annotation-page/standard3D-workspace/controls-side-bar/controls-side-bar.tsx)
- [cvat-ui/src/components/annotation-page/styles.scss](cvat-ui/src/components/annotation-page/styles.scss)
- [cvat-ui/src/components/annotation-page/top-bar/left-group.tsx](cvat-ui/src/components/annotation-page/top-bar/left-group.tsx)
- [cvat-ui/src/components/annotation-page/top-bar/player-navigation.tsx](cvat-ui/src/components/annotation-page/top-bar/player-navigation.tsx)
- [cvat-ui/src/components/annotation-page/top-bar/top-bar.tsx](cvat-ui/src/components/annotation-page/top-bar/top-bar.tsx)
- [cvat-ui/src/components/header/settings-modal/player-settings.tsx](cvat-ui/src/components/header/settings-modal/player-settings.tsx)
- [cvat-ui/src/components/header/settings-modal/styles.scss](cvat-ui/src/components/header/settings-modal/styles.scss)
- [cvat-ui/src/components/header/settings-modal/workspace-settings.tsx](cvat-ui/src/components/header/settings-modal/workspace-settings.tsx)
- [cvat-ui/src/containers/annotation-page/annotation-page.tsx](cvat-ui/src/containers/annotation-page/annotation-page.tsx)
- [cvat-ui/src/containers/annotation-page/standard-workspace/controls-side-bar/controls-side-bar.tsx](cvat-ui/src/containers/annotation-page/standard-workspace/controls-side-bar/controls-side-bar.tsx)
- [cvat-ui/src/containers/annotation-page/standard-workspace/controls-side-bar/draw-shape-popover.tsx](cvat-ui/src/containers/annotation-page/standard-workspace/controls-side-bar/draw-shape-popover.tsx)
- [cvat-ui/src/containers/annotation-page/standard-workspace/controls-side-bar/setup-tag-popover.tsx](cvat-ui/src/containers/annotation-page/standard-workspace/controls-side-bar/setup-tag-popover.tsx)
- [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/object-item.tsx](cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/object-item.tsx)
- [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx](cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx)
- [cvat-ui/src/containers/annotation-page/top-bar/top-bar.tsx](cvat-ui/src/containers/annotation-page/top-bar/top-bar.tsx)
- [cvat-ui/src/containers/header/settings-modal/player-settings.tsx](cvat-ui/src/containers/header/settings-modal/player-settings.tsx)
- [cvat-ui/src/containers/header/settings-modal/workspace-settings.tsx](cvat-ui/src/containers/header/settings-modal/workspace-settings.tsx)
- [cvat-ui/src/cvat-canvas-wrapper.ts](cvat-ui/src/cvat-canvas-wrapper.ts)
- [cvat-ui/src/cvat-canvas3d-wrapper.ts](cvat-ui/src/cvat-canvas3d-wrapper.ts)
- [cvat-ui/src/reducers/settings-reducer.ts](cvat-ui/src/reducers/settings-reducer.ts)
- [cvat-ui/src/reducers/shortcuts-reducer.ts](cvat-ui/src/reducers/shortcuts-reducer.ts)
- [cvat-ui/src/utils/is-able-to-change-frame.ts](cvat-ui/src/utils/is-able-to-change-frame.ts)

</details>



## Purpose and Scope

The Canvas System is responsible for rendering, displaying, and managing user interactions with annotations on image frames within CVAT. It provides both 2D and 3D canvases where users can view, create, edit, and manipulate annotation objects. This document details the architecture, core components, interaction handlers, and drawing tools of the canvas system, covering:

- **2D canvas system** (`cvat-canvas`)
- **3D canvas system** (`cvat-canvas3d`)
- Annotation objects and their rendering
- Workspaces and integration with React frontend
- Objects sidebar for annotation object management

---

## Architecture Overview

The Canvas System adopts a **Model-View-Controller (MVC)** architecture, with additional specialized handlers to encapsulate distinct user interactions and drawing modes.

### Canvas MVC Architecture

```mermaid
graph TB
    subgraph "Canvas MVC Architecture"
        Model["CanvasModelImpl<br/>(canvasModel.ts)"]
        View["CanvasViewImpl<br/>(canvasView.ts)"]
        Controller["CanvasControllerImpl<br/>(canvasController.ts)"]
        Master["Master/Listener Pattern<br/>(master.ts)"]
    end
    
    Model -->|"notify"| Master
    Master -->|"update"| View
    View -->|"events"| Controller
    Controller -->|"modify"| Model
```

- **Model** contains the core canvas state and business logic [cvat-canvas/src/typescript/canvasModel.ts:252-277]().
- **View** renders the graphical elements using SVG.js and HTML5 Canvas APIs [cvat-canvas/src/typescript/canvasView.ts:55-102]().
- **Controller** processes user inputs and updates Model and View accordingly [cvat-canvas/src/typescript/canvasView.ts:69-69]().
- **Master** pattern manages communication through event listeners [cvat-canvas/src/typescript/master.ts:1-20]().

### Specialized Handlers

Handlers implement specific behaviors for modes and editing, extending View and Controller capabilities:

```mermaid
graph LR
    HandlerInterface["Handler Interface"]
    subgraph "Drawing Handlers"
        DrawHandler["DrawHandler"]
        MasksHandler["MasksHandler"]
    end
    subgraph "Editing Handlers"
        EditHandler["EditHandler"]
    end
    subgraph "Selection Handlers"
        MergeHandler["MergeHandler"]
        SplitHandler["SplitHandler"]
        GroupHandler["GroupHandler"]
        SliceHandler["SliceHandler"]
        ObjectSelector["ObjectSelector"]
    end
    subgraph "Interaction Handlers"
        InteractionHandler["InteractionHandler"]
        AutoborderHandler["AutoborderHandler"]
    end
    ZoomHandler["ZoomHandler"]
    RegionSelector["RegionSelector"]

    View -->|uses| DrawHandler
    View -->|uses| EditHandler
    View -->|uses| MergeHandler
    View -->|uses| SplitHandler
    View -->|uses| GroupHandler
    View -->|uses| SliceHandler
    View -->|uses| InteractionHandler
    View -->|uses| AutoborderHandler
    View -->|uses| ZoomHandler
    View -->|uses| RegionSelector
```

**Sources:**  
- [cvat-canvas/src/typescript/canvasModel.ts:252-277]()  
- [cvat-canvas/src/typescript/canvasView.ts:78-89]()  
- [cvat-canvas/src/typescript/drawHandler.ts:37-42]()  
- [cvat-canvas/src/typescript/canvasView.ts:15-28]()  

---

## Core Components

### Canvas Model (`CanvasModelImpl`)

The model maintains the canvas data and state. It stores:

| Property | Type | Description |
| -------- | ---- | ----------- |
| `image` | `Image \| null` | Current frame's image bitmap and size [cvat-canvas/src/typescript/canvasModel.ts:255-255]() |
| `objects` | `any[]` | Annotation objects (states) [cvat-canvas/src/typescript/canvasModel.ts:257-257]() |
| `drawData`, `editData`, `interactionData` | Various | Mode-specific interaction data [cvat-canvas/src/typescript/canvasModel.ts:263-265]() |
| `geometry` | `Geometry` | Canvas zoom, offset, rotation [cvat-canvas/src/typescript/canvasModel.ts:273-273]() |
| `configuration` | `Configuration` | Visual and interaction settings [cvat-canvas/src/typescript/canvasModel.ts:271-271]() |
| `mode` | `Mode` | Current operational mode [cvat-canvas/src/typescript/canvasModel.ts:274-274]() |

It exposes operations to zoom, pan, update objects, and track user interaction state.

---

### Canvas View (`CanvasViewImpl`)

Responsible for rendering the annotation shapes and interface elements primarily using SVG in the DOM. The view manages:

- SVG groups for **shapes**, **text labels**, **selection handles**, and **grid** [cvat-canvas/src/typescript/canvasView.ts:56-68]()
- HTML5 canvas layers for **background image**, **bitmap overlays**, and **quality control issue regions** [cvat-canvas/src/typescript/canvasView.ts:58-60]()
- Handlers for managing sub-operations like drawing, editing, merging, group selection, slicing, zooming, and interactions [cvat-canvas/src/typescript/canvasView.ts:78-89]()

Typical DOM layout:

```mermaid
graph TB
    CanvasWrapper["HTMLDivElement #cvat_canvas_wrapper"]
    CanvasWrapper --> Background["<canvas> background image"]
    CanvasWrapper --> Grid["<svg> grid and patterns"]
    CanvasWrapper --> Content["<svg> annotation shapes"]
    CanvasWrapper --> Text["<svg> text labels"]
    CanvasWrapper --> Bitmap["<canvas> bitmap overlay"]
    CanvasWrapper --> Attachment["<div> attachment points"]
    
    Content --> Shapes["SVG shapes (.cvat_canvas_shape)"]
    Text --> Labels["SVG text (.cvat_canvas_text)"]
```

Visual updates are triggered by changes in model state or user interaction events [cvat-canvas/src/typescript/canvasModel.ts:200-233]().

---

### Canvas Controller (`CanvasControllerImpl`)

The controller manages inputs (mouse, keyboard, touch) and updates the model accordingly. It interprets events and switches modes or activates handlers:

- Processes events like clicks, drags, keypresses.
- Coordinates between the model's state and view rendering.
- Manages current interaction mode, active elements, and selection [cvat-canvas/src/typescript/canvasView.ts:104-110]().

**Event flow example:**

```mermaid
sequenceDiagram
    participant User
    participant Controller as CanvasController
    participant Model as CanvasModel
    participant View as CanvasView
    participant Handler as DrawHandler/EditHandler

    User->>Controller: mouse/keyboard event
    Controller->>Model: update mode/state
    Model->>View: notify state update
    View->>Handler: activate/configure render
    Handler->>View: render changes
    View->>Controller: send custom events
    Controller->>User: event responses
```

---

## Canvas Modes and State Machine

The canvas operates in multiple modes to enable specific annotation workflows [cvat-canvas/src/typescript/canvasModel.ts:235-250]().

| Mode | Description | Handler | 
|-------|-------------|---------|
| **IDLE** | No active operation | None |
| **DRAW** | Create new shapes | `DrawHandler` [cvat-canvas/src/typescript/canvasView.ts:78-78]() |
| **EDIT** | Modify shapes | `EditHandler` [cvat-canvas/src/typescript/canvasView.ts:80-80]() |
| **MERGE** | Merge shapes | `MergeHandler` [cvat-canvas/src/typescript/canvasView.ts:81-81]() |
| **SPLIT** | Split tracks | `SplitHandler` [cvat-canvas/src/typescript/canvasView.ts:82-82]() |
| **GROUP** | Group objects | `GroupHandler` [cvat-canvas/src/typescript/canvasView.ts:83-83]() |
| **JOIN** | Join masks | `MasksHandler` [cvat-canvas/src/typescript/canvasView.ts:79-79]() |
| **SLICE** | Slice masks | `SliceHandler` [cvat-canvas/src/typescript/canvasView.ts:84-84]() |
| **INTERACT** | AI-assisted annotation | `InteractionHandler` [cvat-canvas/src/typescript/canvasView.ts:89-89]() |
| **DRAG_CANVAS** | Pan view | - |
| **ZOOM_CANVAS** | Zoom selection | `ZoomHandler` [cvat-canvas/src/typescript/canvasView.ts:87-87]() |
| **SELECT_REGION** | Select rectangular region | `RegionSelector` [cvat-canvas/src/typescript/canvasView.ts:85-85]() |

State transitions:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> DRAW: draw()
    IDLE --> EDIT: edit()
    IDLE --> MERGE: merge()
    IDLE --> SPLIT: split()
    IDLE --> GROUP: group()
    IDLE --> JOIN: join()
    IDLE --> SLICE: slice()
    IDLE --> INTERACT: interact()
    IDLE --> DRAG_CANVAS: dragCanvas()
    IDLE --> ZOOM_CANVAS: zoomCanvas()
    IDLE --> SELECT_REGION: selectRegion()
    
    DRAW --> IDLE: done / cancel
    EDIT --> IDLE: done / cancel
    MERGE --> IDLE: done / cancel
    SPLIT --> IDLE: done / cancel
    GROUP --> IDLE: done / cancel
    JOIN --> IDLE: done / cancel
    SLICE --> IDLE: done / cancel
    INTERACT --> IDLE: done / cancel
    DRAG_CANVAS --> IDLE: cancel
    ZOOM_CANVAS --> IDLE: cancel
    SELECT_REGION --> IDLE: done / cancel
```

---

## Interaction Handlers and Tools

### DrawHandler

Manages construction of new annotation shapes on the canvas [cvat-canvas/src/typescript/drawHandler.ts:92-127]().

Supports shape types [cvat-canvas/src/typescript/drawHandler.ts:50-89]():

- Rectangle (classical 2-point or 4 extreme points)
- Polygon
- Polyline
- Points
- Ellipse
- Cuboid (3D box)
- Skeleton
- Mask (paint brush)

Workflow:

1. Receive drawing configuration (`drawData`) [cvat-canvas/src/typescript/drawHandler.ts:39-39]().
2. Capture user input to add points or manipulate shape.
3. Render intermediate shape previews [cvat-canvas/src/typescript/drawHandler.ts:122-126]().
4. Finalize and dispatch shape creation event.

---

### EditHandler

Supports editing polygonal shapes by moving points, adding vertices, or deleting points [cvat-canvas/src/typescript/editHandler.ts:1-35]().

Features:

- Drag points to move.
- Add new points on edges.
- Remove points with keyboard or actions.
- Close polygons when needed.

---

### InteractionHandler

Facilitates AI-assisted interactions by letting users place positive/negative points to guide model inference [cvat-canvas/src/typescript/canvasModel.ts:134-152]().

Integration with AI models (e.g. SAM) happens here: user input triggers backend calls and results are rendered as predictions for refinement or acceptance [cvat-canvas/src/typescript/canvasModel.ts:154-158]().

---

## Drawing System Details

### Annotation Object Rendering

Shapes are rendered primarily as SVG shapes with specific CSS styles [cvat-canvas/src/scss/canvas.scss:12-41]():

| Object Type | SVG Element | CSS Class |
|-------------|-------------|-----------|
| Rectangle | `<rect>` | `.cvat_canvas_shape` |
| Polygon | `<polygon>` | `.cvat_canvas_shape` |
| Polyline | `<polyline>` | `.cvat_canvas_shape` |
| Points | `<g>` with circles | `.cvat_canvas_shape` |
| Ellipse | `<ellipse>` | `.cvat_canvas_shape` |
| Cuboid | `<polygon>` projections | `.cvat_canvas_shape` |
| Skeleton | `<g>` lines and circles | `.cvat_canvas_shape` |
| Mask | `<image>` raster | `.cvat_canvas_shape` |

Shape states mapped to CSS [cvat-canvas/src/scss/canvas.scss:78-155]():

```text
.cvat_canvas_shape                // normal
.cvat_canvas_shape_selection      // shape selection
.cvat_canvas_shape_merging        // merging state
.cvat_canvas_shape_drawing        // drawing in progress
.cvat_canvas_shape_occluded       // occluded
.cvat_canvas_hidden               // hidden elements
```

---

### Text Labels

Text annotations display metadata such as IDs, labels, attributes, and shape dimensions [cvat-canvas/src/scss/canvas.scss:47-72]().

- Configurable content via `textContent` string (e.g. `id,source,label,attributes,dimensions`) [cvat-canvas/src/typescript/canvasModel.ts:90-90]().
- Positioning can be `auto` (to avoid occlusion) or `center` [cvat-canvas/src/typescript/canvasModel.ts:89-89]().

Labels use SVG `<text>` elements with shadows and contrasting colors [cvat-canvas/src/scss/canvas.scss:47-54]().

---

## Geometry and Coordinate Transforms

Canvas supports complex transformations: zoom, pan, and rotate.

### Coordinate Systems

```mermaid
graph TB
    ClientSpace["Client/Screen Space (viewport coords)"]
    CanvasSpace["Canvas SVG Space (transformed canvas)"]
    ImageSpace["Image Space (original image pixels)"]

    ClientSpace -->|"translateToSVG()"| CanvasSpace
    CanvasSpace -->|"translateFromSVG()"| ClientSpace
    CanvasSpace -->|"translateFromCanvas()"| ImageSpace
    ImageSpace -->|"translateToCanvas()"| CanvasSpace
```

Functions managing coordinate transforms include [cvat-canvas/src/typescript/canvasView.ts:30-39]():

- `translateToSVG(points: number[]): number[]`
- `translateFromSVG(points: number[]): number[]`
- `translateToCanvas(offset, points): number[]`
- `translateFromCanvas(offset, points): number[]`

### Geometry State

```typescript
interface Geometry {
    image: Size;      // dimensions of image
    canvas: Size;     // canvas viewport size
    grid: Size;       // grid cell size
    top: number;      // vertical pan offset
    left: number;     // horizontal pan offset
    scale: number;    // zoom ratio
    offset: number;   // padding/offset in canvas coordinates
    angle: number;    // rotation angle in degrees
}
```
**Source:** [cvat-canvas/src/typescript/canvasModel.ts:36-45]()

Zoom ranges between `FrameZoom.MIN = 0.1` and `FrameZoom.MAX = 10` [cvat-canvas/src/typescript/canvasModel.ts:195-198]().

---

## State Management and Events

### Update Reasons

Canvas state changes trigger updates with associated reasons [cvat-canvas/src/typescript/canvasModel.ts:200-233]():

| Update Reason        | Description                 |
|----------------------|-----------------------------|
| `IMAGE_CHANGED`      | New frame image loaded      |
| `IMAGE_ZOOMED`       | Zoom altered                |
| `IMAGE_FITTED`       | Canvas fitting changed      |
| `IMAGE_MOVED`        | Panning position changed    |
| `IMAGE_ROTATED`      | Rotation angle changed      |
| `OBJECTS_UPDATED`    | Annotation objects updated  |
| `SHAPE_ACTIVATED`    | Shape selected/deselected   |
| `DRAW`               | Drawing mode changes        |
| `EDIT`               | Editing started/stopped     |
| `MERGE`, `SPLIT`     | Merge/split mode active     |
| `INTERACT`           | AI interaction mode active  |
| `CONFIG_UPDATED`     | Visual settings changed     |

---

## 3D Canvas System

CVAT also provides a 3D annotation canvas, implemented in the `cvat-canvas3d` package.

### 3D Canvas Architecture

- Built on **Three.js** rendering API.
- Uses multiple views: `perspective`, `top`, `side`, `front`.
- Handles cuboid annotation objects with rotation, resize, and edge helpers [cvat-canvas3d/src/typescript/cuboid.ts:1-20]().
- Model-view-controller design analogous to 2D canvas, specialized for 3D.

3D canvas classes include:

- `Canvas3dModel`: Holds 3D state like camera, objects, views [cvat-canvas3d/src/typescript/canvas3dModel.ts:1-50]().
- `Canvas3dViewImpl`: Renders 3D scene in multiple canvases [cvat-canvas3d/src/typescript/canvas3dView.ts:20-100]().
- `Canvas3dController`: Manages 3D user interaction and transformations.

```mermaid
graph TB
    Canvas3dController["Canvas3dController"]
    Canvas3dModel["Canvas3dModel"]
    Canvas3dView["Canvas3dViewImpl"]

    Canvas3dController --> Canvas3dModel
    Canvas3dModel --> Canvas3dView
    Canvas3dView --> Canvas3dController
```

**Sources:**  
- [cvat-canvas3d/src/typescript/canvas3dView.ts:20-236]()  
- [cvat-canvas3d/src/typescript/canvas3dModel.ts:1-200]()

---

## Annotation Objects and Sidebars

The canvas interacts closely with annotation objects represented as client-side state instances of the `ObjectState` class.

### Objects Sidebar

- React-based UI component showing the list of annotation objects and their statuses [cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx:11-30]().
- Supports locking, hiding, coloring, grouping, deletion, and other actions [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx:95-149]().
- Integrates tightly with canvas selection and activation [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/object-item.tsx:138-142]().
- Supports shortcut key bindings for efficient workflow [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx:95-180]().

Key components include:

- `ObjectsListContainer` - connected Redux container managing objects list behavior [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx:51-93]().
- `ObjectItemContainer` and `ObjectItemComponent` - render individual objects with controls [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/object-item.tsx:1-166]().

---

## Integration with Frontend Application

### Canvas Wrapper and React Components

- `Canvas` and `Canvas3d` classes exported by `cvat-canvas-wrapper` and `cvat-canvas3d-wrapper` [cvat-ui/src/cvat-canvas-wrapper.ts:22-24]().
- Wrapped inside React components such as `CanvasWrapper` (2D canvas) [cvat-ui/src/components/annotation-page/canvas/views/canvas2d/canvas-wrapper.tsx:8-54]() and `CanvasWrapper3D`.
- Utilize Redux for managing canvas state (`canvas.instance`, `canvas.ready`) and annotation states [cvat-ui/src/components/annotation-page/canvas/views/canvas2d/canvas-wrapper.tsx:163-186]().

### Control Mapping

Frontend active controls map into canvas modes [cvat-ui/src/components/annotation-page/canvas/views/canvas2d/canvas-wrapper.tsx:134-161]():

| ActiveControl (Redux) | Canvas Action | Handler |
|-----------------------|---------------|---------|
| `DRAW_RECTANGLE`      | `onCreateAnnotations` | `DrawHandler` |
| `MERGE`               | `onMergeAnnotations` | `MergeHandler` |
| `GROUP`               | `onGroupAnnotations` | `GroupHandler` |
| `SPLIT`               | `onSplitAnnotations` | `SplitHandler` |
| `SLICE`               | `onSliceAnnotations` | `SliceHandler` |
| `EDIT`                | `onUpdateAnnotations` | `EditHandler` |

---

## Summary Mermaid Diagrams

### System Names to Code Entities (2D Canvas Space)

```mermaid
graph LR
    CanvasSystem["Canvas System"]
    subgraph 2D Canvas
        CanvasModelImpl["CanvasModelImpl (canvasModel.ts)"]
        CanvasViewImpl["CanvasViewImpl (canvasView.ts)"]
        CanvasControllerImpl["CanvasControllerImpl (canvasController.ts)"]
        DrawHandler["DrawHandler (drawHandler.ts)"]
        EditHandler["EditHandler (editHandler.ts)"]
        InteractionHandler["InteractionHandler (interactionHandler.ts)"]
        ObjectsSidebar["Objects Sidebar (objects-list.tsx)"]
        CanvasWrapper["CanvasWrapper React Component (canvas-wrapper.tsx)"]
    end

    CanvasSystem --> CanvasWrapper
    CanvasWrapper --> CanvasControllerImpl
    CanvasWrapper --> CanvasModelImpl
    CanvasWrapper --> CanvasViewImpl
    CanvasControllerImpl --> CanvasModelImpl
    CanvasModelImpl --> CanvasViewImpl
    CanvasViewImpl --> DrawHandler & EditHandler & InteractionHandler
    ObjectsSidebar <-- React/Redux --> CanvasModelImpl
```

### 3D Canvas System Names to Code Entities

```mermaid
graph LR
    Canvas3dSystem["3D Canvas System"]
    subgraph 3D Canvas
        Canvas3dModel["Canvas3dModel (canvas3dModel.ts)"]
        Canvas3dViewImpl["Canvas3dViewImpl (canvas3dView.ts)"]
        Canvas3dController["Canvas3dController (canvas3dController.ts)"]
        CuboidHelpers["Cuboid Helpers (cuboid.ts)"]
    end

    Canvas3dSystem --> Canvas3dModel
    Canvas3dSystem --> Canvas3dController
    Canvas3dSystem --> Canvas3dViewImpl
    Canvas3dViewImpl --> CuboidHelpers
    Canvas3dController --> Canvas3dModel
    Canvas3dModel --> Canvas3dViewImpl
```

---

## References and Source Files

Key files detailing canvas system implementation:

| File Path | Description |
| --- | --- |
| `cvat-canvas/src/typescript/canvasModel.ts` | CanvasModel implementation with data structures and state management |
| `cvat-canvas/src/typescript/canvasView.ts` | CanvasView implementation, SVG and DOM rendering, handlers integration |
| `cvat-canvas/src/typescript/drawHandler.ts` | Handler for drawing annotation shapes |
| `cvat-canvas/src/typescript/editHandler.ts` | Editing handler for shape modification |
| `cvat-ui/src/components/annotation-page/canvas/views/canvas2d/canvas-wrapper.tsx` | React canvas container component bridge |
| `cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx` | Objects sidebar container |
| `cvat-canvas3d/src/typescript/canvas3dView.ts` | 3D canvas view class implementation |
| `cvat-canvas3d/src/typescript/canvas3dModel.ts` | 3D canvas model implementation |

---

### Sources:  
- [cvat-canvas/src/typescript/canvasModel.ts:1-277]()  
- [cvat-canvas/src/typescript/canvasView.ts:55-102,157-180]()  
- [cvat-canvas/src/typescript/drawHandler.ts:37-92]()  
- [cvat-canvas/src/typescript/editHandler.ts:1-35]()  
- [cvat-canvas3d/src/typescript/canvas3dView.ts:20-100]()  
- [cvat-ui/src/components/annotation-page/canvas/views/canvas2d/canvas-wrapper.tsx:163-206]()  
- [cvat-ui/src/containers/annotation-page/standard-workspace/objects-side-bar/objects-list.tsx:51-149]()  
- [cvat-ui/src/cvat-canvas-wrapper.ts:22-24]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [Dockerfile.ui](Dockerfile.ui)
- [backend_entrypoint.sh](backend_entrypoint.sh)
- [cvat-core/README.md](cvat-core/README.md)
- [cvat-core/package.json](cvat-core/package.json)
- [cvat-data/README.md](cvat-data/README.md)
- [cvat-data/package.json](cvat-data/package.json)
- [cvat-ui/README.md](cvat-ui/README.md)
- [cvat-ui/react_nginx.conf](cvat-ui/react_nginx.conf)
- [cvat-ui/src/actions/plugins-actions.ts](cvat-ui/src/actions/plugins-actions.ts)
- [cvat-ui/src/components/project-page/details.tsx](cvat-ui/src/components/project-page/details.tsx)
- [cvat-ui/src/components/project-page/styles.scss](cvat-ui/src/components/project-page/styles.scss)
- [cvat-ui/src/components/task-page/details.tsx](cvat-ui/src/components/task-page/details.tsx)
- [cvat-ui/src/components/task-page/job-list.tsx](cvat-ui/src/components/task-page/job-list.tsx)
- [cvat-ui/src/components/task-page/styles.scss](cvat-ui/src/components/task-page/styles.scss)
- [cvat-ui/src/components/task-page/user-selector.tsx](cvat-ui/src/components/task-page/user-selector.tsx)
- [cvat-ui/src/components/tasks-page/styles.scss](cvat-ui/src/components/tasks-page/styles.scss)
- [cvat-ui/src/components/tasks-page/task-item.tsx](cvat-ui/src/components/tasks-page/task-item.tsx)
- [cvat-ui/src/reducers/plugins-reducer.ts](cvat-ui/src/reducers/plugins-reducer.ts)
- [cvat-ui/src/utils/hooks.ts](cvat-ui/src/utils/hooks.ts)
- [cvat-ui/webpack.config.js](cvat-ui/webpack.config.js)
- [cvat/nginx.conf](cvat/nginx.conf)
- [package.json](package.json)
- [site/assets/js/cookie-consent.js](site/assets/js/cookie-consent.js)
- [site/assets/scss/_cookie-consent.scss](site/assets/scss/_cookie-consent.scss)
- [site/assets/scss/_styles_project.scss](site/assets/scss/_styles_project.scss)
- [site/layouts/partials/cookie-consent.html](site/layouts/partials/cookie-consent.html)
- [supervisord/server.conf](supervisord/server.conf)
- [supervisord/worker-pool.conf](supervisord/worker-pool.conf)
- [tests/cypress/plugins/index.js](tests/cypress/plugins/index.js)
- [tests/cypress/support/commands.js](tests/cypress/support/commands.js)
- [tests/cypress/support/commands_projects.js](tests/cypress/support/commands_projects.js)
- [tests/package.json](tests/package.json)
- [tests/yarn.lock](tests/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This page documents the frontend build and deployment process, including dependency management with Yarn workspaces, webpack bundling configuration, Docker containerization, and Nginx serving setup. For backend deployment configuration, see [Docker Compose Deployment](#5.1) and [Kubernetes/Helm Deployment](#5.2). For development environment setup, see [Development Environment Setup](#6.1).

## Workspace Structure

CVAT uses Yarn workspaces to manage a monorepo containing five frontend packages that depend on each other. The root [package.json:10-16]() defines the workspace structure:

| Workspace | Purpose | Build Output |
|-----------|---------|--------------|
| `cvat-data` | Media chunk processing and decoding | ES module library |
| `cvat-core` | Business logic and API client | ES module library |
| `cvat-canvas` | 2D annotation canvas (Fabric.js wrapper) | ES module library |
| `cvat-canvas3d` | 3D point cloud canvas | ES module library |
| `cvat-ui` | React application with Redux state | Bundled web app |

The dependency hierarchy flows: `cvat-ui` → `cvat-core` / `cvat-canvas` / `cvat-canvas3d` → `cvat-data`.

**Sources:** [package.json:10-16]()

## Dependency Management

### Yarn Configuration

CVAT uses Yarn 4.9.2 (Berry). The [package.json:138]() specifies the package manager version via the `packageManager` field. The [yarn.lock:1-6]() file ensures deterministic builds by locking versions and providing checksums.

```mermaid
graph TB
    subgraph "Dependency Installation"
        ["yarn.lock"]
        ["package.json"]
        ["Workspace packages"]
    end
    
    subgraph "Yarn 4 Management"
        ["@yarn/cache"]
        ["Workspace Resolution"]
    end
    
    subgraph "Build Tools"
        ["webpack 5.104.1"]
        ["@babel/core 7.29.6"]
        ["typescript 5.8.3"]
    end
    
    ["yarn.lock"] --> ["Workspace Resolution"]
    ["package.json"] --> ["Workspace Resolution"]
    ["Workspace packages"] --> ["Workspace Resolution"]
    ["Workspace Resolution"] --> ["@yarn/cache"]
    ["@yarn/cache"] --> ["webpack 5.104.1"]
    ["@yarn/cache"] --> ["@babel/core 7.29.6"]
    ["@yarn/cache"] --> ["typescript 5.8.3"]
```

**Sources:** [package.json:138](), [yarn.lock:1-6](), [package.json:19](), [package.json:87](), [package.json:89]()

### Build Scripts

The root package defines workspace-level build scripts that invoke individual package builds:

| Script | Command | Purpose |
|--------|---------|---------|
| `build:cvat-ui` | `yarn workspace cvat-ui run build` | Build React application |
| `build:cvat-canvas` | `yarn workspace cvat-canvas run build` | Build 2D canvas library |
| `build:cvat-canvas3d` | `yarn workspace cvat-canvas3d run build` | Build 3D canvas library |
| `build:cvat-core` | `yarn workspace cvat-core run build` | Build core library |
| `build:cvat-data` | `yarn workspace cvat-data run build` | Build data processing library |

The Docker build process [Dockerfile.ui:33]() executes `build:cvat-ui`, which internally triggers the compilation of the main UI and its dependencies.

**Sources:** [package.json:109-113](), [Dockerfile.ui:33]()

## Webpack Build Process

### Configuration Structure

The [cvat-ui/webpack.config.js:13-218]() exports a function that accepts environment variables and returns a webpack configuration object. The build system supports:

- **Source maps**: Controlled by `SOURCE_MAPS_ENABLED` environment variable [cvat-ui/webpack.config.js:15-16]()
- **Client plugins**: Loaded via `CLIENT_PLUGINS` colon-separated list [cvat-ui/webpack.config.js:18-20]()

```mermaid
graph LR
    subgraph "Entry Points"
        ["cvat-ui/src/index.tsx"]
        ["Plugin Entries"]
    end
    
    subgraph "Loaders"
        ["babel-loader"]
        ["style-loader"]
        ["css-loader"]
        ["sass-loader"]
    end
    
    subgraph "Output"
        ["dist/assets/cvat-ui.[hash].min.js"]
        ["dist/assets/plugin_N.[hash].min.js"]
        ["dist/index.html"]
    end
    
    ["cvat-ui/src/index.tsx"] --> ["babel-loader"]
    ["Plugin Entries"] --> ["babel-loader"]
    ["babel-loader"] --> ["dist/assets/cvat-ui.[hash].min.js"]
    ["babel-loader"] --> ["dist/assets/plugin_N.[hash].min.js"]
    ["dist/assets/cvat-ui.[hash].min.js"] --> ["dist/index.html"]
```

**Sources:** [cvat-ui/webpack.config.js:13-218]()

### Module Resolution

Webpack resolves modules using custom aliases and fallbacks [cvat-ui/webpack.config.js:99-113]():

| Alias | Target | Purpose |
|-------|--------|---------|
| `react` | `@modules/react` | Consistent React import for plugins |
| `@root` | `src/` | Absolute imports within `cvat-ui` |
| `@modules` | `../node_modules/` | Direct node_modules access |

The `fallback` configuration [cvat-ui/webpack.config.js:101-103]() sets `fs: false` to prevent server-side modules from being bundled.

**Sources:** [cvat-ui/webpack.config.js:99-113]()

### Plugin System

Plugins are dynamically loaded as separate entry points that depend on the main `cvat-ui` bundle [cvat-ui/webpack.config.js:53-60](). The build system looks for a `prepare.cjs` script in the plugin directory to perform pre-build tasks [cvat-ui/webpack.config.js:24-29]().

The SAM (Segment Anything Model) plugin is included by default [cvat-ui/webpack.config.js:18](). Additional plugins can be specified via `CLIENT_PLUGINS` environment variable.

**Sources:** [cvat-ui/webpack.config.js:18-36](), [cvat-ui/webpack.config.js:53-60]()

### Development Server

The webpack dev server [cvat-ui/webpack.config.js:67-98]() provides:

- **Hot reload**: Automatic page refresh on code changes.
- **Security headers**: `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: credentialless` to enable `SharedArrayBuffer` [cvat-ui/webpack.config.js:82-83]().
- **API proxy**: Forwards requests matching specific patterns (e.g., `/api/`, `/analytics/`, `/django-rq/`) to the backend URL [cvat-ui/webpack.config.js:86-97]().

**Sources:** [cvat-ui/webpack.config.js:67-98]()

## Docker Build Process

### Multi-Stage Build

The [Dockerfile.ui:1-40]() uses a two-stage build to optimize image size:

```mermaid
graph TB
    subgraph "Stage 1: Build (node:lts-slim)"
        ["yarn install --immutable"]
        ["Copy source code"]
        ["yarn run build:cvat-ui"]
    end
    
    subgraph "Stage 2: Serve (nginx-unprivileged)"
        ["Copy react_nginx.conf"]
        ["Copy dist to /usr/share/nginx/html"]
    end
    
    ["yarn run build:cvat-ui"] --> ["Copy dist to /usr/share/nginx/html"]
```

**Sources:** [Dockerfile.ui:1-40]()

### Build Environment

The build stage [Dockerfile.ui:1-33]() performs:

1. **Base image**: `node:lts-slim`.
2. **Dependency installation**: Copies `package.json` and `yarn.lock` files from all workspaces to `/tmp/` [Dockerfile.ui:10-16]() and runs `yarn install --immutable` [Dockerfile.ui:20]().
3. **Build**: Executes `yarn run build:cvat-ui` with optional `CLIENT_PLUGINS` and `SOURCE_MAPS_ENABLED` arguments [Dockerfile.ui:32-33]().

**Sources:** [Dockerfile.ui:1-33]()

### Serving Environment

The serving stage [Dockerfile.ui:35-40]() creates a minimal runtime image:

- **Base image**: `nginxinc/nginx-unprivileged:1.31.2-alpine3.23-slim` [Dockerfile.ui:35]().
- **Nginx config**: Custom [cvat-ui/react_nginx.conf:1-52]() is copied to `/etc/nginx/conf.d/default.conf` [Dockerfile.ui:38]().
- **Static files**: Built assets from stage 1 are copied to `/usr/share/nginx/html/` [Dockerfile.ui:40]().

**Sources:** [Dockerfile.ui:35-40]()

## Nginx Configuration

The [cvat-ui/react_nginx.conf:1-52]() configures Nginx to serve the React SPA:

| Directive | Value | Purpose |
|-----------|-------|---------|
| `gzip` | `on` | Enable compression for JS, CSS, and WASM [cvat-ui/react_nginx.conf:9-18]() |
| `try_files` | `$uri $uri/ /index.html` | SPA fallback routing [cvat-ui/react_nginx.conf:22]() |
| `X-Frame-Options` | `deny` | Prevent clickjacking [cvat-ui/react_nginx.conf:26]() |
| `Cache-Control` | `no-cache` | Ensure index.html is not cached [cvat-ui/react_nginx.conf:24]() |

The configuration specifically blocks access to `.map` files [cvat-ui/react_nginx.conf:33-36]() and sets long-term caching for assets in the `/assets/` directory [cvat-ui/react_nginx.conf:38-43]().

**Sources:** [cvat-ui/react_nginx.conf:1-52]()

---

# Page: Backend Services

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

# Page: Engine API

# Engine API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat/apps/access_tokens/permissions.py](cvat/apps/access_tokens/permissions.py)
- [cvat/apps/consensus/permissions.py](cvat/apps/consensus/permissions.py)
- [cvat/apps/engine/admin.py](cvat/apps/engine/admin.py)
- [cvat/apps/engine/backup.py](cvat/apps/engine/backup.py)
- [cvat/apps/engine/cache.py](cvat/apps/engine/cache.py)
- [cvat/apps/engine/cloud_provider.py](cvat/apps/engine/cloud_provider.py)
- [cvat/apps/engine/filters.py](cvat/apps/engine/filters.py)
- [cvat/apps/engine/frame_provider.py](cvat/apps/engine/frame_provider.py)
- [cvat/apps/engine/location.py](cvat/apps/engine/location.py)
- [cvat/apps/engine/media_extractors.py](cvat/apps/engine/media_extractors.py)
- [cvat/apps/engine/migrations/0107_remove_annotationguide_is_public.py](cvat/apps/engine/migrations/0107_remove_annotationguide_is_public.py)
- [cvat/apps/engine/mixins.py](cvat/apps/engine/mixins.py)
- [cvat/apps/engine/models.py](cvat/apps/engine/models.py)
- [cvat/apps/engine/permissions.py](cvat/apps/engine/permissions.py)
- [cvat/apps/engine/serializers.py](cvat/apps/engine/serializers.py)
- [cvat/apps/engine/task.py](cvat/apps/engine/task.py)
- [cvat/apps/engine/tests/test_rest_api.py](cvat/apps/engine/tests/test_rest_api.py)
- [cvat/apps/engine/utils.py](cvat/apps/engine/utils.py)
- [cvat/apps/engine/view_utils.py](cvat/apps/engine/view_utils.py)
- [cvat/apps/engine/views.py](cvat/apps/engine/views.py)
- [cvat/apps/events/permissions.py](cvat/apps/events/permissions.py)
- [cvat/apps/events/serializers.py](cvat/apps/events/serializers.py)
- [cvat/apps/events/views.py](cvat/apps/events/views.py)
- [cvat/apps/lambda_manager/permissions.py](cvat/apps/lambda_manager/permissions.py)
- [cvat/apps/log_viewer/permissions.py](cvat/apps/log_viewer/permissions.py)
- [cvat/apps/organizations/admin.py](cvat/apps/organizations/admin.py)
- [cvat/apps/organizations/apps.py](cvat/apps/organizations/apps.py)
- [cvat/apps/organizations/default_settings.py](cvat/apps/organizations/default_settings.py)
- [cvat/apps/organizations/permissions.py](cvat/apps/organizations/permissions.py)
- [cvat/apps/organizations/rules/organizations.rego](cvat/apps/organizations/rules/organizations.rego)
- [cvat/apps/organizations/rules/tests/generators/organizations_test.gen.rego.py](cvat/apps/organizations/rules/tests/generators/organizations_test.gen.rego.py)
- [cvat/apps/organizations/tests/__init__.py](cvat/apps/organizations/tests/__init__.py)
- [cvat/apps/organizations/tests/test_rest_api.py](cvat/apps/organizations/tests/test_rest_api.py)
- [cvat/apps/organizations/views.py](cvat/apps/organizations/views.py)
- [cvat/apps/quality_control/apps.py](cvat/apps/quality_control/apps.py)
- [cvat/apps/quality_control/default_settings.py](cvat/apps/quality_control/default_settings.py)
- [cvat/apps/quality_control/permissions.py](cvat/apps/quality_control/permissions.py)
- [cvat/apps/quality_control/signals.py](cvat/apps/quality_control/signals.py)
- [cvat/apps/quality_control/urls.py](cvat/apps/quality_control/urls.py)
- [cvat/apps/webhooks/event_type.py](cvat/apps/webhooks/event_type.py)
- [cvat/apps/webhooks/permissions.py](cvat/apps/webhooks/permissions.py)
- [cvat/apps/webhooks/signals.py](cvat/apps/webhooks/signals.py)
- [cvat/apps/webhooks/views.py](cvat/apps/webhooks/views.py)
- [cvat/settings/base.py](cvat/settings/base.py)
- [tests/python/rest_api/test_server.py](tests/python/rest_api/test_server.py)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



The Engine API is the core backend RESTful service of CVAT, designed to manage the lifecycle and data of primary annotation entities such as Projects, Tasks, and Jobs. It implements features for media extraction, efficient data chunking and caching, frame and audio data provisioning, backup and restoration, and integration with various cloud storage providers.

## Architecture Overview

The Engine API is built on Django REST Framework leveraging ViewSets to handle HTTP requests for core resources. Permissions and authentication are enforced using a granular system integrated with CVAT's Identity and Access Management (IAM) system. Background jobs and asynchronous processing are managed with Django RQ and Redis queues.

Title: Engine API System Architecture
```mermaid
graph TD
    subgraph "Clients"
        Browser["Browser Frontend"]
        SDK["CVAT SDK"]
    end

    subgraph "Engine API"
        URouter["URL Router"]
        ViewSets["ViewSets (ProjectViewSet, TaskViewSet, JobViewSet, etc.)"]
        Serializers["Serializers (ProjectReadSerializer, TaskWriteSerializer, etc.)"]
        Permissions["Permissions Enforcement"]
        Cache["MediaCache"]
        RQQueues["RQ Queues & Workers"]
        Backup["Backup & Restore System"]
        CloudProviders["Cloud Storage Providers (S3, Azure, GCS interfaces)"]
    end

    subgraph "Persistence"
        Models["Django ORM Models (Project, Task, Job, Data, Label, Segment)"]
        DB[("PostgreSQL")]
        Storage["File Storage (Local FS, Cloud Storage)"]
    end

    Browser --> URouter
    SDK --> URouter
    URouter --> ViewSets
    ViewSets --> Permissions
    Permissions --> ViewSets
    ViewSets --> Serializers
    Serializers --> Models
    Models --> DB
    Models <--> Storage
    ViewSets --> Cache
    Cache --> Storage
    ViewSets --> RQQueues
    RQQueues --> Models
    RQQueues --> Storage
    ViewSets --> Backup
    Backup --> Storage
    Backup --> Models
    ViewSets --> CloudProviders
    CloudProviders --> Storage
```
Sources: [cvat/apps/engine/views.py:189-193](), [cvat/apps/engine/serializers.py:136-145](), [cvat/apps/engine/models.py:71-91](), [cvat/apps/engine/cache.py:192-200](), [cvat/apps/engine/cloud_provider.py:155-159]()

---

## Core ViewSets and Lifecycle Management

The API is structured around key Django REST Framework ViewSets managing Projects, Tasks, and Jobs. Each ViewSet supports CRUD operations as well as specialized lifecycle actions like data upload, annotation exporting, and backup restore.

### ServerViewSet
- Provides general server info via `about` [cvat/apps/engine/views.py:206-212](), shares mount listings [cvat/apps/engine/views.py:246-252](), and supported annotation formats.

### ProjectViewSet
- Manages `Project` entities [cvat/apps/engine/models.py:85]().
- Supports dataset import/export and backup restoration via `import_backup` [cvat/apps/engine/views.py:743-750]().

### TaskViewSet
- Handles `Task` entities [cvat/apps/engine/models.py:90]() which encapsulate data and labels.
- Manages the `data` endpoint for media upload and chunking configuration [cvat/apps/engine/views.py:1053-1065]().
- Triggers background task creation using `TaskCreator` [cvat/apps/engine/views.py:1095-1100]().

### JobViewSet
- Manages individual annotation `Job` entities [cvat/apps/engine/models.py:81]().
- Provides frame and audio data streaming interfaces through `JobFrameProvider` and `JobAudioProvider` [cvat/apps/engine/views.py:1718-1725]().

Title: Engine API ViewSet Actions
```mermaid
graph LR
    subgraph "Engine API ViewSets"
        ServerViewSet["ServerViewSet"]
        ProjectViewSet["ProjectViewSet"]
        TaskViewSet["TaskViewSet"]
        JobViewSet["JobViewSet"]
    end

    ServerViewSet --> About["about()"]
    ServerViewSet --> Share["share()"]

    ProjectViewSet --> CRUD["list(), create(), retrieve()"]
    ProjectViewSet --> BackupRestore["import_backup()"]

    TaskViewSet --> CRUDTask["list(), create(), retrieve()"]
    TaskViewSet --> UploadData["data()"]
    TaskViewSet --> TaskAnnotations["annotations()"]

    JobViewSet --> CRUDJob["list(), retrieve(), update()"]
    JobViewSet --> DataStream["data()"]
```
Sources: [cvat/apps/engine/views.py:189-212](), [cvat/apps/engine/views.py:657-670](), [cvat/apps/engine/views.py:867-880](), [cvat/apps/engine/views.py:1578-1590]()

---

## Media Extraction and Frame Providers

The Engine API uses specialized media extractors to abstract over different media types (video, images, audio).

### Media Extractors
- `VideoReader`: Processes video files using PyAV [cvat/apps/engine/media_extractors.py:41]().
- `ImageListReader`: Handles sets of individual images [cvat/apps/engine/media_extractors.py:35]().
- `CachingMediaIterator`: Provides efficient random access to media with memory-constrained caching [cvat/apps/engine/media_extractors.py:193-212]().

### Frame Providers
- `TaskFrameProvider` and `JobFrameProvider` implement the `IFrameProvider` interface [cvat/apps/engine/media_io/frame_provider.py:64-67]().
- They handle coordinate transformations and frame retrieval for the frontend canvas.

Title: Media Extraction Hierarchy
```mermaid
graph TD
    MediaExtractor["IMediaReader"]
    VideoReader["VideoReader"]
    ImageListReader["ImageListReader"]
    AudioReader["AudioReader"]

    FrameProvider["IFrameProvider"]
    TaskFrameProvider["TaskFrameProvider"]
    JobFrameProvider["JobFrameProvider"]

    MediaExtractor --> FrameProvider
    FrameProvider --> TaskFrameProvider
    FrameProvider --> JobFrameProvider
```
Sources: [cvat/apps/engine/media_extractors.py:31-47](), [cvat/apps/engine/media_io/frame_provider.py:64-68]()

---

## Data Chunking and Cache Management

To efficiently serve large datasets, the Engine API employs chunking and caching:

### MediaCache
- Manages preprocessed chunks in Redis and local storage [cvat/apps/engine/cache.py:192-200]().
- Uses `enqueue_create_chunk_job` to generate chunks asynchronously in the `CHUNKS` queue [cvat/apps/engine/cache.py:94-101]().
- Implements locking via `get_rq_lock_for_job` to prevent duplicate processing [cvat/apps/engine/cache.py:103-105]().

### Chunk Creation
- `ZipCompressedChunkWriter` and `Mpeg4CompressedChunkWriter` are used to package frames into transportable chunks [cvat/apps/engine/media_extractors.py:38-43]().

Title: Chunk Access and Caching Flow
```mermaid
graph TD
    Client["ViewSet / API"] --> MediaCache["MediaCache"]
    MediaCache --> RedisCache["Redis"]
    MediaCache --> RQQueue["RQ Queue (CHUNKS)"]
    RQQueue --> Worker["RQ Worker"]
    Worker --> ChunkCreation["Chunk Writer"]
    ChunkCreation --> Storage["File Storage"]

    subgraph "Data Access Flow"
        FrameProvider["TaskFrameProvider"] --> MediaCache
        MediaCache --> CachedChunk["Chunk Data"]
        CachedChunk --> FrameProvider
    end
```
Sources: [cvat/apps/engine/cache.py:94-139](), [cvat/apps/engine/media_extractors.py:37-43](), [cvat/apps/engine/task.py:48-49]()

---

## Backup and Restore

CVAT supports importing and exporting backups of projects and tasks via the `backup.py` module.

- `BackupImporter` and `BackupExporter` handle the serialization of database models to/from ZIP archives [cvat/apps/engine/background.py:49]().
- Metadata is stored in `JSON` format, and media is bundled within the archive [cvat/apps/engine/backup.py:76-115]().
- Annotation guides and assets are specifically handled to maintain relative links [cvat/apps/engine/backup.py:93-115]().

Sources: [cvat/apps/engine/backup.py:76-115](), [cvat/apps/engine/views.py:1400-1410]()

---

## Cloud Storage Provider Integration

The Engine API abstracts external cloud storage via the `CloudStorageClient` interface [cvat/apps/engine/cloud_provider.py:155]().

- **Supported Providers**: Amazon S3 (`S3CloudStorageClient`), Azure Blob Storage (`AzureBlobCloudStorageClient`), and Google Cloud Storage (`GoogleCloudStorageClient`) [cvat/apps/engine/models.py:265-269]().
- **Validation**: Decorators `validate_bucket_status` and `validate_file_status` handle remote error mapping to REST exceptions [cvat/apps/engine/cloud_provider.py:104-152]().
- **Manifests**: CVAT uses manifest files to index remote cloud data without downloading the entire bucket [cvat/apps/engine/task.py:56-60]().

Title: Cloud Provider Interface
```mermaid
graph TD
    CloudClient["CloudStorageClient"]
    S3["S3CloudStorageClient"]
    Azure["AzureBlobCloudStorageClient"]
    GCS["GoogleCloudStorageClient"]

    CloudClient --> S3
    CloudClient --> Azure
    CloudClient --> GCS
    
    Task["Task"] --> CloudClient
    CloudClient --> Remote["Remote Bucket"]
```
Sources: [cvat/apps/engine/cloud_provider.py:155-220](), [cvat/apps/engine/models.py:76](), [cvat/apps/engine/task.py:68]()

---

## Code Entities Mapping

### Entity Space: Projects, Tasks, Jobs

Title: Core Entity Code Mapping
```mermaid
graph LR
    "Project (Natural Language)" --> P_MOD["models.Project"]
    "Task (Natural Language)" --> T_MOD["models.Task"]
    "Job (Natural Language)" --> J_MOD["models.Job"]
    
    "Projects API" --> P_VIEW["views.ProjectViewSet"]
    "Tasks API" --> T_VIEW["views.TaskViewSet"]
    "Jobs API" --> J_VIEW["views.JobViewSet"]

    P_VIEW --> P_SER["serializers.ProjectReadSerializer"]
    T_VIEW --> T_SER["serializers.TaskReadSerializer"]
    J_VIEW --> J_SER["serializers.JobReadSerializer"]
```
Sources: [cvat/apps/engine/models.py:81-90](), [cvat/apps/engine/views.py:657-1900](), [cvat/apps/engine/serializers.py:128-143]()

### Entity Space: Media Handling

Title: Media Handling Code Mapping
```mermaid
graph LR
    "Media Extraction" --> EXT["media_extractors.IMediaReader"]
    "Frame Access" --> FP["media_io.frame_provider.IFrameProvider"]
    "Audio Access" --> AP["media_io.audio_provider.IAudioProvider"]
    
    "Caching System" --> MC["cache.MediaCache"]
    "Cloud Integration" --> CP["cloud_provider.CloudStorageClient"]
    "Task Creation" --> TC["background.TaskCreator"]
```
Sources: [cvat/apps/engine/media_extractors.py:24-47](), [cvat/apps/engine/media_io/frame_provider.py:64-67](), [cvat/apps/engine/cache.py:192](), [cvat/apps/engine/cloud_provider.py:155]()

---

# Summary

The Engine API is a robust backend service that supports the full lifecycle of CVAT annotation entities. It orchestrates media ingestion, annotation workflows, caching, cloud integration, and backup/restore functions through a finely modularized Django REST framework architecture. The combination of ViewSets, serializers, cache layers, and background processing ensures scalable and performant operation of the CVAT platform.

# References
- `cvat/apps/engine/views.py:189-1900`
- `cvat/apps/engine/serializers.py:136-240`
- `cvat/apps/engine/models.py:81-90`
- `cvat/apps/engine/media_extractors.py:24-212`
- `cvat/apps/engine/cache.py:94-200`
- `cvat/apps/engine/cloud_provider.py:104-220`
- `cvat/apps/engine/task.py:136-217`

---

# Page: Annotation Management

# Annotation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md](changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md)
- [cvat-core/src/annotations-collection.ts](cvat-core/src/annotations-collection.ts)
- [cvat-core/src/annotations-objects/annotation-common.ts](cvat-core/src/annotations-objects/annotation-common.ts)
- [cvat-core/src/annotations-objects/audio-interval.ts](cvat-core/src/annotations-objects/audio-interval.ts)
- [cvat-core/src/annotations-objects/drawn.ts](cvat-core/src/annotations-objects/drawn.ts)
- [cvat-core/src/annotations-objects/mask-shape.ts](cvat-core/src/annotations-objects/mask-shape.ts)
- [cvat-core/src/annotations-objects/scored.ts](cvat-core/src/annotations-objects/scored.ts)
- [cvat-core/src/annotations-objects/shape.ts](cvat-core/src/annotations-objects/shape.ts)
- [cvat-core/src/annotations-objects/skeleton-shape.ts](cvat-core/src/annotations-objects/skeleton-shape.ts)
- [cvat-core/src/annotations-objects/skeleton-track.ts](cvat-core/src/annotations-objects/skeleton-track.ts)
- [cvat-core/src/annotations-objects/tag.ts](cvat-core/src/annotations-objects/tag.ts)
- [cvat-core/src/annotations-objects/track.ts](cvat-core/src/annotations-objects/track.ts)
- [cvat-core/src/annotations-objects/types.ts](cvat-core/src/annotations-objects/types.ts)
- [cvat-core/src/annotations.ts](cvat-core/src/annotations.ts)
- [cvat-core/src/api-implementation.ts](cvat-core/src/api-implementation.ts)
- [cvat-core/src/api.ts](cvat-core/src/api.ts)
- [cvat-core/src/enums.ts](cvat-core/src/enums.ts)
- [cvat-core/src/frames.ts](cvat-core/src/frames.ts)
- [cvat-core/src/index.ts](cvat-core/src/index.ts)
- [cvat-core/src/object-state.ts](cvat-core/src/object-state.ts)
- [cvat-core/src/server-proxy.ts](cvat-core/src/server-proxy.ts)
- [cvat-core/src/server-response-types.ts](cvat-core/src/server-response-types.ts)
- [cvat-core/src/session-implementation.ts](cvat-core/src/session-implementation.ts)
- [cvat-core/src/session.ts](cvat-core/src/session.ts)
- [cvat-ui/src/actions/annotation-actions.ts](cvat-ui/src/actions/annotation-actions.ts)
- [cvat-ui/src/cvat-core-wrapper.ts](cvat-ui/src/cvat-core-wrapper.ts)
- [cvat-ui/src/reducers/annotation-reducer.ts](cvat-ui/src/reducers/annotation-reducer.ts)
- [cvat-ui/src/reducers/index.ts](cvat-ui/src/reducers/index.ts)
- [cvat/apps/dataset_manager/annotation.py](cvat/apps/dataset_manager/annotation.py)
- [cvat/apps/dataset_manager/bindings.py](cvat/apps/dataset_manager/bindings.py)
- [cvat/apps/dataset_manager/formats/cvat.py](cvat/apps/dataset_manager/formats/cvat.py)
- [cvat/apps/dataset_manager/project.py](cvat/apps/dataset_manager/project.py)
- [cvat/apps/dataset_manager/task.py](cvat/apps/dataset_manager/task.py)
- [cvat/apps/dataset_manager/tests/test_annotation.py](cvat/apps/dataset_manager/tests/test_annotation.py)
- [cvat/apps/dataset_manager/tests/test_util.py](cvat/apps/dataset_manager/tests/test_util.py)
- [cvat/apps/dataset_manager/util.py](cvat/apps/dataset_manager/util.py)
- [cvat/apps/dataset_manager/views.py](cvat/apps/dataset_manager/views.py)
- [cvat/apps/engine/background.py](cvat/apps/engine/background.py)

</details>



## Purpose and Scope

This page documents the annotation management system in CVAT, focusing on:

- The internal intermediate representation **AnnotationIR** format.
- CRUD operations for annotation objects: shapes, tracks, tags, and intervals.
- Frame-based annotation handling and frame slicing.
- The merge and update pipeline employing patch semantics.
- Client-side `cvat-core` data structures for annotations, collections, and session management.
- Track interpolation logic to generate smooth annotations between keyframes.

This covers the implementation, data flow, and key classes/methods involved in annotation management on both backend and frontend layers.

---

## AnnotationIR Format

The core intermediate representation for annotations in CVAT is the `AnnotationIR` class. It acts as a neutral and unified data structure capturing the complete annotation state independently of database or external format specifics.

### Structure and Features

```mermaid
classDiagram
    class AnnotationIR {
        +int version
        +list tags
        +list|Iterable shapes
        +list tracks
        +list intervals
        +str dimension
        +bool is_stream
        +add_tag(tag)
        +add_shape(shape)
        +add_track(track)
        +add_interval(interval)
        +serialize()
        +slice(start, stop)
        +reset()
    }
    
    class AnnotationManager {
        +to_shapes(stop_frame, include_outside)
        +to_tracks()
    }
    
    class TrackManager {
        +get_interpolated_shapes(track, start, stop, dimension)
    }
    
    AnnotationIR --> AnnotationManager : uses
    AnnotationIR --> TrackManager : uses
```

- Supports **list mode** (default) and **stream mode** (memory-efficient generator based) [[cvat/apps/dataset_manager/annotation.py:27-34]]().
- Contains collections for **tags, shapes, tracks**, and **intervals** (audio intervals) [[cvat/apps/dataset_manager/annotation.py:31-34]]().
- Includes a version property for schema compatibility [[cvat/apps/dataset_manager/annotation.py:61]]().
- Provides methods for adding individual annotations, serializing, and slicing by frame intervals [[cvat/apps/dataset_manager/annotation.py:36-186]]().

**Sources:** [[cvat/apps/dataset_manager/annotation.py:26-75]]()

---

## Annotation Data Structures

### Shape Representation

Each annotation shape defines a labeled object at specific frames:

| Field       | Type                    | Description                                                  |
|-------------|-------------------------|--------------------------------------------------------------|
| `id`        | int                     | Database primary key                                         |
| `type`      | str                     | E.g., rectangle, polygon, polyline, points, ellipse, cuboid |
| `frame`     | int                     | Absolute frame number                                       |
| `label_id`  | int                     | Reference to the label                                       |
| `points`    | list of floats           | Coordinate array (format depends on shape type)             |
| `occluded`  | bool                    | Object occlusion flag                                        |
| `z_order`   | int                     | Rendering layer priority                                    |
| `group`     | int                     | Group id for grouping related objects                       |
| `rotation`  | float                   | Rotation angle in degrees                                   |
| `source`    | str                     | Creation source (manual, auto, tracker)                    |
| `attributes`| list of attribute dicts  | Custom attribute values                                      |

**Sources:** [[cvat/apps/dataset_manager/bindings.py:220-234]](), [[cvat/apps/engine/models.py:1136-1160]]()

---

### Track Representation

Tracks capture temporal evolution with keyframes and interpolated frames:

| Field       | Type                    | Description                                                  |
|-------------|-------------------------|--------------------------------------------------------------|
| `id`        | int                     | Primary key                                                 |
| `frame`     | int                     | First appearance frame                                      |
| `label_id`  | int                     | Link to label                                              |
| `group`     | int                     | Group id                                                   |
| `source`    | str                     | Creation source                                            |
| `shapes`    | list of shape dicts      | Keyframe shapes, each with `outside` and `keyframe` flags  |
| `attributes`| list of attribute dicts  | Track-level immutable attributes                             |

**Sources:** [[cvat/apps/dataset_manager/bindings.py:252-259]](), [[cvat/apps/engine/models.py:1191-1205]]()

---

## CRUD Operations Architecture

### API Data Flow Diagram for Annotations CRUD

```mermaid
sequenceDiagram
    participant Client
    participant JobViewSet
    participant JobAnnotation
    participant Database
    
    Note over Client,Database: GET Annotations
    Client->>JobViewSet: GET /api/jobs/{id}/annotations
    JobViewSet->>JobAnnotation: __init__(job_id)
    JobAnnotation->>Database: Query job, labels, shapes, tracks, tags
    Database-->>JobAnnotation: Return annotations
    JobAnnotation->>AnnotationIR: Populate IR object
    AnnotationIR-->>JobViewSet: Serialize result
    JobViewSet-->>Client: JSON response
    
    Note over Client,Database: PATCH Annotations
    Client->>JobViewSet: PATCH /api/jobs/{id}/annotations?action=...
    JobViewSet->>JobAnnotation: Init with lock_job_in_db=True
    JobAnnotation->>Database: SELECT ... FOR UPDATE
    JobAnnotation->>JobAnnotation: _patch_data(action, data)
    JobAnnotation->>JobAnnotation: _validate()
    JobAnnotation->>Database: Bulk create/update/delete changes
    JobAnnotation->>Database: Commit transaction
    JobViewSet-->>Client: 200 OK
```

**Sources:** [[cvat/apps/dataset_manager/task.py:202-210]](), [[cvat/apps/dataset_manager/task.py:252-315]]()

---

### JobAnnotation Class Overview

The `JobAnnotation` class handles annotations CRUD operations with DB consistency and validation.

```mermaid
classDiagram
    class JobAnnotation {
        -job: models.Job
        -labels: dict[int, Label]
        -attributes: dict
        -ir_data: AnnotationIR
        
        +__init__(pk, lock_job_in_db=False)
        +create(data)
        +update(data)
        +delete(data)
        +_patch_data(action, data)
        +_validate()
        +_save_shapes_to_db()
        +_save_tracks_to_db()
        +_save_tags_to_db()
    }
    
    class PatchAction {
        <<enumeration>>
        CREATE
        UPDATE
        DELETE
    }
    
    JobAnnotation --> PatchAction : uses
```

- Initiates from a job ID (optionally locks row in DB) [[cvat/apps/dataset_manager/task.py:202-210]]().
- Contains job annotation data in `AnnotationIR` form [[cvat/apps/dataset_manager/task.py:20]]().
- Provides patch methods for partial create/update/delete actions on annotations [[cvat/apps/dataset_manager/task.py:252]]().
- Handles granular DB bulk operations with validation [[cvat/apps/dataset_manager/task.py:447]]().

**Sources:** [[cvat/apps/dataset_manager/task.py:167-210]]()

---

## Merge and Update Pipeline

### Patch Operation Workflow

Annotations are updated via a patch pipeline supporting actions enumerated in `PatchAction = { CREATE, UPDATE, DELETE }`. The method `_patch_data(action, data)` orchestrates this.

| Action               | Operation                  | DB Transaction                                  |
|----------------------|----------------------------|------------------------------------------------|
| `CREATE`             | Add new annotations        | Database bulk inserts                          |
| `UPDATE`             | Modify existing ones       | Bulk updates (shallow merge)                   |
| `DELETE`             | Remove annotations by ID   | Bulk deletes                                   |

```mermaid
graph TB
    Patch["_patch_data(action, data)"]
    
    Validate["Validate incoming JSON structure"]
    AcquireLock["Acquire DB row-level lock"]
    
    CreatePath["CREATE branch"]
    UpdatePath["UPDATE branch"]
    DeletePath["DELETE branch"]
    
    ValidateRefs["Check label and attribute references"]
    ProcessShapes["Process shapes list"]
    ProcessTracks["Process tracks list"]
    ProcessTags["Process tags list"]
    
    BulkSave["Bulk save changes to DB"]
    
    Patch --> Validate
    Validate --> AcquireLock
    AcquireLock --> CreatePath
    AcquireLock --> UpdatePath
    AcquireLock --> DeletePath
    
    CreatePath --> ValidateRefs
    UpdatePath --> ValidateRefs
    DeletePath --> ProcessShapes
    
    ValidateRefs --> ProcessShapes
    ValidateRefs --> ProcessTracks
    ValidateRefs --> ProcessTags
    
    ProcessShapes --> BulkSave
    ProcessTracks --> BulkSave
    ProcessTags --> BulkSave
```

**Sources:** [[cvat/apps/dataset_manager/task.py:252-315]](), [[cvat/apps/dataset_manager/task.py:53-65]]()

---

### Database Locking to Avoid Concurrent Conflicts

When handling PATCH requests, the job row is locked in the database (`SELECT ... FOR UPDATE`) to avoid write conflicts from concurrent edits.

**Sources:** [[cvat/apps/dataset_manager/task.py:206-210]]()

---

## Track Interpolation

### Linear Interpolation of Tracks

Between keyframes, `TrackManager.get_interpolated_shapes()` computes intermediate shapes by linear interpolation.

```mermaid
graph TB
    Start["get_interpolated_shapes(track, start, stop)"]
    
    ExtractKeyframes["Extract keyframe shapes"]
    SortByFrame["Sort keyframes chronologically"]
    
    ForEachFrame["Iterate frames in range"]
    FindBounds["Find previous and next keyframes"]
    
    OutsideCheck{"Is previous shape 'outside'?"}
    InterpolatePoints["Interpolate geometry points and rotation"]
    CopyAttributes["Copy attributes dict"]
    
    AddInterpolatedShape["Add interpolated shape to result"]
    
    Start --> ExtractKeyframes
    ExtractKeyframes --> SortByFrame
    SortByFrame --> ForEachFrame
    ForEachFrame --> FindBounds
    FindBounds --> OutsideCheck
    OutsideCheck -->|No| InterpolatePoints
    OutsideCheck -->|Yes| ForEachFrame
    InterpolatePoints --> CopyAttributes
    CopyAttributes --> AddInterpolatedShape
    AddInterpolatedShape --> ForEachFrame
```

**Sources:** [[cvat/apps/dataset_manager/annotation.py:267-360]]()

---

## Frontend Annotation Management via cvat-core

On the client side, annotation management is primarily handled by the `cvat-core` library.

### Annotation Objects and Collections

- Objects: `ObjectState`, `AudioIntervalState` implementing annotation primitives.
- `Collection` class manages all annotation objects for a session/job.
- `AnnotationActionTypes` defines Redux actions for annotation data.

```mermaid
classDiagram
    class Collection {
        -labels: Record<int, Label>
        -shapes: Record<int, Shape[]>
        -tags: Record<int, Tag[]>
        -tracks: Track[]
        +add(object)
        +remove(object)
        +update(object)
        +filter(filters)
        +get(frame)
    }
    
    class ObjectState {
        +clientID: number
        +frame: number
        +labelID: number
        +attributes: Record<int, string>
    }
    
    Collection "1" --> "*" ObjectState
```

**Sources:** [[cvat-core/src/object-state.ts:10]](), [[cvat-ui/src/actions/annotation-actions.ts:85-172]]()

---

### Annotation Session Management

The `Session` abstraction (implemented by `Task` and `Job` classes) wraps annotation context client side:

- Provides methods for loading, saving, and uploading annotations via `annotations` property [[cvat-core/src/session.ts:35-195]]().
- Manages synchronization with backend using `serverProxy` [[cvat-core/src/server-proxy.ts:72]]().

```mermaid
classDiagram
    class Job {
        +annotations: AnnotationCollection
        +uploadAnnotations(format, file)
        +saveAnnotations()
        +getAnnotations(frame)
    }
    class Task {
        +annotations: AnnotationCollection
    }
```

**Sources:** [[cvat-core/src/session.ts:33-200]](), [[cvat-core/src/session-implementation.ts:1-50]]()

---

## Summary

The CVAT annotation management system coordinates the lifecycle of metadata from creation on the canvas to persistent storage. Central to this is `AnnotationIR` which standardizes the data format, and `JobAnnotation` which ensures transactional integrity during database updates. The `cvat-core` library provides the client-side infrastructure to manage these objects in memory, supporting complex features like interpolation and undo/redo history.

**Sources:**
- [[cvat/apps/dataset_manager/annotation.py:1-400]]()
- [[cvat/apps/dataset_manager/task.py:1-600]]()
- [[cvat-core/src/session.ts:1-200]]()
- [[cvat-ui/src/actions/annotation-actions.ts:1-200]]()
- [[cvat-core/src/server-proxy.ts:1-200]]()

---

# Page: Dataset Import/Export

# Dataset Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md](changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md)
- [cvat/apps/dataset_manager/annotation.py](cvat/apps/dataset_manager/annotation.py)
- [cvat/apps/dataset_manager/bindings.py](cvat/apps/dataset_manager/bindings.py)
- [cvat/apps/dataset_manager/formats/camvid.py](cvat/apps/dataset_manager/formats/camvid.py)
- [cvat/apps/dataset_manager/formats/cityscapes.py](cvat/apps/dataset_manager/formats/cityscapes.py)
- [cvat/apps/dataset_manager/formats/coco.py](cvat/apps/dataset_manager/formats/coco.py)
- [cvat/apps/dataset_manager/formats/cvat.py](cvat/apps/dataset_manager/formats/cvat.py)
- [cvat/apps/dataset_manager/formats/datumaro.py](cvat/apps/dataset_manager/formats/datumaro.py)
- [cvat/apps/dataset_manager/formats/icdar.py](cvat/apps/dataset_manager/formats/icdar.py)
- [cvat/apps/dataset_manager/formats/kitti.py](cvat/apps/dataset_manager/formats/kitti.py)
- [cvat/apps/dataset_manager/formats/labelme.py](cvat/apps/dataset_manager/formats/labelme.py)
- [cvat/apps/dataset_manager/formats/market1501.py](cvat/apps/dataset_manager/formats/market1501.py)
- [cvat/apps/dataset_manager/formats/mask.py](cvat/apps/dataset_manager/formats/mask.py)
- [cvat/apps/dataset_manager/formats/mot.py](cvat/apps/dataset_manager/formats/mot.py)
- [cvat/apps/dataset_manager/formats/mots.py](cvat/apps/dataset_manager/formats/mots.py)
- [cvat/apps/dataset_manager/formats/openimages.py](cvat/apps/dataset_manager/formats/openimages.py)
- [cvat/apps/dataset_manager/formats/pascal_voc.py](cvat/apps/dataset_manager/formats/pascal_voc.py)
- [cvat/apps/dataset_manager/formats/pointcloud.py](cvat/apps/dataset_manager/formats/pointcloud.py)
- [cvat/apps/dataset_manager/formats/registry.py](cvat/apps/dataset_manager/formats/registry.py)
- [cvat/apps/dataset_manager/formats/velodynepoint.py](cvat/apps/dataset_manager/formats/velodynepoint.py)
- [cvat/apps/dataset_manager/formats/vggface2.py](cvat/apps/dataset_manager/formats/vggface2.py)
- [cvat/apps/dataset_manager/formats/yolo.py](cvat/apps/dataset_manager/formats/yolo.py)
- [cvat/apps/dataset_manager/project.py](cvat/apps/dataset_manager/project.py)
- [cvat/apps/dataset_manager/task.py](cvat/apps/dataset_manager/task.py)
- [cvat/apps/dataset_manager/tests/assets/annotations.json](cvat/apps/dataset_manager/tests/assets/annotations.json)
- [cvat/apps/dataset_manager/tests/assets/tasks.json](cvat/apps/dataset_manager/tests/assets/tasks.json)
- [cvat/apps/dataset_manager/tests/test_annotation.py](cvat/apps/dataset_manager/tests/test_annotation.py)
- [cvat/apps/dataset_manager/tests/test_formats.py](cvat/apps/dataset_manager/tests/test_formats.py)
- [cvat/apps/dataset_manager/tests/test_rest_api_formats.py](cvat/apps/dataset_manager/tests/test_rest_api_formats.py)
- [cvat/apps/dataset_manager/tests/test_util.py](cvat/apps/dataset_manager/tests/test_util.py)
- [cvat/apps/dataset_manager/util.py](cvat/apps/dataset_manager/util.py)
- [cvat/apps/dataset_manager/views.py](cvat/apps/dataset_manager/views.py)
- [cvat/apps/engine/background.py](cvat/apps/engine/background.py)

</details>



The Dataset Import/Export system enables CVAT to exchange annotations with external tools and frameworks by supporting over 30 annotation formats. It is powered by **Datumaro**, an open-source dataset management framework, and provides asynchronous processing pipelines for efficient data conversion.

## System Overview

The system architecture uses a layered approach to handle conversion between CVAT's internal database models and various external standard formats.

Title: Import/Export Data Flow and Code Entities
```mermaid
graph TB
    subgraph "Request Layer"
        User["User Request"]
        API["REST API<br/>/api/tasks/{id}/dataset"]
        Views["views.py<br/>export() / import_dataset()"]
    end
    
    subgraph "Background Processing (redis_handler)"
        RQ["Redis Queue<br/>(CVAT_QUEUES.EXPORT_DATA)"]
        Worker["RQ Worker<br/>cvat.apps.engine.background"]
    end

    subgraph "Management Layer"
        TaskMgr["task.py<br/>TaskAnnotation / JobAnnotation"]
        ProjMgr["project.py<br/>ProjectAnnotation"]
    end
    
    subgraph "Conversion Engine"
        Registry["formats/registry.py<br/>EXPORT_FORMATS / IMPORT_FORMATS"]
        Bindings["bindings.py<br/>CvatDataExtractor / import_dm_annotations()"]
        Datumaro["Datumaro Library<br/>StreamDataset / Dataset"]
    end
    
    subgraph "Persistence"
        DB[("PostgreSQL<br/>django.db.models")]
        Storage[("File Storage<br/>Export Cache")]
    end
    
    User --> API
    API --> Views
    Views --> RQ
    RQ --> Worker
    Worker --> TaskMgr
    Worker --> ProjMgr
    TaskMgr --> Registry
    ProjMgr --> Registry
    Registry --> Bindings
    Bindings --> Datumaro
    Datumaro --> Storage
    Bindings --> DB
```

Sources: [cvat/apps/dataset_manager/views.py:47-117](), [cvat/apps/dataset_manager/task.py:167-210](), [cvat/apps/dataset_manager/project.py:52-61](), [cvat/apps/dataset_manager/formats/registry.py:10-156]()

---

## Architecture Components

### Annotation Intermediate Representation (AnnotationIR)

CVAT uses the `AnnotationIR` abstraction to represent annotation data internally, independent of external formats. It acts as a container for tags, shapes, tracks, and intervals.

Title: Internal Annotation Structure
```mermaid
classDiagram
    class AnnotationIR {
        +tags: list
        +shapes: list
        +tracks: list
        +intervals: list
        +dimension: DimensionType
        +add_tag(tag)
        +add_shape(shape)
        +add_track(track)
        +serialize()
        +slice(start, stop)
    }
    
    class TrackManager {
        +get_interpolated_shapes(track, start, stop, dimension)
    }

    AnnotationIR ..> TrackManager : uses for slicing/interpolation
```

The `AnnotationIR` supports both 2D and 3D dimensions [cvat/apps/dataset_manager/annotation.py:27-29](). It includes a `slice` method to extract annotations for specific frame ranges, which is critical for job-level exports [cvat/apps/dataset_manager/annotation.py:186-220]().

Sources: [cvat/apps/dataset_manager/annotation.py:26-81](), [cvat/apps/dataset_manager/annotation.py:186-220]()

### Data Binding Layer

This layer adapts CVAT's Django models to Datumaro's dataset interface.

- **`InstanceLabelData`**: Manages the mapping of label names and attributes between the database and import files [cvat/apps/dataset_manager/bindings.py:78-102]().
- **`CommonData`**: A base class providing common utilities for `TaskData`, `JobData`, and `ProjectData` [cvat/apps/dataset_manager/bindings.py:738-750]().
- **`CvatDataExtractor`**: Implements the Datumaro `DatasetBase` interface, allowing CVAT data to be treated as a native Datumaro dataset [cvat/apps/dataset_manager/bindings.py:1020-1030]().

Sources: [cvat/apps/dataset_manager/bindings.py:78-171](), [cvat/apps/dataset_manager/bindings.py:1020-1160]()

---

## Datumaro Integration

Datumaro is the core conversion engine. The integration relies on two primary flows:

1.  **Export**: The `CvatDataExtractor` iterates over CVAT frames, converting `AnnotationIR` objects into Datumaro `Annotation` types (e.g., `Bbox`, `Polygon`, `Points`) [cvat/apps/dataset_manager/bindings.py:1120-1160]().
2.  **Import**: The `import_dm_annotations` function takes a Datumaro dataset and populates a CVAT `instance_data` object (Task or Job) [cvat/apps/dataset_manager/bindings.py:148-160]().

### Format Detection
CVAT uses `detect_dataset` to automatically identify the format of uploaded files [cvat/apps/dataset_manager/bindings.py:88-100](). It utilizes the Datumaro `Environment` to scan for recognizable patterns in the uploaded archive.

Sources: [cvat/apps/dataset_manager/bindings.py:88-147](), [cvat/apps/dataset_manager/bindings.py:148-301]()

---

## Format Registry System

CVAT uses a registry to manage supported formats. Formats are registered using `@exporter` and `@importer` decorators [cvat/apps/dataset_manager/formats/registry.py:81-124]().

### Registry Structure
- **`EXPORT_FORMATS`**: A dictionary mapping display names to `Exporter` classes [cvat/apps/dataset_manager/formats/registry.py:68-69]().
- **`IMPORT_FORMATS`**: A dictionary mapping display names to `Importer` classes [cvat/apps/dataset_manager/formats/registry.py:103-104]().

### Example Registration (CVAT XML)
The CVAT native format is defined in `cvat/apps/dataset_manager/formats/cvat.py`. It registers importers and exporters for both images and video [cvat/apps/dataset_manager/formats/cvat.py:46-47]().

Sources: [cvat/apps/dataset_manager/formats/registry.py:68-124](), [cvat/apps/dataset_manager/formats/cvat.py:1-60]()

---

## Export Pipeline

The export process is primarily asynchronous to handle large datasets without blocking the web server.

### Export Request Flow
1.  **Request**: User triggers export via `views.export` [cvat/apps/dataset_manager/views.py:47]().
2.  **Locking**: The system uses `get_export_cache_lock` to prevent multiple concurrent exports of the same resource [cvat/apps/dataset_manager/util.py:150-160]().
3.  **Caching**: If a valid archive exists in the cache, it is returned immediately [cvat/apps/dataset_manager/views.py:50-70]().
4.  **Worker**: If not cached, an RQ job is enqueued. The worker calls `ProjectAnnotation.export` [cvat/apps/dataset_manager/project.py:148-168]() or `TaskAnnotation.export`.
5.  **Conversion**: The registered exporter uses `CvatDataExtractor` to feed data into Datumaro for file generation.

Sources: [cvat/apps/dataset_manager/views.py:47-74](), [cvat/apps/dataset_manager/util.py:150-189](), [cvat/apps/dataset_manager/project.py:148-168]()

---

## Import Pipeline

Imports allow users to upload annotations in standard formats like COCO or YOLO.

### Import Stages
1.  **Upload**: The file is received by `views.import_dataset` [cvat/apps/dataset_manager/views.py:119]().
2.  **Detection**: `detect_dataset` identifies the format [cvat/apps/dataset_manager/bindings.py:88]().
3.  **Validation**: `_validate_input_annotations` ensures the data matches the task dimensions and constraints (e.g., no tracks in Ground Truth tasks) [cvat/apps/dataset_manager/task.py:127-164]().
4.  **Transaction**: Annotations are saved within a database transaction to ensure atomicity [cvat/apps/dataset_manager/task.py:16-17]().

Sources: [cvat/apps/dataset_manager/views.py:119-140](), [cvat/apps/dataset_manager/task.py:127-164](), [cvat/apps/dataset_manager/bindings.py:88-147]()

---

## Supported Formats

CVAT supports a wide range of formats through its Datumaro integration.

| Format Category | Key Formats |
| :--- | :--- |
| **Native** | CVAT for Images, CVAT for Video |
| **Standard** | COCO, Pascal VOC, YOLO (multiple versions), LabelMe |
| **Tracking** | MOT, MOTS |
| **3D/Point Cloud** | KITTI, Datumaro 3D |
| **Specialized** | Cityscapes, CamVid, TFRecord, ICDAR |

Sources: [cvat/apps/dataset_manager/formats/registry.py:135-156](), [cvat/apps/dataset_manager/tests/test_rest_api_formats.py:69-84]()

---

## Key Implementation Details

### Cache Management
Exported archives are stored in a cache directory. A cron job `clear_export_cache` periodically removes old files based on a TTL [cvat/apps/dataset_manager/cron.py:39-40]().

### Error Handling
CVAT provides detailed error messages for import failures using `format_import_exception`, which unwraps exception chains to provide user-facing details [cvat/apps/dataset_manager/util.py:103-119]().

Sources: [cvat/apps/dataset_manager/util.py:103-119](), [cvat/apps/dataset_manager/cron.py:39-40]()

---

# Page: AI/ML Integration

# AI/ML Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [components/serverless/docker-compose.serverless.yml](components/serverless/docker-compose.serverless.yml)
- [cvat-canvas/src/typescript/interactionHandler.ts](cvat-canvas/src/typescript/interactionHandler.ts)
- [cvat-cli/src/cvat_cli/_internal/agent_driver.py](cvat-cli/src/cvat_cli/_internal/agent_driver.py)
- [cvat-cli/src/cvat_cli/_internal/agent_driver_detection.py](cvat-cli/src/cvat_cli/_internal/agent_driver_detection.py)
- [cvat-cli/src/cvat_cli/_internal/agent_driver_tracking.py](cvat-cli/src/cvat_cli/_internal/agent_driver_tracking.py)
- [cvat-cli/src/cvat_cli/_internal/commands_functions.py](cvat-cli/src/cvat_cli/_internal/commands_functions.py)
- [cvat-core/src/core-types.ts](cvat-core/src/core-types.ts)
- [cvat-core/src/lambda-manager.ts](cvat-core/src/lambda-manager.ts)
- [cvat-core/src/ml-model.ts](cvat-core/src/ml-model.ts)
- [cvat-core/src/object-utils.ts](cvat-core/src/object-utils.ts)
- [cvat-ui/plugins/sam/src/ts/index.tsx](cvat-ui/plugins/sam/src/ts/index.tsx)
- [cvat-ui/plugins/sam/src/ts/inference.worker.ts](cvat-ui/plugins/sam/src/ts/inference.worker.ts)
- [cvat-ui/src/actions/models-actions.ts](cvat-ui/src/actions/models-actions.ts)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/opencv-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/opencv-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/tools-control.tsx](cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/tools-control.tsx)
- [cvat-ui/src/components/annotation-page/standard-workspace/styles.scss](cvat-ui/src/components/annotation-page/standard-workspace/styles.scss)
- [cvat-ui/src/components/models-page/deployed-models-list.tsx](cvat-ui/src/components/models-page/deployed-models-list.tsx)
- [cvat-ui/src/components/models-page/empty-list.tsx](cvat-ui/src/components/models-page/empty-list.tsx)
- [cvat-ui/src/components/models-page/models-page.tsx](cvat-ui/src/components/models-page/models-page.tsx)
- [cvat-ui/src/components/models-page/styles.scss](cvat-ui/src/components/models-page/styles.scss)
- [cvat-ui/src/components/models-page/top-bar.tsx](cvat-ui/src/components/models-page/top-bar.tsx)
- [cvat-ui/src/components/tasks-page/empty-list.tsx](cvat-ui/src/components/tasks-page/empty-list.tsx)
- [cvat-ui/src/reducers/models-reducer.ts](cvat-ui/src/reducers/models-reducer.ts)
- [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts](cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts)
- [cvat/apps/dataset_manager/formats/transformations.py](cvat/apps/dataset_manager/formats/transformations.py)
- [cvat/apps/dataset_manager/tests/test_streaming_efficiency.py](cvat/apps/dataset_manager/tests/test_streaming_efficiency.py)
- [cvat/apps/dataset_manager/tests/utils.py](cvat/apps/dataset_manager/tests/utils.py)
- [cvat/apps/engine/tests/test_rest_api_3D.py](cvat/apps/engine/tests/test_rest_api_3D.py)
- [cvat/apps/engine/tests/utils.py](cvat/apps/engine/tests/utils.py)
- [cvat/apps/lambda_manager/tests/test_lambda.py](cvat/apps/lambda_manager/tests/test_lambda.py)
- [cvat/apps/lambda_manager/views.py](cvat/apps/lambda_manager/views.py)
- [dev/requirements.txt](dev/requirements.txt)
- [serverless/deploy_cpu.sh](serverless/deploy_cpu.sh)
- [serverless/deploy_gpu.sh](serverless/deploy_gpu.sh)
- [serverless/onnx/WongKinYiu/yolov7/nuclio/function-gpu.yaml](serverless/onnx/WongKinYiu/yolov7/nuclio/function-gpu.yaml)
- [serverless/onnx/WongKinYiu/yolov7/nuclio/function.yaml](serverless/onnx/WongKinYiu/yolov7/nuclio/function.yaml)
- [serverless/openvino/omz/public/mask_rcnn_inception_resnet_v2_atrous_coco/nuclio/function.yaml](serverless/openvino/omz/public/mask_rcnn_inception_resnet_v2_atrous_coco/nuclio/function.yaml)
- [serverless/pytorch/dschoerk/transt/nuclio/function-gpu.yaml](serverless/pytorch/dschoerk/transt/nuclio/function-gpu.yaml)
- [serverless/pytorch/dschoerk/transt/nuclio/function.yaml](serverless/pytorch/dschoerk/transt/nuclio/function.yaml)
- [serverless/pytorch/facebookresearch/detectron2/retinanet_r101/nuclio/function-gpu.yaml](serverless/pytorch/facebookresearch/detectron2/retinanet_r101/nuclio/function-gpu.yaml)
- [serverless/pytorch/facebookresearch/detectron2/retinanet_r101/nuclio/function.yaml](serverless/pytorch/facebookresearch/detectron2/retinanet_r101/nuclio/function.yaml)
- [serverless/pytorch/facebookresearch/sam/nuclio/function-gpu.yaml](serverless/pytorch/facebookresearch/sam/nuclio/function-gpu.yaml)
- [serverless/pytorch/facebookresearch/sam/nuclio/function.yaml](serverless/pytorch/facebookresearch/sam/nuclio/function.yaml)
- [serverless/pytorch/facebookresearch/sam/nuclio/main.py](serverless/pytorch/facebookresearch/sam/nuclio/main.py)
- [serverless/pytorch/facebookresearch/sam/nuclio/model_handler.py](serverless/pytorch/facebookresearch/sam/nuclio/model_handler.py)
- [serverless/pytorch/shiyinzhang/iog/nuclio/function.yaml](serverless/pytorch/shiyinzhang/iog/nuclio/function.yaml)
- [serverless/pytorch/shiyinzhang/iog/nuclio/main.py](serverless/pytorch/shiyinzhang/iog/nuclio/main.py)
- [serverless/pytorch/shiyinzhang/iog/nuclio/model_handler.py](serverless/pytorch/shiyinzhang/iog/nuclio/model_handler.py)
- [serverless/tensorflow/faster_rcnn_inception_v2_coco/nuclio/function-gpu.yaml](serverless/tensorflow/faster_rcnn_inception_v2_coco/nuclio/function-gpu.yaml)
- [serverless/tensorflow/faster_rcnn_inception_v2_coco/nuclio/function.yaml](serverless/tensorflow/faster_rcnn_inception_v2_coco/nuclio/function.yaml)
- [serverless/tensorflow/faster_rcnn_inception_v2_coco/nuclio/model_loader.py](serverless/tensorflow/faster_rcnn_inception_v2_coco/nuclio/model_loader.py)
- [site/content/en/docs/administration/community/advanced/installation_automatic_annotation.md](site/content/en/docs/administration/community/advanced/installation_automatic_annotation.md)
- [site/content/en/docs/getting_started/overview.md](site/content/en/docs/getting_started/overview.md)
- [site/content/en/docs/guides/serverless-tutorial.md](site/content/en/docs/guides/serverless-tutorial.md)

</details>



This document describes CVAT's AI/ML integration capabilities, which enable automated and semi-automated annotation through serverless functions (via Nuclio), client-side algorithms (via OpenCV.js), and the agent-based annotation system. The system supports detection, interactive segmentation, object tracking, and re-identification workflows.

For information about dataset import/export formats, see [Dataset Import/Export](3.3). For annotation management workflows, see [Annotation Management](3.2).

---

## Overview

CVAT integrates AI/ML models through three primary mechanisms:

| Integration Type      | Implementation          | Use Cases                                      | Execution Location   |
|----------------------|-------------------------|------------------------------------------------|---------------------|
| Serverless Functions  | Nuclio-hosted models    | Detectors, Interactors, Trackers, ReID         | Remote server       |
| Client-Side Algorithms| OpenCV.js in browser    | Intelligent Scissors, TrackerMIL, Image Filters| User's browser      |
| Native Agents         | SDK/CLI-based workers   | Custom model integration via Python            | External machine    |

Both systems convert model outputs to CVAT's annotation format through dedicated converters and support real-time feedback for interactive tools.

**Sources:** [cvat/apps/lambda_manager/views.py:74-116](), [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/tools-control.tsx:28-50]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Frontend (cvat-ui)"
        ToolsControl["ToolsControlComponent<br/>(tools-control.tsx)"]
        OpenCVControl["OpenCVControlComponent<br/>(opencv-control.tsx)"]
        Canvas["Canvas Interaction Handler"]
    end
    
    subgraph "Backend (cvat/apps/lambda_manager)"
        LambdaViews["Lambda Manager Views<br/>(views.py)"]
        LambdaGateway["LambdaGateway<br/>_http(), invoke()"]
        LambdaQueue["LambdaQueue<br/>Redis Queue Management"]
    end
    
    subgraph "External Services"
        Nuclio["Nuclio Serverless Platform<br/>NUCLIO_HOST:NUCLIO_PORT"]
        FunctionDet["Detector Functions<br/>(YOLO, Mask R-CNN)"]
        FunctionInt["Interactor Functions<br/>(SAM, f-BRS)"]
    end
    
    subgraph "Client-Side Libraries"
        OpenCVWrapper["openCVWrapper<br/>(opencv-wrapper.ts)"]
        IntelScissors["IntelligentScissors"]
        TrackerMIL["OpenCVTracker"]
    end
    
    subgraph "Result Processing"
        DetConverter["DetectionResultConverter<br/>convert()"]
        DetCollector["DetectionResultCollector<br/>submit()"]
    end
    
    ToolsControl -->|"call(taskId, model, data)"| LambdaViews
    LambdaViews -->|"invoke(func, payload)"| LambdaGateway
    LambdaGateway -->|"HTTP POST"| Nuclio
    
    Nuclio --> FunctionDet
    Nuclio --> FunctionInt
    
    FunctionDet -->|"raw detections"| DetConverter
    
    DetConverter -->|"CVAT format"| DetCollector
    DetCollector -->|"patch_task_data()"| DB[(PostgreSQL)]
    
    OpenCVControl -->|"init/run"| OpenCVWrapper
    OpenCVWrapper --> IntelScissors
    OpenCVWrapper --> TrackerMIL
    
    IntelScissors -->|"points"| Canvas
    TrackerMIL -->|"bbox"| Canvas
    Canvas -->|"createAnnotations()"| DB
```

**Sources:** [cvat/apps/lambda_manager/views.py:74-160](), [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/tools-control.tsx:91-148](), [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/opencv-control.tsx:80-120]()

---

## Serverless AI Functions (Nuclio)

### Function Types and Metadata

CVAT recognizes function types through Nuclio metadata annotations:

```mermaid
graph LR
    subgraph "Function Metadata Structure"
        FuncMeta["metadata.annotations"]
        FuncMeta --> Type["type: detector|interactor|tracker|reid"]
        FuncMeta --> Spec["spec: JSON label definitions"]
        FuncMeta --> Name["name: Display name"]
    end
    
    subgraph "Interactor Specific"
        IntMeta["min_pos_points: integer<br/>startswith_box: boolean"]
    end
    
    subgraph "Tracker Specific"
        TrkMeta["supported_shape_types: comma-separated"]
    end
    
    Type -->|"interactor"| IntMeta
    Type -->|"tracker"| TrkMeta
```

The `LambdaFunction` class in [cvat/apps/lambda_manager/views.py:167-294]() parses function metadata and validates requirements:

- **Labels**: Parsed from `spec` annotation as JSON.
- **Kind**: Mapped to `FunctionKind` enum (e.g., `detector`, `interactor`, `tracker`).
- **Tracker State**: Tracks state age using `TRACKER_STATE_MAX_AGE` (8 hours).

**Sources:** [cvat/apps/lambda_manager/views.py:167-294](), [cvat/apps/lambda_manager/models.py:13]()

### Lambda Gateway

The `LambdaGateway` class manages communication with Nuclio:

| Method        | Purpose                         | Configuration               |
|---------------|--------------------------------|-----------------------------|
| `list()`      | Retrieve all available functions| `GET /api/functions`         |
| `invoke()`    | Execute function               | Depends on `INVOKE_METHOD` |

**Invocation Methods:**

1. **Dashboard Method** (`_invoke_via_dashboard`):
   - Route: `POST /api/function_invocations`
   - Headers: `x-nuclio-function-name`, `x-nuclio-path` [cvat/apps/lambda_manager/views.py:139-145]().

2. **Direct Method** (`_invoke_directly`):
   - Route: `http://host.docker.internal:{func.port}` (inside docker) or `http://localhost:{func.port}` [cvat/apps/lambda_manager/views.py:147-160]().

**Sources:** [cvat/apps/lambda_manager/views.py:74-160]()

### Auto-annotation Queue System

For batch processing, the system uses Redis Queue (RQ) via `django_rq`.

1. **Enqueue** (`enqueue()`): Creates an RQ job with a `RequestId`.
2. **Execution** (`LambdaJob.__call__()`): Iterates through task frames, invokes functions, and collects results.
3. **Result Collection** (`DetectionResultCollector`): Accumulates shapes and tags, then submits via `PatchAction` [cvat/apps/lambda_manager/views.py:880-912]().

**Sources:** [cvat/apps/lambda_manager/views.py:53-57](), [cvat/apps/lambda_manager/views.py:880-912]()

---

## Client-Side AI (OpenCV.js)

### OpenCV Wrapper Architecture

The frontend `OpenCVWrapper` loads and manages OpenCV.js in the browser [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts:25-140]().

**Initialization Process:**

1. Fetch `opencv.js` from `config.OPENCV_PATH`.
2. Uses `Cache` API (if available) to store the library locally [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts:46-52]().
3. Injects script into DOM and awaits `onRuntimeInitialized`.
4. Exposes OpenCV APIs under namespaces like `contours`, `segmentation`, and `tracking`.

**Sources:** [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts:25-180]()

### Intelligent Scissors

The Intelligent Scissors tool provides interactive polygon segmentation.

- **Initialization**: `IntelligentScissorsImplementation` is created via `intelligentScissorsFactory` [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts:12-14]().
- **Interaction**: The `InteractionHandlerImpl` in `cvat-canvas` manages the drawing of points and box prompts [cvat-canvas/src/typescript/interactionHandler.ts:55-113]().
- **Simplification**: Uses `approxPolyDP` for polygon simplification based on user-defined accuracy [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/opencv-control.tsx:183-195]().

**Sources:** [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts:12-14](), [cvat-canvas/src/typescript/interactionHandler.ts:55-113](), [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/opencv-control.tsx:183-195]()

### TrackerMIL

Client-side tracking is implemented via `trackerMIL` [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts:15-23]().

- **Workflow**: A user draws a rectangle, which is then tracked across frames using `cv.TrackerMIL`.
- **Mapping**: `trackedRectangleMapper` ensures the resulting tracked points form a valid rectangle [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/tools-control.tsx:184-203]().

**Sources:** [cvat-ui/src/utils/opencv-wrapper/opencv-wrapper.ts:15-23](), [cvat-ui/src/components/annotation-page/standard-workspace/controls-side-bar/tools-control.tsx:184-203]()

---

## Agent-Based Annotation System

CVAT supports a "Native" function provider, allowing external agents to process requests [cvat-cli/src/cvat_cli/_internal/commands_functions.py:20-24]().

- **Native Functions**: Created via `FunctionCreateNative` with `provider: "native"` [cvat-cli/src/cvat_cli/_internal/commands_functions.py:51-57]().
- **Agent Runner**: The `run-agent` command starts a worker that polls CVAT for requests and executes them locally using a specified `function_loader` [cvat-cli/src/cvat_cli/_internal/commands_functions.py:100-127]().
- **Driver Classes**: Different drivers (e.g., detection, tracking) handle the specific requirements of each function kind [cvat-cli/src/cvat_cli/_internal/commands_functions.py:49-50]().

**Sources:** [cvat-cli/src/cvat_cli/_internal/commands_functions.py:20-127](), [cvat-cli/src/cvat_cli/_internal/agent.py:13-13]()

---

## Deployment and Models

### Serverless Directory

Models are defined in the `serverless/` directory, organized by framework and model name (e.g., `serverless/pytorch/facebookresearch/sam/`).

- **Nuclio Configuration**: Each model contains a `function.yaml` (CPU) or `function-gpu.yaml` defining the runtime environment, dependencies, and metadata.
- **Deployment Scripts**:
  - `serverless/deploy_cpu.sh`: Deploys models to CPU Nuclio containers.
  - `serverless/deploy_gpu.sh`: Deploys models to GPU-enabled Nuclio containers.
- **Docker Integration**: The `docker-compose.serverless.yml` adds the `nuclio` dashboard service and configures `cvat_server` with `CVAT_SERVERLESS: 1` [components/serverless/docker-compose.serverless.yml:1-30]().

**Sources:** [components/serverless/docker-compose.serverless.yml:1-30](), [serverless/deploy_cpu.sh](), [serverless/deploy_gpu.sh]()

### Detection Result Converter

Transforms raw model output into CVAT's internal format in [cvat/apps/lambda_manager/views.py:753-878]().

- **Labels**: Maps model labels to task labels using a provided mapping.
- **Shapes**: Supports `rectangle`, `polygon`, `polyline`, `points`, and `mask`.
- **Masks**: Converts bitmasks to RLE format using `datumaro.util.mask_tools.mask_to_rle` [cvat/apps/lambda_manager/views.py:843-851]().

**Sources:** [cvat/apps/lambda_manager/views.py:753-878](), [cvat/apps/lambda_manager/views.py:18-18]()

---

# Page: Quality Control

# Quality Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-core/src/server-request-types.ts](cvat-core/src/server-request-types.ts)
- [cvat-ui/src/base.scss](cvat-ui/src/base.scss)
- [cvat-ui/src/components/common/cvat-table.tsx](cvat-ui/src/components/common/cvat-table.tsx)
- [cvat-ui/src/components/common/styles.scss](cvat-ui/src/components/common/styles.scss)
- [cvat-ui/src/components/quality-control/quality-control-page.tsx](cvat-ui/src/components/quality-control/quality-control-page.tsx)
- [cvat-ui/src/components/quality-control/quality-settings-tab.tsx](cvat-ui/src/components/quality-control/quality-settings-tab.tsx)
- [cvat-ui/src/components/quality-control/styles.scss](cvat-ui/src/components/quality-control/styles.scss)
- [cvat-ui/src/components/quality-control/task-quality/allocation-table.tsx](cvat-ui/src/components/quality-control/task-quality/allocation-table.tsx)
- [cvat-ui/src/components/quality-control/task-quality/quality-magement-tab.tsx](cvat-ui/src/components/quality-control/task-quality/quality-magement-tab.tsx)
- [cvat/apps/iam/permissions.py](cvat/apps/iam/permissions.py)
- [cvat/apps/quality_control/models.py](cvat/apps/quality_control/models.py)
- [cvat/apps/quality_control/serializers.py](cvat/apps/quality_control/serializers.py)
- [cvat/apps/quality_control/views.py](cvat/apps/quality_control/views.py)
- [tests/cypress/e2e/actions_projects_models/case_114_backup_restore_project.js](tests/cypress/e2e/actions_projects_models/case_114_backup_restore_project.js)
- [tests/cypress/e2e/canvas3d_functionality/case_84_canvas3d_functionality_cuboid_redraw.js](tests/cypress/e2e/canvas3d_functionality/case_84_canvas3d_functionality_cuboid_redraw.js)
- [tests/cypress/e2e/canvas3d_functionality/case_86_canvas3d_functionality_move_image_button.js](tests/cypress/e2e/canvas3d_functionality/case_86_canvas3d_functionality_move_image_button.js)
- [tests/cypress/e2e/canvas3d_functionality/case_87_canvas3d_functionality_cuboid_delete.js](tests/cypress/e2e/canvas3d_functionality/case_87_canvas3d_functionality_cuboid_delete.js)
- [tests/cypress/e2e/canvas3d_functionality/case_88_canvas3d_functionality_save_job_remove_annotation.js](tests/cypress/e2e/canvas3d_functionality/case_88_canvas3d_functionality_save_job_remove_annotation.js)
- [tests/cypress/e2e/canvas3d_functionality/case_89_canvas3d_functionality_filters.js](tests/cypress/e2e/canvas3d_functionality/case_89_canvas3d_functionality_filters.js)
- [tests/cypress/e2e/canvas3d_functionality/case_93_canvas3d_functionality_export_dataset.js](tests/cypress/e2e/canvas3d_functionality/case_93_canvas3d_functionality_export_dataset.js)
- [tests/cypress/e2e/canvas3d_functionality_2/case_78_canvas3d_functionality_cuboid_label.js](tests/cypress/e2e/canvas3d_functionality_2/case_78_canvas3d_functionality_cuboid_label.js)
- [tests/cypress/e2e/features2/ground_truth_jobs.js](tests/cypress/e2e/features2/ground_truth_jobs.js)
- [tests/python/rest_api/test_quality_control.py](tests/python/rest_api/test_quality_control.py)
- [tests/python/shared/assets/quality_conflicts.json](tests/python/shared/assets/quality_conflicts.json)
- [tests/python/shared/assets/quality_reports.json](tests/python/shared/assets/quality_reports.json)
- [tests/python/shared/assets/quality_settings.json](tests/python/shared/assets/quality_settings.json)

</details>



Quality Control in CVAT provides a comprehensive framework to assess the quality and consistency of annotations by comparing different annotation sources, predominantly between ground truth (GT) annotations and user-created annotation jobs. This system identifies annotation discrepancies, generates detailed quality reports, calculates various metrics, and supports workflows involving multiple annotators to achieve consensus, enabling improved annotation accuracy and validation.

This page documents the internal implementation, data flow, algorithms, and APIs relevant to quality report generation, ground truth job management, honeypot validation, annotation comparison algorithms, metrics calculation, and the consensus workflow for multi-annotator agreement in CVAT.

---

## System Overview

The quality control subsystem integrates tightly with CVAT's core task and job management, annotation storage, and background processing frameworks. It provides APIs and background workers to generate quality reports, detect annotation conflicts, and calculate quality metrics.

### Main Components and Data Flow

Title: Quality Control System Components and Data Flow
```mermaid
graph TD
    User["User"] --> QualityAPI["QualityReportViewSet"]
    Task["Task"] --> GTJob["Job (type=ground_truth)"]
    Task --> RegJob["Job (type=annotation)"]
    
    QualityAPI --> QReportDB["QualityReport Model"]
    QReportDB --> ConflictsDB["AnnotationConflict Model"]
    
    GTJob --> JobDataProvider["JobData (annotation loading)"]
    RegJob --> JobDataProvider
    JobDataProvider --> Comparison["ComparisonReport (annotation comparison)"]
    Comparison --> QReportDB
    
    QSettings["QualitySettings Model"] --> ComparisonParams["Comparison Parameters"]
    ComparisonParams --> Comparison

    subgraph Background
        QualityAPI -.-> Queue["QualityReportQueueManager"]
        Queue --> Worker["Quality Report Worker"]
        Worker --> Comparison
        Worker --> QReportDB
    end
```

**Diagram: Quality Control System Components and Data Flow**

This workflow initiates when a user requests a quality report via the API. The report generation job is enqueued via `QualityReportQueueManager` [cvat/apps/quality_control/queue_manager.py:1-50]() and processed asynchronously. The system loads annotations from ground truth and validated jobs, applies configured comparison parameters from `QualitySettings`, performs annotation matching and conflict detection, computes metrics, and stores the results in `QualityReport` and `AnnotationConflict` models.

Sources: [cvat/apps/quality_control/models.py:96-232](), [cvat/apps/quality_control/views.py:140-348](), [cvat/apps/quality_control/queue_manager.py:1-50]()

---

## Data Model

Quality control data is persisted with the following primary models:

Title: Quality Control Entity Relationship
```mermaid
classDiagram
    class QualityReport {
        +int id
        +DateTime created_date
        +DateTime target_last_updated
        +DateTime? gt_last_updated
        +User? assignee
        +QualityReportTarget target
        +JSONField data
        +M2M parents
        +M2M children
    }
    
    class AnnotationConflict {
        +int id
        +QualityReport report
        +int frame
        +AnnotationConflictType type
        +AnnotationConflictSeverity severity
        +List~AnnotationId~ annotation_ids
    }
    
    class AnnotationId {
        +int obj_id
        +int job_id
        +AnnotationType type
        +ShapeType? shape_type
    }
    
    class QualitySettings {
        +int id
        +int? task_id
        +int? project_id
        +JsonLogicFilter job_filter
        +int max_validations_per_job
        +bool inherit
    }

    class QualityRequirement {
        +int id
        +str name
        +str annotation_type
        +str metric
        +float required_score
        +bool enabled
    }

    QualityReport "1" -- "*" AnnotationConflict : contains
    AnnotationConflict "1" -- "*" AnnotationId : references
    QualitySettings "1" -- "*" QualityRequirement : contains
    QualityReport "*" -- "0..1" QualitySettings : follows
```

These models structure the results of annotation comparisons, detected conflicts, and store configuration parameters for the comparison algorithms. `QualityRequirement` objects define specific thresholds for different annotation types (e.g., rectangles, skeletons) [cvat/apps/quality_control/models.py:341-360]().

Sources: [cvat/apps/quality_control/models.py:96-232](), [cvat/apps/quality_control/models.py:233-270](), [cvat/apps/quality_control/models.py:273-300](), [cvat/apps/quality_control/models.py:341-360]()

---

## Ground Truth Jobs

Ground truth jobs in CVAT represent reference annotations against which annotation jobs are validated. They are a core prerequisite for quality reports.

### Creation and Frame Selection

Ground truth jobs are created via the jobs API with a job `type` of `"ground_truth"` [cvat/apps/quality_control/models.py:97-99](). 

CVAT supports various frame selection methods for GT jobs:

Title: GT Job Frame Selection Logic
```mermaid
graph TD
    API["POST /api/jobs (type=ground_truth)"] --> FrameSelection["Frame Selection Method"]
    FrameSelection --> RandomUniform
    FrameSelection --> RandomPerJob
    FrameSelection --> Manual

    RandomUniform -->|params| FrameCount["frame_count"]
    RandomUniform --> FrameShare["frame_share"]

    RandomPerJob --> FramesPerJobCount["frames_per_job_count"]
    RandomPerJob --> FramesPerJobShare["frames_per_job_share"]

    Manual --> ManualFrames["frames=[List of frames]"]
```

- `random_uniform`: randomly selects a specified number or share of frames uniformly from the entire task.
- `random_per_job`: randomly selects frames per job for multi-job tasks.
- `manual`: user specifies exact frames.

Sources: [tests/python/rest_api/test_quality_control.py:25-31](), [cvat/apps/quality_control/models.py:96-105]()

---

## Quality Report Generation

Quality reports compare annotations from a ground truth job and one or multiple annotation jobs, detecting conflicts and calculating metrics.

### Creation Workflow

Title: Quality Report Async Generation Sequence
```mermaid
sequenceDiagram
    participant User
    participant QualityAPI as QualityReportViewSet
    participant QM as QualityReportQueueManager
    participant Worker as Quality Report Background Worker
    participant DB as Database

    User->>QualityAPI: POST /api/quality/reports (task_id/project_id)
    QualityAPI->>QM: Enqueue report generation job
    QM->>QualityAPI: rq_id
    QualityAPI->>User: 202 Accepted {rq_id}

    note over QM,Worker: RQ Worker picks up task

    Worker->>DB: Load GT and annotation jobs
    Worker->>Worker: Run Comparison Algorithms
    Worker->>DB: Save QualityReport & AnnotationConflicts

    User->>QualityAPI: GET /api/quality/reports?rq_id=...
    QualityAPI->>User: 200 OK (Report Details)
```

Reports can be requested by task or project via the API. Processing is done using an asynchronous queuing system handled by `QualityReportQueueManager` [cvat/apps/quality_control/views.py:260-280]().

Sources: [cvat/apps/quality_control/views.py:140-348](), [cvat/apps/quality_control/queue_manager.py:1-50]()

---

## Comparison Algorithms and Metrics

### Annotation Matching Algorithm

Annotations from ground truth and checked jobs are matched using spatial overlap and other attributes. The system constructs cost matrices based primarily on IoU (Intersection over Union) for shapes and specialized matching for points using OKS (Object Keypoint Similarity).

### Annotation Conflicts

Quality reports identify annotation conflicts, categorized into types and severities:

| Conflict Type | Severity | Description |
|---------------|----------|-------------|
| `missing_annotation` | `error` | Annotation exists in GT but missing in job |
| `extra_annotation` | `error` | Annotation exists in job but missing in GT |
| `mismatching_label` | `error` | Labels differ between matched annotations |
| `mismatching_attributes`| `error` | Attribute values differ |
| `covered_annotation` | `error` | Annotation fully covered by others |

Sources: [cvat/apps/quality_control/models.py:30-45](), [cvat/apps/quality_control/models.py:233-270]()

### Quality Metrics

The system calculates multiple metrics defined in `QualityTargetMetricType` [cvat/apps/quality_control/models.py:83-93]():
- **Accuracy**: Fraction of correctly annotated objects.
- **Precision**: Fraction of correct annotations over all annotations.
- **Recall**: Fraction of correctly annotated objects over all ground truth objects.

These are serialized into the report summary [cvat/apps/quality_control/serializers.py:158-183]().

---

## Permissions and Access Control

Access to quality control features enforces CVAT’s RBAC model using `OpenPolicyAgentPermission` [cvat/apps/iam/permissions.py:105-145]().

Specific permission classes for quality control include:
- `AnnotationConflictPermission` [cvat/apps/quality_control/permissions.py:44]()
- `QualityReportPermission` [cvat/apps/quality_control/permissions.py:45]()
- `QualityRequirementPermission` [cvat/apps/quality_control/permissions.py:46]()
- `QualitySettingPermission` [cvat/apps/quality_control/permissions.py:47]()

Sources: [cvat/apps/quality_control/views.py:43-49](), [cvat/apps/iam/permissions.py:105-228]()

---

## Key Classes and Functions

### `QualityReportViewSet` [cvat/apps/quality_control/views.py:140-348]()
Handles REST API operations for quality reports. It supports filtering by `task_id`, `project_id`, and `parent_id`.

### `QualityConflictsViewSet` [cvat/apps/quality_control/views.py:67-134]()
Provides an interface to list and filter detected annotation conflicts. It allows filtering by `report_id`, `frame`, `severity`, and `type`.

### `QualitySettingsSerializer` [cvat/apps/quality_control/serializers.py:365-410]()
Handles serialization of quality settings, including the `job_filter` which uses `JsonLogicFilter` to determine which jobs are subject to quality validation [cvat/apps/quality_control/serializers.py:368]().

### `QualityRequirementSerializer` [cvat/apps/quality_control/serializers.py:275-316]()
Manages the specific requirements for a quality check, including `iou_threshold`, `oks_sigma`, and `required_score`.

Sources: [cvat/apps/quality_control/views.py:67-348](), [cvat/apps/quality_control/serializers.py:275-410]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-sdk/cvat_sdk/__init__.py](cvat-sdk/cvat_sdk/__init__.py)
- [cvat-sdk/cvat_sdk/core/__init__.py](cvat-sdk/cvat_sdk/core/__init__.py)
- [cvat-sdk/cvat_sdk/core/auth.py](cvat-sdk/cvat_sdk/core/auth.py)
- [cvat-sdk/cvat_sdk/core/exceptions.py](cvat-sdk/cvat_sdk/core/exceptions.py)
- [cvat-sdk/cvat_sdk/core/utils.py](cvat-sdk/cvat_sdk/core/utils.py)
- [cvat/apps/access_tokens/permissions.py](cvat/apps/access_tokens/permissions.py)
- [cvat/apps/consensus/permissions.py](cvat/apps/consensus/permissions.py)
- [cvat/apps/engine/permissions.py](cvat/apps/engine/permissions.py)
- [cvat/apps/events/permissions.py](cvat/apps/events/permissions.py)
- [cvat/apps/events/signals.py](cvat/apps/events/signals.py)
- [cvat/apps/iam/apps.py](cvat/apps/iam/apps.py)
- [cvat/apps/iam/permissions.py](cvat/apps/iam/permissions.py)
- [cvat/apps/iam/serializers.py](cvat/apps/iam/serializers.py)
- [cvat/apps/iam/signals.py](cvat/apps/iam/signals.py)
- [cvat/apps/iam/tests/test_rest_api.py](cvat/apps/iam/tests/test_rest_api.py)
- [cvat/apps/iam/urls.py](cvat/apps/iam/urls.py)
- [cvat/apps/iam/utils.py](cvat/apps/iam/utils.py)
- [cvat/apps/iam/views.py](cvat/apps/iam/views.py)
- [cvat/apps/lambda_manager/permissions.py](cvat/apps/lambda_manager/permissions.py)
- [cvat/apps/log_viewer/permissions.py](cvat/apps/log_viewer/permissions.py)
- [cvat/apps/organizations/apps.py](cvat/apps/organizations/apps.py)
- [cvat/apps/organizations/default_settings.py](cvat/apps/organizations/default_settings.py)
- [cvat/apps/organizations/models.py](cvat/apps/organizations/models.py)
- [cvat/apps/organizations/permissions.py](cvat/apps/organizations/permissions.py)
- [cvat/apps/organizations/rules/organizations.rego](cvat/apps/organizations/rules/organizations.rego)
- [cvat/apps/organizations/rules/tests/generators/organizations_test.gen.rego.py](cvat/apps/organizations/rules/tests/generators/organizations_test.gen.rego.py)
- [cvat/apps/organizations/serializers.py](cvat/apps/organizations/serializers.py)
- [cvat/apps/organizations/tests/__init__.py](cvat/apps/organizations/tests/__init__.py)
- [cvat/apps/organizations/tests/test_rest_api.py](cvat/apps/organizations/tests/test_rest_api.py)
- [cvat/apps/quality_control/models.py](cvat/apps/quality_control/models.py)
- [cvat/apps/quality_control/permissions.py](cvat/apps/quality_control/permissions.py)
- [cvat/apps/quality_control/serializers.py](cvat/apps/quality_control/serializers.py)
- [cvat/apps/quality_control/views.py](cvat/apps/quality_control/views.py)
- [cvat/apps/webhooks/permissions.py](cvat/apps/webhooks/permissions.py)
- [tests/python/rest_api/test_quality_control.py](tests/python/rest_api/test_quality_control.py)
- [tests/python/rest_api/test_server.py](tests/python/rest_api/test_server.py)
- [tests/python/sdk/test_auth_helpers.py](tests/python/sdk/test_auth_helpers.py)
- [tests/python/sdk/test_auth_store.py](tests/python/sdk/test_auth_store.py)
- [tests/python/shared/assets/quality_conflicts.json](tests/python/shared/assets/quality_conflicts.json)
- [tests/python/shared/assets/quality_reports.json](tests/python/shared/assets/quality_reports.json)
- [tests/python/shared/assets/quality_settings.json](tests/python/shared/assets/quality_settings.json)

</details>



This page documents CVAT's authentication and authorization system, encompassing authentication methods (session, token, basic, SAML/SSO), the integration of the Open Policy Agent (OPA) for policy-based authorization, Rego policy rules, the permission system, and organization-based access control. It covers details around access tokens and IAM views as well.

---

## Overview

CVAT implements a layered security model combining multiple authentication methods, organization-based multi-tenancy, and fine-grained, policy-driven authorization through Open Policy Agent (OPA).

Core layers:

1.  **Authentication Layer**: Verifies user identity using multiple interchangeable methods.
2.  **IAM Context Layer**: Builds the authorization context including user privileges, organization membership, and roles [cvat/apps/iam/permissions.py:84-95]().
3.  **Authorization Layer**: Requests policy decisions from OPA based on the IAM context and the resource in question [cvat/apps/iam/permissions.py:217-236]().
4.  **Data Filtering Layer**: Filters queryset results enforced at the database level based on authorization filters [cvat/apps/iam/permissions.py:238-270]().

Organization-based RBAC is enforced throughout the system, ensuring proper user isolation within tenant organizations [cvat/apps/iam/permissions.py:72-79]().

---

## Authentication Methods

### Supported Authentication Schemes

CVAT supports four main authentication methods used interchangeably depending on client type and use case:

| Method | Header or Cookie Format | Use Case | Status |
| :--- | :--- | :--- | :--- |
| Session Authentication | Cookie: `sessionid=<value>` | Browser UI | Active |
| Access Token Authentication | `Authorization: Token <token>` | API clients, SDK, CLI | Active |
| Token Authentication (Deprecated) | `Authorization: Token <token>` | Legacy token system | Deprecated |
| Basic Authentication | `Authorization: Basic <credentials>` | Simple scripts, testing | Active |

#### Authentication Flow

```mermaid
flowchart TB
    Client["Client Request"]
    AuthMiddleware["Django Authentication Middleware"]
    SessionAuth["Session Authentication"]
    AccessTokenAuth["Access Token Authentication"]
    BasicAuth["Basic Authentication"]
    AuthenticatedUser["Authenticated User"]
    Unauthorized["401 Unauthorized"]
    
    Client --> AuthMiddleware
    AuthMiddleware --> SessionAuth
    SessionAuth -->|Valid| AuthenticatedUser
    SessionAuth -->|Invalid| AccessTokenAuth
    AccessTokenAuth -->|Valid| AuthenticatedUser
    AccessTokenAuth -->|Invalid| BasicAuth
    BasicAuth -->|Valid| AuthenticatedUser
    BasicAuth -->|Invalid| Unauthorized
    
    AuthenticatedUser --> IAMContextBuilder["build_iam_context()"]
```

**Sources:** [cvat/apps/iam/permissions.py:84-103](), [cvat/apps/iam/views.py:32-75]()

---

### Session Authentication

*   Utilizes Django's session framework.
*   Used primarily for the web UI.
*   Login endpoint: `POST /api/auth/login`, handled by `LoginViewEx` [cvat/apps/iam/views.py:32-75]().
*   Logout endpoint: `POST /api/auth/logout`.
*   If email verification is mandatory, `LoginViewEx` will check `has_verified_email(user)` and send a verification email if needed [cvat/apps/iam/views.py:62-69]().

**Sources:** [cvat/apps/iam/views.py:32-75]()

---

### Access Token Authentication

*   Supports Personal Access Tokens (PAT) with metadata.
*   Managed via `cvat/apps/access_tokens/` (ViewSets and Permissions).
*   Tokens can be passed in HTTP headers: `Authorization: Token <token>`.
*   The CVAT SDK manages these via `AuthStore` and `ProfileEntry` [cvat-sdk/cvat_sdk/core/auth.py:42-54]().
*   SDK uses `AccessTokenCredentials` to encapsulate the token [cvat-sdk/cvat_sdk/core/client.py:25-25]().

#### SDK Auth Store Logic
The SDK persists authentication details in `auth.json` [cvat-sdk/cvat_sdk/core/auth.py:79-81]().

```mermaid
flowchart LR
    subgraph SDK_Space ["cvat-sdk"]
        AuthStore["AuthStore class"]
        ProfileEntry["ProfileEntry class"]
        GetAuthPath["get_auth_store_path()"]
    end
    subgraph Filesystem
        AuthFile["auth.json"]
    end
    
    AuthStore -->|loads/saves| AuthFile
    ProfileEntry -->|data model| AuthStore
    GetAuthPath -->|defines| AuthFile
```

**Sources:** [cvat-sdk/cvat_sdk/core/auth.py:42-81](), [tests/python/sdk/test_auth_store.py:11-24]()

---

## Authorization Architecture

### Open Policy Agent (OPA) Integration

CVAT delegates authorization to OPA via the `OpenPolicyAgentPermission` abstract base class [cvat/apps/iam/permissions.py:105-145]().

#### OPA Interaction Diagram

```mermaid
flowchart TB
    subgraph CVAT_Backend ["cvat/apps/iam"]
        OPA_Perm["OpenPolicyAgentPermission"]
        CheckAccess["check_access()"]
        GetPayload["get_opa_payload()"]
    end
    
    subgraph OPA_Service ["OPA Engine"]
        RegoPolicies["Rego Rules"]
        Decision["Allow/Deny Result"]
    end
    
    CheckAccess -->|HTTP POST| OPA_Service
    GetPayload -->|JSON Input| CheckAccess
    OPA_Service --> Decision
```

**Sources:** [cvat/apps/iam/permissions.py:105-236]()

### IAM Context

The `IamContext` is a dictionary describing the authenticated user's identity and organizational role [cvat/apps/iam/permissions.py:81-81]().

#### IAM Context Structure
The context is built by `build_iam_context` [cvat/apps/iam/permissions.py:84-95]():
*   `user_id`: ID of the authenticated user.
*   `group_name`: Global privilege (e.g., admin, user).
*   `org_id`: ID of the current organization.
*   `org_role`: Role of the user within the organization (e.g., owner, maintainer, worker).

**Sources:** [cvat/apps/iam/permissions.py:84-95]()

---

### Permission Scopes and Enforcement

Scopes define the specific action being performed. For example, `UserPermission` defines scopes like `list`, `view`, `update`, `delete` [cvat/apps/engine/permissions.py:153-160]().

#### Scope Resolution
Scopes are resolved based on the DRF ViewSet action [cvat/apps/engine/permissions.py:180-186]():

| Action | Resolved Scope |
| :--- | :--- |
| `list` | `list` |
| `retrieve` | `view` |
| `partial_update` | `update` |
| `destroy` | `delete` |

**Sources:** [cvat/apps/engine/permissions.py:177-208]()

---

## Permission Evaluation Flow

When a request hits a ViewSet, the `OpenPolicyAgentPermission.check_access()` method is called [cvat/apps/iam/permissions.py:217-236]().

1.  **Build Payload**: `get_opa_payload()` constructs the JSON input [cvat/apps/iam/permissions.py:173-181]().
2.  **OPA Request**: A POST request is sent to the OPA URL (e.g., `settings.IAM_OPA_DATA_URL + "/users/allow"`) [cvat/apps/engine/permissions.py:175-175]().
3.  **Process Result**: The response contains a boolean `allow` and optional `reasons` [cvat/apps/iam/permissions.py:222-226]().

### Data Filtering (QuerySet)
For list views, OPA returns a filter expression instead of a simple boolean [cvat/apps/iam/permissions.py:238-270](). This is processed by `OpenPolicyAgentPermission.filter()` to apply Django `Q` objects to the queryset [cvat/apps/iam/permissions.py:257-268]().

**Sources:** [cvat/apps/iam/permissions.py:217-270]()

---

## Organization-Based Access Control

Organizations provide multi-tenancy. Access to resources (Projects, Tasks, Jobs) is restricted based on the user's `Membership` in an `Organization` [cvat/apps/organizations/models.py:53-75]().

### Organization Permissions Logic
The function `get_organization` determines which organization a resource belongs to [cvat/apps/iam/permissions.py:39-69]():
1.  If the object is an `Organization`, it is returned directly.
2.  Otherwise, it checks `obj.organization_id`.
3.  If no object is provided, it defaults to `request.iam_context["organization"]`.

### Membership Roles
Roles are defined in the `Membership` model [cvat/apps/organizations/models.py:54-62]():
*   `owner`
*   `maintainer`
*   `supervisor`
*   `worker`

**Sources:** [cvat/apps/iam/permissions.py:39-79](), [cvat/apps/organizations/models.py:53-75]()

---

## Quality Control Permissions Example

Quality control features (Reports, Conflicts, Settings) use specific OPA permission classes:
*   `QualityReportPermission`
*   `AnnotationConflictPermission`
*   `QualitySettingPermission`

These classes define scopes such as `view`, `list`, and `update` [cvat/apps/quality_control/views.py:43-49](). For instance, `QualityConflictsViewSet` uses `AnnotationConflictPermission` to filter conflicts based on whether they belong to a Job, Task, or Project report [cvat/apps/quality_control/views.py:84-129]().

**Sources:** [cvat/apps/quality_control/views.py:84-134](), [cvat/apps/quality_control/permissions.py:1-50]()

---

## Implementation Reference

### Key Classes and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `OpenPolicyAgentPermission` | `cvat/apps/iam/permissions.py:105` | Abstract base for OPA integration. |
| `build_iam_context` | `cvat/apps/iam/permissions.py:84` | Generates context for OPA. |
| `get_organization` | `cvat/apps/iam/permissions.py:39` | Resolves org for a given resource. |
| `AuthStore` | `cvat-sdk/cvat_sdk/core/auth.py:197` | SDK-side persistence for auth. |
| `LoginViewEx` | `cvat/apps/iam/views.py:32` | Extended login with email verification. |

**Sources:** [cvat/apps/iam/permissions.py:39-105](), [cvat-sdk/cvat_sdk/core/auth.py:197-197](), [cvat/apps/iam/views.py:32-32]()

---

# Page: Background Jobs and Workers

# Background Jobs and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-core/src/event.ts](cvat-core/src/event.ts)
- [cvat-core/src/logger.ts](cvat-core/src/logger.ts)
- [cvat-ui/src/utils/event-recorder.ts](cvat-ui/src/utils/event-recorder.ts)
- [cvat/apps/dataset_manager/views.py](cvat/apps/dataset_manager/views.py)
- [cvat/apps/engine/background.py](cvat/apps/engine/background.py)
- [cvat/apps/engine/filters.py](cvat/apps/engine/filters.py)
- [cvat/apps/engine/location.py](cvat/apps/engine/location.py)
- [cvat/apps/engine/mixins.py](cvat/apps/engine/mixins.py)
- [cvat/apps/engine/rq.py](cvat/apps/engine/rq.py)
- [cvat/apps/engine/signals.py](cvat/apps/engine/signals.py)
- [cvat/apps/engine/view_utils.py](cvat/apps/engine/view_utils.py)
- [cvat/apps/events/cache.py](cvat/apps/events/cache.py)
- [cvat/apps/events/const.py](cvat/apps/events/const.py)
- [cvat/apps/events/event.py](cvat/apps/events/event.py)
- [cvat/apps/events/export.py](cvat/apps/events/export.py)
- [cvat/apps/events/handlers.py](cvat/apps/events/handlers.py)
- [cvat/apps/events/serializers.py](cvat/apps/events/serializers.py)
- [cvat/apps/events/tests/test_events.py](cvat/apps/events/tests/test_events.py)
- [cvat/apps/events/utils.py](cvat/apps/events/utils.py)
- [cvat/apps/events/views.py](cvat/apps/events/views.py)
- [cvat/apps/iam/filters.py](cvat/apps/iam/filters.py)
- [cvat/apps/iam/rules/tests/generate_tests.py](cvat/apps/iam/rules/tests/generate_tests.py)
- [cvat/apps/iam/schema.py](cvat/apps/iam/schema.py)
- [cvat/apps/lambda_manager/rq.py](cvat/apps/lambda_manager/rq.py)
- [cvat/apps/organizations/views.py](cvat/apps/organizations/views.py)
- [cvat/apps/profiler.py](cvat/apps/profiler.py)
- [cvat/apps/quality_control/apps.py](cvat/apps/quality_control/apps.py)
- [cvat/apps/quality_control/default_settings.py](cvat/apps/quality_control/default_settings.py)
- [cvat/apps/quality_control/signals.py](cvat/apps/quality_control/signals.py)
- [cvat/apps/quality_control/urls.py](cvat/apps/quality_control/urls.py)
- [cvat/apps/webhooks/dispatch.py](cvat/apps/webhooks/dispatch.py)
- [cvat/apps/webhooks/event_type.py](cvat/apps/webhooks/event_type.py)
- [cvat/apps/webhooks/signals.py](cvat/apps/webhooks/signals.py)
- [cvat/apps/webhooks/utils.py](cvat/apps/webhooks/utils.py)
- [cvat/apps/webhooks/views.py](cvat/apps/webhooks/views.py)
- [cvat/asgi.py](cvat/asgi.py)
- [cvat/rqworker.py](cvat/rqworker.py)
- [cvat/utils/http.py](cvat/utils/http.py)
- [cvat/utils/remote_debugger.py](cvat/utils/remote_debugger.py)
- [cvat/utils/version.py](cvat/utils/version.py)
- [manage.py](manage.py)

</details>



## Purpose and Scope

This page documents the architecture and implementation details of CVAT's background job processing system, which relies on Redis Queue (RQ) for managing asynchronous and long-running operations. It covers the Redis queue setup, worker types including export, import, chunks, annotation, quality, consensus, and webhooks, as well as the lifecycle of background jobs. Additionally, it explains the handling of asynchronous requests and the role of the `redis_handler` Django app for unified request status management.

## System Architecture

The job processing system follows a typical producer-consumer model using Redis as a broker and persistent store for job messages and results. The Django backend enqueues jobs, while dedicated worker processes (running as separate Docker containers/services) consume and execute them. Redis holds the job queue and stores the results with configurable TTL.

Workers are specialized by functionality and listen on one or more distinct queues to segregate job types and optimize resource usage.

### System Components Diagram

```mermaid
graph TB
    subgraph "Django Application Servers"
        API["Django REST API<br/>ViewSets"]
        Enqueuer["django_rq.get_queue().enqueue()"]
    end

    subgraph "Redis In-Memory Database"
        RQ["Redis Queue (RQ)<br/>Job Broker & Storage"]
        Results["Stored Job Results<br/>with TTL"]
    end

    subgraph "Worker Processes (cvat/rqworker.py)"
        WorkerExport["Worker Export<br/>'export' queue"]
        WorkerImport["Worker Import<br/>'import' queue"]
        WorkerChunks["Worker Chunks<br/>'chunks' queue"]
        WorkerAnnotation["Worker Annotation<br/>'annotation' queue"]
        WorkerQuality["Worker Quality Reports<br/>'quality_reports' queue"]
        WorkerConsensus["Worker Consensus<br/>'consensus' queue"]
        WorkerWebhooks["Worker Webhooks<br/>'webhooks' queue"]
        WorkerUtils["Worker Utils<br/>'notifications' & 'cleaning'"]
    end

    subgraph "Storage Layer"
        PostgreSQL[("PostgreSQL<br/>Metadata DB")]
        FileSystem["File System Storage<br/>(e.g. /home/django/data)"]
    end

    API --> Enqueuer
    Enqueuer --> RQ

    RQ --> WorkerExport
    RQ --> WorkerImport
    RQ --> WorkerChunks
    RQ --> WorkerAnnotation
    RQ --> WorkerQuality
    RQ --> WorkerConsensus
    RQ --> WorkerWebhooks
    RQ --> WorkerUtils

    WorkerExport --> Results
    WorkerImport --> Results
    WorkerChunks --> Results
    WorkerAnnotation --> Results
    WorkerQuality --> Results
    WorkerConsensus --> Results
    WorkerWebhooks --> Results
    WorkerUtils --> Results

    WorkerExport --> PostgreSQL
    WorkerImport --> PostgreSQL
    WorkerAnnotation --> PostgreSQL
    WorkerQuality --> PostgreSQL
    WorkerConsensus --> PostgreSQL

    WorkerExport --> FileSystem
    WorkerImport --> FileSystem
    WorkerChunks --> FileSystem

    WorkerWebhooks -.HTTP POST.-> External["External Webhook Endpoints"]
```

**Sources:** [cvat/rqworker.py:1-60](), [cvat/apps/engine/background.py:92-160]()

## Redis Queues and Queue Configuration

CVAT defines multiple named Redis queues, each dedicated to specific job types. This segregation allows tailored worker configuration per queue depending on expected task duration and priority.

### Queue Types and Properties

| Queue Name        | Purpose                                     | Timeout Default  | Request ID Class |
|-------------------|---------------------------------------------|------------------|------------------|
| `import`          | Dataset and Backup Import                    | 4 hours          | `ImportRequestId` |
| `export`          | Dataset and Backup Export                    | 4 hours          | `ExportRequestId` |
| `annotation`      | Auto-annotation (serverless functions)      | 24 hours         | N/A              |
| `webhooks`        | Webhook delivery for events                  | 1 hour           | N/A              |
| `notifications`   | User notifications and status updates       | 1 hour           | N/A              |
| `quality_reports` | Quality control report generation            | 1 hour           | `QualityRequestId`|
| `cleaning`        | Periodic cleanup and cron jobs                | 2 hours          | N/A              |
| `chunks`          | Media chunk generation (video/imagesets)    | 5 minutes        | N/A              |
| `consensus`       | Merging annotations consensus workflow      | 1 hour           | `ConsensusRequestId`|

### Queues Enum Definition

The application uses the `CVAT_QUEUES` enumeration to reference specific queues programmatically.

```python
class CVAT_QUEUES(Enum):
    IMPORT_DATA = "import"
    EXPORT_DATA = "export"
    AUTO_ANNOTATION = "annotation"
    WEBHOOKS = "webhooks"
    NOTIFICATIONS = "notifications"
    QUALITY_REPORTS = "quality_reports"
    CLEANING = "cleaning"
    CHUNKS = "chunks"
    CONSENSUS = "consensus"
```

**Sources:** [cvat/apps/engine/background.py:169-169](), [cvat/apps/dataset_manager/views.py:98-98](), [cvat/apps/engine/mixins.py:161-161]()

## Worker Process Architecture

Workers are launched via `manage.py rqworker`. Each worker type is typically isolated in its own container to manage resource limits independently.

### Worker Startup
The startup script `cvat/rqworker.py` initializes the environment, including remote debugging support, before starting the RQ worker process.

```python
# Simplified startup logic from cvat/rqworker.py
def main():
    # ... setup remote debugger ...
    # ... setup sentry ...
    execute_from_command_line([sys.argv[0], "rqworker"] + sys.argv[1:])
```

**Sources:** [cvat/rqworker.py:46-60]()

## Job Lifecycle and Metadata

CVAT uses custom metadata classes to track job details beyond standard RQ features, such as user information and request context.

### Metadata Classes
- `BaseRQMeta`: Base class for storing user and request info [cvat/apps/engine/rq.py:31-31]().
- `ExportRQMeta`: Extends base meta for export operations, including result URLs and filenames [cvat/apps/engine/rq.py:61-61]().
- `RQMetaWithFailureInfo`: Provides structured error reporting for failed jobs [cvat/apps/engine/rq.py:22-22]().

### Job State Transition

```mermaid
stateDiagram-v2
    [*] --> Queued: enqueue()
    Queued --> Started: Worker picks up
    Started --> Finished: Success
    Started --> Failed: Exception raised
    Failed --> Queued: retry_current_rq_job()
    Finished --> [*]: Result in Redis
```

**Sources:** [cvat/apps/dataset_manager/views.py:87-121](), [cvat/apps/engine/background.py:124-127]()

## Specialized Worker Operations

### Export Worker (`export` queue)
Handled by `BaseResourceExporter`. It manages dataset and backup generation. It uses `get_export_cache_lock` to prevent race conditions during file generation [cvat/apps/engine/background.py:145-147]().

### Import Worker (`import` queue)
Handles resource imports. It uses `ImportRequestId` to track progress and `import_resource_with_clean_up_after` to ensure temporary files are removed after processing [cvat/apps/engine/background.py:62-63]().

### Webhooks Worker (`webhooks` queue)
Dispatched via `batch_add_webhooks_to_queue` [cvat/apps/webhooks/signals.py:151-154](). It processes event triggers like `project:update` or `task:create` and delivers them to external URLs [cvat/apps/webhooks/signals.py:38-45]().

### Cleaning Worker (`cleaning` queue)
Executes `clear_import_cache` to remove expired uploaded files [cvat/apps/engine/mixins.py:167-170]().

## Async Request Handling

CVAT provides a unified way to handle long-running requests via the `redis_handler` app.

### Request Status API
When a client starts an operation (e.g., dataset export), the server returns an `rq_id`. The client then polls `/api/requests/{rq_id}`.

### Code Entity Association Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["Async Request Status"]
        Exp["Dataset Export"]
        Imp["Dataset Import"]
    end

    subgraph "Code Entity Space"
        Serializer["RqIdSerializer (redis_handler/serializers.py)"]
        Exporter["BaseResourceExporter (engine/background.py)"]
        Manager["AbstractRequestManager (redis_handler/background.py)"]
        Meta["ExportRQMeta (engine/rq.py)"]
    end

    Req --> Serializer
    Exp --> Exporter
    Imp --> Manager
    Exporter --> Meta
```

**Sources:** [cvat/apps/redis_handler/serializers.py:35-35](), [cvat/apps/engine/background.py:92-92](), [cvat/apps/engine/rq.py:61-61]()

## Events and Logging

The `cvat.apps.events` app records background job activities. 

### RQ Exception Handling
Exceptions in background jobs are caught and recorded using `record_server_event` [cvat/apps/events/handlers.py:57-57](). The `get_user` and `get_request` functions extract context from the `rq.job.Job` instance even when running outside a standard HTTP request context [cvat/apps/events/handlers.py:120-136]().

### Data Flow for Event Recording

```mermaid
graph TD
    Worker["RQ Worker"]
    Job["rq.job.Job"]
    Meta["BaseRQMeta"]
    Handler["cvat.apps.events.handlers"]
    ClickHouse[("ClickHouse (events)")]

    Worker -->|fails| Job
    Handler -->|extracts user/req| Meta
    Job -->|contains| Meta
    Handler -->|record_server_event| ClickHouse
```

**Sources:** [cvat/apps/events/handlers.py:120-161](), [cvat/apps/events/event.py:62-69]()

## Error Handling and Retries

CVAT implements specialized retry logic for background tasks, particularly for export operations that might encounter file locks.

### Retry Logic
The `retry_current_rq_job` function in `cvat/apps/dataset_manager/views.py` allows a job to re-enqueue itself with a delay if a resource is temporarily locked [cvat/apps/dataset_manager/views.py:87-121]().

### Cleanup Mixin
The `UploadMixin` ensures that if an upload fails or is abandoned, a cleaning job is scheduled to remove the temporary files [cvat/apps/engine/mixins.py:165-173]().

**Sources:** [cvat/apps/dataset_manager/views.py:87-121](), [cvat/apps/engine/mixins.py:165-173]()

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat/__init__.py](cvat/__init__.py)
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
- [cvat/schema.yml](cvat/schema.yml)
- [cvat/settings/base.py](cvat/settings/base.py)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



## Purpose and Scope

This document outlines the multi-tier data storage architecture employed by CVAT, focusing on the key systems for persistence, caching, and analytics. It introduces the main components involved in storing task and annotation metadata, ephemeral cache, media files, and analytics data, and describes their primary roles and interactions.

This is a high-level overview intended as the parent page for the detailed storage subsystem documentation. For deeper insights, please refer to the linked child pages:

- [Database Architecture](#4.1) — PostgreSQL schema, Django ORM models, migrations, and data querying strategies across key CVAT apps like `engine`, `iam`, and `organizations`.
- [Caching Strategy](#4.2) — Redis in-memory cache, Kvrocks persistent cache, chunk caching mechanisms, and the `redis_handler` migration system.
- [Storage Systems](#4.3) — Local and cloud file storage (S3/Azure/GCS), media processing workflows, manifest management, and DICOM utilities.
- [Analytics and Events](#4.4) — ClickHouse OLAP database, event log ingestion via Vector, Grafana dashboards, and the `events` app signal/handler architecture.

The data layer forms the backend’s foundation, supporting the entire annotation workflow, responsive UI operations, asynchronous jobs, and data analytics.

## Architecture Overview

CVAT leverages a multi-tiered data storage paradigm to balance access performance, data durability, and scalability. The storage layers serve distinct data types and access patterns optimized for their usage scenarios:

| Tier       | System            | Role                                         | Access Latency | Persistence Model                |
|------------|-------------------|----------------------------------------------|----------------|---------------------------------|
| Hot Cache  | Redis (cvat_redis_inmem)  | Session data, RQ job queues, distributed locks | Sub-millisecond | Snapshots + AOF durability |
| Warm Cache | Kvrocks (cvat_redis_ondisk) | Video chunk and compressed frame cache        | ~100 milliseconds | Disk-backed persistent cache |
| Persistent Storage | PostgreSQL (cvat_db)      | Metadata, annotations, user and org data       | Milliseconds | ACID-compliant relational DB |
| Analytics  | ClickHouse (cvat_clickhouse) | Event logs, metrics, user activity data        | Batch / OLAP | Columnar MergeTree engine |

**Sources:** [docker-compose.yml:8-38](), [cvat/settings/base.py:111-151]()

### Storage Architecture Diagram

The following diagram maps the high-level storage tiers to their respective service containers and roles within the CVAT environment.

```mermaid
graph TB
    subgraph "Application Layer"
        DjangoServer["Django Backend (cvat_server)"]
        BackgroundWorkers["Background Workers (cvat_worker_*)"]
    end
    
    subgraph "Hot Tier - In-Memory Cache"
        RedisInMem["Redis In-Memory<br/>Container: cvat_redis_inmem<br/>Port: 6379"]
    end
    
    subgraph "Warm Tier - Persistent Cache"
        KvrocksCache["Kvrocks On-Disk Cache<br/>Container: cvat_redis_ondisk<br/>Port: 6666"]
    end
    
    subgraph "Persistent Storage - PostgreSQL"
        PostgresDB["PostgreSQL 15<br/>Container: cvat_db<br/>Port: 5432<br/>Database: cvat"]
    end
    
    subgraph "Analytics Tier - OLAP Database"
        ClickHouseDB["ClickHouse<br/>Container: cvat_clickhouse<br/>Port: 8123"]
        VectorCollector["Vector Log Collector<br/>Container: vector<br/>Port: 8282"]
    end
    
    subgraph "File Storage Volumes"
        DataVolume["cvat_data<br/>(/home/django/data)"]
        KeysVolume["cvat_keys<br/>(/home/django/keys)"]
        LogsVolume["cvat_logs<br/>(/home/django/logs)"]
    end
    
    DjangoServer -->|Session & RQ Jobs| RedisInMem
    DjangoServer -->|Chunk Cache| KvrocksCache
    DjangoServer -->|Metadata ORM| PostgresDB
    DjangoServer -->|Event Logging| VectorCollector
    DjangoServer -->|Media Files| DataVolume
    
    BackgroundWorkers -->|Consume Jobs| RedisInMem
    BackgroundWorkers -->|Store Video Chunks| KvrocksCache
    BackgroundWorkers -->|Save Annotations| PostgresDB
    
    VectorCollector -->|Insert Events| ClickHouseDB
```

**Sources:** [docker-compose.yml:41-84](), [docker-compose.yml:331-343]()

## Storage Components

### Redis In-Memory Cache (`cvat_redis_inmem`)

Redis serves as the hot, in-memory cache supporting low-latency storage for ephemeral data critical to user sessions and task coordination:

- **Session management:** Stores Django authentication sessions.
- **Job queues:** Implements `django_rq` for background task metadata and statuses [cvat/settings/base.py:118]().
- **Distributed locking:** Coordinates annotation concurrency and media extraction.

Redis is configured with automatic periodic snapshots every 60 seconds (if >100 keys changed) and enables Append Only File (AOF) for durability [docker-compose.yml:54-66]().

**Sources:** [docker-compose.yml:54-66](), [cvat/settings/base.py:118]()

### Kvrocks Persistent Cache (`cvat_redis_ondisk`)

Kvrocks is a Redis-compatible, on-disk key-value store used primarily for caching video chunks and compressed images. It bridges the gap between volatile RAM cache and slower persistent storage.

- **Chunk Caching:** Stores extracted video chunks to avoid re-extraction overhead [cvat/apps/engine/cache.py:50-55]().
- **Compaction:** Configured with a daily cron job (`0 3 * * *`) to reclaim disk space [docker-compose.yml:82-84]().

**Sources:** [docker-compose.yml:68-84](), [cvat/apps/engine/cache.py:50-55]()

### PostgreSQL Database (`cvat_db`)

PostgreSQL is the authoritative relational database housing structured metadata.

- **Models:** Implements Django ORM models defined in `cvat/apps/engine/models.py`, `cvat/apps/iam/models.py`, and `cvat/apps/organizations/models.py`.
- **Integrity:** Ensures data consistency for complex relationships between Projects, Tasks, Jobs, and Annotations [cvat/apps/engine/models.py:71-91]().
- **Default Config:** Uses `postgres:15-alpine` image with a default database named `cvat` [docker-compose.yml:41-52]().

**Sources:** [cvat/apps/engine/models.py:71-91](), [docker-compose.yml:41-52]()

### ClickHouse Analytics Database (`cvat_clickhouse`)

ClickHouse supports analytic workloads by storing event logs in a columnar store optimized for rapid queries over large data volumes.

- **Event Ingestion:** Receives logs from the `vector` service, which collects logs from the Django server and workers [docker-compose.yml:18-20]().
- **OLAP:** Optimized for calculating metrics and generating quality reports [cvat/apps/quality_control/models.py]().

**Sources:** [docker-compose.yml:331-343](), [docker-compose.yml:18-20]()

## Data Flow Patterns

### Chunk Cache and Worker Interaction

When a user requests a frame, the system checks the `MediaCache`. If the chunk is missing, an asynchronous job is enqueued in Redis for a worker to process.

```mermaid
sequenceDiagram
    participant UI as "UI Client"
    participant API as "Django API"
    participant KV as "Kvrocks Cache"
    participant RQ as "Redis Queue"
    participant W as "Chunk Worker"
    
    UI->>API: GET /api/jobs/{id}/data?number=0
    API->>KV: Check chunk_0 exists
    alt Cache Hit
        KV-->>API: Return chunk data
        API-->>UI: 200 OK (Frame Data)
    else Cache Miss
        API->>RQ: Enqueue chunk extraction job
        API-->>UI: 202 Accepted (In Progress)
        RQ->>W: Process TaskMedia
        W->>KV: Save extracted chunk
        W->>RQ: Mark complete
    end
```

**Sources:** [cvat/apps/engine/views.py:50-55](), [cvat/apps/engine/background.py:49]()

## Volume Management

| Volume Name     | Mount Path                 | Purpose                                 |
|-----------------|----------------------------|-----------------------------------------|
| `cvat_db`       | `/var/lib/postgresql/data` | PostgreSQL persistent data              |
| `cvat_data`     | `/home/django/data`        | Uploaded media, task files, exports     |
| `cvat_keys`     | `/home/django/keys`        | `secret_key.py` and cloud storage keys  |
| `cvat_logs`     | `/home/django/logs`        | Application log files                   |
| `cvat_cache_db` | `/var/lib/kvrocks`         | Persistent chunk cache files            |

**Sources:** [docker-compose.yml:49-50](), [docker-compose.yml:113-116](), [docker-compose.yml:78-79]()

---

For details, see:
- [Database Architecture](#4.1)
- [Caching Strategy](#4.2)
- [Storage Systems](#4.3)
- [Analytics and Events](#4.4)

---

# Page: Database Architecture

# Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat/apps/engine/backup.py](cvat/apps/engine/backup.py)
- [cvat/apps/engine/cache.py](cvat/apps/engine/cache.py)
- [cvat/apps/engine/cloud_provider.py](cvat/apps/engine/cloud_provider.py)
- [cvat/apps/engine/frame_provider.py](cvat/apps/engine/frame_provider.py)
- [cvat/apps/engine/media_extractors.py](cvat/apps/engine/media_extractors.py)
- [cvat/apps/engine/migrations/0070_add_job_type_created_date.py](cvat/apps/engine/migrations/0070_add_job_type_created_date.py)
- [cvat/apps/engine/models.py](cvat/apps/engine/models.py)
- [cvat/apps/engine/serializers.py](cvat/apps/engine/serializers.py)
- [cvat/apps/engine/task.py](cvat/apps/engine/task.py)
- [cvat/apps/engine/tests/test_rest_api.py](cvat/apps/engine/tests/test_rest_api.py)
- [cvat/apps/engine/utils.py](cvat/apps/engine/utils.py)
- [cvat/apps/engine/views.py](cvat/apps/engine/views.py)
- [cvat/apps/quality_control/migrations/0001_initial.py](cvat/apps/quality_control/migrations/0001_initial.py)
- [cvat/apps/webhooks/models.py](cvat/apps/webhooks/models.py)
- [cvat/apps/webhooks/serializers.py](cvat/apps/webhooks/serializers.py)
- [cvat/settings/base.py](cvat/settings/base.py)
- [tests/python/rest_api/test_cloud_storages.py](tests/python/rest_api/test_cloud_storages.py)
- [tests/python/rest_api/test_invitations.py](tests/python/rest_api/test_invitations.py)
- [tests/python/rest_api/test_issues.py](tests/python/rest_api/test_issues.py)
- [tests/python/rest_api/test_labels.py](tests/python/rest_api/test_labels.py)
- [tests/python/rest_api/test_memberships.py](tests/python/rest_api/test_memberships.py)
- [tests/python/rest_api/test_organizations.py](tests/python/rest_api/test_organizations.py)
- [tests/python/rest_api/test_webhooks.py](tests/python/rest_api/test_webhooks.py)
- [tests/python/rest_api/test_webhooks_sender.py](tests/python/rest_api/test_webhooks_sender.py)
- [tests/python/shared/assets/webhooks.json](tests/python/shared/assets/webhooks.json)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



This document describes the PostgreSQL database schema, Django ORM models, and database query patterns used in CVAT. For information about caching systems (Redis and Kvrocks), see [Caching Strategy](4.2). For analytics database (ClickHouse), see [Analytics and Events](4.4). For file storage systems, see [Storage Systems](4.3).

## Overview

CVAT uses **PostgreSQL** as its primary relational database to store metadata, user information, project/task structures, annotations, and application state. The database is accessed through **Django ORM**, which provides an abstraction layer for database operations, migrations, and query optimization.

The database handles:
- User accounts, authentication, and authorization data.
- Organization and project hierarchies.
- Task and job metadata and lifecycle management.
- Annotation data (shapes, tracks, tags, attributes).
- Cloud storage configurations.
- Webhooks, issues, and comments.
- Quality control and validation settings.

Sources: [cvat/apps/engine/models.py:1-270](), [cvat/settings/base.py:111-151](), [cvat/apps/engine/views.py:71-91]()

## Database Technology Stack

```mermaid
graph TB
    subgraph "Application Layer"
        DjangoORM["Django ORM Layer<br/>cvat.apps.engine.models"]
        DRFSerializers["DRF Serializers<br/>cvat.apps.engine.serializers"]
    end

    subgraph "Database Layer"
        PGConn["PostgreSQL Connection Pool<br/>Configured via DATABASES setting"]
        PostgreSQL["PostgreSQL 15<br/>Container: cvat_db<br/>Port: 5432"]
    end

    subgraph "Configuration"
        EnvVars["Environment Variables<br/>CVAT_POSTGRES_HOST, POSTGRES_USER, POSTGRES_DB"]
        DjangoSettings["Django Settings<br/>cvat/settings/base.py"]
    end

    DjangoORM --> DRFSerializers
    DjangoORM --> PGConn
    PGConn --> PostgreSQL
    EnvVars --> DjangoSettings
    DjangoSettings --> PGConn
```

- PostgreSQL is the default database engine defined in `INSTALLED_APPS` via `django.contrib.db` [cvat/settings/base.py:111-151]().
- Database connections are managed by Django with settings for host, port, and credentials usually injected via environment variables [cvat/settings/base.py:35-40]().
- The `DEFAULT_AUTO_FIELD` is set to `django.db.models.AutoField` [cvat/settings/base.py:110-110]().

Sources: [cvat/settings/base.py:110-151]()

## Core Data Model

### Entity Hierarchy

CVAT's database schema follows a hierarchical organization structure reflecting real-world usage:

```mermaid
graph TB
    User["User<br/>cvat.apps.iam.models.User"]
    Organization["Organization<br/>cvat.apps.organizations.models.Organization"]
    Project["Project<br/>cvat.apps.engine.models.Project"]
    Task["Task<br/>cvat.apps.engine.models.Task"]
    Segment["Segment<br/>cvat.apps.engine.models.Segment"]
    Job["Job<br/>cvat.apps.engine.models.Job"]
    Data["Data<br/>cvat.apps.engine.models.Data"]
    Label["Label<br/>cvat.apps.engine.models.Label"]
    AttributeSpec["AttributeSpec<br/>cvat.apps.engine.models.AttributeSpec"]
    CloudStorage["CloudStorage<br/>cvat.apps.engine.models.CloudStorage"]

    User -->|Owns/Assigned| Organization
    Organization -->|1:N| Project
    Organization -->|1:N| Task
    Organization -->|1:N| CloudStorage
    Project -->|1:N| Task
    Project -->|1:N| Label
    Task -->|1:1| Data
    Task -->|1:N| Segment
    Segment -->|1:N| Job
    Task -->|1:N| Label
    Label -->|1:N| AttributeSpec
    CloudStorage -->|Linked to| Task
    CloudStorage -->|Linked to| Project
```

Sources: [cvat/apps/engine/models.py:301-815](), [cvat/apps/engine/models.py:900-1100]()

### Primary Models

#### User and Organization

| Model | Table | Purpose | Key Fields |
| :--- | :--- | :--- | :--- |
| `User` | `iam_user` | Custom User model | `id`, `username`, `email`, `groups` [cvat/apps/iam/models.py]() |
| `Organization` | `organizations_organization` | Multi-tenant org | `id`, `slug`, `name`, `owner` [cvat/apps/organizations/models.py]() |

Sources: [cvat/settings/base.py:153-153](), [cvat/apps/engine/serializers.py:66-68]()

#### Project, Task, and Job

```mermaid
erDiagram
    PROJECT {
        int id PK
        string name
        int owner_id FK
        int assignee_id FK
        int organization_id FK
        datetime created_date
        datetime updated_date
    }

    TASK {
        int id PK
        string name
        int owner_id FK
        int project_id FK
        int data_id FK
        int segment_size
        int overlap
        string mode
    }

    DATA {
        int id PK
        int size
        int image_quality
        string storage_method
        string storage
        string sorting_method
    }

    SEGMENT {
        int id PK
        int task_id FK
        int start_frame
        int stop_frame
        string type
    }

    JOB {
        int id PK
        int segment_id FK
        int assignee_id FK
        string stage
        string state
        string type
    }

    PROJECT ||--o{ TASK : "contains"
    TASK ||--|| DATA : "has"
    TASK ||--o{ SEGMENT : "divided_into"
    SEGMENT ||--o{ JOB : "contains"
```

- **Data**: Manages media metadata and storage references [cvat/apps/engine/models.py:432-516]().
- **Job**: The unit of work. It can be of type `ANNOTATION`, `GROUND_TRUTH`, or `CONSENSUS_REPLICA` [cvat/apps/engine/models.py:187-198]().
- **Stage/State**: Tracks progress using `StageChoice` (annotation, validation, acceptance) and `StateChoice` (new, in progress, completed, rejected) [cvat/apps/engine/models.py:108-134]().

Sources: [cvat/apps/engine/models.py:301-815]()

#### Labels and Annotations

Labels are defined at the Project or Task level. They support complex structures including attributes and skeletons.

- `Label`: Defines the name and type (rectangle, polygon, skeleton, etc.) [cvat/apps/engine/models.py:900-980]().
- `AttributeSpec`: Defines properties for labels (text, number, checkbox) [cvat/apps/engine/models.py:1030-1070]().
- `Skeleton`: Contains the SVG structure for pose estimation labels [cvat/apps/engine/models.py:1100-1120]().

Sources: [cvat/apps/engine/models.py:83-107](), [cvat/apps/engine/models.py:900-1120]()

#### Quality Control and Consensus

- `QualityReport`: Stores results of quality validation [cvat/apps/quality_control/models.py]().
- `ConsensusSettings`: Configuration for merging multiple annotator outputs [cvat/apps/consensus/models.py]().
- `JobType`: Includes `CONSENSUS_REPLICA` for multi-annotator workflows [cvat/apps/engine/models.py:190-191]().

Sources: [cvat/apps/engine/models.py:187-198](), [cvat/settings/base.py:146-148]()

## Django ORM Architecture

### Model Organization

CVAT separates concerns into specialized Django apps:

- `cvat.apps.engine`: Core domain (Task, Job, Data, Label) [cvat/apps/engine/models.py]().
- `cvat.apps.iam`: Identity and Access Management [cvat/apps/iam/models.py]().
- `cvat.apps.organizations`: Multi-tenancy [cvat/apps/organizations/models.py]().
- `cvat.apps.webhooks`: External integrations [cvat/apps/webhooks/models.py]().
- `cvat.apps.events`: Persistent event logs [cvat/apps/events/models.py]().

Sources: [cvat/settings/base.py:137-151]()

### Query Optimization Patterns

CVAT uses `Prefetch` and `select_related` to minimize database hits (N+1 problem).

- **Prefetching**: Used in ViewSets to load labels, attributes, and sub-jobs in a single query [cvat/apps/engine/views.py:25-26]().
- **Bulk Operations**: `bulk_create` is used for generating large numbers of segments and jobs [cvat/apps/engine/task.py:218-220](). The batch size is configurable via `CVAT_DEFAULT_DB_BULK_CREATE_BATCH_SIZE` (default 5000) [cvat/settings/base.py:158-158]().

Sources: [cvat/apps/engine/views.py:25-26](), [cvat/settings/base.py:158-158](), [cvat/apps/engine/task.py:205-220]()

### Transaction Management

Atomic transactions ensure data integrity during complex operations like task creation or annotation import.

- **Task Creation**: Wrapped in `transaction.atomic` to ensure `Data`, `Task`, `Segment`, and `Job` records are created together [cvat/apps/engine/task.py:25-25]().
- **Annotation Updates**: Use transactions to maintain consistency between shapes and tracks [cvat/apps/engine/views.py:25-25]().

Sources: [cvat/apps/engine/task.py:25-25](), [cvat/apps/engine/views.py:25-25]()

## Database Migrations

CVAT uses standard Django migrations to manage schema changes.
- Migrations are located in `cvat/apps/<app_name>/migrations/`.
- Custom fields like `FloatArrayField` and `IntArrayField` handle array storage in PostgreSQL [cvat/apps/engine/models.py:213-252]().
- `SafeCharField` ensures strings do not exceed database limits [cvat/apps/engine/models.py:43-49]().

Sources: [cvat/apps/engine/models.py:43-49](), [cvat/apps/engine/models.py:213-252]()

## Bridging System Concepts to Code Entities

### Natural Language to Code Entity Space: Annotations

```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Annotation Project"]
        B["Annotation Task"]
        C["Work Unit"]
        D["Media Source"]
    end

    subgraph "Code Entity (cvat.apps.engine.models)"
        A --- Project["Project"]
        B --- Task["Task"]
        C --- Job["Job"]
        D --- Data["Data"]
    end

    subgraph "Implementation Details"
        Project --- ProjectViewSet["views.ProjectViewSet"]
        Task --- TaskViewSet["views.TaskViewSet"]
        Job --- JobViewSet["views.JobViewSet"]
        Data --- DataSerializer["serializers.DataSerializer"]
    end
```

Sources: [cvat/apps/engine/models.py:301-815](), [cvat/apps/engine/views.py:188-189](), [cvat/apps/engine/serializers.py:122-143]()

### Natural Language to Code Entity Space: Infrastructure

```mermaid
graph LR
    subgraph "Natural Language Concept"
        Auth["Authentication"]
        Webhook["Event Trigger"]
        Cloud["Remote Storage"]
        Quality["Accuracy Check"]
    end

    subgraph "Code Entity"
        Auth --- User["iam.models.User"]
        Webhook --- WebhookModel["webhooks.models.Webhook"]
        Cloud --- CloudStorage["engine.models.CloudStorage"]
        Quality --- QualityReport["quality_control.models.QualityReport"]
    end

    subgraph "Code Reference"
        User --- AccessToken["access_tokens.models.AccessToken"]
        WebhookModel --- WebhookSerializer["webhooks.serializers.WebhookSerializer"]
        CloudStorage --- CloudStorageClient["engine.cloud_provider.CloudStorageClient"]
    end
```

Sources: [cvat/apps/engine/models.py:734-780](), [cvat/apps/engine/cloud_provider.py:155-156](), [cvat/settings/base.py:137-151]()

## Summary of Major App Models

| App | Key Models | Role |
| :--- | :--- | :--- |
| **engine** | `Project`, `Task`, `Job`, `Label`, `Data`, `CloudStorage` | Core annotation lifecycle and media management [cvat/apps/engine/models.py](). |
| **iam** | `User` | Authentication and authorization [cvat/apps/iam/models.py](). |
| **organizations** | `Organization`, `Membership`, `Invitation` | Multi-tenant workspace management [cvat/apps/organizations/models.py](). |
| **quality_control** | `QualityReport`, `QualitySettings` | Automated quality metrics and GT management [cvat/apps/quality_control/models.py](). |
| **consensus** | `ConsensusSettings` | Multi-annotator agreement logic [cvat/apps/consensus/models.py](). |
| **events** | `Event` | Audit trail and analytics events [cvat/apps/events/models.py](). |
| **webhooks** | `Webhook`, `WebhookDelivery` | Outbound event notifications [cvat/apps/webhooks/models.py](). |

Sources: [cvat/settings/base.py:137-151](), [cvat/apps/engine/models.py:1-1500]()

---

# Page: Caching Strategy

# Caching Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-core/src/event.ts](cvat-core/src/event.ts)
- [cvat-core/src/logger.ts](cvat-core/src/logger.ts)
- [cvat-ui/src/utils/event-recorder.ts](cvat-ui/src/utils/event-recorder.ts)
- [cvat/apps/engine/backup.py](cvat/apps/engine/backup.py)
- [cvat/apps/engine/cache.py](cvat/apps/engine/cache.py)
- [cvat/apps/engine/cloud_provider.py](cvat/apps/engine/cloud_provider.py)
- [cvat/apps/engine/frame_provider.py](cvat/apps/engine/frame_provider.py)
- [cvat/apps/engine/media_extractors.py](cvat/apps/engine/media_extractors.py)
- [cvat/apps/engine/models.py](cvat/apps/engine/models.py)
- [cvat/apps/engine/rq.py](cvat/apps/engine/rq.py)
- [cvat/apps/engine/serializers.py](cvat/apps/engine/serializers.py)
- [cvat/apps/engine/signals.py](cvat/apps/engine/signals.py)
- [cvat/apps/engine/task.py](cvat/apps/engine/task.py)
- [cvat/apps/engine/tests/test_rest_api.py](cvat/apps/engine/tests/test_rest_api.py)
- [cvat/apps/engine/utils.py](cvat/apps/engine/utils.py)
- [cvat/apps/engine/views.py](cvat/apps/engine/views.py)
- [cvat/apps/events/cache.py](cvat/apps/events/cache.py)
- [cvat/apps/events/const.py](cvat/apps/events/const.py)
- [cvat/apps/events/event.py](cvat/apps/events/event.py)
- [cvat/apps/events/export.py](cvat/apps/events/export.py)
- [cvat/apps/events/handlers.py](cvat/apps/events/handlers.py)
- [cvat/apps/events/tests/test_events.py](cvat/apps/events/tests/test_events.py)
- [cvat/apps/events/utils.py](cvat/apps/events/utils.py)
- [cvat/apps/iam/filters.py](cvat/apps/iam/filters.py)
- [cvat/apps/iam/rules/tests/generate_tests.py](cvat/apps/iam/rules/tests/generate_tests.py)
- [cvat/apps/iam/schema.py](cvat/apps/iam/schema.py)
- [cvat/apps/lambda_manager/rq.py](cvat/apps/lambda_manager/rq.py)
- [cvat/apps/webhooks/dispatch.py](cvat/apps/webhooks/dispatch.py)
- [cvat/apps/webhooks/utils.py](cvat/apps/webhooks/utils.py)
- [cvat/settings/base.py](cvat/settings/base.py)
- [helm-chart/.helmignore](helm-chart/.helmignore)
- [helm-chart/templates/cvat_kvrocks/kvrocks_volumeattributeclass.yaml](helm-chart/templates/cvat_kvrocks/kvrocks_volumeattributeclass.yaml)
- [helm-chart/templates/cvat_kvrocks/secret.yml](helm-chart/templates/cvat_kvrocks/secret.yml)
- [helm-chart/templates/cvat_kvrocks/service.yml](helm-chart/templates/cvat_kvrocks/service.yml)
- [helm-chart/templates/cvat_kvrocks/statefulset.yml](helm-chart/templates/cvat_kvrocks/statefulset.yml)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



## Purpose and Scope

This document details the caching strategy utilized in CVAT to optimize media data processing, access, and delivery. It focuses on the following main aspects:

- **Redis in-memory cache** usage for ephemeral metadata, job tracking, and distributed locks.
- **Kvrocks persistent cache** for durable storage of large media chunks.
- **Chunk caching mechanism** for video/image data using background workers.
- **Cache invalidation strategies** ensuring data freshness via timestamp validation.
- **Redis handler system** for managing RQ job states and migration coordination.

This page is a technical leaf-level document complementing the broader data layer documentation.

---

## Multi-Tier Cache Architecture Overview

CVAT employs a multi-tier caching approach to balance fast access, data size, and durability needs.

### Data Flow Diagram
The following diagram illustrates how a request for media data (a "chunk") flows through the system, hitting various cache tiers before falling back to cold storage.

```mermaid
graph TB
    subgraph "Client Layer"
        Client["REST API Client<br/>(e.g. GET /api/jobs/{id}/data)"]
    end

    subgraph "Code Entity Space: Frame Provider"
        FP["TaskFrameProvider / JobFrameProvider<br/>(cvat/apps/engine/media_io/frame_provider.py)"]
    end

    subgraph "Code Entity Space: Cache Management"
        MC["MediaCache Class<br/>(cvat/apps/engine/cache.py)"]
        Redis["Redis (In-Memory)<br/>(django.core.cache.caches['default'])"]
        Kvrocks["Kvrocks (On-Disk)<br/>(django.core.cache.caches['media'])"]
    end

    subgraph "Storage Tier"
        Disk["Original Media Storage<br/>(Data.get_data_dirname())"]
    end

    Client --> FP
    FP --> MC
    MC -->|1. Check metadata/locks| Redis
    MC -->|2. Lookup chunk bytes| Kvrocks
    MC -->|3. Fallback/Generate| Disk
```

Sources: [cvat/apps/engine/cache.py:192-200](), [cvat/apps/engine/media_io/frame_provider.py:64-68](), [cvat/settings/base.py:286-296]()

---

## Redis In-Memory Cache

Redis in-memory operates as the hot-tier cache layer hosting fast-access volatile data.

### Configuration and Databases
CVAT utilizes separate logical databases (or cache aliases) to prevent interference between system-level job tracking and application-level caching.

| Component | Django Cache Alias | Backend | Purpose |
| :--- | :--- | :--- | :--- |
| **RQ Jobs** | `default` | `django_redis.cache.RedisCache` | Background job metadata (RQ), status, and heartbeats. |
| **Media Metadata** | `media` | `django_redis.cache.RedisCache` | Distributed locks and preview caching. |

### Distributed Locking
To prevent "cache stampedes" (multiple workers generating the same chunk simultaneously), CVAT uses `redis.lock.Lock` via `get_rq_lock_for_job`.

```python
# cvat/apps/engine/cache.py:103-122
with get_rq_lock_for_job(queue, rq_job_id):
    rq_job = queue.fetch_job(rq_job_id)
    if not rq_job:
        rq_job = queue.enqueue(...)
```

Sources: [cvat/apps/engine/cache.py:103-122](), [cvat/apps/engine/utils.py:207-218](), [cvat/settings/base.py:286-296]()

---

## Kvrocks Persistent Cache

Kvrocks is a Redis-compatible persistent storage engine based on RocksDB. In CVAT, it is primarily used for storing large binary chunks that would exceed RAM capacity.

### Key Characteristics
- **Persistence:** Unlike standard Redis, data is stored on disk (SSD recommended).
- **Scale:** Can store terabytes of chunk data, limited only by volume size.
- **Compaction:** RocksDB background compaction reclaims space from deleted or updated chunks.

### Usage in MediaCache
The `MediaCache` class interacts with Kvrocks via the `media` cache alias. It enforces a maximum item size to ensure the cache remains performant.

Sources: [cvat/apps/engine/cache.py:192-200](), [cvat/apps/engine/cache.py:70-72](), [cvat/settings/base.py:286-296]()

---

## Chunk Caching Implementation

Chunks are the fundamental unit of media delivery in CVAT. A chunk contains a fixed number of frames (defined by `Data.chunk_size`).

### Background Generation Flow
When a chunk is requested but not found in the Kvrocks cache, a background job is enqueued.

```mermaid
sequenceDiagram
    participant MC as MediaCache
    participant RQ as Redis Queue (RQ)
    participant Worker as Background Worker
    participant Writer as ChunkWriter (Zip/Mpeg4)
    participant KV as Kvrocks

    MC->>RQ: enqueue_create_chunk_job(rq_job_id)
    RQ->>Worker: process job
    Worker->>Writer: prepare_chunk()
    Writer-->>Worker: chunk_bytes
    Worker->>KV: put_chunk(key, chunk_bytes)
    MC->>MC: wait_for_rq_job()
    MC->>KV: get_chunk(key)
```

### Chunk Writers
CVAT uses different writers based on the media type and requested quality:
- **`ZipCompressedChunkWriter`**: Used for images, stores frames as compressed JPEGs in a ZIP. [cvat/apps/engine/media_extractors.py:42-43]()
- **`Mpeg4CompressedChunkWriter`**: Used for video, stores segments as compressed MP4 files. [cvat/apps/engine/media_extractors.py:38-39]()

Sources: [cvat/apps/engine/cache.py:94-122](), [cvat/apps/engine/cache.py:125-139](), [cvat/apps/engine/media_extractors.py:38-43]()

---

## Cache Invalidation Strategy

CVAT uses a **timestamp-based invalidation** strategy. This ensures that if a Task is updated (e.g., frames are deleted or replaced), the cache is automatically invalidated.

### The Cache Key
The cache key is derived from the `Data` model's `updated_date`. If the `updated_date` changes, the `MediaCache` will naturally look for a key that does not exist, triggering a re-generation.

### CvatChunkTimestampMismatchError
Even if a key exists, CVAT performs a secondary check. Each cached chunk contains an internal timestamp. If this does not match the `Data.updated_date`, a `CvatChunkTimestampMismatchError` is raised, and the chunk is regenerated.

```python
# cvat/apps/engine/cache.py:50-51
class CvatChunkTimestampMismatchError(Exception):
    pass
```

Sources: [cvat/apps/engine/cache.py:50-51](), [cvat/apps/engine/views.py:50-55](), [cvat/apps/engine/models.py:254-262]()

---

## Redis Handler and RQ Workers

The `redis_handler` app provides the infrastructure for managing background processes that populate the cache.

### Key Components
- **`ImportRequestId`**: A utility for generating unique identifiers for background import/caching tasks. [cvat/apps/engine/rq.py:15-18]()
- **`RQMetaWithFailureInfo`**: Extracts detailed error information from failed caching jobs to report back to the API. [cvat/apps/engine/rq.py:52-64]()
- **`RqIdSerializer`**: Used by the REST API to return job IDs to the client so the frontend can poll for chunk readiness. [cvat/apps/redis_handler/serializers.py]()

### Maintenance and Migrations
The `redis_handler` is also responsible for cleaning up orphaned jobs and ensuring that the Redis state remains consistent across server restarts.

Sources: [cvat/apps/engine/rq.py:15-64](), [cvat/apps/redis_handler/serializers.py](), [cvat/apps/engine/views.py:157]()

---

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `MediaCache.get_chunk` | `cvat/apps/engine/cache.py` | Main entry point for retrieving media chunks. |
| `enqueue_create_chunk_job` | `cvat/apps/engine/cache.py` | Enqueues a background worker to generate a chunk. |
| `wait_for_rq_job` | `cvat/apps/engine/cache.py` | Blocks (with timeout) until a background caching job finishes. |
| `get_rq_lock_for_job` | `cvat/apps/engine/utils.py` | Distributed lock to prevent redundant chunk generation. |
| `md5_hash` | `cvat/apps/engine/utils.py` | Used to verify frame integrity during caching. |

Sources: [cvat/apps/engine/cache.py:94-139](), [cvat/apps/engine/utils.py:149-155](), [cvat/apps/engine/utils.py:207-218]()

---

# Page: Storage Systems

# Storage Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-ui/src/components/create-cloud-storage-page/cloud-storage-form.tsx](cvat-ui/src/components/create-cloud-storage-page/cloud-storage-form.tsx)
- [cvat-ui/src/components/create-cloud-storage-page/manifests-manager.tsx](cvat-ui/src/components/create-cloud-storage-page/manifests-manager.tsx)
- [cvat-ui/src/components/create-cloud-storage-page/styles.scss](cvat-ui/src/components/create-cloud-storage-page/styles.scss)
- [cvat-ui/src/components/file-manager/cloud-storages-tab.tsx](cvat-ui/src/components/file-manager/cloud-storages-tab.tsx)
- [cvat-ui/src/components/file-manager/file-manager.tsx](cvat-ui/src/components/file-manager/file-manager.tsx)
- [cvat-ui/src/components/file-manager/remote-browser.tsx](cvat-ui/src/components/file-manager/remote-browser.tsx)
- [cvat-ui/src/components/file-manager/styles.scss](cvat-ui/src/components/file-manager/styles.scss)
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
- [cvat/apps/webhooks/models.py](cvat/apps/webhooks/models.py)
- [cvat/apps/webhooks/serializers.py](cvat/apps/webhooks/serializers.py)
- [cvat/settings/base.py](cvat/settings/base.py)
- [tests/python/rest_api/test_cloud_storages.py](tests/python/rest_api/test_cloud_storages.py)
- [tests/python/rest_api/test_invitations.py](tests/python/rest_api/test_invitations.py)
- [tests/python/rest_api/test_issues.py](tests/python/rest_api/test_issues.py)
- [tests/python/rest_api/test_labels.py](tests/python/rest_api/test_labels.py)
- [tests/python/rest_api/test_memberships.py](tests/python/rest_api/test_memberships.py)
- [tests/python/rest_api/test_organizations.py](tests/python/rest_api/test_organizations.py)
- [tests/python/rest_api/test_webhooks.py](tests/python/rest_api/test_webhooks.py)
- [tests/python/rest_api/test_webhooks_sender.py](tests/python/rest_api/test_webhooks_sender.py)
- [tests/python/shared/assets/webhooks.json](tests/python/shared/assets/webhooks.json)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)
- [utils/dicom_converter/README.md](utils/dicom_converter/README.md)
- [utils/dicom_converter/requirements.txt](utils/dicom_converter/requirements.txt)
- [utils/dicom_converter/script.py](utils/dicom_converter/script.py)

</details>



This page documents CVAT's multi-tier storage architecture, including local file storage, cloud storage integration, media processing, and manifest management. For information about caching strategies, see [Caching Strategy](cvat/apps/engine/cache.py). For database storage, see [Database Architecture](cvat/apps/engine/models.py).

## Overview

CVAT uses a hybrid storage system that supports multiple storage backends:

- **Local filesystem** - Default storage for media, annotations, and temporary files.
- **Shared storage** - Network-mounted directories accessible by the server.
- **Cloud storage** - Integration with AWS S3, Azure Blob Storage, and Google Cloud Storage buckets.
- **Manifest files** - Metadata about media files enabling efficient access and management.

The storage system is organized hierarchically with dedicated directories for tasks, projects, jobs, and various data types. Media files can be stored in different formats (original, compressed) and accessed transparently through frame provider abstractions.

---

## Storage Architecture

```mermaid
graph TB
    subgraph "Storage Locations"
        Local["Local FileSystem<br/>/home/django/data"]
        Share["Shared Mount<br/>/home/django/share"]
        CloudS3["S3 Bucket"]
        CloudAzure["Azure Container"]
        CloudGCS["GCS Bucket"]
    end

    subgraph "Storage Configuration"
        StorageModel["models.Storage"]
        CloudStorageModel["models.CloudStorage"]
        DataModel["models.Data"]
    end

    subgraph "Directory Structure"
        MediaData["MEDIA_DATA_ROOT<br/>/data"]
        Cache["CACHE_ROOT<br/>/cache"]
        Tasks["TASKS_ROOT<br/>/tasks"]
        Projects["PROJECTS_ROOT<br/>/projects"]
        Jobs["JOBS_ROOT<br/>/jobs"]
        Assets["ASSETS_ROOT<br/>/assets"]
        Tmp["TMP_FILES_ROOT<br/>/tmp"]
    end

    subgraph "Access Layer"
        TaskFrameProvider["TaskFrameProvider"]
        JobFrameProvider["JobFrameProvider"]
        CloudProviders["get_cloud_storage_client()"]
    end

    DataModel -->|location field| StorageModel
    DataModel -->|cloud_storage field| CloudStorageModel
    StorageModel -->|CLOUD_STORAGE| CloudStorageModel
    StorageModel -->|LOCAL| Local
    StorageModel -->|SHARE| Share

    CloudStorageModel -->|S3| CloudS3
    CloudStorageModel -->|AZURE| CloudAzure
    CloudStorageModel -->|GCS| CloudGCS

    Local --> MediaData
    Local --> Cache
    Local --> Tasks
    Local --> Projects
    Local --> Jobs
    Local --> Assets
    Local --> Tmp

    TaskFrameProvider --> Local
    TaskFrameProvider --> CloudProviders
    JobFrameProvider --> Local
    JobFrameProvider --> CloudProviders
    CloudProviders --> CloudS3
    CloudProviders --> CloudAzure
    CloudProviders --> CloudGCS
```

### Storage Location Hierarchy

The `models.Storage` Django model encapsulates the storage location with a `location` field (enum `StorageChoice`) that can be:

| Location      | Enum Value                  | Description                                 |
| ------------- | --------------------------- | ------------------------------------------- |
| Local         | `StorageChoice.LOCAL`        | Files stored on CVAT's local data directory |
| Share         | `StorageChoice.SHARE`        | Files on a network-mounted filesystem       |
| Cloud Storage | `StorageChoice.CLOUD_STORAGE`| Files stored in a cloud provider bucket     |

Sources: [cvat/apps/engine/models.py:160-171](), [cvat/settings/base.py:433-478]()

---

## Local File Storage

### Directory Structure

CVAT organizes local storage into a hierarchy rooted at the `DATA_ROOT` directory. This structure physically separates different types of data for clarity and performance.

```mermaid
graph TB
    DataRoot["DATA_ROOT<br/>/home/django/data"]

    DataRoot --> MediaData["data/<br/>MEDIA_DATA_ROOT"]
    DataRoot --> Cache["cache/<br/>CACHE_ROOT"]
    DataRoot --> Jobs["jobs/<br/>JOBS_ROOT"]
    DataRoot --> Tasks["tasks/<br/>TASKS_ROOT"]
    DataRoot --> Projects["projects/<br/>PROJECTS_ROOT"]
    DataRoot --> Assets["assets/<br/>ASSETS_ROOT"]
    DataRoot --> CloudStorage["storages/<br/>CLOUD_STORAGE_ROOT"]
    DataRoot --> Tmp["tmp/<br/>TMP_FILES_ROOT"]

    MediaData --> DataId["<data_id>/<br/>per-Data instance"]
    DataId --> RawDir["raw/<br/>uploaded files"]
    DataId --> Original["original/<br/>original quality chunks"]
    DataId --> Compressed["compressed/<br/>compressed chunks"]
    DataId --> Manifest["manifest.jsonl"]

    Cache --> ExportCache["export/<br/>EXPORT_CACHE_ROOT"]

    Tasks --> TaskId["<task_id>/<br/>per-Task instance"]
    TaskId --> TaskTmp["tmp/<br/>temporary files"]

    Projects --> ProjectId["<project_id>/<br/>per-Project instance"]
    ProjectId --> ProjTmp["tmp/<br/>temporary files"]

    Jobs --> JobId["<job_id>/<br/>per-Job instance"]
```

| Directory       | Purpose                                 | Setting/Config Path                         |
|-----------------|-----------------------------------------|--------------------------------------------|
| `MEDIA_DATA_ROOT`| Stores raw and processed media files   | `DATA_ROOT / "data"`                        |
| `CACHE_ROOT`     | Cache storage for chunks/export data   | `DATA_ROOT / "cache"`                       |
| `EXPORT_CACHE_ROOT` | Subdirectory of `CACHE_ROOT` for exports | `CACHE_ROOT / "export"`                  |
| `TASKS_ROOT`     | Task-specific files                     | `DATA_ROOT / "tasks"`                       |
| `PROJECTS_ROOT`  | Project-specific files                  | `DATA_ROOT / "projects"`                    |
| `JOBS_ROOT`      | Job-specific working files              | `DATA_ROOT / "jobs"`                        |
| `ASSETS_ROOT`    | Assets related to annotation guides    | `DATA_ROOT / "assets"`                      |
| `SHARE_ROOT`     | Network shared directory (mount point) | `BASE_DIR / "share"` (outside `DATA_ROOT`) |
| `TMP_FILES_ROOT` | Temporary files for upload and processing | `DATA_ROOT / "tmp"`                       |

Sources: [cvat/settings/base.py:433-478]()

### Data Model Storage Methods

The `models.Data` model encapsulates storage paths and provides methods to construct and manage local and cloud storage paths for media data.

Key methods include:

```mermaid
graph LR
    DataModel["models.Data"]

    DataModel --> GetDataDir["get_data_dirname()<br/>MEDIA_DATA_ROOT / str(id)"]
    DataModel --> GetUploadDir["get_upload_dirname()<br/>data_dir / 'raw'"]
    DataModel --> GetRawDir["get_raw_data_dirname()<br/>returns upload_dir or SHARE_ROOT or cloud storage cache path"]
    DataModel --> GetCacheDir["get_static_cache_dirname(quality)<br/>data_dir / quality.name.lower()"]
    DataModel --> GetChunkPath["get_static_segment_chunk_path(quality,segment,chunk)<br/>cache_dir / `segment_{segment}-{chunk}.{ext}`"]
    DataModel --> GetManifest["get_manifest_path()<br/>upload_dir / 'manifest.jsonl'"]
    DataModel --> MakeDirs["make_dirs()<br/>create all needed subdirectories"]
```

- `get_raw_data_dirname()` returns different directories depending on storage location:
  - If `LOCAL` or `CLOUD_STORAGE`, returns the local upload directory (e.g., `DATA_ROOT/data/<id>/raw`).
  - If `SHARE`, returns the shared directory configured by `SHARE_ROOT`.
- Chunk storage:
  - Chunks for video or images are saved within `original/` and `compressed/` subdirectories based on quality with filenames like `segment_0-1.mp4` or `segment_0-1.zip`.
- The manifest file (`manifest.jsonl`) is stored in the upload directory and used to manage and index dataset files.

Sources: [cvat/apps/engine/models.py:301-411]()

---

## Cloud Storage Integration

### Cloud Storage Providers

CVAT supports integration with major cloud providers through abstracted classes and factory methods. The `models.CloudStorage` holds the connection and credential info.

```mermaid
graph TB
    CloudStorageModel["models.CloudStorage<br/>config and credentials"]

    CloudStorageModel -->|provider_type| StorageFactory["get_cloud_storage_client()"]

    StorageFactory -->|AWS_S3_BUCKET| S3Impl["S3CloudStorageClient<br/>boto3 client"]
    StorageFactory -->|AZURE_CONTAINER| AzureImpl["AzureBlobCloudStorageClient<br/>BlobServiceClient"]
    StorageFactory -->|GOOGLE_CLOUD_STORAGE| GCSImpl["GoogleCloudStorageClient<br/>storage.Client"]

    S3Impl --> S3Methods["download_fileobj()<br/>download_file()<br/>bulk_download_to_dir()<br/>get_file_list()<br/>get_file_last_modified()"]
    AzureImpl --> AzureMethods["same as S3"]
    GCSImpl --> GCSMethods["same as S3"]
```

- **models.CloudStorage** stores:
  - `provider_type`: Enum indicating provider (`AWS_S3_BUCKET`, `AZURE_CONTAINER`, `GOOGLE_CLOUD_STORAGE`) [cvat/apps/engine/models.py:265-269]()
  - Credentials configuration with sensitive information handled via `Credentials` class. [cvat/apps/engine/cloud_provider.py:43-47]()
  - Provider-specific attributes like region, endpoint URLs, container or bucket names.
- The factory method `get_cloud_storage_client()` creates a concrete cloud provider instance based on the database configuration. [cvat/apps/engine/cloud_provider.py:46]()

### Cloud Storage Operations Flow

The cloud storage integration allows fetching remote files to CVAT’s local storage for processing:

```mermaid
sequenceDiagram
    participant Client
    participant Views as "views.py"
    participant CloudProvider as "CloudStorageClient Instance"
    participant CloudBucket as "Cloud Storage Bucket"
    participant LocalFS as "Local File System"

    Client->>Views: Create task with cloud storage source
    Views->>CloudProvider: generate instance via get_cloud_storage_client()
    CloudProvider->>CloudBucket: Query bucket, download files
    CloudProvider->>LocalFS: Save files to upload directory
    LocalFS-->>Views: Files ready locally
    Views->>LocalFS: Process media files
```

### Cloud Provider Implementations

- **S3CloudStorageClient**: Uses `boto3` client with `TransferConfig` for efficient multipart transfers and supports custom endpoints and anonymous access. [cvat/apps/engine/cloud_provider.py:21-33]()
- **AzureBlobCloudStorageClient**: Uses Azure SDK clients to interact with containers and blobs; supports token-based authentication and efficient streaming downloads. [cvat/apps/engine/cloud_provider.py:22-24]()
- **GoogleCloudStorageClient**: Uses Google Cloud Storage Python client library, handles service accounts, and supports retries on failures. [cvat/apps/engine/cloud_provider.py:35-37]()

All cloud providers implement common methods for:
- Downloading single files or bulk files (`bulk_download_to_dir`)
- Listing files in the bucket/container
- Validating file and bucket access status (`get_status()`, `get_file_status()`) [cvat/apps/engine/cloud_provider.py:166-175]()

Bulk download is optimized with thread pools sized dynamically based on CPU count and configured concurrency limits. [cvat/apps/engine/cloud_provider.py:68-75]()

Sources: [cvat/apps/engine/models.py:1103-1203](), [cvat/apps/engine/cloud_provider.py:6-180]()

---

## Media Processing and Storage

### Media Upload and Processing Pipeline

The pipeline for media ingestion supports multiple sources and proceeds through validation, extraction, chunking, and manifest generation.

```mermaid
graph TB
    Upload["File Upload Sources"]
    
    Upload -->|Client Upload| ClientUpload["Stores in get_upload_dirname()"]
    Upload -->|Server Files| ServerCopy["_copy_data_from_share_point() from SHARE_ROOT"]
    Upload -->|Remote URLs| RemoteDownload["_download_data()"]
    Upload -->|Cloud Storage| CloudDownload["_download_data_from_cloud_storage()"]
    
    ClientUpload --> Process["_process_data() Validate & Extract"]
    ServerCopy --> Process
    RemoteDownload --> Process
    CloudDownload --> Process
    
    Process --> Validate["Validate files using get_mime(), sort()"]
    Validate --> ExtractFrames["Extract frames using IMediaReader"]
    ExtractFrames --> CreateChunks["Create chunk files:<br/>ZipChunkWriter/Mpeg4ChunkWriter"]
    CreateChunks --> GenerateManifest["Generate manifest.jsonl via ImageManifestManager"]
    GenerateManifest --> StoreCache["Store chunks in original/ and compressed/ dirs"]
```

- Upload can occur via direct client multipart uploads, server file copying [cvat/apps/engine/task.py:91-133](), HTTP downloads, or cloud storage bulk downloads.
- Validation includes MIME detection [cvat/apps/engine/media_extractors.py:69-74](), file counting, and sorting based on specified sorting methods (`lexicographical`, `natural`, etc.) [cvat/apps/engine/media_extractors.py:93-106]().
- Media extraction is handled by `IMediaReader` implementations supporting images, videos, and point clouds. [cvat/apps/engine/media_extractors.py:31-47]()
- Chunk writers generate compressed and original-quality chunks to optimize access and storage. [cvat/apps/engine/media_extractors.py:775-1141]()
- Manifest files are generated to facilitate fast access without re-reading files. [utils/dataset_manifest/create.py]()

Sources: [cvat/apps/engine/task.py:74-579](), [cvat/apps/engine/media_extractors.py:1-1141]()

### Chunk Writers

CVAT implements chunk writers to create file chunks optimized for annotation streaming:

| Chunk Writer Class         | Format | Compression | Media Type      | Usage                                    |
|----------------------------|--------|-------------|-----------------|-----------------------------------------|
| `ZipChunkWriter`            | ZIP    | None        | Images          | Original quality images                  |
| `ZipCompressedChunkWriter`  | ZIP    | JPEG        | Images          | Compressed quality images                |
| `Mpeg4ChunkWriter`          | MP4    | None        | Video           | Original quality video                   |
| `Mpeg4CompressedChunkWriter`| MP4    | H.264       | Video           | Compressed quality video                 |

Sources: [cvat/apps/engine/media_extractors.py:775-1141](), [cvat/apps/engine/cache.py:45]()

---

## Manifest Files

Manifests describe the contents and metadata of media files, enabling CVAT to efficiently read and access images and videos without scanning every file on disk or in cloud storage.

### Manifest Structure

Manifests use JSON Lines format (`manifest.jsonl`), with a version header and entries per resource.

### Supported Manifest Managers

| Manifest Type | Manager Class            | Description                           |
|---------------|-------------------------|-------------------------------------|
| Images        | `ImageManifestManager`    | Handles per-image metadata and files |
| Videos        | `VideoManifestManager`    | Contains video metadata and keyframes|

Sources: [utils/dataset_manifest/core.py](), [cvat/apps/engine/media_extractors.py:43]()

### Manifest Validation

Manifests are validated during task creation with checks such as:
- The first frame of a video must be a key frame. [utils/dataset_manifest/core.py:53-54]()
- Non-increasing PTS/DTS sequences in video are detected as invalid. [utils/dataset_manifest/core.py:184-188]()
- Checksums (MD5) are used to verify frame integrity. [utils/dataset_manifest/core.py:133-134]()

Sources: [cvat/apps/engine/task.py:384-412](), [utils/dataset_manifest/core.py:1-704]()

---

## Storage Configuration

### Storage Model Configuration

The `models.Storage` model defines storage locations linked to tasks and projects. It references `models.CloudStorage` for cloud-based backends. [cvat/apps/engine/models.py:905-922]()

### Storage Validation in Serializers

The `StorageSerializer` validates consistent settings:
- If `cloud_storage_id` is specified, `location` must be `CLOUD_STORAGE`.
- Resetting `cloud_storage_id` without resetting `location` is forbidden.

Sources: [cvat/apps/engine/serializers.py:701-739]()

---

## DICOM Converter Utility

CVAT includes a utility for converting DICOM medical images into a format suitable for annotation.

- **Location**: `utils/dicom_converter/`
- **Purpose**: Processes DICOM files to extract pixel data and save them as standard image files (e.g., PNG/JPG).
- **Implementation**: Uses `pydicom` and `numpy` to handle medical image data and metadata extraction.

Sources: [utils/dicom_converter/script.py](), [utils/dicom_converter/README.md]()

---

# Summary

The storage systems in CVAT abstract and unify diverse data backends to efficiently support:
- Local filesystem storage with well-organized directory hierarchies.
- Cloud storage integrations through a common `CloudStorageClient` interface.
- Media processing pipelines that convert uploaded media into chunked formats with manifests.
- Manifest file management for fast media indexing and retrieval using `ImageManifestManager` and `VideoManifestManager`.
- Medical data ingestion via the DICOM converter utility.

These components collaborate to provide a scalable, performant backend for computer vision data annotation workflows.

---

## Sources

- cvat/apps/engine/models.py:160-171,301-411,905-922,1103-1203  
- cvat/apps/engine/cloud_provider.py:6-180,68-75,166-175  
- cvat/apps/engine/task.py:74-579,91-133,384-412  
- cvat/apps/engine/serializers.py:701-739  
- cvat/apps/engine/media_extractors.py:1-1141,31-47,69-74,93-106  
- utils/dataset_manifest/core.py:1-704,53-54,133-134,184-188  
- cvat/settings/base.py:433-478,765-770  
- utils/dicom_converter/script.py  
- utils/dicom_converter/README.md

---

# Page: Analytics and Events

# Analytics and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/analytics/clickhouse/init.py](components/analytics/clickhouse/init.py)
- [components/analytics/grafana/dashboards/all_events.json](components/analytics/grafana/dashboards/all_events.json)
- [components/analytics/grafana/dashboards/management.json](components/analytics/grafana/dashboards/management.json)
- [components/analytics/grafana/dashboards/monitoring.json](components/analytics/grafana/dashboards/monitoring.json)
- [components/analytics/vector/vector.toml](components/analytics/vector/vector.toml)
- [cvat-core/src/event.ts](cvat-core/src/event.ts)
- [cvat-core/src/logger.ts](cvat-core/src/logger.ts)
- [cvat-ui/src/utils/event-recorder.ts](cvat-ui/src/utils/event-recorder.ts)
- [cvat/apps/engine/cache_signals.py](cvat/apps/engine/cache_signals.py)
- [cvat/apps/engine/rq.py](cvat/apps/engine/rq.py)
- [cvat/apps/engine/signals.py](cvat/apps/engine/signals.py)
- [cvat/apps/events/cache.py](cvat/apps/events/cache.py)
- [cvat/apps/events/const.py](cvat/apps/events/const.py)
- [cvat/apps/events/event.py](cvat/apps/events/event.py)
- [cvat/apps/events/export.py](cvat/apps/events/export.py)
- [cvat/apps/events/handlers.py](cvat/apps/events/handlers.py)
- [cvat/apps/events/tests/test_events.py](cvat/apps/events/tests/test_events.py)
- [cvat/apps/events/utils.py](cvat/apps/events/utils.py)
- [cvat/apps/iam/filters.py](cvat/apps/iam/filters.py)
- [cvat/apps/iam/rules/tests/generate_tests.py](cvat/apps/iam/rules/tests/generate_tests.py)
- [cvat/apps/iam/schema.py](cvat/apps/iam/schema.py)
- [cvat/apps/lambda_manager/rq.py](cvat/apps/lambda_manager/rq.py)
- [cvat/apps/webhooks/dispatch.py](cvat/apps/webhooks/dispatch.py)
- [cvat/apps/webhooks/utils.py](cvat/apps/webhooks/utils.py)
- [helm-chart/templates/analytics/cvat-analytics-secret.yml](helm-chart/templates/analytics/cvat-analytics-secret.yml)
- [tests/python/README.md](tests/python/README.md)
- [tests/python/rest_api/test_analytics.py](tests/python/rest_api/test_analytics.py)
- [tests/python/rest_api/test_requests.py](tests/python/rest_api/test_requests.py)
- [tests/python/rest_api/utils.py](tests/python/rest_api/utils.py)
- [tests/python/shared/fixtures/init.py](tests/python/shared/fixtures/init.py)

</details>



This document describes CVAT's analytics and event tracking infrastructure, covering the ClickHouse analytics database, event logging system, Vector log collection, Grafana dashboards, and the events app's signal/handler architecture.

## Overview

CVAT implements a comprehensive analytics system to track user actions, system events, and resource usage. The analytics pipeline consists of four main components:

1.  **Event Generation**: Backend records structured events for user actions and system operations via Django signals and manual instrumentation [cvat/apps/events/handlers.py:313-530]().
2.  **Vector Collection**: Aggregates logs and forwards events to ClickHouse using a high-performance pipeline [components/analytics/vector/vector.toml:1-40]().
3.  **ClickHouse Storage**: Column-oriented database optimized for analytical queries [tests/python/shared/fixtures/init.py:233-240]().
4.  **Grafana Visualization**: Dashboards for viewing and analyzing event data [components/analytics/grafana/dashboards/monitoring.json:1-125]().

```mermaid
graph TB
    subgraph "CVAT Backend Space"
        Django["cvat_server (Django)"]
        Workers["cvat_worker_* (RQ)"]
        EventHandlers["cvat.apps.events.handlers"]
        VLogger["cvat.apps.engine.log.vlogger"]
    end
    
    subgraph "Log Collection Space"
        Vector["cvat_vector (Vector)"]
        VectorConfig["vector.toml"]
    end
    
    subgraph "Analytics Storage Space"
        ClickHouse["cvat_clickhouse (ClickHouse)"]
        EventsTable["events table"]
    end
    
    subgraph "Visualization Space"
        Grafana["cvat_grafana (Grafana)"]
        Dashboards["monitoring.json / all_events.json"]
    end
    
    Django --> EventHandlers
    Workers --> EventHandlers
    EventHandlers --> VLogger
    
    VLogger -->|"JSON over HTTP (Port 8282)"| Vector
    Vector --> VectorConfig
    Vector -->|"HTTP Batch Insert"| ClickHouse
    
    ClickHouse --> EventsTable
    
    Grafana --> ClickHouse
    Dashboards --> Grafana
```

**Sources:** [cvat/apps/events/handlers.py:1-100](), [cvat/apps/events/event.py:62-101](), [components/analytics/vector/vector.toml:1-40](), [tests/python/shared/fixtures/init.py:38-55]()

---

## ClickHouse Analytics Database

ClickHouse is a column-oriented OLAP database optimized for fast analytics. CVAT uses ClickHouse to store event logs for efficient querying.

### Configuration and Schema
The ClickHouse database is initialized via a script located at `/opt/cvat/components/analytics/clickhouse/init.py` [tests/python/shared/fixtures/init.py:24](). Events reside in the `events` table with the following core schema:

| Column | Type | Description |
| :--- | :--- | :--- |
| `scope` | String | Event type (e.g., `create:project`) [cvat/apps/events/event.py:17-18]() |
| `timestamp` | DateTime64 | Precise event time [cvat/apps/events/export.py:49-50]() |
| `source` | String | `server` or `client` [cvat/apps/events/event.py:91]() |
| `user_id` | UInt64 | ID of the acting user [cvat/apps/events/export.py:126]() |
| `payload` | String (JSON) | Context-specific metadata [cvat/apps/events/event.py:92]() |

### Data Flow to ClickHouse
The backend interacts with ClickHouse primarily for exporting logs. The `EventsExporter` class in `cvat/apps/events/export.py` uses `clickhouse_connect` to query the database [cvat/apps/events/export.py:35-74]().

**Sources:** [cvat/apps/events/export.py:35-85](), [cvat/apps/events/event.py:88-96](), [tests/python/shared/fixtures/init.py:23-24]()

---

## Event Logging System

The event logging system captures structured metadata from the Django application and forwards it to the analytics stack.

### Signal-Based Event Capture
CVAT uses Django signals to automatically trigger event recording. Handlers are defined for standard lifecycle events:
*   `post_save`: Triggers `handle_create` or `handle_update` [cvat/apps/engine/signals.py:27-31]().
*   `post_delete`: Triggers `handle_delete` via `resource_delete` signals [cvat/apps/events/utils.py:70-75]().
*   `cache_item_created_signal`: Handled by `handle_cache_item_create` [cvat/apps/engine/signals.py:17]().

### Context Collection
The system gathers context from the current execution environment:
*   **Request Info**: Uses `crum.get_current_request` to extract `User-Agent`, `remote_addr`, and `request_id` [cvat/apps/events/handlers.py:9-178]().
*   **User Info**: Uses `crum.get_current_user` or RQ job metadata if running in a background worker [cvat/apps/events/handlers.py:119-142]().
*   **Resource Mapping**: Functions like `project_id(instance)`, `task_id(instance)`, and `job_id(instance)` resolve resource ownership [cvat/apps/events/handlers.py:61-108]().

```mermaid
graph LR
    Instance["Django Model Instance"]
    Signal["Django Signal (post_save/post_delete)"]
    Handler["cvat.apps.events.handlers"]
    RequestInfo["request_info()"]
    Record["record_server_event()"]
    VLogger["vlogger.info()"]

    Signal --> Handler
    Handler --> RequestInfo
    Handler --> Record
    Record --> VLogger
```

**Sources:** [cvat/apps/events/handlers.py:119-181](), [cvat/apps/events/event.py:62-101](), [cvat/apps/engine/signals.py:1-20]()

---

## Working Time Calculation

CVAT computes working time by analyzing gaps between events. This logic is critical for management analytics.

### Computation Logic
The core logic resides in `compute_working_time_per_ids` [cvat/apps/events/utils.py:94]().
1.  It iterates through a sequence of events [cvat/apps/events/utils.py:106]().
2.  If the gap between events is less than `MAX_EVENT_DURATION` (15 minutes), the gap is added to the working time [cvat/apps/events/utils.py:110-113]().
3.  For `COMPRESSED_EVENT_SCOPES`, the event's own `duration` is also included [cvat/apps/events/utils.py:84-87]().

**Sources:** [cvat/apps/events/utils.py:84-131](), [cvat/apps/events/const.py:1-11]()

---

## Analytics Export and Requests

Events can be exported as CSV files via background jobs.

### Exporter Architecture
The `EventsExporter` class inherits from `BaseResourceExporter` [cvat/apps/events/export.py:87](). 
1.  **Initialization**: Validates query parameters like `from`, `to`, `project_id`, etc [cvat/apps/events/export.py:126-155]().
2.  **Background Processing**: Uses Redis Queue (RQ) to run the `_create_csv` function asynchronously [cvat/apps/events/export.py:35-85]().
3.  **Status Tracking**: Users poll the status via the `Requests` API [tests/python/rest_api/test_requests.py:42-56]().

### Request Management
The `Requests` system tracks background operations like exports and backups [tests/python/rest_api/test_requests.py:123-137]().
*   `wait_background_request`: Polls the API until the `status` is `finished` [tests/python/rest_api/utils.py:47-70]().
*   `initialize_export`: Starts the process and returns an `rq_id` [tests/python/rest_api/utils.py:31-44]().

**Sources:** [cvat/apps/events/export.py:87-172](), [tests/python/rest_api/utils.py:31-95](), [tests/python/rest_api/test_requests.py:42-60]()

---

## Grafana Dashboards

Grafana provides the visualization layer for the ClickHouse data.

### Provisioned Dashboards
CVAT includes several pre-configured dashboards:
*   **Monitoring**: Tracks active users and system load [components/analytics/grafana/dashboards/monitoring.json:117-122]().
*   **Management**: Focuses on project progress and annotation throughput.
*   **All Events**: A comprehensive log viewer for audit purposes.

### Data Source
Grafana connects to ClickHouse using the `grafana-clickhouse-datasource` [components/analytics/grafana/dashboards/monitoring.json:32](). Queries use raw SQL, such as:
```sql
SELECT uniqExact(user_id) as "Active users (now)" 
FROM cvat.events 
WHERE timestamp >= now() - INTERVAL 15 MINUTE
```
[components/analytics/grafana/dashboards/monitoring.json:117-118]()

**Sources:** [components/analytics/grafana/dashboards/monitoring.json:1-125](), [tests/python/rest_api/test_analytics.py:25-55]()

---

## Testing Infrastructure

Analytics and event logging are verified through integration tests that interact with ClickHouse and REST endpoints.

### ClickHouse Test Management
Tests use fixtures to ensure a clean state:
*   `restore_clickhouse_db`: Clears the ClickHouse database using the init script [tests/python/shared/fixtures/init.py:233-240]().
*   `docker_exec_clickhouse_db`: Executes commands directly in the ClickHouse container [tests/python/shared/fixtures/init.py:190-191]().

### Integration Tests
`TestGetAuditEvents` verifies that events are correctly recorded after resource creation [tests/python/rest_api/test_analytics.py:58-154]().
1.  Creates a project and tasks [tests/python/rest_api/test_analytics.py:70-113]().
2.  Waits for events to propagate to ClickHouse [tests/python/rest_api/test_analytics.py:156-170]().
3.  Exports events as CSV and validates the content [tests/python/rest_api/test_analytics.py:173-190]().

**Sources:** [tests/python/shared/fixtures/init.py:190-248](), [tests/python/rest_api/test_analytics.py:58-210]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-sdk/gen/requirements.txt](cvat-sdk/gen/requirements.txt)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/requirements/all.txt](cvat/requirements/all.txt)
- [cvat/requirements/base.in](cvat/requirements/base.in)
- [cvat/requirements/base.txt](cvat/requirements/base.txt)
- [cvat/requirements/development.in](cvat/requirements/development.in)
- [cvat/requirements/development.txt](cvat/requirements/development.txt)
- [cvat/requirements/production.in](cvat/requirements/production.in)
- [cvat/requirements/production.txt](cvat/requirements/production.txt)
- [cvat/requirements/testing.in](cvat/requirements/testing.in)
- [cvat/requirements/testing.txt](cvat/requirements/testing.txt)
- [cvat/schema.yml](cvat/schema.yml)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [site/requirements.txt](site/requirements.txt)
- [utils/dataset_manifest/requirements.in](utils/dataset_manifest/requirements.in)
- [utils/dataset_manifest/requirements.txt](utils/dataset_manifest/requirements.txt)

</details>



This page provides a high-level guide to deploying CVAT (Computer Vision Annotation Tool). It covers the primary deployment modes, service architecture, and configuration strategies. For detailed technical specifications, refer to the child pages:

- [Docker Compose Deployment](#5.1) — Detailed service definitions, volume management, and process control via `supervisord`.
- [Kubernetes/Helm Deployment](#5.2) — Helm chart structure, resource orchestration, and production-grade scaling.
- [Configuration Reference](#5.3) — Exhaustive reference for environment variables and Django settings.

## Overview of Deployment Options

CVAT is a containerized microservices application. It is primarily distributed via Docker images for the backend server and workers [Dockerfile:88-158](), and the frontend interface [cvat-ui/package.json:1-8]().

1.  **Docker Compose**: The standard for local development and small-to-medium single-node installations. It uses a monolithic `docker-compose.yml` to orchestrate all necessary services [docker-compose.yml:1-425]().
2.  **Kubernetes (Helm)**: The recommended path for production environments requiring high availability, horizontal scaling of workers, and integration with cloud-native storage [helm-chart/Chart.yaml:1-25]().

### High-Level Service Architecture

The following diagram maps natural language components to their corresponding code entities and service names used in the deployment configuration.

**System Component to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Ingress & Routing"
        traefik["traefik (Reverse Proxy)"]
    end

    subgraph "Application Tier"
        cvat_ui["cvat_ui (React SPA)"]
        cvat_server["cvat_server (Django)"]
        cvat_opa["cvat_opa (Policy Agent)"]
    end

    subgraph "Background Workers (RQ)"
        worker_import["cvat_worker_import"]
        worker_export["cvat_worker_export"]
        worker_chunks["cvat_worker_chunks"]
        worker_annotation["cvat_worker_annotation"]
        worker_others["Other Workers (quality, consensus, webhooks, utils)"]
    end

    subgraph "Data & Persistence"
        cvat_db["cvat_db (PostgreSQL)"]
        cvat_redis_inmem["cvat_redis_inmem (Redis)"]
        cvat_redis_ondisk["cvat_redis_ondisk (Kvrocks)"]
    end

    traefik --> cvat_ui
    traefik --> cvat_server
    cvat_server --> cvat_opa
    cvat_server --> cvat_db
    cvat_server --> cvat_redis_inmem
    cvat_server --> cvat_redis_ondisk

    worker_import --> cvat_redis_inmem
    worker_export --> cvat_redis_inmem
    worker_chunks --> cvat_redis_inmem
    worker_annotation --> cvat_redis_inmem
    worker_others --> cvat_redis_inmem
```
Sources: [docker-compose.yml:40-250](), [helm-chart/values.yaml:10-184]()

---

## Docker Compose Deployment {#5.1}

The Docker Compose setup defines the baseline environment for CVAT. It utilizes `x-backend-env` and `x-backend-deps` anchors to ensure consistent configuration across the server and various worker types [docker-compose.yml:8-32]().

### Key Characteristics:
*   **Process Management**: Inside the server and worker containers, `supervisord` is used to manage multiple processes, such as Nginx and the Django application [Dockerfile:136-192]().
*   **Storage**: Persistent data is managed through named volumes like `cvat_data` (media/annotations) and `cvat_db` (PostgreSQL) [docker-compose.yml:113-116]().
*   **Concurrency**: The `NUMPROCS` environment variable allows scaling the number of worker processes within a single container [docker-compose.yml:100,146,162]().

For details, see [Docker Compose Deployment](#5.1).

Sources: [docker-compose.yml:1-250](), [Dockerfile:110-205]()

---

## Kubernetes/Helm Deployment {#5.2}

For enterprise environments, the Helm chart provides a modular way to deploy CVAT. It separates components into individual Deployments and StatefulSets, allowing for independent scaling of the `cvat-server` and specific worker queues like `cvat-worker-import` or `cvat-worker-chunks` [helm-chart/values.yaml:68-156]().

### Infrastructure Components:
*   **Databases**: Supports Bitnami-based subcharts for `postgresql` and `redis` [helm-chart/Chart.yaml:28-62]().
*   **Persistence**: Utilizes `PersistentVolumeClaims` for storage, with configurable `accessModes` and `storageClassName` [helm-chart/values.yaml:178-183]().
*   **Observability**: Optional integration with the analytics stack, including `clickhouse`, `vector`, and `grafana` [helm-chart/Chart.yaml:39-53]().

**Kubernetes Resource Mapping**
```mermaid
flowchart TD
    subgraph "K8s Controller"
        Ingress["Ingress (Traefik/Nginx)"]
    end

    subgraph "Workloads"
        ServerDep["Deployment: cvat-server"]
        UIDep["Deployment: cvat-ui"]
        WorkerDeps["Deployments: cvat-worker-*"]
    end

    subgraph "Stateful Services"
        PG_STS["StatefulSet: postgresql"]
        Redis_STS["StatefulSet: redis"]
        Kvrocks_Dep["Deployment: kvrocks"]
    end

    Ingress --> ServerDep
    Ingress --> UIDep
    ServerDep --> PG_STS
    ServerDep --> Redis_STS
    ServerDep --> Kvrocks_Dep
    WorkerDeps --> Redis_STS
    WorkerDeps --> Kvrocks_Dep
```
Sources: [helm-chart/values.yaml:10-234](), [helm-chart/Chart.yaml:1-62]()

For details, see [Kubernetes/Helm Deployment](#5.2).

---

## Configuration Reference {#5.3}

CVAT behavior is controlled through a hierarchy of configuration files and environment variables. The primary entry point for backend configuration is `cvat/settings/`, which contains profiles for `base`, `production`, `development`, and `testing` [Dockerfile:112]().

### Core Configuration Categories:
*   **Database Connection**: `CVAT_POSTGRES_HOST`, `CVAT_REDIS_INMEM_HOST`, and `CVAT_REDIS_ONDISK_HOST` [docker-compose.yml:9-13]().
*   **Security**: `ALLOWED_HOSTS`, `SMOKESCREEN_OPTS` for SSRF protection, and OPA policy integration [docker-compose.yml:21,98]().
*   **Features**: `CVAT_ANALYTICS` and `ADAPTIVE_AUTO_ANNOTATION` toggles [docker-compose.yml:99-101]().

For a full list of parameters, see [Configuration Reference](#5.3).

Sources: [docker-compose.yml:8-21](), [Dockerfile:111-112](), [cvat/requirements/base.in:1-56]()

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [backend_entrypoint.sh](backend_entrypoint.sh)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-sdk/gen/requirements.txt](cvat-sdk/gen/requirements.txt)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat-ui/react_nginx.conf](cvat-ui/react_nginx.conf)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/nginx.conf](cvat/nginx.conf)
- [cvat/requirements/all.txt](cvat/requirements/all.txt)
- [cvat/requirements/base.in](cvat/requirements/base.in)
- [cvat/requirements/base.txt](cvat/requirements/base.txt)
- [cvat/requirements/development.in](cvat/requirements/development.in)
- [cvat/requirements/development.txt](cvat/requirements/development.txt)
- [cvat/requirements/production.in](cvat/requirements/production.in)
- [cvat/requirements/production.txt](cvat/requirements/production.txt)
- [cvat/requirements/testing.in](cvat/requirements/testing.in)
- [cvat/requirements/testing.txt](cvat/requirements/testing.txt)
- [cvat/schema.yml](cvat/schema.yml)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [site/requirements.txt](site/requirements.txt)
- [supervisord/server.conf](supervisord/server.conf)
- [supervisord/worker-pool.conf](supervisord/worker-pool.conf)
- [utils/dataset_manifest/requirements.in](utils/dataset_manifest/requirements.in)
- [utils/dataset_manifest/requirements.txt](utils/dataset_manifest/requirements.txt)

</details>



## Purpose and Scope

This document details the Docker Compose deployment configuration for CVAT. It covers the full specification of the `docker-compose.yml` file, including service definitions, environment variable management, data volumes, process supervision, and specialized deployment variants. This deployment orchestrates all CVAT components as containers, forming a complete stack suitable for development and production environments.

For contrasting deployment strategies and additional configuration details, see the linked pages:
- Kubernetes/Helm Deployment ([5.2]())
- Configuration Reference ([5.3]())

**Sources:** [docker-compose.yml:1-431]()

---

## Architecture Overview

The Docker Compose setup defines 17 services across four logical layers:

- **Data Layer:** Databases and caches (PostgreSQL, Redis in-memory and on-disk, ClickHouse).
- **Application Layer:** The core CVAT backend, frontend UI, and multiple specialized RQ worker containers.
- **Infrastructure Layer:** Traefik reverse proxy and Open Policy Agent (OPA) for auth policies.
- **Analytics Layer:** Log collection and visualization (Vector, Grafana).

Each layer's components are connected via the shared Docker network `cvat` and interact through explicitly declared service dependencies.

### System Interaction Diagram

This diagram maps the high-level services to their underlying implementation entities.

```mermaid
graph TB
    subgraph "Data Layer"
        cvat_db["cvat_db [postgres:15-alpine]"]
        cvat_redis_inmem["cvat_redis_inmem [redis:7.2.11-alpine]"]
        cvat_redis_ondisk["cvat_redis_ondisk [apache/kvrocks:2.15.0]"]
        cvat_clickhouse["cvat_clickhouse [clickhouse/clickhouse-server:23.11-alpine]"]
    end

    subgraph "Application Layer"
        cvat_server["cvat_server [Django + Uvicorn]"]
        cvat_ui["cvat_ui [Nginx + React SPA]"]
        cvat_worker_import["cvat_worker_import [RQ Worker: import]"]
        cvat_worker_export["cvat_worker_export [RQ Worker: export]"]
        cvat_worker_annotation["cvat_worker_annotation [RQ Worker: annotation]"]
        cvat_worker_chunks["cvat_worker_chunks [RQ Worker: chunks]"]
        cvat_worker_utils["cvat_worker_utils [RQ Worker: utils]"]
        cvat_worker_webhooks["cvat_worker_webhooks [RQ Worker: webhooks]"]
        cvat_worker_quality_reports["cvat_worker_quality_reports [RQ Worker: quality_reports]"]
        cvat_worker_consensus["cvat_worker_consensus [RQ Worker: consensus]"]
    end

    subgraph "Infrastructure Layer"
        traefik["traefik [Reverse Proxy v3.6]"]
        cvat_opa["cvat_opa [OPA 1.12.2]"]
    end

    subgraph "Analytics Layer"
        cvat_vector["cvat_vector [Vector 0.26.0]"]
        cvat_grafana["cvat_grafana [Grafana 10.1.2]"]
    end

    traefik --> cvat_server
    traefik --> cvat_ui

    cvat_server --> cvat_db
    cvat_server --> cvat_redis_inmem
    cvat_server --> cvat_redis_ondisk
    cvat_server --> cvat_clickhouse
    cvat_server --> cvat_opa

    cvat_worker_import --> cvat_db
    cvat_worker_import --> cvat_redis_inmem
    cvat_worker_import --> cvat_redis_ondisk

    cvat_worker_export --> cvat_db
    cvat_worker_export --> cvat_redis_inmem
    cvat_worker_export --> cvat_redis_ondisk
    cvat_worker_export --> cvat_clickhouse

    cvat_server --> cvat_vector
    cvat_vector --> cvat_clickhouse
    cvat_grafana --> cvat_clickhouse
    traefik -.analytics path.-> cvat_grafana
```

**Sources:** [docker-compose.yml:40-419]()

---

## Core Data Services

### PostgreSQL Database (`cvat_db`)

- Provides the main relational data store for CVAT application metadata.
- Uses the official `postgres:15-alpine` image [docker-compose.yml:43]().
- Configured with trusted authentication for simplicity in development [docker-compose.yml:48]().
- Stores database files in the named volume `cvat_db` [docker-compose.yml:50]().

**Sources:** [docker-compose.yml:41-52]()

---

### Redis In-Memory Cache (`cvat_redis_inmem`)

- Acts as the fast in-memory cache and job queue backend for Redis Queue (RQ).
- Uses the `redis:7.2.11-alpine` image [docker-compose.yml:56]().
- Configured for snapshotting every 60 seconds if over 100 keys changed and append-only file persistence [docker-compose.yml:60-61]().
- Volume `cvat_inmem_db` persists Redis data [docker-compose.yml:64]().

**Sources:** [docker-compose.yml:54-66]()

---

### Kvrocks Persistent Cache (`cvat_redis_ondisk`)

- Provides a persistent, on-disk Redis-compatible cache, optimized for video chunk storage.
- Uses `apache/kvrocks:2.15.0` image [docker-compose.yml:70]().
- Runs with `init: true` to prevent zombie processes due to healthcheck execution [docker-compose.yml:77]().
- Runs daily compaction via cron (`--compact-cron "0 3 * * *"`) [docker-compose.yml:83]().
- Stores data in volume `cvat_cache_db` [docker-compose.yml:79]().

**Sources:** [docker-compose.yml:68-84]()

---

## Application Services

### CVAT Server (`cvat_server`)

- The Django backend API server combined with Uvicorn ASGI and an Nginx frontend.
- Uses the `cvat/server:${CVAT_VERSION:-dev}` image [docker-compose.yml:88]().
- Runs the command: `init run server nginx` [docker-compose.yml:104]().
- Handles API requests, static files, admin, and RQ dashboards.
- Shares persistent volumes for user data, keys, and logs [docker-compose.yml:114-116]().
- Accessible through Traefik on port 8080 with routing rules covering `/api/`, `/static/`, `/admin`, and `/django-rq` [docker-compose.yml:108-111]().

**Sources:** [docker-compose.yml:86-121]()

---

### CVAT UI (`cvat_ui`)

- Serves the React single-page application (SPA) with Nginx.
- Built separately and provided as the Docker image `cvat/ui:${CVAT_VERSION:-dev}` [docker-compose.yml:253]().
- Runs in its own container, depends on the server service [docker-compose.yml:255]().
- Uses port 8000, exposed internally and routed via Traefik [docker-compose.yml:257]().
- Accessible on domain root without path prefix [docker-compose.yml:259]().

**Sources:** [docker-compose.yml:251-261](), [cvat-ui/react_nginx.conf:1-47]()

---

## Background Worker Services

### Common Worker Configuration

All workers share common dependencies and environment anchors defined in `docker-compose.yml`.

- **Dependencies:** `cvat_redis_inmem`, `cvat_redis_ondisk`, `cvat_db`, and `cvat_clickhouse` [docker-compose.yml:23-32]().
- **Shared Env:** PostgreSQL host, Redis hosts, and logging configuration [docker-compose.yml:8-21]().
- **Shared Volumes:** `cvat_data`, `cvat_keys`, `cvat_logs`.

### Worker Process Mapping

The following diagram maps worker containers to their specific RQ queues and the `NUMPROCS` process management setting.

```mermaid
graph LR
    subgraph "Worker Containers"
        w_import["cvat_worker_import [NUMPROCS: 2]"]
        w_export["cvat_worker_export [NUMPROCS: 2]"]
        w_annot["cvat_worker_annotation [NUMPROCS: 1]"]
        w_chunks["cvat_worker_chunks [NUMPROCS: 2]"]
        w_utils["cvat_worker_utils [NUMPROCS: 1]"]
        w_hooks["cvat_worker_webhooks [NUMPROCS: 1]"]
    end

    subgraph "RQ Queues"
        q_import["Queue: import"]
        q_export["Queue: export"]
        q_annot["Queue: annotation"]
        q_chunks["Queue: chunks"]
        q_utils["Queues: notifications, cleaning"]
        q_hooks["Queue: webhooks"]
    end

    w_import -- "run worker import" --> q_import
    w_export -- "run worker export" --> q_export
    w_annot -- "run worker annotation" --> q_annot
    w_chunks -- "run worker chunks" --> q_chunks
    w_utils -- "run worker notifications cleaning" --> q_utils
    w_hooks -- "run worker webhooks" --> q_hooks
```

**Sources:** [docker-compose.yml:122-247]()

---

## Infrastructure and Analytics

### Traefik Reverse Proxy

- Gateway and load balancer using `traefik:v3.6` [docker-compose.yml:265]().
- Listens on host ports 8080 (app) and 8090 (dashboard) [docker-compose.yml:309-311]().
- Configured via environment variables for access log formatting and Docker provider integration [docker-compose.yml:273-301]().

**Sources:** [docker-compose.yml:263-311]()

### Analytics Stack

- **ClickHouse:** Column-store OLAP database for events [docker-compose.yml:331-342]().
- **Vector:** Log collector receiving logs on port 8282 and forwarding to ClickHouse [docker-compose.yml:344-363]().
- **Grafana:** Dashboarding tool pre-configured with the `grafana-clickhouse-datasource` [docker-compose.yml:365-418]().

**Sources:** [docker-compose.yml:331-418]()

---

## Volume and Environment Management

### Persistent Volumes

| Volume Name | Target Path in Container | Description |
| :--- | :--- | :--- |
| `cvat_db` | `/var/lib/postgresql/data` | Persistent PostgreSQL storage [docker-compose.yml:50]() |
| `cvat_data` | `/home/django/data` | Uploaded media, tasks, and job data [docker-compose.yml:114]() |
| `cvat_keys` | `/home/django/keys` | Authentication keys and certificates [docker-compose.yml:115]() |
| `cvat_logs` | `/home/django/logs` | Shared application logs [docker-compose.yml:116]() |
| `cvat_inmem_db` | `/data` | Redis in-memory persistence [docker-compose.yml:64]() |
| `cvat_cache_db` | `/var/lib/kvrocks` | Kvrocks on-disk cache storage [docker-compose.yml:79]() |

### Key Environment Variables

CVAT uses YAML anchors to maintain consistency across services.

- **`x-backend-env`**: Defines `CVAT_POSTGRES_HOST`, `CVAT_REDIS_INMEM_HOST`, and `CVAT_REDIS_ONDISK_HOST` [docker-compose.yml:8-21]().
- **`x-clickhouse-env`**: Defines connection parameters for the analytics database [docker-compose.yml:33-38]().

**Sources:** [docker-compose.yml:8-38](), [docker-compose.yml:419-427]()

---

## Supervisord and Process Management

The `cvat_server` and worker images use `supervisord` to manage internal processes.

- **Server Container**: Orchestrates the Django application (via Uvicorn) and the Nginx service [docker-compose.yml:104]().
- **Worker Containers**: Manage one or more RQ worker processes based on the `NUMPROCS` environment variable [docker-compose.yml:174]().
- **Configuration**: Configuration files are located in the `supervisord/` directory (e.g., `supervisord/server.conf` and `supervisord/worker-pool.conf`) and copied into the image during the build phase [Dockerfile:192]().

**Sources:** [Dockerfile:174-200](), [docker-compose.yml:104](), [supervisord/server.conf](), [supervisord/worker-pool.conf]()

---

# Page: Kubernetes/Helm Deployment

# Kubernetes/Helm Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helm-chart/.helmignore](helm-chart/.helmignore)
- [helm-chart/README.md](helm-chart/README.md)
- [helm-chart/cvat.values.yaml](helm-chart/cvat.values.yaml)
- [helm-chart/templates/_helpers.tpl](helm-chart/templates/_helpers.tpl)
- [helm-chart/templates/analytics/ingress.yaml](helm-chart/templates/analytics/ingress.yaml)
- [helm-chart/templates/cvat_backend/initializer/job.yml](helm-chart/templates/cvat_backend/initializer/job.yml)
- [helm-chart/templates/cvat_backend/server/deployment.yml](helm-chart/templates/cvat_backend/server/deployment.yml)
- [helm-chart/templates/cvat_backend/service.yml](helm-chart/templates/cvat_backend/service.yml)
- [helm-chart/templates/cvat_backend/storage.yml](helm-chart/templates/cvat_backend/storage.yml)
- [helm-chart/templates/cvat_backend/worker_annotation/deployment.yml](helm-chart/templates/cvat_backend/worker_annotation/deployment.yml)
- [helm-chart/templates/cvat_backend/worker_chunks/deployment.yml](helm-chart/templates/cvat_backend/worker_chunks/deployment.yml)
- [helm-chart/templates/cvat_backend/worker_consensus/deployment.yml](helm-chart/templates/cvat_backend/worker_consensus/deployment.yml)
- [helm-chart/templates/cvat_backend/worker_export/deployment.yml](helm-chart/templates/cvat_backend/worker_export/deployment.yml)
- [helm-chart/templates/cvat_backend/worker_import/deployment.yml](helm-chart/templates/cvat_backend/worker_import/deployment.yml)
- [helm-chart/templates/cvat_backend/worker_qualityreports/deployment.yml](helm-chart/templates/cvat_backend/worker_qualityreports/deployment.yml)
- [helm-chart/templates/cvat_backend/worker_utils/deployment.yml](helm-chart/templates/cvat_backend/worker_utils/deployment.yml)
- [helm-chart/templates/cvat_backend/worker_webhooks/deployment.yml](helm-chart/templates/cvat_backend/worker_webhooks/deployment.yml)
- [helm-chart/templates/cvat_frontend/deployment.yml](helm-chart/templates/cvat_frontend/deployment.yml)
- [helm-chart/templates/cvat_kvrocks/kvrocks_volumeattributeclass.yaml](helm-chart/templates/cvat_kvrocks/kvrocks_volumeattributeclass.yaml)
- [helm-chart/templates/cvat_kvrocks/secret.yml](helm-chart/templates/cvat_kvrocks/secret.yml)
- [helm-chart/templates/cvat_kvrocks/service.yml](helm-chart/templates/cvat_kvrocks/service.yml)
- [helm-chart/templates/cvat_kvrocks/statefulset.yml](helm-chart/templates/cvat_kvrocks/statefulset.yml)
- [helm-chart/templates/cvat_opa/deployment.yml](helm-chart/templates/cvat_opa/deployment.yml)
- [helm-chart/templates/cvat_opa/service.yml](helm-chart/templates/cvat_opa/service.yml)
- [helm-chart/templates/ingress.yaml](helm-chart/templates/ingress.yaml)
- [site/content/en/docs/administration/community/advanced/cvat-architecture.md](site/content/en/docs/administration/community/advanced/cvat-architecture.md)
- [site/content/en/docs/administration/community/advanced/k8s_deployment_with_helm.md](site/content/en/docs/administration/community/advanced/k8s_deployment_with_helm.md)
- [site/content/en/docs/administration/community/basics/installation.md](site/content/en/docs/administration/community/basics/installation.md)
- [site/content/en/docs/workspace/attach-cloud-storage.md](site/content/en/docs/workspace/attach-cloud-storage.md)
- [site/content/en/docs/workspace/cloud-storages.md](site/content/en/docs/workspace/cloud-storages.md)

</details>



This document outlines how to deploy CVAT using Kubernetes with Helm charts. It covers the architecture, prerequisites, installation steps, and technical configuration of the various microservices.

## Architecture Overview

CVAT's Kubernetes deployment utilizes a microservices architecture where functional components are separated into distinct deployments and stateful sets. Helm charts manage the lifecycle of these resources, including their networking, storage, and environment configuration.

### Kubernetes Resources Architecture

The following diagram maps high-level system components to their corresponding Kubernetes resources and code-defined services.

```mermaid
flowchart TD
    subgraph "Ingress Layer"
        ingress["Ingress Resource<br/>(ingress.yaml)"]
        traefik_svc["traefik Service<br/>(traefik.enabled)"]
    end

    subgraph "Frontend"
        cvat_ui_deploy["cvat-frontend Deployment<br/>(cvat_frontend/deployment.yml)"]
        cvat_ui_svc["cvat-frontend Service"]
    end

    subgraph "Backend Server"
        cvat_server_deploy["cvat-backend-server Deployment<br/>(cvat_backend/server/deployment.yml)"]
        cvat_server_svc["cvat-backend Service"]
        cvat_init_job["cvat-backend-initializer Job<br/>(cvat_backend/initializer/job.yml)"]
    end

    subgraph "Worker Deployments (RQ Workers)"
        worker_export["cvat-backend-worker-export<br/>(worker_export/deployment.yml)"]
        worker_import["cvat-backend-worker-import<br/>(worker_import/deployment.yml)"]
        worker_annotation["cvat-backend-worker-annotation<br/>(worker_annotation/deployment.yml)"]
        worker_webhooks["cvat-backend-worker-webhooks<br/>(worker_webhooks/deployment.yml)"]
        worker_quality["cvat-backend-worker-qualityreports<br/>(worker_qualityreports/deployment.yml)"]
        worker_chunks["cvat-backend-worker-chunks"]
        worker_consensus["cvat-backend-worker-consensus"]
        worker_utils["cvat-backend-worker-utils"]
    end

    subgraph "Data Tier"
        postgres_statefulset["postgresql StatefulSet<br/>(bitnami/postgresql)"]
        redis_statefulset["redis StatefulSet<br/>(bitnami/redis)"]
        kvrocks_statefulset["kvrocks StatefulSet<br/>(cvat_kvrocks/statefulset.yml)"]
        clickhouse_statefulset["clickhouse StatefulSet<br/>(bitnami/clickhouse)"]
    end

    subgraph "Storage"
        backend_pvc["cvat-backend-data PVC<br/>(cvat_backend/storage.yml)"]
    end

    subgraph "Support Services"
        opa_deploy["opa Deployment<br/>(cvat_opa/deployment.yml)"]
        vector_deploy["vector Deployment<br/>(analytics.enabled)"]
        grafana_deploy["grafana Deployment<br/>(analytics.enabled)"]
    end

    ingress --> traefik_svc
    traefik_svc --> cvat_ui_svc
    traefik_svc --> cvat_server_svc
    
    cvat_ui_svc --> cvat_ui_deploy
    cvat_server_svc --> cvat_server_deploy
    
    cvat_init_job -. "initializes DB" .-> postgres_statefulset
    
    cvat_server_deploy --> backend_pvc
    cvat_server_deploy --> postgres_statefulset
    cvat_server_deploy --> redis_statefulset
    cvat_server_deploy --> kvrocks_statefulset
    cvat_server_deploy --> opa_deploy
    
    worker_export --> backend_pvc
    worker_import --> backend_pvc
    worker_chunks --> kvrocks_statefulset
    
    vector_deploy --> clickhouse_statefulset
    grafana_deploy --> clickhouse_statefulset
```

Sources: [helm-chart/templates/cvat_backend/server/deployment.yml:1-142](), [helm-chart/templates/cvat_backend/worker_export/deployment.yml:1-110](), [helm-chart/templates/cvat_kvrocks/statefulset.yml:1-142](), [helm-chart/templates/cvat_opa/deployment.yml:1-90]()

### Helm Chart Dependencies and Structure

The CVAT Helm chart orchestrates several sub-charts and custom templates, managing configuration through a centralized `values.yaml` file.

```mermaid
flowchart TD
    subgraph "CVAT Helm Chart"
        chart_yaml["Chart.yaml"]
        values_yaml["values.yaml<br/>Main Config"]
        helpers["_helpers.tpl<br/>Shared Logic"]
    end
    
    subgraph "External Sub-charts"
        postgresql_chart["postgresql (Bitnami)"]
        nuclio_chart["nuclio (Nuclio)"]
        vector_chart["vector (Vector)"]
        clickhouse_chart["clickhouse (Bitnami)"]
        redis_chart["redis (Bitnami)"]
    end
    
    subgraph "Custom CVAT Templates"
        backend_templates["Backend Server & Workers<br/>(cvat_backend/)"]
        frontend_templates["Frontend UI<br/>(cvat_frontend/)"]
        opa_templates["OPA Policies<br/>(cvat_opa/)"]
        kvrocks_templates["Kvrocks StatefulSet<br/>(cvat_kvrocks/)"]
    end
    
    chart_yaml --> postgresql_chart
    chart_yaml --> nuclio_chart
    chart_yaml --> vector_chart
    chart_yaml --> clickhouse_chart
    chart_yaml --> redis_chart
    
    values_yaml --> backend_templates
    values_yaml --> frontend_templates
    values_yaml --> opa_templates
    values_yaml --> kvrocks_templates
    helpers -. "injects env" .-> backend_templates
```

Sources: [helm-chart/templates/_helpers.tpl:1-234](), [helm-chart/templates/cvat_backend/server/deployment.yml:1-142](), [helm-chart/templates/cvat_frontend/deployment.yml:1-80]()

## Prerequisites

*   **Kubernetes Cluster**: Version `1.23.0` or higher.
*   **Helm**: Version 3.x.
*   **Dependencies**: Run `helm dependency update` before installation [site/content/en/docs/administration/community/advanced/k8s_deployment_with_helm.md:23-27]().
*   **Storage**: 
    *   `ReadWriteMany` (RWX) support is required for shared data across backend and worker pods if scaling horizontally.
    *   `ReadWriteOnce` (RWO) for database stateful sets like PostgreSQL and Kvrocks [helm-chart/templates/cvat_kvrocks/statefulset.yml:133-134]().

## Installation

### Basic Installation

To install CVAT, create a `values.override.yaml` and run:

```bash
helm install cvat ./helm-chart -f values.override.yaml
```

For Minikube users, specific ingress and IP configurations are required to map `cvat.local` to the cluster IP [site/content/en/docs/administration/community/advanced/k8s_deployment_with_helm.md:32-48]().

## Configuration

### Core Service Values

Configuration is managed via `values.yaml`. Key parameters include:

| Component | Parameter | Description |
|-----------|-----------|-------------|
| **Backend** | `cvat.backend.image` | Docker image for Django server/workers [helm-chart/templates/cvat_backend/server/deployment.yml:48]() |
| **Backend** | `cvat.backend.numProxies` | Number of proxies in front of CVAT [helm-chart/templates/_helpers.tpl:122-123]() |
| **Kvrocks** | `cvat.kvrocks.enabled` | Enable persistent Redis-compatible cache [helm-chart/templates/cvat_kvrocks/statefulset.yml:1]() |
| **OPA** | `cvat.opa.replicas` | Scaling for Open Policy Agent [helm-chart/templates/cvat_opa/deployment.yml:11]() |

### Shared Environment Variables

The helper template `cvat.sharedBackendEnv` [helm-chart/templates/_helpers.tpl:60-177]() injects critical connection strings into all backend-related containers:

*   **Redis (In-Memory)**: `CVAT_REDIS_INMEM_HOST` defaults to `{{ .Release.Name }}-redis-master` [helm-chart/templates/_helpers.tpl:62-63]().
*   **Kvrocks (On-Disk)**: `CVAT_REDIS_ONDISK_HOST` defaults to `{{ .Release.Name }}-kvrocks` [helm-chart/templates/_helpers.tpl:77-78]().
*   **PostgreSQL**: `CVAT_POSTGRES_HOST`, `CVAT_POSTGRES_USER`, and `CVAT_POSTGRES_PASSWORD` are sourced from secrets [helm-chart/templates/_helpers.tpl:92-120]().
*   **OPA**: `CVAT_OPA_URL` points to `http://{{ .Release.Name }}-opa-service:8181` [helm-chart/templates/_helpers.tpl:125-126]().

### Health Checks

CVAT uses custom probes to ensure service availability:
*   **Backend Server**: Uses `/api/server/about` endpoint on port 8080 [helm-chart/templates/cvat_backend/server/deployment.yml:92-104]().
*   **Workers**: Executes the `django-admin workerprobe` command to verify RQ worker health [helm-chart/templates/_helpers.tpl:216-228]().
*   **Kvrocks**: Uses `redis-cli PING` to verify availability [helm-chart/templates/cvat_kvrocks/statefulset.yml:63-80]().

## Data Flow and Persistence

### Persistent Volumes

The backend requires a persistent volume for media data, logs, and keys. By default, it creates a PVC named `{{ .Release.Name }}-backend-data` [helm-chart/templates/cvat_backend/server/deployment.yml:134]().

Mount paths in backend pods:
*   `/home/django/data`: Task and project media [helm-chart/templates/cvat_backend/server/deployment.yml:69-71]().
*   `/home/django/keys`: SSH keys for git integration [helm-chart/templates/cvat_backend/server/deployment.yml:72-74]().
*   `/home/django/logs`: Application logs [helm-chart/templates/cvat_backend/server/deployment.yml:75-77]().

### Kvrocks Persistence

Kvrocks uses a `StatefulSet` with `volumeClaimTemplates` to ensure that the on-disk cache persists across pod restarts. It mounts to `/var/lib/kvrocks/db` [helm-chart/templates/cvat_kvrocks/statefulset.yml:81-83]().

## Production Considerations

### Scaling Workers

CVAT separates background tasks into different queues. In production, scale these independently based on load:
*   **Export Worker**: Handles dataset downloads [helm-chart/templates/cvat_backend/worker_export/deployment.yml:60]().
*   **Import Worker**: Handles dataset uploads [helm-chart/templates/cvat_backend/worker_import/deployment.yml:60]().
*   **Quality Reports**: Processes annotation validation [helm-chart/templates/cvat_backend/worker_qualityreports/deployment.yml:60]().
*   **Webhooks**: Handles external event notifications with a dedicated scheduler [helm-chart/templates/cvat_backend/worker_webhooks/deployment.yml:60-61]().

### External Databases

For production, it is recommended to use managed database services. Set `postgresql.enabled: false` and provide connection details via `postgresql.external.host` and associated secrets [helm-chart/templates/_helpers.tpl:97-105]().

### Smokescreen Proxy

To securely connect to private cloud storage (e.g., internal S3 or MinIO), configure `smokescreen.opts` to allow specific internal IP addresses [site/content/en/docs/administration/community/advanced/k8s_deployment_with_helm.md:173-178](). This configuration is passed to the backend via the `SMOKESCREEN_OPTS` environment variable [helm-chart/templates/_helpers.tpl:162-163]().

Sources: [helm-chart/templates/cvat_backend/server/deployment.yml:1-142](), [helm-chart/templates/_helpers.tpl:1-234](), [site/content/en/docs/administration/community/advanced/k8s_deployment_with_helm.md:1-185](), [helm-chart/templates/cvat_kvrocks/statefulset.yml:1-142]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-sdk/gen/requirements.txt](cvat-sdk/gen/requirements.txt)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/requirements/all.txt](cvat/requirements/all.txt)
- [cvat/requirements/base.in](cvat/requirements/base.in)
- [cvat/requirements/base.txt](cvat/requirements/base.txt)
- [cvat/requirements/development.in](cvat/requirements/development.in)
- [cvat/requirements/development.txt](cvat/requirements/development.txt)
- [cvat/requirements/production.in](cvat/requirements/production.in)
- [cvat/requirements/production.txt](cvat/requirements/production.txt)
- [cvat/requirements/testing.in](cvat/requirements/testing.in)
- [cvat/requirements/testing.txt](cvat/requirements/testing.txt)
- [cvat/schema.yml](cvat/schema.yml)
- [cvat/settings/development.py](cvat/settings/development.py)
- [cvat/settings/email_settings.py](cvat/settings/email_settings.py)
- [cvat/settings/production.py](cvat/settings/production.py)
- [cvat/settings/testing.py](cvat/settings/testing.py)
- [cvat/settings/testing_rest.py](cvat/settings/testing_rest.py)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [site/requirements.txt](site/requirements.txt)
- [utils/dataset_manifest/requirements.in](utils/dataset_manifest/requirements.in)
- [utils/dataset_manifest/requirements.txt](utils/dataset_manifest/requirements.txt)

</details>



This document provides a comprehensive technical reference for the configuration options available in CVAT. It details the hierarchical Django settings structure, environment variables used across services, and the data flow between configuration entities and code.

## Configuration Architecture

CVAT employs a multi-tiered configuration strategy. The backend is built on Django, utilizing a file-based settings inheritance model. These settings are further parameterized by environment variables, which are injected via Docker Compose or Kubernetes (Helm).

### Settings Inheritance Flow

The configuration starts with `base.py` and branches out into environment-specific files. The `DJANGO_SETTINGS_MODULE` environment variable determines which leaf node is loaded at runtime [Dockerfile:112-112]().

Title: Django Settings Inheritance
```mermaid
graph TD
    subgraph "Natural Language Space"
        Core["Core Logic"]
        DevEnv["Development Mode"]
        ProdEnv["Production Mode"]
        TestEnv["Test Suites"]
    end

    subgraph "Code Entity Space"
        BASE["cvat.settings.base"]
        DEV["cvat.settings.development"]
        PROD["cvat.settings.production"]
        TEST["cvat.settings.testing"]
        TEST_REST["cvat.settings.testing_rest"]
        EMAIL["cvat.settings.email_settings"]

        BASE --> DEV
        BASE --> PROD
        DEV --> TEST
        PROD --> TEST_REST
        PROD --> EMAIL
    end

    Core -.-> BASE
    DevEnv -.-> DEV
    ProdEnv -.-> PROD
    TestEnv -.-> TEST
```

**Sources:** [cvat/settings/development.py:6-6](), [cvat/settings/testing.py:9-9](), [cvat/settings/production.py:6-6](), [Dockerfile:112-112]()

## Django Settings Reference

### Environment-Specific Settings

| Settings File | Purpose | Key Overrides |
|---------------|---------|---------------|
| `base.py` | Global defaults | Database engines, default middleware, installed apps. |
| `development.py` | Local development | `DEBUG = True`, `silk` profiling, `django_extensions`. [cvat/settings/development.py:9-13]() |
| `production.py` | Deployment | `DEBUG = False`, `django_sendfile.backends.nginx`. [cvat/settings/production.py:1-20]() |
| `testing.py` | Unit/Integration tests | `sqlite3` in-memory DB, `FakeRedis` via `PatchedDiscoverRunner`. [cvat/settings/testing.py:11-16](), [cvat/settings/testing.py:80-96]() |

**Sources:** [cvat/settings/development.py:1-66](), [cvat/settings/testing.py:1-99](), [cvat/settings/production.py:1-20]()

### Testing Configuration Logic
In `testing.py`, the system uses a custom runner `PatchedDiscoverRunner` to mock external dependencies:
*   **Redis Mocking:** Uses `fakeredis` to intercept `django_rq` connections so tests do not require a live Redis instance [cvat/settings/testing.py:82-90]().
*   **Synchronous Queues:** Forces `RQ_QUEUES` to `ASYNC = False` to ensure background tasks execute immediately within the test thread [cvat/settings/testing.py:92-94]().
*   **Storage Redirection:** Redirects `DATA_ROOT`, `TASKS_ROOT`, and `MEDIA_ROOT` to a temporary directory created at runtime [cvat/settings/testing.py:18-60]().

**Sources:** [cvat/settings/testing.py:75-96](), [cvat/requirements/testing.txt:9-10]()

## Environment Variables

Environment variables are the primary mechanism for configuring CVAT in containerized environments.

### System Infrastructure
These variables define how the Django server connects to supporting microservices. Default values are often defined in `docker-compose.yml` [docker-compose.yml:8-21]().

| Variable | Description | Code Reference |
|----------|-------------|----------------|
| `CVAT_POSTGRES_HOST` | Hostname for the PostgreSQL database. | [docker-compose.yml:9-9](), [cvat/settings/development.py:64-64]() |
| `CVAT_REDIS_INMEM_HOST` | Hostname for the in-memory Redis instance. | [docker-compose.yml:10-10]() |
| `CVAT_REDIS_ONDISK_HOST` | Hostname for the persistent Kvrocks instance. | [docker-compose.yml:12-12]() |
| `CVAT_UI_HOST` | Hostname for the React frontend. | [cvat/settings/development.py:23-23]() |
| `DJANGO_SETTINGS_MODULE` | Path to the settings python module. | [Dockerfile:112-112]() |
| `CVAT_ANALYTICS` | Enables/disables ClickHouse analytics (1/0). | [docker-compose.yml:101-101]() |

### Feature Flags and Debugging
| Variable | Description | Implementation |
|----------|-------------|----------------|
| `CVAT_DEBUG_ENABLED` | If 'yes', installs `debugpy` for remote VS Code debugging. | [Dockerfile:179-182]() |
| `CLAM_AV` | If 'yes', installs and initializes ClamAV for virus scanning. | [Dockerfile:153-163]() |
| `COVERAGE_PROCESS_START` | Enables Python code coverage for sub-processes. | [Dockerfile:207-210]() |
| `ADAPTIVE_AUTO_ANNOTATION` | Enables adaptive mode for auto-annotation. | [docker-compose.yml:99-99]() |

**Sources:** [Dockerfile:112-210](), [cvat/settings/development.py:22-26](), [docker-compose.yml:8-104]()

## Dependency Configuration

CVAT manages dependencies through tiered `requirements/*.txt` files, which are compiled from `.in` files.

### Backend Dependency Stack
The backend image is built in stages to optimize size and build speed:
1.  **build-image-av:** Compiles `OpenH264` and `FFmpeg` from source [Dockerfile:35-54]().
2.  **build-image:** Generates Python wheels for dependencies like `Datumaro`, `PyAV`, and `Django` [Dockerfile:71-86]().
3.  **Final Image:** Installs pre-compiled wheels and system libraries like `libxmlsec1` and `poppler-utils` [Dockerfile:115-142]().

Title: Dependency Layer Mapping
```mermaid
graph TD
    subgraph "Dependency Layers"
        BASE_IN["cvat/requirements/base.in"]
        DEV_TXT["cvat/requirements/development.txt"]
        PROD_TXT["cvat/requirements/production.txt"]
        TEST_TXT["cvat/requirements/testing.txt"]
    end

    subgraph "Key Packages"
        D["Django 5.2.x"]
        DRF["djangorestframework"]
        DAT["Datumaro"]
        RQ["django-rq"]
        SAM["django-allauth[saml]"]
    end

    BASE_IN --> D
    BASE_IN --> DRF
    BASE_IN --> DAT
    BASE_IN --> RQ
    BASE_IN --> SAM
    DEV_TXT --"includes"--> BASE_IN
    PROD_TXT --"includes"--> BASE_IN
    TEST_TXT --"includes"--> DEV_TXT
```

**Sources:** [cvat/requirements/base.in:1-56](), [cvat/requirements/base.txt:1-300](), [cvat/requirements/development.txt:1-18](), [cvat/requirements/testing.txt:1-14]()

## Helm Chart Configuration

For Kubernetes deployments, configuration is centralized in `values.yaml`.

| Value Path | Description | Default |
|------------|-------------|---------|
| `cvat.backend.server.replicas` | Number of API server instances. | 1 [helm-chart/values.yaml:42-42]() |
| `cvat.backend.worker.export.replicas` | Number of export worker instances. | 2 [helm-chart/values.yaml:69-69]() |
| `cvat.backend.worker.import.replicas` | Number of import worker instances. | 2 [helm-chart/values.yaml:80-80]() |
| `cvat.opa.image` | Open Policy Agent image version. | `openpolicyagent/opa:1.12.2` [helm-chart/values.yaml:237-238]() |
| `cvat.backend.defaultStorage.size` | PVC size for CVAT data. | 20Gi [helm-chart/values.yaml:183-183]() |

**Sources:** [helm-chart/values.yaml:1-275](), [helm-chart/Chart.yaml:1-62]()

## Profiling and Monitoring Configuration

In development mode, CVAT integrates `django-silk` for inspection of HTTP requests and database queries.

### Silk Configuration Entity Mapping
| Configuration Setting | Code Entity / Path | Role |
|-----------------------|--------------------|------|
| `SILKY_PYTHON_PROFILER` | `silk.middleware.SilkyMiddleware` | Enables execution profiling. [cvat/settings/development.py:45-51]() |
| `SILKY_PYTHON_PROFILER_RESULT_PATH` | `os.path.join(BASE_DIR, "profiles/")` | Storage for `.prof` binary files. [cvat/settings/development.py:53-53]() |
| `SILKY_IGNORE_PATHS` | `["/admin", "/auth", ...]` | Excludes noise from profiling results. [cvat/settings/development.py:59-59]() |

**Sources:** [cvat/settings/development.py:43-60](), [cvat/requirements/development.txt:9-12]()

## Security and Authentication Settings

Authentication is configured primarily in `base.py` (via inheritance) and specialized in `email_settings.py`.

*   **CSRF Protection:** `CSRF_TRUSTED_ORIGINS` is dynamically constructed from `UI_URL` in development [cvat/settings/development.py:31-31]().
*   **Password Hashing:** In testing, `MD5PasswordHasher` is used to reduce CPU overhead during test execution [cvat/settings/testing.py:69-69]().
*   **SSO/SAML:** Enabled via `django-allauth[saml]` and configured through the IAM app [cvat/requirements/base.in:16-16]().
*   **Proxy Security:** `smokescreen` is used as an egress proxy to prevent SSRF (Server-Side Request Forgery) [Dockerfile:88-91](). It can be configured via `SMOKESCREEN_OPTS` [docker-compose.yml:21-21]().

**Sources:** [cvat/settings/development.py:31-66](), [cvat/settings/testing.py:69-69](), [Dockerfile:88-91](), [docker-compose.yml:21-21]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-yarn/action.yml](.github/actions/setup-yarn/action.yml)
- [.github/workflows/cache.yml](.github/workflows/cache.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/comment.yml](.github/workflows/comment.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/finalize-release.yml](.github/workflows/finalize-release.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/generate-allure-report.yml](.github/workflows/generate-allure-report.yml)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/prepare-release.yml](.github/workflows/prepare-release.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.github/workflows/trigger-cvat-models-images-build.yml](.github/workflows/trigger-cvat-models-images-build.yml)
- [.github/workflows/trigger-dependent-repo-update.yml](.github/workflows/trigger-dependent-repo-update.yml)
- [.github/workflows/update-python-requirements.yml](.github/workflows/update-python-requirements.yml)
- [.vscode/launch.json](.vscode/launch.json)
- [.zizmor.yml](.zizmor.yml)
- [Dockerfile.ci](Dockerfile.ci)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [site/content/en/docs/api_sdk/sdk/developer-guide.md](site/content/en/docs/api_sdk/sdk/developer-guide.md)
- [site/content/en/docs/contributing/development-environment.md](site/content/en/docs/contributing/development-environment.md)
- [site/content/en/docs/contributing/running-tests.md](site/content/en/docs/contributing/running-tests.md)

</details>



This guide provides an overview of the development process for contributing to CVAT, including architecture, tooling, build processes, and development workflows. It is intended for developers who want to understand how to set up a development environment, make changes to the codebase, and contribute to the project.

For detailed instructions on setting up your local development environment, see [Development Environment Setup](#6.1). For testing practices and running tests, see [Testing Guide](#6.2). For CI/CD processes and release procedures, see [CI/CD Pipeline](#6.3). For code quality standards and linting tools, see [Code Quality and Standards](#6.4).

---

## Development Architecture

CVAT follows a three-tier architecture. During development, the environment is typically managed via Docker Compose using `docker-compose.yml` and `docker-compose.dev.yml` [[docker-compose.dev.yml:1-122]]().

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual system components to their specific code representations.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["cvat-ui (React App)"] --> Core["cvat-core (API Wrapper)"]
        Canvas["cvat-canvas (2D)"] -.-> UI
        Canvas3D["cvat-canvas3d (3D)"] -.-> UI
    end

    subgraph "Backend Space (Django)"
        Server["cvat_server"] --> Engine["cvat.apps.engine"]
        Engine --> Models["models.py (Task, Job, Project)"]
        Engine --> ViewSets["views.py (REST Endpoints)"]
        IAM["cvat.apps.iam"] --> OPA["cvat_opa (Rego Policies)"]
    end

    subgraph "Task Queue Space (RQ)"
        Worker["cvat_worker_*"] --> SimpleWorker["cvat.rqworker.SimpleWorker"]
        SimpleWorker --> Export["export_job"]
        SimpleWorker --> Import["import_job"]
    end

    UI -- "REST API" --> ViewSets
    ViewSets -- "Enqueue" --> Worker
```
**Sources:** [[.vscode/launch.json:198-207]](), [[docker-compose.dev.yml:8-92]]()

---

## Technology Stack

### Frontend Stack

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| **TypeScript** | Type-safe development | `cvat-ui/tsconfig.json` |
| **React** | UI framework | [[cvat-ui/package.json:118]]() |
| **Yarn 4** | Package manager | [[site/content/en/docs/contributing/development-environment.md:69]]() |
| **Webpack 5** | Module bundler | `cvat-ui/webpack.config.js` |

The frontend is modularized into several packages managed via Yarn workspaces [[package.json:10-16]]().

### Backend Stack

| Technology | Purpose | Version/Reference |
|------------|---------|---------|
| **Python 3.10** | Primary language | [[site/content/en/docs/contributing/development-environment.md:86]]() |
| **Django** | Web framework | `cvat/requirements/base.txt` |
| **Redis** | In-memory cache/queue | [[docker-compose.dev.yml:111]]() |
| **PostgreSQL** | Primary database | [[docker-compose.dev.yml:9]]() |
| **Kvrocks** | On-disk Redis-compatible | [[docker-compose.dev.yml:115]]() |

**Sources:** [[site/content/en/docs/contributing/development-environment.md:86-90]](), [[docker-compose.dev.yml:8-122]]()

---

## Development Workflow

Developers typically use VS Code with pre-configured debug targets. The `.vscode/launch.json` file contains configurations for attaching to the server, workers, and the UI debugger [[.vscode/launch.json:1-210]]().

### Code-to-Workflow Integration
```mermaid
graph LR
    subgraph "Local Iteration"
        Edit["Edit Code"] --> Migrate["python manage.py migrate"]
        Migrate --> Run["yarn run start:cvat-ui"]
    end

    subgraph "Verification"
        Pytest["pytest tests/python"] --> Cypress["yarn run cypress:run"]
    end

    subgraph "CI/CD (GitHub Actions)"
        Main["main.yml"] --> Build["docker-build-push"]
        Build --> Test["rest_api_testing"]
    end

    Edit --> Pytest
    Cypress --> Main
```
**Sources:** [[.github/workflows/main.yml:1-138]](), [[site/content/en/docs/contributing/running-tests.md:60-80]]()

---

## Build and Packaging System

### Backend Docker Build
The backend build is a multi-stage process defined in the main `Dockerfile`. It involves compiling native dependencies like FFmpeg to support video processing [[site/content/en/docs/contributing/development-environment.md:120-140]]().

### SDK Generation
The CVAT Python SDK is automatically generated from the OpenAPI schema using `cvat-sdk/gen/generate.sh`. This is a critical step in the CI/CD pipeline to ensure the SDK remains in sync with the server API [[.github/workflows/main.yml:90-94]]().

```bash
# Manual SDK generation
./cvat-sdk/gen/generate.sh
```
**Sources:** [[.github/workflows/main.yml:93]](), [[site/content/en/docs/contributing/running-tests.md:49-54]]()

---

## Dependency Management

### Backend
Backend dependencies are split into logical groups within `cvat/requirements/`.
- `base.txt`: Core runtime requirements.
- `development.txt`: Tools for local development [[site/content/en/docs/contributing/development-environment.md:100]]().
- `testing.txt`: Requirements for running the test suite [[site/content/en/docs/contributing/running-tests.md:148]]().

### Frontend
Managed by Yarn 4 with `corepack` enabled.
```bash
corepack enable yarn
yarn --immutable
```
**Sources:** [[site/content/en/docs/contributing/development-environment.md:196-198]]()

---

## Testing Infrastructure Overview

CVAT utilizes several testing frameworks:
1.  **Pytest**: Used for REST API and SDK testing [[site/content/en/docs/contributing/running-tests.md:63]]().
2.  **Cypress**: Used for end-to-end UI testing [[site/content/en/docs/contributing/running-tests.md:41]]().
3.  **Django Test**: Used for internal app unit tests [[site/content/en/docs/contributing/running-tests.md:162]]().
4.  **OPA Test**: Rego policy testing for the IAM system [[.github/workflows/schedule.yml:133-139]]().

For more details, see the [Testing Guide](#6.2).

---

## CI/CD Overview

The CI/CD pipeline is implemented via GitHub Actions:
-   **Main CI** (`main.yml`): Runs on every PR to `develop`/`master`. Covers building, schema verification, and REST API testing [[.github/workflows/main.yml:1-8]]().
-   **Nightly CI** (`schedule.yml`): Runs daily. Performs exhaustive testing including OPA, unit tests, and E2E specs [[.github/workflows/schedule.yml:1-187]]().
-   **Publishing** (`publish-artifacts.yml`): Handles releases, pushing Docker images to Docker Hub, and publishing the SDK and CLI to PyPI [[.github/workflows/publish-artifacts.yml:1-61]]().

For more details, see the [CI/CD Pipeline](#6.3).

---

## Code Quality and Standards

CVAT enforces strict code quality through:
-   **Version Consistency**: The CI verifies version strings across the codebase [[.github/workflows/main.yml:37-39]]().
-   **Changelog Fragments**: The CI checks for the presence of changelog fragments [[.github/workflows/main.yml:40-42]]().
-   **Schema Consistency**: The CI verifies that `cvat/schema.yml` matches the current code [[.github/workflows/main.yml:97-112]]().
-   **Linters**: A suite of linters including `pylint`, `black`, `isort`, `eslint`, and `regal` for Rego policies [[.github/workflows/linters.yml:1-223]]().

For more details, see [Code Quality and Standards](#6.4).

**Sources:** [[.github/workflows/main.yml:38-42]](), [[.github/workflows/linters.yml:1-223]]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Dockerfile.ci](Dockerfile.ci)
- [cvat-ui/src/components/common/go-back-button.tsx](cvat-ui/src/components/common/go-back-button.tsx)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [pyproject.toml](pyproject.toml)
- [site/content/en/docs/api_sdk/sdk/developer-guide.md](site/content/en/docs/api_sdk/sdk/developer-guide.md)
- [site/content/en/docs/contributing/development-environment.md](site/content/en/docs/contributing/development-environment.md)
- [site/content/en/docs/contributing/running-tests.md](site/content/en/docs/contributing/running-tests.md)
- [site/content/en/docs/integration/human-protocol.md](site/content/en/docs/integration/human-protocol.md)
- [tests/cypress/e2e/issues_prs2/issue_8952_interpolation_impossible.js](tests/cypress/e2e/issues_prs2/issue_8952_interpolation_impossible.js)
- [tests/cypress/plugins/createZipArchive/addPlugin.js](tests/cypress/plugins/createZipArchive/addPlugin.js)
- [tests/cypress/plugins/createZipArchive/createZipArchiveCommand.js](tests/cypress/plugins/createZipArchive/createZipArchiveCommand.js)
- [tests/cypress/plugins/imageGenerator/addPlugin.js](tests/cypress/plugins/imageGenerator/addPlugin.js)
- [tests/cypress/plugins/imageGenerator/imageGeneratorCommand.js](tests/cypress/plugins/imageGenerator/imageGeneratorCommand.js)

</details>



This page provides a step-by-step guide for setting up a local development environment for CVAT, covering both backend (Python/Django) and frontend (TypeScript/React).

## Overview

CVAT development requires a multi-service stack. The backend is built on Django with asynchronous task processing via Redis Queue (RQ), while the frontend is a collection of TypeScript packages managed via Yarn workspaces.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Developer Host"
        subgraph "Backend Runtime [Python 3.10]"
            Django["manage.py runserver<br/>Port 7000"]
            RQ["RQ Workers<br/>(import, export, annotation)"]
            PyTest["pytest tests/python/"]
        end
        
        subgraph "Frontend Runtime [Node 20]"
            Yarn["Yarn Modern (4.x)"]
            WDS["Webpack Dev Server<br/>Port 3000"]
        end

        subgraph "VS Code"
            Launch["launch.json targets"]
            DebugPy["debugpy (9090-9096)"]
        end
    end
    
    subgraph "Infrastructure [Docker Compose]"
        DB["cvat_db (PostgreSQL)"]
        RedisInMem["cvat_redis_inmem"]
        RedisDisk["cvat_redis_ondisk (Kvrocks)"]
        OPA["cvat_opa (Policy Agent)"]
        ClickHouse["cvat_clickhouse (Analytics)"]
        Nuclio["nuclio (Serverless)"]
    end

    WDS -- "Proxy /api" --> Django
    Django -- "ORM" --> DB
    Django -- "Queue" --> RedisInMem
    Django -- "Cache" --> RedisDisk
    RQ -- "Process" --> Django
    Launch -- "Attach" --> DebugPy
```

**Sources:** [docker-compose.dev.yml:8-121](), [.vscode/launch.json:1-210](), [site/content/en/docs/contributing/development-environment.md:171-174]()

## Prerequisites

### System Dependencies
The following system-level packages are required for compiling native Python modules and running the frontend toolchain.

**Ubuntu 22.04/20.04:**
```bash
sudo apt-get update && sudo apt-get --no-install-recommends install -y build-essential curl git python3-dev python3-pip python3-venv python3-tk libldap2-dev libsasl2-dev libgeos-dev cargo
```

**Node.js & Yarn:**
CVAT requires Node.js 20 and Yarn Modern (4.x). The project uses `corepack` to manage Yarn versions.
```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo bash -
sudo apt-get install -y nodejs
sudo npm -g install corepack
corepack enable yarn
```

**Sources:** [site/content/en/docs/contributing/development-environment.md:12-23](), [site/content/en/docs/contributing/development-environment.md:55-70]()

## Backend Setup

### 1. Python Virtual Environment
CVAT requires Python 3.10.0 or higher [site/content/en/docs/contributing/development-environment.md:86-90](). Dependencies are split between core development and general dev tools.
```bash
git clone https://github.com/cvat-ai/cvat
cd cvat && mkdir logs keys
python3 -m venv .env
source .env/bin/activate
pip install -U pip wheel setuptools
pip install --no-binary lxml,xmlsec -r cvat/requirements/development.txt -r dev/requirements.txt
```

### 2. Infrastructure Services
Instead of installing PostgreSQL and Redis locally, use Docker Compose to run service dependencies. The `docker-compose.dev.yml` file exposes ports for local access (e.g., PostgreSQL on 5432, Redis on 6379) [docker-compose.dev.yml:9-121]().
```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d --build \
  cvat_opa cvat_db cvat_redis_inmem cvat_redis_ondisk cvat_server
```
*Note: `cvat_server` is started here to provide policy bundles to OPA.*

### 3. Initialize Database
Execute management commands to prepare the application state:
```bash
python manage.py migrate
python manage.py migrateredis
python manage.py collectstatic
python manage.py syncperiodicjobs
python manage.py createsuperuser
```

**Sources:** [site/content/en/docs/contributing/development-environment.md:95-101](), [site/content/en/docs/contributing/development-environment.md:171-191]()

## Frontend Setup

The frontend is organized as Yarn workspaces (e.g., `cvat-ui`, `cvat-core`, `cvat-canvas`).

### 1. Install Dependencies
```bash
corepack enable yarn
yarn --immutable
```

### 2. Start Development Server
```bash
yarn run start:cvat-ui
```
This starts the Webpack development server on `http://localhost:3000`. It is configured to proxy API requests to the backend.

**Sources:** [site/content/en/docs/contributing/development-environment.md:193-211]()

## VS Code Configuration & Debugging

CVAT provides a comprehensive `.vscode/launch.json` for debugging all components, including workers and the UI.

### Debug Targets

| Target Name | Type | Purpose |
|-------------|------|---------|
| `server: django` | `debugpy` | Runs the main Django server on `127.0.0.1:7000` with `CVAT_SERVERLESS=1` [.vscode/launch.json:161-183](). |
| `ui.js: debug` | `pwa-chrome` | Launches Chrome and attaches to the UI dev server on port 3000 [.vscode/launch.json:128-144](). |
| `server: RQ - worker` | `debugpy` | Runs a local RQ worker using `cvat.rqworker.SimpleWorker` for `chunks`, `annotation`, and `import` queues [.vscode/launch.json:198-212](). |
| `REST API tests: Attach to server` | `debugpy` | Attaches to a server running inside a Docker container via port 9090 [.vscode/launch.json:9-27](). |

### Debugging in Docker
To debug code running inside containers (e.g., during REST API tests):
1. Start services with debugging enabled:
   ```bash
   CVAT_DEBUG_ENABLED=yes pytest --rebuild --start-services tests/python
   ```
2. Use the "Attach" targets in VS Code. The `pathMappings` ensure that breakpoints in your local source files map correctly to `/home/django/` inside the container [.vscode/launch.json:16-25]().

**Sources:** [.vscode/launch.json:9-27](), [.vscode/launch.json:128-144](), [.vscode/launch.json:161-183](), [site/content/en/docs/contributing/running-tests.md:102-114]()

## Additional Components

### Serverless Functions (Nuclio)
For AI tools and auto-annotation, you must deploy Nuclio.
1. Start Nuclio and the serverless stack:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.dev.yml \
     -f components/serverless/docker-compose.serverless.yml up -d
   ```
2. Deploy models using the provided deployment scripts in the `serverless/` directory.

**Sources:** [site/content/en/docs/contributing/running-tests.md:11-19](), [.vscode/launch.json:169]()

### Analytics Stack
To develop analytics features, include ClickHouse and Vector:
```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d cvat_clickhouse cvat_vector
```
ClickHouse is exposed on port 8123 and Vector on 8282 for log collection [docker-compose.dev.yml:103-121]().

**Sources:** [docker-compose.dev.yml:103-121]()

## Implementation Mapping

The following diagram maps high-level development tasks to the specific code entities and scripts used to perform them.

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        T1["Run Backend Server"]
        T2["Run Frontend UI"]
        T3["Run API Tests"]
        T4["Initialize DB"]
        T5["Debug Worker"]
    end

    subgraph "Code Entity Space"
        E1["manage.py runserver"]
        E2["yarn run start:cvat-ui"]
        E3["pytest tests/python/"]
        E4["python manage.py migrate"]
        E5["manage.py rqworker"]
        E6[".vscode/launch.json"]
    end

    T1 --> E1
    T2 --> E2
    T3 --> E3
    T4 --> E4
    T5 --> E5
    E6 -- "Configures" --> E1
    E6 -- "Configures" --> E5
```

**Sources:** [site/content/en/docs/contributing/development-environment.md:186-211](), [site/content/en/docs/contributing/running-tests.md:63](), [.vscode/launch.json:198-207]()

## Code Quality Standards

The environment is configured to enforce standards via VS Code extensions and pre-commit tools.
- **Python**: Uses `black` for formatting and `isort` for import sorting with a line length of 100 [pyproject.toml:1-14]().
- **Frontend**: ESLint is configured to probe `javascript`, `typescript`, and `typescriptreact` files [.vscode/settings.json:2-6]().
- **Rego**: Policies are linted using `Regal` [site/content/en/docs/contributing/running-tests.md:225-239]().

**Sources:** [pyproject.toml:1-14](), [.vscode/settings.json:2-6](), [site/content/en/docs/contributing/running-tests.md:225-239]()

---

# Page: Testing Guide

# Testing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/analytics/clickhouse/init.py](components/analytics/clickhouse/init.py)
- [cvat-core/package.json](cvat-core/package.json)
- [cvat-data/package.json](cvat-data/package.json)
- [cvat-sdk/cvat_sdk/core/downloading.py](cvat-sdk/cvat_sdk/core/downloading.py)
- [cvat-sdk/cvat_sdk/core/helpers.py](cvat-sdk/cvat_sdk/core/helpers.py)
- [cvat-sdk/cvat_sdk/core/progress.py](cvat-sdk/cvat_sdk/core/progress.py)
- [cvat-sdk/cvat_sdk/core/proxies/issues.py](cvat-sdk/cvat_sdk/core/proxies/issues.py)
- [cvat-sdk/cvat_sdk/core/proxies/jobs.py](cvat-sdk/cvat_sdk/core/proxies/jobs.py)
- [cvat-sdk/cvat_sdk/core/proxies/model_proxy.py](cvat-sdk/cvat_sdk/core/proxies/model_proxy.py)
- [cvat-sdk/cvat_sdk/core/proxies/projects.py](cvat-sdk/cvat_sdk/core/proxies/projects.py)
- [cvat-sdk/cvat_sdk/core/proxies/tasks.py](cvat-sdk/cvat_sdk/core/proxies/tasks.py)
- [cvat-sdk/cvat_sdk/core/uploading.py](cvat-sdk/cvat_sdk/core/uploading.py)
- [package.json](package.json)
- [tests/cypress/plugins/index.js](tests/cypress/plugins/index.js)
- [tests/cypress/support/commands.js](tests/cypress/support/commands.js)
- [tests/cypress/support/commands_projects.js](tests/cypress/support/commands_projects.js)
- [tests/package.json](tests/package.json)
- [tests/python/README.md](tests/python/README.md)
- [tests/python/requirements.txt](tests/python/requirements.txt)
- [tests/python/rest_api/test_analytics.py](tests/python/rest_api/test_analytics.py)
- [tests/python/rest_api/test_check_objects_integrity.py](tests/python/rest_api/test_check_objects_integrity.py)
- [tests/python/rest_api/test_jobs.py](tests/python/rest_api/test_jobs.py)
- [tests/python/rest_api/test_projects.py](tests/python/rest_api/test_projects.py)
- [tests/python/rest_api/test_requests.py](tests/python/rest_api/test_requests.py)
- [tests/python/rest_api/test_tasks.py](tests/python/rest_api/test_tasks.py)
- [tests/python/rest_api/utils.py](tests/python/rest_api/utils.py)
- [tests/python/sdk/fixtures.py](tests/python/sdk/fixtures.py)
- [tests/python/sdk/test_issues_comments.py](tests/python/sdk/test_issues_comments.py)
- [tests/python/sdk/test_jobs.py](tests/python/sdk/test_jobs.py)
- [tests/python/sdk/test_projects.py](tests/python/sdk/test_projects.py)
- [tests/python/sdk/test_tasks.py](tests/python/sdk/test_tasks.py)
- [tests/python/sdk/util.py](tests/python/sdk/util.py)
- [tests/python/shared/assets/annotations.json](tests/python/shared/assets/annotations.json)
- [tests/python/shared/assets/cvat_db/cvat_data.tar.bz2](tests/python/shared/assets/cvat_db/cvat_data.tar.bz2)
- [tests/python/shared/assets/cvat_db/data.json](tests/python/shared/assets/cvat_db/data.json)
- [tests/python/shared/assets/jobs.json](tests/python/shared/assets/jobs.json)
- [tests/python/shared/assets/labels.json](tests/python/shared/assets/labels.json)
- [tests/python/shared/assets/projects.json](tests/python/shared/assets/projects.json)
- [tests/python/shared/assets/tasks.json](tests/python/shared/assets/tasks.json)
- [tests/python/shared/assets/users.json](tests/python/shared/assets/users.json)
- [tests/python/shared/fixtures/data.py](tests/python/shared/fixtures/data.py)
- [tests/python/shared/fixtures/init.py](tests/python/shared/fixtures/init.py)
- [tests/python/shared/utils/dump_objects.py](tests/python/shared/utils/dump_objects.py)
- [tests/python/shared/utils/helpers.py](tests/python/shared/utils/helpers.py)
- [tests/yarn.lock](tests/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This page documents the testing infrastructure in CVAT, covering `pytest` for backend services (REST API, SDK, CLI) and `Cypress` for end-to-end frontend testing.

## Testing Architecture Overview

CVAT utilizes a multi-layered testing strategy that spans from low-level unit tests to high-level end-to-end (E2E) UI tests. The infrastructure is designed to run against a fully containerized environment, ensuring consistency between local development and CI pipelines.

### Testing System Components

The following diagram illustrates the relationship between the test runners and the CVAT system under test:

**Test Infrastructure Data Flow**
```mermaid
graph TD
    subgraph "Test Runners"
        Pytest["pytest (Backend)"]
        Cypress["Cypress (Frontend)"]
    end

    subgraph "Infrastructure Layer"
        Fixtures["pytest fixtures (shared/fixtures/init.py)"]
        Commands["Cypress Commands (support/commands.js)"]
        Assets["Test Assets (data.json, images)"]
    end

    subgraph "CVAT Environment (Docker/K8s)"
        Server["cvat_server"]
        DB[("cvat_db (PostgreSQL)")]
        Redis["cvat_redis (In-memory/On-disk)"]
        Workers["RQ Workers (Import/Export/Annotation)"]
        UI["cvat_ui (React)"]
    end

    Pytest --> Fixtures
    Fixtures --> Server
    Fixtures --> DB
    Fixtures --> Redis
    
    Cypress --> Commands
    Commands --> UI
    Commands --> Server
    
    Assets --> Fixtures
    Assets --> Commands
```

Sources:
- [tests/python/shared/fixtures/init.py:38-49]()
- [tests/cypress/support/commands.js:12-24]()
- [tests/python/shared/assets/cvat_db/data.json:1-20]()

---

## Backend Testing (pytest)

Backend testing is primarily implemented using `pytest`. It covers the REST API, the Python SDK, and the CLI.

### Test Fixtures and Environment Management
The core of the backend testing infrastructure resides in `tests/python/shared/fixtures/init.py`. It manages the lifecycle of Docker containers and the database state.

| Fixture Name | Scope | Purpose |
|--------------|-------|---------|
| `restore_db_per_class` | Class | Restores the PostgreSQL database to a clean state before each test class. |
| `restore_db_per_function` | Function | Restores the database before every individual test function. |
| `container_exec_cvat` | Function | Executes a command inside the `cvat_server` container (Docker or K8s). |
| `make_api_client` | Function | Creates an `ApiClient` instance authenticated as a specific user. |

**Database Restoration Flow**
```mermaid
sequenceDiagram
    participant P as pytest
    participant F as Fixture (init.py)
    participant D as docker_exec/kube_exec
    participant DB as PostgreSQL

    P->>F: Request restore_db_per_function
    F->>D: docker_exec(Container.DB, "psql ... restore.sql")
    D->>DB: Drop 'cvat' schema
    D->>DB: Clone 'test_db' to 'cvat'
    F-->>P: Database Ready
```

Sources:
- [tests/python/shared/fixtures/init.py:217-232]()
- [tests/python/shared/fixtures/init.py:175-183]()
- [tests/python/rest_api/test_tasks.py:85-86]()

### REST API and SDK Tests
REST API tests verify endpoint behavior, permissions, and data integrity. They often use the `cvat_sdk` to perform operations, effectively testing both the API and the SDK simultaneously.

Key test classes include:
- `TestGetTasks`: Verifies task listing, visibility rules, and project-task relationships [tests/python/rest_api/test_tasks.py:86-117]().
- `TestPostJobs`: Validates job creation, specifically Ground Truth (GT) jobs and frame selection methods like `random_uniform` and `random_per_job` [tests/python/rest_api/test_jobs.py:73-105]().
- `TestGetProjects`: Tests project accessibility based on user roles (admin, owner, assignee, worker) [tests/python/rest_api/test_projects.py:52-108]().

### Test Assets
Test data is stored in `tests/python/shared/assets/`.
- `cvat_db/data.json`: Contains the initial database state (users, groups, organizations) [tests/python/shared/assets/cvat_db/data.json:1-189]().
- `cvat_db/cvat_data.tar.bz2`: Contains media files and volumes required for tasks.

Sources:
- [tests/python/rest_api/test_tasks.py:86-117]()
- [tests/python/rest_api/test_jobs.py:95-105]()
- [tests/python/shared/assets/cvat_db/data.json:1-189]()

---

## Frontend Testing (Cypress)

Frontend tests use Cypress to simulate user interactions on the UI.

### Custom Commands
CVAT extends Cypress with numerous custom commands to simplify complex workflows like authentication and canvas manipulation.

- **Authentication**: `login`, `logout`, and `prepareUserSession` [tests/cypress/support/commands.js:95-121]().
- **Canvas Interaction**: `activateCanvasShape` uses SVG coordinates to trigger mouse events on specific UI elements like `polygon`, `rect`, or `ellipse` [tests/cypress/support/commands.js:28-93]().
- **Resource Cleanup**: `deleteTasks` and `deleteProjects` allow for environment cleanup via API calls during UI tests [tests/cypress/support/commands.js:191-200](), [tests/cypress/support/commands_projects.js:52-71]().

### Headless API Interaction
Cypress tests can interact directly with the `cvat-core` (the underlying JS library) via the `window.cvat` object. This is used for "headless" setup or verification without manual UI steps.

```javascript
// Example of headless user deletion in Cypress
// [tests/cypress/support/commands.js:156-165]
Cypress.Commands.add('headlessDeleteUser', (userId) => {
    cy.intercept('DELETE', '/api/users/**').as('deleteUser');
    cy.window().then(async ($win) => {
        await $win.cvat.server.request(`/api/users/${userId}`, { method: 'DELETE' });
    });
    cy.wait('@deleteUser');
});
```

Sources:
- [tests/cypress/support/commands.js:28-93]()
- [tests/cypress/support/commands.js:156-165]()
- [tests/cypress/support/commands_projects.js:52-71]()

---

## Running Tests Locally

### Environment Setup
Before running tests, the development environment must be configured with dependencies and running services.

1. **Install Python Dependencies**:
   ```bash
   pip install -r tests/python/requirements.txt
   ```
   *Note: Requirements include `pytest`, `deepdiff`, and `cvat-sdk` components.* [tests/python/requirements.txt:1-16]()

2. **Install Node Dependencies**:
   ```bash
   yarn install
   ```
   *Note: CVAT uses a monorepo structure with workspaces for `cvat-ui`, `cvat-canvas`, and `cvat-core`.* [package.json:10-16]()

### Execution Commands

| Test Suite | Command |
|------------|---------|
| **REST API** | `pytest tests/python/rest_api/` |
| **SDK** | `pytest tests/python/sdk/` |
| **Cypress (Headed)** | `yarn --cwd tests cypress open` |
| **Cypress (Headless)** | `yarn --cwd tests cypress run` |

### Code Coverage
CVAT supports instrumenting the frontend code for coverage collection using `nyc`.
- **Instrumenting**: `yarn run instrument` [package.json:96]()
- **Collecting**: `yarn run coverage` [package.json:95]()

Sources:
- [tests/python/requirements.txt:1-16]()
- [package.json:10-16]()
- [package.json:93-98]()

---

## CI/CD Integration

Tests are automatically executed via GitHub Actions on every PR and push to `develop`/`master`.

- **REST API Testing**: Uses `pytest-xdist` for parallel execution and `allure-pytest` for reporting [tests/python/requirements.txt:1-7]().
- **Linting**: Automated linting is performed for both Python (`flake8`, `black`) and JavaScript/TypeScript (`eslint`) [package.json:99-108]().

Sources:
- [tests/python/requirements.txt:1-7]()
- [package.json:99-108]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-yarn/action.yml](.github/actions/setup-yarn/action.yml)
- [.github/workflows/cache.yml](.github/workflows/cache.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/comment.yml](.github/workflows/comment.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/finalize-release.yml](.github/workflows/finalize-release.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/generate-allure-report.yml](.github/workflows/generate-allure-report.yml)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/prepare-release.yml](.github/workflows/prepare-release.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.github/workflows/trigger-cvat-models-images-build.yml](.github/workflows/trigger-cvat-models-images-build.yml)
- [.github/workflows/trigger-dependent-repo-update.yml](.github/workflows/trigger-dependent-repo-update.yml)
- [.github/workflows/update-python-requirements.yml](.github/workflows/update-python-requirements.yml)
- [.zizmor.yml](.zizmor.yml)
- [cvat-sdk/gen/templates/openapi-generator/api_summary.mustache](cvat-sdk/gen/templates/openapi-generator/api_summary.mustache)
- [dev/update_version.py](dev/update_version.py)
- [site/README.md](site/README.md)
- [site/assets/scss/_custom.scss](site/assets/scss/_custom.scss)
- [site/build_docs.py](site/build_docs.py)
- [site/config.toml](site/config.toml)
- [site/content/en/docs/_index.md](site/content/en/docs/_index.md)
- [site/content/en/page_404.html](site/content/en/page_404.html)
- [site/layouts/404.html](site/layouts/404.html)
- [site/layouts/home.html](site/layouts/home.html)
- [site/layouts/partials/footer.html](site/layouts/partials/footer.html)
- [site/layouts/partials/head.html](site/layouts/partials/head.html)
- [site/layouts/partials/navbar.html](site/layouts/partials/navbar.html)
- [site/process_sdk_docs.py](site/process_sdk_docs.py)

</details>



## Purpose and Scope

This document explains the continuous integration and continuous delivery (CI/CD) pipeline for CVAT, including GitHub Actions workflow structure, build processes, test execution, code coverage collection, and artifact publishing procedures.

For information about setting up a local development environment and running tests manually, see [6.1 Development Environment Setup]() and [6.2 Testing Guide](). For code quality tools and linting standards, see [6.4 Code Quality and Standards]().

## Overview

The CI/CD pipeline uses GitHub Actions to automate building, testing, and deploying CVAT. The pipeline consists of multiple workflow files that trigger on different events:

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `main.yml` | Push to master/develop, Pull requests | Primary CI for all code changes [[.github/workflows/main.yml:2-11]]() |
| `schedule.yml` | Daily at 22:00 UTC | Nightly comprehensive testing [[.github/workflows/schedule.yml:1-4]]() |
| `full.yml` | Manual dispatch, Called by other workflows | On-demand full test suite [[.github/workflows/full.yml:1-13]]() |
| `publish-artifacts.yml` | GitHub release created | Publish Docker images, PyPI packages, Helm chart [[.github/workflows/publish-artifacts.yml:1-5]]() |
| `linters.yml` | Pull requests | Code style and quality checks (Bandit, Black, ESLint, Pylint, etc.) [[.github/workflows/linters.yml:1-5]]() |
| `docs.yml` | Push to master/develop, Pull requests | Documentation site build and deploy [[.github/workflows/docs.yml:2-9]]() |
| `comment.yml` | Issue comment with `/check` | Triggers `full.yml` for collaborators [[.github/workflows/comment.yml:1-5]]() |

The pipeline employs a **build-once, test-many** strategy: Docker images and SDK are built once in the `build` job, then uploaded as artifacts to be reused across all parallel test jobs to ensure consistency and reduce build time [[.github/workflows/main.yml:123-140]]().

Sources: [.github/workflows/main.yml:1-15](), [.github/workflows/schedule.yml:1-5](), [.github/workflows/full.yml:1-13](), [.github/workflows/linters.yml:1-5](), [.github/workflows/publish-artifacts.yml:1-5]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PushEvent["Push Event<br/>master/develop"]
        PREvent["Pull Request Event<br/>opened/synchronized"]
        ScheduleEvent["Cron Schedule<br/>Daily 22:00 UTC"]
        ReleaseEvent["GitHub Release<br/>published"]
        CommentEvent["Comment Event<br/>/check command"]
    end
    
    subgraph "Workflow Files"
        MainYML["main.yml<br/>Primary CI"]
        ScheduleYML["schedule.yml<br/>Nightly Tests"]
        FullYML["full.yml<br/>Full Suite"]
        PublishYML["publish-artifacts.yml<br/>Release Pipeline"]
        LintersYML["linters.yml<br/>Code Quality"]
        CommentYML["comment.yml<br/>Trigger Full CI"]
    end
    
    subgraph "Build Stage"
        SearchCache["search-cache.yml<br/>Find cached layers"]
        BuildJob["build<br/>Docker images + SDK"]
    end
    
    subgraph "Test Stage (Parallel)"
        RestAPITest["rest_api_testing<br/>pytest with matrix"]
        UnitTest["unit_testing<br/>Django + OPA"]
        E2ETest["e2e_testing<br/>Cypress with matrix"]
    end
    
    subgraph "Deploy Stage"
        PublishRelease["Release Artifacts<br/>Docker + PyPI + Helm"]
    end
    
    PushEvent --> MainYML
    PREvent --> MainYML
    ScheduleEvent --> ScheduleYML
    ReleaseEvent --> PublishYML
    CommentEvent --> CommentYML
    CommentYML --> FullYML
    
    MainYML --> SearchCache
    ScheduleYML --> SearchCache
    FullYML --> SearchCache
    
    SearchCache --> BuildJob
    
    BuildJob --> RestAPITest
    BuildJob --> UnitTest
    BuildJob --> E2ETest
    
    PublishYML --> PublishRelease
```

Sources: [.github/workflows/main.yml:2-28](), [.github/workflows/schedule.yml:1-11](), [.github/workflows/publish-artifacts.yml:1-5](), [.github/workflows/comment.yml:1-12]()

## Main CI Workflow (main.yml)

### Trigger Configuration

The main workflow runs on pushes to `master` and `develop` and on pull requests that are not drafts [[.github/workflows/main.yml:2-8]](). It ignores changes to documentation and markdown files to save resources [[.github/workflows/main.yml:9-11]](). Concurrency is managed to cancel in-progress runs on the same branch when new commits are pushed [[.github/workflows/main.yml:13-15]]().

### Build Job Pipeline

The `build` job is the foundation of the CI pipeline. It performs the following technical steps:

1.  **Version Verification**: Runs `./dev/update_version.py --verify-current` to ensure version consistency across the repository [[.github/workflows/main.yml:37-38]]().
2.  **Changelog Check**: Runs `./dev/check_changelog_fragments.py` to enforce the use of changelog fragments for new features and fixes [[.github/workflows/main.yml:40-41]]().
3.  **Docker Build**:
    *   Builds the CVAT server image using `Dockerfile` with coverage instrumentation enabled via `COVERAGE_PROCESS_START=.coveragerc` [[.github/workflows/main.yml:64-73]]().
    *   Instruments the UI code using `yarn run coverage` and builds the UI image using `Dockerfile.ui` [[.github/workflows/main.yml:75-88]]().
4.  **SDK Generation**: Executes `./cvat-sdk/gen/generate.sh` to generate the Python SDK from the OpenAPI schema [[.github/workflows/main.yml:90-96]]().
5.  **Schema and Migration Verification**:
    *   Runs `python manage.py spectacular` inside the built server image to verify the API schema matches `cvat/schema.yml` [[.github/workflows/main.yml:97-111]]().
    *   Runs `python manage.py makemigrations --check` and `python manage.py checkredismigrations` to ensure no database migrations are missing [[.github/workflows/main.yml:113-121]]().

Sources: [.github/workflows/main.yml:29-121]()

### Test Matrix

The `rest_api_testing` job uses a matrix to test different configurations, specifically focusing on the `CVAT_ALLOW_STATIC_CACHE` behavior [[.github/workflows/main.yml:141-156]]().

| Matrix Pattern | Static Cache | Purpose |
| :--- | :--- | :--- |
| `test_task_data` | `on` | Tests data processing with static cache [[.github/workflows/main.yml:148-149]]() |
| `test_task_data` | `off` | Tests data processing without static cache [[.github/workflows/main.yml:150-151]]() |
| `not test_task_data` | `off` | Tests general API endpoints without cache [[.github/workflows/main.yml:152-153]]() |
| `not test_task_data` | `on` | Tests general API endpoints with cache [[.github/workflows/main.yml:154-155]]() |

Sources: [.github/workflows/main.yml:141-204]()

## Release Procedures (publish-artifacts.yml)

When a new release is published, the `publish-artifacts.yml` workflow triggers the distribution pipeline [[.github/workflows/publish-artifacts.yml:1-5]]().

### Artifact Publishing Flow

```mermaid
graph LR
    Release["GitHub Release Event"]
    
    subgraph "Docker Hub"
        ServerImg["cvat/server"]
        UIImg["cvat/ui"]
    end
    
    subgraph "PyPI"
        SDKPkg["cvat-sdk"]
        CLIPkg["cvat-cli"]
    end
    
    subgraph "OCI Registry (Docker Hub)"
        HelmChart["cvat-helm-chart"]
    end
    
    Release --> ServerImg
    Release --> UIImg
    Release --> SDKPkg
    Release --> CLIPkg
    Release --> HelmChart
```

1.  **Docker Images**: Builds production images with `CLAM_AV=yes` and tags them with both `:latest` and the release tag [[.github/workflows/publish-artifacts.yml:14-36]]().
2.  **Python SDK & CLI**: Generates the SDK, builds source and wheel distributions for `cvat-sdk` and `cvat-cli` using `pyproject-build`, and publishes them to PyPI [[.github/workflows/publish-artifacts.yml:38-59]]().
3.  **Helm Chart**: Packages the Helm chart located in `helm-chart/` and pushes the resulting package to the OCI registry `oci://registry-1.docker.io` [[.github/workflows/publish-artifacts.yml:62-90]]().

Sources: [.github/workflows/publish-artifacts.yml:7-90]()

## SDK Generation Pipeline

The CVAT Python SDK is generated from the server's OpenAPI schema to ensure synchronization with the REST API.

```mermaid
graph TD
    Spectacular["python manage.py spectacular"]
    Schema["cvat/schema.yml"]
    GenScript["cvat-sdk/gen/generate.sh"]
    OpenAPIGen["OpenAPI Generator (via gen/requirements.txt)"]
    SDKCode["cvat-sdk/ source tree"]
    
    Spectacular -- "Export Schema" --> Schema
    Schema -- "Input" --> GenScript
    GenScript -- "Run" --> OpenAPIGen
    OpenAPIGen -- "Generate" --> SDKCode
```

The generation process involves:
1.  Extracting the schema using `drf-spectacular` [[.github/workflows/main.yml:97-102]]().
2.  Running the generation script `./cvat-sdk/gen/generate.sh` which utilizes templates and the OpenAPI Generator [[.github/workflows/main.yml:90-93]]().
3.  Verification via `Verify API schema` step which compares the generated schema against the expected output [[.github/workflows/main.yml:97-111]]().

Sources: [.github/workflows/main.yml:90-111](), [.github/workflows/publish-artifacts.yml:47-51]()

## Documentation Build Process

Documentation is managed in the `site/` directory and built using Hugo [[site/build_docs.py:25-26]]().

*   **Versioned Docs**: The `site/build_docs.py` script identifies the most recent minor version tags and generates a documentation set for each, as well as for the `develop` branch [[site/build_docs.py:19-20]]() [[site/build_docs.py:56-72]]().
*   **SDK Examples**: The script mirrors `cvat-sdk/examples/*.py` into the site assets to ensure documentation snippets are current [[site/build_docs.py:32-53]]().
*   **Deployment**: The `docs.yml` workflow automates this on pushes to main branches, deploying to `docs.cvat.ai` via GitHub Pages [[.github/workflows/docs.yml:49-67]]().

Sources: [site/build_docs.py:1-72](), [.github/workflows/docs.yml:15-66]()

## Release Preparation (prepare-release.yml)

A manual workflow `prepare-release.yml` automates the overhead of a new release [[.github/workflows/prepare-release.yml:1-8]]().

1.  **Branching**: Creates a new `release-X.Y.Z` branch [[.github/workflows/prepare-release.yml:47-49]]().
2.  **Changelog Collection**: Uses `scriv` to collect markdown fragments from `changelog.d/` into the main `CHANGELOG.md` [[.github/workflows/prepare-release.yml:51-55]]().
3.  **Version Update**: Executes `./dev/update_version.py --set="X.Y.Z"` to update version strings globally [[.github/workflows/prepare-release.yml:57-59]]().
4.  **PR Creation**: Uses the GitHub CLI (`gh pr create`) to open a pull request against `master` with release notes generated via `./dev/gh_release_notes.sh` [[.github/workflows/prepare-release.yml:70-79]]().

Sources: [.github/workflows/prepare-release.yml:1-78]()

---

# Page: Code Quality and Standards

# Code Quality and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yaml](.github/ISSUE_TEMPLATE/bug.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/setup-yarn/action.yml](.github/actions/setup-yarn/action.yml)
- [.github/workflows/cache.yml](.github/workflows/cache.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/comment.yml](.github/workflows/comment.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/finalize-release.yml](.github/workflows/finalize-release.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/generate-allure-report.yml](.github/workflows/generate-allure-report.yml)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/prepare-release.yml](.github/workflows/prepare-release.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.github/workflows/trigger-cvat-models-images-build.yml](.github/workflows/trigger-cvat-models-images-build.yml)
- [.github/workflows/trigger-dependent-repo-update.yml](.github/workflows/trigger-dependent-repo-update.yml)
- [.github/workflows/update-python-requirements.yml](.github/workflows/update-python-requirements.yml)
- [.zizmor.yml](.zizmor.yml)
- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [changelog.d/fragment.j2](changelog.d/fragment.j2)
- [changelog.d/scriv.ini](changelog.d/scriv.ini)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the code quality tools, standards, and enforcement mechanisms used in the CVAT codebase. It covers linting configurations, code formatting, pre-commit hooks, and the changelog management system.

---

## Overview

CVAT maintains code quality through multiple layers of automated checks, ensuring consistency across Python (backend), TypeScript/React (frontend), and Rego (OPA policies).

| Layer | Tools | Scope |
|-------|-------|-------|
| **Formatting** | Black, isort, Prettier | Python and Frontend style |
| **Linting** | Pylint, ESLint, Regal, Bandit, Typos | Logic, security, and style errors |
| **Pre-commit** | Husky, lint-staged | Local git hook enforcement |
| **CI Quality Gates** | GitHub Actions | Schema, migrations, and changelog verification |
| **Changelog** | Scriv | Fragment-based release notes |

---

## Python Standards and Formatting

The Python codebase follows strict formatting rules enforced by `Black` and `isort`.

### Formatting Configuration
CVAT uses a line length of 100 characters for Python code [pyproject.toml:4,13](). The configuration is centralized in `pyproject.toml`.

- **isort**: Configured with the `black` profile to ensure compatibility. It forces a separate section for `tests` and skips the `serverless` directory to avoid complex import ordering issues in Nuclio functions [pyproject.toml:1-10]().
- **Black**: Targets Python 3.10 and maintains the 100-character line limit [pyproject.toml:12-14]().

### Automated Quality Checks
The CI pipeline runs a comprehensive suite of Python linters:
- **Pylint**: Runs with `pylint -j0 .` for parallel processing, injecting `django` dependencies to understand the backend framework [ .github/workflows/linters.yml:126-133]().
- **Bandit**: Scans for common security issues in Python code [ .github/workflows/linters.yml:34]().
- **Typos**: Performs source code spell checking [ .github/workflows/linters.yml:161]().

Sources: [pyproject.toml:1-14](), [.github/workflows/linters.yml:34, 126-133, 161]()

---

## Frontend Code Standards

### Linting and Type Checking Architecture

CVAT uses a monorepo structure for the frontend, where quality tools are applied across multiple workspaces including `cvat-ui`, `cvat-core`, `cvat-canvas`, and `cvat-canvas3d`.

**Quality Tool Integration Map**
```mermaid
graph TB
    subgraph "Quality Enforcement"
        ESLint["ESLint<br/>(Logic/Style)"]
        TSC["tsc --noEmit<br/>(Type Safety)"]
        Stylelint["Stylelint<br/>(CSS/SCSS)"]
    end
    
    subgraph "CI Jobs (linters.yml)"
        J_ESLint["Job: eslint"]
        J_TS["Job: typescript"]
        J_SL["Job: stylelint"]
    end
    
    subgraph "Code Entities"
        UI["cvat-ui (React)"]
        Core["cvat-core (Logic)"]
        Canvas["cvat-canvas (2D)"]
        Canvas3D["cvat-canvas3d (3D)"]
    end
    
    J_ESLint --> ESLint
    J_TS --> TSC
    J_SL --> Stylelint
    
    ESLint --> UI & Core & Canvas
    TSC --> UI & Core & Canvas & Canvas3D
    Stylelint --> UI
```

**Workflow Details:**
- **ESLint**: Runs `yarn run eslint .` to check for logic and style errors across the frontend project [.github/workflows/linters.yml:183]().
- **TypeScript**: The `type-check` script validates type safety without emitting build files [.github/workflows/linters.yml:197]().
- **Stylelint**: Specifically targets styling consistency in CSS and SCSS files [.github/workflows/linters.yml:215]().

Sources: [.github/workflows/linters.yml:183-220]()

---

## OPA and Security Standards

### Rego Policy Linting
Security policies written in Rego for the Open Policy Agent (OPA) are validated using `Regal`.
- **Command**: `regal lint --format=github cvat/apps/*/rules` [.github/workflows/linters.yml:147]().
- **Scope**: Covers all application-level rules in the `iam` and other relevant apps.

### Infrastructure Quality
- **Hadolint**: Validates `Dockerfile` best practices and security [.github/workflows/linters.yml:67]().
- **Zizmor**: Audits GitHub Actions workflows for security vulnerabilities [.github/workflows/linters.yml:14-20]().

Sources: [.github/workflows/linters.yml:14-20, 67, 147]()

---

## Changelog Fragment System

CVAT uses a fragment-based system for managing the `CHANGELOG.md`. This prevents merge conflicts on the main changelog file when multiple contributors are working simultaneously.

### The Fragment Workflow

```mermaid
sequenceDiagram
    participant Dev as Contributor
    participant Frag as changelog.d/
    participant CI as CI Workflow (main.yml)
    participant Scriv as Scriv (Release Manager)

    Dev->>Frag: Create fragment (.md)
    Dev->>CI: Submit Pull Request
    CI->>CI: check_changelog_fragments.py
    Note over CI: Fails if fragment is missing
    Scriv->>Scriv: scriv collect --version=X.Y.Z
    Note over Scriv: Aggregates fragments into CHANGELOG.md
```

**Implementation Details:**
- **Validation**: The `build` job in `main.yml` executes `./dev/check_changelog_fragments.py` to ensure every PR has a record [.github/workflows/main.yml:41]().
- **Collection**: During release preparation, `scriv` collects fragments from `changelog.d/` and populates the main changelog [.github/workflows/prepare-release.yml:53-55]().
- **Templates**: Fragments are generated based on the template in `changelog.d/fragment.j2`.

Sources: [.github/workflows/main.yml:41](), [.github/workflows/prepare-release.yml:53-55](), [.github/PULL_REQUEST_TEMPLATE.md:24]()

---

## CI/CD Quality Gates

The CI pipeline enforces quality through specialized workflows that act as blocking gates for PRs.

### Schema and Migration Verification
The `main.yml` workflow ensures that the system's external interfaces and database state remain consistent:
1. **API Schema**: Generates the OpenAPI schema using `python manage.py spectacular` and compares it to the committed `cvat/schema.yml`. Changes require manual updates to the schema file [.github/workflows/main.yml:97-111]().
2. **Database Migrations**: Runs `python manage.py makemigrations --check` to verify no model changes are missing migration files [.github/workflows/main.yml:113-117]().
3. **Redis Migrations**: Validates filenames for custom Redis migrations using `python manage.py checkredismigrations` [.github/workflows/main.yml:118-122]().

### Version Consistency
The CI verifies that version numbers are consistent across the codebase using `./dev/update_version.py --verify-current` [.github/workflows/main.yml:37-38]().

Sources: [.github/workflows/main.yml:37-41, 97-122]()

---

## Contribution Guidelines

Contributors are required to adhere to the following checklist provided in the PR template [.github/PULL_REQUEST_TEMPLATE.md:1-34]():
1. **Branching**: Submit changes into the `develop` branch.
2. **Documentation**: Update relevant documentation (e.g., site/ content or inline docstrings).
3. **Testing**: Describe the testing environment and include new tests to cover changes.
4. **Licensing**: All code changes are submitted under the project's MIT License.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-34]()

---

# Page: SDK and CLI

# SDK and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-sdk/.gitignore](cvat-sdk/.gitignore)
- [cvat-sdk/.openapi-generator-ignore](cvat-sdk/.openapi-generator-ignore)
- [cvat-sdk/README.md](cvat-sdk/README.md)
- [cvat-sdk/cvat_sdk/core/client.py](cvat-sdk/cvat_sdk/core/client.py)
- [cvat-sdk/gen/generator-config.yml](cvat-sdk/gen/generator-config.yml)
- [cvat-sdk/pyproject.toml](cvat-sdk/pyproject.toml)
- [site/content/en/docs/api_sdk/sdk/_index.md](site/content/en/docs/api_sdk/sdk/_index.md)
- [site/content/en/docs/api_sdk/sdk/highlevel-api.md](site/content/en/docs/api_sdk/sdk/highlevel-api.md)
- [tests/python/cli/test_cli_misc.py](tests/python/cli/test_cli_misc.py)
- [tests/python/cli/util.py](tests/python/cli/util.py)
- [tests/python/sdk/self-signed.crt](tests/python/sdk/self-signed.crt)
- [tests/python/sdk/self-signed.key](tests/python/sdk/self-signed.key)
- [tests/python/sdk/test_client.py](tests/python/sdk/test_client.py)

</details>



The CVAT Python SDK (`cvat-sdk`) and Command-Line Interface (`cvat-cli`) provide programmatic and terminal-based access to the CVAT server. These tools allow developers and data scientists to automate annotation workflows, manage projects and tasks, and integrate CVAT into machine learning pipelines.

## Overview

The programmatic interface is divided into two primary components:
1.  **Python SDK**: A library providing multi-layered access to CVAT, from low-level REST wrappers to high-level object proxies [site/content/en/docs/api_sdk/sdk/_index.md:14-24]().
2.  **CLI**: A command-line utility built on top of the SDK for performing common operations like task creation, listing, and auto-annotation from a shell [tests/python/cli/test_cli_misc.py:28-36]().

### Component Architecture

The following diagram illustrates the relationship between the SDK layers and the CVAT Server.

**SDK and CLI Relationship**
```mermaid
graph TD
    subgraph "Client Environment"
        CLI["cvat-cli"] --> Core
        
        subgraph "cvat-sdk"
            PT["cvat_sdk.pytorch (Adapter)"] --> Core
            AA["cvat_sdk.auto_annotation"] --> Core
            Core["cvat_sdk.core (High-level)"] --> API["cvat_sdk.api_client (Low-level)"]
        end
    end

    subgraph "CVAT Server"
        API --> Django["Django REST API"]
    end

    classDef entity fill:#fff,stroke:#333,stroke-width:2px;
    class CLI,PT,AA,Core,API,Django entity;
```
**Sources:** [cvat-sdk/README.md:6-13](), [site/content/en/docs/api_sdk/sdk/_index.md:14-24]()

---

## Python SDK

The `cvat-sdk` library is the foundation for all Python-based interactions with CVAT. It supports authentication via credentials or access tokens and provides a `Client` class to manage sessions [cvat-sdk/cvat_sdk/core/client.py:67-97]().

### SDK Layers
*   **Low-level API (`cvat_sdk.api_client`)**: Contains auto-generated code from the OpenAPI spec. It provides direct wrappers for every REST endpoint [cvat-sdk/gen/generator-config.yml:4-6]().
*   **High-level API (`cvat_sdk.core`)**: Provides "Repository" proxies (e.g., `TasksRepo`, `ProjectsRepo`) that return local objects representing server entities. These objects simplify operations like `task.update()` or `task.fetch()` [cvat-sdk/cvat_sdk/core/client.py:30-36](), [site/content/en/docs/api_sdk/sdk/highlevel-api.md:54-75]().
*   **Specialized Adapters**: Includes a `pytorch` adapter for loading CVAT datasets directly into PyTorch `Dataset` objects and an `auto_annotation` interface for running local inference models against CVAT data [site/content/en/docs/api_sdk/sdk/_index.md:31-38]().

For details, see [Python SDK](#7.1).

**Sources:** [cvat-sdk/cvat_sdk/core/client.py:93-130](), [cvat-sdk/README.md:6-13](), [site/content/en/docs/api_sdk/sdk/_index.md:14-24](), [site/content/en/docs/api_sdk/sdk/highlevel-api.md:10-16]()

---

## CLI Reference

The `cvat-cli` tool provides a convenient way to interact with CVAT without writing Python code. It is distributed as part of the `cvat-sdk` package.

### Key Functionalities
*   **Authentication**: Supports `--auth` flags, environment variables like `CVAT_ACCESS_TOKEN`, and interactive password prompts via `getpass` [tests/python/cli/test_cli_misc.py:48-150]().
*   **Resource Management**: Commands to `create`, `ls`, and `delete` tasks and projects. It supports organization context via the `--organization` argument [tests/python/cli/test_cli_misc.py:61-101](), [tests/python/cli/util.py:66-85]().
*   **Server Compatibility**: The CLI performs version checks and warns users if the server version is incompatible with the SDK version [tests/python/cli/test_cli_misc.py:29-38]().
*   **Advanced Tools**: Includes an `auto-annotation` agent for running local models on server tasks using an event-stream based architecture [tests/python/cli/test_cli_misc.py:13-18](), [tests/python/cli/test_cli_misc.py:168-193]().

For details, see [CLI Reference](#7.2).

**Sources:** [tests/python/cli/test_cli_misc.py:28-162](), [tests/python/cli/util.py:66-94]()

---

## Entity Mapping

The following diagram bridges the high-level system concepts to the specific Python classes and repositories used in the SDK.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "System Concepts"
        T[Task]
        P[Project]
        J[Job]
        U[User]
    end

    subgraph "SDK Core Entities (cvat_sdk.core)"
        TR["TasksRepo / Task"]
        PR["ProjectsRepo / Project"]
        JR["JobsRepo / Job"]
        UR["UsersRepo / User"]
    end

    subgraph "SDK API Models (cvat_sdk.api_client.models)"
        TM["TaskRead / TaskWriteRequest"]
        PM["ProjectRead / ProjectWriteRequest"]
    end

    T -.-> TR
    P -.-> PR
    J -.-> JR
    U -.-> UR

    TR --> TM
    PR --> PM
```
**Sources:** [cvat-sdk/cvat_sdk/core/client.py:30-36](), [site/content/en/docs/api_sdk/sdk/highlevel-api.md:23-24](), [tests/python/cli/test_cli_misc.py:63-82]()

### Installation Summary
The SDK and CLI are installed via `pip`. Optional dependencies are required for advanced features like mask processing or PyTorch integration [cvat-sdk/pyproject.toml:32-34]().

| Extra | Description | Dependencies |
| :--- | :--- | :--- |
| `masks` | Support for mask-based annotations | `numpy` |
| `pytorch` | PyTorch Dataset adapters and auto-annotation | `torch`, `torchvision`, `scikit-image` |

**Sources:** [cvat-sdk/pyproject.toml:32-34](), [cvat-sdk/README.md:19-36](), [site/content/en/docs/api_sdk/sdk/_index.md:40-59]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-cli/src/cvat_cli/_internal/agent.py](cvat-cli/src/cvat_cli/_internal/agent.py)
- [cvat-cli/src/cvat_cli/_internal/agent_driver_interaction.py](cvat-cli/src/cvat_cli/_internal/agent_driver_interaction.py)
- [cvat-sdk/.gitignore](cvat-sdk/.gitignore)
- [cvat-sdk/.openapi-generator-ignore](cvat-sdk/.openapi-generator-ignore)
- [cvat-sdk/README.md](cvat-sdk/README.md)
- [cvat-sdk/cvat_sdk/attributes.py](cvat-sdk/cvat_sdk/attributes.py)
- [cvat-sdk/cvat_sdk/auto_annotation/__init__.py](cvat-sdk/cvat_sdk/auto_annotation/__init__.py)
- [cvat-sdk/cvat_sdk/auto_annotation/driver.py](cvat-sdk/cvat_sdk/auto_annotation/driver.py)
- [cvat-sdk/cvat_sdk/auto_annotation/functions/_torchvision.py](cvat-sdk/cvat_sdk/auto_annotation/functions/_torchvision.py)
- [cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_detection.py](cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_detection.py)
- [cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_instance_segmentation.py](cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_instance_segmentation.py)
- [cvat-sdk/cvat_sdk/auto_annotation/interface.py](cvat-sdk/cvat_sdk/auto_annotation/interface.py)
- [cvat-sdk/cvat_sdk/core/client.py](cvat-sdk/cvat_sdk/core/client.py)
- [cvat-sdk/cvat_sdk/core/downloading.py](cvat-sdk/cvat_sdk/core/downloading.py)
- [cvat-sdk/cvat_sdk/core/helpers.py](cvat-sdk/cvat_sdk/core/helpers.py)
- [cvat-sdk/cvat_sdk/core/progress.py](cvat-sdk/cvat_sdk/core/progress.py)
- [cvat-sdk/cvat_sdk/core/proxies/annotations.py](cvat-sdk/cvat_sdk/core/proxies/annotations.py)
- [cvat-sdk/cvat_sdk/core/proxies/issues.py](cvat-sdk/cvat_sdk/core/proxies/issues.py)
- [cvat-sdk/cvat_sdk/core/proxies/jobs.py](cvat-sdk/cvat_sdk/core/proxies/jobs.py)
- [cvat-sdk/cvat_sdk/core/proxies/model_proxy.py](cvat-sdk/cvat_sdk/core/proxies/model_proxy.py)
- [cvat-sdk/cvat_sdk/core/proxies/projects.py](cvat-sdk/cvat_sdk/core/proxies/projects.py)
- [cvat-sdk/cvat_sdk/core/proxies/tasks.py](cvat-sdk/cvat_sdk/core/proxies/tasks.py)
- [cvat-sdk/cvat_sdk/core/uploading.py](cvat-sdk/cvat_sdk/core/uploading.py)
- [cvat-sdk/cvat_sdk/datasets/__init__.py](cvat-sdk/cvat_sdk/datasets/__init__.py)
- [cvat-sdk/cvat_sdk/datasets/caching.py](cvat-sdk/cvat_sdk/datasets/caching.py)
- [cvat-sdk/cvat_sdk/datasets/common.py](cvat-sdk/cvat_sdk/datasets/common.py)
- [cvat-sdk/cvat_sdk/datasets/task_dataset.py](cvat-sdk/cvat_sdk/datasets/task_dataset.py)
- [cvat-sdk/cvat_sdk/pytorch/__init__.py](cvat-sdk/cvat_sdk/pytorch/__init__.py)
- [cvat-sdk/cvat_sdk/pytorch/_utils.py](cvat-sdk/cvat_sdk/pytorch/_utils.py)
- [cvat-sdk/cvat_sdk/pytorch/common.py](cvat-sdk/cvat_sdk/pytorch/common.py)
- [cvat-sdk/cvat_sdk/pytorch/project_dataset.py](cvat-sdk/cvat_sdk/pytorch/project_dataset.py)
- [cvat-sdk/cvat_sdk/pytorch/task_dataset.py](cvat-sdk/cvat_sdk/pytorch/task_dataset.py)
- [cvat-sdk/cvat_sdk/pytorch/transforms.py](cvat-sdk/cvat_sdk/pytorch/transforms.py)
- [cvat-sdk/gen/generator-config.yml](cvat-sdk/gen/generator-config.yml)
- [cvat-sdk/gen/postprocess.py](cvat-sdk/gen/postprocess.py)
- [cvat-sdk/gen/templates/openapi-generator/api.mustache](cvat-sdk/gen/templates/openapi-generator/api.mustache)
- [cvat-sdk/gen/templates/openapi-generator/api_client.mustache](cvat-sdk/gen/templates/openapi-generator/api_client.mustache)
- [cvat-sdk/gen/templates/openapi-generator/api_doc.mustache](cvat-sdk/gen/templates/openapi-generator/api_doc.mustache)
- [cvat-sdk/gen/templates/openapi-generator/api_doc_example.mustache](cvat-sdk/gen/templates/openapi-generator/api_doc_example.mustache)
- [cvat-sdk/gen/templates/openapi-generator/configuration.mustache](cvat-sdk/gen/templates/openapi-generator/configuration.mustache)
- [cvat-sdk/gen/templates/openapi-generator/model_doc.mustache](cvat-sdk/gen/templates/openapi-generator/model_doc.mustache)
- [cvat-sdk/pyproject.toml](cvat-sdk/pyproject.toml)
- [site/content/en/docs/api_sdk/sdk/_index.md](site/content/en/docs/api_sdk/sdk/_index.md)
- [site/content/en/docs/api_sdk/sdk/auto-annotation.md](site/content/en/docs/api_sdk/sdk/auto-annotation.md)
- [site/content/en/docs/api_sdk/sdk/highlevel-api.md](site/content/en/docs/api_sdk/sdk/highlevel-api.md)
- [site/content/en/docs/api_sdk/sdk/lowlevel-api.md](site/content/en/docs/api_sdk/sdk/lowlevel-api.md)
- [site/content/en/docs/api_sdk/sdk/pytorch-adapter.md](site/content/en/docs/api_sdk/sdk/pytorch-adapter.md)
- [tests/python/cli/test_cli_misc.py](tests/python/cli/test_cli_misc.py)
- [tests/python/cli/util.py](tests/python/cli/util.py)
- [tests/python/sdk/fixtures.py](tests/python/sdk/fixtures.py)
- [tests/python/sdk/self-signed.crt](tests/python/sdk/self-signed.crt)
- [tests/python/sdk/self-signed.key](tests/python/sdk/self-signed.key)
- [tests/python/sdk/test_api_client.py](tests/python/sdk/test_api_client.py)
- [tests/python/sdk/test_auto_annotation.py](tests/python/sdk/test_auto_annotation.py)
- [tests/python/sdk/test_client.py](tests/python/sdk/test_client.py)
- [tests/python/sdk/test_datasets.py](tests/python/sdk/test_datasets.py)
- [tests/python/sdk/test_issues_comments.py](tests/python/sdk/test_issues_comments.py)
- [tests/python/sdk/test_jobs.py](tests/python/sdk/test_jobs.py)
- [tests/python/sdk/test_projects.py](tests/python/sdk/test_projects.py)
- [tests/python/sdk/test_pytorch.py](tests/python/sdk/test_pytorch.py)
- [tests/python/sdk/test_tasks.py](tests/python/sdk/test_tasks.py)
- [tests/python/sdk/util.py](tests/python/sdk/util.py)

</details>



The CVAT Python SDK (`cvat-sdk`) provides a high-level programmatic interface for interacting with CVAT servers. It abstracts the complexity of REST API calls into a set of Pythonic proxy objects and utilities, supporting tasks such as data management, annotation CRUD, dataset export, and integration with machine learning frameworks like PyTorch.

## High-Level Client API

The central entry point for the SDK is the `Client` class. It manages sessions, authentication, and provides access to various "Repositories" (repos) that act as gateways to CVAT entities (Tasks, Projects, Jobs).

### Client Lifecycle and Configuration
The `Client` implements the context manager protocol for automatic session cleanup [cvat-sdk/cvat_sdk/core/client.py:167-172](). It supports multiple authentication methods:
*   **PasswordCredentials**: Standard username/password auth [cvat-sdk/cvat_sdk/core/client.py:68-79]().
*   **AccessTokenCredentials**: API token-based auth [cvat-sdk/cvat_sdk/core/client.py:81-89]().

The `Config` class allows users to tune SDK behavior, such as SSL verification, server version compatibility checks, and the local cache directory for data persistence [cvat-sdk/cvat_sdk/core/client.py:45-61]().

### Organization Context
The SDK supports multi-tenancy through organization slugs. Setting `client.organization_slug` ensures all subsequent requests include the `X-Organization` header [cvat-sdk/cvat_sdk/core/client.py:134-154](). A context manager `organization_context` is also provided for temporary scope changes [cvat-sdk/cvat_sdk/core/client.py:157-163]().

### System Entity Mapping
The following diagram illustrates how natural language concepts in CVAT map to specific code entities within the SDK.

**Diagram: Entity Mapping and Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ["User Task"]
        ["User Project"]
        ["User Job"]
        ["User Credentials"]
    end

    subgraph "Code_Entity_Space"
        ["cvat_sdk.core.client.Client"]
        ["cvat_sdk.core.proxies.tasks.Task"]
        ["cvat_sdk.core.proxies.tasks.TasksRepo"]
        ["cvat_sdk.core.proxies.projects.Project"]
        ["cvat_sdk.core.proxies.jobs.Job"]
        ["cvat_sdk.api_client.ApiClient"]
    end

    ["User Credentials"] --> ["cvat_sdk.core.client.Client"]
    ["cvat_sdk.core.client.Client"] --> ["cvat_sdk.core.proxies.tasks.TasksRepo"]
    ["cvat_sdk.core.proxies.tasks.TasksRepo"] -- "retrieve(id)" --> ["cvat_sdk.core.proxies.tasks.Task"]
    ["cvat_sdk.core.proxies.tasks.Task"] -- "uses" --> ["cvat_sdk.api_client.ApiClient"]
    ["cvat_sdk.core.proxies.projects.Project"] -- "contains" --> ["cvat_sdk.core.proxies.tasks.Task"]
    ["cvat_sdk.core.proxies.tasks.Task"] -- "split into" --> ["cvat_sdk.core.proxies.jobs.Job"]
```
Sources: [cvat-sdk/cvat_sdk/core/client.py:93-132](), [cvat-sdk/cvat_sdk/core/proxies/tasks.py:59-67](), [cvat-sdk/cvat_sdk/core/proxies/projects.py:37-44]()

---

## Proxy Classes and Repositories

Proxy classes provide an object-oriented interface to server-side resources. They inherit from base classes generated via `build_model_bases` to combine REST API models with high-level logic [cvat-sdk/cvat_sdk/core/proxies/tasks.py:54-56]().

### Task Proxy
The `Task` class provides methods for lifecycle management and data operations:
*   **`upload_data`**: Handles uploading local, remote, or shared files. It uses `DataUploader` for local files and polls for completion using `wait_for_completion` [cvat-sdk/cvat_sdk/core/proxies/tasks.py:70-148]().
*   **`import_annotations`**: Uploads annotation files in formats like COCO or YOLO [cvat-sdk/cvat_sdk/core/proxies/tasks.py:149-176]().
*   **`get_frame`**: Retrieves a specific frame as raw bytes [cvat-sdk/cvat_sdk/core/proxies/tasks.py:178-188]().
*   **`download_frames`**: A utility to download multiple frames and save them to disk using a pattern [cvat-sdk/cvat_sdk/core/proxies/tasks.py:213-242]().

### Annotation Management
Annotation CRUD is handled via `AnnotationCrudMixin`. It allows fetching, updating, and deleting annotations for Tasks, Jobs, and Projects [cvat-sdk/cvat_sdk/core/proxies/tasks.py:64](), [cvat-sdk/cvat_sdk/core/proxies/projects.py:74-77]().

Sources: [cvat-sdk/cvat_sdk/core/proxies/tasks.py:59-67](), [cvat-sdk/cvat_sdk/core/proxies/model_proxy.py:15-34]()

---

## Uploading and Downloading Utilities

The SDK implements specialized logic for reliable data transfer, including support for the TUS resumable upload protocol.

### TUS Protocol Implementation
The `Uploader` class manages the multi-step TUS handshake [cvat-sdk/cvat_sdk/core/uploading.py:120-176]():
1.  **`_tus_start_upload`**: Sends a POST request with the `Upload-Start` header [cvat-sdk/cvat_sdk/core/uploading.py:194-204]().
2.  **`_upload_with_tus`**: Streams file chunks (default 10MB) using PATCH requests, tracking the `Upload-Offset` to handle retries [cvat-sdk/cvat_sdk/core/uploading.py:31-118]().
3.  **`_tus_finish_upload`**: Sends a POST request with the `Upload-Finish` header to finalize the server-side processing [cvat-sdk/cvat_sdk/core/uploading.py:206-218]().

### Progress Reporting
Data transfers support progress bars through the `ProgressReporter` interface, allowing integration with libraries like `tqdm` [cvat-sdk/cvat_sdk/core/uploading.py:21-22](), [cvat-sdk/cvat_sdk/core/proxies/tasks.py:75]().

Sources: [cvat-sdk/cvat_sdk/core/uploading.py:31-118](), [cvat-sdk/cvat_sdk/core/uploading.py:120-176]()

---

## PyTorch Adapter

The `cvat_sdk.pytorch` module allows using CVAT tasks and projects directly as PyTorch `Dataset` objects.

### Dataset Classes
*   **`TaskVisionDataset`**: Represents a single CVAT task [cvat-sdk/cvat_sdk/pytorch/task_dataset.py:19-21]().
*   **`ProjectVisionDataset`**: Aggregates all tasks within a project [cvat-sdk/cvat_sdk/pytorch/project_dataset.py:13-15]().

These datasets handle frame fetching and caching automatically. When iterated, they return a tuple of `(PIL.Image, Target)`, where `Target` contains the annotations and label mappings [cvat-sdk/cvat_sdk/pytorch/common.py:16-25]().

### Transforms
The SDK provides specialized transforms to convert CVAT annotations into formats required by `torchvision` models:
*   **`ExtractSingleLabelIndex`**: For image classification [cvat-sdk/cvat_sdk/pytorch/transforms.py:31-51]().
*   **`ExtractBoundingBoxes`**: For object detection, producing `boxes` (xmin, ymin, xmax, ymax) and `labels` tensors [cvat-sdk/cvat_sdk/pytorch/transforms.py:54-102]().
*   **`ExtractInstanceMasks`**: For instance segmentation, generating binary masks for polygons or masks [cvat-sdk/cvat_sdk/pytorch/transforms.py:106-165]().

Sources: [cvat-sdk/cvat_sdk/pytorch/task_dataset.py](), [cvat-sdk/cvat_sdk/pytorch/transforms.py]()

---

## Auto-Annotation Interface

The Auto-Annotation (AA) layer enables programmatic annotation using custom Python functions.

### Function Protocols
An AA function must implement a specific protocol, such as `DetectionFunction` [cvat-sdk/cvat_sdk/auto_annotation/interface.py:180-204]():
*   **`spec`**: A `DetectionFunctionSpec` defining the labels and attributes the function can produce [cvat-sdk/cvat_sdk/auto_annotation/interface.py:36-64]().
*   **`detect`**: A method that accepts a `DetectionFunctionContext` and a `PIL.Image`, returning a list of `DetectionAnnotation` objects [cvat-sdk/cvat_sdk/auto_annotation/interface.py:201-204]().

### Execution Modes
1.  **Immediate Mode**: The `annotate_task` function runs the AA function locally against every frame of a task and uploads the results [site/content/en/docs/api_sdk/sdk/auto-annotation.md:21-29]().
2.  **Agent Mode**: The `cvat-cli` can run an AA function as a "Native Function" agent. It polls the server for jobs via an event stream, executes them locally, and sends results back [cvat-cli/src/cvat_cli/_internal/agent.py:31-49]().

**Diagram: Auto-Annotation Agent Data Flow**
```mermaid
graph LR
    subgraph "CVAT_Server"
        ["REST API /tasks/{id}/annotations"]
        ["Native Function Resource"]
    end

    subgraph "Local_Agent_Process"
        ["cvat_cli._internal.agent.py"]
        ["RecoverableExecutor"]
        ["AutoAnnotationFunction (detect)"]
    end

    ["cvat_cli._internal.agent.py"] -- "poll for requests" --> ["Native Function Resource"]
    ["Native Function Resource"] -- "job details" --> ["cvat_cli._internal.agent.py"]
    ["cvat_cli._internal.agent.py"] -- "submit" --> ["RecoverableExecutor"]
    ["RecoverableExecutor"] -- "calls" --> ["AutoAnnotationFunction (detect)"]
    ["AutoAnnotationFunction (detect)"] -- "annotations" --> ["cvat_cli._internal.agent.py"]
    ["cvat_cli._internal.agent.py"] -- "upload" --> ["REST API /tasks/{id}/annotations"]
```
Sources: [cvat-cli/src/cvat_cli/_internal/agent.py:74-108](), [cvat-sdk/cvat_sdk/auto_annotation/interface.py:180-204](), [site/content/en/docs/api_sdk/sdk/auto-annotation.md:31-45]()

---

## OpenAPI Generation Pipeline

The SDK's low-level `api_client` is generated from the CVAT OpenAPI schema.

### Generation Workflow
1.  **OpenAPI Spec**: The server provides a schema used by the generator [cvat-sdk/gen/generator-config.yml]().
2.  **Generator Config**: `cvat-sdk/gen/generator-config.yml` defines the generator settings.
3.  **Templates**: Custom Mustache templates in `cvat-sdk/gen/templates/openapi-generator/` customize the generated code (e.g., `api_client.mustache`) [cvat-sdk/gen/templates/openapi-generator/api_client.mustache]().
4.  **Post-processing**: `cvat-sdk/gen/postprocess.py` applies fixes and enhancements to the generated code, such as adjusting type hints or imports [cvat-sdk/gen/postprocess.py]().

Sources: [cvat-sdk/gen/generator-config.yml](), [cvat-sdk/gen/postprocess.py]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-cli/README.md](cvat-cli/README.md)
- [cvat-cli/src/cvat_cli/__main__.py](cvat-cli/src/cvat_cli/__main__.py)
- [cvat-cli/src/cvat_cli/_internal/agent.py](cvat-cli/src/cvat_cli/_internal/agent.py)
- [cvat-cli/src/cvat_cli/_internal/agent_driver.py](cvat-cli/src/cvat_cli/_internal/agent_driver.py)
- [cvat-cli/src/cvat_cli/_internal/agent_driver_detection.py](cvat-cli/src/cvat_cli/_internal/agent_driver_detection.py)
- [cvat-cli/src/cvat_cli/_internal/agent_driver_interaction.py](cvat-cli/src/cvat_cli/_internal/agent_driver_interaction.py)
- [cvat-cli/src/cvat_cli/_internal/agent_driver_tracking.py](cvat-cli/src/cvat_cli/_internal/agent_driver_tracking.py)
- [cvat-cli/src/cvat_cli/_internal/command_base.py](cvat-cli/src/cvat_cli/_internal/command_base.py)
- [cvat-cli/src/cvat_cli/_internal/commands_all.py](cvat-cli/src/cvat_cli/_internal/commands_all.py)
- [cvat-cli/src/cvat_cli/_internal/commands_config.py](cvat-cli/src/cvat_cli/_internal/commands_config.py)
- [cvat-cli/src/cvat_cli/_internal/commands_functions.py](cvat-cli/src/cvat_cli/_internal/commands_functions.py)
- [cvat-cli/src/cvat_cli/_internal/commands_profile.py](cvat-cli/src/cvat_cli/_internal/commands_profile.py)
- [cvat-cli/src/cvat_cli/_internal/commands_projects.py](cvat-cli/src/cvat_cli/_internal/commands_projects.py)
- [cvat-cli/src/cvat_cli/_internal/commands_tasks.py](cvat-cli/src/cvat_cli/_internal/commands_tasks.py)
- [cvat-cli/src/cvat_cli/_internal/common.py](cvat-cli/src/cvat_cli/_internal/common.py)
- [cvat-cli/src/cvat_cli/_internal/parsers.py](cvat-cli/src/cvat_cli/_internal/parsers.py)
- [cvat-cli/src/cvat_cli/_internal/utils.py](cvat-cli/src/cvat_cli/_internal/utils.py)
- [cvat-sdk/cvat_sdk/auto_annotation/__init__.py](cvat-sdk/cvat_sdk/auto_annotation/__init__.py)
- [cvat-sdk/cvat_sdk/auto_annotation/driver.py](cvat-sdk/cvat_sdk/auto_annotation/driver.py)
- [cvat-sdk/cvat_sdk/auto_annotation/functions/_torchvision.py](cvat-sdk/cvat_sdk/auto_annotation/functions/_torchvision.py)
- [cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_detection.py](cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_detection.py)
- [cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_instance_segmentation.py](cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_instance_segmentation.py)
- [cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_keypoint_detection.py](cvat-sdk/cvat_sdk/auto_annotation/functions/torchvision_keypoint_detection.py)
- [cvat-sdk/cvat_sdk/auto_annotation/interface.py](cvat-sdk/cvat_sdk/auto_annotation/interface.py)
- [cvat-ui/plugins/sam/src/ts/index.tsx](cvat-ui/plugins/sam/src/ts/index.tsx)
- [cvat-ui/plugins/sam/src/ts/inference.worker.ts](cvat-ui/plugins/sam/src/ts/inference.worker.ts)
- [site/content/en/docs/api_sdk/access_tokens.md](site/content/en/docs/api_sdk/access_tokens.md)
- [site/content/en/docs/api_sdk/cli/_index.md](site/content/en/docs/api_sdk/cli/_index.md)
- [site/content/en/docs/api_sdk/sdk/auto-annotation.md](site/content/en/docs/api_sdk/sdk/auto-annotation.md)
- [tests/python/cli/conf_threshold_function.py](tests/python/cli/conf_threshold_function.py)
- [tests/python/cli/test_cli_profile.py](tests/python/cli/test_cli_profile.py)
- [tests/python/cli/test_cli_projects.py](tests/python/cli/test_cli_projects.py)
- [tests/python/cli/test_cli_tasks.py](tests/python/cli/test_cli_tasks.py)
- [tests/python/sdk/test_auto_annotation.py](tests/python/sdk/test_auto_annotation.py)

</details>



The `cvat-cli` is a command-line interface designed for programmatic interaction with a CVAT server. It provides a subset of functionalities available in the CVAT web interface, optimized for automation, bulk operations, and integration into CI/CD pipelines.

## Overview and Installation

The tool is implemented as a Python package that utilizes the `cvat-sdk` to communicate with the CVAT REST API [cvat-cli/src/cvat_cli/__main__.py:11-20](). It supports Python 3.10 and higher [site/content/en/docs/api_sdk/cli/_index.md:49]().

**Installation:**
```bash
pip install cvat-cli
```

**General Command Structure:**
```console
$ cvat-cli <common options> <resource> <action> <options>
```
[site/content/en/docs/api_sdk/cli/_index.md:53-57]()

Sources: [cvat-cli/src/cvat_cli/__main__.py:1-20](), [site/content/en/docs/api_sdk/cli/_index.md:41-57]()

---

## Architecture and Data Flow

The CLI is structured around a `CommandGroup` pattern, where resources (tasks, projects, functions) act as primary groups containing specific action classes [cvat-cli/src/cvat_cli/_internal/command_base.py:32-49](). Commands that require server interaction utilize a `Client` instance from the SDK [cvat-cli/src/cvat_cli/_internal/common.py:61-72]().

### CLI Command Execution Flow
The following diagram illustrates how a command like `task create` is parsed and executed.

```mermaid
graph TD
    subgraph "CLI Entry Point [cvat_cli.__main__]"
        A["main()"] --> B["argparse.ArgumentParser"]
        B --> C["configure_common_arguments()"]
    end

    subgraph "Command Discovery [_internal.command_base]"
        C --> D["CommandGroup.configure_parser()"]
        D --> E["TaskCreate.execute()"]
    end

    subgraph "SDK Interaction [cvat_sdk.core]"
        E --> F["Client.tasks.create_from_data()"]
        F --> G["TaskRepository.create()"]
    end

    subgraph "REST API"
        G --> H["POST /api/tasks"]
    end

    style A stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
Sources: [cvat-cli/src/cvat_cli/__main__.py:26-43](), [cvat-cli/src/cvat_cli/_internal/command_base.py:51-61](), [cvat-cli/src/cvat_cli/_internal/commands_tasks.py:206-208](), [cvat-cli/src/cvat_cli/_internal/common.py:34-46]()

---

## Authentication Configuration

The CLI supports Personal Access Tokens (PAT) and Password authentication [site/content/en/docs/api_sdk/cli/_index.md:81-84]().

| Method | Configuration | Precedence |
| :--- | :--- | :--- |
| **PAT** | `export CVAT_ACCESS_TOKEN="<token>"` | Highest [site/content/en/docs/api_sdk/cli/_index.md:96-97]() |
| **Password** | `--auth "user:pass"` or `export PASS="pass"` | Medium [site/content/en/docs/api_sdk/cli/_index.md:108-110]() |
| **Implicit** | CLI prompts for password or uses OS user | Lowest [site/content/en/docs/api_sdk/cli/_index.md:122-125]() |

### Persistent Profiles
The CLI can store PATs in a local `auth.json` file via the `profile` command [site/content/en/docs/api_sdk/cli/_index.md:134-140](). This file is protected with filesystem permissions (`0600`) [site/content/en/docs/api_sdk/cli/_index.md:141-143]().

Sources: [site/content/en/docs/api_sdk/cli/_index.md:81-152](), [cvat-cli/src/cvat_cli/_internal/common.py:62-69]()

---

## Command Reference

### Task Operations
Managed by the `GenericTaskCommand` class, these operations interact with `client.tasks` [cvat-cli/src/cvat_cli/_internal/commands_tasks.py:32-37]().

*   **`ls`**: Lists tasks. Supports `--json` for structured output [cvat-cli/src/cvat_cli/_internal/command_base.py:97-117]().
*   **`create`**: Creates a task from local, share, or remote resources [cvat-cli/src/cvat_cli/_internal/commands_tasks.py:45-183]().
*   **`auto-annotate`**: Executes a local Python function to annotate a task [cvat-cli/src/cvat_cli/_internal/commands_tasks.py:246-278]().

### Project Operations
Managed by `GenericProjectCommand`, interacting with `client.projects` [cvat-cli/src/cvat_cli/_internal/commands_projects.py:25-30]().

*   **`backup`**: Downloads a project backup as a `.zip` file [cvat-cli/src/cvat_cli/_internal/command_base.py:134-175]().
*   **`import-dataset`**: Creates project tasks from a dataset (e.g., COCO, YOLO) [cvat-cli/src/cvat_cli/_internal/commands_projects.py:116-121]().

### Native Functions and Agent Mode
For Enterprise/Cloud versions, the CLI can run "Agents" that power CVAT's serverless AI tools using local compute resources [site/content/en/docs/api_sdk/sdk/auto-annotation.md:31-39]().

```mermaid
graph LR
    subgraph "CVAT Server [Django]"
        S["Server Request"] -- "SSE/Polling" --> A
    end

    subgraph "Local CLI Agent [_internal.agent]"
        A["run_agent()"] --> B["RecoverableExecutor"]
        B -- "ProcessPool" --> C["_worker_init()"]
        C --> D["AgentFunctionDriver.process()"]
    end

    subgraph "User Code [Auto-Annotation Function]"
        D --> E["DetectionFunction.detect()"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [cvat-cli/src/cvat_cli/_internal/agent.py:74-107](), [cvat-cli/src/cvat_cli/_internal/agent.py:115-122](), [site/content/en/docs/api_sdk/sdk/auto-annotation.md:31-39](), [cvat-sdk/cvat_sdk/auto_annotation/interface.py:180-204]()

---

## Implementation Details

### Data Upload and Chunks
When creating a task via `task create`, the CLI handles data parameters such as `chunk_size`, `image_quality`, and `sorting_method` [cvat-cli/src/cvat_cli/_internal/commands_tasks.py:76-145](). It can optionally zip chunks locally before sending them to the server via the `--use_zip_chunks` flag [cvat-cli/src/cvat_cli/_internal/commands_tasks.py:160-163]().

### Auto-Annotation Agent Logic
The `run-agent` command starts a loop that polls for requests [cvat-cli/src/cvat_cli/_internal/agent.py:659](). It uses an `_ExponentialBackoff` strategy when no requests are pending [cvat-cli/src/cvat_cli/_internal/agent.py:60-71](). 

Key components in the agent lifecycle:
*   **`RecoverableExecutor`**: A wrapper around `ProcessPoolExecutor` that recreates the worker if it crashes [cvat-cli/src/cvat_cli/_internal/agent.py:74-89]().
*   **`FunctionLoader`**: Dynamically imports the user's Python module or file and instantiates the `AutoAnnotationFunction` [cvat-cli/src/cvat_cli/_internal/common.py:121-149]().
*   **`_TaskCacheLimiter`**: Manages disk usage by deleting least-recently used task data from the local cache, keeping at most 10 tasks [cvat-cli/src/cvat_cli/_internal/agent.py:139-154]().

Sources: [cvat-cli/src/cvat_cli/_internal/commands_tasks.py:76-163](), [cvat-cli/src/cvat_cli/_internal/agent.py:60-154](), [cvat-cli/src/cvat_cli/_internal/common.py:121-149]()

---

## Usage Examples

### Creating a Task with Labels
```bash
cvat-cli task create "New Task" \
  --labels '[{"name": "car", "type": "rectangle"}]' \
  local image1.jpg image2.jpg
```
[site/content/en/docs/api_sdk/cli/_index.md:163-165]()

### Running an Auto-Annotation Agent
To host a local model as a CVAT "Native Function":
1. Create the function record on the server:
   ```bash
   cvat-cli function create-native "MyModel" --function-file ./model.py
   ```
   [cvat-cli/src/cvat_cli/_internal/commands_functions.py:20-71]()
2. Start the agent to process requests:
   ```bash
   cvat-cli function run-agent <FUNCTION_ID> --function-file ./model.py
   ```
   [cvat-cli/src/cvat_cli/_internal/commands_functions.py:101-127]()

Sources: [site/content/en/docs/api_sdk/cli/_index.md:163-165](), [cvat-cli/src/cvat_cli/_internal/commands_functions.py:20-127]()

---

# Page: Labels and Annotation Types

# Labels and Annotation Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/20260813_145620_mzhiltsov_update_schema.md](changelog.d/20260813_145620_mzhiltsov_update_schema.md)
- [changelog.d/20260814_082117_sekachev.bs_fixed_10228.md](changelog.d/20260814_082117_sekachev.bs_fixed_10228.md)
- [changelog.d/20260814_132543_parman_fix_11034.md](changelog.d/20260814_132543_parman_fix_11034.md)
- [cvat-core/src/labels.ts](cvat-core/src/labels.ts)
- [cvat-ui/src/components/labels-editor/common.ts](cvat-ui/src/components/labels-editor/common.ts)
- [cvat-ui/src/components/labels-editor/constructor-viewer-item.tsx](cvat-ui/src/components/labels-editor/constructor-viewer-item.tsx)
- [cvat-ui/src/components/labels-editor/label-form.tsx](cvat-ui/src/components/labels-editor/label-form.tsx)
- [cvat-ui/src/components/labels-editor/labels-editor.tsx](cvat-ui/src/components/labels-editor/labels-editor.tsx)
- [cvat-ui/src/components/labels-editor/pick-from-model.tsx](cvat-ui/src/components/labels-editor/pick-from-model.tsx)
- [cvat-ui/src/components/labels-editor/raw-viewer.tsx](cvat-ui/src/components/labels-editor/raw-viewer.tsx)
- [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx](cvat-ui/src/components/labels-editor/skeleton-configurator.tsx)
- [cvat-ui/src/components/labels-editor/skeleton-element-context-menu.tsx](cvat-ui/src/components/labels-editor/skeleton-element-context-menu.tsx)
- [cvat-ui/src/components/labels-editor/styles.scss](cvat-ui/src/components/labels-editor/styles.scss)
- [cvat-ui/src/components/model-runner-modal/detector-runner.tsx](cvat-ui/src/components/model-runner-modal/detector-runner.tsx)
- [cvat-ui/src/components/model-runner-modal/labels-mapper.tsx](cvat-ui/src/components/model-runner-modal/labels-mapper.tsx)
- [cvat-ui/src/components/model-runner-modal/object-mapper.tsx](cvat-ui/src/components/model-runner-modal/object-mapper.tsx)
- [cvat-ui/src/components/model-runner-modal/styles.scss](cvat-ui/src/components/model-runner-modal/styles.scss)
- [cvat-ui/src/utils/compute-text-color.ts](cvat-ui/src/utils/compute-text-color.ts)
- [cvat/apps/lambda_manager/serializers.py](cvat/apps/lambda_manager/serializers.py)
- [tests/cypress/e2e/actions_projects_models/case_116_creating_project_by_inserting_labels_from_task.js](tests/cypress/e2e/actions_projects_models/case_116_creating_project_by_inserting_labels_from_task.js)
- [tests/cypress/e2e/actions_tasks/case_117_paste_labels_from_another_task.js](tests/cypress/e2e/actions_tasks/case_117_paste_labels_from_another_task.js)
- [tests/cypress/e2e/actions_tasks/case_66_rename_label_raw_editor.js](tests/cypress/e2e/actions_tasks/case_66_rename_label_raw_editor.js)
- [tests/cypress/e2e/issues_prs/issue_2411_deleting_attributes.js](tests/cypress/e2e/issues_prs/issue_2411_deleting_attributes.js)
- [tests/cypress/e2e/issues_prs2/issue_1498_message_ui_raw_labels_wrong.js](tests/cypress/e2e/issues_prs2/issue_1498_message_ui_raw_labels_wrong.js)

</details>



This page documents the CVAT label system, the hierarchy of annotation types, and the integration between labels and annotation objects. Labels define the schema (metadata) for annotations, while annotation objects represent the actual geometric or semantic data on a frame.

## Label System and Attributes

Labels in CVAT are structured entities that define what can be annotated within a project or task. Each label contains a name, a color, and a set of attributes. Attributes are metadata fields attached to a label, supporting several input types: `SELECT`, `RADIO`, `CHECKBOX`, `TEXT`, and `NUMBER` [cvat-ui/src/components/labels-editor/label-form.tsx:29-35]().

### Label Structure
The system distinguishes between basic labels and complex structures like skeletons. A label's behavior is often dictated by its `LabelType` [cvat-ui/src/components/labels-editor/common.ts:7-8](). Validation for these structures is handled by `validateParsedLabel` which ensures unique names and correct attribute formats [cvat-ui/src/components/labels-editor/common.ts:105-145]().

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `SerializedLabel` | The interface for label data transferred between client and server. | [cvat-ui/src/components/labels-editor/common.ts:16]() |
| `AttributeType` | Enum defining UI elements for attribute input (Select, Radio, etc.). | [cvat-ui/src/components/labels-editor/label-form.tsx:29-35]() |
| `SkeletonConfiguration` | Specific structure for labels containing sublabels and an SVG template. | [cvat-ui/src/components/labels-editor/common.ts:10-14]() |
| `LabelOptColor` | Type alias for SerializedLabel used during editor operations. | [cvat-ui/src/components/labels-editor/common.ts:16]() |

For details on managing labels via the UI, see [Label Editor](#8.1).

## Annotation Type Hierarchy

CVAT implements a robust class hierarchy for annotation objects in `cvat-core`. Objects are generally categorized as **Shapes** (fixed to a single frame), **Tracks** (interpolated across multiple frames), or **Tags** (frame-level classification).

### Code Entity Space Mapping
The following diagram illustrates how natural language annotation concepts map to the internal class hierarchy.

Title: Annotation Object Class Hierarchy
```mermaid
classDiagram
    class "Drawn" ["Drawn (cvat-core/src/annotations-objects)"] {
        <<abstract>>
        +clientID: number
        +label: Label
        +attributes: Map
    }
    class "Shape" ["Shape (cvat-core/src/annotations-objects/shape.ts)"] {
        +points: number[]
        +occluded: boolean
        +outside: boolean
        +toJSON()
    }
    class "Track" ["Track (cvat-core/src/annotations-objects/track.ts)"] {
        +shapes: Record~number, TrackedShape~
        +getPosition(frame)
    }
    class "Tag" ["Tag (cvat-core/src/annotations-objects/tag.ts)"] {
        +toJSON()
    }
    class "SkeletonShape" ["SkeletonShape (cvat-core/src/annotations-objects/skeleton-shape.ts)"] {
        +elements: Shape[]
    }
    class "SkeletonTrack" ["SkeletonTrack (cvat-core/src/annotations-objects/skeleton-track.ts)"] {
        +elements: Track[]
    }

    "Drawn" <|-- "Shape"
    "Drawn" <|-- "Track"
    "Drawn" <|-- "ImageObject"
    "ImageObject" <|-- "Tag"
    "Shape" <|-- "SkeletonShape"
    "Track" <|-- "SkeletonTrack"
```
Sources: [cvat-core/src/labels.ts:15-25](), [cvat-ui/src/components/labels-editor/common.ts:147-150]().

For a full list of geometric types (Rectangle, Polygon, Mask, etc.), see [Annotation Object Types](#8.2).

## Skeleton Configurator

The Skeleton Configurator is a specialized tool within the Label Editor used to define hierarchical "keypoint" structures. It allows users to:
1.  **Define Keypoints**: Create sublabels that represent individual joints or points [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:85]().
2.  **Define Edges**: Draw connections between keypoints to form a skeletal structure [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:194-199]().
3.  **SVG Template**: The configurator generates an SVG template that stores the spatial relationship between sublabels. The `toSVGCoord` utility handles coordinate transformations during this process [cvat-ui/src/components/labels-editor/common.ts:195-205]().

When a Skeleton is annotated, the system instantiates a `SkeletonShape` or `SkeletonTrack` which manages a collection of child objects for each keypoint.

Sources: [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:64-111](), [cvat-ui/src/components/labels-editor/common.ts:147-178]().

## Model-Runner Integration

The Model-Runner enables auto-annotation by mapping labels from an AI model (e.g., a Nuclio function) to the labels defined in a CVAT task.

### Label Mapping Logic
Because model labels often differ from task labels, the `DetectorRunner` component provides a `LabelsMapperComponent` [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:24](). This allows users to:
*   Map model class names to task label names using `FullMapping` [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:24]().
*   Map model attributes to task attributes.
*   Configure thresholds, Region of Interest (ROI), and cleanup options [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:47-54]().

The backend uses `FunctionCallRequestSerializer` to process these mappings when triggering Nuclio functions [cvat/apps/lambda_manager/serializers.py:28-51]().

Title: Model to Task Label Mapping Flow
```mermaid
graph TD
    subgraph "Model Space (MLModel)"
        M_Label["MLModel.labels"]
    end

    subgraph "Mapping Logic (detector-runner.tsx)"
        MapFunc["convertMappingToServer(mapping: FullMapping)"]
        UI_Map["LabelsMapperComponent"]
        Body["AnnotateTaskRequestBody"]
    end

    subgraph "Task Space (engine.Label)"
        T_Label["task.labels"]
    end

    subgraph "Backend API (lambda_manager)"
        Serial["FunctionCallRequestSerializer"]
    end

    M_Label --> UI_Map
    T_Label --> UI_Map
    UI_Map --> MapFunc
    MapFunc --> Body
    Body --> Serial
    Serial -->|JSON| Nuclio["Nuclio / Serverless"]
```
Sources: [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:56-73](), [cvat/apps/lambda_manager/serializers.py:9-21](), [cvat-ui/src/components/model-runner-modal/object-mapper.tsx:31-48]().

## Related Pages
*   **[Label Editor](#8.1)**: Deep dive into the UI for creating and editing labels, attributes, and skeleton templates.
*   **[Annotation Object Types](#8.2)**: Detailed technical specifications for every geometric annotation type and their interpolation logic.

Sources: [cvat-ui/src/components/labels-editor/labels-editor.tsx:43-55](), [cvat-ui/src/components/labels-editor/raw-viewer.tsx:137-152]().

---

# Page: Label Editor

# Label Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/20260813_145620_mzhiltsov_update_schema.md](changelog.d/20260813_145620_mzhiltsov_update_schema.md)
- [changelog.d/20260814_082117_sekachev.bs_fixed_10228.md](changelog.d/20260814_082117_sekachev.bs_fixed_10228.md)
- [changelog.d/20260814_132543_parman_fix_11034.md](changelog.d/20260814_132543_parman_fix_11034.md)
- [cvat-core/src/labels.ts](cvat-core/src/labels.ts)
- [cvat-ui/src/components/labels-editor/common.ts](cvat-ui/src/components/labels-editor/common.ts)
- [cvat-ui/src/components/labels-editor/constructor-viewer-item.tsx](cvat-ui/src/components/labels-editor/constructor-viewer-item.tsx)
- [cvat-ui/src/components/labels-editor/label-form.tsx](cvat-ui/src/components/labels-editor/label-form.tsx)
- [cvat-ui/src/components/labels-editor/labels-editor.tsx](cvat-ui/src/components/labels-editor/labels-editor.tsx)
- [cvat-ui/src/components/labels-editor/pick-from-model.tsx](cvat-ui/src/components/labels-editor/pick-from-model.tsx)
- [cvat-ui/src/components/labels-editor/raw-viewer.tsx](cvat-ui/src/components/labels-editor/raw-viewer.tsx)
- [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx](cvat-ui/src/components/labels-editor/skeleton-configurator.tsx)
- [cvat-ui/src/components/labels-editor/skeleton-element-context-menu.tsx](cvat-ui/src/components/labels-editor/skeleton-element-context-menu.tsx)
- [cvat-ui/src/components/labels-editor/styles.scss](cvat-ui/src/components/labels-editor/styles.scss)
- [cvat-ui/src/components/model-runner-modal/detector-runner.tsx](cvat-ui/src/components/model-runner-modal/detector-runner.tsx)
- [cvat-ui/src/components/model-runner-modal/labels-mapper.tsx](cvat-ui/src/components/model-runner-modal/labels-mapper.tsx)
- [cvat-ui/src/components/model-runner-modal/object-mapper.tsx](cvat-ui/src/components/model-runner-modal/object-mapper.tsx)
- [cvat-ui/src/components/model-runner-modal/styles.scss](cvat-ui/src/components/model-runner-modal/styles.scss)
- [cvat-ui/src/utils/compute-text-color.ts](cvat-ui/src/utils/compute-text-color.ts)
- [cvat/apps/lambda_manager/serializers.py](cvat/apps/lambda_manager/serializers.py)
- [tests/cypress/e2e/actions_projects_models/case_116_creating_project_by_inserting_labels_from_task.js](tests/cypress/e2e/actions_projects_models/case_116_creating_project_by_inserting_labels_from_task.js)
- [tests/cypress/e2e/actions_tasks/case_117_paste_labels_from_another_task.js](tests/cypress/e2e/actions_tasks/case_117_paste_labels_from_another_task.js)
- [tests/cypress/e2e/actions_tasks/case_66_rename_label_raw_editor.js](tests/cypress/e2e/actions_tasks/case_66_rename_label_raw_editor.js)
- [tests/cypress/e2e/issues_prs/issue_2411_deleting_attributes.js](tests/cypress/e2e/issues_prs/issue_2411_deleting_attributes.js)
- [tests/cypress/e2e/issues_prs2/issue_1498_message_ui_raw_labels_wrong.js](tests/cypress/e2e/issues_prs2/issue_1498_message_ui_raw_labels_wrong.js)

</details>



The Label Editor is a critical UI component in CVAT used for defining the taxonomy of a Project or Task. It supports complex label structures including hierarchical attributes, skeleton configurations with SVG templates, and automated label mapping from AI models.

## Architecture Overview

The Label Editor is implemented as a set of React components located in `cvat-ui/src/components/labels-editor/` [cvat-ui/src/components/labels-editor/labels-editor.tsx:1-40](). It operates in three primary modes: `SHOW` (viewing existing labels), `CREATE` (adding new labels), and `UPDATE` (modifying existing labels and their attributes) [cvat-ui/src/components/labels-editor/labels-editor.tsx:20-24]().

### Data Flow and State Management

The component manages internal state for `savedLabels` (those with IDs >= 0 from the server) and `unsavedLabels` (local additions with negative temporary IDs generated by `idGenerator`) [cvat-ui/src/components/labels-editor/labels-editor.tsx:34-40](), [cvat-ui/src/components/labels-editor/common.ts:181-183]().

**Entity Relationship Diagram:**

```mermaid
classDiagram
    class LabelsEditor {
        +state: LabelsEditorState
        +handleCreate(label)
        +handleUpdate(label)
        +handleDelete(label)
    }
    class ConstructorViewer {
        <<component>>
        +labels: LabelOptColor[]
    }
    class LabelForm {
        <<component>>
        +handleSubmit(values)
        +addAttribute()
    }
    class SkeletonConfigurator {
        <<component>>
        +setupSkeleton(svg, labels)
    }
    class RawViewer {
        <<component>>
        +handleSubmit(values)
    }

    LabelsEditor *-- ConstructorViewer
    LabelsEditor *-- LabelForm : "via ConstructorCreator/Updater"
    LabelForm *-- SkeletonConfigurator : "for Skeleton types"
    LabelsEditor *-- RawViewer : "JSON mode"
```
Sources: [cvat-ui/src/components/labels-editor/labels-editor.tsx:13-53](), [cvat-ui/src/components/labels-editor/label-form.tsx:49-57](), [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:64-81](), [cvat-ui/src/components/labels-editor/raw-viewer.tsx:137-143]()

## Label Form and Attributes

The `LabelForm` class handles the configuration of individual labels. It utilizes `antd` forms to collect data such as label name, color, and type [cvat-ui/src/components/labels-editor/label-form.tsx:65-122]().

### Attribute Types
CVAT supports five attribute types defined in the `AttributeType` enum [cvat-ui/src/components/labels-editor/label-form.tsx:29-35]():

| Type | UI Representation | Description |
| :--- | :--- | :--- |
| `SELECT` | Dropdown | A list of predefined values. |
| `RADIO` | Radio Buttons | Mutually exclusive selection. |
| `CHECKBOX` | Checkbox | Boolean toggle. |
| `TEXT` | Input Field | Arbitrary string input. |
| `NUMBER` | Number Input | Numeric values, supports range via `min;max;step` triple in `values` [cvat-ui/src/components/labels-editor/label-form.tsx:91-92](), [cvat-ui/src/components/labels-editor/common.ts:21-48](). |

Attributes also include a `mutable` property, which determines if the attribute value can be changed frame-by-frame during annotation [cvat-ui/src/components/labels-editor/label-form.tsx:135]().

Sources: [cvat-ui/src/components/labels-editor/label-form.tsx:29-140](), [cvat-ui/src/components/labels-editor/common.ts:21-48]()

## Skeleton Configurator

The `SkeletonConfigurator` provides a visual interface for designing hierarchical "Skeleton" labels. It allows users to define points (nodes) and edges (links) that form a template [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:1-60]().

### Implementation Details
- **Canvas Rendering**: Uses an HTML5 Canvas for background images (e.g., for tracing) and an SVG overlay for the skeleton structure [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:74-75](), [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:143-156]().
- **Coordinate Mapping**: Employs `toSVGCoord` utility to translate screen coordinates to the internal 100x100 SVG viewBox [cvat-ui/src/components/labels-editor/common.ts:195-206]().
- **State Logic**: Tracks the `activeTool` (point, join, delete, drag) to manage user interactions with the SVG elements [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:45-51]().

**Skeleton SVG Interaction Flow:**

```mermaid
sequenceDiagram
    participant User
    participant SC as SkeletonConfigurator
    participant SVG as SVGSVGElement
    participant Common as common.ts

    User->>SC: Select 'point' tool
    User->>SVG: Click on Canvas
    SVG->>SC: onSVGClick(event)
    SC->>Common: toSVGCoord(svg, [clientX, clientY])
    Common-->>SC: [x, y] coordinates
    SC->>SVG: appendChild(circle)
    SC->>SC: Update labels record with new sublabel
```
Sources: [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:190-201](), [cvat-ui/src/components/labels-editor/common.ts:195-206]()

## Raw JSON Viewer

The `RawViewer` allows power users to edit labels directly in JSON format. It includes validation logic to ensure the manual input matches the `SerializedLabel` interface [cvat-ui/src/components/labels-editor/raw-viewer.tsx:57-81]().

Key functions:
- `validateParsedLabel`: Recursively validates label names, IDs, colors, and attributes [cvat-ui/src/components/labels-editor/common.ts:105-179]().
- `replaceTrailingCommas`: A utility to sanitize JSON input before parsing [cvat-ui/src/components/labels-editor/raw-viewer.tsx:20-22]().
- `transformSkeletonSVG`: Synchronizes `data-label-id` and `data-label-name` in skeleton SVG strings during raw edits to ensure consistency [cvat-ui/src/components/labels-editor/raw-viewer.tsx:24-55]().

Sources: [cvat-ui/src/components/labels-editor/raw-viewer.tsx:1-112](), [cvat-ui/src/components/labels-editor/common.ts:105-179]()

## Model Label Mapping

When using AI models for auto-annotation, the `DetectorRunner` and `LabelsMapperComponent` facilitate mapping model-specific labels to the task taxonomy [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:75-123]().

### Mapping Logic
The system uses an `ObjectMapperComponent` to handle pairs of `[modelLabel, taskLabel]` [cvat-ui/src/components/model-runner-modal/object-mapper.tsx:31-70]().
- **Server Conversion**: The `convertMappingToServer` function transforms the UI mapping into a `ServerMapping` object, which is sent to the backend `lambda_manager` [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:56-73]().
- **Backend Serializers**: The mapping is validated by `LabelMappingEntrySerializer` and `SublabelMappingEntrySerializer` in the backend [cvat/apps/lambda_manager/serializers.py:9-21]().

**Code Entity Space Mapping:**

| Code Entity | Role | File |
| :--- | :--- | :--- |
| `FullMapping` | Type defining the recursive mapping structure | [cvat-ui/src/components/model-runner-modal/labels-mapper.tsx:24]() |
| `convertMappingToServer` | Transforms UI mapping state to API request format | [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:56-73]() |
| `AnnotateTaskRequestBody` | Interface for the auto-annotation request body | [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:47-54]() |
| `FunctionCallRequestSerializer` | Backend serializer for Nuclio function calls | [cvat/apps/lambda_manager/serializers.py:28-57]() |

Sources: [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:47-123](), [cvat-ui/src/components/model-runner-modal/labels-mapper.tsx:24-40](), [cvat/apps/lambda_manager/serializers.py:9-57]()

---

# Page: Annotation Object Types

# Annotation Object Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/20260806_104738_aleksey.zinovyev_fix_cursor_position.md](changelog.d/20260806_104738_aleksey.zinovyev_fix_cursor_position.md)
- [changelog.d/20260825_181905_aleksey.zinovyev_fix_minimap_playback_pos.md](changelog.d/20260825_181905_aleksey.zinovyev_fix_minimap_playback_pos.md)
- [cvat-core/src/annotations-collection.ts](cvat-core/src/annotations-collection.ts)
- [cvat-core/src/annotations-objects/annotation-common.ts](cvat-core/src/annotations-objects/annotation-common.ts)
- [cvat-core/src/annotations-objects/audio-interval-state.ts](cvat-core/src/annotations-objects/audio-interval-state.ts)
- [cvat-core/src/annotations-objects/audio-interval.ts](cvat-core/src/annotations-objects/audio-interval.ts)
- [cvat-core/src/annotations-objects/drawn.ts](cvat-core/src/annotations-objects/drawn.ts)
- [cvat-core/src/annotations-objects/mask-shape.ts](cvat-core/src/annotations-objects/mask-shape.ts)
- [cvat-core/src/annotations-objects/scored.ts](cvat-core/src/annotations-objects/scored.ts)
- [cvat-core/src/annotations-objects/shape.ts](cvat-core/src/annotations-objects/shape.ts)
- [cvat-core/src/annotations-objects/skeleton-shape.ts](cvat-core/src/annotations-objects/skeleton-shape.ts)
- [cvat-core/src/annotations-objects/skeleton-track.ts](cvat-core/src/annotations-objects/skeleton-track.ts)
- [cvat-core/src/annotations-objects/tag.ts](cvat-core/src/annotations-objects/tag.ts)
- [cvat-core/src/annotations-objects/track.ts](cvat-core/src/annotations-objects/track.ts)
- [cvat-core/src/annotations-objects/types.ts](cvat-core/src/annotations-objects/types.ts)
- [cvat-core/src/annotations.ts](cvat-core/src/annotations.ts)
- [cvat-core/src/api-implementation.ts](cvat-core/src/api-implementation.ts)
- [cvat-core/src/api.ts](cvat-core/src/api.ts)
- [cvat-core/src/enums.ts](cvat-core/src/enums.ts)
- [cvat-core/src/frames.ts](cvat-core/src/frames.ts)
- [cvat-core/src/index.ts](cvat-core/src/index.ts)
- [cvat-core/src/object-state.ts](cvat-core/src/object-state.ts)
- [cvat-core/src/server-proxy.ts](cvat-core/src/server-proxy.ts)
- [cvat-core/src/server-response-types.ts](cvat-core/src/server-response-types.ts)
- [cvat-core/src/session-implementation.ts](cvat-core/src/session-implementation.ts)
- [cvat-core/src/session.ts](cvat-core/src/session.ts)
- [cvat-ui/src/actions/annotation-actions.ts](cvat-ui/src/actions/annotation-actions.ts)
- [cvat-ui/src/actions/audio-actions.ts](cvat-ui/src/actions/audio-actions.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-canvas.tsx](cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-canvas.tsx)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-regions-list.tsx](cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-regions-list.tsx)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-waveform-controls.tsx](cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-waveform-controls.tsx)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-workspace.tsx](cvat-ui/src/audio/components/annotation-page/audio-workspace/audio-workspace.tsx)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-adaptive-timeline.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-adaptive-timeline.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-audio-waveform.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-audio-waveform.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-context-menu.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-context-menu.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-editing.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-editing.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-projection.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-projection.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-selection.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-region-selection.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-waveform-playback.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-waveform-playback.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-waveform-regions.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-waveform-regions.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-waveform-viewport.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/hooks/use-waveform-viewport.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/styles/_canvas.scss](cvat-ui/src/audio/components/annotation-page/audio-workspace/styles/_canvas.scss)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/utils/audio-interval.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/utils/audio-interval.ts)
- [cvat-ui/src/audio/components/annotation-page/audio-workspace/utils/region-resize-auto-scroll.ts](cvat-ui/src/audio/components/annotation-page/audio-workspace/utils/region-resize-auto-scroll.ts)
- [cvat-ui/src/audio/containers/annotation-page/audio-workspace/audio-regions-list.tsx](cvat-ui/src/audio/containers/annotation-page/audio-workspace/audio-regions-list.tsx)
- [cvat-ui/src/audio/utils/format-audio-time.ts](cvat-ui/src/audio/utils/format-audio-time.ts)
- [cvat-ui/src/audio/utils/waveform-geometry.ts](cvat-ui/src/audio/utils/waveform-geometry.ts)
- [cvat-ui/src/cvat-core-wrapper.ts](cvat-ui/src/cvat-core-wrapper.ts)
- [cvat-ui/src/reducers/annotation-reducer.ts](cvat-ui/src/reducers/annotation-reducer.ts)
- [cvat-ui/src/reducers/audio-reducer.ts](cvat-ui/src/reducers/audio-reducer.ts)
- [cvat-ui/src/reducers/index.ts](cvat-ui/src/reducers/index.ts)
- [tests/cypress/e2e/audio_workspace/case_audio_35_viewport_positioning.js](tests/cypress/e2e/audio_workspace/case_audio_35_viewport_positioning.js)
- [tests/cypress/e2e/audio_workspace/case_audio_36_region_drag_auto_scroll.js](tests/cypress/e2e/audio_workspace/case_audio_36_region_drag_auto_scroll.js)

</details>



This page documents the technical implementation of annotation objects within CVAT. It covers the client-side representation, the hierarchy of object types, interpolation logic for tracks, and the `ObjectState` interface used to communicate object data between the core logic and the UI.

## Overview

CVAT supports a wide variety of annotation types categorized by their geometric properties and temporal behavior. In the codebase, these are primarily managed by `cvat-core`, which handles the business logic, and `cvat-ui`, which manages the state via Redux and interacts with the Canvas for rendering.

### Core Categories
1.  **Shapes**: Static objects existing on a single frame.
2.  **Tracks**: Temporal objects that persist across multiple frames, supporting interpolation.
3.  **Tags**: Frame-level classifications without geometric coordinates.
4.  **Intervals**: Time-based segments specifically for audio annotation.

---

## Object Hierarchy and Implementation

The annotation system is built on a class hierarchy defined in `cvat-core/src/annotations-objects/`.

### Class Structure Diagram
This diagram shows the relationship between internal classes and the types exposed to the system.

```mermaid
classDiagram
    class AnnotationObject {
        <<Abstract>>
        +number clientID
        +number serverID
        +Label label
        +toJSON()
    }
    class Shape {
        +number[] points
        +number zOrder
        +number rotation
    }
    class Track {
        +Map shapes
        +predict(frame)
    }
    class Tag {
        +frame
    }
    class AudioInterval {
        +number start
        +number end
    }

    AnnotationObject <|-- Shape
    AnnotationObject <|-- Track
    AnnotationObject <|-- Tag
    AnnotationObject <|-- AudioInterval
    
    Shape <|-- RectangleShape
    Shape <|-- PolygonShape
    Shape <|-- PolylineShape
    Shape <|-- PointsShape
    Shape <|-- EllipseShape
    Shape <|-- CuboidShape
    Shape <|-- MaskShape
    Shape <|-- SkeletonShape

    Track <|-- SkeletonTrack
```
**Sources:** [cvat-core/src/annotations-collection.ts:31-32](), [cvat-core/src/annotations-objects/skeleton-shape.ts:20-21](), [cvat-core/src/annotations-objects/shape.ts:7-12](), [cvat-core/src/annotations-objects/track.ts:7-12](), [cvat-core/src/annotations-objects/tag.ts:7-12](), [cvat-core/src/annotations-objects/audio-interval.ts:7-12]()

### Supported Types Detail

| Type | ShapeType Enum | Implementation Class | Description |
| :--- | :--- | :--- | :--- |
| **Rectangle** | `RECTANGLE` | `RectangleShape` | Defined by `[xtl, ytl, xbr, ybr]`. |
| **Polygon** | `POLYGON` | `PolygonShape` | Arbitrary number of points `[x1, y1, ..., xn, yn]`. |
| **Polyline** | `POLYLINE` | `PolylineShape` | Open path of connected points. |
| **Points** | `POINTS` | `PointsShape` | Set of independent points (e.g., for facial landmarks). |
| **Ellipse** | `ELLIPSE` | `EllipseShape` | Center point, radii, and rotation. |
| **Cuboid** | `CUBOID` | `CuboidShape` | 3D projection on 2D canvas. |
| **Mask** | `MASK` | `MaskShape` | RLE-encoded or canvas-based pixel data. |
| **Skeleton** | `SKELETON` | `SkeletonShape` | Composite object containing sub-elements (points/shapes). |
| **Tag** | N/A | `Tag` | Metadata-only object associated with a frame. |
| **Audio Interval**| N/A | `AudioInterval` | Segment defined by start/end timestamps in seconds. |

**Sources:** [cvat-core/src/enums.ts:84-93](), [cvat-core/src/annotations-collection.ts:8-13]()

---

## ObjectState Interface

The `ObjectState` is the primary data transfer object (DTO) used by the UI to represent the state of an annotation at a specific frame. It abstracts away the complexity of whether an object is a Shape or a Track.

### ObjectState Data Flow
```mermaid
sequenceDiagram
    participant UI as cvat-ui (Redux)
    participant Core as cvat-core (Collection)
    participant Server as CVAT Server

    UI->>Core: annotations.get(frame)
    Core->>Core: Calculate interpolation for tracks
    Core->>UI: Array of ObjectState
    UI->>UI: Update Redux State (annotation.annotations.states)
    Note over UI: Render on Canvas
```
**Sources:** [cvat-core/src/session.ts:82-91](), [cvat-ui/src/reducers/annotation-reducer.ts:151-155]()

### Key ObjectState Properties
-   `clientID`: Unique identifier within the current session [cvat-core/src/object-state.ts:10]().
-   `objectType`: `shape`, `track`, or `tag` [cvat-core/src/enums.ts:77-82]().
-   `shapeType`: The geometric type (e.g., `rectangle`) [cvat-core/src/enums.ts:84-93]().
-   `points`: Flattened array of coordinates `[x1, y1, ...]` [cvat-core/src/object-state.ts:37]().
-   `attributes`: Dictionary of attribute IDs to values [cvat-core/src/annotations-collection.ts:90-95]().
-   `zOrder`: Rendering depth [cvat-ui/src/reducers/annotation-reducer.ts:40-51]().

---

## Interpolation and Tracks

Tracks allow CVAT to estimate object positions between manual keyframes. 

### Interpolation Logic
When `annotations.get(frame)` is called, the `Collection` class iterates through all `Track` objects. If the requested frame is not a keyframe, the track calculates the state:
1.  **Linear Interpolation**: For types like `Rectangle`, coordinates are linearly interpolated between the previous and next keyframes.
2.  **Visibility**: If an object is marked `outside` on a keyframe, it will remain hidden until the next keyframe where `outside` is false.
3.  **Rotation**: Rotation angles are interpolated as well.

### Skeleton Interpolation
Skeletons are unique because they are composite. A `SkeletonTrack` manages multiple sub-tracks (one for each point/element defined in the label's structure).
-   The parent skeleton track handles overall properties (z-order, group).
-   Sub-elements can have their own keyframes for fine-grained movement.

**Sources:** [cvat-core/src/annotations-objects/skeleton-track.ts:1-50](), [cvat-core/src/annotations-objects/track.ts:1-50]()

---

## Implementation Details: Skeleton Objects

Skeletons are implemented as a collection of sub-shapes. The `SkeletonShape` class (and its track equivalent) acts as a container.

### Skeleton Implementation Diagram
```mermaid
graph TD
    subgraph "Code Entities"
        SK["SkeletonShape Class"]
        EL["elements: Shape[]"]
        LB["Label Structure"]
    end

    SK -- "contains" --> EL
    LB -- "defines" --> SK
    SK -- "toJSON()" --> JSON["SerializedShape (elements field)"]

    style SK stroke-width:2px
    style EL stroke-width:2px
```
**Sources:** [cvat-core/src/annotations-objects/skeleton-shape.ts:21-64](), [cvat-core/src/annotations-objects/skeleton-shape.ts:100-133]()

Key functions in `SkeletonShape`:
-   `constructor`: Initializes sub-elements based on the `Label` structure [cvat-core/src/annotations-objects/skeleton-shape.ts:23-64]().
-   `toJSON()`: Recursively serializes all sub-elements for server communication [cvat-core/src/annotations-objects/skeleton-shape.ts:100-133]().
-   `distance()`: Calculates the proximity of the cursor to any skeleton point for selection [cvat-core/src/annotations-objects/skeleton-shape.ts:67-97]().

---

## Audio Intervals

Audio intervals are specialized objects used in the `Audio` workspace. Unlike spatial objects, they are defined by temporal boundaries.

-   **State Management**: Managed via `AudioIntervalState` [cvat-ui/src/reducers/index.ts:32]().
-   **Storage**: Stored in the `Collection` within the `intervals` array [cvat-core/src/annotations-collection.ts:106]().
-   **Selection**: Handled by `selectInterval` based on the playback position [cvat-core/src/session.ts:124-132]().

**Sources:** [cvat-ui/src/reducers/index.ts:23-41](), [cvat-core/src/annotations-collection.ts:106](), [cvat-core/src/session.ts:93-99]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md](changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md)
- [cvat-canvas/README.md](cvat-canvas/README.md)
- [cvat-canvas/package.json](cvat-canvas/package.json)
- [cvat-canvas/src/scss/canvas.scss](cvat-canvas/src/scss/canvas.scss)
- [cvat-canvas/src/typescript/canvas.ts](cvat-canvas/src/typescript/canvas.ts)
- [cvat-canvas/src/typescript/canvasModel.ts](cvat-canvas/src/typescript/canvasModel.ts)
- [cvat-canvas/src/typescript/canvasView.ts](cvat-canvas/src/typescript/canvasView.ts)
- [cvat-canvas/src/typescript/drawHandler.ts](cvat-canvas/src/typescript/drawHandler.ts)
- [cvat-canvas/src/typescript/editHandler.ts](cvat-canvas/src/typescript/editHandler.ts)
- [cvat-canvas/src/typescript/shared.ts](cvat-canvas/src/typescript/shared.ts)
- [cvat-canvas/src/typescript/svg.patch.ts](cvat-canvas/src/typescript/svg.patch.ts)
- [cvat-canvas/tsconfig.json](cvat-canvas/tsconfig.json)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-core/src/annotations-collection.ts](cvat-core/src/annotations-collection.ts)
- [cvat-core/src/annotations.ts](cvat-core/src/annotations.ts)
- [cvat-core/src/api-implementation.ts](cvat-core/src/api-implementation.ts)
- [cvat-core/src/api.ts](cvat-core/src/api.ts)
- [cvat-core/src/enums.ts](cvat-core/src/enums.ts)
- [cvat-core/src/frames.ts](cvat-core/src/frames.ts)
- [cvat-core/src/index.ts](cvat-core/src/index.ts)
- [cvat-core/src/object-state.ts](cvat-core/src/object-state.ts)
- [cvat-core/src/server-proxy.ts](cvat-core/src/server-proxy.ts)
- [cvat-core/src/server-response-types.ts](cvat-core/src/server-response-types.ts)
- [cvat-core/src/session-implementation.ts](cvat-core/src/session-implementation.ts)
- [cvat-core/src/session.ts](cvat-core/src/session.ts)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat-ui/src/actions/annotation-actions.ts](cvat-ui/src/actions/annotation-actions.ts)
- [cvat-ui/src/actions/settings-actions.ts](cvat-ui/src/actions/settings-actions.ts)
- [cvat-ui/src/components/header/settings-modal/styles.scss](cvat-ui/src/components/header/settings-modal/styles.scss)
- [cvat-ui/src/components/header/settings-modal/workspace-settings.tsx](cvat-ui/src/components/header/settings-modal/workspace-settings.tsx)
- [cvat-ui/src/containers/header/settings-modal/workspace-settings.tsx](cvat-ui/src/containers/header/settings-modal/workspace-settings.tsx)
- [cvat-ui/src/cvat-canvas-wrapper.ts](cvat-ui/src/cvat-canvas-wrapper.ts)
- [cvat-ui/src/cvat-core-wrapper.ts](cvat-ui/src/cvat-core-wrapper.ts)
- [cvat-ui/src/reducers/annotation-reducer.ts](cvat-ui/src/reducers/annotation-reducer.ts)
- [cvat-ui/src/reducers/index.ts](cvat-ui/src/reducers/index.ts)
- [cvat-ui/src/reducers/settings-reducer.ts](cvat-ui/src/reducers/settings-reducer.ts)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/apps/dataset_manager/annotation.py](cvat/apps/dataset_manager/annotation.py)
- [cvat/apps/dataset_manager/bindings.py](cvat/apps/dataset_manager/bindings.py)
- [cvat/apps/dataset_manager/formats/cvat.py](cvat/apps/dataset_manager/formats/cvat.py)
- [cvat/apps/dataset_manager/project.py](cvat/apps/dataset_manager/project.py)
- [cvat/apps/dataset_manager/task.py](cvat/apps/dataset_manager/task.py)
- [cvat/apps/dataset_manager/tests/test_annotation.py](cvat/apps/dataset_manager/tests/test_annotation.py)
- [cvat/apps/dataset_manager/tests/test_util.py](cvat/apps/dataset_manager/tests/test_util.py)
- [cvat/apps/dataset_manager/util.py](cvat/apps/dataset_manager/util.py)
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
- [cvat/schema.yml](cvat/schema.yml)
- [cvat/settings/base.py](cvat/settings/base.py)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the CVAT project. It is intended to help onboarding engineers navigate the intersection of computer vision domain logic and the CVAT implementation.

## Core Domain Entities

### Organization
A top-level isolation unit for resources. All projects, tasks, and cloud storages can belong to an organization, enabling multi-tenancy and shared access control via RBAC.
*   **Backend Model:** `cvat.apps.organizations.models.Organization` [[cvat/apps/engine/serializers.py:68-68]()]
*   **Permissions:** Handled via OPA (Open Policy Agent) policies and the `PolicyEnforcer`. [[cvat/settings/base.py:186-187]()]

### Project
A logical grouping of Tasks that share the same set of labels and configuration.
*   **Backend Model:** `cvat.apps.engine.models.Project` [[cvat/apps/engine/models.py:85-85]()]
*   **ViewSet:** `ProjectViewSet` [[cvat/apps/engine/views.py:136-137]()]

### Task
A unit of work representing a single dataset (video, image sequence, or 3D point cloud) to be annotated. A task is split into one or more **Jobs**.
*   **Backend Model:** `cvat.apps.engine.models.Task` [[cvat/apps/engine/models.py:90-90]()]
*   **Implementation:** `TaskCreator` handles the background creation process. [[cvat/apps/engine/views.py:49-49]()]

### Job
The smallest assignable unit of work. A Task's data is divided into segments, and each segment corresponds to a Job.
*   **Backend Model:** `cvat.apps.engine.models.Job` [[cvat/apps/engine/models.py:81-81]()]
*   **Types:** Defined by `JobType` (e.g., `annotation`, `ground_truth`, `consensus_replica`). [[cvat/apps/engine/models.py:187-191]()]

**Sources:** [[cvat/apps/engine/models.py:81-191](), [cvat/apps/engine/views.py:49-137](), [cvat/settings/base.py:186-187]()]

---

## Technical Concepts & Jargon

### AnnotationIR
The "Intermediate Representation" of annotations used by the backend and `cvat-core` to represent shapes, tags, and tracks before they are serialized to specific dataset formats (like COCO or YOLO).
*   **Implementation:** Managed within `cvat.apps.dataset_manager`. [[cvat/apps/engine/views.py:46-47]()]

### Manifest
A file (usually `manifest.jsonl`) that stores metadata about the media files in a task (filenames, dimensions, checksums). It allows CVAT to provide random access to frames without scanning the entire storage.
*   **Manager:** `ImageManifestManager` [[cvat/apps/engine/views.py:160-160]()]

### Chunk
A group of compressed frames stored together to optimize network transfer and caching. The `cvat_worker_chunks` service handles the extraction and compression of these chunks.
*   **Worker:** `cvat_worker_chunks` [[docker-compose.yml:219-219]()]
*   **Cache:** Managed by `MediaCache`. [[cvat/apps/engine/views.py:50-55]()]

### Datumaro
The "Dataset Management Framework" used by CVAT for importing and exporting datasets in various formats.
*   **Integration:** Found in `cvat.apps.dataset_manager`. [[cvat/apps/engine/views.py:46-47]()]

### Serverless Function (Nuclio)
External AI models deployed via Nuclio that CVAT calls for auto-annotation, interactive segmentation (AI tools), and Re-identification.
*   **Environment:** Orchestrated via environment variables like `no_proxy: nuclio`. [[docker-compose.yml:20-20]()]

**Sources:** [[cvat/apps/engine/views.py:46-160](), [docker-compose.yml:20-219]()]

---

## System Architecture Mapping

### Natural Language to Code Entity Space: Backend
The following diagram bridges high-level backend concepts to their specific implementation classes and file locations.

**Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["REST API ViewSet"]
        B["Background Worker"]
        C["Database Model"]
        D["Auth Policy"]
    end

    subgraph "Code Entity Space"
        A --> E["cvat.apps.engine.views.ServerViewSet"]
        A --> F["cvat.apps.engine.views.JobViewSet"]
        B --> G["django_rq (Redis Queue)"]
        B --> H["cvat.apps.engine.background.DatasetImporter"]
        C --> I["cvat.apps.engine.models.CloudStorage"]
        D --> J["cvat.apps.access_tokens.permissions.PolicyEnforcer"]
    end
```
**Sources:** [[cvat/apps/engine/views.py:189-189](), [cvat/apps/engine/background.py:49-49](), [cvat/apps/engine/models.py:76-76](), [cvat/settings/base.py:186-186]()]

### Natural Language to Code Entity Space: Frontend
The following diagram bridges UI components and state management to the React/Redux implementation.

**Frontend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["User Interface"]
        State["Application State"]
        Canvas["Annotation Area"]
        Core["API Client Wrapper"]
    end

    subgraph "Code Entity Space"
        UI --> React["cvat-ui/src/index.tsx"]
        State --> Redux["cvat-ui/src/reducers/index.ts"]
        Canvas --> CVCanvas["cvat-canvas (Library)"]
        Core --> CVCore["cvat-ui/src/cvat-core-wrapper.ts"]
    end
```
**Sources:** [[cvat-ui/package.json:5-5](), [cvat-ui/package.json:40-42](), [cvat-ui/src/cvat-core-wrapper.ts:1-10]()]

---

## Implementation Details Table

| Term | Implementation Class/File | Description |
| :--- | :--- | :--- |
| **Frame Provider** | `IFrameProvider` [[cvat/apps/engine/views.py:64-68]()] | Abstracted interface for retrieving video frames or images from different storage backends. |
| **Cloud Storage** | `CloudStorage` [[cvat/apps/engine/models.py:76-76]()] | Integration with S3, Azure, or GCS for hosting source data. |
| **TUS** | `TusFile` [[cvat/apps/engine/views.py:147-147]()] | Protocol implementation for resumable file uploads. |
| **Webhook** | `Webhook` [[cvat/apps/engine/serializers.py:69-69]()] | System for notifying external services about events like `task_created`. |
| **Label Type** | `LabelType` [[cvat/apps/engine/models.py:83-94]()] | Enum defining supported annotation shapes: `rectangle`, `polygon`, `mask`, `skeleton`, etc. |
| **Stage/State** | `StageChoice`, `StateChoice` [[cvat/apps/engine/models.py:108-124]()] | Enums for Job lifecycle (e.g., `annotation` stage, `in progress` state). |

---

## Infrastructure Components

### Kvrocks
An open-source key-value database with Redis protocol, used in CVAT as a persistent cache for metadata and chunks to reduce memory pressure on the primary Redis instance.
*   **Service:** `cvat_redis_ondisk` [[docker-compose.yml:68-70]()]
*   **Configuration:** Uses `apache/kvrocks:2.15.0`. [[docker-compose.yml:70-70]()]

### Vector
A high-performance observability data pipeline used to collect logs from the CVAT backend and route them to ClickHouse for analytics.
*   **Service:** `vector` [[docker-compose.yml:333-333]()]
*   **Logging Port:** `8282` [[docker-compose.yml:19-19]()]

### OPA (Open Policy Agent)
A policy engine that CVAT uses to decouple authorization logic from the main application code. Policies are written in Rego.
*   **Service:** `cvat_opa` [[docker-compose.yml:298-298]()]
*   **Helm Values:** `opa` configuration including replicas and image tags. [[helm-chart/values.yaml:235-238]()]

**Sources:**
- [[cvat/apps/engine/models.py:51-271]()]
- [[cvat/apps/engine/views.py:1-212]()]
- [[cvat/apps/engine/serializers.py:1-74]()]
- [[docker-compose.yml:8-350]()]
- [[cvat/settings/base.py:176-216]()]
- [[helm-chart/values.yaml:1-250]()]