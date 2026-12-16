<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 3 Core Runtime Architecture · fetched 2026-11-19 -->

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/main/java/org/opensearch/index/engine/LuceneChangesSnapshotBenchmark.java](benchmarks/src/main/java/org/opensearch/index/engine/LuceneChangesSnapshotBenchmark.java)
- [rest-api-spec/src/main/resources/rest-api-spec/test/indices.delete_index_template/10_basic.yml](rest-api-spec/src/main/resources/rest-api-spec/test/indices.delete_index_template/10_basic.yml)
- [rest-api-spec/src/main/resources/rest-api-spec/test/indices.get_field_mapping/20_missing_field.yml](rest-api-spec/src/main/resources/rest-api-spec/test/indices.get_field_mapping/20_missing_field.yml)
- [server/src/internalClusterTest/java/org/opensearch/cluster/routing/allocation/decider/ShardsLimitAllocationDeciderRemoteStoreEnabledIT.java](server/src/internalClusterTest/java/org/opensearch/cluster/routing/allocation/decider/ShardsLimitAllocationDeciderRemoteStoreEnabledIT.java)
- [server/src/internalClusterTest/java/org/opensearch/index/shard/IndexShardIT.java](server/src/internalClusterTest/java/org/opensearch/index/shard/IndexShardIT.java)
- [server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationBaseIT.java](server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationBaseIT.java)
- [server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationClusterSettingIT.java](server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationClusterSettingIT.java)
- [server/src/internalClusterTest/java/org/opensearch/remotestore/CreateRemoteIndexIT.java](server/src/internalClusterTest/java/org/opensearch/remotestore/CreateRemoteIndexIT.java)
- [server/src/internalClusterTest/java/org/opensearch/snapshots/SegmentReplicationSnapshotIT.java](server/src/internalClusterTest/java/org/opensearch/snapshots/SegmentReplicationSnapshotIT.java)
- [server/src/main/java/org/opensearch/cluster/metadata/MetadataCreateIndexService.java](server/src/main/java/org/opensearch/cluster/metadata/MetadataCreateIndexService.java)
- [server/src/main/java/org/opensearch/cluster/metadata/MetadataIndexTemplateService.java](server/src/main/java/org/opensearch/cluster/metadata/MetadataIndexTemplateService.java)
- [server/src/main/java/org/opensearch/cluster/metadata/MetadataUpdateSettingsService.java](server/src/main/java/org/opensearch/cluster/metadata/MetadataUpdateSettingsService.java)
- [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java](server/src/main/java/org/opensearch/common/settings/ClusterSettings.java)
- [server/src/main/java/org/opensearch/index/IndexModule.java](server/src/main/java/org/opensearch/index/IndexModule.java)
- [server/src/main/java/org/opensearch/index/IndexService.java](server/src/main/java/org/opensearch/index/IndexService.java)
- [server/src/main/java/org/opensearch/index/codec/AdditionalCodecs.java](server/src/main/java/org/opensearch/index/codec/AdditionalCodecs.java)
- [server/src/main/java/org/opensearch/index/codec/CodecServiceConfig.java](server/src/main/java/org/opensearch/index/codec/CodecServiceConfig.java)
- [server/src/main/java/org/opensearch/index/codec/CodecServiceFactory.java](server/src/main/java/org/opensearch/index/codec/CodecServiceFactory.java)
- [server/src/main/java/org/opensearch/index/engine/Engine.java](server/src/main/java/org/opensearch/index/engine/Engine.java)
- [server/src/main/java/org/opensearch/index/engine/EngineConfig.java](server/src/main/java/org/opensearch/index/engine/EngineConfig.java)
- [server/src/main/java/org/opensearch/index/engine/EngineConfigFactory.java](server/src/main/java/org/opensearch/index/engine/EngineConfigFactory.java)
- [server/src/main/java/org/opensearch/index/engine/InternalEngine.java](server/src/main/java/org/opensearch/index/engine/InternalEngine.java)
- [server/src/main/java/org/opensearch/index/engine/LuceneChangesSnapshot.java](server/src/main/java/org/opensearch/index/engine/LuceneChangesSnapshot.java)
- [server/src/main/java/org/opensearch/index/engine/NoOpEngine.java](server/src/main/java/org/opensearch/index/engine/NoOpEngine.java)
- [server/src/main/java/org/opensearch/index/engine/ReadOnlyEngine.java](server/src/main/java/org/opensearch/index/engine/ReadOnlyEngine.java)
- [server/src/main/java/org/opensearch/index/translog/TranslogDeletionPolicyFactory.java](server/src/main/java/org/opensearch/index/translog/TranslogDeletionPolicyFactory.java)
- [server/src/main/java/org/opensearch/indices/IndicesModule.java](server/src/main/java/org/opensearch/indices/IndicesModule.java)
- [server/src/main/java/org/opensearch/indices/IndicesService.java](server/src/main/java/org/opensearch/indices/IndicesService.java)
- [server/src/main/java/org/opensearch/indices/cluster/IndicesClusterStateService.java](server/src/main/java/org/opensearch/indices/cluster/IndicesClusterStateService.java)
- [server/src/main/java/org/opensearch/indices/mapper/MapperRegistry.java](server/src/main/java/org/opensearch/indices/mapper/MapperRegistry.java)
- [server/src/main/java/org/opensearch/node/Node.java](server/src/main/java/org/opensearch/node/Node.java)
- [server/src/main/java/org/opensearch/plugins/EnginePlugin.java](server/src/main/java/org/opensearch/plugins/EnginePlugin.java)
- [server/src/test/java/org/opensearch/action/admin/indices/rollover/MetadataRolloverServiceTests.java](server/src/test/java/org/opensearch/action/admin/indices/rollover/MetadataRolloverServiceTests.java)
- [server/src/test/java/org/opensearch/cluster/metadata/MetadataCreateIndexServiceTests.java](server/src/test/java/org/opensearch/cluster/metadata/MetadataCreateIndexServiceTests.java)
- [server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceRemoteStoreTests.java](server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceRemoteStoreTests.java)
- [server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceTests.java](server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceTests.java)
- [server/src/test/java/org/opensearch/index/IndexModuleTests.java](server/src/test/java/org/opensearch/index/IndexModuleTests.java)
- [server/src/test/java/org/opensearch/index/engine/EngineConfigFactoryTests.java](server/src/test/java/org/opensearch/index/engine/EngineConfigFactoryTests.java)
- [server/src/test/java/org/opensearch/index/engine/InternalEngineTests.java](server/src/test/java/org/opensearch/index/engine/InternalEngineTests.java)
- [server/src/test/java/org/opensearch/index/engine/LuceneChangesSnapshotTests.java](server/src/test/java/org/opensearch/index/engine/LuceneChangesSnapshotTests.java)
- [server/src/test/java/org/opensearch/indices/IndicesModuleTests.java](server/src/test/java/org/opensearch/indices/IndicesModuleTests.java)
- [server/src/test/java/org/opensearch/indices/cluster/ClusterStateChanges.java](server/src/test/java/org/opensearch/indices/cluster/ClusterStateChanges.java)
- [server/src/test/java/org/opensearch/indices/cluster/IndicesClusterStateServiceRandomUpdatesTests.java](server/src/test/java/org/opensearch/indices/cluster/IndicesClusterStateServiceRandomUpdatesTests.java)
- [server/src/test/java/org/opensearch/search/aggregations/bucket/terms/SignificantTextAggregatorTests.java](server/src/test/java/org/opensearch/search/aggregations/bucket/terms/SignificantTextAggregatorTests.java)
- [server/src/test/java/org/opensearch/snapshots/SnapshotResiliencyTests.java](server/src/test/java/org/opensearch/snapshots/SnapshotResiliencyTests.java)
- [test/framework/src/main/java/org/opensearch/index/engine/EngineTestCase.java](test/framework/src/main/java/org/opensearch/index/engine/EngineTestCase.java)
- [test/framework/src/main/java/org/opensearch/index/engine/TranslogHandler.java](test/framework/src/main/java/org/opensearch/index/engine/TranslogHandler.java)

</details>



## Purpose and Scope

This document describes the core runtime components of OpenSearch that manage the fundamental operations of a running node. It covers the key abstractions for nodes, indices, shards, engines, and the coordination mechanisms that tie them together.

This page focuses on the in-memory runtime architecture and lifecycle management. For information about how nodes are initialized and configured during startup, see [Node Lifecycle and Settings Management](#3.1). For details on data ingestion mechanisms, see [Data Ingestion](#6). For search request handling, see [Search and Query Execution](#4). For remote storage integration, see [Remote Storage Integration](#5).

---

## Runtime Component Hierarchy

The OpenSearch runtime follows a hierarchical architecture where each layer manages the lifecycle and operations of the layer below it.

**Component Relationship Diagram**
```mermaid
graph TB
    Node["Node<br/>(org.opensearch.node.Node)"]
    IndicesService["IndicesService<br/>(org.opensearch.indices.IndicesService)"]
    IndexService["IndexService<br/>(org.opensearch.index.IndexService)"]
    IndexShard["IndexShard<br/>(org.opensearch.index.shard.IndexShard)"]
    Engine["Engine<br/>(org.opensearch.index.engine.Engine)"]
    Store["Store<br/>(org.opensearch.index.store.Store)"]
    TranslogManager["TranslogManager<br/>(org.opensearch.index.translog.TranslogManager)"]
    
    Node --> IndicesService
    IndicesService --> IndexService
    IndexService --> IndexShard
    IndexShard --> Engine
    IndexShard --> Store
    Engine --> TranslogManager
    
    ClusterService["ClusterService<br/>(org.opensearch.cluster.service.ClusterService)"]
    ClusterSettings["ClusterSettings<br/>(org.opensearch.common.settings.ClusterSettings)"]
    IndexSettings["IndexSettings<br/>(org.opensearch.index.IndexSettings)"]
    
    Node --> ClusterService
    ClusterService --> ClusterSettings
    IndexService --> IndexSettings
```

Sources: [server/src/main/java/org/opensearch/node/Node.java:361-681](), [server/src/main/java/org/opensearch/indices/IndicesService.java:272-368](), [server/src/main/java/org/opensearch/index/IndexService.java:214-230](), [server/src/main/java/org/opensearch/index/engine/InternalEngine.java:156-160]()

---

## Node Architecture

### Node Class

The `Node` class represents a single OpenSearch node within a cluster. It is the top-level runtime component that orchestrates all services and manages the node lifecycle [server/src/main/java/org/opensearch/node/Node.java:152-160]().

**Core Node Services**
```mermaid
graph TB
    Node["Node"]
    
    subgraph "Core Services"
        IndicesService["IndicesService"]
        ClusterService["ClusterService"]
        SearchService["SearchService"]
        TransportService["TransportService"]
        IngestService["IngestService"]
    end
    
    subgraph "Support Services"
        ThreadPool["ThreadPool"]
        BigArrays["BigArrays"]
        CircuitBreakerService["CircuitBreakerService"]
        ScriptService["ScriptService"]
    end
    
    subgraph "Storage Services"
        NodeEnvironment["NodeEnvironment"]
        RepositoriesService["RepositoriesService"]
        RemoteStoreNodeService["RemoteStoreNodeService"]
    end
    
    Node --> IndicesService
    Node --> ClusterService
    Node --> SearchService
    Node --> TransportService
    Node --> IngestService
    Node --> ThreadPool
    Node --> BigArrays
    Node --> CircuitBreakerService
    Node --> ScriptService
    Node --> NodeEnvironment
    Node --> RepositoriesService
    Node --> RemoteStoreNodeService
```

The `Node` constructor initializes all major services through dependency injection. Key initialization steps include:

1. **PluginsService** - Loads and initializes plugins [server/src/main/java/org/opensearch/node/Node.java:551-557]().
2. **Environment** - Establishes paths and configurations [server/src/main/java/org/opensearch/node/Node.java:573-577]().
3. **ThreadPool** - Creates thread pools for different operation types [server/src/main/java/org/opensearch/node/Node.java:586-649]().
4. **IndicesService** - Manages all indices on this node [server/src/main/java/org/opensearch/node/Node.java:738-755]().
5. **ClusterService** - Handles cluster state and coordination [server/src/main/java/org/opensearch/node/Node.java:765-770]().
6. **RemoteStoreNodeService** - Manages remote storage configuration for the node [server/src/main/java/org/opensearch/node/Node.java:828-832]().

Sources: [server/src/main/java/org/opensearch/node/Node.java:361-484](), [server/src/main/java/org/opensearch/node/Node.java:494-850]()

---

## IndicesService and IndexService

The `IndicesService` class is the central service for managing all indices on a node [server/src/main/java/org/opensearch/indices/IndicesService.java:166-170](). It delegates per-index management to `IndexService` [server/src/main/java/org/opensearch/index/IndexService.java:154-160]().

### Key Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| Index Creation | `IndicesService.createIndex()` [server/src/main/java/org/opensearch/indices/IndicesService.java:540-580]() |
| Shard Lifecycle | `IndicesService.createShard()` and `removeShard()` [server/src/main/java/org/opensearch/indices/IndicesService.java:1018-1050]() |
| Index Deletion | `IndicesService.deleteIndex()` [server/src/main/java/org/opensearch/indices/IndicesService.java:680-710]() |
| Shard Retrieval | `IndicesService.getShardOrNull(ShardId)` [server/src/main/java/org/opensearch/indices/IndicesService.java:1003-1008]() |

For details on index and shard lifecycle, see [Index and Shard Management](#3.2).

Sources: [server/src/main/java/org/opensearch/indices/IndicesService.java:232-368](), [server/src/main/java/org/opensearch/index/IndexService.java:214-230]()

---

## Engine Architecture

The `Engine` is the abstraction that handles all indexing and read operations for a shard [server/src/main/java/org/opensearch/index/engine/Engine.java:140]().

### Engine Variants and Factories

OpenSearch uses a pluggable engine architecture. The `EngineFactory` defines how engines are instantiated for a shard [server/src/main/java/org/opensearch/indices/IndicesService.java:122-125]().

| Engine Type | Code Entity | Purpose |
|-------------|-------------|---------|
| **Default** | `InternalEngine` | Standard document-replication engine [server/src/main/java/org/opensearch/index/engine/InternalEngine.java:143](). |
| **Segment Replication** | `NRTReplicationEngine` | Replica engine for segment-based replication [server/src/main/java/org/opensearch/indices/IndicesService.java:125](). |
| **Searchable Snapshots** | `ReadOnlyEngine` | Engine for read-only shards backed by remote storage [server/src/main/java/org/opensearch/index/engine/ReadOnlyEngine.java:44](). |
| **No-Op** | `NoOpEngine` | Minimal engine for closed or inactive shards [server/src/main/java/org/opensearch/index/engine/NoOpEngine.java:45](). |

For details, see [Engine Architecture and Variants](#3.3).

Sources: [server/src/main/java/org/opensearch/index/engine/Engine.java:140-162](), [server/src/main/java/org/opensearch/index/engine/InternalEngine.java:143-160](), [server/src/main/java/org/opensearch/indices/IndicesService.java:122-131]()

---

## Transaction Log System

The translog provides durability by recording operations before they are committed to Lucene segments. In modern OpenSearch versions, this is abstracted via a `TranslogManager` [server/src/main/java/org/opensearch/index/engine/InternalEngine.java:156]().

- **`InternalTranslogManager`**: The default implementation managing local translog files [server/src/main/java/org/opensearch/index/engine/InternalEngine.java:105]().
- **`RemoteFsTranslog`**: Used when remote storage is enabled to persist translog data to cloud storage [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:126]().

For details, see [Transaction Log System](#3.4).

Sources: [server/src/main/java/org/opensearch/index/engine/InternalEngine.java:156-160](), [server/src/main/java/org/opensearch/index/engine/Engine.java:102]()

---

## Cluster Coordination and State

The `Coordinator` is responsible for cluster state publication, leader election, and managing the voting configuration [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:56]().

- **Cluster State**: Managed via `ClusterService`, which handles updates to metadata, routing tables, and node membership [server/src/main/java/org/opensearch/node/Node.java:765-770]().
- **Remote Cluster State**: `RemoteClusterStateService` allows persisting cluster state to remote stores for high availability [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:112]().

For details, see [Cluster Coordination and State Management](#3.5).

Sources: [server/src/main/java/org/opensearch/node/Node.java:765-770](), [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:54-63]()

---

## Monitoring and Statistics

OpenSearch provides extensive monitoring through a categorized statistics system.

- **NodeStats**: Aggregated metrics across all node subsystems (JVM, OS, Process, Indices, etc.) [server/src/main/java/org/opensearch/node/Node.java:1030-1045]().
- **SearchRequestStats**: Tracks search performance metrics [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:39]().
- **IndexingPressure**: Monitors and limits memory usage for indexing operations [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:118]().

For details, see [Node Statistics and Monitoring](#3.6).

Sources: [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:38-42](), [server/src/main/java/org/opensearch/node/Node.java:1030-1050]()

---

