<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 2 Setup and Deployment · fetched 2026-11-19 -->

# Setup and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/onyx/configs/app_configs.py](backend/onyx/configs/app_configs.py)
- [backend/tests/external_dependency_unit/craft_helm/test_craft_fc_preflight.py](backend/tests/external_dependency_unit/craft_helm/test_craft_fc_preflight.py)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/docker-compose.prod.yml](cli/internal/deploy/deployfiles/embedded/docker_compose/docker-compose.prod.yml)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/docker-compose.yml](cli/internal/deploy/deployfiles/embedded/docker_compose/docker-compose.yml)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/env.template](cli/internal/deploy/deployfiles/embedded/docker_compose/env.template)
- [ct.yaml](ct.yaml)
- [deployment/docker_compose/docker-compose.dev.yml](deployment/docker_compose/docker-compose.dev.yml)
- [deployment/docker_compose/docker-compose.prod-no-letsencrypt.yml](deployment/docker_compose/docker-compose.prod-no-letsencrypt.yml)
- [deployment/docker_compose/docker-compose.prod.yml](deployment/docker_compose/docker-compose.prod.yml)
- [deployment/docker_compose/docker-compose.search-testing.yml](deployment/docker_compose/docker-compose.search-testing.yml)
- [deployment/docker_compose/docker-compose.template.yml](deployment/docker_compose/docker-compose.template.yml)
- [deployment/docker_compose/docker-compose.yml](deployment/docker_compose/docker-compose.yml)
- [deployment/docker_compose/env.template](deployment/docker_compose/env.template)
- [deployment/helm/README.md](deployment/helm/README.md)
- [deployment/helm/charts/onyx/Chart.lock](deployment/helm/charts/onyx/Chart.lock)
- [deployment/helm/charts/onyx/Chart.yaml](deployment/helm/charts/onyx/Chart.yaml)
- [deployment/helm/charts/onyx/scripts/craft-fc-preflight.sh](deployment/helm/charts/onyx/scripts/craft-fc-preflight.sh)
- [deployment/helm/charts/onyx/templates/_helpers.tpl](deployment/helm/charts/onyx/templates/_helpers.tpl)
- [deployment/helm/charts/onyx/templates/configmap.yaml](deployment/helm/charts/onyx/templates/configmap.yaml)
- [deployment/helm/charts/onyx/templates/craft-fc-preflight.yaml](deployment/helm/charts/onyx/templates/craft-fc-preflight.yaml)
- [deployment/helm/charts/onyx/templates/sandbox-podtemplate.yaml](deployment/helm/charts/onyx/templates/sandbox-podtemplate.yaml)
- [deployment/helm/charts/onyx/templates/sandbox-proxy/deployment.yaml](deployment/helm/charts/onyx/templates/sandbox-proxy/deployment.yaml)
- [deployment/helm/charts/onyx/templates/sandbox-proxy/networkpolicy.yaml](deployment/helm/charts/onyx/templates/sandbox-proxy/networkpolicy.yaml)
- [deployment/helm/charts/onyx/templates/sandbox-proxy/pdb.yaml](deployment/helm/charts/onyx/templates/sandbox-proxy/pdb.yaml)
- [deployment/helm/charts/onyx/templates/sandbox-proxy/rbac.yaml](deployment/helm/charts/onyx/templates/sandbox-proxy/rbac.yaml)
- [deployment/helm/charts/onyx/templates/sandbox-proxy/service.yaml](deployment/helm/charts/onyx/templates/sandbox-proxy/service.yaml)
- [deployment/helm/charts/onyx/values.yaml](deployment/helm/charts/onyx/values.yaml)
- [documentation/deployment/local/craft_kubernetes.mdx](documentation/deployment/local/craft_kubernetes.mdx)

</details>



This document provides a high-level overview of how to deploy and configure Onyx. It covers the main deployment approaches—Docker Compose for local, testing, and small-scale deployments, and Kubernetes for scalable production scenarios. It also introduces the environment configuration and database migration process. Detailed technical guides for each topic are available as child pages:

- [Docker Compose Deployment](#2.1)
- [Kubernetes Deployment](#2.2)
- [Environment Configuration](#2.3)
- [Database Migrations](#2.4)

---

## Deployment Architecture Overview

Onyx runs as a multi-container system, orchestrated either by Docker Compose or Kubernetes. It consists of:

- Frontend (Next.js)
- Backend API (FastAPI)
- Background workers (Celery via supervisord)
- Model servers (inference and indexing)
- Data services (PostgreSQL, OpenSearch/Vespa, Redis, MinIO)
- Optional services such as MCP server and code interpreter

### System Components and Container Mapping

```mermaid
graph TB
    subgraph "Entry Point"
        nginx["nginx:1.25.5-alpine<br/>Reverse Proxy<br/>Ports 80/443"]
    end
    
    subgraph "Application Layer"
        api_server["api_server<br/>FastAPI backend<br/>Port 8080<br/>Image: onyx-backend<br/>Entry point: onyx.main:app"]
        web_server["web_server<br/>Next.js frontend<br/>Image: onyx-web-server"]
        background["background<br/>Celery workers<br/>Image: onyx-backend<br/>supervisord_entrypoint.sh"]
    end
    
    subgraph "ML Layer"
        inference_model_server["inference_model_server<br/>Port 9000<br/>Image: onyx-model-server<br/>model_server.main:app"]
        indexing_model_server["indexing_model_server<br/>Port 9000<br/>Image: onyx-model-server<br/>INDEXING_ONLY=True"]
    end
    
    subgraph "Data Layer"
        relational_db["relational_db<br/>PostgreSQL 15.2-alpine<br/>Port 5432"]
        opensearch["opensearch<br/>OpenSearch 3.6.0<br/>Port 9200"]
        cache["cache<br/>Redis 7.4-alpine<br/>Port 6379"]
        minio["minio<br/>MinIO<br/>Ports 9000 (API), 9001 (Console)"]
    end
    
    subgraph "Optional Services"
        code_interpreter["code-interpreter<br/>Port 8000<br/>Configured by CODE_INTERPRETER_BASE_URL"]
        mcp_server["mcp_server<br/>Port 8090<br/>MCP_SERVER_ENABLED flag"]
    end
    
    nginx --> api_server
    nginx --> web_server
    
    api_server --> relational_db
    api_server --> opensearch
    api_server --> cache
    api_server --> minio
    api_server --> inference_model_server
    
    background --> relational_db
    background --> opensearch
    background --> cache
    background --> minio
    background --> inference_model_server
    background --> indexing_model_server
    
    web_server --> api_server
```

### Service Responsibilities

| Service | Container Image | Purpose | Key Configuration Variables |
|---|---|---|---|
| `nginx` | `nginx:1.25.5-alpine` | Reverse proxy, TLS termination | `DOMAIN` [deployment/docker_compose/docker-compose.search-testing.yml:188-190]() |
| `api_server` | `onyx-backend` | REST API & WebSocket backend | `AUTH_TYPE`, `POSTGRES_HOST`, `OPENSEARCH_HOST` [deployment/docker_compose/docker-compose.prod.yml:43-51]() |
| `web_server` | `onyx-web-server` | Frontend UI (Next.js) | `INTERNAL_URL` [deployment/docker_compose/docker-compose.search-testing.yml:103-104]() |
| `background` | `onyx-backend` | Celery workers via supervisord | `supervisord_entrypoint.sh` [deployment/docker_compose/docker-compose.prod.yml:108-109]() |
| `inference_model_server`| `onyx-model-server` | Embeddings for queries | `MIN_THREADS_ML_MODELS` [deployment/docker_compose/docker-compose.search-testing.yml:112-113]() |
| `indexing_model_server`| `onyx-model-server` | Embeddings for document indexing | `INDEXING_ONLY=True` [deployment/docker_compose/docker-compose.search-testing.yml:131-132]() |
| `relational_db` | `postgres:15.2-alpine` | User and chat data storage | `POSTGRES_USER`, `POSTGRES_PASSWORD` [deployment/docker_compose/docker-compose.search-testing.yml:146-148]() |
| `opensearch` | `opensearchproject/opensearch` | Search and vector database | `OPENSEARCH_ADMIN_PASSWORD` [deployment/docker_compose/docker-compose.prod.yml:48-48]() |
| `cache` | `redis:7.4-alpine` | Task queues, sessions | `REDIS_HOST` [deployment/docker_compose/docker-compose.prod.yml:49-49]() |
| `minio` | `minio/minio` | S3-compatible file storage | `S3_ENDPOINT_URL`, `S3_AWS_ACCESS_KEY_ID` [deployment/docker_compose/docker-compose.prod.yml:58-59]() |

Sources: [deployment/docker_compose/docker-compose.yml:44-171](), [deployment/docker_compose/docker-compose.prod.yml:9-169](), [deployment/docker_compose/docker-compose.prod-no-letsencrypt.yml:9-169](), [deployment/docker_compose/docker-compose.search-testing.yml:4-178]()

---

## Deployment Methods

### Docker Compose

Docker Compose is ideal for development, testing, and small to medium production setups. It orchestrates all core services defined in YAML files, allowing you to select overlays and configurations per environment. For details, see [Docker Compose Deployment](#2.1).

**Available Compose Files and Their Roles:**

| File | Description | Highlights |
|---|---|---|
| `docker-compose.yml` | Base/default configuration | Defines core services with basic environment variables, `AUTH_TYPE=basic` by default. [deployment/docker_compose/docker-compose.yml:88-99]() |
| `docker-compose.dev.yml` | Development override | Exposes service ports for direct access and uses dev-target images. [deployment/docker_compose/docker-compose.dev.yml:22-112]() |
| `docker-compose.prod.yml` | Production configuration | Uses production-ready images, resource limits, and secure env vars. [deployment/docker_compose/docker-compose.prod.yml:10-61]() |
| `docker-compose.prod-no-letsencrypt.yml` | Production without Let's Encrypt integration | Similar to prod.yml but excludes auto TLS management. [deployment/docker_compose/docker-compose.prod-no-letsencrypt.yml:10-61]() |
| `docker-compose.search-testing.yml` | Specialized for search evaluation | Configures optimized environment for search/indexing tests. [deployment/docker_compose/docker-compose.search-testing.yml:4-40]() |

For usage, commonly Docker Compose can be run combining the base with an overlay, e.g.:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d --wait
```

Alternatively, use the `onyx-cli` tool to automate deployment steps.

Sources: [deployment/docker_compose/docker-compose.dev.yml:1-112](), [deployment/docker_compose/docker-compose.prod.yml:1-169](), [deployment/docker_compose/docker-compose.prod-no-letsencrypt.yml:1-169](), [deployment/docker_compose/docker-compose.search-testing.yml:1-178](), [deployment/docker_compose/docker-compose.yml:1-171]()

---

### Kubernetes

For scalable, fault-tolerant, and enterprise-grade deployments, Onyx provides Kubernetes Helm charts.

**Key Features of the Kubernetes Deployment:**

- **Helm subcharts** for PostgreSQL (`cloudnative-pg`), OpenSearch, Redis, and MinIO manage each data component [deployment/helm/charts/onyx/Chart.yaml:32-69]().
- **Configurable components** including toggling vector search backend and enabling background tasks via `vectorDB` and subchart toggles [deployment/helm/charts/onyx/values.yaml:127-136]().
- **Resource requests and limits** are explicitly declared for model servers and OpenSearch to optimize cluster resource usage.
- **Cloud provider integration** with Terraform modules is provided for AWS EKS clusters.

This orchestration includes ConfigMaps for settings, PersistentVolumeClaims for storage, and Definitions for background worker deployments.

For a comprehensive guide and step-by-step instructions, see [Kubernetes Deployment](#2.2).

Sources: [deployment/helm/charts/onyx/Chart.yaml:32-73](), [deployment/helm/charts/onyx/values.yaml:86-183]()

---

## Environment Configuration

Onyx services are primarily configured through environment variables defined in `.env` files or external environment providers (e.g., Kubernetes ConfigMaps).

### Configuration Loading Hierarchy

```mermaid
graph LR
    env_template["env.template (reference defaults)"] --> dot_env[".env file (local overrides)"]
    dot_env --> api_server["api_server"]
    dot_env --> background["background workers"]
    dot_env --> model_servers["inference_model_server and indexing_model_server"]
```

Key environment variable groups include:

- **Authentication:** Controls auth methods such as `basic`, `google_oauth`, `oidc`, `saml`, or `cloud` with `AUTH_TYPE` [deployment/docker_compose/docker-compose.prod.yml:45-45]().
- **File Store Backend:** Select between `s3` (default MinIO-compatible) or `postgres` for file storage with `FILE_STORE_BACKEND` [deployment/docker_compose/docker-compose.yml:89-89]().
- **Enterprise Features:** Enable paid features with enterprise configuration flags.
- **Model Server & API Hosts:** Environment variables allow specification of service endpoints like `MODEL_SERVER_HOST`, `CODE_INTERPRETER_BASE_URL`, etc [deployment/docker_compose/docker-compose.prod.yml:50-51]().
- **Secrets & Access Keys:** Credentials for OpenSearch, Postgres, MinIO, Redis, and external systems are set via env vars [deployment/docker_compose/docker-compose.prod.yml:46-60]().

### Example: Partial .env Template Values

```dotenv
AUTH_TYPE=basic
FILE_STORE_BACKEND=s3
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
OPENSEARCH_ADMIN_PASSWORD=StrongPassword123!
REDIS_HOST=cache
S3_ENDPOINT_URL=http://minio:9000
S3_AWS_ACCESS_KEY_ID=minioadmin
S3_AWS_SECRET_ACCESS_KEY=minioadmin
ENABLE_CRAFT=false
```

For a complete list and explanations, see [Environment Configuration](#2.3).

Sources: [deployment/docker_compose/docker-compose.yml:88-104](), [deployment/docker_compose/docker-compose.prod.yml:43-61](), [deployment/docker_compose/env.template:1-79]()

---

## Database Migrations

Onyx uses Alembic to manage schema evolutions safely and incrementally. For details on migration execution and multi-tenant management, see [Database Migrations](#2.4).

### Migration Workflow

On container startup, the API server runs Alembic migrations automatically:

```mermaid
sequenceDiagram
    participant API as api_server Container
    participant DB as PostgreSQL
    
    Note over API: Startup
    API->>API: Detect deployment mode
    
    alt Single-Tenant Mode
        API->>DB: alembic upgrade head
    else Multi-Tenant Mode (schema_private)
        API->>DB: alembic -n schema_private upgrade head
    end
    
    API->>API: Start FastAPI Uvicorn server
```

Migrations are triggered as part of the API server container command—e.g.,

```shell
/bin/sh -c "alembic upgrade head && uvicorn onyx.main:app --host 0.0.0.0 --port 8080"
```

This guarantees the database schema is up-to-date before the application starts processing requests. Multi-tenant deployments use a dedicated Alembic revision context for tenant isolation.

Sources: [deployment/docker_compose/docker-compose.yml:56-58](), [deployment/docker_compose/docker-compose.prod.yml:19-21]()

---

## Health and Initialization

Containers are equipped with health checks to coordinate startup order and ensure service readiness.

| Service | Health Check Description | Purpose |
|---|---|---|
| `api_server` | HTTP GET `/health` endpoint responding correctly | Ensure FastAPI is accepting traffic |
| `relational_db` | PostgreSQL readiness configured by max_connections | Confirm database service is accepting conns |
| `opensearch` | Container healthchecks with memory locking & retries | Search backend readiness |
| `minio` | API endpoint readiness check after CA cert update | File storage availability |

Health check configurations tune startup intervals and timeouts to allow for migrations and service initialization, avoiding false negatives during cold starts. For example, `api_server` has a `start_period` of `600s` to accommodate migrations on a fresh database [deployment/docker_compose/docker-compose.prod.yml:84-88]().

Sources: [deployment/docker_compose/docker-compose.yml:115-130](), [deployment/docker_compose/docker-compose.prod.yml:73-88](), [deployment/docker_compose/docker-compose.dev.yml:37-40]()

---

This overview connects the natural language concepts described in the Onyx documentation (services, deployment modes, configuration) to concrete code artifacts and deployment structures. For implementation details, refer to the linked child pages.

Sources:
- deployment/docker_compose/docker-compose.yml (lines 1-171)
- deployment/docker_compose/docker-compose.dev.yml (lines 1-112)
- deployment/docker_compose/docker-compose.prod.yml (lines 1-169)
- deployment/docker_compose/docker-compose.prod-no-letsencrypt.yml (lines 1-169)
- deployment/docker_compose/docker-compose.search-testing.yml (lines 1-178)
- deployment/docker_compose/env.template (lines 1-79)
- deployment/helm/charts/onyx/Chart.yaml (lines 1-74)
- deployment/helm/charts/onyx/values.yaml (lines 1-183)

---

