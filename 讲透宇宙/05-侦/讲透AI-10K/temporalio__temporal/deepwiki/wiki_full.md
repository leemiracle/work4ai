# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/clientfactory.go](client/clientfactory.go)
- [client/frontend/client.go](client/frontend/client.go)
- [client/history/client.go](client/history/client.go)
- [client/matching/client.go](client/matching/client.go)
- [client/matching/loadbalancer.go](client/matching/loadbalancer.go)
- [client/matching/loadbalancer_test.go](client/matching/loadbalancer_test.go)
- [client/matching/partition_counts.go](client/matching/partition_counts.go)
- [client/matching/partition_counts_test.go](client/matching/partition_counts_test.go)
- [cmd/server/main.go](cmd/server/main.go)
- [common/membership/interfaces.go](common/membership/interfaces.go)
- [common/membership/interfaces_mock.go](common/membership/interfaces_mock.go)
- [common/membership/ringpop/factory.go](common/membership/ringpop/factory.go)
- [common/membership/ringpop/factory_test.go](common/membership/ringpop/factory_test.go)
- [common/membership/ringpop/fx.go](common/membership/ringpop/fx.go)
- [common/membership/ringpop/hostinfo.go](common/membership/ringpop/hostinfo.go)
- [common/membership/ringpop/monitor.go](common/membership/ringpop/monitor.go)
- [common/membership/ringpop/monitor_test.go](common/membership/ringpop/monitor_test.go)
- [common/membership/ringpop/service_resolver.go](common/membership/ringpop/service_resolver.go)
- [common/membership/ringpop/test_cluster.go](common/membership/ringpop/test_cluster.go)
- [common/number/compact8.go](common/number/compact8.go)
- [common/number/compact8_test.go](common/number/compact8_test.go)
- [service/matching/partition_scaler_interface.go](service/matching/partition_scaler_interface.go)
- [service/matching/scale_manager.go](service/matching/scale_manager.go)
- [service/matching/scale_manager_test.go](service/matching/scale_manager_test.go)
- [temporal/fx.go](temporal/fx.go)
- [temporal/server.go](temporal/server.go)
- [temporal/server_impl.go](temporal/server_impl.go)
- [temporal/server_option.go](temporal/server_option.go)
- [temporal/server_options.go](temporal/server_options.go)
- [tests/partition_scaling_test.go](tests/partition_scaling_test.go)

</details>



This page describes the overall structure of the Temporal server: the core service processes, how they communicate via gRPC, how the `fx` dependency injection framework composes them, and how cluster membership works.

---

## Services

The Temporal server is composed of four independently deployable core services, each running as a separate process with its own gRPC server. A fifth variant, `InternalFrontendService`, shares the Frontend codebase but is used for internal cross-cluster routing and is not started by default.

| Service Name           | Package             | Service Struct | Default gRPC Port | Default Membership Port |
|-----------------------|---------------------|----------------|------------------|------------------------|
| `FrontendService`      | `service/frontend`  | `Service`      | 7233             | 6933                   |
| `InternalFrontendService` | `service/frontend`  | `Service`      | Configured separately | —                    |
| `HistoryService`       | `service/history`   | `Service`      | 7234             | 6934                   |
| `MatchingService`      | `service/matching`  | `Service`      | 7235             | 6935                   |
| `WorkerService`        | `service/worker`    | `Service`      | 7239             | 6939                   |

The default set of services started in a single process is `FrontendService`, `HistoryService`, `MatchingService`, and `WorkerService`. This mapping is specified in the `Services` and `DefaultServices` variables in [temporal/server.go:22-41]().

### Service Instances

Each service struct typically owns the following key components:
- A dedicated `*grpc.Server` instance with its gRPC handlers registered.
- A `membership.Monitor` instance for cluster peer membership and address resolution.
- A health server supporting gRPC health checking.
- Static and dynamic configuration loaded from files and DynamicConfig.

### Responsibilities per Service

| Service                | Primary Role                                                                                                                                                                  |
|------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Frontend**           | Acts as the public gRPC gateway to Temporal. It handles validation, authorization, rate limiting, and routing of frontend API calls mostly to History and Matching services. |
| **History**            | Manages durable state of workflow executions, controls workflow execution logic including mutable state, history event sourcing, and task generation (transfer, timer, visibility, replication).            |
| **Matching**           | Implements task dispatch and matching of workflow and activity tasks to worker pollers. Manages task queue partitions and backlog routing for scalability.                   |
| **Worker**             | Runs internal platform workflows and background jobs such as archival, batch processing, namespace management, scavengers/scanners, and scheduled tasks.                        |

Sources: [service/frontend/service.go:10-12](), [service/history/service.go:23-38](), [service/worker/service.go:41-77](), [temporal/server.go:22-46]()

---

## Service Interactions

The Temporal system is a multi-service distributed architecture. Services communicate over gRPC with well-defined service interfaces. The typical request flow and RPC mesh is as follows:

```mermaid
graph TD
    ExternalClient["External Client\n(SDK / CLI / tdbg)"]
    FE["Frontend\nservice/frontend.Service\nWorkflowHandler, AdminHandler\nOperatorHandlerImpl"]
    HIS["History\nservice/history.Service\nHandler + ControllerImpl"]
    MAT["Matching\nservice/matching.Service\nHandler + matchingEngineImpl"]
    WOR["Worker\nservice/worker.Service\nworkerManager + scanner"]
    DB["Persistence\n(Cassandra / SQL)\nExecutionManager"]
    VIS["Visibility Store\n(Elasticsearch / SQL)\nVisibilityManager"]

    ExternalClient -- "gRPC :7233\nWorkflowServiceServer" --> FE
    FE -- "HistoryServiceClient" --> HIS
    FE -- "MatchingServiceClient" --> MAT
    HIS -- "MatchingServiceClient" --> MAT
    WOR -- "SDK FrontendClient :7233" --> FE
    WOR -- "HistoryClient" --> HIS
    HIS -.-> DB
    HIS -.-> VIS
    MAT -.-> DB
    FE -.-> DB
```

- External clients (SDKs or CLI) communicate only with the Frontend service over gRPC.
- Frontend acts as a gateway, forwarding workflow-related requests to History, and scheduling-related requests to Matching.
- History manages execution state and generates tasks, many of which need dispatching via Matching.
- Worker polls Matching for tasks, and reports back results to History through task completion APIs or frontend APIs optionally.
- Persistence stores, which are Cassandra or SQL and visibility stores (Elasticsearch/SQL) are accessed mainly by History and Matching.

Sources: [service/frontend/fx.go:151-181](), [service/history/service.go:41-65](), [service/worker/service.go:111-136](), [service/frontend/service.go:10-12]()

---

## gRPC Communication

Temporal insulates internal service implementations behind gRPC APIs. Each service registers one or more gRPC service servers exposing protobuf-defined RPC functions.

The common pattern:
- Each service hosts a `*grpc.Server` bound to a configured network port.
- Handlers implementing the generated service server interfaces are registered on the gRPC server.
- Incoming requests are authenticated, authorized, rate-limited, and dispatched internally.

| Service           | gRPC Server Setup                        | Registered Handlers                                      |
|-------------------|----------------------------------------|----------------------------------------------------------|
| Frontend          | `*grpc.Server` at port 7233             | `WorkflowHandler` (`WorkflowServiceServer`), `AdminHandler` (`AdminServiceServer`), `OperatorHandlerImpl` (`OperatorServiceServer`)  |
| History           | `*grpc.Server` at port 7234             | `Handler` (`HistoryServiceServer`)                       |
| Matching          | `*grpc.Server` at port 7235             | `Handler` (`MatchingServiceServer`)                      |
| Worker            | `*grpc.Server` at port 7239             | `health.Server` (gRPC health protocol server)            |

### Frontend gRPC Handlers

- `WorkflowHandler` manages the WorkflowService API, performing validation and routing of workflow-related RPCs, and forwarding to History or Matching as needed.
- `AdminHandler` exposes administrative RPCs such as managing search attributes and remote cluster configurations.
- `OperatorHandlerImpl` exposes operational RPCs for debugging and cluster control.

The gRPC server registration occurs during service initialization, triggered by the `fx` lifecycle for each service [service/history/service.go:68-99](), [service/frontend/fx.go:100-130]().

```mermaid
graph LR
    subgraph Frontend [service/frontend/service.go]
        FEGrpc["grpc.Server :7233"]
        FEGrpc --> WFH["workflowservice.WorkflowServiceServer\n(WorkflowHandler)"]
        FEGrpc --> ADM["adminservice.AdminServiceServer\n(AdminHandler)"]
        FEGrpc --> OPH["operatorservice.OperatorServiceServer\n(OperatorHandlerImpl)"]
    end

    subgraph History [service/history/service.go]
        HISGrpc["grpc.Server :7234"]
        HISGrpc --> HISH["historyservice.HistoryServiceServer\n(Handler)"]
    end

    subgraph Matching [service/matching/service.go]
        MATGrpc["grpc.Server :7235"]
        MATGrpc --> MATH["matchingservice.MatchingServiceServer\n(Handler)"]
    end

    subgraph Worker [service/worker/service.go]
        WORGrpc["grpc.Server :7239"]
        WORGrpc --> WORH["healthpb.HealthServer"]
    end
```

Sources: [service/frontend/service.go:10-12](), [service/history/service.go:68-99](), [service/worker/service.go:236-280](), [service/frontend/fx.go:100-130]()

---

## Dependency Injection with fx

Temporal uses Uber's [`fx`](https://github.com/uber-go/fx) library to wire all components and services together in a modular and lifecycle-managed manner. This framework enables separation of service dependencies and runtime injection of implementations.

### Entry Point: NewServer and TopLevelModule

The main server instantiation occurs via the `NewServer()` function in [temporal/server.go:44-46](), which calls `NewServerFx()` with the `TopLevelModule`.

`TopLevelModule` in [temporal/fx.go:138-160]() is a compositional `fx.Option` that provides:

- `NewServerFxImpl`: Builds the `ServerFx` instance encapsulating service lifecycles.
- `ServerOptionsProvider`: Parses and validates server options.
- Service providers constructing each of the four main services (`History`, `Matching`, `Frontend`, `Worker`).
- Shared modules like `dynamicconfig`, `chasm` components, protobuf serialization.
- Lifecycle hooks wiring server start/stop.

Each service defines its own `Module` that declares its internal fx dependencies and providers:

| Service          | fx Module File                           | Coverage                                                            |
|------------------|----------------------------------------|--------------------------------------------------------------------|
| Frontend         | `service/frontend/fx.go`                | Service startup, gRPC server, handlers, interceptors.              |
| History          | `service/history/fx.go`                 | Shard contexts, persistence, workflows, engines, task processors.  |
| Matching         | `service/matching/fx.go`                | Task queue partitions, dispatcher, client-side load balancer.      |
| Worker           | `service/worker/fx.go`                  | Platform workflows, archival, batchers, scanners, background jobs. |

All services depend on `resource.Module` which provides shared infrastructure for namespace registry, cluster metadata, membership, persistence clients [service/frontend/fx.go:78]().

### fx Module Composition Diagram

```mermaid
graph TD
    Entry["temporal.NewServer()\ntemporal/server.go:44"]
    TLM["TopLevelModule\ntemporal/fx.go:140"]
    ServerFx["ServerFx\ntemporal/fx.go:92"]
    FEM["frontend.Module\nservice/frontend/fx.go:77"]
    HIM["history.Module\nservice/history/fx.go:60"]
    MAM["matching.Module\nservice/matching/fx.go"]
    WOM["worker.Module\nservice/worker/fx.go"]
    ResM["resource.Module\n(common/resource/fx.go)"]
    DCM["dynamicconfig.Module"]
    ChM["chasm.Module"]

    Entry --> TLM
    TLM --> ServerFx
    TLM --> FEM
    TLM --> HIM
    TLM --> MAM
    TLM --> WOM
    TLM --> DCM
    TLM --> ChM
    FEM --> ResM
    HIM --> ResM
    MAM --> ResM
    WOM --> ResM
```

Sources: [temporal/fx.go:138-161](), [service/frontend/fx.go:70-149](), [service/history/fx.go:60-129]()

---

## Cluster Membership

Temporal services rely on a membership ring for service host discovery and shard ownership coordination. The cluster membership handles dynamic addition/removal of service hosts and maps responsibility for workflow shards or resources to hosts.

### Membership Implementation

- Temporal uses Ringpop by default for membership; other implementations can be swapped (e.g., static for testing).
- Each service instance joins the membership ring on a dedicated port (e.g., History services on port 6934).
- Services advertise their liveness and shard ownership status on the membership ring.
- The `membership.Monitor` interface exposes:
  - `Start()` to join the ring and advertise.
  - `EvictSelf()` and `EvictSelfAt()` to leave the ring gracefully during shutdown.
  - `GetResolver(ServiceName)` returns a `ServiceResolver` to resolve routing addresses for keys or shards.

### Membership Based Routing

- The `ServiceResolver` maps resource keys such as shard IDs or task queue IDs to host addresses.
- The History service partitions workflow execution state across a fixed number of shards (`NumberOfShards` in config).
- The Frontend uses the `ServiceResolver` to find which History host owns the target shard for a workflow request and routes RPC accordingly.
- The History service's shard controller manages shard acquisition and release as hosts join or leave the membership ring.

### Membership Lifecycle Sequence

```mermaid
sequenceDiagram
    participant SVC as "history.Service\n(service/history/service.go)"
    participant MON as "membership.Monitor\n(Ringpop)"
    participant FE as "Frontend\n(client.Bean / ServiceResolver)"

    SVC->>SVC: "grpc.Server.Serve() starts"
    SVC->>MON: "Start() — join ring as HistoryService"
    MON-->>FE: "Membership event: new HistoryService host"
    FE->>MON: "GetResolver(HistoryService)"
    MON-->>FE: "ServiceResolver"
    Note over SVC: On shutdown
    SVC->>MON: "EvictSelf() or EvictSelfAt()"
    SVC->>SVC: "healthServer.SetServingStatus(NOT_SERVING)"
    SVC->>SVC: "Sleep(ShutdownDrainDuration) to drain"
```

Sources: [service/history/service.go:68-114](), [service/history/service.go:117-165](), [common/membership/interfaces.go:3-96]()

---

## Shard-Based Routing to History

Workflow state in the History service is sharded, with each shard responsible for a subset of workflows deterministically assigned by hashing.

- The total number of shards is fixed by the `NumberOfShards` configuration (usually thousands) [service/history/configs/config.go:15]().
- Each History host owns and manages a subset of shards via a shard controller.
- For each workflow request, the Frontend hashes the namespace ID and workflow ID to compute the shard ID.
- The Frontend then uses the History `ServiceResolver` to resolve which host owns that shard and routes the request directly to that server.
- The History service handles shard lifecycle, ownership changes, and ensures requests are handled by the current shard owner.

This sharding scheme ensures horizontal scalability and consistent routing of workflow operations.

Sources: [service/history/service.go:84-90](), [service/history/configs/config.go:14-18]()

---

## gRPC Interceptor Chain

All services apply interceptor chains on incoming gRPC calls to implement cross-cutting concerns like:

- Authentication and Authorization
- Rate Limiting and Quotas
- Metrics Collection and Tracing
- Namespace and Request Validation

Each service assembles its own interceptor chain in its `fx` module. The Frontend has the most comprehensive chain, including JWT authentication and claim-based authorization [service/frontend/fx.go:90-120](), dynamic rate limits, and namespace validation.

The interceptors are installed when creating the gRPC server and apply to all unary or streaming RPCs.

Sources: [service/frontend/fx.go:90-120](), [service/history/fx.go:70-90]()

---

## Summary

Temporal server architecture merges multiple independently deployable services through a consistent gRPC API surface with well-defined service responsibilities:

- Frontend is the public API gateway, exposing the Workflow, Admin, and Operator services.
- History hosts the stateful durable execution core, managing shards of workflows.
- Matching handles task dispatch and worker matching.
- Worker runs internal platform workflows and manages background jobs.

Services communicate via gRPC and discover each other via cluster membership rings (Ringpop). The `fx` dependency injection framework composes services and infrastructure cleanly, enabling flexible, modular construction and lifecycle management.

This modular architecture scales horizontally, isolates failure domains, and supports advanced features like multi-cluster replication, task queue partitioning, and archival.

---

Sources:  
[temporal/fx.go:3-202](),  
[temporal/server.go:1-46](),  
[service/frontend/service.go:10-12](),  
[service/history/service.go:20-90](),  
[service/worker/service.go:40-140](),  
[service/frontend/fx.go:70-150](),  
[service/history/fx.go:60-129](),  
[common/membership/interfaces.go:1-96]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/persistence/v1/executions.pb.go](api/persistence/v1/executions.pb.go)
- [common/namespace/mutate.go](common/namespace/mutate.go)
- [common/namespace/namespace.go](common/namespace/namespace.go)
- [common/namespace/namespace_test.go](common/namespace/namespace_test.go)
- [common/namespace/nsregistry/registry.go](common/namespace/nsregistry/registry.go)
- [common/namespace/nsregistry/registry_mock.go](common/namespace/nsregistry/registry_mock.go)
- [common/namespace/nsregistry/registry_test.go](common/namespace/nsregistry/registry_test.go)
- [common/namespace/nsregistry/registry_watch_test.go](common/namespace/nsregistry/registry_watch_test.go)
- [common/namespace/replication_resolver.go](common/namespace/replication_resolver.go)
- [common/namespace/replication_resolver_test.go](common/namespace/replication_resolver_test.go)
- [common/namespace/testconstructors.go](common/namespace/testconstructors.go)
- [common/rpc/interceptor/namespace_validator.go](common/rpc/interceptor/namespace_validator.go)
- [common/rpc/interceptor/namespace_validator_test.go](common/rpc/interceptor/namespace_validator_test.go)
- [proto/internal/temporal/server/api/persistence/v1/executions.proto](proto/internal/temporal/server/api/persistence/v1/executions.proto)
- [service/history/api/describeworkflow/api.go](service/history/api/describeworkflow/api.go)
- [service/history/interfaces/mutable_state.go](service/history/interfaces/mutable_state.go)
- [service/history/interfaces/mutable_state_mock.go](service/history/interfaces/mutable_state_mock.go)
- [service/history/replication/eager_namespace_refresher.go](service/history/replication/eager_namespace_refresher.go)
- [service/history/replication/eager_namespace_refresher_test.go](service/history/replication/eager_namespace_refresher_test.go)
- [service/history/workflow/mutable_state_impl.go](service/history/workflow/mutable_state_impl.go)
- [service/history/workflow/mutable_state_impl_test.go](service/history/workflow/mutable_state_impl_test.go)
- [service/history/workflow/mutable_state_rebuilder.go](service/history/workflow/mutable_state_rebuilder.go)
- [service/history/workflow/mutable_state_rebuilder_test.go](service/history/workflow/mutable_state_rebuilder_test.go)
- [service/history/workflow/task_generator.go](service/history/workflow/task_generator.go)
- [service/history/workflow/task_generator_mock.go](service/history/workflow/task_generator_mock.go)
- [service/history/workflow/task_generator_test.go](service/history/workflow/task_generator_test.go)
- [service/history/workflow/task_refresher.go](service/history/workflow/task_refresher.go)
- [service/history/workflow/task_refresher_test.go](service/history/workflow/task_refresher_test.go)
- [service/history/workflow/workflow_task_state_machine.go](service/history/workflow/workflow_task_state_machine.go)

</details>



This page explains the fundamental concepts in the Temporal server codebase and how they map to specific code entities. These concepts form the foundation for understanding how Temporal executes workflows, distributes tasks, and maintains state.

For information about the overall system architecture and service interactions, see [Architecture](1.1). For details on specific services like Frontend, History, Matching, and Worker, see their respective sections.

---

## Workflow Execution

A **workflow execution** is a running instance of a workflow definition, identified by a namespace ID, workflow ID, and run ID. The in-memory representation is the `MutableStateImpl` structure.

### MutableStateImpl Structure

The core workflow state is maintained in `MutableStateImpl`, which tracks the lifecycle and current progress of a workflow. It implements the `MutableState` interface that defines methods for applying and generating workflow history events and tasks [service/history/interfaces/mutable_state.go:44-93](). `MutableStateImpl` is defined in [service/history/workflow/mutable_state_impl.go:130-270]().

#### Workflow Entity Mapping

The following diagram bridges the logical workflow state to the internal `MutableStateImpl` structure and its nested persistence protos.

```mermaid
graph TB
    subgraph "MutableStateImpl_Core_Fields"
        [ExecInfo] -- "executionInfo<br/>(*persistencespb.WorkflowExecutionInfo)"
        [ExecState] -- "executionState<br/>(*persistencespb.WorkflowExecutionState)"
        [HBuilder] -- "hBuilder<br/>(*historybuilder.HistoryBuilder)"
    end
    
    subgraph "Pending_Operations_Maps"
        [Activities] -- "pendingActivityInfoIDs<br/>map[int64]*persistencespb.ActivityInfo"
        [Timers] -- "pendingTimerInfoIDs<br/>map[string]*persistencespb.TimerInfo"
        [Children] -- "pendingChildExecutionInfoIDs<br/>map[int64]*persistencespb.ChildExecutionInfo"
        [Signals] -- "pendingSignalInfoIDs<br/>map[int64]*persistencespb.SignalInfo"
    end
    
    subgraph "State_Machines"
        [HSM] -- "stateMachineNode<br/>(*hsm.Node)"
        [CHASM] -- "chasmTree<br/>(ChasmTree)"
        [WFTMachine] -- "workflowTaskManager<br/>(*workflowTaskStateMachine)"
    end
    
    subgraph "Task_Generation"
        [InsertTasks] -- "InsertTasks<br/>map[tasks.Category][]tasks.Task"
    end
    
    [ExecInfo] --> [Activities]
    [ExecInfo] --> [Timers]
    [ExecInfo] --> [Children]
    [ExecInfo] --> [Signals]
    
    [ExecState] --> [HBuilder]
    
    [HSM] --> [InsertTasks]
    [CHASM] --> [InsertTasks]
    [WFTMachine] --> [InsertTasks]
```

**Key Fields**:

| Field                     | Type                                         | Purpose                                                                                       |
|---------------------------|----------------------------------------------|-----------------------------------------------------------------------------------------------|
| `executionInfo`           | `*persistencespb.WorkflowExecutionInfo`      | Core workflow metadata including timeouts, task queue, search attributes, etc.                |
| `executionState`          | `*persistencespb.WorkflowExecutionState`     | Current execution status, run ID, start time, completion status.                              |
| `pendingActivityInfoIDs`  | `map[int64]*persistencespb.ActivityInfo`     | Scheduled but not yet completed activities, keyed by scheduled event ID.                      |
| `pendingTimerInfoIDs`     | `map[string]*persistencespb.TimerInfo`       | User-defined timers waiting to fire, keyed by user timer ID.                                 |
| `hBuilder`                | `*historybuilder.HistoryBuilder`              | Buffers history events during state transitions before flushing to persistence.              |
| `stateMachineNode`        | `*hsm.Node`                                   | Root node of workflow hierarchical state machine (HSM) for advanced state modeling.          |
| `chasmTree`               | `ChasmTree`                                   | Tree of CHASM components for CHASM workflow state machine extensions.                         |
| `workflowTaskManager`     | `*workflowTaskStateMachine`                    | Manages the lifecycle and state for workflow tasks (WFTs).                                   |
| `InsertTasks`             | `map[tasks.Category][]tasks.Task`             | Tasks generated for execution side-effects (transfer, timer, replication, visibility).       |

This structure embodies the **event sourcing** model: workflow state is solely derived from an append-only history of events stored in the `hBuilder`. Modifications produce new history events and generate side-effect tasks.

**Sources**: [service/history/workflow/mutable_state_impl.go:130-270](), [proto/internal/temporal/server/api/persistence/v1/executions.proto:56-278]()

---

## Activities

An **activity** represents a single unit of work executed by an external worker as part of a workflow.

### Activity Lifecycle in MutableStateImpl

Activities are tracked within the workflow's mutable state, keyed by their scheduled event IDs in `pendingActivityInfoIDs` [service/history/workflow/mutable_state_impl.go:130-135](). This map tracks all activities currently scheduled but not completed or canceled.

The server expects activities to be scheduled, started, possibly heartbeated, and later completed, failed, or timed out. This lifecycle is represented by various history events generated and applied to the mutable state.

### Activity Tasks

The `TaskGenerator` component produces **Activity Tasks** to dispatch to workers for processing scheduled activities. It manages activity retries, heartbeats, and timers [service/history/workflow/task_generator.go:62-66]().

### Activity State Transitions

```mermaid
graph LR
    [Scheduled] -- "Activity_Scheduled<br/>(ActivityInfo created)"
    [Started] -- "Activity_Started<br/>(StartedEventId set)"
    [HeartbeatTimeout] -- "Heartbeat_Timeout<br/>(Timer task)"
    [ScheduleToStart] -- "Schedule-to-Start_Timeout<br/>(Timer task)"
    [StartToClose] -- "Start-to-Close_Timeout<br/>(Timer task)"
    [Completed] -- "Activity_Completed<br/>(ActivityInfo removed)"
    [Failed] -- "Activity_Failed<br/>(ActivityInfo removed)"
    
    [Scheduled] --> [ScheduleToStart]
    [Scheduled] --> [Started]
    [Started] --> [HeartbeatTimeout]
    [Started] --> [StartToClose]
    [Started] --> [Completed]
    [Started] --> [Failed]
```

### Persistent ActivityInfo Structure

Activity metadata is persisted in `persistencespb.ActivityInfo` proto with fields like:

| Field                         | Type                      | Purpose                                          |
|-------------------------------|---------------------------|--------------------------------------------------|
| `scheduled_event_id`           | `int64`                   | Event ID when activity was scheduled.            |
| `started_event_id`             | `int64`                   | Event ID when activity started (0 if not started).|
| `activity_id`                  | `string`                  | Unique user-defined activity identifier.         |
| `schedule_to_start_timeout`   | `*durationpb.Duration`    | Max wait time for worker to pick up the task.    |
| `last_heartbeat_details`       | `*commonpb.Payloads`       | Payload from last heartbeat, for activity retry. |

Full schema is in the generated proto [proto/internal/temporal/server/api/persistence/v1/executions.proto:447-511]().

**Sources**: [service/history/workflow/mutable_state_impl.go:130-135](), [proto/internal/temporal/server/api/persistence/v1/executions.proto:447-511](), [service/history/workflow/task_generator.go:62-66]()

---

## Task Queues

A **task queue** is a routing mechanism for workflow tasks and activity tasks from the Temporal server to workers.

- Frontend service submits workflow and activity tasks to matching services via task queues.
- Matching service dispatches queued tasks to workers that poll it.
- Task queues can be **versioned** to support traffic routing during worker deployments.

### Key Code Entities

| Concept                  | Code Entity                            | Description                             |
|--------------------------|--------------------------------------|---------------------------------------|
| Workflow Task State Machine | `workflowTaskStateMachine`           | Manages scheduling, starting, and completing workflow tasks. [service/history/workflow/workflow_task_state_machine.go:40-107]() |
| Task Queue Proto          | `taskqueuepb.TaskQueue`                | Proto API representation of task queues. [service/history/workflow/workflow_task_state_machine.go:17]() |
| Task Refresher            | `TaskRefresher` interface and Impl    | Regenerates tasks during mutable state refreshes. [service/history/workflow/task_refresher.go:20-44]() |

### Workflow Task Properties

- Workflow tasks represent a unit of work processed by the worker to advance a workflow execution.
- Tasks can be **transient** (not persisted directly) or **speculative** (heuristically scheduled without persistence) [service/history/workflow/workflow_task_state_machine.go:120-145](), [service/history/workflow/task_generator.go:56-58]().

**Sources**: [service/history/workflow/workflow_task_state_machine.go:40-107](), [service/history/workflow/task_refresher.go:20-44]()

---

## Namespaces

A **namespace** is a logical partition for multi-tenancy, isolating workflows and their metadata.

### Namespace Entity Mapping

The following diagram illustrates `namespace.Namespace` and the `namespace.Registry` which manages namespace information accessible during runtime.

```mermaid
graph LR
    subgraph "Namespace_Registry"
        [Cache] -- "namespace.Registry"
    end
    
    subgraph "Namespace_Class"
        [NSClass] -- "namespace.Namespace"
        [ID] -- "ID (string)"
        [Name] -- "Name (string)"
        [Info] -- "*persistencespb.NamespaceInfo"
    end
    
    [Cache] --> [NSClass]
    [NSClass] --> [ID]
    [NSClass] --> [Name]
    [NSClass] --> [Info]
```

- Namespace registry is used to resolve namespace by ID or name throughout the service [service/history/workflow/task_generator.go:99-105]().
- Namespaces define **retention policies** to determine how long history events are persisted after workflow completion.

**Sources**: [service/history/workflow/task_generator.go:99-105](), [service/history/workflow/mutable_state_impl_test.go:85]()

---

## Shards

A **shard** is a partition of the History service's data, allowing horizontal scaling.

- Workflow executions are mapped to shards using a consistent hash of namespace ID and workflow ID.
- Each shard is owned exclusively by one host at a time, coordinated via a lease with a `rangeID`.
- Shards maintain state about local processing of workflows, timers, and tasks.

### ShardInfo Fields

Shard state is represented by `persistencespb.ShardInfo` including:

| Field                   | Type                                   | Description                             |
|-------------------------|----------------------------------------|---------------------------------------|
| `shard_id`              | `int32`                               | Unique shard identifier.               |
| `range_id`              | `int64`                               | Lease token indicating ownership epoch.|
| `owner`                 | `string`                              | Host owning this shard.                |
| `queue_states`          | `map[int32]QueueState`                | State of various task queues per category.|

The full definition is in [proto/internal/temporal/server/api/persistence/v1/executions.proto:33-53]() and generated code [api/persistence/v1/executions.pb.go:39-53]().

**Sources**: [proto/internal/temporal/server/api/persistence/v1/executions.proto:33-53](), [api/persistence/v1/executions.pb.go:39-53]()

---

## Workflow Tasks vs Activity Tasks

### Workflow Tasks (WFT)

- Workflow tasks drive the execution of workflows by allowing worker code to execute decision logic.
- Managed by the `workflowTaskStateMachine` which handles scheduling, starting, timing out, and completing workflow tasks.
- Support **transient** workflow tasks for retrying failed tasks without persistence, and **speculative** tasks scheduled heuristically [service/history/workflow/workflow_task_state_machine.go:120-154](), [service/history/workflow/task_generator.go:56-58]().

### Activity Tasks

- Represent work executed outside of the Temporal server.
- Lifecycles include scheduling, starting, retries, heartbeat, and completion.
- The server generates physical activity tasks using `TaskGenerator` [service/history/workflow/task_generator.go:62-66]().

**Sources**: [service/history/workflow/workflow_task_state_machine.go:40-44](), [service/history/workflow/task_generator.go:53-65]()

---

## Mutable State and Persistence

Temporal employs an **event sourcing** pattern for workflow state management:

- All changes to a workflow execution are recorded as immutable history events.
- Mutable state (`MutableStateImpl`) is reconstructed by replaying these history events.
- Workflow history and mutable state are persisted durably in a **single transactional persistence layer**.

### State Transaction Lifecycle

1. **Load**: When processing a workflow, the shard engine loads mutable state from persistence.
2. **Apply Events**: New history events are applied to the mutable state using a `HistoryBuilder` that maintains an immutable event chain [service/history/workflow/mutable_state_impl.go:182-210]().
3. **Generate Tasks**: Side-effect tasks (e.g., transfer, timer, replication tasks) are generated by `TaskGenerator`, which produces concrete durable tasks for asynchronous execution [service/history/workflow/task_generator.go:34-96]().
4. **Persist**: The combined history, mutable state changes, and generated tasks are saved atomically.

### Hierarchical State Machine (HSM)

Temporal uses an advanced **HSM framework** for managing complex workflow states, embedded inside mutable state:

- The root HSM node is part of the mutable state (`stateMachineNode`).
- HSM components produce related tasks during transitions.
- Integrations with CHASM extensions allow composable state machines [service/history/workflow/mutable_state_impl_test.go:197-200]().

### Task Refresher

A `TaskRefresher` regenerates tasks needed to keep the system consistent by inspecting the current state [service/history/workflow/task_refresher.go:20-44]().

**Sources**: [service/history/workflow/mutable_state_impl.go:180-210](), [service/history/workflow/task_generator.go:34-105](), [service/history/workflow/task_refresher.go:20-44]()

---

## Task Categories

Tasks are categorized for proper processing:

| Category       | Purpose                                           | Examples                                  |
|----------------|--------------------------------------------------|-------------------------------------------|
| **Transfer**   | Immediate actions for progressing workflow execution. | `ActivityTask`, `WorkflowTask`, `ChildWorkflowTask` [service/history/workflow/task_generator.go:53-75]() |
| **Timer**      | Delayed or scheduled actions.                     | `UserTimerTask`, `WorkflowRunTimeoutTask` [service/history/workflow/task_generator.go:80-84]()  |
| **Visibility** | Indexing tasks to update visibility stores.       | `UpsertWorkflowExecutionVisibilityTask` [service/history/workflow/task_generator.go:76]()      |
| **Replication**| Data synchronization tasks across clusters.       | `HistoryReplicationTask` [service/history/workflow/task_generator.go:87-89]()                 |

These categories align with queue processing in the History and Matching services.

**Sources**: [service/history/workflow/task_generator.go:34-96](), [proto/internal/temporal/server/api/persistence/v1/executions.proto:20-28]()

---

# Summary Diagram: Concepts and Core Code Entities

```mermaid
graph TD

subgraph Temporal_Core_Concepts
    WKF[Workflow Execution]
    ACT[Activities]
    TQ[Task Queues]
    NS[Namespaces]
    SH[Shards]
    MS[Mutable State]
    HE[History Events / Event Sourcing]
end

subgraph Code_Entities
    MSTATE[MutableStateImpl<br/>(service/history/workflow/mutable_state_impl.go)]
    TASKGEN[TaskGenerator<br/>(service/history/workflow/task_generator.go)]
    WFTSM[workflowTaskStateMachine<br/>(service/history/workflow/workflow_task_state_machine.go)]
    TASKREFRESH[TaskRefresher<br/>(service/history/workflow/task_refresher.go)]
    NAMESPACE[namespace.Namespace / Registry<br/>(common/namespace/namespace.go)]
    SHARDINFO[ShardInfo protobuf<br/>(proto/internal/temporal/server/api/persistence/v1/executions.proto)]
end

WKF --> MSTATE
ACT --> MSTATE
TQ --> WFTSM
TQ --> TASKREFRESH
MS --> TASKGEN
MS --> TASKREFRESH
NS --> NAMESPACE
SH --> SHARDINFO
HE -->|replayed by| MSTATE
TASKGEN -->|generates tasks| TQ

classDef concept fill:#fff,stroke:#000,stroke-width:1px;
classDef code fill:#eee,stroke:#000,stroke-width:1px;

class WKF,ACT,TQ,NS,SH,MS,HE concept;
class MSTATE,TASKGEN,WFTSM,TASKREFRESH,NAMESPACE,SHARDINFO code;
```

---

# Summary

This key concepts page defined the core building blocks of Temporal's execution model:

- **Workflows** are stateful durable executions represented by `MutableStateImpl` which holds in-memory execution info, active timers, activities, etc.
- **Activities** are units of work tracked within mutable state and dispatched through generated activity tasks.
- **Task Queues** route tasks for workflows and activities to workers. Workflow tasks and activity tasks are managed distinctly with specialized state machines.
- **Namespaces** provide tenant isolation and retention scopes mapped by the `namespace.Registry`.
- **Shards** partition the load of workflow executions with ownership represented by `ShardInfo`.
- **Mutable State and History Events** implement event sourcing: all changes come from history events, persisted consistently with generated tasks.
- **The Task Generator and Task Refresher** components produce the tasks needed to execute workflows and maintain system consistency.
- **Hierarchical State Machines (HSM) and CHASM** provide extensible state management within workflows.

Understanding these core concepts and their relations to code entities enables deeper comprehension of Temporal's implementation and extensibility.

---

**Sources**:  
- [service/history/workflow/mutable_state_impl.go:130-270]()  
- [service/history/workflow/task_generator.go:34-127]()  
- [service/history/workflow/workflow_task_state_machine.go:40-107]()  
- [service/history/workflow/task_refresher.go:20-44]()  
- [proto/internal/temporal/server/api/persistence/v1/executions.proto:33-53]()  
- [api/persistence/v1/executions.pb.go:39-53]()  
- [service/history/interfaces/mutable_state.go:44-93]()  
- [service/history/workflow/mutable_state_impl_test.go:85-199]()

---

# Page: Frontend Service

# Frontend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/dynamicconfig/constants.go](common/dynamicconfig/constants.go)
- [common/log/tag/tags.go](common/log/tag/tags.go)
- [common/metrics/metric_defs.go](common/metrics/metric_defs.go)
- [common/metrics/tags.go](common/metrics/tags.go)
- [service/frontend/errors.go](service/frontend/errors.go)
- [service/frontend/fx.go](service/frontend/fx.go)
- [service/frontend/fx_test.go](service/frontend/fx_test.go)
- [service/frontend/service.go](service/frontend/service.go)
- [service/frontend/workflow_handler.go](service/frontend/workflow_handler.go)
- [service/frontend/workflow_handler_test.go](service/frontend/workflow_handler_test.go)
- [service/fx.go](service/fx.go)
- [service/history/configs/config.go](service/history/configs/config.go)
- [service/history/fx.go](service/history/fx.go)
- [service/history/service.go](service/history/service.go)
- [service/matching/fx.go](service/matching/fx.go)
- [service/matching/service.go](service/matching/service.go)
- [service/worker/fx.go](service/worker/fx.go)
- [service/worker/replicator/replicator.go](service/worker/replicator/replicator.go)
- [service/worker/service.go](service/worker/service.go)

</details>



The Frontend Service is the external-facing gateway for all client interactions with the Temporal server. It exposes the Temporal API, validates incoming requests, routes them to internal services such as History and Matching, and returns responses to clients. It acts as the unified entry point for workflow lifecycle operations, administrative commands, and operator requests.

## Architecture Overview

The Frontend Service is initialized and composed using Uber's `fx` framework, primarily declared in the `frontend.Module` [service/frontend/fx.go:65-161](). This module wires together dependencies like configuration, interceptors, handlers, clients, and persistence managers to form a single cohesive service.

### Key Components

- **WorkflowHandler**  
  Implements the core `workflowservice.WorkflowServiceServer` gRPC interface [service/frontend/workflow_handler.go:124-160](). It validates workflow RPCs and delegates them primarily to History or Matching services. It also composes embedded handlers for activities and Nexus operations.

- **AdminHandler and OperatorHandlerImpl**  
  Handle administrative and operator-related API calls, including managing search attributes, namespace operations, remote cluster configurations, and Nexus endpoints [service/frontend/fx.go:124-139]().

- **Request Interceptors**  
  Chains of gRPC interceptors enforce cross-cutting concerns such as authentication, authorization, rate limiting, logging, telemetry, error normalization, and request forwarding across namespaces [service/frontend/fx.go:90-130]().

- **Persistence Layers**  
  The service integrates with persistence managers, including `ClusterMetadataManager` and `VisibilityManager`, to access metadata and visibility stores [service/frontend/fx.go:151-181]().  

- **Namespace Registry and Search Attribute Validation**  
  Integrated components like `namespace.Registry` and `searchattribute.Validator` ensure requests conform to namespace configurations and search attribute definitions.

### Component Relationship Diagram

```mermaid
graph TD
    Client["Client Applications"] --> Frontend["Frontend Service"]

    subgraph FrontendService["Frontend Service [service/frontend/workflow_handler.go]"]
        WH[WorkflowHandler]
        AdminH[AdminHandler]
        OperatorH[OperatorHandlerImpl]
        Interceptors[RPC Interceptor Chain]
        NR[namespace.Registry]
        SAVal[searchattribute.Validator]
        ChasmReg[chasm.Registry]
    end

    Frontend -->|gRPC Client| History["History Service [service/history/service.go]"]
    Frontend -->|gRPC Client| Matching["Matching Service [service/matching/service.go]"]

    subgraph Persistence["Persistence Layer [common/persistence]"]
        MetadataMgr[persistence.ClusterMetadataManager]
        VisibilityMgr[manager.VisibilityManager]
    end

    Frontend --> MetadataMgr
    Frontend --> VisibilityMgr

    WH --> NR
    WH --> SAVal
    WH --> ChasmReg
```

Sources:  
- [service/frontend/workflow_handler.go:101-162]()  
- [service/frontend/fx.go:65-161]()  
- [service/history/service.go:23-38]()  
- [service/matching/service.go:20-45]()

---

## Service Handlers Overview

The Frontend Service exposes several gRPC handlers that implement distinct APIs:

### Workflow Handler

The `WorkflowHandler` is the primary gRPC handler implementing `workflowservice.WorkflowServiceServer` [service/frontend/workflow_handler.go:124-160](). It performs the following functions:

- Validates requests using a `workflow.RequestValidator`.
- Resolves namespace information via `namespace.Registry`.
- Routes workflow lifecycle RPCs such as starting, signaling, querying, and terminating workflows to the History service.
- Routes task queue related RPCs such as polling and task completion to the Matching service.
- Handles embedded activity and Nexus operation handlers for activity lifecycle and Nexus commands.

This handler is a critical gateway for managing workflow lifecycles and task queues.

For a detailed deep dive, see [Workflow Handler](#2.1).

### Admin and Operator Handlers

- The **AdminHandler** implements the administrative gRPC interface `adminservice.AdminServiceServer` [service/frontend/fx.go:124](), handling tasks like managing cluster metadata, namespaces, search attributes, and debugging endpoints.
- The **OperatorHandlerImpl** implements operator APIs defined in `operatorservice.OperatorServiceServer`. It manages operational concerns such as remote cluster access, Nexus endpoint management, and enhanced debugging tools [service/frontend/fx.go:130-139]().

For more information, see [Admin and Operator Handlers](#2.2).

---

## Request Interceptor Chain

The Frontend service employs an interceptor chain for handling cross-cutting concerns consistently across all gRPC calls before they reach handlers:

- **Authorization**: Enforced by `AuthorizationInterceptorProvider`.
- **Namespace and Routing Validation**: Rate limiting, namespace validation, and request routing via `NamespaceRateLimitInterceptorProvider` and related interceptors.
- **Redirection**: Transparent forwarding of requests to active clusters in multi-datacenter deployments.
- **Telemetry and Metrics**: Collecting detailed logging, tracing, and metrics.
- **Error Normalization**: Masking internal error details from clients and consistent error responses.
- **Health Checks**: Integrated health interceptor for readiness and liveness probes.

These interceptors are wired via Uber FX in `frontend.Module` [service/frontend/fx.go:89-130](). This centralized request processing improves security, observability, and robustness.

For details, see [Request Interceptor Chain](#2.4).

---

## Rate Limiting and Quotas

To maintain stability and fair resource usage, the Frontend Service implements several layers of rate limiting and quotas configurable dynamically:

- **Cluster-wide RPS Limits:** Controls on total requests per second and burst capacities at pod level.
- **Namespace Quotas:** Limits on API requests per namespace instance to prevent noisy neighbor effects.
- **Persistence Quotas:** Throttles interactions with persistence storage layers to prevent overload, including global and namespace-scoped limits.

These limits are enforced via dynamic configuration and specialized quota managers wired into the interceptor chain [service/frontend/service.go:40-117](). The approach ensures protection against excessive client or namespace traffic while maintaining low latency for well-behaved clients.

For detailed explanation, see [Rate Limiting and Quotas](#2.3).

---

## Service Lifecycle and Initialization

The Frontend Service lifecycle is managed through `fx` lifecycle hooks to ensure graceful startup and shutdown:

1. **Initialization:**  
   During service startup, `fx` assembles the configured components including `WorkflowHandler`, `AdminHandler`, `OperatorHandlerImpl`, gRPC server, interceptors, persistence managers, and client connections [service/frontend/fx.go:140-181]().

2. **Registration:**  
   The handlers are registered on the gRPC server to serve their respective APIs. Health checks and reflection are also registered at this stage [service/frontend/fx.go:150-180]().

3. **Startup:**  
   The service begins listening on its configured gRPC listener. Readiness state is managed and published via the health server and health interceptors.

4. **Shutdown:**  
   The service observes configured drain durations allowing in-flight requests to complete. It cleans up resources, stops background processors, and finally shuts down the gRPC server gracefully [service/frontend/service.go:80-100]().

This lifecycle approach ensures high availability, clean resource management, and minimal disruption during upgrades or scaling events.

---

## Client Request Flow

The typical flow of a client request through the Frontend Service is illustrated below, showing code entity relationships for incoming API calls:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Interceptors as "interceptor.Interceptor Chain"
    participant WH as "frontend.WorkflowHandler"
    participant NR as "namespace.Registry"
    participant HC as "historyservice.HistoryServiceClient"
    participant MC as "matchingservice.MatchingServiceClient"

    Client->>Interceptors: gRPC Request (e.g., StartWorkflowExecution)
    Note right of Interceptors: Auth, Rate Limiting, Metrics

    Interceptors->>WH: Invoke Handler Method

    WH->>WH: RequestValidator.Validate()

    WH->>NR: GetNamespace(namespace.Name)
    NR-->>WH: NamespaceEntry

    alt Workflow Lifecycle (History RPC)
        WH->>HC: StartWorkflowExecution(...)
        HC-->>WH: StartWorkflowExecutionResponse
    else Task Queue Operations (Matching RPC)
        WH->>MC: PollWorkflowTaskQueue(...)
        MC-->>WH: PollWorkflowTaskQueueResponse
    end

    WH-->>Interceptors: Response / Error
    Interceptors-->>Client: gRPC Response
```

Sources:  
- [service/frontend/workflow_handler.go:160-180]()  
- [service/frontend/fx.go:90-130]()  
- [service/frontend/workflow_handler.go:125-160]()

---

## Related Child Pages

This overview links to detailed subpages covering key aspects of the Frontend Service:

| Child Page | Description |
|------------|-------------|
| [Workflow Handler](#2.1) | Deep dive into `WorkflowHandler`: validation, routing workflow lifecycle RPCs to History and Matching services. |
| [Admin and Operator Handlers](#2.2) | Details on `AdminHandler` and `OperatorHandlerImpl`: search attributes, remote clusters, Nexus endpoints, admin debugging tools. |
| [Rate Limiting and Quotas](#2.3) | Explains rate limiting with dynamic config: per-namespace, global quotas, persistence layer protections. |
| [Request Interceptor Chain](#2.4) | Breakdown of gRPC interceptor chain: authorization, logging, metrics, rate limiting, forwarding, error normalization. |

---

# Summary

The Frontend Service is the temporal server's external API gateway handling client requests for workflows, activities, administrative functions, and operational commands. It initializes key dependencies and handlers inside the `fx` module, exposes primary gRPC handlers, enforces policy via interceptors, and integrates with internal services like History and Matching via client stubs. The layered enforcement of rate limiting and quotas further stabilizes operation under load. The service lifecycle is carefully managed to ensure smooth startup and graceful shutdowns.

This parent page frames the Frontend service at a high level. Each key subcomponent and feature area is covered in dedicated child pages for in-depth exploration.

---

End of Frontend Service overview.

Sources:  
- [service/frontend/fx.go:65-161]()  
- [service/frontend/workflow_handler.go:100-162]()  
- [service/frontend/service.go:40-117]()  
- [service/history/service.go:20-40]()  
- [service/matching/service.go:20-45]()

---

# Page: Workflow Handler

# Workflow Handler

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
- [cmd/tools/elasticsearch/main.go](cmd/tools/elasticsearch/main.go)
- [common/dynamicconfig/constants.go](common/dynamicconfig/constants.go)
- [common/log/tag/tags.go](common/log/tag/tags.go)
- [common/metrics/metric_defs.go](common/metrics/metric_defs.go)
- [common/metrics/runtime.go](common/metrics/runtime.go)
- [common/metrics/tags.go](common/metrics/tags.go)
- [common/testing/mocksdk/client_mock.go](common/testing/mocksdk/client_mock.go)
- [common/testing/mocksdk/generate.go](common/testing/mocksdk/generate.go)
- [common/testing/mocksdk/generate.sh](common/testing/mocksdk/generate.sh)
- [common/testing/mocksdk/worker_mock.go](common/testing/mocksdk/worker_mock.go)
- [common/testing/mocksdk/workflowrun_mock.go](common/testing/mocksdk/workflowrun_mock.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [service/frontend/errors.go](service/frontend/errors.go)
- [service/frontend/fx.go](service/frontend/fx.go)
- [service/frontend/fx_test.go](service/frontend/fx_test.go)
- [service/frontend/namespace_handler.go](service/frontend/namespace_handler.go)
- [service/frontend/namespace_handler_test.go](service/frontend/namespace_handler_test.go)
- [service/frontend/service.go](service/frontend/service.go)
- [service/frontend/workflow_handler.go](service/frontend/workflow_handler.go)
- [service/frontend/workflow_handler_test.go](service/frontend/workflow_handler_test.go)
- [service/fx.go](service/fx.go)
- [service/history/configs/config.go](service/history/configs/config.go)
- [service/history/fx.go](service/history/fx.go)
- [service/history/service.go](service/history/service.go)
- [service/matching/fx.go](service/matching/fx.go)
- [service/matching/service.go](service/matching/service.go)
- [service/worker/fx.go](service/worker/fx.go)
- [service/worker/replicator/replicator.go](service/worker/replicator/replicator.go)
- [service/worker/service.go](service/worker/service.go)
- [tests/mixedbrain/go.mod](tests/mixedbrain/go.mod)
- [tests/mixedbrain/go.sum](tests/mixedbrain/go.sum)
- [tools/elasticsearch/handler_test.go](tools/elasticsearch/handler_test.go)

</details>



## Purpose and Scope

The Workflow Handler is the central gRPC API implementation within the **Frontend Service** that fulfills workflow lifecycle operations exposed to external clients. It implements the `WorkflowServiceServer` interface defined in the Temporal API. This handler serves as the principal entry point for managing workflow requests such as starting workflows, sending signals, querying workflow states, and coordinating task execution with workers.

Its core responsibilities include validating incoming requests, resolving namespaces, and routing these requests to backend services, primarily the **History** and **Matching** services, which are stateful and stateless components respectively.

**Source:** [service/frontend/workflow_handler.go:1-162]()

---

## Architecture and Structure

The `WorkflowHandler` struct implements `workflowservice.UnsafeWorkflowServiceServer` and bundles integration with various subsystems needed for managing workflow RPCs, including validation, namespace lookups, payload serialization, and routing to backend services.

### WorkflowHandler Structure Overview

```mermaid
graph TB
    WFHandler["WorkflowHandler\n(service/frontend/workflow_handler.go)"]

    subgraph Core_Depdencies
        Config["Config\n(service/frontend/service.go)"]
        Validator["workflow.RequestValidator"]
        TokenSerializer["tasktoken.Serializer\n(common/tasktoken/serializer.go)"]
        VersionChecker["headers.VersionChecker\n(common/headers/version_checker.go)"]
        NamespaceHandler["namespaceHandler\n(service/frontend/namespace_handler.go)"]
        SAValidator["searchattribute.Validator"]
    end

    subgraph Service_Clients
        HistoryClient["historyservice.HistoryServiceClient\n(api/historyservice/v1)"]
        MatchingClient["matchingservice.MatchingServiceClient\n(api/matchingservice/v1)"]
        WorkerDeploymentClient["workerdeployment.Client\n(service/worker/workerdeployment)"]
        SchedulerClient["schedulerpb.SchedulerServiceClient\n(service/frontend/workflow_handler.go)"]
    end

    subgraph Persistence_and_Storage
        VisibilityMgr["manager.VisibilityManager\n(common/persistence/visibility/manager)"]
        ClusterMetadataMgr["persistence.ClusterMetadataManager"]
        PayloadSerializer["serialization.Serializer"]
        NamespaceRegistry["namespace.Registry\n(common/namespace/registry.go)"]
        ArchiverProvider["archiver.Provider.ArchiverProvider"]
    end

    WFHandler --> Config
    WFHandler --> Validator
    WFHandler --> TokenSerializer
    WFHandler --> VersionChecker
    WFHandler --> NamespaceHandler
    WFHandler --> SAValidator

    WFHandler --> HistoryClient
    WFHandler --> MatchingClient
    WFHandler --> WorkerDeploymentClient
    WFHandler --> SchedulerClient

    WFHandler --> VisibilityMgr
    WFHandler --> ClusterMetadataMgr
    WFHandler --> PayloadSerializer
    WFHandler --> NamespaceRegistry
    WFHandler --> ArchiverProvider
```

This structure indicates the wide integration surface the handler covers, acting as the frontend gateway routing requests to backend systems and providing extensive pre-call validation.

### Key Components Explained

- **RequestValidator**: Validates incoming workflow requests, e.g., checking required fields, correct IDs, etc.
- **NamespaceHandler**: Resolves namespaces from names to internal representations and enforces namespace-specific logic.
- **SearchAttribute Validator**: Validates and normalizes search attributes supplied with requests.
- **History Service Client**: Handles lifecycle methods that change workflow state (e.g., Start, Signal, Complete).
- **Matching Service Client**: Manages task queue related APIs, such as task polling by workers.
- **Worker Deployment Client** & **Scheduler Client**: Integrate with worker versioning and workflow scheduling subsystems.
- **Visibility Manager**: Handles visibility/performance queries and listing workflows using visibility storage.

**Sources:**
- [service/frontend/workflow_handler.go:121-162]()
- [service/frontend/fx.go:125-160]()
- [service/frontend/service.go:10-160]()

---

## Request Processing Flow

The Workflow Handler follows a canonical pattern for all exposed RPC methods:

1. **Validate input request**: Use `RequestValidator` and custom logic to check request fields and identities.
2. **Namespace resolution**: Resolve the textual namespace to internal registry entries.
3. **Enrich request**: Attach internal namespace ID and apply default values like retry policies and timeouts.
4. **Route request**:
   - To **HistoryService** for workflow state mutations.
   - To **MatchingService** for task queue polling and related queries.
5. **Normalize and return response** to the client.

Below is an example sequence flow for `StartWorkflowExecution`:

```mermaid
sequenceDiagram
    participant Client as "SDK Client"
    participant WH as "WorkflowHandler"
    participant Namespace as "namespace.Registry"
    participant Validator as "RequestValidator"
    participant HistoryService as "historyservice.HistoryServiceClient"

    Client ->> WH: StartWorkflowExecutionRequest
    WH ->> Validator: ValidateStartWorkflowExecution()
    Validator -->> WH: ValidationResult

    WH ->> Namespace: GetNamespace(namespace string)
    Namespace -->> WH: NamespaceEntry

    Note over WH: Enrich request with NamespaceID\nand apply defaults

    WH ->> HistoryService: StartWorkflowExecution(request with internal IDs)
    HistoryService -->> WH: StartWorkflowExecutionResponse

    WH -->> Client: StartWorkflowExecutionResponse
```

This design encapsulates consistent validation, namespace scoping, and routing logic for all workflow lifecycle RPCs.

**Sources:**
- [service/frontend/workflow_handler.go:126-158]()
- [service/frontend/workflow_handler.go:42-150]()

---

## Common Validation Logic

The Workflow Handler enforces extensive request validation to protect backend services from malformed or malicious inputs.

| Target                     | Error Type                        | Reference File / Lines                    |
|----------------------------|---------------------------------|------------------------------------------|
| Nil or missing requests    | `errRequestNotSet`               | [service/frontend/errors.go:7-25]()      |
| Workflow ID                | `errWorkflowIDNotSet`            | [service/frontend/errors.go:10]()        |
| Run ID (UUID check)        | `errInvalidRunID`                | [service/frontend/errors.go:15]()        |
| Signal Name                | `errSignalNameNotSet`            | [service/frontend/errors.go:14]()        |
| Identity (max length)      | `errIdentityTooLong`             | [service/frontend/errors.go:32]()        |
| Search Attributes          | Validation & unaliasing          | [service/frontend/workflow_handler.go:151]() |

These frontloaded checks occur before any stateful backend RPC is invoked, reducing unnecessary load and ensuring API correctness.

**Sources:**
- [service/frontend/errors.go:7-65]()
- [service/frontend/workflow_handler.go:140-160]()

---

## Workflow Lifecycle Operations

### StartWorkflowExecution

Key logic executed when starting workflows includes:

- **Timeout normalization:** Ensures execution, run, and task timeouts are within valid system ranges.
- **Retry policy validation:** Checks for mutually exclusive fields and applies defaults if missing, retrieved dynamically from `getDefaultWorkflowRetrySettings` [service/frontend/workflow_handler.go:138-139]() .
- **Search attribute validation:** Checks and unaliases search attributes using the configured `searchattribute.Validator`.
- **Namespace enrichment:** Includes namespace ID and sets namespace-specific limits.
- **Routing:** Delegates validated and enriched request to the History service.

```mermaid
graph TD
    A[StartWorkflowExecutionRequest]
    V[Validate Start Args & Retry Policy]
    N[Namespace Resolution & Enrichment]
    SA[SearchAttributes Validation & Unaliasing]
    H[Call HistoryService.StartWorkflowExecution]
    R[Return Response]

    A --> V --> N --> SA --> H --> R
```

---

### ExecuteMultiOperation

This RPC allows the client to atomically perform multiple workflow updates in a single request.

- All operations must belong to the same workflow ID.
- Validates inputs similarly to other lifecycle operations.
- Delegated directly to the History service after enrichment.

---

### PollWorkflowTaskQueue

This RPC is the front door for worker polling on workflow tasks.

- Validates long-polling context deadlines with a built-in "tail room" to avoid deadline exhaustion during polling [service/frontend/workflow_handler.go:104-109]().
- Registers the poll request context in `outstandingPollers` to allow graceful cancellation when namespaces become inactive or when shutting down [service/frontend/workflow_handler.go:158-162]().
- Forwards the call to the Matching service which manages dispatching tasks to workers.

```mermaid
sequenceDiagram
    participant Worker as "SDK Worker"
    participant WH as "WorkflowHandler"
    participant Matching as "MatchingServiceClient"

    Worker->>WH: PollWorkflowTaskQueueRequest (long poll)
    WH->>WH: Validate context deadline with tail room
    WH->>WH: Register poll context in outstandingPollers
    WH->>Matching: Forward Poll request
    Matching-->>WH: PollWorkflowTaskQueueResponse
    WH-->>Worker: Return response
```

---

## Batch Operations

The Workflow Handler supports batch operations on workflows through `StartBatchOperation` requests, allowing streamlined and scalable execution of batch commands like Terminate, Signal, or Cancel on multiple workflows.

Batch operations use a system workflow on a reserved task queue:

1. **Validation:** The batch request is validated by the batcher subsystem to assert correctness of inputs.
2. **Workflow Start:** Starts a system workflow execution on the `TemporalSystemBatcherTaskQueue`.
3. **Activities:** The batch workflow then dispatches activities that page visibility data and perform the batch operations on listed workflows.

```mermaid
graph TD
    Req[StartBatchOperationRequest]
    Val[batcher.ValidateBatchOperation]
    StartWf[StartBatchSystemWorkflow]
    Workflow[BatchWorkflowProtobuf]
    Activity[BatchActivityWithProtobuf]

    Req --> Val --> StartWf --> Workflow --> Activity
```

This design decouples batch execution from synchronous RPC handlers, enabling robust large-scale batch workflows.

**Sources:**
- [service/frontend/workflow_handler.go]()
- [service/worker/batcher/batcher.go]()
- [service/worker/batcher/workflow.go]()
- [service/worker/batcher/activities.go]()

---

## Service Integration Details

### History Service

Workflow state mutation RPCs such as Start, Signal, Respond, Terminate are delegated to the History service through the `historyClient`.

- The History service is stateful, handling shard-aware mutable state and event history.
- The handler enriches requests with internal namespace IDs and validates metadata before forwarding.
- Calls are gRPC routed via `historyservice.HistoryServiceClient`.

---

### Matching Service

Task queue operations—primarily worker polling requests (`PollWorkflowTaskQueue` and `PollActivityTaskQueue`)—are routed to the Matching service.

- Matching orchestrates task queues and dispatches tasks to workers based on load and queue state.
- The Workflow Handler acts as a proxy forwarding validated RPC requests to this service using `matchingClient`.

---

### Visibility Manager

Workflow search, listing, and count RPCs utilize the Visibility Manager to query visibility storage.

- Visibility operations consider dynamic configuration limits and namespace-specific settings.
- The handler validates search attributes and query parameters against permitted indexes before querying visibility storage.

**Sources:**
- [service/frontend/workflow_handler.go:142]()
- [service/frontend/service.go:36-150]()
- [common/dynamicconfig/constants.go:40-50]()

---

## Quotas and Rate Limiting

Enforcement of rate limits ensures fair usage and system stability at the Frontend handler level.

- **Namespace-level quotas:** Applied using dynamic config parameters such as `MaxNamespaceRPSPerInstance`.
- **Global quotas:** For example, `GlobalNamespaceRPS` to cap total request throughput.
- **Long running request tracking:** APIs like `PollWorkflowTaskQueue` have stronger concurrency limits.
- **Worker Deployment throttling:** Worker deployment operations use dedicated rate limiters and coupling to dynamic read RPS config.

These rate limits reside mostly outside the handler itself but influence its control flow and error responses.

**Sources:**
- [service/frontend/service.go:59-80]()
- [service/frontend/workflow_handler.go:135-160]()
- [common/dynamicconfig/constants.go:20-60]()

---

# Summary Mermaid Diagram: Frontend Workflow Handler Ecosystem

```mermaid
graph LR
    SDKClient["SDK Client"]
    FrontendFE["Frontend Service"]
    WorkflowHandler["WorkflowHandler\n(service/frontend/workflow_handler.go)"]
    NamespaceRegistry["namespace.Registry\n(common/namespace/registry.go)"]
    RequestValidator["RequestValidator"]
    HistoryClient["HistoryServiceClient\n(api/historyservice/v1)"]
    MatchingClient["MatchingServiceClient\n(api/matchingservice/v1)"]
    VisibilityMgr["VisibilityManager\n(common/persistence/visibility/manager)"]
    WorkerDeploymentClient["WorkerDeploymentClient"]
    SchedulerClient["SchedulerClient"]
    ArchiverProvider["ArchiverProvider"]

    SDKClient -->|RPC Call| WorkflowHandler
    WorkflowHandler --> RequestValidator
    WorkflowHandler --> NamespaceRegistry
    WorkflowHandler --> HistoryClient
    WorkflowHandler --> MatchingClient
    WorkflowHandler --> VisibilityMgr
    WorkflowHandler --> WorkerDeploymentClient
    WorkflowHandler --> SchedulerClient
    WorkflowHandler --> ArchiverProvider
```

This diagram highlights the handler as the frontend nexus, connecting client requests to Temporal services and storage layers.

---

# Summary

The Workflow Handler is a vital frontend gateway in Temporal, ensuring that all workflow lifecycle requests are validated, enriched with namespace context, and routed to the appropriate backend service. It shields internal services via comprehensive validation and config-driven policies, coordinates batch and worker deployment workflows, and supports advanced client capabilities such as multi-operations and long-polling.

By decoupling routing and validation, the handler facilitates the modular architecture of Temporal’s multi-service platform and guarantees robust and efficient workflow execution management.

---

**Sources:**

- [service/frontend/workflow_handler.go:1-162]()
- [service/frontend/workflow_handler.go:100-120]()
- [service/frontend/fx.go:80-160]()
- [service/frontend/service.go:10-160]()
- [service/frontend/errors.go:5-65]()
- [service/worker/batcher/batcher.go]()
- [service/worker/batcher/workflow.go]()
- [service/worker/batcher/activities.go]()
- [common/dynamicconfig/constants.go:20-70]()

---

# Page: Admin and Operator Handlers

# Admin and Operator Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/adminservice/v1/request_response.pb.go](api/adminservice/v1/request_response.pb.go)
- [api/adminservice/v1/service.pb.go](api/adminservice/v1/service.pb.go)
- [api/adminservicemock/v1/service.pb.mock.go](api/adminservicemock/v1/service.pb.mock.go)
- [api/historyservice/v1/request_response.pb.go](api/historyservice/v1/request_response.pb.go)
- [api/persistence/v1/nexus.go-helpers.pb.go](api/persistence/v1/nexus.go-helpers.pb.go)
- [api/persistence/v1/nexus.pb.go](api/persistence/v1/nexus.pb.go)
- [client/admin/client.go](client/admin/client.go)
- [common/metrics/defs.go](common/metrics/defs.go)
- [common/nexus/endpoint_registry.go](common/nexus/endpoint_registry.go)
- [common/nexus/endpoint_registry_test.go](common/nexus/endpoint_registry_test.go)
- [common/persistence/cassandra/nexus_endpoint_store.go](common/persistence/cassandra/nexus_endpoint_store.go)
- [common/persistence/nexus_endpoint_manager.go](common/persistence/nexus_endpoint_manager.go)
- [common/persistence/sql/nexus_endpoint_store.go](common/persistence/sql/nexus_endpoint_store.go)
- [common/primitives/task_queues.go](common/primitives/task_queues.go)
- [common/tqid/task_queue_validator.go](common/tqid/task_queue_validator.go)
- [common/tqid/task_queue_validator_test.go](common/tqid/task_queue_validator_test.go)
- [proto/internal/temporal/server/api/adminservice/v1/request_response.proto](proto/internal/temporal/server/api/adminservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/adminservice/v1/service.proto](proto/internal/temporal/server/api/adminservice/v1/service.proto)
- [proto/internal/temporal/server/api/historyservice/v1/request_response.proto](proto/internal/temporal/server/api/historyservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/persistence/v1/nexus.proto](proto/internal/temporal/server/api/persistence/v1/nexus.proto)
- [service/frontend/admin_handler.go](service/frontend/admin_handler.go)
- [service/frontend/admin_handler_test.go](service/frontend/admin_handler_test.go)
- [service/frontend/nexus_endpoint_client.go](service/frontend/nexus_endpoint_client.go)
- [service/frontend/operator_handler.go](service/frontend/operator_handler.go)
- [service/frontend/operator_handler_test.go](service/frontend/operator_handler_test.go)
- [service/history/api/command_attr_validator.go](service/history/api/command_attr_validator.go)
- [service/history/api/command_attr_validator_test.go](service/history/api/command_attr_validator_test.go)
- [service/history/handler.go](service/history/handler.go)
- [service/matching/handler_test.go](service/matching/handler_test.go)
- [service/matching/nexus_endpoint_client.go](service/matching/nexus_endpoint_client.go)
- [tests/nexus_endpoint_test.go](tests/nexus_endpoint_test.go)

</details>



This page covers the two secondary handler implementations within the Frontend Service: `AdminHandler` (serving `adminservice.AdminService`) and `OperatorHandlerImpl` (serving `operatorservice.OperatorService`). Both run alongside `WorkflowHandler` on the same Frontend gRPC server, exposing distinct administrative and operational capabilities.

- **AdminHandler** offers internal debugging, shard inspection, raw history access, replication control, and cluster metadata operations targeted at server operators and internal tooling.
- **OperatorHandlerImpl** provides the public operator-facing API for managing search attributes, namespace lifecycle (including deletion), remote cluster configuration, and Nexus endpoint management.

For more details on the main Workflow lifecycle, see [Workflow Handler](2.1). For rate limiting and gRPC interceptors wrapping these handlers, see [Rate Limiting and Quotas](2.3) and [Request Interceptor Chain](2.4).

---

## Handler Registration in the Frontend Service

Both `AdminHandler` and `OperatorHandlerImpl` are created inside the Frontend Service's dependency injection module (fx) and registered on the shared Frontend gRPC server together with `WorkflowHandler`.

**Diagram: Frontend Service Handler Registration and Key External Dependencies**

```mermaid
graph TD
    subgraph "Frontend_gRPC_Server"
        WH["WorkflowHandler\n(workflowservice.WorkflowServiceServer)"]
        AH["AdminHandler\n(adminservice.AdminServiceServer)"]
        OH["OperatorHandlerImpl\n(operatorservice.OperatorServiceServer)"]
    end

    AH -->|"historyClient" HS["HistoryService\n(historyservice.HistoryServiceClient)"]
    AH -->|"membershipMonitor" MM["MembershipMonitor\n(membership.Monitor)"]
    AH -->|"clusterMetadataManager" PERS["PersistenceLayer\n(persistence.ClusterMetadataManager)"]
    OH -->|"sdkClientFactory" WS["WorkerService\n(sdk.ClientFactory)"]
    OH -->|"nexusEndpointClient" NEC["NexusEndpointClient\n(MatchingService)"]
    OH -->|"clusterMetadataManager" PERS
    WH -->|"historyClient" HS
    WH -->|"matchingClient" MS["MatchingService"]
```

Sources: [service/frontend/admin_handler.go:87-128](), [service/frontend/operator_handler.go:46-66]()

---

## AdminHandler

### Structure and Dependencies

`AdminHandler` is implemented in [service/frontend/admin_handler.go:82-117]() and implements `adminservice.AdminServiceServer` interface [service/frontend/admin_handler.go:158-161](). It is instantiated via the constructor `NewAdminHandler` ([service/frontend/admin_handler.go:119-153]()).

Key fields:

| Field | Type | Purpose |
| --- | --- | --- |
| `namespaceDLQHandler` | `nsreplication.DLQMessageHandler` | Handles namespace replication dead letter queue messages |
| `eventSerializer` | `serialization.Serializer` | Serialization/deserialization of raw persistence history events |
| `visibilityMgr` | `manager.VisibilityManager` | Access to visibility store (search attributes, executions) |
| `clusterMetadataManager` | `persistence.ClusterMetadataManager` | Management of persisted cluster metadata |
| `historyClient` | `historyservice.HistoryServiceClient` | Client for forwarding shard, replication, and history RPC calls |
| `membershipMonitor` | `membership.Monitor` | Monitors cluster membership, used in health checks and lookup |
| `saMapperProvider` | `searchattribute.MapperProvider` | Provides mapping from search attribute names to types |
| `saValidator` | `*searchattribute.Validator` | Validates search attribute types and total sizes |
| `historyHealthChecker` | `HealthChecker` | Aggregates deep health check responses from history hosts |
| `taskManager` | `persistence.TaskManager` | Manages persistence tasks such as DLQ messages |
| `taskCategoryRegistry` | `tasks.TaskCategoryRegistry` | Maintains registry for task categories relevant to DLQ |
| `chasmRegistry` | `*chasm.Registry` | Metadata registry for CHASM components used in workflows |

Detailed roles and integrations emphasize internal state inspection, deep health monitoring, and direct cluster metadata management.

### Lifecycle

`AdminHandler` includes lifecycle management methods that update the server's health status:

- `Start()` changes the handler's status to serving and updates the health server accordingly [service/frontend/admin_handler.go:238-243]().
- `Stop()` transitions to not serving and updates the health server status [service/frontend/admin_handler.go:244-256]().

### Supported Operations

The `AdminHandler` exposes comprehensive administrative RPCs defined by the `adminservice` protobuf API ([proto/internal/temporal/server/api/adminservice/v1/request_response.proto]()).

Important operation categories include:

#### Debugging and State Inspection RPCs
| RPC | Purpose |
| --- | --- |
| `DescribeMutableState` | Returns mutable state of a workflow execution, both cached and database versions, for debugging [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:54-71]() |
| `RebuildMutableState` | Rebuilds a workflow's mutable state from persisted history to recover from corruption [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:35-40]() |
| `ImportWorkflowExecution` | Imports workflow executions with history batches, seeding workflow state [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:42-52]() |
| `DescribeHistoryHost` | Returns shard and namespace info for a specific host [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:74-88]() |
| `GetShard` / `CloseShard` | Retrieve or close a specific shard on a history service host [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:90-102]() |
| `ListHistoryTasks` / `RemoveTask` | Enumerate or remove tasks by shard and category [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:104-136]() |

#### Raw History Access
| RPC | Purpose |
| --- | --- |
| `GetWorkflowExecutionRawHistoryV2` | Stream raw serialized history event data for workflow executions, primarily for debugging [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:142-159]() |

#### Replication and Dead Letter Queue (DLQ) Management
| RPC | Purpose |
| --- | --- |
| `GetReplicationMessages` | Fetch replication messages for active and standby clusters to sync state [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:179-186]() |
| `GetNamespaceReplicationMessages` | Retrieve namespace-specific replication data [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:188-200]() |
| `GetDLQReplicationMessages` | List DLQ replication tasks for reprocessing [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:202-208]() |
| `ReapplyEvents` | Force reapplication of workflow events to fix stale or missing data [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:211-216]() |

#### Cluster Metadata and Remote Cluster Configuration
| RPC | Purpose |
| --- | --- |
| `DescribeCluster`, `ListClusters`, `AddOrUpdateRemoteCluster`, `RemoveRemoteCluster` | Cluster and remote cluster lifecycle and metadata management |

#### Search Attributes Management (Legacy API)
| RPC | Purpose |
| --- | --- |
| `AddSearchAttributes`, `RemoveSearchAttributes`, `GetSearchAttributes` | Manage search attributes internally (deprecated in favor of Operator APIs) |

### Internal Routing and Components

**Diagram: AdminHandler Internal RPC Routing**

```mermaid
flowchart LR
    AH["AdminHandler\n(service/frontend/admin_handler.go)"]

    AH -->|"DescribeMutableState,\nGetShard,\nCloseShard,\nListHistoryTasks"| HC["historyClient\n(historyservice.HistoryServiceClient)"]
    AH -->|"AddOrUpdateRemoteCluster,\nListClusters"| CMM["clusterMetadataManager\n(persistence.ClusterMetadataManager)"]
    AH -->|"GetNamespaceReplicationMessages,\nMergeDLQMessages"| NSDLQ["namespaceDLQHandler\n(nsreplication.DLQMessageHandler)"]
    AH -->|"AddSearchAttributes,\nGetSearchAttributes"| SAM["saManager\n(searchattribute.Manager)"]
    AH -->|"DeepHealthCheck"| HHC["historyHealthChecker\n(HealthChecker)"]
```

Sources:  
- [service/frontend/admin_handler.go:82-164]()  
- [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:35-216]()

---

## OperatorHandlerImpl

### Structure and Dependencies

`OperatorHandlerImpl` is implemented in [service/frontend/operator_handler.go:48-66]() and implements the `OperatorHandler` interface [service/frontend/operator_handler.go:44](). The constructor is `NewOperatorHandlerImpl` ([service/frontend/operator_handler.go:95-118]()).

Key fields:

| Field | Type | Purpose |
| --- | --- | --- |
| `sdkClientFactory` | `sdk.ClientFactory` | Used to start internal workflows like namespace deletion; SDK client instantiation |
| `visibilityMgr` | `manager.VisibilityManager` | Visibility store interface to handle visibility store operations, including search attributes |
| `saManager` | `searchattribute.Manager` | Manages search attribute definitions, persistence, and versioning |
| `clusterMetadataManager` | `persistence.ClusterMetadataManager` | Persists cluster metadata for remote cluster management |
| `clusterMetadata` | `clustermetadata.Metadata` | Provides current cluster metadata and configuration |
| `nexusEndpointClient` | `*NexusEndpointClient` | Client to manage Nexus endpoints with persistence and Matching service integration |

### Lifecycle Management

- `Start()` transitions the operator handler to serving status on the shared health server [service/frontend/operator_handler.go:121-129]().
- `Stop()` sets the status to not serving accordingly [service/frontend/operator_handler.go:130-139]().

### Search Attribute Management

The operator's key administrative feature is management of extended search attributes used in visibility queries, supporting both Elasticsearch and SQL visibility backends.

#### AddSearchAttributes RPC Flow

1. Validate request:
   - Must not be nil
   - Must have at least one search attribute
   - Search attribute names must not be reserved keywords
   - Types must be known enum values
   [service/frontend/operator_handler.go:141-160]()

2. Determine visibility store type. If using Elasticsearch, follow the ES code path; otherwise, SQL path.

##### Elasticsearch Path

- Fetch current search attributes mapping from the store (`saManager.GetSearchAttributes`) [service/frontend/operator_handler.go:198-202]().
- Call `VisibilityManager.AddSearchAttributes` to update the ES index mappings [service/frontend/operator_handler.go:231-235]().
- Persist the updated search attributes mapping using `saManager.SaveSearchAttributes` [service/frontend/operator_handler.go:235-238]().

##### SQL Path

- SQL visibility uses pre-allocated fields such as `CustomKeywordField01` for different data types.
- Load existing namespace-level aliases.
- Find available pre-allocated alias fields to assign to new search attributes while matching the correct type.
- Update the namespace configuration with new alias mappings via `clientFactory.UpdateNamespace` to persist [service/frontend/operator_handler.go:241-329]().

Error handling during any step aborts the operation with detailed error messages, ensuring robust operator experience.

**Diagram: AddSearchAttributes Dispatch and Processing Flow**

```mermaid
flowchart TD
    REQ["AddSearchAttributesRequest"] --> VALID{"Validate\nRequest & Attributes"}
    VALID -->|"Valid"| STORE_TYPE{"Store Type ==\nelasticsearch.PersistenceName?"}
    STORE_TYPE -->|"Yes"| ES_PATH["addSearchAttributesElasticsearch\n(service/frontend/operator_handler.go)"]
    STORE_TYPE -->|"No"| SQL_PATH["addSearchAttributesSQL\n(service/frontend/operator_handler.go)"]

    ES_PATH --> VM_ADD["VisibilityManager.AddSearchAttributes"]
    VM_ADD --> SA_SAVE["saManager.SaveSearchAttributes"]

    SQL_PATH --> NS_ALIASES["Load Namespace CustomSearchAttributeAliases"]
    NS_ALIASES --> ALIAS_ASSIGN["Find Unused Pre-allocated Alias"]
    ALIAS_ASSIGN --> NS_UPDATE["Update Namespace with New Aliases\n(clientFactory.UpdateNamespace)"]
```

Sources: [service/frontend/operator_handler.go:138-329]()

### Namespace Lifecycle Management (DeleteNamespace)

`OperatorHandlerImpl` supports soft deletion of namespaces by invoking a `deletenamespace` system workflow through the SDK client factory. This approach:

- Marks the namespace as deleted in persistent state
- Triggers asynchronous cleanup of executions and resources within the namespace
- Broadcasts changes to other subsystems for eventual consistent removal

This workflow-driven deletion provides robust, scalable lifecycle management decoupled from direct synchronous delete calls.

### Nexus Endpoint Management

Nexus endpoints are part of the Nexus operations framework for cross-service coordination.

- `OperatorHandlerImpl` exposes API methods that proxy directly to `NexusEndpointClient`.
- `NexusEndpointClient` manages CRUD operations on Nexus endpoints via:
  - Persistent stores (SQL or Cassandra)
  - Coordination with Matching Service to route or forward endpoint requests

This client caches endpoint records and synchronizes updates across persistence and the Matching component for fast and consistent access.

---

## Comparison: AdminHandler vs OperatorHandlerImpl

| Aspect | AdminHandler | OperatorHandlerImpl |
|---|---|---|
| gRPC Service Interface | `adminservice.AdminService` | `operatorservice.OperatorService` |
| Primary Audience | Internal server operators, debugging, devops | Public cluster operators, namespace admins |
| Search Attribute Management | Legacy internal API, mostly deprecated | Public, flexible API supporting ES and SQL stores with namespace scoping |
| Raw History Access | Supported via debug RPCs | Not supported |
| DLQ Handling | Full DLQ and replication task management | Not supported |
| Namespace Deletion Support | None | Yes, via system workflow |
| Remote Cluster Config | Full cluster metadata and remote cluster management | Operator-level cluster config management |
| Nexus Endpoint Management | None | Full endpoint CRUD with Matching integration |

---

## Error Handling and Validation

Both handlers integrate rigorous validation for all incoming requests to ensure data integrity and meaningful error reporting:

| Validation | Condition | Resulting Error |
|---|---|---|
| Request nil | Incoming RPC payload is nil | `InvalidArgument` with descriptive message |
| Empty search attributes | No attributes specified in `AddSearchAttributes` | `InvalidArgument` |
| Reserved search attribute names | Attribute name conflicts with reserved keys | `InvalidArgument` with detailed info |
| Unknown attribute type | Attribute type outside defined enum set | `InvalidArgument` |
| Persistence / Interface error | Errors when accessing visibility, metadata, or client updates | Wrapped error with detailed context |
| Namespace update failure | Failure during namespace metadata update | Propagate error to caller |

Such validations safeguard both internal consistency and external API usability.

---

# Summary

The `AdminHandler` and `OperatorHandlerImpl` are complementary administrative interfaces in the Temporal Frontend service.

- `AdminHandler` focuses on internal server debugging, health status, shard inspection, and low-level replication and cluster metadata operations.
- `OperatorHandlerImpl` empowers external operators to manage search attributes, drive namespace lifecycle workflows (like deletion), configure remote clusters, and administer Nexus endpoint records.

Together, these handlers ensure Temporal operators can control, inspect, and administer a cluster with robust safety, scalability, and extensibility.

---

Sources:  
- [service/frontend/admin_handler.go:82-174]()  
- [service/frontend/operator_handler.go:46-136]()  
- [proto/internal/temporal/server/api/adminservice/v1/request_response.proto:35-216]()

---

# Page: Rate Limiting and Quotas

# Rate Limiting and Quotas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/frontend/client_gen.go](client/frontend/client_gen.go)
- [client/frontend/metric_client_gen.go](client/frontend/metric_client_gen.go)
- [client/frontend/retryable_client_gen.go](client/frontend/retryable_client_gen.go)
- [common/api/metadata.go](common/api/metadata.go)
- [common/rpc/interceptor/logtags/workflow_service_server_gen.go](common/rpc/interceptor/logtags/workflow_service_server_gen.go)
- [common/rpc/interceptor/redirection.go](common/rpc/interceptor/redirection.go)
- [common/rpc/interceptor/redirection_test.go](common/rpc/interceptor/redirection_test.go)
- [common/testing/mockapi/workflowservicemock/v1/service_grpc.pb.mock.go](common/testing/mockapi/workflowservicemock/v1/service_grpc.pb.mock.go)
- [service/frontend/configs/quotas.go](service/frontend/configs/quotas.go)
- [service/frontend/configs/quotas_test.go](service/frontend/configs/quotas_test.go)

</details>



## Purpose and Scope

This document details the implementation of rate limiting and quota enforcement in the Temporal Frontend service. It explains how the Frontend applies rate limits and quotas dynamically, based on runtime-configurable parameters via the dynamic config system and quota configuration. The focus is on how different rate limits are layered and enforced, including global, per-namespace, per-API, and priority-based rate limiting.

## Overview

Temporal's Frontend service enforces rate limits and quotas to protect cluster resources, ensure fair access by namespaces, and differentiate API request priorities. This is achieved through a hierarchy of rate limiting mechanisms that include:

- Global limits across all namespaces.
- Namespace-scoped limits.
- API-specific quotas with priority classification.
- Special limit configurations for long-running and operator-level APIs.

Rate limiting enforcement is integrated into the gRPC request handling pipeline via interceptors supplied through the dependency injection (`fx`) framework.

## Architecture of Rate Limiting and Quotas in Frontend

```mermaid
graph TB
    IncomingRequest["Incoming gRPC Request"]

    subgraph "Frontend Rate Limiting Layer"
        GLimiter["GlobalRequestRateLimiter (GlobalRPS)"]
        PriorityRouter["PriorityRouter (APIToPriority mapping)"]
        NSLimiter["NamespaceRateLimiter (MaxNamespaceRPSPerInstance, GlobalNamespaceRPS)"]
        APILimiter["APISpecificQuotaLimiter"]
        WDRLimiter["WorkerDeploymentReadRateLimiter"]
    end

    subgraph "DynamicConfig & Quota Config"
        DConfig["dynamicconfig.ConfigCollection"]
        QuotaConfig["configs.QuotasConfig"]
    end

    IncomingRequest --> GLimiter
    GLimiter --> PriorityRouter
    PriorityRouter --> NSLimiter
    NSLimiter --> APILimiter
    APILimiter --> WDRLimiter

    DConfig --> GLimiter
    DConfig --> NSLimiter
    QuotaConfig --> APILimiter
    QuotaConfig --> WDRLimiter
```

- `GlobalRequestRateLimiter` regulates the overall Frontend throughput across instances.
- `PriorityRouter` categorizes requests into priority buckets based on API name and headers.
- `NamespaceRateLimiter` scopes quota limits by namespace.
- `APISpecificQuotaLimiter` applies per-API quotas with priority ordering.
- `WorkerDeploymentReadRateLimiter` is a specialized quota to limit worker deployment data read APIs.
- Dynamic config and quota config provide dynamic adjustable parameters for all these components.

**Sources:**  
`service/frontend/configs/quotas.go:1-109,256-306`  
`service/frontend/service.go:35-79`  
`service/frontend/fx.go:95-105`

---

## Rate Limiting Components and Configuration

### 1. Global Rate Limiters

The Frontend service uses several global rate limiters, defined through dynamic config parameters.

- `GlobalRPS` - the maximum rate of all requests processed cluster-wide.
- `RPS` - maximum requests per second allowed per Frontend instance.
- `OperatorRPSRatio` - fraction of `GlobalRPS` reserved for operator/admin APIs.

These settings are injected into the `Config` struct and used to instantiate global `RequestRateLimiter` implementations in the Frontend.

| Parameter                 | Description                                                | File Reference                         |
|---------------------------|------------------------------------------------------------|--------------------------------------|
| `GlobalRPS`               | Cluster-wide max allowed request RPS                       | `service/frontend/service.go:60`     |
| `RPS`                     | Max RPS per Frontend instance                              | `service/frontend/service.go:59`     |
| `OperatorRPSRatio`        | % RPS reserved for operator-level APIs                      | `service/frontend/service.go:61`     |

#### Persistence Global Limits

Persistence-layer global quotas also enforce maximum QPS on read/write operations to prevent DB overload.

| Parameter                     | Description                                        | File Reference                   |
|-------------------------------|----------------------------------------------------|--------------------------------|
| `PersistenceGlobalMaxQPS`      | Max QPS across cluster for persistence calls       | `service/frontend/service.go:39`  |
| `PersistenceMaxQPS`            | Max QPS per instance for persistence calls         | `service/history/configs/config.go:27` |
| `PersistenceQPSBurstRatio`     | Burst capacity multiplier                            | `service/frontend/service.go:44` |

**Sources:**  
`service/frontend/service.go:35-79`  
`service/history/configs/config.go:23-34`

---

### 2. Namespace Rate Limiters

Namespaces are allocated individual quotas to isolate resource consumption. Namespace limits are configurable and include burst capacities.

Key dynamic configuration keys:

- `MaxNamespaceRPSPerInstance` — per-instance namespace rate limit.
- `GlobalNamespaceRPS` — global per-namespace rate limit across all instances.
- `MaxNamespaceBurstRatioPerInstance` — burst capacity multiplier for per-namespace limits.
- `GlobalNamespaceVisibilityRPS`, `GlobalNamespaceNamespaceReplicationInducingAPIsRPS` — specialized namespace limits for visibility and replication-inducing operations.
- `MaxConcurrentLongRunningRequestsPerInstance` and `MaxGlobalConcurrentLongRunningRequests` — control concurrent long-running requests per instance and globally.

```mermaid
graph LR
    PerNamespaceQuota["Namespace Rate Limiter\n(MaxNamespaceRPSPerInstance, GlobalNamespaceRPS)"]
    BurstRatio["Burst Ratio\n(MaxNamespaceBurstRatioPerInstance)"]
    VisibilityQuota["Visibility Quota\n(GlobalNamespaceVisibilityRPS)"]
    ReplicationQuota["Replication Quota\n(GlobalNamespaceNamespaceReplicationInducingAPIsRPS)"]
    LongRunningLimit["Long Running Requests Limit\n(MaxConcurrentLongRunningRequestsPerInstance, MaxGlobalConcurrentLongRunningRequests)"]

    PerNamespaceQuota --> Enforcement["NamespaceQuotaEnforcer"]
    BurstRatio --> Enforcement
    VisibilityQuota --> Enforcement
    ReplicationQuota --> Enforcement
    LongRunningLimit --> Enforcement
```

These quotas are enforced via a `NamespaceRateLimiter` interceptor evaluating quotas before forwarding calls.

**Sources:**  
`service/frontend/service.go:63-79`  
`service/frontend/configs/quotas.go:62-75`

---

### 3. API-Specific and Priority-Based Quotas

APIs are assigned priorities to reflect their operational importance and resource cost.

- Priority mappings for APIs are defined in `APIToPriority` map.
- Separate priority groups exist for execution APIs, visibility APIs, and namespace replication APIs.
- Requests from operator users gain special quotas with higher priority.

For example, Worker Deployment APIs are separately rate limited:

| Parameter                        | Description                              | File Reference                     |
|----------------------------------|------------------------------------------|----------------------------------|
| `GlobalWorkerDeploymentReadRPS`  | Global RPS limit for worker deployment reads | `service/frontend/service.go:73` |
| `GlobalWorkerDeploymentReadBurstRatio` | Allowed burst ratio for worker deployment reads | `service/frontend/service.go:74` |

**Priority-Based Routing** routes requests to appropriate limited queues based on priority, enabling fair resource allocation and operator request isolation.

---

### 4. Long-Running Request Quotas

Certain API methods perform long-polling or wait for background completions (e.g., PollWorkflowTaskQueue, QueryWorkflow). They are tracked separately using `ExecutionAPICountLimitOverride` map which adjusts token consumption counts for quota enforcement.

Specific configuration keys:

- `MaxConcurrentLongRunningRequestsPerInstance`
- `MaxGlobalConcurrentLongRunningRequests`

This ensures that long-running requests do not saturate instances and degrade performance.

**Sources:**  
`service/frontend/configs/quotas.go:38-66`

---

## Dynamic Configuration Integration

Rate limits and quotas are controlled by Temporal's dynamic configuration system allowing live tuning.

### Key Configurable Parameters (examples)

- Visibility persistence max QPS:

```go
// common/dynamicconfig/constants.go
var VisibilityPersistenceMaxReadQPS = dynamicconfig.NewGlobalIntPropertyFn(9000)
```

- Persistence dynamic rate limiting parameters enabling adaptive throttling:

```go
// service/history/configs/config.go
var PersistenceDynamicRateLimitingParams = dynamicconfig.TypedPropertyFn[dynamicconfig.DynamicRateLimitingParams]{}
```

These dynamic configs are accessed and wired into respective rate limiter constructors and quota managers.

```mermaid
graph LR
    DynamicConfigCollection["dynamicconfig.Collection"]
    FrontendConfig["frontend.Config"]
    HistoryConfig["history.configs.Config"]
    WorkerConfig["worker.Config"]

    DynamicConfigCollection --> FrontendConfig
    DynamicConfigCollection --> HistoryConfig
    DynamicConfigCollection --> WorkerConfig
```

**Sources:**  
`common/dynamicconfig/constants.go:43-54`  
`service/history/configs/config.go:23-34`  
`service/frontend/service.go:35-79`

---

## gRPC Interceptors for Rate Limiting

Rate limiting is enforced transparently via gRPC interceptors chained inside the Frontend service.

### FX Module Integration

The Frontend FX module sets up interceptors that apply:

- Global rate policy checks.
- Namespace rate checks.
- Priority routing.

```mermaid
graph LR
    Request["gRPC Request"]
    AuthInterceptor["AuthorizationInterceptor"]
    RateLimitInterceptor["RateLimitInterceptor"]
    NamespaceRateLimitInterceptor["NamespaceRateLimitInterceptor"]
    WorkflowHandler["WorkflowHandler"]

    Request --> AuthInterceptor --> RateLimitInterceptor --> NamespaceRateLimitInterceptor --> WorkflowHandler
```

Interceptor providers are registered in:

```go
fx.Provide(
    RateLimitInterceptorProvider,
    NamespaceRateLimitInterceptorProvider,
)
```

This integration happens in the `service/frontend/fx.go` file.

**Sources:**  
`service/frontend/fx.go:90-110`

---

## Implementation Details

### Frontend Config and Quotas

The type `Config` in the Frontend service holds configuration references to all dynamic settings and quotas.

- Quota-related fields store dynamicconfig functions returning rate limits or burst ratios.
- Also includes maps of API to priority for request classification.

```go
// service/frontend/configs/quotas.go
type QuotasConfig struct {
    ExecutionAPICountLimitOverride map[string]int
    PollTaskAPISet                 map[string]struct{}
    APIToPriority                  map[string]int
    // More fields...
}
```

### WorkflowHandler Integration

`WorkflowHandler` struct holds rate limiters such as `workerDeploymentReadRateLimiter` which enforces worker deployment read quotas.

```go
// service/frontend/workflow_handler.go
type WorkflowHandler struct {
    config                          *Config
    workerDeploymentReadRateLimiter quotas.RequestRateLimiter
    // ...
}
```

### Request Rate Limiter Calling

At runtime, upon receiving a gRPC call, the interceptors use:

- API method name to decide priority and quota bucket.
- Caller headers to identify operator calls.
- Namespace extracted from request message to enforce per-namespace quotas.

Token acquisition from the respective `RequestRateLimiter` instances determines whether the request proceeds or is rejected due to quota exhaustion.

---

### History Service RPS Quotas (Context)

The History service also enforces quotas but focused on a different layer (shard-level and persistence).

Key relevant fields in history config:

| Config Key                                | Purpose                                               | File Reference                      |
|------------------------------------------|-------------------------------------------------------|-----------------------------------|
| `RPS`                                    | Total requests per second per History instance        | `service/history/configs/config.go:23` |
| `NamespaceRPS`                           | Per-namespace RPS limit at History layer              | `service/history/configs/config.go:24` |
| `PersistencePerShardNamespaceMaxQPS`    | Persistence QPS limit for shard per namespace         | `service/history/configs/config.go:31` |

These help protect the database and shard resources from being overwhelmed by excessive load.

**Sources:**  
`service/history/configs/config.go:23-34`  
`service/frontend/workflow_handler.go:161-162`

---

# Summary

Temporal Frontend service implements a structured and layered rate limiting and quota enforcement system to protect cluster resources and ensure fair API usage. This system is:

- Dynamically configurable via the dynamic config system.
- Prioritizes requests via API-based priority buckets.
- Supports global, per-instance, per-namespace, and operator quotas.
- Integrates enforcement transparently via gRPC interceptors.
- Includes special handling for long-running requests and worker deployment APIs.

This careful multi-tier enforcement ensures stability and scalability of the Temporal Frontend service under varied cluster workloads.

---

# Further Reading and References

- Frontend rate limiting config: `service/frontend/configs/quotas.go`  
- Frontend service main config: `service/frontend/service.go` (lines 35-79)  
- FX module interceptors: `service/frontend/fx.go` (lines 90-110)  
- WorkflowHandler usage of quotas: `service/frontend/workflow_handler.go` (lines 150-170)  
- Dynamic config constants: `common/dynamicconfig/constants.go` (lines 40-55)  
- History config for persistence quotas: `service/history/configs/config.go` (lines 20-34)  

---

*End of Rate Limiting and Quotas documentation for Temporal Frontend Service.*

---

# Page: Request Interceptor Chain

# Request Interceptor Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/authorization/authorizer.go](common/authorization/authorizer.go)
- [common/authorization/claim_mapper.go](common/authorization/claim_mapper.go)
- [common/authorization/claim_mapper_mock.go](common/authorization/claim_mapper_mock.go)
- [common/authorization/default_jwt_claim_mapper.go](common/authorization/default_jwt_claim_mapper.go)
- [common/authorization/default_jwt_claim_mapper_test.go](common/authorization/default_jwt_claim_mapper_test.go)
- [common/authorization/default_token_key_provider.go](common/authorization/default_token_key_provider.go)
- [common/authorization/default_token_key_provider_test.go](common/authorization/default_token_key_provider_test.go)
- [common/authorization/interceptor.go](common/authorization/interceptor.go)
- [common/authorization/interceptor_test.go](common/authorization/interceptor_test.go)
- [common/authorization/principal.go](common/authorization/principal.go)
- [common/authorization/roles.go](common/authorization/roles.go)
- [common/authorization/token_key_provider.go](common/authorization/token_key_provider.go)
- [common/rpc/interceptor/namespace_rate_limit.go](common/rpc/interceptor/namespace_rate_limit.go)
- [common/rpc/interceptor/namespace_rate_limit_test.go](common/rpc/interceptor/namespace_rate_limit_test.go)
- [common/rpc/interceptor/rate_limit.go](common/rpc/interceptor/rate_limit.go)
- [common/rpc/interceptor/telemetry.go](common/rpc/interceptor/telemetry.go)
- [common/rpc/interceptor/telemetry_test.go](common/rpc/interceptor/telemetry_test.go)
- [service/frontend/nexus_handler_test.go](service/frontend/nexus_handler_test.go)

</details>



## Purpose and Scope

This document details the implementation and data flow of the request interceptor chain used in the Temporal server's Frontend service. The chain is a sequence of gRPC interceptors that wrap every incoming request to provide essential cross-cutting functionality such as authentication and authorization, logging, telemetry collection, rate limiting, deadline propagation, request redirection in multi-cluster setups, namespace validation, and error normalization. This chain ensures security, observability, governance, and resource protection consistently across all external APIs before application logic execution.

## Overview

The interceptor chain is composed of multiple modular interceptors arranged in a fixed order. Each interceptor acts on the request context and grpc call, either rejecting the call (e.g., due to failed auth or rate limiting) or passing control to the next interceptor. Eventually, the call is routed to the Frontend service's business logic handlers.

The typical interceptor chain includes the following components (order from client invocation to handler):

- **Authorization Interceptor**: Validates credentials and enforces access control based on JWT tokens or mTLS certs.
- **Rate Limit Interceptors**: Include global rate limiting and namespace-scoped limits to prevent resource exhaustion.
- **Redirection Interceptor**: For global namespaces in multi-cluster deployments, redirects requests to the active cluster.
- **Namespace Validator**: Ensures requested namespaces are valid and active for the operation.
- **Telemetry Interceptor**: Captures request metrics, logs, and traces.
- **Error Handler**: Normalizes and logs errors consistently before responses are sent.

```mermaid
graph LR
    ClientRequest["Client Request"] --> AuthzInt["authorization.Interceptor"]
    AuthzInt --> RateLimitGL["interceptor.RateLimitInterceptor (Global)"]
    RateLimitGL --> RateLimitNS["interceptor.NamespaceRateLimitInterceptor (Namespace)"]
    RateLimitNS --> Redirection["interceptor.Redirection"]
    Redirection --> NamespaceValidator["interceptor.NamespaceValidatorInterceptor"]
    NamespaceValidator --> Telemetry["interceptor.TelemetryInterceptor"]
    Telemetry --> ErrorHandler["ErrorHandler: error normalization & logging"]
    ErrorHandler --> BusinessLogic["Frontend Handler"]
    BusinessLogic --> Response["Response"]
```

**Key responsibilities of the interceptor chain:**

- Enforce fine-grained **authorization policies**.
- Apply **system-wide and per-namespace rate limiting**.
- Handle **cross-cluster request forwarding** transparently.
- Validate **namespace states and permissions** before allowing request execution.
- Collect **detailed telemetry metrics** (including request latency, error counts).
- Normalize gRPC **error codes and logs** for client compatibility.

This common pipeline architecture centralizes control logic, allowing each concern to be developed, tested, and configured independently.

Sources: [common/authorization/interceptor.go:83-185](), [common/rpc/interceptor/telemetry.go:28-36,165-185](), [common/rpc/interceptor/rate_limit.go:27-92](), [common/rpc/interceptor/namespace_rate_limit.go:32-227](), [common/rpc/interceptor/redirection.go:34-100]()

---

## Authorization Interceptor

The authorization interceptor is implemented by the type `authorization.Interceptor`. It is responsible for authenticating and authorizing every incoming unary gRPC request, possibly rejecting those without valid credentials or insufficient permissions.

### Key Components

- **ClaimMapper**: Parses authentication info (e.g., JWT tokens or mutual TLS certificates) into Temporal `Claims`. This abstracts various authentication schemes.
- **Authorizer**: Evaluates the request's `CallTarget` (API method, namespace, nexus endpoint) and the caller's claims to allow or deny access.
- **Principal Propagation**: Injects authenticated principal identity into the request context for downstream consumers if enabled.

### Request Handling Flow

```mermaid
sequenceDiagram
    participant Client
    participant Interceptor as authorization.Interceptor
    participant ClaimMapper
    participant Authorizer
    participant Handler

    Client->>Interceptor: gRPC Request(ctx, req, info)
    Interceptor->>Interceptor: Extract TLS Info from Context
    Interceptor->>ClaimMapper: GetClaims(AuthInfo)
    ClaimMapper-->>Interceptor: Claims
    Interceptor->>Interceptor: Strip existing principal headers from context
    Interceptor->>Authorizer: Authorize(ctx, Claims, CallTarget)
    alt Authorized
        Authorizer-->>Interceptor: DecisionAllow
        Interceptor->>Interceptor: Inject principal header if enabled
        Interceptor->>Handler: Call business logic handler
        Handler-->>Interceptor: Response or error
        Interceptor-->>Client: Response or error
    else Unauthorized
        Authorizer-->>Interceptor: DecisionDeny or error
        Interceptor-->>Client: PermissionDenied error
    end
```

### Implementation Highlights

- The interceptor extracts the authentication credentials from request metadata or TLS context using `TLSInfoFromContext`.
- Calls `ClaimMapper.GetClaims` to convert these into Temporal claims representing roles/permissions.
- Calls the configured `Authorizer.Authorize` method with the call target (method name and namespace) plus claims.
- Rejects calls early if unauthorized or passes an augmented context with principal information.
- The interceptor supports configuration flags for exposing internal authorization errors or enabling cross-namespace commands.

Sources: [common/authorization/interceptor.go:83-185](), [common/authorization/authorizer.go:21-56](), [common/authorization/claim_mapper.go:15-89]()

---

## Rate Limiting Interceptors

Rate limiting is enforced at multiple levels to prevent frontend server overload and ensure fair resource usage.

### Global Rate Limiting (`interceptor.RateLimitInterceptor`)

- Controls overall request throughput irrespective of namespace.
- Uses tokens per API method specified in a tokens map.
- If request exceeds rate limit, returns `ResourceExhausted` error.
- Applies per-request tokens defaulting to one if not specified.

```mermaid
classDiagram
class RateLimitInterceptor {
    -rateLimiter quotas.RequestRateLimiter
    -tokens map[string]int
    +Intercept(ctx, req, info, handler) (any, error)
    +Allow(methodName string, headerGetter) error
}
```

Sources: [common/rpc/interceptor/rate_limit.go:27-92]()

### Namespace Rate Limiting (`interceptor.NamespaceRateLimitInterceptor`)

- Enforces limits on a per-namespace basis.
- Differentiates between normal RPCs and long-polling RPCs (e.g., `GetWorkflowExecutionHistory` with `WaitNewEvent`).
- Can either allow immediately or wait asynchronously for token availability.
- Returns granular errors if limit exceeded, differentiating poll APIs.
- Integrates dynamic config flags to enable waiting for tokens on poll APIs.

```mermaid
classDiagram
class NamespaceRateLimitInterceptorImpl {
    -namespaceRegistry namespace.Registry
    -rateLimiter quotas.RequestRateLimiter
    -pollMethods map[string]struct{}
    -pollWaitForToken dynamicconfig.BoolPropertyFnWithNamespaceFilter
    -metricsHandler metrics.Handler
    +Intercept(ctx, req, info, handler) (any, error)
    +AllowN(ctx, nsName, methodName, headers, numToken) error
    +WaitN(ctx, nsName, methodName, headers, numToken) error
}
```

Sources: [common/rpc/interceptor/namespace_rate_limit.go:32-227]()

---

## Redirection Interceptor

This interceptor transparently forwards requests for global namespaces that are not active in the current cluster to the active cluster.

- Uses namespace metadata to determine if forwarding is required.
- Maintains headers (`xdc-redirection` and `xdc-redirection-api`) in the gRPC metadata to track forwarding state.
- Prevents redirection loops by recognizing redirection metadata.
- Skips redirection for local APIs (e.g., `GetClusterInfo`, `RegisterNamespace`).
- Redirects long-running or state-changing workflow requests.

```mermaid
sequenceDiagram
    participant Client
    participant RedirectionInterceptor
    participant ClusterMetadata
    participant ActiveCluster

    Client->>RedirectionInterceptor: gRPC Request
    RedirectionInterceptor->>ClusterMetadata: Check namespace active cluster
    alt Needs forwarding
        RedirectionInterceptor->>ActiveCluster: Forward request with xdc-redirection headers
        ActiveCluster-->>RedirectionInterceptor: Response
        RedirectionInterceptor-->>Client: Response
    else Local cluster okay
        RedirectionInterceptor->>Handler: Call local handler
        Handler-->>RedirectionInterceptor: Response
        RedirectionInterceptor-->>Client: Response
    end
```

Sources: [common/rpc/interceptor/redirection.go:27-100]()

---

## Namespace Validator Interceptor

The namespace validator interceptor verifies that the namespace targeted by the request is in a valid state:

- Rejects requests for deleted namespaces immediately.
- Enforces passive namespace policies preventing writes when namespace state is passive.
- Protects data consistency during namespace handover scenarios by rejecting data-modifying APIs.
- Ensures stable namespace usage and security.

```mermaid
classDiagram
class NamespaceValidatorInterceptor {
    +Intercept(ctx, req, info, handler) (any, error)
}
```

- It uses namespace registry to lookup current namespace state.
- Rejects request with appropriate gRPC error codes on invalid state.

Sources: [common/rpc/interceptor/namespace_validator.go:111-129,157-185]()

---

## Telemetry Interceptor

The `TelemetryInterceptor` is critical for observability, responsible for capturing and recording detailed metrics and structured logs for each gRPC request.

### Features

- Tracks request latencies and counts, scoped by namespace and operation.
- Differentiates between various gRPC methods and includes special handling for long-poll APIs and Nexus operations.
- Emits action metrics for workflow operations like `StartWorkflowExecution`, `RespondWorkflowTaskCompleted`.
- Logs errors and classifies them using a pluggable `ErrorHandler`.
- Uses `logtags.WorkflowTags` for consistent contextual logging.

### Implementation Details

- Implements both Unary and Stream gRPC interceptors.
- Extracts namespace from request to enrich all metrics and logs.
- Uses a whitelist of gRPC actions and command types to emit fine-grained action metrics.
- Overrides metric scopes for special cases based on request parameters (e.g., long poll vs immediate response).

```mermaid
classDiagram
class TelemetryInterceptor {
    -namespaceRegistry namespace.Registry
    -metricsHandler metrics.Handler
    -logger log.Logger
    -workflowTags logtags.WorkflowTags
    -requestErrorHandler ErrorHandler
    +UnaryIntercept(ctx, req, info, handler) (any, error)
    +StreamIntercept(srv, ss, info, handler)
    -emitActionMetrics(ctx, method, request, response)
}
```

Sources: [common/rpc/interceptor/telemetry.go:28-52,165-185]()

---

## Error Normalization and Logging

The final component in the chain ensures that all errors returned from business logic are normalized and logged appropriately:

- Converts internal Go errors into gRPC standardized error codes.
- Decides logging level based on error class (client errors vs internal failures).
- The telemetry interceptor integrates this error handling by invoking a pluggable `ErrorHandler`.

Proper error normalization ensures consistent error responses to clients across all API calls.

Sources: [common/rpc/interceptor/telemetry.go:34-36,97-112]()

---

# Summary Diagram: Interceptor Chain Mapping to Code Entities

```mermaid
graph TB
  subgraph "Interceptor Chain"
    A["authorization.Interceptor (common/authorization/interceptor.go)"]
    B["interceptor.RateLimitInterceptor (common/rpc/interceptor/rate_limit.go)"]
    C["interceptor.NamespaceRateLimitInterceptorImpl (common/rpc/interceptor/namespace_rate_limit.go)"]
    D["interceptor.Redirection (common/rpc/interceptor/redirection.go)"]
    E["interceptor.NamespaceValidatorInterceptor (common/rpc/interceptor/namespace_validator.go)"]
    F["interceptor.TelemetryInterceptor (common/rpc/interceptor/telemetry.go)"]
    G["ErrorHandler (common/rpc/interceptor/telemetry.go)"]
  end

  subgraph "Request Flow"
    Client["Client Request"] --> A
    A --> B --> C --> D --> E --> F --> G --> Handler["Business Logic Handler"]
  end

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#bbf,stroke:#333,stroke-width:1px
  style C fill:#bbf,stroke:#333,stroke-width:1px
  style D fill:#afb,stroke:#333,stroke-width:1px
  style E fill:#fab,stroke:#333,stroke-width:1px
  style F fill:#ffa,stroke:#333,stroke-width:1px
  style G fill:#ddd,stroke:#333,stroke-width:1px
```

---

# Summary Table of Key Interceptors

| Interceptor Name          | Purpose                                    | Key File(s)                                           | Main Types/Functions                              |
|--------------------------|--------------------------------------------|------------------------------------------------------|--------------------------------------------------|
| Authorization Interceptor| Authenticates requests and enforces access| common/authorization/interceptor.go                  | `Interceptor.Intercept`, `ClaimMapper.GetClaims` |
| Rate Limit Interceptor    | Global service rate limiting                | common/rpc/interceptor/rate_limit.go                  | `RateLimitInterceptor.Intercept`                  |
| Namespace Rate Limit      | Namespace scoped quotas                     | common/rpc/interceptor/namespace_rate_limit.go       | `NamespaceRateLimitInterceptorImpl.InterceptN`   |
| Redirection Interceptor   | Cross-cluster request forwarding            | common/rpc/interceptor/redirection.go                 | `Redirection.Intercept`                            |
| Namespace Validator       | Validates namespace state                    | common/rpc/interceptor/namespace_validator.go        | `NamespaceValidatorInterceptor.Intercept`         |
| Telemetry Interceptor     | Observability: metrics, logging, tracing   | common/rpc/interceptor/telemetry.go                   | `TelemetryInterceptor.UnaryIntercept`            |
| Error Handler            | Normalizes and logs errors                   | common/rpc/interceptor/telemetry.go                   | `ErrorHandler` (plugged into TelemetryInterceptor)|

---

This leaf page provides a deep technical exposition of the Frontend service's request interceptor chain in Temporal, outlining the sequence, logic, and main code constructs involved in request preprocessing and governance.

Sources:  
- [common/authorization/interceptor.go:83-185]()  
- [common/authorization/authorizer.go:21-56]()  
- [common/authorization/claim_mapper.go:15-89]()  
- [common/rpc/interceptor/rate_limit.go:27-92]()  
- [common/rpc/interceptor/namespace_rate_limit.go:32-227]()  
- [common/rpc/interceptor/redirection.go:27-100]()  
- [common/rpc/interceptor/namespace_validator.go:111-129,157-185]()  
- [common/rpc/interceptor/telemetry.go:28-52,97-112,165-185]()

---

# Page: History Service

# History Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/adminservice/v1/request_response.pb.go](api/adminservice/v1/request_response.pb.go)
- [api/adminservice/v1/service.pb.go](api/adminservice/v1/service.pb.go)
- [api/adminservicemock/v1/service.pb.mock.go](api/adminservicemock/v1/service.pb.mock.go)
- [api/historyservice/v1/request_response.pb.go](api/historyservice/v1/request_response.pb.go)
- [client/admin/client.go](client/admin/client.go)
- [common/metrics/defs.go](common/metrics/defs.go)
- [proto/internal/temporal/server/api/adminservice/v1/request_response.proto](proto/internal/temporal/server/api/adminservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/adminservice/v1/service.proto](proto/internal/temporal/server/api/adminservice/v1/service.proto)
- [proto/internal/temporal/server/api/historyservice/v1/request_response.proto](proto/internal/temporal/server/api/historyservice/v1/request_response.proto)
- [service/frontend/admin_handler.go](service/frontend/admin_handler.go)
- [service/frontend/admin_handler_test.go](service/frontend/admin_handler_test.go)
- [service/frontend/operator_handler.go](service/frontend/operator_handler.go)
- [service/frontend/operator_handler_test.go](service/frontend/operator_handler_test.go)
- [service/history/handler.go](service/history/handler.go)

</details>



The History Service is the stateful core of Temporal. It is responsible for maintaining the **Mutable State** of workflow executions, persisting the append-only event history, and orchestrating the lifecycle of workflows through a shard-based architecture.

## Overview and Responsibilities

The History Service implements the `HistoryServiceServer` gRPC interface in the `history.Handler` type [service/history/handler.go:77-115](). It acts as the source of truth for all workflow executions, ensuring that state transitions are durable, consistent, and highly available within a distributed cluster.

Key responsibilities include:

1. **State Management**  
   Maintaining `MutableState`, the in-memory representation of the current workflow progress including timers, activities, signals, and commands.

2. **Event Sourcing**  
   Persisting workflow state changes as an immutable sequence of history events in durable storage.

3. **Task Generation**  
   Producing transfer, timer, visibility, and replication tasks as side effects of workflow state changes, which drive external systems.

4. **Shard Ownership**  
   Managing subsets of the total workflow executions via a partitioned sharding model, ensuring horizontal scalability.

5. **Conflict Resolution and Replication**  
   Handling synchronized state replication across multiple clusters for Global Namespaces using the advanced NDC (Next Generation Cross-cluster) replication system.

---

## Core Components and Code Mapping

This diagram illustrates the main components of the History Service and how they correspond to code entities.

```mermaid
flowchart TD
    subgraph "History Service (service/history)"
        Handler["Handler (service/history/handler.go)"]
        Controller["shard.Controller (service/history/shard/controller.go)"]
        Engine["historyEngineImpl (service/history/history_engine.go)"]
    end

    subgraph "Workflow State and Execution"
        MS["MutableState (service/history/api/mutable_state.go)"]
        CHASM["chasm.Engine (chasm/engine.go)"]
    end

    DB["ExecutionManager (persistence.ExecutionManager interface)"]

    Handler -->|"routes to"| Controller
    Controller -->|"manages shard engines"| Engine
    Engine -->|"loads and mutates"| MS
    Engine -->|"integrates"| CHASM
    Engine -->|"persists state and tasks to"| DB
```

This mapping underscores the flow from the external gRPC layer (`Handler`) down to shard-level orchestration (`Engine`), mutable in-memory workflow state (`MutableState`), and durable persistence (`ExecutionManager`).

Sources: [service/history/handler.go:74-115](), [service/history/history_engine.go:106-145](), [service/history/api/create_workflow_util.go:107-123]()  

---

## Shard-Based Architecture

The History Service partitions the workflow execution space into a fixed number of **shards**, configured cluster-wide. Each shard is responsible for the set of workflows mapped to it.

### Routing Requests to Shards

Requests are routed based on **RoutingOptions**, which encapsulate how to direct a history RPC call to the right shard:

- **Shard ID** provided directly for routing.
- **Workflow ID & Namespace ID** are hashed to identify the shard.
- **Task Token** or **Chasm Component Reference** can also be resolved to a shard.

This mechanism ensures that every workflow-related operation hits the responsible shard engine for consistency and performance [proto/internal/temporal/server/api/historyservice/v1/request_response.proto:44-62]().

### Shard Lifecycle and Ownership

Shard lifecycle is managed by the `shard.Controller`, which handles acquiring, renewing, and releasing ownership leases for shards assigned to the host [service/history/handler.go:101,139](). Each shard provides a `ShardContext` abstraction that encapsulates shard-specific configuration, metrics, and the shard's `historyEngineImpl` instance responsible for workflow processing [service/history/history_engine.go:109]().

For detailed lifecycle management, see [Shard Management](#3.3).

---

## The Engine Model

Each shard runs a dedicated `historyEngineImpl`, the central orchestrator for processing all incoming gRPC requests related to workflow executions within that shard [service/history/history_engine.go:106]().

### Request Dispatching

The `Handler` receives incoming gRPC calls and routes them internally to the correct shard's engine instance based on routing rules encoded in the request [service/history/handler.go:77-115](). This ensures all workflow operations for a given shard are executed serially and consistently.

### Core Subsystems Managed by the Engine

- **Queue Processors:**  
  The engine operates background worker loops processing various task queues: Transfer, Timer, Visibility, and Replication tasks. These execute asynchronous work such as scheduling activities, updating visibility indices, and cross-cluster replication [service/history/history_engine.go:113]().

- **Replication System:**  
  The engine integrates the NDC replication components (`HistoryReplicator`, `WorkflowStateReplicator`) which handle eventual consistency by replicating workflow state and events across clusters [service/history/history_engine.go:115-118]().

- **CHASM Integration:**  
  The Componentized Hierarchical State Machine (CHASM) engine manages complex sub-states of workflows and standalone activities, representing them as trees of state machine nodes [service/history/history_engine.go:141]().

For a detailed look at request handling and the engine, see [History Handler and Engine](#3.1).

---

## Core Subsystems (Links to Child Pages)

The History Service is composed of specialized subsystems. Each subsystem is described in its own child page:

| Subsystem                        | Description                                                                                                    |
|---------------------------------|----------------------------------------------------------------------------------------------------------------|
| [History Handler and Engine](#3.1)        | The main `history.Handler` serving gRPC: handles shard routing, health checks, and CHASM standalone activities.           |
| [Mutable State Management](#3.2)           | Manages the in-memory workflow execution state, applying events, persistence, and transaction output mechanics.               |
| [Shard Management](#3.3)                   | Lifecycle, acquisition, loss, and renewal of shard ownership managed by `shard.Controller` and `ShardContext`.               |
| [Task Generation and Queue Processing](#3.4) | Generation of various asynchronous tasks, queue frameworks, and the executor loops that process tasks.                        |
| [Workflow Updates](#3.5)                   | Implementation of workflow update state machine and update admission, processing, and completion protocols.                  |
| [Replication System](#3.6)                  | NDC cross-cluster replication, including history and workflow state replicators, event reapplication, and transaction handling.|
| [Workflow Task Processing](#3.7)           | Workflow task lifecycle: validation, search attribute handling, event generation, and persistence transaction commits.        |

---

## Service Lifecycle and Startup

The History Service lifecycle is orchestrated using Uber FX dependency injection, ensuring controlled startup and shutdown. The following diagram summarizes the startup flow:

```mermaid
graph TD
    Init["fx.In (NewHandlerArgs)"] --> HandlerStart["Handler.Start()"]
    HandlerStart --> ControllerStart["shard.Controller.Start()"]
    ControllerStart --> AcquireShards["Acquire Shard Leases from Persistence"]
    AcquireShards --> EngineInit["Initialize and Start a historyEngineImpl per Shard"]
    EngineInit --> Serve["Start gRPC HistoryServiceServer Serving"]
    
    Serve --> Stop["Handler.Stop()"]
    Stop --> ControllerStop["shard.Controller.Stop()"]
    ControllerStop --> ShardRelease["Release Shard Contexts and Leases"]
```

The service also integrates health checking and aggregation of health signals from persistence and the history subsystem to report overall health during runtime [service/history/handler.go:126-128]().

---

# Summary

The History Service forms the backbone of Temporal’s durable workflow orchestration, combining careful partitioning via shards, a rich engine model per shard, and subsystems that manage mutable state, tasks, replication, and updates. It exposes a coherent gRPC interface and integrates with advanced features like CHASM and global replication for strong consistency and scalability.

For detailed technical dives, consult each child page linked above.

---

### Sources
- [service/history/handler.go:74-115,117-153]()  
- [service/history/history_engine.go:106-145]()  
- [proto/internal/temporal/server/api/historyservice/v1/request_response.proto:44-62]()  
- [service/history/api/create_workflow_util.go:107-123,165-178]()  
- [client/history/client.go:80-98]()

---

# Page: History Handler and Engine

# History Handler and Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/adminservice/v1/request_response.pb.go](api/adminservice/v1/request_response.pb.go)
- [api/adminservice/v1/service.pb.go](api/adminservice/v1/service.pb.go)
- [api/adminservicemock/v1/service.pb.mock.go](api/adminservicemock/v1/service.pb.mock.go)
- [api/historyservice/v1/request_response.pb.go](api/historyservice/v1/request_response.pb.go)
- [client/admin/client.go](client/admin/client.go)
- [common/metrics/defs.go](common/metrics/defs.go)
- [proto/internal/temporal/server/api/adminservice/v1/request_response.proto](proto/internal/temporal/server/api/adminservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/adminservice/v1/service.proto](proto/internal/temporal/server/api/adminservice/v1/service.proto)
- [proto/internal/temporal/server/api/historyservice/v1/request_response.proto](proto/internal/temporal/server/api/historyservice/v1/request_response.proto)
- [service/frontend/admin_handler.go](service/frontend/admin_handler.go)
- [service/frontend/admin_handler_test.go](service/frontend/admin_handler_test.go)
- [service/frontend/operator_handler.go](service/frontend/operator_handler.go)
- [service/frontend/operator_handler_test.go](service/frontend/operator_handler_test.go)
- [service/history/api/create_workflow_util.go](service/history/api/create_workflow_util.go)
- [service/history/api/signalwithstartworkflow/api.go](service/history/api/signalwithstartworkflow/api.go)
- [service/history/api/signalwithstartworkflow/signal_with_start_workflow.go](service/history/api/signalwithstartworkflow/signal_with_start_workflow.go)
- [service/history/api/signalwithstartworkflow/signal_with_start_workflow_test.go](service/history/api/signalwithstartworkflow/signal_with_start_workflow_test.go)
- [service/history/api/startworkflow/api.go](service/history/api/startworkflow/api.go)
- [service/history/api/verifychildworkflowcompletionrecorded/api.go](service/history/api/verifychildworkflowcompletionrecorded/api.go)
- [service/history/api/verifychildworkflowcompletionrecorded/api_test.go](service/history/api/verifychildworkflowcompletionrecorded/api_test.go)
- [service/history/api/verifyfirstworkflowtaskscheduled/api.go](service/history/api/verifyfirstworkflowtaskscheduled/api.go)
- [service/history/api/workflow_id_dedup.go](service/history/api/workflow_id_dedup.go)
- [service/history/api/workflow_id_dedup_test.go](service/history/api/workflow_id_dedup_test.go)
- [service/history/api/workflowresend/wide_events.go](service/history/api/workflowresend/wide_events.go)
- [service/history/handler.go](service/history/handler.go)
- [service/history/history_engine.go](service/history/history_engine.go)
- [service/history/history_engine2_test.go](service/history/history_engine2_test.go)

</details>



This page details the implementation of the **History Service's** central components that manage workflow history: the `history.Handler` struct, which implements the gRPC `HistoryServiceServer`, and the `historyEngineImpl`, the per-shard workflow execution engine. Together, they form the entry point and core business logic of the History Service in Temporal.

For contextual understanding, refer to the [History Service](#3) and related topics on [Shard Management](#3.3) and [Mutable State Management](#3.2).

---

## Handler: The gRPC Entry Point

The **Handler** struct defined in `service/history/handler.go` is the single gRPC server for the History Service — responsible for implementing the `HistoryServiceServer` interface [service/history/handler.go:77-115, 161-161](). It processes all incoming History RPC requests, ensuring they are correctly validated, routed, and delegated to the appropriate shard engine.

### Responsibilities

- Validate incoming requests.
- Resolve which shard owns the targeted workflow.
- Retrieve the shard's history engine.
- Delegate the request to the engine method.
- Attach shard-level metadata to responses, e.g., vector clocks for causal ordering.

### Key Handler Fields

| Field | Type | Role |
|-------|------|------|
| `controller` | `shard.Controller` | Maps `(namespaceID, workflowID)` to a shard context |
| `chasmEngine` | `chasm.Engine` | Executes standalone CHASM activity operations |
| `chasmRegistry` | `*chasm.Registry` | Registry for CHASM component types |
| `eventNotifier` | `events.Notifier` | Provides long-poll notifications for events |
| `persistenceExecutionManager` | `persistence.ExecutionManager` | Backend persistence for workflow execution state |
| `historyServiceResolver` | `membership.ServiceResolver` | Resolves cluster membership and shard hosts |
| `replicationTaskFetcherFactory` | `replication.TaskFetcherFactory` | Pull-based replication fetchers |
| `streamReceiverMonitor` | `replication.StreamReceiverMonitor` | Push-based replication monitors |
| `dlqMetricsEmitter` | `*persistence.DLQMetricsEmitter` | Dead Letter Queue metrics reporter |

### Lifecycle Management: Start/Stop

The `Handler` manages lifecycle through atomic status transitions:

- On **start**, it sequentially starts:
  1. Replication task fetchers
  2. Replication stream receivers
  3. Event notifier
  4. Shard controller
  5. DLQ metrics emitter

- On **stop**, it reverses the shutdown order.

This sequencing ensures dependencies such as replication are active before shard processing begins.

Sources: [service/history/handler.go:77-115, 169-205]()

---

## Request Routing Pattern

Handlers follow a standard routing template for workflow-related RPCs:

1. Validate request fields for correct namespace and workflow identifiers.
2. Use `controller.GetShardByNamespaceWorkflow(namespaceID, workflowID)` to get the `shard.Context`.
3. Call `shardContext.GetEngine(ctx)` to get the per-shard `historyEngineImpl`.
4. Dispatch the actual operation to the engine.
5. Attach the current vector clock metadata from `shardContext.NewVectorClock()` to the response.

**Routing flow diagram:**

```mermaid
flowchart TD
    grpc["gRPC Request\n(e.g. StartWorkflowExecution)"]
    validate["Validate namespace_id,\nworkflow_id fields"]
    getShard["controller.GetShardByNamespaceWorkflow\n(namespaceID, workflowID)"]
    getEngine["shardContext.GetEngine(ctx)"]
    engine["historyEngineImpl.StartWorkflowExecution(ctx, req)"]
    vectorClock["shardContext.NewVectorClock()\n(attach to response if missing)"]
    response["Return response to caller"]

    grpc --> validate --> getShard --> getEngine --> engine --> vectorClock --> response
```

The `controller` hashes the `(namespaceID, workflowID)` pair to find the responsible shard. If this host doesn't own the shard, an error occurs and the frontend client handles redirecting the request to the correct host.

Sources: [service/history/handler.go:405-417, 777-806](), [service/history/handler.go:77-115]()

### RoutingOptions in Request Protocol Buffers

The proto definitions for HistoryService RPC methods are annotated with `RoutingOptions` extensions to guide the generated client on routing.

Routing can be based on:

- `workflow_id` (namespace + workflow ID hash)
- `task_token` (deserialize to get workflow info)
- `shard_id` (explicit)
- `any_host` (random host)
- `chasm_component_ref` (dispatch CHASM component requests)

Example: `StartWorkflowExecutionRequest` routes by `workflow_id` [proto/internal/temporal/server/api/historyservice/v1/request_response.proto:44-62]().

Sources: [proto/internal/temporal/server/api/historyservice/v1/request_response.proto:44-62](), [api/historyservice/v1/request_response.pb.go:53-74]()

---

## CHASM Standalone Activity Handling

Some activity-related RPCs (like heartbeats or task responses) check if the request includes a CHASM component reference (`ChasmComponentRef`). If present, these requests bypass the traditional workflow engine and are dispatched directly to the CHASM engine.

**CHASM dispatch routing diagram:**

```mermaid
flowchart TD
    rpc["RecordActivityTaskHeartbeat\n/ RespondActivityTaskCompleted\n/ RespondActivityTaskFailed\n/ RespondActivityTaskCanceled\n/ RecordActivityTaskStarted"]
    check{"ChasmComponentRef\nin token/request?"}
    chasmPath["chasmEngine.UpdateComponent(ctx, componentRef,\n(*activity.Activity).RecordHeartbeat / Handle*,\n...)"]
    workflowPath["controller.GetShardByNamespaceWorkflow\n→ engine.RecordActivityTaskHeartbeat / Respond*"]

    rpc --> check
    check -- "yes (standalone activity)" --> chasmPath
    check -- "no (workflow-embedded activity)" --> workflowPath
```

This enables Temporal to support standalone CHASM-based activities which have lifecycles outside normal workflow mutable state.

Sources: [service/history/handler.go:391-426, 509-568](), [proto/internal/temporal/server/api/historyservice/v1/request_response.proto:61-61]()

---

## Deep Health Check

The Handler provides `DeepHealthCheck` RPC to aggregate the host's health:

- Stepwise checks for gRPC server health.
- Measures RPC latency and error ratios.
- Measures persistence latency and error ratios.
- Emits the combined health gauge metric.

**Health Check sequence:**

```mermaid
flowchart LR
    DeepHealthCheck["DeepHealthCheck()"] --> grpcCheck["Check 1: gRPC health\nhealthServer.Check()"]
    grpcCheck -->|"fail → early return NOT_SERVING"| returnEarly["Return immediately"]
    grpcCheck --> rpcLatency["Check 2: RPC latency\nhistoryHealthSignal.AverageLatency()"]
    rpcLatency --> rpcError["Check 3: RPC error ratio\nhistoryHealthSignal.ErrorRatio()"]
    rpcError --> persLatency["Check 4: Persistence latency\npersistenceHealthSignal.AverageLatency()"]
    persLatency --> persError["Check 5: Persistence error ratio\npersistenceHealthSignal.ErrorRatio()"]
    persError --> emit["metrics.HistoryHostHealthGauge.Record(overallState)"]
```

| Check              | Source signal                                     | Config key                      |
|--------------------|--------------------------------------------------|--------------------------------|
| gRPC health        | `healthServer.Check()` [service/history/handler.go:233]()                 | n/a (SERVING / NOT_SERVING)     |
| RPC latency        | `historyHealthSignal.AverageLatency()` [service/history/handler.go:254]()| `HealthRPCLatencyFailure`       |
| RPC error ratio    | `historyHealthSignal.ErrorRatio()` [service/history/handler.go:272]()    | `HealthRPCErrorRatio`           |
| Persistence latency| `persistenceHealthSignal.AverageLatency()` [service/history/handler.go:290]() | `HealthPersistenceLatencyFailure` |
| Persistence error ratio | `persistenceHealthSignal.ErrorRatio()` [service/history/handler.go:308]()| `HealthPersistenceErrorRatio`  |

Sources: [service/history/handler.go:207-329]()

---

## Engine: `historyEngineImpl`

The **historyEngineImpl** struct, implemented in `service/history/history_engine.go`, represents the core workflow execution engine for a single shard. It handles all workflow operations, including task execution, state persistence, and replication.

### Key Fields Overview

| Field | Type | Description |
|-------|------|-------------|
| `shardContext` | `historyi.ShardContext` | Reference to owning shard with persistence and config |
| `queueProcessors` | `map[tasks.Category]queues.Queue` | Task processors for transfer, timer, visibility, replication |
| `nDCHistoryReplicator` | `ndc.HistoryReplicator` | Handles event-based NDC replication |
| `nDCWorkflowStateReplicator` | `ndc.WorkflowStateReplicator` | Handles state-based NDC replication |
| `workflowConsistencyChecker` | `api.WorkflowConsistencyChecker` | Verifies mutable state freshness |
| `replicationAckMgr` | `replication.AckManager` | Manages replication ACK progress |
| `matchingClient` | `matchingservice.MatchingServiceClient` | Client scheduling tasks on matching queues |
| `chasmEngine` | `chasm.Engine` | Handles CHASM component operations |

Sources: [service/history/history_engine.go:114-145]()

### Engine Initialization

Engines are constructed via `NewEngineWithShardContext`, which initializes internal subsystems:

- Persistence execution manager.
- Task queues via `QueueFactory` instances.
- Replication processors and NDC replicators, conditionally if global namespaces enabled.
- Metrics handler and logger.
- Workflow rebuilder and resetter.

**Engine construction flow diagram:**

```mermaid
flowchart TD
    factory["NewEngineWithShardContext(shard, ...)"]
    base["historyEngineImpl{shardContext, executionManager,\ntokenSerializer, config, ...}"]
    queues["For each QueueFactory:\nCreate Queue(shard)\n→ queueProcessors map"]
    ndc["If global namespaces enabled:\nCreate NDC replicators\nCreate Replication AckManager"]
    result["Return historyEngineImpl as historyi.Engine interface"]

    factory --> base --> queues --> ndc --> result
```

Sources: [service/history/history_engine.go:156-336]()

### Engine RPC Method Delegation

Each engine method typically delegates business logic processing to dedicated packages under `service/history/api/`. This modular approach isolates the complex workflows of each RPC.

| Engine Method                        | Delegated To                                   |
|------------------------------------|-----------------------------------------------|
| `StartWorkflowExecution`            | `startworkflow.Invoke(...)`                    |
| `RecordWorkflowTaskStarted`         | `recordworkflowtaskstarted.Invoke(...)`       |
| `RecordActivityTaskStarted`         | `recordactivitytaskstarted.Invoke(...)`       |
| `RespondWorkflowTaskCompleted`      | `respondworkflowtaskcompleted.Invoke(...)`    |
| `RespondActivityTaskCompleted`      | `respondactivitytaskcompleted.Invoke(...)`    |
| `SignalWorkflowExecution`           | `signalworkflow.Invoke(...)`                   |
| `QueryWorkflow`                     | `queryworkflow.Invoke(...)`                     |

Sources: [service/history/history_engine.go:406-647]()

---

## Handler-to-Engine Full Call Flow

Below is a detailed sequence diagram illustrating the complete call path from external callers to the shard engine and underlying API method packages.

```mermaid
sequenceDiagram
    participant caller as "Frontend / Matching"
    participant handler as "Handler\n(service/history/handler.go)"
    participant ctrl as "shard.Controller\n(shard.ControllerImpl)"
    participant shardCtx as "shard.Context\n(shard.ContextImpl)"
    participant engine as "historyEngineImpl\n(history_engine.go)"
    participant apiPkg as "service/history/api/<method>"

    caller->>handler: gRPC call (e.g. RecordWorkflowTaskStarted)
    handler->>ctrl: GetShardByNamespaceWorkflow(nsID, wfID)
    ctrl-->>handler: shardContext
    handler->>shardCtx: GetEngine(ctx)
    shardCtx-->>handler: engine
    handler->>engine: RecordWorkflowTaskStarted(ctx, req)
    engine->>apiPkg: recordworkflowtaskstarted.Invoke(ctx, req, shardCtx, ...)
    apiPkg-->>engine: response, err
    engine-->>handler: response, err
    handler->>shardCtx: NewVectorClock()
    handler-->>caller: response (with clock)
```

Sources: [service/history/handler.go:470-507](), [service/history/history_engine.go:537-542]()

---

## Administrative and Debug Operations

The Handler also implements administrative RPC methods for host introspection and management:

| Method                 | Description                                                      |
|------------------------|------------------------------------------------------------------|
| `DescribeHistoryHost`  | Returns shard IDs owned by the host, namespace registry info, and host address [service/history/handler.go:846-874]() |
| `CloseShard`           | Instructs `controller` to close the shard by ID [service/history/handler.go:876-883]() |
| `GetShard`             | Gets or creates shard info from persistence [service/history/handler.go:885-898]() |
| `ListQueues`           | Lists task queues in the shard via `listqueues.Invoke` [service/history/handler.go:1012-1019]() |
| `GetDLQTasks`          | Retrieves Dead Letter Queue tasks [service/history/handler.go:1021-1033]() |

These APIs help with operational observability and maintenance.

Sources: [service/history/handler.go:846-1046]()

---

# Summary

The **History Handler and Engine** serve as the heart of the History Service:

- `Handler` is the gRPC front-door managing request validation, shard routing, and delegation.
- `historyEngineImpl` is the per-shard execution engine managing workflow state, task queues, and replication.
- Sophisticated routing enables dispatching of regular workflows and CHASM standalone activities.
- The layered design and modular implementation promote maintainability and testability.

Understanding the interplay between these layers and the underlying shard and mutable state abstractions is crucial for contributing to or debugging the core Temporal workflow execution engine.

---

# References

- `service/history/handler.go:1-164`, `service/history/handler.go:169-205`, `service/history/handler.go:391-426`, `service/history/handler.go:405-417`, `service/history/handler.go:470-507`, `service/history/handler.go:777-806`, `service/history/handler.go:846-1046`  
- `service/history/history_engine.go:1-145`, `service/history/history_engine.go:156-336`, `service/history/history_engine.go:406-647`  
- `proto/internal/temporal/server/api/historyservice/v1/request_response.proto:44-62`  
- `api/historyservice/v1/request_response.pb.go:53-74`  

Sources:  
[service/history/handler.go](), [service/history/history_engine.go](), [proto/internal/temporal/server/api/historyservice/v1/request_response.proto](), [api/historyservice/v1/request_response.pb.go]()

---

# Page: Mutable State Management

# Mutable State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/persistence/v1/executions.pb.go](api/persistence/v1/executions.pb.go)
- [common/persistence/cassandra/util.go](common/persistence/cassandra/util.go)
- [common/persistence/size.go](common/persistence/size.go)
- [common/persistence/size_util.go](common/persistence/size_util.go)
- [proto/internal/temporal/server/api/persistence/v1/executions.proto](proto/internal/temporal/server/api/persistence/v1/executions.proto)
- [service/history/api/consistency_checker.go](service/history/api/consistency_checker.go)
- [service/history/api/consistency_checker_test.go](service/history/api/consistency_checker_test.go)
- [service/history/api/describeworkflow/api.go](service/history/api/describeworkflow/api.go)
- [service/history/events/cache.go](service/history/events/cache.go)
- [service/history/events/cache_test.go](service/history/events/cache_test.go)
- [service/history/interfaces/mutable_state.go](service/history/interfaces/mutable_state.go)
- [service/history/interfaces/mutable_state_mock.go](service/history/interfaces/mutable_state_mock.go)
- [service/history/workflow/cache/cache.go](service/history/workflow/cache/cache.go)
- [service/history/workflow/cache/cache_mock.go](service/history/workflow/cache/cache_mock.go)
- [service/history/workflow/cache/cache_test.go](service/history/workflow/cache/cache_test.go)
- [service/history/workflow/metrics.go](service/history/workflow/metrics.go)
- [service/history/workflow/metrics_test.go](service/history/workflow/metrics_test.go)
- [service/history/workflow/mutable_state_impl.go](service/history/workflow/mutable_state_impl.go)
- [service/history/workflow/mutable_state_impl_test.go](service/history/workflow/mutable_state_impl_test.go)
- [service/history/workflow/mutable_state_rebuilder.go](service/history/workflow/mutable_state_rebuilder.go)
- [service/history/workflow/mutable_state_rebuilder_test.go](service/history/workflow/mutable_state_rebuilder_test.go)
- [service/history/workflow/task_generator.go](service/history/workflow/task_generator.go)
- [service/history/workflow/task_generator_mock.go](service/history/workflow/task_generator_mock.go)
- [service/history/workflow/task_generator_test.go](service/history/workflow/task_generator_test.go)
- [service/history/workflow/task_refresher.go](service/history/workflow/task_refresher.go)
- [service/history/workflow/task_refresher_test.go](service/history/workflow/task_refresher_test.go)
- [service/history/workflow/transaction.go](service/history/workflow/transaction.go)
- [service/history/workflow/transaction_impl.go](service/history/workflow/transaction_impl.go)
- [service/history/workflow/transaction_mock.go](service/history/workflow/transaction_mock.go)
- [service/history/workflow/transaction_test.go](service/history/workflow/transaction_test.go)
- [service/history/workflow/workflow_task_state_machine.go](service/history/workflow/workflow_task_state_machine.go)
- [tests/workflow_reset_test.go](tests/workflow_reset_test.go)

</details>



## Purpose and Scope

This page documents `MutableStateImpl`, the in-memory representation of a workflow execution's state within the History Service. It covers how mutable state is constructed, how history events mutate it, how it is loaded from and persisted to the database, and how `CloseTransactionAsSnapshot`/`CloseTransactionAsMutation` produce persistence writes and queue tasks.

For how shards load and cache mutable state across requests, see [Shard Management](#3.3). For how the generated tasks are subsequently processed, see [Task Generation and Queue Processing](#3.4). For how mutable state is synchronized across clusters, see [Replication System](#3.6). For how HSM sub-state machines are embedded within mutable state, see [HSM and CHASM Component Systems](#8.2). For the persistence interfaces that write the final snapshot, see [Execution and History Storage](#6.1).

---

## Role in the History Service

Every workflow execution in a shard is represented in memory as a `MutableStateImpl` [service/history/workflow/mutable_state_impl.go:128-278](). It is the authoritative, in-memory view of everything the server knows about a running or recently-closed workflow: activity schedules, timer registrations, child workflow initiations, signal queues, the current workflow task, search attributes, and more.

Mutable state is loaded on demand into a `WorkflowContext` (from the shard's workflow cache), mutated by API handler logic, and then flushed back to the database as part of a single atomic write. Each such flush is called a "transaction close."

Because the History Service uses an event-sourcing model (see [Key Concepts](#1.2)), the canonical record of workflow history is the sequence of `HistoryEvent` records stored per branch. `MutableStateImpl` is the derived projection of that history, kept in sync through two mutation paths:

| Path | Methods | Usage |
|---|---|---|
| **Active** | `Add*Event(...)` | New events are written as the workflow progresses |
| **Passive / Rebuild** | `Apply*Event(...)` | Historical events are replayed to reconstruct state |

Sources: [service/history/workflow/mutable_state_impl.go:1-120](), [service/history/workflow/context.go:140-230]()

---

## MutableStateImpl Data Model

`MutableStateImpl` is defined in [service/history/workflow/mutable_state_impl.go:128-278]().

Its fields fall into several logical groups:

### Core Execution Data

| Field | Type | Description |
|---|---|---|
| `executionInfo` | `*persistencespb.WorkflowExecutionInfo` | Bulk of workflow config, task queue, timeouts, versioning info, sub-state machines [service/history/workflow/mutable_state_impl.go:160]() |
| `executionState` | `*persistencespb.WorkflowExecutionState` | Run ID, state enum, status, start time, request IDs [service/history/workflow/mutable_state_impl.go:161]() |
| `hBuilder` | `*historybuilder.HistoryBuilder` | Accumulates history events within the current transaction [service/history/workflow/mutable_state_impl.go:172]() |
| `currentVersion` | `int64` | Current failover version for this transaction [service/history/workflow/mutable_state_impl.go:184]() |

### Pending State Maps

These hold the complete set of currently scheduled/pending items. They are loaded from the database record and updated as the workflow progresses.

| Field | Keyed By | Value Type |
|---|---|---|
| `pendingActivityInfoIDs` | Scheduled Event ID | `*persistencespb.ActivityInfo` [service/history/workflow/mutable_state_impl.go:130]() |
| `pendingActivityIDToEventID` | Activity ID | `int64` (Scheduled Event ID) [service/history/workflow/mutable_state_impl.go:131]() |
| `pendingTimerInfoIDs` | User Timer ID | `*persistencespb.TimerInfo` [service/history/workflow/mutable_state_impl.go:136]() |
| `pendingTimerEventIDToID` | Timer Start Event ID | Timer ID string [service/history/workflow/mutable_state_impl.go:137]() |
| `pendingChildExecutionInfoIDs` | Initiated Event ID | `*persistencespb.ChildExecutionInfo` [service/history/workflow/mutable_state_impl.go:141]() |
| `pendingRequestCancelInfoIDs` | Initiated Event ID | `*persistencespb.RequestCancelInfo` [service/history/workflow/mutable_state_impl.go:145]() |
| `pendingSignalInfoIDs` | Initiated Event ID | `*persistencespb.SignalInfo` [service/history/workflow/mutable_state_impl.go:149]() |
| `pendingSignalRequestedIDs` | Request ID string | `struct{}` [service/history/workflow/mutable_state_impl.go:153]() |

### Dirty Tracking Maps

For every pending-state map, there is a corresponding pair of "update" and "delete" maps tracking what changed in the **current transaction**. These are used by `CloseTransactionAsMutation` to produce a minimal delta write.

```
updateActivityInfos / deleteActivityInfos [service/history/workflow/mutable_state_impl.go:132-133]()
updateTimerInfos    / deleteTimerInfos [service/history/workflow/mutable_state_impl.go:138-139]()
updateChildExecutionInfos / deleteChildExecutionInfos [service/history/workflow/mutable_state_impl.go:142-143]()
updateRequestCancelInfos  / deleteRequestCancelInfos [service/history/workflow/mutable_state_impl.go:146-147]()
updateSignalInfos   / deleteSignalInfos [service/history/workflow/mutable_state_impl.go:150-151]()
updateSignalRequestedIDs  / deleteSignalRequestedIDs [service/history/workflow/mutable_state_impl.go:154-155]()
```

### Task Accumulation

| Field | Type | Description |
|---|---|---|
| `insertTasks` | `map[tasks.Category][]tasks.Task` | Tasks to be written atomically with the mutable state [service/history/workflow/mutable_state_impl.go:219]() |
| `bestEffortDeleteTasks` | `map[tasks.Category][]tasks.Key` | Task keys to delete after a successful write [service/history/workflow/mutable_state_impl.go:225]() |

### DB Synchronization Fields

These fields track what was last committed to the database, enabling optimistic concurrency control (OCC):

| Field | Purpose |
|---|---|
| `stateInDB` | Last known `WorkflowExecutionState.State` from DB [service/history/workflow/mutable_state_impl.go:168]() |
| `nextEventIDInDB` | Next event ID at last DB write; used as conditional [service/history/workflow/mutable_state_impl.go:169]() |
| `dbRecordVersion` | Monotonically increasing version for OCC [service/history/workflow/mutable_state_impl.go:176]() |

Sources: [service/history/workflow/mutable_state_impl.go:128-278](), [proto/internal/temporal/server/api/persistence/v1/executions.proto:56-322]()

---

## MutableStateImpl Structure Diagram

### Diagram: MutableStateImpl primary fields and collaborators

```mermaid
classDiagram
    class MutableStateImpl {
        +executionInfo WorkflowExecutionInfo
        +executionState WorkflowExecutionState
        +insertTasks map[Category][]Task
        +bestEffortDeleteTasks map[Category][]Key
        -pendingActivityInfoIDs map[int64]*ActivityInfo
        -pendingTimerInfoIDs map[string]*TimerInfo
        -pendingChildExecutionInfoIDs map[int64]*ChildExecutionInfo
        -pendingSignalInfoIDs map[int64]*SignalInfo
        -updateActivityInfos map[int64]*ActivityInfo
        -deleteActivityInfos map[int64]struct
        -stateInDB WorkflowExecutionState
        -nextEventIDInDB int64
        -dbRecordVersion int64
    }
    class HistoryBuilder {
        +AddWorkflowTaskScheduledEvent()
        +FlushBufferToCurrentBatch()
    }
    class workflowTaskStateMachine {
        +ApplyWorkflowTaskScheduledEvent()
        +ApplyWorkflowTaskStartedEvent()
        +ApplyWorkflowTaskCompletedEvent()
    }
    class TaskGeneratorImpl {
        +GenerateWorkflowStartTasks()
        +GenerateWorkflowCloseTasks()
        +GenerateActivityTimerTasks()
        +GenerateUserTimerTasks()
        +GenerateDirtySubStateMachineTasks()
    }
    class hsmNode["hsm.Node (stateMachineNode)"] {
        +Child()
        +OpLog()
        +Transition()
    }
    MutableStateImpl --> HistoryBuilder : "hBuilder"
    MutableStateImpl --> workflowTaskStateMachine : "workflowTaskManager"
    MutableStateImpl --> TaskGeneratorImpl : "taskGenerator"
    MutableStateImpl --> hsmNode : "stateMachineNode"
```

Sources: [service/history/workflow/mutable_state_impl.go:128-278](), [service/history/workflow/task_generator.go:34-125](), [service/history/workflow/workflow_task_state_machine.go:40-60]()

---

## Construction

Constructor functions are used depending on context:

| Function | When Used |
|---|---|
| `NewMutableState` | Fresh workflow execution [service/history/workflow/mutable_state_impl.go:281-370]() |
| `NewMutableStateFromDB` | Loading existing workflow from `WorkflowMutableState` proto [service/history/workflow/mutable_state_impl.go:426-574]() |

`NewMutableStateFromDB` overlays the DB record on top and initializes the root HSM as the root of the workflow state machines:

- Populates `pendingActivityInfoIDs`, `pendingTimerInfoIDs`, and other pending maps from DB record.
- Copies `executionInfo` and `executionState` from DB.
- Initializes `stateInDB` and `nextEventIDInDB`.
- Calls `hsm.NewRoot(...)` for CHASM integration, setting the root state machine node for the mutable state.

This process is called during workflow cache loading by `ContextImpl`.

### Load Flow Diagram

```mermaid
sequenceDiagram
    participant WC as "ContextImpl"
    participant EM as "ExecutionManager"
    participant MSF as "NewMutableStateFromDB"
    participant MS as "MutableStateImpl"
    participant HSM as "hsm.NewRoot"

    WC->>EM: "GetWorkflowExecution()"
    EM-->>WC: "WorkflowMutableState (dbRecord)"
    WC->>MSF: "NewMutableStateFromDB(shard, dbRecord, version)"
    MSF->>MS: "NewMutableState() --> base init"
    MSF->>MS: "populate pendingActivityInfoIDs, pendingTimerInfoIDs, ..."
    MSF->>MS: "executionInfo = dbRecord.ExecutionInfo"
    MSF->>MS: "executionState = dbRecord.ExecutionState"
    MSF->>MS: "stateInDB = executionState.State"
    MSF->>MS: "nextEventIDInDB = dbRecord.NextEventId"
    MSF->>HSM: "hsm.NewRoot(registry, StateMachineType, ms, ...)"
    HSM-->>MS: "stateMachineNode"
    MSF-->>WC: "*MutableStateImpl"
```

Sources: [service/history/workflow/mutable_state_impl.go:281-574](), [service/history/workflow/context.go:140-178]()

---

## The Add\* / Apply\* Pattern

Every event type has two corresponding methods on `MutableStateImpl`:

- **`Add*Event`** — Used during active workflow execution. Appends a new event to the `HistoryBuilder` and updates the pending state maps. Calls `TaskGenerator` methods to schedule derived tasks into `insertTasks`.
- **`Apply*Event`** — Used by `MutableStateRebuilderImpl.ApplyEvents` [service/history/workflow/mutable_state_rebuilder.go:72-101]() to replay existing history events. Updates in-memory pending state without generating new history or tasks.

The `MutableStateRebuilderImpl` uses the `Apply*` methods to reconstruct mutable state from persisted history during failover or recovery, calling `GenerateActivityTimerTasks` and `GenerateUserTimerTasks` on the task generator at the end [service/history/workflow/mutable_state_rebuilder.go:93-98]().

This pattern cleanly separates the workflow progression path from the replay/rebuild path.

Sources: [service/history/workflow/mutable_state_rebuilder.go:70-101](), [service/history/workflow/mutable_state_impl.go:1-120]()

---

## Workflow Task State Machine

`workflowTaskStateMachine` (in [service/history/workflow/workflow_task_state_machine.go:40-160]()) is a sub-component embedded in `MutableStateImpl`. It manages the lifecycle and state transitions of the current workflow task.

### State Transitions Diagram

```mermaid
stateDiagram-v2
    [*] --> "Scheduled": "ApplyWorkflowTaskScheduledEvent"
    "Scheduled" --> "Started": "ApplyWorkflowTaskStartedEvent"
    "Started" --> "Completed": "ApplyWorkflowTaskCompletedEvent"
    "Started" --> "Failed": "ApplyWorkflowTaskFailedEvent"
    "Started" --> "TimedOut": "ApplyWorkflowTaskTimedOutEvent"
```

- The `Apply*` methods are invoked during history event replay to update the internal workflow task state.
- The state machine tracks scheduling attempts, timeouts, and workflow task request IDs.
- It also supports handling of "transient" workflow tasks used after failures/timeouts.

Sources: [service/history/workflow/workflow_task_state_machine.go:40-154]()

---

## Transaction Close and Task Generation

At the completion of each workflow API call that modifies mutable state, `WorkflowContext` calls:

- **`CloseTransactionAsSnapshot`** — Produces a full `persistence.WorkflowSnapshot` representing the updated state.
- **`CloseTransactionAsMutation`** — Produces a delta `persistence.WorkflowMutation`, encoding only changes since the last DB write.

### Pre-Write Steps in `CloseTransaction`

Before produce the persistence record, `MutableStateImpl` regenerates imperative persistence tasks to ensure consistency:

```mermaid
flowchart TD
    T0["CloseTransactionAsMutation / CloseTransactionAsSnapshot"]
    T1["taskGenerator.GenerateActivityTimerTasks()"]
    T2["taskGenerator.GenerateUserTimerTasks()"]
    T3["taskGenerator.GenerateDirtySubStateMachineTasks(stateMachineRegistry)"]
    T4["generateMutableStateChecksum()"]
    T5["Produce WorkflowMutation or WorkflowSnapshot"]

    T0-->T1-->T2-->T3-->T4-->T5
```

- `GenerateActivityTimerTasks` and `GenerateUserTimerTasks` regenerate or refresh timer-related tasks [service/history/workflow/task_generator.go:79-88]().
- `GenerateDirtySubStateMachineTasks` triggers additional tasks required by embedded sub-state machines (HSM components) [service/history/workflow/task_generator.go:95-97]().
- Checksums ensure state integrity on persistence.

Sources: [service/history/workflow/mutable_state_impl.go:219-253](), [service/history/workflow/task_generator.go:79-97]()

---

## TaskGenerator

`TaskGenerator` is an interface mapping workflow state changes to persistence tasks [service/history/workflow/task_generator.go:34-98](), with `TaskGeneratorImpl` as its primary implementation.

### Key Task Generation Methods and Triggers

| Method | Task Type | Trigger/Context |
|---|---|---|
| `GenerateWorkflowStartTasks` | `WorkflowExecutionTimeoutTask` | Workflow start [service/history/workflow/task_generator.go:127-176]() |
| `GenerateWorkflowCloseTasks` | `CloseExecutionTask` | Workflow close [service/history/workflow/task_generator.go:38-62]() |
| `GenerateScheduleWorkflowTaskTasks` | Transfer task to schedule workflow task | Workflow task scheduling [service/history/workflow/task_generator.go:53-58]() |
| `GenerateActivityTasks` | Activity transfer task | Activity scheduled [service/history/workflow/task_generator.go:62-65]() |
| `GenerateDirtySubStateMachineTasks` | HSM-specific tasks | After HSM transitions [service/history/workflow/task_generator.go:95-97]() |

`TaskGeneratorImpl` holds references to the namespace registry, mutable state, configs, archival metadata, and logger.

Sources: [service/history/workflow/task_generator.go:34-176]()

---

## Task Refresher

`TaskRefresherImpl` [service/history/workflow/task_refresher.go:46-213]() can regenerate persistence task sets for a `MutableStateImpl` without replaying history events. It is used primarily in:

1. **Replication catch-up**: After rebuilding mutable state from history events, it refreshes all tasks for correctness [service/history/workflow/task_refresher.go:64-93]().
2. **Partial refresh**: Regenerates tasks only for specific sub-state machines based on versioned transition history, improving efficiency [service/history/workflow/task_refresher.go:95-213]().

It calls into the `TaskGenerator` interface to generate appropriate tasks and interacts closely with the mutable state and task scheduling layers.

Sources: [service/history/workflow/task_refresher.go:46-213]()

---

## Integration with HSM (Hierarchical State Machines)

`MutableStateImpl` integrates a root hierarchical state machine (HSM) node representing the overall workflow execution state machine. This root node is created by `mustInitHSM()` [service/history/workflow/mutable_state_impl.go:632-643](), which internally calls:

```go
hsm.NewRoot(registry, StateMachineType, ms, /* child stateMachines map */, ms)
```

- The workflow execution itself is the root state machine.
- Sub-state machines, such as Nexus operations and callbacks, are children nodes of the root.
- These state machines emit their own transitions, actions, and persistence tasks which are incorporated into `MutableStateImpl` during `CloseTransaction`.

This design enables modular, composable state mutation logic and task generation.

Sources: [service/history/workflow/mutable_state_impl.go:632-643]()

---

# Summary Diagram: Mutable State in Temporal Workflow Lifecycle

```mermaid
graph TD
  A[History Service: API Handler] -->|Fetch workflow execution key| B[ContextImpl]
  B -->|Load from persisted DB| C[MutableStateImpl]
  C -->|Initialize root HSM| D[hsm.NewRoot]
  C -->|Mutations via Add*Event| E[HistoryBuilder + MutableState fields]
  C -->|Apply*Event replay| E
  E -->|Generate tasks| F[TaskGeneratorImpl]
  F -->|Add tasks for persistence| C.insertTasks
  B -->|CloseTransactionAsMutation| G[Flush to DB: WorkflowMutation]
  B -->|CloseTransactionAsSnapshot| H[Flush to DB: WorkflowSnapshot]
  G & H -->|Write atomic snapshot or delta| I[Persistence Layer]
  I -->|Replicates and indexes| J[Task Execution, Visibility, Matching]
  C -->|Create Workflow Task State Machine| K[workflowTaskStateMachine]

  classDef codefill fill:#eee,stroke:#000,stroke-width:0.5px
  class B,C,D,E,F,G,H,I,K codefill
```

This diagram connects Temporal's natural-language components such as "Fetch workflow execution," "Add events," and "CloseTransaction" to concrete code entities: `ContextImpl`, `MutableStateImpl`, `hsm.NewRoot`, `TaskGeneratorImpl`, and persistence flush methods.

Sources: Combined from [service/history/workflow/mutable_state_impl.go](), [service/history/workflow/context.go](), [service/history/workflow/task_generator.go](), [service/history/workflow/workflow_task_state_machine.go](), [service/history/workflow/mutable_state_rebuilder.go]()

---

# References

- `MutableStateImpl` core: [service/history/workflow/mutable_state_impl.go:128-278]()
- Mutable state construction: [service/history/workflow/mutable_state_impl.go:281-574]()
- Workflow task state machine: [service/history/workflow/workflow_task_state_machine.go:40-160]()
- Task generation: [service/history/workflow/task_generator.go:34-176]()
- Task refresher: [service/history/workflow/task_refresher.go:46-213]()
- Mutable state rebuild: [service/history/workflow/mutable_state_rebuilder.go:72-103]()
- Context loading: [service/history/workflow/context.go:140-178]()

---

This concludes the detailed technical explanation and documentation of mutable state management in Temporal's History Service.

---

# Page: Shard Management

# Shard Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cluster/fx.go](common/cluster/fx.go)
- [common/deadlock/deadlock.go](common/deadlock/deadlock.go)
- [common/deadlock/deadlock_test.go](common/deadlock/deadlock_test.go)
- [common/pingable/pingable.go](common/pingable/pingable.go)
- [service/history/shard/context_impl.go](service/history/shard/context_impl.go)
- [service/history/shard/context_test.go](service/history/shard/context_test.go)
- [service/history/shard/context_testutil.go](service/history/shard/context_testutil.go)
- [service/history/shard/controller_impl.go](service/history/shard/controller_impl.go)
- [service/history/shard/controller_test.go](service/history/shard/controller_test.go)
- [service/history/shard/fx.go](service/history/shard/fx.go)

</details>





## Purpose and Scope

This page documents the shard context lifecycle (`ContextImpl`), the shard controller (`ControllerImpl`), the RangeID lease renewal mechanism, and how ownership loss is handled in the History service.

The History service partitions workflow execution state across a fixed number of shards (set via `NumberOfShards` [service/history/shard/controller_test.go:151-151]()). Each workflow is pinned to one shard by hashing its Namespace ID and Workflow ID [service/history/shard/controller_impl.go:171-171](). Exclusive ownership is enforced via a **RangeID** lease in the persistence layer [service/history/shard/context_impl.go:134-134]().

---

## Key Components

**Component Relationship Diagram:**

```mermaid
graph TD
    CI["ControllerImpl [service/history/shard/controller_impl.go]"] -->|"owns N shards via"| HS["historyShards map"]
    CI -->|"verifies ownership via"| OW["ownership"]
    CI -->|"creates contexts via"| CF["ContextFactory"]
    OW -->|"ring lookup via"| SR["ServiceResolver"]
    HS -->|"entries are"| CX["ContextImpl [service/history/shard/context_impl.go]"]
    CX -->|"mints task IDs via"| TKM["taskKeyManager"]
    CX -->|"resolves engine via"| EF["engineFuture"]
    CX -->|"leases RangeID via"| PSM["persistenceShardManager"]
    CX -->|"workflow ops via"| EM["executionManager"]
    TKM -->|"exhausted range triggers"| RR["renewRangeLocked()"]
    RR -->|"UpdateShard RangeId++"| PSM
    EF -->|"resolved by"| ENG["historyi.Engine"]
```

*Sources: [service/history/shard/controller_impl.go:39-60](), [service/history/shard/context_impl.go:83-154](), [service/history/shard/controller_impl.go:70-103]()*

### `ContextImpl`
`ContextImpl` [service/history/shard/context_impl.go:88-161]() implements the `historyi.ShardContext` interface. It manages the lifecycle of a single shard on a host, acting as the primary coordinator for task generation, persistence, and HSM (Hierarchical State Machine) registry [service/history/shard/context_impl.go:154-158]().

| Field | Type | Protection | Purpose |
|-------|------|------------|---------|
| `shardID` | `int32` | constant | Shard identifier [service/history/shard/context_impl.go:90-90]() |
| `state` | `contextState` | `stateLock` | Lifecycle phase [service/history/shard/context_impl.go:133-133]() |
| `shardInfo` | `*persistencespb.ShardInfo` | `rwLock` | Persisted metadata including `RangeId` [service/history/shard/context_impl.go:140-140]() |
| `taskKeyManager` | `*taskKeyManager` | `rwLock` | Assigns task IDs within current range [service/history/shard/context_impl.go:147-147]() |
| `engineFuture` | `*future.FutureImpl` | — | Resolves once the engine is started [service/history/shard/context_impl.go:102-102]() |
| `ioSemaphore` | `locks.PrioritySemaphore` | — | Controls concurrency of persistence requests [service/history/shard/context_impl.go:129-129]() |

Other notable internal fields include:

- `owner`: String owning the shard.
- `executionManager`: Persistence interface for workflow execution.
- `persistenceShardManager`: Persistence interface for shard metadata.
- `namespaceRegistry`: Namespace resolution.
- `taskCategoryRegistry`: Task category management.
- `handoverTracker`: Tracks namespace-level handovers for replication tasks.
- `stateMachineRegistry`, `chasmRegistry`: Registries for workflow state machines and CHASM libraries.
- `businessIDRateLimiters`: In-memory cache of rate limiters for business IDs.

*Sources: [service/history/shard/context_impl.go:88-161]().*

### `ControllerImpl`
`ControllerImpl` [service/history/shard/controller_impl.go:39-66]() is the per-host manager that tracks which shards this host currently owns and drives acquisition and release. It is initialized via `ControllerProvider` [service/history/shard/controller_impl.go:70-103]() and managed by the `fx` lifecycle [service/history/shard/fx.go:15-27](). It maintains a map of `historyShards` [service/history/shard/controller_impl.go:41-41]() and handles initial shard acquisition completion via `initialShardsAcquired` [service/history/shard/controller_impl.go:58-58]().

It includes:

- `historyShards`: map of shardID to `historyi.ControllableContext` (typically `ContextImpl`).
- `ownership`: An ownership manager that manages consistent shard ownership via a ring and membership resolver.
- `lingerState`: Tracks shards that have lost ownership but linger for a period to ensure smooth handoff.
- `status`: Tracks controller start/stop state.

*Sources: [service/history/shard/controller_impl.go:39-66](), [service/history/shard/controller_impl.go:70-103](), [service/history/shard/fx.go:15-27]().*

---

## Shard Context State Machine

Each `ContextImpl` advances through states defined in [service/history/shard/context_impl.go:67-72](). Transitions are driven by `contextRequest` types [service/history/shard/context_impl.go:174-182]().

**State Machine Diagram:**

```mermaid
stateDiagram-v2
    [*] --> contextStateInitialized : "ContextFactory.CreateContext()"
    contextStateInitialized --> contextStateAcquiring : "contextRequestAcquire [service/history/shard/context_impl.go:177]"
    contextStateAcquiring --> contextStateAcquired : "contextRequestAcquired [service/history/shard/context_impl.go:178]"
    contextStateAcquiring --> contextStateStopping : "contextRequestLost / contextRequestStop"
    contextStateAcquired --> contextStateStopping : "contextRequestLost [service/history/shard/context_impl.go:179] / contextRequestStop [service/history/shard/context_impl.go:180]"
    contextStateStopping --> contextStateStopped : "contextRequestFinishStop [service/history/shard/context_impl.go:181]"
    contextStateStopped --> [*]
```

Lifecycle states:

- **Initialized:** Created but not attempting acquisition yet.
- **Acquiring:** Attempting to acquire ownership lease (RangeID).
- **Acquired:** Ownership lease held, shard is active.
- **Stopping:** Ownership lost or requested stop, tidying up.
- **Stopped:** Shard context fully stopped.

*Sources: [service/history/shard/context_impl.go:67-72](), [service/history/shard/context_impl.go:174-182]()*

---

## Shard Acquisition Flow

Acquisition is triggered on service start or membership changes. The controller iterates through shard IDs and checks ownership via the `ServiceResolver` [service/history/shard/controller_test.go:150-167]().

**Acquisition Sequence:**

```mermaid
sequenceDiagram
    participant CI as "ControllerImpl.acquireShards() [service/history/shard/controller_impl.go]"
    participant SR as "membership.ServiceResolver.Lookup()"
    participant CF as "ContextFactory.CreateContext()"
    participant CX as "ContextImpl (background)"
    participant PSM as "persistence.ShardManager.UpdateShard()"

    CI->>SR: Lookup(shardID)
    SR-->>CI: "this host"
    CI->>CF: CreateContext(shardID)
    CF-->>CI: ContextImpl (state=Acquiring)
    Note over CX: acquireShard() goroutine
    CX->>PSM: UpdateShard(RangeId N+1)
    PSM-->>CX: Success
    CX->>CX: CreateEngine()
    CX->>CX: engineFuture.Set(engine)
    CX->>CX: state = Acquired
```

The controller first looks up which host should own a shard, and if it is itself, it creates a `ContextImpl` in `Acquiring` state. Then asynchronously the `ContextImpl` tries to acquire ownership by atomically incrementing the shard's RangeID with `ShardManager.UpdateShard()`. Upon success, it creates the shard engine and transitions the state to `Acquired` [service/history/shard/controller_impl.go:230-276]().

*Sources: [service/history/shard/controller_impl.go:230-276](), [service/history/shard/controller_test.go:150-180]()*

---

## RangeID and Task Key Management

The `RangeID` is the exclusive ownership token for the shard. Each persistence write must specify the current RangeID; any mismatch triggers an ownership loss error.

The `taskKeyManager` inside `ContextImpl` generates sequential task IDs within a batch allocated under the current RangeID. When the current batch is exhausted, it triggers `renewRangeLocked()` in `ContextImpl`:

1. **Drain in-flight requests:** It waits for all in-flight operations to complete before renewing the lease to prevent conflicts [service/history/shard/context_impl.go:145-146]().
2. **Increment RangeID:** It increments the RangeID and calls `ShardManager.UpdateShard()` to persist the new lease ownership.
3. **Update taskKeyManager RangeID:** The new RangeID defines the new range of valid task IDs.

**Important Locking Constraint:** The `ioSemaphore` controls concurrency of shard persistence requests. It must **never** be acquired while holding the `rwLock` (used to protect shardInfo) to avoid deadlocks during the range renewal [service/history/shard/context_impl.go:127-129]().

The Channel from taskKey exhaustion to RangeID renewal is critical to ensuring safe task ID generation and exclusive ownership.

*Sources: [service/history/shard/context_impl.go:127-129](), [service/history/shard/context_impl.go:141-147]().*

---

## Ownership Loss Handling

Ownership loss occurs when the shard's ownership lease is lost, either detected by failed persistence writes returning `ShardOwnershipLost` error or by external signals such as membership changes.

When a write is attempted with a stale RangeID, the persistence layer returns a `ShardOwnershipLostError`. Upon detection, the shard `ContextImpl` transitions through stopping and stopped states:

- `contextRequestLost` triggers stopReason `stopReasonOwnershipLost` [service/history/shard/context_impl.go:174-182]().

The controller is notified via `closeCallback(shardID)` which removes the shard context from its map and finalizes the shutdown.

Additionally, the consistency checker can detect clock inconsistencies (vector clocks too far ahead) and trigger a ownership loss unload to maintain correctness [service/history/api/consistency_checker.go:221-225]().

**Ownership Loss Sequence:**

```mermaid
sequenceDiagram
    participant caller as "Engine Caller"
    participant ctx as "ContextImpl [service/history/shard/context_impl.go]"
    participant psm as "persistence.ShardManager"
    participant ctrl as "ControllerImpl [service/history/shard/controller_impl.go]"

    caller->>ctx: Write Operation (RangeID N)
    ctx->>psm: UpdateShard with RangeID N
    psm-->>ctx: ShardOwnershipLostError
    ctx->>ctx: transition(contextRequestLost) -> state = Stopping
    ctx->>ctrl: closeCallback(shardID)
    ctrl->>ctx: FinishStop()
    ctx->>ctx: state = Stopped
```

*Sources: [service/history/shard/context_impl.go:174-182](), [service/history/shard/controller_impl.go:214-225](), [service/history/api/consistency_checker.go:201-226](), [service/history/api/consistency_checker_test.go:221-225]().*

---

## Shard Lingering

To enable graceful transitions and avoid sudden ownership drops, the `ControllerImpl` supports a linger phase for shards that have lost ownership but still serve transient requests.

- Lingering shards are tracked in `lingerState.shards` [service/history/shard/controller_impl.go:43-46]().
- The linger duration is capped at `shardLingerMaxTimeLimit` (1 minute) [service/history/shard/controller_impl.go:30-30]().
- Lingering shards respond to requests but will not serve new ownership-required tasks.

This mechanism ensures smooth handover in the cluster and mitigates race conditions during rebalancing.

*Sources: [service/history/shard/controller_impl.go:30-30](), [service/history/shard/controller_impl.go:43-46]().*

---

## Deadlock Detection Integration

Shards and the shard controller participate in the server's deadlock detection system through the `pingable.Pingable` interface [common/pingable/pingable.go:8-10]().

- The `ControllerImpl` exposes liveness checks by probing its main lock and shard contexts with a 10-second timeout [service/history/shard/controller_impl.go:137-153]().
- The `deadlockDetector` runs periodic pings and tracks latency of checks, logging and potentially killing the server if a deadlock (lock blockage) is detected [common/deadlock/deadlock.go:177-198]().

This integration helps early detection of server stalls caused by synchronization issues.

*Sources: [service/history/shard/controller_impl.go:137-153](), [common/deadlock/deadlock.go:177-198](), [common/deadlock/deadlock.go:41-52]().*

---

## Summary

The shard management system in Temporal's History service consists of:

- A per-host `ControllerImpl` managing assigned shards.
- Individual `ContextImpl` instances representing shard ownership state and lifecycle.
- Exclusive ownership managed via a RangeID lease held in persistence.
- Mechanisms for range renewal and task key allocation tied to range validity.
- Handling of ownership loss and graceful shutdown.
- Lingering during ownership handoff for smooth handover.
- Integration with deadlock detection monitoring to detect potential concurrency issues.

This design ensures correctness, scalability, and reliability of shard state management in a distributed Temporal cluster.

---

# Additional Diagrams Bridging System Terminology to Code Entities

### 1. From System Roles to Code Classes in Shard Management

```mermaid
graph TD
    A["Shard Controller (manages shard ownership)"] -->|Implemented by| B["ControllerImpl"]
    A -->|Managed by fx lifecycle| C["fx lifecycle hook in shard/fx.go"]

    D["Shard Context (represents single shard ownership)"] -->|Implemented by| E["ContextImpl"]
    F["Task ID Allocation within Shard"] -.->|Part of| E["ContextImpl.taskKeyManager"]

    G["Persistence Layer Lease Enforcement"] -->|Operation| H["persistence.ShardManager.UpdateShard"]
    E -->|Uses for lease management| H

    I["Shard Engine (workflow state engine)"] -->|Created by| E
    E -->|Exposes via future| J["future.FutureImpl[Engine]"]

    K["Ownership Lookup and Ring"] -->|Used by| B
    B -->|Calls| L["membership.ServiceResolver.Lookup()"]
```

---

### 2. Shard Acquisition and Ownership Loss Flow in Code

```mermaid
sequenceDiagram
    participant Controller as "ControllerImpl"
    participant ServiceResolver as "membership.ServiceResolver"
    participant ContextFactory as "ContextFactoryProvider"
    participant ShardContext as "ContextImpl"
    participant Persistence as "persistence.ShardManager"
    participant Engine as "Engine"

    Controller->>ServiceResolver: Lookup shard ownership
    alt Owned by this host
        Controller->>ContextFactory: CreateContext(shardID)
        ContextFactory-->>Controller: ContextImpl in Acquiring state
        par In background goroutine
            ShardContext->>Persistence: UpdateShard (increment RangeID)
            Persistence-->>ShardContext: Success
            ShardContext->>Engine: Create engine and set engineFuture
            ShardContext->>ShardContext: Transition to Acquired state
        end
    else Owned by other host
        Controller skips shard
    end

    Note over ShardContext, Persistence: On write with stale RangeID
    ShardContext->>Persistence: Write operation
    Persistence-->>ShardContext: ShardOwnershipLost error
    ShardContext->>ShardContext: Transition to Stopping
    ShardContext->>Controller: closeCallback
    Controller->>ShardContext: Finish shard stop
```

---

*Sources: Integrated from [service/history/shard/context_impl.go](), [service/history/shard/controller_impl.go](), [service/history/shard/controller_test.go](), [service/history/shard/fx.go](), [common/deadlock/deadlock.go]().*

---

# Page: Task Generation and Queue Processing

# Task Generation and Queue Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/tasks/benchmark_test.go](common/tasks/benchmark_test.go)
- [common/tasks/interleaved_weighted_round_robin.go](common/tasks/interleaved_weighted_round_robin.go)
- [common/tasks/interleaved_weighted_round_robin_test.go](common/tasks/interleaved_weighted_round_robin_test.go)
- [common/tasks/scheduler.go](common/tasks/scheduler.go)
- [common/tasks/scheduler_mock.go](common/tasks/scheduler_mock.go)
- [common/tasks/task.go](common/tasks/task.go)
- [common/tasks/task_mock.go](common/tasks/task_mock.go)
- [common/workercommands/dispatcher.go](common/workercommands/dispatcher.go)
- [common/workercommands/dispatcher_test.go](common/workercommands/dispatcher_test.go)
- [service/history/archival_queue_factory.go](service/history/archival_queue_factory.go)
- [service/history/configs/task.go](service/history/configs/task.go)
- [service/history/ndc_standby_task_util.go](service/history/ndc_standby_task_util.go)
- [service/history/ndc_standby_task_util_test.go](service/history/ndc_standby_task_util_test.go)
- [service/history/ndc_task_util.go](service/history/ndc_task_util.go)
- [service/history/outbound_queue_active_task_executor.go](service/history/outbound_queue_active_task_executor.go)
- [service/history/outbound_queue_active_task_executor_test.go](service/history/outbound_queue_active_task_executor_test.go)
- [service/history/outbound_queue_factory.go](service/history/outbound_queue_factory.go)
- [service/history/outbound_queue_standby_task_executor.go](service/history/outbound_queue_standby_task_executor.go)
- [service/history/outbound_queue_standby_task_executor_test.go](service/history/outbound_queue_standby_task_executor_test.go)
- [service/history/parent_child_events_test.go](service/history/parent_child_events_test.go)
- [service/history/queues/executable.go](service/history/queues/executable.go)
- [service/history/queues/executable_mock.go](service/history/queues/executable_mock.go)
- [service/history/queues/executable_test.go](service/history/queues/executable_test.go)
- [service/history/queues/metrics.go](service/history/queues/metrics.go)
- [service/history/queues/priority_assigner.go](service/history/queues/priority_assigner.go)
- [service/history/queues/priority_assigner_test.go](service/history/queues/priority_assigner_test.go)
- [service/history/queues/queue_base.go](service/history/queues/queue_base.go)
- [service/history/queues/queue_base_test.go](service/history/queues/queue_base_test.go)
- [service/history/queues/queue_immediate.go](service/history/queues/queue_immediate.go)
- [service/history/queues/queue_scheduled.go](service/history/queues/queue_scheduled.go)
- [service/history/queues/queue_scheduled_test.go](service/history/queues/queue_scheduled_test.go)
- [service/history/queues/reader.go](service/history/queues/reader.go)
- [service/history/queues/reader_group.go](service/history/queues/reader_group.go)
- [service/history/queues/reader_group_test.go](service/history/queues/reader_group_test.go)
- [service/history/queues/reader_test.go](service/history/queues/reader_test.go)
- [service/history/queues/rescheduler.go](service/history/queues/rescheduler.go)
- [service/history/queues/rescheduler_mock.go](service/history/queues/rescheduler_mock.go)
- [service/history/queues/rescheduler_test.go](service/history/queues/rescheduler_test.go)
- [service/history/queues/scheduler.go](service/history/queues/scheduler.go)
- [service/history/queues/slice.go](service/history/queues/slice.go)
- [service/history/queues/slice_test.go](service/history/queues/slice_test.go)
- [service/history/queues/tracker.go](service/history/queues/tracker.go)
- [service/history/standby_task_events.go](service/history/standby_task_events.go)
- [service/history/timer_queue_active_task_executor.go](service/history/timer_queue_active_task_executor.go)
- [service/history/timer_queue_active_task_executor_test.go](service/history/timer_queue_active_task_executor_test.go)
- [service/history/timer_queue_factory.go](service/history/timer_queue_factory.go)
- [service/history/timer_queue_standby_task_executor.go](service/history/timer_queue_standby_task_executor.go)
- [service/history/timer_queue_standby_task_executor_test.go](service/history/timer_queue_standby_task_executor_test.go)
- [service/history/timer_queue_task_executor_base.go](service/history/timer_queue_task_executor_base.go)
- [service/history/timer_queue_task_executor_base_test.go](service/history/timer_queue_task_executor_base_test.go)
- [service/history/transfer_queue_active_task_executor.go](service/history/transfer_queue_active_task_executor.go)
- [service/history/transfer_queue_active_task_executor_test.go](service/history/transfer_queue_active_task_executor_test.go)
- [service/history/transfer_queue_factory.go](service/history/transfer_queue_factory.go)
- [service/history/transfer_queue_standby_task_executor.go](service/history/transfer_queue_standby_task_executor.go)
- [service/history/transfer_queue_standby_task_executor_test.go](service/history/transfer_queue_standby_task_executor_test.go)
- [service/history/visibility_queue_factory.go](service/history/visibility_queue_factory.go)

</details>



This page describes how the Temporal History service generates and processes asynchronous tasks. Tasks represent units of work—such as scheduling workflow tasks, starting activities, updating visibility, and replicating state—that are decoupled from the main workflow state transition to ensure reliability and scalability.

## Overview

Task generation converts workflow state transitions into asynchronous work units. Each `MutableStateImpl` instance manages task generation via its internal logic and the `TaskGenerator` interface. When workflow events are applied, the mutable state invokes task generator methods to create tasks. Generated tasks are stored in `MutableStateImpl.InsertTasks`, keyed by `tasks.Category`. These are persisted atomically with the workflow state during the shard's transaction commit.

The queue framework then loads these tasks from the database, wraps them in `Executable` objects, and schedules them for execution via a multi-stage pipeline involving readers, schedulers, and executors.

### Task Lifecycle Flow

```mermaid
sequenceDiagram
    participant MS as "MutableStateImpl"
    participant TG as "TaskGeneratorImpl"
    participant DB as "ExecutionManager"
    participant QB as "queues.queueBase"
    participant S as "queues.Scheduler"
    participant E as "queues.Executor"

    MS->>TG: "GenerateActivityTasks(eventID)"
    TG->>MS: "AddTasks(tasks.ActivityTask)"
    MS->>DB: "CloseTransactionAsMutation(Persist Tasks)"
    
    Note over QB, E: "Asynchronous Processing"
    QB->>DB: "Load Tasks (Pagination)"
    QB->>S: "Submit(Executable)"
    S->>E: "Execute(ctx, Executable)"
    E->>MS: "Load & Process (e.g., sync to Matching)"
```

Sources:  
- [service/history/workflow/mutable_state_impl.go:128-200]()  
- [service/history/workflow/task_generator.go:34-96]()  
- [service/history/queues/executable.go:123-164]()

---

## Task Generation via TaskGenerator

The `TaskGenerator` interface provides methods that convert workflow state transitions into queueable tasks. The `TaskGeneratorImpl` is the main implementation in the `workflow` package that generates these tasks when events happen in the `MutableStateImpl`.

These tasks correspond to workflow side-effects that need asynchronous processing, for example scheduling an activity or firing a timer.

### Task Categories

Tasks are organized into distinct categories, each processed by a dedicated queue subsystem:

| Category              | Nature       | Responsibility                              |
|-----------------------|--------------|--------------------------------------------|
| `CategoryTransfer`    | Immediate    | Workflow tasks, starting activities, external signals, child workflows |
| `CategoryTimer`       | Scheduled    | User timers, activity and workflow timeouts, retries, workflow backoff  |
| `CategoryVisibility`  | Immediate    | Visibility store updates (start, upsert, close, delete execution)       |
| `CategoryReplication` | Immediate    | Cross-cluster replication and synchronization                          |
| `CategoryOutbound`    | Immediate    | External communications like Nexus operations                         |

These categories affect persistence, queue tracking, and queue processors.

Sources:  
- [service/history/workflow/task_generator.go:34-96]()  
- [service/history/tasks/category.go:1-50]()

### Workflow Task State Machine

The lifecycle of Workflow Tasks (WFTs) within a workflow mutable state is managed via a dedicated state machine `workflowTaskStateMachine`. This state machine transitions workflow execution states and handles special scenarios like "transient workflow tasks" that occur on retries for maintaining integrity and correct Build ID usage across retries.

Sources:  
- [service/history/workflow/workflow_task_state_machine.go:40-44]()  
- [service/history/workflow/workflow_task_state_machine.go:75-83]()  
- [service/history/workflow/workflow_task_state_machine.go:113-118]()

---

## Queue Processing Framework

The queue framework is responsible for fetching, scheduling, and executing tasks specific to a shard and task category. The core abstraction is `queueBase`, which coordinates multiple readers, a scheduler, and an executor.

### Queue Architecture (Code Entity Space)

```mermaid
flowchart TD
    subgraph "ShardContext (historyi.ShardContext)"
        Q["queues.Queue Interface"]
    end

    Q --> QB["queues.queueBase"]
    QB --> RG["queues.ReaderGroup"]
    RG --> R["queues.Reader"]
    
    R --> S["queues.Scheduler"]
    S --> CSW["queues.CommonSchedulerWrapper"]
    
    CSW --> Exec["queues.Executor"]
    
    subgraph Executors
        TRATE["history.transferQueueActiveTaskExecutor"]
        TQATE["history.timerQueueActiveTaskExecutor"]
        VQTE["history.visibilityQueueTaskExecutor"]
        RQTE["history.replicationQueueTaskExecutor"]
        OQATE["history.outboundQueueActiveTaskExecutor"]
    end
    
    Exec -- "Transfer Tasks" --> TRATE
    Exec -- "Timer Tasks" --> TQATE
    Exec -- "Visibility Tasks" --> VQTE
    Exec -- "Replication Tasks" --> RQTE
    Exec -- "Outbound Tasks" --> OQATE
```

This diagram clarifies how the queue for a given category is constructed and processed inside a shard.

Sources:  
- [service/history/queues/queue_base.go:55-87]()  
- [service/history/queues/queue_base.go:136-175]()  
- [service/history/transfer_queue_active_task_executor.go:55-75]()  
- [service/history/timer_queue_active_task_executor.go:45-73]()  
- [service/history/visibility_queue_task_executor.go:48-71]()  
- [service/history/outbound_queue_factory.go:119-184]()

### 1. Task Loading and Readers

`queueBase` manages a `ReaderGroup` abstraction that holds one or more `Reader` instances. Readers paginate through persistence using registered pagination functions to load tasks efficiently.

`NewReader` initializes readers with configurable options including `MaxPendingTasksCount`. Non-default readers get a reduced capacity to avoid repeated loading/unloading thrashing and to ensure the default reader remains reliable.

Sources:  
- [service/history/queues/queue_base.go:142-175]()  
- [service/history/queues/queue_base.go:179-192]()

### 2. Executable Wrapper

Each loaded task is wrapped in an `executableImpl` which implements the `Executable` interface.

Responsibilities of `executableImpl` include:  
- Tracking state and attempts with sync and atomic primitives.  
- Managing task priority via a configured `PriorityAssigner`.  
- Handling scheduled time and latency metrics.  
- Integrating with a `Rescheduler` for retries and backoff.  
- Logging and metrics instrumentation attached to execution.

This abstraction bridges low-level persistence entities to higher-level controlled processing.

Sources:  
- [service/history/queues/executable.go:44-53]()  
- [service/history/queues/executable.go:123-164]()

### 3. Scheduling and Priority

Scheduling uses layered logic:  
- Tasks submitted by readers to `Scheduler` implementations that in turn dispatch to executors.  
- Failed or waiting tasks are rescheduled with different policies: general reschedule, not-ready reschedule, resource-exhausted reschedule, and dependency-not-completed reschedule, each configured with different backoff policies.  
- Task attempts exceeding thresholds are logged with more metrics, and tasks in resource exhaustion state are treated specially to avoid overload.

Sources:  
- [service/history/queues/executable.go:85-98]()  
- [service/history/queues/executable.go:153-162]()  
- [service/history/queues/queue_base.go:145-161]()  

---

## Task Executors (Active vs. Standby)

### Active Task Executors

Active task executors perform side-effecting operations on tasks because the shard is the active owner of the workflow.

- The `transferQueueActiveTaskExecutor` handles transfer tasks like starting activities, workflow tasks, cancel signals, child workflows, and reset operations. It executes actual commands on the workflow state and synchronizes these to Matching and external systems.

- The `timerQueueActiveTaskExecutor` manages timer tasks such as user timers, activity/workflow timeouts, and CHASM-related tasks. It loads the workflow mutable state, applies timer events, and updates workflow execution accordingly.

- The `visibilityQueueTaskExecutor` updates or removes workflow execution entries in the visibility store. It handles start, upsert, close, and delete visibility operations asynchronously.

All active executors instrument metrics and logs with namespace and task type tags, setting `ExecutedAsActive = true`.

Sources:  
- [service/history/transfer_queue_active_task_executor.go:53-76]()  
- [service/history/timer_queue_active_task_executor.go:45-142]()  
- [service/history/visibility_queue_task_executor.go:73-350]()

### Standby Task Executors

Standby executors belong to passive clusters processing replicated state. They mainly validate data consistency, retry until replication catches up, or discards stale tasks when safe.

- The `timerQueueStandbyTaskExecutor` validates that replication has applied events before firing timers or retries the tasks until active cluster processing catches up. It discards tasks when appropriate delays have elapsed.

- The `transferQueueStandbyTaskExecutor` similarly processes transfer tasks but never applies state changes; instead, it verifies correctness and reliability of replicated data.

- Standby executors handle namespace handovers by returning a specific error `consts.ErrNamespaceHandover` to delay execution until ready.

- For CHASM side-effect tasks, validation steps determine whether the task still exists logically or is stale and can be discarded safely.

All standby executors mark executions with `ExecutedAsActive = false`.

Sources:  
- [service/history/timer_queue_standby_task_executor.go:74-124]()  
- [service/history/transfer_queue_standby_task_executor.go:50-128]()  
- [service/history/timer_queue_standby_task_executor.go:126-203]()  

---

## Error Handling and Dead Letter Queue (DLQ)

The `executableImpl` manages task execution errors robustly:

1. **Retries:** Tasks are retried on failure up to `resubmitMaxAttempts` (default 10). Backoff policies vary depending on error types (not ready, resource exhausted, dependencies).

2. **Terminal Errors:** Errors implementing `MaybeTerminalTaskError` with `IsTerminalTaskError()` true will not be retried and lead the task to be sent immediately to the Dead Letter Queue if DLQ is enabled for that task category.

3. **Unexpected Errors:** Tasks with numerous unexpected errors exceeding configured thresholds are escalated and moved to DLQ for investigation.

The DLQ ensures that problematic tasks are isolated without blocking overall queue processing.

Sources:  
- [service/history/queues/executable.go:59-67]()  
- [service/history/queues/executable.go:73-78]()  
- [service/history/queues/executable.go:93-105]()  
- [service/history/queues/executable.go:162-178]()

---

# Summary Diagram: Processing Flow from Task Generation to Execution

```mermaid
flowchart LR
    MS[MutableStateImpl (service/history/workflow/mutable_state_impl.go)]
    TG[TaskGeneratorImpl (service/history/workflow/task_generator.go)]
    DB[ExecutionManager Persistence (service/history/persistence/*)]
    QB[queues.queueBase (service/history/queues/queue_base.go)]
    RG[queues.ReaderGroup]
    R[queues.Reader]
    S[queues.Scheduler]
    E[queues.Executor]
    TAE[TransferQueueActiveTaskExecutor (service/history/transfer_queue_active_task_executor.go)]
    TSE[TimerQueueStandbyTaskExecutor (service/history/timer_queue_standby_task_executor.go)]
    TVA[TimerQueueActiveTaskExecutor (service/history/timer_queue_active_task_executor.go)]
    VQE[VisibilityQueueTaskExecutor (service/history/visibility_queue_task_executor.go)]
    TSE2[TransferQueueStandbyTaskExecutor (service/history/transfer_queue_standby_task_executor.go)]

    MS --> TG --> MS
    MS --> DB
    DB --> QB --> RG --> R --> S --> E
    E -->|Transfer Tasks| TAE
    E -->|Timer Tasks| TVA
    E -->|Visibility Tasks| VQE
    E -->|Timer Tasks Standby| TSE
    E -->|Transfer Tasks Standby| TSE2
```

This flow covers the full loop from workflow mutable state task generation through persistence, loading via the queue system, scheduling, and finally execution by active or standby executors.

Sources:  
- [service/history/workflow/mutable_state_impl.go:128-200]()  
- [service/history/workflow/task_generator.go:34-96]()  
- [service/history/queues/queue_base.go:55-87]()  
- [service/history/transfer_queue_active_task_executor.go:53-76]()  
- [service/history/timer_queue_active_task_executor.go:45-142]()  
- [service/history/timer_queue_standby_task_executor.go:74-124]()  
- [service/history/visibility_queue_task_executor.go:73-127]()

---

# Concluding Notes

- Task generation encapsulates side-effecting workflow operations into asynchronous tasks, enhancing reliability and durability.
- The queue framework abstracts task paginated loading, prioritization, scheduling, and execution coordination.
- Active executors perform mutations and side effects, while standby executors validate and synchronize replicated state across clusters.
- The design separates concerns, horizontally partitions workload by shards, and supports fine-grained dynamic configurations for task retry and backoff policies.
- This layer provides key guarantees for Temporal’s strong consistency, graceful failover, and observability of workflows at scale.

This detailed understanding is essential for contributors working on task processing, queue mechanisms, failover behavior, and reliability improvements in Temporal’s History service.

---

**Sources:**  
- service/history/workflow/mutable_state_impl.go:128-200  
- service/history/workflow/task_generator.go:34-96  
- service/history/workflow/workflow_task_state_machine.go:40-44  
- service/history/queues/executable.go:44-53, 59-67, 73-78, 85-98, 123-164  
- service/history/queues/queue_base.go:55-87, 136-175, 179-192  
- service/history/transfer_queue_active_task_executor.go:53-76, 156-184  
- service/history/transfer_queue_standby_task_executor.go:50-128  
- service/history/timer_queue_active_task_executor.go:45-142  
- service/history/timer_queue_standby_task_executor.go:74-124, 126-203  
- service/history/visibility_queue_task_executor.go:73-350  
- service/history/outbound_queue_factory.go:119-184

---

# Page: Workflow Updates

# Workflow Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/softassert/softassert.go](common/softassert/softassert.go)
- [service/history/api/multioperation/api.go](service/history/api/multioperation/api.go)
- [service/history/api/pollupdate/api.go](service/history/api/pollupdate/api.go)
- [service/history/api/pollupdate/api_test.go](service/history/api/pollupdate/api_test.go)
- [service/history/api/updateworkflow/api.go](service/history/api/updateworkflow/api.go)
- [service/history/workflow/context.go](service/history/workflow/context.go)
- [service/history/workflow/context_test.go](service/history/workflow/context_test.go)
- [service/history/workflow/update/export_test.go](service/history/workflow/update/export_test.go)
- [service/history/workflow/update/registry.go](service/history/workflow/update/registry.go)
- [service/history/workflow/update/registry_test.go](service/history/workflow/update/registry_test.go)
- [service/history/workflow/update/state.go](service/history/workflow/update/state.go)
- [service/history/workflow/update/update.go](service/history/workflow/update/update.go)
- [service/history/workflow/update/update_test.go](service/history/workflow/update/update_test.go)
- [service/history/workflow/update/util.go](service/history/workflow/update/util.go)
- [tests/update_workflow_test.go](tests/update_workflow_test.go)

</details>



## Purpose and Scope

This page documents the workflow update subsystem within the History service. It covers the `Update` state machine, the `Registry` that manages in-flight updates per workflow execution, the API handlers for `UpdateWorkflowExecution` and `PollWorkflowExecutionUpdate`, speculative workflow task mechanics, and the Update-with-Start multi-operation API.

For workflow task processing (where update protocol messages from workers are handled), see [3.7](). For MutableState internals and history event writing, see [3.2](). For the History service handler that routes RPC calls into these subsystems, see [3.1]().

---

## Architecture Overview

The update subsystem spans several packages. The diagram below maps the key types and their relationships.

### Key Types and Package Locations

```mermaid
classDiagram
    direction LR
    class ContextImpl["workflow.ContextImpl"] {
        -updateRegistry Registry
        +UpdateRegistry(ctx) Registry
        +Clear()
    }
    class Registry["update.Registry"] {
        <<interface>>
        +FindOrCreate(ctx, id) Update
        +Find(ctx, id) Update
        +TryResurrect(ctx, msg) Update
        +Send(ctx, bool, eventID) Messages
        +RejectUnprocessed(ctx, effects) IDs
        +Abort(reason)
        +Clear()
        +SuggestContinueAsNew() bool
    }
    class registry["update.registry"] {
        -updates map~string~Update
        -store UpdateStore
        -completedCount int
        -failoverVersion int64
        -maxInFlightUpdateCount func
        -maxInFlightUpdateSize func
        -maxTotal func
    }
    class Update["update.Update"] {
        -id string
        -state state
        -request anypb.Any
        -acceptedEventID int64
        -accepted Future~Failure~
        -outcome Future~Outcome~
        +Admit(req, eventStore)
        +Send(bool, seqID) Message
        +WaitLifecycleStage(ctx, stage, timeout) Status
    }
    class UpdateStore["update.UpdateStore"] {
        <<interface>>
        +VisitUpdates(visitor)
        +GetUpdateOutcome(ctx, id) Outcome
        +IsWorkflowExecutionRunning() bool
        +GetCurrentVersion() int64
    }
    class Updater["updateworkflow.Updater"] {
        -shardCtx ShardContext
        -req UpdateWorkflowExecutionRequest
        -upd Update
        -scheduledEventID int64
        +Invoke(ctx) Response
        +ApplyRequest(ctx, reg, ms) UpdateWorkflowAction
        +OnSuccess(ctx) Response
    }
    class MutableState["historyi.MutableState"] {
        <<interface>>
    }

    ContextImpl "1" --> "0..1" Registry : "updateRegistry"
    Registry <|.. registry : "implements"
    registry "1" --> "*" Update : "updates map"
    UpdateStore <|.. MutableState : "implements"
    registry --> UpdateStore : "store"
    Updater --> Registry : "uses"
    Updater --> Update : "upd"
```

Sources: [service/history/workflow/update/registry.go:28-101](), [service/history/workflow/update/update.go:33-63](), [service/history/api/updateworkflow/api.go:37-57]()

---

## Update Lifecycle: End-to-End Request Flow

This sequence diagram illustrates the typical workflow update flow from client request through worker acknowledgment and completion.

```mermaid
sequenceDiagram
    participant Client
    participant FE as "WorkflowHandler\n(Frontend)"
    participant Hist as "history.Handler\n(History gRPC)"
    participant Updater as "updateworkflow.Updater"
    participant Reg as "update.registry"
    participant Upd as "update.Update"
    participant MS as "MutableStateImpl"
    participant Matching
    participant Worker

    Client->>FE: "UpdateWorkflowExecution"
    FE->>Hist: "UpdateWorkflowExecution (gRPC)"
    Hist->>Updater: "Invoke(ctx)"
    Updater->>Updater: "ApplyRequest (acquires WF lock)"
    Updater->>Reg: "FindOrCreate(ctx, updateID)"
    Reg-->>Updater: "*Update"
    Updater->>Upd: "Admit(request, eventStore)"
    Updater->>MS: "AddWorkflowTaskScheduledEvent(SPECULATIVE)"
    Updater-->>Hist: "UpdateWorkflowAction{Noop: true}"
    Hist->>Updater: "OnSuccess(ctx)"
    Updater->>Matching: "addWorkflowTaskToMatching (speculative WFT)"
    Updater->>Upd: "WaitLifecycleStage(ctx, waitStage, serverTimeout)"
    Matching->>Worker: "PollWorkflowTaskQueue → update message"
    Worker->>Hist: "RespondWorkflowTaskCompleted + protocol messages"
    Note over Upd: "Transition to Accepted/Completed"
    Upd-->>Updater: "outcome future resolves"
    Updater-->>Client: "UpdateWorkflowExecutionResponse"
```

This shows the speculative workflow task usage where the update is conveyed to the worker before scheduling a full workflow task in history.

Sources: [service/history/api/updateworkflow/api.go:74-102](), [service/history/api/updateworkflow/api.go:104-191](), [service/history/workflow/update/update.go:162-238](), [tests/update_workflow_test.go:109-130]()

---

## Update State Machine

Each `update.Update` instance follows a sequential state machine represented using bit flags. This design enables quick state membership verification via `state.Matches(stateSet)`.

### Update States and Descriptions

| State | Description | Ref |
|---|---|---|
| `stateCreated` | Initial state right after `New()`. No request admitted yet. | [update.go:72]() |
| `stateProvisionallyAdmitted` | `Admit()` called, awaiting persistence commit. | [state.go:14]() |
| `stateAdmitted` | Request admitted and ready to be sent to workflow task. | [update.go:88]() |
| `stateSent` | Update message sent to worker in a workflow task. | [state.go:16]() |
| `stateProvisionallyAccepted` | Acceptance message received, awaiting commit. | [state.go:17]() |
| `stateAccepted` | Worker acknowledged update; waiting for completion event. | [update.go:105]() |
| `stateProvisionallyCompleted` | Update completion message received, awaiting commit. | [state.go:19]() |
| `stateProvisionallyCompletedAfterAccepted` | Completion received for already accepted update. | [state.go:20]() |
| `stateCompleted` | Update outcome resolved; terminal state. | [update.go:126]() |
| `stateProvisionallyAborted` | Abort requested, awaiting commit. | [state.go:22]() |
| `stateAborted` | Update aborted (e.g. workflow closed); terminal. | [state.go:23]() |

### Update State Transitions Graph

```mermaid
flowchart TD
    INIT(["start"])
    CREATED["stateCreated"]
    PA["stateProvisionallyAdmitted"]
    ADMITTED["stateAdmitted"]
    SENT["stateSent"]
    PACC["stateProvisionallyAccepted"]
    ACCEPTED["stateAccepted"]
    PCOMP["stateProvisionallyCompleted"]
    COMPLETED["stateCompleted"]
    PAB["stateProvisionallyAborted"]
    ABORTED["stateAborted"]
    DONE(["terminal"])

    INIT -->|"New()"| CREATED
    CREATED -->|"Admit()"| PA
    PA -->|"OnAfterCommit"| ADMITTED
    PA -->|"OnAfterRollback"| CREATED
    ADMITTED -->|"Send()"| SENT
    SENT -->|"Acceptance msg"| PACC
    PACC -->|"OnAfterCommit"| ACCEPTED
    PACC -->|"OnAfterRollback"| SENT
    ACCEPTED -->|"Response msg"| PCOMP
    PCOMP -->|"OnAfterCommit"| COMPLETED
    PCOMP -->|"OnAfterRollback"| ACCEPTED
    CREATED -->|"abort()"| PAB
    ADMITTED -->|"abort()"| PAB
    SENT -->|"Rejection msg or abort()"| PAB
    PAB -->|"OnAfterCommit"| ABORTED
    COMPLETED --> DONE
    ABORTED --> DONE
```

Sources: [service/history/workflow/update/update.go:69-136](), [service/history/workflow/update/state.go:12-25](), [service/history/workflow/update/update_test.go:87-212]()

---

## The Update Registry

`Registry` is an interface in `service/history/workflow/update/registry.go` that manages the set of admitted and accepted updates for a single workflow execution. It is stored within the workflow context (`workflow.ContextImpl`) and cleared on shard eviction or workflow completion.

### Registry Initialization from MutableState

Upon shard reload or workflow context creation, the registry is populated from persisted update information extracted from `MutableState`.

```mermaid
flowchart TD
    NR["update.NewRegistry(store)"]
    VU["store.VisitUpdates(visitor)"]
    ADM["newAdmitted(id, nil, opts)\nstateAdmitted"]
    ACC["newAccepted(id, eventID, opts)\nstateAccepted"]
    CC["completedCount++"]
    MAP["registry.updates[id] = *Update"]

    NR --> VU
    VU -->|"UpdateInfo.Admission != nil"| ADM
    VU -->|"UpdateInfo.Acceptance != nil"| ACC
    VU -->|"UpdateInfo.Completion != nil"| CC
    ADM --> MAP
    ACC --> MAP
```

The registry stores admitted and accepted updates; completed and rejected updates are tracked via a count but not stored in the map for memory efficiency.

Sources: [service/history/workflow/update/registry.go:168-200](), [service/history/workflow/update/registry_test.go:32-59]()

### Resurrecting Updates on Registry Reset (`TryResurrect`)

If the registry is cleared during a workflow task processing, but the worker sends an acceptance or rejection referencing that update, the registry recreates it in the admitted state from the acceptance/rejection protocol message content to re-establish tracking.

This mechanism ensures correct workflow update state continuity despite registry resets.

Sources: [service/history/workflow/update/registry.go:39-44]()

---

## The Updater API Handler

The `updateworkflow.Updater` type provides the main implementation for the History service RPC `UpdateWorkflowExecution`. It manages state acquisition, concurrency control, admission, message dispatch, and response handling.

### `ApplyRequest` Method Flow

1. **Validation**:
   - Verifies consistency of first execution run ID if present.
   - Checks if the workflow is currently running.
   - Rejects updates if workflow is paused or attempting to close.
   - Limits updates to prevent submission when workflow task attempts have repeatedly failed (attempt >= 3).
   
2. **Find or Create Update**:
   - Uses `updateReg.FindOrCreate(ctx, updateID)` on the update registry to locate or instantiate the `Update`.
   
3. **Admit the Update**:
   - Calls `upd.Admit(request, workflow.WithEffects(effect.Immediate(ctx), ms))` to admit the update.
   
4. **Attach Callbacks**:
   - Uses `upd.AttachCallbacks` if the update is already known to the registry to avoid rewriting duplicate updates.
   
5. **Schedule Speculative Workflow Task**:
   - If no pending workflow task exists, adds a speculative workflow task event via `ms.AddWorkflowTaskScheduledEvent(false, WORKFLOW_TASK_TYPE_SPECULATIVE)`.
   
6. **Decide Response**:
   - Returns `Noop` if update already existed or pending task exists, else an action to create a new Workflow Task is returned.

```mermaid
flowchart TD
    Start["Invoke UpdateWorkflowExecution"]
    Validate["Validate Update Request & Workflow State"]
    FindCreate["FindOrCreate Update in Registry"]
    Admit["Admit Update (call Update.Admit)"]
    AttachCB["Attach Callbacks if duplicate"]
    HasPendingWT["Check MutableState for pending WorkflowTask"]
    SpeculativeWT["Schedule Speculative Workflow Task if none"]
    Response["Return UpdateWorkflowAction"]

    Start --> Validate --> FindCreate --> Admit --> AttachCB --> HasPendingWT
    HasPendingWT -->|true| Response
    HasPendingWT -->|false| SpeculativeWT --> Response
```

Sources: [service/history/api/updateworkflow/api.go:34-35](), [service/history/api/updateworkflow/api.go:104-191]()

---

## Speculative Workflow Tasks

The subsystem uses **speculative workflow tasks** to efficiently deliver update messages to the worker without immediately writing workflow task scheduled and started events to the history.

- Such tasks allow rapid delivery of updates as messages.
- Events are only committed to history after a successful workflow task completion.
- If the speculative task fails or times out, no new history events are generated, so no partial state is committed.
- Metrics track whether speculative workflow task processing commits or rollbacks (see `speculativeWorkflowTaskOutcomes` in tests).

This optimizes update latency and reduces history event churn for frequent updates.

Sources: [service/history/api/updateworkflow/api.go:190-195](), [tests/update_workflow_test.go:38-47]()

---

## Worker Protocol Messages

Updates are conveyed to workers embedded as `protocolpb.Message` protobuf messages inside the workflow task payloads returned by the Matching service.

- The `Registry.Send` method enumerates all updates in admitted or sent states that require messaging.
- Messages are attached to the workflow task started event metadata for the worker's processing.
- Upon worker response, acceptance or completion messages from the worker cause update state transitions.

Sources: [service/history/workflow/update/registry.go:52-55]()

---

## Polling and Waiting for Update Outcomes

### `Update.WaitLifecycleStage`

This method blocks the caller until the update reaches a specified lifecycle stage (e.g., Completion), or a timeout occurs.

- Uses two futures:
  - `accepted` future resolves on acceptance or rejection.
  - `outcome` future resolves on completed outcome (success/failure).
- If soft timeout fires, returns the latest known stage and no outcome.
- Used by Polling API handlers to wait for worker results.

```mermaid
sequenceDiagram
    participant Caller
    participant Update

    Caller->>Update: WaitLifecycleStage(ctx, waitStage, softTimeout)
    alt Update completion achieved before timeout
        Update-->>Caller: Outcome
    else Timeout fired first
        Update-->>Caller: Stage (no outcome)
    end
```

Sources: [service/history/workflow/update/update.go:162-238]()

### `PollWorkflowExecutionUpdate` API

Manages client polling for update completion without busy waiting.

- Gets the update from registry.
- Calls `WaitLifecycleStage` with server-imposed timeout (`LongPollExpirationInterval`).
- Returns outcome immediately if update already completed.
- Handles client context deadline and server timeout.

Sources: [service/history/api/pollupdate/api_test.go:122-190]()

---

## Update-with-Start (Multi-Operation API)

Atomic operation to start a new workflow and send a workflow update in a single History service RPC is supported via `multioperation.Invoke`.

- Takes an array of exactly two operations: `StartWorkflowExecution` and `UpdateWorkflowExecution`.
- When the workflow exists:
  - If the update is already complete, returns the cached outcome.
  - Otherwise, attaches the update to the running workflow.
- When the workflow does not exist:
  - Starts new workflow.
  - Admits the update atomically before commit.
- Retries may occur in case the workflow is closed during update admission.

```mermaid
flowchart TD
    StartOp["Invoke ExecuteMultiOperation"]
    CheckWorkflow["Check if workflow exists"]
    Exists["Workflow running"]
    NotExists["Workflow not found"]
    CompleteUpdate["Update already complete"]
    AdmitUpdate["Admit update to existing workflow"]
    StartWorkflow["Start workflow and admit update"]
    ReturnOutcome["Return outcome"]
    ReturnError["Return error"]

    StartOp --> CheckWorkflow
    CheckWorkflow --> Exists --> CompleteUpdate --> ReturnOutcome
    Exists --> AdmitUpdate --> ReturnOutcome
    CheckWorkflow --> NotExists --> StartWorkflow --> ReturnOutcome
    ReturnError --> ReturnOutcome
```

Sources: [service/history/api/multioperation/api.go:56-167](), [service/history/api/multioperation/api.go:183-236]()

---

## Limits and Resource Management

To control resource usage and prevent unbounded growth of in-flight updates, the registry enforces limits, typically via dynamic configuration:

- **Maximum in-flight updates count:** Limits concurrent incomplete updates. [registry.go:97]()
- **Maximum in-flight updates total payload size:** Limits combined message size of updates. [registry.go:98]()
- **Maximum total updates per workflow:** Caps total cumulative updates, including completed. [registry.go:96]()

The registry exposes `SuggestContinueAsNew()` which returns `true` if the number of updates approaches a configured threshold of the max total updates limit. This lets the system initiate workflow continuation proactively to limit growth.

Sources: [service/history/workflow/update/registry.go:108-140](), [service/history/workflow/update/registry.go:177-184]()

---

# Summary

Workflow updates in Temporal provide an advanced mechanism for state mutation through external update requests that are processed via a well-defined state machine and managed within a registry per workflow execution. Updates are delivered efficiently via speculative workflow tasks carrying protocol messages to workers. The system handles concurrency, persistence, and eventual consistency with futures and message acknowledgments. The Update-with-Start API offers atomic operations combining workflow starts with updates. Strict limits and reclamation suggestions prevent resource exhaustion.

This design achieves high throughput, low latency, and strong correctness guarantees for external mutable interactions with long-running durable workflow executions.

---

# File References (for all cited code details)

- `service/history/workflow/update/registry.go:28-101`  
- `service/history/workflow/update/update.go:33-63`  
- `service/history/api/updateworkflow/api.go:37-57`  
- `service/history/api/updateworkflow/api.go:74-102`  
- `service/history/api/updateworkflow/api.go:104-191`  
- `service/history/workflow/update/state.go:12-25`  
- `service/history/workflow/update/update_test.go:87-212`  
- `tests/update_workflow_test.go:38-47`  
- `tests/update_workflow_test.go:188-191`  
- `service/history/workflow/update/registry_test.go:32-59`  
- `service/history/api/pollupdate/api_test.go:122-190`  
- `service/history/api/multioperation/api.go:56-167`  
- `service/history/api/multioperation/api.go:183-236`

---

# Page: Replication System

# Replication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/backoff/jitter.go](common/backoff/jitter.go)
- [common/backoff/jitter_test.go](common/backoff/jitter_test.go)
- [common/wideevents/context.go](common/wideevents/context.go)
- [common/wideevents/replication_events.go](common/wideevents/replication_events.go)
- [common/wideevents/replication_events_test.go](common/wideevents/replication_events_test.go)
- [service/history/api/deleteworkflow/api.go](service/history/api/deleteworkflow/api.go)
- [service/history/api/reapplyevents/api.go](service/history/api/reapplyevents/api.go)
- [service/history/api/resetworkflow/api.go](service/history/api/resetworkflow/api.go)
- [service/history/api/terminateworkflow/api.go](service/history/api/terminateworkflow/api.go)
- [service/history/ndc/history_replicator.go](service/history/ndc/history_replicator.go)
- [service/history/ndc/transaction_manager.go](service/history/ndc/transaction_manager.go)
- [service/history/ndc/transaction_manager_existing_workflow.go](service/history/ndc/transaction_manager_existing_workflow.go)
- [service/history/ndc/transaction_manager_existing_workflow_test.go](service/history/ndc/transaction_manager_existing_workflow_test.go)
- [service/history/ndc/transaction_manager_new_workflow.go](service/history/ndc/transaction_manager_new_workflow.go)
- [service/history/ndc/transaction_manager_new_workflow_test.go](service/history/ndc/transaction_manager_new_workflow_test.go)
- [service/history/ndc/transaction_manager_test.go](service/history/ndc/transaction_manager_test.go)
- [service/history/ndc/workflow.go](service/history/ndc/workflow.go)
- [service/history/ndc/workflow_mock.go](service/history/ndc/workflow_mock.go)
- [service/history/ndc/workflow_resetter_mock.go](service/history/ndc/workflow_resetter_mock.go)
- [service/history/ndc/workflow_state_replicator.go](service/history/ndc/workflow_state_replicator.go)
- [service/history/ndc/workflow_state_replicator_test.go](service/history/ndc/workflow_state_replicator_test.go)
- [service/history/ndc/workflow_test.go](service/history/ndc/workflow_test.go)
- [service/history/replication/bi_direction_stream.go](service/history/replication/bi_direction_stream.go)
- [service/history/replication/bi_direction_stream_test.go](service/history/replication/bi_direction_stream_test.go)
- [service/history/replication/executable_activity_state_task.go](service/history/replication/executable_activity_state_task.go)
- [service/history/replication/executable_activity_state_task_test.go](service/history/replication/executable_activity_state_task_test.go)
- [service/history/replication/executable_delete_execution_task.go](service/history/replication/executable_delete_execution_task.go)
- [service/history/replication/executable_delete_execution_task_test.go](service/history/replication/executable_delete_execution_task_test.go)
- [service/history/replication/executable_history_task.go](service/history/replication/executable_history_task.go)
- [service/history/replication/executable_history_task_test.go](service/history/replication/executable_history_task_test.go)
- [service/history/replication/executable_noop_task.go](service/history/replication/executable_noop_task.go)
- [service/history/replication/executable_noop_task_test.go](service/history/replication/executable_noop_task_test.go)
- [service/history/replication/executable_sync_versioned_transition_task.go](service/history/replication/executable_sync_versioned_transition_task.go)
- [service/history/replication/executable_task.go](service/history/replication/executable_task.go)
- [service/history/replication/executable_task_mock.go](service/history/replication/executable_task_mock.go)
- [service/history/replication/executable_task_test.go](service/history/replication/executable_task_test.go)
- [service/history/replication/executable_task_tool_box.go](service/history/replication/executable_task_tool_box.go)
- [service/history/replication/executable_unknown_task.go](service/history/replication/executable_unknown_task.go)
- [service/history/replication/executable_unknown_task_test.go](service/history/replication/executable_unknown_task_test.go)
- [service/history/replication/executable_verify_versioned_transition_task.go](service/history/replication/executable_verify_versioned_transition_task.go)
- [service/history/replication/executable_verify_versioned_transition_task_test.go](service/history/replication/executable_verify_versioned_transition_task_test.go)
- [service/history/replication/executable_workflow_state_task.go](service/history/replication/executable_workflow_state_task.go)
- [service/history/replication/executable_workflow_state_task_test.go](service/history/replication/executable_workflow_state_task_test.go)
- [service/history/replication/fx.go](service/history/replication/fx.go)
- [service/history/replication/namespace_throttler.go](service/history/replication/namespace_throttler.go)
- [service/history/replication/replication_events.go](service/history/replication/replication_events.go)
- [service/history/replication/stream.go](service/history/replication/stream.go)
- [service/history/replication/stream_receiver.go](service/history/replication/stream_receiver.go)
- [service/history/replication/stream_receiver_monitor.go](service/history/replication/stream_receiver_monitor.go)
- [service/history/replication/stream_receiver_monitor_test.go](service/history/replication/stream_receiver_monitor_test.go)
- [service/history/replication/stream_receiver_test.go](service/history/replication/stream_receiver_test.go)
- [service/history/replication/stream_sender.go](service/history/replication/stream_sender.go)
- [service/history/replication/stream_sender_test.go](service/history/replication/stream_sender_test.go)
- [service/history/replication/stream_test.go](service/history/replication/stream_test.go)

</details>



The Replication System (also called Multi-Region Replication or NDC - Next Generation Dual Consistency) is the backbone of Temporal’s global availability features. It enables workflow state and history synchronization across clusters in different geographic regions. This replication framework supports active-passive failover, global namespaces, and conflict resolution for workflows.

This page explains the key components involved in replication under the NDC design, including the **HistoryReplicator**, **WorkflowStateReplicator**, **WorkflowResetter**, **EventsReapplier**, **TransactionManager**, and the streaming subsystem responsible for transporting replication data between clusters.

---

## Overview and Core Concepts

Replication operates at the granularity of **shards**, with each shard in an active cluster streaming replication tasks to its peer shards in remote standby clusters. Replication proceeds through three main phases:

- **Task Generation:** The active cluster History service generates replication tasks representing new workflow events or mutable state changes and persists them.
- **Streaming:** Tasks are fetched and streamed over a long-lived gRPC bidirectional stream from source (active) to target (standby).
- **Task Application:** The standby cluster executes these replication tasks, applying state updates and events to the local workflow MutableState.

---

## Replication Architecture and Data Flow

```mermaid
graph TD
  subgraph "ActiveCluster (Source)"
    HE[HistoryEngineImpl] --> |"Create ReplicationTask"| EM[ExecutionManager]
    AM[AckManagerImpl] --> |"Poll Tasks"| EM
    SS[StreamSenderImpl] --> |"Fetch & Convert Tasks"| AM
  end

  subgraph "Transport - gRPC"
    SS --> |"StreamWorkflowReplicationMessages"| SR[StreamReceiverImpl]
  end

  subgraph "StandbyCluster (Target)"
    SR --> |"Track Tasks"| ETT[ExecutableTaskTracker]
    ETT --> |"Schedule"| SQ[SequentialScheduler]
    SQ --> |"Execute Task"| TE[TaskExecutor]
    TE --> |"Conflict Resolution"| WR[WorkflowResetter]
    TE --> |"Apply History Events"| HR[HistoryReplicatorImpl]
    TE --> |"Apply State"| WSR[WorkflowStateReplicatorImpl]
  end
```

- The **HistoryEngine** on the active cluster generates replication tasks capturing workflow history events or state mutations.
- These tasks are persisted in the **ExecutionManager** as the source of truth.
- The **AckManager** reads tasks and maintains acknowledgment levels per remote cluster.
- The **StreamSender** consumes tasks from AckManager, converts them to replication wire format, and streams them out.
- On the standby (target) cluster, the **StreamReceiver** receives replication messages, reconstructs `ExecutableTask` objects, and enqueues them in the **ExecutableTaskTracker**.
- The **SequentialScheduler** executes tasks serially for each workflow.
- The **TaskExecutor** orchestrates applying the tasks via:
  - **HistoryReplicator**: Applies raw events to MutableState.
  - **WorkflowStateReplicator**: Syncs complex workflow state snapshots (for CHASM/HSM workflows).
  - **WorkflowResetter**: Performs conflict resolution by resetting workflows when necessary.
- The **TransactionManager** provides atomicity and correctness guarantees during workflow state updates from replication tasks.

Sources:  
[service/history/replication/stream_sender.go:51-70](), [service/history/replication/stream_receiver.go:41-67](), [service/history/replication/ack_manager.go:20-60](), [service/history/replication/executable_task.go:55-107]()

---

## Key Components

### 1. ExecutableTask Interface and Implementation

`ExecutableTask` defines the lifecycle and operations for a replication task on the standby cluster:

```go
type ExecutableTask interface {
    TaskID() int64
    TaskCreationTime() time.Time
    SourceClusterName() string
    SourceShardKey() ClusterShardKey
    Ack()
    Nack(err error)
    Abort()
    Cancel()
    Reschedule()
    IsRetryableError(err error) bool
    RetryPolicy() backoff.RetryPolicy
    State() ctasks.State
    TerminalState() bool
    Attempt() int
    Resend(ctx context.Context, remoteCluster string, retryErr *serviceerrors.RetryReplication, remainingAttempt int) (bool, error)
    DeleteWorkflow(ctx context.Context, workflowKey definition.WorkflowKey) error
    GetNamespaceInfo(ctx context.Context, namespaceID string, businessID string) (string, bool, error)
    SyncState(ctx context.Context, syncStateErr *serviceerrors.SyncState, remainingAttempt int) (bool, error)
    ReplicationTask() *replicationspb.ReplicationTask
    MarkPoisonPill() error
    MarkTaskDuplicated()
    MarkExecutionStart()
    GetPriority() enumsspb.TaskPriority
    NamespaceName() string
}
```

`ExecutableTaskImpl` stores key immutable and mutable fields: task IDs, creation times, source cluster/shard keys, the wrapped replication task proto, internal retry attempts, and current task state (Pending, Acked, Nacked, Aborted).

- `Ack()`, `Nack(error)`, `Abort()`, `Cancel()` update task state atomically, track metrics, and log telemetry.
- On `Nack()`, error information is logged and metrics are recorded.
- `Resend()` coordinates requesting missing history events from the source cluster upon transient retryable errors (e.g., missing mutable state).
- `SyncState()` handles errors indicating local workflow state is out of sync, enabling the workflow to be resent from source.
- `DeleteWorkflow()` can trigger deletion of workflows at the persistence layer if appropriate.
- `MarkPoisonPill()` flags the task as corrupted or unprocessable (dead-lettering).
- `MarkTaskDuplicated()` tracks duplicate replication tasks.

These lifecycle methods ensure idempotent task execution with retry and error handling semantics critical for replication.

Sources:  
[service/history/replication/executable_task.go:56-107]()

---

### 2. Task Conversion and Serialization

The `SourceTaskConverter` converts low-level persistence tasks into replication wire format (`replicationspb.ReplicationTask`). It supports specific task types like history replication, activity state replication, metadata sync, etc.

The `TaskSerializer` interface abstracts protobuf marshaling/unmarshaling of replication task info for persistence or network transport.

This conversion and serialization layer ensures a clean separation between storage-level tasks and the replication protocol.

Sources:  
[service/history/replication/fx.go:36-42](), [service/history/replication/raw_task_converter.go:35-65]()

---

### 3. Stream Sender (`StreamSenderImpl`)

The stream sender runs on the active cluster and streams replication tasks to a corresponding remote cluster and shard.

- It holds a gRPC stream server (`HistoryService_StreamWorkflowReplicationMessagesServer`) to the remote cluster.
- Fetches replication tasks from the AckManager based on remote cluster shard state.
- Converts tasks via `SourceTaskConverter`.
- Supports tiered task processing stacks for high-priority live traffic and low-priority backlog or force replication.
- Manages flow control and rate limiting to avoid overwhelming the standby.
- Runs concurrent sender loops per priority (high/low).
- Implements a `recvEventLoop` to receive acknowledgments and sync state from the standby side.

**Concurreny and lifecycle:**

```mermaid
flowchart TD
    Start[Start StreamSender]
    Init[Init internal state & metrics]
    Parallel[Start sender event loops (high/low priority)]
    RecvLoop[Start recvEventLoop for receiving ACKs & sync]
    LivenessCheck[Start livenessMonitor goroutine]
    Running[StreamSender running]
    End[Stop and cleanup]

    Start --> Init --> Parallel --> RecvLoop --> LivenessCheck --> Running
    Running --> End
```

Sources:  
[service/history/replication/stream_sender.go:51-176](), [service/history/replication/stream_sender.go:182-200]()

---

### 4. Stream Receiver (`StreamReceiverImpl`)

The stream receiver runs on the standby (target) cluster and processes incoming replication data.

- Receives replication messages via gRPC stream.
- Converts received messages into `ExecutableTask` instances using `ExecutableTaskConverter`.
- Tracks and schedules tasks using `ExecutableTaskTracker`.
- Supports isolating tasks per isolated namespace lanes for higher concurrency.
- Maintains flow control signals back to sender.
- Runs concurrent send and receive event loops.
- Performs health/liveness checks.

Source to target replication streams form durable, bidirectional long-lived connections, with flow control preventing backlog overflow.

Sources:  
[service/history/replication/stream_receiver.go:40-137](), [service/history/replication/stream_receiver.go:160-190]()

---

### 5. History Replicator (`HistoryReplicatorImpl`)

The `HistoryReplicator` applies raw workflow history events (from replication tasks) to the standby cluster's MutableState in an orderly manner.

- Provides `ApplyEvents(ctx, ReplicateEventsV2Request)` and `ReplicateHistoryEvents` to apply batches of history events.
- Uses `TransactionManager` to coordinate atomic workflow state updates with history persistence.
- Supports backfilling of events for missing workflow segments.
- Handles conflict resolution by invoking the `WorkflowResetter` when inconsistent history or branch divergence is detected.
- Tracks metrics and logs replication application lifecycle events.

Workflow event batches replicated here have the same version and belong to the same version history.

Sources:  
[service/history/ndc/history_replicator.go:123-210]()

---

### 6. Workflow State Replicator (`WorkflowStateReplicatorImpl`)

The `WorkflowStateReplicator` synchronizes full snapshots of workflow mutable state, especially for CHASM-based workflows using stateful hierarchical components.

- Supports the new state-based replication stack.
- Uses the shard's workflow cache to retrieve workflow execution contexts.
- Checks version history consistency to avoid stale mutations being applied.
- Wraps updates in transactional units using `TransactionManager`.
- Emits telemetry on replication application success and failure.
- Can replicate versioned transitions (state changes) efficiently.

This replicator essentially syncs complex workflow state objects beyond pure history events, enabling finer control and conflict resolution.

```mermaid
sequenceDiagram
    participant Replicator as WorkflowStateReplicatorImpl
    participant Cache as wcache.Cache
    participant WorkflowContext as WorkflowContext
    participant MutableState as MutableState
    participant TransactionMgr as TransactionManager

    Replicator->>Cache: GetOrCreateWorkflowExecution(namespaceID, workflowID)
    Cache-->>Replicator: WorkflowContext, release function
    Replicator->>WorkflowContext: LoadMutableState()
    opt MutableState exists and versions match
        Replicator->>TransactionMgr: ReplicateSnapshot(ctx, mutableStateSnapshot)
        TransactionMgr->>MutableState: Apply snapshot and transition
        TransactionMgr->>MutableState: CloseTransactionAsSnapshot
    else Versions mismatch
        Replicator-->>Replicator: Return retry error for resend
    end
```

Sources:  
[service/history/ndc/workflow_state_replicator.go:57-114](), [service/history/ndc/workflow_state_replicator.go:116-179]()

---

### 7. Workflow Resetter

The `WorkflowResetter` is responsible for safely handling non-deterministic splits and conflict resolution scenarios on standby clusters, such as:

- Resetting workflows to prior event IDs as part of conflict resolution.
- Creating new workflow runs based on reset points.
- Reapplying history events on the new workflow run to reconcile state.

It ensures that the mutable state reflects a consistent view of the workflow after applying corrections or failover events.

Key logic includes invoking the `StateRebuilder` and `EventsReapplier` subsystems.

Sources:  
[service/history/ndc/workflow_resetter.go:89-123](), [service/history/api/reapplyevents/api.go:70-110]()

---

### 8. Transaction Manager (`TransactionManager`)

The `TransactionManager` orchestrates the atomic update of workflows during replication updates, encapsulating transactional semantics for the different replication scenarios:

- New workflow creation (CreateAsCurrent, CreateAsZombie)
- Workflow update (UpdateAsCurrent, UpdateAsZombie)
- Conflict resolution
- Backfill events without changing current workflow

It separates concerns of creating, updating, suppressing, and conflict resolving workflows into specific transaction policies to guarantee correctness with persisting mutable states and history events.

```mermaid
flowchart LR
    subgraph TransactionManager
        direction TB
        createMgr[transactionMgrForNewWorkflow]
        updateMgr[transactionMgrForExistingWorkflow]
    end
    Request[Replication Task]
    Request --> TransactionManager
    TransactionManager --> createMgr
    TransactionManager --> updateMgr
```

Sources:  
[service/history/ndc/transaction_manager.go:1-185]()

---

## Flow Control and Task Scheduling

Replication uses layered flow control to prevent overload between source and target clusters.

- **SenderFlowController** limits the in-flight messages streamed by the source based on configured thresholds.
- **ReceiverFlowController** uses metrics from `ExecutableTaskTracker` to signal slow submission or backlog.
- Task execution uses a `SequentialScheduler` queuing tasks by workflow.
- The scheduler ensures correct order and avoids concurrency conflicts in state mutation.
- Priority tiers (high and low) are supported to isolate live vs backlog replication.

Sources:  
[service/history/replication/stream_sender.go:53-114](), [service/history/replication/stream_receiver.go:115-130]()

---

# Summary

The Replication System in Temporal's History service is a multi-component, layered system enabling highly available, cross-datacenter workflow execution state synchronization. Through the cooperation of:

- **ExecutableTask** lifecycle management,
- **StreamSender** and **StreamReceiver** for transport,
- **HistoryReplicator** and **WorkflowStateReplicator** for applying state and history,
- **WorkflowResetter** for conflict resolution,
- **TransactionManager** for guaranteeing atomic consistency,

the system ensures that workflows remain consistent and available across clusters with robust conflict resolution and error recovery mechanisms.

---

# References to Code

- `ExecutableTask` interface and implementation: [service/history/replication/executable_task.go:55-107]()
- `WorkflowStateReplicatorImpl`: [service/history/ndc/workflow_state_replicator.go:56-114]()
- `HistoryReplicatorImpl`: [service/history/ndc/history_replicator.go:123-210]()
- `TransactionManager`: [service/history/ndc/transaction_manager.go:1-185]()
- `StreamSenderImpl`: [service/history/replication/stream_sender.go:51-176]()
- `StreamReceiverImpl`: [service/history/replication/stream_receiver.go:40-137]()
- `WorkflowResetter`: [service/history/ndc/workflow_resetter.go:80-125]()
- Replication module provider (`fx`): [service/history/replication/fx.go:1-200]()

---

# Additional Diagrams

### Replication Tasks and Component Mapping

```mermaid
graph TD
    ET[ExecutableTask] --> |"Dispatched to" | TE[TaskExecutor]
    TE --> |"Uses"| HR[HistoryReplicatorImpl]
    TE --> |"Uses"| WSR[WorkflowStateReplicatorImpl]
    TE --> |"Uses"| WR[WorkflowResetter]
    TE --> |"Uses"| TM[TransactionManager]

    SS[StreamSenderImpl] --> |"Stream Tasks"| SR[StreamReceiverImpl]
    SR --> |"Creates"| ET
```

### ExecutableTask States and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending: New task created
    Pending --> Acked: Ack() called
    Pending --> Nacked: Nack(err) called
    Pending --> Aborted: Abort() called
    Pending --> Cancelled: Cancel() called

    Acked --> [*]
    Nacked --> Pending: Reschedule()
    Aborted --> [*]
    Cancelled --> [*]

    note right of Nacked: On Nack, trigger Resend if retryable
```

---

This concludes the detailed documentation of Temporal's Replication System components for next generation dual consistency replication.

---

# Page: Workflow Task Processing

# Workflow Task Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/history/api/getworkflowexecutionhistory/api.go](service/history/api/getworkflowexecutionhistory/api.go)
- [service/history/api/getworkflowexecutionhistoryreverse/api.go](service/history/api/getworkflowexecutionhistoryreverse/api.go)
- [service/history/api/recordactivitytaskheartbeat/api.go](service/history/api/recordactivitytaskheartbeat/api.go)
- [service/history/api/recordactivitytaskstarted/api.go](service/history/api/recordactivitytaskstarted/api.go)
- [service/history/api/recordworkflowtaskstarted/api.go](service/history/api/recordworkflowtaskstarted/api.go)
- [service/history/api/respondactivitytaskcanceled/api.go](service/history/api/respondactivitytaskcanceled/api.go)
- [service/history/api/respondactivitytaskcompleted/api.go](service/history/api/respondactivitytaskcompleted/api.go)
- [service/history/api/respondactivitytaskfailed/api.go](service/history/api/respondactivitytaskfailed/api.go)
- [service/history/api/respondactivitytaskfailed/api_test.go](service/history/api/respondactivitytaskfailed/api_test.go)
- [service/history/api/respondworkflowtaskcompleted/api.go](service/history/api/respondworkflowtaskcompleted/api.go)
- [service/history/api/respondworkflowtaskcompleted/api_test.go](service/history/api/respondworkflowtaskcompleted/api_test.go)
- [service/history/api/respondworkflowtaskcompleted/workflow_task_completed_handler.go](service/history/api/respondworkflowtaskcompleted/workflow_task_completed_handler.go)
- [service/history/api/respondworkflowtaskcompleted/workflow_task_completed_handler_test.go](service/history/api/respondworkflowtaskcompleted/workflow_task_completed_handler_test.go)
- [service/history/api/signalworkflow/api_test.go](service/history/api/signalworkflow/api_test.go)
- [service/history/api/token.go](service/history/api/token.go)
- [service/history/api/token_test.go](service/history/api/token_test.go)
- [service/history/api/updateworkflowoptions/api.go](service/history/api/updateworkflowoptions/api.go)
- [service/history/api/updateworkflowoptions/api_test.go](service/history/api/updateworkflowoptions/api_test.go)
- [service/history/history_engine_test.go](service/history/history_engine_test.go)
- [service/history/historybuilder/event_factory.go](service/history/historybuilder/event_factory.go)
- [service/history/historybuilder/event_store.go](service/history/historybuilder/event_store.go)
- [service/history/historybuilder/history_builder.go](service/history/historybuilder/history_builder.go)
- [service/history/historybuilder/history_builder_categorization_test.go](service/history/historybuilder/history_builder_categorization_test.go)
- [service/history/historybuilder/history_builder_test.go](service/history/historybuilder/history_builder_test.go)
- [service/history/ndc/events_reapplier.go](service/history/ndc/events_reapplier.go)
- [service/history/ndc/events_reapplier_test.go](service/history/ndc/events_reapplier_test.go)
- [service/history/ndc/workflow_resetter.go](service/history/ndc/workflow_resetter.go)
- [service/history/ndc/workflow_resetter_test.go](service/history/ndc/workflow_resetter_test.go)

</details>



This page details the processing of Workflow Tasks (WFT) within the **History Service** of Temporal server. The scope covers the key handlers — `workflowTaskHandlerCallbacks` and `workflowTaskHandler` — focusing on command validation, search attributes validation, and how resulting events and tasks are produced and processed.

This page is a *leaf node* in the wiki, meant to provide comprehensive technical detail on workflow task lifecycle management in code, from handling the lifecycle events themselves to validating commands and search attributes in detail.

---

## Purpose and Scope

Workflow Task Processing is the mechanism by which the History service manages the lifecycle of workflow tasks — namely, when a workflow task is started, when the SDK worker completes it by sending back commands, and how these commands are validated and applied to the mutable state of the workflow.

The processing chain ensures:

- Proper command validation, including search attribute validation.
- Incorporation of accepted commands into new history events.
- Correct scheduling of subsequent workflow tasks or timers.
- Generation of follow-up transfer, timer, and visibility tasks for execution.
- Defensive handling of task failures due to validation errors.

This page introduces the principal handlers and callbacks involved, reviews command and attribute validation logic, details effect handling, and illustrates the control flow and key code components.

By understanding this page, a developer or contributor gains a thorough understanding of how Temporal processes workflow tasks internally to advance workflow execution state consistently and durably.

---

## Workflow Task Lifecycle Overview

Workflow tasks go through a multi-step lifecycle involving the Matching and History services, mutable state updates, and worker responses.

```mermaid
sequenceDiagram
    participant Matching as "Matching Service"
    participant HistoryHandler as "history.Handler"
    participant RecordWFTStarted as "recordworkflowtaskstarted.Invoke"
    participant MutableState as "MutableStateImpl"
    participant Worker as "Temporal Worker (SDK)"
    participant RespondWFTCompleted as "WorkflowTaskCompletedHandler.Invoke"
    participant CmdHandler as "workflowTaskCompletedHandler"

    Matching->>HistoryHandler: RecordWorkflowTaskStarted RPC
    HistoryHandler->>RecordWFTStarted: Invoke(req)
    RecordWFTStarted->>MutableState: AddWorkflowTaskStartedEvent()
    RecordWFTStarted-->>Matching: Return history + token
    Matching-->>Worker: PollWorkflowTaskQueueResponse

    Worker-->>HistoryHandler: RespondWorkflowTaskCompleted RPC
    HistoryHandler->>RespondWFTCompleted: Invoke(req)
    RespondWFTCompleted->>MutableState: AddWorkflowTaskCompletedEvent()
    RespondWFTCompleted->>CmdHandler: handleCommands(commands, messages)
    CmdHandler->>MutableState: Add events per command
    RespondWFTCompleted->>MutableState: AddWorkflowTaskScheduledEvent (new WFT)
    RespondWFTCompleted->>MutableState: UpdateWorkflowExecutionAsActive()
```

- The **Matching** service signals to the History service when a workflow task is started (`RecordWorkflowTaskStarted` RPC).
- **recordworkflowtaskstarted.Invoke** validates and records the started WFT event on the mutable state.
- The WFT is returned to a worker as a poll response.
- The worker executes the workflow logic and responds with `RespondWorkflowTaskCompleted`.
- **WorkflowTaskCompletedHandler.Invoke** manages the completion lifecycle: validating and applying worker commands, generating updated events, scheduling the next workflow tasks, and updating execution state.
- The inner handler (`workflowTaskCompletedHandler`) applies command validations and state transitions.

Sources: [service/history/api/recordworkflowtaskstarted/api.go:35-82](), [service/history/api/respondworkflowtaskcompleted/api.go:111-165]()

---

## Recording Workflow Task Started

The entry point to mark a workflow task as started is the function `Invoke` in the package `recordworkflowtaskstarted` [service/history/api/recordworkflowtaskstarted/api.go:35-82]().

Key points:

- Retrieves the workflow mutable state and verifies that the WFT exists and is valid.
- Enforces idempotency: if the WFT was previously started with the same request ID, it returns the same result.
- Clears sticky task queue when the poller’s task queue differs from the current sticky queue, for correctness in task routing.
- Handles speculative workflow tasks by not immediately persisting but managing in-memory states.

This step transitions the WFT status from `Scheduled` to `Started` to prevent duplicate dispatches.

---

## Responding to Completed Workflow Tasks

Completion of a workflow task (i.e., the worker finished workflow logic processing) is handled by `WorkflowTaskCompletedHandler`. It validates and applies the returned commands, schedules follow-up tasks, and updates workflow execution state.

### `WorkflowTaskCompletedHandler`

This is the outer per-shard handler that receives `RespondWorkflowTaskCompleted` requests; it is constructed via `NewWorkflowTaskCompletedHandler` [service/history/api/respondworkflowtaskcompleted/api.go:49-69]().

Core fields:

```go
type WorkflowTaskCompletedHandler struct {
    config                         *configs.Config
    shardContext                   historyi.ShardContext
    workflowConsistencyChecker     api.WorkflowConsistencyChecker
    commandAttrValidator           *api.CommandAttrValidator
    searchAttributesValidator      *searchattribute.Validator
    commandHandlerRegistry         *workflow.CommandHandlerRegistry
    chasmWorkflowRegistry          *chasmworkflow.Registry
    matchingClient                 matchingservice.MatchingServiceClient
    versionCache                   worker_versioning.VersionMembershipAndReactivationStatusCache
    metricsHandler                 metrics.Handler
    logger                         log.Logger
}
```

Its `Invoke` method corresponds to the main entry point [service/history/api/respondworkflowtaskcompleted/api.go:111-165]():

1. Deserializes the task token to identify the workflow and workflow task.
2. Acquires a lease on the workflow’s mutable state via `workflowConsistencyChecker` with clock consistency.
3. Verifies the workflow task exists in mutable state.
4. Creates an inner handler `workflowTaskCompletedHandler` to process commands.
5. Validates search attributes via `searchAttributesValidator` where applicable.
6. After processing, persists data changes, schedules new tasks, and emits resulting events.

---

### The Inner Handler: `workflowTaskCompletedHandler`

`workflowTaskCompletedHandler` is constructed per request to handle commands reported by the worker.

Relevant definition snippet [service/history/api/respondworkflowtaskcompleted/workflow_task_completed_handler.go:56-88]():

```go
type workflowTaskCompletedHandler struct {
    identity                string
    workflowTaskCompletedID int64
    hasBufferedEventsOrMessages bool
    workflowTaskFailedCause     *workflowTaskFailedCause
    mutableState                historyi.MutableState
    updateRegistry              update.Registry
    attrValidator               *api.CommandAttrValidator
    sizeLimitChecker            *workflowSizeChecker
    searchAttributesMapperProvider searchattribute.MapperProvider

    logger            log.Logger
    namespaceRegistry  namespace.Registry
    metricsHandler     metrics.Handler
    config             *configs.Config
    shard              historyi.ShardContext
    tokenSerializer    *tasktoken.Serializer
    commandHandlerRegistry *workflow.CommandHandlerRegistry
    chasmWorkflowRegistry  *chasmworkflow.Registry
    matchingClient         matchingservice.MatchingServiceClient
    versionCache           worker_versioning.VersionMembershipAndReactivationStatusCache
}
```

- Holds references to mutable state and validation helpers.
- Tracks internal flags such as whether buffered events/messages exist.
- Uses an update registry to manage workflow state mutations.
- Performs command validation and handles effects and emissions through `handleCommands`.

---

## Command Handling and Validation

### Command Sequence Validation

Before processing commands, the sequence validity is ensured using `commandAttrValidator.ValidateCommandSequence(commands)` [service/history/api/respondworkflowtaskcompleted/workflow_task_completed_handler.go:173-177]().

Rules enforced include:

- Commands are not malformed or out of order.
- Terminal commands occur last.
- No contradictory commands coexist.

### Command Dispatch

Each command returned by the worker is dispatched to a specific handler function registered in `commandHandlerRegistry` which applies corresponding state mutations and emits new events.

Example command types and effects:

| Command Type                         | Handler                                       | What it updates                              |
|------------------------------------|----------------------------------------------|----------------------------------------------|
| `SCHEDULE_ACTIVITY_TASK`            | `handleCommandScheduleActivity`              | Adds `ActivityTaskScheduled` event           |
| `COMPLETE_WORKFLOW_EXECUTION`      | `handleCommandCompleteWorkflow`              | Adds `WorkflowExecutionCompleted` event      |
| `FAIL_WORKFLOW_EXECUTION`          | `handleCommandFailWorkflow`                   | Adds `WorkflowExecutionFailed` event         |
| `START_TIMER`                      | `handleCommandStartTimer`                     | Adds `TimerStarted` event                     |
| `UPSERT_WORKFLOW_SEARCH_ATTRIBUTES`| `handleCommandUpsertWorkflowSearchAttributes` | Validates and updates search attributes      |

```mermaid
flowchart TD
    cmd["command.GetCommandType()"]
    cmd -->|"SCHEDULE_ACTIVITY_TASK"| sa["handleCommandScheduleActivity<br/>→ ms.AddActivityTaskScheduledEvent"]
    cmd -->|"COMPLETE_WORKFLOW_EXECUTION"| cw["handleCommandCompleteWorkflow<br/>→ ms.AddCompletedWorkflowEvent"]
    cmd -->|"FAIL_WORKFLOW_EXECUTION"| fw["handleCommandFailWorkflow<br/>→ ms.AddFailWorkflowEvent"]
    cmd -->|"START_TIMER"| st["handleCommandStartTimer<br/>→ ms.AddTimerStartedEvent"]
    cmd -->|"UPSERT_WORKFLOW_SEARCH_ATTRIBUTES"| usa["handleCommandUpsertWorkflowSearchAttributes<br/>→ saValidator.Validate"]
```

### Search Attribute Validation

Search attributes attached in commands are validated using `searchAttributesValidator.Validate()` to ensure:

- Names are registered and expected for the namespace.
- Values are type-safe, not disallowed system attributes.
- Values respect length and count limits.

Validation includes:

- Checking for reserved system attributes disallowed for user writes.
- Decoding keyword list types correctly (handling byte payloads).
- Rejecting unknown or improperly typed attributes.

This validation prevents injection of invalid search attributes that could disrupt visibility queries.

Details on validation are implemented in [common/searchattribute/validator.go:79-197]().

---

## Resulting Events & Task Generation

The outcome of processing completed workflow task commands is the generation of new history events reflecting the state mutations commanded by the worker.

Key points in event generation:

- A `WorkflowTaskCompletedEvent` is always recorded indicating completion.
- Events corresponding to each successful command are appended to history.
- Updates to workflow execution metadata occur (task queue, sticky queues).
- The workflow state is marked active if applicable.
- Subsequent workflow tasks are scheduled via `AddWorkflowTaskScheduledEvent` if the workflow is not complete.

After all mutations are staged, the transaction is closed which triggers persistence of events and the creation of follow-up tasks:

- **Transfer tasks** (e.g. activity scheduling, workflow task dispatch).
- **Timer tasks** (e.g. starting timers, workflow task timeouts).
- **Visibility tasks** if needed for queryable indexing.

This execution flow ensures that subsequent workflow processing steps are enqueued for dispatch by the Matching service.

---

## Search Attributes Encoding and Decoding

Search attributes stored in Temporal are serialized to `commonpb.SearchAttributes` protobuf messages, with type metadata attached.

Encoding and decoding is managed by functions in [common/searchattribute/encode.go:15-101]():

- Encoding converts a `map[string]any` to `SearchAttributes` with encoded payloads and metadata types.
- Decoding reconstructs the map from the protobuf, using value type maps and fallbacks.
- Special care is taken for attributes of type `INDEXED_VALUE_TYPE_KEYWORD_LIST` which require base64 decoding and UTF-8 string conversions.

This ensures that search attributes passed in commands and stored in workflow mutable state have consistent and validated typing for persistence and query.

---

## Component and Code Entity Map

The following class diagram illustrates how key components and handlers relate in the implementation of Workflow Task Processing:

```mermaid
classDiagram
    class WorkflowTaskCompletedHandler {
        +Invoke(ctx, req) Response
        -commandAttrValidator CommandAttrValidator
        -searchAttributesValidator SearchAttributeValidator
    }

    class workflowTaskCompletedHandler {
        +handleCommands(commands, messages)
        +handleCommand(cmd)
        -mutableState MutableState
        -updateRegistry update.Registry
        -attrValidator CommandAttrValidator
    }

    class CommandAttrValidator {
        +ValidateCommandSequence(commands)
    }

    class SearchAttributeValidator {
        +Validate(searchAttributes, namespace) error
    }

    class NameTypeMap {
        +getType(name, category)
    }

    WorkflowTaskCompletedHandler --> workflowTaskCompletedHandler : "creates per-request"
    WorkflowTaskCompletedHandler --> SearchAttributeValidator
    workflowTaskCompletedHandler --> CommandAttrValidator
    SearchAttributeValidator --> NameTypeMap : "checks types against"
```

---

## Summary

- Workflow task processing manages workflow task lifecycle: started, completed, and commands processed.
- The **recordworkflowtaskstarted** API manages the transition to started state.
- The **WorkflowTaskCompletedHandler** handles command validation, state mutations, and task scheduling with an inner **workflowTaskCompletedHandler**.
- Commands are validated rigorously including sequencing and search attribute correctness.
- Search attributes use tightly controlled encoding/decoding and type verification.
- Resulting events update history and generate new workflow or timer tasks to keep workflow execution progressing.

This completes the workflow task lifecycle within the History service — the core engine orchestrating Temporal’s durable workflow execution.

---

## Sources

- `service/history/api/recordworkflowtaskstarted/api.go:35-82`  
- `service/history/api/respondworkflowtaskcompleted/api.go:49-165`  
- `service/history/api/respondworkflowtaskcompleted/workflow_task_completed_handler.go:56-194`  
- `common/searchattribute/validator.go:79-197`  
- `common/searchattribute/encode.go:15-101`

---

# Page: Matching Service

# Matching Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/matchingservice/v1/request_response.go-helpers.pb.go](api/matchingservice/v1/request_response.go-helpers.pb.go)
- [api/matchingservice/v1/request_response.pb.go](api/matchingservice/v1/request_response.pb.go)
- [api/matchingservice/v1/service.pb.go](api/matchingservice/v1/service.pb.go)
- [api/matchingservice/v1/service_grpc.pb.go](api/matchingservice/v1/service_grpc.pb.go)
- [api/matchingservicemock/v1/service_grpc.pb.mock.go](api/matchingservicemock/v1/service_grpc.pb.mock.go)
- [client/matching/client_gen.go](client/matching/client_gen.go)
- [client/matching/metric_client_gen.go](client/matching/metric_client_gen.go)
- [client/matching/retryable_client_gen.go](client/matching/retryable_client_gen.go)
- [proto/internal/temporal/server/api/matchingservice/v1/request_response.proto](proto/internal/temporal/server/api/matchingservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/matchingservice/v1/service.proto](proto/internal/temporal/server/api/matchingservice/v1/service.proto)
- [service/matching/configs/quotas.go](service/matching/configs/quotas.go)
- [service/matching/handler.go](service/matching/handler.go)

</details>





The Matching Service is the component responsible for dispatching workflow tasks and activity tasks to worker pollers. It manages task queues, buffers unmatched tasks in persistence, and routes pollers to the correct versioned queues. This page covers the service's overall design, its internal object hierarchy, the task dispatch flow, and key configuration.

For details on the internal task queue hierarchy (partition manager, physical queue manager, backlog manager), see [Task Queue Architecture](#4.1). For worker versioning and deployment-aware routing, see [Worker Versioning and Deployment](#4.2). For task dispatch and the matching algorithm, see [Task Dispatch and Matching](#4.3).

---

## Role in the System

The Matching Service acts as the intermediary between the History Service and worker processes, handling the dispatch of tasks and supporting queries and Nexus task operations.

- **From History to Matching**: When the History Service schedules a workflow task or activity task, it invokes the Matching Service RPCs `AddWorkflowTask` or `AddActivityTask` to enqueue these tasks for delivery to workers [service/matching/handler.go:176-205]().
- **From Workers to Matching**: Worker SDKs perform long-poll RPC calls such as `PollWorkflowTaskQueue` and `PollActivityTaskQueue` to receive tasks from the Matching Service [api/matchingservice/v1/request_response.pb.go:44-120]().
- **From Frontend to Matching**: The Frontend Service routes workflow queries and Nexus task dispatch RPCs to the Matching Service for execution and delivery to workers [service/matching/handler.go:312-341]().

### Request flow overview

```mermaid
flowchart LR
    H["History Service"]
    F["Frontend Service"]
    W["Worker SDK"]
    MS["matching.Handler\n(service/matching/handler.go)"]
    P["persistence.TaskManager\n(common/persistence)"]

    H -- "AddWorkflowTask\nAddActivityTask" --> MS
    F -- "QueryWorkflow\nDispatchNexusTask" --> MS
    W -- "PollWorkflowTaskQueue\nPollActivityTaskQueue" --> MS
    MS -- "CreateTasks\nGetTasks" --> P
```

Sources: [service/matching/handler.go:176-202](), [service/matching/matching_engine.go:558-640]()

---

## Service Initialization

The Matching Service is constructed using Uber FX dependency injection. The primary assembly point is `NewHandler` in `service/matching/handler.go`, which accepts a parameter struct `HandlerParams` (populated via `fx.In`) to configure and create both the gRPC handler and the Matching Engine implementation [service/matching/handler.go:89-131]().

```
NewHandler(HandlerParams) → Handler
  └─ NewEngine(...) → matchingEngineImpl (implements Engine)
```

- `Handler` implements the gRPC interface `matchingservice.MatchingServiceServer` [service/matching/handler.go:86-86]().
- The handler controls RPC serving start/stop via a `sync.WaitGroup` (`startWG`), ensuring requests are only served after the engine is ready.
- Calling `Handler.Start()` starts the engine and releases request serving; `Handler.Stop()` stops the engine [service/matching/handler.go:134-142]().

Sources: [service/matching/handler.go:89-135](), [service/matching/matching_engine.go:308-319]()

---

## Core Object Hierarchy

The Matching Service organizes task dispatching through a layered hierarchy of manager objects. Each layer has a distinct role managing partitions, physical queues, backlogs, and matching:

```mermaid
flowchart TD
    E["matchingEngineImpl\n(service/matching/matching_engine.go)"]
    PM["taskQueuePartitionManagerImpl\n(service/matching/task_queue_partition_manager.go)"]
    PQM["physicalTaskQueueManagerImpl\n(service/matching/physical_task_queue_manager.go)"]
    BM["backlogManager (interface)\n(service/matching/backlog_manager.go)"]
    M["matcherInterface\n(service/matching/physical_task_queue_manager.go)"]
    UDM["userDataManager\n(service/matching/task_queue_partition_manager.go)"]

    E -- "partitions map[tqid.PartitionKey]" --> PM
    PM -- "versionedQueues map" --> PQM
    PM -- "userDataManager" --> UDM
    PQM -- "backlogMgr" --> BM
    PQM -- "matcher" --> M
```

| Level           | Type                              | Cardinality                                                                                                                                               |
|-----------------|----------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| Engine          | `matchingEngineImpl`              | Single instance per Matching node, manages the overall partitions [service/matching/matching_engine.go:143-143]()                                         |
| Partition       | `taskQueuePartitionManagerImpl`  | Handles one partition defined by `(namespace, task_queue_name, task_type, partition_index)` [service/matching/task_queue_partition_manager.go:74-78]()  |
| Physical Queue  | `physicalTaskQueueManagerImpl`    | Manages one physical queue for `(partition, version)` — one unversioned plus one for each active version [service/matching/physical_task_queue_manager.go:63-63]() |
| Backlog         | `backlogManager` (interface)     | One per physical queue; optionally run a second draining backlog during migration [service/matching/physical_task_queue_manager.go:74-76]()              |
| Matcher         | `matcherInterface`                | One matcher per physical queue handling poller-task matching [service/matching/physical_task_queue_manager.go:102-111]()                                  |

Sources: [service/matching/matching_engine.go:143-178](), [service/matching/task_queue_partition_manager.go:72-110](), [service/matching/physical_task_queue_manager.go:63-97]()

---

## Partition and Physical Queue Keys

The Matching Service uses identifiers from the `common/tqid` package to manage and route tasks:

- **TaskQueue**: Defined by namespace ID, task queue name, and task type.
- **Partition** (`tqid.Partition`): Adds a partition index to the TaskQueue to represent logical shards to scale task queue load [service/matching/task_queue_partition_manager.go:74-78]().
- **PhysicalTaskQueueKey**: Extends the partition by adding a version identifier (either a build ID or unversioned). Each partition has exactly one unversioned physical queue and additional ones for each active version due to worker versioning [service/matching/physical_task_queue_manager.go:60-63]().

```mermaid
flowchart LR
    TQ["tqid.TaskQueue\n(namespace + name + task_type)"]
    PRTN["tqid.Partition\n(task_queue + partition_index)"]
    PTQK["PhysicalTaskQueueKey\n(partition + PhysicalTaskQueueVersion)"]

    TQ --> PRTN --> PTQK
```

Sources: [service/matching/matching_engine.go:456-518](), [service/matching/task_queue_partition_manager.go:74-78]()

---

## gRPC Handler: RPC Surface

The `Handler` struct in `service/matching/handler.go` exposes the full `MatchingServiceServer` interface and delegates all logic to the underlying matching engine.

Key RPCs and delegation paths include:

| RPC                     | Handler Method        | Engine Method                  |
|-------------------------|----------------------|-------------------------------|
| Add workflow task       | `AddWorkflowTask`     | `engine.AddWorkflowTask` [service/matching/handler.go:201-205]()          |
| Add activity task       | `AddActivityTask`     | `engine.AddActivityTask` [service/matching/handler.go:176-180]()          |
| Poll workflow task queue| `PollWorkflowTaskQueue`| `engine.PollWorkflowTaskQueue` [service/matching/handler.go:226-230]()    |
| Poll activity task queue| `PollActivityTaskQueue`| `engine.PollActivityTaskQueue` [service/matching/handler.go:251-255]()    |
| Query workflow          | `QueryWorkflow`       | `engine.QueryWorkflow` [service/matching/handler.go:312-316]()             |
| Cancel worker polls     | `CancelOutstandingWorkerPolls` | `engine.CancelOutstandingWorkerPolls` [service/matching/handler.go:334-338]() |

Each handler method applies operation-specific metric tagging using `opMetricsHandler` before forwarding requests [service/matching/handler.go:144-159]().

Sources: [service/matching/handler.go:176-341]()

---

## Task Dispatch Flow

The Matching Service attempts **synchronous matching** first when a new task arrives — it tries to deliver immediately to a waiting poller. If no pollers are available, the task is **spooled** (persisted) and delivered later by a background backlog reader.

**AddTask flow:**

```mermaid
sequenceDiagram
    participant History as "History Service"
    participant Engine as "matchingEngineImpl"
    participant PartitionMgr as "taskQueuePartitionManagerImpl"
    participant PhysicalQueueMgr as "physicalTaskQueueManagerImpl"
    participant Matcher as "matcherInterface"
    participant BacklogMgr as "backlogManager"

    History->>Engine: "AddWorkflowTask()"
    Engine->>PartitionMgr: "getTaskQueuePartitionManager()"
    PartitionMgr->>PhysicalQueueMgr: "getPhysicalQueue()"
    PhysicalQueueMgr->>Matcher: "Offer()"
    alt "poller waiting"
        Matcher-->>PhysicalQueueMgr: "matched"
        PhysicalQueueMgr-->>PartitionMgr: "syncMatched=true"
    else "no poller"
        Matcher-->>PhysicalQueueMgr: "not matched"
        PhysicalQueueMgr->>BacklogMgr: "SpoolTask()"
    end
```

**PollTask flow (from backlog persistence):**

The backlog manager runs a `taskReader` which reads tasks out of persistence and retries matching them. Pollers block in the matcher awaiting tasks.

```mermaid
sequenceDiagram
    participant Worker as "Worker SDK"
    participant Engine as "matchingEngineImpl"
    participant PhysicalQueueMgr as "physicalTaskQueueManagerImpl"
    participant Matcher as "matcherInterface"
    participant TaskReader as "taskReader goroutine"
    participant History as "History Service"

    Worker->>Engine: "PollWorkflowTaskQueue()"
    Engine->>PhysicalQueueMgr: "PollTask()"
    PhysicalQueueMgr->>Matcher: "Poll() [blocks]"
    TaskReader->>TaskReader: "Read from Persistence"
    TaskReader->>Matcher: "AddSpooledTaskToMatcher()"
    Matcher-->>PhysicalQueueMgr: "task"
    PhysicalQueueMgr-->>Engine: "internalTask"
    Engine->>History: "RecordWorkflowTaskStarted()"
    History-->>Engine: "ok"
    Engine-->>Worker: "PollWorkflowTaskQueueResponse"
```

Sources: [service/matching/task_queue_partition_manager.go:310-388](), [service/matching/physical_task_queue_manager.go:451-507](), [service/matching/matching_engine.go:643-826]()

---

## Backlog Manager Variants

The Matching Service supports multiple backlog manager implementations, selected based on configuration and fairness state stored as user data:

| Implementation          | Condition                                                              |
|-------------------------|------------------------------------------------------------------------|
| `backlogManagerImpl` (classic) | Default fallback when `NewMatcher` flag is false [service/matching/backlog_manager_test.go:130-138]() |
| `priBacklogManagerImpl` (priority) | Enabled when `NewMatcher` flag is true but fairness is disabled [service/matching/backlog_manager_test.go:118-129]() |
| `fairBacklogManagerImpl` (fairness) | Enabled when fairness mode is enabled [service/matching/backlog_manager_test.go:106-117]()                 |

During migration between backlog types, a secondary "drain" backlog manager runs in parallel (`drainBacklogMgr`), to drain old-style tasks without dropping them [service/matching/physical_task_queue_manager.go:74-76]().

Sources: [service/matching/physical_task_queue_manager.go:74-76](), [service/matching/backlog_manager_test.go:103-138]()

---

## User Data Management

User data contains per-task-queue metadata held in persistence and disseminated across all partitions in-memory. It includes:

- Worker versioning rules (Build ID assignment and routing)
- Fairness state
- Deployment version routing configuration

**Ownership rule:** The root partition of the *workflow* task queue is the sole writer of user data. All other partitions, including activity queues and non-root partitions, acquire user data by long-polling the root.

The `userDataManager` abstracts fetching, caching, and notifying changes to partition managers, and lives in `task_queue_partition_manager.go` [service/matching/task_queue_partition_manager.go:72-86]().

Sources: [service/matching/task_queue_partition_manager.go:72-86]()

---

## Partition Manager Lifecycle

Partitions (instances of `taskQueuePartitionManagerImpl`) are loaded lazily on-demand and unloaded based on idleness or membership changes.

- **Load triggers** (`loadCause`): Initiated on task addition, poll request, or query request.
- **Unload triggers** (`unloadCause`): Triggered due to inactivity exceeding `MaxTaskQueueIdleTime`, ring membership change causing loss of ownership, or server shutdown.

Sources: [service/matching/matching_engine.go:344-398](), [service/matching/matching_engine.go:428-518]()

---

## Sticky Task Queues

Sticky task queues optimize worker affinity by routing workflow tasks to the same worker that completed a previous task, enabling cache locality:

- Sticky queues are ephemeral and *not* proactively created. The engine accesses sticky task queue partitions with `create=false`.
- If no poller has arrived within a configured `stickyPollerUnavailableWindow` (default 10s), the sticky queue is marked unavailable.
- Sticky queues do not participate in the partition tree or fairness mode.

Sources: [service/matching/matching_engine.go:70-73](), [service/matching/matching_engine.go:566-600]()

---

## Poller Tracking

The Matching Service tracks outstanding pollers by `workerInstanceKey` to allow efficient bulk cancellation during worker shutdown:

| Field              | Type                 | Purpose                                                                   |
|--------------------|----------------------|---------------------------------------------------------------------------|
| `workerPollerTracker` | `workerPollerTracker` | Tracks registered pollers per worker instance for cancellation [service/matching/matching_engine.go:137-140]() |

Sources: [service/matching/matching_engine.go:137-140](), [service/matching/matching_engine.go:164-168]()

---

## Key Configuration

The Matching Service is configured via the `Config` struct in `service/matching/config.go` defining tunable parameters. Important settings include:

| Field              | Dynamic Config Key               | Description                                           |
|--------------------|---------------------------------|-------------------------------------------------------|
| `RangeSize`        | —                               | Size for leasing blocks of task IDs from persistence  |
| `SyncMatchWaitDuration` | `MatchingSyncMatchWaitDuration` | Time duration to wait for pollers in sync match attempts |
| `MaxTaskQueueIdleTime` | `MatchingMaxTaskQueueIdleTime` | Timeout after which idle partitions are unloaded     |
| `NewMatcherSub`    | `MatchingUseNewMatcher`          | Enables priority backlog manager                       |
| `EnableFairnessSub`| `MatchingEnableFairness`         | Enables fairness backlog manager                      |

Sources: [service/matching/config.go:19-134]()

---

## Nexus Task Dispatch

Matching Service supports Nexus task dispatch via synchronous RPC `DispatchNexusTask`:

- The dispatch call blocks until a Nexus task is accepted by a matching poller or the caller's context deadline expires.
- This synchronous dispatch aids operation workflows coordinating external system tasks via the Nexus subsystem [api/matchingservice/v1/service.pb.go:50-60](), [service/matching/physical_task_queue_manager.go:106-108]().

Sources: [service/matching/matching_engine.go:161-161](), [service/matching/physical_task_queue_manager.go:106-108]()

---

## Workflow Query Dispatch

Workflow queries are dispatched synchronously through the Matching Service RPC `QueryWorkflow`:

- The engine creates an in-memory result channel keyed by an internal task ID.
- When the worker responds to the query task, the engine routes the query result back to the awaiting client.

Sources: [service/matching/matching_engine.go:148-148](), [service/matching/matching_engine.go:695-741]()

---

# Code Entity Mapping Diagrams

## Matching Service Logical Components and Code Entities

```mermaid
flowchart TD
    Handler["matching.Handler (service/matching/handler.go)"]
    Engine["matchingEngineImpl (service/matching/matching_engine.go)"]
    PartitionMgr["taskQueuePartitionManagerImpl (service/matching/task_queue_partition_manager.go)"]
    PhysicalQueueMgr["physicalTaskQueueManagerImpl (service/matching/physical_task_queue_manager.go)"]
    BacklogMgr["backlogManager (service/matching/backlog_manager.go)"]
    Matcher["matcherInterface (service/matching/physical_task_queue_manager.go)"]
    UserDataMgr["userDataManager (service/matching/task_queue_partition_manager.go)"]

    Handler --> Engine
    Engine --> PartitionMgr
    PartitionMgr --> PhysicalQueueMgr
    PhysicalQueueMgr --> BacklogMgr
    PhysicalQueueMgr --> Matcher
    PartitionMgr --> UserDataMgr
```

Sources: [service/matching/handler.go:89-131](), [service/matching/matching_engine.go:143-178](), [service/matching/task_queue_partition_manager.go:72-110](), [service/matching/physical_task_queue_manager.go:63-97]()

---

## Matching Service RPC Handlers and Engine Methods

```mermaid
flowchart LR
    AddActivityTask["AddActivityTask RPC\n(service/matching/handler.go)"]
    AddWorkflowTask["AddWorkflowTask RPC\n(service/matching/handler.go)"]
    PollWorkflowTaskQueue["PollWorkflowTaskQueue RPC\n(service/matching/handler.go)"]
    PollActivityTaskQueue["PollActivityTaskQueue RPC\n(service/matching/handler.go)"]
    QueryWorkflow["QueryWorkflow RPC\n(service/matching/handler.go)"]
    CancelPolls["CancelOutstandingWorkerPolls RPC\n(service/matching/handler.go)"]

    EngineAddActivityTask["engine.AddActivityTask()"]
    EngineAddWorkflowTask["engine.AddWorkflowTask()"]
    EnginePollWorkflowTaskQueue["engine.PollWorkflowTaskQueue()"]
    EnginePollActivityTaskQueue["engine.PollActivityTaskQueue()"]
    EngineQueryWorkflow["engine.QueryWorkflow()"]
    EngineCancelPolls["engine.CancelOutstandingWorkerPolls()"]

    AddActivityTask --> EngineAddActivityTask
    AddWorkflowTask --> EngineAddWorkflowTask
    PollWorkflowTaskQueue --> EnginePollWorkflowTaskQueue
    PollActivityTaskQueue --> EnginePollActivityTaskQueue
    QueryWorkflow --> EngineQueryWorkflow
    CancelPolls --> EngineCancelPolls
```

Sources: [service/matching/handler.go:176-341]()

---

# Summary

The Matching Service is the essential Temporal component that matches tasks generated by the History Service with pollers from worker SDKs. It efficiently manages tasks through a hierarchical queue model using partitions, physical queues, and backlog/priority managers, in addition to sophisticated features like versioning and sticky queues. The service exposes a comprehensive gRPC interface handled by a dedicated `Handler` that delegates to the main matching engine implementation. Key operational dynamics include synchronous match attempts, background backlog reads, and integration with worker versioning and Nexus task dispatch.

For detailed information on internal task queue architecture, worker versioning, and task dispatch logic, refer to these child pages:
- [Task Queue Architecture](#4.1)
- [Worker Versioning and Deployment](#4.2)
- [Task Dispatch and Matching](#4.3)

Sources: Full page citations above.

---

# Page: Task Queue Architecture

# Task Queue Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/matching/config.go](service/matching/config.go)
- [service/matching/matching_engine.go](service/matching/matching_engine.go)
- [service/matching/matching_engine_test.go](service/matching/matching_engine_test.go)
- [service/matching/physical_task_queue_manager.go](service/matching/physical_task_queue_manager.go)
- [service/matching/physical_task_queue_manager_interface.go](service/matching/physical_task_queue_manager_interface.go)
- [service/matching/physical_task_queue_manager_mock.go](service/matching/physical_task_queue_manager_mock.go)
- [service/matching/physical_task_queue_manager_test.go](service/matching/physical_task_queue_manager_test.go)
- [service/matching/task_queue_partition_manager.go](service/matching/task_queue_partition_manager.go)
- [service/matching/task_queue_partition_manager_interface.go](service/matching/task_queue_partition_manager_interface.go)
- [service/matching/task_queue_partition_manager_mock.go](service/matching/task_queue_partition_manager_mock.go)
- [service/matching/task_queue_partition_manager_test.go](service/matching/task_queue_partition_manager_test.go)
- [service/matching/user_data_manager.go](service/matching/user_data_manager.go)
- [service/matching/user_data_manager_test.go](service/matching/user_data_manager_test.go)

</details>



This document provides an in-depth technical view of the Temporal Matching service task queue architecture and corresponding code components. It focuses on the hierarchical task queue layering from the top-level Matching engine (`matchingEngineImpl`) down through the partition managers, physical task queue managers, backlog management, task readers and writers, user data management, and liveness tracking.

---

## Overview

Temporal’s Matching service distributes workload via hierarchical task queues designed for scalability, versioning support (worker deployments), and efficient task dispatch.

The hierarchy:

1. **Logical Task Queue**: The user-defined name representing a workflow task queue.
2. **Partition** (`taskQueuePartitionManagerImpl`): Horizontal shard of the logical queue, hosting one set of physical queues.
3. **Physical Task Queue** (`physicalTaskQueueManagerImpl`): Represents a versioned or unversioned queue inside a partition, generally per worker build or deployment version.
4. **Database Subqueue**: Persistence-layer structures for priority or fairness grouping, managed by backlog readers and writers.

The architecture enables:

- Low-latency **sync matching**: dispatch to waiting pollers immediately when available.
- Robust **async matching**: persistence of tasks when no pollers are present.
- Handling of **multiple worker versions** and **fairness/priority** based dispatch.
- Management of **user data** including versioning and ephemeral data.
- Track **liveness** of pollers to optimize resource usage and idle queue unload.

---

## Architectural Layers

### Logical to Physical Task Queue Hierarchy

```mermaid
graph TB
    subgraph Logical["Logical Task Queue"]
        LTQ["'my-task-queue'<br/>(User-visible)"]
    end

    subgraph Partitions["Partitions (Horizontal Sharding)"]
        P0["Partition 0<br/>(Root)"]
        P1["Partition 1"]
        P2["Partition 2"]
    end

    subgraph Physical0["Physical Queues in Partition 0"]
        PQ0_Unver["Unversioned Queue<br/>(Root default)"]
        PQ0_V1["Versioned Queue<br/>build-id: 'v1.0'"]
    end

    subgraph DB0["Database Subqueues (Partition 0, Unversioned)"]
        SQ0["Subqueue 0<br/>Priority Default"]
        SQ1["Subqueue 1<br/>Priority High"]
    end

    LTQ --> P0
    LTQ --> P1
    LTQ --> P2

    P0 --> PQ0_Unver
    P0 --> PQ0_V1

    PQ0_Unver --> SQ0
    PQ0_Unver --> SQ1
```

- **Logical Task Queue**: Externally visible task queue name supplied by users.
- **Partition** (`taskQueuePartitionManagerImpl`): Shards the logical task queue into horizontal partitions. Partition 0 serves as the root where user data is owned.
- **Physical Task Queue** (`physicalTaskQueueManagerImpl`): Each physical queue corresponds to a particular version or unversioned queue, handling matching and backlog independently.
- **Database Subqueue** (`dbSubqueue`): Persistence level subqueues allowing priority/fairness-based task segregation within a physical queue.

Sources: [service/matching/task_queue_partition_manager.go:61-80](), [service/matching/physical_task_queue_manager.go:63-67](), [service/matching/db.go:29-32](), [service/matching/db.go:55-59]()

---

### Component Relationships and Responsibilities

```mermaid
graph TB
    ME["matchingEngineImpl"]
    PM["taskQueuePartitionManagerImpl"]
    PQ["physicalTaskQueueManagerImpl"]
    BM["backlogManager"]
    TR["taskReader"]
    TW["taskWriter"]
    UDM["userDataManagerImpl"]
    L["liveness"]

    ME -->|"partitions map (tqid.PartitionKey -> PartitionManager)"| PM
    PM -->|"versionedQueues map (PhysicalTaskQueueVersion -> physicalTaskQueueManagerImpl)"| PQ
    PM --> UDM
    PQ --> BM
    BM --> TR
    BM --> TW
    PQ --> L

    ME_TEXT["• Routes requests to partitions"]
    PM_TEXT["• Manages multiple physical queues + user data manager"]
    PQ_TEXT["• Sync/async matcher, backlog manager for queue version"]
    BM_TEXT["• Coordinates taskReader & taskWriter with DB"]
    UDM_TEXT["• Manages worker version data and ephemeral state"]
    L_TEXT["• Tracks poller liveness & queues idle unloading"]

    ME -.-> ME_TEXT
    PM -.-> PM_TEXT
    PQ -.-> PQ_TEXT
    BM -.-> BM_TEXT
    UDM -.-> UDM_TEXT
    L -.-> L_TEXT
```

- **`matchingEngineImpl`**: The top-level Matching service implementation that holds a map of partitions and receives all incoming task requests. Responsible for routing requests appropriately based on partition hashing.  
  [service/matching/matching_engine.go:143-168]()

- **`taskQueuePartitionManagerImpl`**: Manages a single task queue partition containing multiple physical queues (versions). Routes task additions and polls to the correct physical queue based on version/rules. Also owns a `userDataManager` that handles versioning and ephemeral user data.  
  [service/matching/task_queue_partition_manager.go:61-111](), [service/matching/task_queue_partition_manager.go:136-180]()

- **`physicalTaskQueueManagerImpl`**: Manages one versioned or unversioned physical queue within a partition. Coordinates synchronous matching via `matcher` (like `priTaskMatcher`), async matching via `backlogMgr` (backlogManager), and tracks poller liveness for idle management.  
  [service/matching/physical_task_queue_manager.go:61-104](), [service/matching/physical_task_queue_manager.go:134-156]()

- **`backlogManager`**: Abstracted interface for managing task persistence and backlog read/write. Connects to specific implementations like priority-based or fairness-based backlog managers. Manages lifecycle of `taskReader` and `taskWriter`.  
  [service/matching/backlog_manager_test.go:106-129](), [service/matching/backlog_manager.go]()

- **`taskReader` / `taskWriter`**: Components owned by backlogManager which read tasks from DB and write new ones, keeping track of ack levels and managing range IDs (details in backlog management section).

- **`userDataManagerImpl`**: Manages user data including the versioned task queue user data and ephemeral data such as poller info across partitions. It handles fetching, caching, and serving user data for versioning and load balancing decisions.  
  [service/matching/user_data_manager.go:85-98](), [service/matching/user_data_manager.go:139-150]()

- **`liveness`**: Tracks poller presence and activity on the physical queue. If no pollers observed for a configured timeout (`MaxTaskQueueIdleTime`), triggers unloading of the physical queue to conserve resources.  
  [service/matching/physical_task_queue_manager.go:77](), [service/matching/config.go:52]()

Sources: [service/matching/matching_engine.go:143-168](), [service/matching/task_queue_partition_manager.go:61-111](), [service/matching/physical_task_queue_manager.go:61-104](), [service/matching/user_data_manager.go:85-98](), [service/matching/physical_task_queue_manager.go:77](), [service/matching/config.go:52]()

---

## Task Lifecycle Flow: Add and Match Tasks

### AddTask Flow: Sync vs Async Matching

```mermaid
sequenceDiagram
    participant H as History Service
    participant ME as matchingEngineImpl
    participant PM as taskQueuePartitionManagerImpl
    participant PQ as physicalTaskQueueManagerImpl
    participant M as matcherInterface (e.g. priTaskMatcher)
    participant BM as backlogManager
    participant DB as persistence layer

    H->>ME: AddTask(request, versioning info)
    ME->>PM: AddTask(params)

    PM->>PQ: Determine build ID; select physQueue
    PQ->>M: Offer(task) sync match attempt

    alt Poller available (Sync match success)
        M-->>PQ: task matched to poller (syncMatch=true)
        PQ-->>H: Return match success
    else No poller (Sync match failed)
        M-->>PQ: no match (syncMatch=false)
        PQ->>BM: SpoolTask(task to persistent backlog)
        BM->>DB: Create/Append tasks in DB
        BM-->>H: Return spooled success (async)
    end
```

- On task addition, the Matching Engine routes to the correct partition manager.
- The partition manager resolves the task's build ID and routes to the appropriate physical queue manager.
- The physical queue manager tries to immediately sync match the task with any waiting poller (using the matcher).
- If no match, the task is spooled asynchronously into the persistent backlog.
- This architecture balances low latency sync dispatch with durable async backlogging.

Sources: [service/matching/matching_engine.go:143-166](), [service/matching/task_queue_partition_manager.go:114-121](), [service/matching/physical_task_queue_manager.go:63-97](), [service/matching/physical_task_queue_manager.go:45]()

---

### Matcher Implementation Highlights

- **Priority Matcher** (`priTaskMatcher`): Supports prioritized task queues and is the default matching mechanism managing sync matches and poller coordination.  
  [service/matching/physical_task_queue_manager.go:79]()

- **Fairness Matcher**: An alternative matcher mechanism that prioritizes fairness across producers.  
  [service/matching/backlog_manager_test.go:106-117]()

- **Rate Limiting**: The `rateLimitManager` governs dispatch rates dynamically depending on task queue config and worker versioning constraints.  
  [service/matching/task_queue_partition_manager.go:103-105]()

Sources: [service/matching/physical_task_queue_manager.go:79](), [service/matching/task_queue_partition_manager.go:103-105](), [service/matching/backlog_manager_test.go:106-117]()

---

## Persistence and Backlog Coordination

### Persistence Layer: `taskQueueDB`

`taskQueueDB` is the persistence abstraction encapsulating metadata and task ranges for a physical task queue.

- Maintains **Range ID**, used for optimistic concurrency control during lease renewals.  
- Brokers multiple **dbSubqueues** segmented by priorities or fairness groups in the DB.  
- Allocates task IDs in blocks and manages read/write indexes for subqueues.  

This layer is crucial for handling async backlogged tasks reliably in the DB.

Sources: [service/matching/db.go:34-53](), [service/matching/db.go:150-172](), [service/matching/db.go:202-207]()

---

### Backlog Manager, Task Reader, and Task Writer

The `backlogManager` orchestrates persistence reading and writing for a physical task queue.

- **`taskWriter`**: Writes tasks to the persistence layer, managing range ID and maxReadLevel updates.  
- **`taskReader`**: Continuously reads new tasks from persistence starting at its readLevel, tracking the ackLevel to know what tasks are acknowledged.  
- Uses a notification channel (`notifyC`) to wake readers when tasks are appended.  
- Tracks backlog metrics like task age to inform scaling and diagnostics.

Sources: [service/matching/db.go:47,59](), [service/matching/pri_task_reader.go:38,53-54,46](), [service/matching/fair_task_reader.go:40,43-44]()

---

## User Data Manager and Liveness

### User Data Manager (`userDataManagerImpl`)

- Manages **versioned user data** tied to the task queue (owned by root partition for workflow queues).
- Holds **ephemeral data** representing transient queue state (e.g., poller counts) that may be merged from other partitions.
- Supports **long-poll GetTaskQueueUserData** RPCs.
- Provides methods to **update user data** safely with version checks.
- Coordinates with `taskQueuePartitionManagerImpl` and is initialized per partition.  

Sources: [service/matching/user_data_manager.go:85-98](), [service/matching/user_data_manager.go:59,70-76](), [service/matching/task_queue_partition_manager.go:136-180]()

### Liveness Tracker

- Tracks poller activity timestamps per physical queue.
- If no pollers are seen within the configured `MaxTaskQueueIdleTime`, signals unloading the physical queue to free up memory.
- This helps the Matching service conserve resources on idle partitions.

Sources: [service/matching/physical_task_queue_manager.go:77](), [service/matching/config.go:52]()

---

## Summary of Key Classes and Roles

| Class                         | Role                                                                                                          | File (Lines)                                    |
|-------------------------------|---------------------------------------------------------------------------------------------------------------|------------------------------------------------|
| `matchingEngineImpl`           | Top-level engine, routes requests to partitions                                                               | service/matching/matching_engine.go:146-162    |
| `taskQueuePartitionManagerImpl` | Manages physical task queues in a partition; routes to physical queues; owns userDataManager                   | service/matching/task_queue_partition_manager.go:61-111 |
| `physicalTaskQueueManagerImpl` | Manages one versioned queue: matcher, backlogManager, liveness                                                | service/matching/physical_task_queue_manager.go:61-104  |
| `backlogManager`               | Abstracts persistent task reading and writing                                                                 | service/matching/backlog_manager.go, tests     |
| `taskReader` / `taskWriter`   | Read and write tasks from/to DB; track ack levels and notify on new tasks                                      | service/matching/pri_task_reader.go, service/matching/db.go |
| `userDataManagerImpl`          | Manages versioned and ephemeral user data per partition, handles user data update and polling                 | service/matching/user_data_manager.go:85-150   |
| `liveness`                    | Tracks poller presence on physical queues, manages idle unloading                                              | service/matching/physical_task_queue_manager.go:77 |
  
---

This hierarchical, modular design allows Temporal's Matching service to efficiently scale, support multi-version workers, and provide reliable, low-latency task dispatch.

---

# End of Document

---

Sources:  
- service/matching/matching_engine.go:143-168  
- service/matching/task_queue_partition_manager.go:61-111,136-180  
- service/matching/physical_task_queue_manager.go:61-104,77  
- service/matching/backlog_manager.go  
- service/matching/db.go:34-53,150-172,202-207  
- service/matching/pri_task_reader.go:38,46,53-54  
- service/matching/fair_task_reader.go:40,43-44  
- service/matching/user_data_manager.go:85-150  
- service/matching/config.go:52  
- service/matching/backlog_manager_test.go:106-129

---

# Page: Worker Versioning and Deployment

# Worker Versioning and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/deployment/v1/message.go-helpers.pb.go](api/deployment/v1/message.go-helpers.pb.go)
- [api/deployment/v1/message.pb.go](api/deployment/v1/message.pb.go)
- [api/persistence/v1/task_queues.go-helpers.pb.go](api/persistence/v1/task_queues.go-helpers.pb.go)
- [api/persistence/v1/task_queues.pb.go](api/persistence/v1/task_queues.pb.go)
- [cmd/tools/genrpcserverinterceptors/main.go](cmd/tools/genrpcserverinterceptors/main.go)
- [cmd/tools/genrpcserverinterceptors/main_test.go](cmd/tools/genrpcserverinterceptors/main_test.go)
- [cmd/tools/genrpcserverinterceptors/server_interceptors.tmpl](cmd/tools/genrpcserverinterceptors/server_interceptors.tmpl)
- [cmd/tools/gensearchattributehelpers/main.go](cmd/tools/gensearchattributehelpers/main.go)
- [common/rpc/interceptor/logtags/admin_service_server_gen.go](common/rpc/interceptor/logtags/admin_service_server_gen.go)
- [common/rpc/interceptor/logtags/workflow_tags.go](common/rpc/interceptor/logtags/workflow_tags.go)
- [common/rpc/interceptor/logtags/workflow_tags_test.go](common/rpc/interceptor/logtags/workflow_tags_test.go)
- [common/searchattribute/event.go](common/searchattribute/event.go)
- [common/searchattribute/event_gen.go](common/searchattribute/event_gen.go)
- [common/worker_versioning/worker_versioning.go](common/worker_versioning/worker_versioning.go)
- [common/worker_versioning/worker_versioning_test.go](common/worker_versioning/worker_versioning_test.go)
- [proto/internal/temporal/server/api/deployment/v1/message.proto](proto/internal/temporal/server/api/deployment/v1/message.proto)
- [proto/internal/temporal/server/api/persistence/v1/task_queues.proto](proto/internal/temporal/server/api/persistence/v1/task_queues.proto)
- [service/frontend/http_api_server.go](service/frontend/http_api_server.go)
- [service/matching/version_sets.go](service/matching/version_sets.go)
- [service/matching/version_sets_merge.go](service/matching/version_sets_merge.go)
- [service/matching/version_sets_merge_test.go](service/matching/version_sets_merge_test.go)
- [service/matching/version_sets_test.go](service/matching/version_sets_test.go)
- [service/worker/scanner/executor/executor_test.go](service/worker/scanner/executor/executor_test.go)
- [service/worker/workerdeployment/activities.go](service/worker/workerdeployment/activities.go)
- [service/worker/workerdeployment/activities_test.go](service/worker/workerdeployment/activities_test.go)
- [service/worker/workerdeployment/client.go](service/worker/workerdeployment/client.go)
- [service/worker/workerdeployment/fx.go](service/worker/workerdeployment/fx.go)
- [service/worker/workerdeployment/util.go](service/worker/workerdeployment/util.go)
- [service/worker/workerdeployment/version_activities.go](service/worker/workerdeployment/version_activities.go)
- [service/worker/workerdeployment/version_workflow.go](service/worker/workerdeployment/version_workflow.go)
- [service/worker/workerdeployment/version_workflow_test.go](service/worker/workerdeployment/version_workflow_test.go)
- [service/worker/workerdeployment/workflow.go](service/worker/workerdeployment/workflow.go)
- [service/worker/workerdeployment/workflow_test.go](service/worker/workerdeployment/workflow_test.go)
- [tests/child_workflow_test.go](tests/child_workflow_test.go)
- [tests/continue_as_new_test.go](tests/continue_as_new_test.go)
- [tests/cron_test.go](tests/cron_test.go)
- [tests/http_api_test.go](tests/http_api_test.go)
- [tests/max_buffered_event_test.go](tests/max_buffered_event_test.go)
- [tests/versioning_3_test.go](tests/versioning_3_test.go)
- [tests/versioning_test.go](tests/versioning_test.go)
- [tests/worker_deployment_test.go](tests/worker_deployment_test.go)
- [tests/worker_deployment_version_test.go](tests/worker_deployment_version_test.go)
- [tests/workflow_test.go](tests/workflow_test.go)

</details>



Worker Versioning enables controlled rollouts of worker code changes by routing workflow and activity tasks to specific worker versions. This system allows operators to deploy new worker versions gradually, redirect existing workflows to newer versions, and maintain task queue compatibility across different worker builds.

## Purpose and Scope

Worker Versioning provides a progressive evolution of APIs for managing worker versions in the Temporal system, currently at three generations:

1. **Version Sets (V1):** Groups of compatible build IDs.
2. **Build ID-based (V2):** Management via independent build IDs with assignment and redirect rules.
3. **Deployments (V3):** Deployment series comprising multiple build ID versions, orchestrated by system workflows.

This page focuses on the **V3 Deployment system**, detailing the internal system workflows (`WorkerDeploymentWorkflow`, `WorkerDeploymentVersionWorkflow`), the client interface (`workerdeployment.Client`), routing configuration, version state management including current/ramping versions and drainage, and related version sets.

> A **LEAF page**: it contains no child pages and dives fully into technical detail.

Sources: [service/worker/workerdeployment/workflow.go:68-89](), [service/worker/workerdeployment/version_workflow.go:76-99]()

---

## Core Entities and Identifiers

### Worker Deployment Version

A worker deployment version is identified by the unique combination of:

- `deployment_name`: the deployment series (e.g., "production").
- `build_id`: unique build identifier within the series.

This is represented by the protobuf message:

```go
type WorkerDeploymentVersion struct {
	DeploymentName string // Name of the deployment series
	BuildId        string // Unique BuildID within the deployment series
}
```

The two together form the primary key for versioning operations and routing.

Sources: [api/deployment/v1/message.pb.go:30-41]()

---

### Search Attributes

To optimize workflow visibility and task routing, the system annotates workflows with search attributes based on versioning:

| Prefix     | Description                                                  | Code Reference                        |
|------------|--------------------------------------------------------------|-------------------------------------|
| `pinned:`  | Indicates workflows pinned to a specific version.            | [common/worker_versioning/worker_versioning.go:102-108]() |
| `assigned:`| Workflows currently assigned to a particular build ID.       | [common/worker_versioning/worker_versioning.go:111-113]() |
| `versioned:`| Workflows that use versioning for this build ID.             | [common/worker_versioning/worker_versioning.go:122-124]() |
| `unversioned`| Sentinel marking workflows that do not use any versioning.  | [common/worker_versioning/worker_versioning.go:41-42]() |

These values help the matching and visibility subsystems in distributing tasks and queries appropriately according to the worker versions.

Sources: [common/worker_versioning/worker_versioning.go:34-42](), [common/worker_versioning/worker_versioning.go:102-130]()

---

## System Architecture

The worker versioning deployment system is built on two primary system workflows plus a dedicated client interface that orchestrates communication and routing state:

- **WorkerDeploymentWorkflow**: one instance per deployment series (e.g., "production").
- **WorkerDeploymentVersionWorkflow**: one instance for each build ID version in a deployment.
- **workerdeployment.Client**: used by Frontend and Matching services to interact with deployment workflows.

### Code Entity Space Bridge

```mermaid
graph TD
    subgraph "Worker Service (System Workflows)"
        WDW["WorkerDeploymentWorkflow<br/>service/worker/workerdeployment/workflow.go:68-89"]
        WDVW["WorkerDeploymentVersionWorkflow<br/>service/worker/workerdeployment/version_workflow.go:76-99"]
    end

    subgraph "Matching Service"
        TQP["taskQueuePartitionManagerImpl<br/>service/matching/task_queue_partition_manager.go"]
        UDM["userDataManager<br/>service/matching/user_data_manager.go"]
    end

    Client["workerdeployment.Client<br/>service/worker/workerdeployment/client.go:45-210"] -->|Signal/Update| WDW
    WDW -->|Signal/Update| WDVW
    WDVW -->|Activity: SyncVersionState / RegisterWorkerInVersion| UDM

    TQP -->|RegisterTaskQueueWorker| Client
    Client -->|Update: RegisterWorkerInVersion| WDVW
```

This architecture highlights how Frontend and Matching services communicate with the deployment workflows using the Client interface; the workflows internally maintain and propagate the routing and versioning state.

Sources: [service/worker/workerdeployment/workflow.go:68-89](), [service/worker/workerdeployment/version_workflow.go:76-99](), [service/worker/workerdeployment/client.go:45-210]()

---

## Worker Deployment Workflow

The **WorkerDeploymentWorkflow** manages the lifecycle of a deployment series. It maintains routing data and coordinates version workflows.

### Workflow State

The workflow holds a state protobuf:

- **Versions:** Map of version strings to `WorkerDeploymentVersionSummary` data[service/worker/workerdeployment/workflow.go:168-170]()
- **RoutingConfig:** Contains current and ramping version info defining routing policy [api/deployment/v1/message.pb.go:90-115]()
- **PropagatingRevisions:** Tracks inflight updates for consistency [service/worker/workerdeployment/workflow.go:171-175]()

### Key Update Operations

- **SetCurrentVersion**: Updates the deployment's current version in the routing config, controlling the main worker version serving traffic. Implemented by signaling the workflow update `SetCurrentVersion` [service/worker/workerdeployment/client.go:86-95]().
- **SetRampingVersion**: Starts or updates a ramping rollout for a new version, defining the fraction of traffic to send to it [service/worker/workerdeployment/client.go:119-129]().
- **SyncVersionWorkflowFromWorkerDeployment**: Synchronizes routing and state from the deployment workflow to individual version workflows, typically after changes [service/worker/workerdeployment/client.go:175-182]().

Sources: [service/worker/workerdeployment/workflow.go:40-61](), [service/worker/workerdeployment/workflow.go:145-178](), [service/worker/workerdeployment/util.go:53-54]()

---

## Worker Deployment Version Workflow

The **WorkerDeploymentVersionWorkflow** manages an individual build ID version's lifecycle within a deployment series.

### Status Model

The version workflow transitions through these states:

| Status             | Description                                    | Code Reference                             |
|--------------------|------------------------------------------------|--------------------------------------------|
| `INACTIVE`         | Created, no active task assignments.           | [tests/worker_deployment_version_test.go:158]() |
| `CURRENT` or `RAMPING` | Actively receiving workflow tasks.             | [api/deployment/v1/message.pb.go:101-110]() |
| `DRAINING`         | No longer current/ramping, draining open workflows. | [service/worker/workerdeployment/version_workflow.go:73-75]() |
| `DRAINED`          | Fully drained, no open workflows assigned.     | [service/worker/workerdeployment/version_workflow.go:144-146]() |

### Drainage Management

- The workflow periodically checks drainage status using the `GetVersionDrainageStatus` activity [service/worker/workerdeployment/client.go:186-189]().
- Drainage status depends on querying visibility to detect open workflows for the build ID (`WorkflowsExistForBuildId`) [common/worker_versioning/worker_versioning.go:156-160]().

Once no open workflows remain referencing the version, it transitions to `DRAINED`.

Sources: [service/worker/workerdeployment/version_workflow.go:76-82](), [service/worker/workerdeployment/version_workflow.go:120-148](), [common/worker_versioning/worker_versioning.go:150-160]()

---

## Client Interface

The `workerdeployment.Client` interface is the main programmatic API used by Frontend and Matching services to manage worker deployment state and routing.

| Function                           | Code Location                                 | Purpose                                                            |
|----------------------------------|-----------------------------------------------|--------------------------------------------------------------------|
| `RegisterTaskQueueWorker`         | [service/worker/workerdeployment/client.go:46-53]() | Registers poller's task queue with a deployment version.           |
| `DescribeVersion`                 | [service/worker/workerdeployment/client.go:55-61]() | Describes a specific worker deployment version.                    |
| `DescribeWorkerDeployment`        | [service/worker/workerdeployment/client.go:62-67]() | Describes the deployment series with versions.                     |
| `CreateWorkerDeployment`          | [service/worker/workerdeployment/client.go:68-74]() | Creates a new deployment series.                                   |
| `CreateWorkerDeploymentVersion`   | [service/worker/workerdeployment/client.go:75-85]() | Adds a new build ID version to a deployment.                      |
| `SetCurrentVersion`               | [service/worker/workerdeployment/client.go:86-95]() | Sets the current version in a deployment.                         |
| `SetRampingVersion`               | [service/worker/workerdeployment/client.go:119-129]() | Sets ramping version and ramp percentage for rollout.            |
| `SyncVersionWorkflowFromWorkerDeployment` | [service/worker/workerdeployment/client.go:175-182]() | Syncs version workflow state from deployment workflow.         |
| `GetVersionDrainageStatus`       | [service/worker/workerdeployment/client.go:186-189]() | Queries the drainage status of a version (internal activity).     |
| `DeleteWorkerDeploymentVersion`  | [service/worker/workerdeployment/client.go:104-110]() | Deletes a build ID version, optionally skipping drainage.         |

The interface supports various other operations for metadata updates, compute config changes, and internal signaling between workflows.

Sources: [service/worker/workerdeployment/client.go:45-210]()

---

## Data Flow: Version Registration and Task Queue Polling

This sequence diagram illustrates the flow when a worker polls a task queue with deployment/worker version options:

```mermaid
sequenceDiagram
    participant SDKWorker as Worker (SDK)
    participant Frontend as Frontend (workflowHandler)
    participant Matching as Matching (taskQueuePartitionManager)
    participant Client as workerdeployment.Client
    participant VersionWF as VersionWorkflow (system)

    SDKWorker->>Frontend: PollWorkflowTaskQueue(with DeploymentOptions)
    Frontend->>Matching: Forward PollWorkflowTaskQueue(request)
    Matching->>Matching: Check UserData for registered versions
    alt Version not in UserData
        Matching->>Client: RegisterTaskQueueWorker(namespaceEntry, deploymentName, buildId, taskQueueName...)
        Client->>VersionWF: RegisterWorkerInVersion(args)
        VersionWF->>VersionWF: Update Version State with TaskQueue registration
        VersionWF->>Matching: SyncDeploymentVersionData(activity) for UserData entry
    end
```

Upon workers polling and declaring a version, the matching service registers the worker's task queue with the deployment version via the client interface. This triggers updates in the version workflow, which in turn synchronizes user data in matching to allow version-aware dispatch.

Sources: [service/worker/workerdeployment/client.go:46-53](), [service/worker/workerdeployment/version_workflow.go:120-148](), [tests/worker_deployment_test.go:75-90]()

---

## Routing and Ramping Configuration

The routing of workflow and activity tasks to worker versions is coordinated via a `RoutingConfig` data structure.

### Current and Ramping Versions

- **Current Version**: The deployment's main version that receives the majority of traffic.
- **Ramping Version**: A secondary version that gradually receives a fraction of traffic during a controlled rollout.
- **Ramp Percentage**: A float value (0 to 100) specifying the amount of traffic to the ramping version.

The config tracks relevant timestamps like when the version became current or ramping, enabling fine-grained rollout control and safe version transitions.

### Revision Numbers to Avoid Stale Writes

The deployment version data includes:

- A `revision_number` monotonically incremented on version data changes.
- Matching's user data persistence layer applies updates only if the contained revision number is greater than the stored one.

This version revision mechanism prevents stale async propagation updates from overwriting fresher version routing data during concurrent deployment operations.

Sources: [api/deployment/v1/message.pb.go:90-115](), [proto/internal/temporal/server/api/deployment/v1/message.proto:56-71]()

---

## Version Sets in Matching Service (Background)

While this page focuses on Deployments (V3), the matching service also maintains **version sets** data structures to represent compatible groups of build IDs for dispatch routing. These version sets underpin routing decisions and task queue assignments inside matching.

The version set merges, intersections, and routing config conversions form the basis of how tasks are matched respecting versioning rules.

Sources: [service/matching/version_sets.go](), [service/matching/version_sets_merge.go]()

---

# Summary

The worker versioning and deployment mechanism enables Temporal to safely and gradually roll out new worker software versions by:

- Defining deployment series and build ID versions.
- Managing routing configs that control traffic fractions per version.
- Employing system workflows (`WorkerDeploymentWorkflow` and `WorkerDeploymentVersionWorkflow`) for stateful version lifecycle and drainage.
- Using a rich client interface (`workerdeployment.Client`) to mediate workflow signaling, version registration, and data sync.
- Coordinating with matching to route tasks dynamically using version sets and versioned search attributes.

This architecture safely manages traffic shifting to new code with backward compatibility and graceful drainage of old workers.

---

# References

- [WorkerDeploymentWorkflow implementation](service/worker/workerdeployment/workflow.go:68-89)
- [WorkerDeploymentVersionWorkflow implementation](service/worker/workerdeployment/version_workflow.go:76-99)
- [workerdeployment.Client interface](service/worker/workerdeployment/client.go:45-210)
- [Versioning and search attributes](common/worker_versioning/worker_versioning.go)
- [Deployment protobuf message definitions](api/deployment/v1/message.pb.go)

---

*This concludes the 4.2 "Worker Versioning and Deployment" documentation page.*

---

# Page: Task Dispatch and Matching

# Task Dispatch and Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/matching/backlog_manager.go](service/matching/backlog_manager.go)
- [service/matching/backlog_manager_test.go](service/matching/backlog_manager_test.go)
- [service/matching/db.go](service/matching/db.go)
- [service/matching/fair_backlog_manager.go](service/matching/fair_backlog_manager.go)
- [service/matching/fair_task_reader.go](service/matching/fair_task_reader.go)
- [service/matching/fair_task_writer.go](service/matching/fair_task_writer.go)
- [service/matching/fairness_util.go](service/matching/fairness_util.go)
- [service/matching/fairness_util_test.go](service/matching/fairness_util_test.go)
- [service/matching/forwarder.go](service/matching/forwarder.go)
- [service/matching/forwarder_test.go](service/matching/forwarder_test.go)
- [service/matching/matcher.go](service/matching/matcher.go)
- [service/matching/matcher_data.go](service/matching/matcher_data.go)
- [service/matching/matcher_data_test.go](service/matching/matcher_data_test.go)
- [service/matching/matcher_test.go](service/matching/matcher_test.go)
- [service/matching/metrics_util.go](service/matching/metrics_util.go)
- [service/matching/metrics_util_test.go](service/matching/metrics_util_test.go)
- [service/matching/pri_backlog_manager.go](service/matching/pri_backlog_manager.go)
- [service/matching/pri_forwarder.go](service/matching/pri_forwarder.go)
- [service/matching/pri_matcher.go](service/matching/pri_matcher.go)
- [service/matching/pri_task_reader.go](service/matching/pri_task_reader.go)
- [service/matching/pri_task_writer.go](service/matching/pri_task_writer.go)
- [service/matching/ratelimit_manager.go](service/matching/ratelimit_manager.go)
- [service/matching/ratelimit_manager_test.go](service/matching/ratelimit_manager_test.go)
- [service/matching/task.go](service/matching/task.go)
- [service/matching/task_reader.go](service/matching/task_reader.go)
- [service/matching/task_writer.go](service/matching/task_writer.go)
- [service/matching/workers/registry.go](service/matching/workers/registry.go)
- [service/matching/workers/registry_impl.go](service/matching/workers/registry_impl.go)
- [service/matching/workers/registry_impl_test.go](service/matching/workers/registry_impl_test.go)
- [service/matching/workers/registry_test.go](service/matching/workers/registry_test.go)
- [service/matching/workers/worker_metrics_emitter.go](service/matching/workers/worker_metrics_emitter.go)
- [service/matching/workers/worker_metrics_emitter_test.go](service/matching/workers/worker_metrics_emitter_test.go)
- [tests/priority_fairness_test.go](tests/priority_fairness_test.go)
- [tests/task_queue_test.go](tests/task_queue_test.go)
- [tests/worker_registry_test.go](tests/worker_registry_test.go)

</details>



This page covers how the Matching Service dispatches tasks to workers: synchronous matching via `TrySyncMatch`, backlog persistence, priority/fairness backlog managers, rate limiter manager, worker registry, and partition scaling.

For task queue architecture and partitioning, see page 4.1. For worker versioning and build ID routing, see page 4.2.

---

## Overview

Task dispatch and matching is the core function of the Matching Service, primarily implemented in `matchingEngineImpl` [service/matching/matching_engine.go:143-167](). The Matching Service pairs tasks generated from History with available workers while respecting priorities, versioning constraints, fairness, and rate limits.

**Entry Points**:
- History calls `AddWorkflowTask()` or `AddActivityTask()` to enqueue new tasks [service/matching/matching_engine.go:558-600](), [service/matching/matching_engine.go:603-640]().
- Workers call `PollWorkflowTaskQueue()` or `PollActivityTaskQueue()` to retrieve tasks [service/matching/matching_engine.go:643-827]().

**Dispatch Modes**:
- **Synchronous Match:** Immediate dispatch to waiting pollers without persistence via `TrySyncMatch()` [service/matching/physical_task_queue_manager.go:693-773]().
- **Asynchronous Match:** Tasks persisted to backlog and later asynchronously read by task readers.
- **Forwarded Match:** Tasks and pollers can be forwarded across task queue partitions via the `Forwarder` component [service/matching/forwarder.go:24-60]().

---

## Dispatch Paths

### Synchronous Dispatch (Sync Match)

When a new task arrives, the Matching Service attempts an immediate dispatch if a poller is waiting, skipping persistence. This is handled by `physicalTaskQueueManagerImpl.TrySyncMatch()` [service/matching/physical_task_queue_manager.go:693-773]().

#### Key Conditions for Sync Match

1. A poller is waiting in `matcherData.pollers` [service/matching/matcher_data.go:212-218]().
2. The poller is compatible with the task according to `isTaskValidForPoller()` [service/matching/pri_matcher.go:381-521]().
3. The backlog is negligible, checked by `isBacklogNegligible()` [service/matching/matcher.go:109-116]().
4. A rate limit token is available, enforced by the `rateLimitManager`.

#### Flow

```plaintext
TrySyncMatch()
  → priTaskMatcher.Offer()
    → matcherData.MatchTaskImmediately()
      → matchWaitingTaskAndPoller()
        → waitableMatchResult.wake(task) to unblock poller
```

The above flow ensures minimal latency for tasks when workers are immediately available.

---

### Asynchronous Dispatch (Backlog Persistence)

If synchronous matching is not possible, tasks are persisted to durable storage and later retrieved.

#### Persistence Flow

- The matcher calls `SpoolTask()` which delegates to the backlog manager's `SpoolTask()` [service/matching/pri_backlog_manager.go:238-245]().
- The backlog manager writes tasks asynchronously via `priTaskWriter.appendTask()` to the persistence store [service/matching/pri_task_writer.go:122-207]().
- Tasks are allocated IDs in blocks using the current `rangeID` from the task queue DB [service/matching/db.go:111-115]().

#### Retrieval Flow

- The pri task reader (`pri_task_reader.go`) continuously fetches batches via `getTaskBatch()` [service/matching/pri_task_reader.go:145-268]().
- Tasks are loaded from persistence with `store.GetTasks()` calls.
- Loaded tasks are added to the in-memory matcher via `AddTask()`, which calls `matcherData.EnqueueTaskNoWait()` to insert into a priority-ordered btree [service/matching/matcher_data.go:180-210]().

This async model decouples task arrival from dispatch, allowing efficient bulk loading and delayed matching.

---

### Forwarding

For partitioned task queues, tasks or poll requests may be forwarded between partitions to balance load or handle hierarchical queues. The `Forwarder` component manages sends/receives of forwarded API calls including tasks and queries using per-partition clients [service/matching/forwarder.go:24-60]().

---

## Matching Algorithms

### Priority Matcher

The `priTaskMatcher` matches tasks to pollers respecting priority levels and other constraints [service/matching/pri_matcher.go:28-47]().

#### Data Structures

- **pollerList**: Intrusive doubly-linked FIFO list tracking waiting pollers, ordered so local pollers are preferred over forwarders [service/matching/matcher_data.go:71-125]().
- **taskBTree**: B-tree storing `internalTask` objects ordered by `effectivePriority` and secondary `fairLevel` keys [service/matching/matcher_data.go:128-152]().

#### Matching Process

A background goroutine `matchWaitingTaskAndPoller()` loops matching the highest priority tasks to the first suitable pollers. Poller compatibility is checked with `isTaskValidForPoller()` [service/matching/pri_matcher.go:381-521](). On match, poller's waitable is unblocked.

The `effectivePriority` is calculated by multiplying explicit priorities by a factor (10) to allow slotting intermediate priorities, with special high value `pollForwarderPriority` (1 million) reserved for poll forwarders.

---

### Fairness Matcher

For use cases requiring fairness (preventing starvation per key), `fairTaskReader` and `fairBacklogManager` use a `fairLevel` ordering to schedule tasks equitably across keys (e.g., distinct workflows) [service/matching/fair_task_reader.go:27-68](), [service/matching/matcher_data.go:156-161]().

---

## Rate Limiting

The `rateLimitManager` enforces task dispatch rates on physical queues with tokens refreshed by dynamic config [service/matching/ratelimit_manager.go](). The `TaskMatcher` uses this to block or allow synchronous dispatch, recycling tokens if tasks are later invalidated [service/matching/matcher.go:118-128]().

---

## Worker Registry

The `registryImpl` maintains a live set of workers for a partitioned keyspace, tracking heartbeats and evicting stale workers. It partitions keys into buckets to reduce lock contention and uses a background eviction loop [service/matching/workers/registry_impl.go:57-228]().

---

## Partition Scale Manager

The `scaleManager`, running only on root partitions, manages dynamic partition scaling based on task arrival rates and backlog state. It batches added tasks and persists scale state changes, supporting shadow mode where decisions are logged but not applied [service/matching/scale_manager.go:29-201]().

---

## Task Dispatch Path from History to Persistence/Matcher

```mermaid
graph TB
    subgraph "History Layer"
        HistorySvc["historyservice:<br/>Transfer task"]
    end
    
    subgraph "Matching Engine Layer"
        AddWFT["matchingEngineImpl.<br/>AddWorkflowTask()"]
    end
    
    subgraph "Partition Layer"
        PartAddTask["taskQueuePartitionManagerImpl.<br/>AddTask()"]
    end
    
    subgraph "Physical Queue Layer"
        SyncQ["physicalTaskQueueManagerImpl"]
        TrySync["TrySyncMatch()"]
        PriOffer["priTaskMatcher.Offer()"]
        CheckBacklog{"isBacklogNegligible()"}
        AddWaitTask["matcherData.<br/>EnqueueTaskNoWait()"]
        MatchBg["matchWaitingTaskAndPoller()"]
    end
    
    subgraph "Persistence Layer"
        Spool["SpoolTask()"]
        BLMSpool["priBacklogManagerImpl.<br/>SpoolTask()"]
        WriterAppend["priTaskWriter.<br/>appendTask()"]
        StoreCreate["persistence.TaskManager.<br/>CreateTasks()"]
        ReaderBatch["pri_task_reader.<br/>readBatch()"]
    end
    
    HistorySvc --> AddWFT
    AddWFT --> PartAddTask
    PartAddTask --> SyncQ
    SyncQ --> TrySync
    TrySync --> PriOffer
    PriOffer --> CheckBacklog
    CheckBacklog -->|Yes| AddWaitTask
    AddWaitTask --> MatchBg
    
    CheckBacklog -->|No| Spool
    Spool --> BLMSpool
    BLMSpool --> WriterAppend
    WriterAppend --> StoreCreate
    StoreCreate --> ReaderBatch
    ReaderBatch --> AddWaitTask
```

---

## Poller Life-cycle and Matcher Interaction

```mermaid
graph TB
    subgraph "Worker SDK"
        WorkerSDK["Worker SDK:<br/>PollWorkflowTaskQueue"]
    end
    
    subgraph "Matching Handler"
        EngPollWFT["matchingEngineImpl.<br/>PollWorkflowTaskQueue()"]
    end
    
    subgraph "Physical Queue"
        PhysPoll["physicalTaskQueueManagerImpl.<br/>PollTask()"]
        MatcherPoll["priTaskMatcher.Poll()"]
    end
    
    subgraph "Matcher Data"
        AddWP["matcherData.<br/>EnqueuePollerAndWait()"]
        WaitReady["Block on<br/>waitable.ready()"]
        WakeP["waitable.wake(task)"]
    end
    
    WorkerSDK --> EngPollWFT
    EngPollWFT --> PhysPoll
    PhysPoll --> MatcherPoll
    MatcherPoll --> AddWP
    AddWP --> WaitReady
    WakeP --> WorkerSDK
```

---

## Summary Table of Key Components

| Component                 | Role                                                       | Key Files & Lines                          |
|---------------------------|------------------------------------------------------------|-------------------------------------------|
| `matchingEngineImpl`       | Task lifecycle RPC handler; routes add and poll requests   | [matching_engine.go:143-167]               |
| `physicalTaskQueueManager`| Manages physical task queue dispatch and persistence       | [physical_task_queue_manager.go:400-800]  |
| `priTaskMatcher`           | Priority-based matcher coordinating poller and task matching | [pri_matcher.go:28-118]                     |
| `matcherData`              | Core synchronized matcher data structure                    | [matcher_data.go:1-393]                     |
| `BacklogManager`           | Manages persistence-backed task queue backlog              | [backlog_manager.go], [pri_backlog_manager.go] |
| `RateLimitManager`         | Enforces dispatch rate limits                               | [ratelimit_manager.go]                     |
| `Forwarder`                | Forwards tasks and polls between partitions                 | [forwarder.go]                             |
| `registryImpl`             | Tracks live worker heartbeats and evicts stale entries      | [workers/registry_impl.go:57-228]          |
| `scaleManager`             | Manages dynamic scaling of task queue partitions            | [scale_manager.go:29-201]                  |

---

Sources:

- [service/matching/matching_engine.go:143-167]()
- [service/matching/physical_task_queue_manager.go:400-800]()
- [service/matching/pri_matcher.go:28-118]()
- [service/matching/matcher_data.go:1-393]()
- [service/matching/pri_backlog_manager.go:238-245]()
- [service/matching/pri_task_writer.go:122-207]()
- [service/matching/pri_task_reader.go:145-355]()
- [service/matching/db.go:111-115]()
- [service/matching/forwarder.go:24-60]()
- [service/matching/ratelimit_manager.go]()
- [service/matching/workers/registry_impl.go:57-228]()
- [service/matching/scale_manager.go:29-201]()

---

# Page: Worker Service

# Worker Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/collection/concurrent_tx_map.go](common/collection/concurrent_tx_map.go)
- [common/tasks/execution_queue_scheduler_test.go](common/tasks/execution_queue_scheduler_test.go)
- [service/matching/task_gc.go](service/matching/task_gc.go)
- [service/worker/parentclosepolicy/client.go](service/worker/parentclosepolicy/client.go)
- [service/worker/parentclosepolicy/client_mock.go](service/worker/parentclosepolicy/client_mock.go)
- [service/worker/parentclosepolicy/processor.go](service/worker/parentclosepolicy/processor.go)
- [service/worker/parentclosepolicy/workflow.go](service/worker/parentclosepolicy/workflow.go)
- [service/worker/parentclosepolicy/workflow_test.go](service/worker/parentclosepolicy/workflow_test.go)
- [service/worker/scanner/executions/mutable_state_validator.go](service/worker/scanner/executions/mutable_state_validator.go)
- [service/worker/scanner/executions/scavenger.go](service/worker/scanner/executions/scavenger.go)
- [service/worker/scanner/executions/task.go](service/worker/scanner/executions/task.go)
- [service/worker/scanner/executor/executor.go](service/worker/scanner/executor/executor.go)
- [service/worker/scanner/scanner.go](service/worker/scanner/scanner.go)
- [service/worker/scanner/scanner_test.go](service/worker/scanner/scanner_test.go)
- [service/worker/scanner/scheduleinvariants/invariants.go](service/worker/scanner/scheduleinvariants/invariants.go)
- [service/worker/scanner/scheduleinvariants/invariants_test.go](service/worker/scanner/scheduleinvariants/invariants_test.go)
- [service/worker/scanner/scheduleinvariants/workflows.go](service/worker/scanner/scheduleinvariants/workflows.go)
- [service/worker/scanner/taskqueue/scavenger.go](service/worker/scanner/taskqueue/scavenger.go)
- [service/worker/scanner/workflow.go](service/worker/scanner/workflow.go)
- [service/worker/worker.go](service/worker/worker.go)

</details>



The Worker Service (`service/worker`) is the Temporal server component responsible for executing internal, platform-level workflows and activities. These internal workflows handle essential background operations that the Temporal cluster requires for its management and maintenance. This includes batch workflow operations, scheduled workflow management, history archival, namespace cleanup, parent-close policy enforcement, and validation scans. The implementations use the Temporal Go SDK, running against the cluster's own Frontend Service as the entry point to dispatch workflows and activities.

This page provides a high-level overview of the Worker Service's architecture, its lifecycle, and key responsibilities, as well as how it uses Uber FX for dependency injection and component initialization. For detailed technical explanations of each subsystem, refer to the child pages:

- [Batch Operations](#5.1)
- [Scheduler Workflow](#5.2)
- [Archiver](#5.3)
- [Scanner and Namespace Management](#5.4)

---

## Role and Responsibilities

The Worker Service acts as the server’s internal worker process, distinct from user-facing external Temporal workers. It polls internal system task queues, particularly in the `temporal-system` namespace and system queues scoped per namespace, to execute workflows and activities that orchestrate Temporal’s platform-level features.

### Core subsystems run by the Worker Service include:

| Subsystem                | Description                                                                                                     |
|--------------------------|-----------------------------------------------------------------------------------------------------------------|
| **Batcher**              | Executes bulk operations (terminate, cancel, signal, delete, reset) on large sets of workflow executions.       |
| **Scheduler**            | Manages the time-based scheduling engine that triggers workflows on a schedule and enforces overlap policies.   |
| **Delete Namespace**     | Workflow-managed deletion of namespaces and all their executions and metadata to safely remove a namespace.     |
| **Scanner**              | Background subsystems that perform scrubbing and cleanup, such as scanning task queues, executions, history branches, and build IDs. |
| **Parent Close Policy**  | Processes parent-child workflow lifecycle policies, enforcing actions like cascading termination or cancellation. |
| **Replicator**           | Applies replication tasks (e.g., for multi-cluster synchronization) using namespace replication task executor.   |
| **Worker Deployment**    | System workflows that manage worker version deployments and rollouts.                                           |
| **DLQ Worker**           | Processes tasks from the dead-letter queue (failed or expired tasks).                                           |
| **Migration**            | Internal migration workflows for schema or data updates.                                                       |

The Worker Service does not expose APIs externally. Instead, it polls system task queues via Temporal SDK clients created internally. This allows the server to run critical management workflows in a fault-tolerant, scalable manner.

Sources: [service/worker/service.go:42-60](), [service/worker/fx.go:47-58]()

---

## FX Initialization

The Worker Service is constructed entirely with the Uber FX dependency injection framework, enabling modular, reliable component wiring and lifecycle management.

### Composition of the Worker Service FX module:

```mermaid
graph TD
    M["worker.Module"]
    M --> A["migration.Module"]
    M --> B["resource.Module"]
    M --> C["deletenamespace.Module"]
    M --> D["chasmscheduler.Module"]
    M --> D2["callback.Module"]
    M --> D3["scheduler.Module"]
    M --> E["batcher.Module"]
    M --> F["workerdeployment.Module"]
    M --> G["wcicomponent.Module"]
    M --> H["dlq.Module"]
    M --> I["dummy.Module"]
    M --> J["fx.Provide(schedulerpb.NewSchedulerServiceLayeredClient)"]
    M --> K["fx.Provide(NewService)"]
    M --> L["fx.Provide(NewWorkerManager)"]
    M --> N["fx.Provide(PerNamespaceWorkerManagerProvider)"]
    M --> O["fx.Invoke(ServiceLifetimeHooks)"]
```

- Each subsystem registers its workflows and activities as "WorkerComponents" with the dependency graph.
- `NewWorkerManager` initializes the core WorkerManager which manages all system-level workers.
- `PerNamespaceWorkerManagerProvider` provides management for workers scoped per namespace.
- The `ServiceLifetimeHooks` set up startup and shutdown lifecycle hooks to start/stop components.

Sources: [service/worker/fx.go:47-113]()

---

## Service Struct and Lifecycle

The main `Service` struct contains all dependencies and runtime state:

```mermaid
classDiagram
    class Service {
        +log.Logger logger
        +cluster.Metadata clusterMetadata
        +client.Bean clientBean
        +membership.Monitor membershipMonitor
        +persistence.ExecutionManager executionManager
        +persistence.TaskManager taskManager
        +namespace.Registry namespaceRegistry
        +manager.VisibilityManager visibilityManager
        +sdk.ClientFactory sdkClientFactory
        +Config config
        +workerManager workerManager
        +PerNamespaceWorkerManager perNamespaceWorkerManager
        +scanner.Scanner scanner
        +matchingservice.MatchingServiceClient matchingClient
        +nsreplication.TaskExecutor namespaceReplicationTaskExecutor
        +grpc.Server server
        +health.Server healthServer
    }
```

### Startup Procedure

1. The `Service.Start()` method creates or verifies the `system` namespace, ensuring system workflows can run.
2. It starts the membership monitor for service discovery and cluster membership.
3. The `workerManager` and `perNamespaceWorkerManager` start the internal Temporal SDK workers for various components.
4. Health server is enabled for readiness checks.
5. Finally, the gRPC server starts, mainly for health and reflection.

```mermaid
sequenceDiagram
    participant S as "Service"
    participant M as "membership.Monitor"
    participant WM as "worker.workerManager"
    participant PNW as "worker.PerNamespaceWorkerManager"
    participant H as "health.Server"
    participant G as "grpc.Server"

    Note over S: fx.Invoke(ServiceLifetimeHooks)
    S->>M: Start()
    S->>WM: Start()
    S->>PNW: Start()
    S->>H: SetServingStatus("temporal.api.workflowservice.v1.WorkerService", SERVING)
    S->>G: Serve(grpcListener)
```

Sources: [service/worker/service.go:37,45-77](), [service/worker/fx.go:197-199]()

---

## Worker Management Architecture

The Worker Service manages SDK workers through two key layers:

```mermaid
graph TD
    subgraph "Worker Management"
        WM["worker.workerManager"]
        PNW["worker.PerNamespaceWorkerManager"]
    end

    subgraph "System Workers (global)"
        WM --> BA["batcher.Module"]
        WM --> SC["scheduler.Module"]
        WM --> DN["deletenamespace.Module"]
        WM --> WD["workerdeployment.Module"]
        WM --> DL["dlq.Module"]
        WM --> MG["migration.Module"]
    end

    subgraph "Per-Namespace Workers"
        PNW --> NS1["namespace-1 worker"]
        PNW --> NS2["namespace-2 worker"]
    end

    PNW --> REG["namespace.Registry"]
    PNW --> SDK["sdk.ClientFactory"]
```

- **workerManager**: Runs a singleton set of SDK workers for core system internal workflows (batcher, scheduler, namespace deletion, migration, etc). Components implement the `WorkerComponent` interface and each registers their workflows and activities [service/worker/common/interface.go:12-25]().

- **PerNamespaceWorkerManager**: Dynamically manages one or more SDK workers per active namespace, primarily for isolated and rate-limited workflows scoped to individual namespaces. It listens for namespace state changes and starts/stops workers accordingly [service/worker/pernamespaceworker.go:44-66,153]().

This separation allows isolation of per-namespace workloads from global platform workflows.

Sources: [service/worker/fx.go:110-111](), [service/worker/service.go:67-68](), [service/worker/pernamespaceworker.go:44-66](), [service/worker/common/interface.go:12-25]()

---

## Subsystem Components Overview

### Batch Operations (Batcher)

The batcher subsystem executes bulk workflow operations such as terminating, cancelling, signaling, deleting, or resetting many workflows in a batch process. It implements workflows and activities to manage lifecycle and rate limiting for operational efficiency.

For full details, see [Batch Operations](#5.1).

Sources: [service/worker/fx.go:54](), [service/worker/service.go:92-94]()

### Scheduler Workflow

The scheduler subsystem provides time-based workflow scheduling with triggers, buffered workflow starts, overlap policies, and associated activities. It orchestrates workflow generators, invokers, and the backfiller for scheduling and retry.

For full details, see [Scheduler Workflow](#5.2).

Sources: [service/worker/fx.go:53]()

### Archiver

The archiver subsystem manages history archival via a workflow, pump, and handler components. It uses an archival queue factory to efficiently juggle transfer of history events to cold storage.

For full details, see [Archiver](#5.3).

Sources: [service/worker/fx.go:55]()

### Scanner and Namespace Management

The Scanner subsystem implements background scrubbing tasks that scan over task queues, executions, history branches, and build IDs. It includes:

- **TaskQueue Scanner**: Scans and cleans abandoned or invalid task queues
- **History Scanner**: Identifies corrupted or stale branch history data
- **Executions Scanner**: Validates workflow execution records
- **BuildId Scavenger**: Cleans up builds IDs for worker versioning
- **Schedule-Invariants Scanner**: Enforces scheduling consistency via CHASM schedules
- **Namespace Management Workflows**: Includes DeleteNamespace and other system workflows.

For full details, see [Scanner and Namespace Management](#5.4).

Sources: [service/worker/scanner/scanner.go:32-154](), [service/worker/scanner/workflow.go:18-194]()

---

## Internal Worker Manager Implementation

The internal `workerManager` maintains the list of SDK workers for core subsystems. It:

- Creates a default SDK worker on the `temporal-system` namespace's default task queue (`primitives.DefaultWorkerTaskQueue`).
- For each registered Worker Component, it registers their workflows and activities.
- Starts dedicated SDK workers for components that require separate workflow or activity workers.
- Manages start and graceful shutdown via atomic states and logging.

This modularity allows distinct internal workflows and activities to be well encapsulated but executed within a shared process context.

Sources: [service/worker/worker.go:18-108]()

---

## SDK Workflows and Activities

Each Worker subsystem implements one or more Temporal workflows and activities, running on the server’s internal task queues. Examples:

- **Scanner Workflows** (`service/worker/scanner/workflow.go`): Implements `TaskQueueScannerWorkflow`, `HistoryScannerWorkflow`, and `ExecutionsScannerWorkflow`, running housekeeping tasks that scan for anomalies and resource cleanup.

- **Parent Close Policy Workflow** (`service/worker/parentclosepolicy/workflow.go`): Receives signals to enforce policies like terminating or cancelling child workflows when parents close.

- **Execution Scavenger Tasks** (`service/worker/scanner/executions/task.go`): Validates mutable state of workflow executions in batches, reporting validation results.

- **Schedule Invariants Activities** (`service/worker/scanner/scheduleinvariants/invariants.go`): Long-running activities that scan for scheduling invariants based on CHASM schedules.

---

## Configuration and Dynamic Config

The Worker Service uses extensive dynamic configuration (`dynamicconfig` collection) for tuning performance and behavior:

| Config Parameter | Description |
|------------------|--------------|
| `PersistenceMaxQPS` | Maximum QPS limit for calls to persistence layers to avoid overload. |
| `EnableBatcher` | Flag to enable or disable the batcher subsystem globally. |
| `BatcherRPS` | Per-namespace rate limit for batch operations (e.g., terminate/cancel/signals). |
| `EnableParentClosePolicyWorker` | Enable processing workflows enforcing parent close policies. |
| `PerNamespaceWorkerCount` | Number of SDK workers instantiated per namespace for that scope. |
| Throttled logging and visibility store settings | Various parameters to optimize visibility read/write, query conversion, shadow reads, etc. |

Dynamic configuration values allow online tuning without restarts.

Sources: [service/worker/service.go:80-108](), [service/worker/fx.go:149-157]()

---

## Relationship with Other Temporal Services

```mermaid
graph LR
    WS["Worker Service"]
    FS["Frontend Service"]
    HS["History Service"]
    MS["Matching Service"]
    DB[("Persistence")]

    WS -- "SDK Polls" --> FS
    WS -- "RPC (HistoryClient)" --> HS
    WS -- "RPC (MatchingClient)" --> MS
    WS -- "Direct Read/Write" --> DB
```

- The Worker Service polls the Frontend Service task queues using Temporal Go SDK system clients.
- It communicates with the History and Matching services via RPC clients for query and task dispatch.
- For persistence, it performs direct database reads and writes where appropriate.
- The Worker Service does not provide external APIs but acts as an internal execution engine.

Sources: [service/worker/service.go:45-77](), [service/worker/fx.go:60-81](), [common/sdk/factory.go:91-118]()

---

# Summary

The Worker Service is an essential internal Temporal component running system-level workflows and background activities. It leverages the Temporal SDK within the server process to orchestrate subsystems responsible for batch processing, scheduling, archival, scanning, and namespace lifecycle management. Managed via Uber FX with a modular worker component architecture, it ensures internal Temporal management operations run reliably and scalably alongside user-facing workflows.

---

## Child Pages

- 5.1 Batch Operations
- 5.2 Scheduler Workflow
- 5.3 Archiver
- 5.4 Scanner and Namespace Management

---

# Diagrams: Mapping Natural Language Subsystems to Code Entities

### Worker Service Subsystem to FX Modules and WorkerManager Components

```mermaid
graph TD
    WS["Worker Service"]
    BA["Batcher subsystem"] 
    SCH["Scheduler subsystem"]
    DNS["DeleteNamespace subsystem"]
    SCN["Scanner subsystem"]
    PCL["ParentClosePolicy subsystem"]
    REP["Replicator subsystem"]
    WD["WorkerDeployment subsystem"]
    DLQ["DLQ subsystem"]
    MG["Migration subsystem"]

    WS --> FX["worker.Module (Uber FX)"]

    FX --> BA["batcher.Module"]
    FX --> SCH["scheduler.Module"]
    FX --> DNS["deletenamespace.Module"]
    FX --> SCN["scanner.Module (implied in scanner package)"]
    FX --> PCL["parentclosepolicy.Module (conceptual)"]
    FX --> REP["nsreplication.TaskExecutor (injection)"]
    FX --> WD["workerdeployment.Module"]
    FX --> DLQ["dlq.Module"]
    FX --> MG["migration.Module"]

    WS --> WM["worker.workerManager"]
    WM --> BA
    WM --> SCH
    WM --> DNS
    WM --> WD
    WM --> DLQ
    WM --> MG

    WS --> PNW["worker.PerNamespaceWorkerManager"]
    PNW --> NSWORKERS["per-namespace workers"]
```

### Internal Worker Manager to SDK Workers and Components

```mermaid
graph TD
    WM["worker.workerManager"]
    SDKCLIENT["sdk.ClientFactory.GetSystemClient()"]
    DW1["defaultWorker on defaultWorkerTaskQueue"]
    WC1["WorkerComponent: BatchWorkflow"]
    WC2["WorkerComponent: SchedulerWorkflow"]
    WC3["WorkerComponent: ScannerWorkflows"]
    WC4["WorkerComponent: ParentClosePolicyWorkflow"]
    WC5["WorkerComponent: DeleteNamespaceWorkflow"]

    WM --> SDKCLIENT
    SDKCLIENT --> DW1
    DW1 --> WC1
    DW1 --> WC2
    DW1 --> WC3
    DW1 --> WC4
    DW1 --> WC5
```

---

# End of Worker Service Overview

Sources:  
- [service/worker/service.go:30-154]()  
- [service/worker/fx.go:47-113,197-199]()  
- [service/worker/worker.go:18-108]()  
- [service/worker/scanner/scanner.go:35-154]()  
- [service/worker/scanner/workflow.go:18-194]()  
- [service/worker/parentclosepolicy/workflow.go:27-165]()  
- [service/worker/common/interface.go:12-25]()  
- [service/worker/pernamespaceworker.go:44-66,153]()  
- [common/sdk/factory.go:91-118]()

---

# Page: Batch Operations

# Batch Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/worker/batcher/activities.go](service/worker/batcher/activities.go)
- [service/worker/batcher/activities_test.go](service/worker/batcher/activities_test.go)
- [service/worker/batcher/fx.go](service/worker/batcher/fx.go)
- [service/worker/batcher/workflow.go](service/worker/batcher/workflow.go)
- [service/worker/batcher/workflow_test.go](service/worker/batcher/workflow_test.go)
- [tests/activity_api_batch_cancel_test.go](tests/activity_api_batch_cancel_test.go)
- [tests/activity_api_batch_terminate_test.go](tests/activity_api_batch_terminate_test.go)
- [tests/workflow_api_batch_signal_test.go](tests/workflow_api_batch_signal_test.go)
- [tests/workflow_api_batch_terminate_test.go](tests/workflow_api_batch_terminate_test.go)

</details>



This page documents the Batcher subsystem: how large-scale operations are applied across many workflow executions, the workflow and activity components that execute them, the concurrency and rate-limiting model, and how the Frontend Service initiates batch jobs via the `StartBatchOperation` API.

For details on the Frontend Service's general request routing, see [2. Frontend Service](). For the Worker Service's fx initialization and other system workflows it runs alongside the batcher, see [5. Worker Service]().

---

## Overview

The Batcher subsystem implements bulk operations on workflow and activity executions at namespace scope. A single API call to `StartBatchOperation` produces a long-running workflow that iterates over potentially millions of executions, applying one of several operations to each.

The key components are:

| Component | File | Role |
|---|---|---|
| `WorkflowHandler.StartBatchOperation` | [service/frontend/workflow_handler.go:1-92]() | Validates and submits the batch job as a workflow |
| `BatchWorkflowProtobuf` | [service/worker/batcher/workflow.go:124-152]() | Orchestrator workflow; delegates to one activity |
| `activities.BatchActivityWithProtobuf` | [service/worker/batcher/activities.go:278-360]() | Performs the actual work: pages through executions, applies operations |
| `workerComponent` | [service/worker/batcher/fx.go:33-119]() | fx provider; registers the workflow and activity per namespace |
| `BatchOperationInput` | [api/batch/v1/request_response.pb.go:29-46]() | Internal protobuf: workflow input passed from frontend to workflow |

Sources: [service/frontend/workflow_handler.go](), [service/worker/batcher/workflow.go:124-152](), [service/worker/batcher/activities.go:278-360](), [service/worker/batcher/fx.go:33-119]().

---

## Supported Operation Types

The following batch operation types are defined as string constants in [service/worker/batcher/workflow.go:44-71]():

| Constant | Value | Applies to |
|---|---|---|
| `BatchTypeTerminateWorkflows` | `"terminate"` | Running workflows |
| `BatchTypeCancelWorkflows` | `"cancel"` | Running workflows |
| `BatchTypeSignalWorkflows` | `"signal"` | Running workflows |
| `BatchTypeDeleteWorkflows` | `"delete"` | Any workflow |
| `BatchTypeResetWorkflows` | `"reset"` | Any workflow |
| `BatchTypeUpdateWorkflowOptions` | `"update_options"` | Running workflows |
| `BatchTypeTerminateActivities` | `"terminate_activities"` | Running activities |
| `BatchTypeCancelActivities` | `"cancel_activities"` | Running activities |
| `BatchTypeDeleteActivities` | `"delete_activities"` | Any activity |
| `BatchTypeResetActivities` | `"reset_activities"` | Any activity |
| `BatchTypeUnpauseActivities` | `"unpause_activities"` | Running activities |
| `BatchTypeUpdateActivitiesOptions` | `"update_activity_options"` | Running activities |

Operations marked "Running workflows" or "Running activities" automatically have the filter
`AND ExecutionStatus='Running' OR ExecutionStatus='Paused'` appended to their visibility query by `adjustQueryBatchTypeEnum` in [service/worker/batcher/activities.go:372-384]().

Sources: [service/worker/batcher/workflow.go:44-71](), [service/worker/batcher/activities.go:372-384]().

---

## End-to-End Request Flow

This sequence diagram illustrates the orchestration from the external client starting the batch job to the execution of operations on target workflows or activities:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant FE as "WorkflowHandler (Frontend)"
    participant Server as "Temporal Server (SDK & internal)"
    participant WF as "BatchWorkflowProtobuf"
    participant Act as "BatchActivityWithProtobuf"
    participant TW as "Target Workflow/Activity"

    Client->>FE: StartBatchOperation(request)
    FE->>FE: ValidateBatchOperation(request)
    FE->>Server: ExecuteWorkflow(BatchWFTypeProtobufName, BatchOperationInput)
    Server->>WF: BatchWorkflowProtobuf(batchParams)
    WF->>Act: ExecuteActivity(BatchActivityWithProtobuf, batchParams)
    loop "for each page of executions"
        Act->>Server: ListWorkflow/ListActivityExecutions(query, pageToken)
        loop "for each execution (concurrent)"
            Act->>TW: Terminate/Cancel/Signal/Reset/Delete/Update etc.
        end
    end
    Act-->>WF: HeartBeatDetails {SuccessCount, ErrorCount}
    WF->>WF: attachBatchOperationStats(memo)
    WF-->>Client: HeartBeatDetails
```

Sources: [service/worker/batcher/workflow.go:124-152](), [service/worker/batcher/activities.go:278-360](), [service/frontend/workflow_handler.go]().

---

## Frontend Initiation

The batch operation is initiated by `WorkflowHandler.StartBatchOperation` in the Frontend service ([service/frontend/workflow_handler.go]()). This method:

1. **Validates the request** by invoking `batcher.ValidateBatchOperation` ([service/worker/batcher/workflow.go:172-279]()) which ensures:
    - Non-empty `JobId`, `Namespace`, `Reason` [service/worker/batcher/workflow.go:191-194]().
    - Exactly one of `VisibilityQuery`, `Executions`, or `TargetExecutions` specified [service/worker/batcher/workflow.go:173-188]().
    - Operation-specific validation such as presence of signal name for signal operations, or reset parameters [service/worker/batcher/workflow.go:206-279]().
2. **Resolves the namespace ID** via the namespace registry.
3. **Assembles the `BatchOperationInput`** protobuf which includes the original API request, resolved namespace ID, and batch type enum [service/worker/batcher/workflow.go:124-140]().
4. **Starts the batch workflow instance** using the internal SDK client on the default worker task queue, using the specified `JobId` as the workflow ID and `"temporal-sys-batch-workflow-protobuf"` as the workflow type.

Additional Frontend APIs like `StopBatchOperation` terminate the batch workflow by job ID, while `DescribeBatchOperation` and `ListBatchOperations` query visibility for workflows tagged with the `TemporalNamespaceDivision` search attribute of `"TemporalBatcher"` or `"TemporalAdminBatcher"` (see [service/worker/batcher/fx.go:26-27]()).

Common frontend error codes include missing job IDs, namespace, or reasons as detailed in [service/frontend/errors.go:56-65]().

Sources: [service/frontend/workflow_handler.go](), [service/worker/batcher/workflow.go:172-279](), [service/worker/batcher/fx.go:26-27]().

---

## Batch Workflow: `BatchWorkflowProtobuf`

`BatchWorkflowProtobuf` ([service/worker/batcher/workflow.go:124-152]()) is a lightweight orchestrator workflow that:

- Validates that the input `batchParams` is not nil.
- Sets default parameters for `AttemptsOnRetryableError` (default 50) and `ActivityHeartbeatTimeout` (default 10 seconds) if not set.
- Executes a single long-running activity `BatchActivityWithProtobuf` with a very large `StartToCloseTimeout` of 20 years (`infiniteDuration`) so the activity can run without timeout.
- Uses a retry policy on the activity with these settings:
  - InitialInterval: 10 seconds
  - BackoffCoefficient: 1.7
  - MaximumInterval: 5 minutes
- On success, attaches batch operation statistics (`NumSuccess` and `NumFailure`) to the workflow memo under the key `"batch_operation_stats"`.

This design isolates the batching logic to a single activity, allowing the workflow to track progress and emit results via durable memo fields.

Sources: [service/worker/batcher/workflow.go:124-152](), [service/worker/batcher/workflow.go:161-169](), [service/worker/batcher/workflow.go:124-128]().

---

## Batch Activity: `BatchActivityWithProtobuf`

The heavy lifting of batch operations is performed by the activity `activities.BatchActivityWithProtobuf` in [service/worker/batcher/activities.go:278-360]().

### Heartbeat-Based Resumption

The activity state is resumable using the Temporal heartbeat mechanism:

- `HeartBeatDetails` struct captures:
  - `PageToken` (next page of executions)
  - `CurrentPage` number
  - `TotalEstimate` for visibility of total workflows
  - Counters `SuccessCount` and `ErrorCount`

If the activity resumes with existing heartbeat details, it will continue processing from the saved page token, skipping already-processed pages, preventing duplicate work.

Sources: [service/worker/batcher/workflow.go:92-101](), [service/worker/batcher/activities.go:286-295]().

### Concurrency, Paging, and Rate Limiting Model

The core processing loop `processWorkflowsWithProactiveFetching` ([service/worker/batcher/activities.go:300-360]()) implements a highly concurrent, paged pipeline with these traits:

- Pages of workflow executions are fetched asynchronously via `fetchPage` which calls the Frontend's visibility APIs (`ListWorkflowExecutions` or `ListActivityExecutions`) using the current query and page token.
- The batch operates in pages (linked-list style) and dispatches individual executions as tasks to a channel `taskCh`.
- A fixed number of worker goroutines (controlled by the `concurrency` configuration) consume these tasks concurrently and execute the operation on each workflow or activity.
- Each worker complies with a `rateLimiter` to throttle operations to a configured RPS per namespace.
- Results from workers are sent back via `respCh`, and the page's statistics (`successCount`, `errorCount`) are updated accordingly.
- The heartbeat token advances only when a page and all its predecessor pages have completed processing, ensuring exactly-once semantics and resumability.
- The activity emits periodic heartbeats every 2.5 seconds (quarter of the 10-second heartbeat timeout) to extend lease and save progress.

Concurrency and rate controls are configured dynamically via the `rps` and `concurrency` parameters passed on activity construction ([service/worker/batcher/fx.go:111-119]()).

**Pipeline diagram of batch processing:**

```mermaid
flowchart TD
    A["processWorkflowsWithProactiveFetching"] --> B["fetchPage(sdkClient, config, pageToken)"]
    B --> C["page{executionInfos, nextPageToken, prev, next}"]

    C --> D["taskCh chan task (capacity=concurrency)"]
    A --> D
    A --> E["respCh chan taskResponse (capacity=concurrency)"]

    D --> F1["startWorkerProcessor goroutine 1"]
    D --> F2["... goroutine N (up to concurrency)"]

    F1 --> E
    F2 --> E

    E --> G["update page.successCount / page.errorCount"]
    G --> H{"page.done() AND all prev.done()?"}
    H -- "yes" --> I["advance hbd.PageToken, hbd.SuccessCount, hbd.ErrorCount"]
    H -- "no" --> G
```

Sources: [service/worker/batcher/activities.go:93-154](), [service/worker/batcher/activities.go:300-360](), [service/worker/batcher/activities.go:318-320](), [service/worker/batcher/activities.go:339-352](), [service/worker/batcher/activities.go:315-316](), [service/worker/batcher/fx.go:111-119]().

### Per-Task Dispatch Logic

Each task represents a single workflow or activity execution and is processed by worker goroutines using a dispatcher function keyed on the batch operation type.

Notably:

- For reset operations on workflows, the code fetches workflow history information to determine suitable reset points using helpers like `getLastWorkflowTaskEventID`, `getFirstWorkflowTaskEventID`, or `getResetPoint` [service/worker/batcher/activities.go:463-539]().
- For activity batch types (terminate, cancel, delete), activity executions are targeted by listing via `ListActivityExecutions` and each execution is represented with a `commonpb.Execution` struct specifying type `EXECUTION_TYPE_ACTIVITY` [service/worker/batcher/activities.go:179-200]().
- All calls to signal, terminate, cancel, or update workflows or activities respect the rate limiter via `limiter.Wait(ctx)`.

Namespace security is enforced by binding the activity handler to a specific namespace and rejecting any requests where the namespace in the request does not match the worker's bound namespace [service/worker/batcher/activities.go:59-76]().

Sources: [service/worker/batcher/activities.go:179-200](), [service/worker/batcher/activities.go:463-539](), [service/worker/batcher/activities.go:59-76]().

---

## Rate Limiting and Concurrency

Rate limiting and concurrency are primarily configured via dynamic config options and resolved in `fx.go` ([service/worker/batcher/fx.go:111-119]()):

| Parameter | Purpose |
|---|---|
| `dynamicconfig.BatcherRPS` | Max allowed requests per second per namespace (used by internal `quotas.RequestRateLimiter`) |
| `dynamicconfig.BatcherConcurrency` | Number of concurrent worker goroutines processing tasks per batch activity execution |

Within the activity, a rate limiter is constructed as a token bucket with burst capacity equal to the ceiling of RPS, which worker routines obey by waiting for tokens before issuing operations.

This design balances throughput with external service load to avoid overload or rate-limit errors at the server side.

Sources: [service/worker/batcher/activities.go:296-298](), [service/worker/batcher/fx.go:111-119]().

---

## Worker Registration and Namespace Scoping

The batcher registers a dedicated worker per namespace via the `workerComponent` struct ([service/worker/batcher/fx.go:33-119]()) which implements the `workercommon.PerNSWorkerComponent` interface.

Main features:

- Enables the component only if `dynamicconfig.EnableBatcherNamespace(namespaceName)` returns true ([service/worker/batcher/fx.go:93-98]()).
- Registers two workflow type names pointing to the same workflow function `BatchWorkflowProtobuf`:
  - `"temporal-sys-batch-workflow"` (legacy name)
  - `"temporal-sys-batch-workflow-protobuf"` (recommended)
- Registers the batch activity handlers bound to the namespace name and ID with configured rate limits and concurrency settings ([service/worker/batcher/fx.go:107-119]()).

**Class diagram of key worker registration entities:**

```mermaid
classDiagram
    class "workerComponent" {
        +activityDeps activityDeps
        +dc dynamicconfig.Collection
        +enabledFeature BoolPropertyFnWithNamespaceFilter
        +DedicatedWorkerOptions(ns) PerNSDedicatedWorkerOptions
        +Register(registry, ns, details) func()
    }
    class "activityDeps" {
        +MetricsHandler metrics.Handler
        +Logger log.Logger
        +ClientFactory sdk.ClientFactory
        +FrontendClient WorkflowServiceClient
        +AdminClient AdminServiceClient
        +HistoryClient resource.HistoryClient
    }
    class "activities" {
        +activityDeps
        +namespace namespace.Name
        +namespaceID namespace.ID
        +rps float64
        +concurrency int
        +BatchActivityWithProtobuf(ctx, batchParams) HeartBeatDetails
    }
    class "BatchWorkflowProtobuf" {
        <<function>>
        +ctx workflow.Context
        +batchParams BatchOperationInput
    }

    workerComponent --> activityDeps : "embeds"
    workerComponent --> activities : "creates via activities()"
    workerComponent --> BatchWorkflowProtobuf : "registers"
    activities --> activityDeps : "embeds"
    BatchWorkflowProtobuf --> activities : "executes BatchActivityWithProtobuf"
```

Sources: [service/worker/batcher/fx.go:33-119](), [service/worker/batcher/workflow.go:124-152](), [service/worker/batcher/activities.go:278-360]().

---

## Workflow Metadata and Visibility Filtering

Batch workflows attach metadata in their memo fields to aid observability and introspection, defined in [service/worker/batcher/workflow.go:28-41]():

| Memo Key | Constant | Description |
|---|---|---|
| `"batch_operation_type"` | `BatchOperationTypeMemo` | String representation of the batch type (e.g. `"terminate"`) |
| `"batch_operation_reason"` | `BatchReasonMemo` | User-supplied reason for this batch operation |
| `"batch_operation_stats"` | `BatchOperationStatsMemo` | Final success/failure counts after operation completes |
| `"batch_operation_visibility_query"` | `BatchOperationVisibilityQueryMemo` | The original visibility query used to enumerate targets |
| `"batch_operation_executions"` | `BatchOperationExecutionsMemo` | Explicit target executions instead of query |

The system enumerates currently running batch operations via the visibility query:

```
TemporalNamespaceDivision = 'TemporalBatcher' AND ExecutionStatus = 1
```

where `ExecutionStatus=1` corresponds to running workflows, defined as `OpenBatchOperationQuery` in [service/worker/batcher/workflow.go:75-80]().

This system tag-based approach lets the frontend service efficiently query and list active batch jobs.

Sources: [service/worker/batcher/workflow.go:28-41](), [service/worker/batcher/workflow.go:75-80]().

---

# Summary

The Batch Operations subsystem in Temporal coordinates large-scale, namespace-scoped bulk management operations on workflows and activities. It achieves scalability via a persistent orchestrator workflow that runs a long-lived batch activity with configurable concurrency and rate limiting.

The activity pages through workflow or activity executions matching a visibility query or explicit ID list, and concurrently performs operations such as terminate, cancel, signal, reset, delete, or update options.

The system's design emphasizes robustness and resumability by leveraging Temporal heartbeats, page-wise acknowledgments, and durable memo statistics. The frontend service initiates these jobs via a specialized API surface, with server-side validation to enforce security and correct usage.

---

# References

- [service/worker/batcher/activities.go]()
- [service/worker/batcher/workflow.go]()
- [service/worker/batcher/fx.go]()
- [service/frontend/workflow_handler.go]()
- [service/frontend/errors.go]()

---

This completes the technical documentation for Batch Operations as of the current codebase state.

---

# Page: Scheduler Workflow

# Scheduler Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/enums/v1/common.go-helpers.pb.go](api/enums/v1/common.go-helpers.pb.go)
- [api/enums/v1/common.pb.go](api/enums/v1/common.pb.go)
- [api/schedule/v1/message.go-helpers.pb.go](api/schedule/v1/message.go-helpers.pb.go)
- [api/schedule/v1/message.pb.go](api/schedule/v1/message.pb.go)
- [chasm/lib/scheduler/backfiller.go](chasm/lib/scheduler/backfiller.go)
- [chasm/lib/scheduler/backfiller_tasks.go](chasm/lib/scheduler/backfiller_tasks.go)
- [chasm/lib/scheduler/backfiller_tasks_test.go](chasm/lib/scheduler/backfiller_tasks_test.go)
- [chasm/lib/scheduler/export_test.go](chasm/lib/scheduler/export_test.go)
- [chasm/lib/scheduler/generator.go](chasm/lib/scheduler/generator.go)
- [chasm/lib/scheduler/generator_tasks.go](chasm/lib/scheduler/generator_tasks.go)
- [chasm/lib/scheduler/generator_tasks_test.go](chasm/lib/scheduler/generator_tasks_test.go)
- [chasm/lib/scheduler/helper_test.go](chasm/lib/scheduler/helper_test.go)
- [chasm/lib/scheduler/invoker.go](chasm/lib/scheduler/invoker.go)
- [chasm/lib/scheduler/invoker_execute_task_test.go](chasm/lib/scheduler/invoker_execute_task_test.go)
- [chasm/lib/scheduler/invoker_process_buffer_task_test.go](chasm/lib/scheduler/invoker_process_buffer_task_test.go)
- [chasm/lib/scheduler/invoker_tasks.go](chasm/lib/scheduler/invoker_tasks.go)
- [chasm/lib/scheduler/scheduler.go](chasm/lib/scheduler/scheduler.go)
- [chasm/lib/scheduler/scheduler_idle_tasks_test.go](chasm/lib/scheduler/scheduler_idle_tasks_test.go)
- [chasm/lib/scheduler/scheduler_tasks.go](chasm/lib/scheduler/scheduler_tasks.go)
- [chasm/lib/scheduler/scheduler_test.go](chasm/lib/scheduler/scheduler_test.go)
- [chasm/lib/scheduler/spec_processor.go](chasm/lib/scheduler/spec_processor.go)
- [chasm/lib/scheduler/spec_processor_test.go](chasm/lib/scheduler/spec_processor_test.go)
- [chasm/lib/scheduler/util.go](chasm/lib/scheduler/util.go)
- [proto/internal/temporal/server/api/enums/v1/common.proto](proto/internal/temporal/server/api/enums/v1/common.proto)
- [proto/internal/temporal/server/api/schedule/v1/message.proto](proto/internal/temporal/server/api/schedule/v1/message.proto)
- [service/worker/scheduler/activities.go](service/worker/scheduler/activities.go)
- [service/worker/scheduler/activities_test.go](service/worker/scheduler/activities_test.go)
- [service/worker/scheduler/calendar.go](service/worker/scheduler/calendar.go)
- [service/worker/scheduler/calendar_test.go](service/worker/scheduler/calendar_test.go)
- [service/worker/scheduler/fx.go](service/worker/scheduler/fx.go)
- [service/worker/scheduler/spec.go](service/worker/scheduler/spec.go)
- [service/worker/scheduler/spec_test.go](service/worker/scheduler/spec_test.go)
- [service/worker/scheduler/workflow.go](service/worker/scheduler/workflow.go)
- [service/worker/scheduler/workflow_test.go](service/worker/scheduler/workflow_test.go)
- [tests/schedule_migration_test.go](tests/schedule_migration_test.go)
- [tests/schedule_test.go](tests/schedule_test.go)

</details>



This page describes the **Scheduler Workflow**, the durable time-based scheduling feature in Temporal. It covers the implementations of the scheduler logic in both:

- **V1 (legacy) long-running workflow-based scheduler**
- **V2 CHASM (Component HSM) scheduler** using a hierarchical state machine component tree

The scheduler triggers workflow actions on user-defined schedules, manages buffered starts, enforces overlap policies, invokes activities, and performs incremental backfills.

---

## 1. V1 Scheduler Workflow (Legacy)

The V1 scheduler implements schedules as a **single long-running workflow** per schedule using the Temporal SDK workflow.

### Workflow Overview

- Workflow ID format: `"temporal-sys-scheduler:<schedule-id>"` ([service/worker/scheduler/workflow.go:86-88]())
- Registered workflow type: `temporal-sys-scheduler-workflow` ([service/worker/scheduler/fx.go:26]())
- Implements durable time-based triggers and buffered starts using signals and local activities.
- Contains logic to respect **overlap policies** (e.g., SKIP, BUFFER_ONE, CANCEL_OTHER).
- Uses **mutable state** persisted via continue-as-new to track schedule progress and buffered starts.

### Workflow State and Fields

The core state is held in the `scheduler` struct ([service/worker/scheduler/workflow.go:118-170]()) which embeds the protobuf `StartScheduleArgs` ([service/worker/scheduler/workflow.go:120]()). Key fields:

| Field                   | Description                                                         | Location/Ref                                    |
|-------------------------|---------------------------------------------------------------------|------------------------------------------------|
| `last_processed_time`    | Timestamp of last processed trigger to avoid re-processing          | Managed internally during range processing     |
| `pendingPatch` / `pendingUpdate` | Buffers incoming signals for schedule updates and patches         | `pendingPatch` and `pendingUpdate` fields       |
| `cspec`                 | *CompiledSpec* used for trigger time calculations                   | Cached compiled spec for deterministic queries |
| `tweakables`            | Runtime-adjustable policies via MutableSideEffect                   | Loaded via config dynamic config support        |
| `uuidBatch`             | Batch of UUIDs used as request IDs for buffered start actions       | Used to preserve idempotency                     |
| `currentTimer` / `watchingFuture` | Workflow timers and futures used for sleeping and watching workflows | Control workflow activity scheduling             |

### Trigger and Buffer Workflow Loop

The main workflow loop ([service/worker/scheduler/workflow.go:238-345]()) performs:

1. **Process incoming signals:** Apply patches or updates to schedule state.
2. **Calculate trigger times:** Using `processTimeRange` method covering new time window since last run, determine which actions to trigger.
3. **Apply overlap policies:** Respect configured policies and track running workflows.
4. **Buffer workflow starts:** Add new buffered starts to the queue.
5. **Invoke local activities:** `StartWorkflow` starts the user workflow, `WatchWorkflow` monitors running workflows completion or status.
6. **Sleep/yield:** The workflow sleeps until the next trigger point or an external signal arrives.

This loop ensures high availability time-based triggering within the constraints of Temporal's deterministic workflow model.

### Local Activities Used

Defined in `activities` type ([service/worker/scheduler/activities.go:31-41]()): 

- **StartWorkflow**: Performs `FrontendClient.StartWorkflowExecution` with namespace-specific rate limiting and retries ([service/worker/scheduler/activities.go:68-87]()).
- **WatchWorkflow**: Long-polls the History service to monitor workflow execution state, following execution chains if needed ([service/worker/scheduler/activities.go:108-192]()).

---

### V1 Scheduler Workflow Control Flow Diagram

```mermaid
graph TD
    subgraph V1 Scheduler Workflow Logic
        A["SchedulerWorkflow (service/worker/scheduler/workflow.go)"]
        A --> B["processSignals()"]
        B --> C["processTimeRange() - compute triggers"]
        C --> D["processBuffer() - enforce overlap policies"]
        D --> E["StartWorkflow Activity (service/worker/scheduler/activities.go)"]
        E --> F["WatchWorkflow Activity (service/worker/scheduler/activities.go)"]
        F --> G["workflow.Sleep() for next trigger"]
        G --> B
    end
```

**Sources:**  
[service/worker/scheduler/workflow.go:238-345]()  
[service/worker/scheduler/activities.go:30-192]()  

---

## 2. V2 CHASM Scheduler

The modern scheduler implementation uses Temporal server's **CHASM (Component Hierarchical State Machine)** framework, representing the schedule as a **component tree within the History service**.

### Component Architecture

The `Scheduler` root component ([chasm/lib/scheduler/scheduler.go:37-60]()) maintains state and delegates work through sub-components:

| Sub-Component | Responsibility                                               | File & Lines                         |
|---------------|--------------------------------------------------------------|------------------------------------|
| **Generator** | Buffers schedule actions based on schedule spec and triggers | `Generator` component [37:61-150]()|
| **Invoker**   | Executes buffered starts, manages workflow lifecycle         | `Invoker` component [21:59]()       |
| **Backfiller**| Supports buffered backfills schedule actions on demand      | `Backfiller` map state and handler |

These components communicate and share state via CHASM's state machine persistence features, maintaining internal state in protobuf messages.

### Data Flow Through Scheduler Components

The scheduler runs as discrete **CHASM Tasks** scheduled via shard timer and transfer queues:

- **GeneratorTask** (timer queue): Processes the schedule spec to find new trigger times in a time range and buffers starts ([chasm/lib/scheduler/generator_tasks.go:50-150]()).
- **InvokerProcessBufferTask** (timer queue): Processes buffered starts applying overlap policies ([chasm/lib/scheduler/invoker_tasks.go:56-120]()).
- **InvokerExecuteTask** (transfer queue): Performs actual workflow start/cancel/terminate RPCs via Frontend/History clients ([chasm/lib/scheduler/invoker_tasks.go:166-250]()).
- **BackfillerTask**: Generates buffered backfill starts as specified ([chasm/lib/scheduler/backfiller_tasks.go:80-160]()).
- **SchedulerIdleTask**: Auto-closes idle schedulers ([chasm/lib/scheduler/generator_tasks.go:160-190]()).

**Subsystem relationships:**

- Generator enqueues buffered starts into Invoker.
- Backfiller also enqueues starts to Invoker.
- Invoker maintains buffered starts, starts workflows, watches workflows, and cleans up as needed.

### Scheduler Subcomponent Diagram (CHASM)

```mermaid
flowchart LR
    subgraph "History Shard Queues"
        TimerQ["Timer Queue"]
        TransferQ["Transfer Queue"]
        TimerQ -->|GeneratorTask| G["Generator Component"]
        TimerQ -->|BackfillerTask| B["Backfiller Components"]
        TimerQ -->|SchedulerIdleTask| S["Scheduler (Root)"]
        TransferQ -->|InvokerExecuteTask| I["Invoker Component"]
    end

    subgraph "Scheduler Component Tree (chasm/lib/scheduler/scheduler.go)"
        S["Scheduler (root)"]
        S -->|Generator Field| G["Generator"]
        S -->|Invoker Field| I["Invoker"]
        S -->|Backfillers Map| B["Backfillers"]
    end

    G -->|EnqueueBufferedStarts()| I
    B -->|EnqueueBufferedStarts()| I
    I -->|StartWorkflowExecution RPC| FE["Temporal Frontend Service"]
    I -->|CancelWorkflow / TerminateWorkflow RPC| FE
```

**Sources:**  
[chasm/lib/scheduler/scheduler.go:37-60]()  
[chasm/lib/scheduler/generator_tasks.go:50-150]()  
[chasm/lib/scheduler/invoker_tasks.go:145-229]()  
[chasm/lib/scheduler/backfiller_tasks.go:80-160]()  

---

## 3. Overlap Policy Implementation

Overlapping workflows triggered by schedules require policy enforcement to control concurrency and resource usage.

The supported **Overlap Policies**:

| Policy          | V1 Implementation                                                          | V2 (CHASM) Implementation                                                         |
|-----------------|-----------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| **SKIP**        | Increment `OverlapSkipped` counter, drop conflicting starts                 | `ProcessTimeRange` returns dropped count; Generator updates `BufferDropped`       |
| **BUFFER_ONE**  | Keeps one buffered start entry, defers others                              | `Invoker` manages `BufferedStarts`; defers starts with Attempt = -1 if buffered   |
| **BUFFER_ALL**  | Buffers all starts                                                        | Buffers all starts in `Invoker.BufferedStarts`                                   |
| **CANCEL_OTHER**| Calls `CancelWorkflow` local activity to cancel other runs                 | `Invoker.CancelWorkflows` list; `InvokerExecuteTask` performs cancel RPC          |
| **TERMINATE_OTHER**| Calls `TerminateWorkflow` local activity to terminate other runs         | `Invoker.TerminateWorkflows` list; `InvokerExecuteTask` performs terminate RPC    |
| **ALLOW_ALL**   | No overlap tracking for multiple runs (since version 3)                   | `SpecProcessor` logic ignores running counts for this policy                     |

### V1 Overlap Policy Handling

- Handled inside the scheduler workflow during `processTimeRange` and buffer management.
- Running workflows tracked in the `RunningWorkflows` field.
- Starts are dropped, buffered, cancelled, or terminated according to policy.
- See [service/worker/scheduler/workflow.go:48-50]() for version flag to omit tracking in `RunningWorkflows`.

### V2 Overlap Policy Handling

- Controlled inside the `SpecProcessor`, invoked by the Generator to determine valid buffered starts.
- `Invoker` processes buffered starts applying cancellation or termination via activities.
- Dropped starts from policies tracked and logged to metrics.

**Sources:**  
[service/worker/scheduler/workflow.go:616-674]()  
[chasm/lib/scheduler/generator_tasks.go:100-130]()  
[service/worker/scheduler/activities.go:148-165]()  
[chasm/lib/scheduler/invoker_tasks.go:145-165]()

---

## 4. Activities in Scheduler Workflow

### V1 Scheduler Activities

The V1 scheduler uses Temporal SDK **local activities** for external operation:

| Activity          | Purpose                                                       | Location                                   |
|-------------------|---------------------------------------------------------------|--------------------------------------------|
| `StartWorkflow`   | Starts user workflows with rate limiting and idempotency      | [service/worker/scheduler/activities.go:68-87]()    |
| `WatchWorkflow`   | Polls History service mutable state to monitor workflow status | [service/worker/scheduler/activities.go:109-192]()  |
| `CancelWorkflow`  | Requests cancellation of running workflow executions           | [service/worker/scheduler/activities.go:150-155]()  |
| `TerminateWorkflow`| Terminates running workflows as per overlap policy           | [service/worker/scheduler/activities.go:156-161]()  |

### Rate Limiting

- Rate limiting per namespace is implemented by a `quotas.RateLimiter` for start workflow requests ([service/worker/scheduler/activities.go:37-40]()).
- Starts that exceed the limit induce local activity failures interpreted by workflow to backoff/retry.

### Interaction with Frontend and History Services

- Activity directly calls `FrontendClient.StartWorkflowExecution` on workflow starts.
- `WatchWorkflow` uses direct `HistoryClient.PollMutableState` calls to efficiently detect workflow progress or completion without burdening frontend.

---

## 5. Migration: V1 Scheduler Workflow to CHASM Scheduler

The system supports a **migration path** from legacy V1 scheduler workflows to the newer CHASM-based scheduler components.

- Migration can be manually triggered via the `MigrateSchedule` Admin RPC or dynamically via `enableCHASMMigration` config ([service/worker/scheduler/fx.go:115-120]()).
- The V1 workflow listens for the `SignalNameMigrateToChasm` signal ([service/worker/scheduler/workflow.go:83-92]()).
- The migration packages current state (`buffered_starts`, processed times) and calls the CHASM scheduler's `CreateFromMigrationState` API ([tests/schedule_migration_test.go:85-130]()).
- On successful migration, the V1 workflow terminates and the CHASM scheduler takes over processing.

**Migration Workflow Sequence:**

```mermaid
sequenceDiagram
    V1_Workflow->>Admin_RPC: Receives migration request
    Admin_RPC->>V1_Workflow: Signal SignalNameMigrateToChasm
    V1_Workflow->>CHASM_Scheduler_API: CreateFromMigrationState (state payload)
    CHASM_Scheduler_API-->>V1_Workflow: Success/AlreadyExists
    V1_Workflow->>V1_Workflow: Terminate
    CHASM_Scheduler->>History_Service: Manage timer & invoke tasks
```

**Sources:**  
[service/worker/scheduler/workflow.go:80-92]()  
[service/worker/scheduler/fx.go:113-120]()  
[tests/schedule_migration_test.go:50-130]()

---

## 6. Scheduler Spec Processing

The scheduler relies on shared **schedule specification processing** logic to compute next trigger times.

- The **SpecBuilder** builds a reusable internal structure caching time zones and calendars to avoid runtime overhead ([service/worker/scheduler/workflow.go:116]()).
- **CompiledSpec** canonicalizes schedules and compiles calendars for efficient queries ([chasm/lib/scheduler/scheduler.go:62-87]()).
- The core function **GetNextTime** calculates next valid trigger times given an instant and policy ([service/worker/scheduler/workflow.go:40-80]()).
- The logic supports intervals, cron expressions, calendars, exclusions, jitter, and phases.
- Caching is done to batches `GetNextTime` results during V1 workflow execution ([service/worker/scheduler/workflow.go:168-180]()).

---

# Summary

The **Scheduler Workflow** is a core Temporal scheduling feature implemented in two main forms:

- **V1 legacy:** a long-running workflow with buffered starts, overlap policy enforcement, and local activities calling frontend/history.
- **V2 CHASM component:** a hierarchical state machine managed by the History service distributing responsibilities into Generator, Invoker, and Backfiller components, interacting by tasks on the shard queues.

The system provides overlap policies like SKIP, BUFFER_ONE, TERMINATE_OTHER, and supports smooth migration strategies. The spec processing is shared, central logic underpinning both implementations.

---

# Key Diagrams to Bridge Natural Language and Code Entities

### Diagram 1: V1 Scheduler Workflow Entities

```mermaid
graph LR
    A["SchedulerWorkflow (workflow.go)"] --> B["scheduler struct (state)"]
    B --> C["pendingPatch / pendingUpdate (signals)"]
    B --> D["cspec (*CompiledSpec) (workflow.go:117)"]
    B --> E["tweakables (TweakablePolicies, dynamic config)"]
    A --> F["activities struct (activities.go)"]
    F --> G["StartWorkflow() (local activity)"]
    F --> H["WatchWorkflow() (activity polling History)"]
    B --> I["BufferedStarts queue"]
    A --> J["processTimeRange() triggers"]
```

### Diagram 2: V2 CHASM Scheduler Component Architecture

```mermaid
flowchart LR
    subgraph SchedulerRoot [Scheduler component (chasm/lib/scheduler/scheduler.go)]
        S[Scheduler]
        S --> G[Generator]
        S --> I[Invoker]
        S --> B[Backfiller (map[string]*Backfiller)]
    end
    G -- "EnqueueBufferedStarts()" --> I
    B -- "EnqueueBufferedStarts()" --> I

    subgraph HistoryQueues
        TQ[Timer Queue]
        TRQ[Transfer Queue]
        TQ -- "GeneratorTask" --> G
        TQ -- "BackfillerTask" --> B
        TQ -- "SchedulerIdleTask" --> S
        TRQ -- "InvokerExecuteTask" --> I
    end

    I --> FE[Frontend Service RPCs]
```

---

# References

- [service/worker/scheduler/workflow.go]  
- [service/worker/scheduler/activities.go]  
- [service/worker/scheduler/fx.go]  
- [chasm/lib/scheduler/scheduler.go]  
- [chasm/lib/scheduler/generator_tasks.go]  
- [chasm/lib/scheduler/invoker_tasks.go]  
- [chasm/lib/scheduler/backfiller_tasks.go]  
- [tests/schedule_migration_test.go]  

---

**Sources:**

- [service/worker/scheduler/workflow.go:20-170, 230-345, 600-680]()
- [service/worker/scheduler/activities.go:30-192]()
- [service/worker/scheduler/fx.go:20-150]()
- [chasm/lib/scheduler/scheduler.go:35-63, 120-163]()
- [chasm/lib/scheduler/generator_tasks.go:40-150]()
- [chasm/lib/scheduler/invoker_tasks.go:140-250]()
- [chasm/lib/scheduler/backfiller_tasks.go:80-161]()
- [tests/schedule_migration_test.go:40-130]()

---

# Page: Archiver

# Archiver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/collection/concurrent_tx_map.go](common/collection/concurrent_tx_map.go)
- [common/tasks/execution_queue_scheduler_test.go](common/tasks/execution_queue_scheduler_test.go)
- [service/history/archival_queue_factory.go](service/history/archival_queue_factory.go)
- [service/history/outbound_queue_factory.go](service/history/outbound_queue_factory.go)
- [service/history/queues/queue_base.go](service/history/queues/queue_base.go)
- [service/history/queues/queue_base_test.go](service/history/queues/queue_base_test.go)
- [service/history/queues/queue_immediate.go](service/history/queues/queue_immediate.go)
- [service/history/queues/queue_scheduled.go](service/history/queues/queue_scheduled.go)
- [service/history/queues/queue_scheduled_test.go](service/history/queues/queue_scheduled_test.go)
- [service/history/queues/reader.go](service/history/queues/reader.go)
- [service/history/queues/reader_group.go](service/history/queues/reader_group.go)
- [service/history/queues/reader_group_test.go](service/history/queues/reader_group_test.go)
- [service/history/queues/reader_test.go](service/history/queues/reader_test.go)
- [service/history/queues/slice.go](service/history/queues/slice.go)
- [service/history/queues/slice_test.go](service/history/queues/slice_test.go)
- [service/history/queues/tracker.go](service/history/queues/tracker.go)
- [service/history/timer_queue_factory.go](service/history/timer_queue_factory.go)
- [service/history/transfer_queue_factory.go](service/history/transfer_queue_factory.go)
- [service/history/visibility_queue_factory.go](service/history/visibility_queue_factory.go)
- [service/matching/task_gc.go](service/matching/task_gc.go)
- [service/worker/parentclosepolicy/client.go](service/worker/parentclosepolicy/client.go)
- [service/worker/parentclosepolicy/client_mock.go](service/worker/parentclosepolicy/client_mock.go)
- [service/worker/parentclosepolicy/processor.go](service/worker/parentclosepolicy/processor.go)
- [service/worker/parentclosepolicy/workflow.go](service/worker/parentclosepolicy/workflow.go)
- [service/worker/parentclosepolicy/workflow_test.go](service/worker/parentclosepolicy/workflow_test.go)
- [service/worker/scanner/executions/mutable_state_validator.go](service/worker/scanner/executions/mutable_state_validator.go)
- [service/worker/scanner/executions/scavenger.go](service/worker/scanner/executions/scavenger.go)
- [service/worker/scanner/executions/task.go](service/worker/scanner/executions/task.go)
- [service/worker/scanner/executor/executor.go](service/worker/scanner/executor/executor.go)
- [service/worker/scanner/scanner.go](service/worker/scanner/scanner.go)
- [service/worker/scanner/scanner_test.go](service/worker/scanner/scanner_test.go)
- [service/worker/scanner/scheduleinvariants/invariants.go](service/worker/scanner/scheduleinvariants/invariants.go)
- [service/worker/scanner/scheduleinvariants/invariants_test.go](service/worker/scanner/scheduleinvariants/invariants_test.go)
- [service/worker/scanner/scheduleinvariants/workflows.go](service/worker/scanner/scheduleinvariants/workflows.go)
- [service/worker/scanner/taskqueue/scavenger.go](service/worker/scanner/taskqueue/scavenger.go)
- [service/worker/scanner/workflow.go](service/worker/scanner/workflow.go)
- [service/worker/worker.go](service/worker/worker.go)

</details>



This page provides an in-depth technical overview of the Archiver subsystem in Temporal Server. The Archiver is responsible for persisting closed workflow execution history and visibility data to durable long-term storage. It covers the key components in both the queue-based archival path (primarily handled by the History Service) and the workflow-based archival path (executed by the Worker Service). It also details the archival queue factory construction, task lifecycle, executor logic, metrics, and error handling.

---

## Purpose and Scope

Temporal archival preserves two main types of data for closed workflows:

| Data Type  | What is stored                                   |
|------------|-------------------------------------------------|
| **History**   | Archived workflow event history blobs           |
| **Visibility**| Workflow search attributes and memo (relocatable attributes) |

Archival is configured on a per-namespace basis, specifying a storage URI (e.g., `s3://my-bucket/temporal/`). When workflows close in namespaces with archival enabled, the History Service generates `ArchivalTask` tasks. These tasks are processed by a dedicated scheduled queue and use the `archival.Archiver` interface to write data to the configured storage provider.

---

## High-Level Architecture

Below is a diagram showing the core archival components and data flow bridging the natural language concepts to their respective code entities.

### Archival Subsystem — Code Entities

```mermaid
graph TD
    MS["MutableState\n(workflow close)"] --> TG["TaskGenerator\ngenerateArchivalTasks()"]
    TG --> AT["tasks.ArchivalTask\n(tasks.CategoryArchival)"]
    AT --> AQF["archivalQueueFactory\nCreateQueue()"]
    AQF --> SQ["queues.scheduledQueue"]
    SQ --> AQTE["ArchivalQueueTaskExecutor\nExecute()"]
    AQTE --> Arch["archival.Archiver\nArchive()"]
    Arch --> HP["History Provider\n(filestore, s3, gcs, ...)"]
    Arch --> VP["Visibility Provider\n(filestore, s3, gcs, ...)"]

    subgraph WorkerServiceWorkflowArchival ["Worker Service (workflow-based path)"]
        WC2["archiver.Client"] --> WF["ArchiverWorkflow"]
        WF --> Pump["Pump"]
        Pump --> Handler["Handler"]
        Handler --> Arch2["archival.Archiver"]
    end
```

- The **MutableState** closes a workflow and triggers an archival task generation.
- The **TaskGenerator** produces an `ArchivalTask` categorized under `tasks.CategoryArchival`.
- The `ArchivalTask` is enqueued into the archival queue via the `archivalQueueFactory`.
- The queue is implemented as a `queues.scheduledQueue` responsible for timely task processing.
- The `ArchivalQueueTaskExecutor` executes archival tasks by invoking the `archival.Archiver` interface, which abstracts over different storage providers.
- The Worker Service hosts additional archival components (`archiver.Client`, `ArchiverWorkflow`, `Pump`, `Handler`) handling archival workflows signaling and activity execution.

Sources: [service/history/archival_queue_factory.go:1-213](), [service/worker/archiver/workflow.go: ~](), [service/worker/archiver/pump.go: ~](), [service/worker/archiver/handler.go: ~]()

---

## Archival Queue Factory

The archival queue factory is responsible for creating archival queues (one per shard), wiring necessary components such as task scheduling, priority assignment, and rate limiting.

### Implementation

- Defined as `archivalQueueFactory` struct implementing the `QueueFactory` interface [service/history/archival_queue_factory.go:51-55]().

- Constructed via `NewArchivalQueueFactory` with dependencies injected by Uber Fx, contained in `ArchivalQueueFactoryParams` [service/history/archival_queue_factory.go:58-65](), [service/history/archival_queue_factory.go:38-49]().

- Uses a common `QueueFactoryBase` constructed by `newQueueFactoryBase` that configures:
  - **HostScheduler** keyed by the current cluster name with worker counts and scheduling weights.
  - **HostPriorityAssigner** integrating namespace priorities.
  - **HostReaderRateLimiter** restricted to 15% of overall persistence max QPS for archival queue.
  - **Tracer** tagged with `ComponentQueueArchival` [service/history/archival_queue_factory.go:92-109]().

```go
ArchivalTaskPriorities = configs.ConvertWeightsToDynamicConfigValue(map[ctasks.Priority]int{
    ctasks.PriorityPreemptable: 10,
})
```

- All archival tasks are assigned the `ctasks.PriorityPreemptable` priority with a weight of 10, ensuring archival tasks are low priority and do not compete with active workflow processing [service/history/archival_queue_factory.go:29-34]().

### CreateQueue Method

- Called once per shard during History Service startup to create an archival queue.
- Constructs an archival task executor via `newArchivalTaskExecutor` which encapsulates the interface to the `archival.Archiver` client.
- Returns a `queues.scheduledQueue` instance configured for archival tasks, which are scheduled according to workflow close time (`fireTime`) [service/history/archival_queue_factory.go:112-120]().

### Archival Task Executor

- Implemented in `ArchivalQueueTaskExecutor` which fulfills the `queues.Executor` interface.
- When executing a task, it:
  1. Loads the closed workflow execution using the workflow cache in read-only mode.
  2. Calls the archival client's `Archive` method twice:
     - Once for history archival with the branch token, next event ID, and close failover version.
     - Once for visibility archival, providing the memo and search attributes fetched from the workflow's relocatable attributes.
- Receives metrics tracking and logs with appropriate tagging [service/history/archival_queue_factory.go:123-132]().

---

## Archival Task Lifecycle

This flow diagram illustrates the key stages from workflow close through archival task execution:

```mermaid
flowchart LR
    A["MutableState.CloseTransactionAsSnapshot()"] --> B["TaskGenerator\ngenerateArchivalTasks()"]
    B --> C["tasks.ArchivalTask\nCategoryArchival\nFireTime=closeTime"]
    C --> D["archivalQueueFactory\nnewScheduledQueue()"]
    D --> E["queues.ScheduledQueue\ntimerGate fires"]
    E --> F["ArchivalQueueTaskExecutor\nExecute()"]
    F --> G["archival.Archiver\nArchive(historyReq)"]
    F --> H["archival.Archiver\nArchive(visibilityReq)"]
```

1. On workflow closure, `MutableState` emits archival tasks via `TaskGenerator`.
2. These tasks, tagged with their close time as `fireTime`, enter the archival scheduled queue created by `archivalQueueFactory`.
3. The scheduled queue periodically polls and releases tasks at the correct time.
4. When dispatched, each task is executed by `ArchivalQueueTaskExecutor`.
5. The executor invokes the `archival.Archiver` interface to persist both history blobs and visibility (relocatable attributes).
  
Sources: [service/history/archival_queue_factory.go:112-212](), [service/history/queues/executable.go:180-215]()

---

## The `archival.Archiver` Interface

- This interface abstracts the underlying archival storage provider.
- Provider implementations are selected dynamically based on the configured URI scheme.
- Supported schemes and implementations include:

| Scheme          | Provider Implementation          |
|-----------------|--------------------------------|
| `filestore://`  | `filestore.HistoryArchiver`    |
| `gs://`         | `gcloud.HistoryArchiver`        |
| `s3://`         | `s3store.HistoryArchiver`       |
| `customtest://` | Custom test archiver (for testing) |

- The `ArchiverProvider` caches instantiated archivers to optimize repeated archival calls [tests/archival_test.go:122-170]().

---

## Worker Service Archival Path

Temporal’s Worker Service hosts an alternate archival path using a workflow.

### Components and Dataflow

```mermaid
graph LR
    Caller["History Service\n(transfer task executor)"] --> AC["archiver.Client\nArchive()"]
    AC --> Signal["Signal ArchiverWorkflow"]
    Signal --> AW["ArchiverWorkflow\n(service/worker/archiver/workflow.go)"]
    AW --> P["Pump\n(service/worker/archiver/pump.go)"]
    P --> H["Handler\n(service/worker/archiver/handler.go)"]
    H --> Arch["archival.Archiver\nArchive()"]
```

- **Client**: Sends archival requests to the worker by signaling the `ArchiverWorkflow` using Temporal SDK.
- **ArchiverWorkflow**: A durable workflow that receives archival requests via signals and drives archival by executing activities.
- **Pump**: Responsible for draining an in-memory queue of archival requests and feeding them into the workflow.
- **Handler**: Implements archival activities, interfacing with the archival client to persist data.

While this path remains supported, the queue-based path described earlier is preferred for scalability and operational efficiency.

Sources: [service/worker/archiver/workflow.go:~](), [service/worker/archiver/pump.go:~](), [service/worker/archiver/handler.go:~]()

---

## Metrics and Tagging

The Archiver subsystem uses custom metric tags for archival tasks.

### Task Type Tagging

- A specialized tag provider `GetArchivalTaskTypeTagValue` overrides the generic `GetTaskTypeTagValue` [service/history/queues/metrics.go:175-184]():
  - For `*tasks.ArchiveExecutionTask` archival tasks, it returns a specific tag `TaskTypeArchivalTaskArchiveExecution`.
  - For other tasks, defaults to the string representation of the task's type.

### Executed Task Metadata

- The `ExecuteResponse` from executing archival tasks contains:
  - `ExecutionMetricTags` — Key/value string pairs representing workflow execution metadata.
  - `ExecutedAsActive` — Boolean indicating if the task was executed as an active task.

These metrics assist in detailed observability of archival processing.

Sources: [service/history/queues/metrics.go:175-184](), [service/history/queues/executable.go:59-67]()

---

## Error Handling and Retries

- Archival tasks implement the `queues.Executable` retry and error handling framework.
- Transient errors cause the task to be retried with backoff, typically via policies like `reschedulePolicy`.
- If a task fails repeatedly exceeding the configured limit (`MaxUnexpectedErrorAttempts`) or if it encounters a terminal failure (`ErrTerminalTaskFailure`), it is moved to the Dead Letter Queue (DLQ) for manual inspection and remediation.
- DLQ behavior and parameters are configurable, including enabling/disabling DLQ, internal error handling, and error patterns.

Sources: [service/history/queues/executable.go:72-102](), [service/history/queues/executable.go:107-155]()

---

# Summary

The Archiver system in Temporal is a robust multi-component subsystem responsible for durable storage of closed workflow data, ensuring historical fidelity and visibility. The primary archival path is queue-driven and integrated into the History Service, utilizing the `archivalQueueFactory` and `ArchivalQueueTaskExecutor` to fetch and archive closed executions incrementally and timely.

An older workflow-driven archival path exists within the Worker Service using an archival workflow and related components.

Archival tasks are scheduled, retried, and monitored with careful rate limiting and priority assignment to avoid interfering with active workflow processing. Custom metrics and error handling mechanisms provide observability and resilience.

---

### References

- `service/history/archival_queue_factory.go`: 1-215
- `service/history/queues/executable.go`: 59-67, 72-102, 107-155
- `service/history/queues/metrics.go`: 175-184
- `service/worker/archiver/workflow.go`, `pump.go`, `handler.go`
- `tests/archival_test.go`: 44-170

Sources:  
[service/history/archival_queue_factory.go:1-214](), [service/history/queues/executable.go:59-67](), [service/history/queues/executable.go:72-102](), [service/history/queues/executable.go:107-155](), [service/history/queues/metrics.go:175-184](), [tests/archival_test.go:44-170]()

---

# Page: Scanner and Namespace Management

# Scanner and Namespace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/collection/concurrent_tx_map.go](common/collection/concurrent_tx_map.go)
- [common/persistence/history_branch_util.go](common/persistence/history_branch_util.go)
- [common/persistence/history_branch_util_mock.go](common/persistence/history_branch_util_mock.go)
- [common/persistence/history_branch_util_test.go](common/persistence/history_branch_util_test.go)
- [common/persistence/persistence-tests/cluster_metadata_manager.go](common/persistence/persistence-tests/cluster_metadata_manager.go)
- [common/persistence/persistence-tests/history_v2_persistence.go](common/persistence/persistence-tests/history_v2_persistence.go)
- [common/persistence/persistence-tests/metadata_persistence_v2.go](common/persistence/persistence-tests/metadata_persistence_v2.go)
- [common/persistence/persistence-tests/queue_persistence.go](common/persistence/persistence-tests/queue_persistence.go)
- [common/persistence/tests/history_store.go](common/persistence/tests/history_store.go)
- [common/tasks/execution_queue_scheduler_test.go](common/tasks/execution_queue_scheduler_test.go)
- [common/wideevents/namespace_lifecycle_events.go](common/wideevents/namespace_lifecycle_events.go)
- [common/wideevents/namespace_lifecycle_events_test.go](common/wideevents/namespace_lifecycle_events_test.go)
- [service/history/shard/handover_events_test.go](service/history/shard/handover_events_test.go)
- [service/history/shard/handover_tracker.go](service/history/shard/handover_tracker.go)
- [service/matching/task_gc.go](service/matching/task_gc.go)
- [service/worker/deletenamespace/activities.go](service/worker/deletenamespace/activities.go)
- [service/worker/deletenamespace/activities_test.go](service/worker/deletenamespace/activities_test.go)
- [service/worker/deletenamespace/deleteexecutions/activities.go](service/worker/deletenamespace/deleteexecutions/activities.go)
- [service/worker/deletenamespace/deleteexecutions/workflow.go](service/worker/deletenamespace/deleteexecutions/workflow.go)
- [service/worker/deletenamespace/deleteexecutions/workflow_test.go](service/worker/deletenamespace/deleteexecutions/workflow_test.go)
- [service/worker/deletenamespace/errors/errors.go](service/worker/deletenamespace/errors/errors.go)
- [service/worker/deletenamespace/fx.go](service/worker/deletenamespace/fx.go)
- [service/worker/deletenamespace/reclaimresources/activities.go](service/worker/deletenamespace/reclaimresources/activities.go)
- [service/worker/deletenamespace/reclaimresources/activities_test.go](service/worker/deletenamespace/reclaimresources/activities_test.go)
- [service/worker/deletenamespace/reclaimresources/workflow.go](service/worker/deletenamespace/reclaimresources/workflow.go)
- [service/worker/deletenamespace/reclaimresources/workflow_test.go](service/worker/deletenamespace/reclaimresources/workflow_test.go)
- [service/worker/deletenamespace/workflow.go](service/worker/deletenamespace/workflow.go)
- [service/worker/deletenamespace/workflow_test.go](service/worker/deletenamespace/workflow_test.go)
- [service/worker/migration/activities.go](service/worker/migration/activities.go)
- [service/worker/migration/activities_test.go](service/worker/migration/activities_test.go)
- [service/worker/migration/catchup_workflow.go](service/worker/migration/catchup_workflow.go)
- [service/worker/migration/catchup_workflow_test.go](service/worker/migration/catchup_workflow_test.go)
- [service/worker/migration/force_replication_workflow.go](service/worker/migration/force_replication_workflow.go)
- [service/worker/migration/force_replication_workflow_test.go](service/worker/migration/force_replication_workflow_test.go)
- [service/worker/migration/fx.go](service/worker/migration/fx.go)
- [service/worker/migration/handover_lag_summary_test.go](service/worker/migration/handover_lag_summary_test.go)
- [service/worker/migration/handover_workflow.go](service/worker/migration/handover_workflow.go)
- [service/worker/migration/handover_workflow_test.go](service/worker/migration/handover_workflow_test.go)
- [service/worker/migration/workflow_lifecycle_events.go](service/worker/migration/workflow_lifecycle_events.go)
- [service/worker/parentclosepolicy/client.go](service/worker/parentclosepolicy/client.go)
- [service/worker/parentclosepolicy/client_mock.go](service/worker/parentclosepolicy/client_mock.go)
- [service/worker/parentclosepolicy/processor.go](service/worker/parentclosepolicy/processor.go)
- [service/worker/parentclosepolicy/workflow.go](service/worker/parentclosepolicy/workflow.go)
- [service/worker/parentclosepolicy/workflow_test.go](service/worker/parentclosepolicy/workflow_test.go)
- [service/worker/scanner/executions/mutable_state_validator.go](service/worker/scanner/executions/mutable_state_validator.go)
- [service/worker/scanner/executions/scavenger.go](service/worker/scanner/executions/scavenger.go)
- [service/worker/scanner/executions/task.go](service/worker/scanner/executions/task.go)
- [service/worker/scanner/executor/executor.go](service/worker/scanner/executor/executor.go)
- [service/worker/scanner/history/scavenger.go](service/worker/scanner/history/scavenger.go)
- [service/worker/scanner/history/scavenger_test.go](service/worker/scanner/history/scavenger_test.go)
- [service/worker/scanner/scanner.go](service/worker/scanner/scanner.go)
- [service/worker/scanner/scanner_test.go](service/worker/scanner/scanner_test.go)
- [service/worker/scanner/scheduleinvariants/invariants.go](service/worker/scanner/scheduleinvariants/invariants.go)
- [service/worker/scanner/scheduleinvariants/invariants_test.go](service/worker/scanner/scheduleinvariants/invariants_test.go)
- [service/worker/scanner/scheduleinvariants/workflows.go](service/worker/scanner/scheduleinvariants/workflows.go)
- [service/worker/scanner/taskqueue/scavenger.go](service/worker/scanner/taskqueue/scavenger.go)
- [service/worker/scanner/workflow.go](service/worker/scanner/workflow.go)
- [service/worker/worker.go](service/worker/worker.go)

</details>



The Scanner and Namespace Management subsystems in Temporal form critical background processes within the Worker service. They ensure data hygiene, resource reclamation, and namespace lifecycle management, including complex cross-cluster namespace migration workflows.

This page details the implementation, data flow, and key code entities of the scanner subsystem, the Build ID scavenger, the DeleteNamespace workflow, and migration-related force-replication and handover workflows.

---

## Scanner Subsystem

The `Scanner` is a daemon subsystem responsible for full database scans to clean orphaned resources, monitor anomalies, and emit metrics for system health analytics.

### Scanner Architecture

The `Scanner` is implemented in `service/worker/scanner/scanner.go`. It initializes based on dynamic configuration several specialized scanners:

- **History Scavenger:** Scans history branches and deletes orphaned entries.
- **Executions Scavenger:** Validates executions data and expiry.
- **Build ID Scavenger:** Cleans up unused worker versioning Build IDs.
- **Task Queue Scanner:** Monitors and cleans up metadata related to task queues.
- **Schedule Invariants:** Runs checkers as independent cron workflows for schedule-condition invariants.

The configuration controlling scanner features include flags such as `HistoryScannerEnabled`, `ExecutionsScannerEnabled`, `BuildIdScavengerEnabled`, `TaskQueueScannerEnabled`, and `ScheduleInvariantsScannerOptions`.

```mermaid
graph TD
    Scanner["Scanner (service/worker/scanner/scanner.go)"]
    HistoryScavenger["History Scavenger"]
    ExecutionsScavenger["Executions Scavenger"]
    BuildIDScavenger["Build ID Scavenger"]
    TaskQueueScanner["Task Queue Scanner"]
    ScheduleInvariants["Schedule Invariants Checks"]

    Scanner --> HistoryScavenger
    Scanner --> ExecutionsScavenger
    Scanner --> BuildIDScavenger
    Scanner --> TaskQueueScanner
    Scanner --> ScheduleInvariants
```

**Key Data & Rate Limiting:**  
The history scavenger uses rate limiting to avoid overload and only processes history branches older than the configured minimal age threshold. It uses a concurrency model with worker goroutines to process paging iterations and delete history branches identified as garbage.

**Sources:** [service/worker/scanner/scanner.go:35-110](), [service/worker/scanner/history/scavenger.go:41-133]()  

---

### History Scavenger Details

Implemented as `Scavenger` in `service/worker/scanner/history/scavenger.go`, its core responsibilities are:

- Paging through history branches using a paging iterator.
- For each branch, verifying if the corresponding workflow execution is deleted by invoking `DescribeMutableState` on the History service.
- Upon detecting deleted workflows (via "Workflow Not Found" errors), safely deleting the orphaned history branch.
- Filtering by the branch's fork time to avoid race conditions with active workflows.

It maintains heartbeat details for retries and progress.

```mermaid
sequenceDiagram
    participant Scavenger
    participant HistoryStore as ExecutionManager/DB
    participant HistoryService
    Note over Scavenger: Loop over history branches with pagination
    Scavenger->>HistoryStore: Fetch history branch info
    Scavenger->>HistoryService: DescribeMutableState(branch)
    alt Workflow Not Found
        Scavenger->>HistoryStore: Delete branch
    else Workflow Found
        Scavenger->>Scavenger: Skip branch
    end
```

**Sources:** [service/worker/scanner/history/scavenger.go:117-195]()

---

### Build ID Scavenger

The Build ID scavenger identifies and deletes worker versioning Build IDs that are no longer default in their sets and have exceeded a configured non-default duration threshold. This prevents stale version IDs from cluttering the system.

Relevant configuration parameters include `RemovableBuildIdDurationSinceDefault` and `BuildIdScavengerVisibilityRPS`.

**Sources:** [service/worker/scanner/scanner.go:70-75]()

---

## Namespace Management: Deletion

Namespace deletion in Temporal is multi-phased due to the distributed nature and the need for safe resource cleanup.

### DeleteNamespace Workflow

The `DeleteNamespaceWorkflow` (defined in `service/worker/deletenamespace/workflow.go`) performs the following steps:

1. **Validation:**  
   - Ensures exactly one identifier (Namespace or NamespaceID) is set [validateParams function].  
   - Validates the namespace is not a protected system namespace and is not passive in the current cluster to avoid deletion stalling [validateNamespace].

2. **Mark Deleted:**  
   Marks the namespace as `DELETED` in the metadata store.

3. **Rename Namespace:**  
   Generates a new unique namespace name with suffix (UUID style) to free up the original name immediately.

4. **Reclaim Resources:**  
   Launches the `ReclaimResourcesWorkflow` as a child workflow with `ParentClosePolicy` set to `ABANDON`. This workflow asynchronously deletes all workflow executions and visibility records associated with the namespace.

5. **Final Workflow Completion:**  
   The delete namespace workflow completes successfully after kicking off the reclaim resources workflow.

```mermaid
graph TD
    Start["Start DeleteNamespaceWorkflow"]
    Validate["Validate Input & Namespace"]
    MarkDeleted["Mark Namespace as DELETED"]
    Rename["Rename Namespace"]
    ReclaimResources["Run ReclaimResourcesWorkflow"]
    Complete["Complete DeleteNamespaceWorkflow"]

    Start --> Validate --> MarkDeleted --> Rename --> ReclaimResources --> Complete
```

**Sources:** [service/worker/deletenamespace/workflow.go:72-176]()

---

### Resource Reclamation Workflow

The `ReclaimResourcesWorkflow` (code at `service/worker/deletenamespace/reclaimresources/workflow.go`) is responsible for deleting workflow executions and namespace records from persistence layers with optional delay support.

Key features:

- Supports `NamespaceDeleteDelay` allowing administrators to delay actual namespace deletion after execution deletion completes.
- Uses robust retry policies and activities such as `EnsureNoExecutionsAdvVisibilityActivity` and `DeleteNamespaceActivity` to ensure cleanup success.
- Emits metrics and logs lifecycle events for monitoring purposes.

```mermaid
sequenceDiagram
    participant ReclaimWf as ReclaimResourcesWorkflow
    participant DeleteExecWf as DeleteExecutionsWorkflow
    participant VisibilityMgr
    participant MetadataMgr

    ReclaimWf->>DeleteExecWf: Start DeleteExecutionsWorkflow child
    DeleteExecWf->>VisibilityMgr: Delete Executions
    DeleteExecWf->>DeleteExecWf: Return success/failure counts
    ReclaimWf->>VisibilityMgr: Ensure No Executions Exist
    alt NamespaceDeleteDelay > 0
        ReclaimWf->>ReclaimWf: Sleep for delay duration
    end
    ReclaimWf->>MetadataMgr: Delete Namespace record
```

**Sources:** [service/worker/deletenamespace/reclaimresources/workflow.go:79-192](), [service/worker/deletenamespace/reclaimresources/activities.go:90-159]()

---

### Namespace Deletion Entity Association Diagram

```mermaid
graph TD
    subgraph "Natural Language: Namespace Deletion Process"
        Start["Start Deletion"]
        Verify["Verify & Rename"]
        Reclaim["Reclaim Resources"]
        Cleanup["Final Cleanup"]
    end

    subgraph "Code Entity Space"
        DNW["DeleteNamespaceWorkflow [service/worker/deletenamespace/workflow.go]"]
        RRW["ReclaimResourcesWorkflow [service/worker/deletenamespace/reclaimresources/workflow.go]"]
        DEW["DeleteExecutionsWorkflow [service/worker/deletenamespace/deleteexecutions/workflow.go]"]
        
        RNA["RenameNamespaceActivity [service/worker/deletenamespace/activities.go]"]
        DNA["DeleteNamespaceActivity [service/worker/deletenamespace/reclaimresources/activities.go]"]
        ENEA["EnsureNoExecutionsAdvVisibilityActivity [service/worker/deletenamespace/reclaimresources/activities.go]"]
    end

    Start --> DNW
    DNW --> RNA
    DNW -- "Child Workflow" --> RRW
    RRW --> DEW
    DEW --> ENEA
    RRW --> DNA
    DNA --> Cleanup
```

---

## Namespace Migration and Force Replication

Temporal supports global namespaces spanning multiple clusters. Migration of namespaces and replication of data across clusters is facilitated by specialized workflows and activities.

### Force Replication Workflow

`ForceReplicationWorkflow`, implemented starting at `service/worker/migration/force_replication_workflow.go:119`, allows operators to forcibly replicate existing workflow executions to a target cluster. Its salient points:

- Paginates through existing workflows matching a query expression.
- For each batch, calls replication task generation functions to explicitly enqueue replication tasks based on the current workflows state.
- Optionally verifies replication success if enabled by waiting for remote cluster acknowledgment.
- Handles replication of task queue user data (worker versioning metadata) if configured.

```mermaid
sequenceDiagram
    participant ForceReplicationWF as ForceReplicationWorkflow
    participant AdminClient
    participant HistoryClient
    participant FrontendClient

    ForceReplicationWF->>HistoryClient: ListWorkflowExecutions (paginated)
    ForceReplicationWF->>AdminClient: GenerateReplicationTasks per execution batch
    alt EnableVerification = true
        ForceReplicationWF->>AdminClient: VerifyReplicationTasks against target cluster
    end
    ForceReplicationWF->>FrontendClient: Seed Task Queue User Data Replication
```

**Sources:** [service/worker/migration/force_replication_workflow.go:120-180](), [service/worker/migration/activities.go:115-219](), [service/worker/migration/fx.go:60-134]()

---

### Namespace Handover Workflow

The `NamespaceHandoverWorkflow` orchestrates the active state switchover of a namespace from one cluster to another. This ensures:

- Source cluster ceases to accept new workflow executions.
- Replication tasks are fully caught up on the target cluster.
- Smooth failover with minimal data loss risk.

It is registered as part of migration FX components alongside force replication workflows.

---

### Migration Activities Entity Association Diagram

```mermaid
graph LR
    subgraph "Migration Logic"
        Meta["Fetch Shard & Namespace Metadata"]
        RepStatus["Check Replication Lag"]
        WaitRep["Wait for catch-up replication"]
    end

    subgraph "Migration Activities [service/worker/migration/activities.go]"
        GetMeta["GetMetadata() [line 176-186]"]
        GetMaxIDs["GetMaxReplicationTaskIDs() [line 189-201]"]
        WaitRepAct["WaitReplication() [line 203-218]"]
        CheckRep["checkReplicationOnce() (internal)"]
    end

    Meta --> GetMeta
    RepStatus --> GetMaxIDs
    WaitRep --> WaitRepAct
    WaitRepAct --> CheckRep
```

---

## Key Code Entities and Their Roles

| Code Entity | File Path & Line Range | Description |
|-------------|-----------------------|-------------|
| `Scanner` | [service/worker/scanner/scanner.go:105-153]() | Main orchestrator of all scanners: history, executions, build ID, task queue, schedule invariants. |
| `Scavenger` | [service/worker/scanner/history/scavenger.go:41-133]() | Scans and deletes history branches of deleted workflows. |
| `DeleteNamespaceWorkflow` | [service/worker/deletenamespace/workflow.go:116-176]() | Coordinates namespace deletion including validation, renaming, and child reclaim workflow start. |
| `ReclaimResourcesWorkflow` | [service/worker/deletenamespace/reclaimresources/workflow.go:79-192]() | Child workflow launched to delete executions and namespace resources asynchronously. |
| `ForceReplicationWorkflow` | [service/worker/migration/force_replication_workflow.go:120-180]() | Orchestrates forced replication of workflow executions to remote cluster. |
| `activities` (Migration Activities) | [service/worker/migration/activities.go:115-219]() | Contains RPC activities for fetching metadata, generating and verifying replication tasks, waiting for replication catch-up. |
| `replicationWorkerComponent` | [service/worker/migration/fx.go:49-134]() | FX lifecycle component registering migration-related workflows and activities. |

---

# Summary

The Scanner subsystem provides comprehensive system-wide background scanning to clean and monitor resources, with specialized scavengers such as the History Scavenger and Build ID Scavenger.

Namespace management workflows handle carefully orchestrated lifecycle operations for namespaces including safe deletion and cross-cluster migration workflows like force replication and handover.

These subsystems leverage Temporal's capabilities of durable workflows, activities, child workflows, retry policies, and query/update handlers to safely manage complex distributed state.

---

**Sources:**

- service/worker/scanner/scanner.go:1-159  
- service/worker/scanner/history/scavenger.go:29-244  
- service/worker/deletenamespace/workflow.go:1-176  
- service/worker/deletenamespace/reclaimresources/workflow.go:1-192  
- service/worker/deletenamespace/reclaimresources/activities.go:20-159  
- service/worker/migration/force_replication_workflow.go:1-186  
- service/worker/migration/activities.go:1-219  
- service/worker/migration/fx.go:1-134

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/persistence/v1/queues.pb.go](api/persistence/v1/queues.pb.go)
- [common/log/tag/tags_test.go](common/log/tag/tags_test.go)
- [common/persistence/cassandra/factory.go](common/persistence/cassandra/factory.go)
- [common/persistence/cassandra/matching_task_store.go](common/persistence/cassandra/matching_task_store.go)
- [common/persistence/cassandra/version_checker.go](common/persistence/cassandra/version_checker.go)
- [common/persistence/client/factory.go](common/persistence/client/factory.go)
- [common/persistence/data_interfaces.go](common/persistence/data_interfaces.go)
- [common/persistence/data_interfaces_mock.go](common/persistence/data_interfaces_mock.go)
- [common/persistence/history_task_queue_manager.go](common/persistence/history_task_queue_manager.go)
- [common/persistence/history_task_queue_manager_test.go](common/persistence/history_task_queue_manager_test.go)
- [common/persistence/persistence_interface.go](common/persistence/persistence_interface.go)
- [common/persistence/persistence_metric_clients.go](common/persistence/persistence_metric_clients.go)
- [common/persistence/persistence_rate_limited_clients.go](common/persistence/persistence_rate_limited_clients.go)
- [common/persistence/persistence_retryable_clients.go](common/persistence/persistence_retryable_clients.go)
- [common/persistence/queue_v2.go](common/persistence/queue_v2.go)
- [common/persistence/sql/factory.go](common/persistence/sql/factory.go)
- [common/persistence/sql/sqlplugin/mysql/db.go](common/persistence/sql/sqlplugin/mysql/db.go)
- [common/persistence/sql/sqlplugin/postgresql/db.go](common/persistence/sql/sqlplugin/postgresql/db.go)
- [common/persistence/sql/version_checker.go](common/persistence/sql/version_checker.go)
- [common/persistence/task_manager.go](common/persistence/task_manager.go)
- [common/persistence/tests/history_task_queue_manager_test_suite.go](common/persistence/tests/history_task_queue_manager_test_suite.go)
- [common/util/error_type.go](common/util/error_type.go)
- [proto/internal/temporal/server/api/persistence/v1/queues.proto](proto/internal/temporal/server/api/persistence/v1/queues.proto)

</details>



This page describes the persistence layer abstraction used throughout the Temporal server: the interface hierarchy, how managers are constructed by the client factory, the wrapper client stack that adds metrics, rate limiting, and retries, and which database backends are supported.

For details on how workflow execution state and history events are stored and serialized, see [Execution and History Storage](#6.1). For the Cassandra/SQL schema implementations and fault injection testing, see [Database Implementations](#6.2). For the visibility-specific store (Elasticsearch, SQL visibility), see [Visibility Store](#6.3).

---

## Overview

The persistence layer in Temporal is designed as a two-tier abstraction that cleanly separates backend implementations from higher-level persistence management:

1. **`DataStoreFactory`**: A backend-specific interface implemented by datastores such as Cassandra or SQL, responsible for vending low-level store objects like `ShardStore`, `ExecutionStore`, `TaskStore`, etc. This abstraction allows flexibility in supporting multiple backend databases in a uniform manner. [common/persistence/persistence_interface.go:30-51]()

2. **`Factory`** (in `common/persistence/client`): A higher-level factory that wraps these raw stores with functionality for serialization, and decorates them with rate-limiting, metrics instrumentation, and retry policies before they are handed off to the Temporal server components and services. [common/persistence/client/factory.go:27-48]()

All Temporal services obtain their persistence managers via the `client.Factory` interface, which isolates database-specific details from consuming services. 

---

## Interface Architecture

**Diagram: Two-tier persistence interface hierarchy**

```mermaid
graph TD
    F["client.Factory\ncommon/persistence/client/factory.go"]
    DSF["persistence.DataStoreFactory\ncommon/persistence/persistence_interface.go"]
    
    F -->|"wraps"| DSF
    
    DSF -->|"NewTaskStore()"| SS["persistence.TaskStore"]
    DSF -->|"NewShardStore()"| ES["persistence.ShardStore"]
    DSF -->|"NewExecutionStore()"| TS["persistence.ExecutionStore"]
    DSF -->|"NewFairTaskStore()"| FTS["persistence.TaskStore (fair)"]
    DSF -->|"NewMetadataStore()"| MS["persistence.MetadataStore"]
    DSF -->|"NewClusterMetadataStore()"| CMS["persistence.ClusterMetadataStore"]
    DSF -->|"NewQueue(queueType)"| Q["persistence.Queue"]
    DSF -->|"NewQueueV2()"| QV2["persistence.QueueV2"]
    DSF -->|"NewNexusEndpointStore()"| NES["persistence.NexusEndpointStore"]
    
    F -->|"NewShardManager()"| SM["persistence.ShardManager"]
    F -->|"NewExecutionManager()"| EM["persistence.ExecutionManager"]
    F -->|"NewTaskManager()"| TM["persistence.TaskManager"]
    F -->|"NewFairTaskManager()"| FTM["persistence.FairTaskManager"]
    F -->|"NewMetadataManager()"| MM["persistence.MetadataManager"]
    F -->|"NewClusterMetadataManager()"| CMM["persistence.ClusterMetadataManager"]
    F -->|"NewNamespaceReplicationQueue()"| NRQ["persistence.NamespaceReplicationQueue"]
    F -->|"NewHistoryTaskQueueManager()"| HTQM["persistence.HistoryTaskQueueManager"]
    F -->|"NewNexusEndpointManager()"| NEM["persistence.NexusEndpointManager"]
```

This hierarchy shows how the low-level `DataStoreFactory` vends core stores, which are then wrapped and enhanced by the higher-level `client.Factory` to produce managers used by services.

Sources: [common/persistence/client/factory.go:27-48](), [common/persistence/persistence_interface.go:30-51]()

---

## Persistence Manager Inventory

At the manager level, the Temporal services interact with interfaces that wrap the underlying stores. Below is a table summarizing the key managers, the underlying store interfaces they wrap, and the primary Temporal service consumers:

| Manager Interface            | Underlying Store          | Primary Consumer                 |
|-----------------------------|--------------------------|--------------------------------|
| `ShardManager`              | `ShardStore`              | History Service (manages shard lifecycle & ownership)           |
| `ExecutionManager`          | `ExecutionStore`          | History Service (manages workflow mutable state, history, and execution tasks)  |
| `TaskManager`               | `TaskStore`               | Matching Service (manages standard task queues)                 |
| `FairTaskManager`           | `TaskStore` (fair)        | Matching Service (manages fair priority task queues)            |
| `MetadataManager`           | `MetadataStore`           | All services (for namespace registry and metadata)              |
| `ClusterMetadataManager`    | `ClusterMetadataStore`    | All services (for cluster metadata and membership)              |
| `NamespaceReplicationQueue` | `Queue`                   | Worker Service (handles namespace replication queue)            |
| `HistoryTaskQueueManager`   | `QueueV2`                 | History Service (manages history DLQ and replication tasks)     |
| `NexusEndpointManager`      | `NexusEndpointStore`      | Frontend Service (manages Nexus endpoint metadata)              |

This organization allows Temporal to separate concerns by service and functionality while ensuring a consistent persistence abstraction.

Sources: [common/persistence/client/factory.go:27-48](), [common/persistence/persistence_interface.go:30-150](), [common/persistence/task_manager.go:20-34]()

---

## The Client Wrapper Stack

Temporals' `client.Factory` wraps the raw persistence store implementations into a stack of decorator clients that add additional functionalities such as:

- **Rate limiting**: To enforce quotas at multiple granularities (`system`, `namespace`, and `shard`), temporal applies rate limiting on persistence requests before they reach the database [common/persistence/client/factory.go:58-60](), [common/persistence/persistence_rate_limited_clients.go:107-190]().
- **Metrics and health signals**: Each persistence call is instrumented to emit relevant metrics and track health signals (latency, errors) which also feed into dynamic rate limiting decisions [common/persistence/persistence_metric_clients.go:79-167]().
- **Retry logic**: Persistence requests are wrapped with retryable clients which implement robust retry policies on transient persistence errors [common/persistence/client/factory.go:19](), [common/persistence/persistence_retryable_clients.go]().

This stack ensures reliability and observability of persistence operations transparently to consuming code.

**Diagram: Wrapper client stack for ExecutionManager**

```mermaid
graph BT
    RAW["executionManagerImpl\npersistence.NewExecutionManager(...)"]
    RL["executionRateLimitedPersistenceClient\nNewExecutionPersistenceRateLimitedClient(...)"]
    MET["executionPersistenceClient\nNewExecutionPersistenceMetricsClient(...)"]
    RET["executionPersistenceRetryableClient\nNewExecutionPersistenceRetryableClient(...)"]

    RAW --> RL
    RL --> MET
    MET --> RET

    RL -- "systemRateLimiter\nnamespaceRateLimiter\nshardRateLimiter" --> RL
    MET -- "metricsHandler\nhealthSignals\nenableDataLossMetrics" --> MET
    RET -- "retryPolicy\nIsPersistenceTransientError" --> RET
```

Sources: [common/persistence/client/factory.go:108-160](), [common/persistence/persistence_metric_clients.go:20-68](), [common/persistence/persistence_rate_limited_clients.go:107-190]()

---

## DataStoreFactory Implementations

The persistence layer supports multiple backend implementations, each offering a concrete `DataStoreFactory` that creates backend-specific store objects.

**Diagram: Backend factory implementations and their stores**

```mermaid
graph LR
    subgraph "Cassandra Backend"
        CF["cassandra.Factory\ncommon/persistence/cassandra/factory.go"]
        CF -->|"NewTaskStore()"| CMTS["NewMatchingTaskStore (fair=false)"]
        CF -->|"NewFairTaskStore()"| CMFTS["NewMatchingTaskStore (fair=true)"]
        CF -->|"NewShardStore()"| CSS["NewShardStore"]
        CF -->|"NewMetadataStore()"| CMeta["NewMetadataStore"]
        CF -->|"NewClusterMetadataStore()"| CCM["NewClusterMetadataStore"]
        CF -->|"NewExecutionStore()"| CEX["NewExecutionStore"]
        CF -->|"NewQueue()"| CQ["NewQueueStore"]
        CF -->|"NewQueueV2()"| CQV2["NewQueueV2Store"]
        CF -->|"NewNexusEndpointStore()"| CNE["NewNexusEndpointStore"]
    end

    subgraph "SQL Backend"
        SF["sql.Factory\ncommon/persistence/sql/factory.go"]
        SF -->|"NewTaskStore()"| SMTS["newTaskPersistence (fair=false)"]
        SF -->|"NewFairTaskStore()"| SMFTS["newTaskPersistence (fair=true)"]
        SF -->|"NewShardStore()"| SSS["newShardPersistence"]
        SF -->|"NewMetadataStore()"| SMeta["newMetadataPersistenceV2"]
        SF -->|"NewClusterMetadataStore()"| SCM["newClusterMetadataPersistence"]
        SF -->|"NewExecutionStore()"| SEX["NewSQLExecutionStore"]
        SF -->|"NewQueue()"| SQ["newQueue"]
        SF -->|"NewQueueV2()"| SQV2["NewQueueV2"]
        SF -->|"NewNexusEndpointStore()"| SNE["NewSqlNexusEndpointStore"]
    end
```

### Cassandra Factory

- Implemented by `cassandra.Factory` [common/persistence/cassandra/factory.go:19-126](), this factory manages a Cassandra session (`commongocql.Session`) and vends stores backed by Cassandra tables.
- Task store implementations include a "fair" variant for priority task queue support, selectable by a flag.
- Key implementations include `NewMatchingTaskStore` for tasks, `NewShardStore` for shard metadata, and others following Cassandra’s data modeling.
- Provides factory methods to produce task, shard, metadata, execution, queue, and Nexus endpoint stores backed by Cassandra.

### SQL Factory

- Implemented by `sql.Factory` [common/persistence/sql/factory.go:18-157](), this factory manages a reference counted SQL connection pool (`DbConn`) which supports MySQL and PostgreSQL.
- Uses a shared connection pool optimized for multiple store instances.
- Vends store implementations such as `newTaskPersistence`, `newShardPersistence`, and `NewSQLExecutionStore` that manage persistence in relational schemas.
- Also produces queue and Nexus endpoint store implementations backed by relational databases.
  
Sources: [common/persistence/cassandra/factory.go:17-126](), [common/persistence/sql/factory.go:16-157]()

---

## Supported Database Backends

| Backend        | Package                         | Config Type         | Version Check                          |
|----------------|--------------------------------|---------------------|--------------------------------------|
| Cassandra      | `common/persistence/cassandra` | `config.Cassandra`  | `CheckCompatibleVersion` function verifies schema compatibility at startup [common/persistence/cassandra/version_checker.go:39-62]() |
| SQL (MySQL/PostgreSQL) | `common/persistence/sql`        | `config.SQL`        | `CheckCompatibleVersion` using `sqlplugin` validated schemas [common/persistence/sql/version_checker.go:38-44]() |

Both backends incorporate schema version checks invoked during service startup to ensure the deployed database schema is compatible with the server code.

Sources: [common/persistence/cassandra/version_checker.go:1-62](), [common/persistence/sql/factory.go:162-176]()

---

## Factory Construction Flow

The following sequence diagram illustrates the flow of control and creation of persistence managers by the `client.factoryImpl`:

```mermaid
sequenceDiagram
    participant SVC as "Service (e.g. History)"
    participant CF as "client.factoryImpl"
    participant DSF as "persistence.DataStoreFactory"
    participant CORE as "Manager Implementation"
    participant RL as "RateLimitedClient"
    participant MET as "MetricsClient"
    participant RET as "RetryableClient"

    SVC->>CF: "NewTaskManager()"
    CF->>DSF: "NewTaskStore()"
    DSF-->>CF: "TaskStore"
    CF->>CORE: "persistence.NewTaskManager(store, serializer)"
    CORE-->>CF: "TaskManager"
    CF->>RL: "NewTaskPersistenceRateLimitedClient(...)"
    RL-->>CF: "TaskManager"
    CF->>MET: "NewTaskPersistenceMetricsClient(...)"
    MET-->>CF: "TaskManager"
    CF->>RET: "NewTaskPersistenceRetryableClient(...)"
    RET-->>CF: "TaskManager"
    CF-->>SVC: "TaskManager (fully wrapped)"
```

This flow is representative for other managers (`ExecutionManager`, `ShardManager`, etc.) and shows how the initial low-level store is wrapped through multiple decorator clients that add layers of functionality.

Sources: [common/persistence/client/factory.go:109-123](), [common/persistence/task_manager.go:26-34]()

---

This high-level overview provides a comprehensive understanding of the persistence abstraction in Temporal. For implementation specifics and details on components like execution and history storage, database schema, and visibility store mechanics, please refer to the child pages:

- [Execution and History Storage](#6.1)
- [Database Implementations](#6.2)
- [Visibility Store](#6.3)

Sources:  
- [common/persistence/client/factory.go:1-152]()  
- [common/persistence/persistence_interface.go:1-132]()  
- [common/persistence/cassandra/factory.go:1-126]()  
- [common/persistence/sql/factory.go:1-157]()  
- [common/persistence/persistence_metric_clients.go:1-187]()  
- [common/persistence/persistence_rate_limited_clients.go:1-191]()  
- [common/persistence/cassandra/version_checker.go:1-62]()

---

# Page: Execution and History Storage

# Execution and History Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/persistence/cassandra/errors.go](common/persistence/cassandra/errors.go)
- [common/persistence/cassandra/errors_test.go](common/persistence/cassandra/errors_test.go)
- [common/persistence/cassandra/history_store.go](common/persistence/cassandra/history_store.go)
- [common/persistence/cassandra/mutable_state_store.go](common/persistence/cassandra/mutable_state_store.go)
- [common/persistence/cassandra/mutable_state_task_store.go](common/persistence/cassandra/mutable_state_task_store.go)
- [common/persistence/execution_manager.go](common/persistence/execution_manager.go)
- [common/persistence/history_branch_util.go](common/persistence/history_branch_util.go)
- [common/persistence/history_branch_util_mock.go](common/persistence/history_branch_util_mock.go)
- [common/persistence/history_branch_util_test.go](common/persistence/history_branch_util_test.go)
- [common/persistence/history_manager.go](common/persistence/history_manager.go)
- [common/persistence/history_manager_util.go](common/persistence/history_manager_util.go)
- [common/persistence/mock/store_mock.go](common/persistence/mock/store_mock.go)
- [common/persistence/persistence-tests/cluster_metadata_manager.go](common/persistence/persistence-tests/cluster_metadata_manager.go)
- [common/persistence/persistence-tests/history_v2_persistence.go](common/persistence/persistence-tests/history_v2_persistence.go)
- [common/persistence/persistence-tests/metadata_persistence_v2.go](common/persistence/persistence-tests/metadata_persistence_v2.go)
- [common/persistence/persistence-tests/queue_persistence.go](common/persistence/persistence-tests/queue_persistence.go)
- [common/persistence/sql/errors.go](common/persistence/sql/errors.go)
- [common/persistence/sql/execution.go](common/persistence/sql/execution.go)
- [common/persistence/sql/execution_tasks.go](common/persistence/sql/execution_tasks.go)
- [common/persistence/sql/execution_util.go](common/persistence/sql/execution_util.go)
- [common/persistence/sql/history_store.go](common/persistence/sql/history_store.go)
- [common/persistence/tests/execution_mutable_state.go](common/persistence/tests/execution_mutable_state.go)
- [common/persistence/tests/execution_mutable_state_task.go](common/persistence/tests/execution_mutable_state_task.go)
- [common/persistence/tests/history_store.go](common/persistence/tests/history_store.go)
- [common/persistence/tests/util.go](common/persistence/tests/util.go)
- [common/softassert/serviceerror.go](common/softassert/serviceerror.go)
- [service/history/api/get_history_util.go](service/history/api/get_history_util.go)
- [service/worker/scanner/history/scavenger.go](service/worker/scanner/history/scavenger.go)
- [service/worker/scanner/history/scavenger_test.go](service/worker/scanner/history/scavenger_test.go)

</details>



## Purpose and Scope

This document explains how workflow execution state and history events are persisted in Temporal's storage layer. It covers the `ExecutionManager` and `HistoryManager` interfaces, the serialization of mutable state, the branched tree structure for history events, history task management, and the replication Dead Letter Queue (DLQ).

Temporal uses an event-sourcing model where the "source of truth" is the append-only history log. However, to enable efficient processing without replaying the entire history on every step, it maintains a **Mutable State** (snapshot of current state). The persistence layer ensures that history events and mutable state updates are committed atomically within a shard-level transaction.

---

## ExecutionManager Architecture

The `ExecutionManager` interface is the primary entry point for the History Service to interact with persistence. It is implemented by `executionManagerImpl`, which coordinates serialization, stats computation, and caching before delegating to the low-level `ExecutionStore`.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Service Layer"
        H["history.Handler (service/history/handler.go)"]
        TI["TransactionImpl (service/history/workflow/transaction_impl.go)"]
    end

    subgraph "Persistence Manager (Code Space)"
        EM["executionManagerImpl (common/persistence/execution_manager.go)"]
        Serializer["serialization.Serializer (common/persistence/serialization/serializer.go)"]
    end

    subgraph "Store Layer (Interface Space)"
        ES_I["ExecutionStore (common/persistence/persistence_interface.go)"]
    end

    subgraph "Implementation Layer"
        SQL["sqlExecutionStore (common/persistence/sql/execution.go)"]
        Cassandra["cassandra.ExecutionStore (common/persistence/cassandra/execution_store.go)"]
    end

    TI -- "Calls" --> EM
    EM -- "Uses" --> Serializer
    EM -- "Delegates to" --> ES_I
    ES_I -- "Implemented by" --> SQL
    ES_I -- "Implemented by" --> Cassandra
```

### Key Components

| Component               | Definition                                             | Role                                                                           |
|-------------------------|--------------------------------------------------------|--------------------------------------------------------------------------------|
| `executionManagerImpl`  | [common/persistence/execution_manager.go:29-38]()     | Orchestrates serialization and rollback logic for history size tracking         |
| `ExecutionStore`        | [common/persistence/persistence_interface.go:116-155]() | Low-level interface for CRUD operations on workflow executions and tasks       |
| `historySizeRollback`   | [common/persistence/execution_manager.go:77-102]()    | Ensures `HistorySize` stats are reverted if a database write fails              |
| `TransactionImpl`       | [service/history/workflow/transaction_impl.go:36-51]()| Bridges the History engine to the persistence manager                           |

**Sources:** [common/persistence/execution_manager.go:29-60](), [common/persistence/persistence_interface.go:116-155](), [service/history/workflow/transaction_impl.go:36-51]()

---

## Workflow State Persistence

Temporal persists workflow state in three primary modes:
- **Creation**
- **Update (Mutation)**
- **Conflict Resolution (Snapshot)**

### WorkflowSnapshot vs WorkflowMutation

- **WorkflowSnapshot**: A complete representation of the workflow state. It is used for creating new workflows (`CreateWorkflowExecution`) and conflict resolution workflows (`ConflictResolveWorkflowExecution`) [common/persistence/execution_manager.go:105-166]() and [common/persistence/execution_manager.go:273-417]().

- **WorkflowMutation**: An incremental delta representing mutative changes since the last persisted state. Used in `UpdateWorkflowExecution` to minimize I/O by updating only modified parts such as new timers or completed activities [common/persistence/execution_manager.go:168-271]().

### Atomic Task Generation and Persistence

Workflow persistence operations generate multiple task types (Transfer, Timer, Visibility, Replication) to drive workflow progress and system operations. These tasks are serialized as blobs and committed atomically within the same database transaction as the mutable state update to guarantee consistency.

### Data Flow - Workflow Execution Update

```mermaid
sequenceDiagram
    participant TI as TransactionImpl
    participant EM as executionManagerImpl
    participant Ser as Serializer
    participant ES as ExecutionStore (SQL/Cassandra)

    TI->>EM: UpdateWorkflowExecution(request)
    EM->>Ser: SerializeWorkflowMutation(mutation)
    EM->>Ser: SerializeWorkflowEvents(events)
    EM->>ES: UpdateWorkflowExecution(InternalRequest)
    Note over ES: DB Transaction Start
    ES->>ES: Update Executions Table
    ES->>ES: Insert New Tasks (Transfer/Timer/etc)
    ES->>ES: Append History Nodes
    Note over ES: DB Transaction Commit
    ES-->>EM: Success
    EM-->>TI: Response (with Stats)
```

**Sources:** [common/persistence/execution_manager.go:168-271](), [service/history/workflow/transaction_impl.go:167-200](), [common/persistence/serialization/serializer.go:60-68]()

---

## History Event Storage and Branching

Temporal stores history events in a **branched tree structure**. This design supports advanced workflow features such as Reset and allows for branching history at a specific event.

### Branching and Forking

A new history branch can be forked from an existing branch using `ForkHistoryBranch`. This API takes a branch token and fork node ID to calculate the lineage of the new branch.

1. **Parse Branch Token**: The opaque branch token is parsed via `HistoryBranchUtil` to extract structured branch info.

2. **Calculate Ancestors**: If the fork node ID is less than the starting node of the current branch, the new branch inherits appropriate ancestors trimmed at the fork node ID. Otherwise, it extends the ancestry by including the current branch segment [common/persistence/history_manager.go:37-78]().

3. **Update Branch Token**: A new `HistoryBranch` info is created and applied to update the original token with the new branch ID and fork run ID [common/persistence/history_manager.go:79-95]().

```mermaid
flowchart TD
    A[Client Request: ForkHistoryBranchRequest] --> B[Parse ForkBranchToken]
    B --> C{ForkNodeID < BeginNodeID?}
    C -->|Yes| D[Copy ancestors and trim at ForkNodeID]
    C -->|No| E[Append current branch ancestor range]
    D --> F[Create new HistoryBranch with new BranchID]
    E --> F
    F --> G[Update BranchToken with new HistoryBranch info]
    G --> H[Persist Forked HistoryBranch via ExecutionStore.ForkHistoryBranch]
    H --> I[Return NewBranchToken to caller]
```

### History Branch Deletion and Trimming

- **DeleteHistoryBranch** removes a history branch and its unreferenced ancestors, applying reference-count style pruning to ensure no branches still refer to deleted parts [common/persistence/history_manager.go:130-210]().

- **TrimHistoryBranch** is used for cleanup of uncommitted/partial history data, typically after failover or corrupted branches [common/persistence/history_manager.go:212-280]().

**Sources:** [common/persistence/history_manager.go:37-127](), [common/persistence/history_manager.go:130-210](), [common/persistence/history_manager.go:212-280]()

---

## Replication Task Dead Letter Queue (DLQ)

The Replication DLQ is a per-shard queue that stores replication tasks that cannot be successfully applied by a cluster after multiple retries.

- **PutReplicationTaskToDLQ**: When replication processing fails repeatedly (e.g., due to corruption or version mismatch), the task is moved into the DLQ to allow operational inspection and manual recovery.

- The `ExecutionManager` exposes APIs to read from, delete from, and merge (replay) DLQ tasks as part of the administrative tooling [common/persistence/persistence_interface.go:146-154]().

- The DLQ task’s identifiers—such as `QueueType`, `QueueCategory`, `SourceCluster`, and `TargetCluster`—encapsulated in a `QueueKey` support precise filtering and operations [tests/dlq_test.go:156-161]().

- CLI tools like `tdbg` support commands such as `dlq read` and `dlq merge` for DLQ management.

**Sources:** [common/persistence/persistence_interface.go:146-154](), [tests/dlq_test.go:156-161](), [tests/dlq_test.go:216-224]()

---

## Serialization and Statistics

The persistence layer uses protobuf-based serialization with explicit encoding metadata for all workflow state components.

- **Serializer** converts protobuf messages such as `WorkflowExecutionInfo`, `WorkflowExecutionState`, and history event batches into binary blobs with encoding info (e.g., Proto3, JSON) [common/persistence/serialization/serializer.go:109-112]().

- **History Size Accounting**: When appending new history events and mutable state mutants, size deltas are computed (count and byte size), tracked in `HistoryStatistics`.

- **Rollback Logic**: To prevent double counting of history size during retries (e.g., failed creates retried), the `historySizeRollback` abstraction reverts applied increments in the shared mutable state if an error occurs after serialization [common/persistence/execution_manager.go:77-102]().

- **Metrics and Observable Status**: The system emits detailed metrics covering things like activity info size, timer info size, buffered events size, and overall history size growth using `emitMutableStateStatus` [service/history/workflow/metrics.go:37-87]().

```mermaid
graph TB
    EM["executionManagerImpl"]
    Ser["Serializer"]
    HSR["HistoryStatistics Record"]
    RRB["historySizeRollback"]
    DB["ExecutionStore (SQL/Cassandra)"]

    EM -- "Serialize mutable state & history events" --> Ser
    Ser -- "Calculate size diffs" --> HSR
    EM -- "Track HistorySize increments" --> RRB
    RRB -- "Revert if error" --> EM
    EM -- "Persist via ExecutionStore" --> DB
```

**Sources:** [common/persistence/execution_manager.go:114-125](), [service/history/workflow/metrics.go:37-87](), [common/persistence/serialization/serializer.go:109-112](), [common/persistence/execution_manager.go:77-102]()

---

# Summary Diagram Linking Concepts and Code Entities

```mermaid
graph LR
    WorkflowExecution["Workflow Execution (Mutable State)"]
    HistoryEvents["History Events"]
    HistoryBranches["Branched History Structure"]
    ReplicationDLQ["Replication Dead Letter Queue"]

    ExecutionManager["executionManagerImpl (exection_manager.go)"]
    HistoryManager["HistoryManager Interface"]
    Serializer["serialization.Serializer"]
    ExecutionStore["ExecutionStore Interface"]
    HistoryStore["HistoryStore Interface"]

    WorkflowExecution -- "Serialized via" --> Serializer
    HistoryEvents -- "Stored in branches managed by" --> HistoryManager
    ReplicationDLQ -- "Managed through ExecutionManager DLQ APIs" --> ExecutionManager

    ExecutionManager -- "Delegates persistence work to" --> ExecutionStore
    HistoryManager -- "Delegates history branch ops to" --> HistoryStore

    ExecutionStore -- "Implemented by" --> SQLExecutionStore["SQL Execution Store (sql/execution.go)"]
    ExecutionStore -- "Implemented by" --> CassandraExecutionStore["Cassandra Execution Store (cassandra/execution_store.go)"]

    HistoryStore -- "Implemented by" --> SQLHistoryStore["SQL History Store (sql/history_store.go)"]
    HistoryStore -- "Implemented by" --> CassandraHistoryStore["Cassandra History Store (cassandra/history_store.go)"]
```

**Sources:** [common/persistence/execution_manager.go:29-60](), [common/persistence/history_manager.go:37-127](), [common/persistence/persistence_interface.go:116-155](), [common/persistence/sql/execution.go:20-201](), [common/persistence/sql/history_store.go:5-200]()

---

# Conclusion

This page detailed the core components responsible for persisting workflow execution state and history events within Temporal. The `ExecutionManager` orchestrates serialization, size tracking, and caching, delegating to the `ExecutionStore` implementations for durable storage. History events are stored in a branched tree structure to support workflow resets and other advanced operations. The Replication DLQ mechanism safeguards against persistent replication errors. Understanding this storage subsystem is critical for extending, debugging, and operating the Temporal service.

---

# Page: Database Implementations

# Database Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/log/tag/zap_tag.go](common/log/tag/zap_tag.go)
- [common/persistence/client/factory_test.go](common/persistence/client/factory_test.go)
- [common/persistence/client/fx.go](common/persistence/client/fx.go)
- [common/persistence/client/health_request_rate_limiter.go](common/persistence/client/health_request_rate_limiter.go)
- [common/persistence/client/persistence_rate_limited_clients_test.go](common/persistence/client/persistence_rate_limited_clients_test.go)
- [common/persistence/client/quotas.go](common/persistence/client/quotas.go)
- [common/persistence/health_signal_aggregator.go](common/persistence/health_signal_aggregator.go)
- [common/persistence/health_signal_aggregator_test.go](common/persistence/health_signal_aggregator_test.go)
- [common/persistence/noop_health_signal_aggregator.go](common/persistence/noop_health_signal_aggregator.go)
- [common/persistence/persistence-tests/elasticsearch_test_cluster.go](common/persistence/persistence-tests/elasticsearch_test_cluster.go)
- [common/persistence/persistence-tests/persistence_test_base.go](common/persistence/persistence-tests/persistence_test_base.go)
- [common/persistence/persistence-tests/setup.go](common/persistence/persistence-tests/setup.go)
- [common/persistence/persistencetest/queues.go](common/persistence/persistencetest/queues.go)
- [common/persistence/persistencetest/queues_test.go](common/persistence/persistencetest/queues_test.go)
- [common/persistence/queue_v2_util_test.go](common/persistence/queue_v2_util_test.go)
- [common/persistence/sql/cluster_metadata.go](common/persistence/sql/cluster_metadata.go)
- [common/persistence/sql/common.go](common/persistence/sql/common.go)
- [common/persistence/sql/queue.go](common/persistence/sql/queue.go)
- [common/persistence/sql/sqlplugin/cluster_metadata.go](common/persistence/sql/sqlplugin/cluster_metadata.go)
- [common/persistence/sql/sqlplugin/db_handle.go](common/persistence/sql/sqlplugin/db_handle.go)
- [common/persistence/sql/sqlplugin/db_handle_test.go](common/persistence/sql/sqlplugin/db_handle_test.go)
- [common/persistence/sql/sqlplugin/db_metrics.go](common/persistence/sql/sqlplugin/db_metrics.go)
- [common/persistence/sql/sqlplugin/interfaces.go](common/persistence/sql/sqlplugin/interfaces.go)
- [common/persistence/sql/sqlplugin/mysql/cluster_metadata.go](common/persistence/sql/sqlplugin/mysql/cluster_metadata.go)
- [common/persistence/sql/sqlplugin/mysql/plugin.go](common/persistence/sql/sqlplugin/mysql/plugin.go)
- [common/persistence/sql/sqlplugin/mysql/queue.go](common/persistence/sql/sqlplugin/mysql/queue.go)
- [common/persistence/sql/sqlplugin/mysql/session/session.go](common/persistence/sql/sqlplugin/mysql/session/session.go)
- [common/persistence/sql/sqlplugin/mysql/session/session_test.go](common/persistence/sql/sqlplugin/mysql/session/session_test.go)
- [common/persistence/sql/sqlplugin/postgresql/cluster_metadata.go](common/persistence/sql/sqlplugin/postgresql/cluster_metadata.go)
- [common/persistence/sql/sqlplugin/postgresql/plugin.go](common/persistence/sql/sqlplugin/postgresql/plugin.go)
- [common/persistence/sql/sqlplugin/postgresql/queue.go](common/persistence/sql/sqlplugin/postgresql/queue.go)
- [common/persistence/sql/sqlplugin/postgresql/session/session.go](common/persistence/sql/sqlplugin/postgresql/session/session.go)
- [common/persistence/sql/sqlplugin/postgresql/session/session_test.go](common/persistence/sql/sqlplugin/postgresql/session/session_test.go)
- [common/persistence/sql/sqlplugin/queue_message.go](common/persistence/sql/sqlplugin/queue_message.go)
- [common/persistence/sql/sqlplugin/queue_metadata.go](common/persistence/sql/sqlplugin/queue_metadata.go)
- [common/persistence/sql/sqlplugin/sqlite/cluster_metadata.go](common/persistence/sql/sqlplugin/sqlite/cluster_metadata.go)
- [common/persistence/tests/cassandra_test.go](common/persistence/tests/cassandra_test.go)
- [common/persistence/tests/cassandra_test_util.go](common/persistence/tests/cassandra_test_util.go)
- [common/persistence/tests/elasticsearch_test.go](common/persistence/tests/elasticsearch_test.go)
- [common/persistence/tests/mysql_test.go](common/persistence/tests/mysql_test.go)
- [common/persistence/tests/mysql_test_util.go](common/persistence/tests/mysql_test_util.go)
- [common/persistence/tests/postgresql_test.go](common/persistence/tests/postgresql_test.go)
- [common/persistence/tests/postgresql_test_util.go](common/persistence/tests/postgresql_test_util.go)
- [common/persistence/tests/sqlite_test.go](common/persistence/tests/sqlite_test.go)
- [common/persistence/tests/visibility_persistence_suite.go](common/persistence/tests/visibility_persistence_suite.go)
- [common/rpc/interceptor/mask_internal_error.go](common/rpc/interceptor/mask_internal_error.go)
- [common/rpc/interceptor/mask_internal_error_test.go](common/rpc/interceptor/mask_internal_error_test.go)
- [common/rpc/interceptor/service_error_interceptor.go](common/rpc/interceptor/service_error_interceptor.go)
- [common/rpc/interceptor/service_error_interceptor_test.go](common/rpc/interceptor/service_error_interceptor_test.go)
- [schema/cassandra/temporal/schema.cql](schema/cassandra/temporal/schema.cql)
- [schema/cassandra/temporal/versioned/v1.0/schema.cql](schema/cassandra/temporal/versioned/v1.0/schema.cql)
- [schema/cassandra/temporal/versioned/v1.4/cluster_metadata.cql](schema/cassandra/temporal/versioned/v1.4/cluster_metadata.cql)
- [schema/cassandra/temporal/versioned/v1.4/executions.cql](schema/cassandra/temporal/versioned/v1.4/executions.cql)
- [schema/cassandra/temporal/versioned/v1.4/manifest.json](schema/cassandra/temporal/versioned/v1.4/manifest.json)
- [schema/cassandra/version.go](schema/cassandra/version.go)
- [schema/elasticsearch/visibility/index_template_v7.json](schema/elasticsearch/visibility/index_template_v7.json)
- [schema/embed.go](schema/embed.go)
- [schema/mysql/v8/temporal/schema.sql](schema/mysql/v8/temporal/schema.sql)
- [schema/mysql/v8/version.go](schema/mysql/v8/version.go)
- [schema/mysql/v8/visibility/schema.sql](schema/mysql/v8/visibility/schema.sql)
- [schema/mysql/v8/visibility/versioned/v1.2/advanced_visibility.sql](schema/mysql/v8/visibility/versioned/v1.2/advanced_visibility.sql)
- [schema/postgresql/v12/temporal/schema.sql](schema/postgresql/v12/temporal/schema.sql)
- [schema/postgresql/v12/version.go](schema/postgresql/v12/version.go)
- [schema/postgresql/v12/visibility/schema.sql](schema/postgresql/v12/visibility/schema.sql)
- [schema/postgresql/v12/visibility/versioned/v1.2/advanced_visibility.sql](schema/postgresql/v12/visibility/versioned/v1.2/advanced_visibility.sql)
- [schema/sqlite/setup.go](schema/sqlite/setup.go)
- [schema/sqlite/v3/temporal/schema.sql](schema/sqlite/v3/temporal/schema.sql)
- [schema/sqlite/v3/visibility/schema.sql](schema/sqlite/v3/visibility/schema.sql)
- [schema/sqlite/version.go](schema/sqlite/version.go)

</details>



This page details the backend database implementations used by the Temporal server for durable workflow orchestration state management. It covers the Cassandra and SQL store implementations, schema management tooling, connection pooling, and fault injection mechanisms. The focus is on how these implementations integrate with Temporal's persistence framework, ensuring durability, concurrency control, and extensibility.

---

## Supported Backends

Temporal supports two main categories of backend databases:

| Backend                    | Plugin / Package                               | Role                     |
|----------------------------|------------------------------------------------|--------------------------|
| Apache Cassandra / ScyllaDB | `cassandra` (`common/persistence/cassandra/`) | Main production backend  |
| MySQL                      | SQL plugin `mysql` (`common/persistence/sql/sqlplugin/mysql/`) | Production SQL backend   |
| PostgreSQL                 | SQL plugin `postgres12` / `postgres12_pgx` (`common/persistence/sql/sqlplugin/postgresql/`) | Production SQL backend   |
| SQLite                     | SQL plugin `sqlite` (`common/persistence/sql/sqlplugin/sqlite/`) | Lightweight dev & testing |

These databases are accessed through a common persistence interface, abstracted via plugin registration at runtime. For SQL, the `sqlplugin.Plugin` interface standardizes dialect support [common/persistence/sql/sqlplugin/postgresql/plugin.go:38-47](), [common/persistence/sql/sqlplugin/interfaces.go:32-36]().

---

## Cassandra Implementation

### Overview and Data Model

The Cassandra implementation resides in package `common/persistence/cassandra`. It uses Apache Cassandra's wide-column data model to store all execution state and tasks efficiently.

A central **`executions`** table stores multiple entity types differentiated by a `type` column, used as clustering key component to partition entities logically. The schema defines a composite primary key:

- Partition key: `shard_id`
- Clustering columns: `type`, `namespace_id`, `workflow_id`, `run_id`, `visibility_ts`, `task_id`

This design provides flexibility in query patterns for workflows, tasks, and shards [schema/cassandra/temporal/schema.cql:7-56]().

```mermaid
erDiagram
    executions {
      int shard_id PK
      int type PK "Enum: {Shard, Execution, TransferTask, TimerTask, ReplicationTask, VisibilityTask}"
      uuid namespace_id PK
      text workflow_id PK
      uuid run_id PK
      timestamp visibility_ts PK
      bigint task_id PK
      blob shard
      blob execution
      blob execution_state
      map<bigint, blob> activity_map
      map<text, blob> timer_map
      list<serialized_event_batch> buffered_events_list
    }
```

### Mutable State and Task Management

The mutable state and tasks are managed via specialized stores:

- `MutableStateTaskStore` manages loading, creating, and deleting different task types (transfer, timer, visibility) represented as rows in Cassandra.

Queries for inserting transfer, timer, and visibility tasks use templated CQL strings like `templateCreateTransferTaskQuery` defined in the source [common/persistence/cassandra/mutable_state_task_store.go:16-45](), [common/persistence/cassandra/mutable_state_task_store.go:164-180]():

```go
const templateCreateTransferTaskQuery = `
INSERT INTO executions (...) VALUES (...) IF NOT EXISTS;
`
```

### Error Handling & Conditional Updates (CAS)

To maintain concurrency control, Cassandra uses lightweight transactions (LWT) with conditional inserts/updates.

The method `convertErrors` parses the error results from conditional queries to detect failure types:

- `ShardOwnershipLostError` if the shard is taken by another host
- `WorkflowConditionFailedError` if workflow state timestamp misaligned

These are implemented by inspecting the `conflictRecord` returned from Cassandra to identify what part of the concurrency condition failed [common/persistence/cassandra/errors.go:48-236]().

---

## SQL Implementation

### Plugin Framework & Interfaces

Temporal's SQL persistence employs a plugin-based design supporting multiple SQL dialects.

Core interfaces in `common/persistence/sql/sqlplugin/interfaces.go` include:

- `Plugin`: SQL dialect-specific plugins implement this to register database driver, schema management, and visibility query converters.
- `TableCRUD`: CRUD methods for all tables, covering components like history, matching tasks, namespaces.
- `Tx`: Transaction abstraction extending `TableCRUD` with `Commit` and `Rollback`.
- `DB`: Main interface for SQL database operations, including `BeginTx` for transactional work [common/persistence/sql/sqlplugin/interfaces.go:32-136]().

This framework allows Temporal to switch SQL backends by changing the plugin and database configuration.

### Implementation Example: Postgres Plugin

The Postgres implementation in `sqlplugin/postgresql` registers itself with driver-specific session management and query converters [common/persistence/sql/sqlplugin/postgresql/plugin.go:20-111]().

Connection establishment attempts known default DB names (`postgres`, `defaultdb`) if no database is specified, with retries on errors [common/persistence/sql/sqlplugin/postgresql/plugin.go:77-111]().

### SQL Execution Store & Workflow Mutation

The `sqlExecutionStore` implements Temporal's `ExecutionStore` interface to manage workflow executions in SQL.

- Uses `sqlplugin.DB` for database access.
- Main operation methods (`CreateWorkflowExecution`, `UpdateWorkflowExecution`) execute inside transactions.
- The function `txExecuteShardLocked` obtains shard-level locks to serialize access per shard [common/persistence/sql/execution.go:20-79]().

Workflow mutations — updates to workflow state, recorded history state, and tasks — are applied within a transaction in `applyWorkflowMutationTx` that coordinates multiple SQL statements to tables atomically [common/persistence/sql/execution_util.go:23-191]().

```mermaid
classDiagram
    class sqlExecutionStore {
      +CreateWorkflowExecution()
      +GetWorkflowExecution()
      -txExecuteShardLocked()
      -applyWorkflowMutationTx()
    }
    class sqlplugin.DB {
      <<interface>>
      +BeginTx()
      +SelectExecutions()
    }
    class sqlplugin.TableCRUD {
      <<interface>>
      +InsertExecutions()
      +UpdateExecutions()
      +InsertTransferTasks()
    }
    class postgresql.plugin {
      +CreateDB()
    }

    sqlExecutionStore --> sqlplugin.DB : uses
    sqlplugin.DB --|> sqlplugin.TableCRUD
    postgresql.plugin ..> sqlplugin.DB : provides
```

---

## Connection and Pool Configuration

### SQL Connection Management

SQL connections are configured via the `config.SQL` struct, which specifies user credentials, host, port, plugin name, etc.

The plugin implementations create actual `sqlx.DB` connections with pooling and instrumentations:

- Postgres plugin creates pooled connections via `session.NewSession` [common/persistence/sql/sqlplugin/postgresql/plugin.go:77-111]().
- Connection handles wrap with metrics, health-checks, and re-connection logic [common/persistence/sql/sqlplugin/postgresql/plugin.go:68]().

### Cassandra Cluster Configuration

Cassandra connection options are provided by `config.Cassandra` and include hosts, port, credentials, and timeout parameters [common/persistence/cassandra/test.go:73-81]().

The `commongocql.NewCassandraCluster` helper initializes the underlying `gocql.ClusterConfig` for usage by persistence stores [common/persistence/cassandra/test.go:137-152]().

---

## Schema Management Tooling

### Schema Lifecycle Management

Schemas are defined per backend in `schema/` directories, e.g.,

- Cassandra schema: `schema/cassandra/temporal/schema.cql` defines base tables and UDTs.
- SQL schema: `schema/mysql/v8/temporal/schema.sql`, `schema/postgresql/v12/temporal/schema.sql`, `schema/sqlite/v3/temporal/schema.sql`.

For testing and upgrades, schema management operations are defined via the `AdminCRUD` interface that includes:

- `CreateSchemaVersionTables`, `ReadSchemaVersion`, `UpdateSchemaVersion`
- `WriteSchemaUpdateLog`, `ListTables`, `DropTable`
- `CreateDatabase` and `DropDatabase` [common/persistence/sql/sqlplugin/interfaces.go:80-91]().

### Test Cluster Schema Setup

In tests, the `TestCluster` struct manages schema setup and teardown.

- Cassandra test clusters create keyspaces, install base schema, and initialize version tables programmatically [common/persistence/cassandra/test.go:104-117]().

- SQL test clusters load schemas by executing `.sql` files parsed and optionally rewritten per-dialect [common/persistence/sql/sqlplugin/interfaces.go:80-91]().

---

## Testing and Fault Injection

### Persistence Test Base

The `TestBase` abstraction supports persistence tests agnostic of backend:

- Casandra tests via `NewTestBaseWithCassandra`
- SQL tests via `NewTestBaseWithSQL`

The base manages lifecycle of data stores, factory initialization, and dependency injection [common/persistence/persistence-tests/persistence_test_base.go:84-108]().

### Fault Injection Configuration

To test fault tolerance and error handling, Temporal supports injecting failures using the `FaultInjection` configuration in testing options.

Failure modes include simulating query errors, connection drops, and latency faults. These are integrated into the store layers so that tests can verify retry and recovery behaviors [common/persistence/persistence-tests/persistence_test_base.go:62]().

---

## Summary Diagram: Persistence Factory and Backend Plugins

```mermaid
graph TB
    subgraph PersistenceLayer
        Factory["client.Factory\n(constructed by\ncommon/persistence/client/fx.go)"]
        ShardStore["ShardStore\n(resource)"]
        ExecutionStore["ExecutionStore\n(resource)"]
        TaskQueueStore["TaskQueueStore\n(resource)"]
    end

    subgraph CassandraImpl["Cassandra Implementation"]
        CassSession["gocql.Session\n(connection pool)"]
        MutStateTaskStore["MutableStateTaskStore\n(manages Tasks)"]
        ErrorConvertor["convertErrors\n(error handling)"]
    end

    subgraph SQLImpl["SQL Implementation"]
        SQLPlugin["sqlplugin.Plugin\n(mysql/postgresql/sqlite)"]
        SQLDB["sqlplugin.DB\n(connection + pool)"]
        ExecutionStoreSQL["sqlExecutionStore\n(workflow execution)"]
        Tx["sqlplugin.Tx\n(transaction abstraction)"]
    end

    Factory -->|Calls NewShardStore / NewExecutionStore| ShardStore
    Factory --> ExecutionStore
    Factory --> TaskQueueStore

    ShardStore --> CassSession
    ExecutionStore --> CassSession
    TaskQueueStore --> CassSession

    MutStateTaskStore --> CassSession
    ExecutionStore -->|Calls convertErrors for CAS failures| ErrorConvertor

    ExecutionStore -->|SQL backend| ExecutionStoreSQL
    ExecutionStoreSQL --> SQLDB
    SQLDB --> SQLPlugin
    ExecutionStoreSQL --> Tx
```

---

## Summary

- Temporal supports Cassandra NoSQL and SQL relational backends through a flexible plugin architecture.
- Cassandra leverages a wide-row model suited for workflow executions and task storage with LWT concurrency control.
- SQL backends implement rich transactional workflows with dedicated plugins for MySQL, PostgreSQL, and SQLite.
- Schema management tooling supports safe migration and testing with versioned schema upgrades.
- Connection pooling and rate limiting ensure backend stability and performance.
- Fault injection and persistent test bases improve reliability by simulating errors during test runs.

---

**Sources:**

- [common/persistence/client/fx.go:1-180]()
- [common/persistence/cassandra/mutable_state_task_store.go:16-45]()
- [common/persistence/cassandra/mutable_state_task_store.go:164-180]()
- [common/persistence/cassandra/errors.go:48-236]()
- [schema/cassandra/temporal/schema.cql:1-56]()
- [common/persistence/sql/sqlplugin/interfaces.go:32-136]()
- [common/persistence/sql/sqlplugin/postgresql/plugin.go:20-111]()
- [common/persistence/sql/execution.go:20-79]()
- [common/persistence/sql/execution_util.go:23-191]()
- [common/persistence/cassandra/test.go:28-210]()
- [common/persistence/persistence-tests/persistence_test_base.go:62-191]()
- [common/persistence/persistence-tests/persistence_test_base.go:84-183]()

---

# Page: Visibility Store

# Visibility Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/persistence/sql/sqlplugin/mysql/execution_maps.go](common/persistence/sql/sqlplugin/mysql/execution_maps.go)
- [common/persistence/sql/sqlplugin/mysql/visibility.go](common/persistence/sql/sqlplugin/mysql/visibility.go)
- [common/persistence/sql/sqlplugin/postgresql/execution_maps.go](common/persistence/sql/sqlplugin/postgresql/execution_maps.go)
- [common/persistence/sql/sqlplugin/postgresql/visibility.go](common/persistence/sql/sqlplugin/postgresql/visibility.go)
- [common/persistence/sql/sqlplugin/sqlite/visibility.go](common/persistence/sql/sqlplugin/sqlite/visibility.go)
- [common/persistence/sql/sqlplugin/tests/visibility.go](common/persistence/sql/sqlplugin/tests/visibility.go)
- [common/persistence/sql/sqlplugin/visibility.go](common/persistence/sql/sqlplugin/visibility.go)
- [common/persistence/sql/sqlplugin/visibility_test.go](common/persistence/sql/sqlplugin/visibility_test.go)
- [common/persistence/visibility/factory.go](common/persistence/visibility/factory.go)
- [common/persistence/visibility/manager/visibility_manager.go](common/persistence/visibility/manager/visibility_manager.go)
- [common/persistence/visibility/manager/visibility_manager_mock.go](common/persistence/visibility/manager/visibility_manager_mock.go)
- [common/persistence/visibility/store/elasticsearch/client/bulk_processor_v7.go](common/persistence/visibility/store/elasticsearch/client/bulk_processor_v7.go)
- [common/persistence/visibility/store/elasticsearch/client/bulk_service_v7.go](common/persistence/visibility/store/elasticsearch/client/bulk_service_v7.go)
- [common/persistence/visibility/store/elasticsearch/client/client.go](common/persistence/visibility/store/elasticsearch/client/client.go)
- [common/persistence/visibility/store/elasticsearch/client/client_factory.go](common/persistence/visibility/store/elasticsearch/client/client_factory.go)
- [common/persistence/visibility/store/elasticsearch/client/client_mock.go](common/persistence/visibility/store/elasticsearch/client/client_mock.go)
- [common/persistence/visibility/store/elasticsearch/client/client_v7.go](common/persistence/visibility/store/elasticsearch/client/client_v7.go)
- [common/persistence/visibility/store/elasticsearch/client/config.go](common/persistence/visibility/store/elasticsearch/client/config.go)
- [common/persistence/visibility/store/elasticsearch/converter.go](common/persistence/visibility/store/elasticsearch/converter.go)
- [common/persistence/visibility/store/elasticsearch/converter_test.go](common/persistence/visibility/store/elasticsearch/converter_test.go)
- [common/persistence/visibility/store/elasticsearch/query_interceptors.go](common/persistence/visibility/store/elasticsearch/query_interceptors.go)
- [common/persistence/visibility/store/elasticsearch/query_interceptors_test.go](common/persistence/visibility/store/elasticsearch/query_interceptors_test.go)
- [common/persistence/visibility/store/elasticsearch/visibility_store.go](common/persistence/visibility/store/elasticsearch/visibility_store.go)
- [common/persistence/visibility/store/elasticsearch/visibility_store_read_test.go](common/persistence/visibility/store/elasticsearch/visibility_store_read_test.go)
- [common/persistence/visibility/store/query/converter.go](common/persistence/visibility/store/query/converter.go)
- [common/persistence/visibility/store/query/converter_legacy.go](common/persistence/visibility/store/query/converter_legacy.go)
- [common/persistence/visibility/store/query/converter_test.go](common/persistence/visibility/store/query/converter_test.go)
- [common/persistence/visibility/store/query/errors.go](common/persistence/visibility/store/query/errors.go)
- [common/persistence/visibility/store/query/interceptors_test.go](common/persistence/visibility/store/query/interceptors_test.go)
- [common/persistence/visibility/store/query/nil_converter.go](common/persistence/visibility/store/query/nil_converter.go)
- [common/persistence/visibility/store/query/nil_converter_test.go](common/persistence/visibility/store/query/nil_converter_test.go)
- [common/persistence/visibility/store/query/resolve.go](common/persistence/visibility/store/query/resolve.go)
- [common/persistence/visibility/store/query/resolve_test.go](common/persistence/visibility/store/query/resolve_test.go)
- [common/persistence/visibility/store/sql/query_converter.go](common/persistence/visibility/store/sql/query_converter.go)
- [common/persistence/visibility/store/sql/query_converter_legacy.go](common/persistence/visibility/store/sql/query_converter_legacy.go)
- [common/persistence/visibility/store/sql/query_converter_legacy_test.go](common/persistence/visibility/store/sql/query_converter_legacy_test.go)
- [common/persistence/visibility/store/sql/query_converter_test.go](common/persistence/visibility/store/sql/query_converter_test.go)
- [common/persistence/visibility/store/sql/visibility_store.go](common/persistence/visibility/store/sql/visibility_store.go)
- [common/persistence/visibility/store/sql/visibility_store_test.go](common/persistence/visibility/store/sql/visibility_store_test.go)
- [common/persistence/visibility/store/visibility_store.go](common/persistence/visibility/store/visibility_store.go)
- [common/persistence/visibility/store/visibility_store_mock.go](common/persistence/visibility/store/visibility_store_mock.go)
- [common/persistence/visibility/visibility_manager_dual.go](common/persistence/visibility/visibility_manager_dual.go)
- [common/persistence/visibility/visibility_manager_impl.go](common/persistence/visibility/visibility_manager_impl.go)
- [common/persistence/visibility/visibility_manager_rate_limited.go](common/persistence/visibility/visibility_manager_rate_limited.go)
- [common/persistence/visibility/visibility_manager_test.go](common/persistence/visibility/visibility_manager_test.go)
- [common/persistence/visibility/visiblity_manager_metrics.go](common/persistence/visibility/visiblity_manager_metrics.go)
- [common/searchattribute/encode.go](common/searchattribute/encode.go)
- [common/searchattribute/encode_test.go](common/searchattribute/encode_test.go)
- [common/searchattribute/manager.go](common/searchattribute/manager.go)
- [common/searchattribute/manager_test.go](common/searchattribute/manager_test.go)
- [common/searchattribute/mapper.go](common/searchattribute/mapper.go)
- [common/searchattribute/mapper_test.go](common/searchattribute/mapper_test.go)
- [common/searchattribute/name_type_map.go](common/searchattribute/name_type_map.go)
- [common/searchattribute/name_type_map_test.go](common/searchattribute/name_type_map_test.go)
- [common/searchattribute/stringify.go](common/searchattribute/stringify.go)
- [common/searchattribute/test_provider.go](common/searchattribute/test_provider.go)
- [common/searchattribute/validator.go](common/searchattribute/validator.go)
- [common/searchattribute/validator_test.go](common/searchattribute/validator_test.go)
- [schema/embed_test.go](schema/embed_test.go)
- [service/worker/scheduler/query.go](service/worker/scheduler/query.go)
- [service/worker/scheduler/query_test.go](service/worker/scheduler/query_test.go)
- [tests/advanced_visibility_test.go](tests/advanced_visibility_test.go)
- [tools/common/schema/mock_db.go](tools/common/schema/mock_db.go)
- [tools/elasticsearch/README.md](tools/elasticsearch/README.md)
- [tools/elasticsearch/handler.go](tools/elasticsearch/handler.go)
- [tools/elasticsearch/main.go](tools/elasticsearch/main.go)
- [tools/elasticsearch/tasks.go](tools/elasticsearch/tasks.go)

</details>



This page documents the visibility persistence system: the `VisibilityManager` interface, the layered wrapper stack, the dual-store model, the Elasticsearch and SQL backend implementations, the query conversion pipeline, and the search attribute indexing and validation subsystem.

For the task processing that produces visibility records from workflow events, see [3.4 Task Generation and Queue Processing](). For the search attribute system independent of visibility persistence, see the `searchattribute` package. For the general persistence layer overview, see [6. Persistence Layer]().

---

## Overview

The visibility system tracks the state of workflow executions so they can be listed and filtered by operators and users. Every time a workflow starts, updates, or closes, the History service enqueues a visibility task. The task executor calls the `VisibilityManager` to write a record to the visibility backend. The Frontend service calls the same interface to serve read queries.

Two backend implementations are supported:

| Backend | Package | When Used |
|---|---|---|
| Elasticsearch | `common/persistence/visibility/store/elasticsearch` | When `persistence.visibilityStore` config points to an Elasticsearch config [common/persistence/visibility/store/elasticsearch/visibility_store.go:37-38]() |
| SQL (MySQL/PostgreSQL/SQLite) | `common/persistence/visibility/store/sql` | When `persistence.visibilityStore` config points to a SQL config [common/persistence/visibility/store/sql/visibility_store.go:61-71]() |

A third option, a custom backend, is supported via `VisibilityStoreFactory` [common/persistence/visibility/factory.go:20-31]().

---

## VisibilityManager Interface

`VisibilityManager` is the top-level interface consumed by services [common/persistence/visibility/manager/visibility_manager.go:44]().

**VisibilityStore interface** ([common/persistence/visibility/store/visibility_store.go:32]())

The `VisibilityStore` is the lower-level abstraction implemented by backends. The `visibilityManagerImpl` bridges the two by serializing request fields and deserializing response fields [common/persistence/visibility/visibility_manager_impl.go:36-41]().

```go
type VisibilityStore interface {
    GetName() string
    GetIndexName() string
    ValidateCustomSearchAttributes(map[string]any) (map[string]any, error)
    RecordWorkflowExecutionStarted(ctx context.Context, request *InternalRecordWorkflowExecutionStartedRequest) error
    RecordWorkflowExecutionClosed(ctx context.Context, request *InternalRecordWorkflowExecutionClosedRequest) error
    UpsertWorkflowExecution(ctx context.Context, request *InternalUpsertWorkflowExecutionRequest) error
    DeleteWorkflowExecution(ctx context.Context, request *manager.VisibilityDeleteWorkflowExecutionRequest) error
    ListWorkflowExecutions(ctx context.Context, request *manager.ListWorkflowExecutionsRequestV2) (*InternalListExecutionsResponse, error)
    ListChasmExecutions(ctx context.Context, request *visibilityservice.ListChasmExecutionsRequest) (*InternalListExecutionsResponse, error)
    CountWorkflowExecutions(ctx context.Context, request *manager.CountWorkflowExecutionsRequest) (*manager.CountWorkflowExecutionsResponse, error)
    CountChasmExecutions(ctx context.Context, request *visibilityservice.CountChasmExecutionsRequest) (*visibilityservice.CountChasmExecutionsResponse, error)
    GetWorkflowExecution(ctx context.Context, request *manager.GetWorkflowExecutionRequest) (*InternalGetWorkflowExecutionResponse, error)
    Close()
}
```

Sources:  
[common/persistence/visibility/manager/visibility_manager.go:44](),  
[common/persistence/visibility/store/visibility_store.go:32](),  
[common/persistence/visibility/visibility_manager_impl.go:36-41]()

---

## Manager Wrapper Stack

The factory function `NewManager` in `common/persistence/visibility/factory.go` composes the manager in layers. Each layer wraps the next [common/persistence/visibility/factory.go:157-173]().

**Manager stack (single store)**

```mermaid
flowchart TD
    A["visibilityManagerMetrics\n(visiblity_manager_metrics.go)"] --> B["VisibilityManagerRateLimited\n(visibility_manager_rate_limited.go)"]
    B --> C["visibilityManagerImpl\n(visibility_manager_impl.go)"]
    C --> D["store.VisibilityStore\n(ES or SQL implementation)"]
```

**Layer responsibilities:**

| Layer | File | Role |
|---|---|---|
| `visibilityManagerMetrics` | `visibility_manager_metrics.go` | Records latency, request count, error metrics per operation; logs slow queries [common/persistence/visibility/visiblity_manager_metrics.go:30-47]() |
| `VisibilityManagerRateLimited` | `visibility_manager_rate_limited.go` | Enforces read/write QPS limits using token bucket; separates operator traffic via `operatorRPSRatio` [common/persistence/visibility/visibility_manager_rate_limited.go:33-40]() |
| `visibilityManagerImpl` | `visibility_manager_impl.go` | Serializes memos, strips system search attributes, converts internal responses to protobuf [common/persistence/visibility/visibility_manager_impl.go:91-143]() |
| `store.VisibilityStore` | ES or SQL package | Executes actual backend operations |

Sources:  
[common/persistence/visibility/factory.go:157-174](),  
[common/persistence/visibility/visiblity_manager_metrics.go:20-47](),  
[common/persistence/visibility/visibility_manager_impl.go:36-41](),  
[common/persistence/visibility/visibility_manager_rate_limited.go:33-40]()

---

## Dual-Store Model

When `persistence.secondaryVisibilityStore` is configured, `NewManager` creates two full manager stacks and wraps them in `VisibilityManagerDual` [common/persistence/visibility/factory.go:111-124]().

**Dual-store architecture**

```mermaid
flowchart TD
    Caller["Caller\n(Frontend / History)"] --> Dual["VisibilityManagerDual"]
    Dual --> Primary["Primary VisibilityManager\n(e.g., Elasticsearch)"]
    Dual --> Secondary["Secondary VisibilityManager\n(e.g., SQL)"]
    Dual --> Selector["managerSelector\n(defaultManagerSelector)"]
    Selector -->|"readManager(nsName)"| Primary
    Selector -->|"readManager(nsName)"| Secondary
```

Write operations use `dualWriteWrapper`, which calls `managerSelector.writeManagers()` and fans out writes to both stores. The `secondaryVisibilityWritingMode` dynamic config controls whether both stores are written or just the primary [common/persistence/visibility/visibility_manager_dual.go:133-155]().

Read operations are routed by `enableReadFromSecondaryVisibility` (namespace-scoped). Shadow read mode (`visibilityEnableShadowReadMode`) fires reads to both stores concurrently but returns only the primary's result, discarding secondary errors silently [common/persistence/visibility/visibility_manager_dual.go:210-230]().

Sources:  
[common/persistence/visibility/visibility_manager_dual.go:34-60](),  
[common/persistence/visibility/factory.go:111-127]()

---

## Elasticsearch VisibilityStore

`elasticsearch.VisibilityStore` is defined in `common/persistence/visibility/store/elasticsearch/visibility_store.go`.

### Construction

`NewVisibilityStore` creates an HTTP client (with optional AWS request signing), an `esClient`, and a `Processor` (bulk indexing queue) [common/persistence/visibility/store/elasticsearch/visibility_store.go:131-174](). Key fields include `processorAckTimeout` and `enableUnifiedQueryConverter` [common/persistence/visibility/store/elasticsearch/visibility_store.go:44-59]().

### Write Path

**ES write sequence**

```mermaid
sequenceDiagram
    participant Executor as "Task Executor"
    participant Impl as "visibilityManagerImpl"
    participant ES as "elasticsearch.VisibilityStore"
    participant Proc as "processorImpl"
    participant ESCluster as "Elasticsearch Cluster"

    Executor->>Impl: "RecordWorkflowExecutionStarted / Closed / Upsert"
    Impl->>ES: "RecordWorkflowExecutionStarted(InternalRequest)"
    ES->>ES: "GenerateESDoc / GenerateClosedESDoc"
    ES->>Proc: "processor.Add(BulkableRequest, visibilityTaskKey)"
    Proc-->>ES: "Future[ack]"
    ES->>ES: "ackF.Get(ctx) — wait up to processorAckTimeout"
    Proc->>ESCluster: "Bulk index/delete"
    ESCluster-->>Proc: "Bulk response"
    Proc-->>ES: "ack=true/false"
    ES-->>Executor: "nil or error"
```

Each document is identified by `GetDocID(workflowID, runID)` = `workflowID~runID`. The version field is the `TaskID`, which prevents older tasks from overwriting newer ones in Elasticsearch [common/persistence/visibility/store/elasticsearch/visibility_store.go:948-963]().

`GenerateESDoc` builds the document map from `InternalVisibilityRequestBase`. `GenerateClosedESDoc` adds `CloseTime`, `ExecutionDuration`, `HistoryLength`, `StateTransitionCount`, and `HistorySizeBytes` [common/persistence/visibility/store/elasticsearch/visibility_store.go:905-946]().

Sources:  
[common/persistence/visibility/store/elasticsearch/visibility_store.go:235-307](),  
[common/persistence/visibility/store/elasticsearch/visibility_store.go:905-987](),  
[common/persistence/visibility/store/elasticsearch/processor.go:155-183]()

### Elasticsearch Index Schema

The index template defines the default sort order: `CloseTime DESC`, `StartTime DESC`. The `defaultSorterFields` variable in the `VisibilityStore` mirrors this directly [common/persistence/visibility/store/elasticsearch/visibility_store.go:98-101]().

Core system fields stored in each document:

| ES Field | Go constant (sadefs) | Type |
|---|---|---|
| `NamespaceId` | `sadefs.NamespaceID` | keyword |
| `WorkflowId` | `sadefs.WorkflowID` | keyword |
| `RunId` | `sadefs.RunID` | keyword |
| `WorkflowType` | `sadefs.WorkflowType` | keyword |
| `StartTime` | `sadefs.StartTime` | date_nanos |
| `CloseTime` | `sadefs.CloseTime` | date_nanos |
| `ExecutionStatus` | `sadefs.ExecutionStatus` | keyword |
| `TaskQueue` | `sadefs.TaskQueue` | keyword |
| `TemporalNamespaceDivision` | `sadefs.TemporalNamespaceDivision` | keyword |

Sources:  
[common/persistence/visibility/store/elasticsearch/visibility_store.go:98-123](),  
[common/searchattribute/sadefs/sadefs.go]()

---

## SQL VisibilityStore

`sql.VisibilityStore` is defined in `common/persistence/visibility/store/sql/visibility_store.go`.

### Construction

`NewSQLVisibilityStore` creates a `RefCountedDBConn` with `DbKindVisibility` and wraps it in a `persistencesql.SqlStore` [common/persistence/visibility/store/sql/visibility_store.go:61-87]().

### Write Path

SQL writes use `InsertIntoVisibility` (start) and `ReplaceIntoVisibility` (close/upsert) on `sqlplugin.VisibilityRow` [common/persistence/visibility/store/sql/visibility_store.go:123-180](). The row carries:

- `NamespaceID`, `WorkflowID`, `RunID`, `StartTime`, `ExecutionTime`, `WorkflowTypeName`, `Status`
- `CloseTime`, `HistoryLength`, `HistorySizeBytes`, `ExecutionDuration`, `StateTransitionCount` (for closed)
- `SearchAttributes` and `Memo`.

Sources:  
[common/persistence/visibility/store/sql/visibility_store.go:61-87](),  
[common/persistence/visibility/store/sql/visibility_store.go:123-180]()

### Database Specific Implementation

SQL visibility plugins implement the `Visibility` interface [common/persistence/sql/sqlplugin/visibility.go:91-110](). For example, the MySQL implementation uses `INSERT ... ON DUPLICATE KEY UPDATE` to handle versioned upserts [common/persistence/sql/sqlplugin/mysql/visibility.go:15-21]().

Sources:  
[common/persistence/sql/sqlplugin/visibility.go:91-110](),  
[common/persistence/sql/sqlplugin/mysql/visibility.go:15-21]()

---

## Query Conversion Pipeline

Both backend implementations convert a SQL-like query string (e.g., `"WorkflowType = 'myType' AND ExecutionStatus = 'Running'"`) into a backend-native query object.

Two paths exist, controlled by `enableUnifiedQueryConverter` [common/persistence/visibility/store/sql/visibility_store.go:196-204]().

**Query conversion code paths**

```mermaid
flowchart TD
    Q["Query string (user input)"] --> Switch{"enableUnifiedQueryConverter"}
    Switch -->|"true"| Unified["query.NewQueryConverter[ExprT]\n(converter.go)"]
    Switch -->|"false"| Legacy["store-specific\nNewQueryConverterLegacy"]

    Unified --> ESQC["elasticsearch.queryConverter\n(StoreQueryConverter[elastic.Query])"]
    Unified --> SQLQC["sql.SQLQueryConverter\n(StoreQueryConverter[sqlparser.Expr])"]

    ESQC --> ESQuery["elastic.BoolQuery"]
    SQLQC --> SQLQuery["sqlparser.Expr → SQL string"]
```

### Generic Query Converter

`query.QueryConverter[ExprT]` in `common/persistence/visibility/store/query/converter.go` is a generic AST walker. It parses the query string using `sqlparser` into a `*sqlparser.Select` AST and resolves search attribute aliases through `saMapper` [common/persistence/visibility/store/query/converter.go:132-140]().

The `StoreQueryConverter[ExprT]` interface methods correspond to SQL expression types:

| Method | Purpose |
|---|---|
| `BuildParenExpr` | Parenthesized sub-expression [common/persistence/visibility/store/sql/query_converter.go:86-93]() |
| `BuildNotExpr` | NOT expression [common/persistence/visibility/store/sql/query_converter.go:95-98]() |
| `BuildAndExpr` / `BuildOrExpr` | Logical operators [common/persistence/visibility/store/sql/query_converter.go:100-141]() |
| `ConvertComparisonExpr` | `=`, `!=`, `<`, `>`, etc. [common/persistence/visibility/store/sql/query_converter.go:143-160]() |

Sources:  
[common/persistence/visibility/store/query/converter.go:132-221](),  
[common/persistence/visibility/store/sql/query_converter.go:72-141]()

---

## Search Attribute Validation

Search attributes written to visibility are validated at two points:

1. **At write time** — `Validator.Validate` in `common/searchattribute/validator.go`, called from workflow task processing.
2. **At document generation** — `VisibilityStore.ValidateCustomSearchAttributes`.

**Validator** checks:
- Number of keys ≤ `searchAttributesNumberOfKeysLimit`
- Each key must exist in the `NameTypeMap`
- System search attributes (e.g., `StartTime`) cannot be set by users
- Value must decode to the correct Go type for the attribute's `IndexedValueType`

**ES-specific validation** (`ValidateCustomSearchAttributes`):
- `string` values must be ≤ 32766 bytes [common/persistence/visibility/store/elasticsearch/visibility_store.go:198-233]()
- `time.Time` values must be within valid range [common/persistence/visibility/store/elasticsearch/visibility_store.go:206-213]()

Sources:  
[common/persistence/visibility/store/elasticsearch/visibility_store.go:198-233]()

---

## CHASM Integration

When listing CHASM component executions, `ListChasmExecutions` accepts a `chasm.ArchetypeID`. The store:

1. Looks up the component's `RegistrableComponent` from `chasmRegistry` [common/persistence/visibility/store/sql/visibility_store.go:206-213]().
2. Retrieves its `VisibilitySearchAttributesMapper` [common/persistence/visibility/store/sql/visibility_store.go:214]().

On read, `visibilityManagerImpl.convertToChasmExecutionInfo` splits the result into custom SAs and CHASM SAs, un-aliases each through their respective mappers, and builds a `chasmspb.VisibilityExecutionInfo` [common/persistence/visibility/visibility_manager_impl.go:192-225]().

Sources:  
[common/persistence/visibility/store/sql/visibility_store.go:206-228](),  
[common/persistence/visibility/visibility_manager_impl.go:157-189]()

---

## Factory and Wiring

`NewManager` in `common/persistence/visibility/factory.go` is the entry point that composes the primary and secondary visibility managers, applying rate limiting and metrics wrappers [common/persistence/visibility/factory.go:33-127]().

Sources:  
[common/persistence/visibility/factory.go:33-127]()

---

# Diagram: From Natural Language to Visibility Store Code Entities

```mermaid
flowchart TD
    User["User/Operator"] -->|"Run Visibility Queries / Requests"| Frontend["Frontend Service\n(frontend.WorkflowHandler)"]
    Frontend -->|Calls| VisManager["VisibilityManager Interface\n(common/persistence/visibility/manager)"]
    VisManager -->|Writes/Reads| DualManager["VisibilityManagerDual\n(dual_store wrapper)"]
    DualManager --> PrimaryVM["Primary VisibilityManager\n(Elasticsearch or SQL)"]
    DualManager --> SecondaryVM["Secondary VisibilityManager\n(SQL or Elasticsearch)"]
    PrimaryVM -->|Wraps| MetricsVM["visibilityManagerMetrics"]
    MetricsVM --> RateLimitVM["VisibilityManagerRateLimited"]
    RateLimitVM --> ImplVM["visibilityManagerImpl\n(common/persistence/visibility/visibility_manager_impl.go)"]
    ImplVM --> Store["store.VisibilityStore Interface"]
    Store -->|ES Backend| ElasticStore["elasticsearch.VisibilityStore\n(common/persistence/visibility/store/elasticsearch)"]
    Store -->|SQL Backend| SQLStore["sql.VisibilityStore\n(common/persistence/visibility/store/sql)"]
    ElasticStore --> ESClient["ElasticSearch Client\n(common/persistence/visibility/store/elasticsearch/client)"]
```

Sources:  
All combined references from above sections.

---

# Diagram: Query Conversion Pipeline in Visibility Store

```mermaid
flowchart TD
    UserInput["Query string\n(e.g. WorkflowType = 'X' AND CloseTime > Y)"]
    UserInput --> EnableUnifiedQuery{"enableUnifiedQueryConverter config"}
    EnableUnifiedQuery -->|true| UnifiedQC["query.QueryConverter[ExprT]\n(common/persistence/visibility/store/query/converter.go)"]
    EnableUnifiedQuery -->|false| LegacyQC["Legacy Store QueryConverter\n(elasticsearch.queryConverter or sql.queryConverter)"]

    UnifiedQC -->|Elastic Expr| ElasticQC["elasticsearch QueryConverter\n(StoreQueryConverter[elastic.Query])"]
    UnifiedQC -->|SQL Expr| SQLQC["sql.SQLQueryConverter\n(StoreQueryConverter[sqlparser.Expr])"]

    LegacyQC -->|Elastic Specific| LegacyElasticQC["elasticsearch LegacyQueryConverter"]
    LegacyQC -->|SQL Specific| LegacySQLQC["sql LegacyQueryConverter"]

    ElasticQC --> EsQueryObject["elastic.BoolQuery"]
    SQLQC --> SqlString["SQL Query String"]

    EsQueryObject --> ElasticStore["elasticsearch.VisibilityStore\n(common/persistence/visibility/store/elasticsearch)"]
    SqlString --> SQLStore["sql.VisibilityStore\n(common/persistence/visibility/store/sql)"]
```

Sources:  
[common/persistence/visibility/store/query/converter.go](),  
[common/persistence/visibility/store/sql/query_converter.go](),  
[common/persistence/visibility/store/elasticsearch/query_converter.go]()

---

This completes the detailed overview and implementation of the visibility store subsystem in Temporal Server.

---

# Page: Infrastructure and Cross-Cutting Concerns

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

# Page: Dynamic Configuration

# Dynamic Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/tools/gendynamicconfig/dynamic_config.tmpl](cmd/tools/gendynamicconfig/dynamic_config.tmpl)
- [cmd/tools/gendynamicconfig/main.go](cmd/tools/gendynamicconfig/main.go)
- [common/dynamicconfig/client.go](common/dynamicconfig/client.go)
- [common/dynamicconfig/client_diff.go](common/dynamicconfig/client_diff.go)
- [common/dynamicconfig/collection.go](common/dynamicconfig/collection.go)
- [common/dynamicconfig/collection_bench_test.go](common/dynamicconfig/collection_bench_test.go)
- [common/dynamicconfig/collection_test.go](common/dynamicconfig/collection_test.go)
- [common/dynamicconfig/config/testConfig.yaml](common/dynamicconfig/config/testConfig.yaml)
- [common/dynamicconfig/constants.go](common/dynamicconfig/constants.go)
- [common/dynamicconfig/file_based_client.go](common/dynamicconfig/file_based_client.go)
- [common/dynamicconfig/file_based_client_test.go](common/dynamicconfig/file_based_client_test.go)
- [common/dynamicconfig/find_match_test.go](common/dynamicconfig/find_match_test.go)
- [common/dynamicconfig/key.go](common/dynamicconfig/key.go)
- [common/dynamicconfig/registry.go](common/dynamicconfig/registry.go)
- [common/dynamicconfig/setting.go](common/dynamicconfig/setting.go)
- [common/dynamicconfig/setting_gen.go](common/dynamicconfig/setting_gen.go)
- [common/dynamicconfig/shared_structure.go](common/dynamicconfig/shared_structure.go)
- [common/dynamicconfig/yaml_loader.go](common/dynamicconfig/yaml_loader.go)
- [common/log/tag/tags.go](common/log/tag/tags.go)
- [common/metrics/metric_defs.go](common/metrics/metric_defs.go)
- [common/metrics/tags.go](common/metrics/tags.go)
- [config/dynamicconfig/development-cass.yaml](config/dynamicconfig/development-cass.yaml)
- [config/dynamicconfig/development-sql.yaml](config/dynamicconfig/development-sql.yaml)
- [config/dynamicconfig/development-xdc.yaml](config/dynamicconfig/development-xdc.yaml)
- [service/frontend/errors.go](service/frontend/errors.go)
- [service/frontend/fx.go](service/frontend/fx.go)
- [service/frontend/fx_test.go](service/frontend/fx_test.go)
- [service/frontend/service.go](service/frontend/service.go)
- [service/frontend/workflow_handler.go](service/frontend/workflow_handler.go)
- [service/frontend/workflow_handler_test.go](service/frontend/workflow_handler_test.go)
- [service/fx.go](service/fx.go)
- [service/history/configs/config.go](service/history/configs/config.go)
- [service/history/fx.go](service/history/fx.go)
- [service/history/service.go](service/history/service.go)
- [service/history/tests/vars.go](service/history/tests/vars.go)
- [service/matching/fx.go](service/matching/fx.go)
- [service/matching/service.go](service/matching/service.go)
- [service/worker/fx.go](service/worker/fx.go)
- [service/worker/replicator/replicator.go](service/worker/replicator/replicator.go)
- [service/worker/service.go](service/worker/service.go)
- [tests/testcore/dynamic_config_overrides.go](tests/testcore/dynamic_config_overrides.go)

</details>



## Purpose and Scope

The dynamic configuration system provides a mechanism for changing Temporal server tuning parameters at runtime without a restart. Every service — Frontend, History, Matching, and Worker — binds its operational settings to this system. Values may be scoped globally, per-namespace, per-task-queue, per-shard, or along other dimensions, and the correct value is resolved on each call.

This page covers the `common/dynamicconfig` package: the `Client` interface, the `Collection` type, typed setting definitions, the constraint/precedence resolution model, client implementations, and the catalog of settings. For static server configuration (database endpoints, TLS, network ports), see [9.2](). For how the per-service `Config` structs are wired via dependency injection, see [7.5]().

---

## Core Abstractions

The dynamic config system is composed of three layers:

**Data flow: Setting definition → `Collection` → `TypedPropertyFn`**

```mermaid
flowchart LR
    A["common/dynamicconfig/constants.go\n(setting vars)"] --> B["Setting.Get(dc)"]
    B --> C["Collection\n(common/dynamicconfig/collection.go)"]
    C --> D["Client\n(common/dynamicconfig/client.go)"]
    D --> E["fileBasedClient\nor MemoryClient"]
    C --> F["TypedPropertyFn[T]\n(e.g. func() int)"]
    F --> G["Service Config struct\n(e.g. service/history/configs/config.go:Config)"]
```

Sources: [common/dynamicconfig/collection.go:27-89](), [common/dynamicconfig/client.go:27-50](), [common/dynamicconfig/constants.go:16-50](), [service/history/configs/config.go:13-100]()

---

### `Client` Interface

[common/dynamicconfig/client.go]() defines the lowest-level interface:

```go
type Client interface {
    GetValue(key Key) []ConstrainedValue
}
```

Each `ConstrainedValue` pairs a `Value any` with a `Constraints` struct. `Constraints` holds optional filters used for matching during resolution:

| Field | Type | Meaning |
|-------|------|---------|
| `Namespace` | `string` | Namespace name |
| `NamespaceID` | `string` | Namespace UUID |
| `TaskQueueName` | `string` | Task queue name |
| `TaskQueueType` | `enumspb.TaskQueueType` | Workflow or activity |
| `ShardID` | `int32` | History shard ID |
| `TaskType` | `enumsspb.TaskType` | Internal task type |
| `Destination` | `string` | Outbound queue destination |

The optional `NotifyingClient` interface extends `Client` with a `Subscribe(func(map[Key][]ConstrainedValue)) func()` method. When the underlying data changes, the client calls the subscriber with only the changed keys.

Sources: [common/dynamicconfig/client.go:27-50](), [common/dynamicconfig/collection.go:130-135]()

---

### `Collection`

`Collection` is the primary type used throughout the server. It wraps a `Client` and adds:

- **Typed access**: `Setting.Get(dc)` returns a `TypedPropertyFn[T]` — a closure that resolves and returns the current value on each call.
- **Constraint matching**: when a property function is called with filter arguments (e.g., namespace name), `findMatch` searches the `[]ConstrainedValue` slice for the best matching constraint.
- **Subscriptions**: components that need reactive callbacks (e.g., goroutine pool resizing) can call `Setting.Subscribe(dc)` to register callbacks.
- **Polling fallback**: if the `Client` does not implement `NotifyingClient`, a background goroutine polls at the interval set by `DynamicConfigSubscriptionPollInterval` [common/dynamicconfig/constants.go:18-22]() (default: 1 minute).

```go
// Typical construction pattern in service fx modules
collection := dynamicconfig.NewCollection(client, logger)
collection.Start()   // starts polling / subscription
// ...
collection.Stop()
```

Sources: [common/dynamicconfig/collection.go:31-168](), [common/dynamicconfig/constants.go:18-22]()

---

### Setting Types

Settings are defined in [common/dynamicconfig/setting_gen.go]() (code-generated from `cmd/tools/gendynamicconfig`). Each setting is parameterized by two axes:

**Scope** (determines the precedence order used for constraint resolution):

| Scope | Constructor prefix | Precedence searched |
|---|---|---|
| Global | `NewGlobal*` | `[{}]` — unconstrained only |
| Namespace | `NewNamespace*` | `[{namespace}, {}]` |
| NamespaceID | `NewNamespaceID*` | `[{namespaceID}, {}]` |
| TaskQueue | `NewTaskQueue*` | `[{ns+tq+ttype}, {ns+tq}, {ns}, {}]` |
| ShardID | `NewShardID*` | `[{shardID}, {}]` |
| TaskType | `NewTaskType*` | `[{taskType}, {}]` |
| Destination | `NewDestination*` | `[{destination}, {}]` |

**Value type**: `Bool`, `Int`, `Float`, `String`, `Duration`, `Map`, `Typed` (generic)

For example, `NewNamespaceBoolSetting(key, default, description)` creates a `NamespaceBoolSetting` whose `.Get(dc)` returns `func(namespace string) bool`.

Sources: [common/dynamicconfig/setting.go:1-50](), [common/dynamicconfig/collection.go:73-89]()

---

### Property Function Types

Calling `.Get(dc)` on a setting returns a typed property function. These are the types stored in per-service `Config` structs:

| Type alias | Underlying type | Usage |
|---|---|---|
| `BoolPropertyFn` | `func() bool` | Global bool setting |
| `IntPropertyFn` | `func() int` | Global int setting |
| `DurationPropertyFn` | `func() time.Duration` | Global duration setting |
| `FloatPropertyFn` | `func() float64` | Global float setting |
| `StringPropertyFn` | `func() string` | Global string setting |
| `BoolPropertyFnWithNamespaceFilter` | `func(namespace string) bool` | Namespace-scoped bool |
| `IntPropertyFnWithNamespaceFilter` | `func(namespace string) int` | Namespace-scoped int |
| `IntPropertyFnWithTaskQueueFilter` | `func(ns, tq string, ttype) int` | Task-queue-scoped int |
| `IntPropertyFnWithShardIDFilter` | `func(shardID int32) int` | Shard-scoped int |
| `TypedPropertyFn[T]` | `func() T` | Generic global |
| `TypedPropertyFnWithNamespaceFilter[T]` | `func(namespace string) T` | Generic namespace-scoped |
| `TypedSubscribableWithNamespaceFilter[T]` | interface: value + callbacks | Settings driving reactive subsystems |

`TypedSubscribable` variants are used for settings whose changes must trigger callbacks — for example, worker options in the Worker service [service/worker/service.go:97-98]().

Sources: [common/dynamicconfig/collection.go:73-89](), [service/history/configs/config.go:16-100](), [service/worker/service.go:80-108]()

---

## Constraint Resolution

**Constraint resolution flow**

```mermaid
flowchart TD
    A["TypedPropertyFn called\ne.g. config.RPS()"] --> B["Collection.findMatch"]
    B --> C{"len(cvs) >\nconstraintsCacheThreshold?"}
    C -- yes --> D["findMatchWithCache\n(weak pointer index cache)"]
    C -- no --> E["Linear scan\nover precedence list"]
    D --> F["Return best-matching\nConstrainedValue"]
    E --> F
    F -- found --> G["Convert value to T\n(type coercion, mapstructure)"]
    F -- not found --> H["Return setting default"]
    G --> I["Return T to caller"]
    H --> I
```

`findMatch` in [common/dynamicconfig/collection.go:210-234]() iterates over the `precedence` slice — an ordered list of `Constraints` structs from most-specific to least-specific — and returns the first `ConstrainedValue` whose `Constraints` field matches an entry in the slice. If no match is found (key absent or no constraint matches), the setting's compile-time default is used.

When a slice has more than `constraintsCacheThreshold` (32) entries, an index is built using weak pointers to avoid re-scanning on every call [common/dynamicconfig/collection.go:95-96]().

Sources: [common/dynamicconfig/collection.go:210-260]()

---

## Configuration File Format

The default `fileBasedClient` reads a YAML file. Each top-level key is a setting name; the value is a list of `{value, constraints}` entries. Entries are evaluated in order; the first one whose constraints match the caller wins.

```yaml
# Global override (no constraints)
frontend.rps:
  - value: 3000
    constraints: {}

# Namespace-specific override takes priority
limit.blobSize.error:
  - value: 1048576
    constraints:
      namespace: my-sensitive-namespace
  - value: 2097152
    constraints: {}
```

Key matching is **case-insensitive**. The file client is configured via `FileBasedClientConfig`, which specifies the filepath and the poll interval.

Sources: [common/dynamicconfig/file_based_client.go:28-76](), [common/dynamicconfig/config/testConfig.yaml:1-80]()

---

## Client Implementations

**Client implementation hierarchy**

```mermaid
classDiagram
    class Client {
        <<interface>>
        +GetValue(key Key) []ConstrainedValue
    }
    class NotifyingClient {
        <<interface>>
        +Subscribe(func) func()
    }
    class fileBasedClient {
        -values atomic.Value
        -config FileBasedClientConfig
        +GetValue(Key) []ConstrainedValue
        +Subscribe(func) func()
    }
    class MemoryClient {
        -lock sync.RWMutex
        +GetValue(Key) []ConstrainedValue
        +SetValue(key, value)
    }

    Client <|-- NotifyingClient
    NotifyingClient <|.. fileBasedClient
    NotifyingClient <|.. MemoryClient
```

### `fileBasedClient`

[common/dynamicconfig/file_based_client.go]()

- Reads a YAML file at startup; background goroutine polls file modification time.
- On detecting a change, re-parses the file and calls all subscribers with only the changed keys.
- Implemented in [common/dynamicconfig/file_based_client.go:42-130]().

### `MemoryClient`

[common/dynamicconfig/memory_client.go]()

- Used in tests. Supports `SetValue(key, value)` and `OverrideValue(key, value, constraints...)`.
- Thread-safe via `sync.RWMutex`.

Sources: [common/dynamicconfig/file_based_client.go:42-130](), [common/dynamicconfig/client.go:52-80]()

---

## Change Detection and Subscriptions

The `Collection` supports two models for propagating changes to consumers:

**Model 1: Pull (polling)**

When the `Client` does **not** implement `NotifyingClient`, `Collection.Start()` launches a goroutine (`pollForChanges`) that wakes up every `DynamicConfigSubscriptionPollInterval` (default: 1 minute), re-reads all subscribed keys, and fires callbacks for any that changed [common/dynamicconfig/collection.go:161-168]().

**Model 2: Push (subscription)**

When the `Client` implements `NotifyingClient`, `Collection.Start()` calls `client.Subscribe(c.keysChanged)` and the client calls `c.keysChanged` directly when values change [common/dynamicconfig/collection.go:127-135]().

**TypedSubscribable**

For settings that need to drive reactive subsystems, the `.Subscribe(dc)` method on the setting type returns a `TypedSubscribable[T]`. This value:
1. Can be called as a function to get the current value.
2. Accepts `AddCallback(func(T)) func()` to register change listeners.

Sources: [common/dynamicconfig/collection.go:127-200](), [service/worker/service.go:96-97]()

---

## Per-Service Configuration Structs

Each service defines a `Config` struct whose fields are property functions bound to the `Collection` at startup. The binding happens in a `NewConfig` factory function that calls `.Get(dc)` or `.Subscribe(dc)` on each setting.

**How a setting flows from definition to runtime usage**

```mermaid
flowchart LR
    A["common/dynamicconfig/constants.go\nVisibilityPersistenceMaxReadQPS =\nNewGlobalIntSetting(\"system.visibilityPersistenceMaxReadQPS\", 9000, ...)"] --> B
    B["service/frontend/service.go:Config\nVisibilityPersistenceMaxReadQPS IntPropertyFn"] --> C
    C["NewConfig(dc)\nVisibilityPersistenceMaxReadQPS: dynamicconfig.VisibilityPersistenceMaxReadQPS.Get(dc)"] --> D
    D["persistence layer code\nserviceConfig.VisibilityPersistenceMaxReadQPS()"]
```

The same pattern applies to all four services:

| Service | Config type | Factory | Source |
|---|---|---|---|
| Frontend | `frontend.Config` | `NewConfig(dc, numShards)` | [service/frontend/service.go:36-130]() |
| History | `configs.Config` | `configs.NewConfig(dc, numShards)` | [service/history/configs/config.go:14-420]() |
| Worker | `worker.Config` | `NewConfig(dc, persistenceConfig)` | [service/worker/service.go:80-108]() |

Each `ConfigProvider` function (e.g., `frontend.ConfigProvider` [service/frontend/fx.go:90](), `history.ConfigProvider` [service/history/fx.go:72]()) is an fx provider that takes a `*Collection` as input and produces the service-specific `Config`.

Sources: [service/frontend/fx.go:90](), [service/history/fx.go:72](), [service/worker/fx.go:149-157]()

---

## Setting Catalog by Category

All settings are defined as package-level variables in [common/dynamicconfig/constants.go]().

### Dynamic Config System
- `DynamicConfigSubscriptionPollInterval`: Poll interval for emulating subscriptions [common/dynamicconfig/constants.go:19-23]().

### Admin and Visibility
- `AdminEnableListHistoryTasks`: Enables listing history tasks [common/dynamicconfig/constants.go:27-31]().
- `VisibilityPersistenceMaxReadQPS`: Max QPS for visibility DB reads [common/dynamicconfig/constants.go:45-49]().
- `EnableReadFromSecondaryVisibility`: Namespace-scoped toggle for secondary visibility [common/dynamicconfig/constants.go:60-64]().

### System-Wide Limits
- `TransactionSizeLimit`: Max transaction size to persistence [common/dynamicconfig/constants.go:134-138]().
- `ClusterMetadataRefreshInterval`: Interval for refreshing cluster metadata [common/dynamicconfig/constants.go:163-167]().

### History Service
Key settings from [service/history/configs/config.go]():
- `HistoryReplicationDLQV2`: Enables DLQ V2 for replication [service/history/configs/config.go:21]().
- `PersistencePerShardNamespaceMaxQPS`: Per-shard rate limiting [service/history/configs/config.go:31]().
- `AcquireShardInterval`: Interval for shard acquisition [service/history/configs/config.go:101]().

### Frontend Service
Key settings from [service/frontend/service.go]():
- `MaxNamespaceRPSPerInstance`: Instance-level namespace rate limit [service/frontend/service.go:64]().
- `GlobalNamespaceRPS`: Cluster-level namespace rate limit [service/frontend/service.go:75]().
- `BlobSizeLimitError`: Max allowed payload size [service/frontend/service.go:99]().

### Worker Service
Key settings from [service/worker/service.go]():
- `EnableBatcher`: Enables the batch operations worker [service/worker/service.go:92]().
- `PerNamespaceWorkerCount`: Number of workers per namespace [service/worker/service.go:96]().

Sources: [common/dynamicconfig/constants.go:18-173](), [service/history/configs/config.go:14-150](), [service/frontend/service.go:36-130](), [service/worker/service.go:80-108]()

---

# Page: Metrics and Observability

# Metrics and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/adminservice/v1/request_response.pb.go](api/adminservice/v1/request_response.pb.go)
- [api/adminservice/v1/service.pb.go](api/adminservice/v1/service.pb.go)
- [api/adminservicemock/v1/service.pb.mock.go](api/adminservicemock/v1/service.pb.mock.go)
- [api/historyservice/v1/request_response.pb.go](api/historyservice/v1/request_response.pb.go)
- [chasm/lib/nexusoperation/fx_test.go](chasm/lib/nexusoperation/fx_test.go)
- [client/admin/client.go](client/admin/client.go)
- [common/log/slog.go](common/log/slog.go)
- [common/log/slog_test.go](common/log/slog_test.go)
- [common/log/zap_logger.go](common/log/zap_logger.go)
- [common/log/zap_logger_test.go](common/log/zap_logger_test.go)
- [common/metrics/config.go](common/metrics/config.go)
- [common/metrics/config_test.go](common/metrics/config_test.go)
- [common/metrics/consts.go](common/metrics/consts.go)
- [common/metrics/defs.go](common/metrics/defs.go)
- [common/metrics/metrics.go](common/metrics/metrics.go)
- [common/metrics/metrics_mock.go](common/metrics/metrics_mock.go)
- [common/metrics/metricstest/metricstest.go](common/metrics/metricstest/metricstest.go)
- [common/metrics/metricstest/metricstest_test.go](common/metrics/metricstest/metricstest_test.go)
- [common/metrics/noop_impl.go](common/metrics/noop_impl.go)
- [common/metrics/opentelemetry_provider.go](common/metrics/opentelemetry_provider.go)
- [common/metrics/otel_metrics_handler.go](common/metrics/otel_metrics_handler.go)
- [common/metrics/otel_metrics_handler_test.go](common/metrics/otel_metrics_handler_test.go)
- [common/metrics/otel_options.go](common/metrics/otel_options.go)
- [common/metrics/otel_options_test.go](common/metrics/otel_options_test.go)
- [common/metrics/tally_metrics_handler.go](common/metrics/tally_metrics_handler.go)
- [common/metrics/tally_metrics_handler_test.go](common/metrics/tally_metrics_handler_test.go)
- [common/nexus/nexusrpc/telemetry.go](common/nexus/nexusrpc/telemetry.go)
- [common/tasktoken/worker_task_id.go](common/tasktoken/worker_task_id.go)
- [common/tasktoken/worker_task_id_test.go](common/tasktoken/worker_task_id_test.go)
- [common/telemetry/config.go](common/telemetry/config.go)
- [common/telemetry/grpc.go](common/telemetry/grpc.go)
- [common/telemetry/grpc_test.go](common/telemetry/grpc_test.go)
- [common/telemetry/http.go](common/telemetry/http.go)
- [common/telemetry/http_test.go](common/telemetry/http_test.go)
- [common/telemetry/tags.go](common/telemetry/tags.go)
- [common/testing/testlogger/capture.go](common/testing/testlogger/capture.go)
- [common/testing/testlogger/capture_test.go](common/testing/testlogger/capture_test.go)
- [common/testing/testlogger/testlogger.go](common/testing/testlogger/testlogger.go)
- [common/testing/testlogger/testlogger_test.go](common/testing/testlogger/testlogger_test.go)
- [common/testing/testtelemetry/spans.go](common/testing/testtelemetry/spans.go)
- [common/testing/testtelemetry/spans_test.go](common/testing/testtelemetry/spans_test.go)
- [proto/internal/temporal/server/api/adminservice/v1/request_response.proto](proto/internal/temporal/server/api/adminservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/adminservice/v1/service.proto](proto/internal/temporal/server/api/adminservice/v1/service.proto)
- [proto/internal/temporal/server/api/historyservice/v1/request_response.proto](proto/internal/temporal/server/api/historyservice/v1/request_response.proto)
- [service/frontend/admin_handler.go](service/frontend/admin_handler.go)
- [service/frontend/admin_handler_test.go](service/frontend/admin_handler_test.go)
- [service/frontend/operator_handler.go](service/frontend/operator_handler.go)
- [service/frontend/operator_handler_test.go](service/frontend/operator_handler_test.go)
- [service/history/handler.go](service/history/handler.go)
- [tests/callbacks_test.go](tests/callbacks_test.go)
- [tests/nexus_api_validation_test.go](tests/nexus_api_validation_test.go)
- [tests/nexus_otel_test.go](tests/nexus_otel_test.go)
- [tests/nexus_test_base.go](tests/nexus_test_base.go)

</details>



This page documents Temporal's metrics and observability system, which provides comprehensive instrumentation across all server components. It covers how metrics are defined, collected, and exported within the Temporal server codebase, including the transition to OpenTelemetry, structured logging tags, OpenTelemetry tracing, and per-service instrumentation.

## Metrics System Architecture

Temporal's metrics infrastructure follows a consistent pattern from definition to recording. The system has evolved from a `tally`-based implementation to a modern `OpenTelemetry` (OTel) based architecture, while maintaining backward compatibility.

```mermaid
graph TD
    AppCode["Application Code<br/>(Frontend, History, Matching services)"] -->|"References"| MetricDefs["Metric Definitions<br/>common/metrics/defs.go<br/>(counterDefinition, gaugeDefinition,<br/>timerDefinition, histogramDefinition)"]
    MetricDefs -->|"Register via<br/>NewCounterDef()<br/>NewGaugeDef()<br/>NewTimerDef()"| GlobalReg["globalRegistry"]
    AppCode -->|"Records via<br/>.With(handler).Record()"| HandlerIface["Handler interface<br/>common/metrics/metrics.go<br/>(Counter/Gauge/Timer/Histogram)"]
    
    HandlerIface -->|"Implemented by"| OtelHandler["otelMetricsHandler<br/>common/metrics/otel_metrics_handler.go"]
    HandlerIface -->|"Implemented by"| TallyHandler["tallyMetricsHandler<br/>common/metrics/tally_metrics_handler.go"]
    
    OtelHandler -->|"Uses"| OtelProvider["OpenTelemetryProvider<br/>common/metrics/opentelemetry_provider.go"]
    OtelProvider -->|"Exports to"| PromExp["Prometheus Exporter"]
    OtelProvider -->|"Exports to"| StatsdExp["StatsD Exporter"]
    
    TagSys["Tag System<br/>common/metrics/tags.go"] -->|"WithTags()"| HandlerIface
    LogTags["Logging Tag System<br/>common/log/tag/tags.go"] -.->|"Parallel system for"| Logger["zapLogger<br/>common/log/zap_logger.go"]
```

The core components are:
1.  **Metric Definitions**: Type-safe declarations with metadata located in `common/metrics/defs.go`. [common/metrics/defs.go:4-20]()
2.  **Handler**: The primary interface `Handler` defined in `common/metrics/metrics.go` used by services to record data. [common/metrics/metrics.go:33-43]()
3.  **OpenTelemetry Integration**: The `otelMetricsHandler` adapts OTel's `metric.Meter` to the Temporal `Handler` interface. [common/metrics/otel_metrics_handler.go:31-46]()
4.  **Tag System**: Key-value pairs that add dimensions to metrics and context to logs. [common/metrics/tags.go:88-91]()

Sources: [common/metrics/metrics.go:33-75](), [common/metrics/otel_metrics_handler.go:17-46](), [common/metrics/defs.go:1-76]()

## Metric Types and Handlers

Temporal supports four primary metric types: **Counters**, **Gauges**, **Timers**, and **Histograms**. Definitions are created using specific constructors that register with a global registry. [common/metrics/defs.go:22-60]()

### The Handler Interface
The `Handler` interface abstracts the underlying provider (Tally or OTel). It provides methods to create metric interfaces:
-   `Counter(name string) CounterIface` [common/metrics/metrics.go:37-37]()
-   `Gauge(name string) GaugeIface` [common/metrics/metrics.go:38-38]()
-   `Timer(name string) TimerIface` [common/metrics/metrics.go:39-39]()
-   `Histogram(name string, unit MetricUnit) HistogramIface` [common/metrics/metrics.go:40-40]()

### OpenTelemetry Implementation
The `otelMetricsHandler` implements these by wrapping OTel instruments. Because OTel does not have a native synchronous gauge, Temporal implements a `gaugeAdapter` that stores values in a `sync.Map` and provides them via a callback to the OTel `Float64ObservableGauge`. [common/metrics/otel_metrics_handler.go:100-123]()

Title: Metric Handler and Gauge Adapter Class Relationships
```mermaid
classDiagram
    class Handler {
        <<interface>>
        +Counter(string) CounterIface
        +Gauge(string) GaugeIface
        +Timer(string) TimerIface
        +Histogram(string, MetricUnit) HistogramIface
        +WithTags(...Tag) Handler
    }
    class otelMetricsHandler {
        -log.Logger l
        -attribute.Set set
        -OpenTelemetryProvider provider
        -sync.Map gauges
        +Counter(string) CounterIface
        +Gauge(string) GaugeIface
    }
    class gaugeAdapter {
        -sync.Mutex lock
        -map[attribute.Distinct]gaugeValue values
        +callback(context.Context, Float64Observer)
    }
    Handler <|-- otelMetricsHandler
    otelMetricsHandler *-- gaugeAdapter
```

Sources: [common/metrics/otel_metrics_handler.go:17-46](), [common/metrics/otel_metrics_handler.go:100-123](), [common/metrics/otel_metrics_handler.go:137-144](), [common/metrics/defs.go:62-76]()

## Configuration and Exporters

Metrics behavior is controlled via the `Config` struct in `common/metrics/config.go`. [common/metrics/config.go:20-43]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `Prometheus` | `*PrometheusConfig` | Configuration for the Prometheus exporter (Framework: Tally or OpenTelemetry) [common/metrics/config.go:26-26]() |
| `Statsd` | `*StatsdConfig` | Configuration for StatsD (Framework: Tally or OpenTelemetry) [common/metrics/config.go:27-27]() |
| `ExcludeTags` | `map[string][]string` | Allows replacing specific tag values with `_tag_excluded_` to reduce cardinality [common/metrics/config.go:35-35]() |
| `Prefix` | `string` | Prefix added to all outgoing metric names [common/metrics/config.go:42-42]() |

### OpenTelemetry Provider
The `openTelemetryProviderImpl` manages the lifecycle of OTel readers and exporters. [common/metrics/opentelemetry_provider.go:56-84]()
-   **Prometheus**: Uses `exporters.New` to create a Prometheus exporter and starts an HTTP server (default `/metrics`) using `initPrometheusListener`. [common/metrics/opentelemetry_provider.go:124-142]()
-   **StatsD**: Uses a custom `statsdExporter` with a `PeriodicReader` to push metrics to a StatsD agent. [common/metrics/opentelemetry_provider.go:144-160]()

Sources: [common/metrics/config.go:20-69](), [common/metrics/opentelemetry_provider.go:56-84](), [common/metrics/opentelemetry_provider.go:124-160]()

## Structured Logging Tags

Temporal uses a structured logging system built on `go.uber.org/zap`. Tags are defined in `common/log/tag/tags.go` to ensure consistency across the codebase. [common/log/tag/tags.go:1-13]()

### Tag Categories
Tags are categorized to help developers find relevant metadata:
1.  **Common Tags**: `Operation`, `Error`, `ClusterName`, `RequestID`. [common/log/tag/tags.go:32-68]()
2.  **Workflow Tags**: `WorkflowID` (`wf-id`), `WorkflowRunID` (`wf-run-id`), `WorkflowType`. [common/log/tag/tags.go:108-128]()
3.  **System Tags**: `ShardID`, `NamespaceID`, `TaskQueueName`. [common/log/tag/tags.go:187-215]()

### Implementation
Each tag is a `ZapTag` wrapper around `zap.Field`. For example, `WorkflowID` is defined as:
```go
func WorkflowID(workflowID string) ZapTag {
	return NewStringTag(WorkflowIDKey, workflowID)
}
```
[common/log/tag/tags.go:110-112]()

The `zapLogger` implementation handles these tags by converting them into `zap.Field` objects, often including a `logging-call-at` tag to track the source of the log. [common/log/zap_logger.go:138-143]()

Sources: [common/log/tag/tags.go:15-27](), [common/log/tag/tags.go:108-112](), [common/log/tag/tags.go:210-212](), [common/log/zap_logger.go:138-143]()

## Tracing Integration

Tracing is integrated via OpenTelemetry. The server utilizes a `trace.Tracer` injected into handlers. For example, the `History` service `Handler` includes a `tracer trace.Tracer` member (`service/history/handler.go:102`). [service/history/handler.go:102-102]() This allows for span creation and propagation across RPC boundaries using standard OTel interceptors and context propagation.

Sources: [service/history/handler.go:100-105]()

## Instrumentation in Services and Client Side

Every service (Frontend, History, Matching, Worker) is instrumented using the `metrics.Handler` injected via the `fx` dependency injection framework.

### Service Initialization
Services receive a `metrics.Handler` during construction. In the `History` service, the `NewHandlerArgs` struct explicitly requires `MetricsHandler metrics.Handler` (`service/history/handler.go:131`). [service/history/handler.go:131-131]() This handler is then stored in the `Handler` struct (`service/history/handler.go:93`). [service/history/handler.go:93-93]() Similarly, `OperatorHandlerImpl` receives `metrics.Handler` via `NewOperatorHandlerImplArgs` (`service/frontend/operator_handler.go:75`). [service/frontend/operator_handler.go:70-86]()

### Client Side Instrumentation
Clients are also instrumented to provide visibility into inter-service communication. For example, the `History` client is wrapped in a `MetricClient` if a `metricsHandler` is provided in the `rpcClientFactory`. [client/clientfactory.go:119-122]() Similarly, the `Matching` client uses `NewMetricClient` to wrap its internal client implementation. [client/clientfactory.go:153-155]()

Sources: [service/history/handler.go:90-95](), [service/history/handler.go:130-135](), [service/frontend/operator_handler.go:70-86](), [client/clientfactory.go:110-155]()

## Testing Observability & Code-to-Data Flow

The `metricstest` package provides utilities for verifying instrumentation:
-   **CaptureHandler**: A `Handler` implementation that records every call in memory for assertion. [common/metrics/metricstest/capture_handler.go:47-52]()
-   **Snapshot**: Allows taking a point-in-time view of all recorded metrics. [common/metrics/metricstest/metricstest.go:45-48]()

Title: Metric Recording Data Flow from Code Space to Infrastructure Space
```mermaid
graph LR
    subgraph "Code Space"
        Def["common/metrics/defs.go<br/>NewCounterDef"]
        Call["service/history/handler.go<br/>metricsHandler.Counter(...).Inc(1)"]
        Handler["common/metrics/otel_metrics_handler.go<br/>otelCounter.Record"]
    end

    subgraph "Infrastructure Space"
        Provider["common/metrics/opentelemetry_provider.go<br/>openTelemetryProviderImpl"]
        Registry["prometheus/client_golang<br/>prometheus.Registry"]
        Server["http.Server<br/>/metrics"]
    end

    Def --> Call
    Call --> Handler
    Handler --> Provider
    Provider --> Registry
    Registry --> Server
```

Sources: [common/metrics/metricstest/capture_handler.go:45-60](), [common/metrics/metricstest/metricstest.go:40-50](), [common/metrics/otel_metrics_handler.go:86-98](), [common/metrics/opentelemetry_provider.go:124-142](), [service/history/handler.go:93-93](), [common/metrics/defs.go:46-52]()

---

# Page: Service Lifecycle Management

# Service Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cluster/metadata.go](common/cluster/metadata.go)
- [common/cluster/metadata_mock.go](common/cluster/metadata_mock.go)
- [common/cluster/metadata_test.go](common/cluster/metadata_test.go)
- [common/membership/interfaces.go](common/membership/interfaces.go)
- [common/membership/interfaces_mock.go](common/membership/interfaces_mock.go)
- [common/membership/ringpop/factory.go](common/membership/ringpop/factory.go)
- [common/membership/ringpop/factory_test.go](common/membership/ringpop/factory_test.go)
- [common/membership/ringpop/fx.go](common/membership/ringpop/fx.go)
- [common/membership/ringpop/hostinfo.go](common/membership/ringpop/hostinfo.go)
- [common/membership/ringpop/monitor.go](common/membership/ringpop/monitor.go)
- [common/membership/ringpop/monitor_test.go](common/membership/ringpop/monitor_test.go)
- [common/membership/ringpop/service_resolver.go](common/membership/ringpop/service_resolver.go)
- [common/membership/ringpop/test_cluster.go](common/membership/ringpop/test_cluster.go)
- [common/namespace/registry.go](common/namespace/registry.go)
- [common/namespace/registry_mock.go](common/namespace/registry_mock.go)
- [common/sdk/factory.go](common/sdk/factory.go)
- [common/sdk/factory_mock.go](common/sdk/factory_mock.go)
- [common/util/util.go](common/util/util.go)
- [common/util/util_test.go](common/util/util_test.go)
- [service/frontend/task_reachability.go](service/frontend/task_reachability.go)
- [service/worker/common/interface.go](service/worker/common/interface.go)
- [service/worker/common/interface_mock.go](service/worker/common/interface_mock.go)
- [service/worker/pernamespaceworker.go](service/worker/pernamespaceworker.go)
- [service/worker/pernamespaceworker_test.go](service/worker/pernamespaceworker_test.go)

</details>



This page documents how the Temporal server starts and stops each service, registers them with the membership ring, evicts them upon shutdown, and manages gRPC health check status during startup and draining. The focus is on the mechanics of service lifecycle operations, membership integration, and health signaling. It also explains the Worker service's per-namespace worker management, which is distinctively complex.

For details on dependency injection wiring and gRPC interceptor chains, consult the related pages [7.5 Dependency Injection with Uber FX]() and [7.4 RPC Infrastructure and Interceptors]().

---

## Overview

Temporal server can host multiple services (Frontend, History, Matching, Worker) simultaneously within a single process. Each service is assembled with a dedicated Uber FX application (`fx.App`) and managed via lifecycle hooks ([temporal/fx.go:159-160]()).

Key types involved in lifecycle management:

| Package             | Type               | Role                                      |
|---------------------|--------------------|-------------------------------------------|
| `temporal`          | `ServerImpl`       | Main server implementation coordinating services [temporal/server_impl.go:28-41]() |
| `temporal`          | `ServicesMetadata` | Metadata descriptor for each `fx.App` [temporal/fx.go:86-90]() |
| `common/membership` | `Monitor`          | Interface for membership ring membership, join, eviction |
| `common/cluster`    | `Metadata`         | Provides cluster configuration and metadata [common/cluster/metadata.go:37-65]() |

Sources: [temporal/fx.go:159-160](), [temporal/server_impl.go:28-41](), [temporal/fx.go:86-90](), [common/cluster/metadata.go:37-65]()

---

## Service Startup and Membership Registration

### Lifecycle Hook Wiring

The server's `TopLevelModule` invokes construction of `ServerImpl` and coordinates service lifecycle through fx hooks [`temporal/fx.go:140-160`]().

`ServerImpl` exposes a `Start()` method that orchestrates full server startup, including:

1. **System Namespace Initialization**: Calls `initSystemNamespaces` to ensure essential namespaces are created in persistent storage ([temporal/server_impl.go:92-104]()).

2. **Ordered Service Startup**: Services are started in a predefined order—Matching first, then History, followed by Frontend services, and finally the Worker service ([temporal/server_impl.go:133-146]()).

3. **Starting fx.App Instances**: Each service's `fx.App` is started, triggering construction and start hooks ([temporal/server_impl.go:140]()).

### Cluster Metadata Usage

The `cluster.Metadata` interface tracks the cluster-wide configuration and current cluster information, including master cluster designation and failover versions. It refreshes metadata periodically from persistent storage using an internal refresher goroutine ([common/cluster/metadata.go:104-132]()).

The metadata contains immutable fields (e.g., current cluster name, master cluster name, global namespace enablement) and mutable cluster info maps guarded by mutexes for thread safety.

### Membership Integration

Each service joins the membership ring using a `membership.Monitor` implementation (generally ringpop-based). Joining signals availability to other hosts in the cluster. Services listen to membership changes for dynamic configuration updates and balanced workload distribution.

---

### Startup Sequence Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
      CLIEntry["CLI Entry Point"]
      InitSystemNS["System Namespace Initialization"]
      StartServices["Ordered Service Startup"]
    end

    subgraph "Code Entity Space"
      MainGo["cmd/server/main.go"]
      NewServer["temporal.NewServer()"]
      ServerImpl["temporal.ServerImpl"]
      InitNSFunc["temporal.initSystemNamespaces()"]
      FxApp["fx.App Instances"]
    end

    CLIEntry --> MainGo
    MainGo --> NewServer
    NewServer --> ServerImpl
    ServerImpl --> InitNSFunc["1. InitSystemNamespaces"]
    ServerImpl --> FxApp["2. Start Services fx.App"]
    InitSystemNS --> StartServices
    StartServices --> FxApp

    style CLIEntry fill:none,stroke-dasharray: 5 5
    style InitSystemNS fill:none,stroke-dasharray: 5 5
    style StartServices fill:none,stroke-dasharray: 5 5
```

Sources: [cmd/server/main.go:28-31](), [temporal/server_impl.go:88-107](), [temporal/fx.go:140-160](), [common/cluster/metadata.go:104-132]()

---

## Worker Service Lifecycle Management

The Worker service lifecycle is managed differently due to its use of the `PerNamespaceWorkerManager`. This manager controls the SDK workers that run internal system workflows on a per-namespace basis ([service/worker/pernamespaceworker.go:44-66]()).

### PerNamespaceWorkerManager Lifecycle

- **Start ([service/worker/pernamespaceworker.go:135-159]())**:  
  Registers a callback to the `namespace.Registry` to listen for namespace registration or state changes. Also listens to the membership service resolver's membership change events to trigger worker updates.

- **Membership Change Listener**:  
  On membership updates via a channel, triggers a refresh of all per-namespace workers to add or remove workers depending on host assignment and namespace state ([service/worker/pernamespaceworker.go:201-219]()).

- **Stopping ([service/worker/pernamespaceworker.go:161-187]())**:  
  Stops background update loops, unregisters callbacks, removes membership listeners, and gracefully stops all running SDK workers for each namespace. Cleans internal maps.

### Worker Instance Lifecycle

Each `perNamespaceWorker` manages an SDK Workflow Worker allocated to a namespace and optional components. It handles refresh cycles with retry (`backoff.Retrier`), delayed restart timers, and client/worker construction. It uses a start rate limiter to avoid startup storms.

---

### Worker Lifecycle Diagram: Natural Language to Code Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    WkrStart["Worker Service Start"]
    NSChange["Namespace State Change"]
    MembChange["Membership Change"]
    WkrStop["Worker Service Stop"]
  end

  subgraph "Code Entity Space"
    PerNSManager["PerNamespaceWorkerManager"]
    NSRegistry["namespace.Registry"]
    ServiceResolver["membership.ServiceResolver"]
    StartFunc["Start() [pernamespaceworker.go:135-159]"]
    NamespaceCB["namespaceCallback() [pernamespaceworker.go:189-191]"]
    MembListener["membershipChangedListener() [pernamespaceworker.go:201-209]"]
    RefreshAll["refreshAll() [pernamespaceworker.go:193-199]"]
    StopFunc["Stop() [pernamespaceworker.go:161-187]"]
  end

  WkrStart --> StartFunc
  NSChange --> NamespaceCB
  MembChange --> MembListener
  MembListener --> RefreshAll
  RefreshAll --> PerNSManager
  WkrStop --> StopFunc

  PerNSManager --> NSRegistry
  PerNSManager --> ServiceResolver
```

Sources: [service/worker/pernamespaceworker.go:135-163](), [service/worker/pernamespaceworker.go:165-195](), [service/worker/pernamespaceworker.go:201-223]()

---

## Shutdown and Drain Mechanics

### Server Stop Procedure

The `ServerImpl.Stop` method is invoked to gracefully shut down the server ([temporal/server_impl.go:109-124]()):

1. **Signal shutdown**: Closes the `stoppedCh` channel to notify external watchers or orchestration systems shutdown has started ([temporal/server_impl.go:110]()).

2. **Reverse ordered service stop**: Services are stopped in reverse of startup order. The Worker service stops first, then Frontend and History, and finally Matching stops last to coordinate workload cessation ([temporal/server_impl.go:112-118]()).

3. **Metric cleanup**: Stops the metrics handler to flush any telemetry and metrics buffers ([temporal/server_impl.go:120-122]()).

### Drain State and Membership Ring

During shutdown, services mark themselves as draining in the membership system so that new incoming requests can bypass this node and traffic can be drained gently. This is coordinated via the membership `Monitor` interface [common/membership/interfaces.go:36-66]() methods like `SetDraining()` and `EvictSelf()`.

The ringpop monitor implementation handles eviction propagation so other cluster members detect the node leaving.

---

## gRPC Health Checks and Interceptors

Temporal includes a `HealthCheckInterceptor` which watches the health of gRPC endpoints to guide load balancers and orchestrators ([common/rpc/interceptor/health_check.go:127-150]()).

### Health Signal Aggregation

- The interceptor tracks RPCs excluding long-polling or expected slow APIs (e.g., `GetWorkflowExecutionHistory` with `WaitNewEvent=true`) ([common/rpc/interceptor/health_check.go:155-170]()).

- It records latency and error signals into a sliding window moving average inside `healthSignalAggregatorImpl` ([common/rpc/interceptor/health_check.go:200-211]()).

- Based on this aggregated signal, the service health status can be reported dynamically.

### Health Monitoring Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "gRPC Client"
    participant Interceptor as "HealthCheckInterceptor"
    participant Aggregator as "HealthSignalAggregator"
    participant Handler as "Service Handler"

    Client->>Interceptor: Unary RPC request
    Interceptor->>Interceptor: isExcludedAPI() check
    Interceptor->>Handler: Invoke handler
    Handler-->>Interceptor: Response + error
    alt Standard API
      Interceptor->>Aggregator: Record(latency, error)
      Aggregator->>Aggregator: Update moving window average
    end
    Interceptor-->>Client: Return response
```

### Configuration

Health aggregation features (basic and percentile tracking) can be toggled via dynamic configuration flags ([common/rpc/interceptor/health_check.go:190-211]()).

---

# Summary Table of Lifecycle Key Interfaces & Classes

| Concept                           | Code Entity                       | Description                              |
|----------------------------------|----------------------------------|------------------------------------------|
| Service Bootstrapper             | `ServerImpl`                     | Orchestrates service startup and stop   |
| fx Lifecycle Hook Invoker         | `ServerLifetimeHooks`            | Invokes Start/Stop hooks in `fx.App`s   |
| Cluster Metadata                 | `cluster.Metadata`               | Holds cluster state, refreshed from DB  |
| Membership Monitor (ringpop)    | `membership.Monitor` (`ringpop.monitor`) | Joins and manages membership ring  |
| Membership Resolver             | `membership.ServiceResolver` (`ringpop.serviceResolver`) | Provides host lookup for resources |
| Worker Per Namespace Manager     | `PerNamespaceWorkerManager`      | Manages internal SDK workers per namespace |
| Worker Membership Listener       | `membershipChangedListener()`    | Reacts to changes in membership ring    |
| Namespace Registry Callback      | `namespaceCallback()`            | Reacts to namespace create/update/delete |
| gRPC HealthCheck Interceptor     | `HealthCheckInterceptor`         | Tracks and reports RPC health             |

---

# Detailed Annotated Diagram for Membership & Lifecycle

```mermaid
graph TD
    ServerImpl["temporal.ServerImpl"]
    FxApp["fx.App (per-service)"]
    MembershipMonitor["membership.Monitor (ringpop.monitor)"]
    ClusterMetadata["cluster.Metadata (metadataImpl)"]
    WorkerManager["PerNamespaceWorkerManager"]
    NamespaceRegistry["namespace.Registry"]
    ServiceResolver["membership.ServiceResolver (ringpop.serviceResolver)"]
    HealthCheckInt["HealthCheckInterceptor"]

    ServerImpl --> FxApp
    FxApp --> MembershipMonitor
    FxApp --> ClusterMetadata
    FxApp --> WorkerManager
    WorkerManager --> NamespaceRegistry
    WorkerManager --> ServiceResolver
    FxApp --> HealthCheckInt
```

This diagram shows component relationships relevant to service lifecycle, membership operations, and health monitoring.

Sources: Multiple, including [temporal/fx.go:159-160](), [temporal/server_impl.go:88-146](), [service/worker/pernamespaceworker.go:44-66](), [common/membership/interfaces.go:36-96](), [common/rpc/interceptor/health_check.go:127-211](), [common/cluster/metadata.go:104-132]()

---

# References and Sources

- [temporal/fx.go:140-160]()
- [temporal/server_impl.go:28-146]()
- [service/worker/pernamespaceworker.go:44-223]()
- [common/cluster/metadata.go:37-132]()
- [common/membership/interfaces.go:36-96]()
- [common/membership/ringpop/monitor.go:1-188]()
- [common/membership/ringpop/service_resolver.go:1-245]()
- [common/rpc/interceptor/health_check.go:127-211]()

---

# Page: RPC Infrastructure and Interceptors

# RPC Infrastructure and Interceptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/historyservice/v1/request_response.go-helpers.pb.go](api/historyservice/v1/request_response.go-helpers.pb.go)
- [api/historyservice/v1/service.pb.go](api/historyservice/v1/service.pb.go)
- [api/historyservice/v1/service_grpc.pb.go](api/historyservice/v1/service_grpc.pb.go)
- [api/historyservicemock/v1/service.pb.mock.go](api/historyservicemock/v1/service.pb.mock.go)
- [api/historyservicemock/v1/service_grpc.pb.mock.go](api/historyservicemock/v1/service_grpc.pb.mock.go)
- [client/history/client_gen.go](client/history/client_gen.go)
- [client/history/metric_client_gen.go](client/history/metric_client_gen.go)
- [client/history/retryable_client_gen.go](client/history/retryable_client_gen.go)
- [cmd/tools/genrpcwrappers/main.go](cmd/tools/genrpcwrappers/main.go)
- [common/authorization/authorizer.go](common/authorization/authorizer.go)
- [common/authorization/claim_mapper.go](common/authorization/claim_mapper.go)
- [common/authorization/claim_mapper_mock.go](common/authorization/claim_mapper_mock.go)
- [common/authorization/default_jwt_claim_mapper.go](common/authorization/default_jwt_claim_mapper.go)
- [common/authorization/default_jwt_claim_mapper_test.go](common/authorization/default_jwt_claim_mapper_test.go)
- [common/authorization/default_token_key_provider.go](common/authorization/default_token_key_provider.go)
- [common/authorization/default_token_key_provider_test.go](common/authorization/default_token_key_provider_test.go)
- [common/authorization/interceptor.go](common/authorization/interceptor.go)
- [common/authorization/interceptor_test.go](common/authorization/interceptor_test.go)
- [common/authorization/principal.go](common/authorization/principal.go)
- [common/authorization/roles.go](common/authorization/roles.go)
- [common/authorization/token_key_provider.go](common/authorization/token_key_provider.go)
- [common/config/config.go](common/config/config.go)
- [common/config/persistence.go](common/config/persistence.go)
- [common/resource/fx.go](common/resource/fx.go)
- [common/rpc.go](common/rpc.go)
- [common/rpc/grpc.go](common/rpc/grpc.go)
- [common/rpc/interceptor/namespace_rate_limit.go](common/rpc/interceptor/namespace_rate_limit.go)
- [common/rpc/interceptor/namespace_rate_limit_test.go](common/rpc/interceptor/namespace_rate_limit_test.go)
- [common/rpc/interceptor/rate_limit.go](common/rpc/interceptor/rate_limit.go)
- [common/rpc/interceptor/telemetry.go](common/rpc/interceptor/telemetry.go)
- [common/rpc/interceptor/telemetry_test.go](common/rpc/interceptor/telemetry_test.go)
- [common/rpc/rpc.go](common/rpc/rpc.go)
- [common/rpc/test/http_test.go](common/rpc/test/http_test.go)
- [common/rpc/test/rpc_common_test.go](common/rpc/test/rpc_common_test.go)
- [common/rpc/test/rpc_localstore_tls_test.go](common/rpc/test/rpc_localstore_tls_test.go)
- [config/development.yaml](config/development.yaml)
- [docker/config_template.yaml](docker/config_template.yaml)
- [proto/internal/temporal/server/api/historyservice/v1/service.proto](proto/internal/temporal/server/api/historyservice/v1/service.proto)
- [service/frontend/nexus_handler_test.go](service/frontend/nexus_handler_test.go)
- [service/history/configs/quotas.go](service/history/configs/quotas.go)

</details>



This document describes the gRPC-based RPC infrastructure used for all communication within the Temporal server, including the comprehensive interceptor chain that wraps RPC handlers with cross-cutting concerns. It covers server-side request processing, interceptor composition and order, and client-side dialing logic, emphasizing the critical aspects such as authentication, telemetry, metrics, error normalization, and request redirection.

---

## gRPC Server Architecture

All Temporal services—Frontend, History, Matching, and Worker—use gRPC as their primary RPC protocol. Each service applies a common pattern for server instantiation, interceptor registration, and lifecycle management through the central `RPCFactory`.

### Service Server Setup

The `RPCFactory` is the core component responsible for:

- Creating gRPC listeners bound to configured addresses and ports.
- Providing service-specific gRPC server options such as TLS credentials and keep-alive policies.
- Supplying dial options and client connections tailored per service with integrated interceptors for authentication, metrics, and error handling.

This factory enables consistent configuration and lifecycle management of all gRPC servers for Temporal services.

### Diagram: RPC Infrastructure Initialization Flow

```mermaid
graph TB
    subgraph "RPCFactory [common/rpc/rpc.go]"
        Config["config.Config"]
        TLS["encryption.TLSConfigProvider"]
        Listener["createGRPCListener()"]
        
        Config --> Listener
        TLS --> FE_Opts["GetFrontendGRPCServerOptions()"]
        TLS --> IN_Opts["GetInternodeGRPCServerOptions()"]
    end
    
    subgraph "Dependency Injection [common/resource/fx.go]"
        Module["resource.Module"]
        Provider["GrpcListenerProvider()"]
        
        FE_Opts -.-> Module
        IN_Opts -.-> Module
        Provider --> Listener
    end
    
    subgraph "gRPC Server Instance"
        Server["grpc.Server"]
        Listener --> Server
    end
```

- The `RPCFactory` loads the service configuration (`config.Config`), and TLS provider.
- It creates a cached listener and provides server options per service (Frontend, Internode).
- The `resource.Module` injects these providers into the Uber FX dependency injection framework for initialization.
- The gRPC server is instantiated using these listeners and options.

**Sources:**  
[common/rpc/rpc.go:42-78]()  
[common/rpc/rpc.go:197-208]()  
[common/rpc/rpc.go:164-182]()  
[common/resource/fx.go:80-117]()  
[common/resource/fx.go:143-145]()

### Keep-Alive and Connection Management

Temporal enforces strict gRPC keep-alive configurations to maintain long-lived connections between services and quickly detect stale peers or failed connections. These settings are exposed in the server configuration under the `RPC` section and influence internode and frontend server behavior.

| Setting                 | Type               | Description                                                                                  | Config Path                                   |
| ------------------------|--------------------|----------------------------------------------------------------------------------------------|----------------------------------------------|
| `MaxConnectionIdle`     | `*time.Duration`   | Maximum duration a connection may be idle before being closed.                             | [common/config/config.go:102-103]()          |
| `MaxConnectionAge`      | `*time.Duration`   | Maximum lifespan of a connection before it is closed regardless of activity.                | [common/config/config.go:103]()               |
| `MaxConnectionAgeGrace` | `*time.Duration`   | Grace period after `MaxConnectionAge` before forced closure.                               | [common/config/config.go:104]()               |
| `Time (KeepAliveTime)`  | `*time.Duration`   | Time after which the server sends PING probes to keep connection alive.                     | [common/config/config.go:105]()               |
| `Timeout (KeepAliveTimeout)` | `*time.Duration` | Timeout for keep-alive PING response from client or server.                                | [common/config/config.go:106]()               |
| `MinTime`               | `*time.Duration`   | Min interval client must wait before sending PING if there's no active RPC.                | [common/config/config.go:120]()               |
| `PermitWithoutStream`   | `*bool`            | Whether to allow PINGs when there are no active streams.                                   | [common/config/config.go:121]()               |

These settings ensure:

- Timely detection of dead connections.
- Balanced resource usage.
- Compliance with client/server keep-alive expectations.

**Sources:**  
[common/config/config.go:99-127]()  
[common/rpc/rpc.go:164-172]()

---

## Interceptor Chain Architecture

Interceptors in Temporal wrap around gRPC RPC handlers to provide common functionalities like authentication authorization, telemetry, logging, rate limiting, deadline propagation, and error normalization.

### Unary Interceptor Composition

Temporal composes interceptors using the standard gRPC chaining mechanism:

- `grpc.ChainUnaryInterceptor` for unary RPCs.
- `grpc.ChainStreamInterceptor` for streaming RPCs.

The exact order ensures that:

- Authentication happens early to establish request identity.
- Telemetry follows to capture authenticated contexts.
- Rate limiting and quotas enforce traffic controls.
- Request redirection happens last before actual handler invocation.

### Diagram: Request Interceptor Pipeline

```mermaid
graph TD
    subgraph "Interceptor Chain [common/rpc/interceptor]"
        E1["TelemetryInterceptor.UnaryIntercept"]
        E2["authorization.Interceptor.Intercept"]
        E3["NamespaceRateLimitInterceptor"]
        E4["ConcurrentRequestLimitInterceptor"]
        E5["RedirectionInterceptor"]
        
        E1 --> E2 --> E3 --> E4 --> E5
    end
    
    E5 --> Handler["Service Handler (e.g., WorkflowHandler)"]
```

- `TelemetryInterceptor` measures request counts, latency, and errors.
- `authorization.Interceptor` enforces auth policies and propagates principal identity.
- `NamespaceRateLimitInterceptor` applies namespace-scoped rate limits.
- `ConcurrentRequestLimitInterceptor` limits outstanding concurrent requests.
- `RedirectionInterceptor` can redirect requests in special scenarios (e.g., failover, multi-cluster setups).

**Sources:**  
[common/rpc/interceptor/telemetry.go:28-36]()  
[common/rpc/interceptor/telemetry.go:165-201]()  
[common/authorization/interceptor.go:83-96]()  
[service/frontend/nexus_handler_test.go:135-179]()

---

## Specific Interceptors and Their Roles

### Telemetry Interceptor

The `TelemetryInterceptor` is responsible for metering Temporal RPC requests with rich insights, including:

- Counting total requests per API method.
- Measuring request latency.
- Error counting with categorization.
- Special handling for "Action" metrics (e.g., billing and usage metering), determined by known gRPC methods or commands.

**Key points:**

- The interceptor retrieves the namespace from the incoming request using `MustGetNamespaceName`.  
- Overrides metric scopes for special cases like long polling of workflow history or Nexus operations.  
- Supports multi-operation RPCs by iterating over contained sub-operations.  
- Optionally logs all request errors, controlled by dynamic config.  
- Emits metrics with the namespace and operation name context tags.

**Key function:**  
`TelemetryInterceptor.UnaryIntercept` implements unary RPC interception logic.  
[common/rpc/interceptor/telemetry.go:165-201]()

**Snippet of the action set:**

```go
var grpcActions = map[string]struct{}{
	startWorkflowExecution: {},
	executeMultiOperation:  {},
	respondWorkflowTaskCompleted: {},
	pollActivityTaskQueue: {},
	queryWorkflow: {},
	updateWorkflowExecutionOptions: {},
	// ... additional methods
}
```

**Sources:**  
[common/rpc/interceptor/telemetry.go:97-112]()  
[common/rpc/interceptor/telemetry.go:28-52]()

---

### Authorization and Identity Interceptor

Temporal supports a robust authorization model that integrates with JWT-based authentication, mutual TLS verification, and namespace-scoped access control.

**How authorization works in the interceptor:**

- TLS connection info is extracted from the gRPC context.  
- Claims are extracted and mapped from the token or TLS certificate principal.  
- The configured `Authorizer` is invoked to decide whether the request is permitted.  
- Principal info is propagated to downstream calls via request metadata if enabled.  
- Supports dynamic config toggles for features such as cross-namespace command authorization and streaming call exemption.

**Key class:**  
`authorization.Interceptor` implements the gRPC unary and stream server interceptors.  
[common/authorization/interceptor.go:83-185]()

**Key points:**

- An unauthenticated or unauthorized request returns a `PermissionDenied` gRPC error.  
- The interceptor enforces namespace existence if necessary.  
- Authorization failures emit metrics via `metrics.Handler`.  
- The interceptor strips any inbound principal headers to prevent spoofing.

**Sources:**  
[common/authorization/interceptor.go:99-127]()  
[common/authorization/interceptor.go:135-185]()

---

### Error Normalization and Handling

Temporal normalizes errors transparently in client and server interceptors. 

On the **client-side**:

- The `errorInterceptor` wraps unary RPC client calls to convert gRPC status errors into Temporal domain-specific `serviceerror` types.  
- This provides consistent error handling across all Temporal clients.

On the **streaming RPC side**:

- A similar `StreamErrorInterceptor` is applied to convert errors from streaming RPC calls.

**Key function:**  
`errorInterceptor` in `common/rpc/grpc.go`.  
[common/rpc/grpc.go:114-125]()

**Sources:**  
[common/rpc/grpc.go:114-125]()  
[common/rpc/grpc.go:103-104]()

---

## Client-Side RPC Infrastructure

### Dialing and Security

Outgoing RPC calls between Temporal services use a standard `Dial` function designed to:

- Use TLS if configured; else fallback to insecure credentials.  
- Install a default chain of client interceptors:
  - `headersInterceptor`: injects propagated headers.
  - A metrics interceptor: tracks client-side metrics and propagates trailers.
  - `errorInterceptor`: converts gRPC errors to Temporal service errors.
- Set a backoff policy with capped max delay of 10 seconds for reconnects.  
- Apply max message size limits suitable for internode communication.

**Key function:**  
`Dial(hostName string, tlsConfig *tls.Config, logger log.Logger, metricsHandler metrics.Handler, opts ...grpc.DialOption) (*grpc.ClientConn, error)`  
[common/rpc/grpc.go:50-112]()

---

### Connection Management in RPCFactory

The `RPCFactory` maintains cached connections for internode communication and manages the lifecycle of gRPC connections.

- Provides TLS configuration for different client categories: frontend, internode, remote clusters.  
- Supports creation of gRPC listeners binding to configured IP or localhost.  
- Performs periodic cleanup of idle internode connections every 30 minutes.  
- Uses a once-only pattern (`sync.OnceValue`) to create singleton connections or listeners lazily on demand.

**Key methods:**  
- `GetGRPCListener()` returns a listener, created once and cached.  
- `GetFrontendGRPCServerOptions()` returns TLS-enabled server options for the frontend.  
- `GetInternodeGRPCServerOptions()` behaves similarly but for internode communications.

**Sources:**  
[common/rpc/rpc.go:82-126]()  
[common/rpc/rpc.go:197-230]()  
[common/rpc/rpc.go:164-182]()

---

## Summary of Key Components

| Component                    | File Path                            | Role                                                          |
|-----------------------------|------------------------------------|---------------------------------------------------------------|
| `RPCFactory`                | `common/rpc/rpc.go`                 | Central factory for gRPC listeners, server options, and clients. |
| `TelemetryInterceptor`      | `common/rpc/interceptor/telemetry.go`| Collects detailed metrics, action counts, and logs telemetry.  |
| `authorization.Interceptor` | `common/authorization/interceptor.go`| Enforces authentication and authorization on RPC calls.        |
| `GroupTLS`                  | `common/config/config.go`           | TLS configuration structure for clients and servers.           |
| `Dial`                      | `common/rpc/grpc.go`                | Standard client dialing function with default interceptors.    |

---

# References

- [common/rpc/rpc.go:42-208]()  
- [common/rpc/interceptor/telemetry.go:28-201]()  
- [common/authorization/interceptor.go:83-185]()  
- [common/rpc/grpc.go:50-125]()  
- [common/resource/fx.go:80-145]()  
- [common/config/config.go:74-127]()

---

# Page: Dependency Injection with Uber FX

# Dependency Injection with Uber FX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/server/main.go](cmd/server/main.go)
- [temporal/fx.go](temporal/fx.go)
- [temporal/server.go](temporal/server.go)
- [temporal/server_impl.go](temporal/server_impl.go)
- [temporal/server_option.go](temporal/server_option.go)
- [temporal/server_options.go](temporal/server_options.go)

</details>



This page documents how Temporal uses Uber's FX framework for dependency injection to build, configure, and manage its multi-service architecture. FX enables composing complex service dependency graphs with lifecycle management, configuration propagation, and consistency checks.

## Overview

Temporal's server consists of multiple services — Frontend, History, Matching, and Worker — each requiring numerous interdependent components. Using Uber FX provides:

- **Automated Dependency Resolution**: FX constructs the dependency graph, injecting dependencies by type.
- **Lifecycle Management**: Startup and shutdown hooks are coordinated via FX lifecycle.
- **Configuration and Options Propagation**: Static configuration and dynamic config clients flow down the graph.
- **Modularity & Composition**: Providers are grouped into modules per service and infrastructure layers.

The server entrypoint creates an FX App by composing all service modules and common functionality under a `TopLevelModule`, then invokes lifecycle hooks to start services.

Sources: [temporal/fx.go:138-173](), [temporal/server.go:43-46]()

---

## 1. TopLevelModule Structure

The `TopLevelModule` is the root FX module defining all base providers and submodules for the entire Temporal server. It includes:

- Core server constructs (e.g. `ServerFx`, `ServerOptionsProvider`)
- Service-specific modules: History, Matching, Frontend, Internal Frontend, Worker
- Shared infrastructure modules: dynamicconfig, pprof, tracing, CHASM, serialization, logging adapters

This composite module bundles all features and service providers, enabling the instantiation of any combination of Temporal services.

```mermaid
graph TB
    subgraph "TopLevelModule [temporal/fx.go:138-158]"
        TLM["TopLevelModule"]
        TLM --> HistoryProv["HistoryServiceProvider"]
        TLM --> MatchingProv["MatchingServiceProvider"]
        TLM --> FrontendProv["FrontendServiceProvider"]
        TLM --> InternalFrontendProv["InternalFrontendServiceProvider"]
        TLM --> WorkerProv["WorkerServiceProvider"]

        TLM --> DynConfig["dynamicconfig.Module"]
        TLM --> PProf["pprof.Module"]
        TLM --> Trace["TraceExportModule"]
        TLM --> Chasm["chasm.Module"]
        TLM --> Serialization["serialization.Module"]
        TLM --> FxLogAdapter

        TLM --> ServerFx["NewServerFxImpl & ServerOptionsProvider"]
    end
```

Each service provider module supplies service-specific handlers, engines, interceptors, and lifecycle hooks that FX uses to compose a running service.

Sources: [temporal/fx.go:138-158]()

---

## 2. Service FX Modules

Each major service provides its own FX module grouping related components.

### Example: History Service Module

- Defines providers for `MutableState`, `HistoryEngineFactory`, `ShardController`, and the `Handler` implementing the gRPC server interface.
- Includes invocation of lifecycle hooks to register start/stop behavior
- Integrates shared modules like resource, dynamicconfig, and chasm

This pattern is the same in other services (Frontend, Matching, Worker).

```mermaid
graph TB
    subgraph "HistoryServiceModule [service/history/fx.go]"
        HistoryModule["History Module"]
        HistoryModule --> Providers["Providers e.g., NewHandler, NewEngineFactory"]
        HistoryModule --> LifecycleHooks["Invoke(ServiceLifetimeHooks)"]
        HistoryModule --> SharedModules["resource.Module, chasm.Module, serialization.Module"]
    end
```

Sources: [service/history/fx.go:60-129]()

---

## 3. ServerOptions and Provider Pattern

At the heart of Temporal FX initialization is the `serverOptionsProvider`, a composite provider that collects all server-level configuration, logging, dynamic config clients, resolver instances, interceptors, authorizers, and factories.

### Server Options Construction & Validation

1. `ServerOptionsProvider` takes a list of functional options, applies them to a `serverOptions` struct.
2. It loads configuration files or directories if not already supplied.
3. Performs validation of service names and persistence compatibility.
4. Constructs essential components like loggers, client factories, metrics handlers.
5. Returns all these under `fx.Out` so they can be consumed by any dependent constructors.

```go
type serverOptionsProvider struct {
    fx.Out
    ServerOptions              *serverOptions
    StopChan                   chan any
    StartupSynchronizationMode synchronizationModeParams

    Config      *config.Config
    Logger      log.Logger
    // ... other providers like MetricsHandler, Authorizer, etc.
}
```

This approach centralizes core configuration initialization and exposes consistent providers to all services.

Sources: [temporal/fx.go:175-211](), [temporal/server_option.go:26-186](), [temporal/server_options.go:29-143]()

---

## 4. Provider Pattern in FX

### Signature and Dependency Injection

Providers are constructor functions declared with input parameters that FX automatically supplies based on their types (including `fx.In` structs) and returning created components (`fx.Out` structs or plain return).

For example, the History service provides:

- `ConfigProvider` — accepts `*dynamicconfig.Collection`, returns the History service config.
- `HandlerProvider` — accepts dependencies like `ShardController`, persistence managers, logger, and returns a `*history.Handler`.
- `ServiceProvider` — accepts the handler and constructs the full service, registering lifecycle hooks.

### Natural Language to Code Entity Association

```mermaid
graph LR
  subgraph "Natural Language Space"
    NLInputs["Dynamic Config, Persistence Config, Logger"]
    NLLogic["Initialize Service Config & Handlers"]
    NLOutputs["Constructed Service Instances"]
  end

  subgraph "Code Entity Space"
    DC["*dynamicconfig.Collection"]
    PC["config.Persistence"]
    HistConfig["ConfigProvider(dc, pc) -> *configs.Config"]
    Handler["HandlerProvider(depends on Config, ShardController, Logger) -> *history.Handler"]
    Service["NewServiceProvider(handler, etc.) -> *history.Service"]
  end

  NLInputs -.-> DC
  NLLogic -.-> HistConfig --> Handler --> Service
  NLOutputs -.-> Service
```

This model is repeated across all services with varying complexity.

Sources: [service/history/fx.go:70-180](), [service/frontend/fx.go:90-181]()

---

## 5. Startup Consistency Checks

Temporal performs rigorous consistency and compatibility checks during server startup, integrated into the FX provider chain.

- `ServerOptionsProvider` validates service names against the config and runs persistence version compatibility checks.
- Validation errors cause the FX app construction to fail early, avoiding invalid runtime states.
- Logs warnings if static host maps are missing for any required service or if cluster metadata mismatches persisted values.
- Ensures system namespaces are initialized in persistence storage before starting service instances.

This design ensures the server only starts when configuration and persistence backends are consistent and ready.

Sources: [temporal/fx.go:175-211](), [temporal/server_impl.go:148-198]()

---

## 6. Server Startup Lifecycle Management

Temporal leverages FX lifecycle hooks to coordinate starting and stopping service components cleanly.

- Each service's `Start()` and `Stop()` methods are registered with FX lifecycle to be invoked appropriately.
- Services are started in dependency order (e.g., Matching → History → Frontend → Worker) defined in `initOrder` map.
- Shutdown occurs in reverse order to release dependencies safely.
- Errors during startup are aggregated and reported.

```mermaid
graph TB
    StartEvent["fx.Lifecycle.Start"]
    ServiceStart["Service.Start()"]
    Running["Service running (e.g., gRPC server)"]
    StopEvent["fx.Lifecycle.Stop"]
    ServiceStop["Service.Stop()"]

    StartEvent --> ServiceStart --> Running --> StopEvent --> ServiceStop
```

Sources: [temporal/fx.go:157-160](), [temporal/server_impl.go:47-146](), [service/history/fx.go:100-108](), [service/matching/service.go:62-125]()

---

## 7. Data Flow in Service Initialization

The data and flow of execution from configuration to running service via FX dependency injection can be visualized for the History service:

```mermaid
graph TB
    subgraph "History Service Initialization Flow"
        DC["dynamicconfig.Collection"]
        PC["config.Persistence"]
        Config["History Service Config"]
        ShardCtrl["Shard Controller"]
        Handler["history.Handler"]
        Service["History Service"]
    end

    DC --> Config
    PC --> Config
    Config --> ShardCtrl
    ShardCtrl --> Handler
    Handler --> Service
```

Sources: [service/history/fx.go:60-129](), [service/history/service.go:40-65]()

---

## Summary Table of Key FX Entities and Roles

| Code Entity                   | Role and Purpose                                                       | File Reference                      |
|-------------------------------|------------------------------------------------------------------------|-----------------------------------|
| `TopLevelModule`               | Root FX module combining all service and infrastructure modules          | `temporal/fx.go:138-158`           |
| `ServerOptionsProvider`        | Provider sets up server config, logger, resolver, authorizers, and factories | `temporal/fx.go:175-211`           |
| `NewServerFxImpl`              | Constructs the concrete `ServerImpl` with service metadata and options   | `temporal/fx.go:140-173`           |
| `HistoryServiceProvider`       | Provides History service components: config, handler, engines, lifecycle | `service/history/fx.go:60-129`     |
| `ServiceLifetimeHooks`         | Registers start/stop hooks for services with FX lifecycle                | `service/history/fx.go:100-110`    |
| `initOrder`                    | Controls service start and stop order                                   | `temporal/server_impl.go:44-53`    |
| `serverOptions`                | Aggregates configured server options and dependencies                    | `temporal/server_options.go:29-143` |
| `serverOptionsProvider` struct | Output struct for bundled server options and components                  | `temporal/fx.go:96-136`            |

---

# Additional Notes

- Service-specific modules define precise provider functions for their handlers, engines, and interceptors to enable modular builds.
- FX's `fx.In` and `fx.Out` structs enable grouping related parameters or outputs, facilitating composition.
- Dynamic config is widely used as a dependency to supply fine-tuned runtime settings.
- Consistency and compatibility checks integrated into `ServerOptionsProvider` help avoid runtime failures due to config version mismatch.
- Services log detailed startup info and stop gracefully on termination signals via FX lifecycle hooks.

---

# References

- **Top-Level Module and Server FX Initialization**: [temporal/fx.go:138-173]()
- **Server Options and Validation**: [temporal/server_option.go:26-186](), [temporal/server_options.go:29-143]()
- **Server Implementation & Lifecycle**: [temporal/server_impl.go:25-198]()
- **Service Modules and Providers**: [service/history/fx.go:60-129](), [service/frontend/fx.go:77-149]()
- **Service Startup via FX Lifecycle**: [service/history/fx.go:100-110](), [service/matching/service.go:62-125]()
- **Service Construction Flows**: [service/history/fx.go:145-201]()

---

# Page: Task Scheduling Framework

# Task Scheduling Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/backoff/retry.go](common/backoff/retry.go)
- [common/backoff/retry_test.go](common/backoff/retry_test.go)
- [common/backoff/retrypolicy.go](common/backoff/retrypolicy.go)
- [common/backoff/retrypolicy_test.go](common/backoff/retrypolicy_test.go)
- [common/cache/cache.go](common/cache/cache.go)
- [common/cache/lru.go](common/cache/lru.go)
- [common/cache/lru_test.go](common/cache/lru_test.go)
- [common/cache/simple.go](common/cache/simple.go)
- [common/cache/simple_test.go](common/cache/simple_test.go)
- [common/cache/size_getter.go](common/cache/size_getter.go)
- [common/persistence/nosql/nosqlplugin/cassandra/gocql/errors.go](common/persistence/nosql/nosqlplugin/cassandra/gocql/errors.go)
- [common/persistence/nosql/nosqlplugin/cassandra/gocql/errors_test.go](common/persistence/nosql/nosqlplugin/cassandra/gocql/errors_test.go)
- [common/tasks/benchmark_test.go](common/tasks/benchmark_test.go)
- [common/tasks/interleaved_weighted_round_robin.go](common/tasks/interleaved_weighted_round_robin.go)
- [common/tasks/interleaved_weighted_round_robin_test.go](common/tasks/interleaved_weighted_round_robin_test.go)
- [common/tasks/scheduler.go](common/tasks/scheduler.go)
- [common/tasks/scheduler_mock.go](common/tasks/scheduler_mock.go)
- [common/tasks/task.go](common/tasks/task.go)
- [common/tasks/task_mock.go](common/tasks/task_mock.go)
- [service/history/configs/task.go](service/history/configs/task.go)
- [service/history/queues/executable.go](service/history/queues/executable.go)
- [service/history/queues/executable_mock.go](service/history/queues/executable_mock.go)
- [service/history/queues/executable_test.go](service/history/queues/executable_test.go)
- [service/history/queues/metrics.go](service/history/queues/metrics.go)
- [service/history/queues/priority_assigner.go](service/history/queues/priority_assigner.go)
- [service/history/queues/priority_assigner_test.go](service/history/queues/priority_assigner_test.go)
- [service/history/queues/rescheduler.go](service/history/queues/rescheduler.go)
- [service/history/queues/rescheduler_mock.go](service/history/queues/rescheduler_mock.go)
- [service/history/queues/rescheduler_test.go](service/history/queues/rescheduler_test.go)
- [service/history/queues/scheduler.go](service/history/queues/scheduler.go)

</details>



## Purpose and Scope

This page documents the generic task scheduling abstractions located in `common/tasks/`. These components provide versatile, composable schedulers used throughout the Temporal server to execute discrete units of work encapsulated as tasks. The framework supports retry semantics, concurrency control, task ordering, prioritization, and graceful shutdown. 

The primary scheduler implementations are:

- `FIFOScheduler`: a simple FIFO queue with worker pool
- `ExecutionQueueScheduler`: a per-key sequential scheduler
- `ExecutionAwareScheduler`: coordinates base scheduler and execution queue scheduler for contention handling
- `InterleavedWeightedRoundRobinScheduler`: weighted round robin across task channels for fairness

These are used extensively by the History service for processing transfer, timer, and replication tasks ([3.4]()).

---

## Core Abstractions

### Task Interface

All schedulable units (tasks) implement the generic `Task` interface ([common/tasks/task.go:19-40]()) which defines:

| Method           | Description                                                  |
|------------------|--------------------------------------------------------------|
| `Execute() error` | The logic to perform the task's work                         |
| `HandleErr(error) error` | Optional error transformation for retry decisions      |
| `IsRetryableError(error) bool` | Whether to retry the task on the error          |
| `RetryPolicy() backoff.RetryPolicy` | Retry schedule for backoff                 |
| `Abort()`        | Called to abort task when scheduler shuts down               |
| `Cancel()`       | Called when submitter cancels the task                        |
| `Ack()`          | Called on successful completion                               |
| `Nack(error)`    | Called when task fails final attempt                          |
| `Reschedule()`   | Marks task to be reset for retry                              |
| `State() State`  | Returns task's current lifecycle state                        |

### Scheduler Interface

Schedulers must implement `Scheduler[T Task]` that exposes:

```go
type Scheduler[T Task] interface {
    Start()
    Stop()
    Submit(T)         // blocking enqueue
    TrySubmit(T) bool // non-blocking, returns false if rejected
}
```

They manage the lifecycle and concurrency of tasks and provide submission APIs.

---
## FIFOScheduler

### Overview

`FIFOScheduler[T Task]` ([common/tasks/fifo_scheduler.go:1-231]()) is a base scheduler using buffered channels and a worker goroutine pool:

- Tasks are queued in a channel (`tasksChan`) of configurable size.
- The number of workers (`workerCount`) is dynamically adjustable at runtime.
- Workers dequeue tasks, execute their `Execute()` method with retry logic, and invoke `Ack()` or `Nack()`.

### Key Components and Flow

- **FIFOSchedulerOptions** controls buffer size and worker count ([common/tasks/fifo_scheduler.go:19-22]()).
- Upon Start, workers are spawned, each consuming from `tasksChan`.
- `Submit()` and `TrySubmit()` add tasks to `tasksChan`.
- Worker goroutine calls `executeTask()`:
  - Performs retries using `backoff.ThrottleRetry` based on the task's `RetryPolicy()` and `IsRetryableError()`.
  - Reports success/failure back to the task.
- Workers gracefully stop via a shutdown channel.
- Worker count changes are handled dynamically by adding/removing workers ([common/tasks/fifo_scheduler.go:141-162]()).

---

### FIFOScheduler Task Processing Flow

```mermaid
graph TD
  I["Submit(task) / TrySubmit(task)"] --> T["tasksChan (chan T)"]
  T --> W1["workerShutdownCh[]"]
  W1 --> W2["processTask(shutdownCh)"]
  W2 --> W3["executeTask(task)"]
  W3 --> B["backoff.ThrottleRetry"]
  B --> E["task.Execute()"]
  E --> A1["task.Ack() on success"]
  E --> N1["task.Nack(err) on failure"]
  J["dynamicconfig.TypedSubscribable[int]"] --> C1["updateWorkerCount(n)"]
  C1 --> W1
```

Sources: [common/tasks/fifo_scheduler.go:1-231](), [common/backoff/retry.go:50-102]()

---

## ExecutionQueueScheduler

### Overview

`executionQueueScheduler[T Task]` ([common/tasks/execution_queue_scheduler.go:1-285]()) provides **per-key sequential** task execution:

- Tasks are grouped by a **queue key** (determined by `QueueKeyFn`) into individual queues.
- Within each queue, tasks execute serially with a configurable concurrency limit (`QueueConcurrency`).
- Queues idle longer than `queueTTL` are cleaned up to conserve resources.
- This supports workflow execution message serialization avoiding data races and contention.

### Workflow

- `TrySubmit(task)` routes the task to a queue by key.
- `runWorker` goroutines process tasks from the queue sequentially.
- Worker exits after draining the queue - new submissions spin up workers as needed.
- A periodic sweeper (`runSweeper`) removes unused queues according to TTL ([common/tasks/execution_queue_scheduler.go:250-281]()).

---

### ExecutionQueueScheduler Processing Diagram

```mermaid
sequenceDiagram
  participant Caller
  participant Scheduler
  participant Queue
  participant Worker
  participant Sweeper

  Caller->>Scheduler: TrySubmit(task)
  Scheduler->>Scheduler: queueKeyFn(task) -> key
  Scheduler->>Queue: appendTaskLocked(task)
  Scheduler->>Worker: spawn runWorker (if none)
  Scheduler->>Sweeper: start runSweeper (if none)

  Worker->>Queue: pop task (with lock)
  Worker->>Worker: execute task (with retry)
  Worker->>Worker: task.Ack() or task.Nack()
  Worker->>Queue: check if empty; exit if drained

  Sweeper-->>Scheduler: sweepIdleQueues() every queueTTL
  Sweeper-->>Scheduler: delete idle queue entries
```

Sources: [common/tasks/execution_queue_scheduler.go:1-285]()

---

## ExecutionAwareScheduler

### Overview

`ExecutionAwareScheduler[T Task]` ([common/tasks/execution_aware_scheduler.go:1-129]()) is a composite scheduler combining:

- A **base Scheduler** (often a `FIFOScheduler`) handling most tasks concurrently.
- An embedded **executionQueueScheduler** to sequentially process tasks per-workflow execution during contention.

### Contention Handling

- Enabled via a dynamic config flag.
- If a task's workflow execution has an active queue in the executionQueueScheduler, submit the task there for sequential processing.
- Otherwise, submit the task to the base scheduler.
- This approach avoids concurrent processing of conflicting tasks on the same execution.

---

### Task Routing Decision Flow

```mermaid
flowchart TD
  A["Submit(task) or TrySubmit(task)"]
  B{"Is Enabled()?"}
  C{"executionQueueScheduler.HasQueue(key)?"}
  D["executionQueueScheduler.TrySubmit(task)"]
  E{"Task accepted?"}
  F["baseScheduler.Submit()/TrySubmit()"]

  A --> B
  B -->|No| F
  B -->|Yes| C
  C -->|No| F
  C -->|Yes| D
  D --> E
  E -->|Yes| G["Task enqueued & done"]
  E -->|No| F
```

Sources: [common/tasks/execution_aware_scheduler.go:81-115]()

---

## InterleavedWeightedRoundRobinScheduler

### Overview

`InterleavedWeightedRoundRobinScheduler[T Task, K comparable]` ([common/tasks/interleaved_weighted_round_robin.go:1-256]()) implements weighted round robin scheduling across **task channels**. Channels often map to namespace and priority combinations.

It builds fairness into scheduling by interleaving tasks from different channels proportionally to their configured weights.

### Channel Weight Flattening

Weighted channels are flattened into a slice (`iwrrChannels`) for efficient round robin dispatch.

Example:

| Channel Key | Weight |
|-------------|--------|
| 0           | 5      |
| 1           | 3      |
| 2           | 2      |
| 3           | 1      |

Flattened `iwrrChannels`: `[0,0,0,1,0,1,2,0,1,2,3]`

Each channel maintains its own buffered task queue and reference counting to track activity.

### Scheduler Loops and Cleanup

- `eventLoop` dispatches tasks from channels respecting weights.
- `cleanupLoop` periodically removes inactive channels based on `InactiveChannelDeletionDelay`.

### Optimizations

- If no tasks are pending globally, new tasks are sent immediately to the underlying FIFO scheduler bypassing channel queues (direct dispatch).
- Channels are dynamically created on-demand and managed with concurrency-safe reference counters ([common/tasks/interleaved_weighted_round_robin.go:140-147], [common/tasks/interleaved_weighted_round_robin.go:192-207]()).

---

### InterleavedWeightedRoundRobinScheduler Components

```mermaid
graph TD
  subgraph IWRR [InterleavedWeightedRoundRobinScheduler[T,K]]
    FIFO["fifoScheduler Scheduler[T]"]
    TASKS["Incoming tasks TaskChannelKeyFn -> channelKey K"]
    CHANNELS["weightedChannels map[K]*WeightedChannel[T]"]
    FLATTENED["iwrrChannels atomic.Value []*WeightedChannel"]
    EVENTLOOP["eventLoop goroutine"]
    CLEANUPLOOP["cleanupLoop goroutine"]
  end

  TASKS --> CHANNELS
  CHANNELS --> FLATTENED
  EVENTLOOP --> FIFO
  CLEANUPLOOP --> CHANNELS
```

Sources: [common/tasks/interleaved_weighted_round_robin.go:1-256](), [common/tasks/interleaved_weighted_round_robin_test.go:203-249]()

---

## Integration in History Service Scheduler

The History service composes these primitives in its scheduler layer ([service/history/queues/scheduler.go:95-184]()) using:

- A **PriorityAssigner** maps Temporal task types (`queues.Executable`) to priorities ([service/history/queues/priority_assigner.go:32-64]()).
- A high-level `queues.NewScheduler()` returns a `schedulerImpl` combining:

1. `InterleavedWeightedRoundRobinScheduler` at the top-level providing fairness across namespaces and task priorities.
2. Inside uses an `ExecutionAwareScheduler` to manage workflow-level contention via per-execution sequential queues.
3. Base FIFO scheduler underneath executes tasks with a configurable worker pool.

### PriorityAssigner Logic Brief

| Priority         | Typical Tasks                                                                        |
|------------------|------------------------------------------------------------------------------------|
| High (priority 0) | Most transfer and timer tasks working actively                                    |
| Low (priority 1)  | Specific timer timeouts, worker commands, less urgent tasks                        |
| Preemptable (priority 2) | Standby tasks, archival, deletion tasks, less critical or delay-tolerant work |

---

### Scheduler Composition Diagram: Natural Language ↔ Code Entities

```mermaid
graph TD
  subgraph "Code Entity Space"
    SCH["queues.NewScheduler()"]
    IWRR["tasks.InterleavedWeightedRoundRobinScheduler[Executable, TaskChannelKey]"]
    EAS["tasks.ExecutionAwareScheduler[Executable]"]
    FIFO["tasks.FIFOScheduler[Executable]"]
    EXE["queues.Executable"]
    PA["queues.PriorityAssigner"]
  end

  subgraph "Natural Language Space"
    TASK["Temporal Task (transfer/timer/... )"]
    NS["Namespace & Priority Fairness"]
    CONT["Workflow Contention Handling"]
    POOL["Worker Goroutine Pool"]
  end

  TASK -- implements --> EXE
  NS -- managed by --> IWRR
  CONT -- handled by --> EAS
  POOL -- implemented by --> FIFO
  SCH -- composes --> IWRR
  IWRR -- uses --> EAS
  EAS -- uses --> FIFO
  EXE -- priority from --> PA
```

Sources: [service/history/queues/scheduler.go:95-184](), [service/history/queues/priority_assigner.go:32-64]()

---

## Rescheduler

### Overview

The `Rescheduler` ([service/history/queues/rescheduler.go:1-286]()) buffers tasks that fail initial processing (due to rate limits, transient errors, or "busy" conditions) and resubmits them to the main scheduler after a delay.

### Key Details

- Maintains per-channel priority queues of `rescheduledExecutable` tasks indexed by `TaskChannelKey`.
- Uses a `timer.Gate` to efficiently trigger reschedule attempts when tasks become ready ([service/history/queues/rescheduler.go:195-197]()).
- Applies jittered exponential backoff when scheduling retries on congested channels.
- Can immediately flush all tasks from a namespace (failover scenario) via expiration overrides ([service/history/queues/rescheduler.go:139-172]()).

---

# Summary

The Task Scheduling Framework in Temporal combines flexible generic schedulers with fine-grained control over concurrency, ordering, and priority. It enables important production needs such as namespace fairness, workflow execution contention handling, and graceful handling of transient failures through retry and reschedule mechanisms.

This modular architecture allows Temporal services, primarily History, to efficiently process diverse background tasks ensuring consistent state, fairness, and high throughput.

---

# References

- `common/tasks/fifo_scheduler.go` [1-232]()
- `common/tasks/execution_queue_scheduler.go` [1-286]()
- `common/tasks/execution_aware_scheduler.go` [1-130]()
- `common/tasks/interleaved_weighted_round_robin.go` [1-256]()
- `service/history/queues/scheduler.go` [95-184]()
- `service/history/queues/priority_assigner.go` [32-64]()
- `service/history/queues/rescheduler.go` [1-286]()
- `common/tasks/task.go` [19-40]()
- `common/tasks/scheduler.go` [28-34]()
- `common/backoff/retry.go` [50-102]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chasm/context.go](chasm/context.go)
- [chasm/context_mock.go](chasm/context_mock.go)
- [chasm/field.go](chasm/field.go)
- [chasm/field_internal.go](chasm/field_internal.go)
- [chasm/field_test.go](chasm/field_test.go)
- [chasm/field_type.go](chasm/field_type.go)
- [chasm/fields_iterator.go](chasm/fields_iterator.go)
- [chasm/fields_iterator_test.go](chasm/fields_iterator_test.go)
- [chasm/lib/activity/library.go](chasm/lib/activity/library.go)
- [chasm/lib/workflow/library.go](chasm/lib/workflow/library.go)
- [chasm/lib/workflow/workflow_test.go](chasm/lib/workflow/workflow_test.go)
- [chasm/library_core.go](chasm/library_core.go)
- [chasm/test_component_test.go](chasm/test_component_test.go)
- [chasm/test_library_test.go](chasm/test_library_test.go)
- [chasm/tree.go](chasm/tree.go)
- [chasm/tree_test.go](chasm/tree_test.go)
- [service/history/interfaces/chasm_tree.go](service/history/interfaces/chasm_tree.go)
- [service/history/interfaces/chasm_tree_mock.go](service/history/interfaces/chasm_tree_mock.go)
- [service/history/workflow/noop_chasm_tree.go](service/history/workflow/noop_chasm_tree.go)

</details>



This page offers a high-level overview of the advanced capabilities in the Temporal server. These include the CHASM component system for stateful workflow state management, the Nexus operation framework for external/internal workflow operations, sophisticated cross-datacenter replication (NDC) mechanisms, management of history branches, and the namespace system that governs multi-tenant isolation and configuration. Each section introduces a key feature and links to child pages with in-depth coverage.

These advanced subsystems form the backbone of Temporal’s extensibility, consistency, and distributed operation. They interact tightly with the core MutableState and History Service layers but present distinct architectural and code boundaries.

For foundational concepts such as task queues and worker dispatch or the persistence layer, see [Matching Service](#4) and [Persistence Layer](#6) respectively.

---

## Feature Overview

| Feature                   | Primary Packages                         | Link                           |
|---------------------------|----------------------------------------|--------------------------------|
| CHASM Component System    | `chasm/`                               | [HSM and CHASM Component Systems](#8.2) |
| Nexus Operations          | `components/nexusoperations/`          | [Nexus Operations](#8.5)       |
| Standalone Activities     | `chasm/lib/activity/`                   | [Standalone Activities](#8.6)  |
| Cross-Datacenter Replication | `service/history/ndc/`                | [Cross-Datacenter Replication](#8.1) |
| History Branch Management | `service/history/workflow/`             | [History Branch Management](#8.3) |
| Namespace System          | `service/worker/namespace/`, `common/namespace/` | [Namespace System](#8.4)       |

**Advanced Feature Architecture - System and Code Entities**

```mermaid
flowchart TB
    subgraph HistoryService["History Service"]
        MutableState["MutableStateImpl"]
        HSM["hsm.Node\n(service/history/hsm/)"]
        ChasmTree["chasm.Node\n(chasm/tree.go)"]
        ChasmEngine["ChasmEngine\n(service/history/chasm_engine.go)"]
        NDC["HistoryReplicator\n(service/history/ndc/)"]
        BranchMgr["HistoryBranchUtil\n(service/history/workflow/)"]
    end

    subgraph FrontendService["Frontend Service"]
        NexusHTTP["NexusHTTPHandler\n(service/frontend/nexus_http_handler.go)"]
        NexusHandler["nexusHandler\n(service/frontend/nexus_handler.go)"]
        CompletionHandler["completionHandler\n(components/nexusoperations/frontend/handler.go)"]
    end

    subgraph NexusOps["Nexus Operations"]
        OpSM["Operation HSM\n(components/nexusoperations/statemachine.go)"]
        CancelSM["Cancelation HSM\n(components/nexusoperations/statemachine.go)"]
        TaskExec["taskExecutor\n(components/nexusoperations/executors.go)"]
        CmdHandler["commandHandler\n(components/nexusoperations/workflow/commands.go)"]
    end

    subgraph NsSystem["Namespace System"]
        NsRegistry["namespace.Registry\n(common/namespace/)"]
        NsReplication["NamespaceReplicationTask"]
    end

    MutableState --> HSM
    MutableState --> ChasmTree
    ChasmEngine --> ChasmTree
    ChasmEngine --> MutableState
    HSM --> OpSM
    OpSM --> CancelSM
    OpSM --> TaskExec
    CmdHandler --> OpSM
    NexusHTTP --> NexusHandler
    NexusHandler --> CmdHandler
    CompletionHandler --> HistoryService
    NDC --> MutableState
    BranchMgr --> MutableState
    NsRegistry --> MutableState
    NsReplication --> NsRegistry
```

Sources: [chasm/tree.go:89-129](), [components/nexusoperations/executors.go:120-122](), [components/nexusoperations/workflow/commands.go:28-32]()

---

## CHASM Component System

CHASM (Component Hierarchy and State Machine) is the foundational component framework enabling durable, hierarchical, stateful execution inside workflows. It models workflow state as a tree of typed components (`Node` structs) that serialize to persistent `ChasmNode` protobuf messages stored in the database. This design supports strong consistency, fine-grained mutation tracking, and automatic task generation integrated with workflow engines.

Component authors define Go structs embedding CHASM field types (e.g., `Field`, `Map`, `Pointer`) representing either data values or subcomponents. The CHASM engine manages:

- Serialization and lazy deserialization
- Dirty state tracking with the `valueState` enum
- Mutation capture and commit via `NodesMutation`
- Versioned state transitions for replication safety
- Pointer resolution between components and data fields

**Key Types in CHASM:**

| Type         | Code Location                 | Role                                                            |
|--------------|------------------------------|-----------------------------------------------------------------|
| `Node`       | [chasm/tree.go:89-141]()     | In-memory representation of persistent node in component tree   |
| `nodeBase`   | [chasm/tree.go:143-180]()    | Shared dependencies, mutation tracking, and metrics             |
| `NodeBackend`| [chasm/tree.go:1176-1193]()  | Interface adapter to `MutableState` persistence and versions    |
| `Engine`     | [chasm/engine.go:16-59]()    | Executor interface driving lifecycle transitions                 |
| `Registry`   | [chasm/tree.go:145]()        | Component type registry for deserialization and instantiation   |

**Node Value Lifecycle State Diagram:**

```mermaid
stateDiagram-v2
    [*] --> valueStateNeedDeserialize: Load from persistence
    valueStateNeedDeserialize --> valueStateSynced: Prepare deserialized value
    valueStateSynced --> valueStateNeedSerialize: Mutate data field
    valueStateSynced --> valueStateNeedSyncStructure: Mutate component structure
    valueStateNeedSerialize --> valueStateSynced: Serialize node data
    valueStateNeedSyncStructure --> valueStateNeedSerialize: Sync subcomponents
```

Two constructors create CHASM trees:

- `NewTreeFromDB` rebuilds from a flat map of persisted `ChasmNode`s [chasm/tree.go:303-333]().
- `NewEmptyTree` creates a fresh root node [chasm/tree.go:359-369]().

For deeper architecture and usage, see [HSM and CHASM Component Systems](#8.2).

Sources: [chasm/tree.go:71-77](), [chasm/tree.go:89-141]()

---

## Nexus Operations

The Nexus framework provides an RPC mechanism for durable asynchronous operations initiated by workflows. Nexus operations encapsulate external calls or internal commands as persistent state machines implemented as CHASM components and HSMs (Hierarchical State Machines).

This framework handles complex lifecycle aspects like invocation, cancellation, retries, result callbacks, and timeout management with persistence guarantees and fault tolerance.

**Typical request -> completion flow:**

```mermaid
sequenceDiagram
    participant Worker
    participant Frontend as "WorkflowHandler"
    participant CmdHandler as "commandHandler"
    participant History as "ChasmEngine"
    participant TaskExec as "taskExecutor"
    participant Handler as "External Nexus Handler"

    Worker->>Frontend: "ScheduleNexusOperation command"
    Frontend->>CmdHandler: "HandleScheduleCommand"
    CmdHandler->>History: "UpdateComponent(Schedule operation)"
    History->>History: "Add Operation HSM node"
    History->>TaskExec: "executeInvocationTask"
    TaskExec->>Handler: "HTTP POST /operation"
    Handler-->>TaskExec: "Result (sync) or pending token"
```

**Nexus Task Types:**

| Task Type       | Trigger                                 | Code Location                        |
|-----------------|---------------------------------------|------------------------------------|
| InvocationTask  | Operation scheduled or rescheduled     | [components/nexusoperations/executors.go:166-166]() |
| CancelationTask | Cancel requested                       | [components/nexusoperations/executors.go:108-113]() |
| BackoffTask    | Retry after transient failure          | [components/nexusoperations/executors.go:84-89]()   |

For comprehensive details, see [Nexus Operations](#8.5).

Sources: [components/nexusoperations/workflow/commands.go:34-40](), [components/nexusoperations/executors.go:73-118]()

---

## Standalone Activities (SAA)

Standalone activities represent an evolution of the Temporal activity model built atop the CHASM framework. Unlike traditional workflow activities tightly coupled with `MutableState`, standalone activities have independent lifecycle management and leverage the CHASM state machine infrastructure.

This design supports advanced behaviors like pause, reset, timeouts, retries, and external dispatch via gRPC handlers, while maintaining semantic parity with workflow activities.

For detailed information, see [Standalone Activities](#8.6).

Sources: [chasm/lib/activity/library.go:5-140]()

---

## Cross-Datacenter Replication (NDC)

The NDC (New Data Consistency) replication subsystem ensures consistency of workflow history and state across multiple Temporal clusters/datacenters.

NDC uses two replication modes:

- **Event-based replication** applies individual history events from remote clusters incrementally.
- **State-based replication** replaces the state when conflicts or divergences occur (via `NodesMutation` snapshots).

The CHASM framework enables mutation tracking at component granularity, facilitating robust state-based replication by serializing and applying `NodesMutation` objects representing all user-state changes for a transaction.

Sources: [chasm/tree.go:154-160](), [tests/xdc/nexus_state_replication_test.go:109-117]()

For full operational model and conflict resolution mechanics, see [Cross-Datacenter Replication](#8.1).

---

## History Branch Management

Temporal manages workflow event histories as *branches* in a versioned fashion. Branches can be forked when workflows are reset or rolled back, enabling parallel histories and enabling consistency and auditability.

Key concepts:

- A **branch token** encapsulates the branch identifier and ancestry for correct event history reconstruction.
- `HistoryBranchUtil` provides utility to create, fork, query, and trim branches and branch tokens in persistent storage.

For in-depth coverage, see [History Branch Management](#8.3).

Sources: [service/history/workflow/history_branch_util.go and related files]()

---

## Namespace System

The namespace system defines Temporal’s multi-tenant isolation and replication domain boundaries.

- Namespaces are registered and updated through the Frontend.
- An in-memory `namespace.Registry` caches namespace metadata actively used by services [common/namespace/registry.go].
- Global namespaces replicate data across clusters with special cross-cluster NDC replication and failover logic.

Namespaces also provide a rich config scoping mechanism for feature gating and policy enforcement.

Sources: [components/nexusoperations/executors.go:167-170](), [components/nexusoperations/workflow/commands.go:41-42]()

For full details, see [Namespace System](#8.4).

---

## Cross-Feature Interaction Summary

The diagram below summarizes how core advanced features integrate around the central MutableState and CHASM tree within the History Service, alongside Nexus operations and Namespace systems.

```mermaid
flowchart LR
    subgraph CoreExecState["Core Execution State"]
        MS["MutableStateImpl"]
        ChasmTree2["chasm.Node tree"]
    end
    MS --> ChasmTree2

    ChasmEngine2["ChasmEngine"] -->|"manages"| ChasmTree2
    ChasmComps["CHASM Components"] -->|"stored in"| ChasmTree2

    NDC2["NDC Replication"] -->|"syncs"| MS
    NsReg["namespace.Registry"] -->|"consulted by"| ChasmEngine2
```

Sources: [chasm/tree.go:89-129](), [components/nexusoperations/executors.go:58-71]()

---

This page introduces the advanced Temporal platform capabilities at a high level and directs readers to dedicated child pages for each feature:

- For the detailed NDC architecture and failover model, see [Cross-Datacenter Replication](#8.1).
- For the full CHASM framework and component authoring guidelines, see [HSM and CHASM Component Systems](#8.2).
- For management of versioned history branches, see [History Branch Management](#8.3).
- For namespace registration, caching, and replication policies, see [Namespace System](#8.4).
- For the Nexus task and state machine framework, see [Nexus Operations](#8.5).
- For the standalone activity lifecycle and dispatch, see [Standalone Activities](#8.6).

Together, these advanced features enable Temporal’s durable, scalable, and extensible orchestration platform for complex distributed workflows.

---

# End of Advanced Features (#8)

---

# Page: Cross-Datacenter Replication

# Cross-Datacenter Replication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/replication/v1/message.pb.go](api/replication/v1/message.pb.go)
- [common/namespace/nsreplication/metrics.go](common/namespace/nsreplication/metrics.go)
- [common/namespace/nsreplication/metrics_test.go](common/namespace/nsreplication/metrics_test.go)
- [common/namespace/nsreplication/replication_task_executor.go](common/namespace/nsreplication/replication_task_executor.go)
- [common/namespace/nsreplication/replication_task_executor_test.go](common/namespace/nsreplication/replication_task_executor_test.go)
- [common/namespace/nsreplication/transmission_task_handler.go](common/namespace/nsreplication/transmission_task_handler.go)
- [common/namespace/nsreplication/transmission_task_handler_test.go](common/namespace/nsreplication/transmission_task_handler_test.go)
- [common/persistence/namespace_replication_queue.go](common/persistence/namespace_replication_queue.go)
- [common/persistence/namespace_replication_queue_test.go](common/persistence/namespace_replication_queue_test.go)
- [common/wideevents/replication_events.go](common/wideevents/replication_events.go)
- [common/wideevents/replication_events_test.go](common/wideevents/replication_events_test.go)
- [proto/internal/temporal/server/api/replication/v1/message.proto](proto/internal/temporal/server/api/replication/v1/message.proto)
- [service/history/ndc/history_replicator.go](service/history/ndc/history_replicator.go)
- [service/history/ndc/workflow_state_replicator.go](service/history/ndc/workflow_state_replicator.go)
- [service/history/ndc/workflow_state_replicator_test.go](service/history/ndc/workflow_state_replicator_test.go)
- [service/history/replication/ack_manager.go](service/history/replication/ack_manager.go)
- [service/history/replication/ack_manager_test.go](service/history/replication/ack_manager_test.go)
- [service/history/replication/dlq_handler.go](service/history/replication/dlq_handler.go)
- [service/history/replication/dlq_handler_test.go](service/history/replication/dlq_handler_test.go)
- [service/history/replication/executable_delete_execution_task.go](service/history/replication/executable_delete_execution_task.go)
- [service/history/replication/executable_delete_execution_task_test.go](service/history/replication/executable_delete_execution_task_test.go)
- [service/history/replication/executable_verify_versioned_transition_task.go](service/history/replication/executable_verify_versioned_transition_task.go)
- [service/history/replication/executable_verify_versioned_transition_task_test.go](service/history/replication/executable_verify_versioned_transition_task_test.go)
- [service/history/replication/raw_task_converter.go](service/history/replication/raw_task_converter.go)
- [service/history/replication/raw_task_converter_test.go](service/history/replication/raw_task_converter_test.go)
- [service/history/replication/replication_events.go](service/history/replication/replication_events.go)
- [service/history/replication/sync_state_retriever.go](service/history/replication/sync_state_retriever.go)
- [service/history/replication/sync_state_retriever_mock.go](service/history/replication/sync_state_retriever_mock.go)
- [service/history/replication/sync_state_retriever_test.go](service/history/replication/sync_state_retriever_test.go)
- [service/history/replication/task_executor.go](service/history/replication/task_executor.go)
- [service/history/replication/task_executor_test.go](service/history/replication/task_executor_test.go)
- [service/history/replication/task_processor.go](service/history/replication/task_processor.go)
- [service/history/replication/task_processor_manager.go](service/history/replication/task_processor_manager.go)
- [service/history/replication/task_processor_manager_test.go](service/history/replication/task_processor_manager_test.go)
- [service/history/replication/task_processor_test.go](service/history/replication/task_processor_test.go)
- [service/history/tasks/sync_versioned_transition_task.go](service/history/tasks/sync_versioned_transition_task.go)
- [service/worker/replicator/metrics.go](service/worker/replicator/metrics.go)
- [service/worker/replicator/metrics_test.go](service/worker/replicator/metrics_test.go)
- [service/worker/replicator/replication_message_processor.go](service/worker/replicator/replication_message_processor.go)
- [service/worker/replicator/replication_message_processor_test.go](service/worker/replicator/replication_message_processor_test.go)

</details>



Cross-Datacenter Replication (XDC) in Temporal enables workflow execution data to be replicated and synchronized across multiple geographically distributed clusters. This capability ensures high availability, disaster recovery, and geographic redundancy for Temporal workflows. The current architecture is based on the **New Cross-Datacenter (NDC)** model, which improves upon legacy replication by supporting forked history branches, state-based snapshot replication, and conflict resolution.

This page documents the core concepts, architecture, data flows, key components, and failover mechanisms underpinning Temporal's XDC implementation.

---

## Overview

Cross-datacenter replication maintains durability and availability by replicating workflow state between active and standby clusters for global namespaces. Temporal uses a **dual replication approach**:

- **Event-based replication:** Streaming and applying individual history event batches to standby clusters.
- **State-based replication:** Transmitting full mutable workflow state snapshots, especially for completed workflows or workflows using the CHASM HSM framework.

These methods are combined with conflict detection and resolution logic, which uses workflow resets and event reapplication to reconcile diverging history branches.

---

## Architecture

Temporal clusters communicate via gRPC streaming interfaces to replicate workflow states and history events.

### Key Concepts:

- **HistoryReplicator:** Processes batches of history events replicated from remote clusters.
- **WorkflowStateReplicator:** Applies full mutable state snapshots (state-based replication).
- **WorkflowResetter:** Resolves conflicting histories by resetting workflows to a known consistent state.
- **EventsReapplier:** Reapplies important events from discarded branches during reset to preserve user intent.
- **TransactionManager:** Orchestrates transactional workflow state updates during replication.
- **Replication Streams:** Dedicated gRPC bidirectional streams for low-latency task replication.

### XDC System Components and Interactions

```mermaid
graph TB
  subgraph ClusterA["Cluster A (Active for Namespace X)"]
    FWHA["service/frontend.WorkflowHandler"]
    HRA["service/history/ndc.HistoryReplicator"]
    PSA[("common/persistence.ExecutionManager")]
    RS["service/history/replication.StreamSender"]
  end

  subgraph ClusterB["Cluster B (Standby for Namespace X)"]
    FWHB["service/frontend.WorkflowHandler"]
    HRB["service/history/ndc.HistoryReplicator"]
    PSB[("common/persistence.ExecutionManager")]
    RR["service/history/replication.StreamReceiver"]
  end

  SDK["SDK Client"]

  SDK-->"Call RPC"-->FWHB
  FWHB-->"XDC Request Forwarding (if standby)"-->FWHA
  FWHA-->"Invoke Start/SignalWorkflow RPC"-->HRA
  HRA-->"Persist history events"-->PSA

  RS-->"StreamWorkflowReplicationMessages"-->RR
  RR-->"ApplyEvents / SyncWorkflowState RPC"-->HRB
  HRB-->"Persist replicated mutable state"-->PSB
```

This diagram maps Temporal's natural system components to specific code entities handling cross-datacenter replication requests and data flow.

Sources: [service/history/ndc/history_replicator.go:99-113](), [service/history/ndc/workflow_state_replicator.go:66-79](), [tests/xdc/base.go:163-177](), [tests/xdc/failover_test.go:146-172]()

---

## Replication Components

### HistoryReplicator

- **Role:** Applies batches of history events received over replication streams.
- **Responsibilities:**
  - Validates and sequences events according to version and event IDs.
  - Maintains `VersionHistory` to support forked event branches.
  - Detects missing history or version conflicts, triggering resend requests.
  - Uses `MutableStateMapper` to coordinate buffering, branching, and conflict resolution.

**Key functions:**

- `ApplyEvents(ctx, request *ReplicateEventsV2Request) error`  
  Applies incoming event batches by reconstructing the mutable state or rejecting out-of-order duplicates.  
  [service/history/ndc/history_replicator.go:193-208]()

- `ReplicateHistoryEvents(...)`  
  Handles batched replication logic, updating version histories and persistently storing events.  
  [service/history/ndc/history_replicator.go:88-95]()

- `BackfillHistoryEvents(ctx, request *BackfillHistoryEventsRequest) error`  
  Supports backfilling missing history for standby workflows.  
  [service/history/ndc/history_replicator.go:210-231]()

### WorkflowStateReplicator

- **Role:** Supports replication of full workflow mutable state snapshots (state-based replication), used for completed workflows or CHASM-based workflows.
- **Core Behavior:**
  - Validates that the workflow is in a completed state before applying the snapshot.
  - Obtains or creates the workflow execution context with high lock priority.
  - Applies the replicated mutable state into persistence.
  - Supports versioned transition replication for CHASM components.

**Key functions:**

- `SyncWorkflowState(ctx, request *ReplicateWorkflowStateRequest) error`  
  Applies a workflow state snapshot to local persistence if the workflow is completed, acquiring locks and checking state existences.  
  [service/history/ndc/workflow_state_replicator.go:116-158]()

- `ReplicateVersionedTransition(ctx, archetypeID, versionedTransition, sourceClusterName) error`  
  Applies versioned transitions from CHASM update events.  
  [service/history/ndc/workflow_state_replicator.go:60-67]()

### TransactionManager

- **Role:** Orchestrates transactions updating workflow execution data during replication.
- **Capabilities:**
  - Supports special transaction modes such as:
    - Creating zombie workflows on standby cluster.
    - Suppressing active executions in failover scenarios.
  - Works closely with `HistoryReplicator` and `WorkflowStateReplicator` components.

Sources: [service/history/ndc/history_replicator.go:131-143](), [service/history/ndc/workflow_state_replicator.go:102-113]()

---

## Conflict Resolution and Reset

When the standby cluster receives history events that conflict with its existing history (due to concurrent execution, failover, or network partitions), it invokes conflict resolution to maintain consistency.

### WorkflowResetter

- **Purpose:** Resolves conflicting workflow histories by resetting execution state to a common ancestor, then replaying the correct history branch.

- **Procedure:**
  1. Identify the common reset point (last common event ID and version).
  2. Rebuild mutable state from the reset base using a `StateRebuilder`.
  3. Terminate the current open execution if still running (zombie the current run).
  4. Fork the history branch and create a new run.
  5. Reapply key events (e.g., signals, updates) from the discarded branch to the new execution via `EventsReapplier`.
  6. Persist the newly reconciled workflow state atomically.

- **Key function:**  
  `ResetWorkflow(...)` handles workflow reset with branch management and transactional updates.  
  [service/history/ndc/workflow_resetter.go:107-201]()

### Conflict Resolution Flow

The following sequence illustrates conflict detection, resolution, and persistence during replication.

```mermaid
graph TD
  A[Receive Replication Events via HistoryReplicator.ApplyEvents()] --> B{Detect Conflict?}
  B -- Yes --> C[Find Last Common Event ID/Version]
  C --> D[StateRebuilder Rebuild MutableState from Base]
  D --> E[Fork History Branch for New Run]
  E --> F[EventsReapplier to Replay Signals and Updates]
  F --> G[TransactionManager Update with New Workflow State]
  G --> H[Conflict Resolved]
  B -- No --> I[Apply Events Normally]
```

Sources: [service/history/ndc/workflow_resetter.go:72-81](), [service/history/ndc/workflow_resetter.go:97-98](), [service/history/ndc/workflow_resetter.go:179-199]()

### EventsReapplier

- **Purpose:** During conflict resolution reset, it reapplies important user-generated workflow events (signals, updates) from the discarded history branch so user intent is preserved in the new execution.

- **Use:** Called from the resetter during mutable state rebuild to copy relevant events into the new run. Ensures correctness of replicated workflows post-reset.

Sources: [service/history/ndc/history_replicator.go:105-106](), [service/history/ndc/events_reapplier.go:37-52](), [service/history/ndc/workflow_state_replicator.go:87-87]()

---

## Failover and Request Forwarding

Temporal namespaces can be globally active in only one cluster. The replication system supports failover, switching the active cluster for a namespace.

### Failover Model

- Each namespace has a **failover version**, incremented upon failover.
- The cluster with the highest failover version for that namespace acts as **Active**.
- Other clusters act as **Standby**.
- Standby clusters replicate mutable state and history from the active cluster.
- The failover includes proper namespace replication states and graceful resource handover.

### Frontend XDC Request Forwarding

Frontend services in standby clusters forward externally received workflow requests (e.g., start workflow) to the active cluster's frontend to ensure correctness.

### Request Forwarding Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant StandbyFrontend as service/frontend.WorkflowHandler
    participant ActiveFrontend as service/frontend.WorkflowHandler (Active Cluster)
    participant ActiveHistory as service/history.Handler (Active Cluster)

    Client->>StandbyFrontend: StartWorkflowExecution RPC
    alt Namespace active in remote cluster
      StandbyFrontend->>ActiveFrontend: Forward RPC Request
      ActiveFrontend->>ActiveHistory: Process StartWorkflowExecution
      ActiveHistory-->>ActiveFrontend: Success
      ActiveFrontend-->>StandbyFrontend: Success
    end
    StandbyFrontend-->>Client: Success
```

Sources: [tests/xdc/failover_test.go:92-118](), [tests/xdc/failover_test.go:146-172](), [tests/xdc/base.go:163-177]()

---

## Data Flow Summary Table

| Component                  | Responsibility                                        | Relevant Code Locations                 |
|----------------------------|-----------------------------------------------------|--------------------------------------|
| HistoryReplicator           | Apply replicated event batches and maintain version histories | [service/history/ndc/history_replicator.go:78-97]()  |
| WorkflowStateReplicator     | Apply full mutable state snapshots (completed workflows) | [service/history/ndc/workflow_state_replicator.go:53-64]() |
| WorkflowResetter            | Resolve conflicting history via workflow reset and state rebuild | [service/history/ndc/workflow_resetter.go:51-70]() |
| EventsReapplier             | Re-apply essential events from discarded branches to new workflow runs | [service/history/ndc/events_reapplier.go:37-52]()    |
| TransactionManager          | Ensure atomic persistence of workflow state updates during replication | [service/history/ndc/transaction_manager.go]()    |
| Replication Streams (Sender & Receiver) | Stream replication tasks between clusters | [service/history/replication/task_processor_manager.go:60-98]() |

---

# Summary

Temporal's New Cross-Datacenter Replication architecture uses a hybrid event- and state-based approach to maintain workflow consistency across multiple clusters. It achieves eventual consistency with sophisticated conflict detection and resolution mechanisms including workflow reset and event reapplication. The system provides a robust failover model where namespaces can switch active clusters transparently. Frontend request forwarding and low-latency replication streams ensure a seamless user experience in geo-distributed deployments.

The core replication components (`HistoryReplicator`, `WorkflowStateReplicator`, `WorkflowResetter`) coordinate via explicit version histories and transactional persistence to handle edge cases such as incomplete deployments, failover, and conflicting workflow modifications. This design underpins Temporal's durable, scalable multi-cluster workflow execution platform.

---

**References**

- [service/history/ndc/history_replicator.go:42-144]()
- [service/history/ndc/workflow_state_replicator.go:50-115]()
- [service/history/ndc/workflow_resetter.go:50-210]()
- [service/history/ndc/events_reapplier.go:38-48]()
- [service/history/replication/task_processor_manager.go:35-97]()
- [tests/xdc/failover_test.go:40-172]()

---

# Page: HSM and CHASM Component Systems

# HSM and CHASM Component Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chasm/chasmtest/task_helpers.go](chasm/chasmtest/task_helpers.go)
- [chasm/chasmtest/task_helpers_test.go](chasm/chasmtest/task_helpers_test.go)
- [chasm/chasmtest/test_engine.go](chasm/chasmtest/test_engine.go)
- [chasm/chasmtest/test_engine_test.go](chasm/chasmtest/test_engine_test.go)
- [chasm/component.go](chasm/component.go)
- [chasm/component_mock.go](chasm/component_mock.go)
- [chasm/component_test.go](chasm/component_test.go)
- [chasm/context.go](chasm/context.go)
- [chasm/context_mock.go](chasm/context_mock.go)
- [chasm/engine.go](chasm/engine.go)
- [chasm/engine_mock.go](chasm/engine_mock.go)
- [chasm/errors.go](chasm/errors.go)
- [chasm/export_test.go](chasm/export_test.go)
- [chasm/field.go](chasm/field.go)
- [chasm/field_internal.go](chasm/field_internal.go)
- [chasm/field_test.go](chasm/field_test.go)
- [chasm/field_type.go](chasm/field_type.go)
- [chasm/fields_iterator.go](chasm/fields_iterator.go)
- [chasm/fields_iterator_test.go](chasm/fields_iterator_test.go)
- [chasm/interceptor_test.go](chasm/interceptor_test.go)
- [chasm/interceptors.go](chasm/interceptors.go)
- [chasm/lib/activity/library.go](chasm/lib/activity/library.go)
- [chasm/lib/scheduler/backfiller_lifecycle_test.go](chasm/lib/scheduler/backfiller_lifecycle_test.go)
- [chasm/lib/scheduler/handler.go](chasm/lib/scheduler/handler.go)
- [chasm/lib/scheduler/handler_test.go](chasm/lib/scheduler/handler_test.go)
- [chasm/lib/scheduler/invariant_test.go](chasm/lib/scheduler/invariant_test.go)
- [chasm/lib/scheduler/scheduler_idle_deadline_test.go](chasm/lib/scheduler/scheduler_idle_deadline_test.go)
- [chasm/lib/scheduler/scheduler_stuck_regression_test.go](chasm/lib/scheduler/scheduler_stuck_regression_test.go)
- [chasm/lib/tests/handler.go](chasm/lib/tests/handler.go)
- [chasm/lib/tests/library.go](chasm/lib/tests/library.go)
- [chasm/lib/tests/payload.go](chasm/lib/tests/payload.go)
- [chasm/lib/workflow/library.go](chasm/lib/workflow/library.go)
- [chasm/lib/workflow/workflow_test.go](chasm/lib/workflow/workflow_test.go)
- [chasm/library.go](chasm/library.go)
- [chasm/library_core.go](chasm/library_core.go)
- [chasm/library_mock.go](chasm/library_mock.go)
- [chasm/node_backend_mock.go](chasm/node_backend_mock.go)
- [chasm/ref.go](chasm/ref.go)
- [chasm/ref_test.go](chasm/ref_test.go)
- [chasm/registrable_component.go](chasm/registrable_component.go)
- [chasm/registrable_task.go](chasm/registrable_task.go)
- [chasm/registry.go](chasm/registry.go)
- [chasm/registry_test.go](chasm/registry_test.go)
- [chasm/scheduler.go](chasm/scheduler.go)
- [chasm/search_attribute.go](chasm/search_attribute.go)
- [chasm/search_attribute_test.go](chasm/search_attribute_test.go)
- [chasm/skip_persistence_test.go](chasm/skip_persistence_test.go)
- [chasm/task.go](chasm/task.go)
- [chasm/task_mock.go](chasm/task_mock.go)
- [chasm/test_component_test.go](chasm/test_component_test.go)
- [chasm/test_library_test.go](chasm/test_library_test.go)
- [chasm/tree.go](chasm/tree.go)
- [chasm/tree_test.go](chasm/tree_test.go)
- [chasm/visibility.go](chasm/visibility.go)
- [chasm/visibility_manager.go](chasm/visibility_manager.go)
- [chasm/visibility_manager_mock.go](chasm/visibility_manager_mock.go)
- [chasm/visibility_test.go](chasm/visibility_test.go)
- [chasm/visibility_value.go](chasm/visibility_value.go)
- [chasm/visibility_value_test.go](chasm/visibility_value_test.go)
- [chasm/workflow.go](chasm/workflow.go)
- [common/nexus/routes.go](common/nexus/routes.go)
- [common/nexus/routes_test.go](common/nexus/routes_test.go)
- [common/persistence/cassandra/execution_store.go](common/persistence/cassandra/execution_store.go)
- [common/persistence/cassandra/shard_store.go](common/persistence/cassandra/shard_store.go)
- [common/persistence/sql/shard.go](common/persistence/sql/shard.go)
- [common/persistence/visibility/chasm_visibility_manager.go](common/persistence/visibility/chasm_visibility_manager.go)
- [common/persistence/visibility/chasm_visibility_manager_test.go](common/persistence/visibility/chasm_visibility_manager_test.go)
- [common/routing/route.go](common/routing/route.go)
- [common/routing/route_test.go](common/routing/route_test.go)
- [common/searchattribute/sadefs/constants.go](common/searchattribute/sadefs/constants.go)
- [common/searchattribute/sadefs/constants_test.go](common/searchattribute/sadefs/constants_test.go)
- [proto/internal/buf.yaml](proto/internal/buf.yaml)
- [service/history/chasm_engine.go](service/history/chasm_engine.go)
- [service/history/chasm_engine_test.go](service/history/chasm_engine_test.go)
- [service/history/hsm/hsmtest/sm.go](service/history/hsm/hsmtest/sm.go)
- [service/history/hsm/sm.go](service/history/hsm/sm.go)
- [service/history/hsm/tree.go](service/history/hsm/tree.go)
- [service/history/hsm/tree_test.go](service/history/hsm/tree_test.go)
- [service/history/interfaces/chasm_tree.go](service/history/interfaces/chasm_tree.go)
- [service/history/interfaces/chasm_tree_mock.go](service/history/interfaces/chasm_tree_mock.go)
- [service/history/queues/executable_internal_test.go](service/history/queues/executable_internal_test.go)
- [service/history/visibility_queue_task_executor.go](service/history/visibility_queue_task_executor.go)
- [service/history/visibility_queue_task_executor_test.go](service/history/visibility_queue_task_executor_test.go)
- [service/history/workflow/noop_chasm_tree.go](service/history/workflow/noop_chasm_tree.go)
- [service/matching/backlog_age_tracker.go](service/matching/backlog_age_tracker.go)
- [tests/chasm_test.go](tests/chasm_test.go)
- [tools/tdbg/chasm_decoder.go](tools/tdbg/chasm_decoder.go)

</details>



**Purpose**: This document provides a detailed explanation of the Hierarchical State Machine (HSM) framework embedded in MutableState and the Component Hierarchical Abstraction State Machine (CHASM) tree system used in Temporal Server. It covers core CHASM node components, field types, the `ChasmEngine` implementation, references, and component libraries.

---

## Overview

Temporal Server uses HSM and CHASM frameworks for structured, versioned, and composable state management of workflow executions and related asynchronous entities.

- **HSM** is a versioned state machine framework embedded within `MutableState`. It is primarily used for managing state machines related to callbacks, Nexus operations, and other workflow-scoped entities that require versioning and task generation.
  
- **CHASM** builds on and extends the HSM framework by modeling execution state as a hierarchical tree of components. Each component is a node in this tree, potentially containing child components or data fields. CHASM enables complex lifecycle management, component-based composition, and supports standalone activities, schedulers, and Nexus operations.

Both frameworks provide:
- **Versioned transitions** tracked via `VersionedTransition` for concurrency control.
- **Task generation** for async processing (transfer tasks, timers, visibility tasks).
- **Mutation tracking and replication** support.
- Rich component composition using field types, pointers, maps.
- Lifecycle state models governing component behavior in transactions and SDK APIs.

**Sources**: [chasm/tree.go:83-141](), [service/history/chasm_engine.go:40-49](), [service/history/chasm_engine_test.go:45-148]().

---

## CHASM Framework: Node Components and Tree Structure

### Node: The Core In-Memory Unit

The `Node` type represents an in-memory deserialized CHASM tree node linked to a persisted `persistencespb.ChasmNode`. It encapsulates a component's data or collection and maintains links to parent and children nodes.

Key fields in `Node`:
- `parent *Node`, `children map[string]*Node`: links for parent and child nodes.
- `serializedNode *persistencespb.ChasmNode`: proto state backing this node.
- `value any`: deserialized component or data object.
- `valueState valueState`: enum tracking the node's dirtiness status.
- `encodedPath *string`: cached path encoded for the node within the tree.
- `terminated bool`: in-memory flag used for force-termination during a transaction (not persisted).

A node’s dirtiness is tracked via the `valueState` enum:

| State                  | Description                                              |
|------------------------|----------------------------------------------------------|
| `valueStateNeedDeserialize` | Not yet deserialized from proto.                        |
| `valueStateSynced`           | Fully deserialized and in sync with current persisted state. |
| `valueStateNeedSerialize`    | Data mutated, requires serialization before persist.   |
| `valueStateNeedSyncStructure`| Structure (children) mutated, needs syncing.          |

Transaction logic first syncs tree structure, then serializes node data, ensuring no intermediate inconsistent state.

```mermaid
graph TD
    ChasmEngine["service/history.ChasmEngine"] --> NodeRoot["chasm.Node [Root]"]
    NodeRoot -->|children| NodeChildA["chasm.Node [Child A]"]
    NodeRoot -->|children| NodeChildB["chasm.Node [Child B]"]

    subgraph "Node Internal State"
        NodeChildA -->|value: any| ValueAny["component/data value"]
        NodeChildA -->|serializedNode| SerializedNode["*persistencespb.ChasmNode"]
        NodeChildA -->|valueState| ValueState["valueState enum"]
    end

    ValueState --> valueStateSynced["Synced (clean)"]
    ValueState --> valueStateNeedSerialize["NeedSerialize (user mutated)"]
    ValueState --> valueStateNeedSyncStructure["NeedSyncStructure (structure mutated)"]

    ChasmEngine --> Registry["chasm.Registry (archetype & component registry)"]
```

**Diagram: CHASM Core Entities and Node Dirtiness**  
The `ChasmEngine` organizes `Node`s in a tree form, where each node tracks serialization state and references its children. Component types are registered in the `Registry` keyed by archetype IDs for dispatch.

**Sources**: [chasm/tree.go:83-141](), [chasm/tree.go:69-77](), [service/history/chasm_engine.go:40-49]().

---

## Field Types and Component Composition

CHASM components are composed using specialized field types enabling hierarchical, strongly typed state definitions.

| Field Type           | Description                                                  | Implementation Detail                                       |
|----------------------|--------------------------------------------------------------|-------------------------------------------------------------|
| **Component Field**  | Holds a nested component tree implementing lifecycle and state transitions. Used for child components with their own state. | `chasm.Field[*T]` where `T` implements `Component` interface [chasm/lib/nexusoperation/operation.go:94-101]() |
| **Data Field**       | Holds raw protobuf message data without lifecycle, ideal for blobs or simple data fields. | `chasm.Field[*proto.Message]`                               |
| **Map Field**        | Keyed collection of components or data nodes, enables dynamic child sets. | `chasm.Map[string, *ComponentType]` or `chasm.Map[int, *ComponentType]` [chasm/test_component_test.go:28-29]() |
| **Parent Pointer**   | Strongly typed reference back to a component’s parent, enabling upward traversal or state inheritance. | `chasm.ParentPtr[T]`                                         |

This system enables rich nesting of components within workflows, standalone activities, and nexus operations in a type-safe, versioned manner.

**Sources**: [chasm/lib/nexusoperation/operation.go:94-101](), [chasm/test_component_test.go:21-38]().

---

## ChasmEngine: Bridge from MutableState HSM to CHASM Components

The `ChasmEngine` implementation in `service/history` serves as the operational engine managing the lifecycle of CHASM executions. It integrates with shard context, workflow execution caching, persistence, and namespace resolution.

### Execution Lifecycle Flow

```mermaid
sequenceDiagram
    participant API as Frontend/History API
    participant Engine as service/history.ChasmEngine
    participant Shard as shard.Context
    participant DB as persistence.ExecutionManager

    API->>Engine: StartExecution(executionRef, startFn)
    Engine->>Shard: GetShardByID
    Engine->>DB: CreateWorkflowExecution(request)
    DB-->>Engine: execution created
    Engine-->>API: Return StartExecutionResult (ExecutionKey, Ref, Created=true)
```

`ChasmEngine.StartExecution` handles:
- Locking current execution keys to avoid conflicts.
- Invoking the `startFn` to create a root component and initialize the tree.
- Persisting the root node and any tasks to durable storage.
- Returning a serialized execution reference to the caller.

This engine also supports update operations, polling, notification, and deletion via consistent component references and archetype IDs.

**Sources**: [service/history/chasm_engine.go:176-191](), [service/history/chasm_engine_test.go:150-192]().

### Key Methods and Features

| Method                | Purpose                                                                                      |
|-----------------------|----------------------------------------------------------------------------------------------|
| `StartExecution`       | Starts a new execution with a root component factory function and returns a start result.     |
| `setContextMetadata`  | Extracts context metadata from root component for logging and metrics tagging.                |
| `NotifyExecution`      | Signals waiting pollers about execution progress or state changes.                            |
| `lockCurrentExecution` | Handles concurrency and conflict detection for current execution keys.                        |
| `convertError`         | Converts internal errors to appropriate service errors based on ref and request ID.          |

The `ChasmEngine` coordinates lifecycle with shard locking, the MutableState cache, and persistence backends.

**Sources**: [service/history/chasm_engine.go:40-147](), [service/history/chasm_engine_test.go:128-138]().

---

## Component Libraries

CHASM libraries provide reusable component patterns implementing lifecycle, visibility, and state management.

### Nexus Operation Component System

The Nexus operation library manages cross-namespace and potentially cross-cluster operation lifecycles under CHASM [chasm/lib/nexusoperation/operation.go:30-102]().

- **Operation Component**: Implements a root Nexus operation tracked via an `OperationState` and sub-components such as cancellation requests [chasm/lib/nexusoperation/operation.go:86-102]().

- **OperationStore Interface**: Parent components like workflows implement this interface to handle operation lifecycle callbacks such as `OnNexusOperationStarted` [chasm/lib/nexusoperation/operation.go:70-83]().

- **Visibility Support**: Provides search attributes (e.g., `Endpoint`, `Service`, `Operation`) derived from operation state for indexing and querying [chasm/lib/nexusoperation/operation.go:31-35]().

- **State Transitions**: Transitions such as `TransitionScheduled`, `TransitionStarted`, and `TransitionSucceeded` implement state machine logic for operations [chasm/lib/nexusoperation/operation_statemachine.go:43-130]().

### Callback System (HSM-based)

Built on the HSM framework embedded in MutableState, the Callback system tracks external workflow callbacks:

- **State Machines**: Define states like `Scheduled`, `BackingOff`, `Succeeded`, and `Failed` for callbacks [components/callbacks/statemachine.go:30-60]().

- **Executor**: Invokes HTTP or Nexus callbacks asynchronously, applying retries and backoff [components/callbacks/executors.go:24-130]().

- **Retries**: Support transient failure retry with exponential backoff, integrating with timer tasks [components/callbacks/executors.go:195-211]().

---

## Testing Framework and Samples

The CHASM system includes test components and an in-memory test engine to exercise the core engine behavior and policies.

### TestComponent Sample

- Implements multiple nested sub-component fields, maps, and pointer fields.
- Supports lifecycle methods (Pause, Unpause, Complete, Fail).
- Provides sample search attributes and memo data for visibility indexing [chasm/test_component_test.go:21-38]().
  
### In-Memory Test Engine

- Implements a light-weight CHASM engine for unit testing component lifecycle and task generation.
- Supports `BusinessIDReusePolicy`, and `ConflictPolicy`.
- Tracks all execution states in-memory without persistence, mimicking production engine semantics [chasm/chasmtest/test_engine.go:39-134]().

### Functional Tests

- Verify `PayloadStore` component behavior.
- Test business ID reuse and conflict policies.
- Validate pure task dispatch and execution [tests/chasm_test.go:42-155]().

---

## Summary Diagram: From Natural Language System to Code Entities

```mermaid
graph LR
    subgraph Workflow Engine System
    FrontendAPI["Frontend/History API"]
    HistoryEngine["service/history.Engine"]
    ChasmEngine["service/history.ChasmEngine"]
    MutableState["workflow.MutableState"]
    ShardContext["shard.Context"]
    ExecutionMgr["persistence.ExecutionManager"]
    end

    FrontendAPI -->|calls| HistoryEngine
    HistoryEngine -->|updates| MutableState
    MutableState -->|embedded HSM| HSMFramework["HSM State Machines"]
    HistoryEngine --> ChasmEngine
    ChasmEngine --> ShardContext
    ChasmEngine --> ExecutionMgr
    ChasmEngine -->|manages| ChasmNodeTree["chasm.Node Tree"]
    ChasmNodeTree --> Node["chasm.Node (Component/Field)"]

    subgraph CHASM Framework
    Node --> FieldType["Field, Map, ParentPtr"]
    Node --> LifecycleState
    Node --> VersionedTransition
    Registry["chasm.Registry"] -.-> ChasmEngine
    end
```

**Figure**: The CHASM engine mediates between Temporal’s MutableState, shard persistence, and versioned, hierarchical component state modeled via `chasm.Node`. The embedded HSM framework handles state machines in MutableState, while CHASM models complex component trees.

---

# Conclusion

The HSM and CHASM frameworks form a powerful, composable, and versioned state management stack within Temporal Server. HSM provides granular state machine support embedded in MutableState, while CHASM builds a rich hierarchical component tree with typed fields, lifecycle states, and versioned transitions. The `ChasmEngine` integrates these into shard-level workflow execution management, providing lifecycle operations, locking, and persistence. Component libraries based on CHASM implement nexus operations, callbacks, schedulers, and standalone activities.

---

# References to Source Files

- CHASM framework core: [chasm/tree.go:83-141](), [chasm/tree.go:69-77]()
- CHASM component fields and test samples: [chasm/test_component_test.go:21-38]()
- CHASM engine implementation: [service/history/chasm_engine.go:40-147](), [service/history/chasm_engine_test.go:45-148]()
- HSM callbacks: [components/callbacks/statemachine.go:30-60](), [components/callbacks/executors.go:24-130]()
- Nexus operation library: [chasm/lib/nexusoperation/operation.go:30-102](), [chasm/lib/nexusoperation/operation_statemachine.go:30-150]()
- CHASM testing: [chasm/chasmtest/test_engine.go:39-134](), [tests/chasm_test.go:42-155]()

---

# Page: History Branch Management

# History Branch Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/history/api/getworkflowexecutionhistory/api.go](service/history/api/getworkflowexecutionhistory/api.go)
- [service/history/api/getworkflowexecutionhistoryreverse/api.go](service/history/api/getworkflowexecutionhistoryreverse/api.go)
- [service/history/api/namespace.go](service/history/api/namespace.go)
- [service/history/api/refreshworkflow/api.go](service/history/api/refreshworkflow/api.go)
- [service/history/api/replication/generate_task.go](service/history/api/replication/generate_task.go)
- [service/history/api/token.go](service/history/api/token.go)
- [service/history/api/token_test.go](service/history/api/token_test.go)
- [service/history/api/updateworkflowoptions/api.go](service/history/api/updateworkflowoptions/api.go)
- [service/history/api/updateworkflowoptions/api_test.go](service/history/api/updateworkflowoptions/api_test.go)
- [service/history/history_engine_test.go](service/history/history_engine_test.go)
- [service/history/historybuilder/event_factory.go](service/history/historybuilder/event_factory.go)
- [service/history/historybuilder/event_store.go](service/history/historybuilder/event_store.go)
- [service/history/historybuilder/history_builder.go](service/history/historybuilder/history_builder.go)
- [service/history/historybuilder/history_builder_categorization_test.go](service/history/historybuilder/history_builder_categorization_test.go)
- [service/history/historybuilder/history_builder_test.go](service/history/historybuilder/history_builder_test.go)
- [service/history/ndc/conflict_resolver.go](service/history/ndc/conflict_resolver.go)
- [service/history/ndc/conflict_resolver_test.go](service/history/ndc/conflict_resolver_test.go)
- [service/history/ndc/events_reapplier.go](service/history/ndc/events_reapplier.go)
- [service/history/ndc/events_reapplier_test.go](service/history/ndc/events_reapplier_test.go)
- [service/history/ndc/history_importer.go](service/history/ndc/history_importer.go)
- [service/history/ndc/state_rebuilder.go](service/history/ndc/state_rebuilder.go)
- [service/history/ndc/state_rebuilder_mock.go](service/history/ndc/state_rebuilder_mock.go)
- [service/history/ndc/state_rebuilder_test.go](service/history/ndc/state_rebuilder_test.go)
- [service/history/ndc/workflow_resetter.go](service/history/ndc/workflow_resetter.go)
- [service/history/ndc/workflow_resetter_test.go](service/history/ndc/workflow_resetter_test.go)
- [service/history/workflow_rebuilder.go](service/history/workflow_rebuilder.go)
- [service/history/workflow_rebuilder_test.go](service/history/workflow_rebuilder_test.go)
- [tests/admin_test.go](tests/admin_test.go)

</details>



This page explains how Temporal manages workflow execution history through versioned, forkable history branches. It details the storage model of history events, the structure and usage of branch tokens via `HistoryBranchUtil`, the forking of branches during workflow reset, and mechanisms for history trimming and rebuilding mutable state.

---

## Storage Model of History

Temporal stores workflow history in a two-level structure composed of event nodes and history trees, spread across two persistence tables:

| Table | Primary Key | Description |
|-------|-------------|-------------|
| `history_node` | `(tree_id, branch_id, node_id, txn_id)` | Stores serialized batches of history events. Each row represents a node in the branch holding events starting at `node_id`. |
| `history_tree` | `(tree_id, branch_id)` | Stores metadata of a history branch including ancestry information (parent branches and event ID ranges). |

- A **History Tree (`TreeId`)** groups all history branches of a single workflow execution lineage spanning the initial run and all resets.
- A **History Branch (`BranchId`)** represents a versioned chain of events and maintains an ordered list of ancestor `HistoryBranchRange`s, forming a DAG.
- Each **Ancestor Range** specifies a contiguous block of event nodes inherited from an ancestor branch.

### Branch Data Structures

- **HistoryBranch (`persistencespb.HistoryBranch`)**

| Field | Type | Purpose |
|---|---|---|
| `TreeId` | string (UUID) | Identifier for the shared history tree |
| `BranchId` | string (UUID) | Unique identifier for this branch |
| `Ancestors` | `[HistoryBranchRange]` | List of ancestor ranges (branch references with event ID ranges) |

- **HistoryBranchRange (`persistencespb.HistoryBranchRange`)**

| Field | Type | Description |
|---|---|---|
| `BranchId` | string | Branch holding the events in this range |
| `BeginNodeId` | int64 | Inclusive start node ID |
| `EndNodeId` | int64 | Exclusive end node ID (0 indicates open-ended branch range) |

Events are stored within nodes identified by `NodeId` (matching first event ID in batch), ordered inside nodes by `TxnId`.

_Sources: common/persistence/cassandra/history_store.go:16-43, common/persistence/sql/history_store.go:17-50, common/persistence/history_manager.go:79-83_

---

## Branch Tokens and `HistoryBranchUtil`

Branches are referenced by opaque binary **branch tokens** (`[]byte`) which embed the serialized `HistoryBranch` protobuf message describing the tree, branch, and ancestors.

### Role of `HistoryBranchUtil`

- Parsing branch tokens into `HistoryBranch` proto.
- Updating branch tokens when metadata changes.
- Creating new branch tokens on branch forks.

The interface (sketch):

```go
type HistoryBranchUtil interface {
    ParseHistoryBranchInfo(branchToken []byte) (*persistencespb.HistoryBranch, error)
    UpdateHistoryBranchInfo(branchToken []byte, newBranchInfo *persistencespb.HistoryBranch, newRunID string) ([]byte, error)
    NewHistoryBranch(...) ([]byte, error)
}
```

`ExecutionManager` implementations provide access through `GetHistoryBranchUtil()`, with specific backend serialization (Cassandra or SQL).

### Usage in MutableState

- `VersionHistories` within `WorkflowExecutionInfo` store a list of `VersionHistory` entries, each carrying a `BranchToken`.
- The active branch token is typically extracted via `versionhistory.GetCurrentVersionHistory()` and exposed by `MutableState.GetCurrentBranchToken()`.

_Sources: common/persistence/history_manager.go:48-51, common/persistence/cassandra/history_store.go:48-60, service/history/api/getworkflowexecutionhistory/api.go:141-142, common/persistence/history_branch_util.go:33-43_

---

## Branch Operations Flow and Data Flow

```mermaid
graph TD
  subgraph "Logic Layer"
    MS["MutableStateImpl"]
    HC["history.Handler"]
    API["GetRawHistory API"]
  end

  subgraph "Persistence Manager Layer"
    EM["executionManagerImpl (ExecutionManager)"]
    HBU["HistoryBranchUtil"]
  end

  subgraph "Data Access Layer"
    ES["HistoryStore (SQL / Cassandra)"]
  end

  subgraph "Storage Layer"
    HN["history_node table (events batches)"]
    HT["history_tree table (branch metadata)"]
  end

  MS -->|GetCurrentBranchToken()| EM
  HC -->|ReadHistoryBranch()| EM
  API -->|ReadFullPageRawEvents()| EM

  EM -->|ParseHistoryBranchInfo()| HBU
  EM -->|ForkHistoryBranch()| ES
  EM -->|DeleteHistoryBranch()| ES
  EM -->|AppendHistoryNodes()| ES

  ES -->|InsertIntoHistoryNode()| HN
  ES -->|InsertIntoHistoryTree()| HT
```

This diagram illustrates how interactions from higher-level components such as `MutableStateImpl` or history APIs traverse through `ExecutionManager` and utilize `HistoryBranchUtil` to work with branch tokens. The persistence store implementations ultimately perform CRUD operations on the history tables.

_Sources: common/persistence/history_manager.go:37-210, common/persistence/sql/history_store.go:24-109, service/history/api/get_history_util.go:61-71_

---

## Forking a History Branch on Workflow Reset

When a workflow reset occurs, Temporal forks a new history branch from an existing branch at a specific event ID (the reset point). This new branch will carry on subsequent events, isolating the reset execution history.

### Forking Algorithm

```mermaid
flowchart TD
  A["Parse input ForkBranchToken using ParseHistoryBranchInfo"]
  B{"Ancestor's BeginNodeId >= ForkNodeId?"}
  C["Truncate ancestor's EndNodeId to ForkNodeId"]
  D["Add current branch as a new ancestor range with EndNodeId = ForkNodeId"]
  E["Generate new BranchId (UUID) but keep original TreeId"]
  F["Create new opaque branch token via UpdateHistoryBranchInfo"]
  G["Send InternalForkHistoryBranchRequest to persistence store"]

  A --> B
  B -- Yes --> C
  B -- No --> D
  C --> E
  D --> E
  E --> F
  F --> G
```

- The fork point modifies the ancestor chain by truncating or extending ancestor ranges to reflect shared history up to `ForkNodeId`.
- A new unique branch ID is generated for the forked branch.
- The new branch token encapsulates this updated ancestry and branch ID.
- Subsequent events for the new run write into this new branch's nodes.

_Sources: common/persistence/history_manager.go:37-127, common/persistence/history_manager_util.go:117-124_

---

## Appending and Reading History

- **Appending history nodes:** Serialized event batches are appended as nodes into the `history_node` table using `AppendHistoryNodes`. If the branch is new, metadata is inserted into the `history_tree` table atomically.
- **Reading history:** `ReadHistoryBranch` fetches event nodes from `history_node` table for a given branch and event ID range. The `ReadFullPageEvents` utility allows for pagination across multiple nodes and batches.

_Sources: common/persistence/cassandra/history_store.go:64-108, common/persistence/sql/history_store.go:24-246, service/history/api/get_history_util.go:31-71, common/persistence/history_manager_util.go:19-38_

---

## Deleting History Branches

Deleting a history branch involves removing the targeted branch and any ancestors that are no longer referenced by other branches.

**Algorithm:**

1. Retrieve all branches in the same history tree via `GetHistoryTreeContainingBranch`.
2. Build a `usedBranches` map that records ancestor branch IDs and the maximum event ID they are referenced by (for all branches except target).
3. Walk through the target branch's ancestor list bottom-up, stopping when a range is still referenced by others (i.e., used).
4. Issue internal delete requests via persistence layer to remove the unreferenced branches and their nodes.

This process prevents orphaned branches and ensures only unreachable branches get deleted.

_Sources: common/persistence/history_manager.go:130-210_

---

## History Scavenger and Trimming

Temporal runs a background **History Scavenger** process that scans all history tree branches to remove stale/unreachable branches to reclaim space.

### History Scavenger

- Uses `GetAllHistoryTreeBranches` to list history branches.
- Checks workflow existence via `DescribeMutableState` API calls.
- Deletes history branches corresponding to workflows that no longer exist or are older than configured retention thresholds (`historyDataMinAge`).
- Its filtering ensures no live data is deleted prematurely.

### History Trimming

- `TrimHistoryBranch` is a cheaper operation focused on cleaning orphaned or obsolete node metadata from branches.
- The trimming process iterates and removes orphaned history nodes that are outside the active branch ranges.

_Sources: service/worker/scanner/history/scavenger.go:41-116, service/worker/scanner/history/scavenger.go:142, service/worker/scanner/history/scavenger.go:210-217, common/persistence/history_manager.go:23-24, common/persistence/history_manager.go:212-250_

---

## State Rebuilding from History Branches

When resetting or rebuilding mutable state for a workflow, Temporal uses a `StateRebuilder` to construct an in-memory mutable state from a specified history branch and event range.

- The rebuild loads events from the storage layer (`history_node`) starting from the initial event, through ancestor ranges if any.
- It applies the events sequentially to build a consistent `MutableState` snapshot.
- After the rebuild, tasks are refreshed and mutable state can be sealed or transactionally closed.
- This fresh mutable state allows Temporal to reset workflows and start new runs with correct state.

_Sources: service/history/ndc/state_rebuilder.go:103-150, service/history/ndc/workflow_resetter.go:1-180_

---

## Summary of Key Types and Functions

| Symbol | Location | Role |
|---|---|---|
| `persistencespb.HistoryBranch` | protobuf | Describes a history branch: tree, branch ID, ancestors |
| `HistoryBranchUtil` | `common/persistence` | Used to parse, update, create history branch tokens (`[]byte`) |
| `ExecutionManager.ForkHistoryBranch()` | `common/persistence` | Fork existing branch after a given node to create a new branch (for resets) |
| `ExecutionManager.DeleteHistoryBranch()` | `common/persistence` | Delete branch and any unreferenced ancestors in the tree |
| `AppendHistoryNodes` | `common/persistence/sql/history_store.go` | Append serialized history events as nodes to commit batch |
| `ReadHistoryBranch` | `common/persistence/sql/history_store.go` | Read event nodes for a branch for replay or queries |
| `StateRebuilder` | `service/history/ndc/state_rebuilder.go` | Rebuild mutable state by replaying history events from branches |
| `WorkflowResetter` | `service/history/ndc/workflow_resetter.go` | Handles workflow reset including branch forking and state rebuilding |
| `History Scavenger` | `service/worker/scanner/history` | Background process cleaning unreachable history branches |

---

## Code-Entity Mapping Diagrams

### Natural Language to Code for Branch Token Management and Forking

```mermaid
graph TD
  NL["Branch Token Management (opaque tokens)"] --> HBUtil["HistoryBranchUtil\n(common/persistence/history_branch_util.go)"]

  NL --> EM["ExecutionManager\n(common/persistence/history_manager.go)"]
  EM -->|Uses| HBUtil
  EM -->|Forks branch| ES["HistoryStore (SQL/Cassandra)"]

  ES --> HN["history_node table"]
  ES --> HT["history_tree table"]

  HL["History Layer: MutableStateImpl\n(service/history/workflow/mutable_state.go)"] -->|GetCurrentBranchToken()| EM
  HL -->|UpdateBranchToken| EM

  API["History API\n(service/history/api/getworkflowexecutionhistory/api.go)"] -->|ReadHistoryBranch()| EM
```

### Forking Branch Workflow Reset Path to Code Components

```mermaid
flowchart LR
  User["User/Client Reset API"] --> HC["History Service Handler\n(service/history/ndc/workflow_resetter.go:108-180)"]
  HC --> FR["WorkflowResetter.ResetWorkflow()"]

  FR --> SB["StateRebuilder.Rebuild()\n(service/history/ndc/state_rebuilder.go:103-150)"]
  FR --> FP["ExecutionManager.ForkHistoryBranch()\n(common/persistence/history_manager.go:37-127)"]
  FP --> ES["HistoryStore (SQL/Cassandra/SQL)\n(common/persistence/sql/history_store.go etc)"]

  SB --> MS["MutableStateImpl (rebuilt)"]
  MS --> EM["ExecutionManager"]
  EM --> ES
```

---

# References

- `common/persistence/history_manager.go` (lines 1-210)
- `common/persistence/sql/history_store.go` (lines 24-246)
- `common/persistence/cassandra/history_store.go` (lines 16-108)
- `common/persistence/history_branch_util.go` (lines 33-43)
- `service/history/api/getworkflowexecutionhistory/api.go` (lines 120-178)
- `service/history/ndc/workflow_resetter.go` (lines 1-180)
- `service/history/ndc/state_rebuilder.go` (lines 1-150)
- `service/worker/scanner/history/scavenger.go` (lines 41-116, 142, 210-217)
- `service/history/api/get_history_util.go` (lines 31-71)

_Sources: pages and files cited throughout the document_

---

# Page: Namespace System

# Namespace System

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
- [cmd/tools/elasticsearch/main.go](cmd/tools/elasticsearch/main.go)
- [common/cluster/metadata.go](common/cluster/metadata.go)
- [common/cluster/metadata_mock.go](common/cluster/metadata_mock.go)
- [common/cluster/metadata_test.go](common/cluster/metadata_test.go)
- [common/metrics/runtime.go](common/metrics/runtime.go)
- [common/namespace/mutate.go](common/namespace/mutate.go)
- [common/namespace/namespace.go](common/namespace/namespace.go)
- [common/namespace/namespace_test.go](common/namespace/namespace_test.go)
- [common/namespace/nsregistry/registry.go](common/namespace/nsregistry/registry.go)
- [common/namespace/nsregistry/registry_mock.go](common/namespace/nsregistry/registry_mock.go)
- [common/namespace/nsregistry/registry_test.go](common/namespace/nsregistry/registry_test.go)
- [common/namespace/nsregistry/registry_watch_test.go](common/namespace/nsregistry/registry_watch_test.go)
- [common/namespace/registry.go](common/namespace/registry.go)
- [common/namespace/registry_mock.go](common/namespace/registry_mock.go)
- [common/namespace/replication_resolver.go](common/namespace/replication_resolver.go)
- [common/namespace/replication_resolver_test.go](common/namespace/replication_resolver_test.go)
- [common/namespace/testconstructors.go](common/namespace/testconstructors.go)
- [common/rpc/interceptor/namespace_validator.go](common/rpc/interceptor/namespace_validator.go)
- [common/rpc/interceptor/namespace_validator_test.go](common/rpc/interceptor/namespace_validator_test.go)
- [common/sdk/factory.go](common/sdk/factory.go)
- [common/sdk/factory_mock.go](common/sdk/factory_mock.go)
- [common/testing/mocksdk/client_mock.go](common/testing/mocksdk/client_mock.go)
- [common/testing/mocksdk/generate.go](common/testing/mocksdk/generate.go)
- [common/testing/mocksdk/generate.sh](common/testing/mocksdk/generate.sh)
- [common/testing/mocksdk/worker_mock.go](common/testing/mocksdk/worker_mock.go)
- [common/testing/mocksdk/workflowrun_mock.go](common/testing/mocksdk/workflowrun_mock.go)
- [common/util/util.go](common/util/util.go)
- [common/util/util_test.go](common/util/util_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [service/frontend/namespace_handler.go](service/frontend/namespace_handler.go)
- [service/frontend/namespace_handler_test.go](service/frontend/namespace_handler_test.go)
- [service/frontend/task_reachability.go](service/frontend/task_reachability.go)
- [service/history/replication/eager_namespace_refresher.go](service/history/replication/eager_namespace_refresher.go)
- [service/history/replication/eager_namespace_refresher_test.go](service/history/replication/eager_namespace_refresher_test.go)
- [service/worker/common/interface.go](service/worker/common/interface.go)
- [service/worker/common/interface_mock.go](service/worker/common/interface_mock.go)
- [service/worker/pernamespaceworker.go](service/worker/pernamespaceworker.go)
- [service/worker/pernamespaceworker_test.go](service/worker/pernamespaceworker_test.go)
- [tests/mixedbrain/go.mod](tests/mixedbrain/go.mod)
- [tests/mixedbrain/go.sum](tests/mixedbrain/go.sum)
- [tools/elasticsearch/handler_test.go](tools/elasticsearch/handler_test.go)

</details>



## Purpose and Scope

This document covers the namespace system in Temporal, which provides multi-tenant isolation and organizes workflow executions, task queues, and other resources. Namespaces are the fundamental organizational unit in Temporal, serving as containers for all workflow-related resources and providing isolation between different tenants or applications.

The namespace system encompasses:
- **Namespace Lifecycle**: Registration, update, deprecation, and deletion operations handled via the `namespaceHandler` in the Frontend service [service/frontend/namespace_handler.go:40-51]().
- **Namespace Metadata**: Configuration including retention policies, archival settings, and custom search attributes [common/namespace/namespace.go:42-50]().
- **Search Attributes Management**: Per-namespace custom search attributes and aliases for workflow visibility [common/namespace/namespace.go:53-56]().
- **Namespace Registry**: Caching and distribution of namespace metadata across all server services at runtime using watch or polling mechanisms [common/namespace/registry.go:19-44]().
- **Replication Policies**: How global namespaces are synchronized across clusters using failover versions and replication tasks [common/namespace/namespace.go:58-73]().
- **Namespace Migration**: Workflows and activities for force-replication, catch-up, and handover between clusters [service/worker/migration/activities.go:115-133]().

Sources: [service/frontend/namespace_handler.go:40-51](), [common/namespace/namespace.go:42-50](), [common/namespace/namespace.go:53-56](), [common/namespace/registry.go:19-44](), [common/namespace/namespace.go:58-73](), [service/worker/migration/activities.go:115-133]()

## Namespace Data Model

### Core Namespace Structures

Namespaces are represented by the `Namespace` struct, which encapsulates persistence-level info and configuration. The `ReplicationResolver` is used to determine cluster activity and failover status.

```mermaid
classDiagram
    class Namespace {
        -info: *persistencespb.NamespaceInfo
        -config: *persistencespb.NamespaceConfig
        -configVersion: int64
        -notificationVersion: int64
        -replicationResolver: ReplicationResolver
        +ID() ID
        +Name() Name
        +State() NamespaceState
        +IsGlobalNamespace() bool
        +ActiveClusterName(RoutingKey) string
    }
    class NamespaceInfo {
        +Id: string
        +Name: string
        +State: NamespaceState
        +Description: string
    }
    class NamespaceConfig {
        +WorkflowExecutionRetention: Duration
        +HistoryArchivalState: ArchivalState
        +VisibilityArchivalState: ArchivalState
        +CustomSearchAttributeAliases: map
    }
    class ReplicationResolver {
        <<interface>>
        +ActiveClusterName(RoutingKey) string
        +ClusterNames(string) []string
        +FailoverVersion(string) int64
    }
    Namespace --> NamespaceInfo
    Namespace --> NamespaceConfig
    Namespace --> ReplicationResolver
```
**Namespace Data Model**

Sources: [common/namespace/namespace.go:42-51](), [common/namespace/namespace.go:160-174](), [common/namespace/replication_resolver.go:24-41]()

### Namespace States and Validation

The `NamespaceValidatorInterceptor` enforces state-based access control for RPC calls. It validates if a namespace exists and if its current state allows the requested operation.

| State | Allowed Operations (Examples) |
|-------|-------------------------------|
| `REGISTERED` | `StartWorkflowExecution`, `SignalWithStartWorkflowExecution`, `DispatchNexusTask` |
| `DEPRECATED` | Read operations, `DeleteNamespace` |
| `DELETED` | `DeleteNamespace`, `AdminService` operations |

Sources: [common/rpc/interceptor/namespace_validator.go:42-55](), [common/rpc/interceptor/namespace_validator.go:111-129]()

---

## Namespace Registry

The `namespace.Registry` is a critical infrastructure component used by all services (`Frontend`, `History`, `Matching`, `Worker`) to resolve namespace names to IDs and access configuration [common/namespace/registry.go:19-44]().

### Registry Architecture

The registry (implemented in `nsregistry.registry`) uses a layered caching approach with two synchronization modes: watch-based (preferred) and polling-based (fallback).

```mermaid
graph TD
    subgraph "nsregistry.registry"
        CacheByID["idToNamespace map"]
        CacheByName["nameToID map"]
        Readthrough["Read-through Logic"]
        NotFoundCache["readthroughNotFoundCache"]
    end

    subgraph "persistence.MetadataManager"
        GetNS["GetNamespace"]
        WatchNS["WatchNamespaces"]
    end

    RegistryAPI["GetNamespace(Name)"] --> CacheByName
    CacheByName -->|"Cache Miss"| Readthrough
    Readthrough --> GetNS
    GetNS -->|"Found"| CacheByID
    GetNS -->|"Not Found"| NotFoundCache

    WatchNS -->|"NamespaceWatchEvent"| CacheByID
    WatchNS -->|"NamespaceWatchEvent"| CacheByName
```
**Namespace Registry Architecture**

**Key Components:**
- **Read-through**: When a namespace is missing from the cache, `GetNamespace` queries persistence directly if read-through is not disabled [common/namespace/registry.go:46-51]().
- **Watch Mechanism**: The registry starts a background process to monitor namespace changes [common/namespace/nsregistry/registry.go:105-138]().
- **State Change Callbacks**: Components can register via `RegisterStateChangeCallback` to be notified of namespace updates or deletions [common/namespace/registry.go:34-37]().

Sources: [common/namespace/registry.go:19-44](), [common/namespace/nsregistry/registry.go:105-138](), [common/namespace/registry.go:34-37]()

---

## Global Namespaces and Replication

Global namespaces enable workflow execution to failover between clusters. This requires metadata synchronization and cluster identity management.

### Cluster Metadata

The `cluster.Metadata` interface provides information about the local cluster and registered remote clusters. It is initialized via `cluster.Config` [common/cluster/metadata.go:36-64]().

| Method | Purpose |
|--------|---------|
| `GetCurrentClusterName()` | Returns the name of the local cluster [common/cluster/metadata.go:53](). |
| `IsMasterCluster()` | Returns true if the cluster can register/update namespaces [common/cluster/metadata.go:44](). |
| `GetNextFailoverVersion(cluster, current)` | Calculates the next version number during a namespace failover [common/cluster/metadata.go:47](). |
| `ClusterNameForFailoverVersion(global, version)` | Maps a version number back to the cluster that generated it [common/cluster/metadata.go:58](). |

Sources: [common/cluster/metadata.go:36-64](), [common/cluster/metadata.go:69-82](), [common/cluster/metadata.go:53](), [common/cluster/metadata.go:44](), [common/cluster/metadata.go:47](), [common/cluster/metadata.go:58]()

### Namespace Replication Flow

When the `namespaceHandler` registers or updates a global namespace, it validates the request against cluster metadata (e.g., ensuring it's the master cluster) and then uses `nsreplication.Replicator` to propagate changes [service/frontend/namespace_handler.go:102-113]().

```mermaid
sequenceDiagram
    participant Frontend as "frontend.namespaceHandler"
    participant DB as "persistence.MetadataManager"
    participant Replicator as "nsreplication.Replicator"
    participant ReplicationQueue as "persistence.NamespaceReplicationQueue"

    Frontend->>Frontend: "validateRetentionDuration()"
    Frontend->>DB: "GetNamespace() (Check Existence)"
    Frontend->>DB: "CreateNamespace()"
    Frontend->>Replicator: "Publish(ReplicationTask)"
    Replicator->>ReplicationQueue: "AddReplicationTask()"
    Note over ReplicationQueue: "Enqueues replication task for processing"
```
**Namespace Registration and Replication Flow**

Sources: [service/frontend/namespace_handler.go:96-112](), [service/frontend/namespace_handler.go:214-220](), [service/frontend/namespace_handler.go:720-725]()

---

## Replication Policies and Failover

Replication policies determine how workflow data is synchronized for global namespaces.

- **ReplicationPolicyOneCluster**: Used for local namespaces or global namespaces residing in a single cluster. No replication tasks are generated [common/namespace/namespace.go:68-70]().
- **ReplicationPolicyMultiCluster**: Used for global namespaces spanned across multiple clusters [common/namespace/namespace.go:71-73]().

### Failover Versions

Failover versions are used to resolve conflicts and identify the active writer.
- Each cluster has an `InitialFailoverVersion` [common/cluster/metadata.go:87-88]().
- During failover, the version is incremented by `FailoverVersionIncrement` [common/cluster/metadata.go:72-73]().
- The `cluster.Metadata` implementation uses modular arithmetic to determine which cluster a version belongs to [common/cluster/metadata.go:49-50]().

Sources: [common/cluster/metadata.go:144-152](), [common/namespace/namespace.go:214-216](), [common/namespace/namespace.go:68-70](), [common/namespace/namespace.go:71-73](), [common/cluster/metadata.go:87-88](), [common/cluster/metadata.go:72-73](), [common/cluster/metadata.go:49-50]()

---

## Namespace Migration and Management Workflows

The system includes dedicated workflows and activities for migrating namespaces between clusters, typically used during a cluster migration or failover testing.

### Force Replication Workflow

The `ForceReplicationWorkflow` is used to trigger replication for all workflows in a namespace by paginating through visibility and generating replication tasks [service/worker/migration/force_replication_workflow.go:119-147]().

- **Pagination**: Uses `listExecutionsForReplication` to iterate through workflows [service/worker/migration/force_replication_workflow.go:167-172]().
- **Verification**: Can optionally verify that workflows were successfully replicated to the target cluster using `WaitReplication` activity [service/worker/migration/activities.go:206-221]().
- **Task Generation**: Replication tasks are enqueued via the History service or Frontend depending on dynamic config [service/worker/migration/activities.go:129-130]().

### Handover Workflow

The `NamespaceHandoverWorkflow` manages the graceful transfer of namespace ownership between clusters [service/worker/migration/fx.go:72-73](). During handover, certain operations are restricted to prevent data inconsistency [common/rpc/interceptor/namespace_validator.go:57-86]().

Sources: [service/worker/migration/force_replication_workflow.go:29-61](), [service/worker/migration/activities.go:115-133](), [common/rpc/interceptor/namespace_validator.go:89-109](), [service/worker/migration/force_replication_workflow.go:119-147](), [service/worker/migration/force_replication_workflow.go:167-172](), [service/worker/migration/activities.go:206-221](), [service/worker/migration/activities.go:129-130](), [service/worker/migration/fx.go:72-73](), [common/rpc/interceptor/namespace_validator.go:57-86]()

---

## Namespace-Scoped Dynamic Configuration

The namespace system interacts with dynamic configuration to provide granular control over server behavior.

- **Validation Limits**: `NamespaceValidatorInterceptor` uses `maxNamespaceLength` dynamic config to validate names [common/rpc/interceptor/namespace_validator.go:132-135]().
- **Registry Refresh**: The registry refresh logic is influenced by dynamic configuration passed during initialization [common/namespace/nsregistry/registry.go:113-113]().
- **Archival**: Default archival states and URIs are sourced from cluster-level archival metadata and can be overridden per namespace during registration [service/frontend/namespace_handler.go:151-167]().
- **Standalone Activities**: Standalone activities (CHASM-based) are enabled/disabled via the `activity.enableStandalone` namespace-scoped setting [chasm/lib/activity/config.go:11-15]().

Sources: [common/rpc/interceptor/namespace_validator.go:25-31](), [service/frontend/namespace_handler.go:49-51](), [chasm/lib/activity/frontend.go:98-100](), [chasm/lib/activity/config.go:50-67](), [common/rpc/interceptor/namespace_validator.go:132-135](), [common/namespace/nsregistry/registry.go:113-113](), [service/frontend/namespace_handler.go:151-167]()

---

# Page: Nexus Operations

# Nexus Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/persistence/v1/nexus.go-helpers.pb.go](api/persistence/v1/nexus.go-helpers.pb.go)
- [api/persistence/v1/nexus.pb.go](api/persistence/v1/nexus.pb.go)
- [api/routing/v1/extension.go-helpers.pb.go](api/routing/v1/extension.go-helpers.pb.go)
- [chasm/lib/activity/link_validator.go](chasm/lib/activity/link_validator.go)
- [chasm/lib/callback/config.go](chasm/lib/callback/config.go)
- [chasm/lib/callback/fx.go](chasm/lib/callback/fx.go)
- [chasm/lib/callback/invocable_internal.go](chasm/lib/callback/invocable_internal.go)
- [chasm/lib/callback/invocable_outbound.go](chasm/lib/callback/invocable_outbound.go)
- [chasm/lib/callback/library.go](chasm/lib/callback/library.go)
- [chasm/lib/callback/metrics.go](chasm/lib/callback/metrics.go)
- [chasm/lib/callback/request.go](chasm/lib/callback/request.go)
- [chasm/lib/callback/request_test.go](chasm/lib/callback/request_test.go)
- [chasm/lib/callback/tasks.go](chasm/lib/callback/tasks.go)
- [chasm/lib/callback/tasks_test.go](chasm/lib/callback/tasks_test.go)
- [chasm/lib/nexusoperation/cancellation.go](chasm/lib/nexusoperation/cancellation.go)
- [chasm/lib/nexusoperation/cancellation_tasks.go](chasm/lib/nexusoperation/cancellation_tasks.go)
- [chasm/lib/nexusoperation/cancellation_tasks_test.go](chasm/lib/nexusoperation/cancellation_tasks_test.go)
- [chasm/lib/nexusoperation/config.go](chasm/lib/nexusoperation/config.go)
- [chasm/lib/nexusoperation/frontend.go](chasm/lib/nexusoperation/frontend.go)
- [chasm/lib/nexusoperation/fx.go](chasm/lib/nexusoperation/fx.go)
- [chasm/lib/nexusoperation/handler.go](chasm/lib/nexusoperation/handler.go)
- [chasm/lib/nexusoperation/invocation.go](chasm/lib/nexusoperation/invocation.go)
- [chasm/lib/nexusoperation/library.go](chasm/lib/nexusoperation/library.go)
- [chasm/lib/nexusoperation/operation.go](chasm/lib/nexusoperation/operation.go)
- [chasm/lib/nexusoperation/operation_statemachine.go](chasm/lib/nexusoperation/operation_statemachine.go)
- [chasm/lib/nexusoperation/operation_statemachine_test.go](chasm/lib/nexusoperation/operation_statemachine_test.go)
- [chasm/lib/nexusoperation/operation_tasks.go](chasm/lib/nexusoperation/operation_tasks.go)
- [chasm/lib/nexusoperation/operation_tasks_test.go](chasm/lib/nexusoperation/operation_tasks_test.go)
- [chasm/lib/nexusoperation/operation_test.go](chasm/lib/nexusoperation/operation_test.go)
- [chasm/lib/nexusoperation/task_handler_base.go](chasm/lib/nexusoperation/task_handler_base.go)
- [chasm/lib/nexusoperation/task_handler_helpers.go](chasm/lib/nexusoperation/task_handler_helpers.go)
- [chasm/lib/nexusoperation/tasks_test_helpers_test.go](chasm/lib/nexusoperation/tasks_test_helpers_test.go)
- [chasm/lib/nexusoperation/validator.go](chasm/lib/nexusoperation/validator.go)
- [chasm/lib/nexusoperation/validator_test.go](chasm/lib/nexusoperation/validator_test.go)
- [chasm/lib/workflow/workflow.go](chasm/lib/workflow/workflow.go)
- [chasm/ms_pointer.go](chasm/ms_pointer.go)
- [chasm/parent_pointer.go](chasm/parent_pointer.go)
- [chasm/parent_pointer_mock.go](chasm/parent_pointer_mock.go)
- [client/history/caching_redirector.go](client/history/caching_redirector.go)
- [client/history/caching_redirector_test.go](client/history/caching_redirector_test.go)
- [client/history/connections.go](client/history/connections.go)
- [client/history/connections_test.go](client/history/connections_test.go)
- [client/history/redirector.go](client/history/redirector.go)
- [client/history/redirector_test.go](client/history/redirector_test.go)
- [common/callbacks/address.go](common/callbacks/address.go)
- [common/callbacks/address_test.go](common/callbacks/address_test.go)
- [common/callbacks/validator.go](common/callbacks/validator.go)
- [common/callbacks/validator_test.go](common/callbacks/validator_test.go)
- [common/dynamicconfig/gradual_change_test.go](common/dynamicconfig/gradual_change_test.go)
- [common/links/validator.go](common/links/validator.go)
- [common/links/validator_test.go](common/links/validator_test.go)
- [common/nexus/dispatch_outcome.go](common/nexus/dispatch_outcome.go)
- [common/nexus/dispatch_outcome_test.go](common/nexus/dispatch_outcome_test.go)
- [common/nexus/dispatch_response.go](common/nexus/dispatch_response.go)
- [common/nexus/dispatch_response_test.go](common/nexus/dispatch_response_test.go)
- [common/nexus/endpoint_registry.go](common/nexus/endpoint_registry.go)
- [common/nexus/endpoint_registry_test.go](common/nexus/endpoint_registry_test.go)
- [common/nexus/failure.go](common/nexus/failure.go)
- [common/nexus/failure_test.go](common/nexus/failure_test.go)
- [common/nexus/link_converter.go](common/nexus/link_converter.go)
- [common/nexus/link_converter_test.go](common/nexus/link_converter_test.go)
- [common/nexus/links.go](common/nexus/links.go)
- [common/nexus/links_test.go](common/nexus/links_test.go)
- [common/persistence/cassandra/nexus_endpoint_store.go](common/persistence/cassandra/nexus_endpoint_store.go)
- [common/persistence/nexus_endpoint_manager.go](common/persistence/nexus_endpoint_manager.go)
- [common/persistence/sql/nexus_endpoint_store.go](common/persistence/sql/nexus_endpoint_store.go)
- [common/primitives/task_queues.go](common/primitives/task_queues.go)
- [common/rpc/connection_cache_test.go](common/rpc/connection_cache_test.go)
- [common/rpc/rpc_test.go](common/rpc/rpc_test.go)
- [common/rpc/test/rpc_token_auth_test.go](common/rpc/test/rpc_token_auth_test.go)
- [common/tqid/task_queue_validator.go](common/tqid/task_queue_validator.go)
- [common/tqid/task_queue_validator_test.go](common/tqid/task_queue_validator_test.go)
- [proto/internal/temporal/server/api/persistence/v1/nexus.proto](proto/internal/temporal/server/api/persistence/v1/nexus.proto)
- [service/frontend/nexus_completion_http_handler.go](service/frontend/nexus_completion_http_handler.go)
- [service/frontend/nexus_completion_http_handler_test.go](service/frontend/nexus_completion_http_handler_test.go)
- [service/frontend/nexus_dispatch_result.go](service/frontend/nexus_dispatch_result.go)
- [service/frontend/nexus_dispatch_result_test.go](service/frontend/nexus_dispatch_result_test.go)
- [service/frontend/nexus_endpoint_client.go](service/frontend/nexus_endpoint_client.go)
- [service/frontend/nexus_handler.go](service/frontend/nexus_handler.go)
- [service/frontend/nexus_operation_http_handler.go](service/frontend/nexus_operation_http_handler.go)
- [service/history/api/command_attr_validator.go](service/history/api/command_attr_validator.go)
- [service/history/api/command_attr_validator_test.go](service/history/api/command_attr_validator_test.go)
- [service/history/hsm/callbacks/executors_test.go](service/history/hsm/callbacks/executors_test.go)
- [service/history/hsm/callbacks/nexus_invocation.go](service/history/hsm/callbacks/nexus_invocation.go)
- [service/history/hsm/nexusoperations/completion.go](service/history/hsm/nexusoperations/completion.go)
- [service/matching/handler_test.go](service/matching/handler_test.go)
- [service/matching/nexus_endpoint_client.go](service/matching/nexus_endpoint_client.go)
- [tests/nexus_api_test.go](tests/nexus_api_test.go)
- [tests/nexus_endpoint_test.go](tests/nexus_endpoint_test.go)
- [tests/nexus_standalone_test.go](tests/nexus_standalone_test.go)
- [tests/nexus_workflow_query_test.go](tests/nexus_workflow_query_test.go)
- [tests/nexus_workflow_signal_test.go](tests/nexus_workflow_signal_test.go)
- [tests/nexus_workflow_test.go](tests/nexus_workflow_test.go)
- [tests/xdc/nexus_request_forwarding_test.go](tests/xdc/nexus_request_forwarding_test.go)
- [tests/xdc/nexus_state_replication_test.go](tests/xdc/nexus_state_replication_test.go)

</details>



## Purpose and Scope

This page documents the server-side implementation of Nexus Operations: how workflows schedule and cancel operations via commands, how the server dispatches them, how the HSM state machines track lifecycle, and how async completion callbacks are processed.

There are two distinct call flows covered here:

- **Outbound (workflow-initiated)**: A workflow schedules a Nexus operation. The History service creates an `Operation` HSM node, fires an `InvocationTask`, and the task executor makes an outbound HTTP call to the Nexus handler on behalf of the workflow.
- **Inbound (worker-dispatched)**: An external caller (or the outbound executor targeting a worker endpoint) invokes a Nexus operation on a Temporal-hosted endpoint. The Frontend dispatches the request to a Temporal worker via the Matching service.

For the HSM/CHASM framework that the state machines run on, see [8.2](). For Nexus endpoint management (create/list/delete), see [2.2](). For cross-datacenter replication of Nexus state, see [8.1]().

---

## Package Layout

| Package | Key Files | Role |
|---------|-----------|------|
| `chasm/lib/nexusoperation` | `operation.go`, `operation_statemachine.go`, `operation_tasks.go`, `config.go`, `handler.go` | CHASM-based `Operation` and `Cancelation` state machines, task handlers, configuration, and frontend handlers for standalone operations. |
| `chasm/lib/workflow` | `workflow.go` | CHASM-based workflow root component, manages Nexus operations as children. |
| `service/frontend` | `nexus_handler.go`, `nexus_http_handler.go`, `nexus_operation_http_handler.go`, `nexus_completion_http_handler.go` | Inbound Nexus request dispatch to workers, and HTTP handlers for standalone operations and completion callbacks. |
| `common/nexus` | `failure.go`, `endpoint_registry.go`, `nexusrpc/client.go` | Shared: failure conversion, endpoint registry, Nexus RPC client. |

Sources: `[chasm/lib/nexusoperation/operation.go:1-117]()`, `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()`, `[chasm/lib/nexusoperation/operation_tasks.go:1-413]()`, `[chasm/lib/nexusoperation/config.go:1-308]()`, `[chasm/lib/nexusoperation/handler.go:1-100]()`, `[chasm/lib/workflow/workflow.go:1-181]()`, `[service/frontend/nexus_handler.go:1-732]()`, `[service/frontend/nexus_http_handler.go:1-100]()`, `[service/frontend/nexus_operation_http_handler.go:1-100]()`, `[service/frontend/nexus_completion_http_handler.go:1-100]()`, `[common/nexus/failure.go:1-475]()`, `[common/nexus/endpoint_registry.go:1-100]()`, `[common/nexus/nexusrpc/client.go:1-100]()`

---

## High-Level Architecture

**Figure: Nexus Operations — Component Interaction Map**

```mermaid
flowchart TD
    subgraph "Outbound (workflow-initiated)"
        WF["Worker / SDK"] -->|"COMMAND_TYPE_SCHEDULE_NEXUS_OPERATION"| FE["Frontend Service"]
        FE -->|"RespondWorkflowTaskCompleted"| HS["History Service"]
        HS -- CHASM Enabled --> CHASM_WF["CHASM Workflow Root\nchasm/lib/workflow/workflow.go"]
        CHASM_WF --> CHASM_OP["CHASM Nexus Operation\nchasm/lib/nexusoperation/operation.go"]
        CHASM_OP -->|"InvocationTask"| CHASM_EX["operationInvocationTaskHandler\nchasm/lib/nexusoperation/operation_tasks.go"]
        CHASM_EX -->|"HTTP StartOperation\nnexusrpc.Client"| EXT["Nexus Handler\n(external service or Temporal frontend)"]
        EXT -->|"pending token"| CHASM_EX
        CHASM_EX -->|"TransitionStarted"| CHASM_OP
    end

    subgraph "Async Completion"
        EXT2["Nexus Handler"] -->|"HTTP POST callback"| FENC["Frontend Nexus Completion Handler\nservice/frontend/nexus_completion_http_handler.go"]
        FENC -->|"CompleteNexusOperation RPC"| HS2["History Service"]
        HS2 -->|"terminal transition + history event"| CHASM_OP
    end

    subgraph "Inbound (worker-dispatched)"
        ExtCaller["External Caller"] -->|"HTTP /nexus/..."| FENOH["Frontend Nexus Operation HTTP Handler\nservice/frontend/nexus_operation_http_handler.go"]
        FENOH --> FENH["Frontend Nexus Handler\nservice/frontend/nexus_handler.go"]
        FENH -->|"DispatchNexusTask"| MS["Matching Service"]
        MS -->|"PollNexusTaskQueue"| WK["Worker"]
        WK -->|"RespondNexusTaskCompleted"| MS
        MS -->|"response"| FENH
    end

    subgraph "Standalone Nexus Operation"
        ExtCaller2["External Caller"] -->|"StartNexusOperationExecution RPC"| FE_SA["Frontend Service"]
        FE_SA --> HS_SA["History Service"]
        HS_SA --> CHASM_OP_SA["CHASM Nexus Operation\nchasm/lib/nexusoperation/operation.go"]
        CHASM_OP_SA -->|"InvocationTask"| CHASM_EX_SA["operationInvocationTaskHandler"]
        CHASM_EX_SA -->|"HTTP StartOperation"| EXT_SA["Nexus Handler"]
        EXT_SA -->|"pending token"| CHASM_EX_SA
        CHASM_EX_SA -->|"TransitionStarted"| CHASM_OP_SA
    end
```

Sources: `[chasm/lib/nexusoperation/operation.go:1-155]()`, `[chasm/lib/nexusoperation/operation_tasks.go:1-413]()`, `[chasm/lib/workflow/workflow.go:1-181]()`, `[service/frontend/nexus_handler.go:1-732]()`, `[service/frontend/nexus_operation_http_handler.go:1-100]()`, `[service/frontend/nexus_completion_http_handler.go:1-100]()`, `[tests/nexus_workflow_test.go:70-94]()`, `[tests/nexus_standalone_test.go:49-55]()`

---

## Command Processing

### `HandleScheduleCommand` (CHASM)

When CHASM is enabled for workflow operations (`EnableChasmWorkflowOperations` and `ChasmWorkflowOperationsRolloutPercent` dynamic configs), the `ScheduleNexusOperation` command is handled by the CHASM workflow root component `workflow.Workflow` `[chasm/lib/workflow/workflow.go:34-35]()`.

1. **Attribute validation**: Similar to the legacy path, validates service/operation name lengths, header keys against `DisallowedOperationHeaders`, and total header byte size `[chasm/lib/nexusoperation/validator.go:1-100]()`.
2. **Endpoint resolution**: For non-system endpoints, calls `EndpointRegistry.GetByName` to get the endpoint ID. A missing endpoint fails the workflow task.
3. **Concurrency limit**: Checks `len(w.Operations)` against `MaxConcurrentOperationsPerWorkflow` `[chasm/lib/nexusoperation/config.go:98-103]()`. Fails with `PENDING_NEXUS_OPERATIONS_LIMIT_EXCEEDED` if exceeded.
4. **Timeout capping**: Validates and caps `ScheduleToCloseTimeout`, `ScheduleToStartTimeout`, and `StartToCloseTimeout`.
5. **CHASM node creation**: A new `nexusoperation.Operation` component is added as a child to the `workflow.Workflow` component `[chasm/lib/workflow/workflow.go:34-35]()`. This component is initialized in the `SCHEDULED` state and emits an `InvocationTask`.

Sources: `[chasm/lib/workflow/workflow.go:34-35]()`, `[chasm/lib/nexusoperation/operation.go:118-146]()`, `[chasm/lib/nexusoperation/validator.go:1-100]()`, `[chasm/lib/nexusoperation/config.go:98-103]()`

### `HandleCancelCommand` (CHASM)

When a workflow task response contains `COMMAND_TYPE_REQUEST_CANCEL_NEXUS_OPERATION`, the CHASM workflow root component `workflow.Workflow` handles it.

1. Looks up the target `Operation` component by `ScheduledEventId` in `w.Operations` `[chasm/lib/workflow/workflow.go:34-35]()`.
2. Calls `Operation.RequestCancel` on the found operation `[chasm/lib/nexusoperation/operation.go:300-314]()`.
3. `Operation.RequestCancel` creates a `Cancellation` child component `[chasm/lib/nexusoperation/operation.go:103-104]()` which emits a `CancellationTask`.

Sources: `[chasm/lib/workflow/workflow.go:34-35]()`, `[chasm/lib/nexusoperation/operation.go:300-314]()`

---

## Operation State Machine (CHASM)

The `Operation` type `[chasm/lib/nexusoperation/operation.go:91-111]()` is a CHASM component that represents a Nexus operation. It wraps `*nexusoperationpb.OperationState` and is registered as part of the `Library` `[chasm/lib/nexusoperation/library.go:1-100]()`.

### States and Transitions

The `Operation` component implements `chasm.StateMachine[nexusoperationpb.OperationStatus]` `[chasm/lib/nexusoperation/operation.go:44-44]()`.

**Figure: CHASM Nexus Operation State Machine**

```mermaid
stateDiagram-v2
    state SCHEDULED {
        state "SCHEDULED" as SCHEDULED_STATE
        SCHEDULED_STATE --> SCHEDULED_STATE : "TransitionAttemptFailed (retryable error)"
        SCHEDULED_STATE --> STARTED : "TransitionStarted (async pending token)"
        SCHEDULED_STATE --> SUCCEEDED : "TransitionSucceeded (sync success)"
        SCHEDULED_STATE --> FAILED : "TransitionFailed (non-retryable error)"
        SCHEDULED_STATE --> CANCELED : "TransitionCanceled (operation error with canceled state)"
        SCHEDULED_STATE --> TIMED_OUT : "TransitionTimedOut (ScheduleToStart or ScheduleToClose)"
    }

    state STARTED {
        state "STARTED" as STARTED_STATE
        STARTED_STATE --> SUCCEEDED : "TransitionSucceeded (completion success)"
        STARTED_STATE --> FAILED : "TransitionFailed (completion failure)"
        STARTED_STATE --> CANCELED : "TransitionCanceled (completion canceled)"
        STARTED_STATE --> TIMED_OUT : "TransitionTimedOut (StartToClose or ScheduleToClose)"
    }

    state CANCELLATION_REQUESTED {
        state "CANCELLATION_REQUESTED" as CANCELLATION_REQUESTED_STATE
        CANCELLATION_REQUESTED_STATE --> CANCELLATION_REQUESTED_STATE : "TransitionCancellationAttemptFailed (retryable error)"
        CANCELLATION_REQUESTED_STATE --> CANCELED : "TransitionCancellationCompleted"
        CANCELLATION_REQUESTED_STATE --> FAILED : "TransitionCancellationFailed (non-retryable error)"
    }

    [*] --> SCHEDULED : "NewOperation"
    SCHEDULED --> CANCELLATION_REQUESTED : "RequestCancel"
    STARTED --> CANCELLATION_REQUESTED : "RequestCancel"
```

Sources: `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()`, `[chasm/lib/nexusoperation/operation.go:1-155]()`

### Tasks Generated by the Operation Component

Tasks are produced via `creationTasks()` and `transitionTasks()` methods of the `Operation` component.

| Task Type | Trigger Phase | State Entered | Handler Method |
|-----------|--------------|---------------|----------------|
| `InvocationTask` | `SCHEDULED` | `SCHEDULED` | `operationInvocationTaskHandler.Handle` `[chasm/lib/nexusoperation/operation_tasks.go:44-44]()` |
| `CancellationTask` | `CANCELLATION_REQUESTED` | `CANCELLATION_REQUESTED` | `operationCancellationTaskHandler.Handle` `[chasm/lib/nexusoperation/operation_tasks.go:45-45]()` |
| `ScheduleToCloseTimeoutTask` | `SCHEDULED` | — | `operationScheduleToCloseTimeoutTaskHandler.Handle` `[chasm/lib/nexusoperation/operation_tasks.go:46-46]()` |
| `ScheduleToStartTimeoutTask` | `SCHEDULED` | — | `operationScheduleToStartTimeoutTaskHandler.Handle` `[chasm/lib/nexusoperation/operation_tasks.go:47-47]()` |
| `StartToCloseTimeoutTask` | `STARTED` | — | `operationStartToCloseTimeoutTaskHandler.Handle` `[chasm/lib/nexusoperation/operation_tasks.go:48-48]()` |

Sources: `[chasm/lib/nexusoperation/operation_tasks.go:44-48]()`, `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()`

---

## Task Handlers (CHASM)

Task handlers are responsible for executing the logic associated with Nexus operation tasks. They are registered with the CHASM engine.

### `operationInvocationTaskHandler`

`[chasm/lib/nexusoperation/operation_tasks.go:44-44]()`

This handler is responsible for making the outbound HTTP call to the Nexus endpoint to start an operation.

**Figure: CHASM Invocation Task Execution Flow**

```mermaid
flowchart TD
    A["operationInvocationTaskHandler.Handle"] --> B["Read Operation State\n(chasm.Engine.ReadComponent)"]
    B --> C{"Is Operation Canceled?"}
    C -->|"Yes"| D["TransitionCanceled"]
    C -->|"No"| E["Resolve Endpoint\n(common.NexusEndpointRegistry)"]
    E --> F{"Endpoint Found?"}
    F -->|"No"| G["TransitionFailed (serviceerror.NotFound)"]
    F -->|"Yes"| H["Build Callback URL\n(commonnexus.CallbackTokenGenerator)"]
    H --> I{"Remaining Timeout < MinRequestTimeout?"}
    I -->|"Yes"| J["TransitionTimedOut"]
    I -->|"No"| K["Invoke Nexus StartOperation\n(nexusrpc.Client.StartOperation)"]
    K --> L{"Invocation Result?"}
    L -->|"Sync Success"| M["TransitionSucceeded"]
    L -->|"Async Pending"| N["TransitionStarted"]
    L -->|"Operation Error"| O["TransitionFailed or TransitionCanceled"]
    L -->|"Retryable Error"| P["TransitionAttemptFailed"]
    L -->|"Non-Retryable Error"| Q["TransitionFailed"]
```

Key behaviors:
- **Callback token**: Encodes `tokenspb.NexusOperationCompletion` via `commonnexus.CallbackTokenGenerator.Tokenize` `[chasm/lib/nexusoperation/operation_tasks.go:97-98]()`.
- **Operation timeout header**: Sets `nexus-operation-timeout` based on the most constraining timeout `[chasm/lib/nexusoperation/operation_tasks.go:240-255]()`.
- **Token length limit**: Rejects tokens exceeding `MaxOperationTokenLength` `[chasm/lib/nexusoperation/config.go:119-126]()` during result processing `[chasm/lib/nexusoperation/operation_tasks.go:305-310]()`.
- **Failure conversion**: Uses `callErrorToFailure` `[chasm/lib/nexusoperation/task_handler_helpers.go:140-190]()` to convert Nexus errors to Temporal failures, preserving retryability.

Sources: `[chasm/lib/nexusoperation/operation_tasks.go:44-44]()`, `[chasm/lib/nexusoperation/task_handler_helpers.go:1-359]()`, `[chasm/lib/nexusoperation/config.go:119-126]()`

### `operationCancellationTaskHandler`

`[chasm/lib/nexusoperation/operation_tasks.go:45-45]()`

This handler is responsible for making the outbound HTTP call to the Nexus endpoint to cancel an operation.

**Figure: CHASM Cancellation Task Execution Flow**

```mermaid
flowchart TD
    A["operationCancellationTaskHandler.Handle"] --> B["Read Operation State"]
    B --> C{"Is Operation Already Canceled/Completed?"}
    C -->|"Yes"| D["TransitionCancellationCompleted"]
    C -->|"No"| E["Resolve Endpoint"]
    E --> F{"Endpoint Found?"}
    F -->|"No"| G["TransitionCancellationFailed (serviceerror.NotFound)"]
    F -->|"Yes"| H["Invoke Nexus CancelOperation\n(nexusrpc.Client.CancelOperation)"]
    H --> I{"Cancellation Result?"}
    I -->|"Success"| J["TransitionCancellationCompleted"]
    I -->|"Retryable Error"| K["TransitionCancellationAttemptFailed"]
    I -->|"Non-Retryable Error"| L["TransitionCancellationFailed"]
```

Sources: `[chasm/lib/nexusoperation/operation_tasks.go:45-45]()`, `[chasm/lib/nexusoperation/operation_tasks.go:413]()`

---

## Inbound Nexus Request Handler (Worker Dispatch)

### `NexusOperationHTTPHandler`

`[service/frontend/nexus_operation_http_handler.go:1-100]()`

The outermost HTTP handler for inbound Nexus `StartOperation` and `CancelOperation` requests. It resolves endpoints by ID or name and enriches the context with a `nexusContext` `[service/frontend/nexus_handler.go:48-66]()`. It then delegates to `nexusHandler`.

### `nexusHandler`

`[service/frontend/nexus_handler.go:311-329]()`

Implements `nexus.Handler`. Dispatches to workers via Matching.

**`StartOperation`** `[service/frontend/nexus_handler.go:382-558]()`:
1. Extracts `operationContext` and runs `interceptRequest` (auth, rate limits, etc.) `[service/frontend/nexus_handler.go:390-410]()`.
2. Calls `matchingClient.DispatchNexusTask` `[service/frontend/nexus_handler.go:122-129]()`.
3. Converts the response into Nexus SDK results (sync success, async token, or error) `[service/frontend/nexus_handler.go:450-500]()`.

**`CancelOperation`** `[service/frontend/nexus_handler.go:560-729]()`:
1. Extracts `operationContext` and runs `interceptRequest`.
2. Calls `matchingClient.DispatchNexusTask` with a `CancelOperation` request `[service/frontend/nexus_handler.go:600-607]()`.
3. Converts the response into Nexus SDK results (success or error) `[service/frontend/nexus_handler.go:630-660]()`.

Sources: `[service/frontend/nexus_handler.go:35-729]()`, `[service/frontend/nexus_operation_http_handler.go:1-100]()`

---

## Completion Callbacks

Nexus operations can be completed asynchronously via a callback URL.

### `NexusCompletionHTTPHandler`

`[service/frontend/nexus_completion_http_handler.go:1-100]()`

This HTTP handler receives `POST` requests to the callback URL.
1. It extracts the `callbackToken` from the URL path.
2. Decodes the `callbackToken` into a `tokenspb.NexusOperationCompletion` token `[service/frontend/nexus_completion_http_handler.go:100-105]()`.
3. Calls `historyClient.CompleteNexusOperation` `[service/frontend/nexus_completion_http_handler.go:110-115]()` to notify the History service of the completion.

### `CompleteNexusOperation` RPC

The `CompleteNexusOperation` RPC is handled by the History service.
1. It reads the `NexusOperationCompletion` token.
2. For CHASM-based operations, it finds the `Operation` component using the token's `ScheduledEventId` and `RunId`.
3. It then applies the appropriate `TransitionSucceeded`, `TransitionFailed`, or `TransitionCanceled` transition to the `Operation` component based on the completion payload `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()`. This results in a `NEXUS_OPERATION_COMPLETED`, `NEXUS_OPERATION_FAILED`, or `NEXUS_OPERATION_CANCELED` history event.

Sources: `[service/frontend/nexus_completion_http_handler.go:1-100]()`, `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()`

---

## Failure Handling and Conversion

The `common/nexus/failure.go` package provides utilities for converting between Temporal's `failurepb.Failure` and Nexus SDK's `nexus.Failure`.

- `TemporalFailureToNexusFailure` / `TemporalFailureToNexusFailureInPlace`: Converts a Temporal `failurepb.Failure` to a Nexus SDK `nexus.Failure` `[common/nexus/failure.go:100-162]()`. It handles `NexusHandlerFailureInfo` specifically and maps other Temporal failures to a generic `nexus.Failure` with metadata indicating the original Temporal failure type.
- `NexusFailureToProtoFailure`: Converts a Nexus SDK `nexus.Failure` to a Temporal `nexuspb.Failure` `[common/nexus/failure.go:74-85]()`.
- `CoerceToCanceledFailure`: Used to ensure that a canceled operation always surfaces as a Temporal `CanceledFailure` `[common/nexus/failure.go:191-194]()`.

Sources: `[common/nexus/failure.go:1-475]()`

---

## Configuration

| Setting Key | Default | Description |
|------------|---------|-------------|
| `nexusoperation.longPollTimeout` | 10s | Maximum timeout for Nexus operation long-poll requests `[chasm/lib/nexusoperation/config.go:20-24]()` |
| `nexusoperation.longPollBuffer` | 1s | Buffer used to adjust Nexus operation long-poll timeouts `[chasm/lib/nexusoperation/config.go:26-31]()` |
| `nexusoperation.enableStandalone` | false | Toggles standalone Nexus operation functionality on the server `[chasm/lib/nexusoperation/config.go:33-37]()` |
| `nexusoperation.enabledCallbackKinds` | `[]` | List of completion callback kinds that may be attached to a standalone Nexus operation `[chasm/lib/nexusoperation/config.go:39-44]()` |
| `nexusoperation.enableChasmWorkflowOperations` | false | Feature flag to use CHASM-based implementation for workflow Nexus operations `[chasm/lib/nexusoperation/config.go:46-50]()` |
| `nexusoperation.chasmWorkflowOperationsRolloutPercent` | 0 | Percentage of workflows whose new Nexus Operations are created on CHASM `[chasm/lib/nexusoperation/config.go:52-64]()` |
| `nexusoperation.request.timeout` | 10s | Timeout for making a single Nexus start or cancel request `[chasm/lib/nexusoperation/config.go:77-81]()` |
| `nexusoperation.limit.request.timeout.min` | 1.5s | Minimum time remaining for a request to complete for the server to make RPCs `[chasm/lib/nexusoperation/config.go:83-88]()` |
| `nexusoperation.limit.dispatch.task.timeout.min` | 1s | Minimum time remaining for a request to be dispatched to the handler worker `[chasm/lib/nexusoperation/config.go:90-95]()` |
| `nexusoperation.limit.operation.concurrencyPerWorkflow.max` | 2000 | Limits the maximum allowed concurrent Nexus Operations for a given workflow execution `[chasm/lib/nexusoperation/config.go:98-103]()` |
| `nexusoperation.limit.service.name.length` | 1000 | Limits the maximum allowed length for a Nexus Service name `[chasm/lib/nexusoperation/config.go:105-110]()` |
| `nexusoperation.limit.operation.name.length` | 1000 | Limits the maximum allowed length for a Nexus Operation name `[chasm/lib/nexusoperation/config.go:112-117]()` |
| `nexusoperation.limit.operation.token.length` | 4096 | Limits the maximum allowed length for a Nexus Operation token `[chasm/lib/nexusoperation/config.go:119-126]()` |
| `nexusoperation.limit.header.size` | 8192 | The maximum allowed header size for a Nexus Operation `[chasm/lib/nexusoperation/config.go:128-133]()` |
| `nexusoperation.disallowedHeaders` | `request-timeout`, `xdc-redirection-api`, etc. | Case insensitive list of disallowed header keys for Nexus Operations `[chasm/lib/nexusoperation/config.go:135-160]()` |

Sources: `[chasm/lib/nexusoperation/config.go:1-308]()`

---

## History Events

| Event Type | Generated In |
|-----------|-------------|
| `EVENT_TYPE_NEXUS_OPERATION_SCHEDULED` | CHASM `Operation` component creation `[chasm/lib/workflow/workflow.go:34-35]()` |
| `EVENT_TYPE_NEXUS_OPERATION_STARTED` | CHASM `Operation` component `TransitionStarted` `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()` |
| `EVENT_TYPE_NEXUS_OPERATION_COMPLETED` | CHASM `Operation` component `TransitionSucceeded` `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()` |
| `EVENT_TYPE_NEXUS_OPERATION_FAILED` | CHASM `Operation` component `TransitionFailed` `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()` |
| `EVENT_TYPE_NEXUS_OPERATION_TIMED_OUT` | CHASM `Operation` component `TransitionTimedOut` `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()` |
| `EVENT_TYPE_NEXUS_OPERATION_CANCEL_REQUESTED` | CHASM `Operation` component `RequestCancel` `[chasm/lib/nexusoperation/operation.go:300-314]()` |
| `EVENT_TYPE_NEXUS_OPERATION_CANCELED` | CHASM `Operation` component `TransitionCanceled` `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()` |
| `EVENT_TYPE_NEXUS_OPERATION_CANCEL_REQUEST_FAILED` | CHASM `Operation` component `TransitionCancellationFailed` `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()` |

Sources: `[chasm/lib/nexusoperation/operation_statemachine.go:1-100]()`, `[chasm/lib/workflow/workflow.go:34-35]()`, `[chasm/lib/nexusoperation/operation.go:300-314]()`

---

# Page: Standalone Activities

# Standalone Activities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chasm/lib/activity/activity.go](chasm/lib/activity/activity.go)
- [chasm/lib/activity/activity_test.go](chasm/lib/activity/activity_test.go)
- [chasm/lib/activity/config.go](chasm/lib/activity/config.go)
- [chasm/lib/activity/frontend.go](chasm/lib/activity/frontend.go)
- [chasm/lib/activity/frontend_test.go](chasm/lib/activity/frontend_test.go)
- [chasm/lib/activity/gen/activitypb/v1/activity_state.pb.go](chasm/lib/activity/gen/activitypb/v1/activity_state.pb.go)
- [chasm/lib/activity/handler.go](chasm/lib/activity/handler.go)
- [chasm/lib/activity/metrics.go](chasm/lib/activity/metrics.go)
- [chasm/lib/activity/model/vocabulary.go](chasm/lib/activity/model/vocabulary.go)
- [chasm/lib/activity/proto/v1/activity_state.proto](chasm/lib/activity/proto/v1/activity_state.proto)
- [chasm/lib/activity/statemachine.go](chasm/lib/activity/statemachine.go)
- [chasm/lib/activity/statemachine_test.go](chasm/lib/activity/statemachine_test.go)
- [chasm/lib/activity/validator.go](chasm/lib/activity/validator.go)
- [chasm/lib/activity/validator_test.go](chasm/lib/activity/validator_test.go)
- [common/metrics/activity.go](common/metrics/activity.go)
- [common/primitives/timestamp/duration.go](common/primitives/timestamp/duration.go)
- [common/primitives/timestamp/duration_test.go](common/primitives/timestamp/duration_test.go)
- [common/primitives/timestamp/time.go](common/primitives/timestamp/time.go)
- [common/retrypolicy/retry_policy.go](common/retrypolicy/retry_policy.go)
- [common/retrypolicy/retry_policy_test.go](common/retrypolicy/retry_policy_test.go)
- [service/history/api/pauseactivity/api.go](service/history/api/pauseactivity/api.go)
- [service/history/api/resetactivity/api.go](service/history/api/resetactivity/api.go)
- [service/history/api/unpauseactivity/api.go](service/history/api/unpauseactivity/api.go)
- [service/history/api/updateactivityoptions/api.go](service/history/api/updateactivityoptions/api.go)
- [service/history/api/updateactivityoptions/api_test.go](service/history/api/updateactivityoptions/api_test.go)
- [service/history/workflow/activity.go](service/history/workflow/activity.go)
- [service/history/workflow/activity_test.go](service/history/workflow/activity_test.go)
- [service/history/workflow/retry.go](service/history/workflow/retry.go)
- [service/history/workflow/retry_test.go](service/history/workflow/retry_test.go)
- [service/history/workflow/timer_sequence.go](service/history/workflow/timer_sequence.go)
- [service/history/workflow/timer_sequence_test.go](service/history/workflow/timer_sequence_test.go)
- [service/worker/batcher/activities_namespace_test.go](service/worker/batcher/activities_namespace_test.go)
- [tests/activity_api_batch_reset_test.go](tests/activity_api_batch_reset_test.go)
- [tests/activity_api_batch_unpause_test.go](tests/activity_api_batch_unpause_test.go)
- [tests/activity_api_batch_update_options_test.go](tests/activity_api_batch_update_options_test.go)
- [tests/activity_api_pause_test.go](tests/activity_api_pause_test.go)
- [tests/activity_api_reset_test.go](tests/activity_api_reset_test.go)
- [tests/activity_api_update_test.go](tests/activity_api_update_test.go)
- [tests/activity_driver.go](tests/activity_driver.go)
- [tests/activity_driver_test.go](tests/activity_driver_test.go)
- [tests/activity_metrics_parity_test.go](tests/activity_metrics_parity_test.go)
- [tests/activity_parity_test.go](tests/activity_parity_test.go)
- [tests/activity_standalone_driver.go](tests/activity_standalone_driver.go)
- [tests/activity_standalone_test.go](tests/activity_standalone_test.go)
- [tests/activity_test.go](tests/activity_test.go)
- [tests/activity_workflow_driver.go](tests/activity_workflow_driver.go)
- [tests/client_misc_test.go](tests/client_misc_test.go)

</details>



Standalone Activities (SAA) are a durable execution primitive built on the **CHASM** (Componentized Hierarchical State Machine) framework. Unlike traditional Temporal activities that must be spawned by a workflow, standalone activities can be initiated directly via gRPC, managed as top-level entities with their own `RunID`, and support features like completion callbacks, links, and lifecycle operations (pause, unpause, reset) independent of a workflow execution [chasm/lib/activity/activity.go:92-114]().

## Architecture and Component Lifecycle

The SAA system is implemented as a CHASM component. The `Activity` struct manages the persistence state, including visibility, attempt status, heartbeats, and request data [chasm/lib/activity/activity.go:94-114]().

### State Machine Transitions
The lifecycle of an activity attempt is defined by three primary timestamps:
1.  **Schedule Time**: When the activity enters the `SCHEDULED` state.
2.  **Dispatch Time**: When the activity task is due to be sent to the Matching service.
3.  **Start Time**: When a worker picks up the task and the activity enters the `STARTED` state [chasm/lib/activity/activity.go:1-9]().

### Activity State Machine
```mermaid
stateDiagram-v2
    [*] --> SCHEDULED : StartActivityExecution
    SCHEDULED --> STARTED : RecordActivityTaskStarted
    STARTED --> COMPLETED : RespondActivityTaskCompleted
    STARTED --> FAILED : RespondActivityTaskFailed
    STARTED --> SCHEDULED : Retry (Rescheduled)
    STARTED --> TIMED_OUT : Timeout Elapses
    STARTED --> CANCELED : RespondActivityTaskCanceled
    
    state "Attempt In Progress" as InProgress {
        STARTED
        CANCEL_REQUESTED
        PAUSE_REQUESTED
        RESET_REQUESTED
    }
```
*Sources: [chasm/lib/activity/activity.go:140-163](), [chasm/lib/activity/statemachine.go:39-202]()*

## gRPC Handlers and Data Flow

The `FrontendHandler` serves as the entry point for SAA operations. It validates requests, resolves namespace IDs, and forwards them to the CHASM-backed `ActivityService` [chasm/lib/activity/frontend.go:25-39]().

### Request Dispatch Flow
1.  **Frontend**: `StartActivityExecution` validates timeouts and retry policies [chasm/lib/activity/frontend.go:97-118]().
2.  **History (CHASM)**: `handler.StartActivityExecution` uses `chasm.StartExecution` to initialize the activity component [chasm/lib/activity/handler.go:64-112]().
3.  **Transition**: The activity enters `TransitionScheduled`, which adds a `ActivityDispatchTask` to the CHASM mutable context [chasm/lib/activity/statemachine.go:39-87]().
4.  **Matching**: The task is dispatched to the Matching service for worker pickup [chasm/lib/activity/activity.go:43]().

### Entity Mapping: Code to Logic
```mermaid
graph TD
    subgraph "Frontend Service"
        FEH[frontendHandler] -->|StartActivityExecution| H_SAA[ActivityServiceServer]
        FEH -->|DescribeActivityExecution| H_SAA
        FEH -->|PollActivityExecution| H_SAA
        FEH -->|RequestCancelActivityExecution| H_SAA
        FEH -->|TerminateActivityExecution| H_SAA
        FEH -->|PauseActivityExecution| H_SAA
        FEH -->|UnpauseActivityExecution| H_SAA
        FEH -->|ResetActivityExecution| H_SAA
        FEH -->|UpdateActivityExecutionOptions| H_SAA
    end

    subgraph "History Service (CHASM)"
        H_SAA[ActivityServiceServer] --> CHASM_SE[chasm.StartExecution]
        CHASM_SE --> NEW_ACT[NewStandaloneActivity]
        NEW_ACT --> ACT_TS[TransitionScheduled]
        ACT_TS --> CHASM_MC[chasm.MutableContext]
        CHASM_MC --> ACT_DT[ActivityDispatchTask]
        ACT_DT --> MATCHING[Matching Service]
        H_SAA --> CHASM_UC[chasm.UpdateComponent]
        CHASM_UC --> ACT_SM[Activity State Machine]
    end

    subgraph "Activity Component"
        ACT_SM[Activity State Machine]
        ACT_SM --> ACT_STATE[ActivityState (Protobuf)]
        ACT_STATE --> ACT_VIS[Visibility]
        ACT_STATE --> ACT_ATTEMPT[LastAttempt]
        ACT_STATE --> ACT_HB[LastHeartbeat]
        ACT_STATE --> ACT_REQ[RequestData]
        ACT_STATE --> ACT_OUTCOME[Outcome]
    end

    style FEH fill:#f9f,stroke:#333,stroke-width:2px
    style H_SAA fill:#bbf,stroke:#333,stroke-width:2px
    style CHASM_SE fill:#ccf,stroke:#333,stroke-width:2px
    style NEW_ACT fill:#ccf,stroke:#333,stroke-width:2px
    style ACT_TS fill:#ccf,stroke:#333,stroke-width:2px
    style CHASM_MC fill:#ccf,stroke:#333,stroke-width:2px
    style ACT_DT fill:#ccf,stroke:#333,stroke-width:2px
    style MATCHING fill:#cfc,stroke:#333,stroke-width:2px
    style CHASM_UC fill:#ccf,stroke:#333,stroke-width:2px
    style ACT_SM fill:#ffc,stroke:#333,stroke-width:2px
    style ACT_STATE fill:#ffc,stroke:#333,stroke-width:2px
    style ACT_VIS fill:#ffc,stroke:#333,stroke-width:2px
    style ACT_ATTEMPT fill:#ffc,stroke:#333,stroke-width:2px
    style ACT_HB fill:#ffc,stroke:#333,stroke-width:2px
    style ACT_REQ fill:#ffc,stroke:#333,stroke-width:2px
    style ACT_OUTCOME fill:#ffc,stroke:#333,stroke-width:2px
```
*Sources: [chasm/lib/activity/frontend.go:25-39](), [chasm/lib/activity/frontend.go:97-118](), [chasm/lib/activity/handler.go:64-112](), [chasm/lib/activity/statemachine.go:39-87](), [chasm/lib/activity/activity.go:94-114]()*

## Timeouts and Retry Policy

SAA maintains parity with workflow-embedded activities regarding timeout handling and retry logic [tests/activity_parity_test.go:3-5]().

### Timeout Types
-   **ScheduleToStart**: Time between dispatch and worker pickup [chasm/lib/activity/activity.go:11-14]().
-   **StartToClose**: Maximum duration for a single attempt [chasm/lib/activity/statemachine.go:164-166]().
-   **Heartbeat**: Maximum time between worker heartbeats [chasm/lib/activity/statemachine.go:168-177]().
-   **ScheduleToClose**: Total time allowed for all attempts [chasm/lib/activity/statemachine.go:66-74]().

### Retry Mechanism
When an activity fails or times out, the `TransitionRescheduled` logic calculates the next retry interval based on the `RetryPolicy` [chasm/lib/activity/statemachine.go:98-132](). If a failure is marked as non-retryable (e.g., via `NonRetryableErrorTypes`), the activity transitions directly to a terminal state [tests/activity_parity_test.go:62-96](). The `workflow.getBackoffInterval` function is used to determine the backoff duration and retry state for both workflow activities and standalone activities [service/history/workflow/retry.go:39-52]().

*Sources: [chasm/lib/activity/activity.go:1-14](), [chasm/lib/activity/statemachine.go:164-177](), [tests/activity_parity_test.go:62-96](), [service/history/workflow/retry.go:39-52]()*

## Operations: Pause, Unpause, and Reset

SAA supports explicit operator commands that allow fine-grained control over execution:

| Operation | Effect | Code Reference |
| :--- | :--- | :--- |
| **Pause** | Moves activity to `PAUSED` state; no new tasks are dispatched to Matching. | [chasm/lib/activity/frontend.go:34]() |
| **Unpause** | Resumes dispatching by triggering a new `ActivityDispatchTask`. | [chasm/lib/activity/frontend.go:35]() |
| **Reset** | Clears the current attempt state and reschedules the activity from attempt 1. | [chasm/lib/activity/frontend.go:36]() |

These operations are exposed via the `FrontendHandler` and are implemented as CHASM transitions within the `Activity` state machine. For example, `TransitionPaused` and `TransitionUnpaused` handle the state changes for pausing and unpausing an activity [chasm/lib/activity/statemachine.go:203-220](). The `TransitionReset` handles resetting the activity [chasm/lib/activity/statemachine.go:222-230]().

*Sources: [chasm/lib/activity/frontend.go:34-36](), [chasm/lib/activity/handler.go:33-58](), [chasm/lib/activity/statemachine.go:203-230]()*

## Search Attributes and Visibility

Standalone activities integrate with Temporal Visibility. Every SAA execution automatically includes:
-   `ActivityType`: The type of the activity [chasm/lib/activity/activity.go:80]().
-   `ExecutionStatus`: The current state (Running, Completed, etc.) [chasm/lib/activity/activity.go:81]().
-   `ExecutionTime`: The time the activity is scheduled to run, accounting for `StartDelay` [chasm/lib/activity/activity_test.go:102-143]().

The `WorkflowType` tag for SAA is internally set to `__temporal_standalone_activity__` to ensure consistent metric labeling [chasm/lib/activity/activity.go:68-71]().

*Sources: [chasm/lib/activity/activity.go:68-81](), [chasm/lib/activity/activity_test.go:102-143]()*

---

# Page: Development and Operations

# Development and Operations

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
- [tests/mixedbrain/go.mod](tests/mixedbrain/go.mod)
- [tests/mixedbrain/go.sum](tests/mixedbrain/go.sum)
- [tools/elasticsearch/handler_test.go](tools/elasticsearch/handler_test.go)

</details>



This page provides a high-level overview of the Temporal server development toolchain, build processes, deployment configurations, and testing infrastructure. It serves as a roadmap for contributors and operators to understand how the system is built, validated, and managed.

---

## Development Toolchain

The Temporal server development environment is centered around the Go toolchain and a robust `Makefile` that orchestrates build, lint, and generation tasks.

### Build System
The `Makefile` is the primary entry point for all development operations. It manages tool installation, binary compilation, and test execution.

| Target | Description |
|---|---|
| `make install` | Performs a full build, including tool installation and binary compilation. [Makefile:3]() |
| `make bins` | Rebuilds all server and tool binaries (used by Dockerfile). [Makefile:6]() |
| `make start` | Starts the Temporal server locally using SQLite as an in-memory database. [CONTRIBUTING.md:131]() |
| `make start-dependencies` | Launches external dependencies (UI, DBs, Metrics) via `docker compose`. [CONTRIBUTING.md:32-34]() |

### Code Generation
The project relies on a complex protobuf and code generation pipeline. This includes generating gRPC service definitions, internal state machine wrappers, and logging tags. The repository requires the Protocol buffers compiler (`protoc`) for any changes to `.proto` files. [CONTRIBUTING.md:14-16](). Code generation is triggered via `make proto`, which runs `lint-protos`, `lint-api`, `protoc`, and `proto-codegen`. [Makefile:27]()

For details, see [Build System and Code Generation](#9.1).

---

## Configuration and Deployment

Temporal is designed to be highly configurable, supporting multiple persistence backends and flexible deployment topologies.

### Local Development
Developers can start a dev server using the Temporal CLI (`temporal server start-dev`) [README.md:38-40]() or use the repository's `Makefile` to run specific configurations like Cassandra with Elasticsearch [CONTRIBUTING.md:139-140](). The server utilizes SQLite as an in-memory database by default for ease of local setup. [CONTRIBUTING.md:28-30]()

### Infrastructure for Deployment
Deployment is supported via Docker and `docker-compose`. The repository provides `develop/github/docker-compose.yml` which defines services for Cassandra, MySQL, PostgreSQL, Elasticsearch, and OpenSearch to facilitate consistent environments across development and CI. [develop/github/docker-compose.yml:6-109]()

For details, see [Configuration and Deployment](#9.2).

---

## Testing Strategy

The repository employs a multi-tiered testing strategy to ensure platform reliability and durability, heavily integrated with GitHub Actions for CI.

### Test Categories
Tests are categorized based on their scope and dependencies:

*   **Unit Tests**: Focused on individual logic components with no dependencies other than the test target and mocks. [CONTRIBUTING.md:75](). These are filtered to exclude functional and persistence test roots. [Makefile:131]()
*   **Integration Tests**: Validate the interaction between the server and persistence backends. [CONTRIBUTING.md:76](). Located in `common/persistence/tests` and `tools/tests`. [Makefile:126-127]()
*   **Functional Tests**: End-to-end tests covering full platform functionality, located in the `./tests` directory. [CONTRIBUTING.md:77-78]()

### CI and Test Runner
Temporal uses `gotestsum` to manage test execution and report generation. [Makefile:191-193](). The CI pipeline in `.github/workflows/run-tests.yml` shards tests and runs them against a matrix of databases (e.g., `postgres12`, `mysql8`, `cass_es`). [.github/workflows/run-tests.yml:113-151]()

**Test Execution Flow:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Developer submits PR"]
        F["CI identifies changes"]
    end
    subgraph "Code Entity Space"
        B["gotestsum"]
        C["Makefile functional-test-coverage"]
        D["run-tests.yml"]
        E["junit-report"]
    end
    A --> D
    D --> F
    F -- "persistence changes" --> C
    C --> B
    B --> E
```
Sources: [.github/workflows/run-tests.yml:87-93](), [Makefile:142-143](), [Makefile:191-193]()

For details, see [Testing Strategy](#9.3).

---

## Operational Tools

Temporal includes a suite of CLI tools for managing the server lifecycle and debugging production issues.

### Schema and Index Management
*   **`temporal-cassandra-tool`**: Used for Cassandra keyspace creation and schema migrations. [Makefile:6]()
*   **`temporal-sql-tool`**: Agnostic tool for SQL operations (MySQL, PostgreSQL), supporting schema setup and updates. [Makefile:6](), [CONTRIBUTING.md:151-157]()
*   **`temporal-elasticsearch-tool`**: Manages indices for visibility data. [Makefile:6]()

### Debugging and DLQ
*   **`tdbg`**: The primary operational tool for debugging and managing the Dead Letter Queue (DLQ). [Makefile:6](). It allows developers to inspect internal protobuf state and manage replication tasks.
*   **CLI Interactions**: The Temporal CLI provides the standard operator interface for namespace and workflow management. [README.md:53-57]()

**Operational Tooling Association:**
```mermaid
graph LR
    subgraph "Operations"
        M["Schema Migration"]
        D["DLQ Management"]
        I["Service Interaction"]
    end
    subgraph "Code Entities"
        T1["temporal-sql-tool"]
        T2["temporal-cassandra-tool"]
        T3["tdbg"]
        WH["WorkflowHandler"]
        API["WorkflowServiceServer"]
    end
    M --> T1
    M --> T2
    D --> T3
    I --> WH
    WH -- "implements" --> API
```
Sources: [Makefile:6](), [CONTRIBUTING.md:151-159](), [go.mod:69]()

For details, see [Operational Tools](#9.4).

---

# Page: Build System and Code Generation

# Build System and Code Generation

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
- [api/errordetails/v1/message.go-helpers.pb.go](api/errordetails/v1/message.go-helpers.pb.go)
- [api/errordetails/v1/message.pb.go](api/errordetails/v1/message.pb.go)
- [api/historyservice/v1/request_response.go-helpers.pb.go](api/historyservice/v1/request_response.go-helpers.pb.go)
- [api/historyservice/v1/service.pb.go](api/historyservice/v1/service.pb.go)
- [api/historyservice/v1/service_grpc.pb.go](api/historyservice/v1/service_grpc.pb.go)
- [api/historyservicemock/v1/service.pb.mock.go](api/historyservicemock/v1/service.pb.mock.go)
- [api/historyservicemock/v1/service_grpc.pb.mock.go](api/historyservicemock/v1/service_grpc.pb.mock.go)
- [api/persistence/v1/tasks.pb.go](api/persistence/v1/tasks.pb.go)
- [api/taskqueue/v1/message.go-helpers.pb.go](api/taskqueue/v1/message.go-helpers.pb.go)
- [api/taskqueue/v1/message.pb.go](api/taskqueue/v1/message.pb.go)
- [client/history/client_gen.go](client/history/client_gen.go)
- [client/history/metric_client_gen.go](client/history/metric_client_gen.go)
- [client/history/retryable_client_gen.go](client/history/retryable_client_gen.go)
- [client/matching/README.md](client/matching/README.md)
- [client/matching/partition_cache.go](client/matching/partition_cache.go)
- [client/matching/partition_cache_test.go](client/matching/partition_cache_test.go)
- [cmd/tools/elasticsearch/main.go](cmd/tools/elasticsearch/main.go)
- [cmd/tools/genrpcwrappers/main.go](cmd/tools/genrpcwrappers/main.go)
- [common/metrics/runtime.go](common/metrics/runtime.go)
- [common/serviceerror/convert.go](common/serviceerror/convert.go)
- [common/testing/mocksdk/client_mock.go](common/testing/mocksdk/client_mock.go)
- [common/testing/mocksdk/generate.go](common/testing/mocksdk/generate.go)
- [common/testing/mocksdk/generate.sh](common/testing/mocksdk/generate.sh)
- [common/testing/mocksdk/worker_mock.go](common/testing/mocksdk/worker_mock.go)
- [common/testing/mocksdk/workflowrun_mock.go](common/testing/mocksdk/workflowrun_mock.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [proto/internal/temporal/server/api/errordetails/v1/message.proto](proto/internal/temporal/server/api/errordetails/v1/message.proto)
- [proto/internal/temporal/server/api/historyservice/v1/service.proto](proto/internal/temporal/server/api/historyservice/v1/service.proto)
- [proto/internal/temporal/server/api/persistence/v1/tasks.proto](proto/internal/temporal/server/api/persistence/v1/tasks.proto)
- [proto/internal/temporal/server/api/taskqueue/v1/message.proto](proto/internal/temporal/server/api/taskqueue/v1/message.proto)
- [service/frontend/namespace_handler.go](service/frontend/namespace_handler.go)
- [service/frontend/namespace_handler_test.go](service/frontend/namespace_handler_test.go)
- [service/history/configs/quotas.go](service/history/configs/quotas.go)
- [tests/mixedbrain/go.mod](tests/mixedbrain/go.mod)
- [tests/mixedbrain/go.sum](tests/mixedbrain/go.sum)
- [tools/elasticsearch/handler_test.go](tools/elasticsearch/handler_test.go)

</details>



## Purpose and Scope

This page documents the `Makefile`-based build system, Protocol Buffer code generation pipeline, binary build targets, and the `go.mod` dependency structure for the Temporal server. It explains how the repository transforms Protocol Buffer definitions and Go source into functional service binaries.

For deployment configuration (Docker, YAML config files), see page 9.2. For test execution infrastructure, see page 9.3. For runtime dynamic configuration, see page 7.1.

---

## Build System Overview

The Temporal server uses a `Makefile`-based build system that orchestrates compilation, code generation, testing, and quality checks. The build system is defined in [Makefile:1-813]() and provides consistent tooling across development, CI/CD, and production environments.

### Primary Makefile Targets

| Target | Purpose |
|--------|---------|
| `install` | Install all tools and build binaries [Makefile:3-3](). |
| `bins` | Rebuild all binary artifacts (used by `Dockerfile`) [Makefile:6-6](). |
| `all` | Clean, regenerate protos, build binaries, check, test [Makefile:9-9](). |
| `proto` | Lint and recompile all proto files [Makefile:27-27](). |
| `clean` | Delete all build artifacts [Makefile:24-24](). |
| `ci-build-misc` | CI pipeline: proto, go-generate, buf-breaking, linting, format checks [Makefile:12-21](). |

Sources: [Makefile:1-30]()

### Build Configuration Variables

The build system supports variables to control compilation behavior:

| Variable | Default | Description |
|----------|---------|-------------|
| `GOOS` | `$(shell go env GOOS)` | Target operating system [Makefile:33-33](). |
| `GOARCH` | `$(shell go env GOARCH)` | Target architecture [Makefile:34-34](). |
| `CGO_ENABLED` | `0` | CGO disabled by default [Makefile:37-37](). |
| `BUILD_TAG` | - | Additional build tags [Makefile:50-50](). |
| `ALL_BUILD_TAGS` | `disable_grpc_modules,$(BUILD_TAG)` | Combined build tags [Makefile:50-50](). |
| `ALL_TEST_TAGS` | `$(ALL_BUILD_TAGS),test_dep,$(TEST_TAG)` | Test-specific build tags [Makefile:51-51](). |

The `disable_grpc_modules` tag excludes gRPC dependencies from `cloud.google.com/go/storage`, reducing binary size by 16MB since only the REST client (`storage.NewClient`) is utilized [Makefile:47-50]().

Sources: [Makefile:32-53]()

---

## Binary Build Targets

Each binary maps to a `./cmd/` entry point. The `bins` target compiles the core server and operational tools:

| Binary | Entry Point | Purpose |
|--------|------------|---------|
| `temporal-server` | `./cmd/server` | Main Temporal server [Makefile:341-344](). |
| `temporal-cassandra-tool` | `./cmd/tools/cassandra` | Cassandra schema management [Makefile:346-349](). |
| `temporal-sql-tool` | `./cmd/tools/sql` | SQL schema management [Makefile:351-354](). |
| `temporal-elasticsearch-tool` | `./cmd/tools/elasticsearch` | Elasticsearch index management [Makefile:356-359](). |
| `tdbg` | `./cmd/tools/tdbg` | Debugging CLI [Makefile:361-364](). |

**Binary dependency diagram:**

```mermaid
graph TB
  make_bins["make bins [Makefile:6]"]
  make_bins --> temporal_server["temporal-server\n./cmd/server [Makefile:341]"]
  make_bins --> cassandra_tool["temporal-cassandra-tool\n./cmd/tools/cassandra [Makefile:346]"]
  make_bins --> sql_tool["temporal-sql-tool\n./cmd/tools/sql [Makefile:351]"]
  make_bins --> es_tool["temporal-elasticsearch-tool\n./cmd/tools/elasticsearch [Makefile:356]"]
  make_bins --> tdbg["tdbg\n./cmd/tools/tdbg [Makefile:361]"]
```

All binaries are compiled with `CGO_ENABLED=0` by default and include the `BUILD_TAG_FLAG` (`-tags disable_grpc_modules`) [Makefile:37-52]().

Sources: [Makefile:6-7](), [Makefile:341-373]()

---

## Dependency Management

### Go Module Structure

The project's Go module is defined in [go.mod:1-93]() with module path `go.temporal.io/server`. It requires Go version `1.27.0` [go.mod:3-3](). The repository also contains sub-modules for testing, such as `go.temporal.io/server/tests/mixedbrain`, which uses a `replace` directive to point back to the root server module [tests/mixedbrain/go.mod:1-34]().

Key direct dependencies by category:

| Category | Dependency | Version |
|----------|-----------|---------|
| **API & SDK** | `go.temporal.io/api` | v1.63.6-0.20260909222256-20151aa90480 [go.mod:73-73]() |
| **API & SDK** | `go.temporal.io/sdk` | v1.48.0 [go.mod:75-75]() |
| **gRPC** | `google.golang.org/grpc` | v1.83.2 [go.mod:88-88]() |
| **gRPC** | `google.golang.org/protobuf` | v1.36.11 [go.mod:89-89]() |
| **Cassandra** | `github.com/gocql/gocql` | v1.7.0 [go.mod:29-29]() |
| **MySQL** | `github.com/go-sql-driver/mysql` | v1.9.3 [go.mod:28-28]() |
| **PostgreSQL** | `github.com/jackc/pgx/v5` | v5.10.0 [go.mod:36-36]() |
| **SQLite** | `modernc.org/sqlite` | v1.51.0 [go.mod:92-92]() |
| **Dependency Injection** | `go.uber.org/fx` | v1.24.0 [go.mod:76-76]() |
| **Logging** | `go.uber.org/zap` | v1.27.1 [go.mod:80-80]() |
| **Metrics** | `github.com/uber-go/tally/v4` | v4.1.17 [go.mod:56-56]() |
| **Mocking** | `go.uber.org/mock` | v0.6.0 [go.mod:78-78]() |
| **Elasticsearch** | `github.com/olivere/elastic/v7` | v7.0.32 [go.mod:45-45]() |
| **Nexus** | `github.com/nexus-rpc/sdk-go` | v0.7.0 [go.mod:43-43]() |

**Dependency structure diagram:**

```mermaid
graph TB
  temporal_server["go.temporal.io/server [go.mod:1]"]

  subgraph "Temporal_Protocol"
    api["go.temporal.io/api [go.mod:73]"]
    sdk["go.temporal.io/sdk [go.mod:75]"]
    grpc["google.golang.org/grpc [go.mod:88]"]
    proto["google.golang.org/protobuf [go.mod:89]"]
    nexus["github.com/nexus-rpc/sdk-go [go.mod:43]"]
  end

  subgraph "Persistence_Drivers"
    gocql["github.com/gocql/gocql [go.mod:29]"]
    mysql["github.com/go-sql-driver/mysql [go.mod:28]"]
    pgx["github.com/jackc/pgx/v5 [go.mod:36]"]
    sqlite["modernc.org/sqlite [go.mod:92]"]
    elastic["github.com/olivere/elastic/v7 [go.mod:45]"]
  end

  subgraph "Infrastructure"
    fx["go.uber.org/fx [go.mod:76]"]
    zap["go.uber.org/zap [go.mod:80]"]
    tally["github.com/uber-go/tally/v4 [go.mod:56]"]
    mock["go.uber.org/mock [go.mod:78]"]
  end

  temporal_server --> api
  temporal_server --> sdk
  temporal_server --> grpc
  temporal_server --> proto
  temporal_server --> nexus
  temporal_server --> gocql
  temporal_server --> mysql
  temporal_server --> pgx
  temporal_server --> sqlite
  temporal_server --> elastic
  temporal_server --> fx
  temporal_server --> zap
  temporal_server --> tally
  temporal_server --> mock
```

Sources: [go.mod:1-93](), [tests/mixedbrain/go.mod:1-34]()

### Retracted Versions

The `go.mod` file explicitly retracts versions `v1.30.0`, `v1.26.1`, and `v1.26.0` due to accidental or erroneous releases [go.mod:5-9]().

### Updating Dependencies

To update the Temporal API dependency to the latest `master`:

```bash
make update-go-api
```

This runs `go get -u go.temporal.io/api@master` [Makefile:337-339]().

Sources: [Makefile:337-339]()

---

## Code Generation System

The build system includes multiple code generation pipelines for Protocol Buffers, RPC wrappers, mocks, and helper types.

### Protocol Buffer Generation Pipeline

Proto generation is a multi-stage process driven by the `proto` Makefile target:

```bash
make proto   # runs: lint-protos lint-api protoc proto-codegen [Makefile:27]
```

**Proto generation pipeline:**

```mermaid
graph TD
  internal_protos["proto/internal/*.proto [Makefile:104]"]
  chasm_protos["chasm/lib/*.proto [Makefile:105]"]
  getproto["cmd/tools/getproto/run.sh [Makefile:303]"]
  api_binpb["proto/api.binpb [Makefile:107]"]
  protoc_internal["protoc\n--descriptor_set_in=api.binpb [Makefile:307]"]
  internal_binpb["proto/image.bin [Makefile:110]"]
  protoc_chasm["protoc\n--descriptor_set_in=api.binpb:image.bin [Makefile:311]"]
  chasm_binpb["proto/chasm.bin [Makefile:111]"]
  protogen["cmd/tools/protogen [Makefile:315]"]
  go_structs["api/*.pb.go"]
  grpc_services["*_grpc.pb.go"]
  helpers["*_helpers.pb.go"]
  chasm_code["*_chasm.pb.go"]

  internal_protos --> getproto
  getproto --> api_binpb
  api_binpb --> protoc_internal
  internal_protos --> protoc_internal
  protoc_internal --> internal_binpb
  internal_binpb --> protoc_chasm
  chasm_protos --> protoc_chasm
  protoc_chasm --> chasm_binpb
  api_binpb --> protogen
  internal_binpb --> protogen
  protogen --> go_structs
  protogen --> grpc_services
  protogen --> helpers
  protogen --> chasm_code
```

**Stages:**

1. **API Binary Descriptor**: `cmd/tools/getproto/run.sh` fetches external proto dependencies (from `go.temporal.io/api`) and writes `proto/api.binpb` [Makefile:302-304]().
2. **Internal Binary Descriptor**: `protoc` compiles `proto/internal/*.proto` with `api.binpb` as descriptor input, writing `proto/image.bin` [Makefile:306-308]().
3. **CHASM Binary Descriptor**: `protoc` compiles `chasm/lib/*.proto` with both descriptors, writing `proto/chasm.bin` [Makefile:310-312]().
4. **Go Code Generation**: `cmd/tools/protogen` is invoked with all descriptor files and plugin binaries to generate Go code into the `api/` directory [Makefile:314-327]().

Sources: [Makefile:101-113](), [Makefile:301-327]()

### Protoc Plugin Tools

Each plugin is version-pinned and installed to `.bin/`:

| Tool | Version | Source | Purpose |
|------|---------|--------|---------|
| `protoc-gen-go` | v1.36.10 | `google.golang.org/protobuf/cmd/protoc-gen-go` | Generate Go structs from proto messages [Makefile:261-263](). |
| `protoc-gen-go-grpc` | v1.3.0 | `google.golang.org/grpc/cmd/protoc-gen-go-grpc` | Generate gRPC service stubs [Makefile:265-267](). |
| `protoc-gen-go-helpers` | `$(GO_API_VER)` | `go.temporal.io/api/cmd/protoc-gen-go-helpers` | Temporal-specific helper methods [Makefile:269-271](). |
| `protoc-gen-go-chasm` | local build | `./cmd/tools/protoc-gen-go-chasm` | CHASM component code generation [Makefile:281-282](). |
| `protogen` | `$(GO_API_VER)` | `go.temporal.io/api/cmd/protogen` | Orchestrates all protoc plugins [Makefile:273-275](). |
| `buf` | v1.6.0 | `github.com/bufbuild/buf/cmd/buf` | Proto linting and breaking change detection [Makefile:196-198](). |

Sources: [Makefile:196-282]()

### RPC Wrapper Code Generation (`proto-codegen`)

The `proto-codegen` target generates additional Go code beyond the proto stubs [Makefile:329-335](). This runs `go generate` passes, notably using the `genrpcwrappers` tool [client/history/client_gen.go:1-1]().

| Pass | Invocation | Output Examples |
|------|-----------|--------|
| Service client wrappers | `go generate -run genrpcwrappers ./client/...` | `client/history/client_gen.go` [client/history/client_gen.go:1-11](), `metric_client_gen.go`, `retryable_client_gen.go`. |
| Server log-tag interceptors | `go generate ./common/rpc/interceptor/logtags/...` | `workflow_service_server_gen.go` (extracts workflow/run IDs from requests for structured logging). |
| Search attribute helpers | `go generate -run gensearchattributehelpers ./common/searchattribute/...` | Type-safe search attribute access helpers [Makefile:335-335](). |
| Mock generation | `go generate ./common/testing/mocksdk/...` | `common/testing/mocksdk/client_mock.go` [common/testing/mocksdk/client_mock.go:1-11](), `workflowrun_mock.go`, `worker_mock.go`. |

The `client_gen.go` files provide standardized implementations for routing requests to specific shards, such as `AddTasks` routing via `request.GetShardId()` [client/history/client_gen.go:13-31]().

Sources: [Makefile:329-335](), [client/history/client_gen.go:1-31](), [common/testing/mocksdk/generate.go:1-1](), [common/testing/mocksdk/client_mock.go:1-11]()

---

## Local Tool Management

### Tool Installation Strategy

All tools are installed to the `.bin/` directory (`LOCALBIN`) with version-encoded filenames [Makefile:79-82](). The `.stamp/` directory (`STAMPDIR`) tracks installed versions to skip redundant reinstalls [Makefile:80-82]().

**Tool lifecycle:**

```mermaid
graph LR
  target["Makefile target\nrequires .bin/tool-vX.Y.Z [Makefile:79]"]
  check["file exists?"]
  skip["skip: already installed"]
  install["go install pkg@vX.Y.Z\ninto tmpdir, mv to .bin/tool-vX.Y.Z [Makefile:283]"]
  stamp["touch .stamp/tool-vX.Y.Z [Makefile:297]"]

  target --> check
  check -- "yes" --> skip
  check -- "no" --> install
  install --> stamp
```

`PATH` is prepended with `$(ROOT)/.bin` so version-specific binaries shadow any system-installed equivalents [Makefile:82-82]().

Sources: [Makefile:78-83](), [Makefile:283-298]()

---

## Quality Checks and Linting

### Linting Targets

| Target | Tool | What it checks |
|--------|------|---------------|
| `lint-code` | `golangci-lint`, `errortype` | Go code quality and style [Makefile:386-391](). |
| `lint-api` | `api-linter` | Public proto API design (Google AIP) [Makefile:397-399](). |
| `lint-protos` | `buf` | Proto file style and structure [Makefile:401-404](). |
| `shell-check` | `shellcheck` | Shell script correctness [Makefile:446-448](). |

The project enforces specific linting rules via `.github/.golangci.yml`. For example, it forbids the use of `time.Sleep` in favor of `await.Require` or `s.Await` [ .github/workflows/linters.yml:1-1](), and enforces specific aliases for proto packages to avoid naming conflicts [ .github/workflows/linters.yml:1-1]().

Sources: [Makefile:381-457](), [.github/workflows/linters.yml:1-1]()

### Breaking Change Detection

```bash
make buf-breaking
```

Uses `buf` to compare proto definitions against the `main` branch via `develop/buf-breaking.sh` [Makefile:441-444]().

Sources: [Makefile:441-444]()

---

## CI/CD Integration

### CI Build Target

```bash
make ci-build-misc
```

This target runs all necessary checks for continuous integration [Makefile:12-21]():

1. `print-go-version` - Display Go version for debugging [Makefile:161-162]().
2. `clean-tools` - Remove `.bin` and `.stamp` directories [Makefile:164-167]().
3. `proto` - Regenerate all proto code (lint + protoc + codegen) [Makefile:27-27]().
4. `go-generate` - Run `go generate` for mocks and generated code [Makefile:422-425]().
5. `buf-breaking` - Check for proto breaking changes [Makefile:441-444]().
6. `shell-check` - Validate shell scripts with shellcheck [Makefile:446-448]().
7. `goimports` - Format Go imports [Makefile:427-429]().
8. `gomodtidy` - Run `go mod tidy` to clean dependencies [Makefile:431-433]().
9. `ensure-no-changes` - Verify no uncommitted changes remain [Makefile:450-457]().

Sources: [Makefile:12-21]()

### Test Configuration

The test timeout is set to 35 minutes [Makefile:59-59](). The build system supports a race detector via `TEST_RACE_FLAG` and test shuffling via `TEST_SHUFFLE_FLAG` [Makefile:66-68](). Specific build tags like `test_dep` are required for tests that use internal hooks [CONTRIBUTING.md:79-80]().

```makefile
# Common test args used in the various test suite targets.
COMPILED_TEST_ARGS := -timeout=$(TEST_TIMEOUT) \
		     $(if $(filter 1 on y yes t true, $(TEST_RACE_FLAG)),-race,) \
		     $(if $(filter 1 on y yes t true, $(TEST_SHUFFLE_FLAG)),-shuffle on,) \
		     $(TEST_PARALLEL_FLAGS) \
		     $(TEST_ARGS) \
		     $(TEST_TAG_FLAG)
```

Sources: [Makefile:55-76](), [CONTRIBUTING.md:79-80]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-binaries/action.yml](.github/actions/build-binaries/action.yml)
- [.github/actions/build-docker-images/action.yml](.github/actions/build-docker-images/action.yml)
- [.github/actions/build-docker-images/scripts/.gitignore](.github/actions/build-docker-images/scripts/.gitignore)
- [.github/actions/build-docker-images/scripts/main.go](.github/actions/build-docker-images/scripts/main.go)
- [.github/actions/build-docker-images/scripts/main_test.go](.github/actions/build-docker-images/scripts/main_test.go)
- [.github/workflows/build-and-publish.yml](.github/workflows/build-and-publish.yml)
- [.github/workflows/docker-build-manual.yml](.github/workflows/docker-build-manual.yml)
- [.github/workflows/features-integration.yml](.github/workflows/features-integration.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [common/config/config.go](common/config/config.go)
- [common/config/persistence.go](common/config/persistence.go)
- [common/resource/fx.go](common/resource/fx.go)
- [common/rpc.go](common/rpc.go)
- [common/rpc/grpc.go](common/rpc/grpc.go)
- [common/rpc/rpc.go](common/rpc/rpc.go)
- [common/rpc/test/http_test.go](common/rpc/test/http_test.go)
- [common/rpc/test/rpc_common_test.go](common/rpc/test/rpc_common_test.go)
- [common/rpc/test/rpc_localstore_tls_test.go](common/rpc/test/rpc_localstore_tls_test.go)
- [common/telemetry/env.go](common/telemetry/env.go)
- [config/development.yaml](config/development.yaml)
- [develop/docker-compose/docker-compose.cdc.darwin.yml](develop/docker-compose/docker-compose.cdc.darwin.yml)
- [develop/docker-compose/docker-compose.cdc.linux.yml](develop/docker-compose/docker-compose.cdc.linux.yml)
- [develop/docker-compose/docker-compose.cdc.yml](develop/docker-compose/docker-compose.cdc.yml)
- [develop/docker-compose/docker-compose.darwin.yml](develop/docker-compose/docker-compose.darwin.yml)
- [develop/docker-compose/docker-compose.linux.yml](develop/docker-compose/docker-compose.linux.yml)
- [develop/docker-compose/docker-compose.windows.yml](develop/docker-compose/docker-compose.windows.yml)
- [develop/docker-compose/docker-compose.yml](develop/docker-compose/docker-compose.yml)
- [develop/docker-compose/grafana/provisioning/datasources/prometheus.yml](develop/docker-compose/grafana/provisioning/datasources/prometheus.yml)
- [develop/docker-compose/grafana/provisioning/tempo/tempo.yaml](develop/docker-compose/grafana/provisioning/tempo/tempo.yaml)
- [develop/docker-compose/prometheus-darwin/prometheus.yml](develop/docker-compose/prometheus-darwin/prometheus.yml)
- [develop/docker-compose/prometheus-linux/prometheus.yml](develop/docker-compose/prometheus-linux/prometheus.yml)
- [docker/config_template.yaml](docker/config_template.yaml)
- [docker/docker-bake.hcl](docker/docker-bake.hcl)
- [docker/targets/admin-tools.Dockerfile](docker/targets/admin-tools.Dockerfile)
- [docker/targets/server.Dockerfile](docker/targets/server.Dockerfile)
- [service/history/api/pauseworkflow/api.go](service/history/api/pauseworkflow/api.go)
- [tests/pause_workflow_execution_test.go](tests/pause_workflow_execution_test.go)

</details>





This page covers the static server configuration model, the YAML configuration file format, Docker deployment via environment-variable-driven templates, service port layout, and TLS configuration. For dynamic (runtime-adjustable) configuration settings, see **7.1 Dynamic Configuration**. For the gRPC and HTTP infrastructure that consumes the RPC configuration, see **7.4 RPC Infrastructure and Interceptors**. For persistence backend specifics, see **6.2 Database Implementations**.

---

## Configuration Model

The top-level configuration is represented by the `Config` struct in [common/config/config.go:30-56](). All services in a deployment share a single YAML file that is deserialized into this struct at startup.

**Top-level `Config` fields:**

| Field | YAML key | Type | Purpose |
|---|---|---|---|
| `Global` | `global` | `Global` | Membership, pprof, TLS, metrics, authorization |
| `Persistence` | `persistence` | `Persistence` | Datastore backends and shard count |
| `Log` | `log` | `log.Config` | Log level and stdout/file output |
| `ClusterMetadata` | `clusterMetadata` | `*cluster.Config` | Cluster names and failover versioning |
| `DCRedirectionPolicy` | `dcRedirectionPolicy` | `DCRedirectionPolicy` | Frontend cross-DC redirect policy |
| `Services` | `services` | `map[string]Service` | Per-service RPC port config |
| `Archival` | `archival` | `Archival` | History and visibility archival settings |
| `PublicClient` | `publicClient` | `PublicClient` | How internal services connect to frontend |
| `DynamicConfigClient` | `dynamicConfigClient` | `*FileBasedClientConfig` | File path and poll interval for dynamic config |
| `NamespaceDefaults` | `namespaceDefaults` | `NamespaceDefaults` | Default archival state per namespace |
| `ExporterConfig` | `otel` | `telemetry.ExportConfig` | OpenTelemetry exporter config |
| `Visibility` | `visibility` | `Visibility` | Custom search attribute pre-allocation |

Sources: [common/config/config.go:30-56]()

---

## Configuration File Structure

**Annotated structure diagram:**

```mermaid
graph TD
    root["config.yaml"]

    root --> log["log:\n  stdout, level"]
    root --> persistence["persistence:\n  numHistoryShards\n  defaultStore\n  visibilityStore\n  datastores: {}"]
    root --> global["global:\n  membership\n  pprof\n  tls\n  metrics\n  authorization"]
    root --> services["services:\n  frontend / matching\n  history / worker\n  internal-frontend"]
    root --> clusterMetadata["clusterMetadata:\n  enableGlobalNamespace\n  currentClusterName\n  clusterInformation"]
    root --> dcRedirectionPolicy["dcRedirectionPolicy:\n  policy"]
    root --> archival["archival:\n  history / visibility\n  provider: filestore/s3/gstorage"]
    root --> namespaceDefaults["namespaceDefaults:\n  archival.history\n  archival.visibility"]
    root --> dynamicConfigClient["dynamicConfigClient:\n  filepath\n  pollInterval"]
    root --> publicClient["publicClient:\n  hostPort\n  forceTLSConfig"]

    persistence --> datastores["datastores:\n  cassandra / sql / elasticsearch\n  customDatastore"]
    global --> tls["tls:\n  internode (server+client)\n  frontend (server+client)\n  systemWorker\n  remoteClusters\n  expirationChecks\n  refreshInterval"]
    global --> metrics_sub["metrics:\n  statsd / prometheus"]
    global --> auth["authorization:\n  jwtKeyProvider\n  authorizer\n  claimMapper"]
    services --> svc["Service:\n  rpc:\n    grpcPort\n    membershipPort\n    bindOnIP / bindOnLocalHost\n    httpPort\n    keepAliveServerConfig\n    clientConnectionConfig"]
```

Sources: [common/config/config.go:28-56](), [docker/config_template.yaml:2-15]()

---

## Persistence Configuration

The `Persistence` struct [common/config/config.go:257-271]() names the active stores and maps store names to `DataStore` entries.

```yaml
persistence:
  numHistoryShards: 512       # Must match the value used at schema creation time
  defaultStore: default       # Key into datastores map
  visibilityStore: es-visibility
  datastores:
    default:
      cassandra: { ... }
    es-visibility:
      elasticsearch: { ... }
```

Each `DataStore` [common/config/config.go:274-285]() contains **exactly one** of: `cassandra`, `sql`, `elasticsearch`, or `customDatastore`. Validation logic ensures that at least one backend is defined [common/config/persistence.go:170-175]().

**Supported backends:**

| Backend | YAML key | Config struct | Notes |
|---|---|---|---|
| Apache Cassandra | `cassandra` | `Cassandra` | `hosts`, `keyspace`, `port`, TLS |
| MySQL 8 | `sql` (pluginName: `mysql8`) | `SQL` | `connectAddr`, `databaseName`, TLS |
| PostgreSQL 12 | `sql` (pluginName: `postgres12` or `postgres12_pgx`) | `SQL` | `connectAddr`, `databaseName`, TLS |
| Elasticsearch | `elasticsearch` | `client.Config` | For visibility only |
| SQLite | `sql` (pluginName: `sqlite`) | `SQL` | For development only |
| Custom | `customDatastore` | `CustomDataStoreConfig` | Plugin-based extension |

Cassandra defaults to standard port 9042 [docker/config_template.yaml:29](). SQL connections are managed via drivers and plugins registered in the codebase. For example, the `sqlite` plugin is used for local testing [config/development.yaml:14]().

Sources: [common/config/config.go:257-285](), [common/config/persistence.go:170-175](), [docker/config_template.yaml:16-163](), [config/development.yaml:14]()

---

## Service RPC Configuration

Each service (`frontend`, `matching`, `history`, `worker`, and optionally `internal-frontend`) is configured under the `services` map. Every service entry contains an `RPC` struct [common/config/config.go:74-99]().

**Service port defaults (from `config_template.yaml`):**

| Service | gRPC Port | Membership Port | HTTP Port |
|---|---|---|---|
| `frontend` | 7233 | 6933 | 7243 |
| `matching` | 7235 | 6935 | — |
| `history` | 7234 | 6934 | — |
| `worker` | 7239 | 6939 | — |

**`RPC` config fields:**

| Field | YAML key | Purpose |
|---|---|---|
| `GRPCPort` | `grpcPort` | Port that gRPC listens on |
| `MembershipPort` | `membershipPort` | Ring membership gossip port |
| `BindOnLocalHost` | `bindOnLocalHost` | Bind to localhost (mutually exclusive with `bindOnIP`) |
| `BindOnIP` | `bindOnIP` | Explicit bind address (e.g. `0.0.0.0`) |
| `HTTPPort` | `httpPort` | HTTP/1.1 + HTTP/2 port (frontend only) |
| `KeepAliveServerConfig` | `keepAliveServerConfig` | gRPC server-side keepalive parameters |
| `ClientConnectionConfig` | `clientConnectionConfig` | gRPC client keepalive parameters |

The logic for determining the listen IP based on `BindOnLocalHost` or `BindOnIP` is handled in `getListenIP` [common/rpc/rpc.go:200-211](). The `RPCFactory` uses this config to create gRPC listeners [common/rpc/rpc.go:197-198]().

Sources: [common/config/config.go:74-99](), [docker/config_template.yaml:275-308](), [common/rpc/rpc.go:200-211](), [common/rpc/rpc.go:197-198]()

---

## Cluster Metadata

```yaml
clusterMetadata:
  enableGlobalNamespace: false       # true for multi-cluster XDC
  failoverVersionIncrement: 10
  masterClusterName: "active"
  currentClusterName: "active"
  clusterInformation:
    active:
      enabled: true
      initialFailoverVersion: 1
      rpcName: "frontend"
      rpcAddress: "127.0.0.1:7233"
      httpAddress: "127.0.0.1:7243"
```

For a single-cluster deployment, `enableGlobalNamespace: false` and one entry under `clusterInformation` is sufficient [config/development.yaml:93-104](). Multi-cluster deployments add additional named entries.

Sources: [config/development.yaml:93-104](), [docker/config_template.yaml:310-322]()

---

## PublicClient and Internal Frontend

Internal services (History, Matching, Worker) need to call the Frontend. The `PublicClient` struct [common/config/config.go:542-552]() controls how they resolve that address.

**Three connection strategies:**

```mermaid
flowchart TD
    q["How do internal services connect to frontend?"]
    q --> A["internal-frontend service defined in config?"]
    A -- "Yes" --> B["Use membership to locate\ninternal-frontend\nwith internode TLS\n(publicClient must be empty)"]
    A -- "No" --> C["publicClient.hostPort set?"]
    C -- "Yes" --> D["Connect to explicit endpoint\nusing systemWorker / frontend TLS"]
    C -- "No" --> E["Use membership to locate\nfrontend service\nwith frontend TLS"]
```

The selection logic is implemented in the resource factory. The `ForceTLSConfig` field can override the TLS profile selection to either `"internode"` or `"frontend"`.

Sources: [common/config/config.go:542-552]()

---

## TLS Configuration

TLS is configured under `global.tls` using the `RootTLS` struct [common/config/config.go:144-160]().

**TLS config hierarchy:**

```mermaid
graph TD
    RootTLS["RootTLS\nglobal.tls"]
    RootTLS --> Internode["GroupTLS\ninternode\n(history, matching, internal-frontend)"]
    RootTLS --> Frontend["GroupTLS\nfrontend\n(external clients)"]
    RootTLS --> SystemWorker["WorkerTLS\nsystemWorker\n(Worker service -> frontend)"]
    RootTLS --> RemoteClusters["map[string]GroupTLS\nremoteClusters\n(XDC)"]
    RootTLS --> Expiry["CertExpirationValidation\nexpirationChecks"]
    RootTLS --> Refresh["refreshInterval"]

    Internode --> IS["ServerTLS\ncertFile / keyFile\nclientCaFiles / requireClientAuth"]
    Internode --> IC["ClientTLS\nserverName\nrootCaFiles / disableHostVerification"]
    Frontend --> FS["ServerTLS\ncertFile / keyFile\nclientCaFiles / requireClientAuth"]
    Frontend --> FC["ClientTLS\nserverName\nrootCaFiles / disableHostVerification"]
    Frontend --> PH["perHostOverrides\nmap[string]ServerTLS\n(SNI-based)"]
```

**Key TLS fields:**

| Struct | Field | Purpose |
|---|---|---|
| `ServerTLS` | `certFile` / `certData` | Server certificate (file path or base64) |
| `ServerTLS` | `keyFile` / `keyData` | Private key (file path or base64) |
| `ServerTLS` | `clientCAFiles` / `clientCAData` | CA certs for mTLS client auth |
| `ServerTLS` | `requireClientAuth` | Enable mutual TLS |
| `ClientTLS` | `serverName` | Expected server name for SNI/verification |
| `ClientTLS` | `rootCAFiles` / `rootCAData` | Trusted CA certs |
| `ClientTLS` | `disableHostVerification` | Skip hostname check |

The `RPCFactory` uses the `tlsFactory` (an `encryption.TLSConfigProvider`) to retrieve these settings for gRPC listeners and client connections [common/rpc/rpc.go:134-193]().

Sources: [common/config/config.go:144-244](), [common/rpc/rpc.go:134-193](), [docker/config_template.yaml:362]()

---

## Metrics Configuration

Under `global.metrics`, either StatsD or Prometheus can be configured:

```yaml
global:
  metrics:
    prometheus:
      timerType: "histogram"    # or "summary"
      listenAddress: "127.0.0.1:8000"
      framework: "tally"        # or "opentelemetry"
```

The template selects the block based on environment variable presence: `STATSD_ENDPOINT` takes priority over `PROMETHEUS_ENDPOINT` [docker/config_template.yaml:246-256]().

Sources: [docker/config_template.yaml:246-256](), [config/development.yaml:59-65]()

---

## Docker Deployment

### Template Rendering

`docker/config_template.yaml` is a Go template rendered by the Docker entrypoint using environment variables. The `default` function provides fallbacks: `{{ default .Env.FOO "fallback_value" }}`.

**Data Flow from Environment to Config:**

```mermaid
graph LR
    subgraph "Environment Space"
        E1["LOG_LEVEL"]
        E2["DB"]
        E3["NUM_HISTORY_SHARDS"]
        E4["CASSANDRA_SEEDS"]
    end

    subgraph "Code Entity Space (config.Config)"
        C1["log.level"]
        C2["persistence.datastores"]
        C3["persistence.numHistoryShards"]
    end

    E1 -- ".Env.LOG_LEVEL" --> C1
    E2 -- "eq $db 'cassandra'" --> C2
    E3 -- ".Env.NUM_HISTORY_SHARDS" --> C3
    E4 -- ".Env.CASSANDRA_SEEDS" --> C2
```

Sources: [docker/config_template.yaml:2-10]()

### Database Backend Selection

The `DB` environment variable selects the persistence backend [docker/config_template.yaml:16-163]():

| `DB` value | Backend | Default port |
|---|---|---|
| `cassandra` (default) | Cassandra | 9042 |
| `mysql8` | MySQL 8 | 3306 |
| `postgres12` | PostgreSQL 12 | 5432 |

Visibility is selected via `ENABLE_ES`:
- `ENABLE_ES=true` → `visibilityStore: es-visibility` (Elasticsearch) [docker/config_template.yaml:9-11]()
- Otherwise → `visibilityStore: visibility` (SQL or Cassandra) [docker/config_template.yaml:13]()

Sources: [docker/config_template.yaml:9-14]()

### Docker Compose Variants

The repository provides several `docker-compose` files for different environments:
- `develop/docker-compose/docker-compose.yml`: Main file defining MySQL, Cassandra, Postgres, and ES dependencies [develop/docker-compose/docker-compose.yml:5-59]().
- `develop/docker-compose/docker-compose.cdc.yml`: Adds UI standby and "other" cluster UI for Cross-Datacenter testing [develop/docker-compose/docker-compose.cdc.yml:4-14]().

Sources: [develop/docker-compose/docker-compose.yml:5-59](), [develop/docker-compose/docker-compose.cdc.yml:4-14]()

---

## Development Configuration

For local development without Docker, `config/development.yaml` uses SQLite in-memory mode with a single history shard:

```yaml
persistence:
  defaultStore: sqlite-default
  visibilityStore: sqlite-visibility
  numHistoryShards: 1
  datastores:
    sqlite-default:
      sql:
        pluginName: "sqlite"
        databaseName: "default"
        connectAddr: "localhost"
        connectProtocol: "tcp"
        connectAttributes:
          mode: "memory"
          cache: "private"
        maxConns: 1
```

All services bind to `localhost` with `bindOnLocalHost: true` [config/development.yaml:72-91](). This configuration is used in `tests/pause_workflow_execution_test.go` to run a full server in-process for integration testing [tests/pause_workflow_execution_test.go:63-67]().

Sources: [config/development.yaml:1-138](), [tests/pause_workflow_execution_test.go:63-67]()

---

## Config Loading and Validation

**Startup flow:**

```mermaid
flowchart TD
    A["Load YAML file\n(flag: --config)"]
    B["yaml.Unmarshal → config.Config"]
    C["Config.Validate()"]
    D["Persistence.Validate()\n- check datastores exist\n- exactly one backend per store"]
    E["Archival.Validate()\n- provider must match state"]
    F["fx.Provide: PersistenceConfigProvider"]
    G["Server starts via fx lifecycle"]

    A --> B --> C
    C --> D
    C --> E
    D --> F --> G
```

The server initialization via `fx` modules consumes the configuration provided through `temporal.NewServer`. The `Persistence.Validate` method specifically ensures that visibility and default stores are correctly mapped to defined datastores [common/config/persistence.go:35-96]().

Sources: [common/resource/fx.go:114-114](), [common/config/persistence.go:35-96]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/review/SKILL.md](.claude/skills/review/SKILL.md)
- [.cursor/rules/review.mdc](.cursor/rules/review.mdc)
- [.github/.golangci.yml](.github/.golangci.yml)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/post-test-reporting/action.yml](.github/actions/post-test-reporting/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/claude-review-teams.yml](.github/workflows/claude-review-teams.yml)
- [.github/workflows/optimize-test-sharding.yml](.github/workflows/optimize-test-sharding.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [chasm/lib/activity/model/model_test.go](chasm/lib/activity/model/model_test.go)
- [cmd/tools/optimize-test-sharding/main.go](cmd/tools/optimize-test-sharding/main.go)
- [common/clock/time_skipping_time_source.go](common/clock/time_skipping_time_source.go)
- [common/clock/time_skipping_time_source_test.go](common/clock/time_skipping_time_source_test.go)
- [common/metrics/metricstest/capture_handler.go](common/metrics/metricstest/capture_handler.go)
- [common/metrics/metricstest/capture_handler_test.go](common/metrics/metricstest/capture_handler_test.go)
- [common/rpc/grpcfaults/generator.go](common/rpc/grpcfaults/generator.go)
- [common/rpc/grpcfaults/interceptor.go](common/rpc/grpcfaults/interceptor.go)
- [common/rpc/grpcfaults/interceptor_test.go](common/rpc/grpcfaults/interceptor_test.go)
- [common/testing/await/t.go](common/testing/await/t.go)
- [common/testing/grpcfaultstest/hooks_noop.go](common/testing/grpcfaultstest/hooks_noop.go)
- [common/testing/grpcfaultstest/hooks_testdep.go](common/testing/grpcfaultstest/hooks_testdep.go)
- [common/testing/grpcfaultstest/hooks_testdep_test.go](common/testing/grpcfaultstest/hooks_testdep_test.go)
- [common/testing/historyrequire/history_require.go](common/testing/historyrequire/history_require.go)
- [common/testing/objectleak/diagnostics.go](common/testing/objectleak/diagnostics.go)
- [common/testing/objectleak/diagnostics_test.go](common/testing/objectleak/diagnostics_test.go)
- [common/testing/objectleak/leakcheck.go](common/testing/objectleak/leakcheck.go)
- [common/testing/objectleak/leakcheck_test.go](common/testing/objectleak/leakcheck_test.go)
- [common/testing/objectleak/path.go](common/testing/objectleak/path.go)
- [common/testing/objectleak/pattern.go](common/testing/objectleak/pattern.go)
- [common/testing/objectleak/report.go](common/testing/objectleak/report.go)
- [common/testing/objectleak/walker.go](common/testing/objectleak/walker.go)
- [common/testing/taskpoller/taskpoller.go](common/testing/taskpoller/taskpoller.go)
- [common/testing/testhooks/hooks.go](common/testing/testhooks/hooks.go)
- [common/testing/testvars/any.go](common/testing/testvars/any.go)
- [common/testing/testvars/test_vars.go](common/testing/testvars/test_vars.go)
- [common/testing/updateutils/update.go](common/testing/updateutils/update.go)
- [develop/github/docker-compose.yml](develop/github/docker-compose.yml)
- [develop/github/memory_monitor.sh](develop/github/memory_monitor.sh)
- [develop/github/monitor_test.sh](develop/github/monitor_test.sh)
- [docs/development/macos/cassandra.md](docs/development/macos/cassandra.md)
- [docs/development/testing.md](docs/development/testing.md)
- [service/history/api/get_workflow_util.go](service/history/api/get_workflow_util.go)
- [service/history/api/queryworkflow/api.go](service/history/api/queryworkflow/api.go)
- [service/history/workflow/timeskipping.go](service/history/workflow/timeskipping.go)
- [service/history/workflow/timeskipping_test.go](service/history/workflow/timeskipping_test.go)
- [tests/archival_test.go](tests/archival_test.go)
- [tests/cancel_workflow_test.go](tests/cancel_workflow_test.go)
- [tests/describe_test.go](tests/describe_test.go)
- [tests/leakcheck/leak_test.go](tests/leakcheck/leak_test.go)
- [tests/ndc/ndc_test.go](tests/ndc/ndc_test.go)
- [tests/ndc/replication_migration_back_test.go](tests/ndc/replication_migration_back_test.go)
- [tests/ndc/replication_task_batching_test.go](tests/ndc/replication_task_batching_test.go)
- [tests/query_workflow_test.go](tests/query_workflow_test.go)
- [tests/relay_task_test.go](tests/relay_task_test.go)
- [tests/signal_workflow_test.go](tests/signal_workflow_test.go)
- [tests/sizelimit_test.go](tests/sizelimit_test.go)
- [tests/stickytq_test.go](tests/stickytq_test.go)
- [tests/task_queue_stats_test.go](tests/task_queue_stats_test.go)
- [tests/testcore/clients.go](tests/testcore/clients.go)
- [tests/testcore/fault_injection.go](tests/testcore/fault_injection.go)
- [tests/testcore/functional_test_base.go](tests/testcore/functional_test_base.go)
- [tests/testcore/matching_behavior.go](tests/testcore/matching_behavior.go)
- [tests/testcore/metric_capture.go](tests/testcore/metric_capture.go)
- [tests/testcore/metric_capture_test.go](tests/testcore/metric_capture_test.go)
- [tests/testcore/onebox.go](tests/testcore/onebox.go)
- [tests/testcore/shard_salt.txt](tests/testcore/shard_salt.txt)
- [tests/testcore/test_cluster.go](tests/testcore/test_cluster.go)
- [tests/testcore/test_cluster_pool.go](tests/testcore/test_cluster_pool.go)
- [tests/testcore/test_env.go](tests/testcore/test_env.go)
- [tests/timeskipping_fast_forward_test.go](tests/timeskipping_fast_forward_test.go)
- [tests/timeskipping_propagation_test.go](tests/timeskipping_propagation_test.go)
- [tests/timeskipping_test.go](tests/timeskipping_test.go)
- [tests/transient_task_test.go](tests/transient_task_test.go)
- [tests/user_timers_test.go](tests/user_timers_test.go)
- [tests/versioning_test_env.go](tests/versioning_test_env.go)
- [tests/workflow_buffered_events_test.go](tests/workflow_buffered_events_test.go)
- [tests/workflow_delete_execution_test.go](tests/workflow_delete_execution_test.go)
- [tests/workflow_failures_test.go](tests/workflow_failures_test.go)
- [tests/workflow_memo_test.go](tests/workflow_memo_test.go)
- [tests/workflow_task_test.go](tests/workflow_task_test.go)
- [tests/workflow_timer_test.go](tests/workflow_timer_test.go)
- [tests/xdc/base.go](tests/xdc/base.go)
- [tests/xdc/failover_test.go](tests/xdc/failover_test.go)
- [tests/xdc/history_replication_signals_and_updates_test.go](tests/xdc/history_replication_signals_and_updates_test.go)
- [tests/xdc/parent_child_harness.go](tests/xdc/parent_child_harness.go)
- [tests/xdc/parent_child_harness_test.go](tests/xdc/parent_child_harness_test.go)
- [tests/xdc/parent_child_test.go](tests/xdc/parent_child_test.go)
- [tests/xdc/stream_based_replication_test.go](tests/xdc/stream_based_replication_test.go)
- [tests/xdc/timeskipping_replication_test.go](tests/xdc/timeskipping_replication_test.go)
- [tests/xdc/user_data_replication_test.go](tests/xdc/user_data_replication_test.go)
- [tools/common/junit/junit.go](tools/common/junit/junit.go)
- [tools/common/junit/junit_test.go](tools/common/junit/junit_test.go)
- [tools/flakereport/bisect.go](tools/flakereport/bisect.go)
- [tools/flakereport/bisect_test.go](tools/flakereport/bisect_test.go)
- [tools/flakereport/doc.go](tools/flakereport/doc.go)
- [tools/flakereport/git.go](tools/flakereport/git.go)
- [tools/optimize-test-sharding/main.go](tools/optimize-test-sharding/main.go)
- [tools/testrunner/junit.go](tools/testrunner/junit.go)
- [tools/testrunner/junit_test.go](tools/testrunner/junit_test.go)
- [tools/testrunner/log.go](tools/testrunner/log.go)
- [tools/testrunner/log_test.go](tools/testrunner/log_test.go)
- [tools/testrunner/testdata/alerts-input.log](tools/testrunner/testdata/alerts-input.log)
- [tools/testrunner/testdata/junit-alerts-output.xml](tools/testrunner/testdata/junit-alerts-output.xml)
- [tools/testrunner/testdata/junit-empty.xml](tools/testrunner/testdata/junit-empty.xml)
- [tools/testrunner/testdata/junit-timeout-output.xml](tools/testrunner/testdata/junit-timeout-output.xml)
- [tools/testrunner/testdata/timeout-input.log](tools/testrunner/testdata/timeout-input.log)
- [tools/testrunner/testdata/timeout-output.log](tools/testrunner/testdata/timeout-output.log)
- [tools/testrunner/testrunner.go](tools/testrunner/testrunner.go)
- [tools/testrunner/testrunner_test.go](tools/testrunner/testrunner_test.go)

</details>



## Purpose and Scope

This page documents the Temporal server's test infrastructure, CI pipeline, and the categories of tests: unit, integration, and functional. It covers the in-process cluster used for functional testing, the persistence test base for integration tests, test sharding optimizations, build tags, and the tooling for coverage and reliability.

For how the real server services are structured and composed with fx, see [Architecture (1.1)](). For persistence backend specifics, see [Persistence Layer (6)]().

---

## Test Categories

Tests in the repository divide into three primary categories, each targeting different levels of the system.

| Category | Make Target | Source Directories | Requires External Infra |
|---|---|---|---|
| Unit | `unit-test` | All `*_test.go` files outside the functional/integration roots | No |
| Integration | `integration-test` | `common/persistence/tests`, `tools/tests`, `temporaltest` | Yes (DB) |
| Functional | `functest` | `tests/`, `tests/xdc/`, `tests/ndc/` | Yes (DB, optionally ES/OS) |

**Unit tests** test individual packages in isolation. They run with no external dependencies and often use the `disable_grpc_modules` tag for speed.

**Integration tests** exercise the persistence layer directly against real databases. The root `common/persistence/tests` contains test suites that target each persistence backend implementation (e.g., `TestCassandraShardStoreSuite`).

**Functional tests** spin up a complete Temporal server in-process (the "OneBox") and exercise the system end-to-end via gRPC. 
- **XDC tests** run two or more full clusters to test cross-datacenter replication. [tests/xdc/base.go:53-68]()
- **NDC tests** validate the "New Deployment Chain" replication history and conflict resolution. [tests/ndc/ndc_test.go:63-70]()
- **`temporaltest` package**: Provides a simplified interface for end-to-end testing against a real server instance.

**Test Category Directory Map**

```mermaid
flowchart TD
    root["Repository Root"]
    root --> unit["Unit Tests\n(all packages except below)"]
    root --> int["Integration Tests"]
    root --> func["Functional Tests"]

    int --> pi["common/persistence/tests/"]
    int --> ti["tools/tests/"]
    int --> tt["temporaltest/"]

    func --> ft["tests/ (Functional Root)"]
    func --> xdc["tests/xdc/ (XDC)"]
    func --> ndc["tests/ndc/ (NDC)"]
    func --> tc["tests/testcore/ (Shared Infra)"]
```

Sources: [.github/workflows/run-tests.yml:153-170](), [tests/testcore/functional_test_base.go:1-51](), [tests/xdc/base.go:34-41]()

---

## CI Pipeline

The CI workflow (`.github/workflows/run-tests.yml`) runs on every pull request and push to tracked branches. [.github/workflows/run-tests.yml:1-10]()

### Test Scope Optimization
To save time, PRs run a reduced set of tests unless persistence code or schemas are changed.
- **Full tests**: Run if the `test-all-dbs` label is present, it is a push event, or `common/persistence/` or `schema/` files are modified. [.github/workflows/run-tests.yml:82-94]()
- **Smoke tests**: Run on "extended" DBs in standard PRs, filtering for core suites like `TestActivityTestSuite`, `TestSignalWorkflowTestSuite`, and `TestWorkflowTestSuite`. [.github/workflows/run-tests.yml:158-162]()

### Database Configuration Matrix
The CI matrix tests against various backend combinations using Docker Compose via the file `./develop/github/docker-compose.yml`. [.github/workflows/run-tests.yml:24-24](), [.github/workflows/run-tests.yml:117-152]()

| Config Key | Persistence Driver | Containers |
|---|---|---|
| `cass_es` | nosql/cassandra | cassandra, elasticsearch |
| `cass_es8` | nosql/cassandra | cassandra, elasticsearch8 |
| `cass_os3` | nosql/cassandra | cassandra, opensearch3 |
| `sqlite` | sql/sqlite | (none) |
| `postgres12` | sql/postgres12 | postgresql |
| `mysql8` | sql/mysql8 | mysql |

Sources: [.github/workflows/run-tests.yml:24-24](), [.github/workflows/run-tests.yml:82-94](), [.github/workflows/run-tests.yml:117-152]()

---

## Functional Test Infrastructure

Functional tests utilize a "OneBox" cluster where all services run in a single process.

### Test Cluster Abstractions

```mermaid
classDiagram
    class FunctionalTestBase {
        +TestCluster testCluster
        +TestClusterConfig testClusterConfig
        +FrontendClient()
        +AdminClient()
    }
    class TestEnv {
        +TestCluster cluster
        +Namespace()
        +InjectHook(hook)
        +OverrideDynamicConfig()
    }
    class TestCluster {
        +persistencetests.TestBase testBase
        +temporalImpl host
        +FrontendClient()
    }
    class temporalImpl {
        +temporal.Server server
        +config.Config serverConfig
        +Start()
        +Stop()
    }
    FunctionalTestBase <|-- TestEnv
    FunctionalTestBase --> TestCluster
    TestCluster --> temporalImpl
```

- **`FunctionalTestBase`**: The base struct providing access to a `TestCluster`. [tests/testcore/functional_test_base.go:52-91]()
- **`TestEnv`**: The modern entry point. It shadows `FunctionalTestBase` assertions to avoid data races when parallel tests share a cluster. [tests/testcore/test_env.go:67-91]()
- **`temporalImpl`**: The implementation of the in-process server, managing the `temporal.Server` instance composed of Frontend, History, Matching, and Worker services. [tests/testcore/onebox.go:46-77]()

Sources: [tests/testcore/functional_test_base.go:52-91](), [tests/testcore/test_env.go:67-91](), [tests/testcore/onebox.go:46-77]()

### Test Cluster Pool and Isolation
To optimize performance, tests use a cluster pool.
- **Shared Clusters**: Multiple tests run in separate namespaces on the same cluster instance to improve throughput. [tests/testcore/functional_test_base.go:87-90]()
- **Dedicated Clusters**: Tests requiring global side effects (e.g., mTLS, custom archivers, or archival configuration) request a dedicated instance via `WithDedicatedCluster()`. [tests/testcore/test_env.go:114-118]()

Sources: [tests/testcore/test_env.go:114-198](), [tests/testcore/functional_test_base.go:87-90]()

---

## Test Sharding Optimization

To balance load across CI runners, tests are sharded using a hashing strategy.

1. **Hashing**: The `TestVars` and `TestEnv` logic utilizes `shardSalt` to distribute functional tests across shards. [tests/testcore/test_env.go:42-46]()
2. **Salt**: The salt is stored in `tests/testcore/shard_salt.txt`. [tests/testcore/test_env.go:45-46]()
3. **Runner**: The `testrunner` tool handles retries (up to `MAX_TEST_ATTEMPTS`) and JUnit report generation for CI. [.github/workflows/run-tests.yml:27-27](), [tools/testrunner/testrunner.go:70-81]()

```mermaid
flowchart LR
    Test["Test Name"] --> Hash["farm.Hash64(Name + shardSalt)"]
    Hash --> Mod["Hash % SHARD_COUNT"]
    Mod --> Compare{"== ShardIndex?"}
    Compare -- Yes --> Run["Execute Test"]
    Compare -- No --> Skip["Skip Test"]
```

Sources: [tests/testcore/test_env.go:42-46](), [tools/testrunner/testrunner.go:70-81](), [.github/workflows/run-tests.yml:27-28]()

---

## Persistence Test Base

The `persistencetests.TestBase` struct provides the foundation for testing the data layer. It handles:
- **Database Initialization**: Setting up the schema for the chosen driver via `persistenceTestBaseFactory`. [tests/testcore/test_cluster.go:113-115]()
- **Manager Creation**: Initializing `MetadataManager` and other persistence clients. [tests/testcore/onebox.go:60-61]()
- **Fault Injection**: If enabled via `WithPersistenceFaultInjection`, it adds a fault injection configuration to persistence options. [tests/testcore/test_env.go:177-183]()

Sources: [tests/testcore/test_cluster.go:113-140](), [tests/testcore/onebox.go:60-61](), [tests/testcore/test_env.go:177-183]()

---

## Testing Utilities

### `testvars` Package
The `TestVars` struct provides standardized, unique values for workflow entities, preventing collisions in shared clusters. [common/testing/testvars/test_vars.go:27-33]()
- **`WorkflowID()`**: Generates a unique ID based on the test name. [common/testing/testvars/test_vars.go:189-190]()
- **`NamespaceName()`**: Provides a unique namespace for the test. [common/testing/testvars/test_vars.go:155-163]()

### `taskpoller` Package
The `TaskPoller` allows testing workflow logic by manually polling and responding to tasks without starting a full SDK worker, which is useful for granular state machine testing. [tests/testcore/functional_test_base.go:85-85]()

### Leak Checks
The `leakcheck` package provides tools to detect goroutine and object leaks in tests.
- **`goleakOpts`**: Configures `goleak` to ignore known leaks, such as `database/sql.(*DB).connectionOpener`. [tests/leakcheck/leak_test.go:25-28]()
- **`objectLeakOpts`**: Configures `objectleak` to prune specific types and expect certain objects to remain, like `FunctionalTestBase.testCluster.host`. [tests/leakcheck/leak_test.go:30-34]()
- **`TestClusterShutdownLeak`**: A regression test that repeatedly builds, runs a trivial workflow, and tears down a cluster to detect leaks. [tests/leakcheck/leak_test.go:38-42]()

Sources: [common/testing/testvars/test_vars.go:27-190](), [tests/testcore/functional_test_base.go:85-85](), [tests/leakcheck/leak_test.go:25-34](), [tests/leakcheck/leak_test.go:38-42]()

---

# Page: Operational Tools

# Operational Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/persistence/visibility/store/elasticsearch/client/bulk_processor_v7.go](common/persistence/visibility/store/elasticsearch/client/bulk_processor_v7.go)
- [common/persistence/visibility/store/elasticsearch/client/bulk_service_v7.go](common/persistence/visibility/store/elasticsearch/client/bulk_service_v7.go)
- [common/persistence/visibility/store/elasticsearch/client/client.go](common/persistence/visibility/store/elasticsearch/client/client.go)
- [common/persistence/visibility/store/elasticsearch/client/client_factory.go](common/persistence/visibility/store/elasticsearch/client/client_factory.go)
- [common/persistence/visibility/store/elasticsearch/client/client_mock.go](common/persistence/visibility/store/elasticsearch/client/client_mock.go)
- [common/persistence/visibility/store/elasticsearch/client/client_v7.go](common/persistence/visibility/store/elasticsearch/client/client_v7.go)
- [common/persistence/visibility/store/elasticsearch/client/config.go](common/persistence/visibility/store/elasticsearch/client/config.go)
- [docs/admin/dlq.md](docs/admin/dlq.md)
- [schema/embed_test.go](schema/embed_test.go)
- [tests/add_tasks_test.go](tests/add_tasks_test.go)
- [tests/dlq_test.go](tests/dlq_test.go)
- [tests/gethistory_test.go](tests/gethistory_test.go)
- [tests/purge_dlq_tasks_api_test.go](tests/purge_dlq_tasks_api_test.go)
- [tests/reset_workflow_test.go](tests/reset_workflow_test.go)
- [tests/xdc/history_replication_dlq_test.go](tests/xdc/history_replication_dlq_test.go)
- [tools/cassandra/cqlclient.go](tools/cassandra/cqlclient.go)
- [tools/cassandra/handler.go](tools/cassandra/handler.go)
- [tools/cassandra/handler_test.go](tools/cassandra/handler_test.go)
- [tools/cassandra/main.go](tools/cassandra/main.go)
- [tools/common/schema/mock_db.go](tools/common/schema/mock_db.go)
- [tools/common/schema/types.go](tools/common/schema/types.go)
- [tools/elasticsearch/README.md](tools/elasticsearch/README.md)
- [tools/elasticsearch/handler.go](tools/elasticsearch/handler.go)
- [tools/elasticsearch/main.go](tools/elasticsearch/main.go)
- [tools/elasticsearch/tasks.go](tools/elasticsearch/tasks.go)
- [tools/sql/conn.go](tools/sql/conn.go)
- [tools/sql/handler.go](tools/sql/handler.go)
- [tools/sql/main.go](tools/sql/main.go)
- [tools/tdbg/app.go](tools/tdbg/app.go)
- [tools/tdbg/commands.go](tools/tdbg/commands.go)
- [tools/tdbg/dlq_service.go](tools/tdbg/dlq_service.go)
- [tools/tdbg/dlq_service_test.go](tools/tdbg/dlq_service_test.go)
- [tools/tdbg/dlq_v1_service.go](tools/tdbg/dlq_v1_service.go)
- [tools/tdbg/dlq_v2_service.go](tools/tdbg/dlq_v2_service.go)
- [tools/tdbg/factory.go](tools/tdbg/factory.go)
- [tools/tdbg/factory_test.go](tools/tdbg/factory_test.go)
- [tools/tdbg/flags.go](tools/tdbg/flags.go)
- [tools/tdbg/schedule_status_test.go](tools/tdbg/schedule_status_test.go)
- [tools/tdbg/task_queue_commands.go](tools/tdbg/task_queue_commands.go)
- [tools/tdbg/task_queue_commands_test.go](tools/tdbg/task_queue_commands_test.go)
- [tools/tdbg/tdbg_commands.go](tools/tdbg/tdbg_commands.go)
- [tools/tdbg/tdbgtest/output_parsing_test.go](tools/tdbg/tdbgtest/output_parsing_test.go)
- [tools/tdbg/util.go](tools/tdbg/util.go)

</details>



The Temporal codebase provides a suite of CLI tools designed for low-level system maintenance, schema management, and deep-dive debugging of workflow internal states. These tools interact directly with the persistence layer or the `AdminService` gRPC endpoints.

## 1. tdbg (Temporal Debugger)

`tdbg` is the primary operational CLI tool for Temporal server administrators. It provides capabilities to inspect internal state that is typically hidden from the standard `temporal` CLI, such as raw persistence blobs, Dead Letter Queues (DLQ), and shard-specific metadata.

### 1.1 Command Architecture
`tdbg` is built using the `urfave/cli/v2` framework. Its entry point is `NewCliApp`, which initializes a `Params` struct containing a `ClientFactory` for gRPC communication and a `TaskCategoryRegistry` for identifying different types of background tasks (transfer, timer, visibility, etc.) [tools/tdbg/app.go:34-41]().

The tool is organized into several major subcommands via the `getCommands` function [tools/tdbg/tdbg_commands.go:17-23]():
*   **execution**: Operations on specific workflows (import, show, describe, rebuild mutable state, refresh tasks) [tools/tdbg/tdbg_commands.go:25-30]().
*   **shard**: Shard management, including describing shard state and task inspection [tools/tdbg/tdbg_commands.go:32-36]().
*   **history-host**: Operations targeted at specific history service hosts [tools/tdbg/tdbg_commands.go:38-42]().
*   **taskqueue**: Inspection of internal task queue partitions, backlog, and user data [tools/tdbg/tdbg_commands.go:44-48]().
*   **membership**: Inspection of cluster membership and gRPC resolver state [tools/tdbg/tdbg_commands.go:50-54]().
*   **dlq**: Management of Dead Letter Queues (v1 and v2) for replication and other tasks [tools/tdbg/tdbg_commands.go:56-66]().
*   **decode**: Utilities to decode internal protobuf payloads from hex, base64, or binary files [tools/tdbg/tdbg_commands.go:74-77]().

### 1.2 Data Flow: Workflow Inspection
When a user runs `tdbg execution show`, the tool fetches raw history batches from the `AdminService` and uses a `serialization.Serializer` to convert internal blobs into human-readable JSON [tools/tdbg/commands.go:46-111]().

**Workflow Inspection Flow:**

| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `tdbg` CLI | Parses flags such as `FlagNamespace`, `FlagWorkflowID`, and `FlagRunID` [tools/tdbg/commands.go:47-55]() |
| 2 | `ClientFactory` | Provides an `AdminClient` via gRPC [tools/tdbg/commands.go:63]() |
| 3 | `AdminService` | Executes `GetWorkflowExecutionRawHistoryV2` to retrieve history batches [tools/tdbg/commands.go:77-89]() |
| 4 | `Serializer` | `DeserializeEvents` converts the `DataBlob` to a slice of history events [tools/tdbg/commands.go:104]() |
| 5 | `JSONPBEncoder` | Encodes history events to JSON for terminal output, optionally decoding payloads [tools/tdbg/commands.go:112-131]() |

### 1.3 Task Queue and Shard Debugging
`tdbg` allows operators to peek into the physical storage of task queues and shards. The `shard` commands allow describing shard metadata or listing tasks for specific categories (e.g., Transfer, Timer) [tools/tdbg/tdbg_commands.go:35](). The `taskqueue` subcommands utilize the `AdminClient` to describe partitions and list tasks, providing visibility into the persistence state of a specific partition via `GetTaskQueueTasks` [tools/tdbg/task_queue_commands.go:43-59]().

Sources: [tools/tdbg/tdbg_commands.go:17-79](), [tools/tdbg/commands.go:45-160](), [tools/tdbg/flags.go:4-87](), [tools/tdbg/app.go:34-41](), [tools/tdbg/task_queue_commands.go:14-92]().

---

## 2. Schema Management Tools

Temporal provides dedicated tools for managing the database schema for both Cassandra and SQL-based backends. These tools handle initial setup, versioned migrations, and database lifecycle.

### 2.1 Tool Interfaces
Both tools share a common logic pattern defined in `tools/common/schema`. They implement the `DB` interface, which abstracts database-specific operations like executing statements (`Exec`), reading the current schema version (`ReadSchemaVersion`), and updating the version log (`UpdateSchemaVersion`, `WriteSchemaUpdateLog`) [tools/common/schema/types.go:35-52]().

### 2.2 temporal-cassandra-tool
This tool uses the `gocql` library to manage Cassandra keyspaces and tables. It supports both `SimpleStrategy` and `NetworkTopologyStrategy` for replication [tools/cassandra/cqlclient.go:145-152](). It handles the specialized versioning tables `schema_version` and `schema_update_history` [tools/cassandra/cqlclient.go:52-72]().

**Key Functions:**
*   `setupSchema`: Initializes the versioning tables and applies the initial `.cql` file [tools/cassandra/handler.go:27-44]().
*   `updateSchema`: Compares the current version in the `schema_version` table against the target version and applies incremental migration scripts [tools/cassandra/handler.go:48-65]().
*   `createKeyspace`: Creates a keyspace with specified replication factor and datacenter settings [tools/cassandra/handler.go:67-85]().

### 2.3 temporal-sql-tool
The SQL tool supports multiple plugins (MySQL, PostgreSQL, SQLite). It uses a `Connection` abstraction to execute DDL statements and manage database creation [tools/sql/handler.go:19-35]().

**System Names to Code Entities (Schema Tools):**

```mermaid
graph TD
    subgraph "CLI Entry Points"
        C_MAIN["temporal-cassandra-tool (cassandra/main.go)"]
        S_MAIN["temporal-sql-tool (sql/main.go)"]
    end

    subgraph "Service Handlers"
        C_H["cassandra.setupSchema (handler.go)"]
        S_H["sql.setupSchema (handler.go)"]
    end

    subgraph "Common Logic [tools/common/schema]"
        SETUP_FUNC["schema.Setup (setuptask.go)"]
        UPDATE_FUNC["schema.Update (updatetask.go)"]
        SETUP_TASK["schema.SetupTask (setuptask.go)"]
        UPDATE_TASK["schema.UpdateTask (updatetask.go)"]
    end

    subgraph "Persistence Implementation"
        CQL_C["cassandra.cqlClient (cqlclient.go)"]
        SQL_C["sql.NewConnection (conn.go)"]
    end

    C_MAIN --> C_H
    S_MAIN --> S_H
    C_H --> SETUP_FUNC
    S_H --> SETUP_FUNC
    SETUP_FUNC --> SETUP_TASK
    SETUP_TASK --> CQL_C
    SETUP_TASK --> SQL_C
    C_H --> UPDATE_FUNC
    S_H --> UPDATE_FUNC
    UPDATE_FUNC --> UPDATE_TASK
    UPDATE_TASK --> CQL_C
    UPDATE_TASK --> SQL_C
```

Sources: [tools/cassandra/main.go:16-143](), [tools/cassandra/cqlclient.go:19-111](), [tools/cassandra/handler.go:18-124](), [tools/sql/main.go:17-222](), [tools/sql/handler.go:19-57](), [tools/common/schema/types.go:35-52](), [tools/common/schema/setuptask.go:22-35](), [tools/common/schema/updatetask.go:30-74]().

---

## 3. Operational Data Flow

Operational tools bridge the gap between the user and the internal persistence or service layers.

**Operational Tool Interaction Map:**

```mermaid
sequenceDiagram
    participant User
    participant TDBG as "tdbg CLI (tdbg_commands.go)"
    participant SchemaTool as "temporal-sql-tool (sql/main.go)"
    participant AdminSvc as "AdminService (Frontend)"
    participant DB as "Database (SQL/Cassandra)"

    Note over User, DB: Schema Management Phase
    User->>SchemaTool: update-schema --db temporal
    SchemaTool->>DB: ReadSchemaVersion() [tools/common/schema/types.go:43]
    SchemaTool->>DB: Exec(DDL Statements) [tools/common/schema/types.go:37]
    SchemaTool->>DB: UpdateSchemaVersion() [tools/common/schema/types.go:45]

    Note over User, DB: Debugging Phase
    User->>TDBG: execution show --wid my-wf
    TDBG->>AdminSvc: GetWorkflowExecutionRawHistoryV2 [tools/tdbg/commands.go:77]
    AdminSvc->>DB: Fetch History Blobs
    DB-->>AdminSvc: Raw DataBlobs
    AdminSvc-->>TDBG: history batches
    TDBG->>TDBG: serializer.DeserializeEvents() [tools/tdbg/commands.go:104]
    TDBG-->>User: Formatted JSON Output
```

### 3.1 DLQ Management
The `dlq` subcommand in `tdbg` manages Dead Letter Queues. It supports `v1` and `v2` versions [tools/tdbg/tdbg_commands.go:56-66](). For `v2`, management includes listing, merging, or purging tasks across different categories (Replication, Transfer, etc.) via the `dlqServiceProvider` which utilizes a `TaskBlobEncoder` for task serialization [tools/tdbg/app.go:124-130](). The `dlq` commands interact with `DLQServiceProvider` [tools/tdbg/dlq_service.go](), which dispatches to either `DLQV1Service` [tools/tdbg/dlq_v1_service.go]() or `DLQV2Service` [tools/tdbg/dlq_v2_service.go]() based on the `FlagDLQVersion` [tools/tdbg/flags.go:60]() flag.

### 3.2 Payload Decoding
A critical feature for on-call engineers is the `decode` command. It utilizes a `TaskBlobEncoder` to transform raw hexadecimal, base64, or binary data from database logs into structured Protobuf messages [tools/tdbg/tdbg_commands.go:74-77](). This is supported by flags like `FlagHexData`, `FlagBase64Data`, and `FlagProtoType` [tools/tdbg/flags.go:62-67]().

### 3.3 Task Queue Partition Management
`tdbg` provides commands to describe task queue partitions and retrieve user data (like versioning rules) associated with them [tools/tdbg/task_queue_commands.go:95-227]().
*   `AdminDescribeTaskQueuePartition`: Returns internal metadata about a partition's status, including build ID selections [tools/tdbg/task_queue_commands.go:164-182]().
*   `AdminGetTaskQueueUserData`: Fetches the versioning data stored for a specific task queue [tools/tdbg/task_queue_commands.go:212-226]().
*   `AdminForceUnloadTaskQueuePartition`: Triggers a forceful eviction of a partition from the Matching service's memory [tools/tdbg/task_queue_commands.go:230-260]().

### 3.4 Schema Migration Logic
The migration process is orchestrated by `UpdateTask.Run` [tools/common/schema/updatetask.go:77-106](). It follows these steps:
1.  Read the current schema version from the `schema_version` table [tools/common/schema/updatetask.go:88]().
2.  Build a `changeSet` by scanning versioned directories (e.g., `v1.0`, `v1.1`) and parsing `manifest.json` files [tools/common/schema/updatetask.go:93]().
3.  Execute DDL statements found in the SQL/CQL files specified in the manifest [tools/common/schema/updatetask.go:116]().
4.  Update the `schema_version` and `schema_update_history` tables to reflect the new state [tools/common/schema/updatetask.go:120]().

Sources: [tools/tdbg/tdbg_commands.go:56-79](), [tools/tdbg/commands.go:46-160](), [tools/cassandra/cqlclient.go:52-79](), [tools/tdbg/flags.go:62-79](), [tools/tdbg/task_queue_commands.go:95-260](), [tools/common/schema/updatetask.go:77-167]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/persistence/v1/executions.pb.go](api/persistence/v1/executions.pb.go)
- [chasm/context.go](chasm/context.go)
- [chasm/context_mock.go](chasm/context_mock.go)
- [chasm/field.go](chasm/field.go)
- [chasm/field_internal.go](chasm/field_internal.go)
- [chasm/field_test.go](chasm/field_test.go)
- [chasm/field_type.go](chasm/field_type.go)
- [chasm/fields_iterator.go](chasm/fields_iterator.go)
- [chasm/fields_iterator_test.go](chasm/fields_iterator_test.go)
- [chasm/lib/activity/library.go](chasm/lib/activity/library.go)
- [chasm/lib/workflow/library.go](chasm/lib/workflow/library.go)
- [chasm/lib/workflow/workflow_test.go](chasm/lib/workflow/workflow_test.go)
- [chasm/library_core.go](chasm/library_core.go)
- [chasm/test_component_test.go](chasm/test_component_test.go)
- [chasm/test_library_test.go](chasm/test_library_test.go)
- [chasm/tree.go](chasm/tree.go)
- [chasm/tree_test.go](chasm/tree_test.go)
- [common/constants.go](common/constants.go)
- [proto/internal/temporal/server/api/persistence/v1/executions.proto](proto/internal/temporal/server/api/persistence/v1/executions.proto)
- [service/history/api/describeworkflow/api.go](service/history/api/describeworkflow/api.go)
- [service/history/interfaces/chasm_tree.go](service/history/interfaces/chasm_tree.go)
- [service/history/interfaces/chasm_tree_mock.go](service/history/interfaces/chasm_tree_mock.go)
- [service/history/interfaces/mutable_state.go](service/history/interfaces/mutable_state.go)
- [service/history/interfaces/mutable_state_mock.go](service/history/interfaces/mutable_state_mock.go)
- [service/history/workflow/mutable_state_impl.go](service/history/workflow/mutable_state_impl.go)
- [service/history/workflow/mutable_state_impl_test.go](service/history/workflow/mutable_state_impl_test.go)
- [service/history/workflow/mutable_state_rebuilder.go](service/history/workflow/mutable_state_rebuilder.go)
- [service/history/workflow/mutable_state_rebuilder_test.go](service/history/workflow/mutable_state_rebuilder_test.go)
- [service/history/workflow/noop_chasm_tree.go](service/history/workflow/noop_chasm_tree.go)
- [service/history/workflow/task_generator.go](service/history/workflow/task_generator.go)
- [service/history/workflow/task_generator_mock.go](service/history/workflow/task_generator_mock.go)
- [service/history/workflow/task_generator_test.go](service/history/workflow/task_generator_test.go)
- [service/history/workflow/task_refresher.go](service/history/workflow/task_refresher.go)
- [service/history/workflow/task_refresher_test.go](service/history/workflow/task_refresher_test.go)
- [service/history/workflow/workflow_task_state_machine.go](service/history/workflow/workflow_task_state_machine.go)

</details>





This glossary defines codebase-specific terms, abbreviations, and domain concepts essential for navigating the Temporal server repository. It maps high-level architectural concepts to their specific implementation points in the Go source code.

## Core Domain Concepts

### Namespace
A logical isolation unit within a Temporal cluster. All workflows, activities, and task queues exist within a namespace.
*   **Implementation**: Represented by the `Namespace` struct which contains metadata like ID, name, and replication state. [common/namespace/namespace.go:42-88]()
*   **Registry**: The `Registry` interface provides methods to look up namespaces by name or ID and manages the lifecycle of namespace data. [common/namespace/registry.go:37-53]()

### Workflow Execution
A durable, reliable execution of a workflow definition. It is uniquely identified by a `Namespace`, `WorkflowID`, and `RunID`.
*   **State**: Managed via `MutableStateImpl`, which tracks the current progress, pending tasks, and history events. [service/history/workflow/mutable_state_impl.go:131-141]()
*   **Consistency**: Workflow state transitions are protected by a shard-level lock (`rwLock`) and versioning. [service/history/shard/context_impl.go:135-141]()

### Shard
A partition of the workflow execution space. The History service uses shards to scale; each shard is responsible for a subset of workflow executions based on their `WorkflowID`.
*   **Context**: `ContextImpl` manages the lifecycle of a shard, including ownership, range ID renewal, and the state machine registry. [service/history/shard/context_impl.go:86-159]()
*   **Controller**: `ControllerImpl` handles the acquisition and distribution of shards across history service nodes via membership monitoring. [service/history/shard/controller_impl.go:50-100]()

**Sources**: [service/history/workflow/mutable_state_impl.go:131-141](), [service/history/shard/context_impl.go:86-159](), [common/namespace/namespace.go:42-88](), [service/history/shard/controller_impl.go:50-100]()

---

## Codebase-Specific Jargon

### HSM (Hierarchical State Machine)
A framework within the History service used to model complex, nested states of workflow components (e.g., Activities, Nexus Operations) within the `MutableState`.
*   **Registry**: Defines the available state machine types and their transition logic. [service/history/hsm/registry.go:25-50]()
*   **Node**: The basic building block of the hierarchy, representing a specific component in the state tree. [service/history/hsm/node.go:30-60]()

### CHASM
A newer component system built on top of HSM to simplify the implementation of long-running operations like Nexus tasks and internal system workflows. It provides a more structured way to define "pure" in-memory tasks.
*   **Registry**: Maps CHASM component types to their logic within a shard. [service/history/shard/context_impl.go:154-156]()
*   **Node**: The in-memory representation of a persisted CHASM node, managing its value, state, and children. [chasm/tree.go:88-140]()
*   **Task Types**: Specific task categories defined for the CHASM scheduler, such as `ChasmTaskTypeTagName`. [common/metrics/metric_defs.go:35-35]()

### NDC (Next Generation Disaster Recovery)
Refers to the multi-cluster replication system that allows workflow state to be synchronized across geographically distributed Temporal clusters using an event-sourcing model.
*   **Replicator**: `HistoryReplicator` handles the application of replicated history events from remote clusters. [service/history/replication/history_replicator.go:40-80]()
*   **Conflict Resolution**: Uses `WorkflowResetter` to handle branch forking when divergent histories are detected. [service/history/replication/workflow_resetter.go:30-60]()

**Sources**: [service/history/shard/context_impl.go:154-156](), [common/metrics/metric_defs.go:35-35](), [service/history/hsm/registry.go:25-50](), [chasm/tree.go:88-140]()

---

## Service Architecture Entities

### Frontend Service
The gateway for all incoming gRPC requests (from SDKs and CLI).
*   **Workflow Handler**: `WorkflowHandler` implements the primary `WorkflowService` gRPC interface, validating and routing requests. [service/frontend/workflow_handler.go:121-162]()
*   **Config**: Dynamic configuration for rate limits, quotas, and visibility settings. [service/frontend/service.go:35-120]()

### History Service
The stateful heart of the system that manages workflow transitions and persists history.
*   **Engine**: `historyi.Engine` is the interface for processing workflow tasks and events within a shard. [service/history/interfaces/interfaces.go:100-150]()
*   **Handler**: The top-level `Handler` routes RPC calls to the correct shard engine based on the `WorkflowID`. [service/history/handler.go:45-90]()

### Matching Service
Responsible for hosting Task Queues and matching pollers (Workers) to pending tasks.
*   **Matching Engine**: `matchingEngineImpl` manages the lifecycle of task queue partitions and handles poll requests. [service/matching/matching_engine.go:143-170]()
*   **Task Queue Partition Manager**: Manages the hierarchy of partitions for a specific task queue. [service/matching/task_queue_partition_manager.go:30-60]()

### Worker Service
Internal Temporal service that runs system workflows and background maintenance tasks.
*   **Service Class**: Hosts the `scanner`, `replicator`, and `archiver` components. [service/worker/service.go:45-77]()

**Sources**: [service/frontend/service.go:35-120](), [service/history/handler.go:45-90](), [service/matching/matching_engine.go:143-170](), [service/worker/service.go:45-77](), [service/frontend/workflow_handler.go:121-162]()

---

## Data Flow Diagrams

### From RPC to Shard Engine
This diagram bridges the "Natural Language Space" (an RPC call) to the "Code Entity Space" (Shard Engine logic).

```mermaid
graph TD
    subgraph "Frontend Service (service/frontend/workflow_handler.go)"
        A["gRPC: StartWorkflowExecution"] --> B["WorkflowHandler.StartWorkflowExecution"]
    end

    subgraph "History Service (service/history/service.go)"
        B --> C["history.Handler.StartWorkflowExecution"]
        C --> D["shard.ControllerImpl.GetShard(workflowID)"]
        D --> E["shard.ContextImpl.GetEngine()"]
        E --> F["historyEngineImpl.StartWorkflowExecution"]
    end

    subgraph "Persistence (service/history/workflow/mutable_state_impl.go)"
        F --> G["persistence.ExecutionManager.CreateWorkflowExecution"]
        G --> H["workflow.MutableStateImpl.FlushBufferedEvents"]
    end
```
**Sources**: [service/frontend/workflow_handler.go:121-162](), [service/history/service.go:73-75](), [service/history/shard/context_impl.go:102-102](), [service/history/workflow/mutable_state_impl.go:131-135](), [service/history/shard/controller_impl.go:50-100]()

### Task Generation and Refresh
This diagram illustrates the process of generating and refreshing tasks within the `MutableState`.

```mermaid
graph TD
    subgraph "History Service (service/history/workflow)"
        A[("MutableStateImpl.CloseTransactionAsSnapshot")] --> B["TaskGenerator.GenerateWorkflowStartTasks"]
        A --> C["TaskGenerator.GenerateWorkflowCloseTasks"]
        A --> D["TaskGenerator.GenerateActivityTasks"]
        A --> E["TaskGenerator.GenerateUserTimerTasks"]
        A --> F["TaskGenerator.GenerateDirtySubStateMachineTasks"]

        B --> G["tasks.WorkflowExecutionTimeoutTask"]
        C --> H["tasks.CloseExecutionVisibilityTask"]
        C --> I["tasks.ArchiveExecutionTask"]
        D --> J["tasks.ActivityTask"]
        E --> K["tasks.UserTimerTask"]
        F --> L["tasks.ChasmTask"]

        M["TaskRefresher.Refresh"] --> N["TaskGenerator.GenerateDeleteHistoryEventTask"]
        N --> O["tasks.DeleteHistoryEventTask"]
    end
```
**Sources**: [service/history/workflow/mutable_state_impl.go:131-141](), [service/history/workflow/task_generator.go:34-98](), [service/history/workflow/task_refresher.go:20-43]()

---

## Abbreviations Table

| Abbreviation | Full Term | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **MS** | Mutable State | The in-memory representation of a workflow's current state. | `MutableStateImpl` [service/history/workflow/mutable_state_impl.go:131]() |
| **TQ** | Task Queue | A queue where tasks are stored until picked up by a worker. | `TaskQueueManager` [service/matching/matching_engine.go:166]() |
| **DC** | Dynamic Config | System for updating server configuration without restart. | `dynamicconfig.Collection` [common/dynamicconfig/constants.go:19]() |
| **WFT** | Workflow Task | A task for the worker to execute workflow logic. | `WorkflowTaskStateMachine` [service/history/workflow/workflow_task_state_machine.go:40]() |
| **AT** | Activity Task | A task for the worker to execute an activity. | `ActivityInfo` [service/history/workflow/mutable_state_impl.go:132]() |
| **SA** | Search Attribute | Key-value pairs used for filtering and searching workflows. | `searchattribute.Provider` [service/history/shard/context_impl.go:112]() |
| **LWT** | Lightweight Transaction | Persistence requests that use conditional updates (e.g., in Cassandra). | `ioSemaphore` [service/history/shard/context_impl.go:129]() |
| **SAA** | Standalone Activity | An activity executed outside the context of a workflow run. | `activity.FrontendHandler` [service/frontend/workflow_handler.go:116]()

**Sources**: [service/history/workflow/mutable_state_impl.go:131-141](), [common/dynamicconfig/constants.go:19-23](), [service/history/shard/context_impl.go:110-129](), [service/frontend/workflow_handler.go:116-124](), [service/history/workflow/workflow_task_state_machine.go:40-43]()