<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/companion-pr-check.yml](.github/workflows/companion-pr-check.yml)
- [.github/workflows/docs-embeddings.yml](.github/workflows/docs-embeddings.yml)
- [.github/workflows/migrations.yml](.github/workflows/migrations.yml)
- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/publish-python-sdk.yml](.github/workflows/publish-python-sdk.yml)
- [.github/workflows/publish-ts-sdk.yml](.github/workflows/publish-ts-sdk.yml)
- [.github/workflows/test-build.yml](.github/workflows/test-build.yml)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/sim/next.config.ts](apps/sim/next.config.ts)
- [apps/sim/package.json](apps/sim/package.json)
- [bun.lock](bun.lock)
- [bunfig.toml](bunfig.toml)
- [docker-compose.local.yml](docker-compose.local.yml)
- [docker-compose.ollama.yml](docker-compose.ollama.yml)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [docker/app.Dockerfile](docker/app.Dockerfile)
- [docker/db.Dockerfile](docker/db.Dockerfile)
- [docker/realtime.Dockerfile](docker/realtime.Dockerfile)
- [package.json](package.json)
- [packages/emcn/package.json](packages/emcn/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/sim-setup/package.json](packages/sim-setup/package.json)
- [packages/testing/package.json](packages/testing/package.json)
- [scripts/check-native-typecheck.ts](scripts/check-native-typecheck.ts)

</details>



## Purpose and Scope

This document provides a high-level introduction to Sim Studio, an open-source AI agent workflow platform designed for building, orchestrating, and deploying automated agentic workforces [README.md:19-21](). It covers the platform's core capabilities, system architecture, and monorepo layout.

- For initial setup, running the application locally, and understanding the basic workflow creation process, see [Getting Started](#1.1).
- For Docker Compose, Kubernetes Helm charts, and VPS configuration details, see [Deployment Options](#1.2).
- For technical specifications of technologies like Next.js, React, PostgreSQL with `pgvector`, and Bun, see [Technology Stack](#1.3).

Sources: [README.md:19-21]()

## What is Sim Studio

Sim Studio is a unified workspace designed to visually orchestrate AI agents, tools, and Large Language Models (LLMs) [README.md:41-47](). Users construct workflows by connecting logic blocks and executing tasks via a web interface or desktop application [README.md:33-40](). 

The codebase is organized as a Turborepo monorepo separating deployable applications from shared domain packages [package.json:7-10]().

Sources: [README.md:33-47](), [package.json:7-10]()

## Core Capabilities

### Visual Workflow Design & Collaboration

Sim Studio provides an interactive visual canvas for drag-and-drop workflow authoring, enabling users to create complex AI agent workflows visually [README.md:41-47](). Real-time multi-user collaboration is powered by a dedicated Socket.IO-based realtime server running in the `apps/realtime` workspace [docker-compose.prod.yml:74-107]().

### AI Agent & Multi-Model Support

The platform integrates with every major LLM provider and supports local execution models such as Ollama [docker-compose.prod.yml:44](). Agents utilize a rich catalog of tools with integrations including Slack, Notion, HubSpot, Salesforce, various databases, and more [README.md:43-50](). Workflows can ingest files, knowledge bases, and structured table data to provide contextual AI [README.md:51-76]().

### Unified Workspace Surfaces

Beyond workflows, Sim Studio offers cohesive workspace features including:

- **Tables:** Structured tabular data managed within the platform, enabling agents to query internal data directly [README.md:55-60]().
- **Files:** A shared document repository accessible by both teams and AI agents [README.md:61-64]().
- **Knowledge:** Synced knowledge bases that act as persistent agent memory and searchable context [README.md:68-69]().
- **Desktop Application:** A native macOS application combining chat, workflow building, an embedded browser, and terminal capabilities for an integrated development and interaction experience [README.md:70-76]().

Sources: [README.md:43-76](), [docker-compose.prod.yml:44-107]()

## System Architecture Overview

Sim Studio's architecture is modular and scalable, composed of distinct services deployed typically as containers:

```mermaid
%% Title: Sim Studio Service Architecture Map
graph TB
    subgraph "Client Layer"
        Browser["Browser(apps/sim)"] -- "HTTP/HTTPS" --> Simstudio["simstudio(Next.js Web App)"]
        SocketClient["SocketClient"] -- "WebSocket" --> Realtime["realtime(Socket.IO Server)"]
    end
    
    subgraph "Application Layer"
        Simstudio -- "Connects to DATABASE_URL" --> DB["db(PostgreSQL)"]
        Realtime -- "Connects to REDIS_URL" --> Redis["redis(Redis)"]
        Simstudio -- "Uses INTERNAL_API_SECRET" --> Realtime
    end
    
    subgraph "Data Layer"
        DB -- "Vector search and relational data" --> Simstudio
        Redis -- "Pub/Sub Messaging" --> Realtime
        Migrations["migrations(db:migrate)"] -- "Schema migration" --> DB
    end
```

Key components include:

- **simstudio (`apps/sim`):** The main Next.js web application serving the user interface and API endpoints [apps/sim/package.json:1-40]().

- **realtime (`apps/realtime`):** The Socket.IO-based realtime collaboration server facilitating live multi-user editing sessions and pub/sub interactions [docker-compose.prod.yml:74-107]().

- **PostgreSQL Database:** Utilizes the `pgvector` extension to support relational data alongside efficient vector similarity search for embeddings [.github/workflows/test-build.yml:32-37]().

- **Redis:** Provides caching and Pub/Sub messaging functionality to support realtime updates and state synchronization [docker-compose.prod.yml:119-132]().

- **migrations:** A dedicated container for running versioned database migrations on startup, ensuring schema consistency [docker-compose.prod.yml:108-118]().

Sources: [docker-compose.prod.yml:2-138](), [apps/sim/package.json:1-40](), [.github/workflows/test-build.yml:32-37]()

## Codebase Organization (Monorepo)

The repository follows a Bun-managed Turborepo monorepo pattern logically separating deployable services from shared packages [package.json:1-10]():

```mermaid
%% Title: Monorepo Code Entity Mapping
graph LR
    subgraph "apps/"
        sim["sim(Next.js Web App)"] -- "Depends on" --> db_pkg["@sim/db(Database Package)"]
        realtime["realtime(Socket.IO Server)"] -- "Depends on" --> utils_pkg["@sim/utils(Utilities)"]
    end

    subgraph "packages/"
        db_pkg["@sim/db"] --> PostgreSQL["PostgreSQL Schema and Queries"]
        utils_pkg["@sim/utils"] --> realtime
        workflow_types["@sim/workflow-types"] --> sim
    end
```

Details:

- The `apps/` folder contains deployable applications like the frontend (`sim`), realtime server (`realtime`), and desktop app [bun.lock:46-164]().

- The `packages/` folder contains shared domain code, utilities, database access layers, workflow types, authorization, and logging utilities reusable across apps [README.md:33-40]().

- Dependency direction is strictly from apps to packages, enforcing modular decoupling and maintainability [package.json:7-10]().

Sources: [README.md:33-40](), [package.json:7-10](), [bun.lock:46-164]()

## Bridging Natural Language to Code: System-to-Code Entity Mapping

This section links high-level system concepts and user-facing features to their implementation in the codebase, facilitating developer orientation.

```mermaid
%% Title: Natural Language to Code Entity Mapping - App Layer
graph TD
    VisualBuilder["VisualWorkflowBuilderUI"] -->|Implemented in| WorkspacePage["apps/sim/next.config.ts"]
    RealtimeCollab["RealTimeCollaboration"] -->|SocketIOServer| RealtimeServer["apps/realtime/package.json"]
    DatabaseAccess["DatabaseAccessAndORM"] -->|DrizzleORM| PackageDb["packages/db/package.json"]
    AgentExecution["AIAgentExecution"] -->|DAGExecutorAndBlockExecutor| AppPackage["apps/sim/package.json"]
```

- The workflow canvas and editor configuration live in the frontend workspace app under `apps/sim/next.config.ts` [apps/sim/next.config.ts:1-23]().

- The realtime collaboration server handling multi-user websocket connections runs in `apps/realtime` [apps/realtime/package.json:1-30]().

- Database queries and schema definitions use Drizzle ORM configured in `packages/db` [packages/db/package.json:1-25]().

- The workflow execution engine's orchestration logic and dependencies reside in `apps/sim/package.json` [apps/sim/package.json:39-142]().

Sources: [apps/sim/next.config.ts:1-23](), [apps/realtime/package.json:1-30](), [packages/db/package.json:1-25](), [apps/sim/package.json:39-142]()

Another mapping relates deployed services and configuration files:

```mermaid
%% Title: Deployment Service to Code Mapping
graph LR
    SimstudioService["simstudioService"] -->|DockerImage| ComposeSim["docker-compose.prod.yml:simstudio"]
    RealtimeService["realtimeService"] -->|DockerImage| ComposeRealtime["docker-compose.prod.yml:realtime"]
    PostgresDB["PostgreSQLDB"] -->|Migrations| MigrationsImage["docker-compose.prod.yml:migrations"]
    RedisCache["RedisCache"] -->|PubSub| ComposeRedis["docker-compose.prod.yml:redis"]
```

This clarifies how runtime deployment components correspond to monorepo services and configurations.

Sources: [docker-compose.prod.yml:1-138](), [docker/app.Dockerfile:1-40]()

## Security and Compliance

Sim Studio enforces robust security best practices at multiple layers:

- **Sandboxed Execution:** User code and workflow scripts execute in isolated sandbox environments to prevent unauthorized access or resource misuse, detailed in `docker/app.Dockerfile` [docker/app.Dockerfile:1-149]().

- **Authentication & Authorization:** User identity, sessions, and permissions utilize Better Auth integrated into the app via environment-managed secrets [docker-compose.prod.yml:19-33]().

- **Container Hardening:** The Docker build process uses multi-stage builds to prune unnecessary build tools and secrets, reducing container attack surface [docker/app.Dockerfile:1-149]().

For operational details, security config, and setup, consult the child pages: For details on setup and workflow basics, see [Getting Started](#1.1); for Docker Compose, Kubernetes Helm charts, and VPS configuration, see [Deployment Options](#1.2); and for Next.js, React, and database stack specifications, see [Technology Stack](#1.3).

Sources: [docker-compose.prod.yml:19-33](), [docker/app.Dockerfile:1-149]()

---

This overview introduces Sim Studio as a scalable, secure, and extensible platform for building AI-powered automated workflows with rich multi-user collaboration and extensive integration capabilities. Deeper technical details and user guidance are available in the linked child pages.

# Links to Child Pages
- [Getting Started](#1.1) — Initial setup, local runs, and workflow basics.
- [Deployment Options](#1.2) — Docker Compose, Kubernetes Helm chart, VPS deployment.
- [Technology Stack](#1.3) — Next.js, React, PostgreSQL (pgvector), Socket.io, Trigger.dev, Bun, TypeScript.

---

Sources:  
[README.md:19-76](), [docker-compose.prod.yml:1-138](), [apps/sim/package.json:1-142](), [docker/app.Dockerfile:1-149](), [package.json:1-10]()

---

