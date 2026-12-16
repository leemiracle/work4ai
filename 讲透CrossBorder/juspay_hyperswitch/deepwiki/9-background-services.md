<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 9 Background Services · fetched 2026-11-17 -->

# Background Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/drainer/src/errors.rs](crates/drainer/src/errors.rs)
- [crates/drainer/src/handler.rs](crates/drainer/src/handler.rs)
- [crates/drainer/src/lib.rs](crates/drainer/src/lib.rs)
- [crates/drainer/src/main.rs](crates/drainer/src/main.rs)
- [crates/drainer/src/metrics.rs](crates/drainer/src/metrics.rs)
- [crates/drainer/src/query.rs](crates/drainer/src/query.rs)
- [crates/drainer/src/services.rs](crates/drainer/src/services.rs)
- [crates/drainer/src/settings.rs](crates/drainer/src/settings.rs)
- [crates/drainer/src/stream.rs](crates/drainer/src/stream.rs)
- [crates/drainer/src/types.rs](crates/drainer/src/types.rs)
- [crates/drainer/src/utils.rs](crates/drainer/src/utils.rs)
- [crates/router/src/bin/router.rs](crates/router/src/bin/router.rs)
- [crates/router/src/bin/scheduler.rs](crates/router/src/bin/scheduler.rs)
- [crates/router/src/routes/metrics.rs](crates/router/src/routes/metrics.rs)
- [crates/router/src/workflows.rs](crates/router/src/workflows.rs)
- [crates/router_env/src/metrics.rs](crates/router_env/src/metrics.rs)
- [crates/storage_impl/src/config.rs](crates/storage_impl/src/config.rs)
- [crates/storage_impl/src/database/store.rs](crates/storage_impl/src/database/store.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the background processing services running alongside the main HyperSwitch router application. These services handle asynchronous processing, reliable data synchronization, and event streaming tasks offloaded from the primary request-response path to ensure transaction responsiveness and operational resilience.

HyperSwitch leverages specialized background workers—specifically the scheduler, drainer, and event streaming/telemetry components—to execute deferred tasks, manage retries, and propagate metrics.

Sources: [crates/router/src/bin/scheduler.rs:31-132](), [crates/drainer/src/main.rs:7-72](), [crates/router/src/bin/router.rs:86-90]()

---

## Overview of Background Services

The background processing ecosystem in HyperSwitch organizes itself around three main architectural pillars:

| Service Category | Purpose | Primary Persistence Layer |
|---|---|---|
| **Scheduler Service** | Asynchronous job execution, workflow retries, and delayed tasks | Redis Streams + PostgreSQL (`process_tracker`) |
| **Analytics & Event Streaming** | Real-time event publishing, telemetry collection, and metrics tracking | Kafka / ClickHouse / OpenSearch |
| **Drainer Service** | Synchronizing high-throughput data from Redis KV to PostgreSQL | Redis KV + PostgreSQL |

These services run as independent binary targets or background loops alongside the core router instance (`crates/router/src/bin/router.rs:86-90]`).

Sources: [crates/router/src/bin/scheduler.rs:31-132](), [crates/drainer/src/main.rs:7-72](), [crates/router/src/bin/router.rs:36-92]()

---

## Scheduler Service Architecture

The Scheduler Service orchestrates background workflows using **Redis Streams** for job queueing and **PostgreSQL** (`process_tracker` table) for reliable state management [crates/router/src/bin/scheduler.rs:6-6](). At startup, `main()` initializes the application state, binds health check routes via `start_web_server()`, and starts the scheduler loop based on the `SCHEDULER_FLOW` environment variable [crates/router/src/bin/scheduler.rs:31-134]().

Workflows such as payment synchronization, revenue recovery, and outgoing webhook retries are defined as modular tasks within the `workflows` module [crates/router/src/workflows.rs:1-39](). For comprehensive coverage of scheduler architecture, consumer/producer loops, and job workflows, refer to the child page: [Scheduler Service](#9.1).

### Title: Scheduler Service Component Mapping
```mermaid
graph TB
    subgraph "Scheduler Bin [crates/router/src/bin/scheduler.rs]"
        MAIN["main()"] --> SS["start_scheduler()"]
        MAIN --> WS["start_web_server()"]
    end

    subgraph "Workflow Registry [crates/router/src/workflows.rs]"
        WMOD["workflows module"] --> WORKFLOWS["ProcessTrackerWorkflows"]
    end

    subgraph "Storage Entities"
        DB[("PostgreSQL: process_tracker")]
        REDIS[("Redis Streams")]
    end

    SS --> DB
    SS -.-> REDIS
    MAIN --> SF["SCHEDULER_FLOW Env Variable"]
```

Sources: [crates/router/src/bin/scheduler.rs:31-138](), [crates/router/src/workflows.rs:1-39]()

---

## Analytics & Event Streaming

Analytics and event streaming pipelines capture telemetry, request logs, and business metrics, propagating them to external data stores and monitoring platforms. Telemetry is centrally configured during application startup via `router_env::setup()`, initializing OpenTelemetry and logging handlers [crates/router/src/bin/router.rs:36-56](). 

Background metric collectors and custom meters defined via macros in `router_env::metrics` track API latencies, payment operations, and microservice call durations [crates/router/src/routes/metrics.rs:1-36](), [crates/router_env/src/metrics.rs:1-53](). For deep dives into the Kafka/ClickHouse streaming pipeline and OpenSearch logging, see the child page: [Analytics & Event Streaming](#9.2).

### Title: Analytics and Telemetry Architecture
```mermaid
graph LR
    subgraph "Router Entry [crates/router/src/bin/router.rs]"
        RMAIN["main()"] --> SETUP["router_env::setup()"]
    end

    subgraph "Metrics Definition [crates/router/src/routes/metrics.rs]"
        METRICS["routes::metrics"] --> METER["GLOBAL_METER"]
    end

    subgraph "Telemetry Core [crates/router_env/src/metrics.rs]"
        MACRO["counter_metric! / histogram_metric_f64!"] --> OTEL["OpenTelemetry"]
    end

    SETUP --> OTEL
    METER --> MACRO
```

Sources: [crates/router/src/bin/router.rs:36-56](), [crates/router/src/routes/metrics.rs:1-36](), [crates/router_env/src/metrics.rs:1-53]()

---

## Drainer Service

The Drainer Service provides an asynchronous bridging mechanism that moves serialized query entries from the **Redis KV stream** into **PostgreSQL** for permanent storage [crates/drainer/src/utils.rs:42-55](). The entry point in `crates/drainer/src/main.rs` initializes tenant stores, spawns an Actix-web health server via `start_web_server()`, and launches the drainer processing loop using `start_drainer()` [crates/drainer/src/main.rs:7-72]().

The core processing logic is managed by `handler::Handler`, which reads stream data, deserializes queries, executes them against PostgreSQL, and tracks operational counters through `DRAINER_METER` [crates/drainer/src/lib.rs:33-61](), [crates/drainer/src/metrics.rs:1-21](). For detailed configuration, tenant isolation, and health checking procedures, see the child page: [Drainer Service](#9.3).

### Title: Drainer Service Component Mapping
```mermaid
graph TD
    subgraph "Drainer Binary [crates/drainer/src/main.rs]"
        DMAIN["main()"] --> DCONF["Settings::with_config_path()"]
        DMAIN --> DSTORES["services::Store::new()"]
        DMAIN --> DWEB["start_web_server()"]
        DMAIN --> DSTART["start_drainer()"]
    end

    subgraph "Drainer Core [crates/drainer/src/lib.rs]"
        DSTART --> HANDLER["handler::Handler::from_conf()"]
        HANDLER --> SPAWN["Handler::spawn()"]
    end

    subgraph "Data Storage & Metrics"
        REDISSTR[("Redis Stream")] --> HANDLER
        HANDLER --> PGDB[("PostgreSQL Database")]
        HANDLER --> METRICS["drainer::metrics::DRAINER_METER"]
    end

    DCONF --> DSTORES
    DSTORES --> DSTART
```

Sources: [crates/drainer/src/main.rs:7-72](), [crates/drainer/src/lib.rs:33-61](), [crates/drainer/src/settings.rs:31-64](), [crates/drainer/src/services.rs:37-57](), [crates/drainer/src/metrics.rs:1-21]()

---

## Scoping & Child Pages

This page serves as a parent overview for HyperSwitch background services. For comprehensive technical specifications, refer to the respective child pages:

- **[Scheduler Service](#9.1)** — Detailed architecture of the scheduler, consumer/producer flows, process tracker integration, and job workflows.
- **[Analytics & Event Streaming](#9.2)** — Comprehensive documentation of the analytics pipeline, ClickHouse/Kafka streaming, OpenSearch integration, and monitoring.
- **[Drainer Service](#9.3)** — In-depth explanation of the drainer service moving data from Redis KV to PostgreSQL, configuration, and health checks.

Sources: [crates/router/src/bin/scheduler.rs:31-132](), [crates/drainer/src/main.rs:7-72]()

---

