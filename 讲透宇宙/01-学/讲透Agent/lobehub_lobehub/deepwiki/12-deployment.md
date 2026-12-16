<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 12 Deployment · fetched 2026-11-13 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [apps/server/src/router-hono/workflows/widget/handlers/tick.ts](apps/server/src/router-hono/workflows/widget/handlers/tick.ts)
- [apps/server/src/router-hono/workflows/widget/index.ts](apps/server/src/router-hono/workflows/widget/index.ts)
- [apps/server/src/routers/lambda/_helpers/widgetError.ts](apps/server/src/routers/lambda/_helpers/widgetError.ts)
- [apps/server/src/routers/lambda/config/index.test.ts](apps/server/src/routers/lambda/config/index.test.ts)
- [docker-compose/deploy/.env.example](docker-compose/deploy/.env.example)
- [docker-compose/deploy/.env.zh-CN.example](docker-compose/deploy/.env.zh-CN.example)
- [docker-compose/deploy/docker-compose.yml](docker-compose/deploy/docker-compose.yml)
- [docker-compose/dev/docker-compose.yml](docker-compose/dev/docker-compose.yml)
- [docker-compose/production/grafana/docker-compose.yml](docker-compose/production/grafana/docker-compose.yml)
- [docker-compose/setup.sh](docker-compose/setup.sh)
- [docs/self-hosting/advanced/model-list.mdx](docs/self-hosting/advanced/model-list.mdx)
- [docs/self-hosting/advanced/model-list.zh-CN.mdx](docs/self-hosting/advanced/model-list.zh-CN.mdx)
- [docs/self-hosting/advanced/upstream-sync.mdx](docs/self-hosting/advanced/upstream-sync.mdx)
- [docs/self-hosting/advanced/upstream-sync.zh-CN.mdx](docs/self-hosting/advanced/upstream-sync.zh-CN.mdx)
- [docs/self-hosting/environment-variables/basic.mdx](docs/self-hosting/environment-variables/basic.mdx)
- [docs/self-hosting/environment-variables/basic.zh-CN.mdx](docs/self-hosting/environment-variables/basic.zh-CN.mdx)
- [docs/self-hosting/environment-variables/model-provider.mdx](docs/self-hosting/environment-variables/model-provider.mdx)
- [docs/self-hosting/environment-variables/model-provider.zh-CN.mdx](docs/self-hosting/environment-variables/model-provider.zh-CN.mdx)
- [docs/self-hosting/examples/azure-openai.mdx](docs/self-hosting/examples/azure-openai.mdx)
- [docs/self-hosting/examples/azure-openai.zh-CN.mdx](docs/self-hosting/examples/azure-openai.zh-CN.mdx)
- [docs/self-hosting/examples/ollama.mdx](docs/self-hosting/examples/ollama.mdx)
- [docs/self-hosting/examples/ollama.zh-CN.mdx](docs/self-hosting/examples/ollama.zh-CN.mdx)
- [docs/self-hosting/platform/docker-compose.mdx](docs/self-hosting/platform/docker-compose.mdx)
- [docs/self-hosting/platform/docker-compose.zh-CN.mdx](docs/self-hosting/platform/docker-compose.zh-CN.mdx)
- [docs/self-hosting/platform/docker.mdx](docs/self-hosting/platform/docker.mdx)
- [docs/self-hosting/platform/docker.zh-CN.mdx](docs/self-hosting/platform/docker.zh-CN.mdx)
- [docs/self-hosting/platform/repocloud.mdx](docs/self-hosting/platform/repocloud.mdx)
- [docs/self-hosting/platform/repocloud.zh-CN.mdx](docs/self-hosting/platform/repocloud.zh-CN.mdx)
- [docs/self-hosting/platform/sealos.mdx](docs/self-hosting/platform/sealos.mdx)
- [docs/self-hosting/platform/sealos.zh-CN.mdx](docs/self-hosting/platform/sealos.zh-CN.mdx)
- [docs/self-hosting/platform/vercel.mdx](docs/self-hosting/platform/vercel.mdx)
- [docs/self-hosting/platform/vercel.zh-CN.mdx](docs/self-hosting/platform/vercel.zh-CN.mdx)
- [docs/self-hosting/platform/zeabur.mdx](docs/self-hosting/platform/zeabur.mdx)
- [docs/self-hosting/platform/zeabur.zh-CN.mdx](docs/self-hosting/platform/zeabur.zh-CN.mdx)
- [docs/usage/providers/ollama.mdx](docs/usage/providers/ollama.mdx)
- [docs/usage/providers/ollama.zh-CN.mdx](docs/usage/providers/ollama.zh-CN.mdx)
- [docs/usage/providers/ollama/gemma.mdx](docs/usage/providers/ollama/gemma.mdx)
- [docs/usage/providers/ollama/gemma.zh-CN.mdx](docs/usage/providers/ollama/gemma.zh-CN.mdx)
- [docs/usage/start.mdx](docs/usage/start.mdx)
- [docs/usage/start.zh-CN.mdx](docs/usage/start.zh-CN.mdx)
- [packages/env/src/__tests__/gateway.test.ts](packages/env/src/__tests__/gateway.test.ts)
- [scripts/dockerComposeDeploy.test.ts](scripts/dockerComposeDeploy.test.ts)
- [scripts/serverLauncher/startServer.js](scripts/serverLauncher/startServer.js)
- [scripts/serverLauncher/startServer.test.ts](scripts/serverLauncher/startServer.test.ts)

</details>



This page provides a high-level overview of all supported deployment strategies for LobeHub, covering cloud platforms, containerized environments, Docker Compose self-hosting, and native desktop distribution. LobeHub unifies its core logic across web, server, and desktop runtimes, utilizing environment configurations and build-time flags to tailor artifacts for each target environment.

For details, refer to the child pages:
- Vercel and Cloud Deployment: [Vercel and Cloud Deployment](#12.1)
- Docker Deployment: [Docker Deployment](#12.2)
- Docker Compose Self-Hosting: [Docker Compose Self-Hosting](#12.3)
- Desktop Application Distribution and OTA: [Desktop Application Distribution and OTA](#12.4)

### Deployment Ecosystem Overview

This diagram maps deployment system identifiers to their corresponding code entities and build artifacts across cloud, container, and desktop runtimes:

```mermaid
graph TD
    subgraph "Build Pipeline"
        NextjsBuild["Next.js Build (next.config.ts)"]
        ViteBuild["Vite Build (plugins/vite/)"]

        NextjsBuild --> |"output: standalone"| DockerImage["Docker Image (Dockerfile)"]
        NextjsBuild --> |"output: serverless"| VercelDeploy["Vercel / Cloud Deployment (vercel.json)"]
        ViteBuild --> |"output: static SPA assets"| SPAAssets["SPA Assets (public/_spa)"]
    end

    subgraph "Execution Environments"
        DockerImage --> |"runs in"| DockerEngine["Docker Engine / Compose (docker-compose.yml)"]
        VercelDeploy --> |"runs on"| CloudPlatform["Cloud Platforms (Zeabur, Sealos, Alibaba Cloud)"]
        SPAAssets --> |"embedded in"| ElectronApp["Electron Desktop Application (apps/desktop)"]
    end

    subgraph "Data Persistence"
        DockerEngine --> DatabasePG["PostgreSQL (packages/database)"]
        CloudPlatform --> DatabasePG
        ElectronApp --> LocalSQLite["Local SQLite / PGLite"]
    end
```
Sources: [Dockerfile:110-119](), [Dockerfile:144-156]()

---

## Vercel and Cloud Deployment

LobeHub is optimized for serverless deployments on Vercel utilizing Next.js serverless output modes. Configuration files such as `vercel.json` and `next.config.ts` manage serverless bundling, optimizing function sizes by pruning unnecessary platform-specific binaries and native modules.

This deployment model extends seamlessly to alternative cloud providers such as Zeabur, Sealos, and Alibaba Cloud. Environment variables defined in `.env.example` govern the enablement of AI model providers, security policies, and authentication parameters in serverless runtimes.

For details, including `vercel.json` configurations and serverless output handling, see [Vercel and Cloud Deployment](#12.1).

Sources: [.env.example:1-46]()

---

## Docker Deployment

The official containerized distribution relies on a multi-stage `Dockerfile` to produce a minimal, production-ready image. The build workflow transitions through distinct layers:

- **base**: Establishes the `node:slim` foundation, installs system dependencies and proxy utilities. [Dockerfile:5-27]()
- **builder**: Resolves workspace dependencies via `pnpm install` and compiles the standalone Next.js server along with database migration utilities. [Dockerfile:30-106]()
- **app**: Assembles standalone assets into a minimal runtime structure. [Dockerfile:109-143]()
- **scratch**: Produces the final slim production container image containing compiled scripts and runtime helpers. [Dockerfile:144-156]()

```mermaid
graph LR
    subgraph DockerfileBuildStages
        Base["base (node:slim)"]
        Builder["builder (pnpm install & build)"]
        App["app (busybox/copy artifacts)"]
        Prod["Final Production (scratch)"]

        Base --> Builder
        Builder --> App
        App --> Prod
    end

    subgraph CodeComponents
        Builder --> |"Prebuild Script"| Prebuild["scripts/dockerPrebuild.mts"]
        Builder --> |"Standalone Build"| NextStandalone["npm run build:docker"]
        App --> |"Server Launcher"| StartServer["scripts/serverLauncher/startServer.js"]
        App --> |"DB Migration"| DbMigrations["scripts/migrateServerDB/docker.cjs"]
    end
```

Environment validation and cleanup routines (`scripts/dockerPrebuild.mts`) execute during the pre-build phase to strip desktop-only modules from the server container image [Dockerfile:94-96]().

For detailed configuration parameters, environment variables, and startup flows, see [Docker Deployment](#12.2).

Sources: [Dockerfile:1-156](), [scripts/serverLauncher/startServer.js:21-26]()

---

## Docker Compose Self-Hosting

For production self-hosting and full-stack orchestration, LobeHub provides configuration templates under the `docker-compose/` directory. This environment provisions a complete backing infrastructure including PostgreSQL with vector extensions, object storage, caching, and observability agents.

| Service | Role / Responsibility | Configuration / Source |
|---|---|---|
| **PostgreSQL** | Primary relational and vector database | Image: `paradedb/paradedb:latest` |
| **Redis** | Task queue and caching layer | Configured via `REDIS_URL` [.env.example:28-42]() |
| **RustFS / MinIO** | S3-compatible object storage for file uploads | Configured in `docker-compose/` profiles |
| **Casdoor** | Authentication and Single Sign-On (SSO) | Orchestrated identity service container |
| **SearXNG / Elasticsearch** | Search grounding and document indexing | Integrated for RAG pipeline support |

```mermaid
graph TD
    subgraph DockerComposeOrchestration
        Compose["docker-compose.yml"]
        Postgres["PostgreSQL (paradedb)"]
        Redis["Redis Cache"]
        Storage["S3 Storage (RustFS/MinIO)"]
        Auth["Casdoor Auth Service"]
        Search["SearXNG & Elasticsearch"]
        App["LobeHub Application Container"]
        Observability["Grafana, Prometheus, Tempo, OTEL"]
        
        Compose --> Postgres
        Compose --> Redis
        Compose --> Storage
        Compose --> Auth
        Compose --> Search
        Compose --> App
        Compose --> Observability
    end

    subgraph InterServiceCommunication
        App --> |"DB via Drizzle ORM"| Postgres
        App --> |"Cache via ioredis"| Redis
        App --> |"File API via S3 SDK"| Storage
        App --> |"Auth via REST"| Auth
        App --> |"Search integration"| Search
        Observability --> App
    end
```

For provisioning workflows via `setup.sh`, deployment modes, and the OpenTelemetry observability stack, see [Docker Compose Self-Hosting](#12.3).

Sources: [docker-compose/setup.sh:1-65](), [.env.example:28-42]()

---

## Desktop Application Distribution and OTA

LobeHub packages its desktop client using Electron within the `apps/desktop` workspace. Multi-platform builds (macOS, Windows, Linux) are orchestrated via `electron-builder` and automated through GitHub Actions release workflows.

The desktop distribution supports Over-the-Air (OTA) renderer updates governed by `RendererUpdateManager`, processing channel manifests for stable, beta, and nightly release tracks.

For comprehensive details on electron-builder configurations, packaging scripts, and OTA update mechanisms, see [Desktop Application Distribution and OTA](#12.4).

Sources: [docs/self-hosting/platform/docker.mdx:1-50]()

---

## Deployment and Model Provider Configuration Relationship

Deployment environments interact directly with the model runtime architecture by translating provider environment variables into instantiated client definitions.

```mermaid
graph LR
    CloudEnv["Cloud/Docker Environment Variables (OPENAI_API_KEY)"]
    DesktopEnv["User Config / .env Local Settings"]
    ConfigLoader["Config Loaders (getServerGlobalConfig)"]
    ModelRuntime["Model Runtime Layer (packages/model-runtime)"]
    ModelBank["Model Definitions (packages/model-bank)"]

    CloudEnv --> ConfigLoader
    DesktopEnv --> ConfigLoader
    ConfigLoader --> ModelRuntime
    ModelRuntime --> ModelBank
```

Environment variables such as `OPENAI_API_KEY` and `AZURE_API_KEY` are parsed at request time to populate provider configurations [docs/self-hosting/environment-variables/model-provider.mdx:25-30](), [.env.example:48-52]().

Sources: [docs/self-hosting/environment-variables/model-provider.mdx:14-31](), [.env.example:45-52]()

---

## Summary

| Deployment Option | Target Architecture | Primary Reference |
|---|---|---|
| **Vercel / Cloud** | Serverless functions | [Vercel and Cloud Deployment](#12.1) |
| **Docker** | Standalone container image | [Docker Deployment](#12.2) |
| **Docker Compose** | Multi-container orchestration | [Docker Compose Self-Hosting](#12.3) |
| **Desktop Client** | Native Electron package with OTA | [Desktop Application Distribution and OTA](#12.4) |

---

## References

- `Dockerfile`: Multi-stage build definitions [Dockerfile:1-156]()
- `.env.example`: Complete environment variable definitions [.env.example:1-231]()
- `docker-compose/setup.sh`: Automated self-hosting setup script [docker-compose/setup.sh:1-65]()
- `docs/self-hosting/environment-variables/model-provider.mdx`: Model provider configuration reference [docs/self-hosting/environment-variables/model-provider.mdx:1-50]()

---

