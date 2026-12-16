<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/jobs/scripts/fuzzer/run-fuzzer.sh](ci/jobs/scripts/fuzzer/run-fuzzer.sh)
- [docker/server/entrypoint.sh](docker/server/entrypoint.sh)
- [programs/benchmark/clickhouse-benchmark.cpp](programs/benchmark/clickhouse-benchmark.cpp)
- [programs/check-marks/check-marks.cpp](programs/check-marks/check-marks.cpp)
- [programs/client/clickhouse-client.cpp](programs/client/clickhouse-client.cpp)
- [programs/compressor/Compressor.cpp](programs/compressor/Compressor.cpp)
- [programs/compressor/clickhouse-compressor.cpp](programs/compressor/clickhouse-compressor.cpp)
- [programs/disks/CommandPackedIO.cpp](programs/disks/CommandPackedIO.cpp)
- [programs/docker-init/docker-init.cpp](programs/docker-init/docker-init.cpp)
- [programs/extract-from-config/ExtractFromConfig.cpp](programs/extract-from-config/ExtractFromConfig.cpp)
- [programs/extract-from-config/clickhouse-extract-from-config.cpp](programs/extract-from-config/clickhouse-extract-from-config.cpp)
- [programs/format/clickhouse-format.cpp](programs/format/clickhouse-format.cpp)
- [programs/install/Install.cpp](programs/install/Install.cpp)
- [programs/keeper-bench/KeeperBench.cpp](programs/keeper-bench/KeeperBench.cpp)
- [programs/keeper-bench/keeper-bench.cpp](programs/keeper-bench/keeper-bench.cpp)
- [programs/keeper-converter/clickhouse-keeper-converter.cpp](programs/keeper-converter/clickhouse-keeper-converter.cpp)
- [programs/keeper-data-dumper/KeeperDataDumper.cpp](programs/keeper-data-dumper/KeeperDataDumper.cpp)
- [programs/keeper-data-dumper/keeper-data-dumper.cpp](programs/keeper-data-dumper/keeper-data-dumper.cpp)
- [programs/keeper-utils/keeper-utils.cpp](programs/keeper-utils/keeper-utils.cpp)
- [programs/keeper/Keeper.cpp](programs/keeper/Keeper.cpp)
- [programs/local/LocalServer.cpp](programs/local/LocalServer.cpp)
- [programs/local/clickhouse-local.cpp](programs/local/clickhouse-local.cpp)
- [programs/obfuscator/Obfuscator.cpp](programs/obfuscator/Obfuscator.cpp)
- [programs/obfuscator/clickhouse-obfuscator.cpp](programs/obfuscator/clickhouse-obfuscator.cpp)
- [programs/packed-io/PackedIO.cpp](programs/packed-io/PackedIO.cpp)
- [programs/packed-io/packed-io.cpp](programs/packed-io/packed-io.cpp)
- [programs/server/Server.cpp](programs/server/Server.cpp)
- [programs/server/clickhouse-server.cpp](programs/server/clickhouse-server.cpp)
- [programs/su/clickhouse-su.cpp](programs/su/clickhouse-su.cpp)
- [programs/zookeeper-dump-tree/ZooKeeperDumpTree.cpp](programs/zookeeper-dump-tree/ZooKeeperDumpTree.cpp)
- [programs/zookeeper-dump-tree/zookeeper-dump-tree.cpp](programs/zookeeper-dump-tree/zookeeper-dump-tree.cpp)
- [programs/zookeeper-remove-by-list/ZooKeeperRemoveByList.cpp](programs/zookeeper-remove-by-list/ZooKeeperRemoveByList.cpp)
- [programs/zookeeper-remove-by-list/zookeeper-remove-by-list.cpp](programs/zookeeper-remove-by-list/zookeeper-remove-by-list.cpp)
- [src/Access/AccessControl.cpp](src/Access/AccessControl.cpp)
- [src/Access/AccessControl.h](src/Access/AccessControl.h)
- [src/Access/UsersConfigAccessStorage.cpp](src/Access/UsersConfigAccessStorage.cpp)
- [src/Access/UsersConfigAccessStorage.h](src/Access/UsersConfigAccessStorage.h)
- [src/Access/UsersConfigParser.h](src/Access/UsersConfigParser.h)
- [src/AggregateFunctions/Helpers.h](src/AggregateFunctions/Helpers.h)
- [src/AggregateFunctions/UniqVariadicHash.h](src/AggregateFunctions/UniqVariadicHash.h)
- [src/Analyzer/Resolve/QueryAnalyzer.cpp](src/Analyzer/Resolve/QueryAnalyzer.cpp)
- [src/Backups/BackupIO_Null.cpp](src/Backups/BackupIO_Null.cpp)
- [src/Backups/BackupIO_Null.h](src/Backups/BackupIO_Null.h)
- [src/Columns/IColumn.h](src/Columns/IColumn.h)
- [src/Common/CurrentMetrics.h](src/Common/CurrentMetrics.h)
- [src/Common/ZooKeeper/SystemTablesDataTypes.cpp](src/Common/ZooKeeper/SystemTablesDataTypes.cpp)
- [src/Common/ZooKeeper/SystemTablesDataTypes.h](src/Common/ZooKeeper/SystemTablesDataTypes.h)
- [src/Compression/CompressionCodecLZ4.cpp](src/Compression/CompressionCodecLZ4.cpp)
- [src/Compression/CompressionCodecMultiple.cpp](src/Compression/CompressionCodecMultiple.cpp)
- [src/Compression/CompressionCodecMultiple.h](src/Compression/CompressionCodecMultiple.h)
- [src/Compression/CompressionCodecNone.cpp](src/Compression/CompressionCodecNone.cpp)
- [src/Compression/CompressionCodecNone.h](src/Compression/CompressionCodecNone.h)
- [src/Compression/CompressionCodecZSTD.cpp](src/Compression/CompressionCodecZSTD.cpp)
- [src/Compression/CompressionCodecZSTD.h](src/Compression/CompressionCodecZSTD.h)
- [src/Compression/CompressionCodecZXC.cpp](src/Compression/CompressionCodecZXC.cpp)
- [src/Compression/CompressionCodecZXC.h](src/Compression/CompressionCodecZXC.h)
- [src/Compression/ICompressionCodec.cpp](src/Compression/ICompressionCodec.cpp)
- [src/Compression/ICompressionCodec.h](src/Compression/ICompressionCodec.h)
- [src/Compression/getCompressionCodecForFile.cpp](src/Compression/getCompressionCodecForFile.cpp)
- [src/Compression/getCompressionCodecForFile.h](src/Compression/getCompressionCodecForFile.h)
- [src/Compression/registerCompressionCodecs.h](src/Compression/registerCompressionCodecs.h)
- [src/Core/SortCursor.h](src/Core/SortCursor.h)
- [src/Functions/EmptyImpl.h](src/Functions/EmptyImpl.h)
- [src/Functions/FunctionsCodingIP.h](src/Functions/FunctionsCodingIP.h)
- [src/Functions/FunctionsMiscellaneous.h](src/Functions/FunctionsMiscellaneous.h)
- [src/Functions/LowerUpperImpl.h](src/Functions/LowerUpperImpl.h)
- [src/Functions/URL/FirstSignificantSubdomainCustomImpl.h](src/Functions/URL/FirstSignificantSubdomainCustomImpl.h)
- [src/Functions/array/emptyArrayToSingle.cpp](src/Functions/array/emptyArrayToSingle.cpp)
- [src/Functions/formatReadable.h](src/Functions/formatReadable.h)
- [src/Functions/serverConstants.cpp](src/Functions/serverConstants.cpp)
- [src/IO/S3/tests/TestPocoHTTPServer.h](src/IO/S3/tests/TestPocoHTTPServer.h)
- [src/Interpreters/AggregatedZooKeeperLog.cpp](src/Interpreters/AggregatedZooKeeperLog.cpp)
- [src/Interpreters/Context.cpp](src/Interpreters/Context.cpp)
- [src/Interpreters/TreeRewriter.h](src/Interpreters/TreeRewriter.h)
- [src/Processors/Merges/Algorithms/MergedData.cpp](src/Processors/Merges/Algorithms/MergedData.cpp)
- [src/Processors/Merges/Algorithms/MergedData.h](src/Processors/Merges/Algorithms/MergedData.h)
- [src/Processors/QueryPlan/BufferChunksTransform.cpp](src/Processors/QueryPlan/BufferChunksTransform.cpp)
- [src/Processors/QueryPlan/BufferChunksTransform.h](src/Processors/QueryPlan/BufferChunksTransform.h)
- [src/Processors/QueryPlan/ReadFromMergeTree.cpp](src/Processors/QueryPlan/ReadFromMergeTree.cpp)
- [src/Processors/QueryPlan/ReadFromMergeTree.h](src/Processors/QueryPlan/ReadFromMergeTree.h)
- [src/Processors/Transforms/VirtualRowTransform.cpp](src/Processors/Transforms/VirtualRowTransform.cpp)
- [src/Processors/Transforms/VirtualRowTransform.h](src/Processors/Transforms/VirtualRowTransform.h)
- [src/QueryPipeline/printPipeline.cpp](src/QueryPipeline/printPipeline.cpp)
- [src/Storages/BigQuery/BigQueryClient.cpp](src/Storages/BigQuery/BigQueryClient.cpp)
- [src/Storages/BigQuery/BigQueryClient.h](src/Storages/BigQuery/BigQueryClient.h)
- [src/Storages/ConstraintsDescription.cpp](src/Storages/ConstraintsDescription.cpp)
- [src/Storages/ConstraintsDescription.h](src/Storages/ConstraintsDescription.h)
- [src/Storages/IStorage.cpp](src/Storages/IStorage.cpp)
- [src/Storages/MergeTree/IMergeTreeDataPart.cpp](src/Storages/MergeTree/IMergeTreeDataPart.cpp)
- [src/Storages/MergeTree/IMergeTreeDataPart.h](src/Storages/MergeTree/IMergeTreeDataPart.h)
- [src/Storages/MergeTree/IMergeTreeDataPartWriter.h](src/Storages/MergeTree/IMergeTreeDataPartWriter.h)
- [src/Storages/MergeTree/IMergeTreeReader.cpp](src/Storages/MergeTree/IMergeTreeReader.cpp)
- [src/Storages/MergeTree/MergeTreeBlockReadUtils.cpp](src/Storages/MergeTree/MergeTreeBlockReadUtils.cpp)
- [src/Storages/MergeTree/MergeTreeBlockReadUtils.h](src/Storages/MergeTree/MergeTreeBlockReadUtils.h)
- [src/Storages/MergeTree/MergeTreeData.h](src/Storages/MergeTree/MergeTreeData.h)
- [src/Storages/MergeTree/MergeTreeDataPartCompact.cpp](src/Storages/MergeTree/MergeTreeDataPartCompact.cpp)
- [src/Storages/MergeTree/MergeTreeDataPartCompact.h](src/Storages/MergeTree/MergeTreeDataPartCompact.h)
- [src/Storages/MergeTree/MergeTreeDataPartWide.cpp](src/Storages/MergeTree/MergeTreeDataPartWide.cpp)
- [src/Storages/MergeTree/MergeTreeDataPartWide.h](src/Storages/MergeTree/MergeTreeDataPartWide.h)
- [src/Storages/MergeTree/MergeTreeDataPartWriterCompact.cpp](src/Storages/MergeTree/MergeTreeDataPartWriterCompact.cpp)
- [src/Storages/MergeTree/MergeTreeDataPartWriterCompact.h](src/Storages/MergeTree/MergeTreeDataPartWriterCompact.h)
- [src/Storages/MergeTree/MergeTreeDataPartWriterOnDisk.h](src/Storages/MergeTree/MergeTreeDataPartWriterOnDisk.h)
- [src/Storages/MergeTree/MergeTreeDataPartWriterWide.cpp](src/Storages/MergeTree/MergeTreeDataPartWriterWide.cpp)
- [src/Storages/MergeTree/MergeTreeDataPartWriterWide.h](src/Storages/MergeTree/MergeTreeDataPartWriterWide.h)
- [src/Storages/MergeTree/MergeTreeDataSelectExecutor.cpp](src/Storages/MergeTree/MergeTreeDataSelectExecutor.cpp)
- [src/Storages/MergeTree/MergeTreeDataSelectExecutor.h](src/Storages/MergeTree/MergeTreeDataSelectExecutor.h)
- [src/Storages/MergeTree/MergeTreeDataWriter.cpp](src/Storages/MergeTree/MergeTreeDataWriter.cpp)
- [src/Storages/MergeTree/MergeTreeDataWriter.h](src/Storages/MergeTree/MergeTreeDataWriter.h)
- [src/Storages/MergeTree/MergeTreeReadTask.cpp](src/Storages/MergeTree/MergeTreeReadTask.cpp)
- [src/Storages/MergeTree/MergeTreeReadTask.h](src/Storages/MergeTree/MergeTreeReadTask.h)
- [src/Storages/MergeTree/MergeTreeReaderCompact.cpp](src/Storages/MergeTree/MergeTreeReaderCompact.cpp)
- [src/Storages/MergeTree/MergeTreeReaderCompact.h](src/Storages/MergeTree/MergeTreeReaderCompact.h)
- [src/Storages/MergeTree/MergeTreeReaderCompactSingleBuffer.cpp](src/Storages/MergeTree/MergeTreeReaderCompactSingleBuffer.cpp)
- [src/Storages/MergeTree/MergeTreeReaderCompactSingleBuffer.h](src/Storages/MergeTree/MergeTreeReaderCompactSingleBuffer.h)
- [src/Storages/MergeTree/MergeTreeReaderTextIndex.cpp](src/Storages/MergeTree/MergeTreeReaderTextIndex.cpp)
- [src/Storages/MergeTree/MergeTreeReaderWide.cpp](src/Storages/MergeTree/MergeTreeReaderWide.cpp)
- [src/Storages/MergeTree/MergeTreeReaderWide.h](src/Storages/MergeTree/MergeTreeReaderWide.h)
- [src/Storages/MergeTree/MergeTreeSelectProcessor.cpp](src/Storages/MergeTree/MergeTreeSelectProcessor.cpp)
- [src/Storages/MergeTree/MergeTreeSelectProcessor.h](src/Storages/MergeTree/MergeTreeSelectProcessor.h)
- [src/Storages/MergeTree/MergeTreeWriterStream.cpp](src/Storages/MergeTree/MergeTreeWriterStream.cpp)
- [src/Storages/MergeTree/MergeTreeWriterStream.h](src/Storages/MergeTree/MergeTreeWriterStream.h)
- [src/Storages/MergeTree/TextIndexBlockedPositionsCodec.cpp](src/Storages/MergeTree/TextIndexBlockedPositionsCodec.cpp)
- [src/Storages/MergeTree/TextIndexBlockedPositionsCodec.h](src/Storages/MergeTree/TextIndexBlockedPositionsCodec.h)
- [src/Storages/MergeTree/TextIndexPositionCodec.h](src/Storages/MergeTree/TextIndexPositionCodec.h)
- [src/Storages/ObjectStorage/DataLakes/Paimon/Types.h](src/Storages/ObjectStorage/DataLakes/Paimon/Types.h)
- [src/Storages/RedisCommon.cpp](src/Storages/RedisCommon.cpp)
- [src/Storages/RedisCommon.h](src/Storages/RedisCommon.h)
- [src/Storages/StorageMergeTreeCodecBlockCounts.cpp](src/Storages/StorageMergeTreeCodecBlockCounts.cpp)
- [src/Storages/StorageMergeTreeCodecBlockCounts.h](src/Storages/StorageMergeTreeCodecBlockCounts.h)
- [src/Storages/StorageRedis.h](src/Storages/StorageRedis.h)
- [src/Storages/StorageSet.cpp](src/Storages/StorageSet.cpp)
- [src/Storages/StorageURLCluster.cpp](src/Storages/StorageURLCluster.cpp)
- [src/Storages/StorageURLCluster.h](src/Storages/StorageURLCluster.h)
- [tests/docker_scripts/stress_tests.lib](tests/docker_scripts/stress_tests.lib)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the ClickHouse architecture. It introduces the major systems that together enable ClickHouse's functionality as a columnar analytical database management system (DBMS). The scope covers foundational architecture components, storage engines, the query processing pipeline, client-server communication infrastructure, access control, and testing frameworks, emphasizing their interactions and underlying code implementations.

For in-depth technical details of subsystems, refer to the corresponding wiki pages in the documentation.

---

## System Architecture

ClickHouse is architected as a modular system comprising several interacting layers and services, initialized through server entry points such as `Server` in `programs/server/Server.cpp` [programs/server/Server.cpp:71-143]().

The primary components include:
- **Configuration and Settings System**: Controls global, session, query, and storage-specific parameters [src/Core/Settings.h](), [src/Core/ServerSettings.h](), [src/Storages/MergeTree/MergeTreeSettings.h]().
- **Core Runtime and Context Management**: Manages server lifecycles, thread pools, resources, and the hierarchical `Context` object [src/Interpreters/Context.cpp:1-163]().
- **Storage Engines**: Implements table engines centered around the `MergeTree` family (`IMergeTreeDataPart`, `MergeTreeData`), object storage integrations, and stream queues [src/Storages/MergeTree/MergeTreeData.h:1-184](), [src/Storages/MergeTree/IMergeTreeDataPart.h:1-130]().
- **Query Processing Pipeline**: Transforms SQL text via parsing, semantic analysis (`QueryAnalyzer`), logical planning (`QueryPlan`), and execution processors [src/Analyzer/Resolve/QueryAnalyzer.cpp:1-170](), [src/Processors/QueryPlan/ReadFromMergeTree.cpp:1-169]().
- **Client-Server Communication**: Handles native TCP, HTTP, gRPC, Arrow Flight, and MySQL/PostgreSQL wire protocols via dedicated connection handlers [programs/server/Server.cpp:120-181]().
- **Access Control and Security**: Manages users, roles, quotas, and row-level security through `AccessControl` [src/Access/AccessControl.cpp:1-95]().

### Mapping Major Systems to Core Code Entities

```mermaid
graph TB
    subgraph "Entry Points"
        SERVER["Server.cpp\nprograms/server/Server.cpp"]
    end

    subgraph "Core Runtime"
        CONTEXT["Context.cpp\nsrc/Interpreters/Context.cpp"]
        ACCESS_CONTROL["AccessControl.cpp\nsrc/Access/AccessControl.cpp"]
        DATABASE_CATALOG["DatabaseCatalog.h\nsrc/Interpreters/DatabaseCatalog.h"]
    end

    subgraph "Storage Engines"
        MERGETREE_DATA["MergeTreeData.h\nsrc/Storages/MergeTree/MergeTreeData.h"]
        DATA_PART["IMergeTreeDataPart.h\nsrc/Storages/MergeTree/IMergeTreeDataPart.h"]
        SELECT_EXEC["MergeTreeDataSelectExecutor.cpp\nsrc/Storages/MergeTree/MergeTreeDataSelectExecutor.cpp"]
    end

    subgraph "Query Processing"
        QUERY_ANALYZER["QueryAnalyzer.cpp\nsrc/Analyzer/Resolve/QueryAnalyzer.cpp"]
        READ_MERGETREE["ReadFromMergeTree.cpp\nsrc/Processors/QueryPlan/ReadFromMergeTree.cpp"]
    end

    subgraph "Client-Server Protocols"
        TCP_HANDLER["TCPHandlerFactory\nprograms/server/Server.cpp"]
        HTTP_HANDLER["HTTPServer\nprograms/server/Server.cpp"]
        GRPC_SERVER["GRPCServer\nprograms/server/Server.cpp"]
        FLIGHT_SERVER["ArrowFlightServer\nprograms/server/Server.cpp"]
    end

    SERVER --> CONTEXT
    SERVER --> TCP_HANDLER
    SERVER --> HTTP_HANDLER
    SERVER --> GRPC_SERVER
    SERVER --> FLIGHT_SERVER

    CONTEXT --> ACCESS_CONTROL
    CONTEXT --> DATABASE_CATALOG
    CONTEXT --> MERGETREE_DATA

    MERGETREE_DATA --> DATA_PART
    READ_MERGETREE --> SELECT_EXEC

    CONTEXT --> QUERY_ANALYZER
```

**Sources:** [programs/server/Server.cpp:71-181](), [src/Interpreters/Context.cpp:1-163](), [src/Access/AccessControl.cpp:1-95](), [src/Storages/MergeTree/MergeTreeData.h:1-184](), [src/Storages/MergeTree/IMergeTreeDataPart.h:1-130](), [src/Analyzer/Resolve/QueryAnalyzer.cpp:1-170](), [src/Processors/QueryPlan/ReadFromMergeTree.cpp:1-169]()

---

## Configuration and Settings System

ClickHouse utilizes structured setting classes to manage parameters across different system scopes:
- **ServerSettings**: Governs top-level operational parameters, server thread counts, networking limits, and memory policies initialized during startup in `Server.cpp` [programs/server/Server.cpp:78-95]().
- **Settings**: Represents dynamic query-level and session-level parameters that can be overridden per user or connection [src/Interpreters/Context.cpp:42]().
- **MergeTreeSettings**: Controls table-level properties for indexing granularity, background merge throttling, compression codecs, and part storage configurations [src/Storages/MergeTree/MergeTreeData.h:55](), [src/Storages/MergeTree/IMergeTreeDataPart.cpp:170-175]().
- **AccessControl Integration**: Validates and resolves user-specific settings profiles and constraints via `AccessControl` and `ContextAccess` [src/Access/AccessControl.cpp:72-95]().

**Sources:** [programs/server/Server.cpp:78-95](), [src/Interpreters/Context.cpp:35-50](), [src/Storages/MergeTree/MergeTreeData.h:50-60](), [src/Access/AccessControl.cpp:72-95]()

---

## Context Management and Runtime

The `Context` class (`src/Interpreters/Context.cpp`) serves as the central runtime state holder, managing the hierarchical containment of server resources, background pools, and session states [src/Interpreters/Context.cpp:30-163]().
- **Global Context**: Initialized by `Server`, it owns system-wide components such as `DatabaseCatalog`, thread pools (`BackgroundSchedulePool`), cache managers (`FileCacheFactory`, `UncompressedCache`, `MarkCache`), and security managers [src/Interpreters/Context.cpp:34-150]().
- **Session Context**: Derived per client session, maintaining session-local variables, authentication info, and temporary table registries [src/Interpreters/Context.cpp:125]().
- **Query Context**: Forked for individual query executions to isolate resource usage, metrics tracking, and cancellation checks [src/Interpreters/Context.cpp:120-126]().

**Sources:** [src/Interpreters/Context.cpp:30-163](), [programs/server/Server.cpp:72-120]()

---

## Storage Engines Overview

ClickHouse supports diverse table engines, with the `MergeTree` family serving as the cornerstone for high-performance analytical storage.

- **Data Parts**: Data is organized into sorted segments called *parts* (`IMergeTreeDataPart`), structured internally as Wide or Compact formats (`MergeTreeDataPartWide`, `MergeTreeDataPartCompact`) containing compressed columns (`.bin`), primary index files (`primary.idx`), and marks (`.mrk`) [src/Storages/MergeTree/IMergeTreeDataPart.h:126-176](), [src/Storages/MergeTree/MergeTreeDataPartWide.cpp:41-95]().
- **Data Insertion and Writing**: Incoming blocks are sorted by primary key expressions, written via `MergeTreeDataWriter` and part writers (`MergeTreeDataPartWriterWide`), and assigned to unique part directories [src/Storages/MergeTree/MergeTreeDataWriter.cpp:123-149](), [src/Storages/MergeTree/MergeTreeDataPartWriterWide.cpp:116-144]().
- **Data Selection and Indexing**: Query execution on MergeTree tables is orchestrated by `MergeTreeDataSelectExecutor`, which evaluates primary index conditions (`KeyCondition`), min-max indexes, skip indices, and delete bitmaps [src/Storages/MergeTree/MergeTreeDataSelectExecutor.cpp:143-155](), [src/Processors/QueryPlan/ReadFromMergeTree.cpp:1-69]().

**Sources:** [src/Storages/MergeTree/MergeTreeData.h:150-184](), [src/Storages/MergeTree/IMergeTreeDataPart.h:126-176](), [src/Storages/MergeTree/MergeTreeDataWriter.cpp:123-149](), [src/Storages/MergeTree/MergeTreeDataSelectExecutor.cpp:143-155](), [src/Processors/QueryPlan/ReadFromMergeTree.cpp:1-69]()

---

## Query Processing Pipeline

Query execution proceeds through strict analytical stages:
1. **Semantic Analysis**: The `QueryAnalyzer` resolves identifiers, table expressions, functions, and performs type checking on the AST (`src/Analyzer/Resolve/QueryAnalyzer.cpp`) [src/Analyzer/Resolve/QueryAnalyzer.cpp:1-170]().
2. **Query Planning**: Optimized execution plans are generated into `QueryPlan`, incorporating plan optimizations like filter pushdown, parallel replica distribution, and read-in-order strategies [src/Processors/QueryPlan/ReadFromMergeTree.cpp:38-69]().
3. **Execution Pipeline**: Data streams through composable `Processor` nodes managed by query pipelines to deliver high throughput and low latency.

**Sources:** [src/Analyzer/Resolve/QueryAnalyzer.cpp:1-170](), [src/Processors/QueryPlan/ReadFromMergeTree.cpp:38-69]()

---

## Client-Server Communication

ClickHouse supports multiple protocols and endpoints initialized in `Server.cpp`:
- **Native TCP Protocol**: High-performance binary streaming protocol handled by `TCPHandlerFactory` [programs/server/Server.cpp:124]().
- **HTTP Interface**: REST and query endpoint handled via `HTTPServer` and `HTTPHandlerFactory` [programs/server/Server.cpp:120,136]().
- **Alternative Protocols**: MySQL and PostgreSQL wire protocols, gRPC (`GRPCServer`), and Arrow Flight (`ArrowFlightServer`) [programs/server/Server.cpp:139-146]().

**Sources:** [programs/server/Server.cpp:120-146]()

---

## Access Control and Security

The Role-Based Access Control (RBAC) subsystem manages authentication, users, roles, quotas, and row-level policies. The `AccessControl` class coordinates multiple storage backends (memory, disk, replicated storage) and caches permission checks for execution contexts [src/Access/AccessControl.cpp:1-95]().

**Sources:** [src/Access/AccessControl.cpp:1-95]()

---

## Summary

The ClickHouse architecture integrates:
- A structured **Configuration and Settings System** for hierarchical parameter propagation.
- A robust **Context Management** runtime for state isolation across global, session, and query levels.
- High-throughput **MergeTree Storage Engines** utilizing partitioned sorted parts and efficient background operations.
- A modular **Query Analysis and Planning** pipeline translating SQL into optimized execution processors.
- Multi-protocol **Client-Server Communication** handlers supporting native TCP, HTTP, gRPC, and Arrow Flight.
- Integrated **Access Control and Security** mechanisms ensuring fine-grained authorization.

---

**Sources:**
- [programs/server/Server.cpp:71-181]()
- [src/Interpreters/Context.cpp:1-163]()
- [src/Access/AccessControl.cpp:1-95]()
- [src/Storages/MergeTree/MergeTreeData.h:1-184]()
- [src/Storages/MergeTree/IMergeTreeDataPart.h:1-130]()
- [src/Storages/MergeTree/MergeTreeDataWriter.cpp:123-149]()
- [src/Storages/MergeTree/MergeTreeDataSelectExecutor.cpp:143-155]()
- [src/Analyzer/Resolve/QueryAnalyzer.cpp:1-170]()
- [src/Processors/QueryPlan/ReadFromMergeTree.cpp:1-69]()

---

