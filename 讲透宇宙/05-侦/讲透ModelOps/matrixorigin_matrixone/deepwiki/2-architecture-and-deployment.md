<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 2 Architecture and Deployment · fetched 2026-11-28 -->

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

