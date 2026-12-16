<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [.github/workflows/warm-ci-cache.yml](.github/workflows/warm-ci-cache.yml)
- [benchmark/EXPERIMENTS.md](benchmark/EXPERIMENTS.md)
- [benchmark/k8s-sandbox.yaml](benchmark/k8s-sandbox.yaml)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [brain/knowledge/engineering/ci-pipeline.md](brain/knowledge/engineering/ci-pipeline.md)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/install/architecture/benchmark.mdx](docs/install/architecture/benchmark.mdx)
- [docs/install/architecture/latency.mdx](docs/install/architecture/latency.mdx)
- [docs/install/configure-operate/production-setup.mdx](docs/install/configure-operate/production-setup.mdx)
- [docs/install/configure-operate/separate-workers.mdx](docs/install/configure-operate/separate-workers.mdx)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [docs/resources/diagrams/worker-scaling.html](docs/resources/diagrams/worker-scaling.html)
- [docs/resources/diagrams/worker-scaling.png](docs/resources/diagrams/worker-scaling.png)
- [package.json](package.json)
- [packages/cli/.eslintrc.json](packages/cli/.eslintrc.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/commands/benchmark.spec.ts](packages/cli/src/lib/commands/benchmark.spec.ts)
- [packages/cli/src/lib/commands/benchmark.ts](packages/cli/src/lib/commands/benchmark.ts)
- [packages/cli/src/lib/commands/build-piece.ts](packages/cli/src/lib/commands/build-piece.ts)
- [packages/cli/src/lib/commands/create-action.ts](packages/cli/src/lib/commands/create-action.ts)
- [packages/cli/src/lib/commands/create-piece.ts](packages/cli/src/lib/commands/create-piece.ts)
- [packages/cli/src/lib/commands/create-trigger.ts](packages/cli/src/lib/commands/create-trigger.ts)
- [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts](packages/cli/src/lib/commands/generate-translation-file-for-piece.ts)
- [packages/cli/src/lib/commands/publish-piece.ts](packages/cli/src/lib/commands/publish-piece.ts)
- [packages/cli/src/lib/commands/sync-pieces.ts](packages/cli/src/lib/commands/sync-pieces.ts)
- [packages/cli/src/lib/utils/files.ts](packages/cli/src/lib/utils/files.ts)
- [packages/cli/src/lib/utils/piece-utils.ts](packages/cli/src/lib/utils/piece-utils.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/cli/tsconfig.spec.json](packages/cli/tsconfig.spec.json)
- [packages/core/shared/src/lib/core/health/index.ts](packages/core/shared/src/lib/core/health/index.ts)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/server/api/src/app/health/health.module.ts](packages/server/api/src/app/health/health.module.ts)
- [packages/server/api/src/app/health/health.service.ts](packages/server/api/src/app/health/health.service.ts)
- [packages/server/api/src/app/helper/app-machine-cache.ts](packages/server/api/src/app/helper/app-machine-cache.ts)
- [packages/server/api/src/app/server.ts](packages/server/api/src/app/server.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx](packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx)
- [packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx](packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx)
- [packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx](packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tools/scripts/utils/publish-npm-package.ts](tools/scripts/utils/publish-npm-package.ts)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This document provides a technical overview of the Activepieces system architecture, detailing core components, service interactions, and data flow. As a parent page, it introduces high-level concepts and points to detailed child pages for deeper exploration.

## Monorepo Architecture Overview

Activepieces is organized as a Bun/Turborepo workspace where frontend, backend, workers, execution engine, and pieces are decoupled into separate packages [package.json:4](), [package.json:104](). 

**Code Entity Bridge: Service Communication Architecture**
```mermaid
flowchart TD
    subgraph "Frontend Layer"
        Browser["Browser"] --> ReactUI["web<br/>packages/web"]
    end
    
    subgraph "API Server Packages"
        ReactUI --> ServerAPI["api<br/>packages/server/api<br/>setupServer()"]
        ServerAPI --> RedisQueue["BullMQ<br/>Redis-backed Queue"]
        RedisQueue --> ServerWorker["worker<br/>packages/server/worker"]
        ServerWorker --> Engine["@activepieces/engine<br/>packages/server/engine<br/>main.ts"]
    end
    
    subgraph "Data Persistence Layer"
        ServerAPI --> PostgreSQL["PostgreSQL<br/>pgvector DB"]
        ServerAPI --> Redis["Redis Cache<br/>database-connection.ts"]
        Engine --> FileStorage["File Service<br/>Local/S3"]
    end
    
    subgraph "Integration Layer"
        Engine --> PiecesFramework["@activepieces/pieces-framework"]
        PiecesFramework --> CommunityPieces["Community Pieces<br/>packages/pieces/community"]
    end
```

The workspace layout and package categorization are detailed in [Monorepo Structure and Package Organization](#2.1).

Sources: [package.json:4-136](), [tsconfig.base.json:19-26]()

## Service Interactions and Data Flow

The API server (`packages/server/api`) handles client requests, authentication, and job dispatching. When events or schedules trigger a flow, a `FlowRun` is created and pushed to BullMQ.

1. **Ingestion**: Webhooks are ingested by Fastify endpoints [packages/server/api/src/app/server.ts:33-50](), which initialize run tasks.
2. **Queueing**: Tasks are dispatched through Redis-backed queues to worker instances.
3. **Execution**: The `worker` package picks up jobs and invokes the execution engine [tsconfig.base.json:26]().

For queue mechanics, worker machine registration, and distributed locking, see [Queue and Worker Architecture](#2.4).

Sources: [packages/server/api/src/app/server.ts:33-67](), [docker-compose.yml:1-31]()

## Data Persistence Layer

Activepieces utilizes TypeORM to support multiple database adapters, primarily PostgreSQL (with `pgvector` support for AI workloads) and SQLite for lightweight instances [docker-compose.yml:33]().

* **Entities**: Core records such as `Platform`, `Project`, `Flow`, `FlowVersion`, `FlowRun`, and `User` are mapped via TypeORM.
* **Redis**: Used for high-throughput caching, session storage, and BullMQ job scheduling [docker-compose.yml:45-52]().

For schema definitions, relationships, and migration workflows, see [Data Model and Entities](#2.3).

Sources: [docker-compose.yml:33-52]()

## Flow Execution Engine

The engine package is responsible for running individual steps, resolving formulas, and handling branching, loops, and piece actions inside an isolated sandbox.

**Code Entity Bridge: Engine Execution Flow**
```mermaid
flowchart TD
    subgraph "packages/server/engine"
        Entry["main.ts<br/>execute()"] --> Handler["FlowExecutor"]
        Handler --> StepExec["StepExecutor"]
        
        StepExec --> Piece["PieceExecutor"]
        StepExec --> Code["CodeExecutor<br/>isolated-vm"]
        StepExec --> Control["Branch/Loop/Router"]
    end
    
    subgraph "packages/server/api"
        API["flowRunService"] --> Queue["flowRunsQueue.add()"]
    end
    
    Queue --> Worker["Worker Service<br/>packages/server/worker"]
    Worker --> Entry
```

For details on isolated-vm sandboxing, step error handling, and retry mechanisms, see [Flow Execution Engine](#2.2).

Sources: [tsconfig.base.json:26](), [packages/server/worker/package.json:13-44](), [package.json:7-18]()

## Containerization and Deployment

Activepieces provides a modular container architecture via multi-stage Docker builds and `docker-compose` setups. Containers distinguish roles through environment flags like `AP_CONTAINER_TYPE=APP` or `AP_CONTAINER_TYPE=WORKER` [docker-compose.yml:1-57]().

* **Application Container**: Runs the Fastify API server and web UI assets [packages/server/api/src/app/server.ts:33-120]().
* **Worker Containers**: Scaled horizontally to execute asynchronous automation runs [docker-compose.yml:18-31]().

For configuration details, Helm charts, and cloud deployment guides, see [Containerization and Deployment](#2.5).

Sources: [docker-compose.yml:1-57](), [packages/server/api/src/app/server.ts:33-146]()

---

