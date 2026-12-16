<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 9 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)
- [scripts/install.sh](scripts/install.sh)

</details>



This page provides an overview of OneCLI's deployment architecture and available deployment topologies for self-hosted and cloud installations. OneCLI uses a distributed architecture supporting standard team self-hosting, enterprise environments, and fully managed cloud platforms [docker/docker-compose.yml:3-10]().

For detailed instructions on deploying the Docker compose stack, service configurations, container hardening, and sandbox reaping, see [Docker Deployment](#9.1). For production-specific best practices, including external databases, origin and CORS configuration, egress IPs, scaling, and monitoring, see [Production Considerations](#9.2). For initial setup paths and environment variable validation, see [Getting Started](#2) and [Environment Configuration](#2.3).

---

## Deployment Modes & Editions

OneCLI supports multiple operational modes determined by environment variables like `ENTERPRISE_ENABLED` [docker/docker-compose.yml:84-90](). The system adapts its authentication providers, authorization layers, and scalability features based on the deployment tier.

**Deployment Topology & Entity Mapping**

```mermaid
graph TB
    subgraph "CloudDeployment[Cloud / Enterprise - apps/api-server/src/app.ts]"
        C_API["onecli-api:10256"]
        C_Web["onecli-web:10254"]
        C_Proxy["onecli-gateway:10255"]
        C_DB[("External_PostgreSQL")]
        C_Auth["Cognito_/_SSO_Provider"]
        
        C_Web --> C_DB
        C_API --> C_DB
        C_API --> C_Auth
        C_Proxy --> C_API
    end
    
    subgraph "SelfHosted[Standard Docker Compose - docker/docker-compose.yml]"
        S_Web["web:10254"]
        S_API["api:10256"]
        S_Proxy["gateway:10255"]
        S_DB[("postgres:18-alpine")]
        S_Migrate["onecli-migrations"]
        
        S_Migrate --> S_DB
        S_API --> S_DB
        S_Web --> S_API
        S_Proxy --> S_API
    end
```
Sources: [docker/docker-compose.yml:11-133](), [apps/api-server/src/app.ts:30-37]()

- **Standard OSS**: Self-hosted stack using PostgreSQL (`postgres:18-alpine`) and local state encryption via `SECRET_ENCRYPTION_KEY` [docker/docker-compose.yml:15-20]().
- **Enterprise**: Unlocks advanced security, SSO, SCIM provisioning, and multi-node capabilities via `ENTERPRISE_ENABLED=true` [docker/docker-compose.yml:84-90]().
- **Cloud**: Managed platform utilizing external RDS and cloud-native identity providers like AWS Cognito [apps/api-server/src/app.ts:30-37]().

---

## Service Architecture & Topologies

OneCLI v2+ uses a split-service architecture separating the Next.js dashboard (`web`), the Hono control plane (`api`), the Rust credential-injection proxy (`gateway`), and optional agent execution daemons [docker/docker-compose.yml:62-143]().

**Service Communication & Control Plane Flow**

```mermaid
graph LR
    subgraph "ClientSpace[Client / Agent Container]"
        Agent["AI_Agent_Container"]
    end

    subgraph "OneCLIStack[docker/docker-compose.yml]"
        Web["onecli-web:10254"]
        API["onecli-api:10256"]
        Gateway["onecli-gateway:10255"]
        Terminator["ssh-terminator:10257"]
    end

    Agent -->|"Proxy Request"| Gateway
    Gateway -->|"Credential Fetch"| API
    Web -->|"Management Actions"| API
    Agent -->|"Shell Session"| Terminator
```
Sources: [docker/docker-compose.yml:62-143](), [packages/api/src/lib/public-origins.ts:1-15]()

### Networking & Origin Derivation
The deployment derives all internal and external service URLs from the canonical `ONECLI_EXTERNAL_URL` configuration using `resolvePublicOrigins` [packages/api/src/lib/public-origins.ts:1-15](). It supports two distinct networking modes:
- **Ports Mode (`http`)**: Services operate on distinct ports on the same host [packages/api/src/lib/public-origins.ts:5-10]().
- **Proxy Mode (`https`)**: A reverse proxy consolidates traffic under a single origin, routing `/v1`, `/auth`, and `/gw` paths to backend services [packages/api/src/lib/public-origins.ts:5-10]().

For detailed configuration of origins, CORS policies, and proxy routing, see [Production Considerations](#9.2).

---

## Database Initialization & Migrations

Database schema management is decoupled from the main API process using a dedicated one-shot container [docker/docker-compose.yml:40-59](). 

The migration lifecycle ensures atomic schema upgrades:
1. The `postgres` service starts and completes its health check [docker/docker-compose.yml:25-30]().
2. The `migrations` container executes pending Prisma migrations and exits [docker/docker-compose.yml:40-43]().
3. The `api` service boots only after the migrations container completes successfully [docker/docker-compose.yml:76-77]().
4. The dashboard (`web`) and MITM proxy (`gateway`) wait for the API service to report healthy [docker/docker-compose.yml:62-133]().

Sources: [docker/docker-compose.yml:25-133]()

---

## Installation & Upgrading

Installs are managed via automated wrapper scripts or raw compose files [scripts/install.sh:45-57](), [docs/self-hosting.md:8-37]().

- **Scripted Install**: The curl-to-sh installer handles prerequisite checks, directory creation under `~/.onecli`, secret generation, and stack bootstrapping [scripts/install.sh:49-57]().
- **Upgrades**: Re-running the installation script or wizard updates all container images and refreshes running agent sandboxes [scripts/install.sh:37-43](), [docs/self-hosting.md:38-59]().

For step-by-step instructions on service stacks, compose files, and container hardening, see [Docker Deployment](#9.1).

---

## Hosted Agent & Production Overview

When deploying agent runners or production environments, additional infrastructure components come into play [scripts/install.sh:32-35](). 

- **Hosted Agent Infrastructure**: Enables secure execution of AI agent sandboxes via the `runner`, `sandbox-supervisor`, and `ssh-terminator` services [docker/docker-compose.yml:143](). For details, see [Hosted Agent Infrastructure](#11).
- **Production Hardening**: Requires externalizing database storage, configuring strict CORS rules via `trustedBrowserOrigin`, and managing resource limits [packages/api/src/lib/public-origins.ts:1-15](), [packages/api/src/lib/cors-contract.test.ts:1-67](). For complete guidelines, see [Production Considerations](#9.2).

---

