<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.claude/rules/server-apps.md](.claude/rules/server-apps.md)
- [.cursor/mcp.json](.cursor/mcp.json)
- [.server-changes/README.md](.server-changes/README.md)
- [CHANGESETS.md](CHANGESETS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [apps/webapp/README.md](apps/webapp/README.md)
- [apps/webapp/app/components/StaleAssetRecovery.test.ts](apps/webapp/app/components/StaleAssetRecovery.test.ts)
- [apps/webapp/app/components/StaleAssetRecovery.tsx](apps/webapp/app/components/StaleAssetRecovery.tsx)
- [apps/webapp/app/entry.server.tsx](apps/webapp/app/entry.server.tsx)
- [apps/webapp/app/root.tsx](apps/webapp/app/root.tsx)
- [apps/webapp/app/routes/api.v1.errors.$errorId.ignore.ts](apps/webapp/app/routes/api.v1.errors.$errorId.ignore.ts)
- [apps/webapp/app/routes/api.v1.errors.$errorId.resolve.ts](apps/webapp/app/routes/api.v1.errors.$errorId.resolve.ts)
- [apps/webapp/app/routes/api.v1.errors.$errorId.unresolve.ts](apps/webapp/app/routes/api.v1.errors.$errorId.unresolve.ts)
- [apps/webapp/app/v3/handleWebsockets.server.ts](apps/webapp/app/v3/handleWebsockets.server.ts)
- [apps/webapp/app/v3/services/verifyDeploymentImage.server.ts](apps/webapp/app/v3/services/verifyDeploymentImage.server.ts)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/server.ts](apps/webapp/server.ts)
- [apps/webapp/test/verifyDeploymentImage.test.ts](apps/webapp/test/verifyDeploymentImage.test.ts)
- [docs/github-repo.mdx](docs/github-repo.mdx)
- [docs/guides/example-projects/batch-llm-evaluator.mdx](docs/guides/example-projects/batch-llm-evaluator.mdx)
- [docs/guides/example-projects/realtime-fal-ai.mdx](docs/guides/example-projects/realtime-fal-ai.mdx)
- [docs/guides/examples/fal-ai-image-to-cartoon.mdx](docs/guides/examples/fal-ai-image-to-cartoon.mdx)
- [docs/guides/examples/fal-ai-realtime.mdx](docs/guides/examples/fal-ai-realtime.mdx)
- [docs/guides/examples/scrape-hacker-news.mdx](docs/guides/examples/scrape-hacker-news.mdx)
- [docs/images/intro-ai.jpg](docs/images/intro-ai.jpg)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/quick-start.mdx](docs/quick-start.mdx)
- [docs/snippets/agent-setup-prompt.mdx](docs/snippets/agent-setup-prompt.mdx)
- [docs/snippets/web-scraping-warning.mdx](docs/snippets/web-scraping-warning.mdx)
- [docs/video-walkthrough.mdx](docs/video-walkthrough.mdx)
- [package.json](package.json)
- [packages/cli-v3/README.md](packages/cli-v3/README.md)
- [packages/core/LICENSE](packages/core/LICENSE)
- [packages/trigger-sdk/README.md](packages/trigger-sdk/README.md)
- [patches/@changesets__assemble-release-plan@5.2.4.patch](patches/@changesets__assemble-release-plan@5.2.4.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Trigger.dev is an open-source distributed task execution platform designed for building reliable AI workflows and background jobs in TypeScript [README.md:21-27](). The platform enables developers to execute long-running tasks with no timeouts, durable retries, and comprehensive observability over elastic, scalable infrastructure [README.md:29-40]().

This page provides a high-level introduction to the Trigger.dev platform, covering core system concepts, architecture, and monorepo organization. For detailed definitions of fundamental terminology such as tasks, runs, environments, workers, queues, waitpoints, checkpoints, and spans, see [Key Concepts](#1.1). For an exhaustive breakdown of the high-level distributed architecture detailing interactions between `apps/webapp`, `apps/supervisor`, providers, and workers, see [System Architecture](#1.2).

Sources:
- [README.md:21-40]()

---

## Core Concepts

Trigger.dev models its execution engine around several core abstractions that map directly to SDK APIs, database models, and internal orchestration components.

| Concept         | Description                                                                                     | Key Code Entities / Symbols                                      |
|-----------------|-------------------------------------------------------------------------------------------------|-----------------------------------------------------------------|
| **Task**        | A unit of asynchronous work defined via the `task()` SDK function, identified by a unique ID [README.md:73-85](). | `task()` function [README.md:73-85]()                           |
| **Run**         | A single execution instance of a Task, maintaining payload data, execution state, and lifecycle. | `TaskRun` model, `TaskRunProcess` [apps/webapp/package.json:127]() |
| **Environment** | Execution context such as DEV, PREVIEW, STAGING, or PROD, influencing runtime behavior and configuration. | `RuntimeEnvironment` [apps/webapp/app/root.tsx:142]()            |
| **Worker**      | A process or container responsible for executing tasks, orchestrated by the supervisor.         | `BackgroundWorker`, `TaskRunProcess` [apps/webapp/package.json:132]() |
| **Queue**       | FIFO queues used to schedule and coordinate task runs, supporting concurrency and fairness.     | `FairQueue`, `BatchQueue` [apps/webapp/package.json:65]()       |
| **Waitpoint**   | Pause points within task execution to delay progression, enabling human-in-the-loop flows or timed waits [README.md:35](). | Waitpoint routes and mechanisms [apps/webapp/app/routes/engine.v1.runs.$runFriendlyId.wait.duration.ts:1]() |
| **Checkpoint**  | Snapshots capturing the state of a task run, allowing resumption after interruptions or failures [README.md:58](). | Checkpoint system [README.md:58]()                               |
| **Span**        | Tracing unit from OpenTelemetry providing visibility into execution segments for monitoring and debugging. | `SpanPresenter` [apps/webapp/package.json:77]()                  |

For a detailed exploration of these terms and their state machine semantics, see [Key Concepts](#1.1).

Sources:  
- [README.md:29-67]()  
- [README.md:73-85]()  
- [apps/webapp/app/root.tsx:142]()  
- [apps/webapp/package.json:65-132]()  
- [apps/webapp/app/routes/engine.v1.runs.$runFriendlyId.wait.duration.ts:1]()

---

## High-Level System Architecture

The architecture of Trigger.dev is a distributed system consisting of developer tools, a control plane (`apps/webapp`), orchestration supervisors (`apps/supervisor`), execution workers, and a multi-database persistence tier [README.md:56]().

### Diagram: System Architecture Data Flow
```mermaid
graph TB
    subgraph "DeveloperInterface"
        SDK[""@trigger.dev/sdk""]
        CLI[""packages/cli-v3""]
    end

    subgraph "ControlPlane"
        RemixApp[""apps/webapp/server.ts""]
        RunEngine[""@internal/run-engine""]
        WebhookEngine[""apps/webapp/app/entry.server.tsx""]
    end

    subgraph "OrchestrationSupervisor"
        Supervisor[""apps/supervisor""]
        Compute[""@internal/compute""]
    end

    subgraph "ExecutionEnvironment"
        Worker[""TaskRunProcess""]
    end

    subgraph "DataStorageLayer"
        PostgreSQL[""@trigger.dev/database""]
        RunOpsDB[""@internal/run-ops-database""]
        ClickHouse[""@clickhouse/client-common""]
        Redis[""@internal/redis""]
        S2[""@s2-dev/streamstore""]
    end

    SDK --> RemixApp
    CLI --> RemixApp

    RemixApp --> RunEngine
    RemixApp --> WebhookEngine
    RunEngine --> Supervisor

    Supervisor --> Compute
    Compute --> Worker

    Worker --> RemixApp
    Worker --> S2

    RunEngine --> PostgreSQL
    RunEngine --> RunOpsDB
    RunEngine --> Redis
    RemixApp --> ClickHouse
    RemixApp --> S2
```

Sources:  
- [apps/webapp/package.json:57-72]()  
- [apps/webapp/app/entry.server.tsx:55-56]()  
- [apps/supervisor/package.json:30-33]()  
- [pnpm-lock.yaml:71-73]()  

- Developer SDK and CLI tools (`@trigger.dev/sdk`, `packages/cli-v3`) communicate directly with the control plane [README.md:43-47]().
- The control plane (`apps/webapp`) hosts the Remix server managing requests, run orchestration, and telemetry ingestion through `RunEngine` [apps/webapp/package.json:65-72]().
- The supervisor (`apps/supervisor`) provisions task execution containers via Docker or Kubernetes [apps/supervisor/package.json:32]().
- Persistent storage relies on PostgreSQL (metadata), `run-ops-db` (high-scale execution state), Redis (queues & locks), and ClickHouse (analytics).

For full details on communication protocols and workload management, see [System Architecture](#1.2).

Sources:  
- [apps/webapp/package.json:57-72]()  
- [apps/webapp/app/entry.server.tsx:55-56]()  
- [apps/supervisor/package.json:30-33]()  
- [pnpm-lock.yaml:71-73]()  

---

## Monorepo Organization

Trigger.dev uses a `pnpm` workspace monorepo managed via Turborepo to coordinate tasks, builds, and dependencies [package.json:4-11]().

### Diagram: Workspace Package Hierarchy
```mermaid
graph LR
    Root[""triggerdotdev Workspace""]

    Apps[""apps/*""]
    Packages[""packages/*""]
    Internal[""internal-packages/*""]

    Root --> Apps
    Root --> Packages
    Root --> Internal

    Apps --> Webapp[""apps/webapp""]
    Apps --> Supervisor[""apps/supervisor""]

    Packages --> SDK[""@trigger.dev/sdk""]
    Packages --> Core[""@trigger.dev/core""]

    Internal --> Database[""@trigger.dev/database""]
    Internal --> RunEnginePkg[""@internal/run-engine""]
    Internal --> RunOpsDB[""@internal/run-ops-database""]
    Internal --> RedisPkg[""@internal/redis""]
```

Sources:  
- [package.json:4-8]()  
- [turbo.json:3-84]()  

### Package Categories and Purposes

| Category           | Path                | Purpose                         | Example Packages/Apps              |
|--------------------|---------------------|--------------------------------|----------------------------------|
| **Applications**    | `apps/*`            | Deployable services and servers | `webapp`, `supervisor`            |
| **Public Packages** | `packages/*`        | Published SDKs and libraries     | `@trigger.dev/sdk`, `@trigger.dev/core` |
| **Internal Packages** | `internal-packages/*` | Core platform shared logic       | `@internal/run-engine`, `@internal/run-store` |

- **Webapp** (`apps/webapp`) runs the user dashboard, API, and event collectors [apps/webapp/package.json:109-141]().
- **Supervisor** (`apps/supervisor`) manages container execution environments using container runtimes [apps/supervisor/package.json:32]().
- Core shared packages (`internal-packages/*`) encapsulate execution engines, queue primitives, and data models [package.json:4-8]().

Sources:  
- [package.json:4-8]()  
- [turbo.json:3-84]()  
- [apps/webapp/package.json:57-141]()  

---

## Storage Architecture

Trigger.dev segregates storage responsibilities across multiple databases to balance high-throughput transactional states, metadata management, and analytical queries:

| Storage System | Role                                         | Package / Service                      |
|----------------|----------------------------------------------|--------------------------------------|
| **PostgreSQL** | Main relational store: orgs, projects, runs metadata | `@trigger.dev/database` [apps/webapp/package.json:127]() |
| **Run-Ops DB** | Dedicated high-scale store for run operations and state | `@internal/run-ops-database` [apps/webapp/package.json:66]() |
| **Redis**      | Queues, distributed locks, caching, transient states | `@internal/redis` [apps/webapp/package.json:64]() |
| **ClickHouse** | Columnar storage for tracing, logs, and telemetry analytics | `@clickhouse/client-common` [pnpm-lock.yaml:71-73]() |

Sources:  
- [README.md:21-67]()  
- [apps/webapp/app/entry.server.tsx:10-56]()  
- [apps/webapp/package.json:57-71]()  
- [package.json:74-92]()  

---

For comprehensive details on terminology, architecture, and internals, refer to the child pages:  
- [Key Concepts](#1.1)  
- [System Architecture](#1.2)

---

