<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 6 Persistence Layer · fetched 2026-11-19 -->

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

