<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 7 Kafka Connect · fetched 2026-11-19 -->

# Kafka Connect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/ConnectorConfig.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/ConnectorConfig.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Herder.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Herder.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationChain.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationChain.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationStage.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationStage.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/rest/resources/ConnectorsResource.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/rest/resources/ConnectorsResource.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerder.java](connect/runtime/src/main/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerder.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/integration/ConnectorValidationIntegrationTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/integration/ConnectorValidationIntegrationTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/AbstractHerderTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/AbstractHerderTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/ConnectorConfigTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/ConnectorConfigTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/TransformationStageTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/TransformationStageTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/DistributedHerderTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/distributed/DistributedHerderTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/rest/resources/ConnectorsResourceTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/rest/resources/ConnectorsResourceTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerderTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerderTest.java)
- [connect/runtime/src/test/java/org/apache/kafka/connect/util/TopicCreationTest.java](connect/runtime/src/test/java/org/apache/kafka/connect/util/TopicCreationTest.java)

</details>



## Purpose and Scope

Kafka Connect is a framework for integrating Apache Kafka with external data systems. It provides a scalable, reliable way to stream data between Kafka and databases, key-value stores, search indexes, file systems, and other data sources and sinks. Connect eliminates the need to write custom producer and consumer code for common integration scenarios.

This page provides an overview of the Kafka Connect framework and its plugin system. For detailed information about the Connect runtime architecture, workers, connectors, and REST API, see [Connect Framework Overview](#7.1). For in-depth coverage of Single Message Transformations and predicates, see [Transformations and Predicates](#7.2). For cross-cluster replication, see [MirrorMaker and Cross-Cluster Replication](#7.3). For internal storage topics and backing stores, see [Connect Storage and Internal Topics](#7.4). For plugin isolation, classloading, and the `connect-plugin-path` tool, see [Plugin Isolation and Classloading](#7.5).

## Architecture Overview

Kafka Connect operates on a plugin-based architecture managed by a `Herder` which coordinates work across `Workers`.

### Code-to-System Mapping: The Herder and Worker
The following diagram illustrates how the high-level concepts map to core classes in the `connect/runtime` module.

```mermaid
graph TB
    subgraph "Control Plane (Herder)"
        direction TB
        H["Herder (Interface)"]
        AH["AbstractHerder"]
        DH["DistributedHerder"]
        SH["StandaloneHerder"]
        
        H --> AH
        AH --> DH
        AH --> SH
    end
    
    subgraph "Execution Plane (Worker)"
        direction TB
        W["Worker"]
        WT["WorkerTask (Abstract)"]
        WST["WorkerSourceTask"]
        WSiT["WorkerSinkTask"]
        EWST["ExactlyOnceWorkerSourceTask"]
        
        W -->|"manages"| WT
        WT --> WST
        WT --> WSiT
        WST --> EWST
    end

    subgraph "Storage Layer"
        CBS["ConfigBackingStore"]
        SBS["StatusBackingStore"]
        OBS["OffsetBackingStore"]
    end

    DH -->|"coordinates via"| CBS
    DH -->|"updates"| SBS
    W -->|"persists via"| OBS
    DH -->|"triggers"| W
```
*Sources: [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Worker.java:140-145](), [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:128-140](), [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerder.java:72-80]()*

**Key Components:**

| Component | Purpose | Mode |
|-----------|---------|------|
| **Worker** | Runtime process that executes connectors and tasks. Managed by the `Worker` class [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Worker.java:140](). | Standalone or Distributed |
| **Herder** | Orchestrator that manages connector configurations and assignments. `DistributedHerder` uses Kafka's group coordination [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:128-137](). | `DistributedHerder` or `StandaloneHerder` |
| **Connector** | Defines the integration logic. `SourceConnector` or `SinkConnector` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java:53-54](). | Plugin-based |
| **Task** | The unit of parallelism. `WorkerSourceTask` handles data ingestion while `WorkerSinkTask` handles data export. | Created by Connectors |
| **Backing Store** | Persistent storage for configs, status, and offsets. Includes `ConfigBackingStore` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:71]() and `StatusBackingStore` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:73](). | Internal Kafka Topics |

Connect workers can run in **standalone mode** for simple agents via `StandaloneHerder` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerder.java:72]() or **distributed mode** for production clusters via `DistributedHerder` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:128](). In distributed mode, workers use protocols like `CONNECT_PROTOCOL_V2` to rebalance tasks incrementally [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:124]().

Sources: [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Worker.java:140-145](), [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:128-140](), [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerder.java:72-80]().

## Data Pipeline and Transformations

Connect processes records through a pipeline involving `Converter` plugins, `Transformation` stages, and `Predicate` filters.

### Code Entity Space: The Record Pipeline
The diagram below shows how records flow through the internal `WorkerTask` implementations.

```mermaid
graph LR
    subgraph "Ingestion (SourceTask)"
        direction LR
        ST["SourceTask"]
        TC["TransformationChain"]
        KC["Converter (Key)"]
        VC["Converter (Value)"]
        P["KafkaProducer"]
        
        ST -->|"SourceRecord"| TC
        TC -->|"Transformed Record"| KC
        TC -->|"Transformed Record"| VC
        KC & VC -->|"ProducerRecord"| P
    end

    subgraph "Export (SinkTask)"
        direction LR
        C["KafkaConsumer"]
        KC2["Converter (Key)"]
        VC2["Converter (Value)"]
        TC2["TransformationChain"]
        SiT["SinkTask"]
        
        C -->|"ConsumerRecord"| KC2
        C -->|"ConsumerRecord"| VC2
        KC2 & VC2 --> TC2
        TC2 -->|"SinkRecord"| SiT
    end
```
*Sources: [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationChain.java:1](), [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationStage.java:31]()*

### Single Message Transformations (SMTs)
SMTs allow lightweight, per-record modifications. They are implemented by the `Transformation` interface and managed within a `TransformationChain` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationChain.java:1](). Each step in the chain is a `TransformationStage` which may include a `Predicate` to determine if the transformation should apply [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationStage.java:31]().

Key configurations handled by `AbstractHerder` include:
* **Key/Value Converters**: Configured via `KEY_CONVERTER_CLASS_CONFIG` and `VALUE_CONVERTER_CLASS_CONFIG` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java:102-104]().
* **Header Converters**: Configured via `HEADER_CONVERTER_CLASS_CONFIG` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java:100]().

For a full list and configuration details, see [Transformations and Predicates](#7.2).

Sources: [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java:100-104]().

## MirrorMaker 2 (MM2)

MirrorMaker 2 is built on the Connect framework to provide cross-cluster replication. It utilizes specialized connectors to replicate data, offsets, and heartbeats. MM2 leverages Connect's scalability and the `DistributedHerder`'s ability to spread work across a cluster.

For details, see [MirrorMaker and Cross-Cluster Replication](#7.3).

Sources: [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:128-140]().

## Plugin Management and Isolation

Connect uses a plugin-based architecture to load connectors, transforms, and converters. The `Plugins` class is responsible for scanning the classpath and isolated plugin directories.

* **Classloader Isolation**: Each plugin can be loaded in its own classloader to prevent library version conflicts. This is managed during task startup using `LoaderSwap` [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Worker.java:69]().
* **Validation**: The Herder provides APIs to validate connector configurations against a `ConfigDef` before they are started, ensuring all required parameters are present and valid [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java:24-28]().

For detailed coverage, see [Plugin Isolation and Classloading](#7.5).

Sources: [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Worker.java:69](), [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java:24-28]().

## Child Pages

* [Connect Framework Overview](#7.1) — Connect architecture: herders (distributed/standalone), Worker and WorkerTask execution, REST API, and connector configuration
* [Transformations and Predicates](#7.2) — Single Message Transformations (SMTs), predicates, converters (JSON), and plugin documentation generation
* [MirrorMaker and Cross-Cluster Replication](#7.3) — MirrorMaker 2 architecture, MirrorSourceConnector, MirrorCheckpointConnector, offset syncs, and configuration
* [Connect Storage and Internal Topics](#7.4) — KafkaConfigBackingStore, KafkaOffsetBackingStore, KafkaStatusBackingStore, KafkaBasedLog, and TopicAdmin
* [Plugin Isolation and Classloading](#7.5) — Plugins, DelegatingClassLoader, plugin scanning/discovery, and the connect-plugin-path tool

Sources:
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/distributed/DistributedHerder.java:128-140]()
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/Worker.java:69]()
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/AbstractHerder.java:24-28]()
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/standalone/StandaloneHerder.java:72-80]()
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationChain.java:1]()
- [connect/runtime/src/main/java/org/apache/kafka/connect/runtime/TransformationStage.java:31]()

---

