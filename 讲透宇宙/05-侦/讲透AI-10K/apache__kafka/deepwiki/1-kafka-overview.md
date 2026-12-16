<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 1 Kafka Overview · fetched 2026-11-19 -->

# Kafka Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [bin/kafka-server-stop.sh](bin/kafka-server-stop.sh)
- [config/broker.properties](config/broker.properties)
- [config/controller.properties](config/controller.properties)
- [config/server.properties](config/server.properties)
- [connect/basic-auth-extension/src/main/java/org/apache/kafka/connect/rest/basic/auth/extension/BasicAuthSecurityRestExtension.java](connect/basic-auth-extension/src/main/java/org/apache/kafka/connect/rest/basic/auth/extension/BasicAuthSecurityRestExtension.java)
- [connect/basic-auth-extension/src/main/java/org/apache/kafka/connect/rest/basic/auth/extension/JaasBasicAuthFilter.java](connect/basic-auth-extension/src/main/java/org/apache/kafka/connect/rest/basic/auth/extension/JaasBasicAuthFilter.java)
- [connect/basic-auth-extension/src/main/java/org/apache/kafka/connect/rest/basic/auth/extension/PropertyFileLoginModule.java](connect/basic-auth-extension/src/main/java/org/apache/kafka/connect/rest/basic/auth/extension/PropertyFileLoginModule.java)
- [connect/basic-auth-extension/src/test/java/org/apache/kafka/connect/rest/basic/auth/extension/BasicAuthSecurityRestExtensionTest.java](connect/basic-auth-extension/src/test/java/org/apache/kafka/connect/rest/basic/auth/extension/BasicAuthSecurityRestExtensionTest.java)
- [connect/basic-auth-extension/src/test/java/org/apache/kafka/connect/rest/basic/auth/extension/JaasBasicAuthFilterTest.java](connect/basic-auth-extension/src/test/java/org/apache/kafka/connect/rest/basic/auth/extension/JaasBasicAuthFilterTest.java)
- [connect/runtime/src/main/java/org/apache/kafka/connect/util/SafeObjectInputStream.java](connect/runtime/src/main/java/org/apache/kafka/connect/util/SafeObjectInputStream.java)
- [docker/docker_official_images/3.7.0/jvm/Dockerfile](docker/docker_official_images/3.7.0/jvm/Dockerfile)
- [docker/docker_official_images/3.7.0/jvm/jsa_launch](docker/docker_official_images/3.7.0/jvm/jsa_launch)
- [docker/jvm/Dockerfile](docker/jvm/Dockerfile)
- [docker/jvm/jsa_launch](docker/jvm/jsa_launch)
- [docker/native/Dockerfile](docker/native/Dockerfile)
- [docker/server.properties](docker/server.properties)
- [docs/getting-started/docker.md](docs/getting-started/docker.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/getting-started/upgrade.md](docs/getting-started/upgrade.md)
- [docs/getting-started/zk2kraft.md](docs/getting-started/zk2kraft.md)
- [docs/kafka-connect/user-guide.md](docs/kafka-connect/user-guide.md)
- [docs/operations/basic-kafka-operations.md](docs/operations/basic-kafka-operations.md)
- [docs/operations/geo-replication-(cross-cluster-data-mirroring).md](docs/operations/geo-replication-(cross-cluster-data-mirroring).md)
- [docs/operations/kraft.md](docs/operations/kraft.md)
- [docs/streams/developer-guide/app-reset-tool.md](docs/streams/developer-guide/app-reset-tool.md)
- [docs/streams/developer-guide/config-streams.md](docs/streams/developer-guide/config-streams.md)
- [docs/streams/developer-guide/datatypes.md](docs/streams/developer-guide/datatypes.md)
- [docs/streams/developer-guide/dsl-api.md](docs/streams/developer-guide/dsl-api.md)
- [docs/streams/developer-guide/interactive-queries.md](docs/streams/developer-guide/interactive-queries.md)
- [docs/streams/developer-guide/kafka-streams-group-sh.md](docs/streams/developer-guide/kafka-streams-group-sh.md)
- [docs/streams/developer-guide/manage-topics.md](docs/streams/developer-guide/manage-topics.md)
- [docs/streams/developer-guide/processor-api.md](docs/streams/developer-guide/processor-api.md)
- [docs/streams/developer-guide/running-app.md](docs/streams/developer-guide/running-app.md)
- [docs/streams/developer-guide/scala-migration.md](docs/streams/developer-guide/scala-migration.md)
- [docs/streams/developer-guide/streams-rebalance-protocol.md](docs/streams/developer-guide/streams-rebalance-protocol.md)
- [docs/streams/developer-guide/topology-description-plugin.md](docs/streams/developer-guide/topology-description-plugin.md)
- [docs/streams/upgrade-guide.md](docs/streams/upgrade-guide.md)
- [tests/kafkatest/utils/util.py](tests/kafkatest/utils/util.py)
- [trogdor/README.md](trogdor/README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to Apache Kafka, covering its fundamental architecture, core concepts, and major components. It serves as the entry point for understanding Kafka's distributed streaming platform. For detailed information about specific subsystems, see the following child pages:

- [Key Features and Use Cases](#1.1) — Overview of high-throughput messaging, durability, and scalability.
- [System Architecture](#1.2) — High-level architecture showing how brokers, controllers, clients, and storage layers interact.
- [KRaft Metadata Mode](#1.3) — Explanation of KRaft mode architecture and how it replaces ZooKeeper.
- [Raft Consensus Protocol](#1.4) — Deep dive into the Raft consensus implementation used for metadata replication.

Sources: [README.md:12-13]()

## What is Apache Kafka

Apache Kafka is an open-source distributed event streaming platform used for high-performance data pipelines, streaming analytics, data integration, and mission-critical applications [README.md:12-13](). It functions as both a message broker and a distributed storage system, enabling real-time data streaming and event-driven architectures.

Kafka's core capabilities include:
- **Publish/Subscribe Messaging**: Producers write records to topics; consumers read from topics.
- **Durable Storage**: Records are persisted to disk and replicated across multiple brokers.
- **Stream Processing**: Built-in stream processing capabilities through Kafka Streams.
- **Horizontal Scalability**: Topics are partitioned and distributed across broker clusters.
- **High Throughput**: Optimized for handling millions of messages per second.

Sources: [README.md:12-13]()

## Core Concepts

### Topics and Partitions
A **topic** is a logical channel for organizing records. Each topic is divided into one or more **partitions**, which are the fundamental unit of parallelism. Partitions are ordered, immutable sequences of records assigned a sequential offset [docs/operations/basic-kafka-operations.md:31-45]().

### Brokers and Clusters
A **broker** is a Kafka server process that stores data and serves client requests. Multiple brokers form a **cluster**, providing fault tolerance. In modern Kafka, cluster metadata is managed via **KRaft mode**, where specific nodes act as controllers in a metadata quorum [README.md:141-149](). Note that `broker.id` is deprecated in favor of `node.id` [docs/getting-started/upgrade.md:49-50]().

### Producers and Consumers
**Producers** publish records to topics. **Consumers** subscribe to topics and process records. Consumers can be organized into **consumer groups** for parallel processing, or **streams groups** for Kafka Streams workloads [docs/streams/developer-guide/streams-rebalance-protocol.md:28-35]().

### Replication and Consensus
Each partition has multiple **replicas** distributed across different brokers. One replica serves as the **leader**, while others are **followers** [docs/streams/developer-guide/config-streams.md:237-251](). In KRaft mode, metadata is replicated using the Kafka Raft implementation [README.md:141-149]().

Sources: [README.md:141-149](), [docs/getting-started/upgrade.md:49-50](), [docs/operations/basic-kafka-operations.md:31-45](), [docs/streams/developer-guide/streams-rebalance-protocol.md:28-35]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Client Space (org.apache.kafka.clients)"
        KP["KafkaProducer"]
        KC["KafkaConsumer"]
        KSC["KafkaShareConsumer"]
        AC["KafkaAdminClient"]
    end
    
    subgraph "Broker Space (kafka.server)"
        BS["BrokerServer"]
        KA["KafkaApis"]
        RM["ReplicaManager"]
        SPM["SharePartitionManager"]
    end
    
    subgraph "Metadata Quorum (KRaft)"
        CS["ControllerServer"]
        QC["QuorumController"]
        RMGR["KafkaRaftManager"]
    end
    
    KP --> KA
    KC --> KA
    KSC --> KA
    AC --> KA
    
    KA --> RM
    KA --> SPM
    
    CS --> QC
    QC --> RMGR
    BS -.->|Metadata Updates| RMGR
```
**Kafka High-Level Architecture Bridge**

This diagram bridges natural language concepts to specific code entities. Client applications interact with the `KafkaApis` request dispatcher. Metadata is managed by the `QuorumController` and replicated via `KafkaRaftManager` across brokers and controllers.

Sources: [README.md:12-150](), [docs/streams/developer-guide/streams-rebalance-protocol.md:28-45]()

## Request Processing Pipeline

```mermaid
graph LR
    subgraph "Network Layer (kafka.network)"
        SS["SocketServer"]
        RC["RequestChannel"]
    end

    subgraph "Logic Layer (kafka.server)"
        APIS["KafkaApis"]
        AUTH["Authorizer"]
    end

    subgraph "Coordinators"
        GC["GroupCoordinator"]
        TC["TransactionCoordinator"]
        SC["ShareCoordinator"]
    end

    SS --> RC
    RC --> APIS
    APIS --> AUTH
    APIS --> GC
    APIS --> TC
    APIS --> SC
```
**Request Dispatching to Subsystems**

All client requests enter through `SocketServer` and are placed in the `RequestChannel`. The `KafkaApis` class routes these to various coordinators, such as the `GroupCoordinator` for consumer group management or the transaction coordinator [docs/getting-started/upgrade.md:40-45]().

Sources: [docs/getting-started/upgrade.md:40-45]()

## Project Structure and Build System

Kafka is a multi-module project using the Gradle build system [README.md:23-26](). It supports Java 17 and 25 for building, while maintaining compatibility with Java 11 for client and streams modules [README.md:16-19]().

| Module | Role |
| :--- | :--- |
| `:core` | Broker and Server core logic [README.md:168-170]() |
| `:clients` | Producer, Consumer, and Admin APIs [README.md:66-68]() |
| `:streams` | Stream processing library [README.md:67-69]() |
| `:connect` | Connector framework for external systems |
| `:raft` | Raft consensus implementation |
| `:generator` | RPC message data generator [README.md:131-137]() |

Scala 2.13 is the supported Scala version in Apache Kafka [README.md:21]().

Sources: [README.md:16-137]()

## Next Steps

For detailed information on specific Kafka subsystems, refer to the following child pages:
- For broker internals and request handling, see [Broker Architecture](#2).
- For consumer group management and coordination, see [Group Coordination](#4).
- For KRaft mode and metadata replication, see [KRaft Metadata Mode](#1.3) and [Raft Consensus Protocol](#1.4).

Sources: [README.md:12-149]()

---

