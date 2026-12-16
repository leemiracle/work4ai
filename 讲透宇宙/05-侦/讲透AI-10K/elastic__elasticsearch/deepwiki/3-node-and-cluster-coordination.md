<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 3 Node and Cluster Coordination · fetched 2026-11-19 -->

# Node and Cluster Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/MrjarPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/MrjarPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/TestUtil.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/TestUtil.java)
- [build-tools-internal/src/main/resources/forbidden/es-server-signatures.txt](build-tools-internal/src/main/resources/forbidden/es-server-signatures.txt)
- [build-tools/src/main/java/org/elasticsearch/gradle/test/GradleTestPolicySetupPlugin.java](build-tools/src/main/java/org/elasticsearch/gradle/test/GradleTestPolicySetupPlugin.java)
- [distribution/tools/java-version-checker/build.gradle](distribution/tools/java-version-checker/build.gradle)
- [distribution/tools/java-version-checker/src/main/java/org/elasticsearch/tools/java_version_checker/JavaVersionChecker.java](distribution/tools/java-version-checker/src/main/java/org/elasticsearch/tools/java_version_checker/JavaVersionChecker.java)
- [distribution/tools/server-cli/src/main/java/org/elasticsearch/server/cli/SystemJvmOptions.java](distribution/tools/server-cli/src/main/java/org/elasticsearch/server/cli/SystemJvmOptions.java)
- [distribution/tools/server-cli/src/test/java/org/elasticsearch/server/cli/JvmOptionsParserTests.java](distribution/tools/server-cli/src/test/java/org/elasticsearch/server/cli/JvmOptionsParserTests.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/EntitlementBootstrap.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/EntitlementBootstrap.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/HardcodedEntitlements.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/HardcodedEntitlements.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/initialization/EntitlementInitialization.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/initialization/EntitlementInitialization.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTree.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTree.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookup.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookup.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookupImpl.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookupImpl.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyManager.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyManager.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyParser.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyParser.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlement.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlement.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/bootstrap/FilesEntitlementsValidationTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/bootstrap/FilesEntitlementsValidationTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTreeTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTreeTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyManagerTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyManagerTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserFailureTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserFailureTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlementTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlementTests.java)
- [libs/native/build.gradle](libs/native/build.gradle)
- [libs/native/src/test/java/org/elasticsearch/nativeaccess/VectorSystemPropertyTests.java](libs/native/src/test/java/org/elasticsearch/nativeaccess/VectorSystemPropertyTests.java)
- [libs/ssl-config/build.gradle](libs/ssl-config/build.gradle)
- [libs/ssl-config/src/main/java/module-info.java](libs/ssl-config/src/main/java/module-info.java)
- [modules/repository-url/src/main/java/org/elasticsearch/common/blobstore/url/URLBlobStore.java](modules/repository-url/src/main/java/org/elasticsearch/common/blobstore/url/URLBlobStore.java)
- [modules/repository-url/src/test/java/org/elasticsearch/repositories/url/URLRepositoryTests.java](modules/repository-url/src/test/java/org/elasticsearch/repositories/url/URLRepositoryTests.java)
- [plugins/repository-hdfs/src/main/java/org/elasticsearch/repositories/hdfs/HdfsBlobStore.java](plugins/repository-hdfs/src/main/java/org/elasticsearch/repositories/hdfs/HdfsBlobStore.java)
- [plugins/store-smb/src/main/plugin-metadata/entitlement-policy.yaml](plugins/store-smb/src/main/plugin-metadata/entitlement-policy.yaml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/indices.delete/10_basic.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/indices.delete/10_basic.yml)
- [server/src/internalClusterTest/java/org/elasticsearch/cluster/coordination/NodeJoiningIT.java](server/src/internalClusterTest/java/org/elasticsearch/cluster/coordination/NodeJoiningIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/features/ClusterFeaturesIT.java](server/src/internalClusterTest/java/org/elasticsearch/features/ClusterFeaturesIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/repositories/SnapshotMetricsIT.java](server/src/internalClusterTest/java/org/elasticsearch/repositories/SnapshotMetricsIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryCleanupIT.java](server/src/internalClusterTest/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryCleanupIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/CloneSnapshotIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/CloneSnapshotIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/ConcurrentSnapshotsIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/ConcurrentSnapshotsIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/CorruptedBlobStoreRepositoryIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/CorruptedBlobStoreRepositoryIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/DedicatedClusterSnapshotRestoreIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/DedicatedClusterSnapshotRestoreIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/RepositoriesIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/RepositoriesIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/SharedClusterSnapshotRestoreIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/SharedClusterSnapshotRestoreIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShardsServiceIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShardsServiceIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShutdownIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShutdownIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotStressTestsIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotStressTestsIT.java)
- [server/src/main/java/org/elasticsearch/action/admin/cluster/repositories/cleanup/TransportCleanupRepositoryAction.java](server/src/main/java/org/elasticsearch/action/admin/cluster/repositories/cleanup/TransportCleanupRepositoryAction.java)
- [server/src/main/java/org/elasticsearch/bootstrap/Bootstrap.java](server/src/main/java/org/elasticsearch/bootstrap/Bootstrap.java)
- [server/src/main/java/org/elasticsearch/bootstrap/BootstrapChecks.java](server/src/main/java/org/elasticsearch/bootstrap/BootstrapChecks.java)
- [server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java](server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java)
- [server/src/main/java/org/elasticsearch/cluster/ClusterFeatures.java](server/src/main/java/org/elasticsearch/cluster/ClusterFeatures.java)
- [server/src/main/java/org/elasticsearch/cluster/RepositoryCleanupInProgress.java](server/src/main/java/org/elasticsearch/cluster/RepositoryCleanupInProgress.java)
- [server/src/main/java/org/elasticsearch/cluster/SnapshotDeletionsInProgress.java](server/src/main/java/org/elasticsearch/cluster/SnapshotDeletionsInProgress.java)
- [server/src/main/java/org/elasticsearch/cluster/SnapshotsInProgress.java](server/src/main/java/org/elasticsearch/cluster/SnapshotsInProgress.java)
- [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java](server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java)
- [server/src/main/java/org/elasticsearch/cluster/coordination/JoinHelper.java](server/src/main/java/org/elasticsearch/cluster/coordination/JoinHelper.java)
- [server/src/main/java/org/elasticsearch/cluster/coordination/NodeJoinExecutor.java](server/src/main/java/org/elasticsearch/cluster/coordination/NodeJoinExecutor.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexService.java](server/src/main/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexService.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDecider.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDecider.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/BlobStore.java](server/src/main/java/org/elasticsearch/common/blobstore/BlobStore.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/DeleteResult.java](server/src/main/java/org/elasticsearch/common/blobstore/DeleteResult.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/fs/FsBlobStore.java](server/src/main/java/org/elasticsearch/common/blobstore/fs/FsBlobStore.java)
- [server/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunner.java](server/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunner.java)
- [server/src/main/java/org/elasticsearch/common/util/concurrent/ThrottledTaskRunner.java](server/src/main/java/org/elasticsearch/common/util/concurrent/ThrottledTaskRunner.java)
- [server/src/main/java/org/elasticsearch/discovery/DiscoveryModule.java](server/src/main/java/org/elasticsearch/discovery/DiscoveryModule.java)
- [server/src/main/java/org/elasticsearch/features/FeatureData.java](server/src/main/java/org/elasticsearch/features/FeatureData.java)
- [server/src/main/java/org/elasticsearch/features/FeatureService.java](server/src/main/java/org/elasticsearch/features/FeatureService.java)
- [server/src/main/java/org/elasticsearch/features/FeatureSpecification.java](server/src/main/java/org/elasticsearch/features/FeatureSpecification.java)
- [server/src/main/java/org/elasticsearch/features/NodeFeature.java](server/src/main/java/org/elasticsearch/features/NodeFeature.java)
- [server/src/main/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatus.java](server/src/main/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatus.java)
- [server/src/main/java/org/elasticsearch/node/NodeConstruction.java](server/src/main/java/org/elasticsearch/node/NodeConstruction.java)
- [server/src/main/java/org/elasticsearch/node/PluginServiceInstances.java](server/src/main/java/org/elasticsearch/node/PluginServiceInstances.java)
- [server/src/main/java/org/elasticsearch/plugins/Plugin.java](server/src/main/java/org/elasticsearch/plugins/Plugin.java)
- [server/src/main/java/org/elasticsearch/plugins/internal/SettingsExtension.java](server/src/main/java/org/elasticsearch/plugins/internal/SettingsExtension.java)
- [server/src/main/java/org/elasticsearch/repositories/FinalizeSnapshotContext.java](server/src/main/java/org/elasticsearch/repositories/FinalizeSnapshotContext.java)
- [server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContext.java](server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContext.java)
- [server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContextFactory.java](server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContextFactory.java)
- [server/src/main/java/org/elasticsearch/repositories/RepositoriesModule.java](server/src/main/java/org/elasticsearch/repositories/RepositoriesModule.java)
- [server/src/main/java/org/elasticsearch/repositories/RepositoriesService.java](server/src/main/java/org/elasticsearch/repositories/RepositoriesService.java)
- [server/src/main/java/org/elasticsearch/repositories/RepositoryData.java](server/src/main/java/org/elasticsearch/repositories/RepositoryData.java)
- [server/src/main/java/org/elasticsearch/repositories/ShardGenerations.java](server/src/main/java/org/elasticsearch/repositories/ShardGenerations.java)
- [server/src/main/java/org/elasticsearch/repositories/SnapshotMetrics.java](server/src/main/java/org/elasticsearch/repositories/SnapshotMetrics.java)
- [server/src/main/java/org/elasticsearch/repositories/SnapshotShardContext.java](server/src/main/java/org/elasticsearch/repositories/SnapshotShardContext.java)
- [server/src/main/java/org/elasticsearch/repositories/SnapshotShardContextFactory.java](server/src/main/java/org/elasticsearch/repositories/SnapshotShardContextFactory.java)
- [server/src/main/java/org/elasticsearch/repositories/SnapshotShardContextHelper.java](server/src/main/java/org/elasticsearch/repositories/SnapshotShardContextHelper.java)
- [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java](server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java)
- [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreSnapshotMetrics.java](server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreSnapshotMetrics.java)
- [server/src/main/java/org/elasticsearch/repositories/blobstore/ShardSnapshotTaskRunner.java](server/src/main/java/org/elasticsearch/repositories/blobstore/ShardSnapshotTaskRunner.java)
- [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java](server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java)
- [server/src/main/java/org/elasticsearch/snapshots/SnapshotShutdownProgressTracker.java](server/src/main/java/org/elasticsearch/snapshots/SnapshotShutdownProgressTracker.java)
- [server/src/main/java/org/elasticsearch/snapshots/SnapshotState.java](server/src/main/java/org/elasticsearch/snapshots/SnapshotState.java)
- [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java](server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java)
- [server/src/main/java/org/elasticsearch/snapshots/TransportUpdateSnapshotStatusAction.java](server/src/main/java/org/elasticsearch/snapshots/TransportUpdateSnapshotStatusAction.java)
- [server/src/test/java/org/elasticsearch/action/admin/cluster/repositories/reservedstate/ReservedRepositoryActionTests.java](server/src/test/java/org/elasticsearch/action/admin/cluster/repositories/reservedstate/ReservedRepositoryActionTests.java)
- [server/src/test/java/org/elasticsearch/bootstrap/BootstrapChecksTests.java](server/src/test/java/org/elasticsearch/bootstrap/BootstrapChecksTests.java)
- [server/src/test/java/org/elasticsearch/cluster/ClusterSnapshotStatsTests.java](server/src/test/java/org/elasticsearch/cluster/ClusterSnapshotStatsTests.java)
- [server/src/test/java/org/elasticsearch/cluster/RepositoryCleanupInProgressTests.java](server/src/test/java/org/elasticsearch/cluster/RepositoryCleanupInProgressTests.java)
- [server/src/test/java/org/elasticsearch/cluster/SnapshotDeletionsInProgressTests.java](server/src/test/java/org/elasticsearch/cluster/SnapshotDeletionsInProgressTests.java)
- [server/src/test/java/org/elasticsearch/cluster/coordination/AtomicRegisterCoordinatorTests.java](server/src/test/java/org/elasticsearch/cluster/coordination/AtomicRegisterCoordinatorTests.java)
- [server/src/test/java/org/elasticsearch/cluster/coordination/CoordinatorVotingConfigurationTests.java](server/src/test/java/org/elasticsearch/cluster/coordination/CoordinatorVotingConfigurationTests.java)
- [server/src/test/java/org/elasticsearch/cluster/coordination/JoinHelperTests.java](server/src/test/java/org/elasticsearch/cluster/coordination/JoinHelperTests.java)
- [server/src/test/java/org/elasticsearch/cluster/coordination/NodeJoinExecutorTests.java](server/src/test/java/org/elasticsearch/cluster/coordination/NodeJoinExecutorTests.java)
- [server/src/test/java/org/elasticsearch/cluster/coordination/NodeJoinTests.java](server/src/test/java/org/elasticsearch/cluster/coordination/NodeJoinTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexServiceTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexServiceTests.java)
- [server/src/test/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDeciderTests.java](server/src/test/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDeciderTests.java)
- [server/src/test/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerTests.java](server/src/test/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerTests.java)
- [server/src/test/java/org/elasticsearch/common/util/concurrent/PrioritizedThrottledTaskRunnerTests.java](server/src/test/java/org/elasticsearch/common/util/concurrent/PrioritizedThrottledTaskRunnerTests.java)
- [server/src/test/java/org/elasticsearch/discovery/DiscoveryModuleTests.java](server/src/test/java/org/elasticsearch/discovery/DiscoveryModuleTests.java)
- [server/src/test/java/org/elasticsearch/features/FeatureServiceTests.java](server/src/test/java/org/elasticsearch/features/FeatureServiceTests.java)
- [server/src/test/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatusTests.java](server/src/test/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatusTests.java)
- [server/src/test/java/org/elasticsearch/indices/cluster/ClusterStateChanges.java](server/src/test/java/org/elasticsearch/indices/cluster/ClusterStateChanges.java)
- [server/src/test/java/org/elasticsearch/indices/cluster/IndicesClusterStateServiceRandomUpdatesTests.java](server/src/test/java/org/elasticsearch/indices/cluster/IndicesClusterStateServiceRandomUpdatesTests.java)
- [server/src/test/java/org/elasticsearch/repositories/RepositoriesModuleTests.java](server/src/test/java/org/elasticsearch/repositories/RepositoriesModuleTests.java)
- [server/src/test/java/org/elasticsearch/repositories/RepositoryDataTests.java](server/src/test/java/org/elasticsearch/repositories/RepositoryDataTests.java)
- [server/src/test/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryRestoreTests.java](server/src/test/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryRestoreTests.java)
- [server/src/test/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryTests.java](server/src/test/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryTests.java)
- [server/src/test/java/org/elasticsearch/repositories/blobstore/BlobStoreSnapshotMetricsTests.java](server/src/test/java/org/elasticsearch/repositories/blobstore/BlobStoreSnapshotMetricsTests.java)
- [server/src/test/java/org/elasticsearch/repositories/blobstore/ShardSnapshotTaskRunnerTests.java](server/src/test/java/org/elasticsearch/repositories/blobstore/ShardSnapshotTaskRunnerTests.java)
- [server/src/test/java/org/elasticsearch/repositories/fs/FsRepositoryTests.java](server/src/test/java/org/elasticsearch/repositories/fs/FsRepositoryTests.java)
- [server/src/test/java/org/elasticsearch/snapshots/SnapshotResiliencyTests.java](server/src/test/java/org/elasticsearch/snapshots/SnapshotResiliencyTests.java)
- [server/src/test/java/org/elasticsearch/snapshots/SnapshotShardsServiceTests.java](server/src/test/java/org/elasticsearch/snapshots/SnapshotShardsServiceTests.java)
- [server/src/test/java/org/elasticsearch/snapshots/SnapshotShutdownProgressTrackerTests.java](server/src/test/java/org/elasticsearch/snapshots/SnapshotShutdownProgressTrackerTests.java)
- [server/src/test/java/org/elasticsearch/snapshots/SnapshotsInProgressSerializationTests.java](server/src/test/java/org/elasticsearch/snapshots/SnapshotsInProgressSerializationTests.java)
- [server/src/test/java/org/elasticsearch/snapshots/SnapshotsServiceTests.java](server/src/test/java/org/elasticsearch/snapshots/SnapshotsServiceTests.java)
- [test/external-modules/latency-simulating-directory/src/main/java/org/elasticsearch/test/simulatedlatencyrepo/LatencySimulatingBlobStoreRepository.java](test/external-modules/latency-simulating-directory/src/main/java/org/elasticsearch/test/simulatedlatencyrepo/LatencySimulatingBlobStoreRepository.java)
- [test/framework/src/main/java/org/elasticsearch/cluster/coordination/AbstractCoordinatorTestCase.java](test/framework/src/main/java/org/elasticsearch/cluster/coordination/AbstractCoordinatorTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerHelper.java](test/framework/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerHelper.java)
- [test/framework/src/main/java/org/elasticsearch/repositories/AbstractThirdPartyRepositoryTestCase.java](test/framework/src/main/java/org/elasticsearch/repositories/AbstractThirdPartyRepositoryTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreTestUtil.java](test/framework/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreTestUtil.java)
- [test/framework/src/main/java/org/elasticsearch/snapshots/AbstractSnapshotIntegTestCase.java](test/framework/src/main/java/org/elasticsearch/snapshots/AbstractSnapshotIntegTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/snapshots/SnapshotStressTestsHelper.java](test/framework/src/main/java/org/elasticsearch/snapshots/SnapshotStressTestsHelper.java)
- [test/framework/src/main/java/org/elasticsearch/snapshots/mockstore/BlobStoreWrapper.java](test/framework/src/main/java/org/elasticsearch/snapshots/mockstore/BlobStoreWrapper.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotRepository.java](x-pack/plugin/core/src/main/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotRepository.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotShardTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotShardTests.java)
- [x-pack/plugin/old-lucene-versions/src/internalClusterTest/java/org/elasticsearch/xpack/lucene/bwc/AbstractArchiveTestCase.java](x-pack/plugin/old-lucene-versions/src/internalClusterTest/java/org/elasticsearch/xpack/lucene/bwc/AbstractArchiveTestCase.java)
- [x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/cache/full/SearchableSnapshotsPrewarmingIntegTests.java](x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/cache/full/SearchableSnapshotsPrewarmingIntegTests.java)
- [x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/recovery/SearchableSnapshotRecoveryStateIntegrationTests.java](x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/recovery/SearchableSnapshotRecoveryStateIntegrationTests.java)
- [x-pack/plugin/searchable-snapshots/src/main/plugin-metadata/entitlement-policy.yaml](x-pack/plugin/searchable-snapshots/src/main/plugin-metadata/entitlement-policy.yaml)
- [x-pack/plugin/searchable-snapshots/src/test/java/org/elasticsearch/xpack/searchablesnapshots/store/SearchableSnapshotDirectoryTests.java](x-pack/plugin/searchable-snapshots/src/test/java/org/elasticsearch/xpack/searchablesnapshots/store/SearchableSnapshotDirectoryTests.java)
- [x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/ssl/SslEntitlementRestIT.java](x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/ssl/SslEntitlementRestIT.java)
- [x-pack/qa/security-example-spi-extension/src/main/java/org/elasticsearch/example/ExampleSecurityExtension.java](x-pack/qa/security-example-spi-extension/src/main/java/org/elasticsearch/example/ExampleSecurityExtension.java)

</details>



This page documents the lifecycle of Elasticsearch nodes and the distributed coordination mechanisms that enable multiple nodes to form a stable cluster with a single elected master. This includes node startup and initialization, peer discovery, master election using a Raft-like consensus protocol, cluster state publication, and failure detection.

For information about how cluster state and metadata are structured and managed, see [Cluster State and Metadata Management](#2.1). For details on version compatibility across nodes, see [Version Management and Compatibility](#2.2). For the plugin system that extends node functionality, see [Node Lifecycle and Plugin System](#3.1). For details on the specific consensus implementation, see [Cluster Coordination and State Distribution](#3.2).

## Node Construction and Initialization

Elasticsearch node startup is orchestrated by `NodeConstruction`, which performs dependency injection and initializes all core services before the `Node` becomes operational.

### Dependency Injection Flow

```mermaid
graph TB
    prepareConstruction["NodeConstruction.prepareConstruction()"]
    createEnvironment["NodeConstruction.createEnvironment()"]
    pluginsService["PluginsService<br/>Load and initialize plugins"]
    settingsModule["SettingsModule<br/>Validate settings"]
    nodeEnvironment["NodeEnvironment<br/>Node ID and data paths"]
    
    createServices["Create Core Services"]
    telemetry["TelemetryProvider"]
    threadPool["ThreadPool"]
    searchModule["SearchModule"]
    scriptService["ScriptService"]
    analysisRegistry["AnalysisRegistry"]
    
    construct["NodeConstruction.construct()"]
    clusterService["ClusterService"]
    transportService["TransportService"]
    coordinator["Coordinator"]
    indicesService["IndicesService"]
    
    injector["Guice Injector<br/>Final DI container"]
    
    prepareConstruction --> createEnvironment
    createEnvironment --> pluginsService
    pluginsService --> settingsModule
    settingsModule --> nodeEnvironment
    
    nodeEnvironment --> createServices
    createServices --> telemetry
    createServices --> threadPool
    createServices --> searchModule
    createServices --> scriptService
    createServices --> analysisRegistry
    
    analysisRegistry --> construct
    construct --> clusterService
    construct --> transportService
    construct --> coordinator
    construct --> indicesService
    
    construct --> injector
```

**Node Construction and Initialization**

Sources: [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:288-356](), [server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java:169-180]()

The initialization process follows these stages:

| Stage | Component | Purpose |
|-------|-----------|---------|
| 1. Environment Setup | `createEnvironment()` | Merge plugin settings, create final `Environment` [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:310-315]() |
| 2. Plugin Loading | `PluginsService` | Discover and load plugins from classpath and plugins directory [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:320-325]() |
| 3. Settings Validation | `SettingsModule` | Validate all settings from config files and plugins [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:328-335]() |
| 4. Node Environment | `NodeEnvironment` | Create/load node ID, initialize data paths [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:338-345]() |
| 5. Core Services | `construct()` | Initialize transport, cluster service, coordinator, indices service [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:500-650]() |
| 6. Dependency Injection | `Guice Injector` | Wire all dependencies and create lifecycle components [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:1000-1050]() |

Sources: [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:298-356]()

### JVM Startup and Entitlements

Before the `Node` is fully constructed, the JVM undergoes a specialized startup sequence to enforce security entitlements.

```mermaid
sequenceDiagram
    participant Main as Elasticsearch.main()
    participant Agent as EntitlementBootstrap
    participant Init as EntitlementInitialization
    participant Policy as PolicyManager
    
    Main->>Main: initPhase1() (Logging)
    Main->>Main: initPhase2() (Entitlements)
    Main->>Agent: bootstrap()
    Agent->>Policy: createPolicyManager()
    Agent->>Init: initialize()
    Note over Agent: Attach Java Agent via<br/>VirtualMachine.attach()
    Init->>Init: initInstrumentation()
    Note over Init: Install Bytecode Instrumenter
```

**JVM Entitlement Startup**

Sources: [server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java:95-108](), [libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/EntitlementBootstrap.java:67-120](), [libs/entitlement/src/main/java/org/elasticsearch/entitlement/initialization/EntitlementInitialization.java:73-81]()

For details on the security system and bootstrap checks, see [Node Lifecycle and Plugin System](#3.1).

## Cluster Formation and Discovery

Nodes must discover each other and form a cluster. This process involves seed host resolution, peer discovery, and initial configuration.

### Peer Discovery Flow

```mermaid
graph TB
    subgraph "Discovery Configuration"
        seedHosts["DISCOVERY_SEED_HOSTS_SETTING<br/>Configured seed nodes"]
        seedProvider["SeedHostsProvider<br/>Resolve hosts to addresses"]
    end
    
    subgraph "Peer Discovery"
        peerFinder["PeerFinder<br/>Active discovery loop"]
        configuredHostsResolver["SeedHostsResolver<br/>Periodic resolution"]
        handshaking["HandshakingTransportAddressConnector<br/>Establish connections"]
    end
    
    subgraph "Bootstrap Decision"
        clusterBootstrap["ClusterBootstrapService"]
        initialConfig["Initial Voting Configuration"]
        singleNode["Single-node discovery?"]
    end
    
    subgraph "Join Process"
        preVote["PreVoteCollector<br/>Check election viability"]
        election["Start election or join leader"]
    end
    
    seedHosts --> seedProvider
    seedProvider --> configuredHostsResolver
    configuredHostsResolver --> peerFinder
    peerFinder --> handshaking
    handshaking --> clusterBootstrap
    
    clusterBootstrap --> singleNode
    singleNode -->|Yes| initialConfig
    singleNode -->|No| preVote
    initialConfig --> election
    preVote --> election
```

**Peer Discovery and Cluster Formation**

Sources: [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:211-354](), [server/src/main/java/org/elasticsearch/discovery/DiscoveryModule.java:62-191]()

The `PeerFinder` continuously attempts to discover peers by resolving seed hosts via `SeedHostsResolver` and connecting using `HandshakingTransportAddressConnector`.

Sources: [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:288-294]()

## Master Election and Coordinator Modes

The `Coordinator` implements a Raft-like consensus protocol for master election. Each node's coordinator operates in one of three modes: `CANDIDATE`, `LEADER`, or `FOLLOWER`.

### Coordinator Modes

```mermaid
stateDiagram-v2
    [*] --> CANDIDATE: Node starts
    
    CANDIDATE --> LEADER: Win election
    CANDIDATE --> FOLLOWER: Discover higher term
    CANDIDATE --> CANDIDATE: Election timeout
    
    LEADER --> CANDIDATE: Lose quorum
    LEADER --> FOLLOWER: Discover higher term
    
    FOLLOWER --> CANDIDATE: Leader failure detected
    FOLLOWER --> FOLLOWER: Receive cluster state
    
    LEADER --> [*]: Node stops
    CANDIDATE --> [*]: Node stops
    FOLLOWER --> [*]: Node stops
```

**Coordinator Mode Transitions**

Sources: [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:387-409](), [test/framework/src/main/java/org/elasticsearch/cluster/coordination/AbstractCoordinatorTestCase.java:128-130]()

### Election Process

The election follows a two-phase protocol (pre-vote and election) to prevent split-brain scenarios. It is governed by `ElectionStrategy`, which determines node eligibility and quorum constraints.

For details on the Coordinator consensus protocol and state distribution, see [Cluster Coordination and State Distribution](#3.2).

Sources: [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:727-856](), [server/src/main/java/org/elasticsearch/cluster/coordination/ElectionStrategy.java:18-125]()

## Cluster State Publication

Once elected, the master publishes cluster state updates to all nodes using a two-phase commit protocol implemented by `PublicationTransportHandler`.

### Publication Protocol

```mermaid
sequenceDiagram
    participant Master as Master Node<br/>(Coordinator)
    participant PTH as PublicationTransportHandler
    participant Follower as Follower Node
    
    Note over Master: Cluster state change<br/>triggered
    Master->>PTH: newPublicationContext()
    
    Note over PTH: Phase 1: Publish
    PTH->>Follower: PUBLISH_STATE_ACTION<br/>(diff or full state)
    Follower->>Follower: Accept state (term check)
    Follower->>PTH: PublishResponse
    
    alt Quorum achieved
        Note over Master: Phase 2: Commit
        Master->>Master: Mark state as committed
        Master->>Follower: COMMIT_STATE_ACTION
        Follower->>Follower: Apply committed state
        Follower->>Master: Ack
    else Quorum not achieved
        Master->>Master: Publication failed
    end
```

**Two-Phase Cluster State Publication**

Sources: [server/src/main/java/org/elasticsearch/cluster/coordination/PublicationTransportHandler.java:60-252](), [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:477-536]()

The `PublicationTransportHandler` optimizes publication by sending diffs when possible and using compression for serialized state [server/src/main/java/org/elasticsearch/cluster/coordination/PublicationTransportHandler.java:79-155]().

## Failure Detection

Elasticsearch uses bidirectional failure detection to quickly identify and respond to node failures.

### Failure Detection Mechanisms

| Mechanism | Component | Purpose |
|-----------|-----------|---------|
| Leader Check | `LeaderChecker` | Followers ping the leader to ensure it is alive [server/src/main/java/org/elasticsearch/cluster/coordination/LeaderChecker.java]() |
| Follower Check | `FollowersChecker` | The leader pings all followers to ensure they are responsive [server/src/main/java/org/elasticsearch/cluster/coordination/FollowersChecker.java]() |

Sources: [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:402-409]()

## Snapshot and Repository Coordination

While the `Coordinator` manages cluster-wide consensus, the `SnapshotsService` and `SnapshotShardsService` coordinate distributed data protection.

```mermaid
graph LR
    subgraph "Master Node"
        ssService["SnapshotsService<br/>Global coordination"]
        repoService["RepositoriesService<br/>Repository management"]
    end
    
    subgraph "Data Nodes"
        shardService["SnapshotShardsService<br/>Local shard execution"]
        blobRepo["BlobStoreRepository<br/>Storage abstraction"]
    end
    
    ssService --> repoService
    ssService -->|Transport| shardService
    shardService --> blobRepo
```

**Snapshot Coordination Architecture**

Sources: [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java:127-150](), [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java:80-107](), [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:113-133]()

The `SnapshotsService` runs on the master node and manages the lifecycle of snapshots in the cluster state [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java:127-130](). Data nodes use `SnapshotShardsService` to perform actual file uploads to the repository [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java:75-80]().

## Key Settings Reference

### Cluster Formation Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `cluster.name` | `elasticsearch` | Cluster name - must match to join [server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java:24]() |
| `discovery.type` | `multi-node` | Discovery type: `multi-node` or `single-node` [server/src/main/java/org/elasticsearch/discovery/DiscoveryModule.java:67]() |
| `discovery.seed_hosts` | `[]` | Initial nodes to contact for discovery [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:113]() |
| `cluster.initial_master_nodes` | `[]` | Bootstrap voting configuration (first-time only) |

### Election and Publication Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `cluster.publish.timeout` | `30s` | Timeout for cluster state publication [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:131-136]() |
| `cluster.publish.info_timeout` | `10s` | When to log slow publication warning [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:123-128]() |

Sources: [server/src/main/java/org/elasticsearch/cluster/coordination/Coordinator.java:120-145]()

---

