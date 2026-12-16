<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 2 Broker Architecture · fetched 2026-11-19 -->

# Broker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/src/main/java/org/apache/kafka/common/protocol/ApiKeys.java](clients/src/main/java/org/apache/kafka/common/protocol/ApiKeys.java)
- [clients/src/main/java/org/apache/kafka/common/requests/AbstractRequest.java](clients/src/main/java/org/apache/kafka/common/requests/AbstractRequest.java)
- [clients/src/main/java/org/apache/kafka/common/requests/AbstractResponse.java](clients/src/main/java/org/apache/kafka/common/requests/AbstractResponse.java)
- [clients/src/test/java/org/apache/kafka/common/requests/RequestResponseTest.java](clients/src/test/java/org/apache/kafka/common/requests/RequestResponseTest.java)
- [core/src/main/scala/kafka/server/BrokerServer.scala](core/src/main/scala/kafka/server/BrokerServer.scala)
- [core/src/main/scala/kafka/server/ControllerServer.scala](core/src/main/scala/kafka/server/ControllerServer.scala)
- [core/src/main/scala/kafka/server/KafkaApis.scala](core/src/main/scala/kafka/server/KafkaApis.scala)
- [core/src/main/scala/kafka/server/metadata/BrokerMetadataPublisher.scala](core/src/main/scala/kafka/server/metadata/BrokerMetadataPublisher.scala)
- [core/src/test/scala/integration/kafka/api/AuthorizerIntegrationTest.scala](core/src/test/scala/integration/kafka/api/AuthorizerIntegrationTest.scala)
- [core/src/test/scala/unit/kafka/server/KafkaApisTest.scala](core/src/test/scala/unit/kafka/server/KafkaApisTest.scala)
- [core/src/test/scala/unit/kafka/server/RequestQuotaTest.scala](core/src/test/scala/unit/kafka/server/RequestQuotaTest.scala)
- [core/src/test/scala/unit/kafka/server/metadata/BrokerMetadataPublisherTest.scala](core/src/test/scala/unit/kafka/server/metadata/BrokerMetadataPublisherTest.scala)
- [group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinator.java](group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinator.java)
- [server/src/main/java/org/apache/kafka/network/RequestConvertToJson.java](server/src/main/java/org/apache/kafka/network/RequestConvertToJson.java)

</details>



## Purpose and Scope

This page describes the internal architecture of a Kafka broker, which is the core server process responsible for receiving, storing, and serving messages. The broker architecture encompasses the request processing pipeline, replication mechanisms, storage management, configuration, security, and coordination services that enable Kafka's distributed, fault-tolerant operation.

This page provides a high-level architectural overview of broker components and their interactions. For detailed technical information on specific subsystems, see the child pages:
- **Broker Server Components** ([Broker Server Components](#2.1)): Initialization, lifecycle, and main subsystems including `ReplicaManager`, `LogManager`, coordinators, and metadata publishers.
- **Request Processing Pipeline** ([Request Processing Pipeline](#2.2)): How client requests flow through `SocketServer`, `KafkaApis`/`ControllerApis` routing, authorization, quota enforcement, and response handling.
- **Replication and Partition Management** ([Replication and Partition Management](#2.3)): `ReplicaManager`, partition leadership, ISR management, fetcher threads, and high watermark advancement.
- **Log Management and Storage** ([Log Management and Storage](#2.4)): `LogManager`, `UnifiedLog`, log segments and indexes, log cleaning, retention policies, and log directory management (including tiered storage).
- **Configuration and Lifecycle** ([Configuration and Lifecycle](#2.5)): `KafkaConfig`, `DynamicBrokerConfig`, topic configs, broker startup/shutdown sequences, and reconfiguration.
- **Share Partition Management** ([Share Partition Management](#2.6)): `SharePartitionManager`, `SharePartition`, `DelayedShareFetch`, persister state, and share-group DLQ handling.
- **Transaction Coordinator** ([Transaction Coordinator](#2.7)): `TransactionCoordinator`, `TransactionStateManager`, transaction markers, producer IDs, and exactly-once semantics on the broker.
- **Security and Authorization** ([Security and Authorization](#2.8)): `StandardAuthorizer` and ACL control, SASL/SSL channel building and authentication, delegation tokens, and security integration tests.

Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:83-150](), [core/src/main/scala/kafka/server/KafkaApis.scala:95-118]()

## Broker Overview

A Kafka broker is a server process that acts as a message broker in a Kafka cluster. In modern clusters, brokers run in KRaft (Kafka Raft) mode, eliminating the dependency on ZooKeeper. The broker is responsible for accepting produce and fetch requests, managing topic-partition replicas, persisting messages to disk, coordinating groups and transactions, and responding to administrative queries.

The `BrokerServer` class [core/src/main/scala/kafka/server/BrokerServer.scala:83-85]() is the primary entry point for a KRaft-mode broker, orchestrating the initialization, runtime execution, and orderly shutdown of all internal subsystems.

Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:83-127](), [core/src/main/scala/kafka/server/KafkaApis.scala:95-118]()

## High-Level Broker Architecture

The following diagram maps the logical broker architecture to the primary code entities responsible for each layer.

### Broker Component Map
```mermaid
graph TB
    subgraph "Network & Transport"
        SocketServer["SocketServer<br/>(kafka.network.SocketServer)"]
        RequestChannel["RequestChannel<br/>(kafka.network.RequestChannel)"]
    end
    
    subgraph "Request Handling"
        RequestHandlerPool["KafkaRequestHandlerPool"]
        KafkaApis["KafkaApis<br/>(kafka.server.KafkaApis)"]
        AuthHelper["AuthHelper"]
        QuotaManagers["QuotaManagers"]
    end
    
    subgraph "Storage & Replication"
        ReplicaManager["ReplicaManager<br/>(kafka.server.ReplicaManager)"]
        LogManager["LogManager<br/>(kafka.log.LogManager)"]
        UnifiedLog["UnifiedLog<br/>(org.apache.kafka.storage.internals.log.UnifiedLog)"]
        RemoteLogManager["RemoteLogManager<br/>(Tiered Storage)"]
    end
    
    subgraph "Coordination Services"
        GroupCoordinator["GroupCoordinatorService"]
        TransactionCoordinator["TransactionCoordinator"]
        ShareCoordinator["ShareCoordinatorService"]
        SharePartitionManager["SharePartitionManager"]
    end
    
    subgraph "Metadata & Config"
        MetadataCache["KRaftMetadataCache"]
        BrokerMetadataPublisher["BrokerMetadataPublisher"]
        DynamicBrokerConfig["DynamicBrokerConfig"]
    end
    
    SocketServer --> RequestChannel
    RequestChannel --> RequestHandlerPool
    RequestHandlerPool --> KafkaApis
    KafkaApis --> AuthHelper
    KafkaApis --> QuotaManagers
    KafkaApis --> ReplicaManager
    KafkaApis --> GroupCoordinator
    KafkaApis --> TransactionCoordinator
    KafkaApis --> ShareCoordinator
    ReplicaManager --> LogManager
    ReplicaManager --> RemoteLogManager
    LogManager --> UnifiedLog
    KafkaApis --> MetadataCache
    BrokerMetadataPublisher --> MetadataCache
    BrokerMetadataPublisher --> ReplicaManager
```
Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:111-150](), [core/src/main/scala/kafka/server/KafkaApis.scala:95-118]()

## Subsystem Overview and Child Pages

### 2.1. Broker Server Components
The `BrokerServer` class governs the broker's lifecycle, binding networking layers, storage managers, and background threads [core/src/main/scala/kafka/server/BrokerServer.scala:83-127](). It wires together metadata publishers like `BrokerMetadataPublisher` [core/src/main/scala/kafka/server/metadata/BrokerMetadataPublisher.scala:68-85]() to apply updates from the KRaft quorum.

For details, see [Broker Server Components](#2.1).
Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:83-150](), [core/src/main/scala/kafka/server/metadata/BrokerMetadataPublisher.scala:68-85]()

### 2.2. Request Processing Pipeline
Client requests enter the broker via Java NIO-based `SocketServer` channels, are placed onto a `RequestChannel`, and are dispatched to worker threads running `KafkaApis` [core/src/main/scala/kafka/server/KafkaApis.scala:95-118](). `AuthHelper` validates security credentials, while `QuotaManagers` enforce throughput and CPU limits [core/src/main/scala/kafka/server/KafkaApis.scala:108]().

For details, see [Request Processing Pipeline](#2.2).
Sources: [core/src/main/scala/kafka/server/KafkaApis.scala:95-125](), [core/src/main/scala/kafka/server/BrokerServer.scala:111-117]()

### 2.3. Replication and Partition Management
The `ReplicaManager` coordinates partition leadership, in-sync replica (ISR) tracking, fetcher threads, and high watermark advancement across cluster nodes [core/src/main/scala/kafka/server/BrokerServer.scala:126](). It ensures durability and consistency across partition replicas.

For details, see `Replication and Partition Management` (#2.3).
Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:118-127](), [core/src/main/scala/kafka/server/KafkaApis.scala:97-97]()

### 2.4. Log Management and Storage
The `LogManager` coordinates partition log instances (`UnifiedLog`), handling segment creation, index maintenance, log cleaning, and retention policies [core/src/main/scala/kafka/server/BrokerServer.scala:119](). It also integrates tiered storage via `RemoteLogManager` for offloading cold data.

For details, see [Log Management and Storage](#2.4).
Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:118-127]()

### 2.5. Configuration and Lifecycle
Broker configuration is encapsulated by `KafkaConfig`, supporting runtime updates through `DynamicBrokerConfig`. Startup and shutdown sequences coordinate component dependencies, background reapers, and registration with the KRaft controller quorum via `BrokerLifecycleManager`.

For details, see [Configuration and Lifecycle](#2.5).
Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:83-150]()

### 2.6. Share Partition Management
The `SharePartitionManager` and `SharePartition` components manage shared consumption state for share groups [core/src/main/scala/kafka/server/BrokerServer.scala:149](). They handle record-level locking, acknowledgment tracking, delayed fetch processing, and dead-letter queue (DLQ) routing.

For details, see [Share Partition Management](#2.6).
Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:142-149]()

### 2.7. Transaction Coordinator
The `TransactionCoordinator` and `TransactionStateManager` manage the state of transactional producers, writing transaction markers and enforcing exactly-once semantics (EOS) across multiple partitions [kafka.coordinator.transaction.TransactionCoordinator]().

For details, see [Transaction Coordinator](#2.7).
Sources: [core/src/main/scala/kafka/server/KafkaApis.scala:99-99]()

### 2.8. Security and Authorization
Kafka brokers enforce security using `StandardAuthorizer` for ACL evaluation, alongside SASL and SSL channel builders for authentication and encryption. Delegation tokens provide lightweight authentication mechanisms for cluster clients.

For details, see [Security and Authorization](#2.8).
Sources: [core/src/test/scala/integration/kafka/api/AuthorizerIntegrationTest.scala:68-80]()

## Broker Startup Sequence

The `BrokerServer.startup()` method initializes subsystems in a deterministic order to ensure dependencies (such as log storage and metadata caches) are ready before network listeners accept traffic.

### Startup Logic Entity Space
```mermaid
sequenceDiagram
    participant BS as BrokerServer
    participant LM as LogManager
    participant RM as ReplicaManager
    participant GC as GroupCoordinator
    participant BMP as BrokerMetadataPublisher
    participant BLM as BrokerLifecycleManager

    BS->>LM: startup() (Load logs from disk)
    BS->>RM: startup() (Init Purgatories)
    BS->>GC: startup() (Init Group State)
    BS->>BLM: start() (Register with Controller)
    BS->>BMP: register() (Start receiving metadata)
    Note over BLM, BS: BrokerState -> RUNNING
```
Sources: [core/src/main/scala/kafka/server/BrokerServer.scala:180-500](), [core/src/main/scala/kafka/server/metadata/BrokerMetadataPublisher.scala:1-50]()

---

