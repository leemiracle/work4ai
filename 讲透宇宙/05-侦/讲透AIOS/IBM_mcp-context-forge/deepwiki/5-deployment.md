<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 5 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [charts/mcp-stack/values.yaml](charts/mcp-stack/values.yaml)
- [docs/docs/manage/configuration.md](docs/docs/manage/configuration.md)
- [mcpgateway/config.py](mcpgateway/config.py)

</details>



This page presents a comprehensive guide for deploying ContextForge across various environments, ranging from local development setups to large-scale production clusters orchestrated by Kubernetes. It outlines the supported deployment modes, architectural considerations, and configurations to apply for production readiness.

For detailed configuration instructions, environment variables, and validation, see [Configuration Management](#5.1). To learn how to run ContextForge for local setups, see [Local Development Deployment](#5.2). For multi-service Docker stacks, refer to [Docker Compose Deployment](#5.3). For production-grade Kubernetes deployments, see [Kubernetes & Helm Deployment](#5.4). Database setup and migrations are covered in [Database Bootstrap & Migrations](#5.5). For tips on optimizing performance and scaling, see [Performance Tuning & Scaling](#5.6). Finally, for security best practices and compliance, consult [Production Security Checklist](#5.7).

---

## Deployment Architecture Overview

ContextForge is designed for operational flexibility and can be deployed according to your scale, resilience, and infrastructure preferences:

| Deployment Type | Use Case | Persistence | Scalability | Complexity |
|:----------------|:---------|:------------|:------------|:-----------|
| **PyPI (pip/uv)** | Local development, testing | SQLite file (local) | Single node | Low |
| **Docker/Podman** | Single-node production, edge | Volume-mounted SQLite or PostgreSQL | Single node | Low |
| **Docker Compose** | Multi-service staging/test stack | PostgreSQL + Redis | Multi-container | Medium |
| **Kubernetes/Helm** | Production clusters, HA, scalable | External Postgres & Redis | Horizontal scaling (2-10+ pods) | High |

This tiered model allows you to start simple and scale up as needed, leveraging containerization and orchestration tools for robustness and performance.

### Deployment Topology Diagram

```mermaid
graph TB
    subgraph "Development"
        PyPI["PyPI Installation<br/>`pip install mcp-contextforge-gateway`<br/>SQLite: `mcp.db`"]
    end
    
    subgraph "Single Node Production"
        Docker["Docker/Podman Container<br/>Image: `ghcr.io/ibm/mcp-context-forge:latest`<br/>Volume-mounted SQLite/PostgreSQL"]
    end
    
    subgraph "Multi-Service Stack"
        Compose["Docker Compose Stack<br/>`docker-compose.yml`"]
        Gateway["ContextForge Gateway Service<br/>`HTTP_SERVER=gunicorn`"]
        PostgresDB["PostgreSQL Service<br/>Persistent `pgdata` volume"]
        RedisCache["Redis Service<br/>Session + Cache storage"]
        Nginx["Nginx Proxy<br/>Port 8080 Caching Layer"]
        
        Compose --> Gateway
        Compose --> PostgresDB
        Compose --> RedisCache
        Compose --> Nginx
        Nginx --> Gateway
        Gateway --> PostgresDB
        Gateway --> RedisCache
    end
    
    subgraph "Kubernetes Cluster"
        Helm["Helm Chart Deployment<br/>`charts/mcp-stack`"]
        HPA["Horizontal Pod Autoscaler<br/>CPU Target: 90%"]
        Ingress["Ingress Controller<br/>TLS termination"]
        
        Pods["Gateway Pods (2-10+)<br/>`mcpContextForge.image`"]
        ExternalDB["External PostgreSQL<br/>Managed Service"]
        ExternalRedis["External Redis<br/>Managed Service"]
        
        Helm --> HPA
        Helm --> Ingress
        Helm --> Pods
        HPA -. scales .-> Pods
        Ingress --> Pods
        Pods --> ExternalDB
        Pods --> ExternalRedis
    end
```

**Sources:** [README.md:21-30](), [charts/mcp-stack/README.md:1-11](), [docker-compose.yml:64-113](), [charts/mcp-stack/values.yaml:71-85]()

---

## PyPI Installation

The simplest way to deploy ContextForge is by installing it directly in a Python environment via PyPI, ideal for local development or proof-of-concept testing without containerization.

### Quick Start

```bash
pip install mcp-contextforge-gateway
# Optionally include PostgreSQL support
pip install mcp-contextforge-gateway[postgres]
```

**Key Configuration:**

- `DATABASE_URL`: Defaults to `sqlite:///./mcp.db` for local file-based DB storage [mcpgateway/config.py:11-31]()
- `PORT`: Defaults to `4444` [mcpgateway/config.py:11-31]()
- `HOST`: Defaults to `127.0.0.1` [mcpgateway/config.py:11-31]()

This approach uses SQLite by default, suitable for single-user or lightweight usage scenarios.

**Sources:** [README.md:38-44](), [mcpgateway/config.py:11-31]()

---

## Container-Based Deployment

ContextForge provides container images, simplifying deployments on Docker or Podman with consistent dependencies and environment configuration.

### Docker/Podman Quick Start

Run the latest official ContextForge container with environment variables set for network binding and admin account provisioning:

```bash
docker run -d --name mcpgateway \
  -p 4444:4444 \
  -e HOST=0.0.0.0 \
  -e JWT_SECRET_KEY=generate-a-secure-key-here \
  -e PLATFORM_ADMIN_EMAIL=admin@example.com \
  -e PLATFORM_ADMIN_PASSWORD=changeme \
  ghcr.io/ibm/mcp-context-forge:1.0.0-RC-2
```

### Airgapped Deployments

For restricted environments without Internet access, `Containerfile.lite` can be used to build fully self-contained images with frontend assets baked in, including Tailwind CSS and HTMX. Enable airgapped UI mode with `MCPGATEWAY_UI_AIRGAPPED=true`.

**Sources:** [docs/docs/deployment/container.md:7-26](), [Containerfile.lite:1-150]()

---

## Docker Compose Stack

For development, testing, or small-scale staging deployments, the Docker Compose stack orchestrates ContextForge alongside PostgreSQL, Redis, and Nginx.

### Service Stack Architecture

```mermaid
graph LR
    User["User/Client"] --> Nginx["Nginx (Port 8080)<br/>`mcpgateway/nginx-cache`"]
    Nginx --> Gateway["ContextForge Gateway (Port 4444)<br/>`HTTP_SERVER=gunicorn`"]
    Gateway --> DB["PostgreSQL<br/>Image: `postgres:16-alpine`"]
    Gateway --> Cache["Redis<br/>Image: `redis:7-alpine`"]
```

Key points:

- Nginx serves as a caching reverse proxy in front of the gateway.
- PostgreSQL provides persistent relational storage.
- Redis manages sessions and caching for distributed state.
- Compose utilizes health-check dependencies to ensure services come online in a proper sequence, avoiding startup race conditions.

**Sources:** [docker-compose.yml:71-113](), [docs/docs/deployment/compose.md:1-6]()

---

## Kubernetes & Helm Deployment

For production-grade environments requiring high availability, horizontal scaling, and managed infrastructure integration, ContextForge can be deployed using Helm charts.

### Helm Chart Configuration

The `charts/mcp-stack` Helm chart encapsulates the deployment of ContextForge alongside PostgreSQL, Redis, monitoring tools, and optional companion services.

| Configuration Parameter | Default / Notes |
|:------------------------|:--------------------------------------------------------------|
| `mcpContextForge.replicaCount` | 2 (minimum replicas for HA and scaling) |
| `mcpContextForge.hpa.enabled` | true (enables Horizontal Pod Autoscaler) |
| `mcpContextForge.hpa.targetCPUUtilizationPercentage` | 90% (scale out pods when CPU exceeds 90% of requested limit) |
| `mcpContextForge.containerPort` | 4444 (internal container port the gateway listens on) |
| `mcpContextForge.ingress.enabled` | true (enable ingress resource with TLS by default) |

### Health Checks & Probes

- Readiness probe targets `/ready`, ensuring pods only receive traffic once fully ready.
- Liveness probe targets `/health` to restart unhealthy pods.
- Startup probe can optionally delay initial readiness to accommodate heavy initializations like migrations.

This ensures Kubernetes traffic routing is robust and minimizes service disruption.

**Sources:** [charts/mcp-stack/values.yaml:71-145](), [charts/mcp-stack/README.md:1-11]()

---

## Configuration Management

ContextForge uses Pydantic-based settings models for its configuration, supporting environment variables, `.env` files, and built-in validation.

### Configuration Load Priority

1. Environment variables (highest priority)
2. `.env` file values
3. Default values defined in Pydantic models within `mcpgateway/config.py`

This arrangement allows secure and flexible configuration across environments and simplifies deployment scripting.

### Critical Security Settings

Before deploying to production, ensure the following secrets are set securely (do not use defaults):

| Variable | Purpose | Default (Must Change) |
|:---------|:--------------------------------------------|:------------------------------------------|
| `JWT_SECRET_KEY` | Key for signing JWT access tokens | `__REPLACE_ME__run_init-secrets_before_starting` [mcpgateway/config.py:157-204](), [.env.example:49]() |
| `AUTH_ENCRYPTION_SECRET` | Encryption for stored credentials | `__REPLACE_ME__run_init-secrets_before_starting` [mcpgateway/config.py:157-204](), [.env.example:53]() |
| `PLATFORM_ADMIN_PASSWORD` | Initial admin user's password | `__REPLACE_ME__run_init-secrets_before_starting` [mcpgateway/config.py:157-204](), [.env.example:123]() |

Failing to change these poses critical security risks.

**Sources:** [mcpgateway/config.py:157-204](), [docs/docs/manage/configuration.md:7-50](), [.env.example:12-33,49,53,123]()

---

## Database Bootstrap & Migrations

ContextForge automatically bootstraps its database schema and applies migrations at startup.

### Bootstrapping Steps

- The `bootstrap_db.py` script initializes the initial platform admin user along with the database schema.
- Alembic manages migration scripts and schema evolution over releases.
- Migrations run automatically when `DATABASE_URL` is specified, minimizing manual DB admin work.

### Advisory Locking

For deployments with multiple pods (e.g., Kubernetes), advisory locking prevents race conditions by allowing only one pod to execute migrations at a time.

This mechanism guarantees safe, consistent, and atomic schema updates across distributed deployments.

**Sources:** [docs/docs/manage/configuration.md:50-60](), [docker-compose.yml:117-151]()

---

## Performance Tuning & Scaling

To achieve production performance and scalability, several tuning options are available:

- **HTTP Server Choice:**
  - `gunicorn` (Python-based) offers low memory footprint, suitable for constrained environments.
  - `granian` (Rust-based) provides native connection backpressure, higher memory, and improved resilience under load.
- **Worker Configuration:**
  - Set `GUNICORN_WORKERS` to calibrate the number of workers per CPU core for concurrency.
- **Caching:**
  - Use Redis for session storage and completion caching in multi-pod or multi-instance deployments to share state efficiently.
- **Connection Pooling & Resource Limits:**
  - Configure PostgreSQL connection pools and Kubernetes resource requests/limits to prevent node exhaustion.

These parameters can be set via environment variables or Helm values depending on the deployment model.

**Sources:** [docker-compose.yml:138-151](), [charts/mcp-stack/values.yaml:140-145]()

---

# Bridging Natural Language Space to Code Entity Space

Below diagrams illustrate how key deployment components correspond to codebase artifacts, facilitating discoverability and troubleshooting.

### Diagram 1: Deployment Components to Code Entities

```mermaid
graph TD
    NginxProxy["Nginx Proxy (infra/nginx/Dockerfile)"]
    DockerCompose["docker-compose.yml (services: nginx, gateway, postgres, redis)"]
    KubernetesHelm["Helm chart (charts/mcp-stack)"]
    GatewayApp["ContextForge Gateway (mcpgateway/__init__.py)"]
    HTTPServer["HTTP Server (gunicorn.config.py, granian binary)"]
    ConfigModule["Config (mcpgateway/config.py)"]
    MigrationScript["DB Bootstrap & Migrations (scripts/bootstrap_db.py)"]
    AlembicMigrations["Alembic migration files (alembic/versions/*.py)"]

    DockerCompose --> NginxProxy
    DockerCompose --> GatewayApp
    DockerCompose --> PostgresDB["PostgreSQL (official image)"]
    DockerCompose --> RedisCache["Redis (official image)"]
    KubernetesHelm --> GatewayApp
    KubernetesHelm --> HTTPServer
    KubernetesHelm --> PostgresDB
    KubernetesHelm --> RedisCache
    GatewayApp --> ConfigModule
    GatewayApp --> MigrationScript
    MigrationScript --> AlembicMigrations
```
**Sources:** [docker-compose.yml:64-151](), [charts/mcp-stack/values.yaml:71-145](), [mcpgateway/config.py:11-31](), [scripts/bootstrap_db.py:1-40]()

### Diagram 2: Environment Variables and Configuration Sources

```mermaid
graph LR
    EnvVars["Environment Variables"] --> Config["Pydantic Settings Classes\n(mcpgateway/config.py)"]
    DotEnv[".env / .env.* Files"] --> Config
    Config --> Runtime["Runtime Configuration & Validation"]
    Runtime --> Gateway["ContextForge Gateway Service (mcpgateway/__init__.py)"]
```
**Sources:** [mcpgateway/config.py:11-190](), [.env.example:1-50]()

These diagrams contextualize how deployment components assemble and configure the gateway application across various operating environments.

---

For an in-depth dive on each deployment mode, configuration options, and administration best practices, please visit the respective child pages:

- [Configuration Management](#5.1)
- [Local Development Deployment](#5.2)
- [Docker Compose Deployment](#5.3)
- [Kubernetes & Helm Deployment](#5.4)
- [Database Bootstrap & Migrations](#5.5)
- [Performance Tuning & Scaling](#5.6)
- [Production Security Checklist](#5.7)

---

**Sources:**
- [README.md:21-30]()
- [charts/mcp-stack/README.md:1-11]()
- [docker-compose.yml:64-151]()
- [charts/mcp-stack/values.yaml:71-145]()
- [mcpgateway/config.py:11-31,157-204]()
- [docs/docs/manage/configuration.md:7-60]()
- [Containerfile.lite:1-150]()
- [docs/docs/deployment/container.md:7-26]()

---

