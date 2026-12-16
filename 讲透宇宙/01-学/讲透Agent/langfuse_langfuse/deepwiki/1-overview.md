<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/README.md](.agents/README.md)
- [.agents/config.json](.agents/config.json)
- [.cursor/Dockerfile](.cursor/Dockerfile)
- [.cursor/environment.json](.cursor/environment.json)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.github/readme-banner.png](.github/readme-banner.png)
- [.github/watch-demo.png](.github/watch-demo.png)
- [.gitignore](.gitignore)
- [README.cn.md](README.cn.md)
- [README.ja.md](README.ja.md)
- [README.kr.md](README.kr.md)
- [README.md](README.md)
- [ee/package.json](ee/package.json)
- [package.json](package.json)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/src/constants/VERSION.ts](packages/shared/src/constants/VERSION.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/agents/start-cursor-cloud.sh](scripts/agents/start-cursor-cloud.sh)
- [scripts/agents/start-cursor-cloud.test.sh](scripts/agents/start-cursor-cloud.test.sh)
- [scripts/agents/sync-agent-shims.mjs](scripts/agents/sync-agent-shims.mjs)
- [scripts/codex/setup.test.sh](scripts/codex/setup.test.sh)
- [scripts/postinstall.sh](scripts/postinstall.sh)
- [web/Dockerfile](web/Dockerfile)
- [web/package.json](web/package.json)
- [web/src/constants/VERSION.ts](web/src/constants/VERSION.ts)
- [web/src/features/telemetry/README.md](web/src/features/telemetry/README.md)
- [worker/Dockerfile](worker/Dockerfile)
- [worker/package.json](worker/package.json)
- [worker/src/constants/VERSION.ts](worker/src/constants/VERSION.ts)

</details>



Langfuse is an open-source Large Language Model (LLM) engineering platform designed to facilitate the collaborative development, observability, evaluation, and debugging of AI applications. It enables teams to transparently trace all LLM interactions and related application logic such as retrieval, embeddings, and agent actions. By centrally managing prompt versions and providing a flexible evaluation framework—including automated LLM-as-a-judge evaluations, manual labeling, and custom pipelines—Langfuse supports continuous improvement of complex AI systems. The platform also tracks operational metrics like latency and cost, enabling deep insights and troubleshooting. Langfuse is available both as a self-hosted solution and as Langfuse Cloud, and it is built atop the open-source ClickHouse database, optimized for high-throughput analytical event storage [README.md:62-66]().

This page offers a high-level introduction to Langfuse’s purpose and architecture. For detailed technical aspects, refer to the linked child pages:

- [System Architecture](#1.1) — Overview of the web and worker services, Rust-based AI gateway, data flows, and integrations with PostgreSQL, ClickHouse, Redis, and S3
- [Monorepo Structure](#1.2) — Layout of the pnpm workspace, key shared packages, developer tooling, and patching strategy
- [Technology Stack](#1.3) — Core technologies spanning frontend, backend, database, queueing, and observability tools
- [Native Rust Addon (@langfuse/native)](#1.4) — Overview of the `packages/native` napi-rs addon supporting ClickHouse Native encoding and UMAP/HDBSCAN topic clustering

---

## 1.1 System Architecture

Langfuse is architected for scalability and separation of concerns, splitting synchronous user-facing functionality from asynchronous background processing. It employs specialized data stores to balance transactional integrity and analytical performance.

### Main Components

#### Web Service (`web/`)
- Provides the user interface built with Next.js and React, exposing both REST and type-safe tRPC APIs for internal and external use [web/package.json:2-152]().
- Manages authentication and session state using NextAuth.js [web/package.json:146]().
- Interfaces primarily with PostgreSQL for metadata and configuration data, and with ClickHouse for querying large volumes of LLM observability events.

#### Worker Service (`worker/`)
- Runs as a Node.js background service executing CPU-intensive asynchronous tasks [worker/package.json:19-24]().
- Utilizes BullMQ backed by Redis for reliable job queue management covering ingestion, event propagation, evaluation execution, alerting, and batch export jobs [worker/package.json:66-77]().
- Responsible for validating, enriching, and processing event data flowing from ingestion APIs towards ClickHouse storage.
- Performs integration with AI providers optionally for evaluation runs.

#### AI Gateway (`ai-gateway/`)
- A standalone Rust-based proxy service designed for routing AI provider calls, managing credentials, and aggregating telemetry.
- Uses the Axum web framework to expose internal APIs for model resolution, telemetry capture, and provider connection management.
- Runs independently but integrates tightly with Langfuse's control plane in the web service.

#### Data Stores
- **PostgreSQL**: Relational OLTP database used for storing metadata including organizations, projects, users, datasets, evaluations, and configurations.
- **ClickHouse**: OLAP columnar database optimized for high-throughput ingestion and querying of event data such as traces, observations, scores, and sessions.
- **Redis**: In-memory key-value store used as the backend and broker for BullMQ queues, caching, and rate limiting [worker/package.json:77]().
- **S3-Compatible Blob Storage**: Persists raw event payloads and multi-modal attachments, accessed via AWS SDK clients to enable large-scale media and event storage.

### Architecture Diagram: Mapping Natural Language Concepts to Code Entities

Title: System Architecture and Code Entities
```mermaid
graph TB
    subgraph "External Clients"
        Sdk["Langfuse SDKs (Python, JS)"]
        Browser["Next.js React Client"]
    end

    subgraph "Web Service (web/)"
        NextStart["next start / next dev (web/package.json:15-21)"]
        RestApi["Public Ingestion API (/api/public/ingestion)"]
        TRPCApi["tRPC Router (web/src/server/trpc)"]
        Auth["NextAuth.js (web/package.json:146)"]
    end

    subgraph "Worker Service (worker/)"
        WorkerStart["Node Entrypoint (worker/src/index.ts)"]
        BullMQ["BullMQ Workers (worker/package.json:66)"]
    end

    subgraph "Data Stores & Services"
        Postgres["PostgreSQL (Prisma ORM: packages/shared/)"]
        ClickHouse["ClickHouse DB (ClickHouse client: packages/shared/)"]
        Redis["Redis (ioredis: worker/package.json:77)"]
        S3["S3 Storage (AWS SDK: pnpm-lock.yaml)"]
    end

    Sdk -->|"POST /api/public/ingestion"| RestApi
    Browser -->|"tRPC / Page Requests"| TRPCApi
    TRPCApi --> Auth

    RestApi --> S3
    RestApi --> Redis

    Redis --> BullMQ
    BullMQ --> ClickHouse
    BullMQ --> Postgres

    TRPCApi --> ClickHouse
    TRPCApi --> Postgres
```

Sources: [README.md:62-90](), [web/package.json:15-146](), [worker/package.json:19-77](), [packages/shared/package.json:1-174](), [pnpm-lock.yaml:21-23]()

For an in-depth explanation of the system architecture including detailed data flow and component interaction, see [System Architecture](#1.1).

---

## 1.2 Monorepo Structure

Langfuse is developed as a pnpm-managed monorepo coordinated by Turbo for efficient builds and development workflows [package.json:69](). This structure enables unified dependency management, strict type safety, and streamlined cross-package collaboration through workspace protocols [pnpm-workspace.yaml:1-7]().

### Key Packages and Roles

| Package          | Directory          | Description                                                                         |
|------------------|--------------------|-------------------------------------------------------------------------------------|
| `web/`           | `web/`             | Main Next.js web frontend with UI components and API routes [pnpm-workspace.yaml:3]() |
| `worker/`        | `worker/`          | Node.js background worker processing ingestion and background jobs [pnpm-workspace.yaml:4]() |
| `ai-gateway/`    | `ai-gateway/`      | Rust-based AI Gateway proxy service [pnpm-workspace.yaml:5]() |
| `@langfuse/shared` | `packages/shared/` | Shared codebase including Prisma schemas, ClickHouse clients, and domain utilities [pnpm-workspace.yaml:6]() |
| `ee/`            | `ee/`              | Enterprise edition features and extensions [pnpm-workspace.yaml:7]() |

Additional developer tooling is provided via packages for ESLint and TypeScript configuration. The repository also contains AI agent skill definitions under the `.agents/` directory and patches for npm packages within the `patches/` directory to manage dependency fixes transparently.

### Dependency Graph: Product Areas and Codebase Mapping

Title: Monorepo Workspace and Package Dependencies
```mermaid
graph LR
    subgraph "Workspace Applications"
        Web["web (web/package.json)"]
        Worker["worker (worker/package.json)"]
        Gateway["ai-gateway (ai-gateway)"]
    end

    subgraph "Workspace Packages"
        SharedCore["@langfuse/shared (packages/shared/package.json)"]
        EE["ee (ee/package.json)"]
    end

    subgraph "Tooling Configurations"
        ESLintConfig["@repo/eslint-config (packages/config-eslint)"]
        TSConfig["@repo/typescript-config"]
    end

    Web --> SharedCore
    Web --> EE
    Worker --> SharedCore
    EE --> SharedCore

    ESLintConfig --> TSConfig
    Web -.-> ESLintConfig
    Worker -.-> ESLintConfig
    SharedCore -.-> ESLintConfig
    EE -.-> ESLintConfig
```

Sources: [package.json:58-72](), [pnpm-workspace.yaml:1-7](), [web/package.json:2-159](), [worker/package.json:2-104](), [packages/shared/package.json:1-174]()

For full details on repository structure, workspace conventions, and developer workflows, see [Monorepo Structure](#1.2).

---

## 1.3 Technology Stack

Langfuse employs a modern tech stack optimized for full-stack TypeScript development and scalable processing, combined with a specialized Rust proxy service.

| Category        | Technologies & Versions                | Purpose / Description                                  |
|-----------------|-------------------------------------|-------------------------------------------------------|
| Runtime         | Node.js 24                          | Primary backend runtime [package.json:7-10]() |
| Frontend        | Next.js 16.4.2, React               | UI framework and component library [web/package.json:145]() |
| API Layer       | tRPC, REST (OpenAPI)                | Internal typed APIs and public REST endpoints [web/package.json:108-111]() |
| Queueing        | BullMQ 5.76.3, Redis                | Background job queue and caching [web/package.json:116](), [worker/package.json:77]() |
| Databases       | PostgreSQL (Prisma ORM), ClickHouse | Metadata storage and analytical event storage [worker/package.json:58-60]() |
| AI Gateway Proxy| Rust, Axum                         | Dedicated AI provider routing and telemetry proxy      |
| Build & Package | Turbo 2.11.9, pnpm 12.16.1           | Monorepo management and package installation [package.json:9,71]() |
| Observability   | OpenTelemetry, Datadog, Sentry, PostHog | Tracing, metrics, error reporting, analytics [web/package.json:67,103,151]() |

This stack supports the complex workflows involved in managing, tracing, evaluating, and debugging LLM-based applications at scale.

Sources: [package.json:7-124](), [web/package.json:37-159](), [worker/package.json:34-85](), [packages/shared/package.json:1-174]()

For a detailed breakdown of technologies across components, see [Technology Stack](#1.3).

---

## 1.4 Native Rust Addon (`@langfuse/native`)

Langfuse integrates a high-performance native Rust addon located in `packages/native` built using `napi-rs` [worker/package.json:39](). This addon provides critical performance primitives directly to the Node.js runtime:
- **Telemetry & Health Checks**: Native diagnostics and runtime metrics reporting.
- **ClickHouse Native Encoding**: Optimized serialization and encoding paths for high-throughput analytical event writes.
- **Topics Clustering**: UMAP and HDBSCAN clustering algorithms executed in native Rust code to group conversation traces efficiently during topic discovery background runs.

Sources: [worker/package.json:39](), [packages/shared/package.json:1-174]()

For comprehensive details on the build pipeline, target platform architecture, and source overlays, see [Native Rust Addon (@langfuse/native)](#1.4).

---

## Versioning and Release Process

Langfuse maintains consistent synchronized versions across its main packages to ensure compatibility and coordinated releases:

- The current release version is `v4.77.0`, reflected consistently in the core version constant files in `web/src/constants/VERSION.ts`, `worker/src/constants/VERSION.ts`, and `packages/shared/src/constants/VERSION.ts` [web/src/constants/VERSION.ts:1](), [worker/src/constants/VERSION.ts:1](), [packages/shared/src/constants/VERSION.ts:1]().
- Releases are automated using the `release-it` tool with the `@release-it/bumper` plugin, which updates the version references in shared constants and manifests [package.json:58-124]().
- The monorepo employs a `pnpm` patch strategy to manage fixes and overrides for third-party dependencies transparently during installation [pnpm-workspace.yaml:101-162]().

Sources: [web/src/constants/VERSION.ts:1](), [worker/src/constants/VERSION.ts:1](), [packages/shared/src/constants/VERSION.ts:1](), [package.json:58-124](), [pnpm-workspace.yaml:101-162]()

---

This overview serves as a starting point to understand Langfuse’s goals, core components, and architectural design. Please follow the links to child pages for deep dives into each subdomain.

---

