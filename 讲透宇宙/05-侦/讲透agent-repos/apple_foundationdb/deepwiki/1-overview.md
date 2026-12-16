<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/test/apitester/TesterExampleWorkload.cpp](bindings/c/test/apitester/TesterExampleWorkload.cpp)
- [bindings/go/src/fdb/generated.go](bindings/go/src/fdb/generated.go)
- [design/AI-generated/README.md](design/AI-generated/README.md)
- [design/AI-generated/foundationdb_subsystem_map.md](design/AI-generated/foundationdb_subsystem_map.md)
- [design/AI-generated/subsystem_01_flow_runtime.md](design/AI-generated/subsystem_01_flow_runtime.md)
- [design/AI-generated/subsystem_02_rpc_transport.md](design/AI-generated/subsystem_02_rpc_transport.md)
- [design/AI-generated/subsystem_04_cluster_controller.md](design/AI-generated/subsystem_04_cluster_controller.md)
- [design/AI-generated/subsystem_05_commit_pipeline.md](design/AI-generated/subsystem_05_commit_pipeline.md)
- [design/AI-generated/subsystem_06_tlog_logsystem.md](design/AI-generated/subsystem_06_tlog_logsystem.md)
- [design/AI-generated/subsystem_07_storage_server.md](design/AI-generated/subsystem_07_storage_server.md)
- [design/AI-generated/subsystem_08_data_distribution.md](design/AI-generated/subsystem_08_data_distribution.md)
- [design/AI-generated/subsystem_09_cluster_recovery.md](design/AI-generated/subsystem_09_cluster_recovery.md)
- [design/AI-generated/subsystem_11_backup_dr.md](design/AI-generated/subsystem_11_backup_dr.md)
- [design/transaction-state-store.md](design/transaction-state-store.md)
- [design/validating_restored_data_using_one_cluster.md](design/validating_restored_data_using_one_cluster.md)
- [documentation/sphinx/source/api-c.rst](documentation/sphinx/source/api-c.rst)
- [documentation/sphinx/source/api-common.rst.inc](documentation/sphinx/source/api-common.rst.inc)
- [documentation/sphinx/source/api-python.rst](documentation/sphinx/source/api-python.rst)
- [documentation/sphinx/source/api-ruby.rst](documentation/sphinx/source/api-ruby.rst)
- [documentation/sphinx/source/architecture.rst](documentation/sphinx/source/architecture.rst)
- [documentation/sphinx/source/auditstorage.rst](documentation/sphinx/source/auditstorage.rst)
- [documentation/sphinx/source/automatic-idempotency.rst](documentation/sphinx/source/automatic-idempotency.rst)
- [documentation/sphinx/source/bulkdump.rst](documentation/sphinx/source/bulkdump.rst)
- [documentation/sphinx/source/bulkload-user.rst](documentation/sphinx/source/bulkload-user.rst)
- [documentation/sphinx/source/bulkload.rst](documentation/sphinx/source/bulkload.rst)
- [documentation/sphinx/source/client-design.rst](documentation/sphinx/source/client-design.rst)
- [documentation/sphinx/source/client-testing.rst](documentation/sphinx/source/client-testing.rst)
- [documentation/sphinx/source/consistency-check-urgent.rst](documentation/sphinx/source/consistency-check-urgent.rst)
- [documentation/sphinx/source/data-modeling.rst](documentation/sphinx/source/data-modeling.rst)
- [documentation/sphinx/source/developer-guide.rst](documentation/sphinx/source/developer-guide.rst)
- [documentation/sphinx/source/experimental-features.rst](documentation/sphinx/source/experimental-features.rst)
- [documentation/sphinx/source/flow.rst](documentation/sphinx/source/flow.rst)
- [documentation/sphinx/source/ha-write-path.rst](documentation/sphinx/source/ha-write-path.rst)
- [documentation/sphinx/source/images/Architecture.png](documentation/sphinx/source/images/Architecture.png)
- [documentation/sphinx/source/images/FDB_ha_write_path.png](documentation/sphinx/source/images/FDB_ha_write_path.png)
- [documentation/sphinx/source/images/serialized_mutation_metadata_format.png](documentation/sphinx/source/images/serialized_mutation_metadata_format.png)
- [documentation/sphinx/source/kv-architecture.rst](documentation/sphinx/source/kv-architecture.rst)
- [documentation/sphinx/source/restore-validation-testing.rst](documentation/sphinx/source/restore-validation-testing.rst)
- [documentation/sphinx/source/technical-overview.rst](documentation/sphinx/source/technical-overview.rst)
- [documentation/sphinx/source/transaction-profiler-analyzer.rst](documentation/sphinx/source/transaction-profiler-analyzer.rst)
- [documentation/sphinx/source/transaction-tagging.rst](documentation/sphinx/source/transaction-tagging.rst)
- [fdbclient/FDBTypes.cpp](fdbclient/FDBTypes.cpp)
- [fdbclient/NativeAPI.actor.cpp](fdbclient/NativeAPI.actor.cpp)
- [fdbclient/ReadYourWrites.actor.cpp](fdbclient/ReadYourWrites.actor.cpp)
- [fdbclient/include/fdbclient/FDBTypes.h](fdbclient/include/fdbclient/FDBTypes.h)
- [fdbclient/include/fdbclient/NativeAPI.actor.h](fdbclient/include/fdbclient/NativeAPI.actor.h)
- [fdbclient/vexillographer/fdb.options](fdbclient/vexillographer/fdb.options)
- [fdbserver/kvstore/KeyValueStoreMemory.cpp](fdbserver/kvstore/KeyValueStoreMemory.cpp)
- [flow/Net2.cpp](flow/Net2.cpp)

</details>



FoundationDB is a distributed, transactional key-value store designed to handle large-scale, mission-critical workloads while maintaining strong consistency guarantees. It provides a robust foundation for building various database models (document, relational, graph) on top of its simple key-value interface. This document introduces the core architecture and key components of FoundationDB's codebase.

FoundationDB follows a distributed architecture that separates transaction processing, storage, and coordination into distinct subsystems. This approach enables high performance, fault tolerance, and scalability while maintaining ACID transaction guarantees across the entire database.

For specific information about client APIs and bindings, see [Client-Server Interaction](#2); for detailed information about storage subsystems, see [Storage Subsystems](#5).

Sources:
- [fdbclient/NativeAPI.actor.cpp:21-113]()
- [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132]()
- [documentation/sphinx/source/developer-guide.rst:64-75]()

## Core Architecture

FoundationDB employs a distributed architecture with several key components working together:

### High-Level System Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Applications"]
        CLI["fdbcli"]
        NativeAPI["NativeAPI/DatabaseContext"]
        TX["Transactions"]
        SpecialKeys["SpecialKeySpace"]
    end
    
    subgraph "Coordination Layer"
        CC["ClusterController"]
        Master["MasterServer"]
        Coordinators["Coordinators"]
    end
    
    subgraph "Proxy Layer"
        GRV["GRV Proxies"]
        CP["Commit Proxies"]
        RK["Ratekeeper"]
    end
    
    subgraph "Storage Layer"
        SS["StorageServers"]
        TLog["TLogServers"]
        VBT["VersionedBTree (Redwood)"]
    end
    
    subgraph "Data Management"
        DD["DataDistributor"]
        BM["BlobManager"]
        BW["BlobWorkers"]
    end
    
    subgraph "External Storage"
        BlobStore["Blob Storage (S3/Azure/etc)"]
    end
    
    Client --> NativeAPI
    CLI --> NativeAPI
    NativeAPI --> TX
    NativeAPI --> SpecialKeys
    
    TX --> GRV
    TX --> CP
    GRV --> Master
    CP --> Master
    Master --> CC
    
    RK --> GRV
    RK --> CP
    
    CP --> TLog
    CP --> SS
    GRV --> SS
    
    SS --> VBT
    SS --> BW
    
    CC --> DD
    CC --> Master
    CC --> RK
    CC --> BM
    
    DD --> SS
    BM --> BW
    BW --> BlobStore
```

The architecture consists of these main components:

1.  **Client Layer**: Provides transaction semantics via `DatabaseContext` [fdbclient/DatabaseContext.h:58-96]() and `ReadYourWritesTransaction` [fdbclient/ReadYourWrites.actor.cpp:32-56]().
2.  **Coordination Layer**: The `ClusterController` monitors cluster health and recruits roles [fdbserver/ClusterController.actor.cpp:230-389]().
3.  **Proxy Layer**: `GrvProxyServer` handles read version requests, while `CommitProxyServer` processes commits [fdbclient/include/fdbclient/NativeAPI.actor.h:34-42]().
4.  **Storage Layer**: `StorageServer` manages data on disk using engines like `SSD_REDWOOD_V1` or `SSD_ROCKSDB_V1` [fdbclient/FDBTypes.cpp:214-235]().
5.  **Data Management**: `DataDistributor` manages data sharding and movement to balance load [fdbserver/DataDistribution.actor.cpp:422-505]().

For details, see [Core Architecture](#1.1).

Sources:
- [fdbclient/NativeAPI.actor.cpp:150-212]()
- [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132]()
- [fdbclient/FDBTypes.cpp:214-235]()

## Key Concepts

### ACID Transactions

FoundationDB provides ACID transactions with snapshot isolation. The `ReadYourWrites` layer ensures that a transaction can see its own uncommitted mutations while maintaining a consistent view of the rest of the database.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RYW as "ReadYourWritesTransaction"
    participant CP as "CommitProxyServer"
    participant Res as "Resolver"
    participant TLog as "TLogServer"

    App->>RYW: set(key, value)
    RYW->>RYW: Buffer in WriteMap
    App->>RYW: commit()
    RYW->>CP: CommitRequest
    CP->>Res: Check Conflicts
    Res-->>CP: Conflict Result
    CP->>TLog: Log Mutations
    TLog-->>CP: Logged
    CP-->>RYW: Commit Success
    RYW-->>App: Success
```

Key aspects of the transaction model:
*   **Versioning**: Every transaction is associated with a `Version` (int64_t) [fdbclient/include/fdbclient/FDBTypes.h:41]().
*   **Conflict Detection**: `Resolvers` check if transaction read ranges have been modified by concurrent commits.
*   **Snapshot Isolation**: Transactions read from a specific version, avoiding locks for reads [documentation/sphinx/source/api-common.rst.inc:44-55]().

For details, see [Key Concepts](#1.2).

Sources:
- [fdbclient/ReadYourWrites.actor.cpp:96-139]()
- [fdbclient/include/fdbclient/FDBTypes.h:41-45]()
- [documentation/sphinx/source/api-common.rst.inc:19-27]()

### Data Distribution and Sharding

The keyspace is divided into contiguous `KeyRangeRef` shards [fdbclient/FDBTypes.cpp:26-34](). The `DataDistributor` organizes `StorageServers` into "teams" to ensure data redundancy and availability [fdbserver/DDTeamCollection.actor.cpp:49-75]().

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Sharding** | Dividing keyspace into ranges | `KeyRangeRef` [fdbclient/include/fdbclient/FDBTypes.h:199]() |
| **Placement** | Moving shards between servers | `MoveKeys` [fdbserver/DataDistribution.actor.cpp:422-505]() |
| **Health** | Monitoring server availability | `FailureMonitor` [fdbclient/NativeAPI.actor.cpp:44]() |

Sources:
- [fdbclient/FDBTypes.cpp:26-34]()
- [fdbclient/include/fdbclient/FDBTypes.h:73-99]()
- [fdbserver/DataDistribution.actor.cpp:422-505]()

## Concurrency and Actor Framework

FoundationDB is built on the **Flow** framework, a C++ extension that adds `async`/`await`-like functionality via **Actors**.

*   **Actors**: Functions defined with the `ACTOR` macro that return a `Future<T>`.
*   **Futures & Promises**: The primary primitives for asynchronous coordination [flow/actorcompiler.h]().
*   **Deterministic Simulation**: Flow allows the entire cluster to run in a single-threaded, deterministic simulator for rigorous testing [fdbclient/NativeAPI.actor.cpp:74-75]().

Sources:
- [fdbclient/NativeAPI.actor.cpp:86-96]()
- [fdbclient/include/fdbclient/NativeAPI.actor.h:139-155]()

## Client Interfaces and Options

The `NativeAPI` provides the primary C++ interface, which is then exposed via a C API and various language bindings (Python, Go, Java, Ruby).

*   **Network Options**: Configured via `NetworkOptions` to set knobs, TLS, and tracing [fdbclient/include/fdbclient/NativeAPI.actor.h:67-91]().
*   **Knobs**: Thousands of parameters can be tuned via the `Knobs` system to adjust system behavior without recompilation [fdbclient/vexillographer/fdb.options:67-69]().

Sources:
- [fdbclient/include/fdbclient/NativeAPI.actor.h:67-91]()
- [fdbclient/vexillographer/fdb.options:31-69]()
- [bindings/go/src/fdb/generated.go:45-61]()

---

