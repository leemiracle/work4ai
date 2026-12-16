<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 8 Infrastructure and Operations · fetched 2026-11-12 -->

# Infrastructure and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/basic-ci.yml](.github/workflows/basic-ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/openapi-ci.yml](.github/workflows/openapi-ci.yml)
- [.github/workflows/security-ci.yml](.github/workflows/security-ci.yml)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [docker-compose.build.yml](docker-compose.build.yml)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [scripts/check_mojibake.py](scripts/check_mojibake.py)

</details>



This section describes the deployment architecture, continuous integration pipelines, observability stack, and security hardening measures for QuantDinger. The system is designed to be "cloud-native by default," utilizing container orchestration to manage the lifecycle of its multi-process backend and supporting services.

### Operational Overview

QuantDinger's infrastructure is built around a containerized model that separates stateful services (PostgreSQL, Redis) from stateless application workers. The deployment lifecycle is managed through Docker Compose for orchestration and GitHub Actions for automated quality gates and image publishing.

The following diagram maps the high-level infrastructure components to their respective code entities and configuration blocks:

**Infrastructure Component Mapping**
```mermaid
graph TD
    subgraph "Orchestration Space"
        DC["docker-compose.yml"]
        GHCR["docker-compose.ghcr.yml"]
        PROD["docker-compose.production.yml"]
    end

    subgraph "Code Entity Space (Backend)"
        API["Process: API (Gunicorn)"]
        MIG["Process: Migration"]
        SCHED["Process: Scheduler"]
        WORK["Process: Trading Worker"]
        DOCKER["backend_api_python/Dockerfile"]
    end

    subgraph "External Resources"
        PG[("PostgreSQL:18.3-alpine")]
        RD[("Redis:8-alpine (Cache)")]
        RDJ[("Redis:8-alpine (Jobs)")]
    end

    DC -->|defines| DOCKER
    DOCKER -->|builds| API
    DOCKER -->|builds| MIG
    GHCR -->|pulls| API
    
    API -->|depends_on| PG
    API -->|depends_on| RD
    WORK -->|depends_on| RDJ
    
    MIG -->|runs| MIG_CMD["app.commands.migrate"]
    API -->|runs| RUN_APP["run:app"]
```
**Sources:** [docker-compose.yml:29-181](), [docker-compose.ghcr.yml:124-180](), [backend_api_python/Dockerfile:90-91]()

---

### 8.1 Docker Deployment and Container Architecture
QuantDinger provides multiple entry points for deployment depending on the environment. The primary orchestration is handled via `docker-compose.yml`, which defines the service dependency graph and build arguments.

*   **Standard Deployment:** Uses local source for the backend and GHCR images for the frontend [docker-compose.yml:11-13]().
*   **Zero-Repo Deployment:** `docker-compose.ghcr.yml` allows users to deploy the entire stack using only the Compose file and an environment configuration, pulling all images from the GitHub Container Registry [docker-compose.ghcr.yml:1-12]().
*   **Regional Optimization:** The backend Dockerfile supports a `BUILD_REGION=cn` argument to switch to Aliyun mirrors for Apt and PyPI, significantly improving build speeds in mainland China [backend_api_python/Dockerfile:18-37]().

For details, see [Docker Deployment and Container Architecture](#8.1).

**Sources:** [docker-compose.yml:1-37](), [docker-compose.ghcr.yml:1-37](), [backend_api_python/Dockerfile:6-12]()

---

### 8.2 CI/CD Pipelines and Quality Gates
The project utilizes GitHub Actions to enforce code quality and automate releases. The pipeline is divided into specialized workflows:

*   **Backend CI:** Handles linting via `ruff`, Python syntax checks, and sharded `pytest` execution [ .github/workflows/basic-ci.yml:14-145]().
*   **Docker Publish:** Builds multi-arch (amd64/arm64) images and handles semantic version tagging for releases [ .github/workflows/docker-publish.yml:83-100]().
*   **OpenAPI CI:** Ensures the generated `openapi.yaml` remains in sync with the code and detects breaking changes using `oasdiff` [ .github/workflows/openapi-ci.yml:49-94]().
*   **Encoding Guard:** A specialized `check_mojibake.py` script prevents UTF-8 corruption in the repository [scripts/check_mojibake.py:35-52]().

For details, see [CI/CD Pipelines and Quality Gates](#8.2).

**Sources:** [ .github/workflows/basic-ci.yml:1-185](), [ .github/workflows/docker-publish.yml:1-121](), [ .github/workflows/openapi-ci.yml:1-100](), [scripts/check_mojibake.py:1-121]()

---

### 8.3 Observability Stack
QuantDinger supports an optional observability layer via `docker-compose.observability.yml`. This stack integrates Prometheus for metrics collection and Grafana for visualization.

*   **Metrics:** The backend exposes an internal metrics endpoint, while `postgres-exporter` and `redis-exporter` provide infrastructure-level insights.
*   **Logging:** Containers are configured with `json-file` logging drivers and `X-Request-ID` propagation to ensure traceability across services [docker-compose.yml:44-48]().
*   **Dashboards:** Bundled Grafana JSON definitions provide a "Runtime Overview" of strategy performance and system health.

For details, see [Observability Stack](#8.3).

**Sources:** [docker-compose.yml:44-48](), [ .env.example:26-30]()

---

### 8.4 Production Hardening and Security
Security is enforced at both the container and application levels. The system includes a production-specific override (`docker-compose.production.yml`) to apply hardening measures.

*   **Container Security:** Services run as a non-root user (`UID 10001`), use `no-new-privileges:true`, and implement `pids_limit` to prevent fork bombs [backend_api_python/Dockerfile:70-71](), [docker-compose.yml:40-42]().
*   **Credential Protection:** Sensitive data is encrypted at rest using `CREDENTIAL_ENCRYPTION_KEY`. A mandatory `SECRET_KEY` check prevents the application from starting with default, insecure values [docker-compose.yml:15-16]().
*   **Preflight Checks:** The system includes a `check_production_config.py` script to validate environment variables before deployment.

**Security Architecture Flow**
```mermaid
graph LR
    subgraph "Inbound Security"
        TLS["TLS Termination (Reverse Proxy)"]
        JWT["JWT Validation (app.auth)"]
    end

    subgraph "Runtime Security"
        USER["Non-Root User (UID:10001)"]
        PRIV["no-new-privileges: true"]
        LIMIT["pids_limit: 512"]
    end

    subgraph "Data Security"
        ENC["Credential Encryption (AES-256)"]
        REDIS_ISO["Redis Tier Separation"]
    end

    TLS --> JWT
    JWT --> USER
    USER --> PRIV
    PRIV --> LIMIT
    LIMIT --> ENC
    ENC --> REDIS_ISO
```

For details, see [Production Hardening and Security](#8.4).

**Sources:** [backend_api_python/Dockerfile:70-71](), [docker-compose.yml:15-16](), [docker-compose.yml:40-42](), [docker-compose.ghcr.yml:41-43]()

---

