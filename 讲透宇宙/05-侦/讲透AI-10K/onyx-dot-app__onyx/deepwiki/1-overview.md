<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/README.md](.agents/feature-map/README.md)
- [.agents/feature-map/VERIFYING.md](.agents/feature-map/VERIFYING.md)
- [.agents/feature-map/check_feature_map.py](.agents/feature-map/check_feature_map.py)
- [.agents/feature-map/stale_docs.py](.agents/feature-map/stale_docs.py)
- [.agents/hooks/pre_commit_on_stop.py](.agents/hooks/pre_commit_on_stop.py)
- [.agents/skills/feature-map/SKILL.md](.agents/skills/feature-map/SKILL.md)
- [.agents/tests/test_ensure_latest_main.py](.agents/tests/test_ensure_latest_main.py)
- [.agents/tests/test_ensure_latest_main_repos.py](.agents/tests/test_ensure_latest_main_repos.py)
- [.agents/tests/test_feature_map_tooling.py](.agents/tests/test_feature_map_tooling.py)
- [.agents/tests/test_pre_commit_on_stop.py](.agents/tests/test_pre_commit_on_stop.py)
- [.vscode/.env.k8s.template](.vscode/.env.k8s.template)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [backend/alembic/README.md](backend/alembic/README.md)
- [backend/alembic/versions/6a804aeb4830_duplicated_no_harm_user_file_migration.py](backend/alembic/versions/6a804aeb4830_duplicated_no_harm_user_file_migration.py)
- [backend/alembic/versions/9aadf32dfeb4_add_user_files.py](backend/alembic/versions/9aadf32dfeb4_add_user_files.py)
- [backend/onyx/auth/email_utils.py](backend/onyx/auth/email_utils.py)
- [backend/scripts/dev_celery_reload.py](backend/scripts/dev_celery_reload.py)
- [backend/tests/external_dependency_unit/craft_helm/test_object_store_wait_render.py](backend/tests/external_dependency_unit/craft_helm/test_object_store_wait_render.py)
- [backend/tests/integration/tests/indexing/file_connector/test_files/.onyx_metadata.json](backend/tests/integration/tests/indexing/file_connector/test_files/.onyx_metadata.json)
- [backend/tests/unit/onyx/auth/test_email_archive_bcc.py](backend/tests/unit/onyx/auth/test_email_archive_bcc.py)
- [backend/tests/unit/onyx/auth/test_smtp_no_auth.py](backend/tests/unit/onyx/auth/test_smtp_no_auth.py)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/README.md](cli/internal/deploy/deployfiles/embedded/docker_compose/README.md)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/env.prod.template](cli/internal/deploy/deployfiles/embedded/docker_compose/env.prod.template)
- [deployment/README.md](deployment/README.md)
- [deployment/docker_compose/README.md](deployment/docker_compose/README.md)
- [deployment/helm/MIGRATION.md](deployment/helm/MIGRATION.md)
- [deployment/helm/charts/onyx/templates/minio-retired-pvc.yaml](deployment/helm/charts/onyx/templates/minio-retired-pvc.yaml)
- [deployment/helm/dev/k8s-up.sh](deployment/helm/dev/k8s-up.sh)
- [deployment/helm/dev/values-localdev.yaml](deployment/helm/dev/values-localdev.yaml)

</details>



This document provides a high-level overview of the Onyx system architecture, core components, and deployment models. Onyx is an AI-powered knowledge management and chat platform that combines document indexing, semantic search, and large language model (LLM) integration to enable enterprise question-answering over connected data sources [README.md:28-36]().

For detailed information about specific subsystems, refer to:
- System architecture details: [System Architecture](#1.1)
- Key concepts and definitions: [Key Concepts and Terminology](#1.2)
- Setup and Deployment: [Setup and Deployment](#2)
- Data Sources and Connectors: [Data Sources and Connectors](#3)
- Chat and Conversation System: [Chat and Conversation System](#4)
- Background Processing and Coordination: [Background Processing and Coordination](#7)

---

## What is Onyx

Onyx serves as the knowledge and context layer for teams and AI agents, connecting to over 50 applications to index and surface knowledge securely [README.md:28-34](). It provides a robust architecture for:

1. **Connecting to external data sources** via document indexing connectors or federated models [README.md:31-34]().
2. **Indexing knowledge with hybrid search** combining vector embeddings and keyword indexing [README.md:49-56]().
3. **Delivering AI-powered chat and agents** supporting web search, sandboxes, file generation, and deep research flows [README.md:57-68]().
4. **Enforcing strict data sovereignty** with self-hosted deployments and air-gappable infrastructure [README.md:76-85]().
5. **Managing fine-grained role-based access control (RBAC)** and single sign-on (SSO) integrations [README.md:125-130]().

---

## System Architecture Overview

Onyx employs a multi-tier microservices architecture including frontend applications, backend API services, model inference and indexing servers, storage backends, and background workers [README.md:100-118]().

### System Interaction Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["BrowserClient"]
        Mobile["ReactNativeApp"]
    end
    
    subgraph "Proxy Layer"
        Nginx["NginxProxy"]
    end
    
    subgraph "Application Layer"
        WebServer["WebServerNextJs"]
        ApiServer["FastApiServer"]
    end
    
    subgraph "Model Servers"
        InferenceServer["InferenceModelServer"]
        IndexingServer["IndexingModelServer"]
    end
    
    subgraph "Data Stores"
        Postgres["PostgresDb"]
        OpenSearchIndex["OpenSearchVespaIndex"]
        RedisCache["RedisCacheBroker"]
        MinioStorage["MinioObjectStore"]
    end
    
    subgraph "Background Workers"
        CeleryWorkers["CeleryWorkerPools"]
        CeleryBeat["CeleryBeatScheduler"]
    end
    
    Browser -->|"HTTPS"| Nginx
    Mobile -->|"HTTPS"| Nginx
    Nginx -->|"Port3000"| WebServer
    Nginx -->|"Port8080"| ApiServer
    
    WebServer -->|"InternalUrl"| ApiServer
    ApiServer --> InferenceServer
    ApiServer --> Postgres
    ApiServer --> OpenSearchIndex
    ApiServer --> RedisCache
    ApiServer --> MinioStorage
    
    CeleryWorkers --> IndexingServer
    CeleryWorkers --> Postgres
    CeleryWorkers --> OpenSearchIndex
    CeleryWorkers --> RedisCache
    CeleryWorkers --> MinioStorage
    
    CeleryBeat -.->|"SchedulesTasks"| CeleryWorkers
```

This diagram maps natural language system concepts to application components, illustrating how client requests pass through the reverse proxy to the Next.js frontend and FastAPI backend, coordinating with backing stores and background celery workers.

**Sources:** [README.md:76-85](), [CONTRIBUTING.md:80-87]()

### Background Coordination and Code Entity Bridge

The system coordinates asynchronous tasks across workers using Redis locks and scheduled task queues. The following diagram bridges natural language configuration concepts to code execution paths and background coordination entities.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PrimaryConcurrency["Primary Worker Concurrency"]
        LightConcurrency["Light Worker Concurrency"]
        DocProcConcurrency["Doc Processing Concurrency"]
    end

    subgraph "CodeEntitySpace"
        PrimaryConcurrency -->|"dev_celery_reload.py"| PrimaryApp["PrimaryWorker"]
        LightConcurrency -->|"dev_celery_reload.py"| LightApp["LightWorker"]
        DocProcConcurrency -->|"dev_celery_reload.py"| DocProcApp["DocProcessingWorker"]
        
        Scheduler["DynamicTenantScheduler"] -->|"beat_schedule.py"| BeatApp["CeleryBeat"]
    end

    subgraph "RedisState"
        PrimaryApp -->|"RedisPool"| RedisLocks["Redis Locks and Fences"]
    end
```

This structural mapping ties configuration parameters and task orchestration directly to their backing supervisor scripts (`[backend/scripts/dev_celery_reload.py:1-56]()`) and concurrency definitions.

**Sources:** [backend/scripts/dev_celery_reload.py:1-56]()

---

## Core Components

### Frontend: Next.js Web Application
The user interface provides chat interactions, assistant configuration, and administrative dashboards [README.md:89-97](). Built with Next.js, React, and Tailwind CSS, it communicates with the backend API server.

**Sources:** [README.md:89-97](), [CONTRIBUTING.md:131-138]()

### Backend API: FastAPI Server
The core application server handles authentication, document management, search orchestration, and API routes [AGENTS.md:49-54](). It uses SQLAlchemy for database modeling and Alembic for schema migrations [AGENTS.md:49]().

**Sources:** [AGENTS.md:43-55](), [CONTRIBUTING.md:98-123]()

### Document Indexing and Search
Onyx integrates vector embeddings and keyword indexes (Vespa or OpenSearch) to perform hybrid Retrieval-Augmented Generation (RAG) [README.md:49-56, 79-85](). Binary assets and files are stored via Minio or S3-compatible storage [CONTRIBUTING.md:80-85]().

**Sources:** [README.md:49-56](), [CONTRIBUTING.md:80-85]()

### Background Processing
Asynchronous tasks such as connector syncing, file ingestion, and periodic health checks are managed via Celery worker pools coordinated through Redis [CONTRIBUTING.md:80-85]().

**Sources:** [CONTRIBUTING.md:80-85](), [backend/scripts/dev_celery_reload.py:1-56]()

---

## Deployment Modes

Onyx supports two primary deployment topologies:

| Mode         | Description                                              | Resource Requirements            |
|--------------|----------------------------------------------------------|----------------------------------|
| **Standard** | Full feature set with hybrid indexing, background workers, and model servers [README.md:107-114]() | Higher (Recommended ~10GB RAM)   |
| **Lite**     | Lightweight chat interface without document indexing or vector DBs [README.md:115-120]() | Low (<1GB RAM)                   |

Deployments can be provisioned using Docker Compose, Helm charts, or Terraform on Kubernetes [README.md:100-104]().

**Sources:** [README.md:100-120](), [deployment/docker_compose/README.md:1-25]()

---

For further details, explore the child pages:
- [System Architecture](#1.1)
- [Key Concepts and Terminology](#1.2)
- [Setup and Deployment](#2)
- [Data Sources and Connectors](#3)
- [Chat and Conversation System](#4)
- [Background Processing and Coordination](#7)

**Sources:** [README.md:28-130](), [CONTRIBUTING.md:80-170](), [backend/scripts/dev_celery_reload.py:1-56]()

---

