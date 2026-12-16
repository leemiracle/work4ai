<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 6 Storage Layer · fetched 2026-11-19 -->

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/test-normal.sh](data/test-normal.sh)
- [data/test.sh](data/test.sh)
- [data/test2.sh](data/test2.sh)
- [data/test3.sh](data/test3.sh)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala)
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala](storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala)
- [tests/pio_tests/engines/recommendation-engine/build.sbt](tests/pio_tests/engines/recommendation-engine/build.sbt)

</details>



The Storage Layer in Apache PredictionIO provides a flexible abstraction for persisting various types of data required by the system. It supports multiple storage backends and defines a consistent API for accessing and managing different data entities. This page explains the architecture and components of the storage system, how storage backends are configured, and how different types of data are stored.

For information about specific storage backend configurations, see [Storage Configuration](#6.1), [HBase Storage](#6.2), and [Other Storage Options](#6.3).

## Architecture Overview

The Storage Layer in PredictionIO is designed to be pluggable, allowing different storage backends to be used for different types of data. The system divides storage into three main repositories: Event Data Repository, Metadata Repository, and Model Data Repository.

```mermaid
flowchart TD
    subgraph "PredictionIO Storage Layer"
        SL["Storage Layer"]
        SL --> ER["Event Repository"]
        SL --> MR["Metadata Repository"]
        SL --> MDR["Model Data Repository"]
        
        ER --> LES["LEvents Interface"]
        ER --> PES["PEvents Interface"]
        
        MR --> AP["Apps"]
        MR --> AK["AccessKeys"]
        MR --> CH["Channels"]
        MR --> EI["EngineInstances"]
        MR --> EV["EvaluationInstances"]
        
        LES -.-> ESLE["ESLEvents Implementation"]
        PES -.-> ESPE["ESPEvents Implementation"]
        AP -.-> ESAP["ESApps Implementation"]
        AK -.-> ESAK["ESAccessKeys Implementation"]
        CH -.-> ESCH["ESChannels Implementation"]
        EI -.-> ESEI["ESEngineInstances Implementation"]
        EV -.-> ESEV["ESEvaluationInstances Implementation"]
    end

    CLI["Command Line Interface"] --> SL
    ES["Event Server"] --> SL
    ENG["Engine Server"] --> SL
```

Sources: 
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:39-177]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala:39-158]()

## Storage Repositories

The Storage Layer divides data into three primary repositories, each with specific responsibilities:

### 1. Event Data Repository

The Event Data Repository stores user events collected through the Event Server. These events are the primary input data for training machine learning models. The repository provides two interfaces:

- **LEvents (Local Events)**: For direct, local access to event data.
- **PEvents (Parallel Events)**: For distributed access to event data via Apache Spark.

### 2. Metadata Repository

The Metadata Repository stores system metadata such as:

- **Apps**: Application information
- **AccessKeys**: API access keys for applications
- **Channels**: Data channels for applications
- **EngineInstances**: Engine instance metadata
- **EvaluationInstances**: Evaluation instance metadata

### 3. Model Data Repository

The Model Data Repository stores trained machine learning models. This allows trained models to be persisted and loaded for making predictions.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:39-177]()

## Storage Backend Configuration

PredictionIO supports multiple storage backends. The configuration for these backends is specified in the `pio-env.sh` file. Different storage backends can be configured for different repositories.

```mermaid
flowchart TD
    subgraph "Configuration"
        conf["pio-env.sh"]
    end

    subgraph "Storage Layer"
        SL["Storage Layer"]
        
        subgraph "Event Data Repository"
            ER["Event Repository"]
            ER --> ES_E["Elasticsearch"]
            ER --> HB_E["HBase"]
            ER --> JDBC_E["JDBC (MySQL/PostgreSQL)"]
        end
        
        subgraph "Metadata Repository"
            MR["Metadata Repository"]
            MR --> ES_M["Elasticsearch"]
            MR --> JDBC_M["JDBC (MySQL/PostgreSQL)"]
        end
        
        subgraph "Model Data Repository"
            MDR["Model Data Repository"]
            MDR --> LOCAL["Local File System"]
            MDR --> HDFS["Hadoop Distributed File System"]
            MDR --> S3["Amazon S3"]
        end
        
        SL --> ER
        SL --> MR
        SL --> MDR
    end
    
    conf --> SL
```

The storage configuration includes the following types of settings:

1. **Storage Sources**: Specifies which storage backend to use for each repository
2. **Connection Parameters**: Host, port, credentials, etc. for each storage backend
3. **Storage-Specific Settings**: Settings specific to each storage backend type

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala:258-270]()

## Event Storage Interface

The event storage system is a core component of PredictionIO's storage layer. It provides interfaces for storing and retrieving events, which are the primary input data for training machine learning models.

### Local Events (LEvents)

The `LEvents` interface provides methods for direct access to event data:

```mermaid
classDiagram
    class LEvents {
        +init(appId, channelId): Boolean
        +remove(appId, channelId): Boolean
        +close(): Unit
        +futureInsert(event, appId, channelId): Future[String]
        +futureInsertBatch(events, appId, channelId): Future[Seq[String]]
        +futureGet(eventId, appId, channelId): Future[Option[Event]]
        +futureDelete(eventId, appId, channelId): Future[Boolean]
        +futureFind(appId, channelId, startTime, untilTime, ...): Future[Iterator[Event]]
    }
```

The Elasticsearch implementation of this interface (`ESLEvents`) creates an index for each app and channel combination and stores events as documents within that index. The document schema includes fields such as `eventId`, `event`, `entityType`, `entityId`, `targetEntityType`, `targetEntityId`, `properties`, `eventTime`, `tags`, `prId`, and `creationTime`.

### Parallel Events (PEvents)

The `PEvents` interface provides methods for distributed access to event data via Apache Spark:

```mermaid
classDiagram
    class PEvents {
        +find(appId, channelId, startTime, untilTime, ...): RDD[Event]
        +write(events, appId, channelId): Unit
        +delete(eventIds, appId, channelId): Unit
    }
```

The Elasticsearch implementation of this interface (`ESPEvents`) uses Elasticsearch's Hadoop integration to read and write data in a distributed manner.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()

## Metadata Storage

The metadata storage system stores various types of metadata required by PredictionIO:

```mermaid
classDiagram
    class Apps {
        +insert(app): Option[Int]
        +get(id): Option[App]
        +getByName(name): Option[App]
        +getAll(): Seq[App]
        +update(app): Unit
        +delete(id): Unit
    }
    
    class AccessKeys {
        +insert(accessKey): Option[String]
        +get(id): Option[AccessKey]
        +getAll(): Seq[AccessKey]
        +getByAppid(appid): Seq[AccessKey]
        +update(accessKey): Unit
        +delete(id): Unit
    }
    
    class Channels {
        +insert(channel): Option[Int]
        +get(id): Option[Channel]
        +getByAppid(appid): Seq[Channel]
        +update(channel): Boolean
        +delete(id): Unit
    }
    
    class EngineInstances {
        +insert(i): String
        +get(id): Option[EngineInstance]
        +getAll(): Seq[EngineInstance]
        +getCompleted(engineId, engineVersion, engineVariant): Seq[EngineInstance]
        +getLatestCompleted(engineId, engineVersion, engineVariant): Option[EngineInstance]
        +update(i): Unit
        +delete(id): Unit
    }
    
    class EvaluationInstances {
        +insert(i): String
        +get(id): Option[EvaluationInstance]
        +getAll(): Seq[EvaluationInstance]
        +getCompleted(): Seq[EvaluationInstance]
        +update(i): Unit
        +delete(id): Unit
    }
```

The Elasticsearch implementations of these interfaces create separate indices for each type of metadata and provide methods for CRUD operations on those indices.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESApps.scala:39-177]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESAccessKeys.scala:39-158]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESChannels.scala:38-154]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEngineInstances.scala:39-225]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEvaluationInstances.scala:39-177]()

## Event Data Structure

The Event is the core data structure used in the storage layer to capture user interactions. Events are collected through the Event Server API and stored in the Event Data Repository. The Event structure includes:

| Field | Type | Description |
|-------|------|-------------|
| eventId | String | Unique identifier for the event |
| event | String | Name of the event (e.g., "purchase", "view", etc.) |
| entityType | String | Type of the entity associated with the event |
| entityId | String | ID of the entity |
| targetEntityType | Option[String] | Type of the target entity, if any |
| targetEntityId | Option[String] | ID of the target entity, if any |
| properties | DataMap | Additional properties of the event |
| eventTime | DateTime | Time when the event occurred |
| tags | Seq[String] | Tags associated with the event |
| prId | Option[String] | Prediction ID, if this event was generated from a prediction |
| creationTime | DateTime | Time when the event was created in the system |

The Elasticsearch implementation indexes these fields to enable efficient querying and filtering of events.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:107-118]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESEventsUtil.scala:88-100]()

## Event Storage Flow

The following diagram illustrates the flow of events through the storage layer:

```mermaid
sequenceDiagram
    participant Client
    participant EventServer
    participant ESLEvents
    participant Elasticsearch
    participant ESPEvents
    participant Spark
    
    Client->>EventServer: Send event
    EventServer->>ESLEvents: futureInsert(event, appId, channelId)
    ESLEvents->>Elasticsearch: PUT /{index}/{type}/{id}
    Elasticsearch-->>ESLEvents: Response
    ESLEvents-->>EventServer: eventId
    EventServer-->>Client: Success response
    
    note over ESPEvents,Spark: Batch training or query operation
    Spark->>ESPEvents: find(appId, channelId, ...)
    ESPEvents->>Elasticsearch: Query via Elasticsearch-Hadoop
    Elasticsearch-->>ESPEvents: Events as RDD
    ESPEvents-->>Spark: RDD[Event]
```

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:96-139]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:65-94]()

## Storage Backend Implementations

The storage layer is designed to support multiple backend implementations. The provided code primarily demonstrates the Elasticsearch implementation, but the architecture supports other backends such as JDBC (MySQL/PostgreSQL), HBase, and local file system.

### Elasticsearch Implementation

The Elasticsearch implementation uses the Elasticsearch REST client to interact with the Elasticsearch cluster. It creates indices for each type of data and maps the domain objects to JSON documents that can be stored in Elasticsearch. The implementation includes:

1. **Index Mapping**: Defines the structure of the indices in Elasticsearch
2. **Data Conversion**: Converts between domain objects and JSON documents
3. **Query Building**: Constructs queries to retrieve data from Elasticsearch
4. **Batch Operations**: Supports batch insertions and updates for efficiency

### Storage Client Configuration

The storage client configuration is encapsulated in the `StorageClientConfig` class. This configuration is used to initialize the storage clients and includes properties such as:

1. **Hosts**: The hostnames of the storage servers
2. **Ports**: The ports on which the storage servers are listening
3. **Schemes**: The protocols to use (e.g., http, https)
4. **Refresh Policy**: Whether to refresh indices immediately after writes

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESUtils.scala:258-270]()
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESLEvents.scala:41-296]()

## Sequence Generation

The storage layer includes a sequence generation mechanism for creating unique IDs for entities such as Apps, Channels, and Engine Instances. The sequence generator uses the storage backend to maintain sequence counters.

In the Elasticsearch implementation, the sequence generator is implemented in the `ESSequences` class, which uses Elasticsearch's document versioning to generate monotonically increasing sequence numbers.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESSequences.scala:37-73]()

## Integration with Spark

PredictionIO uses Apache Spark for distributed data processing and machine learning. The storage layer integrates with Spark through the `PEvents` interface, which provides methods for reading and writing event data in a distributed manner.

The Elasticsearch implementation of the `PEvents` interface uses Elasticsearch's Hadoop integration to efficiently transfer data between Elasticsearch and Spark. This allows for efficient distributed processing of large event datasets during model training and evaluation.

Sources:
- [storage/elasticsearch/src/main/scala/org/apache/predictionio/data/storage/elasticsearch/ESPEvents.scala:44-137]()

## Summary

The Storage Layer in Apache PredictionIO provides a flexible, pluggable architecture for storing and retrieving various types of data required by the system. It supports multiple storage backends and defines a consistent API for accessing and managing different data entities. The event storage is particularly important as it stores the primary input data for training machine learning models.

Key features of the Storage Layer include:
- Support for multiple storage backends
- Separate repositories for different types of data
- Interfaces for both direct and distributed access to data
- Integration with Apache Spark for distributed processing
- Flexible configuration of storage backends

By understanding the Storage Layer, developers can effectively configure and customize PredictionIO to meet their specific storage requirements and scale their machine learning applications.

---

