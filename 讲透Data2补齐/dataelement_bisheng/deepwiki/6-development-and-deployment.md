<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · page 6 Development and Deployment · fetched 2026-11-22 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JPN.md](README_JPN.md)
- [docker/docker-compose-office.yml](docker/docker-compose-office.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/images/readme/channel.png](docs/images/readme/channel.png)
- [docs/images/readme/knowledge-space.png](docs/images/readme/knowledge-space.png)
- [docs/images/readme/task-mode.png](docs/images/readme/task-mode.png)
- [src/backend/bisheng/__init__.py](src/backend/bisheng/__init__.py)
- [src/backend/pyproject.toml](src/backend/pyproject.toml)
- [src/backend/test/security/test_pymupdf_version.py](src/backend/test/security/test_pymupdf_version.py)
- [src/backend/uv.lock](src/backend/uv.lock)
- [src/frontend/.gitignore](src/frontend/.gitignore)
- [src/frontend/client/package.json](src/frontend/client/package.json)
- [src/frontend/client/src/routes/RouteErrorBoundary.tsx](src/frontend/client/src/routes/RouteErrorBoundary.tsx)
- [src/frontend/packages/ui/package.json](src/frontend/packages/ui/package.json)
- [src/frontend/packages/ui/src/components/ErrorPage/ErrorPage.tsx](src/frontend/packages/ui/src/components/ErrorPage/ErrorPage.tsx)
- [src/frontend/packages/ui/src/components/ErrorPage/diagnostics.ts](src/frontend/packages/ui/src/components/ErrorPage/diagnostics.ts)
- [src/frontend/packages/ui/src/components/ErrorPage/index.ts](src/frontend/packages/ui/src/components/ErrorPage/index.ts)
- [src/frontend/platform/package.json](src/frontend/platform/package.json)
- [src/frontend/pnpm-lock.yaml](src/frontend/pnpm-lock.yaml)
- [src/frontend/pnpm-workspace.yaml](src/frontend/pnpm-workspace.yaml)
- [src/frontend/scripts/find-dead-i18n-keys.mjs](src/frontend/scripts/find-dead-i18n-keys.mjs)
- [update.sh](update.sh)

</details>



This page provides an overview of the development, deployment, and release management processes for the Bisheng platform. The system uses a containerized architecture with multi-stage CI/CD pipelines supporting both AMD64 and ARM64 architectures.

**Key Topics**:
- [Configuration Management](#6.1) — Explain initdb_config.yaml (DB-stored settings), config.yaml, ConfigService merge/backfill, pydantic settings models and runtime config endpoints.
- [Docker Deployment](#6.2) — Detail Docker Compose orchestration, entrypoint scripts, service dependencies, nginx proxying, and optional services (office, uns, ft-server).
- [CI/CD Pipeline](#6.3) — Document GitHub Actions (base image, ci, release) and Drone CI builds, Dockerfiles, multi-arch tagging and pre-commit hooks.
- [Repository Conventions and Specs](#6.4) — Explain the features/ spec-driven development layout (spec/design/tasks per feature), docs/architecture and PRDs, AGENTS.md/CLAUDE.md agent guides, .claude/.cursor skills, and operational scripts.

## System Overview

The Bisheng platform follows a modern cloud-native architecture with clear separation between development, deployment, and operations concerns. The system is packaged as Docker containers and deployed via Docker Compose, with automated CI/CD pipelines handling multi-architecture builds.

### Technology Stack

The backend is built using Python 3.11+ with dependency management via `pyproject.toml`. Key technology categories:

| Category | Key Dependencies | Version |
|----------|------------------|---------|
| Web Framework | `fastapi`, `uvicorn` | `>=0.120.4`, `>=0.38.0` |
| AI/ML Libraries | `langchain`, `langgraph`, `openai`, `transformers`, `deepagents` | `>=1.3,<2.0`, `>=1.2,<2.0`, `>=2.26,<3.0.0`, `4.57.1`, `>=0.6.12,<0.7` |
| Database | `sqlmodel`, `pymysql`, `aiomysql`, `alembic` | `>=0.0.27`, `>=1.1.2`, `>=0.3.2`, `>=1.17.1` |
| Vector Storage | `pymilvus`, `langchain-milvus` | `>=2.6,<3.0`, `>=0.3.3,<0.4.0` |
| Search | `langchain-elasticsearch` | `>=1.0,<2.0` |
| Task Queue | `celery`, `redis` | `>=5.5.3`, `>=7.0.1` |
| Object Storage | `minio`, `miniopy-async` | `7.2.18`, `>=1.23.4` |

The project version is defined as `3.0.0-beta6` in [src/backend/pyproject.toml:3]() and synchronized across [src/backend/bisheng/__init__.py:7]() and [docker/docker-compose.yml:87]().

### Deployment Architecture Layers

```mermaid
graph TB
    subgraph "Layer 1: External Access"
        Users["External Users"]
        GH["GitHub Actions<br/>CI/CD"]
    end
    
    subgraph "Layer 2: Frontend"
        Frontend["bisheng-frontend:3001<br/>nginx + React SPA"]
    end
    
    subgraph "Layer 3: API Gateway"
        Nginx["Nginx Reverse Proxy"]
    end
    
    subgraph "Layer 4: Backend Services"
        Backend["bisheng-backend:7860<br/>FastAPI uvicorn"]
        Worker["bisheng-backend-worker<br/>Celery Workers"]
    end
    
    subgraph "Layer 5: Data Persistence"
        MySQL["MySQL 8.0<br/>bisheng DB"]
        Redis["Redis 7.0.4<br/>Cache & Queue"]
        ES["Elasticsearch 8.12.0<br/>Full-text Index"]
        Milvus["Milvus 2.5.10<br/>Vector Store"]
        MinIO["MinIO<br/>Object Storage"]
        OpenFGA["OpenFGA 1.15.2<br/>Authorization Store"]
    end
    
    subgraph "Layer 6: Support Services"
        Etcd["etcd 3.5.5<br/>Milvus Metadata"]
        Office["OnlyOffice 7.1.1<br/>Document Server"]
        UNS["bisheng-unstructured:10001<br/>Parser Service"]
        FT["bisheng-ft:8000<br/>Fine-tuning"]
    end
    
    Users --> Frontend
    GH --> Frontend
    GH --> Backend
    Frontend --> Nginx
    Nginx --> Backend
    Backend --> MySQL
    Backend --> Redis
    Backend --> ES
    Backend --> Milvus
    Backend --> MinIO
    Backend --> OpenFGA
    Backend --> Office
    Backend --> UNS
    Worker --> MySQL
    Worker --> Redis
    Worker --> Milvus
    Worker --> MinIO
    Worker --> FT
    Milvus --> Etcd
    Milvus --> MinIO
    OpenFGA --> MySQL
```

**Sources**: [src/backend/pyproject.toml:1-109](), [docker/docker-compose.yml:1-193](), [src/backend/bisheng/__init__.py:7]()

## Configuration Management

Bisheng uses a two-tier configuration system separating business logic from infrastructure configuration. For details, see [Configuration Management](#6.1).

### Configuration Files

| File | Purpose | Key Settings |
|------|---------|--------------|
| `initdb_config.yaml` | Business logic configuration | Knowledge base ETL, LLM timeouts, password policies, workflow settings, Linsight parameters |
| `config.yaml` | Infrastructure configuration | Database URLs, Redis connections, Celery queues, vector stores, object storage, logging |

### Configuration Loading Flow

```mermaid
graph LR
    subgraph "Initialization"
        Init["Application Startup<br/>bisheng.main"]
        LoadConfig["load_config()"]
    end
    
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>BS_* prefix"]
        ConfigYAML["config.yaml<br/>Infrastructure"]
        InitDBYAML["initdb_config.yaml<br/>Business Logic"]
        Database["Config Table<br/>MySQL"]
    end
    
    subgraph "Processing"
        EnvInterpolation["Environment Variable<br/>Interpolation<br/>!env ${VAR}"]
        Encryption["Password Decryption<br/>encrypt() function"]
        RedisCache["Redis Cache<br/>config:initdb_config"]
    end
    
    subgraph "Runtime Access"
        Settings["bisheng_settings<br/>Singleton"]
        ConfigDao["ConfigDao<br/>Database Access"]
        APIs["API Endpoints<br/>/config, /env"]
    end
    
    Init --> LoadConfig
    LoadConfig --> ConfigYAML
    LoadConfig --> InitDBYAML
    LoadConfig --> Database
    EnvVars --> EnvInterpolation
    ConfigYAML --> EnvInterpolation
    EnvInterpolation --> Encryption
    Encryption --> RedisCache
    InitDBYAML --> Database
    Database --> RedisCache
    RedisCache --> Settings
    Settings --> APIs
    Database --> ConfigDao
    ConfigDao --> APIs
```

**Sources**: [src/backend/bisheng/config.yaml](), [src/backend/bisheng/initdb_config.yaml]()

## Docker Deployment

The platform is deployed using Docker Compose with separate service definitions for core components and optional services. For details, see [Docker Deployment](#6.2).

### Core Services (`docker-compose.yml`)

The main compose file [docker/docker-compose.yml:1-193]() defines:

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| `mysql` | `mysql:8.0` | 3306 | Primary database with `bisheng` schema |
| `openfga-migrate` | `cr.dataelem.com/dataelement/openfga:v1.15.2-dm` | - | OpenFGA database migration |
| `openfga` | `cr.dataelem.com/dataelement/openfga:v1.15.2-dm` | 8080, 8081, 2112 | OpenFGA authorization service |
| `redis` | `redis:7.0.4` | 6379 | Cache and Celery broker |
| `backend` | `dataelement/bisheng-backend:v3.0.0-beta6` | 7860 | FastAPI application server |
| `backend_worker` | `dataelement/bisheng-backend:v3.0.0-beta6` | - | Celery async workers |
| `frontend` | `dataelement/bisheng-frontend:v3.0.0-beta6` | 3001 | Nginx + React SPA |
| `elasticsearch` | `docker.io/bitnamilegacy/elasticsearch:8.12.0` | 9200, 9300 | Full-text search engine |
| `etcd` | `quay.io/coreos/etcd:v3.5.5` | 2379 | Milvus metadata store |
| `minio` | `minio/minio:RELEASE.2023-03-20T20-16-18Z` | 9100, 9101 | Object storage for files and vectors |
| `milvus` | `milvusdb/milvus:v2.5.10` | 19530, 9091 | Vector database |

### Optional Services

Additional compose files for specialized features:
- **Document Processing**: `docker-compose-uns.yml` - Unstructured service with OCR capabilities
- **Model Fine-tuning**: `docker-compose-ft.yml` - GPU-enabled fine-tuning server
- **Document Editing**: `docker-compose-office.yml` - OnlyOffice document server

### Service Startup Modes

The backend container supports two startup modes via `entrypoint.sh`:

```bash
# API mode - FastAPI server
command: sh entrypoint.sh api

# Worker mode - Celery + Linsight workers  
command: sh entrypoint.sh worker
```

The worker mode starts three types of workers:
1. **Knowledge Celery Worker**: Queue `knowledge_celery`, 20 threads for file processing
2. **Workflow Celery Worker**: Queue `workflow_celery`, 100 threads for workflow execution
3. **Linsight Worker**: 4 processes with 5 max concurrency for SOP tasks

**Sources**: [docker/docker-compose.yml:1-193]()

## CI/CD Pipeline

Bisheng uses GitHub Actions for automated build, test, and deployment. The CI/CD system supports multi-architecture builds (AMD64/ARM64) with separate workflows for pre-release and production releases. For details, see [CI/CD Pipeline](#6.3).

### Build Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger: Git Tag Push"
        TagPush["git push --tags v*"]
    end
    
    subgraph "CI Workflow (.github/workflows/ci.yml)"
        BuildBackendAMD["build_bisheng_backend<br/>ubuntu-latest<br/>linux/amd64"]
        BuildBackendARM["build_backend_arm<br/>ubuntu-22.04-arm<br/>linux/arm64<br/>Remove ibm-db"]
        BuildFrontendAMD["build_bisheng_frontend<br/>ubuntu-latest<br/>linux/amd64"]
        BuildFrontendARM["build_frontend_arm<br/>ubuntu-22.04-arm<br/>linux/arm64"]
        NotifyFeishu1["notify_feishu<br/>Pre-release notification"]
    end
    
    subgraph "Docker Hub"
        BackendAMD["bisheng-backend:VERSION-amd64"]
        BackendARM["bisheng-backend:VERSION-arm64"]
        FrontendAMD["bisheng-frontend:VERSION-amd64"]
        FrontendARM["bisheng-frontend:VERSION-arm64"]
    end
    
    subgraph "Release Workflow (.github/workflows/release.yml)"
        Trigger["Trigger: GitHub Release Published"]
        CombineImages["combine_publish_images<br/>Create multi-arch manifests"]
        SyncRegistry["sync_dataelem_repos<br/>Sync to cr.dataelem.com"]
        TestPull["test_pull_images<br/>Verify availability"]
        NotifyFeishu2["notify_feishu<br/>Release notification"]
    end
    
    TagPush --> BuildBackendAMD
    TagPush --> BuildBackendARM
    TagPush --> BuildFrontendAMD
    TagPush --> BuildFrontendARM
    
    BuildBackendAMD --> BackendAMD
    BuildBackendARM --> BackendARM
    BuildFrontendAMD --> FrontendAMD
    BuildFrontendARM --> FrontendARM
    
    BackendAMD --> NotifyFeishu1
    BackendARM --> NotifyFeishu1
    FrontendAMD --> NotifyFeishu1
    FrontendARM --> NotifyFeishu1
    
    Trigger --> CombineImages
    CombineImages --> SyncRegistry
    SyncRegistry --> TestPull
    TestPull --> NotifyFeishu2
```

### Version Management

Version updates are synchronized across the codebase using [update.sh:1-14]():
- `docker/docker-compose.yml`: Service image tags
- `src/backend/pyproject.toml`: Package version
- `src/backend/uv.lock`: Package version (normalized PEP 440 form)
- `src/backend/bisheng/__init__.py`: Module version constant
- `src/frontend/platform/package.json`: Frontend platform version
- `src/frontend/client/package.json`: Frontend client version

Current platform version is defined as `3.0.0-beta6` in [src/backend/bisheng/__init__.py:7]().

**Sources**: [update.sh:1-14](), [src/backend/bisheng/__init__.py:7](), [docker/docker-compose.yml:87](), [src/backend/pyproject.toml:3](), [src/backend/uv.lock:11](), [src/frontend/platform/package.json:2](), [src/frontend/client/package.json:3]()

## Repository Conventions and Specs

The Bisheng repository follows specific conventions for organizing features, documentation, and agent-related assets. For details, see [Repository Conventions and Specs](#6.4).

### Feature-Driven Development Layout

The `features/` directory is structured to support spec-driven development, with dedicated subdirectories for specifications, designs, and tasks related to each feature.

### Documentation and Specifications

Key documentation assets include:
- `docs/architecture`: High-level architectural overviews.
- `PRDs`: Product Requirement Documents.

### Agent and Skill Definitions

The repository includes:
- `AGENTS.md` and `CLAUDE.md`: Guides and specifications for agents.
- `.claude/` and `.cursor/`: Directories containing definitions for skills and other agent-related assets.

### Operational Scripts

Various operational scripts are maintained for tasks such as:
- `update.sh`: Automating version updates across the codebase.
- `bisheng-sync.sh`: Synchronization tasks.
- `deploy.sh`: Deployment-related operations.

**Sources**: [update.sh:1-14](), [.gitignore:16-21](), [.gitignore:309-312]()

---

