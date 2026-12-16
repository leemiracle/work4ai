<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · extra page Tiered (Remote) Storage · fetched 2026-11-19 -->

# Tiered (Remote) Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/src/main/java/org/apache/kafka/clients/admin/DescribeMetadataQuorumOptions.java](clients/src/main/java/org/apache/kafka/clients/admin/DescribeMetadataQuorumOptions.java)
- [clients/src/main/java/org/apache/kafka/clients/admin/DescribeMetadataQuorumResult.java](clients/src/main/java/org/apache/kafka/clients/admin/DescribeMetadataQuorumResult.java)
- [clients/src/main/java/org/apache/kafka/clients/admin/RaftVoterEndpoint.java](clients/src/main/java/org/apache/kafka/clients/admin/RaftVoterEndpoint.java)
- [clients/src/main/java/org/apache/kafka/common/Endpoint.java](clients/src/main/java/org/apache/kafka/common/Endpoint.java)
- [clients/src/main/resources/common/message/DescribeQuorumRequest.json](clients/src/main/resources/common/message/DescribeQuorumRequest.json)
- [clients/src/test/java/org/apache/kafka/clients/admin/RaftVoterEndpointTest.java](clients/src/test/java/org/apache/kafka/clients/admin/RaftVoterEndpointTest.java)
- [core/src/test/scala/unit/kafka/server/AbstractApiVersionsRequestTest.scala](core/src/test/scala/unit/kafka/server/AbstractApiVersionsRequestTest.scala)
- [core/src/test/scala/unit/kafka/server/AllocateProducerIdsRequestTest.scala](core/src/test/scala/unit/kafka/server/AllocateProducerIdsRequestTest.scala)
- [core/src/test/scala/unit/kafka/server/ApiVersionsRequestTest.scala](core/src/test/scala/unit/kafka/server/ApiVersionsRequestTest.scala)
- [core/src/test/scala/unit/kafka/server/DescribeQuorumRequestTest.scala](core/src/test/scala/unit/kafka/server/DescribeQuorumRequestTest.scala)
- [core/src/test/scala/unit/kafka/server/SaslApiVersionsRequestTest.scala](core/src/test/scala/unit/kafka/server/SaslApiVersionsRequestTest.scala)
- [server-common/src/main/java/org/apache/kafka/server/util/KafkaScheduler.java](server-common/src/main/java/org/apache/kafka/server/util/KafkaScheduler.java)
- [storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogMetadataManager.java](storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogMetadataManager.java)
- [storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogSegmentState.java](storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogSegmentState.java)
- [storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemotePartitionDeleteState.java](storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemotePartitionDeleteState.java)
- [storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteStorageException.java](storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteStorageException.java)
- [storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteStorageManager.java](storage/api/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteStorageManager.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ClassLoaderAwareRemoteLogMetadataManager.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ClassLoaderAwareRemoteLogMetadataManager.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerManager.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerManager.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerTask.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerTask.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ProducerManager.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ProducerManager.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogLeaderEpochState.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogLeaderEpochState.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogMetadataCache.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogMetadataCache.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogSegmentMetadataSnapshot.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogSegmentMetadataSnapshot.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemotePartitionMetadataEventHandler.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemotePartitionMetadataEventHandler.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemotePartitionMetadataStore.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/RemotePartitionMetadataStore.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerConfig.java](storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerConfig.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/quota/RLMQuotaMetrics.java](storage/src/main/java/org/apache/kafka/server/log/remote/quota/RLMQuotaMetrics.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/storage/ClassLoaderAwareRemoteStorageManager.java](storage/src/main/java/org/apache/kafka/server/log/remote/storage/ClassLoaderAwareRemoteStorageManager.java)
- [storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java](storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java)
- [storage/src/main/java/org/apache/kafka/storage/internals/log/LogDirFailureChannel.java](storage/src/main/java/org/apache/kafka/storage/internals/log/LogDirFailureChannel.java)
- [storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java](storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java)
- [storage/src/main/java/org/apache/kafka/storage/internals/log/TransactionIndex.java](storage/src/main/java/org/apache/kafka/storage/internals/log/TransactionIndex.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerTaskTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerTaskTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogLeaderEpochStateTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogLeaderEpochStateTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogMetadataCacheTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogMetadataCacheTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogMetadataManagerTestUtils.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogMetadataManagerTestUtils.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogSegmentLifecycleTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/RemoteLogSegmentLifecycleTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerConfigTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerConfigTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerMultipleSubscriptionsTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerMultipleSubscriptionsTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerRestartTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerRestartTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManagerTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/quota/RLMQuotaMetricsTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/quota/RLMQuotaMetricsTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/storage/RemoteLagCopyTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/storage/RemoteLagCopyTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/storage/RemoteLogManagerTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/storage/RemoteLogManagerTest.java)
- [storage/src/test/java/org/apache/kafka/server/log/remote/storage/RemoteLogMetadataManagerTest.java](storage/src/test/java/org/apache/kafka/server/log/remote/storage/RemoteLogMetadataManagerTest.java)
- [storage/src/test/java/org/apache/kafka/storage/internals/log/RemoteIndexCacheTest.java](storage/src/test/java/org/apache/kafka/storage/internals/log/RemoteIndexCacheTest.java)
- [storage/src/test/java/org/apache/kafka/storage/internals/log/TimeIndexTest.java](storage/src/test/java/org/apache/kafka/storage/internals/log/TimeIndexTest.java)
- [storage/src/test/java/org/apache/kafka/storage/internals/log/TransactionIndexTest.java](storage/src/test/java/org/apache/kafka/storage/internals/log/TransactionIndexTest.java)
- [storage/src/test/java/org/apache/kafka/tiered/storage/utils/TieredStorageTestUtils.java](storage/src/test/java/org/apache/kafka/tiered/storage/utils/TieredStorageTestUtils.java)
- [tools/src/main/java/org/apache/kafka/tools/MetadataQuorumCommand.java](tools/src/main/java/org/apache/kafka/tools/MetadataQuorumCommand.java)
- [tools/src/test/java/org/apache/kafka/tools/MetadataQuorumCommandErrorTest.java](tools/src/test/java/org/apache/kafka/tools/MetadataQuorumCommandErrorTest.java)
- [tools/src/test/java/org/apache/kafka/tools/MetadataQuorumCommandTest.java](tools/src/test/java/org/apache/kafka/tools/MetadataQuorumCommandTest.java)

</details>



## Purpose and Scope
Tiered (Remote) Storage in Apache Kafka enables separating active, real-time log storage from long-term historical storage by offloading older log segments from local broker disks to external remote storage systems (such as cloud object stores). This mechanism reduces broker storage footprints, lowers operational costs, and speeds up cluster recovery times while keeping historical data transparently queryable through standard consumer fetch requests. 

This page covers the internal architecture of remote log management, including `RemoteLogManager`, the Service Provider Interfaces (`RemoteStorageManager` and `RemoteLogMetadataManager`), the internal topic-based metadata manager (`TopicBasedRemoteLogMetadataManager`), and remote index caching (`RemoteIndexCache`).

Sources: 
- `storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java` [storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java:1-139]()
- `storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java` [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java:1-71]()

---

## 1. Core Architecture and SPIs

Tiered storage centers around a pluggable architecture composed of two primary SPIs and a broker-side coordinator manager:

- **`RemoteLogManager` (`RLM`)**: The broker-side subsystem that coordinates remote log segment copying, deletion, and read request handling for assigned partition leaders and followers. Defined in `storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java` [storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java:30-139]().
- **`RemoteStorageManager` (`RSM`)**: An SPI defining the data-plane operations for writing, reading, and deleting raw log segments (including records, offset indexes, time indexes, and transaction indexes) on the external remote storage provider.
- **`RemoteLogMetadataManager` (`RLMM`)**: An SPI defining the control-plane operations for tracking the lifecycle state and metadata (e.g., segment IDs, start/end offsets, leader epochs) of remote log segments.

```mermaid
graph TD
    subgraph "Broker Storage Layer"
        RLM["RemoteLogManager"]
        RIC["RemoteIndexCache"]
    end

    subgraph "Storage SPIs"
        RSM["RemoteStorageManager"]
        RLMM["RemoteLogMetadataManager"]
    end

    subgraph "External Systems"
        OS["Remote Object Store"]
        MT["Metadata Topic"]
    end

    RLM -->|Data Plane| RSM
    RLM -->|Control Plane| RLMM
    RLM -->|Caches Index Files| RIC
    RSM -->|Reads/Writes Segments| OS
    RLMM -->|Publishes/Consumes Metadata| MT
```
Sources: 
- `storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java` [storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java:30-139]()

---

## 2. Metadata Management via `TopicBasedRemoteLogMetadataManager`

Kafka provides a built-in implementation of `RemoteLogMetadataManager` known as `TopicBasedRemoteLogMetadataManager` (`TRLMM`), which stores remote log segment metadata inside an internal compacted Kafka topic (`__remote_log_metadata`).

### Key Components
- **`TopicBasedRemoteLogMetadataManager`**: Implements `RemoteLogMetadataManager` and orchestrates partition leadership changes and metadata updates [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java:64-71]().
- **`ConsumerTask`**: A background task runner that consumes records from the metadata topic partitions assigned to the broker, updating the in-memory metadata store (`RemotePartitionMetadataStore`) [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerTask.java:49-65]().
- **`ProducerManager`**: Handles asynchronous publication of remote segment metadata lifecycle events (e.g., `COPY_SEGMENT_STARTED`, `COPY_SEGMENT_FINISHED`) into the internal metadata topic [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java:80]().

```mermaid
graph TD
    subgraph "TopicBasedRemoteLogMetadataManager"
        TRLMM["TopicBasedRemoteLogMetadataManager"]
        PM["ProducerManager"]
        CT["ConsumerTask"]
        RPMS["RemotePartitionMetadataStore"]
    end

    subgraph "Internal Metadata Topic"
        IMT["__remote_log_metadata Topic"]
    end

    TRLMM -->|Writes Segment State| PM
    PM -->|Produces Records| IMT
    IMT -->|Consumes Records| CT
    CT -->|Updates State| RPMS
```
Sources:
- `storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java` [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/TopicBasedRemoteLogMetadataManager.java:64-131]()
- `storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerTask.java` [storage/src/main/java/org/apache/kafka/server/log/remote/metadata/storage/ConsumerTask.java:49-115]()

---

## 3. Remote Index Caching (`RemoteIndexCache`)

To prevent fetching index files (offset index, time index, transaction index) from remote storage on every fetch request, Kafka utilizes `RemoteIndexCache`.

### Implementation Details
- **Cache Strategy**: Implemented using Caffeine as a Least Frequently Used (LFU) cache (`Window TinyLfu`) wrapped around remote segment index files stored locally in `$logdir/remote-log-index-cache` [storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java:63-78]().
- **Cleaner Scheduler**: Includes a background cleaner thread (`remote-log-index-cleaner`) that handles deferred file deletion for entries evicted from the cache [storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java:67-71,101]().
- **Thread Safety**: Fully thread-safe, allowing concurrent reads while ensuring only a single thread fetches missing keys for a given segment UUID [storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java:76,107-114]().

```mermaid
graph TD
    subgraph "RemoteIndexCache"
        CACHE["Caffeine LFU Cache (Uuid -> Entry)"]
        CLEANER["remote-log-index-cleaner Scheduler"]
    end

    subgraph "Disk / Remote Storage"
        LOCAL_DIR["$logdir/remote-log-index-cache"]
        RSM_INDEX["RemoteStorageManager.fetchIndex()"]
    end

    CACHE -->|Miss: Fetch Indexes| RSM_INDEX
    CACHE -->|Eviction / Removal| CLEANER
    CLEANER -->|Deletes Files| LOCAL_DIR
```
Sources:
- `storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java` [storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java:63-145]()

---

## 4. Data Flow and Lifecycle Operations

### Segment Copy Flow
1. **Local Log Roll & Retention**: As active logs are rolled into closed segments, `RemoteLogManager` identifies eligible segments based on local retention rules.
2. **Upload**: `RemoteLogManager` invokes `RemoteStorageManager.copyLogSegmentData(...)` to upload segment records and indexes to remote storage.
3. **Metadata Update**: Upon successful upload, `RemoteLogManager` commits a metadata update via `RemoteLogMetadataManager.updateRemoteLogSegmentMetadata(...)` with state `COPY_SEGMENT_FINISHED`.

### Segment Fetch Flow
1. **Read Request**: When a consumer reads offsets that reside in remote storage, `UnifiedLog` delegates read operations to `RemoteLogManager`.
2. **Metadata Lookup**: `RemoteLogManager` queries `RemoteLogMetadataManager` to locate the segment containing the requested offset.
3. **Index Retrieval**: Index files are retrieved or cached via `RemoteIndexCache`.
4. **Data Read**: `RemoteStorageManager.fetchLogSegment(...)` streams the record batch data back to the broker, which returns it to the client.

```mermaid
sequenceDiagram
    participant Client
    participant Broker as UnifiedLog / RemoteLogManager
    participant RLMM as RemoteLogMetadataManager
    participant RIC as RemoteIndexCache
    participant RSM as RemoteStorageManager

    Client->>Broker: Fetch Request (Remote Offset)
    Broker->>RLMM: Find Remote Log Segment Metadata
    RLMM-->>Broker: Return SegmentId & Details
    Broker->>RIC: Get/Fetch Segment Indexes (Offset/Time/Txn)
    RIC-->>Broker: Return Index Files
    Broker->>RSM: Fetch Log Segment Data
    RSM-->>Broker: Return Record Stream
    Broker-->>Client: Fetch Response
```
Sources:
- `storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java` [storage/src/main/java/org/apache/kafka/server/log/remote/storage/RemoteLogManager.java:30-139]()
- `storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java` [storage/src/main/java/org/apache/kafka/storage/internals/log/RemoteIndexCache.java:63-145]()

---

