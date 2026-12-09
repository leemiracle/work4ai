# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [clients/python/READTHEDOCS.md](clients/python/READTHEDOCS.md)
- [clients/python/docs/Makefile](clients/python/docs/Makefile)
- [clients/python/docs/best_practices.rst](clients/python/docs/best_practices.rst)
- [clients/python/docs/conf.py](clients/python/docs/conf.py)
- [clients/python/docs/fulltext_guide.rst](clients/python/docs/fulltext_guide.rst)
- [clients/python/docs/orm_guide.rst](clients/python/docs/orm_guide.rst)
- [clients/python/docs/quickstart.rst](clients/python/docs/quickstart.rst)
- [clients/python/docs/requirements.txt](clients/python/docs/requirements.txt)
- [clients/python/docs/vector_guide.rst](clients/python/docs/vector_guide.rst)
- [clients/python/matrixone/account.py](clients/python/matrixone/account.py)
- [clients/python/matrixone/pitr.py](clients/python/matrixone/pitr.py)
- [clients/python/matrixone/pubsub.py](clients/python/matrixone/pubsub.py)
- [clients/python/matrixone/restore.py](clients/python/matrixone/restore.py)
- [clients/python/matrixone/snapshot.py](clients/python/matrixone/snapshot.py)
- [clients/python/matrixone/sqlalchemy_ext/vector_index.py](clients/python/matrixone/sqlalchemy_ext/vector_index.py)
- [cmd/mo-service/config.go](cmd/mo-service/config.go)
- [cmd/mo-service/config_test.go](cmd/mo-service/config_test.go)
- [cmd/mo-service/debug.go](cmd/mo-service/debug.go)
- [cmd/mo-service/debug_test.go](cmd/mo-service/debug_test.go)
- [cmd/mo-service/launch.go](cmd/mo-service/launch.go)
- [cmd/mo-service/main.go](cmd/mo-service/main.go)
- [cmd/mo-service/proxy_startup_test.go](cmd/mo-service/proxy_startup_test.go)
- [cmd/mo-service/setup.go](cmd/mo-service/setup.go)
- [pkg/config/configuration.go](pkg/config/configuration.go)
- [pkg/config/mongodb_test.go](pkg/config/mongodb_test.go)
- [pkg/embed/config.go](pkg/embed/config.go)
- [pkg/embed/config_test.go](pkg/embed/config_test.go)
- [pkg/embed/operator_test.go](pkg/embed/operator_test.go)
- [pkg/fileservice/connections_profile.go](pkg/fileservice/connections_profile.go)
- [pkg/fileservice/error_test.go](pkg/fileservice/error_test.go)
- [pkg/fileservice/reader_writer_file_service.go](pkg/fileservice/reader_writer_file_service.go)
- [pkg/frontend/mongodb_test.go](pkg/frontend/mongodb_test.go)
- [pkg/frontend/mysql_buffer.go](pkg/frontend/mysql_buffer.go)
- [pkg/frontend/mysql_buffer_test.go](pkg/frontend/mysql_buffer_test.go)
- [pkg/frontend/server.go](pkg/frontend/server.go)
- [pkg/pb/timestamp/timestamp.pb.go](pkg/pb/timestamp/timestamp.pb.go)
- [pkg/perfcounter/http_test.go](pkg/perfcounter/http_test.go)
- [pkg/sql/mongodb/model.go](pkg/sql/mongodb/model.go)
- [pkg/sql/plan/deepcopy_mongodb_test.go](pkg/sql/plan/deepcopy_mongodb_test.go)
- [pkg/txn/clock/hlc.go](pkg/txn/clock/hlc.go)
- [pkg/txn/clock/types.go](pkg/txn/clock/types.go)
- [pkg/util/trace/config.go](pkg/util/trace/config.go)
- [pkg/util/trace/impl/motrace/Aggr_test.go](pkg/util/trace/impl/motrace/Aggr_test.go)
- [pkg/util/trace/impl/motrace/buffer_pipe_test.go](pkg/util/trace/impl/motrace/buffer_pipe_test.go)
- [pkg/util/trace/impl/motrace/config.go](pkg/util/trace/impl/motrace/config.go)
- [pkg/util/trace/impl/motrace/ptrace.go](pkg/util/trace/impl/motrace/ptrace.go)
- [pkg/util/trace/impl/motrace/report_log.go](pkg/util/trace/impl/motrace/report_log.go)
- [pkg/util/trace/impl/motrace/report_statement.go](pkg/util/trace/impl/motrace/report_statement.go)
- [pkg/util/trace/impl/motrace/report_statement_test.go](pkg/util/trace/impl/motrace/report_statement_test.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array.go](pkg/util/trace/impl/motrace/statistic/stats_array.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array_test.go](pkg/util/trace/impl/motrace/statistic/stats_array_test.go)
- [pkg/util/trace/impl/motrace/trace.go](pkg/util/trace/impl/motrace/trace.go)
- [pkg/util/trace/trace.go](pkg/util/trace/trace.go)
- [proto/timestamp.proto](proto/timestamp.proto)
- [test/distributed/cases/log/query_stats.result](test/distributed/cases/log/query_stats.result)
- [test/distributed/cases/log/query_stats.sql](test/distributed/cases/log/query_stats.sql)

</details>



## Purpose and Scope

This document provides a high-level overview of MatrixOne's distributed database architecture. MatrixOne is a MySQL-compatible distributed SQL database with separated compute and storage layers. This page covers the major system components, their interactions, and the overall data flow from client query to result.

MatrixOne is designed as a hyper-converged **HSTAP engine** that handles transactional (OLTP), analytical (OLAP), full-text search, and vector search workloads in a single unified system [README.md:66-71]().

For detailed information on specific subsystems:
- Service deployment and configuration: see [Architecture and Deployment](#2)
- SQL processing pipeline: see [SQL Processing Pipeline](#3)
- Storage engine internals: see [Storage and Transaction Management](#4)
- Cluster coordination: see [Distributed Coordination](#5)

## System Architecture

MatrixOne implements a cloud-native architecture with three main service types: Compute Nodes (CN), Transaction Nodes (TN), and Log Service. All services are built from a single `mo-service` binary, differentiated by configuration at startup.

```mermaid
graph TB
    subgraph "Client Layer"
        Client["MySQL Client"]
    end
    
    subgraph "CN Service - Compute Nodes"
        Frontend["Frontend Server<br/>pkg/frontend.MOServer"]
        Session["Session Manager<br/>Session struct"]
        Parser["SQL Parser<br/>pkg/sql/parsers"]
        QueryBuilder["Query Builder<br/>pkg/sql/plan.QueryBuilder"]
        Planner["Query Planner<br/>pkg/sql/plan"]
        Compile["Compile<br/>pkg/sql/compile.Compile"]
        Executor["Pipeline Executor<br/>pkg/vm/pipeline"]
        DistTAE["Distributed TAE<br/>pkg/vm/engine/disttae"]
    end
    
    subgraph "TN Service - Transaction Node"
        LocalTAE["Local TAE<br/>tae/db"]
        TxnMgr["Transaction Manager<br/>txn.TxnOperator"]
        Logtail["Logtail Manager<br/>Logtail Generation"]
        Checkpoint["Checkpoint Runner"]
    end
    
    subgraph "Log Service"
        HAKeeper["HAKeeper<br/>Cluster State Manager"]
        TSO["Timestamp Oracle<br/>TSO"]
    end
    
    subgraph "Shared Storage"
        S3["S3 Object Storage<br/>fileservice.FileService"]
    end
    
    Client -->|"SQL Query"| Frontend
    Frontend --> Session
    Session --> Parser
    Parser --> QueryBuilder
    QueryBuilder --> Planner
    Planner --> Compile
    Compile --> Executor
    Executor --> DistTAE
    
    DistTAE -->|"Read/Write"| TxnMgr
    TxnMgr --> LocalTAE
    LocalTAE --> S3
    
    DistTAE -->|"Timestamp"| TSO
    Executor -->|"Logtail Subscribe"| Logtail
    Logtail -->|"Push Updates"| DistTAE
    
    LocalTAE --> Checkpoint
    Checkpoint --> S3
    
    CNService["CN Service"] -.->|"Heartbeat"| HAKeeper
    TNService["TN Service"] -.->|"Heartbeat"| HAKeeper
```

**Sources:** [cmd/mo-service/main.go:211-230](), [cmd/mo-service/config.go:58-64](), [pkg/frontend/server.go:72-84]()

## Major Components

### Frontend Layer

The frontend layer implements the MySQL wire protocol and manages client connections. The `MOServer` manages the lifecycle of listeners and dispatches connections to the `RoutineManager` [pkg/frontend/server.go:72-126]().

**Key structures:**
- `MOServer` in [pkg/frontend/server.go:72-84]() - Main server struct handling listeners and connection acceptance.
- `Session` - per-connection state management including transaction context and variables.
- `Conn` in [pkg/frontend/mysql_buffer.go:202-246]() - Manages the underlying network connection and MySQL packet buffering.
- `BufferAllocator` in [pkg/frontend/mysql_buffer.go:57-60]() - Custom allocator for session buffers to minimize GC pressure.

The frontend receives SQL commands, handles authentication, and maintains session state. It also includes a `StatementInfo` structure used for observability and tracing of SQL execution [pkg/util/trace/impl/motrace/report_statement.go:178-217]().

**Sources:** [pkg/frontend/server.go:72-126](), [pkg/frontend/mysql_buffer.go:202-246](), [pkg/util/trace/impl/motrace/report_statement.go:178-217]()

### SQL Processing Pipeline

The SQL processing pipeline transforms SQL text through multiple stages, leveraging the `Compile` struct to bridge planning and execution.

```mermaid
graph LR
    SQL["SQL Text"] --> Parse["Parser<br/>mysql.Parse"]
    Parse --> AST["AST<br/>tree.Statement"]
    AST --> Build["Query Builder<br/>QueryBuilder.buildSelect"]
    Build --> LogicalPlan["Logical Plan<br/>plan.Query"]
    LogicalPlan --> Optimize["Optimizer<br/>Optimization Rules"]
    Optimize --> Compile["Compile<br/>Compile.compileQuery"]
    Compile --> Scopes["Execution Scopes<br/>Scope with RootOp"]
    Scopes --> Execute["Execute<br/>pipeline.Run"]
    Execute --> Results["Result Batch"]
```

1. **Parsing**: Lexical and syntactic analysis produces an AST.
2. **Query Building**: Converts AST to logical plan nodes, performing expression binding and name resolution.
3. **Optimization**: Applies rule-based and cost-based optimizations. MatrixOne uses a `StatsArray` to track resource consumption and costs [pkg/util/trace/impl/motrace/statistic/stats_array.go:30-74]().
4. **Compilation**: The `Compile` struct converts logical plans to executable `Scope` trees.
5. **Execution**: Scopes execute using pipeline-style operators processing columnar batches.

**Sources:** [pkg/util/trace/impl/motrace/statistic/stats_array.go:30-74](), [pkg/util/trace/impl/motrace/report_statement.go:70-94]()

### Storage Engine Architecture

MatrixOne uses a distributed storage architecture with separation of compute and storage.

**Distributed TAE (CN-side):**
- Implements the `engine.Engine` interface.
- Provides transaction-aware table access.
- `PartitionState` maintains in-memory indexes of visible data and tombstones, updated via logtail consumption.

**Local TAE (TN-side):**
- Manages persistent storage of data blocks and tombstones in S3 using the `FileService` abstraction [pkg/config/configuration.go:31]().
- Generates logtails for CN consumption.
- Handles transaction commit and periodic checkpointing.

**Sources:** [pkg/config/configuration.go:31-41](), [cmd/mo-service/config.go:117-126]()

## Transaction Processing

MatrixOne implements distributed MVCC with snapshot isolation. Transactions are identified by a 16-byte `TransactionID` [pkg/util/trace/impl/motrace/report_statement.go:180]().

**Transaction components:**
- `TxnOperator`: Manages transaction lifecycle and 2PC coordination.
- `TSO` (Timestamp Oracle): Provides globally ordered timestamps for snapshot and commit isolation.
- `Workspace`: Buffers uncommitted writes on the CN node.
- `StatsArray`: Tracks transaction-level statistics such as `S3IOInputCount`, `MemorySize`, and `CU` (Compute Units) [pkg/util/trace/impl/motrace/statistic/stats_array.go:55-74]().

**Sources:** [pkg/util/trace/impl/motrace/statistic/stats_array.go:55-74](), [pkg/util/trace/impl/motrace/report_statement.go:178-182]()

## Observability and Tracing

MatrixOne includes a robust tracing system (`motrace`) that captures detailed information about statement execution and resource usage.

| Field | Description | Source |
| :--- | :--- | :--- |
| `StatementID` | Unique identifier for a SQL statement | [pkg/util/trace/impl/motrace/report_statement.go:179]() |
| `StatsArray` | Array of metrics (CPU, IO, Memory, CU) | [pkg/util/trace/impl/motrace/statistic/stats_array.go:30]() |
| `TraceID` | 16-byte identifier for a distributed trace | [pkg/util/trace/config.go:38]() |
| `SpanID` | 8-byte identifier for a specific execution span | [pkg/util/trace/config.go:54]() |

The `StatementInfo` struct captures metadata such as `Account`, `User`, `Database`, and execution metrics like `RowsRead` and `BytesScan` [pkg/util/trace/impl/motrace/report_statement.go:178-214]().

**Sources:** [pkg/util/trace/impl/motrace/report_statement.go:178-214](), [pkg/util/trace/config.go:38-76](), [pkg/util/trace/impl/motrace/statistic/stats_array.go:30-83]()

## Configuration and Bootstrapping

The `mo-service` binary is the entry point for all MatrixOne services. It loads configuration from TOML files [cmd/mo-service/main.go:66-67]().

- `Config` struct: Contains configuration for all service types (CN, TN, LogService, Proxy) [cmd/mo-service/config.go:100-164]().
- `ParameterUnit`: A shared structure containing global parameters like `StorageEngine`, `TxnClient`, and `FileService` [pkg/frontend/server.go:81]().
- `HAKeeperClient`: Used by services to communicate with the HAKeeper for cluster coordination [cmd/mo-service/config.go:115-116]().

**Sources:** [cmd/mo-service/main.go:66-149](), [cmd/mo-service/config.go:100-183](), [pkg/frontend/server.go:72-84]()

---

# Page: Architecture and Deployment

# Architecture and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/mo-service/config.go](cmd/mo-service/config.go)
- [cmd/mo-service/config_test.go](cmd/mo-service/config_test.go)
- [cmd/mo-service/debug.go](cmd/mo-service/debug.go)
- [cmd/mo-service/debug_test.go](cmd/mo-service/debug_test.go)
- [cmd/mo-service/launch.go](cmd/mo-service/launch.go)
- [cmd/mo-service/main.go](cmd/mo-service/main.go)
- [cmd/mo-service/proxy_startup_test.go](cmd/mo-service/proxy_startup_test.go)
- [cmd/mo-service/setup.go](cmd/mo-service/setup.go)
- [pkg/cnservice/server.go](pkg/cnservice/server.go)
- [pkg/cnservice/server_heartbeat.go](pkg/cnservice/server_heartbeat.go)
- [pkg/cnservice/server_task.go](pkg/cnservice/server_task.go)
- [pkg/cnservice/types.go](pkg/cnservice/types.go)
- [pkg/config/configuration.go](pkg/config/configuration.go)
- [pkg/config/mongodb_test.go](pkg/config/mongodb_test.go)
- [pkg/embed/config.go](pkg/embed/config.go)
- [pkg/embed/config_test.go](pkg/embed/config_test.go)
- [pkg/embed/operator_test.go](pkg/embed/operator_test.go)
- [pkg/fileservice/connections_profile.go](pkg/fileservice/connections_profile.go)
- [pkg/fileservice/error_test.go](pkg/fileservice/error_test.go)
- [pkg/fileservice/reader_writer_file_service.go](pkg/fileservice/reader_writer_file_service.go)
- [pkg/frontend/mongodb_test.go](pkg/frontend/mongodb_test.go)
- [pkg/frontend/mysql_buffer.go](pkg/frontend/mysql_buffer.go)
- [pkg/frontend/mysql_buffer_test.go](pkg/frontend/mysql_buffer_test.go)
- [pkg/frontend/server.go](pkg/frontend/server.go)
- [pkg/frontend/test/txn_mock.go](pkg/frontend/test/txn_mock.go)
- [pkg/pb/timestamp/timestamp.pb.go](pkg/pb/timestamp/timestamp.pb.go)
- [pkg/perfcounter/http_test.go](pkg/perfcounter/http_test.go)
- [pkg/proxy/bootstrap.go](pkg/proxy/bootstrap.go)
- [pkg/proxy/bootstrap_test.go](pkg/proxy/bootstrap_test.go)
- [pkg/proxy/server.go](pkg/proxy/server.go)
- [pkg/sql/compile/compileService.go](pkg/sql/compile/compileService.go)
- [pkg/sql/compile/reuse.go](pkg/sql/compile/reuse.go)
- [pkg/sql/mongodb/model.go](pkg/sql/mongodb/model.go)
- [pkg/sql/plan/deepcopy_mongodb_test.go](pkg/sql/plan/deepcopy_mongodb_test.go)
- [pkg/txn/client/client.go](pkg/txn/client/client.go)
- [pkg/txn/client/client_test.go](pkg/txn/client/client_test.go)
- [pkg/txn/client/operator.go](pkg/txn/client/operator.go)
- [pkg/txn/client/operator_test.go](pkg/txn/client/operator_test.go)
- [pkg/txn/client/types.go](pkg/txn/client/types.go)
- [pkg/txn/clock/hlc.go](pkg/txn/clock/hlc.go)
- [pkg/txn/clock/types.go](pkg/txn/clock/types.go)
- [pkg/util/trace/config.go](pkg/util/trace/config.go)
- [pkg/util/trace/impl/motrace/Aggr_test.go](pkg/util/trace/impl/motrace/Aggr_test.go)
- [pkg/util/trace/impl/motrace/buffer_pipe_test.go](pkg/util/trace/impl/motrace/buffer_pipe_test.go)
- [pkg/util/trace/impl/motrace/config.go](pkg/util/trace/impl/motrace/config.go)
- [pkg/util/trace/impl/motrace/ptrace.go](pkg/util/trace/impl/motrace/ptrace.go)
- [pkg/util/trace/impl/motrace/report_log.go](pkg/util/trace/impl/motrace/report_log.go)
- [pkg/util/trace/impl/motrace/report_statement.go](pkg/util/trace/impl/motrace/report_statement.go)
- [pkg/util/trace/impl/motrace/report_statement_test.go](pkg/util/trace/impl/motrace/report_statement_test.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array.go](pkg/util/trace/impl/motrace/statistic/stats_array.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array_test.go](pkg/util/trace/impl/motrace/statistic/stats_array_test.go)
- [pkg/util/trace/impl/motrace/trace.go](pkg/util/trace/impl/motrace/trace.go)
- [pkg/util/trace/trace.go](pkg/util/trace/trace.go)
- [pkg/vm/engine/entire_engine.go](pkg/vm/engine/entire_engine.go)
- [pkg/vm/engine/entire_engine_test.go](pkg/vm/engine/entire_engine_test.go)
- [proto/timestamp.proto](proto/timestamp.proto)
- [test/distributed/cases/log/query_stats.result](test/distributed/cases/log/query_stats.result)
- [test/distributed/cases/log/query_stats.sql](test/distributed/cases/log/query_stats.sql)

</details>



This document describes the overall system architecture of MatrixOne, the different service types that compose the cluster, and how they are deployed and coordinated. It focuses on the service-level architecture, explaining how CN (Compute Node), TN (Transaction Node), LOG (Log Service), and Proxy services work together.

For details on SQL query processing within CN nodes, see [SQL Processing Pipeline](#3). For storage engine internals and transaction management, see [Storage and Transaction Management](#4). For distributed coordination mechanisms, see [Distributed Coordination](#5).

---

## Service Types and the mo-service Binary

MatrixOne uses a **single binary architecture** where all service types are launched from the same `mo-service` executable. The service type is determined by configuration at startup.

### Service Type Enumeration

The system defines several service types in `metadata.ServiceType`:

```mermaid
graph TB
    Binary["mo-service binary<br/>(cmd/mo-service/main.go)"]
    
    Binary -->|ServiceType=CN| CN["CN Service<br/>metadata.CNStore"]
    Binary -->|ServiceType=TN| TN["TN Service<br/>metadata.TNService"]
    Binary -->|ServiceType=LOG| LOG["Log Service<br/>logservice.Store"]
    Binary -->|ServiceType=PROXY| PROXY["Proxy Service<br/>proxy.Server"]
    Binary -->|ServiceType=PYTHON_UDF| UDF["Python UDF Service<br/>pythonservice.Config"]
    
    CN --> CNComponents["• Frontend: MySQL Protocol<br/>• Engine: disttae.Engine<br/>• Query Processing"]
    TN --> TNComponents["• TAE: Local Storage<br/>• Transaction Manager<br/>• Logtail Generator"]
    LOG --> LOGComponents["• HAKeeper: Cluster State<br/>• TSO: Timestamp Oracle<br/>• Raft: Consensus"]
    PROXY --> ProxyComponents["• Load Balancer<br/>• Connection Router"]
```

**Sources:**
- [cmd/mo-service/main.go:81-149]()
- [cmd/mo-service/config.go:58-64]()
- [pkg/cnservice/types.go:134-172]()
- [pkg/pb/metadata/metadata.proto]()

### Binary Launch and Configuration

The `main` function in `mo-service` parses the configuration (via `-cfg` or `-launch` flags) and initializes the requested service type. The `Config` struct in `cmd/mo-service/config.go` holds the union of configurations for all service types.

```mermaid
sequenceDiagram
    participant Main as "cmd/mo-service/main.go"
    participant Config as "NewConfig()"
    participant Launcher as "startService()"
    participant Service as "cnservice/tnservice/etc."
    
    Main->>Main: flag.Parse()
    Main->>Config: Initialize defaults
    Main->>Main: parseConfigFromFile(configFile)
    Main->>Launcher: startService(ctx, cfg, stopper, shutdownC)
    
    Launcher->>Launcher: cfg.getServiceType()
    
    alt ServiceType == CN
        Launcher->>Service: cnservice.NewService(...)
    else ServiceType == TN
        Launcher->>Service: tnservice.NewService(...)
    else ServiceType == LOG
        Launcher->>Service: logservice.NewService(...)
    else ServiceType == PROXY
        Launcher->>Service: proxy.NewServer(...)
    end
```

**Sources:**
- [cmd/mo-service/main.go:81-145]()
- [cmd/mo-service/config.go:100-163]()
- [cmd/mo-service/main.go:195-212]()

For details, see [Service Types and Configuration](#2.1).

---

## Compute Node (CN) Architecture

The CN service handles query processing, acting as the compute layer that is separated from storage. It is responsible for accepting MySQL connections, parsing SQL, and executing queries against the distributed engine.

### CN Service Structure

The `cnservice.Service` is the top-level container for a CN node. It initializes the `frontend.MOServer` for protocol handling and the `disttae.Engine` for data access.

```mermaid
graph TB
    subgraph "cnservice.service (pkg/cnservice/server.go)"
        CNService["service struct"]
        CNService --> Metadata["metadata: metadata.CNStore<br/>(UUID, Role)"]
        CNService --> PU["pu: *config.ParameterUnit"]
        CNService --> Frontend["mo: *frontend.MOServer"]
        CNService --> Engine["engine: engine.Engine<br/>(disttae.Engine)"]
        CNService --> TxnClient["txnClient: client.TxnClient"]
        CNService --> LockService["lockService: lockservice.LockService"]
    end

    subgraph "disttae.Engine (pkg/vm/engine/disttae)"
        DistEngine["Engine struct"]
        DistEngine --> Catalog["catalog: *cache.CatalogCache"]
        DistEngine --> PushClient["pClient: PushClient"]
    end

    CNService -.->|uses| DistEngine
    Frontend -->|receives| MySQL["MySQL Client Connection"]
```

**Sources:**
- [pkg/cnservice/server.go:153-167]()
- [pkg/cnservice/server.go:192-202]()
- [pkg/cnservice/types.go:134-172]()
- [pkg/vm/engine/disttae/engine.go]()

### CN Components

| Component | Type | Responsibility |
|-----------|------|----------------|
| `MOServer` | `frontend.MOServer` | Manages MySQL protocol listeners and `RoutineManager`. |
| `TxnClient` | `client.TxnClient` | Entry point for creating `TxnOperator` to handle read/write requests. |
| `Engine` | `disttae.Engine` | CN-side storage engine that interacts with S3 and consumes TN logtails. |
| `LockService` | `lockservice.LockService` | Handles pessimistic locking coordination. |

**Sources:**
- [pkg/cnservice/server.go:113-205]()
- [pkg/txn/client/types.go:63-91]()
- [pkg/frontend/server.go:72-84]()

---

## Transaction Node (TN) Architecture

The TN service (formerly DN) is the transaction coordinator and metadata manager. It maintains the Write-Ahead Log (WAL) and manages the TAE (Transactional Analytical Engine) storage.

### TN Responsibilities
- **Transaction Coordination**: Handles `Commit` and `Rollback` requests from CNs.
- **Logtail Generation**: Captures committed changes and pushes them to CNs to maintain cache coherence.
- **Checkpointing**: Flushes in-memory data to S3 and creates checkpoints to truncate the WAL.

For details on how data propagates from TN to CN, see [Distributed Data Flow](#2.2).

---

## Proxy Service

The Proxy service acts as a tenant-aware gateway for MySQL clients. It decouples client connections from specific CN nodes, allowing for seamless connection migration and load balancing.

```mermaid
graph LR
    Client["MySQL Client"] --> Proxy["Proxy Service<br/>(pkg/proxy)"]
    Proxy --> CN1["CN Node 1"]
    Proxy --> CN2["CN Node 2"]
    Proxy --> CN3["CN Node 3"]

    HAKeeper["HAKeeper"] -.->|Cluster Topology| Proxy
```

**Sources:**
- [cmd/mo-service/config.go:124-125]()
- [pkg/proxy/server.go]()

For details, see [Proxy Service](#2.3).

---

## Distributed Coordination

The cluster is coordinated by the **Log Service**, which hosts the **HAKeeper**.

### HAKeeper and Heartbeats
Every service (CN, TN, Proxy) sends periodic heartbeats to the HAKeeper. The HAKeeper maintains the cluster's authoritative state and issues commands (e.g., "start service", "stop service") to nodes.

### Timestamp Oracle (TSO)
The Log Service provides a globally monotonic timestamp via the TSO, which is used by `client.TxnClient` to assign snapshot and commit timestamps to transactions.

**Sources:**
- [pkg/cnservice/server.go:203-205]()
- [pkg/txn/client/client.go:131-135]()
- [pkg/logservice/service.go]()

---

## Deployment Topology

A typical MatrixOne deployment involves multiple CNs for compute scaling and a Log Service cluster for high availability.

| Component | Scalability | Persistence |
|-----------|-------------|-------------|
| **CN** | Horizontal (Stateless) | Memory Cache only |
| **TN** | Single Active (per Shard) | WAL (Local) + Data (S3) |
| **Log Service** | Raft Group (usually 3 nodes) | Raft Log (Local) |
| **Proxy** | Horizontal | None |

**Sources:**
- [cmd/mo-service/launch.go]()
- [cmd/mo-service/config.go:68-81]()

---

# Page: Service Types and Configuration

# Service Types and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/mo-service/config.go](cmd/mo-service/config.go)
- [cmd/mo-service/config_test.go](cmd/mo-service/config_test.go)
- [cmd/mo-service/debug.go](cmd/mo-service/debug.go)
- [cmd/mo-service/debug_test.go](cmd/mo-service/debug_test.go)
- [cmd/mo-service/launch.go](cmd/mo-service/launch.go)
- [cmd/mo-service/main.go](cmd/mo-service/main.go)
- [cmd/mo-service/proxy_startup_test.go](cmd/mo-service/proxy_startup_test.go)
- [cmd/mo-service/setup.go](cmd/mo-service/setup.go)
- [pkg/cnservice/server.go](pkg/cnservice/server.go)
- [pkg/cnservice/server_heartbeat.go](pkg/cnservice/server_heartbeat.go)
- [pkg/cnservice/server_task.go](pkg/cnservice/server_task.go)
- [pkg/cnservice/types.go](pkg/cnservice/types.go)
- [pkg/config/configuration.go](pkg/config/configuration.go)
- [pkg/config/mongodb_test.go](pkg/config/mongodb_test.go)
- [pkg/embed/config.go](pkg/embed/config.go)
- [pkg/embed/config_test.go](pkg/embed/config_test.go)
- [pkg/embed/operator_test.go](pkg/embed/operator_test.go)
- [pkg/fileservice/connections_profile.go](pkg/fileservice/connections_profile.go)
- [pkg/fileservice/error_test.go](pkg/fileservice/error_test.go)
- [pkg/fileservice/reader_writer_file_service.go](pkg/fileservice/reader_writer_file_service.go)
- [pkg/frontend/mongodb_test.go](pkg/frontend/mongodb_test.go)
- [pkg/frontend/mysql_buffer.go](pkg/frontend/mysql_buffer.go)
- [pkg/frontend/mysql_buffer_test.go](pkg/frontend/mysql_buffer_test.go)
- [pkg/frontend/server.go](pkg/frontend/server.go)
- [pkg/frontend/test/txn_mock.go](pkg/frontend/test/txn_mock.go)
- [pkg/pb/timestamp/timestamp.pb.go](pkg/pb/timestamp/timestamp.pb.go)
- [pkg/perfcounter/http_test.go](pkg/perfcounter/http_test.go)
- [pkg/proxy/bootstrap.go](pkg/proxy/bootstrap.go)
- [pkg/proxy/bootstrap_test.go](pkg/proxy/bootstrap_test.go)
- [pkg/proxy/server.go](pkg/proxy/server.go)
- [pkg/sql/compile/compileService.go](pkg/sql/compile/compileService.go)
- [pkg/sql/compile/reuse.go](pkg/sql/compile/reuse.go)
- [pkg/sql/mongodb/model.go](pkg/sql/mongodb/model.go)
- [pkg/sql/plan/deepcopy_mongodb_test.go](pkg/sql/plan/deepcopy_mongodb_test.go)
- [pkg/tnservice/cfg.go](pkg/tnservice/cfg.go)
- [pkg/tnservice/factory.go](pkg/tnservice/factory.go)
- [pkg/tnservice/service_ports_test.go](pkg/tnservice/service_ports_test.go)
- [pkg/txn/client/client.go](pkg/txn/client/client.go)
- [pkg/txn/client/client_test.go](pkg/txn/client/client_test.go)
- [pkg/txn/client/operator.go](pkg/txn/client/operator.go)
- [pkg/txn/client/operator_test.go](pkg/txn/client/operator_test.go)
- [pkg/txn/client/types.go](pkg/txn/client/types.go)
- [pkg/txn/clock/hlc.go](pkg/txn/clock/hlc.go)
- [pkg/txn/clock/types.go](pkg/txn/clock/types.go)
- [pkg/util/trace/config.go](pkg/util/trace/config.go)
- [pkg/util/trace/impl/motrace/Aggr_test.go](pkg/util/trace/impl/motrace/Aggr_test.go)
- [pkg/util/trace/impl/motrace/buffer_pipe_test.go](pkg/util/trace/impl/motrace/buffer_pipe_test.go)
- [pkg/util/trace/impl/motrace/config.go](pkg/util/trace/impl/motrace/config.go)
- [pkg/util/trace/impl/motrace/ptrace.go](pkg/util/trace/impl/motrace/ptrace.go)
- [pkg/util/trace/impl/motrace/report_log.go](pkg/util/trace/impl/motrace/report_log.go)
- [pkg/util/trace/impl/motrace/report_statement.go](pkg/util/trace/impl/motrace/report_statement.go)
- [pkg/util/trace/impl/motrace/report_statement_test.go](pkg/util/trace/impl/motrace/report_statement_test.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array.go](pkg/util/trace/impl/motrace/statistic/stats_array.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array_test.go](pkg/util/trace/impl/motrace/statistic/stats_array_test.go)
- [pkg/util/trace/impl/motrace/trace.go](pkg/util/trace/impl/motrace/trace.go)
- [pkg/util/trace/trace.go](pkg/util/trace/trace.go)
- [pkg/vm/engine/entire_engine.go](pkg/vm/engine/entire_engine.go)
- [pkg/vm/engine/entire_engine_test.go](pkg/vm/engine/entire_engine_test.go)
- [pkg/vm/engine/tae/options/cfg.go](pkg/vm/engine/tae/options/cfg.go)
- [pkg/vm/engine/tae/options/cfg_test.go](pkg/vm/engine/tae/options/cfg_test.go)
- [pkg/vm/engine/tae/options/options.go](pkg/vm/engine/tae/options/options.go)
- [pkg/vm/engine/tae/options/types.go](pkg/vm/engine/tae/options/types.go)
- [pkg/vm/engine/tae/testutils/config/options.go](pkg/vm/engine/tae/testutils/config/options.go)
- [proto/timestamp.proto](proto/timestamp.proto)
- [test/distributed/cases/log/query_stats.result](test/distributed/cases/log/query_stats.result)
- [test/distributed/cases/log/query_stats.sql](test/distributed/cases/log/query_stats.sql)

</details>



## Purpose and Scope

This page documents the different service types in MatrixOne and how they are configured through the `mo-service` binary. It covers the configuration structure, key parameters for each service type, and the service initialization process. MatrixOne follows a disaggregated architecture where compute, storage, and coordination are handled by specialized service types.

## The mo-service Binary

MatrixOne uses a single executable binary (`mo-service`) that can be launched in different modes. The service type is determined by the `service-type` field in the TOML configuration file.

**Supported Service Types:**

| Service Type | Enum Value | Purpose |
|--------------|-----------|---------|
| CN | `metadata.ServiceType_CN` | Compute node - handles query processing and SQL client connections |
| TN | `metadata.ServiceType_TN` | Transaction node - manages storage, transactions, and persistent data |
| LOG | `metadata.ServiceType_LOG` | Log service - provides cluster coordination via HAKeeper and Raft-based WAL |
| PROXY | `metadata.ServiceType_PROXY` | Proxy service - load balancing and connection routing |
| PYTHON_UDF | `metadata.ServiceType_PYTHON_UDF` | Python UDF service - executes Python user-defined functions |

Sources: [cmd/mo-service/config.go:58-64](), [pkg/pb/metadata/metadata.pb.go]()

### Service Type Selection Flow

The `main` function in `mo-service` acts as the entry point, dispatching to specific service starters based on the configuration.

```mermaid
graph TD
    Start["mo-service main()"] --> ParseConfig["parseConfigFromFile()"]
    ParseConfig --> GetServiceType["cfg.getServiceType()"]
    GetServiceType --> ValidateType{"Valid service-type?"}
    
    ValidateType -->|"CN"| StartCN["startCNService()"]
    ValidateType -->|"TN"| StartTN["startTNService()"]
    ValidateType -->|"LOG"| StartLOG["startLogService()"]
    ValidateType -->|"PROXY"| StartPROXY["startProxyService()"]
    ValidateType -->|"PYTHON_UDF"| StartPython["startPythonUdfService()"]
    ValidateType -->|Invalid| Error["Panic(invalid type)"]
    
    StartCN --> RunCN["cnservice.NewService()"]
    StartTN --> RunTN["tnservice.NewService()"]
    StartLOG --> RunLOG["logservice.NewService()"]
```

Sources: [cmd/mo-service/main.go:81-149](), [cmd/mo-service/main.go:207-268]()

## Configuration Structure

The main configuration structure `Config` in `cmd/mo-service` aggregates all service-specific configurations.

### Configuration Entity Mapping

This diagram maps the high-level TOML configuration sections to the internal Go structures that represent them.

```mermaid
classDiagram
    class Config {
        +string ServiceType
        +string DataDir
        +cnservice.Config CN
        +tnservice.Config TN
        +logservice.Config LogService
        +proxy.Config ProxyConfig
        +pythonservice.Config PythonUdfServerConfig
        +fileservice.Config[] FileServices
        +logservice.HAKeeperClientConfig HAKeeperClient
    }
    class ParameterUnit {
        +FrontendParameters SV
        +Engine Engine
        +TxnClient TxnClient
    }
    Config --* ParameterUnit : Initializes
```

Sources: [cmd/mo-service/config.go:99-163](), [pkg/config/configuration.go:42-47]()

### Configuration Loading Logic
Configuration is loaded via `parseConfigFromFile` which uses the `BurntSushi/toml` library to decode the file into the `Config` struct. Default values are populated by `NewConfig`.

Sources: [cmd/mo-service/config.go:166-183](), [cmd/mo-service/config.go:185-196]()

## CN Service Configuration

The CN (Compute Node) service handles query execution. It is configured via `cnservice.Config`.

### CN Service Components and responsibilities

| Component | Responsibility |
|-----------|----------------|
| `frontend.MOServer` | Handles MySQL protocol and client connections [pkg/frontend/server.go:72-84]() |
| `engine.Engine` | Provides access to distributed storage (usually `disttae`) [pkg/cnservice/types.go:89]() |
| `client.TxnClient` | Manages transaction lifecycle and coordination with TN [pkg/txn/client/types.go:63-91]() |
| `lockservice.LockService` | Handles distributed locking for pessimistic transactions [pkg/txn/client/operator.go:128-134]() |

Sources: [pkg/cnservice/server.go:153-201](), [pkg/cnservice/types.go:134-298]()

### Key CN Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `uuid` | string | Unique identifier for the CN store | - |
| `role` | string | CN role, e.g., "AP" or "TP" | - |
| `port-base` | int | Base port to derive service ports | - |
| `service-host` | string | Host IP for internal RPC communication | "127.0.0.1" |
| `engine.type` | string | Storage engine type (e.g., "distributed-tae") | - |

Sources: [pkg/cnservice/types.go:134-172]()

## TN Service Configuration

The TN (Transaction Node) service manages the Transactional Analytical Engine (TAE). It is the single point of truth for writes before they are persisted to S3.

### Key TN Configuration Parameters

TN configuration includes settings for the TAE engine, logtail pushing, and checkpoints.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ckp.flush-interval` | Duration | Interval for flushing data to S3 |
| `ckp.scan-interval` | Duration | Interval for scanning dirty blocks |
| `logtail.push-interval` | Duration | Frequency of logtail updates to CNs |

Sources: [pkg/tnservice/config.go]()

## Service Lifecycle Management

MatrixOne uses a `stopper.Stopper` to manage the lifecycle of services, ensuring clean shutdowns and resource release.

### Service Startup and Shutdown Sequence

```mermaid
sequenceDiagram
    participant M as main.go
    participant S as cnservice.Service
    participant F as frontend.MOServer
    participant T as txn.TxnClient

    M->>S: NewService(cfg)
    S->>T: NewTxnClient(...)
    S->>F: NewMOServer(...)
    M->>S: Start()
    S->>F: Start()
    Note over F: Listening for MySQL Clients
    
    M->>M: Wait for SIGTERM
    M->>S: Close()
    S->>F: Stop()
    S->>T: Close()
    Note over S: stopper.Stop() completes
```

Sources: [cmd/mo-service/main.go:147-149](), [pkg/cnservice/server.go:113-258](), [pkg/frontend/server.go:148-176]()

### Shutdown Details
When a signal (SIGTERM/SIGINT) is received, `waitSignalToStop` triggers. It dumps profiles (heap, goroutine) before calling `stopper.Stop()`, which sends cancellation signals to all registered background tasks.

Sources: [cmd/mo-service/main.go:151-193]()

## Transaction Client Configuration

The `TxnClient` is a critical component initialized within the CN service. It determines how transactions behave regarding consistency and performance.

| Option | Function | Description |
|--------|----------|-------------|
| `WithEnableSacrificingFreshness` | `txnClient.enableSacrificingFreshness` | Reduces latency by using latest received logtail TS instead of waiting for TSO |
| `WithEnableCNBasedConsistency` | `txnClient.enableCNBasedConsistency` | Ensures a CN sees its own previous writes across different sessions |
| `WithMaxActiveTxn` | `txnClient.maxActiveTxn` | Limits concurrent active transactions on a single CN |

Sources: [pkg/txn/client/client.go:106-183](), [pkg/txn/client/types.go:63-91]()

## TSO and Clock Configuration

MatrixOne supports different clock backends for timestamp generation, configured in the `Clock` section of the main TOML.

- **LOCAL**: Uses the local system clock.
- **HLC**: Hybrid Logical Clock, providing causal ordering in distributed environments.
- **MaxClockOffset**: Defines the maximum allowed drift between nodes (default 500ms).

Sources: [cmd/mo-service/config.go:132-140](), [pkg/txn/clock/hlc.go]()

---

# Page: Distributed Data Flow

# Distributed Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/morpc/mock_morpc/types_mock.go](pkg/common/morpc/mock_morpc/types_mock.go)
- [pkg/frontend/test/engine_mock.go](pkg/frontend/test/engine_mock.go)
- [pkg/pb/logtail/logtail.pb.go](pkg/pb/logtail/logtail.pb.go)
- [pkg/txn/client/timestamp_waiter.go](pkg/txn/client/timestamp_waiter.go)
- [pkg/txn/client/timestamp_waiter_test.go](pkg/txn/client/timestamp_waiter_test.go)
- [pkg/util/status/logtail_client.go](pkg/util/status/logtail_client.go)
- [pkg/vm/engine/disttae/db.go](pkg/vm/engine/disttae/db.go)
- [pkg/vm/engine/disttae/engine.go](pkg/vm/engine/disttae/engine.go)
- [pkg/vm/engine/disttae/logtail.go](pkg/vm/engine/disttae/logtail.go)
- [pkg/vm/engine/disttae/logtail_consumer.go](pkg/vm/engine/disttae/logtail_consumer.go)
- [pkg/vm/engine/disttae/logtail_consumer_test.go](pkg/vm/engine/disttae/logtail_consumer_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition.go](pkg/vm/engine/disttae/logtailreplay/partition.go)
- [pkg/vm/engine/disttae/tools.go](pkg/vm/engine/disttae/tools.go)
- [pkg/vm/engine/disttae/txn.go](pkg/vm/engine/disttae/txn.go)
- [pkg/vm/engine/disttae/txn_database.go](pkg/vm/engine/disttae/txn_database.go)
- [pkg/vm/engine/disttae/txn_table.go](pkg/vm/engine/disttae/txn_table.go)
- [pkg/vm/engine/disttae/types.go](pkg/vm/engine/disttae/types.go)
- [pkg/vm/engine/disttae/util.go](pkg/vm/engine/disttae/util.go)
- [pkg/vm/engine/disttae/util_test.go](pkg/vm/engine/disttae/util_test.go)
- [pkg/vm/engine/tae/db/checkpoint/flusher.go](pkg/vm/engine/tae/db/checkpoint/flusher.go)
- [pkg/vm/engine/tae/db/checkpoint/flusher_test.go](pkg/vm/engine/tae/db/checkpoint/flusher_test.go)
- [pkg/vm/engine/tae/db/controller.go](pkg/vm/engine/tae/db/controller.go)
- [pkg/vm/engine/tae/db/cronjobs.go](pkg/vm/engine/tae/db/cronjobs.go)
- [pkg/vm/engine/tae/logtail/collector.go](pkg/vm/engine/tae/logtail/collector.go)
- [pkg/vm/engine/tae/logtail/logtailer.go](pkg/vm/engine/tae/logtail/logtailer.go)
- [pkg/vm/engine/tae/logtail/mgr.go](pkg/vm/engine/tae/logtail/mgr.go)
- [pkg/vm/engine/tae/logtail/mgr_test.go](pkg/vm/engine/tae/logtail/mgr_test.go)
- [pkg/vm/engine/tae/logtail/operator.go](pkg/vm/engine/tae/logtail/operator.go)
- [pkg/vm/engine/tae/logtail/reader.go](pkg/vm/engine/tae/logtail/reader.go)
- [pkg/vm/engine/tae/logtail/service/chunk.go](pkg/vm/engine/tae/logtail/service/chunk.go)
- [pkg/vm/engine/tae/logtail/service/chunk_test.go](pkg/vm/engine/tae/logtail/service/chunk_test.go)
- [pkg/vm/engine/tae/logtail/service/client.go](pkg/vm/engine/tae/logtail/service/client.go)
- [pkg/vm/engine/tae/logtail/service/request.go](pkg/vm/engine/tae/logtail/service/request.go)
- [pkg/vm/engine/tae/logtail/service/response.go](pkg/vm/engine/tae/logtail/service/response.go)
- [pkg/vm/engine/tae/logtail/service/response_test.go](pkg/vm/engine/tae/logtail/service/response_test.go)
- [pkg/vm/engine/tae/logtail/service/server.go](pkg/vm/engine/tae/logtail/service/server.go)
- [pkg/vm/engine/tae/logtail/service/server_test.go](pkg/vm/engine/tae/logtail/service/server_test.go)
- [pkg/vm/engine/tae/logtail/service/session.go](pkg/vm/engine/tae/logtail/service/session.go)
- [pkg/vm/engine/tae/logtail/service/session_test.go](pkg/vm/engine/tae/logtail/service/session_test.go)
- [pkg/vm/engine/tae/logtail/service/waterline.go](pkg/vm/engine/tae/logtail/service/waterline.go)
- [pkg/vm/engine/tae/logtail/service/waterline_test.go](pkg/vm/engine/tae/logtail/service/waterline_test.go)
- [pkg/vm/engine/tae/logtail/table.go](pkg/vm/engine/tae/logtail/table.go)
- [pkg/vm/engine/tae/logtail/table_test.go](pkg/vm/engine/tae/logtail/table_test.go)
- [pkg/vm/engine/tae/model/tree.go](pkg/vm/engine/tae/model/tree.go)
- [pkg/vm/engine/tae/model/tree_test.go](pkg/vm/engine/tae/model/tree_test.go)
- [pkg/vm/engine/types.go](pkg/vm/engine/types.go)
- [proto/logtail.proto](proto/logtail.proto)

</details>



## Purpose and Scope

This document explains how data flows through MatrixOne's distributed architecture, focusing on three key mechanisms:

1.  **Logtail Propagation**: How Transaction Nodes (TN) push incremental updates to Compute Nodes (CN).
2.  **Checkpoint Consumption**: How CN reads consolidated snapshots from object storage to bootstrap state.
3.  **Cache Coherence**: How the multi-tier cache hierarchy maintains data consistency between the authoritative S3 storage and compute nodes.

For information about the service types and their configuration, see [Service Types and Configuration](#2.1). For transaction processing details, see [Transaction Processing and MVCC](#4.3). For storage architecture, see [Local TAE and Checkpointing](#4.2).

---

## Overview of Data Flow Architecture

MatrixOne separates compute (CN) from storage (TN), requiring efficient mechanisms to propagate data changes and maintain query consistency. The system uses a push-based logtail model supplemented by checkpoint consumption and a multi-tier cache hierarchy managed by the `FileService`.

### System-Level Data Flow

The following diagram illustrates the primary data paths between the TN, CN, and Object Storage.

```mermaid
graph TB
    subgraph TN["Transaction Node (TN)"]
        TAE["TAE Engine"]
        LogtailMgr["Logtail Manager"]
        CheckpointRunner["Checkpoint Runner"]
    end
    
    subgraph CN["Compute Node (CN)"]
        PushClient["PushClient (logtail_consumer.go)"]
        PartitionState["PartitionState (logtailreplay)"]
        CatalogCache["CatalogCache"]
        
        subgraph CacheHierarchy["FileService Cache Hierarchy"]
            MemCache["Memory Cache"]
            DiskCache["Disk Cache"]
            RemoteCache["Remote Cache"]
        end
    end
    
    subgraph Storage["Object Storage (S3)"]
        DataObjects["Data Objects (.blk)"]
        TombstoneObjects["Tombstone Objects (.tmb)"]
        Checkpoints["Checkpoints (CKP)"]
    end
    
    TAE -->|"Push Logtail"| LogtailMgr
    LogtailMgr -->|"morpc Stream"| PushClient
    PushClient -->|"Apply Updates"| PartitionState
    PushClient -->|"Update Metadata"| CatalogCache
    
    CheckpointRunner -->|"Write CKP"| Checkpoints
    TAE -->|"Flush Objects"| DataObjects
    TAE -->|"Flush Tombstones"| TombstoneObjects
    
    PartitionState -->|"Read Checkpoint"| Checkpoints
    PartitionState -->|"Query Data"| CacheHierarchy
    CacheHierarchy -->|"Fetch"| DataObjects
    CacheHierarchy -->|"Fetch"| TombstoneObjects
```

**Sources**: [pkg/vm/engine/disttae/logtail_consumer.go:114-165](), [pkg/vm/engine/disttae/logtailreplay/partition.go:1-50](), [pkg/fileservice/s3_fs.go:42-56]()

---

## Logtail Propagation Mechanism

### Logtail Subscription and Push Model

CN nodes subscribe to TN's logtail stream using the `PushClient`. The TN pushes incremental changes (inserts, deletes, object metadata) to all subscribed CNs. This ensures CNs have the latest metadata for visibility checks.

**Key Components**:
*   **`PushClient`**: Manages logtail subscriptions and receives streaming updates [pkg/vm/engine/disttae/logtail_consumer.go:127-165]().
*   **`syncLogTailTimestamp`**: Records the timestamp of the last log received by the CN to ensure transaction legality [pkg/vm/engine/disttae/logtail_consumer.go:134]().
*   **`routineController`**: Manages the consumer routines that process logtail entries [pkg/vm/engine/disttae/logtail_consumer.go:159]().

### Logtail Entry Types and Handling

Logtail entries are categorized by their impact on the system state. The `PushClient` routes these to the `PartitionState` for indexing.

| Entry Type | Internal Type | Handler Logic |
| :--- | :--- | :--- |
| Insert Rows | `INSERT` | `HandleRowsInsert()` - Updates row BTree and PK index. |
| Delete Rows | `DELETE` | `HandleRowsDelete()` - Updates in-memory tombstone RowID index. |
| Object Meta | `SOFT_DELETE_OBJECT` | `handleDataObjectEntry()` / `handleTombstoneObjectEntry()` - Updates object BTree. |

**Sources**: [pkg/vm/engine/disttae/types.go:72-78](), [pkg/vm/engine/disttae/logtail_consumer.go:500-700]()

### Partition State Updates

The `PartitionState` maintains in-memory indexes that are updated as logtail entries arrive. This state is crucial for determining which S3 objects are visible to a transaction at a specific `SnapshotTS`.

```mermaid
graph TB
    subgraph PartitionState["PartitionState (logtailreplay/partition.go)"]
        direction TB
        RowIndex["rows (BTree[RowEntry])"]
        PKIndex["rowPrimaryKeyIndex (BTree)"]
        TombstoneRowIdx["inMemTombstoneRowIdIndex (BTree)"]
        DataObjIdx["dataObjectsNameIndex (BTree)"]
        TombstoneObjIdx["tombstoneObjectsNameIndex (BTree)"]
    end
    
    LT["Logtail Entry"] -->|"Insert"| RowIndex
    LT -->|"Insert"| PKIndex
    LT -->|"Delete"| TombstoneRowIdx
    LT -->|"Object Meta"| DataObjIdx
    LT -->|"Tombstone Meta"| TombstoneObjIdx
```

**Sources**: [pkg/vm/engine/disttae/logtailreplay/partition.go:1-100](), [pkg/vm/engine/disttae/db.go:122-123]()

---

## Checkpoint Consumption

### Checkpoint Structure and Loading

Checkpoints provide a consolidated snapshot of table state at a specific timestamp. This prevents CNs from having to replay the entire history of the WAL.

*   **Bootstrapping**: When a table is first accessed, the CN checks for a checkpoint via `getPartitionState` [pkg/vm/engine/disttae/txn_table.go:61]().
*   **Catalog Initialization**: System tables like `mo_database`, `mo_tables`, and `mo_columns` are initialized from the checkpoint and then updated via logtail [pkg/vm/engine/disttae/db.go:81-126]().

### Lazy Checkpoint Loading Flow

```mermaid
sequenceDiagram
    participant CN as CN Transaction
    participant PS as PartitionState
    participant S3 as S3 (Checkpoints)
    participant TN as TN Logtail
    
    CN->>PS: Get State (TableID)
    alt State Missing
        PS->>S3: Read Checkpoint Meta
        S3-->>PS: Object List + Snapshot TS
        PS->>PS: Initialize In-Memory Indexes
        PS->>TN: Subscribe from Checkpoint TS
        TN-->>PS: Logtail (Incremental)
    end
    PS-->>CN: Return State
```

**Sources**: [pkg/vm/engine/disttae/db.go:127-215](), [pkg/vm/engine/disttae/logtail_consumer.go:118-120]()

---

## Multi-Tier Cache Hierarchy

MatrixOne uses a unified `FileService` to abstract storage and provide a multi-tier cache hierarchy. This minimizes high-latency S3 calls.

### Cache Layers

1.  **Memory Cache**: High-speed in-process cache for metadata and frequently accessed blocks.
2.  **Disk Cache**: Local SSD cache for persistent storage of blocks across CN restarts.
3.  **Remote Cache**: (Optional) Cross-CN gossip cache.

### Read Path and IOMerger

When a query requests data, the `FileService` performs the following:
*   **Deduplication**: The `IOMerger` ensures that multiple concurrent requests for the same S3 block result in only one physical S3 read [pkg/fileservice/s3_fs.go:54]().
*   **Traversal**: It checks Memory -> Disk -> Remote caches before hitting S3 [pkg/fileservice/s3_fs.go:505-693]().
*   **Async Update**: After a successful S3 read, the `FileService` asynchronously populates the local caches [pkg/fileservice/s3_fs.go:576]().

**Sources**: [pkg/fileservice/s3_fs.go:42-56](), [pkg/fileservice/s3_fs.go:505-693]()

---

## Data Visibility and Consistency

### Snapshot Isolation

Visibility is managed by comparing the `SnapshotTS` of the transaction with the `CreateTime` and `DeleteTime` of objects and rows in the `PartitionState`.

*   **Transaction Workspace**: Uncommitted writes are stored in the `Transaction` workspace (`txn.writes`) and are only visible to the local transaction [pkg/vm/engine/disttae/txn.go:139-142]().
*   **Committed Data**: Once a transaction commits, the TN pushes the logtail, and the data becomes visible to other CNs at the commit timestamp.

### Conflict Detection

MatrixOne uses the `LockService` and primary key checks to handle conflicts.
*   **PK Check**: The `pkCheckSemaphore` limits concurrent primary key checks to prevent memory exhaustion during heavy DML [pkg/vm/engine/disttae/txn_table.go:81-83]().
*   **Pre-commit**: During `genWriteReqs`, the CN prepares a `PrecommitWriteCmd` containing all entries to be committed to the TN [pkg/vm/engine/disttae/tools.go:99-102]().

**Sources**: [pkg/vm/engine/disttae/txn.go:78-80](), [pkg/vm/engine/disttae/txn_table.go:112-123](), [pkg/vm/engine/disttae/tools.go:38-129]()

---

# Page: Proxy Service

# Proxy Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/proxy/client_conn.go](pkg/proxy/client_conn.go)
- [pkg/proxy/client_conn_test.go](pkg/proxy/client_conn_test.go)
- [pkg/proxy/config.go](pkg/proxy/config.go)
- [pkg/proxy/conn_cache.go](pkg/proxy/conn_cache.go)
- [pkg/proxy/conn_cache_test.go](pkg/proxy/conn_cache_test.go)
- [pkg/proxy/conn_manager.go](pkg/proxy/conn_manager.go)
- [pkg/proxy/conn_manager_test.go](pkg/proxy/conn_manager_test.go)
- [pkg/proxy/event.go](pkg/proxy/event.go)
- [pkg/proxy/event_test.go](pkg/proxy/event_test.go)
- [pkg/proxy/handler.go](pkg/proxy/handler.go)
- [pkg/proxy/handler_test.go](pkg/proxy/handler_test.go)
- [pkg/proxy/mysql_conn_buf.go](pkg/proxy/mysql_conn_buf.go)
- [pkg/proxy/mysql_conn_buf_test.go](pkg/proxy/mysql_conn_buf_test.go)
- [pkg/proxy/plugin.go](pkg/proxy/plugin.go)
- [pkg/proxy/plugin_test.go](pkg/proxy/plugin_test.go)
- [pkg/proxy/router.go](pkg/proxy/router.go)
- [pkg/proxy/router_test.go](pkg/proxy/router_test.go)
- [pkg/proxy/server_conn.go](pkg/proxy/server_conn.go)
- [pkg/proxy/server_conn_test.go](pkg/proxy/server_conn_test.go)
- [pkg/proxy/tunnel.go](pkg/proxy/tunnel.go)
- [pkg/proxy/tunnel_test.go](pkg/proxy/tunnel_test.go)
- [pkg/proxy/util.go](pkg/proxy/util.go)
- [pkg/proxy/util_test.go](pkg/proxy/util_test.go)

</details>



The Proxy service in MatrixOne acts as an intelligent intermediary between MySQL clients and MatrixOne's Compute Nodes (CNs). Its primary responsibilities include routing client connections to appropriate CNs, performing load balancing, managing connection migration for high availability and scalability, and enabling tenant-aware routing based on user and label information.

## Architecture and Data Flow

The Proxy service intercepts incoming MySQL client connections, performs initial handshake and authentication, and then establishes a "tunnel" to a selected backend CN node. This tunnel forwards MySQL protocol packets bidirectionally between the client and the CN. The Proxy maintains state for each client connection, including tenant information, session variables, and prepared statements, which is crucial for connection migration.

### Key Components

*   **`handler`**: The main entry point for the Proxy service, responsible for accepting new client connections and orchestrating the connection lifecycle. It initializes and manages other core components like the `Router`, `Rebalancer`, and `ConnCache`. [pkg/proxy/handler.go:41-76]()
*   **`ClientConn`**: An interface representing the connection from the client to the proxy. The concrete implementation `clientConn` manages the client-side MySQL protocol, handshake, and interaction with the `Router` and `Tunnel`. [pkg/proxy/client_conn.go:78-115]()
*   **`ServerConn`**: An interface representing the connection from the proxy to a backend CN server. The concrete implementation `serverConn` handles the server-side MySQL protocol, handshake, and execution of internal statements. [pkg/proxy/server_conn.go:49-78]()
*   **`Router`**: An interface responsible for selecting the best CN server for a given client connection based on tenant, labels, and CN health. The `router` implementation uses `clusterservice.MOCluster` to get available CNs and applies routing logic. [pkg/proxy/router.go:44-65]()
*   **`Rebalancer`**: Manages the distribution of client connections across CN nodes. It monitors CN load and health, and initiates connection migrations when necessary to optimize resource utilization or handle CN failures.
*   **`Tunnel`**: The core component that forwards MySQL packets between a `ClientConn` and a `ServerConn`. It handles the bidirectional data flow and intercepts specific MySQL commands for proxy-level processing (e.g., connection migration). [pkg/proxy/tunnel.go:101-183]()
*   **`ConnCache`**: Caches `ServerConn` instances to reduce the overhead of establishing new connections to CNs, especially during connection migration or when clients frequently connect/disconnect.
*   **`MySQLConn`**: A wrapper around `net.Conn` that includes a `msgBuf` for buffering MySQL protocol packets. This buffer is used to inspect incoming packets and determine their type (e.g., `COM_QUERY`, `COM_QUIT`). [pkg/proxy/mysql_conn_buf.go:72-75]()

### Connection Establishment Flow

1.  **Client Connects to Proxy**: A MySQL client initiates a TCP connection to the Proxy's listening address.
2.  **Proxy Accepts Connection**: The `handler` accepts the new connection and creates a `clientConn` instance. [pkg/proxy/handler.go:220-221]()
3.  **Client Handshake**: The `clientConn` performs the initial MySQL handshake with the client, receiving authentication details (username, password, database). [pkg/proxy/client_conn.go:300-301]()
    *   The `clientInfo` struct is populated with tenant and label information parsed from the username. [pkg/proxy/client_conn.go:50-75]()
4.  **CN Selection**: The `clientConn` uses the `Router` to select an appropriate backend CN server based on the `clientInfo`. [pkg/proxy/client_conn.go:303-304]()
    *   The `router.Route` method queries `clusterservice.MOCluster` for available CNs, filtering by tenant and labels. [pkg/proxy/router.go:44-65]()
    *   CN health checks are performed to avoid routing to unhealthy nodes. [pkg/proxy/router.go:160-168]()
5.  **Connect to CN**: The `Router` establishes a `ServerConn` to the selected CN. [pkg/proxy/router.go:61-65]()
    *   This involves a handshake with the CN, passing the client's authentication details. [pkg/proxy/server_conn.go:55-56]()
6.  **Tunnel Creation**: A `tunnel` is established between the `clientConn` and `serverConn` to forward subsequent MySQL packets. [pkg/proxy/tunnel.go:230-231]()

### Connection Migration Flow

Connection migration is a key feature of the Proxy, enabling seamless rebalancing and fault tolerance.

1.  **Migration Trigger**: The `Rebalancer` detects a need for migration (e.g., CN overload, CN failure, rebalance policy).
2.  **New CN Selection**: The `Rebalancer` selects a new target CN for the client connection.
3.  **State Capture**: The Proxy captures the current session state from the old `ServerConn`, including:
    *   Session variables (`SET` statements). [pkg/proxy/client_conn.go:117-122]()
    *   Prepared statements.
    *   Transaction status.
4.  **New `ServerConn` Establishment**: A new `ServerConn` is established to the target CN, using the captured client handshake information. [pkg/proxy/client_conn.go:93-104]()
5.  **State Replay**: The captured session state (e.g., `SET` statements, prepared statements) is replayed on the new `ServerConn` to restore the session context. [pkg/proxy/client_conn.go:340-345]()
6.  **Tunnel Switch**: The `tunnel` is reconfigured to point to the new `ServerConn`, and the old `ServerConn` is closed. [pkg/proxy/tunnel.go:400-401]()

### Diagram: Proxy Service Data Flow

```mermaid
graph TD
    subgraph "MySQL Client"
        Client[Client Application]
    end

    subgraph "MatrixOne Proxy"
        direction LR
        P_Listener(TCP Listener)
        P_Handler[handler]
        P_ClientConn[clientConn]
        P_Router[Router]
        P_Rebalancer[Rebalancer]
        P_Tunnel[Tunnel]
        P_ConnCache[ConnCache]
        P_SQLWorker[SQLWorker]
        P_MOCluster[MOCluster]
        P_ProtocolMemoryLimiter[protocolMemoryLimiter]
        P_ConnectionLimiter[connectionLimiter]

        Client -- "New Connection" --> P_Listener
        P_Listener -- "Accept" --> P_Handler
        P_Handler -- "Create" --> P_ClientConn
        P_ClientConn -- "Handshake (Auth Info)" --> P_ClientConn
        P_ClientConn -- "Route(clientInfo)" --> P_Router
        P_Router -- "Get CNs" --> P_MOCluster
        P_Router -- "Select CN" --> P_ServerConn_New[serverConn (to New CN)]
        P_ClientConn -- "Connect(CN, Handshake)" --> P_Router
        P_Router -- "Establish Connection" --> P_ServerConn_New
        P_ClientConn -- "Create" --> P_Tunnel
        P_Tunnel -- "Bidirectional Data Flow" --> P_ServerConn_New
        P_ServerConn_New -- "MySQL Protocol" --> CN_Node[CN Node]

        P_Rebalancer -- "Monitor CNs" --> P_MOCluster
        P_Rebalancer -- "Trigger Migration" --> P_Tunnel
        P_Tunnel -- "Capture State" --> P_ClientConn
        P_ClientConn -- "Route(clientInfo)" --> P_Router
        P_Router -- "Select New CN" --> P_ServerConn_Migrated[serverConn (to Migrated CN)]
        P_ClientConn -- "Connect(CN, Handshake)" --> P_Router
        P_Router -- "Establish Connection" --> P_ServerConn_Migrated
        P_ServerConn_Migrated -- "Replay State" --> P_ServerConn_Migrated
        P_Tunnel -- "Switch to" --> P_ServerConn_Migrated
        P_ServerConn_Migrated -- "MySQL Protocol" --> CN_Node_Migrated[CN Node (Migrated)]

        P_Handler -- "Manages" --> P_Rebalancer
        P_Handler -- "Manages" --> P_ConnCache
        P_Handler -- "Manages" --> P_SQLWorker
        P_Handler -- "Manages" --> P_ProtocolMemoryLimiter
        P_Handler -- "Manages" --> P_ConnectionLimiter
    end

    subgraph "MatrixOne Cluster"
        CN_Node[CN Node]
        CN_Node_Migrated[CN Node (Migrated)]
    end
```
Sources:
- [pkg/proxy/client_conn.go:50-75]()
- [pkg/proxy/client_conn.go:93-104]()
- [pkg/proxy/client_conn.go:117-122]()
- [pkg/proxy/client_conn.go:300-301]()
- [pkg/proxy/client_conn.go:303-304]()
- [pkg/proxy/client_conn.go:340-345]()
- [pkg/proxy/handler.go:41-76]()
- [pkg/proxy/handler.go:220-221]()
- [pkg/proxy/mysql_conn_buf.go:72-75]()
- [pkg/proxy/router.go:44-65]()
- [pkg/proxy/router.go:61-65]()
- [pkg/proxy/router.go:160-168]()
- [pkg/proxy/server_conn.go:49-78]()
- [pkg/proxy/server_conn.go:55-56]()
- [pkg/proxy/tunnel.go:101-183]()
- [pkg/proxy/tunnel.go:230-231]()
- [pkg/proxy/tunnel.go:400-401]()

## Client Connection (`clientConn`)

The `clientConn` struct represents an active connection from a MySQL client to the Proxy. It encapsulates the client's network connection, MySQL protocol handling, and session-specific information.

### Structure

```go
type clientConn struct {
	ctx context.Context
	sid string
	log *log.MOLogger
	// counterSet counts the events in proxy.
	counterSet *counterSet
	// conn is the raw TCP connection between proxy and client.
	conn goetty.IOSession
	// mysqlProto is mainly used to build handshake.
	mysqlProto *frontend.MysqlProtocolImpl
	// handshakePack is a cached info, used in connection migration.
	// When connection is transferred, we use it to rebuild handshake.
	handshakePack *frontend.Packet
	// handshakePayloadAllocation keeps the exact slice returned by Allocator.
	// Packet.Payload may be a shorter view because Allocator only guarantees
	// len >= requested size; cleanup must return the original allocation.
	handshakePayloadAllocation []byte
	// handshakePackRelease releases the retained login payload exactly once.
	// The payload is allocated from sessionAllocator and remains immutable after
	// the unauthenticated handshake transfers ownership to clientConn.
	handshakePackRelease sync.Once
	// handshakePackMu transfers read ownership to every backend handshake.
	// Close takes the write side before returning the retained allocation, so a
	// concurrent migration cannot observe memory that has already been reused.
	handshakePackMu     sync.RWMutex
	handshakePackClosed bool
	// connID re...
}
```
Sources:
- [pkg/proxy/client_conn.go:174-200]()

### Key Functions

*   `ConnID()`: Returns the unique connection ID for this client connection. [pkg/proxy/client_conn.go:81]()
*   `GetTenant()`: Extracts and returns the tenant information associated with the client's username. [pkg/proxy/client_conn.go:90]()
*   `parse(full string)`: Parses the full username string (e.g., `tenant1:user1:role1?key1:value1`) to extract tenant, username, and labels. [pkg/proxy/client_conn.go:50-75]()
*   `BuildConnWithServer(ctx context.Context, prevAddr string)`: Selects a CN server using the `Router`, connects to it, and returns a `ServerConn`. This function is critical for both initial connection establishment and connection migration. [pkg/proxy/client_conn.go:93-104]()
*   `HandleEvent(ctx context.Context, e IEvent, resp chan<- []byte)`: Processes events originating from the `tunnel` (e.g., `KILL` commands, `SET` variable statements). [pkg/proxy/client_conn.go:108-108]()
*   `KillCurrentBackendConn(sc ServerConn)`: Sends a `KILL` command to the backend CN for the current connection. [pkg/proxy/client_conn.go:111-112]()

### Diagram: `clientConn` and its Interactions

```mermaid
graph TD
    subgraph "Client Connection Lifecycle"
        ClientApp[MySQL Client Application] -- "TCP Connection" --> ClientConn_Instance[clientConn]
        ClientConn_Instance -- "Initial Handshake" --> ClientApp
        ClientConn_Instance -- "Parse Username" --> GetTenantInfo[frontend.GetTenantInfo]
        ClientConn_Instance -- "Route to CN" --> Router_Instance[Router]
        Router_Instance -- "Select CN" --> CN_Server_Info[CNServer]
        ClientConn_Instance -- "Connect to CN" --> ServerConn_Instance[ServerConn]
        ClientConn_Instance -- "Create Tunnel" --> Tunnel_Instance[Tunnel]
        Tunnel_Instance -- "Forward Packets" --> ServerConn_Instance
        Tunnel_Instance -- "Send Events" --> ClientConn_Instance
        ClientConn_Instance -- "HandleEvent" --> EventProcessor[Event Handling Logic]
        EventProcessor -- "ExecStmt (e.g., SET, KILL)" --> ServerConn_Instance
        ClientConn_Instance -- "Close" --> Cleanup[Resource Cleanup]
    end
```
Sources:
- [pkg/proxy/client_conn.go:50-75]()
- [pkg/proxy/client_conn.go:81]()
- [pkg/proxy/client_conn.go:90]()
- [pkg/proxy/client_conn.go:93-104]()
- [pkg/proxy/client_conn.go:108-108]()
- [pkg/proxy/client_conn.go:111-112]()

## Server Connection (`serverConn`)

The `serverConn` struct manages the connection from the Proxy to a specific backend CN server. It handles the MySQL protocol on the server side and facilitates communication with the CN.

### Structure

```go
type serverConn struct {
	// cnServer is the backend CN server.
	cnServer *CNServer
	// conn is the raw TCP connection between proxy and server.
	conn net.Conn
	// connID is the proxy connection ID, which is not useful in most case.
	connID uint32
	// mysqlProto is used to build handshake info.
	mysqlProto *frontend.MysqlProtocolImpl
	// rebalancer is used to track connections between proxy and server.
	rebalancer *rebalancer
	// tunnelOwner linearizes terminal Close with cache-generation rebinding.
	// The backend may outlive its originating tunnel while cached, but it must
	// have exactly one manager/tunnel owner at every instant.
	tunnelOwner struct {
		sync.Mutex
		tun    *tunnel
		closed bool
	}
	// connResp is the response bytes which is got from cn server when
	// connect to the cn.
	connResp []byte
	// createTime is the creation time of this connection.
	createTime time.Time
	// closeOnce only close the connection once.
	closeOnce sync.Once
	// diagnosticLogger is shared by all connections owned by one proxy so
	// failures for the same CN and stage are aggregated.
	diagnosticLogger *logutil.RateLimitedLogger
	// handshakeTracker is embedded so a handshake does not allocate diagnostic
	// state in addition to its existing worker and result channel.
	handshakeTracker backendHandshakeTracker
}
```
Sources:
- [pkg/proxy/server_conn.go:81-113]()

### Key Functions

*   `ConnID()`: Returns the connection ID of the backend CN server. [pkg/proxy/server_conn.go:51]()
*   `RawConn()`: Returns the underlying `net.Conn` to the CN. [pkg/proxy/server_conn.go:53]()
*   `HandleHandshake(handshakeResp *frontend.Packet, timeout time.Duration)`: Performs the MySQL handshake with the backend CN, sending the client's authentication response. [pkg/proxy/server_conn.go:55-56]()
*   `ExecStmt(stmt internalStmt, resp chan<- []byte)`: Executes a simple internal statement (e.g., `SET` variable, `KILL`) on the backend CN. [pkg/proxy/server_conn.go:58-62]()
*   `GetCNServer()`: Returns the `CNServer` metadata associated with this connection. [pkg/proxy/server_conn.go:64]()
*   `SetConnResponse(r []byte)` / `GetConnResponse()`: Stores and retrieves the initial connection response from the CN, used for connection caching. [pkg/proxy/server_conn.go:66-70]()
*   `Quit()`: Sends a `COM_QUIT` command to the CN and closes the connection. [pkg/proxy/server_conn.go:74-76]()

## Router (`router`)

The `router` is responsible for selecting an appropriate CN server for new client connections and for connection migrations. It leverages `clusterservice.MOCluster` to get the current topology and health of CN nodes.

### Structure

```go
type router struct {
	rebalancer *rebalancer
	moCluster  clusterservice.MOCluster
	sqlRouter  SQLRouter
	test       bool

	// timeout configs.
	connectTimeout time.Duration
	authTimeout    time.Duration

	// health is the per-CN circuit breaker used to skip CN servers that are
	// temporarily unable to accept new connections. It may be nil, which
	// disables the feature.
	health *cnHealthChecker
	// healthDisabled, when true, leaves health nil after construction.
	healthDisabled bool
	// healthOpts are applied when the default health checker is built.
	healthOpts []cnHealthOption

	// sessionAllocator is shared by all client and backend protocol sessions
	// owned by this Proxy instance.
	sessionAllocator frontend.Allocator
}
```
Sources:
- [pkg/proxy/router.go:150-172]()

### Key Functions

*   `Route(ctx context.Context, sid string, client clientInfo, filter func(string) bool)`: The primary method for selecting a CN. It filters available CNs based on the client's tenant and labels, and then applies load balancing and health checks to choose the best candidate. [pkg/proxy/router.go:44-52]()
    *   For system tenants (`sys` or empty tenant), it prioritizes CNs without specific tenant labels. [pkg/proxy/router_test.go:217-220]()
    *   For regular tenants, it matches CNs with the specified tenant and labels. [pkg/proxy/router_test.go:140-152]()
*   `SelectByConnID(connID uint32)`: Selects a CN server based on a given connection ID, typically used for administrative commands like `KILL`. [pkg/proxy/router.go:54-55]()
*   `Connect(c *CNServer, handshakeResp *frontend.Packet, t *tunnel)`: Establishes a `ServerConn` to the chosen `CNServer`. This involves dialing the CN's address and performing the MySQL handshake. [pkg/proxy/router.go:61-65]()
*   `Refresh(sync bool)`: Refreshes the router's view of the cluster topology, typically by querying `clusterservice.MOCluster`. [pkg/proxy/router.go:144-146]()

### Diagram: `Router` CN Selection Logic

```mermaid
graph TD
    ClientInfo[clientInfo (Tenant, Labels)] -- "Route(clientInfo)" --> Router_Route[router.Route]

    subgraph "CN Selection Process"
        Router_Route -- "Get All CNs" --> MOCluster[clusterservice.MOCluster]
        MOCluster -- "List of CNService" --> FilterCNs[Filter CNs by Tenant/Labels]
        FilterCNs -- "Matching CNs" --> HealthCheck[CN Health Check]
        HealthCheck -- "Healthy CNs" --> LoadBalancing[Load Balancing (e.g., Round Robin)]
        LoadBalancing -- "Selected CN" --> CNServer_Instance[CNServer]
    end

    CNServer_Instance -- "Return" --> Router_Route
    Router_Route -- "Connect(CNServer, Handshake)" --> Router_Connect[router.Connect]
    Router_Connect -- "Dial CN Address" --> NetDial[net.Dial]
    NetDial -- "TCP Connection" --> ServerConn_New[serverConn]
    ServerConn_New -- "Handshake with CN" --> ServerConn_New
    ServerConn_New -- "Return" --> Router_Connect
```
Sources:
- [pkg/proxy/router.go:44-52]()
- [pkg/proxy/router.go:54-55]()
- [pkg/proxy/router.go:61-65]()
- [pkg/proxy/router.go:144-146]()
- [pkg/proxy/router.go:150-172]()
- [pkg/proxy/router_test.go:140-152]()
- [pkg/proxy/router_test.go:217-220]()

## Tunnel (`tunnel`)

The `tunnel` is the bidirectional data pipeline between a `clientConn` and a `serverConn`. It's responsible for forwarding MySQL packets and intercepting specific commands that require proxy-level handling.

### Structure

```go
type tunnel struct {
	ctx       context.Context
	ctxCancel context.CancelFunc
	logger    *log.MOLogger
	// errC is a channel indicates the tunnel error.
	errC chan error
	// cc is the client connection which this tunnel holds.
	cc ClientConn
	// reqC is the event request channel. Events may be happened in tunnel data flow,
	// and need to be handled in client connection.
	reqC chan IEvent
	// respC is the event response channel.
	respC chan []byte
	// closeOnce controls the close function to close tunnel only once.
	closeOnce sync.Once
	// cacheReuseReady is closed by the owning handler after all work from this
	// tunnel generation has stopped. A cached backend must not execute commands
	// for its next client before this barrier, or stale pipes can access the
	// reused transport concurrently.
	cacheReuseReady     chan struct{}
	cacheReuseReadyOnce sync.Once
	// counterSet counts the events in proxy.
	counterSet *counterSet
	// the global rebalancer.
	rebalancer *rebalancer
	// transferProactive means that the connection transfer is more proactive.
	rebalancePolicy RebalancePolicy
	// connCacheEnabled indicates if the connection cache is enabled.
	connCacheEnabled bool
	// transferType is the type for transferring: rebalancing and scaling.
	transferType transferType
	// realConn indicates the connection in the tunnel is a real network
	// connection but not a net.Pipe. It is used for testing. If it does NOt
	// run in testing, the Close() method does not to be called, as it is
	// closed in goetty module.
	realConn bool

	// transferIntent indicates that this tunnel was tried to transfer to
	// other servers, but not safe to. Set it to true to do the transfer
	// more proactive.
	// It only works if RebalancePolicy is "active".
	transferIntent atomic.Bool
	// expectedCacheQuit indicates this tunnel already intercepted a client QUIT
	// for connection caching, so the follow-up client EOF should not tear down
	// the backend session that is being cached.
	expectedCacheQuit atomic.Bool
	// expectedClientQuit indicates the client sent COM_QUIT. It covers both
	// the conn-cache path above and the non-cache path where COM_QUIT is
	// forwarded to CN.
	expectedClientQuit atomic.Bool
	// requestBoundary is the authoritative request/response ownership state.
	// It deliberately becomes permanently unsafe for this tunnel generation if
	// a client pipelines commands: the MySQL command protocol is sequential and
	// retaining a queue here would let an unauthenticated peer grow proxy memory.
	requestBoundary struct {
		sync.Mutex
		inFlight                 bool
		ambiguous                bool
		command                  frontend.CommandType
		statementID              uint32
		statementIDValid         bool
		requestContinuation      bool
		localInfileUpload        bool
		requestNextSequence      byte
		phase                    responsePhase
		legacyResultEOFSeen      bool
		prepareMetadataRemaining uint32
		// pendingLongData records whether a later backend response has fenced
		// each statement's most recent COM_STMT_SEND_LONG_DATA. An unfenced
		// entry cannot be reconciled through the query service because the
		// no-response command may still be waiting on the SQL socket.
		pendingLongData  map[uint32]bool
		closedStatements map[string]struct{}
		// The maps above stay bounded. Overflow is recoverable because a later
		// terminal response fences every earlier no-response command. Unknown
		// long-data state additionally requires an authoritative CN check before
		// migration, since the response proves delivery but not consumption.
		closedStatementsOverflow      bool
		pendingLongDataOverflow       bool
		pendingLongDataOverflowFenced bool
	}
	clientDeprecatesEOF bool

	mu struct {
		sync.Mutex
		// closed is the terminal generation state. It shares this lock with
		// backend publication so a replacement can never become reachable after
		// Close has selected the resources it owns.
		closed bool
		// started indicates that the tunnel has started.
		started bool
		// inTransfer means a transfer of server connection is in progress.
		inTransfer bool

		// sc is the server connection which this tunnel holds. when the connection transfer,
		// close the old one.
		sc ServerConn
		// clientConn is the connection between client and proxy.
		clientConn *MySQLConn
		// serverConn is the connection between server and proxy.
		serverConn *MySQLConn
		// There are two pipes in a tunnel: client to server and s...
	}
}
```
Sources:
- [pkg/proxy/tunnel.go:101-183]()

### Key Functions

*   `run(cc ClientConn, sc ServerConn)`: Starts the bidirectional data forwarding between the client and server connections. [pkg/proxy/tunnel.go:230-231]()
*   `transfer(newSc ServerConn, transferType transferType)`: Initiates the connection migration process, switching the `tunnel` to a new `ServerConn`. [pkg/proxy/tunnel.go:390-391]()
*   `Close()`: Closes the tunnel and its underlying connections. [pkg/proxy/tunnel.go:114]()
*   `pipe.run()`: The internal function that continuously reads from one side of the connection (e.g., client) and writes to the other side (e.g., server). It also intercepts MySQL packets to check for specific commands. [pkg/proxy/tunnel.go:490-491]()
    *   `msgBuf.consumeClient(msg []byte)`: Called by the client-to-server pipe to inspect client messages. It can trigger events (e.g., `KILL`, `SET`) to be handled by the `clientConn`. [pkg/proxy/mysql_conn_buf.go:206-207]()
    *   `msgBuf.consumeServer(msg []byte)`: Called by the server-to-client pipe to inspect server responses. It tracks transaction status and prepared statement information.

### Diagram: `Tunnel` Packet Flow and Event Handling

```mermaid
graph TD
    ClientConn_Instance[clientConn] -- "Raw TCP" --> MySQLConn_Client[MySQLConn (Client Side)]
    MySQLConn_Client -- "Read Packet" --> MsgBuf_Client[msgBuf (Client)]
    MsgBuf_Client -- "Consume Client Packet" --> Tunnel_Instance[Tunnel]

    Tunnel_Instance -- "Forward Packet" --> MsgBuf_Server[msgBuf (Server)]
    MsgBuf_Server -- "Write Packet" --> MySQLConn_Server[MySQLConn (Server Side)]
    MySQLConn_Server -- "Raw TCP" --> ServerConn_Instance[serverConn]

    ServerConn_Instance -- "Raw TCP" --> MySQLConn_Server
    MySQLConn_Server -- "Read Packet" --> MsgBuf_Server
    MsgBuf_Server -- "Consume Server Packet" --> Tunnel_Instance

    Tunnel_Instance -- "Forward Packet" --> MsgBuf_Client
    MsgBuf_Client -- "Write Packet" --> MySQLConn_Client

    Tunnel_Instance -- "Intercepted Command (e.g., KILL, SET)" --> EventChannel[reqC chan IEvent]
    EventChannel -- "Send Event" --> ClientConn_Instance
    ClientConn_Instance -- "HandleEvent" --> EventProcessor[Event Handling Logic]
    EventProcessor -- "Response" --> ResponseChannel[respC chan []byte]
    ResponseChannel -- "Send to Client" --> MsgBuf_Client
```
Sources:
- [pkg/proxy/mysql_conn_buf.go:206-207]()
- [pkg/proxy/tunnel.go:101-183]()
- [pkg/proxy/tunnel.go:230-231]()
- [pkg/proxy/tunnel.go:390-391]()
- [pkg/proxy/tunnel.go:490-491]()

## Rebalancer

The `rebalancer` component is responsible for monitoring the health and load of CN nodes and initiating connection migrations to optimize resource usage and ensure high availability.

### Key Responsibilities

*   **CN Health Monitoring**: Continuously checks the health status of all registered CN nodes.
*   **Load Balancing**: Distributes new connections and rebalances existing connections to prevent overload on specific CNs.
*   **Connection Migration**: Triggers the migration of client connections from one CN to another when a CN becomes unhealthy, overloaded, or for planned maintenance.
*   **Connection Manager**: Tracks all active client-to-CN connections, allowing the rebalancer to identify which connections need to be migrated.

### Diagram: Rebalancer Workflow

```mermaid
graph TD
    Rebalancer_Component[Rebalancer] -- "Periodically Check" --> MOCluster_Rebalancer[clusterservice.MOCluster]
    MOCluster_Rebalancer -- "CN Status (Health, Load)" --> Rebalancer_Component

    Rebalancer_Component -- "Identify Unhealthy/Overloaded CNs" --> ConnectionManager[Connection Manager]
    ConnectionManager -- "List Active Tunnels" --> Rebalancer_Component

    Rebalancer_Component -- "Select Tunnels for Migration" --> Tunnel_Migration[Tunnel.transfer()]
    Tunnel_Migration -- "Initiate Migration" --> ClientConn_Migration[clientConn.BuildConnWithServer()]
    ClientConn_Migration -- "Route to New CN" --> Router_Migration[Router]
    Router_Migration -- "Establish New ServerConn" --> NewServerConn[New serverConn]
    NewServerConn -- "Replay Session State" --> NewServerConn
    Tunnel_Migration -- "Switch to New ServerConn" --> NewServerConn
    NewServerConn -- "Continue Traffic" --> CN_Node_New[CN Node]

    Rebalancer_Component -- "Update Metrics" --> MetricsSystem[Metrics (Prometheus)]
```
Sources:
- [pkg/proxy/client_conn.go:93-104]()
- [pkg/proxy/router.go:44-52]()
- [pkg/proxy/tunnel.go:390-391]()

## Tenant-Aware Routing

The Proxy supports tenant-aware routing, allowing connections from different tenants to be directed to specific sets of CN nodes. This is achieved by parsing tenant and label information from the MySQL username and using it during CN selection.

### Mechanism

1.  **Username Parsing**: When a client connects, the `clientConn.parse` method extracts tenant and label information from the provided username. The username format can include tenant and key-value labels, e.g., `tenant1:user1?key1:value1,key2:value2`. [pkg/proxy/client_conn.go:50-75]()
2.  **LabelInfo**: The extracted tenant and labels are stored in a `labelInfo` struct within `clientInfo`. [pkg/proxy/client_conn.go:64-65]()
3.  **Router Filtering**: The `router.Route` method uses this `labelInfo` to filter the available CN nodes. It queries `clusterservice.MOCluster` for CNs that match the required tenant and labels. [pkg/proxy/router.go:44-52]()
    *   CNs advertise their capabilities and tenant assignments through labels in `clusterservice.MOCluster`.
    *   The `tenantLabelKey` constant (`"account"`) is used to identify tenant-specific labels on CNs. [pkg/proxy/router.go:33]()
4.  **System Tenant Handling**: For system users (empty tenant or `sys` tenant), the routing logic might prioritize CNs that are not exclusively assigned to a specific tenant, or those with specific system labels. [pkg/proxy/router_test.go:217-220]()

This mechanism ensures that client connections are directed to the appropriate CN resources, enabling multi-tenancy and resource isolation.
Sources:
- [pkg/proxy/client_conn.go:50-75]()
- [pkg/proxy/client_conn.go:64-65]()
- [pkg/proxy/router.go:33]()
- [pkg/proxy/router.go:44-52]()
- [pkg/proxy/router_test.go:217-220]()

---

# Page: SQL Processing Pipeline

# SQL Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/frontend/authenticate.go](pkg/frontend/authenticate.go)
- [pkg/frontend/authenticate_test.go](pkg/frontend/authenticate_test.go)
- [pkg/frontend/back_exec.go](pkg/frontend/back_exec.go)
- [pkg/frontend/internal_executor.go](pkg/frontend/internal_executor.go)
- [pkg/frontend/mysql_cmd_executor.go](pkg/frontend/mysql_cmd_executor.go)
- [pkg/frontend/mysql_cmd_executor_test.go](pkg/frontend/mysql_cmd_executor_test.go)
- [pkg/frontend/mysql_protocol.go](pkg/frontend/mysql_protocol.go)
- [pkg/frontend/mysql_protocol_test.go](pkg/frontend/mysql_protocol_test.go)
- [pkg/frontend/protocol.go](pkg/frontend/protocol.go)
- [pkg/frontend/protocol_test.go](pkg/frontend/protocol_test.go)
- [pkg/frontend/routine.go](pkg/frontend/routine.go)
- [pkg/frontend/routine_manager.go](pkg/frontend/routine_manager.go)
- [pkg/frontend/routine_manager_test.go](pkg/frontend/routine_manager_test.go)
- [pkg/frontend/routine_test.go](pkg/frontend/routine_test.go)
- [pkg/frontend/session.go](pkg/frontend/session.go)
- [pkg/frontend/session_test.go](pkg/frontend/session_test.go)
- [pkg/frontend/test/types_mock.go](pkg/frontend/test/types_mock.go)
- [pkg/frontend/txn.go](pkg/frontend/txn.go)
- [pkg/frontend/txn_test.go](pkg/frontend/txn_test.go)
- [pkg/frontend/types.go](pkg/frontend/types.go)
- [pkg/frontend/util.go](pkg/frontend/util.go)
- [pkg/frontend/util_test.go](pkg/frontend/util_test.go)
- [pkg/pb/pipeline/pipeline.pb.go](pkg/pb/pipeline/pipeline.pb.go)
- [pkg/pb/plan/plan.pb.go](pkg/pb/plan/plan.pb.go)
- [pkg/sql/compile/compile.go](pkg/sql/compile/compile.go)
- [pkg/sql/compile/compile_test.go](pkg/sql/compile/compile_test.go)
- [pkg/sql/compile/operator.go](pkg/sql/compile/operator.go)
- [pkg/sql/compile/remoterun.go](pkg/sql/compile/remoterun.go)
- [pkg/sql/compile/remoterunClient.go](pkg/sql/compile/remoterunClient.go)
- [pkg/sql/compile/remoterunServer.go](pkg/sql/compile/remoterunServer.go)
- [pkg/sql/compile/remoterunServer_test.go](pkg/sql/compile/remoterunServer_test.go)
- [pkg/sql/compile/remoterun_test.go](pkg/sql/compile/remoterun_test.go)
- [pkg/sql/compile/scope.go](pkg/sql/compile/scope.go)
- [pkg/sql/compile/scope_test.go](pkg/sql/compile/scope_test.go)
- [pkg/sql/compile/types.go](pkg/sql/compile/types.go)
- [pkg/sql/parsers/dialect/mysql/keywords.go](pkg/sql/parsers/dialect/mysql/keywords.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.go](pkg/sql/parsers/dialect/mysql/mysql_sql.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.y](pkg/sql/parsers/dialect/mysql/mysql_sql.y)
- [pkg/sql/parsers/dialect/mysql/mysql_sql_test.go](pkg/sql/parsers/dialect/mysql/mysql_sql_test.go)
- [pkg/sql/parsers/tree/alter.go](pkg/sql/parsers/tree/alter.go)
- [pkg/sql/parsers/tree/create.go](pkg/sql/parsers/tree/create.go)
- [pkg/sql/plan/agg_pushdown_pullup.go](pkg/sql/plan/agg_pushdown_pullup.go)
- [pkg/sql/plan/base_binder.go](pkg/sql/plan/base_binder.go)
- [pkg/sql/plan/bind_context.go](pkg/sql/plan/bind_context.go)
- [pkg/sql/plan/build.go](pkg/sql/plan/build.go)
- [pkg/sql/plan/build_test.go](pkg/sql/plan/build_test.go)
- [pkg/sql/plan/deepcopy.go](pkg/sql/plan/deepcopy.go)
- [pkg/sql/plan/join_order.go](pkg/sql/plan/join_order.go)
- [pkg/sql/plan/mock.go](pkg/sql/plan/mock.go)
- [pkg/sql/plan/opt_misc.go](pkg/sql/plan/opt_misc.go)
- [pkg/sql/plan/query_builder.go](pkg/sql/plan/query_builder.go)
- [pkg/sql/plan/query_builder_test.go](pkg/sql/plan/query_builder_test.go)
- [pkg/sql/plan/shuffle.go](pkg/sql/plan/shuffle.go)
- [pkg/sql/plan/shuffle_algo.go](pkg/sql/plan/shuffle_algo.go)
- [pkg/sql/plan/shuffle_test.go](pkg/sql/plan/shuffle_test.go)
- [pkg/sql/plan/stats.go](pkg/sql/plan/stats.go)
- [pkg/sql/plan/types.go](pkg/sql/plan/types.go)
- [pkg/sql/plan/utils.go](pkg/sql/plan/utils.go)
- [proto/pipeline.proto](proto/pipeline.proto)
- [proto/plan.proto](proto/plan.proto)
- [test/distributed/cases/optimizer/pushdown.result](test/distributed/cases/optimizer/pushdown.result)
- [test/distributed/cases/optimizer/pushdown.test](test/distributed/cases/optimizer/pushdown.test)

</details>



The SQL Processing Pipeline in MatrixOne is responsible for transforming raw MySQL protocol commands into executable physical plans and returning results to the client. This process spans from initial connection handling in the frontend to distributed execution across multiple Compute Nodes (CN).

## Pipeline Overview

The lifecycle of a SQL query follows a structured path from the MySQL interface through the planning and execution engines:

```mermaid
flowchart TD
    subgraph "Frontend Layer"
        "MySQL_Client" --> "MysqlProtocol"
        "MysqlProtocol" --> "RoutineManager"
        "RoutineManager" --> "Session"
    end

    subgraph "Query Planning (Natural Language to Logic)"
        "Session" --> "parsers.Parse"["parsers.Parse (AST)"]
        "parsers.Parse" --> "QueryBuilder"["plan.QueryBuilder"]
        "QueryBuilder" --> "Optimizer"["plan.Optimize (Rules/Stats)"]
    end

    subgraph "Compilation & Execution (Logic to Code)"
        "Optimizer" --> "Compile"["compile.Compile"]
        "Compile" --> "Scope"["compile.Scope (VM Operators)"]
        "Scope" --> "Pipeline"["vm.pipeline (Execution)"]
    end

    "Pipeline" --> "Storage"["Storage Engine (TAE/S3)"]
```
Sources: [pkg/frontend/mysql_cmd_executor.go:194-212](), [pkg/sql/compile/compile.go:124-154](), [pkg/sql/plan/query_builder.go:74-137]()

## Core Processing Stages

### 1. MySQL Protocol and Frontend Layer
The frontend acts as the entry point for all client interactions. It manages the MySQL wire protocol, authenticates users, and maintains session state. The `RoutineManager` dispatches commands to the `MysqlCmdExecutor`, which orchestrates the query lifecycle.
*   **Key Entities**: `RoutineManager`, `MysqlProtocol`, `Session`, `TxnHandler`.
*   **Details**: For connection handling and session management, see [MySQL Protocol and Frontend Layer](#3.1).

Sources: [pkg/frontend/session.go:137-180](), [pkg/frontend/authenticate.go:77-94]()

### 2. Query Planning and Optimization
MatrixOne converts the Abstract Syntax Tree (AST) into a logical plan using the `QueryBuilder`. This stage involves binding identifiers to catalog objects and applying cost-based or rule-based optimizations.
*   **Optimization**: Includes join reordering, predicate pushdown, and shuffle strategy selection based on `TableStatsInfo`.
*   **Details**: For plan building and optimization rules, see [Query Planning and Optimization](#3.2).

Sources: [pkg/sql/plan/query_builder.go:138-170](), [pkg/sql/plan/stats.go:180-196]()

### 3. Query Compilation and Execution
The `Compile` struct transforms the optimized logical plan into a tree of `Scope` objects. Each scope contains a `vm.Operator` pipeline (e.g., `TableScan`, `HashJoin`, `Group`). MatrixOne supports distributed execution where a coordinator CN dispatches sub-scopes to worker CNs.
*   **Execution Models**: Supports TP (Single CN), AP_ONECN, and AP_MULTICN.
*   **Details**: For VM operators and distributed execution, see [Query Compilation and Execution](#3.3).

Sources: [pkg/sql/compile/compile.go:133-154](), [pkg/sql/compile/scope.go:65-98](), [pkg/sql/compile/operator.go:145-154]()

### 4. Expression Binding and Evaluation
Expressions (arithmetic, logical, functions) are bound from the AST to a plan-time representation and evaluated at runtime using the colexec framework. MatrixOne uses a vectorized expression evaluation system.
*   **Details**: For the function registry and runtime evaluation, see [Expression Binding and Evaluation](#3.4).

Sources: [pkg/sql/plan/utils.go:53-78](), [pkg/sql/plan/base_binder.go]()

### 5. DML and DDL Processing
Data Manipulation (INSERT/UPDATE/DELETE) and Data Definition (CREATE/ALTER/DROP) follow specialized paths. DML involves constraint checking and writing to the `disttae` workspace, while DDL manages the system catalog.
*   **Details**: See [DML Statement Processing](#3.5) and [DDL Statement Processing](#3.6).

Sources: [pkg/frontend/mysql_cmd_executor.go:96-128](), [pkg/sql/parsers/dialect/mysql/mysql_sql.y:85-128]()

## System Entity Mapping

The following diagram maps the logical SQL processing stages to the primary Go structs and interfaces responsible for them.

```mermaid
classDiagram
    class Frontend {
        <<Service>>
        RoutineManager
        Session
        MysqlCmdExecutor
    }
    class Planner {
        <<Package plan>>
        QueryBuilder
        BindContext
        Optimizer
    }
    class Compiler {
        <<Package compile>>
        Compile
        Scope
    }
    class Executor {
        <<Package vm>>
        Operator
        Process
    }

    Frontend ..> Planner : "1. tree.Statement (AST)"
    Planner ..> Compiler : "2. plan.Plan"
    Compiler ..> Executor : "3. vm.Operator Tree"
```
Sources: [pkg/frontend/mysql_cmd_executor.go:194-212](), [pkg/sql/compile/compile.go:124-154](), [pkg/sql/plan/query_builder.go:138-170](), [pkg/vm/process/process.go]()

## Execution Type Determination
MatrixOne dynamically chooses an execution strategy based on estimated cost and query characteristics:
*   **TP**: Low-latency, single-row or small-range lookups.
*   **AP_ONECN**: Analytical queries that fit within a single node's resources.
*   **AP_MULTICN**: Large-scale analytical queries requiring distributed parallel processing and data shuffling.

Sources: [pkg/sql/plan/stats.go:102-108](), [pkg/sql/compile/compile.go:110-117]()

---

# Page: MySQL Protocol and Frontend Layer

# MySQL Protocol and Frontend Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/config/configuration.go](pkg/config/configuration.go)
- [pkg/frontend/authenticate.go](pkg/frontend/authenticate.go)
- [pkg/frontend/authenticate_test.go](pkg/frontend/authenticate_test.go)
- [pkg/frontend/back_exec.go](pkg/frontend/back_exec.go)
- [pkg/frontend/compiler_context.go](pkg/frontend/compiler_context.go)
- [pkg/frontend/computation_wrapper.go](pkg/frontend/computation_wrapper.go)
- [pkg/frontend/computation_wrapper_test.go](pkg/frontend/computation_wrapper_test.go)
- [pkg/frontend/internal_executor.go](pkg/frontend/internal_executor.go)
- [pkg/frontend/mysql_buffer.go](pkg/frontend/mysql_buffer.go)
- [pkg/frontend/mysql_buffer_test.go](pkg/frontend/mysql_buffer_test.go)
- [pkg/frontend/mysql_cmd_executor.go](pkg/frontend/mysql_cmd_executor.go)
- [pkg/frontend/mysql_cmd_executor_test.go](pkg/frontend/mysql_cmd_executor_test.go)
- [pkg/frontend/mysql_protocol.go](pkg/frontend/mysql_protocol.go)
- [pkg/frontend/mysql_protocol_test.go](pkg/frontend/mysql_protocol_test.go)
- [pkg/frontend/prepared_explain_test.go](pkg/frontend/prepared_explain_test.go)
- [pkg/frontend/protocol.go](pkg/frontend/protocol.go)
- [pkg/frontend/protocol_test.go](pkg/frontend/protocol_test.go)
- [pkg/frontend/routine.go](pkg/frontend/routine.go)
- [pkg/frontend/routine_manager.go](pkg/frontend/routine_manager.go)
- [pkg/frontend/routine_manager_test.go](pkg/frontend/routine_manager_test.go)
- [pkg/frontend/routine_test.go](pkg/frontend/routine_test.go)
- [pkg/frontend/server.go](pkg/frontend/server.go)
- [pkg/frontend/session.go](pkg/frontend/session.go)
- [pkg/frontend/session_test.go](pkg/frontend/session_test.go)
- [pkg/frontend/test/types_mock.go](pkg/frontend/test/types_mock.go)
- [pkg/frontend/txn.go](pkg/frontend/txn.go)
- [pkg/frontend/txn_test.go](pkg/frontend/txn_test.go)
- [pkg/frontend/types.go](pkg/frontend/types.go)
- [pkg/frontend/util.go](pkg/frontend/util.go)
- [pkg/frontend/util_test.go](pkg/frontend/util_test.go)
- [pkg/frontend/variables.go](pkg/frontend/variables.go)
- [pkg/sql/colexec/evalExpression.go](pkg/sql/colexec/evalExpression.go)
- [pkg/sql/colexec/evalExpressionReset.go](pkg/sql/colexec/evalExpressionReset.go)
- [pkg/sql/colexec/evalExpression_test.go](pkg/sql/colexec/evalExpression_test.go)
- [pkg/sql/compile/sql_executor.go](pkg/sql/compile/sql_executor.go)
- [pkg/sql/compile/sql_executor_context.go](pkg/sql/compile/sql_executor_context.go)
- [pkg/sql/parsers/dialect/mysql/keywords.go](pkg/sql/parsers/dialect/mysql/keywords.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.go](pkg/sql/parsers/dialect/mysql/mysql_sql.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.y](pkg/sql/parsers/dialect/mysql/mysql_sql.y)
- [pkg/sql/parsers/dialect/mysql/mysql_sql_test.go](pkg/sql/parsers/dialect/mysql/mysql_sql_test.go)
- [pkg/sql/parsers/tree/alter.go](pkg/sql/parsers/tree/alter.go)
- [pkg/sql/parsers/tree/create.go](pkg/sql/parsers/tree/create.go)
- [pkg/sql/plan/function/function.go](pkg/sql/plan/function/function.go)
- [pkg/sql/plan/rule/constant_fold.go](pkg/sql/plan/rule/constant_fold.go)
- [pkg/sql/plan/utils_test.go](pkg/sql/plan/utils_test.go)
- [pkg/sql/plan/visit_plan_rule.go](pkg/sql/plan/visit_plan_rule.go)
- [pkg/sql/plan/visit_plan_rule_test.go](pkg/sql/plan/visit_plan_rule_test.go)
- [pkg/tests/issues/issue_25753_test.go](pkg/tests/issues/issue_25753_test.go)
- [pkg/tests/issues/issue_26095_test.go](pkg/tests/issues/issue_26095_test.go)
- [pkg/tests/issues/issue_26874_test.go](pkg/tests/issues/issue_26874_test.go)
- [pkg/util/executor/options.go](pkg/util/executor/options.go)
- [pkg/util/executor/types.go](pkg/util/executor/types.go)
- [pkg/util/trace/impl/motrace/Aggr_test.go](pkg/util/trace/impl/motrace/Aggr_test.go)
- [pkg/util/trace/impl/motrace/buffer_pipe_test.go](pkg/util/trace/impl/motrace/buffer_pipe_test.go)
- [pkg/util/trace/impl/motrace/config.go](pkg/util/trace/impl/motrace/config.go)
- [pkg/util/trace/impl/motrace/ptrace.go](pkg/util/trace/impl/motrace/ptrace.go)
- [pkg/util/trace/impl/motrace/report_log.go](pkg/util/trace/impl/motrace/report_log.go)
- [pkg/util/trace/impl/motrace/report_statement.go](pkg/util/trace/impl/motrace/report_statement.go)
- [pkg/util/trace/impl/motrace/report_statement_test.go](pkg/util/trace/impl/motrace/report_statement_test.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array.go](pkg/util/trace/impl/motrace/statistic/stats_array.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array_test.go](pkg/util/trace/impl/motrace/statistic/stats_array_test.go)
- [pkg/util/trace/impl/motrace/trace.go](pkg/util/trace/impl/motrace/trace.go)
- [test/distributed/cases/log/query_stats.result](test/distributed/cases/log/query_stats.result)
- [test/distributed/cases/log/query_stats.sql](test/distributed/cases/log/query_stats.sql)
- [test/distributed/cases/prepare/prepare_string_null_reset.result](test/distributed/cases/prepare/prepare_string_null_reset.result)
- [test/distributed/cases/prepare/prepare_string_null_reset.sql](test/distributed/cases/prepare/prepare_string_null_reset.sql)

</details>



## Purpose and Scope

This document describes the MySQL protocol handler and frontend layer of MatrixOne, which forms the entry point for all client connections. The frontend layer is responsible for:

- Accepting and managing TCP connections from MySQL clients.
- Implementing the MySQL wire protocol for handshake, authentication, and command execution.
- Managing user sessions, including authentication, authorization, and session state.
- Dispatching SQL commands to the query execution pipeline.
- Formatting and sending results back to clients.

For information about how SQL queries are processed after reaching the frontend, see [Query Planning and Optimization (3.2)]() and [Query Compilation and Execution (3.3)]().

---

## Architecture Overview

The frontend layer consists of three main components:

1.  **MySQL Protocol Handler** (`MysqlProtocolImpl`): Implements the MySQL wire protocol, managing packet encoding/decoding and the handshake process.
2.  **Session Management** (`Session`): Maintains per-connection state including authentication, variables, and transaction context.
3.  **Command Executor** (`mysql_cmd_executor.go`): Dispatches and executes different statement types.

### Component Interaction Diagram

```mermaid
graph TB
    subgraph Client["Client Layer"]
        MySQLClient["MySQL Client"]
    end
    
    subgraph Frontend["Frontend Layer (pkg/frontend)"]
        RoutineManager["RoutineManager"]
        Routine["Routine"]
        MysqlProtocolImpl["MysqlProtocolImpl"]
        Session["Session"]
        TxnComputationWrapper["TxnComputationWrapper"]
        
        subgraph Handlers["Command Handlers"]
            doComQuery["doComQuery()"]
            handleSetVar["handleSetVar()"]
            handlePrepareStmt["handlePrepareStmt()"]
            doPrepareStmt["doPrepareStmt()"]
            handleShowVariables["handleShowVariables()"]
            doUse["doUse()"]
        end
    end
    
    subgraph Auth["Authentication (authenticate.go)"]
        GetTenantInfo["GetTenantInfo()"]
        determineUserHasPrivilegeSet["determineUserHasPrivilegeSet()"]
    end
    
    subgraph Parser["SQL Parser"]
        mysqlParse["mysql.Parse()"]
    end
    
    subgraph Planning["Query Planning"]
        buildPlan["buildPlanWithAuthorization()"]
        TxnHandler["TxnHandler"]
    end
    
    MySQLClient -->|"TCP connection"| RoutineManager
    RoutineManager -->|"creates"| Routine
    Routine -->|"uses"| MysqlProtocolImpl
    MysqlProtocolImpl -->|"reads packets"| MysqlProtocolImpl
    MysqlProtocolImpl -->|"authenticates"| GetTenantInfo
    GetTenantInfo -->|"tenant info"| Session
    
    Routine -->|"dispatches commands"| doComQuery
    doComQuery -->|"SQL text"| TxnComputationWrapper
    TxnComputationWrapper -->|"SET statements"| handleSetVar
    TxnComputationWrapper -->|"PREPARE"| handlePrepareStmt
    handlePrepareStmt -->|"creates"| doPrepareStmt
    doComQuery -->|"SHOW VARIABLES"| handleShowVariables
    doComQuery -->|"USE database"| doUse
    
    doComQuery -->|"SQL text"| mysqlParse
    mysqlParse -->|"AST"| buildPlan
    buildPlan -->|"checks privileges"| determineUserHasPrivilegeSet
    Session -->|"manages txn"| TxnHandler
```

**Sources:** [pkg/frontend/mysql_cmd_executor.go:194-253](), [pkg/frontend/mysql_protocol.go:207-288](), [pkg/frontend/session.go:137-260](), [pkg/frontend/computation_wrapper.go:62-112]()

---

## MySQL Protocol Implementation

### Protocol Handler: MysqlProtocolImpl

The `MysqlProtocolImpl` struct [pkg/frontend/mysql_protocol.go:207-288]() implements the MySQL wire protocol. It handles the low-level communication using an `IOPackage` [pkg/frontend/mysql_protocol.go:213]().

| Component | Purpose |
|-----------|---------|
| `sequenceId` | Packet sequence counter, reset to 0 per command [pkg/frontend/mysql_protocol.go:233](). |
| `salt` | Random bytes for authentication challenge [pkg/frontend/mysql_protocol.go:220](). |
| `capability` | Negotiated client-server capabilities [pkg/frontend/mysql_protocol.go:238](). |
| `collationID`, `charset` | Character set and collation settings [pkg/frontend/mysql_protocol.go:241-247](). |
| `maxClientPacketSize` | Maximum payload size per packet [pkg/frontend/mysql_protocol.go:249-250](). |
| `username`, `database` | Connection credentials and default database [pkg/frontend/mysql_protocol.go:253-260](). |

**Sources:** [pkg/frontend/mysql_protocol.go:207-288](), [pkg/frontend/mysql_protocol.go:54-69]()

### Packet Structure

MySQL protocol packets follow a fixed format:
1.  **Payload Length**: 3 bytes.
2.  **Sequence ID**: 1 byte.
3.  **Payload**: N bytes.

The `MaxPayloadSize` is `(1 << 24) - 1` bytes [pkg/frontend/mysql_protocol.go:167](). If the payload exceeds this, it is split across multiple packets.

**Sources:** [pkg/frontend/mysql_protocol.go:161-167]()

---

## Session Management

### Session Structure

The `Session` struct [pkg/frontend/session.go:137-260]() maintains all per-connection state. It embeds `feSessionImpl` [pkg/frontend/session.go:138]().

| Field | Purpose |
|-------|---------|
| `proc` | The `process.Process` context for query execution [pkg/frontend/session.go:148](). |
| `userDefinedVars` | Map of user-defined variables (e.g., `@var`) [pkg/frontend/session.go:155](). |
| `tempTables` | Maps session-specific temporary table aliases to real names [pkg/frontend/session.go:160-162](). |
| `prepareStmts` | Map of cached `PrepareStmt` objects [pkg/frontend/session.go:182](). |
| `txnHandler` | Manages transaction lifecycle (Begin, Commit, Rollback) [pkg/frontend/txn.go](). |

**Sources:** [pkg/frontend/session.go:137-205](), [pkg/frontend/session.go:62-83]()

### Authentication and Authorization

Authentication is handled by `GetTenantInfo` [pkg/frontend/authenticate.go:157](), which parses the username string. MatrixOne supports a multi-tenant username format: `tenant:user:role` or `tenant#user#role` [pkg/frontend/authenticate.go:135-154]().

#### TenantInfo Struct
The `TenantInfo` struct [pkg/frontend/authenticate.go:77-94]() stores:
- `Tenant`: Account name [pkg/frontend/authenticate.go:79]().
- `User`: Username [pkg/frontend/authenticate.go:80]().
- `TenantID`, `UserID`, `DefaultRoleID`: Internal numeric identifiers [pkg/frontend/authenticate.go:83-85]().

**Sources:** [pkg/frontend/authenticate.go:77-106](), [pkg/frontend/authenticate.go:204-215]()

---

## Command Execution Pipeline

### TxnComputationWrapper

The `TxnComputationWrapper` [pkg/frontend/computation_wrapper.go:62-112]() bridges the frontend command handler and the SQL compiler. It holds the `tree.Statement` (AST), the `plan.Plan`, and the `Compile` instance [pkg/frontend/computation_wrapper.go:63-67]().

Key methods:
- `Plan()`: Returns the logical plan [pkg/frontend/computation_wrapper.go:166-168]().
- `GetAst()`: Returns the parsed AST [pkg/frontend/computation_wrapper.go:177-179]().
- `BinaryExecute()`: Indicates if it's a binary-protocol execution [pkg/frontend/computation_wrapper.go:129-131]().

**Sources:** [pkg/frontend/computation_wrapper.go:55-112](), [pkg/frontend/computation_wrapper.go:181-209]()

### Command Dispatching

Commands are received via `MysqlProtocolImpl.GetCommand()` and dispatched in the `mysql_cmd_executor.go`.

| Command | Handler | Description |
|---------|---------|-------------|
| `COM_QUERY` | `doComQuery()` | Handles text-based SQL queries [pkg/frontend/mysql_cmd_executor.go:101](). |
| `COM_STMT_PREPARE` | `handlePrepareStmt()` | Handles `PREPARE` commands [pkg/frontend/mysql_cmd_executor.go:1197](). |
| `COM_INIT_DB` | `handleChangeDB()` | Handles `USE database` commands [pkg/frontend/mysql_cmd_executor.go:637](). |
| `COM_FIELD_LIST` | `handleCmdFieldList()` | Handles metadata requests for tables [pkg/frontend/mysql_cmd_executor.go:726](). |

#### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Protocol as MysqlProtocolImpl
    participant Executor as mysql_cmd_executor
    participant CW as TxnComputationWrapper
    participant Compile as compile.Compile

    Client->>Protocol: Send COM_QUERY (SQL)
    Protocol->>Executor: doComQuery(SQL)
    Executor->>Executor: parsers.Parse(SQL)
    Executor->>CW: InitTxnComputationWrapper(AST)
    Executor->>CW: RecordStatement()
    Executor->>Compile: NewCompile(Plan)
    Compile->>Compile: Run()
    Compile-->>Executor: Result Batches
    Executor->>Protocol: SendResultSet()
    Protocol->>Client: MySQL Data Packets
```

**Sources:** [pkg/frontend/mysql_cmd_executor.go:101-177](), [pkg/frontend/mysql_cmd_executor.go:579-604](), [pkg/frontend/computation_wrapper.go:114-127]()

---

## Prepared Statements

Prepared statements are managed per session. Binary protocol prepared statements use a generated name prefixed with `__mo_stmt_id` [pkg/frontend/mysql_cmd_executor.go:131-141]().

The `PrepareStmt` object caches the AST and Plan to avoid re-parsing and re-optimization for subsequent `EXECUTE` commands [pkg/frontend/mysql_cmd_executor.go:1240-1277]().

**Sources:** [pkg/frontend/mysql_cmd_executor.go:131-168](), [pkg/frontend/mysql_cmd_executor.go:1180-1194]()

---

## Transaction Management (TxnHandler)

The `TxnHandler` (accessed via `ses.GetTxnHandler()`) tracks the transaction state of the session. It manages:
- **Autocommit**: Controlled by the `OPTION_NOT_AUTOCOMMIT` bit [pkg/frontend/mysql_cmd_executor.go:117]().
- **InMultiStmtTransaction**: Tracks if the session is currently within a `BEGIN...COMMIT` block [pkg/frontend/mysql_cmd_executor.go:122]().
- **Write Conflicts**: Detects if a transaction must be aborted due to conflicts [pkg/frontend/mysql_cmd_executor.go:126-128]().

**Sources:** [pkg/frontend/mysql_cmd_executor.go:116-129](), [pkg/frontend/session.go:137-180]()

---

## Utility and Variables

### System Variables
MatrixOne supports session and global system variables. These are categorized by `Scope` (ScopeGlobal, ScopeSession, ScopeBoth) [pkg/frontend/variables.go:104-108](). The system uses specific types like `SystemVariableBoolType`, `SystemVariableIntType`, etc., to handle conversion and validation [pkg/frontend/variables.go:142-149]().

### Expression Evaluation
The frontend provides `getExprValue` to evaluate simple expressions (like those in `SET` or `USE`) by wrapping them in a `SELECT (expr) FROM dual` and running them through the internal executor [pkg/frontend/util.go:192-258]().

**Sources:** [pkg/frontend/variables.go:102-140](), [pkg/frontend/util.go:192-263]()

---

# Page: Query Planning and Optimization

# Query Planning and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/frontend/authenticate2.go](pkg/frontend/authenticate2.go)
- [pkg/frontend/authenticate2_test.go](pkg/frontend/authenticate2_test.go)
- [pkg/frontend/protected_database_test.go](pkg/frontend/protected_database_test.go)
- [pkg/sql/colexec/aggexec/empty_result.go](pkg/sql/colexec/aggexec/empty_result.go)
- [pkg/sql/colexec/aggexec/empty_result_test.go](pkg/sql/colexec/aggexec/empty_result_test.go)
- [pkg/sql/compile/max_dop_test.go](pkg/sql/compile/max_dop_test.go)
- [pkg/sql/compile/scan_scheduler.go](pkg/sql/compile/scan_scheduler.go)
- [pkg/sql/compile/scheduler.go](pkg/sql/compile/scheduler.go)
- [pkg/sql/compile/scheduler_test.go](pkg/sql/compile/scheduler_test.go)
- [pkg/sql/plan/agg_pushdown_pullup.go](pkg/sql/plan/agg_pushdown_pullup.go)
- [pkg/sql/plan/apply_indices.go](pkg/sql/plan/apply_indices.go)
- [pkg/sql/plan/apply_indices_fulltext.go](pkg/sql/plan/apply_indices_fulltext.go)
- [pkg/sql/plan/apply_indices_test.go](pkg/sql/plan/apply_indices_test.go)
- [pkg/sql/plan/base_binder.go](pkg/sql/plan/base_binder.go)
- [pkg/sql/plan/bind_context.go](pkg/sql/plan/bind_context.go)
- [pkg/sql/plan/build.go](pkg/sql/plan/build.go)
- [pkg/sql/plan/build_show.go](pkg/sql/plan/build_show.go)
- [pkg/sql/plan/build_test.go](pkg/sql/plan/build_test.go)
- [pkg/sql/plan/distinct_agg.go](pkg/sql/plan/distinct_agg.go)
- [pkg/sql/plan/flatten_subquery.go](pkg/sql/plan/flatten_subquery.go)
- [pkg/sql/plan/flatten_subquery_test.go](pkg/sql/plan/flatten_subquery_test.go)
- [pkg/sql/plan/function/func_prefix.go](pkg/sql/plan/function/func_prefix.go)
- [pkg/sql/plan/function/func_prefix_test.go](pkg/sql/plan/function/func_prefix_test.go)
- [pkg/sql/plan/group_by_hash_key_test.go](pkg/sql/plan/group_by_hash_key_test.go)
- [pkg/sql/plan/index_helpers.go](pkg/sql/plan/index_helpers.go)
- [pkg/sql/plan/index_hint.go](pkg/sql/plan/index_hint.go)
- [pkg/sql/plan/join_order.go](pkg/sql/plan/join_order.go)
- [pkg/sql/plan/mock.go](pkg/sql/plan/mock.go)
- [pkg/sql/plan/opt_misc.go](pkg/sql/plan/opt_misc.go)
- [pkg/sql/plan/partition_topn.go](pkg/sql/plan/partition_topn.go)
- [pkg/sql/plan/query_builder.go](pkg/sql/plan/query_builder.go)
- [pkg/sql/plan/query_builder_test.go](pkg/sql/plan/query_builder_test.go)
- [pkg/sql/plan/shuffle.go](pkg/sql/plan/shuffle.go)
- [pkg/sql/plan/shuffle_algo.go](pkg/sql/plan/shuffle_algo.go)
- [pkg/sql/plan/shuffle_test.go](pkg/sql/plan/shuffle_test.go)
- [pkg/sql/plan/stats.go](pkg/sql/plan/stats.go)
- [pkg/sql/plan/stats_test.go](pkg/sql/plan/stats_test.go)
- [pkg/sql/plan/types.go](pkg/sql/plan/types.go)
- [pkg/sql/plan/utils.go](pkg/sql/plan/utils.go)
- [pkg/sql/schedule/placement.go](pkg/sql/schedule/placement.go)
- [pkg/sql/schedule/placement_test.go](pkg/sql/schedule/placement_test.go)
- [pkg/sql/schedule/scan.go](pkg/sql/schedule/scan.go)
- [pkg/sql/schedule/scan_test.go](pkg/sql/schedule/scan_test.go)
- [pkg/tests/issues/issue_26859_test.go](pkg/tests/issues/issue_26859_test.go)
- [pkg/vm/engine/disttae/stats.go](pkg/vm/engine/disttae/stats.go)
- [pkg/vm/engine/disttae/stats_test.go](pkg/vm/engine/disttae/stats_test.go)
- [test/distributed/cases/dml/select/sp_table.result](test/distributed/cases/dml/select/sp_table.result)
- [test/distributed/cases/dml/select/sp_table.sql](test/distributed/cases/dml/select/sp_table.sql)
- [test/distributed/cases/dml/show/show.result](test/distributed/cases/dml/show/show.result)
- [test/distributed/cases/dml/show/show.test](test/distributed/cases/dml/show/show.test)
- [test/distributed/cases/fulltext/fulltext_subquery.result](test/distributed/cases/fulltext/fulltext_subquery.result)
- [test/distributed/cases/fulltext/fulltext_subquery.sql](test/distributed/cases/fulltext/fulltext_subquery.sql)
- [test/distributed/cases/optimizer/associative.result](test/distributed/cases/optimizer/associative.result)
- [test/distributed/cases/optimizer/associative.sql](test/distributed/cases/optimizer/associative.sql)
- [test/distributed/cases/optimizer/index_cast_optimization.result](test/distributed/cases/optimizer/index_cast_optimization.result)
- [test/distributed/cases/optimizer/index_hint.result](test/distributed/cases/optimizer/index_hint.result)
- [test/distributed/cases/optimizer/index_hint.sql](test/distributed/cases/optimizer/index_hint.sql)
- [test/distributed/cases/optimizer/pushdown.result](test/distributed/cases/optimizer/pushdown.result)
- [test/distributed/cases/optimizer/pushdown.test](test/distributed/cases/optimizer/pushdown.test)
- [test/distributed/cases/optimizer/secondary_index_range.result](test/distributed/cases/optimizer/secondary_index_range.result)
- [test/distributed/cases/optimizer/secondary_index_range.sql](test/distributed/cases/optimizer/secondary_index_range.sql)
- [test/distributed/cases/subquery/correlated-limit.result](test/distributed/cases/subquery/correlated-limit.result)
- [test/distributed/cases/subquery/correlated-limit.sql](test/distributed/cases/subquery/correlated-limit.sql)
- [test/distributed/cases/subquery/scalar_correlated_projection.result](test/distributed/cases/subquery/scalar_correlated_projection.result)
- [test/distributed/cases/subquery/scalar_correlated_projection.sql](test/distributed/cases/subquery/scalar_correlated_projection.sql)
- [test/distributed/cases/tenant/privilege/create_user_default_role.result](test/distributed/cases/tenant/privilege/create_user_default_role.result)
- [test/distributed/cases/tenant/privilege/create_user_default_role.sql](test/distributed/cases/tenant/privilege/create_user_default_role.sql)
- [test/distributed/cases/tenant/privilege/protected_database.result](test/distributed/cases/tenant/privilege/protected_database.result)
- [test/distributed/cases/tenant/privilege/protected_database.sql](test/distributed/cases/tenant/privilege/protected_database.sql)
- [test/distributed/cases/tenant/tenant.result](test/distributed/cases/tenant/tenant.result)
- [test/distributed/cases/tenant/tenant.test](test/distributed/cases/tenant/tenant.test)
- [test/distributed/cases/zz_accesscontrol/account_restricted.result](test/distributed/cases/zz_accesscontrol/account_restricted.result)
- [test/distributed/cases/zz_accesscontrol/account_restricted.sql](test/distributed/cases/zz_accesscontrol/account_restricted.sql)
- [test/distributed/cases/zz_accesscontrol/create_account.result](test/distributed/cases/zz_accesscontrol/create_account.result)

</details>



## Purpose and Scope

This document describes the query planning and optimization phase in MatrixOne's SQL processing pipeline. This phase takes a parsed Abstract Syntax Tree (AST) from the SQL parser and transforms it into an optimized logical query plan. The planning process includes binding column references, applying optimization rules, cost-based join ordering, and determining data distribution strategies for multi-CN execution.

For information about the preceding parsing phase, see [MySQL Protocol and Frontend Layer](#3.1). For details on how the logical plan is compiled into a physical execution plan, see [Query Compilation and Execution](#3.3).

## QueryBuilder Architecture

The `QueryBuilder` is the central structure responsible for constructing and optimizing query plans. It maintains the state needed throughout the planning process and coordinates all optimization passes.

### Core Data Structures

```mermaid
graph TB
    subgraph "QueryBuilder [pkg/sql/plan/query_builder.go]"
        QB["QueryBuilder struct"]
        Query["plan.Query"]
        CompCtx["CompilerContext"]
        BindCtx["BindContext array"]
    end
    
    subgraph "Query Plan [pkg/pb/plan/plan.proto]"
        Nodes["Nodes array"]
        Steps["Steps - root nodes"]
        Metadata["nameByColRef<br/>tag2Table<br/>tag2NodeID"]
    end
    
    subgraph "Context Management"
        StatsCache["StatsCache [pkg/sql/plan/stats.go]"]
        OptHints["OptimizerHints"]
        OptHistory["optimizationHistory"]
    end
    
    QB --> Query
    QB --> CompCtx
    QB --> BindCtx
    Query --> Nodes
    Query --> Steps
    QB --> Metadata
    CompCtx --> StatsCache
    QB --> OptHints
    QB --> OptHistory
```

**Key QueryBuilder Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `qry` | `*plan.Query` | The query plan being constructed |
| `compCtx` | `CompilerContext` | Access to catalog, statistics, session variables |
| `ctxByNode` | `[]*BindContext` | Binding context for each node in the plan |
| `nameByColRef` | `map[[2]int32]string` | Maps `[RelPos, ColPos]` to column names |
| `tag2Table` | `map[int32]*TableDef` | Maps binding tags to table definitions |
| `tag2NodeID` | `map[int32]int32` | Maps binding tags to node IDs |
| `nextBindTag` | `int32` | Counter for assigning unique binding tags |
| `skipStats` | `bool` | Whether to skip statistics lookup |
| `optimizationHistory` | `[]string` | Records optimization steps for debugging |

Sources: [pkg/sql/plan/query_builder.go:137-170](), [pkg/sql/plan/types.go:51-83]()

### QueryBuilder Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant Frontend as Frontend<br/>buildAndOptimizePlan
    participant QB as QueryBuilder
    participant Parser as SQL Parser
    participant Optimizer as Optimization Passes
    participant Stats as Statistics Cache
    
    Client->>Frontend: SQL Statement
    Frontend->>Parser: Parse SQL
    Parser-->>Frontend: tree.Statement (AST)
    
    Frontend->>QB: NewQueryBuilder()
    Note over QB: Initialize with query type,<br/>compiler context, flags
    
    Frontend->>QB: bindSelect/bindInsert/etc
    loop For each table/subquery
        QB->>QB: Create BindContext
        QB->>QB: Bind columns, expressions
        QB->>QB: Build plan nodes
    end
    
    QB->>QB: createQuery()
    QB->>Stats: Load table statistics
    Stats-->>QB: StatsInfo
    
    QB->>Optimizer: Apply optimization rules
    loop Optimization passes
        Optimizer->>Optimizer: Join reordering
        Optimizer->>Optimizer: Predicate pushdown
        Optimizer->>Optimizer: Projection pruning
        Optimizer->>Optimizer: Shuffle determination
    end
    
    QB-->>Frontend: plan.Query
    Frontend-->>Client: Optimized plan
```

Sources: [pkg/sql/plan/build.go:32-102](), [pkg/sql/plan/query_builder.go:74-170]()

## Query Plan Construction

The query builder transforms the AST into a logical plan tree consisting of `plan.Node` objects. Each node represents a logical operator like table scan, join, aggregation, or projection.

### Binding Process

Expression binding resolves column references, function calls, and subqueries from the AST into typed plan expressions using the `baseBinder`.

```mermaid
graph LR
    subgraph "AST Level [pkg/sql/parsers/tree]"
        UnresolvedName["tree.UnresolvedName<br/>'table.column'"]
        FuncExpr["tree.FuncExpr<br/>'SUM(x)'"]
        Subquery["tree.Subquery"]
    end
    
    subgraph "Binding [pkg/sql/plan/base_binder.go]"
        Binder["baseBinder"]
        BindCtx["BindContext"]
        ColRefMap["nameByColRef"]
    end
    
    subgraph "Plan Level [pkg/pb/plan/plan.proto]"
        ColRef["plan.Expr_Col<br/>RelPos, ColPos"]
        AggFunc["plan.Expr_F<br/>Func: sum"]
        SubPlan["plan.Expr_Sub<br/>Subquery node"]
    end
    
    UnresolvedName --> Binder
    FuncExpr --> Binder
    Subquery --> Binder
    
    Binder --> BindCtx
    BindCtx --> ColRefMap
    
    Binder --> ColRef
    Binder --> AggFunc
    Binder --> SubPlan
```

**Column Reference Binding**

When a column name is encountered, the `baseBinder.BindColRef` function:
1. Searches for the table binding (tag) in the `BindContext`.
2. Locates the column position within that table's `TableDef`.
3. Creates a `plan.Expr_Col` with `RelPos` (binding tag) and `ColPos` (column index).
4. Stores metadata in `nameByColRef` for later human-readable display.

Sources: [pkg/sql/plan/base_binder.go:58-220](), [pkg/sql/plan/query_builder.go:144-148]()

## Statistics and Cost Estimation

MatrixOne uses table and column statistics for cost-based optimization decisions. Statistics are managed via `StatsCache` and distributed across the cluster.

### Statistics Infrastructure

```mermaid
graph TB
    subgraph "Statistics Collection [pkg/vm/engine/disttae/stats.go]"
        TableStats["TableStatsInfo"]
        ColumnZMs["Zone Maps"]
        NDVs["NDV estimates"]
        ObjCount["Object counts"]
    end
    
    subgraph "Statistics Cache [pkg/sql/plan/stats.go]"
        StatsCache["StatsCache"]
        StatsWrapper["StatsInfoWrapper"]
        PBStats["pb.StatsInfo"]
    end
    
    subgraph "Usage"
        Selectivity["Selectivity Estimation"]
        JoinOrder["Join Order Decisions"]
        ShuffleType["Shuffle Type Selection"]
        ExecType["TP/AP Classification"]
    end
    
    TableStats --> StatsCache
    ColumnZMs --> StatsCache
    NDVs --> StatsCache
    ObjCount --> StatsCache
    
    StatsCache --> StatsWrapper
    StatsWrapper --> PBStats
    
    PBStats --> Selectivity
    PBStats --> JoinOrder
    PBStats --> ShuffleType
    PBStats --> ExecType
```

**StatsInfo Structure**

The `pb.StatsInfo` contains:
- `TableCnt`: Total row count [pkg/sql/plan/stats.go:177]().
- `NdvMap`: Distinct value counts per column [pkg/sql/plan/stats.go:167]().
- `MinValMap`, `MaxValMap`: Value ranges [pkg/sql/plan/stats.go:168-169]().
- `ShuffleRangeMap`: Ranges for range-based data distribution [pkg/sql/plan/stats.go:173]().

Sources: [pkg/sql/plan/stats.go:131-178](), [pkg/vm/engine/disttae/stats.go:142-178]()

### Cost Model and Execution Types

MatrixOne classifies queries into three execution types based on estimated cost and data volume:

1. **ExecTypeTP**: Small queries, cost < 240,000, blocks < 32. Optimized for low latency on a single CN [pkg/sql/plan/stats.go:45-48]().
2. **ExecTypeAP_ONECN**: Moderate analytical queries, cost < 160,000 or blocks < 512. Runs on one CN but uses parallel operators [pkg/sql/plan/stats.go:46-47]().
3. **ExecTypeAP_MULTICN**: Large analytical queries exceeding thresholds. Distributed across multiple CN nodes using shuffle strategies [pkg/sql/plan/stats.go:107]().

Sources: [pkg/sql/plan/stats.go:45-108]()

## Optimization Rules

### Column Pruning and Remapping

`remapAllColRefs` eliminates unused columns to reduce I/O and memory. It counts references across the plan and removes `ProjectList` entries that aren't needed by parent nodes or predicates.

Sources: [pkg/sql/plan/query_builder.go:172-186]()

### Predicate Pushdown and Deduction

The optimizer pushes filters down to `TABLE_SCAN` nodes. It also deduces new filters from join conditions:
- If `A.x = B.x` and `B.x = 5`, it deduces `A.x = 5` to push to table A [pkg/sql/plan/utils.go:158-172]().

### Join Order Optimization

MatrixOne reorders joins to minimize intermediate result sizes.
- **Equi-join Selectivity**: `output_rows = (A.rows * B.rows) / max(NDV(A.x), NDV(B.x))` [pkg/sql/plan/stats.go:214-225]().
- **Algorithm**: Uses dynamic programming for small join graphs and heuristics for large ones.

Sources: [pkg/sql/plan/stats.go:213-230]()

### Index Application

The `apply_indices.go` module handles specialized index types:
- **Vector Search**: Calculates over-fetch budgets for ANN search using `BuildOverFetchLimitExpr` [pkg/sql/plan/apply_indices.go:135-180]().
- **Spatial Indices**: Identifies spatial predicates like `st_contains` or `st_within` [pkg/sql/plan/apply_indices.go:51-62]().
- **Full-Text Search**: Transforms text search queries into efficient scan plans.

Sources: [pkg/sql/plan/apply_indices.go:37-180]()

## Shuffle Strategy Determination

For distributed execution (`AP_MULTICN`), the optimizer determines how data is partitioned between CNs.

| Shuffle Type | Strategy | Use Case |
| :--- | :--- | :--- |
| **Hash Shuffle** | `hash(col) % CN_count` | Default for high-NDV columns without range stats [pkg/sql/plan/shuffle.go:40](). |
| **Range Shuffle** | Partition by value ranges | Used for sorted keys or columns with precise min/max stats [pkg/sql/plan/shuffle.go:183-185](). |
| **Hybrid Shuffle** | Mixed hash and range | Optimized for skewed data distributions [pkg/sql/plan/shuffle.go:39](). |

Sources: [pkg/sql/plan/shuffle.go:35-54](), [pkg/sql/plan/shuffle.go:171-186]()

## Integration with DML

Query planning for `INSERT`, `UPDATE`, and `DELETE` includes additional steps for constraint enforcement:
- **Foreign Keys**: Generates `DetectSqls` for self-referencing foreign keys [pkg/sql/plan/build.go:181-187]().
- **Secondary Indices**: Appends maintenance steps for Full-Text or Vector indices using `finishIrregularIndexMaintenance` [pkg/sql/plan/build.go:153-157]().

Sources: [pkg/sql/plan/build.go:104-195](), [pkg/sql/plan/build_show.go:88-171]()

---

# Page: Query Compilation and Execution

# Query Compilation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/container/batch/batch_set.go](pkg/container/batch/batch_set.go)
- [pkg/container/batch/batch_set_test.go](pkg/container/batch/batch_set_test.go)
- [pkg/container/pSpool/buffer.go](pkg/container/pSpool/buffer.go)
- [pkg/container/pSpool/copy.go](pkg/container/pSpool/copy.go)
- [pkg/container/pSpool/method.go](pkg/container/pSpool/method.go)
- [pkg/container/pSpool/receiver.go](pkg/container/pSpool/receiver.go)
- [pkg/container/pSpool/sender.go](pkg/container/pSpool/sender.go)
- [pkg/container/pSpool/sender_test.go](pkg/container/pSpool/sender_test.go)
- [pkg/pb/pipeline/pipeline.pb.go](pkg/pb/pipeline/pipeline.pb.go)
- [pkg/pb/plan/plan.pb.go](pkg/pb/plan/plan.pb.go)
- [pkg/perfcounter/context.go](pkg/perfcounter/context.go)
- [pkg/perfcounter/context_test.go](pkg/perfcounter/context_test.go)
- [pkg/perfcounter/update.go](pkg/perfcounter/update.go)
- [pkg/sql/colexec/connector/connector.go](pkg/sql/colexec/connector/connector.go)
- [pkg/sql/colexec/connector/types.go](pkg/sql/colexec/connector/types.go)
- [pkg/sql/colexec/connector/types_test.go](pkg/sql/colexec/connector/types_test.go)
- [pkg/sql/colexec/dispatch/dispatch.go](pkg/sql/colexec/dispatch/dispatch.go)
- [pkg/sql/colexec/dispatch/dispatch_test.go](pkg/sql/colexec/dispatch/dispatch_test.go)
- [pkg/sql/colexec/dispatch/sendfunc.go](pkg/sql/colexec/dispatch/sendfunc.go)
- [pkg/sql/colexec/dispatch/types.go](pkg/sql/colexec/dispatch/types.go)
- [pkg/sql/colexec/group/exec2.go](pkg/sql/colexec/group/exec2.go)
- [pkg/sql/colexec/group/group_test.go](pkg/sql/colexec/group/group_test.go)
- [pkg/sql/colexec/group/helper.go](pkg/sql/colexec/group/helper.go)
- [pkg/sql/colexec/group/mergeGroup.go](pkg/sql/colexec/group/mergeGroup.go)
- [pkg/sql/colexec/group/types2.go](pkg/sql/colexec/group/types2.go)
- [pkg/sql/colexec/hashbuild/budget.go](pkg/sql/colexec/hashbuild/budget.go)
- [pkg/sql/colexec/hashbuild/build.go](pkg/sql/colexec/hashbuild/build.go)
- [pkg/sql/colexec/hashbuild/build_test.go](pkg/sql/colexec/hashbuild/build_test.go)
- [pkg/sql/colexec/hashbuild/hashmap.go](pkg/sql/colexec/hashbuild/hashmap.go)
- [pkg/sql/colexec/hashbuild/hashmap_test.go](pkg/sql/colexec/hashbuild/hashmap_test.go)
- [pkg/sql/colexec/hashbuild/spill.go](pkg/sql/colexec/hashbuild/spill.go)
- [pkg/sql/colexec/hashbuild/spill_test.go](pkg/sql/colexec/hashbuild/spill_test.go)
- [pkg/sql/colexec/hashbuild/types.go](pkg/sql/colexec/hashbuild/types.go)
- [pkg/sql/colexec/hashjoin/join.go](pkg/sql/colexec/hashjoin/join.go)
- [pkg/sql/colexec/hashjoin/join_test.go](pkg/sql/colexec/hashjoin/join_test.go)
- [pkg/sql/colexec/hashjoin/mark_dependency_test.go](pkg/sql/colexec/hashjoin/mark_dependency_test.go)
- [pkg/sql/colexec/hashjoin/mark_spill_test.go](pkg/sql/colexec/hashjoin/mark_spill_test.go)
- [pkg/sql/colexec/hashjoin/spill_integration_test.go](pkg/sql/colexec/hashjoin/spill_integration_test.go)
- [pkg/sql/colexec/hashjoin/types.go](pkg/sql/colexec/hashjoin/types.go)
- [pkg/sql/colexec/join_util.go](pkg/sql/colexec/join_util.go)
- [pkg/sql/colexec/join_util_test.go](pkg/sql/colexec/join_util_test.go)
- [pkg/sql/colexec/loopjoin/join.go](pkg/sql/colexec/loopjoin/join.go)
- [pkg/sql/colexec/loopjoin/join_test.go](pkg/sql/colexec/loopjoin/join_test.go)
- [pkg/sql/colexec/loopjoin/types.go](pkg/sql/colexec/loopjoin/types.go)
- [pkg/sql/colexec/mergeorder/order.go](pkg/sql/colexec/mergeorder/order.go)
- [pkg/sql/colexec/mergeorder/order_test.go](pkg/sql/colexec/mergeorder/order_test.go)
- [pkg/sql/colexec/mergeorder/types.go](pkg/sql/colexec/mergeorder/types.go)
- [pkg/sql/colexec/mergetop/top.go](pkg/sql/colexec/mergetop/top.go)
- [pkg/sql/colexec/mergetop/top_test.go](pkg/sql/colexec/mergetop/top_test.go)
- [pkg/sql/colexec/mergetop/types.go](pkg/sql/colexec/mergetop/types.go)
- [pkg/sql/colexec/order/allocation_account_test.go](pkg/sql/colexec/order/allocation_account_test.go)
- [pkg/sql/colexec/order/order.go](pkg/sql/colexec/order/order.go)
- [pkg/sql/colexec/order/order_test.go](pkg/sql/colexec/order/order_test.go)
- [pkg/sql/colexec/order/types.go](pkg/sql/colexec/order/types.go)
- [pkg/sql/colexec/product/product.go](pkg/sql/colexec/product/product.go)
- [pkg/sql/colexec/product/product_test.go](pkg/sql/colexec/product/product_test.go)
- [pkg/sql/colexec/projection/projection.go](pkg/sql/colexec/projection/projection.go)
- [pkg/sql/colexec/projection/projection_test.go](pkg/sql/colexec/projection/projection_test.go)
- [pkg/sql/colexec/projection/types.go](pkg/sql/colexec/projection/types.go)
- [pkg/sql/colexec/runtimefilter/contract.go](pkg/sql/colexec/runtimefilter/contract.go)
- [pkg/sql/colexec/runtimefilter/contract_test.go](pkg/sql/colexec/runtimefilter/contract_test.go)
- [pkg/sql/colexec/server.go](pkg/sql/colexec/server.go)
- [pkg/sql/colexec/shuffle/shuffle.go](pkg/sql/colexec/shuffle/shuffle.go)
- [pkg/sql/colexec/shuffle/shuffle_test.go](pkg/sql/colexec/shuffle/shuffle_test.go)
- [pkg/sql/colexec/shuffle/shufflepool.go](pkg/sql/colexec/shuffle/shufflepool.go)
- [pkg/sql/colexec/shuffle/shufflepool_test.go](pkg/sql/colexec/shuffle/shufflepool_test.go)
- [pkg/sql/colexec/shuffle/types.go](pkg/sql/colexec/shuffle/types.go)
- [pkg/sql/colexec/table_scan/table_scan.go](pkg/sql/colexec/table_scan/table_scan.go)
- [pkg/sql/colexec/table_scan/types.go](pkg/sql/colexec/table_scan/types.go)
- [pkg/sql/colexec/top/top.go](pkg/sql/colexec/top/top.go)
- [pkg/sql/colexec/top/top_test.go](pkg/sql/colexec/top/top_test.go)
- [pkg/sql/colexec/top/types.go](pkg/sql/colexec/top/types.go)
- [pkg/sql/colexec/top/types_test.go](pkg/sql/colexec/top/types_test.go)
- [pkg/sql/colexec/types.go](pkg/sql/colexec/types.go)
- [pkg/sql/compile/analyze_module.go](pkg/sql/compile/analyze_module.go)
- [pkg/sql/compile/analyze_module_test.go](pkg/sql/compile/analyze_module_test.go)
- [pkg/sql/compile/compile.go](pkg/sql/compile/compile.go)
- [pkg/sql/compile/compile2.go](pkg/sql/compile/compile2.go)
- [pkg/sql/compile/compile_test.go](pkg/sql/compile/compile_test.go)
- [pkg/sql/compile/in_mark_join_test.go](pkg/sql/compile/in_mark_join_test.go)
- [pkg/sql/compile/operator.go](pkg/sql/compile/operator.go)
- [pkg/sql/compile/remoterun.go](pkg/sql/compile/remoterun.go)
- [pkg/sql/compile/remoterunClient.go](pkg/sql/compile/remoterunClient.go)
- [pkg/sql/compile/remoterunServer.go](pkg/sql/compile/remoterunServer.go)
- [pkg/sql/compile/remoterunServer_test.go](pkg/sql/compile/remoterunServer_test.go)
- [pkg/sql/compile/remoterun_test.go](pkg/sql/compile/remoterun_test.go)
- [pkg/sql/compile/scope.go](pkg/sql/compile/scope.go)
- [pkg/sql/compile/scope_test.go](pkg/sql/compile/scope_test.go)
- [pkg/sql/compile/types.go](pkg/sql/compile/types.go)
- [pkg/sql/models/phy_plan.go](pkg/sql/models/phy_plan.go)
- [pkg/sql/models/phy_plan_test.go](pkg/sql/models/phy_plan_test.go)
- [pkg/sql/models/show_phyplan.go](pkg/sql/models/show_phyplan.go)
- [pkg/sql/models/show_phyplan_test.go](pkg/sql/models/show_phyplan_test.go)
- [pkg/sql/plan/deepcopy.go](pkg/sql/plan/deepcopy.go)
- [pkg/sql/plan/function/func_cast_width_test.go](pkg/sql/plan/function/func_cast_width_test.go)
- [pkg/sql/plan/function/func_mo_explain_phy_test.go](pkg/sql/plan/function/func_mo_explain_phy_test.go)
- [pkg/sql/plan/message.go](pkg/sql/plan/message.go)
- [pkg/sql/plan/recursive_test.go](pkg/sql/plan/recursive_test.go)
- [pkg/sql/plan/runtime_filter.go](pkg/sql/plan/runtime_filter.go)
- [pkg/sql/plan/runtime_filter_test.go](pkg/sql/plan/runtime_filter_test.go)
- [pkg/util/metric/config.go](pkg/util/metric/config.go)
- [pkg/util/metric/mometric/stats_log_writer.go](pkg/util/metric/mometric/stats_log_writer.go)
- [pkg/vm/message/joinMapDependency.go](pkg/vm/message/joinMapDependency.go)
- [pkg/vm/message/joinMapDependency_test.go](pkg/vm/message/joinMapDependency_test.go)
- [pkg/vm/message/joinMapMsg.go](pkg/vm/message/joinMapMsg.go)
- [pkg/vm/pipeline/pipeline.go](pkg/vm/pipeline/pipeline.go)
- [pkg/vm/pipeline/types.go](pkg/vm/pipeline/types.go)
- [pkg/vm/pipeline/types_test.go](pkg/vm/pipeline/types_test.go)
- [pkg/vm/process/operator_analyzer.go](pkg/vm/process/operator_analyzer.go)
- [pkg/vm/process/operator_analyzer_test.go](pkg/vm/process/operator_analyzer_test.go)
- [pkg/vm/process/pipeline_edge.go](pkg/vm/process/pipeline_edge.go)
- [pkg/vm/process/pipeline_edge_test.go](pkg/vm/process/pipeline_edge_test.go)
- [pkg/vm/process/process_codec.go](pkg/vm/process/process_codec.go)
- [pkg/vm/process/process_codec_test.go](pkg/vm/process/process_codec_test.go)
- [pkg/vm/process/process_spoolr.go](pkg/vm/process/process_spoolr.go)
- [pkg/vm/process/process_spoolr_test.go](pkg/vm/process/process_spoolr_test.go)
- [pkg/vm/types_test.go](pkg/vm/types_test.go)
- [pkg/vm/vm.go](pkg/vm/vm.go)
- [proto/pipeline.proto](proto/pipeline.proto)
- [proto/plan.proto](proto/plan.proto)
- [test/distributed/cases/optimizer/runtimefilter.result](test/distributed/cases/optimizer/runtimefilter.result)
- [test/distributed/cases/optimizer/runtimefilter.test](test/distributed/cases/optimizer/runtimefilter.test)
- [test/distributed/cases/optimizer/top.result](test/distributed/cases/optimizer/top.result)
- [test/distributed/cases/optimizer/top.test](test/distributed/cases/optimizer/top.test)
- [test/distributed/cases/recursive_cte/recursive_cte.result](test/distributed/cases/recursive_cte/recursive_cte.result)
- [test/distributed/cases/recursive_cte/recursive_cte.sql](test/distributed/cases/recursive_cte/recursive_cte.sql)
- [test/distributed/cases/recursive_cte/recursive_cte_string_width.result](test/distributed/cases/recursive_cte/recursive_cte_string_width.result)
- [test/distributed/cases/recursive_cte/recursive_cte_string_width.sql](test/distributed/cases/recursive_cte/recursive_cte_string_width.sql)
- [test/distributed/cases/subquery/mysql_compat_null_subquery.result](test/distributed/cases/subquery/mysql_compat_null_subquery.result)
- [test/distributed/cases/subquery/mysql_compat_null_subquery.sql](test/distributed/cases/subquery/mysql_compat_null_subquery.sql)
- [test/distributed/cases/subquery/right_single_runtime_filter.result](test/distributed/cases/subquery/right_single_runtime_filter.result)
- [test/distributed/cases/subquery/right_single_runtime_filter.sql](test/distributed/cases/subquery/right_single_runtime_filter.sql)

</details>



This document describes how MatrixOne compiles logical query plans into executable pipelines and executes them. The compilation process transforms a `plan.Plan` into one or more `Scope` objects, each containing a tree of VM operators. The execution process runs these scopes locally, remotely, or in parallel.

For information about query planning and optimization before compilation, see [Query Planning and Optimization](#3.2). For details about expression evaluation during execution, see [Expression Binding and Evaluation](#3.4).

## Compilation Overview

The compilation process converts a logical query plan into executable units called **Scopes**. Each Scope represents a pipeline of operators that processes data. The main entry point is the `Compile` structure, which orchestrates the entire compilation and execution lifecycle.

### Compile Structure

```mermaid
graph TD
    Compile["Compile<br/>(pkg/sql/compile/compile.go)"]
    Compile --> scopes["scopes: []*Scope<br/>Executable pipelines"]
    Compile --> pn["pn: *plan.Plan<br/>Logical query plan"]
    Compile --> e["e: engine.Engine<br/>Storage engine"]
    Compile --> proc["proc: *process.Process<br/>Execution context"]
    Compile --> cnList["cnList: engine.Nodes<br/>Available CN nodes"]
    Compile --> anal["anal: *AnalyzeModule<br/>Execution statistics"]
```

**Sources:** [pkg/sql/compile/compile.go:124-154](), [pkg/sql/compile/types.go:248-307]()

### Compilation Entry Points

The `Compile` object is initialized via `NewCompile` [pkg/sql/compile/compile.go:124-154]() and the core compilation logic is triggered by `Compile.Compile` [pkg/sql/compile/compile.go:324-418]().

```mermaid
sequenceDiagram
    participant Frontend
    participant NewCompile
    participant Compile_Compile
    participant compileScope
    participant compileQuery

    Frontend->>NewCompile: NewCompile(addr, db, sql, ...)
    NewCompile-->>Frontend: *Compile
    Frontend->>Compile_Compile: Compile(ctx, plan, fillFunc)
    
    Compile_Compile->>compileScope: compileScope(ctx, plan)
    
    alt DDL Statement
        compileScope->>compileScope: Create DDL magic scope
    else Query Statement
        compileScope->>compileQuery: compileQuery(ctx, query)
        compileQuery->>compileQuery: Determine AP/TP
        compileQuery->>compileQuery: Build Scope tree
    end
    
    compileScope-->>Compile_Compile: Return []*Scope
    Compile_Compile-->>Frontend: Ready for Run()
```

**Sources:** [pkg/sql/compile/compile.go:124-154](), [pkg/sql/compile/compile.go:324-418](), [pkg/sql/compile/compile.go:603-733](), [pkg/sql/compile/compile.go:831-894]()

## Scope Structure and Types

A **Scope** is the fundamental execution unit. It contains an operator tree (`RootOp`) and execution context (`Proc`).

### Scope Components

```mermaid
graph TB
    Scope["Scope<br/>(pkg/sql/compile/types.go)"]
    
    Scope --> Magic["Magic: magicType<br/>Normal/Merge/Remote/DDL"]
    Scope --> RootOp["RootOp: vm.Operator<br/>Operator tree root"]
    Scope --> DataSource["DataSource: *Source<br/>Table scan information"]
    Scope --> PreScopes["PreScopes: []*Scope<br/>Child scopes"]
    Scope --> NodeInfo["NodeInfo: engine.Node<br/>Remote node info"]
    Scope --> Proc["Proc: *process.Process<br/>Execution context"]
    
    DataSource --> R["R: engine.Reader<br/>Storage reader"]
    DataSource --> Rel["Rel: engine.Relation<br/>Table reference"]
    DataSource --> FilterExpr["FilterExpr: *plan.Expr"]
```

**Sources:** [pkg/sql/compile/types.go:166-226](), [pkg/sql/compile/types.go:128-156]()

### Scope Magic Types

The `Magic` field [pkg/sql/compile/types.go:51-80]() determines the execution strategy:

| Magic Type | Purpose | Execution Method |
|------------|---------|------------------|
| `Normal` | Standard data processing | `Run()` - single CN execution |
| `Merge` | Combine results from PreScopes | `MergeRun()` - coordinate children |
| `Remote` | Execute on remote CN | `RemoteRun()` - dispatched via RPC |
| `CreateTable` | DDL: create table | Handled in `compileScope` |
| `MergeInsert` | DML: Finalize insert | Special DML pipeline |

**Sources:** [pkg/sql/compile/types.go:54-80](), [pkg/sql/compile/scope.go:144-214](), [pkg/sql/compile/scope.go:268-385]()

## Operator Tree Construction

Compilation transforms `plan.Node` into `vm.Operator` instances.

### Plan Node to Operators

```mermaid
graph TD
    PlanNode["plan.Node"]
    PlanNode --> compilePlanScope["compilePlanScope()"]
    
    compilePlanScope --> NodeType{Node Type}
    
    NodeType -->|TABLE_SCAN| compileTableScan["compileTableScan()<br/>TableScan Op"]
    NodeType -->|AGG| compileGroup["compileGroup()<br/>Group Op"]
    NodeType -->|JOIN| compileJoin["compileJoin()<br/>HashJoin/LoopJoin Op"]
    NodeType -->|PROJECT| compileProjection["compileProjection()<br/>Projection Op"]
    
    compileTableScan --> TableScanOp["table_scan.TableScan"]
    compileGroup --> GroupOp["group.Group"]
    compileJoin --> HashJoinOp["hashjoin.HashJoin"]
    compileProjection --> ProjOp["projection.Projection"]
```

**Sources:** [pkg/sql/compile/compile.go:970-1340](), [pkg/sql/compile/operator.go:651-732]()

### Operator Duplication for Parallelism

MatrixOne scales execution by duplicating operators using `dupOperatorRecursively` [pkg/sql/compile/operator.go:145-154](). This ensures that each parallel pipeline has its own instance of stateful operators while sharing common context like `shufflePools` [pkg/sql/compile/operator.go:131-135]().

**Sources:** [pkg/sql/compile/operator.go:145-154](), [pkg/sql/compile/operator.go:156-158]()

## Execution Models

### Single CN vs Distributed

MatrixOne classifies queries into TP (Transaction Processing) and AP (Analytical Processing) [pkg/sql/compile/compile.go:839-852](). AP queries trigger distributed execution across the `cnList`.

### Scope Execution Lifecycle

1.  **Run()**: The basic execution entry for a single scope [pkg/sql/compile/scope.go:144-214](). It initializes readers via `buildReaders` [pkg/sql/compile/scope.go:573-653]() and starts the VM pipeline.
2.  **MergeRun()**: Used for scopes that aggregate results from multiple `PreScopes` [pkg/sql/compile/scope.go:268-385](). It launches child scopes in parallel goroutines.
3.  **RemoteRun()**: Encodes the scope into a `pipeline.Pipeline` protobuf and dispatches it to a remote CN node via the `morpc` framework [pkg/sql/compile/scope.go:394-443]().

**Sources:** [pkg/sql/compile/scope.go:144-214](), [pkg/sql/compile/scope.go:268-385](), [pkg/sql/compile/scope.go:394-443]()

## Pipeline Execution Model (VM)

The VM execution model uses a pull-based (iterator-like) approach where each operator implements the `vm.Operator` interface [pkg/vm/vm.go]().

### The Call Loop

The `pipeline.Run` function [pkg/vm/pipeline/pipeline.go]() repeatedly calls the `RootOp.Call(proc)` method.

```mermaid
sequenceDiagram
    participant Pipeline
    participant HashJoin
    participant HashBuild
    participant TableScan

    Pipeline->>HashJoin: Call(proc)
    HashJoin->>HashBuild: Call(proc) (Build Phase)
    HashBuild->>TableScan: Call(proc)
    TableScan-->>HashBuild: Batch
    HashBuild-->>HashJoin: Hash Map Ready
    HashJoin->>TableScan: Call(proc) (Probe Phase)
    TableScan-->>HashJoin: Batch
    HashJoin-->>Pipeline: Result Batch
```

**Sources:** [pkg/vm/pipeline/pipeline.go](), [pkg/sql/colexec/hashbuild/build.go:114-151](), [pkg/sql/colexec/hashjoin/join.go]()

### Memory and Resource Management

Execution is governed by the `process.Process` object [pkg/vm/process/process.go](), which manages:
- **mpool.MPool**: Columnar data memory allocation.
- **MessageBoard**: Inter-operator communication (e.g., for Join Maps) [pkg/vm/message/joinMapMsg.go]().
- **OperatorAnalyzer**: Per-operator performance tracking [pkg/vm/process/operator_analyzer.go]().

**Sources:** [pkg/sql/compile/compile.go:133-154](), [pkg/sql/colexec/hashbuild/build.go:157-214]()

## Distributed Data Flow

Distributed execution relies on `connector` and `dispatch` operators to move data between CN nodes.

-   **Connector**: Acts as a receiver, pulling batches from a channel populated by remote or local providers [pkg/sql/colexec/connector/connector.go]().
-   **Dispatch**: Acts as a sender, routing batches to specific `Connectors` based on shuffle strategies (Hash, Range, or Broadcast) [pkg/sql/colexec/dispatch/dispatch.go]().

**Sources:** [pkg/sql/colexec/connector/connector.go](), [pkg/sql/colexec/dispatch/dispatch.go](), [pkg/sql/colexec/shuffle/shuffle.go]()

## Summary

1.  **Compile**: `plan.Plan` → `[]*Scope` (with `vm.Operator` trees).
2.  **Initialize**: `buildReaders` connects scopes to the `engine.Engine`.
3.  **Execute**: `Scope.Run/MergeRun` triggers the VM `Call` loop.
4.  **Distribute**: `RemoteRun` dispatches scopes to other CNs, using `dispatch/connector` for inter-node data flow.

**Sources:** [pkg/sql/compile/compile.go:1-154](), [pkg/sql/compile/scope.go:1-500](), [pkg/vm/pipeline/pipeline.go]()

---

# Page: Expression Binding and Evaluation

# Expression Binding and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/container/bytejson/README.md](pkg/container/bytejson/README.md)
- [pkg/container/bytejson/bytejosn_modifier_test.go](pkg/container/bytejson/bytejosn_modifier_test.go)
- [pkg/container/bytejson/bytejson.go](pkg/container/bytejson/bytejson.go)
- [pkg/container/bytejson/bytejson_modifier.go](pkg/container/bytejson/bytejson_modifier.go)
- [pkg/container/bytejson/bytejson_test.go](pkg/container/bytejson/bytejson_test.go)
- [pkg/container/bytejson/path.go](pkg/container/bytejson/path.go)
- [pkg/container/bytejson/path_test.go](pkg/container/bytejson/path_test.go)
- [pkg/container/bytejson/types.go](pkg/container/bytejson/types.go)
- [pkg/container/bytejson/utils.go](pkg/container/bytejson/utils.go)
- [pkg/container/types/json_test.go](pkg/container/types/json_test.go)
- [pkg/frontend/compiler_context.go](pkg/frontend/compiler_context.go)
- [pkg/frontend/computation_wrapper.go](pkg/frontend/computation_wrapper.go)
- [pkg/frontend/computation_wrapper_test.go](pkg/frontend/computation_wrapper_test.go)
- [pkg/frontend/plsql_interpreter_test.go](pkg/frontend/plsql_interpreter_test.go)
- [pkg/frontend/prepared_explain_test.go](pkg/frontend/prepared_explain_test.go)
- [pkg/sql/colexec/evalExpression.go](pkg/sql/colexec/evalExpression.go)
- [pkg/sql/colexec/evalExpressionReset.go](pkg/sql/colexec/evalExpressionReset.go)
- [pkg/sql/colexec/evalExpression_test.go](pkg/sql/colexec/evalExpression_test.go)
- [pkg/sql/colexec/timewin/partition_test.go](pkg/sql/colexec/timewin/partition_test.go)
- [pkg/sql/colexec/timewin/timewin.go](pkg/sql/colexec/timewin/timewin.go)
- [pkg/sql/colexec/timewin/timewin_test.go](pkg/sql/colexec/timewin/timewin_test.go)
- [pkg/sql/colexec/timewin/types.go](pkg/sql/colexec/timewin/types.go)
- [pkg/sql/compile/sql_executor.go](pkg/sql/compile/sql_executor.go)
- [pkg/sql/compile/sql_executor_context.go](pkg/sql/compile/sql_executor_context.go)
- [pkg/sql/plan/build_util_test.go](pkg/sql/plan/build_util_test.go)
- [pkg/sql/plan/explicit_cast_test.go](pkg/sql/plan/explicit_cast_test.go)
- [pkg/sql/plan/function/func_binary.go](pkg/sql/plan/function/func_binary.go)
- [pkg/sql/plan/function/func_binary_test.go](pkg/sql/plan/function/func_binary_test.go)
- [pkg/sql/plan/function/func_builtin.go](pkg/sql/plan/function/func_builtin.go)
- [pkg/sql/plan/function/func_builtin_json.go](pkg/sql/plan/function/func_builtin_json.go)
- [pkg/sql/plan/function/func_builtin_test.go](pkg/sql/plan/function/func_builtin_test.go)
- [pkg/sql/plan/function/func_cast.go](pkg/sql/plan/function/func_cast.go)
- [pkg/sql/plan/function/func_cast_temporal_numeric_test.go](pkg/sql/plan/function/func_cast_temporal_numeric_test.go)
- [pkg/sql/plan/function/func_cast_test.go](pkg/sql/plan/function/func_cast_test.go)
- [pkg/sql/plan/function/func_compare.go](pkg/sql/plan/function/func_compare.go)
- [pkg/sql/plan/function/func_compare_test.go](pkg/sql/plan/function/func_compare_test.go)
- [pkg/sql/plan/function/func_explicit_cast_test.go](pkg/sql/plan/function/func_explicit_cast_test.go)
- [pkg/sql/plan/function/func_json_valid_test.go](pkg/sql/plan/function/func_json_valid_test.go)
- [pkg/sql/plan/function/func_unary.go](pkg/sql/plan/function/func_unary.go)
- [pkg/sql/plan/function/func_unary_test.go](pkg/sql/plan/function/func_unary_test.go)
- [pkg/sql/plan/function/function.go](pkg/sql/plan/function/function.go)
- [pkg/sql/plan/function/function_id.go](pkg/sql/plan/function/function_id.go)
- [pkg/sql/plan/function/function_id_test.go](pkg/sql/plan/function/function_id_test.go)
- [pkg/sql/plan/function/function_test.go](pkg/sql/plan/function/function_test.go)
- [pkg/sql/plan/function/list_builtIn.go](pkg/sql/plan/function/list_builtIn.go)
- [pkg/sql/plan/function/list_operator.go](pkg/sql/plan/function/list_operator.go)
- [pkg/sql/plan/function/type_check.go](pkg/sql/plan/function/type_check.go)
- [pkg/sql/plan/having_binder.go](pkg/sql/plan/having_binder.go)
- [pkg/sql/plan/issue_27108_test.go](pkg/sql/plan/issue_27108_test.go)
- [pkg/sql/plan/rule/constant_fold.go](pkg/sql/plan/rule/constant_fold.go)
- [pkg/sql/plan/utils_test.go](pkg/sql/plan/utils_test.go)
- [pkg/sql/plan/visit_plan_rule.go](pkg/sql/plan/visit_plan_rule.go)
- [pkg/sql/plan/visit_plan_rule_test.go](pkg/sql/plan/visit_plan_rule_test.go)
- [pkg/tests/issues/issue_25753_test.go](pkg/tests/issues/issue_25753_test.go)
- [pkg/tests/issues/issue_26095_test.go](pkg/tests/issues/issue_26095_test.go)
- [pkg/tests/issues/issue_26873_test.go](pkg/tests/issues/issue_26873_test.go)
- [pkg/tests/issues/issue_26874_test.go](pkg/tests/issues/issue_26874_test.go)
- [pkg/tests/issues/issue_27187_test.go](pkg/tests/issues/issue_27187_test.go)
- [pkg/tests/issues/issue_27392_test.go](pkg/tests/issues/issue_27392_test.go)
- [pkg/util/executor/options.go](pkg/util/executor/options.go)
- [pkg/util/executor/types.go](pkg/util/executor/types.go)
- [test/distributed/cases/dml/select/union_and_union_all.result](test/distributed/cases/dml/select/union_and_union_all.result)
- [test/distributed/cases/dml/select/union_and_union_all.sql](test/distributed/cases/dml/select/union_and_union_all.sql)
- [test/distributed/cases/dtype/mysql_compat_temporal_numeric_cast.result](test/distributed/cases/dtype/mysql_compat_temporal_numeric_cast.result)
- [test/distributed/cases/dtype/mysql_compat_temporal_numeric_cast.test](test/distributed/cases/dtype/mysql_compat_temporal_numeric_cast.test)
- [test/distributed/cases/dtype/text_1.result](test/distributed/cases/dtype/text_1.result)
- [test/distributed/cases/dtype/year_strict_sqlmode.result](test/distributed/cases/dtype/year_strict_sqlmode.result)
- [test/distributed/cases/dtype/year_strict_sqlmode.sql](test/distributed/cases/dtype/year_strict_sqlmode.sql)
- [test/distributed/cases/function/func_cast.result](test/distributed/cases/function/func_cast.result)
- [test/distributed/cases/function/func_cast.test](test/distributed/cases/function/func_cast.test)
- [test/distributed/cases/function/func_json_array_append.result](test/distributed/cases/function/func_json_array_append.result)
- [test/distributed/cases/function/func_json_extract.result](test/distributed/cases/function/func_json_extract.result)
- [test/distributed/cases/function/func_json_extract.test](test/distributed/cases/function/func_json_extract.test)
- [test/distributed/cases/function/func_json_value.result](test/distributed/cases/function/func_json_value.result)
- [test/distributed/cases/function/func_json_value.test](test/distributed/cases/function/func_json_value.test)
- [test/distributed/cases/function/func_math_abs.result](test/distributed/cases/function/func_math_abs.result)
- [test/distributed/cases/prepare/prepare_string_null_reset.result](test/distributed/cases/prepare/prepare_string_null_reset.result)
- [test/distributed/cases/prepare/prepare_string_null_reset.sql](test/distributed/cases/prepare/prepare_string_null_reset.sql)
- [test/distributed/cases/time_window/time_window_timestamp_dst.result](test/distributed/cases/time_window/time_window_timestamp_dst.result)
- [test/distributed/cases/time_window/time_window_timestamp_dst.sql](test/distributed/cases/time_window/time_window_timestamp_dst.sql)
- [test/distributed/cases/window/time_window.result](test/distributed/cases/window/time_window.result)
- [test/distributed/cases/window/time_window.sql](test/distributed/cases/window/time_window.sql)
- [test/distributed/cases/window/time_window_gapfill.result](test/distributed/cases/window/time_window_gapfill.result)
- [test/distributed/cases/window/time_window_gapfill.test](test/distributed/cases/window/time_window_gapfill.test)

</details>



Expression binding and evaluation is a critical subsystem in MatrixOne that transforms SQL expressions from the parser's abstract syntax tree (AST) representation into an executable form and then evaluates them against data. This page describes how expressions are bound, how functions are resolved, and how expressions are evaluated during query execution.

## Overview

Expression processing transforms SQL expressions from parser AST (`tree.Expr`) into executable plan expressions (`plan.Expr`), then evaluates them during query execution. The system consists of two phases:

1.  **Expression Binding**: The `baseBinder` transforms `tree.Expr` AST nodes into `plan.Expr` structures with resolved types and column references.
2.  **Expression Evaluation**: `ExpressionExecutor` implementations evaluate `plan.Expr` against `batch.Batch` data during execution.

### Expression Binding to Evaluation Pipeline

```mermaid
flowchart TD
    treeExpr["tree.Expr<br/>(AST from parser)"] --> baseBindExpr["baseBinder.baseBindExpr()"]
    
    baseBindExpr --> planExpr["plan.Expr<br/>(bound expression)"]
    
    planExpr --> NewExpressionExecutor["colexec.NewExpressionExecutor()"]
    
    NewExpressionExecutor --> ExpressionExecutor["ExpressionExecutor<br/>(interface)"]
    
    subgraph "Executor Implementations"
        ColumnExpressionExecutor["ColumnExpressionExecutor"]
        FunctionExpressionExecutor["FunctionExpressionExecutor"]
        FixedVectorExpressionExecutor["FixedVectorExpressionExecutor"]
    end
    
    ExpressionExecutor --> ColumnExpressionExecutor
    ExpressionExecutor --> FunctionExpressionExecutor
    ExpressionExecutor --> FixedVectorExpressionExecutor
    
    BatchData["batch.Batch"] --> Eval["executor.Eval()"]
    ColumnExpressionExecutor --> Eval
    FunctionExpressionExecutor --> Eval
    FixedVectorExpressionExecutor --> Eval
    
    Eval --> ResultVector["vector.Vector<br/>(result)"]
```

Sources: [pkg/sql/colexec/evalExpression.go:72-93](), [pkg/sql/colexec/evalExpression.go:179-215]()

## Expression Binding Process

Expression binding converts AST expressions into internal plan representation. It resolves column references, determines expression types, and handles function resolution.

### Binding Flow

The `baseBinder.baseBindExpr()` function dispatches to specialized binding methods based on the AST node type. The `baseBinder` provides specialized methods for each AST expression type:

| tree.Expr Type | Handler Function | Output plan.Expr | Purpose |
| :--- | :--- | :--- | :--- |
| `*tree.NumVal` | `bindNumVal()` | `plan.Expr_Lit` | Numeric/string literals |
| `*tree.UnresolvedName` | `baseBindColRef()` | `plan.Expr_Col` or `plan.Expr_Corr` | Column references (normal or correlated) |
| `*tree.FuncExpr` | `bindFuncExpr()` | `plan.Expr_F` | Function calls with resolved overload ID |
| `*tree.BinaryExpr` | `bindBinaryExpr()` | `plan.Expr_F` | Binary operators (+, -, *, /, etc.) |
| `*tree.ComparisonExpr` | `bindComparisonExpr()` | `plan.Expr_F` | Comparison operators (=, <, >, etc.) |
| `*tree.CaseExpr` | `bindCaseExpr()` | `plan.Expr_F` | CASE WHEN expressions |
| `*tree.Subquery` | `baseBindSubquery()` | `plan.Expr_Sub` | Scalar/EXISTS/IN subqueries |
| `*tree.Tuple` | inline binding | `plan.Expr_List` | Row value constructors |
| `*tree.CastExpr` | inline + `appendCastBeforeExpr()` | `plan.Expr_F` (CAST) | Type conversions |

### Column Reference Resolution

The `baseBindColRef()` method resolves column names using the `BindContext` structure. It maintains maps for unqualified column names (`bindingByCol`) and table names (`bindingByTable`). Each `Binding` contains the relation position (`tag`), column positions (`colIdByName`), and types.

## Function Resolution System

Functions are resolved through the `function` package using a two-level ID system: `functionId` identifies the function, and `overloadId` identifies which overload to use for specific argument types.

### Function Registration and Resolution

MatrixOne maintains a registry of all supported functions in the `allSupportedFunctions` array, which is initialized with operators, built-in strings, math, date/time, and aggregate functions.

```mermaid
flowchart TB
    functionName["Function Name<br/>(e.g., 'sum', 'concat')"] --> getFunctionIdByName["getFunctionIdByName()<br/>returns fid (int32)"]
    
    getFunctionIdByName --> lookupFuncNew["allSupportedFunctions[fid]<br/>FuncNew struct"]
    
    argTypes["[]types.Type<br/>(argument types)"] --> GetFunctionByName["function.GetFunctionByName()"]
    
    lookupFuncNew --> GetFunctionByName
    
    GetFunctionByName --> checkFn["FuncNew.checkFn()<br/>(overload matcher)"]
    
    checkFn --> checkResult{"checkResult.status"}
    
    checkResult --> |"succeedMatched"| directMatch["Use overload idx"]
    checkResult --> |"succeedWithCast"| withCast["Use overload idx<br/>+ implicit casts"]
    
    directMatch --> encodeOverloadID["encodeOverloadID()<br/>(fid << 32) | overloadId"]
    withCast --> encodeOverloadID
    
    encodeOverloadID --> getRetType["overload.retType(argTypes)<br/>returns types.Type"]
```

Sources: [pkg/sql/plan/function/function.go:28-60](), [pkg/sql/plan/function/function.go:152-192](), [pkg/sql/plan/function/function_id.go:23-255]()

### Built-in Function Implementation

Built-in functions are implemented as `executeLogicOfOverload` functions. For example, `builtInDateDiff` handles the logic for calculating the difference between two dates.

```go
func builtInDateDiff(parameters []*vector.Vector, result vector.FunctionResultWrapper, _ *process.Process, length int, selectList *FunctionSelectList) error {
	p1 := vector.GenerateFunctionFixedTypeParameter[types.Date](parameters[0])
	p2 := vector.GenerateFunctionFixedTypeParameter[types.Date](parameters[1])
	rs := vector.MustFunctionResult[int64](result)
	for i := uint64(0); i < uint64(length); i++ {
		v1, null1 := p1.GetValue(i)
		v2, null2 := p2.GetValue(i)
		if null1 || null2 || v1 == types.ZeroDate || v2 == types.ZeroDate {
			if err := rs.Append(0, true); err != nil {
				return err
			}
		} else {
			if err := rs.Append(int64(v1-v2), false); err != nil {
				return err
			}
		}
	}
	return nil
}
```

Sources: [pkg/sql/plan/function/func_builtin.go:56-74]()

## Type Casting

Type casting is handled via the `CAST` function (ID 21). MatrixOne supports both implicit and explicit casts. The system includes specialized logic for converting between numeric, string, decimal, and temporal types.

*   **Numeric to Decimal**: `numericToDecimalExplicit` handles conversion from integers/floats to `Decimal64/128/256` [pkg/sql/plan/function/func_cast.go:151-180]().
*   **String to Numeric**: Explicit conversions from strings to `uint64` or `int64` handle rounding and range clamping [pkg/sql/plan/function/func_cast.go:74-104]().
*   **Collation Awareness**: Casting between string types derives width and collation from source branches in conditional expressions like `CASE` or `COALESCE` [pkg/sql/plan/function/list_builtIn.go:73-122]().

Sources: [pkg/sql/plan/function/func_cast.go:46-180](), [pkg/sql/plan/function/list_builtIn.go:178-183]()

## Constant Folding

Constant folding is a planning-time optimization that evaluates expressions containing only constants.

*   **Rule Application**: The `ConstantFold` rule iterates through query nodes (Project, Filter, Join On, etc.) and attempts to fold expressions [pkg/sql/plan/rule/constant_fold.go:50-124]().
*   **Folding Logic**: If an expression is a function (`plan.Expr_F`) and its overload is not volatile (i.e., `CannotFold()` is false), it is evaluated using `colexec.GetReadonlyResultFromExpression` [pkg/sql/plan/rule/constant_fold.go:190-233]().
*   **Result Persistence**: Folded results are stored as `plan.Expr_Lit` (for scalars) or `plan.Expr_Vec` (for constant vectors/lists) [pkg/sql/plan/rule/constant_fold.go:235-250]().

Sources: [pkg/sql/plan/rule/constant_fold.go:28-39](), [pkg/sql/plan/rule/constant_fold.go:126-253]()

## Runtime Expression Evaluation

Expressions are evaluated at runtime using the `ExpressionExecutor` interface.

### Expression Executor Hierarchy

```mermaid
classDiagram
    class ExpressionExecutor {
        <<interface>>
        +Eval(proc, batches, selectList) vector.Vector
        +EvalWithoutResultReusing(proc, batches, selectList) vector.Vector
        +ResetForNextQuery()
        +Free()
        +IsColumnExpr() bool
        +TypeName() string
    }
    
    class memoExpressionExecutor {
        -state *memoExpressionState
        +Eval() : *vector.Vector
    }
    
    class memoRootExpressionExecutor {
        -executor ExpressionExecutor
        -states []*memoExpressionState
        +Eval() : *vector.Vector
    }
    
    ExpressionExecutor <|-- memoExpressionExecutor
    ExpressionExecutor <|-- memoRootExpressionExecutor
```

Sources: [pkg/sql/colexec/evalExpression.go:72-93](), [pkg/sql/colexec/evalExpression.go:101-172]()

### Evaluation Process

1.  **Creation**: `NewExpressionExecutor` builds the appropriate executor tree from a `plan.Expr`.
2.  **Execution**: The `Eval` method takes a `process.Process` and a slice of `batch.Batch`.
3.  **Vectorized Evaluation**: The `FunctionExpressionExecutor` calls the underlying `evalFn` (the `executeLogicOfOverload` implementation) to process data in a columnar format.
4.  **Memoization**: `memoExpressionExecutor` caches results for sub-expressions that are reused within the same evaluation context to avoid redundant computation [pkg/sql/colexec/evalExpression.go:105-116]().

Sources: [pkg/sql/colexec/evalExpression.go:179-215](), [pkg/sql/colexec/evalExpression.go:105-136]()

---

# Page: DML Statement Processing

# DML Statement Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/frontend/export.go](pkg/frontend/export.go)
- [pkg/frontend/export_test.go](pkg/frontend/export_test.go)
- [pkg/frontend/output.go](pkg/frontend/output.go)
- [pkg/frontend/output_test.go](pkg/frontend/output_test.go)
- [pkg/incrservice/allocator.go](pkg/incrservice/allocator.go)
- [pkg/incrservice/allocator_test.go](pkg/incrservice/allocator_test.go)
- [pkg/incrservice/cfg.go](pkg/incrservice/cfg.go)
- [pkg/incrservice/column_cache.go](pkg/incrservice/column_cache.go)
- [pkg/incrservice/column_cache_test.go](pkg/incrservice/column_cache_test.go)
- [pkg/incrservice/service.go](pkg/incrservice/service.go)
- [pkg/incrservice/service_test.go](pkg/incrservice/service_test.go)
- [pkg/incrservice/store_mem.go](pkg/incrservice/store_mem.go)
- [pkg/incrservice/store_sql.go](pkg/incrservice/store_sql.go)
- [pkg/incrservice/store_sql_test.go](pkg/incrservice/store_sql_test.go)
- [pkg/incrservice/table_cache.go](pkg/incrservice/table_cache.go)
- [pkg/incrservice/types.go](pkg/incrservice/types.go)
- [pkg/sql/colexec/constraint_util.go](pkg/sql/colexec/constraint_util.go)
- [pkg/sql/colexec/deletion/deletion.go](pkg/sql/colexec/deletion/deletion.go)
- [pkg/sql/colexec/deletion/deletion_test.go](pkg/sql/colexec/deletion/deletion_test.go)
- [pkg/sql/colexec/deletion/types.go](pkg/sql/colexec/deletion/types.go)
- [pkg/sql/colexec/external/external.go](pkg/sql/colexec/external/external.go)
- [pkg/sql/colexec/external/external_test.go](pkg/sql/colexec/external/external_test.go)
- [pkg/sql/colexec/external/types.go](pkg/sql/colexec/external/types.go)
- [pkg/sql/colexec/insert/insert.go](pkg/sql/colexec/insert/insert.go)
- [pkg/sql/colexec/insert/insert_test.go](pkg/sql/colexec/insert/insert_test.go)
- [pkg/sql/colexec/insert/types.go](pkg/sql/colexec/insert/types.go)
- [pkg/sql/colexec/lockop/fetch.go](pkg/sql/colexec/lockop/fetch.go)
- [pkg/sql/colexec/lockop/fetch_test.go](pkg/sql/colexec/lockop/fetch_test.go)
- [pkg/sql/colexec/lockop/lock_op.go](pkg/sql/colexec/lockop/lock_op.go)
- [pkg/sql/colexec/lockop/lock_op_no_txn.go](pkg/sql/colexec/lockop/lock_op_no_txn.go)
- [pkg/sql/colexec/lockop/lock_op_no_txn_test.go](pkg/sql/colexec/lockop/lock_op_no_txn_test.go)
- [pkg/sql/colexec/lockop/lock_op_test.go](pkg/sql/colexec/lockop/lock_op_test.go)
- [pkg/sql/colexec/lockop/types.go](pkg/sql/colexec/lockop/types.go)
- [pkg/sql/colexec/mergeblock/mergeblock.go](pkg/sql/colexec/mergeblock/mergeblock.go)
- [pkg/sql/colexec/mergeblock/mergeblock_test.go](pkg/sql/colexec/mergeblock/mergeblock_test.go)
- [pkg/sql/colexec/mergeblock/types.go](pkg/sql/colexec/mergeblock/types.go)
- [pkg/sql/colexec/mergedelete/mergedelete.go](pkg/sql/colexec/mergedelete/mergedelete.go)
- [pkg/sql/colexec/mergedelete/mergedelete_test.go](pkg/sql/colexec/mergedelete/mergedelete_test.go)
- [pkg/sql/colexec/mergedelete/types.go](pkg/sql/colexec/mergedelete/types.go)
- [pkg/sql/colexec/preinsert/preinsert.go](pkg/sql/colexec/preinsert/preinsert.go)
- [pkg/sql/colexec/preinsert/preinsert_test.go](pkg/sql/colexec/preinsert/preinsert_test.go)
- [pkg/sql/colexec/preinsert/types.go](pkg/sql/colexec/preinsert/types.go)
- [pkg/sql/colexec/s3util.go](pkg/sql/colexec/s3util.go)
- [pkg/sql/colexec/s3util_test.go](pkg/sql/colexec/s3util_test.go)
- [pkg/sql/colexec/table_scan/table_scan_test.go](pkg/sql/colexec/table_scan/table_scan_test.go)
- [pkg/sql/parsers/tree/update.go](pkg/sql/parsers/tree/update.go)
- [pkg/sql/plan/bind_delete.go](pkg/sql/plan/bind_delete.go)
- [pkg/sql/plan/bind_insert.go](pkg/sql/plan/bind_insert.go)
- [pkg/sql/plan/bind_replace.go](pkg/sql/plan/bind_replace.go)
- [pkg/sql/plan/bind_update.go](pkg/sql/plan/bind_update.go)
- [pkg/sql/plan/bind_update_fk.go](pkg/sql/plan/bind_update_fk.go)
- [pkg/sql/plan/bind_update_test.go](pkg/sql/plan/bind_update_test.go)
- [pkg/sql/plan/build_constraint_util.go](pkg/sql/plan/build_constraint_util.go)
- [pkg/sql/plan/build_delete.go](pkg/sql/plan/build_delete.go)
- [pkg/sql/plan/build_dml_util.go](pkg/sql/plan/build_dml_util.go)
- [pkg/sql/plan/build_insert.go](pkg/sql/plan/build_insert.go)
- [pkg/sql/plan/build_load.go](pkg/sql/plan/build_load.go)
- [pkg/sql/plan/build_util.go](pkg/sql/plan/build_util.go)
- [pkg/sql/plan/dml_context.go](pkg/sql/plan/dml_context.go)
- [pkg/sql/plan/index_table_dml_test.go](pkg/sql/plan/index_table_dml_test.go)
- [pkg/sql/plan/make.go](pkg/sql/plan/make.go)
- [pkg/sql/plan/mock_catalog_test.go](pkg/sql/plan/mock_catalog_test.go)
- [pkg/sql/plan/numeric_assignment_context_test.go](pkg/sql/plan/numeric_assignment_context_test.go)
- [pkg/sql/plan/update_planner_route.go](pkg/sql/plan/update_planner_route.go)
- [pkg/sql/plan/update_planner_route_test.go](pkg/sql/plan/update_planner_route_test.go)
- [pkg/tests/issues/update_assignment_order_test.go](pkg/tests/issues/update_assignment_order_test.go)
- [pkg/util/metric/v2/sql.go](pkg/util/metric/v2/sql.go)
- [pkg/util/metric/v2/sql_test.go](pkg/util/metric/v2/sql_test.go)
- [test/distributed/cases/dml/delete/delete.result](test/distributed/cases/dml/delete/delete.result)
- [test/distributed/cases/dml/delete/delete.test](test/distributed/cases/dml/delete/delete.test)
- [test/distributed/cases/dml/insert/insert_auto_pk.result](test/distributed/cases/dml/insert/insert_auto_pk.result)
- [test/distributed/cases/dml/insert/insert_auto_pk.sql](test/distributed/cases/dml/insert/insert_auto_pk.sql)
- [test/distributed/cases/dml/replace/replace.result](test/distributed/cases/dml/replace/replace.result)
- [test/distributed/cases/dml/replace/replace.test](test/distributed/cases/dml/replace/replace.test)
- [test/distributed/cases/dml/update/update.result](test/distributed/cases/dml/update/update.result)
- [test/distributed/cases/dml/update/update.test](test/distributed/cases/dml/update/update.test)
- [test/distributed/cases/dml/update/update_ignore.result](test/distributed/cases/dml/update/update_ignore.result)
- [test/distributed/cases/foreign_key/update_modern_fk.result](test/distributed/cases/foreign_key/update_modern_fk.result)
- [test/distributed/cases/foreign_key/update_modern_fk.sql](test/distributed/cases/foreign_key/update_modern_fk.sql)
- [test/distributed/cases/load_data/load_data.result](test/distributed/cases/load_data/load_data.result)
- [test/distributed/cases/load_data/load_data.sql](test/distributed/cases/load_data/load_data.sql)
- [test/distributed/cases/table/drop_table.test](test/distributed/cases/table/drop_table.test)

</details>



## Purpose and Scope

This document describes how MatrixOne processes Data Manipulation Language (DML) statements—specifically INSERT, UPDATE, DELETE, and LOAD DATA operations. It covers the planning phase where these statements are transformed into execution plans, constraint handling (Primary Key, Foreign Key, Unique Key), ON DUPLICATE KEY UPDATE logic, and external data loading mechanisms including S3-backed write operators.

## Overview of DML Processing

DML statement processing follows a multi-stage pipeline that bridges the SQL AST to the transaction workspace:

1.  **Statement Parsing**: The SQL parser converts the statement text into an AST.
2.  **Plan Building**: The planner transforms the AST into a logical execution plan, often involving complex sub-queries for constraint validation.
3.  **Constraint Checking**: Plans are augmented with nodes to validate constraints (PK, FK, Check constraints) and maintain hidden index tables.
4.  **Compilation**: The compiler converts the logical plan into a physical execution plan with VM operators (e.g., `Insert`, `Deletion`, `LockOp`).
5.  **Execution**: Operators execute against the storage engine, batching writes in the transaction workspace or flushing to S3.

The key entry points are:
- `buildInsert()` in [pkg/sql/plan/build_insert.go:34-210]()
- `buildTableUpdate()` in [pkg/sql/plan/build_update.go:27-91]()
- `buildDelete()` in [pkg/sql/plan/build_delete.go:25-91]()
- `buildLoad()` in [pkg/sql/plan/build_load.go:214-386]()

Sources: [pkg/sql/plan/build_insert.go](), [pkg/sql/plan/build_update.go](), [pkg/sql/plan/build_delete.go](), [pkg/sql/plan/build_load.go]()

## INSERT Statement Processing

### Plan Structure and Data Flow

INSERT statements are planned through `buildInsertPlans()` [pkg/sql/plan/build_dml_util.go:156-203](). MatrixOne utilizes a "Modern Insert" path that handles complex constraints by appending specific plan nodes.

**Data Flow Diagram: Insert Execution Pipeline**
```mermaid
graph TD
    subgraph "CN Query Planning"
        AST["tree.Insert AST"] --> Builder["QueryBuilder"]
        Builder --> PreInsert["Node_PRE_INSERT<br/>(Defaults/Casting)"]
        PreInsert --> Check["Node_ASSERT<br/>(Check Constraints)"]
        Check --> Sink["Node_SINK<br/>(Materialize Batch)"]
    end

    subgraph "Constraint & Index Maintenance"
        Sink --> Dedup["Node_DEDUP_JOIN<br/>(PK/Unique Check)"]
        Dedup --> MultiUpdate["Node_MULTI_UPDATE<br/>(Index Tables)"]
    end

    subgraph "Execution Layer"
        MultiUpdate --> VM_Insert["colexec/insert.Insert"]
        VM_Insert --> S3Writer["colexec.CNS3DataWriter<br/>(Optional S3 Flush)"]
        VM_Insert --> TxnWS["TxnWorkspace<br/>(Append)"]
    end
```
Sources: [pkg/sql/plan/build_dml_util.go](), [pkg/sql/colexec/insert/insert.go](), [pkg/sql/plan/build_insert.go]()

### Constraint Handling

INSERT plans incorporate multi-layered validation:

| Constraint Type | Implementation | Function/Location |
| :--- | :--- | :--- |
| **Primary Key** | `Node_DEDUP_JOIN` against base table | [pkg/sql/plan/bind_insert.go:126-136]() |
| **Foreign Key** | `DetectSqls` (recursive SELECTs) | [pkg/sql/plan/bind_insert.go:45-52]() |
| **Unique Key** | Maintenance of hidden index tables | [pkg/sql/plan/build_dml_util.go:856-954]() |
| **Check** | `Node_ASSERT` with `_check_constraint_assert` | [pkg/sql/plan/build_constraint_util.go:98-243]() |

The `appendCheckConstraintPlan` function [pkg/sql/plan/build_constraint_util.go:98-243]() injects an `ASSERT` node that evaluates boolean expressions and triggers an error if violated.

### ON DUPLICATE KEY UPDATE

MatrixOne handles `ON DUPLICATE KEY UPDATE` (ODKU) by rewriting the plan to feed the post-merge final image into the maintenance stream. The planner builds a branch that joins the incoming batch with the target table to identify conflicts, then applies update expressions to the conflicting rows [pkg/sql/plan/bind_insert.go:119-124]().

Sources: [pkg/sql/plan/bind_insert.go](), [pkg/sql/plan/build_constraint_util.go](), [pkg/sql/plan/build_dml_util.go]()

## UPDATE and DELETE Processing

### Update as Delete + Insert

UPDATE statements are decomposed into a combined `Deletion` and `Insert` operation. The `buildUpdatePlans()` function [pkg/sql/plan/build_dml_util.go:193-275]() orchestrates this by extracting `row_id` and old values for the delete phase, and new values for the insert phase.

### Foreign Key Cascades

When a table has child tables with foreign key constraints, DELETE/UPDATE plans must handle cascading actions. The planner generates join nodes to handle:
- **RESTRICT/NO ACTION**: Asserts that no child rows reference the deleted parent.
- **SET NULL**: Updates child rows to NULL.
- **CASCADE**: Recursively deletes or updates child rows.

These are managed via `buildDeletePlans()` [pkg/sql/plan/build_dml_util.go:320-822](), which builds a recursive plan structure for every affected child table.

### Truncate Optimization

A `DELETE FROM tbl` without a `WHERE` clause can be optimized to a table truncation if no foreign keys or cluster constraints exist. This is determined by `checkDeleteOptToTruncate()` [pkg/sql/plan/build_dml_util.go:286-303]().

Sources: [pkg/sql/plan/build_dml_util.go](), [pkg/sql/plan/build_update.go](), [pkg/sql/plan/build_delete.go]()

## LOAD DATA and External Ingestion

### External Scan Node

`LOAD DATA` utilizes the `External` operator to read data from S3, local files, or inline strings. The `buildLoad()` function [pkg/sql/plan/build_load.go:214-386]() constructs a plan where the source is a `Node_EXTERNAL_SCAN`.

### The External Operator

The `External` operator [pkg/sql/colexec/external/external.go:169-187]() supports multiple formats:
- **CSV**: Parsed via `csvparser.CSVParser` [pkg/sql/plan/build_load.go:116-169]().
- **Parquet**: Handled by `NewParquetReader` [pkg/sql/colexec/external/external.go:179-180]().
- **JSONLINE**: Parsed as line-delimited JSON.

**Code Entity Mapping: External Ingestion**
```mermaid
graph LR
    subgraph "External Operator Entities"
        EP["ExternalParam<br/>(ExParamConst + ExParam)"]
        Reader["ExternalFileReader<br/>(Interface)"]
        CSV["CsvReader"]
        PAR["ParquetReader"]
        ZON["ZonemapReader"]
    end

    subgraph "Core Functions"
        PREP["External.Prepare<br/>external.go:71"]
        CALL["External.Call<br/>external.go:240"]
        GCD["getColData<br/>(Type Conversion)"]
    end

    EP --> PREP
    PREP --> Reader
    Reader --> CSV
    Reader --> PAR
    Reader --> ZON
    CALL --> Reader
    CALL --> GCD
```
Sources: [pkg/sql/colexec/external/external.go](), [pkg/sql/colexec/external/types.go](), [pkg/sql/plan/build_load.go]()

## S3-Backed Write Operators

MatrixOne optimizes large DML operations by flushing data directly to S3 from the CN, bypassing the TN for the data payload.

### CNS3Writer

The `CNS3Writer` [pkg/sql/colexec/s3util.go:49-54]() is the core component for CN-side S3 writes. It uses a `Sinker` to batch rows and write `objectio` formatted files.

- **NewCNS3DataWriter**: Used for standard data inserts [pkg/sql/colexec/s3util.go:199-206]().
- **NewCNS3TombstoneWriter**: Used for persisting deletions [pkg/sql/colexec/s3util.go:80-88]().

### Memory Pressure and Throttling

During large inserts, the `Insert` operator monitors memory usage via `s3MemThrottler` [pkg/sql/colexec/insert/insert.go:183-186](). If the `WriteS3Threshold` (128MB) is reached [pkg/sql/colexec/s3util.go:45](), the operator triggers a flush to S3 to free memory.

Sources: [pkg/sql/colexec/s3util.go](), [pkg/sql/colexec/insert/insert.go]()

## DML Utilities and Context

### dmlPlanCtx and dmlTableInfo

State during DML planning is encapsulated in `dmlPlanCtx` [pkg/sql/plan/build_dml_util.go:88-132](), which tracks:
- `objRef` and `tableDef` of the target.
- `rowIdPos`: Position of the hidden `row_id` column for updates/deletes.
- `updatePkCol`: Boolean flag if the primary key is being modified.

Table metadata is gathered into `dmlTableInfo` [pkg/sql/plan/build_constraint_util.go:55-69](), mapping aliases to actual table definitions and identifying cluster-level tables.

Sources: [pkg/sql/plan/build_dml_util.go](), [pkg/sql/plan/build_constraint_util.go]()

---

# Page: DDL Statement Processing

# DDL Statement Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/catalog/secondary_index_utils.go](pkg/catalog/secondary_index_utils.go)
- [pkg/sql/compile/alter.go](pkg/sql/compile/alter.go)
- [pkg/sql/compile/ddl.go](pkg/sql/compile/ddl.go)
- [pkg/sql/compile/ddl_index_algo.go](pkg/sql/compile/ddl_index_algo.go)
- [pkg/sql/compile/ddl_test.go](pkg/sql/compile/ddl_test.go)
- [pkg/sql/compile/util.go](pkg/sql/compile/util.go)
- [pkg/sql/compile/util_mo_indexes_test.go](pkg/sql/compile/util_mo_indexes_test.go)
- [pkg/sql/plan/build_alter_add_column.go](pkg/sql/plan/build_alter_add_column.go)
- [pkg/sql/plan/build_alter_add_column_test.go](pkg/sql/plan/build_alter_add_column_test.go)
- [pkg/sql/plan/build_alter_change_column.go](pkg/sql/plan/build_alter_change_column.go)
- [pkg/sql/plan/build_alter_modify_column.go](pkg/sql/plan/build_alter_modify_column.go)
- [pkg/sql/plan/build_alter_rename_column.go](pkg/sql/plan/build_alter_rename_column.go)
- [pkg/sql/plan/build_alter_table.go](pkg/sql/plan/build_alter_table.go)
- [pkg/sql/plan/build_alter_table_test.go](pkg/sql/plan/build_alter_table_test.go)
- [pkg/sql/plan/build_ddl.go](pkg/sql/plan/build_ddl.go)
- [pkg/sql/plan/build_ddl_test.go](pkg/sql/plan/build_ddl_test.go)
- [pkg/sql/plan/build_show_util.go](pkg/sql/plan/build_show_util.go)
- [pkg/sql/plan/build_show_util_test.go](pkg/sql/plan/build_show_util_test.go)
- [pkg/sql/plan/build_vector_index_util.go](pkg/sql/plan/build_vector_index_util.go)
- [pkg/sql/plan/explain/explain_expr.go](pkg/sql/plan/explain/explain_expr.go)
- [pkg/sql/plan/explain/explain_node.go](pkg/sql/plan/explain/explain_node.go)
- [pkg/sql/plan/explain/explain_query.go](pkg/sql/plan/explain/explain_query.go)
- [pkg/sql/plan/explain/explain_test.go](pkg/sql/plan/explain/explain_test.go)
- [pkg/sql/plan/explain/marshal_model.go](pkg/sql/plan/explain/marshal_model.go)
- [pkg/sql/plan/explain/marshal_query.go](pkg/sql/plan/explain/marshal_query.go)
- [pkg/sql/plan/explain/marshal_query_test.go](pkg/sql/plan/explain/marshal_query_test.go)
- [pkg/sql/plan/explain/types.go](pkg/sql/plan/explain/types.go)
- [test/distributed/cases/array/array_index.result](test/distributed/cases/array/array_index.result)
- [test/distributed/cases/array/array_index.sql](test/distributed/cases/array/array_index.sql)
- [test/distributed/cases/ddl/create_table_as_select.result](test/distributed/cases/ddl/create_table_as_select.result)
- [test/distributed/cases/ddl/create_table_as_select.sql](test/distributed/cases/ddl/create_table_as_select.sql)
- [test/distributed/cases/ddl/index_comment_roundtrip.result](test/distributed/cases/ddl/index_comment_roundtrip.result)
- [test/distributed/cases/ddl/index_comment_roundtrip.sql](test/distributed/cases/ddl/index_comment_roundtrip.sql)

</details>



Data Definition Language (DDL) operations in MatrixOne handle schema management, including the creation, modification, and removal of databases, tables, views, and indexes. Because MatrixOne is a distributed database with a separation of compute (CN) and storage (TN), DDL processing involves coordinating metadata changes across the cluster, managing system catalogs, and performing data transformations for schema evolution.

## Overview of DDL Flow

DDL processing follows the standard SQL pipeline but terminates in specialized execution logic within the `compile` package that interacts directly with the storage engine and system catalogs.

1.  **Parsing**: The `tree` package parses DDL statements into AST nodes (e.g., `*tree.CreateTable`, `*tree.AlterTable`).
2.  **Planning**: `pkg/sql/plan/build_ddl.go` transforms AST nodes into a `plan.Plan` protobuf message. This stage includes validation, default value binding, and index definition expansion.
3.  **Execution**: The CN node's `Scope` executes the plan. For DDL, this typically involves calling methods in `pkg/sql/compile/ddl.go` or `pkg/sql/compile/alter.go`, which interact with the `engine.Database` and `engine.Relation` interfaces to persist metadata.

### System Catalog Interaction
MatrixOne stores metadata in the `mo_catalog` database. Key tables involved in DDL include:
*   `mo_database`: Database definitions.
*   `mo_tables`: Table definitions and schema versions.
*   `mo_columns`: Column definitions, types, and defaults.
*   `mo_indexes`: Index metadata, visibility, and algorithm parameters [pkg/sql/compile/util.go:35-35]().

## Database Operations

Database-level DDL manages the lifecycle of database containers and subscriptions.

### Create and Drop Database
`CreateDatabase` [pkg/sql/compile/ddl.go:76-114]() checks for existence and acquires an exclusive lock on the database name using `lockMoDatabase` [pkg/sql/compile/ddl.go:94-96](). If the database is a subscription, it triggers `createSubscription` [pkg/sql/compile/ddl.go:103-105]().

`DropDatabase` [pkg/sql/compile/ddl.go:116-202]() handles the removal of all associated tables and foreign key relationships. It performs a critical `AdvanceSnapshot` operation for RC isolation to ensure the CN sees all committed tables (like those from a concurrent `CLONE`) before finalizing the drop [pkg/sql/compile/ddl.go:174-180]().

## Table Operations

### CREATE TABLE
The planner converts `tree.CreateTable` into a `plan.TableDef`.
*   **Canonical SQL**: The system persists the canonical version of the `CREATE TABLE` statement in the catalog to ensure consistent `SHOW CREATE TABLE` output and recovery [pkg/sql/plan/build_ddl.go:86-106]().
*   **CTAS (Create Table As Select)**: This combines a `CREATE TABLE` with a `plan.Node_INSERT`. The schema is derived from the `SELECT` project list, and data is moved in a single transaction [test/distributed/cases/ddl/create_table_as_select.sql:11-11]().

### ALTER TABLE
MatrixOne supports two primary algorithms for `ALTER TABLE`:
1.  **INPLACE**: Metadata-only changes (e.g., renaming a column, changing index visibility).
2.  **COPY**: Data-rewriting changes (e.g., changing a column type, adding a primary key).

#### Logic Flow for ALTER TABLE
The following diagram illustrates how the system decides between INPLACE and COPY and how the execution is routed.

**Diagram: Alter Table Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language / AST Space"
        AST["tree.AlterTable"]
    end

    subgraph "Plan Space (pkg/sql/plan)"
        BuildPlan["BuildPlan()"]
        BuildAlter["buildAlterTable()"]
        CheckInplace["reconcileIndexVisibility()"]
    end

    subgraph "Execution Space (pkg/sql/compile)"
        ExecAlter["Scope.AlterTable()"]
        Inplace["handleAlterInplace()"]
        Copy["handleAlterCopy()"]
    end

    AST --> BuildPlan
    BuildPlan --> BuildAlter
    BuildAlter --> ExecAlter
    ExecAlter --> Inplace
    ExecAlter --> Copy
    
    Inplace -->|"Updates mo_indexes"| UpdateIndex["updateMoIndexesVisibleFormat"]
    Copy -->|"Inserts into new table"| InsertNew["INSERT INTO temp_table SELECT ..."]
```
*Sources: [pkg/sql/plan/build_alter_table.go:150-154](), [pkg/sql/compile/alter.go:1-56](), [pkg/sql/compile/util.go:148-148]()*

#### Algorithm Selection
The system attempts to skip data deduplication (dedup) during `COPY` if it can prove that the primary key or unique index values remain unchanged despite the alter operation [pkg/sql/plan/build_alter_table.go:40-65]().
*   **skipPkDedup**: Returns true if the PK column names and types are identical between the old and new schema [pkg/sql/plan/build_alter_table.go:40-65]().
*   **skipUniqueIdxDedup**: Checks if existing unique indexes can bypass re-validation [pkg/sql/plan/build_alter_table.go:67-94]().

## Index Management

MatrixOne supports multiple index types, including Primary Keys, Unique Keys, Secondary Indexes, and specialized Vector Indexes (IVFFLAT, HNSW).

### Index Visibility
Indexes can be toggled between `VISIBLE` and `INVISIBLE`. The system maintains this state in `mo_catalog.mo_indexes` [pkg/sql/plan/build_alter_table.go:174-180]().
*   **reconcileIndexVisibility**: Queries the catalog to synchronize the `TableDef`'s index state with the persisted metadata [pkg/sql/plan/build_alter_table.go:150-222]().

### Secondary Index Implementation
Secondary indexes are implemented as hidden shadow tables. When a secondary index is created, the system generates internal `INSERT` statements to populate the index table from the base table:
*   **Single Column**: `insert into index_table select (col), pk from base_table` [pkg/sql/compile/util.go:136-136]().
*   **Composite/Unique**: Uses `serial()` or `serial_full()` functions to create a composite key for the shadow table [pkg/sql/compile/util.go:137-141]().

**Diagram: Index Metadata to Code Mapping**
```mermaid
graph LR
    subgraph "Catalog Space"
        MO_IDX["mo_catalog.mo_indexes"]
        IDX_TYPE["Index Type"]
    end

    subgraph "Code Entity Space"
        IType["indexMetadataType()"]
        AlgoPK["INDEX_TYPE_PRIMARY"]
        AlgoUK["INDEX_TYPE_UNIQUE"]
        AlgoFT["INDEX_TYPE_FULLTEXT"]
        AlgoSP["INDEX_TYPE_SPATIAL"]
    end

    MO_IDX --> IType
    IType --> AlgoPK
    IType --> AlgoUK
    IType --> AlgoFT
    IType --> AlgoSP
```
*Sources: [pkg/sql/compile/util.go:78-97](), [pkg/sql/compile/util.go:35-35]()*

## View Processing

Views are stored as SELECT queries in the catalog.
*   **Validation**: During `CREATE VIEW`, the system validates the defining query. `validateViewDefinitionPlugins` ensures that specialized indexes (like Full-text) can actually serve the view definition before it is saved [pkg/sql/plan/build_ddl.go:147-166]().
*   **Security**: Views support `DEFINER` or `INVOKER` security contexts, which are resolved during planning [pkg/sql/plan/build_ddl.go:59-73]().

## DDL Summary Table

| Operation | Implementation Function | Logic Type |
| :--- | :--- | :--- |
| `CREATE DATABASE` | `Scope.CreateDatabase` | Catalog Write [pkg/sql/compile/ddl.go:76]() |
| `DROP DATABASE` | `Scope.DropDatabase` | Catalog Cleanup [pkg/sql/compile/ddl.go:116]() |
| `CREATE TABLE` | `buildCreateTable` | Plan Construction [pkg/sql/plan/build_ddl.go:86]() |
| `ALTER TABLE` | `handleAlterCopy` / `handleAlterInplace` | Transformation / Metadata [pkg/sql/compile/alter.go:1]() |
| `RENAME TABLE` | `BuildPlan` (RenameTable) | Metadata Update [pkg/sql/plan/build_ddl_test.go:173]() |
| `CREATE INDEX` | `genInsertIndexTableSql` | Shadow Table Population [pkg/sql/compile/util.go:154]() |

Sources:
- `pkg/sql/plan/build_ddl.go`
- `pkg/sql/compile/ddl.go`
- `pkg/sql/compile/alter.go`
- `pkg/sql/plan/build_alter_table.go`
- `pkg/sql/compile/util.go`
- `pkg/sql/plan/build_show_util.go`

---

# Page: Window Functions and Aggregation

# Window Functions and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/arenaskl/skl.go](pkg/common/arenaskl/skl.go)
- [pkg/common/arenaskl/skl_test.go](pkg/common/arenaskl/skl_test.go)
- [pkg/common/mpool/mpool.go](pkg/common/mpool/mpool.go)
- [pkg/common/mpool/mpool_test.go](pkg/common/mpool/mpool_test.go)
- [pkg/sql/colexec/aggexec/aggState.go](pkg/sql/colexec/aggexec/aggState.go)
- [pkg/sql/colexec/aggexec/aggexec_bench_test.go](pkg/sql/colexec/aggexec/aggexec_bench_test.go)
- [pkg/sql/colexec/aggexec/any2.go](pkg/sql/colexec/aggexec/any2.go)
- [pkg/sql/colexec/aggexec/any2_test.go](pkg/sql/colexec/aggexec/any2_test.go)
- [pkg/sql/colexec/aggexec/capacity_preflight.go](pkg/sql/colexec/aggexec/capacity_preflight.go)
- [pkg/sql/colexec/aggexec/capacity_preflight_edge_test.go](pkg/sql/colexec/aggexec/capacity_preflight_edge_test.go)
- [pkg/sql/colexec/aggexec/count2.go](pkg/sql/colexec/aggexec/count2.go)
- [pkg/sql/colexec/aggexec/count2_test.go](pkg/sql/colexec/aggexec/count2_test.go)
- [pkg/sql/colexec/aggexec/minmax2.go](pkg/sql/colexec/aggexec/minmax2.go)
- [pkg/sql/colexec/aggexec/minmax2_test.go](pkg/sql/colexec/aggexec/minmax2_test.go)
- [pkg/sql/colexec/aggexec/sum_decimal_fast.go](pkg/sql/colexec/aggexec/sum_decimal_fast.go)
- [pkg/sql/colexec/aggexec/sumavg2.go](pkg/sql/colexec/aggexec/sumavg2.go)
- [pkg/sql/colexec/aggexec/sumavg2_test.go](pkg/sql/colexec/aggexec/sumavg2_test.go)
- [pkg/sql/colexec/aggexec/types.go](pkg/sql/colexec/aggexec/types.go)
- [pkg/sql/colexec/aggexec/window.go](pkg/sql/colexec/aggexec/window.go)
- [pkg/sql/colexec/aggexec/window_test.go](pkg/sql/colexec/aggexec/window_test.go)
- [pkg/sql/colexec/group/exec2.go](pkg/sql/colexec/group/exec2.go)
- [pkg/sql/colexec/group/group_test.go](pkg/sql/colexec/group/group_test.go)
- [pkg/sql/colexec/group/helper.go](pkg/sql/colexec/group/helper.go)
- [pkg/sql/colexec/group/mergeGroup.go](pkg/sql/colexec/group/mergeGroup.go)
- [pkg/sql/colexec/group/types2.go](pkg/sql/colexec/group/types2.go)
- [pkg/sql/colexec/hashjoin/join.go](pkg/sql/colexec/hashjoin/join.go)
- [pkg/sql/colexec/hashjoin/join_test.go](pkg/sql/colexec/hashjoin/join_test.go)
- [pkg/sql/colexec/hashjoin/spill_integration_test.go](pkg/sql/colexec/hashjoin/spill_integration_test.go)
- [pkg/sql/colexec/hashjoin/types.go](pkg/sql/colexec/hashjoin/types.go)
- [pkg/sql/colexec/loopjoin/join.go](pkg/sql/colexec/loopjoin/join.go)
- [pkg/sql/colexec/loopjoin/join_test.go](pkg/sql/colexec/loopjoin/join_test.go)
- [pkg/sql/colexec/loopjoin/types.go](pkg/sql/colexec/loopjoin/types.go)
- [pkg/sql/colexec/product/product.go](pkg/sql/colexec/product/product.go)
- [pkg/sql/colexec/product/product_test.go](pkg/sql/colexec/product/product_test.go)
- [pkg/sql/colexec/window/types.go](pkg/sql/colexec/window/types.go)
- [pkg/sql/colexec/window/value_window_test.go](pkg/sql/colexec/window/value_window_test.go)
- [pkg/sql/colexec/window/window.go](pkg/sql/colexec/window/window.go)
- [pkg/sql/colexec/window/window_benchmark_test.go](pkg/sql/colexec/window/window_benchmark_test.go)
- [pkg/sql/colexec/window/window_test.go](pkg/sql/colexec/window/window_test.go)
- [pkg/sql/plan/base_binder_lead_lag_test.go](pkg/sql/plan/base_binder_lead_lag_test.go)
- [pkg/sql/plan/function/list_agg.go](pkg/sql/plan/function/list_agg.go)
- [pkg/sql/plan/function/list_window.go](pkg/sql/plan/function/list_window.go)
- [pkg/sql/plan/function/list_window_test.go](pkg/sql/plan/function/list_window_test.go)
- [pkg/sql/plan/prepared_aggregate_params_test.go](pkg/sql/plan/prepared_aggregate_params_test.go)
- [pkg/sql/plan/projection_binder.go](pkg/sql/plan/projection_binder.go)
- [pkg/sql/plan/window_binder.go](pkg/sql/plan/window_binder.go)
- [pkg/sql/plan/window_binder_test.go](pkg/sql/plan/window_binder_test.go)
- [test/distributed/cases/prepare/prepared_numeric_aggregate.result](test/distributed/cases/prepare/prepared_numeric_aggregate.result)
- [test/distributed/cases/prepare/prepared_numeric_aggregate.sql](test/distributed/cases/prepare/prepared_numeric_aggregate.sql)
- [test/distributed/cases/window/mysql_compat_window_lag_lead_negative_offset.result](test/distributed/cases/window/mysql_compat_window_lag_lead_negative_offset.result)
- [test/distributed/cases/window/mysql_compat_window_lag_lead_negative_offset.sql](test/distributed/cases/window/mysql_compat_window_lag_lead_negative_offset.sql)
- [test/distributed/cases/window/value_window_functions.result](test/distributed/cases/window/value_window_functions.result)
- [test/distributed/cases/window/value_window_functions.sql](test/distributed/cases/window/value_window_functions.sql)
- [test/distributed/cases/window/window.result](test/distributed/cases/window/window.result)
- [test/distributed/cases/window/window.sql](test/distributed/cases/window/window.sql)
- [test/distributed/cases/window/window_negative_interval.result](test/distributed/cases/window/window_negative_interval.result)
- [test/distributed/cases/window/window_negative_interval.sql](test/distributed/cases/window/window_negative_interval.sql)
- [test/distributed/cases/window/window_timestamp_range_dst.result](test/distributed/cases/window/window_timestamp_range_dst.result)
- [test/distributed/cases/window/window_timestamp_range_dst.sql](test/distributed/cases/window/window_timestamp_range_dst.sql)

</details>



MatrixOne provides a robust framework for performing data aggregation and window function evaluation. These operations are implemented as specialized `colexec` operators that process columnar data in batches, utilizing optimized hash tables for grouping and specialized executors for frame-based window calculations.

## 1. Aggregation Framework

The aggregation system is built around the `AggFuncExec` interface, which abstracts the lifecycle of an aggregate function from initialization to final result flushing.

### AggFuncExec Interface
The `AggFuncExec` interface [pkg/sql/colexec/aggexec/types.go:142-194]() defines the core contract for all aggregate functions (e.g., `SUM`, `COUNT`, `MIN`, `MAX`). Key methods include:
*   `GroupGrow(more int)`: Expands the internal state to accommodate more groups.
*   `BatchFill`: Adds values from multiple rows to their respective groups simultaneously.
*   `BatchMerge`: Combines partial aggregation results, essential for distributed execution.
*   `Flush`: Converts the internal state into a result `Vector`.

### Aggregation Expression Binding
During query planning, the `ProjectionBinder` [pkg/sql/plan/projection_binder.go:131-133]() handles the transition from AST function calls to `AggFuncExecExpression` structures. These expressions encapsulate the function ID, distinct flags, and argument expressions [pkg/sql/colexec/aggexec/types.go:37-43]().

## 2. Group By and Aggregation Operators

MatrixOne implements two primary operators for grouping: `Group` and `MergeGroup`.

### The Group Operator
The `Group` operator performs the initial grouping and partial aggregation. It uses a hash-based approach to map rows to group IDs.

*   **HashTable Selection**: Based on the key width of the `GROUP BY` columns, the operator selects between `H0` (no grouping), `H8` (fixed 8-byte keys), or `HStr` (variable length string keys) [pkg/sql/colexec/group/exec2.go:150-156]().
*   **Execution Flow**:
    1.  **Build Phase**: The operator receives batches from children, evaluates group-by expressions, and inserts keys into the hash table [pkg/sql/colexec/group/exec2.go:60-63]().
    2.  **Aggregation**: For each row, the corresponding `AggFuncExec` is updated using `BatchFill` [pkg/sql/colexec/aggexec/types.go:162]().
    3.  **Spilling**: If memory usage exceeds `SpillMem` limits, the operator can spill group-by rows and aggregate states to disk [pkg/sql/colexec/group/helper.go:196-204]().

### The MergeGroup Operator
In distributed plans, CN nodes perform local aggregation via `Group`. The results are then sent to a downstream `MergeGroup` operator which uses `BatchMerge` [pkg/sql/colexec/aggexec/types.go:169-170]() to combine these partial states into the final result.

### Mapping SQL to Aggregation Code
The following diagram illustrates how a SQL aggregation query is mapped to internal execution entities.

**Diagram: Aggregation Execution Mapping**
```mermaid
graph TD
    subgraph "SQL Space"
        SQL["SELECT a, SUM(b) FROM t1 GROUP BY a"]
    end

    subgraph "Code Entity Space"
        GB["plan.Expr (GroupBy)"]
        AGG_EXPR["aggexec.AggFuncExecExpression"]
        OP_GROUP["group.Group Operator"]
        HT["hashmap.HashMap"]
        EXEC["aggexec.AggFuncExec (SUM)"]
    end

    SQL --> GB
    SQL --> AGG_EXPR
    GB --> OP_GROUP
    AGG_EXPR --> OP_GROUP
    OP_GROUP --> HT
    OP_GROUP --> EXEC
```
*Sources: [pkg/sql/colexec/group/exec2.go:60-117](), [pkg/sql/colexec/aggexec/types.go:37-63]()*

## 3. Window Functions

Window functions operate on a "window" of rows related to the current row. Unlike standard aggregation, they do not collapse rows.

### Window Operator Execution
The `Window` operator [pkg/sql/colexec/window/window.go:198]() manages the execution of `OVER` clauses.

1.  **Preparation**: The `Prepare` function materializes frame bounds. If the frame is `ROWS` based, it evaluates the offset expressions (e.g., `3 PRECEDING`) into constant values [pkg/sql/colexec/window/window.go:112-134]().
2.  **Data Reception**: The operator typically requires all data for a partition to be present before evaluation. It sets the status to `receiveAll` [pkg/sql/colexec/window/window.go:104-106]().
3.  **Evaluation**:
    *   **Partitioning**: The data is partitioned based on the `PARTITION BY` clause.
    *   **Framing**: For each row, the operator determines the frame (e.g., `RANGE BETWEEN ...`) and calls the aggregate function on that specific subset of rows.
    *   **Optimization**: For cumulative frames (e.g., `UNBOUNDED PRECEDING TO CURRENT ROW`), the operator uses a "running aggregate" to avoid $O(N^2)$ complexity [pkg/sql/colexec/window/window.go:43-47]().

### Window Frame Materialization
MatrixOne supports various frame types including `ROWS` and `RANGE`. Frame bounds are materialized into `plan.FrameBound` objects during the `Prepare` phase [pkg/sql/colexec/window/window.go:147-189]().

### Code-to-Logic Bridge
The following diagram shows the relationship between window function components.

**Diagram: Window Function Components**
```mermaid
graph LR
    subgraph "Window Specification"
        SPEC["plan.Expr_W"]
        PART["PartitionBy"]
        ORD["OrderBy"]
        FRAME["plan.FrameClause"]
    end

    subgraph "Execution State (window.ctr)"
        BAT["ctr.bat (Input Data)"]
        AGGS["ctr.aggVecs (Args)"]
        RFRAME["ctr.runtimeFrames"]
        RUN_AGG["ctr.runningAgg"]
    end

    SPEC --> PART
    SPEC --> FRAME
    FRAME --> RFRAME
    PART --> BAT
    BAT --> RUN_AGG
    AGGS --> RUN_AGG
```
*Sources: [pkg/sql/colexec/window/window.go:82-91](), [pkg/sql/colexec/window/window.go:208-235]()*

## 4. Specialized Window Functions and Gap-Fill

### Time Windows and Gap Filling
MatrixOne supports time-series specific operations like `TIME_WINDOW`. These are handled during binding in `ProjectionBinder.BindExpr` [pkg/sql/plan/projection_binder.go:37-42](), where specific AST keys like `TimeWindowStart` and `TimeWindowEnd` are resolved to plan expressions.

### Value Window Functions
Functions such as `LEAD`, `LAG`, `FIRST_VALUE`, and `LAST_VALUE` are implemented within the `aggexec` framework but optimized for windowing. For instance, `LEAD` and `LAG` are identified as "source preserving" if they don't have an explicit default, allowing them to be evaluated efficiently without full state duplication [pkg/sql/colexec/aggexec/types.go:72-84]().

## 5. Performance and Resource Management

### Memory Pooling
Both aggregation and window operators utilize the `mpool` system for memory allocation. The `Group` operator binds to an `allocationAccount` to enforce memory quotas and trigger spilling when necessary [pkg/sql/colexec/group/exec2.go:71-84]().

### Cancellation
Window function evaluation can be computationally expensive (e.g., quadratic complexity for certain frames). The execution loop periodically checks for query cancellation using `vm.CancelCheck` every 1024 iterations to ensure the system remains responsive to `KILL QUERY` commands [pkg/sql/colexec/window/window.go:47-57]().

### Sources
*   [pkg/sql/colexec/window/window.go:41-110]() - Window operator lifecycle and preparation.
*   [pkg/sql/colexec/window/window.go:198-235]() - Window operator call loop and data buffering.
*   [pkg/sql/colexec/aggexec/types.go:35-93]() - Aggregation expression and interface definitions.
*   [pkg/sql/colexec/group/exec2.go:60-117]() - Group operator preparation and hash table setup.
*   [pkg/sql/plan/projection_binder.go:34-79]() - Binding of group-by, aggregate, and window expressions.
*   [pkg/sql/colexec/group/helper.go:189-204]() - Group operator spill configuration.

---

# Page: Storage and Transaction Management

# Storage and Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/backup/tae_copy_connection_test.go](pkg/backup/tae_copy_connection_test.go)
- [pkg/fileservice/cache.go](pkg/fileservice/cache.go)
- [pkg/fileservice/caching_file_service_test.go](pkg/fileservice/caching_file_service_test.go)
- [pkg/fileservice/disk_cache.go](pkg/fileservice/disk_cache.go)
- [pkg/fileservice/disk_cache_test.go](pkg/fileservice/disk_cache_test.go)
- [pkg/fileservice/example_test.go](pkg/fileservice/example_test.go)
- [pkg/fileservice/file_service.go](pkg/fileservice/file_service.go)
- [pkg/fileservice/file_service_bench_test.go](pkg/fileservice/file_service_bench_test.go)
- [pkg/fileservice/file_service_test.go](pkg/fileservice/file_service_test.go)
- [pkg/fileservice/file_services.go](pkg/fileservice/file_services.go)
- [pkg/fileservice/get.go](pkg/fileservice/get.go)
- [pkg/fileservice/get_test.go](pkg/fileservice/get_test.go)
- [pkg/fileservice/io_entry.go](pkg/fileservice/io_entry.go)
- [pkg/fileservice/local_etl_fs.go](pkg/fileservice/local_etl_fs.go)
- [pkg/fileservice/local_etl_fs_test.go](pkg/fileservice/local_etl_fs_test.go)
- [pkg/fileservice/local_fs.go](pkg/fileservice/local_fs.go)
- [pkg/fileservice/local_fs_test.go](pkg/fileservice/local_fs_test.go)
- [pkg/fileservice/mem_cache.go](pkg/fileservice/mem_cache.go)
- [pkg/fileservice/mem_cache_test.go](pkg/fileservice/mem_cache_test.go)
- [pkg/fileservice/memory_fs.go](pkg/fileservice/memory_fs.go)
- [pkg/fileservice/memory_fs_test.go](pkg/fileservice/memory_fs_test.go)
- [pkg/fileservice/path.go](pkg/fileservice/path.go)
- [pkg/fileservice/path_test.go](pkg/fileservice/path_test.go)
- [pkg/fileservice/s3_fs.go](pkg/fileservice/s3_fs.go)
- [pkg/fileservice/s3_fs_test.go](pkg/fileservice/s3_fs_test.go)
- [pkg/fileservice/sub_path.go](pkg/fileservice/sub_path.go)
- [pkg/frontend/test/engine_mock.go](pkg/frontend/test/engine_mock.go)
- [pkg/txn/client/timestamp_waiter.go](pkg/txn/client/timestamp_waiter.go)
- [pkg/txn/client/timestamp_waiter_test.go](pkg/txn/client/timestamp_waiter_test.go)
- [pkg/util/status/logtail_client.go](pkg/util/status/logtail_client.go)
- [pkg/vm/engine/disttae/db.go](pkg/vm/engine/disttae/db.go)
- [pkg/vm/engine/disttae/engine.go](pkg/vm/engine/disttae/engine.go)
- [pkg/vm/engine/disttae/logtail.go](pkg/vm/engine/disttae/logtail.go)
- [pkg/vm/engine/disttae/logtail_consumer.go](pkg/vm/engine/disttae/logtail_consumer.go)
- [pkg/vm/engine/disttae/logtail_consumer_test.go](pkg/vm/engine/disttae/logtail_consumer_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition.go](pkg/vm/engine/disttae/logtailreplay/partition.go)
- [pkg/vm/engine/disttae/tools.go](pkg/vm/engine/disttae/tools.go)
- [pkg/vm/engine/disttae/txn.go](pkg/vm/engine/disttae/txn.go)
- [pkg/vm/engine/disttae/txn_database.go](pkg/vm/engine/disttae/txn_database.go)
- [pkg/vm/engine/disttae/txn_table.go](pkg/vm/engine/disttae/txn_table.go)
- [pkg/vm/engine/disttae/types.go](pkg/vm/engine/disttae/types.go)
- [pkg/vm/engine/disttae/util.go](pkg/vm/engine/disttae/util.go)
- [pkg/vm/engine/disttae/util_test.go](pkg/vm/engine/disttae/util_test.go)
- [pkg/vm/engine/tae/db/checkpoint/entry.go](pkg/vm/engine/tae/db/checkpoint/entry.go)
- [pkg/vm/engine/tae/db/checkpoint/info.go](pkg/vm/engine/tae/db/checkpoint/info.go)
- [pkg/vm/engine/tae/db/checkpoint/replay.go](pkg/vm/engine/tae/db/checkpoint/replay.go)
- [pkg/vm/engine/tae/db/checkpoint/runner.go](pkg/vm/engine/tae/db/checkpoint/runner.go)
- [pkg/vm/engine/tae/db/checkpoint/runner_test.go](pkg/vm/engine/tae/db/checkpoint/runner_test.go)
- [pkg/vm/engine/tae/db/checkpoint/store.go](pkg/vm/engine/tae/db/checkpoint/store.go)
- [pkg/vm/engine/tae/db/checkpoint/testutils.go](pkg/vm/engine/tae/db/checkpoint/testutils.go)
- [pkg/vm/engine/tae/db/checkpoint/types.go](pkg/vm/engine/tae/db/checkpoint/types.go)
- [pkg/vm/engine/tae/db/db.go](pkg/vm/engine/tae/db/db.go)
- [pkg/vm/engine/tae/db/gc/v3/deleter.go](pkg/vm/engine/tae/db/gc/v3/deleter.go)
- [pkg/vm/engine/tae/db/open.go](pkg/vm/engine/tae/db/open.go)
- [pkg/vm/engine/tae/db/test/catalog_test.go](pkg/vm/engine/tae/db/test/catalog_test.go)
- [pkg/vm/engine/tae/db/test/db_test.go](pkg/vm/engine/tae/db/test/db_test.go)
- [pkg/vm/engine/tae/db/test/replay_test.go](pkg/vm/engine/tae/db/test/replay_test.go)
- [pkg/vm/engine/tae/db/testutil/engine.go](pkg/vm/engine/tae/db/testutil/engine.go)
- [pkg/vm/engine/tae/db/testutil/funcs.go](pkg/vm/engine/tae/db/testutil/funcs.go)
- [pkg/vm/engine/tae/logtail/handle.go](pkg/vm/engine/tae/logtail/handle.go)
- [pkg/vm/engine/tae/logtail/txn_handle.go](pkg/vm/engine/tae/logtail/txn_handle.go)
- [pkg/vm/engine/tae/logtail/utils.go](pkg/vm/engine/tae/logtail/utils.go)
- [pkg/vm/engine/tae/txn/txnimpl/table_space.go](pkg/vm/engine/tae/txn/txnimpl/table_space.go)
- [pkg/vm/engine/types.go](pkg/vm/engine/types.go)

</details>



This document covers the storage architecture and transaction processing mechanisms in MatrixOne, focusing on the separation between compute nodes (CN) and transaction nodes (TN), the distributed transaction engine (disttae), local TAE storage, and the logtail-based state synchronization mechanism.

For information about query execution and operators, see [Query Compilation and Execution](#3.3). For details about distributed coordination and cluster management, see [Distributed Coordination](#5).

---

## Architecture Overview

MatrixOne employs a disaggregated storage and compute architecture where CN (Compute Nodes) handle query processing with cached state, while TN (Transaction Nodes) manage durable storage and transaction coordination.

### High-Level Storage Architecture

```mermaid
graph TB
    subgraph "CN (Compute Node)"
        TxnWorkspace["Transaction Workspace<br/>txn.writes[]<br/>In-Memory Batches"]
        DistEngine["Distributed Engine<br/>disttae.Engine"]
        PartitionState["Partition State<br/>logtailreplay.PartitionState<br/>In-Memory Indexes"]
        LogtailConsumer["Logtail Consumer<br/>PushClient"]
    end
    
    subgraph "TN (Transaction Node)"
        LocalTAE["Local TAE<br/>tae.DB"]
        TxnManager["Transaction Manager<br/>txnimpl.txnStore"]
        Checkpoint["Checkpoint Runner<br/>checkpoint.runner"]
        LogtailMgr["Logtail Manager<br/>logtail.Manager"]
        WAL["Write-Ahead Log"]
    end
    
    subgraph "Storage Layer"
        S3["S3 Object Storage<br/>s3_fs.S3FS"]
        LocalFS["Local File System<br/>local_fs.LocalFS"]
        MemCache["Memory Cache"]
        DiskCache["Disk Cache"]
    end
    
    TxnWorkspace -->|"Dump when threshold<br/>exceeded"| S3
    DistEngine --> PartitionState
    LogtailConsumer -->|"Subscribe"| LogtailMgr
    LogtailMgr -->|"Push Updates"| LogtailConsumer
    LogtailConsumer -->|"Apply"| PartitionState
    
    TxnManager --> WAL
    TxnManager --> LocalTAE
    Checkpoint --> S3
    WAL --> LocalFS
    
    DistEngine --> MemCache
    MemCache --> DiskCache
    DiskCache --> S3
    
    LocalTAE --> S3
```

Sources: [pkg/vm/engine/disttae/types.go:140-160](), [pkg/vm/engine/disttae/engine.go:88-133](), [pkg/vm/engine/tae/db/test/db_test.go:57-82]()

---

## CN-Side: Distributed Transaction Engine (disttae)

The CN-side engine (`disttae`) maintains transaction workspaces in memory and coordinates with TN for commits. For details, see [Distributed Transaction Engine (disttae)](#4.1).

### Transaction Workspace Structure

Each transaction maintains a workspace that buffers writes before commit:

```mermaid
graph LR
    Transaction["Transaction<br/>pkg/vm/engine/disttae/types.go"]
    
    subgraph "Workspace Components"
        Writes["writes: []Entry<br/>Ordered write log"]
        WorkspaceSize["workspaceSize: uint64<br/>Total memory size"]
        ApproxIns["approximateInMemInsertSize<br/>In-mem insert accounting"]
    end
    
    subgraph "Write Entry Types"
        InsertEntry["INSERT Entry<br/>typ=INSERT<br/>bat=*batch.Batch"]
        DeleteEntry["DELETE Entry<br/>typ=DELETE<br/>bat=*batch.Batch"]
        AlterEntry["ALTER Entry<br/>typ=ALTER"]
    end
    
    Transaction --> Writes
    Transaction --> WorkspaceSize
    Transaction --> ApproxIns
    
    Writes --> InsertEntry
    Writes --> DeleteEntry
    Writes --> AlterEntry
```

**Key Accounting Helpers in `Transaction`:**
- `accountWorkspaceEntryLocked()`: Updates `workspaceSize` and insert/delete counts when adding data to the workspace. [pkg/vm/engine/disttae/txn.go:82-103]()
- `unaccountWorkspaceEntryLocked()`: Safely decrements workspace accounting when entries are flushed or rolled back. [pkg/vm/engine/disttae/txn.go:105-137]()
- `checkWorkspaceAccountingLocked()`: Diagnostic tool to ensure in-memory accounting matches actual batch sizes. [pkg/vm/engine/disttae/txn.go:201-240]()

Sources: [pkg/vm/engine/disttae/types.go:15-164](), [pkg/vm/engine/disttae/txn.go:82-240]()

### Workspace Thresholds and Dumping

The engine uses several thresholds to manage memory usage within a transaction:
- `WriteWorkspaceThreshold`: 5MB. Triggers dumping of uncommitted data to S3 during a transaction. [pkg/vm/engine/disttae/types.go:154-154]()
- `CommitWorkspaceThreshold`: 1MB. Triggers dumping at commit time. [pkg/vm/engine/disttae/types.go:153-153]()
- `ExtraWorkspaceThreshold`: 500MB. Cap for extra memory quota acquired from the `rscthrottler.MemThrottler`. [pkg/vm/engine/disttae/types.go:155-155]()

Sources: [pkg/vm/engine/disttae/types.go:152-160](), [pkg/vm/engine/disttae/engine.go:169-193]()

---

## TN-Side: Local TAE Storage Engine

The TN-side storage engine (TAE) manages persistent storage, MVCC, and checkpoint generation. For details, see [Local TAE and Checkpointing](#4.2) and [Transaction Processing and MVCC](#4.3).

### TAE and Checkpointing

TAE generates logtails and checkpoints to persist data and allow CN nodes to catch up.
- **Checkpoint Runner**: Periodically flushes in-memory state to S3. [pkg/vm/engine/tae/db/test/db_test.go:58-58]()
- **WAL Management**: Local Write-Ahead Log ensures durability before S3 flush. [pkg/vm/engine/tae/db/test/db_test.go:66-66]()

Sources: [pkg/vm/engine/tae/db/test/db_test.go:57-78]()

---

## Logtail Replay and Partition State

The logtail mechanism keeps CN partition state synchronized with TN storage changes. For details, see [Logtail Replay and Partition State](#4.4).

### Partition State Structure

The `PartitionState` on CN maintains an in-memory representation of table data:

```mermaid
graph TB
    PartitionState["PartitionState<br/>pkg/vm/engine/disttae/logtailreplay/partition.go"]
    
    subgraph "Data Structures"
        Rows["rows: btree.BTreeG[*RowEntry]<br/>In-memory row data"]
        PKIdx["rowPrimaryKeyIndex<br/>btree.BTreeG[*PrimaryIndexEntry]<br/>For dedup"]
        DataObjIdx["dataObjectsNameIndex<br/>By object name"]
    end
    
    PartitionState --> Rows
    PartitionState --> PKIdx
    PartitionState --> DataObjIdx
```

Sources: [pkg/vm/engine/disttae/types.go:54-54](), [pkg/vm/engine/disttae/txn_table.go:56-56]()

---

## File Service and Storage Abstraction

The file service provides a unified interface for accessing data across different storage backends with multi-tier caching. For details, see [File Service and Storage Abstraction](#4.5).

### File Service Architecture

MatrixOne uses a multi-tiered cache hierarchy within the `FileService` implementation:
- **Memory Cache**: Fast in-memory storage. [pkg/fileservice/s3_fs.go:50-50]()
- **Disk Cache**: Local persistent storage on SSDs. [pkg/fileservice/s3_fs.go:51-51]()
- **Remote Cache**: Shared cache across nodes. [pkg/fileservice/s3_fs.go:52-52]()

```mermaid
graph TB
    subgraph "File Service Interface"
        FS["FileService<br/>pkg/fileservice/file_service.go"]
    end
    
    subgraph "Implementations"
        S3FS["S3FS<br/>pkg/fileservice/s3_fs.go"]
        LocalFS["LocalFS<br/>pkg/fileservice/local_fs.go"]
    end
    
    subgraph "Storage Backends"
        S3["Object Storage (S3/Minio/Aliyun/QCloud)"]
        LocalDisk["Local File System"]
    end
    
    FS --> S3FS
    FS --> LocalFS
    S3FS --> S3
    LocalFS --> LocalDisk
```

**Object Storage Providers**:
`S3FS` supports multiple backends including HDFS, MinIO, AWS S3, Aliyun OSS, and Tencent Cloud COS. [pkg/fileservice/s3_fs.go:88-134]()

Sources: [pkg/fileservice/s3_fs.go:44-164](), [pkg/fileservice/local_fs.go:49-166]()

---

## Snapshot, PITR, and Backup

MatrixOne supports point-in-time recovery and snapshot management through the `SnapshotManager` initialized in the engine. For details, see [Snapshot, PITR, and Backup](#4.6).

**Key Components:**
- `snapshotMgr`: Manages cluster-wide snapshots. [pkg/vm/engine/disttae/engine.go:135-136]()
- `ccprTxnCache`: Cache for Point-In-Time Recovery (PITR) transactions. [pkg/vm/engine/disttae/engine.go:196-196]()

Sources: [pkg/vm/engine/disttae/engine.go:134-143](), [pkg/vm/engine/disttae/engine.go:195-197]()

---

# Page: Distributed Transaction Engine (disttae)

# Distributed Transaction Engine (disttae)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cnservice/distributed_tae.go](pkg/cnservice/distributed_tae.go)
- [pkg/common/morpc/buffer_pool.go](pkg/common/morpc/buffer_pool.go)
- [pkg/frontend/catalog_invalidation_test.go](pkg/frontend/catalog_invalidation_test.go)
- [pkg/frontend/test/engine_mock.go](pkg/frontend/test/engine_mock.go)
- [pkg/pb/shard/shard.pb.go](pkg/pb/shard/shard.pb.go)
- [pkg/txn/client/timestamp_waiter.go](pkg/txn/client/timestamp_waiter.go)
- [pkg/txn/client/timestamp_waiter_test.go](pkg/txn/client/timestamp_waiter_test.go)
- [pkg/util/status/logtail_client.go](pkg/util/status/logtail_client.go)
- [pkg/vm/engine/disttae/cache/catalog.go](pkg/vm/engine/disttae/cache/catalog.go)
- [pkg/vm/engine/disttae/cache/catalog_probe_test.go](pkg/vm/engine/disttae/cache/catalog_probe_test.go)
- [pkg/vm/engine/disttae/cache/catalog_test.go](pkg/vm/engine/disttae/cache/catalog_test.go)
- [pkg/vm/engine/disttae/cache/types.go](pkg/vm/engine/disttae/cache/types.go)
- [pkg/vm/engine/disttae/catalog_invalidation_test.go](pkg/vm/engine/disttae/catalog_invalidation_test.go)
- [pkg/vm/engine/disttae/db.go](pkg/vm/engine/disttae/db.go)
- [pkg/vm/engine/disttae/engine.go](pkg/vm/engine/disttae/engine.go)
- [pkg/vm/engine/disttae/logtail.go](pkg/vm/engine/disttae/logtail.go)
- [pkg/vm/engine/disttae/logtail_consumer.go](pkg/vm/engine/disttae/logtail_consumer.go)
- [pkg/vm/engine/disttae/logtail_consumer_test.go](pkg/vm/engine/disttae/logtail_consumer_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition.go](pkg/vm/engine/disttae/logtailreplay/partition.go)
- [pkg/vm/engine/disttae/tools.go](pkg/vm/engine/disttae/tools.go)
- [pkg/vm/engine/disttae/txn.go](pkg/vm/engine/disttae/txn.go)
- [pkg/vm/engine/disttae/txn_database.go](pkg/vm/engine/disttae/txn_database.go)
- [pkg/vm/engine/disttae/txn_table.go](pkg/vm/engine/disttae/txn_table.go)
- [pkg/vm/engine/disttae/txn_table_sharding_handle.go](pkg/vm/engine/disttae/txn_table_sharding_handle.go)
- [pkg/vm/engine/disttae/types.go](pkg/vm/engine/disttae/types.go)
- [pkg/vm/engine/disttae/util.go](pkg/vm/engine/disttae/util.go)
- [pkg/vm/engine/disttae/util_test.go](pkg/vm/engine/disttae/util_test.go)
- [pkg/vm/engine/test/disttae_engine_test.go](pkg/vm/engine/test/disttae_engine_test.go)
- [pkg/vm/engine/test/reader_test.go](pkg/vm/engine/test/reader_test.go)
- [pkg/vm/engine/test/testutil/disttae_engine.go](pkg/vm/engine/test/testutil/disttae_engine.go)
- [pkg/vm/engine/test/testutil/util.go](pkg/vm/engine/test/testutil/util.go)
- [pkg/vm/engine/test/workspace_test.go](pkg/vm/engine/test/workspace_test.go)
- [pkg/vm/engine/types.go](pkg/vm/engine/types.go)
- [proto/shard.proto](proto/shard.proto)

</details>



## Purpose and Scope

The Distributed Transaction Engine (disttae) is the storage engine implementation for MatrixOne's CN (Compute Node) layer. It provides distributed, transactional access to data stored in the TAE (Transactional Analytical Engine) on TN (Transaction Node) servers. The disttae engine maintains transaction workspaces on CN nodes, manages logtail subscriptions for data consistency, and coordinates with TN nodes for transaction commits.

For information about the underlying TAE database and checkpointing, see [Local TAE and Checkpointing](#4.2). For details on transaction management and MVCC in TN nodes, see [Transaction Processing and MVCC](#4.3).

**Sources:** [pkg/vm/engine/disttae/types.go:238-305](), [pkg/vm/engine/disttae/engine.go:60-172]()

---

## Architecture Overview

The disttae engine operates on CN nodes and serves as an abstraction layer between SQL execution and the distributed storage system. It manages transaction state locally while coordinating with TN nodes for commits.

**Diagram: Disttae Component Architecture**

```mermaid
graph TB
    subgraph "CN Node (Compute)"
        Engine["Engine<br/>(pkg/vm/engine/disttae/engine.go)"]
        Catalog["CatalogCache<br/>(pkg/vm/engine/disttae/cache)"]
        
        subgraph "Transaction Workspace (pkg/vm/engine/disttae/txn.go)"
            Txn["Transaction"]
            Writes["writes []Entry<br/>(INSERT/DELETE/ALTER)"]
            TxnOps["tableOps/databaseOps<br/>(operation chains)"]
        end
        
        subgraph "Table Access Layer"
            TxnDB["txnDatabase<br/>(txn_database.go)"]
            TxnTable["txnTable<br/>(txn_table.go)"]
        end
        
        subgraph "Partition State Management"
            PartitionMgr["partitions<br/>map[[2]uint64]*Partition"]
            PartState["PartitionState<br/>(logtailreplay/partition.go)"]
            Logtail["PushClient<br/>(logtail_consumer.go)"]
        end
    end
    
    subgraph "TN Node (Transaction)"
        TAE["TAE Database"]
        LogService["LogTail Service"]
    end
    
    Engine --> Catalog
    Engine --> Txn
    Engine --> PartitionMgr
    
    Txn --> Writes
    Txn --> TxnOps
    Txn --> TxnDB
    
    TxnDB --> TxnTable
    TxnTable --> PartState
    
    PartitionMgr --> PartState
    PartState --> Logtail
    
    Logtail -.subscribes.-> LogService
    Txn -.commits.-> TAE
```

**Sources:** [pkg/vm/engine/disttae/types.go:238-305](), [pkg/vm/engine/disttae/engine.go:62-172](), [pkg/vm/engine/disttae/txn_table.go:75-161]()

---

## Core Components

### Engine

The `Engine` struct is the top-level component that manages the disttae engine lifecycle and provides database-level operations.

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `catalog` | `atomic.Pointer[cache.CatalogCache]` | Cached catalog metadata loaded from TN |
| `partitions` | `map[[2]uint64]*logtailreplay.Partition` | Partition states indexed by [dbId, tableId] |
| `snapshotMgr` | `*SnapshotManager` | Manages snapshot partitions for historical queries |
| `fs` | `fileservice.FileService` | Shared file service for S3/local storage |
| `cli` | `client.TxnClient` | Transaction client for coordinating with TN |
| `config` | struct | Configuration including workspace thresholds |

**Configuration Parameters:**

| Parameter | Default | Code Source |
|-----------|---------|-------------|
| `commitWorkspaceThreshold` | 1 MB | [pkg/vm/engine/disttae/types.go:153]() |
| `writeWorkspaceThreshold` | 5 MB | [pkg/vm/engine/disttae/types.go:154]() |
| `extraWorkspaceThreshold` | 500 MB | [pkg/vm/engine/disttae/types.go:155]() |
| `insertEntryMaxCount` | 5000 | [pkg/vm/engine/disttae/types.go:156]() |
| `cnTransferTxnLifespanThreshold` | 5s | [pkg/vm/engine/disttae/types.go:159]() |

**Key Operations:**

- `New()`: Initializes the engine with file service, transaction client, and HAKeeper [pkg/vm/engine/disttae/engine.go:88-208]().
- `Database()`: Opens or retrieves a database handle.
- `Create()`: Creates a new database.
- `Delete()`: Drops a database.
- `GetRelationById()`: Resolves table by ID (used for FK lookups, partition tables).

**Sources:** [pkg/vm/engine/disttae/types.go:238-305](), [pkg/vm/engine/disttae/engine.go:62-172](), [pkg/vm/engine/disttae/types.go:140-156]()

---

### Transaction

The `Transaction` struct represents an active transaction on a CN node. It maintains a local workspace of uncommitted changes and coordinates with TN nodes for commits.

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `op` | `client.TxnOperator` | Transaction operator from txn client |
| `writes` | `[]Entry` | Ordered list of write operations (INSERT/DELETE/ALTER) |
| `workspaceSize` | `uint64` | Total size of workspace (in-memory + S3) |
| `tableOps` | `*tableOpsChain` | Tracks table CREATE/DROP operations |
| `databaseOps` | `*dbOpsChain` | Tracks database CREATE/DROP operations |
| `batchSelectList` | `map[*batch.Batch][]int64` | Filters for raw batches |

**Transaction Lifecycle:**

```mermaid
sequenceDiagram
    participant SQL as SQL Layer
    participant Txn as Transaction
    participant WS as Workspace (writes)
    participant FS as FileService
    participant TN as TN Node
    
    SQL->>Txn: StartStatement()
    
    loop For each DML
        SQL->>Txn: WriteBatch(typ, bat)
        Txn->>Txn: Generate rowids (if INSERT)
        Txn->>WS: Append Entry
        
        alt workspaceSize > writeThreshold
            Txn->>Txn: dumpBatchLocked()
            Txn->>FS: Write batches to S3
            Txn->>WS: Update entries with S3 file names
        end
    end
    
    SQL->>Txn: Commit()
    Txn->>Txn: genWriteReqs()
    Txn->>TN: Send PrecommitWriteCmd (OpPreCommit)
    TN-->>Txn: Commit response
```

**Sources:** [pkg/vm/engine/disttae/types.go:328-422](), [pkg/vm/engine/disttae/txn.go:87-142](), [pkg/vm/engine/disttae/tools.go:38-129]()

---

### Transaction Database (txnDatabase)

The `txnDatabase` struct represents an opened database within a transaction. It provides database-level operations and manages table access.

**Key Operations:**

- `Relation(name)`: Opens a table by name, checking txn cache first [pkg/vm/engine/disttae/txn_database.go:164-174]().
- `Relations()`: Lists all tables in the database using `catalog.MoTablesInDBQueryFormat` [pkg/vm/engine/disttae/txn_database.go:66-87]().
- `Delete(name)`: Drops a table by calling `deleteTable` [pkg/vm/engine/disttae/txn_database.go:184-187]().

**Sources:** [pkg/vm/engine/disttae/txn_database.go:44-162](), [pkg/vm/engine/disttae/txn_database.go:197-259]()

---

### Transaction Table (txnTable)

The `txnTable` struct implements the `engine.Relation` interface and provides table-level data access within a transaction.

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `Ranges()` | Returns block metadata for table scan (filters via expressions) [pkg/vm/engine/disttae/txn_table.go:636-822](). |
| `Rows()` | Counts visible rows (committed + uncommitted - deleted). |
| `Write()` | Delegates to `txn.WriteBatch()` for INSERT [pkg/vm/engine/disttae/txn_table.go:1629-1686](). |
| `Delete()` | Generates DELETE entries for row deletion [pkg/vm/engine/disttae/txn_table.go:1757-1903](). |
| `getPartitionState()` | Retrieves partition state for snapshot reads [pkg/vm/engine/disttae/txn_table.go:1781-1817](). |

**Sources:** [pkg/vm/engine/disttae/txn_table.go:75-161](), [pkg/vm/engine/disttae/txn_table.go:1054-1272]()

---

### Entry System

The `Entry` struct represents a single write operation (INSERT, DELETE, or ALTER) within a transaction workspace.

**Entry Structure:**

```go
type Entry struct {
    typ          int        // INSERT, DELETE, ALTER, SOFT_DELETE_OBJECT
    note         string     // Debug-friendly operation note
    tableName    string
    databaseName string
    tableId      uint64
    databaseId   uint64
    fileName     string     // S3 file path if dumped to storage
    bat          *batch.Batch
    tnStore      DNStore
}
```

**Entry Types:**

| Type | Value | Code Source |
|------|-------|-------------|
| `INSERT` | 0 | [pkg/vm/engine/disttae/types.go:73]() |
| `DELETE` | 1 | [pkg/vm/engine/disttae/types.go:74]() |
| `ALTER` | 2 | [pkg/vm/engine/disttae/types.go:75]() |
| `SOFT_DELETE_OBJECT` | 3 | [pkg/vm/engine/disttae/types.go:76]() |

**Sources:** [pkg/vm/engine/disttae/types.go:1007-1052](), [pkg/vm/engine/disttae/types.go:72-78]()

---

## Transaction Workspace Management

### WriteBatch Operation

The `WriteBatch()` method is the primary interface for writing data to a transaction. It handles both INSERT and DELETE operations.

**RowID Generation:**
For INSERT operations, disttae generates rowids locally on the CN node. If the batch contains `catalog.BlockMeta_BlockInfo`, it handles it as a metadata-only write for S3 objects [pkg/vm/engine/disttae/txn.go:278-292]().

**Sources:** [pkg/vm/engine/disttae/txn.go:231-318]()

---

### Workspace Dumping

When the transaction workspace exceeds configured thresholds, disttae dumps in-memory batches to S3 storage to free memory while preserving the writes for commit.

**Dump Process:**

1. **Check thresholds**: `dumpBatchLocked` is triggered if `workspaceSize` exceeds limits [pkg/vm/engine/disttae/txn.go:480-593]().
2. **S3 Writing**: Uses `colexec.CNS3DataWriter` to write batches to the configured file service [pkg/vm/engine/disttae/txn.go:633-668]().
3. **Metadata Update**: Replaces the data batch in the `Entry` with a metadata batch containing `ObjectStats` [pkg/vm/engine/disttae/txn.go:704-744]().

**Sources:** [pkg/vm/engine/disttae/txn.go:480-593](), [pkg/vm/engine/disttae/txn.go:595-756]()

---

## Partition State and Logtail

Disttae maintains partition states for each table to provide consistent snapshot reads. These states are updated via logtail subscriptions from TN nodes.

**Logtail Entry Processing:**

When a logtail entry arrives, the `PushClient` processes it via `consumeEntry()` [pkg/vm/engine/disttae/logtail_consumer.go:127-165]().

1. **Partition State Update**: `state.HandleLogtailEntry()` applies the entry to the partition state (Object entries or Row entries).
2. **Catalog Cache Update**: For system tables (mo_database, mo_tables, mo_columns), it updates the global `CatalogCache` [pkg/vm/engine/disttae/logtail.go:72-109]().

**Sources:** [pkg/vm/engine/disttae/logtail_consumer.go:127-165](), [pkg/vm/engine/disttae/logtail.go:31-109]()

---

## Summary Tables

### Key Code Entities

| System Name | Code Entity | File Path |
|-------------|-------------|-----------|
| Disttae Engine | `Engine` | [pkg/vm/engine/disttae/engine.go:112]() |
| Transaction Workspace | `Transaction` | [pkg/vm/engine/disttae/types.go:328]() |
| Table Handle | `txnTable` | [pkg/vm/engine/disttae/txn_table.go:151]() |
| Write Entry | `Entry` | [pkg/vm/engine/disttae/types.go:1007]() |
| Logtail Consumer | `PushClient` | [pkg/vm/engine/disttae/logtail_consumer.go:127]() |

### Transaction Commit Protocol

1. **genWriteReqs**: Converts workspace `Entry` list to `api.PrecommitWriteCmd` [pkg/vm/engine/disttae/tools.go:38-85]().
2. **toPBEntry**: Serializes `Entry` to protobuf format for RPC [pkg/vm/engine/disttae/tools.go:140-204]().
3. **RPC Dispatch**: Sends `OpPreCommit` requests to all relevant TN shards [pkg/vm/engine/disttae/tools.go:106-127]().

**Sources:** [pkg/vm/engine/disttae/tools.go:38-204]()

---

# Page: Local TAE and Checkpointing

# Local TAE and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/pb/api/api.go](pkg/pb/api/api.go)
- [pkg/pb/api/api.pb.go](pkg/pb/api/api.pb.go)
- [pkg/sql/plan/function/ctl/cmd_disk_cleaner.go](pkg/sql/plan/function/ctl/cmd_disk_cleaner.go)
- [pkg/vm/engine/cmd_util/type.go](pkg/vm/engine/cmd_util/type.go)
- [pkg/vm/engine/disttae/merge.go](pkg/vm/engine/disttae/merge.go)
- [pkg/vm/engine/tae/catalog/base.go](pkg/vm/engine/tae/catalog/base.go)
- [pkg/vm/engine/tae/catalog/catalog.go](pkg/vm/engine/tae/catalog/catalog.go)
- [pkg/vm/engine/tae/catalog/database.go](pkg/vm/engine/tae/catalog/database.go)
- [pkg/vm/engine/tae/catalog/idalloc.go](pkg/vm/engine/tae/catalog/idalloc.go)
- [pkg/vm/engine/tae/catalog/object.go](pkg/vm/engine/tae/catalog/object.go)
- [pkg/vm/engine/tae/catalog/object_list.go](pkg/vm/engine/tae/catalog/object_list.go)
- [pkg/vm/engine/tae/catalog/object_list_allocation_test.go](pkg/vm/engine/tae/catalog/object_list_allocation_test.go)
- [pkg/vm/engine/tae/catalog/object_list_order_test.go](pkg/vm/engine/tae/catalog/object_list_order_test.go)
- [pkg/vm/engine/tae/catalog/schema.go](pkg/vm/engine/tae/catalog/schema.go)
- [pkg/vm/engine/tae/catalog/table.go](pkg/vm/engine/tae/catalog/table.go)
- [pkg/vm/engine/tae/catalog/table_test.go](pkg/vm/engine/tae/catalog/table_test.go)
- [pkg/vm/engine/tae/common/seqnum.go](pkg/vm/engine/tae/common/seqnum.go)
- [pkg/vm/engine/tae/common/stats.go](pkg/vm/engine/tae/common/stats.go)
- [pkg/vm/engine/tae/db/checkpoint/entry.go](pkg/vm/engine/tae/db/checkpoint/entry.go)
- [pkg/vm/engine/tae/db/checkpoint/info.go](pkg/vm/engine/tae/db/checkpoint/info.go)
- [pkg/vm/engine/tae/db/checkpoint/replay.go](pkg/vm/engine/tae/db/checkpoint/replay.go)
- [pkg/vm/engine/tae/db/checkpoint/runner.go](pkg/vm/engine/tae/db/checkpoint/runner.go)
- [pkg/vm/engine/tae/db/checkpoint/runner_test.go](pkg/vm/engine/tae/db/checkpoint/runner_test.go)
- [pkg/vm/engine/tae/db/checkpoint/store.go](pkg/vm/engine/tae/db/checkpoint/store.go)
- [pkg/vm/engine/tae/db/checkpoint/testutils.go](pkg/vm/engine/tae/db/checkpoint/testutils.go)
- [pkg/vm/engine/tae/db/checkpoint/types.go](pkg/vm/engine/tae/db/checkpoint/types.go)
- [pkg/vm/engine/tae/db/db.go](pkg/vm/engine/tae/db/db.go)
- [pkg/vm/engine/tae/db/gc/v3/check.go](pkg/vm/engine/tae/db/gc/v3/check.go)
- [pkg/vm/engine/tae/db/gc/v3/checkpoint.go](pkg/vm/engine/tae/db/gc/v3/checkpoint.go)
- [pkg/vm/engine/tae/db/gc/v3/cleaner_test.go](pkg/vm/engine/tae/db/gc/v3/cleaner_test.go)
- [pkg/vm/engine/tae/db/gc/v3/diskcleaner.go](pkg/vm/engine/tae/db/gc/v3/diskcleaner.go)
- [pkg/vm/engine/tae/db/gc/v3/exec_v1.go](pkg/vm/engine/tae/db/gc/v3/exec_v1.go)
- [pkg/vm/engine/tae/db/gc/v3/mock_cleaner.go](pkg/vm/engine/tae/db/gc/v3/mock_cleaner.go)
- [pkg/vm/engine/tae/db/gc/v3/types.go](pkg/vm/engine/tae/db/gc/v3/types.go)
- [pkg/vm/engine/tae/db/gc/v3/util.go](pkg/vm/engine/tae/db/gc/v3/util.go)
- [pkg/vm/engine/tae/db/gc/v3/window.go](pkg/vm/engine/tae/db/gc/v3/window.go)
- [pkg/vm/engine/tae/db/gc/v3/window_test.go](pkg/vm/engine/tae/db/gc/v3/window_test.go)
- [pkg/vm/engine/tae/db/merge/executor.go](pkg/vm/engine/tae/db/merge/executor.go)
- [pkg/vm/engine/tae/db/merge/utils.go](pkg/vm/engine/tae/db/merge/utils.go)
- [pkg/vm/engine/tae/db/merge/utils_test.go](pkg/vm/engine/tae/db/merge/utils_test.go)
- [pkg/vm/engine/tae/db/open.go](pkg/vm/engine/tae/db/open.go)
- [pkg/vm/engine/tae/db/scannerop.go](pkg/vm/engine/tae/db/scannerop.go)
- [pkg/vm/engine/tae/db/scheduler.go](pkg/vm/engine/tae/db/scheduler.go)
- [pkg/vm/engine/tae/db/test/catalog_test.go](pkg/vm/engine/tae/db/test/catalog_test.go)
- [pkg/vm/engine/tae/db/test/db_test.go](pkg/vm/engine/tae/db/test/db_test.go)
- [pkg/vm/engine/tae/db/test/replay_test.go](pkg/vm/engine/tae/db/test/replay_test.go)
- [pkg/vm/engine/tae/db/testutil/engine.go](pkg/vm/engine/tae/db/testutil/engine.go)
- [pkg/vm/engine/tae/db/testutil/funcs.go](pkg/vm/engine/tae/db/testutil/funcs.go)
- [pkg/vm/engine/tae/iface/data/object.go](pkg/vm/engine/tae/iface/data/object.go)
- [pkg/vm/engine/tae/logtail/handle.go](pkg/vm/engine/tae/logtail/handle.go)
- [pkg/vm/engine/tae/logtail/snapshot.go](pkg/vm/engine/tae/logtail/snapshot.go)
- [pkg/vm/engine/tae/logtail/snapshot_test.go](pkg/vm/engine/tae/logtail/snapshot_test.go)
- [pkg/vm/engine/tae/logtail/txn_handle.go](pkg/vm/engine/tae/logtail/txn_handle.go)
- [pkg/vm/engine/tae/logtail/utils.go](pkg/vm/engine/tae/logtail/utils.go)
- [pkg/vm/engine/tae/mergesort/merger.go](pkg/vm/engine/tae/mergesort/merger.go)
- [pkg/vm/engine/tae/mergesort/reshaper.go](pkg/vm/engine/tae/mergesort/reshaper.go)
- [pkg/vm/engine/tae/mergesort/task.go](pkg/vm/engine/tae/mergesort/task.go)
- [pkg/vm/engine/tae/model/pages.go](pkg/vm/engine/tae/model/pages.go)
- [pkg/vm/engine/tae/model/pages_test.go](pkg/vm/engine/tae/model/pages_test.go)
- [pkg/vm/engine/tae/model/transfer_test.go](pkg/vm/engine/tae/model/transfer_test.go)
- [pkg/vm/engine/tae/rpc/handle_debug.go](pkg/vm/engine/tae/rpc/handle_debug.go)
- [pkg/vm/engine/tae/rpc/inspect.go](pkg/vm/engine/tae/rpc/inspect.go)
- [pkg/vm/engine/tae/tables/aobj.go](pkg/vm/engine/tae/tables/aobj.go)
- [pkg/vm/engine/tae/tables/appender.go](pkg/vm/engine/tae/tables/appender.go)
- [pkg/vm/engine/tae/tables/base.go](pkg/vm/engine/tae/tables/base.go)
- [pkg/vm/engine/tae/tables/jobs/flushTableTail.go](pkg/vm/engine/tae/tables/jobs/flushTableTail.go)
- [pkg/vm/engine/tae/tables/jobs/flushobj.go](pkg/vm/engine/tae/tables/jobs/flushobj.go)
- [pkg/vm/engine/tae/tables/jobs/mergeobjects.go](pkg/vm/engine/tae/tables/jobs/mergeobjects.go)
- [pkg/vm/engine/tae/tables/mnode.go](pkg/vm/engine/tae/tables/mnode.go)
- [pkg/vm/engine/tae/tables/obj.go](pkg/vm/engine/tae/tables/obj.go)
- [pkg/vm/engine/tae/tables/pnode.go](pkg/vm/engine/tae/tables/pnode.go)
- [pkg/vm/engine/tae/tables/txnentries/flushTableTail.go](pkg/vm/engine/tae/tables/txnentries/flushTableTail.go)
- [pkg/vm/engine/tae/tables/txnentries/mergeobjects.go](pkg/vm/engine/tae/tables/txnentries/mergeobjects.go)
- [pkg/vm/engine/tae/tables/types.go](pkg/vm/engine/tae/tables/types.go)
- [pkg/vm/engine/tae/tables/updates/append.go](pkg/vm/engine/tae/tables/updates/append.go)
- [pkg/vm/engine/tae/tables/updates/mvcc.go](pkg/vm/engine/tae/tables/updates/mvcc.go)
- [pkg/vm/engine/tae/tables/updates/mvcc_test.go](pkg/vm/engine/tae/tables/updates/mvcc_test.go)
- [pkg/vm/engine/tae/tables/utils.go](pkg/vm/engine/tae/tables/utils.go)
- [pkg/vm/engine/tae/tasks/base.go](pkg/vm/engine/tae/tasks/base.go)
- [pkg/vm/engine/tae/tasks/base_test.go](pkg/vm/engine/tae/tasks/base_test.go)
- [pkg/vm/engine/tae/tasks/scheduler.go](pkg/vm/engine/tae/tasks/scheduler.go)
- [pkg/vm/engine/tae/tasks/types.go](pkg/vm/engine/tae/tasks/types.go)
- [pkg/vm/engine/tae/txn/txnbase/mvccnode.go](pkg/vm/engine/tae/txn/txnbase/mvccnode.go)
- [pkg/vm/engine/tae/txn/txnbase/mvccslice.go](pkg/vm/engine/tae/txn/txnbase/mvccslice.go)
- [pkg/vm/engine/tae/txn/txnimpl/table_space.go](pkg/vm/engine/tae/txn/txnimpl/table_space.go)
- [pkg/vm/engine/test/txn_table_starcount_test.go](pkg/vm/engine/test/txn_table_starcount_test.go)
- [proto/api.proto](proto/api.proto)
- [test/distributed/cases/dml/checkpoint/checkpoint.result](test/distributed/cases/dml/checkpoint/checkpoint.result)
- [test/distributed/cases/dml/checkpoint/checkpoint.test](test/distributed/cases/dml/checkpoint/checkpoint.test)
- [test/distributed/cases/util/check.result](test/distributed/cases/util/check.result)
- [test/distributed/cases/util/check.sql](test/distributed/cases/util/check.sql)

</details>



## Purpose and Scope

This document describes the Transaction Append Engine (TAE) that runs on the TN (Transaction Node) and its checkpointing mechanism. The Local TAE is responsible for managing persistent storage, transactions, and the catalog on the TN side. Checkpointing creates consistent snapshots of the system state to enable recovery, logtail propagation, and garbage collection.

For information about distributed transactions and CN-side storage, see [Distributed Transaction Engine (disttae)](#4.1). For logtail consumption on CN nodes, see [Logtail Replay and Partition State](#4.4). For file service abstractions, see [File Service and Storage Abstraction](#4.5).

## TAE Database Overview

The Local TAE is a transactional storage engine that manages all persistent data on the Transaction Node. It provides ACID guarantees through MVCC (Multi-Version Concurrency Control) and maintains a catalog of all databases, tables, and objects in the system.

```mermaid
graph TB
    subgraph "TAE Database Structure (pkg/vm/engine/tae/db/db.go)"
        DB["DB struct"]
        Catalog["catalog.Catalog"]
        TxnMgr["txnbase.TxnManager"]
        WAL["wal.Store"]
        Runtime["dbutils.Runtime"]
        Controller["Controller"]
    end
    
    subgraph "Checkpoint System (pkg/vm/engine/tae/db/checkpoint)"
        CKPRunner["runner (checkpoint.Runner)"]
        Flusher["Flusher"]
        CKPExecutor["checkpointExecutor"]
    end
    
    subgraph "Background Jobs"
        LogtailMgr["logtail.Manager"]
        MergeScheduler["merge.MergeScheduler"]
        DiskCleaner["gc.DiskCleaner"]
        CronJobs["tasks.CancelableJobs"]
    end
    
    DB --> Catalog
    DB --> TxnMgr
    DB --> WAL
    DB --> Runtime
    DB --> Controller
    DB --> CKPRunner
    DB --> Flusher
    DB --> LogtailMgr
    DB --> MergeScheduler
    DB --> DiskCleaner
    DB --> CronJobs
    
    CKPRunner --> CKPExecutor
    CKPRunner --> Catalog
    CKPRunner --> LogtailMgr
    CKPRunner --> WAL
```
**Sources:** [pkg/vm/engine/tae/db/db.go:86-119](), [pkg/vm/engine/tae/db/open.go:100-173]()

### Core Components

The `DB` struct is the main entry point for the Local TAE:

| Component | Type | Purpose |
|-----------|------|---------|
| `Catalog` | `*catalog.Catalog` | Manages metadata for databases, tables, and objects. [pkg/vm/engine/tae/catalog/catalog.go:51-64]() |
| `TxnMgr` | `*txnbase.TxnManager` | Coordinates transaction lifecycle and MVCC. |
| `Wal` | `wal.Store` | Write-ahead log for durability. |
| `BGCheckpointRunner` | `checkpoint.Runner` | Creates and manages checkpoints. [pkg/vm/engine/tae/db/checkpoint/runner.go:197-225]() |
| `BGFlusher` | `checkpoint.Flusher` | Flushes dirty blocks to storage. |
| `LogtailMgr` | `*logtail.Manager` | Generates change streams for CN nodes. [pkg/vm/engine/tae/logtail/handle.go:99]() |
| `Runtime` | `*dbutils.Runtime` | Shared resources (scheduler, file services, pools). [pkg/vm/engine/tae/db/open.go:140-149]() |
| `Controller` | `*Controller` | Orchestrates DB startup, replay, and mode switching. |

**Sources:** [pkg/vm/engine/tae/db/db.go:86-119](), [pkg/vm/engine/tae/db/open.go:100-173]()

### Database Initialization

The TAE database is opened through the `Open()` function in `pkg/vm/engine/tae/db/open.go`, which initializes the WAL, scheduler, and catalog before handing control to the `Controller` for assembly.

```mermaid
graph TB
    Start["Open() (pkg/vm/engine/tae/db/open.go:61)"]
    Lock["createDBLock()"]
    OpenWAL["wal.NewLogserviceHandle() / NewLocalHandle()"]
    CreateScheduler["newTaskScheduler()"]
    OpenCatalog["catalog.OpenCatalog()"]
    Assemble["Controller.AssembleDB()"]
    
    Start --> Lock
    Lock --> OpenWAL
    OpenWAL --> CreateScheduler
    CreateScheduler --> OpenCatalog
    OpenCatalog --> Assemble
    
    subgraph "AssembleDB Process"
        ReplayMode{"TxnMode?"}
        WriteMode["Start Write Mode"]
        ReplayCheckpoints["checkpoint.CkpReplayer.ReadCkpFiles()"]
        ReplayWAL["WAL.Replay()"]
        StartServices["Controller.Start()"]
    end
    
    Assemble --> ReplayMode
    ReplayMode -->|DBTxnMode_Write| WriteMode
    ReplayMode -->|DBTxnMode_Replay| ReplayCheckpoints
    WriteMode --> ReplayCheckpoints
    ReplayCheckpoints --> ReplayWAL
    ReplayWAL --> StartServices
```
**Sources:** [pkg/vm/engine/tae/db/open.go:61-173](), [pkg/vm/engine/tae/db/checkpoint/replay.go:57-69]()

## Checkpoint System Architecture

The checkpoint system creates consistent snapshots of the catalog and data. It allows the TN to truncate the WAL and provides a starting point for recovery.

### Checkpoint Types

Checkpoint entries are defined in `pkg/vm/engine/tae/db/checkpoint/entry.go`.

| Type | EntryType | Description |
|------|-----------|-------------|
| Incremental | `ET_Incremental` | Captures changes in a time range `[start, end]`. [pkg/vm/engine/tae/db/checkpoint/types.go:43]() |
| Global | `ET_Global` | Full snapshot at a single timestamp, includes entire catalog. [pkg/vm/engine/tae/db/checkpoint/types.go:44]() |
| Backup | `ET_Backup` | Special checkpoint for backup operations. [pkg/vm/engine/tae/db/checkpoint/types.go:45]() |
| Compacted | `ET_Compacted` | Result of merging multiple incremental checkpoints. [pkg/vm/engine/tae/db/checkpoint/types.go:46]() |

**Sources:** [pkg/vm/engine/tae/db/checkpoint/types.go:42-63](), [pkg/vm/engine/tae/db/checkpoint/entry.go:60-82]()

### Checkpoint Runner and Executor

The `runner` (defined in `pkg/vm/engine/tae/db/checkpoint/runner.go`) organizes all checkpoint-related behaviors. It periodically collects dirty blocks and tests whether a new checkpoint can be created.

```mermaid
graph TB
    subgraph "runner (pkg/vm/engine/tae/db/checkpoint/runner.go)"
        RunnerStruct["runner struct"]
        Source["logtail.Collector"]
        Store["runnerStore"]
        Executor["checkpointExecutor"]
    end
    
    subgraph "Workflow"
        Policy["Policy Check (time/count)"]
        Flush["Flush Dirty Blocks"]
        Collect["Collect Dirty Tree"]
        Persist["Persist to S3"]
    end
    
    RunnerStruct --> Source
    RunnerStruct --> Store
    RunnerStruct --> Executor
    
    Executor --> Policy
    Policy -->|Trigger| Flush
    Flush --> Collect
    Collect --> Persist
```
**Sources:** [pkg/vm/engine/tae/db/checkpoint/runner.go:118-197](), [pkg/vm/engine/tae/db/checkpoint/runner.go:198-225]()

### Dirty Block Collection

The TAE maintains a `DirtyTree` via the `logtail.Collector`. For each transaction, it tracks which blocks were modified. When a checkpoint is generated, the runner merges these dirty trees to identify all blocks that must be flushed to remote storage.

**Sources:** [pkg/vm/engine/tae/db/checkpoint/runner.go:128-166]()

## Logtail Generation

The TN provides a logtail to CN nodes to keep their in-memory state consistent. The `logtail.Manager` and `logtail.TableLogtailRespBuilder` are the primary entities involved.

### SyncLogTail Workflow

When a CN requests a logtail via `HandleSyncLogTailReq`:
1. The `CheckpointClient` collects relevant checkpoints in the requested range `[start, end]`. [pkg/vm/engine/tae/logtail/handle.go:141]()
2. If the data is already checkpointed, the `CkpLocation` is returned. [pkg/vm/engine/tae/logtail/handle.go:147-150]()
3. Otherwise, the `TableLogtailRespBuilder` visits the `LogtailManager` to collect uncheckpointed transaction entries. [pkg/vm/engine/tae/logtail/handle.go:154-161]()

**Sources:** [pkg/vm/engine/tae/logtail/handle.go:96-181](), [pkg/vm/engine/tae/logtail/handle.go:18-68]()

## WAL Management and Recovery

The Write-Ahead Log (WAL) ensures durability for transactions that have not yet been checkpointed. MatrixOne uses a `LogserviceHandle` or `LocalHandle` to manage the WAL.

### Recovery Sequence

During `Open()`, the TAE recovers state in three phases:
1. **Checkpoint Replay**: `CkpReplayer` reads the latest Global Checkpoint and subsequent Incremental Checkpoints. [pkg/vm/engine/tae/db/checkpoint/replay.go:76-238]()
2. **Catalog Reconstruction**: Replays system tables (`mo_database`, `mo_tables`, `mo_columns`) and then user table metadata. [pkg/vm/engine/tae/db/checkpoint/replay.go:240-285]()
3. **WAL Replay**: Replays transaction logs from the WAL starting from the `ckpLSN` stored in the last checkpoint.

**Sources:** [pkg/vm/engine/tae/db/checkpoint/runner.go:187-197](), [pkg/vm/engine/tae/db/checkpoint/replay.go:76-238]()

### WAL Truncation

The `runner` calculates a `truncateLSN` during checkpointing. Once a checkpoint is persisted and the data is safe in object storage, the `DiskCleaner` or WAL driver can truncate logs up to that LSN.

**Sources:** [pkg/vm/engine/tae/db/checkpoint/runner.go:59-73](), [pkg/vm/engine/tae/db/checkpoint/entry.go:311-316]()

## Implementation Details: Tables and Objects

Data in TAE is organized into `TableEntry`, `ObjectEntry`, and `Block`. 

### Object Persistence

Objects transition from "Appendable" (in-memory/local) to "Non-Appendable" (persisted to S3). The `flushTableTailTask` handles the transition of appendable objects (AObjects) to persisted objects.

| Function | Description |
|-----------|-------------|
| `NewFlushTableTailTask` | Creates a task to merge and flush AObjects and tombstones. [pkg/vm/engine/tae/tables/jobs/flushTableTail.go:137]() |
| `OnApplyAppend` | Listener that updates table row counts when data is appended. [pkg/vm/engine/tae/tables/base.go:82-93]() |
| `loadPersistedMVCC` | Loads `commitTS` and `abort` vectors from persisted object metadata. [pkg/vm/engine/tae/tables/base.go:184-228]() |

**Sources:** [pkg/vm/engine/tae/tables/base.go:49-75](), [pkg/vm/engine/tae/tables/jobs/flushTableTail.go:137-203]()

### Catalog Metadata

The `catalog.Catalog` maintains the hierarchy:
- `Catalog` -> `DBEntry` -> `TableEntry` -> `ObjectEntry`.

```mermaid
graph LR
    subgraph "Catalog Hierarchy (pkg/vm/engine/tae/catalog)"
        C["Catalog struct"]
        DBE["DBEntry struct"]
        TE["TableEntry struct"]
        OE["ObjectEntry struct"]
    end
    
    C --> DBE
    DBE --> TE
    TE --> OE
```
**Sources:** [pkg/vm/engine/tae/catalog/catalog.go:51-64](), [pkg/vm/engine/tae/catalog/table.go:49-72]()

## Key Functions and Classes

| Entity | File Path | Description |
|--------|-----------|-------------|
| `runner` | `pkg/vm/engine/tae/db/checkpoint/runner.go` | Manages the lifecycle of all checkpoints. |
| `CheckpointEntry` | `pkg/vm/engine/tae/db/checkpoint/entry.go` | Represents a single checkpoint unit (Global/Incremental). |
| `CkpReplayer` | `pkg/vm/engine/tae/db/checkpoint/replay.go` | Logic for reading checkpoints from S3 during recovery. |
| `AppendMVCCHandle` | `pkg/vm/engine/tae/tables/updates/mvcc.go` | Manages MVCC for append operations on objects. |
| `TableLogtailRespBuilder` | `pkg/vm/engine/tae/logtail/handle.go` | Builds the response for logtail pull requests. |
| `flushTableTailTask` | `pkg/vm/engine/tae/tables/jobs/flushTableTail.go` | Background task to flush tail data to S3. |

**Sources:** [pkg/vm/engine/tae/db/checkpoint/runner.go:197](), [pkg/vm/engine/tae/db/checkpoint/entry.go:60](), [pkg/vm/engine/tae/tables/updates/mvcc.go:50](), [pkg/vm/engine/tae/logtail/handle.go:183]()

---

# Page: Transaction Processing and MVCC

# Transaction Processing and MVCC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/Foundationdb-license](LICENSES/Foundationdb-license)
- [pkg/container/types/packer.go](pkg/container/types/packer.go)
- [pkg/container/types/packer_test.go](pkg/container/types/packer_test.go)
- [pkg/container/types/tuple.go](pkg/container/types/tuple.go)
- [pkg/container/types/tuple_test.go](pkg/container/types/tuple_test.go)
- [pkg/container/vector/pSpoolTools.go](pkg/container/vector/pSpoolTools.go)
- [pkg/lockservice/btree_storage.go](pkg/lockservice/btree_storage.go)
- [pkg/lockservice/lock.go](pkg/lockservice/lock.go)
- [pkg/lockservice/lock_table_allocator.go](pkg/lockservice/lock_table_allocator.go)
- [pkg/lockservice/lock_table_allocator_test.go](pkg/lockservice/lock_table_allocator_test.go)
- [pkg/lockservice/lock_table_keeper.go](pkg/lockservice/lock_table_keeper.go)
- [pkg/lockservice/lock_table_keeper_test.go](pkg/lockservice/lock_table_keeper_test.go)
- [pkg/lockservice/lock_table_local.go](pkg/lockservice/lock_table_local.go)
- [pkg/lockservice/lock_table_local_test.go](pkg/lockservice/lock_table_local_test.go)
- [pkg/lockservice/lock_table_remote.go](pkg/lockservice/lock_table_remote.go)
- [pkg/lockservice/lock_table_remote_test.go](pkg/lockservice/lock_table_remote_test.go)
- [pkg/lockservice/lock_test.go](pkg/lockservice/lock_test.go)
- [pkg/lockservice/log.go](pkg/lockservice/log.go)
- [pkg/lockservice/rpc.go](pkg/lockservice/rpc.go)
- [pkg/lockservice/rpc_test.go](pkg/lockservice/rpc_test.go)
- [pkg/lockservice/service.go](pkg/lockservice/service.go)
- [pkg/lockservice/service_remote.go](pkg/lockservice/service_remote.go)
- [pkg/lockservice/service_remote_test.go](pkg/lockservice/service_remote_test.go)
- [pkg/lockservice/service_test.go](pkg/lockservice/service_test.go)
- [pkg/lockservice/storage_test.go](pkg/lockservice/storage_test.go)
- [pkg/lockservice/txn.go](pkg/lockservice/txn.go)
- [pkg/lockservice/txn_test.go](pkg/lockservice/txn_test.go)
- [pkg/lockservice/types.go](pkg/lockservice/types.go)
- [pkg/lockservice/waiter.go](pkg/lockservice/waiter.go)
- [pkg/lockservice/waiter_events.go](pkg/lockservice/waiter_events.go)
- [pkg/lockservice/waiter_queue.go](pkg/lockservice/waiter_queue.go)
- [pkg/lockservice/waiter_queue_test.go](pkg/lockservice/waiter_queue_test.go)
- [pkg/lockservice/waiter_test.go](pkg/lockservice/waiter_test.go)
- [pkg/pb/lock/lock.go](pkg/pb/lock/lock.go)
- [pkg/pb/lock/lock.pb.go](pkg/pb/lock/lock.pb.go)
- [pkg/pb/txn/txn.go](pkg/pb/txn/txn.go)
- [pkg/pb/txn/txn.pb.go](pkg/pb/txn/txn.pb.go)
- [pkg/pb/txn/txn_test.go](pkg/pb/txn/txn_test.go)
- [pkg/sql/colexec/evalExpressionMemory.go](pkg/sql/colexec/evalExpressionMemory.go)
- [pkg/sql/colexec/hashbuild/expression_memory.go](pkg/sql/colexec/hashbuild/expression_memory.go)
- [pkg/sql/compile/fuzzyCheck.go](pkg/sql/compile/fuzzyCheck.go)
- [pkg/sql/plan/function/func_builtin_serial.go](pkg/sql/plan/function/func_builtin_serial.go)
- [pkg/sql/util/composite_primary_key_util_test.go](pkg/sql/util/composite_primary_key_util_test.go)
- [pkg/tnservice/replica.go](pkg/tnservice/replica.go)
- [pkg/tnservice/replica_test.go](pkg/tnservice/replica_test.go)
- [pkg/tnservice/store_rpc_handler.go](pkg/tnservice/store_rpc_handler.go)
- [pkg/tnservice/store_rpc_handler_test.go](pkg/tnservice/store_rpc_handler_test.go)
- [pkg/tnservice/store_test.go](pkg/tnservice/store_test.go)
- [pkg/txn/service/service.go](pkg/txn/service/service.go)
- [pkg/txn/service/service_cn_handler.go](pkg/txn/service/service_cn_handler.go)
- [pkg/txn/service/service_cn_handler_test.go](pkg/txn/service/service_cn_handler_test.go)
- [pkg/txn/service/service_test.go](pkg/txn/service/service_test.go)
- [pkg/txn/service/service_testutil.go](pkg/txn/service/service_testutil.go)
- [pkg/txn/storage/mem/kv_txn_storage.go](pkg/txn/storage/mem/kv_txn_storage.go)
- [pkg/txn/storage/mem/kv_txn_storage_test.go](pkg/txn/storage/mem/kv_txn_storage_test.go)
- [pkg/txn/storage/tae/storage.go](pkg/txn/storage/tae/storage.go)
- [pkg/txn/storage/tae/storage_lifecycle_test.go](pkg/txn/storage/tae/storage_lifecycle_test.go)
- [pkg/txn/storage/types.go](pkg/txn/storage/types.go)
- [pkg/txn/util/log.go](pkg/txn/util/log.go)
- [pkg/vm/engine/tae/iface/handle/relation.go](pkg/vm/engine/tae/iface/handle/relation.go)
- [pkg/vm/engine/tae/iface/txnif/consts.go](pkg/vm/engine/tae/iface/txnif/consts.go)
- [pkg/vm/engine/tae/iface/txnif/types.go](pkg/vm/engine/tae/iface/txnif/types.go)
- [pkg/vm/engine/tae/rpc/base_test.go](pkg/vm/engine/tae/rpc/base_test.go)
- [pkg/vm/engine/tae/rpc/handle.go](pkg/vm/engine/tae/rpc/handle.go)
- [pkg/vm/engine/tae/rpc/handle_test.go](pkg/vm/engine/tae/rpc/handle_test.go)
- [pkg/vm/engine/tae/rpc/rpc_test.go](pkg/vm/engine/tae/rpc/rpc_test.go)
- [pkg/vm/engine/tae/txn/txnbase/handle.go](pkg/vm/engine/tae/txn/txnbase/handle.go)
- [pkg/vm/engine/tae/txn/txnbase/impl.go](pkg/vm/engine/tae/txn/txnbase/impl.go)
- [pkg/vm/engine/tae/txn/txnbase/store.go](pkg/vm/engine/tae/txn/txnbase/store.go)
- [pkg/vm/engine/tae/txn/txnbase/txn.go](pkg/vm/engine/tae/txn/txnbase/txn.go)
- [pkg/vm/engine/tae/txn/txnbase/txnctx.go](pkg/vm/engine/tae/txn/txnbase/txnctx.go)
- [pkg/vm/engine/tae/txn/txnbase/txnmgr.go](pkg/vm/engine/tae/txn/txnbase/txnmgr.go)
- [pkg/vm/engine/tae/txn/txnimpl/relation.go](pkg/vm/engine/tae/txn/txnimpl/relation.go)
- [pkg/vm/engine/tae/txn/txnimpl/store.go](pkg/vm/engine/tae/txn/txnimpl/store.go)
- [pkg/vm/engine/tae/txn/txnimpl/table.go](pkg/vm/engine/tae/txn/txnimpl/table.go)
- [pkg/vm/engine/tae/txn/txnimpl/txndb.go](pkg/vm/engine/tae/txn/txnimpl/txndb.go)
- [pkg/vm/engine/test/testutil/tae_engine.go](pkg/vm/engine/test/testutil/tae_engine.go)
- [proto/lock.proto](proto/lock.proto)
- [proto/txn.proto](proto/txn.proto)
- [test/distributed/cases/dml/insert/insert_duplicate.result](test/distributed/cases/dml/insert/insert_duplicate.result)
- [test/distributed/cases/dml/insert/insert_duplicate.sql](test/distributed/cases/dml/insert/insert_duplicate.sql)
- [test/distributed/cases/pessimistic_transaction/atomicity.result](test/distributed/cases/pessimistic_transaction/atomicity.result)
- [test/distributed/cases/pessimistic_transaction/atomicity.sql](test/distributed/cases/pessimistic_transaction/atomicity.sql)
- [test/distributed/cases/pessimistic_transaction/isolation.result](test/distributed/cases/pessimistic_transaction/isolation.result)
- [test/distributed/cases/pessimistic_transaction/isolation.sql](test/distributed/cases/pessimistic_transaction/isolation.sql)
- [test/distributed/cases/pessimistic_transaction/transaction_enhance.result](test/distributed/cases/pessimistic_transaction/transaction_enhance.result)
- [test/distributed/cases/pessimistic_transaction/transaction_enhance.sql](test/distributed/cases/pessimistic_transaction/transaction_enhance.sql)
- [test/distributed/cases/pessimistic_transaction/ww_conflict.result](test/distributed/cases/pessimistic_transaction/ww_conflict.result)
- [test/distributed/cases/pessimistic_transaction/ww_conflict.sql](test/distributed/cases/pessimistic_transaction/ww_conflict.sql)

</details>



## Purpose and Scope

This document describes the transaction processing system and Multi-Version Concurrency Control (MVCC) implementation in MatrixOne's TAE (Transactional Analytics Engine). It covers transaction lifecycle management, timestamp-based visibility, append operations, conflict detection, and commit protocols.

For information about the distributed transaction engine on CN nodes, see [Distributed Transaction Engine (disttae)](#4.1). For details on logtail replay and partition state, see [Logtail Replay and Partition State](#4.4). For checkpoint and recovery mechanisms, see [Local TAE and Checkpointing](#4.2).

## Transaction Lifecycle and State Management

### Transaction States

Transactions in TAE progress through well-defined states managed by the `TxnManager`. The state machine differs between 1PC (one-phase commit) and 2PC (two-phase commit) protocols.

```mermaid
stateDiagram-v2
    [*] --> Active: StartTxn
    Active --> Preparing: Commit/Prepare
    Active --> Rollbacking: Rollback
    
    Preparing --> Prepared: 2PC
    Preparing --> Committing: 1PC
    Preparing --> Rollbacking: Error
    
    Prepared --> CommittingFinished: 2PC Commit
    Prepared --> Rollbacking: 2PC Rollback
    
    Committing --> Committed: Apply
    CommittingFinished --> Committed: Apply
    Rollbacking --> Rollbacked: Apply
    
    Committed --> [*]
    Rollbacked --> [*]
```

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txn.go:157-165](), [pkg/vm/engine/tae/txn/txnbase/txnctx.go:1-250]()

### Transaction Manager

The `TxnManager` orchestrates all transaction operations:

| Component | Type | Purpose |
|-----------|------|---------|
| `txns.store` | `*sync.Map` | Active transaction registry |
| `IdAlloc` | `*TxnIDAllocator` | Transaction ID generation |
| `MaxCommittedTS` | `atomic.Pointer[types.TS]` | Global commit timestamp watermark |
| `walAndApplyQueue` | `sm.Queue` | Queue for WAL writing and apply |
| `applyQueue` | `sm.Queue` | Queue for apply-only operations |
| `ts.allocator` | `*TsAlloctor` | Timestamp allocation with locking |

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:126-165]()

#### Transaction Creation

```mermaid
sequenceDiagram
    participant Client
    participant TxnMgr as TxnManager
    participant Store as TxnStoreFactory
    participant TSAlloc as TimestampAllocator
    
    Client->>TxnMgr: StartTxn(info)
    TxnMgr->>TxnMgr: IdAlloc.Alloc()
    TxnMgr->>TxnMgr: Get MaxCommittedTS (startTS)
    TxnMgr->>Store: TxnStoreFactory()
    TxnMgr->>TxnMgr: TxnFactory(mgr, store, id, startTS)
    TxnMgr->>TxnMgr: storeTxn(txn, TxnFlag_Normal)
    TxnMgr->>Store: BindTxn(txn, offline)
    TxnMgr-->>Client: AsyncTxn
```

The `StartTxn` method creates a new transaction with a start timestamp equal to the current `MaxCommittedTS`, ensuring snapshot isolation.

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:291-305]()

### Transaction Modes

The `TxnManager` supports three operational modes controlled by `TxnSkipFlag`:

| Mode | Skip Flags | Purpose |
|------|-----------|---------|
| Write Mode | `TxnSkipFlag_None` | Normal operation, all transactions accepted |
| Replay Mode | `TxnFlag_Normal \| TxnFlag_Heartbeat` | Recovery, only replay transactions |
| Readonly Mode | `TxnFlag_Normal \| TxnFlag_Heartbeat \| TxnFlag_Replay` | All writes rejected |

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:46-79](), [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:218-265]()

## MVCC Architecture

### Timestamp-Based Visibility

MatrixOne uses a timestamp-based MVCC system where each transaction receives three key timestamps:

```mermaid
graph LR
    subgraph "Transaction Timestamps"
        StartTS["StartTS<br/>(Snapshot Point)"]
        PrepareTS["PrepareTS<br/>(Prepared Time)"]
        CommitTS["CommitTS<br/>(Visible Time)"]
    end
    
    subgraph "Visibility Rules"
        V1["Data committed before StartTS:<br/>VISIBLE"]
        V2["Data prepared ≤ PrepareTS:<br/>CHECK COMMIT STATUS"]
        V3["Data from same txn:<br/>VISIBLE"]
        V4["Data prepared after StartTS:<br/>INVISIBLE"]
    end
    
    StartTS --> V1
    StartTS --> V4
    PrepareTS --> V2
    StartTS --> V3
```

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txnctx.go:38-70]()

### Append MVCC Handle

Each appendable object maintains an `AppendMVCCHandle` that tracks all append operations as a sorted chain of `AppendNode` entries:

| Field | Type | Purpose |
|-------|------|---------|
| `meta` | `*catalog.ObjectEntry` | Object metadata |
| `appends` | `*MVCCSlice[*AppendNode]` | Sorted append node chain |
| `appendListener` | `func(AppendNode) error` | Callback on append commit |

```mermaid
graph TD
    subgraph "AppendMVCCHandle"
        Handle["AppendMVCCHandle"]
        Slice["MVCCSlice&lt;AppendNode&gt;"]
        Handle --> Slice
    end
    
    subgraph "Append Chain (Sorted by PrepareTS)"
        AN1["AppendNode<br/>TxnA: rows 0-999<br/>Prepare: T1<br/>Commit: T2"]
        AN2["AppendNode<br/>TxnB: rows 1000-1999<br/>Prepare: T3<br/>Commit: T4"]
        AN3["AppendNode<br/>TxnC: rows 2000-2500<br/>Prepare: T5<br/>State: Preparing"]
    end
    
    Slice --> AN1
    AN1 --> AN2
    AN2 --> AN3
```

**Sources:** [pkg/vm/engine/tae/tables/updates/mvcc.go:50-64]()

### AppendNode Structure

Each `AppendNode` represents a contiguous range of rows appended by a single transaction:

| Field | Type | Purpose |
|-------|------|---------|
| `TxnMVCCNode` | `*txnbase.TxnMVCCNode` | Transaction state and timestamps |
| `startRow` | `uint32` | First row in range (inclusive) |
| `maxRow` | `uint32` | Last row + 1 (exclusive) |
| `mvcc` | `*AppendMVCCHandle` | Parent MVCC handle |
| `isTombstone` | `bool` | True for tombstone object appends |

**Sources:** [pkg/vm/engine/tae/tables/updates/append.go:29-37](), [pkg/vm/engine/tae/iface/txnif/types.go:221-229]()

#### Visibility Check for Appends

The `GetVisibleRowLocked` method determines which rows are visible to a transaction:

```mermaid
graph TD
    Start["Check Visibility for Txn T"] --> Iterate["Iterate AppendNodes"]
    Iterate --> SameTxn{"Same Txn?"}
    SameTxn -->|Yes| Visible["Mark rows VISIBLE"]
    SameTxn -->|No| Committing{"Node Committing?"}
    Committing -->|Yes| Wait["Wait for commit"]
    Committing -->|No| CheckTS{"Is Visible<br/>(by timestamp)?"}
    CheckTS -->|Yes| Visible
    CheckTS -->|No| Hole["Add rows to holes bitmap"]
    
    Visible --> Next["Next Node"]
    Hole --> Next
    Wait --> CheckTS
    Next --> Done["Return maxRow, holes"]
```

The method returns:
- `maxRow`: Maximum visible row number
- `visible`: Whether any rows are visible
- `holes`: Bitmap of invisible rows (due to aborted transactions)

**Sources:** [pkg/vm/engine/tae/tables/updates/mvcc.go:195-255]()

## Transaction Workspace

### TxnStore Structure

The `txnStore` maintains transaction-local state for all modifications:

```mermaid
graph TB
    subgraph "txnStore"
        Store["txnStore"]
        DBs["map[dbId]*txnDB"]
        CmdMgr["commandManager<br/>(WAL command builder)"]
        WarChecker["warChecker<br/>(conflict detection)"]
        Logs["[]entry.Entry<br/>(WAL entries)"]
        
        Store --> DBs
        Store --> CmdMgr
        Store --> WarChecker
        Store --> Logs
    end
    
    subgraph "txnDB"
        DB["txnDB"]
        Tables["map[tableId]*txnTable"]
        DB --> Tables
    end
    
    subgraph "txnTable"
        Table["txnTable"]
        DataTable["dataTable<br/>(data modifications)"]
        TombstoneTable["tombstoneTable<br/>(deletes)"]
        TxnEntries["txnEntries<br/>(catalog changes)"]
        
        Table --> DataTable
        Table --> TombstoneTable
        Table --> TxnEntries
    end
    
    DBs --> DB
    Tables --> Table
```

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/store.go:136-157](), [pkg/vm/engine/tae/txn/txnimpl/txndb.go:35-44](), [pkg/vm/engine/tae/txn/txnimpl/table.go:95-112]()

### Write Tracking

All write operations increment a write counter to distinguish read-only transactions:

```mermaid
sequenceDiagram
    participant Txn
    participant Store as txnStore
    participant Counter as writeOps
    
    Txn->>Store: Append(data)
    Store->>Store: IncreateWriteCnt("append")
    Store->>Counter: atomic.Add(1)
    
    Note over Store: Later, during commit...
    
    Store->>Counter: IsReadonly()
    Counter-->>Store: writeOps == 0
```

Read-only transactions skip WAL writing and certain commit phases.

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/store.go:222-239](), [pkg/vm/engine/tae/txn/txnimpl/store.go:248-250]()

## Append Operations

### Append Flow

```mermaid
sequenceDiagram
    participant Client
    participant TxnStore as txnStore
    participant TxnTable as txnTable
    participant BaseTable as baseTable
    participant TableSpace as tableSpace
    participant AppendMVCC as AppendMVCCHandle
    
    Client->>TxnStore: Append(dbId, tableId, batch)
    TxnStore->>TxnStore: IncreateWriteCnt("append")
    TxnStore->>TxnTable: getOrSetTable(tableId)
    TxnStore->>TxnTable: Append(ctx, batch)
    
    Note over TxnTable: If table has PK, dedup first
    TxnTable->>TxnTable: dedup(pk, isTombstone=false)
    
    TxnTable->>BaseTable: dataTable.tableSpace
    BaseTable->>TableSpace: Append(batch)
    
    Note over TableSpace: Store in memory
    TableSpace->>TableSpace: node.data.Extend(batch)
    
    Note over TableSpace: During PrepareCommit
    TableSpace->>AppendMVCC: AddAppendNodeLocked(txn, startRow, maxRow)
    AppendMVCC->>AppendMVCC: Create/Update AppendNode
```

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/table.go:853-866](), [pkg/vm/engine/tae/txn/txnimpl/store.go:312-324](), [pkg/vm/engine/tae/txn/txnimpl/store.go:263-265]()

### Deduplication

Primary key deduplication occurs at two points:

1. **During Append** (`DedupSnapByPK`): Check committed data visible at transaction start
2. **During Commit** (`DoPrecommitDedupByPK`): Check data committed between start and prepare timestamp

```mermaid
graph TD
    Start["Append with PK"] --> SkipWS{"dedupType.SkipWorkSpace()"}
    SkipWS -->|No| CheckWS["DedupWorkSpace<br/>(check txn workspace)"]
    CheckWS --> SkipAll{"dedupType.SkipTargetAllCommitted()"}
    SkipWS -->|Yes| SkipAll
    
    SkipAll -->|Yes| Insert["Insert Data"]
    SkipAll -->|No| SkipOld{"dedupType.SkipTargetOldCommitted()"}
    
    SkipOld -->|No| SnapDedup["DedupSnapByPK<br/>(check committed at StartTS)"]
    SkipOld -->|Yes| Insert
    SnapDedup --> Insert
    
    Insert --> Commit["Later: PrepareCommit"]
    Commit --> CommitDedup["DoPrecommitDedupByPK<br/>(check StartTS to PrepareTS)"]
    CommitDedup --> Done["Commit or Conflict"]
```

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/table.go:829-852](), [pkg/vm/engine/tae/txn/txnimpl/table.go:1024-1066](), [pkg/vm/engine/tae/txn/txnimpl/table.go:1071-1113](), [pkg/vm/engine/tae/txn/txnimpl/table.go:1198-1244](), [pkg/vm/engine/tae/txn/txnimpl/store.go:261-261]()

### Delete Transfer Mechanism

When a block is compacted, deletes targeting it must be "transferred" to the new location using the `TransferTable`:

```mermaid
sequenceDiagram
    participant Txn
    participant TxnTable as txnTable
    participant TransferTable
    participant WarChecker as warChecker
    
    Note over Txn: Delete operation on compacted block
    
    Txn->>TxnTable: DeleteByPhyAddrKeys(blockID, row, pk)
    TxnTable->>WarChecker: checkOne(blockID)
    WarChecker-->>TxnTable: ErrTxnRWConflict (block compacted)
    
    TxnTable->>TxnTable: TransferDeleteRows(blockID, row, pk)
    TxnTable->>TransferTable: Pin(blockID)
    TransferTable-->>TxnTable: TransferHashPage
    
    TxnTable->>TxnTable: recurTransferDelete(page, blockID, row)
    Note over TxnTable: Recursively follow transfer chain
    
    TxnTable->>TxnTable: Get new blockID and row
    TxnTable->>WarChecker: CacheGet(newBlockID)
    
    alt New block also compacted
        TxnTable->>TxnTable: recurTransferDelete(newBlockID, newRow)
    else New block active
        TxnTable->>TxnTable: DeleteByPhyAddrKeys(newBlockID, newRow, pk)
    end
```

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/table.go:565-623](), [pkg/vm/engine/tae/txn/txnimpl/table.go:466-563](), [pkg/vm/engine/tae/txn/txnimpl/table.go:236-461]()

## Conflict Detection

### WAR Checker

The `warChecker` tracks read sets and detects conflicts with concurrent soft-deletes (compactions):

| Component | Purpose |
|-----------|---------|
| `objectCache` | Cache of accessed objects with version info |
| `conflictSet` | Set of objects causing R-W conflicts |
| Read set tracking | Records all objects read during transaction |

```mermaid
graph TD
    subgraph "warChecker Operations"
        Insert["InsertByID<br/>(record object read)"]
        Check["checkOne<br/>(detect R-W conflict)"]
        Delete["Delete<br/>(remove from read set)"]
        CheckAll["checkAll<br/>(validate all reads)"]
    end
    
    subgraph "Conflict Detection"
        CacheGet["CacheGet<br/>(get object entry)"]
        RWCheck["readWriteConfilictCheck<br/>(check delete status)"]
    end
    
    Insert --> CacheGet
    Check --> CacheGet
    CacheGet --> RWCheck
    CheckAll --> Check
```

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/warchecker.go:1-400]()

#### Read-Write Conflict Check

The `readWriteConfilictCheck` function determines if an object has been deleted:

```mermaid
graph TD
    Start["Check Object Entry"] --> HasDrop{"HasDropIntent()"}
    HasDrop -->|No| NoConflict["Return nil"]
    HasDrop -->|Yes| IsVisible{"IsVisible(ts)"}
    
    IsVisible -->|Yes| PrePrepare{"isPrePrepare?"}
    IsVisible -->|No| NoConflict
    
    PrePrepare -->|Yes| NoConflict
    PrePrepare -->|No| Conflict["Return ErrTxnRWConflict"]
```

Objects with drop intents cause R-W conflicts unless the drop was committed after the transaction's snapshot timestamp.

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/warchecker.go:60-85]()

### Write-Write Conflict Detection

Write-write conflicts are detected during primary key deduplication:

```mermaid
graph LR
    subgraph "Duplicate Detection"
        Check["BatchDedup<br/>(check PK index)"]
        Found["Duplicate Found"]
        CheckConflict["CheckConflict<br/>(compare timestamps)"]
    end
    
    subgraph "Conflict Resolution"
        SameTxn{"Same Txn?"}
        CommitBefore{"Committed before<br/>my StartTS?"}
        WWConflict["ErrTxnWWConflict"]
    end
    
    Check --> Found
    Found --> CheckConflict
    CheckConflict --> SameTxn
    SameTxn -->|Yes| OK["Allow (same txn)"]
    SameTxn -->|No| CommitBefore
    CommitBefore -->|Yes| Dup["Duplicate Entry Error"]
    CommitBefore -->|No| WWConflict
```

**Sources:** [pkg/vm/engine/tae/tables/base.go:377-415](), [pkg/vm/engine/tae/tables/mnode.go:281-295](), [pkg/vm/engine/tae/iface/txnif/types.go:198-198]()

## Lock Service

The `lockservice` provides a distributed locking mechanism to manage concurrency across CN nodes, primarily used for pessimistic transactions.

### Lock Service Architecture

```mermaid
graph TD
    subgraph "Lock Service (CN)"
        LS["service"]
        Groups["lockTableHolders"]
        TxnHolder["activeTxnHolder"]
        Detector["detector<br/>(Deadlock Detection)"]
    end
    
    subgraph "Lock Storage"
        LT["localLockTable"]
        Storage["LockStorage<br/>(B-Tree)"]
    end
    
    LS --> Groups
    Groups --> LT
    LT --> Storage
    LS --> TxnHolder
    LS --> Detector
```

**Sources:** [pkg/lockservice/service.go:52-117](), [pkg/lockservice/lock_table_local.go:43-66](), [pkg/lockservice/types.go:100-141]()

### Locking Process

The `Lock` operation supports both row-level and range-level granularity. It handles local and remote lock acquisitions transparently.

```mermaid
sequenceDiagram
    participant CN as CN Service
    participant LS as lockservice.service
    participant LT as localLockTable
    participant Store as LockStorage
    
    CN->>LS: Lock(tableID, rows, txnID, options)
    LS->>LS: getLockTable(tableID)
    LS->>LT: lock(ctx, txn, rows, opts)
    LT->>LT: doAcquireLock(c)
    LT->>Store: Add(key, lock)
    
    alt Conflict Found
        LT->>LT: Add to Waiter Queue
        LT->>LS: Notify Deadlock Detector
        LT->>LT: Wait for Signal
    end
    
    LT-->>LS: Result
    LS-->>CN: Result
```

**Sources:** [pkg/lockservice/service.go:114-114](), [pkg/lockservice/lock_table_local.go:90-104](), [pkg/lockservice/lock_table_local.go:106-160]()

### Deadlock Detection

MatrixOne implements a distributed deadlock detection mechanism. When a transaction is blocked, the detector builds a wait-for graph and checks for cycles.

**Sources:** [pkg/lockservice/types.go:94-99](), [pkg/lockservice/service.go:58-58]()

## Commit Protocol

### Two-Phase Commit Flow

```mermaid
sequenceDiagram
    participant Client
    participant Txn
    participant Queue as walAndApplyQueue
    participant TxnMgr as TxnManager
    participant Store as txnStore
    participant WAL as WAL Driver
    
    Client->>Txn: Commit()
    Txn->>Queue: Enqueue(OpTxn{Op: OpCommit})
    
    Note over Queue,TxnMgr: Phase 1: PrePrepare
    Queue->>TxnMgr: onPrePrepare(op)
    TxnMgr->>Store: PrePrepare(ctx)
    Note over Store: Transfer deletes,<br/>PrePrepare dedup
    
    Note over Queue,TxnMgr: Phase 2: Bind PrepareTS
    TxnMgr->>TxnMgr: ts.mu.Lock()
    TxnMgr->>TxnMgr: Allocate PrepareTS
    TxnMgr->>Txn: ToPreparingLocked(prepareTS)
    TxnMgr->>TxnMgr: ts.mu.Unlock()
    
    Note over Queue,TxnMgr: Phase 3: Prepare
    TxnMgr->>Store: PrepareCommit()
    Note over Store: Conflict detection
    TxnMgr->>Store: PreApplyCommit()
    Note over Store: Validate constraints
    
    Note over Queue,TxnMgr: Phase 4: WAL
    TxnMgr->>Store: PrepareWAL()
    Store->>Store: CollectCmd()
    Store->>WAL: AppendEntry(logEntry)
    
    Note over Queue,TxnMgr: Phase 5: Apply
    TxnMgr->>Store: ApplyCommit()
    Note over Store: Make changes visible
    TxnMgr->>Txn: DoneApply(nil, false)
    
    Txn-->>Client: Commit Success
```

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:472-568](), [pkg/vm/engine/tae/txn/txnimpl/store.go:806-901](), [pkg/vm/engine/tae/iface/txnif/types.go:43-52]()

### Commit Phases Detail

#### PrePrepare Phase

Operations executed during `PrePrepare`:

| Operation | Location | Purpose |
|-----------|----------|---------|
| Transfer deletes | `PrePreareTransfer` | Redirect deletes on compacted blocks |
| Freeze workspace | `Freeze` | Lock transaction workspace |
| PrePrepare dedup | `PrePrepareDedup` | Validate PKs against new commits |

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/store.go:821-838](), [pkg/vm/engine/tae/txn/txnimpl/table.go:1024-1066](), [pkg/vm/engine/tae/txn/txnimpl/table.go:139-145](), [pkg/vm/engine/tae/iface/txnif/types.go:47-47]()

#### PrepareCommit Phase

Conflict detection and validation:

```mermaid
graph TD
    Start["PrepareCommit"] --> WarCheck["warChecker.checkAll<br/>(verify read set)"]
    WarCheck --> Tables["For each txnTable"]
    Tables --> PrepareTable["table.PrepareCommit()"]
    PrepareTable --> Done["Return error or nil"]
```

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/store.go:846-861](), [pkg/vm/engine/tae/iface/txnif/types.go:48-48]()

#### PrepareWAL Phase

Command collection and WAL entry generation:

```mermaid
graph TD
    Start["PrepareWAL"] --> Collect["CollectCmd<br/>(build command list)"]
    Collect --> ForDB["For each txnDB"]
    ForDB --> ForTable["For each txnTable"]
    ForTable --> CSN["Assign CSN<br/>(Command Sequence Number)"]
    CSN --> MakeCmd["txnEntry.MakeCommand(csn)"]
    
    MakeCmd --> Apply["ApplyTxnRecord<br/>(build WAL entry)"]
    Apply --> Append["driver.AppendEntry(logEntry)"]
```

Command types include:
- Catalog operations (create/drop DB, table, object)
- Append operations (data and tombstone)
- Flush operations (persisted blocks)

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/store.go:873-901](), [pkg/vm/engine/tae/txn/txnimpl/table.go:634-659](), [pkg/vm/engine/tae/iface/txnif/types.go:50-50]()

#### ApplyCommit Phase

Making changes visible:

```mermaid
graph LR
    subgraph "ApplyCommit Operations"
        Apply["ApplyCommit"]
        ApplyDB["db.ApplyCommit()"]
        ApplyTable["table.ApplyCommit()"]
        ApplyEntry["txnEntry.ApplyCommit()"]
    end
    
    subgraph "Side Effects"
        UpdateCatalog["Update catalog visibility"]
        UpdateMVCC["Update MVCC chain states"]
        UpdateMaxTS["Update MaxCommittedTS"]
    end
    
    Apply --> ApplyDB
    ApplyDB --> ApplyTable
    ApplyTable --> ApplyEntry
    ApplyEntry --> UpdateCatalog
    ApplyEntry --> UpdateMVCC
    Apply --> UpdateMaxTS
```

**Sources:** [pkg/vm/engine/tae/txn/txnimpl/store.go:796-804](), [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:589-609](), [pkg/vm/engine/tae/iface/txnif/types.go:51-51]()

### Timestamp Allocation

Timestamp allocation is protected by a mutex to ensure monotonicity:

```mermaid
sequenceDiagram
    participant Preparing as Preparing Queue
    participant TxnMgr
    participant TSAlloc as ts.allocator
    participant Txn
    
    Preparing->>TxnMgr: onBindPrepareTimeStamp(op)
    TxnMgr->>TxnMgr: ts.mu.Lock()
    TxnMgr->>TSAlloc: Alloc()
    TSAlloc-->>TxnMgr: prepareTS
    
    Note over TxnMgr: Verify monotonicity
    TxnMgr->>TxnMgr: assert prepareTS >= prevPrepareTS
    TxnMgr->>TxnMgr: prevPrepareTS = prepareTS
    
    TxnMgr->>Txn: ToPreparingLocked(prepareTS)
    TxnMgr->>TxnMgr: ts.mu.Unlock()
```

The lock ensures that all transactions with earlier prepare timestamps have been assigned their timestamps before later ones.

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:511-547](), [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:212-216]()

## Key Data Structures Summary

### Core Transaction Types

| Type | File | Purpose |
|------|------|---------|
| `TxnManager` | txnbase/txnmgr.go | Global transaction coordinator |
| `Txn` | txnbase/txn.go | Transaction instance |
| `TxnCtx` | txnbase/txnctx.go | Transaction state and timestamps |
| `txnStore` | txnimpl/store.go | Transaction workspace |
| `txnDB` | txnimpl/txndb.go | Per-database transaction state |
| `txnTable` | txnimpl/table.go | Per-table transaction state |
| `Handle` | rpc/handle.go | RPC entry point for TAE operations |

### MVCC Types

| Type | File | Purpose |
|------|------|---------|
| `AppendMVCCHandle` | tables/updates/mvcc.go | Manages append version chain |
| `AppendNode` | tables/updates/append.go | Single append operation version |
| `TxnMVCCNode` | txnbase/mvcc.go | Base MVCC node with timestamps |
| `MVCCSlice` | txnbase/mvcc.go | Sorted MVCC node collection |

### Lock Service Types

| Type | File | Purpose |
|------|------|---------|
| `service` | lockservice/service.go | Main lock service implementation |
| `localLockTable` | lockservice/lock_table_local.go | Local B-Tree based lock storage |
| `activeTxn` | lockservice/txn.go | Tracks locks held by a transaction |
| `waiter` | lockservice/waiter.go | Represents a blocked lock request |

**Sources:** [pkg/vm/engine/tae/txn/txnbase/txnmgr.go:126-165](), [pkg/vm/engine/tae/txn/txnbase/txn.go:79-94](), [pkg/vm/engine/tae/txn/txnimpl/store.go:136-157](), [pkg/vm/engine/tae/tables/updates/mvcc.go:50-64](), [pkg/vm/engine/tae/tables/updates/append.go:29-37](), [pkg/vm/engine/tae/iface/txnif/types.go:165-174](), [pkg/vm/engine/tae/iface/txnif/types.go:229-237](), [pkg/lockservice/service.go:52-117](), [pkg/lockservice/lock_table_local.go:43-66](), [pkg/lockservice/txn.go:141-166](), [pkg/vm/engine/tae/rpc/handle.go:74-80]()

---

# Page: Logtail Replay and Partition State

# Logtail Replay and Partition State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/frontend/data_branch.go](pkg/frontend/data_branch.go)
- [pkg/frontend/data_branch_hashdiff.go](pkg/frontend/data_branch_hashdiff.go)
- [pkg/frontend/data_branch_hashdiff_test.go](pkg/frontend/data_branch_hashdiff_test.go)
- [pkg/frontend/data_branch_helpers.go](pkg/frontend/data_branch_helpers.go)
- [pkg/frontend/data_branch_output.go](pkg/frontend/data_branch_output.go)
- [pkg/frontend/data_branch_output_test.go](pkg/frontend/data_branch_output_test.go)
- [pkg/frontend/data_branch_test.go](pkg/frontend/data_branch_test.go)
- [pkg/frontend/data_branch_types.go](pkg/frontend/data_branch_types.go)
- [pkg/frontend/databranchutils/branch_hashmap.go](pkg/frontend/databranchutils/branch_hashmap.go)
- [pkg/frontend/databranchutils/branch_hashmap_test.go](pkg/frontend/databranchutils/branch_hashmap_test.go)
- [pkg/objectio/ioutil/funcs.go](pkg/objectio/ioutil/funcs.go)
- [pkg/objectio/ioutil/funcs_test.go](pkg/objectio/ioutil/funcs_test.go)
- [pkg/objectio/ioutil/loadfuncs_test.go](pkg/objectio/ioutil/loadfuncs_test.go)
- [pkg/sql/plan/function/ctl/types_test.go](pkg/sql/plan/function/ctl/types_test.go)
- [pkg/vm/engine/change_handle_policy_test.go](pkg/vm/engine/change_handle_policy_test.go)
- [pkg/vm/engine/disttae/change_handle.go](pkg/vm/engine/disttae/change_handle.go)
- [pkg/vm/engine/disttae/change_handle_test.go](pkg/vm/engine/disttae/change_handle_test.go)
- [pkg/vm/engine/disttae/local_disttae_datasource.go](pkg/vm/engine/disttae/local_disttae_datasource.go)
- [pkg/vm/engine/disttae/local_disttae_datasource_test.go](pkg/vm/engine/disttae/local_disttae_datasource_test.go)
- [pkg/vm/engine/disttae/logtailreplay/blocks_iter.go](pkg/vm/engine/disttae/logtailreplay/blocks_iter.go)
- [pkg/vm/engine/disttae/logtailreplay/change_handle.go](pkg/vm/engine/disttae/logtailreplay/change_handle.go)
- [pkg/vm/engine/disttae/logtailreplay/change_handle_test.go](pkg/vm/engine/disttae/logtailreplay/change_handle_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition_state.go](pkg/vm/engine/disttae/logtailreplay/partition_state.go)
- [pkg/vm/engine/disttae/logtailreplay/partition_state_test.go](pkg/vm/engine/disttae/logtailreplay/partition_state_test.go)
- [pkg/vm/engine/disttae/logtailreplay/rows_iter.go](pkg/vm/engine/disttae/logtailreplay/rows_iter.go)
- [pkg/vm/engine/disttae/logtailreplay/rows_iter_test.go](pkg/vm/engine/disttae/logtailreplay/rows_iter_test.go)
- [pkg/vm/engine/disttae/logtailreplay/types.go](pkg/vm/engine/disttae/logtailreplay/types.go)
- [pkg/vm/engine/disttae/mo_table_stats.go](pkg/vm/engine/disttae/mo_table_stats.go)
- [pkg/vm/engine/disttae/mo_table_stats_test.go](pkg/vm/engine/disttae/mo_table_stats_test.go)
- [pkg/vm/engine/disttae/pk_check_guard_test.go](pkg/vm/engine/disttae/pk_check_guard_test.go)
- [pkg/vm/engine/readutil/datasource.go](pkg/vm/engine/readutil/datasource.go)
- [pkg/vm/engine/readutil/datasource_test.go](pkg/vm/engine/readutil/datasource_test.go)
- [pkg/vm/engine/readutil/tombstone_data.go](pkg/vm/engine/readutil/tombstone_data.go)
- [pkg/vm/engine/readutil/tombstone_data_test.go](pkg/vm/engine/readutil/tombstone_data_test.go)
- [pkg/vm/engine/tae/db/checkpoint/flusher.go](pkg/vm/engine/tae/db/checkpoint/flusher.go)
- [pkg/vm/engine/tae/db/checkpoint/flusher_test.go](pkg/vm/engine/tae/db/checkpoint/flusher_test.go)
- [pkg/vm/engine/tae/db/controller.go](pkg/vm/engine/tae/db/controller.go)
- [pkg/vm/engine/tae/db/cronjobs.go](pkg/vm/engine/tae/db/cronjobs.go)
- [pkg/vm/engine/tae/logtail/backup_test.go](pkg/vm/engine/tae/logtail/backup_test.go)
- [pkg/vm/engine/tae/logtail/collector.go](pkg/vm/engine/tae/logtail/collector.go)
- [pkg/vm/engine/tae/logtail/mgr.go](pkg/vm/engine/tae/logtail/mgr.go)
- [pkg/vm/engine/tae/logtail/mgr_test.go](pkg/vm/engine/tae/logtail/mgr_test.go)
- [pkg/vm/engine/tae/logtail/operator.go](pkg/vm/engine/tae/logtail/operator.go)
- [pkg/vm/engine/tae/logtail/reader.go](pkg/vm/engine/tae/logtail/reader.go)
- [pkg/vm/engine/tae/logtail/table.go](pkg/vm/engine/tae/logtail/table.go)
- [pkg/vm/engine/tae/logtail/table_test.go](pkg/vm/engine/tae/logtail/table_test.go)
- [pkg/vm/engine/tae/model/tree.go](pkg/vm/engine/tae/model/tree.go)
- [pkg/vm/engine/tae/model/tree_test.go](pkg/vm/engine/tae/model/tree_test.go)
- [pkg/vm/engine/test/mo_table_stats_test.go](pkg/vm/engine/test/mo_table_stats_test.go)
- [test/distributed/cases/git4data/branch/diff/diff_9.result](test/distributed/cases/git4data/branch/diff/diff_9.result)
- [test/distributed/cases/git4data/branch/diff/diff_9.sql](test/distributed/cases/git4data/branch/diff/diff_9.sql)
- [test/distributed/cases/git4data/branch/edge/branch_float_special_values.result](test/distributed/cases/git4data/branch/edge/branch_float_special_values.result)
- [test/distributed/cases/git4data/branch/edge/branch_float_special_values.sql](test/distributed/cases/git4data/branch/edge/branch_float_special_values.sql)
- [test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.result](test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.result)
- [test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.sql](test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.sql)
- [test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.result](test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.result)
- [test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.sql](test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.sql)

</details>



## Purpose and Scope

This document describes the logtail replay mechanism used by CN (Compute Nodes) to maintain in-memory replicas of table data. When TN (Transaction Node) commits transactions, it generates **logtails** (incremental change logs) that are pushed to subscribed CN nodes. Each CN maintains a `PartitionState` per table, which replays these logtails to build an in-memory index of rows, objects, and tombstones. This enables CNs to perform snapshot reads, primary key lookups, and MVCC visibility checks without querying TN.

For information about how logtails are generated on the TN side, see [Local TAE and Checkpointing](#4.2). For the distributed transaction coordination that uses partition state, see [Distributed Transaction Engine (disttae)](#4.1).

Sources: [pkg/vm/engine/disttae/logtailreplay/partition_state.go:1-96]()

---

## Architecture Overview

### Logtail Flow from TN to CN

```mermaid
graph TB
    subgraph "TN (Transaction Node)"
        TxnMgr["Transaction Manager"]
        LogtailMgr["Logtail Manager<br/>tae/logtail/mgr.go"]
        Checkpoint["Checkpoint Runner"]
    end
    
    subgraph "Log Service"
        LogService["Log Service<br/>Logtail Server"]
    end
    
    subgraph "CN (Compute Node)"
        PushClient["PushClient<br/>logtail_consumer.go"]
        
        subgraph "Per-Table State"
            Partition["Partition<br/>partition.go"]
            PartitionState["PartitionState<br/>partition_state.go"]
            
            subgraph "Indexes"
                RowsIndex["rows<br/>BTreeG[*RowEntry]"]
                ObjectsIndex["dataObjectsNameIndex<br/>BTreeG[ObjectEntry]"]
                TombstoneIndex["tombstoneObjectsNameIndex<br/>BTreeG[ObjectEntry]"]
                PKIndex["rowPrimaryKeyIndex<br/>BTreeG[*PrimaryIndexEntry]"]
            end
        end
    end
    
    TxnMgr -->|"commit generates"| LogtailMgr
    LogtailMgr -->|"onTxnLogTails"| LogService
    Checkpoint -->|"checkpoint metadata"| LogService
    
    LogService -->|"subscribe/receive"| PushClient
    PushClient -->|"HandleLogtailEntry"| PartitionState
    
    PartitionState --> RowsIndex
    PartitionState --> ObjectsIndex
    PartitionState --> TombstoneIndex
    PartitionState --> PKIndex
    
    Partition -.->|"atomic pointer"| PartitionState
```

**Diagram: Logtail Propagation from TN to CN In-Memory State**

Sources: [pkg/vm/engine/tae/logtail/mgr.go:80-128](), [pkg/vm/engine/disttae/logtailreplay/partition_state.go:56-96]()

---

## Core Data Structures

### PartitionState

`PartitionState` is the central in-memory structure that maintains all state for a single table partition. It contains multiple B-tree indexes for efficient lookups.

```mermaid
graph LR
    PS["PartitionState"]
    
    PS --> tid["tid: uint64<br/>(table ID)"]
    PS --> start["start: types.TS<br/>(min visible timestamp)"]
    PS --> end["end: types.TS<br/>(max visible timestamp)"]
    
    PS --> rows["rows<br/>BTreeG[*RowEntry]<br/>(in-memory rows)"]
    PS --> dataObjs["dataObjectsNameIndex<br/>BTreeG[ObjectEntry]<br/>(data objects by name)"]
    PS --> tombObjs["tombstoneObjectsNameIndex<br/>BTreeG[ObjectEntry]<br/>(tombstone objects by name)"]
    PS --> pkIdx["rowPrimaryKeyIndex<br/>BTreeG[*PrimaryIndexEntry]<br/>(PK to row mapping)"]
    PS --> tbIdx["inMemTombstoneRowIdIndex<br/>BTreeG[*PrimaryIndexEntry]<br/>(tombstone rowid index)"]
    PS --> tsIdx["dataObjectTSIndex<br/>BTreeG[ObjectIndexByTSEntry]<br/>(objects by timestamp)"]
```

**Diagram: PartitionState Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `tid` | `uint64` | Table ID |
| `start`, `end` | `types.TS` | Valid timestamp range for snapshot reads |
| `rows` | `BTreeG[*RowEntry]` | In-memory inserted/deleted rows |
| `dataObjectsNameIndex` | `BTreeG[objectio.ObjectEntry]` | Data objects indexed by name |
| `tombstoneObjectsNameIndex` | `BTreeG[objectio.ObjectEntry]` | Tombstone objects indexed by name |
| `rowPrimaryKeyIndex` | `BTreeG[*PrimaryIndexEntry]` | Primary key to row entry mapping |
| `dataObjectTSIndex` | `BTreeG[ObjectIndexByTSEntry]` | Data objects indexed by create/delete timestamp |
| `appliedTo` | `types.TS` | Latest logtail timestamp fully applied |

Sources: [pkg/vm/engine/disttae/logtailreplay/partition_state.go:56-96]()

### RowEntry and PrimaryIndexEntry

`RowEntry` represents a version of a row, while `PrimaryIndexEntry` facilitates PK lookups.

```mermaid
graph LR
    subgraph "logtailreplay/types.go"
        RE["RowEntry"]
        PIE["PrimaryIndexEntry"]
    end
    
    RE --> BlockID["BlockID: types.Blockid"]
    RE --> RowID["RowID: types.Rowid"]
    RE --> Time["Time: types.TS"]
    RE --> Deleted["Deleted: bool"]
    
    PIE --> Bytes["Bytes: []byte (Encoded PK)"]
    PIE --> RowEntryID["RowEntryID: int64"]
    PIE --> PIE_TS["Time: types.TS"]
```

**Diagram: Row and Primary Index Entities**

Sources: [pkg/vm/engine/disttae/logtailreplay/types.go:32-70](), [pkg/vm/engine/disttae/logtailreplay/types.go:72-95]()

---

## Logtail Entry Processing

### Entry Dispatching

`PartitionState.HandleLogtailEntry()` processes incoming batches from the log service.

| Entry Type | Handler Method | Source |
|------------|----------------|--------|
| `api.Entry_Insert` | `HandleRowsInsert()` | [partition_state.go:775]() |
| `api.Entry_Delete` | `HandleRowsDelete()` | [partition_state.go:682]() |
| `DataObject` | `HandleDataObjectEntry()` | [partition_state.go:154]() |
| `TombstoneObject` | `handleTombstoneObjectEntry()` | [partition_state.go:567]() |

Sources: [pkg/vm/engine/disttae/logtailreplay/partition_state.go:363-409]()

### Object Metadata Replay

When a data object entry is received, CN updates its `dataObjectsNameIndex` and `dataObjectTSIndex`. CN ignores the create event of appendable objects until they are sealed or deleted to maintain consistency between in-memory rows and persisted objects.

Sources: [pkg/vm/engine/disttae/logtailreplay/partition_state.go:167-208]()

### Row Garbage Collection

When an appendable object is deleted (flushed to S3), the `PartitionState` performs garbage collection on the corresponding in-memory rows to free memory.

Sources: [pkg/vm/engine/disttae/logtailreplay/partition_state.go:210-268]()

---

## Iterators and Visibility

### Snapshot Visibility

CN uses `RowsIter` to scan data visible at a specific timestamp. The `rows` B-tree is ordered such that `Seek` can find the relevant version for a given `BlockID` and `RowID`.

Sources: [pkg/vm/engine/disttae/logtailreplay/rows_iter.go:36-125]()

### Primary Key Iteration

The `primaryKeyIter` supports complex matching specifications, including exact matches, prefixes, and range scans.

| Match Kind | Function | Source |
|------------|----------|--------|
| Exact | `Exact(key)` | [rows_iter.go:217]() |
| Prefix | `Prefix(prefix)` | [rows_iter.go:289]() |
| Range | `BetweenKind(lb, ub, kind)` | [rows_iter.go:343]() |

Sources: [pkg/vm/engine/disttae/logtailreplay/rows_iter.go:127-544]()

---

## Change Handling for CDC

The `ChangesHandle` provides an interface for Change Data Capture (CDC) to consume incremental updates between two timestamps.

```mermaid
graph TB
    subgraph "disttae/change_handle.go"
        PCH["PartitionChangesHandle"]
    end
    
    subgraph "logtailreplay/change_handle.go"
        CH["ChangesHandler"]
        BH["BatchHandle"]
    end
    
    PCH -->|"Next()"| CH
    CH -->|"Materialize batches"| BH
    BH -->|"Output"| CDC["CDC Sinker"]
```

**Diagram: Change Handling for CDC**

`PartitionChangesHandle` manages the lifecycle of change consumption, potentially spanning multiple partition states if the range covers a truncation point.

Sources: [pkg/vm/engine/disttae/change_handle.go:115-137](), [pkg/vm/engine/disttae/logtailreplay/change_handle.go:108-118]()

---

## Local Data Source Integration

The `LocalDisttaeDataSource` bridges the in-memory `PartitionState` with the query execution engine. It iterates through:
1. Workspace data (uncommitted changes in the current transaction).
2. In-memory rows from `PartitionState` (committed logtails).
3. Persisted objects on S3.

Sources: [pkg/vm/engine/disttae/local_disttae_datasource.go:95-153](), [pkg/vm/engine/disttae/local_disttae_datasource.go:345-420]()

---

## Flushing and Truncation

The `Flusher` on the TN side coordinates with the CN to ensure that in-memory changes are eventually persisted to S3, allowing CN to truncate its in-memory partition state.

Sources: [pkg/vm/engine/tae/db/checkpoint/flusher.go:192-221](), [pkg/vm/engine/disttae/logtailreplay/partition_state.go:966-1070]()

---

# Page: File Service and Storage Abstraction

# File Service and Storage Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/backup/tae_copy_connection_test.go](pkg/backup/tae_copy_connection_test.go)
- [pkg/common/malloc/backing_size.go](pkg/common/malloc/backing_size.go)
- [pkg/common/malloc/backing_size_test.go](pkg/common/malloc/backing_size_test.go)
- [pkg/fileservice/aliyun_sdk.go](pkg/fileservice/aliyun_sdk.go)
- [pkg/fileservice/aws_sdk_v2.go](pkg/fileservice/aws_sdk_v2.go)
- [pkg/fileservice/bytes.go](pkg/fileservice/bytes.go)
- [pkg/fileservice/bytes_test.go](pkg/fileservice/bytes_test.go)
- [pkg/fileservice/cache.go](pkg/fileservice/cache.go)
- [pkg/fileservice/caching_file_service_test.go](pkg/fileservice/caching_file_service_test.go)
- [pkg/fileservice/disk_cache.go](pkg/fileservice/disk_cache.go)
- [pkg/fileservice/disk_cache_test.go](pkg/fileservice/disk_cache_test.go)
- [pkg/fileservice/error.go](pkg/fileservice/error.go)
- [pkg/fileservice/example_test.go](pkg/fileservice/example_test.go)
- [pkg/fileservice/fifocache/bench_test.go](pkg/fileservice/fifocache/bench_test.go)
- [pkg/fileservice/fifocache/data_cache.go](pkg/fileservice/fifocache/data_cache.go)
- [pkg/fileservice/fifocache/data_cache_test.go](pkg/fileservice/fifocache/data_cache_test.go)
- [pkg/fileservice/fifocache/fifo.go](pkg/fileservice/fifocache/fifo.go)
- [pkg/fileservice/fifocache/fifo_test.go](pkg/fileservice/fifocache/fifo_test.go)
- [pkg/fileservice/fifocache/shard.go](pkg/fileservice/fifocache/shard.go)
- [pkg/fileservice/file_service.go](pkg/fileservice/file_service.go)
- [pkg/fileservice/file_service_bench_test.go](pkg/fileservice/file_service_bench_test.go)
- [pkg/fileservice/file_service_test.go](pkg/fileservice/file_service_test.go)
- [pkg/fileservice/file_services.go](pkg/fileservice/file_services.go)
- [pkg/fileservice/fscache/data.go](pkg/fileservice/fscache/data.go)
- [pkg/fileservice/fscache/data_cache.go](pkg/fileservice/fscache/data_cache.go)
- [pkg/fileservice/get.go](pkg/fileservice/get.go)
- [pkg/fileservice/get_test.go](pkg/fileservice/get_test.go)
- [pkg/fileservice/http_client.go](pkg/fileservice/http_client.go)
- [pkg/fileservice/http_client_test.go](pkg/fileservice/http_client_test.go)
- [pkg/fileservice/io_entry.go](pkg/fileservice/io_entry.go)
- [pkg/fileservice/io_entry_reader.go](pkg/fileservice/io_entry_reader.go)
- [pkg/fileservice/local_etl_fs.go](pkg/fileservice/local_etl_fs.go)
- [pkg/fileservice/local_etl_fs_test.go](pkg/fileservice/local_etl_fs_test.go)
- [pkg/fileservice/local_fs.go](pkg/fileservice/local_fs.go)
- [pkg/fileservice/local_fs_test.go](pkg/fileservice/local_fs_test.go)
- [pkg/fileservice/mem_cache.go](pkg/fileservice/mem_cache.go)
- [pkg/fileservice/mem_cache_test.go](pkg/fileservice/mem_cache_test.go)
- [pkg/fileservice/memory_fs.go](pkg/fileservice/memory_fs.go)
- [pkg/fileservice/memory_fs_test.go](pkg/fileservice/memory_fs_test.go)
- [pkg/fileservice/minio_sdk.go](pkg/fileservice/minio_sdk.go)
- [pkg/fileservice/object_storage.go](pkg/fileservice/object_storage.go)
- [pkg/fileservice/object_storage_arguments.go](pkg/fileservice/object_storage_arguments.go)
- [pkg/fileservice/object_storage_arguments_test.go](pkg/fileservice/object_storage_arguments_test.go)
- [pkg/fileservice/object_storage_test.go](pkg/fileservice/object_storage_test.go)
- [pkg/fileservice/parallel_sdk_test.go](pkg/fileservice/parallel_sdk_test.go)
- [pkg/fileservice/parallel_upload_test.go](pkg/fileservice/parallel_upload_test.go)
- [pkg/fileservice/path.go](pkg/fileservice/path.go)
- [pkg/fileservice/path_test.go](pkg/fileservice/path_test.go)
- [pkg/fileservice/qcloud_sdk.go](pkg/fileservice/qcloud_sdk.go)
- [pkg/fileservice/qcloud_sdk_test.go](pkg/fileservice/qcloud_sdk_test.go)
- [pkg/fileservice/remote_cache.go](pkg/fileservice/remote_cache.go)
- [pkg/fileservice/remote_cache_test.go](pkg/fileservice/remote_cache_test.go)
- [pkg/fileservice/retry.go](pkg/fileservice/retry.go)
- [pkg/fileservice/retryable_reader.go](pkg/fileservice/retryable_reader.go)
- [pkg/fileservice/retryable_reader_test.go](pkg/fileservice/retryable_reader_test.go)
- [pkg/fileservice/s3_fs.go](pkg/fileservice/s3_fs.go)
- [pkg/fileservice/s3_fs_test.go](pkg/fileservice/s3_fs_test.go)
- [pkg/fileservice/sub_path.go](pkg/fileservice/sub_path.go)
- [pkg/frontend/get_object.go](pkg/frontend/get_object.go)
- [pkg/frontend/get_object_test.go](pkg/frontend/get_object_test.go)
- [pkg/frontend/sidecar_offload.go](pkg/frontend/sidecar_offload.go)
- [pkg/frontend/sidecar_offload_test.go](pkg/frontend/sidecar_offload_test.go)
- [pkg/objectio/block.go](pkg/objectio/block.go)
- [pkg/objectio/buffer.go](pkg/objectio/buffer.go)
- [pkg/objectio/cache.go](pkg/objectio/cache.go)
- [pkg/objectio/column.go](pkg/objectio/column.go)
- [pkg/objectio/const.go](pkg/objectio/const.go)
- [pkg/objectio/constructors.go](pkg/objectio/constructors.go)
- [pkg/objectio/extent.go](pkg/objectio/extent.go)
- [pkg/objectio/funcs.go](pkg/objectio/funcs.go)
- [pkg/objectio/meta.go](pkg/objectio/meta.go)
- [pkg/objectio/object.go](pkg/objectio/object.go)
- [pkg/objectio/object_stats.go](pkg/objectio/object_stats.go)
- [pkg/objectio/object_stats_test.go](pkg/objectio/object_stats_test.go)
- [pkg/objectio/reader.go](pkg/objectio/reader.go)
- [pkg/objectio/types.go](pkg/objectio/types.go)
- [pkg/objectio/versions.go](pkg/objectio/versions.go)
- [pkg/objectio/writer.go](pkg/objectio/writer.go)
- [pkg/objectio/writer_test.go](pkg/objectio/writer_test.go)
- [pkg/proxy/ppv2.go](pkg/proxy/ppv2.go)
- [pkg/proxy/ppv2_test.go](pkg/proxy/ppv2_test.go)
- [pkg/sql/foreigntvf/esql.go](pkg/sql/foreigntvf/esql.go)
- [pkg/vm/engine/tae/db/gc/v3/deleter.go](pkg/vm/engine/tae/db/gc/v3/deleter.go)
- [pkg/vm/engine/tae/db/gc/v3/deleter_test.go](pkg/vm/engine/tae/db/gc/v3/deleter_test.go)

</details>



## Purpose and Scope

The File Service subsystem provides a unified abstraction layer for file storage operations across different backends (S3, local filesystem, memory) with a sophisticated multi-tier caching system. This layer decouples storage logic from the rest of the system, enabling transparent access to data regardless of its physical location. The file service is used throughout MatrixOne for storing and retrieving data objects, transaction logs, and metadata.

For information about how file services are used by the storage engine, see [Local TAE and Checkpointing](#4.2). For details on distributed transaction coordination that uses file services, see [Distributed Transaction Engine (disttae)](#4.1).

## FileService Interface and Core Abstractions

### FileService Interface

The `FileService` interface defines the contract for all storage implementations. It provides a write-once, read-many abstraction with the following key operations:

```mermaid
graph TB
    FileService["FileService Interface"]
    
    FileService --> Write["Write(ctx, IOVector)"]
    FileService --> Read["Read(ctx, *IOVector)"]
    FileService --> ReadCache["ReadCache(ctx, *IOVector)"]
    FileService --> List["List(ctx, dirPath)"]
    FileService --> Delete["Delete(ctx, ...filePaths)"]
    FileService --> StatFile["StatFile(ctx, filePath)"]
    FileService --> PrefetchFile["PrefetchFile(ctx, filePath)"]
    FileService --> Name["Name() string"]
    FileService --> Cost["Cost() *CostAttr"]
    FileService --> Close["Close(ctx)"]
```

**FileService Interface Operations**

Sources: [pkg/fileservice/file_service.go:33-73]()

| Method | Purpose | Returns Error If |
|--------|---------|------------------|
| `Write(ctx, IOVector)` | Writes a new file atomically | File already exists (`ErrFileExisted`), size mismatch |
| `Read(ctx, *IOVector)` | Reads file data to fill IOEntries | File not found, unexpected EOF, empty range |
| `ReadCache(ctx, *IOVector)` | Reads only from cache layers | Empty vector |
| `List(ctx, dirPath)` | Lists entries in a directory | - |
| `Delete(ctx, ...filePaths)` | Deletes one or more files | File not found |
| `StatFile(ctx, filePath)` | Returns file metadata | File not found |
| `PrefetchFile(ctx, filePath)` | Prefetches file into cache | - |

### IOVector and IOEntry

The `IOVector` structure represents a batch of I/O operations on a single file, while `IOEntry` represents an individual read or write operation at a specific offset:

```mermaid
graph LR
    IOVector["IOVector"]
    IOEntry["IOEntry"]
    
    IOVector --> FilePath["FilePath: string"]
    IOVector --> Entries["Entries: []IOEntry"]
    IOVector --> ExpireAt["ExpireAt: time.Time"]
    IOVector --> Policy["Policy: Policy flags"]
    IOVector --> Caches["Caches: []IOVectorCache"]
    
    IOEntry --> Offset["Offset: int64"]
    IOEntry --> Size["Size: int64"]
    IOEntry --> Data["Data: []byte"]
    IOEntry --> WriterForRead["WriterForRead: io.Writer"]
    IOEntry --> ReadCloserForRead["ReadCloserForRead: *io.ReadCloser"]
    IOEntry --> ReaderForWrite["ReaderForWrite: io.Reader"]
    IOEntry --> CachedData["CachedData: fscache.Data"]
    IOEntry --> ToCacheData["ToCacheData: func"]
```

**IOVector and IOEntry Structure**

Sources: [pkg/fileservice/file_service.go:88-170]()

The `IOVector` supports flexible I/O patterns:
- **Batch operations**: Multiple entries in a single vector are processed together [pkg/fileservice/file_service.go:103]()
- **Scattered I/O**: Entries can specify arbitrary offsets (gaps are zero-filled on write) [pkg/fileservice/file_service.go:119]()
- **Multiple output modes**: Data can be written to byte slices, `io.Writer`, or `io.ReadCloser` [pkg/fileservice/file_service.go:129-136]()
- **Cache integration**: `ToCacheData` callback enables custom cache data construction [pkg/fileservice/file_service.go:162]()

## FileService Implementations

### Implementation Hierarchy

```mermaid
graph TB
    FileService["&lt;&lt;interface&gt;&gt;<br/>FileService"]
    
    S3FS["S3FS<br/>S3-backed storage"]
    LocalFS["LocalFS<br/>Local filesystem"]
    LocalETLFS["LocalETLFS<br/>ETL-optimized local"]
    MemoryFS["MemoryFS<br/>In-memory storage"]
    FileServices["FileServices<br/>Multiplexer"]
    SubPathFS["subPathFS<br/>Path prefix wrapper"]
    
    FileService -.implements.- S3FS
    FileService -.implements.- LocalFS
    FileService -.implements.- LocalETLFS
    FileService -.implements.- MemoryFS
    FileService -.implements.- FileServices
    FileService -.implements.- SubPathFS
    
    S3FS --> ObjectStorage["ObjectStorage interface"]
    ObjectStorage --> AwsSDKv2["AwsSDKv2"]
    ObjectStorage --> AliyunSDK["AliyunSDK"]
    ObjectStorage --> MinioSDK["MinioSDK"]
    ObjectStorage --> QCloudSDK["QCloudSDK"]
    ObjectStorage --> diskObjectStorage["diskObjectStorage"]
    
    S3FS --> MemCache["MemCache"]
    S3FS --> DiskCache["DiskCache"]
    S3FS --> RemoteCache["RemoteCache"]
    
    LocalFS --> MemCache2["MemCache"]
    LocalFS --> DiskCache2["DiskCache"]
    LocalFS --> RemoteCache2["RemoteCache"]
```

**FileService Implementation Hierarchy**

Sources: [pkg/fileservice/s3_fs.go:44-65](), [pkg/fileservice/local_fs.go:49-71](), [pkg/fileservice/local_etl_fs.go:35-43](), [pkg/fileservice/memory_fs.go:32-40]()

### S3FS - S3-Backed Storage

The `S3FS` struct implements FileService with S3-compatible object storage as the backing store. It provides:

- **Multiple backend support**: AWS S3, MinIO, Aliyun OSS, Tencent Cloud, and disk-based storage [pkg/fileservice/s3_fs.go:90-134]()
- **Multi-tier caching**: Memory, disk, and remote cache layers [pkg/fileservice/s3_fs.go:50-52]()
- **Provider-side copy**: Efficient object copying when backends are compatible [pkg/fileservice/s3_fs.go:172-218]()
- **I/O deduplication**: Via `IOMerger` to avoid redundant reads [pkg/fileservice/s3_fs.go:57]()

Sources: [pkg/fileservice/s3_fs.go:44-60]()

### LocalFS - Local Filesystem Storage

The `LocalFS` struct implements FileService backed by the local filesystem with optional caching:

- **Checksummed I/O**: Optional per-block CRC32 framing for data integrity [pkg/fileservice/local_fs.go:65-69]()
- **Directory syncing**: Ensures durability via directory fsync operations [pkg/fileservice/local_fs.go:54]()
- **Disk-V2 Backend**: Supports a raw (checksum-free) format for compatibility with S3-on-disk [pkg/fileservice/local_fs.go:91-99]()
- **Startup Guard**: Fails fast if a raw service is pointed at CRC-framed data [pkg/fileservice/local_fs.go:156-160]()

Sources: [pkg/fileservice/local_fs.go:49-69]()

### LocalETLFS - ETL-Optimized Local Storage

The `LocalETLFS` is a simplified local filesystem implementation optimized for ETL (Extract, Transform, Load) operations:

- **No checksums**: Removes checksum overhead for performance [pkg/fileservice/local_etl_fs.go:35]()
- **No caching**: Direct filesystem access without cache layers [pkg/fileservice/local_etl_fs.go:40]()
- **Atomic Writes**: Uses temporary files and `os.Rename` to ensure atomic file creation [pkg/fileservice/local_etl_fs.go:145-192]()

Sources: [pkg/fileservice/local_etl_fs.go:35-90]()

## Multi-Tier Caching Architecture

### Cache Hierarchy

The caching system implements a multi-tier hierarchy that transparently serves data from the fastest available source:

```mermaid
graph TB
    Request["Read Request<br/>(IOVector)"]
    
    VectorCache["Vector-specific Caches<br/>(IOVector.Caches)"]
    MemCache["MemCache<br/>(fifocache.DataCache)"]
    DiskCache["DiskCache<br/>(fifocache.Cache + filesystem)"]
    RemoteCache["RemoteCache<br/>(Query Service RPC)"]
    IOMerger["IOMerger<br/>(Deduplication)"]
    Storage["Storage Backend<br/>(S3/LocalFS)"]
    
    Request --> VectorCache
    VectorCache -->|miss| MemCache
    MemCache -->|miss| DiskCache
    DiskCache -->|miss| RemoteCache
    RemoteCache -->|miss| IOMerger
    IOMerger -->|initiate| Storage
    IOMerger -->|wait| MemCache
    
    Storage -->|backfill| DiskCache
    DiskCache -->|backfill| MemCache
    MemCache -->|backfill| VectorCache
    
    Storage -.update.-> RemoteCache
```

**Multi-Tier Cache Read Path**

Sources: [pkg/fileservice/s3_fs.go:50-52](), [pkg/fileservice/local_fs.go:56-58]()

### Memory Cache

The `MemCache` provides fast in-memory caching using a FIFO eviction policy:

**Key characteristics:**
- **FIFO eviction**: Policy managed by `fifocache.DataCache` [pkg/fileservice/mem_cache.go:36]()
- **Backing Size Reservation**: Accounts for allocated buffers before insertion to prevent memory pressure spikes [pkg/fileservice/mem_cache.go:78-82]()
- **Pressure Management**: Allows setting target capacity percentages by owner to handle memory pressure [pkg/fileservice/mem_cache.go:139-163]()
- **Idle Data Recycling**: Keeps native buffers (jemalloc size classes) to avoid re-allocation overhead [pkg/fileservice/mem_cache.go:55-60]()

Sources: [pkg/fileservice/mem_cache.go:35-60]()

### Disk Cache

The `DiskCache` provides persistent local caching on disk with capacity management:

**Key features:**
- **FIFO eviction**: Tracks files via `fifocache.Cache` [pkg/fileservice/disk_cache.go:55]()
- **Read Generations**: Tracks open file handles to safely handle eviction while readers are active [pkg/fileservice/disk_cache.go:81-84]()
- **Async Loading**: Scans existing cache directory on startup without blocking service availability [pkg/fileservice/disk_cache.go:202-206]()
- **I/O Sync**: Uses `file.Sync()` to ensure cache durability before publication [pkg/fileservice/disk_cache.go:142]()

Sources: [pkg/fileservice/disk_cache.go:42-89]()

## ObjectIO Format and Storage SDKs

### ObjectIO Writer

The `objectio` package provides high-level utilities for writing columnar data to the File Service.

- **Write Arena**: Off-heap buffer management using `mpool` to keep Go heap small [pkg/objectio/writer.go:48-57]()
- **LZ4 Compression**: Integrated compression for column blocks [pkg/objectio/writer.go:159-160]()
- **Special Column Layouts**: Resolves mappings for special columns like CommitTS or Abort bits [pkg/objectio/funcs.go:174-182]()

Sources: [pkg/objectio/writer.go:50-181]()

### Metadata Caching

Metadata (ObjectMeta, BloomFilters) is cached separately from raw data to ensure critical index information stays hot.

- **MetaCache**: A dedicated `fifocache` instance for metadata bytes [pkg/objectio/cache.go:78]()
- **Stampede Prevention**: Uses `metaLoadGroup` to deduplicate concurrent loads for the same metadata key [pkg/objectio/cache.go:87-91]()
- **Pressure Eviction**: Explicitly triggers metadata eviction when system memory is low [pkg/objectio/cache.go:218-248]()

Sources: [pkg/objectio/cache.go:46-117]()

### SDK Integration

Backends are abstracted via `ObjectStorage` interface, with specialized SDK implementations:

| Implementation | File | Role |
|----------------|------|------|
| `AwsSDKv2` | `pkg/fileservice/aws_sdk_v2.go` | AWS S3 and S3-compatible backend |
| `MinioSDK` | `pkg/fileservice/minio_sdk.go` | MinIO specific support (Signature V2) |
| `AliyunSDK` | `pkg/fileservice/aliyun_sdk.go` | Alibaba Cloud OSS support |
| `QCloudSDK` | `pkg/fileservice/qcloud_sdk.go` | Tencent Cloud COS support |
| `HDFS` | `pkg/fileservice/hdfs.go` | HDFS backend integration |

Sources: [pkg/fileservice/s3_fs.go:90-134]()

## Data Flow: Natural Language to Code Entity

The following diagram maps the high-level storage concepts to the specific Go structs and interfaces in the MatrixOne codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["Application Read/Write Request"]
        LogicFile["Logical File (e.g., 's3:data/obj1')"]
        CacheTiers["Multi-tier Caching"]
        PhysicalStorage["Physical Cloud/Local Storage"]
    end

    subgraph "Code Entity Space"
        IOV["fileservice.IOVector"]
        IOE["fileservice.IOEntry"]
        FS["fileservice.FileService (Interface)"]
        S3FS["fileservice.S3FS (Struct)"]
        LFS["fileservice.LocalFS (Struct)"]
        MemC["fileservice.MemCache (Struct)"]
        DiskC["fileservice.DiskCache (Struct)"]
        ObjS["fileservice.ObjectStorage (Interface)"]
        AWS["fileservice.AwsSDKv2 (Struct)"]
    end

    UserReq --> IOV
    IOV --> IOE
    LogicFile --> FS
    FS --> S3FS
    FS --> LFS
    CacheTiers --> MemC
    CacheTiers --> DiskC
    PhysicalStorage --> ObjS
    ObjS --> AWS
```

Sources: [pkg/fileservice/file_service.go:33-115](), [pkg/fileservice/s3_fs.go:44-60](), [pkg/fileservice/mem_cache.go:35-40](), [pkg/fileservice/disk_cache.go:42-55]()

### ObjectIO Read Execution

The execution flow for reading a specific block of columnar data:

```mermaid
sequenceDiagram
    participant Caller
    participant Funcs as objectio.ReadOneBlock
    participant FS as fileservice.FileService
    participant Cache as objectio.metaCache

    Caller->>Funcs: ReadOneBlock(blk, seqnums, typs)
    Funcs->>Funcs: ResolveSpecialColumnLayout(blkmeta)
    loop For each seqnum
        Funcs->>Funcs: newColumnIOEntry(extent)
    end
    Funcs->>FS: Read(ctx, &ioVec)
    FS->>FS: Check Caches (Mem/Disk/Remote)
    FS-->>Funcs: Data filled in IOEntries
    Funcs->>Funcs: NewConstNull (if seqnum > max)
    Funcs-->>Caller: fileservice.IOVector
```

Sources: [pkg/objectio/funcs.go:122-205](), [pkg/objectio/funcs.go:228-246]()

## Summary of Storage Backends

| Backend Type | Implementation | Key Source Files |
| :--- | :--- | :--- |
| **S3 (Cloud)** | `S3FS` | [pkg/fileservice/s3_fs.go]() |
| **Local Disk** | `LocalFS` | [pkg/fileservice/local_fs.go]() |
| **ETL (Raw)** | `LocalETLFS` | [pkg/fileservice/local_etl_fs.go]() |
| **Memory** | `MemoryFS` | [pkg/fileservice/memory_fs.go]() |
| **Multiplexer**| `FileServices` | [pkg/fileservice/file_services.go]() |

Sources: [pkg/fileservice/s3_fs.go:44](), [pkg/fileservice/local_fs.go:49](), [pkg/fileservice/local_etl_fs.go:35](), [pkg/fileservice/memory_fs.go:32]()

---

# Page: Snapshot, PITR, and Backup

# Snapshot, PITR, and Backup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/backup/backup.go](pkg/backup/backup.go)
- [pkg/backup/backup_test.go](pkg/backup/backup_test.go)
- [pkg/backup/fs.go](pkg/backup/fs.go)
- [pkg/backup/fs_test.go](pkg/backup/fs_test.go)
- [pkg/backup/tae.go](pkg/backup/tae.go)
- [pkg/backup/tae_parallel_copy_test.go](pkg/backup/tae_parallel_copy_test.go)
- [pkg/backup/types.go](pkg/backup/types.go)
- [pkg/backup/types_test.go](pkg/backup/types_test.go)
- [pkg/backup/utils.go](pkg/backup/utils.go)
- [pkg/frontend/backup.go](pkg/frontend/backup.go)
- [pkg/frontend/clone.go](pkg/frontend/clone.go)
- [pkg/frontend/clone_database_source.go](pkg/frontend/clone_database_source.go)
- [pkg/frontend/clone_database_source_test.go](pkg/frontend/clone_database_source_test.go)
- [pkg/frontend/clone_test.go](pkg/frontend/clone_test.go)
- [pkg/frontend/data_branch_privilege.go](pkg/frontend/data_branch_privilege.go)
- [pkg/frontend/data_branch_privilege_test.go](pkg/frontend/data_branch_privilege_test.go)
- [pkg/frontend/pitr.go](pkg/frontend/pitr.go)
- [pkg/frontend/pitr_test.go](pkg/frontend/pitr_test.go)
- [pkg/frontend/snapshot.go](pkg/frontend/snapshot.go)
- [pkg/frontend/snapshot_restore_with_ts.go](pkg/frontend/snapshot_restore_with_ts.go)
- [pkg/frontend/snapshot_test.go](pkg/frontend/snapshot_test.go)
- [pkg/sql/parsers/tree/backup.go](pkg/sql/parsers/tree/backup.go)
- [pkg/sql/parsers/tree/clone.go](pkg/sql/parsers/tree/clone.go)
- [pkg/sql/parsers/tree/clone_test.go](pkg/sql/parsers/tree/clone_test.go)
- [pkg/sql/plan/build_table_clone.go](pkg/sql/plan/build_table_clone.go)
- [pkg/sql/plan/function/ctl/cmd_disk_cleaner.go](pkg/sql/plan/function/ctl/cmd_disk_cleaner.go)
- [pkg/tests/issues/issue_27055_test.go](pkg/tests/issues/issue_27055_test.go)
- [pkg/vm/engine/cmd_util/type.go](pkg/vm/engine/cmd_util/type.go)
- [pkg/vm/engine/tae/catalog/catalogreplay.go](pkg/vm/engine/tae/catalog/catalogreplay.go)
- [pkg/vm/engine/tae/db/gc/v3/check.go](pkg/vm/engine/tae/db/gc/v3/check.go)
- [pkg/vm/engine/tae/db/gc/v3/checkpoint.go](pkg/vm/engine/tae/db/gc/v3/checkpoint.go)
- [pkg/vm/engine/tae/db/gc/v3/cleaner_test.go](pkg/vm/engine/tae/db/gc/v3/cleaner_test.go)
- [pkg/vm/engine/tae/db/gc/v3/diskcleaner.go](pkg/vm/engine/tae/db/gc/v3/diskcleaner.go)
- [pkg/vm/engine/tae/db/gc/v3/exec_v1.go](pkg/vm/engine/tae/db/gc/v3/exec_v1.go)
- [pkg/vm/engine/tae/db/gc/v3/mock_cleaner.go](pkg/vm/engine/tae/db/gc/v3/mock_cleaner.go)
- [pkg/vm/engine/tae/db/gc/v3/types.go](pkg/vm/engine/tae/db/gc/v3/types.go)
- [pkg/vm/engine/tae/db/gc/v3/util.go](pkg/vm/engine/tae/db/gc/v3/util.go)
- [pkg/vm/engine/tae/db/gc/v3/window.go](pkg/vm/engine/tae/db/gc/v3/window.go)
- [pkg/vm/engine/tae/db/gc/v3/window_test.go](pkg/vm/engine/tae/db/gc/v3/window_test.go)
- [pkg/vm/engine/tae/logtail/backup.go](pkg/vm/engine/tae/logtail/backup.go)
- [pkg/vm/engine/tae/logtail/snapshot.go](pkg/vm/engine/tae/logtail/snapshot.go)
- [pkg/vm/engine/tae/logtail/snapshot_test.go](pkg/vm/engine/tae/logtail/snapshot_test.go)
- [pkg/vm/engine/tae/rpc/handle_debug.go](pkg/vm/engine/tae/rpc/handle_debug.go)
- [pkg/vm/engine/tae/tables/table_scan.go](pkg/vm/engine/tae/tables/table_scan.go)
- [test/distributed/cases/dml/checkpoint/checkpoint.result](test/distributed/cases/dml/checkpoint/checkpoint.result)
- [test/distributed/cases/dml/checkpoint/checkpoint.test](test/distributed/cases/dml/checkpoint/checkpoint.test)
- [test/distributed/cases/util/check.result](test/distributed/cases/util/check.result)
- [test/distributed/cases/util/check.sql](test/distributed/cases/util/check.sql)

</details>



MatrixOne provides a robust suite of recovery and data protection mechanisms including named snapshots, Point-in-Time Recovery (PITR), database/table cloning, and physical backups. These features leverage the underlying MVCC storage and S3-backed object lifecycle to provide historical data access and cluster-wide recovery.

## 1. Snapshot Management

Snapshots in MatrixOne are logical pointers to a specific system timestamp (`TS`). They allow users to query historical data or restore the system to a previous state.

### Implementation Details
Snapshots are categorized by levels: `CLUSTER`, `ACCOUNT`, `DATABASE`, and `TABLE` [pkg/vm/engine/tae/logtail/snapshot.go:47-52](). Metadata for snapshots is stored in the system catalog table `mo_catalog.mo_snapshots` [pkg/frontend/snapshot.go:56-64]().

Key metadata includes:
- `snapshot_id`: A unique UUID.
- `sname`: The user-defined snapshot name.
- `ts`: The physical timestamp (nanoseconds) associated with the snapshot.
- `level`: The scope of the snapshot.
- `obj_id`: The internal ID of the target object (e.g., Table ID or Account ID).

### Data Flow for Snapshot Creation
When a `CREATE SNAPSHOT` statement is executed:
1. The frontend validates the snapshot name and scope [pkg/frontend/snapshot.go:129-160]().
2. It retrieves the current TSO (Timestamp Oracle) value or uses a provided timestamp.
3. A record is inserted into `mo_catalog.mo_snapshots` via a background executor [pkg/frontend/snapshot.go:56-64]().

**Sources:** [pkg/frontend/snapshot.go:49-89](), [pkg/vm/engine/tae/logtail/snapshot.go:55-64]()

---

## 2. Point-in-Time Recovery (PITR)

PITR allows recovery to any specific nanosecond within a retention window. Unlike snapshots, which are discrete points, PITR is a continuous protection policy.

### PITR Configuration
PITR is managed via the `mo_catalog.mo_pitr` table [pkg/frontend/pitr.go:40-54]().
- **Retention Period**: Defined by `pitr_length` and `pitr_unit` (e.g., `h` for hours, `d` for days) [pkg/vm/engine/tae/logtail/snapshot.go:76-82]().
- **GC Protection**: The `checkpointCleaner` in the TAE storage engine respects PITR windows. Objects needed for a PITR window are protected from Garbage Collection (GC) [pkg/vm/engine/tae/db/gc/v3/checkpoint.go:115-123]().

### Code Entity Mapping: PITR Logic
The following diagram illustrates how PITR requests are handled and how they interact with the storage engine's GC protection.

```mermaid
graph TD
    subgraph "Frontend Layer"
        P_REC["pitrRecord (struct)"]
        SQL_C["getSqlForCreatePitr"]
        VAL["checkPitrInValidDurtion"]
    end

    subgraph "Storage Layer (TAE)"
        CLEANER["checkpointCleaner (struct)"]
        PROT["backupProtection (struct)"]
        GC["GCWindow (struct)"]
    end

    SQL_C --> P_REC
    VAL --> P_REC
    P_REC -- "Metadata Persistence" --> MO_PITR[("mo_catalog.mo_pitr")]
    MO_PITR -- "GC Constraints" --> CLEANER
    CLEANER -- "Lock TS" --> PROT
    PROT -- "Define Window" --> GC
```
**Sources:** [pkg/frontend/pitr.go:80-94](), [pkg/vm/engine/tae/db/gc/v3/checkpoint.go:47-123](), [pkg/vm/engine/tae/logtail/snapshot.go:92-106]()

---

## 3. Database and Table Cloning

Cloning creates a new database or table based on a historical state (either a named snapshot or a specific timestamp).

### Implementation
MatrixOne supports cloning via the `CREATE ... CLONE` syntax.
- **Timestamp-based**: `CREATE TABLE t2 CLONE t1 {MO_TS = <timestamp>}` [pkg/frontend/snapshot.go:74]().
- **Snapshot-based**: `CREATE TABLE t2 CLONE t1 {SNAPSHOT = <name>}` [pkg/frontend/snapshot.go:77]().

### Data Branching
Cloning often involves `DataBranch` logic, which ensures that the source data is protected during the clone operation. The `cloneReceipt` structure tracks the relationship between source and destination [pkg/frontend/clone.go:62-81]().

**Key Functions:**
- `lockNamedDataBranchCloneSnapshot`: Ensures a named snapshot remains valid during the clone [pkg/frontend/clone.go:141-161]().
- `validateTimestampDataBranchSourceIDs`: Verifies that the source timestamp is reachable and consistent for branching [pkg/frontend/clone.go:163-178]().

**Sources:** [pkg/frontend/clone.go:51-81](), [pkg/frontend/snapshot.go:74-79]()

---

## 4. Backup and Restore

MatrixOne supports physical backups of the TAE storage layer, enabling full cluster recovery.

### TAE Backup Workflow
The backup process involves identifying all required S3 objects (blocks and checkpoints) and copying them to a destination `FileService`.

1. **Trigger**: Executed via `mo_ctl('dn', 'Backup', '')` [pkg/backup/tae.go:101]().
2. **File Identification**: `getFileNames` parses the results from the TN (Transaction Node) to list all data files and checkpoints required for the current state [pkg/backup/tae.go:59-85]().
3. **Parallel Copy**: The `parallelCopyData` function utilizes a `ParallelJobScheduler` to transfer objects from source to destination storage [pkg/backup/tae.go:146-163]().
4. **Protection**: A `backupProtectionManager` is used to prevent the GC from deleting files while the backup is in progress [pkg/backup/tae.go:119-123]().

### Code Entity Mapping: Backup Execution
This diagram shows the relationship between the backup utility and the TAE engine components.

```mermaid
graph LR
    subgraph "Backup Utility (pkg/backup)"
        B_DATA["BackupData()"]
        P_COPY["parallelCopyData()"]
        JOB["tasks.Job"]
    end

    subgraph "TAE Storage (pkg/vm/engine/tae)"
        CTL["ctl.Result"]
        CKP["checkpoint.Runner"]
        FS["fileservice.FileService"]
    end

    B_DATA -- "Call mo_ctl" --> CTL
    CTL -- "List Files" --> CKP
    B_DATA -- "Init" --> P_COPY
    P_COPY -- "Spawn" --> JOB
    JOB -- "Read/Write" --> FS
```
**Sources:** [pkg/backup/tae.go:87-126](), [pkg/backup/tae.go:163-184](), [pkg/vm/engine/tae/rpc/handle_debug.go:62-74]()

---

## 5. System Catalog Restore Policies

During a restore operation, MatrixOne applies specific policies to `mo_catalog` tables to maintain consistency. These are defined in `systemCatalogRestorePolicies` [pkg/frontend/snapshot.go:100-157]():

| Policy | Description | Examples |
| :--- | :--- | :--- |
| `systemCatalogRestoreSkip` | Table is not copied; it is either rebuilt or irrelevant for restore. | `mo_database`, `mo_tables`, `mo_account` |
| `systemCatalogRestoreCopy` | Table is copied verbatim from the snapshot. | `mo_user`, `mo_role`, `mo_cdc_task` |
| `systemCatalogRestoreCopyThenTransform` | Table is copied but requires ID mapping/transformation. | `mo_role_privs` |

**Sources:** [pkg/frontend/snapshot.go:100-157]()

---

# Page: Distributed Coordination

# Distributed Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/cnservice/server.go](pkg/cnservice/server.go)
- [pkg/cnservice/server_heartbeat.go](pkg/cnservice/server_heartbeat.go)
- [pkg/cnservice/server_task.go](pkg/cnservice/server_task.go)
- [pkg/cnservice/types.go](pkg/cnservice/types.go)
- [pkg/frontend/test/txn_mock.go](pkg/frontend/test/txn_mock.go)
- [pkg/hakeeper/rsm.go](pkg/hakeeper/rsm.go)
- [pkg/hakeeper/rsm_test.go](pkg/hakeeper/rsm_test.go)
- [pkg/logservice/client.go](pkg/logservice/client.go)
- [pkg/logservice/client_test.go](pkg/logservice/client_test.go)
- [pkg/logservice/config.go](pkg/logservice/config.go)
- [pkg/logservice/config_test.go](pkg/logservice/config_test.go)
- [pkg/logservice/hakeeper_client.go](pkg/logservice/hakeeper_client.go)
- [pkg/logservice/hakeeper_client_test.go](pkg/logservice/hakeeper_client_test.go)
- [pkg/logservice/service.go](pkg/logservice/service.go)
- [pkg/logservice/service_bootstrap.go](pkg/logservice/service_bootstrap.go)
- [pkg/logservice/service_bootstrap_test.go](pkg/logservice/service_bootstrap_test.go)
- [pkg/logservice/service_commands.go](pkg/logservice/service_commands.go)
- [pkg/logservice/service_commands_test.go](pkg/logservice/service_commands_test.go)
- [pkg/logservice/service_test.go](pkg/logservice/service_test.go)
- [pkg/logservice/shardinfo.go](pkg/logservice/shardinfo.go)
- [pkg/logservice/shardinfo_test.go](pkg/logservice/shardinfo_test.go)
- [pkg/logservice/store.go](pkg/logservice/store.go)
- [pkg/logservice/store_hakeeper_check.go](pkg/logservice/store_hakeeper_check.go)
- [pkg/logservice/store_hakeeper_check_test.go](pkg/logservice/store_hakeeper_check_test.go)
- [pkg/logservice/store_test.go](pkg/logservice/store_test.go)
- [pkg/logservice/testclient.go](pkg/logservice/testclient.go)
- [pkg/logservice/zombie_repro_test.go](pkg/logservice/zombie_repro_test.go)
- [pkg/pb/logservice/logservice.go](pkg/pb/logservice/logservice.go)
- [pkg/pb/logservice/logservice.pb.go](pkg/pb/logservice/logservice.pb.go)
- [pkg/pb/logservice/logservice_test.go](pkg/pb/logservice/logservice_test.go)
- [pkg/proxy/bootstrap.go](pkg/proxy/bootstrap.go)
- [pkg/proxy/bootstrap_test.go](pkg/proxy/bootstrap_test.go)
- [pkg/proxy/server.go](pkg/proxy/server.go)
- [pkg/sql/compile/compileService.go](pkg/sql/compile/compileService.go)
- [pkg/sql/compile/reuse.go](pkg/sql/compile/reuse.go)
- [pkg/txn/client/client.go](pkg/txn/client/client.go)
- [pkg/txn/client/client_test.go](pkg/txn/client/client_test.go)
- [pkg/txn/client/operator.go](pkg/txn/client/operator.go)
- [pkg/txn/client/operator_test.go](pkg/txn/client/operator_test.go)
- [pkg/txn/client/types.go](pkg/txn/client/types.go)
- [pkg/util/metric/v2/logservice.go](pkg/util/metric/v2/logservice.go)
- [pkg/vm/engine/entire_engine.go](pkg/vm/engine/entire_engine.go)
- [pkg/vm/engine/entire_engine_test.go](pkg/vm/engine/entire_engine_test.go)
- [proto/logservice.proto](proto/logservice.proto)

</details>



## Purpose and Scope

This page provides an overview of MatrixOne's distributed coordination mechanisms, which enable multiple CN (Compute Node), TN (Transaction Node), and LOG service nodes to operate as a coherent cluster. The coordination system maintains cluster state, provides globally consistent timestamps, detects node failures, schedules remedial actions, and ensures high availability.

Key coordination components covered:
- **Log Service**: Raft-based replicated log storage (detailed in [Log Service and HAKeeper](#5.1))
- **HAKeeper**: Replicated state machine for cluster management (detailed in [Log Service and HAKeeper](#5.1))
- **Timestamp Oracle (TSO)**: Provides monotonically increasing timestamps (detailed in [Log Service and HAKeeper](#5.1))
- **CN Service Orchestration**: Task management and heartbeat mechanisms (detailed in [CN Service Orchestration](#5.2))
- **RPC Framework (morpc)**: The communication layer for all inter-service coordination (detailed in [RPC Framework (morpc)](#5.3))

For details on transaction processing and storage engine coordination, see page 4 (Storage and Transaction Management).

Sources: [pkg/logservice/service.go:62-95](), [pkg/cnservice/server.go:76-88]()

## Architecture Overview

MatrixOne uses a centralized coordination architecture where the Log Service acts as the coordination hub. The coordination system is built on:

1. **Log Service** - Raft-based replicated log storage and RPC endpoint.
2. **HAKeeper** - Replicated state machine running in a special Raft shard (ShardID=0).
3. **Timestamp Oracle (TSO)** - Global timestamp allocation within HAKeeper.
4. **Heartbeat Protocol** - Periodic health checks and command distribution via `CNStoreHeartbeat`, `TNStoreHeartbeat`, and `LogStoreHeartbeat`.
5. **Task Service** - Background job scheduling and execution managed by `taskservice.TaskService`.

### Service Types and Coordination

MatrixOne deploys three service types from a single binary, configured via the `mo-service` entry point.

| Service Type | Primary Role | Key Coordination Tasks |
|--------------|--------------|------------------------|
| **LOG** | Coordination hub, WAL storage | Runs HAKeeper, TSO, manages Raft shards via `dragonboat.NodeHost` |
| **TN** | Transaction processing, storage | Sends heartbeats, executes schedule commands, writes WAL to Log Service |
| **CN** | Query execution, frontend | Sends heartbeats, runs `TaskRunner`, requests timestamps from TSO |

### Coordination Architecture Diagram
This diagram bridges the conceptual coordination flow to the specific code entities responsible for cluster state.

```mermaid
graph TB
    subgraph "CN Service Node"
        CN["cnservice.Service"]
        CNHB["heartbeat worker<br/>(server_heartbeat.go)"]
        CNClient["CNHAKeeperClient"]
        CNTask["taskservice.TaskRunner"]
    end
    
    subgraph "Log Service Cluster (Raft)"
        LogSvc["logservice.Service"]
        LogStore["logservice.store"]
        NH["dragonboat.NodeHost"]
        
        subgraph "HAKeeper Shard (ID: 0)"
            RSM["hakeeper.stateMachine"]
            TSO["allocateID (TSO)"]
            Coord["checkers.Coordinator"]
            Sched["task.Scheduler"]
        end
        
        LogSvc --> LogStore
        LogStore --> NH
        NH --> RSM
        RSM --> TSO
        RSM --> Coord
        RSM --> Sched
    end
    
    subgraph "TN Service Node"
        TN["tnservice.Service"]
        TNClient["TNHAKeeperClient"]
    end

    CNHB --> CNClient
    CNClient -.->|"Heartbeat + Command Request"| LogSvc
    TNClient -.->|"Heartbeat + Command Request"| LogSvc
    LogSvc -.->|"CommandBatch"| CNClient
    LogSvc -.->|"CommandBatch"| TNClient
    
    CNTask -.->|"Fetch Tasks"| Sched
```
Sources: [pkg/logservice/service.go:67-95](), [pkg/logservice/store.go:132-164](), [pkg/cnservice/server.go:153-180](), [pkg/hakeeper/rsm.go:66-85]()

## Coordination Components

### Log Service and HAKeeper
The Log Service runs on dedicated LOG nodes and serves as the coordination hub. It uses `dragonboat` for Raft consensus [pkg/logservice/store.go:70-117](). The HAKeeper state machine maintains the source of truth for the cluster topology, including the health status of all nodes and the mapping of shards to replicas.

For details, see [Log Service and HAKeeper](#5.1).

### Timestamp Oracle (TSO)
The TSO is embedded within the HAKeeper state machine. It provides monotonically increasing timestamps by managing a persistent high-water mark in the Raft log. Clients request timestamps via the `TsoUpdateRequest` method [pkg/pb/logservice/logservice.proto:92-124]().

### CN Service Orchestration
CN nodes are dynamic and stateless. They coordinate via a heartbeat mechanism [pkg/cnservice/server_heartbeat.go:1-50]() that reports their current workload and health to HAKeeper. In return, HAKeeper sends `CommandBatch` instructions, such as starting or stopping background tasks managed by the `TaskService` [pkg/cnservice/types.go:79-92]().

For details, see [CN Service Orchestration](#5.2).

### RPC Framework (morpc)
MatrixOne uses a custom RPC framework called `morpc` for all inter-service communication. It supports message multiplexing, stream-based communication, and pluggable codecs [pkg/common/morpc/types.go:1-100](). The `txn/rpc` layer builds upon `morpc` to provide transaction-specific communication between CN and TN nodes.

For details, see [RPC Framework (morpc)](#5.3).

## Heartbeat and Failure Recovery

The heartbeat protocol is the primary mechanism for failure detection.

### Heartbeat Flow
1. **Reporting**: Nodes send periodic heartbeats containing their `UUID`, `Tick` count, and current state (e.g., `metadata.CNStore`).
2. **Processing**: The Log Service proposes these heartbeats to the HAKeeper Raft shard.
3. **Analysis**: The HAKeeper `Coordinator` [pkg/logservice/store.go:186-190]() compares the node's last tick against the global tick.
4. **Action**: If a node exceeds the `LogStoreTimeout` or `CNStoreTimeout` [pkg/logservice/config.go:145-160](), it is marked as dead, and HAKeeper generates commands to migrate its replicas or tasks.

### Code Entity Space: Heartbeat Components
```mermaid
classDiagram
    class CNHAKeeperClient {
        <<interface>>
        SendCNHeartbeat(ctx, hb)
    }
    class LogStore {
        -nh *dragonboat.NodeHost
        -checker hakeeper.Coordinator
        -alloc hakeeper.IDAllocator
    }
    class stateMachine {
        -ClusterState
        -TsoID
        handleCNHeartbeat()
        handleTNHeartbeat()
    }
    class RPCRequest {
        +Method MethodType
        +CNHeartbeat CNStoreHeartbeat
    }

    CNHAKeeperClient ..> RPCRequest : wraps
    RPCRequest --> LogStore : received by
    LogStore --> stateMachine : proposed to
```
Sources: [pkg/logservice/hakeeper_client.go:185-200](), [pkg/logservice/store.go:132-164](), [pkg/hakeeper/rsm.go:200-250]()

## Cluster Bootstrap and Upgrade
The cluster bootstrap process initializes the HAKeeper and the system catalog. One Log Service node is designated to start the initial HAKeeper replica [pkg/logservice/service_bootstrap.go:1-50](). Once the HAKeeper is running, it coordinates the creation of the first TN shards and the initialization of system tables via the `bootstrap.Service` [pkg/cnservice/types.go:87-87]().

For details, see [Bootstrap and Schema Upgrade](#5.4).

## Configuration Summary
Coordination behavior is tuned via `HAKeeperClientConfig` and Log Service `Config`.

| Parameter | Default | File Reference |
|-----------|---------|----------------|
| `HeartbeatInterval` | 1s | [pkg/logservice/config.go:140]() |
| `CNStoreTimeout` | 30s | [pkg/logservice/config.go:158]() |
| `TNStoreTimeout` | 30s | [pkg/logservice/config.go:157]() |
| `LogStoreTimeout` | 30s | [pkg/logservice/config.go:156]() |

Sources: [pkg/logservice/config.go:140-160](), [pkg/logservice/hakeeper_client.go:38-60]()

---

# Page: Log Service and HAKeeper

# Log Service and HAKeeper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/clusterservice/cluster.go](pkg/clusterservice/cluster.go)
- [pkg/clusterservice/cluster_test.go](pkg/clusterservice/cluster_test.go)
- [pkg/clusterservice/selector.go](pkg/clusterservice/selector.go)
- [pkg/clusterservice/selector_test.go](pkg/clusterservice/selector_test.go)
- [pkg/clusterservice/types.go](pkg/clusterservice/types.go)
- [pkg/datasync/consumer_test.go](pkg/datasync/consumer_test.go)
- [pkg/datasync/entry.go](pkg/datasync/entry.go)
- [pkg/datasync/entry_test.go](pkg/datasync/entry_test.go)
- [pkg/datasync/producer_test.go](pkg/datasync/producer_test.go)
- [pkg/hakeeper/rsm.go](pkg/hakeeper/rsm.go)
- [pkg/hakeeper/rsm_test.go](pkg/hakeeper/rsm_test.go)
- [pkg/logservice/client.go](pkg/logservice/client.go)
- [pkg/logservice/client_test.go](pkg/logservice/client_test.go)
- [pkg/logservice/config.go](pkg/logservice/config.go)
- [pkg/logservice/config_test.go](pkg/logservice/config_test.go)
- [pkg/logservice/hakeeper_client.go](pkg/logservice/hakeeper_client.go)
- [pkg/logservice/hakeeper_client_test.go](pkg/logservice/hakeeper_client_test.go)
- [pkg/logservice/service.go](pkg/logservice/service.go)
- [pkg/logservice/service_bootstrap.go](pkg/logservice/service_bootstrap.go)
- [pkg/logservice/service_bootstrap_test.go](pkg/logservice/service_bootstrap_test.go)
- [pkg/logservice/service_commands.go](pkg/logservice/service_commands.go)
- [pkg/logservice/service_commands_test.go](pkg/logservice/service_commands_test.go)
- [pkg/logservice/service_test.go](pkg/logservice/service_test.go)
- [pkg/logservice/shardinfo.go](pkg/logservice/shardinfo.go)
- [pkg/logservice/shardinfo_test.go](pkg/logservice/shardinfo_test.go)
- [pkg/logservice/store.go](pkg/logservice/store.go)
- [pkg/logservice/store_hakeeper_check.go](pkg/logservice/store_hakeeper_check.go)
- [pkg/logservice/store_hakeeper_check_test.go](pkg/logservice/store_hakeeper_check_test.go)
- [pkg/logservice/store_test.go](pkg/logservice/store_test.go)
- [pkg/logservice/testclient.go](pkg/logservice/testclient.go)
- [pkg/logservice/zombie_repro_test.go](pkg/logservice/zombie_repro_test.go)
- [pkg/pb/logservice/logservice.go](pkg/pb/logservice/logservice.go)
- [pkg/pb/logservice/logservice.pb.go](pkg/pb/logservice/logservice.pb.go)
- [pkg/pb/logservice/logservice_test.go](pkg/pb/logservice/logservice_test.go)
- [pkg/pb/metadata/metadata.pb.go](pkg/pb/metadata/metadata.pb.go)
- [pkg/util/metric/v2/logservice.go](pkg/util/metric/v2/logservice.go)
- [pkg/vm/engine/disttae/route/route.go](pkg/vm/engine/disttae/route/route.go)
- [pkg/vm/engine/disttae/route/route_test.go](pkg/vm/engine/disttae/route/route_test.go)
- [pkg/vm/engine/tae/db/replay.go](pkg/vm/engine/tae/db/replay.go)
- [pkg/vm/engine/tae/logstore/driver/batchstoredriver/batchstore_test.go](pkg/vm/engine/tae/logstore/driver/batchstoredriver/batchstore_test.go)
- [pkg/vm/engine/tae/logstore/driver/batchstoredriver/replay.go](pkg/vm/engine/tae/logstore/driver/batchstoredriver/replay.go)
- [pkg/vm/engine/tae/logstore/driver/batchstoredriver/store.go](pkg/vm/engine/tae/logstore/driver/batchstoredriver/store.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/clientpool.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/clientpool.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/clientpool_test.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/clientpool_test.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/codec.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/codec.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/commit.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/commit.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/driver.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/driver.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/driver_test.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/driver_test.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/entry_test.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/entry_test.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/faker.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/faker.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/group_committer.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/group_committer.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/info.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/info.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/logentry.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/logentry.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/options.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/options.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/read.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/read.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/replay_test.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/replay_test.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/replayer.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/replayer.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/truncate.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/truncate.go)
- [pkg/vm/engine/tae/logstore/driver/logservicedriver/v1.go](pkg/vm/engine/tae/logstore/driver/logservicedriver/v1.go)
- [pkg/vm/engine/tae/logstore/driver/type.go](pkg/vm/engine/tae/logstore/driver/type.go)
- [pkg/vm/engine/tae/txn/txnimpl/replaystore.go](pkg/vm/engine/tae/txn/txnimpl/replaystore.go)
- [pkg/vm/engine/tae/txn/txnimpl/txn_test.go](pkg/vm/engine/tae/txn/txnimpl/txn_test.go)
- [proto/logservice.proto](proto/logservice.proto)
- [proto/metadata.proto](proto/metadata.proto)

</details>



## Purpose and Scope

The Log Service is MatrixOne's distributed Write-Ahead Log (WAL) and cluster coordination service. It provides:
- Replicated log storage for TN (Transaction Node) shards via Raft consensus.
- Timestamp Oracle (TSO) for globally ordered timestamps.
- HAKeeper for cluster state management, health checking, and command scheduling.
- ID Allocation for cluster-wide unique identifiers.

This document covers the Log Service architecture, HAKeeper's state management, and the interaction between the Log Service and other MatrixOne components (CN, TN).

Sources: [pkg/logservice/service.go:15-18](), [pkg/logservice/service.go:62-66](), [pkg/hakeeper/rsm.go:15-18]()

## Architecture Overview

The Log Service consists of three main layers: the Service layer (RPC interface), the store layer (Raft replica management), and the HAKeeper state machine (cluster coordination).

### Component Interaction Diagram
The following diagram associates natural language concepts with specific code entities.

```mermaid
graph TB
    subgraph "Log Service Node (mo-service)"
        Service["Service struct<br/>(service.go)"]
        Store["store struct<br/>(store.go)"]
        
        subgraph "Dragonboat NodeHost"
            NH["dragonboat.NodeHost"]
            
            subgraph "Log Shards"
                Shard1["stateMachine struct<br/>(rsm.go)"]
                Shard2["stateMachine struct<br/>(rsm.go)"]
            end
            
            subgraph "HAKeeper Shard (ID=0)"
                HAKeeper["stateMachine struct<br/>(hakeeper/rsm.go)"]
            end
        end
    end
    
    subgraph "External Clients"
        TNClient["TNHAKeeperClient"]
        CNClient["CNHAKeeperClient"]
        LogClient["Log Service Client<br/>(client.go)"]
    end
    
    Service -->|"handleRPCRequest()"| Store
    Store -->|"propose() / read()"| NH
    NH --> Shard1
    NH --> Shard2
    NH --> HAKeeper
    
    TNClient -->|"SendTNHeartbeat()"| Service
    CNClient -->|"SendCNHeartbeat()"| Service
    LogClient -->|"Append() / Read() / Truncate()"| Service
    
    HAKeeper -->|"CommandBatch"| TNClient
    HAKeeper -->|"CommandBatch"| CNClient
```

**Key Components:**
- `Service`: The RPC server handling requests from CN/TN nodes using `morpc` [pkg/logservice/service.go:67-78]().
- `store`: Manages Raft replicas and coordinates with the `dragonboat.NodeHost` [pkg/logservice/store.go:132-164]().
- `NodeHost`: The Raft consensus engine provided by the Dragonboat library [pkg/logservice/store.go:172-175]().
- `HAKeeper`: A special Raft shard (ShardID 0) that acts as the cluster's brain [pkg/hakeeper/rsm.go:66-69]().

Sources: [pkg/logservice/service.go:67-95](), [pkg/logservice/store.go:132-156](), [pkg/hakeeper/rsm.go:66-69]()

## Log Service Components

### Service Layer and RPC Handling
The `Service` struct registers handlers for various `MethodType` values defined in the protobuf specification.

| Method Type | Handler Function | Purpose |
|-------------|-----------------|---------|
| `APPEND` | `handleAppend` | Appends data to a log shard [pkg/logservice/service.go:432-443]() |
| `READ` | `handleRead` | Reads entries from a log shard [pkg/logservice/service.go:445-456]() |
| `TRUNCATE` | `handleTruncate` | Truncates log at a specific LSN [pkg/logservice/service.go:458-469]() |
| `TSO_UPDATE` | `handleTsoUpdate` | Requests new timestamps from the TSO [pkg/logservice/service.go:417-430]() |
| `CN_HEARTBEAT` | `handleCNHeartbeat` | Receives heartbeats from CN nodes [pkg/logservice/service.go:515-531]() |
| `TN_HEARTBEAT` | `handleTNHeartbeat` | Receives heartbeats from TN nodes [pkg/logservice/service.go:533-549]() |
| `GET_SCHEDULE_COMMANDS` | `handleGetScheduleCommands` | Polls HAKeeper for scheduled tasks [pkg/logservice/service.go:567-582]() |

Sources: [pkg/pb/logservice/logservice.pb.go:94-125](), [pkg/logservice/service.go:211-221]()

### Store Layer and Raft Management
The `store` struct encapsulates the `dragonboat.NodeHost`. It handles the lifecycle of log replicas and HAKeeper.

- **Replica Management**: Replicas are started via `startReplicas()` which loads metadata from disk and joins Raft groups [pkg/logservice/store.go:412-452]().
- **Consensus**: All writes to the log are proposed through Raft using `SyncPropose()` to ensure durability across the majority of replicas [pkg/logservice/store.go:500-519]().
- **LogDB**: MatrixOne uses `tan` or `pebble` as the underlying storage engine for Raft logs [pkg/logservice/store.go:79-86]().

Sources: [pkg/logservice/store.go:70-117](), [pkg/logservice/store.go:132-164]()

## HAKeeper: Cluster State Management

HAKeeper is a Raft-replicated state machine (`HAKeeperRSMState`) that manages the global view of the MatrixOne cluster.

### State Machine Structure
The state machine tracks the health and configuration of all services.

```mermaid
classDiagram
    class HAKeeperRSMState {
        +uint64 Tick
        +uint64 NextID
        +LogState LogState
        +CNState CNState
        +TNState TNState
        +map~string,CommandBatch~ ScheduleState
        +ClusterInfo ClusterInfo
    }
    class CNState {
        +map~string,CNStoreInfo~ Stores
    }
    class TNState {
        +map~string,TNStoreInfo~ Stores
    }
    class LogState {
        +map~string,LogStoreInfo~ Stores
        +map~uint64,LogShardInfo~ Shards
    }
    HAKeeperRSMState *-- CNState
    HAKeeperRSMState *-- TNState
    HAKeeperRSMState *-- LogState
```

Sources: [pkg/pb/logservice/logservice.pb.go:1427-1456](), [pkg/hakeeper/rsm.go:66-69]()

### Health Checking and Heartbeats
Every node in the cluster (CN, TN, Log) sends periodic heartbeats to the HAKeeper.

- **Tick Advancement**: HAKeeper advances its internal logical clock (`Tick`) based on heartbeat arrivals [pkg/hakeeper/rsm.go:440-448]().
- **Timeout Detection**: The `hakeeper.Checker` compares the last heartbeat tick of a store against the current HAKeeper tick. If the difference exceeds the configured threshold (e.g., `CNStoreTimeout`), the store is marked as dead [pkg/logservice/store_test.go:69-97]().
- **Command Generation**: When the checker detects a failure or imbalance, it generates `ScheduleCommand` entries (e.g., `StartReplica`, `StopReplica`) which are delivered to the stores in subsequent heartbeat responses [pkg/logservice/hakeeper_client.go:153-160]().

Sources: [pkg/logservice/store.go:176-182](), [pkg/pb/logservice/logservice.proto:136-167]()

### ID Allocation and TSO
- **ID Allocator**: HAKeeper provides globally unique IDs for metadata objects (shards, replicas, etc.) via the `AllocateID` RPC [pkg/logservice/hakeeper_client.go:165-169]().
- **Timestamp Oracle (TSO)**: The Log Service provides a monotonic clock for transactions. The TSO value is managed within a log shard and incremented via `TSO_UPDATE` requests [pkg/pb/logservice/logservice.proto:30-41]().

Sources: [pkg/logservice/hakeeper_client.go:161-182](), [pkg/pb/logservice/logservice.proto:95-125]()

## Client Interactions

### HAKeeper Clients
MatrixOne provides specialized clients for different service types to interact with HAKeeper.

- **CNHAKeeperClient**: Used by CN nodes to send heartbeats and allocate IDs [pkg/logservice/hakeeper_client.go:185-195]().
- **TNHAKeeperClient**: Used by TN nodes to report shard status and receive scheduling commands [pkg/logservice/hakeeper_client.go:198-202]().
- **LogHAKeeperClient**: Used by Log Service nodes to report their own replica health [pkg/logservice/hakeeper_client.go:205-209]().

### Log Client
The `LogClient` (defined in `client.go`) is the primary interface for TN nodes to write to the WAL.

```mermaid
sequenceDiagram
    participant TN as TN Service
    participant Client as Log Client
    participant Service as Log Service (RPC)
    participant Raft as Raft Group
    
    TN->>Client: Append(ctx, LogRecord)
    Client->>Service: RPC APPEND Request
    Service->>Raft: Propose(LogRecord)
    Raft->>Raft: Consensus Reached
    Raft-->>Service: Success (LSN)
    Service-->>Client: RPC APPEND Response (LSN)
    Client-->>TN: LSN
```

Sources: [pkg/logservice/client.go:54-104](), [pkg/logservice/client.go:423-461]()

## Command Distribution Flow

HAKeeper distributes commands to nodes using a stable ID mechanism to ensure at-most-once or at-least-once delivery where appropriate.

1. **Generation**: The `hakeeper.Checker` creates commands based on the current cluster state [pkg/logservice/store.go:186-187]().
2. **Buffering**: Commands are stored in the `ScheduleState` map within the HAKeeper RSM [pkg/hakeeper/rsm.go:692-718]().
3. **Delivery**: When a store heartbeats, the `CommandBatch` is attached to the response [pkg/logservice/hakeeper_client.go:76-81]().
4. **Filtering**: The client uses `FilterUnappliedScheduleCommands` to ignore commands that have already been executed, identified by `ScheduleCommandIdentity` (OriginBatchID + CommandIndex) [pkg/logservice/hakeeper_client.go:121-151]().

Sources: [pkg/logservice/hakeeper_client.go:85-113](), [pkg/logservice/hakeeper_client.go:153-160]()

## Configuration

The Log Service is configured via the `Config` struct.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `DeploymentID` | Cluster ID to prevent cross-cluster communication | 1 |
| `RTTMillisecond` | Average round trip time for Raft timeouts | 200 |
| `DataDir` | Path for storing Raft logs and HAKeeper state | `mo-data/logservice` |
| `LogServicePort` | Port for RPC communication | 32001 |
| `RaftPort` | Port for Raft internal communication | 32000 |
| `GossipPort` | Port for memberlist/gossip | 32002 |

Sources: [pkg/logservice/config.go:69-150](), [pkg/logservice/config.go:33-59]()

---

# Page: CN Service Orchestration

# CN Service Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cnservice/server.go](pkg/cnservice/server.go)
- [pkg/cnservice/server_heartbeat.go](pkg/cnservice/server_heartbeat.go)
- [pkg/cnservice/server_query.go](pkg/cnservice/server_query.go)
- [pkg/cnservice/server_query_test.go](pkg/cnservice/server_query_test.go)
- [pkg/cnservice/server_task.go](pkg/cnservice/server_task.go)
- [pkg/cnservice/types.go](pkg/cnservice/types.go)
- [pkg/defines/const.go](pkg/defines/const.go)
- [pkg/frontend/cdc_dao.go](pkg/frontend/cdc_dao.go)
- [pkg/frontend/cdc_dao_sync_test.go](pkg/frontend/cdc_dao_sync_test.go)
- [pkg/frontend/cdc_handle.go](pkg/frontend/cdc_handle.go)
- [pkg/frontend/test/txn_mock.go](pkg/frontend/test/txn_mock.go)
- [pkg/hakeeper/checker.go](pkg/hakeeper/checker.go)
- [pkg/hakeeper/task/cn_pool.go](pkg/hakeeper/task/cn_pool.go)
- [pkg/hakeeper/task/cn_pool_test.go](pkg/hakeeper/task/cn_pool_test.go)
- [pkg/hakeeper/task/cn_selector.go](pkg/hakeeper/task/cn_selector.go)
- [pkg/hakeeper/task/cn_selector_test.go](pkg/hakeeper/task/cn_selector_test.go)
- [pkg/hakeeper/task/task_scheduler.go](pkg/hakeeper/task/task_scheduler.go)
- [pkg/hakeeper/task/task_scheduler_test.go](pkg/hakeeper/task/task_scheduler_test.go)
- [pkg/pb/query/query.pb.go](pkg/pb/query/query.pb.go)
- [pkg/pb/task/task.go](pkg/pb/task/task.go)
- [pkg/pb/task/task.pb.go](pkg/pb/task/task.pb.go)
- [pkg/proxy/bootstrap.go](pkg/proxy/bootstrap.go)
- [pkg/proxy/bootstrap_test.go](pkg/proxy/bootstrap_test.go)
- [pkg/proxy/conn_migration.go](pkg/proxy/conn_migration.go)
- [pkg/proxy/conn_migration_test.go](pkg/proxy/conn_migration_test.go)
- [pkg/proxy/server.go](pkg/proxy/server.go)
- [pkg/queryservice/client/query_client.go](pkg/queryservice/client/query_client.go)
- [pkg/queryservice/query_service.go](pkg/queryservice/query_service.go)
- [pkg/queryservice/query_service_test.go](pkg/queryservice/query_service_test.go)
- [pkg/sql/compile/compileService.go](pkg/sql/compile/compileService.go)
- [pkg/sql/compile/reuse.go](pkg/sql/compile/reuse.go)
- [pkg/sql/plan/function/ctl/cmd_task.go](pkg/sql/plan/function/ctl/cmd_task.go)
- [pkg/sql/plan/function/ctl/cmd_tracespan.go](pkg/sql/plan/function/ctl/cmd_tracespan.go)
- [pkg/sql/plan/function/ctl/cmd_tracespan_test.go](pkg/sql/plan/function/ctl/cmd_tracespan_test.go)
- [pkg/sql/plan/function/ctl/types.go](pkg/sql/plan/function/ctl/types.go)
- [pkg/taskservice/cron_state.go](pkg/taskservice/cron_state.go)
- [pkg/taskservice/cron_state_test.go](pkg/taskservice/cron_state_test.go)
- [pkg/taskservice/daemon_task.go](pkg/taskservice/daemon_task.go)
- [pkg/taskservice/daemon_task_test.go](pkg/taskservice/daemon_task_test.go)
- [pkg/taskservice/mem_task_storage.go](pkg/taskservice/mem_task_storage.go)
- [pkg/taskservice/mysql_task_storage.go](pkg/taskservice/mysql_task_storage.go)
- [pkg/taskservice/mysql_task_storage_test.go](pkg/taskservice/mysql_task_storage_test.go)
- [pkg/taskservice/task_ctl.go](pkg/taskservice/task_ctl.go)
- [pkg/taskservice/task_ctl_test.go](pkg/taskservice/task_ctl_test.go)
- [pkg/taskservice/task_runner.go](pkg/taskservice/task_runner.go)
- [pkg/taskservice/task_runner_test.go](pkg/taskservice/task_runner_test.go)
- [pkg/taskservice/task_service.go](pkg/taskservice/task_service.go)
- [pkg/taskservice/task_service_cron.go](pkg/taskservice/task_service_cron.go)
- [pkg/taskservice/task_service_cron_test.go](pkg/taskservice/task_service_cron_test.go)
- [pkg/taskservice/task_service_holder.go](pkg/taskservice/task_service_holder.go)
- [pkg/taskservice/task_service_holder_test.go](pkg/taskservice/task_service_holder_test.go)
- [pkg/taskservice/task_service_test.go](pkg/taskservice/task_service_test.go)
- [pkg/taskservice/task_storage_test.go](pkg/taskservice/task_storage_test.go)
- [pkg/taskservice/types.go](pkg/taskservice/types.go)
- [pkg/tnservice/store.go](pkg/tnservice/store.go)
- [pkg/txn/client/client.go](pkg/txn/client/client.go)
- [pkg/txn/client/client_test.go](pkg/txn/client/client_test.go)
- [pkg/txn/client/operator.go](pkg/txn/client/operator.go)
- [pkg/txn/client/operator_test.go](pkg/txn/client/operator_test.go)
- [pkg/txn/client/types.go](pkg/txn/client/types.go)
- [pkg/txn/storage/tae/read.go](pkg/txn/storage/tae/read.go)
- [pkg/txn/storage/tae/storage_debug.go](pkg/txn/storage/tae/storage_debug.go)
- [pkg/txn/storage/tae/storage_debug_test.go](pkg/txn/storage/tae/storage_debug_test.go)
- [pkg/txn/storage/tae/write.go](pkg/txn/storage/tae/write.go)
- [pkg/vm/engine/disttae/db_test.go](pkg/vm/engine/disttae/db_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition_test.go](pkg/vm/engine/disttae/logtailreplay/partition_test.go)
- [pkg/vm/engine/disttae/object_list.go](pkg/vm/engine/disttae/object_list.go)
- [pkg/vm/engine/entire_engine.go](pkg/vm/engine/entire_engine.go)
- [pkg/vm/engine/entire_engine_test.go](pkg/vm/engine/entire_engine_test.go)
- [pkg/vm/engine/tae/db/checkpoint/snapshot.go](pkg/vm/engine/tae/db/checkpoint/snapshot.go)
- [pkg/vm/engine/tae/db/checkpoint/snapshot_test.go](pkg/vm/engine/tae/db/checkpoint/snapshot_test.go)
- [pkg/vm/engine/tae/iface/rpchandle/handler.go](pkg/vm/engine/tae/iface/rpchandle/handler.go)
- [proto/query.proto](proto/query.proto)
- [proto/task.proto](proto/task.proto)
- [test/distributed/cases/dml/show/cdc.result](test/distributed/cases/dml/show/cdc.result)
- [test/distributed/cases/dml/show/cdc.test](test/distributed/cases/dml/show/cdc.test)

</details>



## Purpose and Scope

This document describes how the CN (Compute Node) service manages its lifecycle, coordinates with HAKeeper for cluster management, executes background tasks, and maintains service health through heartbeats. The CN service is responsible for orchestrating query processing workloads and managing distributed coordination with other cluster components.

For information about HAKeeper's role in cluster coordination and timestamp management, see [Log Service and HAKeeper](#5.1). For details on query execution and SQL processing, see [SQL Processing Pipeline](#3).

---

## CN Service Structure

The CN service is implemented as a `service` struct that encapsulates all components needed for cluster coordination, task execution, and service lifecycle management.

### Core Service Components

```mermaid
graph TB
    subgraph "CN Service (service struct)"
        Metadata["metadata<br/>CNStore UUID & Role"]
        Config["cfg<br/>Config"]
        HAKeeperClient["_hakeeperClient<br/>CNHAKeeperClient"]
        
        subgraph "Service Managers"
            MOServer["mo<br/>frontend.Server<br/>MySQL Protocol Handler"]
            QueryService["queryService<br/>queryservice.QueryService"]
            SessionMgr["sessionMgr<br/>SessionManager"]
        end
        
        subgraph "Task System"
            TaskHolder["task.holder<br/>TaskServiceHolder"]
            TaskRunner["task.runner<br/>TaskRunner"]
            TaskExecutors["Task Executors<br/>MetricLogMerge, MOTableStats, etc."]
        end
        
        subgraph "Coordination Services"
            LockService["lockService<br/>lockservice.LockService"]
            ShardService["shardService<br/>shardservice.ShardService"]
            PartitionService["partitionService<br/>partitionservice.PartitionService"]
            ClusterService["moCluster<br/>clusterservice.MOCluster"]
        end
        
        subgraph "Execution Components"
            StoreEngine["storeEngine<br/>engine.Engine"]
            TxnClient["_txnClient<br/>client.TxnClient"]
            SQLExecutor["sqlExecutor<br/>executor.SQLExecutor"]
        end
    end
    
    HAKeeperClient -->|"Heartbeats"| Metadata
    HAKeeperClient -->|"Commands"| TaskHolder
    TaskHolder -->|"Creates"| TaskRunner
    TaskRunner -->|"Registers"| TaskExecutors
    TaskExecutors -->|"Uses"| SQLExecutor
    ClusterService -->|"Uses"| HAKeeperClient
```

**Diagram: CN Service Internal Architecture**

Sources: [pkg/cnservice/types.go:615-700](), [pkg/cnservice/server.go:110-258]()

The `service` struct coordinates multiple subsystems:

| Component | Type | Purpose |
|-----------|------|---------|
| `metadata` | `metadata.CNStore` | Stores CN UUID and role (AP/TP) |
| `_hakeeperClient` | `logservice.CNHAKeeperClient` | Communicates with HAKeeper for coordination |
| `mo` | `frontend.Server` | MySQL protocol server handling client connections |
| `queryService` | `queryservice.QueryService` | Manages query distribution and execution |
| `task.holder` | `taskservice.TaskServiceHolder` | Holds task service instance |
| `task.runner` | `taskservice.TaskRunner` | Executes background tasks |
| `lockService` | `lockservice.LockService` | Distributed lock management |
| `storeEngine` | `engine.Engine` | Storage engine interface (typically disttae) |
| `_txnClient` | `client.TxnClient` | Transaction client |

Sources: [pkg/cnservice/types.go:615-700]()

---

## Service Lifecycle

### Service Initialization

The CN service initialization follows a specific sequence to ensure all dependencies are properly set up before the service starts accepting requests.

```mermaid
sequenceDiagram
    participant Main as cmd/mo-service/main
    participant NewService as cnservice.NewService
    participant Service as service struct
    participant HAKeeper as HAKeeper Client
    participant Frontend as frontend.Server
    
    Main->>NewService: Create CN service
    NewService->>Service: cfg.Validate()
    NewService->>Service: Register services
    NewService->>Service: Setup ParameterUnit
    NewService->>Service: getHAKeeperClient()
    Service->>HAKeeper: Discover & Connect
    HAKeeper-->>Service: Client established
    NewService->>Service: initQueryService()
    NewService->>Service: initMetadata()
    NewService->>Service: initMOServer()
    Service->>Frontend: Create MOServer
    NewService->>Service: Create RPC server
    NewService-->>Main: Service ready
    Main->>Service: Start()
    Service->>Service: initSqlWriterFactory()
    Service->>Service: queryService.Start()
    Service->>Service: runMoServer()
    Service->>Service: server.Start()
```

**Diagram: CN Service Initialization Sequence**

Sources: [pkg/cnservice/server.go:76-258](), [cmd/mo-service/main.go:276-322]()

#### NewService Function

The `NewService` function in [pkg/cnservice/server.go:76-258]() creates and initializes a CN service instance:

1. **Configuration Validation**: Validates the provided `Config` struct [pkg/cnservice/server.go:120-122]().
2. **Frontend Setup**: Sets default frontend parameters and max message size [pkg/cnservice/server.go:125-132]().
3. **File Service Initialization**: Gets metadata and ETL file services [pkg/cnservice/server.go:143-151]().
4. **Service Registration**: Calls `registerServices()` to initialize internal services [pkg/cnservice/server.go:190-190]().
5. **HAKeeper Client**: Establishes connection to HAKeeper via `getHAKeeperClient()` [pkg/cnservice/server.go:203-205]().
6. **Query Service**: Initializes query service for distributed query execution [pkg/cnservice/server.go:211-213]().
7. **Metadata Initialization**: Sets up service metadata [pkg/cnservice/server.go:154-166]().
8. **MOServer Creation**: Creates the MySQL protocol server.
9. **RPC Server Setup**: Creates the pipeline RPC server for inter-node communication.

Sources: [pkg/cnservice/server.go:76-258]()

#### Service Start

The `Start()` method in [pkg/cnservice/server.go:260-273]() performs the final steps:

```go
// Simplified from pkg/cnservice/server.go:260-273
func (s *service) Start() error {
    s.initSqlWriterFactory()
    
    if err := s.queryService.Start(); err != nil {
        return err
    }
    
    err := s.runMoServer()
    if err != nil {
        return err
    }
    
    return s.server.Start()
}
```

Sources: [pkg/cnservice/server.go:260-273]()

### Service Shutdown

The `Close()` method in [pkg/cnservice/server.go:275-317]() orchestrates a graceful shutdown:

```mermaid
graph TB
    Close["Close() called"] --> Stopper["stopper.Stop()"]
    Stopper --> Bootstrap["bootstrapService.Close()"]
    Bootstrap --> Frontend["stopFrontend()"]
    Frontend --> CancelMO["cancelMoServerFunc()"]
    Frontend --> ServerShutdown["serverShutdown()"]
    ServerShutdown --> Task["stopTask()"]
    Task --> TaskHolder["task.holder.Close()"]
    Task --> TaskRunner["task.runner.Stop()"]
    TaskRunner --> RPC["stopRPCs()"]
    RPC --> TxnClient["_txnClient.Close()"]
    RPC --> HAKeeper["_hakeeperClient.Close()"]
    RPC --> TxnSender["_txnSender.Close()"]
    RPC --> LockService["lockService.Close()"]
    RPC --> QueryService["queryService.Close()"]
    RPC --> TimestampWaiter["timestampWaiter.Close()"]
    RPC --> IOPipeline["ioutil.Stop()"]
    IOPipeline --> GossipLeave["gossipNode.Leave()"]
    GossipLeave --> RPCServer["server.Close()"]
    RPCServer --> ShardService["shardService.Close()"]
    ShardService --> PipelineClient["pipelines.client.Close()"]
```

**Diagram: CN Service Shutdown Sequence**

Sources: [pkg/cnservice/server.go:275-405]()

The shutdown process ensures all active tasks are stopped, frontend connections are gracefully closed, and RPC clients and servers are shut down in proper order [pkg/cnservice/server.go:275-317]().

Sources: [pkg/cnservice/server.go:275-405]()

---

## Heartbeat Mechanism

The CN service maintains its presence in the cluster through regular heartbeats to HAKeeper. This mechanism enables cluster state tracking, command distribution, and failure detection.

### Heartbeat Loop

```mermaid
sequenceDiagram
    participant Stopper as stopper.Stopper
    participant Task as heartbeatTask
    participant HB as heartbeat()
    participant HAKeeper as HAKeeper
    participant Handler as handleCommands
    
    Stopper->>Task: RunNamedTask("cnservice-heartbeat")
    loop Every HeatbeatInterval
        Task->>HB: Send heartbeat
        HB->>HB: Build CNStoreHeartbeat
        Note over HB: UUID, addresses, role,<br/>task status, resources
        HB->>HAKeeper: SendCNHeartbeat(ctx, hb)
        HAKeeper-->>HB: CommandBatch
        HB->>Handler: handleCommands(cb.Commands)
        
        alt CreateTaskService command
            Handler->>Handler: createTaskService()
            Handler->>Handler: createSQLLogger()
            Handler->>Handler: createProxyUser()
        end
        
        alt JoinGossipCluster command
            Handler->>Handler: gossipNode.Join()
        end
    end
```

**Diagram: Heartbeat Loop Flow**

Sources: [pkg/cnservice/server_heartbeat.go:31-147]()

#### Heartbeat Task

The heartbeat task is started in `startCNStoreHeartbeat()` [pkg/cnservice/server_heartbeat.go:31-38]() and runs as a named task via the stopper [pkg/cnservice/server_heartbeat.go:35-37]():

```go
// From pkg/cnservice/server_heartbeat.go:40-66
func (s *service) heartbeatTask(ctx context.Context) {
    ticker := time.NewTicker(s.cfg.HAKeeper.HeatbeatInterval.Duration)
    defer ticker.Stop()
    
    for {
        select {
        case <-ctx.Done():
            return
        case <-ticker.C:
            s.heartbeat(ctx)
        }
    }
}
```

Sources: [pkg/cnservice/server_heartbeat.go:40-66]()

#### Heartbeat Content

The `CNStoreHeartbeat` message sent to HAKeeper includes the service UUID, role, and various service addresses (SQL, Query, Lock, Shard) [pkg/cnservice/server_heartbeat.go:68-116](). It also includes resource information like CPU and memory availability [pkg/cnservice/server_heartbeat.go:88-93]().

Sources: [pkg/cnservice/server_heartbeat.go:68-116]()

### Command Processing

HAKeeper responds to heartbeats with a `CommandBatch`. The `handleCommands()` method processes these [pkg/cnservice/server_heartbeat.go:119-147]():

- **CreateTaskService**: Triggers initialization of the task service framework [pkg/cnservice/server_task.go:92-110]().
- **JoinGossipCluster**: Triggers gossip cluster joining logic [pkg/cnservice/server_heartbeat.go:142-145]().

Sources: [pkg/cnservice/server_heartbeat.go:119-147](), [pkg/cnservice/server_task.go:92-189]()

---

## Task Service Management

The task service framework enables CN nodes to execute background jobs such as metrics collection, table statistics computation, and data merging.

### Task Service Architecture

```mermaid
graph TB
    subgraph "Task Service Components"
        HAKeeperCmd["HAKeeper Command<br/>CreateTaskService"]
        
        subgraph "Task Service Layer"
            TaskHolder["TaskServiceHolder<br/>Manages TaskService lifecycle"]
            TaskService["TaskService<br/>Stores and queries tasks"]
        end
        
        subgraph "Task Execution Layer"
            TaskRunner["TaskRunner<br/>Fetches and executes tasks"]
            
            subgraph "Executors"
                MetricMerge["MetricLogMerge<br/>Merge metric/log data"]
                TableStats["MOTableStats<br/>Compute table statistics"]
                StorageUsage["MetricStorageUsage<br/>Track storage usage"]
                KafkaSink["ConnectorKafkaSink<br/>Stream to Kafka"]
                MergeObject["MergeObject<br/>Merge data objects"]
                VectorIndex["VectorIndex<br/>Maintain vector indices"]
            end
        end
        
        subgraph "Execution Context"
            SQLExecutor["SQLExecutor<br/>Execute internal SQL"]
            StoreEngine["StoreEngine<br/>Access storage"]
            FileService["FileService<br/>File I/O"]
        end
    end
    
    HAKeeperCmd -->|"Triggers"| TaskHolder
    TaskHolder -->|"Creates"| TaskService
    TaskHolder -->|"Starts"| TaskRunner
    TaskRunner -->|"Registers"| MetricMerge
    TaskRunner -->|"Registers"| TableStats
    TaskRunner -->|"Registers"| StorageUsage
    TaskRunner -->|"Registers"| KafkaSink
    TaskRunner -->|"Registers"| MergeObject
    TaskRunner -->|"Registers"| VectorIndex
    
    MetricMerge -->|"Uses"| FileService
    TableStats -->|"Uses"| StoreEngine
    TableStats -->|"Uses"| SQLExecutor
    StorageUsage -->|"Uses"| SQLExecutor
    KafkaSink -->|"Uses"| SQLExecutor
    MergeObject -->|"Uses"| SQLExecutor
```

**Diagram: Task Service Architecture**

Sources: [pkg/cnservice/server_task.go:61-260]()

### Task Service Initialization

The task service is initialized through a multi-step process:

1. **Initialize Task Service Holder**: `initTaskServiceHolder()` creates the `TaskServiceHolder` using a HAKeeper client [pkg/cnservice/server_task.go:61-90]().
2. **Create Task Service**: When HAKeeper sends a `CreateTaskService` command, `createTaskService()` is invoked, setting up the special user and starting the task runner [pkg/cnservice/server_task.go:92-110]().
3. **Start Task Runner**: `startTaskRunner()` creates the `TaskRunner` with configured parallelism and fetch intervals [pkg/cnservice/server_task.go:190-230]().

Sources: [pkg/cnservice/server_task.go:61-230]()

### Task Executors

The `registerExecutorsLocked()` method registers various task executors [pkg/cnservice/server_task.go:262-323]():
- `MetricLogMerge`: Merges metric and log data files [pkg/cnservice/server_task.go:276-282]().
- `MOTableStats`: Computes table statistics [pkg/cnservice/server_task.go:283-286]().
- `MetricStorageUsage`: Tracks storage usage metrics [pkg/cnservice/server_task.go:287-290]().
- `VectorIndex`: Builds and maintains vector indices [pkg/cnservice/server_task.go:306-310]().

Sources: [pkg/cnservice/server_task.go:262-323]()

### Task Claiming Logic

The `canClaimDaemonTask()` method determines whether this CN can claim a task based on account labels and whether the CN is a "shared" node [pkg/cnservice/server_task.go:130-184]().

Sources: [pkg/cnservice/server_task.go:130-184]()

---

## Service Registration and Discovery

### HAKeeper Client Initialization

The `getHAKeeperClient()` method establishes the connection to HAKeeper and initializes the cluster and lock services [pkg/cnservice/server.go:538-577]().

```mermaid
sequenceDiagram
    participant Service as CN Service
    participant HAKeeper as HAKeeper Discovery
    participant ClusterSvc as Cluster Service
    participant LockSvc as Lock Service
    participant StatusSvr as Status Server
    participant Heartbeat as Heartbeat Task
    
    Service->>Service: initHakeeperClientOnce.Do()
    Service->>HAKeeper: NewCNHAKeeperClient(ctx, UUID, config)
    HAKeeper-->>Service: Client connected
    
    Service->>Service: _hakeeperClient = client
    Service->>ClusterSvc: initClusterService()
    ClusterSvc->>Service: Set runtime.ClusterService
    
    Service->>LockSvc: initLockService()
    LockSvc->>Service: Set runtime.LockService
    
    Service->>StatusSvr: SetHAKeeperClient(client)
    Service->>Heartbeat: startCNStoreHeartbeat()
```

**Diagram: HAKeeper Client Initialization Sequence**

Sources: [pkg/cnservice/server.go:538-577]()

### Cluster Service

The cluster service maintains cluster state information by periodically refreshing from HAKeeper [pkg/cnservice/server.go:570-577]().

Sources: [pkg/cnservice/server.go:570-577]()

---

## Configuration

### Key Configuration Parameters

The CN service configuration is defined in `Config` struct [pkg/cnservice/types.go:134-303]().

#### HAKeeper and Task Runner

HAKeeper configuration includes heartbeat intervals and discovery timeouts [pkg/cnservice/types.go:166-175](). Task runner configuration controls parallelism and fetch intervals [pkg/cnservice/types.go:178-187]().

Sources: [pkg/cnservice/types.go:166-187]()

#### Work State

The `InitWorkState` parameter determines the initial work state (working, draining, or drained) [pkg/cnservice/types.go:291-293]().

Sources: [pkg/cnservice/types.go:291-293]()

### Configuration Validation

The `Validate()` method enforces constraints and sets defaults for the CN service, including transaction modes and role validation [pkg/cnservice/types.go:305-456]().

Sources: [pkg/cnservice/types.go:305-456]()

---

## Summary

The CN service orchestration system coordinates all aspects of a compute node's lifecycle within the MatrixOne cluster through heartbeat-driven coordination with HAKeeper, background task management, and robust service discovery mechanisms.

Sources: [pkg/cnservice/server.go:76-405](), [pkg/cnservice/server_heartbeat.go:31-147](), [pkg/cnservice/server_task.go:61-323](), [pkg/cnservice/types.go:102-456]()

---

# Page: RPC Framework (morpc)

# RPC Framework (morpc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/morpc/backend.go](pkg/common/morpc/backend.go)
- [pkg/common/morpc/backend_test.go](pkg/common/morpc/backend_test.go)
- [pkg/common/morpc/client.go](pkg/common/morpc/client.go)
- [pkg/common/morpc/client_create_cancel_test.go](pkg/common/morpc/client_create_cancel_test.go)
- [pkg/common/morpc/client_gc.go](pkg/common/morpc/client_gc.go)
- [pkg/common/morpc/client_test.go](pkg/common/morpc/client_test.go)
- [pkg/common/morpc/codec.go](pkg/common/morpc/codec.go)
- [pkg/common/morpc/codec_header.go](pkg/common/morpc/codec_header.go)
- [pkg/common/morpc/codec_header_test.go](pkg/common/morpc/codec_header_test.go)
- [pkg/common/morpc/codec_test.go](pkg/common/morpc/codec_test.go)
- [pkg/common/morpc/examples/pingpong/main.go](pkg/common/morpc/examples/pingpong/main.go)
- [pkg/common/morpc/examples/stream/main.go](pkg/common/morpc/examples/stream/main.go)
- [pkg/common/morpc/future.go](pkg/common/morpc/future.go)
- [pkg/common/morpc/future_test.go](pkg/common/morpc/future_test.go)
- [pkg/common/morpc/server.go](pkg/common/morpc/server.go)
- [pkg/common/morpc/server_test.go](pkg/common/morpc/server_test.go)
- [pkg/common/morpc/types.go](pkg/common/morpc/types.go)
- [pkg/lockservice/unknown_commit.go](pkg/lockservice/unknown_commit.go)
- [pkg/lockservice/unknown_commit_test.go](pkg/lockservice/unknown_commit_test.go)
- [pkg/txn/rpc/sender.go](pkg/txn/rpc/sender.go)
- [pkg/txn/rpc/sender_test.go](pkg/txn/rpc/sender_test.go)
- [pkg/txn/rpc/server.go](pkg/txn/rpc/server.go)
- [pkg/txn/rpc/server_test.go](pkg/txn/rpc/server_test.go)
- [pkg/txn/rpc/types.go](pkg/txn/rpc/types.go)

</details>



The `morpc` framework is the internal, high-performance RPC system used by MatrixOne for inter-service communication. It is designed as a message-based asynchronous driven framework rather than a traditional synchronous remote method call system [pkg/common/morpc/types.go:25-26](). It provides automatic backend management, connection pooling, circuit breaking, and specialized support for transactional RPCs via the `txn/rpc` layer.

## 1. Core Architecture

The framework is built on top of the `goetty` library for network I/O, providing a structured way to manage client-server interactions through message exchanges identified by unique IDs [pkg/common/morpc/types.go:107-109]().

### Data Flow Overview
The following diagram illustrates the interaction between the `RPCClient` and `RPCServer` components.

**morpc System Interaction**
```mermaid
sequenceDiagram
    participant App as Application
    participant Client as RPCClient (morpc)
    participant Backend as remoteBackend
    participant Net as Network (TCP/Unix)
    participant Server as RPCServer (morpc)
    participant Handler as RequestHandler

    App->>Client: Send(ctx, addr, Message)
    Client->>Backend: Enqueue Future
    Backend->>Net: Encode & Write (goetty)
    Net-->>Server: Packet Received
    Server->>Server: Decode (Codec)
    Server->>Handler: onMessage(RPCMessage)
    Handler-->>Server: cs.Write(Response)
    Server->>Net: Encode & Write Response
    Net-->>Backend: Response Received
    Backend->>Backend: Match ID to Future
    Backend->>App: Future.Get() returns Response
```
**Sources:** [pkg/common/morpc/backend.go:173-211](), [pkg/common/morpc/server.go:139-150](), [pkg/common/morpc/types.go:110-126](), [pkg/common/morpc/future.go:133-152]()

## 2. RPC Client and Backend Management

The `RPCClient` manages a pool of `remoteBackend` objects, each representing a connection to a specific remote address [pkg/common/morpc/client.go:20-21]().

### Client Components
- **RPCClient Interface**: Defines operations for `Send`, `NewStream`, and `Ping` [pkg/common/morpc/types.go:110-126]().
- **remoteBackend**: Manages the lifecycle of a single connection, including read/write loops and request/response matching [pkg/common/morpc/backend.go:173-212]().
- **Future**: A handle for the caller to wait for a response asynchronously [pkg/common/morpc/future.go:36-63]().

### Backend State Machine
Backends transition through several states to handle transient network issues and resource management:
- **stateRunning**: Active and accepting requests [pkg/common/morpc/backend.go:40]().
- **stateStopping**: Draining pending requests before closure [pkg/common/morpc/backend.go:41]().
- **stateStopped**: Connection closed [pkg/common/morpc/backend.go:42]().

The client implements a retry policy (defaulting to exponential backoff) for transient errors like `ErrBackendCreating` or `ErrBackendUnavailable` [pkg/common/morpc/client.go:106-112](), [pkg/common/morpc/client.go:24-36]().

**Sources:** [pkg/common/morpc/client.go:86-100](), [pkg/common/morpc/backend.go:39-47](), [pkg/common/morpc/future.go:133-152]()

## 3. RPC Server

The `RPCServer` listens for incoming connections and dispatches messages to registered handlers.

### Key Implementation Details
- **Session Management**: Each connection is represented by a `clientSession` [pkg/common/morpc/server.go:230-234]().
- **Request Dispatch**: The server uses `onMessage` to receive data, decodes it into an `RPCMessage`, and calls the registered `handler` [pkg/common/morpc/server.go:227-248]().
- **Write Buffering**: Responses are written to a buffer channel and sent to the client by a dedicated write goroutine per link [pkg/common/morpc/server.go:139-141]().

**Sources:** [pkg/common/morpc/server.go:111-134](), [pkg/common/morpc/server.go:204-210]()

## 4. Message Codec and Protocol

The `morpc` protocol uses a length-prefixed format with a structured header and body.

### Message Format
1. **Size**: 4 bytes (Total size of header and body) [pkg/common/morpc/codec.go:104]().
2. **Header**:
    - **Flag**: 1 byte (Checksum, Payload, Compression, etc.) [pkg/common/morpc/codec.go:106]().
    - **Checksum**: 8 bytes (Optional) [pkg/common/morpc/codec.go:107]().
    - **PayloadSize**: 4 bytes (Optional, for `PayloadMessage`) [pkg/common/morpc/codec.go:108]().
    - **Custom Headers**: Variable (e.g., HLC timestamps, Trace info) [pkg/common/morpc/codec.go:110]().
3. **Body**:
    - **Message Body**: Protobuf-encoded message [pkg/common/morpc/codec.go:112]().
    - **Payload**: Raw bytes (Optional, avoids redundant memory copies) [pkg/common/morpc/codec.go:113]().

### Payload Optimization
The `PayloadMessage` interface allows sending large byte slices (like data blocks) without copying them into the intermediate Protobuf buffer [pkg/common/morpc/types.go:43-47]().

**Sources:** [pkg/common/morpc/codec.go:34-51](), [pkg/common/morpc/codec.go:119-136](), [pkg/common/morpc/types.go:53-60]()

## 5. Transaction RPC Layer (`txn/rpc`)

The `txn/rpc` package builds on `morpc` to provide specialized communication for transaction requests (`TxnRequest`) and responses (`TxnResponse`).

### Txn Sender and Server
- **TxnSender**: Used by CN nodes to dispatch transaction operations to TN nodes [pkg/txn/rpc/sender.go:50-63](). It handles local dispatch optimization (bypassing RPC if the target is local) [pkg/txn/rpc/sender.go:138-154]().
- **TxnServer**: Runs on TN nodes to process transaction requests. It uses a worker pool (`executor` queue) to process requests concurrently without blocking the network I/O goroutines [pkg/txn/rpc/server.go:157-169](), [pkg/txn/rpc/server.go:143-145]().

### Code Entity Mapping
The following diagram bridges the high-level RPC concepts to specific code entities in the `txn/rpc` package.

**Transaction RPC Entity Mapping**
```mermaid
classDiagram
    class TxnSender {
        <<interface>>
        Send(ctx, requests)
    }
    class sender {
        client: morpc.RPCClient
        doSend(ctx, request)
    }
    class TxnServer {
        <<interface>>
        Start()
        RegisterMethodHandler()
    }
    class server {
        rpc: morpc.RPCServer
        queue: chan executor
        onMessage(RPCMessage)
    }
    class executor {
        ctx: context.Context
        req: txn.TxnRequest
        resp: txn.TxnResponse
    }

    TxnSender <|.. sender
    TxnServer <|.. server
    server --> executor : creates
    sender --> morpc_RPCClient : uses
```
**Sources:** [pkg/txn/rpc/sender.go:50-63](), [pkg/txn/rpc/server.go:109-155](), [pkg/txn/rpc/types.go:27-56]()

### Request Handling Flow
1. **onMessage**: `TxnServer` receives an `RPCMessage` via `morpc` [pkg/txn/rpc/server.go:257]().
2. **Executor Queue**: The request is wrapped in an `executor` and pushed to a `queue` [pkg/txn/rpc/server.go:213-214]().
3. **Worker Pool**: One of the `handleTxnRequest` goroutines pops the executor [pkg/txn/rpc/server.go:249-254]().
4. **Method Handler**: The server looks up the registered `TxnRequestHandleFunc` for the request method (e.g., Read, Write, Commit) and executes it [pkg/txn/rpc/server.go:244-246]().

**Sources:** [pkg/txn/rpc/server.go:212-216](), [pkg/txn/rpc/server.go:248-255]()

---

# Page: Bootstrap and Schema Upgrade

# Bootstrap and Schema Upgrade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/bootstrap/versions/v4_0_6/tenant_upgrade_list.go](pkg/bootstrap/versions/v4_0_6/tenant_upgrade_list.go)
- [pkg/bootstrap/versions/v4_0_6/upgrade_test.go](pkg/bootstrap/versions/v4_0_6/upgrade_test.go)
- [pkg/catalog/catalog.go](pkg/catalog/catalog.go)
- [pkg/catalog/types.go](pkg/catalog/types.go)
- [pkg/cnservice/server.go](pkg/cnservice/server.go)
- [pkg/cnservice/server_heartbeat.go](pkg/cnservice/server_heartbeat.go)
- [pkg/cnservice/server_task.go](pkg/cnservice/server_task.go)
- [pkg/cnservice/types.go](pkg/cnservice/types.go)
- [pkg/frontend/repro_test.go](pkg/frontend/repro_test.go)
- [pkg/frontend/test/txn_mock.go](pkg/frontend/test/txn_mock.go)
- [pkg/frontend/timeout_behavior_test.go](pkg/frontend/timeout_behavior_test.go)
- [pkg/proxy/bootstrap.go](pkg/proxy/bootstrap.go)
- [pkg/proxy/bootstrap_test.go](pkg/proxy/bootstrap_test.go)
- [pkg/proxy/server.go](pkg/proxy/server.go)
- [pkg/sql/compile/compileService.go](pkg/sql/compile/compileService.go)
- [pkg/sql/compile/reuse.go](pkg/sql/compile/reuse.go)
- [pkg/sql/util/util.go](pkg/sql/util/util.go)
- [pkg/tests/upgrade/upgrade_v4_0_6_tinytext_test.go](pkg/tests/upgrade/upgrade_v4_0_6_tinytext_test.go)
- [pkg/txn/client/client.go](pkg/txn/client/client.go)
- [pkg/txn/client/client_test.go](pkg/txn/client/client_test.go)
- [pkg/txn/client/operator.go](pkg/txn/client/operator.go)
- [pkg/txn/client/operator_test.go](pkg/txn/client/operator_test.go)
- [pkg/txn/client/types.go](pkg/txn/client/types.go)
- [pkg/util/sysview/predefined.go](pkg/util/sysview/predefined.go)
- [pkg/util/sysview/predefined_test.go](pkg/util/sysview/predefined_test.go)
- [pkg/util/sysview/sysview.go](pkg/util/sysview/sysview.go)
- [pkg/vm/engine/entire_engine.go](pkg/vm/engine/entire_engine.go)
- [pkg/vm/engine/entire_engine_test.go](pkg/vm/engine/entire_engine_test.go)
- [test/distributed/cases/charset_collation/charset_collation_basic.result](test/distributed/cases/charset_collation/charset_collation_basic.result)
- [test/distributed/cases/charset_collation/charset_collation_basic.sql](test/distributed/cases/charset_collation/charset_collation_basic.sql)
- [test/distributed/cases/database/system_table.result](test/distributed/cases/database/system_table.result)
- [test/distributed/cases/database/system_table.sql](test/distributed/cases/database/system_table.sql)
- [test/distributed/cases/dml/show/database_statistics.result](test/distributed/cases/dml/show/database_statistics.result)
- [test/distributed/cases/log/show_table.sql](test/distributed/cases/log/show_table.sql)
- [test/distributed/cases/mo_cloud/mo_cloud.result](test/distributed/cases/mo_cloud/mo_cloud.result)
- [test/distributed/cases/mo_cloud/mo_cloud.sql](test/distributed/cases/mo_cloud/mo_cloud.sql)
- [test/distributed/cases/system_variable/system_variables.result](test/distributed/cases/system_variable/system_variables.result)
- [test/distributed/cases/system_variable/system_variables.sql](test/distributed/cases/system_variable/system_variables.sql)
- [test/distributed/cases/system_variable/system_variables_new.result](test/distributed/cases/system_variable/system_variables_new.result)
- [test/distributed/cases/system_variable/system_variables_new.sql](test/distributed/cases/system_variable/system_variables_new.sql)
- [test/distributed/cases/table/truncate_table_2.result](test/distributed/cases/table/truncate_table_2.result)
- [test/distributed/cases/zz_accesscontrol/create_account.sql](test/distributed/cases/zz_accesscontrol/create_account.sql)
- [test/distributed/cases/zz_accesscontrol/inner_object.result](test/distributed/cases/zz_accesscontrol/inner_object.result)
- [test/distributed/cases/zz_accesscontrol/inner_object.sql](test/distributed/cases/zz_accesscontrol/inner_object.sql)

</details>



The bootstrap and schema upgrade processes are critical for initializing the MatrixOne cluster, establishing the system catalog, and evolving the database schema across versions. This page details the coordination between services, the initialization of system databases, and the versioned upgrade framework.

## 1. Cluster Bootstrap Process

Bootstrap is the process of initializing a fresh MatrixOne cluster. It is triggered when a CN service starts and detects that the system catalog has not yet been initialized.

### 1.1 Service Coordination
The `cnservice` is the primary orchestrator for the bootstrap process. During `NewService`, the CN initializes a `bootstrap.Service` and registers a heartbeat mechanism to coordinate with the HAKeeper [pkg/cnservice/server.go:137-140]().

### 1.2 Data Flow and Implementation
The bootstrap sequence involves several key steps:
1.  **HAKeeper Check**: The CN checks the cluster state via the HAKeeper client to determine if bootstrap is required [pkg/cnservice/server_task.go:143-147]().
2.  **System Catalog Initialization**: If the cluster is new, the CN executes DDL statements to create core system tables defined in `pkg/catalog`.
3.  **Special User Creation**: The system creates internal accounts for background tasks, logging, and proxy services [pkg/cnservice/server_task.go:103-103](), [pkg/cnservice/server_task.go:134-135]().

### Bootstrap Interaction Diagram
The following diagram illustrates the interaction between the CN Service, HAKeeper, and the Transaction Engine during bootstrap.

```mermaid
sequenceDiagram
    participant CN as "cnservice.service"
    participant HA as "logservice.CNHAKeeperClient"
    participant Txn as "client.TxnClient"
    participant Catalog as "catalog.SystemTables"

    CN->>HA: GetClusterState(ctx)
    HA-->>CN: Return ClusterState
    CN->>CN: Check if mo_catalog exists
    alt Needs Bootstrap
        CN->>Txn: New(ctx, timestamp)
        Txn-->>CN: TxnOperator
        CN->>Catalog: Create mo_database, mo_tables, mo_columns
        CN->>CN: initMysqlTables()
        CN->>CN: initInformationSchemaTables()
        CN->>Txn: Commit(ctx)
    end
    CN->>CN: startTaskRunner()
```
Sources: [pkg/cnservice/server.go:113-166](), [pkg/cnservice/server_task.go:138-192](), [pkg/util/sysview/sysview.go:96-104]()

## 2. System Catalog and Catalog Initialization

MatrixOne maintains several system databases for MySQL compatibility and internal management. These are initialized during the bootstrap phase or during tenant creation.

### 2.1 Core System Tables
The `pkg/catalog` package defines the fundamental metadata structures:
*   `mo_database`: Stores database metadata.
*   `mo_tables`: Stores table metadata.
*   `mo_columns`: Stores column metadata.
*   `mo_version`: Tracks the history of cluster versions [pkg/catalog/types.go:123-123]().
*   `mo_upgrade`: Records upgrade paths and intermediate versions [pkg/catalog/types.go:127-127]().

### 2.2 MySQL Compatibility Views
The `sysview` package handles the creation of `mysql` and `information_schema` databases to provide a standard SQL interface for metadata [pkg/util/sysview/sysview.go:29-33]().

| Database | Purpose | Key Tables/Views |
| :--- | :--- | :--- |
| `mo_catalog` | Internal Metadata | `mo_tables`, `mo_columns`, `mo_account` |
| `mysql` | User/Privilege Mgmt | `user`, `db`, `procs_priv` |
| `information_schema` | SQL Standard Metadata | `tables`, `columns`, `schemata` |

Sources: [pkg/catalog/types.go:118-141](), [pkg/util/sysview/sysview.go:35-74]()

## 3. Versioned Schema Upgrade Framework

MatrixOne supports seamless upgrades between versions. The upgrade framework ensures that metadata changes (like new system columns or tables) are applied across all tenants.

### 3.1 Upgrade Execution
When a new version of the binary is deployed, the `cnservice` detects the version mismatch between the binary and the `mo_version` table. 

1.  **Tenant Discovery**: The system identifies all tenants that require upgrading via the `mo_upgrade_tenant` table [pkg/catalog/types.go:131-131]().
2.  **Batch Processing**: Upgrades are processed in batches, controlled by the `UpgradeTenantBatchSize` configuration [pkg/cnservice/server.go:138-138]().
3.  **Task Framework Integration**: The `TaskService` is used to execute upgrade scripts as background jobs, ensuring that the cluster remains operational [pkg/cnservice/server_task.go:79-85]().

### 3.2 Code Entity Association
The following diagram maps the logical upgrade concepts to the implementation structures in the codebase.

```mermaid
classDiagram
    class Service {
        <<interface>>
        +Start()
        +GetBootstrapService()
    }
    class cnService {
        -task: taskHolder
        -hakeeperClient: CNHAKeeperClient
        +createTaskService()
    }
    class taskservice_TaskService {
        <<interface>>
        +CreateTask()
        +AllocateTask()
    }
    class catalog_Metadata {
        +MOVersionTable
        +MOUpgradeTable
        +MOUpgradeTenantTable
    }

    cnService ..|> Service : Implements
    cnService --> taskservice_TaskService : Uses for Upgrades
    cnService --> catalog_Metadata : Manages
```
Sources: [pkg/cnservice/types.go:79-92](), [pkg/cnservice/server_task.go:66-98](), [pkg/catalog/types.go:118-131]()

## 4. Tenant Creation and Initialization

As a multi-tenant database, MatrixOne initializes a specific set of system objects for every new account.

### 4.1 Implementation Flow
When `CREATE ACCOUNT` is executed, the system performs the following:
1.  **Entry Creation**: A new record is added to `mo_catalog.mo_account`.
2.  **Schema Replication**: The `InitSchema` function is called to populate the new tenant's `mysql` and `information_schema` databases [pkg/util/sysview/sysview.go:96-104]().
3.  **Privilege Setup**: Default roles and administrative users are created within the tenant's scope.

### 4.2 Key Functions
*   `InitSchema(ctx, txn)`: The main entry point for initializing compatibility schemas [pkg/util/sysview/sysview.go:96-104]().
*   `initMysqlTables(ctx, txn)`: Specifically handles DDLs for the `mysql` database [pkg/util/sysview/sysview.go:107-128]().
*   `initInformationSchemaTables(ctx, txn)`: Specifically handles DDLs for the `information_schema` database [pkg/util/sysview/sysview.go:131-152]().

Sources: [pkg/util/sysview/sysview.go:96-152](), [pkg/catalog/types.go:118-118]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/bitmap/bitmap.go](pkg/common/bitmap/bitmap.go)
- [pkg/common/bitmap/bitmap_test.go](pkg/common/bitmap/bitmap_test.go)
- [pkg/common/bitmap/types.go](pkg/common/bitmap/types.go)
- [pkg/common/hashmap/keycodec/keycodec.go](pkg/common/hashmap/keycodec/keycodec.go)
- [pkg/common/hashmap/keycodec/keycodec_test.go](pkg/common/hashmap/keycodec/keycodec_test.go)
- [pkg/container/batch/allocation_account_test.go](pkg/container/batch/allocation_account_test.go)
- [pkg/container/batch/batch.go](pkg/container/batch/batch.go)
- [pkg/container/batch/batch_test.go](pkg/container/batch/batch_test.go)
- [pkg/container/batch/types.go](pkg/container/batch/types.go)
- [pkg/container/nulls/nulls.go](pkg/container/nulls/nulls.go)
- [pkg/container/nulls/nulls_external_test.go](pkg/container/nulls/nulls_external_test.go)
- [pkg/container/nulls/nulls_test.go](pkg/container/nulls/nulls_test.go)
- [pkg/container/types/types.go](pkg/container/types/types.go)
- [pkg/container/vector/allocation_account_test.go](pkg/container/vector/allocation_account_test.go)
- [pkg/container/vector/functionTool_test.go](pkg/container/vector/functionTool_test.go)
- [pkg/container/vector/functionTools.go](pkg/container/vector/functionTools.go)
- [pkg/container/vector/tools.go](pkg/container/vector/tools.go)
- [pkg/container/vector/vector.go](pkg/container/vector/vector.go)
- [pkg/container/vector/vector_test.go](pkg/container/vector/vector_test.go)
- [pkg/container/vector/versions.go](pkg/container/vector/versions.go)
- [pkg/objectio/bitmap.go](pkg/objectio/bitmap.go)
- [pkg/objectio/bitmap_test.go](pkg/objectio/bitmap_test.go)
- [pkg/sql/colexec/evalExpressionAllocation_test.go](pkg/sql/colexec/evalExpressionAllocation_test.go)
- [pkg/sql/colexec/hashbuild/expression_memory_test.go](pkg/sql/colexec/hashbuild/expression_memory_test.go)
- [pkg/sql/colexec/spillutil/allocation_account_test.go](pkg/sql/colexec/spillutil/allocation_account_test.go)
- [pkg/sql/colexec/spillutil/join_spill.go](pkg/sql/colexec/spillutil/join_spill.go)
- [pkg/sql/colexec/spillutil/join_spill_test.go](pkg/sql/colexec/spillutil/join_spill_test.go)
- [pkg/vm/process/process.go](pkg/vm/process/process.go)
- [pkg/vm/process/process2.go](pkg/vm/process/process2.go)
- [pkg/vm/process/types.go](pkg/vm/process/types.go)
- [test/distributed/cases/dml/update/update_nullable_index_alignment.result](test/distributed/cases/dml/update/update_nullable_index_alignment.result)
- [test/distributed/cases/dml/update/update_nullable_index_alignment.sql](test/distributed/cases/dml/update/update_nullable_index_alignment.sql)

</details>



## Purpose and Scope

This document describes the fundamental data structures used throughout MatrixOne for representing and processing data. These structures form the foundation of the columnar execution engine and are used extensively in query processing, storage operations, and data transmission between system components.

The core data structures include:
- **Vector**: Columnar representation of a single column's data.
- **Batch**: Collection of vectors representing a set of rows.
- **Type System**: Type definitions and metadata.
- **Null Bitmaps**: Efficient NULL value tracking.

For detailed information about Vector and Batch containers, including their APIs and usage patterns, see [Vector and Batch Containers](#6.1).

---

## Data Structure Hierarchy

The following diagram shows how the core data structures relate to each other:

```mermaid
graph TB
    subgraph "Batch Level"
        Batch["Batch<br/>(batch.Batch)"]
        Attrs["Attrs: []string"]
        Vecs["Vecs: []*Vector"]
        RowCount["rowCount: int"]
    end
    
    subgraph "Vector Level"
        Vector["Vector<br/>(vector.Vector)"]
        VectorClass["class: int<br/>(FLAT/CONSTANT/DIST)"]
        VectorType["typ: types.Type"]
        VectorData["data: []byte"]
        VectorArea["area: []byte"]
        VectorLength["length: int"]
        VectorNsp["nsp: nulls.Nulls"]
    end
    
    subgraph "Type System"
        Type["Type<br/>(types.Type)"]
        TypeOid["Oid: T"]
        TypeSize["Size: int32"]
        TypeWidth["Width: int32"]
        TypeScale["Scale: int32"]
    end
    
    subgraph "Null Tracking"
        Nulls["Nulls<br/>(nulls.Nulls)"]
        Bitmap["np: bitmap.Bitmap"]
        BitmapData["data: []uint64"]
        BitmapLen["len: int64"]
        BitmapCount["count: int64"]
    end
    
    Batch --> Attrs
    Batch --> Vecs
    Batch --> RowCount
    
    Vecs --> Vector
    
    Vector --> VectorClass
    Vector --> VectorType
    Vector --> VectorData
    Vector --> VectorArea
    Vector --> VectorLength
    Vector --> VectorNsp
    
    VectorType --> Type
    Type --> TypeOid
    Type --> TypeSize
    Type --> TypeWidth
    Type --> TypeScale
    
    VectorNsp --> Nulls
    Nulls --> Bitmap
    Bitmap --> BitmapData
    Bitmap --> BitmapLen
    Bitmap --> BitmapCount
```

**Sources:** [pkg/container/batch/batch.go:71-77](), [pkg/container/vector/vector.go:72-139](), [pkg/container/types/types.go:150-166](), [pkg/container/nulls/nulls.go:31-33](), [pkg/common/bitmap/bitmap.go:75-80]()

---

## Vector Structure

A `Vector` is the fundamental unit for representing columnar data. Each vector contains values for a single column across multiple rows.

```mermaid
graph LR
    subgraph "Vector Memory Layout"
        V["Vector (vector.Vector)"]
        
        subgraph "Fixed-Size Data"
            D["data []byte"]
            D1["[Fixed-width binary values]"]
        end
        
        subgraph "Variable-Length Data"
            A["area []byte"]
            A1["[Var-len payloads]"]
            Varlena["data stores types.Varlena"]
        end
        
        subgraph "Metadata"
            Class["class: FLAT|CONSTANT|DIST"]
            Typ["typ: types.Type"]
            Len["length: int"]
        end
        
        subgraph "Null Bitmap"
            Nsp["nsp: nulls.Nulls"]
            Bits["bitmap.data []uint64"]
        end
    end
    
    V --> D
    V --> A
    V --> Class
    V --> Typ
    V --> Len
    V --> Nsp
    
    D --> D1
    A --> A1
    D -.references.-> Varlena
    Varlena -.points to.-> A
    Nsp --> Bits
```

### Vector Classes

The `class` field determines how vector data is stored and accessed:

| Class | Constant | Description |
|-------|----------|-------------|
| `FLAT` | 0 | Uncompressed vector with one value per row. |
| `CONSTANT` | 1 | Scalar value replicated across all rows. |
| `DIST` | 2 | Dictionary-encoded vector. |

For constant vectors, only one value is stored in `data`, regardless of the `length`. This optimization is critical for scalar expressions.

**Sources:** [pkg/container/vector/vector.go:39-43](), [pkg/container/vector/vector.go:72-139]()

---

## Type System

MatrixOne's type system defines the data types that vectors can contain. The `Type` struct carries both type identity and metadata.

```mermaid
graph TB
    subgraph "Type Categories"
        T["types.T (uint8)"]
        
        subgraph "Numeric Types"
            N1["T_int8, T_int16, T_int32, T_int64"]
            N2["T_uint8, T_uint16, T_uint32, T_uint64"]
            N3["T_float32, T_float64"]
            N4["T_decimal64, T_decimal128, T_decimal256"]
        end
        
        subgraph "Temporal Types"
            Temp["T_date, T_datetime, T_time, T_timestamp, T_year"]
        end
        
        subgraph "String Types"
            S1["T_char, T_varchar, T_binary, T_varbinary, T_json, T_blob, T_text"]
        end
        
        subgraph "Special Types"
            Sp["T_uuid, T_TS, T_Rowid, T_Blockid"]
        end
        
        subgraph "Array Types"
            Arr["T_array_float32, T_array_float64, T_array_int8, T_array_uint8"]
        end
    end
    
    subgraph "Type Metadata"
        TypeStruct["Type Struct"]
        Oid["Oid: T"]
        Size["Size: int32"]
        Width["Width: int32"]
        Scale["Scale: int32"]
    end
    
    T --> N1
    T --> N2
    T --> N3
    T --> N4
    T --> Temp
    T --> S1
    T --> Sp
    T --> Arr
    
    TypeStruct --> Oid
    TypeStruct --> Size
    TypeStruct --> Width
    TypeStruct --> Scale
    
    Oid -.uses.-> T
```

### Fixed-Size vs Variable-Length Types

The type system distinguishes between two fundamental categories:

- **Fixed-Size Types**: Have a predictable size per value and are stored directly in `Vector.data` as contiguous bytes (e.g., `int64`, `float32`).
- **Variable-Length Types**: Store `Varlena` headers in `Vector.data`, with actual content stored in `Vector.area` (e.g., `varchar`, `json`, `array_float32`).

For details on encoding, see [Type System and Encoding](#6.2).

**Sources:** [pkg/container/types/types.go:27-107](), [pkg/container/types/types.go:150-166]()

---

## Null Representation

NULL values are tracked using compressed bitmaps rather than storing a NULL indicator with each value.

```mermaid
graph TB
    subgraph "Null Tracking Architecture"
        V["Vector"]
        
        subgraph "Data Storage"
            Data["data: [v0][v1][v2][v3][v4]"]
        end
        
        subgraph "Null Bitmap"
            Nulls["nsp: nulls.Nulls"]
            BM["np: bitmap.Bitmap"]
            BitmapData["data: []uint64"]
        end
        
        subgraph "Bitmap Operations"
            Ops["Add(row)<br/>Del(row)<br/>Contains(row)<br/>Any(nsp)"]
        end
    end
    
    V --> Data
    V --> Nulls
    Nulls --> BM
    BM --> BitmapData
    Nulls -.provides.-> Ops
```

### Bitmap Implementation Details

The `Bitmap` struct stores bits in an array of `uint64` values. Each bit represents whether a row at that index is NULL.

**Sources:** [pkg/container/nulls/nulls.go:31-33](), [pkg/common/bitmap/bitmap.go:106-121](), [pkg/container/nulls/nulls.go:157-163]()

---

## Batch Structure

A `Batch` groups multiple vectors to represent a set of rows with multiple columns. It is the primary unit of data transfer in the execution engine.

```mermaid
graph TB
    subgraph "Batch Structure"
        B["Batch (batch.Batch)"]
        
        subgraph "Schema"
            Attrs["Attrs: []string"]
        end
        
        subgraph "Data"
            Vecs["Vecs: []*Vector"]
        end
        
        subgraph "Metadata"
            RC["rowCount: int"]
        end
    end
    
    B --> Attrs
    B --> Vecs
    B --> RC
```

### Batch Invariants

All vectors in a batch must satisfy these invariants:
1. **Length consistency**: `Vecs[i].Length() == rowCount` for all vectors.
2. **Schema consistency**: `len(Attrs) == len(Vecs)`.

**Sources:** [pkg/container/batch/batch.go:134-148](), [pkg/container/batch/batch.go:71-77]()

---

## Memory Management and Accessors

MatrixOne utilizes a custom memory pool (`mpool.MPool`) to manage the backing storage for `Vector` data and areas.

### Key Accessor Patterns

- `MustFixedColWithTypeCheck[T](v)`: Returns the vector's backing data reinterpreted as a slice of type `T`.
- `MustVarlenaRawData(v)`: Returns the `Varlena` headers and the `area` byte slice for variable-length columns.
- `IsNull(row)`: Checks the `nulls.Nulls` bitmap for the presence of a NULL value.

**Sources:** [pkg/container/vector/tools.go:63-66](), [pkg/container/vector/tools.go:196-200](), [pkg/container/vector/vector.go:569-577]()

---

## Storage Format

For details on how these structures are persisted to S3 in a binary columnar format, see [ObjectIO Format](#6.3).

---

# Page: Vector and Batch Containers

# Vector and Batch Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/arenaskl/skl.go](pkg/common/arenaskl/skl.go)
- [pkg/common/arenaskl/skl_test.go](pkg/common/arenaskl/skl_test.go)
- [pkg/common/bitmap/bitmap.go](pkg/common/bitmap/bitmap.go)
- [pkg/common/bitmap/bitmap_test.go](pkg/common/bitmap/bitmap_test.go)
- [pkg/common/bitmap/types.go](pkg/common/bitmap/types.go)
- [pkg/common/hashmap/keycodec/keycodec.go](pkg/common/hashmap/keycodec/keycodec.go)
- [pkg/common/hashmap/keycodec/keycodec_test.go](pkg/common/hashmap/keycodec/keycodec_test.go)
- [pkg/common/mpool/mpool.go](pkg/common/mpool/mpool.go)
- [pkg/common/mpool/mpool_test.go](pkg/common/mpool/mpool_test.go)
- [pkg/container/batch/allocation_account_test.go](pkg/container/batch/allocation_account_test.go)
- [pkg/container/batch/batch.go](pkg/container/batch/batch.go)
- [pkg/container/batch/batch_test.go](pkg/container/batch/batch_test.go)
- [pkg/container/batch/types.go](pkg/container/batch/types.go)
- [pkg/container/nulls/nulls.go](pkg/container/nulls/nulls.go)
- [pkg/container/nulls/nulls_external_test.go](pkg/container/nulls/nulls_external_test.go)
- [pkg/container/nulls/nulls_test.go](pkg/container/nulls/nulls_test.go)
- [pkg/container/types/types.go](pkg/container/types/types.go)
- [pkg/container/vector/allocation_account_test.go](pkg/container/vector/allocation_account_test.go)
- [pkg/container/vector/functionTool_test.go](pkg/container/vector/functionTool_test.go)
- [pkg/container/vector/functionTools.go](pkg/container/vector/functionTools.go)
- [pkg/container/vector/tools.go](pkg/container/vector/tools.go)
- [pkg/container/vector/vector.go](pkg/container/vector/vector.go)
- [pkg/container/vector/vector_test.go](pkg/container/vector/vector_test.go)
- [pkg/container/vector/versions.go](pkg/container/vector/versions.go)
- [pkg/objectio/bitmap.go](pkg/objectio/bitmap.go)
- [pkg/objectio/bitmap_test.go](pkg/objectio/bitmap_test.go)
- [pkg/sql/colexec/aggexec/aggState.go](pkg/sql/colexec/aggexec/aggState.go)
- [pkg/sql/colexec/aggexec/aggexec_bench_test.go](pkg/sql/colexec/aggexec/aggexec_bench_test.go)
- [pkg/sql/colexec/aggexec/any2.go](pkg/sql/colexec/aggexec/any2.go)
- [pkg/sql/colexec/aggexec/any2_test.go](pkg/sql/colexec/aggexec/any2_test.go)
- [pkg/sql/colexec/aggexec/capacity_preflight.go](pkg/sql/colexec/aggexec/capacity_preflight.go)
- [pkg/sql/colexec/aggexec/capacity_preflight_edge_test.go](pkg/sql/colexec/aggexec/capacity_preflight_edge_test.go)
- [pkg/sql/colexec/aggexec/count2.go](pkg/sql/colexec/aggexec/count2.go)
- [pkg/sql/colexec/aggexec/count2_test.go](pkg/sql/colexec/aggexec/count2_test.go)
- [pkg/sql/colexec/aggexec/minmax2.go](pkg/sql/colexec/aggexec/minmax2.go)
- [pkg/sql/colexec/aggexec/minmax2_test.go](pkg/sql/colexec/aggexec/minmax2_test.go)
- [pkg/sql/colexec/evalExpressionAllocation_test.go](pkg/sql/colexec/evalExpressionAllocation_test.go)
- [pkg/sql/colexec/hashbuild/expression_memory_test.go](pkg/sql/colexec/hashbuild/expression_memory_test.go)
- [pkg/sql/colexec/spillutil/allocation_account_test.go](pkg/sql/colexec/spillutil/allocation_account_test.go)
- [pkg/sql/colexec/spillutil/join_spill.go](pkg/sql/colexec/spillutil/join_spill.go)
- [pkg/sql/colexec/spillutil/join_spill_test.go](pkg/sql/colexec/spillutil/join_spill_test.go)
- [pkg/vm/process/process.go](pkg/vm/process/process.go)
- [pkg/vm/process/process2.go](pkg/vm/process/process2.go)
- [pkg/vm/process/types.go](pkg/vm/process/types.go)
- [test/distributed/cases/dml/update/update_nullable_index_alignment.result](test/distributed/cases/dml/update/update_nullable_index_alignment.result)
- [test/distributed/cases/dml/update/update_nullable_index_alignment.sql](test/distributed/cases/dml/update/update_nullable_index_alignment.sql)

</details>



## Purpose and Scope

This document describes the core data structures used throughout MatrixOne for representing and processing columnar data: **Vector** and **Batch**. These structures form the foundation of data movement through the query execution pipeline.

- **Vector** represents a single column of typed data with null tracking and support for constant (scalar) optimization.
- **Batch** represents a collection of vectors, forming a horizontal slice of table data (a set of rows).

For information about how these structures are used in query execution, see [Query Compilation and Execution](#3.3). For storage-level data structures, see [Local TAE and Checkpointing](#4.2).

---

## Vector: Columnar Data Container

### Overview

The `Vector` struct represents a column of data in MatrixOne's columnar execution engine. It stores data in a cache-friendly format optimized for vectorized processing.

**Sources:** [pkg/container/vector/vector.go:72-139]()

### Natural Language to Code Entity Space: Vector
```mermaid
graph TB
    subgraph Vector["Vector (pkg/container/vector/vector.go)"]
        class["class: int<br/>(FLAT/CONSTANT/DIST)"]
        typ["typ: types.Type"]
        data["data: []byte<br/>(fixed-size elements)"]
        area["area: []byte<br/>(variable-length storage)"]
        length["length: int"]
        nsp["nsp: nulls.Nulls<br/>(null bitmap)"]
        gsp["gsp: nulls.Nulls<br/>(grouping bitmap)"]
        flags["flags:<br/>cantFreeData, cantFreeArea<br/>sorted, isBin, offHeap"]
    end
    
    typ --> data
    typ --> area
    data --> length
    nsp -.->|"tracks nulls for"| length
```

**Core Vector Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `class` | `int` | Vector class: `FLAT` (0), `CONSTANT` (1), `DIST` (2) |
| `typ` | `types.Type` | Data type information (Oid, Width, Scale) |
| `data` | `[]byte` | Raw byte storage for fixed-size elements or `Varlena` headers |
| `area` | `[]byte` | Storage area for variable-length data (strings, blobs, arrays) |
| `length` | `int` | Number of logical elements in the vector |
| `nsp` | `nulls.Nulls` | Bitmap tracking which positions are NULL |
| `gsp` | `nulls.Nulls` | Bitmap for grouping information (used in aggregation) |
| `sorted` | `bool` | Optimization flag indicating sorted data |
| `offHeap` | `bool` | Whether memory is allocated outside mpool |

**Sources:** [pkg/container/vector/vector.go:72-139](), [pkg/container/vector/vector.go:39-43]()

---

### Vector Classes

Vectors support three storage classes for optimization:

```mermaid
graph LR
    subgraph Classes["Vector Classes (vector.go)"]
        FLAT["FLAT (0)<br/>Uncompressed vector<br/>length elements stored"]
        CONSTANT["CONSTANT (1)<br/>Scalar value<br/>1 element, length repetitions"]
        DIST["DIST (2)<br/>Dictionary encoded"]
    end
    
    FLAT -->|"data[0..length*typeSize]"| FlatData["Flat Data Array"]
    CONSTANT -->|"data[0..typeSize]"| ConstData["Single Value"]
```

- **FLAT Vector**: The standard uncompressed representation where all elements are stored explicitly. [pkg/container/vector/vector.go:40]()
- **CONSTANT Vector**: Optimized representation for scalar values. Only one element is stored in `data`, but `length` indicates how many times it logically repeats. This is crucial for efficient constant folding. [pkg/container/vector/vector.go:41]()

**Sources:** [pkg/container/vector/vector.go:39-43](), [pkg/container/vector/vector.go:150-163]()

---

### Memory Layout

#### Fixed-Size Types
For fixed-size types (`int32`, `float64`, etc.), data is stored directly in the `data` slice. Access is typically handled via `ToSlice` or `MustFixedColWithTypeCheck`.

**Sources:** [pkg/container/vector/vector.go:165-172](), [pkg/container/vector/tools.go:63-66]()

#### Variable-Length Types
For variable-length types (`varchar`, `json`), the `data` slice stores `Varlena` headers (24 bytes) that point into the `area` slice. 

```mermaid
graph TB
    subgraph VarlenLayout["Varlena Layout (pkg/container/types/types.go)"]
        direction TB
        vec2["Vector"]
        data2["data: []Varlena"]
        area2["area: []byte"]
        
        subgraph DataVarlena["data: Varlena headers"]
            v0["[0-23]: Varlena<br/>(offset=0, len=5)"]
            v1["[24-47]: Varlena<br/>(offset=5, len=5)"]
        end
        
        subgraph AreaData["area: actual string data"]
            s0["[0-4]: 'hello'"]
            s1["[5-9]: 'world'"]
        end
    end
    
    vec2 --> data2
    vec2 --> area2
    data2 --> DataVarlena
    area2 --> AreaData
    v0 -.->|"points to"| s0
    v1 -.->|"points to"| s1
```

Small strings (<= 23 bytes) can be stored inline within the `Varlena` itself to avoid `area` lookups.

**Sources:** [pkg/container/vector/vector.go:82](), [pkg/container/vector/tools.go:81-91]()

---

## Null Handling

MatrixOne uses bitmap-based null tracking for space efficiency.

### Nulls Structure
The `nulls.Nulls` struct wraps a `bitmap.Bitmap`.

**Sources:** [pkg/container/nulls/nulls.go:31-33]()

### Bitmap Operations
MatrixOne provides a robust `Bitmap` implementation in `pkg/common/bitmap`.

| Operation | Function | File Reference |
|-----------|----------|----------------|
| Check null | `Contains(row uint64)` | [pkg/container/nulls/nulls.go:157-159]() |
| Set null | `Add(row uint64)` | [pkg/container/nulls/nulls.go:165-171]() |
| Add range | `AddRange(start, end uint64)` | [pkg/container/nulls/nulls.go:177-182]() |
| Logical Or | `Or(nsp, m, r *Nulls)` | [pkg/container/nulls/nulls.go:71-89]() |

**Sources:** [pkg/common/bitmap/bitmap.go:106-121](), [pkg/container/nulls/nulls.go:157-182]()

---

## Batch: Row Collection Container

A `Batch` represents a horizontal slice of table data—a collection of vectors with a consistent row count.

### Natural Language to Code Entity Space: Batch
```mermaid
graph TB
    subgraph Batch["Batch (pkg/container/batch/types.go)"]
        Attrs["Attrs: []string<br/>(column names)"]
        Vecs["Vecs: []*Vector<br/>(column data)"]
        rowCount["rowCount: int"]
        Recursive["Recursive: int32<br/>(CTE control)"]
        ShuffleIDX["ShuffleIDX: int32"]
        ExtraBuf["ExtraBuf: []byte"]
    end
    
    Vecs -->|"index 0"| V1["Vector (user_id)"]
    Vecs -->|"index 1"| V2["Vector (name)"]
    Vecs -->|"index 2"| V3["Vector (age)"]
```

**Batch Fields:**
- `Attrs`: Column names. [pkg/container/batch/types.go:48]()
- `Vecs`: Array of column vectors. [pkg/container/batch/types.go:50]()
- `rowCount`: Number of rows in the batch. [pkg/container/batch/types.go:52]()
- `Recursive`: Used for recursive CTE processing (0: normal, 1: last, 2: end). [pkg/container/batch/types.go:56]()

**Sources:** [pkg/container/batch/types.go:45-59]()

---

## Memory Management and MPool

MatrixOne utilizes a custom memory pool (`mpool.MPool`) to track and manage allocations for Vectors and Batches.

### Allocation and Deallocation
- `mpool.Alloc`: Allocates memory from the pool. [pkg/common/mpool/mpool.go:357-360]()
- `Vector.Free`: Releases `data` and `area` buffers back to the pool. [pkg/container/vector/vector.go:506-538]()
- `Batch.Clean`: Iterates through all vectors and calls `Free`. [pkg/container/batch/batch.go:505-522]()

### Resource Tracking
The `MPoolStats` struct tracks `NumAllocBytes`, `NumFreeBytes`, and `HighWaterMark`.

**Sources:** [pkg/common/mpool/mpool.go:47-59](), [pkg/common/mpool/mpool.go:199-214]()

---

## Serialization

### Vector Serialization
Vectors are serialized into a binary format for RPC and storage.
1. `class` (int)
2. `typ` (types.Type)
3. `length` (int)
4. `nsp` (nulls.Nulls)
5. `data` ([]byte)
6. `area` ([]byte)

**Sources:** [pkg/container/vector/vector.go:706-761]()

### Batch Serialization
`Batch.MarshalBinaryTo` serializes the row count, vector count, individual vectors, and attribute names.

**Sources:** [pkg/container/batch/batch.go:150-163](), [pkg/container/batch/batch.go:161-273]()

---

## Function Parameter Wrappers

To optimize expression evaluation, MatrixOne uses the `FunctionParameterWrapper` interface. This allows functions to access vector data efficiently without constant branching on the vector class (FLAT vs CONSTANT).

| Implementation | Purpose |
|----------------|---------|
| `FunctionParameterScalar` | Optimized for CONSTANT vectors. |
| `FunctionParameterNormal` | Standard access for FLAT vectors with nulls. |
| `FunctionParameterWithoutNull` | Fast path for FLAT vectors with no nulls. |

**Sources:** [pkg/container/vector/functionTools.go:31-51](), [pkg/container/vector/functionTools.go:60-172]()

---

## Key Functions and Methods

### Vector
- `NewVec(typ types.Type)`: Creates a new vector. [pkg/container/vector/vector.go:387-393]()
- `AppendFixed(vec, value, isNull, mp)`: Appends a fixed-size value. [pkg/container/vector/vector.go:1011-1033]()
- `SetLength(n)`: Adjusts the logical length. [pkg/container/vector/vector.go:540-555]()
- `Shrink(sels)`: Filters the vector based on selection indices. [pkg/container/vector/vector.go:1155-1217]()

### Batch
- `New(attrs)`: Creates a new batch. [pkg/container/batch/batch.go:71-77]()
- `SetLength(bat, n)`: Sets the length for the batch and all its vectors. [pkg/container/batch/batch.go:134-139]()
- `GetVector(pos)`: Retrieves a vector by index. [pkg/container/batch/batch.go:305-307]()

**Sources:** [pkg/container/vector/vector.go:387-1217](), [pkg/container/batch/batch.go:71-307]()

---

# Page: Type System and Encoding

# Type System and Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/hashmap/inthashmap.go](pkg/common/hashmap/inthashmap.go)
- [pkg/common/hashmap/inthashmap_test.go](pkg/common/hashmap/inthashmap_test.go)
- [pkg/common/hashmap/iterator.go](pkg/common/hashmap/iterator.go)
- [pkg/common/hashmap/strhashmap.go](pkg/common/hashmap/strhashmap.go)
- [pkg/common/hashmap/strhashmap_benchmark_test.go](pkg/common/hashmap/strhashmap_benchmark_test.go)
- [pkg/common/hashmap/strhashmap_lazy_test.go](pkg/common/hashmap/strhashmap_lazy_test.go)
- [pkg/common/hashmap/strhashmap_test.go](pkg/common/hashmap/strhashmap_test.go)
- [pkg/common/hashmap/types.go](pkg/common/hashmap/types.go)
- [pkg/common/malloc/inuse_tracking_allocator.go](pkg/common/malloc/inuse_tracking_allocator.go)
- [pkg/common/malloc/inuse_tracking_allocator_test.go](pkg/common/malloc/inuse_tracking_allocator_test.go)
- [pkg/compare/arraycompare.go](pkg/compare/arraycompare.go)
- [pkg/compare/compare.go](pkg/compare/compare.go)
- [pkg/compare/compare_test.go](pkg/compare/compare_test.go)
- [pkg/compare/strcompare.go](pkg/compare/strcompare.go)
- [pkg/container/bytejson/README.md](pkg/container/bytejson/README.md)
- [pkg/container/bytejson/bytejosn_modifier_test.go](pkg/container/bytejson/bytejosn_modifier_test.go)
- [pkg/container/bytejson/bytejson.go](pkg/container/bytejson/bytejson.go)
- [pkg/container/bytejson/bytejson_modifier.go](pkg/container/bytejson/bytejson_modifier.go)
- [pkg/container/bytejson/bytejson_test.go](pkg/container/bytejson/bytejson_test.go)
- [pkg/container/bytejson/path.go](pkg/container/bytejson/path.go)
- [pkg/container/bytejson/path_test.go](pkg/container/bytejson/path_test.go)
- [pkg/container/bytejson/types.go](pkg/container/bytejson/types.go)
- [pkg/container/bytejson/utils.go](pkg/container/bytejson/utils.go)
- [pkg/container/hashtable/common.go](pkg/container/hashtable/common.go)
- [pkg/container/hashtable/hash.go](pkg/container/hashtable/hash.go)
- [pkg/container/hashtable/hash_amd64.go](pkg/container/hashtable/hash_amd64.go)
- [pkg/container/hashtable/hash_amd64.s](pkg/container/hashtable/hash_amd64.s)
- [pkg/container/hashtable/hash_arm64.go](pkg/container/hashtable/hash_arm64.go)
- [pkg/container/hashtable/hash_arm64.s](pkg/container/hashtable/hash_arm64.s)
- [pkg/container/hashtable/hash_test.go](pkg/container/hashtable/hash_test.go)
- [pkg/container/hashtable/int64_hash_map.go](pkg/container/hashtable/int64_hash_map.go)
- [pkg/container/hashtable/malloc.go](pkg/container/hashtable/malloc.go)
- [pkg/container/hashtable/string_hash_map.go](pkg/container/hashtable/string_hash_map.go)
- [pkg/container/hashtable/util_test.go](pkg/container/hashtable/util_test.go)
- [pkg/container/types/decimal.go](pkg/container/types/decimal.go)
- [pkg/container/types/decimal_test.go](pkg/container/types/decimal_test.go)
- [pkg/container/types/encoding.go](pkg/container/types/encoding.go)
- [pkg/container/types/encoding_test.go](pkg/container/types/encoding_test.go)
- [pkg/container/types/json_test.go](pkg/container/types/json_test.go)
- [pkg/container/types/txnts.go](pkg/container/types/txnts.go)
- [pkg/objectio/block_info.go](pkg/objectio/block_info.go)
- [pkg/objectio/block_info_test.go](pkg/objectio/block_info_test.go)
- [pkg/sort/sort.go](pkg/sort/sort.go)
- [pkg/sort/sort_test.go](pkg/sort/sort_test.go)
- [pkg/sql/colexec/aggexec/avg_tw_cache2.go](pkg/sql/colexec/aggexec/avg_tw_cache2.go)
- [pkg/sql/colexec/aggexec/avg_tw_result2.go](pkg/sql/colexec/aggexec/avg_tw_result2.go)
- [pkg/sql/colexec/aggexec/sum_decimal_fast_test.go](pkg/sql/colexec/aggexec/sum_decimal_fast_test.go)
- [pkg/sql/colexec/top/allocation_account_test.go](pkg/sql/colexec/top/allocation_account_test.go)
- [pkg/sql/plan/function/arith_decimal_fast.go](pkg/sql/plan/function/arith_decimal_fast.go)
- [pkg/sql/plan/function/arith_decimal_fast_test.go](pkg/sql/plan/function/arith_decimal_fast_test.go)
- [pkg/sql/plan/function/arithmetic.go](pkg/sql/plan/function/arithmetic.go)
- [pkg/sql/plan/function/baseTemplate.go](pkg/sql/plan/function/baseTemplate.go)
- [pkg/sql/plan/function/decimal256_support_test.go](pkg/sql/plan/function/decimal256_support_test.go)
- [pkg/sql/plan/function/div_issue_test.go](pkg/sql/plan/function/div_issue_test.go)
- [pkg/sql/plan/function/func_builtin.go](pkg/sql/plan/function/func_builtin.go)
- [pkg/sql/plan/function/func_builtin_json.go](pkg/sql/plan/function/func_builtin_json.go)
- [pkg/sql/plan/function/func_builtin_test.go](pkg/sql/plan/function/func_builtin_test.go)
- [pkg/sql/plan/function/func_json_valid_test.go](pkg/sql/plan/function/func_json_valid_test.go)
- [pkg/sql/plan/function/func_unary.go](pkg/sql/plan/function/func_unary.go)
- [pkg/sql/plan/function/func_unary_test.go](pkg/sql/plan/function/func_unary_test.go)
- [pkg/sql/plan/function/function_id.go](pkg/sql/plan/function/function_id.go)
- [pkg/sql/plan/function/function_id_test.go](pkg/sql/plan/function/function_id_test.go)
- [pkg/sql/plan/function/list_builtIn.go](pkg/sql/plan/function/list_builtIn.go)
- [pkg/sql/plan/mysql_special_order_provenance_test.go](pkg/sql/plan/mysql_special_order_provenance_test.go)
- [pkg/tests/issues/issue_26012_test.go](pkg/tests/issues/issue_26012_test.go)
- [pkg/tests/issues/issue_26873_test.go](pkg/tests/issues/issue_26873_test.go)
- [pkg/tests/issues/issue_27187_test.go](pkg/tests/issues/issue_27187_test.go)
- [pkg/tests/issues/issue_27392_test.go](pkg/tests/issues/issue_27392_test.go)
- [pkg/vm/engine/readutil/expr_filter_decimal_test.go](pkg/vm/engine/readutil/expr_filter_decimal_test.go)
- [pkg/vm/engine/tae/compute/compare.go](pkg/vm/engine/tae/compute/compare.go)
- [pkg/vm/engine/tae/compute/compare_test.go](pkg/vm/engine/tae/compute/compare_test.go)
- [pkg/vm/engine/tae/compute/compute.go](pkg/vm/engine/tae/compute/compute.go)
- [pkg/vm/engine/tae/compute/compute_test.go](pkg/vm/engine/tae/compute/compute_test.go)
- [pkg/vm/engine/tae/index/zm.go](pkg/vm/engine/tae/index/zm.go)
- [pkg/vm/engine/tae/index/zm_test.go](pkg/vm/engine/tae/index/zm_test.go)
- [test/distributed/cases/dtype/decimal.result](test/distributed/cases/dtype/decimal.result)
- [test/distributed/cases/dtype/decimal.test](test/distributed/cases/dtype/decimal.test)
- [test/distributed/cases/dtype/decimal_scientific_notation.result](test/distributed/cases/dtype/decimal_scientific_notation.result)
- [test/distributed/cases/dtype/decimal_scientific_notation.test](test/distributed/cases/dtype/decimal_scientific_notation.test)
- [test/distributed/cases/dtype/numeric.result](test/distributed/cases/dtype/numeric.result)
- [test/distributed/cases/dtype/numeric.sql](test/distributed/cases/dtype/numeric.sql)
- [test/distributed/cases/function/func_json_array_append.result](test/distributed/cases/function/func_json_array_append.result)
- [test/distributed/cases/function/func_json_extract.result](test/distributed/cases/function/func_json_extract.result)
- [test/distributed/cases/function/func_json_extract.test](test/distributed/cases/function/func_json_extract.test)
- [test/distributed/cases/function/func_json_value.result](test/distributed/cases/function/func_json_value.result)
- [test/distributed/cases/function/func_json_value.test](test/distributed/cases/function/func_json_value.test)
- [test/distributed/cases/git4data/branch/diff/diff_14.result](test/distributed/cases/git4data/branch/diff/diff_14.result)
- [test/distributed/cases/git4data/branch/diff/diff_14.sql](test/distributed/cases/git4data/branch/diff/diff_14.sql)

</details>



MatrixOne implements a comprehensive type system supporting standard SQL types, semi-structured JSON data, and advanced vector types for AI applications. The system emphasizes efficient columnar storage, vectorized execution, and optimized encoding for distributed environments.

## 1. Type Definitions and OIDs

The core of the type system is defined by the `T` type (Object Identifier), which categorizes every supported data type in MatrixOne.

### Supported Type Categories
MatrixOne supports several categories of types, ranging from fixed-length numerics to variable-length strings and specialized types like JSON and Arrays.

| Category | Types (OIDs) |
| :--- | :--- |
| **Numeric** | `T_int8`, `T_int16`, `T_int32`, `T_int64`, `T_uint8`, `T_uint16`, `T_uint32`, `T_uint64`, `T_float32`, `T_float64` |
| **Decimal** | `T_decimal64`, `T_decimal128`, `T_decimal256` |
| **Temporal** | `T_date`, `T_time`, `T_datetime`, `T_timestamp`, `T_year` |
| **String** | `T_char`, `T_varchar`, `T_text`, `T_binary`, `T_varbinary`, `T_blob` |
| **Semi-Structured** | `T_json` |
| **Vector/Array** | `T_array_float32`, `T_array_float64`, `T_array_int8`, `T_array_uint8`, `T_array_bf16` |
| **Special** | `T_bool`, `T_bit`, `T_enum`, `T_uuid`, `T_geometry` |

Sources: [pkg/sql/plan/function/list_builtIn.go:30-49](), [pkg/sql/plan/function/function_id_test.go:89-118]()

### Decimal Implementation
Decimals are implemented as fixed-precision integers to ensure exact arithmetic. MatrixOne provides three widths:
*   **Decimal64**: 64-bit representation [pkg/container/types/decimal.go:51-52]().
*   **Decimal128**: 128-bit representation using two `uint64` (`B0_63`, `B64_127`) [pkg/container/types/decimal.go:53-54]().
*   **Decimal256**: 256-bit representation for ultra-high precision [pkg/container/types/decimal.go:64-66]().

## 2. Data Encoding and Storage

MatrixOne uses specific encoding schemes for in-memory processing (Vectors) and persistent storage.

### JSON Encoding (`ByteJson`)
JSON data is stored in a binary format called `ByteJson`. This format allows for efficient extraction and manipulation without re-parsing the entire JSON string.

*   **Structure**: The binary layout includes a type code followed by data [pkg/container/bytejson/bytejson.go:109-112]().
*   **Type Codes**: Internally uses `TpCode` (e.g., `TpCodeObject`, `TpCodeArray`, `TpCodeString`, `TpCodeInt64`) [pkg/container/bytejson/bytejson.go:192-232]().
*   **Parsing**: The `ParseJsonByte` function converts raw JSON bytes into the optimized `ByteJson` format [pkg/container/bytejson/bytejson.go:139-146]().

### Zone Maps (Metadata Indexing)
Zone Maps (`ZM`) are used for storage-level pruning. They store the Min/Max values and optionally the Sum of a block of data.

*   **Layout**: A 64-byte structure containing `min` (30 bytes), `max` (30 bytes), `scale`, and `type` [pkg/vm/engine/tae/index/zm.go:36-54]().
*   **Pruning**: The `FastContainsAny` and `containsBytes` functions use the ZM boundaries to skip blocks during query execution [pkg/vm/engine/tae/index/zm.go:283-313]().

### Type Mapping Diagram
The following diagram illustrates how SQL-level types map to internal Go structures and OIDs.

**SQL Type to Internal Structure Mapping**
```mermaid
graph TD
    subgraph "SQL Space"
        SQL_INT["INT64"]
        SQL_DEC["DECIMAL128"]
        SQL_JSON["JSON"]
        SQL_VEC["ARRAY(FLOAT32)"]
    end

    subgraph "Code Entity Space (pkg/container/types)"
        OID_INT["T_int64"]
        OID_DEC["T_decimal128"]
        OID_JSON["T_json"]
        OID_VEC["T_array_float32"]
        
        GO_INT64["int64"]
        GO_DEC128["Decimal128 struct"]
        GO_BJ["ByteJson struct"]
    end

    SQL_INT --> OID_INT
    SQL_DEC --> OID_DEC
    SQL_JSON --> OID_JSON
    SQL_VEC --> OID_VEC

    OID_INT --> GO_INT64
    OID_DEC --> GO_DEC128
    OID_JSON --> GO_BJ
```
Sources: [pkg/container/types/decimal.go:53-54](), [pkg/container/bytejson/bytejson.go:15-34](), [pkg/sql/plan/function/list_builtIn.go:30-49]()

## 3. Comparison Utilities

MatrixOne provides optimized comparison functions for all supported types, which are critical for joins, sorting, and filtering.

### Decimal Comparison
Comparison for decimals involves scaling both operands to the same precision before comparing the underlying integer values.
*   `CompareDecimal64WithScale`: Handles 64-bit decimal comparison with varying scales [pkg/container/types/decimal.go:201-238]().
*   `CompareDecimal128WithScale`: Handles 128-bit decimal comparison [pkg/container/types/decimal.go:240-270]().

### Unary Operations
The system defines a generic framework for unary operations (e.g., `ABS`, `SIGN`) across different types:
*   **Arithmetic**: `AbsInt64`, `AbsFloat64`, `AbsDecimal128` [pkg/sql/plan/function/func_unary.go:79-128]().
*   **Sign Detection**: `SignInt64`, `SignDecimal128` [pkg/sql/plan/function/func_unary.go:132-191]().
*   **Vector Operations**: `AbsArray` supports element-wise absolute value calculation for vector types [pkg/sql/plan/function/func_unary.go:208-210]().

## 4. Hash Maps and Key Encoding

For hash-based operations (Hash Joins, Group By), MatrixOne uses specialized hash maps that encode multi-column keys into a single string or integer.

### String Hash Map (`StrHashMap`)
The `StrHashMap` is used when keys are strings or when multiple columns are combined into a composite key.
*   **Iterator**: The `strHashmapIterator` handles the batch processing of vectors into hash keys [pkg/common/hashmap/strhashmap.go:76-80]().
*   **Key Preparation**: `prepareHashKeys` calculates the required buffer size for encoded keys and performs the actual encoding [pkg/common/hashmap/strhashmap.go:98-230]().
*   **JSON Keys**: JSON values are canonicalized before hashing to ensure that different JSON representations of the same object result in the same hash [pkg/common/hashmap/strhashmap.go:164-182]().

**Data Flow: Vector to Hash Key**
```mermaid
sequenceDiagram
    participant V as Vector (pkg/container/vector)
    participant I as strHashmapIterator
    participant KC as keycodec (pkg/common/hashmap/keycodec)
    participant HM as StringHashMap (pkg/container/hashtable)

    V->>I: vecs (Multiple Columns)
    I->>I: prepareHashKeys()
    loop For Each Row
        I->>KC: Encode Fixed/Var/JSON
        KC-->>I: Encoded Byte Slice
    end
    I->>HM: Insert/Find(keyBuffer)
    HM-->>I: Row ID / Group ID
```
Sources: [pkg/common/hashmap/strhashmap.go:98-242](), [pkg/common/hashmap/strhashmap.go:176-182]()

## 5. Temporal Types and Logic

MatrixOne handles various temporal functions with awareness of precision (FSP - Fractional Seconds Precision).

*   **Current Time**: `builtInCurrentTimestamp` and `builtInSysdate` handle `now()` and `sysdate()` with precision up to 6 digits [pkg/sql/plan/function/func_builtin.go:105-153]().
*   **Intervals**: `ToInterval` normalizes dynamic string intervals (e.g., '1 DAY') into internal representations for date arithmetic [pkg/sql/plan/function/func_builtin.go:78-103]().
*   **Differences**: `builtInDateDiff` calculates the number of days between two `Date` types [pkg/sql/plan/function/func_builtin.go:56-74]().

Sources: [pkg/sql/plan/function/func_builtin.go:56-153]()

---

# Page: ObjectIO Format

# ObjectIO Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mongodb-connector.yml](.github/workflows/mongodb-connector.yml)
- [pkg/container/vector/unionbatch_fastpath_test.go](pkg/container/vector/unionbatch_fastpath_test.go)
- [pkg/objectio/block.go](pkg/objectio/block.go)
- [pkg/objectio/buffer.go](pkg/objectio/buffer.go)
- [pkg/objectio/column.go](pkg/objectio/column.go)
- [pkg/objectio/const.go](pkg/objectio/const.go)
- [pkg/objectio/constructors.go](pkg/objectio/constructors.go)
- [pkg/objectio/extent.go](pkg/objectio/extent.go)
- [pkg/objectio/funcs.go](pkg/objectio/funcs.go)
- [pkg/objectio/funcs_test.go](pkg/objectio/funcs_test.go)
- [pkg/objectio/ioutil/loadfuncs.go](pkg/objectio/ioutil/loadfuncs.go)
- [pkg/objectio/ioutil/pipeline.go](pkg/objectio/ioutil/pipeline.go)
- [pkg/objectio/ioutil/pipeline_test.go](pkg/objectio/ioutil/pipeline_test.go)
- [pkg/objectio/ioutil/prefetch.go](pkg/objectio/ioutil/prefetch.go)
- [pkg/objectio/ioutil/reader.go](pkg/objectio/ioutil/reader.go)
- [pkg/objectio/meta.go](pkg/objectio/meta.go)
- [pkg/objectio/meta_test.go](pkg/objectio/meta_test.go)
- [pkg/objectio/object.go](pkg/objectio/object.go)
- [pkg/objectio/object_stats.go](pkg/objectio/object_stats.go)
- [pkg/objectio/object_stats_test.go](pkg/objectio/object_stats_test.go)
- [pkg/objectio/reader.go](pkg/objectio/reader.go)
- [pkg/objectio/types.go](pkg/objectio/types.go)
- [pkg/objectio/vector_topn.go](pkg/objectio/vector_topn.go)
- [pkg/objectio/versions.go](pkg/objectio/versions.go)
- [pkg/objectio/writer.go](pkg/objectio/writer.go)
- [pkg/objectio/writer_test.go](pkg/objectio/writer_test.go)
- [pkg/publication/filter_object_batch.go](pkg/publication/filter_object_batch.go)
- [pkg/publication/filter_object_batch_test.go](pkg/publication/filter_object_batch_test.go)
- [pkg/sql/colexec/table_scan/late_materialization.go](pkg/sql/colexec/table_scan/late_materialization.go)
- [pkg/sql/colexec/table_scan/late_materialization_test.go](pkg/sql/colexec/table_scan/late_materialization_test.go)
- [pkg/vm/engine/disttae/logtailreplay/object_list_test.go](pkg/vm/engine/disttae/logtailreplay/object_list_test.go)
- [pkg/vm/engine/readutil/reader.go](pkg/vm/engine/readutil/reader.go)
- [pkg/vm/engine/readutil/reader_test.go](pkg/vm/engine/readutil/reader_test.go)
- [pkg/vm/engine/tae/blockio/read.go](pkg/vm/engine/tae/blockio/read.go)
- [pkg/vm/engine/tae/blockio/read_test.go](pkg/vm/engine/tae/blockio/read_test.go)
- [pkg/vm/engine/tae/containers/batch.go](pkg/vm/engine/tae/containers/batch.go)
- [pkg/vm/engine/tae/containers/batch_test.go](pkg/vm/engine/tae/containers/batch_test.go)
- [pkg/vm/engine/tae/containers/factory.go](pkg/vm/engine/tae/containers/factory.go)
- [pkg/vm/engine/tae/containers/mock.go](pkg/vm/engine/tae/containers/mock.go)
- [pkg/vm/engine/tae/containers/types.go](pkg/vm/engine/tae/containers/types.go)
- [pkg/vm/engine/tae/containers/utils.go](pkg/vm/engine/tae/containers/utils.go)
- [pkg/vm/engine/tae/containers/vector.go](pkg/vm/engine/tae/containers/vector.go)
- [pkg/vm/engine/tae/containers/vector_test.go](pkg/vm/engine/tae/containers/vector_test.go)
- [pkg/vm/engine/tae/db/dbutils/runtime.go](pkg/vm/engine/tae/db/dbutils/runtime.go)
- [pkg/vm/engine/tae/index/filter.go](pkg/vm/engine/tae/index/filter.go)
- [pkg/vm/engine/tae/index/filter_test.go](pkg/vm/engine/tae/index/filter_test.go)
- [pkg/vm/engine/tae/index/indexwrapper/immutindex.go](pkg/vm/engine/tae/index/indexwrapper/immutindex.go)
- [pkg/vm/engine/tae/index/tree.go](pkg/vm/engine/tae/index/tree.go)
- [pkg/vm/engine/tae/index/tree_test.go](pkg/vm/engine/tae/index/tree_test.go)
- [pkg/vm/engine/tae/index/types.go](pkg/vm/engine/tae/index/types.go)
- [pkg/vm/engine/tae/logtail/service/unhappy_path_test.go](pkg/vm/engine/tae/logtail/service/unhappy_path_test.go)
- [pkg/vm/engine/tae/mergesort/aobj_merger.go](pkg/vm/engine/tae/mergesort/aobj_merger.go)
- [pkg/vm/engine/tae/mergesort/func.go](pkg/vm/engine/tae/mergesort/func.go)
- [pkg/vm/engine/tae/mergesort/func_test.go](pkg/vm/engine/tae/mergesort/func_test.go)
- [pkg/vm/engine/tae/mergesort/mergesort_test.go](pkg/vm/engine/tae/mergesort/mergesort_test.go)
- [pkg/vm/engine/tae/mergesort/types.go](pkg/vm/engine/tae/mergesort/types.go)
- [pkg/vm/engine/tae/tables/functions.go](pkg/vm/engine/tae/tables/functions.go)
- [pkg/vm/engine/tae/tables/functions_test.go](pkg/vm/engine/tae/tables/functions_test.go)
- [pkg/vm/engine/tae/tables/object_test.go](pkg/vm/engine/tae/tables/object_test.go)
- [pkg/vm/engine/tae/txn/txnimpl/base_table.go](pkg/vm/engine/tae/txn/txnimpl/base_table.go)
- [pkg/vm/engine/tae/txn/txnimpl/index.go](pkg/vm/engine/tae/txn/txnimpl/index.go)

</details>



ObjectIO is the binary format used by MatrixOrigin for storing columnar data objects on S3 or local disk. It is designed for high-performance analytical queries, supporting columnar layout, compression, zone maps, and bloom filters. The format follows a structured layout consisting of a header, data blocks, metadata, and a footer.

## Object Layout

An Object is the physical unit of storage. It contains multiple blocks, where each block corresponds to a set of rows (typically 8192 rows by default in TAE). The physical file layout is as follows:

1.  **Header**: 64 bytes containing magic numbers and version information `[pkg/objectio/meta.go:27]()`.
2.  **Data Area**: Contains the actual column data for all blocks. Data is compressed using algorithms like LZ4 or LZ4-Chunked `[pkg/objectio/constructors.go:158-166]()`.
3.  **Bloom Filter Area**: Contains serialized bloom filters for indexing `[pkg/objectio/meta.go:144-145]()`.
4.  **Zone Map Area**: Contains min-max statistics for each column in each block `[pkg/objectio/meta.go:148-149]()`.
5.  **Object Metadata**: Encapsulates block headers and column metadata `[pkg/objectio/meta.go:29-55]()`.
6.  **Footer**: 64 bytes at the end of the file containing the extent (offset and length) of the Object Metadata `[pkg/objectio/meta.go:26]()`.

### Logical Structure to Code Entity Mapping

The following diagram maps the logical components of the ObjectIO format to the corresponding Go structures and types.

```mermaid
graph TD
    subgraph "Natural Language Space"
        OBJ["Object File"]
        BLK["Data Block"]
        COL["Column Data"]
        META["Metadata"]
    end

    subgraph "Code Entity Space"
        ObjectWriter["objectWriterV1 (pkg/objectio/writer.go)"]
        ObjectMeta["ObjectMeta (pkg/objectio/meta.go)"]
        BlockHeader["BlockHeader (pkg/objectio/meta.go)"]
        ColumnMeta["ColumnMeta (pkg/objectio/meta.go)"]
        Extent["Extent (pkg/objectio/extent.go)"]
    end

    OBJ --> ObjectWriter
    BLK --> BlockHeader
    COL --> ColumnMeta
    META --> ObjectMeta
    ColumnMeta --> Extent
```

**Sources:** `[pkg/objectio/meta.go:26-167]()`, `[pkg/objectio/writer.go:157-181]()`.

## Metadata and Extents

Metadata is accessed by reading the **Footer** first to locate the **ObjectMeta** extent.

### ObjectMeta
`ObjectMeta` is a byte slice that encodes the `BlockHeader` and `ColumnMeta` for the entire object.
- **BlockHeader**: Stores table ID, block ID, row count, column count, and the location of Bloom Filters and Zone Maps `[pkg/objectio/meta.go:169-235]()`.
- **ColumnMeta**: Stores the `Extent` of each column's data `[pkg/objectio/meta.go:41-46]()`.

### Extents
An `Extent` describes a contiguous range of bytes in the file. It includes:
- **Offset**: Starting position in the file.
- **Length**: Compressed size on disk.
- **OriginSize**: Decompressed size.
- **Algorithm**: Compression algorithm used (None, LZ4, or LZ4-Chunked) `[pkg/objectio/constructors.go:183-203]()`.

**Sources:** `[pkg/objectio/meta.go:29-74]()`, `[pkg/objectio/constructors.go:43-51]()`.

## Object Writer

The `objectWriterV1` is responsible for serializing batches of data into the ObjectIO format. It uses a `WriteArena` to manage off-heap memory during the write process to minimize GC pressure `[pkg/objectio/writer.go:50-82]()`.

### Data Flow in Writer

```mermaid
sequenceDiagram
    participant App as "Caller (TAE/BlockIO)"
    participant OW as "objectWriterV1"
    participant Arena as "WriteArena"
    participant FS as "FileService"

    App->>OW: Write(batch)
    OW->>Arena: Alloc(buffer)
    OW->>OW: Serialize Columns
    OW->>OW: Compress Data (LZ4/Chunked)
    OW->>OW: Generate ZoneMaps/BloomFilters
    App->>OW: WriteEnd(options)
    OW->>OW: Build ObjectMeta & Footer
    OW->>FS: Write(Object Data)
```

### Key Writer Functions
- `NewObjectWriterSpecial`: Initializes a writer for specific types (Normal, Checkpoint, ETL, etc.) `[pkg/objectio/writer.go:209-238]()`.
- `Write`: Appends a `batch.Batch` to the object. It handles column-wise serialization and compression `[pkg/objectio/writer.go:226-238]()`.
- `WriteEnd`: Finalizes the object, writing the metadata area and the footer `[pkg/objectio/writer_test.go:104-109]()`.

**Sources:** `[pkg/objectio/writer.go:50-181]()`, `[pkg/objectio/writer.go:209-238]()`.

## Object Reader

The `objectReaderV1` provides methods to selectively read data from S3 using the metadata.

### Reading Workflow
1.  **Read Meta**: The reader first fetches the footer and then the `ObjectMeta` extent using `ReadMeta` `[pkg/objectio/reader.go:129-155]()`.
2.  **Read Blocks**: Based on the metadata, the reader identifies which columns and blocks are needed.
3.  **IO Entry Generation**: It creates `fileservice.IOEntry` objects for the specific `Extent` of the required columns `[pkg/objectio/funcs.go:148-203]()`.
4.  **Decompression**: Data is decompressed via `constructorFactory` before being returned as a `Vector` `[pkg/objectio/constructors.go:150-178]()`.

### Specialized Read Functions
- `ReadOneBlock`: Reads specific columns for a single block `[pkg/objectio/reader.go:157-170]()`.
- `ReadZM`: Reads Zone Maps for filtering `[pkg/objectio/reader.go:113-127]()`.
- `ReadOneBF`: Reads the bloom filter for a specific block `[pkg/objectio/reader.go:230-253]()`.

**Sources:** `[pkg/objectio/reader.go:30-170]()`, `[pkg/objectio/funcs.go:122-225]()`.

## Columnar Data and Caching

ObjectIO integrates deeply with `fileservice` caching. 

### Chunked Compression
For large columns, MatrixOne uses `LZ4Chunked` compression. This allows the reader to decompress only specific chunks of a column rather than the entire extent, which is critical for performance when only a few rows are needed `[pkg/objectio/constructors.go:158-160]()`.

### Vector Construction
When data is read, it is converted into `containers.Vector` or `vector.Vector`. 
- **Fixed-size columns**: Can often be zero-copy decoded from the cache `[pkg/objectio/writer_test.go:145-148]()`.
- **Varlen columns**: Managed with a validation marker `validatedVectorCacheData` to ensure memory safety when multiple readers access the same cached data `[pkg/objectio/constructors.go:57-116]()`.

**Sources:** `[pkg/objectio/constructors.go:150-203]()`, `[pkg/vm/engine/tae/containers/vector.go:32-64]()`.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cdc/reader_v2_change_collector.go](pkg/cdc/reader_v2_change_collector.go)
- [pkg/cdc/reader_v2_data_processor.go](pkg/cdc/reader_v2_data_processor.go)
- [pkg/cdc/sinker.go](pkg/cdc/sinker.go)
- [pkg/cdc/sinker_test.go](pkg/cdc/sinker_test.go)
- [pkg/cdc/sinker_v2.go](pkg/cdc/sinker_v2.go)
- [pkg/cdc/sinker_v2_command.go](pkg/cdc/sinker_v2_command.go)
- [pkg/cdc/sinker_v2_command_test.go](pkg/cdc/sinker_v2_command_test.go)
- [pkg/cdc/sinker_v2_executor.go](pkg/cdc/sinker_v2_executor.go)
- [pkg/cdc/sinker_v2_executor_test.go](pkg/cdc/sinker_v2_executor_test.go)
- [pkg/cdc/sinker_v2_test.go](pkg/cdc/sinker_v2_test.go)
- [pkg/cdc/sql_builder.go](pkg/cdc/sql_builder.go)
- [pkg/cdc/sql_builder_clear_errors_test.go](pkg/cdc/sql_builder_clear_errors_test.go)
- [pkg/cdc/table_change_stream.go](pkg/cdc/table_change_stream.go)
- [pkg/cdc/table_change_stream_test.go](pkg/cdc/table_change_stream_test.go)
- [pkg/cdc/table_scanner.go](pkg/cdc/table_scanner.go)
- [pkg/cdc/table_scanner_test.go](pkg/cdc/table_scanner_test.go)
- [pkg/cdc/types.go](pkg/cdc/types.go)
- [pkg/cdc/types_test.go](pkg/cdc/types_test.go)
- [pkg/cdc/util.go](pkg/cdc/util.go)
- [pkg/cdc/util_test.go](pkg/cdc/util_test.go)
- [pkg/cdc/watermark_updater.go](pkg/cdc/watermark_updater.go)
- [pkg/cdc/watermark_updater_test.go](pkg/cdc/watermark_updater_test.go)
- [pkg/frontend/cdc_exector.go](pkg/frontend/cdc_exector.go)
- [pkg/frontend/cdc_start_cleanup_test.go](pkg/frontend/cdc_start_cleanup_test.go)
- [pkg/frontend/cdc_state_machine.go](pkg/frontend/cdc_state_machine.go)
- [pkg/frontend/cdc_state_machine_test.go](pkg/frontend/cdc_state_machine_test.go)
- [pkg/frontend/cdc_test.go](pkg/frontend/cdc_test.go)
- [pkg/sql/plan/apply_indices_hnsw.go](pkg/sql/plan/apply_indices_hnsw.go)
- [pkg/sql/plan/apply_indices_ivfflat.go](pkg/sql/plan/apply_indices_ivfflat.go)
- [pkg/sql/plan/apply_indices_vector.go](pkg/sql/plan/apply_indices_vector.go)
- [pkg/sql/plan/ivfflat_include_modes_test.go](pkg/sql/plan/ivfflat_include_modes_test.go)
- [pkg/vectorindex/ivfflat/getbloomfilter_test.go](pkg/vectorindex/ivfflat/getbloomfilter_test.go)
- [pkg/vectorindex/ivfflat/kmeans/balanced/balanced.go](pkg/vectorindex/ivfflat/kmeans/balanced/balanced.go)
- [pkg/vectorindex/ivfflat/kmeans/balanced/balanced_test.go](pkg/vectorindex/ivfflat/kmeans/balanced/balanced_test.go)
- [pkg/vectorindex/ivfflat/kmeans/device/cpu.go](pkg/vectorindex/ivfflat/kmeans/device/cpu.go)
- [pkg/vectorindex/ivfflat/kmeans/device/gpu.go](pkg/vectorindex/ivfflat/kmeans/device/gpu.go)
- [pkg/vectorindex/ivfflat/plan_reader.go](pkg/vectorindex/ivfflat/plan_reader.go)
- [pkg/vectorindex/ivfflat/plan_reader_test.go](pkg/vectorindex/ivfflat/plan_reader_test.go)
- [pkg/vectorindex/ivfflat/relation_search.go](pkg/vectorindex/ivfflat/relation_search.go)
- [test/distributed/cases/array/array_index_knn.result](test/distributed/cases/array/array_index_knn.result)
- [test/distributed/cases/array/array_index_knn.sql](test/distributed/cases/array/array_index_knn.sql)
- [test/distributed/cases/vector/vector_index.result](test/distributed/cases/vector/vector_index.result)
- [test/distributed/cases/vector/vector_index.sql](test/distributed/cases/vector/vector_index.sql)
- [test/distributed/cases/vector/vector_ivf_retry.result](test/distributed/cases/vector/vector_ivf_retry.result)
- [test/distributed/cases/vector/vector_ivf_retry.sql](test/distributed/cases/vector/vector_ivf_retry.sql)

</details>



MatrixOne extends traditional relational database capabilities with a suite of advanced features designed for modern data workloads. These include high-performance vector search for AI applications, sophisticated full-text search, real-time data synchronization via CDC, and deep integration with open table formats like Apache Iceberg.

### Feature Overview

The following table summarizes the advanced capabilities provided by MatrixOne:

| Feature | Primary Use Case | Key Code Components |
|:---|:---|:---|
| **Vector Search** | AI/ML, Recommendation, RAG | `ivfflat`, `hnsw`, `apply_indices_vector.go` |
| **Full-Text Search** | Log analysis, Positional search | `fulltext`, `WAND` engine |
| **CDC** | Real-time replication, ETL | `pkg/cdc`, `Sinker`, `WatermarkUpdater` |
| **Iceberg Integration** | Data Lakehouse, Open storage | `IcebergCatalog`, `objectio` |
| **AI/ML Integration** | Model inference, NLP | `onnx_run`, `datalink` |
| **Pub/Sub** | Cross-account data sharing | `Publication`, `Subscription` |

---

### Vector Index and Search
MatrixOne provides native support for vector data types and high-performance Approximate Nearest Neighbor (ANN) search. It supports multiple indexing algorithms including IVFFLAT and HNSW, with an adaptive planning mechanism that chooses between "pre-filter" and "post-filter" strategies based on statistics [pkg/sql/plan/apply_indices_ivfflat.go:122-168]().

The system integrates with GPU acceleration via `cuVS` for compute-intensive clustering tasks [pkg/vectorindex/ivfflat/kmeans/device/gpu.go]().

*   **Key Concepts**: L2 Distance, Cosine Similarity, Inner Product, IVFFLAT/HNSW indices.
*   **Adaptive Nprobe**: Dynamically adjusts search parameters based on query selectivity [pkg/sql/plan/apply_indices_ivfflat.go:170-189]().

For details, see [Vector Index and Search](#7.1).

---

### Full-Text Search
The full-text search (FTS) system supports two distinct engines. The classic engine (v1) provides standard keyword search, while the newer positional engine (v2) utilizes the WAND (Weak AND) algorithm for efficient top-k retrieval and BM25 scoring.

*   **Tokenization**: Supports `Jieba` for Chinese and `simple` tokenizers for standard text.
*   **Maintenance**: Asynchronous index maintenance ensures query performance is not impacted by heavy ingestion.

For details, see [Full-Text Search](#7.2).

---

### Change Data Capture (CDC)
MatrixOne CDC enables real-time data replication to external MySQL-compatible targets. It uses a pull-based architecture where `ChangeReader` components monitor table changes via logtails and stream them to a `Sinker` [pkg/cdc/types.go:149-180]().

#### CDC Architecture: NL to Code Entity Space
The diagram below shows how the CDC high-level concepts map to the `pkg/cdc` implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Replication Task"]
        State["Watermark/Progress"]
        Target["Downstream Sink"]
    end

    subgraph "Code Entity Space"
        CDCTaskExecutor["CDCTaskExecutor (pkg/frontend/cdc_exector.go)"]
        WatermarkUpdater["WatermarkUpdater (pkg/cdc/watermark_updater.go)"]
        Sinker["Sinker (pkg/cdc/sinker.go)"]
        MysqlSinker["CreateMysqlSinker2 (pkg/cdc/sinker_v2.go)"]
    end

    Task -.-> CDCTaskExecutor
    State -.-> WatermarkUpdater
    Target -.-> Sinker
    Sinker --> MysqlSinker
```
Sources: [pkg/cdc/types.go:52-60](), [pkg/cdc/sinker.go:26-58](), [pkg/frontend/cdc_exector.go:97-133]()

For details, see [Change Data Capture (CDC)](#7.3).

---

### Iceberg Table Integration
MatrixOne integrates with Apache Iceberg to provide Lakehouse capabilities. This allows MatrixOne to act as a compute engine over open storage formats, supporting metadata handling, DML operations, and catalog management for Iceberg tables.

*   **Catalog Management**: Supports multiple catalog types for Iceberg metadata resolution.
*   **Unified Storage**: Leverages the `FileService` abstraction to read Iceberg data files stored on S3 or local disk.

For details, see [Iceberg Table Integration](#7.4).

---

### AI/ML Integration
Beyond vector search, MatrixOne provides built-in functions for AI/ML workflows. This includes the `onnx_run` function for in-database model inference and `datalink` abstractions for processing unstructured documents like PDF and DOCX.

*   **Model Inference**: Execute ONNX models directly within SQL queries.
*   **Document Processing**: Extract text and metadata from files for vectorization and RAG (Retrieval-Augmented Generation) pipelines.

For details, see [AI/ML Integration](#7.5).

---

### Publication and Subscription
The Pub/Sub system enables secure, cross-account data sharing within a MatrixOne cluster. An account can "publish" specific databases or tables, which other accounts can then "subscribe" to, creating a virtual link to the data without physical duplication.

#### Pub/Sub Resolution: NL to Code Entity Space
The following diagram illustrates how the SQL-level Pub/Sub actions interact with the internal engine.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Pub["Create Publication"]
        Sub["Create Subscription"]
        Query["Query Subscribed Table"]
    end

    subgraph "Code Entity Space"
        Plan["QueryBuilder (pkg/sql/plan/build.go)"]
        Disttae["Disttae Engine (pkg/vm/engine/disttae)"]
        Catalog["mo_catalog.mo_pubs"]
    end

    Pub --> Catalog
    Sub --> Catalog
    Query --> Plan
    Plan --> Disttae
    Disttae --"Resolves Sub"--> Catalog
```
Sources: [pkg/cdc/types.go:85-91](), [pkg/sql/plan/apply_indices_vector.go:41-58]()

For details, see [Publication and Subscription](#7.6).

---
**Sources:**
- [pkg/cdc/sinker.go:1-144]()
- [pkg/cdc/types.go:1-235]()
- [pkg/cdc/watermark_updater.go:15-139]()
- [pkg/frontend/cdc_exector.go:67-133]()
- [pkg/sql/plan/apply_indices_ivfflat.go:65-168]()
- [pkg/sql/plan/apply_indices_vector.go:41-172]()

---

# Page: Vector Index and Search

# Vector Index and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/catalog/secondary_index_utils.go](pkg/catalog/secondary_index_utils.go)
- [pkg/container/types/array.go](pkg/container/types/array.go)
- [pkg/container/types/array_test.go](pkg/container/types/array_test.go)
- [pkg/sql/colexec/productl2/product_l2.go](pkg/sql/colexec/productl2/product_l2.go)
- [pkg/sql/compile/ddl_index_algo.go](pkg/sql/compile/ddl_index_algo.go)
- [pkg/sql/plan/apply_indices_hnsw.go](pkg/sql/plan/apply_indices_hnsw.go)
- [pkg/sql/plan/apply_indices_ivfflat.go](pkg/sql/plan/apply_indices_ivfflat.go)
- [pkg/sql/plan/apply_indices_vector.go](pkg/sql/plan/apply_indices_vector.go)
- [pkg/sql/plan/build_vector_index_util.go](pkg/sql/plan/build_vector_index_util.go)
- [pkg/sql/plan/ivfflat_include_modes_test.go](pkg/sql/plan/ivfflat_include_modes_test.go)
- [pkg/vectorindex/ivfflat/getbloomfilter_test.go](pkg/vectorindex/ivfflat/getbloomfilter_test.go)
- [pkg/vectorindex/ivfflat/kmeans/balanced/balanced.go](pkg/vectorindex/ivfflat/kmeans/balanced/balanced.go)
- [pkg/vectorindex/ivfflat/kmeans/balanced/balanced_test.go](pkg/vectorindex/ivfflat/kmeans/balanced/balanced_test.go)
- [pkg/vectorindex/ivfflat/kmeans/device/cpu.go](pkg/vectorindex/ivfflat/kmeans/device/cpu.go)
- [pkg/vectorindex/ivfflat/kmeans/device/gpu.go](pkg/vectorindex/ivfflat/kmeans/device/gpu.go)
- [pkg/vectorindex/ivfflat/kmeans/elkans/clusterer.go](pkg/vectorindex/ivfflat/kmeans/elkans/clusterer.go)
- [pkg/vectorindex/ivfflat/kmeans/elkans/clusterer_bench_test.go](pkg/vectorindex/ivfflat/kmeans/elkans/clusterer_bench_test.go)
- [pkg/vectorindex/ivfflat/kmeans/elkans/clusterer_test.go](pkg/vectorindex/ivfflat/kmeans/elkans/clusterer_test.go)
- [pkg/vectorindex/ivfflat/kmeans/elkans/initializer.go](pkg/vectorindex/ivfflat/kmeans/elkans/initializer.go)
- [pkg/vectorindex/ivfflat/kmeans/elkans/initializer_test.go](pkg/vectorindex/ivfflat/kmeans/elkans/initializer_test.go)
- [pkg/vectorindex/ivfflat/kmeans/types.go](pkg/vectorindex/ivfflat/kmeans/types.go)
- [pkg/vectorindex/ivfflat/plan_reader.go](pkg/vectorindex/ivfflat/plan_reader.go)
- [pkg/vectorindex/ivfflat/plan_reader_test.go](pkg/vectorindex/ivfflat/plan_reader_test.go)
- [pkg/vectorindex/ivfflat/relation_search.go](pkg/vectorindex/ivfflat/relation_search.go)
- [pkg/vectorindex/metric/distance_func.go](pkg/vectorindex/metric/distance_func.go)
- [pkg/vectorindex/metric/distance_func_test.go](pkg/vectorindex/metric/distance_func_test.go)
- [pkg/vectorindex/metric/types.go](pkg/vectorindex/metric/types.go)
- [pkg/vectorize/moarray/external.go](pkg/vectorize/moarray/external.go)
- [pkg/vectorize/moarray/external_test.go](pkg/vectorize/moarray/external_test.go)
- [test/distributed/cases/array/array.result](test/distributed/cases/array/array.result)
- [test/distributed/cases/array/array.sql](test/distributed/cases/array/array.sql)
- [test/distributed/cases/array/array_index.result](test/distributed/cases/array/array_index.result)
- [test/distributed/cases/array/array_index.sql](test/distributed/cases/array/array_index.sql)
- [test/distributed/cases/array/array_index_knn.result](test/distributed/cases/array/array_index_knn.result)
- [test/distributed/cases/array/array_index_knn.sql](test/distributed/cases/array/array_index_knn.sql)
- [test/distributed/cases/vector/vector_index.result](test/distributed/cases/vector/vector_index.result)
- [test/distributed/cases/vector/vector_index.sql](test/distributed/cases/vector/vector_index.sql)
- [test/distributed/cases/vector/vector_ivf_retry.result](test/distributed/cases/vector/vector_ivf_retry.result)
- [test/distributed/cases/vector/vector_ivf_retry.sql](test/distributed/cases/vector/vector_ivf_retry.sql)

</details>



MatrixOne provides high-performance vector search capabilities integrated directly into the distributed SQL engine. It supports several Approximate Nearest Neighbor (ANN) search algorithms, including **IVFFLAT**, **IVFPQ**, **HNSW**, and **CAGRA**, with optional GPU acceleration via **cuVS**.

## 1. Overview and Architecture

Vector search in MatrixOne is built upon the `VECF32` and `VECF64` columnar types [pkg/container/types/array.go:1-100](). These types store dense float arrays in a contiguous binary format, allowing for efficient SIMD-accelerated distance computations [pkg/vectorize/moarray/external.go:1-50]().

The vector index system follows a **Multi-Table Index** architecture. Unlike B-Tree indexes, a single vector index is decomposed into multiple hidden system tables to store metadata, centroids, and entry-to-centroid mappings [pkg/sql/plan/apply_indices_ivfflat.go:31-51]().

### Data Flow for Vector Search
1.  **Index Creation**: When `CREATE INDEX ... USING IVFFLAT` is executed, the CN node orchestrates a distributed build process using hidden tables [pkg/sql/compile/ddl_index_algo.go:168-202]().
2.  **Query Planning**: The `QueryBuilder` detects distance functions (e.g., `L2_DISTANCE`) in the `ORDER BY` clause and attempts to rewrite the plan to use an available vector index [pkg/sql/plan/apply_indices_vector.go:91-130]().
3.  **Execution**: The query is transformed into a JOIN between the base table and a specialized **Table Function** (TVF) that performs the ANN search [pkg/sql/plan/apply_indices_hnsw.go:174-192]().

## 2. Supported Algorithms and Plugins

MatrixOne utilizes a plugin-based framework for vector algorithms, defined in `pkg/catalog/secondary_index_utils.go`.

| Algorithm | Type | Description |
| :--- | :--- | :--- |
| `IVFFLAT` | Inverted File | Clusters vectors into `lists`. Fast build, moderate search speed. [pkg/catalog/secondary_index_utils.go:35]() |
| `IVFPQ` | Inverted File + PQ | Adds Product Quantization for memory efficiency. [pkg/catalog/secondary_index_utils.go:40]() |
| `HNSW` | Graph-based | Hierarchical Navigable Small World. High recall and fast search. [pkg/catalog/secondary_index_utils.go:38]() |
| `CAGRA` | Graph-based (GPU) | Highly optimized for GPU execution via cuVS. [pkg/catalog/secondary_index_utils.go:39]() |

### Distance Metrics
The system supports multiple distance functions, mapped to internal `op_type` parameters:
*   `vector_l2_ops`: Euclidean distance (L2).
*   `vector_ip_ops`: Inner Product.
*   `vector_cosine_ops`: Cosine Similarity.

Sources: [pkg/catalog/secondary_index_utils.go:31-42](), [pkg/vectorindex/metric/distance_func.go:1-100]()

## 3. Implementation Detail: IVFFLAT

IVFFLAT implementation involves K-Means clustering of the vector space. The index is split into three hidden tables:
1.  **Metadata**: Stores algorithm parameters and versioning.
2.  **Centroids**: Stores the cluster center vectors.
3.  **Entries**: Maps base table Primary Keys (PK) to their nearest centroid.

### Diagram: Vector Index Structure
```mermaid
graph TD
    subgraph "SQL Interface"
        A["SELECT ... ORDER BY l2_distance(vec, '[1,2,3]') LIMIT 10"]
    end

    subgraph "Logical Plan Rewrite"
        B["QueryBuilder.buildVectorSortContext"] --> C["applyIndicesForSortUsingIvfflat"]
    end

    subgraph "Physical Execution (CN)"
        C --> D["IVFFLAT Scan TVF"]
        D --> E["Hidden: Centroids Table"]
        D --> F["Hidden: Entries Table"]
        G["Base Table Scan"]
    end

    D -- "Join on PK" --> G
```
Sources: [pkg/sql/plan/apply_indices_ivfflat.go:31-51](), [pkg/sql/plan/apply_indices_vector.go:91-97]()

## 4. KNN and ANN Search Flow

The MatrixOne planner automatically converts exact KNN (Top-K) queries into ANN searches when a suitable index exists.

### Search Modes
The `QueryBuilder` resolves the search strategy based on the `rank_option` or session variables:
*   **Pre-filter**: Applies SQL filters before performing the vector search.
*   **Post-filter**: Performs vector search first, then filters the results.
*   **Auto**: The system decides based on estimated selectivity and table size. If `table_rows < LIMIT * 2`, it forces a full table scan for 100% recall [pkg/sql/plan/apply_indices_ivfflat.go:65-115]().

### Adaptive Search (nprobe)
For IVF-based indexes, the system can adaptively increase `nprobe` (number of clusters to search) if a filter is applied, to maintain recall quality:
`adaptiveNprobe = max(baseNprobe, baseNprobe * sqrt(1.0 / selectivity))` [pkg/sql/plan/apply_indices_ivfflat.go:170-188]().

Sources: [pkg/sql/plan/apply_indices_ivfflat.go:122-168](), [pkg/sql/plan/apply_indices_vector.go:102-172]()

## 5. GPU Acceleration (cuVS)

MatrixOne integrates NVIDIA's **cuVS** library for GPU-accelerated vector operations.

*   **Detection**: The system checks for GPU availability via `gpumode.EffectiveGpuMode` [pkg/sql/colexec/productl2/product_l2.go:163]().
*   **Brute Force**: The `ProductL2` operator can offload distance calculations to the GPU during JOIN operations [pkg/sql/colexec/productl2/product_l2.go:164-175]().
*   **CAGRA**: This algorithm is specifically designed for high-throughput GPU graph search [pkg/catalog/secondary_index_utils.go:98-101]().

### Physical Execution Data Flow
```mermaid
sequenceDiagram
    participant CN as "CN: ProductL2 Operator"
    participant GPU as "GPU Device (cuVS)"
    participant Storage as "S3/Local Storage"

    CN->>Storage: Load Centroids/Vectors
    CN->>CN: types.BytesToArray[T] (Vector Decoding)
    CN->>GPU: Transfer Vectors to VRAM
    Note over GPU: Parallel Distance Computation
    GPU-->>CN: Return Top-K Indices/Distances
    CN->>CN: Construct Result Batch
```
Sources: [pkg/sql/colexec/productl2/product_l2.go:136-175](), [pkg/vectorindex/ivfflat/kmeans/device/gpu.go:1-50]()

## 6. Quantization and Over-fetching

To handle the accuracy-performance tradeoff, MatrixOne implements:
1.  **Quantization**: Supports `IVFPQ` to compress vectors into short codes, significantly reducing I/O and memory usage during search [pkg/catalog/secondary_index_utils.go:121-122]().
2.  **Over-fetching**: When a query has a `WHERE` clause (residual filter), the vector search TVF fetches more candidates than the final `LIMIT` (e.g., `LIMIT * 10`) to ensure that enough rows remain after filtering [pkg/sql/plan/apply_indices_hnsw.go:153-163]().

Sources: [pkg/sql/plan/apply_indices_hnsw.go:199-206](), [pkg/catalog/secondary_index_utils.go:103-106]()

---

# Page: Full-Text Search

# Full-Text Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/fulltext/fulltext.go](pkg/fulltext/fulltext.go)
- [pkg/fulltext/fulltext_test.go](pkg/fulltext/fulltext_test.go)
- [pkg/fulltext/jieba_test.go](pkg/fulltext/jieba_test.go)
- [pkg/fulltext/sql.go](pkg/fulltext/sql.go)
- [pkg/fulltext/sql_test.go](pkg/fulltext/sql_test.go)
- [pkg/fulltext/types.go](pkg/fulltext/types.go)
- [pkg/sql/colexec/apply/apply.go](pkg/sql/colexec/apply/apply.go)
- [pkg/sql/colexec/apply/apply_test.go](pkg/sql/colexec/apply/apply_test.go)
- [pkg/sql/colexec/apply/types.go](pkg/sql/colexec/apply/types.go)
- [pkg/sql/colexec/table_function/fulltext.go](pkg/sql/colexec/table_function/fulltext.go)
- [pkg/sql/colexec/table_function/fulltext_test.go](pkg/sql/colexec/table_function/fulltext_test.go)
- [pkg/sql/colexec/table_function/fulltext_tokenize.go](pkg/sql/colexec/table_function/fulltext_tokenize.go)
- [pkg/sql/colexec/table_function/fulltext_tokenize_test.go](pkg/sql/colexec/table_function/fulltext_tokenize_test.go)
- [pkg/sql/colexec/table_function/generate_series.go](pkg/sql/colexec/table_function/generate_series.go)
- [pkg/sql/colexec/table_function/generate_series_test.go](pkg/sql/colexec/table_function/generate_series_test.go)
- [pkg/sql/colexec/table_function/table_function.go](pkg/sql/colexec/table_function/table_function.go)
- [pkg/sql/colexec/table_function/types.go](pkg/sql/colexec/table_function/types.go)
- [pkg/sql/colexec/table_function/unnest.go](pkg/sql/colexec/table_function/unnest.go)
- [pkg/sql/colexec/table_function/unnest_test.go](pkg/sql/colexec/table_function/unnest_test.go)
- [pkg/sql/compile/generate_series_partition_test.go](pkg/sql/compile/generate_series_partition_test.go)
- [pkg/sql/plan/current_account.go](pkg/sql/plan/current_account.go)
- [pkg/sql/plan/fulltext.go](pkg/sql/plan/fulltext.go)
- [pkg/sql/plan/generate_series.go](pkg/sql/plan/generate_series.go)
- [pkg/sql/plan/plugin.go](pkg/sql/plan/plugin.go)
- [pkg/sql/plan/processlist.go](pkg/sql/plan/processlist.go)
- [pkg/sql/plan/rule/predicate_pushdown.go](pkg/sql/plan/rule/predicate_pushdown.go)
- [pkg/sql/plan/stage.go](pkg/sql/plan/stage.go)
- [pkg/sql/plan/system_view.go](pkg/sql/plan/system_view.go)
- [pkg/sql/plan/unnest.go](pkg/sql/plan/unnest.go)
- [test/distributed/cases/ddl/table_kind.result](test/distributed/cases/ddl/table_kind.result)
- [test/distributed/cases/fulltext/fulltext.result](test/distributed/cases/fulltext/fulltext.result)
- [test/distributed/cases/fulltext/fulltext.sql](test/distributed/cases/fulltext/fulltext.sql)
- [test/distributed/cases/fulltext/fulltext_bm25.result](test/distributed/cases/fulltext/fulltext_bm25.result)
- [test/distributed/cases/fulltext/fulltext_bm25.sql](test/distributed/cases/fulltext/fulltext_bm25.sql)
- [test/distributed/cases/fulltext/gojieba.result](test/distributed/cases/fulltext/gojieba.result)
- [test/distributed/cases/fulltext/gojieba.sql](test/distributed/cases/fulltext/gojieba.sql)
- [test/distributed/cases/function/table_func_generate_series.result](test/distributed/cases/function/table_func_generate_series.result)
- [test/distributed/cases/function/table_func_generate_series.test](test/distributed/cases/function/table_func_generate_series.test)
- [test/distributed/cases/join/apply.result](test/distributed/cases/join/apply.result)
- [test/distributed/cases/join/apply.sql](test/distributed/cases/join/apply.sql)

</details>



MatrixOne provides a robust full-text search system integrated into the SQL processing pipeline. It supports two primary execution paths: the classic full-text engine (v1) and a high-performance WAND-based positional engine (v2/fulltext2). The system supports multiple tokenization strategies, including `Jieba` for Chinese and a `simple` tokenizer for Western languages, and implements industry-standard scoring algorithms like **BM25** and **TF-IDF**.

## 1. System Architecture and Data Flow

The full-text search system bridges the gap between structured relational data and inverted index structures. When a full-text index is created, MatrixOne generates hidden auxiliary tables to store the inverted index data.

### 1.1 Logical Data Flow
The following diagram illustrates the lifecycle of a full-text search query, from the initial `MATCH() AGAINST()` call in SQL to the internal table functions that execute the search.

**Full-Text Search Execution Flow**
```mermaid
graph TD
    subgraph "SQL Interface"
        A["SELECT ... WHERE MATCH(col) AGAINST('query')"]
    end

    subgraph "Query Planning [pkg/sql/plan]"
        B["plan.BuildFulltextIndexScan"] --> C["Table Function: fulltext_index_scan"]
    end

    subgraph "Execution Layer [pkg/sql/colexec/table_function]"
        C --> D["fulltextState.start()"]
        D --> E["sqlexec.RunStreamingSql"]
        E --> F["Internal SQL on Inverted Index Tables"]
    end

    subgraph "Scoring & Ranking [pkg/fulltext]"
        F --> G["SearchAccum (BM25 / TF-IDF)"]
        G --> H["vectorindex.SearchResultHeap (Top-K)"]
    end

    H --> I["Output Batch to CN"]
```
**Sources:** [pkg/sql/colexec/table_function/fulltext.go:41-163](), [pkg/sql/colexec/table_function/table_function.go:177-185]()

## 2. Tokenization and Indexing

MatrixOne uses tokenization to break down source text into searchable terms. This is handled by the `fulltext_index_tokenize` table function during DML operations and index creation.

### 2.1 Tokenizer Types
*   **Simple:** Splits text based on whitespace and punctuation.
*   **Jieba:** Specifically designed for Chinese language segmentation.

### 2.2 Inverted Index Structure
The system maintains several internal tables for each full-text index:
*   **Index Table:** Maps words to `doc_id` and `pos` (position).
*   **Metadata Table:** Stores global statistics like total document count and average document length, which are essential for BM25 scoring.

**Sources:** [pkg/sql/colexec/table_function/table_function.go:33-35](), [pkg/sql/colexec/table_function/fulltext.go:41-44]()

## 3. Search Engines and Scoring

MatrixOne supports two distinct full-text engines, both accessible via table functions within the `pkg/sql/colexec/table_function` package.

### 3.1 Classic Engine (v1)
The classic engine uses `fulltext_index_scan` to perform searches. It executes internal SQL queries against the inverted index tables to gather term frequencies and document frequencies.

*   **Supported Modes:** `NATURAL LANGUAGE MODE` and `BOOLEAN MODE`.
*   **Boolean Operators:** Supports `+` (MUST), `-` (MUST NOT), `~` (NEGATION), `*` (WILDCARD), and `"` (PHRASE).

### 3.2 WAND-based Engine (fulltext2)
The `fulltext2_search` engine implements a more advanced **Weak AND (WAND)** algorithm. This engine is optimized for positional searches and high-performance Top-K retrieval.

### 3.3 Scoring Algorithms
The system allows users to configure the relevancy algorithm via the `ft_relevancy_algorithm` session variable.

| Algorithm | Description | Implementation Pointer |
| :--- | :--- | :--- |
| **BM25** | The default modern ranking function. | `fulltext.ALGO_BM25` |
| **TF-IDF** | Classic Term Frequency-Inverse Document Frequency. | `fulltext.ALGO_TF_IDF` |

**Sources:** [pkg/sql/colexec/table_function/fulltext.go:49-86](), [pkg/sql/colexec/table_function/fulltext_test.go:192-206](), [test/distributed/cases/fulltext/fulltext.sql:7-7]()

## 4. Code Entity Mapping

This section maps the logical components of the Full-Text Search system to specific Go structs and functions.

**Natural Language Space to Code Entity Space**
```mermaid
classDiagram
    class SQL_Function {
        MATCH()
        AGAINST()
    }
    class Table_Function_Operator {
        <<TableFunction>>
        fulltext_index_scan
        fulltext_index_tokenize
        fulltext2_search
    }
    class Execution_State {
        <<fulltextState>>
        inited bool
        sacc *SearchAccum
        minheap SearchResultHeap
        docLenMap map[any]int32
    }
    class Search_Accumulator {
        <<SearchAccum>>
        Score(doc_id, freq)
    }

    SQL_Function ..> Table_Function_Operator : triggers
    Table_Function_Operator *-- Execution_State : maintains
    Execution_State --> Search_Accumulator : uses for ranking
```
**Sources:** [pkg/sql/colexec/table_function/types.go:31-56](), [pkg/sql/colexec/table_function/fulltext.go:49-86]()

## 5. Implementation Details

### 5.1 Search State Management
The `fulltextState` struct in `pkg/sql/colexec/table_function/fulltext.go` is the core lifecycle controller for a search operation. It handles:
*   **Result Buffering:** `resbuf` stores intermediate `SearchResultAnyKey` objects.
*   **Memory Management:** Uses a `FixedBytePool` to manage memory for variable-width `doc_id` values (e.g., Varchar primary keys).
*   **Streaming:** Uses `streamCh` to process results from internal SQL execution asynchronously.

### 5.2 Top-K Retrieval
To optimize performance, the system uses a min-heap (`vectorindex.SearchResultHeap`) to maintain only the top `K` results based on the score. The `fulltextTopKLimit` function calculates appropriate bounds to ensure accuracy while minimizing memory usage.

**Sources:** [pkg/sql/colexec/table_function/fulltext.go:49-86](), [pkg/sql/colexec/table_function/fulltext_test.go:47-64]()

### 5.3 Cross-Account Search (Pub/Sub)
The system supports full-text search over subscribed tables. The `resolveExecutionTarget` function ensures that internal queries are executed with the correct `publisherAccount` and `publisherDB` context, quoting identifiers appropriately to prevent SQL injection.

**Sources:** [pkg/sql/colexec/table_function/fulltext.go:134-163](), [pkg/sql/colexec/table_function/fulltext_test.go:66-97]()

## 6. SQL Usage Examples

| Feature | SQL Syntax |
| :--- | :--- |
| **Create Index** | `CREATE FULLTEXT INDEX ftidx ON src (body, title);` |
| **Natural Language Search** | `SELECT * FROM src WHERE MATCH(body, title) AGAINST('red');` |
| **Boolean Search** | `SELECT * FROM src WHERE MATCH(body, title) AGAINST('+red -blue' IN BOOLEAN MODE);` |
| **Score Retrieval** | `SELECT *, MATCH(body) AGAINST('query') AS score FROM src;` |

**Sources:** [test/distributed/cases/fulltext/fulltext.sql:20-63](), [test/distributed/cases/fulltext/fulltext.result:63-65]()

---

# Page: Change Data Capture (CDC)

# Change Data Capture (CDC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cdc/reader_v2_change_collector.go](pkg/cdc/reader_v2_change_collector.go)
- [pkg/cdc/reader_v2_data_processor.go](pkg/cdc/reader_v2_data_processor.go)
- [pkg/cdc/sinker.go](pkg/cdc/sinker.go)
- [pkg/cdc/sinker_test.go](pkg/cdc/sinker_test.go)
- [pkg/cdc/sinker_v2.go](pkg/cdc/sinker_v2.go)
- [pkg/cdc/sinker_v2_command.go](pkg/cdc/sinker_v2_command.go)
- [pkg/cdc/sinker_v2_command_test.go](pkg/cdc/sinker_v2_command_test.go)
- [pkg/cdc/sinker_v2_executor.go](pkg/cdc/sinker_v2_executor.go)
- [pkg/cdc/sinker_v2_executor_test.go](pkg/cdc/sinker_v2_executor_test.go)
- [pkg/cdc/sinker_v2_test.go](pkg/cdc/sinker_v2_test.go)
- [pkg/cdc/sql_builder.go](pkg/cdc/sql_builder.go)
- [pkg/cdc/sql_builder_clear_errors_test.go](pkg/cdc/sql_builder_clear_errors_test.go)
- [pkg/cdc/table_change_stream.go](pkg/cdc/table_change_stream.go)
- [pkg/cdc/table_change_stream_test.go](pkg/cdc/table_change_stream_test.go)
- [pkg/cdc/table_scanner.go](pkg/cdc/table_scanner.go)
- [pkg/cdc/table_scanner_test.go](pkg/cdc/table_scanner_test.go)
- [pkg/cdc/types.go](pkg/cdc/types.go)
- [pkg/cdc/types_test.go](pkg/cdc/types_test.go)
- [pkg/cdc/util.go](pkg/cdc/util.go)
- [pkg/cdc/util_test.go](pkg/cdc/util_test.go)
- [pkg/cdc/watermark_updater.go](pkg/cdc/watermark_updater.go)
- [pkg/cdc/watermark_updater_test.go](pkg/cdc/watermark_updater_test.go)
- [pkg/frontend/cdc_exector.go](pkg/frontend/cdc_exector.go)
- [pkg/frontend/cdc_start_cleanup_test.go](pkg/frontend/cdc_start_cleanup_test.go)
- [pkg/frontend/cdc_state_machine.go](pkg/frontend/cdc_state_machine.go)
- [pkg/frontend/cdc_state_machine_test.go](pkg/frontend/cdc_state_machine_test.go)
- [pkg/frontend/cdc_test.go](pkg/frontend/cdc_test.go)
- [pkg/frontend/data_branch.go](pkg/frontend/data_branch.go)
- [pkg/frontend/data_branch_hashdiff.go](pkg/frontend/data_branch_hashdiff.go)
- [pkg/frontend/data_branch_hashdiff_test.go](pkg/frontend/data_branch_hashdiff_test.go)
- [pkg/frontend/data_branch_helpers.go](pkg/frontend/data_branch_helpers.go)
- [pkg/frontend/data_branch_output.go](pkg/frontend/data_branch_output.go)
- [pkg/frontend/data_branch_output_test.go](pkg/frontend/data_branch_output_test.go)
- [pkg/frontend/data_branch_test.go](pkg/frontend/data_branch_test.go)
- [pkg/frontend/data_branch_types.go](pkg/frontend/data_branch_types.go)
- [pkg/frontend/databranchutils/branch_hashmap.go](pkg/frontend/databranchutils/branch_hashmap.go)
- [pkg/frontend/databranchutils/branch_hashmap_test.go](pkg/frontend/databranchutils/branch_hashmap_test.go)
- [pkg/iscp/consumer.go](pkg/iscp/consumer.go)
- [pkg/iscp/consumer_entry.go](pkg/iscp/consumer_entry.go)
- [pkg/iscp/data_retriever.go](pkg/iscp/data_retriever.go)
- [pkg/iscp/executor.go](pkg/iscp/executor.go)
- [pkg/iscp/executor_test.go](pkg/iscp/executor_test.go)
- [pkg/iscp/iteration.go](pkg/iscp/iteration.go)
- [pkg/iscp/mock_consumer.go](pkg/iscp/mock_consumer.go)
- [pkg/iscp/table_entry.go](pkg/iscp/table_entry.go)
- [pkg/iscp/types.go](pkg/iscp/types.go)
- [pkg/iscp/watermark_updater.go](pkg/iscp/watermark_updater.go)
- [pkg/iscp/worker.go](pkg/iscp/worker.go)
- [pkg/publication/executor.go](pkg/publication/executor.go)
- [pkg/publication/worker.go](pkg/publication/worker.go)
- [pkg/vm/engine/change_handle_policy_test.go](pkg/vm/engine/change_handle_policy_test.go)
- [pkg/vm/engine/disttae/change_handle.go](pkg/vm/engine/disttae/change_handle.go)
- [pkg/vm/engine/disttae/change_handle_test.go](pkg/vm/engine/disttae/change_handle_test.go)
- [pkg/vm/engine/disttae/logtailreplay/change_handle.go](pkg/vm/engine/disttae/logtailreplay/change_handle.go)
- [pkg/vm/engine/disttae/logtailreplay/change_handle_test.go](pkg/vm/engine/disttae/logtailreplay/change_handle_test.go)
- [pkg/vm/engine/test/change_handle_test.go](pkg/vm/engine/test/change_handle_test.go)
- [test/distributed/cases/git4data/branch/diff/diff_9.result](test/distributed/cases/git4data/branch/diff/diff_9.result)
- [test/distributed/cases/git4data/branch/diff/diff_9.sql](test/distributed/cases/git4data/branch/diff/diff_9.sql)
- [test/distributed/cases/git4data/branch/edge/branch_float_special_values.result](test/distributed/cases/git4data/branch/edge/branch_float_special_values.result)
- [test/distributed/cases/git4data/branch/edge/branch_float_special_values.sql](test/distributed/cases/git4data/branch/edge/branch_float_special_values.sql)
- [test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.result](test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.result)
- [test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.sql](test/distributed/cases/git4data/branch/edge/branch_lca_quoted_pk.sql)
- [test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.result](test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.result)
- [test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.sql](test/distributed/cases/git4data/branch/edge/branch_output_limit_zero.sql)

</details>



The Change Data Capture (CDC) system in MatrixOne enables real-time data replication from MatrixOne to MySQL-compatible targets. It leverages the distributed logtail and checkpointing mechanisms to capture row-level changes (inserts and deletes) and stream them to downstream sinks with transactional consistency.

## System Architecture

The CDC system is composed of several key components: the `CDCTaskExecutor` which manages the lifecycle of capture tasks, the `ChangeReader` which pulls data from the storage engine, and the `Sinker` which pushes formatted changes to the target.

### Data Flow Overview

```mermaid
graph TD
    subgraph "MatrixOne CN"
        Executor["CDCTaskExecutor"]
        Reader["ChangeReader (ReaderV2)"]
        Processor["DataProcessor"]
        Sinker["MysqlSinker2"]
    end

    subgraph "Storage Layer"
        Logtail["Logtail Replay (PartitionState)"]
        CKP["Checkpoint Files (S3)"]
    end

    subgraph "Downstream"
        MySQL["MySQL-Compatible Target"]
    end

    Logtail --> Reader
    CKP --> Reader
    Reader --> Processor
    Processor --> Sinker
    Sinker --> MySQL
    Sinker -- "Update Watermark" --> MO_Catalog["mo_catalog.mo_cdc_watermark"]
```

**Sources:**
- `pkg/cdc/types.go:147-190`()
- `pkg/cdc/sinker.go:26-58`()
- `pkg/frontend/cdc_exector.go:135-195`()

## Task Lifecycle and Management

CDC tasks are managed by the `CDCTaskExecutor`, which is instantiated by the `CDCTaskExecutorFactory` [pkg/frontend/cdc_exector.go:67-133](). Tasks are stored in the system catalog table `mo_catalog.mo_cdc_task` [pkg/frontend/cdc_test.go:106-134]().

### Task State Machine

The `ExecutorStateMachine` [pkg/frontend/cdc_exector.go:171-172]() governs the transitions between different task states:

| State | Description |
| :--- | :--- |
| `TransitionStart` | Initializes the executor and starts the `TableDetector`. |
| `Running` | Actively scanning for table changes and streaming data. |
| `Error` | Task encountered a non-retryable error; state is persisted to catalog. |
| `Cancel` | Task is being shut down via `ActiveRoutine`. |

**Sources:**
- `pkg/frontend/cdc_exector.go:119-131`()
- `pkg/cdc/types.go:62-68`()

## Change Capture Mechanism

The core of the capture logic resides in the `ChangeReader` and the storage engine's `ChangesHandle`.

### Reader Architecture

The system uses a pull-based model where the reader queries the storage engine for changes between two timestamps (watermarks).

1.  **Table Detection:** The `TableDetector` [pkg/cdc/table_scanner.go:125-144]() periodically scans the catalog for tables matching the CDC task's filters.
2.  **Change Collection:** For each table, the reader calls `Relation.CollectChanges` [pkg/vm/engine/disttae/change_handle.go:77-103]().
3.  **Handle Types:**
    *   `PartitionChangesHandle`: Captures in-memory logtail changes [pkg/vm/engine/disttae/change_handle.go:115-137]().
    *   `CheckpointChangesHandle`: Captures changes from persisted S3 checkpoint files [pkg/vm/engine/disttae/change_handle.go:92-93]().

### Logical to Physical Mapping
Because logtails are stored in physical sequence, the `disttae` engine ensures logical schema mapping via `ensureSeqnumsAndTypesExpectRowid` before constructing handles [pkg/vm/engine/disttae/change_handle.go:88-90]().

**Sources:**
- `pkg/cdc/table_scanner.go:146-174`()
- `pkg/vm/engine/disttae/change_handle.go:153-180`()
- `pkg/vm/engine/disttae/logtailreplay/change_handle.go:108-118`()

## Sinker Architecture

The `Sinker` interface [pkg/cdc/types.go:167-180]() abstracts the delivery of captured changes. The primary implementation is `MysqlSinker2`.

### Data Processing and Execution
The sinker transforms internal MatrixOne `batch.Batch` formats into SQL statements for the target.

*   **Batch Transformation:** `extractRowFromEveryVector` [pkg/cdc/util.go:80-103]() iterates through vectors to reconstruct rows.
*   **Type Mapping:** The system handles complex types including `T_json`, `T_array_float32`, and various temporal types [pkg/cdc/util.go:133-203]().
*   **Transactional Integrity:** The sinker uses `SendBegin`, `SendCommit`, and `SendRollback` [pkg/cdc/types.go:184-187]() to ensure that a set of changes for a specific watermark range is applied atomically to the target.

### Watermark Management
The `CDCWatermarkUpdater` [pkg/cdc/types.go:52-60]() maintains the progress of each task. After a successful sink operation, the watermark is updated in `mo_catalog.mo_cdc_watermark` [pkg/cdc/sql_builder.go](). This ensures that upon restart, the task resumes from the last successfully replicated timestamp.

**Sources:**
- `pkg/cdc/sinker.go:79-119`()
- `pkg/cdc/util.go:139-203`()
- `pkg/vm/engine/test/change_handle_test.go:97-118`()

## Intra-System Change Propagation (ISCP)

ISCP is a framework within the CDC system designed for internal change propagation, such as updating system indexes or foreign key constraints across distributed nodes.

### ISCP Components

*   **ISCP Log:** Changes are logged to `mo_catalog.mo_intra_system_change_propagation_log` [pkg/vm/engine/test/change_handle_test.go:179-180]().
*   **Job Specification:** Defined by `iscp.JobSpec` and `iscp.JobStatus` [pkg/vm/engine/test/change_handle_test.go:182-187]().
*   **Error Handling:** Permanent errors in propagation are flushed using `FlushPermanentErrorMessage` [pkg/vm/engine/test/change_handle_test.go:191-201]().

**Sources:**
- `pkg/vm/engine/test/change_handle_test.go:182-202`()

## Key Entities Mapping

The following diagram maps high-level CDC concepts to their implementation structures in the codebase.

```mermaid
classDiagram
    class CDCTaskExecutor {
        +spec CreateCdcDetails
        +watermarkUpdater WatermarkUpdater
        +runningReaders sync.Map
        +Start(ctx)
    }
    class ChangeReader {
        <<interface>>
        +Run(ctx, ActiveRoutine)
        +GetTableInfo() DbTableInfo
    }
    class Sinker {
        <<interface>>
        +Sink(ctx, DecoderOutput)
        +Error() error
    }
    class PartitionChangesHandle {
        +fromTs types.TS
        +toTs types.TS
        +Next(ctx, mp)
    }
    class BatchHandle {
        +batches batch.Batch
        +rowOffsetCursor int
        +NextTS() types.TS
    }

    CDCTaskExecutor --> ChangeReader : manages
    CDCTaskExecutor --> Sinker : manages
    ChangeReader ..> PartitionChangesHandle : uses
    PartitionChangesHandle ..> BatchHandle : contains
```

**Sources:**
- `pkg/frontend/cdc_exector.go:135-172`()
- `pkg/cdc/types.go:149-180`()
- `pkg/vm/engine/disttae/change_handle.go:115-137`()
- `pkg/vm/engine/disttae/logtailreplay/change_handle.go:108-118`()

---

# Page: Iceberg Table Integration

# Iceberg Table Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/frontend/export.go](pkg/frontend/export.go)
- [pkg/frontend/export_test.go](pkg/frontend/export_test.go)
- [pkg/frontend/output.go](pkg/frontend/output.go)
- [pkg/frontend/output_test.go](pkg/frontend/output_test.go)
- [pkg/sql/colexec/aggexec/bitmap2.go](pkg/sql/colexec/aggexec/bitmap2.go)
- [pkg/sql/colexec/aggexec/bitmap2_test.go](pkg/sql/colexec/aggexec/bitmap2_test.go)
- [pkg/sql/colexec/external/external.go](pkg/sql/colexec/external/external.go)
- [pkg/sql/colexec/external/external_test.go](pkg/sql/colexec/external/external_test.go)
- [pkg/sql/colexec/external/parquet.go](pkg/sql/colexec/external/parquet.go)
- [pkg/sql/colexec/external/parquet_coverage_test.go](pkg/sql/colexec/external/parquet_coverage_test.go)
- [pkg/sql/colexec/external/parquet_nested.go](pkg/sql/colexec/external/parquet_nested.go)
- [pkg/sql/colexec/external/parquet_string_to_datetime_test.go](pkg/sql/colexec/external/parquet_string_to_datetime_test.go)
- [pkg/sql/colexec/external/parquet_test.go](pkg/sql/colexec/external/parquet_test.go)
- [pkg/sql/colexec/external/parquet_widening_test.go](pkg/sql/colexec/external/parquet_widening_test.go)
- [pkg/sql/colexec/external/reader_parquet.go](pkg/sql/colexec/external/reader_parquet.go)
- [pkg/sql/colexec/external/reader_zonemap.go](pkg/sql/colexec/external/reader_zonemap.go)
- [pkg/sql/colexec/external/types.go](pkg/sql/colexec/external/types.go)
- [pkg/sql/parsers/tree/update.go](pkg/sql/parsers/tree/update.go)
- [pkg/sql/plan/build_constraint_util.go](pkg/sql/plan/build_constraint_util.go)
- [pkg/sql/plan/build_delete.go](pkg/sql/plan/build_delete.go)
- [pkg/sql/plan/build_dml_util.go](pkg/sql/plan/build_dml_util.go)
- [pkg/sql/plan/build_insert.go](pkg/sql/plan/build_insert.go)
- [pkg/sql/plan/build_load.go](pkg/sql/plan/build_load.go)
- [pkg/sql/plan/build_util.go](pkg/sql/plan/build_util.go)
- [pkg/sql/plan/function/func_date_extract_string_test.go](pkg/sql/plan/function/func_date_extract_string_test.go)
- [pkg/sql/plan/make.go](pkg/sql/plan/make.go)
- [test/distributed/cases/function/func_bitmap.result](test/distributed/cases/function/func_bitmap.result)
- [test/distributed/cases/function/func_bitmap.sql](test/distributed/cases/function/func_bitmap.sql)
- [test/distributed/cases/function/func_bitmap2.result](test/distributed/cases/function/func_bitmap2.result)
- [test/distributed/cases/function/func_bitmap2.sql](test/distributed/cases/function/func_bitmap2.sql)
- [test/distributed/cases/function/func_datetime_dayname.result](test/distributed/cases/function/func_datetime_dayname.result)
- [test/distributed/cases/load_data/load_data.result](test/distributed/cases/load_data/load_data.result)
- [test/distributed/cases/load_data/load_data.sql](test/distributed/cases/load_data/load_data.sql)
- [test/distributed/cases/load_data/load_data_parquet.result](test/distributed/cases/load_data/load_data_parquet.result)
- [test/distributed/cases/load_data/load_data_parquet.sql](test/distributed/cases/load_data/load_data_parquet.sql)
- [test/distributed/cases/load_data/string_to_datetime_conversion.result](test/distributed/cases/load_data/string_to_datetime_conversion.result)
- [test/distributed/cases/load_data/string_to_datetime_conversion.sql](test/distributed/cases/load_data/string_to_datetime_conversion.sql)
- [test/distributed/cases/load_data/string_to_vector_conversion.result](test/distributed/cases/load_data/string_to_vector_conversion.result)
- [test/distributed/cases/load_data/string_to_vector_conversion.sql](test/distributed/cases/load_data/string_to_vector_conversion.sql)
- [test/distributed/resources/load_data/date32_datetime.parq](test/distributed/resources/load_data/date32_datetime.parq)
- [test/distributed/resources/load_data/string_to_datetime_optional.parq](test/distributed/resources/load_data/string_to_datetime_optional.parq)
- [test/distributed/resources/load_data/string_to_timestamp.parq](test/distributed/resources/load_data/string_to_timestamp.parq)
- [test/distributed/resources/load_data/string_to_timestamp_scale.parq](test/distributed/resources/load_data/string_to_timestamp_scale.parq)
- [test/distributed/resources/load_data/string_to_vector_optional.parq](test/distributed/resources/load_data/string_to_vector_optional.parq)

</details>



MatrixOne integrates with the **Apache Iceberg** table format, allowing users to map Iceberg tables as external tables within MatrixOne. This integration supports high-performance scanning of Iceberg data (backed by Parquet), metadata handling, and DML operations including `INSERT` and `INSERT OVERWRITE`.

## Overview

The Iceberg integration is primarily handled through the `external` scan mechanism and specialized plan builders. MatrixOne treats Iceberg tables as a specific type of `SystemExternalRel` [pkg/sql/plan/build_insert.go:124-129](). The system supports reading Iceberg metadata to resolve data file locations and applying Iceberg-specific row-level deletes during scans.

### Key Capabilities
*   **Metadata Management**: Resolution of Iceberg snapshots and manifest files to identify relevant Parquet data files.
*   **Parallel Scanning**: Distributed scanning of Parquet data files across multiple CN nodes [pkg/sql/colexec/external/types.go:82-83]().
*   **DML Operations**: Support for `INSERT INTO` and `INSERT OVERWRITE` on Iceberg-mapped tables [pkg/sql/plan/build_insert.go:171-182]().
*   **Delete Application**: Runtime application of Iceberg equality and position deletes during table scans [pkg/sql/colexec/external/external.go:188-190]().

---

## Architecture and Data Flow

The integration bridges the SQL planning layer with the physical Parquet storage layer, utilizing Iceberg's metadata structure.

### Logical to Physical Mapping

The following diagram illustrates how Iceberg entities are represented within the MatrixOne execution framework.

**Diagram: Iceberg Entity Mapping**
```mermaid
graph TD
    subgraph "SQL Planning Space"
        TableDef["plan.TableDef (SystemExternalRel)"]
        IcebergMapping["Iceberg Mapping Flag"]
    end

    subgraph "Execution Space (CN)"
        ExternalOp["external.External (VM Operator)"]
        ParquetReader["external.ParquetReader"]
        DeleteApply["icebergdelete.ApplyState"]
    end

    subgraph "Storage Space (S3/FS)"
        Metadata["Iceberg Metadata (.json)"]
        Manifests["Manifest Files (.avro)"]
        DataFiles["Data Files (.parquet)"]
        DeleteFiles["Delete Files (.parquet/.avro)"]
    end

    TableDef -->|Resolved as| IcebergMapping
    IcebergMapping -->|Initializes| ExternalOp
    ExternalOp -->|Uses| ParquetReader
    Metadata -->|Points to| Manifests
    Manifests -->|Lists| DataFiles
    ParquetReader -->|Reads| DataFiles
    DeleteApply -->|Filters| ParquetReader
    DeleteFiles -->|Loaded into| DeleteApply
```
**Sources:** [pkg/sql/plan/build_insert.go:124-130](), [pkg/sql/colexec/external/external.go:179-180](), [pkg/sql/colexec/external/types.go:151-152]()

---

## Catalog and Planning

MatrixOne identifies an Iceberg table during the binding phase. If a table is defined as an external table with Iceberg properties, the planner triggers specialized logic.

### Iceberg Table Identification
The function `IsIcebergTableDef` is used to determine if a `TableDef` refers to an Iceberg integration [pkg/sql/plan/build_insert.go:125-126](). 

### Insert Planning
When executing `INSERT` statements:
1.  **Overwrite Check**: The planner detects if `INSERT OVERWRITE` is used, which is specifically supported for Iceberg [pkg/sql/plan/build_insert.go:140-143]().
2.  **Plan Generation**: For Iceberg tables, `appendIcebergInsertPlan` is called instead of the standard DML path [pkg/sql/plan/build_insert.go:180-182]().
3.  **Extra Options**: Iceberg-specific options (like snapshot IDs or partition overrides) are processed into the plan [pkg/sql/plan/build_insert.go:173-178]().

**Sources:** [pkg/sql/plan/build_insert.go:123-190]()

---

## Execution Framework

The `external` package contains the core logic for executing scans against Iceberg tables.

### The External Operator
The `External` struct [pkg/sql/colexec/external/types.go:15-40]() serves as the VM operator. It maintains an `ExternalParam` which carries Iceberg-specific metadata:
*   `IcebergDataTasks`: List of Parquet data files to scan [pkg/sql/colexec/external/types.go:82]().
*   `IcebergDeleteTasks`: List of delete files (position or equality) to apply [pkg/sql/colexec/external/types.go:83]().
*   `IcebergSnapshot`: Runtime snapshot information [pkg/sql/colexec/external/types.go:85]().

### Data Flow in `external.Call`

The following diagram shows the internal function calls within the `external` operator when processing Iceberg data.

**Diagram: Iceberg Scan Execution Flow**
```mermaid
sequenceDiagram
    participant CN as CN Node
    participant Ext as external.External
    participant PR as external.ParquetReader
    participant DA as icebergdelete.ApplyState
    participant S3 as Object Storage

    CN->>Ext: Prepare(proc)
    Ext->>Ext: resolveExternalErrorMode()
    Ext->>PR: NewParquetReader(param)
    Ext->>Ext: prepareIcebergDeleteApply(proc)
    
    loop For each Batch
        CN->>Ext: Call(proc)
        Ext->>PR: ReadBatch(ctx, bat)
        PR->>S3: Read Parquet Extents
        PR-->>Ext: Row Batch
        Ext->>DA: ApplyDeletes(bat)
        DA-->>Ext: Filtered Batch
        Ext-->>CN: Result Batch
    end
```
**Sources:** [pkg/sql/colexec/external/external.go:71-190](), [pkg/sql/colexec/external/types.go:177-183]()

### Handling Row-Level Deletes
Iceberg supports row-level deletes via position delete files and equality delete files. 
*   **DML Metadata Columns**: The system uses internal columns `__mo_iceberg_data_file_path` and `__mo_iceberg_row_ordinal` to track row positions for deletion [pkg/sql/colexec/external/types.go:47-53]().
*   **ApplyState**: The `icebergDeleteStates` map in `ExParam` stores the loaded delete information, which is applied to incoming batches from the `ParquetReader` [pkg/sql/colexec/external/types.go:151]().

---

## SQL Surface for Iceberg

MatrixOne provides specific SQL syntax for interacting with Iceberg tables through the external table interface.

| Operation | SQL Syntax Example |
| :--- | :--- |
| **Create Mapping** | `CREATE EXTERNAL TABLE ice_t (...) URL 's3://path' FIELDS TERMINATED BY ',' FORMAT 'parquet' TYPE 'iceberg';` |
| **Insert Data** | `INSERT INTO ice_t SELECT * FROM local_t;` |
| **Overwrite** | `INSERT OVERWRITE ice_t SELECT * FROM local_t;` [pkg/sql/plan/build_insert.go:140]() |

### Constraints and Limitations
*   `ON DUPLICATE KEY UPDATE` is not supported on Iceberg table mappings [pkg/sql/plan/build_insert.go:135-137]().
*   `INSERT OVERWRITE PARTITION` syntax currently has limitations in expressing complex Iceberg partition tuples [pkg/sql/plan/build_insert.go:146-148]().

**Sources:** [pkg/sql/plan/build_insert.go:134-152]()

---

## Technical Implementation Details

### Parquet Reader Integration
The `ParquetReader` [pkg/sql/colexec/external/external.go:179-180]() is the primary engine for Iceberg data retrieval. It handles:
*   **Schema Widening**: Adapting Parquet file schemas to the MatrixOne `TableDef`.
*   **Type Conversion**: Converting Parquet/Iceberg types (e.g., Timestamps, Decimals) to MatrixOne internal `types.T` [pkg/sql/colexec/external/external.go:210-212]().
*   **Parallel Load**: When `ParallelLoad` is enabled, the `ExParam` coordinates multiple readers across CN nodes [pkg/sql/colexec/external/types.go:64]().

### Error Handling (Error Mode)
MatrixOne implements an "Error Mode" for external scans. If columns like `__mo_error_message` are requested in the query, the `ExternalErrorMode.Tolerate` flag is set to `true` [pkg/sql/colexec/external/types.go:114-119](). This allows the scan to continue even if individual records fail Iceberg/Parquet validation, capturing the error details into the virtual columns instead of aborting the transaction.

**Sources:** [pkg/sql/colexec/external/types.go:111-134](), [pkg/sql/colexec/external/external.go:167-168]()

---

# Page: AI/ML Integration

# AI/ML Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/container/bytejson/README.md](pkg/container/bytejson/README.md)
- [pkg/container/bytejson/bytejosn_modifier_test.go](pkg/container/bytejson/bytejosn_modifier_test.go)
- [pkg/container/bytejson/bytejson.go](pkg/container/bytejson/bytejson.go)
- [pkg/container/bytejson/bytejson_modifier.go](pkg/container/bytejson/bytejson_modifier.go)
- [pkg/container/bytejson/bytejson_test.go](pkg/container/bytejson/bytejson_test.go)
- [pkg/container/bytejson/path.go](pkg/container/bytejson/path.go)
- [pkg/container/bytejson/path_test.go](pkg/container/bytejson/path_test.go)
- [pkg/container/bytejson/types.go](pkg/container/bytejson/types.go)
- [pkg/container/bytejson/utils.go](pkg/container/bytejson/utils.go)
- [pkg/container/types/json_test.go](pkg/container/types/json_test.go)
- [pkg/sql/colexec/apply/apply.go](pkg/sql/colexec/apply/apply.go)
- [pkg/sql/colexec/apply/apply_test.go](pkg/sql/colexec/apply/apply_test.go)
- [pkg/sql/colexec/apply/types.go](pkg/sql/colexec/apply/types.go)
- [pkg/sql/colexec/table_function/generate_series.go](pkg/sql/colexec/table_function/generate_series.go)
- [pkg/sql/colexec/table_function/generate_series_test.go](pkg/sql/colexec/table_function/generate_series_test.go)
- [pkg/sql/colexec/table_function/table_function.go](pkg/sql/colexec/table_function/table_function.go)
- [pkg/sql/colexec/table_function/types.go](pkg/sql/colexec/table_function/types.go)
- [pkg/sql/colexec/table_function/unnest.go](pkg/sql/colexec/table_function/unnest.go)
- [pkg/sql/colexec/table_function/unnest_test.go](pkg/sql/colexec/table_function/unnest_test.go)
- [pkg/sql/compile/generate_series_partition_test.go](pkg/sql/compile/generate_series_partition_test.go)
- [pkg/sql/plan/current_account.go](pkg/sql/plan/current_account.go)
- [pkg/sql/plan/fulltext.go](pkg/sql/plan/fulltext.go)
- [pkg/sql/plan/function/func_builtin.go](pkg/sql/plan/function/func_builtin.go)
- [pkg/sql/plan/function/func_builtin_json.go](pkg/sql/plan/function/func_builtin_json.go)
- [pkg/sql/plan/function/func_builtin_test.go](pkg/sql/plan/function/func_builtin_test.go)
- [pkg/sql/plan/function/func_json_valid_test.go](pkg/sql/plan/function/func_json_valid_test.go)
- [pkg/sql/plan/function/func_unary.go](pkg/sql/plan/function/func_unary.go)
- [pkg/sql/plan/function/func_unary_test.go](pkg/sql/plan/function/func_unary_test.go)
- [pkg/sql/plan/function/function_id.go](pkg/sql/plan/function/function_id.go)
- [pkg/sql/plan/function/function_id_test.go](pkg/sql/plan/function/function_id_test.go)
- [pkg/sql/plan/function/list_builtIn.go](pkg/sql/plan/function/list_builtIn.go)
- [pkg/sql/plan/generate_series.go](pkg/sql/plan/generate_series.go)
- [pkg/sql/plan/plugin.go](pkg/sql/plan/plugin.go)
- [pkg/sql/plan/processlist.go](pkg/sql/plan/processlist.go)
- [pkg/sql/plan/rule/predicate_pushdown.go](pkg/sql/plan/rule/predicate_pushdown.go)
- [pkg/sql/plan/stage.go](pkg/sql/plan/stage.go)
- [pkg/sql/plan/system_view.go](pkg/sql/plan/system_view.go)
- [pkg/sql/plan/unnest.go](pkg/sql/plan/unnest.go)
- [pkg/tests/issues/issue_26873_test.go](pkg/tests/issues/issue_26873_test.go)
- [pkg/tests/issues/issue_27187_test.go](pkg/tests/issues/issue_27187_test.go)
- [pkg/tests/issues/issue_27392_test.go](pkg/tests/issues/issue_27392_test.go)
- [test/distributed/cases/function/func_json_array_append.result](test/distributed/cases/function/func_json_array_append.result)
- [test/distributed/cases/function/func_json_extract.result](test/distributed/cases/function/func_json_extract.result)
- [test/distributed/cases/function/func_json_extract.test](test/distributed/cases/function/func_json_extract.test)
- [test/distributed/cases/function/func_json_value.result](test/distributed/cases/function/func_json_value.result)
- [test/distributed/cases/function/func_json_value.test](test/distributed/cases/function/func_json_value.test)
- [test/distributed/cases/function/table_func_generate_series.result](test/distributed/cases/function/table_func_generate_series.result)
- [test/distributed/cases/function/table_func_generate_series.test](test/distributed/cases/function/table_func_generate_series.test)
- [test/distributed/cases/join/apply.result](test/distributed/cases/join/apply.result)
- [test/distributed/cases/join/apply.sql](test/distributed/cases/join/apply.sql)

</details>



MatrixOne provides integrated AI and Machine Learning capabilities directly within the SQL engine. This includes support for ONNX model inference, natural language processing (NLP) through advanced tokenization, and a specialized `datalink` abstraction for handling unstructured document processing.

## 1. ONNX Model Inference

MatrixOne supports executing machine learning models in the **Open Neural Network Exchange (ONNX)** format using the `onnx_run` function. This allows users to perform inference on data stored within the database without exporting it to external AI services.

### Implementation and Data Flow
The inference engine is integrated as a built-in function within the SQL execution pipeline. When `onnx_run` is called, the system loads the specified model and maps SQL vector types (arrays) to ONNX tensor inputs.

*   **Function Registration**: The `onnx_run` function is defined in the built-in function registry [pkg/sql/plan/function/function_id.go:344-344]().
*   **Execution**: The function takes the model path (often stored in S3 or local storage) and the input features as arguments.

### NLP Tokenization
For text-based AI tasks, MatrixOne provides tokenizers that convert raw text into searchable or embeddable tokens. This is primarily used in conjunction with Full-Text Search and Vector embeddings.

| Tokenizer | Description | Code Reference |
| :--- | :--- | :--- |
| **Jieba** | Chinese language segmentation using the Jieba algorithm. | [pkg/sql/colexec/table_function/table_function.go:34-34]() |
| **Simple** | Standard whitespace and punctuation-based tokenization. | [pkg/sql/colexec/table_function/table_function.go:180-180]() |

Sources: [pkg/sql/plan/function/function_id.go:344-344](), [pkg/sql/colexec/table_function/table_function.go:33-35](), [pkg/sql/colexec/table_function/table_function.go:179-180]().

## 2. Document Processing via Datalink

The `datalink` module provides a unified abstraction for referencing and processing unstructured data (e.g., PDF, DOCX, images) that resides outside the primary columnar storage, typically in the `FileService` [pkg/sql/plan/function/func_unary.go:56-57]().

### Datalink Abstraction Flow
The following diagram illustrates how the `datalink` connects the SQL space to unstructured document processing:

**Diagram: Datalink Document Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Unstructured)"
        PDF["PDF Documents"]
        DOCX["DOCX Files"]
        TXT["Raw Text"]
    end

    subgraph "Code Entity Space (MatrixOne)"
        DL_FUNC["datalink.ReadContent"]
        FS["fileservice.FileService"]
        VEC["vector.Vector (T_varchar/T_text)"]
        TB_FUNC["table_function.fulltext_index_tokenize"]
    end

    PDF --> FS
    DOCX --> FS
    FS --> DL_FUNC
    DL_FUNC --> VEC
    VEC --> TB_FUNC
    TB_FUNC --> AI_INPUT["AI/ML Model Input"]
```

### Key Components
*   **FileService Integration**: The `datalink` utilizes the `fileservice` package to pull bytes from S3 or local disk [pkg/sql/plan/function/func_unary.go:57-57]().
*   **Document Parsing**: Functions like `load_file_chunks` allow the engine to break large documents into manageable segments for embedding generation [pkg/sql/colexec/table_function/table_function.go:207-208]().

Sources: [pkg/sql/plan/function/func_unary.go:56-57](), [pkg/sql/colexec/table_function/table_function.go:207-208]().

## 3. JSON and Vector Integration

AI workflows frequently rely on JSON for metadata and Vectors (Arrays) for embeddings. MatrixOne's `bytejson` implementation is optimized for these high-performance AI lookups.

### JSON Processing for AI Metadata
The `bytejson` package handles binary-encoded JSON, allowing for fast extraction of features using `json_extract` [pkg/sql/plan/function/func_builtin_json.go:88-94]().

**Diagram: JSON to Vector Feature Mapping**
```mermaid
graph LR
    subgraph "SQL Logic"
        JSON_COL["JSON Column"]
        EXTRACT["func_builtin_json.jsonExtract"]
        CAST["types.T_array_float32"]
    end

    subgraph "Execution Entities"
        BJ["bytejson.ByteJson"]
        PATH["bytejson.Path"]
        MO_ARR["moarray.AbsArray"]
    end

    JSON_COL --> BJ
    EXTRACT --> PATH
    BJ -- "Path Search" --> PATH
    PATH --> CAST
    CAST --> MO_ARR
```

### Supported Array Types
MatrixOne supports several specialized array types for AI embeddings:
*   `T_array_float32` and `T_array_float64`: Standard embedding formats [pkg/sql/plan/function/list_builtIn.go:43-44]().
*   `T_array_int8` and `T_array_uint8`: Quantized embeddings for reduced storage and faster inference [pkg/sql/plan/function/list_builtIn.go:44-44]().

Sources: [pkg/sql/plan/function/func_builtin_json.go:88-94](), [pkg/sql/plan/function/list_builtIn.go:43-44](), [pkg/container/bytejson/bytejson.go:192-210]().

## 4. Table Functions for AI Pipelines

AI data preparation often requires expanding or generating data. MatrixOne uses `TableFunction` operators to handle these "one-to-many" transformations.

| Function | Role in AI/ML | Implementation |
| :--- | :--- | :--- |
| `unnest` | Flattens JSON arrays into rows for batch inference. | [pkg/sql/colexec/table_function/unnest.go]() |
| `generate_series` | Creates synthetic data for model testing/backfilling. | [pkg/sql/colexec/table_function/generate_series.go]() |
| `fulltext_index_tokenize` | Pre-processes text into tokens for NLP models. | [pkg/sql/colexec/table_function/table_function.go:179-180]() |

The `TableFunction` operator in the VM layer manages the lifecycle of these operations via `Prepare` and `Call` methods [pkg/sql/colexec/table_function/table_function.go:41-41](), [pkg/sql/colexec/table_function/table_function.go:125-125]().

Sources: [pkg/sql/colexec/table_function/table_function.go:41-41](), [pkg/sql/colexec/table_function/table_function.go:125-125](), [pkg/sql/colexec/table_function/table_function.go:179-180]().

---

# Page: Publication and Subscription

# Publication and Subscription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/frontend/clone.go](pkg/frontend/clone.go)
- [pkg/frontend/clone_database_source.go](pkg/frontend/clone_database_source.go)
- [pkg/frontend/clone_database_source_test.go](pkg/frontend/clone_database_source_test.go)
- [pkg/frontend/clone_test.go](pkg/frontend/clone_test.go)
- [pkg/frontend/data_branch_privilege.go](pkg/frontend/data_branch_privilege.go)
- [pkg/frontend/data_branch_privilege_test.go](pkg/frontend/data_branch_privilege_test.go)
- [pkg/frontend/pitr.go](pkg/frontend/pitr.go)
- [pkg/frontend/pitr_test.go](pkg/frontend/pitr_test.go)
- [pkg/frontend/snapshot.go](pkg/frontend/snapshot.go)
- [pkg/frontend/snapshot_restore_with_ts.go](pkg/frontend/snapshot_restore_with_ts.go)
- [pkg/frontend/snapshot_test.go](pkg/frontend/snapshot_test.go)
- [pkg/sql/parsers/tree/clone.go](pkg/sql/parsers/tree/clone.go)
- [pkg/sql/parsers/tree/clone_test.go](pkg/sql/parsers/tree/clone_test.go)
- [pkg/sql/plan/agg_pushdown_pullup.go](pkg/sql/plan/agg_pushdown_pullup.go)
- [pkg/sql/plan/base_binder.go](pkg/sql/plan/base_binder.go)
- [pkg/sql/plan/bind_context.go](pkg/sql/plan/bind_context.go)
- [pkg/sql/plan/build.go](pkg/sql/plan/build.go)
- [pkg/sql/plan/build_table_clone.go](pkg/sql/plan/build_table_clone.go)
- [pkg/sql/plan/build_test.go](pkg/sql/plan/build_test.go)
- [pkg/sql/plan/join_order.go](pkg/sql/plan/join_order.go)
- [pkg/sql/plan/mock.go](pkg/sql/plan/mock.go)
- [pkg/sql/plan/opt_misc.go](pkg/sql/plan/opt_misc.go)
- [pkg/sql/plan/query_builder.go](pkg/sql/plan/query_builder.go)
- [pkg/sql/plan/query_builder_test.go](pkg/sql/plan/query_builder_test.go)
- [pkg/sql/plan/shuffle.go](pkg/sql/plan/shuffle.go)
- [pkg/sql/plan/shuffle_algo.go](pkg/sql/plan/shuffle_algo.go)
- [pkg/sql/plan/shuffle_test.go](pkg/sql/plan/shuffle_test.go)
- [pkg/sql/plan/stats.go](pkg/sql/plan/stats.go)
- [pkg/sql/plan/types.go](pkg/sql/plan/types.go)
- [pkg/sql/plan/utils.go](pkg/sql/plan/utils.go)
- [pkg/tests/issues/issue_27055_test.go](pkg/tests/issues/issue_27055_test.go)
- [test/distributed/cases/optimizer/pushdown.result](test/distributed/cases/optimizer/pushdown.result)
- [test/distributed/cases/optimizer/pushdown.test](test/distributed/cases/optimizer/pushdown.test)

</details>



The Publication and Subscription (Pub/Sub) system in MatrixOne enables cross-account data sharing. It allows a provider account to publish specific databases or tables, which can then be subscribed to by one or more consumer accounts. Subscribed data appears as a local database to the consumer but physically resides in the provider's storage, managed via the distributed engine and transaction layer.

## Overview and Data Flow

The Pub/Sub system is integrated into the SQL planning and execution pipeline. When a consumer account queries a subscribed table, the `QueryBuilder` and `CompilerContext` resolve the subscription metadata to identify the source account and physical table.

### Subscription Resolution Flow

The following diagram illustrates how a query on a subscribed table is resolved from the SQL parser down to the plan representation.

**Diagram: Subscription Resolution during Query Planning**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SQL["SELECT * FROM sub_db.tbl"]
    end

    subgraph "Code Entity Space"
        Parser["tree.Select (pkg/sql/parsers/tree)"]
        Builder["plan.QueryBuilder (pkg/sql/plan/query_builder.go)"]
        CompCtx["plan.CompilerContext (pkg/sql/plan/types.go)"]
        ObjRef["plan.ObjectRef (pkg/pb/plan/plan.proto)"]
        SubMeta["plan.SubscriptionMeta (pkg/pb/plan/plan.proto)"]
    end

    SQL --> Parser
    Parser --> Builder
    Builder -- "Resolve(db, tbl)" --> CompCtx
    CompCtx -- "Find Subscription" --> SubMeta
    SubMeta -- "Populate PubInfo" --> ObjRef
    ObjRef -- "Used in" --> Node["plan.Node (Node_TABLE_SCAN)"]
```
**Sources:**
- `pkg/sql/plan/query_builder.go` [137-170]()
- `pkg/sql/plan/types.go` [51-76]()
- `pkg/pb/plan/plan.proto` (referenced via `plan` package types)

## Publication Management

Publications are defined in the provider account. The metadata for publications is stored in the system catalog, specifically in `mo_catalog.mo_pubs`.

### Key Publication Attributes
- **Database/Tables**: The specific scope of data being shared.
- **Account List**: A list of consumer accounts authorized to subscribe. If empty, the publication is public to all accounts in the cluster.
- **Publication Name**: A unique identifier for the shared resource.

**Sources:**
- `pkg/frontend/snapshot.go` [126-127]() (refers to `catalog.MO_PUBS`)

## Subscription Lifecycle

A subscription is created in a consumer account referencing a provider's publication. The metadata is tracked in `mo_catalog.mo_subs`.

### Subscription Resolution
During the binding phase of a query, the `CompilerContext` is responsible for detecting if a database name refers to a subscription.

1.  **Detection**: The `QueryBuilder` calls `CompCtx.Resolve` [pkg/sql/plan/mock.go:106-114]().
2.  **Metadata Retrieval**: If the database is a subscription, the `CompilerContext` retrieves the `SubscriptionMeta` [pkg/sql/plan/types.go:76]().
3.  **Object Mapping**: The local `ObjectRef` is augmented with `PubInfo`, which contains the source account ID and the original database name [pkg/sql/plan/mock.go:110-112]().

**Diagram: Subscribed Table Resolution Logic**
```mermaid
sequenceDiagram
    participant B as QueryBuilder
    participant C as CompilerContext
    participant S as SubscriptionState

    B->>C: Resolve(dbName, tblName, snapshot)
    C->>S: Check if dbName is a Subscription
    alt is Subscription
        S-->>C: Return SubscriptionMeta
        C->>C: Map local dbName to Provider Account + Provider DB
        C-->>B: Return ObjectRef (with PubInfo) + TableDef
    else is Local
        C-->>B: Return local ObjectRef + TableDef
    end
```
**Sources:**
- `pkg/sql/plan/mock.go` [106-114]()
- `pkg/sql/plan/types.go` [76-83]()

## Integration with Snapshots and PITR

Subscriptions are compatible with MatrixOne's snapshot isolation and Point-In-Time Recovery (PITR) features. When a consumer account queries a subscription at a specific timestamp (e.g., via `SELECT ... {MO_TS = timestamp}`), the request is propagated to the provider's data at that specific version.

### Validation
The system ensures that snapshots used in queries are valid for the scope of the subscription. The `ValidateSnapshotScope` function [pkg/sql/plan/types.go:151-187]() checks if a named snapshot belongs to the database or table being accessed, including subscribed entities.

**Sources:**
- `pkg/sql/plan/types.go` [151-187]()
- `pkg/frontend/snapshot.go` [84-85]()

## Impact on Query Planning

Subscribed tables are treated as remote scans. The `QueryBuilder` identifies these nodes and ensures that:
1.  **Pruning**: Column pruning is applied to the `TableDef` based on the subscription's allowed columns [pkg/sql/plan/query_builder.go:182-200]().
2.  **Distribution**: The execution plan accounts for the fact that data must be fetched from the TN/S3 storage associated with the provider account.
3.  **Stats**: Statistics for subscribed tables are fetched via the provider's metadata to ensure the cost-based optimizer (CBO) can accurately calculate join orders and shuffle strategies [pkg/sql/plan/stats.go:110-130]().

**Sources:**
- `pkg/sql/plan/query_builder.go` [158-160]()
- `pkg/sql/plan/stats.go` [110-130]()

---

# Page: Observability and Operations

# Observability and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/morpc/metrics.go](pkg/common/morpc/metrics.go)
- [pkg/config/configuration.go](pkg/config/configuration.go)
- [pkg/fileservice/object_storage_metrics.go](pkg/fileservice/object_storage_metrics.go)
- [pkg/frontend/mysql_buffer.go](pkg/frontend/mysql_buffer.go)
- [pkg/frontend/mysql_buffer_test.go](pkg/frontend/mysql_buffer_test.go)
- [pkg/frontend/server.go](pkg/frontend/server.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard.go](pkg/util/metric/v2/dashboard/grafana_dashboard.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_frontend.go](pkg/util/metric/v2/dashboard/grafana_dashboard_frontend.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go](pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_logtail.go](pkg/util/metric/v2/dashboard/grafana_dashboard_logtail.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_rpc.go](pkg/util/metric/v2/dashboard/grafana_dashboard_rpc.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_task.go](pkg/util/metric/v2/dashboard/grafana_dashboard_task.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_test.go](pkg/util/metric/v2/dashboard/grafana_dashboard_test.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go](pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go)
- [pkg/util/metric/v2/fileservice.go](pkg/util/metric/v2/fileservice.go)
- [pkg/util/metric/v2/frontend.go](pkg/util/metric/v2/frontend.go)
- [pkg/util/metric/v2/logtail.go](pkg/util/metric/v2/logtail.go)
- [pkg/util/metric/v2/metrics.go](pkg/util/metric/v2/metrics.go)
- [pkg/util/metric/v2/morpc.go](pkg/util/metric/v2/morpc.go)
- [pkg/util/metric/v2/task.go](pkg/util/metric/v2/task.go)
- [pkg/util/metric/v2/txn.go](pkg/util/metric/v2/txn.go)
- [pkg/util/trace/impl/motrace/Aggr_test.go](pkg/util/trace/impl/motrace/Aggr_test.go)
- [pkg/util/trace/impl/motrace/buffer_pipe_test.go](pkg/util/trace/impl/motrace/buffer_pipe_test.go)
- [pkg/util/trace/impl/motrace/config.go](pkg/util/trace/impl/motrace/config.go)
- [pkg/util/trace/impl/motrace/ptrace.go](pkg/util/trace/impl/motrace/ptrace.go)
- [pkg/util/trace/impl/motrace/report_log.go](pkg/util/trace/impl/motrace/report_log.go)
- [pkg/util/trace/impl/motrace/report_statement.go](pkg/util/trace/impl/motrace/report_statement.go)
- [pkg/util/trace/impl/motrace/report_statement_test.go](pkg/util/trace/impl/motrace/report_statement_test.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array.go](pkg/util/trace/impl/motrace/statistic/stats_array.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array_test.go](pkg/util/trace/impl/motrace/statistic/stats_array_test.go)
- [pkg/util/trace/impl/motrace/trace.go](pkg/util/trace/impl/motrace/trace.go)
- [test/distributed/cases/log/query_stats.result](test/distributed/cases/log/query_stats.result)
- [test/distributed/cases/log/query_stats.sql](test/distributed/cases/log/query_stats.sql)

</details>



The MatrixOne observability framework provides deep visibility into the distributed system's performance, resource utilization, and operational health. It integrates metrics collection via Prometheus, structured tracing for SQL statements and internal events, and automated dashboard generation for Grafana.

## Observability Architecture

The observability system is built around three primary pillars: Metrics, Tracing, and Logging. These are unified through a central registry and exported to both external monitoring tools and internal system tables for SQL-based analysis.

### System Components to Code Entities
The following diagram maps high-level observability concepts to their specific implementations in the MatrixOne codebase.

"Observability Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Prometheus Metrics"]
        T["Statement Tracing"]
        D["Grafana Dashboards"]
        C["Configuration"]
    end

    subgraph "Code Entity Space"
        M --> M_V2["pkg/util/metric/v2"]
        M_V2 --> Reg["registry = prometheus.NewRegistry()"]
        
        T --> MOT["pkg/util/trace/impl/motrace"]
        MOT --> SI["StatementInfo struct"]
        MOT --> SA["StatsArray [17]float64"]
        
        D --> GDC["pkg/util/metric/v2/dashboard"]
        GDC --> DC["DashboardCreator struct"]
        
        C --> PUnit["pkg/config.ParameterUnit"]
        C --> OParams["config.ObservabilityParameters"]
    end
    
    Reg --> M_Files["fileservice.go"]
    Reg --> M_Txn["txn.go"]
    SI --> Report["report_statement.go"]
```
Sources: [pkg/util/metric/v2/metrics.go:25-74](), [pkg/util/trace/impl/motrace/report_statement.go:178-215](), [pkg/util/metric/v2/dashboard/grafana_dashboard.go:50-60](), [pkg/config/configuration.go:106-125]()

## Metrics and Tracing

MatrixOne uses a custom metric versioning system (`v2`) that leverages the Prometheus client library. Metrics are categorized by subsystem, including `txn`, `fs` (File Service), `logtail`, and `morpc`.

### Key Metrics Subsystems
| Subsystem | Primary Responsibilities | Core Metrics |
| :--- | :--- | :--- |
| **Transaction** | Tracks lifecycle, commits, and locks | `txn_commit_duration_seconds`, `txn_lock_total` |
| **File Service** | Monitors S3 and local IO performance | `fs_s3_io_bytes`, `fs_cache_bytes` |
| **Statement Trace** | Captures SQL execution statistics | `RowsRead`, `BytesScan`, `CU` (Compute Units) |

The tracing system, specifically `motrace`, captures detailed execution data for every SQL statement. This data is aggregated using a `StatsArray` [pkg/util/trace/impl/motrace/statistic/stats_array.go:30-73]() which tracks 17 different resource dimensions including CPU, Memory, and IO.

For details, see [Metrics and Tracing](#8.1).

Sources: [pkg/util/metric/v2/metrics.go:37-74](), [pkg/util/metric/v2/txn.go:21-60](), [pkg/util/metric/v2/fileservice.go:21-50](), [pkg/util/trace/impl/motrace/statistic/stats_array.go:54-73]()

## Operational Tooling and Dashboards

MatrixOne includes a `DashboardCreator` that programmatically generates Grafana dashboards. This ensures that monitoring visualizations stay in sync with the underlying metrics defined in the code.

"Dashboard Generation Flow"
```mermaid
flowchart LR
    subgraph "Metrics Definition"
        V2["pkg/util/metric/v2/metrics.go"]
    end
    
    subgraph "Dashboard Logic"
        DC["DashboardCreator.Create()"]
        TXN["initTxnDashboard()"]
        FS["initFileServiceDashboard()"]
    end
    
    subgraph "External Output"
        G["Grafana API"]
    end
    
    V2 -- defines --> DC
    DC --> TXN & FS
    TXN -- "UpsertDashboard" --> G
    FS -- "UpsertDashboard" --> G
```
Sources: [pkg/util/metric/v2/dashboard/grafana_dashboard.go:142-200](), [pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go:27-69](), [pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go:28-53]()

## Build, Test, and CI Infrastructure

Operations are supported by a robust build and testing pipeline. The system configuration is managed via a `ParameterUnit` [pkg/config/configuration.go:81]() which defines default timeouts, buffer sizes, and observability intervals (e.g., `defaultTraceExportInterval` [pkg/config/configuration.go:107]()).

The infrastructure includes:
- **Build System**: Makefile-driven compilation and Docker image creation.
- **CI/CD**: GitHub Actions for unit tests (UT) and Behavior Verification Tests (BVT).
- **Testing**: Embedded cluster testing frameworks for simulating distributed environments.

For details, see [Build, Test, and CI Infrastructure](#8.2).

Sources: [pkg/config/configuration.go:51-125](), [pkg/frontend/server.go:72-84]()

---

# Page: Metrics and Tracing

# Metrics and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/morpc/metrics.go](pkg/common/morpc/metrics.go)
- [pkg/config/configuration.go](pkg/config/configuration.go)
- [pkg/fileservice/object_storage_metrics.go](pkg/fileservice/object_storage_metrics.go)
- [pkg/frontend/mysql_buffer.go](pkg/frontend/mysql_buffer.go)
- [pkg/frontend/mysql_buffer_test.go](pkg/frontend/mysql_buffer_test.go)
- [pkg/frontend/server.go](pkg/frontend/server.go)
- [pkg/util/export/batch_processor.go](pkg/util/export/batch_processor.go)
- [pkg/util/export/batch_processor_test.go](pkg/util/export/batch_processor_test.go)
- [pkg/util/export/etl/content.go](pkg/util/export/etl/content.go)
- [pkg/util/export/etl/content_test.go](pkg/util/export/etl/content_test.go)
- [pkg/util/export/etl/csv.go](pkg/util/export/etl/csv.go)
- [pkg/util/export/etl/csv_test.go](pkg/util/export/etl/csv_test.go)
- [pkg/util/export/etl/db/db_holder.go](pkg/util/export/etl/db/db_holder.go)
- [pkg/util/export/etl/db/db_holder_test.go](pkg/util/export/etl/db/db_holder_test.go)
- [pkg/util/export/etl/sql.go](pkg/util/export/etl/sql.go)
- [pkg/util/export/etl/tae.go](pkg/util/export/etl/tae.go)
- [pkg/util/export/etl/tae_test.go](pkg/util/export/etl/tae_test.go)
- [pkg/util/export/merge.go](pkg/util/export/merge.go)
- [pkg/util/export/merge_test.go](pkg/util/export/merge_test.go)
- [pkg/util/export/table/table.go](pkg/util/export/table/table.go)
- [pkg/util/export/table/table_test.go](pkg/util/export/table/table_test.go)
- [pkg/util/export/table/type.go](pkg/util/export/table/type.go)
- [pkg/util/export/table/type_test.go](pkg/util/export/table/type_test.go)
- [pkg/util/export/writer_factory.go](pkg/util/export/writer_factory.go)
- [pkg/util/metric/mometric/metric_collector.go](pkg/util/metric/mometric/metric_collector.go)
- [pkg/util/metric/mometric/metric_collector_test.go](pkg/util/metric/mometric/metric_collector_test.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard.go](pkg/util/metric/v2/dashboard/grafana_dashboard.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_frontend.go](pkg/util/metric/v2/dashboard/grafana_dashboard_frontend.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go](pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_logtail.go](pkg/util/metric/v2/dashboard/grafana_dashboard_logtail.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_rpc.go](pkg/util/metric/v2/dashboard/grafana_dashboard_rpc.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_task.go](pkg/util/metric/v2/dashboard/grafana_dashboard_task.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_test.go](pkg/util/metric/v2/dashboard/grafana_dashboard_test.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_trace.go](pkg/util/metric/v2/dashboard/grafana_dashboard_trace.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go](pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go)
- [pkg/util/metric/v2/fileservice.go](pkg/util/metric/v2/fileservice.go)
- [pkg/util/metric/v2/frontend.go](pkg/util/metric/v2/frontend.go)
- [pkg/util/metric/v2/logtail.go](pkg/util/metric/v2/logtail.go)
- [pkg/util/metric/v2/metrics.go](pkg/util/metric/v2/metrics.go)
- [pkg/util/metric/v2/morpc.go](pkg/util/metric/v2/morpc.go)
- [pkg/util/metric/v2/task.go](pkg/util/metric/v2/task.go)
- [pkg/util/metric/v2/trace.go](pkg/util/metric/v2/trace.go)
- [pkg/util/metric/v2/txn.go](pkg/util/metric/v2/txn.go)
- [pkg/util/trace/impl/motrace/Aggr_test.go](pkg/util/trace/impl/motrace/Aggr_test.go)
- [pkg/util/trace/impl/motrace/buffer_content.go](pkg/util/trace/impl/motrace/buffer_content.go)
- [pkg/util/trace/impl/motrace/buffer_content_test.go](pkg/util/trace/impl/motrace/buffer_content_test.go)
- [pkg/util/trace/impl/motrace/buffer_pipe.go](pkg/util/trace/impl/motrace/buffer_pipe.go)
- [pkg/util/trace/impl/motrace/buffer_pipe_test.go](pkg/util/trace/impl/motrace/buffer_pipe_test.go)
- [pkg/util/trace/impl/motrace/common_test.go](pkg/util/trace/impl/motrace/common_test.go)
- [pkg/util/trace/impl/motrace/config.go](pkg/util/trace/impl/motrace/config.go)
- [pkg/util/trace/impl/motrace/example/main.go](pkg/util/trace/impl/motrace/example/main.go)
- [pkg/util/trace/impl/motrace/ptrace.go](pkg/util/trace/impl/motrace/ptrace.go)
- [pkg/util/trace/impl/motrace/report_log.go](pkg/util/trace/impl/motrace/report_log.go)
- [pkg/util/trace/impl/motrace/report_statement.go](pkg/util/trace/impl/motrace/report_statement.go)
- [pkg/util/trace/impl/motrace/report_statement_test.go](pkg/util/trace/impl/motrace/report_statement_test.go)
- [pkg/util/trace/impl/motrace/schema.go](pkg/util/trace/impl/motrace/schema.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array.go](pkg/util/trace/impl/motrace/statistic/stats_array.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array_test.go](pkg/util/trace/impl/motrace/statistic/stats_array_test.go)
- [pkg/util/trace/impl/motrace/trace.go](pkg/util/trace/impl/motrace/trace.go)
- [test/distributed/cases/log/query_stats.result](test/distributed/cases/log/query_stats.result)
- [test/distributed/cases/log/query_stats.sql](test/distributed/cases/log/query_stats.sql)

</details>



MatrixOne provides a comprehensive observability stack that integrates Prometheus-compatible metrics, Grafana dashboard generation, and a high-performance statement tracing system (`motrace`). The system is designed to handle distributed observability data with minimal overhead by using a unified pipeline for collecting, aggregating, and exporting telemetry.

## 1. Metrics System

MatrixOne uses `prometheus/client_golang` as its core metrics engine. Metrics are organized by subsystem and registered in a global registry [pkg/util/metric/v2/metrics.go:26-31]().

### 1.1 Implementation and Initialization
The `v2` metrics package initializes collectors for various subsystems during the `init()` phase. This includes standard Go runtime and process metrics, as well as domain-specific metrics for storage, transactions, and networking [pkg/util/metric/v2/metrics.go:37-74]().

Key subsystems include:
- **Transaction (Txn):** Tracks lifecycle durations, commit/rollback counts, and lock service interactions [pkg/util/metric/v2/txn.go:22-162]().
- **File Service (FS):** Monitors S3/local IO throughput and cache performance [pkg/util/metric/v2/metrics.go:110-133]().
- **Logtail:** Measures the latency of logtail consumption and partition updates [pkg/util/metric/v2/metrics.go:135-152]().

### 1.2 Grafana Dashboard Generation
MatrixOne includes a built-in dashboard generator using the `grabana` library. This allows the system to programmatically define and deploy Grafana dashboards that match the current codebase's metric definitions [pkg/util/metric/v2/dashboard/grafana_dashboard.go:50-60]().

The `DashboardCreator` manages the creation of folders and individual dashboards for each subsystem, such as `initTxnDashboard` [pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go:27-69]().

**Sources:**
- `pkg/util/metric/v2/metrics.go`
- `pkg/util/metric/v2/txn.go`
- `pkg/util/metric/v2/dashboard/grafana_dashboard.go`
- `pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go`

---

## 2. Statement Tracing (motrace)

The `motrace` system is responsible for capturing detailed information about SQL execution, including resource consumption (CPU, Memory, IO) and execution plans.

### 2.1 Statement Statistics Pipeline
MatrixOne tracks statement performance using `StatementInfo`. When a query finishes, the system populates a `StatsArray`, which stores floating-point telemetry for time consumed, memory size, S3 IO counts, and CU (Compute Unit) usage [pkg/util/trace/impl/motrace/statistic/stats_array.go:30-74]().

### 2.2 Aggregation and Filtering
To prevent telemetry data explosion, `motrace` uses an `Aggregator` to merge similar statements.
- **Filter:** Only specific SQL types (e.g., `Insert`, `Select`) with durations below a threshold are aggregated [pkg/util/trace/impl/motrace/report_statement.go:140-176]().
- **Merge Logic:** Aggregated records combine durations and resource stats while zeroing out unique identifiers like `TransactionID` if they differ across merged entries [pkg/util/trace/impl/motrace/report_statement.go:96-138]().

### 2.3 Code Entity Mapping: Trace Data Flow

| System Name | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Telemetry Entry** | `StatementInfo` | [pkg/util/trace/impl/motrace/report_statement.go:178]() |
| **Stat Container** | `StatsArray` | [pkg/util/trace/impl/motrace/statistic/stats_array.go:30]() |
| **Batch Pipeline** | `MOCollector` | [pkg/util/export/batch_processor.go:53]() |
| **Buffer Management** | `bufferHolder` | [pkg/util/export/batch_processor.go:63]() |

**Sources:**
- `pkg/util/trace/impl/motrace/report_statement.go`
- `pkg/util/trace/impl/motrace/statistic/stats_array.go`
- `pkg/util/export/batch_processor.go`

---

## 3. Observability Data Pipeline

All observability data (logs, traces, and metrics) flows through a unified `MOCollector`.

### 3.1 Pipeline Architecture
The `MOCollector` uses a ring buffer mechanism (`defaultRingBufferSize`) to decouple the generation of telemetry from the disk/network export process [pkg/util/export/batch_processor.go:51]().

```mermaid
graph TD
    subgraph "CN/TN Node"
        A["StatementInfo (Trace)"] --> D["MOCollector"]
        B["MOZapLog (Logs)"] --> D
        C["Prometheus Metrics"] --> D
    end

    subgraph "Pipeline Components"
        D --> E["bufferHolder"]
        E --> F["Aggregator (motrace.PipeImpl)"]
        F --> G["ItemBuffer (motrace.Buffer)"]
    end

    subgraph "Storage / Export"
        G --> H["SQL Writer (db_holder)"]
        G --> I["S3/Local CSV Writer"]
    end

    style D stroke-width:2px
    style F stroke-dasharray: 5 5
```
**Sources:**
- `pkg/util/export/batch_processor.go`
- `pkg/util/trace/impl/motrace/buffer_pipe.go`

### 3.2 Buffer Management and Flushing
The `bufferHolder` manages the lifecycle of telemetry buffers. It uses a `sync.Pool` to reuse `ItemBuffer` instances and triggers a flush when:
1. The buffer size exceeds `sizeThreshold` [pkg/util/export/batch_processor.go:210]().
2. A time-based `Reminder` signal is received [pkg/util/export/batch_processor.go:124-130]().
3. A synchronous write is requested by the item type [pkg/util/export/batch_processor.go:213-216]().

### 3.3 Internal Database Export
MatrixOne can export its own telemetry back into system tables (e.g., `system_metrics`, `statement_info`). The `db_holder` manages a dedicated SQL connection for this purpose, using the `mo_logger` user [pkg/util/export/etl/db/db_holder.go:54-73]().

The `GetOrInitDBConn` function handles connection pooling and automatic reconnection if the telemetry-exporting CN node fails [pkg/util/export/etl/db/db_holder.go:220-241]().

**Sources:**
- `pkg/util/export/batch_processor.go`
- `pkg/util/export/etl/db/db_holder.go`

---

## 4. Configuration and Resource Control

Observability behavior is controlled via `ObservabilityParameters` in the system configuration.

| Parameter | Default Value | Purpose |
| :--- | :--- | :--- |
| `TraceExportInterval` | 15s | How often to flush trace buffers [pkg/config/configuration.go:106-107]() |
| `MetricExportInterval` | 15s | How often to export metrics [pkg/config/configuration.go:109-110]() |
| `LongQueryTime` | 1.0s | Threshold for logging queries to the slow log [pkg/config/configuration.go:195-196]() |
| `OBBufferSize` | 10MB | Max memory buffer for observability data [pkg/config/configuration.go:166-167]() |

**Sources:**
- `pkg/config/configuration.go`
- `pkg/util/trace/impl/motrace/config.go`

---

# Page: Build, Test, and CI Infrastructure

# Build, Test, and CI Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/entrypoint.yaml](.github/workflows/entrypoint.yaml)
- [.github/workflows/image-build.yml](.github/workflows/image-build.yml)
- [.github/workflows/merge-trigger-standalone.yaml](.github/workflows/merge-trigger-standalone.yaml)
- [.github/workflows/merge-trigger-tke.yaml](.github/workflows/merge-trigger-tke.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/robot.yml](.github/workflows/robot.yml)
- [.gitignore](.gitignore)
- [.golangci.yml](.golangci.yml)
- [Makefile](Makefile)
- [optools/active_ut_cases.awk](optools/active_ut_cases.awk)
- [optools/bvt_ut/Dockerfile](optools/bvt_ut/Dockerfile)
- [optools/bvt_ut/entrypoint.sh](optools/bvt_ut/entrypoint.sh)
- [optools/compose_bvt/Dockerfile.tester](optools/compose_bvt/Dockerfile.tester)
- [optools/compose_bvt/compose_bvt.sh](optools/compose_bvt/compose_bvt.sh)
- [optools/compose_bvt/entrypoint.sh](optools/compose_bvt/entrypoint.sh)
- [optools/images/Dockerfile](optools/images/Dockerfile)
- [optools/images/Dockerfile.ci](optools/images/Dockerfile.ci)
- [optools/images/Dockerfile.ci-builder](optools/images/Dockerfile.ci-builder)
- [optools/images/Dockerfile.dev](optools/images/Dockerfile.dev)
- [optools/images/Dockerfile.prebuilt](optools/images/Dockerfile.prebuilt)
- [optools/images/ci-builder-fingerprint.sh](optools/images/ci-builder-fingerprint.sh)
- [optools/run_ut.sh](optools/run_ut.sh)
- [optools/sign/gon.json](optools/sign/gon.json)
- [optools/testdata/active_ut_cases_test.bash](optools/testdata/active_ut_cases_test.bash)
- [optools/ut_tools.bash](optools/ut_tools.bash)
- [optools/ut_tools_test.go](optools/ut_tools_test.go)
- [pkg/common/stopper/stopper.go](pkg/common/stopper/stopper.go)
- [pkg/common/stopper/stopper_test.go](pkg/common/stopper/stopper_test.go)
- [pkg/embed/benchmark_test.go](pkg/embed/benchmark_test.go)
- [pkg/embed/cluster.go](pkg/embed/cluster.go)
- [pkg/embed/cluster_test.go](pkg/embed/cluster_test.go)
- [pkg/embed/operator.go](pkg/embed/operator.go)
- [pkg/embed/options.go](pkg/embed/options.go)
- [pkg/embed/template.go](pkg/embed/template.go)
- [pkg/embed/testing.go](pkg/embed/testing.go)
- [pkg/embed/testing_test.go](pkg/embed/testing_test.go)
- [pkg/embed/types.go](pkg/embed/types.go)
- [pkg/fileservice/aws_sdk_v2_test.go](pkg/fileservice/aws_sdk_v2_test.go)
- [pkg/fileservice/concurrent_read_oom_test.go](pkg/fileservice/concurrent_read_oom_test.go)
- [pkg/fileservice/file_with_checksum.go](pkg/fileservice/file_with_checksum.go)
- [pkg/fileservice/file_with_checksum_test.go](pkg/fileservice/file_with_checksum_test.go)
- [pkg/fileservice/fuzz_test.go](pkg/fileservice/fuzz_test.go)
- [pkg/fileservice/pool.go](pkg/fileservice/pool.go)
- [pkg/fileservice/pool_test.go](pkg/fileservice/pool_test.go)
- [pkg/logservice/service_wrap.go](pkg/logservice/service_wrap.go)
- [pkg/perfcounter/counter_set.go](pkg/perfcounter/counter_set.go)
- [pkg/tests/ddl/ddl_test.go](pkg/tests/ddl/ddl_test.go)
- [pkg/tests/features/table_features_test.go](pkg/tests/features/table_features_test.go)
- [pkg/tests/issues/authenticated_cluster_test.go](pkg/tests/issues/authenticated_cluster_test.go)
- [pkg/tests/issues/internal/joinspill/joinspill.go](pkg/tests/issues/internal/joinspill/joinspill.go)
- [pkg/tests/issues/isolated/joinspill_helpers_test.go](pkg/tests/issues/isolated/joinspill_helpers_test.go)
- [pkg/tests/issues/isolated/speedup_abort_all_txn_test.go](pkg/tests/issues/isolated/speedup_abort_all_txn_test.go)
- [pkg/tests/issues/issue_26087_test.go](pkg/tests/issues/issue_26087_test.go)
- [pkg/tests/issues/issue_26408_join_spill_test.go](pkg/tests/issues/issue_26408_join_spill_test.go)
- [pkg/tests/partition/partition_index_test.go](pkg/tests/partition/partition_index_test.go)
- [pkg/tests/partition/partition_test.go](pkg/tests/partition/partition_test.go)
- [pkg/tests/service/cnservice.go](pkg/tests/service/cnservice.go)
- [pkg/tests/service/dnservice.go](pkg/tests/service/dnservice.go)
- [pkg/tests/service/fileservice.go](pkg/tests/service/fileservice.go)
- [pkg/tests/service/logservice.go](pkg/tests/service/logservice.go)
- [pkg/tests/service/network.go](pkg/tests/service/network.go)
- [pkg/tests/service/network_test.go](pkg/tests/service/network_test.go)
- [pkg/tests/service/options.go](pkg/tests/service/options.go)
- [pkg/tests/service/options_test.go](pkg/tests/service/options_test.go)
- [pkg/tests/service/service.go](pkg/tests/service/service.go)
- [pkg/tests/service/service_test.go](pkg/tests/service/service_test.go)
- [pkg/tests/service/task_test.go](pkg/tests/service/task_test.go)
- [pkg/tests/txn/cluster.go](pkg/tests/txn/cluster.go)
- [pkg/tests/txn/cluster_basic_test.go](pkg/tests/txn/cluster_basic_test.go)
- [pkg/tests/txn/sql_client.go](pkg/tests/txn/sql_client.go)
- [pkg/tests/txn/types.go](pkg/tests/txn/types.go)
- [pkg/tests/txnexecutor/txn_executor_test.go](pkg/tests/txnexecutor/txn_executor_test.go)
- [pkg/util/metric/stats/counter.go](pkg/util/metric/stats/counter.go)
- [pkg/util/metric/stats/counter_test.go](pkg/util/metric/stats/counter_test.go)
- [pkg/vm/engine/disttae/txn_table_combined.go](pkg/vm/engine/disttae/txn_table_combined.go)
- [pkg/vm/engine/disttae/txn_table_combined_array.go](pkg/vm/engine/disttae/txn_table_combined_array.go)
- [pkg/vm/engine/disttae/txn_table_combined_partition.go](pkg/vm/engine/disttae/txn_table_combined_partition.go)
- [pkg/vm/engine/disttae/txn_table_combined_test.go](pkg/vm/engine/disttae/txn_table_combined_test.go)
- [pkg/vm/engine/disttae/txn_table_delegate.go](pkg/vm/engine/disttae/txn_table_delegate.go)
- [pkg/vm/engine/disttae/txn_table_delegate_test.go](pkg/vm/engine/disttae/txn_table_delegate_test.go)
- [pkg/vm/engine/disttae/txn_table_test.go](pkg/vm/engine/disttae/txn_table_test.go)
- [pkg/vm/engine/protogen.sh](pkg/vm/engine/protogen.sh)
- [proto/gen.sh](proto/gen.sh)
- [thirdparties/Makefile](thirdparties/Makefile)

</details>



The MatrixOne build and test infrastructure provides a unified environment for compiling the distributed database, managing containerized deployments, and executing a multi-tiered testing strategy ranging from unit tests to distributed cluster simulations.

## Build System (Makefile)

The `Makefile` serves as the primary entry point for all development and build operations. It abstracts complex Go toolchain commands, CGO dependencies, and cross-compilation requirements.

### Key Build Targets
*   `make build`: Compiles the `mo-service` binary, which is the unified entry point for all service types (CN, TN, LOG, Proxy) [Makefile:112]().
*   `make debug`: Builds the binary with the Go race detector and debug symbols enabled [Makefile:115]().
*   `make musl`: Produces a statically linked binary using the `musl-gcc` toolchain for improved portability across Linux distributions [Makefile:88-116]().
*   `make build-typecheck`: Enables specialized type checking for vector operations (e.g., `ToSliceNoTypeCheck`) [Makefile:113]().

### Dependency Management
MatrixOne utilizes a single-module repository structure. The build system enforces `GOWORK=off` and `GO_MODULE_MODE=-mod=readonly` to ensure builds are reproducible and resolve packages from the checksummed module graph [Makefile:63-75]().

**Sources:** [Makefile:52-118]()

## Docker Infrastructure

MatrixOne uses a multi-stage Docker build process to optimize image size and build speed while managing native C/C++ dependencies (like ONNX and cuVS).

### Build Pipeline in Docker
The `optools/images/Dockerfile` defines a four-stage build:
1.  **build-base**: Sets up the Ubuntu environment with Go 1.26+ [optools/images/Dockerfile:1]().
2.  **native**: Compiles third-party C/C++ libraries and CGO components. This stage is cached independently of Go source changes [optools/images/Dockerfile:10-17]().
3.  **builder**: Downloads Go modules and compiles the `mo-service` binary, copying pre-built native artifacts from the `native` stage [optools/images/Dockerfile:18-55]().
4.  **Final Image**: A slim Ubuntu-based image containing only the `mo-service` binary, shared libraries, and configuration files [optools/images/Dockerfile:56-73]().

### Development Clusters
The build system includes `dev-up` commands that use Docker Compose to orchestrate a local multi-CN cluster, including MinIO for S3 storage emulation and Grafana for observability [Makefile:150-163]().

**Sources:** [optools/images/Dockerfile:1-73](), [Makefile:132-163]()

## CI/CD Workflows (GitHub Actions)

MatrixOne employs a sophisticated CI pipeline triggered on pull requests to the `main` and release branches.

### Workflow Orchestration
The `entrypoint.yaml` workflow acts as a coordinator, managing concurrency and dispatching specialized sub-workflows:
*   **Matrixone Shared Build**: Compiles a coverage-instrumented binary once to be reused by all subsequent test jobs, saving significant CI time [.github/workflows/entrypoint.yaml:65-70]().
*   **BVT Groups**: The CI splits "Build Verification Tests" (BVT) into groups (e.g., `compose_group` and `launch_group`) to run in parallel across different execution modes like Docker Compose and standalone launch [.github/workflows/entrypoint.yaml:29-56]().
*   **Regression Tiers**: Merges to `main` trigger full regression suites on TKE (Tencent Kubernetes Engine) [.github/workflows/merge-trigger-tke.yaml:1-27]().

### Workflow Data Flow
```mermaid
graph TD
    PR["Pull Request"] --> EP["entrypoint.yaml"]
    EP --> SB["Shared Build (build-mo.yaml)"]
    SB --> BVT1["Compose CI (e2e-compose-parallel.yaml)"]
    SB --> BVT2["Standalone CI (e2e-standalone-parallel.yaml)"]
    SB --> UT["UT Coverage (coverage-ut.yaml)"]
    BVT1 --> CM["Coverage Merge (coverage-merge.yaml)"]
    BVT2 --> CM
    UT --> CM
    CM --> Final["CI Status Reported"]
```
**Sources:** [.github/workflows/entrypoint.yaml:1-143](), [.github/workflows/merge-trigger-tke.yaml:1-27]()

## Test Infrastructure

MatrixOne implements several layers of testing, from standard Go unit tests to complex distributed state simulations.

### Unit Testing (UT)
The `optools/run_ut.sh` script manages unit test execution. It includes advanced features like:
*   **Race Detection Sharding**: Splitting engine and plan tests into shards (e.g., `ENGINE_RACE_SHARDS=2`) to prevent timeouts and OOMs during race-detected runs [optools/run_ut.sh:45-48]().
*   **CGO Integration**: Automatically configuring `CGO_CFLAGS` and `CGO_LDFLAGS` to link against internal libraries in `thirdparties/install` [optools/run_ut.sh:69-72]().

### Embedded Cluster Testing Framework
The `pkg/embed` and `pkg/tests/service` packages provide a Go-native framework for starting a full MatrixOne cluster within a single process or test suite.

#### Cluster Interface
The `Cluster` interface in `pkg/tests/service/service.go` allows developers to programmatically control the lifecycle of CN, TN, and Log services:
*   `Start()` / `Close()`: Manage the entire cluster [pkg/tests/service/service.go:57-59]().
*   `StartCNServiceIndexed(index int)`: Dynamically expand the cluster during a test [pkg/tests/service/service.go:101]().
*   `NewNetworkPartition(...)`: Simulates network failures between specific nodes [pkg/tests/service/service.go:107]().

#### Service Operator and Cluster Mapping
The following diagram illustrates how the `embed` package maps high-level cluster operations to internal service instances.

```mermaid
classDiagram
    class Cluster {
        <<interface>>
        +Start()
        +Close()
        +GetCNService(index)
        +StartNewCNService(n)
    }
    class cluster {
        -services []ServiceOperator
        -options Options
        +ID() uint64
    }
    class ServiceOperator {
        <<interface>>
        +Start()
        +Close()
        +ServiceType()
    }
    class operator {
        -svc Service
        -serviceType ServiceType
        -cfg ServiceConfig
        +startConstructedServiceLocked()
    }

    Cluster <|-- cluster
    cluster o-- ServiceOperator
    ServiceOperator <|-- operator
    operator --> cnservice_Config : "Uses CN cfg"
    operator --> tnservice_Config : "Uses TN cfg"
```

**Sources:** [pkg/tests/service/service.go:54-142](), [pkg/embed/cluster_test.go:64-171](), [optools/run_ut.sh:17-87]()

## Performance Counters and Observability
During testing, the `perfcounter` package tracks low-level metrics such as S3 request counts (`List`, `Put`, `Get`) and Cache hit rates (`Memory`, `Disk`, `Remote`) [pkg/perfcounter/counter_set.go:21-61](). This data is used by the CI to verify that changes do not cause regressions in I/O patterns.

**Sources:** [pkg/perfcounter/counter_set.go:21-61]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/backup/tae_copy_connection_test.go](pkg/backup/tae_copy_connection_test.go)
- [pkg/cdc/reader_v2_change_collector.go](pkg/cdc/reader_v2_change_collector.go)
- [pkg/cdc/reader_v2_data_processor.go](pkg/cdc/reader_v2_data_processor.go)
- [pkg/cdc/sinker.go](pkg/cdc/sinker.go)
- [pkg/cdc/sinker_test.go](pkg/cdc/sinker_test.go)
- [pkg/cdc/sinker_v2.go](pkg/cdc/sinker_v2.go)
- [pkg/cdc/sinker_v2_command.go](pkg/cdc/sinker_v2_command.go)
- [pkg/cdc/sinker_v2_command_test.go](pkg/cdc/sinker_v2_command_test.go)
- [pkg/cdc/sinker_v2_executor.go](pkg/cdc/sinker_v2_executor.go)
- [pkg/cdc/sinker_v2_executor_test.go](pkg/cdc/sinker_v2_executor_test.go)
- [pkg/cdc/sinker_v2_test.go](pkg/cdc/sinker_v2_test.go)
- [pkg/cdc/sql_builder.go](pkg/cdc/sql_builder.go)
- [pkg/cdc/sql_builder_clear_errors_test.go](pkg/cdc/sql_builder_clear_errors_test.go)
- [pkg/cdc/table_change_stream.go](pkg/cdc/table_change_stream.go)
- [pkg/cdc/table_change_stream_test.go](pkg/cdc/table_change_stream_test.go)
- [pkg/cdc/table_scanner.go](pkg/cdc/table_scanner.go)
- [pkg/cdc/table_scanner_test.go](pkg/cdc/table_scanner_test.go)
- [pkg/cdc/types.go](pkg/cdc/types.go)
- [pkg/cdc/types_test.go](pkg/cdc/types_test.go)
- [pkg/cdc/util.go](pkg/cdc/util.go)
- [pkg/cdc/util_test.go](pkg/cdc/util_test.go)
- [pkg/cdc/watermark_updater.go](pkg/cdc/watermark_updater.go)
- [pkg/cdc/watermark_updater_test.go](pkg/cdc/watermark_updater_test.go)
- [pkg/fileservice/cache.go](pkg/fileservice/cache.go)
- [pkg/fileservice/caching_file_service_test.go](pkg/fileservice/caching_file_service_test.go)
- [pkg/fileservice/disk_cache.go](pkg/fileservice/disk_cache.go)
- [pkg/fileservice/disk_cache_test.go](pkg/fileservice/disk_cache_test.go)
- [pkg/fileservice/example_test.go](pkg/fileservice/example_test.go)
- [pkg/fileservice/file_service.go](pkg/fileservice/file_service.go)
- [pkg/fileservice/file_service_bench_test.go](pkg/fileservice/file_service_bench_test.go)
- [pkg/fileservice/file_service_test.go](pkg/fileservice/file_service_test.go)
- [pkg/fileservice/file_services.go](pkg/fileservice/file_services.go)
- [pkg/fileservice/get.go](pkg/fileservice/get.go)
- [pkg/fileservice/get_test.go](pkg/fileservice/get_test.go)
- [pkg/fileservice/io_entry.go](pkg/fileservice/io_entry.go)
- [pkg/fileservice/local_etl_fs.go](pkg/fileservice/local_etl_fs.go)
- [pkg/fileservice/local_etl_fs_test.go](pkg/fileservice/local_etl_fs_test.go)
- [pkg/fileservice/local_fs.go](pkg/fileservice/local_fs.go)
- [pkg/fileservice/local_fs_test.go](pkg/fileservice/local_fs_test.go)
- [pkg/fileservice/mem_cache.go](pkg/fileservice/mem_cache.go)
- [pkg/fileservice/mem_cache_test.go](pkg/fileservice/mem_cache_test.go)
- [pkg/fileservice/memory_fs.go](pkg/fileservice/memory_fs.go)
- [pkg/fileservice/memory_fs_test.go](pkg/fileservice/memory_fs_test.go)
- [pkg/fileservice/path.go](pkg/fileservice/path.go)
- [pkg/fileservice/path_test.go](pkg/fileservice/path_test.go)
- [pkg/fileservice/s3_fs.go](pkg/fileservice/s3_fs.go)
- [pkg/fileservice/s3_fs_test.go](pkg/fileservice/s3_fs_test.go)
- [pkg/fileservice/sub_path.go](pkg/fileservice/sub_path.go)
- [pkg/frontend/authenticate.go](pkg/frontend/authenticate.go)
- [pkg/frontend/authenticate_test.go](pkg/frontend/authenticate_test.go)
- [pkg/frontend/back_exec.go](pkg/frontend/back_exec.go)
- [pkg/frontend/cdc_exector.go](pkg/frontend/cdc_exector.go)
- [pkg/frontend/cdc_start_cleanup_test.go](pkg/frontend/cdc_start_cleanup_test.go)
- [pkg/frontend/cdc_state_machine.go](pkg/frontend/cdc_state_machine.go)
- [pkg/frontend/cdc_state_machine_test.go](pkg/frontend/cdc_state_machine_test.go)
- [pkg/frontend/cdc_test.go](pkg/frontend/cdc_test.go)
- [pkg/frontend/internal_executor.go](pkg/frontend/internal_executor.go)
- [pkg/frontend/mysql_cmd_executor.go](pkg/frontend/mysql_cmd_executor.go)
- [pkg/frontend/mysql_cmd_executor_test.go](pkg/frontend/mysql_cmd_executor_test.go)
- [pkg/frontend/mysql_protocol.go](pkg/frontend/mysql_protocol.go)
- [pkg/frontend/mysql_protocol_test.go](pkg/frontend/mysql_protocol_test.go)
- [pkg/frontend/protocol.go](pkg/frontend/protocol.go)
- [pkg/frontend/protocol_test.go](pkg/frontend/protocol_test.go)
- [pkg/frontend/routine.go](pkg/frontend/routine.go)
- [pkg/frontend/routine_manager.go](pkg/frontend/routine_manager.go)
- [pkg/frontend/routine_manager_test.go](pkg/frontend/routine_manager_test.go)
- [pkg/frontend/routine_test.go](pkg/frontend/routine_test.go)
- [pkg/frontend/session.go](pkg/frontend/session.go)
- [pkg/frontend/session_test.go](pkg/frontend/session_test.go)
- [pkg/frontend/test/engine_mock.go](pkg/frontend/test/engine_mock.go)
- [pkg/frontend/test/types_mock.go](pkg/frontend/test/types_mock.go)
- [pkg/frontend/txn.go](pkg/frontend/txn.go)
- [pkg/frontend/txn_test.go](pkg/frontend/txn_test.go)
- [pkg/frontend/types.go](pkg/frontend/types.go)
- [pkg/frontend/util.go](pkg/frontend/util.go)
- [pkg/frontend/util_test.go](pkg/frontend/util_test.go)
- [pkg/hakeeper/rsm.go](pkg/hakeeper/rsm.go)
- [pkg/hakeeper/rsm_test.go](pkg/hakeeper/rsm_test.go)
- [pkg/lockservice/btree_storage.go](pkg/lockservice/btree_storage.go)
- [pkg/lockservice/lock.go](pkg/lockservice/lock.go)
- [pkg/lockservice/lock_table_allocator.go](pkg/lockservice/lock_table_allocator.go)
- [pkg/lockservice/lock_table_allocator_test.go](pkg/lockservice/lock_table_allocator_test.go)
- [pkg/lockservice/lock_table_keeper.go](pkg/lockservice/lock_table_keeper.go)
- [pkg/lockservice/lock_table_keeper_test.go](pkg/lockservice/lock_table_keeper_test.go)
- [pkg/lockservice/lock_table_local.go](pkg/lockservice/lock_table_local.go)
- [pkg/lockservice/lock_table_local_test.go](pkg/lockservice/lock_table_local_test.go)
- [pkg/lockservice/lock_table_remote.go](pkg/lockservice/lock_table_remote.go)
- [pkg/lockservice/lock_table_remote_test.go](pkg/lockservice/lock_table_remote_test.go)
- [pkg/lockservice/lock_test.go](pkg/lockservice/lock_test.go)
- [pkg/lockservice/log.go](pkg/lockservice/log.go)
- [pkg/lockservice/rpc.go](pkg/lockservice/rpc.go)
- [pkg/lockservice/rpc_test.go](pkg/lockservice/rpc_test.go)
- [pkg/lockservice/service.go](pkg/lockservice/service.go)
- [pkg/lockservice/service_remote.go](pkg/lockservice/service_remote.go)
- [pkg/lockservice/service_remote_test.go](pkg/lockservice/service_remote_test.go)
- [pkg/lockservice/service_test.go](pkg/lockservice/service_test.go)
- [pkg/lockservice/storage_test.go](pkg/lockservice/storage_test.go)
- [pkg/lockservice/txn.go](pkg/lockservice/txn.go)
- [pkg/lockservice/txn_test.go](pkg/lockservice/txn_test.go)
- [pkg/lockservice/types.go](pkg/lockservice/types.go)
- [pkg/lockservice/waiter.go](pkg/lockservice/waiter.go)
- [pkg/lockservice/waiter_events.go](pkg/lockservice/waiter_events.go)
- [pkg/lockservice/waiter_queue.go](pkg/lockservice/waiter_queue.go)
- [pkg/lockservice/waiter_queue_test.go](pkg/lockservice/waiter_queue_test.go)
- [pkg/lockservice/waiter_test.go](pkg/lockservice/waiter_test.go)
- [pkg/logservice/client.go](pkg/logservice/client.go)
- [pkg/logservice/client_test.go](pkg/logservice/client_test.go)
- [pkg/logservice/config.go](pkg/logservice/config.go)
- [pkg/logservice/config_test.go](pkg/logservice/config_test.go)
- [pkg/logservice/hakeeper_client.go](pkg/logservice/hakeeper_client.go)
- [pkg/logservice/hakeeper_client_test.go](pkg/logservice/hakeeper_client_test.go)
- [pkg/logservice/service.go](pkg/logservice/service.go)
- [pkg/logservice/service_bootstrap.go](pkg/logservice/service_bootstrap.go)
- [pkg/logservice/service_bootstrap_test.go](pkg/logservice/service_bootstrap_test.go)
- [pkg/logservice/service_commands.go](pkg/logservice/service_commands.go)
- [pkg/logservice/service_commands_test.go](pkg/logservice/service_commands_test.go)
- [pkg/logservice/service_test.go](pkg/logservice/service_test.go)
- [pkg/logservice/shardinfo.go](pkg/logservice/shardinfo.go)
- [pkg/logservice/shardinfo_test.go](pkg/logservice/shardinfo_test.go)
- [pkg/logservice/store.go](pkg/logservice/store.go)
- [pkg/logservice/store_hakeeper_check.go](pkg/logservice/store_hakeeper_check.go)
- [pkg/logservice/store_hakeeper_check_test.go](pkg/logservice/store_hakeeper_check_test.go)
- [pkg/logservice/store_test.go](pkg/logservice/store_test.go)
- [pkg/logservice/testclient.go](pkg/logservice/testclient.go)
- [pkg/logservice/zombie_repro_test.go](pkg/logservice/zombie_repro_test.go)
- [pkg/pb/lock/lock.go](pkg/pb/lock/lock.go)
- [pkg/pb/lock/lock.pb.go](pkg/pb/lock/lock.pb.go)
- [pkg/pb/logservice/logservice.go](pkg/pb/logservice/logservice.go)
- [pkg/pb/logservice/logservice.pb.go](pkg/pb/logservice/logservice.pb.go)
- [pkg/pb/logservice/logservice_test.go](pkg/pb/logservice/logservice_test.go)
- [pkg/pb/pipeline/pipeline.pb.go](pkg/pb/pipeline/pipeline.pb.go)
- [pkg/pb/plan/plan.pb.go](pkg/pb/plan/plan.pb.go)
- [pkg/sql/compile/compile.go](pkg/sql/compile/compile.go)
- [pkg/sql/compile/compile_test.go](pkg/sql/compile/compile_test.go)
- [pkg/sql/compile/operator.go](pkg/sql/compile/operator.go)
- [pkg/sql/compile/remoterun.go](pkg/sql/compile/remoterun.go)
- [pkg/sql/compile/remoterunClient.go](pkg/sql/compile/remoterunClient.go)
- [pkg/sql/compile/remoterunServer.go](pkg/sql/compile/remoterunServer.go)
- [pkg/sql/compile/remoterunServer_test.go](pkg/sql/compile/remoterunServer_test.go)
- [pkg/sql/compile/remoterun_test.go](pkg/sql/compile/remoterun_test.go)
- [pkg/sql/compile/scope.go](pkg/sql/compile/scope.go)
- [pkg/sql/compile/scope_test.go](pkg/sql/compile/scope_test.go)
- [pkg/sql/compile/types.go](pkg/sql/compile/types.go)
- [pkg/sql/parsers/dialect/mysql/keywords.go](pkg/sql/parsers/dialect/mysql/keywords.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.go](pkg/sql/parsers/dialect/mysql/mysql_sql.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.y](pkg/sql/parsers/dialect/mysql/mysql_sql.y)
- [pkg/sql/parsers/dialect/mysql/mysql_sql_test.go](pkg/sql/parsers/dialect/mysql/mysql_sql_test.go)
- [pkg/sql/parsers/tree/alter.go](pkg/sql/parsers/tree/alter.go)
- [pkg/sql/parsers/tree/create.go](pkg/sql/parsers/tree/create.go)
- [pkg/sql/plan/deepcopy.go](pkg/sql/plan/deepcopy.go)
- [pkg/txn/client/timestamp_waiter.go](pkg/txn/client/timestamp_waiter.go)
- [pkg/txn/client/timestamp_waiter_test.go](pkg/txn/client/timestamp_waiter_test.go)
- [pkg/util/metric/v2/logservice.go](pkg/util/metric/v2/logservice.go)
- [pkg/util/status/logtail_client.go](pkg/util/status/logtail_client.go)
- [pkg/vm/engine/disttae/db.go](pkg/vm/engine/disttae/db.go)
- [pkg/vm/engine/disttae/engine.go](pkg/vm/engine/disttae/engine.go)
- [pkg/vm/engine/disttae/logtail.go](pkg/vm/engine/disttae/logtail.go)
- [pkg/vm/engine/disttae/logtail_consumer.go](pkg/vm/engine/disttae/logtail_consumer.go)
- [pkg/vm/engine/disttae/logtail_consumer_test.go](pkg/vm/engine/disttae/logtail_consumer_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition.go](pkg/vm/engine/disttae/logtailreplay/partition.go)
- [pkg/vm/engine/disttae/tools.go](pkg/vm/engine/disttae/tools.go)
- [pkg/vm/engine/disttae/txn.go](pkg/vm/engine/disttae/txn.go)
- [pkg/vm/engine/disttae/txn_database.go](pkg/vm/engine/disttae/txn_database.go)
- [pkg/vm/engine/disttae/txn_table.go](pkg/vm/engine/disttae/txn_table.go)
- [pkg/vm/engine/disttae/types.go](pkg/vm/engine/disttae/types.go)
- [pkg/vm/engine/disttae/util.go](pkg/vm/engine/disttae/util.go)
- [pkg/vm/engine/disttae/util_test.go](pkg/vm/engine/disttae/util_test.go)
- [pkg/vm/engine/tae/db/checkpoint/entry.go](pkg/vm/engine/tae/db/checkpoint/entry.go)
- [pkg/vm/engine/tae/db/checkpoint/info.go](pkg/vm/engine/tae/db/checkpoint/info.go)
- [pkg/vm/engine/tae/db/checkpoint/replay.go](pkg/vm/engine/tae/db/checkpoint/replay.go)
- [pkg/vm/engine/tae/db/checkpoint/runner.go](pkg/vm/engine/tae/db/checkpoint/runner.go)
- [pkg/vm/engine/tae/db/checkpoint/runner_test.go](pkg/vm/engine/tae/db/checkpoint/runner_test.go)
- [pkg/vm/engine/tae/db/checkpoint/store.go](pkg/vm/engine/tae/db/checkpoint/store.go)
- [pkg/vm/engine/tae/db/checkpoint/testutils.go](pkg/vm/engine/tae/db/checkpoint/testutils.go)
- [pkg/vm/engine/tae/db/checkpoint/types.go](pkg/vm/engine/tae/db/checkpoint/types.go)
- [pkg/vm/engine/tae/db/db.go](pkg/vm/engine/tae/db/db.go)
- [pkg/vm/engine/tae/db/gc/v3/deleter.go](pkg/vm/engine/tae/db/gc/v3/deleter.go)
- [pkg/vm/engine/tae/db/open.go](pkg/vm/engine/tae/db/open.go)
- [pkg/vm/engine/tae/db/test/catalog_test.go](pkg/vm/engine/tae/db/test/catalog_test.go)
- [pkg/vm/engine/tae/db/test/db_test.go](pkg/vm/engine/tae/db/test/db_test.go)
- [pkg/vm/engine/tae/db/test/replay_test.go](pkg/vm/engine/tae/db/test/replay_test.go)
- [pkg/vm/engine/tae/db/testutil/engine.go](pkg/vm/engine/tae/db/testutil/engine.go)
- [pkg/vm/engine/tae/db/testutil/funcs.go](pkg/vm/engine/tae/db/testutil/funcs.go)
- [pkg/vm/engine/tae/logtail/handle.go](pkg/vm/engine/tae/logtail/handle.go)
- [pkg/vm/engine/tae/logtail/txn_handle.go](pkg/vm/engine/tae/logtail/txn_handle.go)
- [pkg/vm/engine/tae/logtail/utils.go](pkg/vm/engine/tae/logtail/utils.go)
- [pkg/vm/engine/tae/txn/txnimpl/table_space.go](pkg/vm/engine/tae/txn/txnimpl/table_space.go)
- [pkg/vm/engine/types.go](pkg/vm/engine/types.go)
- [proto/lock.proto](proto/lock.proto)
- [proto/logservice.proto](proto/logservice.proto)
- [proto/pipeline.proto](proto/pipeline.proto)
- [proto/plan.proto](proto/plan.proto)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the MatrixOne repository. It is intended to help onboarding engineers navigate the architectural layers from SQL processing to the distributed storage engine.

## Core System Components

### CN (Compute Node)
The stateless compute layer responsible for parsing SQL, planning, and executing queries. It maintains a `disttae` engine instance to interact with storage.
*   **Code Pointers:** `pkg/sql/compile/compile.go`, `pkg/vm/engine/disttae/engine.go`.

### TN (Transactions Node) / DN (Data Node)
The node responsible for handling transaction serialization, maintaining the WAL (Write Ahead Log), and managing the metadata for the storage engine (TAE). It is the single point of truth for transaction commits.
*   **Code Pointers:** `pkg/pb/metadata/metadata.pb.go`, `pkg/vm/engine/tae/db/open.go`.

### Log Service / HAKeeper
A Raft-based distributed log service that provides high-availability logging and cluster coordination (HAKeeper). It serves as the "Source of Truth" for the cluster state.
*   **Code Pointers:** `pkg/logservice/service.go`.

---

## SQL & Execution Layer

### Scope
A `Scope` represents a physical unit of execution in the query pipeline. A query plan is compiled into a tree of Scopes. Scopes can be executed locally or distributed across multiple CN nodes.
*   **Implementation:** Defined as `Scope` in [pkg/sql/compile/scope.go:65-68]().
*   **Lifecycle:** Allocated via `newScope` [pkg/sql/compile/scope.go:65-69]() and managed through `Reset` [pkg/sql/compile/scope.go:100-106]() and `release` [pkg/sql/compile/scope.go:82-98]().

### Compile
The `Compile` object encapsulates the entire lifecycle of a single SQL statement execution, including its AST, query plan, and the resulting execution scopes.
*   **Entry Point:** `NewCompile` in [pkg/sql/compile/compile.go:124-154]().
*   **Data Flow:** It holds references to the `engine.Engine` [pkg/sql/compile/compile.go:135]() and `process.Process` [pkg/sql/compile/compile.go:127]().

### Session
Represents a client connection and its associated state, including variables, temporary tables, and transaction handles.
*   **Implementation:** `Session` struct in [pkg/frontend/session.go:137-205]().
*   **Tenant Info:** Tracks account-level details via `TenantInfo` [pkg/frontend/authenticate.go:77-94]().

### ComputationWrapper
An interface that wraps the execution logic for a statement, abstracting the transition from SQL text to execution results.
*   **Code Pointer:** Used in `RecordStatement` [pkg/frontend/mysql_cmd_executor.go:194-203]().

---

## Storage & Transaction Layer (TAE/Disttae)

### Disttae (Distributed Transaction Engine)
The CN-side engine implementation that provides a distributed view of data. it manages a local workspace for uncommitted writes.
*   **Workspace Management:** Uses `writes` (a slice of `Entry`) to track pending changes [pkg/vm/engine/disttae/txn.go:139-142]().
*   **Entry Types:** Supports `INSERT`, `DELETE`, `ALTER`, and `SOFT_DELETE_OBJECT` [pkg/vm/engine/disttae/types.go:72-77]().

### TAE (Transactional Analytical Engine)
The storage engine core located on the TN, implementing MVCC, columnar storage, and checkpointing.
*   **Code Pointer:** `pkg/vm/engine/tae/db/`.

### Logtail
A stream of data changes (inserts/deletes) sent from the TN to CNs to keep the CN's in-memory partition state up to date.
*   **Consumption:** Managed via `logtailreplay` and `PartitionState` [pkg/vm/engine/disttae/txn_table.go:56]().

### Checkpoint
The process of persisting in-memory data and WAL entries to S3 (Object Storage) to truncate logs and speed up recovery.
*   **Types:** Incremental Checkpoint (ICKP) and Global Checkpoint (GCKP) [pkg/vm/engine/tae/db/test/db_test.go:86-89]().

---

## Data Structures

### Batch & Vector
The fundamental columnar data containers. A `Vector` represents a single column, and a `Batch` is a collection of Vectors representing a set of rows.
*   **Code Pointers:** `pkg/container/vector/vector.go`, `pkg/container/batch/batch.go`.

### RowID
A 18-byte unique identifier for every row in the system, used for MVCC and delete tracking.
*   **Implementation:** `types.Rowid`.

---

## Code Entity Maps

### SQL Execution Flow
The following diagram maps the natural language "SQL Execution" to specific code entities and functions.

**Title: SQL Execution Pipeline Map**
```mermaid
graph TD
    subgraph "Frontend (MySQL Protocol)"
        A["Client Query"] --> B["RoutineManager"]
        B --> C["mysql_cmd_executor.go: doComQuery"]
    end

    subgraph "Compilation (Code Entity Space)"
        C --> D["compile.go: NewCompile"]
        D --> E["compile.go: Compile.Compile"]
        E --> F["scope.go: newScope"]
    end

    subgraph "Execution (Runtime)"
        F --> G["scope.go: Scope.Run"]
        G --> H["vm/operator: op.Exec"]
    end

    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```
**Sources:** [pkg/sql/compile/compile.go:124-154](), [pkg/sql/compile/scope.go:65-69](), [pkg/frontend/mysql_cmd_executor.go:194-205]().

### Transaction Workspace Flow
The following diagram bridges the concept of "Transaction Writes" to the internal `disttae` structures.

**Title: Disttae Workspace Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Write["SQL INSERT/DELETE"]
    end

    subgraph "Code Entity Space (disttae)"
        Write --> Entry["Entry (types.go)"]
        Entry --> Workspace["Transaction.writes (txn.go)"]
        Workspace --> Accounting["txn.workspaceSize (txn.go)"]
        
        Accounting --> Commit["Engine.Commit (engine.go)"]
    end

    subgraph "Storage Entities"
        Commit --> S3["ObjectIO (S3)"]
        Commit --> TN["TN Service (Logtail)"]
    end
```
**Sources:** [pkg/vm/engine/disttae/txn.go:82-103](), [pkg/vm/engine/disttae/types.go:72-77](), [pkg/vm/engine/disttae/txn.go:139-142]().

---

## Technical Terms Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ObjectIO** | The library for reading/writing MatrixOne's proprietary columnar file format on S3. | `pkg/objectio/` |
| **Mpool** | A memory pool implementation used to reduce GC pressure by reusing byte slices. | [pkg/common/mpool/mpool.go]() |
| **HAKeeper** | The component within LogService that monitors node heartbeats and manages cluster topology. | `pkg/logservice/` |
| **Tombstone** | An object or record marking data as deleted in the storage layer without immediate physical removal. | [pkg/vm/engine/disttae/types.go:98-104]() |
| **TxnOffset** | The write offset in the workspace that a specific `Compile` instance reads from. | [pkg/sql/compile/compile.go:164-169]() |

**Sources:**
*   `pkg/sql/compile/compile.go`
*   `pkg/sql/compile/scope.go`
*   `pkg/frontend/session.go`
*   `pkg/frontend/authenticate.go`
*   `pkg/vm/engine/disttae/txn.go`
*   `pkg/vm/engine/disttae/types.go`
*   `pkg/vm/engine/disttae/txn_table.go`