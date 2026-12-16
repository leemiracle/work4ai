<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 8 Machine Learning and Inference · fetched 2026-11-19 -->

# Machine Learning and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/main/java/org/elasticsearch/inference/telemetry/InferenceStats.java](server/src/main/java/org/elasticsearch/inference/telemetry/InferenceStats.java)
- [server/src/main/java/org/elasticsearch/inference/telemetry/NodeTelemetryAttributes.java](server/src/main/java/org/elasticsearch/inference/telemetry/NodeTelemetryAttributes.java)
- [server/src/main/java/org/elasticsearch/telemetry/metric/MetricAttributes.java](server/src/main/java/org/elasticsearch/telemetry/metric/MetricAttributes.java)
- [server/src/main/resources/transport/definitions/referable/embedding_query_vector_builder.csv](server/src/main/resources/transport/definitions/referable/embedding_query_vector_builder.csv)
- [server/src/main/resources/transport/definitions/referable/inference_telemetry_semantic_text_stats_required.csv](server/src/main/resources/transport/definitions/referable/inference_telemetry_semantic_text_stats_required.csv)
- [server/src/test/java/org/elasticsearch/inference/telemetry/InferenceStatsTests.java](server/src/test/java/org/elasticsearch/inference/telemetry/InferenceStatsTests.java)
- [server/src/test/java/org/elasticsearch/inference/telemetry/NodeTelemetryAttributesTests.java](server/src/test/java/org/elasticsearch/inference/telemetry/NodeTelemetryAttributesTests.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/inference/InferenceFeatureSetUsage.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/inference/InferenceFeatureSetUsage.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/inference/action/DeleteInferenceEndpointAction.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/inference/action/DeleteInferenceEndpointAction.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/inference/usage/ModelStats.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/inference/usage/ModelStats.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUsage.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUsage.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUtils.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUtils.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/stats/SizeHistogramAccumulator.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/stats/SizeHistogramAccumulator.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/vectors/TextEmbeddingQueryVectorBuilder.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ml/vectors/TextEmbeddingQueryVectorBuilder.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/inference/InferenceFeatureSetUsageTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/inference/InferenceFeatureSetUsageTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/inference/usage/ModelStatsTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/inference/usage/ModelStatsTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUsageTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUsageTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUtilsTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/ml/stats/MlConfigSizeUtilsTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/ml/stats/SizeHistogramAccumulatorTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/ml/stats/SizeHistogramAccumulatorTests.java)
- [x-pack/plugin/inference/build.gradle](x-pack/plugin/inference/build.gradle)
- [x-pack/plugin/inference/qa/inference-service-tests/build.gradle](x-pack/plugin/inference/qa/inference-service-tests/build.gradle)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/DefaultEndPointsIT.java](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/DefaultEndPointsIT.java)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/InferenceBaseRestTest.java](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/InferenceBaseRestTest.java)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/InferenceCrudIT.java](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/InferenceCrudIT.java)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/MlModelServer.java](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/java/org/elasticsearch/xpack/inference/MlModelServer.java)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/elser_model_2.metadata.json](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/elser_model_2.metadata.json)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/elser_model_2.pt](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/elser_model_2.pt)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/elser_model_2.vocab.json](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/elser_model_2.vocab.json)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/multilingual-e5-small.metadata.json](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/multilingual-e5-small.metadata.json)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/multilingual-e5-small.pt](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/multilingual-e5-small.pt)
- [x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/multilingual-e5-small.vocab.json](x-pack/plugin/inference/qa/inference-service-tests/src/javaRestTest/resources/multilingual-e5-small.vocab.json)
- [x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestCompletionServiceExtension.java](x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestCompletionServiceExtension.java)
- [x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestDenseInferenceServiceExtension.java](x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestDenseInferenceServiceExtension.java)
- [x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestRerankingServiceExtension.java](x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestRerankingServiceExtension.java)
- [x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestSparseInferenceServiceExtension.java](x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestSparseInferenceServiceExtension.java)
- [x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestStreamingCompletionServiceExtension.java](x-pack/plugin/inference/qa/test-service-plugin/src/main/java/org/elasticsearch/xpack/inference/mock/TestStreamingCompletionServiceExtension.java)
- [x-pack/plugin/inference/src/internalClusterTest/java/org/elasticsearch/search/ccs/KnnVectorQueryBuilderCrossClusterSearchIT.java](x-pack/plugin/inference/src/internalClusterTest/java/org/elasticsearch/search/ccs/KnnVectorQueryBuilderCrossClusterSearchIT.java)
- [x-pack/plugin/inference/src/internalClusterTest/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilterIT.java](x-pack/plugin/inference/src/internalClusterTest/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilterIT.java)
- [x-pack/plugin/inference/src/main/java/module-info.java](x-pack/plugin/inference/src/main/java/module-info.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferenceFeatures.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferenceFeatures.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferenceNamedWriteablesProvider.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferenceNamedWriteablesProvider.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferencePlugin.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferencePlugin.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/BaseTransportInferenceAction.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/BaseTransportInferenceAction.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportDeleteInferenceEndpointAction.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportDeleteInferenceEndpointAction.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportEmbeddingAction.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportEmbeddingAction.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportGetInferenceModelAction.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportGetInferenceModelAction.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportInferenceAction.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportInferenceAction.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportInferenceUsageAction.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportInferenceUsageAction.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportUnifiedCompletionInferenceAction.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/TransportUnifiedCompletionInferenceAction.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilter.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilter.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/common/chunks/SemanticTextChunkUtils.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/common/chunks/SemanticTextChunkUtils.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceField.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceField.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceFieldMapper.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceFieldMapper.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticFieldMapper.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticFieldMapper.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticIndexOptions.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticIndexOptions.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticInferenceMetadataFieldsMapper.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticInferenceMetadataFieldsMapper.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticOriginalValueEncoder.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticOriginalValueEncoder.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextField.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextField.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapper.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapper.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InferenceQueryUtils.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InferenceQueryUtils.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceKnnVectorQueryBuilder.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceKnnVectorQueryBuilder.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceMatchQueryBuilder.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceMatchQueryBuilder.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceQueryBuilder.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceQueryBuilder.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceSparseVectorQueryBuilder.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceSparseVectorQueryBuilder.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/SemanticKnnVectorQueryRewriteInterceptor.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/SemanticKnnVectorQueryRewriteInterceptor.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/SemanticQueryBuilder.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/queries/SemanticQueryBuilder.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/BaseElasticsearchInternalService.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/BaseElasticsearchInternalService.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandEmbeddingModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandEmbeddingModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandInternalServiceSettings.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandInternalServiceSettings.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandRerankModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/CustomElandRerankModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticDeployedModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticDeployedModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticRerankerModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticRerankerModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticRerankerServiceSettings.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticRerankerServiceSettings.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalServiceSettings.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalServiceSettings.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalServiceSettings.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalServiceSettings.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/MultilingualE5SmallInternalServiceSettings.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/MultilingualE5SmallInternalServiceSettings.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/MultilingualE5SmallModel.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/MultilingualE5SmallModel.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/RerankTaskSettings.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/RerankTaskSettings.java)
- [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/vectors/EmbeddingQueryVectorBuilder.java](x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/vectors/EmbeddingQueryVectorBuilder.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/Utils.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/Utils.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/BaseTransportInferenceActionTestCase.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/BaseTransportInferenceActionTestCase.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportDeleteInferenceEndpointActionTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportDeleteInferenceEndpointActionTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportEmbeddingActionTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportEmbeddingActionTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportInferenceActionTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportInferenceActionTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportInferenceUsageActionTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportInferenceUsageActionTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportUnifiedCompletionActionTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/TransportUnifiedCompletionActionTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilterTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilterTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/AbstractSemanticMapperTestCase.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/AbstractSemanticMapperTestCase.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceFieldMapperTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceFieldMapperTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceFieldTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/OffsetSourceFieldTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticFieldMapperTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticFieldMapperTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticInferenceMetadataFieldsRecoveryTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticInferenceMetadataFieldsRecoveryTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticOriginalValueEncoderTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticOriginalValueEncoderTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapperTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapperTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/model/TestModel.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/model/TestModel.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/AbstractInterceptedInferenceQueryBuilderTestCase.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/AbstractInterceptedInferenceQueryBuilderTestCase.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceKnnVectorQueryBuilderTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceKnnVectorQueryBuilderTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceMatchQueryBuilderTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceMatchQueryBuilderTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceSparseVectorQueryBuilderTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/InterceptedInferenceSparseVectorQueryBuilderTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/MockInferenceClient.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/MockInferenceClient.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/SemanticQueryBuilderTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/queries/SemanticQueryBuilderTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticRerankerServiceSettingsTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticRerankerServiceSettingsTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalServiceSettingsTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalServiceSettingsTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalServiceTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalServiceTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalModelTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalModelTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalServiceSettingsTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElserInternalServiceSettingsTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/MultilingualE5SmallInternalServiceSettingsTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/MultilingualE5SmallInternalServiceSettingsTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/RerankTaskSettingsTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/services/elasticsearch/RerankTaskSettingsTests.java)
- [x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/vectors/EmbeddingQueryVectorBuilderTests.java](x-pack/plugin/inference/src/test/java/org/elasticsearch/xpack/inference/vectors/EmbeddingQueryVectorBuilderTests.java)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/10_semantic_text_field_mapping.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/10_semantic_text_field_mapping.yml)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/172_semantic_field_doc_values_source.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/172_semantic_field_doc_values_source.yml)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/173_semantic_field_columnar_source.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/173_semantic_field_columnar_source.yml)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/30_semantic_text_inference.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/30_semantic_text_inference.yml)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/40_semantic_text_query.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/40_semantic_text_query.yml)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/47_semantic_text_knn.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/47_semantic_text_knn.yml)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/50_semantic_text_query_inference_endpoint_changes.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/50_semantic_text_query_inference_endpoint_changes.yml)
- [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/DefaultMachineLearningExtension.java](x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/DefaultMachineLearningExtension.java)
- [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearning.java](x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearning.java)
- [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearningExtension.java](x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearningExtension.java)
- [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearningUsageTransportAction.java](x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearningUsageTransportAction.java)
- [x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/LocalStateMachineLearningAdOnly.java](x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/LocalStateMachineLearningAdOnly.java)
- [x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/LocalStateMachineLearningDfaOnly.java](x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/LocalStateMachineLearningDfaOnly.java)
- [x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/LocalStateMachineLearningNlpOnly.java](x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/LocalStateMachineLearningNlpOnly.java)
- [x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/MachineLearningInfoTransportActionTests.java](x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/MachineLearningInfoTransportActionTests.java)
- [x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/MachineLearningTests.java](x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/MachineLearningTests.java)
- [x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/MachineLearningUsageTransportActionTests.java](x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/MachineLearningUsageTransportActionTests.java)
- [x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/vectors/TextEmbeddingQueryVectorBuilderTests.java](x-pack/plugin/ml/src/test/java/org/elasticsearch/xpack/ml/vectors/TextEmbeddingQueryVectorBuilderTests.java)
- [x-pack/plugin/src/test/java/org/elasticsearch/xpack/test/rest/AbstractXPackRestTest.java](x-pack/plugin/src/test/java/org/elasticsearch/xpack/test/rest/AbstractXPackRestTest.java)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/inference/inference_usage.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/inference/inference_usage.yml)

</details>



The Machine Learning (ML) and Inference subsystem provides a robust framework for managing, deploying, and consuming AI models within Elasticsearch. This system is split into two primary domains: the **ML Plugin**, which handles the lifecycle and execution of internal models (like PyTorch and ELSER), and the **Inference API**, which provides a unified interface for both internal models and external AI services (e.g., OpenAI, Cohere, HuggingFace, Anthropic).

### System Architecture Overview

The integration of ML and Inference allows for "Semantic Search" and "Vector Ingestion" directly within the Elasticsearch indexing and search pipelines. The system supports various task types including `text_embedding`, `sparse_embedding`, `rerank`, and `completion` [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java:122-127]().

#### Core Components and Code Entities
- **MachineLearning Plugin**: Manages the native process lifecycle, trained model storage, and cluster-wide assignment of internal models [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearning.java:7-127]().
- **Inference Plugin**: Implements the unified Inference API, registers model configurations, and handles integrations with external providers [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferencePlugin.java:48-110]().
- **Semantic Search Framework**: Bridges traditional text fields and vector-based search through specialized mappers and query builders [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferenceFeatures.java:13-18]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level ML operations map to specific Java classes and services within the codebase.

**ML and Inference Service Architecture**
```mermaid
graph TD
    subgraph "REST Layer"
        ["RestInferenceAction"]
        ["RestMlAction"]
    end

    subgraph "Inference Logic (x-pack/plugin/inference)"
        INF_PLUGIN["InferencePlugin"]
        INF_REGISTRY["InferenceServiceRegistry"]
        BULK_FILTER["ShardBulkInferenceActionFilter"]
        SEMANTIC_MAPPER["SemanticTextFieldMapper"]
        MODEL_REGISTRY["ModelRegistry"]
    end

    subgraph "ML Logic (x-pack/plugin/ml)"
        ML_PLUGIN["MachineLearning"]
        INT_SERVICE["ElasticsearchInternalService"]
    end

    ["RestInferenceAction"] --> INF_PLUGIN
    ["RestMlAction"] --> ML_PLUGIN
    
    INF_PLUGIN --> INF_REGISTRY
    INF_PLUGIN --> MODEL_REGISTRY
    SEMANTIC_MAPPER -- "Triggers Inference" --> BULK_FILTER
    BULK_FILTER -- "Calls" --> INF_REGISTRY
    
    INF_REGISTRY -- "Internal Models" --> INT_SERVICE
    INT_SERVICE -- "Wraps ML Actions" --> ML_PLUGIN
```
**Sources:** [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferencePlugin.java:48-110](), [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearning.java:95-128](), [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilter.java:106-147](), [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java:102-127]()

---

## Trained Model Deployment

Internal models, such as PyTorch-based NLP models or Elastic's ELSER, require managed deployment across the cluster. The system uses a specialized assignment and routing mechanism to ensure high availability and efficient resource utilization.

- **Assignment Management**: The system plans model allocations based on available node memory and CPU. The `MachineLearning` plugin coordinates these assignments through actions like `CreateTrainedModelAssignmentAction` [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearning.java:98]().
- **Internal Service Integration**: `ElasticsearchInternalService` acts as the bridge, allowing the Inference API to consume models managed by the ML plugin, such as `.elser-2-elasticsearch` [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java:117-121]().
- **Scaling and Stats**: The system monitors model deployment stats to handle load, integrated via `GetDeploymentStatsAction` [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java:53]().

For details on the assignment planning algorithm and native process management, see **[Trained Model Deployment](#8.1)**.

**Sources:** [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearning.java:98-110](), [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java:102-127]()

---

## Inference API and Semantic Search

The Inference API provides a consistent way to consume AI models regardless of whether they are hosted internally or by a third-party provider.

- **Unified API**: The `InferencePlugin` registers actions for embedding, reranking, and completion [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferencePlugin.java:69-86](). It also manages a `ModelRegistry` for pre-configured endpoints [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapper.java:51]().
- **Semantic Text Mapping**: The `SemanticTextFieldMapper` defines the `semantic_text` field type, which automates chunking and embedding generation [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapper.java:80-117]().
- **Ingest Integration**: The `ShardBulkInferenceActionFilter` intercepts bulk requests on the coordinating node to perform inference before data reaches the shards [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilter.java:97-105]().
- **Query Rewriting**: The `SemanticQueryBuilder` translates natural language into vector searches, utilizing interceptors to handle kNN or sparse vector query types [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferenceFeatures.java:16-18]().

For details on external service integrations and the semantic search query lifecycle, see **[Inference API and Semantic Search](#8.2)**.

**Sources:** [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferencePlugin.java:69-86](), [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilter.java:97-105](), [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapper.java:80-120]()

---

### Key Code Entities for ML & Inference

| Entity | Description | Location |
| :--- | :--- | :--- |
| `InferencePlugin` | Main entry point for the inference subsystem, registering all transport actions and services. | [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/InferencePlugin.java:47]() |
| `ElasticsearchInternalService` | Service implementation that routes inference requests to the internal ML plugin. | [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/services/elasticsearch/ElasticsearchInternalService.java:102]() |
| `SemanticTextFieldMapper` | Mapper for the `semantic_text` field type that links text to inference results. | [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapper.java:80]() |
| `ShardBulkInferenceActionFilter` | Interceptor that coordinates inference for bulk requests, managing batching and sizing. | [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilter.java:105]() |
| `MachineLearning` | The main plugin class responsible for initializing internal ML features. | [x-pack/plugin/ml/src/main/java/org/elasticsearch/xpack/ml/MachineLearning.java:7]() |

### Inference Execution Flow

The following diagram shows the path of a document being indexed into a `semantic_text` field.

**Inference Ingestion Pipeline**
```mermaid
sequenceDiagram
    participant Client
    participant Node as Coordinating Node
    participant Filter as ShardBulkInferenceActionFilter
    participant Registry as InferenceServiceRegistry
    participant Shard as Index Shard

    Client->>Node: Bulk Index Request (text content)
    Node->>Filter: apply(Task, Action, Request, Listener)
    Filter->>Registry: getService(inference_id)
    Registry-->>Filter: Service Instance (e.g., OpenAI or Internal)
    Filter->>Registry: performInference(input_text)
    Registry-->>Filter: InferenceResults (e.g. DenseVector)
    Filter->>Node: Update Request Source with Results
    Node->>Shard: Process Indexing
    Shard->>Shard: SemanticTextFieldMapper parses results
```
**Sources:** [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/action/filter/ShardBulkInferenceActionFilter.java:97-151](), [x-pack/plugin/inference/src/main/java/org/elasticsearch/xpack/inference/mapper/SemanticTextFieldMapper.java:24-40]()

---

