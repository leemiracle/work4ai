<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 15 Glossary · fetched 2026-11-19 -->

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