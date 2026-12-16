<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 1 Elasticsearch Overview · fetched 2026-11-19 -->

# Elasticsearch Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/InternalTestArtifactBasePlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/InternalTestArtifactBasePlugin.java)
- [docs/README.md](docs/README.md)
- [docs/changelog/153312.yaml](docs/changelog/153312.yaml)
- [docs/changelog/153403.yaml](docs/changelog/153403.yaml)
- [docs/docset.yml](docs/docset.yml)
- [docs/internal/DistributedArchitectureGuide.md](docs/internal/DistributedArchitectureGuide.md)
- [docs/internal/GeneralArchitectureGuide.md](docs/internal/GeneralArchitectureGuide.md)
- [docs/reference/elasticsearch-plugins/integrations.md](docs/reference/elasticsearch-plugins/integrations.md)
- [docs/reference/elasticsearch/rest-apis/reindex-indices.md](docs/reference/elasticsearch/rest-apis/reindex-indices.md)
- [docs/reference/elasticsearch/rest-apis/search-rank-eval.md](docs/reference/elasticsearch/rest-apis/search-rank-eval.md)
- [docs/reference/elasticsearch/rest-apis/update-by-query-api.md](docs/reference/elasticsearch/rest-apis/update-by-query-api.md)
- [docs/reference/query-languages/esql/esql-process-data-with-dissect-grok.md](docs/reference/query-languages/esql/esql-process-data-with-dissect-grok.md)
- [modules/apm/src/main/java/org/elasticsearch/telemetry/apm/internal/MetricValidator.java](modules/apm/src/main/java/org/elasticsearch/telemetry/apm/internal/MetricValidator.java)
- [modules/apm/src/test/java/org/elasticsearch/telemetry/apm/internal/MetricValidatorTests.java](modules/apm/src/test/java/org/elasticsearch/telemetry/apm/internal/MetricValidatorTests.java)
- [qa/repository-multi-version/build.gradle](qa/repository-multi-version/build.gradle)
- [qa/repository-multi-version/src/javaRestTest/java/org/elasticsearch/upgrades/MultiVersionRepositoryAccessIT.java](qa/repository-multi-version/src/javaRestTest/java/org/elasticsearch/upgrades/MultiVersionRepositoryAccessIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/index/shard/GlobalCheckpointListenersIT.java](server/src/internalClusterTest/java/org/elasticsearch/index/shard/GlobalCheckpointListenersIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/indices/IndexingMemoryControllerIT.java](server/src/internalClusterTest/java/org/elasticsearch/indices/IndexingMemoryControllerIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/DirectRecoveryCancellationIT.java](server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/DirectRecoveryCancellationIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/IndexRecoveryIT.java](server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/IndexRecoveryIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/IndexThrottlingRecoveryIT.java](server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/IndexThrottlingRecoveryIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/MasterTriggeredDirectCancellationIT.java](server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/MasterTriggeredDirectCancellationIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/RecoveryMetricsIT.java](server/src/internalClusterTest/java/org/elasticsearch/indices/recovery/RecoveryMetricsIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/plugins/internal/XContentMeteringParserDecoratorIT.java](server/src/internalClusterTest/java/org/elasticsearch/plugins/internal/XContentMeteringParserDecoratorIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/search/telemetry/SearchCoordinatorPhaseShardBytesMetricsIT.java](server/src/internalClusterTest/java/org/elasticsearch/search/telemetry/SearchCoordinatorPhaseShardBytesMetricsIT.java)
- [server/src/main/java/org/elasticsearch/action/bulk/ShardBatchIndexer.java](server/src/main/java/org/elasticsearch/action/bulk/ShardBatchIndexer.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/RecoveryDirectCancellationService.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/RecoveryDirectCancellationService.java)
- [server/src/main/java/org/elasticsearch/index/engine/Engine.java](server/src/main/java/org/elasticsearch/index/engine/Engine.java)
- [server/src/main/java/org/elasticsearch/index/engine/EngineBatch.java](server/src/main/java/org/elasticsearch/index/engine/EngineBatch.java)
- [server/src/main/java/org/elasticsearch/index/engine/EngineConfig.java](server/src/main/java/org/elasticsearch/index/engine/EngineConfig.java)
- [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java](server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java)
- [server/src/main/java/org/elasticsearch/index/engine/NoOpEngine.java](server/src/main/java/org/elasticsearch/index/engine/NoOpEngine.java)
- [server/src/main/java/org/elasticsearch/index/engine/ReadOnlyEngine.java](server/src/main/java/org/elasticsearch/index/engine/ReadOnlyEngine.java)
- [server/src/main/java/org/elasticsearch/index/recovery/RecoveryStats.java](server/src/main/java/org/elasticsearch/index/recovery/RecoveryStats.java)
- [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java](server/src/main/java/org/elasticsearch/index/shard/IndexShard.java)
- [server/src/main/java/org/elasticsearch/index/shard/ShardFieldStats.java](server/src/main/java/org/elasticsearch/index/shard/ShardFieldStats.java)
- [server/src/main/java/org/elasticsearch/indices/IndexingMemoryController.java](server/src/main/java/org/elasticsearch/indices/IndexingMemoryController.java)
- [server/src/main/java/org/elasticsearch/indices/PostRecoveryMerger.java](server/src/main/java/org/elasticsearch/indices/PostRecoveryMerger.java)
- [server/src/main/java/org/elasticsearch/indices/cluster/IndicesClusterStateService.java](server/src/main/java/org/elasticsearch/indices/cluster/IndicesClusterStateService.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/CancelRecoveriesAction.java](server/src/main/java/org/elasticsearch/indices/recovery/CancelRecoveriesAction.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/CompositeRecoverySchedulingListener.java](server/src/main/java/org/elasticsearch/indices/recovery/CompositeRecoverySchedulingListener.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/PeerRecoverySourceService.java](server/src/main/java/org/elasticsearch/indices/recovery/PeerRecoverySourceService.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/RecoveryMetricsCollector.java](server/src/main/java/org/elasticsearch/indices/recovery/RecoveryMetricsCollector.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/RecoverySchedulingListener.java](server/src/main/java/org/elasticsearch/indices/recovery/RecoverySchedulingListener.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/ShardRecoveryCancellation.java](server/src/main/java/org/elasticsearch/indices/recovery/ShardRecoveryCancellation.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/ThrottlingRecoveryService.java](server/src/main/java/org/elasticsearch/indices/recovery/ThrottlingRecoveryService.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/TransportCancelRecoveriesAction.java](server/src/main/java/org/elasticsearch/indices/recovery/TransportCancelRecoveriesAction.java)
- [server/src/main/java/org/elasticsearch/indices/store/IndicesStore.java](server/src/main/java/org/elasticsearch/indices/store/IndicesStore.java)
- [server/src/main/java/org/elasticsearch/node/Node.java](server/src/main/java/org/elasticsearch/node/Node.java)
- [server/src/main/java/org/elasticsearch/plugins/internal/DocumentParsingProvider.java](server/src/main/java/org/elasticsearch/plugins/internal/DocumentParsingProvider.java)
- [server/src/main/java/org/elasticsearch/rest/action/search/SearchResponseMetrics.java](server/src/main/java/org/elasticsearch/rest/action/search/SearchResponseMetrics.java)
- [server/src/main/java/org/elasticsearch/transport/TaskTransportChannel.java](server/src/main/java/org/elasticsearch/transport/TaskTransportChannel.java)
- [server/src/main/java/org/elasticsearch/transport/TcpTransportChannel.java](server/src/main/java/org/elasticsearch/transport/TcpTransportChannel.java)
- [server/src/main/java/org/elasticsearch/transport/TransportChannel.java](server/src/main/java/org/elasticsearch/transport/TransportChannel.java)
- [server/src/main/resources/transport/definitions/referable/points_in_shard_mapping_size.csv](server/src/main/resources/transport/definitions/referable/points_in_shard_mapping_size.csv)
- [server/src/main/resources/transport/definitions/referable/recovery_source_queued_stats.csv](server/src/main/resources/transport/definitions/referable/recovery_source_queued_stats.csv)
- [server/src/main/resources/transport/definitions/referable/relocation_source_metrics_in_response.csv](server/src/main/resources/transport/definitions/referable/relocation_source_metrics_in_response.csv)
- [server/src/main/resources/transport/definitions/referable/stateless_primary_handoff_latest_blobs.csv](server/src/main/resources/transport/definitions/referable/stateless_primary_handoff_latest_blobs.csv)
- [server/src/test/java/org/elasticsearch/cluster/routing/allocation/RecoveryDirectCancellationServiceTests.java](server/src/test/java/org/elasticsearch/cluster/routing/allocation/RecoveryDirectCancellationServiceTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/InternalEngineTests.java](server/src/test/java/org/elasticsearch/index/engine/InternalEngineTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/NoOpEngineRecoveryTests.java](server/src/test/java/org/elasticsearch/index/engine/NoOpEngineRecoveryTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/NoOpEngineTests.java](server/src/test/java/org/elasticsearch/index/engine/NoOpEngineTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/ReadOnlyEngineTests.java](server/src/test/java/org/elasticsearch/index/engine/ReadOnlyEngineTests.java)
- [server/src/test/java/org/elasticsearch/index/recovery/RecoveryStatsTests.java](server/src/test/java/org/elasticsearch/index/recovery/RecoveryStatsTests.java)
- [server/src/test/java/org/elasticsearch/index/shard/IndexShardTests.java](server/src/test/java/org/elasticsearch/index/shard/IndexShardTests.java)
- [server/src/test/java/org/elasticsearch/index/shard/RefreshListenersTests.java](server/src/test/java/org/elasticsearch/index/shard/RefreshListenersTests.java)
- [server/src/test/java/org/elasticsearch/index/shard/ShardFieldStatsTests.java](server/src/test/java/org/elasticsearch/index/shard/ShardFieldStatsTests.java)
- [server/src/test/java/org/elasticsearch/indices/IndexingMemoryControllerTests.java](server/src/test/java/org/elasticsearch/indices/IndexingMemoryControllerTests.java)
- [server/src/test/java/org/elasticsearch/indices/cluster/IndicesClusterStateServiceShardsClosedListenersTests.java](server/src/test/java/org/elasticsearch/indices/cluster/IndicesClusterStateServiceShardsClosedListenersTests.java)
- [server/src/test/java/org/elasticsearch/indices/recovery/CancelRecoveriesActionRequestTests.java](server/src/test/java/org/elasticsearch/indices/recovery/CancelRecoveriesActionRequestTests.java)
- [server/src/test/java/org/elasticsearch/indices/recovery/CancelRecoveriesActionResponseTests.java](server/src/test/java/org/elasticsearch/indices/recovery/CancelRecoveriesActionResponseTests.java)
- [server/src/test/java/org/elasticsearch/indices/recovery/PeerRecoverySourceServiceTests.java](server/src/test/java/org/elasticsearch/indices/recovery/PeerRecoverySourceServiceTests.java)
- [server/src/test/java/org/elasticsearch/indices/recovery/ThrottlingRecoveryServiceTests.java](server/src/test/java/org/elasticsearch/indices/recovery/ThrottlingRecoveryServiceTests.java)
- [server/src/test/java/org/elasticsearch/indices/recovery/TransportCancelRecoveriesActionTests.java](server/src/test/java/org/elasticsearch/indices/recovery/TransportCancelRecoveriesActionTests.java)
- [server/src/test/java/org/elasticsearch/rest/action/search/SearchPhaseCoordinatorAPMMetricsTests.java](server/src/test/java/org/elasticsearch/rest/action/search/SearchPhaseCoordinatorAPMMetricsTests.java)
- [server/src/test/java/org/elasticsearch/snapshots/SnapshotResiliencyTestHelper.java](server/src/test/java/org/elasticsearch/snapshots/SnapshotResiliencyTestHelper.java)
- [test/framework/src/main/java/org/elasticsearch/index/engine/EngineTestCase.java](test/framework/src/main/java/org/elasticsearch/index/engine/EngineTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/index/engine/InternalTestEngine.java](test/framework/src/main/java/org/elasticsearch/index/engine/InternalTestEngine.java)
- [test/framework/src/main/java/org/elasticsearch/index/shard/IndexShardTestCase.java](test/framework/src/main/java/org/elasticsearch/index/shard/IndexShardTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/indices/cluster/AbstractIndicesClusterStateServiceTestCase.java](test/framework/src/main/java/org/elasticsearch/indices/cluster/AbstractIndicesClusterStateServiceTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/indices/recovery/AbstractIndexRecoveryIntegTestCase.java](test/framework/src/main/java/org/elasticsearch/indices/recovery/AbstractIndexRecoveryIntegTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/indices/recovery/RecoveryClusterStateDelayListeners.java](test/framework/src/main/java/org/elasticsearch/indices/recovery/RecoveryClusterStateDelayListeners.java)
- [test/framework/src/main/java/org/elasticsearch/indices/recovery/TestRecoverySchedulingListener.java](test/framework/src/main/java/org/elasticsearch/indices/recovery/TestRecoverySchedulingListener.java)
- [test/framework/src/main/java/org/elasticsearch/test/InternalSettingsPlugin.java](test/framework/src/main/java/org/elasticsearch/test/InternalSettingsPlugin.java)
- [test/framework/src/main/java/org/elasticsearch/test/engine/MockInternalEngine.java](test/framework/src/main/java/org/elasticsearch/test/engine/MockInternalEngine.java)
- [x-pack/plugin/ccr/src/main/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngine.java](x-pack/plugin/ccr/src/main/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngine.java)
- [x-pack/plugin/ccr/src/test/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngineTests.java](x-pack/plugin/ccr/src/test/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngineTests.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/index/engine/frozen/FrozenEngine.java](x-pack/plugin/core/src/main/java/org/elasticsearch/index/engine/frozen/FrozenEngine.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/function/FunctionDefinition.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/function/FunctionDefinition.java)
- [x-pack/plugin/frozen-indices/src/test/java/org/elasticsearch/index/engine/frozen/FrozenEngineTests.java](x-pack/plugin/frozen-indices/src/test/java/org/elasticsearch/index/engine/frozen/FrozenEngineTests.java)
- [x-pack/plugin/shutdown/qa/rolling-upgrade/build.gradle](x-pack/plugin/shutdown/qa/rolling-upgrade/build.gradle)
- [x-pack/plugin/shutdown/qa/rolling-upgrade/src/javaRestTest/java/org/elasticsearch/xpack/shutdown/NodeShutdownRollingUpgradeTestCase.java](x-pack/plugin/shutdown/qa/rolling-upgrade/src/javaRestTest/java/org/elasticsearch/xpack/shutdown/NodeShutdownRollingUpgradeTestCase.java)
- [x-pack/plugin/shutdown/qa/rolling-upgrade/src/javaRestTest/java/org/elasticsearch/xpack/shutdown/NodeShutdownUpgradeIT.java](x-pack/plugin/shutdown/qa/rolling-upgrade/src/javaRestTest/java/org/elasticsearch/xpack/shutdown/NodeShutdownUpgradeIT.java)
- [x-pack/plugin/snapshot-based-recoveries/src/internalClusterTest/java/org/elasticsearch/xpack/snapshotbasedrecoveries/recovery/SnapshotBasedIndexRecoveryIT.java](x-pack/plugin/snapshot-based-recoveries/src/internalClusterTest/java/org/elasticsearch/xpack/snapshotbasedrecoveries/recovery/SnapshotBasedIndexRecoveryIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/StatelessConcurrentRefreshIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/StatelessConcurrentRefreshIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/StatelessRecoveryIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/StatelessRecoveryIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/commits/StatelessCommitNotificationsIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/commits/StatelessCommitNotificationsIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/RelocationMetricsIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/RelocationMetricsIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessDirectRecoveryCancellationIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessDirectRecoveryCancellationIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessFlushDuringRecoveryIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessFlushDuringRecoveryIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessRecoveryMetricsIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessRecoveryMetricsIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/reshard/SnapshotsWithReshardingIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/reshard/SnapshotsWithReshardingIT.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/IndexEngine.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/IndexEngine.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManager.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManager.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManagerService.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManagerService.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/memory/ShardMappingSize.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/memory/ShardMappingSize.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/recovery/RelocationSourceMetrics.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/recovery/RelocationSourceMetrics.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/recovery/StartRelocationResponse.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/recovery/StartRelocationResponse.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/recovery/metering/StatelessRecoveryMetricsCollector.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/recovery/metering/StatelessRecoveryMetricsCollector.java)
- [x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/engine/IndexEngineTests.java](x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/engine/IndexEngineTests.java)
- [x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/memory/HeapMemoryUsageTests.java](x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/memory/HeapMemoryUsageTests.java)
- [x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/recovery/StartRelocationResponseSerializationTests.java](x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/recovery/StartRelocationResponseSerializationTests.java)
- [x-pack/qa/rolling-upgrade-multi-cluster/build.gradle](x-pack/qa/rolling-upgrade-multi-cluster/build.gradle)
- [x-pack/qa/rolling-upgrade-multi-cluster/src/javaRestTest/java/org/elasticsearch/upgrades/AbstractMultiClusterUpgradeTestCase.java](x-pack/qa/rolling-upgrade-multi-cluster/src/javaRestTest/java/org/elasticsearch/upgrades/AbstractMultiClusterUpgradeTestCase.java)
- [x-pack/qa/rolling-upgrade-multi-cluster/src/javaRestTest/java/org/elasticsearch/upgrades/CcrRollingUpgradeIT.java](x-pack/qa/rolling-upgrade-multi-cluster/src/javaRestTest/java/org/elasticsearch/upgrades/CcrRollingUpgradeIT.java)

</details>



Elasticsearch is a distributed search and analytics engine built on Apache Lucene. The codebase implements a highly available cluster architecture where multiple nodes coordinate via Raft-based consensus to provide horizontal scalability, fault tolerance, and real-time indexing and search capabilities.

## Core Architecture

Each Elasticsearch node runs a `Node` instance [server/src/main/java/org/elasticsearch/node/Node.java:120]() that orchestrates all subsystems:

- **Cluster Coordination** - `Coordinator` [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:26]() implements Raft-like consensus for master election and cluster state distribution.
- **Query Execution** - Multiple engines including ESQL (the most complex subsystem), `SearchService` [server/src/main/java/org/elasticsearch/node/Node.java:83](), and kNN vector search.
- **Data Storage** - `IndexShard` [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:163]() manages Lucene index lifecycle via `Engine` [server/src/main/java/org/elasticsearch/index/engine/Engine.java:137]() abstractions.
- **Snapshot/Restore** - `SnapshotsService` [server/src/main/java/org/elasticsearch/node/Node.java:85]() orchestrates distributed backup operations.
- **Security** - Authentication and authorization managed through modules like `x-pack/plugin/security`.

## Related Pages

This overview introduces Elasticsearch's distributed architecture. For detailed subsystem documentation:

- [Getting Started (Build, Run, Test)](#1.1) - Help new contributors get a local dev environment working, covering the Gradle build and testing frameworks.
- [Repository Layout and Module Map](#1.2) - Explain top-level directories (`server/`, `modules/`, `x-pack/`, `libs/`) and repository navigation.
- [Configuration and State Management](#2) - `ClusterState`, `Metadata`, and version management.
- [Node and Cluster Coordination](#3) - `Node` construction, `PluginsService`, and the `Coordinator` consensus protocol.
- [Core Storage and Indexing](#4) - `IndexShard`, `InternalEngine`, `Translog`, and field mapping systems.
- [ESQL Query Processing](#5) - ESQL parser, optimizer, and distributed execution engine.
- [Security Framework](#6) - RBAC, API keys, service accounts, and authorization.
- [Search and Query Execution](#7) - The search request pipeline, aggregations, and specialized queries.
- [Machine Learning and Inference](#8) - Trained model deployment and the Inference API.
- [Snapshots and Repository Layer](#9) - Snapshot services and cloud storage backends (S3, GCS, Azure).
- [Development Infrastructure](#10) - Build logic, BWC testing, and runtime libraries.

## System Architecture

Elasticsearch implements a layered architecture where REST and transport clients interface with query engines, which coordinate through cluster state management to execute operations on data stored in `IndexShard` instances backed by Lucene.

### High-Level System Layers and Key Components

```mermaid
graph TB
    subgraph "Client Interfaces"
        REST["REST APIs<br/>RestController"]
        Transport["Transport Protocol<br/>TransportService"]
    end
    
    subgraph "Query Processing Layer"
        ESQL["ES|QL Query Engine<br/>EsqlSession"]
        StandardQuery["Standard Query DSL<br/>SearchService"]
        KNN["kNN Vector Search<br/>DenseVectorFieldMapper"]
    end
    
    subgraph "Coordination Layer"
        NodeMgmt["Node Management<br/>Node.java"]
        Coord["Cluster Coordinator<br/>Coordinator"]
        ClusterStateMgmt["ClusterState & Metadata<br/>IndicesClusterStateService"]
    end
    
    subgraph "Data Management Layer"
        IndexShardComp["IndexShard<br/>IndexShard.java"]
        EngineComp["Engine<br/>InternalEngine"]
        TranslogComp["Translog<br/>durability WAL"]
    end
    
    subgraph "Storage & Recovery"
        SnapshotComp["Snapshot System<br/>SnapshotsService"]
        RepoMgmt["Repository Management<br/>BlobStoreRepository"]
        Recovery["Shard Recovery<br/>PeerRecoverySourceService"]
    end
    
    REST --> ESQL
    REST --> StandardQuery
    Transport --> StandardQuery
    
    ESQL --> Coord
    StandardQuery --> Coord
    
    NodeMgmt --> Coord
    Coord --> ClusterStateMgmt
    ClusterStateMgmt --> IndexShardComp
    
    IndexShardComp --> EngineComp
    IndexShardComp --> TranslogComp
    
    IndexShardComp --> SnapshotComp
    IndexShardComp --> Recovery
    SnapshotComp --> RepoMgmt
```

**Sources:** [server/src/main/java/org/elasticsearch/node/Node.java:120](), [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:163](), [server/src/main/java/org/elasticsearch/index/engine/Engine.java:137](), [server/src/main/java/org/elasticsearch/indices/cluster/IndicesClusterStateService.java:112](), [docs/internal/DistributedArchitectureGuide.md:5-9]()

---

## Node Lifecycle and Initialization

Each Elasticsearch process is a `Node` that initializes through a bootstrap process. The `Node` class orchestrates the lifecycle of all internal services, from networking to storage engines.

### Node Construction and Startup Flow

```mermaid
graph TB
    NodeInit["new Node(Environment, Plugins)"] --> Plugins["PluginsService<br/>Load modules & plugins"]
    Plugins --> ThreadPoolInit["ThreadPool.java<br/>Init executors"]
    ThreadPoolInit --> ResourceWatcher["ResourceWatcherService"]
    ResourceWatcher --> ServiceInit["Initialize Services<br/>Search, Script, Ingest"]
    ServiceInit --> ClusterCoord["Coordinator.java<br/>Election & Joining"]
    ClusterCoord --> TransportStart["TransportService.start()"]
    TransportStart --> IndicesStart["IndicesService.start()"]
    IndicesStart --> HttpStart["HttpServerTransport.start()"]
    HttpStart --> Running["Node Running"]
```

The node construction process involves:
1. **Environment Setup** - Loading settings and initializing the `PluginsService` [server/src/main/java/org/elasticsearch/node/Node.java:78]().
2. **Threading** - Initializing the `ThreadPool` [server/src/main/java/org/elasticsearch/node/Node.java:88]() with specialized executors for search, write, and management tasks.
3. **Service Discovery** - Creating core services like `IndicesService` [server/src/main/java/org/elasticsearch/node/Node.java:60]() and `SearchService` [server/src/main/java/org/elasticsearch/node/Node.java:83]().
4. **Coordination** - Setting up the `Coordinator` [server/src/main/java/org/elasticsearch/node/Node.java:26]() to manage cluster formation.

**Sources:** [server/src/main/java/org/elasticsearch/node/Node.java:120-150](), [docs/internal/DistributedArchitectureGuide.md:90-99]()

---

## Data Flow Through the System

The index path stretches from the user REST command through shard routing down to each individual shard's storage engine.

### Indexing and Search Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant REST as "REST Layer"
    participant Transport as "TransportAction"
    participant Coord as "Coordinator Node"
    participant Shard as "IndexShard"
    participant Engine as "InternalEngine"
    participant Lucene
    
    rect rgb(240, 240, 240)
        Note over Client,Lucene: INDEXING FLOW
        Client->>REST: POST /index/_doc
        REST->>Transport: TransportBulkAction
        Transport->>Coord: Route to Primary Shard
        Coord->>Shard: applyIndexOperationOnPrimary
        Shard->>Engine: index(operation)
        Engine->>Lucene: IndexWriter.addDocument
        Engine->>Engine: Translog.add
    end
    
    rect rgb(250, 250, 250)
        Note over Client,Lucene: SEARCH FLOW
        Client->>REST: GET /index/_search
        REST->>Transport: TransportSearchAction
        Transport->>Coord: Fan-out to Shards
        Coord->>Shard: SearchService.executeQueryPhase
        Shard->>Engine: acquireSearcher
        Engine->>Lucene: IndexSearcher.search
        Lucene-->>Coord: Results (TopDocs)
        Coord-->>Client: Merged SearchResponse
    end
```

**Flow Descriptions:**
1. **Indexing** - Requests enter via `Netty4HttpServerTransport` [docs/internal/DistributedArchitectureGuide.md:101](), are parsed by a `RestHandler`, and converted to a `TransportRequest`. The primary shard executes the write via `InternalEngine` [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:153](), which ensures durability via the `Translog` [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:110]().
2. **Search** - Requests are coordinated by `TransportSearchAction`. The query phase is executed on shards, and the fetch phase retrieves document content. `IndexShard` manages the `Engine` to provide a consistent view of the data.

**Sources:** [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:163](), [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:153](), [docs/internal/DistributedArchitectureGuide.md:5-9](), [docs/internal/DistributedArchitectureGuide.md:90-99]()

---

## Major Subsystems

### Storage and Engine
The `IndexShard` [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:163]() is the unit of data management. It delegates to an `Engine` implementation:
- `InternalEngine`: The primary read/write engine using Lucene `IndexWriter` [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:20]().
- `ReadOnlyEngine`: A lightweight engine for shards that do not accept writes [server/src/main/java/org/elasticsearch/index/engine/ReadOnlyEngine.java:1]().
- `FrozenEngine`: Optimized for searchable snapshots [x-pack/plugin/core/src/main/java/org/elasticsearch/index/engine/frozen/FrozenEngine.java:1]().

### Networking and Transport
Elasticsearch uses two networking stacks:
- **HTTP**: For external client communication, implemented via `Netty4HttpServerTransport` [docs/internal/DistributedArchitectureGuide.md:101]().
- **Transport**: A custom TCP binary protocol for node-to-node communication [docs/internal/DistributedArchitectureGuide.md:107]().

**Sources:** [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:163](), [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:153](), [docs/internal/DistributedArchitectureGuide.md:107-115]()

---

