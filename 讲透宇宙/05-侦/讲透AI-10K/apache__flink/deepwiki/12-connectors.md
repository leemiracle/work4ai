<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 12 Connectors · fetched 2026-11-19 -->

# Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content.zh/docs/connectors/table/filesystem.md](docs/content.zh/docs/connectors/table/filesystem.md)
- [docs/content/docs/connectors/table/filesystem.md](docs/content/docs/connectors/table/filesystem.md)
- [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/AsyncSinkBase.java](flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/AsyncSinkBase.java)
- [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java](flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java)
- [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/ElementConverter.java](flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/ElementConverter.java)
- [flink-connectors/flink-connector-base/src/main/resources/log4j2.properties](flink-connectors/flink-connector-base/src/main/resources/log4j2.properties)
- [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/ArrayListAsyncSink.java](flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/ArrayListAsyncSink.java)
- [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/ArrayListDestination.java](flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/ArrayListDestination.java)
- [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/AsyncSinkBaseITCase.java](flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/AsyncSinkBaseITCase.java)
- [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriterTest.java](flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriterTest.java)
- [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/TestSinkInitContext.java](flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/TestSinkInitContext.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/src/AbstractFileSource.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/src/AbstractFileSource.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/src/FileSource.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/src/FileSource.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/AbstractFileSystemTable.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/AbstractFileSystemTable.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/DynamicPartitionWriter.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/DynamicPartitionWriter.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemCommitter.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemCommitter.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemConnectorOptions.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemConnectorOptions.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemOutputFormat.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemOutputFormat.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableFactory.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableFactory.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableSink.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableSink.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableSource.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableSource.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/GroupedPartitionWriter.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/GroupedPartitionWriter.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/LimitableBulkFormat.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/LimitableBulkFormat.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionCommitPolicyFactory.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionCommitPolicyFactory.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionLoader.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionLoader.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionTempFileManager.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionTempFileManager.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionWriter.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionWriter.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionWriterFactory.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/PartitionWriterFactory.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/SingleDirectoryWriter.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/SingleDirectoryWriter.java)
- [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/stream/PartitionCommitter.java](flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/stream/PartitionCommitter.java)
- [flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/src/FileSourceTextLinesITCase.java](flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/src/FileSourceTextLinesITCase.java)
- [flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/src/impl/TestIntReader.java](flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/src/impl/TestIntReader.java)
- [flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/table/FileSystemCommitterTest.java](flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/table/FileSystemCommitterTest.java)
- [flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/table/FileSystemOutputFormatTest.java](flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/table/FileSystemOutputFormatTest.java)
- [flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/table/PartitionTempFileManagerTest.java](flink-connectors/flink-connector-files/src/test/java/org/apache/flink/connector/file/table/PartitionTempFileManagerTest.java)
- [flink-core/src/main/java/org/apache/flink/api/common/functions/util/PrintSinkOutputWriter.java](flink-core/src/main/java/org/apache/flink/api/common/functions/util/PrintSinkOutputWriter.java)
- [flink-core/src/main/java/org/apache/flink/api/common/operators/MailOptionsImpl.java](flink-core/src/main/java/org/apache/flink/api/common/operators/MailOptionsImpl.java)
- [flink-core/src/main/java/org/apache/flink/api/common/operators/MailboxExecutor.java](flink-core/src/main/java/org/apache/flink/api/common/operators/MailboxExecutor.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/InitContext.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/InitContext.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/api/functions/sink/legacy/PrintSinkFunction.java](flink-runtime/src/main/java/org/apache/flink/streaming/api/functions/sink/legacy/PrintSinkFunction.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/Mail.java](flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/Mail.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/MailboxProcessor.java](flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/MailboxProcessor.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/TaskMailbox.java](flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/TaskMailbox.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/TaskMailboxImpl.java](flink-runtime/src/main/java/org/apache/flink/streaming/runtime/tasks/mailbox/TaskMailboxImpl.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/mailbox/SyncMailboxExecutor.java](flink-runtime/src/test/java/org/apache/flink/runtime/mailbox/SyncMailboxExecutor.java)
- [flink-runtime/src/test/java/org/apache/flink/streaming/runtime/tasks/mailbox/TaskMailboxImplTest.java](flink-runtime/src/test/java/org/apache/flink/streaming/runtime/tasks/mailbox/TaskMailboxImplTest.java)
- [flink-streaming-java/src/main/java/org/apache/flink/streaming/api/functions/sink/PrintSink.java](flink-streaming-java/src/main/java/org/apache/flink/streaming/api/functions/sink/PrintSink.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/functions/PrintSinkTest.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/api/functions/PrintSinkTest.java)
- [flink-table/flink-table-planner/src/test/java/org/apache/flink/connector/file/table/FileSystemTableSourceTest.java](flink-table/flink-table-planner/src/test/java/org/apache/flink/connector/file/table/FileSystemTableSourceTest.java)
- [flink-table/flink-table-planner/src/test/java/org/apache/flink/connector/file/table/FileSystemTableSourceWithPartitionsITCase.java](flink-table/flink-table-planner/src/test/java/org/apache/flink/connector/file/table/FileSystemTableSourceWithPartitionsITCase.java)
- [flink-test-utils-parent/flink-connector-test-utils/src/main/java/org/apache/flink/connector/testutils/source/TestingJobInfo.java](flink-test-utils-parent/flink-connector-test-utils/src/main/java/org/apache/flink/connector/testutils/source/TestingJobInfo.java)
- [flink-tests/src/test/java/org/apache/flink/test/runtime/DefaultSchedulerLocalRecoveryITCase.java](flink-tests/src/test/java/org/apache/flink/test/runtime/DefaultSchedulerLocalRecoveryITCase.java)

</details>



Flink's connector ecosystem provides the interface between the Flink runtime and external systems. The architecture is designed around a unified set of APIs for both batch and stream processing, allowing developers to build robust, exactly-once integrations with message queues, file systems, and databases.

### Connector Ecosystem Overview

The connector ecosystem is organized into several modules within the `flink-connectors` directory. It includes a shared base framework that standardizes common behaviors like batching, retries, and checkpointing.

**Core Connector Modules:**
*   `flink-connector-base`: The foundation for modern Source and Sink implementations.
*   `flink-connector-files`: Support for local and cloud-based file systems [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableFactory.java:61]().
*   `flink-connector-datagen`: Tools for generating synthetic data for testing.

For details on specific implementations, see the child pages:
*   [Connector Base Framework](#12.1)
*   [Kafka Connector](#12.2)
*   [File System Connector](#12.3)
*   [Sink Transformation and Exactly-Once](#12.4)

---

### Connector Base Framework

The Connector Base Framework (introduced via FLIP-27 for Sources and FLIP-143 for Sinks) provides abstract classes that handle the complexity of distributed state and resource management. A key component is the `AsyncSinkBase`, which simplifies the creation of sinks for destinations with asynchronous clients [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/AsyncSinkBase.java:33-49]().

The `AsyncSinkWriter` manages buffering, batching logic, and in-flight request tracking to ensure at-least-once semantics [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:46-56](). It uses a `RateLimitingStrategy` to manage backpressure and destination throughput [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:79]().

#### Async Sink Architecture
The following diagram illustrates how the `AsyncSinkWriter` interacts with the Flink Mailbox and external destinations.

```mermaid
graph TD
    subgraph "Flink Task Thread (Code Entity Space)"
        "InputT" --> "EC[ElementConverter]"
        "EC" --> "RB[RequestBuffer]"
        "MB[MailboxExecutor]" -- "triggers" --> "BC[BatchCreator]"
        "RB" --> "BC"
    end

    subgraph "Async Execution Space"
        "BC" -- "submitRequestEntries()" --> "Ext[External Destination]"
        "Ext" -- "Callback" --> "RH[ResultHandler]"
    end

    "RH" -- "enqueue" --> "MB"
    "RH" -- "update" --> "RLS[RateLimitingStrategy]"
```
**Sources:** [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:106-151](), [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:61-82](), [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:121-128]()

For details, see [Connector Base Framework](#12.1).

---

### Kafka Connector

The Kafka connector is Flink's most widely used integration, supporting high-throughput ingestion and exactly-once delivery. It utilizes the `KafkaSource` (FLIP-27) and `KafkaSink` (FLIP-143) implementations. The sink leverages a two-phase commit protocol, managed by the `KafkaWriter` and `KafkaCommitter`, to coordinate with Flink's checkpointing system.

For details, see [Kafka Connector](#12.2).

---

### File System Connector

The File System connector (`flink-connector-files`) provides a unified way to read and write data across various storage backends including HDFS, S3, GCS, and Azure Blob Storage [docs/content/docs/connectors/table/filesystem.md:29-30](). It supports multiple formats such as Parquet, ORC, Avro, and CSV [docs/content/docs/connectors/table/filesystem.md:96-102]().

The `FileSystemTableSource` and `FileSystemTableSink` integrate these capabilities into the Table API and SQL, allowing for partitioned reads and writes with automatic partition discovery [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableSource.java:84-91](), [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableSink.java:95-96]().

#### File System Connector Components
This diagram maps SQL connector concepts to the internal implementation classes.

```mermaid
graph LR
    subgraph "SQL / Table API Layer"
        "SQL[CREATE TABLE ... WITH 'connector'='filesystem']"
    end

    subgraph "Implementation (Code Entity Space)"
        "SQL" --> "FTF[FileSystemTableFactory]"
        "FTF" --> "FTS[FileSystemTableSource]"
        "FTF" --> "FTK[FileSystemTableSink]"
        "FTK" --> "FSC[FileSystemCommitter]"
        "FTS" --> "FS[FileSource]"
    end

    subgraph "External Storage"
        "FSC" -- "commitPartitions()" --> "FSYS[FileSystem Abstraction]"
    end
```
**Sources:** [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableFactory.java:59-65](), [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemCommitter.java:75-85](), [flink-connectors/flink-connector-files/src/main/java/org/apache/flink/connector/file/table/FileSystemTableSource.java:127-131]()

For details, see [File System Connector](#12.3).

---

### Sink Transformation and Exactly-Once

Achieving exactly-once semantics requires tight integration between the connector and Flink's checkpointing mechanism. The `SinkTransformationTranslator` maps high-level Sink definitions into the runtime graph. The `AsyncSinkWriter` supports at-least-once by flushing outstanding requests during `prepareCommit` [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:50-52]().

#### Exactly-Once Sink Flow
```mermaid
sequenceDiagram
    participant SWO as "SinkWriterOperator"
    participant CO as "CommitterOperator"
    participant Ext as "External System"

    Note over SWO, CO: Checkpoint Triggered
    SWO->>Ext: "flush & prepareCommit()"
    SWO->>CO: "Committable (Summary of changes)"
    Note over CO: Checkpoint Complete
    CO->>Ext: "commit(List<Committable>)"
    Ext-->>CO: "Success"
```
**Sources:** [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:50-52](), [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/ArrayListAsyncSink.java:77-84]()

For details, see [Sink Transformation and Exactly-Once](#12.4).

---

### Connector Configuration and Metrics

Connectors leverage the `WriterInitContext` to access Flink runtime services such as metrics, processing time, and mailbox executors [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/TestSinkInitContext.java:51-65]().

Common metrics tracked by the base framework include:
*   `numRecordsOut`: Total records sent [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/TestSinkInitContext.java:166-168]().
*   `numBytesOut`: Total bytes sent [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/TestSinkInitContext.java:170-172]().
*   `currentSendTime`: Latency of the current request [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/TestSinkInitContext.java:162-164]().

**Sources:** [flink-connectors/flink-connector-base/src/main/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriter.java:70-77](), [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriterTest.java:98-107]()

---

