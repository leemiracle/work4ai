<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 7 Infrastructure and Cross-Cutting Concerns · fetched 2026-11-19 -->

# Infrastructure and Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/constants.go](common/constants.go)
- [common/util.go](common/util.go)
- [common/util_test.go](common/util_test.go)

</details>



This page documents the shared infrastructure components and cross-cutting concerns that all Temporal services depend on. These systems provide foundational capabilities including dynamic configuration, metrics collection, service lifecycle management, RPC infrastructure with interceptors, dependency injection, and task scheduling.

## Overview

Cross-cutting concerns are infrastructure components that span all services in the Temporal cluster. Rather than being duplicated in each service, these capabilities are implemented once and reused through common patterns. The main categories are:

- **Dynamic Configuration**: Runtime-tunable parameters without service restarts.
- **Metrics and Observability**: Instrumentation, monitoring, and runtime metrics using Tally or OpenTelemetry.
- **Service Lifecycle**: Startup, shutdown, and health checks managed via Uber FX.
- **RPC Infrastructure**: gRPC setup, interceptors, and service-to-service communication.
- **Dependency Injection**: Uber FX-based component wiring and lifecycle management.
- **Task Scheduling**: Abstractions for prioritized and sequential task execution.

### Service Infrastructure Dependencies Diagram
```mermaid
graph TB
    subgraph "Service Layer"
        Frontend["Frontend Service"]
        History["History Service"]
        Matching["Matching Service"]
        Worker["Worker Service"]
    end
    
    subgraph "Cross-Cutting Infrastructure"
        DynConfig["dynamicconfig.Collection"]
        Metrics["metrics.Handler"]
        Lifecycle["fx.Lifecycle Hooks"]
        RPC["gRPC Interceptors and Server Options"]
        DI["Uber FX Modules"]
        Sched["common/tasks Task Schedulers"]
    end
    
    subgraph "Supporting Systems"
        ConfigStore["Config Store (File/DB/API)"]
        MetricsBackend["Metrics Backend (StatsD/Prometheus)"]
        OTel["OpenTelemetry SDK"]
    end
    
    Frontend --> DynConfig
    Frontend --> Metrics
    Frontend --> Lifecycle
    Frontend --> RPC
    Frontend --> DI
    
    History --> DynConfig
    History --> Metrics
    History --> Lifecycle
    History --> RPC
    History --> DI
    History --> Sched
    
    Matching --> DynConfig
    Matching --> Metrics
    Matching --> Lifecycle
    Matching --> RPC
    Matching --> DI
    
    Worker --> DynConfig
    Worker --> Metrics
    Worker --> Lifecycle
    Worker --> RPC
    Worker --> DI
    
    DynConfig -.-> ConfigStore
    Metrics -.-> MetricsBackend
    Metrics -.-> OTel
```

Sources: [common/dynamicconfig/collection.go:31-51](), [common/metrics/config.go:18-27](), [common/metrics/otel_metrics_handler.go:17-41]()

---

## Dynamic Configuration System

Dynamic configuration enables Temporal to adjust operational parameters at runtime without the need for service restarts. This is critical for tuning and operational agility in a distributed environment.

### Architecture Overview

The dynamic configuration system centers on the `dynamicconfig.Collection` interface, which exposes typed configuration settings. These settings can be scoped globally, by namespace, task queue, or shard, allowing fine-grained control.

Configuration values are fetched by clients that poll an underlying config store (such as YAML files) and cache results with precedence logic. Filtering and matching logic determines the effective setting for a given scope and context.

### Dynamic Configuration Components Diagram
```mermaid
graph LR
    subgraph "Configuration Definitions"
        Gen["Setting Definitions (setting_gen.go)"]
    end
    
    subgraph "Configuration Client Layer"
        FileClient["FileBased Client"]
        Collection["dynamicconfig.Collection"]
    end
    
    subgraph "Matching & Constraints"
        Match["findMatchWithCache"]
        Constraints["dynamicconfig.Constraints"]
    end
    
    Gen --> Collection
    FileClient --> Collection
    Collection --> Match
    Match --> Constraints
```

### Configuration Scopes and Precedence

Settings are typed and support the following precedence levels:

| Precedence Level    | Scope Type     | Filters Example                                  |
|---------------------|----------------|-------------------------------------------------|
| `PrecedenceGlobal`  | Global         | No filters (default fallback)                   |
| `PrecedenceNamespace`| Namespace      | `namespace string`                              |
| `PrecedenceTaskQueue`| Task Queue     | `namespace`, `taskQueue`, `taskQueueType`       |
| `PrecedenceShardID` | Shard          | `shardID int32`                                  |

This filtering allows configuration to be precisely targeted at different levels of the Temporal cluster, enabling operational flexibility.

For more technical details, see [Dynamic Configuration](#7.1).

Sources: [common/dynamicconfig/setting_gen.go:13-23](), [common/dynamicconfig/collection.go:31-89]()

---

## Metrics and Observability

To monitor Temporal’s services, the codebase provides a unified metrics abstraction and integrates with popular backends. Metric handlers implement the `metrics.Handler` interface supporting counters, timers, gauges, and histograms.

### Supported Metrics Frameworks

Temporal supports two primary metrics frameworks:

- **Tally**: The legacy metrics client, supporting StatsD and Prometheus backends with structured tagging and caching for performance.
- **OpenTelemetry (OTel)**: A modern observability framework offering richer telemetry. The codebase provides an OpenTelemetry metrics handler adapter.

### Metrics Abstraction Diagram
```mermaid
graph TD
    subgraph "Metrics API"
        Handler["metrics.Handler Interface"]
    end
    
    subgraph "Implementations"
        Tally["tallyMetricsHandler (common/metrics/tally_metrics_handler.go)"]
        OTel["otelMetricsHandler (common/metrics/otel_metrics_handler.go)"]
        Noop["noopMetricsHandler (No-operation)"]
    end
    
    subgraph "Exporters"
        Prom["Prometheus Exporter"]
        Statsd["StatsD Exporter"]
    end
    
    Handler --> Tally
    Handler --> OTel
    Handler --> Noop
    
    Tally --> Prom
    Tally --> Statsd
    OTel --> Prom
    OTel --> Statsd
```

The OpenTelemetry metrics handler wraps an OTel `Meter` and bridges callback-style gauges using a `gaugeAdapter` [common/metrics/otel_metrics_handler.go:17-41](). The Tally handler uses a `sharedScopeCache` to optimize tag allocation [common/metrics/tally_metrics_handler.go:111-130]().

For comprehensive details, see [Metrics and Observability](#7.2).

Sources: [common/metrics/config.go:18-72](), [common/metrics/otel_metrics_handler.go:17-41](), [common/metrics/tally_metrics_handler.go:111-130]()

---

## Service Lifecycle Management

Temporal services utilize Uber FX’s lifecycle hooks to coordinate startup and shutdown. Services register with cluster membership monitors to participate in availability rings and implement gRPC health check endpoints that respect startup and draining states.

Lifecycle management includes:

- Controlled service start and stop sequences.
- Membership registration and eviction to maintain cluster state consensus.
- Health check management using gRPC Health Checking protocol.

For operational details, see [Service Lifecycle Management](#7.3).

Sources: [common/metrics/opentelemetry_provider.go:166-184]()

---

## RPC Infrastructure and Interceptors

Temporal employs gRPC as the RPC framework for communication between internal services and clients. The RPC infrastructure is carefully layered to inject cross-cutting concerns via interceptors:

- **Authentication**: Validates caller identities and permissions.
- **Metrics**: Captures request counts, latencies, and error rates.
- **Structured Logging**: Adds context-rich tags for traceability.
- **Deadline Propagation**: Honors distributed request timeouts.
- **Error Normalization**: Converts internal errors into well-defined error types.

These interceptors are composed and injected into the gRPC server via provider functions under the Uber FX framework, ensuring consistent middleware across services.

For full details, see [RPC Infrastructure and Interceptors](#7.4).

Sources: [common/metrics/opentelemetry_provider.go:124-160]()

---

## Dependency Injection with Uber FX

Temporal uses the Uber FX dependency injection framework extensively to manage component wiring and lifecycle.

- Services are composed as FX modules (for example, a `TopLevelModule` aggregates all core dependencies).
- Components like persistence managers, matching engines, and handlers are provided as FX providers.
- The design encourages modular, testable, and replaceable components.
- Consistency checks during startup help detect missing or conflicting dependencies.

This approach centralizes service construction and promotes high maintainability.

For more information, see [Dependency Injection with Uber FX](#7.5).

Sources: [common/metrics/config.go:133-180]()

---

## Task Scheduling Framework

Temporal’s task scheduling framework abstracts execution of background tasks, which include timers, transfers, and activity-related jobs.

Key scheduler abstractions in the `common/tasks` package include:

- **FIFOScheduler**: Simple FIFO queue for sequential task processing.
- **ExecutionQueueScheduler**: Ensures that tasks with the same key (e.g., workflow execution) execute sequentially.
- **ExecutionAwareScheduler**: Enhances scheduling with awareness of the execution state.
- **Weighted Round Robin**: Supports interleaved scheduling across multiple queues with fairness.

This modular task scheduler integrates with dynamic configuration to allow tuning throughput and concurrency at runtime.

For in-depth coverage, see [Task Scheduling Framework](#7.6).

Sources: [common/dynamicconfig/collection.go:63-68]()

---

This concludes the top-level overview of Temporal's infrastructure and cross-cutting concerns. Each topic is covered in detail in the linked child pages.

# Links to Child Pages

- See [Dynamic Configuration](#7.1) for configuration types, scoping, and runtime polling.
- See [Metrics and Observability](#7.2) for the metrics framework and per-service instrumentation.
- See [Service Lifecycle Management](#7.3) for lifecycle hooks, cluster membership, and health checks.
- See [RPC Infrastructure and Interceptors](#7.4) for gRPC server setup and middleware interceptors.
- See [Dependency Injection with Uber FX](#7.5) for module design and provider patterns.
- See [Task Scheduling Framework](#7.6) for schedulers and queue abstractions.

---

