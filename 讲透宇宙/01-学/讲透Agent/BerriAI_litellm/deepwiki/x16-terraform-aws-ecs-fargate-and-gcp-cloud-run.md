<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Terraform (AWS ECS/Fargate and GCP Cloud Run) · fetched 2026-11-13 -->

# Terraform (AWS ECS/Fargate and GCP Cloud Run)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cache-go-build/action.yml](.github/actions/cache-go-build/action.yml)
- [.github/actions/restore-rust-bridge/action.yml](.github/actions/restore-rust-bridge/action.yml)
- [.github/scripts/smoke_test_native_wheel.py](.github/scripts/smoke_test_native_wheel.py)
- [.github/scripts/verify_linux_native_wheel.py](.github/scripts/verify_linux_native_wheel.py)
- [.github/workflows/test-linting.yml](.github/workflows/test-linting.yml)
- [.github/workflows/test-merge-smoke.yml](.github/workflows/test-merge-smoke.yml)
- [.github/workflows/test-rust-db.yml](.github/workflows/test-rust-db.yml)
- [.github/workflows/test-rust.yml](.github/workflows/test-rust.yml)
- [.github/workflows/test-terraform-provider.yml](.github/workflows/test-terraform-provider.yml)
- [.github/workflows/test-unit.yml](.github/workflows/test-unit.yml)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



This page documents the Terraform-based deployment approach for LiteLLM's componentized stack on AWS and GCP. It details the Terraform modules for provisioning cloud infrastructure and deploying LiteLLM's componentized layers, including wiring for database, cache, object store, load balancer path routing, secrets management, and database migrations. Additionally, it discusses the Terraform provider located under `litellm/deploy/terraform/provider/` that facilitates resource provisioning. The container entrypoints and their coordination in startup logic like metrics and tracing are also covered.

Sources: [gateway/Dockerfile:1-126](), [backend/Dockerfile:1-104](), [migrations/Dockerfile:1-118](), [docker/component_entrypoint.sh:1-16](), [tests/test_litellm/test_component_entrypoint.py:19-20]()

---

## Overview & Componentized Architecture

LiteLLM is architected as a componentized stack composed of three primary containers/services for deployment:

- **Gateway**: The data-plane service built with FastAPI. Handles LLM request routing, streaming, spend logging, and rate limiting.
- **Backend**: The management plane backend allowing administrative APIs—manages keys, teams, budgets, policy controls, and UI serving.
- **UI**: A static React-based dashboard served as a standalone container or service providing visualization and management UI.

This separation enables independent scaling, allows fine-grained security scopes per component, and suits cloud container platforms (like AWS ECS/Fargate and GCP Cloud Run).

### Component Entrypoints and Initialization Logic

All containers share the same shell entrypoint script `docker/component_entrypoint.sh` which:

- Sets `PROMETHEUS_MULTIPROC_DIR` environment variable pointing to a writable temp directory for Prometheus multi-worker metrics aggregation. It cleans any stale files in that directory on startup.
- Enables Datadog tracing if `USE_DDTRACE` is set, allowing optional observability integration.
- Executes the corresponding Python entrypoint depending on component:
  - **Gateway**: runs the `gateway.launch` module launching the FastAPI Gateway.
  - **Backend**: runs the `backend.main:app` FastAPI app serving admin/management APIs.
  - **Migrations**: runs `migrations/run.py` to apply Prisma schema migrations.

By reusing a shared entrypoint script, environment setup and observability configuration is consistent across deployments.

Sources: [docker/component_entrypoint.sh:1-16](), [gateway/Dockerfile:125-126](), [backend/Dockerfile:103-104](), [migrations/Dockerfile:9-16]()

---

## AWS Deployment (ECS/Fargate)

The AWS Terraform module provisions LiteLLM infrastructure optimized for AWS ECS using Fargate compute, Application Load Balancer (ALB), RDS PostgreSQL, and ElastiCache Redis.

### Infrastructure and Services Mapping

| Component           | AWS Service                  | Description                                                                   |
|---------------------|-----------------------------|-------------------------------------------------------------------------------|
| Gateway Compute     | ECS Fargate                 | Runs Gateway container, launched from `gateway/Dockerfile`                   |
| Backend Compute     | ECS Fargate                 | Runs Backend container, launched from `backend/Dockerfile`                   |
| Database            | RDS PostgreSQL             | Central relational DB for keys, spend logs, teams, and config data           |
| Cache               | ElastiCache Redis          | Redis cluster for rate limiting, caching, and distributed locks              |
| Load Balancer       | ALB (Application Load Balancer) | Routes HTTP requests based on path prefixes to Gateway or Backend/UI    |
| Secrets Management  | AWS Secrets Manager        | Secure storage of `DATABASE_URL`, `LITELLM_MASTER_KEY`, and provider credentials |

The ALB uses path-based routing rules to direct traffic:

- Requests under `/v1/chat/completions` and related LLM endpoints route to the Gateway ECS service on port 4000.
- Administrative and UI paths (`/key/`, `/admin/`, `/ui/`) route to the Backend ECS service on port 4001.

### AWS Request Flow to Code Entities

```mermaid
graph TD
    User["User Request"]
    ALB["AWS Application Load Balancer (ALB)"]
    Gateway["ECS Service: Gateway (port 4000)"]
    Backend["ECS Service: Backend/UI (port 4001)"]
    Redis["ElastiCache Redis"]
    DB["RDS PostgreSQL"]
    Entrypoint["docker/component_entrypoint.sh"]
    GatewayModule["gateway.launch"]
    BackendModule["backend.main:app"]

    User --> ALB
    ALB -- "/v1/chat/completions" --> Gateway
    ALB -- "/key/, /admin/, /ui/" --> Backend
    Gateway --> Entrypoint
    Backend --> Entrypoint
    Entrypoint -- "Executes" --> GatewayModule
    Entrypoint -- "Executes" --> BackendModule
    GatewayModule --> Redis
    GatewayModule --> DB
    BackendModule --> DB

    subgraph "AWS VPC Resources"
        Gateway
        Backend
        Redis
        DB
    end
```

### Implementation Highlights

- ECS task definitions specify containers built using respective Dockerfiles (`gateway/Dockerfile`, `backend/Dockerfile`, `migrations/Dockerfile`).
- Containers receive environment variables for `DATABASE_URL`, `LITELLM_MASTER_KEY`, and provider API keys, sourced securely via AWS Secrets Manager and injected into ECS task definitions.
- IAM policies restrict which ECS tasks can access which secrets and AWS resources.
- ALB defines listener rules with path pattern matching for routing traffic to the correct service.

Sources: [gateway/Dockerfile:123-126](), [backend/Dockerfile:101-104](), [migrations/Dockerfile:80-82](), [tests/test_litellm/test_component_entrypoint.py:19-20]()

---

## GCP Deployment (Cloud Run)

The GCP Terraform module provisions LiteLLM as Cloud Run services for Gateway and Backend, backed by Cloud SQL (PostgreSQL) and Memorystore (Redis) for caching.

### Deployment Architecture

- **Cloud Run Services**: Gateway and Backend services run containers built from the same Dockerfiles as AWS (`gateway/Dockerfile`, `backend/Dockerfile`), invoked through the shared component entrypoint script.
- **Cloud SQL**: Managed PostgreSQL instance accessed via private IP for database persistence, with authentication handled by service accounts to avoid embedding credentials in containers.
- **Memorystore Redis**: Distributed Redis cache used for rate limiting and caching, accessible via VPC connector with proper IAM permissions.
- **Secret Manager**: Stores critical secrets like `DATABASE_URL`, `LITELLM_MASTER_KEY`, and provider credentials, injected into Cloud Run container environment variables.
- **Routing**: HTTP traffic is routed based on HTTP paths via Cloud Run routing and/or GCP HTTP(S) Load Balancer to gateway or backend services.

### GCP Components and Code Entity Map

```mermaid
graph TB
    subgraph "GCP Infrastructure (Terraform Provisioned)"
        CloudSecrets["Secret Manager"]
        CloudSQL["Cloud SQL PostgreSQL"]
        Memorystore["Memorystore Redis"]
        CloudRunGW["Cloud Run Gateway Service"]
        CloudRunBackend["Cloud Run Backend Service"]
    end

    subgraph "LiteLLM Code Entities"
        EntrypointScript["docker/component_entrypoint.sh"]
        GatewayModule["gateway.launch"]
        BackendModule["backend.main:app"]
        MigrationRunner["migrations/run.py"]
    end

    CloudSecrets -- "Injects env vars" --> EntrypointScript
    EntrypointScript -- "Executes Gateway" --> GatewayModule
    EntrypointScript -- "Executes Backend" --> BackendModule
    CloudSQL -- "Receives migrations via" --> MigrationRunner
    CloudRunGW --> EntrypointScript
    CloudRunBackend --> EntrypointScript
```

Sources: [gateway/Dockerfile:125](), [backend/Dockerfile:103](), [migrations/Dockerfile:118](), [tests/test_litellm/test_component_entrypoint.py:19-20]()

---

## Database Migrations and Entrypoint Execution

LiteLLM uses Prisma to manage the database schema for PostgreSQL. Applying migrations is decoupled from main services and run as a separate containerized job orchestrated by Terraform.

### Migration Job Behavior

- The migrations container built from `migrations/Dockerfile` runs `python3 /app/run.py` which calls `prisma migrate deploy` to apply all pending migrations.
- Prisma runs in offline mode (`PRISMA_OFFLINE_MODE=true`) using baked engine binaries baked-in in `/opt/prisma`, avoiding network downloads and ensuring environment stability.
- On successful migration, the container exits cleanly; Terraform then continues to deploy Gateway and Backend services.

### Entrypoint Script Details

- `docker/component_entrypoint.sh` initializes common environment variables, especially setting up `PROMETHEUS_MULTIPROC_DIR` for Prometheus metrics aggregation with multi-worker FastAPI.
- Optionally enables Datadog tracing if `USE_DDTRACE` is configured.
- Dispatches execution to Python app entrypoints depending on the component role.

### Migration Execution Flow

```mermaid
sequenceDiagram
    participant TF as "Terraform Controller"
    participant Migrator as "Migration Job Container"
    participant DB as "PostgreSQL Database"
    participant Gateway as "ECS/Cloud Run Gateway Service"

    TF->>Migrator: "Start migration job/container"
    Migrator->>DB: "Run prisma migrate deploy"
    DB-->>Migrator: "Migration success acknowledgement"
    Migrator-->>TF: "Exit code 0 (success)"
    TF->>Gateway: "Proceed with Gateway and Backend deployment"
    Gateway->>Gateway: "Run component_entrypoint.sh"
    Gateway->>DB: "Connect for queries, keys, spend logging"
```

Sources: [migrations/Dockerfile:9-16](), [migrations/Dockerfile:107-118](), [docker/component_entrypoint.sh:1-16](), [gateway/Dockerfile:125]()

---

## Secrets Management and Environment Wiring

Terraform modules standardize injecting secrets and other environment variables needed at runtime for all LiteLLM components:

| Environment Variable   | Description                                        | Source                       |
|-----------------------|--------------------------------------------------|------------------------------|
| `DATABASE_URL`         | PostgreSQL connection string with credentials    | AWS Secrets Manager / GCP SM |
| `LITELLM_MASTER_KEY`   | Master secret key for backend admin/UI auth      | AWS Secrets Manager / GCP SM |
| `PROMETHEUS_MULTIPROC_DIR` | Directory path for Prometheus multi-worker metrics | Set by entrypoint script      |
| `PRISMA_OFFLINE_MODE`  | Enforces Prisma uses offline baked binaries      | Set in migrations container  |
| Provider credentials   | API keys/secrets for external LLM providers      | AWS Secrets Manager / GCP SM |

### Secrets and Component Interaction Diagram

```mermaid
graph LR
    subgraph "Cloud Infrastructure"
        SecretsMgr["Secrets Manager"]
        PostgresDB["PostgreSQL DB"]
        RedisCache["Redis Cache"]
        ALBOrIngress["ALB or Ingress"]
    end

    subgraph "LiteLLM Components"
        Entrypoint["docker/component_entrypoint.sh"]
        MigrationScript["migrations/run.py"]
        Gateway["gateway.launch"]
        Backend["backend.main:app"]
    end

    SecretsMgr -- "Injects env vars" --> Entrypoint
    PostgresDB -- "Target DB for migrations" --> MigrationScript
    Entrypoint -- "Launches apps" --> Gateway
    Entrypoint -- "Launches apps" --> Backend
    Gateway -- "Uses Redis for rate limiting/caching" --> RedisCache
    ALBOrIngress -- "Routes HTTP requests" --> Gateway
    ALBOrIngress -- "Routes HTTP requests" --> Backend
```

Sources: [docker/component_entrypoint.sh:1-16](), [migrations/Dockerfile:9-118](), [gateway/Dockerfile:125](), [backend/Dockerfile:103]()

---

## Terraform Provider Under `litellm/deploy/terraform/provider/`

LiteLLM includes a reusable Terraform provider found under `litellm/deploy/terraform/provider/`. This provider abstracts various provisioning tasks specific to LiteLLM such as:

- Creating secrets and synchronizing credentials with AWS Secrets Manager or GCP Secret Manager.
- Managing database connection lifecycle configuration.
- Automating encryption and versioning policies on cloud resources.

The provider complements the Terraform modules by encapsulating custom resource provisioning logic and validations, facilitating consistent infrastructure setup across cloud providers. Testing and validation of the Go-based provider are automated via CI workflows like `.github/workflows/test-terraform-provider.yml`.

Sources: [.github/workflows/test-terraform-provider.yml:1-35]()

---

# Summary

- LiteLLM deployment uses Terraform modules to provision infrastructure on AWS ECS/Fargate and GCP Cloud Run, tightly coupled with componentized architecture for Gateway (data-plane), Backend (management plane), and UI.
- The deployment wiring integrates PostgreSQL, Redis in managed forms, and Secret Manager offerings from each cloud.
- Load balancer path routing forwards requests properly by prefix.
- Secrets management is fully automated and securely injected as environment variables via Terraform.
- Database migrations are run as separate container jobs to apply Prisma schema changes before main services start.
- The shared container entrypoint script ensures consistent initialized environments, metrics directory setup for Prometheus multi-worker collection, and optional Datadog tracing enablement.
- The Terraform provider under `litellm/deploy/terraform/provider/` aids in specialized resource provisioning for LiteLLM infrastructure.

Sources: [gateway/Dockerfile:1-126](), [backend/Dockerfile:1-104](), [migrations/Dockerfile:1-118](), [docker/component_entrypoint.sh:1-16](), [tests/test_litellm/test_component_entrypoint.py:19-20](), [.github/workflows/test-terraform-provider.yml:1-35]()

---

