<!-- source: DeepWiki mcp.deepwiki.com · repo apache/druid · page 3 Data Ingestion · fetched 2026-11-19 -->

# Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration/index.md](docs/configuration/index.md)
- [docs/development/extensions-core/avro.md](docs/development/extensions-core/avro.md)
- [docs/development/extensions-core/google.md](docs/development/extensions-core/google.md)
- [docs/development/extensions-core/hdfs.md](docs/development/extensions-core/hdfs.md)
- [docs/development/extensions-core/orc.md](docs/development/extensions-core/orc.md)
- [docs/ingestion/data-formats.md](docs/ingestion/data-formats.md)
- [docs/ingestion/hadoop.md](docs/ingestion/hadoop.md)
- [docs/ingestion/index.md](docs/ingestion/index.md)
- [docs/ingestion/ingestion-spec.md](docs/ingestion/ingestion-spec.md)
- [docs/ingestion/native-batch.md](docs/ingestion/native-batch.md)
- [docs/ingestion/schema-design.md](docs/ingestion/schema-design.md)
- [docs/ingestion/tasks.md](docs/ingestion/tasks.md)
- [docs/operations/basic-cluster-tuning.md](docs/operations/basic-cluster-tuning.md)
- [docs/operations/clean-metadata-store.md](docs/operations/clean-metadata-store.md)
- [docs/operations/metrics.md](docs/operations/metrics.md)
- [docs/querying/aggregations.md](docs/querying/aggregations.md)
- [docs/querying/dimensionspecs.md](docs/querying/dimensionspecs.md)
- [docs/querying/filters.md](docs/querying/filters.md)
- [docs/querying/nested-columns.md](docs/querying/nested-columns.md)
- [docs/release-info/migr-ansi-sql-null.md](docs/release-info/migr-ansi-sql-null.md)
- [docs/release-info/migr-mvd-array.md](docs/release-info/migr-mvd-array.md)
- [docs/release-info/migration-guide.md](docs/release-info/migration-guide.md)
- [docs/tutorials/tutorial-kerberos-hadoop.md](docs/tutorials/tutorial-kerberos-hadoop.md)
- [docs/tutorials/tutorial-sql-null.md](docs/tutorials/tutorial-sql-null.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolboxFactory.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolboxFactory.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskQueueConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskQueueConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/worker/WorkerTaskManager.java](indexing-service/src/main/java/org/apache/druid/indexing/worker/WorkerTaskManager.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/TaskToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/TaskToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunnerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLockConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLockConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueConcurrencyTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueConcurrencyTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueScaleTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueScaleTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskToolboxFactory.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskToolboxFactory.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/worker/WorkerTaskManagerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/worker/WorkerTaskManagerTest.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java)
- [processing/src/main/java/org/apache/druid/utils/CollectionUtils.java](processing/src/main/java/org/apache/druid/utils/CollectionUtils.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java)
- [processing/src/test/java/org/apache/druid/utils/CollectionUtilsTest.java](processing/src/test/java/org/apache/druid/utils/CollectionUtilsTest.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java)
- [server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java](server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java](server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java)
- [website/.spelling](website/.spelling)
- [website/sidebars.json](website/sidebars.json)

</details>



This document provides an overview of all data ingestion mechanisms in Apache Druid. It covers the three primary ingestion paths (batch, streaming, and SQL-based), the core components that orchestrate ingestion, and how tasks are executed and coordinated across the cluster.

For detailed information about specific ingestion topics, see:
- Task management and concurrency control: [Task Management and Locking](#3.1)
- Native batch ingestion details: [Batch Ingestion](#3.2)
- Kafka and Kinesis streaming: [Streaming Ingestion](#3.3)
- SQL INSERT/REPLACE operations: [Multi-Stage Query (MSQ) Ingestion](#3.4)
- Automatic and manual segment optimization: [Segment Compaction and Data Management](#3.5)

## Ingestion Architecture Overview

Druid's ingestion system is built around a service-oriented architecture where the Overlord service manages indexing tasks. These tasks are executed on MiddleManager (which spawns Peon processes) or Indexer services. The `TaskQueue` acts as the interface between task producers and the `TaskRunner` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:100-104]().

**Diagram: Ingestion Service Architecture**

```mermaid
graph TB
    subgraph "Ingestion Control Plane"
        Overlord["OverlordResource"]
        TaskMaster["TaskMaster"]
        TaskQueue["TaskQueue"]
        TaskStorage["TaskStorage<br/>(MetadataTaskStorage)"]
    end
    
    subgraph "Task Execution Plane"
        TaskRunner["TaskRunner<br/>(HttpRemoteTaskRunner)"]
        MiddleManager["MiddleManager"]
        Peon["Peon Process<br/>(Task Execution)"]
        Indexer["Indexer Service"]
    end
    
    subgraph "Streaming Supervision"
        SupervisorManager["SupervisorManager"]
        SeekableStreamSupervisor["SeekableStreamSupervisor"]
    end
    
    subgraph "Coordination"
        TaskLockbox["GlobalTaskLockbox"]
        MetadataCoord["IndexerMetadataStorageCoordinator"]
    end
    
    Overlord --> TaskMaster
    TaskMaster --> TaskQueue
    TaskMaster --> TaskRunner
    TaskQueue --> TaskStorage
    TaskRunner --> MiddleManager
    MiddleManager --> Peon
    TaskQueue --> Indexer
    
    SupervisorManager --> SeekableStreamSupervisor
    SeekableStreamSupervisor --> TaskQueue
    
    Peon --> TaskLockbox
    Peon --> MetadataCoord
```

Sources:
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:108-133]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java:42-63]()
- [docs/configuration/index.md:53-54]()

## Ingestion Paths

Druid supports three primary ingestion paths. All ingestion methods use ingestion tasks to load data, though they differ in how those tasks are triggered and managed [docs/ingestion/ingestion-spec.md:27-28]().

### Batch Ingestion
Native batch ingestion uses a one-time task, typically `index_parallel` (Parallel Task) or `index` [docs/ingestion/native-batch.md:30-33](). It reads from `inputSource` (e.g., S3, HDFS, Local) defined in the `ioConfig` and creates segments based on the `dataSchema` [docs/ingestion/ingestion-spec.md:29-36](). Parallel tasks orchestrate worker tasks to process portions of data concurrently [docs/ingestion/native-batch.md:55-58]().

### Streaming Ingestion
Streaming ingestion is controlled by a continuously-running supervisor (e.g., `KafkaSupervisor`) [docs/ingestion/index.md:53-54](). It manages a set of `SeekableStreamIndexTask` instances which read directly from systems like Apache Kafka or Amazon Kinesis [docs/ingestion/index.md:56-59](). These tasks provide exactly-once guarantees and allow querying of real-time arriving data [docs/ingestion/index.md:61-61]().

### SQL-based Ingestion (MSQ)
SQL-based ingestion uses the Multi-Stage Query (MSQ) engine to execute `INSERT` or `REPLACE` statements [docs/ingestion/index.md:68-71](). It uses a `query_controller` task to manage `query_worker` subtasks [docs/ingestion/index.md:70-72](). This method supports range partitioning via `CLUSTERED BY` and always produces perfect rollup [docs/ingestion/index.md:79-80]().

## Core Components

### TaskMaster and TaskQueue
The `TaskMaster` encapsulates the state of the Overlord leader, providing access to the `TaskRunner`, `TaskQueue`, and `SupervisorManager` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:124-130](). The `TaskQueue` manages the submission of `Task` objects and coordinates their lifecycle with persistence in `TaskStorage` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:100-107]().

### Ingestion Spec
Other than SQL-based ingestion, all methods require an _ingestion spec_ [docs/ingestion/ingestion-spec.md:27-28]().

| Component | Description | Key Classes/Fields |
|:---|:---|:---|
| **dataSchema** | Configures datasource, timestamp, dimensions, and metrics. | `DataSchema`, `TimestampSpec`, `DimensionsSpec` |
| **ioConfig** | Defines how to connect to the source and parse data. | `InputSource`, `InputFormat` |
| **tuningConfig** | Controls performance and resource parameters. | `IndexTuningConfig`, `MaxNumConcurrentSubTasks` |

Sources:
- [docs/ingestion/ingestion-spec.md:29-36]()
- [docs/ingestion/native-batch.md:67-68]()

### Data Handling and Formats
Druid supports various data formats including JSON, CSV, TSV, Parquet, and Orc [docs/ingestion/data-formats.md:26-29](). The `inputFormat` in `ioConfig` specifies how to parse records, including flattening nested JSON via `flattenSpec` [docs/ingestion/data-formats.md:82-89]().

**Diagram: Data Processing Pipeline**

```mermaid
graph LR
    Input["Input Data"]
    Parser["InputFormat<br/>(JSON, CSV, Parquet)"]
    TSpec["TimestampSpec<br/>(__time)"]
    DimIndexer["DimensionIndexer<br/>(Dictionary Encoding)"]
    Appenderator["Appenderator<br/>(In-memory Buffer)"]
    Segment["DataSegment<br/>(Deep Storage)"]

    Input --> Parser
    Parser --> TSpec
    TSpec --> DimIndexer
    DimIndexer --> Appenderator
    Appenderator --> Segment
```

Sources:
- [docs/ingestion/ingestion-spec.md:168-172]()
- [docs/ingestion/data-formats.md:78-82]()
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java:124-126]()

## Concurrency and Locking
Druid uses a locking mechanism to prevent conflicting tasks from modifying the same datasource and interval simultaneously. The `TaskLockbox` manages these locks [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:129-129](). Tasks check if they are "ready" by attempting to acquire necessary locks (e.g., `TimeChunkLock`) before execution [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java:149-157]().

| Feature | Description |
|:---|:---|
| **TaskLockbox** | Global registry of locks held by active tasks. |
| **Concurrent Append/Replace** | Allows adding data while simultaneously overwriting existing intervals. |
| **Tombstones** | Generated for `REPLACE` operations to indicate deleted data in specific intervals. |

Sources:
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:123-130]()
- [docs/ingestion/native-batch.md:102-108]()

## Monitoring and Management
Tasks emit metrics essential for monitoring ingestion performance, such as `ingest/events/processed` and `ingest/rows/output` [docs/operations/metrics.md:26-38](). Detailed task reports including `ingestionStatsAndErrors` are available via the Overlord API for both running and completed tasks [docs/ingestion/tasks.md:47-56]().

Sources:
- [docs/operations/metrics.md:26-38]()
- [docs/ingestion/tasks.md:176-180]()

---

