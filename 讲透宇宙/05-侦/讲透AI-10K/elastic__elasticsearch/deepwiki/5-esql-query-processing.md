<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 5 ESQL Query Processing · fetched 2026-11-19 -->

# ESQL Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-conventions/src/main/java/org/elasticsearch/gradle/internal/conventions/precommit/PomValidationPrecommitPlugin.java](build-conventions/src/main/java/org/elasticsearch/gradle/internal/conventions/precommit/PomValidationPrecommitPlugin.java)
- [docs/changelog/155510.yaml](docs/changelog/155510.yaml)
- [server/src/main/resources/transport/definitions/referable/esql_streaming_lookup_join.csv](server/src/main/resources/transport/definitions/referable/esql_streaming_lookup_join.csv)
- [test/external-modules/esql-heap-attack/src/javaRestTest/java/org/elasticsearch/xpack/esql/heap_attack/HeapAttackLookupJoinIT.java](test/external-modules/esql-heap-attack/src/javaRestTest/java/org/elasticsearch/xpack/esql/heap_attack/HeapAttackLookupJoinIT.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/EsqlRefCountingListener.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/EsqlRefCountingListener.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/AsyncOperator.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/AsyncOperator.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/Driver.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/Driver.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/DriverContext.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/DriverContext.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/DriverRunner.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/DriverRunner.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/DriverTaskRunner.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/DriverTaskRunner.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/FailureCollector.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/FailureCollector.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchDriver.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchDriver.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchExchangeStatusRequest.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchExchangeStatusRequest.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchExchangeStatusResponse.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchExchangeStatusResponse.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchSortedExchangeSource.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BatchSortedExchangeSource.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeBase.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeBase.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeClient.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeClient.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeServer.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeServer.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/ExchangeService.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/ExchangeService.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/ExchangeSinkHandler.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/ExchangeSinkHandler.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/ExchangeSourceHandler.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/ExchangeSourceHandler.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/PageToBatchPageOperator.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/PageToBatchPageOperator.java)
- [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/lookup/LookupQueryOperator.java](x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/lookup/LookupQueryOperator.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/AsyncOperatorStatusTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/AsyncOperatorStatusTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/AsyncOperatorTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/AsyncOperatorTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/DriverContextTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/DriverContextTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/DriverTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/DriverTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/FailureCollectorTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/FailureCollectorTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/ForkingOperatorTestCase.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/ForkingOperatorTestCase.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/LimitOperatorStatusTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/LimitOperatorStatusTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/exchange/BidirectionalBatchExchangeTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/exchange/ExchangeServiceTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/exchange/ExchangeServiceTests.java)
- [x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/lookup/LookupQueryOperatorTests.java](x-pack/plugin/esql/compute/src/test/java/org/elasticsearch/compute/operator/lookup/LookupQueryOperatorTests.java)
- [x-pack/plugin/esql/compute/test/src/main/java/org/elasticsearch/compute/test/AsyncOperatorTestCase.java](x-pack/plugin/esql/compute/test/src/main/java/org/elasticsearch/compute/test/AsyncOperatorTestCase.java)
- [x-pack/plugin/esql/qa/build.gradle](x-pack/plugin/esql/qa/build.gradle)
- [x-pack/plugin/esql/qa/server/single-node/src/javaRestTest/java/org/elasticsearch/xpack/esql/qa/single_node/RestEsqlIT.java](x-pack/plugin/esql/qa/server/single-node/src/javaRestTest/java/org/elasticsearch/xpack/esql/qa/single_node/RestEsqlIT.java)
- [x-pack/plugin/esql/qa/server/src/main/java/org/elasticsearch/xpack/esql/qa/rest/EsqlSpecTestCase.java](x-pack/plugin/esql/qa/server/src/main/java/org/elasticsearch/xpack/esql/qa/rest/EsqlSpecTestCase.java)
- [x-pack/plugin/esql/qa/server/src/main/java/org/elasticsearch/xpack/esql/qa/rest/RestEsqlTestCase.java](x-pack/plugin/esql/qa/server/src/main/java/org/elasticsearch/xpack/esql/qa/rest/RestEsqlTestCase.java)
- [x-pack/plugin/esql/qa/testFixtures/build.gradle](x-pack/plugin/esql/qa/testFixtures/build.gradle)
- [x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvAssert.java](x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvAssert.java)
- [x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvTestUtils.java](x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvTestUtils.java)
- [x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvTestsDataLoader.java](x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvTestsDataLoader.java)
- [x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/EsqlTestUtils.java](x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/EsqlTestUtils.java)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/convert.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/convert.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/inlinestats.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/inlinestats.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/k8s-timeseries-avg-over-time.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/k8s-timeseries-avg-over-time.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/k8s-timeseries.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/k8s-timeseries.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/lookup-join.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/lookup-join.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/show.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/show.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/stats.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/stats.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/union_types.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/union_types.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/unmapped-type-conflicts.csv-spec](x-pack/plugin/esql/qa/testFixtures/src/main/resources/unmapped-type-conflicts.csv-spec)
- [x-pack/plugin/esql/qa/testFixtures/src/test/java/org/elasticsearch/xpack/esql/CsvTestsDataLoaderTests.java](x-pack/plugin/esql/qa/testFixtures/src/test/java/org/elasticsearch/xpack/esql/CsvTestsDataLoaderTests.java)
- [x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/EsqlActionTaskIT.java](x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/EsqlActionTaskIT.java)
- [x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/EsqlRetryIT.java](x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/EsqlRetryIT.java)
- [x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/LookupJoinIT.java](x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/LookupJoinIT.java)
- [x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/TelemetryIT.java](x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/TelemetryIT.java)
- [x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/TimeSeriesIT.java](x-pack/plugin/esql/src/internalClusterTest/java/org/elasticsearch/xpack/esql/action/TimeSeriesIT.java)
- [x-pack/plugin/esql/src/main/antlr/EsqlBaseLexer.tokens](x-pack/plugin/esql/src/main/antlr/EsqlBaseLexer.tokens)
- [x-pack/plugin/esql/src/main/antlr/EsqlBaseParser.g4](x-pack/plugin/esql/src/main/antlr/EsqlBaseParser.g4)
- [x-pack/plugin/esql/src/main/antlr/EsqlBaseParser.tokens](x-pack/plugin/esql/src/main/antlr/EsqlBaseParser.tokens)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlCapabilities.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlCapabilities.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlQueryRequest.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlQueryRequest.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlQueryResponse.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlQueryResponse.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/PositionToXContent.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/PositionToXContent.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/RequestXContent.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/RequestXContent.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/ResponseValueUtils.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/ResponseValueUtils.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/ResponseXContentUtils.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/ResponseXContentUtils.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/analysis/Analyzer.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/analysis/Analyzer.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/analysis/Verifier.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/analysis/Verifier.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/enrich/EnrichLookupOperator.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/enrich/EnrichLookupOperator.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/enrich/LookupExecutionPlanner.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/enrich/LookupExecutionPlanner.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/enrich/StreamingLookupFromIndexOperator.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/enrich/StreamingLookupFromIndexOperator.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/execution/PlanExecutor.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/execution/PlanExecutor.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/ExpressionWritables.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/ExpressionWritables.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/function/EsqlFunctionRegistry.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/function/EsqlFunctionRegistry.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/function/scalar/convert/ToText.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/function/scalar/convert/ToText.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/formatter/TextFormat.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/formatter/TextFormat.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/formatter/TextFormatter.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/formatter/TextFormatter.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LocalLogicalPlanOptimizer.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LocalLogicalPlanOptimizer.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LocalPhysicalPlanOptimizer.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LocalPhysicalPlanOptimizer.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LogicalPlanOptimizer.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LogicalPlanOptimizer.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LogicalVerifier.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/LogicalVerifier.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/PhysicalPlanOptimizer.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/PhysicalPlanOptimizer.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/PhysicalVerifier.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/PhysicalVerifier.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/PropagateInlineEvals.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/PropagateInlineEvals.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/TranslateTimeSeriesAggregate.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/TranslateTimeSeriesAggregate.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/rules/physical/local/PushTopNToSource.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/optimizer/rules/physical/local/PushTopNToSource.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseLexer.interp](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseLexer.interp)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseLexer.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseLexer.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParser.interp](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParser.interp)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParser.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParser.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserBaseListener.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserBaseListener.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserBaseVisitor.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserBaseVisitor.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserListener.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserListener.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserVisitor.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/EsqlBaseParserVisitor.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/LogicalPlanBuilder.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/LogicalPlanBuilder.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plan/logical/TimeSeriesAggregate.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plan/logical/TimeSeriesAggregate.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plan/logical/join/InlineJoin.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plan/logical/join/InlineJoin.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plan/logical/join/StubRelation.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plan/logical/join/StubRelation.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/EsPhysicalOperationProviders.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/EsPhysicalOperationProviders.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/LocalExecutionPlanner.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/LocalExecutionPlanner.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/PlannerSettings.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/PlannerSettings.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/PlannerUtils.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/PlannerUtils.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ClusterComputeHandler.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ClusterComputeHandler.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ComputeListener.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ComputeListener.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ComputeService.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ComputeService.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/DataNodeComputeHandler.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/DataNodeComputeHandler.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/DataNodeRequestSender.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/DataNodeRequestSender.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/EsqlPlugin.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/EsqlPlugin.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/QueryPragmas.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/QueryPragmas.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/TransportEsqlQueryAction.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/TransportEsqlQueryAction.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/telemetry/FeatureMetric.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/telemetry/FeatureMetric.java)
- [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/type/EsqlDataTypeConverter.java](x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/type/EsqlDataTypeConverter.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/action/EsqlQueryRequestTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/action/EsqlQueryRequestTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/action/EsqlQueryResponseTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/action/EsqlQueryResponseTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/analysis/AnalyzerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/analysis/AnalyzerTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/analysis/VerifierTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/analysis/VerifierTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/enrich/EnrichOperatorStatusTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/enrich/EnrichOperatorStatusTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/enrich/LookupFromIndexOperatorStatusTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/enrich/LookupFromIndexOperatorStatusTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/expression/function/scalar/convert/UrlEncodeTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/expression/function/scalar/convert/UrlEncodeTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/formatter/TextFormatTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/formatter/TextFormatTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/formatter/TextFormatterTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/formatter/TextFormatterTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LocalLogicalPlanOptimizerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LocalLogicalPlanOptimizerTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LocalPhysicalPlanOptimizerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LocalPhysicalPlanOptimizerTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LogicalPlanOptimizerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LogicalPlanOptimizerTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/PhysicalPlanOptimizerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/PhysicalPlanOptimizerTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/TestPlannerOptimizer.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/TestPlannerOptimizer.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/PropagateInlineEvalsTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/PropagateInlineEvalsTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/TimeSeriesBareAggregationsTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/rules/logical/TimeSeriesBareAggregationsTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/rules/physical/local/PushTopNToSourceTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/rules/physical/local/PushTopNToSourceTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/parser/StatementParserTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/parser/StatementParserTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/planner/EsPhysicalOperationProvidersTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/planner/EsPhysicalOperationProvidersTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/planner/LocalExecutionPlannerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/planner/LocalExecutionPlannerTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/plugin/ComputeListenerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/plugin/ComputeListenerTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/plugin/DataNodeRequestSenderTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/plugin/DataNodeRequestSenderTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/telemetry/PlanExecutorMetricsTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/telemetry/PlanExecutorMetricsTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/telemetry/VerifierMetricsTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/telemetry/VerifierMetricsTests.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/type/EsqlDataTypeConverterTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/type/EsqlDataTypeConverterTests.java)
- [x-pack/plugin/esql/tools/build.gradle](x-pack/plugin/esql/tools/build.gradle)
- [x-pack/plugin/esql/tools/src/main/java/org/elasticsearch/xpack/esql/tools/ProfileParser.java](x-pack/plugin/esql/tools/src/main/java/org/elasticsearch/xpack/esql/tools/ProfileParser.java)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/10_basic.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/10_basic.yml)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/160_union_types.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/160_union_types.yml)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/161_union_types_subfields.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/161_union_types_subfields.yml)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/60_usage.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/60_usage.yml)

</details>



This page covers ES|QL (Elasticsearch Query Language), the most complex subsystem in the codebase. ES|QL is a pipe-based query language with a sophisticated multi-phase processing pipeline that transforms query text into distributed physical execution plans. The system integrates with the storage layer ([Core Storage and Indexing](#4)) and coordinates across cluster nodes ([Node and Cluster Coordination](#3)).

For detailed information on specific subsystems, see:
- [ESQL Query Processing Pipeline](#5.1) - Parsing, analysis, optimization, and planning.
- [ESQL Distributed Execution](#5.2) - Distributed execution architecture and compute engine.
- [ESQL Testing Framework](#5.3) - Testing frameworks, generative testing, and CSV-spec management.

## Overview

ES|QL implements a complete compiler pipeline: parsing query text into abstract syntax trees, analyzing and type-checking references, optimizing through rule-based transformations, and generating distributed physical execution plans executed by a columnar compute engine.

The system supports complex operations including filtering, aggregations, joins (lookup and hash), time-series analysis, enrichment, and inference operations. Queries execute in a distributed fashion across cluster nodes with automatic work distribution and result coordination via the `ComputeService` [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ComputeService.java:122-128]().

### High-Level Architecture

The following diagram maps the logical processing flow to the specific code entities responsible for each stage.

```mermaid
graph TB
    subgraph "Request_and_Session"
        TransportEsqlQueryAction["TransportEsqlQueryAction"]
        EsqlQueryRequest["EsqlQueryRequest"]
        EsqlSession["EsqlSession"]
    end
    
    subgraph "Parsing_Phase"
        EsqlBaseParser["EsqlBaseParser (ANTLR)"]
        LogicalPlanBuilder["LogicalPlanBuilder"]
        LogicalPlan["LogicalPlan (Interface)"]
    end
    
    subgraph "Analysis_Phase"
        Analyzer["Analyzer"]
        EsqlFunctionRegistry["EsqlFunctionRegistry"]
        Verifier["Verifier"]
    end
    
    subgraph "Optimization_Phase"
        LogicalPlanOptimizer["LogicalPlanOptimizer"]
        PhysicalPlanOptimizer["PhysicalPlanOptimizer"]
        PhysicalPlan["PhysicalPlan (Interface)"]
    end
    
    subgraph "Planning_and_Execution"
        LocalExecutionPlanner["LocalExecutionPlanner"]
        ComputeService["ComputeService"]
        ExchangeService["ExchangeService"]
        Driver["Driver"]
    end
    
    TransportEsqlQueryAction --> EsqlQueryRequest
    EsqlQueryRequest --> EsqlSession
    
    EsqlSession --> EsqlBaseParser
    EsqlBaseParser --> LogicalPlanBuilder
    LogicalPlanBuilder --> LogicalPlan
    
    LogicalPlan --> Analyzer
    Analyzer --> EsqlFunctionRegistry
    Analyzer --> Verifier
    
    Verifier --> LogicalPlanOptimizer
    LogicalPlanOptimizer --> PhysicalPlan
    PhysicalPlan --> PhysicalPlanOptimizer
    
    PhysicalPlanOptimizer --> LocalExecutionPlanner
    LocalExecutionPlanner --> ComputeService
    ComputeService --> ExchangeService
    ComputeService --> Driver
```

**ES|QL Query Processing Pipeline**

Sources: [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ComputeService.java:122-128](), [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/analysis/Analyzer.java:28-32](), [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/LocalExecutionPlanner.java:32-81](), [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/LogicalPlanBuilder.java:59-102]()

## Query Processing Phases

ES|QL implements a traditional compiler pipeline where each phase transforms the query representation into a form suitable for the next phase.

### Phase 1: Parsing
The parser converts query text into a `LogicalPlan` tree using ANTLR-generated classes. The grammar is defined in `EsqlBaseParser.g4` [x-pack/plugin/esql/src/main/antlr/EsqlBaseParser.g4](). The `LogicalPlanBuilder` visitor transforms the parse tree into logical plan nodes like `EsRelation`, `Filter`, and `Aggregate` [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/LogicalPlanBuilder.java:59-102]().

### Phase 2: Analysis
The `Analyzer` resolves unresolved references (indices, fields, functions) [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/analysis/Analyzer.java:28-32](). It uses the `EsqlFunctionRegistry` to validate function signatures [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/expression/function/EsqlFunctionRegistry.java:18-20](). The `Verifier` performs post-analysis checks for type compatibility and semantic correctness, such as validating math operations on incompatible types [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/analysis/VerifierTests.java:103-116]().

### Phase 3: Logical Optimization
The `LogicalPlanOptimizer` applies rule batches including constant folding, predicate pushdown, and projection pruning [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LogicalPlanOptimizerTests.java:29-110]().

### Phase 4: Physical Planning & Optimization
Logical plans are mapped to physical plans. The `PhysicalPlanOptimizer` applies physical-level optimizations like pushing limits to Lucene sources or projecting away unused columns [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/PhysicalPlanOptimizerTests.java:110-117]().

### Phase 5: Local Execution Planning
The `LocalExecutionPlanner` converts physical plans into executable `Driver` instances and `Operator` chains, such as `TopNOperator` or `FilterOperator` [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/planner/LocalExecutionPlanner.java:32-81]().

### Phase 6: Distributed Execution
The `ComputeService` splits the plan into coordinator and data node fragments [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/plugin/ComputeService.java:122-128](). Data nodes execute Lucene-level operations, while the coordinator merges results via the `ExchangeService` [x-pack/plugin/esql/compute/src/main/java/org/elasticsearch/compute/operator/exchange/ExchangeService.java:29-32]().

For details, see [ESQL Query Processing Pipeline](#5.1).

## Capability and Feature Management

The `EsqlCapabilities` system manages feature availability through version-based gating and feature flags [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlCapabilities.java:31-56](). This enables gradual feature rollout and ensures compatibility in mixed-version clusters.

```mermaid
graph LR
    subgraph "Capability_Definition"
        EsqlCapabilities["EsqlCapabilities"]
        Cap["Cap (Enum)"]
        EsqlFeatures["EsqlFeatures"]
    end

    subgraph "Code_Gating"
        VerifierTests["VerifierTests.java"]
        LogicalPlanBuilder["LogicalPlanBuilder.java"]
        StatsSpec["stats.csv-spec"]
    end

    EsqlCapabilities --> Cap
    Cap --> VerifierTests
    Cap --> LogicalPlanBuilder
    Cap --> StatsSpec
    EsqlFeatures --> EsqlCapabilities
```

**Capability Gating System**

Key capabilities include spatial support (`SPATIAL_SHAPES`), async query support (`ASYNC_QUERY`), and specific function support like `AGG_MAX_MIN_UNSIGNED_LONG` [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlCapabilities.java:128-197](). These are used in the testing framework to skip tests on clusters lacking the required features [x-pack/plugin/esql/qa/testFixtures/src/main/resources/stats.csv-spec:9-10]().

Sources: [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/action/EsqlCapabilities.java:31-220](), [x-pack/plugin/esql/qa/testFixtures/src/main/resources/stats.csv-spec:8-14](), [x-pack/plugin/esql/src/main/java/org/elasticsearch/xpack/esql/parser/LogicalPlanBuilder.java:123-124]()

## Testing and Quality Assurance

ES|QL uses a comprehensive testing framework to ensure correctness across its complex pipeline.

- **CSV Spec Tests**: `CsvTestsDataLoader` manages the loading of datasets (like `employees` or `all_types`) and executes queries defined in `.csv-spec` files [x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvTestsDataLoader.java:92-110]().
- **Optimizer Tests**: Extensive unit tests for `LogicalPlanOptimizer` and `PhysicalPlanOptimizer` ensure that transformation rules preserve query semantics [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/optimizer/LogicalPlanOptimizerTests.java:29-50]().
- **Analysis Tests**: `VerifierTests` and `AnalyzerTests` validate that the system correctly identifies and rejects invalid queries [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/analysis/VerifierTests.java:83-116]().

For details, see [ESQL Testing Framework](#5.3).

Sources: [x-pack/plugin/esql/qa/testFixtures/src/main/java/org/elasticsearch/xpack/esql/CsvTestsDataLoader.java:71-110](), [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/analysis/VerifierTests.java:83-116]()

---

