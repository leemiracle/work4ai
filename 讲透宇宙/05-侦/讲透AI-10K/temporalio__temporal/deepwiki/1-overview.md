<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/mise.toml](.github/mise.toml)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.goreleaser.yml](.goreleaser.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [cmd/server/main.go](cmd/server/main.go)
- [cmd/tools/elasticsearch/main.go](cmd/tools/elasticsearch/main.go)
- [common/metrics/runtime.go](common/metrics/runtime.go)
- [common/testing/mocksdk/client_mock.go](common/testing/mocksdk/client_mock.go)
- [common/testing/mocksdk/generate.go](common/testing/mocksdk/generate.go)
- [common/testing/mocksdk/generate.sh](common/testing/mocksdk/generate.sh)
- [common/testing/mocksdk/worker_mock.go](common/testing/mocksdk/worker_mock.go)
- [common/testing/mocksdk/workflowrun_mock.go](common/testing/mocksdk/workflowrun_mock.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [service/frontend/namespace_handler.go](service/frontend/namespace_handler.go)
- [service/frontend/namespace_handler_test.go](service/frontend/namespace_handler_test.go)
- [temporal/fx.go](temporal/fx.go)
- [temporal/server.go](temporal/server.go)
- [temporal/server_impl.go](temporal/server_impl.go)
- [temporal/server_option.go](temporal/server_option.go)
- [temporal/server_options.go](temporal/server_options.go)
- [tests/mixedbrain/go.mod](tests/mixedbrain/go.mod)
- [tests/mixedbrain/go.sum](tests/mixedbrain/go.sum)
- [tools/elasticsearch/handler_test.go](tools/elasticsearch/handler_test.go)

</details>



## Purpose and Scope

This page provides a high-level introduction to the Temporal server repository, its role as a durable execution platform, the major service components, and guidance on navigating this wiki. It explains how the server orchestrates workflow execution through multiple cooperating services, and highlights the architectural patterns and cross-cutting concerns foundational to the system.

For detailed information about specific parts of the system, refer to their dedicated child pages:
- [Architecture](#1.1) — multi-service architecture, gRPC communication, and cluster membership
- [Key Concepts](#1.2) — core Temporal entities such as Workflows, Activities, Task Queues, and event sourcing
- Service-specific pages for frontend, history, matching, and worker services
- Persistence, infrastructure, advanced features, and development topics in later sections

## What is Temporal Server

Temporal server is a durable execution platform that enables developers to build scalable, fault-tolerant applications without sacrificing productivity or reliability. It manages the lifecycle and state of application-defined Workflows, executing their logic resiliently with automatic handling of failures and retries [README.md:21-25]().

The server is implemented as a Go module (`go.temporal.io/server`) that provides multiple service roles within a distributed system. It is typically instantiated by calling `temporal.NewServerFx`, which composes the system modules together using Uber FX dependency injection [temporal/fx.go:140-174]().

**Sources:**  
[README.md:21-25](), [go.mod:1](), [temporal/fx.go:140-174]()

## Core Service Architecture

### Service Overview and Interaction

Temporal server comprises several main services, each performing a distinct role in orchestrating workflows. They communicate primarily via gRPC and coordinate through shared persistent storage.

```mermaid
graph TB
    subgraph "External Clients"
        SDK["SDK Worker<br>(Workflow & Activity)"]
        CLI["CLI / tdbg / Web UI"]
    end
    
    subgraph "Frontend Service"
        FrontendSvc["frontend.Service"]
        WorkflowHandler["frontend.WorkflowHandler"]
        AdminHandler["frontend.AdminHandler"]
        OperatorHandler["frontend.OperatorHandlerImpl"]
    end
    
    subgraph "History Service"
        HistorySvc["history.Service"]
        HistoryHandler["history.Handler"]
        ShardController["shard.ControllerImpl"]
    end
    
    subgraph "Matching Service"
        MatchingSvc["matching.Service"]
        MatchingHandler["matching.Handler"]
    end
    
    subgraph "Worker Service"
        WorkerSvc["worker.Service"]
        Scanner["scanner.Scanner"]
        Replicator["replicator.Replicator"]
    end
    
    subgraph "Persistence Layer"
        ExecutionMgr["persistence.ExecutionManager"]
        HistoryMgr["persistence.HistoryManager"]
        VisibilityMgr["persistence.VisibilityManager"]
    end
    
    SDK -->|gRPC| WorkflowHandler
    CLI -->|gRPC| WorkflowHandler
    
    WorkflowHandler -->|gRPC: historyservice.HistoryServiceClient| HistoryHandler
    WorkflowHandler -->|gRPC: matchingservice.MatchingServiceClient| MatchingHandler
    
    HistoryHandler --> ShardController
    
    HistoryHandler -- Reads/Writes --> ExecutionMgr
    HistoryHandler -- Reads/Writes --> HistoryMgr
    MatchingHandler -- Reads/Writes --> ExecutionMgr
    
    WorkerSvc -- Manages --> Scanner
    WorkerSvc -- Manages --> Replicator
    WorkerSvc -- Calls --> WorkflowHandler
    
    ExecutionMgr --> DB["Database (Cassandra / SQL)"]
    HistoryMgr --> DB
    VisibilityMgr --> VisibilityDB["Visibility DB (Elasticsearch / SQL)"]
```

This diagram shows how external clients (SDK workers and CLI/UI tools) communicate with the frontend service, which acts as the API gateway. Frontend forwards workflow lifecycle requests to history and matching services. History service manages workflow state and event history, coordinating via shard controllers. Matching service orchestrates task queues and dispatches tasks to workers. The worker service runs various background jobs such as replication and archival [service/frontend/service.go:166-180](), [service/history/service.go:41-52](), [service/worker/service.go:142-172]().

### Major Service Roles and Their Code Identifiers

| Service | Code Identifier (`primitives.ServiceName`) | Role Summary |
|---------|-------------------------------------------|--------------|
| Frontend | `FrontendService` | Entry point API gateway and request router. Handles client RPCs. [temporal/server.go:25]() |
| History | `HistoryService` | Stateful core managing workflow execution, state, event sourcing, and shards. [temporal/server.go:26]() |
| Matching | `MatchingService` | Dispatches tasks to pollers via task queues. [temporal/server.go:27]() |
| Worker | `WorkerService` | Runs background jobs like replication, archival, and system workflows. [temporal/server.go:28]() |

The server constructs these services and their interdependencies using Uber FX modules such as `HistoryServiceProvider`, `MatchingServiceProvider`, `FrontendServiceProvider`, and `WorkerServiceProvider` [temporal/fx.go:140-161]().

### Service Initialization and Dependency Injection

The Temporal server uses the Uber FX framework extensively for structured dependency injection. This architecture organizes all service components and shared infrastructure through FX modules and providers.

- The `TopLevelModule` composes all primary services and common modules such as `dynamicconfig.Module`, `pprof.Module`, `chasm.Module`, and `serialization.Module` [temporal/fx.go:138-160]().
- Each major service (frontend, history, matching, worker) has a dedicated FX module defining its internal dependencies [service/frontend/fx.go:77](), [service/history/fx.go:60](), [service/matching/fx.go:59](), [service/worker/fx.go:59]().
- Lifecycle management is integrated with FX hooks, ensuring proper startup and graceful shutdown [temporal/fx.go:157](), [service/frontend/fx.go:138]().

This modular design supports extensibility, testability, and robust configuration management.

**Sources:**  
[temporal/fx.go:138-160](), [service/frontend/fx.go:77](), [service/history/fx.go:60](), [service/matching/fx.go:59](), [service/worker/fx.go:59](), [service/frontend/fx.go:138](), [go.mod:72]()

## Key System Components

### Persistence Layer

The persistent storage layer abstracts various databases to provide fault-tolerant storage for state and history. It includes:

- **ExecutionManager**: Handles workflow mutable state and executions.
- **HistoryManager**: Manages the append-only event store capturing all workflow state transitions.
- **VisibilityManager**: Indexes workflow executions for search and query.

Multiple backend implementations are supported, including Cassandra and SQL databases [temporal/fx.go:42-44]().

### Dynamic Configuration

Temporal features a dynamic configuration system to tune behavior and enable features at runtime without restarts. It supports scoped settings:

- **Global Settings**: System-wide parameters such as polling intervals.
- **Namespace Settings**: Settings filtered by namespace.
- **Task Queue Settings**: Fine-grained tuning per task queue.

The dynamicconfig package interprets these hierarchical configurations [common/dynamicconfig/constants.go:18-100]().

```mermaid
graph TD
    ConfigCollection["dynamicconfig.Collection"] --> ConfigLookup{"Config Key Lookup"}
    ConfigLookup --> ScopeResolution{"Scope Resolution"}
    ScopeResolution --> GlobalSetting["Global Setting"]
    ScopeResolution --> NamespaceSetting["Namespace Setting"]
    ScopeResolution --> TaskQueueSetting["Task Queue Setting"]
    
    GlobalSetting --> PollInterval["DynamicConfigSubscriptionPollInterval"]
    NamespaceSetting --> ReadFromSecondary["EnableReadFromSecondaryVisibility"]
    TaskQueueSetting --> DispatchRate["AdminMatchingNamespaceTaskqueueToPartitionDispatchRate"]

    PollInterval --> RuntimeValue["Runtime Actual Value"]
    ReadFromSecondary --> RuntimeValue
    DispatchRate --> RuntimeValue
```

### Metrics and Observability

The server integrates a structured metrics framework and OpenTelemetry tracing for observability:

- Each service receives a `metrics.Handler` instance to record metrics [temporal/fx.go:211-215]().
- Metrics include operation counts, latencies, and error rates.
- Tracing is integrated via gRPC interceptors and the `TraceExportModule` [temporal/fx.go:148]().

```mermaid
graph TD
    ServiceComponent["Service Component"] --> OperationExecution{"Operation Executed"}
    OperationExecution --> MetricsHandler["metrics.Handler"]
    MetricsHandler --> RecordMetrics["Record(metric, value)"]
    MetricsHandler --> WithTags["Attach Tags"]
    RecordMetrics --> MetricsBackend["Prometheus / StatsD"]
    WithTags --> MetricsBackend
    ServiceComponent --> OtelInterceptor["otelgrpc Interceptor"]
    OtelInterceptor --> OtelTracer["otel.Tracer.Start(span)"]
    OtelTracer --> OtelExporter["OpenTelemetry Exporter (OTLP)"]
```

## Navigation Guide

This wiki is structured to follow the repository architecture and facilitate deep-dives into each component:

- **[Architecture](#1.1)**: Overview of the multi-service system, gRPC communication, dependency injection, and membership.
- **[Key Concepts](#1.2)**: Definitions of core concepts like Workflows, Events, Shards, Task Queues.
- Detailed sections for individual services:
  - [Frontend Service](#2)
  - [History Service](#3)
  - [Matching Service](#4)
  - [Worker Service](#5)
- **[Persistence Layer](#6)**: Storage abstractions, backend implementations, visibility.
- **[Infrastructure and Cross-Cutting Concerns](#7)**: Metrics, logging, tracing, dynamic configuration, RPC interceptors.
- **[Advanced Features](#8)**: NDC replication, CHASM, Nexus, namespaces.
- **[Development and Operations](#9)**: Build system, testing strategy, tools.
- **[Glossary](#10)**: Terminology and code pointers.

For beginners, start with the Architecture (#1.1) and Key Concepts (#1.2) pages for foundational understanding.

---

This overview serves as the entry point to the Temporal server codebase, outlining the key services, core components, and dependencies. Detailed technical aspects and implementation details are covered in dedicated child pages.

# Sources

- [README.md:21-25]()
- [go.mod:1]()
- [temporal/fx.go:138-174]()
- [temporal/server.go:23-41]()
- [service/frontend/service.go:166-180]()
- [service/history/service.go:41-52]()
- [service/worker/service.go:142-172]()
- [common/dynamicconfig/constants.go:18-100]()
- [temporal/fx.go:211-215]()

---

