<!-- source: DeepWiki mcp.deepwiki.com · repo pathwaycom/pathway · page 3 Data Connectors · fetched 2026-11-19 -->

# Data Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/pathway/io/__init__.py](python/pathway/io/__init__.py)
- [python/pathway/io/deltalake/__init__.py](python/pathway/io/deltalake/__init__.py)
- [python/pathway/tests/test_io.py](python/pathway/tests/test_io.py)
- [src/connectors/data_format.rs](src/connectors/data_format.rs)
- [src/connectors/data_storage.rs](src/connectors/data_storage.rs)
- [src/connectors/mod.rs](src/connectors/mod.rs)
- [src/connectors/offset.rs](src/connectors/offset.rs)

</details>



Data connectors provide the I/O foundation for Pathway's real-time data processing framework. They handle ingestion from various data sources and output to multiple destinations, supporting both streaming and batch processing modes. The connector system abstracts away the complexities of different data formats and protocols while providing consistent interfaces for the dataflow engine.

For information about the LLM-specific document processing connectors, see [Document Processing and Parsing](#5.3). For details about the core dataflow processing after data ingestion, see [Table Operations](#2.3).

## Core Architecture

The connector system is built around a modular architecture with clear separation of concerns between data acquisition, parsing, and routing. The core abstractions enable consistent handling of diverse data sources while maintaining high performance for streaming workloads.

### Reader-Writer-Parser Model

```mermaid
graph TB
    subgraph "Connector Core Traits"
        Reader["Reader trait<br/>data_storage.rs:398"]
        ReaderBuilder["ReaderBuilder trait<br/>data_storage.rs:513"]
        Writer["Writer trait<br/>data_storage.rs:1284"]
        Parser["Parser trait<br/>data_format.rs:266"]
        Formatter["Formatter trait<br/>data_format.rs:474"]
    end
    
    subgraph "Data Flow"
        RawData["Raw Data<br/>bytes, files, messages"]
        ReaderContext["ReaderContext enum<br/>data_storage.rs:222"]
        ParsedEvent["ParsedEvent enum<br/>data_format.rs:100"]
        FormatterContext["FormatterContext struct<br/>data_format.rs:332"]
        OutputData["Output Data<br/>formatted for destination"]
    end
    
    subgraph "Orchestration"
        Connector["Connector struct<br/>mod.rs:102"]
        InputAdaptor["InputAdaptor trait<br/>adaptors::InputAdaptor"]
        ConnectorMonitor["ConnectorMonitor<br/>monitoring"]
    end
    
    RawData --> Reader
    Reader --> ReaderContext
    ReaderContext --> Parser
    Parser --> ParsedEvent
    ParsedEvent --> InputAdaptor
    
    InputAdaptor --> Formatter
    Formatter --> FormatterContext
    FormatterContext --> Writer
    Writer --> OutputData
    
    ReaderBuilder --> Reader
    Connector --> Reader
    Connector --> Parser
    ConnectorMonitor --> Connector
```

Sources: [src/connectors/data_storage.rs:398-511](), [src/connectors/data_format.rs:266-278](), [src/connectors/mod.rs:102-112]()

### Storage Type Classification

The system categorizes connectors by their `StorageType`, which determines persistence behavior, offset management, and frontier merging strategies:

```mermaid
graph LR
    subgraph "StorageType enum"
        FileSystem["FileSystem<br/>Local files"]
        Kafka["Kafka<br/>Message streams"]
        Python["Python<br/>Custom connectors"]
        Sqlite["Sqlite<br/>Database"]
        DeltaLake["DeltaLake<br/>Data lake"]
        Nats["Nats<br/>Message streams"]
        PosixLike["PosixLike<br/>POSIX filesystems"]
        Iceberg["Iceberg<br/>Data lake"]
        Mqtt["Mqtt<br/>IoT messaging"]
    end
    
    subgraph "Persistence Strategies"
        OffsetBased["Offset-based<br/>Kafka, Nats, Mqtt"]
        PositionBased["Position-based<br/>FileSystem, PosixLike"]
        VersionBased["Version-based<br/>DeltaLake, Iceberg"]
        CustomBased["Custom<br/>Python, Sqlite"]
    end
    
    Kafka --> OffsetBased
    Nats --> OffsetBased
    Mqtt --> OffsetBased
    
    FileSystem --> PositionBased
    PosixLike --> PositionBased
    
    DeltaLake --> VersionBased
    Iceberg --> VersionBased
    
    Python --> CustomBased
    Sqlite --> CustomBased
```

Sources: [src/connectors/data_storage.rs:358-396](), [src/connectors/offset.rs:16-70]()

## Connector Implementations

### File System Connectors

File system connectors handle various file formats through the POSIX-like interface, supporting both local and cloud storage backends.

| Connector Type | Primary Class | Format Support | Key Features |
|---------------|---------------|----------------|--------------|
| CSV | `CsvParser` | CSV, TSV | Schema validation, custom separators |
| JSON Lines | `JsonLinesParser` | JSONL | Streaming JSON processing |
| Plaintext | `PlaintextParser` | UTF-8 text | Line-by-line processing |
| Binary | `BinaryParser` | Raw bytes | Direct byte stream access |
| Parquet | Via Arrow integration | Parquet | Columnar data processing |

Sources: [python/pathway/io/csv/__init__.py](), [python/pathway/io/jsonlines/__init__.py](), [python/pathway/io/plaintext/__init__.py]()

### Cloud Storage Connectors

Cloud connectors extend file system functionality with cloud-specific authentication and optimization:

```mermaid
graph TB
    subgraph "Cloud Storage Architecture"
        S3Settings["AwsS3Settings<br/>_io_helpers.py"]
        MinIOSettings["MinIOSettings<br/>minio/__init__.py"]
        AzureSettings["azure_storage<br/>Azure Blob integration"]
        GDriveSettings["Google Drive API<br/>gdrive/__init__.py"]
    end
    
    subgraph "Storage Backends"
        S3["S3 Compatible<br/>AWS, MinIO, Wasabi, DigitalOcean"]
        Azure["Azure Blob Storage<br/>azure_storage_blobs"]
        GDrive["Google Drive<br/>Drive API v3"]
    end
    
    subgraph "Common Features"
        Auth["Authentication<br/>Keys, tokens, IAM"]
        Streaming["Streaming Downloads<br/>Parallel processing"]
        Metadata["Object Metadata<br/>Timestamps, versions"]
        Monitoring["Progress Tracking<br/>Backpressure control"]
    end
    
    S3Settings --> S3
    MinIOSettings --> S3
    AzureSettings --> Azure
    GDriveSettings --> GDrive
    
    S3 --> Auth
    Azure --> Auth
    GDrive --> Auth
    
    S3 --> Streaming
    Azure --> Streaming
    GDrive --> Streaming
    
    S3 --> Metadata
    Azure --> Metadata
    GDrive --> Metadata
    
    S3 --> Monitoring
    Azure --> Monitoring
    GDrive --> Monitoring
```

Sources: [python/pathway/internals/_io_helpers.py:18-100](), [python/pathway/io/s3/__init__.py](), [python/pathway/io/minio/__init__.py]()

### Streaming Message Connectors

Message queue connectors provide real-time data ingestion with exactly-once semantics and automatic offset management:

| Connector | Implementation | Key Features |
|-----------|----------------|--------------|
| Kafka | `KafkaReader`/`KafkaWriter` | Partition-aware, schema registry support |
| Redpanda | Kafka-compatible | High-performance Kafka alternative |
| NATS | `NatsReader`/`NatsWriter` | Lightweight messaging, subject-based routing |
| MQTT | `MqttReader`/`MqttWriter` | IoT messaging, QoS levels |

Sources: [src/connectors/data_storage.rs:1450-1650](), [python/pathway/io/kafka/__init__.py](), [python/pathway/io/nats/__init__.py]()

### Data Lake Connectors

Data lake connectors handle versioned, ACID-compliant table formats with optimized query performance:

```mermaid
graph TB
    subgraph "Delta Lake Integration"
        DeltaTableReader["DeltaTableReader<br/>data_lake/delta.rs"]
        DeltaTableWriter["LakeWriter<br/>data_lake/mod.rs"]
        TableOptimizer["TableOptimizer<br/>deltalake/__init__.py:92"]
    end
    
    subgraph "Iceberg Integration"
        IcebergReader["IcebergReader<br/>data_lake/iceberg.rs"]
        IcebergCatalog["Catalog Support<br/>REST, Glue, Hive"]
        IcebergStorage["Storage Backends<br/>S3, HDFS, local"]
    end
    
    subgraph "Common Capabilities"
        VersionTracking["Version Tracking<br/>Atomic updates"]
        SchemaEvolution["Schema Evolution<br/>Backward compatibility"]
        TimeTravel["Time Travel<br/>Historical queries"]
        Optimization["Optimization<br/>VACUUM, OPTIMIZE"]
    end
    
    DeltaTableReader --> VersionTracking
    DeltaTableWriter --> VersionTracking
    IcebergReader --> VersionTracking
    
    DeltaTableReader --> SchemaEvolution
    IcebergReader --> SchemaEvolution
    
    DeltaTableReader --> TimeTravel
    IcebergReader --> TimeTravel
    
    TableOptimizer --> Optimization
    IcebergCatalog --> Optimization
```

Sources: [src/connectors/data_lake/delta.rs](), [src/connectors/data_lake/iceberg.rs](), [python/pathway/io/deltalake/__init__.py:92-308]()

### Database Connectors

Database connectors provide both read and write capabilities with transaction support and type mapping:

| Database | Reader Class | Writer Class | Key Features |
|----------|--------------|--------------|--------------|
| PostgreSQL | `PostgresReader` | `PostgresWriter` | JSONB support, array types, pgvector |
| SQLite | `SqliteReader` | `SqliteWriter` | Embedded database, file-based |
| MongoDB | N/A | `MongoWriter` | Document storage, BSON format |
| QuestDB | N/A | `QuestDBWriter` | Time-series optimized |
| DynamoDB | N/A | `DynamoDBWriter` | NoSQL, AWS integration |

Sources: [python/pathway/io/postgres/__init__.py](), [python/pathway/io/sqlite/__init__.py](), [python/pathway/io/mongodb/__init__.py]()

## Data Flow and Processing

### Offset Management and Persistence

The connector system uses a sophisticated offset tracking mechanism to ensure exactly-once processing and enable recovery from failures:

```mermaid
graph TB
    subgraph "Offset Types"
        KafkaOffset["KafkaOffset<br/>topic, partition, offset"]
        FilePosition["FilePosition<br/>path, bytes_offset, entries_read"]
        S3ObjectPosition["S3ObjectPosition<br/>path, bytes_offset, entries_read"]
        DeltaTablePosition["DeltaTablePosition<br/>version, rows_read_within_version"]
        PythonCursor["PythonCursor<br/>external_offset, entries_read"]
    end
    
    subgraph "Frontier Management"
        OffsetAntichain["OffsetAntichain<br/>persistence/frontier.rs"]
        FrontierMerging["merge_two_frontiers()<br/>Storage-specific logic"]
        PersistentStorage["WorkerPersistentStorage<br/>Snapshot persistence"]
    end
    
    subgraph "Recovery Process"
        SnapshotReader["SnapshotReader<br/>Read persisted state"]
        FrontierRecovery["frontier_for()<br/>Reconstruct position"]
        SeekOperation["seek()<br/>Resume from position"]
    end
    
    KafkaOffset --> OffsetAntichain
    FilePosition --> OffsetAntichain
    S3ObjectPosition --> OffsetAntichain
    DeltaTablePosition --> OffsetAntichain
    PythonCursor --> OffsetAntichain
    
    OffsetAntichain --> FrontierMerging
    FrontierMerging --> PersistentStorage
    
    PersistentStorage --> SnapshotReader
    SnapshotReader --> FrontierRecovery
    FrontierRecovery --> SeekOperation
```

Sources: [src/connectors/offset.rs:16-152](), [src/connectors/mod.rs:296-325](), [src/connectors/data_storage.rs:416-504]()

### Error Handling and Monitoring

Connectors implement comprehensive error handling with configurable retry strategies and detailed monitoring:

```mermaid
graph LR
    subgraph "Error Types"
        ReadError["ReadError<br/>I/O, parsing, format errors"]
        WriteError["WriteError<br/>Connection, serialization errors"]
        ConversionError["ConversionError<br/>Type conversion failures"]
    end
    
    subgraph "Error Handling"
        RetryLogic["Retry Logic<br/>Exponential backoff"]
        ErrorSkipping["Error Skipping<br/>skip_all_errors flag"]
        ErrorLogging["Error Logging<br/>Limited rate, context"]
    end
    
    subgraph "Monitoring"
        ConnectorMonitor["ConnectorMonitor<br/>Progress tracking"]
        BacklogTracker["BacklogTracker<br/>Backpressure detection"]
        PerformanceMetrics["Metrics<br/>Throughput, latency"]
    end
    
    ReadError --> RetryLogic
    WriteError --> RetryLogic
    ConversionError --> ErrorSkipping
    
    RetryLogic --> ErrorLogging
    ErrorSkipping --> ErrorLogging
    
    ErrorLogging --> ConnectorMonitor
    ConnectorMonitor --> BacklogTracker
    BacklogTracker --> PerformanceMetrics
```

Sources: [src/connectors/data_storage.rs:264-326](), [src/connectors/mod.rs:100-112](), [src/connectors/monitoring.rs]()

## Integration with Pathway Engine

### Table Creation and Schema Handling

Connectors integrate with Pathway's table system through standardized schema definitions and automatic type inference:

```mermaid
graph TB
    subgraph "Schema Definition"
        PythonSchema["Python Schema Class<br/>@pw.Schema decorator"]
        ColumnDefinition["ColumnDefinition<br/>Type, primary key, defaults"]
        TypeMapping["Type Mapping<br/>Python ↔ Rust ↔ External"]
    end
    
    subgraph "Connector Integration"
        DataSource["DataSource<br/>internals/datasource.py"]
        TableCreation["table_from_datasource<br/>table_io.py"]
        StreamingTable["Streaming Table<br/>Real-time updates"]
    end
    
    subgraph "Engine Integration"
        GraphRunner["GraphRunner<br/>Execution orchestrator"]
        DataflowGraph["DataflowGraph<br/>Computation graph"]
        TimestampManagement["Timestamp Management<br/>Event-time processing"]
    end
    
    PythonSchema --> ColumnDefinition
    ColumnDefinition --> TypeMapping
    TypeMapping --> DataSource
    DataSource --> TableCreation
    TableCreation --> StreamingTable
    
    StreamingTable --> GraphRunner
    GraphRunner --> DataflowGraph
    DataflowGraph --> TimestampManagement
```

Sources: [python/pathway/internals/datasource.py](), [python/pathway/internals/table_io.py](), [python/pathway/internals/schema.py]()

Data connectors form the foundation of Pathway's real-time processing capabilities, providing robust, scalable, and fault-tolerant data ingestion and output across a wide variety of sources and destinations. The modular architecture enables easy extension while maintaining consistent behavior and performance characteristics across all connector types.

---

