<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 8 Database and Data Storage · fetched 2026-11-16 -->

# Database and Data Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/db.server.ts](apps/webapp/app/db.server.ts)
- [apps/webapp/app/eventLoopMonitor.server.ts](apps/webapp/app/eventLoopMonitor.server.ts)
- [apps/webapp/app/routes/metrics.ts](apps/webapp/app/routes/metrics.ts)
- [apps/webapp/app/utils/databaseMetrics.server.test.ts](apps/webapp/app/utils/databaseMetrics.server.test.ts)
- [apps/webapp/app/utils/databaseMetrics.server.ts](apps/webapp/app/utils/databaseMetrics.server.ts)
- [apps/webapp/app/utils/datasourceTagging.server.ts](apps/webapp/app/utils/datasourceTagging.server.ts)
- [apps/webapp/app/utils/prismaConnectionUrl.test.ts](apps/webapp/app/utils/prismaConnectionUrl.test.ts)
- [apps/webapp/app/utils/prismaConnectionUrl.ts](apps/webapp/app/utils/prismaConnectionUrl.ts)
- [apps/webapp/app/v3/dynamicFlushScheduler.server.ts](apps/webapp/app/v3/dynamicFlushScheduler.server.ts)
- [apps/webapp/app/v3/tracer.server.ts](apps/webapp/app/v3/tracer.server.ts)
- [apps/webapp/test/datasourceTagging.test.ts](apps/webapp/test/datasourceTagging.test.ts)
- [apps/webapp/test/dynamicFlushSchedulerMetrics.test.ts](apps/webapp/test/dynamicFlushSchedulerMetrics.test.ts)
- [apps/webapp/test/runOpsDbTopology.test.ts](apps/webapp/test/runOpsDbTopology.test.ts)

</details>



## Purpose and scope

This page introduces the platform’s multi-database storage architecture and how its storage layers fit into the wider system. It is a parent page: it summarizes PostgreSQL, ClickHouse, and Redis at a high level, details client management via Prisma and OpenTelemetry tagging, and links to child pages for implementation details.

**Sources:** [apps/webapp/app/db.server.ts:1-184](), [apps/webapp/app/utils/prismaConnectionUrl.ts:1-25](), [apps/webapp/app/utils/databaseMetrics.server.ts:60-148]()

## Architecture overview

Trigger.dev uses multiple storage systems rather than treating every kind of data as the same workload. PostgreSQL serves as the relational and transactional core, managed via Prisma clients and specialized query extensions (`[apps/webapp/app/db.server.ts:1-14]()`, `[apps/webapp/app/utils/datasourceTagging.server.ts:41-63]()`). ClickHouse handles high-throughput analytics and observability ingestion (such as trace spans and events via `DynamicFlushScheduler`), while Redis powers operational coordination, pub/sub, distributed locks, and execution queues.

**Sources:** [apps/webapp/app/db.server.ts:1-184](), [apps/webapp/app/v3/dynamicFlushScheduler.server.ts:27-113](), [apps/webapp/app/utils/datasourceTagging.server.ts:41-63]()

### Storage concepts mapped to code entities

This diagram links the natural-language storage roles to code entities visible in the codebase.

```mermaid
graph LR
    subgraph "Storage Roles"
        Relational["Relational platform data"]
        Analytics["Analytics and observability data"]
        Coordination["Operational coordination"]
    end

    subgraph "Code Entities"
        Schema["apps/webapp/app/db.server.ts"]
        Scheduler["DynamicFlushScheduler"]
        RunOps["RunOpsPrismaClient"]
    end

    subgraph "Storage Systems"
        Postgres["PostgreSQL datasource"]
        ClickHouse["ClickHouse Event Store"]
        RedisStore["Redis Coordinator"]
    end

    Relational --> Schema
    Schema --> Postgres
    Analytics --> Scheduler
    Scheduler --> ClickHouse
    Coordination --> RunOps
    RunOps --> Postgres
```

**Sources:** [apps/webapp/app/db.server.ts:1-184](), [apps/webapp/app/v3/dynamicFlushScheduler.server.ts:27-113]()

### Platform requests and persisted records

The transaction and database metric collection pipeline demonstrates how application requests interact with database services and client metric reporters.

```mermaid
sequenceDiagram
    participant Caller as "App Service"
    participant Transaction as "$transaction()"
    participant Client as "PrismaClient"
    participant Metrics as "collectDatabaseClientMetrics()"

    Caller->>Transaction: "Execute transactional block"
    Transaction->>Client: "Run transactional queries"
    Client-->>Transaction: "Result / Prisma Error"
    Transaction-->>Caller: "Committed data"
    Note over Metrics,Client: "Periodic polling of $metrics.json()"
    Metrics->>Client: "Query pool statistics & engine metrics"
    Client-->>Metrics: "NormalizedDatabaseMetrics"
```

**Sources:** [apps/webapp/app/db.server.ts:93-164](), [apps/webapp/app/utils/databaseMetrics.server.ts:134-148]()

## 8.1. Data Storage Architecture

The architecture separates relational application data, analytical data, and operational coordination across PostgreSQL, ClickHouse, and Redis. For the division of responsibilities, residency routing, and the replication services bridging storage layers, see [Data Storage Architecture](#8.1).

**Sources:** [apps/webapp/app/db.server.ts:1-184]()

## 8.2. Prisma Client Configuration

Prisma clients are configured with custom connection URL builders [apps/webapp/app/utils/prismaConnectionUrl.ts:10-25](), connection lifetime jitter [apps/webapp/app/utils/prismaConnectionUrl.ts:34-45](), and database metrics collectors registered via `registerDatabaseMetricsSource` [apps/webapp/app/utils/databaseMetrics.server.ts:60-62](). For connection pooling, replica reads, retries, and transaction behavior, see [Prisma Client Configuration](#8.2).

**Sources:** [apps/webapp/app/db.server.ts:1-184](), [apps/webapp/app/utils/prismaConnectionUrl.ts:1-55](), [apps/webapp/app/utils/databaseMetrics.server.ts:60-148]()

## 8.3. Run-Ops Database and Dual-Schema Architecture

Run operations are managed through dedicated clients like `RunOpsPrismaClient` [apps/webapp/app/db.server.ts:14-14]() with topology selectors and shard routing tested under `selectRunOpsTopology` [apps/webapp/test/runOpsDbTopology.test.ts:3-8](). For the run-ops database, residency classification, split-mode gating, and sharding, see [Run-Ops Database and Dual-Schema Architecture](#8.3).

**Sources:** [apps/webapp/app/db.server.ts:14-14](), [apps/webapp/test/runOpsDbTopology.test.ts:3-8]()

## 8.4. Organization, Project, and Environment Models

Relational models such as organizations and environments form the control plane metadata. For model fields and relationships across the relational schema, see [Organization, Project, and Environment Models](#8.4).

**Sources:** [apps/webapp/app/db.server.ts:1-184]()

## 8.5. Task and Run Models

Task and run records are part of the platform’s persistence model, coordinated via specialized transactional handlers like `$transaction` [apps/webapp/app/db.server.ts:93-164]() and database clients. For `BackgroundWorkerTask`, `TaskRun`, `TaskEvent`, and related models, see [Task and Run Models](#8.5).

**Sources:** [apps/webapp/app/db.server.ts:93-164]()

## 8.6. Deployment and Worker Models

Deployment workflows interact with Prisma models to track worker deployments and configuration states. For the deployment and worker model definitions and lifecycle, see [Deployment and Worker Models](#8.6).

**Sources:** [apps/webapp/app/db.server.ts:1-184]()

## 8.7. Database Migrations

Migrations maintain database schemas as the platform evolves, utilizing tools such as custom SQL indices and query performance monitoring [apps/webapp/app/db.server.ts:54-54](). For migration strategy, concurrent indexes, and Drizzle migrations, see [Database Migrations](#8.7).

**Sources:** [apps/webapp/app/db.server.ts:54-54]()

## 8.8. Redis Architecture

Redis provides operational primitives for distributed locks, queues, and caching. For queue, caching, locking, and cluster details, see [Redis Architecture](#8.8).

**Sources:** [apps/webapp/app/db.server.ts:1-184]()

## 8.9. ClickHouse and Analytics

ClickHouse stores high-volume event data and traces, flushed asynchronously via components like `DynamicFlushScheduler` [apps/webapp/app/v3/dynamicFlushScheduler.server.ts:27-113](). For table definitions, partitioning, retention policies, and query patterns, see [ClickHouse and Analytics](#8.9).

**Sources:** [apps/webapp/app/v3/dynamicFlushScheduler.server.ts:27-113]()

## 8.10. Worker Queue System

Worker queues connect execution workloads to operational coordination systems. For `redis-worker`, `ZodWorker`, worker catalog schemas, and recurring tasks, see [Worker Queue System](#8.10).

**Sources:** [apps/webapp/app/db.server.ts:1-184]()

---

