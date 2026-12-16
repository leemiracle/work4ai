<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Kubernetes and Helm · fetched 2026-11-13 -->

# Kubernetes and Helm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the official Helm chart structure and values for deploying LiteLLM on Kubernetes. The chart supports the componentized architecture—splitting the proxy into a high-throughput data-plane gateway and a management-plane backend—alongside database migrations `Job` objects, secrets, service accounts, and ingress path routing.

## Chart Structure and Componentized Architecture

The LiteLLM Helm chart orchestrates a componentized deployment stack. Instead of running a monolithic server, the architecture decouples the data-plane (`gateway`) from the control/management-plane (`backend`), complemented by a dedicated database migration `Job` and static UI assets.

### Component Mapping

**Diagram: Componentized Kubernetes Stack Mapping**
```mermaid
graph TD
    subgraph "Helm_Templates"
        GW["helm/litellm-helm/templates/gateway-deployment.yaml"]
        BE["helm/litellm-helm/templates/backend-deployment.yaml"]
        MJ["helm/litellm-helm/templates/migrations-job.yaml"]
        ING["helm/litellm-helm/templates/ingress.yaml"]
    end

    subgraph "Kubernetes_Runtime_Objects"
        KGW["Deployment: litellm-gateway\nPort: 4000"]
        KBE["Deployment: litellm-backend\nPort: 4001"]
        KMJ["Job: litellm-migrations"]
        KING["Ingress: litellm-ingress"]
    end

    GW -->|"Renders"| KGW
    BE -->|"Renders"| KBE
    MJ -->|"Renders"| KMJ
    ING -->|"Renders"| KING

    KING -->|"'/v1/*'"| KGW
    KING -->|"'/team/*', '/user/*'"| KBE
    KMJ -->|"Executes"| DB["PostgreSQL DB"]
    KGW -->|"Reads Metadata"| DB
    KBE -->|"Writes State"| DB
```
*Sources: [helm/litellm-helm/templates/migrations-job.yaml:1-143](), [helm/litellm-helm/values.yaml:5-131]()*

This layout reflects the division of responsibilities, allowing database schema updates via `migrations-job.yaml` to run independently from the long-running gateway and backend services defined in `values.yaml`.

Sources: [helm/litellm-helm/templates/migrations-job.yaml:1-143](), [helm/litellm-helm/values.yaml:5-131]()

## Database Migrations Job

LiteLLM utilizes Prisma ORM for managing the database schema. Migrations are executed via a dedicated Kubernetes `Job` to segregate responsibilities and prevent schema alterations from disrupting active proxy runtime paths.

### Implementation Details

- **Migration Image**: The migration container is built using `migrations/Dockerfile`, which bundles the `prisma` CLI and query engines while omitting heavy telemetry runtimes [migrations/Dockerfile:9-29]().
- **Offline Mode**: Environment variables such as `PRISMA_OFFLINE_MODE=true` and `PRISMA_CLI_QUERY_ENGINE_TYPE=binary` instruct the Prisma client to resolve pre-baked binaries at `/opt/prisma/binaries` without triggering remote downloads [migrations/Dockerfile:80-106]().
- **Entrypoint Script**: The job invokes `python3 litellm/proxy/prisma_migration.py` to drive schema applications [helm/litellm-helm/templates/migrations-job.yaml:62-66]().
- **Configuration Flags**: Variables like `DISABLE_SCHEMA_UPDATE=false` and connection strings are injected via Kubernetes Secrets or ConfigMaps [helm/litellm-helm/templates/migrations-job.yaml:70-110]().

Sources: [helm/litellm-helm/templates/migrations-job.yaml:1-143](), [litellm-proxy-extras/litellm_proxy_extras/utils.py:1496-1510](), [litellm-proxy-extras/tests/test_setup_database_fail_fast.py:33-57]()

## Secrets and Service Accounts

Kubernetes Secrets and Service Accounts establish credential isolation and cloud IAM integration across the componentized deployment.

### Master Key and Credentials

- The master key (`LITELLM_MASTER_KEY`) and provider tokens (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) are managed via Kubernetes Secrets and exposed through `environmentSecrets` [helm/litellm-helm/values.yaml:85-97,150-156]().
- Containers adhere to non-root security boundaries via Wolfi-based minimal images where the `/app` directory is owned by a restricted UID [docker/Dockerfile.non_root:73-74,164-169]().

### Database Authentication and Token Management

- The `PrismaWrapper` manages database interactions, supporting ephemeral IAM tokens for AWS RDS and Azure PostgreSQL [litellm/proxy/db/prisma_client.py:154-190]().
- `DatabaseURLSettings` parses environmental inputs to synthesize `DATABASE_URL` strings with proper SSL configurations and token injection properties [litellm/proxy/db/db_url_settings.py:10-37]().

Sources: [helm/litellm-helm/values.yaml:35-44,85-97,150-156](), [docker/Dockerfile.non_root:73-74,164-169](), [gateway/Dockerfile:61-66](), [litellm/proxy/db/prisma_client.py:154-190](), [litellm/proxy/db/db_url_settings.py:10-37]()

## Ingress Path Routing and Endpoints

The componentized architecture routes HTTP requests based on URL prefixes to the appropriate target deployment.

| Ingress Path Pattern | Target Service | Port | Purpose |
| --- | --- | --- | --- |
| `/v1/chat/completions`, `/v1/embeddings` | `litellm-gateway` | 4000 | High-throughput data-plane inference |
| `/team/*`, `/user/*`, `/key/*`, `/ui/*` | `litellm-backend` | 4001 | Management plane, tenancies, and Admin UI |
| `/health/liveliness`, `/health/readiness` | `litellm-gateway` or `litellm-backend` | 4000 / 4001 | Liveness and readiness probe endpoints |

### Routing Implementation Flow

**Diagram: Ingress Routing and Gateway/Backend Separation**
```mermaid
graph LR
    Client["API Client / Admin UI"] -->|"HTTP Request"| Ingress["Ingress: litellm-ingress"]
    
    Ingress -->|"'/v1/*'"| GW["litellm-gateway Service\nPort: 4000"]
    Ingress -->|"'/team/*', '/user/*'"| BE["litellm-backend Service\nPort: 4001"]
    
    GW -->|"Inference"| LLM["External LLM Providers"]
    BE -->|"Transactions"| DB["PostgreSQL DB"]
```
*Sources: [helm/litellm-helm/values.yaml:131-147](), [gateway/Dockerfile:123-126](), [backend/Dockerfile:101-104]*

Sources: [helm/litellm-helm/values.yaml:131-147](), [gateway/Dockerfile:123-126](), [backend/Dockerfile:101-104]()

## Caching and Persistence Dependencies

Production deployments bind the Helm chart components to external backends:
- **PostgreSQL Database**: Stores operational state, virtual keys, and spend logs. Transient failures are managed by `PrismaDBExceptionHandler`, which handles error propagation and supports fail-open policies via `allow_requests_on_db_unavailable` [litellm/proxy/db/exception_handler.py:76-90]().
- **Redis**: Coordinates distributed rate limiting, global state caches, and semantic caching.

Sources: [helm/litellm-helm/values.yaml:200-210](), [litellm/proxy/db/exception_handler.py:76-90]()

---

