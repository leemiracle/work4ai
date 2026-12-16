<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 4 Persistence Layer · fetched 2026-11-19 -->

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy)
- [common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java](common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java)
- [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java](common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java)
- [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java](core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java](core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java](core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java)
- [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java](core/src/main/java/com/netflix/conductor/dao/QueueDAO.java)
- [core/src/main/java/com/netflix/conductor/model/TaskModel.java](core/src/main/java/com/netflix/conductor/model/TaskModel.java)
- [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java](core/src/main/java/com/netflix/conductor/model/WorkflowModel.java)
- [core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy)
- [core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java](core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java)
- [core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java)
- [e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java](e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java)
- [redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java](redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java)

</details>



## Purpose and Scope

The Persistence Layer provides a unified abstraction for storing and retrieving workflow execution data, task state, metadata definitions, and queue messages. This layer implements the Data Access Object (DAO) pattern to decouple Conductor's core execution logic from specific storage backends, enabling support for multiple database systems including Redis, PostgreSQL, MySQL, Cassandra, Elasticsearch, and OpenSearch.

This document covers the DAO interfaces, the `ExecutionDAOFacade` pattern, and the pluggable storage strategy.

*   For deep technical details on the interfaces, see [Data Access Layer](#4.1).
*   For details on available database backends, see [Backend Implementations](#4.2).
*   For information on search and log indexing, see [Search and Indexing](#4.3).

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:57-60](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:21-22]()

## Architecture Overview

The Persistence Layer is organized around several primary DAO interfaces. The `ExecutionDAOFacade` acts as a coordination layer, unifying access to execution state, rate limiting, and indexing operations.

### System Entity Mapping
The following diagram bridges the high-level persistence concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Core Engine"
        WorkflowExecutor["WorkflowExecutor"]
    end
    
    subgraph "Facade Layer"
        ExecutionDAOFacade["ExecutionDAOFacade"]
    end
    
    subgraph "DAO Interfaces"
        ExecutionDAO["ExecutionDAO"]
        IndexDAO["IndexDAO"]
        QueueDAO["QueueDAO"]
        PollDataDAO["PollDataDAO"]
        RateLimitingDAO["RateLimitingDAO"]
    end
    
    subgraph "Backend Implementations"
        PostgresExecutionDAO["PostgresExecutionDAO"]
        RedisExecutionDAO["RedisExecutionDAO"]
        CassandraExecutionDAO["CassandraExecutionDAO"]
        PostgresQueueDAO["PostgresQueueDAO"]
    end
    
    WorkflowExecutor --> ExecutionDAOFacade
    
    ExecutionDAOFacade --> ExecutionDAO
    ExecutionDAOFacade --> IndexDAO
    ExecutionDAOFacade --> QueueDAO
    ExecutionDAOFacade --> PollDataDAO
    ExecutionDAOFacade --> RateLimitingDAO
    
    ExecutionDAO --- PostgresExecutionDAO
    ExecutionDAO --- RedisExecutionDAO
    ExecutionDAO --- CassandraExecutionDAO
    QueueDAO --- PostgresQueueDAO
```

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:70-79](), [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:48-49](), [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:45-46](), [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java:46-47]()

## ExecutionDAOFacade

The `ExecutionDAOFacade` is a critical component that manages the "dual-write" and "dual-read" logic between the primary execution storage and the indexing engine. It ensures that when a workflow or task is updated, the search index is also kept in sync.

### Dual-Write Pattern
When updating a workflow, the facade writes to the `ExecutionDAO` (the source of truth) and then triggers an update to the `IndexDAO`. This indexing can be configured to happen asynchronously using a `ScheduledThreadPoolExecutor` to minimize latency on the execution path.

[core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:101-112]()

### Dual-Read Strategy
The facade provides a fallback mechanism during retrieval. In `getWorkflowModel`, if a workflow is not found in the primary `ExecutionDAO`, the facade attempts to fetch it from the `IndexDAO`. This is often used to retrieve archived workflows that have been purged from the primary store.

[core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:153-160]()

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63-134](), [core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java:98-112]()

## External Payload Storage

Conductor handles large JSON payloads by externalizing them when they exceed configured thresholds. This prevents the primary database from becoming bloated with large blobs.

*   **Thresholds:** Configured via `ConductorProperties` for task/workflow inputs and outputs. [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:99-123]()
*   **Verification:** The `ExternalPayloadStorageUtils` class checks payload sizes and uploads them to external storage (like S3) if they exceed the limit. [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:91-131]()
*   **Transparent Retrieval:** When `ExecutionDAOFacade` fetches a workflow or task, it automatically calls `populateWorkflowAndTaskPayloadData` to check for `externalInputPayloadStoragePath` and download the payload if necessary. [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:136-139]()

### Large Payload Flow
The following sequence shows how `ExternalPayloadStorageUtils` interacts with the `ExternalPayloadStorage` interface.

```mermaid
sequenceDiagram
    participant Facade as "ExecutionDAOFacade"
    participant ExtUtil as "ExternalPayloadStorageUtils"
    participant S3 as "ExternalPayloadStorage (S3/GCS)"

    Facade->>ExtUtil: verifyAndUpload(entity, payloadType)
    ExtUtil->>ExtUtil: Check threshold (properties)
    ExtUtil->>S3: upload(path, inputStream, size)
    S3-->>ExtUtil: Storage Location
    ExtUtil-->>Facade: Update entity with external path
```

**Sources:** [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:43-91](), [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java:29-30]()

## Key Persistence Components

| Component | Interface/Class | Responsibility |
| :--- | :--- | :--- |
| **Execution State** | `ExecutionDAO` | Stores the runtime state of `WorkflowModel` and `TaskModel`. [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java]() |
| **Search Index** | `IndexDAO` | Provides high-performance search across workflow summaries and task logs. [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java]() |
| **Queuing** | `QueueDAO` | Manages the internal queues used for task scheduling and worker polling. [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:22]() |
| **Facade** | `ExecutionDAOFacade` | Orchestrates operations across multiple DAOs and handles payload externalization. [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63]() |
| **Payload Management** | `ExternalPayloadStorage` | Interface for offloading large JSON data to external object stores. [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java:29]() |

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:70-79](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:22]()

## Related Pages
- [Data Access Layer](#4.1) — Detailed documentation of the DAO interfaces (ExecutionDAO, MetadataDAO, QueueDAO).
- [Backend Implementations](#4.2) — Specific details on Redis, Postgres, MySQL, Cassandra, and SQLite.
- [Search and Indexing](#4.3) — How IndexDAO, Elasticsearch, and OpenSearch are utilized for searching.
- [Data Models](#3) — Understanding the `WorkflowModel` and `TaskModel` objects being persisted.

---

