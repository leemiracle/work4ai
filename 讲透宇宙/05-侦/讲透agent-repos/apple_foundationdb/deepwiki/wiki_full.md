# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/apitester/TesterExampleWorkload.cpp](bindings/c/test/apitester/TesterExampleWorkload.cpp)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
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
- [documentation/sphinx/source/architecture.rst](documentation/sphinx/source/architecture.rst)
- [documentation/sphinx/source/automatic-idempotency.rst](documentation/sphinx/source/automatic-idempotency.rst)
- [documentation/sphinx/source/client-design.rst](documentation/sphinx/source/client-design.rst)
- [documentation/sphinx/source/client-testing.rst](documentation/sphinx/source/client-testing.rst)
- [documentation/sphinx/source/flow.rst](documentation/sphinx/source/flow.rst)
- [documentation/sphinx/source/images/Architecture.png](documentation/sphinx/source/images/Architecture.png)
- [documentation/sphinx/source/kv-architecture.rst](documentation/sphinx/source/kv-architecture.rst)
- [documentation/sphinx/source/transaction-profiler-analyzer.rst](documentation/sphinx/source/transaction-profiler-analyzer.rst)
- [documentation/sphinx/source/transaction-tagging.rst](documentation/sphinx/source/transaction-tagging.rst)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/backupworker/CMakeLists.txt](fdbserver/backupworker/CMakeLists.txt)
- [fdbserver/clustercontroller/CMakeLists.txt](fdbserver/clustercontroller/CMakeLists.txt)
- [fdbserver/coordinator/CMakeLists.txt](fdbserver/coordinator/CMakeLists.txt)
- [fdbserver/core/CMakeLists.txt](fdbserver/core/CMakeLists.txt)
- [fdbserver/datadistributor/CMakeLists.txt](fdbserver/datadistributor/CMakeLists.txt)
- [fdbserver/grvproxy/CMakeLists.txt](fdbserver/grvproxy/CMakeLists.txt)
- [fdbserver/kvstore/CMakeLists.txt](fdbserver/kvstore/CMakeLists.txt)
- [fdbserver/kvstore/KeyValueStoreMemory.cpp](fdbserver/kvstore/KeyValueStoreMemory.cpp)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/logsystem/CMakeLists.txt](fdbserver/logsystem/CMakeLists.txt)
- [fdbserver/resolver/CMakeLists.txt](fdbserver/resolver/CMakeLists.txt)
- [fdbserver/sequencer/CMakeLists.txt](fdbserver/sequencer/CMakeLists.txt)
- [fdbserver/storageserver/CMakeLists.txt](fdbserver/storageserver/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [fdbserver/tlog/CMakeLists.txt](fdbserver/tlog/CMakeLists.txt)
- [fdbserver/worker/CMakeLists.txt](fdbserver/worker/CMakeLists.txt)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/Net2.cpp](flow/Net2.cpp)
- [flow/config.h.cmake](flow/config.h.cmake)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This document describes the high-level architecture of FoundationDB (FDB), covering the layered design from the Flow asynchronous framework through the RPC layer, client library, and server roles. FoundationDB is a distributed, transactional key-value store that achieves ACID properties through a decoupled architecture where transaction management is separated from storage.

## Architectural Layers

FoundationDB is built as a stack of specialized layers, each providing a foundation for the one above it.

| Layer | Component | Description |
| :--- | :--- | :--- |
| **Asynchronous** | `Flow` | An extension to C++ that adds `actor` based concurrency, `Future`, and `Promise` primitives. |
| **RPC** | `fdbrpc` | A messaging layer built on Flow for communication between processes using `FlowTransport`. |
| **Client** | `fdbclient` | The native client library (`NativeAPI`) that handles transaction state and cluster interaction. |
| **Server** | `fdbserver` | The core database logic, implementing roles like `CommitProxy`, `TLog`, and `StorageServer`. |

Sources:
- [CMakeLists.txt:171-212]()
- [flow/CMakeLists.txt:99-104]()
- [fdbrpc/CMakeLists.txt:23-29]()
- [fdbclient/CMakeLists.txt:95-105]()
- [fdbserver/CMakeLists.txt:51-52]()

## Core System Components

FoundationDB architecture follows a "Process-Role" model. A single `fdbserver` binary can be configured to run one or more logical roles.

### Layered Component Diagram

```mermaid
graph TD
    subgraph "fdbserver (Server Layer)"
        CC["ClusterController"]
        Master["Master (Sequencer)"]
        CP["CommitProxyServer"]
        TLog["TLogServer"]
        SS["StorageServer"]
        Resolver["Resolver"]
    end

    subgraph "fdbclient (Client Layer)"
        NativeAPI["NativeAPI.actor.cpp"]
        RYW["ReadYourWrites.actor.cpp"]
    end

    subgraph "fdbrpc (Communication Layer)"
        FT["FlowTransport"]
        Receiver["NetworkReceiver"]
    end

    subgraph "Flow (Foundation Layer)"
        Loop["Net2 Event Loop"]
        Actors["Actor State Machine"]
    end

    NativeAPI --> FT
    FT --> Receiver
    Receiver --> CP
    CP --> Master
    CP --> Resolver
    CP --> TLog
    TLog --> SS
    Actors --> Loop
```

Sources:
- [fdbserver/CMakeLists.txt:28-46]()
- [fdbclient/CMakeLists.txt:1-5]()
- [flow/Net2.cpp:1-50]()

## Transaction Processing Architecture

The transaction system is divided into the **Write Path** (Control Plane) and the **Read Path** (Data Plane).

### The Write Path (Commit Pipeline)
The commit pipeline is a multi-stage process coordinated by the `CommitProxy`. It ensures durability, ordering, and conflict detection.

1.  **Version Assignment**: The `CommitProxy` requests a `commit_version` from the `Master` (Sequencer).
2.  **Conflict Detection**: The `Resolver` checks if the transaction's read-ranges have been modified by any transaction with a higher version.
3.  **Durability**: Mutations are sent to `TLog` (Transaction Logs). The `TLog` must persist mutations to its `IKeyValueStore` (usually disk-backed) before acknowledging.
4.  **Completion**: Once the `TLog` quorum responds, the `CommitProxy` replies to the `fdbclient`.

### The Read Path
Clients perform reads directly from `StorageServer` instances to minimize latency and offload the commit proxies.

1.  **Read Version**: Client gets a `read_version` from a `GrvProxy`.
2.  **Point/Range Read**: Client sends requests to `StorageServer` based on a cached location map.
3.  **MVCC**: The `StorageServer` uses the `read_version` to provide a consistent snapshot of the data.

**Commit Flow Entity Mapping**

```mermaid
sequenceDiagram
    participant Client as fdbclient::Transaction
    participant Proxy as fdbserver::CommitProxyServer
    participant Master as fdbserver::MasterServer
    participant Resolver as fdbserver::Resolver
    participant TLog as fdbserver::TLogServer

    Client->>Proxy: commit(Mutations)
    Proxy->>Master: getCommitVersion()
    Master-->>Proxy: Version
    Proxy->>Resolver: resolve(ReadRanges, WriteRanges)
    Resolver-->>Proxy: ResolutionResult
    Proxy->>TLog: commit(Mutations, Version)
    TLog->>TLog: diskQueue.push()
    TLog-->>Proxy: Ack
    Proxy-->>Client: Success
```

Sources:
- [fdbserver/CMakeLists.txt:34-45]()
- [fdbclient/NativeAPI.actor.cpp:10-100]()
- [fdbserver/CommitProxyServer.actor.cpp:1-150]()

## Storage Subsystem

The storage layer is modular, supporting different engines through the `IKeyValueStore` interface.

*   **Redwood**: A versioned B-Tree storage engine optimized for FoundationDB's MVCC and prefix-compressed keys.
*   **RocksDB**: Integrated via `KeyValueStoreRocksDB` for high-performance SSD workloads.
*   **Memory**: A high-performance in-memory engine for small metadata or transient workloads.

| Component | File Path Reference | Description |
| :--- | :--- | :--- |
| **Storage Server** | `fdbserver/storageserver/` | Manages data shards and handles MVCC reads. |
| **Data Distributor** | `fdbserver/datadistributor/` | Monitors shard sizes and moves data between servers. |
| **KV Store Interface** | `fdbserver/kvstore/` | Abstract interface for storage engines. |

Sources:
- [fdbserver/CMakeLists.txt:29-43]()
- [cmake/CompileRocksDB.cmake:1-160]()
- [fdbserver/storageserver/CMakeLists.txt:1-10]()

## Build and Compilation Infrastructure

FoundationDB uses a custom build pipeline to transform `.actor.cpp` files into standard C++ using an `actorcompiler`.

1.  **Actor Compilation**: The `actorcompiler` (C# or Python) processes asynchronous code.
2.  **Vexillographer**: Generates configuration and option bindings from `fdb.options`.
3.  **CMake Integration**: `add_flow_target` is the primary macro used to define libraries and executables that require actor transformation.

Sources:
- [CMakeLists.txt:177-215]()
- [fdbclient/CMakeLists.txt:10-31]()
- [cmake/AddFdbTest.cmake:58-80]()

## Fault Tolerance and Simulation

A unique aspect of the architecture is its tight integration with the **Simulation Framework**. The `ISimulator` interface allows the entire cluster to run in a single-threaded, deterministic environment.

*   **Determinism**: All randomness and time are controlled.
*   **Fault Injection**: Simulation injects network partitions, disk failures, and machine crashes to validate the `ClusterController` and recovery logic.

Sources:
- [tests/CMakeLists.txt:1-15]()
- [cmake/AddFdbTest.cmake:1-39]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/src/fdb/generated.go](bindings/go/src/fdb/generated.go)
- [design/backup.md](design/backup.md)
- [design/backup_v2_partitioned_logs.md](design/backup_v2_partitioned_logs.md)
- [design/recovery-internals.md](design/recovery-internals.md)
- [design/s3-checksumming.md](design/s3-checksumming.md)
- [design/tlog-spilling.md.html](design/tlog-spilling.md.html)
- [documentation/sphinx/source/api-c.rst](documentation/sphinx/source/api-c.rst)
- [documentation/sphinx/source/api-common.rst.inc](documentation/sphinx/source/api-common.rst.inc)
- [documentation/sphinx/source/api-python.rst](documentation/sphinx/source/api-python.rst)
- [documentation/sphinx/source/api-ruby.rst](documentation/sphinx/source/api-ruby.rst)
- [documentation/sphinx/source/data-modeling.rst](documentation/sphinx/source/data-modeling.rst)
- [documentation/sphinx/source/developer-guide.rst](documentation/sphinx/source/developer-guide.rst)
- [documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png](documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png)
- [documentation/sphinx/source/images/FDB_read_path.png](documentation/sphinx/source/images/FDB_read_path.png)
- [documentation/sphinx/source/images/FDB_write_path.png](documentation/sphinx/source/images/FDB_write_path.png)
- [documentation/sphinx/source/read-write-path.rst](documentation/sphinx/source/read-write-path.rst)
- [fdbclient/FDBTypes.cpp](fdbclient/FDBTypes.cpp)
- [fdbclient/NativeAPI.actor.cpp](fdbclient/NativeAPI.actor.cpp)
- [fdbclient/ReadYourWrites.actor.cpp](fdbclient/ReadYourWrites.actor.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/CommitTransaction.h](fdbclient/include/fdbclient/CommitTransaction.h)
- [fdbclient/include/fdbclient/FDBTypes.h](fdbclient/include/fdbclient/FDBTypes.h)
- [fdbclient/include/fdbclient/NativeAPI.actor.h](fdbclient/include/fdbclient/NativeAPI.actor.h)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbclient/vexillographer/fdb.options](fdbclient/vexillographer/fdb.options)

</details>



This document provides an overview of the fundamental concepts in FoundationDB (FDB). It covers the core architectural components and mechanisms that enable FDB's distributed, transactional key-value store capabilities.

## Key-Value Storage Model

FoundationDB's core data model is an ordered key-value store. Both keys and values are simple byte strings [documentation/sphinx/source/developer-guide.rst:71-72](). Apart from storage and retrieval, the database does not interpret the content of values, while keys are treated as members of a total order (lexicographic order) [documentation/sphinx/source/developer-guide.rst:71-73]().

### Key Space Organization

The global keyspace is partitioned into three primary regions defined by byte prefixes:

| Key Range | Name | Purpose |
| :--- | :--- | :--- |
| `""` to `\xff` | **Normal Keys** | User-level application data [fdbclient/SystemData.cpp:31-31](). |
| `\xff` to `\xff\xff` | **System Keys** | Internal cluster metadata (e.g., shard locations, configuration) [fdbclient/SystemData.cpp:32-32](). |
| `\xff\xff` to `\xff\xff\xff` | **Special Keys** | Client-side management and monitoring interfaces [fdbclient/SystemData.cpp:36-36](). |

```mermaid
graph LR
    subgraph "Key Space [allKeys]"
        NK["Normal Keys<br>'' to \xff"]
        SK["System Keys<br>\xff to \xff\xff"]
        SPK["Special Keys<br>\xff\xff to \xff\xff\xff"]
    end
    
    NK --- SK
    SK --- SPK
```

**Sources:** [fdbclient/SystemData.cpp:30-36](), [fdbclient/include/fdbclient/SystemData.h:85-91]()

### Key Selectors

A `KeySelector` allows applications to refer to keys based on their relationship to other keys rather than their absolute name. It consists of a `KeyRef`, a boolean `orEqual`, and an integer `offset` [fdbclient/ReadYourWrites.actor.cpp:64-68]().
*   **Example**: `firstGreaterOrEqual(K)` translates to a selector for key `K` with `orEqual=true` and `offset=1`.
*   **Resolution**: The client resolves these by interacting with the `StorageServer` to find the actual key boundary at a specific version [fdbclient/ReadYourWrites.actor.cpp:142-161]().

**Sources:** [fdbclient/ReadYourWrites.actor.cpp:64-68](), [fdbclient/ReadYourWrites.actor.cpp:142-161]()

## Transactions and ACID Properties

FoundationDB provides fully ACID transactions with **Strictly Serializable** isolation [documentation/sphinx/source/api-common.rst.inc:19-24]().

### Transaction Lifecycle

The lifecycle of a transaction is managed by the `DatabaseContext` and `ReadYourWritesTransaction` classes.

```mermaid
sequenceDiagram
    participant C as Client
    participant DC as DatabaseContext
    participant GP as GRVProxy
    participant SS as StorageServer
    participant CP as CommitProxy
    participant R as Resolver

    C->>DC: createTransaction()
    DC->>GP: getConsistentReadVersion()
    GP-->>DC: Version N
    DC-->>C: Transaction (Read Version N)
    
    C->>DC: get(Key)
    DC->>SS: getValueRequest(Key, Version N)
    SS-->>DC: Value
    DC-->>C: Value
    
    C->>DC: set(Key, Value)
    Note over DC: Buffered in WriteMap
    
    C->>DC: commit()
    DC->>CP: CommitTransactionRequest
    CP->>R: ResolveTransactionBatchRequest
    R-->>CP: Resolution Result (No Conflicts)
    CP->>DC: CommitTransactionReply (Success)
    C-->>C: Transaction Committed
```

**Sources:** [fdbclient/NativeAPI.actor.cpp:144-149](), [fdbclient/ReadYourWrites.actor.cpp:96-139](), [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132]()

### Read-Your-Writes (RYW)

FoundationDB implements "Read-Your-Writes" semantics via the `ReadYourWritesTransaction` class [fdbclient/ReadYourWrites.actor.cpp:89-93](). 
*   **WriteMap**: When a client calls `set()`, mutations are stored in an internal `WriteMap` [fdbclient/ReadYourWrites.actor.cpp:97-105]().
*   **SnapshotCache**: Reads check this cache first. If a key was modified earlier in the same transaction, the read returns the buffered value without hitting the network [fdbclient/ReadYourWrites.actor.cpp:111-138]().

**Sources:** [fdbclient/ReadYourWrites.actor.cpp:96-139](), [fdbclient/ReadYourWrites.actor.cpp:32-56]()

## Versioning System

FoundationDB uses a global logical clock called a `Version` (a 64-bit integer) [fdbclient/include/fdbclient/FDBTypes.h:41-41]().

### Read and Commit Versions
1.  **Read Version**: Obtained at the start of a transaction. It represents a point-in-time snapshot of the database. All reads in the transaction are consistent with this version [documentation/sphinx/source/api-common.rst.inc:19-24]().
2.  **Commit Version**: Assigned by the `MasterServer` (Sequencer) during the commit process. It must be strictly greater than any previously assigned commit version and the transaction's own read version [fdbclient/include/fdbclient/FDBTypes.h:41-41]().

**Sources:** [fdbclient/include/fdbclient/FDBTypes.h:41-41](), [documentation/sphinx/source/api-common.rst.inc:19-24]()

## Data Distribution and Sharding

The cluster's data is partitioned into contiguous ranges called **shards**.

### keyServers Keyspace
Metadata about which `StorageServer` holds which shard is stored in the system keyspace under the `\xff/keyServers/` prefix [fdbclient/SystemData.cpp:57-59]().
*   **Format**: `\xff/keyServers/[beginKey]` maps to a value containing a list of `src` and `dest` storage server UIDs [fdbclient/SystemData.cpp:93-109]().
*   **Location Cache**: Clients maintain a `locationCache` in `DatabaseContext` to avoid querying system keys for every read [fdbclient/NativeAPI.actor.cpp:150-159]().

```mermaid
graph TD
    subgraph "Code Entities"
        DC["DatabaseContext"]
        LC["locationCache (KeyRangeMap)"]
        SK["keyServersPrefix (\xff/keyServers/)"]
    end

    DC --> LC
    LC -- "cache miss" --> SK
    SK -- "lookup" --> SS["StorageServer UIDs"]
```

**Sources:** [fdbclient/SystemData.cpp:57-109](), [fdbclient/NativeAPI.actor.cpp:150-191](), [fdbclient/include/fdbclient/SystemData.h:93-102]()

## Conflict Detection

FDB uses Optimistic Concurrency Control (OCC). Conflicts are detected using **Conflict Ranges**.

### Read and Write Conflict Ranges
*   **Read Conflict Range**: Every key or range read by a transaction (unless it's a `Snapshot` read) is added to the `readConflictRanges` list [fdbclient/ReadYourWrites.actor.cpp:89-93]().
*   **Write Conflict Range**: Every key or range modified is added to `writeConflictRanges` [fdbclient/ReadYourWrites.actor.cpp:220-281]().

### Resolver Logic
The `Resolver` role checks if any other transaction has committed a write to a key that overlaps with the current transaction's read conflict ranges between its `Read Version` and the current time [fdbserver/Resolver.actor.cpp:58-126] (inferred from common FDB architecture logic). If an overlap is found, the transaction is aborted with a `not_committed` error.

**Sources:** [fdbclient/ReadYourWrites.actor.cpp:89-93](), [fdbclient/ReadYourWrites.actor.cpp:220-281]()

## System Keyspace Summary

The `\xff` prefix is reserved for internal cluster state. Key sub-ranges include:

| Prefix | Description |
| :--- | :--- |
| `\xff/keyServers/` | Mapping of key ranges to Storage Servers [fdbclient/SystemData.cpp:57-59](). |
| `\xff/serverTag/` | Mapping of Storage Server UIDs to internal Tags [fdbclient/include/fdbclient/FDBTypes.h:73-83](). |
| `\xff/conf/` | Cluster configuration settings (Knobs) [fdbclient/include/fdbclient/NativeAPI.actor.h:88-88](). |
| `\xff/checkpoint/` | Metadata for storage checkpoints [fdbclient/include/fdbclient/SystemData.h:162-163](). |

**Sources:** [fdbclient/SystemData.cpp:57-59](), [fdbclient/include/fdbclient/FDBTypes.h:73-83](), [fdbclient/include/fdbclient/SystemData.h:162-165]()

---

# Page: Client-Server Interaction

# Client-Server Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/src/fdb/generated.go](bindings/go/src/fdb/generated.go)
- [documentation/sphinx/source/api-c.rst](documentation/sphinx/source/api-c.rst)
- [documentation/sphinx/source/api-common.rst.inc](documentation/sphinx/source/api-common.rst.inc)
- [documentation/sphinx/source/api-python.rst](documentation/sphinx/source/api-python.rst)
- [documentation/sphinx/source/api-ruby.rst](documentation/sphinx/source/api-ruby.rst)
- [documentation/sphinx/source/data-modeling.rst](documentation/sphinx/source/data-modeling.rst)
- [documentation/sphinx/source/developer-guide.rst](documentation/sphinx/source/developer-guide.rst)
- [fdbclient/DatabaseContext.cpp](fdbclient/DatabaseContext.cpp)
- [fdbclient/FDBTypes.cpp](fdbclient/FDBTypes.cpp)
- [fdbclient/NativeAPI.actor.cpp](fdbclient/NativeAPI.actor.cpp)
- [fdbclient/ReadYourWrites.actor.cpp](fdbclient/ReadYourWrites.actor.cpp)
- [fdbclient/include/fdbclient/DatabaseContext.h](fdbclient/include/fdbclient/DatabaseContext.h)
- [fdbclient/include/fdbclient/FDBTypes.h](fdbclient/include/fdbclient/FDBTypes.h)
- [fdbclient/include/fdbclient/IClientApi.h](fdbclient/include/fdbclient/IClientApi.h)
- [fdbclient/include/fdbclient/MultiVersionTransaction.h](fdbclient/include/fdbclient/MultiVersionTransaction.h)
- [fdbclient/include/fdbclient/NativeAPI.actor.h](fdbclient/include/fdbclient/NativeAPI.actor.h)
- [fdbclient/include/fdbclient/StorageServerInterface.h](fdbclient/include/fdbclient/StorageServerInterface.h)
- [fdbclient/include/fdbclient/ThreadSafeTransaction.h](fdbclient/include/fdbclient/ThreadSafeTransaction.h)
- [fdbclient/vexillographer/fdb.options](fdbclient/vexillographer/fdb.options)

</details>



This document describes how client applications communicate with the FoundationDB cluster, detailing the client-side components, network protocols, and transaction flow from client to server. For information about storage subsystems and internal server components, see [Storage Subsystems](#5) and [Cluster Management](#3).

## Overview of Client-Server Architecture

FoundationDB uses a multi-layered architecture for client-server interaction. Client applications communicate with the cluster through a client stack that translates application API calls into network requests to appropriate server components.

```mermaid
flowchart TD
    subgraph "Client Application"
        App["Application Code"]
        ClientAPI["Client API Layer"]
        MVCC["MultiVersionTransaction"]
        RYW["ReadYourWritesTransaction"]
        SKS["SpecialKeySpace"]
        NativeAPI["DatabaseContext"]
        FlowTrans["FlowTransport"]
    end

    subgraph "Server Components"
        GRVProxy["GRV Proxy"]
        Master["MasterServer"]
        CP["Commit Proxy"]
        Resolver["Resolver"]
        TLog["TLogServer"]
        SS["StorageServer"]
    end

    App --> ClientAPI
    ClientAPI --> MVCC
    MVCC --> RYW
    RYW --> SKS
    SKS --> NativeAPI
    NativeAPI --> FlowTrans
    
    FlowTrans --> GRVProxy
    FlowTrans --> Master
    FlowTrans --> CP
    FlowTrans --> SS
    
    GRVProxy --> Master
    CP --> Resolver
    CP --> TLog
    TLog --> SS
```

Sources: [fdbclient/NativeAPI.actor.cpp:21-113](), [fdbclient/ReadYourWrites.actor.cpp:21-50](), [fdbclient/include/fdbclient/DatabaseContext.h:174-210]().

## Client Stack Components

The client stack consists of several layers that provide different functionality:

| Layer | Responsibility | Key Classes |
|-------|----------------|-------------|
| Client API | Entry point for applications | `Database`, `Transaction` |
| MultiVersion | Manages different versions of client libraries | `MultiVersionDatabase`, `MultiVersionTransaction` |
| ThreadSafe | Provides thread safety for client operations | `ThreadSafeDatabase`, `ThreadSafeTransaction` |
| ReadYourWrites | Provides transaction isolation and consistency | `ReadYourWritesTransaction` |
| SpecialKeySpace | Manages system metadata keys | `SpecialKeySpace` |
| NativeAPI | Core client implementation | `DatabaseContext`, `Transaction` |

The client stack processes requests as follows:

1. Application code creates and uses `Transaction` objects through the API.
2. Transactions are processed through the stack layers.
3. Network requests are sent to appropriate server components.
4. Responses are returned through the stack to the application.

```mermaid
flowchart TD
    subgraph "Client API Layers"
        direction TB
        C_API["C API (fdb_c.h)"]
        Bindings["Language Bindings (Go, Python, etc.)"]
        IClientAPI["IClientAPI Interface"]
        ThreadSafe["ThreadSafeTransaction"]
        MultiVersion["MultiVersionTransaction"]
    end

    subgraph "Transaction Processing"
        direction TB
        RYW["ReadYourWritesTransaction"]
        SpecialKeys["SpecialKeySpace"]
        DatabaseContext["DatabaseContext"]
    end

    C_API --> IClientAPI
    Bindings --> IClientAPI
    IClientAPI --> MultiVersion
    MultiVersion --> ThreadSafe
    ThreadSafe --> RYW
    RYW --> SpecialKeys
    RYW --> DatabaseContext
    SpecialKeys --> DatabaseContext
```

Sources: [fdbclient/NativeAPI.actor.cpp:21-113](), [fdbclient/ReadYourWrites.actor.cpp:21-50](), [fdbclient/include/fdbclient/DatabaseContext.h:36-47](), [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132]().

## DatabaseContext and Connection Establishment

The `DatabaseContext` class is the central client-side representation of the database connection. It maintains the client's view of the cluster state and handles communication with server components.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "Client API"
    participant DBContext as "DatabaseContext"
    participant Monitor as "MonitorLeader"
    participant Cluster as "Cluster Controller"
    
    Client->>API: createDatabase(connectionString)
    API->>DBContext: Database::createDatabase()
    DBContext->>Monitor: MonitorLeader(clientInfo)
    Monitor->>Cluster: Connect to coordinators
    Cluster-->>Monitor: Return ClientDBInfo
    Monitor-->>DBContext: Update client info
    DBContext-->>API: Return Database object
    API-->>Client: Return Database reference
```

The `DatabaseContext` stores:
1. Client connection information and cluster file [fdbclient/include/fdbclient/DatabaseContext.h:195-197]().
2. Location cache (`locationCache`) for key-to-server mapping [fdbclient/include/fdbclient/DatabaseContext.h:215-220]().
3. Server interfaces in `server_interf` map [fdbclient/include/fdbclient/DatabaseContext.h:232-233]().

For details, see [Native API](#2.1).

Sources: [fdbclient/NativeAPI.actor.cpp:150-191](), [fdbclient/include/fdbclient/DatabaseContext.h:174-250](), [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132]().

## Read Path and Read-Your-Writes (RYW)

FoundationDB provides Read-Your-Writes semantics by default. This is implemented in the `ReadYourWritesTransaction` class, which manages a local `writeMap` and `readCache`.

```mermaid
flowchart TD
    subgraph "RYW Implementation [ReadYourWrites.actor.cpp]"
        RYW_Read["RYWImpl::read"]
        Cache["SnapshotCache"]
        WMap["WriteMap"]
    end

    subgraph "Native API [NativeAPI.actor.cpp]"
        DB_Get["DatabaseContext::getValue"]
        LocCache["locationCache"]
    end

    RYW_Read -->|"1. Check Local Writes"| WMap
    RYW_Read -->|"2. Check Local Cache"| Cache
    RYW_Read -->|"3. Fetch from Server"| DB_Get
    DB_Get -->|"4. Resolve SS"| LocCache
```

The `ReadYourWritesTransaction` layer:
- Tracks mutations locally before commit [fdbclient/ReadYourWrites.actor.cpp:96-110]().
- Merges results from storage servers with local uncommitted writes [fdbclient/ReadYourWrites.actor.cpp:113-138]().
- Manages `SnapshotCache` to avoid redundant network calls [fdbclient/ReadYourWrites.actor.cpp:118-124]().

For details, see [Read-Your-Writes Transactions](#2.2).

Sources: [fdbclient/ReadYourWrites.actor.cpp:32-161](), [fdbclient/NativeAPI.actor.cpp:150-160]().

## Special Key Space

The Special Key Space (SKS) provides a way for clients to interact with cluster metadata and management functions using standard K-V operations. These keys are prefixed with `\xff\xff/` or `\xff/`.

Key modules available in SKS:
- `\xff\xff/status/json`: Cluster status in JSON format.
- `\xff\xff/management/`: Management operations like exclusion.
- `\xff\xff/worker_interfaces/`: Information about active workers.

For details, see [Special Key Space](#2.3).

Sources: [fdbclient/ReadYourWrites.actor.cpp:25](), [fdbclient/include/fdbclient/FDBTypes.h:53-54]().

## C API and Language Bindings

FoundationDB provides a low-level C API (`fdb_c.h`) that serves as the foundation for all other language bindings (Python, Go, Java, etc.).

```mermaid
flowchart LR
    App["App Code"]
    Go["Go Binding"]
    Python["Python Binding"]
    C_API["C API (libfdb_c)"]
    TS["ThreadSafeTransaction"]
    Native["NativeAPI"]

    App --> Go
    App --> Python
    Go --> C_API
    Python --> C_API
    C_API --> TS
    TS --> Native
```

- **C API**: Defined in `api-c.rst` and implemented as a shim over the native C++ library [documentation/sphinx/source/api-c.rst:101-115]().
- **Multi-version Client**: Allows a single application to connect to different FDB cluster versions simultaneously [fdbclient/vexillographer/fdb.options:109-110]().
- **Language Bindings**: Provide idiomatic wrappers for Python [documentation/sphinx/source/api-python.rst:58-60](), Go [bindings/go/src/fdb/generated.go:30-34](), and others.

For details, see [C API and Bindings](#2.4) and [Language Bindings](#2.5).

Sources: [documentation/sphinx/source/api-c.rst:98-136](), [documentation/sphinx/source/api-python.rst:58-112](), [bindings/go/src/fdb/generated.go:21-40]().

## Transaction Options

Clients can configure transaction behavior using `TransactionOptions`. These are defined in `fdb.options` and translated into specific language binding methods.

| Option | Code | Description |
| :--- | :--- | :--- |
| `READ_YOUR_WRITES_DISABLE` | 10 | Disables RYW semantics. |
| `ACCESS_SYSTEM_KEYS` | 20 | Allows access to the `\xff` keyspace. |
| `RETRY_LIMIT` | 501 | Sets maximum retries for a transaction. |
| `TIMEOUT` | 500 | Sets a timeout in milliseconds. |

Sources: [fdbclient/vexillographer/fdb.options:232-260](), [fdbclient/include/fdbclient/NativeAPI.actor.h:158-183]().

---

# Page: Native API

# Native API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/src/fdb/generated.go](bindings/go/src/fdb/generated.go)
- [documentation/sphinx/source/api-c.rst](documentation/sphinx/source/api-c.rst)
- [documentation/sphinx/source/api-common.rst.inc](documentation/sphinx/source/api-common.rst.inc)
- [documentation/sphinx/source/api-python.rst](documentation/sphinx/source/api-python.rst)
- [documentation/sphinx/source/api-ruby.rst](documentation/sphinx/source/api-ruby.rst)
- [documentation/sphinx/source/data-modeling.rst](documentation/sphinx/source/data-modeling.rst)
- [documentation/sphinx/source/developer-guide.rst](documentation/sphinx/source/developer-guide.rst)
- [fdbclient/CommitProxyInterface.cpp](fdbclient/CommitProxyInterface.cpp)
- [fdbclient/DatabaseContext.cpp](fdbclient/DatabaseContext.cpp)
- [fdbclient/FDBTypes.cpp](fdbclient/FDBTypes.cpp)
- [fdbclient/NativeAPI.actor.cpp](fdbclient/NativeAPI.actor.cpp)
- [fdbclient/ReadYourWrites.actor.cpp](fdbclient/ReadYourWrites.actor.cpp)
- [fdbclient/include/fdbclient/CommitProxyInterface.h](fdbclient/include/fdbclient/CommitProxyInterface.h)
- [fdbclient/include/fdbclient/CoordinationInterface.h](fdbclient/include/fdbclient/CoordinationInterface.h)
- [fdbclient/include/fdbclient/DatabaseContext.h](fdbclient/include/fdbclient/DatabaseContext.h)
- [fdbclient/include/fdbclient/FDBTypes.h](fdbclient/include/fdbclient/FDBTypes.h)
- [fdbclient/include/fdbclient/GrvProxyInterface.h](fdbclient/include/fdbclient/GrvProxyInterface.h)
- [fdbclient/include/fdbclient/IClientApi.h](fdbclient/include/fdbclient/IClientApi.h)
- [fdbclient/include/fdbclient/MultiVersionTransaction.h](fdbclient/include/fdbclient/MultiVersionTransaction.h)
- [fdbclient/include/fdbclient/NativeAPI.actor.h](fdbclient/include/fdbclient/NativeAPI.actor.h)
- [fdbclient/include/fdbclient/StorageServerInterface.h](fdbclient/include/fdbclient/StorageServerInterface.h)
- [fdbclient/include/fdbclient/ThreadSafeTransaction.h](fdbclient/include/fdbclient/ThreadSafeTransaction.h)
- [fdbclient/vexillographer/fdb.options](fdbclient/vexillographer/fdb.options)
- [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h](fdbserver/core/include/fdbserver/core/RatekeeperInterface.h)
- [flow/ProtocolVersion.h.cmake](flow/ProtocolVersion.h.cmake)
- [flow/ProtocolVersions.cmake](flow/ProtocolVersions.cmake)

</details>



The Native API is FoundationDB's core client interface layer that serves as the foundation for client-side database operations. It provides the fundamental implementation for transactions, reads, writes, and other database operations by connecting clients to the FoundationDB cluster. While higher-level abstractions like the Read-Your-Writes transaction layer ([fdbclient/ReadYourWrites.actor.cpp:1-30]()) and special key handling ([fdbclient/NativeAPI.actor.cpp:66]()) build upon it, the Native API provides the essential connectivity and transaction semantics that make those abstractions possible.

## Architecture Overview

The Native API functions as a crucial middleware layer in the FoundationDB client stack. It handles network communication with the cluster, transaction management, and data operations while providing the basic building blocks for higher-level client functionality.

```mermaid
flowchart TD
    Client["Application"]
    ClientAbstractions["Client Abstractions (ReadYourWrites, SpecialKeySpace)"]
    NativeAPI["Native API (DatabaseContext)"]
    MVTransaction["Multi-Version Transaction Layer (IClientApi)"]
    Transport["Flow Transport (Net2)"]
    Cluster["FoundationDB Cluster"]

    Client --> ClientAbstractions
    ClientAbstractions --> NativeAPI
    NativeAPI --> MVTransaction
    MVTransaction --> Transport
    Transport --> Cluster
```

**Native API in the FoundationDB Client Stack**

Sources: [fdbclient/NativeAPI.actor.cpp:1-113](), [fdbclient/ReadYourWrites.actor.cpp:1-30](), [fdbclient/include/fdbclient/DatabaseContext.h:1-50]()

## Core Components

The Native API is primarily implemented through several key classes defined in `DatabaseContext.h` and `NativeAPI.actor.h`.

```mermaid
classDiagram
    class DatabaseContext {
        -Reference~IClusterConnectionRecord~ connectionRecord
        -KeyRangeMap~Reference~LocationInfo~~ locationCache
        -std::map~UID, Reference~StorageServerInfo~~ server_interf
        -Version cachedReadVersion
        -double lastGrvTime
        +createTransaction()
        +getCachedLocation(KeyRef, Reverse)
        +setCachedLocation(KeyRangeRef, vector~StorageServerInterface~)
        +invalidateCache(KeyRef, Reverse)
    }

    class Transaction {
        -Reference~DatabaseContext~ cx
        -Version readVersion
        -TransactionOptions options
        -KeyRangeMap~bool~ readConflicts
        -KeyRangeMap~bool~ writeConflicts
        +set(KeyRef, ValueRef)
        +get(KeyRef, Snapshot)
        +getRange(KeySelector, KeySelector, GetRangeLimits, Snapshot, Reverse)
        +commit()
        +onError(Error)
    }

    class StorageServerInfo {
        -DatabaseContext* cx
        -StorageServerInterface interf
        -LocalityData locality
        +getInterface(DatabaseContext*, StorageServerInterface, LocalityData)
    }

    class LocationInfo {
        -vector~Reference~ReferencedInterface~StorageServerInterface~~~ locations
        +locations()
    }

    DatabaseContext -- Transaction : creates
    Transaction -- StorageServerInfo : uses
    DatabaseContext -- StorageServerInfo : manages
    DatabaseContext -- LocationInfo : maintains
```

**Native API Core Components**

Sources: [fdbclient/include/fdbclient/DatabaseContext.h:174-239](), [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132](), [fdbclient/include/fdbclient/DatabaseContext.h:49-62](), [fdbclient/include/fdbclient/DatabaseContext.h:64-73]()

### DatabaseContext

The `DatabaseContext` class is the central component of the Native API. It represents a connection to a FoundationDB cluster and manages:

- **Cluster connection management**: Uses `IClusterConnectionRecord` to find coordinators [fdbclient/include/fdbclient/DatabaseContext.h:195]().
- **Location Caching**: Maintains a `KeyRangeMap` of `LocationInfo` to avoid looking up shard locations for every request [fdbclient/include/fdbclient/DatabaseContext.h:234]().
- **Read Version Caching**: Stores `cachedReadVersion` and `lastGrvTime` to optimize `GetReadVersion` (GRV) requests [fdbclient/include/fdbclient/DatabaseContext.h:258-259]().
- **Interface Mapping**: Manages `server_interf`, a map of `UID` to `StorageServerInfo` for efficient RPC routing [fdbclient/include/fdbclient/DatabaseContext.h:245]().

Sources: [fdbclient/include/fdbclient/DatabaseContext.h:174-260](), [fdbclient/NativeAPI.actor.cpp:150-212]()

### Transaction Operations

The Native API implements core transaction operations through the `Transaction` class. While many users interact with `ReadYourWritesTransaction`, the base `Transaction` handles the raw interaction with the cluster.

| Operation Category | Key Functions | Description |
|--------------------|---------------|-------------|
| **Read** | `get()`, `getKey()`, `getRange()` | Asynchronous reads returning `Future` values [fdbclient/include/fdbclient/NativeAPI.actor.h:188-193](). |
| **Write** | `set()`, `clear()`, `atomicOp()` | Buffers mutations locally until commit [fdbclient/include/fdbclient/NativeAPI.actor.h:203-207](). |
| **Commit** | `commit()` | Sends mutations to proxies for resolution and logging [fdbclient/include/fdbclient/NativeAPI.actor.h:215](). |
| **Error Handling** | `onError()` | Returns a `Future` that resolves when the error is handled (e.g., after a backoff) [fdbclient/include/fdbclient/NativeAPI.actor.h:216](). |

Sources: [fdbclient/include/fdbclient/NativeAPI.actor.h:158-225](), [fdbclient/NativeAPI.actor.cpp:144-149]()

## Transaction Lifecycle and Data Flow

The Native API manages the lifecycle of a transaction from creation to commit, handling proxy selection and location lookups.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DB as "DatabaseContext"
    participant TR as "Transaction"
    participant Cache as "LocationCache"
    participant Proxy as "CommitProxy"
    participant SS as "StorageServer"

    App->>DB: createTransaction()
    DB-->>App: Transaction object
    
    App->>TR: get(key)
    TR->>Cache: getCachedLocation(key)
    alt Cache Miss
        Cache-->>TR: Not Found
        TR->>Proxy: getKeyServersRequest
        Proxy-->>TR: StorageServerInterfaces
        TR->>DB: setCachedLocation(range, servers)
    else Cache Hit
        Cache-->>TR: LocationInfo (SS interfaces)
    end
    
    TR->>SS: GetValueRequest
    SS-->>TR: Value
    TR-->>App: Future<Optional<Value>>
    
    App->>TR: commit()
    TR->>Proxy: CommitTransactionRequest
    Proxy-->>TR: CommitReply (Version)
    TR-->>App: Future<Void>
```

**Native API Transaction Flow**

Sources: [fdbclient/NativeAPI.actor.cpp:150-212](), [fdbclient/include/fdbclient/DatabaseContext.h:166-172](), [fdbclient/include/fdbclient/StorageServerInterface.h:98-103]()

## Location Caching and Proxy Selection

### Location Cache Management
The `locationCache` is a `KeyRangeMap` that tracks which `StorageServer` instances hold specific key ranges.
- `getCachedLocation`: Retrieves shard info for a key [fdbclient/NativeAPI.actor.cpp:150-159]().
- `setCachedLocation`: Updates the cache with new shard information from proxies, including logic to evict random entries if the cache size exceeds limits [fdbclient/NativeAPI.actor.cpp:193-212]().
- `invalidateCache`: Clears specific entries when a `wrong_shard_server` error is received [fdbclient/NativeAPI.actor.cpp:214-224]().

### Proxy Selection
Clients interact with the cluster primarily through **Commit Proxies** (for commits and metadata lookups) and **GRV Proxies** (for obtaining read versions). The `DatabaseContext` maintains `commitProxies` and `grvProxies` lists, which are refreshed via the `MonitorLeader` mechanism [fdbclient/include/fdbclient/DatabaseContext.h:242-243]().

Sources: [fdbclient/NativeAPI.actor.cpp:150-224](), [fdbclient/include/fdbclient/DatabaseContext.h:240-250]()

## Client Options

The Native API supports a wide range of global and per-transaction options defined in `fdb.options`. These are translated into the `NetworkOptions` and `TransactionOptions` structures.

- **Network Options**: Global settings like `trace_enable`, `knob` overrides, and TLS configuration [fdbclient/vexillographer/fdb.options:32-110]().
- **Transaction Options**: Per-transaction settings like `priority`, `retry_limit`, and `timeout` [fdbclient/vexillographer/fdb.options:160-250]().

Sources: [fdbclient/include/fdbclient/NativeAPI.actor.h:67-91](), [fdbclient/include/fdbclient/NativeAPI.actor.h:158-183](), [fdbclient/vexillographer/fdb.options:1-200]()

## Read-Your-Writes Implementation

The Native API serves as the base for the `ReadYourWritesTransaction` (RYW). RYW wraps the native `Transaction` to provide:
1. **Write Mapping**: Tracking local `set` and `clear` operations in a `WriteMap` [fdbclient/ReadYourWrites.actor.cpp:96-138]().
2. **Snapshot Caching**: Caching results from the database in a `SnapshotCache` to satisfy subsequent reads of the same key without network roundtrips [fdbclient/ReadYourWrites.actor.cpp:118-123]().
3. **Conflict Range Tracking**: Automatically adding read/write conflict ranges based on operations performed [fdbclient/ReadYourWrites.actor.cpp:140-160]().

Sources: [fdbclient/ReadYourWrites.actor.cpp:96-171](), [fdbclient/ReadYourWrites.actor.cpp:177-204]()

## Summary of Key Types

| Type | File | Description |
|------|------|-------------|
| `DatabaseContext` | `DatabaseContext.h` | The heavy-weight client state for a cluster connection. |
| `Transaction` | `NativeAPI.actor.h` | The state for a single ACID transaction. |
| `LocationInfo` | `DatabaseContext.h` | A list of storage servers serving a specific key range. |
| `Version` | `FDBTypes.h` | An `int64_t` representing a database snapshot version [fdbclient/include/fdbclient/FDBTypes.h:41](). |
| `KeyRef` / `ValueRef` | `FDBTypes.h` | `StringRef` aliases for keys and values [fdbclient/include/fdbclient/FDBTypes.h:44-45](). |

Sources: [fdbclient/include/fdbclient/FDBTypes.h:41-49](), [fdbclient/include/fdbclient/DatabaseContext.h:174-191]()

---

# Page: Read-Your-Writes Transactions

# Read-Your-Writes Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/src/fdb/generated.go](bindings/go/src/fdb/generated.go)
- [documentation/sphinx/source/api-c.rst](documentation/sphinx/source/api-c.rst)
- [documentation/sphinx/source/api-common.rst.inc](documentation/sphinx/source/api-common.rst.inc)
- [documentation/sphinx/source/api-python.rst](documentation/sphinx/source/api-python.rst)
- [documentation/sphinx/source/api-ruby.rst](documentation/sphinx/source/api-ruby.rst)
- [documentation/sphinx/source/data-modeling.rst](documentation/sphinx/source/data-modeling.rst)
- [documentation/sphinx/source/developer-guide.rst](documentation/sphinx/source/developer-guide.rst)
- [fdbclient/FDBTypes.cpp](fdbclient/FDBTypes.cpp)
- [fdbclient/NativeAPI.actor.cpp](fdbclient/NativeAPI.actor.cpp)
- [fdbclient/RYWIterator.cpp](fdbclient/RYWIterator.cpp)
- [fdbclient/ReadYourWrites.actor.cpp](fdbclient/ReadYourWrites.actor.cpp)
- [fdbclient/bench/BenchVersionedMap.cpp](fdbclient/bench/BenchVersionedMap.cpp)
- [fdbclient/include/fdbclient/FDBTypes.h](fdbclient/include/fdbclient/FDBTypes.h)
- [fdbclient/include/fdbclient/MutationLogReader.h](fdbclient/include/fdbclient/MutationLogReader.h)
- [fdbclient/include/fdbclient/NativeAPI.actor.h](fdbclient/include/fdbclient/NativeAPI.actor.h)
- [fdbclient/include/fdbclient/Notified.h](fdbclient/include/fdbclient/Notified.h)
- [fdbclient/include/fdbclient/ReadYourWrites.h](fdbclient/include/fdbclient/ReadYourWrites.h)
- [fdbclient/include/fdbclient/VersionedMap.h](fdbclient/include/fdbclient/VersionedMap.h)
- [fdbclient/vexillographer/fdb.options](fdbclient/vexillographer/fdb.options)
- [fdbserver/clustercontroller/ClusterRecovery.h](fdbserver/clustercontroller/ClusterRecovery.h)
- [fdbserver/core/include/fdbserver/core/AccumulativeChecksumUtil.h](fdbserver/core/include/fdbserver/core/AccumulativeChecksumUtil.h)
- [fdbserver/kvstore/ArtMutationBuffer.h](fdbserver/kvstore/ArtMutationBuffer.h)
- [flow/IndexedSet.cpp](flow/IndexedSet.cpp)

</details>



This page explains how FoundationDB's read-your-writes (RYW) transaction semantics are implemented, covering the `WriteMap`, `SnapshotCache`, and the core logic within `ReadYourWritesTransaction`. Read-your-writes semantics ensure that within a transaction, any written values can be read back immediately, even before the transaction is committed.

## Overview

Read-your-writes transactions ensure a consistent view of data within a transaction's lifecycle. When a transaction writes a value, any subsequent read of that key within the same transaction will see the written value, not the previously committed value stored on the storage servers. This behavior is essential for application logic that depends on seeing its own modifications.

### High-Level Architecture

```mermaid
graph TD
    Client["Client Application"] -->|"Creates"| RYWTxn["ReadYourWritesTransaction"]
    RYWTxn -->|"Maintains"| WriteMap["WriteMap (Cache of writes)"]
    RYWTxn -->|"Maintains"| SnapshotCache["SnapshotCache (Cache of reads)"]
    RYWTxn -->|"Uses"| NativeTxn["Transaction (NativeAPI)"]
    NativeTxn -->|"Reads from"| SS["StorageServer"]
    NativeTxn -->|"Commits via"| CP["CommitProxy"]
    CP -->|"Updates"| SS
```

Sources: [fdbclient/ReadYourWrites.actor.cpp:32-94](), [fdbclient/NativeAPI.actor.cpp:144-148]()

## Implementation Architecture

The read-your-writes functionality is implemented through the `ReadYourWritesTransaction` class, which wraps the native `Transaction` API and adds caching layers for both reads and writes.

### Core Classes

```mermaid
classDiagram
    class ReadYourWritesTransaction {
        -WriteMap writes
        -SnapshotCache cache
        -Reference~Transaction~ tr
        -Arena arena
        +get(Key key, Snapshot snapshot)
        +set(KeyRef key, ValueRef value)
        +clear(KeyRef key)
        +commit()
    }
    
    class WriteMap {
        -KeyRangeMap~WriteCacheEntry~ map
        +addWrite(KeyRef key, ValueRef value)
        +addClear(KeyRangeRef range)
        +get(KeyRef key)
    }
    
    class SnapshotCache {
        -KeyRangeMap~Optional~ValueRef~~ readCache
        +insert(KeyRef key, Optional~ValueRef~ value)
        +find(KeyRef key)
    }
    
    class RYWIterator {
        -SnapshotCache* cache
        -WriteMap* writes
        +is_kv()
        +is_empty_range()
        +is_unreadable()
        +kv(Arena& arena)
    }
    
    ReadYourWritesTransaction *-- WriteMap
    ReadYourWritesTransaction *-- SnapshotCache
    RYWIterator --> SnapshotCache
    RYWIterator --> WriteMap
```

Sources: [fdbclient/ReadYourWrites.actor.cpp:32-138](), [fdbclient/include/fdbclient/ReadYourWrites.h:1-50]()

## Read Operation Flow

When a client reads a key, the `RYWImpl::read` method coordinates between the local `WriteMap`, the `SnapshotCache`, and the underlying database transaction.

### Get Value Flow

```mermaid
sequenceDiagram
    participant Client
    participant RYW as "ReadYourWritesTransaction"
    participant RYWImpl as "RYWImpl"
    participant RYWIter as "RYWIterator"
    participant WriteMap
    participant SnapshotCache
    participant NativeAPI as "Transaction"
    
    Client->>RYW: get(key, snapshot)
    RYW->>RYWImpl: read(this, GetValueReq, iterator)
    RYWImpl->>RYWIter: skip(key)
    
    alt Key exists in WriteMap (is_kv)
        RYWIter-->>RYWImpl: Return local value
        RYWImpl-->>RYW: Return value
    else Key in empty range (is_empty_range)
        RYWIter-->>RYWImpl: Return Optional::None
        RYWImpl-->>RYW: Return empty
    else Key not in cache
        RYWImpl->>NativeAPI: get(key, Snapshot::True)
        NativeAPI-->>RYWImpl: Return committed value
        RYWImpl->>SnapshotCache: insert(key, value)
        RYWImpl->>RYWIter: skip(key) again
        RYWIter-->>RYWImpl: Return merged result
        RYWImpl-->>RYW: Return value
    end
    
    RYW-->>Client: Return value
```

Sources: [fdbclient/ReadYourWrites.actor.cpp:96-138](), [fdbclient/ReadYourWrites.actor.cpp:366-406]()

## Internal Components

### WriteMap and Persistent Trees
The `WriteMap` maintains the uncommitted mutations of the current transaction. It uses a `KeyRangeMap` to track which ranges of keys have been overwritten or cleared. Internally, versioned data structures like `PTree` (Persistent Tree) are often used to manage these maps efficiently across transaction resets or refreshes. `PTree` provides $O(1)$ space node insertion by using a third pointer for newer versions of a node.

Sources: [fdbclient/include/fdbclient/VersionedMap.h:79-100](), [fdbclient/include/fdbclient/VersionedMap.h:185-211]()

### SnapshotCache
The `SnapshotCache` stores the results of previous reads performed within the transaction. This prevents redundant network calls to storage servers if the same key is read multiple times. When a read is performed against the database, the result is inserted into the `SnapshotCache` using `insert(key, value)`.

Sources: [fdbclient/ReadYourWrites.actor.cpp:114-124]()

### RYWIterator and Merge Logic
The `RYWIterator` is the core engine for merging committed data with uncommitted local writes. It can identify several states for a key range:
*   `is_kv()`: The range contains a specific key-value pair (from a `set` or a cached read).
*   `is_empty_range()`: The range is known to be empty (due to a `clear` or a cached "not found" result).
*   `is_unreadable()`: The range contains a `Versionstamp` mutation that makes the value unknown until commit.
*   `is_unknown_range()`: The data for this range is not in the local cache and requires a database read.

Sources: [fdbclient/ReadYourWrites.actor.cpp:34-56](), [fdbclient/ReadYourWrites.actor.cpp:102-138]()

## Transaction Options and Behavioral Control

Read-your-writes behavior can be modified via `TransactionOptions`. These options are defined in the `fdb.options` file and generated into various language bindings.

| Option | Code | Description |
| :--- | :--- | :--- |
| `READ_YOUR_WRITES_DISABLE` | 30 | Disables RYW; reads will not see local writes. |
| `SNAPSHOT_RYW_ENABLE` | 26 | Enables RYW for snapshot reads (usually disabled for snapshot). |
| `BYPASS_UNREADABLE` | 700 | Allows reading keys that have pending versionstamp mutations. |

Sources: [fdbclient/vexillographer/fdb.options:504-508](), [fdbclient/vexillographer/fdb.options:512-516](), [fdbclient/ReadYourWrites.actor.cpp:99-101]()

## Commit and Conflict Detection

During `commit()`, the `ReadYourWritesTransaction` extracts all mutations from the `WriteMap` and conflict ranges from the read history. These are passed to the `CommitProxy` and then to the `Resolver`.

```mermaid
sequenceDiagram
    participant RYW as "ReadYourWritesTransaction"
    participant Native as "Transaction (NativeAPI)"
    participant CP as "CommitProxy"
    participant Res as "Resolver"
    
    RYW->>RYW: commitSpecialKeys() (if any)
    RYW->>Native: commit(mutations, read_conflict_ranges)
    Native->>CP: commitTransactionRequest
    CP->>Res: resolve(read_version, read_ranges, write_ranges)
    Res-->>CP: Conflict result
    CP-->>Native: Commit success/fail
    Native-->>RYW: Future<Void> ready
```

Sources: [fdbclient/NativeAPI.actor.cpp:144-148](), [fdbclient/ReadYourWrites.actor.cpp:177-186]()

---

# Page: Special Key Space

# Special Key Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/api-general.rst](documentation/sphinx/source/api-general.rst)
- [documentation/sphinx/source/api-reference.rst](documentation/sphinx/source/api-reference.rst)
- [documentation/sphinx/source/api-version-upgrade-guide.rst](documentation/sphinx/source/api-version-upgrade-guide.rst)
- [documentation/sphinx/source/getting-started-linux.rst](documentation/sphinx/source/getting-started-linux.rst)
- [documentation/sphinx/source/getting-started-mac.rst](documentation/sphinx/source/getting-started-mac.rst)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [documentation/sphinx/source/special-keys.rst](documentation/sphinx/source/special-keys.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)

</details>



Special Key Space is a mechanism in FoundationDB that provides access to system configuration, management interfaces, and internal state through a virtual key-value API. It creates a unified interface for accessing system functionality using the same transaction primitives used for normal data operations, but with special key prefixes (typically starting with `\xff\xff/`).

## Overview

Special Key Space provides a structured way to expose system information and management capabilities through the familiar key-value store interface. Unlike normal key-value pairs stored in the database, Special Key Space entries represent virtual data that is dynamically generated or mapped to system functionality.

```mermaid
flowchart TB
    subgraph "Client Application"
        Client["Client Code"]
    end
    
    subgraph "Transaction Layer"
        RYW["ReadYourWritesTransaction"]
        SKS["SpecialKeySpace"]
        NativeAPI["NativeAPI"]
    end
    
    subgraph "Special Key Space Modules"
        Module1["TRANSACTION"]
        Module2["MANAGEMENT"]
        Module3["CONFIGURATION"]
        Module4["STATUSJSON"]
        Module5["METRICS"]
        ModuleN["..."]
    end

    Client -->|"tx.get('\xff\xff/status/json')"| RYW
    RYW -->|"route request"| SKS
    SKS -->|"delegate to module"| Module1
    SKS -->|"delegate to module"| Module2
    SKS -->|"delegate to module"| Module3
    SKS -->|"delegate to module"| Module4
    SKS -->|"delegate to module"| Module5
    SKS -->|"delegate to module"| ModuleN
    RYW -->|"normal keys"| NativeAPI
```

*Architecture of Special Key Space*

Sources: [documentation/sphinx/source/special-keys.rst:7-35](), [fdbclient/SystemData.cpp:36-36]()

## Key Prefixes and Hierarchy

FoundationDB divides the total key space into three primary regions defined by their byte prefixes.

| Range Name | Prefix Range | Purpose |
| :--- | :--- | :--- |
| **Normal Keys** | `""` to `\xff` | User data stored on Storage Servers. [fdbclient/SystemData.cpp:31-31]() |
| **System Keys** | `\xff` to `\xff\xff` | Cluster metadata (e.g., shard locations, configuration). [fdbclient/SystemData.cpp:32-32]() |
| **Special Keys** | `\xff\xff` to `\xff\xff\xff` | Materialized management and monitoring keys. [fdbclient/SystemData.cpp:36-36]() |

### System Keys (`\xff`)
System keys are persisted in the database and used by the cluster for coordination.
- **Key Servers**: `\xff/keyServers/` contains the mapping of key ranges to storage server teams. [fdbclient/include/fdbclient/SystemData.h:93-101]()
- **Configuration**: Database configuration is stored under `\xff/conf/`. [fdbclient/DatabaseConfiguration.cpp:106-113]()
- **Server Tags**: `\xff/serverTag/` maps server UIDs to tags used by the TLogs. [fdbclient/SystemData.cpp:75-98]()

### Special Keys (`\xff\xff`)
Special keys are **materialized** when read. They are not stored on disk like normal keys; instead, the client library or server roles generate the values dynamically. [documentation/sphinx/source/special-keys.rst:7-8]()

```mermaid
graph LR
    Root["Special Keys Root\n\xff\xff/"] --> TXN["TRANSACTION\n\xff\xff/transaction/"]
    Root --> WORKER["WORKERINTERFACE\n\xff\xff/worker_interfaces/"]
    Root --> STATUS["STATUSJSON\n\xff\xff/status/json"]
    Root --> CLUSTER["CLUSTERFILEPATH\n\xff\xff/cluster_file_path"]
    Root --> METRICS["METRICS\n\xff\xff/metrics/"]
    Root --> CLUSTERID["CLUSTERID\n\xff\xff/clusterId"]
```

*Special Key Space Module Structure*

Sources: [documentation/sphinx/source/special-keys.rst:20-35]()

## Modules and Functionality

### 1. Transaction Module (`\xff\xff/transaction/`)
Exposes in-memory state of the current transaction. Reads from this module typically do not require an RPC. [documentation/sphinx/source/special-keys.rst:39-40]()
- `read_conflict_range/`: Canonical representation of keys used for read conflict detection. [documentation/sphinx/source/special-keys.rst:78-78]()
- `write_conflict_range/`: Keys used for write conflict detection. [documentation/sphinx/source/special-keys.rst:79-79]()
- `conflicting_keys/`: If a transaction conflicts, this returns the subset of the read conflict range that caused the abort. [documentation/sphinx/source/special-keys.rst:80-80]()

### 2. Metrics Module (`\xff\xff/metrics/`)
Provides non-transactional cluster health and performance data. [documentation/sphinx/source/special-keys.rst:92-92]()
- `data_distribution_stats/`: Returns estimates like `shard_bytes` for specific key ranges. [documentation/sphinx/source/special-keys.rst:94-107]()
- `health/`: Provides health metrics suitable for application-level throttling, including `storage_durability_lag` and `storage_queue`. [documentation/sphinx/source/special-keys.rst:109-117]()

### 3. Status Module (`\xff\xff/status/json`)
Returns a complete JSON object describing the cluster state. This is the same data used by `fdbcli`'s `status json` command. [documentation/sphinx/source/mr-status.rst:23-26]()
- **Schema**: The JSON follows a defined schema including `cluster.processes`, `cluster.data.durability_lag`, and `cluster.storage_wiggler`. [fdbclient/Schemas.cpp:24-65](), [documentation/sphinx/source/mr-status-json-schemas.rst.inc:5-39]()

## Implementation Architecture

The Special Key Space is integrated into the client-side transaction logic, specifically within the `ReadYourWritesTransaction` flow.

```mermaid
classDiagram
    class SpecialKeySpace {
        <<Singleton>>
        -Map modules
        +get(Key)
        +getRange(KeyRange)
    }
    class ReadYourWritesTransaction {
        +get(Key)
        +getRange(KeyRange)
    }
    class StatusModule {
        +get()
    }
    class TransactionModule {
        +getReadConflictRanges()
    }

    ReadYourWritesTransaction --> SpecialKeySpace : Routes \xff\xff keys
    SpecialKeySpace --> StatusModule : Dispatches to
    SpecialKeySpace --> TransactionModule : Dispatches to
```

Sources: [documentation/sphinx/source/special-keys.rst:7-18](), [fdbclient/SystemData.cpp:36-36]()

### Data Flow for a Special Key Read
1. **Request**: Client calls `tr.get("\xff\xff/status/json")`.
2. **Routing**: `ReadYourWritesTransaction` detects the `\xff\xff` prefix.
3. **Dispatch**: The request is passed to the `SpecialKeySpace` handler.
4. **Materialization**: 
   - For `status/json`, the client may issue RPCs to the Cluster Controller. [documentation/sphinx/source/mr-status.rst:68-80]()
   - For `transaction/read_conflict_range/`, the client reads from its local `conflictRange` map. [documentation/sphinx/source/special-keys.rst:68-71]()
5. **Response**: The materialized value is returned as a standard `Future<Optional<Value>>`.

## Error Handling
Special keys introduce specific error semantics to prevent accidental misuse:
- **`special_keys_no_module_found`**: Thrown if a read range does not correspond to a registered module (e.g., a typo). [documentation/sphinx/source/special-keys.rst:14-15]()
- **`special_keys_cross_module_read`**: Thrown if a single range read spans multiple modules (e.g., reading from `/transaction/` to `/metrics/`). [documentation/sphinx/source/special-keys.rst:16-17]()
- **Relaxation**: These restrictions can be bypassed by setting the `special_key_space_relaxed` transaction option. [documentation/sphinx/source/special-keys.rst:18-18]()

Sources: [documentation/sphinx/source/special-keys.rst:10-19]()

---

# Page: C API and Bindings

# C API and Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/CMakeLists.txt](bindings/c/CMakeLists.txt)
- [bindings/c/fdb_c.cpp](bindings/c/fdb_c.cpp)
- [bindings/c/foundationdb/fdb_c.h](bindings/c/foundationdb/fdb_c.h)
- [bindings/c/test/apitester/TesterApiWorkload.cpp](bindings/c/test/apitester/TesterApiWorkload.cpp)
- [bindings/c/test/apitester/TesterApiWorkload.h](bindings/c/test/apitester/TesterApiWorkload.h)
- [bindings/c/test/apitester/TesterCancelTransactionWorkload.cpp](bindings/c/test/apitester/TesterCancelTransactionWorkload.cpp)
- [bindings/c/test/apitester/TesterCorrectnessWorkload.cpp](bindings/c/test/apitester/TesterCorrectnessWorkload.cpp)
- [bindings/c/test/apitester/TesterOptions.h](bindings/c/test/apitester/TesterOptions.h)
- [bindings/c/test/apitester/TesterScheduler.cpp](bindings/c/test/apitester/TesterScheduler.cpp)
- [bindings/c/test/apitester/TesterScheduler.h](bindings/c/test/apitester/TesterScheduler.h)
- [bindings/c/test/apitester/TesterTestSpec.cpp](bindings/c/test/apitester/TesterTestSpec.cpp)
- [bindings/c/test/apitester/TesterTestSpec.h](bindings/c/test/apitester/TesterTestSpec.h)
- [bindings/c/test/apitester/TesterTransactionExecutor.cpp](bindings/c/test/apitester/TesterTransactionExecutor.cpp)
- [bindings/c/test/apitester/TesterTransactionExecutor.h](bindings/c/test/apitester/TesterTransactionExecutor.h)
- [bindings/c/test/apitester/TesterWorkload.cpp](bindings/c/test/apitester/TesterWorkload.cpp)
- [bindings/c/test/apitester/TesterWorkload.h](bindings/c/test/apitester/TesterWorkload.h)
- [bindings/c/test/apitester/fdb_c_api_tester.cpp](bindings/c/test/apitester/fdb_c_api_tester.cpp)
- [bindings/c/test/apitester/run_c_api_tests.py](bindings/c/test/apitester/run_c_api_tests.py)
- [bindings/c/test/client_config_tester.cpp](bindings/c/test/client_config_tester.cpp)
- [bindings/c/test/fdb_c_client_config_tests.py](bindings/c/test/fdb_c_client_config_tests.py)
- [bindings/c/test/fdb_c_shim_tests.py](bindings/c/test/fdb_c_shim_tests.py)
- [bindings/c/test/unit/fdb_api.cpp](bindings/c/test/unit/fdb_api.cpp)
- [bindings/c/test/unit/fdb_api.hpp](bindings/c/test/unit/fdb_api.hpp)
- [bindings/c/test/unit/unit_tests.cpp](bindings/c/test/unit/unit_tests.cpp)
- [contrib/ctest_to_joshua.py](contrib/ctest_to_joshua.py)
- [fdbclient/ThreadSafeTransaction.cpp](fdbclient/ThreadSafeTransaction.cpp)
- [flow/ApiVersion.h.cmake](flow/ApiVersion.h.cmake)
- [flow/ApiVersions.cmake](flow/ApiVersions.cmake)

</details>



This page documents the FoundationDB C API, which provides a foundational interface for applications to interact with FoundationDB. The C API serves as the basis for most language bindings and provides the core functionality to interact with a FoundationDB cluster. For higher-level client interfaces, see [Native API](2.1).

## Overview

The C API is designed with several key characteristics:

- **Thread-safe**: Operations can be performed concurrently from multiple threads.
- **Version-compatible**: Applications can work with different versions of the FoundationDB server through the Multi-Version Client (MVC).
- **Asynchronous**: Operations return `FDBFuture` objects that can be waited on or used with callbacks.

```mermaid
graph TD
    Client["Client Applications"] -->|"Uses"| CAPI["C API (fdb_c.h)"]
    CAPI -->|"Implements"| MVC["Multi-Version Client (MultiVersionApi)"]
    MVC -->|"Uses"| TSA["Thread-Safe API (ThreadSafeDatabase)"]
    TSA -->|"Connects to"| FDB["FoundationDB Cluster"]
```

Sources: [bindings/c/foundationdb/fdb_c.h:1-20]() , [bindings/c/fdb_c.cpp:55-58]()

## Core Components

The C API exposes several opaque handles that map to internal C++ implementations:

```mermaid
graph TD
    subgraph "C API Opaque Handles"
        FDBDatabase["FDBDatabase*"]
        FDBTransaction["FDBTransaction*"]
        FDBFuture["FDBFuture*"]
        FDBResult["FDBResult*"]
    end

    subgraph "Internal C++ Entities"
        IDatabase["IDatabase"]
        ITransaction["ITransaction"]
        TSAVB["ThreadSingleAssignmentVarBase"]
    end

    FDBDatabase -->|"maps to"| IDatabase
    FDBTransaction -->|"maps to"| ITransaction
    FDBFuture -->|"maps to"| TSAVB
    FDBResult -->|"maps to"| TSAVB
```

- **FDBDatabase**: Represents a connection to a FoundationDB cluster. Mapped to `IDatabase` [bindings/c/fdb_c.cpp:42-48]().
- **FDBTransaction**: Represents a transaction. Mapped to `ITransaction` [bindings/c/fdb_c.cpp:43-49]().
- **FDBFuture / FDBResult**: Represent asynchronous results. Mapped to `ThreadSingleAssignmentVarBase` [bindings/c/fdb_c.cpp:40-45]().

Sources: [bindings/c/fdb_c.cpp:35-50](), [bindings/c/foundationdb/fdb_c.h:46-525]()

## Multi-Version Client Design

The Multi-Version Client (MVC) allows an application to load and use multiple versions of the FoundationDB client library simultaneously. This is critical for zero-downtime upgrades.

The MVC architecture uses a shim layer that dynamically loads client libraries. The entry point is the `MultiVersionApi` class [bindings/c/fdb_c.cpp:58]().

```mermaid
graph TD
    API["fdb_c.cpp"] -->|"API macro"| MVApi["MultiVersionApi::api"]
    MVApi -->|"manages"| Libs["External Client Libraries"]
    Libs -->|"DL Classes"| DLTransaction["DLTransaction"]
    DLTransaction -->|"forwards to"| Native["Native Client Library (.so/.dll)"]
```

Sources: [bindings/c/fdb_c.cpp:55-58](), [bindings/c/CMakeLists.txt:44-60]()

## Thread Safety Implementation

Thread safety is achieved via the `ThreadSafeTransaction` and `ThreadSafeDatabase` layers. Because the core FoundationDB client (Net2) is single-threaded, the C API must marshal calls from arbitrary application threads onto the "Main Thread" (the network thread).

### Marshalling Flow
The `ThreadSafeDatabase` and `ThreadSafeTransaction` classes wrap a `DatabaseContext` and `ReadYourWritesTransaction` respectively. They use `onMainThreadVoid` or `onMainThread` to execute logic on the network thread.

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant TST as "ThreadSafeTransaction"
    participant Main as "Main Network Thread"
    participant RYW as "ReadYourWritesTransaction"

    App->>TST: fdb_transaction_get()
    TST->>Main: onMainThread([RYW](){ return RYW->get(); })
    Main->>RYW: Execute native get()
    RYW-->>Main: Future<Optional<Value>>
    Main-->>TST: ThreadFuture<Value>
    TST-->>App: FDBFuture*
```

Sources: [fdbclient/ThreadSafeTransaction.cpp:36-55](), [fdbclient/ThreadSafeTransaction.cpp:167-185]()

## Key Data Structures

The C API defines structures with specific memory layouts to ensure compatibility with the underlying C++ `Ref` types.

| Structure | C++ Equivalent | Description |
|-----------|----------------|-------------|
| `FDBKey` | `KeyRef` | Byte string key [bindings/c/foundationdb/fdb_c.h:104-107]() |
| `FDBKeyValue` | `KeyValueRef` | Pair of byte strings [bindings/c/foundationdb/fdb_c.h:109-114]() |
| `FDBKeySelector` | `KeySelectorRef` | Key with offset and `orEqual` flag [bindings/c/foundationdb/fdb_c.h:127-132]() |
| `FDBMappedKeyValue` | `MappedKeyValueRef` | Used for `get_mapped_range` [bindings/c/foundationdb/fdb_c.h:171-178]() |

Sources: [bindings/c/foundationdb/fdb_c.h:104-186](), [bindings/c/fdb_c.cpp:60-66]()

## C++ Wrapper (`fdb::`)

The codebase includes a header-only C++ wrapper in `fdb_api.hpp` that provides RAII management for C API handles.

### Class Hierarchy
- **`fdb::Future`**: Base class calling `fdb_future_destroy` in destructor [bindings/c/test/unit/fdb_api.cpp:29-31]().
- **`fdb::Transaction`**: Wraps `FDBTransaction*`, providing methods like `get`, `set`, and `commit` [bindings/c/test/unit/fdb_api.hpp:219-350]().
- **`fdb::Database`**: Wraps `FDBDatabase*` [bindings/c/test/unit/fdb_api.hpp:204-217]().

```mermaid
graph BT
    ValueFuture["fdb::ValueFuture"] --> Future["fdb::Future"]
    KeyFuture["fdb::KeyFuture"] --> Future
    Int64Future["fdb::Int64Future"] --> Future
    EmptyFuture["fdb::EmptyFuture"] --> Future
```

Sources: [bindings/c/test/unit/fdb_api.hpp:48-180](), [bindings/c/test/unit/fdb_api.cpp:29-106]()

## Error Handling and Predicates

Errors are returned as `fdb_error_t` (integers). The API provides predicates to determine if an error is retryable.

- `fdb_get_error(code)`: Returns the error string [bindings/c/fdb_c.cpp:70-72]().
- `fdb_error_predicate(predicate, code)`: Checks categories like `RETRYABLE`, `MAYBE_COMMITTED`, or `RETRYABLE_NOT_COMMITTED` [bindings/c/fdb_c.cpp:74-92]().

Sources: [bindings/c/fdb_c.cpp:70-92](), [bindings/c/test/unit/unit_tests.cpp:52-57]()

## Build System and Code Generation

The C API uses a complex build process involving assembly generation to handle the multi-version shim.

1. **`generate_asm.py`**: Generates `fdb_c.g.S` (or `.asm` on Windows) which contains the entry points for the shim [bindings/c/CMakeLists.txt:31-37]().
2. **Vexillographer**: Compiles options metadata into `fdb_c_options.g.h` [bindings/c/CMakeLists.txt:41-42]().
3. **Symbolify**: On macOS, generates an exported symbols list to restrict the shared library interface [bindings/c/CMakeLists.txt:82-91]().

Sources: [bindings/c/CMakeLists.txt:1-100]()

## Testing Infrastructure

The C API is validated through several test suites:

- **Unit Tests**: C++ tests using `doctest` that exercise the `fdb::` wrapper and raw C functions [bindings/c/test/unit/unit_tests.cpp:21-43]().
- **API Tester**: A stress-testing framework (`fdb_c_api_tester`) that runs concurrent workloads to verify correctness and conflict handling [bindings/c/test/apitester/fdb_c_api_tester.cpp:21-35]().
- **Mako**: A benchmark tool specifically for the C API [bindings/c/CMakeLists.txt:112-129]().

### API Tester Components
- `TesterTransactionExecutor`: Manages the lifecycle of transactions and database connections during tests [bindings/c/test/apitester/TesterTransactionExecutor.cpp:72-100]().
- `ApiWorkload`: Base class for specific test scenarios (e.g., `ApiCorrectnessWorkload`) [bindings/c/test/apitester/TesterCorrectnessWorkload.cpp:28-30]().

Sources: [bindings/c/test/apitester/TesterTransactionExecutor.h:113-121](), [bindings/c/test/apitester/TesterWorkload.h:1-20]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/bindingtester/__init__.py](bindings/bindingtester/__init__.py)
- [bindings/bindingtester/bindingtester.py](bindings/bindingtester/bindingtester.py)
- [bindings/bindingtester/known_testers.py](bindings/bindingtester/known_testers.py)
- [bindings/bindingtester/run_binding_tester.sh](bindings/bindingtester/run_binding_tester.sh)
- [bindings/bindingtester/run_tester_loop.sh](bindings/bindingtester/run_tester_loop.sh)
- [bindings/bindingtester/spec/bindingApiTester.md](bindings/bindingtester/spec/bindingApiTester.md)
- [bindings/bindingtester/spec/directoryLayerTester.md](bindings/bindingtester/spec/directoryLayerTester.md)
- [bindings/bindingtester/tests/__init__.py](bindings/bindingtester/tests/__init__.py)
- [bindings/bindingtester/tests/api.py](bindings/bindingtester/tests/api.py)
- [bindings/bindingtester/tests/directory.py](bindings/bindingtester/tests/directory.py)
- [bindings/bindingtester/tests/directory_hca.py](bindings/bindingtester/tests/directory_hca.py)
- [bindings/bindingtester/tests/directory_state_tree.py](bindings/bindingtester/tests/directory_state_tree.py)
- [bindings/bindingtester/tests/directory_util.py](bindings/bindingtester/tests/directory_util.py)
- [bindings/bindingtester/tests/scripted.py](bindings/bindingtester/tests/scripted.py)
- [bindings/bindingtester/tests/test_util.py](bindings/bindingtester/tests/test_util.py)
- [bindings/bindingtester/tests/tuple.py](bindings/bindingtester/tests/tuple.py)
- [bindings/bindingtester/util.py](bindings/bindingtester/util.py)
- [bindings/c/generate_asm.py](bindings/c/generate_asm.py)
- [bindings/c/test/txn_size_test.c](bindings/c/test/txn_size_test.c)
- [bindings/c/test/unit/unit_tests_version_510.cpp](bindings/c/test/unit/unit_tests_version_510.cpp)
- [bindings/flow/CMakeLists.txt](bindings/flow/CMakeLists.txt)
- [bindings/flow/HighContentionAllocator.cpp](bindings/flow/HighContentionAllocator.cpp)
- [bindings/flow/Node.cpp](bindings/flow/Node.cpp)
- [bindings/flow/Tuple.cpp](bindings/flow/Tuple.cpp)
- [bindings/flow/Tuple.h](bindings/flow/Tuple.h)
- [bindings/flow/fdb_flow.h](bindings/flow/fdb_flow.h)
- [bindings/flow/tester/CMakeLists.txt](bindings/flow/tester/CMakeLists.txt)
- [bindings/go/README.md](bindings/go/README.md)
- [bindings/go/go.mod](bindings/go/go.mod)
- [bindings/go/src/_stacktester/directory.go](bindings/go/src/_stacktester/directory.go)
- [bindings/go/src/_stacktester/stacktester.go](bindings/go/src/_stacktester/stacktester.go)
- [bindings/go/src/fdb/cluster.go](bindings/go/src/fdb/cluster.go)
- [bindings/go/src/fdb/database.go](bindings/go/src/fdb/database.go)
- [bindings/go/src/fdb/directory/allocator.go](bindings/go/src/fdb/directory/allocator.go)
- [bindings/go/src/fdb/directory/directory.go](bindings/go/src/fdb/directory/directory.go)
- [bindings/go/src/fdb/directory/node.go](bindings/go/src/fdb/directory/node.go)
- [bindings/go/src/fdb/fdb.go](bindings/go/src/fdb/fdb.go)
- [bindings/go/src/fdb/fdb_test.go](bindings/go/src/fdb/fdb_test.go)
- [bindings/go/src/fdb/futures.go](bindings/go/src/fdb/futures.go)
- [bindings/go/src/fdb/range.go](bindings/go/src/fdb/range.go)
- [bindings/go/src/fdb/snapshot.go](bindings/go/src/fdb/snapshot.go)
- [bindings/go/src/fdb/subspace/subspace.go](bindings/go/src/fdb/subspace/subspace.go)
- [bindings/go/src/fdb/subspace/subspace_test.go](bindings/go/src/fdb/subspace/subspace_test.go)
- [bindings/go/src/fdb/transaction.go](bindings/go/src/fdb/transaction.go)
- [bindings/go/src/fdb/tuple/testdata/tuples.golden](bindings/go/src/fdb/tuple/testdata/tuples.golden)
- [bindings/go/src/fdb/tuple/tuple.go](bindings/go/src/fdb/tuple/tuple.go)
- [bindings/go/src/fdb/tuple/tuple_test.go](bindings/go/src/fdb/tuple/tuple_test.go)
- [bindings/java/CMakeLists.txt](bindings/java/CMakeLists.txt)
- [bindings/java/README.md](bindings/java/README.md)
- [bindings/java/fdbJNI.cpp](bindings/java/fdbJNI.cpp)
- [bindings/java/src/main/com/apple/foundationdb/Database.java](bindings/java/src/main/com/apple/foundationdb/Database.java)
- [bindings/java/src/main/com/apple/foundationdb/FDB.java](bindings/java/src/main/com/apple/foundationdb/FDB.java)
- [bindings/java/src/main/com/apple/foundationdb/FDBDatabase.java](bindings/java/src/main/com/apple/foundationdb/FDBDatabase.java)
- [bindings/java/src/main/com/apple/foundationdb/JNIUtil.java](bindings/java/src/main/com/apple/foundationdb/JNIUtil.java)
- [bindings/java/src/main/com/apple/foundationdb/KeySelector.java](bindings/java/src/main/com/apple/foundationdb/KeySelector.java)
- [bindings/java/src/main/com/apple/foundationdb/Transaction.java](bindings/java/src/main/com/apple/foundationdb/Transaction.java)
- [bindings/java/src/main/com/apple/foundationdb/directory/DirectoryLayer.java](bindings/java/src/main/com/apple/foundationdb/directory/DirectoryLayer.java)
- [bindings/java/src/main/com/apple/foundationdb/directory/DirectoryPartition.java](bindings/java/src/main/com/apple/foundationdb/directory/DirectoryPartition.java)
- [bindings/java/src/main/com/apple/foundationdb/directory/package-info.java](bindings/java/src/main/com/apple/foundationdb/directory/package-info.java)
- [bindings/java/src/main/com/apple/foundationdb/package-info.java](bindings/java/src/main/com/apple/foundationdb/package-info.java)
- [bindings/java/src/main/com/apple/foundationdb/subspace/Subspace.java](bindings/java/src/main/com/apple/foundationdb/subspace/Subspace.java)
- [bindings/java/src/main/com/apple/foundationdb/subspace/package-info.java](bindings/java/src/main/com/apple/foundationdb/subspace/package-info.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/IterableComparator.java](bindings/java/src/main/com/apple/foundationdb/tuple/IterableComparator.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/StringUtil.java](bindings/java/src/main/com/apple/foundationdb/tuple/StringUtil.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/Tuple.java](bindings/java/src/main/com/apple/foundationdb/tuple/Tuple.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java](bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java](bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/package-info.java](bindings/java/src/main/com/apple/foundationdb/tuple/package-info.java)
- [bindings/java/src/main/overview.html.in](bindings/java/src/main/overview.html.in)
- [bindings/java/src/test/com/apple/foundationdb/test/AsyncStackTester.java](bindings/java/src/test/com/apple/foundationdb/test/AsyncStackTester.java)
- [bindings/java/src/test/com/apple/foundationdb/test/Context.java](bindings/java/src/test/com/apple/foundationdb/test/Context.java)
- [bindings/java/src/test/com/apple/foundationdb/test/Example.java](bindings/java/src/test/com/apple/foundationdb/test/Example.java)
- [bindings/java/src/test/com/apple/foundationdb/test/StackOperation.java](bindings/java/src/test/com/apple/foundationdb/test/StackOperation.java)
- [bindings/java/src/test/com/apple/foundationdb/test/StackTester.java](bindings/java/src/test/com/apple/foundationdb/test/StackTester.java)
- [bindings/java/src/test/com/apple/foundationdb/test/TuplePerformanceTest.java](bindings/java/src/test/com/apple/foundationdb/test/TuplePerformanceTest.java)
- [bindings/python/CMakeLists.txt](bindings/python/CMakeLists.txt)
- [bindings/python/fdb/__init__.py](bindings/python/fdb/__init__.py)
- [bindings/python/fdb/impl.py](bindings/python/fdb/impl.py)
- [bindings/python/fdb/locality.py](bindings/python/fdb/locality.py)
- [bindings/python/fdb/subspace_impl.py](bindings/python/fdb/subspace_impl.py)
- [bindings/python/fdb/tuple.py](bindings/python/fdb/tuple.py)
- [bindings/python/tests/size_limit_tests.py](bindings/python/tests/size_limit_tests.py)
- [bindings/python/tests/tester.py](bindings/python/tests/tester.py)
- [bindings/ruby/CMakeLists.txt](bindings/ruby/CMakeLists.txt)
- [bindings/ruby/lib/fdb.rb](bindings/ruby/lib/fdb.rb)
- [bindings/ruby/lib/fdbimpl.rb](bindings/ruby/lib/fdbimpl.rb)
- [bindings/ruby/tests/directory_extension.rb](bindings/ruby/tests/directory_extension.rb)
- [bindings/ruby/tests/tester.rb](bindings/ruby/tests/tester.rb)
- [design/special-key-space.md](design/special-key-space.md)
- [design/tuple.md](design/tuple.md)
- [fdbclient/Tuple.cpp](fdbclient/Tuple.cpp)
- [fdbclient/include/fdbclient/Tuple.h](fdbclient/include/fdbclient/Tuple.h)
- [packaging/msi/CMakeLists.txt](packaging/msi/CMakeLists.txt)
- [versions.target.cmake](versions.target.cmake)

</details>



The FoundationDB language bindings provide high-level, idiomatic interfaces for Python, Java, Go, and Ruby. These bindings wrap the native C API (`fdb_c`) to provide access to the core database features while implementing common "Layer" logic—such as Tuple encoding and Directory management—directly in the target language for performance and consistency.

## Architecture and Data Flow

FoundationDB bindings follow a tiered architecture. The top level provides language-specific abstractions (e.g., `Transactor` in Go, `@transactional` decorators in Python), which call into a middle layer of JNI (Java), Cgo (Go), or Ctypes (Python). These eventually invoke the FoundationDB C API.

### Cross-Language Execution Flow

The following diagram illustrates how a high-level operation (like `set`) flows from a language binding down to the native C library.

**Diagram: Binding to C API Interaction**
```mermaid
graph TD
    subgraph "Language Space"
        PY["Python: fdb.impl.Transaction.set()"]
        JAVA["Java: FDBTransaction.set()"]
        GO["Go: fdb.Transaction.Set()"]
    end

    subgraph "Bridge Layer"
        CTYPES["Python: ctypes.CDLL"]
        JNI["Java: fdbJNI.cpp"]
        CGO["Go: Cgo / fdb.go"]
    end

    subgraph "Native C Space"
        C_API["fdb_c.h: fdb_transaction_set()"]
    end

    PY --> CTYPES
    JAVA --> JNI
    GO --> CGO

    CTYPES --> C_API
    JNI --> C_API
    CGO --> C_API
```
Sources: [bindings/python/fdb/impl.py:163-164](), [bindings/java/fdbJNI.cpp:38-41](), [bindings/go/src/fdb/transaction.go:25-27]()

## Implementation Details

### Python Binding
The Python binding utilizes `ctypes` to interface with `libfdb_c`. It features a `transactional` decorator that handles retry logic automatically by catching `FDBError` and calling `on_error`.

*   **Key Class**: `fdb.impl.Transaction` [bindings/python/fdb/impl.py:164-164]()
*   **Retry Logic**: The `transactional` decorator wraps functions to create transactions and manage commits [bindings/python/fdb/impl.py:219-257]().
*   **Options**: Options for Network, Database, and Transaction are dynamically generated from the `fdboptions` metadata [bindings/python/fdb/impl.py:125-153]().

### Java Binding
The Java binding uses JNI to bridge the JVM and the C library. It provides both synchronous and asynchronous APIs, leveraging `CompletableFuture` for non-blocking operations.

*   **Native Bridge**: `fdbJNI.cpp` handles the mapping of Java objects to `FDBFuture`, `FDBDatabase`, and `FDBTransaction` pointers [bindings/java/fdbJNI.cpp:25-36]().
*   **Callback Handling**: `Future_registerCallback` in `NativeFuture.java` allows Java `Runnable` objects to be triggered when a native `FDBFuture` completes [bindings/java/fdbJNI.cpp:182-192]().
*   **Source Structure**: Core classes include `FDB`, `FDBDatabase`, and `FDBTransaction` [bindings/java/CMakeLists.txt:33-35]().

### Go Binding
The Go binding uses Cgo. It introduces the `Transactor` and `ReadTransactor` interfaces to allow code to be generic over `Database` and `Transaction` objects.

*   **Concurrency**: Go handles FoundationDB's network thread by ensuring `APIVersion` is set before starting the network loop [bindings/go/src/fdb/fdb.go:131-167]().
*   **Memory Management**: `runtime.SetFinalizer` is used on transaction objects to ensure `fdb_transaction_destroy` is called when the Go object is garbage collected [bindings/go/src/fdb/database.go:102-106]().
*   **Interfaces**: `Transactor` interface allows for composition of transactional functions [bindings/go/src/fdb/fdb.go:63-72]().

## Tuple and Directory Layers

All bindings implement the **Tuple Layer** and **Directory Layer**. These are critical for cross-language compatibility, ensuring that a Tuple packed in Python can be correctly unpacked in Java.

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Tuple Layer** | A binary format for multi-element keys that maintains sort order. | `fdb/tuple.py`, `tuple/Tuple.java`, `fdb/tuple/tuple.go` |
| **Versionstamp** | A 12-byte unique identifier (10-byte version + 2-byte user version) for ordering. | `Versionstamp.java` [bindings/java/CMakeLists.txt:85-85](), `tuple.go` [bindings/go/src/fdb/tuple/tuple.go:128-131]() |
| **Directory Layer** | Provides a tool to manage hierarchical namespaces. | `DirectoryLayer.java` [bindings/java/CMakeLists.txt:19-19](), `directory_impl.py` [bindings/python/CMakeLists.txt:4-4]() |

Sources: [bindings/go/src/fdb/tuple/tuple.go:23-30](), [bindings/python/fdb/impl.py:38-38]()

## Binding Tester Framework

To ensure all language bindings behave identically, FoundationDB uses a `bindingtester`. This tool generates a sequence of operations (instructions) and executes them across different language "testers."

### Architecture of the Tester

**Diagram: Binding Tester Synchronization**
```mermaid
graph LR
    subgraph "Test Controller"
        BT["bindingtester.py"]
        SPEC["InstructionSet"]
    end

    subgraph "Language Testers"
        PY_T["Python: tester.py"]
        JAVA_T["Java: StackTester.java"]
        GO_T["Go: stacktester.go"]
    end

    BT -- "Writes Ops to DB" --> FDB[("FoundationDB Cluster")]
    PY_T -- "Reads Ops & Executes" --> FDB
    JAVA_T -- "Reads Ops & Executes" --> FDB
    GO_T -- "Reads Ops & Executes" --> FDB
    
    BT -- "Compares Results" --> PY_T
    BT -- "Compares Results" --> JAVA_T
```
Sources: [bindings/bindingtester/bindingtester.py:106-114](), [bindings/python/tests/tester.py:177-185](), [bindings/java/src/test/com/apple/foundationdb/test/StackTester.java:79-81]()

### Key Components
1.  **Instruction Set**: A sequence of operations like `PUSH`, `DUP`, `GET`, `SET`, and `COMMIT` [bindings/python/tests/tester.py:203-230]().
2.  **The Stack**: Each tester maintains a stack to store results of operations (including futures) [bindings/python/tests/tester.py:48-50]().
3.  **Result Verification**: The `bindingtester.py` script compares the stack state and database side-effects across different languages to ensure 100% parity [bindings/bindingtester/bindingtester.py:184-191]().

Sources: [bindings/bindingtester/bindingtester.py:1-40](), [bindings/python/tests/tester.py:1-100](), [bindings/java/src/test/com/apple/foundationdb/test/StackTester.java:1-100]()

---

# Page: Cluster Management

# Cluster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/cluster_health_metric.md](design/cluster_health_metric.md)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbserver/backupworker/include/fdbserver/backupworker/BackupWorkerRangePartitioned.h](fdbserver/backupworker/include/fdbserver/backupworker/BackupWorkerRangePartitioned.h)
- [fdbserver/clustercontroller/ClusterController.actor.cpp](fdbserver/clustercontroller/ClusterController.actor.cpp)
- [fdbserver/clustercontroller/ClusterController.h](fdbserver/clustercontroller/ClusterController.h)
- [fdbserver/clustercontroller/ClusterHealthIFactor.cpp](fdbserver/clustercontroller/ClusterHealthIFactor.cpp)
- [fdbserver/clustercontroller/ClusterHealthIFactor.h](fdbserver/clustercontroller/ClusterHealthIFactor.h)
- [fdbserver/clustercontroller/ClusterHealthMonitor.cpp](fdbserver/clustercontroller/ClusterHealthMonitor.cpp)
- [fdbserver/clustercontroller/ClusterHealthMonitor.h](fdbserver/clustercontroller/ClusterHealthMonitor.h)
- [fdbserver/clustercontroller/ClusterHealthMonitorTesting.cpp](fdbserver/clustercontroller/ClusterHealthMonitorTesting.cpp)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)

</details>



This page describes how FoundationDB manages its cluster, including coordination mechanisms, process registration, role assignment, and health monitoring. This document focuses on the cluster management layer rather than the specific server roles.

## Cluster Management Overview

FoundationDB's cluster management layer is designed to provide high availability and reliability through automated coordination, fault detection, and recovery. The system dynamically assigns roles to processes, monitors health, and handles component failures transparently.

Cluster Management Architecture

```mermaid
graph TD
    subgraph "Cluster_Management"
        CC["ClusterControllerData"]
        DB["ServerDBInfo"]
        CHM["cluster_health::Monitor"]
    end
    
    subgraph "Worker_Processes"
        W1["WorkerInterface"]
        W2["WorkerInterface"]
        W3["WorkerInterface"]
    end
    
    subgraph "Server_Roles"
        M["MasterServer"]
        DD["DataDistributor"]
        RK["Ratekeeper"]
        TL["TLogServer"]
        SS["StorageServer"]
        CP["CommitProxy"]
        GRV["GrvProxy"]
        R["Resolver"]
        CS["ConsistencyScan"]
    end
    
    CC -->|"coordinates"| DB
    CC -->|"runs"| CHM
    CC -->|"monitors"| W1
    CC -->|"monitors"| W2
    CC -->|"monitors"| W3
    
    W1 -->|"can_host"| M
    W1 -->|"can_host"| DD
    W2 -->|"can_host"| TL
    W2 -->|"can_host"| SS
    W3 -->|"can_host"| CP
    W3 -->|"can_host"| GRV
    W3 -->|"can_host"| R
    W3 -->|"can_host"| RK
    W3 -->|"can_host"| CS
```

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:79-113](), [fdbserver/clustercontroller/ClusterController.h:124-147]()

## Cluster Controller

The Cluster Controller (CC) is the central coordination point for the FoundationDB cluster. It is implemented primarily via the `ClusterControllerData` class [fdbserver/clustercontroller/ClusterController.actor.cpp:79-113]().

The CC performs several critical functions:
1. **Worker management**: Tracks all worker processes via the `id_worker` map [fdbserver/clustercontroller/ClusterController.actor.cpp:118-121]().
2. **Role assignment**: Assigns server roles to workers based on their capabilities and `ProcessClass` [fdbserver/clustercontroller/ClusterController.h:38-65]().
3. **Failure detection**: Monitors worker health and initiates recovery when failures occur.
4. **Health Monitoring**: Periodically evaluates cluster factors using the `cluster_health::Monitor` [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:93-105]().

For details, see [Cluster Controller](#3.1).

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:79-154](), [fdbserver/clustercontroller/ClusterHealthMonitor.h:93-105]()

## Worker Processes

Workers are processes that can take on various server roles. When a worker starts, it registers with the CC via a `RegisterWorkerRequest`. The CC tracks these in the `id_worker` map and maintains `WorkerDetails` for each [fdbserver/clustercontroller/ClusterController.h:38-65]().

The CC uses these workers to recruit functional roles. For example, it sets the Ratekeeper and Data Distributor interfaces in the `ServerDBInfo` once they are recruited [fdbserver/clustercontroller/ClusterController.h:161-175]().

For details, see [Worker Processes](#3.2).

Sources: [fdbserver/clustercontroller/ClusterController.h:38-84](), [fdbserver/clustercontroller/ClusterController.h:161-183]()

## Transaction Logs

The Transaction Log (TLog) subsystem ensures mutation durability. The CC monitors TLog health through the `TLogSpaceFactor`, which checks the `QueueDiskBytesAvailable` against `QueueDiskBytesTotal` reported in `TLogMetrics` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:108-129]().

The cluster configuration, managed by `DatabaseConfiguration`, defines parameters like `tLogReplicationFactor` and `tLogPolicy` which dictate how these logs are recruited and distributed [fdbclient/include/fdbclient/DatabaseConfiguration.h:185-194]().

For details, see [Transaction Logs](#3.3).

Sources: [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:108-129](), [fdbclient/include/fdbclient/DatabaseConfiguration.h:185-194]()

## Recovery Process

The recovery process restores the cluster to a functional state after a failure. The CC tracks the progress of recovery via the `RecoveryState` enum, ranging from `INITIALIZING` to `FULLY_RECOVERED` [design/cluster_health_metric.md:103-105]().

The `RecoveryState` factor in the health monitor marks the cluster as having an `OUTAGE` if the state is below `ACCEPTING_COMMITS` [design/cluster_health_metric.md:103-105](). The CC updates these inputs in `updateClusterHealthMonitorInputs()` [fdbserver/clustercontroller/ClusterController.actor.cpp:115-153]().

For details, see [Recovery Process](#3.4).

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:115-153](), [design/cluster_health_metric.md:94-106]()

## Configuration Database

Cluster-wide settings are managed through the `DatabaseConfiguration` class [fdbclient/include/fdbclient/DatabaseConfiguration.h:103-220](). This configuration includes counts for proxies, resolvers, and logs, as well as replication policies [fdbclient/DatabaseConfiguration.cpp:35-59]().

The CC uses this configuration to determine if a storage team having only one replica left should be treated as a critical health event [fdbserver/clustercontroller/ClusterController.actor.cpp:75-77]().

For details, see [Configuration Database](#3.5).

Sources: [fdbclient/include/fdbclient/DatabaseConfiguration.h:103-220](), [fdbclient/DatabaseConfiguration.cpp:35-59](), [fdbserver/clustercontroller/ClusterController.actor.cpp:75-77]()

## Cluster Health Monitoring

The `cluster_health::Monitor` periodically evaluates a fixed set of health factors [design/cluster_health_metric.md:1-5]().

| Factor | Description | Source Code |
| :--- | :--- | :--- |
| `StorageSpace` | Monitors `KvstoreBytesAvailable` ratio | `StorageSpaceFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:85-106]() |
| `TLogSpace` | Monitors `QueueDiskBytesAvailable` ratio | `TLogSpaceFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:108-129]() |
| `StorageReplication` | Checks for teams with 0 or 1 replicas left | `StorageReplicationFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:131-174]() |
| `RkThrottling` | Monitors `TPSLimit / ReleasedTPS` ratio | `RkThrottling` [design/cluster_health_metric.md:120-141]() |

The monitor assigns health levels ranging from `HEALTHY` (100) to `OUTAGE` (0) [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:105-122]().

Sources: [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:105-122](), [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:85-174](), [design/cluster_health_metric.md:19-40]()

## Status and Metrics

FoundationDB provides a machine-readable status in JSON format, typically accessed via the `\xff\xff/status/json` special key [documentation/sphinx/source/mr-status.rst:23-27](). The schema for this status is defined in `fdbclient/Schemas.cpp` and includes detailed information about processes, roles, and cluster-wide metrics like the storage wiggler state [fdbclient/Schemas.cpp:24-65]().

Sources: [documentation/sphinx/source/mr-status.rst:23-27](), [fdbclient/Schemas.cpp:24-142]()

---

# Page: Cluster Controller

# Cluster Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/AI-generated/FDB_NETWORK_PROTOCOL.md](design/AI-generated/FDB_NETWORK_PROTOCOL.md)
- [design/cluster_health_metric.md](design/cluster_health_metric.md)
- [fdbserver/backupworker/include/fdbserver/backupworker/BackupWorkerRangePartitioned.h](fdbserver/backupworker/include/fdbserver/backupworker/BackupWorkerRangePartitioned.h)
- [fdbserver/clustercontroller/ClusterController.actor.cpp](fdbserver/clustercontroller/ClusterController.actor.cpp)
- [fdbserver/clustercontroller/ClusterController.h](fdbserver/clustercontroller/ClusterController.h)
- [fdbserver/clustercontroller/ClusterHealthIFactor.cpp](fdbserver/clustercontroller/ClusterHealthIFactor.cpp)
- [fdbserver/clustercontroller/ClusterHealthIFactor.h](fdbserver/clustercontroller/ClusterHealthIFactor.h)
- [fdbserver/clustercontroller/ClusterHealthMonitor.cpp](fdbserver/clustercontroller/ClusterHealthMonitor.cpp)
- [fdbserver/clustercontroller/ClusterHealthMonitor.h](fdbserver/clustercontroller/ClusterHealthMonitor.h)
- [fdbserver/clustercontroller/ClusterHealthMonitorTesting.cpp](fdbserver/clustercontroller/ClusterHealthMonitorTesting.cpp)
- [fdbserver/clustercontroller/ClusterRecovery.cpp](fdbserver/clustercontroller/ClusterRecovery.cpp)
- [fdbserver/logrouter/LogRouter.cpp](fdbserver/logrouter/LogRouter.cpp)
- [fdbserver/logsystem/LogSystem.cpp](fdbserver/logsystem/LogSystem.cpp)
- [fdbserver/logsystem/LogSystemConsumer.cpp](fdbserver/logsystem/LogSystemConsumer.cpp)
- [fdbserver/logsystem/LogSystemFactory.cpp](fdbserver/logsystem/LogSystemFactory.cpp)
- [fdbserver/logsystem/LogSystemPeekCursor.cpp](fdbserver/logsystem/LogSystemPeekCursor.cpp)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemConsumer.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemConsumer.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemDiskQueueAdapter.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemDiskQueueAdapter.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemFactory.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemFactory.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemTypes.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemTypes.h)

</details>



The Cluster Controller (CC) is the central coordination component in FoundationDB that manages the overall cluster state, orchestrates process recruitment, and monitors system health. It acts as the coordination center of the distributed system, ensuring proper allocation of roles to workers, handling failure detection, and coordinating recovery processes.

## Cluster Controller Position in FDB Architecture

The Cluster Controller sits at the top of FoundationDB's operational hierarchy, communicating with and coordinating all other system components.

Cluster Controller Architecture

```mermaid
graph TD
    subgraph "Cluster Controller Layer"
        CC["ClusterController"]
    end
    
    subgraph "Singleton Processes"
        DD["DataDistributor"]
        RK["Ratekeeper"]
        BM["BlobManager"]
        EKP["EncryptKeyProxy"]
        MG["BlobMigrator"]
        CS["ConsistencyScan"]
    end
    
    subgraph "Transaction System"
        Master["MasterServer"]
        Resolver["Resolver"]
        CP["CommitProxy"]
        GRP["GrvProxy"]
        TLog["TLogServer"]
    end
    
    subgraph "Storage Layer"
        SS["StorageServer"]
        BW["BlobWorker"]
    end
    
    CC -->|"recruitNewMaster()"| Master
    CC -->|"recruitDistributor()"| DD
    CC -->|"recruitRatekeeper()"| RK
    CC -->|"recruitBlobManager()"| BM
    CC -->|"recruitEncryptKeyProxy()"| EKP
    CC -->|"recruitBlobMigrator()"| MG
    CC -->|"recruitConsistencyScan()"| CS
    
    Master --> CP
    Master --> GRP
    CP --> Resolver
    CP --> TLog
    
    DD --> SS
    BM --> BW
```

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:74-121](), [fdbserver/clustercontroller/ClusterRecovery.cpp:74-121]()

## Responsibilities

The Cluster Controller's primary responsibilities include:

1.  **Worker Management**: Tracking all worker processes in the cluster and their roles through the `id_worker` map [fdbserver/clustercontroller/ClusterController.actor.cpp:115-122]().
2.  **Role Assignment**: Assigning roles to workers based on their capabilities and process classes using `getWorkerForRoleInDatacenter()` [fdbserver/clustercontroller/ClusterRecovery.cpp:86-87]().
3.  **Recruitment**: Recruiting processes for key roles (Master, TLogs, Storage Servers, etc.) via functions like `recruitNewMaster()` [fdbserver/clustercontroller/ClusterRecovery.cpp:74-121]() and `clusterRecruitFromConfiguration()` [fdbserver/clustercontroller/ClusterRecovery.cpp:123-153]().
4.  **Health Monitoring**: Monitoring the health of the cluster using the `ClusterHealthMonitor` [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:93-105]() and evaluating health factors like storage space and replication [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:85-130]().
5.  **Coordination**: Facilitating communication between various system components through the `ServerDBInfo` structure [fdbserver/clustercontroller/ClusterController.actor.cpp:102-108]().

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:74-153](), [fdbserver/clustercontroller/ClusterRecovery.cpp:74-153](), [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:93-105]()

## Cluster Health Monitor

The `cluster_health::Monitor` is a background task within the Cluster Controller that periodically evaluates a set of health factors and logs an aggregate health metric [design/cluster_health_metric.md:1-5]().

### Health Factors and Evaluation

The monitor uses the `IWorkerEventProvider` to fetch metrics from workers via RPC [fdbserver/clustercontroller/ClusterHealthMonitor.h:49-61](). It aggregates several factors:

| Factor | Description | Implementation |
| :--- | :--- | :--- |
| `StorageSpace` | Monitors available disk space on storage servers. | `StorageSpaceFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:85-106]() |
| `TLogSpace` | Monitors available disk space for Transaction Log queues. | `TLogSpaceFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:108-129]() |
| `StorageReplication` | Checks for unhealthy teams or missing replicas. | `StorageReplicationFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:131-174]() |
| `RecoveryState` | Monitors the progress of the cluster recovery machine. | `RecoveryStateFactor` [design/cluster_health_metric.md:94-105]() |
| `RkThrottling` | Evaluates if Ratekeeper is severely throttling the cluster. | `RkThrottlingFactor` [design/cluster_health_metric.md:120-141]() |

Health Level Aggregation

```mermaid
graph TD
    subgraph "Factor Evaluation"
        F1["StorageSpaceFactor"]
        F2["TLogSpaceFactor"]
        F3["StorageReplicationFactor"]
    end
    
    subgraph "Health Levels (Numeric Score)"
        HEALTHY["Healthy (100)"]
        SELF_HEALING["Self Healing (80)"]
        INTERVENTION["Intervention Required (60)"]
        CRITICAL["Critical Intervention (40)"]
        MISSING["Metrics Missing (20)"]
        OUTAGE["Outage (0)"]
    end
    
    F1 & F2 & F3 --> Aggregate["Monitor::run()"]
    Aggregate -->|"Min Score Wins"| Final["ClusterHealthMetric TraceEvent"]
```

Sources: [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:105-141](), [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:44-81](), [design/cluster_health_metric.md:19-40]()

## Internal Architecture

The Cluster Controller maintains its state in the `ClusterControllerData` structure. It uses a `WorkerEventProvider` to bridge the CC's internal worker tracking with the health monitoring system.

Cluster Controller Data Flow

```mermaid
classDiagram
    class ClusterControllerData {
        +Map id_worker
        +ServerDBInfo db
        +Monitor clusterHealthMonitor
        +WorkerEventProvider clusterHealthWorkerEventProvider
        +updateClusterHealthMonitorInputs()
    }
    class WorkerEventProvider {
        -vector workers
        -Optional~RecoveryState~ recoveryState
        -vector storageServers
        +getLatestEvents(eventName)
    }
    class Monitor {
        -vector factors
        +run()
    }
    ClusterControllerData *-- WorkerEventProvider : clusterHealthWorkerEventProvider
    ClusterControllerData *-- Monitor : clusterHealthMonitor
    Monitor o-- WorkerEventProvider : uses
```

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:79-113](), [fdbserver/clustercontroller/ClusterHealthMonitor.h:64-90](), [fdbserver/clustercontroller/ClusterHealthMonitor.h:93-105]()

## Process Recruitment

The Cluster Controller recruits processes for roles by selecting workers based on fitness and datacenter locality.

### Master Recruitment
The `recruitNewMaster` actor selects a worker in the same datacenter as the Cluster Controller [fdbserver/clustercontroller/ClusterRecovery.cpp:81-87](). It sends a `RecruitMasterRequest` and updates the cluster's `ServerDBInfo` upon success [fdbserver/clustercontroller/ClusterRecovery.cpp:97-113]().

### Configuration Recruitment
When the cluster configuration changes (e.g., changing redundancy levels), the CC uses `clusterRecruitFromConfiguration` to find a set of workers that satisfy the new policy [fdbserver/clustercontroller/ClusterRecovery.cpp:123-153]().

Sources: [fdbserver/clustercontroller/ClusterRecovery.cpp:74-121](), [fdbserver/clustercontroller/ClusterRecovery.cpp:123-153]()

## Interaction with Transaction Logs

The Cluster Controller interacts with the Log System to ensure data durability and to facilitate recovery. It tracks the `TLogInterface` of all active logs and provides this information to the health monitor [fdbserver/clustercontroller/ClusterController.actor.cpp:152]().

Peeking and Data Flow

```mermaid
sequenceDiagram
    participant CC as "ClusterController"
    participant TLog as "TLogInterface"
    participant PC as "ServerPeekCursor"
    
    CC->>TLog: eventLogRequest (Health Check)
    TLog-->>CC: TraceEventFields (Metrics)
    
    Note over TLog, PC: Data Movement / Recovery
    PC->>TLog: TLogPeekStreamRequest
    TLog-->>PC: TLogPeekReply (Messages)
```

Sources: [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:37-57](), [fdbserver/logsystem/LogSystemPeekCursor.cpp:39-55](), [fdbserver/clustercontroller/ClusterController.actor.cpp:145-153]()

---

# Page: Worker Processes

# Worker Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/sqlite/CMakeLists.txt](contrib/sqlite/CMakeLists.txt)
- [fdbmonitor/fdbmonitor.cpp](fdbmonitor/fdbmonitor.cpp)
- [fdbmonitor/fdbmonitor.h](fdbmonitor/fdbmonitor.h)
- [fdbmonitor/fdbmonitor_lib.cpp](fdbmonitor/fdbmonitor_lib.cpp)
- [fdbmonitor/fdbmonitor_tests.cpp](fdbmonitor/fdbmonitor_tests.cpp)
- [fdbrpc/AsyncFileCached.cpp](fdbrpc/AsyncFileCached.cpp)
- [fdbrpc/include/fdbrpc/fdbrpc.h](fdbrpc/include/fdbrpc/fdbrpc.h)
- [fdbserver/backupworker/BackupWorker.cpp](fdbserver/backupworker/BackupWorker.cpp)
- [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp](fdbserver/backupworker/BackupWorkerRangePartitioned.cpp)
- [fdbserver/core/BackupPartitionMap.cpp](fdbserver/core/BackupPartitionMap.cpp)
- [fdbserver/core/BackupProgress.cpp](fdbserver/core/BackupProgress.cpp)
- [fdbserver/core/include/fdbserver/core/BackupPartitionMap.h](fdbserver/core/include/fdbserver/core/BackupPartitionMap.h)
- [fdbserver/core/include/fdbserver/core/BackupProgress.h](fdbserver/core/include/fdbserver/core/BackupProgress.h)
- [fdbserver/core/include/fdbserver/core/BackupProgressTypes.h](fdbserver/core/include/fdbserver/core/BackupProgressTypes.h)
- [fdbserver/core/include/fdbserver/core/DataDistributorInterface.h](fdbserver/core/include/fdbserver/core/DataDistributorInterface.h)
- [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h](fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h)
- [fdbserver/datadistributor/DDShardTracker.cpp](fdbserver/datadistributor/DDShardTracker.cpp)
- [fdbserver/kvstore/DiskQueue.cpp](fdbserver/kvstore/DiskQueue.cpp)
- [fdbserver/kvstore/VersionedBTree.actor.cpp](fdbserver/kvstore/VersionedBTree.actor.cpp)
- [fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h](fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h)
- [fdbserver/storageserver/storageserver.actor.cpp](fdbserver/storageserver/storageserver.actor.cpp)
- [fdbserver/tlog/TLogServer.cpp](fdbserver/tlog/TLogServer.cpp)
- [fdbserver/worker/worker.actor.cpp](fdbserver/worker/worker.actor.cpp)
- [fdbserver/workloads/MachineAttrition.cpp](fdbserver/workloads/MachineAttrition.cpp)
- [flow/Platform.cpp](flow/Platform.cpp)
- [flow/SystemMonitor.cpp](flow/SystemMonitor.cpp)
- [flow/include/flow/Buggify.h](flow/include/flow/Buggify.h)
- [flow/include/flow/Platform.h](flow/include/flow/Platform.h)
- [flow/include/flow/SystemMonitor.h](flow/include/flow/SystemMonitor.h)

</details>



This document provides a technical overview of worker processes in FoundationDB. Worker processes are the fundamental execution units of a cluster, capable of being recruited for specialized roles such as Storage Servers, Transaction Logs, or Proxies.

## Overview

A worker process is a long-lived FoundationDB process (typically `fdbserver`) that communicates with the **Cluster Controller** to participate in the cluster. It manages its own lifecycle, reports health metrics, and hosts the actors that implement specific database roles.

### Worker Interface and Role Assignment

The communication between a worker and the rest of the cluster is defined by the `WorkerInterface`. This interface contains request streams for initializing various roles.

Title: Worker Process Architecture and Interface
```mermaid
graph TD
    subgraph "Worker Process (fdbserver)"
        WI["WorkerInterface"]
        W_Actor["worker actor"]
        
        subgraph "Role Actors"
            SS["StorageServer"]
            TL["TLogServer"]
            CP["CommitProxyServer"]
            MS["MasterServer"]
        end
        
        WI -->|"recruits"| W_Actor
        W_Actor -->|"starts"| SS
        W_Actor -->|"starts"| TL
        W_Actor -->|"starts"| CP
        W_Actor -->|"starts"| MS
    end

    CC["Cluster Controller"] -->|"InitializeStorageRequest"| WI
    CC -->|"InitializeTLogRequest"| WI
```
Sources:
- [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:45-128]() (WorkerInterface definition)
- [fdbserver/worker/worker.actor.cpp:580-750]() (Worker actor implementation)

## Worker Interface (WorkerInterface)

The `WorkerInterface` is the primary RPC entry point for a worker. It includes `ClientWorkerInterface` for client-facing operations and several `RequestStream` objects for role recruitment.

| Field | Type | Description |
| :--- | :--- | :--- |
| `tLog` | `RequestStream<InitializeTLogRequest>` | Recruitment for Transaction Log role [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:49]() |
| `master` | `RequestStream<RecruitMasterRequest>` | Recruitment for Master role [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:50]() |
| `commitProxy` | `RequestStream<InitializeCommitProxyRequest>` | Recruitment for Commit Proxy role [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:51]() |
| `storage` | `RequestStream<InitializeStorageRequest>` | Recruitment for Storage Server role [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:57]() |
| `waitFailure` | `RequestStream<ReplyPromise<Void>>` | Health monitoring stream [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:64]() |

Sources:
- [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:45-80]()

## Role Recruitment and Assignment

Workers are assigned roles by the Cluster Controller. When a worker is recruited, it instantiates the corresponding server actor (e.g., `storageServer`, `tLog`).

### Storage Server Recruitment
When a worker receives an `InitializeStorageRequest`, it opens the local Key-Value store and starts the `storageServer` actor.

Title: Storage Server Recruitment Flow
```mermaid
sequenceDiagram
    participant CC as Cluster Controller
    participant W as Worker Actor
    participant KVS as IKeyValueStore
    participant SS as storageServer Actor

    CC->>W: InitializeStorageRequest
    W->>KVS: openKVStore()
    KVS-->>W: store handle
    W->>SS: spawn storageServer(store, ...)
    SS-->>W: Interface
    W-->>CC: InitializeStorageReply(Interface)
```
Sources:
- [fdbserver/worker/worker.actor.cpp:1680-1750]() (Handling storage recruitment)
- [fdbserver/storageserver/storageserver.actor.cpp:1-115]() (Storage server implementation)

### Transaction Log Recruitment
Similarly, recruitment for the TLog role involves initializing a `TLogQueue` (backed by an `IDiskQueue`) and spawning the `tLog` actor.

Sources:
- [fdbserver/tlog/TLogServer.cpp:114-153]() (TLogQueue definition)
- [fdbserver/worker/worker.actor.cpp:1550-1600]() (TLog recruitment logic)

## Monitoring and Resource Management

Workers are responsible for monitoring their own health and resource consumption, reporting this data back to the cluster via `TraceEvents` and system monitors.

### System Monitor
The `systemMonitor` actor runs on every worker, collecting metrics such as CPU usage, memory allocation (via `FastAllocator`), and network statistics.

Title: Worker Monitoring Data Flow
```mermaid
graph LR
    subgraph "Worker Internals"
        SM["systemMonitor"]
        FA["FastAllocator"]
        PLAT["Platform.cpp"]
    end
    
    PLAT -->|"getProcessorTime"| SM
    FA -->|"getMemoryUsage"| SM
    SM -->|"TraceEvent('ProcessMetrics')"| Logs["Trace Logs"]
```
Sources:
- [flow/SystemMonitor.cpp:90-102]() (System monitor entry point)
- [flow/Platform.cpp:253-270]() (CPU time collection)
- [flow/SystemMonitor.cpp:104-115]() (Memory usage tracking)

### Error Handling
Workers use the `handleIOErrors` actor to manage failures in underlying storage components (like `IDiskQueue` or `IKeyValueStore`). If a non-retriable I/O error occurs, the worker may terminate or request a reboot.

Sources:
- [fdbserver/worker/worker.actor.cpp:168-206]() (handleIOErrors implementation)
- [fdbserver/worker/worker.actor.cpp:138-155]() (checkIOTimeout logic)

## Specialized Roles: Backup Workers

FoundationDB supports partitioned backup workers that pull mutations from TLogs and upload them to blob storage.

### Backup Worker Range Partitioning
The `BackupRangePartitionedData` structure manages the state for backup workers that handle specific key ranges. It tracks:
- `pulledVersion`: The latest version retrieved from TLogs [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:79]().
- `savedVersion`: The latest version persisted to blob storage [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:78]().
- `keyRangeToPartitionId`: A mapping used to route mutations to the correct blob partition [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:92]().

Sources:
- [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:67-132]() (BackupRangePartitionedData definition)
- [fdbserver/core/include/fdbserver/core/BackupPartitionMap.h:29-46]() (Partition and PartitionMap structures)

## Process Monitor (fdbmonitor)

On Unix-like systems, the `fdbmonitor` process manages the lifecycle of `fdbserver` worker processes. It handles:
- Starting processes defined in `foundationdb.conf` [fdbmonitor/fdbmonitor.cpp:72-113]().
- Monitoring for crashes and restarting workers.
- Handling signals (SIGHUP, SIGTERM) to manage cluster-wide restarts [fdbmonitor/fdbmonitor.cpp:238-240]().

Sources:
- [fdbmonitor/fdbmonitor.cpp:72-138]() (Main entry point for process monitor)
- [fdbmonitor/fdbmonitor.cpp:203-224]() (Lockfile management for mutual exclusion)

---

# Page: Transaction Logs

# Transaction Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/AI-generated/FDB_NETWORK_PROTOCOL.md](design/AI-generated/FDB_NETWORK_PROTOCOL.md)
- [design/backup.md](design/backup.md)
- [design/backup_v2_partitioned_logs.md](design/backup_v2_partitioned_logs.md)
- [design/recovery-internals.md](design/recovery-internals.md)
- [design/s3-checksumming.md](design/s3-checksumming.md)
- [design/tlog-spilling.md.html](design/tlog-spilling.md.html)
- [documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png](documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png)
- [documentation/sphinx/source/images/FDB_read_path.png](documentation/sphinx/source/images/FDB_read_path.png)
- [documentation/sphinx/source/images/FDB_write_path.png](documentation/sphinx/source/images/FDB_write_path.png)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [documentation/sphinx/source/read-write-path.rst](documentation/sphinx/source/read-write-path.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbserver/clustercontroller/ClusterRecovery.cpp](fdbserver/clustercontroller/ClusterRecovery.cpp)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)
- [fdbserver/logrouter/LogRouter.cpp](fdbserver/logrouter/LogRouter.cpp)
- [fdbserver/logsystem/LogSystem.cpp](fdbserver/logsystem/LogSystem.cpp)
- [fdbserver/logsystem/LogSystemConsumer.cpp](fdbserver/logsystem/LogSystemConsumer.cpp)
- [fdbserver/logsystem/LogSystemFactory.cpp](fdbserver/logsystem/LogSystemFactory.cpp)
- [fdbserver/logsystem/LogSystemPeekCursor.cpp](fdbserver/logsystem/LogSystemPeekCursor.cpp)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemConsumer.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemConsumer.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemDiskQueueAdapter.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemDiskQueueAdapter.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemFactory.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemFactory.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemTypes.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemTypes.h)

</details>



Transaction Logs (TLogs) are a critical component in FoundationDB's architecture responsible for providing durability and replication for all database mutations. TLogs act as the system of record for all changes to the database before they are applied to storage servers. This document covers the design, implementation, and behavior of the Transaction Log subsystem.

## 1. TLog System Overview

Transaction Logs serve as the write-ahead log for the FoundationDB database. They perform several key functions:

1. Durably store mutations that have been committed but not yet applied to storage.
2. Provide a source of mutations for storage servers to consume.
3. Enable redundancy through replication across multiple TLog instances.
4. Support the recovery process when nodes fail or the cluster restarts.

TLogs receive mutation data from Commit Proxies, write it to disk, and make it available for retrieval by Storage Servers.

### Transaction Flow
```mermaid
flowchart LR
    subgraph "Transaction Flow"
        direction LR
        CommitProxy["Commit Proxy"] -->|"1. Send mutations"| TLog["Transaction Log"]
        TLog -->|"2. Acknowledge commit"| CommitProxy
        StorageServer["Storage Server"] -->|"3. Peek mutations"| TLog
        StorageServer -->|"4. Apply mutations"| StorageServer
    end
```
Sources: [documentation/sphinx/source/read-write-path.rst:61-67](), [fdbserver/logsystem/LogSystem.cpp:80-104]()

## 2. LogSystem Abstraction

The `LogSystem` abstraction (and its implementation `TagPartitionedLogSystem`) hides the complexity of multiple generations of TLogs, different log sets (primary, satellite, remote), and replication policies.

### LogSystem Code Entity Mapping
```mermaid
classDiagram
    class ILogSystem {
        <<Interface>>
        +push(version, mutations, ...)
        +peek(tag, begin, ...)
        +pop(tag, version)
    }
    class LogSystem {
        +Reference~LogSystemData~ data
        +getPushLocations()
        +getRandomRouterTag()
    }
    class LogPushData {
        -Reference~LogSystem~ logSystem
        -vector~BinaryWriter~ messagesWriter
        +writeMessage(rawMessage)
        +addTag(tag)
    }
    ILogSystem <|-- LogSystem
    LogPushData o-- LogSystem
```
Sources: [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h:54-115](), [fdbserver/logsystem/LogSystem.cpp:61-68]()

### 2.1 TLog Sets and Replication
TLogs are organized into `LogSet` structures. A cluster configuration might involve:
*   **Primary Log Set**: The main TLogs in the primary datacenter.
*   **Satellite Log Set**: Used for high-availability multi-region setups to provide low-latency durability across regions.
*   **Remote Log Set**: TLogs in a secondary region.

The `DatabaseConfiguration` class defines how these sets are recruited based on replication factors and policies.
Sources: [fdbclient/DatabaseConfiguration.cpp:85-170](), [fdbserver/logsystem/LogSystem.cpp:188-202]()

## 3. Data Flow and Persistence

### 3.1 Pushing Mutations
Commit Proxies use `LogPushData` to prepare mutations for the TLogs. The `LogSystem` determines which TLog locations should receive a message based on the `Tag` associated with the mutation.
*   `LogPushData::writeMessage` handles the serialization of messages into per-TLog buffers. [fdbserver/logsystem/LogSystem.cpp:80-104]()
*   `logSystemGetPushLocations` calculates the destination TLog indices. [fdbserver/logsystem/LogSystem.cpp:32-38]()

### 3.2 Spilling
TLogs initially store mutations in memory for fast peeking. When memory usage exceeds thresholds, data is "spilled" to a persistent Key-Value store (the `persistentData` in `TLogData`).
*   Spilling ensures that the TLog can handle more incoming writes than can fit in RAM while still allowing Storage Servers to catch up by reading from disk.
Sources: [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h:134-160]()

## 4. Peeking and Log Routing

### 4.1 Peek Cursors
Storage Servers and Log Routers retrieve data using `IPeekCursor`. This interface allows sequential reading of the log for a specific `Tag`.

| Class | Role |
| :--- | :--- |
| `ServerPeekCursor` | Communicates with a specific TLog interface to pull data. [fdbserver/logsystem/LogSystemPeekCursor.cpp:68-89]() |
| `LogSystemConsumer` | High-level consumer that manages peeking across generations. [fdbserver/logrouter/LogRouter.cpp:74-75]() |

### 4.2 Log Routers
In multi-region configurations, `LogRouter` processes act as intermediaries. They peek from the primary (or satellite) TLogs and push to the remote TLogs.
*   They use `routerTag` to identify their specific stream. [fdbserver/logrouter/LogRouter.cpp:86-87]()
*   They maintain `TagData` for remote localities. [fdbserver/logrouter/LogRouter.cpp:115-123]()

### Peeking Code Entity Space
```mermaid
flowchart TD
    subgraph "Peeking Logic"
        Consumer["LogSystemConsumer"] --> Cursor["ServerPeekCursor"]
        Cursor --> TLogInterf["TLogInterface::peekStreamMessages"]
    end
    subgraph "Entities"
        TLogInterf -- "Defined in" --> TLogH["TLogInterface.h"]
        Cursor -- "Implements" --> IPeekCursor["IPeekCursor"]
    end
```
Sources: [fdbserver/logsystem/LogSystemPeekCursor.cpp:39-55](), [fdbserver/logrouter/LogRouter.cpp:132-156]()

## 5. Recovery and Durability

During recovery, the Cluster Controller recruits a new generation of TLogs. The `DBCoreState` stored in coordinators tracks the TLog generations.
*   **Phase 1 (READING_CSTATE)**: The recovery process reads the previous transaction system state. [design/recovery-internals.md:60-65]()
*   **Phase 3 (RECRUITING)**: New TLogs are recruited based on the current `DatabaseConfiguration`. [fdbserver/clustercontroller/ClusterRecovery.cpp:123-153]()

The TLog maintains several version markers to ensure durability:
*   `knownCommittedVersion`: The highest version confirmed as committed. [fdbserver/logrouter/LogRouter.cpp:43-44]()
*   `popped`: The version up to which a consumer has processed and the TLog can potentially discard data. [fdbserver/logrouter/LogRouter.cpp:42-42]()

Sources: [design/recovery-internals.md:53-57](), [fdbserver/logrouter/LogRouter.cpp:39-47]()

---

# Page: Recovery Process

# Recovery Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/AI-generated/FDB_NETWORK_PROTOCOL.md](design/AI-generated/FDB_NETWORK_PROTOCOL.md)
- [design/backup.md](design/backup.md)
- [design/backup_v2_partitioned_logs.md](design/backup_v2_partitioned_logs.md)
- [design/recovery-internals.md](design/recovery-internals.md)
- [design/s3-checksumming.md](design/s3-checksumming.md)
- [design/tlog-spilling.md.html](design/tlog-spilling.md.html)
- [documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png](documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png)
- [documentation/sphinx/source/images/FDB_read_path.png](documentation/sphinx/source/images/FDB_read_path.png)
- [documentation/sphinx/source/images/FDB_write_path.png](documentation/sphinx/source/images/FDB_write_path.png)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [documentation/sphinx/source/read-write-path.rst](documentation/sphinx/source/read-write-path.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbserver/clustercontroller/ClusterRecovery.cpp](fdbserver/clustercontroller/ClusterRecovery.cpp)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)
- [fdbserver/logrouter/LogRouter.cpp](fdbserver/logrouter/LogRouter.cpp)
- [fdbserver/logsystem/LogSystem.cpp](fdbserver/logsystem/LogSystem.cpp)
- [fdbserver/logsystem/LogSystemConsumer.cpp](fdbserver/logsystem/LogSystemConsumer.cpp)
- [fdbserver/logsystem/LogSystemFactory.cpp](fdbserver/logsystem/LogSystemFactory.cpp)
- [fdbserver/logsystem/LogSystemPeekCursor.cpp](fdbserver/logsystem/LogSystemPeekCursor.cpp)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemConsumer.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemConsumer.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemDiskQueueAdapter.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemDiskQueueAdapter.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemFactory.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemFactory.h)
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystemTypes.h](fdbserver/logsystem/include/fdbserver/logsystem/LogSystemTypes.h)

</details>



The recovery process is the critical mechanism FoundationDB uses to handle failures (hardware, network, or process crashes) and configuration changes. When the current transaction system can no longer function, recovery is automatically triggered to create a new "generation" of the transaction system, ensuring strict serializability and durability.

## Overview

Recovery is like a state machine that transitions through 9 distinct phases. It is primarily driven by the **Cluster Controller (CC)**. If the CC fails, the coordinators elect a new one via Paxos to restart the process.

### Recovery Components and Roles

```mermaid
graph TD
    CC["ClusterController (CC)"]
    M["Master (Sequencer)"]
    TL["TLogServer"]
    LS["LogSystem"]
    SS["StorageServer"]
    CP["CommitProxy"]
    GP["GrvProxy"]
    RES["Resolver"]
    
    CC -->|"recruits"| M
    CC -->|"coordinates"| TL
    CC -->|"monitors"| CP
    CC -->|"monitors"| GP
    CC -->|"monitors"| RES
    
    M -->|"assigns versions"| CP
    TL -->|"persists mutations"| LS
    LS -->|"peeked by"| SS
    LS -->|"peeked by"| LR["LogRouter"]
```

Sources:
- [fdbserver/clustercontroller/ClusterRecovery.cpp:1-53]()
- [design/recovery-internals.md:1-24]()
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h:51-115]()

## The Recovery State Machine

The recovery process follows 9 phases defined in the code as states. Progress can be tracked via the `MasterRecoveryState` (or `ClusterRecoveryState`) trace events.

| Phase | Name | Description |
| :--- | :--- | :--- |
| 1 | `READING_CSTATE` | Reads `DBCoreState` from coordinators to find previous TLog generations. |
| 2 | `LOCKING_CSTATE` | Locks the coordinated state to prevent multiple CCs from recovering simultaneously. |
| 3 | `RECRUITING` | Recruits new Master, TLogs, Proxies, and Resolvers based on `DatabaseConfiguration`. |
| 4 | `RECOVERY_TRANSACTION` | Commits a special transaction to initialize the new generation's system keys. |
| 5 | `WRITING_CSTATE` | Writes the new `DBCoreState` (new TLogs/proxies) back to coordinators. |
| 6 | `ACCEPTING_COMMITS` | The new transaction system starts accepting commits from clients. |
| 7 | `ALL_LOGS_RECRUITED` | All TLogs for the new generation are fully operational. |
| 8 | `STORAGE_RECOVERED` | Storage servers have caught up to the recovery version. |
| 9 | `FULLY_RECOVERED` | Recovery is complete; old TLog generations can be cleaned up. |

Sources:
- [design/recovery-internals.md:53-60]()
- [fdbserver/clustercontroller/ClusterRecovery.cpp:40-60]()

## Key Implementation Details

### 1. Master and Component Recruitment
The Cluster Controller recruits the Master role first. The CC favors recruiting the Master on a process in the same datacenter as itself.

```mermaid
sequenceDiagram
    participant CC as "ClusterController"
    participant W as "Worker"
    participant M as "Master"
    
    CC->>CC: getWorkerForRoleInDatacenter(Master)
    CC->>W: RecruitMasterRequest
    W-->>CC: MasterInterface
    CC->>CC: clusterRecruitFromConfiguration()
    CC->>W: RecruitTLogs/Proxies/Resolvers
```

Sources:
- [fdbserver/clustercontroller/ClusterRecovery.cpp:74-121]()
- [fdbserver/clustercontroller/ClusterRecovery.cpp:123-153]()

### 2. Log System Recovery and Peeking
The `LogSystem` must recover mutations from the previous generation's TLogs that haven't been made durable on Storage Servers. This is done using **Peek Cursors**.

*   **`ServerPeekCursor`**: Reads from a specific `TLogInterface` [fdbserver/logsystem/LogSystemPeekCursor.cpp:68-89]().
*   **`LogPushData`**: Encapsulates the data being pushed to TLogs, handling tags and locations [fdbserver/logsystem/LogSystem.cpp:61-104]().

```mermaid
graph TD
    subgraph "Peek Cursor Logic"
        SPC["ServerPeekCursor"]
        RD["ArenaReader"]
        TR["TLogPeekStreamRequest"]
    end
    
    subgraph "TLog Data"
        TLI["TLogInterface"]
        MSG["versionMessages"]
    end
    
    SPC -->|"co_await"| TR
    TR -->|"RPC"| TLI
    TLI -->|"returns"| MSG
    MSG --> RD
    RD -->|"deserializes"| MUT["Mutations"]
```

Sources:
- [fdbserver/logsystem/LogSystemPeekCursor.cpp:39-55]()
- [fdbserver/logsystem/LogSystem.cpp:80-104]()
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h:68-94]()

### 3. Coordinated State (`DBCoreState`)
The `DBCoreState` is the "source of truth" stored on coordinators. It contains the `LogSystemConfig`, which describes the TLog sets and their versions.

```cpp
// Simplified representation of state recovered from coordinators
struct DBCoreState {
    LogSystemConfig logSystemConfig;
    int64_t recoveryCount;
};
```

Sources:
- [design/recovery-internals.md:60-66]()
- [fdbserver/logsystem/include/fdbserver/logsystem/LogSystem.h:51-56]()

## Handling Failures During Recovery

Recovery itself can fail if recruited components crash or if there is a network partition. The CC handles these by catching specific error codes and restarting the recovery loop.

*   **Normal Recovery Errors**: Errors like `tlog_failed`, `commit_proxy_failed`, or `recruitment_failed` trigger a retry of the `clusterRecoveryCore` [fdbserver/clustercontroller/ClusterRecovery.cpp:40-60]().
*   **Conflict Termination**: If another CC locks the coordinated state, the current CC throws `worker_removed` to stop its recovery attempt [fdbserver/clustercontroller/ClusterRecovery.cpp:62-72]().

Sources:
- [fdbserver/clustercontroller/ClusterRecovery.cpp:40-72]()
- [design/recovery-internals.md:38-48]()

## Log Routing and Multi-Region Recovery
In multi-region setups, the `LogRouter` plays a key role in recovery by moving data from the primary TLogs to remote TLogs. During recovery, the `LogRouter` must handle the "epoch end" to ensure no data is lost between region transitions.

Sources:
- [fdbserver/logrouter/LogRouter.cpp:72-99]()
- [fdbserver/logrouter/LogRouter.cpp:132-157]()

---

# Page: Configuration Database

# Configuration Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/administration.rst](documentation/sphinx/source/administration.rst)
- [documentation/sphinx/source/backups.rst](documentation/sphinx/source/backups.rst)
- [documentation/sphinx/source/building-cluster.rst](documentation/sphinx/source/building-cluster.rst)
- [documentation/sphinx/source/command-line-interface.rst](documentation/sphinx/source/command-line-interface.rst)
- [documentation/sphinx/source/configuration.rst](documentation/sphinx/source/configuration.rst)
- [documentation/sphinx/source/disk-snapshot-backup.rst](documentation/sphinx/source/disk-snapshot-backup.rst)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [documentation/sphinx/source/time-series.rst](documentation/sphinx/source/time-series.rst)
- [documentation/sphinx/source/tls.rst](documentation/sphinx/source/tls.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbrpc/Net2FileSystem.cpp](fdbrpc/Net2FileSystem.cpp)
- [fdbrpc/include/fdbrpc/Net2FileSystem.h](fdbrpc/include/fdbrpc/Net2FileSystem.h)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)
- [fdbserver/fdbserver.cpp](fdbserver/fdbserver.cpp)
- [fdbserver/kvstore/FDBExecHelper.cpp](fdbserver/kvstore/FDBExecHelper.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h](fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h)
- [fdbserver/worker/include/fdbserver/worker/Worker.h](fdbserver/worker/include/fdbserver/worker/Worker.h)

</details>



The Configuration Database is a system for managing cluster-wide settings and metadata. While FoundationDB primarily functions as a distributed key-value store for user data, it utilizes internal configuration mechanisms to manage its own architecture, redundancy modes, and storage engine settings. This includes the `DatabaseConfiguration` class for high-level cluster state, the `\xff/conf/` keyspace for persistent settings, and the machine-readable status system for cluster monitoring.

## Cluster Configuration and DatabaseConfiguration

The core of FoundationDB's cluster settings is managed via the `DatabaseConfiguration` class. This class encapsulates all parameters that define the cluster's topology and behavior, such as redundancy modes, storage engines, and process counts for various roles.

### Configuration State Management
The `DatabaseConfiguration` class tracks the desired state of the cluster. When an administrator issues a `configure` command in `fdbcli`, it updates this configuration object, which is then persisted in the system keyspace.

```mermaid
graph TD
    subgraph "DatabaseConfiguration Entity Space"
        DBConfig["DatabaseConfiguration Class"]
        Parse["parse() Functions"]
        Reset["resetInternal()"]
        SetDefault["setDefaultReplicationPolicy()"]
    end

    subgraph "Configuration Parameters"
        Redundancy["Redundancy Mode<br/>(single, double, triple)"]
        StorageEngine["Storage Engine<br/>(ssd, memory, redwood)"]
        Proxies["Proxy Counts<br/>(commit_proxies, grv_proxies)"]
        Regions["Region Configuration<br/>(usableRegions, priority)"]
    end

    DBConfig --> Reset
    DBConfig --> Parse
    Parse --> Redundancy
    Parse --> StorageEngine
    Parse --> Regions
    DBConfig --> SetDefault
```

Sources:
- [fdbclient/DatabaseConfiguration.cpp:31-59]()
- [fdbclient/DatabaseConfiguration.cpp:85-176]()
- [fdbclient/include/fdbclient/DatabaseConfiguration.h:1-100]()

## System Keyspace: \xff/conf/

Configuration settings are persisted in the system keyspace, specifically under the `\xff/conf/` prefix. This allows configuration changes to be committed transactionally, ensuring that the cluster moves from one valid state to another.

### Key Ranges and Metadata
FoundationDB divides its keyspace into normal user data and system metadata. Configuration specifically lives within the `systemKeys` range.

| Key Range / Prefix | Purpose |
| :--- | :--- |
| `\xff` | `systemKeysPrefix`: Start of the system keyspace [fdbclient/SystemData.cpp:30-30]() |
| `\xff/conf/` | Configuration keyspace for cluster settings |
| `\xff/keyServers/` | `keyServersKeys`: Internal mapping of shard locations [fdbclient/SystemData.cpp:57-57]() |
| `\xff\xff/status/json` | Key used to read machine-readable cluster status [documentation/sphinx/source/mr-status.rst:23-26]() |

```mermaid
graph LR
    subgraph "Key Hierarchy"
        AllKeys["allKeys ('' to \xff\xff\x00)"]
        Normal["normalKeys ('' to \xff)"]
        System["systemKeys (\xff to \xff\xff)"]
        Special["specialKeys (\xff\xff to \xff\xff\xff)"]
    end

    System --> Conf["\xff/conf/ (Configuration)"]
    System --> Shards["\xff/keyServers/ (Data Distribution)"]
    Special --> Status["\xff\xff/status/json (Monitoring)"]
```

Sources:
- [fdbclient/SystemData.cpp:30-36]()
- [fdbclient/include/fdbclient/SystemData.h:85-101]()

## Machine-Readable Status (JSON)

FoundationDB provides a comprehensive JSON schema for reporting the current state of the cluster. This status includes information on processes, roles, data distribution health, and storage engine metrics.

### Status JSON Structure
The status is generated by the cluster controller and can be accessed via `fdbcli` or by reading the special key `\xff\xff/status/json`.

*   **Cluster Object**: Contains high-level health, configuration, and workload metrics [fdbclient/Schemas.cpp:24-65]().
*   **Processes Object**: A map of all processes in the cluster, keyed by `machine_id` or `zone_id` [fdbclient/Schemas.cpp:70-98]().
*   **Roles**: Detailed metrics for specific roles (e.g., `storage`, `log`, `commit_proxy`) including disk usage and throughput [fdbclient/Schemas.cpp:99-142]().

```mermaid
graph TD
    subgraph "JSON Status Schema (Schemas.cpp)"
        Root["Status Root"]
        Cluster["cluster"]
        Processes["processes"]
        Workload["workload"]
    end

    Cluster --> Config["configuration"]
    Cluster --> Data["data"]
    Cluster --> Wiggler["storage_wiggler"]
    
    Processes --> ProcDetail["Process Detail<br/>(locality, class_type)"]
    ProcDetail --> Roles["roles<br/>(role, input_bytes, stored_bytes)"]
    
    Roles --> StorageMetrics["storage_metadata<br/>(storage_engine)"]
    Roles --> RocksMetrics["rocksdb_metrics"]
```

Sources:
- [fdbclient/Schemas.cpp:24-180]()
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc:5-155]()
- [documentation/sphinx/source/mr-status.rst:40-45]()

## Configuration Workflow

The process of changing the cluster configuration involves `fdbcli`, the `DatabaseConfiguration` parser, and a transaction that writes to the `\xff/conf/` keyspace.

1.  **Command Invocation**: User runs `configure` in `fdbcli` [documentation/sphinx/source/command-line-interface.rst:64-67]().
2.  **Parsing**: The command is parsed into a `DatabaseConfiguration` object [fdbclient/DatabaseConfiguration.cpp:315-400]().
3.  **Transactional Write**: A transaction is started to write the new configuration values to the `\xff/conf/` keyspace.
4.  **Recovery**: If the configuration change is fundamental (e.g., changing redundancy mode), it triggers a cluster recovery where the new configuration is applied by the Master and Cluster Controller [fdbserver/fdbserver.cpp]().

### Data Movement and Storage Wiggling
Configuration also controls background processes like the `perpetual_storage_wiggle`. This is used to migrate data between storage engines or perform maintenance by wiggling servers one by one [documentation/sphinx/source/command-line-interface.rst:112-133]().

```mermaid
sequenceDiagram
    participant CLI as fdbcli
    participant DB as DatabaseConfiguration
    participant TX as Transaction
    participant SK as System Keyspace (\xff/conf/)

    CLI->>DB: parse(configure command)
    DB-->>CLI: Config Object
    CLI->>TX: begin()
    TX->>SK: set(\xff/conf/storage_engine, "ssd-rocksdb-v1")
    TX->>SK: set(\xff/conf/redundancy, "triple")
    TX->>TX: commit()
    Note over TX, SK: Triggers Cluster Recovery
```

Sources:
- [fdbclient/DatabaseConfiguration.cpp:315-450]()
- [documentation/sphinx/source/command-line-interface.rst:64-133]()
- [fdbclient/SystemData.cpp:57-100]()

## Administrative Tools

| Tool | Purpose |
| :--- | :--- |
| `fdbcli` | Primary interface for `configure`, `status`, and `coordinators` commands [documentation/sphinx/source/command-line-interface.rst:9-30](). |
| `fdbbackup` | Controls backup jobs and manages backup metadata [documentation/sphinx/source/backups.rst:41-43](). |
| `fdbmonitor` | Process manager that starts and restarts `fdbserver` instances [documentation/sphinx/source/administration.rst:67-71](). |

Sources:
- [documentation/sphinx/source/command-line-interface.rst:1-133]()
- [documentation/sphinx/source/administration.rst:25-80]()
- [documentation/sphinx/source/backups.rst:38-55]()

---

# Page: Data Distribution

# Data Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/data-distributor-internals.md](design/data-distributor-internals.md)
- [design/shard-encode-location-metadata.md](design/shard-encode-location-metadata.md)
- [fdbcli/AdvanceVersionCommand.cpp](fdbcli/AdvanceVersionCommand.cpp)
- [fdbcli/AuditStorageCommand.cpp](fdbcli/AuditStorageCommand.cpp)
- [fdbcli/CheckMetadataEncodingCommand.cpp](fdbcli/CheckMetadataEncodingCommand.cpp)
- [fdbcli/DataDistributionCommand.cpp](fdbcli/DataDistributionCommand.cpp)
- [fdbcli/DebugCommands.cpp](fdbcli/DebugCommands.cpp)
- [fdbcli/ExcludeCommand.cpp](fdbcli/ExcludeCommand.cpp)
- [fdbcli/ExpensiveDataCheckCommand.cpp](fdbcli/ExpensiveDataCheckCommand.cpp)
- [fdbcli/GetAuditStatusCommand.cpp](fdbcli/GetAuditStatusCommand.cpp)
- [fdbcli/LocationMetadataCommand.cpp](fdbcli/LocationMetadataCommand.cpp)
- [fdbcli/RangeConfigCommand.cpp](fdbcli/RangeConfigCommand.cpp)
- [fdbcli/SetClassCommand.cpp](fdbcli/SetClassCommand.cpp)
- [fdbcli/Util.cpp](fdbcli/Util.cpp)
- [fdbserver/core/MoveKeys.cpp](fdbserver/core/MoveKeys.cpp)
- [fdbserver/core/ServerKnobs.cpp](fdbserver/core/ServerKnobs.cpp)
- [fdbserver/core/include/fdbserver/core/Knobs.h](fdbserver/core/include/fdbserver/core/Knobs.h)
- [fdbserver/core/include/fdbserver/core/QuietDatabase.h](fdbserver/core/include/fdbserver/core/QuietDatabase.h)
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp](fdbserver/datadistributor/DDRelocationQueue.actor.cpp)
- [fdbserver/datadistributor/DDRelocationQueue.h](fdbserver/datadistributor/DDRelocationQueue.h)
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp](fdbserver/datadistributor/DDTeamCollection.actor.cpp)
- [fdbserver/datadistributor/DDTxnProcessor.cpp](fdbserver/datadistributor/DDTxnProcessor.cpp)
- [fdbserver/datadistributor/DataDistribution.cpp](fdbserver/datadistributor/DataDistribution.cpp)
- [fdbserver/datadistributor/ExclusionTracker.h](fdbserver/datadistributor/ExclusionTracker.h)
- [fdbserver/datadistributor/MockGlobalState.cpp](fdbserver/datadistributor/MockGlobalState.cpp)
- [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h](fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h)

</details>



Data Distribution (DD) is the subsystem responsible for distributing data across storage servers in FoundationDB. It ensures that data is properly balanced, maintains replication requirements, and handles storage server failures by moving data to maintain redundancy. This system manages the lifetime of storage servers and decides which server is responsible for which key range.

For details on the specific mechanisms, see the child pages:
- [Team Collection](#4.1) — Organization of storage servers into redundancy units.
- [Shard Management](#4.2) — Tracking and splitting/merging of key ranges.
- [Data Movement](#4.3) — Orchestration of data relocation between servers.

## Core Architecture

The Data Distribution system consists of several key components working together to maintain data balance and availability:

Title: Data Distribution Component Interaction
```mermaid
graph TD
    DataDistributor["DataDistributor (fdbserver/datadistributor/DataDistributor.h)"]
    TeamCollection["DDTeamCollection (fdbserver/datadistributor/DDTeamCollection.actor.cpp)"]
    ShardTracker["DDShardTracker (fdbserver/datadistributor/DDShardTracker.actor.cpp)"]
    RelocationQueue["DDRelocationQueue (fdbserver/datadistributor/DDRelocationQueue.actor.cpp)"]
    MoveKeys["MoveKeys (fdbserver/core/MoveKeys.cpp)"]
    DDTxnProcessor["DDTxnProcessor (fdbserver/datadistributor/DDTxnProcessor.cpp)"]
    
    DataDistributor --> TeamCollection
    DataDistributor --> ShardTracker
    DataDistributor --> RelocationQueue
    RelocationQueue --> MoveKeys
    MoveKeys --> DDTxnProcessor
    DDTxnProcessor --> SystemKeys["System Keyspace (\xff/keyServers, \xff/serverKeys)"]

    StorageServers["Storage Servers"]
    MoveKeys -.-> StorageServers
```

**DataDistributor** is the central coordinator that monitors cluster health and orchestrates data movement [fdbserver/datadistributor/DataDistributor.h:38-45]().

**DDTeamCollection** manages the formation and selection of teams of storage servers that host data redundantly [fdbserver/datadistributor/DDTeamCollection.actor.cpp:96-100]().

**DDShardTracker** monitors shard metrics to determine when shards need to be split, merged, or relocated [design/data-distributor-internals.md:19-21]().

**DDRelocationQueue** prioritizes shard movement operations using the `RelocateShard` structure [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:77-96]().

**MoveKeys** performs the actual data movement and updates the system metadata [fdbserver/core/MoveKeys.cpp:34-37]().

**DDTxnProcessor** provides an abstraction for the Data Distributor to interact with the database, handling system key reads and metadata updates [fdbserver/datadistributor/DDTxnProcessor.cpp:46-50]().

Sources: [fdbserver/datadistributor/DataDistributor.h:38-45](), [fdbserver/datadistributor/DDTeamCollection.actor.cpp:96-100](), [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:77-96](), [fdbserver/core/MoveKeys.cpp:34-37](), [design/data-distributor-internals.md:5-35]()

## Team Management

Teams are groups of storage servers that together form a redundancy unit. FoundationDB maintains both server teams and machine teams to ensure proper fault tolerance across different failure domains.

Title: Team Management Entities
```mermaid
graph TD
    subgraph "Team Management (fdbserver/datadistributor/DDTeamCollection.h)"
        TeamCollection["DDTeamCollection"]
        ServerTeams["TCTeamInfo (Server Teams)"]
        MachineTeams["TCMachineTeamInfo (Machine Teams)"]
        Servers["TCServerInfo (Storage Servers)"]
        Machines["TCMachineInfo (Machine/Rack)"]
        ServerStatusMap["ServerStatusMap"]
        
        TeamCollection --> ServerTeams
        TeamCollection --> MachineTeams
        TeamCollection --> ServerStatusMap
        ServerTeams --> Servers
        MachineTeams --> Machines
        Servers --> Machines
    end
```

### Server Teams
A server team (`TCTeamInfo`) is a group of $k$ servers (where $k$ is the replication factor) that host the same key ranges [design/data-distributor-internals.md:13-14](). A team is healthy if all members are healthy and satisfy the replication policy [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:155-156]().

### Machine Teams
A machine team (`TCMachineTeamInfo`) is a group of $k$ machines. Each server team must reside on a machine team, ensuring that no two servers in a team share the same machine (failure domain) [design/data-distributor-internals.md:15-16]().

For details, see [Team Collection](#4.1).

Sources: [design/data-distributor-internals.md:9-18](), [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:140-171]()

## Shard Management and Tracking

A shard is a key range maintained by a server team. The `DDShardTracker` monitors these ranges to ensure they remain within size and traffic limits [design/data-distributor-internals.md:19-20]().

- **Shard Metrics**: The system tracks bytes, read/write bandwidth, and IOPS per shard to detect "hot" shards [fdbserver/core/include/fdbserver/core/Knobs.h:150-160]().
- **Dynamic Bounds**: Shard size boundaries are dynamically calculated based on total database size, governed by knobs like `MIN_SHARD_BYTES` and `MAX_SHARD_BYTES` [fdbserver/core/include/fdbserver/core/Knobs.h:152-165]().

For details, see [Shard Management](#4.2).

Sources: [design/data-distributor-internals.md:19-20](), [fdbserver/core/include/fdbserver/core/Knobs.h:150-165]()

## Data Movement Process

When the system determines a shard must move (due to failure, over-utilization, or maintenance), it enters the `DDRelocationQueue`.

Title: Data Movement Logic Flow
```mermaid
sequenceDiagram
    participant Queue as DDRelocationQueue
    participant Processor as DDTxnProcessor
    participant MK as MoveKeys (fdbserver/core/MoveKeys.cpp)
    participant SK as SystemKeys (\xff/keyServers)

    Queue->>Processor: getSourceServersForRange()
    Processor-->>Queue: Source Server IDs
    Queue->>MK: moveKeys()
    MK->>SK: Update \xff/keyServers (Src/Dest)
    MK->>SK: Update \xff/serverKeys (Assign to Dest)
    Note over MK, SK: Data is copied between SS
    MK->>SK: Update \xff/keyServers (Finalize)
```

### Relocation Priorities
Movement is prioritized by the `DataMovementReason` [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-64]():
1. **TEAM_FAILED**: Highest priority to restore redundancy [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:82-92]().
2. **REBALANCE**: Lower priority movement for disk or read balancing [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-60]().

### MoveKeys Lock
To prevent race conditions between multiple Data Distributors, all metadata changes require holding the `moveKeysLock` (`\xff/moveKeysLock/Owner`) [design/data-distributor-internals.md:31-33]().

For details, see [Data Movement](#4.3).

Sources: [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-96](), [fdbserver/core/MoveKeys.cpp:75-81](), [design/data-distributor-internals.md:25-33](), [fdbserver/datadistributor/DDTxnProcessor.cpp:69-72]()

## System Metadata

Data distribution relies on specific system keys to track state:

| Sub-space | Purpose | Code Reference |
|:---|:---|:---|
| `\xff/keyServers/` | Maps key ranges to source and destination server teams. | [design/data-distributor-internals.md:29]() |
| `\xff/serverKeys/` | Records all shards a specific server is responsible for. | [design/data-distributor-internals.md:27]() |
| `\xff/moveKeysLock/` | Distributed lock ensuring only one DD moves data at a time. | [design/data-distributor-internals.md:31]() |
| `\xff/serverList/` | List of all storage servers in the cluster. | [fdbserver/datadistributor/DDTxnProcessor.cpp:105-109]() |

Sources: [design/data-distributor-internals.md:25-35](), [fdbserver/datadistributor/DDTxnProcessor.cpp:105-112]()

---

# Page: Team Collection

# Team Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/consistency-scan.rst](documentation/sphinx/source/consistency-scan.rst)
- [documentation/sphinx/source/operations.rst](documentation/sphinx/source/operations.rst)
- [documentation/sphinx/source/perpetual-storage-wiggle.rst](documentation/sphinx/source/perpetual-storage-wiggle.rst)
- [documentation/sphinx/source/release-notes/release-notes-710.rst](documentation/sphinx/source/release-notes/release-notes-710.rst)
- [documentation/sphinx/source/release-notes/release-notes-720.rst](documentation/sphinx/source/release-notes/release-notes-720.rst)
- [documentation/sphinx/source/release-notes/release-notes-730.rst](documentation/sphinx/source/release-notes/release-notes-730.rst)
- [documentation/sphinx/source/tss.rst](documentation/sphinx/source/tss.rst)
- [fdbserver/core/MoveKeys.cpp](fdbserver/core/MoveKeys.cpp)
- [fdbserver/core/ServerKnobs.cpp](fdbserver/core/ServerKnobs.cpp)
- [fdbserver/core/include/fdbserver/core/Knobs.h](fdbserver/core/include/fdbserver/core/Knobs.h)
- [fdbserver/core/include/fdbserver/core/QuietDatabase.h](fdbserver/core/include/fdbserver/core/QuietDatabase.h)
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp](fdbserver/datadistributor/DDRelocationQueue.actor.cpp)
- [fdbserver/datadistributor/DDRelocationQueue.h](fdbserver/datadistributor/DDRelocationQueue.h)
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp](fdbserver/datadistributor/DDTeamCollection.actor.cpp)
- [fdbserver/datadistributor/DDTxnProcessor.cpp](fdbserver/datadistributor/DDTxnProcessor.cpp)
- [fdbserver/datadistributor/DataDistribution.cpp](fdbserver/datadistributor/DataDistribution.cpp)
- [fdbserver/datadistributor/ExclusionTracker.h](fdbserver/datadistributor/ExclusionTracker.h)
- [fdbserver/datadistributor/MockGlobalState.cpp](fdbserver/datadistributor/MockGlobalState.cpp)
- [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h](fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h)
- [tests/KVStoreTest.txt](tests/KVStoreTest.txt)

</details>



Team Collection is a core component of FoundationDB's data distribution system responsible for organizing storage servers into teams that collectively store data. It ensures data is properly replicated across the cluster while maintaining availability, fault tolerance, and balanced load distribution.

This document explains how FoundationDB manages storage server teams, how teams are formed, selected, and monitored. For information about the overall data distribution process, see [Data Distribution](#4).

The primary implementation is in the `DDTeamCollection` class, which manages the organization of storage servers into teams and handles team formation, selection, and health monitoring.

## Core Concepts

Team Collection manages several key abstractions:

- **Storage Server (`TCServerInfo`)**: Individual server that stores a portion of the database. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:37-133]()
- **Server Team (`TCTeamInfo`)**: Group of storage servers that collectively store replicated data. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:184-230]()
- **Machine (`TCMachineInfo`)**: Physical or virtual machine hosting one or more storage servers. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:135-183]()
- **Machine Team (`TCMachineTeamInfo`)**: Group of machines that host server teams. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:184-230]()

Server teams are the foundation of FoundationDB's fault tolerance. Each piece of data is stored on multiple storage servers forming a team, ensuring redundancy and availability even if some servers fail.

Sources: [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:37-230]()

## System Architecture

The following diagram illustrates the key components of the Team Collection system and their relationships:

```mermaid
classDiagram
    class DDTeamCollection {
        -server_info: Map<UID, TCServerInfo>
        -teams: Vector<TCTeamInfo>
        -machineTeams: Vector<TCMachineTeamInfo>
        -machineLocalityMap: LocalityMap<UID>
        +buildTeams()
        +getTeam(GetTeamRequest)
        +checkBuildTeams()
        +interruptableBuildTeams()
    }
    
    class TCServerInfo {
        -id: UID
        -teams: Vector<TCTeamInfo>
        -metrics: ErrorOr<GetStorageMetricsReply>
        -machine: TCMachineInfo
        +isHealthy()
        +getStorageQueueSize()
        +hasHealthyAvailableSpace()
        +updateServerMetrics()
    }
    
    class TCTeamInfo {
        -servers: Vector<TCServerInfo>
        -machineTeam: TCMachineTeamInfo
        -healthy: bool
        -priority: int
        -eligibilityCounter: EligibilityCounter
        +isHealthy()
        +getMinAvailableSpace()
        +getLoadBytes()
        +getLongestStorageQueueSize()
    }
    
    class TCMachineInfo {
        -serversOnMachine: Vector<TCServerInfo>
        -machineTeams: Vector<TCMachineTeamInfo>
        -machineID: StringRef
        -localityEntry: LocalityEntry
    }
    
    class TCMachineTeamInfo {
        -machines: Vector<TCMachineInfo>
        -serverTeams: Vector<TCTeamInfo>
        -machineIDs: Vector<StringRef>
        -_id: UID
    }
    
    class IDataDistributionTeam {
        <<interface>>
        +getLastKnownServerInterfaces()
        +getServerIDs()
        +getLoadBytes()
        +getMinAvailableSpace()
        +isHealthy()
        +hasHealthyAvailableSpace()
    }
    
    TCTeamInfo --|> IDataDistributionTeam: implements

    DDTeamCollection "1" --> "*" TCServerInfo: manages
    DDTeamCollection "1" --> "*" TCTeamInfo: manages
    DDTeamCollection "1" --> "*" TCMachineInfo: manages
    DDTeamCollection "1" --> "*" TCMachineTeamInfo: manages
    TCServerInfo "1" --> "*" TCTeamInfo: member of
    TCServerInfo "1" --> "1" TCMachineInfo: hosted on
    TCTeamInfo "*" --> "1" TCMachineTeamInfo: hosted on
    TCMachineInfo "*" --> "1..n" TCMachineTeamInfo: member of
```

Sources: [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:205-669](), [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:37-230](), [fdbserver/datadistributor/DataDistributionTeam.h:57-98]()

## Team Collection Components

### DDTeamCollection

The main controller class that manages the organization of storage servers into teams. It maintains the collection of servers, teams, and handles team formation, selection, and health monitoring. There are typically two team collections in a cluster - one for the primary datacenter and another for the remote datacenter in a multi-DC setup. [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:205-669]()

Key responsibilities:
- Building server teams and machine teams via `buildTeams()`. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:171-183]()
- Selecting optimal teams for data placement via `getTeam()`. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:338-437]()
- Monitoring team health and reacting to failures. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:77-104]()
- Managing server recruitment and removal. [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:201-202]()

Sources: [fdbserver/datadistributor/DDTeamCollection.actor.cpp:206-669](), [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:205-669]()

### TCServerInfo

Represents a storage server in the team collection. Key methods include:
- `updateServerMetrics()`: Updates metrics from the storage server. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:80-82]()
- `hasHealthyAvailableSpace()`: Checks if the server has enough available space. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:111-113]()
- `getStorageQueueSize()`: Gets the current storage queue size. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:116-118]()

Sources: [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:37-133]()

### TCTeamInfo

Represents a team of storage servers that collectively store replicated data. This class implements the `IDataDistributionTeam` interface. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:184-230]() Key methods include:
- `getLoadBytes()`: Gets the total load on the team. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:214-216]()
- `getMinAvailableSpace()`: Gets the minimum available space across servers. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:218-220]()
- `getLongestStorageQueueSize()`: Gets the longest storage queue among servers. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:222-224]()

Sources: [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:184-230]()

## Team Formation Process

Team Collection builds teams according to the configured replication policy. The process is implemented in `interruptableBuildTeams` and `buildTeams`. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:171-183]()

```mermaid
flowchart TD
    Start["interruptableBuildTeams()"] --> AddSubset["addSubsetOfEmergencyTeams()"]
    AddSubset --> BuildTeams["buildTeams()"]
    
    BuildTeams --> CheckNeed["Check Need for Teams"]
    CheckNeed --> NeedTeams{"Need More Teams?"}
    NeedTeams -- "Yes" --> SelectServers["Select Available Servers"]
    NeedTeams -- "No" --> End["End Team Building"]
    
    SelectServers --> ValidatePolicy["Validate Against Replication Policy"]
    ValidatePolicy --> PolicyMet{"Policy Met?"}
    PolicyMet -- "Yes" --> CreateTeam["createTeam()"]
    PolicyMet -- "No" --> SelectServers
    
    CreateTeam --> AddTeam["addTeam()"]
    AddTeam --> CreateMachineTeam["createMachineTeam()"]
    CreateMachineTeam --> CheckNeed
```

Key aspects:
1. **Replication Policy**: Enforced by `replicationCheck` to ensure fault tolerance (e.g., one server per zone). [fdbserver/datadistributor/DDTeamCollection.actor.cpp:688-796]()
2. **Emergency Teams**: `addSubsetOfEmergencyTeams` provides a minimum viable set of teams at startup. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:172-175]()

Sources: [fdbserver/datadistributor/DDTeamCollection.actor.cpp:156-170](), [fdbserver/datadistributor/DDTeamCollection.actor.cpp:688-796]()

## Team Selection Algorithm

When selecting a team for a shard, `DDTeamCollection::getTeam` is called. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:338-437]()

```mermaid
flowchart TD
    Request["getTeam(GetTeamRequest)"] --> CheckBuild["checkBuildTeams()"]
    CheckBuild --> ReadyCheck{"readyToStart?"}
    ReadyCheck -- "No" --> FindExisting["findTeamFromServers()"]
    ReadyCheck -- "Yes" --> UpdatePivot["updateTeamPivotValues()"]
    
    UpdatePivot --> TeamSelect{"teamSelect?"}
    TeamSelect -- "WANT_COMPLETE_SRCS" --> FindHealthy["findTeamFromServers(wantHealthy=true)"]
    TeamSelect -- "WANT_TRUE_BEST" --> GetBestTeam["getBestTeam()"]
    TeamSelect -- "ANY" --> RandomTeams["Select Random Teams"]
    
    FindHealthy -- "Found" --> ReturnTeam["Return Team"]
    FindHealthy -- "Not Found" --> Continue
    
    GetBestTeam --> CheckShardLimit{"preferWithinShardLimit?"}
    CheckShardLimit -- "Yes" --> TryWithLimit["Try with shard limit"]
    CheckShardLimit -- "No" --> TryWithoutLimit["Try without shard limit"]
    TryWithLimit -- "Found" --> ReturnTeam
    TryWithLimit -- "Not Found" --> TryWithoutLimit
    TryWithoutLimit --> ReturnTeam
    
    RandomTeams --> ScoreTeams["Score and select best team"]
    ScoreTeams --> ReturnTeam
```

Selection Criteria:
- **Eligibility Counters**: `EligibilityCounter` tracks metrics like `LOW_CPU` and `LOW_DISK_UTIL`. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:51-77]()
- **Storage Queue Awareness**: Avoids teams with long queues using `getLongestStorageQueueSize()`. [fdbserver/datadistributor/include/fdbserver/datadistributor/TCInfo.h:222-224]()
- **Load Balancing**: Prefers lower disk or read utilization based on `GetTeamRequest`. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:51-57]()

Sources: [fdbserver/datadistributor/DDTeamCollection.actor.cpp:338-681](), [fdbserver/datadistributor/DataDistributionTeam.h:140-230]()

## Perpetual Storage Wiggle

Perpetual storage wiggle forces the data distributor to constantly build new teams by wiggling servers one by one. [documentation/sphinx/source/perpetual-storage-wiggle.rst:15-25]()

```mermaid
flowchart TD
    Start["StorageWiggler"] --> CheckPause{"pauseWiggle?"}
    CheckPause -- "Yes" --> Wait["Wait for unpause"]
    CheckPause -- "No" --> SelectServer["getNextServerId()"]
    
    SelectServer --> ServerCheck{"Server available?"}
    ServerCheck -- "No" --> Wait
    ServerCheck -- "Yes" --> StartWiggle["startWiggle()"]
    
    StartWiggle --> UpdateMetadata["Update wiggle metrics"]
    UpdateMetadata --> MoveData["Trigger relocations"]
    MoveData --> WaitComplete["Wait for completion"]
    WaitComplete --> FinishWiggle["finishWiggle()"]
    FinishWiggle --> CheckPause
```

Key behaviors:
- **Health Awareness**: Pauses wiggle if the cluster is unhealthy (e.g., not enough available disk space). [documentation/sphinx/source/release-notes/release-notes-730.rst:92]()
- **TSS Awareness**: Can pause wiggling when TSS (Testing Storage Server) count targets are met. [documentation/sphinx/source/release-notes/release-notes-730.rst:104]()
- **Rebalance State**: Multiple servers can be in a rebalance state during wiggling if configured. [documentation/sphinx/source/release-notes/release-notes-710.rst:120]()

Sources: [documentation/sphinx/source/perpetual-storage-wiggle.rst:1-64](), [fdbserver/datadistributor/DDTeamCollection.actor.cpp:83-86]()

## Configuration Parameters

Key knobs affecting Team Collection:

| Parameter | Description |
|-----------|-------------|
| `DD_TEAM_LOW_CPU_UTILIZATION` | Threshold for `LOW_CPU` eligibility. |
| `DD_TEAM_LOW_DISK_UTILIZATION` | Threshold for `LOW_DISK_UTIL` eligibility. |
| `DD_CHECK_INVALID_LOCALITY_DELAY` | Delay for checking invalid localities. [fdbserver/datadistributor/DDTeamCollection.actor.cpp:103]() |
| `DD_REMOVE_MAINTENANCE_ON_FAILURE` | Removes maintenance mode if external failure occurs. [documentation/sphinx/source/release-notes/release-notes-710.rst:36]() |
| `DD_QUEUE_MAX_KEY_SERVERS` | Limit for key server entries fetched. [fdbserver/datadistributor/DDTxnProcessor.cpp:87]() |

Sources: [fdbserver/core/ServerKnobs.cpp:145-165](), [fdbserver/core/include/fdbserver/core/Knobs.h:136-155]()

## Interaction with Data Distribution

Team Collection provides the mapping layer for the Data Distributor. When a shard needs to move, the `DDRelocationQueue` requests a team from `DDTeamCollection`. [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:82-96]() The actual movement is then handled by `MoveKeys`. [fdbserver/core/MoveKeys.cpp:75-181]()

Sources: [fdbserver/datadistributor/DataDistribution.cpp:40-41](), [fdbserver/datadistributor/DDTxnProcessor.cpp:69-122]()

---

# Page: Shard Management

# Shard Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/data-distributor-internals.md](design/data-distributor-internals.md)
- [design/shard-encode-location-metadata.md](design/shard-encode-location-metadata.md)
- [fdbcli/AdvanceVersionCommand.cpp](fdbcli/AdvanceVersionCommand.cpp)
- [fdbcli/AuditStorageCommand.cpp](fdbcli/AuditStorageCommand.cpp)
- [fdbcli/CheckMetadataEncodingCommand.cpp](fdbcli/CheckMetadataEncodingCommand.cpp)
- [fdbcli/DataDistributionCommand.cpp](fdbcli/DataDistributionCommand.cpp)
- [fdbcli/DebugCommands.cpp](fdbcli/DebugCommands.cpp)
- [fdbcli/ExcludeCommand.cpp](fdbcli/ExcludeCommand.cpp)
- [fdbcli/ExpensiveDataCheckCommand.cpp](fdbcli/ExpensiveDataCheckCommand.cpp)
- [fdbcli/GetAuditStatusCommand.cpp](fdbcli/GetAuditStatusCommand.cpp)
- [fdbcli/LocationMetadataCommand.cpp](fdbcli/LocationMetadataCommand.cpp)
- [fdbcli/RangeConfigCommand.cpp](fdbcli/RangeConfigCommand.cpp)
- [fdbcli/SetClassCommand.cpp](fdbcli/SetClassCommand.cpp)
- [fdbcli/Util.cpp](fdbcli/Util.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbserver/core/MoveKeys.cpp](fdbserver/core/MoveKeys.cpp)
- [fdbserver/core/ServerKnobs.cpp](fdbserver/core/ServerKnobs.cpp)
- [fdbserver/core/include/fdbserver/core/Knobs.h](fdbserver/core/include/fdbserver/core/Knobs.h)
- [fdbserver/core/include/fdbserver/core/QuietDatabase.h](fdbserver/core/include/fdbserver/core/QuietDatabase.h)
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp](fdbserver/datadistributor/DDRelocationQueue.actor.cpp)
- [fdbserver/datadistributor/DDRelocationQueue.h](fdbserver/datadistributor/DDRelocationQueue.h)
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp](fdbserver/datadistributor/DDTeamCollection.actor.cpp)
- [fdbserver/datadistributor/DDTxnProcessor.cpp](fdbserver/datadistributor/DDTxnProcessor.cpp)
- [fdbserver/datadistributor/DataDistribution.cpp](fdbserver/datadistributor/DataDistribution.cpp)
- [fdbserver/datadistributor/ExclusionTracker.h](fdbserver/datadistributor/ExclusionTracker.h)
- [fdbserver/datadistributor/MockGlobalState.cpp](fdbserver/datadistributor/MockGlobalState.cpp)
- [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h](fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h)

</details>



This page documents how FoundationDB manages shards—the fundamental unit of data distribution. Shard management involves tracking, splitting, merging, and moving key ranges across storage servers to maintain balanced data distribution. This process is primarily managed by the Data Distributor (DD) using the `keyServers` system keyspace and the `DDShardTracker`.

## Architecture Overview

The Data Distributor maintains a global view of data distribution by monitoring shard metrics and orchestrating movements through the `DDRelocationQueue`.

```mermaid
graph TD
    subgraph "Data Distributor (DD)"
        DST["DDShardTracker<br/>(fdbserver/datadistributor/DDShardTracker.actor.cpp)"]
        DRQ["DDRelocationQueue<br/>(fdbserver/datadistributor/DDRelocationQueue.actor.cpp)"]
        DTP["DDTxnProcessor<br/>(fdbserver/datadistributor/DDTxnProcessor.cpp)"]
    end

    subgraph "System Keyspace (Storage)"
        KS["keyServers sub-space<br/>\xff/keyServers/"]
        SK["serverKeys sub-space<br/>\xff/serverKeys/"]
    end

    DST -->|"RelocateShard Request"| DRQ
    DRQ -->|"MoveKeys Transaction"| DTP
    DTP -->|"Update Metadata"| KS
    DTP -->|"Update Metadata"| SK
```

Sources:
- [fdbserver/datadistributor/DataDistribution.cpp:38-42]()
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:35-42]()
- [design/data-distributor-internals.md:21-31]()

## The keyServers Keyspace

The `keyServers` keyspace is the authoritative mapping of key ranges to the storage servers that host them. It is stored within the system keyspace starting with the `\xff/keyServers/` prefix.

### Key and Value Format
The mapping is stored as: `\xff/keyServers/[start_key] := [Value]`.
Two consecutive start keys, `k1` and `k2`, define the shard range `[k1, k2)`.

The value encoding has evolved over protocol versions:
1. **Legacy**: A list of source `UID`s and destination `UID`s.
2. **Tag Encoding**: Uses `Tag`s instead of `UID`s to reduce size when `TAG_ENCODE_KEY_SERVERS` is enabled.
3. **Shard ID Encoding**: Adds `srcID` and `destID` to track specific data movement operations.

| Field | Type | Description |
| :--- | :--- | :--- |
| `src` | `vector<UID>` | Servers currently responsible for the shard. |
| `dest` | `vector<UID>` | Servers that are targets of an in-flight data move. |
| `srcID` | `UID` | Unique ID for the current shard version. |
| `destID` | `UID` | Unique ID for the destination shard during movement. |

Sources:
- [fdbclient/include/fdbclient/SystemData.h:93-101]()
- [fdbclient/SystemData.cpp:57-75]()
- [fdbclient/SystemData.cpp:100-109]()
- [design/data-distributor-internals.md:29-31]()

## Shard Tracking and Relocation

Shard management is driven by `RelocateShard` requests generated when shards become too large, too small, or when servers fail.

### Relocation Reasons and Priorities
The `DataMovementReason` enum determines the priority of a relocation in the `DDRelocationQueue`.

| Priority Class | Reasons |
| :--- | :--- |
| **Critical** | `TEAM_FAILED`, `TEAM_0_LEFT`, `RECOVER_MOVE` |
| **High** | `TEAM_1_LEFT`, `TEAM_2_LEFT` |
| **Normal** | `SPLIT_SHARD`, `MERGE_SHARD`, `TEAM_UNHEALTHY` |
| **Maintenance** | `PERPETUAL_STORAGE_WIGGLE`, `REBALANCE_UNDERUTILIZED_TEAM` |

Sources:
- [fdbclient/include/fdbclient/SystemData.h:53-77]()
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-75]()
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:104-116]()

### The Relocation Process
Relocation is managed by the `DDRelocationQueue`, which converts `RelocateShard` requests into `RelocateData` objects.

```mermaid
sequenceDiagram
    participant DST as DDShardTracker
    participant DRQ as DDRelocationQueue
    participant DTP as DDTxnProcessor
    participant MK as MoveKeys

    DST->>DRQ: RelocateShard(keys, reason)
    DRQ->>DRQ: Prioritize in RelocateData set
    DRQ->>DTP: getSourceServersForRange(keys)
    DTP-->>DRQ: Returns current src servers
    DRQ->>MK: moveKeys(keys, destinationTeam)
    MK->>DTP: updateReplicaKeys()
    DTP-->>MK: Commit Transaction
```

Sources:
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:82-96]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:69-73]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:124-126]()
- [fdbserver/core/MoveKeys.cpp:34-37]()

## Metadata Encoding and Validation

To ensure the integrity of the sharding metadata, FoundationDB provides "Audit Storage" capabilities. This allows the system to verify that the physical location of data matches the metadata in `keyServers`.

### Audit Types
The `AuditType` enum defines different validation routines:
- `ValidateHA`: Ensures data is distributed across different failure domains.
- `ValidateReplica`: Checks if the correct number of replicas exist.
- `ValidateLocationMetadata`: Verifies the consistency of the `keyServers` keyspace itself.
- `ValidateStorageServerShard`: Cross-references storage server local state with global DD state.

### Implementation Functions
- `decodeKeyServersValue`: Handles multi-version decoding of shard metadata, including `Tag` to `UID` mapping [fdbclient/SystemData.cpp:118-172]().
- `getSourceServerInterfacesForRange`: Fetches the actual network interfaces for servers hosting a specific range [fdbserver/datadistributor/DDTxnProcessor.cpp:124-182]().

Sources:
- [fdbclient/include/fdbclient/SystemData.h:43-50]()
- [fdbclient/include/fdbclient/SystemData.h:138-156]()
- [fdbcli/GetAuditStatusCommand.cpp:138-175]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:124-182]()

## Server-Specific Tracking (serverKeys)

While `keyServers` provides a global range-to-server map, the `serverKeys` keyspace provides a server-centric view: `\xff/serverKeys/[serverID]/[start_key]`.

This sub-space is used during server recovery and to verify which shards a specific storage server should be hosting. When a shard is unassigned from a server, the function `unassignServerKeys` is called to update this metadata and coalesce adjacent empty ranges [fdbserver/core/MoveKeys.cpp:75-181]().

Sources:
- [fdbserver/core/MoveKeys.cpp:75-81]()
- [fdbserver/core/MoveKeys.cpp:157-162]()
- [design/data-distributor-internals.md:27-28]()

## Configuration and Knobs

Shard management behavior is heavily influenced by `ServerKnobs`:
- `DD_QUEUE_MAX_KEY_SERVERS`: Limits the number of shards processed in a single relocation batch [fdbserver/datadistributor/DDTxnProcessor.cpp:87-89]().
- `MOVE_SHARD_KRM_ROW_LIMIT`: Controls the transaction size when updating range metadata [fdbserver/datadistributor/DDTxnProcessor.cpp:139-140]().
- `PRIORITY_*`: Defines the integer priority values for different `DataMovementReason` types [fdbserver/core/ServerKnobs.cpp:145-165]().

Sources:
- [fdbserver/core/ServerKnobs.cpp:145-165]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:87-89]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:139-140]()

---

# Page: Data Movement

# Data Movement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/crc32/CMakeLists.txt](contrib/crc32/CMakeLists.txt)
- [contrib/libb64/CMakeLists.txt](contrib/libb64/CMakeLists.txt)
- [contrib/md5/CMakeLists.txt](contrib/md5/CMakeLists.txt)
- [fdbclient/BulkLoading.cpp](fdbclient/BulkLoading.cpp)
- [fdbclient/DataDistributionConfig.cpp](fdbclient/DataDistributionConfig.cpp)
- [fdbclient/JsonBuilder.cpp](fdbclient/JsonBuilder.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/TagThrottle.cpp](fdbclient/TagThrottle.cpp)
- [fdbclient/WriteMap.cpp](fdbclient/WriteMap.cpp)
- [fdbclient/include/fdbclient/BulkLoading.h](fdbclient/include/fdbclient/BulkLoading.h)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbclient/include/fdbclient/WriteMap.h](fdbclient/include/fdbclient/WriteMap.h)
- [fdbrpc/HTTP.cpp](fdbrpc/HTTP.cpp)
- [fdbrpc/HTTPServer.cpp](fdbrpc/HTTPServer.cpp)
- [fdbserver/core/MoveKeys.cpp](fdbserver/core/MoveKeys.cpp)
- [fdbserver/core/ServerKnobs.cpp](fdbserver/core/ServerKnobs.cpp)
- [fdbserver/core/include/fdbserver/core/Knobs.h](fdbserver/core/include/fdbserver/core/Knobs.h)
- [fdbserver/core/include/fdbserver/core/QuietDatabase.h](fdbserver/core/include/fdbserver/core/QuietDatabase.h)
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp](fdbserver/datadistributor/DDRelocationQueue.actor.cpp)
- [fdbserver/datadistributor/DDRelocationQueue.h](fdbserver/datadistributor/DDRelocationQueue.h)
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp](fdbserver/datadistributor/DDTeamCollection.actor.cpp)
- [fdbserver/datadistributor/DDTxnProcessor.cpp](fdbserver/datadistributor/DDTxnProcessor.cpp)
- [fdbserver/datadistributor/DataDistribution.cpp](fdbserver/datadistributor/DataDistribution.cpp)
- [fdbserver/datadistributor/ExclusionTracker.h](fdbserver/datadistributor/ExclusionTracker.h)
- [fdbserver/datadistributor/MockGlobalState.cpp](fdbserver/datadistributor/MockGlobalState.cpp)
- [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h](fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h)

</details>



This page describes how FoundationDB moves data between storage servers in a cluster. Data movement is a critical operation that happens during normal operation to maintain data balance, improve performance, and handle infrastructure changes. This document covers the mechanisms, components, and processes involved in data movement.

For information about decisions regarding when to move data, see [Data Distribution](#4). For details about storage server teams that data is moved between, see [Team Collection](#4.1).

## Overview

Data movement is the process of relocating key-ranges (shards) from one set of storage servers to another. This operation is fundamental to FoundationDB's ability to:

1. Balance data across the cluster
2. Respond to storage server failures
3. Handle dynamic capacity changes
4. Accommodate storage server maintenance (including storage wiggle)
5. Optimize read/write performance distribution

The data movement operation ensures atomic, consistent transfers while the database remains available for transactions. The system uses a combination of metadata updates and data transfers to achieve this, with careful coordination to maintain consistency.

Sources:
- [fdbserver/datadistributor/DataDistribution.cpp:1-60]()
- [fdbserver/core/MoveKeys.cpp:1-40]()

## Data Movement Components

```mermaid
flowchart TD
    subgraph "Data Distribution System"
        DD["DataDistributor"]
        RQ["DDRelocationQueue"]
        ST["DDShardTracker"]
        MK["MoveKeys"]
        DTP["DDTxnProcessor"]
    end
    
    subgraph "Metadata Components"
        RS["RelocateShard"]
        DM["DataMove"]
        DMMD["DataMoveMetaData"]
    end
    
    subgraph "Storage"
        SS["StorageServers"]
        KS["KeyServers Metadata"]
        SK["ServerKeys Metadata"]
    end
    
    DD -->|"creates"| RS
    ST -->|"detects imbalance"| DD
    RS -->|"added to"| RQ
    RQ -->|"processes"| DM
    DM -->|"contains"| DMMD
    DM -->|"executed by"| MK
    MK -->|"uses"| DTP
    DTP -->|"updates"| KS
    DTP -->|"updates"| SK
    MK -->|"transfers data to"| SS
```

Data Movement Components

Sources:
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:77-96]()
- [fdbserver/datadistributor/DataDistribution.cpp:173-210]()
- [fdbserver/core/MoveKeys.cpp:34-182]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:46-182]()

### Key Components:

1. **RelocateShard**: Represents a request to move a shard to a new set of servers, containing the key range, priority, and the specific `DataMovementReason` [fdbserver/datadistributor/DataDistribution.cpp:74-81]().
2. **DataMove**: Tracks the state of a data movement operation, including validation logic for shards and metadata ranges [fdbserver/datadistributor/DataDistribution.cpp:173-210]().
3. **DDRelocationQueue**: Manages the priority-ordered set of `RelocateData` objects, tracking work factors and managing concurrency [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:77-129]().
4. **MoveKeys**: Implements the logic to change the ownership of keys. It handles the transition of shards between servers and manages checkpointing for physical moves [fdbserver/core/MoveKeys.cpp:65-182]().
5. **DDTxnProcessor**: An abstraction used by Data Distribution to interact with the database, providing functions to get source servers for ranges and update replica keys [fdbserver/datadistributor/DDTxnProcessor.cpp:69-186]().

Sources:
- [fdbserver/datadistributor/DataDistribution.cpp:74-81]()
- [fdbserver/datadistributor/DataDistribution.cpp:173-210]()
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:77-129]()
- [fdbserver/core/MoveKeys.cpp:65-182]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:69-186]()

## Reasons for Data Movement

Data moves are categorized by `DataMovementReason`, which dictates the priority and urgency of the relocation.

| Data Movement Reason | Description | File Reference |
|----------------------|-------------|----------------|
| `TEAM_FAILED` | Server failure requiring immediate relocation | [fdbclient/include/fdbclient/SystemData.h:69-69]() |
| `TEAM_0_LEFT` | No healthy servers left in a team | [fdbclient/include/fdbclient/SystemData.h:70-70]() |
| `REBALANCE_OVERUTILIZED_TEAM` | Balance disk utilization | [fdbclient/include/fdbclient/SystemData.h:57-57]() |
| `PERPETUAL_STORAGE_WIGGLE` | Routine maintenance and hardware replacement | [fdbclient/include/fdbclient/SystemData.h:60-60]() |
| `SPLIT_SHARD` / `MERGE_SHARD` | Adjusting shard boundaries for size/load | [fdbclient/include/fdbclient/SystemData.h:71-71]() |

Sources:
- [fdbclient/include/fdbclient/SystemData.h:53-77]()
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-75]()

## Data Movement Process

FoundationDB uses a specific workflow to ensure that data is moved safely and that the `keyServers` metadata accurately reflects the location of data.

```mermaid
sequenceDiagram
    participant DD as "DataDistributor"
    participant RQ as "DDRelocationQueue"
    participant MK as "MoveKeys"
    participant DTP as "DDTxnProcessor"
    participant SS as "StorageServers"

    DD->>RQ: queueRelocation(RelocateShard)
    RQ->>MK: startMoveKeys(DataMoveId)
    MK->>DTP: getSourceServersForRange(keys)
    DTP-->>MK: List of Source UIDs
    MK->>DTP: updateReplicaKeys(destServers)
    Note over MK, DTP: Sets keyServers metadata
    MK->>SS: fetchKeys (Destination fetches from Source)
    SS-->>MK: Fetch Complete
    MK->>MK: finishMoveKeys()
    Note over MK: Unassigns keys from source servers
```

Data Movement Process Flow

The process relies on `keyServers` metadata stored in the system keyspace. The value of a `keyServers` key encodes the source and destination server IDs, as well as the specific `shard id` if `ShardEncodeLocationMetaData` is enabled [fdbclient/SystemData.cpp:97-109]().

Sources:
- [fdbserver/datadistributor/DDTxnProcessor.cpp:69-122]()
- [fdbserver/core/MoveKeys.cpp:75-182]()
- [fdbclient/SystemData.cpp:97-109]()

## Metadata and Types

### DataMoveMetaData
This structure (often referred to as `meta` in `DataMove`) tracks the participants in a move. It includes `src` and `dest` server lists.
- **Logical Move**: Standard movement of data via the transaction log and storage server fetch mechanism [fdbclient/include/fdbclient/SystemData.h:44-44]().
- **Physical Move**: Used for optimizations like storage wiggle or bulk loading where physical files/checkpoints may be involved [fdbclient/include/fdbclient/SystemData.h:45-48]().

### Shard IDs
The system uses `anonymousShardId` (0x666666, 0x88888888) as a recognized constant during debugging or when physical shard moves are disabled [fdbclient/SystemData.cpp:64-66]().

Sources:
- [fdbclient/include/fdbclient/SystemData.h:43-50]()
- [fdbclient/SystemData.cpp:64-68]()

## Bulk Loading and Data Movement

Bulk loading integrates with the data movement subsystem by defining specific `DataMoveType` values such as `LOGICAL_BULKLOAD` and `PHYSICAL_BULKLOAD` [fdbclient/include/fdbclient/SystemData.h:47-48]().

- **BulkLoadFileSet**: Defines the metadata for files being loaded, including the root path, manifest file, and checksum [fdbclient/include/fdbclient/BulkLoading.h:172-185]().
- **DataMoveId Validation**: The system ensures that a `dataMoveId` is valid for bulk load operations (not anonymous and valid UID) [fdbclient/BulkLoading.cpp:45-47]().

Sources:
- [fdbclient/include/fdbclient/SystemData.h:43-50]()
- [fdbclient/include/fdbclient/BulkLoading.h:172-185]()
- [fdbclient/BulkLoading.cpp:27-47]()

## Team Selection for Data Movement

The `DDTeamCollection` manages the selection of destination teams. It uses `EligibilityCounter` to track why certain teams were or were not selected (e.g., `LOW_DISK_UTIL`, `LOW_CPU`) [fdbserver/datadistributor/DDTeamCollection.actor.cpp:51-77]().

Key selection logic:
- **getTeamByServers**: Finds a team with exact server matches [fdbserver/datadistributor/DDTeamCollection.actor.cpp:198-206]().
- **interruptableBuildTeams**: An actor that continuously builds teams to ensure there are always valid targets for data movement [fdbserver/datadistributor/DDTeamCollection.actor.cpp:171-183]().

Sources:
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp:51-77]()
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp:171-206]()

## Failure Handling and Recovery

Data movement is designed to be resilient to distributor crashes or server failures.
- **unassignServerKeys**: A function that removes key range assignments from a server while carefully preserving other shard assignments. It uses `krmSetRangeCoalescing` to optimize metadata storage [fdbserver/core/MoveKeys.cpp:75-181]().
- **deleteCheckpoints**: If a physical move fails or completes, associated checkpoints are cleaned up to reclaim disk space [fdbserver/core/MoveKeys.cpp:183-190]().

Sources:
- [fdbserver/core/MoveKeys.cpp:75-190]()
- [fdbserver/datadistributor/DataDistribution.cpp:85-94]()

## Performance Tuning (Knobs)

Data movement behavior is heavily influenced by `ServerKnobs`:
- `DD_QUEUE_MAX_KEY_SERVERS`: Limits the number of key server entries processed in a single batch [fdbserver/datadistributor/DDTxnProcessor.cpp:87-87]().
- `MOVE_SHARD_KRM_ROW_LIMIT`: Controls the number of rows updated in the Key Range Map (KRM) during a move [fdbserver/datadistributor/DDTxnProcessor.cpp:139-139]().
- `RELOCATION_PARALLELISM_PER_SOURCE_SERVER`: Limits how many concurrent moves a single source server can participate in [fdbserver/core/include/fdbserver/core/Knobs.h:150-150]().

Sources:
- [fdbserver/core/include/fdbserver/core/Knobs.h:136-155]()
- [fdbserver/datadistributor/DDTxnProcessor.cpp:85-140]()

---

# Page: Storage Subsystems

# Storage Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbrpc/AsyncFileCached.cpp](fdbrpc/AsyncFileCached.cpp)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbrpc/include/fdbrpc/fdbrpc.h](fdbrpc/include/fdbrpc/fdbrpc.h)
- [fdbserver/datadistributor/DDShardTracker.cpp](fdbserver/datadistributor/DDShardTracker.cpp)
- [fdbserver/kvstore/DiskQueue.cpp](fdbserver/kvstore/DiskQueue.cpp)
- [fdbserver/kvstore/VersionedBTree.actor.cpp](fdbserver/kvstore/VersionedBTree.actor.cpp)
- [fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h](fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h)
- [fdbserver/storageserver/storageserver.actor.cpp](fdbserver/storageserver/storageserver.actor.cpp)
- [fdbserver/tlog/TLogServer.cpp](fdbserver/tlog/TLogServer.cpp)
- [fdbserver/worker/worker.actor.cpp](fdbserver/worker/worker.actor.cpp)
- [fdbserver/workloads/MachineAttrition.cpp](fdbserver/workloads/MachineAttrition.cpp)
- [flow/include/flow/Buggify.h](flow/include/flow/Buggify.h)

</details>



This page documents the storage engine architecture in FoundationDB, including the available storage engines, checkpoint mechanisms, and how data is persisted and accessed. For information about data distribution and shard management, see [Data Distribution](#4).

## Overview

FoundationDB's storage subsystems are responsible for durably storing key-value pairs on disk and providing efficient access to that data. The storage layer implements a versioned key-value store interface that supports FoundationDB's multi-version concurrency control (MVCC) model. Multiple storage engine implementations are available to address different workload requirements and hardware configurations.

```mermaid
graph TD
    subgraph "Storage Server Process [storageserver.actor.cpp]"
        SS["StorageServer Actor"]
        KVS["IKeyValueStore Interface"]
        SS --> KVS
        
        subgraph "Storage Engines [IKeyValueStore.h]"
            VBT["VersionedBTree (Redwood)"]
            RDB["KeyValueStoreRocksDB"]
            SRDB["ShardedRocksDB"]
        end
        
        KVS --> VBT
        KVS --> RDB
        KVS --> SRDB
        
        CP["Checkpoint System"]
        VBT --> CP
        RDB --> CP
        SRDB --> CP
    end

    subgraph "External Components"
        DD["Data Distributor"]
        TL["Transaction Log [TLogServer.cpp]"]
        BW["Backup Worker [worker.actor.cpp]"]
        
        DD --> SS
        TL --> SS
        SS --> BW
    end
```

Sources: [fdbserver/storageserver/storageserver.actor.cpp:99-115](), [fdbserver/kvstore/IKeyValueStore.h:1-50](), [fdbserver/worker/worker.actor.cpp:61-75](), [fdbserver/tlog/TLogServer.cpp:38-50]()

## Key-Value Store Interface

All storage engines implement the `IKeyValueStore` interface, which defines a standard set of operations for interacting with stored data. This interface supports MVCC by allowing reads at specific versions and atomic commits of batched operations.

Key operations in the interface include:

- **Read Operations**: Reading values by key or key ranges at specific versions.
- **Write Operations**: Setting key-value pairs, clearing keys or ranges.
- **Transaction Commits**: Atomically committing batches of operations via `commit()`.
- **Checkpoint Operations**: Creating durable snapshots of data for backups or data movement.

For details, see [Storage Server](#5.1).

Sources: [fdbserver/kvstore/IKeyValueStore.h:20-100](), [fdbserver/storageserver/storageserver.actor.cpp:46-50]()

## Storage Engines

FoundationDB provides multiple storage engine implementations. The choice of engine is typically made at cluster configuration time.

### VersionedBTree (Redwood)

The Versioned B-Tree, often referred to as **Redwood**, is a custom storage engine designed specifically for FoundationDB. It provides native support for versioning and prefix compression.

Key features:
- **Lazy Clear**: Efficiently clears large ranges of keys.
- **Versioning**: Pages are versioned, allowing for efficient historical reads.
- **DiskQueue**: Uses a `DiskQueue` for its write-ahead log (WAL) to ensure durability.

For details, see [Versioned BTree](#5.2).

Sources: [fdbserver/kvstore/VersionedBTree.actor.cpp:218-240](), [fdbserver/kvstore/VersionedBTree.actor.cpp:269-300]()

### RocksDB Integration

FoundationDB integrates RocksDB as a high-performance LSM-tree based storage engine option.

Key features:
- **LSM-Tree Design**: Optimized for high write throughput.
- **Configurable**: Leverages RocksDB's extensive tuning parameters via FDB Knobs.
- **ShardedRocksDB**: A variant that uses multiple RocksDB instances per storage server to improve parallelism.

For details, see [RocksDB Integration](#5.3).

Sources: [fdbclient/ClientKnobs.cpp:179-200](), [fdbclient/include/fdbclient/Knobs.h:133-140]()

## Blob Storage

FoundationDB supports tiered storage through a blob storage subsystem. This allows data to be moved from expensive SSD-backed storage servers to cheaper object storage (like S3).

Key components:
- **BlobStore**: Abstract interface for blob storage providers.
- **S3BlobStore**: Implementation for Amazon S3 and compatible APIs.
- **BlobManager/BlobWorker**: Roles responsible for managing the lifecycle of blob data.

For details, see [Blob Storage](#5.4).

Sources: [fdbclient/include/fdbclient/BackupContainer.h:39-45](), [fdbclient/BackupContainer.cpp:71-74]()

## Backup and Restore

The backup system provides a way to create a consistent, point-in-time copy of the entire database or specific key ranges.

Key components:
- **FileBackupAgent**: Orchestrates the backup process.
- **BackupContainer**: An abstraction for the destination of backup data (e.g., `BackupContainerFileSystem`, `BackupContainerBlobStore`).
- **Mutation Logs**: Backups include both a baseline snapshot and a continuous stream of mutations.

```mermaid
graph LR
    subgraph "FoundationDB Cluster"
        SS["Storage Server"]
        BW["Backup Worker"]
    end
    
    subgraph "Backup Destination [BackupContainer.h]"
        BC["BackupContainer"]
        SF["Snapshot Files (.range)"]
        ML["Mutation Logs (.log)"]
    end
    
    SS -- "Snapshot" --> SF
    BW -- "Mutations" --> ML
    SF --> BC
    ML --> BC
```

For details, see [Backup and Restore](#5.5).

Sources: [fdbclient/include/fdbclient/BackupContainer.h:46-65](), [fdbclient/include/fdbclient/BackupContainer.h:184-190](), [fdbclient/BackupContainer.cpp:83-93]()

## Checkpoint System

Checkpoints are point-in-time snapshots of the storage engine state. They are essential for physical data movement (moving a shard between servers without re-reading all keys) and for the backup system.

The `storageserver` actor manages checkpoints through specialized keys in the `\xff\xff` system prefix.

```mermaid
graph TD
    subgraph "System Keyspace [storageserver.actor.cpp]"
        PV["persistVersion [\xff\xffVersion]"]
        PSA["persistShardAssigned [\xff\xffShardAssigned/]"]
        PID["persistID [\xff\xffID]"]
    end
    
    subgraph "Checkpoint Logic"
        CP["checkpoint() function"]
        REST["restore() function"]
    end
    
    PV --> CP
    PSA --> CP
    CP --> DISK["Physical Storage"]
```

Sources: [fdbserver/storageserver/storageserver.actor.cpp:182-205](), [fdbserver/storageserver/storageserver.actor.cpp:189-192]()

## Summary of Storage Knobs

The behavior of these subsystems is heavily influenced by "Knobs," which are configuration parameters defined in the codebase.

| Knob | Subsystem | Description |
|------|-----------|-------------|
| `BACKUP_MANIFEST_WRITE_CHUNK_SIZE` | Backup | Max size of a single write to a backup manifest [fdbclient/include/fdbclient/Knobs.h:161](). |
| `ROCKSDB_MEMTABLE_BYTES` | RocksDB | Size of the RocksDB memtable. |
| `CORE_VERSIONSPERSECOND` | Storage | Global constant defining version advancement rate [fdbclient/include/fdbclient/Knobs.h:137](). |

Sources: [fdbclient/ClientKnobs.cpp:143-160](), [fdbclient/include/fdbclient/Knobs.h:133-138](), [fdbclient/include/fdbclient/Knobs.h:160-165]()

---

# Page: Storage Server

# Storage Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/test/shim_lib_tester.cpp](bindings/c/test/shim_lib_tester.cpp)
- [contrib/lsan.suppressions](contrib/lsan.suppressions)
- [fdbclient/MultiVersionTransaction.cpp](fdbclient/MultiVersionTransaction.cpp)
- [fdbrpc/AsyncFileCached.cpp](fdbrpc/AsyncFileCached.cpp)
- [fdbrpc/include/fdbrpc/fdbrpc.h](fdbrpc/include/fdbrpc/fdbrpc.h)
- [fdbserver/datadistributor/DDShardTracker.cpp](fdbserver/datadistributor/DDShardTracker.cpp)
- [fdbserver/kvstore/DiskQueue.cpp](fdbserver/kvstore/DiskQueue.cpp)
- [fdbserver/kvstore/IKeyValueStore.cpp](fdbserver/kvstore/IKeyValueStore.cpp)
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp](fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp)
- [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp](fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp)
- [fdbserver/kvstore/VersionedBTree.actor.cpp](fdbserver/kvstore/VersionedBTree.actor.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/KVFileUtils.h](fdbserver/kvstore/include/fdbserver/kvstore/KVFileUtils.h)
- [fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h](fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h)
- [fdbserver/storageserver/storageserver.actor.cpp](fdbserver/storageserver/storageserver.actor.cpp)
- [fdbserver/tester/test.cpp](fdbserver/tester/test.cpp)
- [fdbserver/tlog/TLogServer.cpp](fdbserver/tlog/TLogServer.cpp)
- [fdbserver/worker/worker.actor.cpp](fdbserver/worker/worker.actor.cpp)
- [fdbserver/workloads/MachineAttrition.cpp](fdbserver/workloads/MachineAttrition.cpp)
- [flow/include/flow/Buggify.h](flow/include/flow/Buggify.h)
- [flow/include/flow/TaskQueue.h](flow/include/flow/TaskQueue.h)

</details>



The Storage Server is a core component of FoundationDB responsible for storing and serving data. It manages physical storage, handles read and write operations, and participates in data distribution and replication.

## Overview

Storage Servers are stateful processes that store key-value pairs in a local key-value store. Each Storage Server is responsible for one or more key ranges (shards) assigned by the Data Distributor. Storage Servers handle read requests from clients and process mutations from Transaction Logs.

The Storage Server's primary responsibilities include:

1. Storing key-value data in a persistent storage engine.
2. Serving read requests from clients.
3. Applying mutations received from Transaction Logs.
4. Managing shard assignments and fetching data for new shards.
5. Participating in data movement operations and checkpointing.
6. Maintaining storage metrics for load balancing.

Sources:
- [fdbserver/storageserver/storageserver.actor.cpp:1-120]()
- [fdbserver/storageserver/storageserver.actor.cpp:590-620]()

## Architecture

The Storage Server acts as the leaf node in the FoundationDB transaction pipeline. It consumes log streams from TLogs and serves reads to clients.

### Component Interaction

```mermaid
graph TB
    subgraph "Client Layer"
        Client["fdbclient/NativeAPI.actor.cpp"]
        Proxy["fdbserver/commitproxy/CommitProxyServer.h"]
    end
    
    subgraph "Storage Server Actor"
        SS["storageserver.actor.cpp: storageserver()"]
        ShardInfo["ShardInfo struct"]
        SSDisk["StorageServerDisk class"]
        MVCC["VersionedMap versionedData"]
        Metrics["StorageMetrics"]
    end
    
    subgraph "Storage Engine"
        IKVS["IKeyValueStore.h"]
        RocksDB["KeyValueStoreRocksDB.actor.cpp"]
        Redwood["VersionedBTree.actor.cpp"]
    end
    
    subgraph "Log System"
        TLog["fdbserver/tlog/TLogServer.cpp"]
    end
    
    Client -->|"Read Requests"| SS
    TLog -->|"Mutations"| SS
    SS -->|"Persist Data"| SSDisk
    SSDisk -->|"IKeyValueStore Interface"| IKVS
    IKVS --> RocksDB
    IKVS --> Redwood
    SS --> ShardInfo
    SS --> MVCC
    SS --> Metrics
```

Sources:
- [fdbserver/storageserver/storageserver.actor.cpp:590-710]()
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:70-150]()
- [fdbserver/tlog/TLogServer.cpp:1-100]()

## Core Data Structures

### ShardInfo

Represents information about a shard (key range) assigned to the Storage Server. Shards transition through states as data is moved.

```mermaid
classDiagram
    class ShardInfo {
        +KeyRange keys
        +AddingShard* adding
        +MoveInShard* moveInShard
        +uint64_t shardId
        +Version version
        +isReadable() bool
        +notAssigned() bool
    }
    
    class AddingShard {
        +KeyRange keys
        +Future~Void~ fetchClient
        +Phase phase
        +Version transferredVersion
    }
    
    ShardInfo --> AddingShard : "Active during fetchKeys"
```

*   **readWrite**: The shard is fully available for reads and writes.
*   **adding**: The shard is being initialized via `fetchKeys` [fdbserver/storageserver/storageserver.actor.cpp:459-570]().
*   **moveInShard**: The shard is being moved via physical movement (e.g., RocksDB checkpoints) [fdbserver/storageserver/storageserver.actor.cpp:342-395]().

Sources:
- [fdbserver/storageserver/storageserver.actor.cpp:459-570]()
- [fdbserver/storageserver/storageserver.actor.cpp:396-457]()

### StorageServerDisk

The `StorageServerDisk` class encapsulates the interaction with the underlying `IKeyValueStore`. It handles the persistence of both user data and internal metadata, such as the `persistVersion` [fdbserver/storageserver/storageserver.actor.cpp:199]().

Sources:
- [fdbserver/storageserver/storageserver.actor.cpp:592-710]()

## Key Operations

### Handling Read Requests

The Storage Server provides snapshot isolation using MVCC. It maintains a `versionedData` map in memory for very recent versions and relies on the storage engine for older data.

1.  **Version Check**: Ensures the requested version is not in the future and hasn't been cleared (too old).
2.  **Read Execution**:
    *   `GetValueRequest`: [fdbserver/storageserver/storageserver.actor.cpp:3000-3100]()
    *   `GetKeyValuesRequest`: [fdbserver/storageserver/storageserver.actor.cpp:3200-3300]()
3.  **Wait for Version**: If a client requests a version the SS hasn't received from TLogs yet, the SS will wait until that version is processed.

### Mutation Application (The `update` Actor)

The `update` actor is the heart of the Storage Server's write path. It consumes mutations from the `LogSystem` and applies them to the local state.

```mermaid
sequenceDiagram
    participant LS as LogSystemConsumer
    participant SS as StorageServer::update
    participant VMap as VersionedMap
    participant KVS as IKeyValueStore
    
    LS->>SS: Deliver mutations for Version V
    SS->>VMap: Update in-memory versioned data
    SS->>SS: updateStorageMetrics()
    Note over SS, KVS: Every STORAGE_COMMIT_BYTES
    SS->>KVS: commit() mutations to disk
    KVS-->>SS: Durable
    SS->>LS: Acknowledge Version V processed
```

Sources:
- [fdbserver/storageserver/storageserver.actor.cpp:2000-2500]()

## Storage Engines

FoundationDB supports multiple storage engines through the `IKeyValueStore` interface [fdbserver/kvstore/IKeyValueStore.h]().

### Redwood (Versioned B-Tree)
The `VersionedBTree` engine (Redwood) is designed specifically for FoundationDB. It natively supports versioning and prefix compression.
*   **File**: [fdbserver/kvstore/VersionedBTree.actor.cpp]()
*   **Key Logic**: Uses a `DiskQueue` for the write-ahead log and a pager-based B-Tree for data.

### RocksDB
Integration with RocksDB allows FoundationDB to leverage a mature LSM-tree engine.
*   **File**: [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp]()
*   **Features**: Supports `RocksDBCheckpointUtils` for fast data movement via physical file transfers [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:71]().

Sources:
- [fdbserver/kvstore/VersionedBTree.actor.cpp:1-100]()
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:70-150]()

## Testing Storage Server (TSS)

The Testing Storage Server (TSS) is a feature used to validate new storage engine versions or configurations in production without risking data integrity.

*   **Mechanism**: A TSS is paired with a production SS. It receives the same mutations but its read results are compared against the production SS by the client or a proxy.
*   **Persistence**: Uses `persistTssPairID` to track its relationship with the production server [fdbserver/storageserver/storageserver.actor.cpp:194]().
*   **Quarantine**: If a TSS disagrees with production, it is "quarantined" for analysis using `persistTssQuarantine` [fdbserver/storageserver/storageserver.actor.cpp:196]().

Sources:
- [fdbserver/storageserver/storageserver.actor.cpp:190-210]()

## Storage Metrics

The Storage Server tracks detailed metrics to inform the Data Distributor (DD).
*   **Shard Metrics**: Tracks bytes and IOPS per shard using `StorageMetrics` [fdbserver/datadistributor/DDShardTracker.cpp:42]().
*   **Bandwidth Status**: Categorizes shards as `BandwidthStatusLow`, `Normal`, or `High` to trigger shard splits or moves [fdbserver/datadistributor/DDShardTracker.cpp:38-49]().

Sources:
- [fdbserver/datadistributor/DDShardTracker.cpp:37-60]()
- [fdbserver/storageserver/storageserver.actor.cpp:1500-1700]()

---

# Page: Versioned BTree

# Versioned BTree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fdbrpc/AsyncFileCached.cpp](fdbrpc/AsyncFileCached.cpp)
- [fdbrpc/include/fdbrpc/fdbrpc.h](fdbrpc/include/fdbrpc/fdbrpc.h)
- [fdbserver/datadistributor/DDShardTracker.cpp](fdbserver/datadistributor/DDShardTracker.cpp)
- [fdbserver/kvstore/DiskQueue.cpp](fdbserver/kvstore/DiskQueue.cpp)
- [fdbserver/kvstore/VersionedBTree.actor.cpp](fdbserver/kvstore/VersionedBTree.actor.cpp)
- [fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h](fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h)
- [fdbserver/storageserver/storageserver.actor.cpp](fdbserver/storageserver/storageserver.actor.cpp)
- [fdbserver/tlog/TLogServer.cpp](fdbserver/tlog/TLogServer.cpp)
- [fdbserver/worker/worker.actor.cpp](fdbserver/worker/worker.actor.cpp)
- [fdbserver/workloads/MachineAttrition.cpp](fdbserver/workloads/MachineAttrition.cpp)
- [flow/include/flow/Buggify.h](flow/include/flow/Buggify.h)
- [tests/fast/RandomUnitTests.toml](tests/fast/RandomUnitTests.toml)
- [tests/noSim/RandomUnitTests.toml](tests/noSim/RandomUnitTests.toml)
- [tests/rare/AllSimUnitTests.toml](tests/rare/AllSimUnitTests.toml)
- [tests/rare/RedwoodCorrectnessBTree.toml](tests/rare/RedwoodCorrectnessBTree.toml)
- [tests/rare/SpecificUnitTests.toml](tests/rare/SpecificUnitTests.toml)

</details>



## Purpose and Overview

The Versioned B-tree (internally known as **Redwood**) is FoundationDB's high-performance storage engine designed for versioned key-value storage. Unlike traditional B-trees, Redwood provides native support for multi-version concurrency control (MVCC), allowing the storage server to maintain multiple versions of data and provide consistent point-in-time reads.

Redwood is implemented as a versioned B+ tree where internal and leaf nodes are stored as versioned pages. It manages its own physical storage via a pager abstraction and uses a specialized `DiskQueue` for write-ahead logging and metadata persistence.

Sources: [fdbserver/kvstore/VersionedBTree.actor.cpp:1-60](), [fdbserver/storageserver/storageserver.actor.cpp:189-205]()

## Architecture and Components

The Versioned BTree integrates with the `StorageServer` via the `IKeyValueStore` interface. It sits atop a paging layer that interacts with the filesystem.

### Component Relationship
```mermaid
flowchart TD
    subgraph "Storage Server Process"
        SS["StorageServer Actor"]
        KVS["IKeyValueStore Interface"]
        
        subgraph "Redwood Engine (VersionedBTree)"
            VB["VersionedBTree Object"]
            Pager["IPager / DWALPager"]
            DQ["DiskQueue / IDiskQueue"]
            Cache["ObjectCache"]
            Metrics["RedwoodMetrics"]
        end
    end

    SS --> KVS
    KVS --> VB
    VB --> Pager
    VB --> DQ
    VB --> Cache
    VB --> Metrics
    Pager --> File["AsyncFile (Disk)"]
    DQ --> File
```
Sources: [fdbserver/kvstore/VersionedBTree.actor.cpp:21-48](), [fdbserver/storageserver/storageserver.actor.cpp:46-58]()

## Data Structures

### FIFOQueue
The `FIFOQueue` is a fundamental structure in Redwood used to manage internal metadata such as free page lists and logical-to-physical remapping entries. It is implemented as a linked list of pages stored on disk.

- **Integrity**: It follows a specific write pattern where a new unused page is linked to the last data page before a commit to ensure that no page is valid unless the `fsync` completes. [fdbserver/kvstore/VersionedBTree.actor.cpp:231-235]()
- **Operations**: Supports `pushBack()`, `pushFront()`, and `pop()`. [fdbserver/kvstore/VersionedBTree.actor.cpp:219-224]()

### Page Structure and Versioning
Redwood pages (both leaf and internal) contain key-value pairs associated with specific versions. The engine uses **Logical Page IDs** for B-tree structure references and **Physical Page IDs** for actual disk locations.

```mermaid
classDiagram
    class LogicalPageID {
        +uint32_t id
    }
    class PhysicalPageID {
        +uint32_t id
    }
    class Version {
        +int64_t v
    }
    class VersionedPage {
        +LogicalPageID self
        +Version createdVersion
        +VectorRef entries
    }
    VersionedPage --> LogicalPageID
    VersionedPage --> Version
```
Sources: [fdbserver/kvstore/VersionedBTree.actor.cpp:117-129](), [fdbserver/kvstore/VersionedBTree.actor.cpp:231-240]()

## The DiskQueue

The `DiskQueue` is a durable, append-only ring buffer used for Redwood's write-ahead log (WAL) and metadata persistence. It provides atomic pushes and manages two files to implement a dynamically resizable ring.

### DiskQueue Implementation
The `RawDiskQueue_TwoFiles` class handles the low-level file operations. It uses a `SyncQueue` to manage outstanding file `sync()` operations to ensure durability without blocking the main actor loop unnecessarily.

- **Two-File Strategy**: It alternates between two files to allow for dynamic resizing and clean-up of old log entries. [fdbserver/kvstore/DiskQueue.cpp:166-172]()
- **Atomic Commits**: It uses a `validFlag` at the end of payloads to ensure that only fully written records are recovered after a crash. [fdbserver/tlog/TLogServer.cpp:123-129]()

```mermaid
sequenceDiagram
    participant VB as VersionedBTree
    participant DQ as DiskQueue
    participant File as IAsyncFile
    
    VB->>DQ: push(payload)
    DQ->>DQ: Append payload + validFlag(0)
    VB->>DQ: commit()
    DQ->>File: write(validFlag=1)
    DQ->>File: sync()
    File-->>DQ: Done
    DQ-->>VB: Committed
```
Sources: [fdbserver/kvstore/DiskQueue.cpp:106-128](), [fdbserver/kvstore/DiskQueue.cpp:166-193](), [fdbserver/tlog/TLogServer.cpp:114-131]()

## Performance and Metrics

Redwood tracks performance using the `RedwoodMetrics` class and the Flow `Histogram` system.

### Metric Collection
- **Page Operations**: Tracks reads, writes, and cache hits/misses. [fdbserver/kvstore/VersionedBTree.actor.cpp:1357-1370]()
- **Latency Tracking**: Uses `DDSketch` and `Histogram` to track latency distributions for reads and writes. [fdbserver/kvstore/VersionedBTree.actor.cpp:25-40]()
- **B-tree Levels**: Tracks operations per level of the B-tree to identify bottlenecks in the tree height. [fdbserver/kvstore/VersionedBTree.actor.cpp:1375-1385]()

| Class | Responsibility |
| :--- | :--- |
| `ObjectCache` | LRU cache for B-tree nodes to minimize disk I/O. |
| `DWALPager` | Manages atomic page writes and mapping. |
| `RedwoodMetrics` | Aggregates and reports performance statistics via TraceEvents. |

Sources: [fdbserver/kvstore/VersionedBTree.actor.cpp:1357-1588](), [fdbserver/kvstore/VersionedBTree.actor.cpp:1622-1704]()

## Simulation and Testing

Redwood is heavily tested in FoundationDB's simulation framework.
- **Buggify**: The engine uses `buggify()` to inject faults, such as delayed I/O or artificial cache pressure, to ensure robustness. [flow/include/flow/Buggify.h:92-96]()
- **Deterministic Randomness**: All internal choices (like cache eviction) use `deterministicRandom()` to ensure that failures can be reproduced. [fdbserver/kvstore/VersionedBTree.actor.cpp:57-60]()
- **Unit Tests**: Specialized workloads like `RedwoodCorrectnessBTree` validate the tree's structural integrity under high concurrency. [tests/rare/RedwoodCorrectnessBTree.toml:1-12]()

Sources: [flow/include/flow/Buggify.h:92-96](), [fdbserver/kvstore/VersionedBTree.actor.cpp:57-60](), [tests/rare/RedwoodCorrectnessBTree.toml:1-12]()

---

# Page: RocksDB Integration

# RocksDB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/shim_lib_tester.cpp](bindings/c/test/shim_lib_tester.cpp)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [contrib/lsan.suppressions](contrib/lsan.suppressions)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbclient/MultiVersionTransaction.cpp](fdbclient/MultiVersionTransaction.cpp)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/kvstore/IKeyValueStore.cpp](fdbserver/kvstore/IKeyValueStore.cpp)
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp](fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp)
- [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp](fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/KVFileUtils.h](fdbserver/kvstore/include/fdbserver/kvstore/KVFileUtils.h)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [fdbserver/tester/test.cpp](fdbserver/tester/test.cpp)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/config.h.cmake](flow/config.h.cmake)
- [flow/include/flow/TaskQueue.h](flow/include/flow/TaskQueue.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/fast/PhysicalShardMove.toml](tests/fast/PhysicalShardMove.toml)
- [tests/noSim/PerfShardedRocksDBTest.toml](tests/noSim/PerfShardedRocksDBTest.toml)
- [tests/noSim/ShardedRocksDBTest.toml](tests/noSim/ShardedRocksDBTest.toml)

</details>



This page describes how FoundationDB integrates with RocksDB as a storage engine. RocksDB is used as a persistent key-value store backend for FoundationDB storage servers. This document covers the implementation of both the single-instance RocksDB storage engine and the sharded RocksDB variant, along with configuration options, build system integration, and checkpointing mechanisms.

## Overview

FoundationDB supports RocksDB as a configurable storage engine option. RocksDB is a high-performance embedded database for key-value data, optimized for fast storage. The integration with FoundationDB provides:

1.  A standard key-value store implementation using RocksDB (`KeyValueStoreRocksDB`).
2.  A sharded implementation that distributes data across multiple RocksDB instances (`KeyValueStoreShardedRocksDB`).
3.  Extensive configuration options through server knobs.
4.  Checkpoint and recovery mechanisms for data durability.
5.  Support for physical shard movement.

The diagram below illustrates where RocksDB fits within the FoundationDB storage architecture:

### RocksDB in FoundationDB Architecture

```mermaid
graph TD
    SS["storageserver.actor.cpp"] --> KVS["IKeyValueStore Interface"]
    KVS --> |"Implementation"| RKVS["RocksDB Storage Engine"]
    KVS --> |"Implementation"| VBKVS["Redwood Storage Engine"]
    
    RKVS --> |"Single Instance"| SKRDB["KeyValueStoreRocksDB.actor.cpp"]
    RKVS --> |"Sharded"| SHRDB["KeyValueStoreShardedRocksDB.actor.cpp"]
    
    SKRDB --> RDB["rocksdb::DB Instance"]
    SHRDB --> RDB1["rocksdb::DB Instance 1"]
    SHRDB --> RDB2["rocksdb::DB Instance 2"]
    SHRDB --> RDB3["rocksdb::DB Instance 3"]
```

Sources:
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:73-146]()
- [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:477-500]()
- [fdbserver/storageserver/storageserver.actor.cpp:1-50]()

## Build Configuration

RocksDB is integrated into the FoundationDB build system using CMake. It is an optional component that can be enabled during the build process.

### Build System Integration

The build system handles RocksDB versioning and compilation through several specialized CMake files:

*   **`fdbserver/CMakeLists.txt`**: Detects the `WITH_ROCKSDB` flag and includes the RocksDB compilation logic [fdbserver/CMakeLists.txt:20-26]().
*   **`cmake/CompileRocksDB.cmake`**: The primary logic for fetching, configuring, and building RocksDB as an `ExternalProject` [cmake/CompileRocksDB.cmake:147-153]().
*   **`cmake/RocksDBVersion.cmake`**: Stores the specific version or git hash of RocksDB to be used [cmake/CompileRocksDB.cmake:4-11]().
*   **`cmake/FindRocksDB.cmake`**: Attempts to find a system-installed version of RocksDB before falling back to building from source [cmake/CompileRocksDB.cmake:77-86]().

```mermaid
graph LR
    CM["CMakeLists.txt"] --> |"if WITH_ROCKSDB"| CR["CompileRocksDB.cmake"]
    CR --> |"reads"| RV["RocksDBVersion.cmake"]
    CR --> |"uses"| EP["ExternalProject_Add(rocksdb)"]
    EP --> |"downloads"| GH["GitHub (facebook/rocksdb)"]
    EP --> |"generates"| LIB["librocksdb.a"]
    CR --> |"generates"| HDR["FDBRocksDBVersion.h"]
```

Sources:
- [fdbserver/CMakeLists.txt:20-26]()
- [cmake/CompileRocksDB.cmake:1-160]()
- [cmake/RocksDBVersion.cmake:1-10]()

## Single RocksDB Implementation (KeyValueStoreRocksDB)

The single RocksDB implementation provides a direct mapping between FoundationDB's `IKeyValueStore` interface and a single RocksDB database instance.

### Key Entities

```mermaid
classDiagram
    class IKeyValueStore {
        <<interface>>
        +set(KeyValue kv)
        +clear(KeyRange range)
        +commit()
        +readValue(Key k)
        +readRange(KeyRange r)
    }
    
    class KeyValueStoreRocksDB {
        -rocksdb::DB* db
        -rocksdb::ColumnFamilyHandle* defaultCF
        -SharedRocksDBState sharedState
        +set(KeyValue kv)
        +commit()
        +checkpoint(CheckpointRequest)
    }
    
    class SharedRocksDBState {
        -rocksdb::Options options
        -rocksdb::BlockBasedTableOptions table_options
        +SharedRocksDBState()
    }

    IKeyValueStore <|-- KeyValueStoreRocksDB
    KeyValueStoreRocksDB --> SharedRocksDBState
```

### Key Functions and Data Flow

*   **`set(KeyValue kv)`**: Buffers a write operation into a RocksDB `WriteBatch` [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:450-460]().
*   **`commit()`**: Persists the buffered `WriteBatch` to the RocksDB instance using `db->Write()` [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:550-565]().
*   **`readValue(Key k)`**: Retrieves a value for a specific key using `db->Get()` [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:416-430]().
*   **`readRange(KeyRange r)`**: Uses a `rocksdb::Iterator` to perform range scans [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:469-485]().

Sources:
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:73-146]()
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:416-565]()

## Sharded RocksDB Implementation (KeyValueStoreShardedRocksDB)

The sharded implementation, `ShardedRocksDBKeyValueStore`, distributes key ranges across multiple underlying RocksDB instances (physical shards). This allows for higher parallelism and facilitates physical shard movement.

### Architecture

The `ShardedRocksDBKeyValueStore` maintains a `KeyRangeMap` to route requests to the appropriate `PhysicalShard`.

```mermaid
graph TD
    SRDB["ShardedRocksDBKeyValueStore"] --> KRM["KeyRangeMap<ShardID>"]
    SRDB --> PSM["std::unordered_map<ShardID, PhysicalShard>"]
    PSM --> PS1["PhysicalShard A (rocksdb::DB*)"]
    PSM --> PS2["PhysicalShard B (rocksdb::DB*)"]
    
    SRDB --> |"set(key)"| KRM
    KRM --> |"lookup"| PS1
```

### Shard Management

*   **`PhysicalShard`**: Encapsulates a single `rocksdb::DB` instance [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:84-100]().
*   **`addRange(KeyRange, ShardID)`**: Assigns a specific key range to a physical shard [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:510-525]().
*   **`removeRange(KeyRange)`**: Unassigns a range, potentially closing the underlying RocksDB instance if no ranges remain [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:530-545]().

Sources:
- [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:84-591]()
- [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:477-500]()

## Configuration and Tuning

RocksDB behavior is controlled via FoundationDB's `Knobs` system. These parameters are defined in `ServerKnobs.h` and applied during the initialization of `SharedRocksDBState`.

| Knob | Purpose |
| :--- | :--- |
| `ROCKSDB_WRITE_BUFFER_SIZE` | Size of the RocksDB memtable [fdbclient/ServerKnobs.cpp:165](). |
| `ROCKSDB_MAX_WRITE_BUFFER_NUMBER` | Maximum number of memtables before stalling [fdbclient/ServerKnobs.cpp:166](). |
| `ROCKSDB_BLOCK_CACHE_SIZE` | Size of the LRU block cache [fdbclient/ServerKnobs.cpp:170](). |
| `ROCKSDB_COMPACTION_STYLE` | Set to Level, Universal, or FIFO [fdbclient/ServerKnobs.cpp:175](). |
| `ROCKSDB_BACKGROUND_PARALLELISM` | Number of threads for background flushes/compactions [fdbclient/ServerKnobs.cpp:180](). |

Sources:
- [fdbclient/include/fdbclient/ServerKnobs.h:443-467]()
- [fdbclient/ServerKnobs.cpp:162-196]()
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:159-271]()

## Checkpointing

RocksDB storage engines support FoundationDB's checkpointing API, which is used for creating consistent on-disk snapshots for backup or data distribution.

*   **`KeyValueStoreRocksDB::checkpoint()`**: Uses `rocksdb::Checkpoint::CreateCheckpoint()` to create a hard-linked snapshot of the SST files [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:610-625]().
*   **Physical Shard Move**: In the sharded implementation, checkpoints allow moving an entire RocksDB instance to a different storage server by simply copying the SST files, avoiding the overhead of logical re-insertion [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:291-333]().

Sources:
- [fdbserver/kvstore/KeyValueStoreRocksDB.actor.cpp:600-650]()
- [fdbserver/kvstore/KeyValueStoreShardedRocksDB.actor.cpp:291-333]()

---

# Page: Blob Storage

# Blob Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [design/mocks3server_chaos_design.md](design/mocks3server_chaos_design.md)
- [fdbbackup/tests/backup_tests_common.sh](fdbbackup/tests/backup_tests_common.sh)
- [fdbbackup/tests/dir_backup_test.sh](fdbbackup/tests/dir_backup_test.sh)
- [fdbbackup/tests/s3_backup_bulkdump_bulkload.sh](fdbbackup/tests/s3_backup_bulkdump_bulkload.sh)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/BlobStoreCommon.cpp](fdbclient/BlobStoreCommon.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/GCSBlobStore.cpp](fdbclient/GCSBlobStore.cpp)
- [fdbclient/S3BlobStore.cpp](fdbclient/S3BlobStore.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/IBlobStore.h](fdbclient/include/fdbclient/IBlobStore.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbclient/include/fdbclient/S3BlobStore.h](fdbclient/include/fdbclient/S3BlobStore.h)
- [fdbclient/tests/aws_fixture.sh](fdbclient/tests/aws_fixture.sh)
- [fdbclient/tests/bulkload_test.sh](fdbclient/tests/bulkload_test.sh)
- [fdbclient/tests/fdb_cluster_fixture.sh](fdbclient/tests/fdb_cluster_fixture.sh)
- [fdbclient/tests/gcp_fixture.sh](fdbclient/tests/gcp_fixture.sh)
- [fdbclient/tests/mocks3_fixture.sh](fdbclient/tests/mocks3_fixture.sh)
- [fdbclient/tests/s3client_test.sh](fdbclient/tests/s3client_test.sh)
- [fdbclient/tests/tests_common.sh](fdbclient/tests/tests_common.sh)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [tests/loopback_cluster/run_custom_cluster.sh](tests/loopback_cluster/run_custom_cluster.sh)

</details>



This document details the FoundationDB blob storage system, which facilitates tiered storage by offloading large versioned data granules to external blob storage backends. It covers the key blob storage abstractions, including the `BlobStore` interface and its implementations — in particular the `S3BlobStore` and `BackupContainerBlobStore` — as well as the S3 client handling.

--- 

## Purpose and Scope

FoundationDB blob storage provides a mechanism to efficiently manage large data ranges by storing snapshots and delta mutations as files in external storage systems. This tiered storage approach enables scalable long-term retention and faster access to historical versions without overloading the core database servers.

This page focuses specifically on the blob storage system's integration with S3-compatible backends and backup containers:

- The **BlobStore** abstraction provides a uniform interface to various blob storage services.
- The **S3BlobStore** integrates Amazon S3 and compatible services.
- The **BackupContainerBlobStore** enables blob storage backed by the backup container abstraction.
- A specialized **S3 client** handles HTTP interactions, authentication, and connection pooling.

---

## BlobStore Abstraction

FoundationDB defines an abstract interface `IBlobStoreEndpoint` to encapsulate the access semantics of an external blob storage backend. This interface is extended by backend-specific implementations such as `S3BlobStoreEndpoint`.

- The BlobStore abstraction handles blob container operations such as creating buckets, listing objects, checking existence, reading, writing, and deleting objects.
- It supports configurable connection management, authentication headers, and retry logic.

This abstraction lets FoundationDB operate on various backends interchangeably by conforming to the same blob store API.

_Sources:_ [fdbclient/include/fdbclient/S3BlobStore.h:29-155](), [fdbclient/BackupContainerBlobStore.cpp:38-115]()

---

## S3BlobStore

The `S3BlobStore` is a primary, fully-featured implementation of the blob store interface designed for Amazon S3 and S3-compatible object storage systems.

### Construction and Configuration

- The class `S3BlobStoreEndpoint` inherits from `IBlobStoreEndpoint`.
- It accepts host, service, region, proxy settings, credentials, and configurable knobs to tailor behavior.
- If the region is not explicitly provided, it attempts to infer it from the host domain (e.g., extracting 'us-west-2' from `s3.us-west-2.amazonaws.com`).
- Credentials include AWS access key, secret key, and optional security token.

### Key Features and Responsibilities

- Implements rigorous AWS authentication, supporting both classic AWS v2 signature and AWS v4 signing.
- Manages request headers with appropriate signatures and timestamps.
- Contains retry mechanisms with pre-retry checks handling token expiration and error recovery.
- Supports listing buckets and objects via streaming with recursive prefix filtering.
- Implements existence checks (`bucketExists`, `objectExists`) and size retrieval.
- Supports reading arbitrary byte ranges of objects, uploading, deleting, and creating buckets.

### Data Flow

- Supports single and multipart uploads, downloads, and deletion through HTTP requests.
- Handles request retries transparently with proper exponential backoff and authorization header regeneration.
- Supports optional proxy and header injection (e.g., for additional authentication or telemetry).

### Class Diagram Snapshot

```mermaid
classDiagram
    class IBlobStoreEndpoint {
        <<interface>>
        +Future<Void> updateSecret()
        +bool extractCredentialFields(JSONDoc& account)
        +void setRequestHeaders(verb, resource, headers)
        +Future<bool> bucketExists(bucket)
        +Future<int64_t> objectSize(bucket, object)
        +Future<int> readObject(bucket, object, buffer, length, offset)
        +Future<Void> writeEntireFile(bucket, object, data)
        +Future<Void> deleteObject(bucket, object)
    }

    class S3BlobStoreEndpoint {
        -Credentials {key, secret, securityToken}
        +S3BlobStoreEndpoint(host, service, region, proxyHost, proxyPort, creds, knobs, extraHeaders)
        +std::string guessRegionFromDomain(domain)
        +void setAuthHeaders(verb, resource, headers)
        +void setV4AuthHeaders(verb, resource, headers, date, datestamp)
        +Future<bool> bucketExists(bucket)
        +Future<bool> objectExists(bucket, object)
        +Future<int64_t> objectSize(bucket, object)
        +Future<int> readObject(bucket, object, buffer, length, offset)
        +Future<Void> writeEntireFile(bucket, object, data)
        +Future<Void> deleteObject(bucket, object)
        +std::string constructResourcePath(bucket, object)
        +void simulateRequestFailure(verb, resource, response)
    }

    IBlobStoreEndpoint <|-- S3BlobStoreEndpoint
```

_Sources:_
- [fdbclient/include/fdbclient/S3BlobStore.h:29-155]()
- [fdbclient/S3BlobStore.cpp:58-170]()
- [fdbclient/S3BlobStore.cpp:172-278]()

---

## BackupContainerBlobStore

The `BackupContainerBlobStore` provides an implementation of the blob store API on top of FoundationDB's backup container abstraction. It is designed to store blob files in backup containers, which can be file systems, cloud blob stores, or other storage backends wrapped in the backup container interface.

### Features

- Maps BlobStore operations into backup container file operations.
- Supports reading, writing, and deleting files in the container.
- Interfaces with async file APIs for reading and writing contents.
- Supports concurrent operations and integrates with backup's encryption and compression settings.
- Uses BackupContainerFileSystem or other container implementations underneath.

This abstraction enables FoundationDB to utilize backup containers as a storage backend for blob granules.

_Sources:_ [fdbclient/BackupContainerBlobStore.cpp:30-115](), [fdbclient/include/fdbclient/BackupContainer.h:46-65]()

---

## The S3 Client

FoundationDB's S3 client manages the low-level HTTP operations required to communicate with the S3 API. Key components include:

- **HTTP Request Handling:** Uses the HTTP module (`fdbrpc/HTTP.h`) for asynchronous REST calls.
- **Authentication:** Adds AWS-specific headers using v2 or v4 signature methods (HMAC-SHA1 or HMAC-SHA256).
- **Connection Pooling:** Maintains reusable persistent HTTP connections for efficiency.
- **Retry Logic:** Retries transient errors with backoff; handles credential refresh and token expiration.
- **Streaming:** Supports streaming object listings with pagination and recursive prefix filtering.
- **Error Handling:** Recognizes AWS error codes and handles common failure cases gracefully.

### High-Level Data Flow

```mermaid
sequenceDiagram
    participant BlobWorker
    participant S3BlobStore
    participant HTTPConnectionPool
    participant S3Storage

    BlobWorker->>S3BlobStore: Request read/write/delete
    S3BlobStore->>HTTPConnectionPool: Acquire connection & sign requests
    HTTPConnectionPool->>S3Storage: Send HTTP request
    S3Storage-->>HTTPConnectionPool: HTTP response
    HTTPConnectionPool-->>S3BlobStore: Return response
    S3BlobStore-->>BlobWorker: Result/Future
```

_Sources:_ [fdbclient/S3BlobStore.cpp:170-450], [fdbclient/S3BlobStore.h:29-155](), [fdbclient/S3BlobStore.actor.cpp:55-112]()

---

## Diagram: Blob Storage System and S3BlobStore Integration

```mermaid
flowchart TD
    BlobWorker["BlobWorker"]
    BlobStore["BlobStore (IBlobStoreEndpoint)"]
    S3Endpoint["S3BlobStoreEndpoint"]
    HTTPPool["HTTP Connection Pool"]
    S3Storage["S3 or Compatible Storage"]

    BlobWorker -->|read/write blob files| BlobStore
    BlobStore -->|S3 client requests| S3Endpoint
    S3Endpoint -->|HTTP requests| HTTPPool
    HTTPPool --> S3Storage
```

_Sources:_
- [fdbclient/S3BlobStore.h:29-155]()
- [fdbclient/S3BlobStore.cpp:50-278]()
- [fdbclient/S3BlobStore.actor.cpp:55-112]()

---

## Diagram: Blob Storage Backend Selection via BlobConnectionProvider

```mermaid
flowchart LR
    BlobWorker["BlobWorker"]

    BlobWorker -->|create| BlobConnectionProvider["BlobConnectionProvider"]
    BlobConnectionProvider -->|create| S3BlobStore["S3BlobStore (S3BlobStoreEndpoint)"]
    BlobConnectionProvider -->|create| BackupBlobStore["BackupContainerBlobStore"]
    BlobConnectionProvider -->|create| FileBlobStore["FileBlobStore (local FS)"]

    style BlobConnectionProvider fill:#eee,stroke:#333
    style BlobWorker fill:#eee,stroke:#333
```

The `BlobConnectionProvider` abstraction allows runtime selection of the backend suitable for the deployment environment, supporting real cloud blob stores, backup containers, or local testing with filesystem storage.

_Sources:_ [fdbclient/BackupContainerBlobStore.cpp:30-115](), [fdbclient/S3BlobStore.actor.cpp:55-112]()

---

# Summary

The FoundationDB blob storage subsystem offers a flexible and scalable way to manage large, versioned data chunks externally via blob storage backends. The modular design with a common `BlobStore` interface allows different implementations tailored for S3-compatible systems (`S3BlobStore`), backup containers (`BackupContainerBlobStore`), or local filesystems.

Feature-wise, the system supports full S3 semantics including authentication, efficient listing, streaming, integrity checks, retries, and rate limiting. Complex file operations leverage FoundationDB's async model and integrate tightly with the backup container infrastructure for robust persistence.

Together, these components enable FoundationDB to provide long-term durable storage of blob granules with consistent transactional semantics and optimized read/write paths.

---

# References

These sections of the codebase provide the primary details about the blob storage components discussed in this page:

| Component                     | File and Lines                          |
|-------------------------------|---------------------------------------|
| S3BlobStore interface          | `fdbclient/include/fdbclient/S3BlobStore.h:29-155`          |
| S3BlobStore implementation     | `fdbclient/S3BlobStore.cpp:58-278`                          |
| BackupContainerBlobStore       | `fdbclient/BackupContainerBlobStore.cpp:30-115`            |
| BlobStore common interface     | `fdbclient/include/fdbclient/IBlobStore.h` (not fully shown)|
| S3 Client HTTP interaction     | `fdbclient/S3BlobStore.actor.cpp:55-112`                    |

---

# Licensing

All content follows the Apache license as per the FoundationDB project.

---

# Summary Table

| Subsystem              | Purpose                                             | Key Classes / Functions               |
|------------------------|-----------------------------------------------------|-------------------------------------|
| BlobStore              | Abstract interface for external blob storage         | `IBlobStoreEndpoint`                 |
| S3BlobStore            | Amazon S3-compatible blob storage implementation     | `S3BlobStoreEndpoint`, S3 auth logic|
| BackupContainerBlobStore| Blob store interface implemented over backup containers | `BackupContainerBlobStore`           |
| S3 Client              | HTTP client supporting S3 protocol, auth, retries    | S3 HTTP request/response handlers    | 

---

# End of 5.4 Blob Storage page

---

# Page: Backup and Restore

# Backup and Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/backup.md](design/backup.md)
- [design/backup_v2_partitioned_logs.md](design/backup_v2_partitioned_logs.md)
- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [design/recovery-internals.md](design/recovery-internals.md)
- [design/s3-checksumming.md](design/s3-checksumming.md)
- [design/tlog-spilling.md.html](design/tlog-spilling.md.html)
- [documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png](documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png)
- [documentation/sphinx/source/images/FDB_read_path.png](documentation/sphinx/source/images/FDB_read_path.png)
- [documentation/sphinx/source/images/FDB_write_path.png](documentation/sphinx/source/images/FDB_write_path.png)
- [documentation/sphinx/source/read-write-path.rst](documentation/sphinx/source/read-write-path.rst)
- [fdbbackup/backup.cpp](fdbbackup/backup.cpp)
- [fdbcli/BulkDumpCommand.cpp](fdbcli/BulkDumpCommand.cpp)
- [fdbcli/BulkLoadCommand.cpp](fdbcli/BulkLoadCommand.cpp)
- [fdbcli/ConfigureCommand.cpp](fdbcli/ConfigureCommand.cpp)
- [fdbcli/FileConfigureCommand.cpp](fdbcli/FileConfigureCommand.cpp)
- [fdbcli/fdbcli.cpp](fdbcli/fdbcli.cpp)
- [fdbcli/include/fdbcli/fdbcli.h](fdbcli/include/fdbcli/fdbcli.h)
- [fdbcli/tests/fdbcli_tests.py](fdbcli/tests/fdbcli_tests.py)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/FileBackupAgent.cpp](fdbclient/FileBackupAgent.cpp)
- [fdbclient/ManagementAPI.cpp](fdbclient/ManagementAPI.cpp)
- [fdbclient/include/fdbclient/BackupAgent.h](fdbclient/include/fdbclient/BackupAgent.h)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/GenericManagementAPI.h](fdbclient/include/fdbclient/GenericManagementAPI.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbclient/include/fdbclient/ManagementAPI.h](fdbclient/include/fdbclient/ManagementAPI.h)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbserver/backupworker/BackupWorker.cpp](fdbserver/backupworker/BackupWorker.cpp)
- [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp](fdbserver/backupworker/BackupWorkerRangePartitioned.cpp)
- [fdbserver/core/BackupPartitionMap.cpp](fdbserver/core/BackupPartitionMap.cpp)
- [fdbserver/core/BackupProgress.cpp](fdbserver/core/BackupProgress.cpp)
- [fdbserver/core/include/fdbserver/core/BackupPartitionMap.h](fdbserver/core/include/fdbserver/core/BackupPartitionMap.h)
- [fdbserver/core/include/fdbserver/core/BackupProgress.h](fdbserver/core/include/fdbserver/core/BackupProgress.h)
- [fdbserver/core/include/fdbserver/core/BackupProgressTypes.h](fdbserver/core/include/fdbserver/core/BackupProgressTypes.h)
- [fdbserver/core/include/fdbserver/core/DataDistributorInterface.h](fdbserver/core/include/fdbserver/core/DataDistributorInterface.h)
- [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h](fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h)
- [fdbserver/workloads/Cycle.cpp](fdbserver/workloads/Cycle.cpp)
- [fdbserver/workloads/MinimumThroughput.cpp](fdbserver/workloads/MinimumThroughput.cpp)
- [tests/argument_parsing/test_argument_parsing.py](tests/argument_parsing/test_argument_parsing.py)
- [tests/fast/BackupCorrectness.toml](tests/fast/BackupCorrectness.toml)
- [tests/fast/BackupS3BlobCorrectness.toml](tests/fast/BackupS3BlobCorrectness.toml)
- [tests/fast/CycleAndLock.toml](tests/fast/CycleAndLock.toml)
- [tests/fast/CycleTest.toml](tests/fast/CycleTest.toml)
- [tests/fast/IncrementalBackup.toml](tests/fast/IncrementalBackup.toml)
- [tests/slow/BackupAndRestore.toml](tests/slow/BackupAndRestore.toml)
- [tests/slow/BackupCorrectnessPartitioned.toml](tests/slow/BackupCorrectnessPartitioned.toml)
- [tests/slow/BackupNewAndOldRestore.toml](tests/slow/BackupNewAndOldRestore.toml)
- [tests/slow/BackupOldAndNewRestore.toml](tests/slow/BackupOldAndNewRestore.toml)

</details>



This document describes FoundationDB's built-in backup and restore system. It provides a complete approach to creating, maintaining, and restoring backups of a FoundationDB cluster. The backup and restore system is designed to be highly reliable, scalable, and compatible with different storage backends while minimizing impact on the cluster's performance.

## Overview

FoundationDB's backup and restore system allows for point-in-time backups of a cluster which can be:
- Stored in multiple storage backends (local files, S3, Azure)
- Restored to the same or different cluster
- Used for disaster recovery or data migration
- Configured for full or incremental (differential) backups

The system operates using a task-based architecture which breaks down backup and restore operations into smaller units of work that can be executed in parallel.

### Backup System Architecture

```mermaid
graph TD
    subgraph "Client Application"
        Client["Client Code"]
    end
    
    subgraph "Backup Agent Layer"
        Client --> FileBA["FileBackupAgent"]
        Client --> DatabaseBA["DatabaseBackupAgent"]
        
        FileBA --> BackupBase["BackupAgentBase"]
        DatabaseBA --> BackupBase
    end
    
    subgraph "Task Management"
        FileBA --> TaskBkt["TaskBucket"]
        DatabaseBA --> TaskBkt
        
        TaskBkt --> FutureBkt["FutureBucket"]
    end
    
    subgraph "Storage Layer"
        FileBA --> Container["IBackupContainer"]
        DatabaseBA --> Container
        
        Container --> LocalDir["BackupContainerLocalDirectory"]
        Container --> S3BlobStore["BackupContainerS3BlobStore"]
        Container --> AzureBlobStore["BackupContainerAzureBlobStore"]
    end
    
    subgraph "Database"
        FileBA --> DB[(FoundationDB)]
        DatabaseBA --> DB
        
        subgraph "Worker Processes"
            BackupWorker["BackupWorker"]
        end
        
        DB --> BackupWorker
    end
```

Sources: [fdbclient/BackupAgent.h](), [fdbclient/FileBackupAgent.cpp](), [fdbclient/BackupContainer.cpp](), [fdbclient/BackupContainerBlobStore.cpp](), [fdbclient/BackupContainerFileSystem.cpp](), [fdbserver/backupworker/BackupWorker.cpp]()

## Backup Types

### File Backup

File backups are managed by the `FileBackupAgent` class [fdbclient/FileBackupAgent.cpp]() and store backups in one of the supported storage backends:
- Local directories (filesystem)
- S3-compatible object storage
- Azure Blob Storage (when built with Azure support)

The backup consists of snapshot files of the database at the time the backup is initiated, plus log files containing mutations that occur during the backup period.

```mermaid
graph LR
    subgraph "File Backup Components"
        FBA["FileBackupAgent"]
        BC["BackupContainer"]
        RF["RangeFiles"]
        LF["LogFiles"]
        KSF["KeyspaceSnapshotFiles"]
    end
    
    FBA --> BC
    BC --> RF
    BC --> LF
    BC --> KSF
    
    subgraph "Backup Process"
        Submit["submitBackup()"]
        Wait["waitBackup()"]
        Abort["abortBackup()"]
        Discontinue["discontinueBackup()"]
    end
    
    Submit --> FBA
    Wait --> FBA
    Abort --> FBA
    Discontinue --> FBA
```
Sources: [fdbclient/FileBackupAgent.cpp]()

### Database-to-Database Backup (DR)

Database-to-Database backups (also known as DR - Disaster Recovery) are managed by the `DatabaseBackupAgent` class. These backups continuously replicate data from one FoundationDB cluster to another. This provides a hot standby cluster that can be switched to in case of a disaster.

```mermaid
graph LR
    subgraph "Source Cluster"
        SDB[(SourceDB)]
        DBA["DatabaseBackupAgent"]
    end
    
    subgraph "Destination Cluster"
        DDB[(DestinationDB)]
    end
    
    DBA --> SDB
    DBA --> DDB
    
    subgraph "DR Operations"
        Start["submitBackup()"]
        Status["getStatus()"]
        Switch["switchover()"]
        Abort["abortBackup()"]
    end
    
    Start --> DBA
    Status --> DBA
    Switch --> DBA
    Abort --> DBA
```

Sources: [fdbclient/FileBackupAgent.cpp](), [fdbclient/ManagementAPI.cpp]()

## Backup Architecture

### Backup Process Flow

```mermaid
flowchart TD
    subgraph "Backup Initiation"
        submitBackup["submitBackup()"]
        waitBackup["waitBackup()"]
        abortBackup["abortBackup()"]
        discontinueBackup["discontinueBackup()"]
    end
    
    subgraph "Task Management"
        Tasks["Task System"]
        TaskBucket["TaskBucket"]
        FutureBucket["FutureBucket"]
    end
    
    subgraph "Backup Execution"
        RangeTasks["BackupRangeTaskFunc"]
        LogTasks["BackupLogRangeTaskFunc"]
    end
    
    subgraph "Storage"
        BC["IBackupContainer"]
        RL["RangeFile Log"]
        LF["LogFiles"]
        KSS["KeyspaceSnapshot Files"]
    end
    
    subgraph "Worker Processes"
        BW["BackupWorker"]
    end
    
    submitBackup --> Tasks
    Tasks --> TaskBucket
    TaskBucket --> RangeTasks
    TaskBucket --> LogTasks
    TaskBucket --> FutureBucket
    
    RangeTasks --> BC
    LogTasks --> BC
    LogTasks --> BW
    
    BC --> RL
    BC --> LF
    BC --> KSS
    
    waitBackup --> TaskBucket
    abortBackup --> TaskBucket
    discontinueBackup --> LogTasks
```

Sources: [fdbclient/FileBackupAgent.cpp](), [fdbclient/BackupContainer.cpp](), [fdbserver/backupworker/BackupWorker.cpp]()

The backup process follows these steps:

1. **Initialization**: Client calls `submitBackup()` to start a backup.
2. **Task Creation**: Backup operations are broken down into tasks managed by `TaskBucket`.
3. **Range Backup**: Initial snapshot of key ranges is generated using `BackupRangeTaskFunc`.
4. **Log Backup**: In parallel, mutation logs are captured by `BackupLogRangeTaskFunc` to track changes.
5. **BackupWorker**: Server-side workers capture transaction logs for partitioned backups.
6. **Storage**: Data is saved to the specified backup container.
7. **Monitoring**: Client can check status via `waitBackup()` and other APIs.

The backup is structured into two main components:
- **Snapshots**: Point-in-time copies of ranges of the database
- **Mutation logs**: Records of changes made to the database after the snapshot

### BackupConfig Structure

```mermaid
classDiagram
    class BackupConfig {
        +UID uid
        +KeyBackedProperty~EBackupState~ stateEnum()
        +KeyBackedProperty~Key~ tag()
        +KeyBackedProperty~Version~ snapshotIntervalSeconds()
        +KeyBackedProperty~bool~ stopWhenDone()
        +KeyBackedProperty~bool~ partitionedLogEnabled()
        +KeyBackedProperty~Reference~IBackupContainer~~ backupContainer()
        +KeyBackedProperty~std::vector~KeyRange~~ backupRanges()
        +KeyBackedBinaryValue~int64_t~ snapshotBytes()
        +KeyBackedBinaryValue~int64_t~ logBytes()
    }
```

Sources: [fdbclient/FileBackupAgent.cpp:100-400](), [fdbclient/ManagementAPI.h]()

## Task System

The backup and restore operations use a task system to break down complex operations into simpler tasks. This system consists of:

### TaskBucket

The `TaskBucket` manages the lifecycle of tasks, tracking their completion and dependencies. It stores task metadata in the database to allow for durability and recovery.

```mermaid
classDiagram
    class Task {
        +std::map~Key, Value~ params
        +Key reservedTaskParamKeyType
        +Key reservedTaskParamKeyDone
        +Key reservedTaskParamKeyPriority
        +Key reservedTaskParamKeyFuture
        +Key reservedTaskParamKeyBlockID
        +Key reservedTaskParamKeyVersion
        +uint32_t getVersion()
        +Reference~TaskFuture~ getDoneFuture()
    }
    
    class TaskBucket {
        +Database src
        +Subspace prefix
        +Future~Void~ run()
        +Future~Void~ watchPaused()
        +Future~Reference~Task~~ getOne()
        +Future~Key~ addTask()
        +Future~Void~ finish()
        +Key getPauseKey()
        +Future~Void~ changePause()
    }
    
    class TaskFuncBase {
        <<interface>>
        +StringRef getName()
        +Future~Void~ execute()
        +Future~Void~ finish()
    }
    
    class FutureBucket {
        +Subspace prefix
        +Future~Void~ onSetAddTask()
        +Future~bool~ isSet()
        +Future~Void~ set()
        +Future~Void~ performAllActions()
    }
    
    TaskBucket --> Task : manages
    Task --> TaskFuncBase : executes
    TaskBucket --> FutureBucket : uses
```

### Task Types

Several specialized task types handle different aspects of backup and restore:

- **BackupRangeTaskFunc**: Backs up a range of keys [fdbclient/FileBackupAgent.cpp:1000-1001]()
- **BackupLogRangeTaskFunc**: Backs up transaction logs for a range of versions [fdbclient/FileBackupAgent.cpp:1002-1003]()
- **UnblockFutureTaskFunc**: Unblocks dependent tasks when a task completes [fdbclient/FileBackupAgent.cpp:1004-1005]()
- **AddTaskFunc**: Adds a new task to the system [fdbclient/FileBackupAgent.cpp:1006-1007]()
- **IdleTaskFunc**: A placeholder task when the system is idle [fdbclient/FileBackupAgent.cpp:1008-1009]()

### Task Dependencies

Tasks can depend on other tasks, creating a workflow. The `FutureBucket` manages these dependencies, ensuring tasks execute in the correct order.

```mermaid
graph TD
    subgraph "Task Execution Flow"
        T1["Task 1: BackupRangeTaskFunc"]
        T2["Task 2: BackupLogRangeTaskFunc"]
        T3["Task 3: FinishedRangeTaskFunc"]
        
        F1["Future 1"]
        F2["Future 2"]
        
        T1 --> F1
        F1 --> T2
        T2 --> F2
        F2 --> T3
    end
```

Sources: [fdbclient/FileBackupAgent.cpp]()

## Backup Container

The `IBackupContainer` interface [fdbclient/include/fdbclient/BackupContainer.h:46-65]() provides an abstraction for backup storage. Different implementations exist for different storage backends:

- **BackupContainerLocalDirectory**: Stores backups in a local or network filesystem [fdbclient/BackupContainerFileSystem.cpp]()
- **BackupContainerS3BlobStore**: Stores backups in S3 or S3-compatible storage [fdbclient/BackupContainerBlobStore.cpp]()
- **BackupContainerAzureBlobStore**: Stores backups in Azure Blob Storage [fdbclient/BackupContainerAzureBlobStore.h]()

Each container type handles the specifics of its storage backend, providing a unified interface for the backup system.

```mermaid
classDiagram
    class IBackupContainer {
        <<interface>>
        +static Reference~IBackupContainer~ openContainer(std::string url)
        +static Future~std::vector~std::string~~ listContainers(std::string baseURL)
        +Future~Void~ createBackup()
        +std::string getBackupName()
        +Future~Reference~IBackupFile~~ writeFile(std::string fileName)
        +Future~Reference~IAsyncFile~~ readFile(std::string fileName)
        +Future~Void~ deleteFile(std::string fileName)
        +Future~BackupDescription~ describeBackup()
        +Future~Void~ expireData(Version expireEndVersion)
        +Future~Void~ deleteBackup()
    }
    
    class IBackupFile {
        <<interface>>
        +Future~Void~ append(const void* data, int len)
        +Future~Void~ finish()
    }
    
    class BackupContainerLocalDirectory {
        +static std::string getURLFormat()
        +static Future~std::vector~std::string~~ listURLs(std::string baseURL)
        +createBackup()
        +writeFile()
        +readFile()
        +deleteFile()
        +describeBackup()
    }
    
    class BackupContainerS3BlobStore {
        +static std::string getURLFormat()
        +static Future~std::vector~std::string~~ listURLs(Reference~S3BlobStoreEndpoint~ s3)
        +createBackup()
        +writeFile()
        +readFile()
        +deleteFile()
        +describeBackup()
    }
    
    class BackupContainerAzureBlobStore {
        +static std::string getURLFormat()
        +static Future~std::vector~std::string~~ listURLs(std::string baseURL)
        +createBackup()
        +writeFile()
        +readFile()
        +deleteFile()
        +describeBackup()
    }
    
    IBackupContainer <|-- BackupContainerLocalDirectory
    IBackupContainer <|-- BackupContainerS3BlobStore
    IBackupContainer <|-- BackupContainerAzureBlobStore
    IBackupContainer --> IBackupFile : creates
```

Sources: [fdbclient/include/fdbclient/BackupContainer.h](), [fdbclient/BackupContainer.cpp](), [fdbclient/BackupContainerFileSystem.cpp](), [fdbclient/BackupContainerBlobStore.h]()

## Backup Files

Backups consist of several types of files:

```mermaid
graph TD
    subgraph "Backup File Structure"
        BC["BackupContainer"]
        
        subgraph "Range Files"
            RF["RangeFile"]
            RF_Data["Key-Value Pairs"]
        end
        
        subgraph "Log Files"
            LF["LogFile"]
            LF_Data["Mutation Records"]
        end
        
        subgraph "Metadata Files"
            KSF["KeyspaceSnapshotFile"]
            KSF_Data["Version Information"]
        end
        
        BC --> RF
        BC --> LF
        BC --> KSF
        
        RF --> RF_Data
        LF --> LF_Data
        KSF --> KSF_Data
    end
```

1. **RangeFiles**: Contain key-value pairs from ranges of the database at backup time [fdbclient/include/fdbclient/BackupContainer.h:116-133]()
   - Created by `BackupRangeTaskFunc` [fdbclient/FileBackupAgent.cpp:1000-1001]()
   - Stored with version information
   - Represent a snapshot of data at a point in time

2. **LogFiles**: Contain mutation logs that record changes to the database [fdbclient/include/fdbclient/BackupContainer.h:84-114]()
   - Created by `BackupLogRangeTaskFunc` [fdbclient/FileBackupAgent.cpp:1002-1003]()
   - Organized by version ranges
   - Store mutations in serialized format
   - Can be partitioned for better performance

3. **KeyspaceSnapshotFiles**: Contain metadata about the snapshot [fdbclient/include/fdbclient/BackupContainer.h:135-161]()
   - Include version information
   - Track which key ranges are included
   - Store information about backup completeness

These files work together to allow point-in-time restores:
- The RangeFiles provide a baseline state 
- The LogFiles allow playing forward to any version up to the most recent available

Sources: [fdbclient/include/fdbclient/BackupContainer.h](), [fdbclient/FileBackupAgent.cpp]()

## Restore Process

```mermaid
flowchart TD
    subgraph "Restore Initiation"
        restore["FileBackupAgent::restore()"]
        waitRestore["waitRestore()"]
        abortRestore["abortRestore()"]
    end
    
    subgraph "Configuration"
        RC["RestoreConfig"]
        ranges["restoreRanges()"]
        prefix["addPrefix()/removePrefix()"]
        version["restoreVersion()"]
        container["sourceContainer()"]
    end
    
    subgraph "Task Management"
        Tasks["Task System"]
        RangeTasks["RestoreRangeTaskFunc"]
        LogTasks["RestoreLogTaskFunc"]
        ApplyTasks["ApplyMutationsTaskFunc"]
    end
    
    subgraph "Storage Interaction"
        BC["IBackupContainer"]
        readFiles["readFile()"]
        RF["RangeFiles"]
        LF["LogFiles"]
    end
    
    subgraph "Database Operations"
        applyMutations["Apply Mutations"]
        applyRanges["Apply Ranges"]
    end
    
    restore --> RC
    RC --> ranges
    RC --> prefix
    RC --> version
    RC --> container
    
    RC --> Tasks
    Tasks --> RangeTasks
    Tasks --> LogTasks
    Tasks --> ApplyTasks
    
    RangeTasks --> BC
    LogTasks --> BC
    BC --> readFiles
    readFiles --> RF
    readFiles --> LF
    
    RangeTasks --> applyRanges
    LogTasks --> applyMutations
    ApplyTasks --> applyMutations
    
    waitRestore --> Tasks
    abortRestore --> Tasks
```

Sources: [fdbclient/FileBackupAgent.cpp](), [fdbclient/ManagementAPI.h]()

### RestoreConfig Structure

```mermaid
classDiagram
    class RestoreConfig {
        +UID uid
        +KeyBackedProperty~ERestoreState~ stateEnum()
        +KeyBackedProperty~Key~ addPrefix()
        +KeyBackedProperty~Key~ removePrefix()
        +KeyBackedProperty~KeyRange~ restoreRange()
        +KeyBackedProperty~std::vector~KeyRange~~ restoreRanges()
        +KeyBackedSet~KeyRange~ restoreRangeSet()
        +KeyBackedProperty~Version~ restoreVersion()
        +KeyBackedProperty~Reference~IBackupContainer~~ sourceContainer()
        +KeyBackedProperty~Value~ sourceContainerURL()
        +KeyBackedBinaryValue~int64_t~ bytesWritten()
        +KeyBackedBinaryValue~int64_t~ filesBlocksDispatched()
        +KeyBackedBinaryValue~int64_t~ fileBlocksFinished()
        +Future~std::vector~KeyRange~~ getRestoreRangesOrDefault()
    }
```

Sources: [fdbclient/ManagementAPI.h]()

### Restore Process Flow

1. **Initialization**: Client calls `FileBackupAgent::restore()` to start a restore [fdbclient/FileBackupAgent.cpp:234-300]().
2. **Configuration**: A `RestoreConfig` is created with the restore parameters:
   - Key ranges to restore
   - Optional key prefix transformations
   - Target version to restore to
   - Source backup container
3. **Task Creation**: Restore operations are broken down into tasks:
   - `RestoreDispatchTaskFunc`: Coordinates the overall restore process [fdbclient/FileBackupAgent.cpp:1010-1011]()
   - `RestoreRangeTaskFunc`: Loads and applies range data from snapshot files [fdbclient/FileBackupAgent.cpp:1012-1013]()
   - `RestoreLogTaskFunc`: Loads mutation logs [fdbclient/FileBackupAgent.cpp:1014-1015]()
   - `ApplyMutationsTaskFunc`: Applies mutations to the database [fdbclient/FileBackupAgent.cpp:1016-1017]()
4. **Range Restore**: Range data is loaded from backup files and applied to the database.
5. **Log Restore**: Mutation logs are loaded and applied up to the target version.
6. **Monitoring**: Client can check status via `waitRestore()` [fdbclient/FileBackupAgent.cpp:234-300]().

Sources: [fdbclient/FileBackupAgent.cpp](), [fdbclient/ManagementAPI.h]()

## Backup and Restore State Management

Both backup and restore operations maintain state information in the database to track progress and enable recovery from interruptions.

### Backup States

```mermaid
stateDiagram-v2
    [*] --> STATE_NEVERRAN
    STATE_NEVERRAN --> STATE_RUNNING: submitBackup()
    STATE_RUNNING --> STATE_COMPLETED: backup completes
    STATE_RUNNING --> STATE_PARTIALLY_ABORTED: partial abort
    STATE_RUNNING --> STATE_ABORTED: abortBackup()
    STATE_PARTIALLY_ABORTED --> STATE_ABORTED: cleanup completes
```

The backup states are defined in the `EBackupState` enum [fdbclient/include/fdbclient/BackupAgent.h:100-106]():
```
enum EBackupState {
    STATE_NEVERRAN,
    STATE_RUNNING,
    STATE_COMPLETED,
    STATE_PARTIALLY_ABORTED,
    STATE_ABORTED
}
```

### Restore States

```mermaid
stateDiagram-v2
    [*] --> UNINITIALIZED
    UNINITIALIZED --> QUEUED: restore()
    QUEUED --> STARTING: dispatch task starts
    STARTING --> RUNNING: tasks begin execution
    RUNNING --> COMPLETED: all tasks complete
    RUNNING --> ABORTED: abortRestore()
    QUEUED --> ABORTED: abortRestore()
    STARTING --> ABORTED: abortRestore()
```

The restore states are defined in the `ERestoreState` enum [fdbclient/include/fdbclient/BackupAgent.h:108-114]():
```
enum ERestoreState {
    UNINITIALIZED,
    QUEUED,
    STARTING,
    RUNNING,
    COMPLETED,
    ABORTED
}
```

These states are tracked in the database using `KeyBackedProperty` objects and are used to determine the current status of backup and restore operations. The state transitions are managed by the task system, which updates the state as tasks are executed.

Sources: [fdbclient/include/fdbclient/BackupAgent.h]()

## Common Operations

### Starting a Backup

```cpp
// Example using the FileBackupAgent
FileBackupAgent backupAgent;
Future<Void> submission = backupAgent.submitBackup(
    database,                     // Database to backup
    "file://backup/location",     // Backup container URL
    {},                           // Backup encryption key info
    60,                           // Snapshot interval in seconds
    100000,                       // Initial snapshot interval in seconds
    "default",                    // Backup tag
    normalKeys,                   // Key ranges to backup
    true,                         // Include system keys
    StopWhenDone::False,          // Continue taking backups after initial snapshot
    UsePartitionedLog::False      // Whether to use partitioned logs
);
```

The `submitBackup` method [fdbclient/FileBackupAgent.cpp:234-300]() creates a series of tasks in the `TaskBucket` to perform the backup. The backup process consists of:

1. Creating a backup container at the specified URL
2. Taking snapshots of the specified key ranges
3. Continuously capturing mutation logs for incremental backups (if `StopWhenDone::False`)

### Monitoring a Backup

```cpp
// Wait for a backup to complete
Future<EBackupState> backupStatus = backupAgent.waitBackup(
    database,                     // Database
    "default",                    // Backup tag
    StopWhenDone::False           // Whether to wait for differential backups to stop
);

// Get the detailed status of a backup
Future<std::string> status = backupAgent.getStatus(
    database,                     // Database
    ShowErrors::True,             // Whether to show errors
    "default"                     // Backup tag
);
```

The `waitBackup` method [fdbclient/FileBackupAgent.cpp:234-300]() waits for a backup to reach a terminal state (completed or aborted). The `getStatus` method [fdbclient/FileBackupAgent.cpp:234-300]() returns a detailed status string that includes:

- Current state of the backup
- Progress information (bytes written, files processed)
- Error information (if any)
- Version information

### Stopping a Backup

```cpp
// Abort a backup (terminates immediately)
Future<Void> abort = backupAgent.abortBackup(
    database,                     // Database
    "default"                     // Backup tag
);

// Discontinue a backup (allows current tasks to complete)
Future<Void> discontinue = backupAgent.discontinueBackup(
    database,                     // Database
    "default"                     // Backup tag
);
```

The `abortBackup` method [fdbclient/FileBackupAgent.cpp:234-300]() immediately terminates a backup, while `discontinueBackup` [fdbclient/FileBackupAgent.cpp:234-300]() allows current tasks to complete but stops new tasks from being created. This is useful for gracefully stopping a differential backup.

### Restoring from a Backup

```cpp
// Restore from a backup
Future<Void> restoreTask = backupAgent.restore(
    database,                     // Target database
    database,                     // Database for status operations
    "default",                    // Backup tag
    "file://backup/location",     // Backup container URL
    {},                           // Restore encryption key info
    WaitForComplete::True,        // Whether to wait for restore to complete
    InvalidVersion,               // Target version (or latest if invalid)
    Verbose::True,                // Whether to log verbose information
    normalKeys,                   // Key ranges to restore
    Key(),                        // Add prefix
    Key(),                        // Remove prefix
    LockDB::True                  // Whether to lock the database during restore
);
```

The `restore` method [fdbclient/FileBackupAgent.cpp:234-300]() creates a series of tasks to restore data from a backup. The restore process:

1. Opens the backup container at the specified URL
2. Determines the appropriate files to restore based on the target version
3. Loads range data from snapshot files
4. Applies mutation logs up to the target version
5. Optionally transforms keys by adding or removing prefixes

Sources: [fdbclient/FileBackupAgent.cpp](), [fdbclient/ManagementAPI.cpp]()

## Advanced Features

### Differential Backups

Differential backups continuously capture mutations after the initial snapshot. This allows for point-in-time recovery to any version between the initial snapshot and the most recent mutation log.

```mermaid
graph TD
    subgraph "Differential Backup Process"
        Init["Initial Snapshot"]
        ML1["Mutation Log 1"]
        ML2["Mutation Log 2"]
        ML3["Mutation Log 3"]
        
        Init --> ML1
        ML1 --> ML2
        ML2 --> ML3
    end
    
    subgraph "Recovery Points"
        V1["Version 1: Initial Snapshot"]
        V2["Version 2: After Log 1"]
        V3["Version 3: After Log 2"]
        V4["Version 4: After Log 3"]
        
        V1 --> V2
        V2 --> V3
        V3 --> V4
    end
```

To enable differential backups, set `StopWhenDone::False` when submitting a backup. The backup system will:

1. Take an initial snapshot of the specified key ranges
2. Continuously capture mutation logs
3. Allow restoration to any version between the initial snapshot and the most recent log

### Key Prefix Manipulation

During restore, keys can be transformed by adding a prefix and/or removing a prefix. This feature enables:
- Restoring data to a different key range
- Supporting multi-tenant environments
- Data migration between namespaces

```mermaid
graph LR
    subgraph "Original Key"
        OK["key1"]
    end
    
    subgraph "Prefix Transformation"
        RP["Remove Prefix: tenant1/"]
        AP["Add Prefix: tenant2/"]
    end
    
S    subgraph "Transformed Key"
        TK["tenant2/key1"]
    end
    
    OK --> RP
    RP --> AP
    AP --> TK
```

The prefix manipulation is controlled by the `addPrefix` and `removePrefix` parameters in the `restore` method [fdbclient/FileBackupAgent.cpp:234-300]().

### Partitioned Logs

The `UsePartitionedLog` option allows backup logs to be partitioned for improved scalability. This can be beneficial for large databases with high write loads. The `PARTITIONED_MLOG_VERSION` [fdbclient/include/fdbclient/BackupContainer.h:72]() and `RANGE_PARTITIONED_MLOG_VERSION` [fdbclient/include/fdbclient/BackupContainer.h:75]() constants define the mutation log versions for partitioned logs.

```mermaid
graph TD
    subgraph "Standard Logs"
        SL["Single Log Stream"]
        M1["Mutation 1"] --> SL
        M2["Mutation 2"] --> SL
        M3["Mutation 3"] --> SL
    end
    
    subgraph "Partitioned Logs"
        PL1["Log Partition 1"]
        PL2["Log Partition 2"]
        PL3["Log Partition 3"]
        
        M4["Mutation 4"] --> PL1
        M5["Mutation 5"] --> PL2
        M6["Mutation 6"] --> PL3
    end
    
    subgraph "BackupWorker Processes"
        BW1["BackupWorker 1"] --> PL1
        BW2["BackupWorker 2"] --> PL2
        BW3["BackupWorker 3"] --> PL3
    end
```

Partitioned logs work by:
1. Dividing the mutation log stream into multiple partitions based on tags [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:70-71]()
2. Assigning `BackupWorker` processes to capture specific partitions [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:124-126]()
3. Allowing parallel processing of mutation logs
4. Scaling better with high write loads

Sources: [fdbclient/include/fdbclient/BackupContainer.h:72-75](), [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp]()

### Database-to-Database Backup Operations

The `DatabaseBackupAgent` supports additional operations for disaster recovery:

```mermaid
graph TD
    subgraph "Primary Cluster"
        PC[(Primary DB)]
        DBA["DatabaseBackupAgent"]
    end
    
    subgraph "DR Cluster"
        DR[(DR DB)]
    end
    
    subgraph "DR Operations"
        Start["submitBackup()"]
        Status["getStatus()"]
        Switch["switchover()"]
        Abort["abortBackup()"]
    end
    
    DBA --> PC
    DBA --> DR
    
    Start --> DBA
    Status --> DBA
    Switch --> DBA
    Abort --> DBA
```

- **Switchover**: Redirects clients from the primary to the DR cluster
  - Ensures data consistency between clusters
  - Coordinates the transition to make the DR cluster primary
  
- **Abort and Cleanup**: Terminates a DR operation and cleans up resources
  - Stops replication
  - Removes metadata
  - Releases locks

Sources: [fdbclient/FileBackupAgent.cpp](), [fdbclient/ManagementAPI.cpp]()

## Backup Container URLs

Backup containers are identified by URLs with specific formats:

- **Local directory**: `file:///path/to/backup/`
- **S3**: `blobstore://endpoint:port/bucket/path?param1=value1&param2=value2` [fdbclient/include/fdbclient/BackupContainer.h:39-40]()
- **Azure**: `azure://account.blob.core.windows.net/container/path`

The backup agent uses these URLs to determine which `BackupContainer` implementation to use.

Sources: [fdbclient/include/fdbclient/BackupContainer.h:39-40]()

## Performance Considerations

- Backup operations are designed to have minimal impact on cluster performance
- Task-based architecture allows for scalable, parallel execution of backup and restore tasks
- Differential backups reduce the need for frequent full backups
- Partitioned logs can improve performance for large clusters with high write loads

## Error Handling and Recovery

The backup and restore system is designed to be resilient:
- All task state is persisted in the database
- Tasks can be retried if they fail
- Operations can resume after interruptions (including process or cluster restarts)
- Backup and restore operations can be monitored and aborted if necessary

Sources: [fdbclient/FileBackupAgent.cpp]()

## Backup Expiration and Cleanup

Backups can be expired and deleted to manage storage:

```cpp
// Expire a backup
Future<Void> expire = backupAgent.expire(
    database,                       // Database
    "file://backup/location",       // Backup container URL
    expireOlderThanVersion,         // Version threshold for expiration
    true                            // Force expiration (if set)
);

// Delete a backup
Future<Void> deleteBackup = backupAgent.deleteBackup(
    database,                       // Database
    "file://backup/location",       // Backup container URL
    true                            // Force deletion (if set)
);
```

The expiration process removes files that are no longer needed while preserving the ability to restore to the most recent versions.

Sources: [fdbclient/FileBackupAgent.cpp]()

---

# Page: Transaction Processing

# Transaction Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/AI-generated/subsystem_10_ratekeeper.md](design/AI-generated/subsystem_10_ratekeeper.md)
- [documentation/sphinx/source/rangelock.rst](documentation/sphinx/source/rangelock.rst)
- [fdbcli/RangeLockCommand.cpp](fdbcli/RangeLockCommand.cpp)
- [fdbclient/include/fdbclient/RangeLock.h](fdbclient/include/fdbclient/RangeLock.h)
- [fdbrpc/include/fdbrpc/TimedRequest.h](fdbrpc/include/fdbrpc/TimedRequest.h)
- [fdbserver/commitproxy/CMakeLists.txt](fdbserver/commitproxy/CMakeLists.txt)
- [fdbserver/commitproxy/CommitProxyServer.cpp](fdbserver/commitproxy/CommitProxyServer.cpp)
- [fdbserver/commitproxy/ProxyCommitData.h](fdbserver/commitproxy/ProxyCommitData.h)
- [fdbserver/grvproxy/GrvProxyServer.cpp](fdbserver/grvproxy/GrvProxyServer.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.cpp](fdbserver/grvproxy/GrvQueueDelay.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.h](fdbserver/grvproxy/GrvQueueDelay.h)
- [fdbserver/grvproxy/GrvQueueDelayTests.cpp](fdbserver/grvproxy/GrvQueueDelayTests.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.cpp](fdbserver/grvproxy/GrvTransactionRateInfo.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.h](fdbserver/grvproxy/GrvTransactionRateInfo.h)
- [fdbserver/logsystem/ApplyMetadataMutation.cpp](fdbserver/logsystem/ApplyMetadataMutation.cpp)
- [fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h](fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h)
- [fdbserver/ratekeeper/RkTagThrottleCollection.cpp](fdbserver/ratekeeper/RkTagThrottleCollection.cpp)
- [fdbserver/ratekeeper/TagThrottler.cpp](fdbserver/ratekeeper/TagThrottler.cpp)
- [fdbserver/resolver/Resolver.cpp](fdbserver/resolver/Resolver.cpp)
- [fdbserver/sequencer/ResolutionBalancer.cpp](fdbserver/sequencer/ResolutionBalancer.cpp)

</details>



This document provides a technical overview of how transactions are processed in FoundationDB (FDB). It covers the complete lifecycle of a transaction from client submission through resolution, logging, and commitment.

## Overview of Transaction Processing

FoundationDB provides ACID (Atomicity, Consistency, Isolation, Durability) transactions over a distributed key-value store. Transaction processing involves several system components working together to ensure these properties are maintained while achieving high performance and fault tolerance.

A typical transaction in FoundationDB goes through the following phases:
1. **Client transaction preparation**: The client collects reads and writes in a transaction
2. **Version assignment**: Get a read version for the transaction
3. **Commit submission**: The transaction is submitted to the cluster for commit
4. **Resolution**: Detect and resolve conflicts with other transactions
5. **Logging**: Write mutations to transaction logs for durability
6. **Completion**: Return results to client and update storage servers

The diagram below illustrates the high-level transaction flow through the system:

```mermaid
flowchart LR
    Client["Client"]
    NativeAPI["NativeAPI"]
    CommitProxy["CommitProxyServer"]
    GRVProxy["GRV Proxy"]
    Master["MasterServer"]
    Resolver["Resolver"]
    TLog["TLogServer"]
    SS["StorageServer"]
    
    Client -->|"1. Begin transaction"| NativeAPI
    NativeAPI -->|"2. GetReadVersionRequest"| GRVProxy
    GRVProxy -->|"3. GetCommitVersionRequest"| Master
    Master -->|"4. GetCommitVersionReply"| GRVProxy
    GRVProxy -->|"5. Return read version"| NativeAPI
    
    Client -->|"6. Read/Write operations"| NativeAPI
    NativeAPI -->|"7. GetValueRequest/GetRangeRequest"| SS
    SS -->|"8. Return data"| NativeAPI
    
    Client -->|"9. Commit transaction"| NativeAPI
    NativeAPI -->|"10. CommitTransactionRequest"| CommitProxy
    CommitProxy -->|"11. GetCommitVersionRequest"| Master
    Master -->|"12. GetCommitVersionReply"| CommitProxy
    CommitProxy -->|"13. ResolveTransactionBatchRequest"| Resolver
    Resolver -->|"14. ResolveTransactionBatchReply"| CommitProxy
    CommitProxy -->|"15. TLogCommitRequest"| TLog
    TLog -->|"16. TLogCommitReply"| CommitProxy
    CommitProxy -->|"17. CommitTransactionReply"| NativeAPI
    NativeAPI -->|"18. Transaction complete"| Client
    
    TLog -.->|"19. Update via peek/pop"| SS
```

Sources: [fdbserver/CommitProxyServer.cpp:376-484](), [fdbserver/masterserver.actor.cpp:133-235](), [fdbserver/resolver/Resolver.cpp:125-452](), [fdbserver/TLogServer.actor.cpp:100-703]()

## Commit Proxy Server

The Commit Proxy is a central component in transaction processing, responsible for:
1. Batching client transactions for efficiency
2. Getting commit versions from the Master
3. Sending transactions to Resolvers for conflict detection
4. Committing transactions to Transaction Logs (TLogs)
5. Processing special system metadata

For details, see [Commit Proxy](#6.1).

### Transaction Batching

To improve performance, the Commit Proxy batches multiple client transactions together before processing them:

```mermaid
flowchart TD
    Client1["Client 1"]
    Client2["Client 2"]
    Client3["Client 3"]
    CommitProxy["CommitProxyServer"]
    Master["MasterServer"]
    Resolver["Resolver"]
    TLog["TLogServer"]
    
    Client1 -->|"CommitTransactionRequest"| CommitProxy
    Client2 -->|"CommitTransactionRequest"| CommitProxy
    Client3 -->|"CommitTransactionRequest"| CommitProxy
    
    subgraph "commitBatcher function"
        CommitProxy -->|"Form batch"| Batch["Transaction Batch"]
    end
    
    Batch -->|"GetCommitVersionRequest"| Master
    Master -->|"GetCommitVersionReply"| Batch
    Batch -->|"ResolveTransactionBatchRequest"| Resolver
    Resolver -->|"ResolveTransactionBatchReply"| Batch
    Batch -->|"TLogCommitRequest"| TLog
    TLog -->|"TLogCommitReply"| Batch
    
    Batch -->|"Results"| CommitProxy
    CommitProxy -->|"CommitTransactionReply"| Client1
    CommitProxy -->|"CommitTransactionReply"| Client2
    CommitProxy -->|"CommitTransactionReply"| Client3
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:376-484]()

The batching algorithm is implemented in the `commitBatcher` function, which collects transactions until:
- A maximum batch size is reached (`SERVER_KNOBS->COMMIT_TRANSACTION_BATCH_COUNT_MAX`)
- A maximum time interval has elapsed (`SERVER_KNOBS->MAX_COMMIT_BATCH_INTERVAL`)
- The memory limit for batches is reached (`SERVER_KNOBS->COMMIT_BATCHES_MEM_BYTES_LIMIT`)

### Commit Process Flow

The Commit Proxy handles transactions through several processing stages:

1. **Batch Preparation** - Collection of transactions into a batch by `commitBatcher`
2. **Pre-resolution** - Preparing transactions for conflict resolution in `preresolutionProcessing`
3. **Resolution** - Sending transactions to Resolvers for conflict detection
4. **Post-resolution** - Processing the resolution results in `postResolution`
5. **Transaction Logging** - Sending mutations to Transaction Logs via `tlogCommit`
6. **Client Reply** - Sending results back to clients

```mermaid
sequenceDiagram
    participant Client
    participant CommitProxy as "CommitProxyServer"
    participant Master as "MasterServer"
    participant Resolver
    participant TLog as "TLogServer"
    
    Client->>CommitProxy: CommitTransactionRequest
    
    Note over CommitProxy: commitBatcher collects transactions
    
    CommitProxy->>Master: GetCommitVersionRequest
    Master->>CommitProxy: GetCommitVersionReply
    
    Note over CommitProxy: preresolutionProcessing
    
    CommitProxy->>Resolver: ResolveTransactionBatchRequest
    Resolver->>CommitProxy: ResolveTransactionBatchReply
    
    Note over CommitProxy: postResolution processing
    
    CommitProxy->>TLog: TLogCommitRequest
    TLog->>CommitProxy: TLogCommitReply
    
    CommitProxy->>Client: CommitTransactionReply
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:618-714](), [fdbserver/commitproxy/CommitProxyServer.cpp:946-1012](), [fdbserver/commitproxy/CommitProxyServer.cpp:2655-2695]()

## Resolver and Conflict Detection

Resolvers detect conflicts between concurrent transactions by checking for overlapping read-write and write-write conflict ranges. For details, see [Resolver](#6.2).

### Conflict Detection Process

1. Each transaction specifies read and write conflict ranges
2. The Resolver maintains a `ConflictSet` data structure to track recent writes by version
3. For each transaction in a batch, the Resolver checks if its read conflict ranges overlap with any write conflict ranges from other transactions at higher versions
4. If a conflict is detected, the transaction is marked as conflicted

```mermaid
flowchart LR
    subgraph "Resolver"
        ConflictSet["ConflictSet"]
        TransactionBatch["ResolveTransactionBatchRequest"]
        
        TransactionBatch -->|"resolveBatch"| ConflictBatch["ConflictBatch"]
        ConflictBatch -->|"detectConflicts"| ConflictSet
        ConflictSet -->|"Resolution results"| Results["ResolveTransactionBatchReply"]
    end
    
    CommitProxy["CommitProxyServer"] -->|"ResolveTransactionBatchRequest"| Resolver
    Resolver -->|"ResolveTransactionBatchReply"| CommitProxy
    
    Results -->|"committed/conflicted/too old"| Response["Transaction Status"]
```

Sources: [fdbserver/resolver/Resolver.cpp:222-452](), [fdbserver/ConflictSet.h]()

The Resolver's main function is `resolveBatch`, which:
1. Receives a batch of transactions from the Commit Proxy
2. For each transaction, extracts read and write conflict ranges
3. Uses a `ConflictBatch` object to detect conflicts against the `ConflictSet`
4. Classifies each transaction as committed, conflicted, or too old
5. Updates the `ConflictSet` with new write conflict ranges from committed transactions
6. Returns the results to the Commit Proxy

The Resolver also handles special state transactions that modify system metadata, which are processed separately from normal transactions.

## Transaction Logs (TLogs)

Transaction Logs provide durability for committed transactions by persistently storing mutations before they are applied to Storage Servers.

### TLog Operation

1. Commit Proxy sends mutation data to TLogs via `tlogCommit`
2. TLogs write the mutations to disk using `TLogQueue`
3. TLogs acknowledge successful writes to the Commit Proxy
4. Storage Servers later pull mutations from TLogs using peek/pop operations

```mermaid
flowchart TD
    CommitProxy["CommitProxyServer"]
    
    subgraph "LogSystem"
        TLog1["TLogServer 1"]
        TLog2["TLogServer 2"]
        TLog3["TLogServer 3"]
        LogAdapter["LogSystemDiskQueueAdapter"]
    end
    
    StorageServer1["StorageServer 1"]
    StorageServer2["StorageServer 2"]
    
    CommitProxy -->|"TLogCommitRequest"| LogAdapter
    LogAdapter -->|"TLogQueueEntry"| TLog1
    LogAdapter -->|"TLogQueueEntry"| TLog2
    LogAdapter -->|"TLogQueueEntry"| TLog3
    
    TLog1 -->|"Write to TLogQueue"| Disk1["Disk Queue 1"]
    TLog2 -->|"Write to TLogQueue"| Disk2["Disk Queue 2"]
    TLog3 -->|"Write to TLogQueue"| Disk3["Disk Queue 3"]
    
    StorageServer1 -.->|"TLogPeekRequest/TLogPopRequest"| TLog1
    StorageServer1 -.->|"TLogPeekRequest/TLogPopRequest"| TLog2
    StorageServer2 -.->|"TLogPeekRequest/TLogPopRequest"| TLog2
    StorageServer2 -.->|"TLogPeekRequest/TLogPopRequest"| TLog3
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:2655-2695](), [fdbserver/TLogServer.actor.cpp:100-197](), [fdbserver/logsystem/LogSystemDiskQueueAdapter.h]()

The Commit Proxy uses a `LogPushData` object to accumulate mutations that need to be written to TLogs. It then calls `tlogCommit` to send the mutations to the log system. The `TLogServer` processes these requests and stores the mutations in a `TLogQueue`, which is backed by a durable disk queue.

Each `TLogQueueEntry` contains:
- A unique ID
- The version number
- The known committed version
- The actual mutation data

Storage Servers later retrieve these mutations by sending `TLogPeekRequest` messages to the TLogs and tracking which data they've already consumed with `TLogPopRequest` messages.

## Special Transaction Types and System State

FoundationDB handles several special transaction types that affect system state:

### Metadata Mutations

Metadata mutations update system metadata stored in special key ranges prefixed with `\xff`. These mutations require special handling:

1. They may affect system configuration
2. Some require immediate effect on the Commit Proxy's internal state
3. Others need to be propagated to all servers that need to know about the changes

```mermaid
flowchart TD
    subgraph "Metadata Mutation Types"
        KeyServer["KeyServer Mutations \xff/keyServers/"]
        ServerTag["Server Tag Mutations \xff/serverTag/"]
        ServerKeys["Server Keys Mutations \xff/serverKeys/"]
        ConfigKeys["Configuration Keys Mutations \xff/conf/"]
        CacheMutation["Cache-related Mutations"]
        TSSMapping["TSS Mapping Mutations \xff/tss/"]
        TenantMap["Tenant Mapping \xff/tenant/"]
    end
    
    Transaction["CommitTransactionRequest"] -->|"contains"| MetadataMutation["isMetadataMutation()"]
    MetadataMutation -->|"classified in"| ApplyMetadataMutationsImpl["ApplyMetadataMutationsImpl"]
    ApplyMetadataMutationsImpl -->|"processes"| KeyServer
    ApplyMetadataMutationsImpl -->|"processes"| ServerTag
    ApplyMetadataMutationsImpl -->|"processes"| ServerKeys
    ApplyMetadataMutationsImpl -->|"processes"| ConfigKeys
    ApplyMetadataMutationsImpl -->|"processes"| CacheMutation
    ApplyMetadataMutationsImpl -->|"processes"| TSSMapping
    ApplyMetadataMutationsImpl -->|"processes"| TenantMap
    
    KeyServer -->|"updates"| KeyInfo["keyInfo in ProxyCommitData"]
    ServerTag -->|"updates"| TagAssignment["Server Tag Assignment"]
    ServerKeys -->|"updates"| KeyOwnership["Key Ownership"]
    ConfigKeys -->|"may trigger"| ConfigChange["confChange flag"]
    TenantMap -->|"updates"| TenantMapping["tenantMap in ProxyCommitData"]
```

Sources: [fdbserver/logsystem/ApplyMetadataMutation.cpp:52-623](), [fdbclient/SystemData.cpp:20-280](), [fdbclient/SystemData.h:92-130]()

### Transaction State Handling

State transactions update system state information. These are processed differently from normal transactions:

1. They are identified during batch processing in `preresolutionProcessing`
2. Their mutations are applied to both the transaction state store and the in-memory state
3. They may trigger configuration changes that affect the entire cluster

```mermaid
flowchart TD
    ClientTransaction["CommitTransactionRequest"]
    
    ClientTransaction -->|"identified in"| PreResolution["preresolutionProcessing"]
    PreResolution -->|"marks as"| StateTxn["txnStateTransactions"]
    PreResolution -->|"or"| NormalTxn["Normal Transaction"]
    
    StateTxn -->|"processed by"| ApplyMetadata["ApplyMetadataMutationsImpl"]
    ApplyMetadata -->|"updates"| TxnStateStore["txnStateStore (IKeyValueStore)"]
    ApplyMetadata -->|"updates"| InMemoryState["ProxyCommitData state"]
    ApplyMetadata -->|"may set"| ConfigChange["confChange flag"]
    
    NormalTxn -->|"processed by"| StandardCommit["Standard Commit Path"]
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:211-265](), [fdbserver/logsystem/ApplyMetadataMutation.cpp:52-204](), [fdbserver/commitproxy/ProxyCommitData.h:199-604]()

## Master Server and Version Assignment

The Master Server is responsible for assigning versions to transactions, which is crucial for maintaining consistency and ordering in the database. For details, see [Master Server](#6.3).

### Version Assignment Process

1. GRV Proxies request read versions from the Master
2. Commit Proxies request commit versions from the Master
3. The Master ensures versions are monotonically increasing
4. The Master tracks the latest committed version

```mermaid
flowchart TD
    subgraph "MasterServer"
        Version["version (current version)"]
        LastVersionTime["lastVersionTime"]
        LiveCommittedVersion["liveCommittedVersion"]
        ReferenceVersion["referenceVersion"]
    end
    
    GRVProxy["GRV Proxy"] -->|"GetReadVersionRequest"| GetReadVersion["getVersion()"]
    CommitProxy["CommitProxyServer"] -->|"GetCommitVersionRequest"| GetCommitVersion["getVersion()"]
    
    GetReadVersion -->|"reads"| Version
    GetCommitVersion -->|"reads/updates"| Version
    
    GetReadVersion -->|"uses"| LastVersionTime
    GetCommitVersion -->|"uses/updates"| LastVersionTime
    
    GetReadVersion -->|"returns"| ReadVersionReply["GetReadVersionReply"]
    GetCommitVersion -->|"returns"| CommitVersionReply["GetCommitVersionReply"]
    
    TLog["TLogServer"] -->|"ReportRawCommittedVersionRequest"| UpdateLiveCommitted["updateLiveCommittedVersion()"]
    UpdateLiveCommitted -->|"updates"| LiveCommittedVersion
    
    FigureVersion["figureVersion()"] -->|"calculates next version using"| ReferenceVersion
```

Sources: [fdbserver/masterserver.actor.cpp:133-235](), [fdbserver/MasterData.actor.h]()

The Master uses the `figureVersion` function to calculate the next version, which takes into account:
- The current version
- The current time
- A reference version (if available)
- The desired version increment
- Rate limiting parameters

### Version Reporting

TLog servers report committed versions back to the Master, which updates its `liveCommittedVersion`. This allows the Master to track which versions have been durably committed to the transaction logs.

## GRV Proxy and Ratekeeper

The GRV Proxy is responsible for assigning read versions to client transactions and implementing rate limiting to prevent system overload. For details, see [GRV Proxy and Ratekeeper](#6.4).

### Read Version Assignment

The `GrvProxyServer` handles `GetReadVersionRequest` messages from clients. It coordinates with the Master to obtain a new read version, ensuring that transactions operate on a consistent snapshot of the database. The `GrvTransactionRateInfo` class manages the rate at which read versions are issued.

```mermaid
flowchart TD
    Client["Client"]
    GrvProxy["GrvProxyServer"]
    Master["MasterServer"]
    RateInfo["GrvTransactionRateInfo"]
    
    Client -->|"GetReadVersionRequest"| GrvProxy
    GrvProxy -->|"estimateRemainingGrvQueueDelay()"| RateInfo
    GrvProxy -->|"GetCommitVersionRequest"| Master
    Master -->|"GetCommitVersionReply"| GrvProxy
    GrvProxy -->|"shouldRejectForMaxGrvQueueDelay()"| RateInfo
    GrvProxy -->|"GetReadVersionReply"| Client
```
Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:29-157](), [fdbserver/grvproxy/GrvTransactionRateInfo.h:21-30](), [fdbserver/grvproxy/GrvQueueDelay.h:66-70]()

### Rate Limiting

The `Ratekeeper` and `TagThrottler` components work together to enforce transaction rate limits. The `GrvProxyServer` uses `GrvTransactionRateInfo` to determine if a transaction should be throttled based on its priority and the current system load.

```mermaid
flowchart TD
    Client["Client"]
    GrvProxy["GrvProxyServer"]
    Ratekeeper["Ratekeeper"]
    TagThrottler["TagThrottler"]
    
    Client -->|"GetReadVersionRequest"| GrvProxy
    GrvProxy -->|"GrvTransactionRateInfo::canStart()"| GrvProxy
    GrvProxy -- "If throttled" --> Client: "TransactionTooOld"
    
    Ratekeeper -->|"Updates rates"| GrvProxy
    Ratekeeper -->|"Monitors tags"| TagThrottler
    TagThrottler -->|"throttleTags()"| Ratekeeper
```
Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:33-88](), [fdbserver/grvproxy/GrvTransactionRateInfo.cpp:31-34](), [fdbserver/ratekeeper/TagThrottler.cpp:37-172]()

## Range Locks

Range locks allow certain operations to temporarily block writes to specific key ranges. This is particularly useful for operations like backup or bulk loading.

### Range Lock Mechanism

1. Range locks are stored in system metadata under `\xff/rangeLock/`
2. When a range is locked, the Commit Proxy rejects transactions that write to that range
3. Range locks can be owned by specific "users" (applications or features)
4. Only the owner can unlock a range it has locked

```mermaid
flowchart TD
    subgraph "RangeLock System"
        ExclusiveRead["RangeLockType::EXCLUSIVE_READ"]
        Future["Future Lock Types"]
    end
    
    ClientOperation["Special Client Operation"] -->|"acquires via"| RangeLockAPI["RangeLock API"]
    RangeLockAPI -->|"creates"| RangeLock["RangeLock"]
    RangeLock -->|"stored in"| Metadata["\xff/rangeLock/ in txnStateStore"]
    RangeLock -->|"type"| ExclusiveRead
    RangeLock -->|"potential future types"| Future
    
    Transaction["CommitTransactionRequest"] -->|"checked in"| PreResolution["preresolutionProcessing"]
    PreResolution -->|"calls"| CheckRangeLock["RangeLock::checkRangeLock()"]
    CheckRangeLock -->|"if overlapping"| RejectTransaction["Reject with range_locked error"]
```

Sources: [fdbclient/RangeLock.h:32-225](), [fdbserver/commitproxy/CommitProxyServer.cpp:618-714](), [documentation/sphinx/source/rangelock.rst:113-121]()

The range lock system is implemented in the `RangeLock` class, which provides methods to acquire, release, and check locks. The Commit Proxy checks for range locks during the pre-resolution phase of transaction processing.

## Error Handling and Recovery

Transaction processing includes robust error handling mechanisms to ensure system reliability:

### Transaction Errors

Common transaction errors include:
- Conflicts with other transactions (`not_committed` error)
- Transactions too old (`transaction_too_old` error)
- Range locked errors (`range_locked` error)
- System limit errors (e.g., `storage_queue_limit_reached` error)

The client API automatically retries many of these errors, making them transparent to applications. The Resolver is responsible for detecting conflicts and marking transactions as conflicted, while the Commit Proxy handles other error conditions.

### System Recovery

After a failure, the system goes through a recovery process:

1. The Cluster Controller recruits a new Master via `recruitNewMaster`
2. The Master coordinates recovery of the transaction subsystem
3. Transaction state is recovered from Transaction Logs
4. New proxies and resolvers are initialized
5. Normal transaction processing resumes

```mermaid
flowchart TD
    Failure["System Failure"]
    
    Failure -->|"triggers"| Recovery["ClusterRecovery"]
    Recovery -->|"calls"| RecruitMaster["recruitNewMaster()"]
    RecruitMaster -->|"creates"| Master["MasterServer"]
    Master -->|"coordinates via"| RecoveryCore["clusterRecoveryCore()"]
    
    RecoveryCore -->|"calls"| RecoverTLogs["ILogSystem::recoverAndEndEpoch()"]
    RecoveryCore -->|"recruits"| RecruitProxies["recruitCommitProxies()"]
    RecoveryCore -->|"recruits"| RecruitResolvers["recruitResolvers()"]
    
    RecoverTLogs -->|"recovers"| TxnState["Transaction State"]
    RecruitProxies -->|"creates"| CommitProxies["CommitProxyServer"]
    RecruitResolvers -->|"creates"| Resolvers["Resolver"]
    
    CommitProxies -->|"enables"| NormalOperation["Normal Transaction Processing"]
    Resolvers -->|"enables"| NormalOperation
```

Sources: [fdbserver/ClusterRecovery.actor.cpp:84-267](), [fdbserver/ClusterController.actor.cpp:84-131]()

The recovery process is coordinated by the `clusterRecoveryCore` function, which:
1. Recovers the transaction log subsystem
2. Recruits new commit proxies, GRV proxies, and resolvers
3. Initializes the new components with the recovered state
4. Updates the cluster's database info to use the new components

If a failure occurs during recovery, the process is restarted with a new Master.

## Performance Considerations

Several mechanisms optimize transaction processing performance:

### Batching

- Commit Proxies batch multiple client transactions
- This amortizes the cost of obtaining commit versions and TLog writes
- Batching parameters are configurable via knobs

### Pipelining

- The Commit Proxy pipeline overlaps different phases of commit processing
- While one batch is being resolved, another can be prepared
- This increases throughput and utilization of system resources

### Load Balancing

- Multiple Commit Proxies, GRV Proxies, and Resolvers distribute the workload
- The cluster controller monitors load and can recruit additional proxies if needed

## Technical Implementation Details

### Key System Components

| Component | Primary Role | Core Classes/Files |
|-----------|--------------|-------------------|
| Commit Proxy | Process transaction commits | `CommitProxyServer` in [fdbserver/commitproxy/CommitProxyServer.cpp]() |
| Resolver | Detect transaction conflicts | `Resolver` in [fdbserver/resolver/Resolver.cpp]() |
| Master | Provide versioning and coordination | `Master` in [fdbserver/Master.actor.cpp]() |
| GRV Proxy | Assign read versions, rate limiting | `GrvProxyServer` in [fdbserver/grvproxy/GrvProxyServer.cpp]() |
| Transaction Log | Store mutations durably | `TLogServer` in [fdbserver/TLogServer.actor.cpp]() |
| Storage Server | Store and serve data | `StorageServer` in [fdbserver/StorageServer.actor.cpp]() |

### Key Data Structures

| Data Structure | Purpose | Location |
|----------------|---------|----------|
| `CommitTransactionRequest` | Client commit request | [fdbclient/FDBTypes.h]() |
| `CommitBatchContext` | Holds batch processing state | [fdbserver/commitproxy/CommitProxyServer.cpp:628-794]() |
| `ProxyCommitData` | Commit Proxy's persistent state | [fdbserver/commitproxy/ProxyCommitData.h:199-604]() |
| `ConflictSet` | Tracks write versions for conflict detection | [fdbserver/ConflictSet.h]() |
| `ResolveTransactionBatchRequest` | Request to resolver for conflict detection | [fdbserver/ResolverInterface.h]() |
| `GrvTransactionRateInfo` | Manages GRV rate limiting | [fdbserver/grvproxy/GrvTransactionRateInfo.h]() |
| `TagThrottler` | Enforces transaction tag throttling | [fdbserver/ratekeeper/TagThrottler.h]() |

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:74-990](), [fdbserver/commitproxy/ProxyCommitData.h:199-604](), [fdbserver/resolver/Resolver.cpp:47-222](), [fdbserver/grvproxy/GrvProxyServer.cpp:29-157](), [fdbserver/grvproxy/GrvTransactionRateInfo.h](), [fdbserver/ratekeeper/TagThrottler.cpp]()

## Summary

FoundationDB's transaction processing system provides serializable ACID transactions through a multi-stage pipeline involving Commit Proxies, Resolvers, and Transaction Logs. Key features include:

1. Optimistic concurrency control with conflict detection
2. Transaction batching for efficiency
3. Persistent logging for durability
4. Special handling for metadata mutations
5. Support for range locks and other specialized operations
6. GRV Proxies for read version assignment and rate limiting

This complex system enables FoundationDB to provide strong transactional guarantees while maintaining high performance in a distributed environment.

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp](), [fdbserver/resolver/Resolver.cpp](), [fdbserver/ClusterRecovery.actor.cpp](), [fdbclient/SystemData.cpp](), [fdbserver/logsystem/ApplyMetadataMutation.cpp](), [fdbserver/grvproxy/GrvProxyServer.cpp]()

---

# Page: Commit Proxy

# Commit Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/rangelock.rst](documentation/sphinx/source/rangelock.rst)
- [fdbcli/RangeLockCommand.cpp](fdbcli/RangeLockCommand.cpp)
- [fdbclient/CommitProxyInterface.cpp](fdbclient/CommitProxyInterface.cpp)
- [fdbclient/include/fdbclient/CommitProxyInterface.h](fdbclient/include/fdbclient/CommitProxyInterface.h)
- [fdbclient/include/fdbclient/CoordinationInterface.h](fdbclient/include/fdbclient/CoordinationInterface.h)
- [fdbclient/include/fdbclient/GrvProxyInterface.h](fdbclient/include/fdbclient/GrvProxyInterface.h)
- [fdbclient/include/fdbclient/RangeLock.h](fdbclient/include/fdbclient/RangeLock.h)
- [fdbserver/commitproxy/CMakeLists.txt](fdbserver/commitproxy/CMakeLists.txt)
- [fdbserver/commitproxy/CommitProxyServer.cpp](fdbserver/commitproxy/CommitProxyServer.cpp)
- [fdbserver/commitproxy/ProxyCommitData.h](fdbserver/commitproxy/ProxyCommitData.h)
- [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h](fdbserver/core/include/fdbserver/core/RatekeeperInterface.h)
- [fdbserver/logsystem/ApplyMetadataMutation.cpp](fdbserver/logsystem/ApplyMetadataMutation.cpp)
- [fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h](fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h)
- [fdbserver/resolver/Resolver.cpp](fdbserver/resolver/Resolver.cpp)
- [flow/ProtocolVersion.h.cmake](flow/ProtocolVersion.h.cmake)
- [flow/ProtocolVersions.cmake](flow/ProtocolVersions.cmake)

</details>



The Commit Proxy is a core component in FoundationDB's transaction processing pipeline, responsible for coordinating the commit process of transactions. It acts as an intermediary between clients and other system components like Resolvers, the Master, and Transaction Logs (TLogs). Commit Proxies handle batching transactions for efficiency, conflict detection coordination, and ensuring committed transactions are durably logged.

This document covers the architecture, functionality, and operation of Commit Proxies. For information about transaction resolution, see [Resolver](#6.2). For information about the Master server role, see [Master Server](#6.3).

## Architecture Overview

Commit Proxies fit into FoundationDB's architecture as critical intermediaries in the transaction commit path. They are recruited by the Cluster Controller and initialized by the Master during cluster recovery.

```mermaid
flowchart LR
    Client["Client"]
    NativeAPI["NativeAPI"]
    MasterServer["Master Server"]
    CommitProxy["Commit Proxy"]
    Resolver["Resolver"]
    TLog["Transaction Log"]
    subgraph "Transaction Processing Path"
        Client -->|"1. CommitTransactionRequest"| NativeAPI
        NativeAPI -->|"2. commit.send()"| CommitProxy
        CommitProxy -->|"3. Get commit version"| MasterServer
        MasterServer -->|"4. Return version"| CommitProxy
        CommitProxy -->|"5. Resolve conflicts"| Resolver
        Resolver -->|"6. Conflict results"| CommitProxy
        CommitProxy -->|"7. Write mutations"| TLog
        TLog -->|"8. Confirm write"| CommitProxy
        CommitProxy -->|"9. Commit response"| NativeAPI
        NativeAPI -->|"10. Commit result"| Client
    end
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:2000-2100]()
- [fdbclient/include/fdbclient/CommitProxyInterface.h:42]()

## Key Components and Data Structures

The Commit Proxy is built around several key data structures that facilitate the transaction processing pipeline:

```mermaid
classDiagram
    class ProxyCommitData {
        UID dbgid
        MasterInterface master
        vector~ResolverInterface~ resolvers
        Reference~ILogSystem~ logSystem
        NotifiedVersion committedVersion
        NotifiedVersion version
        KeyRangeMap~ServerCacheInfo~ keyInfo
        bool firstProxy
        map~UID, Reference~StorageInfo~~ storageCache
        AsyncVar~bool~ triggerCommit
        int64_t commitBatchesMemBytesCount
        map~int64_t, TenantName~ tenantMap
        std::set~int64_t~ lockedTenants
        std::shared_ptr~RangeLock~ rangeLock
        ProxyStats stats
    }

    class CommitBatchContext {
        ProxyCommitData* pProxyCommitData
        vector~CommitTransactionRequest~ trs
        int currentBatchMemBytesCount
        double startTime
        string_view stage
        Version commitVersion
        Version prevVersion
        vector~ResolveTransactionBatchReply~ resolution
        LogPushData toCommit
        Optional~double~ encryptionTime
        std::set~Tag~ writtenTags
    }

    class ResolutionRequestBuilder {
        const ProxyCommitData* self
        vector~ResolveTransactionBatchRequest~ requests
        vector~vector~int~~ transactionResolverMap
        vector~vector~vector~int~~ txReadConflictRangeIndexMap
        +addTransaction(CommitTransactionRequest&, Version, int)
        +addReadConflictRanges(CommitTransactionRef&)
        +addWriteConflictRanges(CommitTransactionRef&)
    }

    ProxyCommitData --o CommitBatchContext
    CommitBatchContext --o ResolutionRequestBuilder
```

Sources:
- [fdbserver/commitproxy/ProxyCommitData.h:56-186]()
- [fdbserver/commitproxy/CommitProxyServer.cpp:72-101]()
- [fdbserver/commitproxy/CommitProxyServer.cpp:628-723]()

## Transaction Commit Process

The transaction commit process consists of several distinct stages, each handling a particular aspect of ensuring transaction consistency and durability.

### 1. Commit Batching

Transactions are batched together for efficiency. The `commitBatcher` actor continuously collects incoming transactions until either:
- A batch size threshold is reached (SERVER_KNOBS->COMMIT_TRANSACTION_BATCH_COUNT_MAX)
- A time interval expires (SERVER_KNOBS->MAX_COMMIT_BATCH_INTERVAL)
- The trigger commit flag is set

```mermaid
flowchart TD
    Start["Start commitBatcher"]
    Wait["Wait for commitBatchInterval"]
    Loop["Loop while collecting transactions"]
    CheckTimeout["Check for timeout"]
    CheckSize["Check batch size/bytes"]
    CheckTrigger["Check triggerCommit"]
    SendBatch["Send batch to processing"]
    MemCheck["Check memory limit"]
    DropRequest["Drop request if memory limit exceeded"]
    TenantCheck["Verify tenant prefix"]

    Start --> Wait
    Wait --> Loop
    Loop --> MemCheck
    MemCheck -->|"Memory limit exceeded"| DropRequest
    MemCheck -->|"Memory OK"| TenantCheck
    TenantCheck -->|"Invalid tenant"| DropRequest
    TenantCheck -->|"Valid tenant"| CheckTimeout
    CheckTimeout -->|"Timeout occurred"| SendBatch
    CheckTimeout -->|"No timeout"| CheckSize
    CheckSize -->|"Batch full"| SendBatch
    CheckSize -->|"Batch not full"| CheckTrigger
    CheckTrigger -->|"triggerCommit set"| SendBatch
    CheckTrigger -->|"No trigger"| Loop
    SendBatch --> Loop
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:377-484]()

### 2. Pre-Resolution Processing

Before sending the batch to resolvers, the Commit Proxy:
- Checks for batch queuing duration (rejecting batches queued too long)
- Transforms versionstamped operations
- Checks tenant prefixes for validity
- Builds resolver request packages for conflict detection
- Checks for hot shards and rejects transactions targeting them

```mermaid
flowchart TD
    Start["preresolutionProcessing"]
    QueueCheck["Check queuing delay"]
    RejectBatch["Reject batch if queued too long"]
    BuildRequests["Build resolution requests"]
    ProcessTxn["Process each transaction"]
    VersionStamp["Transform versionstamp mutations"]
    AddReadConflicts["Add read conflict ranges"]
    AddWriteConflicts["Add write conflict ranges"]
    SendToResolvers["Send to resolvers"]

    Start --> QueueCheck
    QueueCheck -->|"Queued too long"| RejectBatch
    QueueCheck -->|"Queue time OK"| BuildRequests
    BuildRequests --> ProcessTxn
    ProcessTxn --> VersionStamp
    VersionStamp --> AddReadConflicts
    AddReadConflicts --> AddWriteConflicts
    AddWriteConflicts --> SendToResolvers
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:943-1002]()
- [fdbserver/commitproxy/CommitProxyServer.cpp:72-101]() (ResolutionRequestBuilder)
- [fdbserver/commitproxy/CommitProxyServer.cpp:745-792]() (checkHotShards)

### 3. Resolution

The batch is sent to resolvers to check for conflicts. This involves:
- Building individual resolver requests for each resolver
- Distributing read and write conflict ranges appropriately
- Processing resolution replies to determine which transactions can commit

```mermaid
sequenceDiagram
    participant CP as CommitProxy
    participant M as Master
    participant R1 as Resolver1
    participant R2 as Resolver2

    CP->>M: "GetCommitVersion"
    M->>CP: "Return commitVersion"
    Note over CP: "Build request package for each resolver"
    CP->>R1: "ResolveTransactionBatchRequest"
    CP->>R2: "ResolveTransactionBatchRequest"
    Note over R1,R2: "Process conflict detection"
    R1->>CP: "ResolveTransactionBatchReply (committed, conflicting, tooOld)"
    R2->>CP: "ResolveTransactionBatchReply (committed, conflicting, tooOld)"
    Note over CP: "Combine resolver responses"
    Note over CP: "Process conflicting key ranges"
```

The resolution phase is critical for maintaining ACID properties. Each resolver is responsible for a subset of the keyspace and detects read-write conflicts between transactions. The Commit Proxy distributes conflict ranges to the appropriate resolvers based on key ranges.

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:1004-1053]()
- [fdbserver/resolver/Resolver.cpp:222-452]()

### 4. Post-Resolution Processing

After receiving responses from resolvers, the Commit Proxy:
- Determines which transactions successfully committed
- Processes special key ranges for failing transactions
- Applies metadata mutations
- Processes state transactions
- Handles idempotency IDs for exactly-once semantics

Additionally, the proxy checks for range locks and rejects transactions that attempt to modify locked ranges.

```mermaid
flowchart TD
    Start["postResolution"]
    ProcessReplies["Process resolver replies"]
    CheckCommitted["Check which transactions committed"]
    ProcessConflicts["Process conflicting key ranges"]
    ApplyMetadata["Apply metadata mutations"]
    ProcessState["Process state transactions"]
    BuildMutations["Build mutation list"]
    HandleIdempotency["Handle idempotency IDs"]

    Start --> ProcessReplies
    ProcessReplies --> CheckCommitted
    CheckCommitted --> ProcessConflicts
    ProcessConflicts --> ApplyMetadata
    ApplyMetadata --> ProcessState
    ProcessState --> BuildMutations
    BuildMutations --> HandleIdempotency
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:1055-1307]()
- [fdbserver/logsystem/ApplyMetadataMutation.cpp:57-116]() (ApplyMetadataMutationsImpl)

### 5. Transaction Logging

Committed transactions are written to the transaction log (TLog) system:
- Mutations are converted to the appropriate format
- System state mutations are processed
- Backup mutations are generated if needed
- All mutations are sent to the TLog with appropriate tags
- Accumulative checksums are calculated for data integrity

```mermaid
flowchart TD
    Start["transactionLogging"]
    BuildMutationMessages["Build mutation messages"]
    ProcessBackup["Process backup mutations"]
    CalculateChecksums["Calculate accumulative checksums"]
    TagMutations["Tag mutations for TLogs"]
    SendToTLog["Send to transaction logs"]
    WaitConfirm["Wait for TLog confirmation"]

    Start --> BuildMutationMessages
    BuildMutationMessages --> ProcessBackup
    ProcessBackup --> CalculateChecksums
    CalculateChecksums --> TagMutations
    TagMutations --> SendToTLog
    SendToTLog --> WaitConfirm
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:1309-1553]()
- [fdbserver/commitproxy/CommitProxyServer.cpp:514-600]() (addBackupMutations)
- [fdbserver/core/AccumulativeChecksumUtil.h:20-120]() (Accumulative checksum)

### 6. Reply to Clients

Finally, the Commit Proxy responds to clients with the results of their transactions:
- Success responses for committed transactions
- Appropriate error codes for failed transactions
- Additional metadata for committed transactions
- Metadata version information for consistent reads

```mermaid
flowchart TD
    Start["replyCommitBatch"]
    ProcessReplies["Process transaction replies"]
    CommitSuccess["Send commit success"]
    CommitFailed["Send commit failed"]
    SendMetadata["Include metadata version"]
    SendConflictRanges["Include conflicting ranges"]
    UpdateStats["Update commit statistics"]

    Start --> ProcessReplies
    ProcessReplies -->|"Transaction committed"| CommitSuccess
    ProcessReplies -->|"Transaction failed"| CommitFailed
    CommitSuccess --> SendMetadata
    CommitFailed --> SendConflictRanges
    SendMetadata --> UpdateStats
    SendConflictRanges --> UpdateStats
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:1555-1628]()

## Special Features

### Tenant Support

The Commit Proxy validates tenant prefixes and ensures tenant operations are properly authorized. It also maintains maps of tenant names to IDs and validates that all operations within a tenant use the correct prefix.

```mermaid
flowchart TD
    TxnRequest["CommitTransactionRequest with tenant"]
    CheckTenant["Check tenant exists"]
    ValidatePrefix["Validate tenant prefix"]
    CheckLocked["Check if tenant locked"]
    RejectTxn["Reject transaction"]
    ProcessTxn["Process transaction"]

    TxnRequest --> CheckTenant
    CheckTenant -->|"Tenant not found"| RejectTxn
    CheckTenant -->|"Tenant exists"| ValidatePrefix
    ValidatePrefix -->|"Invalid prefix"| RejectTxn
    ValidatePrefix -->|"Valid prefix"| CheckLocked
    CheckLocked -->|"Tenant locked"| RejectTxn
    CheckLocked -->|"Tenant not locked"| ProcessTxn
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:267-299]() (checkTenantNoWait)
- [fdbserver/commitproxy/CommitProxyServer.cpp:301-375]() (verifyTenantPrefix)

### Range Locks

Commit Proxies enforce range locks, which prevent mutations to specific key ranges. When a range is locked, transactions that attempt to modify keys in that range will be rejected. The `RangeLock` object, defined in `fdbclient/include/fdbclient/RangeLock.h` [fdbclient/include/fdbclient/RangeLock.h:35-141](), manages these locks.

```mermaid
flowchart TD
    Transaction["Transaction with mutations"]
    CheckLock["Check if range is locked"]
    ProcessMutation["Process mutation normally"]
    RejectTxn["Reject transaction"]

    Transaction --> CheckLock
    CheckLock -->|"Range not locked"| ProcessMutation
    CheckLock -->|"Range locked"| RejectTxn
```

The range lock system uses a `RangeLock` object that maintains a mapping of key ranges to lock states. This is implemented using a `KeyRangeMap` data structure. The `checkSetRangeLockPrefix` function [fdbserver/commitproxy/CommitProxyServer.cpp:216-242]() is responsible for checking and enforcing these locks.

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:216-242]() (checkSetRangeLockPrefix)
- [fdbclient/include/fdbclient/RangeLock.h:35-141]()
- [documentation/sphinx/source/rangelock.rst:112-126]()

### Backup Support

The Commit Proxy has special handling for backup-related mutations, including:
- Adding backup mutations to the transaction log
- Processing mutations for the backup range keys
- Supporting backup granules

```mermaid
flowchart TD
    Start["addBackupMutations"]
    ProcessMutations["Process log range mutations"]
    SerializeData["Serialize backup data"]
    CreateBackupMutation["Create backup mutation"]
    AddTags["Add tags for routing"]
    WriteToTLog["Write to transaction log"]

    Start --> ProcessMutations
    ProcessMutations --> SerializeData
    SerializeData --> CreateBackupMutation
    CreateBackupMutation --> AddTags
    AddTags --> WriteToTLog
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:514-600]() (addBackupMutations)

### Encryption

The Commit Proxy supports encryption of transaction data. When encryption is enabled:
- It uses cipher keys to encrypt metadata mutations
- It decrypts incoming encrypted mutations
- It ensures the appropriate encryption domains are used

```mermaid
flowchart TD
    Start["Process encrypted mutation"]
    GetCipherKeys["Get cipher keys"]
    EncryptMetadata["Encrypt metadata mutations"]
    EncryptPrivate["Encrypt private mutations"]
    SendToTLog["Send to transaction log"]

    Start --> GetCipherKeys
    GetCipherKeys --> EncryptMetadata
    EncryptMetadata --> EncryptPrivate
    EncryptPrivate --> SendToTLog
```

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:642-644]() (CommitBatchContext encryptionTime)
- [fdbserver/logsystem/ApplyMetadataMutation.cpp:94-102]() (ApplyMetadataMutationsImpl encryption)
- [fdbserver/logsystem/ApplyMetadataMutation.cpp:204-214]() (writeMutation with encryption)

## Error Handling

Commit Proxies handle several types of errors:
- Transaction conflicts (detected by resolvers)
- Tenant validation failures
- Storage quota exceeded errors
- Range lock errors
- Memory limit errors
- Transactions queued too long

```mermaid
flowchart TD
    Start["Process transaction"]
    CheckMemory["Check memory limit"]
    CheckTenant["Validate tenant"]
    CheckQuota["Check storage quota"]
    CheckRangeLock["Check range locks"]
    SendToResolvers["Send to resolvers"]
    CheckConflicts["Check for conflicts"]
    RejectMemory["Reject: Memory limit exceeded"]
    RejectTenant["Reject: Tenant validation failed"]
    RejectQuota["Reject: Storage quota exceeded"]
    RejectLock["Reject: Range locked"]
    RejectConflict["Reject: Transaction conflict"]
    CommitSuccess["Commit transaction"]

    Start --> CheckMemory
    CheckMemory -->|"Limit exceeded"| RejectMemory
    CheckMemory -->|"Memory OK"| CheckTenant
    CheckTenant -->|"Invalid tenant"| RejectTenant
    CheckTenant -->|"Valid tenant"| CheckQuota
    CheckQuota -->|"Quota exceeded"| RejectQuota
    CheckQuota -->|"Quota OK"| CheckRangeLock
    CheckRangeLock -->|"Range locked"| RejectLock
    CheckRangeLock -->|"No locks"| SendToResolvers
    SendToResolvers --> CheckConflicts
    CheckConflicts -->|"Conflict detected"| RejectConflict
    CheckConflicts -->|"No conflicts"| CommitSuccess
```

For recoverable errors, transactions may be retried. For permanent errors, clients are notified of the failure. The Commit Proxy uses specific error codes to communicate the reason for transaction failures.

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:406-435]() (Memory limit, tenant validation, storage quota)
- [fdbserver/commitproxy/CommitProxyServer.cpp:973-981]() (Queued too long)
- [fdbserver/resolver/Resolver.cpp:354-368]() (Conflict detection)

## Initialization and Recovery

Commit Proxies are recruited during cluster recovery:
1. The Cluster Controller recruits worker processes to act as Commit Proxies
2. The Master sends initialization requests to the recruited Commit Proxies
3. Commit Proxies initialize with the current recovery information and version
4. The first Commit Proxy has special responsibility for certain metadata operations

```mermaid
sequenceDiagram
    participant CC as ClusterController
    participant M as Master
    participant CP as CommitProxy
    participant R as Resolver
    participant TL as TransactionLog

    CC->>M: "New recovery cycle"
    M->>CC: "Recruit commit proxies"
    CC->>CP: "WorkerRequest (become commit proxy)"
    M->>CP: "InitializeCommitProxyRequest"
    Note over CP: "Initialize with:<br/>- master lifetime<br/>- recovery count<br/>- recovery transaction version<br/>- encryption mode"
    CP->>CP: "Initialize state"
    CP->>R: "Connect to resolvers"
    CP->>TL: "Connect to transaction logs"
    CP->>M: "InitializeCommitProxyReply"
    M->>CP: "Start accepting transactions"
```

The initialization process includes setting up the `ProxyCommitData` structure with references to other system components and initializing the transaction state store. The first Commit Proxy (indicated by `firstProxy` flag) has special responsibilities for handling certain metadata operations.

Sources:
- [fdbserver/commitproxy/CommitProxyServer.cpp:2000-2100]() (commitProxyServer)

## Performance Considerations

Commit Proxies maintain several performance metrics:
- Transaction commit latency
- Computation time per operation
- Batch queuing distributions
- Commit batching efficiency
- Encryption latency

These metrics help operators understand the performance of the system and identify bottlenecks.

Sources:
- [fdbserver/commitproxy/ProxyCommitData.h:57-186]()

---

# Page: Resolver

# Resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/AI-generated/subsystem_10_ratekeeper.md](design/AI-generated/subsystem_10_ratekeeper.md)
- [documentation/sphinx/source/rangelock.rst](documentation/sphinx/source/rangelock.rst)
- [fdbcli/RangeLockCommand.cpp](fdbcli/RangeLockCommand.cpp)
- [fdbclient/include/fdbclient/RangeLock.h](fdbclient/include/fdbclient/RangeLock.h)
- [fdbrpc/include/fdbrpc/TimedRequest.h](fdbrpc/include/fdbrpc/TimedRequest.h)
- [fdbserver/commitproxy/CMakeLists.txt](fdbserver/commitproxy/CMakeLists.txt)
- [fdbserver/commitproxy/CommitProxyServer.cpp](fdbserver/commitproxy/CommitProxyServer.cpp)
- [fdbserver/commitproxy/ProxyCommitData.h](fdbserver/commitproxy/ProxyCommitData.h)
- [fdbserver/grvproxy/GrvProxyServer.cpp](fdbserver/grvproxy/GrvProxyServer.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.cpp](fdbserver/grvproxy/GrvQueueDelay.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.h](fdbserver/grvproxy/GrvQueueDelay.h)
- [fdbserver/grvproxy/GrvQueueDelayTests.cpp](fdbserver/grvproxy/GrvQueueDelayTests.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.cpp](fdbserver/grvproxy/GrvTransactionRateInfo.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.h](fdbserver/grvproxy/GrvTransactionRateInfo.h)
- [fdbserver/logsystem/ApplyMetadataMutation.cpp](fdbserver/logsystem/ApplyMetadataMutation.cpp)
- [fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h](fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h)
- [fdbserver/ratekeeper/RkTagThrottleCollection.cpp](fdbserver/ratekeeper/RkTagThrottleCollection.cpp)
- [fdbserver/ratekeeper/TagThrottler.cpp](fdbserver/ratekeeper/TagThrottler.cpp)
- [fdbserver/resolver/Resolver.cpp](fdbserver/resolver/Resolver.cpp)
- [fdbserver/sequencer/ResolutionBalancer.cpp](fdbserver/sequencer/ResolutionBalancer.cpp)

</details>



The Resolver is a critical component in FoundationDB's transaction processing pipeline responsible for conflict detection and resolution. It ensures transaction isolation by determining which transactions can commit without violating consistency. This page documents the Resolver's architecture, its role in transaction processing, and how it interacts with other system components.

For information about Commit Proxies that work closely with Resolvers, see [Commit Proxy](#6.1).

## Purpose and Responsibilities

The Resolver has two primary responsibilities:

1. **Conflict Detection**: Analyzes read and write conflict ranges from pending transactions to identify conflicts between concurrent transactions.
2. **State Transaction Processing**: Manages the propagation of system metadata changes across the cluster.

Resolvers determine which transactions can commit based on their read and write sets, ensuring that the ACID isolation property is maintained. When multiple transactions attempt to modify the same key ranges, the Resolver identifies conflicts and ensures only non-conflicting transactions are allowed to commit.

Sources: [fdbserver/resolver/Resolver.cpp:125-219](), [fdbserver/commitproxy/CommitProxyServer.cpp:72-100]()

## Architecture Overview

The Resolver exists as a worker process in the FoundationDB cluster. Each cluster typically has multiple Resolvers for fault tolerance and performance, with each Resolver responsible for resolving conflicts for a subset of transactions.

### Resolver in the Transaction Processing Flow

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Commit Proxy" as CP
    participant "Resolver" as R
    participant "Master" as M
    participant "TLog" as T
    participant "Storage Server" as SS

    C->>CP: Commit Transaction
    CP->>M: Get Commit Version
    M-->>CP: Return Version
    CP->>R: ResolveTransactionBatch
    Note over R: Detect conflicts between<br/>concurrent transactions
    R-->>CP: Resolution Results
    CP->>T: Write Mutations
    T-->>CP: Confirm Write
    CP-->>C: Confirm Commit
    T->>SS: Apply Mutations
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:72-100](), [fdbserver/resolver/Resolver.cpp:247-467]()

### Internal Structure

The Resolver maintains several key data structures:

```mermaid
classDiagram
    class Resolver {
        +UID dbgid
        +NotifiedVersion version
        +AsyncVar~Version~ neededVersion
        +RecentStateTransactionsInfo recentStateTransactionsInfo
        +ConflictSet* conflictSet
        +std::map~NetworkAddress, ProxyRequestsInfo~ proxyInfoMap
        +std::vector~Version~ tpcvVector
        +resolveBatch()
        +checkNeededVersion()
    }

    class RecentStateTransactionsInfo {
        +Map~Version, pair~bool, VectorRef~StateTransactionRef~~~ recentStateTransactions
        +Deque~pair~Version, int64_t~~ recentStateTransactionSizes
        +eraseUpTo()
        +applyStateTxnsToBatchReply()
    }

    class ProxyRequestsInfo {
        +std::map~Version, ResolveTransactionBatchReply~ outstandingBatches
        +Version lastVersion
    }

    Resolver --> RecentStateTransactionsInfo
    Resolver --> ProxyRequestsInfo
    Resolver --> "1" ConflictSet
```

Sources: [fdbserver/resolver/Resolver.cpp:57-123](), [fdbserver/resolver/Resolver.cpp:125-219]()

## Conflict Detection Mechanism

The Resolver uses a `ConflictSet` data structure to efficiently detect conflicts between transactions. When transactions are submitted for resolution, each transaction's read and write conflict ranges are analyzed against previously committed transactions to detect conflicts.

### Resolution Process

1.  **Batch Processing**: The Resolver processes transactions in batches to improve efficiency [fdbserver/resolver/Resolver.cpp:247-467]()
2.  **Version Tracking**: Manages transaction versions to ensure proper ordering [fdbserver/resolver/Resolver.cpp:132-133]()
3.  **Conflict Range Analysis**: Examines read/write conflict ranges to identify potential conflicts [fdbserver/resolver/Resolver.cpp:336-354]()
4.  **Commitment Decision**: Determines which transactions can commit based on conflict analysis [fdbserver/resolver/Resolver.cpp:356-368]()

Sources: [fdbserver/resolver/Resolver.cpp:336-354](), [fdbserver/commitproxy/CommitProxyServer.cpp:72-100]()

## Resolution Request Flow

```mermaid
flowchart TD
    CP["Commit Proxy"] -->|"ResolveTransactionBatchRequest"| R["Resolver"]
    R -->|"Process batch"| CS["ConflictSet"]
    CS -->|"Detect conflicts"| D{"Decision"}
    D -->|"No conflict"| CA["Mark as committed"]
    D -->|"Conflict"| CO["Mark as conflicted"]
    D -->|"Too old"| TO["Mark as too old"]
    CA --> RES["Resolution Reply"]
    CO --> RES
    TO --> RES
    RES --> CP
```

Sources: [fdbserver/resolver/Resolver.cpp:247-368]()

## Key Components

### Resolver Data Structures

| Component | Description |
|-----------|-------------|
| `ConflictSet` | Data structure used to detect conflicts between transactions |
| `ProxyRequestsInfo` | Tracks outstanding resolution requests from each proxy |
| `RecentStateTransactionsInfo` | Manages state transactions for metadata propagation |
| `NotifiedVersion` | Tracks the current resolver version |
| `AsyncVar<Version>` | Manages version dependencies for resolution |

Sources: [fdbserver/resolver/Resolver.cpp:49-219]()

### Primary Methods

| Method | Description |
|--------|-------------|
| `resolveBatch` | Main entry point for resolution requests [fdbserver/resolver/Resolver.cpp:247-467]() |
| `versionReady` | Ensures the resolver is ready for a specific version [fdbserver/resolver/Resolver.cpp:222-245]() |
| `detectConflicts` | Analyzes transaction conflict ranges [fdbserver/resolver/Resolver.cpp:336-354]() |
| `applyStateTxnsToBatchReply` | Applies state transactions to resolution replies [fdbserver/resolver/Resolver.cpp:370-425]() |

Sources: [fdbserver/resolver/Resolver.cpp:222-245](), [fdbserver/resolver/Resolver.cpp:247-467]()

## Resolver Initialization and Lifecycle

Resolvers are initialized during cluster recovery. The cluster controller recruits resolver processes and assigns them roles.

```mermaid
sequenceDiagram
    participant CC as "Cluster Controller"
    participant CR as "Cluster Recovery"
    participant W as "Worker"
    participant R as "Resolver"
    
    CC->>CR: Recruit new resolvers
    CR->>W: InitializeResolverRequest
    W->>R: Initialize(masterLifetime, recoveryCount, commitProxyCount)
    R-->>W: ResolverInterface
    W-->>CR: Resolver Ready
```

Sources: [fdbserver/core/RecoveryState.h:100]() (indirectly, `InitializeResolverRequest` is part of recovery)

## State Transaction Handling

Resolvers also manage state transactions, which are special transactions that modify system metadata. These transactions are tracked separately and propagated to all proxies to ensure consistent system state across the cluster.

The `RecentStateTransactionsInfo` class stores recent state transactions and provides methods to:
1. Track state transaction changes [fdbserver/resolver/Resolver.cpp:122]()
2. Apply state transactions to resolution responses [fdbserver/resolver/Resolver.cpp:83-98]()
3. Prune old state transactions no longer needed [fdbserver/resolver/Resolver.cpp:68-77]()

Sources: [fdbserver/resolver/Resolver.cpp:57-123](), [fdbserver/resolver/Resolver.cpp:370-425]()

## Resolver Performance Metrics

Resolvers track various performance metrics to help monitor system health:

| Metric | Description |
|--------|-------------|
| `resolvedTransactions` | Number of transactions resolved |
| `resolvedBytes` | Total size of resolved transactions |
| `transactionsAccepted` | Number of transactions accepted for commit |
| `transactionsConflicted` | Number of transactions that had conflicts |
| `transactionsTooOld` | Number of transactions rejected for being too old |
| `resolverLatencyDist` | Distribution of resolver request latencies |
| `computeTimeDist` | Distribution of computation time per request |
| `queueWaitLatencyDist` | Distribution of request queue wait times |

Sources: [fdbserver/resolver/Resolver.cpp:156-211]()

## Multi-Resolver Configuration

When multiple resolvers are configured, the transaction keyspace is partitioned among them for conflict detection. Each transaction may need to interact with multiple resolvers if its conflict ranges span multiple partitions.

The `ResolutionRequestBuilder` in the Commit Proxy is responsible for distributing conflict ranges to the appropriate resolvers. It uses `keyResolvers` (a `KeyRangeMap<std::vector<std::pair<Version, int>>>`) to determine which resolvers are responsible for a given key range.
For each read conflict range, it identifies all resolvers whose key ranges intersect with the transaction's read conflict range and whose version is less than or equal to the transaction's read snapshot version [fdbserver/commitproxy/CommitProxyServer.cpp:118-135]().
For write conflict ranges, it identifies resolvers whose key ranges intersect with the write conflict range and whose version is the latest [fdbserver/commitproxy/CommitProxyServer.cpp:156-168]().

The Commit Proxy coordinates with all resolvers to ensure a transaction only commits if it has no conflicts on any resolver. This design allows for horizontal scaling of conflict detection.

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:72-100](), [fdbserver/commitproxy/CommitProxyServer.cpp:108-148](), [fdbserver/commitproxy/CommitProxyServer.cpp:152-177]()

## Resolver in Recovery Process

During cluster recovery, resolvers are reinitialized and reintegrated into the transaction processing pipeline:

1.  New resolvers are recruited with fresh state.
2.  Commit proxies establish connections to resolvers.
3.  Previous transaction state is rebuilt from logs.
4.  System resumes normal transaction processing.

Sources: [fdbserver/logsystem/ApplyMetadataMutation.cpp:100]() (indirectly, `ResolverData` is used in recovery context)

## ResolutionBalancer

The `ResolutionBalancer` is a component that helps distribute the load of resolution requests among multiple resolvers. While not explicitly detailed in the provided `Resolver.cpp`, its existence is implied by the architecture of multiple resolvers and the need for load balancing. It would typically reside within the Commit Proxy or a master-like role to assign resolution tasks to available resolvers.

The `ResolutionBalancer` ensures that resolution requests are efficiently distributed, preventing any single resolver from becoming a bottleneck. This is crucial for maintaining high throughput and low latency in a multi-resolver setup.

Sources: [fdbserver/sequencer/ResolutionBalancer.cpp]()

## Conclusion

The Resolver is a critical component in FoundationDB's transaction processing pipeline that ensures isolation between concurrent transactions. By efficiently detecting conflicts between transactions' read and write sets, it allows the system to maintain ACID guarantees while providing high performance transaction processing.

Understanding the Resolver's role and mechanics is essential for working with FoundationDB's transaction model and diagnosing performance or consistency issues in production environments.

---

# Page: Master Server

# Master Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/backup.md](design/backup.md)
- [design/backup_v2_partitioned_logs.md](design/backup_v2_partitioned_logs.md)
- [design/recovery-internals.md](design/recovery-internals.md)
- [design/s3-checksumming.md](design/s3-checksumming.md)
- [design/tlog-spilling.md.html](design/tlog-spilling.md.html)
- [documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png](documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png)
- [documentation/sphinx/source/images/FDB_read_path.png](documentation/sphinx/source/images/FDB_read_path.png)
- [documentation/sphinx/source/images/FDB_write_path.png](documentation/sphinx/source/images/FDB_write_path.png)
- [documentation/sphinx/source/read-write-path.rst](documentation/sphinx/source/read-write-path.rst)
- [fdbclient/CommitProxyInterface.cpp](fdbclient/CommitProxyInterface.cpp)
- [fdbclient/include/fdbclient/CommitProxyInterface.h](fdbclient/include/fdbclient/CommitProxyInterface.h)
- [fdbclient/include/fdbclient/CoordinationInterface.h](fdbclient/include/fdbclient/CoordinationInterface.h)
- [fdbclient/include/fdbclient/GrvProxyInterface.h](fdbclient/include/fdbclient/GrvProxyInterface.h)
- [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h](fdbserver/core/include/fdbserver/core/RatekeeperInterface.h)
- [flow/ProtocolVersion.h.cmake](flow/ProtocolVersion.h.cmake)
- [flow/ProtocolVersions.cmake](flow/ProtocolVersions.cmake)

</details>



The Master Server is a critical central component in FoundationDB that manages transaction versioning and coordinates database-wide operations. It is implemented as a singleton process that provides a centralized authority for version management.

## Purpose and Role

The Master Server is the central authority for transaction versioning in FoundationDB. It acts as a coordinator to ensure that transactions execute in a consistent order across the distributed system. Specifically, the Master Server:

- Assigns commit versions to transactions, controlling the rate at which versions advance
- Tracks committed versions to maintain a consistent view of the database state
- Participates in database recovery after failures
- Coordinates with Commit Proxies and GRV Proxies to maintain transaction ordering

The Master Server is implemented in the `MasterData` class and the `masterServer` actor, which together manage the state and behavior of this critical component.
Sources: [fdbserver/masterserver.actor.cpp:251-304](), [fdbserver/masterserver.actor.cpp:533-686]()

## Architecture

### Position in the System

The Master Server sits at the heart of FoundationDB's transaction processing architecture, interacting with multiple components:

```mermaid
graph TB
    Client["Client"]
    GRVProxy["GRV Proxy"]
    CommitProxy["Commit Proxy"]
    Master["MasterServer<br/>(MasterData)"]
    Resolver["Resolver"]
    TLog["TLogServer"]
    SS["StorageServer"]
    CC["ClusterController"]
    
    Client -->|"1. GetReadVersionRequest"| GRVProxy
    GRVProxy -->|"2. GetCommitVersionRequest"| Master
    Client -->|"7. CommitTransactionRequest"| CommitProxy
    CommitProxy -->|"8. GetCommitVersionRequest"| Master
    CommitProxy -->|"10. ResolveTransactionBatchRequest"| Resolver
    CommitProxy -->|"12. TLogCommitRequest"| TLog
    Resolver -->|"11. ResolveTransactionBatchReply"| CommitProxy
    CommitProxy -->|"13. ReportRawCommittedVersionRequest"| Master
    TLog -->|"14. Update"| SS
    CC -->|"Recruits & Monitors"| Master
```

The Master Server interfaces with other components through the `MasterInterface` class, which defines the RPC endpoints that the Master exposes to the rest of the system.
Sources: [fdbserver/masterserver.actor.cpp:133-235](), [fdbserver/ClusterController.actor.cpp:247-389](), [fdbserver/MasterInterface.h:30-50]()

### Recruitment and Lifecycle

The Master Server is recruited by the Cluster Controller. When a cluster starts up or when the current Master fails, the Cluster Controller selects a worker process to host the Master Server based on process class fitness and data center locality.

```mermaid
sequenceDiagram
    participant CC as "ClusterController"
    participant Worker as "Worker Process"
    participant Master as "MasterServer"
    
    CC->>Worker: "RecruitMasterRequest"
    Worker->>Master: "masterServer()"
    Master->>CC: "RegisterMasterRequest"
    
    loop Until Failure
        CC->>Master: "waitFailureClient()"
        Note over CC,Master: "Monitors via FailureMonitor"
    end
    
    Note over CC: "On failure, CC recruits<br/>new Master via recruitNewMaster()"
```

The recruitment process is handled by the `recruitNewMaster` function in the Cluster Controller, which sends a `RecruitMasterRequest` to a selected worker. The worker then starts the `masterServer` actor, which initializes the Master Server and registers it with the Cluster Controller.
Sources: [fdbserver/ClusterController.actor.cpp:247-248](), [fdbserver/worker.actor.cpp:1110-1120](), [fdbserver/masterserver.actor.cpp:533-686]()

## Core Responsibilities

### Version Management

The Master Server's primary responsibility is assigning versions to transactions. These versions serve two key purposes:

1. Establishing a total ordering of transactions in the distributed system
2. Providing a consistent view of the database at a specific point in time

When a commit proxy needs to commit a transaction, it requests a commit version from the Master Server through the `getCommitVersion` method. The Master calculates and returns a new version, which ensures that all transactions across the system are ordered correctly.

The key logic for version assignment can be found in the `figureVersion` function, which determines the appropriate next version based on:

- The current version (`self->version`)
- The current time (`now()`)
- A reference version (`self->referenceVersion` if present)
- The desired versions per second rate (`SERVER_KNOBS->VERSIONS_PER_SECOND`)

```mermaid
sequenceDiagram
    participant CP as "CommitProxy"
    participant MS as "MasterServer"
    
    CP->>MS: "GetCommitVersionRequest(requestNum)"
    Note over MS: "getVersion() actor processes request"
    Note over MS: "figureVersion() calculates next version"
    MS->>CP: "GetCommitVersionReply(version, prevVersion)"
    
    Note over CP,MS: "Master tracks requests by requestNum<br/>in lastCommitProxyVersionReplies map"
```

The `getVersion` actor handles version requests, using the `figureVersion` function to calculate the next version. The Master Server maintains a map of version replies for each Commit Proxy to handle duplicate requests and ensure consistency.
Sources: [fdbserver/masterserver.actor.cpp:133-235](), [fdbserver/masterserver.actor.cpp:52-92](), [fdbserver/masterserver.actor.cpp:251-304]()

### Live Committed Version Tracking

The Master Server tracks the highest version that has been committed across all proxies, known as the "live committed version" (`liveCommittedVersion`). This is crucial for read operations, as it determines the latest version at which the database can be read consistently.

Commit proxies report committed versions to the Master Server via `reportLiveCommittedVersion` endpoint, which updates its state accordingly. This feedback loop ensures that the Master Server has an accurate view of the database state.

```mermaid
sequenceDiagram
    participant CP as "CommitProxy"
    participant MS as "MasterServer"
    participant TLog as "TLogServer"
    participant GRV as "GRVProxy"
    
    CP->>MS: "GetCommitVersionRequest"
    MS->>CP: "GetCommitVersionReply(version)"
    CP->>TLog: "TLogCommitRequest(version)"
    TLog->>CP: "TLogCommitReply"
    CP->>MS: "ReportRawCommittedVersionRequest(version)"
    Note over MS: "updateLiveCommittedVersion()<br/>liveCommittedVersion.set(version)"
    
    GRV->>MS: "GetRawCommittedVersionRequest"
    MS->>GRV: "GetRawCommittedVersionReply(liveCommittedVersion)"
```

The `serveLiveCommittedVersion` actor handles both reporting of committed versions from Commit Proxies and requests for the current live committed version from GRV Proxies. The `updateLiveCommittedVersion` function updates the internal state based on reports from Commit Proxies.
Sources: [fdbserver/masterserver.actor.cpp:347-383](), [fdbserver/masterserver.actor.cpp:392-446](), [fdbserver/CommitProxyServer.actor.cpp:376-879]()

### Version Rate Control

The Master Server controls the rate at which versions advance in the system. It does this by calculating the next version based on a target rate (defined by `SERVER_KNOBS->VERSIONS_PER_SECOND`) and the elapsed wall clock time.

```mermaid
graph TD
    Start["getVersion() actor"] --> CheckRequest["Check if request is valid<br/>and not duplicate"]
    CheckRequest --> CalculateVersion["figureVersion() calculates<br/>next version"]
    CalculateVersion --> StoreReply["Store reply in<br/>lastCommitProxyVersionReplies"]
    StoreReply --> SendReply["Send GetCommitVersionReply"]
    
    subgraph "figureVersion() logic"
        FV_Start["figureVersion()"] --> CheckInvalid["Check if version is invalid"]
        CheckInvalid --> CalcExpected["Calculate expected version<br/>based on wall clock time"]
        CalcExpected --> ApplyLimits["Apply rate limiting<br/>using MAX_VERSION_RATE_*"]
        ApplyLimits --> ReturnVersion["Return new version"]
    end
```

The `figureVersion` function implements this rate control logic:

1. It calculates an expected version based on the current time and `VERSIONS_PER_SECOND`
2. It applies rate limiting to prevent versions from advancing too quickly or too slowly
3. It ensures versions always advance by at least 1 and at most `MAX_READ_TRANSACTION_LIFE_VERSIONS`

This mechanism ensures that versions advance at a rate that corresponds roughly to real time, which is important for system performance and consistency.
Sources: [fdbserver/masterserver.actor.cpp:52-92](), [fdbserver/masterserver.actor.cpp:133-235]()

## Interaction with Other Components

### With Commit Proxies

The Master Server interacts with commit proxies in two primary ways:

1. **Version Assignment**: Commit proxies request commit versions from the Master Server via `GetCommitVersionRequest`.
2. **Version Reporting**: Commit proxies report committed versions back to the Master Server via `ReportRawCommittedVersionRequest`.

```mermaid
sequenceDiagram
    participant CP as "CommitProxy"
    participant MS as "MasterServer"
    
    CP->>MS: "GetCommitVersionRequest(requestNum, mostRecentProcessedRequestNum)"
    MS->>CP: "GetCommitVersionReply(version, prevVersion, requestNum)"
    
    Note over CP,MS: "After transaction commits to TLog"
    
    CP->>MS: "ReportRawCommittedVersionRequest(version, minKnownCommittedVersion)"
    MS->>CP: "Void"
    
    Note over MS: "Updates liveCommittedVersion<br/>and minKnownCommittedVersion"
```

The Master Server maintains state for each Commit Proxy in the `lastCommitProxyVersionReplies` map, which tracks the latest request number processed for each proxy and caches replies to handle duplicate requests efficiently.
Sources: [fdbclient/include/fdbclient/CommitProxyInterface.h:42-43](), [fdbserver/CommitProxyServer.actor.cpp:376-879](), [fdbserver/masterserver.actor.cpp:133-235](), [fdbserver/masterserver.actor.cpp:347-383]()

### With GRV Proxies

GRV (Get Read Version) proxies request read versions from the Master Server on behalf of clients via the `getLiveCommittedVersion` endpoint. The Master Server responds with the current `liveCommittedVersion`, which ensures the client will see a consistent view of the database.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant GRV as "GrvProxyServer"
    participant MS as "MasterServer"
    
    Client->>GRV: "GetReadVersionRequest"
    GRV->>MS: "GetRawCommittedVersionRequest"
    MS->>GRV: "GetRawCommittedVersionReply(liveCommittedVersion, minKnownCommittedVersion)"
    GRV->>Client: "GetReadVersionReply"
```

This interaction is critical for FoundationDB's snapshot isolation model, where reads operate on a consistent snapshot of the database at a specific version.
Sources: [fdbclient/include/fdbclient/GrvProxyInterface.h:65-142](), [fdbserver/masterserver.actor.cpp:392-446](), [fdbserver/GrvProxyServer.actor.cpp:100-200]()

### With the Cluster Controller

The Cluster Controller recruits the Master Server and monitors its health through the `waitFailureClient` mechanism. If the Master Server fails, the Cluster Controller will recruit a new one via the `recruitNewMaster` function.

```mermaid
graph TD
    CC["ClusterController"] -->|"recruitNewMaster()"| Worker["Worker Process"]
    Worker -->|"masterServer()"| MS["MasterServer"]
    CC -->|"waitFailureClient()"| MS
    
    MS -->|"RegisterMasterRequest"| CC
    
    subgraph "ClusterController"
        CCWDB["clusterWatchDatabase()"]
        CCWDB -->|"On master failure"| RNM["recruitNewMaster()"]
    end
```

The Cluster Controller also provides the Master Server with recovery data through the `updateRecoveryData` endpoint, which includes information about the current epoch, transaction logs, and other components needed for recovery.
Sources: [fdbserver/ClusterController.actor.cpp:247-248](), [fdbserver/ClusterController.actor.cpp:230-389](), [fdbserver/masterserver.actor.cpp:457-513]()

## Recovery Process

When a cluster recovers from a failure, the Cluster Controller recruits a Master Server (if one doesn't exist). The Master Server then participates in the recovery process by:

1. Establishing a new database epoch
2. Coordinating with Transaction Logs to recover committed transactions
3. Ensuring a consistent recovery point across the system

```mermaid
sequenceDiagram
    participant CC as "ClusterController"
    participant MS as "MasterServer"
    participant TLog as "TLogServer"
    participant Resolver as "Resolver"
    participant CP as "CommitProxy"
    
    CC->>MS: "recruitNewMaster()"
    MS->>CC: "RegisterMasterRequest"
    
    CC->>MS: "UpdateRecoveryDataRequest(recoveryTransactionVersion, lastEpochEnd)"
    MS->>CC: "Void"
    
    Note over MS: "Sets recoveryTransactionVersion<br/>and lastEpochEnd"
    
    MS->>TLog: "Recover"
    MS->>Resolver: "Recover"
    MS->>CP: "Recruit"
    
    Note over MS: "Establish database epoch"
    MS->>CC: "Recovery complete"
```

The Master Server receives recovery data through the `updateRecoveryData` endpoint, which includes:

- `recoveryTransactionVersion`: The version at which recovery completed
- `lastEpochEnd`: The version at which the previous epoch ended
- Information about commit proxies and resolvers
- Version epoch information for time-based versioning

This information allows the Master Server to establish a consistent starting point for the new epoch and coordinate with other components to complete the recovery process.
Sources: [design/recovery-internals.md:53-57](), [fdbserver/ClusterRecovery.actor.cpp:84-131](), [fdbserver/ClusterController.actor.cpp:230-389](), [fdbserver/masterserver.actor.cpp:457-513]()

## Internal Structure

### MasterData Class

The Master Server's state is encapsulated in the `MasterData` class, which maintains several key pieces of state:

```mermaid
classDiagram
    class MasterData {
        +UID dbgid
        +Version version
        +Version lastEpochEnd
        +Version recoveryTransactionVersion
        +NotifiedVersion liveCommittedVersion
        +Version minKnownCommittedVersion
        +double lastVersionTime
        +MasterInterface myInterface
        +ResolutionBalancer resolutionBalancer
        +std::map~UID, CommitProxyVersionReplies~ lastCommitProxyVersionReplies
        +Optional~Version~ referenceVersion
        +VersionVector ssVersionVector
        +bool databaseLocked
        +CounterCollection cc
    }
    
    class CommitProxyVersionReplies {
        +NotifiedVersion latestRequestNum
        +std::map~int64_t, GetCommitVersionReply~ replies
    }
```

Key state variables include:

- `version`: The current database version
- `lastVersionTime`: The time at which the last version was assigned
- `liveCommittedVersion`: The highest version that has been committed across all proxies
- `minKnownCommittedVersion`: The minimum known committed version
- `recoveryTransactionVersion`: The version at which recovery completed
- `lastCommitProxyVersionReplies`: Map of version replies for each Commit Proxy
- `referenceVersion`: Optional reference version for time-based versioning
- `ssVersionVector`: Version vector for storage servers (when enabled)
Sources: [fdbserver/masterserver.actor.cpp:251-304](), [fdbserver/MasterData.actor.h:30-100]()

### Main Actors

The Master Server's behavior is implemented through several key actors:

1. `masterServer`: The main actor that initializes the Master Server and manages its lifecycle
2. `provideVersions`: Handles version requests from Commit Proxies
3. `serveLiveCommittedVersion`: Handles committed version reporting and requests
4. `updateRecoveryData`: Processes recovery data from the Cluster Controller

```mermaid
graph TD
    MS["masterServer()"] --> PV["provideVersions()"]
    MS --> SLCV["serveLiveCommittedVersion()"]
    MS --> URD["updateRecoveryData()"]
    
    PV --> GV["getVersion()"]
    SLCV --> ULCV["updateLiveCommittedVersion()"]
    SLCV --> WFP["waitForPrev()"]
```

These actors work together to implement the Master Server's core responsibilities of version management and coordination.
Sources: [fdbserver/masterserver.actor.cpp:305-513](), [fdbserver/masterserver.actor.cpp:533-686]()

## Design Considerations

### Single Point of Authority

The Master Server is intentionally designed as a singleton component to provide a single, authoritative source of truth for versioning within the cluster. This design simplifies the versioning logic and avoids the complexity and overhead of distributed consensus protocols for version assignment.

While this makes the Master Server a single point of failure in terms of version assignment, FoundationDB's recovery mechanisms ensure that if the Master fails, a new one is quickly recruited to take its place. The system is designed to handle Master Server failures gracefully.
Sources: [design/recovery-internals.md:16-22]()

### Performance Implications

The centralized nature of the Master Server could potentially create a bottleneck in high-throughput scenarios. To mitigate this, FoundationDB uses several strategies:

1. **Version Batching**: Commit proxies batch multiple transactions into a single version request to reduce the load on the Master Server.
2. **Asynchronous Processing**: The Master Server processes version requests asynchronously to maximize throughput.
3. **Version Rate Control**: The Master Server controls the rate at which versions advance to prevent overwhelming the system.

These strategies allow the Master Server to handle high transaction rates while maintaining its role as the central authority for versioning.
Sources: [documentation/sphinx/source/read-write-path.rst:95-101](), [fdbserver/masterserver.actor.cpp:305-339](), [fdbserver/CommitProxyServer.actor.cpp:376-879]()

---

# Page: GRV Proxy and Ratekeeper

# GRV Proxy and Ratekeeper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/AI-generated/subsystem_10_ratekeeper.md](design/AI-generated/subsystem_10_ratekeeper.md)
- [fdbclient/CommitProxyInterface.cpp](fdbclient/CommitProxyInterface.cpp)
- [fdbclient/include/fdbclient/CommitProxyInterface.h](fdbclient/include/fdbclient/CommitProxyInterface.h)
- [fdbclient/include/fdbclient/CoordinationInterface.h](fdbclient/include/fdbclient/CoordinationInterface.h)
- [fdbclient/include/fdbclient/GrvProxyInterface.h](fdbclient/include/fdbclient/GrvProxyInterface.h)
- [fdbrpc/include/fdbrpc/TimedRequest.h](fdbrpc/include/fdbrpc/TimedRequest.h)
- [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h](fdbserver/core/include/fdbserver/core/RatekeeperInterface.h)
- [fdbserver/grvproxy/GrvProxyServer.cpp](fdbserver/grvproxy/GrvProxyServer.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.cpp](fdbserver/grvproxy/GrvQueueDelay.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.h](fdbserver/grvproxy/GrvQueueDelay.h)
- [fdbserver/grvproxy/GrvQueueDelayTests.cpp](fdbserver/grvproxy/GrvQueueDelayTests.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.cpp](fdbserver/grvproxy/GrvTransactionRateInfo.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.h](fdbserver/grvproxy/GrvTransactionRateInfo.h)
- [fdbserver/ratekeeper/RkTagThrottleCollection.cpp](fdbserver/ratekeeper/RkTagThrottleCollection.cpp)
- [fdbserver/ratekeeper/TagThrottler.cpp](fdbserver/ratekeeper/TagThrottler.cpp)
- [fdbserver/sequencer/ResolutionBalancer.cpp](fdbserver/sequencer/ResolutionBalancer.cpp)
- [flow/ProtocolVersion.h.cmake](flow/ProtocolVersion.h.cmake)
- [flow/ProtocolVersions.cmake](flow/ProtocolVersions.cmake)

</details>



This document describes the GRV (Get Read Version) Proxy and Ratekeeper components in FoundationDB, focusing on their roles in transaction processing and rate limiting. These components work together to control transaction throughput and ensure system stability.

For information about the Commit Proxy, see [Commit Proxy](#6.1). For information about the Master Server, see [Master Server](#6.3).

## Overview

The GRV Proxy and Ratekeeper are critical components in FoundationDB's transaction processing pipeline:

1.  **GRV Proxy**: Handles client requests for read versions, which are required to start a transaction. It communicates with the Master Server to obtain versions and applies rate limits provided by the Ratekeeper.
2.  **Ratekeeper**: Monitors system health metrics and dynamically adjusts transaction rate limits to prevent system overload. It collects metrics from storage servers, transaction logs, and other components to make informed throttling decisions.

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:46-88](), [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:77-89]()

## System Architecture

### GRV Proxy and Ratekeeper in the Transaction Flow

```mermaid
sequenceDiagram
    participant Client
    participant "GRV Proxy" as GRV
    participant "Ratekeeper" as RK
    participant "Master" as Master
    participant "Storage Servers" as SS
    participant "TLog Servers" as TLog

    Client->>GRV: GetReadVersion
    GRV->>RK: Check rate limits
    RK-->>GRV: Rate information
    GRV->>Master: Get version
    Master-->>GRV: Read version
    GRV-->>Client: Read version

    Client->>SS: Read operations
    SS-->>Client: Data

    Note over Client,TLog: Write path shown for context
    Client->>+"Commit Proxy": Commit transaction
    "Commit Proxy"->>RK: Check rate limits
    RK-->>+"Commit Proxy": Rate information
    "Commit Proxy"->>Master: Get commit version
    Master-->>+"Commit Proxy": Commit version
    "Commit Proxy"->>TLog: Log mutations
    "Commit Proxy"->>SS: Apply mutations
    "Commit Proxy"-->>-Client: Commit result
```

Sources: [fdbclient/include/fdbclient/CommitProxyInterface.h:112-113](), [fdbclient/include/fdbclient/GrvProxyInterface.h:33-46](), [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:77-89]()

### Ratekeeper Component Architecture

```mermaid
graph TB
    subgraph "Ratekeeper"
        RK["Ratekeeper"]
        RL["Rate Limits"]
        TM["Throttling Mechanisms"]
        HM["Health Metrics"]
    end

    subgraph "Monitored Components"
        SS["Storage Servers"]
        TL["TLog Servers"]
        BW["Blob Workers"]
    end

    subgraph "Clients"
        GRV["GRV Proxies"]
        CP["Commit Proxies"]
    end

    SS -->|"Storage metrics"| RK
    TL -->|"TLog metrics"| RK
    BW -->|"Blob metrics"| RK

    RK -->|"Collects"| HM
    RK -->|"Calculates"| RL
    RK -->|"Implements"| TM

    RK -->|"Transaction rate limits"| GRV
    RK -->|"Transaction rate limits"| CP
    TM -->|"Tag throttling"| GRV
    TM -->|"Tag throttling"| CP
```

Sources: [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:77-89](), [fdbserver/ratekeeper/TagThrottler.cpp:32-36]()

## GRV Proxy

The GRV Proxy is a server role that handles `GetReadVersionRequest` requests from clients. Its primary responsibility is to provide a consistent read version for transactions, ensuring causality and consistency. It also interacts with the Ratekeeper to enforce transaction rate limits.

### `GrvProxyServer` Actor

The `GrvProxyServer` actor [fdbserver/grvproxy/GrvProxyServer.cpp:29]() implements the GRV Proxy functionality. It manages incoming `GetReadVersionRequest` requests, interacts with the Master Server for version assignment, and applies rate limiting based on information from the Ratekeeper.

#### Request Handling

The `GrvProxyServer` maintains queues for different transaction priorities: system, default, and batch. When a `GetReadVersionRequest` [fdbclient/include/fdbclient/GrvProxyInterface.h:65-142]() arrives, it is added to the appropriate queue.

```mermaid
graph TD
    ClientRequest["GetReadVersionRequest"] --> GrvProxyServer
    subgraph GrvProxyServer
        SystemQueue["System Priority Queue"]
        DefaultQueue["Default Priority Queue"]
        BatchQueue["Batch Priority Queue"]
    end
    ClientRequest --> SystemQueue
    ClientRequest --> DefaultQueue
    ClientRequest --> BatchQueue
```

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:64-66](), [fdbclient/include/fdbclient/GrvProxyInterface.h:65-142]()

#### Read Version Assignment

The GRV Proxy obtains read versions from the Master Server. It ensures that the assigned version is consistent and respects any causal read requirements.

#### Rate Limiting Integration

The GRV Proxy communicates with the Ratekeeper to get current transaction rate limits. Before assigning a read version, it checks if the request can be fulfilled within the allowed rate. If not, the request might be delayed or rejected.

The `GrvProxyStats` [fdbserver/grvproxy/GrvProxyServer.cpp:46-88]() structure tracks various metrics related to GRV requests, including:
*   `txnRequestIn`, `txnRequestOut`, `txnRequestErrors`: Counts of incoming, outgoing, and erroneous GRV requests.
*   `txnStartIn`, `txnStartOut`, `txnStartBatch`: Counts of transactions started, categorized by priority.
*   `txnThrottled`: Number of transactions throttled by the Ratekeeper.
*   `systemGRVQueueSize`, `defaultGRVQueueSize`, `batchGRVQueueSize`: Current sizes of the GRV request queues.
*   `transactionRateAllowed`, `batchTransactionRateAllowed`: Current transaction rates allowed by the Ratekeeper.

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:46-88]()

### `GrvTransactionRateInfo`

The `GrvTransactionRateInfo` class [fdbserver/grvproxy/GrvTransactionRateInfo.h]() manages the rate limiting logic for a specific priority queue within the GRV Proxy. It uses a "budget" system to allow bursts of transactions while maintaining an overall average rate.

*   `rateWindow`: The time window over which the rate is smoothed.
*   `maxEmptyQueueBudget`: The maximum budget accumulated when the queue is empty.
*   `rate`: The current allowed transaction rate.
*   `smoothRate`, `smoothReleased`: Smoothers for tracking the allowed rate and released transactions.

The `canStart()` method [fdbserver/grvproxy/GrvTransactionRateInfo.cpp:32-34]() determines if a given number of transactions can be started immediately based on the current `limit` and `budget`. The `estimateDelay()` method [fdbserver/grvproxy/GrvTransactionRateInfo.cpp:36-46]() calculates the estimated delay if the transactions cannot be started immediately.

Sources: [fdbserver/grvproxy/GrvTransactionRateInfo.h](), [fdbserver/grvproxy/GrvTransactionRateInfo.cpp:26-30](), [fdbserver/grvproxy/GrvTransactionRateInfo.cpp:32-34](), [fdbserver/grvproxy/GrvTransactionRateInfo.cpp:36-46]()

### `GrvQueueDelay`

The `GrvQueueDelay` component [fdbserver/grvproxy/GrvQueueDelay.h]() provides utilities for estimating and managing delays in the GRV queues.

*   `GrvQueueTransactionCounts` [fdbserver/grvproxy/GrvQueueDelay.h:28-41]() tracks the number of transactions queued for each priority.
*   `estimateRemainingGrvQueueDelay()` [fdbserver/grvproxy/GrvQueueDelay.h:54-58]() calculates the estimated delay for a new request based on the current queue sizes and rate limits.
*   `shouldRejectForMaxGrvQueueDelay()` [fdbserver/grvproxy/GrvQueueDelay.h:60-62]() determines if a request should be rejected if its `maxGrvQueueDelayMS` [fdbclient/include/fdbclient/GrvProxyInterface.h:90]() is exceeded.

Sources: [fdbserver/grvproxy/GrvQueueDelay.h](), [fdbserver/grvproxy/GrvQueueDelay.h:28-41](), [fdbserver/grvproxy/GrvQueueDelay.h:54-58](), [fdbserver/grvproxy/GrvQueueDelay.h:60-62](), [fdbclient/include/fdbclient/GrvProxyInterface.h:90]()

## Ratekeeper

The Ratekeeper is responsible for dynamically adjusting transaction rate limits based on system health metrics. It prevents system overload by throttling transaction rates when necessary.

### Key Responsibilities

1.  **Monitor System Health**: Collects metrics from storage servers, transaction logs, and blob workers.
2.  **Calculate Rate Limits**: Determines appropriate transaction throughput limits.
3.  **Apply Throttling**: Communicates limits to GRV and Commit Proxies.
4.  **Tag-Based Throttling**: Throttles specific transaction tags that are causing high load.

Sources: [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:77-89](), [fdbserver/ratekeeper/TagThrottler.cpp:32-36]()

### Ratekeeper Interface

The `RatekeeperInterface` [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:29-52]() defines the communication interface for the Ratekeeper. Key requests include:

*   `getRateInfo`: Used by proxies to request current rate limits and health metrics.
*   `reportCommitCostEstimation`: Used by commit proxies to report transaction commit costs.

The `GetRateInfoReply` [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:77-89]() contains the `transactionRate`, `batchTransactionRate`, `leaseDuration`, `healthMetrics`, and `clientThrottledTags`.

Sources: [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:29-52](), [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:77-89]()

### Limiting Reasons

The Ratekeeper throttles transactions for various reasons, each identified by a specific `limitReason_t` value:

| Reason ID | Description |
|-----------|-------------|
| workload | Workload or read performance |
| storage_server_write_queue_size | Storage server performance (storage queue) |
| storage_server_write_bandwidth_mvcc | Storage server MVCC memory |
| storage_server_readable_behind | Storage server version falling behind |
| log_server_mvcc_write_bandwidth | Log server MVCC memory |
| log_server_write_queue | Storage server performance (log queue) |
| storage_server_min_free_space | Storage server running out of space (approaching 100MB limit) |
| storage_server_min_free_space_ratio | Storage server running out of space (approaching 5% limit) |
| log_server_min_free_space | Log server running out of space (approaching 100MB limit) |
| log_server_min_free_space_ratio | Log server running out of space (approaching 5% limit) |
| storage_server_durability_lag | Storage server durable version falling behind |
| storage_server_list_fetch_failed | Unable to fetch storage server list |
| blob_worker_lag | Blob worker granule version falling behind |
| blob_worker_missing | No blob workers are reporting metrics |

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:32-66]()

## Metrics Collection

### Storage Server Metrics

The Ratekeeper tracks various metrics from storage servers to make informed throttling decisions:

1.  **Queue Size**: Amount of data queued for writing
2.  **Durability Lag**: How far behind the durable version is
3.  **Free Space**: Available disk space
4.  **Input/Output Rates**: Data ingestion and durability rates

```mermaid
graph TD
    subgraph "Storage Server Metrics"
        SQ["Storage Queue Size"]
        DL["Durability Lag"]
        FS["Free Space"]
        IO["Input/Output Rates"]
    end

    subgraph "Ratekeeper"
        SM["Smoothed Metrics"]
        RL["Rate Limits"]
    end

    SQ --> SM
    DL --> SM
    FS --> SM
    IO --> SM
    SM --> RL
```

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:158-209](), [fdbserver/grvproxy/GrvProxyServer.cpp:1469-1573]()

### TLog Metrics

Similar to storage servers, the Ratekeeper also monitors transaction logs:

1.  **Queue Size**: Amount of data queued for durability
2.  **Free Space**: Available disk space
3.  **Input/Output Rates**: Data ingestion and durability rates

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:260-290](), [fdbserver/grvproxy/GrvProxyServer.cpp:1575-1602]()

### Blob Worker Metrics

For clusters with blob storage enabled, the Ratekeeper monitors blob workers:

1.  **Version Lag**: How far behind blob workers are in processing data
2.  **Worker Availability**: Whether blob workers are reporting metrics

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:384-473]()

## Rate Calculation

### Update Rate Process

The Ratekeeper periodically updates rate limits based on collected metrics. The `updateRate` method is the core of this process:

```mermaid
flowchart TD
    Start["Start updateRate()"]
    CalcActualTPS["Calculate actual TPS"]
    InitLimit["Initialize tpsLimit to infinity"]

    subgraph "Storage Server Limits"
        CheckSS["Check each Storage Server"]
        CalcSSLimit["Calculate SS limit"]
        UpdateSSLimit["Update tpsLimit if lower"]
    end

    subgraph "TLog Limits"
        CheckTL["Check each TLog"]
        CalcTLLimit["Calculate TLog limit"]
        UpdateTLLimit["Update tpsLimit if lower"]
    end

    subgraph "Blob Worker Limits"
        CheckBW["Check Blob Workers"]
        CalcBWLimit["Calculate BW limit"]
        UpdateBWLimit["Update tpsLimit if lower"]
    end

    ApplyBounds["Apply min/max bounds to tpsLimit"]
    End["End updateRate()"]

    Start --> CalcActualTPS --> InitLimit
    InitLimit --> CheckSS --> CalcSSLimit --> UpdateSSLimit
    UpdateSSLimit --> CheckTL --> CalcTLLimit --> UpdateTLLimit
    UpdateTLLimit --> CheckBW --> CalcBWLimit --> UpdateBWLimit
    UpdateBWLimit --> ApplyBounds --> End
```

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:825-1443]()

### Throttling Mechanisms

The Ratekeeper employs several throttling mechanisms:

1.  **Global Transaction Rate Limiting**: Limits overall transaction throughput.
2.  **Transaction Priority**: Different limits for default vs. batch priority transactions.
3.  **Tag-Based Throttling**: Throttles specific transaction tags causing high load.

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:825-1443]()

## GRV Proxy Interaction

### Rate Information Exchange

The GRV Proxy periodically requests rate information from the Ratekeeper:

```mermaid
sequenceDiagram
    participant GRV as "GRV Proxy"
    participant RK as "Ratekeeper"

    GRV->>RK: GetRateInfoRequest
    Note over RK: Update transaction statistics
    Note over RK: Calculate current limits
    RK-->>GRV: GetRateInfoReply
    Note over GRV: Apply transaction rate limits
    Note over GRV: Apply tag throttling
```

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:597-660]()

### Rate Information Response

When a GRV Proxy requests rate information, the Ratekeeper responds with:

1.  **Transaction Rate**: Maximum transactions per second (`transactionRate`).
2.  **Batch Transaction Rate**: Maximum batch transactions per second (`batchTransactionRate`).
3.  **Lease Duration**: How long the limits are valid (`leaseDuration`).
4.  **Throttled Tags**: Tags that should be throttled and their limits (`clientThrottledTags`).
5.  **Health Metrics**: System health information (`healthMetrics`).

Sources: [fdbserver/core/include/fdbserver/core/RatekeeperInterface.h:77-89]()

## Monitoring and Diagnostics

### Health Metrics

The Ratekeeper maintains a comprehensive set of health metrics:

1.  **Storage Server Metrics**: Queue sizes, durability lags, CPU/disk usage.
2.  **TLog Metrics**: Queue sizes.
3.  **System-Wide Metrics**: Transaction rates, limiting reasons.

These metrics are used both for rate limiting decisions and for monitoring system health.

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:1409-1437]()

### Tracing and Logging

The Ratekeeper logs detailed information about its decisions:

1.  **Rate Limit Changes**: When and why limits change.
2.  **Limiting Components**: Which components are causing throttling.
3.  **System Health**: Overall system health metrics.

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:1409-1437]()

## Configuration

### Knobs and Parameters

The Ratekeeper's behavior is controlled by various knobs:

| Knob | Description |
|------|-------------|
| TARGET_BYTES_PER_STORAGE_SERVER | Target queue size for storage servers |
| SPRING_BYTES_STORAGE_SERVER | Spring constant for storage server throttling |
| TARGET_BYTES_PER_TLOG | Target queue size for transaction logs |
| SPRING_BYTES_TLOG | Spring constant for transaction log throttling |
| MAX_TL_SS_VERSION_DIFFERENCE | Maximum allowed version difference |
| TARGET_DURABILITY_LAG_VERSIONS | Target durability lag in versions |
| RATEKEEPER_DEFAULT_LIMIT | Default transaction rate limit |
| RATEKEEPER_MIN_RATE | Minimum transaction rate |
| RATEKEEPER_MAX_RATE | Maximum transaction rate |

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:768-797](), [fdbserver/grvproxy/GrvProxyServer.cpp:1603-1624]()

## Advanced Features

### Tag-Based Throttling

The `TagThrottler` [fdbserver/ratekeeper/TagThrottler.cpp:32]() component within the Ratekeeper can throttle specific transaction tags that are causing high load. This is managed through the system keyspace, specifically `tagThrottleKeys` and `tagThrottleAutoEnabledKey` [fdbserver/ratekeeper/TagThrottler.cpp:48-49]().

1.  **Global Tag Throttling**: Throttles tags across all proxies.
2.  **Auto-Throttling**: Automatically identifies and throttles problematic tags based on `AUTO_THROTTLE_TARGET_TAG_BUSYNESS` and `MIN_TAG_COST` [fdbserver/ratekeeper/TagThrottler.cpp:148-149](). The `tryUpdateAutoThrottling` method [fdbserver/ratekeeper/TagThrottler.cpp:147-170]() handles this.
3.  **Manual Throttling**: Allows manual throttling of specific tags via `ThrottleApi::throttleTags` [fdbserver/ratekeeper/TagThrottler.cpp:159-166]().
4.  **Monitoring Throttling Changes**: The `monitorThrottlingChanges` actor [fdbserver/ratekeeper/TagThrottler.cpp:37-145]() continuously watches for changes in tag throttling configuration in the system keyspace.

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:991](), [fdbserver/ratekeeper/TagThrottler.cpp:32](), [fdbserver/ratekeeper/TagThrottler.cpp:37-145](), [fdbserver/ratekeeper/TagThrottler.cpp:48-49](), [fdbserver/ratekeeper/TagThrottler.cpp:147-170](), [fdbserver/ratekeeper/TagThrottler.cpp:148-149](), [fdbserver/ratekeeper/TagThrottler.cpp:159-166]()

### Hot Shard Monitoring

The Ratekeeper can identify and throttle hot shards:

1.  **Hot Shard Detection**: Identifies shards with high write activity.
2.  **Throttling**: Communicates hot shards to commit proxies for throttling.

Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:340-382]()

## Conclusion

The GRV Proxy and Ratekeeper are essential components in FoundationDB's transaction processing pipeline. The GRV Proxy handles client requests for read versions, while the Ratekeeper monitors system health and dynamically adjusts transaction rate limits to prevent system overload. Together, they ensure that the system remains stable and responsive under varying workloads.

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/KnobValue.cpp](fdbclient/KnobValue.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/FailureMonitor.cpp](fdbrpc/FailureMonitor.cpp)
- [fdbrpc/HealthMonitor.cpp](fdbrpc/HealthMonitor.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [flow/FileTraceLogWriter.cpp](flow/FileTraceLogWriter.cpp)
- [flow/FileTraceLogWriter.h](flow/FileTraceLogWriter.h)
- [flow/JsonTraceLogFormatter.cpp](flow/JsonTraceLogFormatter.cpp)
- [flow/JsonTraceLogFormatter.h](flow/JsonTraceLogFormatter.h)
- [flow/Knobs.cpp](flow/Knobs.cpp)
- [flow/ThreadHelper.cpp](flow/ThreadHelper.cpp)
- [flow/Trace.cpp](flow/Trace.cpp)
- [flow/WipedString.cpp](flow/WipedString.cpp)
- [flow/XmlTraceLogFormatter.cpp](flow/XmlTraceLogFormatter.cpp)
- [flow/XmlTraceLogFormatter.h](flow/XmlTraceLogFormatter.h)
- [flow/include/flow/Knobs.h](flow/include/flow/Knobs.h)
- [flow/include/flow/Trace.h](flow/include/flow/Trace.h)

</details>



This document describes the configuration system in FoundationDB, focusing on the knobs mechanism that controls various behaviors of the database system. It covers how to configure FoundationDB settings, understand their impact, and tune them for different workloads and environments. For information about database cluster configuration, see [Core Architecture](#1.1).

## Overview of Configuration System

FoundationDB uses a "knobs" system for configuration parameters that control various aspects of the database's behavior. These knobs are defined and organized in C++ classes, with two main categories:

- **ServerKnobs**: Control server-side behaviors (storage, transaction processing, data distribution)
- **ClientKnobs**: Control client-side behaviors (transaction retries, timeouts, caching)

The knobs system provides operational flexibility without requiring code changes. Most knobs have carefully tuned default values that work well for common use cases, but they can be adjusted for specific workloads or troubleshooting.

### Configuration Flow Diagram

```mermaid
flowchart TB
    subgraph "Knobs System"
        SK["ServerKnobs"]
        CK["ClientKnobs"]
        FK["FlowKnobs"]
    end
    
    subgraph "Configuration Sources"
        DF["Default Values"]
        CF["Configuration Files"]
        CL["Command Line"]
        DC["Dynamic Config"]
    end
    
    subgraph "Components Using Knobs"
        SS["StorageServer"]
        TL["TLogServer"]
        RK["Ratekeeper"]
        DD["DataDistributor"]
        CP["CommitProxy"]
        BW["BlobWorker"]
        Client["FDB Client"]
        Flow["Flow Library"]
    end
    
    DF --> SK
    DF --> CK
    DF --> FK
    CF --> SK
    CF --> CK
    CF --> FK
    CL --> SK
    CL --> CK
    CL --> FK
    DC --> SK
    DC --> CK
    DC --> FK
    
    SK --> SS
    SK --> TL
    SK --> RK
    SK --> DD
    SK --> CP
    SK --> BW
    CK --> Client
    FK --> Flow
    FK --> Client
    FK --> SS
    FK --> TL
    FK --> RK
    FK --> DD
    FK --> CP
    FK --> BW
```

Sources: [fdbclient/include/fdbclient/Knobs.h](), [fdbclient/ClientKnobs.cpp](), [flow/Knobs.cpp]()

## Knob Structure and Organization

Knobs are organized into categories based on the components they affect. The knobs are defined as member variables in their respective classes (`FlowKnobs`, `ClientKnobs`, and `ServerKnobs`).

### Flow Knobs

`FlowKnobs` contain parameters related to the core `flow` library, which provides asynchronous programming primitives and utilities used throughout FoundationDB. These knobs affect fundamental behaviors like networking, tracing, and memory management.

```mermaid
classDiagram
    class FlowKnobs {
        +int AUTOMATIC_TRACE_DUMP
        +double PREVENT_FAST_SPIN_DELAY
        +bool ENABLE_COORDINATOR_DNS_CACHE
        +double TRACING_SAMPLE_RATE
        +std::string METRICS_DATA_MODEL
        +double CONNECTION_MONITOR_LOOP_TIME
        +double CONNECTION_ID_TIMEOUT
        +bool AUDIT_LOGGING_ENABLED
        +int64_t PAGE_CACHE_4K
        +initialize(Randomize, IsSimulated)
    }
```

Sources: [flow/include/flow/Knobs.h:98-239]()

### Client Knobs

The `ClientKnobs` class contains configuration parameters primarily affecting the FoundationDB client library. These include settings for transaction retries, timeouts, caching, and interactions with proxies.

```mermaid
classDiagram
    class ClientKnobs {
        +int TOO_MANY
        +double SYSTEM_MONITOR_INTERVAL
        +double FAILURE_MAX_DELAY
        +double COORDINATOR_RECONNECTION_DELAY
        +int MAX_COMMIT_PROXY_CONNECTIONS
        +double WRONG_SHARD_SERVER_DELAY
        +int TRANSACTION_SIZE_LIMIT
        +int KRM_GET_RANGE_LIMIT
        +int DEFAULT_MAX_OUTSTANDING_WATCHES
        +int64_t VERSIONS_PER_SECOND
        +int BACKUP_LOCAL_FILE_WRITE_BLOCK
        +initialize(Randomize, IsSimulated)
    }
```

Sources: [fdbclient/include/fdbclient/Knobs.h:38-200]()

### Server Knobs

The `ServerKnobs` class contains hundreds of configuration parameters organized by functional area, affecting server-side components like storage servers, transaction logs, and data distribution.

```mermaid
classDiagram
    class ServerKnobs {
        +bool ALLOW_DANGEROUS_KNOBS
        +int64_t VERSIONS_PER_SECOND
        +int64_t MAX_VERSIONS_IN_FLIGHT
        +double TLOG_TIMEOUT
        +int DESIRED_TOTAL_BYTES
        +double HEALTH_POLL_TIME
        +int ROCKSDB_BACKGROUND_PARALLELISM
        +int STORAGE_SERVER_REBOOT_ON_IO_TIMEOUT
        +init(...)
        +initialize(Randomize, ClientKnobs*, IsSimulated)
    }
```

Sources: [fdbclient/include/fdbclient/ServerKnobs.h]()

### Key Knob Categories

ServerKnobs are organized into the following primary categories:

| Category | Purpose | Example Knobs |
|----------|---------|---------------|
| Versioning | Controls version management and transaction lifetimes | `VERSIONS_PER_SECOND`, `MAX_VERSIONS_IN_FLIGHT` |
| TLogs | Configuration for Transaction Logs | `TLOG_TIMEOUT`, `TARGET_BYTES_PER_TLOG` |
| Storage | Parameters for storage servers and engines | `STORAGE_SERVER_REBOOT_ON_IO_TIMEOUT`, `TARGET_BYTES_PER_STORAGE_SERVER` |
| Data Distribution | Controls shard management and data movement | `SHARD_BYTES_PER_SQRT_BYTES`, `DD_MOVE_KEYS_PARALLELISM` |
| RocksDB | Specific settings for the RocksDB storage engine | `ROCKSDB_BACKGROUND_PARALLELISM`, `ROCKSDB_MEMTABLE_BYTES` |
| Ratekeeper | Performance limiting and throttling | `TARGET_BYTES_PER_STORAGE_SERVER`, `SPRING_BYTES_STORAGE_SERVER` |
| Backup & Restore | Controls for backup and restore operations | `BACKUP_TASKS_PER_AGENT`, `RESTORE_WRITE_CONCURRENCY` |

Here's an example of some version management knobs:

```
VERSIONS_PER_SECOND                 1e6
MAX_VERSIONS_IN_FLIGHT              100 * VERSIONS_PER_SECOND
MAX_READ_TRANSACTION_LIFE_VERSIONS  5 * VERSIONS_PER_SECOND
MAX_WRITE_TRANSACTION_LIFE_VERSIONS 5 * VERSIONS_PER_SECOND
```

Sources: [fdbclient/ServerKnobs.cpp](), [fdbserver/Ratekeeper.actor.cpp]()

## Configuration Initialization

Knobs are initialized with default values when the system starts. The initialization process can be customized based on:

1.  **Environment**: Different values for production vs. simulation
2.  **Randomization**: Values can be randomized for testing (BUGGIFY)
3.  **Dependencies**: Some knobs derive their values from other knobs

### Knob Initialization Sequence

```mermaid
sequenceDiagram
    participant Process as "FDB Process"
    participant FK as "FlowKnobs"
    participant CK as "ClientKnobs"
    participant SK as "ServerKnobs"
    participant Random as "Randomization (BUGGIFY)"
    
    Process->>FK: Create FlowKnobs
    FK->>FK: initialize(randomize, isSimulated)
    FK->>Random: Randomize if enabled
    Random-->>FK: Randomized values
    FK-->>Process: Initialized FlowKnobs
    
    Process->>CK: Create ClientKnobs
    CK->>CK: initialize(randomize, isSimulated)
    CK->>Random: Randomize if enabled
    Random-->>CK: Randomized values
    CK-->>Process: Initialized ClientKnobs
    
    Process->>SK: Create ServerKnobs
    SK->>SK: initialize(randomize, clientKnobs, isSimulated)
    SK->>Random: Randomize if enabled
    Random-->>SK: Randomized values
    SK->>CK: Get dependent values
    CK-->>SK: Client knob values
    SK->>SK: Compute derived values
    SK-->>Process: Initialized ServerKnobs
```

The initialization process includes setting default values, applying any command-line overrides, and computing derived values. For testing purposes, the BUGGIFY system can randomize certain knobs to stress-test edge cases. The `INIT_KNOB` macro is used to initialize knobs and register them with the `Knobs` base class for runtime access and modification [flow/include/flow/Knobs.h:35]().

Sources: [fdbclient/ClientKnobs.cpp:39-40](), [fdbclient/ServerKnobs.cpp](), [flow/Knobs.cpp:34-35](), [flow/include/flow/Knobs.h:35]()

## Key Configuration Areas

### Storage Engine Configuration

FoundationDB supports multiple storage engines, with RocksDB being the primary one. RocksDB configuration includes:

1.  **Memory Management**: Cache sizes, memtable limits
2.  **Disk I/O**: Compression, file sizes, block settings
3.  **Performance**: Background threads, compaction settings
4.  **Throttling**: Write rate limiters, stall conditions

#### RocksDB Configuration Knobs

| Knob | Default Value | Purpose |
|------|---------------|---------|
| `ROCKSDB_BACKGROUND_PARALLELISM` | 2 | Number of background threads for compaction |
| `ROCKSDB_PREFIX_LEN` | 6 | Prefix length for prefix-based seeks |
| `ROCKSDB_MEMTABLE_BYTES` | 64MB | Size of in-memory write buffer |
| `ROCKSDB_BLOCK_CACHE_SIZE` | 256MB | Size of block cache for read operations |

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp](), [fdbserver/KeyValueStoreShardedRocksDB.actor.cpp]()

### Data Distribution Configuration

Data distribution knobs control how data is distributed across storage servers:

1.  **Shard Management**: Size limits, splitting/merging criteria
2.  **Team Formation**: Team size, redundancy
3.  **Load Balancing**: How data is moved based on server load
4.  **Physical Shard Movement**: Controls for moving physical data

### Data Distribution Flow

```mermaid
flowchart LR
    subgraph "Data Distribution Knobs"
        SHARD_BYTES["SHARD_BYTES_PER_SQRT_BYTES"]
        MIN_SHARD["MIN_SHARD_BYTES"]
        MAX_SHARD["MAX_SHARD_BYTES"]
        TEAMS["DESIRED_TEAMS_PER_SERVER"]
        MOVE_KEYS["DD_MOVE_KEYS_PARALLELISM"]
    end
    
    subgraph "DataDistributor"
        SPLIT["ShardTracker::split"]
        MERGE["ShardTracker::merge"]
        MOVE["MoveKeys"]
        TEAMS_FORM["TeamCollection::addTeam"]
    end
    
    SHARD_BYTES --> SPLIT
    MIN_SHARD --> MERGE
    MAX_SHARD --> SPLIT
    TEAMS --> TEAMS_FORM
    MOVE_KEYS --> MOVE
```

Sources: [fdbclient/ServerKnobs.cpp](), [fdbserver/DataDistribution.actor.cpp]()

### Performance Tuning and Rate Limiting

The Ratekeeper component uses knobs to control system performance:

1.  **Transaction Rate Limiting**: Controls how many transactions are allowed
2.  **Storage Queue Limits**: Prevents storage servers from being overwhelmed
3.  **Priority Management**: Controls resource allocation between operations

#### Ratekeeper Configuration

| Knob | Purpose | Impact |
|------|---------|--------|
| `TARGET_BYTES_PER_STORAGE_SERVER` | Target queue size for storage servers | Controls when to throttle transactions |
| `SPRING_BYTES_STORAGE_SERVER` | Buffer below target before throttling stops | Prevents oscillation in throttling |
| `TARGET_BYTES_PER_TLOG` | Target queue size for transaction logs | Controls when to throttle transactions |
| `MAX_TL_SS_VERSION_DIFFERENCE` | Maximum version lag between TLogs and storage | Prevents storage from falling too far behind |

Sources: [fdbserver/Ratekeeper.actor.cpp:508-524]()

### Checkpoint and Restore Configuration

Controls for backup, checkpoint, and restore operations:

1.  **Checkpoint Format**: Controls how checkpoints are created/stored
2.  **Restore Scheduling**: Controls parallelism during restores
3.  **Backup Containers**: Settings for backup storage

The `BackupContainer` and `BackupContainerFileSystem` classes manage how backup data is stored and accessed, with various knobs controlling aspects like write chunk sizes and concurrency. For details, see [Backup and Restore](#5.5).

Sources: [fdbserver/RocksDBCheckpointUtils.actor.cpp](), [fdbserver/RestoreWorker.actor.cpp](), [fdbclient/BackupContainer.h:47-65](), [fdbclient/BackupContainer.cpp:51-58](), [fdbclient/include/fdbclient/BackupContainerFileSystem.h:69-70]()

## Configuration Tunables for Common Scenarios

### Memory-Constrained Environments

For systems with limited memory:
- Reduce `ROCKSDB_BLOCK_CACHE_SIZE`
- Lower `ROCKSDB_MEMTABLE_BYTES`
- Reduce `MAX_OUTSTANDING_WATCHES` if not heavily using watches

### High-Performance Workloads

For high-throughput systems:
- Increase `ROCKSDB_BACKGROUND_PARALLELISM`
- Consider increasing `MAX_WRITE_BUFFER_NUMBER`
- Adjust `VERSIONS_PER_SECOND` for high transaction rates

### Large Datasets

For extremely large databases:
- Adjust `SHARD_BYTES_PER_SQRT_BYTES` to control shard sizes
- Increase `MAX_DATA_DISTRIBUTION_TEAM_SIZE` for better balancing
- Consider `PERPETUAL_WIGGLE_DELAY` settings for ongoing maintenance

## Testing and Simulation

The knobs system has special features for testing and simulation:

1.  **BUGGIFY**: Randomize values to find edge case bugs. This is often enabled when `randomize` is true during knob initialization [flow/Knobs.cpp:56]().
2.  **IsSimulated**: Different defaults for simulation vs. production. Many knobs have conditional initializations based on `isSimulated` [flow/Knobs.cpp:109]().
3.  **Deterministic randomization**: For reproducible tests.

```
if (randomize && BUGGIFY) MAX_READ_TRANSACTION_LIFE_VERSIONS = VERSIONS_PER_SECOND;
```

Sources: [fdbclient/ServerKnobs.cpp:46-47](), [flow/Knobs.cpp:56](), [flow/Knobs.cpp:109]()

## Platform-Specific Considerations

Some configuration settings are platform-specific:

1.  **Linux-specific**: Direct I/O settings, file system configurations
2.  **Windows-specific**: Memory management, I/O completion ports
3.  **macOS-specific**: File system differences

For example, some RocksDB settings are configured differently based on platform:

```
options.use_direct_reads = SERVER_KNOBS->ROCKSDB_USE_DIRECT_READS; // Linux-specific
```

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp:276]()

## Runtime Configuration Changes

While most knobs are set at startup, some can be changed at runtime:

1.  **Configuration Database**: Some settings can be changed via special keys.
2.  **Hot Reloadable**: Some settings can be changed without restart.
3.  **Requires Restart**: Some fundamental settings require process restart.

The `Knobs` base class provides methods like `setKnob` and `parseKnobValue` to facilitate runtime modification of configuration parameters [flow/include/flow/Knobs.h:67-84]().

Sources: [fdbserver/Ratekeeper.actor.cpp:80-90](), [flow/include/flow/Knobs.h:67-84]()

## Best Practices

1.  **Minimal Changes**: Only modify knobs when necessary and understand their impact.
2.  **Testing**: Test configuration changes in non-production environments first.
3.  **Documentation**: Document all non-default settings for operational clarity.
4.  **Monitoring**: Monitor system behavior after configuration changes.
5.  **Incremental Changes**: Make incremental rather than sweeping changes.

## Conclusion

The FoundationDB knobs system provides extensive configuration options that allow tuning for different workloads and environments. While the default values work well for most use cases, understanding these configuration options is essential for optimizing performance, troubleshooting issues, and adapting to specific operational requirements.

For most users, the default configuration is sufficient and optimal. Always consult with FoundationDB experts before making significant configuration changes to production environments.

For detailed information on specific configuration aspects, refer to the following child pages:
- [Knobs System](#7.1)
- [Performance Tuning](#7.2)
- [Platform-specific Configuration](#7.3)
- [Tracing and Monitoring](#7.4)

---

# Page: Knobs System

# Knobs System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/KnobValue.cpp](fdbclient/KnobValue.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/FailureMonitor.cpp](fdbrpc/FailureMonitor.cpp)
- [fdbrpc/HealthMonitor.cpp](fdbrpc/HealthMonitor.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbserver/core/MoveKeys.cpp](fdbserver/core/MoveKeys.cpp)
- [fdbserver/core/ServerKnobs.cpp](fdbserver/core/ServerKnobs.cpp)
- [fdbserver/core/include/fdbserver/core/Knobs.h](fdbserver/core/include/fdbserver/core/Knobs.h)
- [fdbserver/core/include/fdbserver/core/QuietDatabase.h](fdbserver/core/include/fdbserver/core/QuietDatabase.h)
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp](fdbserver/datadistributor/DDRelocationQueue.actor.cpp)
- [fdbserver/datadistributor/DDRelocationQueue.h](fdbserver/datadistributor/DDRelocationQueue.h)
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp](fdbserver/datadistributor/DDTeamCollection.actor.cpp)
- [fdbserver/datadistributor/DDTxnProcessor.cpp](fdbserver/datadistributor/DDTxnProcessor.cpp)
- [fdbserver/datadistributor/DataDistribution.cpp](fdbserver/datadistributor/DataDistribution.cpp)
- [fdbserver/datadistributor/ExclusionTracker.h](fdbserver/datadistributor/ExclusionTracker.h)
- [fdbserver/datadistributor/MockGlobalState.cpp](fdbserver/datadistributor/MockGlobalState.cpp)
- [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h](fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h)
- [flow/FileTraceLogWriter.cpp](flow/FileTraceLogWriter.cpp)
- [flow/FileTraceLogWriter.h](flow/FileTraceLogWriter.h)
- [flow/JsonTraceLogFormatter.cpp](flow/JsonTraceLogFormatter.cpp)
- [flow/JsonTraceLogFormatter.h](flow/JsonTraceLogFormatter.h)
- [flow/Knobs.cpp](flow/Knobs.cpp)
- [flow/ThreadHelper.cpp](flow/ThreadHelper.cpp)
- [flow/Trace.cpp](flow/Trace.cpp)
- [flow/WipedString.cpp](flow/WipedString.cpp)
- [flow/XmlTraceLogFormatter.cpp](flow/XmlTraceLogFormatter.cpp)
- [flow/XmlTraceLogFormatter.h](flow/XmlTraceLogFormatter.h)
- [flow/include/flow/Knobs.h](flow/include/flow/Knobs.h)
- [flow/include/flow/Trace.h](flow/include/flow/Trace.h)

</details>



The Knobs System in FoundationDB is a comprehensive configuration framework that allows for fine-tuning various parameters of the database system. These parameters, called "knobs," control a wide range of behaviors from memory usage and timeouts to operational parameters like data distribution policies. The Knobs System enables administrators to optimize FoundationDB for different workloads and environments by adjusting parameters that affect every component of the system.

## Knobs System Architecture

The Knobs System is organized into separate classes that encapsulate related configuration parameters. The two primary knob classes are:

```mermaid
graph TD
    KnobsImpl["KnobsImpl<T> (Base Template Class)"]
    FlowKnobs["FlowKnobs"]
    ServerKnobs["ServerKnobs"]
    ClientKnobs["ClientKnobs"]
    
    KnobsImpl --> FlowKnobs
    KnobsImpl --> ServerKnobs
    KnobsImpl --> ClientKnobs
    
    subgraph "Flow Components"
        Trace["Trace"]
        ConnectionMonitor["ConnectionMonitor"]
        FlowTransport["FlowTransport"]
    end

    subgraph "Server Components"
        StorageServer["StorageServer"]
        TLog["TLogServer"]
        Ratekeeper["Ratekeeper"]
        DataDistributor["DataDistributor"]
        RocksDB["KeyValueStoreRocksDB"]
        BlobWorker["BlobWorker"]
    end
    
    subgraph "Client Components"
        DatabaseContext["DatabaseContext"]
        MultiVersionClient["MultiVersionClient"]
        Transaction["Transaction"]
    end
    
    FlowKnobs --> Trace
    FlowKnobs --> ConnectionMonitor
    FlowKnobs --> FlowTransport

    ServerKnobs --> StorageServer
    ServerKnobs --> TLog
    ServerKnobs --> Ratekeeper
    ServerKnobs --> DataDistributor
    ServerKnobs --> RocksDB
    ServerKnobs --> BlobWorker
    
    ClientKnobs --> DatabaseContext
    ClientKnobs --> MultiVersionClient
    ClientKnobs --> Transaction
```

Sources: [flow/include/flow/Knobs.h:98-96](), [fdbclient/include/fdbclient/Knobs.h:29-29](), [fdbserver/core/include/fdbserver/core/Knobs.h:34-34]()

### Types of Knobs

#### Flow Knobs
Flow knobs control parameters related to the core Flow framework, which handles asynchronous operations, networking, and tracing. These are fundamental to all FoundationDB processes. Examples include:
- **Tracing**: `WRITE_TRACING_ENABLED`, `TRACING_SAMPLE_RATE` [flow/Knobs.cpp:94-95]()
- **Networking**: `CONNECTION_MONITOR_TIMEOUT`, `MAX_RECONNECTION_TIME` [flow/Knobs.cpp:110-120]()
- **Memory Management**: `FAST_ALLOC_LOGGING_BYTES`, `HUGE_ARENA_LOGGING_BYTES` [flow/Knobs.cpp:81-83]()

#### Client Knobs
Client knobs control client-side behavior for applications connecting to FoundationDB, including:

- **Transaction Management**: Controls transaction behavior (`MAX_TRANSACTION_SIZE`, `MAX_RETRY_DELAY`) [fdbclient/ClientKnobs.cpp:177-178]()
- **Connection Management**: Parameters for client connections (`COORDINATOR_RECONNECTION_DELAY`, `MAX_COMMIT_PROXY_CONNECTIONS`) [fdbclient/ClientKnobs.cpp:157-160]()
- **Caching**: Controls client-side caching behavior (`MAX_CLIENT_STATUS_AGE`) [fdbclient/ClientKnobs.cpp:159]()
- **Throttling**: Client-side throttling parameters (`TAG_THROTTLING_PAGE_SIZE`) [fdbclient/ClientKnobs.cpp:200]()

#### Server Knobs
Server knobs control server-side behavior and are defined in the `ServerKnobs` class. The class contains hundreds of parameters organized into logical groups that control different aspects of the system, such as:

- **Version Management**: Controls how database versions advance (`VERSIONS_PER_SECOND`, `MAX_VERSIONS_IN_FLIGHT`) [fdbserver/core/include/fdbserver/core/Knobs.h:39-56]()
- **TLog (Transaction Log)**: Configuration for transaction logs (`TLOG_TIMEOUT`, `DESIRED_TOTAL_BYTES`) [fdbserver/core/include/fdbserver/core/Knobs.h:65-134]()
- **Data Distribution**: Parameters for data sharding and movement (`DD_MOVE_KEYS_PARALLELISM`, `SHARD_BYTES_RATIO`) [fdbserver/core/include/fdbserver/core/Knobs.h:136-152]()
- **Storage Engine**: Configurations for storage engines like RocksDB (`ROCKSDB_MEMTABLE_BYTES`) [fdbserver/core/include/fdbserver/core/Knobs.h:200-220]()
- **Performance Tuning**: Various performance parameters (`TARGET_BYTES_PER_STORAGE_SERVER`) [fdbserver/core/include/fdbserver/core/Knobs.h:222-230]()
- **Recovery**: Controls system recovery behavior (`INITIAL_FAILURE_REACTION_DELAY`) [fdbserver/core/include/fdbserver/core/Knobs.h:232-233]()
- **Ratekeeper**: Controls throttling and rate limiting (`TARGET_BYTES_PER_STORAGE_SERVER`, `SPRING_BYTES_STORAGE_SERVER`) [fdbserver/core/include/fdbserver/core/Knobs.h:222-230]()
- **Blob Storage**: Parameters for blob storage system (`BW_THROTTLING_ENABLED`, `TARGET_BW_LAG`) [fdbserver/core/include/fdbserver/core/Knobs.h:240-244]()

### Knob Initialization Flow

Knobs follow a defined lifecycle from definition to usage:

```mermaid
flowchart TD
    Define["Define knobs in header files (e.g., FlowKnobs.h, ClientKnobs.h, ServerKnobs.h)"]
    Initialize["Initialize with defaults in CPP files (e.g., FlowKnobs.cpp, ClientKnobs.cpp, ServerKnobs.cpp)"]
    Override["Override through configuration (e.g., fdb.cluster, command line, runtime)"]
    Access["Access in system components (e.g., Trace, Ratekeeper, KeyValueStoreRocksDB)"]
    
    Define --> Initialize
    Initialize --> Override
    Override --> Access
    
    subgraph "Example: Flow Knob (WRITE_TRACING_ENABLED)"
        DefineFlowKnob["Define WRITE_TRACING_ENABLED in flow/include/flow/Knobs.h"]
        InitFlowKnob["Initialize in flow/Knobs.cpp"]
        UseFlowKnob["Used in flow/Trace.cpp"]
    end

    subgraph "Example: Client Knob (MAX_TRANSACTION_SIZE)"
        DefineClientKnob["Define MAX_TRANSACTION_SIZE in fdbclient/include/fdbclient/Knobs.h"]
        InitClientKnob["Initialize in fdbclient/ClientKnobs.cpp"]
        UseClientKnob["Used in fdbclient/NativeAPI.actor.cpp"]
    end
    
    subgraph "Example: Server Knob (ROCKSDB_MEMTABLE_BYTES)"
        DefineServerKnob["Define ROCKSDB_MEMTABLE_BYTES in fdbserver/core/include/fdbserver/core/Knobs.h"]
        InitServerKnob["Initialize in fdbserver/core/ServerKnobs.cpp"]
        UseServerKnob["Used in fdbserver/KeyValueStoreRocksDB.actor.cpp"]
    end
    
    DefineFlowKnob --> InitFlowKnob
    InitFlowKnob --> UseFlowKnob

    DefineClientKnob --> InitClientKnob
    InitClientKnob --> UseClientKnob

    DefineServerKnob --> InitServerKnob
    InitServerKnob --> UseServerKnob
```

Sources: [flow/Knobs.cpp:49-50](), [fdbclient/ClientKnobs.cpp:39-40](), [fdbserver/core/ServerKnobs.cpp:29-30](), [flow/include/flow/Knobs.h:98-96](), [fdbclient/include/fdbclient/Knobs.h:29-29](), [fdbserver/core/include/fdbserver/core/Knobs.h:34-34](), [flow/Trace.cpp:78-78](), [fdbserver/KeyValueStoreRocksDB.actor.cpp](), [fdbserver/Ratekeeper.actor.cpp:507-524]()

## Knob Definition and Initialization

Knobs are defined as class members in header files and initialized with default values in corresponding CPP files using a special `INIT_KNOB` macro that handles different scenarios. The `INIT_KNOB` macro is defined in [flow/include/flow/Knobs.h:35]().

```cpp
// Example initialization in FlowKnobs.cpp
#define init(knob, value) INIT_KNOB(knob, value)
// clang-format off
void FlowKnobs::initialize(Randomize randomize, IsSimulated isSimulated) {
	init( AUTOMATIC_TRACE_DUMP,                                  1 );
	init( PREVENT_FAST_SPIN_DELAY,                             .01 );
	init( HOSTNAME_RESOLVE_INIT_INTERVAL,                      .05 );
	init( ENABLE_COORDINATOR_DNS_CACHE,                      false ); if( randomize && buggify() ) ENABLE_COORDINATOR_DNS_CACHE = true;
}
```
[flow/Knobs.cpp:46-57]()

The `Knobs` base class provides `initKnob` overloads for different data types (`double`, `int64_t`, `int`, `std::string`, `bool`) to register the knob with its name and a pointer to its value. This allows for generic access and modification of knobs at runtime. [flow/include/flow/Knobs.h:52-56]()

The initialization process supports several features:

1.  **Default Values**: Each knob has a reasonable default value for typical workloads.
2.  **Simulation vs. Production**: Some knobs have different defaults in simulation environments. For example, `CONNECTION_MONITOR_LOOP_TIME` is `0.75` in simulation and `1.0` in production. [flow/Knobs.cpp:109]()
3.  **Randomization for Testing**: The `buggify()` system can randomize values for testing:

    ```cpp
    // Example of a knob with BUGGIFY randomization
    init( ENABLE_COORDINATOR_DNS_CACHE,                      false ); if( randomize && buggify() ) ENABLE_COORDINATOR_DNS_CACHE = true;
    ```
    [flow/Knobs.cpp:56]()
4.  **Derived Values**: Some knobs are calculated based on other knobs. For example, `MAX_VERSIONS_IN_FLIGHT` is `100 * VERSIONS_PER_SECOND`. [fdbserver/core/ServerKnobs.cpp:155]()
5.  **Environment-specific Values**: Different values for different deployment environments.

Sources: [flow/Knobs.cpp:46-57](), [fdbclient/ClientKnobs.cpp:140-143](), [fdbserver/core/ServerKnobs.cpp:145-148](), [flow/include/flow/Knobs.h:35](), [flow/include/flow/Knobs.h:52-56]()

## Key Knob Categories with Examples

### Flow Knobs

Flow knobs are fundamental to the Flow framework and affect all processes.

| Knob Name | Description | Default Value |
|---|---|---|
| `AUTOMATIC_TRACE_DUMP` | Whether to automatically dump trace events. | `1` |
| `PREVENT_FAST_SPIN_DELAY` | Minimum delay to prevent fast spinning in loops. | `0.01` |
| `ENABLE_COORDINATOR_DNS_CACHE` | Enables DNS caching for coordinators. | `false` (can be `true` in `buggify()`) |
| `CONNECTION_MONITOR_TIMEOUT` | Timeout for connection monitoring. | `1.50` (sim), `2.0` (prod) |
| `MAX_RECONNECTION_TIME` | Maximum time to wait before retrying a connection. | `0.5` |
| `WRITE_TRACING_ENABLED` | Enables writing trace events to disk. | `true` (can be `false` in `buggify()`) |
| `TRACING_SAMPLE_RATE` | Fraction of distributed traces to sample. | `0.0` (can be `0.01` in `buggify()`) |

Sources: [flow/Knobs.cpp:50-134](), [flow/include/flow/Knobs.h:100-209]()

### Version Management Knobs

Version management knobs control how database versions are managed:

| Knob Name | Description | Default Value |
|---|---|---|
| `VERSIONS_PER_SECOND` | How quickly versions advance. | `1e6` |
| `MAX_READ_TRANSACTION_LIFE_VERSIONS` | Maximum versions a read transaction can span. | `5 * VERSIONS_PER_SECOND` |
| `MAX_WRITE_TRANSACTION_LIFE_VERSIONS` | Maximum versions a write transaction can span. | `5 * VERSIONS_PER_SECOND` |
| `MAX_VERSIONS_IN_FLIGHT` | Maximum versions in flight. | `100 * VERSIONS_PER_SECOND` |

Sources: [fdbserver/core/ServerKnobs.cpp:150-155](), [fdbserver/core/include/fdbserver/core/Knobs.h:39-56]()

### Transaction Log Knobs

Transaction log (TLog) knobs control the behavior of transaction logs:

| Knob Name | Description | Default Value |
|---|---|---|
| `TLOG_TIMEOUT` | TLog OR commit proxy failure - master's reaction time. | `0.4` seconds |
| `DESIRED_TOTAL_BYTES` | Target size for TLog queues. | `150000` bytes |
| `TLOG_SPILL_REFERENCE_MAX_PEEK_MEMORY_BYTES` | Memory limit for TLog spilling. | `2GB` |
| `DISK_QUEUE_FILE_EXTENSION_BYTES` | How many bytes the disk queue should grow by. | `100MB` |

Sources: [fdbserver/core/ServerKnobs.cpp:167-230](), [fdbserver/core/include/fdbserver/core/Knobs.h:65-134]()

### RocksDB Storage Engine Knobs

RocksDB knobs configure the RocksDB storage engine:

| Knob Name | Description | Default Value |
|---|---|---|
| `ROCKSDB_MEMTABLE_BYTES` | Size of RocksDB memtable. | `64MB` |
| `ROCKSDB_WRITE_BUFFER_SIZE` | Size of write buffer. | `64MB` |
| `ROCKSDB_MAX_WRITE_BUFFER_NUMBER` | Maximum number of write buffers. | `4` |
| `ROCKSDB_BLOCK_CACHE_SIZE` | Size of block cache. | `256MB` |

The RocksDB knobs are particularly numerous, with over 100 parameters that can be adjusted for fine-tuning performance.

Sources: [fdbserver/core/ServerKnobs.cpp:290-390](), [fdbserver/core/include/fdbserver/core/Knobs.h:200-220]()

### Data Distribution Knobs

Data distribution knobs control how data is sharded and distributed:

| Knob Name | Description | Default Value |
|---|---|---|
| `DD_MOVE_KEYS_PARALLELISM` | Parallel key ranges that can be moved. | `15` |
| `SHARD_BYTES_RATIO` | Ratio for determining shard size. | `4` |
| `MIN_SHARD_BYTES` | Minimum shard size. | `10,000,000` bytes (10MB) |
| `MAX_SHARD_BYTES` | Maximum shard size. | `500,000,000` bytes (500MB) |
| `DD_CHECK_INVALID_LOCALITY_DELAY` | Delay to check and remove invalid locality addresses. | `10.0` |

Sources: [fdbserver/core/ServerKnobs.cpp:232-288](), [fdbserver/core/include/fdbserver/core/Knobs.h:136-152](), [fdbserver/datadistributor/DDTeamCollection.actor.cpp:103-103]()

### Ratekeeper Knobs

Ratekeeper knobs control throttling and rate limiting:

| Knob Name | Description | Default Value |
|---|---|---|
| `TARGET_BYTES_PER_STORAGE_SERVER` | Target queue size for storage servers. | `1,000,000,000` bytes |
| `SPRING_BYTES_STORAGE_SERVER` | Spring constant for storage server throttling. | `100,000,000` bytes |
| `TARGET_BYTES_PER_TLOG` | Target queue size for transaction logs. | `1,000,000,000` bytes |
| `SPRING_BYTES_TLOG` | Spring constant for TLog throttling. | `100,000,000` bytes |
| `BW_THROTTLING_ENABLED` | Enable blob worker throttling. | `false` |
| `HOT_SHARD_THROTTLING_ENABLED` | Enable hot shard throttling. | `false` |

Sources: [fdbserver/core/ServerKnobs.cpp:400-420](), [fdbserver/core/include/fdbserver/core/Knobs.h:222-230]()

### Blob Storage Knobs

Blob storage knobs control the blob storage subsystem:

| Knob Name | Description | Default Value |
|---|---|---|
| `BW_THROTTLING_ENABLED` | Enable blob worker throttling. | `false` |
| `TARGET_BW_LAG` | Target lag for blob workers. | `5.0` seconds |
| `BW_LAG_DECREASE_AMOUNT` | Rate decrease factor when lag exceeds target. | `0.9` |
| `BW_LAG_INCREASE_AMOUNT` | Rate increase factor when lag is below target. | `1.1` |
| `BW_MAX_BLOCKED_INTERVAL` | Maximum time to consider blob manager blocked. | `1.0` seconds |

Sources: [fdbserver/core/ServerKnobs.cpp:422-426](), [fdbserver/core/include/fdbserver/core/Knobs.h:240-244]()

## Knob Usage in System Components

Let's look at how different components use knobs in practice:

### Trace System

The Trace system uses `FlowKnobs` to configure tracing behavior.

```cpp
// Example from flow/Trace.cpp
// MAX_TRACE_SUPPRESSIONS is a FlowKnob
if (suppressionMap.size() >= FLOW_KNOBS->MAX_TRACE_SUPPRESSIONS) {
    TraceEvent(SevWarnAlways, "ClearingTraceSuppressionMap").writeEvent();
    suppressionMap.clear();
}
```
[flow/Trace.cpp:78-82]()

Sources: [flow/Trace.cpp:78-82]()

### Ratekeeper Component

The Ratekeeper uses `ServerKnobs` to determine throttling parameters for different server types:

```cpp
// Example from fdbserver/core/ServerKnobs.cpp
// These values are then used in Ratekeeper.actor.cpp
init( TARGET_BYTES_PER_STORAGE_SERVER,             1e9 );
init( SPRING_BYTES_STORAGE_SERVER,                 1e8 );
init( STORAGE_HARD_LIMIT_BYTES,                    1.1e9 );
```
[fdbserver/core/ServerKnobs.cpp:400-402]()

```cpp
// Example from Ratekeeper.actor.cpp
TraceEvent("RkStorageServerQueueSizeParameters")
    .detail("Target", SERVER_KNOBS->TARGET_BYTES_PER_STORAGE_SERVER)
    .detail("Spring", SERVER_KNOBS->SPRING_BYTES_STORAGE_SERVER)
    .detail("EBrake", SERVER_KNOBS->STORAGE_HARD_LIMIT_BYTES)
    .detail("Rate", (SERVER_KNOBS->TARGET_BYTES_PER_STORAGE_SERVER - 
                    SERVER_KNOBS->SPRING_BYTES_STORAGE_SERVER) / 
                    ((SERVER_KNOBS->MAX_READ_TRANSACTION_LIFE_VERSIONS / SERVER_KNOBS->VERSIONS_PER_SECOND) + 2.0));
```
[fdbserver/core/ServerKnobs.cpp:400-402]()

Sources: [fdbserver/core/ServerKnobs.cpp:400-402]()

### RocksDB Storage Engine

The RocksDB storage engine configuration is heavily driven by knobs:

```cpp
// Example from KeyValueStoreRocksDB.actor.cpp
rocksdb::ColumnFamilyOptions options;
options.level_compaction_dynamic_level_bytes = SERVER_KNOBS->ROCKSDB_LEVEL_COMPACTION_DYNAMIC_LEVEL_BYTES;
options.OptimizeLevelStyleCompaction(SERVER_KNOBS->ROCKSDB_MEMTABLE_BYTES);
options.write_buffer_size = SERVER_KNOBS->ROCKSDB_WRITE_BUFFER_SIZE;
options.max_write_buffer_number = SERVER_KNOBS->ROCKSDB_MAX_WRITE_BUFFER_NUMBER;
```
[fdbserver/KeyValueStoreRocksDB.actor.cpp]()

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp]()

### Data Distribution Relocation Queue

The Data Distribution Relocation Queue uses `ServerKnobs` to determine various parameters for data movement.

```cpp
// Example from fdbserver/datadistributor/DDRelocationQueue.actor.cpp
// isValleyFillerPriority uses SERVER_KNOBS->PRIORITY_REBALANCE_UNDERUTILIZED_TEAM
inline bool isValleyFillerPriority(int priority) {
	return priority == SERVER_KNOBS->PRIORITY_REBALANCE_UNDERUTILIZED_TEAM ||
	       priority == SERVER_KNOBS->PRIORITY_REBALANCE_READ_UNDERUTIL_TEAM;
}
```
[fdbserver/datadistributor/DDRelocationQueue.actor.cpp:68-71]()

Sources: [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:68-71]()

## Simulation and Testing

The knobs system has special support for testing and simulation:

### Randomization with `buggify()`

In test environments, `buggify()` can randomly alter knob values to test edge cases and unusual configurations:

```cpp
init( ENABLE_COORDINATOR_DNS_CACHE,                      false ); if( randomize && buggify() ) ENABLE_COORDINATOR_DNS_CACHE = true;
```
[flow/Knobs.cpp:56]()

Sources: [flow/Knobs.cpp:56]()

### Different Values for Simulation

Some knobs have different values in simulation to speed up tests or adapt to the simulation environment:

```cpp
init( CONNECTION_MONITOR_LOOP_TIME,   isSimulated ? 0.75 : 1.0 ); if( randomize && buggify() ) CONNECTION_MONITOR_LOOP_TIME = 6.0;
```
[flow/Knobs.cpp:109]()

```mermaid
flowchart LR
    subgraph "Knob Initialization"
        Define["Define knob"]
        CheckSim["Check if isSimulated"]
        SetSimValue["Set simulation value"]
        SetProdValue["Set production value"]
        BuggifyCheck["Check if randomize && buggify() enabled"]
        RandomizeValue["Randomize value"]
    end
    
    Define --> CheckSim
    CheckSim -->|"isSimulated is true"| SetSimValue
    CheckSim -->|"isSimulated is false"| SetProdValue
    SetSimValue --> BuggifyCheck
    SetProdValue --> BuggifyCheck
    BuggifyCheck -->|"randomize && buggify() is true"| RandomizeValue
    BuggifyCheck -->|"randomize && buggify() is false"| UseValue["Use value"]
```

Sources: [flow/Knobs.cpp:109]()

### Simulation-Specific Behavior

In simulation environments, some components have special behavior controlled by knobs:

```cpp
// Example from fdbserver/core/ServerKnobs.cpp
init( MAX_READ_TRANSACTION_LIFE_VERSIONS,      5 * VERSIONS_PER_SECOND ); if (isSimulated) MAX_READ_TRANSACTION_LIFE_VERSIONS = getSimulatedTxnTimeoutSeconds() * VERSIONS_PER_SECOND;
```
[fdbserver/core/ServerKnobs.cpp:151]()

Sources: [fdbserver/core/ServerKnobs.cpp:151]()

## Modifying Knobs

Knobs can be modified through several mechanisms:

1.  **Configuration Files**: Set values at startup through configuration.
2.  **Command Line Arguments**: Pass values as command-line arguments.
3.  **Runtime Updates**: Some knobs can be modified at runtime through the FDB CLI. The `setClientKnob` and `setServerKnob` functions handle these updates. [fdbclient/ClientKnobs.cpp:103-110](), [fdbserver/core/ServerKnobs.cpp:103-110]()
4.  **Environment Variables**: Some knobs can be set through environment variables.

```mermaid
flowchart TD
    subgraph "Knob Configuration Methods"
        ConfigFile["Configuration Files"]
        CmdLine["Command Line Arguments"]
        Runtime["Runtime Updates via CLI (setClientKnob, setServerKnob)"]
        EnvVars["Environment Variables"]
    end
    
    ConfigFile --> KnobSystem["Knobs System"]
    CmdLine --> KnobSystem
    Runtime --> KnobSystem
    EnvVars --> KnobSystem
    
    KnobSystem --> FlowComponents["Flow Components"]
    KnobSystem --> ServerComponents["Server Components"]
    KnobSystem --> ClientComponents["Client Components"]
```

The `tryParseKnobValueImpl` function in both client and server contexts attempts to parse a knob value from a string, checking `FlowKnobs`, `ClientKnobs`, and `ServerKnobs` in order. [fdbclient/ClientKnobs.cpp:56-68](), [fdbserver/core/ServerKnobs.cpp:52-66]()

Sources: [fdbclient/ClientKnobs.cpp:56-68](), [fdbclient/ClientKnobs.cpp:103-110](), [fdbserver/core/ServerKnobs.cpp:52-66](), [fdbserver/core/ServerKnobs.cpp:103-110]()

## Best Practices for Tuning Knobs

When working with knobs, consider these best practices:

1.  **Understand the Default Values**: Most knobs have reasonable defaults for typical workloads.
2.  **Targeted Changes**: Modify only knobs relevant to your specific performance issue.
3.  **Test Changes**: Always test knob changes in a test environment first.
4.  **Incremental Changes**: Make small, incremental changes and observe the effects.
5.  **Document Changes**: Keep records of which knobs you've changed and why.
6.  **Monitor After Changes**: Watch system behavior after applying knob changes.
7.  **Consider Dependencies**: Be aware that some knobs have dependencies on other knobs.
8.  **Understand Trade-offs**: Most knob changes involve trade-offs between different aspects of performance.

```mermaid
flowchart LR
    Identify["Identify Performance Issue"]
    Research["Research Relevant Knobs"]
    Test["Test in Non-Production"]
    Apply["Apply to Production"]
    Monitor["Monitor Effects"]
    
    Identify --> Research
    Research --> Test
    Test --> Apply
    Apply --> Monitor
    Monitor -->|Adjust if needed| Research
```

Sources: [fdbserver/core/ServerKnobs.cpp]() (general context for knob usage)

## Performance Impact of Knobs

Adjusting knobs can significantly impact performance metrics like:

-   Transaction throughput
-   Read and write latency
-   Storage consumption
-   Memory usage
-   Network bandwidth utilization
-   System stability and resilience

For example, adjusting RocksDB knobs can dramatically change both throughput and latency for heavy write workloads, while Ratekeeper knobs directly affect the system's ability to handle load spikes.

```mermaid
flowchart TD
    subgraph "Performance Dimensions"
        Throughput["Transaction Throughput"]
        Latency["Read/Write Latency"]
        Storage["Storage Consumption"]
        Memory["Memory Usage"]
        Network["Network Bandwidth"]
        Stability["System Stability"]
    end
    
    subgraph "Key Knob Categories"
        Flow["Flow Knobs"]
        Client["Client Knobs"]
        RocksDB["RocksDB Knobs"]
        Ratekeeper["Ratekeeper Knobs"]
        TLog["TLog Knobs"]
        DD["Data Distribution Knobs"]
        Version["Version Management Knobs"]
    end
    
    Flow --> Latency
    Flow --> Network
    Flow --> Memory
    Flow --> Stability

    Client --> Throughput
    Client --> Latency
    Client --> Stability

    RocksDB --> Throughput
    RocksDB --> Latency
    RocksDB --> Storage
    RocksDB --> Memory
    
    Ratekeeper --> Throughput
    Ratekeeper --> Stability
    
    TLog --> Throughput
    TLog --> Latency
    TLog --> Storage
    
    DD --> Storage
    DD --> Network
    DD --> Stability
    
    Version --> Latency
    Version --> Memory
```

Sources: [flow/Knobs.cpp](), [fdbclient/ClientKnobs.cpp](), [fdbserver/core/ServerKnobs.cpp]() (general context for knob impact)

## Specialized Knob Categories

### Physical Shard Movement Knobs

A specific example of how knobs enable advanced functionality is physical shard movement:

```cpp
init( ENABLE_DD_PHYSICAL_SHARD, false ); // EXPERIMENTAL
init( DD_PHYSICAL_SHARD_MOVE_PROBABILITY, 0.0 );
init( MAX_PHYSICAL_SHARD_BYTES, 10000000 ); // 10 MB
```
[fdbserver/core/ServerKnobs.cpp:279-281]()

These knobs control whether physical shard movement is enabled, the probability of choosing physical vs logical data movement, and the maximum size of physical shards.

Sources: [fdbserver/core/ServerKnobs.cpp:279-281]()

### Blob Storage Throttling Knobs

Blob storage throttling is controlled by a set of specialized knobs:

```cpp
init( BW_THROTTLING_ENABLED, false );
init( TARGET_BW_LAG, 5.0 );
init( BW_LAG_DECREASE_AMOUNT, 0.9 );
init( BW_LAG_INCREASE_AMOUNT, 1.1 );
init( BW_MAX_BLOCKED_INTERVAL, 1.0 );
```
[fdbserver/core/ServerKnobs.cpp:422-426]()

These knobs control whether blob worker throttling is enabled, the target lag for blob workers, and how aggressively to adjust rates based on observed lag.

Sources: [fdbserver/core/ServerKnobs.cpp:422-426]()

### Hot Shard Throttling Knobs

Hot shard throttling is another specialized feature controlled by knobs:

```cpp
init( HOT_SHARD_THROTTLING_ENABLED, false );
init( HOT_SHARD_MONITOR_FREQUENCY, 5.0 );
init( HOT_SHARD_THROTTLING_EXPIRE_AFTER, 60.0 );
```
[fdbserver/core/ServerKnobs.cpp:428-430]()

These knobs control whether hot shard throttling is enabled, how frequently to monitor for hot shards, and how long throttling should be applied.

Sources: [fdbserver/core/ServerKnobs.cpp:428-430]()

## Common Knobs for Tuning

Some commonly tuned knobs include:

| Knob Name | Purpose | Default | Impact of Increasing |
|---|---|---|---|
| `TARGET_BYTES_PER_STORAGE_SERVER` | Storage server target size | `1e9` | Larger shards, fewer storage servers needed |
| `ROCKSDB_MEMTABLE_BYTES` | RocksDB memory table size | `64MB` | Higher write throughput, more memory usage |
| `MAX_READ_TRANSACTION_LIFE_VERSIONS` | Read TX version window | `5 * VERSIONS_PER_SECOND` | Longer read transactions, more MVCC overhead |
| `DD_MOVE_KEYS_PARALLELISM` | Parallel key range moves | `15` | Faster rebalancing, higher system load |
| `STORAGE_METRICS_POLLING_DELAY` | Metrics update frequency | `2.0` seconds | More current metrics, higher overhead |
| `TARGET_BYTES_PER_TLOG` | TLog target queue size | `1e9` | Higher throughput, more memory usage |
| `SPRING_BYTES_STORAGE_SERVER` | Throttling spring constant | `1e8` | Less aggressive throttling |
| `BW_THROTTLING_ENABLED` | Enable blob worker throttling | `false` | Enables blob throttling when true |
| `HOT_SHARD_THROTTLING_ENABLED` | Enable hot shard throttling | `false` | Enables hot shard throttling when true |

Sources: [fdbserver/core/ServerKnobs.cpp:400-430]()

## Conclusion

The Knobs System provides FoundationDB with extensive configurability to adapt to different workloads, hardware configurations, and operational needs. While most knobs have reasonable defaults that work well for typical deployments, the ability to fine-tune these parameters allows for optimization in specific scenarios and workloads.

When modifying knobs, remember to follow best practices: make targeted changes, test thoroughly in non-production environments, document your changes, and monitor system behavior after making adjustments.

---

# Page: Performance Tuning

# Performance Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bindings/c/test/fdb_api.hpp](bindings/c/test/fdb_api.hpp)
- [bindings/c/test/mako/async.cpp](bindings/c/test/mako/async.cpp)
- [bindings/c/test/mako/async.hpp](bindings/c/test/mako/async.hpp)
- [bindings/c/test/mako/future.hpp](bindings/c/test/mako/future.hpp)
- [bindings/c/test/mako/logger.hpp](bindings/c/test/mako/logger.hpp)
- [bindings/c/test/mako/mako.cpp](bindings/c/test/mako/mako.cpp)
- [bindings/c/test/mako/mako.hpp](bindings/c/test/mako/mako.hpp)
- [bindings/c/test/mako/mako.rst](bindings/c/test/mako/mako.rst)
- [bindings/c/test/mako/operations.cpp](bindings/c/test/mako/operations.cpp)
- [bindings/c/test/mako/operations.hpp](bindings/c/test/mako/operations.hpp)
- [bindings/c/test/mako/process.hpp](bindings/c/test/mako/process.hpp)
- [bindings/c/test/mako/shm.hpp](bindings/c/test/mako/shm.hpp)
- [bindings/c/test/mako/stats.hpp](bindings/c/test/mako/stats.hpp)
- [bindings/c/test/mako/time.hpp](bindings/c/test/mako/time.hpp)
- [bindings/c/test/mako/utils.cpp](bindings/c/test/mako/utils.cpp)
- [bindings/c/test/mako/utils.hpp](bindings/c/test/mako/utils.hpp)
- [fdbclient/StorageServerInterface.cpp](fdbclient/StorageServerInterface.cpp)
- [fdbrpc/LoadBalance.actor.cpp](fdbrpc/LoadBalance.actor.cpp)
- [fdbrpc/include/fdbrpc/DDSketch.h](fdbrpc/include/fdbrpc/DDSketch.h)
- [fdbrpc/include/fdbrpc/LoadBalance.actor.h](fdbrpc/include/fdbrpc/LoadBalance.actor.h)
- [fdbrpc/include/fdbrpc/Stats.h](fdbrpc/include/fdbrpc/Stats.h)
- [fdbrpc/include/fdbrpc/TSSComparison.h](fdbrpc/include/fdbrpc/TSSComparison.h)
- [flow/Histogram.cpp](flow/Histogram.cpp)
- [flow/TDMetric.cpp](flow/TDMetric.cpp)
- [flow/include/flow/OTELMetrics.h](flow/include/flow/OTELMetrics.h)

</details>



This document provides guidance on tuning FoundationDB for optimal performance across different workloads and deployment environments. It covers key configuration parameters (knobs), monitoring strategies, and best practices for optimizing both read and write performance in FoundationDB clusters.

For information about platform-specific configuration, see [Platform-specific Configuration](#7.3). For details about the configuration system itself, see [Knobs System](#7.1).

## Overview of Performance Tuning

FoundationDB's performance can be tuned through a comprehensive set of knobs that control various aspects of the system's behavior. These knobs are defined in the server and client configuration, with the most performance-critical settings defined in the `ServerKnobs` and `ClientKnobs` systems.

Performance tuning in FoundationDB typically involves:

1. Monitoring current performance metrics
2. Identifying bottlenecks
3. Adjusting relevant configuration settings
4. Validating the impact of changes
5. Iterating as necessary

This document focuses on key areas that have the most significant impact on overall system performance.

Sources: [fdbclient/ClientKnobs.cpp:30-368](). [fdbclient/include/fdbclient/ClientKnobs.h:32-372]().

## Storage Engine Configuration

### RocksDB Configuration

FoundationDB uses RocksDB as its storage engine by default. The RocksDB configuration has a significant impact on both read and write performance.

Key RocksDB-related knobs include:

| Knob | Default | Description |
|------|---------|-------------|
| `ROCKSDB_WRITE_BUFFER_SIZE` | Varies | Size of the memtable in bytes; larger values improve write performance but use more memory |
| `ROCKSDB_BLOCK_CACHE_SIZE` | Varies | Size of the block cache; impacts read performance for recently accessed data |
| `ROCKSDB_BACKGROUND_PARALLELISM` | Varies | Number of background threads for compaction and flushing |
| `ROCKSDB_PREFIX_LEN` | 0 | When set, enables prefix bloom filters for faster range queries |
| `ROCKSDB_MEMTABLE_BYTES` | Varies | Total memory used by memtables before flushing |
| `ROCKSDB_READ_VALUE_TIMEOUT` | Varies | Maximum time allowed for read operations |
| `ROCKSDB_WRITE_RATE_LIMITER_BYTES_PER_SEC` | 0 | If non-zero, limits RocksDB write bandwidth |

When using ShardedRocksDB (enabled with `ENABLE_SHARDED_ROCKSDB`), each physical shard gets its own RocksDB instance, which can improve isolation and reduce compaction interference.

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp:150-270](). [fdbserver/KeyValueStoreShardedRocksDB.actor.cpp:150-200]().

### Diagram: RocksDB Architecture in FoundationDB

```mermaid
flowchart TD
    classDef default stroke:#000,fill:#fff,stroke-width:1px
    
    SS["Storage Server"] --> KVS["Key Value Store"]
    KVS --> RDB["RocksDB"] 
    KVS --> VBT["Versioned BTree"]
    
    RDB --> SRK["Sharded RocksDB"] 
    RDB --> SRK_OFF["Single RocksDB"]
    
    SRK --> |"If ENABLE_SHARDED_ROCKSDB=true"| PS["Physical Shards"]
    PS --> PS1["Physical Shard 1\nRocksDB instance"]
    PS --> PS2["Physical Shard 2\nRocksDB instance"]
    PS --> PS3["Physical Shard 3\nRocksDB instance"]
    
    SRK_OFF --> |"Default mode"| SR_OFF["Single RocksDB instance\nfor all data"]
    
    RDB -.-> CACHE["Block Cache\nROCKSDB_BLOCK_CACHE_SIZE"]
    RDB -.-> MEMTBL["Memtables\nROCKSDB_MEMTABLE_BYTES"]
    RDB -.-> CMPCT["Background Compaction\nROCKSDB_BACKGROUND_PARALLELISM"]
    RDB -.-> RL["Rate Limiter\nROCKSDB_WRITE_RATE_LIMITER_BYTES_PER_SEC"]
```

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp:150-270](). [fdbserver/KeyValueStoreShardedRocksDB.actor.cpp:50-150]().

### Optimizing Storage Servers

Storage server performance is critical for overall database performance. Key settings include:

| Knob | Default | Description |
|------|---------|-------------|
| `TARGET_BYTES_PER_STORAGE_SERVER` | Varies | Target data amount per storage server |
| `SPRING_BYTES_STORAGE_SERVER` | Varies | Controls aggressiveness of load balancing |
| `MAX_READ_TRANSACTION_LIFE_VERSIONS` | 5M | Maximum version span for read transactions |
| `MAX_WRITE_TRANSACTION_LIFE_VERSIONS` | 5M | Maximum version span for write transactions |
| `STORAGE_HARD_LIMIT_BYTES` | Varies | Hard limit on storage queue size before throttling writes |
| `STORAGE_DURABILITY_LAG_HARD_MAX` | Varies | Maximum allowed durability lag before throttling |

Sources: [fdbserver/Ratekeeper.actor.cpp:500-524](). [fdbclient/ServerKnobs.cpp:217-265]().

## Memory Management

Proper memory management is crucial for stable performance in FoundationDB. Key memory-related settings include:

| Knob | Default | Description |
|------|---------|-------------|
| `MAX_MEMORY` | System-dependent | Maximum memory to be used by the database process |
| `ROCKSDB_MEMTABLE_BYTES` | Varies | Size of RocksDB memtables |
| `ROCKSDB_BLOCK_CACHE_SIZE` | Varies | Size of RocksDB block cache |
| `MAX_CACHE_VERSIONS` | 10M | Maximum number of versions to be maintained in memory |
| `TLOG_SPILL_REFERENCE_MAX_PEEK_MEMORY_BYTES` | 2GB | Memory threshold for transaction log peek operations |

Memory usage should be monitored closely, especially for:
- RocksDB memtables and block cache
- Storage server versioned data
- Transaction logs

Sources: [fdbclient/ServerKnobs.cpp:80-100](). [fdbserver/KeyValueStoreRocksDB.actor.cpp:246-252]().

## Transaction Processing and Throughput

### Ratekeeper and Throttling

The Ratekeeper monitors system health and throttles clients when necessary to prevent system overload. Understanding how Ratekeeper works is key to maintaining consistent performance.

```mermaid
flowchart TD
    classDef default stroke:#000,fill:#fff,stroke-width:1px
    
    RL["Ratekeeper"] --> SSM["Storage Server Monitoring"]
    RL --> TLM["Transaction Log Monitoring"]
    RL --> BLM["Blob Worker Monitoring"]
    RL --> HSM["Hot Shard Monitoring"]
    RL --> TTM["Tag Throttler"]
    
    SSM --> SSQ["Storage Queue Size"]
    SSM --> SSB["Storage Bandwidth"]
    SSM --> SSMVCC["Storage MVCC Memory"]
    SSM --> SSBL["Storage Behind"]
    SSM --> SSFS["Storage Free Space"]
    SSM --> SSDL["Storage Durability Lag"]
    
    TLM --> TLQ["TLog Queue Size"]
    TLM --> TLMVCC["TLog MVCC Memory"]
    TLM --> TLFS["TLog Free Space"]
    
    BLM --> BLLAG["Blob Worker Lag"]
    BLM --> BLMISS["Missing Blob Workers"]
    
    HSM --> HSI["Hot Shard Identification"]
    HSM --> HST["Hot Shard Throttling"]
    
    TTM --> TTI["Tag Identification"]
    TTM --> TTL["Tag Throttling Limits"]
    
    RL --> TL["Throttle Limits"]
    TL --> CP["Commit Proxies"]
    TL --> GRV["GRV Proxies"]
    CP --> CLI["Client Transactions"]
```

Sources: [fdbserver/Ratekeeper.actor.cpp:32-67](). [fdbserver/Ratekeeper.actor.cpp:80-209](). [fdbserver/Ratekeeper.actor.cpp:739-766]().

Key throttling-related settings include:

| Knob | Default | Description |
|------|---------|-------------|
| `TARGET_BYTES_PER_STORAGE_SERVER` | Varies | Target queue size for storage servers |
| `SPRING_BYTES_STORAGE_SERVER` | Varies | Threshold before throttling begins |
| `TARGET_BYTES_PER_TLOG` | Varies | Target queue size for transaction logs |
| `SPRING_BYTES_TLOG` | Varies | Threshold before TLog throttling begins |
| `HOT_SHARD_THROTTLING_ENABLED` | false | Whether to throttle hot shards |
| `HOT_SHARD_THROTTLING_EXPIRE_AFTER` | 60s | How long to throttle a hot shard |
| `BW_THROTTLING_ENABLED` | false | Whether to throttle based on blob worker lag |
| `TARGET_DURABILITY_LAG_VERSIONS` | Varies | Target durability lag in versions |
| `TARGET_BW_LAG` | Varies | Target blob worker lag |

Sources: [fdbserver/Ratekeeper.actor.cpp:507-524](). [fdbserver/Ratekeeper.actor.cpp:768-797]().

### Transaction Versioning

Transaction versioning is central to FoundationDB's MVCC mechanism. Tuning version-related settings affects both transaction throughput and conflict rates.

| Knob | Default | Description |
|------|---------|-------------|
| `VERSIONS_PER_SECOND` | 1M | Target rate of version allocation |
| `MAX_VERSIONS_IN_FLIGHT` | 100M | Maximum versions in flight before throttling |
| `MAX_READ_TRANSACTION_LIFE_VERSIONS` | 5M | Maximum life of read transactions in versions |
| `MAX_WRITE_TRANSACTION_LIFE_VERSIONS` | 5M | Maximum life of write transactions in versions |
| `MAX_COMMIT_BATCH_INTERVAL` | 2s | Maximum interval between version batches |
| `CORE_VERSIONSPERSECOND` | 1M | Client-side version of VERSIONS_PER_SECOND |

Tuning these values affects:
- Transaction conflict rates (lower `MAX_READ_TRANSACTION_LIFE_VERSIONS` reduces conflicts)
- Throughput (higher `VERSIONS_PER_SECOND` allows more transactions)
- Recovery time (lower `MAX_VERSIONS_IN_FLIGHT` can speed up recovery)

Sources: [fdbclient/ClientKnobs.cpp:127-137](). [fdbserver/Ratekeeper.actor.cpp:513-524]().

## Data Distribution Tuning

FoundationDB distributes data across storage servers using a sophisticated sharding mechanism. Properly tuning this system is essential for balanced performance.

### Shard Management

Shard management parameters control when and how data is split and moved between storage servers:

| Knob | Default | Description |
|------|---------|-------------|
| `MIN_SHARD_BYTES` | 10MB | Minimum shard size before merging |
| `MAX_SHARD_BYTES` | 500MB | Maximum shard size before splitting |
| `SHARD_BYTES_RATIO` | 4 | Controls balance between read and write optimization |
| `SHARD_MAX_BYTES_PER_KSEC` | 1GB/s | Bandwidth threshold for split |
| `SHARD_MIN_BYTES_PER_KSEC` | 100MB/s | Bandwidth threshold for merge |
| `SHARD_MAX_READ_OPS_PER_KSEC` | 45K/s | Read ops threshold for considering a shard hot |
| `ENABLE_DD_PHYSICAL_SHARD` | false | Enable physical shards for improved performance isolation |
| `MAX_PHYSICAL_SHARD_BYTES` | 10MB | Maximum size of a physical shard |

Fine-tuning these values can significantly impact performance for different workloads:
- Write-heavy workloads may benefit from larger shards (higher `MAX_SHARD_BYTES`)
- Read-heavy workloads often perform better with smaller shards (lower `MIN_SHARD_BYTES`)
- Point read performance benefits from `ENABLE_DD_PHYSICAL_SHARD` in conjunction with `ENABLE_SHARDED_ROCKSDB`

Sources: [fdbclient/ServerKnobs.cpp:215-280](). [fdbserver/KeyValueStoreShardedRocksDB.actor.cpp:1-100]().

### Data Movement

Data movement parameters control how aggressively data is redistributed across the cluster:

| Knob | Default | Description |
|------|---------|-------------|
| `RELOCATION_PARALLELISM_PER_SOURCE_SERVER` | 2 | How many shards can be moved from a server in parallel |
| `RELOCATION_PARALLELISM_PER_DEST_SERVER` | 10 | How many shards can be moved to a server in parallel |
| `DD_MOVE_KEYS_PARALLELISM` | 15 | Overall parallelism of data movement operations |
| `DD_MERGE_LIMIT` | 2000 | Maximum number of key ranges that can be merged at once |
| `PERPETUAL_WIGGLE_DELAY` | 60s | Delay between storage server wiggles |
| `PERPETUAL_WIGGLE_MIN_BYTES_BALANCE_RATIO` | 0.85 | Minimum byte balance ratio before more wiggling |

Proper tuning of these parameters is important for:
- Cluster rebalancing performance
- Handling server additions and removals
- Recovery from failures

Sources: [fdbclient/ServerKnobs.cpp:132-148](). [fdbclient/ServerKnobs.cpp:290-305]().

### Diagram: Data Distribution Components and Flow

```mermaid
flowchart TD
    classDef default stroke:#000,fill:#fff,stroke-width:1px
    
    DD["Data Distributor"] --> TC["Team Collection"]
    DD --> SR["Shard Tracker"]
    DD --> MW["Move Keys"]
    DD --> RB["Rebalancer"]
    DD --> TR["Team Remover"]
    
    SR --> SST["Storage Server Tracker"]
    SR --> MT["Metrics Tracker"]
    
    MT --> MTBW["Bandwidth Metrics"]
    MT --> MTIO["IOPS Metrics"]
    MT --> MTCPU["CPU Metrics"]
    MT --> MTDISK["Disk Usage Metrics"]
    
    MW --> MKL["MoveKeys Lock"]
    MW --> DM["Data Movement"]
    
    RB --> RBD["Disk Balance"]
    RB --> RBC["CPU Balance"]
    RB --> RBR["Read Balance"]
    
    TC --> TCB["Build Teams"]
    TC --> TCT["Track Teams"]
    TCB --> STO["Storage Server Origins"]
    TCB --> PO["Process Origins"]
    TCB --> ZO["Zone Origins"]
    
    DM --> |"Split/Merge Decisions"| SD["Shard Decisions"]
    SD --> |"When too large\nSHARD_MAX_BYTES_PER_KSEC"| SS["Split Shard"]
    SD --> |"When too small\nSHARD_MIN_BYTES_PER_KSEC"| SM["Merge Shards"]
    SD --> |"When hot\nSHARD_MAX_READ_OPS_PER_KSEC"| SH["Hot Shard Split"]
```

Sources: [fdbclient/ServerKnobs.cpp:155-176](). [fdbclient/ServerKnobs.cpp:215-280]().

## Write Performance Optimization

Write performance in FoundationDB is influenced by several components:

### Transaction Logs (TLogs)

TLogs are a critical component for write performance. Key tuning parameters include:

| Knob | Default | Description |
|------|---------|-------------|
| `TLOG_SPILL_THRESHOLD` | Varies | Controls when TLogs spill mutations to storage |
| `TLOG_HARD_LIMIT_BYTES` | Varies | Hard limit on TLog queue size |
| `DESIRED_TOTAL_BYTES` | 150K | Target number of bytes to push to storage servers |
| `UPDATE_STORAGE_BYTE_LIMIT` | 1MB | Maximum amount of data to send to the storage server in a single update |
| `TLOG_PEEK_DELAY` | 0.0005s | Delay between peek requests to TLogs |

Sources: [fdbclient/ServerKnobs.cpp:55-122](). [fdbserver/Ratekeeper.actor.cpp:507-514]().

### Commit Path Optimization

The commit path involves several stages, each of which can be tuned:

| Knob | Default | Description |
|------|---------|-------------|
| `MAX_COMMIT_BATCH_INTERVAL` | 2s | Maximum time between batches of commits |
| `COMMIT_BATCHING_WINDOW` | 0.5s | Time window for batching commits |
| `LARGE_COMMIT_BATCHES` | false | Whether to allow large batches of commits |
| `SHARD_COMPACT_CLEAR_RANGE` | 50 | Maximum number of clear operations to batch |
| `ROCKSDB_SUGGEST_COMPACT_CLEAR_RANGE` | false | Whether to suggest compaction after clearing a range |

Optimizing write-heavy workloads often involves:
1. Balancing TLog settings to prevent queue buildup
2. Ensuring proper write batching
3. Tuning storage server settings to handle write load

Sources: [fdbclient/ServerKnobs.cpp:40-55](). [fdbserver/KeyValueStoreRocksDB.actor.cpp:477-484]().

## Read Performance Optimization

Read performance is influenced by several factors:

### RocksDB Read Path

RocksDB read performance is affected by:

| Knob | Default | Description |
|------|---------|-------------|
| `ROCKSDB_READ_VALUE_TIMEOUT` | Varies | Maximum time for point reads |
| `ROCKSDB_READ_RANGE_TIMEOUT` | Varies | Maximum time for range reads |
| `ROCKSDB_BLOCK_CACHE_SIZE` | Varies | Size of the block cache for caching data blocks |
| `ROCKSDB_PREFIX_LEN` | 0 | Length of key prefix for bloom filters (if > 0) |
| `ROCKSDB_BLOOM_BITS_PER_KEY` | 10 | Number of bits per key in bloom filters |
| `ROCKSDB_READ_PARALLELISM` | Varies | Number of threads for parallel reads |
| `ROCKSDB_READ_RANGE_REUSE_ITERATORS` | false | Whether to reuse range read iterators |

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp:219-246](). [fdbserver/KeyValueStoreRocksDB.actor.cpp:490-508]().

### Storage Server Read Path

Storage server read performance parameters include:

| Knob | Default | Description |
|------|---------|-------------|
| `FASTRESTORE_SCHED_TARGET_CPU_PERCENT` | 50% | Target CPU utilization for read scheduling |
| `STORAGE_FETCH_KEYS_RATE_LIMIT` | Varies | Maximum rate for fetching keys |
| `ROCKSDB_READ_QUEUE_SOFT_MAX` | Varies | Soft limit on read queue size |
| `ROCKSDB_READ_QUEUE_HARD_MAX` | Varies | Hard limit on read queue size |
| `READ_REBALANCE_CPU_THRESHOLD` | 15% | CPU threshold for read rebalancing |

Optimizing read-heavy workloads often involves:
1. Properly sizing the RocksDB block cache
2. Enabling bloom filters with appropriate prefix length
3. Balancing read threads and queue limits

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp:506-508](). [fdbclient/ServerKnobs.cpp:205-215]().

## Backup and Restore Performance

Backup and restore operations can significantly impact system performance if not properly tuned.

### Backup Performance

Backup performance is affected by:

| Knob | Default | Description |
|------|---------|-------------|
| `BACKUP_AGGREGATE_POLL_RATE` | 2.0 | Rate at which to poll for new data to back up |
| `BACKUP_WRITE_PARALLELISM` | 10 | Number of parallel backup write operations |
| `BACKUP_LOCK_POLLING_DELAY` | 5.0 | Delay between attempts to acquire backup lock |
| `BACKUP_FILE_BLOCK_BYTES` | 10MB | Size of blocks in backup files |

Sources: [fdbserver/RestoreLoader.actor.cpp:95-110]().

### Restore Performance

Restore performance can be tuned using:

| Knob | Default | Description |
|------|---------|-------------|
| `FASTRESTORE_SCHED_TARGET_CPU_PERCENT` | 50% | Target CPU usage during restore |
| `FASTRESTORE_SCHED_MAX_CPU_PERCENT` | 90% | Maximum CPU usage during restore |
| `FASTRESTORE_SCHED_INFLIGHT_LOAD_REQS` | 64 | Maximum in-flight load requests |
| `FASTRESTORE_SCHED_INFLIGHT_SEND_REQS` | 16 | Maximum in-flight send requests |
| `FASTRESTORE_SCHED_LOAD_REQ_BATCHSIZE` | 64 | Batch size for load requests |
| `FASTRESTORE_MEMORY_THRESHOLD_MB_SOFT` | 60000 | Soft memory limit for restore in MB |

Optimizing restore performance often involves balancing resource usage:
1. CPU utilization (FASTRESTORE_SCHED_TARGET_CPU_PERCENT)
2. Memory usage (FASTRESTORE_MEMORY_THRESHOLD_MB_SOFT)
3. Parallelism of operations (FASTRESTORE_SCHED_INFLIGHT_LOAD_REQS)

Sources: [fdbserver/RestoreApplier.actor.cpp:75-95](). [fdbserver/RestoreLoader.actor.cpp:96-122](). [fdbserver/RestoreRoleCommon.actor.cpp:80-152]().

## Monitoring and Tuning Methodology

### Key Metrics to Monitor

To effectively tune FoundationDB, monitoring these metrics is essential:

1. **Storage Server Health:**
   - Queue size (bytes)
   - Durability lag (versions)
   - CPU usage
   - Disk space
   - MVCC memory usage

2. **Transaction Log Health:**
   - Queue size (bytes)
   - Durable bytes
   - CPU usage
   - Disk space
   - MVCC memory usage

3. **Client Performance:**
   - Transaction latency
   - GRV latency
   - Throttling rates
   - Timeout errors
   - Tag throttling

4. **RocksDB Specific:**
   - Compaction stats
   - Flush stats
   - Block cache hit rates
   - Write stalls
   - Read queue size

5. **Blob Worker Health:**
   - Blob worker lag
   - Blob worker version history

Sources: [fdbserver/Ratekeeper.actor.cpp:160-190](). [fdbserver/Ratekeeper.actor.cpp:390-470](). [fdbserver/GrvProxyServer.actor.cpp:142-184]().

### Tuning Methodology

A systematic approach to tuning FoundationDB includes:

1. **Baseline Measurement:**
   - Collect performance metrics under normal load
   - Identify current bottlenecks
   - Use status command to get overall health

2. **Targeted Tuning:**
   - Adjust knobs affecting the identified bottleneck
   - Make one change at a time
   - Apply changes in test environment first
   - Consider workload characteristics (read vs write heavy)

3. **Validation:**
   - Measure impact of changes
   - Ensure no regressions in other metrics
   - Monitor for stability
   - Check for error logs and warnings

4. **Iteration:**
   - Continue adjusting parameters as needed
   - Re-evaluate as workload changes
   - Monitor long-term trends

5. **Documentation:**
   - Document all changes and their impacts
   - Create performance runbooks for common scenarios
   - Track historical performance data

Sources: [fdbserver/Ratekeeper.actor.cpp:825-865](). [fdbserver/GrvProxyServer.actor.cpp:250-263]().

## Physical Shard Optimization

Physical shards are a newer feature in FoundationDB that can significantly improve performance isolation and resource management.

Key settings include:

| Knob | Default | Description |
|------|---------|-------------|
| `ENABLE_DD_PHYSICAL_SHARD` | false | Enable physical shard management |
| `MAX_PHYSICAL_SHARD_BYTES` | 10MB | Maximum size of a physical shard |
| `PHYSICAL_SHARD_METRICS_DELAY` | 300s | Delay between metrics updates for physical shards |
| `ENABLE_SHARDED_ROCKSDB` | false | Enable sharded RocksDB for physical shards |
| `DD_PHYSICAL_SHARD_MOVE_PROBABILITY` | 0.0 | Probability of moving physical shards |

Enabling physical shards can be particularly beneficial for:
- Large clusters with many storage servers
- Workloads with clear hot spots
- Environments where performance isolation is critical

Sources: [fdbclient/ServerKnobs.cpp:198-204](). [fdbserver/workloads/PhysicalShardMove.actor.cpp:80-150](). [fdbserver/KeyValueStoreShardedRocksDB.actor.cpp:55-100]().

## Advanced RocksDB Tuning

For deployments where RocksDB is the bottleneck, additional tuning options include:

| Knob | Default | Description |
|------|---------|-------------|
| `ROCKSDB_DISABLE_AUTO_COMPACTIONS` | false | Disable automatic compactions |
| `ROCKSDB_LEVEL_COMPACTION_DYNAMIC_LEVEL_BYTES` | false | Enable dynamic level sizes |
| `ROCKSDB_PERIODIC_COMPACTION_SECONDS` | 0 | Force periodic compactions |
| `ROCKSDB_SOFT_PENDING_COMPACT_BYTES_LIMIT` | 0 | Soft limit for pending compaction bytes |
| `ROCKSDB_HARD_PENDING_COMPACT_BYTES_LIMIT` | 0 | Hard limit for pending compaction bytes |
| `ROCKSDB_WRITE_BUFFER_SIZE` | Varies | Size of the write buffer |
| `ROCKSDB_MAX_WRITE_BUFFER_NUMBER` | Varies | Maximum number of write buffers |
| `ROCKSDB_LEVEL0_FILENUM_COMPACTION_TRIGGER` | Varies | Number of L0 files before compaction |
| `ROCKSDB_LEVEL0_SLOWDOWN_WRITES_TRIGGER` | Varies | Number of L0 files before slowing writes |
| `ROCKSDB_LEVEL0_STOP_WRITES_TRIGGER` | Varies | Number of L0 files before stopping writes |

Advanced RocksDB tuning should be approached carefully, as suboptimal settings can severely impact performance.

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp:159-200](). [fdbserver/KeyValueStoreShardedRocksDB.actor.cpp:65-105]().

## Performance Benchmarking with Mako

Mako is a micro-benchmark tool for FoundationDB designed to be flexible and lightweight, allowing users to stress specific parts of an FDB cluster without introducing unnecessary overhead. It is written in C++ and uses the native C API.

### Mako Architecture

Mako operates with a master process, a stats emitter process, and one or more worker processes. Each worker process further creates an FDB network thread and one or more worker threads. All worker threads within the same process share the same network thread.

```mermaid
graph TD
    classDef default stroke:#000,fill:#fff,stroke-width:1px

    MP["Master Process"] --> SEP["Stats Emitter Process"]
    MP --> WP1["Worker Process 1"]
    MP --> WPN["Worker Process N"]

    WP1 --> FNT1["FDB Network Thread 1"]
    WP1 --> WT1_1["Worker Thread 1.1"]
    WP1 --> WT1_M["Worker Thread 1.M"]

    WPN --> FNTN["FDB Network Thread N"]
    WPN --> WTN_1["Worker Thread N.1"]
    WPN --> WTN_M["Worker Thread N.M"]

    WT1_1 -- "FDB C API Calls" --> FNT1
    WT1_M -- "FDB C API Calls" --> FNT1
    WTN_1 -- "FDB C API Calls" --> FNTN
    WTN_M -- "FDB C API Calls" --> FNTN

    subgraph Worker Process (e.g., WP1)
        direction LR
        FNT1
        WT1_1
        WT1_M
    end
```
Sources: [bindings/c/test/mako/mako.rst:20-25](). [bindings/c/test/mako/mako.cpp:74-82]().

### Mako Modes of Operation

Mako supports several modes, specified via the `-m | --mode` argument:
- `clean`: Cleans up existing data.
- `build`: Populates data into the database.
- `run`: Executes the benchmark workload.
- `report`: Generates a report from collected statistics.

Sources: [bindings/c/test/mako/mako.hpp:46-50](). [bindings/c/test/mako/mako.rst:36-40]().

### Key Mako Arguments for Performance Tuning

Mako provides extensive command-line arguments to configure workloads and collect performance data. Some of the most relevant for performance tuning include:

| Argument | Description | Code Reference |
|---|---|---|
| `-c <cluster_file>` | FDB cluster files (comma-separated). | [bindings/c/test/mako/mako.hpp:178]() |
| `-p <procs>` | Number of worker processes. | [bindings/c/test/mako/mako.hpp:158]() |
| `-t <threads>` | Number of threads per worker process. | [bindings/c/test/mako/mako.hpp:159]() |
| `--async_xacts <xacts>` | Number of transactions per worker process to run asynchronously. | [bindings/c/test/mako/mako.hpp:160]() |
| `--tpsmax <tps>` | Target total transactions-per-second (TPS) of all workers. | [bindings/c/test/mako/mako.hpp:167]() |
| `--tpsmin <tps>` | Target total lower-bound TPS. | [bindings/c/test/mako/mako.hpp:168]() |
| `--tpschange <sin|square|pulse>` | Shape of the TPS change over time. | [bindings/c/test/mako/mako.hpp:171]() |
| `--keylen <num>` | Key string length in bytes. | [bindings/c/test/mako/mako.hpp:173]() |
| `--vallen <num>` | Value string length in bytes. | [bindings/c/test/mako/mako.hpp:174]() |
| `-x <string>` | Transaction specification (e.g., `g100` for 100 GETs). | [bindings/c/test/mako/mako.rst:101-103]() |
| `-z | --zipf` | Generate a skewed workload based on Zipf distribution. | [bindings/c/test/mako/mako.hpp:175]() |
| `--sampling <num>` | Sampling rate for latency stats (1 sample / `<num>` ops). | [bindings/c/test/mako/mako.hpp:172]() |
| `--trace` | Enable tracing. | [bindings/c/test/mako/mako.hpp:183]() |
| `--knobs <knobs>` | Set client knobs (comma-separated). | [bindings/c/test/mako/mako.hpp:187]() |
| `--transaction_timeout_tx <duration>` | Transaction timeout in milliseconds (set as transaction option). | [bindings/c/test/mako/mako.hpp:209]() |
| `--max_grv_queue_delay <duration>` | Max estimated GRV proxy queue delay in milliseconds (set as transaction option). | [bindings/c/test/mako/mako.hpp:210]()
| `--disable_ryw` | Disable snapshot read-your-writes. | [bindings/c/test/mako/mako.hpp:192]() |
| `--json_report <path>` | Output stats to the specified JSON file. | [bindings/c/test/mako/mako.hpp:195]() |

Sources: [bindings/c/test/mako/mako.hpp:53-211](). [bindings/c/test/mako/mako.rst:35-153]().

### Transaction Specification

Mako allows defining complex transaction workloads using a concise string format. A transaction can contain multiple operations of various types. For range operations, a range size can also be specified.

**Operation Types:**
- `g`: GET
- `gr`: GET RANGE
- `sg`: Snapshot GET
- `sgr`: Snapshot GET RANGE
- `sj`: GET `\xff\xff/status/json`
- `u`: Update (= GET followed by SET)
- `i`: Insert (= SET with a new key)
- `ir`: Insert Range (Sequential)
- `o`: Overwrite (Blind write to existing keys)
- `c`: CLEAR
- `sc`: SET & CLEAR
- `cr`: CLEAR RANGE
- `scr`: SET & CLEAR RANGE
- `grv`: GetReadVersion()

**Format:** `<Type><Count>` or `<Type><Count>:<Range>`. If `Count` is omitted, it defaults to 1. Multiple operation types can be concatenated (e.g., `g90u10`).

Sources: [bindings/c/test/mako/mako.rst:161-177](). [bindings/c/test/mako/mako.hpp:101-119]().

### Mako Workflow and Statistics Collection

Mako's `populate` function [bindings/c/test/mako/mako.cpp:137-212]() and `run` function [bindings/c/test/mako/mako.cpp:214-300]() execute the defined workloads. During execution, it collects `WorkflowStatistics` [bindings/c/test/mako/stats.hpp:93-102]() including operation counts, errors, timeouts, and latency samples. Latency is measured using `Stopwatch` [bindings/c/test/mako/time.hpp:30-40]() and stored in `DDSketchMako` [bindings/c/test/mako/stats.hpp:50-91]() objects for percentile analysis.

The `async.cpp` [bindings/c/test/mako/async.cpp:21-230]() file implements the asynchronous execution logic for Mako, using `boost::asio::io_context` to manage non-blocking operations. The `ResumableStateForPopulate` [bindings/c/test/mako/async.hpp:38-72]() and `ResumableStateForRunWorkload` [bindings/c/test/mako/async.hpp:76-123]() classes manage the state for asynchronous operations, allowing Mako to handle many concurrent transactions efficiently.

Sources: [bindings/c/test/mako/mako.cpp:137-300](). [bindings/c/test/mako/stats.hpp:93-102](). [bindings/c/test/mako/time.hpp:30-40](). [bindings/c/test/mako/stats.hpp:50-91](). [bindings/c/test/mako/async.cpp:21-230](). [bindings/c/test/mako/async.hpp:38-123]().

## Latency Probes and DDSketch Metrics

FoundationDB uses latency probes and DDSketch metrics to provide detailed insights into performance characteristics.

### Latency Probes

Latency probes are used to measure the duration of various operations within the system. The `LatencyBands` class [fdbrpc/include/fdbrpc/Stats.h:202-224]() is a mechanism to track latency distributions. It categorizes latencies into predefined bands and counts occurrences within each band. This allows for understanding not just average latency, but also the tail latencies (e.g., 99th percentile).

```cpp
// Example of how LatencyBands are used
LatencyBands lb("MyOperationLatency", g_random->randomUID(), 5.0); // Name, UID, logging interval
lb.addMeasurement(latency_value); // Add a measurement
```
Sources: [fdbrpc/include/fdbrpc/Stats.h:202-224]().

The `Histogram` class [flow/Histogram.cpp:86-203]() provides a similar mechanism for tracking distributions, categorizing values into buckets based on powers of two or linear scales. These histograms can be logged to `TraceEvent` [flow/Histogram.cpp:102-138]() for analysis.

Sources: [flow/Histogram.cpp:86-203](). [flow/Histogram.cpp:102-138]().

### DDSketch Metrics

DDSketch (Distributed Approximate Quantile Sketch) is a more advanced method for estimating quantiles (like percentiles) with guaranteed relative error. Mako uses `DDSketchMako` [bindings/c/test/mako/stats.hpp:50-91]() to collect and report latency distributions. This allows for accurate percentile calculations even with a large number of samples distributed across many processes and threads.

The `DDSketchMako` class [bindings/c/test/mako/stats.hpp:50-91]() extends a generic `DDSketch` [fdbrpc/include/fdbrpc/DDSketch.h:28-100]() implementation and provides serialization/deserialization methods for JSON reporting. It tracks `minValue`, `maxValue`, `populationSize`, `zeroPopulationSize`, `sum`, and a set of `buckets` to represent the distribution.

```cpp
// Example of DDSketchMako usage in Mako
DDSketchMako sketch;
sketch.addSample(latency_in_microseconds);
uint64_t p99 = sketch.percentile(0.99); // Get 99th percentile
```

The `WorkflowStatistics` class [bindings/c/test/mako/stats.hpp:93-102]() in Mako uses an array of `DDSketchMako` objects, one for each operation type (`MAX_OP`), to store latency distributions. These sketches can be merged from different worker processes to get an aggregated view of latencies across the entire benchmark run.

Sources: [bindings/c/test/mako/stats.hpp:50-91](). [fdbrpc/include/fdbrpc/DDSketch.h:28-100](). [bindings/c/test/mako/stats.hpp:93-102](). [bindings/c/test/mako/stats.hpp:145-146]().

### Diagram: Latency Measurement and Reporting Flow

```mermaid
flowchart TD
    classDef default stroke:#000,fill:#fff,stroke-width:1px

    ClientApp["Client Application / Mako"] --> OpExec["Operation Execution"]
    OpExec --> Stopwatch["Stopwatch (bindings/c/test/mako/time.hpp)"]
    Stopwatch --> LatencyValue["Latency (microseconds)"]

    LatencyValue --> DDSketchMako["DDSketchMako (bindings/c/test/mako/stats.hpp)"]
    LatencyValue --> Histogram["Histogram (flow/Histogram.cpp)"]
    LatencyValue --> LatencyBands["LatencyBands (fdbrpc/include/fdbrpc/Stats.h)"]

    DDSketchMako --> WorkflowStats["WorkflowStatistics (bindings/c/test/mako/stats.hpp)"]
    WorkflowStats --> MergeStats["Merge Statistics (from multiple workers)"]
    MergeStats --> JSONReport["JSON Report (mako.json)"]

    Histogram --> TraceEvent["TraceEvent (flow/Histogram.cpp)"]
    LatencyBands --> TraceEvent

    TraceEvent --> LogFiles["FoundationDB Trace Logs"]
```
Sources: [bindings/c/test/mako/time.hpp:30-40](). [bindings/c/test/mako/stats.hpp:50-91](). [flow/Histogram.cpp:86-203](). [fdbrpc/include/fdbrpc/Stats.h:202-224](). [bindings/c/test/mako/stats.hpp:93-102](). [bindings/c/test/mako/stats.hpp:145-146](). [bindings/c/test/mako/stats.hpp:195-201](). [flow/Histogram.cpp:102-138]().

## GRV Proxy Tuning

The GRV (Get Read Version) Proxy is a critical component for read performance in FoundationDB. It handles client requests for read versions and can become a bottleneck in read-heavy workloads.

### GRV Proxy Architecture

```mermaid
flowchart TD
    classDef default stroke:#000,fill:#fff,stroke-width:1px
    
    Client["Client"] --> GRVReq["GetReadVersionRequest"]
    GRVReq --> GRVProxy["GrvProxyServer"]
    
    GRVProxy --> Queues["Request Queues"]
    Queues --> SystemQueue["System Priority Queue"]
    Queues --> DefaultQueue["Default Priority Queue"]
    Queues --> BatchQueue["Batch Priority Queue"]
    Queues --> TagThrottlerQueue["Tag Throttler Queue"]
    
    GRVProxy --> RK["Ratekeeper"]
    RK --> TransactionRateInfo["GrvTransactionRateInfo"]
    RK --> BatchTransactionRateInfo["Batch Transaction Rate Info"]
    RK --> ThrottledTags["Throttled Tags"]
    
    GRVProxy --> Master["Master Server"]
    Master --> CommittedVersion["Committed Version"]
    
    GRVProxy --> TagThrottler["GrvProxyTagThrottler"]
    TagThrottler --> TagRates["Tag Rates"]
    TagThrottler --> LatencyBands["Latency Bands"]
    
    GRVProxy --> Stats["GrvProxyStats"]
    Stats --> QueueSizes["Queue Sizes"]
    Stats --> TxnCounts["Transaction Counts"]
    Stats --> LatencyMetrics["Latency Metrics"]
    Stats --> ThrottlingMetrics["Throttling Metrics"]
```

Sources: [fdbrpc/LoadBalance.actor.h:88-125](). [fdbrpc/LoadBalance.actor.h:127-137](). [fdbrpc/LoadBalance.actor.h:139-150]().

### Key GRV Proxy Tuning Parameters

| Knob | Default | Description |
|------|---------|-------------|
| `START_TRANSACTION_MAX_QUEUE_SIZE` | Varies | Maximum size of GRV request queue before throttling |
| `START_TRANSACTION_BATCH_INTERVAL_MIN` | Varies | Minimum batching interval for GRV requests |
| `START_TRANSACTION_BATCH_INTERVAL_MAX` | Varies | Maximum batching interval for GRV requests |
| `START_TRANSACTION_BATCH_INTERVAL_LATENCY_FRACTION` | Varies | Fraction of latency to use for dynamic batching |
| `START_TRANSACTION_BATCH_QUEUE_CHECK_INTERVAL` | Varies | Interval to check batch queue |
| `START_TRANSACTION_MAX_TRANSACTIONS_TO_START` | Varies | Maximum transactions to start in one batch |
| `START_TRANSACTION_BATCH_PRIORITY_LEVEL` | Varies | Priority level for batch transactions |
| `TAG_THROTTLE_PUSH_INTERVAL` | Varies | Interval for pushing tag throttles to proxies |
| `PROXY_MAX_TAG_THROTTLE_DURATION` | 5.0 | Maximum duration for tag throttling |

Optimizing GRV proxy performance is particularly important for read-heavy workloads and can significantly improve overall transaction latency.

Sources: [fdbrpc/LoadBalance.actor.h:88-125](). [fdbrpc/LoadBalance.actor.h:127-137](). [fdbrpc/LoadBalance.actor.h:139-150]().

---

# Page: Platform-specific Configuration

# Platform-specific Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/sqlite/CMakeLists.txt](contrib/sqlite/CMakeLists.txt)
- [documentation/sphinx/source/administration.rst](documentation/sphinx/source/administration.rst)
- [documentation/sphinx/source/backups.rst](documentation/sphinx/source/backups.rst)
- [documentation/sphinx/source/building-cluster.rst](documentation/sphinx/source/building-cluster.rst)
- [documentation/sphinx/source/command-line-interface.rst](documentation/sphinx/source/command-line-interface.rst)
- [documentation/sphinx/source/configuration.rst](documentation/sphinx/source/configuration.rst)
- [documentation/sphinx/source/disk-snapshot-backup.rst](documentation/sphinx/source/disk-snapshot-backup.rst)
- [documentation/sphinx/source/time-series.rst](documentation/sphinx/source/time-series.rst)
- [documentation/sphinx/source/tls.rst](documentation/sphinx/source/tls.rst)
- [fdbmonitor/fdbmonitor.cpp](fdbmonitor/fdbmonitor.cpp)
- [fdbmonitor/fdbmonitor.h](fdbmonitor/fdbmonitor.h)
- [fdbmonitor/fdbmonitor_lib.cpp](fdbmonitor/fdbmonitor_lib.cpp)
- [fdbmonitor/fdbmonitor_tests.cpp](fdbmonitor/fdbmonitor_tests.cpp)
- [fdbrpc/Net2FileSystem.cpp](fdbrpc/Net2FileSystem.cpp)
- [fdbrpc/include/fdbrpc/Net2FileSystem.h](fdbrpc/include/fdbrpc/Net2FileSystem.h)
- [fdbserver/fdbserver.cpp](fdbserver/fdbserver.cpp)
- [fdbserver/kvstore/FDBExecHelper.cpp](fdbserver/kvstore/FDBExecHelper.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h](fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h)
- [fdbserver/worker/include/fdbserver/worker/Worker.h](fdbserver/worker/include/fdbserver/worker/Worker.h)
- [flow/Platform.cpp](flow/Platform.cpp)
- [flow/SystemMonitor.cpp](flow/SystemMonitor.cpp)
- [flow/include/flow/Platform.h](flow/include/flow/Platform.h)
- [flow/include/flow/SystemMonitor.h](flow/include/flow/SystemMonitor.h)

</details>



This page documents the platform-specific configurations, adaptations, and optimizations in FoundationDB. It covers how the codebase handles differences between operating systems, processor architectures, and compiler environments to ensure consistent behavior across diverse deployment environments. For information about configuring system knobs and runtime parameters, see [Knobs System](7.1) and [Performance Tuning](7.2).

---

## Platform Detection and Adaptation

FoundationDB supports multiple operating systems including Linux, macOS, Windows, and FreeBSD. The source uses preprocessor macros and build system logic to detect the platform and apply appropriate platform-specific code.

### Platform Detection Hierarchy

```mermaid
flowchart TD
    PlatformDetection["Platform Detection"]
    OSDetection["OS Detection"]
    CompilerDetection["Compiler Detection"]
    ArchDetection["Architecture Detection"]
    
    PlatformDetection --> OSDetection
    PlatformDetection --> CompilerDetection
    PlatformDetection --> ArchDetection
    
    OSDetection --> Windows["Windows (_WIN32)"]
    OSDetection --> Unix["Unix-like (__unixish__)"]
    
    Unix --> Linux["Linux (__linux__)"]
    Unix --> FreeBSD["FreeBSD (__FreeBSD__)"]
    Unix --> macOS["macOS (__APPLE__)"]
    
    CompilerDetection --> MSVC["MSVC (_MSC_VER)"]
    CompilerDetection --> GCC["GCC (__GNUG__)"]
    CompilerDetection --> Clang["Clang (__clang__)"]
    CompilerDetection --> ICX["Intel Compiler (ICX)"]
    
    ArchDetection --> x86["x86/x64"]
    ArchDetection --> ARM["ARM (aarch64)"]
    ArchDetection --> PPC["PowerPC (ppc64le)"]
```

The platform is primarily identified in `flow/Platform.cpp` via macros like `_WIN32` and `__unixish__`, which groups all Unix-like systems. The precise Unix flavor is determined via macros such as `__linux__`, `__FreeBSD__`, or `__APPLE__` for Linux, FreeBSD, or macOS respectively [flow/Platform.cpp:21-186]().

### Platform-specific Macros and Definitions

| Macro | Description | Platform |
|-------|-------------|----------|
| `__unixish__` | Defined for all Unix-like systems for convenience | Linux, macOS, FreeBSD |
| `CANONICAL_PATH_SEPARATOR` | Path separator character constant: `'\'` for Windows; `'/'` for Unix | Windows, Unix |
| `ALLOC_FAIL` | Memory allocation failure representation: `nullptr` on Windows; `MAP_FAILED` on Unix | Windows, Unix |
| `_WIN32` | Windows platform detection macro | Windows |
| `__linux__` | Linux platform detection macro | Linux |
| `__FreeBSD__` | FreeBSD platform detection macro | FreeBSD |
| `__APPLE__` | macOS platform detection macro | macOS |

These macros are scattered primarily in `flow/Platform.cpp` for conditional compilation and platform-specific system calls [flow/Platform.cpp:89-94, 207-213]().

---

## Build System Configuration

FoundationDB uses CMake to handle multi-platform build orchestration. The build system automatically sets compiler flags, linker options, and toggles platform-relevant features.

### Compiler-specific Settings and Platform Flags

The compiler and platform detection logic in `cmake/ConfigureCompiler.cmake` classifies compilers (MSVC, GCC, Clang, ICX) and applies platform and compiler-specific flags.

```mermaid
flowchart TD
    CompilerConfig["Compiler Configuration"]
    
    CompilerConfig --> CompilerFlags["Compiler Flags"]
    CompilerConfig --> LinkerConfig["Linker Configuration"]
    CompilerConfig --> CPPStdLib["C++ Standard Library"]
    
    CompilerFlags --> WarnFlags["Warning Flags"]
    CompilerFlags --> OptFlags["Optimization Flags"]
    CompilerFlags --> SanitizeFlags["Sanitizer Flags"]
    
    LinkerConfig --> LTOConfig["Link Time Optimization"]
    LinkerConfig --> LinkerChoice["Linker Selection (LD/BFD/GOLD/LLD)"]
    
    CPPStdLib --> LibCxx["libc++ (Clang)"]
    CPPStdLib --> LibStdCpp["libstdc++ (GCC)"]
    CPPStdLib --> MSVCSTL["MSVC STL (Windows)"]
    
    CompilerConfig --> PlatformSpecific["Platform-Specific Settings"]
    PlatformSpecific --> WindowsSettings["Windows Settings"]
    PlatformSpecific --> LinuxSettings["Linux Settings"]
    PlatformSpecific --> MacOSSettings["macOS Settings"]
    PlatformSpecific --> FreeBSDSettings["FreeBSD Settings"]
    
    WindowsSettings --> WinDefines["BOOST_USE_WINDOWS_H, WIN32_LEAN_AND_MEAN"]
    LinuxSettings --> LinuxDefines["_GNU_SOURCE"]
    MacOSSettings --> MacDefines["_LIBCPP_ENABLE_CXX17_REMOVED_UNARY_BINARY_FUNCTION"]
```

These settings ensure compatibility and enable performance/diagnostic features appropriate to the build environment [cmake/ConfigureCompiler.cmake:3-17, 75-86, 142-168]().

### Architecture-specific Optimizations

FoundationDB includes CPU architecture detection to selectively enable features and optimizations.

```mermaid
flowchart TD
    Arch["Architecture Detection"]
    
    Arch --> x86["x86/x64"]
    Arch --> ARM["ARM (aarch64)"]
    Arch --> PPC["PowerPC (ppc64le)"]
    
    x86 --> AVX["AVX Instructions"]
    x86 --> AVX512["AVX512 Instructions"]
    
    ARM --> ArmFeat["ARM Features"]
    ArmFeat --> CRC["CRC Instructions (-march=armv8.2-a+crc+simd)"]
    ArmFeat --> SIMD["SIMD Instructions"]
    
    PPC --> PPCFeat["PowerPC Features"]
    PPCFeat --> P9["POWER9 Optimizations"]
    PPCFeat --> PPCFlags["-m64 -mcpu=power9 -mtune=power9"]
```

This is configured via CMake platform and architecture variables. For example, flags like `-march=armv8.2-a+crc+simd` are used on ARM to enable CRC and SIMD instructions [cmake/ConfigureCompiler.cmake:334-357, 521-534]().

### Feature Toggles Using CMake Variables

| CMake Variable       | Description                               | Default                        |
|----------------------|-------------------------------------------|--------------------------------|
| `USE_SANITIZER`      | Enable sanitizer tools                     | OFF                            |
| `USE_ASAN`           | Address Sanitizer                          | OFF                            |
| `USE_TSAN`           | Thread Sanitizer                           | OFF                            |
| `USE_MSAN`           | Memory Sanitizer                           | OFF                            |
| `USE_UBSAN`          | Undefined Behavior Sanitizer               | OFF                            |
| `USE_VALGRIND`       | Valgrind compatibility                     | OFF                            |
| `USE_JEMALLOC`       | Use jemalloc allocator                      | ON (except Windows/FreeBSD/Apple or with sanitizers) |
| `USE_CUSTOM_JEMALLOC`| Download/build jemalloc manually            | OFF                            |
| `USE_LIBCXX`         | Use libc++ (Clang) for standard library     | Compiler-dependent             |
| `USE_LTO`            | Enable Link Time Optimization               | OFF                            |
| `USE_AVX`            | Enable AVX instructions                      | ON                             |
| `USE_AVX512F`        | Enable AVX512 instructions                   | OFF                            |
| `USE_DTRACE`         | Enable dtrace probes                         | ON                             |
| `USE_CCACHE`         | Use ccache for compilation                   | OFF                            |

This flexibility allows tailoring FoundationDB builds to target environments with specific features or restrictions [cmake/ConfigureCompiler.cmake:3-17, 36-48, 334-357, 546-566]().

---

## Memory Management

FoundationDB adapts its memory management infrastructure per platform to optimize allocation, alignment, and monitoring.

### Memory Allocators and FastAllocator

The codebase includes a family of `FastAllocator<Size>` template allocators specialized for various block sizes:

```mermaid
flowchart TD
    MemoryMgmt["Memory Management"]
    
    MemoryMgmt --> Allocators["Allocators"]
    MemoryMgmt --> Alignment["Memory Alignment"]
    MemoryMgmt --> Monitoring["Memory Monitoring"]
    
    Allocators --> SystemAlloc["Default System Allocator"]
    Allocators --> Jemalloc["jemalloc (Linux preferred)"]
    Allocators --> FastAlloc["FastAllocator<Size> (Internal specialized allocators)"]
    
    FastAlloc --> Size16["FastAllocator<16>"]
    FastAlloc --> Size32["FastAllocator<32>"]
    FastAlloc --> Size64["FastAllocator<64>"]
    FastAlloc --> Size96["FastAllocator<96>"]
    FastAlloc --> Size128["FastAllocator<128>"]
    FastAlloc --> Size256["FastAllocator<256>"]
    FastAlloc --> Size512["FastAllocator<512>"]
    FastAlloc --> Size1024["FastAllocator<1024>"]
    FastAlloc --> Size2048["FastAllocator<2048>"]
    FastAlloc --> Size4096["FastAllocator<4096>"]
    FastAlloc --> Size8192["FastAllocator<8192>"]
    FastAlloc --> Size16384["FastAllocator<16384>"]
    
    Alignment --> AlignedAlloc["allocateFast4kAligned()"]
    Alignment --> AlignedFree["freeFast4kAligned()"]
```

The `FastAllocator` pattern provides efficient allocation for objects of fixed size, reducing fragmentation and overhead. For large allocations or unaligned needs, platform-specific aligned allocators `allocateFast4kAligned()` and related functions are used [flow/include/flow/FastAlloc.h:112-177, 296-359](), [cmake/ConfigureCompiler.cmake:41-48]().

### Memory Usage Monitoring APIs

FoundationDB exposes several platform-adaptive system monitoring functions for detailed memory usage:

```mermaid
flowchart TD
    MemFunctions["Memory Monitoring Functions"]
    
    MemFunctions --> getMemoryUsage["getMemoryUsage()"]
    MemFunctions --> getResidentMem["getResidentMemoryUsage()"]
    MemFunctions --> getMachineRAM["getMachineRAMInfo()"]
    
    getMemoryUsage --> LinuxMem["Linux: reads /proc/self/statm"]
    getMemoryUsage --> FreeBSDMem["FreeBSD: sysctl with KERN_PROC"]
    getMemoryUsage --> WinMem["Windows: GetProcessMemoryInfo"]
    getMemoryUsage --> AppleMem["macOS: task_info TASK_BASIC_INFO"]
    
    getResidentMem --> LinuxResMem["Linux: reads /proc/self/statm"]
    getResidentMem --> FreeBSDResMem["FreeBSD: sysctl ki_rssize"]
    getResidentMem --> WinResMem["Windows: WorkingSetSize from GetProcessMemoryInfo"]
    getResidentMem --> AppleResMem["macOS: task_info resident_size"]
    
    getMachineRAM --> LinuxRAM["Linux: parses /proc/meminfo and /proc/zoneinfo"]
    getMachineRAM --> FreeBSDRAM["FreeBSD: sysctlbyname vm.stats.vm.*"]
    getMachineRAM --> WinRAM["Windows: GlobalMemoryStatusEx and GetPerformanceInfo"]
    getMachineRAM --> AppleRAM["macOS: host_statistics and host_page_size"]
```

These functions unify system monitoring across platforms, abstracting away native OS details [flow/Platform.cpp:298-607]().

---

## System Monitoring

FoundationDB’s `SystemMonitor` subsystems gather and expose system state, adapting their implementations per platform.

### SystemMonitor Components and Metrics

```mermaid
flowchart TD
    SystemMonitor["SystemMonitor"]
    
    SystemMonitor --> ProcessMetrics["Process Metrics"]
    SystemMonitor --> MachineMetrics["Machine Metrics"]
    SystemMonitor --> NetworkMetrics["Network Metrics"]
    SystemMonitor --> MemoryMetrics["Memory Metrics"]
    
    ProcessMetrics --> CPUUsage["CPU Usage (getProcessorTimeProcess)"]
    ProcessMetrics --> ThreadCPU["Thread CPU (getProcessorTimeThread)"]
    ProcessMetrics --> MemoryUsage["Memory Usage (getMemoryUsage)"]
    ProcessMetrics --> DiskMetrics["Disk Metrics (getDiskBytes, getDiskStatistics)"]
    
    MachineMetrics --> MachineLoad["Machine Load (getMachineLoad)"]
    MachineMetrics --> MachineMem["Machine Memory (getMachineRAMInfo)"]
    MachineMetrics --> NetworkTraffic["Network Traffic (getNetworkTraffic)"]
    MachineMetrics --> CGroupStats["cgroup Stats (reportCGroupCpuStat)"]
    
    NetworkMetrics --> Connections["Connection Stats"]
    NetworkMetrics --> TaskStats["Task Stats"]
    NetworkMetrics --> EventCounts["Event Counts"]
    NetworkMetrics --> PriorityBusy["Priority Busyness"]
    
    MemoryMetrics --> FastAllocStats["FastAllocator Stats"]
    MemoryMetrics --> HugeArenaMemory["Huge Arena Memory"]
    MemoryMetrics --> AllocInstrumentation["Allocation Instrumentation"]
```

Process and machine metrics come from different platform-specific system calls and tools, such as `getrusage` on Unix, `GetProcessMemoryInfo` on Windows, and parsing procfs or sysctl. Network traffic and disk statistics have platform bespoke implementations as well [flow/SystemMonitor.cpp:105-344](), [flow/Platform.cpp:254-296, 726-943]().

### Platform-specific Metrics Summary

| Metric Type        | Linux                                | FreeBSD                             | Windows                          | macOS                         |
|--------------------|------------------------------------|-----------------------------------|---------------------------------|-------------------------------|
| CPU Usage          | `getrusage(RUSAGE_SELF)`            | `getrusage(RUSAGE_SELF)`           | `GetProcessTimes()`               | `getrusage(RUSAGE_SELF)`        |
| Thread CPU         | `getrusage(RUSAGE_THREAD)`          | `getrusage(RUSAGE_THREAD)`         | `GetThreadTimes()`                | `thread_info(THREAD_BASIC_INFO)` |
| Memory Usage       | `/proc/self/statm`                  | `sysctl(KERN_PROC_PID)`            | `GetProcessMemoryInfo()`          | `task_info(TASK_BASIC_INFO)`     |
| Disk Stats         | `/proc/diskstats`                   | `devstat`                         | `GetDiskFreeSpaceEx()`            | `statfs()`                      |
| Network Stats      | `/proc/net/dev`, `/proc/net/snmp`  | `sysctl(NETLINK_GENERIC)`          | PDH counters                     | `getifaddrs()`                 |
| Machine Load       | `/proc/stat`                       | `sysctl(KERN_CP_TIME)`             | `GlobalMemoryStatusEx()`          | `host_statistics()`             |
| cgroup Stats       | `/sys/fs/cgroup/cpu,cpuacct/cpu.stat` | N/A                               | N/A                             | N/A                           |

---

## fdbmonitor: The Process Manager

FoundationDB uses `fdbmonitor` as its process manager to run and supervise server and backup-agent processes. It is itself a platform-aware program designed with specific logic per platform.

### Key Features

- Reads configuration from `foundationdb.conf`, defaulting to `/etc/foundationdb/foundationdb.conf` on Linux and `/usr/local/etc/foundationdb/foundationdb.conf` on FreeBSD/macOS [fdbmonitor/fdbmonitor.cpp:76-80]()
- Supports logging groups and daemonization
- Uses platform-native APIs for signal handling, file locks, and process spawning
- Uses `inotify` on Linux for config file change detection, `kqueue` on BSD/macOS
- Takes a lock file (default `/var/run/fdbmonitor.pid`) to avoid multiple instances [fdbmonitor/fdbmonitor.cpp:51-225]()
- Restarts child processes on unexpected exits with delay and retry logic
- Runs under system service frameworks (systemd on Linux, launchd on macOS, Windows services) but can also run standalone for dev or containerized use

### Simplified Dataflow

```mermaid
flowchart LR
    fdbmonitor["fdbmonitor Process"]
    ConfigFile["foundationdb.conf"]
    ChildProc["Child Processes (fdbserver, backup_agent, etc.)"]
    OSSignals["OS Signals (SIGHUP, SIGTERM, etc.)"]
    FileWatch["File Watchers (inotify/kqueue)"]

    OSSignals --> fdbmonitor
    FileWatch --> fdbmonitor
    fdbmonitor --> ChildProc
    ConfigFile --> fdbmonitor

    ChildProc --> fdbmonitor["Process exit status"]
    fdbmonitor --> ChildProc["Restart on failure"]
```

`fdbmonitor`'s core loop waits for signals or file changes to reload configuration or shut down, spawning or restarting server processes accordingly.

---

## foundationdb.conf Configuration File

The `foundationdb.conf` file is the main platform-wide configuration point for the FoundationDB cluster on a machine.

- It specifies process commands, arguments, environment variables, resource limits, and log settings for processes `fdbmonitor` manages
- Typically located at `/etc/foundationdb/foundationdb.conf` on Linux, `/usr/local/etc/foundationdb/foundationdb.conf` on macOS/FreeBSD
- Supports sections such as `[fdbserver]`, `[backup_agent]`, etc.
- Parameters control data directories, spill paths, roles, memory limits

`fdbmonitor` reads and parses this file to start managed processes accordingly [fdbmonitor/fdbmonitor.cpp:73-180](). The configuration file can be changed live, triggering reload with safe restart of processes.

---

## Memory Limits and Process Resource Control

FoundationDB enforces memory limits per process, configurable in `foundationdb.conf`.

- Environment variables or explicit per-process limits via cgroup or OS-level constructs are supported, depending on platform capabilities
- The `memlimit` option in FoundationDB server command line limits the memory usage per process; `vmemlimit` limits virtual memory; `storagememlimit` and `cachememlimit` control store-specific caches [fdbserver/fdbserver.cpp:1300-1360]() (option parsing shown)
- For Linux, the system supports memory tracking through cgroups for processes launched by `fdbmonitor`
- On Windows, memory limits are less strictly enforced, with the OS providing different memory management tools

FoundationDB's process monitoring reacts if the process reaches limits or crashes with OOM to restart or shutdown safely.

---

## System Telemetry and Monitoring

FoundationDB collects telemetry on resource usage and system state, exposing metrics vital for platform-specific monitoring.

- Metrics collected include memory usage, CPU utilization, disk I/O, network traffic, kernel timer/event loop statistics, and allocator internal states
- On Linux, cgroup CPU and memory statistics are also retrieved and reported
- The `SystemMonitor` framework exposes telemetry to logs and status endpoints

Telemetry interfaces adapt to platform nuances as detailed above in System Monitoring.

---

# Diagrams Bridging Concepts to Code Entities

### Platform Detection to Code Entities

```mermaid
flowchart TD
    OSMacro["_WIN32/_UNIXISH__"] --> PlatformCpp["flow/Platform.cpp (lines 21-186)"]

    PlatformCpp --> WindowsImpl["Windows-specific code"]
    PlatformCpp --> UnixImpl["Unix-like (Linux, macOS, FreeBSD) code"]

    UnixImpl --> LinuxImpl["Linux-specific code (__linux__)"]
    UnixImpl --> FreeBSDImpl["FreeBSD-specific code (__FreeBSD__)"]
    UnixImpl --> MacOSImpl["macOS-specific code (__APPLE__)"]
```

### fdbmonitor and Configuration Parsing

```mermaid
flowchart LR
    Main["main() in fdbmonitor/fdbmonitor.cpp"]
    ParseConf["Parse foundationdb.conf"]
    SpawnProcs["Spawn and manage child Procs"]
    WatchFiles["Watch config and directory changes (inotify/kqueue)"]
    SignalHandler["Handle OS signals (SIGHUP, SIGTERM)"]

    Main --> ParseConf
    ParseConf --> SpawnProcs
    SpawnProcs --> Main
    WatchFiles --> Main
    SignalHandler --> Main
```

---

# Summary

This page described FoundationDB’s platform-specific configuration mechanisms spanning:

- Platform detection macros and compiler/build system adaptations
- Memory allocation strategies and platform-aware system monitoring
- The role and implementation of `fdbmonitor` as a platform-aware process manager using `foundationdb.conf` configuration to manage child processes robustly
- Memory limit enforcement on processes, tuned differently for operating systems
- System telemetry gathering with platform-specific implementations for metrics like CPU/memory/disk/network

These ensure safe, robust, and optimized FoundationDB operation on various supported platforms.

For runtime knob configuration and tuning, refer to [Knobs System (7.1)]() and [Performance Tuning (7.2)]().

---

**Sources:**  
- flow/Platform.cpp:21-186(), 89-94(), 207-213(), 298-607(), 726-943()  
- cmake/ConfigureCompiler.cmake:3-17(), 36-48(), 75-86(), 142-168(), 220-301(), 334-357(), 521-534(), 546-566(), 573-627()  
- flow/include/flow/FastAlloc.h:112-177(), 296-359()  
- flow/SystemMonitor.cpp:105-344()  
- fdbmonitor/fdbmonitor.cpp:51-225(), 73-180()  
- fdbserver/fdbserver.cpp:1300-1360()

---

# Page: Tracing and Monitoring

# Tracing and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py](contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py)
- [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer_tests.py](contrib/transaction_profiling_analyzer/transaction_profiling_analyzer_tests.py)
- [documentation/sphinx/source/clang-format.rst](documentation/sphinx/source/clang-format.rst)
- [documentation/sphinx/source/clang-tidy.rst](documentation/sphinx/source/clang-tidy.rst)
- [documentation/sphinx/source/developer-tools.rst](documentation/sphinx/source/developer-tools.rst)
- [documentation/sphinx/source/index.rst](documentation/sphinx/source/index.rst)
- [documentation/sphinx/source/monitored-metrics.rst](documentation/sphinx/source/monitored-metrics.rst)
- [documentation/sphinx/source/request-tracing.rst](documentation/sphinx/source/request-tracing.rst)
- [documentation/sphinx/source/visibility.rst](documentation/sphinx/source/visibility.rst)
- [fdbclient/KnobValue.cpp](fdbclient/KnobValue.cpp)
- [fdbrpc/FailureMonitor.cpp](fdbrpc/FailureMonitor.cpp)
- [fdbrpc/HealthMonitor.cpp](fdbrpc/HealthMonitor.cpp)
- [flow/FileTraceLogWriter.cpp](flow/FileTraceLogWriter.cpp)
- [flow/FileTraceLogWriter.h](flow/FileTraceLogWriter.h)
- [flow/JsonTraceLogFormatter.cpp](flow/JsonTraceLogFormatter.cpp)
- [flow/JsonTraceLogFormatter.h](flow/JsonTraceLogFormatter.h)
- [flow/Knobs.cpp](flow/Knobs.cpp)
- [flow/ThreadHelper.cpp](flow/ThreadHelper.cpp)
- [flow/Trace.cpp](flow/Trace.cpp)
- [flow/WipedString.cpp](flow/WipedString.cpp)
- [flow/XmlTraceLogFormatter.cpp](flow/XmlTraceLogFormatter.cpp)
- [flow/XmlTraceLogFormatter.h](flow/XmlTraceLogFormatter.h)
- [flow/include/flow/Knobs.h](flow/include/flow/Knobs.h)
- [flow/include/flow/Trace.h](flow/include/flow/Trace.h)

</details>



This document describes the tracing and monitoring systems in FoundationDB, which provide visibility into the operation of the database. These systems are essential for debugging, performance analysis, and operational monitoring of FoundationDB clusters.

## Overview

FoundationDB includes a comprehensive tracing system that logs events throughout the codebase. The tracing system is designed to be low-overhead while still providing detailed information about the system's operation. It supports different severity levels, structured event data, and multiple output formats.

```mermaid
flowchart TD
    subgraph "Trace Event Creation"
        TE["TraceEvent"]
        BTE["BaseTraceEvent"]
        TI["TraceInterval"]
    end

    subgraph "Trace Log Management"
        TL["TraceLog"]
        WT["WriterThread"]
        FL["Formatters"]
        TLW["ITraceLogWriter"]
    end

    subgraph "Output Formats"
        XML["XmlTraceLogFormatter"]
        JSON["JsonTraceLogFormatter"]
    end

    subgraph "Storage"
        FTW["FileTraceLogWriter"]
        Files["Trace Log Files"]
    end

    subgraph "Monitoring"
        LEC["LatestEventCache"]
        EM["EventMetrics"]
    end

    TE --> BTE
    TI --> BTE
    BTE --> TL
    TL --> WT
    WT --> FL
    FL --> TLW
    XML --> FL
    JSON --> FL
    TLW --> FTW
    FTW --> Files
    BTE --> LEC
    BTE --> EM
```
Sources: [flow/Trace.cpp:1-100](), [flow/Trace.cpp:600-700]()

## Trace Events

The core of the tracing system is the `TraceEvent` class, which represents a single event in the system. Trace events have a severity level, a type, and a set of key-value fields that provide details about the event.

### Severity Levels

Trace events have the following severity levels, in order of decreasing severity:

| Severity | Description | Use Case |
|----------|-------------|----------|
| SevError | Error condition | Unexpected errors that require attention |
| SevWarnAlways | Important warning | Warnings that should always be logged |
| SevWarn | Warning | Potential issues that may require attention |
| SevInfo | Informational | Normal operational information |
| SevDebug | Debug | Detailed information for debugging |
| SevSample | Sampled event | Events that are sampled for distributed tracing |
| SevVerbose | Verbose | Very detailed information, typically for deep debugging |

The minimum severity level that will be logged is controlled by the `MIN_TRACE_SEVERITY` knob.

Sources: [flow/include/flow/Trace.h:71-81](), [flow/include/flow/Trace.h:1015-1016]()

### Creating Trace Events

Trace events are created using the `TraceEvent` class. A basic trace event includes a severity level, a type, and an optional ID:

```cpp
TraceEvent(SevInfo, "MyEventType", id)
    .detail("Key1", "Value1")
    .detail("Key2", 123)
    .log();
```

The `detail()` method adds key-value pairs to the event. The `log()` method finalizes the event and writes it to the trace log.

Sources: [flow/include/flow/Trace.h:230-232](), [flow/Trace.cpp:948-955](), [flow/Trace.cpp:1116-1139]()

### Trace Intervals

Trace intervals are used to measure the duration of operations. They consist of a pair of trace events with the same type and a shared ID:

```mermaid
sequenceDiagram
    participant Code as Application Code
    participant TI as TraceInterval
    participant TE as TraceEvent
    participant TL as TraceLog

    Code->>TI: Create TraceInterval
    TI->>TE: Begin event (count=0)
    TE->>TL: Log begin event with pairID
    Note over Code: Operation being measured
    Code->>TI: End interval
    TI->>TE: End event (count=1)
    TE->>TL: Log end event with same pairID
```
Sources: [flow/Trace.cpp:956-968](), [flow/Trace.cpp:988-1002](), [flow/Trace.cpp:1455-1461]()

## Trace Log Management

The `TraceLog` class manages the collection and writing of trace events. It buffers events in memory and periodically flushes them to disk.

### Trace Log Configuration

The trace log can be configured with the following parameters:

- Directory: The directory where trace files will be written
- Process name: The name of the process, used in the trace file name
- Log group: A group identifier for the trace log
- Roll size: The maximum size of a trace file before rolling to a new file
- Max logs size: The maximum total size of all trace files before old files are deleted

These parameters are often controlled by knobs defined in `FlowKnobs`. For example, `TRACE_DEFAULT_ROLL_SIZE` and `TRACE_DEFAULT_MAX_LOGS_SIZE` define default values.

Sources: [flow/Trace.cpp:293-295](), [flow/Trace.cpp:777-787](), [flow/Trace.cpp:306-329](), [flow/include/flow/Trace.h:40-50]()

### Trace File Management

Trace files are named using the pattern `<basename>.<width>.<index>.<extension>`, where:
- `basename` is typically `trace.<ip>.<port>` or `trace.<ip>.<identifier>`
- `width` is the number of digits in the index
- `index` is a sequential number
- `extension` is the file extension (e.g., `xml` or `json`)

The system automatically manages trace files, including:
- Rolling to a new file when the current file reaches the maximum size
- Cleaning up old trace files when the total size exceeds the maximum
- Handling partial trace files during process shutdown

Sources: [flow/Trace.cpp:167-182](), [flow/FileTraceLogWriter.cpp:152-207](), [flow/FileTraceLogWriter.cpp:230-270]()

## Trace Formatters

Trace events can be formatted in different ways for output. FoundationDB supports XML and JSON formats.

### XML Format

The XML formatter (`XmlTraceLogFormatter`) outputs trace events as XML elements with attributes for each field. It handles escaping of special XML characters.

```xml
<Event Severity="10" Time="0.123456" Type="MyEventType" ID="1234" Key1="Value1" Key2="123" />
```
Sources: [flow/XmlTraceLogFormatter.cpp:32-42](), [flow/XmlTraceLogFormatter.cpp:77-90]()

### JSON Format

The JSON formatter (`JsonTraceLogFormatter`) outputs trace events as JSON objects. It also handles escaping of special JSON characters.

```json
{ "Severity": "10", "Time": "0.123456", "Type": "MyEventType", "ID": "1234", "Key1": "Value1", "Key2": "123" }
```
Sources: [flow/JsonTraceLogFormatter.cpp:34-44](), [flow/JsonTraceLogFormatter.cpp:70-85]()

## Trace Event Throttling and Suppression

To prevent excessive logging, FoundationDB includes a trace event throttling and suppression system. This system limits the rate at which certain types of trace events are logged.

```mermaid
flowchart TD
    TE["TraceEvent Creation"] --> CheckSuppression["Check SuppressionMap"]
    CheckSuppression --> |"Suppressed"| SuppressCount["Increment Suppressed Count"]
    CheckSuppression --> |"Not Suppressed"| CheckThrottle["Check TransientThresholdMetricSample"]
    CheckThrottle --> |"Throttled"| SuppressCount
    CheckThrottle --> |"Not Throttled"| LogEvent["Log Event"]
    LogEvent --> UpdateSuppression["Update SuppressionMap (if suppressFor)"]
    LogEvent --> UpdateThrottle["Update TransientThresholdMetricSample"]

    SuppressCount --> ReportSuppression["Periodically Report Suppressed Events"]
```
The `SuppressionMap` [flow/Trace.cpp:67-96]() manages time-based suppression, preventing events of a certain type from being logged for a specified duration after the first occurrence. `TransientThresholdMetricSample` is used for throttling based on event frequency. When an event is suppressed, a counter is incremented, and the total suppressed count is reported when the suppression period ends.

Sources: [flow/Trace.cpp:67-96](), [flow/Trace.cpp:1019-1028](), [flow/Trace.cpp:1196-1214](), [flow/Trace.cpp:1216-1247]()

## Latest Event Cache

The `LatestEventCache` maintains a cache of the most recent trace events of each type. This is useful for retrieving the current state of the system without having to search through trace logs.

```mermaid
flowchart TD
    TE["TraceEvent"] --> |"trackLatest()"| LEC["LatestEventCache"]
    LEC --> Map["Map<Address, Map<Type, Event>>"]
    Query["get(type)"] --> LEC
    QueryAll["getAll()"] --> LEC
```
The latest event cache is particularly useful for tracking error conditions and status information.

Sources: [flow/Trace.cpp:104-105](), [flow/Trace.cpp:617-678]()

## Trace Metrics

In addition to logging trace events to files, FoundationDB can also track metrics based on trace events. These metrics can be used for monitoring and alerting.

```mermaid
flowchart TD
    TE["TraceEvent"] --> |"log()"| TL["TraceLog"]
    TL --> |"logMetrics()"| EM["EventMetrics"]
    EM --> |"SevErrorNames"| Error["Error Events"]
    EM --> |"SevWarnAlwaysNames"| WarnAlways["Warning Events"]
    EM --> |"SevWarnNames"| Warn["Warning Events"]
    EM --> |"SevInfoNames"| Info["Info Events"]
    EM --> |"SevDebugNames"| Debug["Debug Events"]
```
Trace metrics are tracked by severity level and event type, allowing for detailed monitoring of system behavior. The `EventMetricHandle` class [flow/Trace.cpp:134-138]() is used to manage these metrics.

Sources: [flow/Trace.cpp:134-138](), [flow/Trace.cpp:435-463](), [flow/Trace.cpp:1357-1370]()

## Trace Issues Reporting

The tracing system includes an issue reporting mechanism that tracks persistent issues with the trace log. This is used to report problems such as disk errors or permission issues.

```mermaid
flowchart TD
    FTW["FileTraceLogWriter"] --> |"write() error"| Issues["IssuesList"]
    Issues --> |"addIssue()"| Set["Set<Issue>"]
    Query["retrieveIssues()"] --> Issues
    Resolve["resolveIssue()"] --> Issues
```
The `IssuesList` class [flow/FileTraceLogWriter.h:32-46]() manages these issues. Issues are tracked until they are resolved, providing a way to monitor ongoing problems with the tracing system.

Sources: [flow/FileTraceLogWriter.cpp:51-85](), [flow/FileTraceLogWriter.cpp:132-147]()

## Request Tracing

Beyond local trace events, FoundationDB also supports distributed request tracing, based on the OpenTracing specification. This allows monitoring transactions as they move through the distributed system.

### Recording Data

Request tracing is not enabled by default. It can be configured using the `--tracer` command line option for `fdbserver` and the `DISTRIBUTED_CLIENT_TRACER` network option for clients. Both client and server must use the same tracer type.

| Option | Description |
|---|---|
| `none` | No tracing data is collected. |
| `file`, `logfile`, `log_file` | Write tracing data to FDB trace files, specified with `--logdir`. |
| `network_lossy` | Send tracing data as UDP packets to `localhost:8889` (configurable via `TRACING_UDP_LISTENER_PORT` knob). Useful for log aggregation. |

Sources: [documentation/sphinx/source/request-tracing.rst:26-38](), [flow/Knobs.cpp:93-98]()

### Data Format

Request traces are composed of *spans*. A span represents an operation within a transaction, including start/end timestamps, an operation name, and tags. Spans can have parent relationships, allowing reconstruction of a full trace.

When using the `network_lossy` option, spans are serialized using MessagePack. They are sent as an array of 7 or 8 elements, depending on the presence of parent span IDs.

| Field | Index | Type | Description |
|---|---|---|---|
| Source IP:port | 0 | string | The IP and port of the machine where the span originated. |
| Trace ID | 1 | uint64 | The 64-bit identifier of the trace. All spans in a trace share the same trace ID. |
| Span ID | 2 | uint64 | The 64-bit identifier of the span. All spans have a unique identifier. |
| Start timestamp | 3 | double | The timestamp when the operation represented by the span began. |
| Duration | 4 | double | The duration in seconds of the operation represented by the span. |
| Operation name | 5 | string | The name of the operation the span represents. |
| Tags | 6 | map | User defined tags, added manually to specify additional information. |
| Parent span IDs | 7 | vector | (Optional) A list of span IDs representing parents of this span. |

Unlike traditional distributed tracing, FoundationDB spans can have multiple parents, which is relevant for batched transactions.

Sources: [documentation/sphinx/source/request-tracing.rst:43-79]()

### Control Options

Request tracing can be controlled at various levels:

- **Global Sample Rate**: The `TRACING_SAMPLE_RATE` knob [flow/include/flow/Knobs.h:135]() controls the fraction of traces to sample (0.0 for none, 1.0 for all). All spans within a sampled trace are included.
- **Per-Transaction**: The special key space provides an API to set a custom trace ID or disable tracing for individual transactions.

Sources: [documentation/sphinx/source/request-tracing.rst:81-96](), [flow/include/flow/Knobs.h:135]()

## Transaction Profiling Analyzer

The `transaction_profiling_analyzer.py` script is a Python tool designed to analyze transaction profiling data. This data provides detailed insights into the operations performed by individual transactions, including reads, writes, and latencies.

The analyzer processes raw byte buffers containing serialized transaction information, reconstructing the sequence of operations. It supports various protocol versions of FoundationDB.

```mermaid
graph TD
    A[Raw Transaction Profiling Data] --> B{ByteBuffer}
    B --> C{Parse Protocol Version}
    C --> D{Deserialize Events}
    D --> E[GetVersionInfo]
    D --> F[GetInfo]
    D --> G[GetRangeInfo]
    D --> H[CommitInfo]
    D --> I[ErrorInfo]
    D --> J[DebugInfo]
    E --> K[Analyzed Transaction Data]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```
The `ByteBuffer` class [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py:97-149]() is central to deserializing the raw data. It provides methods to extract various data types like integers, doubles, booleans, byte arrays, key ranges, and mutations.

Key information extracted includes:
- `GetVersionInfo`: Latency, transaction priority, read version.
- `GetInfo`: Latency, value size, key.
- `GetRangeInfo`: Latency, range size, key range.
- `CommitInfo`: Latency, commit version, conflict ranges, mutations.
- `ErrorInfo`: Error code, message.
- `DebugInfo`: Arbitrary debug messages.

The `MutationType` enum [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py:176-198]() defines the types of mutations (e.g., `SET_VALUE`, `CLEAR_RANGE`, `ADD_VALUE`) that can be applied within a transaction.

Sources: [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py:1-21](), [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py:97-149](), [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py:176-198](), [contrib/transaction_profiling_analyzer/transaction_profiling_analyzer.py:207-250]()

## Integration with Monitoring Systems

Trace events and metrics can be integrated with external monitoring systems to provide alerts and dashboards. This is typically done by:

1. Parsing trace log files
2. Monitoring the latest event cache
3. Tracking trace metrics

The structured nature of trace events (with well-defined fields) makes it easy to extract and analyze data from the trace logs.

Sources: [flow/Trace.cpp:1357-1370]()

## Best Practices

When using the tracing system, consider the following best practices:

1. Use appropriate severity levels for events
2. Include relevant details in trace events
3. Use trace intervals to measure operation durations
4. Use the latest event cache for status information
5. Suppress repetitive events to prevent log spam
6. Set appropriate roll sizes and maximum log sizes

Following these practices will help ensure that trace logs are useful for debugging and monitoring without becoming overwhelming.

Sources: [flow/Trace.cpp:1015-1028](), [flow/Trace.cpp:1196-1247]()

## Related Pages

For information about configuring FoundationDB, including trace log settings, see [Knobs System](7.1.md).

For information about retrieving status information and metrics, see [Status and Metrics](8.2.md).

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/administration.rst](documentation/sphinx/source/administration.rst)
- [documentation/sphinx/source/backups.rst](documentation/sphinx/source/backups.rst)
- [documentation/sphinx/source/building-cluster.rst](documentation/sphinx/source/building-cluster.rst)
- [documentation/sphinx/source/command-line-interface.rst](documentation/sphinx/source/command-line-interface.rst)
- [documentation/sphinx/source/configuration.rst](documentation/sphinx/source/configuration.rst)
- [documentation/sphinx/source/disk-snapshot-backup.rst](documentation/sphinx/source/disk-snapshot-backup.rst)
- [documentation/sphinx/source/time-series.rst](documentation/sphinx/source/time-series.rst)
- [documentation/sphinx/source/tls.rst](documentation/sphinx/source/tls.rst)
- [fdbbackup/backup.cpp](fdbbackup/backup.cpp)
- [fdbcli/BulkDumpCommand.cpp](fdbcli/BulkDumpCommand.cpp)
- [fdbcli/BulkLoadCommand.cpp](fdbcli/BulkLoadCommand.cpp)
- [fdbcli/ConfigureCommand.cpp](fdbcli/ConfigureCommand.cpp)
- [fdbcli/FileConfigureCommand.cpp](fdbcli/FileConfigureCommand.cpp)
- [fdbcli/fdbcli.cpp](fdbcli/fdbcli.cpp)
- [fdbcli/include/fdbcli/fdbcli.h](fdbcli/include/fdbcli/fdbcli.h)
- [fdbcli/tests/fdbcli_tests.py](fdbcli/tests/fdbcli_tests.py)
- [fdbclient/FileBackupAgent.cpp](fdbclient/FileBackupAgent.cpp)
- [fdbclient/ManagementAPI.cpp](fdbclient/ManagementAPI.cpp)
- [fdbclient/include/fdbclient/BackupAgent.h](fdbclient/include/fdbclient/BackupAgent.h)
- [fdbclient/include/fdbclient/GenericManagementAPI.h](fdbclient/include/fdbclient/GenericManagementAPI.h)
- [fdbclient/include/fdbclient/ManagementAPI.h](fdbclient/include/fdbclient/ManagementAPI.h)
- [fdbrpc/Net2FileSystem.cpp](fdbrpc/Net2FileSystem.cpp)
- [fdbrpc/include/fdbrpc/Net2FileSystem.h](fdbrpc/include/fdbrpc/Net2FileSystem.h)
- [fdbserver/fdbserver.cpp](fdbserver/fdbserver.cpp)
- [fdbserver/kvstore/FDBExecHelper.cpp](fdbserver/kvstore/FDBExecHelper.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h](fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h)
- [fdbserver/worker/include/fdbserver/worker/Worker.h](fdbserver/worker/include/fdbserver/worker/Worker.h)
- [tests/argument_parsing/test_argument_parsing.py](tests/argument_parsing/test_argument_parsing.py)

</details>



The FoundationDB Command Line Interface (CLI), called `fdbcli`, is a tool for interacting with and administering FoundationDB clusters. It provides capabilities for monitoring cluster status, configuring database settings, reading and writing data, and performing various administrative tasks.

For detailed information on specific commands, see [CLI Commands](#8.1). For an in-depth look at how to retrieve and interpret status and metrics, see [Status and Metrics](#8.2).

## Architecture

The CLI is a client application that communicates with the FoundationDB cluster using the client API. It processes user commands, translates them into appropriate API calls, and displays results.

### CLI Interaction with FoundationDB Cluster

```mermaid
graph TD
    User(["User"]) -- "Commands" --> CLI["fdbcli"]
    CLI -- "API Calls" --> ClientAPI["MultiVersionApi"]
    ClientAPI -- "Network Requests" --> NativeAPI["NativeAPI/DatabaseContext"]
    NativeAPI -- "Transaction Operations" --> Transaction["Transaction"]
    Transaction -- "TxnGet/TxnCommit" --> CommitProxy["Commit Proxy"]
    Transaction -- "GetReadVersion" --> GRVProxy["GRV Proxy"]
    Transaction -- "TxnGet" --> StorageServer["Storage Server"]
    CommitProxy -- "Commits" --> TLog["Transaction Log"]
    CommitProxy -- "Resolve" --> Resolver["Resolver"]
    GRVProxy -- "GetReadVersion" --> Master["Master"]
    TLog -- "Durable" --> StorageServer
```

Sources: [fdbcli/fdbcli.cpp:76-80](), [fdbcli/fdbcli.cpp:766-779]()

### CLI Command Processing

```mermaid
graph TD
    Main["cli_main"] --> CommandParser["parseLine"]
    CommandParser --> CommandFactory["CommandFactory"]
    CommandFactory --> CommandHandlers["Command Handlers (Actors)"]
    CommandHandlers --> TransactionManagement["getTransaction"]
    CommandHandlers --> SpecialKeySpace["SpecialKeySpace Operations"]
    CommandHandlers --> NormalKeys["Normal Key Operations"]
    TransactionManagement --> FDBOptions["FdbOptions.apply"]
    FDBOptions --> FDBTransaction["ITransaction"]
    SpecialKeySpace --> FDBTransaction
    NormalKeys --> FDBTransaction
    FDBTransaction --> ResultDisplay["Result Display"]
```

Sources: [fdbcli/fdbcli.cpp:766-779](), [fdbcli/fdbcli.cpp:514-621](), [fdbcli/fdbcli.cpp:157-332]()

## Invocation

You can invoke the CLI by typing `fdbcli` at the command line:

```
$ fdbcli
Using cluster file '/etc/foundationdb/fdb.cluster'.

The database is available.

Welcome to the fdbcli. For help, type `help'.
fdb>
```

By default, `fdbcli` connects to the cluster specified in the default cluster file (typically `/etc/foundationdb/fdb.cluster` on Linux) [documentation/sphinx/source/administration.rst:86-90](). You can specify a different cluster file using the `-C` option [documentation/sphinx/source/administration.rst:99]().

## Command Line Options

The CLI supports various command-line options to control its behavior, such as specifying the cluster file, enabling tracing, or executing commands directly.

| Option | Description |
|--------|-------------|
| `-C CONNFILE, --cluster-file CONNFILE` | Path to the cluster file |
| `--log` | Enables trace file logging |
| `--log-dir PATH` | Output directory for trace files |
| `--log-group LOG_GROUP` | Sets the LogGroup field for traces |
| `--trace-format FORMAT` | Format of log files (xml or json) |
| `--exec CMDS` | Executes semicolon-separated commands and exits |
| `--no-status` | Disables initial status check |
| `--no-hints` | Disables CLI hints |
| `--api-version VERSION` | API version to use |
| `--memory LIMIT` | Resident memory limit (defaults to 8GiB) |
| `--use-future-protocol-version` | Use simulated future protocol version (testing only) |
| `--debug-tls` | Prints TLS configuration and certificate chain |
| `--knob-KNOBNAME KNOBVALUE` | Changes a knob option |
| `-v, --version` | Prints version information |
| `-h, --help` | Displays help information |

Sources: [fdbcli/fdbcli.cpp:82-134](), [fdbcli/fdbcli.cpp:471-507](), [fdbcli/fdbcli.cpp:937-966]()

## Transaction Modes

The CLI operates in two transaction modes:

1.  **Autocommit Mode** (default): Each command executes in its own transaction and automatically commits.
2.  **Transaction Mode**: Begin a transaction with `begin`, execute multiple operations, and commit with `commit`.

## Commands

The `fdbcli` tool provides a comprehensive set of commands for managing and interacting with a FoundationDB cluster. These commands cover data manipulation, configuration changes, cluster management, and status monitoring. For a complete list and detailed descriptions of each command, see [CLI Commands](#8.1).

## Escaping Keys and Values

When specifying keys or values in the CLI, special characters may need to be escaped:

-   **Spaces**: Either enclose in quotes (`"key with spaces"`), prefix with backslash (`key\ with\ spaces`), or use hex encoding (`\x20`)
-   **Quotation marks**: Precede with backslash (`\"`)
-   **Binary data**: Encode each byte as a two-digit hex value with `\x` prefix (e.g., `\x0A\x00\x00\x00` for a 32-bit integer 10)
-   **UTF-8 characters**: Can be encoded using `\uNNNN` format

The CLI displays keys and values with non-printable characters and spaces encoded as two-digit hex bytes.

Sources: [fdbcli/fdbcli.cpp:334-351](), [fdbcli/fdbcli.cpp:353-469](), [fdbcli/fdbcli.cpp:510-512]()

## Special Key Space

The CLI uses a special key space (keys prefixed with `\xff\xff`) for many operations. This keyspace is used to store and retrieve system metadata and configuration, providing an interface to cluster management functionality.

-   Status information: `\xff\xff/status/json`
-   Configuration: `\xff\xff/configuration/*`
-   Process exclusion: `\xff\xff/management/excluded/*`
-   Worker interfaces: `\xff\xff/worker_interfaces/*`
-   Maintenance zone: `\xff\xff/maintenance/*`
-   Process class: `\xff\xff/process_class/*`
-   Consistency check: `\xff\xff/consistency_check/*`

These special keys provide an interface to cluster management functionality and are used internally by many CLI commands.

Sources: [fdbcli/include/fdbcli/fdbcli.h:104-137]()

## Status and Metrics

The `status` command is a crucial tool for monitoring the health and performance of a FoundationDB cluster. It provides a snapshot of the cluster's operational state, including process information, replication status, data distribution, and performance metrics. For a detailed explanation of the `status` command and the various metrics it provides, see [Status and Metrics](#8.2).

```mermaid
graph TD
    StatusCommand["status command"] --> StatusClient["StatusClient"]
    StatusClient --> SpecialKeySpace["SpecialKeySpace"]
    SpecialKeySpace --> StatusKey["\xff\xff/status/json"]
    StatusKey --> StatusFetcher["statusFetcher"]
    StatusFetcher --> WorkerEvents["Worker Events"]
    StatusFetcher --> ProcessStatus["Process Status"]
    StatusFetcher --> CoordinatorStatus["Coordinator Status"]
    StatusFetcher --> RolesInfo["Roles Information"]
    StatusFetcher --> ClusterConfig["Cluster Configuration"]
    StatusFetcher --> JsonBuilder["JsonBuilder"]
    JsonBuilder --> StatusOutput["Status Output"]
```

Sources: [fdbclient/StatusClient.h](), [fdbclient/Schemas.cpp:20-573]()

## Examples

### Basic Data Operations

```
# Set a key
fdb> set "hello" "world"
Committed (1)

# Get a key
fdb> get "hello"
`hello' is `world'

# Transaction with multiple operations
fdb> begin
fdb> set "key1" "value1"
fdb> set "key2" "value2"
fdb> commit
Committed (3)
```

### Cluster Management

```
# Check cluster status
fdb> status
Using cluster file `/etc/foundationdb/fdb.cluster'.

The database is available.

Client:       db version: 7.1.0
Cluster:      FoundationDB processes: 5
              Zones: 1
              Machines: 1

# Exclude a server
fdb> exclude 10.0.0.1:4500
Waiting for state to be removed from all excluded servers...
Server successfully excluded.

# Change database configuration
fdb> configure triple ssd
Database configuration changed.
```

## Implementation Details

The CLI is implemented in C++ in [fdbcli/fdbcli.cpp](). Key components include:

1.  **Command Parser** (`parseLine` function): Tokenizes user input
2.  **Command Factory**: Maps commands to handler functions
3.  **Command Handlers**: Actor functions that implement each command
4.  **Transaction Management**: Handles database operations
5.  **Status Renderer**: Formats and displays cluster status

The CLI uses the LineNoise library for command history, tab completion, and line editing.

Sources: [fdbcli/fdbcli.cpp:353-469](), [fdbcli/fdbcli.cpp:766-779]()

## CLI in the System Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        CLI["fdbcli Command Line Tool"]
        Applications["Applications"]
        
        CLI --> MultiVersionAPI["MultiVersionApi"]
        Applications --> MultiVersionAPI
    end
    
    subgraph "Database Layer"
        MultiVersionAPI --> NativeAPI["NativeAPI"]
        NativeAPI --> TLogs["Transaction Logs"]
        NativeAPI --> StorageServer["Storage Servers"]
        NativeAPI --> CommitProxies["Commit Proxies"]
        NativeAPI --> GRVProxies["GRV Proxies"]
        NativeAPI --> Resolver["Resolvers"]
        NativeAPI --> Master["Master"]
    end
    
    subgraph "Coordination Layer"
        Master --> CoordinationServers["Coordination Servers"]
        CLI --> CoordinationServers
    end
```

Sources: [fdbcli/fdbcli.cpp:20-82]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/data-distributor-internals.md](design/data-distributor-internals.md)
- [design/shard-encode-location-metadata.md](design/shard-encode-location-metadata.md)
- [documentation/sphinx/source/administration.rst](documentation/sphinx/source/administration.rst)
- [documentation/sphinx/source/backups.rst](documentation/sphinx/source/backups.rst)
- [documentation/sphinx/source/building-cluster.rst](documentation/sphinx/source/building-cluster.rst)
- [documentation/sphinx/source/command-line-interface.rst](documentation/sphinx/source/command-line-interface.rst)
- [documentation/sphinx/source/configuration.rst](documentation/sphinx/source/configuration.rst)
- [documentation/sphinx/source/disk-snapshot-backup.rst](documentation/sphinx/source/disk-snapshot-backup.rst)
- [documentation/sphinx/source/time-series.rst](documentation/sphinx/source/time-series.rst)
- [documentation/sphinx/source/tls.rst](documentation/sphinx/source/tls.rst)
- [fdbbackup/backup.cpp](fdbbackup/backup.cpp)
- [fdbcli/AdvanceVersionCommand.cpp](fdbcli/AdvanceVersionCommand.cpp)
- [fdbcli/AuditStorageCommand.cpp](fdbcli/AuditStorageCommand.cpp)
- [fdbcli/BulkDumpCommand.cpp](fdbcli/BulkDumpCommand.cpp)
- [fdbcli/BulkLoadCommand.cpp](fdbcli/BulkLoadCommand.cpp)
- [fdbcli/CheckMetadataEncodingCommand.cpp](fdbcli/CheckMetadataEncodingCommand.cpp)
- [fdbcli/ConfigureCommand.cpp](fdbcli/ConfigureCommand.cpp)
- [fdbcli/DataDistributionCommand.cpp](fdbcli/DataDistributionCommand.cpp)
- [fdbcli/DebugCommands.cpp](fdbcli/DebugCommands.cpp)
- [fdbcli/ExcludeCommand.cpp](fdbcli/ExcludeCommand.cpp)
- [fdbcli/ExpensiveDataCheckCommand.cpp](fdbcli/ExpensiveDataCheckCommand.cpp)
- [fdbcli/FileConfigureCommand.cpp](fdbcli/FileConfigureCommand.cpp)
- [fdbcli/GetAuditStatusCommand.cpp](fdbcli/GetAuditStatusCommand.cpp)
- [fdbcli/LocationMetadataCommand.cpp](fdbcli/LocationMetadataCommand.cpp)
- [fdbcli/RangeConfigCommand.cpp](fdbcli/RangeConfigCommand.cpp)
- [fdbcli/SetClassCommand.cpp](fdbcli/SetClassCommand.cpp)
- [fdbcli/Util.cpp](fdbcli/Util.cpp)
- [fdbcli/fdbcli.cpp](fdbcli/fdbcli.cpp)
- [fdbcli/include/fdbcli/fdbcli.h](fdbcli/include/fdbcli/fdbcli.h)
- [fdbcli/tests/fdbcli_tests.py](fdbcli/tests/fdbcli_tests.py)
- [fdbclient/FileBackupAgent.cpp](fdbclient/FileBackupAgent.cpp)
- [fdbclient/ManagementAPI.cpp](fdbclient/ManagementAPI.cpp)
- [fdbclient/include/fdbclient/BackupAgent.h](fdbclient/include/fdbclient/BackupAgent.h)
- [fdbclient/include/fdbclient/GenericManagementAPI.h](fdbclient/include/fdbclient/GenericManagementAPI.h)
- [fdbclient/include/fdbclient/ManagementAPI.h](fdbclient/include/fdbclient/ManagementAPI.h)
- [fdbrpc/Net2FileSystem.cpp](fdbrpc/Net2FileSystem.cpp)
- [fdbrpc/include/fdbrpc/Net2FileSystem.h](fdbrpc/include/fdbrpc/Net2FileSystem.h)
- [fdbserver/fdbserver.cpp](fdbserver/fdbserver.cpp)
- [fdbserver/kvstore/FDBExecHelper.cpp](fdbserver/kvstore/FDBExecHelper.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h](fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h)
- [fdbserver/worker/include/fdbserver/worker/Worker.h](fdbserver/worker/include/fdbserver/worker/Worker.h)
- [tests/argument_parsing/test_argument_parsing.py](tests/argument_parsing/test_argument_parsing.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for FoundationDB's Command Line Interface (CLI) commands. The CLI tool (`fdbcli`) allows users to interact with, monitor, and configure FoundationDB clusters through a command-line interface. It provides commands for managing database configuration, monitoring cluster status, manipulating data, and performing administrative tasks.

For information about status output format, see [Machine-Readable Status](mr-status.md).

## Command-Line Invocation

The `fdbcli` tool can be invoked directly from a command shell. By default, it connects to the cluster specified in the default cluster file.

```
fdbcli [OPTIONS]
```

Common command-line options include:

| Option | Description |
|--------|-------------|
| `-C CONNFILE` | Specify the path to a cluster file |
| `--log` | Enable trace file logging for the CLI session |
| `--log-dir PATH` | Specify the output directory for trace files |
| `--timeout SECONDS` | Specify the timeout for the `--exec` command |
| `--exec CMDS` | Execute semicolon-separated commands and exit |
| `--no-status` | Disable the initial status check |
| `--no-hints` | Disable command-line hints |
| `--api-version VERSION` | Specify the API version to use |
| `--memory LIMIT` | Resident memory limit of the CLI (defaults to 8GiB) |
| `--build-flags` | Print build information and exit |
| `-v, --version` | Print FoundationDB CLI version information and exit |

Sources: [fdbcli/fdbcli.cpp:108-134]()

## Command Categories

FoundationDB CLI commands can be organized into several functional categories:

**Command Organization by Function**

```mermaid
graph TD
    subgraph "FDBCLI Commands"
        A["Data Operations"] --> A1["get"]
        A --> A2["getrange"]
        A --> A3["getrangekeys"]
        A --> A4["set"]
        A --> A5["clear"]
        A --> A6["clearrange"]
        A --> A7["getversion"]

        B["Transaction Management"] --> B1["begin"]
        B --> B2["commit"]
        B --> B3["reset"]
        B --> B4["rollback"]
        B --> B5["option"]

        C["Cluster Configuration"] --> C1["configure"]
        C --> C2["fileconfigure"]
        C --> C3["coordinators"]
        C --> C4["setknob"]
        C --> C5["getknob"]
        C --> C6["clearknob"]

        D["Cluster Management"] --> D1["status"]
        D --> D2["exclude"]
        D --> D3["include"]
        D --> D4["lock/unlock"]
        D --> D5["maintenance"]
        D --> D6["datadistribution"]
        D --> D7["consistencyscan"]
        D --> D8["advanceversion"]
        D --> D9["audit storage"]
        D --> D10["bulkload"]
        D --> D11["bulkdump"]
        
        E["Tenant Management"] --> E1["usetenant"]
        E --> E2["defaulttenant"]
        E --> E3["tenant"]
        
        F["Utility Commands"] --> F1["help"]
        F --> F2["writemode"]
        F --> F3["exit/quit"]
        F --> F4["sleep"]
        F --> F5["waitconnected"]
        F --> F6["waitopen"]
        F --> F7["quota"]
    end
```

Sources: [fdbcli/fdbcli.cpp:518-620]()

## Command Execution Process

When a command is entered in the CLI, it goes through the following processing pipeline:

**Command Processing Pipeline**

```mermaid
flowchart TD
    Input["Command Input"] --> Parse["parseLine()"]
    Parse --> Tokens["Extract Tokens"]
    Tokens --> Validation["CommandFactory Lookup"]
    Validation --> Execution["Execute Command Actor"]
    Execution --> Transaction["getTransaction()"]
    Transaction --> Results["Display Results"]
    
    subgraph "Command Processing"
        Parse
        Tokens
        Validation
    end
    
    subgraph "Command Execution"
        Execution
        Transaction
        Results
    end
```

The CLI uses a token-based parsing system that handles special characters and escaping. Commands are processed by actor functions that interact with the database through transactions. The `CommandFactory` system maps command names to their implementations and help documentation.

Sources: [fdbcli/fdbcli.cpp:353-469](), [fdbcli/fdbcli.cpp:766-779]()

## Data Operation Commands

### get

```
get <KEY>
```

Fetches the value of a given key from the database. Displays the value if the key exists, or "not found" if it doesn't.

Sources: [fdbcli/fdbcli.cpp:547-571]()

### getrange

```
getrange <BEGINKEY> [ENDKEY] [LIMIT]
```

Fetches key-value pairs in a range. Displays up to `LIMIT` keys and values for keys between `BEGINKEY` (inclusive) and `ENDKEY` (exclusive). If `ENDKEY` is omitted, all keys with `BEGINKEY` as a prefix are included. `LIMIT` defaults to 25.

Sources: [fdbcli/fdbcli.cpp:547-571]()

### getrangekeys

```
getrangekeys <BEGINKEY> [ENDKEY] [LIMIT]
```

Similar to `getrange` but only displays the keys, not their values.

Sources: [fdbcli/fdbcli.cpp:547-571]()

### set

```
set <KEY> <VALUE>
```

Sets a key-value pair in the database. If the key doesn't exist, it will be created.

Sources: [fdbcli/fdbcli.cpp:547-571]()

### clear

```
clear <KEY>
```

Removes a key and its associated value from the database. Succeeds even if the key doesn't exist.

Sources: [fdbcli/fdbcli.cpp:547-571]()

### clearrange

```
clearrange <BEGINKEY> <ENDKEY>
```

Removes all keys and values in the range from `BEGINKEY` (inclusive) to `ENDKEY` (exclusive).

Sources: [fdbcli/fdbcli.cpp:547-571]()

### getversion

```
getversion
```

Displays the current read version of the database or the currently running transaction.

Sources: [fdbcli/fdbcli.cpp:547-571]()

### quota

```
quota [get <tag> [reserved_throughput|total_throughput|storage] | set <tag> [reserved_throughput|total_throughput|storage] <value> | clear <tag>]
```

Gets, modifies, or clears the reserved/total throughput quota (in bytes/s) or storage quota (in bytes) for the specified tag.

Sources: [fdbcli/fdbcli.cpp:547-571]()

## Transaction Management Commands

### begin

```
begin
```

Begins a new transaction. By default, `fdbcli` operates in autocommit mode where each command is executed in its own transaction. The `begin` command allows multiple operations to be grouped into a single transaction.

Sources: [documentation/sphinx/source/command-line-interface.rst:38-44]()

### commit

```
commit [description]
```

Commits the current transaction. Any sets or clears executed after the start of the current transaction will be committed to the database. On success, displays the committed version number. If commit fails, the error is displayed and the transaction must be retried. The `description` parameter is optional and used when the transaction targets the configuration database. If no description is provided, a prompt will be shown asking for a relevant description of the configuration change.

Sources: [documentation/sphinx/source/command-line-interface.rst:59-63]()

### reset

```
reset
```

Resets the current transaction. Any sets or clears executed after the start of the active transaction will be discarded.

Sources: [documentation/sphinx/source/command-line-interface.rst:43]()

### rollback

```
rollback
```

Rolls back the current transaction. The active transaction will be discarded, including any sets or clears executed since the transaction was started.

Sources: [fdbcli/fdbcli.cpp:518-536]()

### option

```
option <STATE> <OPTION> <ARG>
```

Enables or disables transaction options. `STATE` can be "on" or "off". `OPTION` is the name of the option to set, and `ARG` is an optional parameter required by some options.

Some important options include:
- `ACCESS_SYSTEM_KEYS` - Allows reading and modifying system keys
- `CAUSAL_READ_RISKY` - Allows potentially outdated reads in case of faults
- `PRIORITY_BATCH` - Sets the transaction to low priority

Sources: [fdbcli/fdbcli.cpp:518-536](), [fdbcli/fdbcli.cpp:727-735]()

## Cluster Configuration Commands

### configure

```
configure [new|tss] [single|double|triple|three_data_hall|three_datacenter] [ssd|memory] [grv_proxies=<N>] [commit_proxies=<N>] [resolvers=<N>] [logs=<N>] [count=<TSS_COUNT>] [perpetual_storage_wiggle=<WIGGLE_SPEED>] [perpetual_storage_wiggle_locality=<<LOCALITY_KEY>:<LOCALITY_VALUE>|0>] [storage_migration_type={disabled|aggressive|gradual}] [tenant_mode={disabled|optional_experimental|required_experimental}] [encryption_at_rest_mode={disabled|domain_aware|cluster_aware}]
```

Changes the database configuration. The `new` option initializes a new database with the given configuration rather than changing the configuration of an existing one. The `tss` option configures Testing Storage Servers.

Key parameters:
- Redundancy modes: `single`, `double`, `triple`, etc.
- Storage engines: `ssd`, `memory`
- Process counts: `grv_proxies`, `commit_proxies`, etc.
- Storage migration types: `disabled`, `aggressive`, `gradual`
- Tenant modes: `disabled`, `optional_experimental`, `required_experimental`
- Encryption modes: `disabled`, `domain_aware`, `cluster_aware`

Sources: [documentation/sphinx/source/command-line-interface.rst:67-133](), [fdbclient/ManagementAPI.cpp:104-185]()

### fileconfigure

```
fileconfigure [new] <FILENAME>
```

Alternative to `configure` that uses a JSON document from a file to set the configuration. The command loads a JSON document from the provided file and changes the database configuration to match the contents of the JSON document. The `new` option initializes a new database with the given configuration.

Sources: [fdbcli/FileConfigureCommand.cpp]()

### coordinators

```
coordinators auto|<ADDRESS...> [description=<DESC>]
```

Changes the coordinator servers or cluster description. If `auto` is specified, coordinator addresses are chosen automatically to support the configured redundancy level. Otherwise, a list of IP:port pairs can be provided. The optional `description=<DESC>` parameter changes the description field in the cluster file.

Sources: [documentation/sphinx/source/configuration.rst:77-85]()

### setknob

```
setknob <KEY> <VALUE> [CONFIG_CLASS]
```

Updates a knob in the configuration database to the specified value. Will prompt for a description of the changes if not in a transaction block.

Sources: [fdbcli/fdbcli.cpp:584-593]()

### getknob

```
getknob <KEY> [CONFIG_CLASS]
```

Gets the value of a specified knob from the configuration database. `CONFIG_CLASS` is optional.

Sources: [fdbcli/fdbcli.cpp:584-593]()

### clearknob

```
clearknob <KEY> [CONFIG_CLASS]
```

Clears the value of a specified knob in the configuration database. `CONFIG_CLASS` is optional.

Sources: [fdbcli/fdbcli.cpp:584-593]()

## Cluster Management Commands

### status

```
status [minimal|details|json] [<ERROR_CODE>]
```

Displays the status of the FoundationDB cluster. The optional parameters control the detail level of the output.

- `minimal` - Shows a minimal status
- `details` - Shows detailed status information
- `json` - Displays the status in JSON format
- `<ERROR_CODE>` - Simulates an error code for testing

Sources: [fdbcli/fdbcli.cpp:659-711]()

### exclude

```
exclude [failed] [<ADDRESS...>] [locality_dcid:<excludedcid>] [locality_zoneid:<excludezoneid>] [locality_machineid:<excludemachineid>] [locality_processid:<excludeprocessid>] or any locality
```

Excludes servers from the database or marks them as failed. If no addresses are specified, displays the set of excluded and failed servers and localities.

For each IP address or IP:port pair in `<ADDRESS...>` or locality, the command adds the address/locality to the set of excluded servers and localities. It then waits until all database state has been safely moved off the specified servers.

If the `failed` keyword is specified, the address is marked as failed and added to the set of failed servers. It will not wait for the database state to move off the specified servers.

Warning: If a server is the last one in some team(s), excluding it with `failed` will lose all data in the team(s), and hence `failed` should only be set when the server(s) have permanently failed.

Sources: [documentation/sphinx/source/command-line-interface.rst:217-229](), [fdbcli/ExcludeCommand.cpp]()

### include

```
include <ADDRESS...> [locality_dcid:<excludedcid>]... 
```

Removes servers from the exclusion list, allowing them to again store data.

Sources: [fdbcli/ExcludeCommand.cpp]()

### lock/unlock

```
lock
unlock <UID>
```

Locks/unlocks the database. The `lock` command prevents further configuration changes that might cause data movement, while `unlock` removes this restriction using the provided UID.

Sources: [fdbcli/tests/fdbcli_tests.py:198-201]()

### maintenance

```
maintenance [on|off] [ZONEID] [SECONDS]
```

Enables or disables maintenance mode for a specific zone. When enabled, the system avoids moving data away from the specified zone for the specified duration.

Sources: [fdbcli/tests/fdbcli_tests.py:100-119]()

### datadistribution

```
datadistribution <on|off>
datadistribution <enable|disable> <ssfailure|rebalance|rebalance_disk|rebalance_read>
```

Enables or disables functionalities of the data distributor. The first form fully enables or disables the data distributor. The second form enables or disables specific features:

- `ssfailure` - Whether storage server failure will trigger data movement for replica repairing
- `rebalance_disk` - If enabled, data distributor will move data to ensure every storage server uses similar disk space
- `rebalance_read` - If enabled, data distributor will move data to balance read bandwidth among storage servers
- `rebalance` - Controls both rebalance_disk and rebalance_read

Sources: [documentation/sphinx/source/command-line-interface.rst:200-216](), [fdbcli/DataDistributionCommand.cpp]()

### consistencyscan

```
consistencyscan [on|off] [restart] [stats] [clearstats] [maxRate <BYTES_PER_SECOND>] [targetInterval <SECONDS>]
```

Controls a native data consistency scan role that is automatically recruited in the FDB cluster. The consistency scan reads all replicas of each shard to verify data consistency. It is useful for finding corrupt cold data by ensuring that all data is read periodically.

- `on` - Enables the scan
- `off` - Disables the scan but keeps the current cycle's progress
- `restart` - Ends the current scan cycle
- `stats` - Dumps the current round and lifetime stats
- `clearstats` - Clears all stats but leaves the configuration as is
- `maxRate <BYTES_PER_SECOND>` - Sets the maximum scan read speed
- `targetInterval <SECONDS>` - Sets the target interval for the scan

Sources: [documentation/sphinx/source/command-line-interface.rst:134-166]()

### advanceversion

```
advanceversion <VERSION>
```

Forces the cluster to recover at the specified version. If the specified version is larger than the current version of the cluster, the cluster version is advanced to the specified version via a forced recovery.

Sources: [documentation/sphinx/source/command-line-interface.rst:33-36](), [fdbcli/AdvanceVersionCommand.cpp]()

### audit storage

```
audit storage <ACTION> [options]
```

Initiates or manages an audit of storage servers. This command is used to verify the integrity and consistency of data across storage servers.

- `ACTION` can be `start`, `status`, `stop`, `get_status`, `get_progress`, `get_errors`, `get_results`, `clear_errors`, `clear_results`.
- Options include specifying `begin_key`, `end_key`, `min_replica`, `max_replica`, `timeout`, `max_retries`, `max_concurrent_requests`.

Sources: [documentation/sphinx/source/auditstorage.rst](), [fdbcli/AuditStorageCommand.cpp]()

### bulkload

```
bulkload <BACKUP_URL> [options]
```

Loads data from a backup into the database. This command is used to restore a database from a previously created backup.

- `BACKUP_URL` specifies the location of the backup data (e.g., `file:///path/to/backup`).
- Options include `restore_version`, `restore_snapshot_version`, `prefix_add`, `prefix_remove`, `restore_user_data`, `restore_system_data`.

Sources: [documentation/sphinx/source/bulkload-user.rst](), [fdbclient/FileBackupAgent.cpp:101-161](), [fdbcli/BulkLoadCommand.cpp]()

### bulkdump

```
bulkdump <BACKUP_URL> [options]
```

Dumps data from the database to a specified backup location. This command is used to create a backup of the database.

- `BACKUP_URL` specifies the destination for the backup data.
- Options include `begin_key`, `end_key`, `snapshot_version`, `tag`.

Sources: [documentation/sphinx/source/bulkdump.rst](), [fdbclient/FileBackupAgent.cpp:74-99](), [fdbcli/BulkDumpCommand.cpp]()

## Tenant Management Commands

### usetenant

```
usetenant [NAME]
```

Prints or configures the tenant used for transactions. If no name is given, prints the name of the current active tenant. Otherwise, all commands that are used to read or write keys are done inside the tenant with the specified NAME. By default, no tenant is configured and operations are performed on the raw key-space. The tenant cannot be configured while a transaction started with `begin` is open.

Sources: [fdbcli/fdbcli.cpp:608-620]()

### defaulttenant

```
defaulttenant
```

Configures transactions to not use a named tenant. All commands that are used to read or write keys will be done without a tenant and will operate on the raw key-space. This is the default behavior. The tenant cannot be configured while a transaction started with `begin` is open.

Sources: [fdbcli/fdbcli.cpp:608-620]()

### tenant

```
tenant <subcommand> [options]
```

Manages tenants in the database. Subcommands include creating, listing, and deleting tenants.

Sources: [fdbcli/fdbcli.cpp:608-620]()

## Utility Commands

### help

```
help [<TOPIC>]
```

Provides information on specific commands or topics. If `<TOPIC>` is omitted, displays a list of all commands. Special topics include:

- `escaping` - Information on escaping keys and values
- `options` - Information on available transaction options

Sources: [fdbcli/fdbcli.cpp:543-544]()

### writemode

```
writemode <on|off>
```

Enables or disables sets and clears. Setting or clearing keys from the CLI is not recommended.

Sources: [fdbcli/fdbcli.cpp:604-607]()

### exit/quit

```
exit
quit
```

Exits the CLI.

Sources: [fdbcli/fdbcli.cpp:543-544]()

### sleep

```
sleep <SECONDS>
```

Pauses execution for a period of time.

Sources: [fdbcli/fdbcli.cpp:543-544]()

### waitconnected

```
waitconnected
```

Waits until the client is connected to the cluster.

Sources: [fdbcli/fdbcli.cpp:543-544]()

### waitopen

```
waitopen
```

Waits until the database is open.

Sources: [fdbcli/fdbcli.cpp:543-544]()

## Special Key Handling

FoundationDB CLI uses a special syntax for handling keys and values, especially when they contain spaces or special characters:

**Key and Value Escaping Methods**

```mermaid
flowchart TD
    subgraph "Key/Value Escaping"
        A["Space Character"] --> A1["Use quotes: \"key with space\""]
        A --> A2["Use backslash: key\ with\ space"]
        A --> A3["Use hex: key\x20with\x20space"]
        
        B["Special Characters"] --> B1["Use backslash: \"quoted\\\"text\""]
        B --> B2["Use hex: \x0A\x00\x00\x00 for binary values"]
        
        C["Binary Data"] --> C1["Use hex encoding: \xHH for each byte"]
        C --> C2["Example: \x0a\x00\x00\x00 for 32-bit integer 10"]
    end
```

When parsing commands, `fdbcli` considers a space to delimit individual tokens. To include a space in a single value, you may either:
- Enclose the token in quotation marks (`"`)
- Prefix the space with a backslash (`\`)
- Encode the space as a hex character (`\x20`)

To include a literal quotation mark in a token, precede it with a backslash (`\"`).

To express a binary value, encode each byte as a two-digit hex value, preceded by `\x` (e.g., `\x20` for a space character, or `\x0a\x00\x00\x00` for a 32-bit, little-endian representation of the integer 10).

All keys and values are displayed by `fdbcli` with non-printable characters and spaces encoded as two-digit hex bytes.

Sources: [documentation/sphinx/source/command-line-interface.rst:295-305](), [fdbcli/Util.cpp]()

## Transaction Options

The CLI supports various transaction options that can be set using the `option` command. These options modify the behavior of transactions, such as allowing access to system keys or changing the transaction priority.

**Transaction Option System**

```mermaid
flowchart TD
    subgraph "FdbOptions Class"
        A["option command"] --> B["setOption()"]
        B --> C["transactionOptions"]
        C --> D["apply() to transaction"]
    end
    
    subgraph "Transaction Options"
        E["ACCESS_SYSTEM_KEYS"] --> F["Allows system key access"]
        G["CAUSAL_READ_RISKY"] --> H["Allows outdated reads"]
        I["PRIORITY_BATCH"] --> J["Sets low priority"]
        K["NEXT_WRITE_NO_WRITE_CONFLICT_RANGE"] --> L["Disables conflict detection"]
    end
    
    C --> E
    C --> G
    C --> I
    C --> K
```

Key transaction options include:

| Option | Description |
|--------|-------------|
| `ACCESS_SYSTEM_KEYS` | Allows reading and modifying system keys (those that start with the byte `0xFF`) |
| `CAUSAL_READ_RISKY` | In the event of a fault or partition, the read version returned may not be the last committed version, potentially causing you to read outdated data |
| `CAUSAL_WRITE_RISKY` | The transaction, if not self-conflicting, may be committed a second time after commit succeeds, in the event of a fault |
| `PRIORITY_BATCH` | Specifies that this transaction should be treated as low priority and that default priority transactions should be processed first |
| `INITIALIZE_NEW_DATABASE` | This is a write-only transaction which sets the initial configuration |
| `NEXT_WRITE_NO_WRITE_CONFLICT_RANGE` | The next write performed on this transaction will not generate a write conflict range |

Sources: [documentation/sphinx/source/command-line-interface.rst:312-325](), [fdbcli/fdbcli.cpp:156-240]()

## CLI Implementation Structure

The CLI tool's implementation revolves around a set of core classes and actors that process commands and interact with the database:

```mermaid
classDiagram
    class CommandFactory {
        +commands() Map~string,CommandHelp~
        +hiddenCommands() Set~string~
        +completionGenerators() Map
        +hintGenerators() Map
    }
    
    class CommandHelp {
        +string usage
        +string short_desc
        +string long_desc
    }
    
    class FdbOptions {
        +setOption(tr, optionStr, enabled, arg, intrans)
        +apply(tr)
        +hasAnyOptionsEnabled()
        +print()
    }
    
    CommandFactory --> CommandHelp : creates
    CommandFactory --> "CommandActor" : registers
    "CommandActor" --> FdbOptions : uses
    "CommandActor" --> "Database" : interacts with
```

Sources: [fdbcli/fdbcli.cpp:157-332](), [fdbcli/include/fdbcli/fdbcli.h:54-102]()

The command processing system uses a combination of:
1. Command registration via the `CommandFactory` class
2. Command help information stored in `CommandHelp` structs
3. Command execution via actor functions
4. Transaction options managed by the `FdbOptions` class

This architecture allows for flexible command processing and easy addition of new commands to the CLI.

---

# Page: Status and Metrics

# Status and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/administration.rst](documentation/sphinx/source/administration.rst)
- [documentation/sphinx/source/backups.rst](documentation/sphinx/source/backups.rst)
- [documentation/sphinx/source/building-cluster.rst](documentation/sphinx/source/building-cluster.rst)
- [documentation/sphinx/source/command-line-interface.rst](documentation/sphinx/source/command-line-interface.rst)
- [documentation/sphinx/source/configuration.rst](documentation/sphinx/source/configuration.rst)
- [documentation/sphinx/source/disk-snapshot-backup.rst](documentation/sphinx/source/disk-snapshot-backup.rst)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [documentation/sphinx/source/time-series.rst](documentation/sphinx/source/time-series.rst)
- [documentation/sphinx/source/tls.rst](documentation/sphinx/source/tls.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/StorageServerInterface.cpp](fdbclient/StorageServerInterface.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbrpc/LoadBalance.actor.cpp](fdbrpc/LoadBalance.actor.cpp)
- [fdbrpc/Net2FileSystem.cpp](fdbrpc/Net2FileSystem.cpp)
- [fdbrpc/include/fdbrpc/DDSketch.h](fdbrpc/include/fdbrpc/DDSketch.h)
- [fdbrpc/include/fdbrpc/LoadBalance.actor.h](fdbrpc/include/fdbrpc/LoadBalance.actor.h)
- [fdbrpc/include/fdbrpc/Net2FileSystem.h](fdbrpc/include/fdbrpc/Net2FileSystem.h)
- [fdbrpc/include/fdbrpc/Stats.h](fdbrpc/include/fdbrpc/Stats.h)
- [fdbrpc/include/fdbrpc/TSSComparison.h](fdbrpc/include/fdbrpc/TSSComparison.h)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)
- [fdbserver/fdbserver.cpp](fdbserver/fdbserver.cpp)
- [fdbserver/kvstore/FDBExecHelper.cpp](fdbserver/kvstore/FDBExecHelper.cpp)
- [fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h](fdbserver/kvstore/include/fdbserver/kvstore/FDBExecHelper.h)
- [fdbserver/worker/include/fdbserver/worker/Worker.h](fdbserver/worker/include/fdbserver/worker/Worker.h)
- [flow/TDMetric.cpp](flow/TDMetric.cpp)
- [flow/include/flow/OTELMetrics.h](flow/include/flow/OTELMetrics.h)

</details>



This document describes how to retrieve and interpret status information and metrics from a FoundationDB cluster. Status information provides critical insights into the operational state, performance metrics, and configuration details of the cluster. It is essential for monitoring, troubleshooting, and performance analysis.

For information about specific performance metrics interpretation, see [Performance Tuning](#7.2).

## Overview of Status Mechanism

FoundationDB provides a comprehensive status reporting system that collects and aggregates information from all components of a cluster. This information is accessible in both human-readable and machine-readable formats.

```mermaid
flowchart TD
    Client["Client Application"]
    FDBCLI["fdbcli CLI"]
    StatusKey["Special Key: \xFF\xFF/status/json"]
    StatusClient["StatusClient"]
    StatusActor["Status.actor.cpp"]
    JsonSchema["JSONSchemas::statusSchema"]
    
    Client -->|"Reads"| StatusKey
    FDBCLI -->|"status command"| StatusClient
    StatusClient -->|"Calls"| StatusActor
    StatusActor -->|"Formats according to"| JsonSchema
    StatusActor -->|"Writes to"| StatusKey
```

**Diagram: Status Data Flow**

Sources:
- [fdbclient/Schemas.cpp:24-32]()
- [fdbclient/StatusClient.h]()
- [fdbserver/Status.actor.cpp:110-176]()

## Accessing Status Information

There are three primary ways to access status information:

1.  **Using fdbcli**: The `status` command in the FoundationDB command-line interface displays human-readable status information.
    ```
    fdbcli> status
    ```
    For machine-readable JSON format:
    ```
    fdbcli> status json
    ```
    
    You can also specify a detail level:
    ```
    fdbcli> status details
    ```

2.  **From command shell**: You can execute the status command directly:
    ```
    fdbcli --exec "status json"
    ```

3.  **Programmatically**: Any client can read the special key `\xFF\xFF/status/json` to retrieve the status in JSON format. For example, in a transaction:
    ```cpp
    tr->get("\xff\xff/status/json"_sr)
    ```

The status command is implemented in the CLI through the `statusCommandActor` function, which uses the `StatusClient` class to fetch and format status information.

Sources:
- [documentation/sphinx/source/mr-status.rst:19-27]()
- [fdbclient/StatusClient.h]()

## Status Data Structure

The status information is organized hierarchically with the following main sections, as defined in the `JSONSchemas::statusSchema` in Schemas.cpp:

```mermaid
flowchart TD
    StatusJSON["Status JSON"]
    Cluster["cluster"]
    Clients["clients"]
    Messages["messages"]
    
    StatusJSON -->|"Contains"| Cluster
    StatusJSON -->|"Contains"| Clients
    StatusJSON -->|"Contains"| Messages
    
    Cluster -->|"Contains"| Processes["processes (map by address)"]
    Cluster -->|"Contains"| Logs["logs"]
    Cluster -->|"Contains"| QoS["qos"]
    Cluster -->|"Contains"| Recovery["recovery_state"]
    Cluster -->|"Contains"| FaultTolerance["fault_tolerance"]
    Cluster -->|"Contains"| StorageWiggler["storage_wiggler"]
    Cluster -->|"Contains"| LatencyProbe["latency_probe"]
    Cluster -->|"Contains"| ConsistencyScan["consistency_scan"]
    
    Processes -->|"Contains"| ProcessInfo["Per-process info"]
    ProcessInfo -->|"Contains"| Roles["roles (array)"]
    ProcessInfo -->|"Contains"| Memory["memory"]
    ProcessInfo -->|"Contains"| CPU["cpu"]
    ProcessInfo -->|"Contains"| Network["network"]
    ProcessInfo -->|"Contains"| Disk["disk"]
    
    Roles -->|"Contains"| RoleInfo["Per-role info"]
    RoleInfo -->|"Contains"| RoleType["role (master/storage/etc)"]
    RoleInfo -->|"Contains"| Metrics["performance metrics"]
    RoleInfo -->|"Contains"| LatencyStats["latency statistics"]
```

**Diagram: Status JSON Structure**

The schema is formally defined in `JSONSchemas::statusSchema` and includes detailed specifications for each field, including data types and possible values.

Sources:
- [fdbclient/Schemas.cpp:24-570]()
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc:5-140]()

## Key Components and Metrics

### Cluster Status

The cluster section provides information about the overall state of the database cluster, including:

-   **Recovery State**: Current recovery phase (e.g., `fully_recovered`, `recovery_transaction`)
-   **Database Availability**: Whether the database is accepting transactions (`database_available` field)
-   **Fault Tolerance**: Maximum number of failures the cluster can tolerate
    -   `max_zone_failures_without_losing_availability`
    -   `max_zone_failures_without_losing_data`
-   **Data Distribution**: Information about how data is distributed across storage servers
-   **Configuration**: Current database configuration settings
-   **Database Lock State**: Whether the database is locked (`database_lock_state` field)
-   **Storage Wiggler**: Status of the perpetual storage wiggler, including `state`, `last_round_start_datetime`, `finished_round`, etc.
-   **Consistency Scan**: Configuration and current/lifetime statistics for the consistency scan.

The recovery state is defined by the `RecoveryStatus` enum, with possible values including:
-   `reading_coordinated_state`
-   `locking_coordinated_state`
-   `recovery_transaction`
-   `fully_recovered`
-   And several other intermediate states

Sources:
- [fdbclient/Schemas.cpp:26-65]()
- [fdbclient/Schemas.cpp:27-64]()
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc:5-38]()
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc:40-83]()

### Process Information

For each process in the cluster, status includes:

-   **Address and ID**: Network address and unique identifier
-   **Role**: Process roles (storage, transaction, proxy, etc.)
-   **Resource Usage**: 
    -   Memory: `available_bytes`, `limit_bytes`, `used_bytes`, `rss_bytes`
    -   CPU: `usage_cores`
    -   Disk: `free_bytes`, `total_bytes`, `busy` (0.0-1.0)
    -   Network: `megabits_sent`, `megabits_received`
-   **Version**: Software version
-   **Uptime**: Time since process start (`uptime_seconds`)
-   **Error Messages**: Any error conditions
-   **Locality**: Datacenter, zone, and other locality information
-   **Excluded**: Whether the process is excluded from the cluster

The process information is collected by the `machineStatusFetcher` function, which aggregates metrics from all worker processes.

Sources:
- [fdbclient/Schemas.cpp:89-410]()
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc:89-179]()

### Storage Server Metrics

Storage servers report detailed metrics through the `addRole` method in the `RolesInfo` class. Key metrics include:

| Metric | Description | Field Type |
|--------|-------------|------------|
| `stored_bytes` | Total bytes stored | Integer |
| `kvstore_used_bytes` | Storage engine space used | Integer |
| `kvstore_available_bytes` | Storage engine space available | Integer |
| `kvstore_free_bytes` | Storage engine space free | Integer |
| `kvstore_total_bytes` | Storage engine total space | Integer |
| `input_bytes` | Bytes received | StatusCounter (hz, counter, roughness) |
| `durable_bytes` | Bytes made durable | StatusCounter (hz, counter, roughness) |
| `data_version` | Current data version | Integer |
| `durable_version` | Version durably stored | Integer |
| `data_lag` | Version lag from tlog | Object (versions, seconds) |
| `durability_lag` | Version lag for durability | Object (versions, seconds) |
| `query_queue_max` | Maximum query queue size | Integer |
| `total_queries` | Query statistics | StatusCounter |
| `finished_queries` | Completed query statistics | StatusCounter |
| `mutations` | Mutation statistics | StatusCounter |
| `bytes_queried` | Bytes queried statistics | StatusCounter |

Storage servers also report detailed latency statistics for read operations, including percentile breakdowns (min, max, median, mean, p25, p90, p95, p99, p99.9) and latency bands.

For RocksDB storage engine, additional metrics are reported:
-   `block_cache_hits`
-   `block_cache_misses`
-   `pending_compaction_bytes`
-   `memtable_bytes`
-   `block_cache_usage`
-   `throttled_commits`
-   `write_stall_microseconds`

Sources:
- [fdbclient/Schemas.cpp:101-172]()
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc:119-179]()

### Transaction Log Metrics

Transaction logs (tlogs) provide metrics through the `addRole` method specialized for TLogInterface. Key metrics include:

| Metric | Description | Field Type |
|--------|-------------|------------|
| `kvstore_used_bytes` | Storage engine space used | Integer |
| `kvstore_free_bytes` | Storage engine space free | Integer |
| `kvstore_available_bytes` | Storage engine space available | Integer |
| `kvstore_total_bytes` | Storage engine total space | Integer |
| `queue_disk_used_bytes` | Queue disk space used | Integer |
| `queue_disk_free_bytes` | Queue disk space free | Integer |
| `queue_disk_available_bytes` | Queue disk space available | Integer |
| `queue_disk_total_bytes` | Queue disk total space | Integer |
| `input_bytes` | Bytes received | StatusCounter |
| `durable_bytes` | Bytes made durable | StatusCounter |
| `data_version` | Current version | Integer |

Sources:
- [fdbclient/Schemas.cpp:121-124]()
- [fdbclient/Schemas.cpp:103-120]()

### Proxy Metrics

FoundationDB has two types of proxies, each with specialized metrics:

#### Commit Proxy Metrics
Commit proxies handle transaction commits and provide these key metrics through the `addRole` method specialized for CommitProxyInterface:

| Metric | Description |
|--------|-------------|
| `commit_latency_statistics` | Detailed statistics about commit latency |
| `commit_latency_bands` | Distribution of commits across latency bands |
| `commit_batching_window_size` | Statistics about commit batch sizes |

#### GRV Proxy Metrics
GRV (Get Read Version) proxies handle read version requests and provide these metrics:

| Metric | Description |
|--------|-------------|
| `grv_latency_statistics` | Latency statistics by priority (default, batch) |
| `grv_latency_bands` | Distribution of GRV requests across latency bands |

Both proxy types report detailed percentile breakdowns (min, max, median, mean, p25, p90, p95, p99, p99.9) for their respective operations.

Sources:
- [fdbclient/Schemas.cpp:247-308]()

### QoS Metrics

The Quality of Service (QoS) section provides information about performance limiters and is populated by the `getQosJSON` function:

| Metric | Description |
|--------|-------------|
| `performance_limited_by` | Component limiting overall performance |
| `batch_performance_limited_by` | Component limiting batch performance |
| `transactions_per_second_limit` | Current TPS limit |
| `batch_transactions_per_second_limit` | Current batch TPS limit |
| `released_transactions_per_second` | Actual TPS being processed |
| `batch_released_transactions_per_second` | Actual batch TPS being processed |
| `throttled_tags` | Information about throttled transaction tags |
| `limiting_queue_bytes_storage_server` | Queue bytes on the limiting storage server |
| `worst_queue_bytes_storage_server` | Queue bytes on the worst storage server |
| `limiting_data_lag_storage_server` | Data lag on the limiting storage server |
| `worst_data_lag_storage_server` | Data lag on the worst storage server |

The `performance_limited_by` field contains a `name` that indicates what is limiting performance, with possible values defined in the `limitReasonName` array, including:
-   `workload`
-   `storage_server_write_queue_size`
-   `storage_server_write_bandwidth_mvcc`
-   `log_server_mvcc_write_bandwidth`
-   And several others

Sources:
- [fdbclient/Schemas.cpp:441-507]()

## Latency Metrics

FoundationDB tracks detailed latency statistics for various operations through the `addLatencyStatistics` and `addLatencyBandInfo` methods in the `RolesInfo` class:

```mermaid
flowchart TD
    LatencyStats["Latency Statistics"]
    ReadLatency["Read Latency (Storage Server)"]
    CommitLatency["Commit Latency (Commit Proxy)"]
    GRVLatency["GRV Latency (GRV Proxy)"]
    
    LatencyStats --> ReadLatency
    LatencyStats --> CommitLatency
    LatencyStats --> GRVLatency
    
    ReadLatency --> ReadStats["Statistics Object
    count: Number of samples
    min: Minimum latency
    max: Maximum latency
    median: Median latency
    mean: Average latency
    p25: 25th percentile
    p90: 90th percentile
    p95: 95th percentile
    p99: 99th percentile
    p99.9: 99.9th percentile"]
    
    CommitLatency --> CommitStats["Statistics Object (same structure)"]
    GRVLatency --> GRVStats["Statistics Object by Priority
    default: Default priority stats
    batch: Batch priority stats"]
    
    ReadLatency --> ReadBands["Latency Bands
    Map of upper bound to count
    e.g., {0.01: 27, 0.1: 18, 1: 1}"]
    CommitLatency --> CommitBands["Latency Bands (same structure)"]
    GRVLatency --> GRVBands["Latency Bands (same structure)"]
```

**Diagram: Latency Metrics Structure**

The latency bands represent the distribution of operations across different latency ranges. For example, in the bands `{0.01: 27, 0.1: 18, 1: 1}`, there are:
-   27 operations with latency < 0.01 seconds
-   18 operations with latency between 0.01 and 0.1 seconds
-   1 operation with latency between 0.1 and 1 second

The cluster-wide latency probe also reports overall latency metrics:
-   `read_seconds`: Read operation latency
-   `commit_seconds`: Commit operation latency
-   `transaction_start_seconds`: Transaction start latency
-   `immediate_priority_transaction_start_seconds`: Immediate priority transaction start latency
-   `batch_priority_transaction_start_seconds`: Batch priority transaction start latency

Sources:
- [fdbclient/Schemas.cpp:234-316]()
- [fdbclient/Schemas.cpp:540-545]()

## Status Collection Process

The status information is generated by a collaborative process across the cluster, primarily implemented in the `Status.actor.cpp` file:

```mermaid
flowchart TD
    StatusRequest["StatusClient::statusFetcher"]
    ClusterController["Cluster Controller"]
    WorkerEvents["latestEventOnWorkers()"]
    ProcessMetrics["Process Metrics (TraceEvents)"]
    RoleStatus["Role-Specific Status"]
    StatusAggregation["processStatusFetcher()"]
    JsonBuilder["JsonBuilderObject"]
    StatusResponse["Status JSON Response"]
    
    StatusRequest -->|"Initiates request"| ClusterController
    ClusterController -->|"Coordinates"| WorkerEvents
    WorkerEvents -->|"Collects"| ProcessMetrics
    ProcessMetrics -->|"Extracts"| RoleStatus
    ProcessMetrics -->|"Feeds into"| StatusAggregation
    RoleStatus -->|"Feeds into"| StatusAggregation
    StatusAggregation -->|"Builds"| JsonBuilder
    JsonBuilder -->|"Formats"| StatusResponse
```

**Diagram: Status Collection Process**

The status collection process in detail:

1.  A status request is initiated through `StatusClient::statusFetcher`.
2.  The function `latestEventOnWorkers` collects TraceEvents from all workers.
3.  Process metrics are extracted from these events using `machineStatusFetcher`.
4.  Role-specific metrics are collected based on the role of each process:
    -   Storage servers: `addRole` for StorageServerStatusInfo
    -   Transaction logs: `addRole` for TLogInterface
    -   Commit proxies: `addRole` for CommitProxyInterface
    -   GRV proxies: `addRole` for GrvProxyInterface
5.  All metrics are aggregated by `processStatusFetcher` into a JsonBuilderObject.
6.  The JSON is formatted according to the schema defined in `JSONSchemas::statusSchema`.
7.  The formatted status is returned to the requester.

The `incomplete_reasons` set tracks any issues encountered during status collection, which are reported in the final status output.

Sources:
- [fdbclient/Schemas.cpp:24-570]()

## Usage for Monitoring and Troubleshooting

The status information is particularly useful for:

1.  **Cluster Health Monitoring**: Check if the database is available and fully recovered.
2.  **Performance Bottleneck Identification**: Determine what's limiting performance.
3.  **Resource Usage Analysis**: Monitor memory, disk, and CPU utilization.
4.  **Latency Tracking**: Identify sources of high latency.
5.  **Error Detection**: Find processes with error conditions.

The most common troubleshooting patterns include:
-   Checking recovery state if the cluster isn't accepting transactions.
-   Examining process errors when cluster state is degraded.
-   Analyzing latency statistics when performance is poor.
-   Reviewing resource usage when capacity planning.

Sources:
- [documentation/sphinx/source/administration.rst:109-128]()

## Versioning Considerations

The JSON format of the machine-readable status is not considered part of the stable API and may change across versions. When using the machine-readable status:

-   Be prepared to handle format changes across versions.
-   New fields may be added to report new categories of data.
-   Fields may be removed if they become obsolete.
-   Field semantics won't change; if the meaning of data changes, the field will be renamed.

Sources:
- [documentation/sphinx/source/mr-status.rst:28-39]()

---

# Page: Multi-tenancy and Metacluster

# Multi-tenancy and Metacluster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/api-general.rst](documentation/sphinx/source/api-general.rst)
- [documentation/sphinx/source/api-reference.rst](documentation/sphinx/source/api-reference.rst)
- [documentation/sphinx/source/api-version-upgrade-guide.rst](documentation/sphinx/source/api-version-upgrade-guide.rst)
- [documentation/sphinx/source/getting-started-linux.rst](documentation/sphinx/source/getting-started-linux.rst)
- [documentation/sphinx/source/getting-started-mac.rst](documentation/sphinx/source/getting-started-mac.rst)
- [documentation/sphinx/source/special-keys.rst](documentation/sphinx/source/special-keys.rst)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)

</details>



This page provides a high-level overview of FoundationDB's multi-tenancy and metacluster features. Multi-tenancy allows a single physical database to be securely partitioned into isolated tenant subspaces, while metacluster enables the management of multiple physical clusters as a single logical unit.

For detailed information on tenant creation, keyspace prefixing, and tenant-aware transactions, see [Tenant Management](#9.1).
For an in-depth explanation of the management cluster, data clusters, and tenant group distribution, see [Metacluster Architecture](#9.2).

## Multi-tenancy Overview

FoundationDB's multi-tenancy system partitions the keyspace to provide logical isolation between different tenants' data. Each tenant is assigned a unique prefix that is automatically prepended to all keys in transactions performed under that tenant's context. This ensures that applications operating within a tenant context only interact with their own data.

## Tenant Key Prefixing Architecture

```mermaid
flowchart TD
    subgraph "Logical View"
        T1["Tenant 1"]
        T2["Tenant 2"]
        T3["Tenant 3"]
    end
    
    subgraph "Physical Storage"
        KS["FDB Keyspace"]
        subgraph "Tenant Prefixes"
            P1["Prefix 1 (8 bytes)"]
            P2["Prefix 2 (8 bytes)"]
            P3["Prefix 3 (8 bytes)"]
        end
    end
    
    T1 --> P1
    T2 --> P2 
    T3 --> P3
    
    P1 -.-> KS
    P2 -.-> KS
    P3 -.-> KS
```

Sources:
- [fdbclient/include/fdbclient/Tenant.h:32-55]()
- [fdbclient/Tenant.cpp:32-55]()

### Tenant Data Model

Each tenant in FoundationDB is assigned:

1.  A unique 64-bit tenant ID.
2.  An 8-byte prefix derived from the tenant ID.
3.  A human-readable name.
4.  Optional metadata such as tenant group assignment.

When a client operates within a tenant context, the tenant prefix is automatically prepended to all keys, creating logical isolation without requiring application code changes. For more details, see [Tenant Management](#9.1).

## Tenant Data Model

```mermaid
classDiagram
    direction LR
    class TenantMapEntry {
        int64_t id
        Key prefix
        TenantName tenantName
        TenantLockState lockState
        Optional~UID~ tenantLockId
        Optional~TenantGroupName~ tenantGroup
        int64_t configurationSequenceNum
        +setId(int64_t id)
        +configure(StringRef param, Value value)
        +toJson()
        +matchesConfiguration(TenantMapEntry)
    }
    
    class TenantGroupEntry {
        +toJson()
    }
    
    class MetaclusterTenantMapEntry {
        TenantState tenantState
        ClusterName assignedCluster
        +fromTenantMapEntry(TenantMapEntry)
    }
    
    TenantMapEntry <|-- MetaclusterTenantMapEntry
    TenantMapEntry "many" --> "0..1" TenantGroupEntry : "grouped in"
```

Sources:
- [fdbclient/include/fdbclient/Tenant.h:77-118]()
- [fdbclient/Tenant.cpp:114-152]()
- [fdbclient/include/metacluster/Metacluster.h]()

## Metacluster Architecture

A metacluster consists of a management cluster and one or more data clusters. The management cluster stores metadata about tenants and orchestrates operations across data clusters, while data clusters store the actual tenant data. This architecture allows for scaling and managing a large number of tenants across multiple physical FoundationDB clusters. For more details, see [Metacluster Architecture](#9.2).

## Metacluster Architecture Overview

```mermaid
flowchart TD
    MC["Management Cluster"]
    subgraph "Data Clusters"
        DC1["Data Cluster A"]
        DC2["Data Cluster B"]
        DC3["Data Cluster C"]
    end
    
    subgraph "Management Functions"
        MD["MetaclusterMetadata"]
        TM["TenantManagement"]
        RA["ResourceAllocation"]
    end
    
    MC --> MD
    MC --> TM
    MC --> RA
    
    TM --> DC1
    TM --> DC2
    TM --> DC3
    
    subgraph "Tenant Data"
        T1["Tenant 1"]
        T2["Tenant 2"]
        T3["Tenant 3"]
        T4["Tenant 4"]
        T5["Tenant 5"]
    end
    
    DC1 --> T1
    DC1 --> T2
    DC2 --> T3
    DC3 --> T4
    DC3 --> T5
```

Sources:
- [fdbclient/include/metacluster/Metacluster.h]()
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:46-92]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:40-54]()

### Key Components

1.  **Management Cluster**: Stores metadata about the metacluster, including tenant information and assignments.
2.  **Data Clusters**: Store the actual tenant data and maintain local metadata about the tenants they host.
3.  **Tenant Groups**: Allow for logical grouping of tenants, ensuring related tenants are placed on the same data cluster.

## Tenant Identifiers and Prefixes

Each tenant in FoundationDB is identified by:

1.  **Tenant Name**: A human-readable identifier.
2.  **Tenant ID**: A 64-bit identifier that determines the tenant's key prefix.
3.  **Tenant Prefix**: An 8-byte prefix derived from the tenant ID.

In a metacluster setup, the tenant ID contains a prefix (first 16 bits) that identifies the metacluster, allowing for tenant ID reuse across different metaclusters.

## Tenant ID and Key Structure

```mermaid
graph LR
    subgraph "Tenant ID Structure"
        direction TB
        idspace["Tenant ID (64 bits)"]
        prefix["Metacluster Prefix<br>(16 bits)"]
        tenantID["Tenant-specific ID<br>(48 bits)"]
        
        idspace --- prefix
        idspace --- tenantID
    end
    
    subgraph "Key Structure"
        direction TB
        key["Complete Key"]
        tenantPrefix["Tenant Prefix<br>(8 bytes)"]
        userKey["User Key"]
        
        key --- tenantPrefix
        key --- userKey
    end
    
    idspace --> tenantPrefix
```

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:43-54]()
- [fdbclient/Tenant.cpp:32-55]()
- [fdbclient/include/fdbclient/Tenant.h:32-55]()

## Key Concepts

### Tenant Isolation

Tenants provide logical isolation through key prefixing. Each tenant's data is stored under a unique 8-byte prefix derived from its tenant ID. This ensures that:

1.  Tenants cannot access each other's data.
2.  Tenant data is contiguous within the keyspace.
3.  Operations within a tenant are isolated from other tenants.

### Tenant Groups

Tenant groups allow related tenants to be placed on the same data cluster within a metacluster. This is useful for:

1.  Ensuring data locality for related tenants.
2.  Managing capacity across data clusters.
3.  Allocating resources to groups of related tenants.

### Tenant Management System

The tenant management system is responsible for:

1.  **Creating and deleting tenants**: Allocating tenant IDs and maintaining metadata.
2.  **Tenant configuration**: Managing tenant settings and group membership.
3.  **Tenant assignment**: Placing tenants on appropriate data clusters in a metacluster.
4.  **Capacity management**: Ensuring clusters don't exceed their tenant limits.

## Tenant Management System Architecture

```mermaid
flowchart TD
    subgraph "API Layer"
        direction TB
        TenantAPI["TenantAPI"]
        MetaclusterAPI["MetaclusterAPI"]
        SpecialKeys["TenantSpecialKeys"]
    end
    
    subgraph "Metadata Layer"
        direction TB
        TMeta["TenantMetadata"]
        MMeta["MetaclusterMetadata"]
    end
    
    subgraph "Storage Layer"
        direction TB
        tnmap["tenantMap()"]
        tnidx["tenantNameIndex()"]
        tngrp["tenantGroupMap()"]
        tncount["tenantCount()"]
        mcreg["metaclusterRegistration()"]
        dcmeta["dataClusterMetadata()"]
    end
    
    TenantAPI --> TMeta
    MetaclusterAPI --> MMeta
    MetaclusterAPI --> TenantAPI
    SpecialKeys --> TenantAPI
    
    TMeta --> tnmap
    TMeta --> tnidx
    TMeta --> tngrp
    TMeta --> tncount
    
    MMeta --> mcreg
    MMeta --> dcmeta
```

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:40-185]()
- [fdbclient/include/fdbclient/Tenant.h:200-240]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:39-68]()
- [fdbclient/include/metacluster/Metacluster.h]()

## Managing Tenants

For detailed information on tenant management operations, see [Tenant Management](#9.1).

### Tenant Creation

Creating a tenant involves:

1.  Allocating a unique tenant ID.
2.  Creating a tenant entry in the tenant map.
3.  For metaclusters, assigning the tenant to a data cluster.
4.  Setting up any tenant group relationships.

## Tenant Creation Flow

```mermaid
sequenceDiagram
    participant Client
    participant TenantAPI["TenantAPI"]
    participant MetaDB["Management DB (metacluster)"]
    participant DataDB["Data Cluster DB"]
    
    alt Standalone Mode
        Client->>TenantAPI: createTenant(name, config)
        TenantAPI->>TenantAPI: getNextTenantId()
        TenantAPI->>TenantAPI: createTenantTransaction()
        Note over TenantAPI: Set tenant map entry<br>Set tenant name index<br>Update tenant count
        TenantAPI-->>Client: TenantMapEntry
    else Metacluster Mode
        Client->>MetaDB: createTenant(name, config)
        MetaDB->>MetaDB: Select target cluster
        Note over MetaDB: Based on tenant group<br>and cluster capacity
        MetaDB->>MetaDB: Reserve tenant ID
        MetaDB->>DataDB: Register tenant
        DataDB->>DataDB: createTenantTransaction()
        DataDB-->>MetaDB: Success
        MetaDB->>MetaDB: Mark tenant READY
        MetaDB-->>Client: Success
    end
```

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:267-324]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:107-171]()
- [fdbserver/workloads/TenantManagementWorkload.actor.cpp:353-410]()

### Tenant Configuration

Tenants can be configured with:

1.  **Tenant Groups**: For logical grouping and co-location.
2.  **Lock State**: For managing access control (unlocked, read-only, locked).
3.  **In a metacluster**: Assignment to specific data clusters.

```
Transaction flow for configuring a tenant:
1. Retrieve current tenant entry
2. Apply configuration changes
3. Update tenant map with new configuration
4. Update tenant group mappings if necessary
```

Sources:
- [fdbclient/Tenant.cpp:148-162]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:484-487]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:177-196]()

### Tenant Deletion

Deleting a tenant:
1.  Verifies the tenant is empty (contains no data).
2.  Removes tenant mappings from the metadata.
3.  Creates a tombstone record to prevent ID reuse.
4.  In metaclusters, updates both management and data clusters.

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:384-437]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:215-240]()

## Metacluster Management

For detailed information on metacluster management operations, see [Metacluster Architecture](#9.2).

### Creating a Metacluster

Creating a metacluster involves:

1.  Setting a unique tenant ID prefix for the metacluster.
2.  Configuring the management cluster.
3.  Setting up metacluster metadata.

```
Metacluster creation process:
1. Verify cluster is not already part of a metacluster
2. Ensure the tenant mode is appropriately set
3. Set up metacluster registration entry
4. Initialize the tenant ID prefix
```

Sources:
- [fdbclient/metacluster/Metacluster.actor.cpp]()
- [fdbcli/MetaclusterCommands.actor.cpp:111-136]()

### Managing Data Clusters

In a metacluster, operations include:

1.  **Registering data clusters**: Adding clusters to the metacluster.
2.  **Configuring clusters**: Setting capacity limits and tenant assignment policies.
3.  **Removing clusters**: Detaching clusters from the metacluster.
4.  **Restoring clusters**: Bringing back clusters after failure.

## Metacluster Management Operations

```mermaid
sequenceDiagram
    participant Admin
    participant MgmtAPI["MetaclusterAPI"]
    participant MgmtDB["Management Cluster"]
    participant DataDB["Data Cluster"]
    
    alt Register Cluster
        Admin->>MgmtAPI: registerCluster(name, connStr, config)
        MgmtAPI->>MgmtDB: Create DataClusterEntry
        Note over MgmtDB: Store capacity settings<br>Set autoTenantAssignment
        MgmtAPI->>DataDB: Set MetaclusterRegistrationEntry
        Note over DataDB: Set clusterType=METACLUSTER_DATA
        MgmtAPI-->>Admin: Success
    else Remove Cluster
        Admin->>MgmtAPI: removeCluster(name, force)
        MgmtAPI->>MgmtDB: Check cluster is empty (if !force)
        MgmtAPI->>MgmtDB: Remove cluster metadata
        MgmtAPI->>DataDB: Remove metacluster registration
        Note over DataDB: Clear MetaclusterRegistrationEntry
        MgmtAPI-->>Admin: Success
    else Configure Cluster
        Admin->>MgmtAPI: configureCluster(name, config)
        MgmtAPI->>MgmtDB: Update DataClusterEntry
        Note over MgmtDB: Update capacity<br>Update autoTenantAssignment
        MgmtAPI-->>Admin: Success
    end
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:394-585]()
- [fdbclient/metacluster/Metacluster.actor.cpp]()
- [fdbcli/MetaclusterCommands.actor.cpp:152-230]()

### Tenant Assignment and Management

In a metacluster, the management cluster handles:

1.  **Tenant placement**: Deciding which data cluster receives a tenant.
2.  **Tenant capacity management**: Ensuring clusters don't exceed tenant limits.
3.  **Tenant group co-location**: Keeping related tenants together.
4.  **Cross-cluster operations**: Managing tenants across multiple clusters.

When creating a tenant in a metacluster:

```
1. Management cluster selects a target data cluster
   - Based on tenant group (tenants in same group go to same cluster)
   - Based on capacity and assignment policy
2. Management cluster creates tenant metadata
3. Management cluster registers tenant with data cluster
4. Data cluster creates local tenant entry
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:52-92]()
- [fdbcli/TenantCommands.actor.cpp:217-227]()

## Multi-Tenancy Implementation Details

### Tenant State Storage

Tenant metadata is stored in special system keys with the following structure:

| Metadata Type | Method | Prefix | Purpose |
|---------------|--------|--------|---------|
| Tenant Map | `tenantMap()` | `\xff/tenant/map/` | Maps tenant IDs to tenant entries |
| Tenant Name Index | `tenantNameIndex()` | `\xff/tenant/nameIndex/` | Maps tenant names to IDs |
| Last Tenant ID | `lastTenantId()` | `\xff/tenant/lastId` | Tracks last used tenant ID |
| Tenant Count | `tenantCount()` | `\xff/tenant/count` | Tracks total tenant count |
| Tenant Group Map | `tenantGroupMap()` | `\xff/tenant/tenantGroup/map/` | Maps tenant groups to their entries |
| Tenant Group Index | `tenantGroupTenantIndex()` | `\xff/tenant/tenantGroup/tenantIndex/` | Maps groups to their tenants |
| Tenant Tombstones | `tenantTombstones()` | `\xff/tenant/tombstones/` | Tracks deleted tenant IDs |
| Tombstone Cleanup | `tombstoneCleanupData()` | `\xff/tenant/tombstoneCleanup` | Manages tombstone lifecycle |
| Tenant ID Prefix | `tenantIdPrefix()` | `\xff/tenant/idPrefix` | Stores metacluster tenant prefix |
| Last Modification | `lastTenantModification()` | `\xff/tenant/lastModification` | Tracks last tenant change |

Sources:
- [fdbclient/include/fdbclient/Tenant.h:200-245]()
- [fdbclient/Tenant.cpp:197-210]()

### Tenant ID Allocation

Tenant IDs are 64-bit integers with:
- High 16 bits: Metacluster tenant prefix (0-32767)
- Low 48 bits: Tenant-specific ID

This structure allows:
1.  Different metaclusters to reuse the same tenant-specific IDs.
2.  Up to 2^48 unique tenants per metacluster.
3.  Up to 2^16 different metaclusters.

Sources:
- [fdbclient/include/fdbclient/TenantManagement.actor.h:43-54]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:130-153]()

### Tenant Data Isolation

For each tenant:

1.  A unique 8-byte prefix is derived from the tenant ID.
2.  All keys in transactions are prefixed with this value.
3.  Range reads and writes are clamped to the tenant's prefix.

This ensures cross-tenant isolation without application changes.

Sources:
- [fdbclient/Tenant.cpp:32-55]()

## Metacluster State Management

A metacluster maintains the following state:

1.  **Metacluster Registration**: Identifies a cluster as either management or data.
2.  **Data Cluster Metadata**: Information about registered data clusters.
3.  **Tenant Metadata**: Tenant to data cluster mappings and configuration.
4.  **Tenant Group Metadata**: Group definitions and tenant-to-group mappings.

```
Metacluster Registration Entry:
- Cluster Type (management/data)
- Cluster ID
- Metacluster ID
- Tenant ID Prefix
- Protocol Version
```

```
Data Cluster Metadata:
- Connection string
- Capacity configuration
- Auto-tenant assignment settings
- Current allocation status
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:165-205]()
- [fdbclient/metacluster/MetaclusterConsistency.actor.cpp]()

## Tenant and Metacluster Operations

### Tenant CRUD Operations

The tenant management API provides operations for:

| Operation | Function | Description | Implementation |
|-----------|----------|-------------|----------------|
| Create Tenant | `createTenant()` | Creates a new tenant with optional configuration | [fdbclient/include/fdbclient/TenantManagement.actor.h:267-324]() |
| Get Tenant | `getTenant()`, `tryGetTenant()` | Retrieves tenant metadata | [fdbclient/include/fdbclient/TenantManagement.actor.h:64-98]() |
| Configure Tenant | `configureTenant()` | Updates tenant configuration | [fdbclient/include/fdbclient/TenantManagement.actor.h:484-487]() |
| Delete Tenant | `deleteTenant()` | Removes a tenant (must be empty) | [fdbclient/include/fdbclient/TenantManagement.actor.h:384-437]() |
| List Tenants | `listTenants()` | Lists tenants with optional filtering | [fdbclient/TenantManagement.actor.cpp]() |
| Rename Tenant | `renameTenant()` | Changes a tenant's name | [fdbclient/TenantManagement.actor.cpp]() |
| Lock/Unlock Tenant | `lockTenant()`, `unlockTenant()` | Controls tenant write access | [fdbclient/TenantManagement.actor.cpp]() |

Sources:
- [fdbcli/TenantCommands.actor.cpp:177-309]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:262-479]()
- [fdbclient/include/fdbclient/TenantSpecialKeys.actor.h:107-240]()

### Metacluster Operations

The metacluster API provides operations for:

| Operation | Function | Description | Implementation |
|-----------|----------|-------------|----------------|
| Create Metacluster | `createMetacluster()` | Converts a cluster to a management cluster | [fdbclient/metacluster/Metacluster.actor.cpp]() |
| Decommission | `decommissionMetacluster()` | Removes metacluster configuration | [fdbclient/metacluster/Metacluster.actor.cpp]() |
| Register Cluster | `registerCluster()` | Adds a data cluster to the metacluster | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:394-498]() |
| Remove Cluster | `removeCluster()` | Removes a data cluster | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:502-585]() |
| Configure Cluster | `configureCluster()` | Updates cluster configuration | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:245-354]() |
| List Clusters | `listClusters()` | Lists data clusters | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:178-215]() |
| Get Cluster | `getCluster()` | Gets a specific data cluster's metadata | [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:217-243]() |
| Restore Cluster | `restoreCluster()` | Reattaches a data cluster after failure | [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:234-354]() |

Sources:
- [fdbcli/MetaclusterCommands.actor.cpp:111-336]()
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:81-585]()
- [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:207-354]()

## Resource Management and Capacity Limits

### Tenant Limits

FoundationDB enforces limits on:

1.  **Total tenant count**: Configurable limit to prevent exhausting tenant IDs.
2.  **Tenant groups per cluster**: Allows controlling tenant density.
3.  **Tenant data size**: Quotas for tenant storage (implementation varies).

```
When creating tenants, the system checks:
1. If tenant count < MAX_TENANTS_PER_CLUSTER
2. In metaclusters, if target cluster has capacity for:
   - The tenant itself
   - The tenant group (if specified and not already allocated)
```

Sources:
- [fdbserver/workloads/TenantCapacityLimits.actor.cpp:107-175]()
- [fdbclient/include/fdbclient/TenantManagement.actor.h:230-243]()

### Metacluster Resource Management

For metaclusters, the management cluster maintains:

1.  **Capacity tracking**: Monitors tenant and tenant group allocations per cluster.
2.  **Auto-tenant assignment**: Can be enabled/disabled per cluster.
3.  **Tenant placement**: Algorithms for distributing tenants across clusters.

```
Tenant assignment algorithm:
1. If tenant is part of a group, place with the group
2. If tenant specifies a target cluster, use it if capacity allows
3. Otherwise, select a cluster with available capacity
4. Mark capacity as allocated in the cluster metadata
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:71-92]()
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:245-354]()

## Error Handling and Recovery

### Tenant Operation Failures

FoundationDB handles various failure modes:

| Error | Cause | Handling |
|-------|-------|----------|
| `tenant_already_exists` | Duplicate tenant name | Creation fails |
| `tenant_not_found` | Tenant does not exist | Read/delete fails |
| `tenant_not_empty` | Tenant contains data | Deletion fails |
| `cluster_no_capacity` | Tenant limit reached | Creation fails |
| `invalid_tenant_name` | Name starts with "\xff" | Creation fails |
| `invalid_metacluster_operation` | Operation not valid for cluster type | Operation fails |

### Metacluster Recovery

For metacluster recovery scenarios:

1.  **Data cluster recovery**: Restore operations to reattach data clusters.
2.  **Tenant consistency checking**: Validation of tenant metadata across clusters.
3.  **Force operations**: Override safety checks during recovery.

```
Recovery scenarios:
1. Temporary management cluster loss: Recreate and restore
2. Data cluster loss: Remove or restore from backup
3. Data cluster network partition: Reconnect when available
```

Sources:
- [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:207-354]()
- [fdbcli/MetaclusterCommands.actor.cpp:232-336]()

## Command Line Interface and Tools

### Managing Tenants via CLI

The `fdbcli` tool provides commands for tenant management:

```
# Create a tenant
tenant create <name> [tenant_group=<GROUP_NAME>] [assigned_cluster=<CLUSTER_NAME>] [ignore_capacity_limit]

# Get tenant information
tenant get <name> [JSON]
tenant getId <id> [JSON]

# List tenants
tenant list [BEGIN] [END] [limit=<LIMIT>] [offset=<OFFSET>] [state=<STATE1>,<STATE2>,...] [tenant_group=<GROUP>] [JSON]

# Configure a tenant
tenant configure <name> [unset] tenant_group=<GROUP_NAME> [ignore_capacity_limit]
tenant configure <name> assigned_cluster=<CLUSTER_NAME> [ignore_capacity_limit]
tenant configure <name> tenant_state=ready

# Delete a tenant
tenant delete <name>
tenant deleteId <id>

# Rename a tenant
tenant rename <old_name> <new_name>
```

Sources:
- [fdbcli/TenantCommands.actor.cpp:177-309]()
- [fdbcli/TenantCommands.actor.cpp:353-457]()
- [fdbcli/TenantCommands.actor.cpp:694-1000]()

### Managing Metaclusters via CLI

The `fdbcli` tool provides commands for metacluster management:

```
# Create a metacluster
metacluster create_experimental <NAME> <TENANT_ID_PREFIX>

# Decommission a metacluster
metacluster decommission

# Register a data cluster
metacluster register <NAME> connection_string=<CONNECTION_STRING>
    [max_tenant_groups=<NUM_GROUPS> | auto_tenant_assignment=<enabled|disabled>] ...

# Remove a data cluster
metacluster remove [FORCE] <NAME>

# Configure a data cluster
metacluster configure <NAME> [max_tenant_groups=<NUM_GROUPS>] [connection_string=<CONNECTION_STRING>]
    [auto_tenant_assignment=<enabled|disabled>]

# List clusters in a metacluster
metacluster list_clusters [BEGIN] [END] [LIMIT]

# Get cluster information
metacluster get_cluster <NAME>

# Restore a data cluster
metacluster restore <NAME> [dryrun] connection_string=<CONNECTION_STRING>
    <restore_known_data_cluster|repopulate_from_data_cluster> [force_join|force_reuse_tenant_id_prefix]
```

Sources:
- [fdbcli/MetaclusterCommands.actor.cpp:111-210]()
- [fdbcli/MetaclusterCommands.actor.cpp:232-336]()
- [fdbcli/tests/metacluster_fdbcli_tests.py:74-146]()

## Conclusion

The multi-tenancy and metacluster features in FoundationDB provide powerful capabilities for:

1.  **Logical isolation**: Securely partitioning data between tenants.
2.  **Resource management**: Controlling tenant capacity and placement.
3.  **Multi-cluster management**: Operating multiple physical clusters as one logical unit.
4.  **Operational simplicity**: Unified management interface for tenants across clusters.

These features enable FoundationDB to serve as a robust foundation for multi-tenant applications and services that require strong isolation with shared infrastructure.

---

# Page: Tenant Management

# Tenant Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/CMakeLists.txt](bindings/c/CMakeLists.txt)
- [bindings/c/test/apitester/TesterApiWorkload.cpp](bindings/c/test/apitester/TesterApiWorkload.cpp)
- [bindings/c/test/apitester/TesterApiWorkload.h](bindings/c/test/apitester/TesterApiWorkload.h)
- [bindings/c/test/apitester/TesterCancelTransactionWorkload.cpp](bindings/c/test/apitester/TesterCancelTransactionWorkload.cpp)
- [bindings/c/test/apitester/TesterCorrectnessWorkload.cpp](bindings/c/test/apitester/TesterCorrectnessWorkload.cpp)
- [bindings/c/test/apitester/TesterOptions.h](bindings/c/test/apitester/TesterOptions.h)
- [bindings/c/test/apitester/TesterScheduler.cpp](bindings/c/test/apitester/TesterScheduler.cpp)
- [bindings/c/test/apitester/TesterScheduler.h](bindings/c/test/apitester/TesterScheduler.h)
- [bindings/c/test/apitester/TesterTestSpec.cpp](bindings/c/test/apitester/TesterTestSpec.cpp)
- [bindings/c/test/apitester/TesterTestSpec.h](bindings/c/test/apitester/TesterTestSpec.h)
- [bindings/c/test/apitester/TesterTransactionExecutor.cpp](bindings/c/test/apitester/TesterTransactionExecutor.cpp)
- [bindings/c/test/apitester/TesterTransactionExecutor.h](bindings/c/test/apitester/TesterTransactionExecutor.h)
- [bindings/c/test/apitester/TesterWorkload.cpp](bindings/c/test/apitester/TesterWorkload.cpp)
- [bindings/c/test/apitester/TesterWorkload.h](bindings/c/test/apitester/TesterWorkload.h)
- [bindings/c/test/apitester/fdb_c_api_tester.cpp](bindings/c/test/apitester/fdb_c_api_tester.cpp)
- [bindings/c/test/apitester/run_c_api_tests.py](bindings/c/test/apitester/run_c_api_tests.py)
- [bindings/c/test/fdb_c_shim_tests.py](bindings/c/test/fdb_c_shim_tests.py)
- [contrib/ctest_to_joshua.py](contrib/ctest_to_joshua.py)
- [documentation/sphinx/source/api-general.rst](documentation/sphinx/source/api-general.rst)
- [documentation/sphinx/source/api-reference.rst](documentation/sphinx/source/api-reference.rst)
- [documentation/sphinx/source/api-version-upgrade-guide.rst](documentation/sphinx/source/api-version-upgrade-guide.rst)
- [documentation/sphinx/source/getting-started-linux.rst](documentation/sphinx/source/getting-started-linux.rst)
- [documentation/sphinx/source/getting-started-mac.rst](documentation/sphinx/source/getting-started-mac.rst)
- [documentation/sphinx/source/special-keys.rst](documentation/sphinx/source/special-keys.rst)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)

</details>



This document explains the tenant management system in FoundationDB, which enables multi-tenancy within a single cluster or metacluster. Tenant management provides data isolation between different applications or users through key prefix isolation. For information about the broader metacluster architecture that builds on tenant management, see [Metacluster Architecture](#9.2).

## Overview

Tenant management in FoundationDB allows multiple applications or users to securely share a single cluster with strong isolation guarantees. Each tenant is assigned a unique 8-byte prefix that gets automatically prepended to all keys when accessing data through that tenant context. This enforces isolation at the storage engine level, preventing tenants from accessing each other's data.

```mermaid
graph TB
    Client["Application"] -->|"use tenant context"| FDB["FoundationDB"]
    subgraph "Tenant Isolation"
        Tenant1["Tenant A<br/>Prefix: 0x0000000000000001"] 
        Tenant2["Tenant B<br/>Prefix: 0x0000000000000002"]
        
        TenantAData1["key1 (stored as 0x0000000000000001key1)"]
        TenantAData2["key2 (stored as 0x0000000000000001key2)"]
        
        TenantBData1["key1 (stored as 0x0000000000000002key1)"]
        TenantBData2["key2 (stored as 0x0000000000000002key2)"]
        
        Tenant1 -->|"contains"| TenantAData1
        Tenant1 -->|"contains"| TenantAData2
        
        Tenant2 -->|"contains"| TenantBData1
        Tenant2 -->|"contains"| TenantBData2
    end
    
    FDB -->|"manages"| Tenant1
    FDB -->|"manages"| Tenant2
```

Sources: [fdbclient/include/fdbclient/SystemData.h:85-102](), [fdbclient/SystemData.cpp:30-36]()

## Core Concepts

### Tenant

A tenant is the basic unit of isolation in FoundationDB's multi-tenant model:

- **Tenant ID**: Unique 64-bit identifier assigned to each tenant.
- **Tenant Name**: Human-readable identifier for the tenant.
- **Tenant Prefix**: 8-byte key prefix derived from the tenant ID.
- **Tenant Group** (optional): Logical grouping of related tenants.

### Tenant Group

A tenant group is a logical collection of related tenants. In metaclusters, all tenants in the same group must be assigned to the same data cluster.

### Tenant Lock State

Tenants can be in different lock states:

| State | Description |
|-------|-------------|
| `UNLOCKED` | Normal operations allowed. |
| `READ_ONLY` | Only read operations permitted. |
| `LOCKED` | No operations allowed. |

## Tenant Data Structures

The tenant management system is built on several key data structures and metadata ranges stored in the system keyspace (prefixed by `\xff`).

```mermaid
classDiagram
    class TenantMapEntry {
        +int64_t id
        +Key prefix
        +TenantName tenantName
        +TenantLockState tenantLockState
        +Optional~UID~ tenantLockId
        +Optional~TenantGroupName~ tenantGroup
        +int64_t configurationSequenceNum
    }
    
    class TenantMetadata {
        +static tenantMap()
        +static tenantNameIndex() 
        +static lastTenantId()
        +static tenantCount()
        +static tenantTombstones()
        +static tenantGroupTenantIndex()
        +static tenantGroupMap()
    }
    
    class SystemKeys {
        +KeyRef systemKeysPrefix = "\xff"
        +KeyRangeRef normalKeys
        +KeyRangeRef systemKeys
        +KeyRangeRef specialKeys = "\xff\xff"
    }
    
    TenantMetadata --> TenantMapEntry : "manages"
```

### Tenant Metadata Storage

Tenant information is stored in system keys. The following table summarizes key metadata components used for tenant tracking:

| Metadata Type | Purpose |
|---------------|---------|
| `tenantMap` | Maps tenant IDs to tenant entries. |
| `tenantNameIndex` | Maps tenant names to tenant IDs. |
| `lastTenantId` | Tracks the last used tenant ID for generation. |
| `tenantCount` | Total number of tenants in the cluster. |
| `tenantTombstones` | Stores recently deleted tenant IDs to prevent reuse. |
| `tenantGroupMap` | Maps tenant group names to group entries. |

Sources: [fdbclient/include/fdbclient/SystemData.h:85-102](), [fdbclient/SystemData.cpp:30-36]()

## Tenant Management APIs

FoundationDB provides multiple APIs for tenant management, including high-level retryable management APIs and low-level transaction-based operations.

```mermaid
graph TD
    Client["Client Application"] -->|"manage tenants"| APIs
    
    subgraph "APIs"
        Management["Management Database API"]
        Transaction["Transaction API"]
        SpecialKeys["Special Key Space API"]
    end
    
    subgraph "Code Entities"
        TenantAPI["TenantAPI (fdbclient)"]
        SpecialKeySpace["SpecialKeySpace (fdbclient)"]
        FdbApi["fdb_c (C API)"]
    end
    
    Management --> TenantAPI
    Transaction --> TenantAPI
    SpecialKeys --> SpecialKeySpace
    APIs --> FdbApi
```

Sources: [bindings/c/CMakeLists.txt:1-5](), [bindings/c/test/apitester/TesterTransactionExecutor.cpp:95-98]()

## Tenant Lifecycle Operations

### Creating a Tenant

Creating a tenant involves generating a unique ID, deriving a prefix, and updating the system metadata.

```mermaid
sequenceDiagram
    participant Client
    participant API as "TenantAPI"
    participant TR as "Transaction"
    
    Client->>API: createTenant(name)
    API->>TR: begin transaction
    API->>TR: getNextTenantId()
    API->>TR: checkCapacity()
    API->>TR: set tenantMap[id] = entry
    API->>TR: set tenantNameIndex[name] = id
    API->>TR: commit()
    TR-->>Client: success
```

### Deleting a Tenant

Deleting a tenant requires verifying that the tenant contains no data before removing metadata.

```mermaid
sequenceDiagram
    participant Client
    participant API as "TenantAPI"
    participant TR as "Transaction"
    
    Client->>API: deleteTenant(name)
    API->>TR: begin transaction
    API->>TR: get tenantId from nameIndex
    API->>TR: checkRangeEmpty(tenantPrefix)
    alt is empty
        API->>TR: erase tenantMap[id]
        API->>TR: erase tenantNameIndex[name]
        API->>TR: add to tenantTombstones
        API->>TR: commit()
    else not empty
        TR-->>Client: tenant_not_empty error
    end
```

Sources: [bindings/c/test/apitester/TesterCorrectnessWorkload.cpp:44-57](), [bindings/c/test/apitester/TesterApiWorkload.cpp:220-231]()

## Tenant Authentication and Security

Tenants enforce isolation through key prefixing. When an application connects using a tenant context, the `Database` or `Transaction` object is configured with the tenant's 8-byte prefix.

1. **Prefixing**: All keys in the transaction are automatically prefixed with the 8-byte tenant ID.
2. **Key Range**: The `normalKeys` range for a tenant is restricted to `[prefix, prefix + \xff\xff\xff\xff\xff\xff\xff\xff]`.
3. **Special Keys**: Access to the `\xff\xff` special keyspace is generally handled separately and is not prefixed by the tenant ID.

```mermaid
graph LR
    App["Application"] -->|"key: 'data'"| Context["Tenant Context (ID: 5)"]
    Context -->|"transformed key: \x00\x00\x00\x00\x00\x00\x00\x05data"| Storage["Storage Server"]
```

Sources: [fdbclient/SystemData.cpp:30-36](), [fdbclient/include/fdbclient/SystemData.h:85-92]()

### Tenant ID to Prefix Conversion

Tenant IDs are converted to prefixes by taking the big-endian representation of the 64-bit ID. This ensures that the prefixes are lexicographically ordered the same way as the IDs.

## Tenant Capacity Management

FoundationDB enforces limits on the total number of tenants allowed in a cluster to ensure metadata performance.

- **MAX_TENANTS_PER_CLUSTER**: A knob-defined limit (typically 100,000 to 1,000,000 depending on configuration).
- **Tombstone Cleanup**: Deleted tenant IDs are stored in `tenantTombstones` and cleaned up after a retention period to prevent immediate ID reuse.

## Special Key Space Integration

Tenants can be managed and inspected via the special key space (`\xff\xff/`).

- `\xff\xff/management/tenant/`: Prefix for tenant management operations.
- `\xff\xff/transaction/`: Information about the current transaction, including its tenant context.

Sources: [documentation/sphinx/source/special-keys.rst:7-35]()

## Command Line Interface

The `fdbcli` tool provides a `tenant` command group for managing tenants:

| Command | Description |
|---------|-------------|
| `tenant create <NAME>` | Creates a new tenant. |
| `tenant delete <NAME>` | Deletes an empty tenant. |
| `tenant list` | Lists all tenants in the cluster. |
| `tenant get <NAME>` | Retrieves details for a specific tenant. |
| `tenant configure <NAME> <OPT>=<VAL>` | Updates tenant configuration (e.g., lock state). |

## Implementation Notes

### Key Prefixing Logic

The client-side `Transaction` implementation handles the transparent prefixing of keys. When a tenant is set on a transaction, the `Transaction` object prepends the tenant prefix to every `KeyRef` before sending it to the proxies or storage servers.

### Conflict Detection

Conflict ranges are also prefixed. This ensures that transactions from different tenants never conflict with each other, as their write and read ranges are isolated by their respective prefixes.

Sources: [documentation/sphinx/source/special-keys.rst:78-81](), [bindings/c/test/apitester/TesterTransactionExecutor.cpp:159-166]()

---

# Page: Metacluster Architecture

# Metacluster Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)

</details>



## Purpose and Scope

This document describes the architecture of metaclusters in FoundationDB, focusing on their structure, components, and how they interact. A metacluster enables multiple FoundationDB clusters to be managed together, with tenants distributed across them while maintaining centralized control. This allows for scaling beyond the limits of a single cluster, better isolation, and geographic distribution of tenant data.

For information about tenant management within a single cluster, see [Tenant Management](9.1).

## System Overview

The metacluster architecture is built around two main components: a management cluster and one or more data clusters. The management cluster stores metadata and coordinates operations, while data clusters store actual tenant data.

Metacluster High-Level Architecture
```mermaid
graph TD
    subgraph "Metacluster"
        MC["Management Cluster"] --> DCR["metacluster::metadata::dataClusters()"]
        MC --> TMETA["metacluster::metadata::tenantMetadata()"]
        MC --> MCFG["metacluster::metadata::metaclusterRegistration()"]
        
        MC --- DC1["Data Cluster 1"]
        MC --- DC2["Data Cluster 2"]
        MC --- DC3["Data Cluster 3"]
        
        DC1 --> T1["Tenant A (id: prefix<<48 | seqNum)"]
        DC1 --> T2["Tenant B (id: prefix<<48 | seqNum)"]
        DC2 --> T3["Tenant C (id: prefix<<48 | seqNum)"]
        DC2 --> T4["Tenant D (id: prefix<<48 | seqNum)"]
        DC3 --> T5["Tenant E (id: prefix<<48 | seqNum)"]
        DC3 --> T6["Tenant F (id: prefix<<48 | seqNum)"]
        
        T1 --> TG1["TenantGroupEntry X"]
        T2 --> TG1
        T3 --> TG2["TenantGroupEntry Y"]
        T4 --> TG2
    end
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:108-118]()
- [fdbserver/workloads/TenantManagementWorkload.actor.cpp:47-50]()

## Management Cluster

The management cluster is a standard FoundationDB cluster configured as a metacluster management coordinator. It serves as the control plane for the entire metacluster and is responsible for:

1. Storing metadata about all data clusters (connection strings, capacities)
2. Managing tenants across all data clusters
3. Tracking tenant-to-cluster assignments
4. Enforcing capacity limits and constraints
5. Coordinating operations that span multiple clusters

### Metacluster Registration

When a cluster is converted to a metacluster management cluster, it stores a `MetaclusterRegistrationEntry` containing:

- A metacluster name
- A tenant ID prefix (value between 0-32767)
- Metacluster version information

The tenant ID prefix is particularly important as it forms the high 16 bits of all tenant IDs within this metacluster, ensuring uniqueness across different metaclusters.

Management Cluster Metadata Structure
```mermaid
graph TD
    subgraph "Management Cluster Metadata"
        MR["metacluster::metadata::metaclusterRegistration()"] --> NAME["name: ClusterName"]
        MR --> PREFIX["tenantIdPrefix: int64_t (0-32767)"]
        MR --> VERSION["version: MetaclusterVersion"]
        MR --> TYPE["clusterType: METACLUSTER_MANAGEMENT"]
        
        DCR["metacluster::metadata::dataClusters()"] --> DC1["DataClusterMetadata 1"]
        DCR --> DC2["DataClusterMetadata 2"]
        
        DC1 --> CS1["connectionString: ClusterConnectionString"]
        DC1 --> ENTRY1["entry: DataClusterEntry"]
        
        ENTRY1 --> CAP1["capacity: numTenantGroups"]
        ENTRY1 --> ALLOC1["allocated: numTenantGroups"]
        ENTRY1 --> AUTO1["autoTenantAssignment: ENABLED/DISABLED"]
        
        TMAP["metacluster::metadata::tenantMetadata().tenantMap"] --> TID1["id → MetaclusterTenantMapEntry"]
        TMAP --> TID2["id → MetaclusterTenantMapEntry"]
        
        TINDEX["metacluster::metadata::tenantMetadata().tenantNameIndex"] --> TNAME1["name → id"]
        TINDEX --> TNAME2["name → id"]
        
        TGROUP["metacluster::metadata::tenantMetadata().tenantGroupMap"] --> TG1["name → TenantGroupEntry"]
        TGROUP --> TG2["name → TenantGroupEntry"]
    end
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:75-95]()

## Data Clusters

Data clusters are standard FoundationDB clusters that have been registered with a management cluster. Each data cluster:

1. Stores its own portion of tenant data
2. Contains local tenant metadata
3. Enforces tenant isolation boundaries
4. Has capacity limits for tenant groups

When a data cluster is registered with a metacluster, it receives a metacluster registration entry marking it as part of the metacluster and specifying its role as a data cluster.

Data Cluster Structure
```mermaid
graph TD
    subgraph "Data Cluster"
        MCREG["metacluster::metadata::metaclusterRegistration()"] --> TYPE["clusterType: METACLUSTER_DATA"]
        MCREG --> MCNAME["name: ClusterName"]
        MCREG --> VERSION["version: MetaclusterVersion"]
        
        TMAP["TenantMetadata::tenantMap()"] --> T1["id → TenantMapEntry 1"]
        TMAP --> T2["id → TenantMapEntry 2"]
        
        T1 --> PREFIX1["prefix: TenantAPI::idToPrefix(id)"]
        T1 --> ID1["id: int64_t"]
        T1 --> NAME1["tenantName: TenantName"]
        T1 --> GROUP1["tenantGroup: Optional<TenantGroupName>"]
        T1 --> LOCK1["tenantLockState: TenantAPI::TenantLockState"]
        
        TINDEX["TenantMetadata::tenantNameIndex()"] --> TNAME1["name → id"]
        TINDEX --> TNAME2["name → id"]
        
        TGMAP["TenantMetadata::tenantGroupMap()"] --> TG1["name → TenantGroupEntry"]
        
        TOMB["TenantMetadata::tenantTombstones()"] --> TOMBID["deleted tenant ids"]
    end
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:185-221]()

## Tenant Identity and Structure

### Tenant ID Mechanism

Tenant IDs in a metacluster have a specific structure to ensure uniqueness:

Tenant ID Structure
```mermaid
graph LR
    subgraph "Tenant ID (64 bits)"
        PREFIX["Tenant ID Prefix (16 bits)"] --- SEQUENCE["Sequence Number (48 bits)"]
    end
```

- The prefix (high 16 bits) is derived from the metacluster's configured tenant ID prefix (0-32767).
- The sequence number (lower 48 bits) is assigned sequentially by the management cluster.
- The prefix is set during metacluster creation within the allowed `TENANT_ID_PREFIX_MIN_VALUE` to `TENANT_ID_PREFIX_MAX_VALUE` range.

### Tenant Key Prefixes

Each tenant ID is transformed into an 8-byte key prefix that:
- Is used to prefix all keys belonging to that tenant.
- Is deterministically derived from the tenant ID.
- Creates non-overlapping key ranges for different tenants.

Tenant ID to Key Prefix Conversion
```mermaid
graph TD
    subgraph "Tenant ID to Key Prefix"
        ID["Tenant ID (int64_t)"] -->|"TenantAPI::idToPrefix()"| SWAP["bigEndian64(id)"]
        SWAP --> PREFIX["8-byte Key Prefix"]
        PREFIX -->|"Used for"| KEYSPACE["Tenant Key Namespace"]
        
        CLIENT["Client Key: 'myKey'"] -->|"With tenant"| TKEY["Tenant Key: prefix + 'myKey'"]
    end
```

Sources:
- [fdbserver/workloads/TenantManagementWorkload.actor.cpp:419-421]()

## Tenant Groups

Tenant groups allow related tenants to be managed together:

1. All tenants in a tenant group must reside on the same data cluster.
2. Tenant groups are tracked in the management cluster metadata.
3. Each data cluster has a configured capacity for tenant groups.
4. Tenant groups help organize and co-locate related tenants.

The tenant group assignment is stored in the `TenantMapEntry` and is used during tenant creation and configuration to ensure proper placement.

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:49-67]()

## Tenant Management Operations

### Creating Tenants in a Metacluster

Tenant Creation Flow
```mermaid
sequenceDiagram
    participant Client
    participant MC as "Management Cluster"
    participant DC as "Data Cluster"
    
    Client->>MC: metacluster::createTenant(name, [group], [cluster])
    
    MC->>MC: Generate tenant ID (prefix<<48 | sequence)
    
    alt AssignClusterAutomatically::True
        MC->>MC: Select cluster with AutoTenantAssignment::ENABLED
    else AssignClusterAutomatically::False
        MC->>MC: Validate requested cluster exists
    end
    
    MC->>MC: Check capacity (numTenantGroups)
    
    MC->>MC: Create MetaclusterTenantMapEntry
    MC->>MC: Set tenantState = REGISTERING
    
    MC->>DC: TenantAPI::createTenant()
    DC->>DC: TenantAPI::createTenantTransaction()
    DC->>DC: TenantMetadata::tenantMap().set()
    DC->>DC: TenantMetadata::tenantNameIndex().set()
    DC->>DC: TenantMetadata::tenantGroupTenantIndex().insert()
    DC-->>MC: Return created tenant
    
    MC->>MC: Update tenantState = READY
    MC->>MC: Update metacluster::metadata::tenantMetadata()
    
    MC-->>Client: Return tenant information
```

The tenant creation process involves both the management cluster and the assigned data cluster. The management cluster is responsible for generating the tenant ID, selecting the appropriate data cluster, and updating the tenant metadata. The data cluster creates the local tenant entry and confirms the creation.

Sources:
- [fdbserver/workloads/TenantManagementWorkload.actor.cpp:353-409]()

### Cluster Registration

Cluster Registration Flow
```mermaid
sequenceDiagram
    participant Client
    participant MC as "Management Cluster"
    participant DC as "Data Cluster"
    
    Client->>MC: metacluster::registerCluster(name, connectionString, entry)
    
    MC->>MC: Validate cluster name (not starting with \xff)
    MC->>DC: Connect using ClusterConnectionString
    MC->>DC: Verify TenantMode compatibility
    MC->>DC: Check cluster is empty
    
    MC->>MC: Create DataClusterEntry in registry
    MC->>MC: Set capacity.numTenantGroups
    MC->>MC: Set autoTenantAssignment
    
    MC->>DC: Set MetaclusterRegistrationEntry
    MC->>DC: Set clusterType = METACLUSTER_DATA
    MC->>DC: Set tenantIdPrefix
    
    DC->>DC: Store metacluster::metadata::metaclusterRegistration()
    DC->>DC: Configure TenantMetadata
    DC-->>MC: Confirm registration
    
    MC-->>Client: Return success
```

Registering a data cluster involves adding it to the management cluster's registry and configuring it with metacluster information. The data cluster stores its metacluster registration and prepares to handle tenant data.

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:394-497]()

## Capacity Management

Each data cluster in a metacluster has configurable capacity limits:

1. **Number of tenant groups** - The primary capacity metric.
2. **Auto-tenant assignment** - Whether the cluster accepts automatic tenant placement.

The management cluster tracks allocated capacity (tenant groups used) and available capacity. When creating or configuring tenants, the system checks available capacity on the target cluster and prevents operations that would exceed limits, unless explicitly overridden with an `ignoreCapacityLimit` flag.

Metacluster Capacity Management
```mermaid
graph TD
    subgraph "Capacity Management"
        MCAP["Management Cluster"] --> CREG["metacluster::metadata::dataClusters()"]
        CREG --> DC1C["DataClusterEntry 1"]
        CREG --> DC2C["DataClusterEntry 2"]
        
        DC1C --> TGC1["capacity.numTenantGroups: 100"]
        DC1C --> TGU1["allocated.numTenantGroups: 30"]
        DC1C --> AUTO1["autoTenantAssignment: ENABLED"]
        
        DC2C --> TGC2["capacity.numTenantGroups: 50"]
        DC2C --> TGU2["allocated.numTenantGroups: 45"]
        DC2C --> AUTO2["autoTenantAssignment: DISABLED"]
        
        CREATE["metacluster::createTenant()"] --> CHECK["Check capacity"]
        CHECK -->|"Available"| ALLOW["Allow Creation"]
        CHECK -->|"Exceeded"| DENY["throw cluster_no_capacity"]
        CHECK -->|"IgnoreCapacityLimit::True"| OVERRIDE["Override Capacity Check"]
    end
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:404-408]()

## Restoration and Recovery

Metaclusters support various restoration scenarios:

1. **Restoring a known data cluster**:
   - Restore a data cluster from backup.
   - Re-register it with the management cluster.
   - Resolve any conflicts between management and data cluster.

2. **Repopulating from a data cluster**:
   - Rebuild a lost management cluster from data clusters.
   - Extract metacluster metadata from data cluster information.

```mermaid
sequenceDiagram
    participant MC as "Management Cluster"
    participant BDC as "Backed Up Data Cluster"
    participant RDC as "Restored Data Cluster"
    
    Note over BDC: Cluster fails
    
    BDC->>RDC: Restore from backup
    
    Note over MC,RDC: Restore known data cluster
    
    MC->>RDC: Attempt to restore cluster
    RDC->>MC: Provide tenant metadata
    MC->>MC: Compare with existing metadata
    MC->>MC: Identify and resolve conflicts
    MC->>RDC: Update cluster registration
    RDC->>RDC: Update local configuration
    MC->>MC: Update tenant assignments
```

Sources:
- [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:233-261]()

## Implementation Classes

The metacluster implementation comprises several key classes and interfaces:

Key Metacluster Classes
```mermaid
graph TD
    subgraph "Key Metacluster Classes"
        MRE["MetaclusterRegistrationEntry"] --> MCNAME["name: ClusterName"]
        MRE --> MCPREFIX["tenantIdPrefix: int64_t"]
        MRE --> MCVERS["version: MetaclusterVersion"]
        MRE --> MCTYPE["clusterType: ClusterType"]
        
        DCE["DataClusterEntry"] --> DCCAP["capacity: ClusterCapacity"]
        DCE --> DCALLOC["allocated: ClusterCapacity"]
        DCE --> DCAUTO["autoTenantAssignment: AutoTenantAssignment"]
        
        DCCAP --> NUMTG["numTenantGroups: int64_t"]
        
        DCM["DataClusterMetadata"] --> DCENTRY["entry: DataClusterEntry"]
        DCM --> DCCONN["connectionString: ClusterConnectionString"]
        
        MTME["MetaclusterTenantMapEntry"] --> TME["TenantMapEntry (base class)"]
        MTME --> MTMEAC["assignedCluster: ClusterName"]
        MTME --> MTMESTATE["tenantState: TenantState"]
        
        TME --> TMEID["id: int64_t"]
        TME --> TMENAME["tenantName: TenantName"]
        TME --> TMEPREFIX["prefix: Key"]
        TME --> TMEGROUP["tenantGroup: Optional<TenantGroupName>"]
        TME --> TMELOCK["tenantLockState: TenantAPI::TenantLockState"]
    end
```

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:75-95]()

## Testing and Simulation

FoundationDB includes workloads for testing metacluster features:

1. **MetaclusterManagementWorkload** - Tests cluster registration, removal, and configuration.
2. **TenantManagementWorkload** - Tests tenant operations in metacluster context.
3. **MetaclusterRestoreWorkload** - Tests restoration and recovery scenarios.

These workloads verify the correctness and reliability of metacluster operations under various conditions.

Sources:
- [fdbserver/workloads/MetaclusterManagementWorkload.actor.cpp:1-50]()
- [fdbserver/workloads/TenantManagementWorkload.actor.cpp:1-50]()
- [fdbserver/workloads/MetaclusterRestoreWorkload.actor.cpp:1-50]()

---

# Page: Testing and Simulation

# Testing and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [fdbbackup/FileConverter.cpp](fdbbackup/FileConverter.cpp)
- [fdbclient/BackupContainerLocalDirectory.cpp](fdbclient/BackupContainerLocalDirectory.cpp)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbrpc/include/fdbrpc/simulator.h](fdbrpc/include/fdbrpc/simulator.h)
- [fdbrpc/sim2.cpp](fdbrpc/sim2.cpp)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/SimulatedCluster.cpp](fdbserver/SimulatedCluster.cpp)
- [fdbserver/consistencyscan/ConsistencyScan.cpp](fdbserver/consistencyscan/ConsistencyScan.cpp)
- [fdbserver/core/FDBSimulationPolicy.cpp](fdbserver/core/FDBSimulationPolicy.cpp)
- [fdbserver/core/QuietDatabase.cpp](fdbserver/core/QuietDatabase.cpp)
- [fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h](fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [fdbserver/workloads/SaveAndKill.cpp](fdbserver/workloads/SaveAndKill.cpp)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/config.h.cmake](flow/config.h.cmake)
- [flow/include/flow/WatchFile.h](flow/include/flow/WatchFile.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



FoundationDB's testing and simulation infrastructure plays a critical role in verifying the correctness of this distributed database system. The simulation framework allows deterministic testing of complex distributed scenarios by controlling time, network conditions, and injecting various types of failures.

The testing infrastructure consists of several key components:
- The simulation framework (`ISimulator` and its implementation)
- The test workload system
- The test runner and configuration system
- Fault injection mechanisms
- Unit testing framework

For detailed information about the underlying simulation engine, see [Simulation Framework](#10.1). For details on the execution environment, see [Test System](#10.2). For information about specific test workloads, see [Test Workloads](#10.3).

## Overview of the Simulation Framework

FoundationDB's testing approach is centered around simulation. Rather than testing with real machines and networks, FoundationDB's simulation framework creates a virtual environment where entire distributed systems run within a single process. This enables complete control over the environment, including the ability to manipulate time, inject failures, and create deterministic test scenarios.

The simulator creates a virtual network that differs from a real network in several key ways:
- All communication and disk operations can be controlled.
- Network delays can be adjusted and failures can be injected via `g_clogging` [fdbrpc/simulator.h:47]().
- Time is simulated and can be accelerated or slowed as needed.
- Random behavior is deterministic with controlled seeds via `SEED` [tests/AddFdbTest.cmake:142]().

This approach allows FoundationDB to test complex distributed system behaviors that would be nearly impossible to test reliably in a real network, such as precise timing of failures and race conditions.

### Simulation Architecture

```mermaid
flowchart TD
    classDef primary stroke-width:2
    classDef secondary stroke-width:1

    TestRunner["run_test_runner.py"] -->|"Launches"| fdbserver["fdbserver -r simulation"]
    fdbserver -->|"Creates"| SimulatedEnv["g_simulator (ISimulator)"]
    SimulatedEnv -->|"Creates"| SimCluster["SimulatedCluster"]
    SimCluster -->|"Contains"| SimMachines["SimulatedMachine"]
    SimMachines -->|"Run"| SimProcesses["ProcessInfo"]
    SimProcesses -->|"Execute"| WorkloadTests["TestWorkload"]
    
    SimCluster -->|"Controls"| VirtualNetworks["FlowTransport (simulated)"]
    SimCluster -->|"Controls"| VirtualDisks["Sim2FileSystem"]
    SimCluster -->|"Controls"| FaultInjector["simulator_should_inject_fault()"]
    SimCluster -->|"Controls"| TimeControl["now() (simulated time)"]
    
    FaultInjector -->|"Injects"| NetworkFaults["ClogMode"]
    FaultInjector -->|"Injects"| MachineCrashes["killProcess()"]
    
    class SimCluster,WorkloadTests primary
    class SimMachines,SimProcesses,FaultInjector,TimeControl secondary
```

Sources: [fdbrpc/simulator.h:98-155](), [fdbserver/SimulatedCluster.cpp:1-50](), [tests/CMakeLists.txt:40-42]()

## Components of the Simulation System

The simulation system consists of several key components that work together to create a controlled testing environment.

### ISimulator and Process Management

`ISimulator` is the interface that defines the simulation capabilities, inheriting from `INetwork` [fdbrpc/simulator.h:98-99](). The main implementation is responsible for managing `ProcessInfo` [fdbrpc/simulator.h:102]() and `MachineInfo` [fdbrpc/simulator.h:103](). The global variable `g_simulator` points to the active simulator instance.

```mermaid
classDiagram
    class ISimulator {
        +ProcessInfo* getCurrentProcess()
        +Future~Void~ onProcess(ProcessInfo*, TaskPriority)
        +ProcessInfo* newProcess(char* name, IPAddress, uint16_t port...)
        +void killProcess(ProcessInfo*, KillType)
        +void rebootProcess(ProcessInfo*, KillType)
        +void killInterface(NetworkAddress, KillType)
        +bool killMachine(Optional~Standalone~StringRef~~, KillType...)
        +bool killZone(Optional~Standalone~StringRef~~, KillType...)
        +bool killDataCenter(Optional~Standalone~StringRef~~, KillType...)
    }
    
    class ISimulationPolicy {
        +bool shouldProtectNewProcess(ProcessInfo)
        +bool isAvailable(vector~ProcessInfo*~, vector~ProcessInfo*~, vector~ProcessInfo*~)
        +bool datacenterDead(Optional~Standalone~StringRef~~, vector~ProcessInfo*~)
        +bool shouldRunVersionValidation()
        +bool hasCapability(Capability)
    }

    ISimulator <|-- sim2
    ISimulationPolicy <|-- FDBSimulationPolicy
```

Sources: [fdbrpc/simulator.h:59-96](), [fdbrpc/simulator.h:98-155]()

## The Test Framework

FoundationDB's test framework is built on top of the simulation infrastructure and provides a structured way to define and run tests.

### TestWorkload

The `TestWorkload` class is the base for all test workloads. A workload is a set of operations that simulate a specific usage pattern or test case. Workloads are executed by the `tester` role in the FoundationDB server.

| Method | Purpose |
| :--- | :--- |
| `setup` | Initialize the workload (establish database connections, create initial data). |
| `start` | Run the workload (perform operations against the database). |
| `check` | Verify the results (ensure the database is in the expected state). |
| `getMetrics` | Return performance metrics collected during the test. |

Sources: [fdbserver/tester/CMakeLists.txt:1-10](), [fdbserver/CMakeLists.txt:44-47]()

## Running Tests

Tests in FoundationDB are defined in TOML or txt configuration files. The test framework reads these files and executes the specified workloads. The build system uses `add_fdb_test` to register these with CTest [cmake/AddFdbTest.cmake:58-62]().

### Test Configuration and Execution

Test configurations specify the workloads to run, their parameters, and the simulation environment settings. The `TestRunner` script [tests/CMakeLists.txt:40]() is used to execute these tests.

```mermaid
flowchart TD
    classDef primary stroke-width:2
    classDef secondary stroke-width:1

    CTest["ctest"] -->|"Invokes"| TestRunnerPy["run_test_runner.py"]
    TestRunnerPy -->|"Launches"| fdbserver["fdbserver -r simulation"]
    
    fdbserver -->|"Initializes"| SimCluster["SimulatedCluster"]
    SimCluster -->|"Loads"| Workloads["Workload Factories"]
    
    subgraph "Failure Injection"
        Buggify["ENABLE_BUGGIFY"] -->|"Option -B"| fdbserver
        Valgrind["USE_VALGRIND_FOR_CTEST"] -->|"Option --use-valgrind"| fdbserver
    end
    
    fdbserver -->|"Runs"| WorkloadLifeCycle["setup -> start -> check"]
    
    class CTest,TestRunnerPy,fdbserver primary
    class SimCluster,Workloads,Buggify,Valgrind secondary
```

Sources: [cmake/AddFdbTest.cmake:121-147](), [tests/CMakeLists.txt:1-13]()

## Buggify (Randomized Testing)

FoundationDB uses a mechanism called "buggify" to introduce controlled randomness into the testing process. Buggify allows certain code paths to be randomly enabled or disabled during testing. This is controlled via the `ENABLE_BUGGIFY` CMake option [tests/CMakeLists.txt:4]().

When enabled, the `-B` flag is passed to the test runner [cmake/AddFdbTest.cmake:121-123](). This system helps discover edge cases by:
- Introducing random delays.
- Changing timing of operations.
- Choosing alternative code paths.

Sources: [tests/CMakeLists.txt:4](), [cmake/AddFdbTest.cmake:121-123]()

## Build System Integration

The testing infrastructure is tightly integrated with the CMake build system.

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `ENABLE_BUGGIFY` | `ON` | Enable randomized code path testing [tests/CMakeLists.txt:4](). |
| `ENABLE_SIMULATION_TESTS` | `OFF` | Enable local simulation tests [tests/CMakeLists.txt:5](). |
| `TEST_LOG_FORMAT` | `xml` | Format for trace files (xml, json) [tests/CMakeLists.txt:10](). |
| `USE_VALGRIND_FOR_CTEST` | `OFF` | Run tests under Valgrind [cmake/ConfigureCompiler.cmake:6](). |
| `USE_ASAN` | `OFF` | Enable Address Sanitizer [cmake/ConfigureCompiler.cmake:8](). |

Sources: [tests/CMakeLists.txt:1-12](), [cmake/ConfigureCompiler.cmake:1-12]()

---

# Page: Simulation Framework

# Simulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fdbbackup/FileConverter.cpp](fdbbackup/FileConverter.cpp)
- [fdbclient/BackupContainerLocalDirectory.cpp](fdbclient/BackupContainerLocalDirectory.cpp)
- [fdbrpc/bench/BenchIONet2.actor.cpp](fdbrpc/bench/BenchIONet2.actor.cpp)
- [fdbrpc/include/fdbrpc/simulator.h](fdbrpc/include/fdbrpc/simulator.h)
- [fdbrpc/sim2.cpp](fdbrpc/sim2.cpp)
- [fdbserver/SimulatedCluster.cpp](fdbserver/SimulatedCluster.cpp)
- [fdbserver/consistencyscan/ConsistencyScan.cpp](fdbserver/consistencyscan/ConsistencyScan.cpp)
- [fdbserver/core/FDBSimulationPolicy.cpp](fdbserver/core/FDBSimulationPolicy.cpp)
- [fdbserver/core/QuietDatabase.cpp](fdbserver/core/QuietDatabase.cpp)
- [fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h](fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h)
- [fdbserver/workloads/SaveAndKill.cpp](fdbserver/workloads/SaveAndKill.cpp)
- [flow/DeterministicRandom.cpp](flow/DeterministicRandom.cpp)
- [flow/ProcessEvents.cpp](flow/ProcessEvents.cpp)
- [flow/SimBugInjector.cpp](flow/SimBugInjector.cpp)
- [flow/bench/BenchNet2.cpp](flow/bench/BenchNet2.cpp)
- [flow/include/flow/DeterministicRandom.h](flow/include/flow/DeterministicRandom.h)
- [flow/include/flow/IRandom.h](flow/include/flow/IRandom.h)
- [flow/include/flow/ProcessEvents.h](flow/include/flow/ProcessEvents.h)
- [flow/include/flow/SimBugInjector.h](flow/include/flow/SimBugInjector.h)
- [flow/include/flow/WatchFile.h](flow/include/flow/WatchFile.h)
- [tests/negative/ResolverIgnoreReads.toml](tests/negative/ResolverIgnoreReads.toml)
- [tests/negative/ResolverIgnoreTooOld.toml](tests/negative/ResolverIgnoreTooOld.toml)
- [tests/negative/ResolverIgnoreWrites.toml](tests/negative/ResolverIgnoreWrites.toml)
- [tests/negative/StorageCorruption.toml](tests/negative/StorageCorruption.toml)

</details>



The FoundationDB Simulation Framework is a deterministic testing environment that allows FoundationDB developers to verify the correctness of the distributed database under various failure conditions. Unlike traditional testing, which may not reliably reproduce timing-sensitive distributed system issues, the simulation framework gives full control over virtual time, network behavior, and fault injection. This enables comprehensive testing of edge cases that would be difficult to reproduce in production environments.

The simulation framework is implemented primarily in `fdbrpc/sim2.cpp` and `fdbserver/SimulatedCluster.cpp`, with the global simulator instance accessible via the `g_simulator` variable [fdbrpc/sim2.cpp:65-66]().

## Architecture Overview

The simulation framework consists of several interconnected components that work together to create a virtual environment for running FoundationDB clusters.

```mermaid
graph TD
    classDef primary stroke-width:2px
    classDef standard stroke-width:1px

    Simulator["g_simulator (ISimulator)"] -->|creates| SimProcess["simulator::ProcessInfo"]
    Simulator -->|controls| SimNetwork["SimClogging"]
    Simulator -->|manages| SimDisk["Sim2FileSystem"]
    Simulator -->|injects| Faults["simulator_should_inject_fault()"]
    
    SimProcess -->|runs| FDBServer["simulatedFDBDRebooter()"]
    
    SimNetwork -->|simulates| Latency["getSendDelay()/getRecvDelay()"]
    SimNetwork -->|simulates| Connections["disconnected()"]
    
    SimDisk -->|simulates| IOLatency["DiskFailureInjector"]
    
    Faults -->|creates| RandomErrors["fault_injection_p1/p2"]
    Faults -->|creates| TargetedFailures["killProcess()"]
    
    TestSystem["TestWorkload"] -->|configures| Simulator
    TestSystem -->|runs| Workloads["CompoundWorkload"]
    
    class Simulator,SimNetwork,SimProcess primary
    class SimDisk,Faults,TestSystem,Workloads standard
```

Sources: [fdbrpc/sim2.cpp:65-112](), [fdbrpc/simulator.h:98-153](), [fdbserver/SimulatedCluster.cpp:169-182]()

## Core Components

### ISimulator Interface

The `ISimulator` interface is the central control point for the simulation environment. It manages simulated processes, network connections, and fault injection. The global variable `g_simulator` provides access to the current simulator instance [fdbrpc/sim2.cpp:65-66]().

The simulator maintains a collection of `ProcessInfo` objects, each representing a simulated FoundationDB process. These processes can be addressed, killed, or rebooted to test various failure scenarios.

```mermaid
classDiagram
    class ISimulator {
        +thread_local ProcessInfo* currentProcess
        +thread_local bool isMainThread
        +ProcessInfo* getProcess(Endpoint)
        +void killProcess(ProcessInfo*, KillType)
        +void rebootProcess(ProcessInfo*, KillType)
        +void displayWorkers()
        +void disableFor(string, double)
        +bool checkInjectedCorruption()
        +flowGlobalType global(int)
    }
    
    class ProcessInfo {
        +NetworkAddress address
        +LocalityData locality
        +bool failed
        +bool rebooting
        +string dataFolder
        +string coordinationFolder
        +ProcessClass startingClass
        +double fault_injection_p1
        +double fault_injection_p2
        +uint64_t fault_injection_r
    }
    
    ISimulator --> ProcessInfo : manages
```

Sources: [fdbrpc/simulator.h:98-167](), [fdbrpc/sim2.cpp:65-150]()

### Simulated Network and Clogging

The simulation framework replaces the normal network stack with a simulated one that can introduce controlled delays, packet drops, and network partitions. The `SimClogging` struct handles delay calculations [fdbrpc/sim2.cpp:189-200]().

- **Latency**: Simulated via `getSendDelay` and `getRecvDelay`. Stable connections (local to a machine) have lower latency (0.1x) compared to remote ones [fdbrpc/sim2.cpp:190-194]().
- **Clogging**: Connections can be "clogged" for a specific duration using `clogPairFor` or `clogSendFor`, which increases latency or stops traffic [fdbrpc/sim2.cpp:114-124]().

Sources: [fdbrpc/sim2.cpp:189-200](), [fdbrpc/simulator.h:47-48]()

## Setting Up and Running Simulations

### SimulatedCluster Configuration

The `SimulatedCluster.cpp` file contains the logic for bootstrapping a cluster within the simulator. It uses a `TestConfig` class to parse parameters from TOML configuration files [fdbserver/SimulatedCluster.cpp:169-182]().

```mermaid
graph TD
    classDef primary stroke-width:2px
    
    TestConfig["TestConfig"] -->|configures| SimulatedCluster["SimulatedCluster"]
    SimulatedCluster -->|defines| StorageEngines["SimulationStorageEngine"]
    
    SimulationStorageEngine --> SSD["SSD"]
    SimulationStorageEngine --> REDWOOD["REDWOOD"]
    SimulationStorageEngine --> ROCKSDB["ROCKSDB"]
    
    TestConfig -->|fields| ExtraDatabaseMode["extraDatabaseMode"]
    TestConfig -->|fields| MinimumReplication["minimumReplication"]
    
    class SimulatedCluster,TestConfig primary
```

Sources: [fdbserver/SimulatedCluster.cpp:115-132](), [fdbserver/SimulatedCluster.cpp:169-210]()

### FDBSimulationPolicy

The `FDBSimulationPolicy` class implements `ISimulationPolicy` to provide FoundationDB-specific simulation rules, such as determining if a data center is considered "dead" based on replication policies [fdbserver/core/FDBSimulationPolicy.cpp:57-93]().

- **Data Center Health**: `datacenterDead()` validates if the remaining processes can satisfy the `tLogPolicy` or `storagePolicy` [fdbserver/core/FDBSimulationPolicy.cpp:59-93]().
- **TSS Modes**: Supports various Testing Storage Server (TSS) modes including `EnabledAddDelay` and `EnabledDropMutations` for fault injection testing [fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h:36-37]().

Sources: [fdbserver/core/FDBSimulationPolicy.cpp:57-124](), [fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h:48-109]()

## Fault Injection and Error Simulation

Fault injection is controlled via `simulator_should_inject_fault()`. It checks if the current process should experience a simulated failure based on probability parameters `p1` and `p2` [fdbrpc/sim2.cpp:75-112]().

| Fault Type | Error Code | Behavior |
| :--- | :--- | :--- |
| **IO Timeout** | `error_code_io_timeout` | Simulates a disk or network hang [fdbrpc/sim2.cpp:104-106]() |
| **IO Error** | `error_code_io_error` | Simulates hardware failure [fdbrpc/sim2.cpp:91-94]() |
| **Platform Error** | `error_code_platform_error` | Simulates OS-level issues [fdbrpc/sim2.cpp:95-98]() |

Sources: [fdbrpc/sim2.cpp:75-112](), [fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h:84-93]()

## Time Control and Determinism

### Deterministic Randomness

FoundationDB uses a custom `DeterministicRandom` generator to ensure that every simulation run is perfectly reproducible given the same seed [flow/DeterministicRandom.cpp:36-38]().

- **Gen64**: The core generator function `gen64()` updates the internal state using a Mersenne Twister (`boost::random::mt19937_64`) [flow/DeterministicRandom.cpp:28-34](), [flow/include/flow/DeterministicRandom.h:47-48]().
- **Logging**: If `useRandLog` is enabled, all random choices are written to `randLog` for debugging ODR (Order of Execution) violations [flow/DeterministicRandom.cpp:42-44]().
- **TruePercent**: A utility `truePercent(n)` returns true with $n\%$ probability, used extensively for `Buggify` and fault injection [flow/DeterministicRandom.cpp:146-150]().

Sources: [flow/DeterministicRandom.cpp:28-150](), [flow/include/flow/DeterministicRandom.h:41-70](), [flow/include/flow/IRandom.h:143-163]()

## Process Events Framework

The `ProcessEvents` system allows simulation components to subscribe to and trigger events, facilitating communication between the simulation harness and the database core [flow/ProcessEvents.cpp:156-176]().

```mermaid
graph LR
    Trigger["ProcessEvents::trigger(name, data, error)"] --> Impl["ProcessEventsImpl::trigger"]
    Impl --> Callback1["Callback A"]
    Impl --> Callback2["Callback B"]
    
    Sub["Event(name, callback)"] --> Add["processEventsImpl.add"]
```

Sources: [flow/ProcessEvents.cpp:73-97](), [flow/include/flow/ProcessEvents.h:21-40]()

## Quiet Database and Quiescence

In simulation, a "Quiet Database" check is often performed to ensure the cluster has reached a stable state (e.g., all data is replicated, no moving shards) before finishing a test or injecting a major failure [fdbserver/core/QuietDatabase.cpp:56-65]().

- **Data in Flight**: Checks `TotalDataInFlight` from the Data Distributor [fdbserver/core/QuietDatabase.cpp:122-135]().
- **Queue Sizes**: Monitors storage server and TLog queue sizes by comparing `BytesInput` and `BytesDurable` [fdbserver/core/QuietDatabase.cpp:145-154]().

Sources: [fdbserver/core/QuietDatabase.cpp:56-154](), [fdbserver/consistencyscan/ConsistencyScan.cpp:94-142]()

---

# Page: Test System

# Test System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/Joshua/README.md](contrib/Joshua/README.md)
- [contrib/Joshua/scripts/bindingTest.sh](contrib/Joshua/scripts/bindingTest.sh)
- [contrib/Joshua/scripts/bindingTestScript.sh](contrib/Joshua/scripts/bindingTestScript.sh)
- [contrib/Joshua/scripts/bindingTimeout.sh](contrib/Joshua/scripts/bindingTimeout.sh)
- [contrib/Joshua/scripts/correctnessTest.sh](contrib/Joshua/scripts/correctnessTest.sh)
- [contrib/Joshua/scripts/correctnessTimeout.sh](contrib/Joshua/scripts/correctnessTimeout.sh)
- [contrib/Joshua/scripts/localClusterStart.sh](contrib/Joshua/scripts/localClusterStart.sh)
- [contrib/Joshua/scripts/longRunningCorrectnessTest.sh](contrib/Joshua/scripts/longRunningCorrectnessTest.sh)
- [contrib/Joshua/scripts/longRunningCorrectnessTimeout.sh](contrib/Joshua/scripts/longRunningCorrectnessTimeout.sh)
- [contrib/Joshua/scripts/valgrindTest.sh](contrib/Joshua/scripts/valgrindTest.sh)
- [contrib/Joshua/scripts/valgrindTimeout.sh](contrib/Joshua/scripts/valgrindTimeout.sh)
- [contrib/TestHarness2/README.md](contrib/TestHarness2/README.md)
- [contrib/TestHarness2/test_harness/app.py](contrib/TestHarness2/test_harness/app.py)
- [contrib/TestHarness2/test_harness/config.py](contrib/TestHarness2/test_harness/config.py)
- [contrib/TestHarness2/test_harness/fdb.py](contrib/TestHarness2/test_harness/fdb.py)
- [contrib/TestHarness2/test_harness/joshua.py](contrib/TestHarness2/test_harness/joshua.py)
- [contrib/TestHarness2/test_harness/results.py](contrib/TestHarness2/test_harness/results.py)
- [contrib/TestHarness2/test_harness/run.py](contrib/TestHarness2/test_harness/run.py)
- [contrib/TestHarness2/test_harness/summarize.py](contrib/TestHarness2/test_harness/summarize.py)
- [contrib/TestHarness2/test_harness/test_valgrind_parser.py](contrib/TestHarness2/test_harness/test_valgrind_parser.py)
- [contrib/TestHarness2/test_harness/timeout.py](contrib/TestHarness2/test_harness/timeout.py)
- [contrib/TestHarness2/test_harness/valgrind.py](contrib/TestHarness2/test_harness/valgrind.py)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/config.h.cmake](flow/config.h.cmake)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



## Purpose and Scope

The Test System provides the infrastructure for organizing, configuring, and executing tests in FoundationDB. It encompasses test configuration files, test workloads, unit test frameworks, and build system integration. This page covers the test execution framework, including **TestHarness2**, the **TestRunner**, and integration with distributed testing via **Joshua**.

For information about the simulation environment that many tests run in, see [Simulation Framework](#10.1). For details about specific test workloads and their implementations, see [Test Workloads](#10.3).

## Test Organization Structure

Tests in FoundationDB are organized into a hierarchical directory structure under the `tests/` directory, with each category representing different test characteristics and execution contexts.

```mermaid
graph TB
    TestsRoot["tests/"]
    
    TestsRoot --> Fast["fast/"]
    TestsRoot --> Slow["slow/"]
    TestsRoot --> Rare["rare/"]
    TestsRoot --> NoSim["noSim/"]
    TestsRoot --> Status["status/"]
    TestsRoot --> Restarting["restarting/"]
    TestsRoot --> Negative["negative/"]
    
    Fast --> FastTests["AtomicOps.toml<br/>CycleTest.toml<br/>RandomSelector.toml<br/>..."]
    Slow --> SlowTests["ApiCorrectness.toml<br/>BackupAndRestore.toml<br/>ConfigureTest.toml<br/>..."]
    Rare --> RareTests["BlobGranuleCorrectness.toml<br/>MetaclusterManagement.toml<br/>TransactionTagApiCorrectness.toml<br/>..."]
    NoSim --> NoSimTests["RandomUnitTests.toml<br/>KeyValueStoreRocksDBTest.toml<br/>..."]
    Status --> StatusTests["invalid_proc_addresses.txt<br/>separate_idle.txt<br/>..."]
    Restarting --> RestartingTests["from_7.1.0_until_7.3.0/<br/>from_7.3.0/<br/>to_7.4.0/<br/>..."]
```

Sources: [tests/CMakeLists.txt:40-556]()

## Test Configuration and CTest Integration

The build system uses CMake to register tests and manage their execution environment.

### CMake Test Configuration
The test system provides extensive configuration options for controlling test execution behavior via CMake variables:

| Configuration Option | Purpose | Default |
|---------------------|---------|---------|
| `ENABLE_BUGGIFY` | Enable buggify for fault injection [tests/CMakeLists.txt:4]() | ON |
| `ENABLE_SIMULATION_TESTS` | Enable simulation tests (useful if not running Joshua) [tests/CMakeLists.txt:5]() | OFF |
| `RUN_IGNORED_TESTS` | Run tests marked as ignored [tests/CMakeLists.txt:6]() | OFF |
| `TEST_KEEP_LOGS` | Which logs to keep (NONE, FAILED, ALL) [tests/CMakeLists.txt:7]() | FAILED |
| `TEST_KEEP_SIMDIR` | Which simulation directories to keep [tests/CMakeLists.txt:8]() | NONE |
| `TEST_LOG_FORMAT` | Format for test trace files (xml, json) [tests/CMakeLists.txt:10]() | xml |

### add_fdb_test Function
The `add_fdb_test` function in `cmake/AddFdbTest.cmake` is the primary mechanism for registering tests with CTest. It handles:
*   **Timeouts**: Defaulting to 3600 seconds (or 36000 under Valgrind) [cmake/AddFdbTest.cmake:63-69]().
*   **Buggify**: Appending the `-B` option if enabled [cmake/AddFdbTest.cmake:121-123]().
*   **Test Runner**: Invoking the Python `TestRunner` script with appropriate binary paths and seeds [cmake/AddFdbTest.cmake:131-147]().

Sources: [tests/CMakeLists.txt:3-13](), [cmake/AddFdbTest.cmake:58-165]()

## Test Execution Framework: TestRunner and TestHarness2

The test execution framework centers around Python-based runners that orchestrate `fdbserver` processes.

### TestRunner Integration
The `run_test_runner.py` script (referenced as `TestRunner` in CMake) serves as the entry point for CTest-triggered tests [tests/CMakeLists.txt:40](). It coordinates the lifecycle of a test, including:
1.  Locating the `fdbserver` binary.
2.  Managing old binaries for restart/upgrade tests [tests/CMakeLists.txt:17-36]().
3.  Aggregating traces and managing simulation directories [cmake/AddFdbTest.cmake:138-141]().

### TestHarness2 Implementation
`TestHarness2` is a modern testing framework found in `contrib/TestHarness2`. It provides advanced logic for parsing test arguments and picking tests based on priorities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Test Args File"]
        Pick["Test Selection"]
        Exec["Process Execution"]
    end

    subgraph "Code Entity Space"
        Runner["run.py"]
        Parser["parse_test_args_file()"]
        Picker["TestPicker class"]
        Desc["TestDescription class"]
        Fetcher["StatFetcher class"]
    end

    Input --> Parser
    Pick --> Picker
    Picker --> Desc
    Exec --> Fetcher
```

**Key Functions and Classes:**
*   `parse_test_args_file()`: Parses command line arguments like `-f` (test file), `-s` (seed), and `-b` (buggify) from a configuration file [contrib/TestHarness2/test_harness/run.py:30-89]().
*   `TestPicker`: Walks the test directory and filters tests based on include/exclude regex patterns defined in the configuration [contrib/TestHarness2/test_harness/run.py:164-193]().
*   `StatFetcher`: Responsible for reading and updating test runtime statistics to optimize test scheduling [contrib/TestHarness2/test_harness/run.py:153-162]().
*   `binary_uses_sanitizers()`: Checks the binary for sanitizer markers (e.g., `__asan_init`) to adjust memory limits automatically [contrib/TestHarness2/test_harness/run.py:96-117]().

Sources: [contrib/TestHarness2/test_harness/run.py:1-205](), [cmake/AddFdbTest.cmake:131-147]()

## Joshua Distributed Testing

Joshua is the FoundationDB distributed testing system used for massive-scale validation. While the core logic resides in `contrib/Joshua`, the simulation tests in the main repository are designed to be compatible with it.

### Joshua Scripts
The `contrib/Joshua/scripts` directory contains shell scripts that wrap different test types for the Joshua executor:
*   `correctnessTest.sh`: Runs standard simulation correctness tests.
*   `valgrindTest.sh`: Executes tests under Valgrind to detect memory leaks and errors.
*   `bindingTest.sh`: Runs the binding tester to validate multi-language API consistency.

### Joshua Integration Flow
When `ENABLE_SIMULATION_TESTS` is OFF, the build system assumes tests will be run via Joshua. The `TestRunner` provides the necessary environment for these scripts to execute `fdbserver` in simulation mode.

Sources: [tests/CMakeLists.txt:5](), [contrib/Joshua/README.md]()

## Unit Test System

The unit test system is implemented through the `UnitTestWorkload` class, which provides a framework for running C++ unit tests within the simulation infrastructure.

```mermaid
graph TB
    UnitTestWorkload["UnitTestWorkload"]
    
    UnitTestWorkload --> TestRegistry["g_unittests"]
    UnitTestWorkload --> TestExecution["runUnitTests()"]
    
    TestRegistry --> UnitTestList["UnitTest* linked list"]
    UnitTestList --> TestFunction["test->func()"]
    
    TestExecution --> TestRun["wait(test->func())"]
```

### Unit Test Registration
Unit tests are registered using force-link functions that ensure test code is included in the binary. These are often called in `fdbserver.cpp` or specialized test mains to ensure that the linker does not strip the unit test definitions.

Sources: [fdbserver/CMakeLists.txt:3-44](), [fdbserver/workloads/UnitTests.actor.cpp:25-140]()

## Conditional Test Compilation

The build system conditionally includes tests based on available features and platforms:

*   **RocksDB**: Tests in `tests/noSim/KeyValueStoreRocksDBTest.toml` are only relevant if `WITH_ROCKSDB` is enabled [fdbserver/CMakeLists.txt:20]().
*   **Multi-Region**: Simulation tests involving multiple data centers (e.g., `DcLag.toml`, `ClogRemoteTLog.toml`) can be disabled via `NO_MULTIREGION_TEST` [tests/CMakeLists.txt:46-54]().
*   **Restart Tests**: Upgrade tests (e.g., in `tests/restarting/`) require a previous version's `fdbserver` binary. If `OLD_FDBSERVER_BINARY` is not found, the system defaults to the current build and issues a warning [tests/CMakeLists.txt:17-36]().

Sources: [tests/CMakeLists.txt:14-62](), [fdbserver/CMakeLists.txt:20-47]()

---

# Page: Test Workloads

# Test Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/bindingtester/spec/bindingApiTester.md](bindings/bindingtester/spec/bindingApiTester.md)
- [bindings/bindingtester/spec/directoryLayerTester.md](bindings/bindingtester/spec/directoryLayerTester.md)
- [bindings/bindingtester/tests/api.py](bindings/bindingtester/tests/api.py)
- [bindings/go/src/_stacktester/stacktester.go](bindings/go/src/_stacktester/stacktester.go)
- [bindings/java/src/test/com/apple/foundationdb/test/AsyncStackTester.java](bindings/java/src/test/com/apple/foundationdb/test/AsyncStackTester.java)
- [bindings/java/src/test/com/apple/foundationdb/test/Context.java](bindings/java/src/test/com/apple/foundationdb/test/Context.java)
- [bindings/java/src/test/com/apple/foundationdb/test/StackOperation.java](bindings/java/src/test/com/apple/foundationdb/test/StackOperation.java)
- [bindings/java/src/test/com/apple/foundationdb/test/StackTester.java](bindings/java/src/test/com/apple/foundationdb/test/StackTester.java)
- [bindings/python/tests/tester.py](bindings/python/tests/tester.py)
- [bindings/ruby/tests/tester.rb](bindings/ruby/tests/tester.rb)
- [fdbserver/workloads/AutomaticIdempotencyWorkload.cpp](fdbserver/workloads/AutomaticIdempotencyWorkload.cpp)
- [fdbserver/workloads/ClogTlog.cpp](fdbserver/workloads/ClogTlog.cpp)
- [fdbserver/workloads/ConsistencyCheck.cpp](fdbserver/workloads/ConsistencyCheck.cpp)
- [fdbserver/workloads/Cycle.cpp](fdbserver/workloads/Cycle.cpp)
- [fdbserver/workloads/DataLossRecovery.cpp](fdbserver/workloads/DataLossRecovery.cpp)
- [fdbserver/workloads/DcLag.cpp](fdbserver/workloads/DcLag.cpp)
- [fdbserver/workloads/ExcludeIncludeStorageServersWorkload.cpp](fdbserver/workloads/ExcludeIncludeStorageServersWorkload.cpp)
- [fdbserver/workloads/FailoverWithSSLag.cpp](fdbserver/workloads/FailoverWithSSLag.cpp)
- [fdbserver/workloads/GetMappedRange.cpp](fdbserver/workloads/GetMappedRange.cpp)
- [fdbserver/workloads/KVStoreTest.cpp](fdbserver/workloads/KVStoreTest.cpp)
- [fdbserver/workloads/MiniCycle.cpp](fdbserver/workloads/MiniCycle.cpp)
- [fdbserver/workloads/MinimumThroughput.cpp](fdbserver/workloads/MinimumThroughput.cpp)
- [fdbserver/workloads/MockDDTrackerShardEvaluator.cpp](fdbserver/workloads/MockDDTrackerShardEvaluator.cpp)
- [fdbserver/workloads/MutationLogReaderCorrectness.cpp](fdbserver/workloads/MutationLogReaderCorrectness.cpp)
- [fdbserver/workloads/Performance.cpp](fdbserver/workloads/Performance.cpp)
- [fdbserver/workloads/PhysicalShardMove.cpp](fdbserver/workloads/PhysicalShardMove.cpp)
- [fdbserver/workloads/ReadWrite.cpp](fdbserver/workloads/ReadWrite.cpp)
- [fdbserver/workloads/RemoveServersSafely.cpp](fdbserver/workloads/RemoveServersSafely.cpp)
- [fdbserver/workloads/Serializability.cpp](fdbserver/workloads/Serializability.cpp)
- [fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp](fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp)
- [fdbserver/workloads/WriteDuringRead.cpp](fdbserver/workloads/WriteDuringRead.cpp)
- [tests/fast/BackupCorrectness.toml](tests/fast/BackupCorrectness.toml)
- [tests/fast/BackupS3BlobCorrectness.toml](tests/fast/BackupS3BlobCorrectness.toml)
- [tests/fast/CycleAndLock.toml](tests/fast/CycleAndLock.toml)
- [tests/fast/CycleTest.toml](tests/fast/CycleTest.toml)
- [tests/fast/IncrementalBackup.toml](tests/fast/IncrementalBackup.toml)
- [tests/fast/RandomUnitTests.toml](tests/fast/RandomUnitTests.toml)
- [tests/noSim/RandomUnitTests.toml](tests/noSim/RandomUnitTests.toml)
- [tests/rare/AllSimUnitTests.toml](tests/rare/AllSimUnitTests.toml)
- [tests/rare/RedwoodCorrectnessBTree.toml](tests/rare/RedwoodCorrectnessBTree.toml)
- [tests/rare/SpecificUnitTests.toml](tests/rare/SpecificUnitTests.toml)
- [tests/slow/BackupAndRestore.toml](tests/slow/BackupAndRestore.toml)
- [tests/slow/BackupCorrectnessPartitioned.toml](tests/slow/BackupCorrectnessPartitioned.toml)
- [tests/slow/BackupNewAndOldRestore.toml](tests/slow/BackupNewAndOldRestore.toml)
- [tests/slow/BackupOldAndNewRestore.toml](tests/slow/BackupOldAndNewRestore.toml)

</details>



This document describes the test workloads used for FoundationDB validation. These workloads simulate diverse database usage patterns, verify language binding correctness, and ensure system consistency under various failure scenarios.

## Overview

Test workloads are the primary vehicle for validating FoundationDB. They are implemented as classes that define specific database operations and success criteria. While many workloads run within the C++ [Simulation Framework](https://github.com/apple/foundationdb/blob/main/fdbserver/tester/workloads.h), others are implemented in target languages (Python, Java, Go, Ruby) to test the integrity of the [C API and Bindings](https://github.com/apple/foundationdb/blob/main/bindings/bindingtester/spec/bindingApiTester.md).

## Simulation Workloads

Simulation workloads inherit from the `TestWorkload` base class and are executed by the `TestRunner`. They are defined in `fdbserver/workloads/`.

### Lifecycle and Data Flow

```mermaid
flowchart TD
    subgraph "Simulation Test Runner"
        TR["TestHarness / TesterInterface"]
    end

    subgraph "Concrete Workload (C++)"
        Setup["setup() - Prepare DB State"]
        Start["start() - Execute Transactions"]
        Check["check() - Validate Invariants"]
        Metrics["getMetrics() - Report Stats"]
    end

    TR -->|"1. Invoke"| Setup
    Setup -->|"2. Return Future"| TR
    TR -->|"3. Invoke"| Start
    Start -->|"4. Perform Ops"| FDB["FoundationDB Cluster"]
    TR -->|"5. Invoke"| Check
    Check -->|"6. Boolean Success"| TR
    TR -->|"7. Collect"| Metrics
```

Sources:
- [fdbserver/workloads/ConsistencyCheck.cpp:50-135]()
- [fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp:45-60]()

### Key Simulation Workloads

| Workload | Purpose | File |
|:---|:---|:---|
| `ConsistencyCheck` | Scans the database to ensure replicas match and system metadata is consistent. | [fdbserver/workloads/ConsistencyCheck.cpp:50-63]() |
| `UnitTests` | Executes internal C++ unit tests within the simulation environment. | [tests/rare/SpecificUnitTests.toml:11-16]() |
| `Cycle` | Performs a continuous loop of reads and writes to detect serializability violations. | [tests/fast/IncrementalBackup.toml:17-28]() |
| `SSCheckpointRestore` | Validates storage server checkpointing and restoration logic. | [fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp:45-47]() |

## Binding Tester (Cross-Language Validation)

The Binding Tester is a specialized framework used to ensure that all language bindings (Python, Java, Go, Ruby) behave identically. It uses a "Stack Machine" architecture where a test generator produces instructions that the binding under test must execute.

### Stack Machine Architecture

The tester program for each language must implement a stack machine that reads instructions from a specific key range in FoundationDB.

```mermaid
flowchart LR
    subgraph "Instruction Generator (Python)"
        Gen["bindingtester/tests/api.py"]
    end

    subgraph "FoundationDB"
        Queue["\xff/test/instructions/"]
    end

    subgraph "Stack Machine Implementation"
        Py["Python: tester.py"]
        Ja["Java: StackTester.java"]
        Go["Go: stacktester.go"]
        Ru["Ruby: tester.rb"]
    end

    Gen -->|"Write Tuples"| Queue
    Queue -->|"Read Range"| Py
    Queue -->|"Read Range"| Ja
    Queue -->|"Read Range"| Go
    Queue -->|"Read Range"| Ru
```

Sources:
- [bindings/bindingtester/spec/bindingApiTester.md:1-46]()
- [bindings/python/tests/tester.py:122-138]()
- [bindings/java/src/test/com/apple/foundationdb/test/StackTester.java:59-79]()
- [bindings/go/src/_stacktester/stacktester.go:77-90]()

### Core Instructions

The stack machine processes operations defined as packed Tuples. Key operations include:

*   **`PUSH <item>`**: Pushes a value onto the local stack. [bindings/bindingtester/spec/bindingApiTester.md:50-52]()
*   **`NEW_TRANSACTION`**: Creates a new FDB transaction and stores it in a global map. [bindings/bindingtester/spec/bindingApiTester.md:141-145]()
*   **`GET`**: Pops a key, performs a transaction `get()`, and pushes the result (or a future). [bindings/bindingtester/spec/bindingApiTester.md:161-166]()
*   **`COMMIT`**: Commits the current transaction. [bindings/bindingtester/spec/bindingApiTester.md:214-216]()
*   **`WAIT_FUTURE`**: Blocks on a future at the top of the stack and replaces it with the result. [bindings/python/tests/tester.py:220-222]()

### Implementation Comparison

| Feature | Python (`tester.py`) | Java (`StackTester.java`) | Go (`stacktester.go`) |
|:---|:---|:---|:---|
| **Class** | `Tester` [122]() | `StackTester` [59]() | `StackMachine` [77]() |
| **Transaction Map** | `tr_map` [123]() | Managed in `Context` | `trMap` [45]() |
| **Stack** | `Stack` (List) [48]() | `LinkedList` | `[]stackEntry` [80]() |
| **Wait Logic** | `wait()` on Future [80]() | `join()` on CompletableFuture [110]() | `MustGet()` [113]() |

Sources:
- [bindings/python/tests/tester.py:48-125]()
- [bindings/java/src/test/com/apple/foundationdb/test/StackTester.java:79-134]()
- [bindings/go/src/_stacktester/stacktester.go:45-129]()

## Consistency Check

The `ConsistencyCheck` workload is a critical safety component. It can be run in "Quiescent" mode, which requires the database to be completely idle before performing deep structural checks.

### Verification Steps
1.  **Quiescence**: Optionally waits for Data Distributor to finish all rebalancing via `quietDatabase`. [fdbserver/workloads/ConsistencyCheck.cpp:141-154]()
2.  **Shard Sampling**: Iterates through shards based on `shardSampleFactor`. [fdbserver/workloads/ConsistencyCheck.cpp:122]()
3.  **TSS Check**: Compares data between Storage Servers and Testing Storage Servers (TSS) if `performTSSCheck` is enabled. [fdbserver/workloads/ConsistencyCheck.cpp:67-68]()

Sources:
- [fdbserver/workloads/ConsistencyCheck.cpp:50-160]()

## Upgrade and Restart Tests

FoundationDB validates durability and compatibility through tests that involve cluster restarts or configuration changes.

### Simulation Configuration (TOML)
Tests are defined in TOML files which specify the workloads and cluster settings.

```toml
[[test]]
testTitle = 'SubmitBackup'
simBackupAgents = 'BackupToFile'
runConsistencyCheck = false

    [[test.workload]]
    testName = 'IncrementalBackup'
    submitOnly = true
```

### Checkpoint and Restore
The `SSCheckpointRestoreWorkload` specifically tests the ability to create RocksDB checkpoints and restore them into a new Key-Value store instance, ensuring that physical data moves are idempotent and correct.

1.  **Create Checkpoint**: Calls `createCheckpoint` via a transaction. [fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp:102]()
2.  **Fetch Metadata**: Retrieves `CheckpointMetaData`. [fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp:121-122]()
3.  **Restore**: Initializes a new `IKeyValueStore` and calls `restore()`. [fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp:167-171]()

Sources:
- [tests/fast/IncrementalBackup.toml:1-11]()
- [fdbserver/workloads/StorageServerCheckpointRestoreTest.cpp:88-175]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [documentation/sphinx/source/downloads.rst](documentation/sphinx/source/downloads.rst)
- [documentation/sphinx/source/guide-common.rst.inc](documentation/sphinx/source/guide-common.rst.inc)
- [documentation/sphinx/source/release-notes/release-notes-620.rst](documentation/sphinx/source/release-notes/release-notes-620.rst)
- [documentation/sphinx/source/release-notes/release-notes-630.rst](documentation/sphinx/source/release-notes/release-notes-630.rst)
- [documentation/sphinx/source/release-notes/release-notes-700.rst](documentation/sphinx/source/release-notes/release-notes-700.rst)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/config.h.cmake](flow/config.h.cmake)
- [packaging/deb/builddebs.sh](packaging/deb/builddebs.sh)
- [packaging/deb/foundationdb-init](packaging/deb/foundationdb-init)
- [packaging/msi/FDBInstaller.wxs](packaging/msi/FDBInstaller.wxs)
- [packaging/rpm/buildrpms.sh](packaging/rpm/buildrpms.sh)
- [packaging/rpm/foundationdb-init](packaging/rpm/foundationdb-init)
- [packaging/rpm/foundationdb.spec.in](packaging/rpm/foundationdb.spec.in)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This document covers the installation and deployment mechanisms for FoundationDB, including the build system architecture, packaging formats, service deployment, and platform-specific considerations. It focuses on the technical implementation of how FoundationDB is built, packaged, and deployed across different platforms.

For information about cluster management and configuration after deployment, see [Cluster Management](#3). For details about the command-line interface used during deployment, see [Command Line Interface](#8).

## Build System Architecture

FoundationDB uses a CMake-based build system that supports cross-platform compilation and various build configurations. The build system is designed to handle complex dependencies, multiple target platforms, and different deployment scenarios.

### Core Build Configuration

The main build configuration is defined in [CMakeLists.txt:1-278](), which establishes the project structure and component dependencies. The build system supports multiple configurations through compiler-specific settings in [cmake/ConfigureCompiler.cmake:1-157]().

Key build features include:
- **C++20 standard** requirement with platform-specific compiler flags [cmake/ConfigureCompiler.cmake:102-104]().
- **Sanitizer support**: AddressSanitizer (ASAN), ThreadSanitizer (TSAN), MemorySanitizer (MSAN), and UndefinedBehaviorSanitizer (UBSAN) [cmake/ConfigureCompiler.cmake:8-12]().
- **Cross-compilation support** including Swift interoperability [CMakeLists.txt:32-34]().
- **LTO (Link Time Optimization)** and platform-specific optimizations.

```mermaid
graph TB
    subgraph "Build System Core"
        CMakeMain["CMakeLists.txt<br/>Main Build Config"]
        CompilerConfig["ConfigureCompiler.cmake<br/>Compiler Settings"]
        FDBComp["FDBComponents.cmake<br/>Dependency Logic"]
    end
    
    subgraph "Dependency Management"
        BoostBuild["CompileBoost.cmake<br/>Boost Library Build"]
        ExternalDeps["External Dependencies<br/>RocksDB, Jemalloc, Zstd"]
        ActorCompiler["Actor Compiler<br/>C# or Python Implementation"]
    end
    
    subgraph "Target Generation"
        ServerBinaries["fdbserver, fdbcli<br/>Core Binaries"]
        ClientLibs["fdb_c.lib/so<br/>Client Libraries"]
        LanguageBindings["Python, Java, Go, Swift<br/>Language Bindings"]
        TestSuite["ctest Integration<br/>Simulation Tests"]
    end
    
    CMakeMain --> CompilerConfig
    CMakeMain --> FDBComp
    FDBComp --> BoostBuild
    FDBComp --> ExternalDeps
    
    BoostBuild --> ServerBinaries
    ExternalDeps --> ClientLibs
    ServerBinaries --> LanguageBindings
    ServerBinaries --> TestSuite
```

**Sources:** [CMakeLists.txt:1-278](), [cmake/ConfigureCompiler.cmake:1-157](), [cmake/FDBComponents.cmake:1-200]()

### Dependency Management

The build system manages several critical dependencies, often downloading or compiling them from source to ensure deterministic environments:

| Dependency | Configuration | Purpose |
|------------|--------------|---------|
| **Boost** | [cmake/CompileBoost.cmake]() | Core libraries for context, filesystem, and iostreams. |
| **RocksDB** | [cmake/CompileRocksDB.cmake]() | Integrated as a high-performance storage engine option [fdbserver/CMakeLists.txt:20-26](). |
| **jemalloc** | [cmake/FDBComponents.cmake:7-13]() | Production memory allocator, enabled by default on Linux [cmake/ConfigureCompiler.cmake:44-50](). |
| **Swift** | [fdbserver/CMakeLists.txt:53-163]() | Swift-to-CXX interop for modern server-side logic. |

For details on the compilation pipeline and actor transformation, see [Build System](#11.1).

**Sources:** [fdbserver/CMakeLists.txt:20-163](), [cmake/FDBComponents.cmake:1-200](), [cmake/ConfigureCompiler.cmake:44-50]()

## Platform Support and Package Formats

FoundationDB supports multiple platforms with platform-specific packaging. The `foundationdb-clients` package contains the CLI and C API, while `foundationdb-server` contains the actual database daemon.

### Platform Matrix

| Platform | Format | Details |
|----------|--------|---------|
| **macOS** | `.pkg` | Supported on 10.7+ (x86_64 and arm64) [documentation/sphinx/source/downloads.rst:10-16](). |
| **Ubuntu** | `.deb` | Supported on 64-bit Ubuntu 12.04+ [documentation/sphinx/source/downloads.rst:18-24](). |
| **RHEL/CentOS** | `.rpm` | Supported on 64-bit EL7+ [documentation/sphinx/source/downloads.rst:27-33](). |
| **Windows** | `.msi` | Supported on 64-bit Windows XP and later [documentation/sphinx/source/downloads.rst:35-40](). |

**Sources:** [documentation/sphinx/source/downloads.rst:1-70](), [packaging/msi/FDBInstaller.wxs:1-134]()

### Windows MSI Package Structure

The Windows installer is defined in [packaging/msi/FDBInstaller.wxs:1-134]() and manages the installation of the `fdbserver.exe`, `fdbcli.exe`, and `backup_agent.exe` binaries [packaging/msi/FDBInstaller.wxs:126-134]().

**Configuration Management:**
- Default cluster file: `fdb.cluster` [packaging/msi/FDBInstaller.wxs:16]().
- Default config file: `foundationdb.conf` [packaging/msi/FDBInstaller.wxs:17]().
- Environment Variables: Sets `FOUNDATIONDB_INSTALL_PATH` [packaging/msi/FDBInstaller.wxs:100]().

For detailed installation steps and platform-specific service setup (like `fdbmonitor`), see [Installation Process](#11.2).

**Sources:** [packaging/msi/FDBInstaller.wxs:1-134]()

## Deployment and Containerization

Modern FoundationDB deployments frequently utilize containers and Kubernetes. The project provides specialized monitoring tools to manage the lifecycle of FDB processes within these environments.

### Container Architecture

```mermaid
graph TB
    subgraph "Kubernetes Pod"
        FDBKubeMon["fdbkubernetesmonitor<br/>(Go Binary)"]
        FDBServer["fdbserver<br/>(Main Process)"]
        ConfigMap["ConfigMap<br/>(foundationdb.conf)"]
    end

    subgraph "Host / Cluster"
        KubeAPI["Kubernetes API"]
        Storage["Persistent Volume"]
    end

    FDBKubeMon -- "Reads" --> ConfigMap
    FDBKubeMon -- "Spawns/Monitors" --> FDBServer
    FDBServer -- "Writes" --> Storage
    FDBKubeMon -- "Reports Status" --> KubeAPI
```

**Sources:** [fdbserver/CMakeLists.txt:46-51](), [README.md:55-82]()

The official Docker image for building and running FoundationDB is `foundationdb/build`, which includes the necessary toolchains like `clang`, `ninja`, and `mono` [README.md:55-66]().

For details on Kubernetes-specific monitoring and container entrypoints, see [Container and Kubernetes Deployment](#11.3).

## Testing and Release Management

FoundationDB releases are extensively validated through a deterministic simulation framework before being marked as stable.

### Release Validation
- **Simulation Tests**: Enabled via `ENABLE_SIMULATION_TESTS` in CMake [tests/CMakeLists.txt:5]().
- **Restart Tests**: Exercise upgrade paths from older stable releases (e.g., 7.1.69) to the current build [tests/CMakeLists.txt:14-20]().
- **Buggify**: A fault-injection mechanism enabled during testing to simulate rare race conditions and hardware failures [tests/CMakeLists.txt:4](), [cmake/AddFdbTest.cmake:121-123]().

**Sources:** [tests/CMakeLists.txt:1-140](), [cmake/AddFdbTest.cmake:1-165]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CPackConfig.cmake](cmake/CPackConfig.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FDBInstall.cmake](cmake/FDBInstall.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/FlowCommands.cmake](cmake/FlowCommands.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/InstallLayout.cmake](cmake/InstallLayout.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [contrib/pkg_tester/README.md](contrib/pkg_tester/README.md)
- [contrib/pkg_tester/__snapshots__/test_fdb_pkgs.ambr](contrib/pkg_tester/__snapshots__/test_fdb_pkgs.ambr)
- [contrib/pkg_tester/test_fdb_pkgs.py](contrib/pkg_tester/test_fdb_pkgs.py)
- [fdbbackup/CMakeLists.txt](fdbbackup/CMakeLists.txt)
- [fdbbackup/FileDecoder.cpp](fdbbackup/FileDecoder.cpp)
- [fdbcli/CMakeLists.txt](fdbcli/CMakeLists.txt)
- [fdbclient/ActorLineageProfiler.cpp](fdbclient/ActorLineageProfiler.cpp)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbclient/FluentDSampleIngestor.cpp](fdbclient/FluentDSampleIngestor.cpp)
- [fdbmonitor/CMakeLists.txt](fdbmonitor/CMakeLists.txt)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbrpc/FlowTests.actor.cpp](fdbrpc/FlowTests.actor.cpp)
- [fdbrpc/dsltest.actor.cpp](fdbrpc/dsltest.actor.cpp)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/SigStack.cpp](fdbserver/SigStack.cpp)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/actorcompiler/ActorCompiler.cs](flow/actorcompiler/ActorCompiler.cs)
- [flow/actorcompiler/ActorParser.cs](flow/actorcompiler/ActorParser.cs)
- [flow/actorcompiler/ParseTree.cs](flow/actorcompiler/ParseTree.cs)
- [flow/actorcompiler/Program.cs](flow/actorcompiler/Program.cs)
- [flow/actorcompiler/usertype.dat](flow/actorcompiler/usertype.dat)
- [flow/actorcompiler_py/Actor checklist.txt](flow/actorcompiler_py/Actor checklist.txt)
- [flow/actorcompiler_py/__main__.py](flow/actorcompiler_py/__main__.py)
- [flow/actorcompiler_py/actor_compiler.py](flow/actorcompiler_py/actor_compiler.py)
- [flow/actorcompiler_py/actor_parser.py](flow/actorcompiler_py/actor_parser.py)
- [flow/actorcompiler_py/compare_actor_output.py](flow/actorcompiler_py/compare_actor_output.py)
- [flow/actorcompiler_py/errors.py](flow/actorcompiler_py/errors.py)
- [flow/actorcompiler_py/parse_tree.py](flow/actorcompiler_py/parse_tree.py)
- [flow/config.h.cmake](flow/config.h.cmake)
- [flow/flow.cpp](flow/flow.cpp)
- [flow/include/flow/flow.h](flow/include/flow/flow.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



The FoundationDB build system is a CMake-based cross-platform build infrastructure that supports multiple compilers, optional components, and extensive testing capabilities. It manages the compilation of the core C++ codebase, the transformation of Flow actor code, and the integration of diverse external dependencies.

## Architecture Overview

The build system is organized around a modular CMake architecture. The root `CMakeLists.txt` orchestrates the build by including configuration modules and descending into component subdirectories.

### Build System Structure

```mermaid
graph TB
    subgraph "Core Build Infrastructure"
        MainCMake["CMakeLists.txt"]
        ConfigCompiler["cmake/ConfigureCompiler.cmake"]
        Components["cmake/FDBComponents.cmake"]
        FlowCmds["cmake/FlowCommands.cmake"]
    end
    
    subgraph "Component Layering"
        Flow["flow/"]
        FDBRPC["fdbrpc/"]
        FDBClient["fdbclient/"]
        FDBServer["fdbserver/"]
    end
    
    subgraph "External Dependencies"
        Boost["Boost (CompileBoost.cmake)"]
        RocksDB["RocksDB (CompileRocksDB.cmake)"]
        Jemalloc["Jemalloc (Jemalloc.cmake)"]
        Swift["Swift (FindSwiftLibs.cmake)"]
    end
    
    MainCMake --> ConfigCompiler
    MainCMake --> Components
    MainCMake --> FlowCmds
    
    Components --> Boost
    Components --> RocksDB
    Components --> Jemalloc
    
    Flow --> FDBRPC
    FDBRPC --> FDBClient
    FDBClient --> FDBServer
```

Sources: [CMakeLists.txt:1-102](), [fdbserver/CMakeLists.txt:28-46](), [cmake/FDBComponents.cmake:1-13]()

### Compiler Configuration

The build system supports GCC, Clang, and MSVC. It enforces the C++20 standard [cmake/ConfigureCompiler.cmake:102-104]() and configures specific platform behaviors, such as setting the Windows target version to Windows Server 2003 [cmake/ConfigureCompiler.cmake:147-150]().

Key configuration options include:
*   **Sanitizers**: Support for ASAN, MSAN, TSAN, and UBSAN [cmake/ConfigureCompiler.cmake:8-12]().
*   **Allocators**: Jemalloc is the default allocator for Linux, while the system allocator is used for Windows, macOS, and FreeBSD [cmake/ConfigureCompiler.cmake:44-50]().
*   **Linker**: Prefers LLD for Clang builds [cmake/ConfigureCompiler.cmake:21-23]().

Sources: [cmake/ConfigureCompiler.cmake:1-158]()

## Actor Compilation Pipeline

A critical part of the build process is the `actorcompiler`, which processes `.actor.cpp` and `.actor.h` files.

### Compilation Data Flow

```mermaid
graph LR
    subgraph "Source Space"
        ActorSrc["File.actor.cpp"]
    end
    
    subgraph "Tool Space"
        AC_CS["ActorCompiler.cs (Mono/DotNet)"]
        AC_PY["actor_compiler.py (Python)"]
    end
    
    subgraph "Code Entity Space"
        GenCpp["File.actor.g.cpp"]
        FlowTarget["add_flow_target()"]
    end
    
    ActorSrc --> FlowTarget
    FlowTarget --> AC_CS
    FlowTarget --> AC_PY
    AC_CS --> GenCpp
    AC_PY --> GenCpp
```

The build system automatically selects between C# and Python implementations of the actor compiler based on tool availability [CMakeLists.txt:177-213](). The `add_flow_target` macro (defined in `FlowCommands.cmake`) wraps standard CMake target creation to inject the preprocessing step [flow/CMakeLists.txt:99-100]().

Sources: [CMakeLists.txt:177-213](), [flow/CMakeLists.txt:99-100](), [flow/actorcompiler/Program.cs:1-50]()

## Component Build Detail

### Core Library Layering

FoundationDB libraries are strictly layered to prevent circular dependencies.

| Library | Directory | Responsibility |
| :--- | :--- | :--- |
| `flow` | `flow/` | Asynchronous primitives (Futures/Promises), Arena memory [flow/CMakeLists.txt:99]() |
| `fdbrpc` | `fdbrpc/` | RPC abstractions, Load balancing, Network protocols [fdbrpc/CMakeLists.txt:1-50]() |
| `fdbclient` | `fdbclient/` | Client API, Transaction context, Options management [fdbclient/CMakeLists.txt:95]() |
| `fdbserver` | `fdbserver/` | Database roles (TLog, Storage, Proxy), Cluster logic [fdbserver/CMakeLists.txt:51]() |

Sources: [flow/CMakeLists.txt:99-100](), [fdbclient/CMakeLists.txt:95-104](), [fdbserver/CMakeLists.txt:51-170]()

### Dependency Integration

*   **Boost**: Integrated via `cmake/CompileBoost.cmake`. The build defines `BOOST_ERROR_CODE_HEADER_ONLY` to minimize build times [cmake/ConfigureCompiler.cmake:73]().
*   **RocksDB**: Compiled as an optional storage engine when `WITH_ROCKSDB` is enabled [fdbserver/CMakeLists.txt:20-26]().
*   **Swift**: Support is integrated for both `fdbclient` and `fdbserver`, allowing Swift actors to interoperate with C++ Flow actors [fdbserver/CMakeLists.txt:53-163]().

Sources: [cmake/ConfigureCompiler.cmake:73](), [fdbserver/CMakeLists.txt:20-26](), [fdbserver/CMakeLists.txt:53-163]()

## Testing Infrastructure

The build system integrates with CTest to manage unit and simulation tests.

### Test Runner Pipeline

```mermaid
graph TD
    subgraph "Test Specification"
        TOML["TestConfig.toml"]
        AddFdbTest["add_fdb_test()"]
    end
    
    subgraph "Execution Layer"
        CTest["ctest"]
        TestRunner["run_test_runner.py"]
        FDBServer["fdbserver -r simulation"]
    end
    
    TOML --> AddFdbTest
    AddFdbTest --> CTest
    CTest --> TestRunner
    TestRunner --> FDBServer
```

The `add_fdb_test` function (defined in `AddFdbTest.cmake`) registers tests with CTest and configures parameters like `BUGGIFY` [cmake/AddFdbTest.cmake:121-123]() and `VALGRIND` usage [cmake/AddFdbTest.cmake:125-127]().

Sources: [tests/CMakeLists.txt:1-154](), [cmake/AddFdbTest.cmake:58-165]()

## Packaging and Layout

The build system defines a standard installation layout across platforms (TGZ, DEB, RPM) using `InstallLayout.cmake`.

*   **Binaries**: Placed in `bin/` (e.g., `fdbserver`, `fdbcli`) [cmake/InstallLayout.cmake:96]().
*   **Libraries**: Placed in `lib/` (e.g., `libfdb_c.so`) [cmake/InstallLayout.cmake:98]().
*   **Configuration**: Placed in `etc/foundationdb/` [cmake/InstallLayout.cmake:100]().
*   **Data/Logs**: Placed in `var/lib/foundationdb/` and `var/log/foundationdb/` for DEB/RPM packages [cmake/InstallLayout.cmake:110-111]().

Sources: [cmake/InstallLayout.cmake:91-113]()

---

# Page: Installation Process

# Installation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/CPackConfig.cmake](cmake/CPackConfig.cmake)
- [cmake/FDBInstall.cmake](cmake/FDBInstall.cmake)
- [cmake/InstallLayout.cmake](cmake/InstallLayout.cmake)
- [cmake/foundationdb-client.pc.in](cmake/foundationdb-client.pc.in)
- [contrib/pkg_tester/README.md](contrib/pkg_tester/README.md)
- [contrib/pkg_tester/__snapshots__/test_fdb_pkgs.ambr](contrib/pkg_tester/__snapshots__/test_fdb_pkgs.ambr)
- [contrib/pkg_tester/test_fdb_pkgs.py](contrib/pkg_tester/test_fdb_pkgs.py)
- [documentation/sphinx/source/downloads.rst](documentation/sphinx/source/downloads.rst)
- [documentation/sphinx/source/guide-common.rst.inc](documentation/sphinx/source/guide-common.rst.inc)
- [documentation/sphinx/source/release-notes/release-notes-620.rst](documentation/sphinx/source/release-notes/release-notes-620.rst)
- [documentation/sphinx/source/release-notes/release-notes-630.rst](documentation/sphinx/source/release-notes/release-notes-630.rst)
- [documentation/sphinx/source/release-notes/release-notes-700.rst](documentation/sphinx/source/release-notes/release-notes-700.rst)
- [fdbbackup/CMakeLists.txt](fdbbackup/CMakeLists.txt)
- [fdbbackup/FileDecoder.cpp](fdbbackup/FileDecoder.cpp)
- [fdbcli/CMakeLists.txt](fdbcli/CMakeLists.txt)
- [fdbmonitor/CMakeLists.txt](fdbmonitor/CMakeLists.txt)
- [packaging/deb/builddebs.sh](packaging/deb/builddebs.sh)
- [packaging/deb/foundationdb-init](packaging/deb/foundationdb-init)
- [packaging/msi/FDBInstaller.wxs](packaging/msi/FDBInstaller.wxs)
- [packaging/multiversion/clients/postinst](packaging/multiversion/clients/postinst)
- [packaging/multiversion/clients/prerm](packaging/multiversion/clients/prerm)
- [packaging/multiversion/server/postinst-deb](packaging/multiversion/server/postinst-deb)
- [packaging/multiversion/server/postinst-rpm](packaging/multiversion/server/postinst-rpm)
- [packaging/multiversion/server/prerm](packaging/multiversion/server/prerm)
- [packaging/osx/buildpkg.sh](packaging/osx/buildpkg.sh)
- [packaging/rpm/buildrpms.sh](packaging/rpm/buildrpms.sh)
- [packaging/rpm/foundationdb-init](packaging/rpm/foundationdb-init)
- [packaging/rpm/foundationdb.spec.in](packaging/rpm/foundationdb.spec.in)

</details>



This document describes the installation process for FoundationDB across different platforms and package types. It covers the mechanisms used to install FoundationDB binaries, configure services, and set up the initial cluster environment.

For information about building FoundationDB from source, see [Build System](#11.1).

## Overview

FoundationDB supports installation on multiple platforms through platform-specific package managers and installers. The installation process varies by platform but generally involves deploying client libraries, server binaries, and configuration management tools.

### Supported Platforms

FoundationDB provides native packages for the following platforms:

| Platform | Package Type | Architecture | Components |
|----------|-------------|--------------|------------|
| macOS | `.pkg` | x86_64, arm64 | Client + Server [documentation/sphinx/source/downloads.rst:13-16]() |
| Ubuntu | `.deb` | amd64 | Separate client/server [documentation/sphinx/source/downloads.rst:23-24]() |
| RHEL/CentOS 7 | `.rpm` | x86_64 | Separate client/server [documentation/sphinx/source/downloads.rst:32-33]() |
| Windows | `.msi` | x64 | Client + Server [documentation/sphinx/source/downloads.rst:38-40]() |

Sources: [documentation/sphinx/source/downloads.rst:10-41]()

### Package Architecture

The installation process follows a modular architecture where client and server components can be installed independently on most platforms.

```mermaid
graph TB
    subgraph "Installation Components"
        Client["Client Package<br/>libfdb_c.so / fdb_c.dll<br/>fdbcli<br/>Headers"]
        Server["Server Package<br/>fdbserver<br/>fdbmonitor<br/>backup_agent"]
        Bindings["Language Bindings<br/>Python<br/>Java<br/>Go"]
    end
    
    subgraph "Installation Process"
        Download["Package Download"]
        Install["Platform Installer<br/>dpkg/rpm/msi/pkg"]
        Configure["Configuration Setup<br/>foundationdb.conf<br/>fdb.cluster"]
        Service["Service Registration<br/>systemd/Windows Service"]
    end
    
    Download --> Install
    Install --> Client
    Install --> Server
    Install --> Bindings
    Install --> Configure
    Configure --> Service
```

Sources: [packaging/msi/FDBInstaller.wxs:126-154](), [documentation/sphinx/source/downloads.rst:18-33](), [fdbcli/CMakeLists.txt:22-26]()

## Windows Installation Process

### MSI Installer Components

The Windows installation uses a WiX-based MSI installer (`FDBInstaller.wxs`) that provides a feature-tree installation model.

```mermaid
graph TB
    subgraph "MSI Features (FDBInstaller.wxs)"
        Root["FoundationDB Root"]
        Client["Client Features<br/>FDBCLibraryPFiles<br/>FDBCLIExecutable<br/>FDBCLibraryHeader"]
        Server["Server Features<br/>FDBServerExecutable<br/>fdbmonitorExecutable"]
        Service["Windows Service<br/>fdbmonitor service"]
        Python["Python Bindings<br/>Multiple versions"]
    end
    
    subgraph "Installation Actions"
        FileInstall["File Installation<br/>INSTALLDIR/bin<br/>INSTALLDIR/lib<br/>INSTALLDIR/include"]
        ConfigSetup["Configuration Setup<br/>CommonAppDataFolder<br/>foundationdb.conf"]
        ServiceInstall["Service Installation<br/>fdbmonitor service<br/>Auto-start"]
        ClusterInit["Cluster Initialization<br/>Random cluster file"]
    end
    
    Root --> Client
    Root --> Server
    Server --> Service
    Root --> Python
    
    Client --> FileInstall
    Server --> FileInstall
    Service --> ServiceInstall
    ServiceInstall --> ConfigSetup
    ConfigSetup --> ClusterInit
```

Sources: [packaging/msi/FDBInstaller.wxs:94-154](), [packaging/msi/FDBInstaller.wxs:288-356]()

### Installation Directory Structure

The MSI installer creates the following directory structure:

- **INSTALLDIR** (`Program Files/foundationdb`): Contains `bin/`, `lib/`, and `include/` [packaging/msi/FDBInstaller.wxs:97-120]().
- **CommonAppDataFolder** (`C:\ProgramData\foundationdb`): Contains the configuration files `foundationdb.conf` and `fdb.cluster` [packaging/msi/FDBInstaller.wxs:61-73]().

### Service Installation

The Windows installer configures `fdbmonitor` as a Windows service. It is set to "Automatic" start type [packaging/msi/FDBInstaller.wxs:160-167]().

Sources: [packaging/msi/FDBInstaller.wxs:96-221]()

## Unix/Linux Installation Process

### Package Management Integration

On Unix-like systems, FoundationDB integrates with system package managers. The CMake build system defines standard destinations for these components:

| Component | TGZ Destination | DEB/RPM Destination |
|-----------|-----------------|---------------------|
| **BIN** | `bin` | `usr/bin` |
| **SBIN** | `sbin` | `usr/sbin` |
| **LIB** | `lib` | `usr/lib` (DEB) / `usr/lib64` (RPM) |
| **ETC** | `etc/foundationdb` | `etc/foundationdb` |
| **DATA** | `lib/foundationdb` | `var/lib/foundationdb/data` |

Sources: [cmake/InstallLayout.cmake:95-113]()

### Versioned Package Support and Multiversion Client

FoundationDB supports "versioned" packages, allowing multiple versions of the client library to coexist on a single machine. This is critical for the **Multi-Version Client** feature, where a single application can talk to clusters of different versions.

- **Alternatives System**: The `postinst` scripts for DEB/RPM use `update-alternatives` to manage symlinks for `fdbcli`, `fdbbackup`, and `libfdb_c.so` [packaging/multiversion/clients/postinst:15-24]().
- **Priority Calculation**: Priority is calculated as `(MAJOR * 1000) + (MINOR * 100) + PATCH` [cmake/InstallLayout.cmake:143]().
- **Multi-version Paths**: Versioned libraries are installed into `/usr/lib/foundationdb-<VERSION>/lib/libfdb_c.so` [packaging/multiversion/clients/postinst:21]().

```mermaid
graph TD
    subgraph "Filesystem Space"
        USR_LIB["/usr/lib/libfdb_c.so (Symlink)"]
        V73["/usr/lib/foundationdb-7.3.63/lib/libfdb_c.so"]
        V63["/usr/lib/foundationdb-6.3.12/lib/libfdb_c.so"]
    end

    subgraph "Code Entity Space"
        UpdateAlt["update-alternatives --install"]
        PostInst["packaging/multiversion/clients/postinst"]
        Layout["cmake/InstallLayout.cmake"]
    end

    PostInst -- "calls" --> UpdateAlt
    UpdateAlt -- "manages" --> USR_LIB
    USR_LIB -- "points to" --> V73
    Layout -- "defines paths for" --> V73
    Layout -- "defines paths for" --> V63
```

Sources: [cmake/InstallLayout.cmake:141-157](), [packaging/multiversion/clients/postinst:1-25]()

## fdbmonitor Setup

The `fdbmonitor` process is the process manager for FoundationDB. It is responsible for starting and restarting `fdbserver` instances and `backup_agent` processes based on the configuration file.

- **Binary Location**: Usually `/usr/sbin/fdbmonitor` (Linux) or `INSTALLDIR/bin/fdbmonitor.exe` (Windows) [cmake/InstallLayout.cmake:106](), [packaging/msi/FDBInstaller.wxs:152]().
- **Configuration**: It reads `foundationdb.conf` to determine which processes to spawn [fdbmonitor/CMakeLists.txt:60]().
- **Service Integration**:
    - **Linux**: Integrated via `systemd` or `init.d` scripts (e.g., `packaging/deb/foundationdb-init`) [packaging/deb/foundationdb-init:1-20]().
    - **Windows**: Installed as a native Windows Service [packaging/msi/FDBInstaller.wxs:160-167]().

Sources: [fdbmonitor/CMakeLists.txt:39-44](), [packaging/msi/FDBInstaller.wxs:152-167]()

## Cluster Initialization

When FoundationDB is installed for the first time, a cluster must be initialized.

1. **fdb.cluster**: A cluster file is created containing the address of the coordinator (usually `127.0.0.1:4500`) and a random ID [packaging/msi/FDBInstaller.wxs:16-19]().
2. **Database Configuration**: The user must run `fdbcli` to configure the database (e.g., `configure new single memory`). This initializes the system keyspace and recruits the initial set of roles (Master, Proxies, TLogs).

Sources: [packaging/msi/FDBInstaller.wxs:69-73](), [fdbcli/CMakeLists.txt:4-7]()

## Component Installation Details

### Client Library and Headers
The client installation includes the C API headers and the dynamic library.
- **Headers**: `fdb_c.h`, `fdb_c_options.g.h`, `fdb_c_types.h` [packaging/msi/FDBInstaller.wxs:104-108]().
- **Pkg-config**: A `foundationdb-client.pc` file is provided for build system integration [packaging/multiversion/clients/postinst:22]().

### Backup and Restore Tools
The `fdbbackup` executable is often symlinked to provide multiple command aliases:
- `backup_agent`
- `fdbrestore`
- `dr_agent`
- `fdbdr`

```mermaid
graph LR
    subgraph "Binaries (fdbbackup/CMakeLists.txt)"
        FDBBACKUP["fdbbackup (Binary)"]
    end

    subgraph "Symlinks / Aliases"
        BA["backup_agent"]
        FR["fdbrestore"]
        DR["dr_agent"]
    end

    FDBBACKUP -- "Symlink Source" --> BA
    FDBBACKUP -- "Symlink Source" --> FR
    FDBBACKUP -- "Symlink Source" --> DR
```

Sources: [fdbbackup/CMakeLists.txt:24-44](), [packaging/multiversion/clients/postinst:16-20]()

### Language Binding Installation
The Windows MSI installer can automatically detect Python installations and install the `fdb` module into `site-packages` [packaging/msi/FDBInstaller.wxs:81-88](). On Linux, bindings are typically installed via standard language package managers (e.g., `pip`, `maven`, `gem`) [documentation/sphinx/source/downloads.rst:50-69]().

Sources: [packaging/msi/FDBInstaller.wxs:22-31](), [documentation/sphinx/source/downloads.rst:42-70]()

---

# Page: Container and Kubernetes Deployment

# Container and Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fdbkubernetesmonitor/.golangci.yml](fdbkubernetesmonitor/.golangci.yml)
- [fdbkubernetesmonitor/CMakeLists.txt](fdbkubernetesmonitor/CMakeLists.txt)
- [fdbkubernetesmonitor/README.md](fdbkubernetesmonitor/README.md)
- [fdbkubernetesmonitor/copy.go](fdbkubernetesmonitor/copy.go)
- [fdbkubernetesmonitor/go.mod](fdbkubernetesmonitor/go.mod)
- [fdbkubernetesmonitor/go.sum](fdbkubernetesmonitor/go.sum)
- [fdbkubernetesmonitor/internal/certloader/certloader.go](fdbkubernetesmonitor/internal/certloader/certloader.go)
- [fdbkubernetesmonitor/kubernetes.go](fdbkubernetesmonitor/kubernetes.go)
- [fdbkubernetesmonitor/kubernetes_test.go](fdbkubernetesmonitor/kubernetes_test.go)
- [fdbkubernetesmonitor/main.go](fdbkubernetesmonitor/main.go)
- [fdbkubernetesmonitor/monitor.go](fdbkubernetesmonitor/monitor.go)
- [fdbkubernetesmonitor/monitor_test.go](fdbkubernetesmonitor/monitor_test.go)
- [packaging/docker/Dockerfile](packaging/docker/Dockerfile)
- [packaging/docker/README.md](packaging/docker/README.md)
- [packaging/docker/build-images.sh](packaging/docker/build-images.sh)
- [packaging/docker/entrypoint.bash](packaging/docker/entrypoint.bash)
- [packaging/docker/fdb.bash](packaging/docker/fdb.bash)
- [packaging/docker/fdb_single.bash](packaging/docker/fdb_single.bash)
- [packaging/docker/kubernetes/test_config.yaml](packaging/docker/kubernetes/test_config.yaml)
- [packaging/docker/samples/golang/.env](packaging/docker/samples/golang/.env)
- [packaging/docker/samples/golang/README.md](packaging/docker/samples/golang/README.md)
- [packaging/docker/samples/golang/app/Dockerfile](packaging/docker/samples/golang/app/Dockerfile)
- [packaging/docker/samples/golang/app/fdb.cluster](packaging/docker/samples/golang/app/fdb.cluster)
- [packaging/docker/samples/golang/app/go.mod](packaging/docker/samples/golang/app/go.mod)
- [packaging/docker/samples/golang/app/go.sum](packaging/docker/samples/golang/app/go.sum)
- [packaging/docker/samples/golang/app/main.go](packaging/docker/samples/golang/app/main.go)
- [packaging/docker/samples/golang/app/start.bash](packaging/docker/samples/golang/app/start.bash)
- [packaging/docker/samples/golang/docker-compose.yml](packaging/docker/samples/golang/docker-compose.yml)

</details>



## Purpose and Scope

This page describes the Docker container deployment architecture and the Kubernetes-specific monitoring system (`fdbkubernetesmonitor`) for FoundationDB. It covers the Docker image construction, the `fdb.bash` entrypoint for standalone containers, and the Go-based monitor process used within Kubernetes clusters to manage process lifecycles and configuration updates.

## Docker Container Architecture

FoundationDB provides several Docker image targets to support different deployment modes, including standalone containers, Kubernetes sidecars, and the Kubernetes monitor.

### Docker Image Targets

The `Dockerfile` uses a multi-stage build process to produce various specialized images:

| Target | Purpose | Entrypoint |
|--------|---------|------------|
| `foundationdb` | Main image for standalone or generic container use. Includes full binary suite. | `/var/fdb/scripts/fdb.bash` |
| `fdb-kubernetes-monitor` | Kubernetes-native launcher that manages `fdbserver` processes based on ConfigMaps. | `/usr/bin/fdb-kubernetes-monitor` |
| `foundationdb-kubernetes-sidecar` | Legacy sidecar for file synchronization and version management. | `/usr/bin/tini -- /entrypoint.bash` |
| `fdb-aws-s3-credentials-fetcher-sidecar` | Specialized sidecar for fetching S3 credentials for backup/restore. | `/usr/bin/fdb-aws-s3-credentials-fetcher` |

Sources: [packaging/docker/Dockerfile:144-153](), [packaging/docker/Dockerfile:155-177](), [packaging/docker/Dockerfile:179-199]()

### Standalone Entrypoint (`fdb.bash`)

For non-Kubernetes environments, the `fdb.bash` script initializes the environment and starts a single `fdbserver` process. It handles:
1. **Networking Mode**: Detects IP via `hostname -i` if `FDB_NETWORKING_MODE` is set to `container` [packaging/docker/fdb.bash:48-50]().
2. **Cluster File Creation**: Generates `fdb.cluster` using `FDB_COORDINATOR` or `FDB_CLUSTER_FILE_CONTENTS` [packaging/docker/fdb.bash:23-41]().
3. **Process Execution**: Launches `fdbserver` with pre-configured paths for data (`/var/fdb/data`) and logs (`/var/fdb/logs`) [packaging/docker/fdb.bash:66-68]().

Sources: [packaging/docker/fdb.bash:1-69]()

## Kubernetes Monitor (`fdbkubernetesmonitor`)

The `fdbkubernetesmonitor` is a Go-based application designed to run as PID 1 in FoundationDB Kubernetes pods. It replaces the standard `fdbmonitor` and provides deep integration with Kubernetes primitives like Annotations and ConfigMaps.

### Monitor Execution Modes

The monitor can be started in three distinct modes via the `--mode` flag:
*   `launcher`: The primary mode for running `fdbserver` processes.
*   `init`: Used in init containers to copy binaries and libraries to shared volumes.
*   `sidecar`: Used for auxiliary tasks like file synchronization.

Sources: [fdbkubernetesmonitor/main.go:59-65](), [fdbkubernetesmonitor/main.go:119-122]()

### Process Lifecycle and Configuration

The monitor tracks the state of `fdbserver` processes and reacts to configuration changes defined in a JSON file (typically mounted from a ConfigMap).

```mermaid
graph TD
    subgraph "Kubernetes Environment"
        ConfigMap["ConfigMap (config.json)"]
        PodAnnotations["Pod Annotations"]
    end

    subgraph "fdbkubernetesmonitor Process"
        Watcher["FSWatcher / Annotation Watcher"]
        MonitorLoop["monitor.run()"]
        ProcessManager["Process Management"]
    end

    ConfigMap --> Watcher
    PodAnnotations --> Watcher
    Watcher --> MonitorLoop
    MonitorLoop --> ProcessManager
    ProcessManager --> FDBServer1["fdbserver (Process 1)"]
    ProcessManager --> FDBServerN["fdbserver (Process N)"]

    FDBServer1 --> Logging["Log Aggregation"]
    FDBServerN --> Logging
```

Sources: [fdbkubernetesmonitor/monitor.go:186-215](), [fdbkubernetesmonitor/monitor.go:345-380]()

### Key Implementation Details

The `monitor` struct coordinates the execution and configuration reloading:

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **Main Loop** | `monitor.run` | Orchestrates configuration loading and starts the run loops for subprocesses [fdbkubernetesmonitor/monitor.go:345](). |
| **Process Loop** | `monitor.runUntilShutdown` | Manages the lifecycle of an individual `fdbserver` process, including error backoff [fdbkubernetesmonitor/monitor.go:484](). |
| **Config Reload** | `monitor.loadConfiguration` | Parses the `config.json` and updates the `activeConfiguration` [fdbkubernetesmonitor/monitor.go:577](). |
| **K8s Integration** | `kubernetesClient` | Watches for Pod annotation changes to trigger configuration refreshes [fdbkubernetesmonitor/kubernetes.go:51-72](). |

Sources: [fdbkubernetesmonitor/monitor.go:65-110](), [fdbkubernetesmonitor/monitor.go:577-620]()

## Data Flow and Environment Interaction

The monitor bridges Kubernetes metadata (labels/annotations) into the FoundationDB process environment.

### Environment Variable Injection

The monitor can update its environment dynamically from Kubernetes Node labels if `enableNodeWatcher` is active [fdbkubernetesmonitor/monitor.go:193-207](). Labels are sanitized (e.g., `foundationdb.org/testing` becomes `NODE_LABEL_FOUNDATIONDB_ORG_TESTING`) and made available for template substitution in the process arguments [fdbkubernetesmonitor/monitor.go:204-206]().

### Configuration Update Flow

1.  **Change Detection**: The monitor uses `fsnotify` to watch the configuration file [fdbkubernetesmonitor/monitor.go:408]() and a Kubernetes Informer to watch Pod annotations [fdbkubernetesmonitor/kubernetes.go:144-153]().
2.  **Annotation Trigger**: When the `foundationdb.org/outdated-config-map-seen` annotation is updated, the `TimestampFeed` channel notifies the monitor [fdbkubernetesmonitor/kubernetes.go:52-55]().
3.  **Process Restart**: If the configuration change requires a restart (e.g., changed command-line arguments), the monitor signals the existing processes and restarts them with the new parameters [fdbkubernetesmonitor/monitor.go:514-530]().

### Process Execution Diagram

```mermaid
sequenceDiagram
    participant K8s as Kubernetes API
    participant Mon as fdbkubernetesmonitor
    participant FS as File System (config.json)
    participant FDB as fdbserver Process

    Mon->>FS: Watch config.json
    Mon->>K8s: Watch Pod Annotations
    Note over Mon: monitor.run() starts
    Mon->>FS: loadConfiguration()
    Mon->>FDB: exec.Command(fdbserver, args...)
    
    K8s-->>Mon: Annotation Update (OutdatedConfig)
    Mon->>FS: Reload config.json
    Mon->>FDB: SIGTERM (if args changed)
    FDB-->>Mon: Process Exit
    Mon->>FDB: Start new process with updated args
```

Sources: [fdbkubernetesmonitor/monitor.go:345-380](), [fdbkubernetesmonitor/monitor.go:484-568](), [fdbkubernetesmonitor/kubernetes.go:144-153]()

## Build and Distribution

Docker images are built using the `build-images.sh` script, which automates the assembly of binaries and libraries into the final image layers.

### Multi-Version Support

The Dockerfile supports "multiversion" client libraries, allowing a single container to communicate with clusters running different FDB versions. It downloads multiple `libfdb_c.so` versions and places them in `/usr/lib/fdb/multiversion/` [packaging/docker/Dockerfile:126-133]().

### Binary Provisioning

The build script can fetch binaries from an Artifactory instance or use local builds:
*   `unstripped_artifactory` / `stripped_artifactory`: Downloads from remote storage [packaging/docker/build-images.sh:58-72]().
*   `unstripped_local` / `stripped_local`: Copies from the local `build_output_directory` [packaging/docker/build-images.sh:73-86]().

Sources: [packaging/docker/build-images.sh:32-88](), [packaging/docker/Dockerfile:108-134]()

---

# Page: Actor Framework

# Actor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/FindCoroutines.cmake](cmake/FindCoroutines.cmake)
- [cmake/FlowCommands.cmake](cmake/FlowCommands.cmake)
- [design/coroutines.md](design/coroutines.md)
- [design/fdb-coroutines-internals.md](design/fdb-coroutines-internals.md)
- [documentation/coro_tutorial/CMakeLists.txt](documentation/coro_tutorial/CMakeLists.txt)
- [documentation/coro_tutorial/tutorial.cpp](documentation/coro_tutorial/tutorial.cpp)
- [fdbclient/ActorLineageProfiler.cpp](fdbclient/ActorLineageProfiler.cpp)
- [fdbclient/FluentDSampleIngestor.cpp](fdbclient/FluentDSampleIngestor.cpp)
- [fdbrpc/FlowTests.actor.cpp](fdbrpc/FlowTests.actor.cpp)
- [fdbrpc/dsltest.actor.cpp](fdbrpc/dsltest.actor.cpp)
- [fdbserver/SigStack.cpp](fdbserver/SigStack.cpp)
- [fdbserver/clustercontroller/Status.cpp](fdbserver/clustercontroller/Status.cpp)
- [flow/CoroTests.cpp](flow/CoroTests.cpp)
- [flow/actorcompiler/ActorCompiler.cs](flow/actorcompiler/ActorCompiler.cs)
- [flow/actorcompiler/ActorParser.cs](flow/actorcompiler/ActorParser.cs)
- [flow/actorcompiler/ParseTree.cs](flow/actorcompiler/ParseTree.cs)
- [flow/actorcompiler/Program.cs](flow/actorcompiler/Program.cs)
- [flow/actorcompiler/usertype.dat](flow/actorcompiler/usertype.dat)
- [flow/actorcompiler_py/Actor checklist.txt](flow/actorcompiler_py/Actor checklist.txt)
- [flow/actorcompiler_py/__main__.py](flow/actorcompiler_py/__main__.py)
- [flow/actorcompiler_py/actor_compiler.py](flow/actorcompiler_py/actor_compiler.py)
- [flow/actorcompiler_py/actor_parser.py](flow/actorcompiler_py/actor_parser.py)
- [flow/actorcompiler_py/compare_actor_output.py](flow/actorcompiler_py/compare_actor_output.py)
- [flow/actorcompiler_py/errors.py](flow/actorcompiler_py/errors.py)
- [flow/actorcompiler_py/parse_tree.py](flow/actorcompiler_py/parse_tree.py)
- [flow/bench/BenchAsyncResult.cpp](flow/bench/BenchAsyncResult.cpp)
- [flow/bench/BenchCoroutineOverhead.cpp](flow/bench/BenchCoroutineOverhead.cpp)
- [flow/bench/BenchNoThrowOnCancel.cpp](flow/bench/BenchNoThrowOnCancel.cpp)
- [flow/bench/BenchTimeout.cpp](flow/bench/BenchTimeout.cpp)
- [flow/bench/BenchWaitForAllReady.cpp](flow/bench/BenchWaitForAllReady.cpp)
- [flow/flow.cpp](flow/flow.cpp)
- [flow/genericactors.actor.cpp](flow/genericactors.actor.cpp)
- [flow/include/flow/CoroUtils.h](flow/include/flow/CoroUtils.h)
- [flow/include/flow/Coroutines.h](flow/include/flow/Coroutines.h)
- [flow/include/flow/CoroutinesImpl.h](flow/include/flow/CoroutinesImpl.h)
- [flow/include/flow/flow.h](flow/include/flow/flow.h)
- [flow/include/flow/genericactors.actor.h](flow/include/flow/genericactors.actor.h)

</details>



The Actor Framework is FoundationDB's foundational asynchronous programming system that enables cooperative multitasking through compile-time transformation of actor code into C++ state machines. This framework provides the core asynchronous primitives used throughout FoundationDB for handling network I/O, storage operations, and complex distributed coordination. 

FoundationDB utilizes a custom language extension (Flow) that is compiled into standard C++. This allows developers to write asynchronous code that looks and behaves like synchronous code while maintaining the performance of a non-blocking event-driven system.

For details on the specific Flow framework components, see [Flow Framework](#12.2). For details about the compilation process, see [Actor Compilation](#12.1). For details on the lineage profiling system, see [Actor Lineage Profiling](#12.3).

## Actor Compilation Process

The actor compilation process transforms high-level asynchronous code written with the `ACTOR` keyword into efficient C++ state machines. This transformation is handled by a compiler (implemented in both C# and Python) that parses actor syntax and generates continuation-based code.

### Actor Syntax and Keywords

The actor compiler recognizes several key language constructs:

- `ACTOR`: Declares an asynchronous function that returns a `Future<T>` [flow/include/flow/genericactors.actor.h:56-56]().
- `wait()`: Suspends execution until a future is ready [flow/include/flow/genericactors.actor.h:60-60]().
- `choose`/`when`: Provides non-deterministic choice between multiple asynchronous operations [flow/include/flow/genericactors.actor.h:224-232]().
- `state`: Declares variables that persist across suspension points [flow/include/flow/genericactors.actor.h:58-58]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["Developer writes .actor.cpp"]
        AsyncLogic["Asynchronous Logic (wait/choose)"]
    end

    subgraph "Code Entity Space"
        ActorCompiler["ActorCompiler.cs"]
        ActorParser["ActorParser.cs"]
        Token["Token Class"]
        Function["Function Class"]
        GeneratedCpp["*.actor.g.cpp"]
    end

    UserCode --> ActorCompiler
    AsyncLogic --> ActorParser
    ActorParser --> Token
    ActorCompiler --> Function
    Function --> GeneratedCpp
```
**Actor Compilation Bridge**

Sources: [flow/actorcompiler/ActorCompiler.cs:79-173](), [flow/actorcompiler/ActorParser.cs:54-112](), [flow/include/flow/genericactors.actor.h:56-60]()

### State Machine Generation

The compiler transforms each actor into a C++ class that inherits from `Actor<T>` and implements a state machine. Each `wait()` statement becomes a suspension point where the actor yields control and registers a callback for continuation. The `actorcompiler` handles complex control flow, including loops and try-catch blocks, by generating nested continuation functions [flow/actorcompiler/ActorCompiler.cs:175-186]().

Sources: [flow/actorcompiler/ActorCompiler.cs:175-200](), [flow/include/flow/CoroutinesImpl.h:133-166]()

## Flow Framework Core Types

The Flow framework provides the fundamental types and operations for asynchronous programming. While the legacy `ACTOR` system is widely used, FoundationDB is increasingly adopting C++20 coroutines, integrated into Flow via `AsyncResult<T>` and `AsyncGenerator<T>` [flow/include/flow/Coroutines.h:142-203]().

### Future and Promise Types

| Type | Purpose | Usage |
|------|---------|-------|
| `Future<T>` | Represents a value that will be available asynchronously | [flow/include/flow/genericactors.actor.h:57-57]() |
| `Promise<T>` | Allows setting the value of a future | [fdbrpc/FlowTests.actor.cpp:224-224]() |
| `FutureStream<T>` | Stream of asynchronous values | [flow/include/flow/genericactors.actor.h:195-195]() |
| `AsyncResult<T>` | Move-only coroutine result for C++20 `co_await` | [flow/include/flow/Coroutines.h:142-177]() |

### Asynchronous Operations

The framework provides several primitives for composing asynchronous operations, such as `timeout`, `waitForAll`, and `quorum`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Parallel["Run in Parallel"]
        Race["First one wins"]
        Limit["Stop after time"]
    end

    subgraph "Code Entity Space"
        WaitAll["waitForAllReady()"]
        ChooseBlock["choose/when"]
        TimeoutFunc["timeout()"]
        QuorumFunc["quorumEqualsTrue()"]
    end

    Parallel --> WaitAll
    Race --> ChooseBlock
    Limit --> TimeoutFunc
    QuorumFunc --> Parallel
```
**Asynchronous Primitive Bridge**

Sources: [flow/include/flow/genericactors.actor.h:207-219](), [flow/include/flow/genericactors.actor.h:222-245](), [flow/genericactors.actor.cpp:89-107]()

## Actor Lineage and Profiling

The Actor Framework includes comprehensive profiling and debugging capabilities through the actor lineage system. This allows FoundationDB to track the "causality" of asynchronous tasks.

### Lineage Tracking

Actor lineage provides a hierarchical view of actor relationships. The system maintains a `currentLineage` pointer using `thread_local` storage to track the active execution context [flow/flow.cpp:44-45]().

- `ActorLineage`: Stores properties and a reference to a parent lineage [flow/flow.cpp:50-53]().
- `StackLineage`: Captures the current execution stack as part of the lineage [flow/flow.cpp:84-84]().

Sources: [flow/flow.cpp:42-85](), [fdbclient/ActorLineageProfiler.cpp:164-200]()

### Sampling and Profiling

The `ActorLineageProfiler` coordinates the collection of lineage data. It uses a `SampleCollector` to gather information from active lineages at defined intervals [fdbclient/ActorLineageProfiler.cpp:168-178](). Data is typically serialized using `msgpack` via a custom `Packer` class before being ingested into monitoring backends like FluentD [fdbclient/ActorLineageProfiler.cpp:34-93]().

Sources: [fdbclient/ActorLineageProfiler.cpp:168-200](), [fdbclient/ActorLineageProfiler.cpp:202-225]()

## Integration with FoundationDB Systems

The Actor Framework serves as the foundation for all asynchronous operations in FoundationDB. It is used for:

- **Cluster Coordination**: Managing state transitions via `AsyncVar<T>` [flow/genericactors.actor.cpp:35-47]().
- **Failure Detection**: Monitoring network endpoints with delays [flow/flow.cpp:172-172]().
- **Performance Probing**: The `CodeProbe` system integrates with actors to track execution of rare code paths [flow/include/flow/genericactors.actor.h:25-25]().

Sources: [flow/genericactors.actor.cpp:35-47](), [flow/flow.cpp:172-172](), [fdbrpc/FlowTests.actor.cpp:75-78]()

---

# Page: Actor Compilation

# Actor Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/FlowCommands.cmake](cmake/FlowCommands.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [fdbclient/ActorLineageProfiler.cpp](fdbclient/ActorLineageProfiler.cpp)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbclient/FluentDSampleIngestor.cpp](fdbclient/FluentDSampleIngestor.cpp)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbrpc/FlowTests.actor.cpp](fdbrpc/FlowTests.actor.cpp)
- [fdbrpc/dsltest.actor.cpp](fdbrpc/dsltest.actor.cpp)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/SigStack.cpp](fdbserver/SigStack.cpp)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/actorcompiler/ActorCompiler.cs](flow/actorcompiler/ActorCompiler.cs)
- [flow/actorcompiler/ActorParser.cs](flow/actorcompiler/ActorParser.cs)
- [flow/actorcompiler/ParseTree.cs](flow/actorcompiler/ParseTree.cs)
- [flow/actorcompiler/Program.cs](flow/actorcompiler/Program.cs)
- [flow/actorcompiler/usertype.dat](flow/actorcompiler/usertype.dat)
- [flow/actorcompiler_py/Actor checklist.txt](flow/actorcompiler_py/Actor checklist.txt)
- [flow/actorcompiler_py/__main__.py](flow/actorcompiler_py/__main__.py)
- [flow/actorcompiler_py/actor_compiler.py](flow/actorcompiler_py/actor_compiler.py)
- [flow/actorcompiler_py/actor_parser.py](flow/actorcompiler_py/actor_parser.py)
- [flow/actorcompiler_py/compare_actor_output.py](flow/actorcompiler_py/compare_actor_output.py)
- [flow/actorcompiler_py/errors.py](flow/actorcompiler_py/errors.py)
- [flow/actorcompiler_py/parse_tree.py](flow/actorcompiler_py/parse_tree.py)
- [flow/config.h.cmake](flow/config.h.cmake)
- [flow/flow.cpp](flow/flow.cpp)
- [flow/include/flow/flow.h](flow/include/flow/flow.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



Actor compilation is the process of transforming FoundationDB's actor-based asynchronous programming syntax into standard C++ code. This system enables developers to write asynchronous code using familiar control flow constructs while automatically generating the complex state machine code required for cooperative multitasking.

For information about the runtime behavior of actors, see [Flow Framework](#12.2). For performance profiling of actors, see [Actor Lineage Profiling](#12.3).

## Overview

The actor compilation system consists of tools that process source files containing actor definitions and generate equivalent C++ code. While the primary implementation is in C#, a Python implementation also exists in the codebase. Actors are special functions that can suspend execution at `wait()` points and resume when asynchronous operations complete, without blocking threads.

### Actor Compilation Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space (Developer)"
        ActorSrc["file.actor.cpp<br/>(Natural Async Syntax)"]
    end
    
    subgraph "Code Entity Space (Actor Compiler)"
        Parser["ActorParser.cs / actor_parser.py"]
        Compiler["ActorCompiler.cs / actor_compiler.py"] 
        Generator["ParseTree.cs / parse_tree.py"]
    end
    
    subgraph "Generated Space (C++ Code)"
        Generated["file.actor.g.cpp<br/>(C++ State Machines)"]
    end
    
    subgraph "Build System"
        CMake["FlowCommands.cmake<br/>(add_flow_target)"]
        CppCompiler["C++ Compiler"]
    end
    
    ActorSrc --> Parser
    Parser --> Compiler
    Compiler --> Generator
    Generator --> Generated
    CMake --> Parser
    Generated --> CppCompiler
```

Sources: [flow/actorcompiler/ActorCompiler.cs:1-529](), [flow/actorcompiler/ActorParser.cs:1-257](), [flow/actorcompiler_py/actor_compiler.py:1-100](), [cmake/FlowCommands.cmake:171-298]()

## Actor Syntax and Language Features

### Basic Actor Declaration

Actors are declared using the `ACTOR` keyword followed by a return type and function signature. The compiler identifies these by searching for the `ACTOR` macro [flow/actorcompiler/ActorParser.cs:236-250]().

```cpp
ACTOR Future<int> exampleActor(int parameter) {
    wait(delay(1.0));  // Suspend for 1 second
    return parameter * 2;
}
```

### Core Language Constructs

| Construct | Purpose | Example |
|-----------|---------|---------|
| `wait()` | Suspend until Future completes | `int result = wait(futureInt);` |
| `waitNext()` | Get next value from FutureStream | `int value = waitNext(stream);` |
| `choose/when` | Wait on multiple Futures | `choose { when(wait(f1)) {...} when(wait(f2)) {...} }` |
| `state` | Persist variables across waits | `state int counter = 0;` |
| `loop` | Infinite loop construct | `loop { wait(delay(1.0)); }` |

### Transformation Logic

```mermaid
graph TD
    Actor["ACTOR Function (ActorParser::ParseActor)"] --> ParsePhase["Parse Phase"]
    ParsePhase --> StateVars["Extract 'state' Variables"]
    ParsePhase --> WaitPoints["Identify 'wait' Points"] 
    ParsePhase --> ControlFlow["Analyze Control Flow (ParseTree)"]
    
    StateVars --> ActorClass["Generate Actor State Class"]
    WaitPoints --> StateMachine["Generate State Machine"]
    ControlFlow --> Continuations["Generate Continuation Functions"]
    
    ActorClass --> CppCode["Generated C++ Code (.actor.g.cpp)"]
    StateMachine --> CppCode
    Continuations --> CppCode
```

Sources: [fdbrpc/FlowTests.actor.cpp:130-202](), [flow/actorcompiler/ParseTree.cs:225-244](), [flow/actorcompiler/ActorParser.cs:190-210]()

## Compilation Process

### Parser Implementation

The `ActorParser` class tokenizes source files and builds an abstract syntax tree. It handles several statement types defined in `ParseTree.cs` (C#) or `parse_tree.py` (Python):

| Statement Type | Class | Purpose |
|----------------|-------|---------|
| Actor functions | `Actor` | Top-level actor definitions |
| Wait operations | `WaitStatement` | Suspension points |
| State variables | `StateDeclarationStatement` | Persistent storage |
| Control flow | `ChooseStatement` | Concurrent waiting |
| Error handling | `TryStatement` | Exception management |

Sources: [flow/actorcompiler/ActorParser.cs:236-257](), [flow/actorcompiler/ParseTree.cs:29-252](), [flow/actorcompiler_py/actor_parser.py:50-120]()

### Build System Integration

The `add_flow_target` function in `FlowCommands.cmake` is the primary integration point. It identifies `.actor.cpp` files and sets up the custom command to invoke the compiler [cmake/FlowCommands.cmake:194-220]().

#### Compilation Tool Selection
FoundationDB prefers the C# implementation if a `dotnet` or `mono` toolchain is found [CMakeLists.txt:193-215](). If unavailable, it can fall back to the Python implementation `actor_compiler.py` [cmake/FlowCommands.cmake:171-185]().

```mermaid
graph TB
    subgraph "CMake Integration (FlowCommands.cmake)"
        FlowTarget["add_flow_target()"]
        FindActors["fdb_find_sources()"]
    end
    
    subgraph "Tool Selection Logic"
        CheckCS["If FDB_USE_CSHARP_TOOLS"]
        CheckPy["Else use actor_compiler.py"]
    end
    
    subgraph "Execution"
        Dotnet["dotnet ActorCompiler.dll"]
        Python["python3 actor_compiler.py"]
    end
    
    FlowTarget --> FindActors
    FindActors --> CheckCS
    CheckCS -- "Found" --> Dotnet
    CheckCS -- "Not Found" --> CheckPy
    CheckPy --> Python
```

Sources: [cmake/FlowCommands.cmake:171-298](), [CMakeLists.txt:176-215](), [flow/CMakeLists.txt:99-100]()

## State Management and Continuation Generation

### State Variable Identification

The compiler analyzes actor bodies to identify variables that must persist across `wait()` calls. In Flow, these are explicitly marked with the `state` keyword [fdbrpc/FlowTests.actor.cpp:191-195](). The compiler moves these into a generated state class so they are preserved on the heap while the actor is suspended.

### Continuation Function Generation

Each `wait()` point generates a continuation. The compiler transforms the code following a `wait()` into a callback that the Flow scheduler triggers when the `Future` becomes ready.

```mermaid
sequenceDiagram
    participant Actor as "Generated Actor Class"
    participant State as "Actor State"
    participant Scheduler as "Flow Net2 / INetwork"
    
    Actor->>State: Initialize State
    Actor->>Scheduler: Register Callback for Future
    Note over Actor: Actor Suspends (Yields)
    
    Scheduler->>Actor: Future Ready -> Fire Callback
    Actor->>State: Access preserved 'state' vars
    Actor->>Actor: Execute code after wait()
```

Sources: [flow/actorcompiler/ActorCompiler.cs:311-336](), [flow/actorcompiler/ActorCompiler.cs:471-496](), [flow/flow.cpp:103-125]()

## Actor Compiler CLI

The `Program.cs` entry point (or `__main__.py`) handles command-line arguments:

| Argument | Purpose |
|----------|---------|
| `input` | Source `.actor.cpp` or `.actor.h` file |
| `output` | Target `.actor.g.cpp` or `.actor.g.h` file |
| `--disable-diagnostics` | Suppress warning messages |
| `--generate-probes` | Enable performance profiling instrumentation |

The compiler also generates `.uid` files to track actor identity for debugging and profiling [cmake/FlowCommands.cmake:230-245]().

Sources: [flow/actorcompiler/Program.cs:38-102](), [flow/actorcompiler_py/__main__.py:20-50]()

---

# Page: Flow Framework

# Flow Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/src/integration/com/apple/foundationdb/WatchesIntegrationTest.java](bindings/java/src/integration/com/apple/foundationdb/WatchesIntegrationTest.java)
- [cmake/FindCoroutines.cmake](cmake/FindCoroutines.cmake)
- [design/coroutines.md](design/coroutines.md)
- [design/fdb-coroutines-internals.md](design/fdb-coroutines-internals.md)
- [documentation/coro_tutorial/CMakeLists.txt](documentation/coro_tutorial/CMakeLists.txt)
- [documentation/coro_tutorial/tutorial.cpp](documentation/coro_tutorial/tutorial.cpp)
- [fdbclient/RandomKeyValueUtils.cpp](fdbclient/RandomKeyValueUtils.cpp)
- [fdbclient/include/fdbclient/MultiVersionAssignmentVars.h](fdbclient/include/fdbclient/MultiVersionAssignmentVars.h)
- [fdbclient/include/fdbclient/RandomKeyValueUtils.h](fdbclient/include/fdbclient/RandomKeyValueUtils.h)
- [fdbclient/include/fdbclient/TaskBucket.h](fdbclient/include/fdbclient/TaskBucket.h)
- [fdbclient/include/fdbclient/TransactionLineage.h](fdbclient/include/fdbclient/TransactionLineage.h)
- [fdbrpc/include/fdbrpc/MultiInterface.h](fdbrpc/include/fdbrpc/MultiInterface.h)
- [fdbrpc/include/fdbrpc/Replication.h](fdbrpc/include/fdbrpc/Replication.h)
- [fdbrpc/include/fdbrpc/ReplicationPolicy.h](fdbrpc/include/fdbrpc/ReplicationPolicy.h)
- [fdbrpc/include/fdbrpc/SimulatorKillType.h](fdbrpc/include/fdbrpc/SimulatorKillType.h)
- [fdbrpc/include/fdbrpc/SimulatorMachineInfo.h](fdbrpc/include/fdbrpc/SimulatorMachineInfo.h)
- [fdbrpc/include/fdbrpc/SimulatorProcessInfo.h](fdbrpc/include/fdbrpc/SimulatorProcessInfo.h)
- [fdbrpc/include/fdbrpc/grpc/AsyncTaskExecutor.h](fdbrpc/include/fdbrpc/grpc/AsyncTaskExecutor.h)
- [fdbserver/clustercontroller/Status.cpp](fdbserver/clustercontroller/Status.cpp)
- [fdbserver/tester/include/fdbserver/tester/WorkloadUtils.h](fdbserver/tester/include/fdbserver/tester/WorkloadUtils.h)
- [fdbserver/tester/include/fdbserver/tester/workloads.h](fdbserver/tester/include/fdbserver/tester/workloads.h)
- [flow/Arena.cpp](flow/Arena.cpp)
- [flow/CodeProbe.cpp](flow/CodeProbe.cpp)
- [flow/CoroTests.cpp](flow/CoroTests.cpp)
- [flow/Error.cpp](flow/Error.cpp)
- [flow/FastAlloc.cpp](flow/FastAlloc.cpp)
- [flow/README.md](flow/README.md)
- [flow/SimpleCounter.cpp](flow/SimpleCounter.cpp)
- [flow/bench/BenchAsyncResult.cpp](flow/bench/BenchAsyncResult.cpp)
- [flow/bench/BenchCoroutineOverhead.cpp](flow/bench/BenchCoroutineOverhead.cpp)
- [flow/bench/BenchNoThrowOnCancel.cpp](flow/bench/BenchNoThrowOnCancel.cpp)
- [flow/bench/BenchTimeout.cpp](flow/bench/BenchTimeout.cpp)
- [flow/bench/BenchWaitForAllReady.cpp](flow/bench/BenchWaitForAllReady.cpp)
- [flow/genericactors.actor.cpp](flow/genericactors.actor.cpp)
- [flow/include/flow/Arena.h](flow/include/flow/Arena.h)
- [flow/include/flow/ChaosMetrics.h](flow/include/flow/ChaosMetrics.h)
- [flow/include/flow/CodeProbe.h](flow/include/flow/CodeProbe.h)
- [flow/include/flow/CoroUtils.h](flow/include/flow/CoroUtils.h)
- [flow/include/flow/Coroutines.h](flow/include/flow/Coroutines.h)
- [flow/include/flow/CoroutinesImpl.h](flow/include/flow/CoroutinesImpl.h)
- [flow/include/flow/Error.h](flow/include/flow/Error.h)
- [flow/include/flow/FastAlloc.h](flow/include/flow/FastAlloc.h)
- [flow/include/flow/FastRef.h](flow/include/flow/FastRef.h)
- [flow/include/flow/FlowThread.h](flow/include/flow/FlowThread.h)
- [flow/include/flow/IConnection.h](flow/include/flow/IConnection.h)
- [flow/include/flow/IPAddress.h](flow/include/flow/IPAddress.h)
- [flow/include/flow/IThreadPool.h](flow/include/flow/IThreadPool.h)
- [flow/include/flow/IUDPSocket.h](flow/include/flow/IUDPSocket.h)
- [flow/include/flow/IndexedSet.h](flow/include/flow/IndexedSet.h)
- [flow/include/flow/NetworkAddress.h](flow/include/flow/NetworkAddress.h)
- [flow/include/flow/ObjectSerializer.h](flow/include/flow/ObjectSerializer.h)
- [flow/include/flow/ObjectSerializerTraits.h](flow/include/flow/ObjectSerializerTraits.h)
- [flow/include/flow/Optional.h](flow/include/flow/Optional.h)
- [flow/include/flow/SimpleCounter.h](flow/include/flow/SimpleCounter.h)
- [flow/include/flow/TaskPriority.h](flow/include/flow/TaskPriority.h)
- [flow/include/flow/ThreadHelper.actor.h](flow/include/flow/ThreadHelper.actor.h)
- [flow/include/flow/ThreadPrimitives.h](flow/include/flow/ThreadPrimitives.h)
- [flow/include/flow/Traceable.h](flow/include/flow/Traceable.h)
- [flow/include/flow/UnitTest.h](flow/include/flow/UnitTest.h)
- [flow/include/flow/WipedString.h](flow/include/flow/WipedString.h)
- [flow/include/flow/flat_buffers.h](flow/include/flow/flat_buffers.h)
- [flow/include/flow/genericactors.actor.h](flow/include/flow/genericactors.actor.h)
- [flow/include/flow/network.h](flow/include/flow/network.h)
- [flow/include/flow/serialize.h](flow/include/flow/serialize.h)
- [flow/include/flow/singleton.h](flow/include/flow/singleton.h)
- [flow/network.cpp](flow/network.cpp)
- [flow/serialize.cpp](flow/serialize.cpp)

</details>



The Flow Framework is FoundationDB's asynchronous programming system that provides actor-based concurrency with cooperative scheduling. It enables writing asynchronous code using a synchronous-looking syntax through actors, futures, and promises, while compiling to efficient callback-based C++ code.

## Core Architecture

The Flow Framework consists of several interconnected components that work together to provide asynchronous programming, memory management, and deterministic execution.

```mermaid
graph TB
    subgraph "Flow Runtime (flow/network.h)"
        INetwork["INetwork<br/>Network Abstraction"]
        Net2["Net2<br/>Event Loop"]
        Future["Future&lt;T&gt;<br/>Async Results"]
        Promise["Promise&lt;T&gt;<br/>Completion Signals"]
    end
    
    subgraph "Memory Management (flow/Arena.h, FastAlloc.h)"
        Arena["Arena<br/>Bump Allocator"]
        FastAlloc["FastAllocator<br/>Slab Allocator"]
        Reference["Reference&lt;T&gt;<br/>Ref Counting"]
    end
    
    subgraph "Actor System (flow/Coroutines.h)"
        Actor["Actor&lt;T&gt;<br/>Base State Machine"]
        Coro["C++20 Coroutines<br/>AsyncResult&lt;T&gt;"]
        SAV["SingleAssignmentVar<br/>State Storage"]
    end

    Net2 -- implements --> INetwork
    Future -- uses --> SAV
    Promise -- sets --> SAV
    Actor -- returns --> Future
    Arena -- uses --> FastAlloc
    Reference -- manages --> Actor
```

Sources: [flow/include/flow/network.h:142-212](), [flow/include/flow/Arena.h:109-141](), [flow/include/flow/Coroutines.h:141-198](), [flow/include/flow/FastAlloc.h:112-140]()

## Core Asynchronous Primitives

Flow provides fundamental building blocks for asynchronous programming, primarily centered around the `Future` and `Promise` pattern.

| Component | Purpose | Key File/Class |
|-----------|---------|-------------|
| `Future<T>` | A read-only handle to a value that will be available later. | `Future` [flow/include/flow/flow.h]() |
| `Promise<T>` | A write-only handle used to fulfill a `Future`. | `Promise` [flow/include/flow/flow.h]() |
| `SingleAssignmentVar` | The internal shared state between a Promise and its Futures. | `SAV<T>` [flow/include/flow/flow.h]() |
| `FutureStream<T>` | A queue of asynchronous values (reliable delivery). | `FutureStream` [flow/README.md:163-165]() |
| `AsyncResult<T>` | A move-only coroutine result for C++20 `co_await`. | `AsyncResult` [flow/include/flow/Coroutines.h:141-198]() |

### Future and Promise Data Flow

The relationship between these entities is managed by the `SAV` (Single Assignment Variable). Once a Promise sends a value or an error, the SAV transitions to a completed state and triggers all registered callbacks.

```mermaid
graph LR
    P["Promise&lt;T&gt;"] -- "send(value)" --> SAV["SAV&lt;T&gt;<br/>(State Storage)"]
    SAV -- "trigger" --> CB["Callback&lt;T&gt;"]
    CB -- "resume" --> Actor["Actor / Coroutine"]
    F["Future&lt;T&gt;"] -- "get()" --> SAV
    
    style SAV stroke-width:4px
```

Sources: [flow/README.md:53-67](), [flow/include/flow/CoroutinesImpl.h:246-265](), [flow/include/flow/Coroutines.h:141-198]()

## Net2 Event Loop and Scheduling

The `Net2` event loop is the heart of the Flow runtime. It manages timers, network I/O, and task scheduling based on `TaskPriority`.

- **Cooperative Scheduling**: Actors must explicitly `yield()` or `wait()` to allow other tasks to run.
- **Task Priorities**: Tasks are executed based on their `TaskPriority`. High-priority tasks (e.g., `MaxPriority`) can starve lower ones if they don't yield.
- **Time**: `g_network->now()` returns a cached time that only updates at the start of a run-loop iteration, while `g_network->timer()` provides high-resolution system time.

Key `INetwork` functions:
- `delay(seconds, priority)`: Returns a `Future<Void>` that completes after a duration [flow/include/flow/network.h:198]().
- `yield(priority)`: Returns a `Future<Void>` that completes immediately but allows the scheduler to run other tasks [flow/include/flow/network.h:206]().
- `stop()`: Halts the event loop [flow/include/flow/genericactors.actor.h:87]().

Sources: [flow/include/flow/network.h:142-212](), [flow/include/flow/TaskPriority.h:21-50](), [flow/network.cpp:182-207]()

## Coroutines and Actors

FoundationDB is transitioning from a custom actor compiler to native C++20 coroutines.

### C++20 Coroutine Integration
The `AsyncResult<T>` and `AsyncGenerator<T>` classes allow using `co_await` and `co_return` with the Flow runtime.
- **`AsyncResult<T>`**: Transfers ownership of the result directly to the caller, avoiding copies for large objects [flow/include/flow/Coroutines.h:139-142]().
- **Cancellation**: Coroutines support cancellation via `NoThrowOnCancel`, which destroys the coroutine frame without resuming it to throw an error [flow/include/flow/Coroutines.h:46-47]().

### Actor Utility Functions
`genericactors.actor.h` provides common patterns:
- `timeoutError(Future<T>, time)`: Throws `timed_out()` if the future isn't ready within the limit [flow/include/flow/genericactors.actor.h:248-258]().
- `waitForAll(std::vector<Future<T>>)`: Waits for all futures in a collection to complete [flow/include/flow/genericactors.actor.h:207-219]().
- `errorOr(Future<T>)`: Converts a throwing future into one that returns `ErrorOr<T>` [flow/include/flow/genericactors.actor.h:141-149]().

Sources: [flow/include/flow/Coroutines.h:40-60](), [flow/include/flow/CoroutinesImpl.h:171-234](), [flow/include/flow/genericactors.actor.h:221-258]()

## Memory Management: Arena and FastAlloc

Flow uses specialized memory allocators to avoid the overhead of the standard library `malloc`/`free` and to simplify lifetime management.

### Arena Allocation
An `Arena` is a bump-pointer allocator. Memory is allocated from `ArenaBlocks` and is only freed when the `Arena` object itself is destroyed.
- **`dependsOn(otherArena)`**: Links the lifetime of two arenas [flow/Arena.cpp:177-187]().
- **`StringRef` / `VectorRef`**: These types represent data stored within an Arena. They do not own the memory they point to.

### FastAllocator
For small, fixed-size allocations (e.g., `Future` state or `Actor` objects), Flow uses `FastAllocator`.
- **Slab-based**: It maintains thread-local free lists of memory blocks of specific sizes (powers of 2) [flow/FastAlloc.cpp:75-82]().
- **Instrumentation**: Supports tracking allocations via `ALLOC_INSTRUMENTATION` to detect leaks or high memory usage [flow/FastAlloc.cpp:141-150]().

Sources: [flow/include/flow/Arena.h:109-141](), [flow/Arena.cpp:115-129](), [flow/include/flow/FastAlloc.h:30-60](), [flow/FastAlloc.cpp:75-109]()

## Serialization Framework

The serialization system allows complex C++ objects to be sent over the network or stored on disk.

- **`ObjectSerializer`**: A high-performance binary serializer that uses `Arena` for memory management.
- **`scalar_traits`**: Defined for types that can be bitwise copied or have simple serialization logic [flow/include/flow/Arena.h:143-154]().
- **`FileIdentifier`**: Used to version and identify serialized structures.

Sources: [flow/include/flow/ObjectSerializer.h:20-50](), [flow/include/flow/serialize.h:25-60](), [flow/include/flow/Arena.h:143-154]()

## Error Handling

Flow uses a custom `Error` class and an integer-based error code system.

- **`actor_cancelled`**: A special error thrown when an actor is destroyed while waiting. It should generally not be caught or should be re-thrown [flow/include/flow/genericactors.actor.h:65-66]().
- **`internal_error`**: Thrown when an `ASSERT` fails [flow/Error.cpp:48-59]().
- **Retryable Errors**: Errors like `transaction_too_old` or `not_committed` that signal a client should retry a transaction [flow/Error.cpp:208-215]().

Sources: [flow/Error.cpp:35-59](), [flow/include/flow/Error.h:20-45](), [flow/include/flow/genericactors.actor.h:63-70]()

---

# Page: Actor Lineage Profiling

# Actor Lineage Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/test/apitester/TesterExampleWorkload.cpp](bindings/c/test/apitester/TesterExampleWorkload.cpp)
- [cmake/FlowCommands.cmake](cmake/FlowCommands.cmake)
- [documentation/sphinx/source/architecture.rst](documentation/sphinx/source/architecture.rst)
- [documentation/sphinx/source/automatic-idempotency.rst](documentation/sphinx/source/automatic-idempotency.rst)
- [documentation/sphinx/source/client-design.rst](documentation/sphinx/source/client-design.rst)
- [documentation/sphinx/source/client-testing.rst](documentation/sphinx/source/client-testing.rst)
- [documentation/sphinx/source/flow.rst](documentation/sphinx/source/flow.rst)
- [documentation/sphinx/source/images/Architecture.png](documentation/sphinx/source/images/Architecture.png)
- [documentation/sphinx/source/kv-architecture.rst](documentation/sphinx/source/kv-architecture.rst)
- [documentation/sphinx/source/transaction-profiler-analyzer.rst](documentation/sphinx/source/transaction-profiler-analyzer.rst)
- [documentation/sphinx/source/transaction-tagging.rst](documentation/sphinx/source/transaction-tagging.rst)
- [fdbclient/ActorLineageProfiler.cpp](fdbclient/ActorLineageProfiler.cpp)
- [fdbclient/FluentDSampleIngestor.cpp](fdbclient/FluentDSampleIngestor.cpp)
- [fdbrpc/FlowTests.actor.cpp](fdbrpc/FlowTests.actor.cpp)
- [fdbrpc/dsltest.actor.cpp](fdbrpc/dsltest.actor.cpp)
- [fdbserver/SigStack.cpp](fdbserver/SigStack.cpp)
- [flow/actorcompiler/ActorCompiler.cs](flow/actorcompiler/ActorCompiler.cs)
- [flow/actorcompiler/ActorParser.cs](flow/actorcompiler/ActorParser.cs)
- [flow/actorcompiler/ParseTree.cs](flow/actorcompiler/ParseTree.cs)
- [flow/actorcompiler/Program.cs](flow/actorcompiler/Program.cs)
- [flow/actorcompiler/usertype.dat](flow/actorcompiler/usertype.dat)
- [flow/actorcompiler_py/Actor checklist.txt](flow/actorcompiler_py/Actor checklist.txt)
- [flow/actorcompiler_py/__main__.py](flow/actorcompiler_py/__main__.py)
- [flow/actorcompiler_py/actor_compiler.py](flow/actorcompiler_py/actor_compiler.py)
- [flow/actorcompiler_py/actor_parser.py](flow/actorcompiler_py/actor_parser.py)
- [flow/actorcompiler_py/compare_actor_output.py](flow/actorcompiler_py/compare_actor_output.py)
- [flow/actorcompiler_py/errors.py](flow/actorcompiler_py/errors.py)
- [flow/actorcompiler_py/parse_tree.py](flow/actorcompiler_py/parse_tree.py)
- [flow/flow.cpp](flow/flow.cpp)
- [flow/include/flow/flow.h](flow/include/flow/flow.h)

</details>



## Purpose and Scope

Actor Lineage Profiling is a runtime profiling system for FoundationDB's actor framework that tracks the execution lineage and sampling data of actors during program execution. This system enables monitoring, debugging, and performance analysis of actor-based programs by collecting structured data about actor execution patterns, wait states, and call hierarchies.

The profiling system integrates with the Flow actor framework to provide real-time sampling of actor execution states and exports this data to external monitoring systems like FluentD for analysis and visualization.

For information about the underlying actor framework and compilation system, see [Actor Framework](#12).

## Architecture Overview

The Actor Lineage Profiling system consists of several interconnected components that work together to track, collect, and export actor execution data:

```mermaid
graph TB
    subgraph "Actor Framework"
        AF["Flow Actors"]
        LR["LineageReference"]
        AL["ActorLineage"]
        CL["currentLineage (thread_local)"]
    end
    
    subgraph "Profiling Core"
        ALP["ActorLineageProfilerT"]
        SC["SampleCollectorT"]
        SColl["SampleCollection_t"]
        IALPBase["IALPCollectorBase"]
    end
    
    subgraph "Data Processing"
        Packer["Packer (msgpack)"]
        Sample["Sample"]
    end
    
    subgraph "Ingestion Layer"
        SI["SampleIngestor"]
        FDI["FluentDIngestor"]
        NI["NoneIngestor"]
    end
    
    subgraph "External Systems"
        FluentD["FluentD Server"]
        Monitoring["Monitoring/Analytics"]
    end
    
    AF --> LR
    LR --> AL
    AL --> CL
    CL --> SC
    SC --> SColl
    SC --> IALPBase
    SColl --> ALP
    SColl --> Packer
    Packer --> Sample
    Sample --> SI
    SI --> FDI
    SI --> NI
    FDI --> FluentD
    FluentD --> Monitoring
```

**Actor Lineage Profiling System Architecture**

The system operates through a multi-stage pipeline where actors generate lineage data, collectors sample this data at configurable intervals, the data is serialized using msgpack, and finally ingested into external monitoring systems.

Sources: [fdbclient/ActorLineageProfiler.cpp:164-225](), [flow/flow.cpp:43-79]()

## Core Components

### ActorLineageProfilerT

The `ActorLineageProfilerT` class serves as the main coordinator for the profiling system. It manages sampling frequency, coordinates with the `boost::asio` context for asynchronous operations, and controls the overall profiling lifecycle.

```mermaid
graph LR
    ALP["ActorLineageProfilerT"]
    PI["ProfilerImpl"]
    IOC["boost::asio::io_context"]
    Timer["boost::asio::steady_timer"]
    Thread["Background Thread"]
    
    ALP --> PI
    PI --> IOC
    PI --> Timer
    PI --> Thread
    Timer --> |"profileHandler"| Timer
```

**ActorLineageProfilerT Component Structure**

The profiler uses a background thread with `boost::asio` to handle periodic sampling without blocking the main actor execution threads.

Sources: [fdbclient/ActorLineageProfiler.cpp:255-315]()

### Sample Collection System

The sample collection system manages the gathering and storage of profiling data from active actors:

```mermaid
graph TB
    SC["SampleCollectorT"]
    SColl["SampleCollection_t"]
    IALP["IALPCollectorBase"]
    
    subgraph "Collection Process"
        GS["getSamples callbacks"]
        Collect["collect()"]
        Pack["msgpack serialization"]
    end
    
    subgraph "Data Storage"
        Samples["std::deque<Sample>"]
        Window["windowSize management"]
        Mutex["thread safety"]
    end
    
    SC --> IALP
    SC --> GS
    GS --> Collect
    Collect --> Pack
    Pack --> SColl
    SColl --> Samples
    SColl --> Window
    SColl --> Mutex
```

**Sample Collection System Data Flow**

The collection system uses a circular buffer approach with configurable window sizes to manage memory usage while maintaining recent profiling data.

Sources: [fdbclient/ActorLineageProfiler.cpp:168-225]()

### LineageReference and ActorLineage

Actor lineage tracking is implemented through a reference-counted system that maintains the execution hierarchy.

| Component | Purpose | Key Implementation Details |
|-----------|---------|-------------|
| `LineageReference` | Thread-local reference to current actor lineage | `thread_local LineageReference* currentLineage` [flow/flow.cpp:45]() |
| `ActorLineage` | Stores lineage properties and parent relationships | Linked to parent via `*currentLineage` [flow/flow.cpp:50]() |
| `LineagePropertiesBase` | Base class for extensible property storage | Virtual destructor [flow/flow.cpp:47]() |

The lineage system enables tracking of actor parent-child relationships and arbitrary properties attached to execution contexts.

Sources: [flow/flow.cpp:42-79]()

## Actor Framework Integration

### Compilation-Time Integration

The actor compiler generates profiling instrumentation code when the `--generate-probes` flag is enabled.

```mermaid
graph LR
    subgraph "Actor Compilation"
        AC["actorcompiler::Program"]
        GP["--generate-probes flag"]
        AP["ActorParser"]
    end
    
    subgraph "Generated Code"
        ActorClass["Generated Actor Class"]
        UID["Actor UID Mapping"]
    end
    
    AC --> GP
    GP --> AP
    AP --> ActorClass
    AP --> UID
```

**Actor Compiler Profiling Integration**

Each compiled actor can receive unique identifiers and probe instrumentation for tracking. The compiler maps actor names to UIDs for external analysis.

Sources: [flow/actorcompiler/Program.cs:40-62](), [flow/actorcompiler/Program.cs:69-75]()

### Runtime Sampling

The runtime sampling mechanism operates through a global sampling flag and lineage replacement system:

```mermaid
graph TB
    subgraph "Sampling Trigger"
        Flag["startSampling = true"]
        Replace["replaceLineage()"]
    end
    
    subgraph "Lineage Capture"
        Current["currentLineage"]
        Sample["sample() function"]
    end
    
    Flag --> Replace
    Replace --> Current
    Current --> Sample
```

**Runtime Sampling Process Flow**

The sampling process is designed to minimize impact on actor execution. When `startSampling` is true, `replaceLineage` triggers a `sample()` call before switching the current lineage pointer.

Sources: [flow/flow.cpp:43-79]()

## Data Collection and Serialization

### MessagePack Serialization

The `Packer` class provides efficient binary serialization using the MessagePack format. It utilizes a visitor pattern to handle various data types stored in `std::any`.

| Category | Supported Types |
|----------|-----------------|
| Numerics | `int64_t`, `uint64_t`, `float`, `double` [fdbclient/ActorLineageProfiler.cpp:60-64]() |
| Strings | `std::string`, `std::string_view` [fdbclient/ActorLineageProfiler.cpp:65-66]() |
| Containers| `std::vector`, `std::map` [fdbclient/ActorLineageProfiler.cpp:67-72]() |

Sources: [fdbclient/ActorLineageProfiler.cpp:34-162]()

## Configuration and Ingestion

### FluentD Integration

The FluentD ingestor provides production-ready integration with monitoring infrastructure using either TCP or UDP protocols.

```mermaid
graph TB
    subgraph "FluentD Ingestor"
        FDI["FluentDIngestor"]
        Impl["FluentDIngestorImpl"]
        Socket["FluentDSocket"]
    end
    
    subgraph "Network Layer"
        TCP["boost::asio::ip::tcp"]
        UDP["boost::asio::ip::udp"]
        Queue["std::deque<Sample> (max 100)"]
    end
    
    subgraph "Sample Processing"
        Sender["SampleSender"]
        Send["async_connect / send"]
    end
    
    FDI --> Impl
    Impl --> Socket
    Socket --> TCP
    Socket --> UDP
    Impl --> Queue
    Queue --> Sender
    Sender --> Send
```

**FluentD Integration Architecture**

The FluentD integration provides robust network communication with a fixed-size queue to prevent memory exhaustion if the collector falls behind.

Sources: [fdbclient/FluentDSampleIngestor.cpp:41-194]()

## Implementation Details

### Memory Management

The system implements several memory management strategies to prevent unbounded growth:

- **Window-based retention**: Samples older than `windowSize` are purged in `SampleCollection_t::collect`. [fdbclient/ActorLineageProfiler.cpp:211-215]()
- **Queue size limits**: `FluentDSocketImpl` caps its internal queue at `MAX_QUEUE_SIZE` (100). [fdbclient/FluentDSampleIngestor.cpp:137-142]()
- **Incremental cleanup**: To avoid blocking the main thread, at most 10 elements are removed per collection cycle. [fdbclient/ActorLineageProfiler.cpp:218-222]()

### Performance Considerations

- **Thread-Local Storage**: `currentLineage` is a `thread_local` pointer to minimize synchronization overhead during actor context switches. [flow/flow.cpp:45]()
- **Background Serialization**: Heavy serialization tasks and network I/O are offloaded to the `io_context` managed by the profiler. [fdbclient/ActorLineageProfiler.cpp:206-210]()
- **Deterministic Randomness**: While the profiler itself uses system time, FoundationDB ensures other parts of the system remain deterministic via `DeterministicRandom`. [flow/flow.cpp:120-125]()

Sources: [fdbclient/ActorLineageProfiler.cpp:180-225](), [fdbclient/FluentDSampleIngestor.cpp:136-181]()

---

# Page: Restore System

# Restore System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbserver/backupworker/BackupWorker.cpp](fdbserver/backupworker/BackupWorker.cpp)
- [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp](fdbserver/backupworker/BackupWorkerRangePartitioned.cpp)
- [fdbserver/core/BackupPartitionMap.cpp](fdbserver/core/BackupPartitionMap.cpp)
- [fdbserver/core/BackupProgress.cpp](fdbserver/core/BackupProgress.cpp)
- [fdbserver/core/include/fdbserver/core/BackupPartitionMap.h](fdbserver/core/include/fdbserver/core/BackupPartitionMap.h)
- [fdbserver/core/include/fdbserver/core/BackupProgress.h](fdbserver/core/include/fdbserver/core/BackupProgress.h)
- [fdbserver/core/include/fdbserver/core/BackupProgressTypes.h](fdbserver/core/include/fdbserver/core/BackupProgressTypes.h)
- [fdbserver/core/include/fdbserver/core/DataDistributorInterface.h](fdbserver/core/include/fdbserver/core/DataDistributorInterface.h)
- [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h](fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h)

</details>



## Purpose and Scope

The Restore System is FoundationDB's mechanism for recovering a database from backup files. This system reads backup data from external storage (such as S3 or local file systems) and applies mutations to restore the database to a specific point in time. The system is designed to handle large-scale restores efficiently by distributing the work across multiple roles and processing data in parallel version batches.

For information about creating backups that can be restored with this system, see the Backup and Restore functionality under [Backup and Restore](#5.5).

## Architecture Overview

The Restore System follows a distributed architecture with specialized roles that work together to restore database state. It relies on the `IBackupContainer` abstraction to interface with different storage backends, including local directories and blob stores [fdbclient/include/fdbclient/BackupContainer.h:46-65]().

```mermaid
graph TB
    subgraph "External Storage"
        BlobStore["Backup Container<br/>(S3/Local Files)"]
    end
    
    subgraph "Restore System"
        Controller["RestoreController<br/>(Leader)"]
        Loader1["RestoreLoader<br/>#1"]
        Loader2["RestoreLoader<br/>#2"]
        LoaderN["RestoreLoader<br/>#N"]
        Applier1["RestoreApplier<br/>#1"]
        Applier2["RestoreApplier<br/>#2"]
        ApplierM["RestoreApplier<br/>#M"]
    end
    
    subgraph "Target Database"
        DB["FoundationDB<br/>Database"]
    end
    
    BlobStore --> Loader1
    BlobStore --> Loader2
    BlobStore --> LoaderN
    
    Controller --> Loader1
    Controller --> Loader2
    Controller --> LoaderN
    Controller --> Applier1
    Controller --> Applier2
    Controller --> ApplierM
    
    Loader1 --> Applier1
    Loader1 --> Applier2
    Loader2 --> Applier1
    LoaderN --> ApplierM
    
    Applier1 --> DB
    Applier2 --> DB
    ApplierM --> DB
```

Sources: [fdbserver/RestoreWorker.actor.cpp:202-229](), [fdbserver/RestoreLoader.actor.cpp:242-322](), [fdbserver/RestoreApplier.actor.cpp:47-110]()

## Restore Roles

The system uses `WorkerInterface` to recruit and initialize various roles, including `backup` and `rangeBackup` workers which prepare the data for the restore system [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:45-61]().

### RestoreController

The `RestoreController` serves as the orchestrator for the entire restore process. It manages version batches, coordinates between loaders and appliers, and tracks overall progress. The controller is implemented as part of the leader worker process.

For details, see [Restore Roles](#13.1).

Sources: [fdbserver/RestoreWorker.actor.cpp:202-229](), [fdbserver/RestoreWorker.actor.cpp:310-355]()

### RestoreLoader

The `RestoreLoader` role is responsible for reading backup files from external storage, parsing them into mutations, and distributing those mutations to appliers. Multiple loaders can work in parallel to process different files. It interacts with the `IBackupContainer` to list and read files like `RangeFile` and `LogFile` [fdbclient/include/fdbclient/BackupContainer.h:84-133]().

Key responsibilities:
- Load backup files from `BackupContainer`
- Parse log files and range files into mutations
- Filter mutations by key range and version
- Send mutations to appropriate appliers

For details, see [Restore Roles](#13.1).

Sources: [fdbserver/RestoreLoader.actor.cpp:242-322](), [fdbserver/RestoreLoader.actor.cpp:96-240](), [fdbclient/include/fdbclient/BackupContainer.h:84-133]()

### RestoreApplier

The `RestoreApplier` role receives mutations from loaders and applies them to the target database. Appliers precompute mutation results and batch writes for efficiency.

Key responsibilities:
- Receive mutations from loaders
- Stage mutations and resolve conflicts
- Apply mutations to the database in transactions

For details, see [Restore Roles](#13.1).

Sources: [fdbserver/RestoreApplier.actor.cpp:47-110](), [fdbserver/RestoreApplier.actor.cpp:118-203]()

## Restore Process Flow

The restore process operates in discrete version batches. The flow involves selecting the appropriate versions from the backup metadata. `BackupDescription` provides the necessary version ranges like `minRestorableVersion` and `maxRestorableVersion` [fdbclient/BackupContainer.cpp:185-188]().

```mermaid
sequenceDiagram
    participant C as RestoreController
    participant L as RestoreLoader
    participant A as RestoreApplier
    participant DB as Database
    participant BS as BackupContainer
    
    C->>L: RestoreLoadFileRequest
    C->>A: RestoreVersionBatchRequest (init)
    
    L->>BS: Read backup files
    BS-->>L: File data
    L->>L: Parse mutations
    
    C->>L: RestoreSendMutationsRequest
    L->>A: RestoreSendVersionedMutationsRequest
    A->>A: Stage mutations
    
    C->>A: RestoreVersionBatchRequest (apply)
    A->>A: Precompute results
    A->>DB: Apply mutations
    DB-->>A: Transaction results
    A-->>C: Batch complete
```

For details, see [Restore Process Flow](#13.2).

Sources: [fdbserver/RestoreLoader.actor.cpp:633-716](), [fdbserver/RestoreApplier.actor.cpp:725-794](), [fdbclient/BackupContainer.cpp:112-133]()

## File Processing

The system processes different types of backup files, including traditional log files and range-partitioned log files generated by the `BackupWorker` [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:58-65]().

### Log File Processing

Log files contain transaction mutations. The system handles multiple log versions, including `BACKUP_AGENT_MLOG_VERSION` (2001), `PARTITIONED_MLOG_VERSION` (4110), and `RANGE_PARTITIONED_MLOG_VERSION` (5001) [fdbclient/include/fdbclient/BackupContainer.h:70-76]().

### Range File Processing

Range files contain key-value snapshots. These are processed to create set mutations. The system uses `KeyspaceSnapshotFile` metadata to track version ranges and file types (e.g., "rangefile" or "bulkdump") [fdbclient/include/fdbclient/BackupContainer.h:135-161]().

## Security and Encryption

Restore operations support encrypted backup data. The `AsyncFileEncrypted` class provides transparent decryption during the restore process, using an Initialization Vector (IV) derived from the filename to ensure security [fdbrpc/AsyncFileEncrypted.cpp:30-45]().

Sources: [fdbrpc/AsyncFileEncrypted.cpp:26-57](), [fdbclient/include/fdbclient/BackupContainer.h:81-82]()

---

# Page: Restore Roles

# Restore Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbserver/backupworker/BackupWorker.cpp](fdbserver/backupworker/BackupWorker.cpp)
- [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp](fdbserver/backupworker/BackupWorkerRangePartitioned.cpp)
- [fdbserver/core/BackupPartitionMap.cpp](fdbserver/core/BackupPartitionMap.cpp)
- [fdbserver/core/BackupProgress.cpp](fdbserver/core/BackupProgress.cpp)
- [fdbserver/core/include/fdbserver/core/BackupPartitionMap.h](fdbserver/core/include/fdbserver/core/BackupPartitionMap.h)
- [fdbserver/core/include/fdbserver/core/BackupProgress.h](fdbserver/core/include/fdbserver/core/BackupProgress.h)
- [fdbserver/core/include/fdbserver/core/BackupProgressTypes.h](fdbserver/core/include/fdbserver/core/BackupProgressTypes.h)
- [fdbserver/core/include/fdbserver/core/DataDistributorInterface.h](fdbserver/core/include/fdbserver/core/DataDistributorInterface.h)
- [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h](fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h)

</details>



## Purpose and Scope

This document describes the different roles in FoundationDB's restore system and their responsibilities. The restore system uses a distributed architecture where multiple worker processes are assigned specialized roles to parallelize the restoration of backup data. This process relies on coordination via the system keyspace and the exchange of partitioned mutation data.

## Role Types

The restore system defines four distinct roles, each with specific responsibilities in the restoration process. These roles are managed as specialized actors within the `RestoreWorker` process.

```mermaid
graph TB
    subgraph "Restore Role Hierarchy"
        Invalid["Invalid<br/>(RestoreRole::Invalid)"]
        Controller["Controller<br/>(RestoreRole::Controller)"]
        Loader["Loader<br/>(RestoreRole::Loader)"]
        Applier["Applier<br/>(RestoreRole::Applier)"]
    end
    
    subgraph "Core Actor Functions"
        Controller --> ControllerCore["startRestoreController()"]
        Loader --> LoaderCore["restoreLoaderCore()"]
        Applier --> ApplierCore["restoreApplierCore()"]
    end
    
    subgraph "Interface Types"
        Controller --> ControllerInt["RestoreControllerInterface"]
        Loader --> LoaderInt["RestoreLoaderInterface"]
        Applier --> ApplierInt["RestoreApplierInterface"]
    end
```

Sources: [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:59-60](), [fdbclient/SystemData.cpp:30-36]()

### RestoreController

The `RestoreController` role (often referred to as RestoreMaster in older documentation or high-level overviews) orchestrates the entire restore process. It runs on the worker that wins leader election and coordinates all other roles. The controller is responsible for:

- Managing the overall restore workflow and state machine.
- Distributing backup files (log and range files) to loader workers.
- Coordinating version batch processing to ensure consistency.
- Collecting samples and metrics from workers to monitor progress.
- Managing the restoration timeline and finalization.

The controller uses the `RestoreControllerInterface` to receive coordination signals and samples from loaders and appliers.

Sources: [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:45-61](), [fdbclient/include/fdbclient/SystemData.h:85-91]()

### RestoreLoader

The `RestoreLoader` role handles the heavy lifting of reading and parsing backup data. Loaders are responsible for:

- **Loading:** Reading backup files from storage containers (e.g., S3, Blobstore, or local filesystem).
- **Parsing:** Converting log files (`.log`) and range files (`.range`) into `MutationRef` objects.
- **Partitioning:** Distributing parsed mutations to the correct `RestoreApplier` based on the key ranges assigned to each applier.
- **Resource Management:** Managing memory and CPU usage during the parsing of large version batches.

```mermaid
graph LR
    subgraph "Loader Request Types"
        LoadFile["RestoreLoadFileRequest<br/>(loadFile)"]
        SendMutations["RestoreSendMutationsToAppliersRequest<br/>(sendMutations)"]
        InitBatch["RestoreVersionBatchRequest<br/>(initVersionBatch)"]
        FinishBatch["RestoreVersionBatchRequest<br/>(finishVersionBatch)"]
    end
    
    subgraph "Processing Functions"
        LoadFile --> HandleLoad["handleLoadFileRequest()"]
        SendMutations --> HandleSend["handleSendMutationsRequest()"]
        InitBatch --> HandleInit["handleInitVersionBatchRequest()"]
        FinishBatch --> HandleFinish["handleFinishVersionBatchRequest()"]
    end
```

Sources: [fdbserver/backupworker/BackupWorker.cpp:83-101](), [fdbclient/include/fdbclient/BackupContainer.h:72-76](), [fdbclient/BackupContainerFileSystem.cpp:146-158]()

### RestoreApplier

The `RestoreApplier` role applies mutations to the target database. Appliers are responsible for:

- **Receiving:** Collecting versioned mutations from multiple loaders.
- **Staging:** Organizing mutations for atomic application, ensuring that dependencies between versions are respected.
- **Applying:** Writing mutations to the FoundationDB cluster in transaction batches.
- **Rate Limiting:** Managing write throughput to avoid overwhelming the target cluster.

The applier ensures idempotency by tracking the versions already applied and handles the translation of atomic operations.

```mermaid
graph TB
    subgraph "Applier Request Flow"
        ReceiveMutations["RestoreSendVersionedMutationsRequest<br/>(sendMutationVector)"]
        ApplyToDB["RestoreVersionBatchRequest<br/>(applyToDB)"]
        UpdateRate["RestoreUpdateRateRequest<br/>(updateRate)"]
    end
    
    subgraph "Processing Pipeline"
        ReceiveMutations --> StageMutations["Stage Mutations<br/>(handleSendMutationVectorRequest)"]
        StageMutations --> PrecomputeResults["Precompute Results<br/>(precomputeMutationsResult)"]
        PrecomputeResults --> ApplyStaging["Apply Staging Keys<br/>(applyStagingKeys)"]
        ApplyToDB --> WriteDB["Write to Database<br/>(writeMutationsToDB)"]
        UpdateRate --> RateControl["Rate Control<br/>(handleUpdateRateRequest)"]
    end
```

Sources: [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:91-96](), [fdbclient/include/fdbclient/SystemData.h:93-101]()

### RestoreWorker

The `RestoreWorker` is the base process (a FoundationDB `Worker`) that can be recruited to perform any of the specialized restore roles. 

- **Registration:** Workers register their interfaces in the `\xff/restoreWorkers/` keyspace.
- **Leader Election:** Workers compete to become the `RestoreController` by attempting to write to the `\xff/restoreLeader` key.
- **Recruitment:** Non-leader workers wait for recruitment requests from the Controller to become Loaders or Appliers.

Sources: [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:130-147](), [fdbclient/SystemData.cpp:30-36]()

## Coordination via System Keyspace

The restore process is coordinated through specific keys in the system keyspace (`\xff` prefix). This allows the distributed roles to maintain a consistent view of the restore state.

| System Key / Range | Purpose |
|-------------------|---------|
| `\xff/restoreWorkers/` | Directory of available worker interfaces. |
| `\xff/restoreLeader` | The current RestoreController worker ID. |
| `\xff/restoreConfig` | Configuration parameters for the restore (e.g., target version, backup URL). |
| `\xff/restoreStatus` | Current progress and phase of the restore. |

Sources: [fdbclient/SystemData.cpp:30-32](), [fdbclient/include/fdbclient/SystemData.h:85-86]()

## Data Flow: Backup to Restore

The primary data flow moves from the `BackupContainer` through the `RestoreLoader` and finally to the `RestoreApplier`.

```mermaid
graph TB
    subgraph "Data Transformation Flow"
        Container["BackupContainer<br/>(S3/Blob/Filesystem)"]
        
        Container --> ReadFile["IBackupContainer::readFile()"]
        ReadFile --> Loader["RestoreLoader<br/>(Parse mutations)"]
        
        Loader --> Partition["Partition by KeyRange"]
        Partition --> Send["RestoreSendVersionedMutationsRequest"]
        
        Send --> Applier["RestoreApplier<br/>(Apply to DB)"]
        Applier --> FDB["Target FDB Cluster"]
    end
    
    subgraph "Code Entities"
        Container --- IBackupContainer["IBackupContainer.h"]
        Loader --- BackupWorker["BackupWorker.cpp"]
        Applier --- BackupPartitionMap["BackupPartitionMap.h"]
    end
```

Sources: [fdbclient/include/fdbclient/BackupContainer.h:46-65](), [fdbclient/BackupContainer.cpp:42-59](), [fdbserver/core/include/fdbserver/core/BackupPartitionMap.h:29-40]()

## Resource and Performance Knobs

The behavior of restore roles is heavily influenced by `ClientKnobs`. These parameters control chunk sizes, timeouts, and memory limits during the restore process.

- `BACKUP_MANIFEST_WRITE_CHUNK_SIZE`: Controls the size of data chunks when writing to backup files, used by loaders when interacting with containers [fdbclient/BackupContainer.cpp:55]().
- `BACKUP_LOCK_BYTES`: Limits the memory used for buffering mutations in the loader/applier pipeline [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:130]().
- `BACKUP_GET_RANGE_LIMIT_BYTES`: Defines the maximum size of a single range read from the backup container [fdbclient/include/fdbclient/Knobs.h:164]().

Sources: [fdbclient/ClientKnobs.cpp:143-186](), [fdbclient/include/fdbclient/Knobs.h:159-186]()

---

# Page: Restore Process Flow

# Restore Process Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/flow/DirectoryLayer.cpp](bindings/flow/DirectoryLayer.cpp)
- [bindings/flow/fdb_flow.cpp](bindings/flow/fdb_flow.cpp)
- [bindings/flow/tester/DirectoryTester.cpp](bindings/flow/tester/DirectoryTester.cpp)
- [bindings/flow/tester/Tester.cpp](bindings/flow/tester/Tester.cpp)
- [bindings/flow/tester/Tester.h](bindings/flow/tester/Tester.h)
- [design/backup.md](design/backup.md)
- [design/backup_v2_partitioned_logs.md](design/backup_v2_partitioned_logs.md)
- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [design/idempotency_ids.md](design/idempotency_ids.md)
- [design/recovery-internals.md](design/recovery-internals.md)
- [design/s3-checksumming.md](design/s3-checksumming.md)
- [design/tlog-spilling.md.html](design/tlog-spilling.md.html)
- [documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png](documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png)
- [documentation/sphinx/source/images/FDB_read_path.png](documentation/sphinx/source/images/FDB_read_path.png)
- [documentation/sphinx/source/images/FDB_write_path.png](documentation/sphinx/source/images/FDB_write_path.png)
- [documentation/sphinx/source/read-write-path.rst](documentation/sphinx/source/read-write-path.rst)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/IdempotencyId.cpp](fdbclient/IdempotencyId.cpp)
- [fdbclient/MutationLogReader.cpp](fdbclient/MutationLogReader.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/BuildIdempotencyIdMutations.h](fdbclient/include/fdbclient/BuildIdempotencyIdMutations.h)
- [fdbclient/include/fdbclient/IdempotencyId.h](fdbclient/include/fdbclient/IdempotencyId.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbclient/include/fdbclient/StorageWiggleMetrics.h](fdbclient/include/fdbclient/StorageWiggleMetrics.h)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/AsyncFileNonDurable.cpp](fdbrpc/AsyncFileNonDurable.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbrpc/include/fdbrpc/AsyncFileNonDurable.h](fdbrpc/include/fdbrpc/AsyncFileNonDurable.h)
- [flow/TLSConfig.cpp](flow/TLSConfig.cpp)

</details>



The restore process in FoundationDB is a multi-phase, distributed operation that reconstructs a database from backup files. This page details the flow of version selection, the application of range and log files, and the mechanisms ensuring idempotency and data validation.

## Overview

The restore process is coordinated by a `RestoreController` and executed by `RestoreLoader` and `RestoreApplier` workers. The process operates in discrete version batches, enabling parallel processing and checkpointing for large datasets.

### High-Level Process Flow

The following diagram illustrates the transition from a restore request to a completed database state, mapping natural language phases to the underlying code entities.

```mermaid
graph TD
    Start["Restore Request Initiated"] --> Init["Initialization Phase"]
    Init --> CC["RestoreController<br/>(fdbserver/RestoreController.actor.cpp)"]
    CC --> Recruit["Recruit Workers<br/>RestoreRecruitRoleRequest"]
    
    Recruit --> Load["Loading Phase<br/>RestoreLoader<br/>(fdbserver/RestoreLoader.actor.cpp)"]
    Load --> Parse["Parse Backup Files<br/>parseLogFileToMutationsOnLoader()"]
    
    Parse --> Send["Sending Phase<br/>RestoreSendVersionedMutationsRequest"]
    Send --> Applier["RestoreApplier<br/>(fdbserver/RestoreApplier.actor.cpp)"]
    
    Applier --> Apply["Applying Phase<br/>applyStagingKeysBatch()"]
    Apply --> NextBatch{"More Batches?"}
    NextBatch -->|Yes| Load
    NextBatch -->|No| Complete["Completion Phase"]
```
Sources: [fdbserver/RestoreLoader.actor.cpp:242-322](), [fdbserver/RestoreApplier.actor.cpp:47-110](), [fdbserver/RestoreWorker.actor.cpp:231-275]()

## Version Selection and Batching

Restore operations are divided into `Version Batches`. A batch represents a specific range of versions from the backup.

1.  **Version Identification**: The `RestoreController` identifies the `minRestorableVersion` and `maxRestorableVersion` by inspecting the `BackupContainer` [fdbclient/include/fdbclient/BackupContainer.h:184-190]().
2.  **Batch Splitting**: The total version range is split into batches based on `CLIENT_KNOBS->RESTORE_VERSIONBATCH_UNIT` to prevent memory exhaustion on loaders and appliers.
3.  **Idempotency**: Each batch is assigned a unique ID. If a worker fails, the `RestoreController` can restart the batch. The `RestoreApplier` ensures idempotency by checking the version of the data currently in the destination database before applying mutations.

Sources: [fdbclient/include/fdbclient/BackupContainer.h:184-190](), [fdbserver/RestoreRoleCommon.actor.cpp:55-78]()

## Data Flow: From Files to Mutations

The data flow bridges the gap between raw files in a `BackupContainer` (like S3 or local disk) and the staging keys applied to the database.

```mermaid
graph TD
    subgraph "Container Space"
        RF["Range Files (.range)"]
        LF["Log Files (.log)"]
    end

    subgraph "Loader Entity (RestoreLoader)"
        LP["LoadingParam<br/>(fdbserver/RestoreLoader.actor.cpp)"]
        VM["VersionedMutationsMap<br/>(LogMessageVersion -> MutationsVec)"]
    end

    subgraph "Applier Entity (RestoreApplier)"
        SK["StagingKey<br/>(fdbserver/RestoreApplier.actor.cpp)"]
        DB["Target Database"]
    end

    RF -->|Read| LP
    LF -->|Read| LP
    LP -->|Parse| VM
    VM -->|Shuffle/Send| SK
    SK -->|Commit| DB
```

### 1. Loading and Parsing
The `RestoreLoader` receives a `RestoreLoadFileRequest`. It uses `BackupContainerFileSystem` to read files [fdbclient/BackupContainerFileSystem.cpp:41-128]().
*   **Range Files**: Contain a snapshot of the database at a specific version. Parsed via `_parseRangeFileToMutationsOnLoader()` [fdbserver/RestoreLoader.actor.cpp:633-716]().
*   **Log Files**: Contain mutations (SET/CLEAR) that occurred between versions. Parsed via `parsePartitionedLogFileOnLoader()` [fdbserver/RestoreLoader.actor.cpp:632-716]().

### 2. Mutation Transfer
Loaders sort mutations by key and version, then dispatch them to the appropriate `RestoreApplier` based on the key range assigned to that applier. This is done via `RestoreSendVersionedMutationsRequest`.

Sources: [fdbserver/RestoreLoader.actor.cpp:96-240](), [fdbserver/RestoreApplier.actor.cpp:118-203](), [fdbclient/BackupContainerFileSystem.cpp:41-128]()

## Application and Validation

### Staging and Precomputation
The `RestoreApplier` does not apply mutations directly to the database as they arrive. Instead, it buffers them in `ApplierBatchData`.
1.  **Precomputation**: The applier runs `precomputeMutationsResult()` to collapse multiple mutations on the same key into a single final value for that version batch [fdbserver/RestoreApplier.actor.cpp:725-794]().
2.  **Staging Keys**: Results are stored in a `StagingKey` structure, which includes the key, value, and the type of operation (e.g., SET, CLEAR_RANGE) [fdbserver/RestoreApplier.actor.cpp:365-486]().

### Writing to Database
The final step is `applyStagingKeys()`. The applier opens a transaction and writes the precomputed values.
*   **Conflict Handling**: To avoid conflicts with other appliers, each applier handles a non-overlapping key range.
*   **Idempotency via IdempotencyId**: For transactions that might fail and retry, FDB uses `IdempotencyId` to ensure that a commit is not applied twice if the client loses the connection but the commit actually succeeded [fdbclient/IdempotencyId.cpp:28-75]().

### Data Validation
Validation occurs at multiple levels:
*   **File Checksums**: Log and range files include block-level checksums verified during parsing.
*   **Manifest Verification**: The `readKeyspaceSnapshot` function verifies that all files listed in the backup manifest are present and have the correct size [fdbclient/BackupContainerFileSystem.cpp:41-128]().
*   **Version Consistency**: The `RestoreController` ensures that the mutation log is contiguous from the snapshot version to the target restore version.

Sources: [fdbserver/RestoreApplier.actor.cpp:598-653](), [fdbclient/IdempotencyId.cpp:28-75](), [fdbclient/BackupContainerFileSystem.cpp:41-128]()

## Resource Management

Loaders and Appliers monitor system resources to prevent the restore from impacting cluster stability.
*   **CPU Scheduling**: The `dispatchRequests()` function checks `cpuUsage` against `TARGET_CPU` before starting new parsing tasks [fdbserver/RestoreLoader.actor.cpp:96-240]().
*   **Memory Throttling**: If `isSchedulable()` returns false (due to high memory pressure), the worker delays processing the next `LoadingParam` [fdbserver/RestoreRoleCommon.actor.cpp:114-153]().

Sources: [fdbserver/RestoreLoader.actor.cpp:96-240](), [fdbserver/RestoreRoleCommon.actor.cpp:114-161]()

---

# Page: Data Modeling and Layers

# Data Modeling and Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/flow/Tuple.cpp](bindings/flow/Tuple.cpp)
- [bindings/flow/Tuple.h](bindings/flow/Tuple.h)
- [bindings/java/README.md](bindings/java/README.md)
- [bindings/java/src/main/com/apple/foundationdb/tuple/IterableComparator.java](bindings/java/src/main/com/apple/foundationdb/tuple/IterableComparator.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java](bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java)
- [design/special-key-space.md](design/special-key-space.md)
- [design/tuple.md](design/tuple.md)
- [documentation/sphinx/source/class-scheduling-go.rst](documentation/sphinx/source/class-scheduling-go.rst)
- [documentation/sphinx/source/class-scheduling-java.rst](documentation/sphinx/source/class-scheduling-java.rst)
- [documentation/sphinx/source/class-scheduling-ruby.rst](documentation/sphinx/source/class-scheduling-ruby.rst)
- [documentation/sphinx/source/class-scheduling.rst](documentation/sphinx/source/class-scheduling.rst)
- [documentation/sphinx/source/hierarchical-documents-java.rst](documentation/sphinx/source/hierarchical-documents-java.rst)
- [documentation/sphinx/source/multimaps-java.rst](documentation/sphinx/source/multimaps-java.rst)
- [documentation/sphinx/source/priority-queues-java.rst](documentation/sphinx/source/priority-queues-java.rst)
- [documentation/sphinx/source/simple-indexes-java.rst](documentation/sphinx/source/simple-indexes-java.rst)
- [documentation/sphinx/source/tables-java.rst](documentation/sphinx/source/tables-java.rst)
- [documentation/sphinx/source/vector-java.rst](documentation/sphinx/source/vector-java.rst)
- [fdbclient/Tuple.cpp](fdbclient/Tuple.cpp)
- [fdbclient/include/fdbclient/Tuple.h](fdbclient/include/fdbclient/Tuple.h)

</details>



FoundationDB is a minimalist ordered key-value store that provides a foundation for building higher-level data models. While the core engine operates on raw byte strings, the **Layers** concept allows developers to represent structured data (like tables, documents, or graphs) by mapping them to the global key-value space. This page provides an overview of the foundational layers and patterns used to model data in FoundationDB.

### Core Modeling Philosophy

FoundationDB follows a "no-schema" approach at the storage level. All structure is imposed by the client using common conventions. The primary tools for this are the **Tuple layer** for structured key encoding and the **Directory layer** for managing namespaces.

## Mapping Concepts to Code

The following diagram illustrates how natural language data concepts are translated into specific FoundationDB code entities across the C++ core and language bindings.

### Concept Mapping: From Data to Bytes
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Record/Object"]
        B["Hierarchy/Namespace"]
        C["Unique Identifier"]
    end

    subgraph "Code Entity Space"
        D["struct Tuple"]
        E["class DirectoryLayer"]
        F["struct Versionstamp"]
    end

    A -->|"Encoded by"| D
    B -->|"Managed by"| E
    C -->|"Generated by"| F

    D --- G["fdbclient/Tuple.h"]
    E --- H["fdbclient/DirectoryLayer.h"]
    F --- I["fdbclient/TupleVersionstamp.h"]
```
Sources: [fdbclient/include/fdbclient/Tuple.h:30-70](), [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java:88-150]()

## Tuple and Subspace Layer

The **Tuple layer** is the fundamental building block for data modeling. It provides a platform-independent way to encode a sequence of typed elements (integers, strings, UUIDs, etc.) into a single byte string that preserves a natural sort order [design/tuple.md:1-8]().

*   **Ordered Encoding**: Tuples ensure that `('a', 1)` sorts before `('a', 2)`, which is critical for range scans [design/tuple.md:62-82]().
*   **Subspaces**: A `Subspace` represents a region of the keyspace defined by a prefix. It uses the Tuple layer to "pack" and "unpack" keys within that prefix [documentation/sphinx/source/class-scheduling.rst:99-105]().
*   **Versionstamps**: Special 12-byte identifiers that include the database's commit version, allowing for monotonic, conflict-free ordering of entries [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java:27-41]().

For details on binary formats and cross-language consistency, see [Tuple and Subspace Layer](#14.1).

Sources: [fdbclient/Tuple.cpp:64-94](), [design/tuple.md:1-120](), [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java:88-110]()

## Directory Layer and Application Recipes

While Subspaces provide manual prefixing, the **Directory Layer** provides a dynamic, hierarchical namespace management system. It maps long, human-readable paths (e.g., `/app/users/profiles`) to short, integer-based prefixes to save space and improve performance [documentation/sphinx/source/class-scheduling.rst:90-98]().

### Application Recipes
FoundationDB provides "recipes" or patterns for common data structures implemented on top of Tuples and Subspaces:
*   **Indexes**: Mapping values back to primary keys [documentation/sphinx/source/class-scheduling.rst:75-85]().
*   **Queues**: Using Tuples with Versionstamps to create high-concurrency task queues.
*   **Tables & Vectors**: Representing relational-style rows or ordered arrays.

For details on namespace management and language-specific implementations, see [Directory Layer and Application Recipes](#14.2).

Sources: [documentation/sphinx/source/class-scheduling.rst:56-105](), [documentation/sphinx/source/class-scheduling-go.rst:125-162]()

## Special Key Space

FoundationDB reserves a specific range of keys (prefixed with `\xff`) for system metadata and client-side introspection. The **Special Key Space** framework allows the client to query internal state—such as transaction conflict ranges or cluster status—using standard `get` and `getRange` operations [design/special-key-space.md:1-17]().

### Special Key Mapping
```mermaid
graph LR
    subgraph "Special Key Range"
        SK["\xff\xff/"]
    end

    subgraph "Internal Provider"
        SJ["StatusJson"]
        CK["ConflictingKeys"]
        DD["DataDistributionStats"]
    end

    SK -->|"\xff\xff/status/json"| SJ
    SK -->|"\xff\xff/transaction/conflicting_keys/"| CK
    SK -->|"\xff\xff/metrics/data_distribution_stats/"| DD
```
Sources: [design/special-key-space.md:5-10](), [design/special-key-space.md:86-92]()

## Child Pages
- [Tuple and Subspace Layer](#14.1)
- [Directory Layer and Application Recipes](#14.2)

---

# Page: Tuple and Subspace Layer

# Tuple and Subspace Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/flow/Tuple.cpp](bindings/flow/Tuple.cpp)
- [bindings/flow/Tuple.h](bindings/flow/Tuple.h)
- [bindings/go/src/_stacktester/directory.go](bindings/go/src/_stacktester/directory.go)
- [bindings/go/src/fdb/directory/allocator.go](bindings/go/src/fdb/directory/allocator.go)
- [bindings/go/src/fdb/directory/directory.go](bindings/go/src/fdb/directory/directory.go)
- [bindings/go/src/fdb/directory/node.go](bindings/go/src/fdb/directory/node.go)
- [bindings/go/src/fdb/subspace/subspace.go](bindings/go/src/fdb/subspace/subspace.go)
- [bindings/go/src/fdb/subspace/subspace_test.go](bindings/go/src/fdb/subspace/subspace_test.go)
- [bindings/go/src/fdb/tuple/testdata/tuples.golden](bindings/go/src/fdb/tuple/testdata/tuples.golden)
- [bindings/go/src/fdb/tuple/tuple.go](bindings/go/src/fdb/tuple/tuple.go)
- [bindings/go/src/fdb/tuple/tuple_test.go](bindings/go/src/fdb/tuple/tuple_test.go)
- [bindings/java/README.md](bindings/java/README.md)
- [bindings/java/src/main/com/apple/foundationdb/KeySelector.java](bindings/java/src/main/com/apple/foundationdb/KeySelector.java)
- [bindings/java/src/main/com/apple/foundationdb/Transaction.java](bindings/java/src/main/com/apple/foundationdb/Transaction.java)
- [bindings/java/src/main/com/apple/foundationdb/directory/DirectoryLayer.java](bindings/java/src/main/com/apple/foundationdb/directory/DirectoryLayer.java)
- [bindings/java/src/main/com/apple/foundationdb/directory/DirectoryPartition.java](bindings/java/src/main/com/apple/foundationdb/directory/DirectoryPartition.java)
- [bindings/java/src/main/com/apple/foundationdb/directory/package-info.java](bindings/java/src/main/com/apple/foundationdb/directory/package-info.java)
- [bindings/java/src/main/com/apple/foundationdb/package-info.java](bindings/java/src/main/com/apple/foundationdb/package-info.java)
- [bindings/java/src/main/com/apple/foundationdb/subspace/Subspace.java](bindings/java/src/main/com/apple/foundationdb/subspace/Subspace.java)
- [bindings/java/src/main/com/apple/foundationdb/subspace/package-info.java](bindings/java/src/main/com/apple/foundationdb/subspace/package-info.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/IterableComparator.java](bindings/java/src/main/com/apple/foundationdb/tuple/IterableComparator.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/StringUtil.java](bindings/java/src/main/com/apple/foundationdb/tuple/StringUtil.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/Tuple.java](bindings/java/src/main/com/apple/foundationdb/tuple/Tuple.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java](bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java](bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java)
- [bindings/java/src/main/com/apple/foundationdb/tuple/package-info.java](bindings/java/src/main/com/apple/foundationdb/tuple/package-info.java)
- [bindings/java/src/test/com/apple/foundationdb/test/TuplePerformanceTest.java](bindings/java/src/test/com/apple/foundationdb/test/TuplePerformanceTest.java)
- [design/special-key-space.md](design/special-key-space.md)
- [design/tuple.md](design/tuple.md)
- [fdbclient/Tuple.cpp](fdbclient/Tuple.cpp)
- [fdbclient/include/fdbclient/Tuple.h](fdbclient/include/fdbclient/Tuple.h)

</details>



The **Tuple and Subspace Layer** provides a standardized way to encode multi-element data structures into binary keys for FoundationDB. By mapping high-level types (integers, strings, UUIDs, nested lists) into a byte-comparable format, this layer ensures that the lexicographical sort order of encoded keys matches the logical sort order of the tuples themselves [bindings/go/src/fdb/tuple/tuple.go:23-27]().

## Overview and Purpose

FoundationDB is a ordered key-value store. To build structured data models (like tables, indexes, or document stores), applications need to map complex objects to flat keys. The Tuple layer provides:
- **Type Safety**: Maps native language types to specific type-coded binary segments [design/tuple.md:1-3]().
- **Ordering**: Ensures that `(1, 10)` sorts before `(1, 2)` if using descending logic, or more generally, that elements are compared index-by-index [bindings/java/src/main/com/apple/foundationdb/tuple/Tuple.java:37-41]().
- **Namespacing**: The **Subspace** abstraction uses a constant prefix (itself a Tuple) to isolate different logical regions of the database [bindings/go/src/fdb/subspace/subspace.go:23-27]().

## Binary Encoding Format

The encoding uses a "Typecode" prefix for every element. This allows the decoder to determine the type and length of the following data without an external schema [design/tuple.md:3-8]().

### Common Typecodes
| Type | Typecode | Encoding Logic |
| :--- | :--- | :--- |
| **Null** | `0x00` | 0 bytes [design/tuple.md:12](). |
| **Byte String** | `0x01` | Null-terminated; internal `0x00` escaped as `0x00 0xFF` [design/tuple.md:18-20](). |
| **UTF-8 String** | `0x02` | Same as Byte String after UTF-8 encoding [design/tuple.md:28-30](). |
| **Nested Tuple** | `0x05` | Recursively packed; nulls inside become `0x00 0xFF` [design/tuple.md:46-48](). |
| **Integer (Zero)** | `0x14` | Single byte [design/tuple.md:71](). |
| **Pos. Integer** | `0x15`-`0x1c` | Big-endian; code indicates byte length (1-8) [design/tuple.md:72-77](). |
| **Neg. Integer** | `0x0c`-`0x13` | Big-endian one’s complement [design/tuple.md:80](). |
| **Float/Double** | `0x20`/`0x21` | IEEE 754 with sign-bit flipping for correct sorting [design/tuple.md:96-110](). |
| **Versionstamp** | `0x33` | 12 bytes (10-byte transaction version + 2-byte user version) [bindings/go/src/fdb/tuple/tuple.go:128-131](). |

### Floating Point Transformation
To ensure `-1.0 < 0.5 < 1.0` in a raw byte comparison, the layer transforms IEEE bits:
1. If the number is negative, flip all bits [fdbclient/Tuple.cpp:53-58]().
2. If the number is positive, flip only the sign bit [fdbclient/Tuple.cpp:60-61]().

**Sources:** [design/tuple.md:10-150](), [fdbclient/Tuple.cpp:24-82](), [bindings/go/src/fdb/tuple/tuple.go:162-177]()

---

## Code Entity Space: Encoding Logic

The following diagram illustrates how the native `Tuple` objects in C++ and Java interface with the underlying byte buffers and encoding rules.

### Tuple Packing Architecture
```mermaid
graph TD
    subgraph "Language Bindings"
        JTuple["Java: Tuple.java"]
        GoTuple["Go: tuple.go"]
        CPPTuple["C++: Tuple.cpp"]
    end

    subgraph "Encoding Core"
        JUtil["TupleUtil.java: EncodeState"]
        CUtil["Tuple::append() methods"]
    end

    JTuple -- "addObject()" --> JUtil
    GoTuple -- "Pack()" --> GPacker["packer struct"]
    CPPTuple -- "append()" --> CUtil

    JUtil -- "Typecodes" --> Binary["Binary Key (\x02String\x00\x15\x01...)"]
    GPacker -- "Typecodes" --> Binary
    CUtil -- "Typecodes" --> Binary

    style Binary stroke-width:4px
```
**Sources:** [bindings/java/src/main/com/apple/foundationdb/tuple/Tuple.java:120-151](), [fdbclient/Tuple.cpp:169-230](), [bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java:102-165](), [bindings/go/src/fdb/tuple/tuple.go:212-230]()

---

## Subspace Abstraction

A `Subspace` represents a region of the keyspace defined by a prefix. It is a wrapper around a raw byte array that simplifies the creation of keys within that prefix [bindings/go/src/fdb/subspace/subspace.go:44-46]().

### Key Operations
- **Pack**: Appends a Tuple to the subspace prefix [bindings/java/src/main/com/apple/foundationdb/subspace/Subspace.java:198-200]().
- **Unpack**: Validates that a key belongs to the subspace and strips the prefix to return the original Tuple [bindings/go/src/fdb/subspace/subspace.go:133-139]().
- **Range**: Returns the start and end keys representing all possible keys inside the subspace [bindings/java/src/main/com/apple/foundationdb/subspace/Subspace.java:214-216]().

### Subspace Hierarchy
```mermaid
graph LR
    Root["Subspace(rawPrefix='')"]
    Users["Subspace('users')"]
    SpecificUser["Subspace('users', 123)"]

    Root -- "get('users')" --> Users
    Users -- "get(123)" --> SpecificUser
    
    SpecificUser -- "pack('metadata')" --> FinalKey["'users' + \x15\x7B + 'metadata'"]

    classDef code font-family:monospace
    class Root,Users,SpecificUser,FinalKey code
```
**Sources:** [bindings/java/src/main/com/apple/foundationdb/subspace/Subspace.java:145-158](), [bindings/go/src/fdb/subspace/subspace.go:117-127]()

---

## Versionstamps

Versionstamps allow an application to embed the commit version of a transaction directly into a key or value. This is critical for creating monotonically increasing sequences without contention [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java:28-38]().

### Structure
A `Versionstamp` is 12 bytes [bindings/go/src/fdb/tuple/tuple.go:140]():
1. **Transaction Version (10 bytes)**: Assigned by the database at commit time [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java:29-31]().
2. **User Version (2 bytes)**: Assigned by the client to order multiple versionstamped mutations within a single transaction [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java:36-38]().

### Incomplete Versionstamps
When a client creates a mutation, it doesn't know the commit version yet. It uses an **Incomplete Versionstamp** (where the first 10 bytes are `0xFF`) [bindings/go/src/fdb/tuple/tuple.go:138-144]().
The Tuple layer tracks the offset of this `0xFF` marker during packing. This offset is then passed to the `SET_VERSIONSTAMPED_KEY` mutation, telling FoundationDB where to overwrite the transaction version [bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java:209-214]().

### Data Flow: Versionstamp Embedding
```mermaid
sequenceDiagram
    participant Client
    participant TupleLayer
    participant FDB_Proxy

    Client->>TupleLayer: Tuple.from("logs", Versionstamp.incomplete(1))
    TupleLayer->>TupleLayer: pack() & find offset of 0xFF...
    TupleLayer-->>Client: packedBytes, offset=5
    Client->>FDB_Proxy: mutate(SET_VERSIONSTAMPED_KEY, packedBytes, offset)
    Note over FDB_Proxy: Transaction Commits
    FDB_Proxy->>FDB_Proxy: Replace bytes [5:15] with commit version
    FDB_Proxy->>Storage: Store final key
```
**Sources:** [bindings/java/src/main/com/apple/foundationdb/tuple/Versionstamp.java:59-77](), [bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java:105-112](), [bindings/go/src/fdb/tuple/tuple.go:142-160]()

## Cross-Language Consistency

The Tuple layer is designed to be identical across all language bindings (C++, Java, Go, Python, etc.). This ensures that a key written by a Go service can be correctly unpacked and interpreted by a Java service [design/tuple.md:3-5]().

1. **Big-Endianness**: All integers and lengths are encoded in big-endian to match lexicographical byte sorting [bindings/java/src/main/com/apple/foundationdb/tuple/TupleUtil.java:109]().
2. **Standardized Typecodes**: The registry in `design/tuple.md` serves as the source of truth for all implementations [design/tuple.md:1-2]().
3. **Null Escaping**: The specific use of `0x00 0xFF` to escape null bytes within strings and nested tuples is consistent across implementations to prevent premature termination during decoding [design/tuple.md:20-24]().

**Sources:** [design/tuple.md:50-52](), [bindings/go/src/fdb/tuple/tuple.go:32-37](), [fdbclient/Tuple.cpp:100-135]()

---

# Page: Directory Layer and Application Recipes

# Directory Layer and Application Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/bindingtester/__init__.py](bindings/bindingtester/__init__.py)
- [bindings/bindingtester/bindingtester.py](bindings/bindingtester/bindingtester.py)
- [bindings/bindingtester/tests/__init__.py](bindings/bindingtester/tests/__init__.py)
- [bindings/bindingtester/tests/directory.py](bindings/bindingtester/tests/directory.py)
- [bindings/bindingtester/tests/directory_hca.py](bindings/bindingtester/tests/directory_hca.py)
- [bindings/bindingtester/tests/directory_state_tree.py](bindings/bindingtester/tests/directory_state_tree.py)
- [bindings/bindingtester/tests/directory_util.py](bindings/bindingtester/tests/directory_util.py)
- [bindings/bindingtester/tests/scripted.py](bindings/bindingtester/tests/scripted.py)
- [bindings/bindingtester/tests/test_util.py](bindings/bindingtester/tests/test_util.py)
- [bindings/bindingtester/tests/tuple.py](bindings/bindingtester/tests/tuple.py)
- [bindings/bindingtester/util.py](bindings/bindingtester/util.py)
- [bindings/c/generate_asm.py](bindings/c/generate_asm.py)
- [bindings/c/test/txn_size_test.c](bindings/c/test/txn_size_test.c)
- [bindings/c/test/unit/unit_tests_version_510.cpp](bindings/c/test/unit/unit_tests_version_510.cpp)
- [bindings/java/src/main/com/apple/foundationdb/JNIUtil.java](bindings/java/src/main/com/apple/foundationdb/JNIUtil.java)
- [bindings/python/fdb/locality.py](bindings/python/fdb/locality.py)
- [bindings/python/fdb/subspace_impl.py](bindings/python/fdb/subspace_impl.py)
- [bindings/python/fdb/tuple.py](bindings/python/fdb/tuple.py)
- [bindings/python/tests/size_limit_tests.py](bindings/python/tests/size_limit_tests.py)
- [bindings/ruby/tests/directory_extension.rb](bindings/ruby/tests/directory_extension.rb)
- [documentation/sphinx/source/class-scheduling-go.rst](documentation/sphinx/source/class-scheduling-go.rst)
- [documentation/sphinx/source/class-scheduling-java.rst](documentation/sphinx/source/class-scheduling-java.rst)
- [documentation/sphinx/source/class-scheduling-ruby.rst](documentation/sphinx/source/class-scheduling-ruby.rst)
- [documentation/sphinx/source/class-scheduling.rst](documentation/sphinx/source/class-scheduling.rst)
- [documentation/sphinx/source/global-configuration.rst](documentation/sphinx/source/global-configuration.rst)
- [documentation/sphinx/source/hierarchical-documents-java.rst](documentation/sphinx/source/hierarchical-documents-java.rst)
- [documentation/sphinx/source/multimaps-java.rst](documentation/sphinx/source/multimaps-java.rst)
- [documentation/sphinx/source/priority-queues-java.rst](documentation/sphinx/source/priority-queues-java.rst)
- [documentation/sphinx/source/simple-indexes-java.rst](documentation/sphinx/source/simple-indexes-java.rst)
- [documentation/sphinx/source/tables-java.rst](documentation/sphinx/source/tables-java.rst)
- [documentation/sphinx/source/vector-java.rst](documentation/sphinx/source/vector-java.rst)
- [documentation/tutorial/CMakeLists.txt](documentation/tutorial/CMakeLists.txt)
- [documentation/tutorial/dining_philosophers.actor.cpp](documentation/tutorial/dining_philosophers.actor.cpp)
- [documentation/tutorial/make_h2o.actor.cpp](documentation/tutorial/make_h2o.actor.cpp)
- [documentation/tutorial/play.actor.cpp](documentation/tutorial/play.actor.cpp)
- [documentation/tutorial/play_network.actor.cpp](documentation/tutorial/play_network.actor.cpp)
- [documentation/tutorial/print_in_order.actor.cpp](documentation/tutorial/print_in_order.actor.cpp)
- [documentation/tutorial/tutorial.actor.cpp](documentation/tutorial/tutorial.actor.cpp)
- [fdbclient/GlobalConfig.cpp](fdbclient/GlobalConfig.cpp)
- [fdbclient/StackLineage.cpp](fdbclient/StackLineage.cpp)
- [fdbrpc/include/fdbrpc/ActorFuzz.h](fdbrpc/include/fdbrpc/ActorFuzz.h)

</details>



The Directory Layer and Application Recipes provide high-level abstractions for managing hierarchical namespaces and common data structures (queues, vectors, tables) on top of FoundationDB's core key-value store. These layers are implemented across all major language bindings (Python, Java, Go, Ruby) to ensure cross-language compatibility and developer productivity.

## 1. The Directory Layer

The Directory Layer is a tool for managing a hierarchical namespace. It provides a way to create and manage "directories" (represented as `Subspaces`) while automatically managing the underlying byte prefixes to keep keys short and efficient.

### 1.1 Hierarchical Namespace Management
The Directory Layer maps a path (a tuple of strings) to a short, unique byte prefix. This mapping is stored in a special area of the database. When a directory is created, the layer allocates a prefix (using a High Contention Allocator) and records the metadata in the directory subspace [bindings/bindingtester/tests/directory.py:36-45]().

### 1.2 Key Components and Data Flow
The implementation involves several moving parts to ensure consistency and performance:

*   **DirectorySubspace**: Represents a specific directory in the hierarchy. It behaves like a standard `Subspace` but is managed by the directory layer [bindings/bindingtester/tests/directory.py:47-57]().
*   **High Contention Allocator (HCA)**: A specialized algorithm used by the Directory Layer to allocate short prefixes (integers encoded as bytes) without creating a single-key bottleneck. It uses a windowed approach to distribute increments across multiple keys [bindings/bindingtester/tests/directory_util.py:148-169]().
*   **DirectoryStateTreeNode**: A representation used in the binding tester to track the expected state of the directory hierarchy, including whether a node is a directory, a subspace, or a partition [bindings/bindingtester/tests/directory_state_tree.py:29-67]().

### 1.3 Directory Layer Operations
The following diagram illustrates the relationship between the logical directory path and the physical key-value representation.

**Diagram: Directory Path to Physical Prefix Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Logical Space"
        Path["Path: ('users', 'john', 'settings')"]
    end

    subgraph "Code Entity Space (Directory Layer)"
        DL["DirectoryLayer (bindings/python/fdb/directory_impl.py)"]
        HCA["HighContentionAllocator (bindings/bindingtester/tests/directory_util.py)"]
        DS["DirectorySubspace"]
    end

    subgraph "FoundationDB Storage"
        NodeMetadata["\xfe / Path Metadata"]
        DataPrefix["Prefix: \x15\x42"]
    end

    Path --> DL
    DL -->|Check Metadata| NodeMetadata
    DL -->|Allocate if New| HCA
    HCA -->|Returns Short ID| DataPrefix
    DL -->|Returns| DS
    DS -->|Packs keys with| DataPrefix
```
Sources: [bindings/bindingtester/tests/directory.py:85-104](), [bindings/bindingtester/tests/directory_util.py:148-152](), [documentation/sphinx/source/class-scheduling.rst:91-105]()

## 2. Application Recipes

FoundationDB provides "recipes"—standard patterns for implementing common data structures using the Tuple and Subspace layers.

### 2.1 The Tuple Layer
The Tuple Layer is the foundation for most recipes. It provides a cross-language binary encoding for various data types (integers, strings, bytes, UUIDs, and nested tuples) while maintaining a sort order that matches the logical order of the elements [bindings/python/fdb/tuple.py:36-50]().

| Type | Code (Hex) | Description |
| :--- | :--- | :--- |
| `NULL` | `0x00` | Represents a null value |
| `BYTES` | `0x01` | Arbitrary byte string |
| `STRING` | `0x02` | UTF-8 encoded string |
| `INT` | `0x14` | Variable-length integer (0x14 is zero) |
| `VERSIONSTAMP`| `0x33` | 12-byte unique versionstamp |

Sources: [bindings/python/fdb/tuple.py:36-50](), [bindings/bindingtester/tests/test_util.py:78-120]()

### 2.2 Common Recipes

#### 2.2.1 Class Scheduling (Table Pattern)
The class scheduling tutorial demonstrates a "Table" pattern where tuples are used to represent rows and indexes.
*   **Data Model**: `('attends', studentID, class)` = `''` [documentation/sphinx/source/class-scheduling.rst:75-86]().
*   **Atomicity**: Uses `db.Transact` (Go) or `@fdb.transactional` (Python) to ensure that operations like signing up for a class (checking availability and incrementing count) are atomic [documentation/sphinx/source/class-scheduling-go.rst:166-172](), [documentation/sphinx/source/class-scheduling.rst:109-114]().

#### 2.2.2 High Contention Allocator (Queue/Counter Pattern)
The HCA is a recipe itself, designed to handle high-frequency allocations. It tracks "counters" and "recent" allocations in a specific subspace to avoid transaction conflicts on a single global counter [bindings/bindingtester/tests/directory_util.py:148-152]().

**Diagram: High Contention Allocator Flow**
```mermaid
graph LR
    subgraph "Transaction Context"
        TX["fdb.Transaction"]
    end

    subgraph "HCA Logic (directory_util.py)"
        Window["Determine Current Window"]
        Increment["Atomic Add to Counter"]
        Check["Check Window Density"]
    end

    subgraph "Keyspace (HCA Subspace)"
        Counters["\xfe / hca / 0 / [window_start]"]
        Recent["\xfe / hca / 1 / [window_start] / [random_id]"]
    end

    TX --> Window
    Window --> Counters
    Increment -->|AtomicOp| Counters
    Check --> Recent
```
Sources: [bindings/bindingtester/tests/directory_util.py:148-169]()

## 3. Cross-Language Consistency

A critical feature of the Directory and Tuple layers is that they are identical across all supported languages. This allows a Python service to read data written by a Go service.

### 3.1 Binding Tester
The `bindingtester` is a specialized test suite that validates this consistency. It generates a sequence of operations (instructions) and runs them against different language bindings, comparing the results (keys and values) to ensure they are bit-for-bit identical [bindings/bindingtester/bindingtester.py:88-105]().

Key instructions tested include:
*   `DIRECTORY_CREATE_OR_OPEN`: Tests path resolution and prefix allocation [bindings/bindingtester/tests/directory.py:86]().
*   `TUPLE_PACK` / `TUPLE_UNPACK`: Validates the binary encoding of complex types [bindings/bindingtester/tests/directory_util.py:104-109]().
*   `DIRECTORY_MOVE`: Validates metadata updates during path changes [bindings/bindingtester/tests/directory.py:88]().

### 3.2 Versionstamps
The Tuple layer supports `Versionstamp` objects, which allow clients to include the database-assigned commit version directly into a key or value. This is used for creating globally ordered logs or versioned entries [bindings/python/fdb/tuple.py:120-166]().

Sources: [bindings/bindingtester/bindingtester.py:133-156](), [bindings/bindingtester/tests/directory.py:77-114](), [bindings/python/fdb/tuple.py:120-125]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/fdb_c.cpp](bindings/c/fdb_c.cpp)
- [bindings/c/foundationdb/fdb_c.h](bindings/c/foundationdb/fdb_c.h)
- [bindings/c/test/unit/fdb_api.cpp](bindings/c/test/unit/fdb_api.cpp)
- [bindings/c/test/unit/fdb_api.hpp](bindings/c/test/unit/fdb_api.hpp)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [bindings/c/test/unit/unit_tests.cpp](bindings/c/test/unit/unit_tests.cpp)
- [bindings/go/src/fdb/generated.go](bindings/go/src/fdb/generated.go)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/FlowCommands.cmake](cmake/FlowCommands.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [design/backup.md](design/backup.md)
- [design/backup_v2_partitioned_logs.md](design/backup_v2_partitioned_logs.md)
- [design/recovery-internals.md](design/recovery-internals.md)
- [design/s3-checksumming.md](design/s3-checksumming.md)
- [design/tlog-spilling.md.html](design/tlog-spilling.md.html)
- [documentation/sphinx/source/api-c.rst](documentation/sphinx/source/api-c.rst)
- [documentation/sphinx/source/api-common.rst.inc](documentation/sphinx/source/api-common.rst.inc)
- [documentation/sphinx/source/api-python.rst](documentation/sphinx/source/api-python.rst)
- [documentation/sphinx/source/api-ruby.rst](documentation/sphinx/source/api-ruby.rst)
- [documentation/sphinx/source/data-modeling.rst](documentation/sphinx/source/data-modeling.rst)
- [documentation/sphinx/source/developer-guide.rst](documentation/sphinx/source/developer-guide.rst)
- [documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png](documentation/sphinx/source/images/FDB_multiple_txn_swimlane_diagram.png)
- [documentation/sphinx/source/images/FDB_read_path.png](documentation/sphinx/source/images/FDB_read_path.png)
- [documentation/sphinx/source/images/FDB_write_path.png](documentation/sphinx/source/images/FDB_write_path.png)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [documentation/sphinx/source/read-write-path.rst](documentation/sphinx/source/read-write-path.rst)
- [fdbclient/ActorLineageProfiler.cpp](fdbclient/ActorLineageProfiler.cpp)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/FDBTypes.cpp](fdbclient/FDBTypes.cpp)
- [fdbclient/FluentDSampleIngestor.cpp](fdbclient/FluentDSampleIngestor.cpp)
- [fdbclient/KnobValue.cpp](fdbclient/KnobValue.cpp)
- [fdbclient/NativeAPI.actor.cpp](fdbclient/NativeAPI.actor.cpp)
- [fdbclient/ReadYourWrites.actor.cpp](fdbclient/ReadYourWrites.actor.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/SystemData.cpp](fdbclient/SystemData.cpp)
- [fdbclient/ThreadSafeTransaction.cpp](fdbclient/ThreadSafeTransaction.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbclient/include/fdbclient/FDBTypes.h](fdbclient/include/fdbclient/FDBTypes.h)
- [fdbclient/include/fdbclient/NativeAPI.actor.h](fdbclient/include/fdbclient/NativeAPI.actor.h)
- [fdbclient/include/fdbclient/SystemData.h](fdbclient/include/fdbclient/SystemData.h)
- [fdbclient/vexillographer/fdb.options](fdbclient/vexillographer/fdb.options)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbrpc/FailureMonitor.cpp](fdbrpc/FailureMonitor.cpp)
- [fdbrpc/FlowTests.actor.cpp](fdbrpc/FlowTests.actor.cpp)
- [fdbrpc/HealthMonitor.cpp](fdbrpc/HealthMonitor.cpp)
- [fdbrpc/dsltest.actor.cpp](fdbrpc/dsltest.actor.cpp)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/SigStack.cpp](fdbserver/SigStack.cpp)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/MoveKeys.cpp](fdbserver/core/MoveKeys.cpp)
- [fdbserver/core/ServerKnobs.cpp](fdbserver/core/ServerKnobs.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/Knobs.h](fdbserver/core/include/fdbserver/core/Knobs.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)
- [fdbserver/core/include/fdbserver/core/QuietDatabase.h](fdbserver/core/include/fdbserver/core/QuietDatabase.h)
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp](fdbserver/datadistributor/DDRelocationQueue.actor.cpp)
- [fdbserver/datadistributor/DDRelocationQueue.h](fdbserver/datadistributor/DDRelocationQueue.h)
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp](fdbserver/datadistributor/DDTeamCollection.actor.cpp)
- [fdbserver/datadistributor/DDTxnProcessor.cpp](fdbserver/datadistributor/DDTxnProcessor.cpp)
- [fdbserver/datadistributor/DataDistribution.cpp](fdbserver/datadistributor/DataDistribution.cpp)
- [fdbserver/datadistributor/ExclusionTracker.h](fdbserver/datadistributor/ExclusionTracker.h)
- [fdbserver/datadistributor/MockGlobalState.cpp](fdbserver/datadistributor/MockGlobalState.cpp)
- [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h](fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/FileTraceLogWriter.cpp](flow/FileTraceLogWriter.cpp)
- [flow/FileTraceLogWriter.h](flow/FileTraceLogWriter.h)
- [flow/JsonTraceLogFormatter.cpp](flow/JsonTraceLogFormatter.cpp)
- [flow/JsonTraceLogFormatter.h](flow/JsonTraceLogFormatter.h)
- [flow/Knobs.cpp](flow/Knobs.cpp)
- [flow/ThreadHelper.cpp](flow/ThreadHelper.cpp)
- [flow/Trace.cpp](flow/Trace.cpp)
- [flow/WipedString.cpp](flow/WipedString.cpp)
- [flow/XmlTraceLogFormatter.cpp](flow/XmlTraceLogFormatter.cpp)
- [flow/XmlTraceLogFormatter.h](flow/XmlTraceLogFormatter.h)
- [flow/actorcompiler/ActorCompiler.cs](flow/actorcompiler/ActorCompiler.cs)
- [flow/actorcompiler/ActorParser.cs](flow/actorcompiler/ActorParser.cs)
- [flow/actorcompiler/ParseTree.cs](flow/actorcompiler/ParseTree.cs)
- [flow/actorcompiler/Program.cs](flow/actorcompiler/Program.cs)
- [flow/actorcompiler/usertype.dat](flow/actorcompiler/usertype.dat)
- [flow/actorcompiler_py/Actor checklist.txt](flow/actorcompiler_py/Actor checklist.txt)
- [flow/actorcompiler_py/__main__.py](flow/actorcompiler_py/__main__.py)
- [flow/actorcompiler_py/actor_compiler.py](flow/actorcompiler_py/actor_compiler.py)
- [flow/actorcompiler_py/actor_parser.py](flow/actorcompiler_py/actor_parser.py)
- [flow/actorcompiler_py/compare_actor_output.py](flow/actorcompiler_py/compare_actor_output.py)
- [flow/actorcompiler_py/errors.py](flow/actorcompiler_py/errors.py)
- [flow/actorcompiler_py/parse_tree.py](flow/actorcompiler_py/parse_tree.py)
- [flow/config.h.cmake](flow/config.h.cmake)
- [flow/flow.cpp](flow/flow.cpp)
- [flow/include/flow/Knobs.h](flow/include/flow/Knobs.h)
- [flow/include/flow/Trace.h](flow/include/flow/Trace.h)
- [flow/include/flow/flow.h](flow/include/flow/flow.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts essential for navigating the FoundationDB (FDB) repository.

## Core Domain Concepts

### System Keyspace
The range of keys reserved for FoundationDB internal metadata. It is defined by the prefix `\xff`.
*   **Normal Keys**: `""` to `\xff` [fdbclient/SystemData.cpp:31-31]().
*   **System Keys**: `\xff` to `\xff\xff` [fdbclient/SystemData.cpp:32-32]().
*   **Special Keys**: `\xff\xff` to `\xff\xff\xff` [fdbclient/SystemData.cpp:36-36](). These are used for client-side introspection and cluster management [fdbclient/NativeAPI.actor.cpp:66-66]().

### Version
A 64-bit integer representing a point in time in the database. FDB uses a strictly increasing version (logical clock) to provide MVCC. The `Master` (Sequencer) is responsible for assigning these versions [fdbserver/CMakeLists.txt:42-42]().

### Shard
A contiguous range of keys managed as a unit of data distribution. Shard boundaries and their locations (Storage Servers) are tracked in the `\xff/keyServers/` keyspace [fdbclient/SystemData.cpp:57-58]().

## Codebase Entities

### DatabaseContext
The primary client-side object representing a connection to a FoundationDB cluster. It manages the `locationCache`, connection to proxies, and client-side configuration [fdbclient/NativeAPI.actor.cpp:55-55]().

### Transaction / ReadYourWritesTransaction
`Transaction` is the basic unit of interaction. `ReadYourWritesTransaction` (RYW) is a wrapper that provides the "Read-Your-Writes" semantics by maintaining a local `WriteMap` and `SnapshotCache` to merge uncommitted writes with database reads [fdbclient/ReadYourWrites.actor.cpp:65-65]().

### Knobs
A centralized system for tunable parameters. FDB uses several knob classes to manage constants that can be overridden at runtime or via command line [flow/Knobs.cpp:24-24]().
*   `FlowKnobs`: Low-level network and flow parameters [flow/Knobs.cpp:34-34]().
*   `ClientKnobs`: Parameters specific to the client library.
*   `ServerKnobs`: Parameters specific to server-side roles [fdbserver/core/ServerKnobs.cpp:1-1]().

### Actor
A fundamental unit of concurrency in FDB's `Flow` framework. Actors are functions that return `Future<T>` and are transformed into C++ state machines by the `actorcompiler` [flow/actorcompiler/ActorCompiler.cs:1-1]().

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Buggify** | A fault-injection mechanism that randomly enables error-handling code paths during simulation [fdbclient/vexillographer/fdb.options:88-97](). | `flow/include/flow/Knobs.h` |
| **Arena** | A fast, region-based memory allocator used to manage the lifetime of objects within a single request or transaction [fdbclient/NativeAPI.actor.cpp:76-76](). | `flow/Arena.h` |
| **UID** | A 128-bit Unique Identifier used to identify every process, storage server, and transaction in the system [fdbclient/SystemData.cpp:66-66](). | `flow/include/flow/flow.h` |
| **Simulation** | A deterministic, single-threaded execution environment where FDB clusters are tested under various failure scenarios [fdbclient/NativeAPI.actor.cpp:74-75](). | `fdbrpc/simulator.h` |
| **Vexillographer** | The tool used to generate language-specific option constants from `fdb.options` [fdbclient/vexillographer/fdb.options:1-1](). | `fdbclient/FDBOptions.g.h` |

## System Architecture Mapping

### Client-to-Code Mapping
This diagram bridges natural language concepts used by users to the specific classes and files implementing them.

**Client Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'The Database'"]
        B["'A Transaction'"]
        C["'Key Location'"]
    end

    subgraph "Code Entity Space"
        A_C["DatabaseContext"]
        B_C["ReadYourWritesTransaction"]
        C_C["KeyRangeLocationInfo"]
        
        A_C_File["fdbclient/DatabaseContext.h"]
        B_C_File["fdbclient/ReadYourWrites.actor.cpp"]
        C_C_File["fdbclient/NativeAPI.actor.cpp"]
    end

    A --> A_C
    B --> B_C
    C --> C_C
    
    A_C -.-> A_C_File
    B_C -.-> B_C_File
    C_C -.-> C_C_File
```
Sources: [fdbclient/NativeAPI.actor.cpp:55-55](), [fdbclient/ReadYourWrites.actor.cpp:21-21](), [fdbclient/NativeAPI.actor.cpp:150-159]()

### Server Role Mapping
This diagram associates server-side roles with their implementation directories and primary interface classes.

**Server Role Mapping**
```mermaid
graph LR
    subgraph "Logical Role"
        R1["Commit Proxy"]
        R2["Data Distributor"]
        R3["Storage Server"]
        R4["Cluster Controller"]
    end

    subgraph "Implementation (fdbserver/)"
        I1["commitproxy/"]
        I2["datadistributor/"]
        I3["storageserver/"]
        I4["clustercontroller/"]
    end

    R1 --- I1
    R2 --- I2
    R3 --- I3
    R4 --- I4
```
Sources: [fdbserver/CMakeLists.txt:32-46]()

## Trace & Monitoring Terms

### TraceEvent
The primary logging mechanism. It produces structured XML or JSON logs [flow/Trace.cpp:25-26]().
*   **Severity**: Levels include `SevDebug`, `SevInfo`, `SevWarn`, `SevWarnAlways`, and `SevError` [flow/Trace.cpp:134-138]().
*   **Suppression**: A mechanism to prevent log flooding by limiting the frequency of identical event types [flow/Trace.cpp:66-75]().

### Status JSON
A machine-readable description of the cluster state, returned by `fdbcli` or via the `\xff\xff/status/json` special key [fdbclient/Schemas.cpp:24-24]().

### DDMetrics
Data Distribution metrics used to track the health and balance of shards across storage teams [fdbclient/SystemData.cpp:26-26]().

Sources: [fdbclient/NativeAPI.actor.cpp:1-111](), [fdbclient/SystemData.cpp:1-208](), [flow/Knobs.cpp:1-134](), [fdbserver/CMakeLists.txt:1-170](), [flow/Trace.cpp:1-233](), [fdbclient/Schemas.cpp:1-184](), [fdbclient/ReadYourWrites.actor.cpp:1-210]()