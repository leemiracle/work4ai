<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 10 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [render-service/Dockerfile](render-service/Dockerfile)
- [render-service/README.md](render-service/README.md)
- [render-service/src/chunk-executor.ts](render-service/src/chunk-executor.ts)
- [render-service/src/chunk-worker.ts](render-service/src/chunk-worker.ts)
- [render-service/src/config.ts](render-service/src/config.ts)
- [render-service/src/main.ts](render-service/src/main.ts)
- [render-service/src/render-coordinator.ts](render-service/src/render-coordinator.ts)
- [render-service/src/render-executor.ts](render-service/src/render-executor.ts)
- [render-service/src/resource-profile.ts](render-service/src/resource-profile.ts)
- [render-service/src/types.ts](render-service/src/types.ts)
- [render-service/test/chunk-executor.test.ts](render-service/test/chunk-executor.test.ts)
- [render-service/test/config.test.ts](render-service/test/config.test.ts)
- [render-service/test/container-config.test.ts](render-service/test/container-config.test.ts)
- [render-service/test/preview-route.test.ts](render-service/test/preview-route.test.ts)
- [render-service/test/producer-job-config.test.ts](render-service/test/producer-job-config.test.ts)
- [render-service/test/render-coordinator-admission.test.ts](render-service/test/render-coordinator-admission.test.ts)
- [render-service/test/render-coordinator.test.ts](render-service/test/render-coordinator.test.ts)
- [render-service/test/render-executor.test.ts](render-service/test/render-executor.test.ts)
- [render-service/test/render-route.test.ts](render-service/test/render-route.test.ts)
- [render-service/test/support/async.ts](render-service/test/support/async.ts)
- [render-service/test/support/fakes.ts](render-service/test/support/fakes.ts)

</details>



This page provides a high-level overview of the various deployment options available for running OpenMAIC, including local development, Docker containerization, serverless deployment on Vercel, and the specialized render service for video exports. It highlights how these methods relate to one another, describing their use cases, configuration strategies, and interactions within the overall system. Detailed instructions and setup procedures are covered in dedicated child pages.

For detailed configuration of API keys, LLM providers, media services, and feature flags, see [Configuration & API Keys](#2.3). For how these deployment strategies fit within the system design, see [System Architecture](#1.1).

---

## Deployment Overview

OpenMAIC is built as a standard Next.js application, allowing broad flexibility in how it is deployed—from local machines for development to cloud-hosted serverless environments or self-hosted containers.

### Available Deployment Modes

OpenMAIC supports several deployment modes, each suited to specific cases:

| Deployment Mode       | Use Case                    | Build Target                        | Persistence                     | Video Export Support  |
|----------------------|-----------------------------|-----------------------------------|--------------------------------|----------------------|
| **Local Development** | Development, testing         | `pnpm dev`                        | Browser IndexedDB / Local File | ZIP export only      |
| **Docker**            | Production self-hosted       | Standalone Docker image           | Docker Volume / PostgreSQL      | MP4 export optional  |
| **Vercel**            | Serverless cloud deployment  | Vercel native build and deployment | Ephemeral or external Postgres | ZIP export only      |

### Deployment Configuration Mapping (Code Entity Space)

The following diagram links conceptual deployment targets directly to concrete configuration files, environment keys, and bootstrapping code entities within the codebase:

```mermaid
graph TB
    subgraph "Deployment_Targets"
        LocalDev["Local_Development"]
        Docker["Docker_Container"]
        Vercel["Vercel_Serverless"]
    end
    
    subgraph "Code_Entities"
        NextConfig["next.config.ts"]
        VercelJSON["vercel.json"]
        DockerCompose["docker-compose.yml"]
        Dockerfile["Dockerfile"]
        PersistenceBootstrap["lib/persistence/bootstrap.ts"]
    end
    
    subgraph "Storage_Backends"
        BrowserDB["IndexedDB (maic-runtime)"]
        Postgres["PostgreSQL (postgres:16)"]
    end

    LocalDev --> NextConfig
    Docker --> DockerCompose
    DockerCompose --> Dockerfile
    DockerCompose -.->|"server-persistence"| Postgres
    
    Vercel --> VercelJSON
    Vercel --> NextConfig
    VercelJSON --> PersistenceBootstrap
    
    PersistenceBootstrap -.->|"DATABASE_URL env"| Postgres
    NextConfig -.->|"Default storage"| BrowserDB
```

Sources: [docker-compose.yml:1-88](), [Dockerfile:1-131](), [lib/persistence/bootstrap.ts:12-46]()

For details on each deployment mode, see the respective child pages:
- [Local Development](#10.1)
- [Docker Deployment](#10.2)
- [Vercel Deployment](#10.3)

---

## Local Development

The local development mode runs the Next.js development server via `pnpm dev`, supporting hot reload and debugging [Dockerfile:22-36](). It requires Node.js (version 22+) and `pnpm` (version 10+). Developers clone the repository, install dependencies, configure `.env.local`, and run the server.

Persistence defaults to browser IndexedDB, allowing rapid iteration without backend infrastructure.

For comprehensive setup instructions and environment variable details, see [Local Development](#10.1).

Sources: [Dockerfile:22-36](), [packages/docs/content/docs/getting-started.mdx:6-61]()

---

## Docker Deployment

Docker provides a containerized production-ready deployment option. The multi-stage `Dockerfile` produces a stable Node.js 22 Alpine-based runtime image [Dockerfile:1-131]().

The accompanying `docker-compose.yml` manages service orchestration, supporting profiles such as:
- **default**: Runs the `openmaic` application container with the persistent data volume `openmaic-data` for classroom and record storage [docker-compose.yml:1-62]().
- **postgres**: Provides a PostgreSQL 16 database container with health checks for server-side persistence [docker-compose.yml:64-88]().
- **video-export**: Starts the isolated `render-service` container for MP4 video export [docker-compose.yml:90-137]().

### Docker Architecture (Code Entity Space)

```mermaid
graph LR
    subgraph "Host_System"
        EnvLocal[".env.local"]
        DataVol["openmaic-data volume"]
        RenderNet["render network (internal: true)"]
    end
    
    subgraph "Services"
        OpenMAIC["openmaic (container)"]
        RenderSvc["render-service (container)"]
        PostgresDB["postgres (postgres:16)"]
    end

    EnvLocal -- "env_file" --> OpenMAIC
    DataVol -- "volumes" --> OpenMAIC
    OpenMAIC -- "RENDER_SERVICE_URL" --> RenderSvc
    RenderSvc -- "cap_add: NET_ADMIN" --> RenderNet
    OpenMAIC -- "DATABASE_URL" --> PostgresDB
```

Sources: [docker-compose.yml:1-137](), [Dockerfile:91-131]()

Refer to [Docker Deployment](#10.2) for detailed commands, environment setups, restart and permission fixes, and multi-profile usage.

---

## Vercel Deployment

OpenMAIC can be deployed as a serverless app on Vercel for scalable hosting. Vercel automatically builds and deploys the Next.js application upon every commit.

### Characteristics of Vercel deployment:
- LLM provider API keys are configured via Vercel project settings.
- Persistence defaults to browser IndexedDB unless an external PostgreSQL database is configured via `DATABASE_URL`.
- The `vercel.json` configures routing and serverless functions.
- Client-side feature flags must be enabled explicitly with `NEXT_PUBLIC_*` build environment variables.

See [Vercel Deployment](#10.3) for detailed environment variables, function size/time limits, and special considerations.

Sources: [lib/persistence/bootstrap.ts:12-46](), [packages/docs/content/docs/deployment.mdx:8-15]()

---

## Render Service

The optional `render-service` container is an isolated service for exporting classrooms as MP4 videos [render-service/README.md:1-15](). It receives a project ZIP and drives [`@hyperframes/producer`](render-service/package.json) with headless Chromium and FFmpeg [render-service/src/main.ts:1-24]().

### Render Service Execution Pipeline (Code Entity Space)

```mermaid
graph TD
    subgraph "HTTP_Routes"
        PostRender["POST /owner-bound/render"]
        GetStatus["GET /owner-bound/render/:jobId"]
        GetDownload["GET /owner-bound/render/:jobId/download"]
    end

    subgraph "Coordinator_And_Workers"
        Coordinator["RenderCoordinator"]
        Executor["InProcessExecutor"]
        JobStore["InMemoryJobStore"]
        ArtifactStore["LocalDiskArtifactStore"]
    end

    subgraph "Rendering_Engine"
        Producer["@hyperframes/producer"]
        Chromium["chromium-headless-shell"]
        FFmpeg["ffmpeg"]
    end

    PostRender --> Coordinator
    Coordinator --> JobStore
    Coordinator --> Executor
    Executor --> Producer
    Producer --> Chromium
    Producer --> FFmpeg
    Executor --> ArtifactStore
    GetStatus --> JobStore
    GetDownload --> ArtifactStore
```

Sources: [render-service/src/main.ts:12-18](), [render-service/src/render-coordinator.ts:86-118](), [render-service/src/render-executor.ts:170-188]()

### Key Technical Details:
- Runs on Debian Bookworm slim with strict container isolation and optional `NET_ADMIN` iptables egress lockdown [render-service/Dockerfile:8-100]().
- Managed via `RenderCoordinator` enforcing admission control semaphores and rate limits [render-service/src/render-coordinator.ts:147-169]().
- Configured through environment variables parsed in `config.ts` [render-service/src/config.ts:46-117]().

For complete API specs, security practices, and scalability considerations, see [Render Service](#10.4).

---

## Summary and Next Steps

OpenMAIC’s deployment options enable flexibility for local development, containerized production deployments with PostgreSQL and render services, and serverless hosting on Vercel.

Consult the dedicated child pages for deep-dive instructions:
- [Local Development](#10.1)
- [Docker Deployment](#10.2)
- [Vercel Deployment](#10.3)
- [Render Service](#10.4)

Sources: [packages/docs/content/docs/deployment.mdx:6-120](), [docker-compose.yml:1-137](), [lib/persistence/bootstrap.ts:12-46](), [render-service/src/main.ts:1-46](), [Dockerfile:3-131]()

---

