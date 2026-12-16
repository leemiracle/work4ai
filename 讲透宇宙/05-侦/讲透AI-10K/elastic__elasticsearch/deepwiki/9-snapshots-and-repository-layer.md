<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 9 Snapshots and Repository Layer · fetched 2026-11-19 -->

# Snapshots and Repository Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog/154569.yaml](docs/changelog/154569.yaml)
- [docs/reference/elasticsearch/configuration-reference/azure-repository-settings.md](docs/reference/elasticsearch/configuration-reference/azure-repository-settings.md)
- [docs/reference/elasticsearch/configuration-reference/fs-repository-settings.md](docs/reference/elasticsearch/configuration-reference/fs-repository-settings.md)
- [docs/reference/elasticsearch/configuration-reference/gcs-repository-settings.md](docs/reference/elasticsearch/configuration-reference/gcs-repository-settings.md)
- [docs/reference/elasticsearch/configuration-reference/s3-repository-settings.md](docs/reference/elasticsearch/configuration-reference/s3-repository-settings.md)
- [docs/reference/elasticsearch/configuration-reference/snapshot-restore-settings.md](docs/reference/elasticsearch/configuration-reference/snapshot-restore-settings.md)
- [docs/reference/elasticsearch/configuration-reference/source-repository-settings.md](docs/reference/elasticsearch/configuration-reference/source-repository-settings.md)
- [docs/reference/elasticsearch/configuration-reference/url-repository-settings.md](docs/reference/elasticsearch/configuration-reference/url-repository-settings.md)
- [docs/release-notes/known-issues.md](docs/release-notes/known-issues.md)
- [modules/repository-azure/src/internalClusterTest/java/org/elasticsearch/repositories/azure/AzureBlobStoreRepositoryMetricsTests.java](modules/repository-azure/src/internalClusterTest/java/org/elasticsearch/repositories/azure/AzureBlobStoreRepositoryMetricsTests.java)
- [modules/repository-azure/src/internalClusterTest/java/org/elasticsearch/repositories/azure/AzureBlobStoreRepositoryTests.java](modules/repository-azure/src/internalClusterTest/java/org/elasticsearch/repositories/azure/AzureBlobStoreRepositoryTests.java)
- [modules/repository-azure/src/internalClusterTest/java/org/elasticsearch/repositories/azure/AzureStorageCleanupThirdPartyTests.java](modules/repository-azure/src/internalClusterTest/java/org/elasticsearch/repositories/azure/AzureStorageCleanupThirdPartyTests.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureBlobContainer.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureBlobContainer.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureBlobStore.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureBlobStore.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureClientProvider.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureClientProvider.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureRepository.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureRepository.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureRepositoryPlugin.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureRepositoryPlugin.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureRetryingInputStream.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureRetryingInputStream.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureStorageService.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureStorageService.java)
- [modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureStorageSettings.java](modules/repository-azure/src/main/java/org/elasticsearch/repositories/azure/AzureStorageSettings.java)
- [modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AbstractAzureServerTestCase.java](modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AbstractAzureServerTestCase.java)
- [modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AzureBlobContainerRetriesTests.java](modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AzureBlobContainerRetriesTests.java)
- [modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AzureBlobContainerStatsTests.java](modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AzureBlobContainerStatsTests.java)
- [modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AzureSasTokenTests.java](modules/repository-azure/src/test/java/org/elasticsearch/repositories/azure/AzureSasTokenTests.java)
- [modules/repository-azure/src/yamlRestTest/java/org/elasticsearch/repositories/azure/RepositoryAzureClientYamlTestSuiteIT.java](modules/repository-azure/src/yamlRestTest/java/org/elasticsearch/repositories/azure/RepositoryAzureClientYamlTestSuiteIT.java)
- [modules/repository-gcs/build.gradle](modules/repository-gcs/build.gradle)
- [modules/repository-gcs/src/internalClusterTest/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStoreRepositoryTests.java](modules/repository-gcs/src/internalClusterTest/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStoreRepositoryTests.java)
- [modules/repository-gcs/src/internalClusterTest/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageThirdPartyTests.java](modules/repository-gcs/src/internalClusterTest/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageThirdPartyTests.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GcsRepositoryStatsCollector.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GcsRepositoryStatsCollector.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobContainer.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobContainer.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStore.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStore.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageClientSettings.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageClientSettings.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStoragePlugin.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStoragePlugin.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRepository.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRepository.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRetryingInputStream.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRetryingInputStream.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageService.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageService.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/MeteredStorage.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/MeteredStorage.java)
- [modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/StorageOperation.java](modules/repository-gcs/src/main/java/org/elasticsearch/repositories/gcs/StorageOperation.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudBlobStoreTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudBlobStoreTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageAdcTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageAdcTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobContainerRetriesTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobContainerRetriesTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobContainerStatsTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobContainerStatsTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStoreContainerTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStoreContainerTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStoreStorageClassTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageBlobStoreStorageClassTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageClientSettingsTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageClientSettingsTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStoragePluginTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStoragePluginTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRepositorySettingsTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRepositorySettingsTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRetryingInputStreamTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageRetryingInputStreamTests.java)
- [modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageServiceTests.java](modules/repository-gcs/src/test/java/org/elasticsearch/repositories/gcs/GoogleCloudStorageServiceTests.java)
- [modules/repository-s3/qa/build.gradle](modules/repository-s3/qa/build.gradle)
- [modules/repository-s3/qa/insecure-credentials/build.gradle](modules/repository-s3/qa/insecure-credentials/build.gradle)
- [modules/repository-s3/qa/insecure-credentials/src/test/java/org/elasticsearch/repositories/s3/AmazonS3Wrapper.java](modules/repository-s3/qa/insecure-credentials/src/test/java/org/elasticsearch/repositories/s3/AmazonS3Wrapper.java)
- [modules/repository-s3/qa/insecure-credentials/src/test/java/org/elasticsearch/repositories/s3/RepositoryCredentialsTests.java](modules/repository-s3/qa/insecure-credentials/src/test/java/org/elasticsearch/repositories/s3/RepositoryCredentialsTests.java)
- [modules/repository-s3/qa/third-party/build.gradle](modules/repository-s3/qa/third-party/build.gradle)
- [modules/repository-s3/src/internalClusterTest/java/org/elasticsearch/repositories/s3/S3BlobStoreRepositoryMetricsTests.java](modules/repository-s3/src/internalClusterTest/java/org/elasticsearch/repositories/s3/S3BlobStoreRepositoryMetricsTests.java)
- [modules/repository-s3/src/internalClusterTest/java/org/elasticsearch/repositories/s3/S3BlobStoreRepositoryTests.java](modules/repository-s3/src/internalClusterTest/java/org/elasticsearch/repositories/s3/S3BlobStoreRepositoryTests.java)
- [modules/repository-s3/src/internalClusterTest/java/org/elasticsearch/repositories/s3/S3BlobStoreRepositoryTimeoutTests.java](modules/repository-s3/src/internalClusterTest/java/org/elasticsearch/repositories/s3/S3BlobStoreRepositoryTimeoutTests.java)
- [modules/repository-s3/src/javaRestTest/java/org/elasticsearch/repositories/s3/AbstractRepositoryS3RestTestCase.java](modules/repository-s3/src/javaRestTest/java/org/elasticsearch/repositories/s3/AbstractRepositoryS3RestTestCase.java)
- [modules/repository-s3/src/javaRestTest/java/org/elasticsearch/repositories/s3/RepositoryS3ContentIntegrityRestIT.java](modules/repository-s3/src/javaRestTest/java/org/elasticsearch/repositories/s3/RepositoryS3ContentIntegrityRestIT.java)
- [modules/repository-s3/src/javaRestTest/java/org/elasticsearch/repositories/s3/RepositoryS3OverHttpsRestIT.java](modules/repository-s3/src/javaRestTest/java/org/elasticsearch/repositories/s3/RepositoryS3OverHttpsRestIT.java)
- [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobContainer.java](modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobContainer.java)
- [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobStore.java](modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobStore.java)
- [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3ClientSettings.java](modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3ClientSettings.java)
- [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3Repository.java](modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3Repository.java)
- [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3RepositoryPlugin.java](modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3RepositoryPlugin.java)
- [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3RetryingInputStream.java](modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3RetryingInputStream.java)
- [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3Service.java](modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3Service.java)
- [modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/AwsS3ServiceImplTests.java](modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/AwsS3ServiceImplTests.java)
- [modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3BlobContainerRetriesTests.java](modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3BlobContainerRetriesTests.java)
- [modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3BlobStoreContainerTests.java](modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3BlobStoreContainerTests.java)
- [modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3ClientSettingsTests.java](modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3ClientSettingsTests.java)
- [modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3RepositoryTests.java](modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3RepositoryTests.java)
- [modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3RetryingInputStreamTests.java](modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3RetryingInputStreamTests.java)
- [modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3ServiceTests.java](modules/repository-s3/src/test/java/org/elasticsearch/repositories/s3/S3ServiceTests.java)
- [modules/repository-url/src/main/java/org/elasticsearch/common/blobstore/url/URLBlobStore.java](modules/repository-url/src/main/java/org/elasticsearch/common/blobstore/url/URLBlobStore.java)
- [modules/repository-url/src/test/java/org/elasticsearch/common/blobstore/url/URLBlobContainerRetriesTests.java](modules/repository-url/src/test/java/org/elasticsearch/common/blobstore/url/URLBlobContainerRetriesTests.java)
- [modules/repository-url/src/test/java/org/elasticsearch/repositories/url/URLRepositoryTests.java](modules/repository-url/src/test/java/org/elasticsearch/repositories/url/URLRepositoryTests.java)
- [plugins/repository-hdfs/src/main/java/org/elasticsearch/repositories/hdfs/HdfsBlobStore.java](plugins/repository-hdfs/src/main/java/org/elasticsearch/repositories/hdfs/HdfsBlobStore.java)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/indices.delete/10_basic.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/indices.delete/10_basic.yml)
- [server/src/internalClusterTest/java/org/elasticsearch/repositories/SnapshotMetricsIT.java](server/src/internalClusterTest/java/org/elasticsearch/repositories/SnapshotMetricsIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryCleanupIT.java](server/src/internalClusterTest/java/org/elasticsearch/repositories/blobstore/BlobStoreRepositoryCleanupIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/ConcurrentSnapshotsIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/ConcurrentSnapshotsIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/CorruptedBlobStoreRepositoryIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/CorruptedBlobStoreRepositoryIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/DedicatedClusterSnapshotRestoreIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/DedicatedClusterSnapshotRestoreIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/RepositoriesIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/RepositoriesIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/SharedClusterSnapshotRestoreIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/SharedClusterSnapshotRestoreIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShardsServiceIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShardsServiceIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShutdownIT.java](server/src/internalClusterTest/java/org/elasticsearch/snapshots/SnapshotShutdownIT.java)
- [server/src/main/java/org/elasticsearch/action/admin/cluster/repositories/cleanup/TransportCleanupRepositoryAction.java](server/src/main/java/org/elasticsearch/action/admin/cluster/repositories/cleanup/TransportCleanupRepositoryAction.java)
- [server/src/main/java/org/elasticsearch/cluster/SnapshotsInProgress.java](server/src/main/java/org/elasticsearch/cluster/SnapshotsInProgress.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexService.java](server/src/main/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexService.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDecider.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDecider.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/BlobStore.java](server/src/main/java/org/elasticsearch/common/blobstore/BlobStore.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/DeleteResult.java](server/src/main/java/org/elasticsearch/common/blobstore/DeleteResult.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/OperationPurpose.java](server/src/main/java/org/elasticsearch/common/blobstore/OperationPurpose.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/RetryingInputStream.java](server/src/main/java/org/elasticsearch/common/blobstore/RetryingInputStream.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/fs/FsBlobStore.java](server/src/main/java/org/elasticsearch/common/blobstore/fs/FsBlobStore.java)
- [server/src/main/java/org/elasticsearch/common/blobstore/support/AbstractBlobContainer.java](server/src/main/java/org/elasticsearch/common/blobstore/support/AbstractBlobContainer.java)
- [server/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunner.java](server/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunner.java)
- [server/src/main/java/org/elasticsearch/common/util/concurrent/ThrottledTaskRunner.java](server/src/main/java/org/elasticsearch/common/util/concurrent/ThrottledTaskRunner.java)
- [server/src/main/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatus.java](server/src/main/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatus.java)
- [server/src/main/java/org/elasticsearch/node/NodeConstruction.java](server/src/main/java/org/elasticsearch/node/NodeConstruction.java)
- [server/src/main/java/org/elasticsearch/node/PluginServiceInstances.java](server/src/main/java/org/elasticsearch/node/PluginServiceInstances.java)
- [server/src/main/java/org/elasticsearch/plugins/Plugin.java](server/src/main/java/org/elasticsearch/plugins/Plugin.java)
- [server/src/main/java/org/elasticsearch/repositories/FinalizeSnapshotContext.java](server/src/main/java/org/elasticsearch/repositories/FinalizeSnapshotContext.java)
- [server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContext.java](server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContext.java)
- [server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContextFactory.java](server/src/main/java/org/elasticsearch/repositories/LocalPrimarySnapshotShardContextFactory.java)
- [server/src/main/java/org/elasticsearch/repositories/RepositoriesMetrics.java](server/src/main/java/org/elasticsearch/repositories/RepositoriesMetrics.java)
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
- [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java](server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java)
- [server/src/main/java/org/elasticsearch/snapshots/TransportUpdateSnapshotStatusAction.java](server/src/main/java/org/elasticsearch/snapshots/TransportUpdateSnapshotStatusAction.java)
- [server/src/test/java/org/elasticsearch/action/admin/cluster/repositories/reservedstate/ReservedRepositoryActionTests.java](server/src/test/java/org/elasticsearch/action/admin/cluster/repositories/reservedstate/ReservedRepositoryActionTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexServiceTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/MetadataDeleteIndexServiceTests.java)
- [server/src/test/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDeciderTests.java](server/src/test/java/org/elasticsearch/cluster/routing/allocation/decider/SnapshotInProgressAllocationDeciderTests.java)
- [server/src/test/java/org/elasticsearch/common/blobstore/RetryingInputStreamTests.java](server/src/test/java/org/elasticsearch/common/blobstore/RetryingInputStreamTests.java)
- [server/src/test/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerTests.java](server/src/test/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerTests.java)
- [server/src/test/java/org/elasticsearch/common/util/concurrent/PrioritizedThrottledTaskRunnerTests.java](server/src/test/java/org/elasticsearch/common/util/concurrent/PrioritizedThrottledTaskRunnerTests.java)
- [server/src/test/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatusTests.java](server/src/test/java/org/elasticsearch/index/snapshots/IndexShardSnapshotStatusTests.java)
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
- [test/fixtures/azure-fixture/src/main/java/fixture/azure/AzureHttpFixture.java](test/fixtures/azure-fixture/src/main/java/fixture/azure/AzureHttpFixture.java)
- [test/fixtures/azure-fixture/src/main/java/fixture/azure/AzureHttpHandler.java](test/fixtures/azure-fixture/src/main/java/fixture/azure/AzureHttpHandler.java)
- [test/fixtures/azure-fixture/src/main/java/fixture/azure/MockAzureBlobStore.java](test/fixtures/azure-fixture/src/main/java/fixture/azure/MockAzureBlobStore.java)
- [test/fixtures/gcs-fixture/src/main/java/fixture/gcs/GoogleCloudStorageHttpFixture.java](test/fixtures/gcs-fixture/src/main/java/fixture/gcs/GoogleCloudStorageHttpFixture.java)
- [test/fixtures/gcs-fixture/src/main/java/fixture/gcs/GoogleCloudStorageHttpHandler.java](test/fixtures/gcs-fixture/src/main/java/fixture/gcs/GoogleCloudStorageHttpHandler.java)
- [test/fixtures/gcs-fixture/src/main/java/fixture/gcs/MockGcsBlobStore.java](test/fixtures/gcs-fixture/src/main/java/fixture/gcs/MockGcsBlobStore.java)
- [test/fixtures/gcs-fixture/src/main/java/fixture/gcs/MultipartUpload.java](test/fixtures/gcs-fixture/src/main/java/fixture/gcs/MultipartUpload.java)
- [test/fixtures/gcs-fixture/src/test/java/fixture/gcs/GoogleCloudStorageHttpHandlerTests.java](test/fixtures/gcs-fixture/src/test/java/fixture/gcs/GoogleCloudStorageHttpHandlerTests.java)
- [test/fixtures/s3-fixture/src/main/java/fixture/s3/BlobEntry.java](test/fixtures/s3-fixture/src/main/java/fixture/s3/BlobEntry.java)
- [test/fixtures/s3-fixture/src/main/java/fixture/s3/MultipartUpload.java](test/fixtures/s3-fixture/src/main/java/fixture/s3/MultipartUpload.java)
- [test/fixtures/s3-fixture/src/main/java/fixture/s3/S3ConsistencyModel.java](test/fixtures/s3-fixture/src/main/java/fixture/s3/S3ConsistencyModel.java)
- [test/fixtures/s3-fixture/src/main/java/fixture/s3/S3HttpHandler.java](test/fixtures/s3-fixture/src/main/java/fixture/s3/S3HttpHandler.java)
- [test/fixtures/s3-fixture/src/test/java/fixture/s3/S3HttpHandlerTests.java](test/fixtures/s3-fixture/src/test/java/fixture/s3/S3HttpHandlerTests.java)
- [test/framework/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerHelper.java](test/framework/src/main/java/org/elasticsearch/common/util/concurrent/AbstractThrottledTaskRunnerHelper.java)
- [test/framework/src/main/java/org/elasticsearch/http/ResponseInjectingHttpHandler.java](test/framework/src/main/java/org/elasticsearch/http/ResponseInjectingHttpHandler.java)
- [test/framework/src/main/java/org/elasticsearch/repositories/AbstractThirdPartyRepositoryTestCase.java](test/framework/src/main/java/org/elasticsearch/repositories/AbstractThirdPartyRepositoryTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/repositories/blobstore/AbstractBlobContainerRetriesTestCase.java](test/framework/src/main/java/org/elasticsearch/repositories/blobstore/AbstractBlobContainerRetriesTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreTestUtil.java](test/framework/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreTestUtil.java)
- [test/framework/src/main/java/org/elasticsearch/repositories/blobstore/ESMockAPIBasedRepositoryIntegTestCase.java](test/framework/src/main/java/org/elasticsearch/repositories/blobstore/ESMockAPIBasedRepositoryIntegTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/snapshots/AbstractSnapshotIntegTestCase.java](test/framework/src/main/java/org/elasticsearch/snapshots/AbstractSnapshotIntegTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/snapshots/mockstore/BlobStoreWrapper.java](test/framework/src/main/java/org/elasticsearch/snapshots/mockstore/BlobStoreWrapper.java)
- [test/framework/src/main/java/org/elasticsearch/test/fixture/HttpHeaderParser.java](test/framework/src/main/java/org/elasticsearch/test/fixture/HttpHeaderParser.java)
- [test/framework/src/test/java/org/elasticsearch/http/HttpHeaderParserTests.java](test/framework/src/test/java/org/elasticsearch/http/HttpHeaderParserTests.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotRepository.java](x-pack/plugin/core/src/main/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotRepository.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotShardTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/snapshots/sourceonly/SourceOnlySnapshotShardTests.java)
- [x-pack/plugin/old-lucene-versions/src/internalClusterTest/java/org/elasticsearch/xpack/lucene/bwc/AbstractArchiveTestCase.java](x-pack/plugin/old-lucene-versions/src/internalClusterTest/java/org/elasticsearch/xpack/lucene/bwc/AbstractArchiveTestCase.java)
- [x-pack/plugin/repositories-metering-api/qa/azure/src/javaRestTest/java/org/elasticsearch/xpack/repositories/metering/azure/AzureRepositoriesMeteringIT.java](x-pack/plugin/repositories-metering-api/qa/azure/src/javaRestTest/java/org/elasticsearch/xpack/repositories/metering/azure/AzureRepositoriesMeteringIT.java)
- [x-pack/plugin/searchable-snapshots/qa/azure/src/javaRestTest/java/org/elasticsearch/xpack/searchablesnapshots/AzureSearchableSnapshotsIT.java](x-pack/plugin/searchable-snapshots/qa/azure/src/javaRestTest/java/org/elasticsearch/xpack/searchablesnapshots/AzureSearchableSnapshotsIT.java)
- [x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/cache/full/SearchableSnapshotsPrewarmingIntegTests.java](x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/cache/full/SearchableSnapshotsPrewarmingIntegTests.java)
- [x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/recovery/SearchableSnapshotRecoveryStateIntegrationTests.java](x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/recovery/SearchableSnapshotRecoveryStateIntegrationTests.java)
- [x-pack/plugin/searchable-snapshots/src/test/java/org/elasticsearch/xpack/searchablesnapshots/store/SearchableSnapshotDirectoryTests.java](x-pack/plugin/searchable-snapshots/src/test/java/org/elasticsearch/xpack/searchablesnapshots/store/SearchableSnapshotDirectoryTests.java)
- [x-pack/plugin/snapshot-based-recoveries/qa/azure/src/javaRestTest/java/org/elasticsearch/xpack/snapshotbasedrecoveries/recovery/AzureSnapshotBasedRecoveryIT.java](x-pack/plugin/snapshot-based-recoveries/qa/azure/src/javaRestTest/java/org/elasticsearch/xpack/snapshotbasedrecoveries/recovery/AzureSnapshotBasedRecoveryIT.java)
- [x-pack/plugin/snapshot-repo-test-kit/qa/s3/src/javaRestTest/java/org/elasticsearch/repositories/blobstore/testkit/analyze/AbstractS3RepositoryAnalysisRestTestCase.java](x-pack/plugin/snapshot-repo-test-kit/qa/s3/src/javaRestTest/java/org/elasticsearch/repositories/blobstore/testkit/analyze/AbstractS3RepositoryAnalysisRestTestCase.java)
- [x-pack/plugin/snapshot-repo-test-kit/qa/s3/src/javaRestTest/java/org/elasticsearch/repositories/blobstore/testkit/analyze/S3RepositoryAnalysisRestIT.java](x-pack/plugin/snapshot-repo-test-kit/qa/s3/src/javaRestTest/java/org/elasticsearch/repositories/blobstore/testkit/analyze/S3RepositoryAnalysisRestIT.java)
- [x-pack/plugin/snapshot-repo-test-kit/qa/s3/src/javaRestTest/java/org/elasticsearch/repositories/blobstore/testkit/analyze/S3RepositoryAnalysisStrongMpusRestIT.java](x-pack/plugin/snapshot-repo-test-kit/qa/s3/src/javaRestTest/java/org/elasticsearch/repositories/blobstore/testkit/analyze/S3RepositoryAnalysisStrongMpusRestIT.java)

</details>



The Snapshots and Repository layer provides the infrastructure for creating incremental backups of Elasticsearch indices and cluster metadata. It abstracts the underlying storage via a "Blob Store" model, allowing snapshots to be stored on local filesystems or cloud providers like AWS S3, Google Cloud Storage, and Azure.

The system is designed to be highly concurrent, allowing multiple snapshots to run simultaneously against the same repository while maintaining data integrity through a distributed coordination protocol between the master and data nodes [server/src/internalClusterTest/java/org/elasticsearch/snapshots/ConcurrentSnapshotsIT.java:103-103]().

## System Architecture

The snapshot system is split into a coordination layer (running on the master node) and a data transfer layer (running on data nodes).

### Coordination and Metadata
The `SnapshotsService` on the master node manages the lifecycle of a snapshot, from initialization to finalization [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java:127-127](). It tracks the state of all ongoing operations in the `ClusterState` via `SnapshotsInProgress` [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java:33-33](). The master is responsible for updating the global `RepositoryData` which serves as the index of all snapshots in a repository [server/src/main/java/org/elasticsearch/repositories/RepositoryData.java:1-1]().

### Data Transfer
The `SnapshotShardsService` runs on data nodes and is responsible for the actual upload of shard data to the repository [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java:80-80](). It interacts with the `IndexShard` to acquire an `IndexCommit` [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java:14-14]() and streams the Lucene files to the `BlobStoreRepository` using a `ThrottledTaskRunner` to prevent resource exhaustion [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java:140-144]().

### Repository Abstraction
The `BlobStoreRepository` is the primary implementation of the `Repository` interface [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:113-113](). It uses a `BlobStore` abstraction to interact with various storage backends, handling the layout of snapshot metadata and data files. It supports features like rate limiting [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:20-20]() and automatic cleanup of orphaned blobs [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:36-36]().

## Code Entity Map

The following diagram maps the high-level snapshot concepts to the specific classes and services in the codebase.

**Snapshot Execution Flow**
```mermaid
graph TD
    subgraph "Master Node"
        SS["SnapshotsService"]
        SIP["SnapshotsInProgress (ClusterState)"]
        RS["RepositoriesService"]
    end

    subgraph "Data Node"
        SSS["SnapshotShardsService"]
        IS["IndexShard"]
        BSR["BlobStoreRepository"]
    end

    subgraph "Storage Layer"
        BS["BlobStore (S3, GCS, Azure)"]
    end

    SS -- "Updates State" --> SIP
    SIP -- "Triggers Work" --> SSS
    SSS -- "Acquires Commit" --> IS
    SSS -- "Uploads via" --> BSR
    BSR -- "Writes to" --> BS
    RS -- "Manages" --> BSR
```
Sources: [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java:127-127](), [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java:80-80](), [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:113-113](), [server/src/main/java/org/elasticsearch/repositories/RepositoriesService.java:1-1]()

## Core Components

### Snapshot Service and Blob Store
This component handles the incremental nature of snapshots. It uses `RepositoryData` to track which blobs belong to which snapshots and manages the "generations" of metadata to allow concurrent writes without locks [server/src/main/java/org/elasticsearch/repositories/RepositoryData.java:1-1](). The `BlobStoreRepository` also supports a shared cache for searchable snapshots via the `SharedBlobCacheService` [server/src/main/java/org/elasticsearch/node/NodeConstruction.java:26-26]().

For detailed information on the snapshot protocol, metadata versioning, and the shared cache for searchable snapshots, see **[Snapshot Service and Blob Store](#9.1)**.

### Cloud Storage Backends
Elasticsearch provides official plugins for cloud storage. These implementations extend `BlobStore` and `BlobContainer` to translate Elasticsearch's IO operations into cloud-specific API calls.

| Provider | Repository Class | BlobStore Implementation |
| :--- | :--- | :--- |
| **AWS S3** | `S3Repository` | `S3BlobStore` |
| **Google Cloud** | `GoogleCloudStorageRepository` | `GoogleCloudStorageBlobStore` |
| **Azure** | `AzureRepository` | `AzureBlobStore` |

The cloud layer includes complex logic for:
* **Multipart Uploads**: Efficiently uploading large Lucene segments using parts [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobContainer.java:96-98]().
* **Retries**: Tenacious retry logic for transient network failures, including specialized handling for S3 throttling [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobContainerRetriesTests.java:128-131]().
* **Security**: Support for IAM roles and credential management through the `S3Service` [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3Service.java:141-147]().

For details on specific cloud backend implementations and their testing infrastructure (including the S3/GCS/Azure fixtures), see **[Cloud Storage Backends](#9.2)**.

## Data Layout and Persistence

The `BlobStoreRepository` organizes data in the remote store using a specific layout. Metadata files like `index-N` (the `RepositoryData` blob) and `snap-UUID.dat` (snapshot-level metadata) are versioned to ensure consistency [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:96-97]().

**Repository Object Mapping**
```mermaid
graph LR
    subgraph "Repository Root"
        RD["index-N (RepositoryData)"]
        subgraph "Indices Folder"
            subgraph "Index UUID"
                IM["index-metadata-UUID"]
                subgraph "Shard 0"
                    SB["shard-metadata-N"]
                    D1["__data_blob_1"]
                    D2["__data_blob_2"]
                end
            end
        end
        subgraph "Snapshots Folder"
            S1["snap-UUID1.dat"]
            S2["snap-UUID2.dat"]
        end
    end

    RD -- "References" --> S1
    RD -- "References" --> S2
    S1 -- "References" --> IM
    IM -- "References" --> SB
    SB -- "References" --> D1
```
Sources: [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:96-103](), [server/src/main/java/org/elasticsearch/repositories/RepositoryData.java:1-1]()

## Key Files
* `SnapshotsService.java`: The master-node coordinator [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java]().
* `SnapshotShardsService.java`: The data-node worker [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java]().
* `BlobStoreRepository.java`: The base class for all blob-based repositories [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java]().
* `S3BlobStore.java`: AWS S3 specific storage implementation [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobStore.java]().
* `S3HttpHandler.java`: A minimal HTTP handler used in tests to emulate S3 [test/fixtures/s3-fixture/src/main/java/fixture/s3/S3HttpHandler.java:72-72]().

Sources:
* [server/src/main/java/org/elasticsearch/snapshots/SnapshotsService.java:127-141]()
* [server/src/main/java/org/elasticsearch/snapshots/SnapshotShardsService.java:80-106]()
* [server/src/main/java/org/elasticsearch/repositories/blobstore/BlobStoreRepository.java:113-113]()
* [modules/repository-s3/src/main/java/org/elasticsearch/repositories/s3/S3BlobStore.java:66-66]()
* [test/fixtures/s3-fixture/src/main/java/fixture/s3/S3HttpHandler.java:91-105]()

---

