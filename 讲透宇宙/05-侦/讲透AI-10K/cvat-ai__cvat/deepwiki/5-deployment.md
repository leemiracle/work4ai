<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 5 Deployment · fetched 2026-11-19 -->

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

