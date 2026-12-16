<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 3 Controller and Metadata Management · fetched 2026-11-19 -->

# Controller and Metadata Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



The Controller and Metadata Management system is responsible for maintaining, replicating, and distributing all cluster metadata in KRaft (Kafka Raft) mode. The active controller manages authoritative state for topics, partitions, broker registrations, dynamic configurations, access control lists (ACLs), client quotas, and delegation tokens. It relies on the Raft consensus protocol to durably replicate metadata log entries and provides a consistent view of cluster state to all brokers and standby controllers.

For details on the underlying Raft implementation, see [Raft Consensus Protocol](#1.4). For broker-side metadata handling, see [Broker Architecture](#2). For consumer groups and transaction coordination, see [Group Coordination](#4).

---

## 3.1. QuorumController Architecture

The core of the KRaft controller is implemented by the `QuorumController` class [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:174](). It operates via a single-threaded event-driven execution model powered by a `KafkaEventQueue` [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:111](), eliminating complex multi-threaded locking over core state structures. State changes are backed by timeline data structures managed through a `SnapshotRegistry` [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:1082](), enabling efficient checkpointing and rollback during log replay.

```mermaid
graph TB
    subgraph "Natural Language Space: Controller Subsystem"
        EventQueue["Kafka Event Queue"]
        Controller["Quorum Controller Core"]
        SnapReg["Timeline Snapshot Registry"]
    end

    subgraph "Code Entity Space: Java Classes"
        KafkaEventQueue["KafkaEventQueue<br/>metadata/src/main/java/org/apache/kafka/queue/KafkaEventQueue.java"]
        QuorumController["QuorumController<br/>metadata/src/main/java/org/apache/kafka/controller/QuorumController.java"]
        SnapshotRegistry["SnapshotRegistry<br/>server-common/src/main/java/org/apache/kafka/timeline/SnapshotRegistry.java"]
    end

    EventQueue --- KafkaEventQueue
    Controller --- QuorumController
    SnapReg --- SnapshotRegistry
```
**Diagram: QuorumController Natural Language to Code Mapping**

Sources: [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:111-174]()

For a comprehensive review of the QuorumController design, event-driven architecture, manager subsystems, and state machine implementation, see [QuorumController Architecture](#3.1).

Sources: [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:111-174](), [metadata/src/main/java/org/apache/kafka/controller/QuorumController.java:1082]()

---

## 3.2. Replication and Topic Management

Topic and partition lifecycle management is driven by `ReplicationControlManager` [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java:150](). This subsystem handles topic creation [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java:1084](), deletion [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java:1367](), partition reassignments, replica placement using pluggable `ReplicaPlacer` strategies, leader elections [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java:2573](), and In-Sync Replica (ISR) tracking through `AlterPartition` requests [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java:2573]().

```mermaid
graph LR
    subgraph "Natural Language Space: Replication Control"
        TopicMgr["Topic Manager"]
        ReplicaAllocator["Replica Placer"]
        LeaderElection["Leader Election"]
    end

    subgraph "Code Entity Space: Manager and Placer Classes"
        RCM["ReplicationControlManager<br/>metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java"]
        Placer["StripedReplicaPlacer<br/>metadata/src/main/java/org/apache/kafka/metadata/placement/StripedReplicaPlacer.java"]
        Builder["PartitionChangeBuilder<br/>metadata/src/main/java/org/apache/kafka/controller/PartitionChangeBuilder.java"]
    end

    TopicMgr --- RCM
    ReplicaAllocator --- Placer
    LeaderElection --- Builder
```
**Diagram: Replication Control Entity Mapping**

Sources: [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java:150-180]()

For details on replica placement, partition registration structures, and election algorithms, see [Replication and Topic Management](#3.2).

Sources: [metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java:150-180]()

---

## 3.3. Cluster State Management

Cluster-wide membership, health tracking, configuration updates, security bindings, and quotas are administered by specialized domain managers coordinated under `ClusterControlManager` [metadata/src/main/java/org/apache/kafka/controller/ClusterControlManager.java:83](). Broker registrations and session heartbeats are monitored via `BrokerHeartbeatManager` [metadata/src/main/java/org/apache/kafka/controller/BrokerHeartbeatManager.java:58](), which automatically fences non-responsive brokers. Feature flag versions are managed by `FeatureControlManager` [metadata/src/main/java/org/apache/kafka/controller/FeatureControlManager.java:55](), while dynamic configurations and ACLs are handled by `ConfigurationControlManager` [metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java:69]() and related authorization managers.

```mermaid
graph TB
    subgraph "Cluster Control Subsystem"
        CCM["ClusterControlManager<br/>metadata/src/main/java/org/apache/kafka/controller/ClusterControlManager.java"]
        BHM["BrokerHeartbeatManager<br/>metadata/src/main/java/org/apache/kafka/controller/BrokerHeartbeatManager.java"]
        FCM["FeatureControlManager<br/>metadata/src/main/java/org/apache/kafka/controller/FeatureControlManager.java"]
        ConfigM["ConfigurationControlManager<br/>metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java"]
    end

    CCM --> BHM
    CCM --> FCM
    CCM --> ConfigM
```
**Diagram: Cluster State Management Subsystems**

Sources: [metadata/src/main/java/org/apache/kafka/controller/ClusterControlManager.java:83](), [metadata/src/main/java/org/apache/kafka/controller/BrokerHeartbeatManager.java:58](), [metadata/src/main/java/org/apache/kafka/controller/FeatureControlManager.java:55](), [metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java:69]()

For details on broker registrations, heartbeats, feature levels, configurations, ACLs, and quotas, see [Cluster State Management](#3.3).

Sources: [metadata/src/main/java/org/apache/kafka/controller/ClusterControlManager.java:83](), [metadata/src/main/java/org/apache/kafka/controller/BrokerHeartbeatManager.java:58](), [metadata/src/main/java/org/apache/kafka/controller/FeatureControlManager.java:55](), [metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java:69]()

---

## 3.4. Metadata Images and Publishers

To ensure brokers and standby controllers maintain an up-to-date view of cluster metadata without reading every raw log entry individually, the metadata loading and publishing pipeline constructs point-in-time snapshots and delta updates. `MetadataLoader` consumes batch records from the Raft client, applying changes via `MetadataDelta` to produce immutable `MetadataImage` representations [metadata/src/main/java/org/apache/kafka/image/loader/MetadataLoader.java:76](). These images are subsequently dispatched to registered `MetadataPublisher` instances across the broker runtime.

```mermaid
graph LR
    subgraph "Metadata Pipeline"
        Loader["MetadataLoader<br/>metadata/src/main/java/org/apache/kafka/image/loader/MetadataLoader.java"]
        Delta["MetadataDelta<br/>metadata/src/main/java/org/apache/kafka/image/MetadataDelta.java"]
        Image["MetadataImage<br/>metadata/src/main/java/org/apache/kafka/image/MetadataImage.java"]
        Pub["MetadataPublisher<br/>metadata/src/main/java/org/apache/kafka/image/publisher/MetadataPublisher.java"]
    end

    Loader --> Delta
    Delta --> Image
    Loader --> Pub
```
**Diagram: Metadata Loading and Publishing Pipeline**

Sources: [metadata/src/main/java/org/apache/kafka/image/loader/MetadataLoader.java:76]()

For details on `MetadataLoader`, `MetadataDelta`, snapshot emission, image writers, and how brokers consume updates, see [Metadata Images and Publishers](#3.4).

Sources: [metadata/src/main/java/org/apache/kafka/image/loader/MetadataLoader.java:76]()

---

