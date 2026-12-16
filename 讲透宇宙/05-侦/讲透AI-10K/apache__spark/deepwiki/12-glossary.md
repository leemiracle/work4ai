<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-binary](LICENSE-binary)
- [NOTICE-binary](NOTICE-binary)
- [assembly/pom.xml](assembly/pom.xml)
- [bin/docker-image-tool.sh](bin/docker-image-tool.sh)
- [common/utils-java/src/main/java/org/apache/spark/internal/LogKeys.java](common/utils-java/src/main/java/org/apache/spark/internal/LogKeys.java)
- [common/utils/src/main/resources/error/error-classes.json](common/utils/src/main/resources/error/error-classes.json)
- [common/utils/src/main/resources/error/error-conditions.json](common/utils/src/main/resources/error/error-conditions.json)
- [common/variant/src/main/java/org/apache/spark/types/variant/Variant.java](common/variant/src/main/java/org/apache/spark/types/variant/Variant.java)
- [common/variant/src/main/java/org/apache/spark/types/variant/VariantBuilder.java](common/variant/src/main/java/org/apache/spark/types/variant/VariantBuilder.java)
- [common/variant/src/main/java/org/apache/spark/types/variant/VariantUtil.java](common/variant/src/main/java/org/apache/spark/types/variant/VariantUtil.java)
- [connector/kafka-0-10-assembly/pom.xml](connector/kafka-0-10-assembly/pom.xml)
- [connector/kafka-0-10-sql/pom.xml](connector/kafka-0-10-sql/pom.xml)
- [connector/kafka-0-10-token-provider/pom.xml](connector/kafka-0-10-token-provider/pom.xml)
- [connector/kafka-0-10/pom.xml](connector/kafka-0-10/pom.xml)
- [connector/kinesis-asl-assembly/pom.xml](connector/kinesis-asl-assembly/pom.xml)
- [connector/kinesis-asl/pom.xml](connector/kinesis-asl/pom.xml)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala)
- [core/pom.xml](core/pom.xml)
- [core/src/main/scala/org/apache/spark/deploy/SparkSubmit.scala](core/src/main/scala/org/apache/spark/deploy/SparkSubmit.scala)
- [core/src/main/scala/org/apache/spark/deploy/SparkSubmitArguments.scala](core/src/main/scala/org/apache/spark/deploy/SparkSubmitArguments.scala)
- [core/src/main/scala/org/apache/spark/internal/config/package.scala](core/src/main/scala/org/apache/spark/internal/config/package.scala)
- [core/src/main/scala/org/apache/spark/util/CommandLineUtils.scala](core/src/main/scala/org/apache/spark/util/CommandLineUtils.scala)
- [core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala](core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala)
- [core/src/test/scala/org/apache/spark/deploy/SparkSubmitSuite.scala](core/src/test/scala/org/apache/spark/deploy/SparkSubmitSuite.scala)
- [dev/.scalafmt.conf](dev/.scalafmt.conf)
- [dev/deps/spark-deps-hadoop-3-hive-2.3](dev/deps/spark-deps-hadoop-3-hive-2.3)
- [docs/building-spark.md](docs/building-spark.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/core-migration-guide.md](docs/core-migration-guide.md)
- [docs/running-on-kubernetes.md](docs/running-on-kubernetes.md)
- [docs/sql-data-sources-jdbc.md](docs/sql-data-sources-jdbc.md)
- [docs/sql-error-conditions.md](docs/sql-error-conditions.md)
- [docs/sql-migration-guide.md](docs/sql-migration-guide.md)
- [docs/sql-ref-ansi-compliance.md](docs/sql-ref-ansi-compliance.md)
- [hadoop-cloud/pom.xml](hadoop-cloud/pom.xml)
- [launcher/pom.xml](launcher/pom.xml)
- [launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java](launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java)
- [launcher/src/main/java/org/apache/spark/launcher/SparkSubmitOptionParser.java](launcher/src/main/java/org/apache/spark/launcher/SparkSubmitOptionParser.java)
- [pom.xml](pom.xml)
- [project/SparkBuild.scala](project/SparkBuild.scala)
- [project/plugins.sbt](project/plugins.sbt)
- [python/docs/source/reference/pyspark.sql/functions.rst](python/docs/source/reference/pyspark.sql/functions.rst)
- [python/pyspark/ml/tests/connect/test_connect_function.py](python/pyspark/ml/tests/connect/test_connect_function.py)
- [python/pyspark/pipelines/__init__.py](python/pyspark/pipelines/__init__.py)
- [python/pyspark/pipelines/api.py](python/pyspark/pipelines/api.py)
- [python/pyspark/pipelines/flow.py](python/pyspark/pipelines/flow.py)
- [python/pyspark/pipelines/graph_element_registry.py](python/pyspark/pipelines/graph_element_registry.py)
- [python/pyspark/pipelines/output.py](python/pyspark/pipelines/output.py)
- [python/pyspark/pipelines/spark_connect_graph_element_registry.py](python/pyspark/pipelines/spark_connect_graph_element_registry.py)
- [python/pyspark/pipelines/tests/local_graph_element_registry.py](python/pyspark/pipelines/tests/local_graph_element_registry.py)
- [python/pyspark/pipelines/tests/test_auto_cdc_flow.py](python/pyspark/pipelines/tests/test_auto_cdc_flow.py)
- [python/pyspark/pipelines/tests/test_decorators.py](python/pyspark/pipelines/tests/test_decorators.py)
- [python/pyspark/pipelines/tests/test_graph_element_registry.py](python/pyspark/pipelines/tests/test_graph_element_registry.py)
- [python/pyspark/sql/classic/__init__.py](python/pyspark/sql/classic/__init__.py)
- [python/pyspark/sql/classic/dataframe.py](python/pyspark/sql/classic/dataframe.py)
- [python/pyspark/sql/connect/dataframe.py](python/pyspark/sql/connect/dataframe.py)
- [python/pyspark/sql/connect/functions/builtin.py](python/pyspark/sql/connect/functions/builtin.py)
- [python/pyspark/sql/connect/plan.py](python/pyspark/sql/connect/plan.py)
- [python/pyspark/sql/connect/proto/pipelines_pb2.py](python/pyspark/sql/connect/proto/pipelines_pb2.py)
- [python/pyspark/sql/connect/proto/pipelines_pb2.pyi](python/pyspark/sql/connect/proto/pipelines_pb2.pyi)
- [python/pyspark/sql/connect/proto/relations_pb2.py](python/pyspark/sql/connect/proto/relations_pb2.py)
- [python/pyspark/sql/connect/proto/relations_pb2.pyi](python/pyspark/sql/connect/proto/relations_pb2.pyi)
- [python/pyspark/sql/dataframe.py](python/pyspark/sql/dataframe.py)
- [python/pyspark/sql/functions/__init__.py](python/pyspark/sql/functions/__init__.py)
- [python/pyspark/sql/functions/builtin.py](python/pyspark/sql/functions/builtin.py)
- [python/pyspark/sql/pandas/map_ops.py](python/pyspark/sql/pandas/map_ops.py)
- [python/pyspark/sql/tests/connect/client/test_reattach.py](python/pyspark/sql/tests/connect/client/test_reattach.py)
- [python/pyspark/sql/tests/connect/test_connect_basic.py](python/pyspark/sql/tests/connect/test_connect_basic.py)
- [python/pyspark/sql/tests/connect/test_connect_function.py](python/pyspark/sql/tests/connect/test_connect_function.py)
- [python/pyspark/sql/tests/connect/test_connect_plan.py](python/pyspark/sql/tests/connect/test_connect_plan.py)
- [python/pyspark/sql/tests/connect/test_parity_dataframe.py](python/pyspark/sql/tests/connect/test_parity_dataframe.py)
- [python/pyspark/sql/tests/test_dataframe.py](python/pyspark/sql/tests/test_dataframe.py)
- [python/pyspark/sql/tests/test_functions.py](python/pyspark/sql/tests/test_functions.py)
- [repl/pom.xml](repl/pom.xml)
- [resource-managers/kubernetes/core/pom.xml](resource-managers/kubernetes/core/pom.xml)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Config.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Config.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Constants.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Constants.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStep.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStep.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStep.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStep.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/AbstractPodsAllocator.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/AbstractPodsAllocator.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePlugin.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePlugin.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManager.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManager.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackend.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackend.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/Fabric8Aliases.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/Fabric8Aliases.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStepSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStepSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStepSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStepSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePluginSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePluginSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManagerSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManagerSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackendSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackendSuite.scala)
- [resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala](resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala)
- [resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala](resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala)
- [resource-managers/kubernetes/docker/src/main/dockerfiles/spark/Dockerfile](resource-managers/kubernetes/docker/src/main/dockerfiles/spark/Dockerfile)
- [resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/R/Dockerfile](resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/R/Dockerfile)
- [resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/python/Dockerfile](resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/python/Dockerfile)
- [resource-managers/kubernetes/integration-tests/README.md](resource-managers/kubernetes/integration-tests/README.md)
- [resource-managers/kubernetes/integration-tests/pom.xml](resource-managers/kubernetes/integration-tests/pom.xml)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala)
- [resource-managers/yarn/pom.xml](resource-managers/yarn/pom.xml)
- [sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseLexer.g4](sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseLexer.g4)
- [sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseParser.g4](sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseParser.g4)
- [sql/api/src/main/scala/org/apache/spark/sql/errors/QueryParsingErrors.scala](sql/api/src/main/scala/org/apache/spark/sql/errors/QueryParsingErrors.scala)
- [sql/api/src/main/scala/org/apache/spark/sql/functions.scala](sql/api/src/main/scala/org/apache/spark/sql/functions.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ColumnResolutionHelper.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ColumnResolutionHelper.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/FunctionRegistry.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/FunctionRegistry.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/IdentifierResolution.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/IdentifierResolution.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ParameterizedQueryArgumentsValidator.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ParameterizedQueryArgumentsValidator.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveAsOfJoin.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveAsOfJoin.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveIdentifierClause.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveIdentifierClause.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/parameters.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/parameters.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/unresolved.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/unresolved.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/catalog/GlobalTempViewManager.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/catalog/GlobalTempViewManager.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/PandasAggregate.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/PandasAggregate.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/Product.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/Product.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtils.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtils.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/variant/variantExpressions.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/windowExpressions.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/windowExpressions.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/RewriteAsOfJoin.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/RewriteAsOfJoin.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/QueryExecutionMetering.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/QueryExecutionMetering.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/RuleExecutor.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/RuleExecutor.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/analysis/AnalysisErrorSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/analysis/AnalysisErrorSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtilsSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionEvalUtilsSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/expressions/variant/VariantExpressionSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/DDLParserSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/DDLParserSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/PlanParserSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/PlanParserSuite.scala)
- [sql/connect/client/jdbc/src/test/scala/org/apache/spark/sql/connect/client/jdbc/SparkConnectDatabaseMetaDataSuite.scala](sql/connect/client/jdbc/src/test/scala/org/apache/spark/sql/connect/client/jdbc/SparkConnectDatabaseMetaDataSuite.scala)
- [sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/PlanGenerationTestSuite.scala](sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/PlanGenerationTestSuite.scala)
- [sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/streaming/ClientStreamingQuerySuite.scala](sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/streaming/ClientStreamingQuerySuite.scala)
- [sql/connect/common/src/main/protobuf/spark/connect/pipelines.proto](sql/connect/common/src/main/protobuf/spark/connect/pipelines.proto)
- [sql/connect/common/src/main/protobuf/spark/connect/relations.proto](sql/connect/common/src/main/protobuf/spark/connect/relations.proto)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_is_variant_null.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_is_variant_null.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_parse_json.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_parse_json.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant_agg.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_schema_of_variant_agg.explain)
- [sql/connect/common/src/test/resources/query-tests/explain-results/function_try_parse_json.explain](sql/connect/common/src/test/resources/query-tests/explain-results/function_try_parse_json.explain)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelinesHandler.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelinesHandler.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/InvalidInputErrors.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/InvalidInputErrors.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/SparkConnectPlanner.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/SparkConnectPlanner.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/SparkDeclarativePipelinesServerSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/SparkDeclarativePipelinesServerSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/TestPipelineDefinition.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/TestPipelineDefinition.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/InvalidInputErrorsSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/InvalidInputErrorsSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectPlannerSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectPlannerSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectProtoSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectProtoSuite.scala)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt)
- [sql/core/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveSessionCatalog.scala](sql/core/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveSessionCatalog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/classic/SparkSession.scala](sql/core/src/main/scala/org/apache/spark/sql/classic/SparkSession.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/SparkSqlParser.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/SparkSqlParser.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/jdbc/connection/ConnectionProvider.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/jdbc/connection/ConnectionProvider.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/DataSourceV2Strategy.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/DataSourceV2Strategy.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/HDFSBackedStateStoreProvider.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDB.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDB.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBFileManager.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBFileManager.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateEncoder.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateEncoder.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStore.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreChangelog.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreChangelog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreConf.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/StateStoreConf.scala)
- [sql/core/src/test/resources/sql-functions/sql-expression-schema.md](sql/core/src/test/resources/sql-functions/sql-expression-schema.md)
- [sql/core/src/test/resources/sql-tests/analyzer-results/type-coercion-edge-cases.sql.out](sql/core/src/test/resources/sql-tests/analyzer-results/type-coercion-edge-cases.sql.out)
- [sql/core/src/test/resources/sql-tests/results/keywords-enforced.sql.out](sql/core/src/test/resources/sql-tests/results/keywords-enforced.sql.out)
- [sql/core/src/test/resources/sql-tests/results/keywords.sql.out](sql/core/src/test/resources/sql-tests/results/keywords.sql.out)
- [sql/core/src/test/resources/sql-tests/results/nonansi/keywords.sql.out](sql/core/src/test/resources/sql-tests/results/nonansi/keywords.sql.out)
- [sql/core/src/test/resources/sql-tests/results/type-coercion-edge-cases.sql.out](sql/core/src/test/resources/sql-tests/results/type-coercion-edge-cases.sql.out)
- [sql/core/src/test/scala/org/apache/spark/sql/AsOfJoinSQLSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/AsOfJoinSQLSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/ParametersSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/ParametersSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/TimeFunctionsSuiteBase.scala](sql/core/src/test/scala/org/apache/spark/sql/TimeFunctionsSuiteBase.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/VariantEndToEndSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/VariantEndToEndSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/VariantSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/VariantSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/connector/DataSourceV2SQLSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/connector/DataSourceV2SQLSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryCompilationErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryCompilationErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryExecutionErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryExecutionErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryParsingErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryParsingErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/GlobalTempViewSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/GlobalTempViewSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/command/PlanResolutionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/command/PlanResolutionSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/MemoryStateStore.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/MemoryStateStore.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreCheckpointFormatV2Suite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreCheckpointFormatV2Suite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreIntegrationSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreIntegrationSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/RocksDBSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreDecoupledMaintenanceSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreDecoupledMaintenanceSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreInstanceMetricSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreInstanceMetricSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/StateStoreSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/ValueStateSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/state/ValueStateSuite.scala)
- [sql/hive-thriftserver/pom.xml](sql/hive-thriftserver/pom.xml)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java)
- [sql/hive-thriftserver/src/test/scala/org/apache/spark/sql/hive/thriftserver/ThriftServerWithSparkContextSuite.scala](sql/hive-thriftserver/src/test/scala/org/apache/spark/sql/hive/thriftserver/ThriftServerWithSparkContextSuite.scala)
- [sql/hive/pom.xml](sql/hive/pom.xml)
- [streaming/pom.xml](streaming/pom.xml)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Apache Spark repository. It serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities and implementations.

---

## Core System Concepts

### Catalyst
The unified query optimization framework powering Spark SQL. It relies on immutable functional data structures in Scala and implements multiple phases: parsing, analysis, optimization, and physical planning.

- **LogicalPlan**: A declarative tree representation describing the *what* of a query, without specifying execution strategies. Implemented as the abstract class `LogicalPlan` and specific subclasses in  
  `org.apache.spark.sql.catalyst.plans.logical` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala:1-60]().
- **Physical Plan**: A concrete plan implementing the *how* of executing a query, using operators like `SortMergeJoin` or `BroadcastHashJoin`. Represented by subclasses of `SparkPlan`.
- **Analyzer**: Resolves unresolved attributes, relations, and functions within the logical plan. It uses named catalogs for table/function resolution. Main class:  
  `org.apache.spark.sql.catalyst.analysis.Analyzer` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:70-90]().

### Spark Connect
A remote client-server API for Spark enabling language-agnostic connectivity to Spark clusters via gRPC and protobuf.

- **Connect Client**: A language-native library (e.g., PySpark Connect, Scala Connect) that builds logical plans as protobuf messages.
- **Connect Server**: Executes received protobuf-encoded plans by converting them into Catalyst logical/physical plans on the Spark driver.
- **LogicalPlan (Connect)**: The Python-internal logical plan representation before serialization, defined under `pyspark.sql.connect.plan` [python/pyspark/sql/connect/plan.py:1-100]().

### SparkThrowable and Error System
A sophisticated, structured error handling system using error classes and SQLSTATE codes defined in JSON, allowing richer error semantics and consistent reporting.

- **Error Conditions**: Centralized definitions in `error-conditions.json` containing messages, SQLSTATE codes, and potential suggestions. [common/utils/src/main/resources/error/error-conditions.json:1-100]()  
- **QueryCompilationErrors**: Thrown during analysis and optimization phases for semantic errors, configuration mistakes, or unsupported features. Organized in `QueryCompilationErrors` [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala:50-155]().  
- **QueryExecutionErrors**: Runtime errors during physical query execution like cast errors, resource exhaustion, or file access failures, handled in `QueryExecutionErrors` [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala:60-160]().

---

## Code Mapping: From Concept to Entity

The diagram below connects natural language system terms to key code entities and locations to help engineers quickly locate relevant code and understand component relationships.

### Query Lifecycle Entity Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        SQL["SQL String"]
        UDF["Python UDF"]
        CONF["Configuration"]
        ERR["Error State"]
    end

    subgraph "Code Entity Space"
        SQL --> AST["AstBuilder"]
        AST --> ANALYZER["Analyzer"]
        UDF --> UDFWORKER["pyspark.sql.pandas.functions / pyspark.sql.udf.Worker (Python Side)"]
        CONF --> SQLCONF["SQLConf"]
        ERR --> ERRJSON["error-conditions.json"]
    end

    subgraph "Primary Classes & Files"
        AST --- ASTCLASS["org.apache.spark.sql.catalyst.parser.AstBuilder (AstBuilder.scala)"]
        ANALYZER --- ANALYZERCLASS["org.apache.spark.sql.catalyst.analysis.Analyzer (Analyzer.scala)"]
        SQLCONF --- SQLCONFCLASS["org.apache.spark.sql.internal.SQLConf (SQLConf.scala)"]
        UDFWORKER --- PYSPARKUDFFILE["python/pyspark/sql/pandas/functions.py, python/pyspark/sql/udf.py"]
        ERRJSON --- ERRFILE["common/utils/src/main/resources/error/error-conditions.json"]
    end
```
**Sources:**  
[sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala:65-70](),  
[sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:70-90](),  
[python/pyspark/sql/functions/builtin.py:60-80](),  
[sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:60-160](),  
[common/utils/src/main/resources/error/error-conditions.json:1-100]().

---

## Technical Terms & Abbreviations

| Term                      | Definition                                                                                   | Key Code Pointer / Location                                                            |
|---------------------------|----------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| **AQE**                   | Adaptive Query Execution. Dynamically adjusts query execution plans based on runtime stats.   | `org.apache.spark.sql.execution.adaptive.AdaptiveSparkPlanExec`                        |
| **CheckAnalysis**          | Trait used by Analyzer to ensure the analyzed logical plan is semantically valid.            | [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala:1-60]() |
| **Codegen**                | Whole-stage code generation: compiles parts of the physical plan into Java bytecode for speed. | `org.apache.spark.sql.catalyst.expressions.codegen.CodeGenerator`                      |
| **PythonEvalType**         | Enum defining evaluation modes for Python functions (e.g., SQL_BATCH_UDF, SQL_PANDAS_UDF).   | Seen in `python/pyspark/worker.py` (imports and dispatch)                              |
| **RocksDBStateStore**      | `StateStore` implementation using RocksDB to efficiently store state for Structured Streaming. | [sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala:1-100]() |
| **SessionCatalog**         | Component resolving tables, views, functions and other metadata during query analysis.      | [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:70-90]() |
| **SQLConf**                | Internal configuration registry for Spark SQL options accessible during runtime and compile-time. | [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:60-160]()      |
| **LogicalPlan (Connect)**  | Internal protobuf-backed logical plan representation in Spark Connect, prior to execution. | `pyspark.sql.connect.plan` [python/pyspark/sql/connect/plan.py:1-100]()                |

---

## Data Flow: Python to JVM (Spark Connect)

This diagram illustrates how PySpark Connect translates DataFrame operations in Python into gRPC requests and how the Spark Connect server processes them through Catalyst.

### Spark Connect Client-Server Data Flow
```mermaid
sequenceDiagram
    participant PC as "pyspark.sql.connect.dataframe.DataFrame"
    participant PL as "pyspark.sql.connect.plan.LogicalPlan"
    participant GRPC as "gRPC (Protobuf)"
    participant SC as "SparkConnectService (Scala Server)"
    participant CAT as "Catalyst Analyzer"

    Note over PC: User calls DataFrame APIs (.select, .filter, etc.)
    PC->>PL: Build logical plan nodes (e.g. Projection, Filter)
    PL->>GRPC: Serialize LogicalPlan proto
    GRPC->>SC: Receive ExecutePlanRequest
    SC->>CAT: Parse & Analyze to Catalyst LogicalPlan
    CAT-->>SC: Return analyzed plan
    SC-->>GRPC: Respond with Arrow record batches as ExecutePlanResponse
    GRPC-->>PC: Deliver results to client
```
**Sources:**  
[python/pyspark/sql/connect/dataframe.py:120-140](),  
[python/pyspark/sql/connect/plan.py:30-90](),  
[sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:70-90]().

---

## Build and Dependency Management

Apache Spark is a large modular project built primarily with Maven and SBT:

- **pom.xml**: Maven Project Object Model defining modules, versions, dependencies including Hadoop and Hive profiles. Located at repo root. [pom.xml:1-130]()  
- **SparkBuild.scala**: SBT build definition orchestrating source sets, Java version checks, multi-project settings, and protobuf generation. Key for incremental builds and testing. [project/SparkBuild.scala:40-160]()  
- **Dependency lists**: Precise dependency versions for Hadoop 3 and Hive 2.3 are maintained under `dev/deps/spark-deps-hadoop-3-hive-2.3` to manage compatibility. [dev/deps/spark-deps-hadoop-3-hive-2.3:1-150]().

---

## Glossary Summary Table

| Term / Concept         | Description                                                  | Location / Class                                                 |
|-----------------------|--------------------------------------------------------------|-----------------------------------------------------------------|
| **AstBuilder**        | Converts ANTLR parse tree into Catalyst expressions and logical plans. | `org.apache.spark.sql.catalyst.parser.AstBuilder` [AstBuilder.scala] |
| **Analyzer**          | The semantic analyzer resolving references in logical plans. | `org.apache.spark.sql.catalyst.analysis.Analyzer` [Analyzer.scala] |
| **SessionCatalog**    | Manages metadata for tables, databases, functions.           | Analyzer uses `SessionCatalog` [Analyzer.scala]                 |
| **SQLConf**           | Configuration registry for SQL-related options.              | `org.apache.spark.sql.internal.SQLConf` [SQLConf.scala]        |
| **SparkThrowable**    | Base trait for structured error reporting with SQLSTATE.     | Error classes loaded from JSON [error-conditions.json]          |
| **PythonEvalType**    | Enum representing Python execution types (UDF, Pandas UDF).  | `python/pyspark/worker.py`                                      |
| **Spark Connect (Client/Server)** | Client-server architecture for distributed query building and execution over gRPC. | Client-side: `pyspark.sql.connect.dataframe.DataFrame` <br> Server-side: `org.apache.spark.sql.connect` |
| **RocksDBStateStore** | RocksDB based state store implementation for Structured Streaming. | `sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/state/RocksDBStateStoreProvider.scala` |

---

This glossary serves as a concise yet detailed overview of key components, terms, and code artifacts fundamental to the Apache Spark codebase, aiding new contributors and engineers in navigating the system effectively.

**Sources:**  
[pom.xml:1-130](),  
[project/SparkBuild.scala:40-160](),  
[common/utils/src/main/resources/error/error-conditions.json:1-100](),  
[sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala:65-70](),  
[sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:70-90](),  
[sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:60-160](),  
[python/pyspark/sql/connect/dataframe.py:120-140](),  
[python/pyspark/sql/functions/builtin.py:60-80]()