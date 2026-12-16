<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/bwcVersions](.ci/bwcVersions)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [buildSrc/src/main/java/org/opensearch/gradle/JdkDownloadPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/JdkDownloadPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/test/DistroTestPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/test/DistroTestPlugin.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginDependencyNotationTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginDependencyNotationTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginSetupRepositoryTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginSetupRepositoryTests.java)
- [buildSrc/version.properties](buildSrc/version.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/runtime-jdk-provision.gradle](gradle/runtime-jdk-provision.gradle)
- [libs/core/src/main/java/org/opensearch/Version.java](libs/core/src/main/java/org/opensearch/Version.java)
- [plugins/ingest-attachment/build.gradle](plugins/ingest-attachment/build.gradle)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestFromKafkaIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestFromKafkaIT.java)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestPipelineFromKafkaIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/IngestPipelineFromKafkaIT.java)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/KafkaIngestionBaseIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/KafkaIngestionBaseIT.java)
- [plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/RemoteStoreKafkaIT.java](plugins/ingestion-kafka/src/internalClusterTest/java/org/opensearch/plugin/kafka/RemoteStoreKafkaIT.java)
- [plugins/ingestion-kafka/src/test/java/org/opensearch/plugin/kafka/KafkaUtils.java](plugins/ingestion-kafka/src/test/java/org/opensearch/plugin/kafka/KafkaUtils.java)
- [plugins/repository-azure/build.gradle](plugins/repository-azure/build.gradle)
- [plugins/repository-gcs/build.gradle](plugins/repository-gcs/build.gradle)
- [plugins/repository-hdfs/build.gradle](plugins/repository-hdfs/build.gradle)
- [plugins/repository-hdfs/licenses/commons-configuration2-2.15.0.jar.sha1](plugins/repository-hdfs/licenses/commons-configuration2-2.15.0.jar.sha1)
- [plugins/repository-hdfs/src/test/java/org/opensearch/repositories/hdfs/HdfsTests.java](plugins/repository-hdfs/src/test/java/org/opensearch/repositories/hdfs/HdfsTests.java)
- [plugins/transport-reactor-netty4/build.gradle](plugins/transport-reactor-netty4/build.gradle)
- [sandbox/libs/analytics-framework/src/main/java/org/opensearch/analytics/spi/ScalarFunction.java](sandbox/libs/analytics-framework/src/main/java/org/opensearch/analytics/spi/ScalarFunction.java)
- [sandbox/libs/analytics-framework/src/test/java/org/opensearch/analytics/spi/ScalarFunctionTests.java](sandbox/libs/analytics-framework/src/test/java/org/opensearch/analytics/spi/ScalarFunctionTests.java)
- [sandbox/plugins/analytics-backend-datafusion/rust/Cargo.toml](sandbox/plugins/analytics-backend-datafusion/rust/Cargo.toml)
- [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/conv.rs](sandbox/plugins/analytics-backend-datafusion/rust/src/udf/conv.rs)
- [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json.rs](sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json.rs)
- [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json_array.rs](sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json_array.rs)
- [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json_object.rs](sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json_object.rs)
- [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json_valid.rs](sandbox/plugins/analytics-backend-datafusion/rust/src/udf/json_valid.rs)
- [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/mod.rs](sandbox/plugins/analytics-backend-datafusion/rust/src/udf/mod.rs)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/AddSubTimeAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/AddSubTimeAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ComparisonTemporalCoercionAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ComparisonTemporalCoercionAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ConcatVariadicAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ConcatVariadicAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ConvAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ConvAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionAnalyticsBackendPlugin.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionAnalyticsBackendPlugin.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionFragmentConvertor.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionFragmentConvertor.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DateAddSubAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DateAddSubAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DateDiffAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DateDiffAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DivideAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DivideAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/JsonFunctionAdapters.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/JsonFunctionAdapters.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ModAdapter.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/ModAdapter.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/RustUdfDateTimeAdapters.java](sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/RustUdfDateTimeAdapters.java)
- [sandbox/plugins/analytics-backend-datafusion/src/main/resources/opensearch_arithmetic_overloads.yaml](sandbox/plugins/analytics-backend-datafusion/src/main/resources/opensearch_arithmetic_overloads.yaml)
- [sandbox/plugins/analytics-backend-datafusion/src/main/resources/opensearch_scalar_functions.yaml](sandbox/plugins/analytics-backend-datafusion/src/main/resources/opensearch_scalar_functions.yaml)
- [sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/ConcatVariadicAdapterTests.java](sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/ConcatVariadicAdapterTests.java)
- [sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/DateAddSubAdapterTests.java](sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/DateAddSubAdapterTests.java)
- [sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/JsonFunctionAdaptersTests.java](sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/JsonFunctionAdaptersTests.java)
- [sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/MathProjectCapabilitiesTests.java](sandbox/plugins/analytics-backend-datafusion/src/test/java/org/opensearch/be/datafusion/MathProjectCapabilitiesTests.java)
- [sandbox/plugins/analytics-backend-lucene/src/main/java/org/opensearch/be/lucene/merge/LuceneMerger.java](sandbox/plugins/analytics-backend-lucene/src/main/java/org/opensearch/be/lucene/merge/LuceneMerger.java)
- [sandbox/plugins/analytics-backend-lucene/src/test/java/org/opensearch/be/lucene/index/LuceneIndexingExecutionEngineTests.java](sandbox/plugins/analytics-backend-lucene/src/test/java/org/opensearch/be/lucene/index/LuceneIndexingExecutionEngineTests.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeFieldValidationIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeFieldValidationIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeForceMergeIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeForceMergeIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeMergeIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeMergeIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeRelocationFailureIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/CompositeRelocationFailureIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareDFASnapshotBlockingIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareDFASnapshotBlockingIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwarePeerRecoveryIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwarePeerRecoveryIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareReadonlyGetByIdIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareReadonlyGetByIdIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRemoteStoreRecoveryIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRemoteStoreRecoveryIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareReplicationPromotionIT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareReplicationPromotionIT.java)
- [sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRestoreShallowSnapshotV2IT.java](sandbox/plugins/composite-engine/src/internalClusterTest/java/org/opensearch/composite/DataFormatAwareRestoreShallowSnapshotV2IT.java)
- [sandbox/plugins/composite-engine/src/main/java/org/opensearch/composite/CompositeDataFormatPlugin.java](sandbox/plugins/composite-engine/src/main/java/org/opensearch/composite/CompositeDataFormatPlugin.java)
- [sandbox/plugins/composite-engine/src/main/java/org/opensearch/composite/RowIdFieldMapper.java](sandbox/plugins/composite-engine/src/main/java/org/opensearch/composite/RowIdFieldMapper.java)
- [sandbox/plugins/composite-engine/src/main/java/org/opensearch/composite/merge/CompositeMergeExecutor.java](sandbox/plugins/composite-engine/src/main/java/org/opensearch/composite/merge/CompositeMergeExecutor.java)
- [sandbox/plugins/composite-engine/src/test/java/org/opensearch/composite/CompositeDataFormatPluginTests.java](sandbox/plugins/composite-engine/src/test/java/org/opensearch/composite/CompositeDataFormatPluginTests.java)
- [sandbox/plugins/composite-engine/src/test/java/org/opensearch/composite/merge/CompositeMergerTests.java](sandbox/plugins/composite-engine/src/test/java/org/opensearch/composite/merge/CompositeMergerTests.java)
- [sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/BinTimestampSpanIT.java](sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/BinTimestampSpanIT.java)
- [sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/ConcatVariadicIT.java](sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/ConcatVariadicIT.java)
- [sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/DateTimeScalarFunctionsIT.java](sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/DateTimeScalarFunctionsIT.java)
- [sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/JsonBuiltinsIT.java](sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/JsonBuiltinsIT.java)
- [sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/MathScalarFunctionsIT.java](sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/MathScalarFunctionsIT.java)
- [sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/PercentileShortcutIT.java](sandbox/qa/analytics-engine-rest/src/test/java/org/opensearch/analytics/qa/PercentileShortcutIT.java)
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
- [server/src/main/java/org/opensearch/cluster/metadata/IndexMetadata.java](server/src/main/java/org/opensearch/cluster/metadata/IndexMetadata.java)
- [server/src/main/java/org/opensearch/cluster/metadata/IngestionSource.java](server/src/main/java/org/opensearch/cluster/metadata/IngestionSource.java)
- [server/src/main/java/org/opensearch/common/settings/IndexScopedSettings.java](server/src/main/java/org/opensearch/common/settings/IndexScopedSettings.java)
- [server/src/main/java/org/opensearch/index/IndexSettings.java](server/src/main/java/org/opensearch/index/IndexSettings.java)
- [server/src/main/java/org/opensearch/index/engine/DataFormatAwareEngine.java](server/src/main/java/org/opensearch/index/engine/DataFormatAwareEngine.java)
- [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java](server/src/main/java/org/opensearch/index/engine/IngestionEngine.java)
- [server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java](server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java)
- [server/src/main/java/org/opensearch/index/engine/NRTReplicationReaderManager.java](server/src/main/java/org/opensearch/index/engine/NRTReplicationReaderManager.java)
- [server/src/main/java/org/opensearch/index/engine/dataformat/RefreshInput.java](server/src/main/java/org/opensearch/index/engine/dataformat/RefreshInput.java)
- [server/src/main/java/org/opensearch/index/engine/dataformat/merge/MergeHandler.java](server/src/main/java/org/opensearch/index/engine/dataformat/merge/MergeHandler.java)
- [server/src/main/java/org/opensearch/index/engine/dataformat/merge/MergeScheduler.java](server/src/main/java/org/opensearch/index/engine/dataformat/merge/MergeScheduler.java)
- [server/src/main/java/org/opensearch/index/engine/exec/coord/CatalogSnapshotManager.java](server/src/main/java/org/opensearch/index/engine/exec/coord/CatalogSnapshotManager.java)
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
- [server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java](server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/IngestPipelineExecutor.java](server/src/main/java/org/opensearch/indices/pollingingest/IngestPipelineExecutor.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/MessageProcessorRunnable.java](server/src/main/java/org/opensearch/indices/pollingingest/MessageProcessorRunnable.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainer.java](server/src/main/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainer.java)
- [server/src/main/java/org/opensearch/indices/pollingingest/StreamPoller.java](server/src/main/java/org/opensearch/indices/pollingingest/StreamPoller.java)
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
- [server/src/test/java/org/opensearch/cluster/metadata/IngestionSourceTests.java](server/src/test/java/org/opensearch/cluster/metadata/IngestionSourceTests.java)
- [server/src/test/java/org/opensearch/index/IndexSettingsTests.java](server/src/test/java/org/opensearch/index/IndexSettingsTests.java)
- [server/src/test/java/org/opensearch/index/engine/DataFormatAwareEngineTests.java](server/src/test/java/org/opensearch/index/engine/DataFormatAwareEngineTests.java)
- [server/src/test/java/org/opensearch/index/engine/LeafSorterOptimizationTests.java](server/src/test/java/org/opensearch/index/engine/LeafSorterOptimizationTests.java)
- [server/src/test/java/org/opensearch/index/engine/NRTReplicationEngineTests.java](server/src/test/java/org/opensearch/index/engine/NRTReplicationEngineTests.java)
- [server/src/test/java/org/opensearch/index/engine/NRTReplicationReaderManagerTests.java](server/src/test/java/org/opensearch/index/engine/NRTReplicationReaderManagerTests.java)
- [server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeHandlerTests.java](server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeHandlerTests.java)
- [server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeSchedulerOnDrainedTests.java](server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeSchedulerOnDrainedTests.java)
- [server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeSchedulerTests.java](server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeSchedulerTests.java)
- [server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeTests.java](server/src/test/java/org/opensearch/index/engine/dataformat/merge/MergeTests.java)
- [server/src/test/java/org/opensearch/index/engine/exec/coord/CatalogSnapshotManagerTests.java](server/src/test/java/org/opensearch/index/engine/exec/coord/CatalogSnapshotManagerTests.java)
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
- [server/src/test/java/org/opensearch/indices/pollingingest/DefaultStreamPollerTests.java](server/src/test/java/org/opensearch/indices/pollingingest/DefaultStreamPollerTests.java)
- [server/src/test/java/org/opensearch/indices/pollingingest/IngestPipelineExecutorTests.java](server/src/test/java/org/opensearch/indices/pollingingest/IngestPipelineExecutorTests.java)
- [server/src/test/java/org/opensearch/indices/pollingingest/MessageProcessorTests.java](server/src/test/java/org/opensearch/indices/pollingingest/MessageProcessorTests.java)
- [server/src/test/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainerTests.java](server/src/test/java/org/opensearch/indices/pollingingest/PartitionedBlockingQueueContainerTests.java)
- [server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetServiceTests.java](server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetServiceTests.java)
- [server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetTests.java](server/src/test/java/org/opensearch/indices/replication/SegmentReplicationTargetTests.java)
- [server/src/test/java/org/opensearch/repositories/RepositoriesServiceTests.java](server/src/test/java/org/opensearch/repositories/RepositoriesServiceTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreProviderTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreProviderTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryHelperTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryHelperTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryRemoteIndexTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryRemoteIndexTests.java)
- [server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryTests.java](server/src/test/java/org/opensearch/repositories/blobstore/BlobStoreRepositoryTests.java)
- [server/src/test/java/org/opensearch/snapshots/SnapshotsServiceTests.java](server/src/test/java/org/opensearch/snapshots/SnapshotsServiceTests.java)
- [test/fixtures/azure-fixture/build.gradle](test/fixtures/azure-fixture/build.gradle)
- [test/fixtures/gcs-fixture/build.gradle](test/fixtures/gcs-fixture/build.gradle)
- [test/fixtures/hdfs-fixture/build.gradle](test/fixtures/hdfs-fixture/build.gradle)
- [test/fixtures/hdfs-fixture/src/main/java/hdfs/MiniHDFS.java](test/fixtures/hdfs-fixture/src/main/java/hdfs/MiniHDFS.java)
- [test/fixtures/krb5kdc-fixture/build.gradle](test/fixtures/krb5kdc-fixture/build.gradle)
- [test/fixtures/minio-fixture/build.gradle](test/fixtures/minio-fixture/build.gradle)
- [test/fixtures/s3-fixture/build.gradle](test/fixtures/s3-fixture/build.gradle)
- [test/framework/src/main/java/org/opensearch/index/replication/OpenSearchIndexLevelReplicationTestCase.java](test/framework/src/main/java/org/opensearch/index/replication/OpenSearchIndexLevelReplicationTestCase.java)
- [test/framework/src/main/java/org/opensearch/index/shard/IndexShardTestCase.java](test/framework/src/main/java/org/opensearch/index/shard/IndexShardTestCase.java)
- [test/framework/src/main/java/org/opensearch/index/shard/RestoreOnlyRepository.java](test/framework/src/main/java/org/opensearch/index/shard/RestoreOnlyRepository.java)
- [test/framework/src/main/java/org/opensearch/snapshots/AbstractSnapshotIntegTestCase.java](test/framework/src/main/java/org/opensearch/snapshots/AbstractSnapshotIntegTestCase.java)
- [test/framework/src/main/java/org/opensearch/test/store/MockFSDirectoryFactory.java](test/framework/src/main/java/org/opensearch/test/store/MockFSDirectoryFactory.java)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used throughout the OpenSearch project. It is intended to help onboarding engineers navigate the architectural abstractions and system components.

## Core Runtime and Architecture

### Node
The fundamental unit of an OpenSearch cluster. A `Node` instance represents a single running process of OpenSearch.
*   **Implementation**: Defined in `org.opensearch.node.Node` [server/src/main/java/org/opensearch/node/Node.java:33-33]().
*   **Lifecycle**: Managed through the `Lifecycle` class [server/src/main/java/org/opensearch/node/Node.java:104-104]().
*   **Roles**: Nodes are assigned roles such as `cluster_manager`, `data`, or `ingest` via `DiscoveryNodeRole` [server/src/main/java/org/opensearch/node/Node.java:86-86]().

### Shard
A Shard is a horizontal partition of an Index. In the code, `IndexShard` represents the local execution unit of a shard on a specific node.
*   **Implementation**: `org.opensearch.index.shard.IndexShard` [server/src/main/java/org/opensearch/index/shard/IndexShard.java:33-33]().
*   **Routing**: Shards are identified by `ShardId` [server/src/main/java/org/opensearch/index/shard/IndexShard.java:115-117]().
*   **Service**: Managed by `IndicesService` which tracks all shards on a node [server/src/main/java/org/opensearch/index/shard/IndexShard.java:124-124]().

### Engine
The Engine abstraction wraps the Lucene `IndexWriter` and `SearcherManager`, providing the core CRUD and search operations.
*   **InternalEngine**: The default engine for document-based replication.
*   **NRTReplicationEngine**: Used for Segment Replication, where the replica does not perform its own indexing [server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java:46-46]().
*   **IngestionEngine**: Specialized engine for pull-based ingestion [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:39-39]().
*   **ReadOnlyEngine**: An engine used for read-only shards [server/src/main/java/org/opensearch/index/shard/IndexShard.java:145-145]().
*   **DataFormatAwareEngine**: An engine wrapper that delegates operations based on the underlying data format (e.g., Lucene vs Parquet) [server/src/main/java/org/opensearch/index/shard/IndexShard.java:134-134]().

### Cluster State
The metadata that describes the state of the cluster, including node membership, index settings, and shard routing tables.
*   **Management**: Handled by the `Coordinator` [server/src/main/java/org/opensearch/cluster/coordination/Coordinator.java:103-103]() and published to nodes via `RemoteClusterStateService` when remote storage is enabled [server/src/main/java/org/opensearch/gateway/remote/RemoteClusterStateService.java:77-77]().

**Sources**: [server/src/main/java/org/opensearch/node/Node.java:33-104](), [server/src/main/java/org/opensearch/index/shard/IndexShard.java:33-145](), [server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java:46-46](), [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:39-39](), [server/src/main/java/org/opensearch/cluster/coordination/Coordinator.java:103-103]()

---

## Replication and Storage

### Segment Replication (SegRep)
A replication strategy where the primary shard copies its Lucene segments to replica shards, rather than replicas re-indexing every document.
*   **NRTReplicationEngine**: The engine variant used by replicas in SegRep [server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java:46-46]().
*   **SegmentReplicationTarget**: Orchestrates the transfer of segments to the local shard [server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTarget.java:47-47]().
*   **Checkpointing**: Managed via `SegmentReplicationTargetService` to notify replicas of new segments [server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTargetService.java:55-55]().

### Remote Store
A feature allowing shards to persist segments and translogs to durable cloud storage (S3, Azure, GCS).
*   **RemoteSegmentStoreDirectory**: A Lucene `Directory` implementation that interacts with remote storage [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java:55-55]().
*   **RemoteStoreRefreshListener**: A listener that triggers uploads to remote storage upon Lucene refreshes [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:47-47]().
*   **BlobStoreRepository**: Base abstraction for repository plugins (S3, Azure, GCS, HDFS) [server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java:100-100]().

### Translog
The transaction log that records every index/delete operation to ensure durability between Lucene commits.
*   **Translog Manager**: Operations are managed via the `Translog` class and coordinated in `IndexShard` [server/src/main/java/org/opensearch/index/shard/IndexShard.java:152-152]().

### Node to Code Mapping: Replication Logic
The following diagram bridges the conceptual "Segment Replication" to the specific classes responsible for the data flow.

"Segment Replication Architecture"
```mermaid
graph TD
    subgraph "Primary_Shard_Node"
        [InternalEngine] --> [SegmentInfos]
        [SegmentInfos] --> [RemoteStoreRefreshListener]
        [InternalEngine] --> [SegmentReplicationSourceService]
    end

    subgraph "Cloud_Storage_Provider"
        [RemoteSegmentStoreDirectory]
    end

    subgraph "Replica_Shard_Node"
        [NRTReplicationEngine] --> [SegmentReplicationTarget]
        [SegmentReplicationTarget] --> [Store]
    end

    [RemoteStoreRefreshListener] -- "Uploads_Segments" --> [RemoteSegmentStoreDirectory]
    [SegmentReplicationSourceService] -- "Notifies_Replica" --> [SegmentReplicationTarget]
    [SegmentReplicationTarget] -- "Downloads_Segments" --> [RemoteSegmentStoreDirectory]
    [SegmentReplicationTarget] -- "Notifies" --> [NRTReplicationEngine]
```
**Sources**: [server/src/main/java/org/opensearch/index/engine/NRTReplicationEngine.java:46-46](), [server/src/main/java/org/opensearch/index/shard/RemoteStoreRefreshListener.java:47-47](), [server/src/main/java/org/opensearch/indices/replication/SegmentReplicationTarget.java:47-47](), [server/src/main/java/org/opensearch/index/store/RemoteSegmentStoreDirectory.java:55-55]()

---

## Build and Versioning

### BWC (Backward Compatibility)
A system for testing that new versions of OpenSearch can interoperate with older versions.
*   **BWC Versions**: Tracked in `.ci/bwcVersions` [.ci/bwcVersions:1-63]().
*   **Current Version**: The current development version is defined in `buildSrc/version.properties` [buildSrc/version.properties:2-2]() and represented in code by the `Version` class [libs/core/src/main/java/org/opensearch/Version.java:59-59]().

### Gradle buildSrc
The internal Gradle plugins and logic used to build OpenSearch.
*   **Plugins**: Common plugins include `opensearch.java` [test/fixtures/hdfs-fixture/build.gradle:31-31]() and `opensearch.yaml-rest-test` [plugins/repository-azure/build.gradle:38-38]().

**Sources**: [.ci/bwcVersions:1-63](), [buildSrc/version.properties:2-2](), [libs/core/src/main/java/org/opensearch/Version.java:59-59]()

---

## Ingestion and Search

### Ingest Pipeline
A series of processors applied to documents before they are indexed.
*   **Implementation**: Handled by the `IngestService`.
*   **Processors**: Includes plugins like `ingest-attachment` which uses Apache Tika [plugins/ingest-attachment/build.gradle:1-1]().

### Pull-Based Ingestion
A mechanism where OpenSearch pulls data from external sources (e.g., Kafka, Kinesis) instead of receiving pushed documents.
*   **IngestionEngine**: The specialized engine for this mode [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:39-39]().
*   **DefaultStreamPoller**: Polls external sources for new data [server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java:42-42]().

### Code Entity Mapping: Data Ingestion Path
This diagram maps the natural language "Ingestion Path" to the internal classes and transport actions.

"Data Ingestion Code Flow"
```mermaid
graph LR
    subgraph "Transport_Layer"
        [TransportBulkAction] --> [TransportShardBulkAction]
    end

    subgraph "Ingest_Subsystem"
        [TransportShardBulkAction] --> [IngestService]
        [IngestService] --> [Processor]
    end

    subgraph "Storage_Engine"
        [Processor] --> [InternalEngine]
        [InternalEngine] --> [Lucene_IndexWriter]
    end

    subgraph "Pull_Based_Ingestion"
        [DefaultStreamPoller] -- "Polls" --> [IngestionEngine]
        [IngestionEngine] -- "Index" --> [InternalEngine]
    end
```
**Sources**: [server/src/main/java/org/opensearch/index/shard/IndexShard.java:138-142](), [server/src/main/java/org/opensearch/indices/pollingingest/DefaultStreamPoller.java:42-42](), [server/src/main/java/org/opensearch/index/engine/IngestionEngine.java:39-39]()

---

## Settings Hierarchy

OpenSearch uses a tiered settings system to manage configuration at different scopes.

| Setting Type | Scope | Class Pointer |
| :--- | :--- | :--- |
| **ClusterSettings** | Global across the cluster | `org.opensearch.common.settings.ClusterSettings` |
| **IndexScopedSettings** | Specific to an index | `org.opensearch.common.settings.IndexScopedSettings` |
| **IndexSettings** | Immutable snapshot of settings for an index instance | `org.opensearch.index.IndexSettings` [server/src/main/java/org/opensearch/index/shard/IndexShard.java:125-125]() |

**Sources**: [server/src/main/java/org/opensearch/index/shard/IndexShard.java:125-125]()

---

## Sandbox Analytics Framework

Experimental framework for advanced query processing using modern data formats and engines located in `sandbox/`.
*   **Apache Calcite**: Used for query planning and optimization.
*   **DataFusion**: Pluggable backend for analytics execution [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionAnalyticsBackendPlugin.java:72-72]().
*   **Substrait**: Used as the intermediate representation for query plans [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionAnalyticsBackendPlugin.java:92-92]().
*   **Apache Arrow**: Used for high-performance data transport between nodes and backends [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionAnalyticsBackendPlugin.java:11-11]().
*   **Scalar Functions**: Standard operations like `EQUALS`, `PLUS`, `CAST` registered for the analytics engine [sandbox/libs/analytics-framework/src/main/java/org/opensearch/analytics/spi/ScalarFunction.java:23-23]().
*   **Native Bridge**: The interface between Java and the Rust-based DataFusion implementation [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/nativelib/NativeBridge.java:1-1]().

**Sources**: [sandbox/plugins/analytics-backend-datafusion/src/main/java/org/opensearch/be/datafusion/DataFusionAnalyticsBackendPlugin.java:11-92](), [sandbox/libs/analytics-framework/src/main/java/org/opensearch/analytics/spi/ScalarFunction.java:23-23]()

---

## Technical Abbreviations

*   **NRT**: Near Real-Time. Refers to the Lucene refresh cycle where data becomes searchable.
*   **SegRep**: Segment Replication.
*   **BWC**: Backward Compatibility.
*   **PIT**: Point In Time. A search context that allows consistent searching against a fixed state of an index.
*   **WLM**: Workload Management. System for task prioritization and resource fairness.
*   **FIPS**: Federal Information Processing Standards. Build parameters managed via `FipsBuildParams` [plugins/repository-gcs/build.gradle:15-15]().
*   **HDFS**: Hadoop Distributed File System. Supported via the `repository-hdfs` plugin [plugins/repository-hdfs/build.gradle:47-47]().
*   **UDF**: User Defined Function. Supported in the Rust DataFusion backend [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/mod.rs:1-1]().

**Sources**: [plugins/repository-gcs/build.gradle:15-15](), [plugins/repository-hdfs/build.gradle:47-47](), [sandbox/plugins/analytics-backend-datafusion/rust/src/udf/mod.rs:1-1]()