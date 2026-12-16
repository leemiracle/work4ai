<!-- source: DeepWiki mcp.deepwiki.com · repo apache/druid · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/sql-api.md](docs/api-reference/sql-api.md)
- [docs/api-reference/sql-jdbc.md](docs/api-reference/sql-jdbc.md)
- [docs/assets/tutorial-query-deepstorage-retention-rule.png](docs/assets/tutorial-query-deepstorage-retention-rule.png)
- [docs/design/deep-storage.md](docs/design/deep-storage.md)
- [docs/design/zookeeper.md](docs/design/zookeeper.md)
- [docs/development/extensions-core/kubernetes.md](docs/development/extensions-core/kubernetes.md)
- [docs/development/extensions-core/test-stats.md](docs/development/extensions-core/test-stats.md)
- [docs/ingestion/partitioning.md](docs/ingestion/partitioning.md)
- [docs/ingestion/rollup.md](docs/ingestion/rollup.md)
- [docs/multi-stage-query/concepts.md](docs/multi-stage-query/concepts.md)
- [docs/multi-stage-query/examples.md](docs/multi-stage-query/examples.md)
- [docs/multi-stage-query/index.md](docs/multi-stage-query/index.md)
- [docs/multi-stage-query/known-issues.md](docs/multi-stage-query/known-issues.md)
- [docs/multi-stage-query/reference.md](docs/multi-stage-query/reference.md)
- [docs/operations/durable-storage.md](docs/operations/durable-storage.md)
- [docs/querying/projections.md](docs/querying/projections.md)
- [docs/querying/query-from-deep-storage.md](docs/querying/query-from-deep-storage.md)
- [docs/tutorials/tutorial-query-deep-storage.md](docs/tutorials/tutorial-query-deep-storage.md)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/DefaultK8sApiClient.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/DefaultK8sApiClient.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncer.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncer.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProvider.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProvider.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/WatchResult.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/WatchResult.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/DefaultK8sApiClientTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/DefaultK8sApiClientTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sAnnouncerAndDiscoveryIntTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sAnnouncerAndDiscoveryIntTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDiscoveryConfigTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDiscoveryConfigTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderElectionIntTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderElectionIntTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderSelectorTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderSelectorTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncerTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncerTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProviderTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProviderTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunner.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunner.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerFactoryTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerFactoryTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java](indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java)
- [processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java](processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java)
- [processing/src/main/java/org/apache/druid/java/util/common/lifecycle/Lifecycle.java](processing/src/main/java/org/apache/druid/java/util/common/lifecycle/Lifecycle.java)
- [processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java](processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java)
- [processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java](processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java)
- [server/src/main/java/org/apache/druid/curator/discovery/CuratorDruidNodeDiscoveryProvider.java](server/src/main/java/org/apache/druid/curator/discovery/CuratorDruidNodeDiscoveryProvider.java)
- [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java](server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java)
- [server/src/main/java/org/apache/druid/guice/AnnouncerModule.java](server/src/main/java/org/apache/druid/guice/AnnouncerModule.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java](server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java)
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java)
- [server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java](server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java)
- [server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java](server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java)
- [server/src/test/java/org/apache/druid/discovery/BaseNodeRoleWatcherTest.java](server/src/test/java/org/apache/druid/discovery/BaseNodeRoleWatcherTest.java)
- [server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java](server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java)
- [server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java](server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java)
- [server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java](server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java)
- [server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java](server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java)

</details>



This page details the fundamental infrastructure components that enable Druid's distributed operation. These components handle metadata management, service coordination, and cluster-wide synchronization. For information about Druid's service architecture, see [Core Architecture](#1.1). For data ingestion details, see [Data Ingestion](#3).

## Core Infrastructure Overview

Druid's distributed architecture relies on several fundamental infrastructure components that provide metadata management, coordination, and service discovery. The following diagram shows how these core components interact:

**Core Component Interactions**

```mermaid
graph TB
    subgraph "Services"
        ["Coordinator"]
        ["Overlord"]
        ["Broker"]
        ["Historical"]
    end
    
    subgraph "Metadata Management"
        IndexerSQLMetadataStorageCoordinator["IndexerSQLMetadataStorageCoordinator"]
        SqlSegmentsMetadataManager["SqlSegmentsMetadataManager"]
        MetadataDB[("Metadata DB<br/>MySQL/PostgreSQL")]
    end
    
    subgraph "Coordination"
        TaskLockbox["TaskLockbox"]
        GlobalTaskLockbox["GlobalTaskLockbox"]
    end
    
    subgraph "Service Discovery"
        ZooKeeper[("ZooKeeper")]
        DruidNodeDiscovery["DruidNodeDiscovery"]
    end
    
    ["Coordinator"] --> SqlSegmentsMetadataManager
    ["Overlord"] --> IndexerSQLMetadataStorageCoordinator
    ["Overlord"] --> GlobalTaskLockbox
    GlobalTaskLockbox --> TaskLockbox
    
    IndexerSQLMetadataStorageCoordinator --> MetadataDB
    SqlSegmentsMetadataManager --> MetadataDB
    TaskLockbox --> MetadataDB
    
    ["Coordinator"] --> ZooKeeper
    ["Overlord"] --> ZooKeeper
    ["Broker"] --> ZooKeeper
    ["Historical"] --> ZooKeeper
    
    DruidNodeDiscovery --> ZooKeeper
    ["Broker"] --> DruidNodeDiscovery
```

Sources:
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102-140]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72-152]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-129]()

## Metadata Storage

The metadata storage is a relational database (MySQL, PostgreSQL, or Derby) that stores critical cluster state including segment metadata, task information, and configuration data. 

The `SQLMetadataConnector` provides the base abstraction for interacting with these databases, handling table creation and transactions. Concrete implementations like `DerbyConnector` handle vendor-specific SQL dialects and table initialization [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:142-152]().

### IndexerSQLMetadataStorageCoordinator

The `IndexerSQLMetadataStorageCoordinator` is the primary class used by the Overlord to manage segment lifecycle and metadata updates during ingestion [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102-103](). It implements the `IndexerMetadataStorageCoordinator` interface [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java:48-49]().

**Segment Publishing Operations**

```mermaid
graph TB
    Task["Ingestion Task"]
    ISMC["IndexerSQLMetadataStorageCoordinator"]
    TxnFactory["SegmentMetadataTransactionFactory"]
    Transaction["SegmentMetadataTransaction"]
    MetadataDB[("Metadata DB")]
    
    Task -->|"commitSegments()"| ISMC
    
    ISMC -->|"inReadOnlyTransaction()"| ISMC
    ISMC -->|"create transaction"| TxnFactory
    TxnFactory -->|"returns"| Transaction
    Transaction -->|"insertSegments()"| MetadataDB
```

**Key Operations:**
- **Segment Retrieval**: Fetching used/unused segments via `retrieveUsedSegmentsForIntervals` or `retrieveUnusedSegmentsForInterval` [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:174-210]().
- **Segment Commitment**: Persisting new segments to the metadata store via `commitSegments` [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:323-334]().
- **Pending Segments**: Managing the `druid_pendingSegments` table for active ingestion tasks, including segment allocation [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:146-151]().

For details on segment lifecycle and SQL-backed coordination, see [Metadata Storage and Coordination](#2.1).

### SqlSegmentsMetadataManager

The `SqlSegmentsMetadataManager` is used primarily by the Coordinator to maintain an up-to-date view of all segments in the cluster [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72-152](). It periodically polls the metadata database to refresh its internal `DataSourcesSnapshot` [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:152-155]().

**Polling Architecture**

```mermaid
graph TB
    subgraph "SqlSegmentsMetadataManager"
        PollScheduler["PeriodicDatabasePoll"]
        OnDemandPoll["OnDemandDatabasePoll"]
        Snapshot["DataSourcesSnapshot"]
    end
    
    MetadataDB[("Metadata DB<br/>segments table")]
    Query["SqlSegmentsMetadataQuery"]
    
    PollScheduler --> Query
    OnDemandPoll --> Query
    Query -->|"SELECT * FROM segments"| MetadataDB
    MetadataDB --> Snapshot
```

Sources:
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:84-110]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:84-150]()

## Task Locking and Concurrency Control

The `TaskLockbox` manages locks for ingestion tasks to ensure that multiple tasks do not overwrite the same data intervals or segments simultaneously [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:74-87]().

### Lockbox Mechanics

The lockbox maintains the state of `TaskLock` objects for each datasource. It supports different `LockGranularity` levels, such as `TIME_CHUNK` or `SEGMENT` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:31-35](). Higher priority tasks can revoke locks of lower priority tasks [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:86-87]().

**Lock Acquisition Flow**

```mermaid
sequenceDiagram
    participant Task
    participant TLB as TaskLockbox
    participant Storage as TaskStorage
    participant DB as Metadata DB
    
    Task->>TLB: tryLock(interval, type)
    TLB->>TLB: Check activeTasks set
    TLB->>TLB: Validate priority/conflicts
    TLB->>Storage: Persist Lock
    TLB-->>Task: Lock Acquired
```

Sources:
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-110]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:161-180]()

## Service Discovery and Coordination

Druid uses ZooKeeper as its primary coordination service for discovery, leader election, and segment announcement.

### Service Discovery
Each Druid node announces its presence in ZooKeeper. Other nodes use `DruidNodeDiscovery` to find peers and route queries or management commands.

### Leader Election
Services like the Coordinator and Overlord use ZooKeeper recipes (via Apache Curator) to elect a leader. Only the leader performs active management duties, such as segment balancing or task scheduling.

### Segment Announcement
Historical nodes announce the segments they are currently serving by creating ephemeral znodes in ZooKeeper. Brokers watch these paths to maintain a routing table for queries.

For detailed ZooKeeper path structures and discovery logic, see [Service Discovery and ZooKeeper](#2.2).

## Core Data Structures

| Class | Description | Location |
|-------|-------------|----------|
| `DataSegment` | Represents a single unit of data in Druid, including its interval, version, and storage location. | [server/src/main/java/org/apache/druid/timeline/DataSegment.java]() |
| `SegmentId` | A unique identifier for a segment (DataSource + Interval + Version + Partition). | [server/src/main/java/org/apache/druid/timeline/SegmentId.java]() |
| `DataSourcesSnapshot` | An immutable point-in-time view of all segments in the cluster. | [server/src/main/java/org/apache/druid/client/DataSourcesSnapshot.java]() |
| `TaskLock` | Represents a claim by an ingestion task on a specific interval or segment. | [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskLock.java]() |

Sources:
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:152-155]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:33-35]()

---

