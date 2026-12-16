<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 5 Remote Storage Integration · fetched 2026-11-19 -->

# Remote Storage Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/repository-hdfs/src/test/java/org/opensearch/repositories/hdfs/HdfsTests.java](plugins/repository-hdfs/src/test/java/org/opensearch/repositories/hdfs/HdfsTests.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareDFASnapshotBlockingIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareDFASnapshotBlockingIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareReadonlyGetByIdIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareReadonlyGetByIdIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRemoteStoreRecoveryIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRemoteStoreRecoveryIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRestoreShallowSnapshotV2IT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRestoreShallowSnapshotV2IT.java)
- [server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationIT.java](server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationIT.java)
- [server/src/internalClusterTest/java/org/opensearch/remotestore/RemoteRestoreSnapshotIT.java](server/src/internalClusterTest/java/org/opensearch/remotestore/RemoteRestoreSnapshotIT.java)
- [server/src/internalClusterTest/java/org/opensearch/remotestore/RemoteSnapshotIT.java](server/src/internalClusterTest/java/org/opensearch/remotestore/RemoteSnapshotIT.java)
- [server/src/internalClusterTest/java/org/opensearch/remotestore/RemoteStorePinnedTimestampsIT.java](server/src/internalClusterTest/java/org/opensearch/remotestore/RemoteStorePinnedTimestampsIT.java)
- [server/src/internalClusterTest/java/org/opensearch/repositories/RepositoriesServiceIT.java](server/src/internalClusterTest/java/org/opensearch/repositories/RepositoriesServiceIT.java)
- [server/src/internalClusterTest/java/org/opensearch/snapshots/CloneSnapshotIT.java](server/src/internalClusterTest/java/org/opensearch/snapshots/CloneSnapshotIT.java)
- [server/src/internalClusterTest/java/org/opensearch/snapshots/CloneSnapshotV2IT.java](server/src/internalClusterTest/java/org/opensearch/snapshots/CloneSnapshotV2IT.java)
- [server/src/internalClusterTest/java/org/opensearch/snapshots/ConcurrentSnapshotsIT.java](server/src/internalClusterTest/java/org/opensearch/snapshots/ConcurrentSnapshotsIT.java)
- [server/src/internalClusterTest/java/org/opensearch/snapshots/ConcurrentSnapshotsV2IT.java](server/src/internalClusterTest/java/org/opensearch/snapshots/ConcurrentSnapshotsV2IT.java)
- [server/src/internalClusterTest/java/org/opensearch/snapshots/DeleteSnapshotIT.java](server/src/internalClusterTest/java/org/opensearch/snapshots/DeleteSnapshotIT.java)
- [server/src/main/java/org/opensearch/action/admin/cluster/remotestore/metadata/TransportRemoteStoreMetadataAction.java](server/src/main/java/org/opensearch/action/admin/cluster/remotestore/metadata/TransportRemoteStoreMetadataAction.java)
- [server/src/main/java/org/opensearch/action/admin/cluster/repositories/cleanup/TransportCleanupRepositoryAction.java](server/src/main/java/org/opensearch/action/admin/cluster/repositories/cleanup/TransportCleanupRepositoryAction.java)
- [server/src/main/java/org/opensearch/action/admin/cluster/snapshots/clone/TransportCloneSnapshotAction.java](server/src/main/java/org/opensearch/action/admin/cluster/snapshots/clone/TransportCloneSnapshotAction.java)
- [server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java](server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java)
- [server/src/main/java/org/opensearch/index/engine/NRTReplicationReaderManager.java](server/src/main/java/org/opensearch/index/engine/NRTReplicationReaderManager.java)
- [server/src/main/java/org/opensearch/index/remote/RemoteStoreEnums.java](server/src/main/java/org/opensearch/index/remote/RemoteStoreEnums.java)
- [server/src/main/java/org/opensearch/index/remote/RemoteStoreUtils.java](server/src/main/java/org/opensearch/index/remote/RemoteStoreUtils.java)
- [server/src/main/java/org/opensearch/index/shard/IndexShard.java](server/src/main/java/org/opensearch/index/shard/IndexShard.java)
- [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java](server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java)
- [server/src/main/java/org/opensearch/index/shard/StoreRecovery.java](server/src/main/java/org/opensearch/index/shard/StoreRecovery.java)
- [server/src/main/java/org/opensearch/index/snapshots/blobstore/RemoteStoreShardShallowCopySnapshot.java](server/src/main/java/org/opensearch/index/snapshots/blobstore/RemoteStoreShardShallowCopySnapshot.java)
- [server/src/main/java/org/opensearch/index/store/RemoteDirectory.java](server/src/main/java/org/opensearch/index/store/RemoteDirectory.java)
- [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java](server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java)
- [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectoryFactory.java](server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectoryFactory.java)
- [server/src/main/java/org/opensearch/index/store/Store.java](server/src/main/java/org/opensearch/index/store/Store.java)
- [server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTarget.java](server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTarget.java)
- [server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTargetService.java](server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTargetService.java)
- [server/src/main/java/org/opensearch/node/remotestore/RemoteStorePinnedTimestampService.java](server/src/main/java/org/opensearch/node/remotestore/RemoteStorePinnedTimestampService.java)
- [server/src/main/java/org/opensearch/repositories/FilterRepository.java](server/src/main/java/org/opensearch/repositories/FilterRepository.java)
- [server/src/main/java/org/opensearch/repositories/RepositoriesService.java](server/src/main/java/org/opensearch/repositories/RepositoriesService.java)
- [server/src/main/java/org/opensearch/repositories/Repository.java](server/src/main/java/org/opensearch/repositories/Repository.java)
- [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreProvider.java](server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreProvider.java)
- [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java](server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java)
- [server/src/main/java/org/opensearch/repositories/blobstore/RemoteStoreShardCleanupTask.java](server/src/main/java/org/opensearch/repositories/blobstore/RemoteStoreShardCleanupTask.java)
- [server/src/main/java/org/opensearch/snapshots/SnapshotShardPaths.java](server/src/main/java/org/opensearch/snapshots/SnapshotShardPaths.java)
- [server/src/main/java/org/opensearch/snapshots/SnapshotsService.java](server/src/main/java/org/opensearch/snapshots/SnapshotsService.java)
- [server/src/test/java/org/opensearch/index/engine/LeafSorterOptimizationTests.java](server/src/test/java/org/opensearch/index/engine/LeafSorterOptimizationTests.java)
- [server/src/test/java/org/opensearch/index/engine/NRTReplicationEngineTests.java](server/src/test/java/org/opensearch/index/engine/NRTReplicationEngineTests.java)
- [server/src/test/java/org/opensearch/index/engine/NRTReplicationReaderManagerTests.java](server/src/test/java/org/opensearch/index/engine/NRTReplicationReaderManagerTests.java)
- [server/src/test/java/org/opensearch/index/remote/RemoteStoreEnumsTests.java](server/src/test/java/org/opensearch/index/remote/RemoteStoreEnumsTests.java)
- [server/src/test/java/org/opensearch/index/remote/RemoteStoreUtilsTests.java](server/src/test/java/org/opensearch/index/remote/RemoteStoreUtilsTests.java)
- [server/src/test/java/org/opensearch/index/shard/IndexShardTests.java](server/src/test/java/org/opensearch/index/shard/IndexShardTests.java)
- [server/src/test/java/org/opensearch/index/shard/RemoteIndexShardTests.java](server/src/test/java/org/opensearch/index/shard/RemoteIndexShardTests.java)
- [server/src/test/java/org/opensearch/index/shard/RemoteStoreRefreshListenerTests.java](server/src/test/java/org/opensearch/index/shard/RemoteStoreRefreshListenerTests.java)
- [server/src/test/java/org/opensearch/index/shard/SegmentReplicationIndexShardTests.java](server/src/test/java/org/opensearch/index/shard/SegmentReplicationIndexShardTests.java)
- [server/src/test/java/org/opensearch/index/snapshots/blobstore/RemoteStoreShardShallowCopySnapshotTests.java](server/src/test/java/org/opensearch/index/snapshots/blobstore/RemoteStoreShardShallowCopySnapshotTests.java)
- [server/src/test/java/org/opensearch/index/store/RemoteDirectoryTests.java](server/src/test/java/org/opensearch/index/store/RemoteDirectoryTests.java)
- [server/src/test/java/org/opensearch/index/store/RemoteSegmentStoreDirectoryFactoryTests.java](server/src/test/java/org/opensearch/index/store/RemoteSegmentStoreDirectoryFactoryTests.java)
- [server/src/test/java/org/opensearch/index/store/RemoteSegmentStoreDirectoryTests.java](server/src/test/java/org/opensearch/index/store/RemoteSegmentStoreDirectoryTests.java)
- [server/src/test/java/org/opensearch/index/store/StoreTests.java](server/src/test/java/org/opensearch/index/store/StoreTests.java)
- [server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetServiceTests.java](server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetServiceTests.java)
- [server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetTests.java](server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetTests.java)
- [server/src/test/java/org/opensearch/repositories/RepositoriesServiceTests.java](server/src/test/java/org/opensearch/repositories/RepositoriesServiceTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreProviderTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreProviderTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryHelperTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryHelperTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryRemoteIndexTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryRemoteIndexTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryTests.java)
- [server/src/test/java/org/opensearch/snapshots/SnapshotsServiceTests.java](server/src/test/java/org/opensearch/snapshots/SnapshotsServiceTests.java)
- [test/framework/src/main/java/org/opensearch/index/replication/OpenSearchIndexLevelReplicationTestCase.java](test/framework/src/main/java/org/opensearch/index/replication/OpenSearchIndexLevelReplicationTestCase.java)
- [test/framework/src/main/java/org/opensearch/index/shard/IndexShardTestCase.java](test/framework/src/main/java/org/opensearch/index/shard/IndexShardTestCase.java)
- [test/framework/src/main/java/org/opensearch/index/shard/RestoreOnlyRepository.java](test/framework/src/main/java/org/opensearch/index/shard/RestoreOnlyRepository.java)
- [test/framework/src/main/java/org/opensearch/snapshots/AbstractSnapshotIntegTestCase.java](test/framework/src/main/java/org/opensearch/snapshots/AbstractSnapshotIntegTestCase.java)
- [test/framework/src/main/java/org/opensearch/test/store/MockFSDirectoryFactory.java](test/framework/src/main/java/org/opensearch/test/store/MockFSDirectoryFactory.java)

</details>



## Purpose and Scope

This page provides an overview of OpenSearch's remote storage integration layer, which enables persistence of index data (segments and transaction logs) and cluster metadata to external blob stores (S3, GCS, Azure Blob Storage, HDFS). Remote storage enables:

- **Durability**: Data persists beyond individual node failures.
- **Fast Recovery**: Shards recover from remote storage instead of full peer-to-peer replication [server/src/main/java/org/opensearch/index/shard/StoreRecovery.java:100-115]().
- **Segment Replication**: Replicas download Lucene segments directly from remote storage without re-indexing [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:60-64]().
- **Shallow Snapshots**: Snapshots reference existing remote data instead of copying it [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:150-152]().

This page focuses on the overall architecture and integration patterns. For detailed subsystem documentation:
- **Segment Replication**: [Segment Replication](#5.1) covers `SegmentReplicationTarget`, `NRTReplicationEngine`, and checkpoint-based replication.
- **Remote Cluster State**: [Remote Cluster State Service](#5.2) covers manifest management and metadata persistence.
- **Remote Store for Segments/Translog**: [Remote Translog Storage](#5.3) covers `RemoteSegmentStoreDirectory`, `RemoteFsTranslog`, and upload/download flows.
- **Snapshot/Restore System**: [Snapshot and Restore System](#5.4) covers `BlobStoreRepository`, repository plugins, and shallow snapshots.
- **Searchable Snapshots and File Cache**: [Searchable Snapshots and File Cache](#5.5) covers on-demand block fetching and local caching.

## Architecture Overview

Remote storage integration consists of three primary persistence mechanisms that all use the `BlobStoreRepository` abstraction [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:121-140]():

| Component | Class | Data Type | Upload Trigger |
|-----------|-------|-----------|----------------|
| Remote Segments | `RemoteSegmentStoreDirectory` | Lucene segment files (`.cfe`, `.cfs`, `.si`) | After `refresh()` via `RemoteStoreRefreshListener` [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:136-151]() |
| Remote Translog | `RemoteFsTranslog` | Transaction log files (`.tlog`, `.ckp`) | After `sync()` or generation rollover [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:136-140]() |
| Remote Cluster State | `RemoteClusterStateService` | Index/global metadata, routing table | After cluster state update on cluster manager [server/src/main/java/org/opensearch/gateway/remote/RemoteClusterStateService.java:126-135]() |

### Remote Storage Component Architecture

The following diagram bridges the high-level system components to the specific code entities responsible for remote data movement.

Title: Remote Storage Integration Architecture
```mermaid
graph TB
    subgraph "Shard-Level Components"
        IndexShard["IndexShard"]
        InternalEngine["InternalEngine<br/>(Primary)"]
        NRTEngine["NRTReplicationEngine<br/>(Replica)"]
    end
    
    subgraph "Remote Segment Upload"
        RefreshListener["RemoteStoreRefreshListener<br/>(afterRefresh hook)"]
        RemoteSegmentDir["RemoteSegmentStoreDirectory<br/>(FilterDirectory)"]
        RemoteUploader["RemoteStoreUploaderService"]
    end
    
    subgraph "Remote Translog Upload"
        RemoteFsTranslog["RemoteFsTranslog<br/>(extends Translog)"]
        TranslogTransferMgr["TranslogTransferManager"]
    end
    
    subgraph "Repository Abstraction"
        BlobStoreRepo["BlobStoreRepository<br/>(abstract base)"]
        S3Repo["S3Repository (Plugin)"]
        AzureRepo["AzureRepository (Plugin)"]
    end
    
    IndexShard --> InternalEngine
    IndexShard --> NRTEngine
    IndexShard --> RefreshListener
    
    InternalEngine --> RemoteFsTranslog
    RefreshListener --> RemoteUploader
    RemoteUploader --> RemoteSegmentDir
    
    RemoteFsTranslog --> TranslogTransferMgr
    
    RemoteSegmentDir --> BlobStoreRepo
    TranslogTransferMgr --> BlobStoreRepo
    
    BlobStoreRepo --> S3Repo
    BlobStoreRepo --> AzureRepo
```

Sources: [server/src/main/java/org/opensearch/index/shard/IndexShard.java:140-150](), [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:101-113](), [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java:89-106](), [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:121-140]()

## Remote Segment Storage Overview

Remote segment storage persists Lucene segment files to blob storage after each refresh. This enables fast recovery and supports segment replication without re-indexing.

### Key Classes and Upload Flow

| Class | Responsibility |
|-------|----------------|
| `RemoteStoreRefreshListener` | Hooks into `Engine.refresh()` via `runAfterRefreshExactlyOnce` [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:136-151]() |
| `RemoteSegmentStoreDirectory` | Manages segment file uploads with unique naming (`filename__uuid`) [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java:89-95]() |
| `RemoteSegmentMetadata` | Tracks uploaded segments with checksums and primary term [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java:137-142]() |

### Remote Directory Structure

`RemoteSegmentStoreDirectory` maintains internal `RemoteDirectory` instances for data and metadata [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java:98-104]():

```
<repository-base>/<cluster-uuid>/<index-uuid>/<shard-id>/segments/
├── data/                          # Actual segment files
│   ├── _0.cfe__<uuid1>
│   └── _0.si__<uuid2>
└── metadata/                      # Metadata tracking files
    └── metadata__<primaryTerm>__<gen>__<uuid3>
```

Sources: [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java:89-160]()

## Remote Translog Overview

Remote translog persists write-ahead log files to blob storage. `RemoteFsTranslog` extends the local `Translog` implementation with remote upload capabilities via `TranslogTransferManager` [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:136-140]().

### Integration Pattern
The translog system uses `RemoteFsTranslog` (or variants like `RemoteFsTimestampAwareTranslog` [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:136]()) to ensure that translog generations are uploaded to the `BlobStore` upon rollover or sync, depending on the durability settings.

Sources: [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:136-140]()

## Remote Cluster State Overview

`RemoteClusterStateService` persists cluster metadata (index metadata, coordination metadata, settings) to remote storage. This enables cluster recovery and supports remote publication.

### Remote Publication Mode
When enabled, the Cluster Manager uploads cluster state to the blob store and publishes a manifest path to followers [server/src/main/java/org/opensearch/gateway/remote/RemoteClusterStateService.java:133-134](). Followers download only changed components based on the manifest [server/src/main/java/org/opensearch/gateway/remote/RemoteClusterStateService.java:121-126]().

Sources: [server/src/main/java/org/opensearch/gateway/remote/RemoteClusterStateService.java:121-135]()

## Segment Replication with Remote Storage Overview

Segment replication enables replicas to copy Lucene segments instead of re-indexing documents. With remote storage, replicas can download segments from blob storage [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:60-64]().

Title: Segment Replication via Remote Store
```mermaid
sequenceDiagram
    participant Primary as "Primary (InternalEngine)"
    participant Listener as "RemoteStoreRefreshListener"
    participant RemoteStore as "Remote Store (BlobStore)"
    participant Target as "Replica (SegmentReplicationTarget)"
    
    Primary->>Primary: "refresh()"
    Primary->>Listener: "runAfterRefreshExactlyOnce()"
    Listener->>RemoteStore: "uploadSegments()"
    Listener->>RemoteStore: "uploadMetadata(checkpoint)"
    
    Note over Target: "Checkpoint Received"
    
    Target->>RemoteStore: "downloadSegments()"
    Target->>Target: "onReplicationFinished()"
```

Sources: [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:136-151](), [server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTarget.java:39-60](), [server/src/main/java/org/opensearch/index/shard/IndexShard.java:140-145]()

## Repository Abstraction Layer Overview

All remote storage features use the `BlobStoreRepository` abstraction to interact with various storage backends.

### Repository Implementations
- `S3Repository`: Amazon S3 integration.
- `AzureRepository`: Azure Blob Storage integration.
- `GCSRepository`: Google Cloud Storage integration.
- `FsRepository`: Local filesystem for testing, utilizing `FsBlobContainer` [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:78-79]().

Sources: [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:33-144]()

---

