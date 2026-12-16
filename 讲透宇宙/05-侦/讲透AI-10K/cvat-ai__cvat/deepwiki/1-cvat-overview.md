<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 1 CVAT Overview · fetched 2026-11-19 -->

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

