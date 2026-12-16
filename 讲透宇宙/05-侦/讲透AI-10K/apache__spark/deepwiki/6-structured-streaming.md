<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 6 Structured Streaming · fetched 2026-11-19 -->

# Structured Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/org/apache/spark/util/ErrorNotifier.scala](core/src/main/scala/org/apache/spark/util/ErrorNotifier.scala)
- [core/src/test/scala/org/apache/spark/util/ErrorNotifierSuite.scala](core/src/test/scala/org/apache/spark/util/ErrorNotifierSuite.scala)
- [sql/api/src/main/java/org/apache/spark/sql/streaming/Trigger.java](sql/api/src/main/java/org/apache/spark/sql/streaming/Trigger.java)
- [sql/api/src/main/scala/org/apache/spark/sql/execution/streaming/Triggers.scala](sql/api/src/main/scala/org/apache/spark/sql/execution/streaming/Triggers.scala)
- [sql/api/src/main/scala/org/apache/spark/sql/streaming/DataStreamWriter.scala](sql/api/src/main/scala/org/apache/spark/sql/streaming/DataStreamWriter.scala)
- [sql/api/src/main/scala/org/apache/spark/sql/streaming/StreamingNameValidator.scala](sql/api/src/main/scala/org/apache/spark/sql/streaming/StreamingNameValidator.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/streaming/WriteToStream.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/streaming/WriteToStream.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/streaming/WriteToStreamStatement.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/streaming/WriteToStreamStatement.scala)
- [sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/streaming/ClientStreamingQuerySuite.scala](sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/streaming/ClientStreamingQuerySuite.scala)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/DataStreamWriter.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/DataStreamWriter.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/classic/DataStreamWriter.scala](sql/core/src/main/scala/org/apache/spark/sql/classic/DataStreamWriter.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/classic/StreamingQueryManager.scala](sql/core/src/main/scala/org/apache/spark/sql/classic/StreamingQueryManager.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/AsyncCommitLog.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/AsyncCommitLog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/AsyncOffsetSeqLog.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/AsyncOffsetSeqLog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/ChecksumCheckpointFileManager.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/ChecksumCheckpointFileManager.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/CommitLog.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/CommitLog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/HDFSMetadataLog.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/HDFSMetadataLog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/OffsetSeq.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/OffsetSeq.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/OffsetSeqLog.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/OffsetSeqLog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AcceptsLatestSeenOffsetHandler.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AcceptsLatestSeenOffsetHandler.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AsyncLogPurge.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AsyncLogPurge.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AsyncProgressTrackingMicroBatchExecution.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AsyncProgressTrackingMicroBatchExecution.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AsyncStreamingQueryCheckpointMetadata.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/AsyncStreamingQueryCheckpointMetadata.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/IncrementalExecution.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/IncrementalExecution.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/MicroBatchExecution.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/MicroBatchExecution.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/RealTimeModeAllowlist.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/RealTimeModeAllowlist.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamExecution.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamExecution.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamExecutionContext.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamExecutionContext.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamMetadata.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamMetadata.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamProgress.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamProgress.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamingQueryCheckpointMetadata.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamingQueryCheckpointMetadata.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/OfflineStateRepartitionRunner.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/OfflineStateRepartitionRunner.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/OfflineStateRepartitionUtils.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/OfflineStateRepartitionUtils.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDB.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDB.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBFileManager.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBFileManager.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateEncoder.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateEncoder.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreChangelog.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreChangelog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreConf.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreConf.scala)
- [sql/core/src/test/resources/structured-streaming/testCommitLogV1/testCommitLog](sql/core/src/test/resources/structured-streaming/testCommitLogV1/testCommitLog)
- [sql/core/src/test/resources/structured-streaming/testCommitLogV2-empty-unique-id/testCommitLog](sql/core/src/test/resources/structured-streaming/testCommitLogV2-empty-unique-id/testCommitLog)
- [sql/core/src/test/resources/structured-streaming/testCommitLogV2/testCommitLog](sql/core/src/test/resources/structured-streaming/testCommitLogV2/testCommitLog)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/AsyncProgressTrackingMicroBatchExecutionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/AsyncProgressTrackingMicroBatchExecutionSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/ChecksumCheckpointFileManagerSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/ChecksumCheckpointFileManagerSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/HDFSMetadataLogSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/HDFSMetadataLogSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/MicroBatchExecutionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/MicroBatchExecutionSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/OffsetSeqLogSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/OffsetSeqLogSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/SequentialUnionOffsetSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/SequentialUnionOffsetSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/FailureInjectionCheckpointFileManager.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/FailureInjectionCheckpointFileManager.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/MemoryStateStore.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/MemoryStateStore.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/OfflineStateRepartitionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/OfflineStateRepartitionSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBCheckpointFailureInjectionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBCheckpointFailureInjectionSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreCheckpointFormatV2Suite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreCheckpointFormatV2Suite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreIntegrationSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreIntegrationSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreDecoupledMaintenanceSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreDecoupledMaintenanceSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreInstanceMetricSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreInstanceMetricSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/ValueStateSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/ValueStateSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/streaming/CommitLogSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/streaming/CommitLogSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/streaming/StreamRealTimeModeSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/streaming/StreamRealTimeModeSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/streaming/StreamTest.scala](sql/core/src/test/scala/org/apache/spark/sql/streaming/StreamTest.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/streaming/test/StreamingSinkEvolutionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/streaming/test/StreamingSinkEvolutionSuite.scala)

</details>



## Purpose and Scope

This document describes Spark Structured Streaming, a scalable and fault-tolerant stream processing engine built on the Spark SQL engine. Structured Streaming processes streaming data using micro-batch execution, treating streams as unbounded tables and applying incremental queries on each batch. The system provides exactly-once processing guarantees through checkpointing, versioned state management, and write-ahead logs.

For information about the underlying SQL execution engine, see page 4 (Spark SQL Architecture). For state management implementation details, see subsections below. For configuration options, see page 3.1 (Configuration System).

## Architecture Overview

Structured Streaming implements a micro-batch processing model where streaming queries are executed as a series of small batch computations on incremental data.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Streaming Query Execution"
        StreamSource["Streaming Source<br/>(Source trait)"]
        MicroBatchExec["MicroBatchExecution<br/>(Driver thread)"]
        IncrementalExec["IncrementalExecution<br/>(QueryExecution)"]
        StatefulOps["StateStoreOps<br/>(Physical operators)"]
        StreamSink["Streaming Sink<br/>(Sink trait)"]
    end
    
    subgraph "Checkpointing & State"
        OffsetLog["OffsetLog<br/>(Track source offsets)"]
        CommitLog["CommitLog<br/>(Track completed batches)"]
        StateStoreProvider["StateStoreProvider<br/>(RocksDB/HDFS)"]
    end
    
    subgraph "Orchestration"
        StreamExecution["StreamExecution<br/>(Base class)"]
        TriggerExecutor["TriggerExecutor<br/>(ProcessingTime/Once)"]
        StateStoreCoordinator["StateStoreCoordinator<br/>(RPC endpoint)"]
    end
    
    StreamSource -->|"getBatch()"| MicroBatchExec
    MicroBatchExec --> IncrementalExec
    IncrementalExec --> StatefulOps
    StatefulOps --> StreamSink
    
    StreamExecution --> TriggerExecutor
    TriggerExecutor --> MicroBatchExec
    
    StreamExecution --> OffsetLog
    StreamExecution --> CommitLog
    StatefulOps --> StateStoreProvider
    StateStoreProvider --> StateStoreCoordinator
    
    StreamSource -.->|"addOffset()"| OffsetLog
    StreamSink -.->|"addBatch()"| CommitLog
```

**Diagram: Structured Streaming Architecture**

The streaming execution model consists of:

- **`StreamExecution`**: Abstract base class for streaming query execution [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamExecution.scala:60-120]().
- **`MicroBatchExecution`**: Concrete implementation for micro-batch processing [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/MicroBatchExecution.scala:1-100]().
- **Streaming Sources**: Implement `Source` trait with `getBatch()` for incremental reads.
- **Stateful Operators**: Physical operators like `StateStoreSaveExec` and `StateStoreRestoreExec` that use `StateStore`.
- **Streaming Sinks**: Implement `Sink` trait with `addBatch()` for exactly-once writes.
- **`OffsetLog` and `CommitLog`**: WAL-based logs for fault tolerance [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/CommitLog.scala:32-33]().
- **`StateStoreCoordinator`**: Driver RPC endpoint tracking state store instance locations.

**Sources:** [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamExecution.scala:1-100](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/CommitLog.scala:32-33](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala:1-100]().

## Micro-Batch Execution Model

Structured Streaming processes data in small batches determined by a trigger policy.

### Execution Cycle

```mermaid
sequenceDiagram
    participant Driver as StreamExecution<br/>(Driver)
    participant Source as Streaming Source
    participant Planner as Query Planner
    participant Executor as Task Executors
    participant Sink as Streaming Sink
    participant Logs as Offset/Commit Logs
    
    Driver->>Source: getOffset() - Get latest available offset
    Source-->>Driver: Latest offset
    
    Driver->>Logs: Write offset to WAL
    
    Driver->>Planner: Plan batch execution<br/>(startOffset to endOffset)
    Planner-->>Driver: Physical plan
    
    Driver->>Executor: Execute plan<br/>(read + transform + aggregate)
    Executor->>Executor: Load state (if stateful)
    Executor->>Executor: Process records
    Executor->>Executor: Update state
    Executor->>Executor: Commit state
    Executor-->>Driver: Results
    
    Driver->>Sink: addBatch(batchId, data)
    Sink-->>Driver: Success
    
    Driver->>Logs: Write commit log
    
    Driver->>Driver: Wait for next trigger
```

**Diagram: Micro-Batch Execution Cycle**

Each micro-batch follows these steps:

1. **Offset Tracking**: Query available data from sources.
2. **Write-Ahead Log**: Persist offsets before processing for fault tolerance.
3. **Incremental Planning**: Generate execution plan for new data only.
4. **Distributed Execution**: Process batch on executors with state operations.
5. **State Commit**: Atomically commit state changes.
6. **Sink Write**: Write results with batch ID for idempotency.
7. **Commit Log**: Mark batch as completed [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/CommitLog.scala:32-33]().

**Sources:** [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/MicroBatchExecution.scala:1-100](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/CommitLog.scala:32-33]().

## Stateful Processing

Stateful operations maintain data across micro-batches, enabling aggregations, stream-stream joins, and deduplication.

### State Management Components

```mermaid
graph TB
    subgraph "Driver Coordinator"
        StateStoreCoordinator["StateStoreCoordinatorRpcEndpoint<br/>(org.apache.spark.sql.execution.streaming.state.StateStoreCoordinator)"]
    end
    
    subgraph "Executor Task Thread"
        StateStore["StateStore trait<br/>(org.apache.spark.sql.execution.streaming.state.StateStore)"]
        ReadStateStore["ReadStateStore trait<br/>(org.apache.spark.sql.execution.streaming.state.ReadStateStore)"]
        StateStoreProvider["StateStoreProvider trait<br/>(org.apache.spark.sql.execution.streaming.state.StateStoreProvider)"]
        
        StateStore -.extends.-> ReadStateStore
        StateStoreProvider -->|getStore(version)| StateStore
    end
    
    subgraph "Implementations"
        RocksDBProvider["RocksDBStateStoreProvider<br/>(org.apache.spark.sql.execution.streaming.state.RocksDBStateStoreProvider)"]
        HDFSProvider["HDFSBackedStateStoreProvider<br/>(org.apache.spark.sql.execution.streaming.state.HDFSBackedStateStoreProvider)"]
        
        RocksDBProvider --> RocksDBStore["RocksDBStateStore<br/>(inner class of RocksDBStateStoreProvider)"]
        HDFSProvider --> HDFSStore["HDFSBackedStateStore<br/>(inner class of HDFSBackedStateStoreProvider)"]
    end
    
    subgraph "Backend Storage"
        RocksDBInstance["RocksDB instance<br/>(org.apache.spark.sql.execution.streaming.state.RocksDB)"]
        DFS["Distributed File System Storage<br/>(CheckpointFileManager)"]
    end
    
    RocksDBProvider --> RocksDBInstance
    RocksDBProvider --> DFS
    HDFSProvider --> DFS
```

**Diagram: State Management Architecture**

The system consists of:

- **`StateStore` trait**: Interface for versioned key-value operations with methods like `get`, `put`, `remove`, `commit` [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala:120-350]().
- **`ReadStateStore` trait**: Read-only interface extending `StateStore` for read operations [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala:130-230]().
- **`StateStoreProvider` trait**: Factory interface for creating and maintaining store instances, including maintenance operations [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala:600-820]().
- **`RocksDBStateStoreProvider`**: Production implementation using RocksDB backend with native integration [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala:40-1600]().
- **`HDFSBackedStateStoreProvider`**: Backup implementation using in-memory map and DFS for checkpointing, suitable for smaller state or testing [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala:70-300]().
- **`StateStoreCoordinator`**: RPC endpoint on the driver, coordinating loaded stores and managing their lifecycles.

For details, see [State Management and StateStore Interface](#6.1).

**Sources:** [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala:1-820](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala:40-1600](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala:70-300]().

## State Versioning and Checkpointing

Each state store maintains versioned snapshots, where each version corresponds to a completed micro-batch. This enables exactly-once guarantees by replaying or recovering state in case of failures or retries.

### Checkpoint Mechanisms

Spark provides two main implementations for state persistence:

| Provider                         | Backend           | Use Case                    | Checkpoint Format                         |
|---------------------------------|-------------------|-----------------------------|--------------------------------------------|
| `RocksDBStateStoreProvider`      | RocksDB LSM tree  | Production workloads, large state | Snapshots + incremental changelogs         |
| `HDFSBackedStateStoreProvider`   | In-memory map     | Small state, testing        | Delta files only                             |

RocksDB leverages snapshot and incremental changelog checkpointing to minimize storage and recovery overhead.

**Sources:** [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala:32-150](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala:70-300](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBFileManager.scala:45-120]().

For details, see [Checkpointing and Recovery Mechanisms](#6.3).

## RocksDB State Store Implementation

RocksDB is the recommended production state store backend, providing efficient storage for large state with LSM tree architecture.

### Features

- **Multiple Column Families**: Supports logical separation of state data by column families that can be managed independently.
- **Memory Management**: Uses custom memory management strategies to handle write buffer and cache sizing via `RocksDBMemoryManager`.
- **State Encoding**: Supports flexible state encoding using UnsafeRow or Avro formats for schema evolution compatibility.
- **Checkpointing & Checksum**: Integrates with a file manager that manages snapshot and incremental checkpoint files with checksum verification.

```mermaid
graph LR
    RocksDBStateStoreProvider["RocksDBStateStoreProvider"]
    RocksDBInstance["RocksDB (native instance)"]
    StateSchemaBroadcast["StateSchemaBroadcast<br/>(schema metadata)"]
    RocksDBFileManager["RocksDBFileManager<br/>(Checkpoint manager)"]
    RocksDBMemoryManager["RocksDBMemoryManager<br/>(Memory manager)"]

    RocksDBStateStoreProvider --> RocksDBInstance
    RocksDBStateStoreProvider --> StateSchemaBroadcast
    RocksDBStateStoreProvider --> RocksDBFileManager
    RocksDBStateStoreProvider --> RocksDBMemoryManager
```

This implementation provides robust and optimized state access with extensive metrics and maintenance.

For details, see [RocksDB State Store Implementation](#6.2).

**Sources:** [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala:41-700](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDB.scala:70-400](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBFileManager.scala:20-350](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateEncoder.scala:40-150]().

## TransformWithState and Stateful Operators

Structured Streaming supports advanced stateful transformations including `transformWithState` which provides flexible APIs for user-defined stateful logic.

- **`TransformWithStateExec`**: The physical executable used for transformWithState operators.
- **`StatefulProcessor` API**: User API for defining custom processing logic on state [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/v2/state/StateDataSourceTransformWithStateSuite.scala:35-85]().
- **State Types**: Includes `ValueState`, `ListState`, `MapState`, and `TimerState` with Time-To-Live (TTL) support for managing state lifecycle.
- **Streaming Join Operators**: Utilize stateful processing to join streaming data.
- **Integration with Python API**: Supports stateful streaming operators in PySpark.

For details, see [TransformWithState and Stateful Operators](#6.4).

**Sources:** [sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/v2/state/StateDataSourceTransformWithStateSuite.scala:30-80]().

## Streaming Sources, Sinks, and Kafka Integration

Structured Streaming supports various streaming data sources and sinks, with built-in connectors and integration for Apache Kafka.

- **DataStreamReader / DataStreamWriter**: Core APIs to define streaming sources and sinks.
- **Kafka Streaming Integration**: Includes a Kafka micro-batch source, offset readers, and ensures consistent message processing.
- **Streaming Listeners**: Mechanisms to hook into streaming query lifecycle events.
- **foreachBatch Sink**: Enables custom handling of batches with user-defined functions.

For details, see [Streaming Sources, Sinks, and Kafka Integration](#6.5).

**Sources:** [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/state/StateDataSource.scala:1-100](), [sql/core/src/main/scala/org/apache/spark/sql/classic/DataStreamWriter.scala:50-200]().

## State Metadata and Inspection

Structured Streaming exposes metadata about state stores for monitoring and debugging purposes via a dedicated source.

```mermaid
graph LR
    StateMetadataSource["StateMetadataSource<br/>(org.apache.spark.sql.execution.datasources.v2.state.metadata.StateMetadataSource)"]
    StateMetadataTable["StateMetadataTable"]
    OperatorStateMetadata["OperatorStateMetadata<br/>(org.apache.spark.sql.execution.streaming.state.OperatorStateMetadata)"]

    StateMetadataSource --> StateMetadataTable
    StateMetadataTable --> OperatorStateMetadata
```

Users can query operator-level state metadata such as operator IDs, partitions, and batch information to understand state usage.

**Sources:** [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/state/metadata/StateMetadataSource.scala:40-90](), [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/OperatorStateMetadata.scala:79-105]().

---

This page provides a high-level overview of Structured Streaming’s architecture, state management, checkpointing, fault tolerance, and stateful operators. For detailed technical information, refer to the respective child pages:

- [State Management and StateStore Interface](#6.1)
- [RocksDB State Store Implementation](#6.2)
- [Checkpointing and Recovery Mechanisms](#6.3)
- [TransformWithState and Stateful Operators](#6.4)
- [Streaming Sources, Sinks, and Kafka Integration](#6.5)

---

**Sources:**

- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/StreamExecution.scala:1-100
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/runtime/MicroBatchExecution.scala:1-100
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/checkpointing/CommitLog.scala:32-33
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala:1-820
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala:40-1600
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala:70-300
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDB.scala:70-400
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBFileManager.scala:20-350
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateEncoder.scala:40-150
- sql/core/src/test/scala/org/apache/spark/sql/execution/datasources/v2/state/StateDataSourceTransformWithStateSuite.scala:30-80
- sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/state/StateDataSource.scala:1-100
- sql/core/src/main/scala/org/apache/spark/sql/classic/DataStreamWriter.scala:50-200
- sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/state/metadata/StateMetadataSource.scala:40-90
- sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/OperatorStateMetadata.scala:79-105

---

