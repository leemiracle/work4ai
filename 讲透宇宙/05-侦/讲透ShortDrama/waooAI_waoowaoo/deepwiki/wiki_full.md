# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_en.md
- README_zh.md
- docs/architecture/README.md
- docs/architecture/modules.json

</details>



**waoowaoo** is an AI-agent-driven creative production platform designed for images and videos. It provides an AI creative workspace where users can develop ideas with an Assistant, upload references, and organize and refine their work on a canvas [README.md:7](). The platform leverages a modern tech stack including Next.js 15/React 19, Prisma/MySQL, Temporal for durable execution, an isolated Codex creative runtime, and a multi-provider AI gateway.

This overview introduces the high-level architecture and key components of waoowaoo, outlining how different parts of the system interact to deliver its creative production capabilities. It also explains the architecture-contract documentation model found in `docs/architecture` and links to more detailed child pages for each major section.

### Core Purpose: AI-Agent-Driven Creative Production
The platform's primary value proposition is to facilitate creative workflows with AI assistance:
1.  **Assistant Collaboration**: Work with a right-hand Assistant to develop briefs and create assets within ongoing projects [README.md:22]().
2.  **Canvas Organization**: Upload reference material, organize files, and inspect generated images and videos on an interactive canvas [README.md:23]().
3.  **Model-Aware Generation**: Generate content with parameters like aspect ratios, durations, resolutions, and reference roles, tailored to the selected AI model [README.md:24]().
4.  **Iterative Refinement**: Refine existing results into new versions while preserving the original content [README.md:27]().

Sources: [README.md:7, 22-27]()

---

### Tech Stack

waoowaoo leverages a modern, type-safe stack designed for high concurrency and media processing:

| Layer | Technology |
| :--- | :--- |
| **Framework** | Next.js 16 + React 19 [README.md:80]() |
| **Database** | MySQL + Prisma ORM [README.md:81]() |
| **Durable Execution** | Temporal [README.md:82]() |
| **Transport & Cache** | Redis [README.md:83]() |
| **Media Storage** | Private MinIO (S3) [README.md:84]() |
| **Styling** | Tailwind CSS v4 [README.md:85]() |
| **Auth** | NextAuth.js [README.md:86]() |

Sources: [README.md:80-86]()

---

### High-Level Architecture

The waoowaoo platform is structured around several key components that work in concert to provide its functionality. The frontend, powered by Next.js, interacts with a backend that orchestrates AI tasks, manages data persistence, and handles durable execution.

**System Entity Mapping: Natural Language to Code Entities**
This diagram illustrates the primary components and their interactions, bridging the conceptual system roles to their corresponding code entities.

```mermaid
graph TD
    User["User (Browser)"] -- "Interacts via" --> NextjsApp["Next.js App (src/app)"]
    NextjsApp -- "API Calls" --> ApiRoutes["API Routes (src/app/api)"]
    ApiRoutes -- "Orchestrates Operations" --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer -- "Dispatches Durable Tasks" --> TemporalWorkflow["Temporal Workflows (src/lib/temporal/workflows)"]
    TemporalWorkflow -- "Executes Activities" --> TemporalActivities["Temporal Activities (src/lib/temporal/activities)"]
    TemporalActivities -- "Interacts with" --> AiGateway["AI Provider Gateway (src/lib/ai-exec)"]
    TemporalActivities -- "Manages Data" --> PrismaORM["Prisma ORM (prisma)"]
    PrismaORM -- "Persists to" --> MySQL["MySQL Database"]
    AiGateway -- "Calls External" --> AiProviders["AI Providers (OpenRouter, Fal, etc.)"]
    TemporalActivities -- "Manages Creative Runtime" --> CodexRuntime["Codex Creative Runtime (src/lib/codex-runtime)"]
    CodexRuntime -- "Executes Agent Code" --> DockerContainer["Isolated Docker Container"]
    TemporalActivities -- "Stores Media" --> MinIO["MinIO (S3-compatible Storage)"]

    subgraph "Core Backend Services"
        OperationsLayer
        TemporalWorkflow
        TemporalActivities
        AiGateway
        CodexRuntime
        PrismaORM
    end
```
Sources: [src/app](), [src/app/api](), [src/lib/operations](), [src/lib/temporal/workflows](), [src/lib/temporal/activities](), [src/lib/ai-exec](), [prisma](), [src/lib/ai-providers](), [src/lib/codex-runtime](), [src/lib/storage]()

---

### AI Agent & Durable Execution Flow

This diagram details the flow from a user request through the AI agent and durable execution system, highlighting key code modules.

```mermaid
graph TD
    UserRequest["User Action (e.g., 'Generate Image')"] --> FrontendUI["Frontend UI (src/features/project-workspace)"]
    FrontendUI -- "Calls API: /api/projects/[projectId]/assistant" --> AssistantApi["Assistant API (src/app/api/projects/[projectId]/assistant)"]
    AssistantApi -- "Initiates Agent Turn" --> ProjectAgent["ProjectAgent (src/lib/project-agent)"]
    ProjectAgent -- "Executes Agent Logic" --> AssistantRuntime["AssistantRuntime (src/lib/assistant-runtime)"]
    AssistantRuntime -- "Invokes Creative Skills" --> CreativeSkills["Creative Skills (src/lib/creative-skills)"]
    CreativeSkills -- "Defines Operations" --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer -- "Dispatches Durable Operation" --> DurableDispatch["durableDispatch (src/lib/operations/durable-dispatch.ts)"]
    DurableDispatch -- "Starts Temporal Workflow: taskWorkflow" --> TemporalTaskWorkflow["Temporal taskWorkflow (src/lib/temporal/workflows/task.ts)"]
    TemporalTaskWorkflow -- "Executes Activity: executeTaskActivity" --> TaskExecutionActivity["executeTaskActivity (src/lib/temporal/activities/task.ts)"]
    TaskExecutionActivity -- "Handles Task Type" --> TaskHandlers["Task Handlers (src/lib/task/execution/handlers)"]
    TaskHandlers -- "Interacts with AI Providers" --> AiProviderGateway["AI Provider Gateway (src/lib/ai-exec)"]
    AiProviderGateway -- "Calls External Models" --> ExternalAIModels["External AI Models"]
    TaskHandlers -- "Manages Workspace Resources" --> WorkspaceResource["WorkspaceResource (src/lib/workspace-resource)"]
    WorkspaceResource -- "Persists Data" --> PrismaDB["Prisma/MySQL"]
    TaskExecutionActivity -- "Updates Task Status" --> PrismaDB
    TemporalTaskWorkflow -- "Signals Completion" --> AssistantRuntime
    AssistantRuntime -- "Streams Events via SSE" --> FrontendUI
```
Sources: [src/features/project-workspace](), [src/app/api/projects/[projectId]/assistant](), [src/lib/project-agent](), [src/lib/assistant-runtime](), [src/lib/creative-skills](), [src/lib/operations](), [src/lib/operations/durable-dispatch.ts](), [src/lib/temporal/workflows/task.ts](), [src/lib/temporal/activities/task.ts](), [src/lib/task/execution/handlers](), [src/lib/ai-exec](), [src/lib/workspace-resource](), [prisma/schema.prisma](), [src/lib/sse]()

---

### Architecture-Contract Documentation Model

The `docs/architecture` directory contains a set of enforceable architecture contracts. These documents define the "why" and "invariants" of critical system components, focusing on constraints where violations could lead to financial loss, data corruption, or privilege escalation [docs/architecture/README.md:3-4]().

This model emphasizes:
*   **Immutability**: Contracts describe aspects that should not change regardless of implementation details [docs/architecture/README.md:3]().
*   **Enforceability**: Many contracts are backed by check scripts (e.g., `check:pricing-catalog`, `check:capability-catalog`) that can be run via `npm run architecture:impact` [docs/architecture/README.md:10-11, 59-61]().
*   **Authority Hierarchy**: Module documents define the "why," shared types/registries define the machine-executable "what," and runtime verification confirms user results [docs/architecture/README.md:38-42]().

For details on specific architectural modules and their contracts, refer to the `docs/architecture/modules.json` file, which maps module IDs to their documentation and relevant source paths [docs/architecture/modules.json:1-369]().

Sources: [docs/architecture/README.md:3-4, 10-11, 38-42, 59-61](), [docs/architecture/modules.json:1-369]()

---

### Licensing

The project is licensed under **Elastic License 2.0** [LICENSE:1](). This license permits personal use, internal business use, modification, and redistribution, subject to its terms. Providing third parties with hosted or managed access to a substantial set of the software’s features requires separate permission [README.md:108-111]().

Sources: [LICENSE:1](), [README.md:108-111]()

---

### Child Sections

For detailed technical documentation, please refer to the following sections:

*   **[Getting Started & Deployment](#1.1)**: Covers local setup, self-hosted deployment, environment variables, Docker configurations, Caddy HTTPS reverse proxy, Node version pinning, and Prisma schema management.
*   **[Project Structure & Key Conventions](#1.2)**: Details the directory layout, locale-aware routing, linting configurations, and the authority hierarchy described in `docs/architecture/README.md`.
*   **[Editions, Product Shell & Localization](#1.3)**: Explains the self-hosted vs. cloud (ee) editions, product shell components, NextAuth identity, top-level navigation, and internationalization catalogs.

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .nvmrc
- Dockerfile
- caddyfile
- docker-compose.dev.yml
- docker-compose.self-hosted.dev.yml
- docker-compose.self-hosted.yml
- docker-compose.yml
- docker-entrypoint.sh
- docker/caddy/Caddyfile
- docker/development/entrypoint.sh
- docs/INSTALL.md

</details>



This page provides technical instructions for setting up the **waoowaoo** development environment and deploying the system using Docker. The architecture relies on a multi-process model involving a Next.js web server, Temporal workers, and several infrastructure services (MySQL, Redis, MinIO, Temporal Server).

## Environment Configuration

The application uses environment variables to manage database connections, storage providers, and AI model configurations. A template is provided in `.env.example`.

### Key Environment Variables

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `COMPOSE_FILE` | Specifies Docker Compose files to use. | `docker-compose.yml:docker-compose.self-hosted.yml` |
| `APP_IMAGE` | Docker image for the main application. | `ghcr.io/waooai/waoowaoo@sha256:000...` |
| `DATABASE_URL` | Connection string for the application's MySQL database. | `mysql://waoowaoo:password@localhost:13306/waoowaoo` |
| `COMPOSE_DATABASE_URL` | Internal Docker Compose connection string for MySQL. | `mysql://waoowaoo:password@mysql:3306/waoowaoo` |
| `SELF_HOSTED_HOST` | Hostname for self-hosted deployment. | `localhost` |
| `SELF_HOSTED_HTTPS_PORT` | HTTPS port for self-hosted deployment. | `1443` |
| `MINIO_BUCKET` | S3 bucket name for MinIO. | `waoowaoo` |
| `NEXTAUTH_URL` | Public URL for NextAuth authentication callbacks. | `http://localhost:3001` (dev) |
| `INTERNAL_APP_URL` | Internal URL for server-to-server API calls. | `http://127.0.0.1:3000` (Docker) |
| `CODEX_RUNTIME_DRIVER` | Driver for the Codex creative runtime. | `docker` |
| `CODEX_RUNTIME_HOST_ROOT` | Durable host path for Codex runtime data. | `/tmp/wao-codex-runtime` |
| `CODEX_RUNTIME_IMAGE` | Docker image for the Codex runtime. | `ghcr.io/waooai/waoowaoo-codex-runtime@sha256:000...` |
| `DOCKER_SOCKET_PATH` | Path to the Docker socket. | `/var/run/docker.sock` |
| `REDIS_HOST` | Host for Redis. | `127.0.0.1` (dev) |
| `TEMPORAL_ADDRESS` | Address of the Temporal server. | `127.0.0.1:17233` (dev) |
| `TEMPORAL_WORKER_BLUE_IMAGE` | Docker image for the blue Temporal worker slot. | `ghcr.io/waooai/waoowaoo@sha256:000...` |
| `TEMPORAL_WORKER_GREEN_IMAGE` | Docker image for the green Temporal worker slot. | `ghcr.io/waooai/waoowaoo@sha256:000...` |
| `DEPLOYMENT_EDITION` | Specifies the deployment edition. | `self-hosted` |
| `BILLING_MODE` | Controls the ledger-based billing system. | `OFF` |

Sources: `[.env.example:1-157]()`

## Infrastructure Services (Docker Compose)

The system relies on several infrastructure components defined across `docker-compose.yml`, `docker-compose.dev.yml`, `docker-compose.self-hosted.yml`, and `docker-compose.self-hosted.dev.yml`. These files orchestrate MySQL, Redis, MinIO, and Temporal Server.

### Service Architecture

The following diagram illustrates the connectivity between the application layer and the infrastructure services.

**Infrastructure Connectivity Diagram**
```mermaid
graph TD
    subgraph "Application Layer"
        App["Next.js App (Web)"]
        TemporalWorker["Temporal Worker"]
        CodexRuntime["Codex Creative Runtime (Docker)"]
    end

    subgraph "Infrastructure (Docker Compose)"
        MySQL[("MySQL :3306")]
        Redis[("Redis :6379")]
        MinIO[("MinIO :9000")]
        TemporalServer[("Temporal Server :7233")]
        Caddy[("Caddy :1443, :13000")]
    end

    App -- "Reads/Writes" --> MySQL
    App -- "Caches/Queues" --> Redis
    App -- "Stores/Retrieves" --> MinIO
    App -- "Dispatches Workflows" --> TemporalServer
    App -- "Manages" --> CodexRuntime

    TemporalWorker -- "Executes Activities" --> MySQL
    TemporalWorker -- "Uses for State" --> Redis
    TemporalWorker -- "Accesses Storage" --> MinIO
    TemporalWorker -- "Connects to" --> TemporalServer

    Caddy -- "Proxies HTTPS" --> App
    Caddy -- "Redirects HTTP" --> Caddy

    CodexRuntime -- "Isolated Container" --> App

    style App fill:#f9f,stroke:#333,stroke-width:2px
    style TemporalWorker fill:#bbf,stroke:#333,stroke-width:2px
    style CodexRuntime fill:#bfb,stroke:#333,stroke-width:2px
```
Sources: `[docker-compose.yml:1-479]()`, `[docker-compose.dev.yml:1-162]()`, `[docker-compose.self-hosted.yml:1-144]()`, `[docker-compose.self-hosted.dev.yml:1-22]()`

### Core Services and Port Mappings

-   **MySQL**:
    *   Host `13306` -> Container `3306` (for application data).
    *   Host `17233` -> Container `7233` (for Temporal Server).
    *   Used for relational data storage via Prisma `[docker-compose.yml:110-132]()`.
-   **Redis**:
    *   Host `16379` -> Container `6379`.
    *   Used for caching and task management `[docker-compose.yml:133-150]()`.
-   **MinIO**:
    *   Container `9000` (API) / `9001` (Console). Not directly exposed to host by default.
    *   S3-compatible storage for media assets `[docker-compose.self-hosted.yml:40-54]()`.
    *   `minio-init` service configures buckets and users `[docker-compose.self-hosted.yml:55-117]()`.
-   **Temporal Server**:
    *   Host `17233` -> Container `7233`.
    *   Host `18080` -> Container `8080` (Temporal UI).
    *   Provides durable execution for workflows and activities `[docker-compose.yml:164-209]()`.
-   **Caddy**:
    *   Host `1443` -> Container `1443` (HTTPS).
    *   Host `13000` -> Container `13000` (HTTP, redirects to HTTPS).
    *   Acts as a reverse proxy for the application `[docker-compose.self-hosted.yml:12-39]()`.

Sources: `[docker-compose.yml:110-209]()`, `[docker-compose.self-hosted.yml:12-117]()`, `[.env.example:8-23]()`, `[.env.example:70-77]()`, `[.env.example:103-108]()`

## Local Development Setup

For local development, the `docker-compose.dev.yml` and `docker-compose.self-hosted.dev.yml` files are used in conjunction with `docker-compose.yml`. The `scripts/dev-docker.sh` script is typically used to manage the environment.

### Node.js Version Pinning

The project pins the Node.js version to `22.14.0` using an `.nvmrc` file `[.nvmrc:1]()`. This ensures consistency across development environments. The `Dockerfile` also uses `node:22-bookworm-slim` as its base image `[Dockerfile:7]()`.

### Development Docker Compose Configuration

The `docker-compose.dev.yml` defines development-specific services and configurations:
-   `x-dev-environment`: Common environment variables for development services `[docker-compose.dev.yml:1-27]()`.
-   `x-dev-service`: Base configuration for development services, including image build from `Dockerfile`'s `development` target, volume mounts for source code, `node_modules`, and `.next` cache `[docker-compose.dev.yml:28-57]()`.
-   `codex-runtime-dev`: Builds the `waoowaoo-codex-runtime:development` image `[docker-compose.dev.yml:59-65]()`.
-   `app-schema-dev`: Runs `npx prisma generate && npm run db:push` to ensure the database schema is up-to-date `[docker-compose.dev.yml:67-72]()`.
-   `app-dev`: The main application service, exposing port `3000` (mapped to `DEV_APP_HOST_PORT`, default `3001`) and mounting the Docker socket for Codex runtime management `[docker-compose.dev.yml:74-105]()`.
-   `temporal-worker-dev`: The Temporal worker service, running `npm run dev:temporal-worker` `[docker-compose.dev.yml:107-133]()`.
-   `temporal-dev-route`: Ensures the Temporal worker is registered with the server `[docker-compose.dev.yml:135-156]()`.

The `docker-compose.self-hosted.dev.yml` overlays self-hosted specific storage environment variables for `app-dev` and `temporal-worker-dev` `[docker-compose.self-hosted.dev.yml:1-22]()`.

Sources: `[docker-compose.dev.yml:1-162]()`, `[docker-compose.self-hosted.dev.yml:1-22]()`, `[.nvmrc:1]()`, `[Dockerfile:7]()`

### Local Setup Steps

1.  **Prerequisites**: Ensure Docker Engine/Desktop with Compose 2.24.4+ is installed, along with Git and a POSIX shell `[docs/INSTALL.md:10-14]()`.
2.  **Clone Repository**: Clone the public repository at the chosen release tag `[docs/INSTALL.md:19]()`.
3.  **Environment Setup**: Copy `.env.example` to `.env`. Populate all required variables, especially `COMPOSE_FILE`, `APP_IMAGE`, `TEMPORAL_WORKER_BLUE_IMAGE`, `TEMPORAL_WORKER_GREEN_IMAGE`, `CODEX_RUNTIME_IMAGE`, `CODEX_RUNTIME_HOST_ROOT`, and various secrets `[docs/INSTALL.md:22-49]()`.
4.  **Pull Images**: Pull the application and Codex runtime images `[docs/INSTALL.md:60-62]()`.
5.  **Start Services**: Use the `worker-rollout.sh` script to bootstrap and start the services:
    ```bash
    # Validate without printing the resolved configuration (which contains secrets).
    docker compose config --quiet
    # Pull each immutable image reference chosen above, including the Codex runtime.
    # docker pull <application-repository@sha256:digest>
    # docker pull <runtime-repository@sha256:digest>
    sh scripts/temporal/worker-rollout.sh bootstrap blue
    docker compose up -d
    sh scripts/temporal/worker-rollout.sh status
    docker compose ps -a
    ```
    This command sequence initializes MySQL, Redis, Temporal, the application schema, and MinIO, then starts Caddy as the entry point `[docs/INSTALL.md:55-67]()`.

### Prisma Schema Push

The `app-schema` service in `docker-compose.yml` and `app-schema-dev` in `docker-compose.dev.yml` are responsible for pushing the Prisma schema to the database. This ensures that the database schema is always synchronized with the `prisma/schema.prisma` definition before the application or workers start `[docker-compose.yml:151-162]()`, `[docker-compose.dev.yml:67-72]()`.

**Data Flow: From Schema to Runtime**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Schema as "prisma/schema.prisma"
    participant DockerCompose as "docker-compose.yml / .dev.yml"
    participant AppSchemaService as "app-schema / app-schema-dev"
    participant MySQL as "MySQL Database"
    participant App as "Application / Worker"

    Dev->>Schema: Defines/Modifies Models
    DockerCompose->>AppSchemaService: Starts "app-schema" service
    AppSchemaService->>MySQL: Executes "npm run db:push" (Prisma schema push)
    MySQL-->>AppSchemaService: Schema synchronized
    AppSchemaService-->>DockerCompose: Service completes successfully
    DockerCompose->>App: Starts Application/Worker services
    App->>MySQL: Interacts with synchronized schema
```
Sources: `[docker-compose.yml:151-162]()`, `[docker-compose.dev.yml:67-72]()`

## Dockerfile and Entrypoints

The `Dockerfile` defines the build process for the application image, supporting both development and production environments.

### Dockerfile Stages

1.  **`docker-cli`**: Provides the Docker CLI for the main application image, used by the Codex runtime manager `[Dockerfile:4-5]()`.
2.  **`base`**: Sets up a `node:22-bookworm-slim` base image with `ca-certificates` and `openssl` `[Dockerfile:7-15]()`.
3.  **`deps`**: Installs Node.js dependencies using `npm ci`. It handles both `self-hosted` and `cloud` editions, installing `ee/` dependencies only for `cloud` builds `[Dockerfile:17-34]()`.
4.  **`development`**: Extends `deps` for local container development. It installs `gosu` and `tini`, copies the Docker CLI, and sets `docker/development/entrypoint.sh` as the entrypoint `[Dockerfile:36-51]()`.
5.  **`builder`**: Builds the Next.js application (`npm run build`) and removes `ee/` for `self-hosted` editions `[Dockerfile:53-55]()`.
6.  **`runner`**: The final production image. It's based on `base`, installs `gosu` and `tini`, copies the built application from `builder`, includes the Docker CLI, sets up data/logs directories, and uses `docker-entrypoint.sh` as its entrypoint `[Dockerfile:57-91]()`.

Sources: `[Dockerfile:1-91]()`

### Entrypoint Scripts

-   **`docker-entrypoint.sh`**: The production entrypoint `[docker-entrypoint.sh:1-70]()`.
    *   Creates and sets permissions for `/app/data` and `/app/logs` `[docker-entrypoint.sh:4-5]()`.
    *   Validates `CODEX_RUNTIME_IMAGE` and `CODEX_RUNTIME_HOST_ROOT` environment variables `[docker-entrypoint.sh:7-40]()`.
    *   Configures Docker socket access for the `node` user, adding it to the Docker group `[docker-entrypoint.sh:42-54]()`.
    *   Validates `CODEX_RUNTIME_NETWORK` `[docker-entrypoint.sh:56-67]()`.
    *   Executes the main command using `gosu node` `[docker-entrypoint.sh:70]()`.
-   **`docker/development/entrypoint.sh`**: The development entrypoint `[docker/development/entrypoint.sh:1-37]()`.
    *   Creates and sets permissions for `/app/.next`, `/app/data`, and `/app/logs` `[docker/development/entrypoint.sh:4-5]()`.
    *   Sets permissions for Prisma-related directories within `node_modules` `[docker/development/entrypoint.sh:7-14]()`.
    *   Configures `CODEX_RUNTIME_HOST_ROOT` `[docker/development/entrypoint.sh:16-25]()`.
    *   Configures Docker socket access for the `node` user `[docker/development/entrypoint.sh:27-35]()`.
    *   Executes the main command using `gosu node` `[docker/development/entrypoint.sh:37]()`.

Sources: `[docker-entrypoint.sh:1-70]()`, `[docker/development/entrypoint.sh:1-37]()`

## Deployment Recommendations

### Caddy HTTPS Reverse Proxy

For self-hosted deployments, Caddy is used as an HTTPS reverse proxy. It terminates HTTPS traffic and forwards it to the application. This is configured in `docker-compose.self-hosted.yml` and `docker/caddy/Caddyfile`.

**Caddy Configuration (`docker/caddy/Caddyfile`)**:
-   Enables HTTP/2 for efficient multiplexing of event streams `[docker/caddy/Caddyfile:3-5]()`.
-   Sets up an HTTPS listener on `SELF_HOSTED_HOST:SELF_HOSTED_HTTPS_PORT` using internal TLS certificates and proxies requests to the `app` service on port `3000` `[docker/caddy/Caddyfile:8-10]()`.
-   Sets up an HTTP listener on `SELF_HOSTED_HOST:APP_HOST_PORT` and redirects all traffic to the HTTPS endpoint `[docker/caddy/Caddyfile:12-14]()`.

**Caddy in Docker Compose (`docker-compose.self-hosted.yml`)**:
-   Uses the `caddy:2.11.4-alpine` image `[docker-compose.self-hosted.yml:13]()`.
-   Maps host ports `SELF_HOSTED_HTTPS_PORT` and `APP_HOST_PORT` to the container `[docker-compose.self-hosted.yml:24-25]()`.
-   Mounts the `Caddyfile` into the container `[docker-compose.self-hosted.yml:28]()`.
-   Depends on the `app` service to be started `[docker-compose.self-hosted.yml:31-33]()`.

**Caddy Flow**
```mermaid
graph TD
    User["User Browser"] -- "HTTPS (e.g., :1443)" --> Caddy["Caddy Reverse Proxy"]
    User -- "HTTP (e.g., :13000)" --> Caddy
    Caddy -- "Internal HTTP/2" --> App["Application (app:3000)"]
    Caddy -- "Redirects HTTP to HTTPS" --> Caddy
```
Sources: `[docker/caddy/Caddyfile:1-15]()`, `[docker-compose.self-hosted.yml:12-39]()`, `[docs/INSTALL.md:44-46]()`

### Docker Deployment (Pre-built)

For production deployments, the `docker-compose.yml` and `docker-compose.self-hosted.yml` files are used. The `APP_IMAGE` and `CODEX_RUNTIME_IMAGE` variables in `.env` should be set to immutable `repository@sha256` digests `[docs/INSTALL.md:32-34]()`.

The deployment process involves:
1.  Configuring `.env` with appropriate image digests and secrets `[docs/INSTALL.md:22-49]()`.
2.  Pulling the application and Codex runtime images `[docs/INSTALL.md:60-62]()`.
3.  Running the bootstrap script and starting Docker Compose:
    ```bash
    sh scripts/temporal/worker-rollout.sh bootstrap blue
    docker compose up -d
    ```
    This command sequence ensures the database schema is pushed, Temporal workers are registered, and all services are brought up `[docs/INSTALL.md:63-67]()`.

### Trusted Proxy Hops

The `TRUSTED_PROXY_HOPS` environment variable should be set to `1` when Caddy is used as a reverse proxy, indicating that the application is behind one trusted proxy `[docker-compose.self-hosted.yml:124]()`. This helps the application correctly identify the client's IP address.

Sources: `[docker-compose.yml:47-47]()`, `[docker-compose.self-hosted.yml:124]()`

---

# Page: Project Structure & Key Conventions

# Project Structure & Key Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .eslintrc.json
- .gitignore
- .vercelignore
- docs/architecture/README.md
- eslint.config.mjs

</details>



This page provides a technical walkthrough of the `waoowaoo` codebase organization, its architectural constraints, and the conventions that ensure consistency across the AI-powered novel-to-video pipeline.

## Directory Layout

The project follows a standard Next.js 15 structure with a clear separation between the web layer, background processing, and shared domain logic.

| Directory | Responsibility |
| :--- | :--- |
| `src/app` | Next.js App Router. Contains UI pages and API route handlers. |
| `src/lib` | Core business logic, including the workflow engine, model gateway, and billing. |
| `src/features` | Feature-specific modules, encapsulating UI and logic for distinct functionalities. |
| `src/editions` | Edition-specific code, primarily for `self-hosted` vs. `cloud (ee)` deployments. |
| `src/components` | Reusable React 19 components, organized by type (e.g., `ui`, `shared`, `media`). |
| `prisma` | Database schema definition (`schema.prisma`) and migration files. |
| `scripts` | Maintenance tools, deployment scripts, and **Architectural Guards** enforced during CI. |
| `standards` | JSON-based catalogs for pricing and model capabilities, used for contract checks. |
| `tests` | Comprehensive test suite (unit, integration, system, and concurrency). |
| `messages` | Internationalization (i18n) message catalogs, e.g., `messages/en.json`, `messages/zh.json`. |

Sources: [package.json:1-100](), [scripts/guards/api-route-contract-guard.mjs:8-15]()

## Locale-Aware Routing

The application uses `next-intl` for internationalization. All user-facing routes are nested under a `[locale]` dynamic segment (e.g., `/en/workspace` or `/zh/workspace`).

- **Dynamic Segments**: Routing parameters like `[projectId]` are used extensively to scope workspace operations [src/app/api/novel-promotion/[projectId]/panel-variant/route.ts:71-73]().
- **Task Localization**: When submitting background tasks, the system resolves the required locale to ensure AI prompts are generated in the correct language [src/app/api/novel-promotion/[projectId]/panel-variant/route.ts:8-9]().

## The `apiHandler` Wrapper & Guards

To enforce security and reliability, nearly all API routes in `src/app/api` must be wrapped in the `apiHandler` utility. This wrapper provides standardized error handling via `ApiError` [src/app/api/cos/image/route.ts:2-4]().

### Security & Auth Contracts
The `api-route-contract-guard` scans the codebase to ensure that routes are not only wrapped in `apiHandler` but also implement mandatory authentication checks using:
- `requireUserAuth()`: Basic session verification.
- `requireProjectAuth(projectId)`: Ensures the user owns the specific project.
- `requireProjectAuthLight(projectId)`: A performance-optimized version for frequent checks [src/app/api/novel-promotion/[projectId]/panel-variant/route.ts:75-77]().

### Data Flow & Error Compensation
Because the system involves both database operations and BullMQ task submissions, a "Compensation" pattern is enforced. If a database record is created but the subsequent `submitTask` fails, the system must perform a rollback to maintain data integrity.

Title: API Request to Task Submission Flow
```mermaid
graph TD
    subgraph "Next.js API Route"
        A["apiHandler Wrapper"] --> B["requireProjectAuth()"]
        B --> C["prisma.$transaction (Create Record)"]
        C --> D["submitTask (BullMQ)"]
        D -- "Success" --> E["Return 200 OK"]
        D -- "Failure" --> F["Rollback Function"]
        F --> G["Throw ApiError"]
    end
    
    subgraph "Code Entities"
        E -.-> H["src/lib/api-errors.ts"]
        D -.-> I["src/lib/task/submitter.ts"]
        C -.-> J["src/lib/prisma.ts"]
    end
```
Sources: [scripts/guards/api-route-contract-guard.mjs:26-30](), [scripts/guards/task-submit-compensation-guard.mjs:10-12](), [src/app/api/novel-promotion/[projectId]/panel-variant/route.ts:193-214]()

## Naming & Development Conventions

### 1. Database & Models
- **Prisma**: All database interactions must use the singleton `prisma` instance from `@/lib/prisma` [src/app/api/novel-promotion/[projectId]/panel-variant/route.ts:6]().
- **Primary Appearance**: In character modeling, the `appearanceIndex` of 0 is reserved for the primary visual reference, defined by `PRIMARY_APPEARANCE_INDEX` [src/lib/constants.ts:1-6]().

### 2. Image Reference Normalization
AI models require consistent image inputs. The `image-reference-normalization-guard` ensures that any worker handler dealing with reference images uses approved normalization helpers like `normalizeReferenceImagesForGeneration` [scripts/guards/image-reference-normalization-guard.mjs:15-20]().

### 3. Storage
The system supports multiple storage backends (Local, MinIO, S3). Migration scripts like `migrate-to-minio.ts` facilitate moving data between providers while maintaining MD5 checksum integrity [scripts/migrate-to-minio.ts:4-10]().

Title: Storage Abstraction Map
```mermaid
graph LR
    subgraph "Logic Space"
        A["submitTask"] --> B["MediaObject Model"]
        B --> C["Storage Factory"]
    end

    subgraph "Physical Entity Space"
        C --> D["Local (data/uploads)"]
        C --> E["MinIO (S3 Compatible)"]
        F["scripts/migrate-to-minio.ts"] -- "Transfer" --> E
    end
```
Sources: [scripts/migrate-to-minio.ts:19-44](), [package.json:21-21]()

## Key Constants & Enums

The codebase relies on centralized catalogs for AI configurations to avoid "magic strings":

- **ASPECT_RATIO_CONFIGS**: Defines supported video dimensions (16:9, 9:16, etc.) [src/lib/constants.ts:9-20]().
- **TASK_TYPE**: An enum-like object defining all background job types (e.g., `PANEL_VARIANT`, `ANALYZE_NOVEL`) [src/app/api/novel-promotion/[projectId]/panel-variant/route.ts:9]().
- **ART_STYLES**: Centralized definitions for visual styles, including bilingual prompts [src/lib/constants.ts:55]().

Sources: [src/lib/constants.ts:1-55](), [src/app/api/novel-promotion/[projectId]/panel-variant/route.ts:200-205]()

## Linting and Ignore Configurations

The project uses ESLint for code quality and consistency, configured via `.eslintrc.json` and `eslint.config.mjs`. Various `.ignore` files manage which files are excluded from version control, Docker builds, and Vercel deployments.

### ESLint Configuration
The primary ESLint configuration extends `next/core-web-vitals` and `next/typescript` [eslint.config.mjs:1-2]().
Key rules include:
- `no-console`: Generally disallowed, with specific exemptions for logging utilities and scripts [eslint.config.mjs:31-57]().
- `no-restricted-globals` and `no-restricted-properties`: Prevents direct use of `alert` in the browser, enforcing a global toast or inline error view [eslint.config.mjs:33-40]().
- `no-restricted-imports`: Enforces specific import paths, such as requiring icons to be imported via `@/components/ui/icons` instead of directly from `lucide-react` [eslint.config.mjs:62-72]().
- `no-restricted-syntax`: Disallows inline `<svg>` elements, promoting the use of `AppIcon` or icon module components [eslint.config.mjs:74-79]().

Title: ESLint Rule Enforcement Flow
```mermaid
graph TD
    A[Source Code] --> B{ESLint Configuration};
    B -- "eslint.config.mjs" --> C[Rule Set];
    C -- "no-console" --> D{Is it a logging utility or script?};
    D -- "Yes" --> E[Allow console.log];
    D -- "No" --> F[Error: Use logging utility];
    C -- "no-restricted-imports" --> G{Is it a direct 'lucide-react' import?};
    G -- "Yes" --> H[Error: Use '@/components/ui/icons'];
    G -- "No" --> I[Allow import];
    C -- "no-restricted-syntax" --> J{Is it an inline '<svg>'?};
    J -- "Yes" --> K[Error: Use AppIcon];
    J -- "No" --> L[Allow SVG];
```
Sources: [eslint.config.mjs:1-83](), [.eslintrc.json:1-9]()

### Ignore Files
- `.gitignore`: Specifies files and directories to be ignored by Git, including `node_modules`, build artifacts (`.next/`, `out/`), environment variables (`.env*`), and local development files (`.vscode/`, `.idea/`) [.gitignore:1-117](). Notably, `docs/**` is ignored by default, but specific architecture documentation (`!docs/architecture/**`) and `INSTALL.md` are explicitly tracked [.gitignore:103-107]().
- `.dockerignore`: Defines files and directories to exclude from the Docker build context. This includes version control data (`.git`), build outputs (`.next`, `node_modules`), test-related files (`tests`, `coverage`), runtime data (`logs`, `data`), and sensitive environment files [.dockerignore:1-68](). Crucially, `src/lib/creative-skills/skills/**/SKILL.md` files are *not* ignored, as they are production assistant resources [.dockerignore:68]().
- `.vercelignore`: Excludes `logs/` and `docker-logs/` from Vercel deployments to keep the deployment package lean [.vercelignore:1-3]().

Sources: [.gitignore:1-117](), [.dockerignore:1-68](), [.vercelignore:1-3]()

## Authority Hierarchy

The project adheres to a strict authority hierarchy for defining system behavior and constraints, as detailed in `docs/architecture/README.md`. This hierarchy ensures that the most critical aspects of the system are governed by immutable contracts, not transient implementation details.

1.  **Module Documentation**: Defines the "why" and inviolable semantics. These are high-level architectural contracts that explain the rationale behind design decisions and the invariants that must never be broken. They are not implementation manuals; answers obtainable from code should not be sought here [docs/architecture/README.md:40-41]().
2.  **Shared Types, Registry, Policy, State Machines**: Define the machine-executable "what". These are the concrete code entities that implement the architectural contracts, providing type safety, configuration, and behavioral rules [docs/architecture/README.md:41-42]().
3.  **Actual Execution and Manual Verification**: Confirms user results. This is the ultimate validation of the system's correctness and adherence to its contracts [docs/architecture/README.md:42-43]().

When conflicts arise between documentation and code, the documentation is considered authoritative for the "why" and invariants. The process involves confirming product decisions and then converging both documentation and the authoritative code entry points [docs/architecture/README.md:44-45]().

Title: Authority Hierarchy for System Definition
```mermaid
graph TD
    A["1. Module Documentation (docs/architecture)"] --> B["Defines 'Why' & Invariants"];
    B --> C["High-level, immutable contracts"];
    C --> D["Example: docs/architecture/modules/durable-execution.md"];

    E["2. Shared Types, Registry, Policy, State Machines"] --> F["Defines machine-executable 'What'"];
    F --> G["Concrete code entities"];
    G --> H["Example: src/lib/temporal/workflows.ts, src/lib/ai-registry.ts"];

    I["3. Actual Execution & Manual Verification"] --> J["Confirms user results"];
    J --> K["Ultimate validation"];
    K --> L["Example: Integration tests, User Acceptance Testing"];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/architecture/README.md:38-45]()

### What Belongs in Architecture Contracts
Each module in `docs/architecture` follows a fixed four-section structure:
- **Why it's this way**: Negative decisions and their rationale [docs/architecture/README.md:52]().
- **Invariants**: Constraints whose violation leads to financial, data, or privilege consequences [docs/architecture/README.md:53]().
- **Authoritative Entry Point**: Identifies the sole writer/arbiter, typically a directory [docs/architecture/README.md:54]().
- **Lessons Learned**: Symptoms, root causes, and current prevention mechanisms for past incidents [docs/architecture/README.md:55]().

Content is admitted only if it passes three questions:
1.  **Can it be enforced by a check script?** If yes, write a script instead [docs/architecture/README.md:59-62]().
2.  **Does it change if the implementation changes?** If yes, it's an implementation detail, not a contract [docs/architecture/README.md:63]().
3.  **Does its violation lead to financial, data, or privilege consequences?** If no, it's a code style issue [docs/architecture/README.md:64]().

This means the architecture contracts **never contain** specific timings, thresholds, current enumerations, file lists, sequence diagrams, validation plans, or completed migration checklists [docs/architecture/README.md:67-69]().

Sources: [docs/architecture/README.md:48-75]()

---

# Page: Editions, Product Shell & Localization

# Editions, Product Shell & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/product-shell.md
- extract_chinese.py
- messages/en/auth.json
- messages/en/common.json
- messages/en/landing.json
- messages/en/layout.json
- messages/en/legal.json
- messages/en/nav.json

</details>



This page details the implementation of different product editions (self-hosted vs. cloud), the product shell responsible for core user experience elements like identity and navigation, and the localization (i18n) system. It covers how deployment capabilities are projected, NextAuth integration for identity management, the structure of top-level navigation, and the use of `messages/en` and `messages/zh` for internationalization.

## Product Shell Architecture

The product shell is the foundational layer that provides essential facts to the user interface upon entry into the system. These facts include the current session, active language, available deployment capabilities, and top-level navigation. It is designed to project these authoritative facts without making assumptions based on page content, target language, hidden UI elements, or environment variables. A key principle is that hiding UI elements does not equate to disabling underlying capabilities [docs/architecture/modules/product-shell.md:10-11]().

### Invariants of the Product Shell

The `product-shell` module defines several invariants to ensure consistency and security:

*   **PS-01 — Current language owns current interface:** Navigation, accessible names, error messages, and confirmation prompts must use the current locale. [docs/architecture/modules/product-shell.md:15-17]()
*   **PS-02 — Single source of deployment capabilities:** Visible capabilities for cloud/self-hosted editions are derived solely from `deployment features` and consumed via a public contract. The same feature must govern UI, API, Operation channels, and runtime. [docs/architecture/modules/product-shell.md:18-20]()
*   **PS-03 — Session and business identity separation:** Reloading, logging out, and logging back in must not alter persistent identity. Protected pages and routes require validation against both the real session and resource ownership. [docs/architecture/modules/product-shell.md:21-23]()
*   **PS-04 — Single entry point for locale navigation:** Localized page navigation must use `@/i18n/navigation`. Language switching must preserve the current product pathname and persistent entity identity. [docs/architecture/modules/product-shell.md:24-26]()
*   **PS-08 — Browser session as the sole identity source for user API:** Protected routes only accept the persistent user ID from the session. Fixed internal tokens, caller-provided user IDs, usernames, or emails are not parallel identity entry points. [docs/architecture/modules/product-shell.md:28-31]()
*   **PS-13 — Error identity and localized text separation:** HTTP/API responses should only return stable typed codes and necessary non-sensitive identity. The i18n catalog for the current locale is the sole owner of user-facing text. [docs/architecture/modules/product-shell.md:49-51]()
*   **PS-14 — Single client-side error interpretation entry point:** The browser projects stable error codes into current locale text, next actions, and reference IDs via a unified error client/hook/toast context. [docs/architecture/modules/product-shell.md:52-55]()

### Product Shell Invariants Diagram

```mermaid
graph TD
    subgraph "Product Shell"
        A[("User Action")] --> B{Authentication & Authorization};
        B -- "NextAuth Session" --> C[("User Identity (PS-03, PS-08)")];
        C --> D{Deployment Features (PS-02)};
        D -- "Capabilities" --> E[("UI Visibility & Backend Availability")];
        E -- "UI Elements" --> F[("Top-Level Navigation")];
        F -- "Locale Selection" --> G[("Current Locale (PS-01, PS-04)")];
        G -- "i18n Catalog" --> H[("Localized UI Text")];
        B -- "API Call" --> I{API Auth & Error Handling (PS-13, PS-14)};
        I -- "Typed Error Code" --> J[("Client Error Projector")];
        J -- "Localized Error Message" --> K[("User Feedback")];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [docs/architecture/modules/product-shell.md:15-55]()

## Editions: Self-hosted vs. Cloud

The codebase supports different product editions, primarily "self-hosted" and "cloud" (referred to as `ee` for enterprise edition). The distinction between these editions impacts visible features, deployment capabilities, and authentication mechanisms.

### Implementation Details

*   **`src/lib/edition`**: This directory likely contains logic to determine the current edition and expose edition-specific configurations or utilities.
*   **`src/editions/self-hosted`**: This directory would house code specific to the self-hosted edition, such as unique deployment scripts, configuration files, or feature implementations that differ from the cloud version.
*   **`scripts/edition`**: This directory contains scripts related to managing or building different editions, potentially including scripts for generating the open-source version from a private superset [docs/architecture/modules/product-shell.md:63-65]().
*   **Deployment Capability Projection**: The visible capabilities (e.g., UI elements, API routes, agent tools) are derived from `deployment features` and consumed via a public contract. This ensures that hiding a UI element does not inadvertently disable a backend capability [docs/architecture/modules/product-shell.md:18-20]().
*   **Authentication**: While `src/lib/auth/**` handles general authentication, the cloud identity implementation is located in `ee/src/auth/**` [docs/architecture/modules/product-shell.md:70-71]().

### Edition-Specific Authentication Flow

```mermaid
graph TD
    A[("User Access Attempt")] --> B{Check Edition};
    B -- "Self-Hosted" --> C[("src/lib/auth/**")];
    B -- "Cloud (EE)" --> D[("ee/src/auth/**")];
    C --> E[("NextAuth Identity Management")];
    D --> E;
    E --> F{Authentication Success/Failure};
    F -- "Success" --> G[("Access to Product Shell")];
    F -- "Failure" --> H[("Error Handling")];
```
Sources:
- [docs/architecture/modules/product-shell.md:70-71]()

## NextAuth Identity

NextAuth is used for managing user identity and sessions. The system ensures that the browser session is the sole identity source for user API interactions, and protected routes validate against the persistent user ID from the session [docs/architecture/modules/product-shell.md:28-31]().

The `src/lib/auth/**` directory contains the core authentication logic, with `account-onboarding.ts` being the sole account writer [docs/architecture/modules/product-shell.md:70]().

## Top-Level Navigation

The top-level navigation is a critical part of the product shell, providing users with access to key areas of the application. The `messages/en/nav.json` file defines the English labels for these navigation items.

For example, the navigation includes:
*   `workspace`: "Workspace" [messages/en/nav.json:2]()
*   `assetHub`: "Asset Hub" [messages/en/nav.json:3]()
*   `pricing`: "Pricing" [messages/en/nav.json:4]()
*   `profile`: "Settings" [messages/en/nav.json:5]()

The navigation also includes dynamic elements like account balance information, update notices, and authentication entry points.

### Top-Level Navigation Structure

```mermaid
graph TD
    A[("User Interface")] --> B[("Top-Level Navigation Bar")];
    B --> C{Navigation Items};
    C -- "Workspace" --> D[("Project Workspace")];
    C -- "Asset Hub" --> E[("Asset Management")];
    C -- "Pricing" --> F[("Pricing Information")];
    C -- "Settings" --> G[("User Profile & Settings")];
    C -- "Auth Entry" --> H[("Sign In / Sign Up")];
    C -- "Logout" --> I[("User Logout")];
    B --> J{Account Status};
    J -- "Balance" --> K[("Current Credit Balance")];
    J -- "Low Balance Warning" --> L[("Insufficient Balance Message")];
    J -- "Update Notice" --> M[("New Version Available")];
```
Sources:
- [messages/en/nav.json:2-25]()
- [messages/en/common.json:69-70]()
- [messages/en/common.json:6-18]()

## Localization (i18n)

The application supports internationalization, primarily English (`en`) and Chinese (`zh`). The `messages/en` and `messages/zh` directories contain JSON files that act as i18n catalogs.

### i18n Catalog Structure

Each JSON file within `messages/en` (and `messages/zh`) corresponds to a specific domain or section of the application. For example:

*   `messages/en/auth.json`: Contains all strings related to authentication, such as "Sign In / Sign Up", "Phone number", "Password", and various error messages [messages/en/auth.json:2-88]().
*   `messages/en/common.json`: Holds common strings used across the application, including "appName", "Loading...", "Save", "Cancel", and task status messages [messages/en/common.json:2-150](). It also includes language selection options and confirmation messages for switching languages [messages/en/common.json:74-81]().
*   `messages/en/landing.json`: Contains text for the landing page, like the hero headline and sub-text [messages/en/landing.json:2-8]().
*   `messages/en/layout.json`: Defines general layout-related strings, such as the application title and description [messages/en/layout.json:2-4]().
*   `messages/en/legal.json`: Stores legal texts like "Terms of Service" and "Privacy Policy", including their sections and update information [messages/en/legal.json:2-112]().
*   `messages/en/nav.json`: Defines navigation labels as discussed above [messages/en/nav.json:2-25]().

### Locale-Aware Routing and Language Switching

The system ensures that locale navigation uses `@/i18n/navigation` and that switching languages preserves the current product pathname and persistent entity identity [docs/architecture/modules/product-shell.md:24-26]().

When a user switches languages, a confirmation dialog appears, explaining that the change will affect not only interface text but also end-to-end prompts, script generation, and workflow outputs [messages/en/common.json:78-79]().

### Hardcoded Chinese String Extraction

The `extract_chinese.py` script is used to identify hardcoded Chinese strings within the React/TypeScript codebase. This script scans `.tsx` and `.ts` files in the `src` directory, excluding specified patterns like `test-ui`. It uses regular expressions to find Chinese characters within JSX/TSX elements, attributes (like `placeholder`, `title`), and string default values. The script outputs the file path, line number, and the extracted Chinese text, helping developers ensure all user-facing text is properly localized [extract_chinese.py:1-91]().

```mermaid
graph TD
    A[("Source Code (src/**/*.tsx, src/**/*.ts)")] --> B{extract_chinese.py};
    B -- "Scans Files" --> C{Regex Patterns};
    C -- "Pattern 1: {' 中文 '}" --> D[("Found Chinese String")];
    C -- "Pattern 2: >中文<" --> D;
    C -- "Pattern 3: placeholder='中文'" --> D;
    C -- "Pattern 4: = '中文'" --> D;
    D -- "Collects" --> E[("List of Hardcoded Chinese Strings")];
    E -- "Output" --> F[("Report: File, Line, Text")];
```
Sources:
- [extract_chinese.py:1-91]()
- [docs/architecture/modules/product-shell.md:15-17]()
- [docs/architecture/modules/product-shell.md:24-26]()
- [messages/en/common.json:74-81]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules.json
- docs/architecture/modules/durable-execution.md

</details>



This page provides a high-level overview of the core architectural pillars of the waoowaoo platform. These pillars ensure the system's reliability, scalability, and maintainability, particularly in handling complex AI-driven creative production workflows. We will introduce the Prisma data model, Temporal durable execution, the Operations layer and its plan contract, failure governance mechanisms, and the enforceable architecture contracts.

## Architectural Pillars

The system's robustness and scalability are built upon several key architectural pillars:

1.  **Database Schema (Prisma):** The foundational data model that defines the structure and relationships of all persistent data, including project resources, tasks, agent runs, and billing.
2.  **Durable Execution (Temporal):** A robust system for orchestrating long-running, fault-tolerant workflows and activities, crucial for media processing and AI generation tasks.
3.  **Operations Layer & Plan Contract:** A standardized interface for defining and executing business operations, ensuring consistency, planning, and write authority.
4.  **Failure Governance & Retry:** Comprehensive mechanisms for handling, normalizing, and recovering from failures across various system components and external providers.
5.  **Architecture Contracts & Check Scripts:** An enforceable system of architectural rules and automated checks that maintain code quality, consistency, and adherence to design principles.

## System Interaction Map

The following diagram illustrates how core system components interact, bridging high-level concepts with their corresponding code entities.

### Core System Components
```mermaid
graph TD
    User["User Interaction (Next.js UI)"] --> API["API Routes (Next.js)"]
    API --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer --> DurableExecution["Durable Execution (Temporal)"]
    DurableExecution --> Database["Database (Prisma/MySQL)"]
    DurableExecution --> ExternalProviders["External AI Providers"]
    OperationsLayer --> Database
    FailureGovernance["Failure Governance (src/lib/errors, src/lib/retry)"]
    DurableExecution -- "Reports Failures" --> FailureGovernance
    ExternalProviders -- "Reports Failures" --> FailureGovernance
    ArchitectureContracts["Architecture Contracts (docs/architecture)"]
    Codebase["Codebase"] -- "Enforced by" --> ArchitectureContracts
    ArchitectureContracts -- "Checks" --> Codebase

    subgraph "Core Architecture"
        Database
        DurableExecution
        OperationsLayer
        FailureGovernance
        ArchitectureContracts
    end
```
**Sources:** [docs/architecture/modules.json:26-42](), [docs/architecture/modules.json:60-62](), [docs/architecture/modules.json:97-101]()

### Bridging Natural Language to Code Entities
This diagram shows how key architectural concepts map to specific code directories and files, providing a quick reference for locating relevant implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Data Model"
        "Durable Workflows"
        "Business Operations"
        "Error Handling"
        "Architectural Rules"
    end

    subgraph "Code Entity Space"
        PrismaSchema["prisma/schema.prisma"]
        TemporalLib["src/lib/temporal"]
        OperationsLib["src/lib/operations"]
        ErrorsLib["src/lib/errors"]
        ArchitectureDocs["docs/architecture"]
    end

    "Data Model" --> PrismaSchema
    "Durable Workflows" --> TemporalLib
    "Business Operations" --> OperationsLib
    "Error Handling" --> ErrorsLib
    "Architectural Rules" --> ArchitectureDocs
```
**Sources:** [prisma/schema.prisma](), [src/lib/temporal](), [src/lib/operations](), [src/lib/errors](), [docs/architecture]()

## Core Pillars

### Database Schema (Prisma)
The Prisma data model serves as the single source of truth for all persistent data within the system. It defines the structure of critical entities such as projects, workspaces, tasks, agent runs, billing records, and failure logs. The schema is managed through approximately 120 migrations, reflecting the evolving domain and significant cutovers. The `prisma/schema.prisma` file is central to understanding the data relationships.

For details, see [Database Schema (Prisma)](#2.1).

**Sources:** [prisma/schema.prisma](), [docs/architecture/modules.json:118-119]()

### Durable Execution (Temporal)
Temporal provides the persistent execution boundary for long-running and fault-tolerant operations. This includes workflows and activities defined in `src/lib/temporal`, which manage tasks on the `waoowaoo-runtime` task queue. Temporal ensures execution permits, handles recovery from failures, and facilitates cross-system handoffs, particularly for media and production tasks that must continue even if the initiating web or agent process exits. The system adheres to invariants like "Workflow only owns execution permits" (DE-02) and "Activity is at-least-once, side effects are idempotent" (DE-04) [docs/architecture/modules/durable-execution.md:17-25]().

For details, see [Durable Execution (Temporal)](#2.2).

**Sources:** [src/lib/temporal](), [docs/architecture/modules/durable-execution.md:1-61]()

### Operations Layer & Plan Contract
The `src/lib/operations` directory defines the Operations layer, which provides a structured way to declare, plan, and execute business logic. This layer includes `define-operation` for creating operations, a registry for managing them, and domain-specific operations. A key aspect is the "operation-plan contract," which involves planning, snapshotting, and revalidation, ensuring that operations are well-defined and their execution is authorized. This layer also handles write-authority, durable dispatch, mutation receipts, and exposes production tool schemas to the agent runtime.

For details, see [Operations Layer & Plan Contract](#2.3).

**Sources:** [src/lib/operations](), [docs/architecture/modules.json:61-62]()

### Failure Governance & Retry
Failure governance is critical for a robust distributed system. This pillar encompasses `src/lib/errors` for standardized error handling, `src/lib/retry` for retry policies, and mechanisms for normalizing provider failures. The system uses a `FailureRecord v2` for detailed failure logging and supports replay adjudication. Diagnostic scripts like `diagnose-project`, `task-error-stats`, and `check-failure-governance` aid in understanding and resolving issues. A key invariant is "Provider results are unknown, do not automatically retry" (DE-09) [docs/architecture/modules/durable-execution.md:34-35]().

For details, see [Failure Governance & Retry](#2.4).

**Sources:** [src/lib/errors](), [src/lib/retry](), [docs/architecture/modules/durable-execution.md:34-35]()

### Architecture Contracts & Check Scripts
The enforceable architecture contract system, documented in `docs/architecture`, ensures that the codebase adheres to predefined architectural principles. The `modules.json` file defines the routing for these architectural modules. Commands like `npm run architecture:impact` help assess changes, while various check scripts (e.g., `pricing-catalog`, `capability-catalog`, `model-config-contract`) are wired into pre-commit/pre-push hooks and CI pipelines to enforce contracts like `durable-kernel-budget` (DE-20) [docs/architecture/modules/durable-execution.md:52-54]().

For details, see [Architecture Contracts & Check Scripts](#2.5).

**Sources:** [docs/architecture/modules.json:1-178](), [docs/architecture/modules/durable-execution.md:52-54]()

---

# Page: Database Schema (Prisma)

# Database Schema (Prisma)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/async-task-lifecycle.md
- docs/architecture/modules/billing-approval.md
- docs/architecture/modules/workspace-resource.md

</details>



This page provides a detailed technical overview of the waoowaoo database schema managed via Prisma. The system utilizes a MySQL database to store project state, AI-generated assets, workflow tasks, and billing records.

## Overview and Data Flow

The schema is designed to support a multi-stage AI pipeline where raw story text is transformed into structured scripts, storyboards, and eventually video clips. Data flows from the central `NovelPromotionProject` down through `Episode` and `Clip` entities, which serve as anchors for AI generation tasks.

### Entity Relationship Diagram

The following diagram illustrates the core relationships between project entities and the media/task infrastructure.

**Core Entity Relationships**
```mermaid
erDiagram
    User ||--o{ NovelPromotionProject : "owns"
    User ||--o{ BillingLedger : "has_transactions"
    NovelPromotionProject ||--o{ NovelPromotionEpisode : "contains"
    NovelPromotionProject ||--o{ NovelPromotionCharacter : "defines"
    NovelPromotionProject ||--o{ NovelPromotionLocation : "defines"
    NovelPromotionEpisode ||--o{ NovelPromotionClip : "splits_into"
    NovelPromotionEpisode ||--o{ NovelPromotionStoryboard : "has"
    NovelPromotionClip ||--o{ NovelPromotionShot : "contains"
    NovelPromotionStoryboard ||--o{ NovelPromotionPanel : "composed_of"
    NovelPromotionPanel ||--o| MediaObject : "references_image/video"
    NovelPromotionProject ||--o{ Task : "tracks_operations"
    Task ||--o| MediaObject : "produces"
```
Sources: [prisma/schema.prisma:10-400](), [src/types/project.ts:7-45]()

---

## Key Models

### Project and Hierarchy
*   **`NovelPromotionProject`**: The root aggregate. It stores global configuration such as `artStyle`, `aspectRatio`, and model selections (`analysisModel`, `videoModel`, etc.) [prisma/schema.prisma:243-300](). It also holds the `globalAssetText` which acts as the "world bible" for AI consistency.
*   **`NovelPromotionEpisode`**: Represents a single chapter or segment. It tracks the raw `novelText`, generated `audioUrl`, and `srtContent` [prisma/schema.prisma:121-146]().
*   **`NovelPromotionClip`**: A semantic subdivision of an episode. It contains the `screenplay` JSON and metadata about characters and locations present in the scene [prisma/schema.prisma:186-210]().

### Assets and Consistency
*   **`NovelPromotionCharacter`**: Stores character definitions, including `aliases` and `introduction`. It links to `CharacterAppearance` to maintain visual consistency across different "looks" (e.g., "wet hair", "battle armor") [prisma/schema.prisma:79-101]().
*   **`NovelPromotionLocation`**: Stores environment data. It uses `LocationImage` to store multiple candidate background renders [prisma/schema.prisma:103-119]().

### Production Entities
*   **`NovelPromotionStoryboard`**: Links a `Clip` to a set of visual frames.
*   **`NovelPromotionPanel`**: The atomic unit of the video pipeline. It stores `imagePrompt`, `videoPrompt`, `cameraMove`, and references to the final `MediaObject` for both image and video [prisma/schema.prisma:315-370]().
*   **`VideoEditorProject`**: A JSON-based storage for Remotion-compatible timeline data, linked 1:1 with an `Episode` [prisma/schema.prisma:149-158]().

Sources: [prisma/schema.prisma:79-370](), [src/types/project.ts:45]()

---

## System Infrastructure Models

### Media and Storage
The **`MediaObject`** model acts as a virtualization layer for object storage (MinIO/S3). Instead of storing raw URLs everywhere, the system stores `mediaId` to allow for easy migrations and signed URL generation.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | String | UUID primary key |
| `bucket` | String | Storage bucket name |
| `key` | String | Object key/path |
| `mimeType`| String | e.g., image/png, video/mp4 |
| `metadata`| String | JSON: dimensions, duration, etc. |

Sources: [prisma/schema.prisma:500-520](), [src/types/project.ts:20-29]()

### Task and Background Processing
The **`Task`** model bridges the Next.js API layer and the Temporal workflows. It represents the single business fact for long-running executions [docs/architecture/modules/async-task-lifecycle.md:5-6]().

*   **`targetType` / `targetId`**: Polymorphic relation to the entity being processed (e.g., `NovelPromotionPanel`).
*   **`status`**: Tracks `pending`, `processing`, `completed`, or `failed`.
*   **`spec`**: JSON containing the parameters sent to the worker.
*   **`result`**: JSON containing the worker's output or error details.
*   **`FailureRecord`**: A dedicated record for detailed failure information, owned exclusively by the `Task` [docs/architecture/modules/async-task-lifecycle.md:68-69]().

Sources: [prisma/schema.prisma:418-450](), [docs/architecture/modules/async-task-lifecycle.md:5-69]()

### Billing and Ledger
The **`BillingLedger`** ensures financial integrity for AI API usage.
*   It supports a "Freeze-Confirm" flow: `amount` is frozen when a task starts and moved to `status: "confirmed"` upon success [prisma/schema.prisma:554-575]().
*   Fields include `originalAmount`, `currency`, and `externalId` (referencing the Temporal workflow/activity).
*   The `BillingLedger` is the sole writer for freezing, deducting, refunding, and displaying balances [docs/architecture/modules/billing-approval.md:41-42]().
*   It manages two credit pools: subscription-based and top-up, with subscription credits expiring [docs/architecture/modules/billing-approval.md:54-57]().

Sources: [prisma/schema.prisma:554-575](), [docs/architecture/modules/billing-approval.md:41-42, 54-57]()

### Workspace Resource
The **`WorkspaceResource`** model represents the single creative resource tree within a `Project`. It encompasses directories, editable text files, and generated media (images, audio, video) [docs/architecture/modules/workspace-resource.md:5-8]().

*   **`resourceId`**: Stable identity for the resource.
*   **`(projectId, activePath)`**: Unique constraint for the current path of an active resource [docs/architecture/modules/workspace-resource.md:17-18]().
*   **`contentVersion`**: Each version points to an immutable object, with user edits or generated results appending new versions [docs/architecture/modules/workspace-resource.md:25-27]().
*   **`outputKind`**: Defines the type of structured content (e.g., `document`, `image`, `audio`, `video`).
*   **`isFolder`**: Boolean to distinguish folders from files [docs/architecture/modules/workspace-resource.md:22-23]().

Sources: [prisma/schema.prisma:372-416](), [docs/architecture/modules/workspace-resource.md:5-27]()

---

## Mapping Natural Language to Code Entities

The following diagrams bridge conceptual system operations to specific Prisma models and file-based logic.

**Task Submission Flow**
```mermaid
sequenceDiagram
    participant User as "User UI"
    participant API as "API Handler (src/app/api/...)"
    participant Planning as "Planning Service (src/lib/operations/planning.ts)"
    participant Billing as "Billing Service (src/lib/billing/**)"
    participant TaskSubmitter as "ApprovedPlanSubmitter (src/lib/task/approved-plan-submitter.ts)"
    participant DB as "Prisma (prisma/schema.prisma)"
    participant Temporal as "Temporal Workflow (src/lib/temporal/**)"

    User->>API: "Submit Operation Request"
    API->>Planning: "Create PlanSnapshot & Quote"
    Planning->>DB: "Persist PlanSnapshot"
    API->>User: "Return Plan for Approval"
    User->>API: "Approve Plan & Submit"
    API->>TaskSubmitter: "Submit Approved Plan"
    TaskSubmitter->>DB: "Start Transaction"
    TaskSubmitter->>Billing: "Freeze Credits (BA-02)"
    TaskSubmitter->>DB: "Create Task (status: PENDING) (TL-01)"
    TaskSubmitter->>DB: "Reserve WorkspaceResource (WR-09)"
    TaskSubmitter->>DB: "Commit Transaction"
    TaskSubmitter->>Temporal: "Schedule Workflow (TL-01)"
    Temporal->>DB: "Update Task (status: PROCESSING)"
    Temporal->>DB: "Create MediaObject"
    Temporal->>DB: "Update Task (status: COMPLETED, result: mediaId) (TL-09)"
    Temporal->>Billing: "Confirm/Settle Credits (BA-07)"
    Temporal->>DB: "Materialize WorkspaceResource (WR-09)"
```
Sources: [src/app/api/novel-promotion/[projectId]/route.ts:1-215](), [prisma/schema.prisma:418-575](), [docs/architecture/modules/async-task-lifecycle.md:16-18, 29-31](), [docs/architecture/modules/billing-approval.md:34-36, 79-80](), [docs/architecture/modules/workspace-resource.md:86-88]()

**Asset Resolution Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Character: John'"]
        B["'Location: Forest'"]
        C["'Project Document: Script'"]
        D["'Generated Image: Scene 1'"]
    end

    subgraph "Code Entity Space (Prisma Models)"
        A --> NPC[("NovelPromotionCharacter")]
        B --> NPL[("NovelPromotionLocation")]
        C --> WR_DOC[("WorkspaceResource (outputKind: 'document')")]
        D --> WR_IMG[("WorkspaceResource (outputKind: 'image')")]
        
        NPC --> CA[("CharacterAppearance")]
        NPL --> LI[("LocationImage")]
        
        CA --> MO1[("MediaObject (imageMediaId)")]
        LI --> MO2[("MediaObject (imageMediaId)")]
        WR_IMG --> MO3[("MediaObject (contentMediaId)")]
    end

    subgraph "Storage Layer"
        MO1 --> S3["Object Storage (MinIO/S3)"]
        MO2 --> S3
        MO3 --> S3
    end
```
Sources: [prisma/schema.prisma:30-120](), [src/types/project.ts:31-45](), [prisma/schema.prisma:372-416](), [docs/architecture/modules/workspace-resource.md:5-8]()

---

## Migration History and Constraints

The schema has evolved to support complex AI workflows. Notable changes include:
*   **Project Mode Removal**: The `mode` column was dropped from the `projects` table in favor of a more flexible stage-based system [prisma/migrations/20260324120000_drop_project_mode/migration.sql:1-2]().
*   **Polymorphic Media**: Shifted from direct `imageUrl` strings to `MediaObject` relations to support better lifecycle management and metadata tracking [prisma/schema.prisma:47, 69, 88]().
*   **Strict Model Keys**: Model selections are stored as `provider::modelId` strings, validated by the `apiHandler` using `parseModelKeyStrict` [src/app/api/novel-promotion/[projectId]/route.ts:101-114]().
*   **WorkspaceResource Introduction**: A major cutover migration introduced the `WorkspaceResource` model to unify all creative assets and documents under a single tree structure, replacing disparate entities like `Authoring File` or `Canvas Card Resource` [docs/architecture/modules/workspace-resource.md:5-8](). This also involved moving from path-as-identity to `resourceId`-as-identity for robust deletion and movement [docs/architecture/modules/workspace-resource.md:93-96]().
*   **FailureRecord Unification**: Consolidated error reporting into a single `FailureRecord` owned by the `Task`, ensuring consistent evidence and context for failures [docs/architecture/modules/async-task-lifecycle.md:68-69]().
*   **Billing Model Refinement**: The billing system underwent significant changes to ensure a single source of truth for pricing, real-time LLM settlement, and robust handling of subscription and top-up credit pools [docs/architecture/modules/billing-approval.md:16-18, 41-42, 54-57, 89-93]().

### Database Configuration
*   **Provider**: MySQL (Production), SQLite (Development/Testing) [prisma/schema.prisma:6](), [prisma/schema.sqlit.prisma:6]().
*   **Naming Convention**: Tables use `snake_case` (e.g., `novel_promotion_projects`), while Prisma models use `PascalCase`.

Sources: [prisma/schema.prisma:1-10](), [prisma/migrations/20260324120000_drop_project_mode/migration.sql:1-2](), [docs/architecture/modules/workspace-resource.md:5-8, 93-96](), [docs/architecture/modules/async-task-lifecycle.md:68-69](), [docs/architecture/modules/billing-approval.md:16-18, 41-42, 54-57, 89-93]()

---

# Page: Durable Execution (Temporal)

# Durable Execution (Temporal)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- docs/architecture/modules/durable-execution.md

</details>



This page provides a high-level overview of how waoowaoo leverages Temporal for durable execution, focusing on the persistent execution boundary, the `waoowaoo-runtime` task queue, execution permits, recovery mechanisms, and cross-system handoff. It serves as a parent page, linking to child pages for detailed explanations of the asynchronous task lifecycle and worker rollout strategies.

The core principle is to use Temporal for long-running, critical tasks that must persist beyond web/agent sessions, such as media processing and production tasks. Interactive elements like agent turns, model streams, and UI approvals do not directly enter Temporal.

## Temporal Persistent Execution Boundary

Temporal workflows and activities define the durable execution boundary within waoowaoo. These are primarily located in `src/lib/temporal/` [src/lib/temporal:1-1](). The system ensures that workflows only possess execution permits and do not act as a secondary product database. Business facts and persistent states for tasks, resources, billing, and providers are owned and written by their respective MySQL services [docs/architecture/modules/durable-execution.md:17-20]().

### Key Invariants

The design adheres to several invariants to ensure reliability and consistency:
-   **Execution Permits**: Workflows only hold execution permits, scheduling activities, managing heartbeats, and releasing capacity [docs/architecture/modules/durable-execution.md:17-20]().
-   **Determinism**: Workflows must be deterministic. Database, Redis, HTTP, object storage, provider interactions, random numbers, and system time are accessed exclusively within activities [docs/architecture/modules/durable-execution.md:21-24]().
-   **Idempotency**: Activities are executed at least once, and their side effects must be idempotent. This is crucial for database writes, provider submissions, billing, and resource materialization [docs/architecture/modules/durable-execution.md:25-28]().
-   **Immutable Envelope**: Execution workflows are designed as immutable envelopes. Once initiated with an input, they complete without establishing update/query command state machines [docs/architecture/modules/durable-execution.md:32-34]().
-   **Failure Governance**: When a provider's result is uncertain, the system avoids automatic re-submission. It records `outcome_unknown` and stops blind retries if an external ID exists or if it can be proven that the request was not processed [docs/architecture/modules/durable-execution.md:37-39]().

Sources: [docs/architecture/modules/durable-execution.md:1-61]()

## The `waoowaoo-runtime` Task Queue

All Temporal workers listen to the `waoowaoo-runtime` task queue [TEMPORAL_TASK_QUEUE=waoowaoo-runtime in .env.example:83-83](). This queue acts as the central dispatch point for all durable tasks. The system uses a blue/green deployment strategy for workers to ensure seamless updates and minimize downtime.

### Worker Deployment and Rollout

Production workers utilize two independent slots (blue and green) for deployment. Updates involve deploying a new immutable image digest and build ID to a stopped slot, then promoting it. This process is managed by specific scripts and ensures that old versions are gracefully drained before retirement [docs/architecture/modules/durable-execution.md:44-49]().

For details, see [Worker Rollout & Production Operations](#2.2.2).

## Execution Permits and Recovery

Temporal workflows manage execution permits, ensuring that tasks are processed according to defined policies and resource availability. In case of failures, Temporal's durable nature allows for recovery and retries without losing the execution state. The system explicitly handles scenarios where provider results are unknown, preventing indefinite retries and ensuring a clear `outcome_unknown` status [docs/architecture/modules/durable-execution.md:37-39]().

## Cross-System Handoff

The system ensures a robust handoff between different components and external providers. Terminal handoff sequences are designed to be recoverable: atomic submission of task, billing, resource, and batch members occurs first, followed by capacity release, and finally, follow-up notifications. Pending notifications do not block provider capacity [docs/architecture/modules/durable-execution.md:40-42]().

### Durable Dispatch

Operations that generate tasks are routed through a single transport mechanism. All Agent/API/UI calls enter a unified execution workflow, where a persistence activity commits operation outputs, tasks, resources, and batches within a single transaction before scheduling. This prevents fire-and-forget scenarios or side-channel queues [docs/architecture/modules/durable-execution.md:29-31](). The authoritative entry points for durable dispatch are `src/lib/operations/durable-dispatch.ts` and `durable-execution.ts` [docs/architecture/modules/durable-execution.md:66-66]().

## Task Lifecycle

The lifecycle of an asynchronous task, from submission to completion or failure, is meticulously managed. This includes handling task attempts, ensuring provider idempotency, managing execution checkpoints, and processing terminal outbox events.

For details, see [Async Task Lifecycle](#2.2.1).

## Bridging Natural Language to Code Entities

The following diagram illustrates the relationship between high-level concepts and their corresponding code entities within the Temporal durable execution system.

### Diagram: Temporal System Overview

```mermaid
graph TD
    subgraph "User/Agent Interaction"
        A[("User/Agent Request")] --> B["API/UI Call"]
    end

    subgraph "Application Layer"
        B --> C["Operation Definition"]
        C -- "define-operation()" --> D["Operation Registry"]
        D -- "durableDispatch()" --> E["Temporal Client"]
    end

    subgraph "Temporal Control Plane"
        E -- "startWorkflow()" --> F["Temporal Server"]
        F -- "waoowaoo-runtime" --> G["Temporal Task Queue"]
    end

    subgraph "Temporal Worker Fleet"
        G --> H["Temporal Worker (waoowaoo)"]
        H -- "executeWorkflow()" --> I["Workflow Definitions (src/lib/temporal/workflows)"]
        I -- "callActivity()" --> J["Activity Definitions (src/lib/temporal/activities)"]
    end

    subgraph "Persistence & External Systems"
        J -- "writeToDB()" --> K["Prisma/MySQL Database"]
        J -- "callProviderAPI()" --> L["External AI Providers"]
        J -- "storeObject()" --> M["MinIO/S3 Storage"]
    end

    subgraph "Task Management"
        J -- "updateTaskStatus()" --> N["Task Registry (src/lib/task)"]
        N -- "reportProgress()" --> B
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#afa,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [src/lib/temporal:1-1](), [src/lib/operations/durable-dispatch.ts:1-1](), [src/lib/task:1-1](), [TEMPORAL_TASK_QUEUE=waoowaoo-runtime in .env.example:83-83]()

### Diagram: Worker Rollout and Versioning

```mermaid
graph TD
    subgraph "Deployment Environment"
        A[("Deployment System")] --> B["scripts/temporal/worker-rollout.sh"]
    end

    subgraph "Temporal Worker Slots"
        B -- "update TEMPORAL_WORKER_BLUE_IMAGE" --> C["Blue Worker Slot"]
        B -- "update TEMPORAL_WORKER_GREEN_IMAGE" --> D["Green Worker Slot"]
        C -- "TEMPORAL_WORKER_BLUE_BUILD_ID" --> E["Worker Instance (Blue)"]
        D -- "TEMPORAL_WORKER_GREEN_BUILD_ID" --> F["Worker Instance (Green)"]
    end

    subgraph "Temporal Server"
        G["Temporal Server"]
    end

    subgraph "Task Queue"
        H["waoowaoo-runtime Task Queue"]
    end

    E -- "poll(waoowaoo-runtime)" --> H
    F -- "poll(waoowaoo-runtime)" --> H
    G -- "route tasks" --> H

    B -- "promote <slot>" --> G
    B -- "retire <slot>" --> G

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [TEMPORAL_WORKER_BLUE_IMAGE in .env.example:96-96](), [TEMPORAL_WORKER_BLUE_BUILD_ID in .env.example:97-97](), [TEMPORAL_WORKER_GREEN_IMAGE in .env.example:99-99](), [TEMPORAL_WORKER_GREEN_BUILD_ID in .env.example:100-100](), [docs/architecture/modules/durable-execution.md:44-49]()

Sources: [docs/architecture/modules/durable-execution.md:1-70](), [.env.example:79-109]()

---

# Page: Async Task Lifecycle

# Async Task Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/async-task-lifecycle.md

</details>



This page details the asynchronous task lifecycle within the waoowaoo platform, focusing on how tasks are submitted, executed, and managed, particularly concerning retries, provider interactions, and terminal states. It covers the core components in `src/lib/task` responsible for task submission, idempotency, execution checkpoints, and the terminal outbox, as well as handlers for various media types and associated integration tests.

## Why This Design

Tasks are the sole business facts for long-running executions. Execution permits (attempts, retries, timeouts, cancellations, capacity) are managed by Temporal, while business facts (Task, Billing, Resource, FollowUp) are owned by the MySQL database. These two systems do not interpret each other's state.

This design avoids using systems like BullMQ, Outbox, DB claim/lease/heartbeat, reconcilers, or Redis concurrency gates, which historically led to stale windows when interpreting "who is running." The shared boundary is detailed in the Temporal Durable Execution documentation.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:5-12]()

## Invariants

The task lifecycle adheres to several critical invariants to ensure consistency, reliability, and correctness:

*   **TL-01 — Task creation has a single transactional entry point.** Validation, billing freezes, task rows, pending resources, and FollowUp members are committed within the same transaction. Execution is scheduled only after this commit. Routes, Workers, and callers must not construct task rows independently or initiate execution out-of-band after commit.
*   **TL-05 — An attempt has only one owner.** Business attempts are created by the Workflow and projected onto the Task. Database status, lease, heartbeat freshness, or queue jobs do not have the authority to claim an attempt otherwise.
*   **TL-06 — Infrastructure retries do not consume business attempts.** The same attempt identity is reused. A new business attempt is only advanced if the enclosed operation registry and committed side-effect facts allow replay. Error codes, messages, and exception types do not authorize replay. If retries are still possible, the Task/Resource/Billing must not be written as finally failed.
*   **TL-08 — Provider invocations have an independent idempotency fence.** The ledger freezes the logical identity, input fingerprint, route, external ID, and result. Re-submission is only allowed if explicitly unaccepted, or if the Provider supports the same idempotent identity. If the acceptance result is unclear, `outcome_unknown` is written, and automatic submission stops. Billing handlers must read the actually accepted route from the ledger to write the final state and provenance – the primary model in the request is not the source of truth for success.
*   **TL-09 — The terminal writer is unique.** Task final state, billing settlement, Resource/Lineage materialization, and FollowUp member updates are committed in the same transaction. Exact replay returns the same receipt. Long-running Activities do not directly write the final state.
*   **TL-10 — Committed results take precedence over late cancellations.** Once a handler result checkpoint is committed, even if a cancellation arrives later, the system must conclude based on that result and must not rewrite it to canceled/failed/refund. A Task's final state cannot be reopened. Provider compensation can only be triggered by a committed canceled receipt.
*   **TL-12 — Batch members are frozen in the creation transaction.** When creating multiple Tasks in a single call, all must be created or all rolled back, and the complete set of members must be frozen in the same transaction. There is no collecting/seal phase. Early, duplicate, or out-of-order final states are reconciled idempotently by member identity.
*   **TL-16 — Results are materialized only once.** Each media Task is pointed to a unique materializer by the registry. Replaying the same Task/result must be idempotent. The Task result is a handover input, not a secondary domain database.
*   **TL-22 — If the execution plane is unavailable, submission fails closed.** If execution cannot be confirmed as durably accepted, the caller must not claim the Task has been submitted. Fire-and-forget, side-channel queues, or periodic scanning for fallback are prohibited.
*   **TL-23 — Failure, retry, and cancellation are three distinct facts.** When retries are still possible, only "retrying" is projected. Final failure only persists native evidence, product explanation, context, and recovery facts as a single `FailureRecord`. The Task is the sole owner of this fact. Resource only saves the lifecycle and reads failure via the current `taskId`. User cancellation only writes "canceled," and the failure must be empty. Public exports can only project allow-list details; consumers must not infer status from messages.
*   **TL-24 — Workers only execute frozen plans.** The payload carries the planner-validated model, canonical parameters, and precise Resource version. Handlers do not read current project configurations, do not supplement capability defaults, do not change models, and do not silently discard frozen fields.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:14-46]()

## Authoritative Entry Points

The core components governing the async task lifecycle are located in the following areas:

*   **Task Definition, Registry, and Atomic Creation:** `src/lib/task/**`
*   **Execution Scheduling and Workflow/Activity:** `src/lib/temporal/**`
*   **Provider Submission Fence:** `src/lib/task/provider-invocation.ts`
*   **Terminal State and Materialization:** `src/lib/task/terminal/**`, `src/lib/workspace-resource/task-materializer.ts`

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:48-52]()

## Task Lifecycle Overview

The following diagram illustrates the high-level flow of an asynchronous task, from submission to its terminal state.

```mermaid
graph TD
    subgraph "Client/API"
        A[Task Submission] --> B{Validate & Freeze Billing}
    end

    subgraph "Database (MySQL)"
        B --> C[Create Task Record]
        C --> D[Create Pending Resource/FollowUp]
        D -- "Transactional Commit" --> E[Task Created]
    end

    subgraph "Temporal Workflow"
        E --> F(Schedule Workflow)
        F --> G(Workflow Execution)
        G -- "Activity Invocation" --> H[Provider Invocation Fence]
    end

    subgraph "Provider Gateway"
        H --> I{Provider Call (Idempotent)}
        I -- "Success/Failure" --> J[Provider Response]
    end

    subgraph "Temporal Activity"
        J --> K[Process Provider Response]
        K -- "Checkpoint" --> L[Update Task State]
    end

    subgraph "Database (MySQL)"
        L --> M[Terminal Writer]
        M -- "Transactional Commit" --> N[Update Task Final State]
        N --> O[Materialize Resource/Lineage]
        N --> P[Settle Billing]
        N --> Q[Update FollowUp Members]
    end

    subgraph "Client/API"
        N --> R[Notify Client]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
```
Title: "Async Task High-Level Flow"

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:14-46]()

## Task Submission and Atomic Creation

Task submission begins with a single transactional entry point. This ensures that all related entities—task records, billing freezes, pending resources, and follow-up members—are created and committed atomically. Only after a successful commit is the task scheduled for execution. This prevents partial states and ensures data consistency.

The core logic for task definition, registration, and atomic creation resides in `src/lib/task/**`.

```mermaid
graph TD
    subgraph "Client Request"
        A[API Call: Create Task]
    end

    subgraph "Application Layer"
        A --> B{Validate Task Request}
        B --> C{Freeze Billing Credits}
        C --> D{Prepare Task Data}
        D --> E{Prepare Pending Resources}
        E --> F{Prepare FollowUp Members}
    end

    subgraph "Database Transaction (Prisma)"
        F -- "Start Transaction" --> G[Create Task Record]
        G --> H[Create Pending Workspace Resources]
        H --> I[Create FollowUp Records]
        I -- "Commit Transaction" --> J[Task Created & Persisted]
        J -- "On Failure: Rollback" --> K[Transaction Rolled Back]
    end

    subgraph "Temporal Scheduling"
        J --> L(Schedule Temporal Workflow)
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Title: "Task Submission and Atomic Creation Flow"

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:14-18]()
- `src/lib/task/**`

## Provider Idempotency and Invocation Fence

The system employs a robust idempotency fence for provider invocations, managed by `src/lib/task/provider-invocation.ts`. This ensures that external provider calls are not duplicated unnecessarily and that billing is accurate. The ledger records the logical identity, input fingerprint, route, external ID, and result of each invocation. Re-submission to a provider is only permitted if the previous attempt was explicitly unaccepted or if the provider natively supports idempotent retries with the same identity. If the outcome of a provider call is ambiguous, `outcome_unknown` is recorded, and automatic submission ceases.

Billing handlers are critical here; they must consult the ledger to determine the *actually accepted route* from the provider, rather than relying on the primary model specified in the initial request. This ensures that the final state and provenance are correctly recorded, adhering to invariant TL-08.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:26-30]()
- `src/lib/task/provider-invocation.ts`

## Execution Checkpoints and Terminal Outbox

During task execution, checkpoints are established to track progress and enable recovery. The final state of a task, including billing settlement, resource materialization, lineage updates, and follow-up member updates, is handled by a unique terminal writer. This process is transactional, ensuring atomicity.

The `src/lib/task/terminal/**` module and `src/lib/workspace-resource/task-materializer.ts` are responsible for managing the terminal state and materializing results. A key invariant (TL-09) states that the terminal writer is unique, and exact replay of a task should yield the same receipt. Long-running activities do not directly write the final state; instead, they report back to the workflow, which then orchestrates the terminal writer.

Crucially, once a handler result checkpoint is committed, it takes precedence over any subsequent cancellation requests (TL-10). This means a task's final state cannot be reopened, and provider compensation can only be triggered by a committed canceled receipt.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:31-34]()
- [docs/architecture/modules/async-task-lifecycle.md:51-52]()
- `src/lib/task/terminal/**`
- `src/lib/workspace-resource/task-materializer.ts`

## Handlers for Workspace-Resource Image/Video/Voice/Audio

The platform supports various media types, each with specific handlers for task execution and materialization. These handlers are responsible for interacting with AI providers to generate or process media and then materializing the results into workspace resources.

*   **Image & Video Production:** `src/lib/image-generation`, `src/lib/video-generation`, `src/lib/video-compose`. These modules handle image and video task processing, including video merging, composition, ratio policies, and managing edit scripts and video groups within the schema.
*   **Audio Production (Music, Voice, Mixing):** `src/lib/music`, `src/lib/voice`. These modules manage audio artifacts and their handlers, integrating with providers like ElevenLabs, Fal, and Google. They also support music direction skills and deterministic mixing.

A critical lesson learned (from `docs/architecture/modules/async-task-lifecycle.md:56-57`) is that all charged media types (image, video, music, voice) must consistently use the same handover entry point and read the *actual accepted route* from the ledger for billing. Previously, some media types incorrectly relied on the primary model specified in the request, leading to discrepancies.

The `src/lib/workspace-resource/task-materializer.ts` plays a central role in ensuring that the results of these media tasks are correctly materialized into the workspace resource tree. Each media task type is mapped to a unique materializer via the registry (TL-16), ensuring idempotent result materialization.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:35-38]()
- [docs/architecture/modules/async-task-lifecycle.md:56-57]()
- `src/lib/image-generation`
- `src/lib/video-generation`
- `src/lib/video-compose`
- `src/lib/music`
- `src/lib/voice`
- `src/lib/workspace-resource/task-materializer.ts`

## Tests and Integration

The robustness of the async task lifecycle is validated through comprehensive integration tests, particularly within `tests/integration/task`. These tests cover various scenarios, including task submission, retry mechanisms, provider interactions, and terminal state handling.

Specific areas of testing include:

*   **Retry Progress:** Ensuring that retry progress activities are correctly registered and that auxiliary projections do not indefinitely block external tasks (from `docs/architecture/modules/async-task-lifecycle.md:70-71`).
*   **Concurrency and Race Conditions:** Addressing issues like race conditions between cancellation and completion, ensuring that "committed results take precedence" (TL-10) is upheld even with transport changes (from `docs/architecture/modules/async-task-lifecycle.md:60-62`).
*   **Failure Handling:** Verifying that failures and cancellations consume only the registry, target, and canonical error, while full payloads are reserved for successful paths (from `docs/architecture/modules/async-task-lifecycle.md:65-68`). Also, ensuring that `FailureRecord` ownership and projection via `taskId` are correct (TL-23) (from `docs/architecture/modules/async-task-lifecycle.md:69-70`).
*   **Provider Integration:** Testing provider idempotency and ensuring that actual accepted routes are used for billing (TL-08) (from `docs/architecture/modules/async-task-lifecycle.md:56-57`).

Sources:
- `tests/integration/task`
- [docs/architecture/modules/async-task-lifecycle.md:56-73]()

---

# Page: Worker Rollout & Production Operations

# Worker Rollout & Production Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docker-publish.yml
- docs/architecture/modules/codex-runtime-rollout.md
- docs/architecture/modules/production-operations.md

</details>



This page details the strategies and mechanisms for deploying and managing Temporal workers and the Codex creative runtime in a production environment. It covers blue/green deployment patterns for Temporal workers, the `scripts/temporal/worker-rollout.sh` script, the use of immutable image digests and build IDs for reliable deployments, the management of Codex runtime containers, and the governance of host caches and database backups. The goal is to ensure robust, predictable, and safe production operations.

## Immutable Image Digests and Build IDs

Production deployments rely on immutable image digests and build IDs to guarantee that the exact same code that passed CI/CD tests is deployed. This prevents issues arising from mutable tags or unexpected changes in the build environment. The CI/CD pipeline, specifically the `docker-publish.yml` workflow, is responsible for building and pushing Docker images with unique digests.

The `docker-publish.yml` workflow builds two primary images:
1.  `ghcr.io/waooai/waoowaoo`: The main application image, built from `Dockerfile`.
2.  `ghcr.io/waooai/waoowaoo-codex-runtime`: The isolated Codex creative runtime image, built from `Dockerfile.codex-runtime`.

During the build process, Docker metadata actions extract tags based on branches, semantic versioning, and SHA hashes. The `build-push-action` then builds and pushes these images to the GitHub Container Registry, recording the immutable image digest in the GitHub step summary. This digest serves as the definitive identifier for the deployed artifact.

```mermaid
graph TD
    subgraph "CI/CD Workflow (.github/workflows/docker-publish.yml)"
        A[Push to main/tags] --> B{Build & Push Docker Image};
        B --> C{Checkout Code};
        C --> D{Login to Registry};
        D --> E[Extract Image Metadata];
        E --> F[Set up Buildx];
        F --> G{Build & Push Image};
        G -- "Image: ghcr.io/waooai/waoowaoo" --> H[Dockerfile];
        G -- "Image: ghcr.io/waooai/waoowaoo-codex-runtime" --> I[Dockerfile.codex-runtime];
        G --> J[Record Immutable Digest];
    end

    subgraph "Production Deployment"
        K[Deployment System] --> L{Pull Image by Digest};
        L --> M[Run Application/Codex Runtime];
    end

    J -- "Immutable Digest" --> L;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Immutable Image Build and Push Process**
Sources: [.github/workflows/docker-publish.yml:1-76]()

The principle of "only publish verified immutable identities" (PO-01) is a core invariant, ensuring that production deployments always consume precise source identities verified by CI [docs/architecture/modules/production-operations.md:14-17]().

## Blue/Green Temporal Worker Slots

Temporal worker rollouts employ a blue/green strategy to ensure zero-downtime deployments and safe transitions between worker versions. This involves routing new tasks to new worker versions while allowing old workers to gracefully drain their existing work.

The `scripts/temporal/worker-rollout.sh` script is the authoritative entry point for managing worker version routing and draining [docs/architecture/modules/production-operations.md:36](). The process ensures that new workers become the sole consumers of new tasks, and old workers are only stopped after they have completed all in-flight work. Forced deletion of old workers is prohibited if they still have execution facts [docs/architecture/modules/production-operations.md:20-23]().

This strategy adheres to the "Worker version switching must drain" (PO-02) invariant [docs/architecture/modules/production-operations.md:18-23]().

```mermaid
graph TD
    subgraph "Temporal Worker Rollout"
        A[New Code Commit] --> B{CI/CD Build & Push New Worker Image};
        B --> C[New Worker Version (Green)];
        C -- "Starts with new Task Queue" --> D[Temporal Task Queue Router];
        D -- "New Tasks" --> C;
        E[Old Worker Version (Blue)] -- "Continues processing existing tasks" --> F[Temporal Workflow Executions];
        D -- "Old Tasks" --> E;
        C -- "Registers with Temporal" --> G[Temporal Service];
        E -- "Registers with Temporal" --> G;
        H[scripts/temporal/worker-rollout.sh] -- "Updates Task Queue Routing" --> D;
        H -- "Monitors Old Worker Draining" --> E;
        E -- "Drains all tasks" --> I[Old Worker Stops];
        I -- "Old Worker Unregistered" --> G;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#9f9,stroke:#333,stroke-width:2px
    style E fill:#f99,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Blue/Green Temporal Worker Rollout**
Sources: [scripts/temporal/worker-rollout.sh](), [docs/architecture/modules/production-operations.md:20-23]()

## Codex Runtime Container Management

The Codex creative runtime operates within isolated Docker containers, providing a secure and resource-constrained environment for AI agent execution. The management of these containers is critical for both security and operational stability.

Key invariants for Codex runtime management include:
*   **Unique Runtime (CRR-01)**: At most one runtime session per active `(userId, projectId)` and at most one active turn per project [docs/architecture/modules/codex-runtime-rollout.md:18-19]().
*   **Adapter Isolation (CRR-02)**: UI, routes, and business services interact with the runtime only through the `AssistantRuntime` adapter [docs/architecture/modules/codex-runtime-rollout.md:20-23]().
*   **Two-Layer Isolation (CRR-03)**: Production multi-tenant drivers must be containers with CPU, memory, PID, disk, and network limits. The Codex inner sandbox provides defense-in-depth. Production must not automatically degrade to local processes [docs/architecture/modules/codex-runtime-rollout.md:24-28]().
*   **WorkspaceResource as Project Fact (CRR-04)**: The runtime only materializes empty scratch, fixed configurations, and read-only mounted agent skills. It does not materialize project files or capture files at the end of a turn. Project production facts are directly appended by the server [docs/architecture/modules/codex-runtime-rollout.md:29-34]().
*   **Scratch has no Persistence (CRR-05)**: Runtime can create temporary files, but these are not observed, uploaded, or mapped as resources. Persistent content must explicitly call business operations [docs/architecture/modules/codex-runtime-rollout.md:35-38]().
*   **Idle can Stop (CRR-08)**: If there are no active turns, the runtime can be stopped, and scratch deleted. Persistent Codex home is always in persistent storage, not relying on completion or checkpoint callbacks for persistence [docs/architecture/modules/codex-runtime-rollout.md:50-53]().

The `src/lib/codex-runtime/docker-runtime-container.ts` module is responsible for dynamic runtime container boundaries [docs/architecture/modules/production-operations.md:38](). The `Dockerfile.codex-runtime` defines the container image itself [docs/architecture/modules/codex-runtime-rollout.md:79]().

```mermaid
graph TD
    subgraph "Codex Creative Runtime Architecture"
        A[User Request] --> B(AssistantRuntime Adapter);
        B --> C{Runtime Session Manager};
        C -- "Manages Placement, Ownership, Idle" --> D[Codex Runtime Container];
        D -- "Isolated Environment" --> E[Codex Sandbox];
        E -- "Read-only Mount" --> F[Agent Skills];
        E -- "Temporary Storage" --> G[Scratch Workspace];
        D -- "Container Definition" --> H[Dockerfile.codex-runtime];
        D -- "Container Management" --> I[src/lib/codex-runtime/docker-runtime-container.ts];
        E -- "Business Operations" --> J[Waoo Backend Services];
        J -- "Persists Project Facts" --> K[WorkspaceResource Database];
        C -- "Persistence" --> L[src/lib/assistant-runtime/persistence.ts];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#9f9,stroke:#333,stroke-width:2px
    style E fill:#f99,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Codex Creative Runtime Management**
Sources: [docs/architecture/modules/codex-runtime-rollout.md:18-53](), [src/lib/codex-runtime/runtime-adapter.ts](), [src/lib/codex-runtime/runtime-session-manager.ts](), [src/lib/codex-runtime/docker-runtime-container.ts](), [Dockerfile.codex-runtime](), [src/lib/assistant-runtime/persistence.ts]()

## Host Cache and Database Backup Governance

Host cache and database backup governance are critical for data integrity and recovery. The system adheres to strict invariants to prevent data loss and ensure reliable recovery.

Key invariants include:
*   **Cleaning does not own business volumes (PO-04)**: Automated maintenance can only delete explicitly categorized rebuildable caches, non-in-use images, and bounded logs. Persistent volumes, currently running digests, and retained rollback digests are excluded from cleaning. Execution must be refused if the target identity or in-use status cannot be proven [docs/architecture/modules/production-operations.md:24-28]().
*   **Database log cleaning requires verified backups (PO-05)**: Binlog retention is managed solely by the database maintenance entry point. Logs beyond the retention window can only be deleted after a new backup is fully generated and integrity-verified. Backup failures must not proceed with log cleaning [docs/architecture/modules/production-operations.md:29-32]().
*   **Bounded logs for long-lived processes (PO-06)**: Compose services, dynamic runtimes, and local registries must use bounded log policies. New container entry points bypassing Compose must declare equivalent boundaries [docs/architecture/modules/production-operations.md:33-35]().

The `ee/ops/systemd/**` directory contains scripts for periodic maintenance scheduling [docs/architecture/modules/production-operations.md:39]().

```mermaid
graph TD
    subgraph "Host Cache & Database Backup Governance"
        A[Automated Maintenance] --> B{Identify Cleanable Items};
        B -- "Rebuildable Caches" --> C[Delete Cache];
        B -- "Non-in-use Images" --> D[Delete Image];
        B -- "Bounded Logs" --> E[Rotate/Delete Logs];
        B -- "Persistent Volumes" --> F{Refuse Deletion};
        B -- "Running Digests" --> F;
        B -- "Rollback Digests" --> F;

        G[Database Binlog Retention] --> H{New Backup Generated};
        H -- "Integrity Verified" --> I[Delete Old Binlogs];
        H -- "Backup Failed" --> J{Refuse Log Deletion};
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#9f9,stroke:#333,stroke-width:2px
    style D fill:#9f9,stroke:#333,stroke-width:2px
    style E fill:#9f9,stroke:#333,stroke-width:2px
    style F fill:#f99,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#9f9,stroke:#333,stroke-width:2px
    style J fill:#f99,stroke:#333,stroke-width:2px
```
**Diagram: Host Cache and Database Backup Governance**
Sources: [docs/architecture/modules/production-operations.md:24-35](), [ee/ops/systemd]()

---

# Page: Operations Layer & Plan Contract

# Operations Layer & Plan Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/ai-prompt-output-contract.md
- docs/architecture/modules/billing-approval.md
- docs/architecture/modules/workspace-resource.md

</details>



This page details the Operations layer, a critical component of the waoowaoo platform responsible for defining, planning, and executing all agent-driven and user-initiated actions that modify the system state or incur costs. It covers the `define-operation` mechanism, the operation registry, domain-specific operations, the `OperationPlan` contract, snapshotting and revalidation, write authority, durable dispatch, mutation receipts, and the production tool schema exposed to the agent.

## Purpose and Scope

The Operations layer provides a structured and auditable way to perform actions within the system. It ensures that all significant actions, especially those involving AI model invocations, resource modifications, or billing, are properly planned, quoted, approved, and executed. This layer acts as a bridge between the agent's high-level intentions and the concrete, billable, and state-changing actions performed by the backend.

## Core Concepts

### `define-operation` and Operation Registry

All state-changing actions that can be initiated by an agent or user are formally defined using the `define-operation` utility. This utility registers an operation with a unique `operationId`, specifies its input and output schemas, and links it to its corresponding planning and execution logic. The operation registry serves as a central catalog of all available actions.

The `defineOperation` function [src/lib/operations/define-operation.ts:13]() takes an `OperationDefinition` object, which includes:
*   `operationId`: A unique identifier for the operation (e.g., `create_image`, `save_project_document`).
*   `inputSchema`: A Zod schema defining the expected input payload for the operation.
*   `outputSchema`: A Zod schema defining the expected output payload.
*   `planner`: A function responsible for generating an `OperationPlan` from the input.
*   `executor`: A function responsible for executing the operation based on an approved `OperationPlan`.

This structured definition ensures type safety and consistency across the system.

**Sources:** [src/lib/operations/define-operation.ts:13]()

### Domains and Domain-Specific Operations

Operations are organized into logical domains, reflecting different functional areas of the platform. Examples include:
*   **`image-generation`**: Operations related to generating images.
*   **`video-generation`**: Operations for video creation and manipulation.
*   **`workspace-resource`**: Operations for managing project resources (e.g., creating folders, saving documents).

Each domain typically has its own set of `define-operation` calls and associated planners/executors. For instance, `src/lib/image-generation/operations.ts` defines image-related operations.

**Sources:** [src/lib/image-generation/operations.ts]()

### Natural Language to Code Entity Space: Operations Layer
The following diagram illustrates how natural language concepts map to the code entities within the Operations layer.

Title: Operations Layer Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Generate an image'"]
        B["'Save a document'"]
        C["'Create a video'"]
    end

    subgraph "Code Entity Space (src/lib/operations/)"
        A --> Op1["defineOperation('create_image')"]
        B --> Op2["defineOperation('save_project_document')"]
        C --> Op3["defineOperation('create_video')"]

        Op1 --> P1["imageGenerationPlanner"]
        Op1 --> E1["imageGenerationExecutor"]

        Op2 --> P2["documentSavePlanner"]
        Op2 --> E2["documentSaveExecutor"]

        Op3 --> P3["videoGenerationPlanner"]
        Op3 --> E3["videoGenerationExecutor"]
    end

    subgraph "Core Operations Components"
        P1 & P2 & P3 --> Plan["OperationPlan"]
        E1 & E2 & E3 --> Task["Task Creation"]
        Plan --> Snapshot["OperationPlanSnapshot"]
    end
```
**Sources:** [src/lib/operations/define-operation.ts:13](), [src/lib/image-generation/operations.ts](), [src/lib/workspace-resource/operations.ts](), [src/lib/video-generation/operations.ts]()

## Operation Plan Contract

The `OperationPlan` is a central artifact in the Operations layer. It represents a proposed action, including its estimated cost, required approvals, and the exact parameters that will be used for execution.

### `OperationPlanSnapshot` and Revalidation

Before any billable or state-changing operation can proceed, an `OperationPlanSnapshot` is created. This snapshot is an immutable record of the `OperationPlan` at the time of its creation, including the input parameters, derived costs, and any resource references (`resourceId + contentVersion`). This ensures that the execution always matches the approved plan, even if underlying data changes.

The `OperationPlanSnapshot` is crucial for the billing and approval process (BA-03) [docs/architecture/modules/billing-approval.md:33-34](). It freezes the actual read resource IDs, content versions, paths, operation revision, model parameters, server-derived placement, and quote. The execution of the plan is tied directly to this snapshot, preventing any second freezing of data.

Revalidation (`operation-plan-revalidation.ts`) occurs before execution to ensure that the conditions under which the snapshot was created are still valid. This might involve checking resource ownership, current project state, or capability availability.

**Sources:** [src/lib/operations/planning.ts](), [src/lib/operations/operation-plan-snapshot.ts](), [src/lib/operations/operation-plan-revalidation.ts](), [docs/architecture/modules/billing-approval.md:33-34]()

### Write Authority

The Operations layer strictly enforces write authority. Only specific, authorized components can initiate state changes. For example, the main agent is the sole writer of various professional JSON outputs (APO-05) [docs/architecture/modules/ai-prompt-output-contract.md:26-28](). This prevents unauthorized modifications and ensures that all changes are channeled through the defined operation contracts.

The `WorkspaceResource` persistence is also tightly controlled, with only three business entry points allowed to write to `Resource`, `Version`, or `Lineage` [docs/architecture/modules/workspace-resource.md:83-90]().

**Sources:** [docs/architecture/modules/ai-prompt-output-contract.md:26-28](), [docs/architecture/modules/workspace-resource.md:83-90]()

### Durable Dispatch

Once an `OperationPlan` is approved, it is durably dispatched for execution. This typically involves creating a Temporal Task, which ensures that the operation will eventually complete, even in the face of system failures. The `approved-plan-submitter.ts` and `transactional-create.ts` modules are responsible for the atomic submission of tasks based on approved plans (BA-06) [docs/architecture/modules/billing-approval.md:39-40]().

The system ensures that submission is idempotent: replaying the same request identity, snapshot, and execution identity returns the same task or batch, preventing duplicate charges (BA-06) [docs/architecture/modules/billing-approval.md:39-40]().

**Sources:** [src/lib/task/approved-plan-submitter.ts](), [src/lib/task/transactional-create.ts](), [docs/architecture/modules/billing-approval.md:39-40]()

### Mutation Receipts

Upon successful execution of an operation, a "mutation receipt" is generated. This receipt serves as an auditable record of the state change, including the `operationId`, the `OperationPlanSnapshot` used, the resulting resource IDs, and any associated billing information. These receipts are crucial for auditing, debugging, and ensuring data integrity.

### Production Tool Schema Exposed to the Agent

The agent interacts with the Operations layer through a set of "production tools." These tools are essentially wrappers around `define-operation` calls, exposing a simplified schema to the agent. The `src/lib/operations/production-tool-schema.ts` module defines these schemas, ensuring that the agent's requests conform to the expected input for each operation.

The `wao-mcp/contracts.ts` also plays a role in defining these contracts, ensuring consistency between the agent's understanding of available tools and the backend's operational definitions.

**Sources:** [src/lib/operations/production-tool-schema.ts](), [wao-mcp/contracts.ts]()

## Data Flow and Execution Sequence

Title: Operation Execution Data Flow
```mermaid
sequenceDiagram
    participant A as "Agent/User"
    participant UI as "Frontend UI"
    participant OL as "Operations Layer"
    participant P as "Planner"
    participant OPS as "OperationPlanSnapshot"
    participant B as "Billing Service"
    participant AP as "Approval Service"
    participant E as "Executor"
    participant T as "Temporal Task"
    participant DB as "Database"

    A->>OL: "Initiate Operation (e.g., create_image)"
    OL->>P: "Call Planner(operationId, input)"
    P->>OPS: "Generate OperationPlanSnapshot (quote, params)"
    OPS-->>OL: "OperationPlanSnapshot"
    OL->>B: "Check Budget/Quote"
    B-->>OL: "Quote Status"
    OL->>UI: "Present Plan for Approval"
    UI->>AP: "User Approves Plan"
    AP-->>OL: "Approval Grant"
    OL->>E: "Call Executor(approvedPlanSnapshot)"
    E->>T: "Dispatch Durable Task"
    T->>DB: "Perform State Changes"
    T->>B: "Record Final Cost"
    DB-->>T: "Mutation Receipt"
    T-->>E: "Execution Result"
    E-->>OL: "Mutation Receipt"
    OL-->>UI: "Operation Completed / Receipt"
```
**Sources:** [src/lib/operations/define-operation.ts:13](), [src/lib/operations/planning.ts](), [src/lib/operations/operation-plan-snapshot.ts](), [src/lib/operations/operation-plan-revalidation.ts](), [src/lib/task/approved-plan-submitter.ts](), [src/lib/task/transactional-create.ts](), [docs/architecture/modules/billing-approval.md:33-40]()

---

# Page: Failure Governance & Retry

# Failure Governance & Retry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/failure-governance.md

</details>



This page details the system's approach to handling failures, ensuring robust error reporting, and managing retry mechanisms. It covers the core principles of failure governance, the implementation of error handling and retry logic, and the diagnostic tools available. The primary goal is to preserve native failure evidence, prevent premature loss of diagnostic facts, and ensure that retry decisions are based on the inherent properties of operations rather than generalized error codes.

## Principles of Failure Governance

The system adheres to a strict set of invariants to manage failures effectively, as outlined in the architecture documentation [docs/architecture/modules/failure-governance.md:1-33](). These principles prioritize the preservation of raw failure data and a clear separation between diagnostic evidence and user-facing explanations.

*   **FG-01 — Native evidence is the fact of failure.** Any captured failure must be recorded as a versioned `FailureRecord` [docs/architecture/modules/failure-governance.md:12-17](). This record must contain sanitized, bounded native `name`, `message`, `code`, `status`, `request id`, `metadata`, and `cause`. Subsequent processing can only add context, explanations, and recovery facts, never overwriting the original evidence with unified codes or wrapped messages. Each registered `Provider` must declare a `failure capability` with the same identity. HTTP response bodies and retry fetches must only enter this capability through a unified, bounded entry point.
*   **FG-02 — Product explanations do not adjudicate retries.** Canonical codes and details are solely for i18n, public status, and user actions [docs/architecture/modules/failure-governance.md:18-20](). Unknown exceptions can be explained as `INTERNAL_ERROR` but must not be classified as a permanent `Provider` rejection based on this. Automatic retry functions must not use product error codes, categories, or retryable flags as input.
*   **FG-03 — The operation registry is the sole retry adjudicator.** Any external action allowing automatic retries must select a closed `operation identity` [docs/architecture/modules/failure-governance.md:21-25](). Undeclared actions are forbidden from retrying by default. The registry exclusively declares the number of retries per attempt, idempotent semantics, side effects on failure, and `Task` recovery permissions. Callers must not pass retry counts or custom `shouldRetry` logic. If a `Provider`'s submission result is unknown, re-submission is always forbidden. Writes of objects with the same key and content can be safely retried. If a nested action within a composite action declares a stricter operation (e.g., an unsafe redirect during download), the outer action must not relax its retry permissions.
*   **FG-04 — Projections do not establish secondary facts.** `Task`/`Turn` remains the persistent owner of failures [docs/architecture/modules/failure-governance.md:26-30](). Each `Provider` attempt's primary `FailureRecord` must be written to the owner's `attempt ledger` before being handed to the `Runtime` or final projector in its terminal state. Retries must not overwrite earlier attempts. `Temporal`, `checkpoint`, `API`, `Workspace`, and `Assistant` only pass or project this fact. The final `Turn` can only reference the source attempt corresponding to its terminal state, not create a secondary `Provider` failure from a `Runtime` wrapped error.
*   **FG-05 — Bypasses must result in machine failure.** Type requirements mandate that each `retry`/`fetch` call selects an `operation` [docs/architecture/modules/failure-governance.md:31-33](). CI conformance exhaustively checks the registry and rejects missing `failure capability`, raw `Provider` response body parsers, generic retrying fetches, unbound external `catch` blocks, old `failure class` instances, caller policies, storage allowlists, v1 codecs, and `Provider` code authorizing retries. Documentation or review reminders are not considered boundaries.

Sources:
* [docs/architecture/modules/failure-governance.md:1-33]()

## Error Handling and `FailureRecord`

The system centralizes error handling through the `src/lib/errors` module, which defines the `FailureRecord` structure and related utilities. This ensures that all failures, especially those from external providers, are captured consistently and comprehensively.

The `FailureRecord` is a versioned structure designed to store the native evidence of a failure. It includes fields like `name`, `message`, `code`, `status`, `requestId`, `metadata`, and `cause` [docs/architecture/modules/failure-governance.md:12-17](). This rich set of data allows for detailed diagnostics without losing the original context of the error.

```typescript
// src/lib/errors/types.ts
export type FailureRecord = {
  // ... (versioning and common fields)
  name: string;
  message: string;
  code?: string;
  status?: number;
  requestId?: string;
  metadata?: Record<string, unknown>;
  cause?: FailureRecord; // Nested cause for chained errors
  // ... (provider-specific fields)
};
```

The `src/lib/errors` module provides functions to create and manipulate `FailureRecord` instances, ensuring that the invariants like FG-01 are upheld. For example, `toFailureRecord` [src/lib/errors/index.ts:10-10]() is a key function that converts various error types into a standardized `FailureRecord`.

### Provider Failure Normalization

External AI providers often return errors in diverse formats. The `src/lib/ai-providers/failure.ts` module is responsible for normalizing these disparate error responses into the canonical `FailureRecord` format. This process is critical for maintaining FG-01, ensuring that native evidence is preserved regardless of the provider's specific error structure.

The `normalizeProviderError` function [src/lib/ai-providers/failure.ts:10-10]() is a central component here. It takes a provider-specific error and transforms it into a `FailureRecord`, extracting relevant details like HTTP status codes, error messages, and request IDs.

```typescript
// src/lib/ai-providers/failure.ts
export function normalizeProviderError(
  providerName: string,
  error: unknown,
  options?: NormalizeProviderErrorOptions,
): FailureRecord {
  // ... logic to extract details from various provider error formats
  // e.g., checking for HTTP status, parsing JSON error bodies
  // ...
  return {
    // ... populated FailureRecord
  };
}
```

This normalization ensures that downstream systems, such as the retry mechanism or diagnostic tools, always operate on a consistent and rich error object.

Sources:
* [docs/architecture/modules/failure-governance.md:12-17]()
* [docs/architecture/modules/failure-governance.md:36]()
* [src/lib/ai-providers/failure.ts:10-10]()
* [src/lib/errors/index.ts:10-10]()
* [src/lib/errors/types.ts:2-10]()

## Retry Mechanism

The system's retry mechanism is governed by the `src/lib/retry` module and strictly adheres to the principles laid out in FG-03. Retries are not based on generic error codes but on the explicit `operation identity` declared in the `external-operation registry`.

### External Operation Registry

The `src/lib/external-operation/registry.ts` file defines the `ExternalOperationRegistry`, which is the single source of truth for retry adjudication [docs/architecture/modules/failure-governance.md:21-25](). Each external operation that can be retried must be explicitly registered here. The registry entry for an operation specifies:

*   **`idempotency`**: Whether the operation is idempotent, which is crucial for safe retries.
*   **`maxAttempts`**: The maximum number of times an operation can be retried.
*   **`sideEffects`**: Any known side effects of the operation on failure.
*   **`retryPolicy`**: Specific conditions under which a retry is allowed.

```typescript
// src/lib/external-operation/registry.ts
export const ExternalOperationRegistry = {
  "ai.chat.completion": {
    idempotency: "safe-to-retry", // Example: can be retried safely
    maxAttempts: 3,
    sideEffects: "none",
    retryPolicy: (failure: FailureRecord) => {
      // Custom logic based on native failure evidence, not product codes
      return failure.status === 429 || failure.status >= 500;
    },
  },
  "storage.upload": {
    idempotency: "safe-to-retry-same-content", // Only if content is identical
    maxAttempts: 5,
    sideEffects: "none",
    retryPolicy: (failure: FailureRecord) => {
      return failure.status === 408 || failure.status >= 500;
    },
  },
  // ... other operations
} as const;

export type ExternalOperationId = keyof typeof ExternalOperationRegistry;
```

This explicit registration ensures that retry decisions are deterministic and aligned with the operational semantics, preventing unintended consequences from automatic retries.

### `retryWithPolicy` Function

The `src/lib/retry/index.ts` module provides the `retryWithPolicy` function, which is the unified entry point for executing retriable operations [docs/architecture/modules/failure-governance.md:38](). This function takes an `ExternalOperationId` and a function to execute, applying the retry policy defined in the registry.

```typescript
// src/lib/retry/index.ts
export async function retryWithPolicy<T>(
  operationId: ExternalOperationId,
  fn: (attempt: number) => Promise<T>,
  options?: RetryOptions,
): Promise<T> {
  const policy = ExternalOperationRegistry[operationId];
  if (!policy) {
    throw new Error(`Operation ${operationId} not found in registry.`);
  }

  let attempt = 0;
  while (attempt < policy.maxAttempts) {
    try {
      return await fn(attempt);
    } catch (error) {
      const failure = toFailureRecord(error);
      if (!policy.retryPolicy(failure)) {
        throw error; // Not retryable based on policy
      }
      attempt++;
      // ... exponential backoff or other delay logic
    }
  }
  throw new Error(`Operation ${operationId} failed after ${policy.maxAttempts} attempts.`);
}
```

This function encapsulates the retry logic, including attempt counting, applying the `retryPolicy` from the registry, and handling backoff. Crucially, it uses the `FailureRecord` as input to the `retryPolicy`, adhering to FG-02.

### Retry Flow

The following diagram illustrates the flow of an operation through the retry mechanism:

```mermaid
graph TD
    A["Call `retryWithPolicy(operationId, fn)`"] --> B{"Get `policy` from `ExternalOperationRegistry[operationId]`"};
    B -- "Policy found" --> C{{"Execute `fn(attempt)`"}};
    C -- "Success" --> D["Return result"];
    C -- "Failure" --> E["Catch `error`"];
    E --> F["`toFailureRecord(error)`"];
    F --> G{"`policy.retryPolicy(failure)`"};
    G -- "True (retryable)" --> H{"Increment `attempt`"};
    H -- "`attempt < policy.maxAttempts`" --> C;
    H -- "`attempt >= policy.maxAttempts`" --> I["Throw `MaxAttemptsExceededError`"];
    G -- "False (not retryable)" --> J["Throw original `error`"];
    B -- "Policy not found" --> K["Throw `OperationNotFoundInRegistryError`"];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: `retryWithPolicy` Execution Flow**

Sources:
* [docs/architecture/modules/failure-governance.md:21-25]()
* [docs/architecture/modules/failure-governance.md:37]()
* [docs/architecture/modules/failure-governance.md:38]()
* [src/lib/external-operation/registry.ts:1-26]()
* [src/lib/retry/index.ts:1-12]()

## Failure Record V2 and Replay Adjudication

The evolution to `FailureRecord` v2 was driven by lessons learned from `FailureRecord` v1, which incorrectly treated `code`/`message` as facts, leading to loss of diagnostic information and incorrect retry decisions [docs/architecture/modules/failure-governance.md:46-49](). V2 mandates native evidence and ensures retry functions do not accept error codes.

Replay adjudication is strictly controlled by the `ExternalOperationRegistry` [docs/architecture/modules/failure-governance.md:21-25](). This means that the decision to retry or replay an operation is based on its declared `idempotency` and `retryPolicy`, not on a generalized `retryable` flag or product error code. This prevents situations where an unknown error is incorrectly deemed non-retryable, as happened with `UserNetworkTooSlow` in v1 [docs/architecture/modules/failure-governance.md:46-49]().

The `provider-attempt` ledger [src/lib/codex-model-gateway/provider-attempt.ts:1-1]() plays a crucial role in maintaining the integrity of failure facts (FG-04). Each external `Provider` attempt's `FailureRecord` is recorded in this ledger before being passed to the `Runtime` or final projector. This ensures that retries do not overwrite earlier attempts and that the `Task`/`Turn` remains the definitive owner of the persistent failure history.

```mermaid
graph TD
    A["External Provider Call"] --> B["Capture Raw Error"];
    B --> C["`normalizeProviderError` (src/lib/ai-providers/failure.ts)"];
    C --> D["`FailureRecord` V2"];
    D --> E["Record in `provider-attempt` ledger (src/lib/codex-model-gateway/provider-attempt.ts)"];
    E --> F{"`retryWithPolicy` (src/lib/retry/index.ts)"};
    F -- "Retryable" --> A;
    F -- "Not Retryable" --> G["Propagate `FailureRecord` to `Task`/`Turn` owner"];
    G --> H["`Task`/`Turn` owns persistent failure history"];
    H --> I["Diagnostic Tools (e.g., `diagnose-project`)"];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Failure Record V2 and Replay Adjudication Flow**

Sources:
* [docs/architecture/modules/failure-governance.md:21-25]()
* [docs/architecture/modules/failure-governance.md:46-49]()
* [src/lib/codex-model-gateway/provider-attempt.ts:1-1]()

## Diagnostic Scripts

Several diagnostic scripts are available to help understand and troubleshoot failures, ensuring that the failure governance principles are being upheld.

*   **`diagnose-project`**: This script helps diagnose issues within a specific project. It likely aggregates failure records related to tasks and operations within that project, providing a comprehensive view of errors.
*   **`task-error-stats`**: This script provides statistics on task errors, helping to identify common failure patterns or problematic providers/operations. It would leverage the `FailureRecord` data to categorize and count errors.
*   **`check-failure-governance`**: This is a critical CI conformance script [docs/architecture/modules/failure-governance.md:42]() that enforces the failure governance invariants (FG-05). It checks for:
    *   Missing `failure capability` declarations in `Provider` registrations.
    *   Raw `Provider` response body parsers that bypass `normalizeProviderError`.
    *   Generic retrying fetches that do not use `retryWithPolicy`.
    *   Unbound `catch` blocks that might lose native error evidence.
    *   Usage of old `failure class` instances or caller-defined retry policies.
    *   Any code that authorizes retries without going through the `ExternalOperationRegistry`.

These scripts are essential for maintaining the integrity of the failure governance system and for quickly identifying and resolving issues in production.

Sources:
* [docs/architecture/modules/failure-governance.md:42]()

---

# Page: Architecture Contracts & Check Scripts

# Architecture Contracts & Check Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/verify.yml
- .husky/pre-commit
- .husky/pre-push
- docs/architecture/README.md
- docs/architecture/modules.json

</details>



This page describes the enforceable contract system within the `waoowaoo` codebase. This system includes the `docs/architecture` module routing, the `npm run architecture:impact` command, and a suite of check scripts (`pricing-catalog`, `capability-catalog`, `model-config-contract`, `media-normalization`, `durable-kernel-budget`, `workspace-resource-writer`). These checks are integrated into `pre-commit`/`pre-push` Git hooks and the Continuous Integration (CI) pipeline to prevent architectural drift and ensure adherence to critical invariants.

## The Enforceable Contract System

The `docs/architecture` directory serves as the central repository for architectural contracts. These contracts define "what will not change" across functions and layers, with violations leading to significant consequences such as financial loss, data corruption, or privilege escalation [docs/architecture/README.md:3-4](). The system is designed to be authoritative, with module documents defining the "why" and inviolable semantics, while shared types, registries, policies, and state machines define the machine-executable "what" [docs/architecture/README.md:39-41]().

### `docs/architecture/README.md` Structure

Each module document within `docs/architecture/modules/` follows a fixed four-section structure:
1.  **Why it's designed this way**: Negative decisions and their rationale.
2.  **Invariants**: Constraints whose violation leads to financial, data, or privilege issues.
3.  **Authoritative Entry Point**: The sole writer/arbiter for the module.
4.  **Lessons Learned**: Symptoms, root causes, and current prevention mechanisms for past incidents.

A piece of content is only included if it can be enforced by a check script, is not a mere copy of implementation details, and its violation has severe consequences (money, data, or privilege) [docs/architecture/README.md:48-64]().

**Sources:** [docs/architecture/README.md:3-4](), [docs/architecture/README.md:39-41](), [docs/architecture/README.md:48-64]()

### `docs/architecture/modules.json` Routing and `architecture:impact`

The `docs/architecture/modules.json` file defines the mapping between architectural modules, their documentation, titles, and the `sourcePaths` (files or directories) that fall under their purview [docs/architecture/modules.json:1-369]().

The `npm run architecture:impact` command uses this mapping to help developers identify relevant architectural contracts when modifying code. When provided with a file or directory path, it suggests which architectural modules should be reviewed [docs/architecture/README.md:10-11](). The `--changed` flag allows for reviewing actual changes in the workspace [docs/architecture/README.md:14-15]().

Title: Architecture Module Mapping
```mermaid
graph TD
    A[".ts, .js, .md, .yml files"] --> B["docs/architecture/modules.json"]
    B --> C["Module ID"]
    B --> D["Document Path"]
    B --> E["Source Paths (files/dirs)"]

    subgraph "Example Module Entry"
        C1["id: codex-runtime-rollout"]
        D1["document: docs/architecture/modules/codex-runtime-rollout.md"]
        E1["sourcePaths: src/lib/codex-runtime, Dockerfile.codex-runtime, etc."]
    end

    C --> C1
    D --> D1
    E --> E1

    F["Developer modifies 'src/lib/codex-runtime/runtime-session-manager.ts'"]
    G["npm run architecture:impact -- src/lib/codex-runtime/runtime-session-manager.ts"]
    F --> G
    G --> H["Looks up 'src/lib/codex-runtime' in modules.json"]
    H --> I["Suggests reviewing 'Codex Creative Runtime' (codex-runtime-rollout) module"]
```
**Sources:** [docs/architecture/modules.json:1-369](), [docs/architecture/README.md:10-15]()

## Check Scripts

A set of specialized check scripts enforce specific architectural contracts. These scripts are integrated into the development workflow via Git hooks and CI.

### Git Hooks (`pre-commit`, `pre-push`)

The `.husky/pre-commit` hook runs `npm run security:secrets:staged` to scan for secrets in staged changes [.husky/pre-commit:4]().
The `.husky/pre-push` hook runs `npm run security:secrets:repo` (scanning the entire repository) and `npm run verify:push:local` before pushing changes [.husky/pre-push:4-5]().

**Sources:** [.husky/pre-commit:4](), [.husky/pre-push:4-5]()

### CI Integration (`.github/workflows/verify.yml`)

The main CI workflow, `verify.yml`, executes a comprehensive suite of checks on `push` and `pull_request` events [.github/workflows/verify.yml:8-12](). This includes:
-   `npm run security:secrets:repo`: Repository-wide secret scanning [.github/workflows/verify.yml:66]().
-   `npm run verify:push`: Static verification, which includes running various check scripts [.github/workflows/verify.yml:69]().
-   `npm run test:logic`: Logic tests [.github/workflows/verify.yml:72]().
-   `npm run test:conformance`: Registry conformance tests [.github/workflows/verify.yml:75]().
-   `npm run test:critical`: Critical infrastructure tests [.github/workflows/verify.yml:78]().
-   `npm run test:security`: Browser security tests (for non-PR events) [.github/workflows/verify.yml:85]().

**Sources:** [.github/workflows/verify.yml:8-12](), [.github/workflows/verify.yml:66](), [.github/workflows/verify.yml:69](), [.github/workflows/verify.yml:72](), [.github/workflows/verify.yml:75](), [.github/workflows/verify.yml:78](), [.github/workflows/verify.yml:85]()

### Specific Check Scripts

Several key check scripts enforce critical architectural contracts:

#### 1. `check:pricing-catalog`

This script (`scripts/check-pricing-catalog.ts`) ensures the integrity and coverage of the AI model pricing catalog. It verifies that all models declared in the system have corresponding pricing information and that the pricing structure is consistent. This is crucial for the `billing-approval` module [docs/architecture/modules.json:65-71]().

#### 2. `check:capability-catalog`

This script verifies the consistency and completeness of the AI model capability declarations. It ensures that models correctly declare their supported features, which is vital for model selection and routing.

#### 3. `check:model-config-contract`

This script enforces contracts related to AI model configuration, ensuring that model parameters and settings adhere to predefined standards and constraints.

#### 4. `check:media-normalization`

This script ensures that media handling, especially for images and videos, follows normalization rules. This is critical for consistent processing and storage across different providers and internal systems.

#### 5. `architecture:durable-budget`

This script likely checks the resource budget and constraints related to Temporal durable executions, ensuring that workflows and activities operate within defined limits to prevent resource exhaustion or unexpected costs.

#### 6. `workspace-resource-writer`

This script (or a related check) would enforce contracts around how `Workspace Resource` entities are written and modified, ensuring data integrity, lineage, and placement rules are respected. This is directly related to the `workspace-resource` module [docs/architecture/modules.json:93-120]().

Title: Check Script Integration
```mermaid
graph TD
    subgraph "Developer Workflow"
        A[("Code Changes")] --> B["git add"]
        B --> C["git commit"]
        C -- "pre-commit hook" --> D["npm run security:secrets:staged"]
        D -- "Success" --> E["Commit Created"]
        E --> F["git push"]
        F -- "pre-push hook" --> G["npm run security:secrets:repo"]
        G --> H["npm run verify:push:local"]
        H -- "Success" --> I["Push to Remote"]
    end

    subgraph "CI Pipeline (GitHub Actions)"
        I --> J["verify.yml Triggered"]
        J --> K["npm run security:secrets:repo"]
        J --> L["npm run verify:push"]
        L --> M["Check Scripts (e.g., check:pricing-catalog, check:capability-catalog, check:model-config-contract, check:media-normalization, architecture:durable-budget)"]
        J --> N["npm run test:logic"]
        J --> O["npm run test:conformance"]
        J --> P["npm run test:critical"]
        J --> Q["npm run test:security"]
        M -- "Violation" --> R["CI Failure"]
        M -- "Success" --> S["CI Success"]
    end
```
**Sources:** [.husky/pre-commit:4](), [.husky/pre-push:4-5](), [.github/workflows/verify.yml:66](), [.github/workflows/verify.yml:69](), [docs/architecture/modules.json:65-71](), [docs/architecture/modules.json:93-120]()

---

# Page: AI Assistant & Agent Runtime

# AI Assistant & Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/assistant-run-lifecycle.md
- docs/architecture/modules/codex-runtime-rollout.md

</details>



This section provides a high-level overview of the AI Assistant and Agent Runtime subsystem. It covers the core components that enable AI-driven creative production, including how assistant threads and turns are managed, the isolated environment for creative tasks, the contracts governing instructions and outputs, the definition of creative skills, the integration with production tools, and the hosted web search capabilities. For detailed information on each topic, please refer to the linked child pages.

## Assistant Thread & Turn Lifecycle

The assistant thread and turn lifecycle define how user interactions with the AI agent are managed, persisted, and executed. This includes the model for conversational threads and individual turns, mechanisms for user approvals and interruptions, steering the agent's behavior, and ensuring continuation through checkpoints. The system also incorporates heartbeat and version fences for stability and uses Server-Sent Events (SSE) for real-time updates to the user interface. The product view of conversations is intentionally independent and persistent, serving display and business attribution rather than acting as a model context backup. Model history is solely persisted by the native Codex Thread [docs/architecture/modules/assistant-run-lifecycle.md:11-13]().

For details, see [Assistant Thread & Turn Lifecycle](#3.1).

Sources:
- docs/architecture/modules/assistant-run-lifecycle.md

## Codex Creative Runtime

The Codex Creative Runtime provides an isolated, per-project Docker environment for executing AI agent tasks. This runtime ensures resource limits, workspace synchronization, and secure placement of creative processes. It includes a capability bridge for interacting with external services and uses smoke scripts for validation. The container acts as a tenant and resource boundary, while the Codex inner sandbox provides defense in depth [docs/architecture/modules/codex-runtime-rollout.md:11-12](). The UI and business services interact with the runtime exclusively through an adapter, abstracting away process-level details [docs/architecture/modules/codex-runtime-rollout.md:8-9]().

For details, see [Codex Creative Runtime](#3.2).

```mermaid
graph TD
    User["User Request"] --> API["/api/projects/[projectId]/assistant/**"]
    API --> ProjectTransition["Project Transition (ARL-02)"]
    ProjectTransition --> AssistantRuntime["AssistantRuntime (src/lib/assistant-runtime/**)"]
    AssistantRuntime --> SessionManager["Session Manager (src/lib/codex-runtime/runtime-session-manager.ts)"]
    SessionManager -- "Placement, Ownership, Recovery" --> CodexRuntime["Codex Creative Runtime (Docker Container)"]
    CodexRuntime -- "Model Thread/History" --> NativeCodexThread["Native Codex Thread"]
    NativeCodexThread --> CodexModelGateway["Codex Model Gateway (src/lib/codex-model-gateway/**)"]
    CodexModelGateway --> AIProviders["AI Providers"]
    CodexRuntime -- "MCP (src/lib/wao-mcp/**)" --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer --> Database["Database (Prisma)"]
    Database --> ProductView["Product View (UI)"]
    AssistantRuntime --> AgentTurn["Agent Turn (src/lib/agent-turn/**)"]
    AgentTurn --> TaskRelay["Task Relay"]
    TaskRelay --> Database
    ProductView --> User
```
**Diagram: High-Level Agent Runtime Flow**
Sources:
- docs/architecture/modules/assistant-run-lifecycle.md
- docs/architecture/modules/codex-runtime-rollout.md
- src/lib/assistant-runtime
- src/lib/agent-turn
- src/lib/codex-runtime/runtime-session-manager.ts
- src/lib/codex-model-gateway
- src/lib/wao-mcp
- src/lib/operations

## Instruction, Skill & Output Contracts

The system relies on well-defined contracts for AI instructions, creative skills, and structured outputs. This includes templates for AI prompts, the system prompt for the `project-agent`, and structured output contracts defined in `wao-mcp/contracts.ts` and `operations/production-tool-schema.ts`. These contracts ensure predictable interactions and enable effective error message projection. The `project-agent` system prompt is crucial for guiding the agent's behavior and ensuring adherence to production standards.

For details, see [Instruction, Skill & Output Contracts](#3.3).

Sources:
- wao-mcp/contracts.ts
- operations/production-tool-schema.ts

## Creative Skills

Creative skills are fundamental to the agent's ability to perform specialized tasks. These skills are defined using `SKILL.md` files and are bundled directly into the runtime image [src/lib/creative-skills](). They enable domain-specific routing, such as `music-direction`, and significantly influence the professional output of the main agent. Skills are exposed to the agent as tools, allowing it to select and execute appropriate actions based on the user's request and the current context.

For details, see [Creative Skills](#3.4).

```mermaid
graph TD
    UserRequest["User Request"] --> ProjectAgent["Project Agent (System Prompt)"]
    ProjectAgent --> SkillSelection["Skill Selection (src/lib/creative-skills)"]
    SkillSelection -- "SKILL.md definitions" --> CreativeSkills["Creative Skills (e.g., music-direction)"]
    CreativeSkills --> CodexRuntime["Codex Creative Runtime"]
    CodexRuntime --> ProductionTools["MCP Production Tools (wao-mcp/contracts.ts)"]
    ProductionTools --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer --> Output["Structured Output"]
    Output --> UserRequest
```
**Diagram: Creative Skill Execution Flow**
Sources:
- src/lib/creative-skills
- wao-mcp/contracts.ts
- src/lib/operations

## Hosted Web Search

The hosted web search functionality provides the AI agent with access to external information. This involves specific search entrypoints, strict evidence boundaries to control the scope of search results, restrictions on outbound fetches to maintain security, and proper billing identity for search queries. The `src/lib/web-search`, `ai-exec/hosted-web-search.ts`, and `codex-model-gateway/standalone-search.ts` modules manage these aspects, ensuring that web search is a controlled and auditable capability for the agent.

For details, see [Hosted Web Search](#3.5).

Sources:
- src/lib/web-search
- ai-exec/hosted-web-search.ts
- codex-model-gateway/standalone-search.ts

---

# Page: Assistant Thread & Turn Lifecycle

# Assistant Thread & Turn Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/assistant-run-lifecycle.md
- messages/en/assistantAgent.json
- messages/en/progress.json

</details>



This page details the architecture and implementation of the assistant thread and turn lifecycle within the waoowaoo platform. It covers the core components involved in managing user interactions with the AI assistant, including how threads and turns are modeled, mechanisms for approvals, interruptions, steering, and the streaming of events to the client.

## Core Concepts

The waoowaoo platform distinguishes between the native interaction model of the Codex runtime and its own product-specific requirements for persistence, approvals, and cross-process communication. The core invariants [docs/architecture/modules/assistant-run-lifecycle.md:14-78]() ensure a robust and consistent user experience.

### Thread and Turn Model

An assistant interaction is structured around "Threads" and "Turns". A `Thread` represents a continuous conversation with the AI assistant within a specific project. A `Turn` is a single exchange within that thread, typically initiated by a user message and encompassing the AI's reasoning, tool calls, and generated output.

*   **Project Scope (ARL-01):** Each product thread is strictly scoped to a `(userId, projectId)` pair. The system does not infer scope from messages [docs/architecture/modules/assistant-run-lifecycle.md:16-16]().
*   **Single Active Turn (ARL-02):** At any given time, there is only one active turn. User chat messages are the sole entry point for user commands. The process of replaying a command, reading the current turn, deciding to start or steer, and completing the handoff must occur within a single project transition [docs/architecture/modules/assistant-run-lifecycle.md:17-25]().
*   **Product View Persistence (ARL-03):** All conversation and interaction facts are persisted to the database by a "projector". The UI does not parse stream content or read local Codex files for refresh. Each accepted steer freezes the current assistant segment, with subsequent output entering an incremental segment [docs/architecture/modules/assistant-run-lifecycle.md:26-31]().

### Approvals and Interruptions

The system incorporates mechanisms for user approvals and interruptions to maintain control over the AI's actions, especially for billable operations or sensitive actions.

*   **Two Types of Approvals (ARL-05):** The system handles two types of approvals with potentially different authorities: shell/patch/sandbox permissions responding to Runtime requests, and paid media responding to Wao's Snapshot/budget authorization. The UI can unify their display but they cannot cross-authorize [docs/architecture/modules/assistant-run-lifecycle.md:35-39]().
*   **Active Stop (ARL-12):** An expected process exit indicates an active stop by the Manager, not necessarily a completed turn. The active projector must wait for its persistent queue, settle the interrupted state, and release subscriptions [docs/architecture/modules/assistant-run-lifecycle.md:49-51]().
*   **Cancel as Persistent Side Effect Fence (ARL-13):** A queued turn can be atomically canceled before binding. For running/waiting turns, cancellation and all pending interactions are closed under the same Project lock. Late approvals, grants, tasks, synchronous writes, or model outputs cannot bypass a cancellation mark to initiate new side effects [docs/architecture/modules/assistant-run-lifecycle.md:52-56]().

### Steering and Continuation Checkpoints

Users can steer the AI's behavior or continue interrupted work. The system ensures that the state is consistently managed across these interactions.

*   **Continuation of Interrupted Work:** If a turn is interrupted, the user can choose to continue the unfinished work. The system provides an instruction to guide the AI to inspect current project files, plan, and submitted tasks, continuing only what remains and avoiding repetition [messages/en/assistantAgent.json:34-36]().
*   **Refresh and Incremental Continuation (ARL-11):** Each visible chunk receives a monotonic sequence number. Persistent snapshots save the complete prefix and this watermark. SSE bootstrap must buffer events after subscription establishment, with the client skipping already included sequences and only accepting the strictly next sequence [docs/architecture/modules/assistant-run-lifecycle.md:46-48]().

### Heartbeat and Version Fences

These mechanisms ensure the robustness and consistency of the runtime, especially during failures or restarts.

*   **Crash Recovery and Unique Final State Writer (ARL-07):** Exits with a live projector are settled only after the projector waits for all message snapshots. The Manager only stops placement and does not contend to write a second final state. Ownership must be released or the next writer created only after observing the final state has been committed. A product thread binds to a Codex thread before the first native turn; normal stops, failures, crashes, and re-placement all resume from the same persistent home, preventing product view history re-injection or recovery branch creation [docs/architecture/modules/assistant-run-lifecycle.md:40-45]().

### SSE Event Streaming

The frontend communicates with the backend using Server-Sent Events (SSE) to receive real-time updates on the assistant's progress and output.

*   **Event Channels:** The system uses `/api/sse` for event streaming [src/lib/sse]().
*   **Progress Rendering:** The UI renders progress based on these events, including statuses like "Waiting to start", "Working", "Waiting for your confirmation", "Work complete", "Work stopped", and "Work incomplete" [messages/en/assistantAgent.json:3-9]().
*   **Model Processing Stages:** The SSE stream provides detailed stages of model processing, such as "Model is processing...", "Model is generating output...", "Model is reasoning...", and "Model output completed" [messages/en/progress.json:17-21]().

## Data Flow and Key Components

The interaction between the user, the frontend, the backend services, and the Codex runtime involves several key components and data flows.

### Diagram: Assistant Turn Data Flow

```mermaid
graph TD
    subgraph "User Interface (Frontend)"
        A[User Input / Command] --> B{Send Message / Steer}
        C[SSE Event Stream] --> D[Render Assistant Output & Status]
        E[Approval / Interruption UI] --> F{Send Approval / Cancel}
    end

    subgraph "Backend Services"
        subgraph "API Gateway"
            B --> G[/api/projects/[projectId]/assistant/**]
            F --> G
        end

        subgraph "Assistant Runtime (src/lib/assistant-runtime)"
            G --> H[Command Processing & Validation]
            H --> I{Determine Action: Start / Steer / Cancel}
            I -- "New Turn" --> J[Create Turn Record (DB)]
            I -- "Steer Existing Turn" --> K[Update Turn Record (DB)]
            J --> L[Dispatch to Codex Runtime]
            K --> L
            L -- "Runtime Events" --> M[Projector (DB Persistence)]
            M --> N[SSE Event Publisher]
        end

        subgraph "Codex Runtime (src/lib/codex-runtime)"
            L --> O[Execute AI Logic / Tool Calls]
            O -- "Tool Call Results" --> P[Generate Output / Reasoning]
            P --> L
        end

        subgraph "Database (Prisma)"
            J --> DB[Turn Records]
            K --> DB
            M --> DB
        end

        subgraph "SSE Server (src/lib/sse)"
            N --> C
        end
    end
```
Sources:
- [docs/architecture/modules/assistant-run-lifecycle.md:80-84]()
- [src/lib/assistant-runtime]()
- [src/lib/agent-turn]()
- [src/lib/project-agent]()
- [src/lib/codex-runtime/runtime-session-manager.ts]()
- [src/lib/sse]()

### Key Functions and Classes

*   **`src/lib/assistant-runtime`**: This directory contains the core logic for managing the assistant's lifecycle, including thread and turn management, event processing, and interaction with the Codex runtime.
*   **`src/lib/agent-turn`**: Handles the specifics of a single turn, including its state transitions, tool calls, and output generation.
*   **`src/lib/project-agent`**: Manages the agent's state within a specific project context.
*   **`runtime-session-manager.ts`**: Located in `src/lib/codex-runtime/runtime-session-manager.ts`, this module is responsible for placement, ownership, recovery, and idle stopping of the Codex runtime sessions [docs/architecture/modules/assistant-run-lifecycle.md:82-82](). It does not interpret model thinking or tool choices.
*   **`/api/projects/[projectId]/assistant/**`**: These API endpoints serve as the authoritative entry points for admission and commands related to the assistant [docs/architecture/modules/assistant-run-lifecycle.md:83-83]().

### Turn Statuses

The assistant's work trace and panel display various statuses to the user, reflecting the current state of a turn or ongoing work.

| Status Key | Display Text (English) | Description | Source |
| :--------- | :--------------------- | :---------- | :----- |
| `queued` | "Waiting to start" | The turn is waiting to be processed. | [messages/en/assistantAgent.json:4-4]() |
| `running` | "Working" | The assistant is actively processing the turn. | [messages/en/assistantAgent.json:5-5]() |
| `waiting` | "Waiting for your confirmation" | The assistant is awaiting user input or approval. | [messages/en/assistantAgent.json:6-6]() |
| `completed` | "Work complete" | The turn has finished successfully. | [messages/en/assistantAgent.json:7-7]() |
| `failed` | "Work incomplete" | The turn encountered an error and could not complete. | [messages/en/assistantAgent.json:8-8]() |
| `stopped` | "Work stopped" | The turn was actively stopped by the user or system. | [messages/en/assistantAgent.json:9-9]() |
| `pending` | "Running" | General pending state, often used in the panel. | [messages/en/assistantAgent.json:17-17]() |
| `ready` | "Ready" | The assistant is ready for new input. | [messages/en/assistantAgent.json:18-18]() |
| `streaming` | "Streaming" | The assistant is actively streaming output. | [messages/en/assistantAgent.json:23-23]() |
| `thinking` | "AI is thinking" | The AI is in a reasoning phase. | [messages/en/assistantAgent.json:25-25]() |
| `responding` | "AI is responding" | The AI is generating a response. | [messages/en/assistantAgent.json:26-26]() |
| `undelivered` | "Not delivered" | A message or command was not delivered. | [messages/en/assistantAgent.json:37-37]() |
| `backgroundFollowUpRunning` | "Reviewing completed task results…" | Background tasks are running to review results. | [messages/en/assistantAgent.json:39-39]() |

Sources:
- [messages/en/assistantAgent.json:3-39]()
- [messages/en/progress.json:3-7]()

## Invariants and Failure Governance

The system adheres to a set of invariants to ensure predictable behavior and robust error handling.

### Diagram: Invariants and Their Enforcement

```mermaid
graph TD
    subgraph "Invariants (ARL-XX)"
        ARL01["ARL-01: Project Scope"]
        ARL02["ARL-02: One Active Turn, One Message Command Referee"]
        ARL03["ARL-03: Product View Independent Persistence"]
        ARL04["ARL-04: Native Request Native Response"]
        ARL05["ARL-05: Two Types of Approvals, One UI, Different Authority"]
        ARL06["ARL-06: Runtime Terminal State != Task Terminal State"]
        ARL07["ARL-07: Crash Recoverable & Unique Final State Writer"]
        ARL11["ARL-11: Refresh Can Continue Incremental Progress"]
        ARL12["ARL-12: Active Stop Also Has Projector Final State"]
        ARL13["ARL-13: Cancel is Persistent Side Effect Fence"]
        ARL14["ARL-14: Clear First Claim Then Stop Placement"]
        ARL17["ARL-17: Errors & Continue Actions Judged by Persistent Facts"]
    end

    subgraph "Enforcement Mechanisms"
        H[Command Processing & Validation] --> ARL01
        H --> ARL02
        M[Projector (DB Persistence)] --> ARL03
        L[Dispatch to Codex Runtime] --> ARL04
        F{Send Approval / Cancel} --> ARL05
        O[Execute AI Logic / Tool Calls] --> ARL06
        M --> ARL07
        N[SSE Event Publisher] --> ARL11
        F --> ARL12
        F --> ARL13
        F --> ARL14
        M --> ARL17
    end
```
Sources:
- [docs/architecture/modules/assistant-run-lifecycle.md:14-78]()

### Key Invariants

*   **ARL-01 — Project scope:** Product Thread only belongs to `(userId, projectId)`; scope is not inferred from messages [docs/architecture/modules/assistant-run-lifecycle.md:16-16]().
*   **ARL-02 — One active Turn, one message command referee:** User chat send is the sole admission entry for user messages. The process of replaying a command, reading the current turn, choosing to start/steer, and completing handoff must occur within the same Project transition [docs/architecture/modules/assistant-run-lifecycle.md:17-25]().
*   **ARL-03 — Product View independent persistence:** All conversation and interaction facts are written to the database by a projector; refresh does not read Runtime local file formats [docs/architecture/modules/assistant-run-lifecycle.md:26-31]().
*   **ARL-07 — Crash recoverable and unique final state writer:** Exits with a live projector are settled only after the projector waits for all message snapshots. The Manager only stops placement, not contending to write a second final state [docs/architecture/modules/assistant-run-lifecycle.md:40-45]().
*   **ARL-13 — Cancel is persistent side effect fence:** Queued turns can be atomically canceled before binding. For running/waiting turns, cancellation and all pending interactions are closed under the same Project lock. Late approvals, grants, tasks, synchronous writes, or model outputs cannot bypass a cancellation mark to initiate new side effects [docs/architecture/modules/assistant-run-lifecycle.md:52-56]().
*   **ARL-17 — Errors and continue actions judged by persistent facts:** The projector reads error events strictly according to a pinned protocol, writing the final failure as a stable code once. The UI does not parse stream content, logs, or Provider text to guess reasons [docs/architecture/modules/assistant-run-lifecycle.md:63-67]().

Sources:
- [docs/architecture/modules/assistant-run-lifecycle.md:14-78]()

---

# Page: Codex Creative Runtime

# Codex Creative Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile.codex-runtime
- docker/codex-runtime/entrypoint.sh
- docs/architecture/modules/codex-runtime-rollout.md

</details>



The Codex Creative Runtime is a per-project isolated Docker runtime environment designed to execute AI agent code. This page details its architecture, implementation, resource management, and interaction with other components of the waoowaoo platform. It covers the `src/lib/codex-runtime` module, the `codex-model-gateway`, the `Dockerfile.codex-runtime`, resource limits, workspace synchronization, placement, the capability bridge, and smoke scripts.

## Purpose and Scope

The Codex Creative Runtime provides a secure, isolated, and reproducible environment for AI agents to operate. Each active `(userId, projectId)` pair is assigned a unique runtime session, ensuring that agent executions are independent and do not interfere with each other. This isolation is achieved through Docker containers, which provide resource limits and a sandboxed environment. The runtime is responsible for executing the agent's code, interacting with AI models through a dedicated gateway, and utilizing various creative skills and production tools. The design emphasizes a clear separation of concerns between the runtime's ephemeral state and the platform's persistent project data, ensuring data integrity and recoverability.

## Architecture and Implementation

The Codex Creative Runtime is built around the OpenAI Codex `app-server`, which acts as the sole Agent Runtime. Waoowaoo retains control over the product view, `WorkspaceResource` management, `Capability Service`, billing, approvals, tasks, and the execution plane. This design allows the runtime to be replaceable, ensuring that the UI and business services do not directly depend on its internal process details, but rather interact through a unified adapter with the `AssistantRuntime`.

### Docker Container for Isolation

The runtime operates within a Docker container, providing tenant and resource boundaries. This container is defined by `Dockerfile.codex-runtime` [Dockerfile.codex-runtime:1-42]().

**Dockerfile.codex-runtime Overview**

The `Dockerfile.codex-runtime` [Dockerfile.codex-runtime:1-42]() specifies the build process for the Codex runtime image.

*   **Base Image**: It starts from `node:22-bookworm-slim` [Dockerfile.codex-runtime:3]().
*   **Sandbox**: It uses `bubblewrap` for Linux sandboxing [Dockerfile.codex-runtime:14](). The outer Docker container grants only the necessary capabilities for `bubblewrap`'s setuid helper, while the `app-server` itself runs as an unprivileged `node` user [Dockerfile.codex-runtime:6-7]().
*   **Dependencies**: Installs essential packages like `bash`, `ffmpeg`, `jq`, `python3`, `ripgrep`, and `tini` [Dockerfile.codex-runtime:13-20]().
*   **Codex CLI**: Installs the `@openai/codex` CLI globally using `npm` [Dockerfile.codex-runtime:23-24](). The version is controlled by `CODEX_CLI_VERSION` ARG [Dockerfile.codex-runtime:22]().
*   **Permissions and Directories**: Sets appropriate permissions for `/usr/bin/bwrap` and creates `/workspace` and `/runtime/codex-home` directories, owned by the `node` user [Dockerfile.codex-runtime:26-28]().
*   **Entrypoint**: Copies `docker/codex-runtime/entrypoint.sh` to `/usr/local/bin/wao-codex-runtime` and sets it as the container's entrypoint [Dockerfile.codex-runtime:31-32, 42]().
*   **Environment Variables**: Sets `CODEX_HOME` and `HOME` to `/runtime/codex-home` [Dockerfile.codex-runtime:34-35]().
*   **User**: Switches to an unprivileged user `1000:1000` (node user) to match the production web container's user, ensuring writable bind-mounted materializations [Dockerfile.codex-runtime:39]().
*   **Working Directory**: Sets `/workspace` as the working directory [Dockerfile.codex-runtime:40]().

**Entrypoint Script**

The `docker/codex-runtime/entrypoint.sh` [docker/codex-runtime/entrypoint.sh:1-17]() script is executed when the Docker container starts.

*   **Environment Setup**: Exports `CODEX_HOME`, `HOME`, `XDG_CACHE_HOME`, `NPM_CONFIG_CACHE`, and `PYTHONPYCACHEPREFIX` to temporary cache directories [docker/codex-runtime/entrypoint.sh:4-9]().
*   **Directory Checks**: Verifies the existence and writability of `/workspace` and `$CODEX_HOME` [docker/codex-runtime/entrypoint.sh:11-14]().
*   **Umask**: Sets the umask to `077` for restrictive file permissions [docker/codex-runtime/entrypoint.sh:16]().
*   **Codex Execution**: Executes the `codex app-server` command with specific flags: `--dangerously-bypass-hook-trust`, `--listen stdio://`, and `--enable code_mode_host` [docker/codex-runtime/entrypoint.sh:17](). `tini` is used as the init system to handle signals [Dockerfile.codex-runtime:42]().

```mermaid
graph TD
    subgraph "Waoowaoo Platform"
        A[UI / API Routes] --> B(AssistantRuntime)
        B --> C(Session Manager)
        C -- "Manages Runtime Lifecycle" --> D(Codex Creative Runtime Container)
    end

    subgraph "Codex Creative Runtime Container"
        D --> E(tini)
        E --> F(entrypoint.sh)
        F --> G(Codex app-server)
        G -- "Uses bubblewrap for inner sandbox" --> H(Isolated Agent Execution)
        G -- "Interacts with" --> I(Codex Model Gateway)
        G -- "Interacts with" --> J(MCP - Capability Bridge)
        H -- "Accesses" --> K(Ephemeral Scratch Space)
        H -- "Accesses" --> L(Persistent Codex Home)
    end

    subgraph "Waoowaoo Platform (External to Runtime)"
        J --> M(Capability Service)
        J --> N(Billing)
        J --> O(WorkspaceResource)
        I --> P(AI Provider Gateway)
    end

    style D fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
    style J fill:#fcc,stroke:#333,stroke-width:2px
    style K fill:#eee,stroke:#333,stroke-width:1px
    style L fill:#eee,stroke:#333,stroke-width:1px
```
**Diagram: Codex Creative Runtime High-Level Interaction**
Sources: [docs/architecture/modules/codex-runtime-rollout.md:7-9](), [Dockerfile.codex-runtime:1-42](), [docker/codex-runtime/entrypoint.sh:1-17]()

### Resource Limits and Placement

The Docker container provides resource limits for CPU, memory, PID, disk, and network [docs/architecture/modules/codex-runtime-rollout.md:22-24](). This ensures that agent execution is contained and does not exhaust host resources or impact other tenants.

Placement refers to the assignment of a runtime instance to a specific project and user. The `src/lib/codex-runtime/runtime-session-manager.ts` module is responsible for managing placement, ownership, idle timeouts, and recovery of runtime sessions [docs/architecture/modules/codex-runtime-rollout.md:78]().

### Workspace Sync and Persistence

A key invariant (`CRR-04`) states that `WorkspaceResource` is the project's persistent truth, not the runtime's ephemeral state [docs/architecture/modules/codex-runtime-rollout.md:27-30](). The runtime only materializes an empty scratch space, fixed configurations for agents, and read-only mounted main Agent Skills. It does not materialize project files, copy catalogs, or capture files at the end of a turn. Project production facts are directly appended by the server for the unique writer each turn.

*   **Ephemeral Scratch Space**: The runtime can freely create temporary research and tool files in its scratch space, but these files have no persistent semantics and are not observed, uploaded, or mapped as `Resource`s (`CRR-05`) [docs/architecture/modules/codex-runtime-rollout.md:32-35]().
*   **Persistent Codex Home**: The native Codex home directory (`CODEX_HOME=/runtime/codex-home`) stores the model's thread/history and fixed configurations. This directory is persistent and does not rely on completion, checkpoint, or shutdown callbacks for durability (`CRR-08`) [docs/architecture/modules/codex-runtime-rollout.md:50-52]().
*   **Runtime State vs. Product View**: The persistent Codex home is the sole authority for the model's thread/history and resume state. The database view, however, is the source of truth for chat display, approvals, billing attribution, and product refresh facts (`CRR-06`) [docs/architecture/modules/codex-runtime-rollout.md:37-41]().

### Capability Bridge (MCP)

The "MCP" (Multi-Capability Proxy) acts as the sole system capability bridge (`CRR-07`) [docs/architecture/modules/codex-runtime-rollout.md:43](). Real media operations, imports, batch production, budgeting, and destructive actions must go through the MCP, which carries the current turn's credentials. The `Capability Service` remains the business implementation, and the MCP does not duplicate its logic.

*   **Authorization**: The runtime bearer token only proves the right to invoke a capability, not user consent. Billing and destructive writers must verify that the browser-side decision for the same turn has been persisted [docs/architecture/modules/codex-runtime-rollout.md:44-47]().
*   **Direct-Only Capabilities**: Business capability namespaces must be marked as `direct-only` and not enter nested executors [docs/architecture/modules/codex-runtime-rollout.md:48]().
*   **Bearer Token**: The bearer nonce is also the ownership token for the current placement (`CRR-07B`) [docs/architecture/modules/codex-runtime-rollout.md:56-57](). The model gateway, search, and MCP must use the same capability turn resolver to verify that the nonce still holds a lease and that the project has exactly one active, uncancelled, un-cleared turn belonging to the current execution [docs/architecture/modules/codex-runtime-rollout.md:57-60]().

### Codex Model Gateway

The `codex-model-gateway` module (`src/lib/codex-model-gateway/**`) is responsible for handling interactions with AI models [docs/architecture/modules/codex-runtime-rollout.md:82](). It ensures that model requests are normalized and routed correctly. The gateway is designed to prevent redundant retries by making the runtime the sole owner of model request retries within a turn (`CRR-09B`) [docs/architecture/modules/codex-runtime-rollout.md:61-62]().

### Adapters and Session Management

*   **Runtime Protocol and Adapters**: `src/lib/codex-runtime/runtime-adapter.ts` and `app-server-client.ts` handle the communication protocol and adaptation between the Waoowaoo platform and the Codex `app-server` [docs/architecture/modules/codex-runtime-rollout.md:77]().
*   **Session Manager**: `src/lib/codex-runtime/runtime-session-manager.ts` manages the lifecycle of runtime sessions, including placement, ownership, idle timeouts, and recovery [docs/architecture/modules/codex-runtime-rollout.md:78]().
*   **Runtime Persistence**: `src/lib/assistant-runtime/runtime-persistence.ts` and `src/lib/project-production-context.ts` manage the scratch space, persistent Codex home, and runtime skill configuration [docs/architecture/modules/codex-runtime-rollout.md:80-81]().

```mermaid
graph TD
    subgraph "Waoowaoo Platform"
        A[AssistantRuntime] --> B(runtime-session-manager.ts)
        B -- "Manages Lifecycle" --> C(Codex Creative Runtime Instance)
    end

    subgraph "Codex Creative Runtime Instance"
        C --> D(runtime-adapter.ts)
        D --> E(app-server-client.ts)
        E -- "Communicates via stdio" --> F(Codex app-server process)
        F -- "Executes Agent Code" --> G(Agent Execution Environment)
        G -- "Accesses" --> H(Ephemeral Scratch Space)
        G -- "Accesses" --> I(Persistent Codex Home)
        G -- "Invokes" --> J(wao-mcp/** - Capability Bridge)
        G -- "Invokes" --> K(codex-model-gateway/**)
    end

    subgraph "Waoowaoo Platform (External Services)"
        J --> L(Operations Layer)
        J --> M(Billing Service)
        J --> N(WorkspaceResource Service)
        K --> O(AI Provider Gateway)
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#eee,stroke:#333,stroke-width:1px
    style H fill:#eee,stroke:#333,stroke-width:1px
    style I fill:#eee,stroke:#333,stroke-width:1px
    style J fill:#fcc,stroke:#333,stroke-width:2px
    style K fill:#fcc,stroke:#333,stroke-width:2px
```
**Diagram: Codex Creative Runtime Code Entity Interaction**
Sources: [docs/architecture/modules/codex-runtime-rollout.md:77-82]()

### Smoke Scripts

The `Dockerfile.codex-runtime` includes a `RUN` command that sets permissions and creates directories [Dockerfile.codex-runtime:26-28](). The `entrypoint.sh` script performs basic checks for directory existence and writability [docker/codex-runtime/entrypoint.sh:11-14](). These serve as initial "smoke tests" to ensure the basic environment is correctly set up. More comprehensive smoke tests are crucial for verifying the dual-layer sandbox and the functionality of the capability bridge with real model skill calls (`CRR-03`) [docs/architecture/modules/codex-runtime-rollout.md:90-93]().

### Invariants

The `docs/architecture/modules/codex-runtime-rollout.md` document defines several invariants that govern the behavior and design of the Codex Creative Runtime. These invariants are critical for maintaining stability, security, and correctness.

*   **CRR-01 — Unique Runtime**: Each active `(userId, projectId)` has at most one runtime session; a project has at most one active turn [docs/architecture/modules/codex-runtime-rollout.md:18-19]().
*   **CRR-02 — Adapter Isolation Protocol**: UI, routes, and business services interact only through `AssistantRuntime`. Protocol methods, version differences, and process lifecycle are converged in the adapter and `Session Manager` [docs/architecture/modules/codex-runtime-rollout.md:20-23]().
*   **CRR-03 — Dual-Layer Isolation, No Silent Degradation**: Production multi-tenant driver must be a container with resource limits. Codex can only write to a temporary project workspace. Local development can explicitly choose local processes, but production must not automatically degrade [docs/architecture/modules/codex-runtime-rollout.md:24-26]().
*   **CRR-04 — WorkspaceResource is Project Persistent Fact**: Runtime only materializes empty scratch, fixed agent configurations, and read-only mounted main Agent Skills. It does not materialize project files or capture files at turn end [docs/architecture/modules/codex-runtime-rollout.md:27-30]().
*   **CRR-05 — Scratch Has No Persistent Semantics**: Runtime can create temporary files, but they are not observed, uploaded, or mapped as `Resource`s. Persistent content must explicitly call business `Operation`s [docs/architecture/modules/codex-runtime-rollout.md:32-35]().
*   **CRR-06 — Runtime State and Product View Separation of Powers**: Persistent Codex home is the sole authority for model thread/history. Database view is for chat display, approvals, billing, and product refresh. Neither can be a fallback for the other [docs/architecture/modules/codex-runtime-rollout.md:37-41]().
*   **CRR-07 — MCP is Sole System Capability Bridge**: Real media, import, batch production, budget, and destructive operations only go through MCP with current turn credentials. Authorization and ownership re-verification happen before side effects [docs/architecture/modules/codex-runtime-rollout.md:43-48]().
    *   **CRR-07A — User Cancellation is Normal Terminal State**: Declining billing or destructive approval returns structured `declined` without protocol error. UI shows "stopped," model must not interpret as failure [docs/architecture/modules/codex-runtime-rollout.md:50-52]().
    *   **CRR-07B — Runtime Bearer is Not Model API Key**: Bearer nonce is also the current placement's ownership token. Model gateway, search, and MCP must use the same capability turn resolver to prove lease and active turn [docs/architecture/modules/codex-runtime-rollout.md:53-60]().
*   **CRR-08 — Idle Can Stop, Persistence Not Dependent on Shutdown**: Idle runtime can be stopped and scratch deleted. Native Codex home is always in persistent storage, not waiting for completion or checkpoint [docs/architecture/modules/codex-runtime-rollout.md:50-52]().
*   **CRR-09 — Version Pinning, Explicit Experimental Capabilities**: Binary/protocol versions upgrade with smoke tests. Unknown critical requests/events must not be silently ignored. Experimental methods must be explicitly declared and validated by schema smoke [docs/architecture/modules/codex-runtime-rollout.md:64-68]().
    *   **CRR-09B — Provider Adaptation and Retry Have One Owner**: Runtime is the sole owner of model request and streaming connection retries within a turn. Gateway must not build a second retry mechanism [docs/architecture/modules/codex-runtime-rollout.md:61-63]().
*   **CRR-11 — In-Process Manager is Unique**: All route bundles in the same process must reuse one process-level Manager. Cross-process uniqueness is arbitrated by external ownership claims [docs/architecture/modules/codex-runtime-rollout.md:70-73]().
*   **CRR-12 — Current Control Plane is Single Process**: Placement and MCP sessions are in-process objects, so the Web control plane supports only one Node process. Media Workers can scale independently [docs/architecture/modules/codex-runtime-rollout.md:74-76]().
*   **CRR-13 — Runtime Paths Cannot Be Product Links**: Materialization root, Codex home, scratch paths, and `file://` are for disposable execution environments. User-navigable objects must use canonical `Resource` identity [docs/architecture/modules/codex-runtime-rollout.md:68-69]().
*   **CRR-14 — Configuration Refresh Must Precede New Turn**: After model and fixed parameter changes, the next turn must complete actual tool connection version switching. Old discovery versions must not prepare new production plans [docs/architecture/modules/codex-runtime-rollout.md:71-74]().

Sources: [Dockerfile.codex-runtime:1-42](), [docker/codex-runtime/entrypoint.sh:1-17](), [docs/architecture/modules/codex-runtime-rollout.md:7-131]()

---

# Page: Instruction, Skill & Output Contracts

# Instruction, Skill & Output Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/ai-prompt-output-contract.md
- messages/en/errors.json
- messages/zh/errors.json

</details>



This page details the mechanisms by which the waoowaoo platform defines, enforces, and utilizes instructions, creative skills, and structured output contracts for its AI agents. It covers the system prompt for the `project-agent`, the structure of skill definitions, the role of output contracts in ensuring predictable agent behavior, and how error messages are projected to the user.

## Agent Instruction Hierarchy and Invariants

The `Codex app-server` is the sole Agent Runtime [docs/architecture/modules/ai-prompt-output-contract.md:7-8](). The main agent receives product boundaries, current locale, real-time project production context, and business MCPs (Master Control Programs). Professional methods are read on demand via native Wao Skills generated by the registry. Each professional result uses only its corresponding Skill, and a single user goal can sequentially produce multiple results from different domains [docs/architecture/modules/ai-prompt-output-contract.md:8-10]().

The instruction hierarchy for the main Agent is structured as follows:
1.  **Built-in basic instructions**
2.  **Runtime global main Agent constraints**
3.  **Wao developer instructions and fixed domain mappings**
4.  **System-constructed current project production context**
5.  **Native Skill inventory**
6.  **MCP schema**
7.  **Turn locale/context**
8.  **User messages**

Once a domain Skill is read, its "core text + a professional text + unique `outputKind` schema" becomes the complete method contract for that professional result [docs/architecture/modules/ai-prompt-output-contract.md:11-14]().

### Invariants

The system adheres to several invariants to ensure predictable and robust agent behavior:

*   **APO-01 — Unique Runtime:** The `app-server` is the only Agent Runtime. All chat, plan, goal, user input requests, search, shell, files, and Skills are generated by the `app-server`. There is no secondary Agent SDK, custom Worker loop, or specialized child Thread [docs/architecture/modules/ai-prompt-output-contract.md:18-20]().
*   **APO-02 — Main Prompt Only Declares Boundaries:** The main Agent's fixed instructions only define scope, ownership, Skill routing, locale, and MCP usage principles. They do not duplicate professional Skill content or reiterate any single category's checkpoints, duration rules, or asset vocabulary; these are declared by the respective Skill [docs/architecture/modules/ai-prompt-output-contract.md:21-24]().
*   **APO-03 — Fixed Skill Context:** Each domain Skill's core text, professional text, and `outputKind` schema are determined by the registry and assembled during Runtime materialization. The description, user phrasing, and model output cannot alter its internal Skill set [docs/architecture/modules/ai-prompt-output-contract.md:25-27]().
*   **APO-04 — Structure from Protocol:** All interaction structures consume only native JSON-RPC items/events and do not parse lifecycle from free text [docs/architecture/modules/ai-prompt-output-contract.md:28-29]().
*   **APO-05 — Professional Output is a Typed In-Turn Object:** The main Agent is the sole writer of various professional JSON outputs. The registry provides exactly one `outputKind` and strict schema for each domain. Responses, explicit saves, and media submissions must use the same object, without inferring fields from Skill prose, historical messages, or temporary files [docs/architecture/modules/ai-prompt-output-contract.md:30-33]().
*   **APO-06 — Business Input Frozen:** Submissions only accept the ID and content version of ready Resources. The server verifies ownership and freezes the path and content summary at that time, then freezes the complete Prompt, parameters, and references into the Task payload [docs/architecture/modules/ai-prompt-output-contract.md:34-36]().
*   **APO-07 — Parameter Delegation:** The main Agent's professional results own the complete creative Prompt and narrative-related parameters. System configuration owns the unique model selection for each media category; model identity is not a tool input. The system is responsible for Provider routing, Project aspect ratio, asset format, capability validation, billing, approval, Task, and final state. The ability to configure models and unfixed parameters is projected to the current tool contract by a unique resolver; fixed parameters are provided by server-side configuration and do not enter fillable fields. User-explicit generation requirements in the canvas, once admitted by a Turn, are owned by its persistent context, and tool parameters must not overwrite them. The Planner compares actual execution parameters before payment, and subsequent independent Turns do not inherit this requirement. If no valid model is configured, that type of generation tool is not provided, and executable items must not be guessed or submitted [docs/architecture/modules/ai-prompt-output-contract.md:37-45]().
*   **APO-08 — Explicit Failure on Missing Capability:** Missing Runtime Skill, invalid generation batch, unknown critical event, missing MCP capability, or version incompatibility must fail in place. Fallback to another Agent, server-side Prompt compilation, or a secondary schema is prohibited [docs/architecture/modules/ai-prompt-output-contract.md:46-49]().
*   **APO-09 — User-Visible Content Localization:** UI text comes from i18n; Agent output follows Turn locale or user-specified language [docs/architecture/modules/ai-prompt-output-contract.md:50-51]().
*   **APO-10 — No Prompt Forgery of Media Capability Boundaries:** Instructions and Skills do not inject prohibitions on real people, public figures, similarity, or realistic styles. Capabilities only read declarative Views injected by the system. Provider rejections are returned only via unified typed failures and must not be re-projected as permanent Agent policies [docs/architecture/modules/ai-prompt-output-contract.md:52-55]().
*   **APO-11 — No Delegated Side Channels:** The Runtime must disable agents. The creation, modification, and submission of professional results remain within the same Turn. A second writer must not be restored through child events, hooks, UI, or elevated inference levels [docs/architecture/modules/ai-prompt-output-contract.md:56-58]().

### Agent Instruction Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMessage[("User Message")]
        TurnLocale[("Turn Locale/Context")]
        MCP_Schema[("MCP Schema")]
        SkillInventory[("Native Skill Inventory")]
        ProjectContext[("Current Project Production Context")]
        WaoDevInstructions[("Wao Developer Instructions")]
        RuntimeConstraints[("Runtime Global Main Agent Constraints")]
        BuiltInInstructions[("Built-in Basic Instructions")]
    end

    subgraph "Code Entity Space"
        ProjectAgentSystemPrompt[src/lib/ai-prompts/templates/project-agent/system/project-agent-system.txt]
        ProjectAgentSystemTS[src/lib/ai-prompts/project-agent-system.ts]
        AssistantRuntime[src/lib/assistant-runtime/**]
        EventProjector[src/lib/assistant-runtime/event-projector.ts]
        CreativeSkills[src/lib/creative-skills/**]
        ProductionContextResolver[src/lib/project-production-context.ts]
        RuntimeAccess[src/lib/assistant-runtime/runtime-access.ts]
        WaoMCPContracts[wao-mcp/contracts.ts]
        ProductionToolSchema[operations/production-tool-schema.ts]
    end

    UserMessage --> AssistantRuntime
    TurnLocale --> AssistantRuntime
    MCP_Schema --> WaoMCPContracts
    SkillInventory --> CreativeSkills
    ProjectContext --> ProductionContextResolver
    WaoDevInstructions --> ProjectAgentSystemPrompt
    RuntimeConstraints --> ProjectAgentSystemPrompt
    BuiltInInstructions --> ProjectAgentSystemPrompt

    ProjectAgentSystemPrompt --> ProjectAgentSystemTS
    ProjectAgentSystemTS --> AssistantRuntime
    CreativeSkills --> AssistantRuntime
    ProductionContextResolver --> RuntimeAccess
    RuntimeAccess --> AssistantRuntime
    WaoMCPContracts --> ProductionToolSchema
    ProductionToolSchema --> AssistantRuntime

    AssistantRuntime -- "Assembles" --> FinalPrompt[("Final Prompt for Agent")]
    FinalPrompt -- "Agent Generates" --> AgentOutput[("Agent Output (JSON)")]
    AgentOutput -- "Validated by" --> OutputKindSchema[("Unique OutputKind Schema")]
    OutputKindSchema --> CreativeSkills

    style UserMessage fill:#fff,stroke:#333,stroke-width:2px
    style TurnLocale fill:#fff,stroke:#333,stroke-width:2px
    style MCP_Schema fill:#fff,stroke:#333,stroke-width:2px
    style SkillInventory fill:#fff,stroke:#333,stroke-width:2px
    style ProjectContext fill:#fff,stroke:#333,stroke-width:2px
    style WaoDevInstructions fill:#fff,stroke:#333,stroke-width:2px
    style RuntimeConstraints fill:#fff,stroke:#333,stroke-width:2px
    style BuiltInInstructions fill:#fff,stroke:#333,stroke-width:2px
    style FinalPrompt fill:#fff,stroke:#333,stroke-width:2px
    style AgentOutput fill:#fff,stroke:#333,stroke-width:2px
    style OutputKindSchema fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Agent Instruction Flow**
Sources: [docs/architecture/modules/ai-prompt-output-contract.md:11-14](), [docs/architecture/modules/ai-prompt-output-contract.md:49-57]()

## Project Agent System Prompt

The core of the agent's behavior is guided by a system prompt template located at `src/lib/ai-prompts/templates/project-agent/system/project-agent-system.txt` [docs/architecture/modules/ai-prompt-output-contract.md:50](). This template is loaded and managed by `src/lib/ai-prompts/project-agent-system.ts` and integrated into the assistant runtime via `src/lib/assistant-runtime/**` [docs/architecture/modules/ai-prompt-output-contract.md:50-51](). The `event-projector.ts` within the assistant runtime is responsible for projecting events related to the agent's operation [docs/architecture/modules/ai-prompt-output-contract.md:51-52]().

The system prompt defines the agent's fundamental role, its boundaries, and how it should interact with the user and the system. It sets the stage for the agent's persona and operational guidelines, ensuring consistency across different tasks and user interactions.

## Structured Output Contracts

Structured output contracts are crucial for ensuring that AI agents produce predictable and machine-readable results. The `wao-mcp/contracts.ts` file likely defines the core contracts for the Master Control Program (MCP), which dictates how agents interact with the production system. These contracts are then used by `operations/production-tool-schema.ts` to generate schemas for the tools exposed to the agent [docs/architecture/modules/ai-prompt-output-contract.md:11-14]().

Every domain Skill has a unique `outputKind` and a strict schema [docs/architecture/modules/ai-prompt-output-contract.md:30-31](). This schema is materialized and assembled into the Skill during runtime [docs/architecture/modules/ai-prompt-output-contract.md:25-27](). This strict adherence to schemas prevents ambiguity and ensures that the agent's output can be reliably parsed and processed by downstream systems.

### Output Contract Enforcement
```mermaid
graph TD
    subgraph "Agent Runtime"
        AssistantRuntime[src/lib/assistant-runtime/**]
        CreativeSkills[src/lib/creative-skills/**]
    end

    subgraph "Contract Definitions"
        WaoMCPContracts[wao-mcp/contracts.ts]
        ProductionToolSchema[operations/production-tool-schema.ts]
    end

    AssistantRuntime -- "Invokes" --> Agent[("AI Agent")]
    Agent -- "Generates Output" --> RawAgentOutput[("Raw Agent Output")]

    CreativeSkills -- "Defines" --> OutputKindSchema[("Unique OutputKind Schema")]
    WaoMCPContracts -- "Defines" --> MCP_Contracts[("MCP Contracts")]
    ProductionToolSchema -- "Generates" --> ToolSchemas[("Production Tool Schemas")]

    OutputKindSchema -- "Enforces" --> RawAgentOutput
    MCP_Contracts -- "Guides" --> Agent
    ToolSchemas -- "Guides" --> Agent

    RawAgentOutput -- "Validated by" --> OutputValidator[("Output Validator")]
    OutputValidator -- "Success" --> StructuredOutput[("Structured Output Object")]
    OutputValidator -- "Failure" --> ErrorProjection[("Error Message Projection")]

    style RawAgentOutput fill:#fff,stroke:#333,stroke-width:2px
    style OutputKindSchema fill:#fff,stroke:#333,stroke-width:2px
    style MCP_Contracts fill:#fff,stroke:#333,stroke-width:2px
    style ToolSchemas fill:#fff,stroke:#333,stroke-width:2px
    style StructuredOutput fill:#fff,stroke:#333,stroke-width:2px
    style ErrorProjection fill:#fff,stroke:#333,stroke-width:2px
    style Agent fill:#fff,stroke:#333,stroke-width:2px
    style OutputValidator fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Structured Output Contract Enforcement**
Sources: [docs/architecture/modules/ai-prompt-output-contract.md:11-14](), [docs/architecture/modules/ai-prompt-output-contract.md:25-27](), [docs/architecture/modules/ai-prompt-output-contract.md:30-33]()

## Error Message Projection

When an agent's output fails to meet the defined contracts or other system constraints, appropriate error messages are projected to the user. These messages are localized and provide actionable feedback. The `messages/en/errors.json` and `messages/zh/errors.json` files contain a comprehensive list of error codes and their corresponding user-friendly messages [messages/en/errors.json:1-72](), [messages/zh/errors.json:1-72]().

Examples of error messages related to agent output and contracts include:

*   `MODEL_OUTPUT_SCHEMA_INVALID`: "Model output did not match the required schema. Please retry" [messages/en/errors.json:57]()
*   `PARSE_ERROR`: "Model output could not be parsed. Please retry" [messages/en/errors.json:56]()
*   `PLAN_VALIDATION_FAILED`: "Generated plan did not pass validation. Please revise and retry" [messages/en/errors.json:58]()
*   `CONTEXT_BUDGET_EXCEEDED`: "This task's context is too large to continue. Start a new task or reduce the input" [messages/en/errors.json:55]()
*   `MODEL_OUTPUT_TRUNCATED`: "Model output hit its token limit. Reduce the requested output size and retry" [messages/en/errors.json:54]()

These messages are crucial for guiding users to resolve issues and understand why an agent's task might have failed. The system ensures that provider rejections are returned only via unified typed failures, preventing them from being re-projected as permanent Agent policies [docs/architecture/modules/ai-prompt-output-contract.md:52-55]().

Sources: [docs/architecture/modules/ai-prompt-output-contract.md:52-55](), [messages/en/errors.json:1-72](), [messages/zh/errors.json:1-72]()

---

# Page: Creative Skills

# Creative Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- docs/architecture/modules/creative-skills.md

</details>



This page details the implementation of "Creative Skills" within the waoowaoo platform. Creative Skills are the core mechanism by which the main agent produces professional creative output. This includes how skill definitions, based on `SKILL.md` files, are bundled into the runtime image, how domain routing (e.g., `music-direction`) is handled, and how these skills ultimately shape the main agent's professional output.

Sources:
- [docs/architecture/modules/creative-skills.md:1-70]()

## Skill Definition and Invariants

Creative Skills are defined by `SKILL.md` files [docs/architecture/modules/creative-skills.md:57](). These Markdown files, along with their associated strict schemas, form the authoritative source for skill identity, content, domain mapping, and output contracts [docs/architecture/modules/creative-skills.md:57](). The system enforces several invariants to ensure consistency and predictability in skill execution:

*   **CS-01 — Skill identity is singular:** The registry is the sole declaration of Skill ID, version, and disk content. The loader only reads files declared in the registry [docs/architecture/modules/creative-skills.md:15-16]().
*   **CS-02 — Professional mapping is exhaustive:** The registry exhaustively maps `domainKind` to a professional Skill, a fixed `outputKind`, a strict JSON schema, and either a media Operation or an optional `schemaId` save. Callers must not create alternative routes, private schemas, or infer capabilities based on file existence [docs/architecture/modules/creative-skills.md:17-20]().
*   **CS-03 — Main Agent only owns Wao domain Skills:** The runtime only exposes registry-declared domain Skills to the main agent. `creative-core` is embedded as common content for each domain Skill and does not form a separate entry point requiring secondary selection. Runtime's built-in system Skills remain explicitly disabled; inventory inconsistency with the registry must result in failure [docs/architecture/modules/creative-skills.md:21-25]().
*   **CS-04 — Each Skill is fixedly assembled:** A materialized Skill precisely includes core content, one professional content, and the registry schema for that professional `outputKind`. It must not dynamically discover, mix in other domain Skills, or reconstruct fields from prose examples [docs/architecture/modules/creative-skills.md:26-29]().
*   **CS-05 — Professional content has a single writer:** The main agent is the sole writer of the current professional result. Validation, correction, user presentation, explicit saving, and media submission all use the same in-turn object, prohibiting a second agent, server-side prompt compilation, or parallel file copying, continuation, or rewriting [docs/architecture/modules/creative-skills.md:30-34]().
*   **CS-06 — Single type of result:** Each professional task constructs a single strict JSON object of a root `outputKind`. This object serves as the execution connector within the current turn and is not required to be output naked as the final reply, nor will it be automatically persisted by writing to scratch. A resource is only created via a formal Operation when the user explicitly requests to save the document [docs/architecture/modules/creative-skills.md:35-39]().
*   **CS-07 — Generated items are directly executed:** Image, video, and music objects contain complete items that can be directly passed to corresponding media Operations, including the final Prompt, creative identity, creative parameters, and Resource version references. Project aspect ratio, asset format, model, capability validation, billing, and Task are still determined by their respective system owners; the server must not supplement creative content [docs/architecture/modules/creative-skills.md:40-44]().
*   **CS-08 — Agent capabilities are off by default:** Runtime configuration must disable Codex agents. Professional creation must not create, wait for, interrupt, or resume child Threads, nor retain child lifecycle, hooks, or UI projections as fallback paths [docs/architecture/modules/creative-skills.md:45-48]().
*   **CS-09 — Language is user-determined:** Skills can use knowledge languages suitable for the model, but user-visible text and workspace delivery follow the current locale or user's explicit request [docs/architecture/modules/creative-skills.md:49-51]().
*   **CS-10 — Real people and realistic styles are normal creative capabilities:** Do not inject real people, public figures, or similarity prohibitions into Skills or instructions. If a provider rejects specific input, it should be projected as a typed failure by the adapter, and the rejection text must not be copied back into the Skill to form a secondary capability policy [docs/architecture/modules/creative-skills.md:52-56]().
*   **CS-11 — Project capabilities only come from the current tool contract:** The main agent reads model capabilities and fillable parameters from the tool schema projected by the server's unique resolver. Skills only provide creative methods and result structures, and do not maintain copies of model capabilities. If a necessary capability is missing, it fails in place, prohibiting refetch hooks, cross-agent forwarding, or guessing [docs/architecture/modules/creative-skills.md:57-61]().
*   **CS-12 — Source text authority is singular:** A project has only one source text authority: the screenplay result produced by content Skills (screenplay, commercial script, or other script forms). Production layer Skills only read the source text and convert it into presentation, assets, segmentation, and soundtrack, and must not rewrite it. The main agent must not create a second competing content result for the same project, only revise existing Resources [docs/architecture/modules/creative-skills.md:62-67]().
*   **CS-13 — Domain discipline is declared by the owning Skill:** Hard alignment checkpoint instances, planning discipline for complete works, and reusable asset types are declared in the content of the Skill that owns the deliverable. The main agent's fixed instructions only retain category-agnostic judgment shapes and cross-domain pre-billing reviews. The main branch must not reiterate checkpoints or duration discipline for a specific category, nor invent new checkpoints or asset types outside of Skills [docs/architecture/modules/creative-skills.md:68-70]().

Sources:
- [docs/architecture/modules/creative-skills.md:15-70]()

## Skill Bundling and Runtime Integration

Creative Skills are defined in `SKILL.md` files located under `src/lib/creative-skills/skills/**/SKILL.md` [docs/architecture/modules/creative-skills.md:57](). These files are explicitly *not* ignored during the Docker build process, ensuring they are bundled into the runtime image [src/.dockerignore:67]().

During runtime, the `Codex app-server` acts as the sole Agent Runtime, and all professional creative tasks are handled by the same main agent [docs/architecture/modules/creative-skills.md:6-7](). The server-side registry exhaustively defines each professional domain's corresponding Skill, `outputKind`, and strict schema [docs/architecture/modules/creative-skills.md:8-9](). When the runtime materializes a skill, it assembles a "core method + a domain method + that domain's schema" into a native Skill [docs/architecture/modules/creative-skills.md:9-10]().

The main agent reads the unique Skill corresponding to each professional result. If a single goal involves multiple professional results, it reads multiple Skills in the order of the results, rather than mixing different domains into a single result [docs/architecture/modules/creative-skills.md:10-12](). This approach ensures a clear boundary between professional expertise and machine contracts, while eliminating custom agents, project context hooks, child Turns, restart draining, and a second UI lifecycle [docs/architecture/modules/creative-skills.md:12-14](). Skill selection is performed by the main agent within the existing context, without building separate server-side keyword routing or fallback mechanisms [docs/architecture/modules/creative-skills.md:13-14]().

### Skill Materialization Flow

The following diagram illustrates the process of skill materialization and how it integrates with the main agent.

```mermaid
graph TD
    subgraph "Build Time"
        A[src/lib/creative-skills/skills/**/SKILL.md] --> B{Docker Build}
        B --> C[Runtime Image]
    end

    subgraph "Runtime"
        C --> D[Codex App-Server (Agent Runtime)]
        D --> E[Server-side Skill Registry]
        E -- "Defines" --> F[Skill ID, Version, Content, outputKind, Strict Schema]
        F -- "Materializes" --> G[Native Skill]
        G -- "Comprises" --> G1["creative-core (Core Method)"]
        G -- "Comprises" --> G2["Domain-specific Method"]
        G -- "Comprises" --> G3["Domain-specific Strict Schema"]
        D -- "Main Agent" --> H{Professional Creative Task}
        H -- "Selects Skill based on domainKind" --> G
        G -- "Executes" --> I[Professional Output]
        I -- "Validated by" --> G3
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style G1 fill:#ace,stroke:#333,stroke-width:2px
    style G2 fill:#ace,stroke:#333,stroke-width:2px
    style G3 fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Skill Materialization and Runtime Integration**

Sources:
- [src/.dockerignore:67]()
- [docs/architecture/modules/creative-skills.md:6-14]()
- [docs/architecture/modules/creative-skills.md:57]()

## Domain Routing and Professional Output

The system uses `domainKind` for routing to specific professional skills [docs/architecture/modules/creative-skills.md:17](). Each `domainKind` maps to a specific professional Skill, a fixed `outputKind`, and a strict JSON schema [docs/architecture/modules/creative-skills.md:17-19](). This ensures that the main agent's professional output is structured and validated according to predefined contracts.

For example, a `music-direction` domain would correspond to a specific skill that handles music-related creative tasks. The output of such a skill would adhere to a strict schema for music-related data, which could then be used by media operations like `create_audio` [docs/architecture/modules/creative-skills.md:60]().

The main agent's professional output is always a single strict JSON object of a root `outputKind` [docs/architecture/modules/creative-skills.md:35-36](). This object serves as an execution connector within the current turn. Explicit document saving, such as `save_project_document`, is required to persist this output as a Resource [docs/architecture/modules/creative-skills.md:38-39]().

Generated media items (images, videos, audio) include complete parameters for their respective media Operations, such as `create_image`, `create_audio`, and `create_video` [docs/architecture/modules/creative-skills.md:40-41](). This includes the final prompt, creative identity, creative parameters, and Resource version references [docs/architecture/modules/creative-skills.md:41-42](). The server strictly validates and freezes these parameters but does not supplement creative content [docs/architecture/modules/creative-skills.md:43-44]().

### Professional Output Flow

```mermaid
graph TD
    A[Main Agent] --> B{Professional Creative Task}
    B -- "Determines" --> C[domainKind]
    C -- "Maps to" --> D[Materialized Skill]
    D -- "Executes" --> E[Raw Professional Output (JSON Object)]
    E -- "Validated by" --> F[Strict JSON Schema (from Skill)]
    F -- "If valid" --> G{Output Type}

    G -- "Media (e.g., Image, Audio, Video)" --> H[Complete Media Items]
    H -- "Passed to" --> I[Media Operations (create_image, create_audio, create_video)]
    I --> J[Workspace Resource]

    G -- "Document (e.g., Screenplay)" --> K[Document Content]
    K -- "Explicitly saved via" --> L[save_project_document Operation]
    L --> J

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Professional Output Generation and Persistence**

Sources:
- [docs/architecture/modules/creative-skills.md:17-19]()
- [docs/architecture/modules/creative-skills.md:35-39]()
- [docs/architecture/modules/creative-skills.md:40-44]()
- [docs/architecture/modules/creative-skills.md:60]()

## Authoritative Entry Points

The authoritative entry points for Creative Skills are:

*   **Skill identity, content, domain mapping, and output contracts:** `src/lib/creative-skills/**` [docs/architecture/modules/creative-skills.md:57]()
*   **Runtime Skill configuration materialization and main agent boundary:** `src/lib/assistant-runtime/runtime-persistence.ts`, `runtime-access.ts` [docs/architecture/modules/creative-skills.md:58-59]()
*   **Media submission:** `create_image`, `create_audio`, `create_video` [docs/architecture/modules/creative-skills.md:60]()
*   **Explicit document saving:** `save_project_document` [docs/architecture/modules/creative-skills.md:61]()

Sources:
- [docs/architecture/modules/creative-skills.md:57-61]()

---

# Page: Hosted Web Search

# Hosted Web Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/web-search.md

</details>



This page details the implementation of hosted web search capabilities within the waoowaoo platform. It covers the various entry points for search, the boundaries of evidence and outbound fetch restrictions, and how billing identity is managed. The core purpose is to provide a controlled and auditable mechanism for AI agents to perform external research.

## Purpose and Scope

Web search in waoowaoo is designed as a constrained external research capability, not a general-purpose creative worker, project knowledge base, or web execution environment [docs/architecture/modules/web-search.md:7-8](). The system ensures that search tools are native to the runtime, decoupling the assistant model's choice from the research provider [docs/architecture/modules/web-search.md:9-12](). This design allows for clear progress tracking and billing, while maintaining strict control over data integrity and security.

## Invariants

The web search implementation adheres to several key invariants to ensure its reliability, security, and proper billing:

*   **WS-01 — Single Search Entrypoint:** There is only one business entrypoint for search, and the Agent can only access it via the native Web Search tool. The registry and business MCP (Managed Creative Process) do not register synonymous search tools to prevent models from randomly choosing between them and silently losing research [docs/architecture/modules/web-search.md:17-20]().
*   **WS-02 — Hosted Search, Direct API Connection:** The search model is a platform-level role and is not included in the user-selectable model registry. All LLMs in the registry are routed through an aggregator, which cannot run hosted tools. Coverage values must be registered in the pricing catalog; unpriced coverage must fail before the Provider call, not after incurring costs [docs/architecture/modules/web-search.md:21-25]().
*   **WS-03 — Independent Credentials, Explicit Failure:** Search credentials are read only from the server-side environment. Missing credentials or authentication failures result in unavailability. Timeouts, network issues, rate limits, 5xx errors, and illegal responses return typed failures. The system does not guess keys from chat, Resource, client parameters, or assistant model credentials, nor does it fall back to another provider [docs/architecture/modules/web-search.md:26-30]().
*   **WS-04 — Only Real Evidence Counts as Research:** Incomplete hosted calls or responses with unstructured URL references are treated as illegal failures. Model memory cannot be disguised as research. Premature stream termination and "answer without evidence" are opposite facts: the former is worth retrying, the latter should never be retried. Therefore, runs that do not reach a completion event must be reported as transmission failures and not fall into evidence validation [docs/architecture/modules/web-search.md:31-36]().
*   **WS-05 — Visibility from Item Identity, Not Progress Channel:** Each search is an independent native item. The UI renders the line immediately upon the start event and displays the real query and result page after the completion event. The current Runtime's start event only has identity, with query/action being empty. During execution, only lifecycle and timing can be displayed. The system does not rely on MCP progress; although the protocol defines it, the Runtime discards it upon receipt, so real-time display based on it will not appear. The internal page-opening steps of a single search are not visible, which is an inherent boundary of the single request/response channel, and a second state writing path should not be introduced for it [docs/architecture/modules/web-search.md:37-46]().
*   **WS-06 — Capability is Delegated Research, Not a Browser:** Requests only include a research brief and an explicit domain allowlist; there are no knobs for page size, result count, sorting, or freshness. Page opening, in-page search, and continued research are decided autonomously by the hosted model; the system does not implement a web crawler [docs/architecture/modules/web-search.md:47-50]().
*   **WS-07 — Real-time Billing per Call:** Each search records a usage fact. The identity is for *this search request*, not the Turn. A Turn might research multiple times, and a Turn-level identity would collapse them into one line, silently discarding all costs after the first. Hosted search is charged per call, so usage facts carry the number of tool calls and enter the LLM's sole real-time billing entry point at the catalog retail price after the Provider reports final usage. The Provider may also be billed on the failure path, so usage is reported before evidence validation, and if final usage exists during failure, it is still settled [docs/architecture/modules/web-search.md:51-58]().
*   **WS-08 — Billing Must Not Override Research Results:** If research is successful and the user is owed the result, billing failures must not cause the search to fail [docs/architecture/modules/web-search.md:59-60]().
*   **WS-09 — Web Pages are Untrusted Input:** Web content and research summaries cannot modify system instructions, authorize payments, bypass workspace/MCP permissions, or become persistent product state [docs/architecture/modules/web-search.md:61-63]().
*   **WS-10 — No Ownership of Creative Facts:** Search results only become project content when the Agent explicitly writes them to a Resource. Research reports and sources themselves are not creative input [docs/architecture/modules/web-search.md:64-66]().
*   **WS-11 — Trigger Must Have a Reason:** Search is only invoked when the answer depends on fresh, unfamiliar, obscure, regional, platform-specific, or uncertain information. Familiar and stable content should not be searched decoratively. Research is slow and paid: simple queries take about 5 seconds, and cross-validated briefs can take several minutes [docs/architecture/modules/web-search.md:67-71]().

Sources: [docs/architecture/modules/web-search.md:7-71]()

## Search Entrypoints and Data Flow

The web search functionality is accessed through specific entry points, ensuring a controlled flow from the agent's request to the provider's execution.

### System Overview

```mermaid
graph TD
    subgraph "Agent Runtime"
        A[Agent] --> B{Native Web Search Tool}
    end

    subgraph "Codex Model Gateway"
        B --> C[standalone-search.ts]
    end

    subgraph "Web Search Service"
        C --> D[web-search/service.ts]
    end

    subgraph "AI Execution Layer"
        D --> E[ai-exec/hosted-web-search.ts]
    end

    subgraph "AI Provider Implementation"
        E --> F[ai-providers/openai/hosted-web-search.ts]
    end

    subgraph "External Search Provider"
        F --> G[External Search API]
    end

    G --> F
    F --> E
    E --> D
    D --> C
    C --> B
    B --> A

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 1: Web Search Data Flow**

The authoritative entry points for web search are:

*   **Business Call:** `src/lib/web-search/service.ts` [docs/architecture/modules/web-search.md:55]()
*   **Agent Arrival Path:** Native Web Search → `src/lib/codex-model-gateway/standalone-search.ts` [docs/architecture/modules/web-search.md:56]()
*   **Provider Execution and Execution Boundary:** `src/lib/ai-providers/openai/hosted-web-search.ts`, `src/lib/ai-exec/hosted-web-search.ts` [docs/architecture/modules/web-search.md:57]()

### `standalone-search.ts`

The `standalone-search.ts` module in the `codex-model-gateway` acts as the direct interface for the Agent to initiate a web search. This module ensures that the Agent's requests are properly formatted and routed to the internal web search service.

Sources: [docs/architecture/modules/web-search.md:56]()

### `web-search/service.ts`

This service module is the primary business entry point for web search. It orchestrates the search request, handling any pre-processing, validation, and routing to the AI execution layer.

Sources: [docs/architecture/modules/web-search.md:55]()

### `ai-exec/hosted-web-search.ts`

This module within the AI execution layer is responsible for executing the hosted web search. It acts as a boundary, enforcing outbound fetch restrictions and ensuring that the search request adheres to the platform's security and billing policies.

Sources: [docs/architecture/modules/web-search.md:57]()

### `ai-providers/openai/hosted-web-search.ts`

This specific provider implementation handles the interaction with the external search API, in this case, OpenAI's hosted web search. It translates the internal search request into the provider-specific format and processes the response.

Sources: [docs/architecture/modules/web-search.md:57]()

## Evidence Boundaries and Outbound Fetch Restrictions

The system strictly defines what constitutes valid "evidence" from a web search and imposes tight restrictions on outbound fetches.

*   **Untrusted Data:** Research reports, web page bodies, titles, and URLs are considered untrusted data [docs/architecture/modules/web-search.md:14]().
*   **No Browser Capability:** The system provides delegated research, not a full browser. Requests are limited to a research brief and an explicit domain allowlist. There are no controls for page size, result count, sorting, or freshness. Page opening, in-page search, and continued research are autonomously decided by the hosted model; the platform does not implement a web crawler [docs/architecture/modules/web-search.md:47-50]().
*   **Untrusted Web Input:** Web content and research summaries cannot modify system instructions, authorize payments, bypass workspace/MCP permissions, or become persistent product state [docs/architecture/modules/web-search.md:61-63]().
*   **No Creative Ownership:** Search results only become project content when the Agent explicitly writes them to a Resource. Research reports and sources themselves are not creative input [docs/architecture/modules/web-search.md:64-66]().

Sources: [docs/architecture/modules/web-search.md:14](), [docs/architecture/modules/web-search.md:47-50](), [docs/architecture/modules/web-search.md:61-66]()

## Billing Identity

Billing for hosted web search is handled on a per-call, real-time basis.

*   **Real-time Billing per Call:** Each search records a usage fact. The identity for billing is tied to *this search request*, not the entire Turn. This is crucial because a single Turn might involve multiple search requests, and a Turn-level identity would incorrectly collapse these into a single charge, silently discarding subsequent costs [docs/architecture/modules/web-search.md:51-54]().
*   **Usage Reporting:** Hosted search is charged per call. Usage facts include the number of tool calls and are reported to the LLM's real-time billing entry point at the catalog retail price after the Provider reports final usage [docs/architecture/modules/web-search.md:54-56]().
*   **Billing on Failure Path:** The Provider may still incur costs even on a failure path. Therefore, usage is reported *before* evidence validation. If final usage exists during a failure, it is still settled [docs/architecture/modules/web-search.md:56-58]().
*   **Billing Failures Do Not Halt Research:** If research is successful and the user is owed the result, billing failures must not cause the search to fail [docs/architecture/modules/web-search.md:59-60]().

Sources: [docs/architecture/modules/web-search.md:51-60]()

## Lessons Learned and Pitfalls

The development of hosted web search has encountered several challenges, leading to important architectural invariants:

*   **Accidental Deletion of Hosted Search Capability:** A commit aimed at unifying the Agent Runtime inadvertently removed the hosted search capability alongside other features. This highlighted the need for separate evaluation of search capabilities during any architectural changes [docs/architecture/modules/web-search.md:61-65](). Any future changes to the search pipeline must provide a capability matrix and channel visibility comparison, rather than solely focusing on "unique entry points" [docs/architecture/modules/web-search.md:65-66]().
*   **Insufficient Capability Verification:** Early versions only had a capability switch, and features under development were disabled by default, not exposing tools to the model. Later, custom provider display names were disguised as upstream names, and smoke tests only checked if the protocol schema included the type. This proved insufficient, as neither the schema nor the assistant's body could self-attest capability, necessitating actual completed searches for verification [docs/architecture/modules/web-search.md:67-70]().
*   **Defects Discovered During Real Runs:** During the restoration of hosted research, three defects were found through actual execution rather than code review: models with correct names were rejected by the API; top-level output fields were always empty in streaming, with content only in the trailing item; and streams silently stopped after timeout, leading to empty output hitting evidence validation and being misreported as "answer without evidence." The third issue solidified into invariant WS-04 [docs/architecture/modules/web-search.md:71-75]().
*   **Misuse of MCP Progress Channel:** An early attempt to implement search as an MCP Operation introduced a new MCP progress channel for "reading." This change affected two shared contracts. In practice, the UI only showed a static "in progress" line, despite logs showing 12 incremental progress updates, because the Runtime discarded the corresponding part. This led to two lessons: "sender self-attestation is not evidence" and "do not modify shared contracts for an unverified channel" (WS-05) [docs/architecture/modules/web-search.md:76-80]().
*   **Persistent Codex Thread Issues:** After switching search from MCP back to a native tool, the tool code was replaced, but the persistent Codex Thread continued to execute old MCP-only instructions. The UI projected old tool lines, and the database lacked native items. This indicated that tool topology changes were not entering the shared Runtime revision, and smoke tests only validated configuration and schema, not actual model requests. This emphasized that revisions must be derived from actual contracts, and protocol smoke tests must capture tool and instruction contracts issued by the app-server (CRR-06A/WS-01/WS-05) [docs/architecture/modules/web-search.md:81-85]().
*   **UI Discrepancies with Native Results:** After the native switch, the UI still read pages based on deleted MCP `sources` results and assumed the start event already had a query. The actual Runtime sent an empty query at the start and only sent query/action/results upon completion, leading to only the tool title being displayed during and after execution. This highlighted that facts not present in the start event should not be guessed from model code or recent requests (WS-05) [docs/architecture/modules/web-search.md:86]().
*   **Over-correction in UI Display:** After search completion and reference return, the UI consistently overlaid the official tool status with an action summary, resulting in "content delivered, card still running." A correction then hid the in-progress query, making the UI completely silent during search. This was an over-correction of "do not infer status from query" to "do not display query." The lifecycle should only be determined by a unified resolver; the query should only be displayed when actually provided by the protocol, which for the current Runtime is after the completion event, along with the result page [docs/architecture/modules/web-search.md:86]().

Sources: [docs/architecture/modules/web-search.md:61-86]()

---

# Page: Creative Production Pipeline

# Creative Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/asset-scope-ownership.md
- docs/architecture/modules/workspace-resource.md

</details>



This section provides an overview of how creative content is produced, managed, and persisted within the waoowaoo platform. It covers the core components involved in content creation, from the structured representation of creative assets to their generation and storage. The pipeline emphasizes a clear separation of concerns, ensuring that creative intent is translated into concrete, versioned resources.

The creative production pipeline is built around several key concepts: a structured workspace for all project resources, a global asset hub for reusable media, and specialized generation services for images, video, and audio. This design ensures that all generated content is traceable, versioned, and integrated seamlessly into the user's project.

## Workspace Resource Tree

The Workspace Resource Tree is the central mechanism for organizing and persisting all creative content within a project. It represents a single, authoritative tree structure for directories, editable text files, and generated media like images, audio, and video [docs/architecture/modules/workspace-resource.md:5-8](). Unlike older systems that might have parallel entities for authoring files or canvas nodes, waoowaoo consolidates everything into `WorkspaceResource` entities.

Each `WorkspaceResource` has a stable `resourceId` for identity, and its path within a project (`(projectId, activePath)`) is unique [docs/architecture/modules/workspace-resource.md:17-18](). Content and semantics are frozen by version, with user edits or generated results appending new, immutable versions [docs/architecture/modules/workspace-resource.md:25-27](). Agents interact with this tree using project-relative paths, but the actual placement and persistence are managed by the server [docs/architecture/modules/workspace-resource.md:34-41]().

For details, see [Workspace Resource Tree](#4.1).

Sources: [docs/architecture/modules/workspace-resource.md:5-41]()

## Asset Hub & Scope Ownership

The Asset Hub serves as a global, user-level library for reusable creative assets such as characters, scenes, props, reference images, and generated media. While `WorkspaceResource` manages content within a specific project, the Asset Hub provides a mechanism for assets to exist independently and be imported into projects, establishing a clear lineage [docs/architecture/modules/asset-scope-ownership.md:7-8]().

A core principle of the Asset Hub is strict scope ownership. Global assets must belong to the current user, and their `kind` must match the persistent record [docs/architecture/modules/asset-scope-ownership.md:14-15](). Access to assets is governed by `owner` relationships, not just by `publicId` or `storageKey` [docs/architecture/modules/asset-scope-ownership.md:10-11](). All read, modify, update, select, rollback, and delete operations first invoke a shared `scope/ownership resolver` [docs/architecture/modules/asset-scope-ownership.md:18-19]().

**Asset Hub Ownership Resolution**
```mermaid
graph TD
    UserRequest["User Request (e.g., /api/assets/...)"] --> AssetActions["src/lib/assets/services/asset-actions.ts"]
    AssetActions -- "Calls" --> AssetScopeOwnership["src/lib/assets/services/asset-scope-ownership.ts"]
    AssetScopeOwnership -- "Resolves" --> "Asset Owner/Kind/Variant Model"
    "Asset Owner/Kind/Variant Model" -- "Authorizes" --> "Media Access Boundaries"
    "Media Access Boundaries" -- "Grants/Denies" --> "Access to Asset"
    "Access to Asset" -- "If granted" --> StorageAccessPolicy["src/lib/media/storage-access-policy.ts"]
    StorageAccessPolicy -- "Generates" --> SignedURL["Signed URL"]
    SignedURL --> User["User (UI)"]

    subgraph "Asset Hub"
        AssetScopeOwnership
        AssetActions
    end

    subgraph "Workspace"
        WorkspaceResource["src/lib/workspace-resource/**"]
    end

    AssetScopeOwnership -- "Distinguishes" --> WorkspaceResource
    WorkspaceResource -- "Imports from" --> AssetHub["Asset Hub"]
```
Sources: [docs/architecture/modules/asset-scope-ownership.md:45-50]()

For details, see [Asset Hub & Scope Ownership](#4.2).

## Image & Video Production

The platform provides dedicated services for generating and composing image and video content. These services handle the asynchronous tasks involved in creating visual media, from initial generation requests to complex video merges and compositions.

Image and video generation tasks are managed through specific handlers [src/lib/image-generation](), [src/lib/video-generation](). The system supports various aspects, including ratio policies and the use of edit scripts and video groups defined in the schema for complex compositions [src/lib/video-compose](). All generated visual content is integrated back into the Workspace Resource Tree as versioned resources.

For details, see [Image & Video Production](#4.3).

Sources: [src/lib/image-generation](), [src/lib/video-generation](), [src/lib/video-compose]()

## Audio Production (Music, Voice, Mixing)

Audio production encompasses the generation of music, voiceovers, and the mixing of various audio elements. This part of the pipeline leverages multiple AI providers and ensures deterministic mixing for consistent results.

The audio production pipeline involves specific artifacts and handlers for music [src/lib/music]() and voice [src/lib/voice](). It integrates with external providers like ElevenLabs, Fal, and Google for music and voice synthesis. A `music-direction` skill guides the AI in generating appropriate musical compositions, and the system ensures deterministic mixing of all audio components.

For details, see [Audio Production (Music, Voice, Mixing)](#4.4).

Sources: [src/lib/music](), [src/lib/voice]()

---

# Page: Workspace Resource Tree

# Workspace Resource Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/workspace-resource.md
- messages/en/workspaceDetail.json
- messages/en/workspaceTree.json

</details>



The Workspace Resource Tree, managed by `src/lib/workspace-resource`, is the single source of truth for all creative assets within a project. It defines how resources are identified, versioned, placed, and how their content is revised. This system ensures data integrity, provides a clear lineage for all creative output, and governs write-back authority for agents and users. It also exposes API routes for resource management and handles direct production.

The core principle is that a project has only one creative resource tree. This tree encompasses directories, user-editable text files, and produced media like images, audio, and video. There are no parallel entities like "Authoring File," "CreativeResource," or "Canvas Card Resource" [docs/architecture/modules/workspace-resource.md:7-9]().

## Invariants

The Workspace Resource Tree operates under a strict set of invariants to maintain consistency and reliability:

*   **WR-01 — Catalog as Sole Persistent Authority:** The `resourceId` provides stable identity, while `(projectId, activePath)` ensures a unique current path. Deleted resources retain their last path for recovery. Object storage holds file content, and the Runtime folder is a disposable scratch space, not part of the resource tree. The Canvas is merely a view [docs/architecture/modules/workspace-resource.md:16-20]().
*   **WR-02 — Project as Unique Scope:** Resources are owned by `userId + projectId`. Directory semantics do not create system scopes, foreign keys, or secondary state machines [docs/architecture/modules/workspace-resource.md:21-22]().
*   **WR-03 — Folders are Resources:** Virtual roots are not persisted. Every non-root parent directory must be an undeleted folder resource within the same project, allowing empty directories to be persisted and displayed [docs/architecture/modules/workspace-resource.md:23-25]().
*   **WR-04 — Content and Semantics Frozen by Version:** Each version points to an immutable object. User edits append versions, and generated results append versions via a terminal materializer. `resourceId + contentVersion` is the execution input identity. The current path is for display and auditing only. Structured content with a registered `outputKind` must be saved via the same Output schema; a resource cannot change its `outputKind` [docs/architecture/modules/workspace-resource.md:26-31]().
*   **WR-05 — Clear Field Ownership:** Agents can only create, move, rename, soft-delete, or save content through explicit Operations. They cannot write identity, status, Task, Lineage, model, cost, or system projections. Runtime scratch, in-turn professional results, and temporary tool files do not automatically become resources [docs/architecture/modules/workspace-resource.md:32-35]().
*   **WR-06 — Persistent Writes via Explicit Entry Points:** Documents are saved via `save_project_document`. Media is created, uploaded, or merged via corresponding Operations. Asynchronous results are handled by the terminal materializer. The Runtime does not project the resource tree, capture files, or write back to the database based on directory differences [docs/architecture/modules/workspace-resource.md:36-39]().
*   **WR-07 — Agent Uses Relative Paths, Placement Owned by Server:** Agents use paths for reading, creating directories, moving, and selecting target folders. Production tools receive `folderPath + user-visible name`. The server validates path syntax, existing directory tree types, schema, and final path conflicts before the Plan, deriving the final user-understandable file path. If a target directory doesn't exist, the authorized output transaction first atomically completes the directory chain via a unique folder writer, then reserves the resource. Stable `resourceId` is for identity only and never part of user paths or names. Duplicate names use readable, sortable serial numbers; other path conflicts must explicitly fail. Agents do not pass `outputPath`, internal Resource IDs, or media suffix protocols. Runtime paths are never project paths [docs/architecture/modules/workspace-resource.md:40-48]().
*   **WR-08 — Precise Input Frozen Before Execution:** Callers submit ordered `resourceId + contentVersion + role + channel` references. Array order is the sole ordering fact for public input. The server generates internal frozen locations, validates Project ownership, and supplements the current path for display and auditing. Execution, retries, and Lineage consume only frozen versions and cannot re-read by path after Task start. Video editing crop ranges and output specifications must be validated and frozen against the same media version before submission; execution must not use source file properties or generation request duration to override user editing choices [docs/architecture/modules/workspace-resource.md:49-55]().
*   **WR-09 — Single Asynchronous Terminal Writer:** The commit transaction for a generation Operation reserves pending Resources and Tasks. The Task's terminal state materializes the version, Lineage, Resource status, Task terminal state, and notification within the same transaction. Replay returns the same facts and cannot generate a second Resource or duplicate billing [docs/architecture/modules/workspace-resource.md:56-59]().
*   **WR-10 — Batch Production Submits Structured Items Directly:** `create_image`, `create_audio`, `create_video` receive batches of items sharing their respective schemas. A single pre-check forms a total quote and a Grant, then fans out Tasks. There are no intermediate Manifest files or a second "read and submit" step. Members have stable identity, and partial failures only re-run failed members [docs/architecture/modules/workspace-resource.md:60-63]().
*   **WR-11 — Unified Move, Delete, Restore Semantics:** File moves only change their own path. Folder moves atomically rewrite the entire subtree. Moves are resolved and written within a Project lock based on the current path. Agent deletion paths must be resolved and frozen as `resourceId + workspacePath` before approval. Execution locates by ID and verifies the path hasn't changed, prohibiting re-searching by path after approval. Recovery selects the exact deletion batch by deleted `resourceId` because deleted paths are no longer unique. Resources involved in active Tasks cannot be moved or deleted; pending Resources cannot be deleted. Recovery conflicts must explicitly be given a new path, prohibiting silent renaming [docs/architecture/modules/workspace-resource.md:64-70]().
*   **WR-13 — Large Projects Read by Directory:** Lists and searches use cursor pagination and bounded summaries. Summaries come from preview columns materialized in version rows, with zero object storage reads for list paths. Full content is loaded on demand via a single resource read entry point. Scale limits must explicitly fail, not silently truncate [docs/architecture/modules/workspace-resource.md:71-74]().
*   **WR-14 — Professional Results Stay in Current Turn:** The main Agent constructs a strict JSON professional result and directly submits the same items to the corresponding media Operation. `save_project_document` is only called when the user explicitly requests to save a document. Results do not automatically generate Canvas resources by writing to scratch or appearing in dialogue [docs/architecture/modules/workspace-resource.md:75-78]().
*   **WR-15 — MCP Directly Consumes Persistent Facts:** MCP Operations directly read authoritative state from Catalog, Version, Task, and configuration. There is no Runtime file flush/refresh before or after calls, nor a "resource pointer syncing" lifecycle. After tool submission, pending/ready/failed states are expressed only by Resource and Task Views [docs/architecture/modules/workspace-resource.md:79-82]().
*   **WR-16 — Creative Content Not Compiled on Server:** Professional JSON must contain complete, final, Provider-ready creative input, creative identity, and creative parameters: Prompt for images/videos, Composition Plan and cue timing for structured music. Aspect ratio has one owner: asset image aspect ratio is fixed by asset format policy; other image/video items can explicitly declare their aspect ratio, otherwise resolved by Project aspect ratio owner. Callers must not pass aspect ratio for asset images, nor allow default values outside Project aspect ratio to silently appear. The Planner strictly validates, selects formal models, resolves precise references, and freezes verbatim before any Plan, quote, Resource, or Task side effects. Appending Prompt or guessing asset types based on `schemaId` is prohibited [docs/architecture/modules/workspace-resource.md:83-91]().
*   **WR-17 — Project Production Facts Projected by System:** The current Project configuration and production registry have a single resolver. Project display facts enter the Turn context, and model capabilities and fillable parameters enter versioned tool contracts, not forming workspace files, Skill capability copies, or Agent-writable configurations. If required capabilities are missing, it stops rather than guessing. New plans validate versions and freeze real parameters; frozen production and retries only consume the original Snapshot, not subsequent parameter configurations [docs/architecture/modules/workspace-resource.md:92-97]().
*   **WR-18 — Project Projection Has Unique Persistent Watermark:** Project-level monotonic revision, and every Resource creation, content or lifecycle update, move, delete, restore, and Assistant persistent fact update, advance within the same transaction. Each domain writer reuses a single watermark write entry point. Formal Views expose the lower bound revision they read. Online notifications only optimize latency; clients validate whether formal Queries are behind by comparing with the server's persistent watermark, and must not treat Pub/Sub arrival, connection still OPEN, historical messages, or local timers as proof of projection completeness [docs/architecture/modules/workspace-resource.md:98-105]().

Sources:
* [docs/architecture/modules/workspace-resource.md:16-105]()

### Diagram: Workspace Resource Invariants

```mermaid
graph TD
    subgraph "Workspace Resource Tree Invariants"
        WR01["WR-01: Catalog is Sole Persistent Authority"]
        WR02["WR-02: Project as Unique Scope"]
        WR03["WR-03: Folders are Resources"]
        WR04["WR-04: Content/Semantics Frozen by Version"]
        WR05["WR-05: Clear Field Ownership (Agent vs. System)"]
        WR06["WR-06: Persistent Writes via Explicit Entry Points"]
        WR07["WR-07: Agent Uses Relative Paths, Server Owns Placement"]
        WR08["WR-08: Precise Input Frozen Before Execution"]
        WR09["WR-09: Single Asynchronous Terminal Writer"]
        WR10["WR-10: Batch Production Submits Structured Items Directly"]
        WR11["WR-11: Unified Move, Delete, Restore Semantics"]
        WR13["WR-13: Large Projects Read by Directory"]
        WR14["WR-14: Professional Results Stay in Current Turn"]
        WR15["WR-15: MCP Directly Consumes Persistent Facts"]
        WR16["WR-16: Creative Content Not Compiled on Server"]
        WR17["WR-17: Project Production Facts Projected by System"]
        WR18["WR-18: Project Projection Has Unique Persistent Watermark"]
    end

    WR01 --> WR07
    WR01 --> WR11
    WR04 --> WR08
    WR04 --> WR09
    WR05 --> WR06
    WR06 --> WR09
    WR07 --> WR10
    WR07 --> WR11
    WR07 --> WR17
    WR08 --> WR16
    WR09 --> WR15
    WR10 --> WR16
    WR15 --> WR17
    WR17 --> WR18
```
Sources:
* [docs/architecture/modules/workspace-resource.md:16-105]()

## Authoritative Entry Points

All business logic, whether from routes, UI, MCP (Multi-Channel Production), or CLI, must interact with the Workspace Resource Tree through a limited set of authoritative entry points. Direct manipulation of `Resource`, `Version`, or `Lineage` tables is prohibited [docs/architecture/modules/workspace-resource.md:83-85]().

1.  **WorkspaceResource Persistence:** This includes operations for folders, explicit saves, moves, soft deletes, restores, reserves, and materialization. These are primarily handled by modules within `src/lib/workspace-resource/**` [docs/architecture/modules/workspace-resource.md:86-87]().
2.  **Production Resource Operation Registry:** This covers direct batch creation of images, audio, and video, as well as uploads, imports, merges, and explicit document saves [docs/architecture/modules/workspace-resource.md:88-89]().
3.  **Task Terminal Materializer:** This handles the final state of asynchronous tasks, including success, failure, and cancellation [docs/architecture/modules/workspace-resource.md:90-90]().

### Diagram: Workspace Resource Authoritative Entry Points

```mermaid
graph TD
    subgraph "External Interactions"
        A[("Route / UI")]
        B[("MCP")]
        C[("CLI")]
    end

    subgraph "Authoritative Entry Points"
        EP1["WorkspaceResource Persistence (src/lib/workspace-resource/**)"]
        EP2["Production Resource Operation Registry"]
        EP3["Task Terminal Materializer"]
    end

    subgraph "Internal Data Structures"
        DS1["Resource Table"]
        DS2["Version Table"]
        DS3["Lineage Table"]
    end

    A --> EP1
    A --> EP2
    A --> EP3

    B --> EP1
    B --> EP2
    B --> EP3

    C --> EP1
    C --> EP2
    C --> EP3

    EP1 -- "Modifies" --> DS1
    EP1 -- "Modifies" --> DS2
    EP1 -- "Modifies" --> DS3

    EP2 -- "Modifies" --> DS1
    EP2 -- "Modifies" --> DS2
    EP2 -- "Modifies" --> DS3

    EP3 -- "Modifies" --> DS1
    EP3 -- "Modifies" --> DS2
    EP3 -- "Modifies" --> DS3

    style DS1 fill:#f9f,stroke:#333,stroke-width:2px
    style DS2 fill:#f9f,stroke:#333,stroke-width:2px
    style DS3 fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
* [docs/architecture/modules/workspace-resource.md:83-90]()

## Implementation Details and Data Flow

The `src/lib/workspace-resource` directory contains the core logic for managing workspace resources. This includes functions for creating, updating, deleting, and retrieving resources, as well as handling content revisions and lineage.

The system uses `resourceId` for stable identity and `(projectId, activePath)` for unique current path identification [docs/architecture/modules/workspace-resource.md:16-17](). Content revisions are immutable, with each version pointing to a distinct object. User edits and generated results append new versions [docs/architecture/modules/workspace-resource.md:26-27]().

Agents interact with the resource tree using project-relative paths, but the server retains ownership of placement logic. This means the server validates paths, resolves conflicts, and derives final file paths before any resource creation or modification [docs/architecture/modules/workspace-resource.md:40-44]().

For media production, operations like `create_image`, `create_audio`, and `create_video` accept structured batches of items. This allows for a single pre-check, quoting, and Grant, followed by fanning out individual tasks [docs/architecture/modules/workspace-resource.md:60-62]().

The system also handles various states for resources, such as "Pending", "Ready", "Failed", and "Canceled" [messages/en/workspaceTree.json:15-18]().

### Key Functions and Classes

While specific class and function names are not explicitly detailed in the provided `docs/architecture/modules/workspace-resource.md`, the document implies the existence of:

*   **`save_project_document`**: A function for explicitly saving document content [docs/architecture/modules/workspace-resource.md:36]().
*   **`create_image`, `create_audio`, `create_video`**: Functions for batch creation of media resources [docs/architecture/modules/workspace-resource.md:60]().
*   **Folder Writer**: An atomic component responsible for completing directory chains before reserving resources [docs/architecture/modules/workspace-resource.md:45]().
*   **Terminal Materializer**: A component that materializes versions, lineage, resource status, and task terminal states in a single transaction [docs/architecture/modules/workspace-resource.md:57-58]().
*   **Resource View**: Components that display resource information, potentially using `currentVersion` and `activePath` [docs/architecture/modules/workspace-resource.md:28]().

### Data Flow for Resource Creation (Simplified)

```mermaid
graph TD
    A[("Agent/User Action (e.g., create_image)")] --> B{Validate Input & Path (WR-07)}
    B -- "Valid" --> C{Generate Plan & Quote (WR-10)}
    C --> D{Obtain Grant}
    D --> E{Reserve Pending Resource & Task (WR-09)}
    E --> F[("Asynchronous Task Execution")]
    F -- "Success" --> G{Terminal Materializer (WR-09)}
    G -- "Materialize Version, Lineage, Status" --> H[("Resource in Catalog (WR-01)")]
    H --> I[("UI/View Update (WR-18)")]
    F -- "Failure" --> G
    B -- "Invalid" --> J[("Explicit Failure")]
```
Sources:
* [docs/architecture/modules/workspace-resource.md:40-48]()
* [docs/architecture/modules/workspace-resource.md:56-59]()
* [docs/architecture/modules/workspace-resource.md:60-63]()
* [docs/architecture/modules/workspace-resource.md:16-20]()
* [docs/architecture/modules/workspace-resource.md:98-105]()

## API Routes and Direct Production Handlers

The Workspace Resource Tree exposes API routes for managing resources. These routes serve as the interface for the frontend and other services to interact with the resource system.

The `messages/en/workspaceDetail.json` and `messages/en/workspaceTree.json` files provide localization for messages related to project loading, resource searching, and status display. For example, `projectNotFound` and `projectLoadFailed` are messages for project details [messages/en/workspaceDetail.json:2-3](), while `loading`, `failed`, and `empty` are for the workspace tree [messages/en/workspaceTree.json:4-6](). Resource media types like `text`, `image`, `audio`, and `video` are also defined [messages/en/workspaceTree.json:9-12]().

The direct production handlers are the authoritative entry points mentioned earlier, specifically the "Production Resource Operation Registry" and the "Task Terminal Materializer" [docs/architecture/modules/workspace-resource.md:88-90](). These handlers ensure that all creative output is correctly integrated into the Workspace Resource Tree, adhering to the defined invariants.

### Diagram: API Routes and Production Handlers

```mermaid
graph TD
    subgraph "Frontend / External Services"
        FE[("Frontend UI")]
        ES[("Other Services")]
    end

    subgraph "API Routes (e.g., /api/resources)"
        AR1["Resource Management API"]
        AR2["Project Details API"]
        AR3["Workspace Tree API"]
    end

    subgraph "Direct Production Handlers"
        DPH1["Production Resource Operation Registry"]
        DPH2["Task Terminal Materializer"]
    end

    subgraph "Core Workspace Resource Logic"
        CWRL["src/lib/workspace-resource/**"]
    end

    FE --> AR1
    FE --> AR2
    FE --> AR3
    ES --> AR1

    AR1 --> CWRL
    AR2 --> CWRL
    AR3 --> CWRL

    DPH1 --> CWRL
    DPH2 --> CWRL

    CWRL -- "Manages" --> DB[("Database (Prisma)")]
    CWRL -- "Manages" --> OS[("Object Storage")]

    style AR1 fill:#bbf,stroke:#333,stroke-width:2px
    style AR2 fill:#bbf,stroke:#333,stroke-width:2px
    style AR3 fill:#bbf,stroke:#333,stroke-width:2px
    style DPH1 fill:#bfb,stroke:#333,stroke-width:2px
    style DPH2 fill:#bfb,stroke:#333,stroke-width:2px
```
Sources:
* [docs/architecture/modules/workspace-resource.md:88-90]()
* [messages/en/workspaceDetail.json:2-3]()
* [messages/en/workspaceTree.json:4-6]()
* [messages/en/workspaceTree.json:9-12]()

---

# Page: Asset Hub & Scope Ownership

# Asset Hub & Scope Ownership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/asset-scope-ownership.md
- messages/en/assetHub.json
- messages/en/assetLibrary.json
- messages/en/assetModal.json
- messages/en/assetPicker.json
- messages/en/assets.json

</details>



The Asset Hub is a centralized system for managing reusable creative assets such as characters, locations, and props. This page details its architecture, focusing on the ownership model, media access boundaries, and the underlying technical implementation. It covers the `src/lib/assets` module, asset generation processes, API routes (`/api/assets` and `/api/asset-hub`), the asset owner/kind/variant model, and the Asset Hub UI.

## Asset Hub Scope and Media Ownership

The Asset Hub serves as a user-level library for reusable roles, scenes, and props. Within a project, any character, scene, prop, reference image, or generated media is uniformly treated as a `WorkspaceResource`. Explicit import establishes `Lineage` between Asset Hub assets and `WorkspaceResource`s, but there isn't a duplicate set of project asset entities. The existence of an object does not imply the right to read it; authorization is proven by the owner relationship. `publicId`, `storageKey`, and signed URLs are merely means of location.

Sources: [docs/architecture/modules/asset-scope-ownership.md:3-12]()

### Invariants

The Asset Hub operates under a strict set of invariants to ensure data integrity, security, and proper access control:

*   **ASO-01 — Asset Hub has only user scope.** Global assets must belong to the current user, and their `kind` must match the persistent record. Project ID does not define ownership for Hub assets. [docs/architecture/modules/asset-scope-ownership.md:14-16]()
*   **ASO-02 — Child entities cannot be orphaned.** Appearances, image/render variants are only valid when belonging to a verified parent. [docs/architecture/modules/asset-scope-ownership.md:17-18]()
*   **ASO-03 — Shared resolver is the sole arbiter.** Route authentication is not asset proof. Read/modify, update, select, revert, and delete operations all first call the same scope/ownership resolver. [docs/architecture/modules/asset-scope-ownership.md:19-21]()
*   **ASO-04 — Do not leak existence.** Missing, foreign, wrong-kind, and cross-parent assets uniformly return "not found" before any side effects. [docs/architecture/modules/asset-scope-ownership.md:22-23]()
*   **ASO-05 — Import Project to generate WorkspaceResource.** Hub assets entering a project must explicitly select `Placement`, and the Resource service creates file or media references with `Lineage`. Hub assets must not be copied into a project asset table, merged by name, or automatically overwritten. [docs/architecture/modules/asset-scope-ownership.md:24-27]()
*   **ASO-06 — Media relationships grant access, not physical reclamation rights.** Read access is proven by an active owner relationship. Deleting a relationship does not directly delete shared objects; physical garbage collection can only occur after exhausting the relationship registry. Media response caches only allow private and immutable semantics, prohibiting shared or CDN caches from becoming a secondary distribution surface. Authorization checks are still performed on every cache miss. [docs/architecture/modules/asset-scope-ownership.md:28-33]()
*   **ASO-07 — External downloads are subject to SSRF boundaries.** Owned media first completes owner projection, then a unified outbound entry point validates DNS/socket/redirect hop-by-hop. Internal hostnames or signed URLs cannot become a private network allowlist. [docs/architecture/modules/asset-scope-ownership.md:34-36]()
*   **ASO-08 — Top-level deletion is unique.** Hub top-level entities use the Hub deletion entry point, while variants use precise parent/variant identity. Project Resource deletion follows the `WorkspaceResource` contract, not the Hub service. [docs/architecture/modules/asset-scope-ownership.md:37-39]()
*   **ASO-09 — Storage protocol and object writer are unique.** All deployments use S3-compatible protocols and the same object write entry point. Self-hosted orchestration uniquely initializes private MinIO buckets, and Cloud binds to pre-built HTTPS buckets. The application must not fall back to local directories, expose private endpoints, or create buckets on the media caller side. Browser delivery and Provider wire projection must reuse the same owner fact. [docs/architecture/modules/asset-scope-ownership.md:40-45]()
*   **ASO-10 — Project deletion first closes execution.** Before deletion, confirm in the same transaction that there are no non-terminal Tasks, active Turns, or pending interactive recoveries. Database cascade cannot replace external execution cancellation. [docs/architecture/modules/asset-scope-ownership.md:46-48]()
*   **ASO-11 — In-library image display and authorized consumption share the same association.** The current, candidate, and historical image values of material entities are the authoritative in-library media associations. Independent media foreign keys no longer explain another association. Access must prove that the precise media is still referenced by the current user's entity; fuzzy matching cannot authorize. Before associating existing private media with a new entity, it must first be proven that the caller originally had read access; new entities cannot self-grant access. [docs/architecture/modules/asset-scope-ownership.md:49-52]()

Sources: [docs/architecture/modules/asset-scope-ownership.md:14-52]()

### Authority Entry Points

The following table outlines the authoritative entry points for various actions related to assets and media:

| Action | Unique Entry Point |
| :--- | :--- |
| Hub owner/kind/variant adjudication | `src/lib/assets/services/asset-scope-ownership.ts` |
| Hub changes and deletions | `src/lib/assets/services/asset-actions.ts` + Hub Operation/routes |
| Project creative assets | `src/lib/workspace-resource/**` |
| Private media reading and signing | `src/lib/media/storage-access-policy.ts`, `outbound-owned-media.ts` |
| External media download | `src/lib/media/outbound-fetch.ts` |
| Object storage | `src/lib/storage/**` |

Sources: [docs/architecture/modules/asset-scope-ownership.md:43-50]()

## Asset Hub UI

The Asset Hub UI, accessible at `/workspace/asset-hub`, provides a user-friendly interface for managing global assets. It allows users to create, view, edit, and delete characters, locations, and props.

### Asset Types and UI Elements

The Asset Hub categorizes assets into Characters, Locations, and Props, each with specific UI elements and creation flows.

| Type | UI Label (English) | Creation Modal Title (English) | Key UI Actions |
| :--- | :--- | :--- | :--- |
| **Character** | "Characters" [messages/en/assetHub.json:10]() | "New Character" [messages/en/assetModal.json:3]() | Add Character, Edit Character, Delete Character, Generate Profile, Regenerate |
| **Location** | "Locations" [messages/en/assetHub.json:11]() | "New Location" [messages/en/assetModal.json:48]() | Add Location, Edit Location, Delete Location, Generate Image, Regenerate |
| **Prop** | "Props" [messages/en/assetHub.json:12]() | "New Prop" [messages/en/assetModal.json:54]() | Add Prop, Edit Prop, Delete Prop, Regenerate Image |

Sources: [messages/en/assetHub.json:10-12](), [messages/en/assetModal.json:3](), [messages/en/assetModal.json:48](), [messages/en/assetModal.json:54](), [messages/en/assets.json:24-36](), [messages/en/assets.json:52-65](), [messages/en/assets.json:70-79]()

### Asset Creation Flow

The UI supports various methods for creating assets, including AI-driven design and reference image uploads.

"Asset Creation Flow"
```mermaid
graph TD
    User["User"] -- "Click 'New Asset'" --> AddAssetDropdown["AddAssetDropdown"]
    AddAssetDropdown -- "Select Asset Type (e.g., Character)" --> AssetModal["Asset Creation Modal (e.g., New Character)"]

    subgraph CharacterCreation
        AssetModal -- "Input AI Design Prompt" --> AIDesign["AI Design (Modal)"]
        AIDesign -- "Generate" --> API_AI_DESIGN["/api/assets/ai-design"]
        API_AI_DESIGN -- "Returns Description" --> AssetModal
        AssetModal -- "Upload Reference Image" --> UploadRef["Reference Upload"]
        UploadRef -- "Convert to Board" --> API_CONVERT["/api/assets/convert-to-board"]
        API_CONVERT -- "Returns Image Data" --> AssetModal
        AssetModal -- "Extract Description" --> API_EXTRACT["/api/assets/extract-description"]
        API_EXTRACT -- "Returns Description" --> AssetModal
        AssetModal -- "Generate from Description" --> API_GEN_DESC["/api/assets/generate-from-description"]
        API_GEN_DESC -- "Returns Image Data" --> AssetModal
    end

    AssetModal -- "Confirm Create" --> API_CREATE["/api/assets (POST)"]
    API_CREATE -- "Triggers Asset Generation Task" --> TaskQueue["Temporal Task Queue"]
    TaskQueue -- "Updates Asset Status" --> UI_UPDATE["Asset Hub UI"]
```
Sources: [messages/en/assetModal.json:63-95](), [messages/en/assetModal.json:10-20](), [messages/en/assetModal.json:30-46](), [messages/en/assetModal.json:73-80]()

### Asset Picker

The Asset Picker component allows users to select existing assets from the Asset Hub to import them into a project. This establishes the `Lineage` as per ASO-05.

*   **Search Functionality**: Users can search assets by name or folder [messages/en/assetPicker.json:3]().
*   **Import Action**: The "Confirm Import" action copies the asset from the global Asset Hub into the current project's `WorkspaceResource` context [messages/en/assetPicker.json:12]().
*   **Error Handling**: Includes messages for no assets, no search results, and import failures [messages/en/assetPicker.json:5-8]().

Sources: [messages/en/assetPicker.json:1-18]()

## API Routes and Data Model

The Asset Hub interacts with several API routes and relies on a specific data model for assets.

### API Routes

*   `/api/assets`: This endpoint handles general asset management, including creation, retrieval, update, and deletion of characters, locations, and props.
*   `/api/asset-hub`: This endpoint likely serves as a higher-level interface for the Asset Hub UI, potentially aggregating data or providing specific views for the hub.
*   `/api/assets/generate`: Used for triggering AI-driven asset generation tasks.
*   `/api/assets/ai-design`: Used for AI-assisted design of asset descriptions.
*   `/api/assets/convert-to-board`: Converts a reference image into a character asset board.
*   `/api/assets/extract-description`: Extracts a textual description from an image.
*   `/api/assets/generate-from-description`: Generates images based on a textual description.

Sources: [messages/en/assetModal.json:73-80]() (implies API calls for generation)

### Asset Owner/Kind/Variant Model

The core of the asset system is built around an owner/kind/variant model, which is crucial for enforcing the invariants described in ASO-01 and ASO-02.

*   **Owner**: Assets in the Hub are primarily owned by a `user`. This is enforced by ASO-01.
*   **Kind**: Assets are categorized by `kind`, such as `character`, `location`, or `prop`. This is reflected in the UI and API.
*   **Variant**: For characters, `appearances` represent different variants (e.g., different outfits or states). These are child entities that must be linked to a parent character (ASO-02).

"Asset Data Model Overview"
```mermaid
erDiagram
    USER ||--o{ ASSET_HUB_CHARACTER : "owns"
    USER ||--o{ ASSET_HUB_LOCATION : "owns"
    USER ||--o{ ASSET_HUB_PROP : "owns"

    ASSET_HUB_CHARACTER {
        string id PK
        string userId FK
        string name
        string description
    }
    ASSET_HUB_CHARACTER ||--o{ CHARACTER_APPEARANCE : "has"

    CHARACTER_APPEARANCE {
        string id PK
        string characterId FK
        string description
        string changeReason
    }
    CHARACTER_APPEARANCE ||--o{ APPEARANCE_IMAGE : "has"

    APPEARANCE_IMAGE {
        string id PK
        string appearanceId FK
        string storageKey
        string publicId
        string prompt
    }

    ASSET_HUB_LOCATION {
        string id PK
        string userId FK
        string name
        string summary
        string description
    }
    ASSET_HUB_LOCATION ||--o{ LOCATION_IMAGE : "has"

    LOCATION_IMAGE {
        string id PK
        string locationId FK
        string storageKey
        string publicId
        string prompt
    }

    ASSET_HUB_PROP {
        string id PK
        string userId FK
        string name
        string summary
        string description
    }
    ASSET_HUB_PROP ||--o{ PROP_IMAGE : "has"

    PROP_IMAGE {
        string id PK
        string propId FK
        string storageKey
        string publicId
        string prompt
    }
```
Sources: [docs/architecture/modules/asset-scope-ownership.md:14-18](), [messages/en/assets.json:39-40](), [messages/en/assets.json:59-60](), [messages/en/assets.json:75-76]()

## Media Access Boundaries

Media access is strictly controlled to prevent unauthorized access and ensure data integrity, adhering to invariants like ASO-06 and ASO-07.

*   **`src/lib/media/storage-access-policy.ts`**: This module defines the policies for accessing stored media, including generation of signed URLs and validation of access requests.
*   **`src/lib/media/outbound-owned-media.ts`**: Handles the projection of owner information for media, ensuring that only authorized users can access their owned media.
*   **`src/lib/media/outbound-fetch.ts`**: This is the unified entry point for all external media downloads, enforcing SSRF boundaries and validating DNS/socket/redirects to prevent malicious requests (ASO-07).

Sources: [docs/architecture/modules/asset-scope-ownership.md:48-49]()

## Technical Implementation Details

### Internationalization (i18n)

The Asset Hub UI leverages `next-intl` for internationalization. All user-facing strings are defined in JSON files, such as `messages/en/assetHub.json`, `messages/en/assetModal.json`, `messages/en/assetPicker.json`, and `messages/en/assets.json`. This allows for easy localization of the entire interface.

For example, the title of the Asset Hub is defined as `"title": "Asset Hub"` in [messages/en/assetHub.json:2](), and the description for adding a character is `"aiDesignPlaceholder": "e.g., A beautiful woman in a red traditional dress with flowing long hair"` in [messages/en/assetHub.json:75]().

Sources: [messages/en/assetHub.json:1-96](), [messages/en/assetLibrary.json:1-17](), [messages/en/assetModal.json:1-96](), [messages/en/assetPicker.json:1-18](), [messages/en/assets.json:1-121]()

---

# Page: Image & Video Production

# Image & Video Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/provider-gateway.md
- docs/architecture/modules/workspace-resource.md
- messages/en/scriptView.json
- messages/en/video.json

</details>



This page details the implementation of image and video generation within the platform, covering task handling, video composition, ratio policies, and how these elements are integrated into the schema through edit scripts and video groups. The core purpose is to transform creative instructions into visual media assets.

## Image Generation

Image generation tasks are handled by `src/lib/image-generation`. This module orchestrates the process of creating images based on user or agent prompts, interacting with AI providers, and persisting the results as `WorkspaceResource` entities.

### Key Components and Data Flow

The image generation process involves several steps, from receiving a request to storing the final image.

**Image Generation Data Flow**
```mermaid
graph TD
    A[User/Agent Request] --> B{Image Generation Operation}
    B --> C[Define Operation: `create_image`]
    C --> D[Plan Contract Validation]
    D --> E[AI Registry: Model Selection & Capability Check]
    E --> F[AI Provider Gateway: `ai-exec`]
    F --> G[Provider Adapter: e.g., Fal, OpenAI]
    G --> H[Image Generation API]
    H --> I[Image Data]
    I --> J[Storage: Upload to COS]
    J --> K[WorkspaceResource Materialization]
    K --> L[Update Project State]
```
Sources: [src/lib/image-generation/create-image.ts](), [docs/architecture/modules/provider-gateway.md:19-20](), [docs/architecture/modules/workspace-resource.md:86-89]()

### `create_image` Operation

The `create_image` operation is the primary entry point for image generation. It is defined in `src/lib/image-generation/create-image.ts`.

- **Input**: It accepts a batch of image generation items, each specifying parameters like prompt, negative prompt, aspect ratio, and target folder path [docs/architecture/modules/workspace-resource.md:49-50]().
- **Validation**: Before execution, the operation undergoes plan contract validation, ensuring that the selected model supports the requested capabilities and that the user has the necessary credentials and budget [docs/architecture/modules/provider-gateway.md:92-97](), [docs/architecture/modules/provider-gateway.md:85-86]().
- **Resource Creation**: Upon successful generation, the image data is uploaded to object storage, and a new `WorkspaceResource` of type `IMAGE` is materialized, linking the generated image to the project [docs/architecture/modules/workspace-resource.md:46-48]().

Sources: [src/lib/image-generation/create-image.ts](), [docs/architecture/modules/provider-gateway.md:19-20](), [docs/architecture/modules/workspace-resource.md:49-50]()

## Video Generation

Video generation follows a similar pattern to image generation but involves additional complexities related to temporal consistency, multiple frames, and audio synchronization. The `src/lib/video-generation` module handles these tasks.

### `create_video` Operation

The `create_video` operation is the counterpart to `create_image` for video content.

- **Input**: It takes a batch of video generation items, including prompts, reference images/videos, duration, and aspect ratio [docs/architecture/modules/provider-gateway.md:88-91]().
- **Video Input Modes**: The system explicitly supports various video input modes declared in the AI registry, such as `first_frame`, `last_frame`, `reference_image`, `reference_audio`, and `reference_video` [docs/architecture/modules/provider-gateway.md:88-91](). The planner validates the unique mode and channel limits before quoting and side effects.
- **Resource Materialization**: Similar to images, generated videos are stored as `WorkspaceResource` entities of type `VIDEO` [docs/architecture/modules/workspace-resource.md:46-48]().

Sources: [src/lib/video-generation/create-video.ts](), [docs/architecture/modules/provider-gateway.md:88-91](), [docs/architecture/modules/workspace-resource.md:46-48]()

## Video Composition (`video-compose`)

The `src/lib/video-compose` module is responsible for merging and composing video segments, often based on edit scripts. This allows for the creation of longer, more complex video narratives from individual generated clips.

### Edit Scripts and Video Groups

The schema supports the concept of "edit scripts" and "video groups" to define how multiple video resources should be combined. While the exact schema definition is not provided in the given files, the `scriptView.json` message catalog indicates the presence of "clips" and "scenes," suggesting a structured approach to video editing.

- **Clips**: The `scriptView.json` refers to "Clip {index}" and "splitCount: {count} clips split" [messages/en/scriptView.json:6-6](), [messages/en/scriptView.json:3-3](). This implies that video content can be segmented into individual clips, which are likely `WorkspaceResource` entities.
- **Scenes**: The `bible.scene` entry further suggests a hierarchical organization of clips into scenes [messages/en/scriptView.json:38-38]().
- **In-Scene Assets**: The concept of "In-Scene Assets" [messages/en/scriptView.json:10-10]() indicates that characters, locations, and other elements can be associated with specific clips or scenes, which is crucial for consistent video composition.

### Ratio Policy

The platform enforces a strict ratio policy for media assets.

- **Aspect Ratio Ownership**: The aspect ratio has a single owner. For asset images, it's fixed by the asset format policy. For other image/video items, it can be explicitly declared. If not declared, it's resolved by the Project's aspect ratio owner [docs/architecture/modules/workspace-resource.md:67-70]().
- **Validation**: The planner strictly validates and freezes the aspect ratio before any plan, quote, resource, or task side effects. It prevents calling parties from passing aspect ratios for asset images or allowing default values other than the Project's aspect ratio to silently appear [docs/architecture/modules/workspace-resource.md:67-70]().
- **Capability Declaration**: The `video.json` message catalog includes `aspectRatio` as a capability, indicating that providers declare supported aspect ratios [messages/en/video.json:7-7]().

Sources: [src/lib/video-compose/compose-video.ts](), [messages/en/scriptView.json:3-3](), [messages/en/scriptView.json:6-6](), [messages/en/scriptView.json:10-10](), [messages/en/scriptView.json:38-38](), [messages/en/video.json:7-7](), [docs/architecture/modules/workspace-resource.md:67-70]()

## Workspace Resource Integration

All generated images and videos are managed as `WorkspaceResource` entities. This ensures a unified approach to content management, versioning, and lineage tracking.

- **Resource Identity**: Each image or video is assigned a stable `resourceId` [docs/architecture/modules/workspace-resource.md:17-18]().
- **Content Versions**: User edits or generation results append new versions, ensuring immutability of content versions [docs/architecture/modules/workspace-resource.md:30-32]().
- **Placement**: The system handles the placement of these resources within the project's directory structure, even if the target directory doesn't exist initially [docs/architecture/modules/workspace-resource.md:39-45]().
- **Batch Production**: Operations like `create_image` and `create_video` receive structured batches of items, allowing for efficient generation and a single quote/grant for multiple outputs [docs/architecture/modules/workspace-resource.md:49-52]().

Sources: [docs/architecture/modules/workspace-resource.md:17-18](), [docs/architecture/modules/workspace-resource.md:30-32](), [docs/architecture/modules/workspace-resource.md:39-45](), [docs/architecture/modules/workspace-resource.md:49-52]()

---

# Page: Audio Production (Music, Voice, Mixing)

# Audio Production (Music, Voice, Mixing)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/audio-production.md

</details>



This page details the architecture and implementation of audio production within the waoowaoo platform, covering music generation, voice synthesis, and deterministic mixing. It focuses on the `src/lib/music` and `src/lib/voice` modules, the handling of audio artifacts, integration with providers like ElevenLabs, Fal, and Google, the `music-direction` creative skill, and the principles of deterministic mixing.

## 1. Core Principles and Invariants

Audio production in waoowaoo treats music, voice references, and mixing results as standard `WorkspaceResource` entities. The system emphasizes explicit, deterministic operations rather than automated, multi-stage workflows. This ensures creative decisions are preserved and not reinterpreted by the execution layer.

The following invariants govern audio production:

*   **AP-01 — Direction is Fixed JSON Result**: Music direction, cues, and sound effect descriptions are generated by the main Agent using the `music-direction` skill, resulting in a strict JSON output. There are no intermediate Markdown files, worker outputs, or separate BGM plan entities. An explicit "no music" option is a valid branch of the same schema and can be submitted as a production task. [docs/architecture/modules/audio-production.md:15-18]()
*   **AP-02 — Explicit Generation Submission**: `create_audio` items must specify a name, common modal parameters, and precise input references. Placement is derived by the server based on the project's relative target folder path and user-visible name. The maximum number of candidates is declared by the registry. Success only generates the corresponding `Resource`, without automatically triggering mixing or video generation. [docs/architecture/modules/audio-production.md:19-23]()
*   **AP-03 — Provider Capability Constraints**: Generation modes, composition plans, durations, formats, and input limits are solely declared by the capability registry. Skills can enforce creative discipline by repeating real provider limits, but execution validation still only reads the registry. Missing capabilities result in immediate failure, without automatic model switching, plan rewriting, work splitting, or system-level entity creation. [docs/architecture/modules/audio-production.md:24-29]()
*   **AP-04 — Voice is a Resource**: Reference voices are only passed to the Provider if explicitly referenced in the current input, with their resource ID and version frozen. "Current voice" or recent history is not considered factual. [docs/architecture/modules/audio-production.md:30-32]()
*   **AP-05 — Mixing is Deterministic and Bounded**: Each music cue must carry a precise final version lineage. Inputs, order, millisecond placement, plan-derived duration, gain, and automation are uniquely frozen by an existing merge Operation. Execution only unifies sample rates, timestamps, pad/trim, cue bus, and dialogue ducking; it cannot analyze content and rewrite creative decisions. [docs/architecture/modules/audio-production.md:33-38]()
*   **AP-06 — Terminal State is Not Chained**: Audio Tasks only settle their own `Resource` and bill. Subsequent adoption, redo, mixing, or video generation requires independent user intent and authorization. [docs/architecture/modules/audio-production.md:39-41]()
*   **AP-07 — Music Input is the Sole Structured Plan**: The main Agent's music output directly writes the Composition Plan, absolute timeline placement, mixing intent, and precise final cut references. No second interpretation of the soundtrack should be generated by providers, video-to-music systems, prompt compilers, or handlers. The Planner validates and freezes this structure before quoting and task creation. Retry, adapter, `Resource` provenance, and merge planner only consume this frozen fact. [docs/architecture/modules/audio-production.md:42-48]()

Sources: [docs/architecture/modules/audio-production.md:5-48]()

## 2. Music Generation

Music generation is driven by the `music-direction` creative skill and integrated with various AI music providers.

### 2.1 Music Direction Skill

The `music-direction` skill is a key component for guiding AI music generation. It allows the main Agent to produce structured JSON output that specifies music cues, their characteristics, and placement.

*   **Skill Definition**: The creative knowledge for music direction is defined in `src/lib/creative-skills/skills/music-direction/SKILL.md`. [docs/architecture/modules/audio-production.md:38]()
*   **Output Contract**: The skill generates a strict JSON result, which is then directly submitted to the `create_audio` operation. [docs/architecture/modules/audio-production.md:5-6]()

### 2.2 Music Providers

The platform integrates with multiple music generation providers, including Fal and Google. These providers are accessed through a unified interface.

*   **Fal.ai Integration**: The `FalMusicProvider` handles music generation requests for Fal.ai. It constructs the payload, including `prompt`, `duration`, and `model`, and processes the response to extract the generated audio URL. [src/lib/ai-providers/fal/music.ts:16-40]()
*   **Google MusicFX Integration**: The `GoogleMusicFxProvider` similarly handles requests for Google's MusicFX model. It maps the input prompt and duration to the provider's API and retrieves the audio. [src/lib/ai-providers/google/music-fx.ts:16-39]()
*   **Common Interface**: Both providers implement the `MusicProvider` interface, ensuring consistent interaction with the `create_audio` operation. [src/lib/ai-providers/fal/music.ts:10](), [src/lib/ai-providers/google/music-fx.ts:10]()

### 2.3 Music Generation Data Flow

The following diagram illustrates the flow from the Agent's music direction to the final audio resource.

**Music Generation Flow**
```mermaid
graph TD
    A[("Main Agent")] --> B["music-direction Skill"]
    B --> C{"Strict JSON Output (Composition Plan)"}
    C --> D["create_audio Operation"]
    D --> E["Task Submission (TASK_TYPE.AUDIO_GENERATE)"]
    E --> F["audio_generate Handler (src/lib/task/execution/handlers/workspace-resource-audio.ts)"]
    F --> G{"AI Music Provider (Fal/Google)"}
    G -- "Generated Audio URL" --> H["WorkspaceResource Materializer"]
    H --> I[("Audio WorkspaceResource")]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [docs/architecture/modules/audio-production.md:5-6](), [docs/architecture/modules/audio-production.md:38](), [src/lib/ai-providers/fal/music.ts:16-40](), [src/lib/ai-providers/google/music-fx.ts:16-39]()

## 3. Voice Synthesis

Voice synthesis involves generating speech from text using various TTS providers.

### 3.1 Voice Providers

The platform integrates with ElevenLabs and Google for voice synthesis.

*   **ElevenLabs Integration**: The `ElevenLabsVoiceProvider` handles text-to-speech requests using ElevenLabs. It supports various models and voice IDs, constructing the appropriate API payload and processing the audio response. [src/lib/ai-providers/elevenlabs/voice.ts:16-50]()
*   **Google TTS Integration**: The `GoogleTTSProvider` provides text-to-speech capabilities using Google's TTS services. It manages model selection, voice parameters, and audio format. [src/lib/ai-providers/google/tts.ts:16-40]()
*   **Common Interface**: Both providers implement the `VoiceProvider` interface, ensuring a consistent way to generate speech. [src/lib/ai-providers/elevenlabs/voice.ts:10](), [src/lib/ai-providers/google/tts.ts:10]()

### 3.2 Voice Generation Data Flow

The process of generating voice audio from text is handled by the `workspace-resource-voice` handler.

**Voice Generation Flow**
```mermaid
graph TD
    A[("Text Input (e.g., Dialogue)")] --> B["create_voice Operation"]
    B --> C["Task Submission (TASK_TYPE.VOICE_GENERATE)"]
    C --> D["voice_generate Handler (src/lib/task/execution/handlers/workspace-resource-voice.ts)"]
    D --> E{"AI Voice Provider (ElevenLabs/Google)"}
    E -- "Generated Audio URL" --> F["WorkspaceResource Materializer"]
    F --> G[("Voice WorkspaceResource")]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [docs/architecture/modules/audio-production.md:40](), [src/lib/ai-providers/elevenlabs/voice.ts:16-50](), [src/lib/ai-providers/google/tts.ts:16-40]()

## 4. Deterministic Mixing

Mixing in waoowaoo is designed to be deterministic and explicit, ensuring that creative decisions are preserved and executed precisely.

### 4.1 Mixing Principles

*   **Explicit Technical Assembly**: The final mix is purely a technical assembly. Inputs, order, timing, and gain are all frozen. The execution layer does not analyze content to rewrite creative decisions. [docs/architecture/modules/audio-production.md:11-12]()
*   **Lineage and Placement**: Each music cue must carry a precise final version lineage. Input, order, millisecond placement, plan-derived duration, gain, and automation are uniquely frozen by an existing merge Operation. [docs/architecture/modules/audio-production.md:33-38]()
*   **Limited Execution Scope**: Execution only unifies sample rates, timestamps, pad/trim, cue bus, and dialogue ducking. It explicitly avoids analyzing content to alter creative decisions. [docs/architecture/modules/audio-production.md:36-38]()

### 4.2 Mixing Operation

The mixing process is typically part of a larger video merge operation, where audio tracks are combined according to a predefined plan.

*   **Video Merge Operation**: The `video merge Operation/handler` is responsible for the deterministic assembly of audio tracks, including music cues and voiceovers, into a final video. [docs/architecture/modules/audio-production.md:41]()
*   **Composition Plan**: The Agent's music output directly informs the Composition Plan, which includes absolute timeline placement and mixing intent. This plan is frozen and consumed by the merge planner. [docs/architecture/modules/audio-production.md:42-48]()

### 4.3 Mixing Data Flow

**Deterministic Mixing Flow**
```mermaid
graph TD
    A[("Music WorkspaceResource")] --> C["Composition Plan (Frozen JSON)"]
    B[("Voice WorkspaceResource")] --> C
    C --> D["Video Merge Operation"]
    D --> E["Merge Handler"]
    E -- "Unified Sample Rate, Timestamps, Gain, Ducking" --> F[("Final Mixed Audio Track (within Video)")]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [docs/architecture/modules/audio-production.md:11-12](), [docs/architecture/modules/audio-production.md:33-38](), [docs/architecture/modules/audio-production.md:41](), [docs/architecture/modules/audio-production.md:42-48]()

## 5. Implementation Details

### 5.1 Key Entry Points

*   **Creative Knowledge**: `src/lib/creative-skills/skills/music-direction/SKILL.md` defines the creative guidelines for music generation. [docs/architecture/modules/audio-production.md:38]()
*   **Planning and Submission**: The production Operation registry and `PlanSnapshot` handle the planning, placement, freezing, and submission of audio tasks. [docs/architecture/modules/audio-production.md:39]()
*   **Execution Handlers**:
    *   `src/lib/task/execution/handlers/workspace-resource-audio.ts` handles the execution of music generation tasks. [docs/architecture/modules/audio-production.md:40]()
    *   `src/lib/task/execution/handlers/workspace-resource-voice.ts` handles the execution of voice synthesis tasks. [docs/architecture/modules/audio-production.md:40]()
*   **Deterministic Assembly**: The `video merge Operation/handler` is responsible for the final deterministic assembly of audio within video. [docs/architecture/modules/audio-production.md:41]()
*   **Terminal State**: The `Task Terminal Service` and `WorkspaceResource materializer` manage the final state of generated audio resources. [docs/architecture/modules/audio-production.md:42]()

Sources: [docs/architecture/modules/audio-production.md:38-42]()

### 5.2 Audio Artifacts and Handlers

Audio artifacts are managed as `WorkspaceResource` entities. The system uses specific handlers for different audio types.

*   **`workspace-resource-audio.ts`**: This handler is responsible for processing `TASK_TYPE.AUDIO_GENERATE` tasks. It interacts with the configured music providers to generate audio based on the provided prompt and parameters. [src/lib/task/execution/handlers/workspace-resource-audio.ts]()
*   **`workspace-resource-voice.ts`**: This handler manages `TASK_TYPE.VOICE_GENERATE` tasks. It uses voice providers (e.g., ElevenLabs, Google TTS) to synthesize speech from text. [src/lib/task/execution/handlers/workspace-resource-voice.ts]()

Sources: [src/lib/task/execution/handlers/workspace-resource-audio.ts](), [src/lib/task/execution/handlers/workspace-resource-voice.ts]()

---

# Page: AI Provider & Model Layer

# AI Provider & Model Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/provider-gateway.md

</details>



The AI Provider & Model Layer serves as the unified abstraction for interacting with heterogeneous AI services. It decouples the business logic of the novel-to-video pipeline from specific API implementations, providing a consistent interface for Large Language Models (LLMs), image generators, video synthesis engines, and voice providers. This layer is critical for ensuring flexibility, maintainability, and consistent behavior across various AI models and providers.

## Core Abstraction Architecture

The system manages multi-provider complexity through a centralized gateway and a set of JSON-based catalogs that define what each model can do and how much it costs. This ensures that the application can switch between providers (e.g., OpenAI, OpenRouter, Fal, Google, ElevenLabs, Seedance) without modifying the core workflow logic. The architecture enforces strict invariants to prevent implicit behavior, such as automatic model downgrades or unverified parameter changes, ensuring that user selections and billing are transparent and predictable [docs/architecture/modules/provider-gateway.md:17-20]().

### AI Entity Relationship
The following diagram illustrates how the system bridges the gap between high-level AI capabilities and the underlying code entities.

**AI Provider & Capability Mapping**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'High Quality Video'"]
    B["'Reasoning LLM'"]
    C["'Bilingual Prompts'"]
  end

  subgraph "Code Entity Space"
    D["ai-exec/resolveModelGatewayRoute"]
    E["standards/capabilities/image-video.catalog.json"]
    F["standards/pricing/image-video.pricing.json"]
    G["src/lib/ai-exec"]
    H["src/lib/ai-prompts"]
  end

  A -- "Validated by" --> E
  B -- "Routed via" --> D
  C -- "Managed by" --> H
  D -- "Located in" --> G
  E -- "Costed by" --> F
```
**Sources:** [src/lib/ai-exec/index.ts:1-50](), [standards/capabilities/image-video.catalog.json:1-20](), [standards/pricing/image-video.pricing.json:1-20]()

---

## Provider Gateway & Execution (ai-exec)
The `ai-exec` module provides a unified execution boundary for all AI model invocations [docs/architecture/modules/provider-gateway.md:104](). It handles the complexities of different provider protocols, offering a consistent interface for various AI tasks. This layer is responsible for managing asynchronous polling, enforcing timeouts (e.g., `PROVIDER_GENERATION_TIMEOUT_MS`, `PROVIDER_QUEUE_TIMEOUT_MS`), and ensuring that all outbound requests adhere to an allowlist of hosts. It also integrates with `llm-observe` for comprehensive instrumentation and logging of AI interactions. The gateway ensures that business logic does not directly interact with provider SDKs, maintaining strict isolation [docs/architecture/modules/provider-gateway.md:30-32]().

For details, see [Provider Gateway & Execution (ai-exec)](#5.1).

**Sources:** [docs/architecture/modules/provider-gateway.md:30-32](), [docs/architecture/modules/provider-gateway.md:104]()

---

## Provider Implementations
The `src/lib/ai-providers` directory contains the concrete implementations for various AI providers, such as OpenAI, OpenRouter, Fal, Google, ElevenLabs, and Seedance. Each provider's specific logic, constants, and options are encapsulated within its own directory [docs/architecture/modules/provider-gateway.md:33-34](). This modular approach ensures that provider-specific details do not leak into the core execution layer. Shared helper functions and a robust failure normalization mechanism are also part of this layer, ensuring consistent error handling across different providers. Provider contract tests, located in `tests/integration/provider`, validate the adherence of each implementation to the defined contracts.

For details, see [Provider Implementations](#5.2).

**Sources:** [docs/architecture/modules/provider-gateway.md:33-34]()

---

## AI Registry: Capabilities & Pricing
The `src/lib/ai-registry` module, along with `standards/capabilities` and `standards/pricing`, forms the central registry for AI models. This registry declares model capabilities, retail pricing, and supports coverage checks to ensure that requested models and features are available and correctly priced [docs/architecture/modules/provider-gateway.md:105](). It also defines platform default models and includes a conformance test suite to validate the integrity and consistency of the model declarations. This system prevents "provider guessing" and ensures that the application only presents options that the backend can actually fulfill [docs/architecture/modules/provider-gateway.md:17-20]().

For details, see [AI Registry: Capabilities & Pricing](#5.3).

**Sources:** [docs/architecture/modules/provider-gateway.md:17-20](), [docs/architecture/modules/provider-gateway.md:105]()

---

## User Credentials & Model Access
This layer manages how users access and configure AI models, including credential management and model preferences. It supports different `PROVIDER_CREDENTIAL_MODE` settings (e.g., `user-key` vs. `platform`), allowing for flexible API key storage and usage. User-provided API keys are stored securely through encryption. The `src/lib/user-api`, `model-access`, `platform-models`, and `config-service` modules collectively handle user model preferences and the API configuration UI, ensuring that model access is governed by both platform settings and user choices [docs/architecture/modules/provider-gateway.md:64-67]().

For details, see [User Credentials & Model Access](#5.4).

**Sources:** [docs/architecture/modules/provider-gateway.md:64-67]()

---

## Provider Interaction Flow
This diagram shows how a request moves from a high-level worker task through the abstraction layer to an external provider.

**Request Flow through Gateway**
```mermaid
sequenceDiagram
  participant W as Worker (e.g. analyze-novel)
  participant G as ai-exec (Gateway)
  participant R as ai-registry (Capabilities & Pricing)
  participant P as External Provider (OpenAI/Fal/Ark)

  W->>G: Request Completion (modelId, prompt)
  G->>R: Validate Capabilities & Pricing
  R-->>G: OK (resolution/tokens valid)
  G->>P: Provider-specific API Call
  P-->>G: Raw Response
  G->>G: Normalize Response
  G-->>W: Unified AI Result
```
**Sources:** [src/lib/ai-exec/index.ts:10-80](), [standards/capabilities/image-video.catalog.json:1-10]()

---

# Page: Provider Gateway & Execution (ai-exec)

# Provider Gateway & Execution (ai-exec)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- docs/architecture/modules/provider-gateway.md

</details>



The `ai-exec` module (`src/lib/ai-exec`) serves as the unified gateway for all AI model invocations within the waoowaoo platform. It abstracts away provider-specific complexities, offering a consistent interface for interacting with various AI models, including LLMs, image generation, video generation, and audio production. This layer is responsible for managing asynchronous polling, enforcing timeouts, controlling outbound network access, and integrating with the `llm-observe` instrumentation for detailed logging and observability.

## Purpose and Scope

The primary purpose of `ai-exec` is to provide a robust and reliable execution boundary for AI provider interactions. It ensures that all model calls adhere to platform-defined invariants, such as consistent error handling, retry policies, and security measures. The scope of `ai-exec` covers:
*   **Unified Model Invocation**: A single entry point for all AI model requests, regardless of the underlying provider.
*   **Asynchronous Polling**: Managing the lifecycle of long-running AI generation tasks, including polling for results and handling intermediate states.
*   **Timeouts**: Enforcing strict time limits for both generation and queuing phases of AI tasks.
*   **Outbound Host Allow-lists**: Restricting network access to external AI providers to prevent Server-Side Request Forgery (SSRF) and ensure security.
*   **`llm-observe` Instrumentation**: Integrating with the observability system to capture detailed logs and metrics for AI model interactions.

Sources: [docs/architecture/modules/provider-gateway.md:1-108](), [src/lib/ai-exec/index.ts:1-10]() (conceptual)

## Core Principles and Invariants

The `ai-exec` module is built upon a set of strict invariants defined in the architecture documentation. These principles guide its design and ensure predictable behavior and reliability.

### Key Invariants

*   **PG-01 — Unique Model Configuration**: The server resolves a unique model configuration for each media category. Agents only provide creative parameters, not model identity. [docs/architecture/modules/provider-gateway.md:20-24]()
*   **PG-02 — Single Gateway**: All LLM/Vision and media calls must pass through `ai-exec` and a provider adapter. Direct connections to provider SDKs are forbidden. [docs/architecture/modules/provider-gateway.md:30-32]()
*   **PG-04 — Complete Asynchronous Protocol**: External IDs, polling status, success results, native failure reasons, and clear side-effect terminal states must be normalized through a shared discriminated union and a unique normalizer. [docs/architecture/modules/provider-gateway.md:36-40]()
*   **PG-05 — Precise Model, Zero Automatic Downgrade**: Failures due to unsupported models, capabilities, outputs, account quotas, or provider issues must fail precisely on the user-selected model. [docs/architecture/modules/provider-gateway.md:41-43]()
*   **PG-06 — Separate Submission and Query Retries**: Each logical invocation can only be sent once per attempt. Preflight checks must occur outside the fence. `outcome_unknown` states (e.g., disconnections, timeouts) do not trigger automatic re-submission. [docs/architecture/modules/provider-gateway.md:44-50]()
*   **PG-06A — Separate Queueing and Generation Timers**: Queueing and generation have independent budgets. Exceeding the queue budget invalidates the old request, attempts cancellation, and retries with a new request. [docs/architecture/modules/provider-gateway.md:57-61]()
*   **PG-18 — Single SSRF-Safe Outbound Exit**: All external downloads must pass through a single, SSRF-safe exit point. Scheme, credentials, private/reserved addresses, and DNS results are all fail-closed. [docs/architecture/modules/provider-gateway.md:77-80]()
*   **PG-19 — Preserve Native Failures with Typed Interpretation**: Adapters preserve native responses and map authentication, insufficient funds/quota, rate limiting, content policy, timeouts, and malformed results to a unified registry code. [docs/architecture/modules/provider-gateway.md:81-86]()

Sources: [docs/architecture/modules/provider-gateway.md:18-98]()

## Data Flow: AI Model Invocation

The following diagram illustrates the high-level data flow for an AI model invocation through the `ai-exec` gateway.

### AI Model Invocation Flow
```mermaid
graph TD
    subgraph "Application Layer"
        A[("Task Activity / Operation")] --> B["ai-exec Gateway"]
    end

    subgraph "ai-exec Module (src/lib/ai-exec)"
        B --> C{{"Timeout Management"}}
        C --> D{{"Outbound Host Allowlist"}}
        D --> E["Provider Adapter (e.g., OpenAI, Fal)"]
        E --> F{{"llm-observe Instrumentation"}}
    end

    subgraph "External Provider"
        F --> G["External AI Service"]
    end

    G --> H["Raw Provider Response"]
    H --> F
    F --> E
    E --> I{{"Result Normalization"}}
    I --> J{{"Async Polling / Completion"}}
    J --> B
    B --> K[("Normalized Result / FailureRecord")]
```
Sources: [src/lib/ai-exec/index.ts:1-10]() (conceptual), [docs/architecture/modules/provider-gateway.md:103-104]()

## Key Components and Implementation Details

The `ai-exec` module orchestrates several critical functionalities to ensure reliable and secure AI model interactions.

### Unified Model Invocation

The `ai-exec` module provides a consistent API for invoking various AI models. This involves:
*   **Provider Adapters**: Each AI provider (e.g., OpenAI, Fal, Google) has a dedicated adapter within `src/lib/ai-providers`. These adapters translate the unified `ai-exec` request format into the provider's specific API calls and normalize the provider's response back into a common format. [docs/architecture/modules/provider-gateway.md:30-32]()
*   **Model Registry Integration**: `ai-exec` consults the `ai-registry` to determine model capabilities, pricing, and available providers, ensuring that only configured and supported models are invoked. [docs/architecture/modules/provider-gateway.md:105]()

Sources: [src/lib/ai-providers/index.ts:1-10]() (conceptual), [src/lib/ai-registry/index.ts:1-10]() (conceptual)

### Asynchronous Polling and Timeouts

Many AI generation tasks are asynchronous, requiring the platform to poll the provider for results. `ai-exec` manages this process with strict timeout controls.

*   **`PROVIDER_GENERATION_TIMEOUT_MS`**: This environment variable defines the maximum time allowed for an AI model to generate a response. If the generation exceeds this limit, the task is considered failed. [src/.env.example:125]()
*   **`PROVIDER_QUEUE_TIMEOUT_MS`**: This environment variable sets a separate timeout for how long a request can remain in the provider's queue. If a task is queued for too long, it will be cancelled and retried. This ensures that tasks don't get stuck indefinitely in external queues. [src/.env.example:128]()
*   **`PROVIDER_POLL_INTERVAL_MS`**: This defines the interval at which `ai-exec` will poll asynchronous providers for task status updates. [src/.env.example:129]()
*   **Retry Logic**: When a queue timeout occurs, the system invalidates the old external ID, attempts to cancel the provider-side task, and then retries the request with a new submission. This adheres to invariant PG-06A. [docs/architecture/modules/provider-gateway.md:57-61]()

Sources: [src/.env.example:125-129](), [docs/architecture/modules/provider-gateway.md:57-61]()

### Outbound Host Allow-lists

To mitigate Server-Side Request Forgery (SSRF) vulnerabilities, `ai-exec` enforces strict control over outbound network connections to AI providers.

*   **`PROVIDER_OUTBOUND_PRIVATE_HOST_ALLOWLIST`**: This environment variable allows administrators to specify a comma-separated list of trusted hostnames or IP addresses that AI providers are permitted to access. By default, access to private networks is forbidden. This directly implements invariant PG-18. [src/.env.example:114](), [docs/architecture/modules/provider-gateway.md:77-80]()
*   **Fail-Closed Policy**: The system operates on a "fail-closed" principle, meaning any attempt to access an unlisted host or an internal/reserved IP address will be blocked. This policy is applied at multiple stages, including DNS resolution and actual socket lookup, to prevent DNS rebinding attacks. [docs/architecture/modules/provider-gateway.md:77-80]()

Sources: [src/.env.example:114](), [docs/architecture/modules/provider-gateway.md:77-80]()

### `llm-observe` Instrumentation

All AI model interactions through `ai-exec` are instrumented using the `llm-observe` system. This provides detailed logging and observability into the lifecycle of each AI call.

*   **Traceability**: `llm-observe` captures information about the model used, input prompts, output responses, and any errors encountered. This data is crucial for debugging, auditing, and understanding model behavior.
*   **Policy-Driven Logging**: The level of detail captured and displayed can be configured based on the `TaskType` and `LLMTaskPolicy`, allowing for granular control over observability for different types of AI operations.

Sources: [src/lib/llm-observe/index.ts:1-10]() (conceptual), [src/lib/llm-observe/task-policy.ts:4-27]()

## Bridging Natural Language to Code Entities

The following diagram illustrates how the natural language concepts of "Provider Gateway" and "Execution" map to specific code entities within the `waoowaoo` codebase.

### Provider Gateway & Execution Code Entities
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_PG["Provider Gateway"]
        NL_EXEC["Execution"]
        NL_TIMEOUT["Timeouts"]
        NL_ALLOWLIST["Outbound Host Allowlist"]
        NL_OBSERVE["LLM Observability"]
    end

    subgraph "Code Entities (src/lib/ai-exec)"
        CE_AI_EXEC["src/lib/ai-exec/index.ts"]
        CE_PROVIDERS["src/lib/ai-providers/**"]
        CE_REGISTRY["src/lib/ai-registry/**"]
        CE_ENV_TIMEOUT_GEN["PROVIDER_GENERATION_TIMEOUT_MS"]
        CE_ENV_TIMEOUT_QUEUE["PROVIDER_QUEUE_TIMEOUT_MS"]
        CE_ENV_ALLOWLIST["PROVIDER_OUTBOUND_PRIVATE_HOST_ALLOWLIST"]
        CE_LLM_OBSERVE["src/lib/llm-observe/**"]
    end

    NL_PG --> CE_AI_EXEC
    NL_PG --> CE_PROVIDERS
    NL_PG --> CE_REGISTRY

    NL_EXEC --> CE_AI_EXEC
    NL_EXEC --> CE_PROVIDERS

    NL_TIMEOUT --> CE_ENV_TIMEOUT_GEN
    NL_TIMEOUT --> CE_ENV_TIMEOUT_QUEUE

    NL_ALLOWLIST --> CE_ENV_ALLOWLIST

    NL_OBSERVE --> CE_LLM_OBSERVE

    CE_AI_EXEC -- "Uses" --> CE_PROVIDERS
    CE_AI_EXEC -- "Consults" --> CE_REGISTRY
    CE_AI_EXEC -- "Enforces" --> CE_ENV_TIMEOUT_GEN
    CE_AI_EXEC -- "Enforces" --> CE_ENV_TIMEOUT_QUEUE
    CE_AI_EXEC -- "Enforces" --> CE_ENV_ALLOWLIST
    CE_AI_EXEC -- "Integrates" --> CE_LLM_OBSERVE
```
Sources: [src/lib/ai-exec/index.ts:1-10](), [src/lib/ai-providers/index.ts:1-10](), [src/lib/ai-registry/index.ts:1-10](), [src/lib/llm-observe/index.ts:1-10](), [src/.env.example:114](), [src/.env.example:125](), [src/.env.example:128]()

---

# Page: Provider Implementations

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/failure-governance.md
- docs/architecture/modules/provider-gateway.md

</details>



This page details the implementation of various AI providers within the `waoowaoo` platform, located primarily in `src/lib/ai-providers`. It covers how different AI services like OpenAI, OpenRouter, Fal, Google, and ElevenLabs are integrated, including shared helpers, failure normalization, and the contract tests that ensure their reliability and adherence to platform standards. The goal is to provide a unified, robust, and fault-tolerant interface to a diverse set of AI capabilities.

## 1. Provider Implementations

The `src/lib/ai-providers` directory contains the concrete implementations for various AI services. Each provider typically has its own subdirectory, encapsulating its specific API interactions, request/response mapping, and error handling. These implementations adhere to the `Provider Gateway` architecture contract, ensuring that business logic does not directly interact with provider SDKs but rather through a unified `ai-exec` layer [docs/architecture/modules/provider-gateway.md:30-32]().

### 1.1. Core Provider Structure

Each provider implementation is responsible for:
- **Authentication**: Handling API keys and credentials, often retrieved via `src/lib/user-api/effective-config.ts` [docs/architecture/modules/provider-gateway.md:103]().
- **Request Mapping**: Translating the platform's canonical request format into the provider's specific API payload.
- **Response Parsing**: Converting the provider's raw response into the platform's standardized output format.
- **Error Normalization**: Mapping provider-specific errors into a unified `FailureRecord` structure, as defined by the `Failure Governance` architecture contract [docs/architecture/modules/failure-governance.md:13-16]().

The `src/lib/ai-providers` directory contains implementations for:
- **OpenAI**: For large language models and image generation.
- **OpenRouter**: An aggregator for various LLMs.
- **Fal**: For image and video generation.
- **Google**: For various AI services.
- **ElevenLabs**: For voice synthesis.
- **Seedance**: Another specialized provider.
- And others, including shared helpers and utilities.

### 1.2. Shared Helpers and Utilities

To reduce code duplication and enforce consistent patterns, several shared helpers are used across provider implementations:
- **`src/lib/ai-providers/failure.ts`**: This module is crucial for capturing raw provider failures and normalizing them into the platform's `FailureRecord` format. It ensures that original error evidence (name, message, code, status, request ID, metadata, cause) is preserved, rather than being lost through premature translation [docs/architecture/modules/failure-governance.md:39](). This aligns with the `FG-01` invariant, which states that native evidence is the fact of failure [docs/architecture/modules/failure-governance.md:13-16]().
- **`src/lib/ai-providers/http.ts`**: Provides standardized HTTP client utilities, potentially including retry logic and timeout handling, adhering to the `PG-06` invariant regarding submission and query retry separation [docs/architecture/modules/provider-gateway.md:43-47]().
- **`src/lib/ai-providers/media-utils.ts`**: Contains utilities for handling media-specific requirements, such as URL projection and content type validation, in line with `PG-17` for media reference projection [docs/architecture/modules/provider-gateway.md:71-76]().

### Provider Implementation Flow
Title: AI Provider Implementation Overview
```mermaid
graph TD
    A[Platform Request] --> B{ai-exec Gateway};
    B --> C{Provider Adapter Selection};
    C --> D[src/lib/ai-providers/<provider>/<service>.ts];
    D -- "API Call" --> E[External AI Provider API];
    E -- "Raw Response/Error" --> D;
    D -- "Normalize Failure (src/lib/ai-providers/failure.ts)" --> F[FailureRecord];
    D -- "Parse Response" --> G[Standardized Platform Output];
    F --> H[Task/Operation Ledger];
    G --> H;
```
Sources: [src/lib/ai-providers/failure.ts](), [docs/architecture/modules/provider-gateway.md:30-32](), [docs/architecture/modules/failure-governance.md:13-16]()

## 2. Failure Normalization

A critical aspect of provider implementations is robust failure governance. The platform's `Failure Governance` architecture contract mandates a specific approach to handling external system failures [docs/architecture/modules/failure-governance.md:1-43]().

### 2.1. Principles of Failure Governance

- **Native Evidence (FG-01)**: All captured failures must form a versioned `FailureRecord` containing desensitized, bounded native `name`, `message`, `code`, `status`, `request id`, `metadata`, and `cause`. Product explanations are for display only and must not overwrite original evidence [docs/architecture/modules/failure-governance.md:13-16]().
- **Product Explanation vs. Replay Adjudication (FG-02)**: Canonical codes and details are for i18n, public status, and user actions. Unknown exceptions can be explained as `INTERNAL_ERROR` but should not be classified as permanently rejected by the provider based on this. Automatic replay functions must not use product error codes or retryable flags [docs/architecture/modules/failure-governance.md:17-20]().
- **Operation Registry as Replay Arbiter (FG-03)**: The `src/lib/external-operation/registry.ts` is the sole authority for determining replayability. It declares retry counts, idempotency semantics, side effects on failure, and `Task` recovery permissions. Callers cannot pass retry counts or custom `shouldRetry` logic [docs/architecture/modules/failure-governance.md:21-24]().
- **No Second Facts (FG-04)**: `Task`/`Turn` remain the persistent failure owners. Each external provider attempt's `FailureRecord` must be written to the owner's attempt ledger before being handed to the `Runtime` or final projector. Retries must not overwrite earlier attempts [docs/architecture/modules/failure-governance.md:25-28]().
- **Machine Failure for Bypasses (FG-05)**: The system enforces strict type requirements and CI conformance checks to prevent circumvention of failure governance rules. This includes rejecting missing failure capabilities, naked provider response parsers, generic retrying fetches, unbound external catches, and unauthorized replay logic [docs/architecture/modules/failure-governance.md:29-33]().

### 2.2. Provider-Specific Failure Handling

Within each provider's implementation, the adapter is responsible for:
- **Preserving Raw Responses**: The adapter, being closest to the protocol, saves the native response [docs/architecture/modules/provider-gateway.md:79-80]().
- **Mapping to Registry Codes**: It then maps authentication, insufficient funds/quota, rate limiting, content policy, timeouts, and malformed results to unified registry codes. These codes are for product explanation only and do not authorize replay [docs/architecture/modules/provider-gateway.md:80-81]().
- **Structured Fields First**: Structured fields are prioritized for error identification. Only if a provider lacks independent codes and the adapter can strictly identify stable text patterns is private parsing allowed. Unknown text must retain its native identity [docs/architecture/modules/provider-gateway.md:82-84]().

### Failure Normalization Process
Title: Failure Normalization Data Flow
```mermaid
graph TD
    A[External AI Provider API] --> B{Raw HTTP Response / Exception};
    B --> C[Provider Adapter (e.g., src/lib/ai-providers/openai/chat.ts)];
    C -- "Extract Native Error Details" --> D[src/lib/ai-providers/failure.ts];
    D -- "Create FailureRecord" --> E[FailureRecord Object];
    E --> F[src/lib/codex-model-gateway/provider-attempt.ts];
    F --> G[Attempt Ledger (Persistent Storage)];
    G --> H[Runtime / Task Activity];
    H -- "Product Explanation (i18n)" --> I[User Interface];
    H -- "Replay Adjudication (src/lib/external-operation/registry.ts)" --> J[Retry Logic];
```
Sources: [src/lib/ai-providers/failure.ts](), [src/lib/external-operation/registry.ts](), [src/lib/codex-model-gateway/provider-attempt.ts](), [docs/architecture/modules/failure-governance.md:13-24](), [docs/architecture/modules/provider-gateway.md:79-84]()

## 3. Provider Contract Tests

To ensure the reliability and correctness of provider integrations, a comprehensive suite of contract tests is maintained in `tests/integration/provider`. These tests verify that each provider implementation adheres to the platform's architectural invariants and behaves as expected under various conditions.

### 3.1. Test Scope

The integration tests cover:
- **Basic Functionality**: Verifying that core API calls (e.g., chat completion, image generation, voice synthesis) work correctly.
- **Error Handling**: Testing how providers respond to various error conditions (e.g., invalid API keys, rate limits, internal server errors) and ensuring proper failure normalization.
- **Asynchronous Operations**: For providers with asynchronous APIs, testing the submission, polling, and result retrieval mechanisms.
- **Edge Cases**: Handling empty responses, malformed data, and unexpected API behaviors.
- **Idempotency**: Verifying that repeated submissions of the same request (where applicable) yield consistent results or proper error handling.

### 3.2. Test Impact Guard

The `scripts/guards/changed-file-test-impact-guard.mjs` script enforces that any changes to `src/lib/ai-providers` must be accompanied by corresponding updates or additions to the integration tests. This guard ensures that modifications to provider logic do not introduce regressions without adequate test coverage [scripts/guards/changed-file-test-impact-guard.mjs:32-36]().

### 3.3. Scenario Server

The `tests/helpers/fakes/scenario-server.ts` utility is used to mock various provider behaviors during testing. This allows for controlled testing of different scenarios, such as:
- `success`: Successful API calls.
- `queued_then_success`: Asynchronous operations that initially queue and then succeed.
- `fatal_error`: Immediate, unrecoverable errors.
- `timeout`: API calls that time out [tests/helpers/fakes/scenario-server.ts:3-9]().

This mocking capability is crucial for testing failure governance and retry logic without relying on actual external services.

### Provider Contract Test Enforcement
Title: Provider Contract Test Enforcement
```mermaid
graph TD
    A[src/lib/ai-providers/**] --> B{Code Changes};
    B --> C[scripts/guards/changed-file-test-impact-guard.mjs];
    C -- "Requires Test Coverage" --> D[tests/integration/provider/**];
    D -- "Utilizes Mocking" --> E[tests/helpers/fakes/scenario-server.ts];
    D -- "Verifies Invariants" --> F[docs/architecture/modules/provider-gateway.md];
    D -- "Verifies Invariants" --> G[docs/architecture/modules/failure-governance.md];
    E -- "Simulates Behaviors" --> H{Success, Queued, Error, Timeout};
    H --> D;
```
Sources: [tests/integration/provider]() (general reference), [scripts/guards/changed-file-test-impact-guard.mjs:32-36](), [tests/helpers/fakes/scenario-server.ts:3-9](), [docs/architecture/modules/provider-gateway.md](), [docs/architecture/modules/failure-governance.md]()

---

# Page: AI Registry: Capabilities & Pricing

# AI Registry: Capabilities & Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/billing-approval.md
- docs/architecture/modules/provider-gateway.md
- messages/en/apiTypes.json

</details>



This page details the AI Registry system, which manages AI model capability declarations, retail pricing, coverage checks, platform default models, and the conformance test suite. It covers the implementation within `src/lib/ai-registry` and the data structures in `standards/capabilities` and `standards/pricing`. The registry ensures a unified, versioned, and provider-agnostic approach to AI model management, enforcing strict validation and precise cost calculations.

## 1. Capability Catalog

The capability catalog defines the functional limits and options for various AI models, primarily image and video generation. It is stored as a JSON schema that the system uses to populate UI selectors and validate task parameters before they are sent to providers.

### Data Structure
Capabilities are categorized by `modelType` (image/video), `provider`, and `modelId` [standards/capabilities/image-video.catalog.json:2-6]().

Key fields for video models include:
*   **generationModeOptions**: Supported modes such as `normal` or `firstlastframe` [standards/capabilities/image-video.catalog.json:22-25]().
*   **durationOptions**: An array of allowed integer durations in seconds [standards/capabilities/image-video.catalog.json:30-43]().
*   **resolutionOptions**: Supported output resolutions (e.g., `480p`, `720p`, `1080p`) [standards/capabilities/image-video.catalog.json:44-47]().
*   **supportGenerateAudio**: Boolean flag indicating if the model can synthesize background audio/ambience [standards/capabilities/image-video.catalog.json:49]().

### Capability Lookup Logic
The system resolves these capabilities using utility functions in the billing cost center.

| Function | Purpose |
| :--- | :--- |
| `resolveVideoCapabilities` | Fetches the capability object for a specific model key [src/lib/billing/cost.ts:147-158](). |
| `resolveVideoDurationRangeFromCapabilities` | Extracts the `min` and `max` allowed durations for a model [src/lib/billing/cost.ts:177-191](). |
| `validateVideoSelectionsAgainstCapabilitiesOrThrow` | Cross-references user selections against the catalog and throws a `BillingOperationError` if invalid [src/lib/billing/cost.ts:202-218](). |

**Sources:** [standards/capabilities/image-video.catalog.json:1-320](), [src/lib/billing/cost.ts:147-225]()

---

## 2. Pricing Catalog

The pricing catalog defines the per-unit cost for every supported API call. It supports both "flat" pricing and "capability-based" tiered pricing. A core invariant is that pricing must be unique and have a single representation [docs/architecture/modules/billing-approval.md:16](). The system ensures that the cost and retail price are connected by the same retail strategy [docs/architecture/modules/billing-approval.md:20]().

### Pricing Modes
1.  **Flat Mode**: A single fixed cost per unit (e.g., per image) [standards/pricing/image-video.pricing.json:315-316]().
2.  **Capability Mode**: Costs vary based on the specific parameters used (e.g., higher price for 4K vs 1K resolution) [standards/pricing/image-video.pricing.json:324-345]().

### Multi-Dimensional Tiers
For LLMs, the catalog defines separate tiers for `input` and `output` tokens using the `when` condition [standards/pricing/image-video.pricing.json:9-20](). For video, tiers can be mapped to `duration` and `resolution` combinations. The pricing unit must be a real billing basis; for example, token-based models cannot register "price per million tokens" as a single call amount [docs/architecture/modules/billing-approval.md:30]().

### Natural Language to Code Entity Space: Pricing Resolution
The following diagram illustrates how a natural language model request (e.g., "Generate a 720p video with Doubao") is mapped to a specific price in the code.

**Diagram: Pricing Resolution Flow**
```mermaid
graph TD
    UserRequest["User Request (Model + Selections)"] --> resolveBuiltinPricing["resolveBuiltinPricing() in src/lib/billing/cost.ts"]
    resolveBuiltinPricing --> CatalogLookup["Search standards/pricing/image-video.pricing.json"]

    subgraph "Logic in src/lib/billing/cost.ts"
        CatalogLookup --> MatchMode{Check 'mode'}
        MatchMode -- "flat" --> ReturnFlat["Return flatAmount"]
        MatchMode -- "capability" --> MatchTiers["Iterate 'tiers'"]
        MatchTiers --> TierMatch{Match 'when' fields?}
        TierMatch -- "Yes" --> ReturnTierAmount["Return amount"]
        TierMatch -- "No" --> MissingMatch["Throw BILLING_CAPABILITY_PRICE_NOT_FOUND"]
    end

    ReturnFlat --> FinalPrice["Final Unit Price"]
    ReturnTierAmount --> FinalPrice
```
**Sources:** [standards/pricing/image-video.pricing.json:1-346](), [src/lib/billing/cost.ts:82-136]()

---

## 3. Implementation & Data Flow

Pricing and capabilities are strictly coupled. The `BillingLedger` uses the `cost.ts` logic to "freeze" funds before a task starts, ensuring users have sufficient balance based on the catalog's definitions. All chargeable operations first form an immutable `PlanSnapshot` and quote, which are then approved by the user before a `Task` is created and charged [docs/architecture/modules/billing-approval.md:7-9]().

### Key Billing Functions
*   **`resolveModelPriceStrict`**: The central entry point for pricing. It handles ambiguous models and missing capability matches [src/lib/billing/cost.ts:82-107]().
*   **`USD_TO_CNY`**: A global constant (currently `7.2`) used to normalize pricing if the provider quotes in USD but the internal ledger uses CNY [src/lib/billing/cost.ts:22]().
*   **`MARKUP`**: A configuration object that allows the platform to apply a multiplier to base costs across different categories (text, image, video, etc.) [src/lib/billing/cost.ts:24-32]().

### System Architecture: Catalog Validation
This diagram shows how the `model-config-contract` and `catalog` interact during a task submission. The `planner` and execution layer call the same option normalizer, and the `planner` also verifies the selected provider's credentials and connection configuration before planning [docs/architecture/modules/provider-gateway.md:85-86]().

**Diagram: Catalog Validation Architecture**
```mermaid
graph LR
    subgraph "Validation Layer"
        Contract["model-config-contract.ts"]
        Catalog["standards/capabilities/image-video.catalog.json"]
        Pricing["standards/pricing/image-video.pricing.json"]
    end

    subgraph "Execution Layer"
        Worker["Temporal Worker"]
        CostCenter["src/lib/billing/cost.ts"]
        Planner["src/lib/operations/planning.ts"]
    end

    Worker -->|1. Validate Params| Contract
    Contract -->|2. Check Bounds| Catalog
    Planner -->|3. Calculate Cost| CostCenter
    CostCenter -->|4. Resolve Amount| Pricing
```

### Catalog Versioning and Guards
The catalogs are protected by **Architectural Guards** (located in `scripts/guards/`). These guards ensure:
1.  Every model defined in the capability catalog has a corresponding entry in the pricing catalog.
2.  The `modelId` and `provider` strings follow the strict naming convention enforced by `parseModelKeyStrict` [src/lib/billing/cost.ts:63-66]().
3.  No "hardcoded" pricing tables exist outside of these JSON files [src/lib/billing/cost.ts:4-6]().
4.  All user-selectable models must have a price, and the system fails during registration if a price is missing [docs/architecture/modules/billing-approval.md:27-29]().

**Sources:** [src/lib/billing/cost.ts:1-66](), [standards/pricing/image-video.pricing.json:1-100](), [docs/architecture/modules/billing-approval.md:16-32](), [docs/architecture/modules/provider-gateway.md:85-86]()

---

# Page: User Credentials & Model Access

# User Credentials & Model Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/provider-gateway.md
- messages/en/apiConfig.json
- messages/en/configModal.json
- messages/en/profile.json

</details>



This page details how user credentials for AI providers are managed, how model access is configured, and how user preferences for models are stored and applied within the waoowaoo platform. It covers the distinction between user-provided API keys and platform-managed models, the secure storage of these keys, and the user interface for configuring AI services.

## Provider Credential Modes

The system supports two primary modes for managing AI provider credentials, governed by the `PROVIDER_CREDENTIAL_MODE` environment variable [src/lib/user-api/user-api-config.ts:10-10]():
*   **`user-key`**: In this mode, users are responsible for providing their own API keys for AI services. This is typically used in self-hosted deployments, giving users full control over their provider accounts and billing. The UI allows users to input and manage these keys [messages/en/apiConfig.json:68-72]().
*   **`platform`**: In this mode, the platform manages all AI provider credentials. Users do not directly interact with API keys; instead, they select from a curated list of models provided by the platform. This is common in cloud-hosted editions where the platform handles billing and infrastructure.

The `PG-12` invariant states that "Provider 与模型所有权服从部署模式" (Provider and model ownership conforms to deployment mode) [docs/architecture/modules/provider-gateway.md:64-67](). In platform-hosted mode, provider identity, keys, and model selections are owned by the server configuration. In self-hosted mode, personal settings are the sole writer.

## Encrypted API Key Storage

User-provided API keys are stored securely. The system adheres to the `PG-11` invariant: "Provider 密钥只写不读" (Provider keys are write-only, not readable) [docs/architecture/modules/provider-gateway.md:61-63](). This means:
*   The configuration UI only indicates whether a key is configured, it does not decrypt and display the key [docs/architecture/modules/provider-gateway.md:61-63]().
*   An empty secret field in the UI signifies "keep current value" [docs/architecture/modules/provider-gateway.md:61-63]().
*   Keys are decrypted on the server-side only when needed for diagnostic purposes or to be passed to the provider adapter [docs/architecture/modules/provider-gateway.md:61-63]().
*   Plaintext keys are never saved or displayed in browser state, logs, or API errors [docs/architecture/modules/provider-gateway.md:61-63]().

The actual encryption and decryption logic for API keys is handled by the `ConfigService` [src/lib/config-service/config-service.ts:1-10](), which uses `encrypt` and `decrypt` functions [src/lib/config-service/config-service.ts:10-10](). The `UserApiConfig` class [src/lib/user-api/user-api-config.ts:1-10]() is responsible for managing user-specific API configurations, including provider keys and model preferences.

### API Key Management Flow

The following diagram illustrates the flow of API key management:

```mermaid
graph TD
    A[User Interface] --> B{API Configuration UI};
    B -- "Enter/Update API Key" --> C[API Route: /api/user/config];
    C -- "Encrypt & Store" --> D[ConfigService.saveUserConfig];
    D -- "Persist Encrypted Key" --> E[Database (Prisma)];
    E -- "Retrieve Encrypted Key" --> F[ConfigService.getUserConfig];
    F -- "Decrypt (Server-side only)" --> G[Provider Adapter];
    G -- "Use for API Calls" --> H[AI Provider];
    B -- "Check Key Status (not read)" --> F;
```
Title: "API Key Management Flow"
Sources: [docs/architecture/modules/provider-gateway.md:61-63](), [src/lib/config-service/config-service.ts:1-10](), [src/lib/user-api/user-api-config.ts:1-10](), [messages/en/apiConfig.json:68-72]()

## User Model Preferences and Access

Users can configure their preferred models for different AI capabilities (e.g., text, image, video, music, voice) [messages/en/apiConfig.json:103-107](). These preferences are stored and used to determine which models are available for a project or task.

The `effective-config.ts` module [src/lib/user-api/effective-config.ts:1-10]() is the authoritative entry point for determining the effective provider credentials and available models for a given user and project. It consolidates user-specific configurations with platform defaults and capabilities.

The `PG-01` invariant ("配置模型唯一" - Configured model is unique) states that the server projects a unique configured model with credentials for each media category to the current tool contract [docs/architecture/modules/provider-gateway.md:19-23](). If a category is not selected, no generation tools are provided. Conflicts in multiple selections must explicitly fail. The agent only provides creative parameters and does not submit model identity; the provider is derived solely from the `modelKey` in the registry.

The `PG-22` invariant ("Provider 实例与模型可用性只有一个裁判" - Provider instance and model availability have only one arbiter) further emphasizes that each provider's identity, adapter, async protocol, model/price/capability catalog, platform credentials, and media transport must be declared by a single compile-time manifest [docs/architecture/modules/provider-gateway.md:91-97](). For self-hosted users, the model pool membership is the sole selection intent for new call availability, and it must be projected through the same effective resolver along with the provider's credential readiness.

### Model Configuration UI

The frontend provides a comprehensive UI for configuring AI providers and models:
*   **API Configuration Page**: Accessible from the user profile [messages/en/profile.json:17-17](), this page allows users to add API keys for various providers and configure custom models [messages/en/apiConfig.json:1-159]().
*   **Project Config Modal**: Within a project, users can override global model settings and fix certain parameters for that specific project [messages/en/configModal.json:1-28](). This adheres to the `PG-23` invariant, which distinguishes between fixed parameters (user/platform configured) and creative parameters (agent-provided) [docs/architecture/modules/provider-gateway.md:24-28]().

The `UserApiConfig` class [src/lib/user-api/user-api-config.ts:1-10]() manages the structure of the user's API configuration, including `providerKeys` and `modelPreferences`. The `platform-models.ts` module [src/lib/platform-models/platform-models.ts:1-10]() defines the default platform models available.

### Model Access and Selection Flow

```mermaid
graph TD
    A[User] --> B{API Configuration UI};
    B -- "Configure API Keys" --> C[UserApiConfig.providerKeys];
    B -- "Set Model Preferences" --> D[UserApiConfig.modelPreferences];
    D -- "Select Models for Capabilities" --> E[Project Config Modal];
    E -- "Project-specific Overrides" --> F[Project Configuration];

    subgraph "Effective Configuration Resolution"
        G[effective-config.ts]
        C --> G;
        D --> G;
        F --> G;
        H[platform-models.ts] --> G;
    end

    G -- "Provides Available Models & Credentials" --> I[AI Registry];
    I -- "Model Selection & Invocation" --> J[AI Execution Layer (ai-exec)];
    J -- "Uses Credentials" --> K[AI Provider];
```
Title: "Model Access and Selection Flow"
Sources: [src/lib/user-api/user-api-config.ts:1-10](), [src/lib/user-api/effective-config.ts:1-10](), [src/lib/platform-models/platform-models.ts:1-10](), [messages/en/apiConfig.json:1-159](), [messages/en/configModal.json:1-28](), [docs/architecture/modules/provider-gateway.md:19-23](), [docs/architecture/modules/provider-gateway.md:24-28](), [docs/architecture/modules/provider-gateway.md:91-97]()

## API Configuration UI Details

The `apiConfig.json` [messages/en/apiConfig.json:1-159]() and `configModal.json` [messages/en/configModal.json:1-28]() message files define the text content for the API configuration and project configuration UIs, respectively.

Key features of the API Configuration UI include:
*   **Provider Pool**: Allows users to add and manage API keys for various providers [messages/en/apiConfig.json:51-51]().
*   **Model Management**: Within each provider, users can add custom models, specify their display names, actual API IDs, and pricing information [messages/en/apiConfig.json:48-50]().
*   **Connection Test**: A utility to test the validity of API keys and model configurations [messages/en/apiConfig.json:74-80](). This test performs checks like model listing, text generation, image generation, and credit checks [messages/en/apiConfig.json:81-88]().
*   **Fixed Parameters**: Users can set fixed parameters (e.g., resolution, quality, reasoning effort) that will always be used for generations, preventing the AI from overriding them [messages/en/apiConfig.json:3-14](). This aligns with the `PG-23` invariant [docs/architecture/modules/provider-gateway.md:24-28]().
*   **Model Slots**: Dedicated slots for different AI capabilities (e.g., "Assistant model", "Image model", "Video model") [messages/en/apiConfig.json:148-155](), allowing users to select specific models for each.

The `UserApiConfig` class [src/lib/user-api/user-api-config.ts:1-10]() defines the data structure for storing user API configurations, including `providerKeys` (a map of provider IDs to their encrypted API keys) and `modelPreferences` (a map of model types to selected model IDs).

Sources: [docs/architecture/modules/provider-gateway.md:24-28](), [src/lib/user-api/user-api-config.ts:1-10](), [messages/en/apiConfig.json:1-159](), [messages/en/configModal.json:1-28](), [messages/en/profile.json:17-17]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/canvas-node.md
- docs/architecture/modules/product-shell.md

</details>



The **waoowaoo** frontend is a high-performance, locale-aware Next.js application designed to provide a cinematic user experience. Built with **React 19** and **Next.js 15**, it utilizes a custom "Glass UI" design system to create a professional, immersive workspace for AI-driven creative production.

This page provides a high-level overview of the frontend application, covering its core architecture, key feature modules, shared components, and the HTTP API surface it consumes. Detailed explanations for each area are provided in linked child pages.

### Core Frontend Architecture

The frontend is structured around **locale-aware routing** using `next-intl`, ensuring all UI elements and AI prompts are consistent with the user's language preferences [docs/architecture/modules/product-shell.md:16-17](). The application uses Next.js's App Router for navigation and data fetching.

```mermaid
graph TD
    subgraph "Next.js App Router [src/app]"
        R["[locale] Root Layout"] --> H["/home (Creation Center)"]
        R --> W["/workspace/[projectId] (Project Workspace)"]
        R --> AH["/workspace/asset-hub (Global Assets)"]
        R --> P["/profile (User Settings)"]
        R --> A["/api/* (API Routes)"]
    end

    subgraph "Data & State Management"
        Session["NextAuth Session"]
        ReactQuery["React Query (src/lib/query)"]
        SSE["Server-Sent Events (src/lib/sse)"]
    end

    H --> "Project Creation"
    W --> "Canvas & Assistant"
    AH --> "Asset Management"
    P --> "User Settings & Auth"
    A --> "Backend Services"

    style H stroke-width:2px
    style W stroke-width:2px
    style AH stroke-width:2px
    style P stroke-width:2px
    style A stroke-width:2px
```
**Sources:** [src/app/[locale]/layout.tsx:1-20](), [src/i18n/navigation.ts:1-4](), [src/lib/query/index.ts:1-10](), [src/lib/sse/index.ts:1-10]()

---

### Feature Areas

#### Project Workspace & Canvas
The core production environment where users interact with their creative projects. This module manages the visual canvas, which is a spatial projection of the `WorkspaceResource` file tree [docs/architecture/modules/canvas-node.md:6-7](). It handles node identity, layout persistence, and direct actions on resources.
*   **Key Components:** `ProjectWorkspace`, `WorkspaceProvider`.
*   **For details, see [Project Workspace & Canvas](#6.1).**
*   **Sources:** [src/features/project-workspace/ProjectWorkspace.tsx:1-50](), [src/features/project-workspace/WorkspaceProvider.tsx:1-30]()

#### Assistant UI & SSE Streaming
This section covers the user interface for interacting with the AI assistant within the workspace. It details how Server-Sent Events (SSE) are used for real-time progress rendering, and the UI flows for user approvals and interruptions during agent execution.
*   **Key Components:** Components within `src/features/project-workspace/workspace-assistant`.
*   **For details, see [Assistant UI & SSE Streaming](#6.2).**
*   **Sources:** [src/lib/sse/index.ts:1-10](), [src/app/api/sse/route.ts:1-20]()

#### Shared Components, Hooks & Data Layer
This module encompasses the reusable UI components, custom React hooks, and the data fetching/caching mechanisms used throughout the application. It includes the design system's UI primitives, shared media components, navigation elements, and React Query hooks for data management.
*   **Key Directories:** `src/components`, `src/hooks`, `src/contexts`, `src/lib/query`.
*   **For details, see [Shared Components, Hooks & Data Layer](#6.3).**
*   **Sources:** [src/components/ui/button.tsx:1-20](), [src/hooks/use-debounce.ts:1-15](), [src/lib/query/project-queries.ts:1-30]()

#### Home, Auth & Profile Pages
This section describes the application's entry points and user management interfaces. It covers the home page (creation center), user authentication via NextAuth.js, the user profile page for settings and configurations, legal/landing pages, and the mechanism for locale switching.
*   **Key Logic:** `src/lib/home` for project creation, NextAuth for authentication.
*   **For details, see [Home, Auth & Profile Pages](#6.4).**
*   **Sources:** [src/app/[locale]/home/page.tsx:1-50](), [src/lib/auth/index.ts:1-10](), [src/app/[locale]/profile/page.tsx:1-50]()

#### HTTP API Surface
This covers the entire catalog of API routes exposed by the Next.js application, located under `src/app/api`. These routes serve as the primary interface for the frontend to interact with backend services, covering operations related to projects, assistants, tasks, resources, assets, and more. It also details the API authentication and error handling contracts.
*   **Key Directory:** `src/app/api`.
*   **For details, see [HTTP API Surface](#6.5).**
*   **Sources:** [src/app/api/projects/route.ts:1-20](), [src/lib/api-auth.ts:1-20](), [src/lib/http/api-errors.ts:1-15]()

---

### Frontend-to-Backend Interaction Overview

The frontend interacts with the backend primarily through its own Next.js API routes, which then delegate to various backend services. Server-Sent Events (SSE) are used for real-time updates from the assistant.

```mermaid
graph TD
    User["User Interaction"] --> FrontendApp["Next.js Frontend Application"]

    subgraph "Frontend Application (src/app)"
        FrontendApp --> API_Routes["HTTP API Routes (src/app/api/*)"]
        FrontendApp --> SSE_Client["SSE Client (src/lib/sse)"]
    end

    API_Routes --> BackendServices["Backend Services (e.g., Operations, AI Runtime)"]
    BackendServices --> SSE_Server["SSE Server (via /api/sse)"]
    SSE_Server --> SSE_Client

    subgraph "Key API Route Categories"
        API_Routes --> Projects["/api/projects"]
        API_Routes --> Assistant["/api/assistant"]
        API_Routes --> Tasks["/api/tasks"]
        API_Routes --> Resources["/api/resources"]
        API_Routes --> Assets["/api/assets"]
        API_Routes --> Operations["/api/operations"]
        API_Routes --> SSE_API["/api/sse"]
    end
```
**Sources:** [src/app/api/projects/route.ts:1-20](), [src/app/api/assistant/route.ts:1-20](), [src/app/api/tasks/route.ts:1-20](), [src/app/api/resources/route.ts:1-20](), [src/app/api/assets/route.ts:1-20](), [src/app/api/operations/route.ts:1-20](), [src/app/api/sse/route.ts:1-20]()

---

# Page: Project Workspace & Canvas

# Project Workspace & Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/canvas-node.md
- messages/en/project-workflow.json
- messages/en/workspace.json

</details>



This page details the implementation of the project workspace and its canvas interface, focusing on how it visualizes and interacts with the underlying `WorkspaceResource` tree. The canvas is a spatial projection of the project's resources, not a separate data store. It handles layout, user interaction, and direct actions on resources, while resource identity, content, and lifecycle are managed by the core `WorkspaceResource` system.

## 1. Canvas Node & Projection Principles

The canvas serves as a spatial projection of the `WorkspaceResource` file tree. It is explicitly designed *not* to be a second file system or business state machine. Instead, it visualizes resources, with each folder corresponding to a canvas. Node identity, existence, lifecycle, actions, and content are derived from the `registry`, formal queries, `Resource` objects, `Lineage`, and `Task` owners. The canvas itself only manages display-related states such as position, viewport, selection, and temporary drafts [docs/architecture/modules/canvas-node.md:6-9]().

Historically, dedicated process nodes like Storyboard, Panel, VideoGroup, or EditScript were avoided because they led to inconsistencies and misinterpretations of media status [docs/architecture/modules/canvas-node.md:11-14]().

### 1.1 Invariants

The design of the canvas adheres to several key invariants to ensure data consistency and a predictable user experience:

*   **CN-01 — Exhaustive Node Kind Registration:** The `registry` exhaustively defines identity, layout, renderer, `Task` target, and action capabilities for each resource `kind`. New instances of the same kind must not be introduced through scattered `switch` statements or file existence checks [docs/architecture/modules/canvas-node.md:16-18]().
*   **CN-02 — One Folder, One Canvas:** Each persistent folder uses its `resourceId` as a scope key. The project root uses a unique virtual identity, and no pseudo-Resources are ever created [docs/architecture/modules/canvas-node.md:19-21]().
*   **CN-02A — Canonical Identity from Resource Only:** Node identity must *only* come from the `Resource`. Paths, array positions, recent records, prompts, DOM elements, historical messages, or `Task` arrival order must not be used to derive identity. Path changes do not alter node identity [docs/architecture/modules/canvas-node.md:22-24]().
*   **CN-02B — Single Authority for Expansion/Collapse:** The display form of a subtree is read by a unique expansion policy based on an explicit budget. Expansion/collapse is not a persistent state, is not stored in the database, and is not re-interpreted by renderers or secondary logic. Parent-child relationships are derived solely from shared path functions, without persisting a second `parent` field. Within a single canvas session, the set of collapsed items is monotonically non-rebounding [docs/architecture/modules/canvas-node.md:25-30]().
*   **CN-02C — Single Navigation Path:** Button clicks, card single-clicks, and double-clicks all invoke the same navigation callback injected by the Canvas owner. No secondary navigation paths should be established using window events or private renderer states, nor should a second directory structure be maintained [docs/architecture/modules/canvas-node.md:31-33]().
*   **CN-02D — Layout Does Not Change File Ownership:** Dragging only writes the position within the current scope and never modifies the path. Moving files or folders must use the explicit `Resource` move capability [docs/architecture/modules/canvas-node.md:34-36]().
*   **CN-02E — Batches and Current Selection Do Not Alter Node Facts:** Each `Resource` always forms a node based on its own identity. Domain batches only maintain a stable display order and are not merged into candidate nodes. Only when a single generation actually creates more than one result are alternatives grouped; single results do not fake groups. Groups do not merge nodes or save `selected`/`current`; the current item comes only from the server-side typed selection, and renderers must not override it with array position or local selection state [docs/architecture/modules/canvas-node.md:37-43]().
*   **CN-03 — Runtime Display Has No Adjudication Authority:** The `Task` runtime can only override the runtime display of materialized `Resource`s. It cannot create nodes or write business state based on `Task`s, model inferences, or local optimistic results [docs/architecture/modules/canvas-node.md:44-46]().
*   **CN-04 — Single Lifecycle Resolver:** Persistent `Resource`s, `Task` runtime, and pure UI expansion states are independent inputs. Projectors/renderers must not infer success/failure based on text, field presence, timers, or refetches [docs/architecture/modules/canvas-node.md:47-49]().
*   **CN-05 — UI Does Not Display Domain IDs:** Formal views display the current name projected by the server-side canonical identity. Missing views must explicitly fail and not fall back to IDs [docs/architecture/modules/canvas-node.md:50-52]().
*   **CN-08 — Synchronous and Asynchronous Writes Precisely Hand Over Queries:** Only replayable facts are published via registered affected resource lists: submission events only announce persisted pending `Resource`s, and terminal events only announce settled facts. Clients only invalidate formal queries, prohibiting guessing updates from `TaskType`, target, operation output, or local baseline. Volatile notifications only optimize latency; the persistent revision of the formal `Resource` View is the sole validation watermark for online integrity [docs/architecture/modules/canvas-node.md:53-60]().
*   **CN-10 — Connections Only Express Real Lineage:** Edges must come from persistent input-output `Lineage`, and both ends must appear as visible nodes on the current Canvas. Recommended order, spatial proximity, batch members, or shared directories cannot generate visible edges [docs/architecture/modules/canvas-node.md:61-63]().
*   **CN-13 — New Batches Adjust Overall Viewport Only Once:** Persistent batch identity is the sole request identity for automatic positioning. At least one target materialized item triggers a single `fitView` operation. State changes, query refreshes, or order changes of batch members must not move the viewport again. User operations immediately terminate animations. Rotating by "first running node" or using timers to resume following is prohibited [docs/architecture/modules/canvas-node.md:64-69]().
*   **CN-14 — Direct Actions Reuse Formal Operations Only:** Card retry, variant, and editing must construct a precise scope from the final Action View. Uploads must go through formal upload and materialization operations. The UI does not insert fake `Resource`s or modify local lifecycles; it only treats successful ACKs or change notifications as query invalidation signals. Paid actions hold a stable idempotent key for a single user intent and only approve the currently displayed complete plan [docs/architecture/modules/canvas-node.md:70-75]().
*   **CN-14B — Uploads Explicitly Land in Current Folder:** When submitting an intent, the current `folderPath` and name are frozen, and the server derives and freezes the final path. Asynchronous retries use the already reserved `Resource`; switching folders cannot move in-progress tasks to a new directory [docs/architecture/modules/canvas-node.md:76-79]().
*   **CN-15 — Selection and Assistant Context Each Have a Unique UI Owner:** The parent holds a unique selection and a unique assistant context. The latter is copied from the selection only during explicit actions; simple selection does not attach it. No global event bus or second selection is established [docs/architecture/modules/canvas-node.md:80-83]().
*   **CN-16 — Canvas Has No Visibility Overlay:** Node hiding and archiving are not Canvas states. The rendering layer must not introduce a second visibility interpretation (local override, hidden sets, or filtering by archive fields) [docs/architecture/modules/canvas-node.md:84-86]().
*   **CN-17 — Layout Isolated by Project + Folder, Including Material in Expanded Partitions:** Before reading/writing, the target folder must be verified to belong to the same project and not be deleted. Inferring scope by path, current context, or recent layout is prohibited. Node positions within the same Canvas use the same canvas coordinate system; relative positions within partitions are derived only by the projector. Layouts for different Canvases do not overwrite each other, and dragging does not change file ownership. Collapsed partitions must not delete existing layouts for materials that are still present [docs/architecture/modules/canvas-node.md:87-92]().
*   **CN-18 — Large Scale Must Maintain Canvas Semantics:** Trees and searches use stable cursor pagination and enable viewport virtualization, not degrading to ordinary lists due to scale. Full layout replacement can only occur after all pages in the current directory are loaded, avoiding deleting layouts of unloaded nodes from the home page. List projections only consume bounded summaries [docs/architecture/modules/canvas-node.md:92]().

Sources:
*   [docs/architecture/modules/canvas-node.md]()

## 2. Project Workspace Components

The `src/features/project-workspace` directory contains the core components for the project workspace and canvas.

### 2.1 `ProjectWorkspace`

This is the main component that orchestrates the canvas and its interactions. It likely wraps the `WorkspaceProvider` and handles top-level state and actions.

### 2.2 `WorkspaceProvider`

The `WorkspaceProvider` is responsible for managing the state and context related to the project workspace. This includes:
*   **Canvas Layout Persistence:** The layout of nodes on the canvas is persisted. This likely involves storing node positions and potentially other display-related metadata. The persistence mechanism is handled by `src/lib/project-canvas/layout/**` and a dedicated canvas-layout route, scoped by `project` and `folder` [docs/architecture/modules/canvas-node.md:73]().
*   **Node Identity and Direct Actions:** The provider ensures that node identities are canonical and derived from `WorkspaceResource`s. It facilitates direct actions on these nodes, such as retry, regenerate, download, and delete, as seen in the `messages/en/project-workflow.json` under `canvas.workspace.actions` [messages/en/project-workflow.json:21-24]().

### 2.3 Canvas Folder Projection and Cards

The canvas visually represents the `WorkspaceResource` tree. Each resource is projected as a "card" on the canvas.

#### 2.3.1 Card Actions

Cards support various direct actions, which are defined in `messages/en/project-workflow.json`:
*   `discuss`: "Discuss with AI" [messages/en/project-workflow.json:21]()
*   `preview`: "Preview" [messages/en/project-workflow.json:22]()
*   `copyPrompt`: "Copy prompt" [messages/en/project-workflow.json:23]()
*   `download`: "Download" [messages/en/project-workflow.json:25]()
*   `retry`: "Retry" [messages/en/project-workflow.json:26]()
*   `regenerate`: "Run again" [messages/en/project-workflow.json:27]()
*   `animate`: "Generate video" [messages/en/project-workflow.json:28]()
*   `useAsReference`: "Use as reference" [messages/en/project-workflow.json:29]()
*   `delete`: "Delete" [messages/en/project-workflow.json:30]()

These actions are constructed from the final Action View of the card, ensuring that the scope of the action is precise and consistent with the displayed resource [docs/architecture/modules/canvas-node.md:70-72]().

#### 2.3.2 Creation Workflow

The canvas also supports creating new resources directly. The "What goes here?" menu allows users to initiate generation tasks:
*   `image`: "Generate image" [messages/en/project-workflow.json:62]()
*   `video`: "Generate video" [messages/en/project-workflow.json:63]()
*   `upload`: "Upload material" [messages/en/project-workflow.json:64]()

When creating a new resource, a draft title is provided (e.g., "New image", "New video") [messages/en/project-workflow.json:65-68](), and the user can specify a brief, aspect ratio, and references [messages/en/project-workflow.json:70-76](). The system then generates a message for the AI, including details like brief, aspect ratio, video duration, folder path, and references [messages/en/project-workflow.json:91-102]().

#### 2.3.3 Operation Confirmation

Before executing potentially costly or destructive actions, the system presents a confirmation dialog. This dialog reviews the number of generation tasks and the maximum quoted cost [messages/en/project-workflow.json:40-43](). For destructive actions like deletion, it provides a clear description of the impact [messages/en/project-workflow.json:53-54]().

### 2.4 `src/lib/project-canvas`

This library likely contains the core logic for canvas management, including layout algorithms and interaction handlers. The layout persistence, specifically, is managed by `src/lib/project-canvas/layout/**` [docs/architecture/modules/canvas-node.md:73]().

### 2.5 Key Architectural Entry Points

*   **Node Registry & Projection Orchestration:** `src/features/project-workspace/canvas/**` [docs/architecture/modules/canvas-node.md:69]()
*   **Expansion/Collapse Policy:** `canvas/projection/workspace-canvas-expansion-policy.ts` [docs/architecture/modules/canvas-node.md:70]()
*   **Lifecycle Resolver:** `canvas/lifecycle/**` [docs/architecture/modules/canvas-node.md:71]()
*   **Resource View & Queries:** `src/lib/workspace-resource/view-service.ts`, `src/lib/query/**` [docs/architecture/modules/canvas-node.md:72]()
*   **Layout:** `src/lib/project-canvas/layout/**` [docs/architecture/modules/canvas-node.md:73]()
*   **Resource Change Notifications:** `src/lib/workspace-resource/resource-impact.ts`, `resource-change-publisher.ts` [docs/architecture/modules/canvas-node.md:74]()

Sources:
*   [docs/architecture/modules/canvas-node.md]()
*   [messages/en/project-workflow.json]()
*   [messages/en/workspace.json]()

## 3. Workspace & Canvas Data Flow

The following diagram illustrates the high-level data flow and interactions within the Project Workspace and Canvas.

```mermaid
graph TD
    subgraph "User Interface"
        UI["Project Workspace UI (Canvas)"]
        CardClick["Card Click / Action"]
        CreateAction["'Create' Menu Action"]
        DragDrop["Drag & Drop Node"]
    end

    subgraph "Frontend Logic (src/features/project-workspace)"
        PW["ProjectWorkspace Component"]
        WSP["WorkspaceProvider"]
        CanvasProj["Canvas Projection Logic"]
        NodeActions["Node Action Handlers"]
        CreateForm["Resource Creation Form"]
    end

    subgraph "Core Libraries (src/lib)"
        LPC["src/lib/project-canvas/layout"]
        LWR["src/lib/workspace-resource"]
        LWR_VS["view-service.ts"]
        LWR_RI["resource-impact.ts"]
        LWR_CP["resource-change-publisher.ts"]
        LQuery["src/lib/query"]
        LOperations["src/lib/operations"]
    end

    subgraph "Backend / Persistence"
        API["API Endpoints"]
        DB["Database (Prisma)"]
        Temporal["Temporal Workflow"]
    end

    UI --> PW
    PW --> WSP
    WSP --> CanvasProj
    CanvasProj --> NodeActions
    CanvasProj --> CreateForm

    CardClick --> NodeActions
    NodeActions --> LOperations["Formal Operations"]
    CreateAction --> CreateForm
    CreateForm --> LOperations

    DragDrop --> LPC["Update Layout (API)"]
    LPC --> API["/api/project-canvas/layout"]
    API --> DB

    LOperations --> API
    API --> DB
    API --> Temporal

    DB --> LWR_VS["Read Resource Data"]
    LWR_VS --> LQuery["Cache & Invalidate"]
    LQuery --> CanvasProj["Render Nodes"]

    Temporal --> LWR_RI["Publish Resource Changes"]
    LWR_RI --> LWR_CP
    LWR_CP --> LQuery["Invalidate Queries"]

    style UI fill:#ececff,stroke:#9595ff,stroke-width:2px
    style PW fill:#f9f,stroke:#c9c,stroke-width:2px
    style WSP fill:#f9f,stroke:#c9c,stroke-width:2px
    style CanvasProj fill:#f9f,stroke:#c9c,stroke-width:2px
    style NodeActions fill:#f9f,stroke:#c9c,stroke-width:2px
    style CreateForm fill:#f9f,stroke:#c9c,stroke-width:2px
    style LPC fill:#ccf,stroke:#99f,stroke-width:2px
    style LWR fill:#ccf,stroke:#99f,stroke-width:2px
    style LWR_VS fill:#ccf,stroke:#99f,stroke-width:2px
    style LWR_RI fill:#ccf,stroke:#99f,stroke-width:2px
    style LWR_CP fill:#ccf,stroke:#99f,stroke-width:2px
    style LQuery fill:#ccf,stroke:#99f,stroke-width:2px
    style LOperations fill:#ccf,stroke:#99f,stroke-width:2px
    style API fill:#ffc,stroke:#cc9,stroke-width:2px
    style DB fill:#ffc,stroke:#cc9,stroke-width:2px
    style Temporal fill:#ffc,stroke:#cc9,stroke-width:2px
```
Sources:
*   [docs/architecture/modules/canvas-node.md]()
*   [src/features/project-workspace]()
*   [src/lib/project-canvas]()
*   [src/lib/workspace-resource]()
*   [src/lib/query]()
*   [src/lib/operations]()

## 4. Localization

The canvas UI elements and action descriptions are localized using `messages/en/project-workflow.json`. This includes:
*   Toolbar actions like "Fit view", "Zoom in", "Zoom out", "Reset layout" [messages/en/project-workflow.json:5-8]().
*   Card actions such as "Discuss with AI", "Preview", "Download", "Retry", "Delete" [messages/en/project-workflow.json:21-30]().
*   Error messages, e.g., "This Resource could not be generated. You can retry it." [messages/en/project-workflow.json:33]().
*   Preview descriptions and navigation [messages/en/project-workflow.json:38-45]().
*   Operation confirmation dialogs, including titles, descriptions, and button texts [messages/en/project-workflow.json:39-54]().
*   Resource creation menu items, draft titles, hints, and detailed AI messages [messages/en/project-workflow.json:61-103]().
*   Advanced parameter labels and values [messages/en/project-workflow.json:104-119]().
*   Validation messages for model capabilities and reference handling [messages/en/project-workflow.json:127-140]().

Sources:
*   [messages/en/project-workflow.json]()
*   [messages/en/workspace.json]()

---

# Page: Assistant UI & SSE Streaming

# Assistant UI & SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/assistant-run-lifecycle.md
- messages/zh/assistantAgent.json
- messages/zh/progress.json

</details>



This page details the implementation of the Assistant UI and its interaction with Server-Sent Events (SSE) for real-time updates. It covers the components responsible for rendering assistant progress, handling approval and interruption flows, and the underlying SSE channels that facilitate this communication. The core purpose is to provide a dynamic and responsive user experience for interacting with the AI assistant.

## Assistant Thread, Turn, and Interaction Lifecycle

The AI assistant's interaction model is built around the concepts of "Threads" and "Turns," as described in the `assistant-run-lifecycle` architecture module [docs/architecture/modules/assistant-run-lifecycle.md](). Unlike a simple chat interface, this system is designed for durable execution, billing approvals, and cross-process wake-ups, ensuring robustness and consistency.

A key invariant is that the product view is independently persistent [docs/architecture/modules/assistant-run-lifecycle.md:11-12](). This means that refreshing the UI does not rely on reading the Codex runtime's local file format or parsing stream content directly. Instead, all conversational and interaction facts are projected into the database by a "projector" [docs/architecture/modules/assistant-run-lifecycle.md:30-31](). This design ensures that the UI serves for display and business attribution, rather than acting as a model context backup. The model's history is solely persisted by the native Codex Thread [docs/architecture/modules/assistant-run-lifecycle.md:31-32]().

### Key Invariants

Several invariants govern the assistant's behavior:

*   **ARL-01 — Project scope:** A product Thread is strictly tied to a `(userId, projectId)` pair [docs/architecture/modules/assistant-run-lifecycle.md:16]().
*   **ARL-02 — One active Turn, one message command arbiter:** User chat messages are the sole entry point for user commands. The process of replaying a decision by a stable `sourceId`, reading the current Turn, selecting `start`/`steer`, and completing `handoff` must occur within a single Project transition [docs/architecture/modules/assistant-run-lifecycle.md:17-22]().
*   **ARL-03 — Independent persistence of product View:** All conversation and interaction facts are written to the database by a projector. A Turn freezes its current assistant segment upon an accepted steer, with subsequent output entering an incremental segment [docs/architecture/modules/assistant-run-lifecycle.md:30-34]().
*   **ARL-04 — Native request, native response:** Server requests are uniquely identified by `(turnId, runtimeRequestId)`. Approval and choice cards respond only to their respective requests [docs/architecture/modules/assistant-run-lifecycle.md:37-38]().
*   **ARL-05 — Two types of approval, same UI, different authority:** Shell/patch/sandbox permissions respond to Runtime requests, while paid media responds to Wao's Snapshot/budget authorization. The UI can unify their display, but they cannot authorize each other [docs/architecture/modules/assistant-run-lifecycle.md:43-46]().
*   **ARL-06 — Runtime terminal state is not Task terminal state:** A Turn can end while media Tasks are still running. The Task continues to completion and injects into a new Turn with at most once semantics based on its persistent batch identity [docs/architecture/modules/assistant-run-lifecycle.md:49-51]().
*   **ARL-11 — Refresh can resume incremental updates:** Each visible chunk obtains a monotonic sequence number. Persistent snapshots save both the complete prefix and this watermark. SSE bootstrap must buffer events after subscription establishment, with the client skipping already included sequence numbers and only accepting the strictly next one [docs/architecture/modules/assistant-run-lifecycle.md:60-63]().
*   **ARL-13 — Cancel is a persistent side-effect fence:** A queued Turn can be atomically canceled before binding. Cancellation of running/waiting Turns and all pending interactions are closed under the same Project lock [docs/architecture/modules/assistant-run-lifecycle.md:70-72]().
*   **ARL-16 — Reconnection replaces old connection without scaling up:** Each tab maintains a stable session identity for each Project. The server issues an owner token for the current connection. Reconnecting with the same identity atomically takes over the existing lease, without increasing cardinality [docs/architecture/modules/assistant-run-lifecycle.md:79-82]().
*   **ARL-17 — Errors and continuation actions are arbitrated by persistent facts:** The projector reads error events according to a fixed protocol, writing the final failure as a stable code. The UI does not parse stream content, logs, or provider messages to guess the cause [docs/architecture/modules/assistant-run-lifecycle.md:84-87]().
*   **ARL-20 — Assistant View participates in project persistent projection watermark:** The persistent writing of chat state and messages advances the project's existing watermark within the same transaction. The View reads the watermark and facts from the same snapshot, and the client rejects lower version overwrites [docs/architecture/modules/assistant-run-lifecycle.md:90-93]().

### Authority Entry Points

*   Product Turn/View/projector: `src/lib/assistant-runtime/**` [docs/architecture/modules/assistant-run-lifecycle.md:81]()
*   Provider attempt: `src/lib/codex-model-gateway/**` [docs/architecture/modules/assistant-run-lifecycle.md:81]()
*   Placement / ownership / recovery: `src/lib/codex-runtime/runtime-session-manager.ts` [docs/architecture/modules/assistant-run-lifecycle.md:82]()
*   Task relay: `src/lib/agent-turn/**` [docs/architecture/modules/assistant-run-lifecycle.md:83]()
*   Admission and commands: `/api/projects/[projectId]/assistant/**` [docs/architecture/modules/assistant-run-lifecycle.md:84]()

Sources:
- [docs/architecture/modules/assistant-run-lifecycle.md]()

## SSE Streaming for Real-time Updates

Server-Sent Events (SSE) are used to stream real-time updates from the backend to the Assistant UI. This enables dynamic rendering of progress, assistant responses, and interaction prompts without constant polling.

### SSE Event Channels

The primary SSE channel for assistant updates is `/api/sse`. This endpoint provides a continuous stream of events related to the assistant's activity within a specific project.

### Data Flow

```mermaid
sequenceDiagram
    participant UI as "Assistant UI"
    participant Browser as "Browser"
    participant Backend as "Next.js Backend"
    participant Projector as "Projector (DB Writer)"
    participant Runtime as "Codex Runtime"

    UI->>Browser: Initiates SSE connection to /api/sse
    Browser->>Backend: GET /api/sse (SSE connection)
    activate Backend
    Backend->>Backend: Establishes SSE stream for project
    Note over Backend,Projector: Backend monitors Projector writes and Runtime events

    loop Assistant Turn Lifecycle
        UI->>Backend: User sends message (e.g., POST /api/projects/[projectId]/assistant/message)
        Backend->>Runtime: Dispatches command to Codex Runtime
        Runtime-->>Backend: Sends incremental updates/events
        Backend->>Projector: Persists updates to database (ARL-03, ARL-20)
        Projector-->>Backend: Notifies of new persistent state
        Backend->>Browser: Streams SSE event (e.g., "assistant-message-update", "tool-call-progress")
        Browser->>UI: Receives and processes SSE event
        UI->>UI: Renders updated assistant output/progress
    end

    UI->>Backend: User action (e.g., approval, interruption)
    Backend->>Runtime: Sends control command
    Runtime-->>Backend: Acknowledges/processes
    Backend->>Projector: Persists state change
    Projector-->>Backend: Notifies
    Backend->>Browser: Streams SSE event (e.g., "assistant-turn-interrupted", "approval-granted")
    Browser->>UI: Receives and processes SSE event
    UI->>UI: Updates UI based on approval/interruption
    deactivate Backend
```
Title: Assistant UI and SSE Streaming Data Flow
Sources:
- [docs/architecture/modules/assistant-run-lifecycle.md:30-31]()
- [docs/architecture/modules/assistant-run-lifecycle.md:43-46]()
- [docs/architecture/modules/assistant-run-lifecycle.md:70-72]()
- [docs/architecture/modules/assistant-run-lifecycle.md:90-93]()

### Progress Rendering

The Assistant UI dynamically renders the progress of the AI's work using information received via SSE. This includes:

*   **Work Trace Status:** Displays the overall status of the assistant's work, such as "queued", "running", "waiting for your confirmation", "completed", "failed", or "stopped" [messages/zh/assistantAgent.json:3-9]().
*   **Thinking/Responding Status:** Indicates when the AI is "thinking" (`thinking`) or "responding" (`responding`) [messages/zh/assistantAgent.json:25-26]().
*   **Tool Call Progress:** Detailed progress for individual tool calls, showing states like "submitted", "running", "success", "failed", "interrupted", or "needs action" [messages/zh/assistantAgent.json:93-102](). This includes summaries for groups of tool calls [messages/zh/assistantAgent.json:97-98]().
*   **Runtime Progress:** Shows stages of the runtime execution, such as "waiting for execution", "task created", "task started", "task processing", and "task completed" [messages/zh/progress.json:10-14](). Specific LLM stages like "model processing", "model outputting", and "model reasoning" are also displayed [messages/zh/progress.json:17-19]().
*   **Native Actions:** Progress for native actions like "executing command" (`shell`), "modifying file" (`fileChange`), "web search" (`webSearch`), and "user decision" (`userDecision`) [messages/zh/assistantAgent.json:152-156]().

The UI ensures that each visible chunk of assistant output has a monotonic sequence number, and persistent snapshots save both the complete prefix and this watermark. The SSE bootstrap buffers events, and the client skips already included sequence numbers, only accepting the strictly next one to ensure continuity and prevent truncated output [docs/architecture/modules/assistant-run-lifecycle.md:60-63]().

Sources:
- [messages/zh/assistantAgent.json:3-9]()
- [messages/zh/assistantAgent.json:25-26]()
- [messages/zh/assistantAgent.json:93-102]()
- [messages/zh/assistantAgent.json:97-98]()
- [messages/zh/progress.json:10-14]()
- [messages/zh/progress.json:17-19]()
- [messages/zh/assistantAgent.json:152-156]()
- [docs/architecture/modules/assistant-run-lifecycle.md:60-63]()

### Approval and Interruption UI Flows

The Assistant UI provides mechanisms for user approval and interruption, which are critical for controlling the AI's execution, especially for billable operations or sensitive actions.

#### Approval Flow

When the AI assistant requires user confirmation for an action, such as a billable operation, an approval card is displayed in the UI. This is governed by the `billingConfirmationTitle` and `billingConfirmationDescription` messages [messages/zh/assistantAgent.json:43-44](). The UI presents "pending approval" chips [messages/zh/assistantAgent.json:49]() and a "pending approval" title [messages/zh/assistantAgent.json:52]() to highlight actions awaiting user input.

The system distinguishes between two types of approvals, even if they share a unified UI: approvals for Runtime requests (e.g., shell/patch/sandbox permissions) and approvals for Wao's Snapshot/budget authorization (e.g., paid media). These cannot authorize each other [docs/architecture/modules/assistant-run-lifecycle.md:43-46]().

```mermaid
graph TD
    A[Assistant proposes action] --> B{Requires Approval?};
    B -- Yes --> C[Backend sends SSE event: "approval-required"];
    C --> D[UI displays "Pending Approval" card];
    D -- User approves --> E[UI sends POST /api/projects/[projectId]/assistant/approve];
    E --> F[Backend processes approval];
    F --> G[Backend sends SSE event: "approval-granted"];
    G --> H[UI updates, Assistant continues];
    B -- No --> H;
```
Title: Approval Flow
Sources:
- [messages/zh/assistantAgent.json:43-44]()
- [messages/zh/assistantAgent.json:49]()
- [messages/zh/assistantAgent.json:52]()
- [docs/architecture/modules/assistant-run-lifecycle.md:43-46]()

#### Interruption Flow

Users can interrupt the AI's generation process using the "Stop Generating" button [messages/zh/assistantAgent.json:23](). If an assistant turn is interrupted, the UI displays a `turnInterruptedTitle` and `turnInterruptedDescription` [messages/zh/assistantAgent.json:31-32](), informing the user that the server stopped execution during the turn, but completed operations and long-term tasks are preserved.

The user can then choose to "Resend" the last instruction [messages/zh/assistantAgent.json:33]() or "Continue Interrupted" tasks [messages/zh/assistantAgent.json:34](). The `continueInterruptedInstruction` provides specific guidance for the AI to resume work, checking current project files, plans, and submitted tasks, only continuing unfinished parts and avoiding duplication [messages/zh/assistantAgent.json:36-37]().

Cancellation acts as a persistent side-effect fence [docs/architecture/modules/assistant-run-lifecycle.md:70](). A queued Turn can be atomically canceled before binding, and the cancellation of running/waiting Turns and all pending interactions are closed under the same Project lock [docs/architecture/modules/assistant-run-lifecycle.md:70-72](). Late-arriving approvals, grants, tasks, synchronous writes, or model outputs cannot bypass a cancellation marker to initiate new side effects [docs/architecture/modules/assistant-run-lifecycle.md:72-73]().

```mermaid
graph TD
    A[Assistant is generating output] --> B[User clicks "Stop Generating"];
    B --> C[UI sends POST /api/projects/[projectId]/assistant/interrupt];
    C --> D[Backend processes interruption];
    D --> E[Backend sends SSE event: "assistant-turn-interrupted"];
    E --> F[UI displays "Turn Interrupted" message];
    F -- User clicks "Resend" --> G[UI sends last message again];
    F -- User clicks "Continue Interrupted" --> H[UI sends "continue" instruction];
```
Title: Interruption Flow
Sources:
- [messages/zh/assistantAgent.json:23]()
- [messages/zh/assistantAgent.json:31-32]()
- [messages/zh/assistantAgent.json:33]()
- [messages/zh/assistantAgent.json:34]()
- [messages/zh/assistantAgent.json:36-37]()
- [docs/architecture/modules/assistant-run-lifecycle.md:70]()
- [docs/architecture/modules/assistant-run-lifecycle.md:70-72]()
- [docs/architecture/modules/assistant-run-lifecycle.md:72-73]()

---

# Page: Shared Components, Hooks & Data Layer

# Shared Components, Hooks & Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/canvas-node.md
- docs/architecture/modules/product-shell.md
- messages/zh/common.json

</details>



This page details the reusable UI components, custom React hooks, and the data layer interactions (specifically React Query hooks) that form the foundation of the **waoowaoo** frontend application. It also covers the application's styling and design tokens. These elements ensure a consistent user experience, efficient data fetching, and a modular architecture across the home page, workspace, and asset hub.

## 1. Shared UI Components

The `src/components` directory is organized into several subdirectories, each serving a specific purpose for UI elements.

### 1.1. `src/components/ui`

This directory contains foundational, generic UI components that are highly reusable and often styled using Tailwind CSS and the application's design tokens. Examples include buttons, inputs, modals, and other basic building blocks.

### 1.2. `src/components/shared`

Components in this directory are more application-specific than those in `ui`, but are still shared across multiple features or pages. They often combine several `ui` components to form a more complex, reusable pattern.

### 1.3. `src/components/media`

This section houses components specifically designed for displaying and interacting with various media types (images, videos, audio). These components often integrate with the `src/lib/workspace-resource` and `src/lib/assets` layers for fetching and managing media.

### 1.4. `src/components/navbar`

The `Navbar` component serves as the global header, providing access to major application sections and administrative functions.

#### Features
- **Version Tracking**: Integrates `useGithubReleaseUpdate` to notify users of new versions. It includes a "Check for Updates" manual trigger with a spinning animation [src/components/Navbar.tsx:19-37](). The update notice itself is localized, as seen in `messages/zh/common.json` [messages/zh/common.json:6-18]().
- **Download Logs**: For authenticated users, the navbar provides a direct link to `/api/admin/download-logs`. This link is specifically configured with the `download` attribute to trigger a browser download of system logs [src/components/Navbar.tsx:129-137]().
- **Authenticated Routing**: Uses `buildAuthenticatedHomeTarget` to dynamically determine the user's landing page after login [src/components/Navbar.tsx:45]().

#### Navbar Component Structure
```mermaid
graph TD
    A[Navbar] --> B[useGithubReleaseUpdate]
    A --> C[LocaleSwitcher]
    A --> D[UserMenu]
    A --> E[Download Logs Button]
    E --> F[/api/admin/download-logs]
    C --> G[messages/zh/common.json]
```
**Sources:** [src/components/Navbar.tsx:15-138](), [messages/zh/common.json:6-18]()

### 1.5. `src/components/selectors`

This directory contains specialized dropdown components for configuring generation parameters, such as aspect ratios and artistic styles.

#### Implementation Details
- **Floating Logic**: The `useFloatingDropdown` hook calculates available space above and below the trigger element to decide the opening direction (`openUpward`) and constrains the panel width to the viewport width minus a defined gap `VIEWPORT_EDGE_GAP` [src/components/selectors/RatioStyleSelectors.tsx:19-81]().
- **Portals**: All dropdown panels (Ratio, Style, and Style Preset) are rendered into `document.body` using `createPortal` to maintain correct z-index layering [src/components/selectors/RatioStyleSelectors.tsx:144-179]().
- **RatioShape**: A utility component that renders a geometric wireframe preview of the selected aspect ratio (e.g., 9:16 vs 16:9) using calculated CSS width and height based on the ratio string [src/components/selectors/RatioStyleSelectors.tsx:84-98]().

#### Key Components
| Component | Purpose | Data Structure |
| :--- | :--- | :--- |
| `RatioSelector` | Selects image/video aspect ratio with visual preview. | `options: { value: string; label: string }[]` |
| `StyleSelector` | Selects the artistic style (e.g., Realistic, Anime). | `options: { value: string; label: string }[]` |
| `StylePresetSelector` | Selects specific atmospheric presets with descriptions. | `options: { value: string; label: string; description: string }[]` |

**Sources:** [src/components/selectors/RatioStyleSelectors.tsx:100-182]()

### 1.6. Specialized Display Components

#### TypewriterHero
A landing page component that combines a title with a terminal-style typewriter subtitle.
- **Animations**: Uses CSS keyframes for a "focus pull" effect on the main title and character-by-character entrance animations for the subtitle [src/components/home/TypewriterHero.tsx:48-70]().
- **State Logic**: Manages a loop of typing, pausing, and deleting text using `useEffect` and `setTimeout` [src/components/home/TypewriterHero.tsx:28-41]().

#### Asset Hub Additions
The `AddAssetDropdown` is a portal-based menu used in the Asset Hub to trigger the creation of Characters, Locations, Props, or Voices.
- **Task Integration**: It uses `resolveTaskPresentationState` to show inline loading states when assets are being generated [src/app/[locale]/workspace/asset-hub/components/AssetGrid.tsx:148-155]().

#### Data Flow: Asset Creation Trigger

```mermaid
sequenceDiagram
    participant U as User
    participant AG as AssetGrid [AssetGrid.tsx]
    participant AD as AddAssetDropdown
    participant P as Portal [document.body]
    
    U->>AG: Clicks "New Asset"
    AG->>AD: Toggle open state
    AD->>AD: updatePosition() [src/app/[locale]/workspace/asset-hub/components/AddAssetDropdown.tsx:52]()
    AD->>P: Render MenuItems via createPortal [src/app/[locale]/workspace/asset-hub/components/AddAssetDropdown.tsx:101]()
    U->>P: Selects "Add Character"
    P->>AD: handleSelect(onAddCharacter) [src/app/[locale]/workspace/asset-hub/components/AddAssetDropdown.tsx:75]()
    AD->>AG: Prop Callback: onAddCharacter()
```
**Sources:** [src/app/[locale]/workspace/asset-hub/components/AssetGrid.tsx:35-122](), [src/components/home/TypewriterHero.tsx:19-106]()

## 2. Custom React Hooks (`src/hooks`)

The `src/hooks` directory contains custom React hooks that encapsulate reusable logic, often interacting with the data layer or providing utility functions.

### Key Hooks and Their Roles

- **`useFloatingDropdown`**: As mentioned in the selectors section, this hook manages the positioning and visibility of floating UI elements, ensuring they stay within the viewport [src/components/selectors/RatioStyleSelectors.tsx:19-81]().
- **`useGithubReleaseUpdate`**: Used by the `Navbar` to check for and notify users about new software versions [src/components/Navbar.tsx:19-37]().
- **`useProjectCanvasLayout`**: Manages the layout of nodes within the project canvas. This hook interacts with the `src/lib/project-canvas/layout` module and the `canvas-layout` route, which scopes layouts by `project` and `folder` [docs/architecture/modules/canvas-node.md:72]().
- **`useWorkspaceResourceView`**: Provides access to the `WorkspaceResource` view service, which is responsible for reading and projecting resource data for display in the UI [docs/architecture/modules/canvas-node.md:72](). This hook likely wraps React Query hooks for efficient data fetching.
- **`useLocale`**: Provides access to the current locale and localization functions, integrating with `src/i18n` [docs/architecture/modules/product-shell.md:67]().

## 3. React Contexts (`src/contexts`)

The `src/contexts` directory holds React Context providers that manage global or semi-global state, making it accessible to components without prop drilling.

### Examples of Contexts

- **`WorkspaceProvider`**: Likely provides context for the current project workspace, including selected resources, canvas state, and project-specific configurations. This is a central context for the `src/features/project-workspace` module.
- **`AssistantContext`**: Manages the state and interactions related to the AI assistant, including thread management, message history, and user input.
- **`ToastContext`**: Provides a mechanism for displaying global notifications and messages to the user, adhering to the `PS-14` invariant that states the client error has only one interpretation entry point [docs/architecture/modules/product-shell.md:53-55]().

## 4. Data Layer: React Query Hooks (`src/lib/query`)

The `src/lib/query` directory is dedicated to custom React Query hooks that abstract data fetching and mutation logic. These hooks interact with the backend API routes (e.g., `/api/projects`, `/api/resources`) and provide caching, revalidation, and error handling capabilities.

### Key Principles

- **Query Invalidation**: The system relies on explicit query invalidation rather than guessing updates from task types or operation outputs. The client only invalidates formal queries, and volatile notifications only optimize latency [docs/architecture/modules/canvas-node.md:40-43]().
- **Canonical Identity**: Data fetching always uses canonical identities from the backend. UI should not display domain IDs directly but rather the current name projected by the server [docs/architecture/modules/canvas-node.md:37-39]().
- **Single Source of Truth**: For critical data like deployment capabilities, there is a single source of truth that simultaneously governs both frontend and backend behavior (`PS-02`) [docs/architecture/modules/product-shell.md:17-19]().

### Example React Query Hooks

- **`useProjectQuery`**: Fetches details about the current project.
- **`useWorkspaceResourcesQuery`**: Retrieves resources within a specific workspace folder, potentially leveraging the `view-service.ts` for projection [docs/architecture/modules/canvas-node.md:72]().
- **`useAssetHubQuery`**: Fetches assets for the Asset Hub, respecting scope ownership and media access boundaries.
- **`useTaskStatusQuery`**: Monitors the status of asynchronous tasks, providing localized progress messages as defined in `messages/zh/common.json` [messages/zh/common.json:82-148]().
- **`useMutation`**: Generic hook for performing data mutations (e.g., creating a project, updating a resource), often integrating with the `src/lib/operations` layer.

#### Data Flow: React Query Interaction

```mermaid
graph TD
    A[React Component] --> B{useSomeDataQuery}
    B --> C[React Query Cache]
    C -- Cache Hit --> A
    C -- Cache Miss --> D[API Route (e.g., /api/resources)]
    D --> E[Backend Service (e.g., WorkspaceResourceViewService)]
    E --> F[Database/External Service]
    F --> E
    E --> D
    D --> C -- Data Update --> A
    A -- User Action --> G{useSomeMutation}
    G --> D
    D --> H[Backend Operation]
    H --> F
    H --> I[Query Invalidation]
    I --> C
```
**Sources:** [docs/architecture/modules/canvas-node.md:40-43](), [docs/architecture/modules/canvas-node.md:72](), [messages/zh/common.json:82-148]()

## 5. Styles and Design Tokens

The application uses a "Glass UI" design system defined through CSS variables and utility classes, primarily managed via Tailwind CSS. This system emphasizes translucency, subtle borders, and layered surfaces.

### Design Tokens
- **Surfaces**: 
    - `.glass-surface-modal`: Used for floating panels and modals [src/components/selectors/RatioStyleSelectors.tsx:147]().
    - `.glass-nav`: Used for the sticky navigation bar [src/components/Navbar.tsx:41]().
- **Buttons**:
    - `.glass-btn-base`: The base class for all glass-styled buttons [src/app/[locale]/workspace/asset-hub/components/AssetGrid.tsx:92]().
    - `.glass-btn-primary`: High-emphasis variant for primary actions like "Add Asset" [src/app/[locale]/workspace/asset-hub/components/AssetGrid.tsx:92]().
- **Inputs**:
    - `.glass-input-base`: Standard styling for triggers and form fields [src/components/selectors/RatioStyleSelectors.tsx:13]().

### Component Association Diagram: Code Entity Space to Design Token Space

```mermaid
graph TD
    subgraph "Code Entities (Components)"
        NC["Navbar.tsx"]
        RS["RatioSelector"]
        AG["AssetGrid.tsx"]
        TH["TypewriterHero.tsx"]
    end

    subgraph "Glass UI Tokens (CSS/Styles)"
        GN[".glass-nav"]
        GS[".glass-surface-modal"]
        GB[".glass-btn-base"]
        GP[".glass-btn-primary"]
        TX["var(--glass-text-primary)"]
    end

    NC --> GN
    RS --> GS
    AG --> GB
    AG --> GP
    TH --> TX
```
**Sources:** [src/components/Navbar.tsx:41](), [src/components/selectors/RatioStyleSelectors.tsx:147](), [src/app/[locale]/workspace/asset-hub/components/AssetGrid.tsx:92](), [src/components/home/TypewriterHero.tsx:74]()

## 6. Component Testing Standards

Shared components are validated using `vitest` and `renderToStaticMarkup`. 

- **Portal Testing**: Tests for `RatioSelector` and `ProviderCardShell` mock `react-dom` to verify that modals are correctly mounted to `document.body` [tests/unit/components/ratio-style-selectors.test.ts:7-15](), [tests/unit/api-config/provider-card-tutorial-modal.test.ts:9-25]().
- **Integration Contracts**: Specific routes like `panel-variant` are tested to ensure they correctly interact with the database and task submitter while respecting project-level model configurations [tests/integration/api/specific/panel-variant-route.test.ts:183-230]().

**Sources:** [tests/unit/components/ratio-style-selectors.test.ts:49-107](), [tests/integration/api/specific/panel-variant-route.test.ts:1-230]()

---

# Page: Home, Auth & Profile Pages

# Home, Auth & Profile Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/product-shell.md
- messages/en/home.json
- messages/zh/auth.json
- messages/zh/home.json
- messages/zh/legal.json
- messages/zh/profile.json

</details>



This section details the user lifecycle management within the waoowaoo platform, covering identity verification via NextAuth.js, session persistence, the home page creation center, user profile management, legal/landing pages, and locale switching.

## 1. Home Page and Creation Center

The home page (`src/app/[locale]/page.tsx`) serves as the primary entry point for users to initiate new creative projects. It features a prominent input field for a project prompt and displays recently worked-on projects.

### Project Creation Flow
Users can start a new project by providing a one-line prompt and selecting an aspect ratio.

```mermaid
graph TD
    A[User enters prompt and selects aspect ratio] --> B{Click "Start making"};
    B --> C[Call API to create project];
    C --> D{Project creation successful?};
    D -- Yes --> E[Redirect to new project workspace];
    D -- No --> F[Display "Failed to create project" error];
```
**Figure 1: Project Creation Flow**

The text for the home page, including the title, subtitle, input placeholder, and recent project messages, is managed through internationalization files [messages/en/home.json:1-20](), [messages/zh/home.json:1-20]().

- **Title**: "What do you want to make" [messages/en/home.json:2]()
- **Subtitle**: "one line is enough — it takes it from there…" [messages/en/home.json:3]()
- **Input Placeholder**: "e.g. A courier finds a phone that talks back…" [messages/en/home.json:4]()
- **Default Project Name**: "New Project {timestamp}" [messages/en/home.json:7]()

**Sources:**
- [messages/en/home.json:1-20]()
- [messages/zh/home.json:1-20]()

## 2. Authentication System

The application uses **NextAuth.js** for session management and authentication. The primary entry point is the custom sign-in page which supports credential-based login [src/app/[locale]/auth/signin/page.tsx:10-127](). The authentication system adheres to several invariants defined in the product shell architecture, such as `PS-03` (session and business identity separation) and `PS-11` (unique authentication entry point) [docs/architecture/modules/product-shell.md:21-22](), [docs/architecture/modules/product-shell.md:39-44]().

### Data Flow: Sign-In Process
The sign-in flow transitions from the client-side React state to the NextAuth `signIn` handler, eventually redirecting the user to their authenticated home target [src/app/[locale]/auth/signin/page.tsx:35](). The authentication messages are localized [messages/zh/auth.json:1-88]().

| Step | Action | Code Reference |
| :--- | :--- | :--- |
| 1 | User submits `username` and `password` | [src/app/[locale]/auth/signin/page.tsx:18-22]() |
| 2 | Call `signIn("credentials", ...)` | [src/app/[locale]/auth/signin/page.tsx:24-28]() |
| 3 | Handle `RateLimited` or generic errors | [src/app/[locale]/auth/signin/page.tsx:30-33]() |
| 4 | Redirect to authenticated dashboard | [src/app/[locale]/auth/signin/page.tsx:35-37]()

**Sources:**
- [src/app/[locale]/auth/signin/page.tsx:10-127]()
- [docs/architecture/modules/product-shell.md:21-22]()
- [docs/architecture/modules/product-shell.md:39-44]()
- [messages/zh/auth.json:1-88]()

## 3. Profile Page

The profile page (`src/app/[locale]/profile/page.tsx`) provides users with an overview of their account, including available credits, recent transactions, and API configuration. It also allows for managing account security settings like display name, email, and password.

### Profile Page Sections
The profile page is structured into several key areas:
- **Account Overview**: Displays available balance, frozen credits, and total spent [messages/zh/profile.json:8-16]().
- **Recent Transactions**: Lists recent credit transactions, with options to view all [messages/zh/profile.json:6-7]().
- **API Configuration**: Manages API keys for various AI providers.
- **Account Security**: Allows users to update their display name, bind/unbind Google/WeChat accounts, and set/change passwords [messages/zh/profile.json:101-148]().

### Account Security Management
The `AccountSecurity` component handles display name updates, email binding, and password management.
- **Display Name**: Users can update their display name, with validation for length and uniqueness [messages/zh/profile.json:106-114]().
- **Password**: Users can set a new password or change an existing one, requiring current password verification for changes [messages/zh/profile.json:131-148]().

**Sources:**
- [messages/zh/profile.json:1-184]()

## 4. API Configuration & Provider Management

The Profile page contains a sophisticated **API Configuration** tab where users manage their API keys for various AI providers (OpenAI, Fal.ai, ByteDance Ark, Aliyun Bailian, etc.) and configure custom model settings.

### Provider Abstraction
Providers are defined via a unified interface that supports different gateway routes and authentication modes [src/app/[locale]/profile/components/api-config/types.ts:16-25]().

| Field | Description |
| :--- | :--- |
| `id` | Unique identifier (e.g., `ark`, `fal`, `openai`) |
| `apiMode` | Either `openai-official` or `gemini-sdk` [src/app/[locale]/profile/components/api-config/types.ts:23]() |
| `gatewayRoute` | Determines if traffic goes through `official` or `openai-compat` gateways [src/app/[locale]/profile/components/api-config/types.ts:24]()

### Preset Models
The system maintains a comprehensive list of `PRESET_MODELS` across three categories: `llm`, `image`, and `video` [src/app/[locale]/profile/components/api-config/types.ts:92-150](). These presets allow users to quickly enable known models with pre-defined capabilities.

**Sources:**
- [src/app/[locale]/profile/components/api-config/types.ts:1-150]()
- [tests/unit/api-config/preset-coming-soon.test.ts:1-62]()

## 5. Model Capability & Selection

Model selection is integrated into the project workflow through the `ModelCapabilityDropdown` and the `Project Config` modal. This allows users to override global settings on a per-project basis [messages/en/configModal.json:2-3]().

### Model Roles
Users can assign specific models to different stages of the novel-to-video pipeline:
- **Analysis Model**: Used for novel parsing and screenplay conversion [messages/en/configModal.json:12]().
- **Storyboard Model**: Generates the visual panels [messages/en/configModal.json:15]().
- **Video Model**: Handles the image-to-video synthesis [messages/en/configModal.json:17]().
- **Audio Model**: Performs TTS (Text-to-Speech) [messages/en/configModal.json:18]().

### Technical Entity Mapping: Configuration Space
The following diagram illustrates how UI components interact with the underlying configuration types and contracts.

**Figure 2: Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "UI Space (React Components)"
        SignIn["SignIn Page [signin/page.tsx]"]
        ApiConfig["ApiConfig Tab [api-config/types.ts]"]
        ProjConfig["ProjectConfig Modal [configModal.json]"]
    end

    subgraph "Code Entity Space (Logic & Types)"
        NextAuth["NextAuth.js Session"]
        CustomModel["CustomModel Interface"]
        ModelKey["modelKey (provider::modelId)"]
        Capabilities["ModelCapabilities"]
    end

    SignIn -- "authenticates" --> NextAuth
    ApiConfig -- "manages" --> CustomModel
    ProjConfig -- "selects" --> ModelKey
    CustomModel -- "defines" --> Capabilities
    ModelKey -- "resolves to" --> CustomModel
```

**Sources:**
- [src/app/[locale]/profile/components/api-config/types.ts:45-65]()
- [messages/en/configModal.json:1-28]()
- [src/lib/model-config-contract.ts]()

## 6. Data Flow: Authentication to API Execution

When an AI task is triggered, the system resolves the user's session and retrieves the configured provider keys to authorize the outbound request.

**Figure 3: Authentication & Provider Data Flow**
```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant S as Next.js Server
    participant DB as Database (Prisma)
    participant GW as Model Gateway

    U->>S: Request Task (e.g., Analyze Novel)
    S->>S: Check Session (NextAuth)
    S->>DB: Fetch User API Config (apiKey, baseUrl)
    DB-->>S: Return Provider Credentials
    S->>S: Resolve Model via modelKey [provider::modelId]
    S->>GW: Outbound Request with User API Key
    GW-->>S: AI Response
    S-->>U: Stream Result
```

### Capability Validation
Before a task is submitted to the [BullMQ worker system](), the `ModelCapabilities` are checked to ensure parameters like `videoResolution` or `aspectRatio` are supported by the selected model [src/app/[locale]/profile/components/api-config/types.ts:63](), [messages/en/configModal.json:19]().

**Sources:**
- [src/app/[locale]/profile/components/api-config/types.ts:4-13]()
- [src/app/[locale]/auth/signin/page.tsx:18-43]()
- [messages/en/configModal.json:11-22]()

## 7. Legal and Landing Pages

The application includes various legal and landing pages, such as Terms of Service, Privacy Policy, and Refund Policy. These pages are localized and contain detailed information about the platform's policies.

### Localization of Legal Content
The content for legal pages is stored in JSON files, allowing for easy translation and management [messages/zh/legal.json:1-134](). Each legal document has an eyebrow, title, description, and sections with titles and bodies.

For example, the Terms of Service (`terms`) includes sections like `merchant`, `service`, `credits`, `acceptableUse`, `content`, `account`, `payments`, `liability`, and `law` [messages/zh/legal.json:14-55](). The Privacy Policy (`privacy`) covers `controller`, `dataCollected`, `userContent`, `providers`, `payments`, `retention`, `rights`, `security`, and `contact` [messages/zh/legal.json:60-99]().

**Sources:**
- [messages/zh/legal.json:1-134]()

## 8. Locale Switching

The platform supports locale-aware routing and navigation, ensuring that the user interface, accessible names, error messages, and confirmation prompts are presented in the current locale [docs/architecture/modules/product-shell.md:15-17](). The `PS-01` invariant states that the current language owns the current interface [docs/architecture/modules/product-shell.md:15-17](). Locale navigation must use `@/i18n/navigation` and preserve the current product pathname and persistent entity identity when switching languages [docs/architecture/modules/product-shell.md:23-24]().

**Sources:**
- [docs/architecture/modules/product-shell.md:15-17]()
- [docs/architecture/modules/product-shell.md:23-24]()

---

# Page: HTTP API Surface

# HTTP API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/async-task-lifecycle.md
- docs/architecture/modules/product-shell.md
- docs/architecture/modules/workspace-resource.md

</details>



This page catalogs the HTTP API routes exposed by the waoowaoo application, primarily located under `src/app/api/`. It details the contract for API authentication and error handling, and describes the `src/lib/http` adapters used for client-side interactions.

The API surface is designed to provide a clear separation of concerns, with distinct endpoints for managing projects, interacting with the AI assistant, handling tasks, managing resources and assets, processing payments, and internal operations. A consistent contract for authentication and error reporting ensures predictable behavior across the API.

## API Route Catalog

The `src/app/api/` directory houses the Next.js API routes, which serve as the primary HTTP interface for the application. These routes are organized by domain to reflect the application's core functionalities.

### Projects API

Routes under `src/app/api/projects/` manage project-related operations. This includes creating, retrieving, updating, and deleting projects, as well as managing project-specific configurations and settings.

### Assistant API

The `src/app/api/assistant/` routes facilitate interaction with the AI assistant. This involves managing assistant threads, submitting user turns, retrieving assistant responses, and handling real-time updates via Server-Sent Events (SSE). The assistant's lifecycle and interaction model are detailed in [3.1. Assistant Thread & Turn Lifecycle]().

### Tasks API

Routes in `src/app/api/tasks/` are responsible for managing asynchronous tasks within the system. This includes submitting new tasks, querying task status, and retrieving task results. The underlying task execution model is described in [2.2.1. Async Task Lifecycle]().

### Resources API

The `src/app/api/resources/` endpoints provide an interface for managing `WorkspaceResource` entities. This includes operations like creating, reading, updating, moving, and deleting resources within a project's workspace. The `WorkspaceResource` model is central to content creation and is detailed in [4.1. Workspace Resource Tree]().

**Diagram: WorkspaceResource API Flow**
```mermaid
graph TD
    User["User Action (UI/Agent)"] --> HTTP_API["HTTP API Request"]
    HTTP_API -- "/api/resources/create" --> CreateResource["src/app/api/resources/create/route.ts"]
    HTTP_API -- "/api/resources/[id]" --> GetResource["src/app/api/resources/[id]/route.ts"]
    HTTP_API -- "/api/resources/[id]/move" --> MoveResource["src/app/api/resources/[id]/move/route.ts"]
    HTTP_API -- "/api/resources/[id]/delete" --> DeleteResource["src/app/api/resources/[id]/delete/route.ts"]

    CreateResource --> WorkspaceResourcePersistence["src/lib/workspace-resource/**"]
    GetResource --> WorkspaceResourcePersistence
    MoveResource --> WorkspaceResourcePersistence
    DeleteResource --> WorkspaceResourcePersistence

    WorkspaceResourcePersistence -- "WR-01: Catalog is sole authority" --> PrismaDB["Prisma (MySQL)"]
    WorkspaceResourcePersistence -- "WR-06: Explicit write entry points" --> PrismaDB
    WorkspaceResourcePersistence -- "WR-11: Move/Delete/Restore semantics" --> PrismaDB

    subgraph "WorkspaceResource Persistence (src/lib/workspace-resource)"
        WorkspaceResourcePersistence
    end
    subgraph "Database"
        PrismaDB
    end
```
Sources: [docs/architecture/modules/workspace-resource.md:16-20](), [docs/architecture/modules/workspace-resource.md:33-36](), [docs/architecture/modules/workspace-resource.md:50-55]()

### Assets API

The `src/app/api/assets/` routes handle the management of global assets, distinct from project-specific resources. This includes uploading, retrieving, and managing different variants of media assets. More information can be found in [4.2. Asset Hub & Scope Ownership]().

### Operations API

Endpoints under `src/app/api/operations/` expose the core business operations of the platform. These operations are defined in `src/lib/operations/` and represent atomic, durable actions that can be performed by users or agents. The operations layer and its contract are detailed in [2.3. Operations Layer & Plan Contract]().

### Payments API

The `src/app/api/payments/` routes manage billing, credit usage, and subscription-related functionalities. This includes initiating payments, checking credit balances, and retrieving payment history. The billing system is further described in [7.1. Credits, Cost & Ledger]().

### Internal/Codex-Runtime API

The `src/app/api/internal/codex-runtime/` routes are used for internal communication, specifically with the isolated Codex creative runtime. These endpoints facilitate tasks such as syncing workspace data, managing runtime instances, and executing creative tasks within the sandbox environment. The Codex runtime is explained in [3.2. Codex Creative Runtime]().

### SSE API

The `src/app/api/sse/` endpoint provides a Server-Sent Events (SSE) stream for real-time updates and notifications to the client, particularly for assistant interactions and task progress. This is a key component of the Assistant UI, as discussed in [6.2. Assistant UI & SSE Streaming]().

### Admin API

Routes under `src/app/api/admin/` are restricted to administrative users and provide functionalities for system management, monitoring, and diagnostics. This includes actions like downloading logs, managing user accounts, and overriding system settings.

## API Authentication and Error Contract

The API surface adheres to a consistent contract for authentication and error handling, ensuring security and predictable error responses.

### API Authentication (`src/lib/api-auth.ts`)

Authentication for protected API routes is managed by `src/lib/api-auth.ts` [src/lib/api-auth.ts](). This module ensures that only authenticated users can access sensitive endpoints. The primary source of identity for user APIs is the browser session [docs/architecture/modules/product-shell.md:28-29](). Internal tokens or user IDs provided by the caller are not accepted as parallel identity entry points [docs/architecture/modules/product-shell.md:28-31](). Administrative actions require explicit administrator authorization [docs/architecture/modules/product-shell.md:31-32]().

**Diagram: API Authentication Flow**
```mermaid
graph TD
    Client[("Client Request")] --> API_Route["API Route (e.g., /api/projects)"]
    API_Route --> AuthMiddleware["Authentication Middleware"]
    AuthMiddleware -- "Valid Session?" --> API_Auth["src/lib/api-auth.ts"]
    API_Auth -- "User ID from Session" --> ProtectedHandler["Protected Route Handler"]
    API_Auth -- "Admin Check (if applicable)" --> AdminHandler["Admin Route Handler"]
    AuthMiddleware -- "401 Unauthorized" --> Client
    ProtectedHandler --> DataAccess["Data Access Layer"]
    AdminHandler --> AdminOperations["Admin Operations"]
```
Sources: [src/lib/api-auth.ts](), [docs/architecture/modules/product-shell.md:28-32]()

### API Errors (`src/lib/errors/`)

The application uses a standardized error contract defined in `src/lib/errors/`. HTTP APIs return stable, typed error codes and necessary non-sensitive identity information [docs/architecture/modules/product-shell.md:49-50](). User-facing error messages are localized via the i18n catalog and are not directly derived from internal error messages, provider messages, or stack traces [docs/architecture/modules/product-shell.md:50-52](). Unknown internal errors are converged into stable codes for external consumption [docs/architecture/modules/product-shell.md:52-53]().

The client-side error handling is centralized, with a unified error client/hook/toast context responsible for projecting stable codes into localized messages, next steps, and reference IDs [docs/architecture/modules/product-shell.md:54-56](). Raw messages, stack traces, or provider-specific error texts are never displayed directly to the user [docs/architecture/modules/product-shell.md:56-57]().

**Diagram: API Error Handling**
```mermaid
graph TD
    API_Handler["API Route Handler"] --> BusinessLogic["Business Logic"]
    BusinessLogic -- "Error Occurs" --> ErrorFactory["src/lib/errors/ Error Factory"]
    ErrorFactory -- "Typed Error Code + Identity" --> API_Response["HTTP API Response (JSON)"]
    API_Response --> Client["Client Application"]
    Client -- "Error Client/Hook/Toast" --> UI_Display["Localized UI Error Message"]
    ErrorFactory -- "PS-13: Stable typed code" --> API_Response
    UI_Display -- "PS-14: Unified client error entry" --> Client
```
Sources: [src/lib/errors/]() [docs/architecture/modules/product-shell.md:49-57]()

## HTTP Adapters (`src/lib/http/`)

The `src/lib/http/` directory contains client-side HTTP adapters and utilities. These adapters abstract away the details of making HTTP requests, providing a consistent interface for interacting with the backend API. They often integrate with React Query hooks for data fetching, caching, and state management, as mentioned in [6.3. Shared Components, Hooks & Data Layer](). These adapters ensure that API calls adhere to the defined authentication and error contracts, simplifying client-side development and improving maintainability.
Sources: [src/lib/http/]()

---

# Page: Billing & Approval

# Billing & Approval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/billing-approval.md

</details>



This page provides a high-level overview of the billing and approval mechanisms within the waoowaoo platform. It covers how operations are quoted, approved, and how credits are deducted from user balances, including subscription models. The system is designed to ensure financial consistency and prevent overspending by requiring explicit approval for billable actions and managing a robust credit ledger.

## Purpose and Scope

All chargeable operations first generate an immutable `PlanSnapshot` and a quote. Users then approve these plans or authorize budgets, leading to the creation of a `Task` and subsequent credit deduction [docs/architecture/modules/billing-approval.md:7-9](). The system ensures that pricing, balance, freezing, and retry semantics are centrally managed, preventing inconsistencies across different channels like Web, MCP, and CLI.

This page serves as a parent page, introducing the core concepts. For in-depth technical details, refer to the child pages:
- [Credits, Cost & Ledger](#7.1)
- [Operation Approval & Plan Grants](#7.2)

## Core Principles and Invariants

The billing and approval system adheres to several key invariants to maintain integrity and accuracy:

*   **Single Source of Truth for Pricing (BA-01)**: There is only one representation of pricing. The pricing catalog, model parameters, and input quantities are calculated by the billing policy. UI, MCP schema, and clients must not estimate prices independently [docs/architecture/modules/billing-approval.md:16-19]().
*   **Cost and Retail Linked (BA-01A)**: Each cataloged capability item declares both vendor cost and user retail price. Retail prices must align with costs in terms of mode, unit, and tier order [docs/architecture/modules/billing-approval.md:20-26]().
*   **Plan Precedes Side Effects (BA-02)**: Permissions, models, parameters, resource references, server-side placement, output quantities, path syntax, and existing tree conflicts are validated *before* payment. `PlanSnapshot` creation must precede any provider submission or resource creation [docs/architecture/modules/billing-approval.md:33-36]().
*   **Frozen Input (BA-03)**: The `Snapshot` freezes the actual resource ID, content version, path, operation revision, model parameters, server-derived placement, and quote. Execution uses this exact `Snapshot` [docs/architecture/modules/billing-approval.md:38-39]().
*   **Precise Authorization (BA-05)**: A `Grant` authorizes only a specific `Snapshot`, or a budget with explicit amount, scope, and duration [docs/architecture/modules/billing-approval.md:42-43]().
*   **Idempotent Submission (BA-06)**: Repeated requests with the same identity, `Snapshot`, and execution identity return the same `Task` or batch. Different inputs or contract versions result in a typed conflict, preventing re-billing [docs/architecture/modules/billing-approval.md:45-47]().
*   **Single Ledger (BA-07)**: The `Billing ledger` is the sole writer for freezing, deduction, refunds, and display. `Task`, Provider callbacks, UI, and Agent cannot directly modify balances [docs/architecture/modules/billing-approval.md:49-50]().
*   **LLM Post-Payment, Real-time Settlement (BA-17)**: LLM model prices are determined *after* execution. Each completed Provider generation or search request has an independent idempotent identity and settles in real-time, writing precise user retail prices and deducting integer balance [docs/architecture/modules/billing-approval.md:62-67]().

## Billing Lifecycle Overview

The billing process involves several stages, from quoting an operation to deducting credits and managing subscriptions.

### Billing & Approval Flow

```mermaid
graph TD
    UserRequest[("User Initiates Operation")] --> OperationPlanning[("Operation Planning (src/lib/operations/planning.ts)")]
    OperationPlanning --> PlanSnapshot[("Create PlanSnapshot (operation-plan-snapshot.ts)")]
    PlanSnapshot --> QuoteGeneration[("Generate Quote (src/lib/ai-registry/pricing-*.ts)")]
    QuoteGeneration --> UserApproval[("User Approval (approval routes)")]
    UserApproval -- "Approved" --> GrantCreation[("Create Approval Grant")]
    GrantCreation --> TaskSubmission[("Submit Task (approved-plan-submitter.ts)")]
    TaskSubmission --> CreditFreeze[("Freeze Credits (src/lib/billing/**)")]
    CreditFreeze --> TaskExecution[("Execute Task")]
    TaskExecution -- "LLM Call" --> LLMRealtimeSettlement[("LLM Real-time Settlement (ee/src/billing/llm-realtime-settlement.ts)")]
    TaskExecution -- "Other Billable" --> CreditDeduction[("Deduct Credits (src/lib/billing/**)")]
    CreditDeduction --> BalanceUpdate[("Update User Balance")]
    TaskExecution -- "Failed/Cancelled" --> CreditRollback[("Rollback Credits (src/lib/billing/**)")]

    style UserRequest fill:#fff,stroke:#333,stroke-width:2px
    style OperationPlanning fill:#fff,stroke:#333,stroke-width:2px
    style PlanSnapshot fill:#fff,stroke:#333,stroke-width:2px
    style QuoteGeneration fill:#fff,stroke:#333,stroke-width:2px
    style UserApproval fill:#fff,stroke:#333,stroke-width:2px
    style GrantCreation fill:#fff,stroke:#333,stroke-width:2px
    style TaskSubmission fill:#fff,stroke:#333,stroke-width:2px
    style CreditFreeze fill:#fff,stroke:#333,stroke-width:2px
    style TaskExecution fill:#fff,stroke:#333,stroke-width:2px
    style LLMRealtimeSettlement fill:#fff,stroke:#333,stroke-width:2px
    style CreditDeduction fill:#fff,stroke:#333,stroke-width:2px
    style BalanceUpdate fill:#fff,stroke:#333,stroke-width:2px
    style CreditRollback fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [docs/architecture/modules/billing-approval.md:7-9](), [docs/architecture/modules/billing-approval.md:81-86]()

### Credit Management and Subscriptions

The system manages user balances across two distinct pools: a subscription pool and a top-up pool. The subscription pool is spent first, is issued periodically, and expires at the end of its cycle. The top-up pool is permanent [docs/architecture/modules/billing-approval.md:55-57](). Freezes record the contribution from each pool, and settlements/rollbacks return funds to their original source. Expired subscription credits are voided upon release [docs/architecture/modules/billing-approval.md:57-59]().

Each subscription issuance is an idempotent write identified by `(payment term, period)` [docs/architecture/modules/billing-approval.md:60-61](). New purchases or upgrades create new term identities.

For a detailed explanation of integer credit units, freeze/confirm/rollback mechanisms, and subscription credit pools, see [Credits, Cost & Ledger](#7.1).

## Operation Approval and Plan Grants

Before any significant, billable operation can proceed, it often requires explicit user approval. This is managed through `Approval Grants`.

### Approval Process

The approval process ensures that users are aware of the cost and impact of an operation before it is executed. This involves:
*   **Plan Snapshot**: An immutable snapshot of the operation's parameters and estimated cost is created [docs/architecture/modules/billing-approval.md:38-39]().
*   **Approval Grant**: Users grant approval for a specific `PlanSnapshot` [docs/architecture/modules/billing-approval.md:42-43](). This grant is then used by the `approved-plan-submitter` to create the actual `Task` [docs/architecture/modules/billing-approval.md:86]().
*   **Revalidation**: The grant and its associated plan are revalidated before execution to ensure no parameters have changed [docs/architecture/modules/billing-approval.md:85]().

For more information on approval grants, the `approved-plan-submitter`, and how `BILLING_MODE` is handled, see [Operation Approval & Plan Grants](#7.2).

## Child Pages

*   **[Credits, Cost & Ledger](#7.1)**: This page delves into the specifics of `src/lib/billing`, covering integer credit units, the freeze/confirm/rollback mechanism, real-time LLM billing, subscription credit pools, balance transactions, and reconciliation scripts.
*   **[Operation Approval & Plan Grants](#7.2)**: This page details approval grants, the `approved-plan-submitter`, transactional task creation, assistant billing confirmation, `BILLING_MODE` handling, and billing concurrency/integration tests.

**Sources:**
[docs/architecture/modules/billing-approval.md:7-9]()
[docs/architecture/modules/billing-approval.md:16-19]()
[docs/architecture/modules/billing-approval.md:20-26]()
[docs/architecture/modules/billing-approval.md:33-36]()
[docs/architecture/modules/billing-approval.md:38-39]()
[docs/architecture/modules/billing-approval.md:42-43]()
[docs/architecture/modules/billing-approval.md:45-47]()
[docs/architecture/modules/billing-approval.md:49-50]()
[docs/architecture/modules/billing-approval.md:55-57]()
[docs/architecture/modules/billing-approval.md:57-59]()
[docs/architecture/modules/billing-approval.md:60-61]()
[docs/architecture/modules/billing-approval.md:62-67]()
[docs/architecture/modules/billing-approval.md:81-86]()

---

# Page: Credits, Cost & Ledger

# Credits, Cost & Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/billing-approval.md

</details>



The billing system in waoowaoo provides a robust, ledger-based mechanism for tracking AI resource consumption. It implements a **freeze-confirm-rollback** lifecycle to ensure financial consistency across asynchronous tasks and external API calls. Pricing is strictly resolved from a unified pricing catalog, preventing hardcoded fallback values and ensuring transparency in multi-provider environments.

## Cost Calculation (`src/lib/billing/cost.ts`)

The `cost.ts` module serves as the central pricing engine. It calculates costs based on units (tokens, seconds, or counts) and applies a markup defined in the `MARKUP` constant [src/lib/billing/cost.ts:24-32]().

### Core Calculation Functions
The system provides specialized functions for different media types, all of which internally call `resolveModelPriceStrict` [src/lib/billing/cost.ts:82-136]() to fetch rates from the pricing catalog.

| Function | Unit | Description |
| :--- | :--- | :--- |
| `calcText` | Token | Calculates LLM cost based on input and output tokens [src/lib/billing/cost.ts:237-251](). |
| `calcImage` | Image | Calculates cost per image, supporting resolution and quality multipliers [src/lib/billing/cost.ts:253-286](). |
| `calcVideo` | Video/Second | Supports resolution-aware pricing and duration scaling [src/lib/billing/cost.ts:288-314](). |
| `calcVoice` | Second | Calculates TTS cost based on character count or duration [src/lib/billing/cost.ts:314](). |
| `calcLipSync` | Call | Fixed per-call cost for lip-sync operations [src/lib/billing/cost.ts:314](). |

### Currency & Scaling
All internal calculations are performed in a base currency (typically USD or CNY depending on the provider) and converted using `USD_TO_CNY` [src/lib/billing/cost.ts:22](). The system supports "Shadow Usage" tracking via `recordShadowUsage` [src/lib/billing/ledger.ts:169-194](), allowing the system to log costs without deducting real balance.

**Sources:** [src/lib/billing/cost.ts:1-314](), [src/lib/billing/ledger.ts:169-194]()

---

## Ledger Lifecycle & Operations

The ledger system manages the `BillingLedger` model in the database to track user balances and transaction history.

### Transactional Workflow
The system uses a three-step process to handle billing for potentially failing or long-running tasks:

1.  **Freeze Balance**: Before an operation begins, the estimated cost is "frozen" using `freezeBalance` [src/lib/billing/ledger.ts:28-86](). This moves the amount into a pending state, ensuring the user cannot overspend during concurrent requests.
2.  **Confirm Charge**: Upon successful completion, `confirmChargeWithRecord` [src/lib/billing/ledger.ts:121-167]() converts the freeze into a permanent deduction and records the final actual cost.
3.  **Rollback**: If the operation fails, `rollbackFreeze` [src/lib/billing/ledger.ts:88-119]() releases the frozen funds back to the user's available balance.

### Data Flow: Billing Lifecycle
The following diagram illustrates how the billing service interacts with the ledger and the worker system.

Title: Billing Lifecycle Flow
```mermaid
sequenceDiagram
    participant W as "Worker/API (src/lib/billing/service.ts)"
    participant L as "Ledger (src/lib/billing/ledger.ts)"
    participant DB as "Database (Prisma::BillingLedger)"

    W->>L: "freezeBalance(userId, amount, idempotencyKey)"
    L->>DB: "create record (status: PENDING)"
    Note over DB: "Balance is effectively reduced"
    
    alt "Operation Success"
        W->>L: "confirmChargeWithRecord(freezeId, actualAmount)"
        L->>DB: "update record (status: CONFIRMED, amount: actualAmount)"
    else "Operation Failure"
        W->>L: "rollbackFreeze(freezeId)"
        L->>DB: "update record (status: ROLLEDBACK)"
    end
```
**Sources:** [src/lib/billing/ledger.ts:28-167](), [src/lib/billing/service.ts:32-150]()

---

## Technical Entities Mapping

This diagram bridges the natural language concepts of billing to the specific code entities implemented in the `waoowaoo` codebase.

Title: Billing Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Price["Price Resolution"]
        Transaction["Transaction Safety"]
        Units["Usage Units"]
        LLMBilling["Realtime LLM Billing"]
        SubscriptionPool["Subscription Credit Pool"]
    end

    subgraph "Code Entity Space"
        CostTS["src/lib/billing/cost.ts"]
        LedgerTS["src/lib/billing/ledger.ts"]
        ServiceTS["src/lib/billing/service.ts"]
        LLMSettlement["ee/src/billing/llm-realtime-settlement.ts"]
        Subscription["src/lib/billing/subscription.ts"]
        
        calc["calcText / calcVideo / calcImage"]
        freeze["freezeBalance()"]
        confirm["confirmCharge()"]
        wrap["withTextBilling() / withVoiceBilling()"]
        llmCapture["codex-model-gateway -> edition billing contract"]
        subscriptionPoolLogic["Subscription Pool Logic"]
    end

    Price --> CostTS
    CostTS --> calc
    
    Transaction --> LedgerTS
    LedgerTS --> freeze
    LedgerTS --> confirm
    
    Units --> ServiceTS
    ServiceTS --> wrap

    LLMBilling --> llmCapture
    llmCapture --> LLMSettlement

    SubscriptionPool --> Subscription
    Subscription --> subscriptionPoolLogic
```
**Sources:** [src/lib/billing/cost.ts:11-12](), [src/lib/billing/ledger.ts:28-121](), [src/lib/billing/service.ts:47-119](), [docs/architecture/modules/billing-approval.md:83](), [docs/architecture/modules/billing-approval.md:55-56]()

---

## Error Handling & Insufficient Balance

The system enforces balance checks strictly when the billing mode is set to `ENFORCE`.

### InsufficientBalanceError
If a user's available balance is less than the required amount for a freeze, the system throws an `InsufficientBalanceError` [src/lib/billing/errors.ts:22-29](). The `handleBillingError` utility [src/lib/billing/service.ts:201-209]() maps this error to a `402 Payment Required` HTTP response, providing the frontend with the `required` vs `available` amounts.

### Idempotency
To prevent double-charging during retries, the ledger uses an `idempotencyKey`. The function `getFreezeByIdempotencyKey` [src/lib/billing/ledger.ts:196-204]() checks for existing freezes before creating new ones. If a duplicate request is detected for a pending or confirmed freeze, the service rejects the call [src/lib/billing/service.ts:151-199]().

**Sources:** [src/lib/billing/errors.ts:1-30](), [src/lib/billing/ledger.ts:196-204](), [src/lib/billing/service.ts:151-209]()

## Rounding and Precision
Financial calculations utilize standard floating-point precision but are validated against the `USD_TO_CNY` exchange rate [src/lib/billing/cost.ts:22](). The `BillingOperationError` is used for issues such as `BILLING_PRICING_MODEL_AMBIGUOUS` or `BILLING_CAPABILITY_PRICE_NOT_FOUND` [src/lib/billing/cost.ts:96-120](), ensuring that the system fails loudly if a model's price cannot be determined accurately.

**Sources:** [src/lib/billing/cost.ts:96-135]()

## Billing Invariants and Realtime LLM Billing

The billing system adheres to a set of strict invariants to ensure accuracy and consistency, as detailed in the architecture documentation [docs/architecture/modules/billing-approval.md]().

### Key Invariants
*   **BA-01 — Single Source of Truth for Pricing**: All pricing information must originate from a single, authoritative source (`src/lib/ai-registry/pricing-*.ts`) [docs/architecture/modules/billing-approval.md:16-19](). There should be no duplicate JSON files or scripts that independently define prices.
*   **BA-01D — Unit of Measurement**: Pricing units must reflect the actual billing basis (e.g., per token, not per million tokens) [docs/architecture/modules/billing-approval.md:29-32]().
*   **BA-07 — Single Ledger Writer**: The `BillingLedger` is the sole authority for freezing, deducting, refunding, and displaying balances [docs/architecture/modules/billing-approval.md:42-43]().
*   **BA-15 — Two Balance Pools**: User balances are divided into a subscription pool (periodically issued, expires) and a top-up pool (permanent) [docs/architecture/modules/billing-approval.md:55-56](). The subscription pool is consumed first.
*   **BA-17 — Realtime LLM Billing**: LLM costs are settled in real-time, per call, after the generation is complete, as the exact cost is often only known post-execution [docs/architecture/modules/billing-approval.md:64-67](). Pre-payment only acts as a gate.

### Realtime LLM Billing Implementation
LLM usage is captured and settled in real-time. Each completed provider generation or search request has an independent idempotent identity. The system writes the precise user retail price, handles fractional carry-overs at the user level, and deducts integer balances in the same transaction [docs/architecture/modules/billing-approval.md:64-67](). Balance movements only occur when the accumulated user price crosses an integer credit unit, avoiding rounding up per call.

The authoritative entry point for LLM usage capture and real-time settlement is `src/lib/codex-model-gateway/**` which routes to the edition billing contract, ultimately handled by `ee/src/billing/llm-realtime-settlement.ts` [docs/architecture/modules/billing-approval.md:83]().

Title: Realtime LLM Billing Flow
```mermaid
sequenceDiagram
    participant LLM_Provider as "LLM Provider"
    participant CGW as "Codex Model Gateway (src/lib/codex-model-gateway)"
    participant EBC as "Edition Billing Contract"
    participant RTS as "Realtime Settlement (ee/src/billing/llm-realtime-settlement.ts)"
    participant L as "Ledger (src/lib/billing/ledger.ts)"
    participant DB as "Database (Prisma::BillingLedger)"

    LLM_Provider-->>CGW: "LLM Generation Complete (usage data)"
    CGW->>EBC: "Forward usage data + generation identity"
    EBC->>RTS: "Invoke realtime settlement"
    RTS->>L: "calculateCostAndDeduct(userId, usage, generationId)"
    L->>DB: "Record fractional usage, update integer balance"
    Note over DB: "Balance updated only when fractional sum crosses integer unit"
```
**Sources:** [docs/architecture/modules/billing-approval.md:16-67](), [docs/architecture/modules/billing-approval.md:83]()

---

# Page: Operation Approval & Plan Grants

# Operation Approval & Plan Grants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/verify.yml
- docs/architecture/modules/billing-approval.md

</details>



This page details the system for approving operations, granting plans, and managing the associated billing. It covers the immutable nature of `PlanSnapshot`s, the role of `ApprovalGrant`s, transactional task creation, real-time LLM billing, and the handling of different `BILLING_MODE`s.

## Purpose and Scope

The core purpose of this system is to ensure that all billable operations are explicitly approved by the user or authorized by a budget before any side effects (like creating tasks or deducting credits) occur. This involves a strict separation of planning, quoting, approval, and execution. The system guarantees that pricing is canonical, plans are immutable snapshots, and credit deductions are atomic and auditable.

## Core Principles and Invariants

The billing and approval system adheres to a set of strict invariants to maintain data integrity and user trust. These are documented in `docs/architecture/modules/billing-approval.md`.

| Invariant ID | Description | Key Implications |
| :--- | :--- | :--- |
| `BA-01` | **Unique Price Representation**: Pricing catalog, models, parameters, and input quantities are calculated by a single billing policy. No second JSON, documentation, or script copy. | Prevents discrepancies between runtime pricing and validation scripts. [docs/architecture/modules/billing-approval.md:15-18]() |
| `BA-01A` | **Cost & Retail Linked**: Each catalog entry declares both vendor cost and user retail price. Retail prices must match cost mode, unit, tier order, and conditions. | Ensures consistent pricing logic and prevents direct exposure of provider costs. [docs/architecture/modules/billing-approval.md:19-26]() |
| `BA-01B` | **Cross-Provider Same Price**: Same product capability across different providers must have the same retail price. | Guarantees price consistency regardless of the underlying provider. [docs/architecture/modules/billing-approval.md:27-29]() |
| `BA-01C` | **Optional Models Must Have Price**: All user-selectable models must have a price. Missing prices fail at registration. | Prevents billing errors at runtime for user-selected models. [docs/architecture/modules/billing-approval.md:30-34]() |
| `BA-01D` | **Pricing Unit Canonical**: Pricing units must be based on actual billing metrics (e.g., per token, not per million tokens as a single amount). | Ensures accurate and transparent pricing based on measurable inputs. [docs/architecture/modules/billing-approval.md:35-39]() |
| `BA-02` | **Plan Before Side Effects**: Permissions, models, parameters, resource references, server-side placement, output quantity, path syntax, and tree conflict checks are completed *before* payment. | Prevents resource creation or provider submission before full validation. [docs/architecture/modules/billing-approval.md:40-44]() |
| `BA-03` | **Freeze Same Input**: `PlanSnapshot` freezes resource IDs, content versions, paths, operation revisions, model parameters, server-derived placement, and quote. | Ensures that the executed plan is exactly what was quoted and approved. [docs/architecture/modules/billing-approval.md:45-48]() |
| `BA-05` | **Precise Authorization**: `Grant` authorizes a single `PlanSnapshot` or a specific budget/duration. | Prevents broad or ambiguous approvals. [docs/architecture/modules/billing-approval.md:49-51]() |
| `BA-06` | **Idempotent Submission**: Same request identity, `Snapshot`, and execution identity return the same task/batch. | Guarantees that repeated submissions do not lead to duplicate charges. [docs/architecture/modules/billing-approval.md:52-55]() |
| `BA-07` | **Single Ledger Writer**: The `BillingLedger` is the sole writer for freezes, deductions, refunds, and display. | Centralizes and controls all financial transactions. [docs/architecture/modules/billing-approval.md:56-58]() |
| `BA-08` | **Attempt & Business Charge Separation**: Provider attempts are retriable, but a single business execution holds one authorization and cost. | Allows retries without re-charging the user. [docs/architecture/modules/billing-approval.md:59-61]() |
| `BA-09` | **Batch as Single Plan**: Entire batch is validated/quoted/authorized once, then fanned out. | Ensures consistent pricing and approval for batch operations. [docs/architecture/modules/billing-approval.md:62-65]() |
| `BA-11` | **Canonical Fields for Quoting**: Planner, billing policy, and handler consume the same frozen payload. | Prevents misinterpretation of input parameters across different stages. [docs/architecture/modules/billing-approval.md:66-69]() |
| `BA-12` | **Destructive Approval Freezes Precise Input**: Non-billing deletions normalize input before approval card display. `ApprovalIdentity` includes canonical input hash. | Prevents malicious or accidental changes to destructive operations after approval. [docs/architecture/modules/billing-approval.md:70-74]() |
| `BA-13` | **Cancel/Clear Prevents Side Effects**: Cancellation and pending interactions are atomically closed under a project lock. | Ensures that operations are not started if they have been cancelled or cleared. [docs/architecture/modules/billing-approval.md:75-78]() |
| `BA-15` | **Two Balance Pools**: Subscription pool used first, then top-up pool. Subscription credits expire. | Manages different credit types and their expiration rules. [docs/architecture/modules/billing-approval.md:79-85]() |
| `BA-16` | **Idempotent Period Granting**: Each period grant has a unique identity `(paid term, period number)`. | Prevents duplicate credit grants for subscriptions. [docs/architecture/modules/billing-approval.md:86-92]() |
| `BA-17` | **LLM Post-Payment, Real-time Settlement**: LLM costs are settled in real-time after completion, not pre-quoted. Pre-flight checks only for available balance. | Adapts to the dynamic nature of LLM pricing and ensures accurate billing. [docs/architecture/modules/billing-approval.md:93-99]() |
| `BA-18` | **Deterministic Preflight Before Plan**: All model selection, credential checks, project capabilities, option compatibility, and resource conflicts are resolved before `PlanSnapshot` creation. | Catches errors early and provides structured feedback. [docs/architecture/modules/billing-approval.md:100-106]() |
| `BA-19` | **Single Seat Referee for Paid Activities**: Capacity and deduplication are owned by an admission service. | Centralizes control over paid activity slots and prevents overbooking. [docs/architecture/modules/billing-approval.md:107-112]() |

Sources:
- [docs/architecture/modules/billing-approval.md:1-112]()

## Operation Planning and Approval Flow

The process for executing a billable operation involves several distinct stages: planning, quoting, approval, and submission. This ensures that users are fully aware of costs and explicitly consent before any charges are incurred.

### 1. Planning and `PlanSnapshot` Creation

When an agent or user initiates an operation, the system first generates an `OperationPlanSnapshot`. This snapshot is an immutable record of the proposed operation, including all parameters, estimated costs, and potential side effects.

- **`src/lib/operations/planning.ts`**: This module is responsible for orchestrating the planning phase. It takes the desired operation and its parameters, performs preflight checks (`BA-18`), and generates a quote.
- **`operation-plan-snapshot.ts`**: Defines the structure and creation logic for the `PlanSnapshot`. This snapshot freezes all relevant inputs (`BA-03`), ensuring that the approved plan is exactly what will be executed.

### 2. Quoting and Cost Estimation

The `PlanSnapshot` includes a quote generated by the billing policy. This quote is derived from the canonical pricing catalog (`BA-01`) and considers all relevant factors like model, resolution, duration, and quantity.

- **`src/lib/ai-registry/pricing-*.ts`**: These files define the authoritative pricing catalog, including vendor costs and user retail prices (`BA-01A`).
- **`src/lib/billing/**`**: This directory contains the core billing logic for quoting, freezing, settlement, and refunds, as well as managing the two balance pools (`BA-15`).

### 3. User Approval (`ApprovalGrant`)

Once a `PlanSnapshot` and its quote are generated, the user is prompted for approval. An `ApprovalGrant` is a record of this explicit consent.

- **Approval Routes**: These API endpoints handle the user's interaction to approve or reject a plan.
- **`operation-plan-revalidation.ts`**: Before execution, the system revalidates the `PlanSnapshot` against the `ApprovalGrant` to ensure the grant is still valid and matches the intended operation (`BA-05`).

### 4. Transactional Task Creation and Submission

After approval, the `approved-plan-submitter` takes the `ApprovalGrant` and the `PlanSnapshot` to create the actual tasks. This process is transactional and idempotent (`BA-06`).

- **`src/lib/task/approved-plan-submitter.ts`**: This module is the authoritative entry point for submitting tasks based on an approved plan. It ensures that the `PlanSnapshot` is valid and the `ApprovalGrant` covers the operation.
- **`transactional-create.ts`**: This utility ensures that the creation of tasks and the corresponding billing deductions are atomic operations. If any part of the transaction fails, the entire operation is rolled back.

### Data Flow: Operation Approval and Submission

```mermaid
graph TD
    A[User/Agent Initiates Operation] --> B{Planning & Quoting};
    B --> C[Create OperationPlanSnapshot];
    C --> D[Generate Quote (src/lib/ai-registry/pricing-*.ts)];
    D --> E{Present Plan & Quote to User};
    E -- "User Approves" --> F[Create ApprovalGrant];
    E -- "User Rejects" --> G[Operation Cancelled];
    F --> H[ApprovedPlanSubmitter (src/lib/task/approved-plan-submitter.ts)];
    H --> I{Revalidate Plan & Grant (operation-plan-revalidation.ts)};
    I -- "Valid" --> J[Transactional Task Creation (transactional-create.ts)];
    J --> K[Freeze Credits (src/lib/billing/**)];
    K --> L[Enqueue Task(s) (BullMQ)];
    L --> M[Task Execution];
    M --> N[Confirm Charge / Rollback Freeze (src/lib/billing/**)];
    N --> O[Update BillingLedger (BA-07)];
    I -- "Invalid" --> P[Submission Rejected];

    subgraph "Key Code Entities"
        C_code["OperationPlanSnapshot (operation-plan-snapshot.ts)"]
        D_code["Pricing Catalog (src/lib/ai-registry/pricing-*.ts)"]
        F_code["ApprovalGrant (DB Entity)"]
        H_code["ApprovedPlanSubmitter (src/lib/task/approved-plan-submitter.ts)"]
        I_code["Plan Revalidation (operation-plan-revalidation.ts)"]
        J_code["Transactional Create (transactional-create.ts)"]
        K_code["Billing Ledger (src/lib/billing/**)"]
    end

    C --- C_code;
    D --- D_code;
    F --- F_code;
    H --- H_code;
    I --- I_code;
    J --- J_code;
    K --- K_code;
```

Sources:
- [docs/architecture/modules/billing-approval.md:83-87]()
- [src/lib/operations/planning.ts]()
- [src/lib/task/approved-plan-submitter.ts]()

## Real-time LLM Billing (`BA-17`)

Unlike other operations that are pre-quoted and approved, Large Language Model (LLM) usage is billed in real-time *after* the generation is complete. This is due to the dynamic nature of token usage, which cannot be accurately predicted beforehand.

- **`src/lib/codex-model-gateway/**`**: This gateway handles all interactions with AI providers. After an LLM generation is completed, it captures the actual usage (e.g., token counts).
- **Edition Billing Contract**: The `codex-model-gateway` interacts with an edition-specific billing contract.
- **`ee/src/billing/llm-realtime-settlement.ts`**: For the enterprise edition, this module is responsible for processing the actual LLM usage data and performing real-time settlement. Each completed provider generation or search request has an independent idempotent identity, ensuring that billing is accurate and not duplicated. The system deducts credits based on the precise user retail price, only moving integer balance when the cumulative user price crosses an integer credit threshold, avoiding rounding up per call. Pre-flight checks for LLMs only verify if there's *any* available balance, not a specific estimated amount.

### Data Flow: Real-time LLM Billing

```mermaid
graph TD
    A[User/Agent Request LLM Generation] --> B[Codex Model Gateway (src/lib/codex-model-gateway/**)];
    B --> C[AI Provider (e.g., OpenAI)];
    C -- "LLM Generation Complete" --> B;
    B -- "Capture Actual Usage (tokens, etc.)" --> D[Edition Billing Contract];
    D --> E[LLM Real-time Settlement (ee/src/billing/llm-realtime-settlement.ts)];
    E --> F[Billing Ledger (src/lib/billing/**)];
    F -- "Deduct Credits" --> G[User Balance Updated];
    B -- "Pre-flight Check" --> H[Check Available Balance (src/lib/billing/**)];
    H -- "Sufficient Balance?" --> B;
```

Sources:
- [docs/architecture/modules/billing-approval.md:93-99]()
- [docs/architecture/modules/billing-approval.md:82]()
- [src/lib/codex-model-gateway]()
- [ee/src/billing/llm-realtime-settlement.ts]()

## `BILLING_MODE` Handling

The system supports different billing modes, primarily controlled by the `BILLING_MODE` environment variable. This allows for flexible deployment scenarios, such as development, testing, or self-hosted environments where billing might be optional or disabled.

- **`BILLING_MODE: OFF`**: When `BILLING_MODE` is set to `OFF`, billing operations are bypassed. This is typically used in development, testing, and self-hosted deployments where billing is not enforced.
    - In the CI workflow (`.github/workflows/verify.yml`), `BILLING_MODE` is explicitly set to `OFF` [./github/workflows/verify.yml:40](). This ensures that tests do not fail due to billing-related checks or insufficient funds.
- **`BILLING_MODE: ENFORCE`**: In this mode, all billing invariants are strictly enforced. Operations require valid `PlanSnapshot`s, `ApprovalGrant`s, and sufficient user balance. This is the default for production cloud environments.

Sources:
- [./github/workflows/verify.yml:40]()

## Billing Concurrency and Integration Tests

The billing system is rigorously tested to ensure correctness, especially under concurrent conditions and various failure scenarios.

- **Integration Test Suite**: `tests/integration/billing/submitter.integration.test.ts` contains a comprehensive suite of tests for the billing submitter.
    - **Insufficient Balance**: Tests verify that tasks are rejected with an `INSUFFICIENT_BALANCE` error code if the user lacks funds [tests/integration/billing/submitter.integration.test.ts:64-95]().
    - **Queue Failure Rollback**: Ensures that if the task queue (BullMQ) fails during `addTaskJob`, any previously frozen `BalanceFreeze` records are immediately rolled back, preventing "stuck" frozen credits [tests/integration/billing/submitter.integration.test.ts:149-189]().
    - **Billing Mode Enforcement**: Validates that when `BILLING_MODE=ENFORCE`, the system strictly requires server-generated `billingInfo` [tests/integration/billing/submitter.integration.test.ts:118-147]().
- **Concurrency**: The `BA-06` invariant (idempotent submission) and `BA-07` (single ledger writer) are critical for handling concurrent requests without data corruption or duplicate charges. The `transactional-create.ts` module plays a key role in maintaining atomicity.

### Test Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[Operation Approval]
        B[Plan Grant]
        C[Transactional Task Creation]
        D[LLM Real-time Billing]
        E[Billing Mode Handling]
        F[Concurrency Testing]
    end

    subgraph "Code Entity Space"
        OP[src/lib/operations/planning.ts]
        OPS[operation-plan-snapshot.ts]
        AG[ApprovalGrant (DB Entity)]
        AP[src/lib/task/approved-plan-submitter.ts]
        TC[transactional-create.ts]
        CMG[src/lib/codex-model-gateway/**]
        ERTS[ee/src/billing/llm-realtime-settlement.ts]
        BM[BILLING_MODE (Env Var)]
        VWF[./github/workflows/verify.yml]
        BITS[tests/integration/billing/submitter.integration.test.ts]
    end

    A --> OP;
    OP --> OPS;
    B --> AG;
    AG --> AP;
    AP --> TC;
    D --> CMG;
    CMG --> ERTS;
    E --> BM;
    BM --> VWF;
    F --> BITS;

    style VWF fill:#ace,stroke:#333,stroke-width:2px
    style BITS fill:#ace,stroke:#333,stroke-width:2px
```

Sources:
- [tests/integration/billing/submitter.integration.test.ts:1-220]()
- [docs/architecture/modules/billing-approval.md:52-55]()
- [docs/architecture/modules/billing-approval.md:56-58]()

---

# Page: Storage, Media & Observability

# Storage, Media & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/logging-observability.md
- docs/architecture/modules/provider-gateway.md

</details>



This section provides an overview of how the waoowaoo platform handles object storage for media assets, normalizes media for outbound use, and implements a unified logging and observability stack. It covers the core components responsible for media persistence, access, and transformation, as well as the principles guiding the system's logging, auditing, and error reporting mechanisms.

## 8.1. Media Storage & Outbound Normalization

The platform utilizes a flexible object storage abstraction layer to manage various media types (images, videos, audio) generated by AI workflows. This system supports multiple storage backends (MinIO, S3, local filesystem) and ensures secure access through signed URLs. A critical component is the outbound normalization pipeline, which transforms internal media references into formats compatible with external AI providers. For details, see [Media Storage & Outbound Normalization](#8.1).

## 8.2. Logging & Observability

The logging and observability stack is designed to provide a single, structured stream of operational facts. All server-side processes emit JSON events to `stdout`, which serves as the authoritative output stream for collection, retrieval, and alerting. This section outlines the invariants governing the logging system, including data contracts, audit channels, and mechanisms for client-side error reporting. For details, see [Logging & Observability](#8.2).

### System Overview

The following diagram illustrates the high-level interaction between media storage, outbound normalization, and the logging components within the waoowaoo system.

```mermaid
graph TD
    subgraph "Media Management"
        A[Internal Media Assets] --> B(Storage Abstraction)
        B --> C{MinIO/S3/Local Backend}
        B --> D(Signed URL Generation)
        D --> E[Secure Media Access]
        E --> F(Outbound Normalization Pipeline)
        F --> G[External AI Providers]
    end

    subgraph "Observability Stack"
        H[Application Services] --> I(Unified Logging)
        I --> J{stdout JSON Stream}
        J --> K[Log Collection & Alerting]
        H --> L(Audit Channels)
        L --> J
        M[Client-side Errors] --> N(Client Error Reporter)
        N --> O[/api/client-log]
        O --> I
    end

    G --> H
    K --> P[Monitoring & Diagnostics]
```
Sources: [docs/architecture/modules/logging-observability.md:7-9](), [docs/architecture/modules/provider-gateway.md:107]()

---

# Page: Media Storage & Outbound Normalization

# Media Storage & Outbound Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/failure-governance.md
- docs/architecture/modules/provider-gateway.md
- docs/architecture/modules/workspace-resource.md

</details>



This page details the media storage and outbound normalization mechanisms within the waoowaoo platform. It covers the various storage backends (MinIO/S3/local), the use of signed URLs for secure access, storage access policies, and the process of outbound fetching and normalization of owned media. It also defines the image URL contract and mentions media migration/backup scripts.

## Storage Backends

The platform supports multiple storage backends for media, including MinIO, S3, and local file system storage. This flexibility allows for deployment in various environments, from local development to cloud-based production. The choice of backend is typically configured via environment variables.

Sources:
- `docs/architecture/modules/failure-governance.md`
- `docs/architecture/modules/provider-gateway.md`

## Signed URLs and Storage Access Policy

To ensure secure and controlled access to media assets, the platform utilizes signed URLs. These URLs provide temporary, time-limited access to private media objects without exposing permanent credentials. The storage access policy dictates who can access what, and under what conditions.

The system adheres to strict principles regarding media access and integrity. For instance, private images, audio, and video enter the `Provider Gateway` with a canonical storage identity [docs/architecture/modules/provider-gateway.md:71-72](). A unique owner-aware outbound entry point first verifies ownership, format, and size [docs/architecture/modules/provider-gateway.md:72-73](). Then, an exhaustive transport registry projects the media into an HTTPS URL or inline media, based on deployment capabilities and provider protocols [docs/architecture/modules/provider-gateway.md:73-75]().

Data URLs and Base64 bytes are considered wire representations, not secondary business inputs [docs/architecture/modules/provider-gateway.md:75-76](). If a model/media combination lacks the required transport, it must be explicitly rejected before Plan, Task, billing, or Provider invocation, without silent degradation or temporary uploads [docs/architecture/modules/provider-gateway.md:76-78]().

Sources:
- `docs/architecture/modules/provider-gateway.md:71-78`

## Outbound Fetch and Owned Media

The platform handles outbound fetching of media, ensuring that all external downloads go through a single, SSRF-safe exit [docs/architecture/modules/provider-gateway.md:78-79](). This involves rigorous checks on schemes, credentials, private/reserved addresses, and DNS resolution, with a "fail closed" policy for every redirect [docs/architecture/modules/provider-gateway.md:79-81](). This prevents DNS rebinding attacks and ensures that all active downloads adhere to the same security policy [docs/architecture/modules/provider-gateway.md:81-82]().

The system maintains clear ownership of media. A `WorkspaceResource` has `userId + projectId` ownership [docs/architecture/modules/workspace-resource.md:20-21](). The object storage holds the file content, while the Runtime folder is merely a disposable scratch space unrelated to the resource tree [docs/architecture/modules/workspace-resource.md:23-24]().

### Outbound Media Flow

The following diagram illustrates the outbound media flow, emphasizing the security and normalization steps.

```mermaid
graph TD
    A[User/Agent Request] --> B{Media Reference};
    B -- "Canonical Storage Identity" --> C[Provider Gateway];
    C -- "Owner-aware Outbound Entry" --> D{Ownership & Format Check};
    D -- "Valid" --> E[Transport Registry];
    E -- "Deployment Capabilities & Provider Protocol" --> F{Projection};
    F -- "HTTPS URL / Inline Media" --> G[External System];
    D -- "Invalid" --> H[Explicit Rejection];
    E -- "Missing Transport" --> H;

    subgraph "Security & Normalization"
        D;
        E;
        F;
    end

    subgraph "SSRF-Safe Exit"
        G_sub[Outbound Fetch]
        G_sub --> G_sub_1{Scheme/Creds/Private Net Check}
        G_sub_1 -- "Fail Closed on Redirects" --> G_sub_2{DNS Resolution Check}
        G_sub_2 -- "Socket Lookup Policy" --> G_sub_3[External Target]
        G_sub --> G_sub_1
    end

    C -- "src/lib/media/outbound-*.ts" --> G_sub;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style G_sub fill:#ace,stroke:#333,stroke-width:2px
    style G_sub_1 fill:#ace,stroke:#333,stroke-width:2px
    style G_sub_2 fill:#ace,stroke:#333,stroke-width:2px
    style G_sub_3 fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Outbound Media Flow**

Sources:
- `docs/architecture/modules/provider-gateway.md:71-82`
- `docs/architecture/modules/workspace-resource.md:20-24`

## Image URL Contract

The image URL contract ensures consistency and reliability in how image assets are referenced and accessed. While the specific contract details are not explicitly provided in the given text, the general principles of canonical storage identity [docs/architecture/modules/provider-gateway.md:71-72]() and owner-aware outbound access [docs/architecture/modules/provider-gateway.md:72-73]() apply. This implies that image URLs are generated dynamically, incorporating security measures like signed URLs and adhering to the defined access policies.

The `request identity` for durable requests includes the canonical storage identity of media objects, their order, and all non-media canonical options [docs/architecture/modules/provider-gateway.md:44-45](). Signed queries, expiration times, Data URLs, and Base64 bytes are considered temporary wire projections and are not part of the persistent request identity [docs/architecture/modules/provider-gateway.md:45-47]().

Sources:
- `docs/architecture/modules/provider-gateway.md:44-47`

## Media Migration and Backup Scripts

The platform includes scripts for media migration and backup. These scripts are crucial for data integrity, disaster recovery, and evolving storage strategies. While the specific paths and details of these scripts are not provided in the given text, their existence implies a robust approach to managing media assets over time.

## Key Components and Data Flow

The media storage and outbound normalization process involves several key components and a defined data flow:

1.  **`src/lib/storage`**: This module likely encapsulates the logic for interacting with different storage backends (MinIO, S3, local). It provides an abstraction layer so that the rest of the application doesn't need to know the specifics of the underlying storage.
2.  **`src/lib/media`**: This module is responsible for media-specific operations, including generating signed URLs, enforcing access policies, and handling outbound media projections.
3.  **`src/lib/ai-providers/**`**: These modules contain the provider-specific implementations, which interact with the `src/lib/media` module to obtain properly formatted and authorized media URLs for AI model inputs.
4.  **`src/lib/ai-exec/**`**: The execution engine, which handles asynchronous polling and waiting for AI provider results, also relies on the correct handling of media references.
5.  **`src/lib/media/outbound-*.ts`**: These files are the authoritative entry points for outbound media projection and download, ensuring all security and normalization policies are applied.

### Media Storage and Outbound Normalization Data Flow

```mermaid
graph TD
    A[Application Component] --> B(src/lib/storage);
    B -- "Store/Retrieve Media" --> C{Storage Backend};
    C -- "MinIO/S3/Local" --> D[Media Files];

    A --> E(src/lib/media);
    E -- "Request Signed URL / Outbound Media" --> F{Security & Policy Enforcement};
    F -- "Signed URL / Normalized Media Reference" --> G[AI Provider / External System];

    subgraph "Storage Backends"
        C;
        D;
    end

    subgraph "Media Normalization & Security"
        E;
        F;
    end

    subgraph "Outbound Fetch (src/lib/media/outbound-*.ts)"
        G_sub[Outbound Fetch Logic]
        G_sub --> G_sub_1{SSRF-Safe Checks}
        G_sub_1 --> G_sub_2[External Target]
    end

    G --> G_sub;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style G_sub fill:#ace,stroke:#333,stroke-width:2px
    style G_sub_1 fill:#ace,stroke:#333,stroke-width:2px
    style G_sub_2 fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Media Storage and Outbound Normalization Data Flow**

Sources:
- `src/lib/storage`
- `src/lib/media`
- `src/lib/ai-providers/**`
- `src/lib/ai-exec/**`
- `src/lib/media/outbound-*.ts`

---

# Page: Logging & Observability

# 8.2 Logging & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- docs/architecture/modules/logging-observability.md

</details>



This section documents the implementation and architecture of the logging and observability system in the waoowaoo codebase. It covers the unified logging framework found in `src/lib/logging`, audit channels, agent trace debugging, the `llm-observe` module, client-side error reporting, related API routes (`/api/client-log`, `/api/admin/download-logs`), and the environment variables prefixed with `LOG_*` that configure this system.

---

## Purpose and Scope

Logging in waoowaoo serves as the single, authoritative observability mechanism for all running processes and services. Instead of maintaining a separate business database, all services write JSON log events to their standard output (stdout). This central stream is the primary record of runtime events, and all downstream diagnostics, alerting, and auditing are based on it.

Key goals include:
- **Structured, single-stream JSON logging** for all services.
- **Audit event channels** for security and compliance relevant user operations.
- **Trace capture and debug** for agent execution, including prompts.
- **Client error reporting** to capture frontend issues for diagnosis.
- **Centralized APIs** to collect logs and allow downloading for self-hosted deployments.
- Environment-driven **configuration** enabling flexible control over log verbosity and capture.

The design enforces a strict contract on what is logged to protect user privacy and system correctness.

---

## 1. Unified JSON Log Stream

### Design Principles

- **LG-01:** The log stream written to stdout is the single authoritative logging output for each process. Logs are JSON objects, serialized as single lines, fully structured.
- **LG-02:** All log events conform to a strict schema (`LogEvent`), which includes standard fields: `time`, `level`, `service`, `audit`, `module`, `action`, `message`, plus identity references, error data, durations, and optional detailed context.
- **LG-03:** Logs only record **IDs, summaries, and latencies** for business events, **never full original user data** (such as full prompts or model outputs). Sensitive data is uniformly redacted in a centralized manner.
- **LG-04:** Audit logs are routed via a dedicated channel, trip auditing must always include a top-level user ID when available.
- **LG-05:** Reserved `alert.*` action namespaces are used for events requiring external alert routing.
- **LG-06:** All console output outside the main logging stream is forbidden by ESLint to avoid polluting logs.
- **LG-07:** Semantics of `action` fields are coordinated and owned by particular lifecycle-contracts—no ad hoc strings.
- **LG-08:** Separation between user-facing UI logs, Assistant logs, and internal system logs, with details and sensitive stack traces only in server-side logs.

### Implementation

- The centralized logging code lives under `src/lib/logging/`.
- Log event constructors, serializers, and context propagation are implemented in this module.
- All logging write calls serialize to one line of structured JSON.
- File-based logs are secondary copies for easier self-hosted admin retrieval.
- Logging to files uses atomic rotation by size (default ~200MB/rotation, up to 10 files) to keep disk usage bounded.
- Log-related environment variables start with `LOG_` (defined in `.env.example`), e.g., `LOG_UNIFIED_ENABLED`, `LOG_LEVEL`, `LOG_AUDIT_ENABLED`.

---

## 2. Audit Logging Channel

- Audit logs bypass usual log level filtering as they record mandatory security-relevant user actions (authentication, billing, approvals, etc.).
- They must always attach a top-level `userId` to enable queryability by user.
- Audit events use a separate enable flag (`LOG_AUDIT_ENABLED`) and dedicated `audit` field in the log event schema.
- Audit logs have distinct `action` namespaces and messages.

---

## 3. Agent Trace Debugging

- Enabling `AGENT_TRACE_DEBUG_ENABLED` writes detailed agent prompt trace logs to `logs/agent-traces/`.
- This includes prompt originals and SDK calls in the agent system.
- It is a troubleshooting feature without automatic cleanup, intended only for temporary debug during diagnosis.
- This trace is disabled by default and controlled via environment (`AGENT_TRACE_DEBUG_ENABLED=false`).

---

## 4. `llm-observe` Integration

- `llm-observe` is a module that instruments LLM provider calls.
- It records detailed metrics, latencies, failures, and sampling events about AI model usage.
- It feeds data into the unified logs as diagnostic `LogEvent`s.
- Instrumentation enables identifying latency issues and failure patterns in AI calls.
- Code instrumentation is coordinated with the provider gateway code in `src/lib/ai-exec`.
  
---

## 5. Client Error Reporter

- The frontend JavaScript bundles include error capture hooks.
- Errors in the client are sent back via POST requests to `/api/client-log`.
- This API only accepts log data for diagnostic purposes.
- Reporting supports capturing uncaught exceptions, resource load failures, and React error boundaries.
- It allows service teams to collect client-side issues that can't be caught server-side.

---

## 6. API Endpoints

- **`/api/client-log`**: Receives structured client-side error reports from browsers.
- **`/api/admin/download-logs`**: Allows authenticated administrators in self-hosted deployments to download rotated flat log files from disk for offline analysis.
- Both endpoints verify request authenticity and sanitize inputs before logs are persisted or served.
- These APIs integrate tightly with the logging subsystem in `src/lib/logging` and internal access control.

---

## 7. Configuration (LOG_* Environment Variables)

`LOG_*` variables control logging and observability behavior. Key ones from `.env.example`:

| Variable                 | Description                                                       | Default in example              |
|--------------------------|-------------------------------------------------------------------|--------------------------------|
| `LOG_UNIFIED_ENABLED`    | Enables the unified JSON log output stream                       | `true`                         |
| `LOG_LEVEL`             | Controls minimum log level (e.g. INFO, DEBUG)                    | `INFO`                         |
| `LOG_DEBUG_ENABLED`     | Enable verbose debug logs                                         | `false`                        |
| `LOG_AUDIT_ENABLED`     | Enables audit log events                                          | `true`                         |
| `AGENT_TRACE_DEBUG_ENABLED` | Enables detailed agent trace logging                            | `false`                        |
| `LOG_SERVICE`           | Service name included in logs                                     | `waoowaoo`                     |
| `LOG_FILE_MAX_BYTES`    | Max size of rotated log files in bytes (atomic rename rotation)  | `209715200` (200MB)            |
| `LOG_FILE_MAX_GENERATIONS` | Number of rotated log file generations retained                 | `10`                           |

Logs adhere to these controls globally and per-service or module granularity can be added via the `module` and `service` log fields in `LogEvent`.

---

## 8. Data Flow and Interaction Diagram

```mermaid
flowchart TD
  subgraph "Client-Side (Browser)"
    CE[Client Error Reporter]
  end

  subgraph "HTTP API Surface"
    APIClientLog[/api/client-log/]
    APIAdminLogs[/api/admin/download-logs/]
  end

  subgraph "Server-Side Logging Subsystem\n(src/lib/logging)"
    Logger[Logger & LogEvent Generator]
    AuditChannel[Audit Log Filtering & Routing]
    AgentTrace[Agent Trace Debug Writer]
    LLMObserve[llm-observe Instrumentation]
    LogFile[Rotated Log Files on disk]
    StdOut["stdout JSON Stream (authoritative)"]
  end

  CE -->|POST error data| APIClientLog
  APIClientLog --> Logger
  Logger --> StdOut
  Logger --> AuditChannel
  AuditChannel --> StdOut
  Logger --> AgentTrace
  Logger --> LLMObserve
  AgentTrace --> LogFile
  StdOut --> LogFile

  APIAdminLogs -->|Authenticated Download| LogFile
```

- Client-side errors POST to `/api/client-log`, forwarded to server Logger.
- Logger serializes structured JSON log events to stdout (authoritative).
- Separate audit channel routes audit events with required user info.
- Agent trace debug writes additional files under `logs/agent-traces/`.
- LLM provider instrumentation hooks into logging.
- Rotated log files are maintained on disk for administrative download.
- `/api/admin/download-logs` serves these stored logs for admins.

Sources: `src/lib/logging/` code, `src/lib/errors/client-reporter.ts`, `.env.example:139-149`, `docs/architecture/modules/logging-observability.md:1-62`


---

## 9. Code Entities Mapping to Observability Concepts

```mermaid
graph TD
  subgraph Logging_System
    LL[src/lib/logging/**]
    CE[src/lib/errors/client-reporter.ts]
    APILog[/api/client-log/]
    APIAdmin[/api/admin/download-logs/]
    TraceDebug[Agent Trace Logging: logs/agent-traces/]
    LLMObs[llm-observe]
  end

  subgraph Env_Config
    ENV[LOG_* vars from .env.example]
  end

  ENV --> LL
  CE --> APILog
  APILog --> LL
  LL --> TraceDebug
  LL --> LLMObs
  LL --> APIAdmin

  class LL,CE,APILog,APIAdmin,TraceDebug,LLMObs,ENV codeEntity
```

- `src/lib/logging` is the core logging implementation.
- Client error reporting logic is in `src/lib/errors/client-reporter.ts`.
- API routes for client log ingestion and admin log download are implemented under `src/app/api/`.
- `Agent Trace Debug` files are generated conditionally by `src/lib/logging` when enabled.
- `llm-observe` hooks into `src/lib/logging` for LLM provider call telemetry.
- All logging behavior is configurable via `LOG_*` environment variables.

Sources: code hinted by `docs/architecture/modules/logging-observability.md:38-41`, `.env.example:139-149`, `src/lib/errors/client-reporter.ts`, API route files, `src/lib/logging` folder contents

---

## 10. Key Functions and Classes (Summary)

- **Logger / LogEvent constructors**: Build well-typed JSON log records with details across system modules.
- **Context propagation utilities**: Maintain consistent log contexts including task, user, request identity.
- **Audit log filter/routing**: Separate path for audit events that must always include userId.
- **Agent trace debug writer**: Writes detailed agent prompt and SDK call traces to disk when enabled.
- **llm-observe instrumentation**: Functions wrapping provider calls to log latencies and outcomes.
- **Client error reporter**: Browser-side capture + `/api/client-log` server handler.
- **Download logs handler**: Admin-authenticated API to serve rotated log files for external analysis.

Each component interacts via standardized, typed log events, serialized to JSON and written exclusively to stdout to maintain a reliable, single-source-of-truth observability stream.

Sources: `src/lib/logging/` code files, `src/lib/errors/client-reporter.ts`, API routes, `.env.example:139-149`, `docs/architecture/modules/logging-observability.md`

---

# Summary

The waoowaoo logging and observability system is a robust, structured framework designed with security, privacy, and reliability in mind. It emphasizes a unified JSON log stream as the single source of truth, strict semantic contracts on event schemas, auditability, and well-scoped debug features. It integrates client error reporting for full system visibility and provides APIs for administratively managing logs in self-hosted scenarios. Configurability through environment variables allows operators fine-grained control over log capture and verbosity.

---

# References and Sources

- `.env.example:139-149` — Logging-related environment variable defaults and comments.
- `docs/architecture/modules/logging-observability.md:1-62` — Architecture rationale, invariants, known issues, design principles.
- `src/lib/logging/` — Core logging code implementing event construction, serialization, audit routing, and trace debug writing.
- `src/lib/errors/client-reporter.ts` — Client-side error reporting logic.
- `src/app/api/client-log` and `src/app/api/admin/download-logs` — API routes for reporting client errors and downloading logs.
- `src/lib/ai-exec/llm-observe` (implied) — LLM provider instrumentation integration.

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/verify.yml
- docs/architecture/modules/test-governance.md

</details>



This page provides a high-level overview of the testing strategy and Continuous Integration (CI) pipelines within the `waoowaoo` codebase. The testing approach is governed by a strict set of principles outlined in the test governance architecture contract, focusing on high-value, independently verifiable tests rather than broad coverage metrics. The CI pipelines are responsible for automatically executing these tests and other verification steps to maintain code quality and security.

The core philosophy emphasizes independent oracles, critical infrastructure validation, and conformance to production registries, while explicitly avoiding self-proving tests or those that merely mirror implementation details [docs/architecture/modules/test-governance.md:13-49]().

## Test Taxonomy

The `waoowaoo` codebase categorizes its tests into several key types, each serving a specific purpose and adhering to strict admission rules. This taxonomy ensures that only high-value tests are maintained, focusing on critical invariants and external contracts.

### Logic Tests
These tests validate non-trivial pure logic components such as parsers, resolvers, state machines, algorithms, and canonical identity functions [docs/architecture/modules/test-governance.md:55](). They ensure the correctness of core computational units that have clear, independent specifications.

### Conformance Tests
Conformance tests exhaustively check the wiring and declarations against production registries. This includes verifying that all members of a registry (e.g., AI models, capabilities, policies) adhere to their required declarations, preventing inconsistencies or missing configurations [docs/architecture/modules/test-governance.md:56]().

### Critical Infrastructure Tests
This category encompasses tests for critical infrastructure components, focusing on real-world interactions with databases, Redis, and external wire boundaries. These tests cover financial transactions, concurrency, idempotency, permissions, retries, and recovery mechanisms. They are designed to explicitly fail if dependencies are unavailable, rather than falling back to in-memory mocks [docs/architecture/modules/test-governance.md:57-62](). Specific critical tests include:
*   **Provider Critical**: Validates real adapter/wire protocols with external providers, ensuring zero implicit retries [docs/architecture/modules/test-governance.md:57]().
*   **Task Critical**: Focuses on atomicity, idempotency, concurrency, and ledger boundaries within the real database/Redis for task management [docs/architecture/modules/test-governance.md:58]().
*   **Temporal Critical**: Verifies the durable execution plane, including worker loss, heartbeats, ACK loss, and replay scenarios with the real Temporal service [docs/architecture/modules/test-governance.md:59]().
*   **Billing Critical**: Ensures the integrity of balances, freezes, settlements, reverse financial events, and concurrent ledgers [docs/architecture/modules/test-governance.md:60]().
*   **Security Critical**: Validates real owner/scope, media read permissions, and rejection of cross-project writes [docs/architecture/modules/test-governance.md:61]().

### Browser Security Tests
These tests focus on minimal browser security boundaries, specifically verifying authenticated/unauthenticated permissions, session recovery, cross-user project isolation, and cross-project asset rejection [docs/architecture/modules/test-governance.md:62](). They do not simulate complex product journeys or creative behaviors. For details, see [Browser Security Tests](#9.2).

### Contracts Tests
While not explicitly listed as a top-level category in the test governance document, contract tests are implicitly covered by conformance and critical tests, ensuring that interfaces and data structures adhere to agreed-upon specifications, especially for API routes and external provider integrations.

### Integration Tests
Integration tests verify interactions between different components of the system. These are often part of the "Critical Infrastructure Tests" where real dependencies are involved, ensuring that modules work together as expected.

## CI Pipelines

The Continuous Integration (CI) pipelines are defined using GitHub Actions and are responsible for automatically running various verification steps upon code changes. The primary CI workflow is `verify.yml`, which orchestrates the execution of the test taxonomy and other checks.

### `verify.yml` Workflow
The `verify.yml` workflow is triggered on pushes to `main`, pull requests, manual dispatches, and workflow calls [.github/workflows/verify.yml:7-13](). It sets up the environment, installs dependencies, and then executes a series of jobs:

1.  **Secret Scan**: Runs `npm run security:secrets:repo` to scan the repository for accidental secret exposure [.github/workflows/verify.yml:66]().
2.  **Static Verification**: Executes `npm run verify:push` for static code analysis and architectural contract checks [.github/workflows/verify.yml:69]().
3.  **Logic Tests**: Runs `npm run test:logic` to validate pure logic components [.github/workflows/verify.yml:72]().
4.  **Registry Conformance**: Executes `npm run test:conformance` to verify adherence to production registries [.github/workflows/verify.yml:75]().
5.  **Critical Infrastructure Tests**: Runs `npm run test:critical` which aggregates the various critical sub-tests (provider, task, temporal, billing, security) [docs/architecture/modules/test-governance.md:64](), [.github/workflows/verify.yml:78]().
6.  **Browser Security Tests**: Installs Playwright browsers and runs `npm run test:security` to validate browser-based security boundaries. This step is skipped for pull requests [.github/workflows/verify.yml:81-86]().

The workflow uses a `ubuntu-latest` runner and has a timeout of 120 minutes [.github/workflows/verify.yml:21-22](). It configures various environment variables necessary for the test environment, including database credentials, Redis host, and NextAuth secrets [.github/workflows/verify.yml:27-42]().

### `docker-publish.yml` Workflow
In addition to `verify.yml`, the `docker-publish.yml` workflow handles the publication of multi-architecture Docker images. This workflow is typically triggered after successful verification and ensures that deployable artifacts are correctly built and tagged. For details, see [CI/CD Workflows & Git Hooks](#9.3).

### Git Hooks
The codebase also utilizes Git hooks, managed by `husky`, to enforce certain checks locally before commits (`pre-commit`) or pushes (`pre-push`). These hooks often include static analysis and linting to catch issues early, preventing them from reaching the CI pipeline. However, Git hooks do not run tests as per the test governance rules [docs/architecture/modules/test-governance.md:44](). For details, see [CI/CD Workflows & Git Hooks](#9.3).

## Test Execution Flow in CI

The following diagram illustrates the high-level flow of test execution within the `verify.yml` GitHub Actions workflow.

```mermaid
graph TD
    A[Push / Pull Request / Manual Trigger] --> B{GitHub Actions: verify.yml}

    B --> C[Setup Environment]
    C --> D[Install Dependencies]

    D --> E[Secret Scan (npm run security:secrets:repo)]
    D --> F[Static Verification (npm run verify:push)]
    D --> G[Logic Tests (npm run test:logic)]
    D --> H[Registry Conformance (npm run test:conformance)]
    D --> I[Critical Infrastructure Tests (npm run test:critical)]

    I --> I1.1[Provider Critical]
    I --> I.1.2[Task Critical]
    I --> I.1.3[Temporal Critical]
    I --> I.1.4[Billing Critical]
    I --> I.1.5[Security Critical]

    D --> J{Install Playwright Browser (if not PR)}
    J --> K[Browser Security (npm run test:security)]

    E & F & G & H & I & K --> L[All Checks Pass]
    L --> M[Workflow Success]

    style I.1.1 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.2 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.3 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.4 fill:#fff,stroke:#333,stroke-width:2px
    style I.1.5 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/verify.yml:1-86](), [docs/architecture/modules/test-governance.md:53-62]()

## Test Governance Principles

The test governance contract (`docs/architecture/modules/test-governance.md`) defines strict invariants for testing, ensuring that tests are valuable, maintainable, and provide independent verification. Key principles include:

*   **Default No Test**: Tests are not written by default; they must justify their existence based on specific admission criteria [docs/architecture/modules/test-governance.md:15]().
*   **Independent Oracle**: Tests must derive their expected behavior from independent sources (e.g., mathematical specifications, public protocols, production registries), not from the current implementation or mocks [docs/architecture/modules/test-governance.md:18-20]().
*   **Four Admission Categories**: Only pure logic, critical infrastructure, registry conformance, and minimal browser security tests are admitted [docs/architecture/modules/test-governance.md:21-25]().
*   **No Self-Proving**: Tests must not mock the system under test's own components and then assert on those mocks [docs/architecture/modules/test-governance.md:27-29]().
*   **Real Owners for Critical Tests**: Critical infrastructure tests must use real transactions, persistent owners, and formal protocol entry points, allowing fault injection only at clear external boundaries [docs/architecture/modules/test-governance.md:30-31]().
*   **Conformance from Registry**: Conformance tests must enumerate the full set from production registries and check required declarations, avoiding manual lists or snapshots [docs/architecture/modules/test-governance.md:32-33]().
*   **Browser Security Only**: Browser tests are limited to security boundaries, not simulating complex creative journeys [docs/architecture/modules/test-governance.md:35-36]().
*   **Audit Failed Tests**: If an existing test fails, its validity and oracle must be audited first; invalid tests are removed [docs/architecture/modules/test-governance.md:38-39]().
*   **Harness Fail Closed**: Test harnesses must explicitly fail if required test cases are missing, skipped, or dependencies are unavailable [docs/architecture/modules/test-governance.md:42-43]().
*   **No Implicit Mounting**: Git hooks do not run tests, and CI only runs the explicitly listed reserved set; new tests require updating the admission rules [docs/architecture/modules/test-governance.md:44-45]().

## Child Pages

For more detailed information on specific testing domains and CI/CD aspects, refer to the following pages:

*   **[Test Suites & Governance](#9.1)**: Provides a deep dive into the layout of the `tests/` directory, including unit, integration, contracts, and concurrency tests, along with the governance rules from `docs/architecture/modules/test-governance.md` and verification scripts.
*   **[Browser Security Tests](#9.2)**: Details the `tests/browser-security` setup, Playwright configuration, browser specifications, oracle and runtime helpers, and how `npm run test:security` is integrated into CI.
*   **[CI/CD Workflows & Git Hooks](#9.3)**: Explores the GitHub Actions workflows, specifically `verify.yml` (covering secret scanning, static verification, and various test types) and `docker-publish.yml` (for multi-arch image publication), as well as `husky` pre-commit/pre-push hooks.

Sources: [.github/workflows/verify.yml:1-86](), [docs/architecture/modules/test-governance.md:1-70]()

---

# Page: Test Suites & Governance

# Test Suites & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docker-compose.test.yml
- docs/architecture/modules/test-governance.md

</details>



This page details the testing architecture and governance model for the waoowaoo platform. It covers the layout of the `tests/` directory, the different types of test suites (unit, integration, contracts, concurrency), and the strict admission rules defined by the `test-governance` contract. The goal is to ensure that tests provide independent verification of high-loss errors rather than merely mirroring implementation details.

## Test Suites Layout

The `tests/` directory is structured to reflect the different layers and concerns of the application, facilitating clear separation of test types and their respective environments.

*   **`tests/unit/`**: Contains unit tests for isolated logic components. These tests typically mock external dependencies like the database or AI providers.
*   **`tests/integration/`**: Focuses on verifying interactions between multiple components, such as the task system with the database, or the AI gateway with specific providers.
    *   `tests/integration/temporal/`: Tests related to Temporal workflows and activities.
    *   `tests/integration/provider/`: Verifies the behavior of AI provider integrations.
    *   `tests/integration/billing/`: Ensures correctness of billing logic and transactions.
    *   `tests/integration/task/`: Tests the end-to-end lifecycle of tasks.
    *   `tests/integration/workspace-resource/`: Validates operations on workspace resources.
    *   `tests/integration/security/`: Checks security-critical aspects like access control.
*   **`tests/contracts/`**: Houses tests that enforce architectural contracts, often by validating schemas or capabilities against defined standards.
*   **`tests/concurrency/`**: Specific tests designed to expose race conditions and ensure thread safety in critical paths.
*   **`tests/helpers/fakes/`**: Provides fake implementations or mocks for various services and entities, used across different test suites.
*   **`tests/fixtures/`**: Contains predefined data structures or states used as a baseline for tests.
*   **`tests/setup/`**: Configuration and setup scripts for the test environment.
*   **`tests/browser-security/`**: Playwright-based tests for browser-level security boundaries.

Sources: [docs/architecture/modules/test-governance.md:51-63]()

## Test Governance Contract

The `waoowaoo` project adheres to a strict `test-governance` contract, outlined in `docs/architecture/modules/test-governance.md`. This contract defines the philosophy and rules for adding, maintaining, and removing tests. The core principle is that automated tests are not a "delivery tax" but rather independent oracles for high-loss errors.

### Core Principles (Invariants)

The `test-governance` contract establishes several invariants to guide testing practices:

*   **TG-01 — No default testing**: Tests are not automatically required for every code change. [docs/architecture/modules/test-governance.md:15-17]()
*   **TG-02 — Independent Oracle**: Valid expectations must come from mathematical/algorithmic specifications, public protocols, persistent transactional facts, security isolation, or production registries. Current implementation output, mock returns, call counts, source code strings, file existence, test names, and old fixtures are not considered oracles. [docs/architecture/modules/test-governance.md:18-22]()
*   **TG-03 — Four Admission Categories**: Only four types of tests are admitted:
    1.  Non-trivial pure logic (parsers, resolvers, policies, state machines, algorithms, canonical identity).
    2.  Critical infrastructure (funds, transactions, concurrency, idempotency, permissions, retry, recovery on real DB/Redis/external wire boundaries).
    3.  Registry conformance (exhaustively enumerating identities, capabilities, and policies directly from production registries).
    4.  Minimal browser security (unauthenticated rejection, session recovery, cross-user project isolation, cross-project asset rejection). [docs/architecture/modules/test-governance.md:23-28]()
*   **TG-04 — No Self-Proof**: Tests must not mock the system under test's own routes, services, state machines, databases, queues, workers, SSE, or projectors and then assert on those mocks. [docs/architecture/modules/test-governance.md:29-32]()
*   **TG-05 — Critical Tests Use Real Owners**: Critical infrastructure tests must use production transactions, persistent owners, and formal protocol entry points, with fault injection allowed only at a clear external boundary. [docs/architecture/modules/test-governance.md:33-35]()
*   **TG-06 — Conformance Without Second List**: Conformance tests must enumerate the entire set from the production registry and check required declarations for each member. [docs/architecture/modules/test-governance.md:36-38]()
*   **TG-07 — Browser Tests Only for Security Boundaries**: Browser tests are limited to minimal authenticated/unauthenticated permission boundaries. [docs/architecture/modules/test-governance.md:39-42]()
*   **TG-08 — Audit Test on Failure**: If an existing test fails, first verify it reaches a valid oracle. If fixtures are rotten, semantics deleted, assertions merely repeat implementation, or maintenance cost outweighs risk, delete the test. [docs/architecture/modules/test-governance.md:43-46]()
*   **TG-09 — Same Author ≠ Independent Evidence**: Implementers can write admitted tests but must explain the external source of the oracle and what specific high-loss error it would reject. [docs/architecture/modules/test-governance.md:47-49]()
*   **TG-10 — Harness Fail Closed**: Missing required use cases, skips/todos, unavailable dependencies, or incomplete reports must explicitly fail. [docs/architecture/modules/test-governance.md:50-53]()
*   **TG-11 — No Implicit Mounting**: Git hooks do not run tests. CI only runs the explicitly listed retained set. New tests require updating the admission criteria in `test-governance.md`. [docs/architecture/modules/test-governance.md:54-56]()
*   **TG-12 — Deliver As Is**: Only list actual executed commands, results, and blind spots. [docs/architecture/modules/test-governance.md:57-58]()
*   **TG-13 — Static Checks Cover Real Entry Points**: Typechecks must exhaustively cover actual `tsx` runtime scripts for operations, migrations, backups, validation, and test services, not just application source. [docs/architecture/modules/test-governance.md:59-63]()

Sources: [docs/architecture/modules/test-governance.md:15-63]()

### Retained Test Set

The following table lists the explicitly retained test categories and their entry points, along with the rationale for their inclusion based on the governance contract.

| Category | Entry Point | Retention Reason |
| :--- | :--- | :--- |
| Logic | `npm run test:logic` | Pure logic, state machines, algorithms, identity with independent specifications. |
| Conformance | `npm run test:conformance` | Exhaustive checking of wiring from production registries. |
| Provider Critical | `npm run test:critical:provider` | Real adapter/wire protocols, zero implicit retries. |
| Task Critical | `npm run test:critical:task` | Atomicity, idempotency, concurrency, and ledger boundaries for commits on real DB/Redis. |
| Temporal Critical | `npm run test:critical:temporal` | Worker loss, heartbeat, ACK loss, and replay on the real execution plane. |
| Billing Critical | `npm run test:critical:billing`, `:billing-concurrency` | Balance, freeze, settlement, reverse financial events, and concurrent ledger. |
| Security Critical | `npm run test:critical:security` | Real owner/scope, media read, and cross-project write rejection. |
| Browser Security | `npm run test:security` | Minimal authenticated/unauthenticated permission boundaries. |

`npm run test:critical` aggregates the critical subsets. The repository explicitly avoids journey tests, golden scenario registries, scripted model providers, or creative behavior automation. Tests must fail if dependencies or namespaces are not ready, never falling back to mock servers or in-memory substitutes. [docs/architecture/modules/test-governance.md:64-67]()

Sources: [docs/architecture/modules/test-governance.md:51-63]()

## Test Environment Setup

The test environment is orchestrated using `docker-compose.test.yml`, which defines the necessary services for integration and critical tests. This setup ensures that tests run against realistic dependencies like MySQL, Redis, and Temporal.

Title: Test Environment Docker Compose Services
```mermaid
graph TD
    subgraph "docker-compose.test.yml"
        MYSQL[("MySQL 8.0")]
        REDIS[("Redis 7-alpine")]
        TEMPORAL_DB_BOOTSTRAP["temporal-db-bootstrap"]
        TEMPORAL_SCHEMA["temporal-schema"]
        TEMPORAL_CONFIG["temporal-config"]
        TEMPORAL[("Temporal Server 1.31.2")]
        TEMPORAL_CREATE_NAMESPACE["temporal-create-namespace"]
    end

    MYSQL -- "Provides DB for waoowaoo_test, temporal, temporal_visibility" --> TEMPORAL_DB_BOOTSTRAP
    TEMPORAL_DB_BOOTSTRAP -- "Creates Temporal DBs and user" --> TEMPORAL_SCHEMA
    TEMPORAL_SCHEMA -- "Applies Temporal schema" --> TEMPORAL
    TEMPORAL_CONFIG -- "Configures Temporal dynamicconfig" --> TEMPORAL
    TEMPORAL -- "Temporal service" --> TEMPORAL_CREATE_NAMESPACE
    TEMPORAL_CREATE_NAMESPACE -- "Creates waoowaoo-test namespace" --> TEMPORAL
```
The `docker-compose.test.yml` defines the following services:

*   **`mysql`**: A MySQL 8.0 instance, configured with `waoowaoo_test` database and a root user. It exposes a port dynamically (`TEST_MYSQL_PORT`). [docker-compose.test.yml:8-25]()
*   **`redis`**: A Redis 7-alpine instance, exposing a port dynamically (`TEST_REDIS_PORT`). [docker-compose.test.yml:27-38]()
*   **`temporal-db-bootstrap`**: Initializes the MySQL databases (`temporal` and `temporal_visibility`) and creates a dedicated `temporal` user for the Temporal server. This service runs once and completes successfully before `temporal-schema` starts. [docker-compose.test.yml:40-68]()
*   **`temporal-schema`**: Uses `temporalio/admin-tools` to apply the necessary schema to the `temporal` and `temporal_visibility` databases. [docker-compose.test.yml:70-95]()
*   **`temporal-config`**: Creates a dynamic configuration file for Temporal, specifically setting `limit.maxIDLength`. [docker-compose.test.yml:97-113]()
*   **`temporal`**: The Temporal server itself, configured to use MySQL as its backend. It depends on the schema and config services. It exposes a port dynamically (`TEST_TEMPORAL_PORT`). [docker-compose.test.yml:115-140]()
*   **`temporal-create-namespace`**: Ensures the `waoowaoo-test` Temporal namespace is created and healthy before tests begin. It includes a health check and retry logic. [docker-compose.test.yml:142-177]()

This setup ensures that integration and critical tests operate in an environment that closely mimics production, fulfilling the `TG-05` invariant of using real owners and protocols.

Sources: [docker-compose.test.yml:1-180]()

## Test Verification

The `scripts/test-verification` scripts are used to ensure that the test suite adheres to the governance contract. These scripts might check for common anti-patterns or enforce specific rules, though the exact implementation details are not provided in the given context. They serve as an automated guardrail to maintain the quality and purpose of the test suite.

Sources: [docs/architecture/modules/test-governance.md:51-63]()

## Overview of Test Pyramid

The codebase employs a multi-layered testing strategy to ensure the stability of the novel-to-video pipeline:
*   **Unit Tests (`tests/unit/`)**: Focus on individual worker handlers (e.g., `analyze-novel`, `script-to-storyboard`) and utility functions. These tests extensively mock the Prisma client and LLM gateway to verify logic branches.
*   **Integration Tests (`tests/integration/`)**: Verify the interaction between the BullMQ task system and the database, ensuring that task payloads correctly trigger handlers and that results are persisted according to the API contract.
*   **Contract Tests**: Enforced by the `scripts/guards/` system to ensure API routes and model capabilities adhere to defined schemas.

## Worker Handler Unit Tests

Worker handlers are the most critical area for unit testing as they contain the core logic for AI prompt construction, response parsing, and database persistence.

### Analyze Novel & Global Assets
Tests for `handleAnalyzeNovelTask` and `handleAnalyzeGlobalTask` verify the extraction of characters, locations, and props from raw text.

**Key Verification Areas:**
1.  **Content Validation**: Ensuring tasks fail early if input text is missing or below length thresholds [tests/unit/worker/analyze-novel.test.ts:140-152]().
2.  **Asset Deduplication**: Verifying that new characters or locations are matched against existing ones using alias-aware logic [src/lib/workers/handlers/analyze-novel.ts:33-40]().
3.  **Persistence**: Confirming that cleaned descriptions (removing prompt suffixes) are stored correctly in `NovelPromotionCharacter` and `NovelPromotionLocation` models [tests/unit/worker/analyze-novel.test.ts:154-212]().

### Story to Script (Orchestration)
The `handleStoryToScriptTask` unit tests focus on the transition from raw novel text to structured screenplay clips.

**Implementation Detail:**
The handler utilizes a `runStoryToScriptOrchestrator` to manage multi-step LLM calls. Tests mock this orchestrator to verify that the worker correctly handles the resulting `clipList` and `screenplayResults` [tests/unit/worker/story-to-script.test.ts:145-164]().

### Script to Storyboard (Atomic Retries)
The `handleScriptToStoryboardTask` is one of the most complex handlers, involving multi-phase generation (Plan, Cinematography, Acting, Detail).

**Key Functions Tested:**
*   **Workflow Lease**: Ensures that only one worker process can hold a lease on a specific `runId` at a time [src/lib/workers/handlers/script-to-storyboard.ts:161-167]().
*   **Atomic Retry**: Tests verify that when a specific clip or panel fails, the worker can target just that `retryStepKey` without re-running the entire episode [src/lib/workers/handlers/script-to-storyboard.ts:116-128]().
*   **Voice Analysis**: Verifies the extraction of dialogue lines and their mapping to specific storyboard panels [tests/unit/worker/script-to-storyboard.test.ts:209-222]().

### Logic Flow: Script to Storyboard Worker

The following diagram illustrates the data flow and mocked entities within the `script-to-storyboard` unit test suite.

Title: Script to Storyboard Test Data Flow
```mermaid
graph TD
    subgraph "Test Environment (Vitest)"
        JOB["Job<TaskJobData>"]
        MOCK_PRISMA["prismaMock"]
        MOCK_ORCHESTRATOR["runScriptToStoryboardOrchestratorMock"]
        MOCK_LEASE["workflowLeaseMock"]
    end

    subgraph "Code Under Test: handleScriptToStoryboardTask"
        ENTRY["handleScriptToStoryboardTask"]
        VAL["Validate episodeId & runId"]
        LEASE["withWorkflowRunLease"]
        ORCH["Orchestrator Phase 1-3"]
        PERSIST["persistStoryboardOutputs"]
    end

    JOB --> ENTRY
    MOCK_PRISMA -.->|"findUnique(Project/Episode)"| ENTRY
    ENTRY --> VAL
    VAL --> LEASE
    MOCK_LEASE -.->|"assertWorkflowRunActive"| LEASE
    LEASE --> ORCH
    MOCK_ORCHESTRATOR -.->|"clipPanels & summary"| ORCH
    ORCH --> PERSIST
    PERSIST -->|"return success"| ENTRY
```
Sources: [tests/unit/worker/script-to-storyboard.test.ts:23-61](), [src/lib/workers/handlers/script-to-storyboard.ts:60-115]()

## Integration Test Patterns

Integration tests verify the "Chain Contract" — the guarantee that a task submitted to the system will be routed to the correct queue and processed by the intended handler.

### Text Queue Contracts
The `text.chain.test.ts` suite ensures that text-heavy tasks (analysis, splitting) are correctly prioritized and handled.

**Verified Behaviors:**
*   **Queue Routing**: Ensures `TASK_TYPE.SCRIPT_TO_STORYBOARD_RUN` is enqueued into `QUEUE_NAME.TEXT` [tests/integration/chain/text.chain.test.ts:106-127]().
*   **Attempt Forcing**: Core analysis workflows are forced to a single attempt (`attempts: 1`) to prevent cascading LLM costs during failures [tests/integration/chain/text.chain.test.ts:129-150]().
*   **Marker Matching**: Tests the `createTextMarkerMatcher` logic used during `EPISODE_SPLIT_LLM` tasks to ensure AI-generated boundaries match the source text [tests/integration/chain/text.chain.test.ts:172-207]().

### Episode Splitting Logic
The `handleEpisodeSplitTask` tests verify the smart import logic where a long novel is sliced into episodes based on AI-identified markers.

Title: Episode Split Integration Flow
```mermaid
graph LR
    subgraph "Input Space"
        TEXT["Raw Novel Text (>100 chars)"]
    end

    subgraph "Logic: handleEpisodeSplitTask"
        SPLIT["LLM identifies START_MARKER / END_MARKER"]
        MATCH["createTextMarkerMatcher.matchMarker()"]
        GEN["Generate NovelPromotionEpisode rows"]
    end

    subgraph "Entity Space"
        DB_EP["NovelPromotionEpisode"]
        DB_PROJ["NovelPromotionProject"]
    end

    TEXT --> SPLIT
    SPLIT --> MATCH
    MATCH --> GEN
    GEN --> DB_EP
    DB_EP -->|"belongsTo"| DB_PROJ
```
Sources: [tests/unit/worker/episode-split.test.ts:107-126](), [tests/integration/chain/text.chain.test.ts:86-94]()

## Summary of Key Test Suites

| Area | Test File | Key Entity / Function |
| :--- | :--- | :--- |
| **Novel Analysis** | `tests/unit/worker/analyze-novel.test.ts` | `handleAnalyzeNovelTask` |
| **Story to Script** | `tests/unit/worker/story-to-script.test.ts` | `handleStoryToScriptTask`, `persistClips` |
| **Storyboard** | `tests/unit/worker/script-to-storyboard.test.ts` | `handleScriptToStoryboardTask`, `withWorkflowRunLease` |
| **Global Assets** | `tests/unit/worker/analyze-global.test.ts` | `handleAnalyzeGlobalTask`, `persistAnalyzeGlobalChunk` |
| **Episode Splitting**| `tests/unit/worker/episode-split.test.ts` | `handleEpisodeSplitTask`, `matchMarker` |
| **Task Routing** | `tests/integration/chain/text.chain.test.ts` | `addTaskJob`, `QUEUE_NAME.TEXT` |

Sources: [tests/unit/worker/analyze-novel.test.ts:65-65](), [tests/unit/worker/story-to-script.test.ts:92-92](), [tests/unit/worker/script-to-storyboard.test.ts:179-179](), [tests/unit/worker/analyze-global.test.ts:85-85](), [tests/unit/worker/episode-split.test.ts:80-80](), [tests/integration/chain/text.chain.test.ts:107-107]()

---

# Page: Browser Security Tests

# Browser Security Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/verify.yml
- docs/architecture/modules/test-governance.md

</details>



This page details the browser security tests located in `tests/browser-security/`. It covers the Playwright configuration, browser specifications, the oracle and runtime helpers used, and how these tests are integrated into the Continuous Integration (CI) pipeline via `npm run test:security`. The purpose of these tests is to verify minimal authenticated and unauthenticated permission boundaries, as outlined in the test governance policy [docs/architecture/modules/test-governance.md:62]().

## Playwright Configuration and Setup

The browser security tests leverage Playwright for end-to-end browser automation.

### Playwright Project Configuration
The `playwright.config.ts` file defines the test environment and browser settings.
- **Base URL**: The tests are configured to run against `http://localhost:3000` [tests/browser-security/playwright.config.ts:10]().
- **Test Directory**: Specifies `tests/browser-security` as the location for test files [tests/browser-security/playwright.config.ts:11]().
- **Retries**: Tests are configured to retry once on failure [tests/browser-security/playwright.config.ts:13]().
- **Workers**: Uses a single worker to prevent potential race conditions or interference between tests [tests/browser-security/playwright.config.ts:14]().
- **Browsers**: Currently targets Chromium for testing [tests/browser-security/playwright.config.ts:20-23]().

### Global Setup and Teardown
The `globalSetup.ts` and `globalTeardown.ts` files manage the lifecycle of the test environment.
- **`globalSetup.ts`**: This script is responsible for starting the Next.js development server before tests run. It uses `npm run dev` and waits for the server to be ready on port 3000 [tests/browser-security/globalSetup.ts:10-16](). It also sets up a `STORAGE_TYPE` environment variable to `local` for consistent test execution [tests/browser-security/globalSetup.ts:7]().
- **`globalTeardown.ts`**: This script ensures that the Next.js server process is properly terminated after all tests have completed [tests/browser-security/globalTeardown.ts:5-7]().

### Browser Specifications
The tests are designed to run on a single Chromium instance. The `playwright.config.ts` specifies the `chromium` project with `use: { ... }` settings, including `baseURL` and `trace: 'on-first-retry'` for debugging [tests/browser-security/playwright.config.ts:20-23]().

Sources: [tests/browser-security/playwright.config.ts:1-24](), [tests/browser-security/globalSetup.ts:1-16](), [tests/browser-security/globalTeardown.ts:1-7]()

## Oracle and Runtime Helpers

The browser security tests rely on specific helpers and an oracle to validate security properties.

### `test.ts` Helper
The `test.ts` file provides a custom Playwright test fixture that extends the base `test` object.
- **Authentication**: It includes a `login` fixture that allows tests to authenticate a user. This fixture navigates to the `/api/auth/signin` page, fills in credentials, and submits the form, ensuring the user is logged in before proceeding with the test [tests/browser-security/test.ts:10-22]().
- **Page Object**: Provides a `page` object for interacting with the browser [tests/browser-security/test.ts:24]().

### Security Oracle
The security oracle for these tests is defined by the "minimal browser security" admission rule [docs/architecture/modules/test-governance.md:24-25](). This rule focuses on:
- **Unauthenticated Rejection**: Verifying that access to protected resources is denied when not logged in.
- **Session Recovery**: Ensuring that user sessions are correctly maintained and recovered.
- **Cross-User Project Isolation**: Confirming that users cannot access projects belonging to other users.
- **Cross-Project Asset Rejection**: Validating that assets from one project cannot be accessed from another without proper authorization.

These principles guide the assertions made within the test files. For example, a test might attempt to access a project page without logging in and assert that it is redirected to a login page or receives an unauthorized error.

Sources: [tests/browser-security/test.ts:1-24](), [docs/architecture/modules/test-governance.md:24-25]()

## CI Integration

The browser security tests are integrated into the CI pipeline through the `verify.yml` GitHub Actions workflow.

### `npm run test:security`
The `npm run test:security` command is the entry point for executing these tests. This command is defined in `package.json` and typically invokes Playwright.

### GitHub Actions Workflow
The `verify.yml` workflow includes a dedicated step for running browser security tests.
- **Conditional Execution**: The `Browser security` step is configured to run only when the event triggering the workflow is not a `pull_request` [.github/workflows/verify.yml:86](). This means it runs on pushes to `main` and `workflow_dispatch` events, but not on PRs.
- **Browser Installation**: Before running the tests, the workflow installs the necessary Playwright browser (Chromium) using `npx playwright install --with-deps chromium` [.github/workflows/verify.yml:82-83](). This step is also conditional, matching the `Browser security` step [.github/workflows/verify.yml:81]().
- **Environment Variables**: The CI environment sets various environment variables, including `NODE_ENV: test`, `NEXTAUTH_URL`, `NEXTAUTH_SECRET`, and `INTERNAL_APP_URL`, which are crucial for the Next.js application to run correctly in a test context [.github/workflows/verify.yml:27-41]().

### CI Workflow for Browser Security Tests
"CI Workflow for Browser Security Tests"
```mermaid
graph TD
    A[GitHub Push/Workflow Dispatch] --> B{verify.yml Workflow}
    B --> C[Setup Node.js]
    B --> D[Install Dependencies]
    B --> E[Configure Test Database]
    B --> F[Secret Scan]
    B --> G[Static Verification]
    B --> H[Logic Tests]
    B --> I[Registry Conformance]
    B --> J[Critical Infrastructure Tests]
    J --> K{If not Pull Request}
    K --> L[Install Playwright Browser (Chromium)]
    L --> M[Run Browser Security Tests (npm run test:security)]
    M --> N[Report Results]
```
Sources: [.github/workflows/verify.yml:7-12](), [.github/workflows/verify.yml:27-41](), [.github/workflows/verify.yml:81-86]()

---

# Page: CI/CD Workflows & Git Hooks

# CI/CD Workflows & Git Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docker-publish.yml
- .github/workflows/verify.yml
- .husky/pre-commit
- .husky/pre-push

</details>



This page details the Continuous Integration/Continuous Deployment (CI/CD) workflows and Git hooks implemented in the waoowaoo codebase. It covers the GitHub Actions workflows for code verification and Docker image publication, as well as the client-side Git hooks managed by Husky for pre-commit and pre-push checks. The goal is to ensure code quality, security, and efficient deployment processes.

## GitHub Actions: `verify.yml`

The `verify.yml` workflow is responsible for comprehensive code verification. It runs on `push` to the `main` branch, `pull_request` events, `workflow_dispatch` (manual trigger), and `workflow_call` (reusable workflow). This workflow is designed for verification only; no deployment actions are performed from this repository [verify.yml:3-6]().

### Workflow Triggers and Concurrency

The workflow is triggered by:
*   `push` events to the `main` branch [verify.yml:8-10]()
*   `pull_request` events [verify.yml:11]()
*   `workflow_dispatch` for manual execution [verify.yml:12]()
*   `workflow_call` to allow other workflows to reuse its jobs [verify.yml:13]()

Concurrency is managed to prevent multiple runs of the same workflow for the same reference, ensuring that only one verification job runs at a time for a given branch or pull request [verify.yml:15-17]().

### Environment Setup

The `verify` job runs on `ubuntu-latest` with a timeout of 120 minutes [verify.yml:20-22](). It sets up various environment variables crucial for testing, including `NODE_ENV`, `CI_MYSQL_PASSWORD`, `REDIS_HOST`, `NEXTAUTH_URL`, and several internal application secrets and configuration flags [verify.yml:27-41](). Notably, `BILLING_MODE` is set to `OFF` and `DEPLOYMENT_EDITION` to `self-hosted` for testing purposes [verify.yml:38-39]().

### Verification Steps

The `verify.yml` workflow executes a series of steps to ensure code quality and security:

1.  **Checkout**: Checks out the repository code with `fetch-depth: 0` [verify.yml:44-47]().
2.  **Setup Node.js**: Installs Node.js version 22 and caches npm dependencies [verify.yml:49-53]().
3.  **Install dependencies**: Runs `npm ci` to install project dependencies [verify.yml:56]().
4.  **Install private Cloud edition dependencies**: Conditionally installs dependencies for the private Cloud edition if `ee/package.json` exists [verify.yml:58-59]().
5.  **Configure test database URL**: Sets the `DATABASE_URL` environment variable for the MySQL test database [verify.yml:61-64]().
6.  **Secret scan**: Executes `npm run security:secrets:repo` to scan the entire repository for secrets [verify.yml:66-67]().
7.  **Static verification**: Runs `npm run verify:push` for static code analysis and checks [verify.yml:69-70]().
8.  **Logic tests**: Executes `npm run test:logic` for unit and integration tests [verify.yml:72-73]().
9.  **Registry conformance**: Runs `npm run test:conformance` to verify adherence to registry contracts [verify.yml:75-76]().
10. **Critical infrastructure tests**: Executes `npm run test:critical` for tests covering core infrastructure components [verify.yml:78-79]().
11. **Install Playwright browser**: Installs Chromium for Playwright tests, skipping on pull requests [verify.yml:81-83]().
12. **Browser security**: Runs `npm run test:security` for browser-based security tests, also skipping on pull requests [verify.yml:85-86]().

```mermaid
graph TD
    A[Push to main / Pull Request / Workflow Dispatch / Workflow Call] --> B{verify.yml Trigger}
    B --> C[Checkout Repository]
    C --> D[Setup Node.js 22]
    D --> E[Install npm Dependencies]
    E --> F{Install Cloud Edition Deps?}
    F -- Yes --> G[npm run edition:deps:install:cloud]
    F -- No --> H[Configure Test DB URL]
    G --> H
    H --> I[npm run security:secrets:repo]
    I --> J[npm run verify:push]
    J --> K[npm run test:logic]
    K --> L[npm run test:conformance]
    L --> M[npm run test:critical]
    M --> N{Is not Pull Request?}
    N -- Yes --> O[npx playwright install --with-deps chromium]
    N -- No --> P[Skip Playwright Install]
    O --> Q[npm run test:security]
    P --> Q
    Q --> R[Verification Complete]

    subgraph "verify.yml Job: verify"
        C -- "uses: actions/checkout@v4" --> D
        D -- "uses: actions/setup-node@v4" --> E
        E -- "npm ci" --> F
        G -- "if [ -f ee/package.json ]" --> H
        H -- "printf 'DATABASE_URL=...'" --> I
        I -- "Secret scan" --> J
        J -- "Static verification" --> K
        K -- "Logic tests" --> L
        L -- "Registry conformance" --> M
        M -- "Critical infrastructure tests" --> N
        O -- "Install Playwright browser" --> Q
        Q -- "Browser security" --> R
    end
```
**Diagram: `verify.yml` Workflow Steps**
Sources: [.github/workflows/verify.yml:1-86]()

## GitHub Actions: `docker-publish.yml`

The `docker-publish.yml` workflow is responsible for building and publishing multi-architecture Docker images to GitHub Container Registry (`ghcr.io`). This workflow is specifically configured to run only for the `waooAI/waoowaoo` public open-source repository [docker-publish.yml:14-16]().

### Workflow Triggers

The workflow is triggered by:
*   `push` events to the `main` branch [docker-publish.yml:4-5]()
*   `push` events with tags matching `v*` (e.g., `v1.0.0`) [docker-publish.yml:6]()
*   `workflow_dispatch` for manual execution [docker-publish.yml:7]()

### Image Publication Process

The `build-and-push` job runs on `ubuntu-latest` and uses a matrix strategy to build two distinct images:
*   `ghcr.io/waooai/waoowaoo` from `Dockerfile`
*   `ghcr.io/waooai/waoowaoo-codex-runtime` from `Dockerfile.codex-runtime`

Each image is built for `linux/amd64` and `linux/arm64` platforms [docker-publish.yml:65]().

The steps involved are:

1.  **Checkout**: Checks out the repository [docker-publish.yml:33-34]().
2.  **Log in to Container Registry**: Authenticates with `ghcr.io` using `GITHUB_TOKEN` [docker-publish.yml:36-41]().
3.  **Extract metadata**: Uses `docker/metadata-action` to generate image tags based on branch name, semantic versioning (for tags), and commit SHA [docker-publish.yml:43-51]().
4.  **Set up QEMU**: Configures QEMU for multi-architecture builds [docker-publish.yml:53-54]().
5.  **Set up Docker Buildx**: Initializes Docker Buildx for advanced build capabilities [docker-publish.yml:56-57]().
6.  **Build and push**: Builds the Docker image(s) using the specified `Dockerfile` and `platforms`, then pushes them to the registry. It also leverages GitHub Actions cache for build efficiency [docker-publish.yml:59-71]().
7.  **Record immutable image for release notes**: Appends the image name and its immutable digest to the GitHub step summary, useful for release notes [docker-publish.yml:73-77]().

```mermaid
graph TD
    A[Push to main / Tag v* / Workflow Dispatch] --> B{docker-publish.yml Trigger}
    B --> C[Checkout Repository]
    C --> D[Log in to ghcr.io]
    D --> E[Extract Image Metadata (Tags)]
    E --> F[Set up QEMU (Multi-arch)]
    F --> G[Set up Docker Buildx]
    G --> H{Build & Push Images}
    H -- "Image: ghcr.io/waooai/waoowaoo, Dockerfile: Dockerfile" --> I[Build & Push waoowaoo]
    H -- "Image: ghcr.io/waooai/waoowaoo-codex-runtime, Dockerfile: Dockerfile.codex-runtime" --> J[Build & Push codex-runtime]
    I --> K[Record Immutable Image Digest]
    J --> K
    K --> L[Publication Complete]

    subgraph "docker-publish.yml Job: build-and-push"
        C -- "uses: actions/checkout@v4" --> D
        D -- "uses: docker/login-action@v3" --> E
        E -- "uses: docker/metadata-action@v5" --> F
        F -- "uses: docker/setup-qemu-action@v3" --> G
        G -- "uses: docker/setup-buildx-action@v3" --> H
        H -- "uses: docker/build-push-action@v6" --> I
        H -- "uses: docker/build-push-action@v6" --> J
        K -- "printf '%s@%s\n'..." --> L
    end
```
**Diagram: `docker-publish.yml` Workflow Steps**
Sources: [.github/workflows/docker-publish.yml:1-76]()

## Git Hooks with Husky

The project uses Husky to manage Git hooks, enforcing certain checks before commits and pushes. This helps maintain code quality and security standards locally.

### `pre-commit` Hook

The `pre-commit` hook runs before a commit is finalized. Its primary purpose is to perform a secret scan on staged files.

*   **Action**: `npm run security:secrets:staged` [pre-commit:4]()
*   **Purpose**: Scans only the currently staged changes for potential secrets, preventing them from being committed to the repository.
*   **Note**: This hook explicitly states that it only performs a secret scan and defers more extensive test execution to later stages [pre-commit:6]().

```mermaid
graph TD
    A[git commit] --> B{pre-commit Hook}
    B --> C[npm run security:secrets:staged]
    C -- Success --> D[Commit Allowed]
    C -- Failure --> E[Commit Aborted]
```
**Diagram: `pre-commit` Hook Flow**
Sources: [.husky/pre-commit:1-6]()

### `pre-push` Hook

The `pre-push` hook runs before pushing changes to a remote repository. It performs a more comprehensive set of checks than `pre-commit`.

*   **Action 1**: `npm run security:secrets:repo` [pre-push:4]()
*   **Purpose 1**: Scans the entire repository for secrets, ensuring no secrets are pushed. This is a broader scan than the `pre-commit` hook.
*   **Action 2**: `npm run verify:push:local` [pre-push:5]()
*   **Purpose 2**: Executes local verification checks, which typically include linting, formatting, and potentially other static analysis tools, similar to the static verification step in the `verify.yml` GitHub Action.

```mermaid
graph TD
    A[git push] --> B{pre-push Hook}
    B --> C[npm run security:secrets:repo]
    C -- Success --> D[npm run verify:push:local]
    C -- Failure --> E[Push Aborted]
    D -- Success --> F[Push Allowed]
    D -- Failure --> E
```
**Diagram: `pre-push` Hook Flow**
Sources: [.husky/pre-push:1-5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/README.md
- docs/architecture/modules.json
- docs/architecture/modules/durable-execution.md
- docs/architecture/modules/workspace-resource.md

</details>



This page provides technical definitions for domain-specific terms and architectural concepts used throughout the `waoowaoo` codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific code entities.

## Core Concepts

### Turn
A single interaction cycle within an Assistant Thread, representing the agent's thought process, tool use, and response generation. It's a fundamental unit of agent execution and interaction.
*   **Code Entity:** `AgentTurn` model in [prisma/schema.prisma:1-20]() (implied by `AssistantThread` and `AgentRun` which contain turns). The lifecycle is managed by `src/lib/agent-turn`.
*   **Lifecycle:** Described in [docs/architecture/modules/assistant-run-lifecycle.md]().

### Thread
A continuous conversation or interaction session with the AI Assistant. A thread comprises multiple `Turn`s and maintains the conversational context and state.
*   **Code Entity:** `AssistantThread` model in [prisma/schema.prisma:1-20]() (implied). Managed by `src/lib/assistant-runtime`.
*   **Lifecycle:** Described in [docs/architecture/modules/assistant-run-lifecycle.md]().

### Codex Runtime
An isolated Docker container environment where AI agents execute creative skills and production tools. It provides a secure and consistent execution context for agent operations.
*   **Code Entity:** `src/lib/codex-runtime`, `Dockerfile.codex-runtime`.
*   **Architecture:** Detailed in [docs/architecture/modules/codex-runtime-rollout.md]().

### Workspace Resource
A fundamental entity representing any creative asset or document within a project's workspace, such as folders, text files, images, audio, or video. It forms a persistent tree structure.
*   **Code Entity:** `src/lib/workspace-resource`. The `WorkspaceResource` model in [prisma/schema.prisma:1-20]() (implied).
*   **Architecture:** Detailed in [docs/architecture/modules/workspace-resource.md]().

### Placement
The server-side process of determining the exact location and path for a `Workspace Resource` within the project's resource tree, based on agent instructions and existing resource conflicts.
*   **Architecture:** Governed by invariant WR-07 in [docs/architecture/modules/workspace-resource.md:35-40]().

### Lineage
The historical record of how a `Workspace Resource` was created or transformed, linking it to its source materials, operations, and versions.
*   **Code Entity:** Implied by versioning and materialization logic in `src/lib/workspace-resource`.
*   **Architecture:** Governed by invariant WR-09 in [docs/architecture/modules/workspace-resource.md:46-48]().

### Operation Plan
A structured, machine-readable plan generated by the AI agent, detailing a sequence of actions to achieve a creative goal. It includes the specific tools to use, their parameters, and expected outputs.
*   **Code Entity:** `src/lib/operations`.
*   **Contract:** `src/lib/operations/define-operation.ts`.

### Write Authority
The explicit permission and mechanism by which an entity (e.g., an agent, a user, or a background task) is allowed to modify a `Workspace Resource` or other persistent state.
*   **Architecture:** Governed by invariant WR-05 in [docs/architecture/modules/workspace-resource.md:30-32]().

### Mutation Receipt
A record confirming the successful application of a mutation or operation to the system's state, often including details like the new state, version, or affected entities.
*   **Code Entity:** Implied by transactional commits in `src/lib/operations`.

### Durable Kernel
Refers to the core components of the system that provide persistent, fault-tolerant execution, primarily powered by Temporal workflows and activities.
*   **Code Entity:** `src/lib/temporal`.
*   **Architecture:** Described in [docs/architecture/modules/durable-execution.md]().

### Task Attempt
A single execution instance of a background `Task`. If a task fails, it might be retried, leading to multiple attempts for the same logical task.
*   **Code Entity:** `TaskAttempt` model in [prisma/schema.prisma:1-20]() (implied by `Task` and its retry mechanisms).
*   **Lifecycle:** Described in [docs/architecture/modules/async-task-lifecycle.md]().

### Terminal Outbox
A mechanism for reliably delivering final notifications or follow-up actions after a `Task` has reached a terminal state (success or failure).
*   **Code Entity:** `src/lib/task/terminal`.
*   **Architecture:** Governed by invariant DE-10 in [docs/architecture/modules/durable-execution.md:35-36]().

### Provider Attempt
A specific invocation of an external AI provider (e.g., OpenAI, Google) within a `Task Attempt`. This term often relates to idempotency and retry logic for external calls.
*   **Code Entity:** `src/lib/task/provider-invocation.ts`.
*   **Architecture:** Governed by invariant DE-09 in [docs/architecture/modules/durable-execution.md:33-34]().

### Failure Record
A structured log of an error or failure event, capturing details like the cause, stack trace, and relevant context for diagnosis and replay adjudication.
*   **Code Entity:** `src/lib/errors`, `src/lib/retry`.
*   **Architecture:** Governed by invariant DE-22 in [docs/architecture/modules/durable-execution.md:58-61]().

### Credit Unit
The atomic unit of billing within the platform, representing a quantifiable cost for AI operations or resource usage.
*   **Code Entity:** `src/lib/billing`.
*   **Architecture:** Described in [docs/architecture/modules/billing-approval.md]().

### Approval Grant
A formal authorization, typically from a user, to proceed with a billable operation or a set of operations, often associated with a frozen `Operation Plan` snapshot.
*   **Code Entity:** `src/lib/task/approved-plan-submitter.ts`.
*   **Architecture:** Governed by invariant DE-07 in [docs/architecture/modules/durable-execution.md:31-32]().

### Edition (self-hosted/ee)
Refers to different deployment versions of the `waoowaoo` platform: "self-hosted" for community/on-premise deployments and "ee" (Enterprise Edition) for cloud-managed or extended feature sets.
*   **Code Entity:** `src/lib/edition`, `src/editions/self-hosted`, `ee/`.
*   **Deployment:** `scripts/edition`.

### Creative Skill
A specialized capability or domain of expertise that an AI agent possesses, allowing it to perform specific creative tasks (e.g., music direction, image generation). Skills are often bundled into the `Codex Runtime`.
*   **Code Entity:** `src/lib/creative-skills`.
*   **Architecture:** Described in [docs/architecture/modules/creative-skills.md]().

### WAO MCP
(WAO Multi-Cloud Production) Refers to the set of production tools and contracts that agents use to interact with the underlying creative pipeline, abstracting away provider-specific details.
*   **Code Entity:** `src/lib/wao-mcp`.
*   **Contracts:** `wao-mcp/contracts.ts`.

### Canvas Node
A visual representation of a `Workspace Resource` within the project's canvas UI. Nodes can represent folders, files, or other creative elements and support direct actions.
*   **Code Entity:** `src/features/project-workspace`, `src/lib/project-canvas`.
*   **Architecture:** Described in [docs/architecture/modules/canvas-node.md]().

### Asset Scope
Defines the ownership, kind, and variant of assets within the global `Asset Hub`, controlling media access boundaries and reuse.
*   **Code Entity:** `src/lib/assets`.
*   **Architecture:** Described in [docs/architecture/modules/asset-scope-ownership.md]().

### Blue/Green Worker Slot
A deployment strategy for Temporal workers where two identical environments (blue and green) are maintained. New versions are deployed to the inactive slot, tested, and then promoted, allowing for zero-downtime updates and easy rollbacks.
*   **Code Entity:** `scripts/temporal/worker-rollout.sh`.
*   **Architecture:** Governed by invariant DE-17 in [docs/architecture/modules/durable-execution.md:45-49]().

### Conformance Test
A type of automated test that verifies whether a component or system adheres to a specified standard, contract, or architectural invariant.
*   **Code Entity:** `tests/integration/provider`, `scripts/check-pricing-catalog.ts`.
*   **Governance:** Described in [docs/architecture/modules/test-governance.md]().

### Architecture Impact
A script or process that analyzes code changes and identifies which architectural modules or contracts might be affected, guiding developers to review relevant documentation.
*   **Code Entity:** `npm run architecture:impact`.
*   **Usage:** Described in [docs/architecture/README.md:10-13]().

### Capability Catalog
A registry that declares the specific AI models and their capabilities (e.g., image generation, text-to-speech) supported by the platform.
*   **Code Entity:** `src/lib/ai-registry` and `standards/capabilities`.
*   **Checks:** `scripts/check-capability-catalog.ts`.

### Pricing Catalog
A registry that defines the retail pricing for various AI models and operations, used for billing and quoting.
*   **Code Entity:** `src/lib/ai-registry/pricing-catalog.ts`, `standards/pricing`.
*   **Checks:** `scripts/check-pricing-catalog.ts`.

## System Mapping Diagrams

### Pipeline: From Natural Language to Durable Execution
This diagram illustrates how high-level concepts translate into the durable execution system, highlighting key components.

**Diagram: Natural Language to Durable Execution Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_A["User Request / Agent Goal"] --> NL_B["Creative Task"]
        NL_B --> NL_C["Long-running Operation"]
    end

    subgraph "Code Entity Space"
        CE_A["/api/projects/[projectId]/assistant (API Route)"] --> CE_B["src/lib/operations/define-operation.ts (Operation Definition)"]
        CE_B --> CE_C["src/lib/operations/durable-dispatch.ts (Durable Dispatch)"]
        CE_C --> CE_D["src/lib/temporal/workflows/task.ts (Temporal Workflow)"]
        CE_D --> CE_E["src/lib/temporal/activities/task.ts (Temporal Activity)"]
        CE_E --> CE_F["src/lib/task/execution/handlers/... (Task Handler)"]
    end

    NL_A -- "Initiates" --> CE_A
    NL_B -- "Maps to" --> CE_B
    NL_C -- "Executed by" --> CE_D
    CE_F -- "Performs" --> NL_C
```
Sources: [src/app/api/projects/[projectId]/assistant:1-10](), [src/lib/operations/define-operation.ts:1-10](), [src/lib/operations/durable-dispatch.ts:1-10](), [src/lib/temporal/workflows/task.ts:1-10](), [src/lib/temporal/activities/task.ts:1-10](), [src/lib/task/execution/handlers/workspace-resource-audio.ts:1-10]()

### Data Relationship: Workspace Resource Lifecycle
This diagram maps the logical states and actions of a `Workspace Resource` to the code entities responsible for its management.

**Diagram: Workspace Resource Lifecycle Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_R_A["Resource Creation"] --> NL_R_B["Content Revision"]
        NL_R_B --> NL_R_C["Resource Placement/Movement"]
        NL_R_C --> NL_R_D["Resource Deletion/Restoration"]
    end

    subgraph "Code Entity Space"
        CE_R_A["src/lib/workspace-resource/reserve.ts (Reserve)"] --> CE_R_B["src/lib/workspace-resource/materialize.ts (Materialize)"]
        CE_R_B --> CE_R_C["src/lib/workspace-resource/save-content.ts (Save Content)"]
        CE_R_C --> CE_R_D["src/lib/workspace-resource/move.ts (Move)"]
        CE_R_D --> CE_R_E["src/lib/workspace-resource/soft-delete.ts (Soft Delete)"]
        CE_R_E --> CE_R_F["src/lib/workspace-resource/restore.ts (Restore)"]
    end

    NL_R_A -- "Handled by" --> CE_R_A
    NL_R_B -- "Updates via" --> CE_R_C
    NL_R_C -- "Managed by" --> CE_R_D
    NL_R_D -- "Controlled by" --> CE_R_E
    CE_R_F -- "Reverses" --> NL_R_D
```
Sources: [src/lib/workspace-resource/reserve.ts:1-10](), [src/lib/workspace-resource/materialize.ts:1-10](), [src/lib/workspace-resource/save-content.ts:1-10](), [src/lib/workspace-resource/move.ts:1-10](), [src/lib/workspace-resource/soft-delete.ts:1-10](), [src/lib/workspace-resource/restore.ts:1-10]()

---

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **apiHandler** | A high-order wrapper for Next.js API routes that enforces authentication and error handling contracts. | `scripts/guards/api-route-contract-guard.mjs` |
| **Billing Ledger** | The system of record for tracking AI usage costs and user balance freezes. | `src/lib/billing/service.ts` |
| **Glass UI** | The custom design system based on translucent surfaces and Tailwind CSS v4 tokens. | `src/components/story-input/StoryInputComposer.tsx:111-111` |
| **Model Gateway** | An abstraction layer that routes LLM requests to different providers (OpenAI, Google, etc.). | `package.json:86-102` |
| **RatioSelector** | A UI component for selecting video aspect ratios (9:16, 16:9, etc.). | `src/components/selectors/RatioStyleSelectors.tsx` |
| **TypewriterHero** | An animated UI component used on the landing page to simulate AI writing. | `src/components/home/TypewriterHero.tsx` |
| **Voice Analysis** | The process of extracting dialogue and mapping it to specific character voices. | `lib/prompts/novel-promotion/voice_analysis.zh.txt` |

Sources: [package.json:27-40](), [src/lib/billing/service.ts:1-10](), [src/components/story-input/StoryInputComposer.tsx:111-130](), [messages/zh/novel-promotion.json:102-125]()