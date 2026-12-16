<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 4 Core Storage and Indexing · fetched 2026-11-19 -->

# Core Storage and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/main/java/org/elasticsearch/benchmark/index/mapper/MapperServiceFactory.java](benchmarks/src/main/java/org/elasticsearch/benchmark/index/mapper/MapperServiceFactory.java)
- [benchmarks/src/main/java/org/elasticsearch/benchmark/search/QueryParserHelperBenchmark.java](benchmarks/src/main/java/org/elasticsearch/benchmark/search/QueryParserHelperBenchmark.java)
- [docs/changelog/152244.yaml](docs/changelog/152244.yaml)
- [docs/changelog/153312.yaml](docs/changelog/153312.yaml)
- [docs/reference/elasticsearch/index-settings/mapping-limit.md](docs/reference/elasticsearch/index-settings/mapping-limit.md)
- [modules/aggregations/src/yamlRestTest/resources/rest-api-spec/test/aggregations/time_series.yml](modules/aggregations/src/yamlRestTest/resources/rest-api-spec/test/aggregations/time_series.yml)
- [modules/data-streams/src/yamlRestTest/resources/rest-api-spec/test/data_stream/190_failure_store_redirection.yml](modules/data-streams/src/yamlRestTest/resources/rest-api-spec/test/data_stream/190_failure_store_redirection.yml)
- [modules/ingest-common/src/main/java/org/elasticsearch/ingest/common/TerminateProcessor.java](modules/ingest-common/src/main/java/org/elasticsearch/ingest/common/TerminateProcessor.java)
- [modules/ingest-common/src/yamlRestTest/resources/rest-api-spec/test/ingest/330_terminate_processor.yml](modules/ingest-common/src/yamlRestTest/resources/rest-api-spec/test/ingest/330_terminate_processor.yml)
- [modules/lang-painless/src/main/java/org/elasticsearch/painless/action/PainlessExecuteAction.java](modules/lang-painless/src/main/java/org/elasticsearch/painless/action/PainlessExecuteAction.java)
- [modules/lang-painless/src/test/java/org/elasticsearch/painless/action/PainlessExecuteApiTests.java](modules/lang-painless/src/test/java/org/elasticsearch/painless/action/PainlessExecuteApiTests.java)
- [modules/mapper-extras/src/main/java/org/elasticsearch/index/mapper/extras/SearchAsYouTypeFieldMapper.java](modules/mapper-extras/src/main/java/org/elasticsearch/index/mapper/extras/SearchAsYouTypeFieldMapper.java)
- [plugins/mapper-annotated-text/src/main/java/org/elasticsearch/index/mapper/annotatedtext/AnnotatedTextFieldMapper.java](plugins/mapper-annotated-text/src/main/java/org/elasticsearch/index/mapper/annotatedtext/AnnotatedTextFieldMapper.java)
- [plugins/mapper-annotated-text/src/test/java/org/elasticsearch/index/mapper/annotatedtext/AnnotatedTextFieldMapperTests.java](plugins/mapper-annotated-text/src/test/java/org/elasticsearch/index/mapper/annotatedtext/AnnotatedTextFieldMapperTests.java)
- [qa/smoke-test-ingest-with-all-dependencies/src/yamlRestTest/resources/rest-api-spec/test/ingest/80_ingest_simulate.yml](qa/smoke-test-ingest-with-all-dependencies/src/yamlRestTest/resources/rest-api-spec/test/ingest/80_ingest_simulate.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/count/30_min_score.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/count/30_min_score.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/logsdb/10_settings.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/logsdb/10_settings.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/logsdb/20_source_mapping.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/logsdb/20_source_mapping.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/100_knn_nested_search.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/100_knn_nested_search.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/110_knn_query_with_filter.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/110_knn_query_with_filter.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/120_knn_query_multiple_shards.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/120_knn_query_multiple_shards.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/130_knn_query_nested_search.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/130_knn_query_nested_search.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/140_knn_query_with_other_queries.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/140_knn_query_with_other_queries.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/160_knn_query_missing_params.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/160_knn_query_missing_params.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/260_knn_lookup_query_builder.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search.vectors/260_knn_lookup_query_builder.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/tsdb/130_position_fields.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/tsdb/130_position_fields.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/tsdb/20_mapping.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/tsdb/20_mapping.yml)
- [server/src/internalClusterTest/java/org/elasticsearch/action/bulk/TransportSimulateBulkActionIT.java](server/src/internalClusterTest/java/org/elasticsearch/action/bulk/TransportSimulateBulkActionIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/index/shard/GlobalCheckpointListenersIT.java](server/src/internalClusterTest/java/org/elasticsearch/index/shard/GlobalCheckpointListenersIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/indices/IndexingMemoryControllerIT.java](server/src/internalClusterTest/java/org/elasticsearch/indices/IndexingMemoryControllerIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/ingest/IngestAsyncProcessorIT.java](server/src/internalClusterTest/java/org/elasticsearch/ingest/IngestAsyncProcessorIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/plugins/internal/XContentMeteringParserDecoratorIT.java](server/src/internalClusterTest/java/org/elasticsearch/plugins/internal/XContentMeteringParserDecoratorIT.java)
- [server/src/main/java/org/elasticsearch/ExceptionsHelper.java](server/src/main/java/org/elasticsearch/ExceptionsHelper.java)
- [server/src/main/java/org/elasticsearch/action/admin/cluster/remote/TransportRemoteInfoAction.java](server/src/main/java/org/elasticsearch/action/admin/cluster/remote/TransportRemoteInfoAction.java)
- [server/src/main/java/org/elasticsearch/action/bulk/BulkFeatures.java](server/src/main/java/org/elasticsearch/action/bulk/BulkFeatures.java)
- [server/src/main/java/org/elasticsearch/action/bulk/BulkOperation.java](server/src/main/java/org/elasticsearch/action/bulk/BulkOperation.java)
- [server/src/main/java/org/elasticsearch/action/bulk/BulkRequestModifier.java](server/src/main/java/org/elasticsearch/action/bulk/BulkRequestModifier.java)
- [server/src/main/java/org/elasticsearch/action/bulk/FailureStoreDocumentConverter.java](server/src/main/java/org/elasticsearch/action/bulk/FailureStoreDocumentConverter.java)
- [server/src/main/java/org/elasticsearch/action/bulk/ShardBatchIndexer.java](server/src/main/java/org/elasticsearch/action/bulk/ShardBatchIndexer.java)
- [server/src/main/java/org/elasticsearch/action/bulk/SimulateBulkRequest.java](server/src/main/java/org/elasticsearch/action/bulk/SimulateBulkRequest.java)
- [server/src/main/java/org/elasticsearch/action/bulk/TransportAbstractBulkAction.java](server/src/main/java/org/elasticsearch/action/bulk/TransportAbstractBulkAction.java)
- [server/src/main/java/org/elasticsearch/action/bulk/TransportBulkAction.java](server/src/main/java/org/elasticsearch/action/bulk/TransportBulkAction.java)
- [server/src/main/java/org/elasticsearch/action/bulk/TransportSimulateBulkAction.java](server/src/main/java/org/elasticsearch/action/bulk/TransportSimulateBulkAction.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/IndexMetadataVerifier.java](server/src/main/java/org/elasticsearch/cluster/metadata/IndexMetadataVerifier.java)
- [server/src/main/java/org/elasticsearch/common/settings/IndexScopedSettings.java](server/src/main/java/org/elasticsearch/common/settings/IndexScopedSettings.java)
- [server/src/main/java/org/elasticsearch/index/IndexMode.java](server/src/main/java/org/elasticsearch/index/IndexMode.java)
- [server/src/main/java/org/elasticsearch/index/IndexSettings.java](server/src/main/java/org/elasticsearch/index/IndexSettings.java)
- [server/src/main/java/org/elasticsearch/index/IndexVersions.java](server/src/main/java/org/elasticsearch/index/IndexVersions.java)
- [server/src/main/java/org/elasticsearch/index/codec/CodecProvider.java](server/src/main/java/org/elasticsearch/index/codec/CodecProvider.java)
- [server/src/main/java/org/elasticsearch/index/codec/CodecService.java](server/src/main/java/org/elasticsearch/index/codec/CodecService.java)
- [server/src/main/java/org/elasticsearch/index/codec/PerFieldFormatSupplier.java](server/src/main/java/org/elasticsearch/index/codec/PerFieldFormatSupplier.java)
- [server/src/main/java/org/elasticsearch/index/engine/Engine.java](server/src/main/java/org/elasticsearch/index/engine/Engine.java)
- [server/src/main/java/org/elasticsearch/index/engine/EngineBatch.java](server/src/main/java/org/elasticsearch/index/engine/EngineBatch.java)
- [server/src/main/java/org/elasticsearch/index/engine/EngineConfig.java](server/src/main/java/org/elasticsearch/index/engine/EngineConfig.java)
- [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java](server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java)
- [server/src/main/java/org/elasticsearch/index/engine/NoOpEngine.java](server/src/main/java/org/elasticsearch/index/engine/NoOpEngine.java)
- [server/src/main/java/org/elasticsearch/index/engine/ReadOnlyEngine.java](server/src/main/java/org/elasticsearch/index/engine/ReadOnlyEngine.java)
- [server/src/main/java/org/elasticsearch/index/mapper/CompletionFieldMapper.java](server/src/main/java/org/elasticsearch/index/mapper/CompletionFieldMapper.java)
- [server/src/main/java/org/elasticsearch/index/mapper/DocumentMapper.java](server/src/main/java/org/elasticsearch/index/mapper/DocumentMapper.java)
- [server/src/main/java/org/elasticsearch/index/mapper/InferenceMetadataFieldsMapper.java](server/src/main/java/org/elasticsearch/index/mapper/InferenceMetadataFieldsMapper.java)
- [server/src/main/java/org/elasticsearch/index/mapper/MapperService.java](server/src/main/java/org/elasticsearch/index/mapper/MapperService.java)
- [server/src/main/java/org/elasticsearch/index/mapper/MappingParserContext.java](server/src/main/java/org/elasticsearch/index/mapper/MappingParserContext.java)
- [server/src/main/java/org/elasticsearch/index/mapper/RoutingFieldMapper.java](server/src/main/java/org/elasticsearch/index/mapper/RoutingFieldMapper.java)
- [server/src/main/java/org/elasticsearch/index/mapper/SourceFieldMapper.java](server/src/main/java/org/elasticsearch/index/mapper/SourceFieldMapper.java)
- [server/src/main/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldMapper.java](server/src/main/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldMapper.java)
- [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java](server/src/main/java/org/elasticsearch/index/shard/IndexShard.java)
- [server/src/main/java/org/elasticsearch/index/shard/ShardFieldStats.java](server/src/main/java/org/elasticsearch/index/shard/ShardFieldStats.java)
- [server/src/main/java/org/elasticsearch/indices/IndexingMemoryController.java](server/src/main/java/org/elasticsearch/indices/IndexingMemoryController.java)
- [server/src/main/java/org/elasticsearch/ingest/CompoundProcessor.java](server/src/main/java/org/elasticsearch/ingest/CompoundProcessor.java)
- [server/src/main/java/org/elasticsearch/ingest/IngestPipelineException.java](server/src/main/java/org/elasticsearch/ingest/IngestPipelineException.java)
- [server/src/main/java/org/elasticsearch/ingest/IngestService.java](server/src/main/java/org/elasticsearch/ingest/IngestService.java)
- [server/src/main/java/org/elasticsearch/plugins/internal/DocumentParsingProvider.java](server/src/main/java/org/elasticsearch/plugins/internal/DocumentParsingProvider.java)
- [server/src/main/java/org/elasticsearch/rest/action/ingest/RestSimulateIngestAction.java](server/src/main/java/org/elasticsearch/rest/action/ingest/RestSimulateIngestAction.java)
- [server/src/main/java/org/elasticsearch/search/vectors/ExactKnnQueryBuilder.java](server/src/main/java/org/elasticsearch/search/vectors/ExactKnnQueryBuilder.java)
- [server/src/main/java/org/elasticsearch/search/vectors/KnnScoreDocQueryBuilder.java](server/src/main/java/org/elasticsearch/search/vectors/KnnScoreDocQueryBuilder.java)
- [server/src/main/java/org/elasticsearch/search/vectors/KnnSearchBuilder.java](server/src/main/java/org/elasticsearch/search/vectors/KnnSearchBuilder.java)
- [server/src/main/java/org/elasticsearch/search/vectors/KnnSearchRequestParser.java](server/src/main/java/org/elasticsearch/search/vectors/KnnSearchRequestParser.java)
- [server/src/main/java/org/elasticsearch/search/vectors/KnnVectorQueryBuilder.java](server/src/main/java/org/elasticsearch/search/vectors/KnnVectorQueryBuilder.java)
- [server/src/main/java/org/elasticsearch/search/vectors/LookupQueryVectorBuilder.java](server/src/main/java/org/elasticsearch/search/vectors/LookupQueryVectorBuilder.java)
- [server/src/main/resources/transport/definitions/referable/lookup_query_vector_builder.csv](server/src/main/resources/transport/definitions/referable/lookup_query_vector_builder.csv)
- [server/src/main/resources/transport/definitions/referable/points_in_shard_mapping_size.csv](server/src/main/resources/transport/definitions/referable/points_in_shard_mapping_size.csv)
- [server/src/test/java/org/elasticsearch/ExceptionsHelperTests.java](server/src/test/java/org/elasticsearch/ExceptionsHelperTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/BulkOperationTests.java](server/src/test/java/org/elasticsearch/action/bulk/BulkOperationTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/BulkRequestModifierTests.java](server/src/test/java/org/elasticsearch/action/bulk/BulkRequestModifierTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/FailureStoreDocumentConverterTests.java](server/src/test/java/org/elasticsearch/action/bulk/FailureStoreDocumentConverterTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/SimulateBulkRequestTests.java](server/src/test/java/org/elasticsearch/action/bulk/SimulateBulkRequestTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/TransportBulkActionIngestTests.java](server/src/test/java/org/elasticsearch/action/bulk/TransportBulkActionIngestTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/TransportBulkActionTests.java](server/src/test/java/org/elasticsearch/action/bulk/TransportBulkActionTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/TransportBulkActionTookTests.java](server/src/test/java/org/elasticsearch/action/bulk/TransportBulkActionTookTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/TransportSimulateBulkActionTests.java](server/src/test/java/org/elasticsearch/action/bulk/TransportSimulateBulkActionTests.java)
- [server/src/test/java/org/elasticsearch/action/search/KnnSearchSingleNodeTests.java](server/src/test/java/org/elasticsearch/action/search/KnnSearchSingleNodeTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/IndexMetadataVerifierTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/IndexMetadataVerifierTests.java)
- [server/src/test/java/org/elasticsearch/index/IndexSettingsTests.java](server/src/test/java/org/elasticsearch/index/IndexSettingsTests.java)
- [server/src/test/java/org/elasticsearch/index/LogsIndexModeTests.java](server/src/test/java/org/elasticsearch/index/LogsIndexModeTests.java)
- [server/src/test/java/org/elasticsearch/index/codec/CodecTests.java](server/src/test/java/org/elasticsearch/index/codec/CodecTests.java)
- [server/src/test/java/org/elasticsearch/index/codec/PerFieldMapperCodecTests.java](server/src/test/java/org/elasticsearch/index/codec/PerFieldMapperCodecTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/InternalEngineTests.java](server/src/test/java/org/elasticsearch/index/engine/InternalEngineTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/NoOpEngineRecoveryTests.java](server/src/test/java/org/elasticsearch/index/engine/NoOpEngineRecoveryTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/NoOpEngineTests.java](server/src/test/java/org/elasticsearch/index/engine/NoOpEngineTests.java)
- [server/src/test/java/org/elasticsearch/index/engine/ReadOnlyEngineTests.java](server/src/test/java/org/elasticsearch/index/engine/ReadOnlyEngineTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/CompletionFieldMapperTests.java](server/src/test/java/org/elasticsearch/index/mapper/CompletionFieldMapperTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/DocumentMapperTests.java](server/src/test/java/org/elasticsearch/index/mapper/DocumentMapperTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/DocumentParserTests.java](server/src/test/java/org/elasticsearch/index/mapper/DocumentParserTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/DynamicFieldsBuilderTests.java](server/src/test/java/org/elasticsearch/index/mapper/DynamicFieldsBuilderTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/FieldCountingTests.java](server/src/test/java/org/elasticsearch/index/mapper/FieldCountingTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/MapperServiceTests.java](server/src/test/java/org/elasticsearch/index/mapper/MapperServiceTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/RoutingFieldMapperTests.java](server/src/test/java/org/elasticsearch/index/mapper/RoutingFieldMapperTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/SkipperSettingsTests.java](server/src/test/java/org/elasticsearch/index/mapper/SkipperSettingsTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/SourceFieldMapperTests.java](server/src/test/java/org/elasticsearch/index/mapper/SourceFieldMapperTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldMapperTests.java](server/src/test/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldMapperTests.java)
- [server/src/test/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldTypeTests.java](server/src/test/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldTypeTests.java)
- [server/src/test/java/org/elasticsearch/index/query/SearchExecutionContextTests.java](server/src/test/java/org/elasticsearch/index/query/SearchExecutionContextTests.java)
- [server/src/test/java/org/elasticsearch/index/shard/IndexShardTests.java](server/src/test/java/org/elasticsearch/index/shard/IndexShardTests.java)
- [server/src/test/java/org/elasticsearch/index/shard/RefreshListenersTests.java](server/src/test/java/org/elasticsearch/index/shard/RefreshListenersTests.java)
- [server/src/test/java/org/elasticsearch/index/shard/ShardFieldStatsTests.java](server/src/test/java/org/elasticsearch/index/shard/ShardFieldStatsTests.java)
- [server/src/test/java/org/elasticsearch/indices/IndexingMemoryControllerTests.java](server/src/test/java/org/elasticsearch/indices/IndexingMemoryControllerTests.java)
- [server/src/test/java/org/elasticsearch/ingest/IngestServiceTests.java](server/src/test/java/org/elasticsearch/ingest/IngestServiceTests.java)
- [server/src/test/java/org/elasticsearch/ingest/SimulateIngestServiceTests.java](server/src/test/java/org/elasticsearch/ingest/SimulateIngestServiceTests.java)
- [server/src/test/java/org/elasticsearch/search/vectors/AbstractKnnVectorQueryBuilderTestCase.java](server/src/test/java/org/elasticsearch/search/vectors/AbstractKnnVectorQueryBuilderTestCase.java)
- [server/src/test/java/org/elasticsearch/search/vectors/ExactKnnQueryBuilderTests.java](server/src/test/java/org/elasticsearch/search/vectors/ExactKnnQueryBuilderTests.java)
- [server/src/test/java/org/elasticsearch/search/vectors/KnnByteVectorQueryBuilderTests.java](server/src/test/java/org/elasticsearch/search/vectors/KnnByteVectorQueryBuilderTests.java)
- [server/src/test/java/org/elasticsearch/search/vectors/KnnFloatVectorQueryBuilderTests.java](server/src/test/java/org/elasticsearch/search/vectors/KnnFloatVectorQueryBuilderTests.java)
- [server/src/test/java/org/elasticsearch/search/vectors/KnnScoreDocQueryBuilderTests.java](server/src/test/java/org/elasticsearch/search/vectors/KnnScoreDocQueryBuilderTests.java)
- [server/src/test/java/org/elasticsearch/search/vectors/KnnSearchBuilderTests.java](server/src/test/java/org/elasticsearch/search/vectors/KnnSearchBuilderTests.java)
- [server/src/test/java/org/elasticsearch/search/vectors/LookupQueryVectorBuilderTests.java](server/src/test/java/org/elasticsearch/search/vectors/LookupQueryVectorBuilderTests.java)
- [test/framework/src/main/java/org/elasticsearch/index/MapperTestUtils.java](test/framework/src/main/java/org/elasticsearch/index/MapperTestUtils.java)
- [test/framework/src/main/java/org/elasticsearch/index/engine/EngineTestCase.java](test/framework/src/main/java/org/elasticsearch/index/engine/EngineTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/index/engine/InternalTestEngine.java](test/framework/src/main/java/org/elasticsearch/index/engine/InternalTestEngine.java)
- [test/framework/src/main/java/org/elasticsearch/index/engine/TranslogHandler.java](test/framework/src/main/java/org/elasticsearch/index/engine/TranslogHandler.java)
- [test/framework/src/main/java/org/elasticsearch/index/mapper/MapperServiceTestCase.java](test/framework/src/main/java/org/elasticsearch/index/mapper/MapperServiceTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/index/shard/IndexShardTestCase.java](test/framework/src/main/java/org/elasticsearch/index/shard/IndexShardTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/test/AbstractQueryVectorBuilderTestCase.java](test/framework/src/main/java/org/elasticsearch/test/AbstractQueryVectorBuilderTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/test/engine/MockInternalEngine.java](test/framework/src/main/java/org/elasticsearch/test/engine/MockInternalEngine.java)
- [x-pack/plugin/ccr/src/main/java/org/elasticsearch/xpack/ccr/action/TransportResumeFollowAction.java](x-pack/plugin/ccr/src/main/java/org/elasticsearch/xpack/ccr/action/TransportResumeFollowAction.java)
- [x-pack/plugin/ccr/src/main/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngine.java](x-pack/plugin/ccr/src/main/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngine.java)
- [x-pack/plugin/ccr/src/test/java/org/elasticsearch/xpack/ccr/action/TransportResumeFollowActionTests.java](x-pack/plugin/ccr/src/test/java/org/elasticsearch/xpack/ccr/action/TransportResumeFollowActionTests.java)
- [x-pack/plugin/ccr/src/test/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngineTests.java](x-pack/plugin/ccr/src/test/java/org/elasticsearch/xpack/ccr/index/engine/FollowingEngineTests.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/index/engine/frozen/FrozenEngine.java](x-pack/plugin/core/src/main/java/org/elasticsearch/index/engine/frozen/FrozenEngine.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/termsenum/action/TransportTermsEnumAction.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/termsenum/action/TransportTermsEnumAction.java)
- [x-pack/plugin/frozen-indices/src/test/java/org/elasticsearch/index/engine/frozen/FrozenEngineTests.java](x-pack/plugin/frozen-indices/src/test/java/org/elasticsearch/index/engine/frozen/FrozenEngineTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticInferenceMetadataFieldsMapperTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticInferenceMetadataFieldsMapperTests.java)
- [x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterSecurityFcActionAuthorizationIT.java](x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterSecurityFcActionAuthorizationIT.java)
- [x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterSecurityRCS1PainlessExecuteIT.java](x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterSecurityRCS1PainlessExecuteIT.java)
- [x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterSecurityRCS2PainlessExecuteIT.java](x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterSecurityRCS2PainlessExecuteIT.java)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/search-business-rules/10_pinned_query.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/search-business-rules/10_pinned_query.yml)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/StatelessConcurrentRefreshIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/StatelessConcurrentRefreshIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/commits/StatelessCommitNotificationsIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/commits/StatelessCommitNotificationsIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessFlushDuringRecoveryIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/recovery/StatelessFlushDuringRecoveryIT.java)
- [x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/reshard/SnapshotsWithReshardingIT.java](x-pack/plugin/stateless/src/internalClusterTest/java/org/elasticsearch/xpack/stateless/reshard/SnapshotsWithReshardingIT.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/IndexEngine.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/IndexEngine.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManager.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManager.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManagerService.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/engine/RefreshManagerService.java)
- [x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/memory/ShardMappingSize.java](x-pack/plugin/stateless/src/main/java/org/elasticsearch/xpack/stateless/memory/ShardMappingSize.java)
- [x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/engine/IndexEngineTests.java](x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/engine/IndexEngineTests.java)
- [x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/memory/HeapMemoryUsageTests.java](x-pack/plugin/stateless/src/test/java/org/elasticsearch/xpack/stateless/memory/HeapMemoryUsageTests.java)

</details>



This page provides an overview of how Elasticsearch stores and indexes data at the shard level. It covers the core storage architecture, including the relationship between index shards, the storage engine, Lucene integration, and the translog, as well as specialized support for vectors and time-series data.

For detailed information about shard lifecycle, engine internals, and Lucene integration, see [Index Shards and Storage Engine](#4.1). For document parsing, dynamic mapping, and field type handling, see [Document Ingestion and Processing](#4.2). For vector indexing and kNN search, see [Dense Vector Indexing and kNN Search](#4.3). For the field mapper hierarchy and columnar data access, see [Field Mapping System](#4.4).

## Architecture Overview

Elasticsearch organizes data in a hierarchical structure from the node level down to individual documents stored in Lucene segments. Each index is partitioned into shards, with each shard represented by an `IndexShard` instance [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:203-448]().

The `IndexShard` is the fundamental unit of data storage and retrieval. Each shard maintains its own storage engine (`Engine`), which integrates with Apache Lucene for inverted index storage and a `Translog` for durability [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:139-355]().

```mermaid
graph TB
    IndexShard["IndexShard<br/>(per-shard)"]
    InternalEngine["InternalEngine"]
    IndexWriter["Lucene IndexWriter"]
    DirectoryReader["Lucene DirectoryReader"]
    Translog["Translog"]
    Store["Store<br/>(wraps Directory)"]
    
    IndexShard -->|"owns"| InternalEngine
    IndexShard -->|"owns"| Store
    InternalEngine -->|"writes via"| IndexWriter
    InternalEngine -->|"reads via"| DirectoryReader
    InternalEngine -->|"appends to"| Translog
    IndexWriter -->|"writes to"| Store
    DirectoryReader -->|"reads from"| Store
    
    style IndexShard fill:#e1ffe1
    style InternalEngine fill:#bbf
    style Translog fill:#fbb
```
**Diagram: Core Storage Component Hierarchy**

Sources: [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:203-448](), [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:139-355]()

## Core Storage Components

### Index Shards and Storage Engine
The `IndexShard` class coordinates document operations and manages lifecycle transitions [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:203-448](). It uses an `Engine` abstraction to interact with Lucene. While `InternalEngine` is the standard read-write implementation, `ReadOnlyEngine` is used for specific use cases like searchable snapshots or cold storage [server/src/main/java/org/elasticsearch/index/engine/ReadOnlyEngine.java:1-50](). Durability is ensured by the `Translog`, which records operations before they are committed to Lucene segments [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:258-286]().

For details, see [Index Shards and Storage Engine](#4.1).

### Document Ingestion and Processing
Incoming documents are processed via `TransportBulkAction` and parsed via `DocumentParser` [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:91-96](). The ingestion pipeline, managed by `IngestService`, allows for document transformation before indexing [server/src/main/java/org/elasticsearch/index/IndexSettings.java:41-41](). Elasticsearch also supports Data Streams for time-series data, which utilize specialized field mappers like `TimeSeriesIdFieldMapper` [server/src/main/java/org/elasticsearch/index/codec/PerFieldFormatSupplier.java:37-37]().

For details, see [Document Ingestion and Processing](#4.2).

### Field Mapping System
Elasticsearch uses a structured `FieldMapper` hierarchy to define how JSON fields are translated into Lucene index structures [server/src/main/java/org/elasticsearch/index/mapper/SourceFieldMapper.java:60-87](). This includes support for core types and complex types. The system also supports "synthetic source," allowing the reconstruction of the original JSON from doc values to save disk space, controlled by `SourceFieldMapper.Mode` [server/src/main/java/org/elasticsearch/index/mapper/SourceFieldMapper.java:82-87]().

For details, see [Field Mapping System](#4.4).

### Dense Vector Indexing and kNN Search
Specialized indexing for AI-driven search is handled by `DenseVectorFieldMapper` [server/src/main/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldMapper.java:70-135](). It supports various vector formats including HNSW and quantized formats like BBQ [server/src/main/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldMapper.java:53-64](). The system leverages SIMD (Single Instruction, Multiple Data) instructions via `ESVectorUtil` for high-performance vector similarity calculations [server/src/main/java/org/elasticsearch/index/mapper/vectors/DenseVectorFieldMapper.java:116-116]().

For details, see [Dense Vector Indexing and kNN Search](#4.3).

## Data Ingestion Flow

The following diagram bridges the logical document ingestion process to the specific code entities responsible for each step.

```mermaid
graph LR
    subgraph "Ingestion Space"
        Source["JSON Source"]
        Bulk["TransportBulkAction"]
    end

    subgraph "Code Entity Space"
        DP["DocumentParser"]
        MS["MapperService"]
        IS["IndexShard"]
        IE["InternalEngine"]
        TL["Translog"]
        IW["IndexWriter"]
    end

    Source --> Bulk
    Bulk --> IS
    IS --> DP
    DP --> MS
    MS --> IE
    IE --> TL
    IE --> IW
```
**Diagram: Ingestion to Code Entity Mapping**

Sources: [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:850-1050](), [server/src/main/java/org/elasticsearch/index/engine/InternalEngine.java:800-1100](), [server/src/main/java/org/elasticsearch/action/bulk/TransportBulkAction.java:1-100]()

## Versioning and Compatibility
Storage formats and index behaviors are gated by `IndexVersion` and `IndexVersions` [server/src/main/java/org/elasticsearch/index/IndexVersions.java:37-123](). This ensures that shards created on older versions remain compatible.

| Entity | Role |
| :--- | :--- |
| `IndexVersion` | Represents the version of the index at creation time [server/src/main/java/org/elasticsearch/index/IndexVersions.java:34-34](). |
| `IndexSettings` | Encapsulates shard-level settings like refresh intervals and translog durability [server/src/main/java/org/elasticsearch/index/IndexSettings.java:74-123](). |
| `PerFieldFormatSupplier` | Encapsulates logic for selecting appropriate Lucene formats (postings, doc values, vectors) for a field [server/src/main/java/org/elasticsearch/index/codec/PerFieldFormatSupplier.java:51-55](). |
| `CodecService` | Manages the Lucene codecs used for data compression and storage [server/src/main/java/org/elasticsearch/index/shard/IndexShard.java:95-95](). |

Sources: [server/src/main/java/org/elasticsearch/index/IndexVersions.java:68-123](), [server/src/main/java/org/elasticsearch/index/IndexSettings.java:74-123](), [server/src/main/java/org/elasticsearch/index/codec/PerFieldFormatSupplier.java:55-118]()

---

