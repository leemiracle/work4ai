<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 1 Overview · fetched 2026-11-28 -->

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

