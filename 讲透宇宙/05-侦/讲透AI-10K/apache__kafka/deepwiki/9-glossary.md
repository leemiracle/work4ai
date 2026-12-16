<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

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
- [metadata/src/main/java/org/apache/kafka/controller/BrokerHeartbeatManager.java](metadata/src/main/java/org/apache/kafka/controller/BrokerHeartbeatManager.java)
- [metadata/src/main/java/org/apache/kafka/controller/ClientQuotaControlManager.java](metadata/src/main/java/org/apache/kafka/controller/ClientQuotaControlManager.java)
- [metadata/src/main/java/org/apache/kafka/controller/ClusterControlManager.java](metadata/src/main/java/org/apache/kafka/controller/ClusterControlManager.java)
- [metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java](metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java)
- [metadata/src/main/java/org/apache/kafka/controller/FeatureControlManager.java](metadata/src/main/java/org/apache/kafka/controller/FeatureControlManager.java)
- [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java](metadata/src/main/java/org/apache/kafka/controller/QuorumController.java)
- [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java](metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java)
- [metadata/src/test/java/org/apache/kafka/controller/BrokerHeartbeatManagerTest.java](metadata/src/test/java/org/apache/kafka/controller/BrokerHeartbeatManagerTest.java)
- [metadata/src/test/java/org/apache/kafka/controller/ClientQuotaControlManagerTest.java](metadata/src/test/java/org/apache/kafka/controller/ClientQuotaControlManagerTest.java)
- [metadata/src/test/java/org/apache/kafka/controller/ClusterControlManagerTest.java](metadata/src/test/java/org/apache/kafka/controller/ClusterControlManagerTest.java)
- [metadata/src/test/java/org/apache/kafka/controller/ConfigurationControlManagerTest.java](metadata/src/test/java/org/apache/kafka/controller/ConfigurationControlManagerTest.java)
- [metadata/src/test/java/org/apache/kafka/controller/FeatureControlManagerTest.java](metadata/src/test/java/org/apache/kafka/controller/FeatureControlManagerTest.java)
- [metadata/src/test/java/org/apache/kafka/controller/ProducerIdControlManagerTest.java](metadata/src/test/java/org/apache/kafka/controller/ProducerIdControlManagerTest.java)
- [metadata/src/test/java/org/apache/kafka/controller/QuorumControllerTest.java](metadata/src/test/java/org/apache/kafka/controller/QuorumControllerTest.java)
- [metadata/src/test/java/org/apache/kafka/controller/QuorumControllerTestEnv.java](metadata/src/test/java/org/apache/kafka/controller/QuorumControllerTestEnv.java)
- [metadata/src/test/java/org/apache/kafka/controller/ReplicationControlManagerTest.java](metadata/src/test/java/org/apache/kafka/controller/ReplicationControlManagerTest.java)
- [server/src/main/java/org/apache/kafka/network/RequestConvertToJson.java](server/src/main/java/org/apache/kafka/network/RequestConvertToJson.java)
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



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Apache Kafka project. It is intended to help onboarding engineers navigate the internal systems by linking high-level concepts to their primary implementation classes.

## Core Broker Concepts

### ISR (In-Sync Replicas)
The set of replicas that are "caught up" with the leader. Only replicas in the ISR are eligible to be elected as leaders.
*   **Implementation**: Managed by `Partition` [core/src/test/scala/unit/kafka/server/KafkaApisTest.scala:21-21]().
*   **Logic**: The `ReplicaManager` tracks ISR expansions and shrinks via metrics.

### High Watermark (HW)
The offset of the last message that was successfully copied to all replicas in the ISR. Consumers can only read up to the HW.
*   **Storage**: Checkpointed across log directories.
*   **Management**: Handled by the `ReplicaManager` during partition leadership transitions and fetch processing.

### Purgatory
A structure used to hold asynchronous requests that are waiting for a condition to be met (e.g., waiting for replicas to acknowledge a write or share fetch requests).
*   **Key Class**: `DelayedOperationPurgatory` [core/src/main/scala/kafka/server/KafkaApis.scala:75-76]().
*   **Usage**: Used for delayed produce, fetch, and share fetch operations.

**Sources**: [core/src/test/scala/unit/kafka/server/KafkaApisTest.scala:21-21](), [core/src/main/scala/kafka/server/KafkaApis.scala:75-76]()

---

## Metadata & Control Plane

### KRaft (Kafka Raft)
The consensus protocol that replaces ZooKeeper for metadata management. It uses a dedicated quorum of controllers to manage cluster state.
*   **Manager**: `KafkaRaftManager` [core/src/main/scala/kafka/server/BrokerServer.scala:24-24]().
*   **Controller**: `QuorumController` [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:1-18]().

### Metadata Image / Delta
Representations of the cluster state in KRaft mode. A **Delta** represents incremental changes, while an **Image** represents the complete state at a specific offset.
*   **Publisher**: `MetadataPublisher` is the interface used by brokers to consume metadata updates [core/src/main/scala/kafka/server/BrokerServer.scala:44-44]().

### Natural Language to Code Entity Space: Broker Startup

The following diagram illustrates how the abstract concept of "Broker Initialization" maps to specific class instances within `BrokerServer`.

**Broker Initialization Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["Broker Startup"]
        B["Network Layer"]
        C["Request Handling"]
        D["Storage Engine"]
    end

    subgraph "Code Entity Space (BrokerServer.scala)"
        A --> |"Instantiates"| BS["BrokerServer"]
        B --> |"Manages TCP"| SS["SocketServer"]
        C --> |"Routes RPCs"| KA["KafkaApis"]
        D --> |"Handles Logs"| LM["LogManager"]
        
        BS --> |"init"| SS
        BS --> |"init"| KA
        BS --> |"init"| LM
        KA --> |"Calls"| RM["ReplicaManager"]
    end
```
**Sources**: [core/src/main/scala/kafka/server/BrokerServer.scala:23-44](), [core/src/main/scala/kafka/server/KafkaApis.scala:95-118]()

---

## Group Coordination

### Coordinator Shard
In the modern coordinator architecture, the group and share coordinator state is partitioned into shards. Each shard is responsible for a subset of coordinator partitions.
*   **Implementation**: `GroupCoordinatorService` and `ShareCoordinatorService` [core/src/main/scala/kafka/server/BrokerServer.scala:39-42]().
*   **Logic**: Managed via the shared `CoordinatorRuntime` framework.

### Share Group
A consumer group type where records are distributed to consumers at the record level rather than partition level, utilizing acquisition locks and share-partition state management.
*   **Key Classes**: `SharePartitionManager` [core/src/main/scala/kafka/server/KafkaApis.scala:24-25](), `ShareCoordinator` [core/src/main/scala/kafka/server/KafkaApis.scala:63-63]().
*   **State Management**: `Persister` interface for saving acquisition states [core/src/main/scala/kafka/server/BrokerServer.scala:58-58]().

**Sources**: [core/src/main/scala/kafka/server/BrokerServer.scala:39-58](), [core/src/main/scala/kafka/server/KafkaApis.scala:24-63]()

---

## Kafka Streams Specifics

### Task
The basic unit of parallelism in Kafka Streams. A task is assigned a set of partitions from source topics.
*   **Active Task**: Processes new records and writes to local state stores and changelogs.
*   **Standby Task**: Maintains a replica of the state store to reduce failover time.
*   **Manager**: `TaskManager` coordinates task lifecycles [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:90-121]().

### StreamThread
The execution thread for Kafka Streams processing loops.
*   **Class**: `StreamThread` [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:112-113]().
*   **States**: `CREATED`, `STARTING`, `PARTITIONS_REVOKED`, `PARTITIONS_ASSIGNED`, `RUNNING` [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:118-145]().

### Natural Language to Code Entity Space: Streams Processing

This diagram bridges the stream processing domain to internal thread and task management entities.

**Streams Execution Mapping**
```mermaid
graph LR
    subgraph "Domain Concept"
        P["Processing Loop"]
        T["Work Unit"]
        S["State Directory"]
    end

    subgraph "Code Entity Space"
        P --> |"Implemented by"| ST["StreamThread.java"]
        T --> |"Represented by"| TM["TaskManager.java"]
        S --> |"Managed by"| SD["StateDirectory.java"]
        
        ST --> |"Drives"| TM
        TM --> |"Accesses"| SD
    end
```
**Sources**: [streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java:112-113](), [streams/src/main/java/org/apache/kafka/streams/processor/internals/TaskManager.java:90-121]()

---

## Common Abbreviations & Jargon

| Term | Full Name | Definition | Code Reference |
| :--- | :--- | :--- | :--- |
| **ACL** | Access Control List | Rules defining principal resource permissions. | `BrokerServer.scala` [core/src/main/scala/kafka/server/BrokerServer.scala:46-46] |
| **AR** | Assigned Replicas | All replicas configured for a partition. | `Partition` [core/src/test/scala/unit/kafka/server/KafkaApisTest.scala:21-21] |
| **KRaft** | Kafka Raft | Consensus protocol replacing ZooKeeper. | `QuorumController` [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:18-19] |
| **RLM** | Remote Log Manager | Component handling Tiered Storage. | `BrokerServer.scala` [core/src/main/scala/kafka/server/BrokerServer.scala:54-54] |
| **SMT** | Single Message Transform | Connect plugin logic to modify records in-flight. | `Connect Framework` |
| **ISR** | In-Sync Replicas | Replicas caught up with partition leader. | `Partition` [core/src/test/scala/unit/kafka/server/KafkaApisTest.scala:21-21] |

**Sources**:
*   `BrokerServer.scala`: [core/src/main/scala/kafka/server/BrokerServer.scala:46-54]()
*   `KafkaApisTest.scala`: [core/src/test/scala/unit/kafka/server/KafkaApisTest.scala:21-21]()
*   `QuorumController.java`: [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:18-19]()