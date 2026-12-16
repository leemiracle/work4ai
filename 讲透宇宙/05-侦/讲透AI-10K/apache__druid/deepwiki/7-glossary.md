<!-- source: DeepWiki mcp.deepwiki.com · repo apache/druid · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/sql-api.md](docs/api-reference/sql-api.md)
- [docs/api-reference/sql-jdbc.md](docs/api-reference/sql-jdbc.md)
- [docs/assets/tutorial-query-deepstorage-retention-rule.png](docs/assets/tutorial-query-deepstorage-retention-rule.png)
- [docs/configuration/index.md](docs/configuration/index.md)
- [docs/design/deep-storage.md](docs/design/deep-storage.md)
- [docs/design/segments.md](docs/design/segments.md)
- [docs/design/zookeeper.md](docs/design/zookeeper.md)
- [docs/development/extensions-contrib/compressed-big-decimal.md](docs/development/extensions-contrib/compressed-big-decimal.md)
- [docs/development/extensions-core/avro.md](docs/development/extensions-core/avro.md)
- [docs/development/extensions-core/bloom-filter.md](docs/development/extensions-core/bloom-filter.md)
- [docs/development/extensions-core/google.md](docs/development/extensions-core/google.md)
- [docs/development/extensions-core/hdfs.md](docs/development/extensions-core/hdfs.md)
- [docs/development/extensions-core/orc.md](docs/development/extensions-core/orc.md)
- [docs/development/extensions-core/test-stats.md](docs/development/extensions-core/test-stats.md)
- [docs/ingestion/hadoop.md](docs/ingestion/hadoop.md)
- [docs/ingestion/index.md](docs/ingestion/index.md)
- [docs/ingestion/native-batch.md](docs/ingestion/native-batch.md)
- [docs/ingestion/partitioning.md](docs/ingestion/partitioning.md)
- [docs/ingestion/rollup.md](docs/ingestion/rollup.md)
- [docs/ingestion/tasks.md](docs/ingestion/tasks.md)
- [docs/multi-stage-query/concepts.md](docs/multi-stage-query/concepts.md)
- [docs/multi-stage-query/examples.md](docs/multi-stage-query/examples.md)
- [docs/multi-stage-query/index.md](docs/multi-stage-query/index.md)
- [docs/multi-stage-query/known-issues.md](docs/multi-stage-query/known-issues.md)
- [docs/multi-stage-query/reference.md](docs/multi-stage-query/reference.md)
- [docs/operations/basic-cluster-tuning.md](docs/operations/basic-cluster-tuning.md)
- [docs/operations/clean-metadata-store.md](docs/operations/clean-metadata-store.md)
- [docs/operations/durable-storage.md](docs/operations/durable-storage.md)
- [docs/operations/metrics.md](docs/operations/metrics.md)
- [docs/querying/datasource.md](docs/querying/datasource.md)
- [docs/querying/math-expr.md](docs/querying/math-expr.md)
- [docs/querying/projections.md](docs/querying/projections.md)
- [docs/querying/query-from-deep-storage.md](docs/querying/query-from-deep-storage.md)
- [docs/querying/sql-aggregations.md](docs/querying/sql-aggregations.md)
- [docs/querying/sql-array-functions.md](docs/querying/sql-array-functions.md)
- [docs/querying/sql-data-types.md](docs/querying/sql-data-types.md)
- [docs/querying/sql-functions.md](docs/querying/sql-functions.md)
- [docs/querying/sql-json-functions.md](docs/querying/sql-json-functions.md)
- [docs/querying/sql-multivalue-string-functions.md](docs/querying/sql-multivalue-string-functions.md)
- [docs/querying/sql-scalar.md](docs/querying/sql-scalar.md)
- [docs/querying/sql.md](docs/querying/sql.md)
- [docs/release-info/migr-ansi-sql-null.md](docs/release-info/migr-ansi-sql-null.md)
- [docs/release-info/migr-mvd-array.md](docs/release-info/migr-mvd-array.md)
- [docs/release-info/migration-guide.md](docs/release-info/migration-guide.md)
- [docs/tutorials/tutorial-kerberos-hadoop.md](docs/tutorials/tutorial-kerberos-hadoop.md)
- [docs/tutorials/tutorial-query-deep-storage.md](docs/tutorials/tutorial-query-deep-storage.md)
- [docs/tutorials/tutorial-sql-null.md](docs/tutorials/tutorial-sql-null.md)
- [docs/tutorials/tutorial-unnest-arrays.md](docs/tutorials/tutorial-unnest-arrays.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MultiStageQueryTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MultiStageQueryTest.java)
- [extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTask.java](extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTask.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java)
- [extensions-core/kafka-extraction-namespace/src/main/java/org/apache/druid/query/lookup/KafkaLookupExtractorFactory.java](extensions-core/kafka-extraction-namespace/src/main/java/org/apache/druid/query/lookup/KafkaLookupExtractorFactory.java)
- [extensions-core/kafka-extraction-namespace/src/test/java/org/apache/druid/query/lookup/TestKafkaExtractionCluster.java](extensions-core/kafka-extraction-namespace/src/test/java/org/apache/druid/query/lookup/TestKafkaExtractionCluster.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerConfigs.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerConfigs.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTask.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTask.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskModule.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskModule.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaRecordSupplier.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaRecordSupplier.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaSamplerSpec.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaSamplerSpec.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfig.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfig.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfig.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfig.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaStringHeaderFormatTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaStringHeaderFormatTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTuningConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTuningConfigTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaRecordSupplierTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaRecordSupplierTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaSamplerSpecTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaSamplerSpecTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/KafkaResource.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/KafkaResource.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfigTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfigTest.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTask.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTask.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskRunner.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskRunner.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexingServiceModule.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexingServiceModule.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplier.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplier.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpec.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpec.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisor.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisor.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorIOConfig.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorIOConfig.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfig.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfig.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskSerdeTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskSerdeTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTuningConfigTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTuningConfigTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplierTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplierTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpecTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpecTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfigTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfigTest.java)
- [indexing-service/pom.xml](indexing-service/pom.xml)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/common/RecordSupplier.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/common/RecordSupplier.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTuningConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTuningConfig.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerAuthTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerAuthTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorStateTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorStateTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java](indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/destination/SegmentGenerationStageSpec.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/destination/SegmentGenerationStageSpec.java)
- [pom.xml](pom.xml)
- [processing/pom.xml](processing/pom.xml)
- [processing/src/main/java/org/apache/druid/guice/ExpressionModule.java](processing/src/main/java/org/apache/druid/guice/ExpressionModule.java)
- [processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java](processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java)
- [processing/src/main/java/org/apache/druid/math/expr/Parser.java](processing/src/main/java/org/apache/druid/math/expr/Parser.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/post/ExpressionPostAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/post/ExpressionPostAggregator.java)
- [processing/src/main/java/org/apache/druid/query/filter/ExpressionDimFilter.java](processing/src/main/java/org/apache/druid/query/filter/ExpressionDimFilter.java)
- [processing/src/main/java/org/apache/druid/query/filter/FilterSegmentPruner.java](processing/src/main/java/org/apache/druid/query/filter/FilterSegmentPruner.java)
- [processing/src/main/java/org/apache/druid/segment/VirtualColumn.java](processing/src/main/java/org/apache/druid/segment/VirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/VirtualColumns.java](processing/src/main/java/org/apache/druid/segment/VirtualColumns.java)
- [processing/src/main/java/org/apache/druid/segment/column/ColumnTypeFactory.java](processing/src/main/java/org/apache/druid/segment/column/ColumnTypeFactory.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/ExpressionVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/NestedObjectVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/NestedObjectVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/VirtualColumnCacheHelper.java](processing/src/main/java/org/apache/druid/segment/virtual/VirtualColumnCacheHelper.java)
- [processing/src/main/java/org/apache/druid/timeline/DataSegment.java](processing/src/main/java/org/apache/druid/timeline/DataSegment.java)
- [processing/src/main/java/org/apache/druid/timeline/partition/BaseDimensionRangeShardSpec.java](processing/src/main/java/org/apache/druid/timeline/partition/BaseDimensionRangeShardSpec.java)
- [processing/src/main/java/org/apache/druid/timeline/partition/ShardSpec.java](processing/src/main/java/org/apache/druid/timeline/partition/ShardSpec.java)
- [processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java](processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java)
- [processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java](processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java)
- [processing/src/test/java/org/apache/druid/segment/VirtualColumnsTest.java](processing/src/test/java/org/apache/druid/segment/VirtualColumnsTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumnTest.java)
- [server/pom.xml](server/pom.xml)
- [server/src/main/java/org/apache/druid/guice/AnnouncerModule.java](server/src/main/java/org/apache/druid/guice/AnnouncerModule.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java](server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java)
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java)
- [server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java](server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java)
- [server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java](server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java)
- [server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java](server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java)
- [server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java](server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java)
- [server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java](server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/CostBalancerStrategyBenchmark.java](server/src/test/java/org/apache/druid/server/coordinator/CostBalancerStrategyBenchmark.java)
- [server/src/test/java/org/apache/druid/server/coordinator/CreateDataSegments.java](server/src/test/java/org/apache/druid/server/coordinator/CreateDataSegments.java)
- [server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java](server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java](server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java)
- [server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java](server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java)
- [services/pom.xml](services/pom.xml)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestAnySqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestAnySqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestBySqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestBySqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java](sql/src/main/java/org/apache/druid/sql/http/SqlResource.java)
- [sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java](sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java](sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java)
- [sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java](sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java)
- [website/.spelling](website/.spelling)
- [website/sidebars.json](website/sidebars.json)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts essential for navigating the Apache Druid repository. It bridges high-level architectural concepts with their specific implementation classes and data structures.

## Ingestion and Task Management

Druid's ingestion system is built on a task-based architecture managed by the Overlord service.

| Term | Definition | Key Class/Code Pointer |
| :--- | :--- | :--- |
| **Task** | The fundamental unit of work in Druid. Tasks perform ingestion, compaction, or maintenance. | `org.apache.druid.indexing.common.task.Task` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:52-52]() |
| **Supervisor** | A long-running process on the Overlord that manages the lifecycle of streaming ingestion tasks (e.g., Kafka, Kinesis). | `org.apache.druid.indexing.overlord.supervisor.StreamSupervisor` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:61-61]() |
| **TaskLockbox** | The component responsible for managing locks on intervals for specific datasources to ensure atomicity and consistency during ingestion. | `org.apache.druid.indexing.overlord.TaskLockbox` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:1-1]() |
| **Handoff** | The process where a Real-time task finishes building a segment, persists it to Deep Storage, and signals a Historical node to load it. | Logic often resides in `SeekableStreamIndexTaskRunner` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:75-75]() |
| **Deep Storage** | Distributed storage (S3, HDFS, GCS) where segments are permanently stored. | Configured via `druid.storage.type` [docs/configuration/index.md:68-68]() |
| **Compaction** | A maintenance task that merges small segments into larger ones to improve query performance. | `org.apache.druid.indexing.common.task.CompactionTask` [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:1-1]() |

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:50-80](), [docs/configuration/index.md:60-70](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:1-50]()

---

## Segment Lifecycle

Segments are the core data format in Druid. Understanding their state transitions is critical for debugging data visibility issues.

### Segment State Flow
The following diagram maps the logical states of data to the code entities that manage them.

**Title: Segment Lifecycle Implementation**
```mermaid
graph TD
    subgraph "Real-time Node (Peon)"
        A["IncrementalIndex"] -- "Persist" --> B["QueryableIndex (Local Disk)"]
    end

    subgraph "Metadata & Storage"
        B -- "Task.pushSegments()" --> C["Deep Storage (S3/HDFS)"]
        B -- "IndexerSQLMetadataStorageCoordinator.announceHistoricalSegment()" --> D[("Metadata Store (MySQL/PostgreSQL)")]
    end

    subgraph "Historical Node"
        D -- "Coordinator Duty: LoadRule" --> E["SegmentLocalCacheManager"]
        E -- "Download" --> F["QueryableIndex (Local Disk)"]
    end

    style D stroke-dasharray: 5 5
```
**Sources:** [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:1-100](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:1-50]()

---

## Query Engine Terminology

Druid supports both Native queries (JSON-based) and SQL queries (translated via Calcite).

*   **Broker**: The entry point for queries. It routes queries to data-holding nodes and merges results. [server/pom.xml:24-26]()
*   **DruidRel**: A Calcite `RelNode` that represents a Druid query during the SQL planning phase. [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:1-1]()
*   **RowSignature**: Defines the column names and types for a set of rows, used extensively in the query engine to handle schema-on-read. `org.apache.druid.segment.column.RowSignature` [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java:120-120]()
*   **Virtual Column**: A column generated at query time using expressions, not stored on disk. `org.apache.druid.segment.VirtualColumn` [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java:116-116]()
*   **MSQ (Multi-Stage Query)**: An engine that allows Druid to run complex, long-running queries (like `INSERT` or `REPLACE`) using the task system. [services/pom.xml:62-64]()
*   **DART (Druid Async Real-Time)**: The interactive query engine used for high-performance async analytics. [services/pom.xml:62-64]()

**Sources:** [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java:100-130](), [server/pom.xml:20-40](), [services/pom.xml:60-65]()

---

## Metadata and Coordination

Druid relies on a metadata store and ZooKeeper for cluster-wide coordination.

**Title: Coordination and Discovery Entities**
```mermaid
graph LR
    subgraph "ZooKeeper (Service Discovery)"
        ZK["CuratorFramework"] --- AN["Announcer"]
        AN --- DR["DruidNodeDiscovery"]
    end

    subgraph "Metadata Store (Relational DB)"
        SQL["IndexerSQLMetadataStorageCoordinator"] --- SEG["druid_segments table"]
        SQL --- TASKS["druid_tasks table"]
    end

    subgraph "Coordinator Service"
        CD["CoordinatorDuty"] --> SQL
        CD --> ZK
    end

    style ZK stroke-width:2px
    style SQL stroke-width:2px
```

### Key Metadata Classes
*   **IndexerSQLMetadataStorageCoordinator**: The primary interface for interacting with the segment and task metadata in the SQL database. [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:1-1]()
*   **SqlSegmentsMetadataQuery**: Used to perform complex queries against the `druid_segments` table, such as finding used or unused segments. [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:1-1]()
*   **MetadataSupervisorManager**: Manages the persistence of Supervisor specs (e.g., Kafka ingestion configs) in the metadata store. [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:97-97]()
*   **TaskQueue**: Manages the lifecycle of tasks in the Overlord, including submission and status updates. [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:56-56]()

**Sources:** [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:1-50](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:90-100](), [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:1-50]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **HLL** | HyperLogLog | Cardinality estimation aggregator. [website/.spelling:125-125]() |
| **MV** | Multi-Value | Refers to columns containing arrays of strings. [website/.spelling:205-205]() |
| **TTFB** | Time To First Byte | Metric measuring query latency between Broker and data nodes. [docs/operations/metrics.md:61-61]() |
| **MSQ** | Multi-Stage Query | SQL-based ingestion and heavy query engine. [website/.spelling:202-202]() |
| **ZK** | ZooKeeper | Used for leader election and service discovery. [docs/configuration/index.md:128-135]() |
| **DART** | Druid Async Real-Time | Interactive query engine concepts. [services/pom.xml:62-64]() |
| **EXTERN** | External Table Function | SQL syntax to read data from external sources (S3, GCS, etc.). [docs/multi-stage-query/reference.md:40-42]() |

**Sources:** [website/.spelling:100-270](), [docs/operations/metrics.md:50-70](), [docs/configuration/index.md:130-140](), [docs/multi-stage-query/reference.md:30-60]()