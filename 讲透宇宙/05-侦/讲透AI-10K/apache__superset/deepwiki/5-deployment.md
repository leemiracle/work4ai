<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · page 5 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc.example](.envrc.example)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-compose-image-tag.yml](docker-compose-image-tag.yml)
- [docker-compose-light.yml](docker-compose-light.yml)
- [docker-compose-non-dev.yml](docker-compose-non-dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/.env](docker/.env)
- [docker/.env-local.example](docker/.env-local.example)
- [docker/docker-bootstrap.sh](docker/docker-bootstrap.sh)
- [docker/docker-frontend.sh](docker/docker-frontend.sh)
- [docker/entrypoints/docker-ci.sh](docker/entrypoints/docker-ci.sh)
- [helm/superset/Chart.lock](helm/superset/Chart.lock)
- [helm/superset/Chart.yaml](helm/superset/Chart.yaml)
- [helm/superset/README.md](helm/superset/README.md)
- [helm/superset/templates/_helpers.tpl](helm/superset/templates/_helpers.tpl)
- [helm/superset/templates/configmap-superset.yaml](helm/superset/templates/configmap-superset.yaml)
- [helm/superset/templates/deployment-beat.yaml](helm/superset/templates/deployment-beat.yaml)
- [helm/superset/templates/deployment-flower.yaml](helm/superset/templates/deployment-flower.yaml)
- [helm/superset/templates/deployment-worker.yaml](helm/superset/templates/deployment-worker.yaml)
- [helm/superset/templates/deployment-ws.yaml](helm/superset/templates/deployment-ws.yaml)
- [helm/superset/templates/deployment.yaml](helm/superset/templates/deployment.yaml)
- [helm/superset/templates/ingress.yaml](helm/superset/templates/ingress.yaml)
- [helm/superset/templates/init-job.yaml](helm/superset/templates/init-job.yaml)
- [helm/superset/templates/secret-env.yaml](helm/superset/templates/secret-env.yaml)
- [helm/superset/templates/secret-superset-config.yaml](helm/superset/templates/secret-superset-config.yaml)
- [helm/superset/templates/secret-ws.yaml](helm/superset/templates/secret-ws.yaml)
- [helm/superset/values.yaml](helm/superset/values.yaml)
- [requirements/translations.in](requirements/translations.in)
- [scripts/__init__.py](scripts/__init__.py)
- [scripts/change_detector.py](scripts/change_detector.py)
- [scripts/docker-compose-up.sh](scripts/docker-compose-up.sh)
- [superset-frontend/.gitignore](superset-frontend/.gitignore)
- [superset-frontend/tools/webpack.proxy-config.test.js](superset-frontend/tools/webpack.proxy-config.test.js)
- [superset-frontend/webpack.config.js](superset-frontend/webpack.config.js)
- [superset-frontend/webpack.proxy-config.js](superset-frontend/webpack.proxy-config.js)
- [tests/unit_tests/docker_compose_image_tag_test.py](tests/unit_tests/docker_compose_image_tag_test.py)
- [tests/unit_tests/scheduled_docker_image_refresh_test.py](tests/unit_tests/scheduled_docker_image_refresh_test.py)
- [tests/unit_tests/scripts/change_detector_test.py](tests/unit_tests/scripts/change_detector_test.py)

</details>



Apache Superset supports two primary deployment strategies: Docker Compose for local development environments and Kubernetes Helm for production deployments. Both strategies utilize the same multi-stage Docker build system and share common architectural components, but differ in orchestration, scalability, and operational complexity.

This page provides a high-level overview of deployment architecture common to both strategies. For comprehensive implementation details, refer to the child pages:
- [Docker Images and Docker Compose](#5.1) — Document the multi-stage `Dockerfile`, helper scripts in `docker/`, and Docker Compose setups for local development including hot reloading and multi-instance support.
- [Kubernetes Helm Deployment](#5.2) — Explain the Helm chart in `helm/superset/` for Kubernetes deployment, including service configuration, Celery worker/beat/flower deployments, scaling, secrets management, and initialization jobs.

## Deployment Strategy Comparison

| Aspect | Docker Compose | Kubernetes Helm |
|--------|---------------|-----------------|
| **Primary Use Case** | Local development, testing | Production, staging environments |
| **Orchestration** | `docker-compose.yml` [docker-compose.yml:1-181]() | Helm charts in `helm/superset/` [helm/superset/Chart.yaml:1-41]() |
| **Setup Complexity** | Low - single command startup | Medium - requires Kubernetes cluster |
| **Scalability** | Limited - single host | Horizontal - multi-node clusters |
| **High Availability** | No built-in HA | Pod replication, rolling updates |
| **Configuration** | Environment files, volume mounts | Values files, ConfigMaps, Secrets |
| **Service Discovery** | Docker network | Kubernetes Services |
| **Hot Reload** | Frontend and backend | Requires pod restart |

Docker Compose is explicitly not supported for production environments [docker-compose.yml:19-22]().

Sources: [docker-compose.yml:1-26](), [helm/superset/Chart.yaml:17-41](), [helm/superset/values.yaml:18-103]()

## Service Architecture Overview

All Superset deployments orchestrate a common set of services. The diagram below maps these logical services to their specific code identifiers and implementation scripts.

### Code-to-Service Mapping

```mermaid
graph TB
    subgraph External["External Access"]
        Users["Users/Browsers"]
    end
    
    subgraph ApplicationLayer["Application Layer"]
        SupersetNode["superset (supersetNode)<br/>Flask + Gunicorn on :8088<br/>Cmd: docker-bootstrap.sh app<br/>Script: run-server.sh"]
        SupersetWorker["superset-worker (supersetWorker)<br/>Celery worker process<br/>Cmd: docker-bootstrap.sh worker<br/>Concurrency: CELERYD_CONCURRENCY"]
        SupersetBeat["superset-worker-beat (supersetCeleryBeat)<br/>Celery beat scheduler<br/>Cmd: docker-bootstrap.sh beat<br/>Singleton: replicas=1"]
        SupersetWS["superset-websocket (supersetWebsockets)<br/>Node.js WebSocket server on :8080<br/>Image: superset-websocket/Dockerfile"]
        SupersetMCP["superset-mcp<br/>FastMCP AI Service on :5008<br/>Cmd: docker-bootstrap.sh mcp"]
    end
    
    subgraph DataLayer["Data Layer"]
        Postgres["db (postgresql)<br/>PostgreSQL metadata database<br/>Port: 5432<br/>Stores: dashboards, users, query history"]
        Redis["redis<br/>Redis key-value store<br/>Port: 6379<br/>Broker/Results/Cache"]
    end
    
    subgraph Init["Initialization"]
        SupersetInit["superset-init<br/>One-time database setup<br/>Script: docker-init.sh<br/>Steps: db upgrade, init, create-admin"]
    end
    
    Users --> SupersetNode
    Users -.->|"WebSocket"| SupersetWS
    
    SupersetInit -->|"superset db upgrade"| Postgres
    
    SupersetNode --> Postgres
    SupersetNode --> Redis
    SupersetWorker --> Postgres
    SupersetWorker --> Redis
    SupersetBeat --> Redis
    SupersetWS -.-> Redis
    SupersetMCP --> SupersetNode
```

### Core Service Components

*   **Web Server (`supersetNode`):** Serves the Flask application. In production, it uses `run-server.sh` [docker/entrypoints/run-server.sh:1-20]() to launch Gunicorn. In development, it uses `flask run` with the `--reload` flag [docker/docker-bootstrap.sh:101-103]().
*   **Background Worker (`supersetWorker`):** A Celery worker that processes long-running queries and reports. It is started via `celery --app=superset.tasks.celery_app:app worker` [docker/docker-bootstrap.sh:74]().
*   **Scheduler (`supersetCeleryBeat`):** Handles scheduled tasks like alert reports. It must run as a singleton [helm/superset/templates/deployment-beat.yaml:38-39]() and uses `celery beat` [docker/docker-bootstrap.sh:79]().
*   **WebSocket Server (`supersetWebsockets`):** A Node.js service in `superset-websocket/` [docker-compose.yml:138-139]() that enables real-time async query updates via Redis Streams.
*   **MCP Service:** A Model Context Protocol service for AI agent integration, started via `superset mcp run` [docker/docker-bootstrap.sh:109-112]().

Sources: [docker-compose.yml:49-188](), [docker/docker-bootstrap.sh:70-116](), [helm/superset/values.yaml:252-706]()

## Initialization Process

Before services can start, the metadata database must be initialized. This process is handled by the `superset-init` service or initialization jobs.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Init as superset-init
    participant DB as PostgreSQL
    participant Script as docker-init.sh
    
    Init->>DB: Wait for TCP connectivity
    DB-->>Init: Connection ready
    
    Init->>Script: Execute initialization logic
    
    Script->>DB: superset db upgrade
    Note over DB: Apply Alembic migrations
    
    Script->>DB: superset init
    Note over DB: Create default roles/permissions
    
    Script->>DB: superset fab create-admin
    Note over DB: Create admin user (admin/admin)
    
    alt Load Examples Enabled
        Script->>DB: superset load_examples
    end
    
    Script-->>Init: Exit 0 (Success)
```

In Kubernetes, this logic is encapsulated in the `init-db` Job [helm/superset/templates/init-job.yaml:21-24](). It utilizes Helm hooks and requires a `SECRET_KEY` for secure session signing and data encryption [helm/superset/README.md:43-48]().

Sources: [docker/docker-init.sh:1-81](), [helm/superset/templates/init-job.yaml:101-149](), [helm/superset/values.yaml:729-730]()

## Configuration Management

Superset uses a hierarchy of configuration methods to manage environment-specific settings.

### Configuration Methods

| Method | Description | Implementation |
|--------|-------------|----------------|
| **Environment Variables** | Core connectivity and secrets | `extraEnv` [helm/superset/values.yaml:99]() and `extraSecretEnv` [helm/superset/values.yaml:134]() |
| **Python Overrides** | Deep application configuration | `configOverrides` [helm/superset/values.yaml:102]() appended to `superset_config.py` |
| **Secret Management** | Encrypted keys and passwords | `SUPERSET_SECRET_KEY` [helm/superset/README.md:43-47]() and `envFromSecret` [helm/superset/values.yaml:94]() |

### Metadata Database Connection
The connection to the metadata database is defined by `SQLALCHEMY_DATABASE_URI`. In the Helm chart, this is constructed from the `postgresql` dependency [helm/superset/Chart.yaml:33-37]() or provided via the `SUPERSET__SQLALCHEMY_DATABASE_URI` environment variable [docker/docker-bootstrap.sh:41]().

Sources: [helm/superset/values.yaml:33-155](), [docker/docker-bootstrap.sh:35-55](), [docker-compose.yml:102-115]()

## Deployment Targets

The codebase supports multiple Docker build targets defined in the root `Dockerfile` [Dockerfile:1-184]():

1.  **`superset-node-ci`**: Base for building frontend assets and CI [Dockerfile:32]().
2.  **`superset-node`**: Used for compiling frontend assets via Webpack [Dockerfile:86]().
3.  **`python-base`**: The foundational Python layer using `uv` for fast dependency management [Dockerfile:134-152]().

Sources: [Dockerfile:1-184](), [docker-compose.yml:38-48](), [docker-compose-non-dev.yml:32-37]()

---

