<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 1 Apache Spark Overview · fetched 2026-11-19 -->

# Apache Spark Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/branch35_scheduler.yml](.github/workflows/branch35_scheduler.yml)
- [.github/workflows/build_infra_images_cache.yml](.github/workflows/build_infra_images_cache.yml)
- [.github/workflows/build_python_3.9.yml](.github/workflows/build_python_3.9.yml)
- [.github/workflows/build_scala213.yml](.github/workflows/build_scala213.yml)
- [LICENSE-binary](LICENSE-binary)
- [NOTICE-binary](NOTICE-binary)
- [README.md](README.md)
- [assembly/pom.xml](assembly/pom.xml)
- [common/utils-java/src/main/java/org/apache/spark/util/UUIDv7Generator.java](common/utils-java/src/main/java/org/apache/spark/util/UUIDv7Generator.java)
- [common/utils-java/src/test/java/org/apache/spark/util/UUIDv7GeneratorSuite.java](common/utils-java/src/test/java/org/apache/spark/util/UUIDv7GeneratorSuite.java)
- [connector/kafka-0-10-assembly/pom.xml](connector/kafka-0-10-assembly/pom.xml)
- [connector/kafka-0-10-sql/pom.xml](connector/kafka-0-10-sql/pom.xml)
- [connector/kafka-0-10-token-provider/pom.xml](connector/kafka-0-10-token-provider/pom.xml)
- [connector/kafka-0-10/pom.xml](connector/kafka-0-10/pom.xml)
- [connector/kinesis-asl-assembly/pom.xml](connector/kinesis-asl-assembly/pom.xml)
- [connector/kinesis-asl/pom.xml](connector/kinesis-asl/pom.xml)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala)
- [core/pom.xml](core/pom.xml)
- [core/src/main/scala/org/apache/spark/SparkContext.scala](core/src/main/scala/org/apache/spark/SparkContext.scala)
- [core/src/main/scala/org/apache/spark/scheduler/DAGSchedulerEvent.scala](core/src/main/scala/org/apache/spark/scheduler/DAGSchedulerEvent.scala)
- [core/src/test/scala/org/apache/spark/SparkContextSuite.scala](core/src/test/scala/org/apache/spark/SparkContextSuite.scala)
- [core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala](core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala)
- [core/src/test/scala/org/apache/spark/internal/plugin/PluginContainerSuite.scala](core/src/test/scala/org/apache/spark/internal/plugin/PluginContainerSuite.scala)
- [dev/.scalafmt.conf](dev/.scalafmt.conf)
- [dev/deps/spark-deps-hadoop-3-hive-2.3](dev/deps/spark-deps-hadoop-3-hive-2.3)
- [dev/scalastyle](dev/scalastyle)
- [dev/spark-test-image-util/docs/build-docs](dev/spark-test-image-util/docs/build-docs)
- [dev/spark-test-image-util/docs/run-in-container](dev/spark-test-image-util/docs/run-in-container)
- [dev/spark-test-image/connect-gen-protos/Dockerfile](dev/spark-test-image/connect-gen-protos/Dockerfile)
- [docs/.bundle/config](docs/.bundle/config)
- [docs/Gemfile](docs/Gemfile)
- [docs/Gemfile.lock](docs/Gemfile.lock)
- [docs/README.md](docs/README.md)
- [docs/_plugins/build-error-docs.py](docs/_plugins/build-error-docs.py)
- [docs/_plugins/build_api_docs.rb](docs/_plugins/build_api_docs.rb)
- [hadoop-cloud/pom.xml](hadoop-cloud/pom.xml)
- [hadoop-cloud/src/test/scala/org/apache/spark/SparkContextSuite.scala](hadoop-cloud/src/test/scala/org/apache/spark/SparkContextSuite.scala)
- [launcher/pom.xml](launcher/pom.xml)
- [launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java](launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java)
- [pom.xml](pom.xml)
- [project/SparkBuild.scala](project/SparkBuild.scala)
- [project/plugins.sbt](project/plugins.sbt)
- [pyproject.toml](pyproject.toml)
- [python/README.md](python/README.md)
- [python/docs/source/development/contributing.rst](python/docs/source/development/contributing.rst)
- [python/docs/source/tutorial/pandas_on_spark/typehints.rst](python/docs/source/tutorial/pandas_on_spark/typehints.rst)
- [python/pyspark/errors/error_classes.py](python/pyspark/errors/error_classes.py)
- [python/pyspark/errors/exceptions/__init__.py](python/pyspark/errors/exceptions/__init__.py)
- [python/pyspark/errors_doc_gen.py](python/pyspark/errors_doc_gen.py)
- [python/pyspark/sql/tests/streaming/KAFKA_TESTING.md](python/pyspark/sql/tests/streaming/KAFKA_TESTING.md)
- [python/run-tests](python/run-tests)
- [repl/pom.xml](repl/pom.xml)
- [resource-managers/kubernetes/core/pom.xml](resource-managers/kubernetes/core/pom.xml)
- [resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala](resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala)
- [resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala](resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala)
- [resource-managers/kubernetes/integration-tests/pom.xml](resource-managers/kubernetes/integration-tests/pom.xml)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala)
- [resource-managers/yarn/pom.xml](resource-managers/yarn/pom.xml)
- [sql/connect/README.md](sql/connect/README.md)
- [sql/connect/common/src/main/protobuf/README.md](sql/connect/common/src/main/protobuf/README.md)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/service/SparkConnectServiceInternalServerSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/service/SparkConnectServiceInternalServerSuite.scala)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/ui/SQLAppStatusListener.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/ui/SQLAppStatusListener.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/ui/SQLListener.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/ui/SQLListener.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/SQLExecutionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/SQLExecutionSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/SQLJsonProtocolSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/SQLJsonProtocolSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/history/SQLEventFilterBuilderSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/history/SQLEventFilterBuilderSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/ui/SQLAppStatusListenerSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/ui/SQLAppStatusListenerSuite.scala)
- [sql/hive-thriftserver/pom.xml](sql/hive-thriftserver/pom.xml)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java)
- [sql/hive/pom.xml](sql/hive/pom.xml)
- [streaming/pom.xml](streaming/pom.xml)

</details>



## Purpose and Scope

This document provides a high-level technical introduction to Apache Spark's architecture, major components, and system organization. It serves as the entry point for understanding how Spark's subsystems—including Core, SQL, Structured Streaming, PySpark, MLlib, GraphX, and the new Declarative Pipelines—interact within the codebase.

For detailed technical specifications of each subsystem, refer to the following leaf pages:
- **Build & Infrastructure**: Module Structure and Maven/SBT Build, CI/CD Pipeline and Docker Infrastructure, Python Package Distribution.
- **Execution & SQL**: SQL Parsing and AST Construction, Analyzer and Logical Plan Resolution, Physical Execution and Query Planning, SparkContext, Executor, and Block Storage.
- **Language APIs**: PySpark DataFrame API and Session Management, Spark Connect Architecture, Python Function Execution (UDFs and UDTFs).
- **Streaming & State**: State Management and StateStore Interface, RocksDB State Store Implementation, Checkpointing and Recovery Mechanisms.
- **Advanced Features**: ML Pipeline API and Algorithms, Pipeline Graph Model and Execution, Graph API and Pregel.

## Project Structure and Module Organization

Apache Spark is a multi-module project managed primarily via Maven, with SBT used for development and testing. The project targets Java 17 as the primary version, with a minimum requirement of 17.0.11 [pom.xml:124-125](). The build system is configured for Scala 2.13 [pom.xml:28]().

### Major Subsystems and Modules

The project is partitioned into functional modules defined in the root [pom.xml:78-115]() and mapped in the SBT build configuration [project/SparkBuild.scala:51-86]().

| Module Path | SBT Project Reference | Key Responsibility |
|-------------|-----------------------|--------------------|
| `core` | `core` | RDD abstraction, DAGScheduler, TaskScheduler, and BlockManager. |
| `sql/catalyst` | `catalyst` | Agnostic query algebraic framework, expression system, and optimizer rules. |
| `sql/core` | `sql` | DataFrame/Dataset API, physical operators, and SparkPlan execution. |
| `sql/connect` | `connect` | gRPC server implementation for decoupled client-server execution. |
| `streaming` | `streaming` | Legacy DStream API for micro-batch processing. |
| `sql/pipelines` | `pipelines` | Spark Declarative Pipelines (SDP) for graph-based ETL modeling. |
| `mllib` | `mllib` | Distributed machine learning algorithms (ML Pipelines). |
| `graphx` | `graphx` | Graph-parallel computation API (Pregel). |
| `common/network-common` | `network-common` | Low-level Netty-based RPC and shuffle transport. |

**System Dependency and Data Flow**

This diagram bridges the conceptual "Subsystems" with the "Code Entities" (SBT `ProjectRef` names) defined in [project/SparkBuild.scala:51-72]().

```mermaid
graph TD
    subgraph "Storage & Network"
        [network-common] --> [core]
        [network-shuffle] --> [core]
        [kvstore] --> [core]
    end

    subgraph "Core Execution"
        [core] --> [catalyst]
        [unsafe] --> [catalyst]
    end

    subgraph "Structured Query & Streaming"
        [sql-api] --> [catalyst]
        [catalyst] --> [sql]
        [sql] --> [streaming]
        [sql] --> [hive]
    end

    subgraph "Client Interfaces"
        [sql] --> [connect]
        [connect-common] --> [connect]
        [sql] --> [pipelines]
    end

    subgraph "Analytics Libraries"
        [sql] --> [mllib]
        [core] --> [graphx]
    end

    style [core] stroke-width:4px
    style [catalyst] stroke-width:4px
    style [sql] stroke-width:4px
```
Sources: [pom.xml:78-115](), [project/SparkBuild.scala:51-72]()

## Core Architecture Components

### SQL Execution Pipeline (Catalyst & Tungsten)

The SQL engine transforms high-level queries into optimized JVM bytecode. This process is orchestrated by `QueryExecution` in the `sql/core` module.

1.  **Parsing**: `SqlBaseParser` (generated via ANTLR4) converts SQL strings into an initial `LogicalPlan` via `AstBuilder` [project/SparkBuild.scala:36,51-53]().
2.  **Analysis**: The `Analyzer` resolves column names and types using the `SessionCatalog`.
3.  **Optimization**: The `Optimizer` applies rule-based transformations (e.g., constant folding, predicate pushdown).
4.  **Physical Planning**: `SparkPlanner` converts the optimized logical plan into a `SparkPlan`.
5.  **Code Generation**: The "Tungsten" engine uses `WholeStageCodegenExec` to collapse multiple operators into optimized Java code.

### Spark Connect (Decoupled Architecture)

Spark Connect introduces a thin-client architecture. Instead of running a full `SparkContext` in the client process, the client sends a `LogicalPlan` (serialized via Protocol Buffers) to the `SparkConnectService` [sql/connect/server/pom.xml:28-101]().

**Connect Protocol Bridge**

```mermaid
sequenceDiagram
    participant Client as "pyspark.sql.connect.client"
    participant gRPC as "gRPC (protoVersion: 4.33.5)"
    participant Server as "sql/connect/server (SparkConnectPlanner)"
    participant Core as "sql/core (QueryExecution)"

    Note over Client: Build proto.Relation
    Client->>gRPC: ExecutePlanRequest
    gRPC->>Server: Receive Protobuf
    Server->>Server: transformRelation()
    Note right of Server: Converts Proto to Catalyst LogicalPlan
    Server->>Core: dataset.collect()
    Core-->>Server: InternalRow Iterator
    Server->>gRPC: Arrow RecordBatches
    gRPC-->>Client: pandas.DataFrame / Row
```
Sources: [project/SparkBuild.scala:58-60,99](), [pom.xml:136](), [sql/connect/server/pom.xml:28-101]()

### Structured Streaming and State Management

Structured Streaming provides fault-tolerant, exactly-once stream processing built on the SQL engine. A key differentiator is the `StateStore` abstraction, which allows stateful operators to persist data across micro-batches.

*   **StateStore**: An interface for key-value storage used by streaming providers [sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala:24]().
*   **RocksDB Provider**: A high-performance state store implementation using native RocksDB, preferred for large state sizes [pom.xml:132]().
*   **Checkpointing**: Managed by `CheckpointFileManager`, ensuring state can be recovered from distributed storage (HDFS/S3) after failure.

### MLlib and Machine Learning

MLlib is Spark's scalable machine learning library. It transitioned from RDD-based APIs to the `DataFrame`-based "ML Pipeline" API.
*   **Estimators**: Algorithms that can be fit on a `DataFrame` to produce a `Model`.
*   **Transformers**: Components that transform one `DataFrame` into another (e.g., `VectorAssembler`).
*   **Pipelines**: A sequence of ML stages represented as a `Pipeline` object [pom.xml:92-93]().

### Declarative Pipelines (SDP)

The `pipelines` module introduces a declarative way to define dataflow graphs. Unlike the imperative `DataFrame` API, SDP allows users to define a `DataflowGraph` where nodes represent datasets and edges represent transformations, facilitating better visualization and optimization of complex ETL workflows [project/SparkBuild.scala:67,70]().

## Build and Dependency Management

The build system is a critical part of the Spark infrastructure, managing hundreds of dependencies across different profiles.

### Dependency Profiles
The build supports several profiles to include/exclude specific integrations:
*   **Hive**: Enabled via `-Phive`, including `sql/hive` and `sql/hive-thriftserver` [project/SparkBuild.scala:51-53]().
*   **Kafka**: Enabled via `-Pkafka-0-10`, including connectors for streaming and SQL [project/SparkBuild.scala:52,55-56]().
*   **Kubernetes**: Enabled via `-Pkubernetes`, including the resource manager for K8s deployment [project/SparkBuild.scala:74-77]().

### External Dependencies
Spark relies on several core libraries for its performance and functionality:
*   **Netty**: For high-performance shuffle and RPC transport [pom.xml:151]().
*   **Jackson**: For JSON processing and serialization [dev/deps/spark-deps-hadoop-3-hive-2.3:106-112]().
*   **Arrow**: For columnar data exchange in PySpark [dev/deps/spark-deps-hadoop-3-hive-2.3:20-25]().
*   **Protobuf**: Used by Spark Connect for plan serialization [pom.xml:136]().

Sources: [pom.xml:124-156](), [project/SparkBuild.scala:51-86,99](), [dev/deps/spark-deps-hadoop-3-hive-2.3:1-112]()

---

