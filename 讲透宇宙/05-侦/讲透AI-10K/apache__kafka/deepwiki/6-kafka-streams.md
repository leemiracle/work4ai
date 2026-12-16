<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 6 Kafka Streams · fetched 2026-11-19 -->

# Kafka Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java](streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java)
- [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java](streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java)
- [streams/src/main/java/org/apache/kafka/streams/TopologyConfig.java](streams/src/main/java/org/apache/kafka/streams/TopologyConfig.java)
- [streams/src/main/java/org/apache/kafka/streams/kstream/internals/MaterializedInternal.java](streams/src/main/java/org/apache/kafka/streams/kstream/internals/MaterializedInternal.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/ActiveTaskCreator.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/ActiveTaskCreator.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/ChangelogReader.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/ChangelogReader.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/ChangelogRegister.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/ChangelogRegister.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/DefaultStateUpdater.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/DefaultStateUpdater.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/ProcessorStateManager.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/ProcessorStateManager.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/ReadOnlyTask.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/ReadOnlyTask.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StandbyTask.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StandbyTask.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StandbyTaskCreator.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StandbyTaskCreator.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StateDirectory.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StateDirectory.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StateUpdater.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StateUpdater.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StoreChangelogReader.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StoreChangelogReader.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/Task.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/Task.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskAndAction.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskAndAction.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskExecutor.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskExecutor.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/Tasks.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/Tasks.java)
- [streams/src/main/java/org/apache/kafka/streams/processor/internals/TasksRegistry.java](streams/src/main/java/org/apache/kafka/streams/processor/internals/TasksRegistry.java)
- [streams/src/test/java/org/apache/kafka/streams/KafkaStreamsTest.java](streams/src/test/java/org/apache/kafka/streams/KafkaStreamsTest.java)
- [streams/src/test/java/org/apache/kafka/streams/StreamsConfigTest.java](streams/src/test/java/org/apache/kafka/streams/StreamsConfigTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/ActiveTaskCreatorTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/ActiveTaskCreatorTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/DefaultStateUpdaterTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/DefaultStateUpdaterTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/MockChangelogReader.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/MockChangelogReader.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/ProcessorStateManagerTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/ProcessorStateManagerTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/ReadOnlyTaskTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/ReadOnlyTaskTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/StandbyTaskTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/StandbyTaskTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/StateDirectoryTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/StateDirectoryTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/StoreChangelogReaderTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/StoreChangelogReaderTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamTaskTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamTaskTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamThreadTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/StreamThreadTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/TaskAndActionTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/TaskAndActionTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/TaskExecutorTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/TaskExecutorTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/TaskManagerTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/TaskManagerTest.java)
- [streams/src/test/java/org/apache/kafka/streams/processor/internals/TasksTest.java](streams/src/test/java/org/apache/kafka/streams/processor/internals/TasksTest.java)
- [streams/src/test/java/org/apache/kafka/streams/state/internals/StreamThreadStateStoreProviderTest.java](streams/src/test/java/org/apache/kafka/streams/state/internals/StreamThreadStateStoreProviderTest.java)
- [streams/test-utils/src/main/java/org/apache/kafka/streams/TopologyTestDriver.java](streams/test-utils/src/main/java/org/apache/kafka/streams/TopologyTestDriver.java)

</details>



This document introduces Kafka Streams, a client library for building distributed stream processing applications with stateful operations and exactly-once semantics. For detailed information about the internal architecture and threading model, see [Architecture and Threading Model](#6.1). For task lifecycle and state store management, see [Task and State Management](#6.2). For configuration options and topology construction, see [Configuration and Topology](#6.3). For state store implementations, see [State Stores](#6.4). For testing stream applications, see [Streams Testing Utilities](#6.5).

## Purpose and Scope

Kafka Streams is a client-side library that enables applications to process data stored in Kafka topics through continuous computation. Unlike the basic Producer and Consumer APIs ([Producer API](#5.1), [Consumer API](#5.2)), Kafka Streams provides:

- **Stateful processing**: Local state stores for aggregations, joins, and windowing operations [streams/src/main/java/org/apache/kafka/streams/kstream/internals/KStreamImpl.java:61-68]().
- **Exactly-once semantics**: Transactional processing with EOS guarantees [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:73-76]().
- **Fault tolerance**: Standby tasks and changelog-based state restoration [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:115-117]().
- **Scalability**: Parallel processing across multiple threads and instances [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:128-136]().

The library runs within the application's JVM and does not require a separate processing cluster, making it a lightweight alternative to external processing frameworks.

Sources: [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:120-158](), [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:138-143]()

## Core Architecture

### KafkaStreams Client

The `KafkaStreams` class is the main entry point. A single instance coordinates one or more `StreamThread` instances that perform the actual processing work [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:68]().

Title: KafkaStreams Client Structure
```mermaid
graph TB
    subgraph "Application Process"
        KS["KafkaStreams<br/>Client Instance"]
        
        subgraph "Stream Threads"
            ST1["StreamThread 1"]
            ST2["StreamThread 2"]
            STN["StreamThread N"]
        end
        
        GST["GlobalStreamThread<br/>(Optional)"]
        
        KS --> ST1
        KS --> ST2
        KS --> STN
        KS --> GST
    end
    
    subgraph "Kafka Cluster"
        Topics["Input/Output Topics"]
        Changelogs["Changelog Topics"]
        OffsetsTopic["__consumer_offsets"]
    end
    
    ST1 --> Topics
    ST2 --> Topics
    STN --> Topics
    ST1 --> Changelogs
    ST2 --> Changelogs
    STN --> Changelogs
    ST1 --> OffsetsTopic
    GST --> Topics
```
Sources: [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:124-158](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:114-148]()

Each `KafkaStreams` instance:
- Creates multiple `StreamThread` instances based on `num.stream.threads` configuration [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:132]().
- Manages an optional `GlobalStreamThread` for global state stores [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:66]().
- Coordinates state transitions across all threads [streams/src/main/java/org/apache/kafka/streams/processor/internals/ThreadStateTransitionValidator.java:20-24]().

For deep architectural details, see [Architecture and Threading Model](#6.1).

Sources: [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:124-158](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:114-148]()

### StreamThread Processing Model

Each `StreamThread` is responsible for processing a subset of input partitions. The thread manages multiple tasks, each corresponding to a partition assignment [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:114-120]().

Title: StreamThread Internal Components
```mermaid
graph TB
    subgraph "StreamThread [StreamThread.java]"
        MainConsumer["mainConsumer<br/>Consumer&lt;byte[], byte[]&gt;"]
        
        TM["TaskManager [TaskManager.java]"]
        SU["StateUpdater<br/>(Background Thread)"]
        
        subgraph "Task Registry"
            AT1["StreamTask 1<br/>RUNNING"]
            AT2["StreamTask 2<br/>RUNNING"]
            ST1["StandbyTask 1<br/>RUNNING"]
        end
        
        MainConsumer --> TM
        TM --> AT1
        TM --> AT2
        TM --> ST1
        TM --> SU
    end
    
    subgraph "Per-Task Components"
        AT1 --> PG1["PartitionGroup<br/>Record Queues"]
        AT1 --> PT1["ProcessorTopology<br/>Source→Processor→Sink"]
        AT1 --> PSM1["ProcessorStateManager<br/>State Stores"]
        AT1 --> RC1["RecordCollector<br/>Output Buffer"]
    end
```
Sources: [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:98-114](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:77-159]()

The `StreamThread` coordinates:
- **mainConsumer**: Fetches records from input partitions [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:99-100]().
- **TaskManager**: Orchestrates task lifecycle and assignment handling [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:77-118]().
- **StateUpdater**: Asynchronously restores task state without blocking processing [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:117]().

Sources: [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:98-114](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:77-159]()

## Task Types and Processing

### StreamTask (Active Task)

`StreamTask` processes records from assigned input partitions. Each task maintains local state stores and produces output records [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:74]().

| Component | Class | Purpose |
|-----------|-------|---------|
| Input Management | `PartitionGroup` | Maintains per-partition record queues, orders by timestamp [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:86]() |
| Processing Logic | `ProcessorTopology` | Defines source→processor→sink DAG [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:128]() |
| State Management | `ProcessorStateManager` | Manages local and changelog state stores [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:135]() |
| Output Collection | `RecordCollector` | Buffers output records for producer [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:87]() |

**Key Processing Loop:**

Title: StreamTask Processing Flow
```mermaid
sequenceDiagram
    participant ST as StreamThread
    participant Task as StreamTask
    participant PG as PartitionGroup
    participant PT as ProcessorTopology
    participant RC as RecordCollector
    
    ST->>Task: process()
    Task->>PG: nextRecord()
    PG-->>Task: ConsumerRecord
    Task->>PT: process(record)
    PT->>RC: send(outputRecord)
    Task-->>ST: records processed count
```
Sources: [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:74-140](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:126-150]()

### StandbyTask (Replica Task)

`StandbyTask` maintains a replica of state stores for fault tolerance. It continuously consumes from changelog topics but does not process input records or produce output [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:116]().

For detailed task lifecycle management, state restoration, and standby processing, see [Task and State Management](#6.2).

Sources: [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:115-117]()

## State Management Architecture

State stores are backed by changelog topics for durability. The `ProcessorStateManager` coordinates between local storage and changelogs [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:135]().

The `StateUpdater` is a background component that handles state restoration asynchronously, decoupling it from record processing [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:158-159](). Local state directories are managed by `StateDirectory`, which handles locking to prevent concurrent access by multiple threads [streams/src/main/java/org/apache/kafka/streams/processor/internals/StateDirectory.java:89-131]().

For detailed state store implementations (RocksDB, in-memory, windowed, session, and versioned stores), see [State Stores](#6.4).

Sources: [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:126-150](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/StateDirectory.java:145-154]()

## Configuration and Topology

Stream processing applications are defined via topologies using either the low-level Processor API or the high-level DSL (`KStream`, `KTable`, joins, and windowing). Configuration is managed through `StreamsConfig`.

For topology construction details, DSL operators, partition assignment, and rebalancing protocols, see [Configuration and Topology](#6.3) and its subsections ([DSL: KStream, KTable and Joins](#6.3.1), [Partition Assignment and Rebalancing](#6.3.2)).

Sources: [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:139-143]()

## Processing Guarantees

### Exactly-Once Semantics (EOS)

When `processing.guarantee=exactly_once_v2` is configured, Kafka Streams uses transactions to ensure exactly-once processing [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:76]().

Title: EOS Transaction Flow
```mermaid
graph TB
    subgraph "Transaction Lifecycle"
        Init["StreamsProducer.initTransaction()"]
        Begin["beginTransaction()"]
        Process["Process records & update state"]
        Commit["commitTransaction()<br/>- Flush state to changelog<br/>- Send output records<br/>- Commit consumer offsets"]
        Abort["abortTransaction()"]
    end
    
    Init --> Begin
    Begin --> Process
    Process -->|Success| Commit
    Process -->|Error| Abort
    Commit --> Begin
    Abort --> Begin
```
Sources: [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:73-82](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamTask.java:82-83]()

## Code Entity Mapping

### Key Classes and Their Roles

Title: Kafka Streams Core Class Hierarchy
```mermaid
graph TB
    subgraph "Public API"
        KS["`**KafkaStreams**<br/>Main client class<br/>[KafkaStreams.java:64]`"]
        SB["`**StreamsBuilder**<br/>High-level DSL`"]
    end
    
    subgraph "Thread Management"
        ST["`**StreamThread**<br/>Processing thread<br/>[StreamThread.java:114]`"]
        TM["`**TaskManager**<br/>Task orchestration<br/>[TaskManager.java:77]`"]
    end
    
    subgraph "Task Execution"
        StreamTask["`**StreamTask**<br/>Active processing<br/>[StreamTask.java:74]`"]
        StandbyTask["`**StandbyTask**<br/>State replication<br/>[StandbyTask.java]`"]
    end
    
    subgraph "State Management"
        SU["`**StateUpdater**<br/>Async restoration<br/>[TaskManager.java:117]`"]
        SD["`**StateDirectory**<br/>Dir management<br/>[StateDirectory.java:89]`"]
    end
    
    KS --> ST
    ST --> TM
    TM --> StreamTask
    TM --> StandbyTask
    TM --> SU
    StreamTask --> SD
```
Sources: [streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java:64-74](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:114-148](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:77-159]()

## Configuration

Key configuration parameters for Kafka Streams are defined in `StreamsConfig` [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:90]().

| Configuration | Description |
|---------------|-------------|
| `application.id` | Unique identifier for the application [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:141]() |
| `bootstrap.servers` | Kafka cluster connection string [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:142]() |
| `num.stream.threads` | Number of `StreamThread` instances per client |
| `processing.guarantee` | `at_least_once` or `exactly_once_v2` [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:72-76]() |

Sources: [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:139-143](), [streams/src/main/java/org/apache/kafka/streams/StreamsConfig.java:72-82]()

## Related Child Pages

- [Architecture and Threading Model](#6.1) — KafkaStreams, StreamThread, TaskManager, task executors, record collectors, and the multi-threaded processing model.
- [Task and State Management](#6.2) — StreamTask, StandbyTask, ProcessorStateManager, global state, changelog restoration, and task lifecycle.
- [Configuration and Topology](#6.3) — StreamsConfig, StreamsBuilder/Topology, InternalTopologyBuilder, internal topic management, and the Processor API.
  - [DSL: KStream, KTable and Joins](#6.3.1) — KStreamImpl/KTableImpl DSL operators, stream-stream and foreign-key joins, windowing, and suppression.
  - [Partition Assignment and Rebalancing](#6.3.2) — StreamsPartitionAssignor, HighAvailabilityTaskAssignor, client-side assignment, and the new streams rebalance protocol client.
- [State Stores](#6.4) — RocksDB and in-memory stores, metered/caching/changelogging wrappers, windowed, session, and versioned stores.
- [Streams Testing Utilities](#6.5) — TopologyTestDriver, test-utils module, embedded cluster integration tests, and streams system tests.

---

