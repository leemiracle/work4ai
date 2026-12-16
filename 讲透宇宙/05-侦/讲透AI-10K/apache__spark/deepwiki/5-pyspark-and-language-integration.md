<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 5 PySpark and Language Integration · fetched 2026-11-19 -->

# PySpark and Language Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_coverage.yml](.github/workflows/build_coverage.yml)
- [.github/workflows/build_main.yml](.github/workflows/build_main.yml)
- [.github/workflows/build_python_minimum.yml](.github/workflows/build_python_minimum.yml)
- [.gitignore](.gitignore)
- [bin/spark-shell](bin/spark-shell)
- [common/tags/src/main/java/org/apache/spark/annotation/ClassicOnly.java](common/tags/src/main/java/org/apache/spark/annotation/ClassicOnly.java)
- [core/src/main/scala/org/apache/spark/deploy/PythonRunner.scala](core/src/main/scala/org/apache/spark/deploy/PythonRunner.scala)
- [dev/create-release/generate-llms-txt.py](dev/create-release/generate-llms-txt.py)
- [dev/create-release/release-build.sh](dev/create-release/release-build.sh)
- [dev/create-release/vote.tmpl](dev/create-release/vote.tmpl)
- [dev/make-distribution.sh](dev/make-distribution.sh)
- [dev/run-pip-tests](dev/run-pip-tests)
- [dev/run-tests.py](dev/run-tests.py)
- [dev/sparktestsupport/modules.py](dev/sparktestsupport/modules.py)
- [dev/sparktestsupport/utils.py](dev/sparktestsupport/utils.py)
- [dev/test-dependencies.sh](dev/test-dependencies.sh)
- [docs/app-dev-spark-connect.md](docs/app-dev-spark-connect.md)
- [launcher/src/main/java/org/apache/spark/launcher/AbstractCommandBuilder.java](launcher/src/main/java/org/apache/spark/launcher/AbstractCommandBuilder.java)
- [launcher/src/main/java/org/apache/spark/launcher/SparkClassCommandBuilder.java](launcher/src/main/java/org/apache/spark/launcher/SparkClassCommandBuilder.java)
- [launcher/src/main/java/org/apache/spark/launcher/SparkLauncher.java](launcher/src/main/java/org/apache/spark/launcher/SparkLauncher.java)
- [launcher/src/main/java/org/apache/spark/launcher/SparkSubmitCommandBuilder.java](launcher/src/main/java/org/apache/spark/launcher/SparkSubmitCommandBuilder.java)
- [launcher/src/test/java/org/apache/spark/launcher/SparkClassCommandBuilderSuite.java](launcher/src/test/java/org/apache/spark/launcher/SparkClassCommandBuilderSuite.java)
- [launcher/src/test/java/org/apache/spark/launcher/SparkSubmitCommandBuilderSuite.java](launcher/src/test/java/org/apache/spark/launcher/SparkSubmitCommandBuilderSuite.java)
- [python/asv](python/asv)
- [python/benchmarks/README.md](python/benchmarks/README.md)
- [python/benchmarks/__init__.py](python/benchmarks/__init__.py)
- [python/benchmarks/asv.conf.json](python/benchmarks/asv.conf.json)
- [python/benchmarks/bench_arrow.py](python/benchmarks/bench_arrow.py)
- [python/pyspark/errors/error-conditions.json](python/pyspark/errors/error-conditions.json)
- [python/pyspark/sql/classic/dataframe.py](python/pyspark/sql/classic/dataframe.py)
- [python/pyspark/sql/connect/dataframe.py](python/pyspark/sql/connect/dataframe.py)
- [python/pyspark/sql/connect/plan.py](python/pyspark/sql/connect/plan.py)
- [python/pyspark/sql/connect/proto/relations_pb2.py](python/pyspark/sql/connect/proto/relations_pb2.py)
- [python/pyspark/sql/connect/proto/relations_pb2.pyi](python/pyspark/sql/connect/proto/relations_pb2.pyi)
- [python/pyspark/sql/connect/session.py](python/pyspark/sql/connect/session.py)
- [python/pyspark/sql/conversion.py](python/pyspark/sql/conversion.py)
- [python/pyspark/sql/dataframe.py](python/pyspark/sql/dataframe.py)
- [python/pyspark/sql/pandas/conversion.py](python/pyspark/sql/pandas/conversion.py)
- [python/pyspark/sql/pandas/serializers.py](python/pyspark/sql/pandas/serializers.py)
- [python/pyspark/sql/session.py](python/pyspark/sql/session.py)
- [python/pyspark/sql/tests/arrow/test_arrow_udtf.py](python/pyspark/sql/tests/arrow/test_arrow_udtf.py)
- [python/pyspark/sql/tests/connect/arrow/test_parity_arrow.py](python/pyspark/sql/tests/connect/arrow/test_parity_arrow.py)
- [python/pyspark/sql/tests/connect/test_connect_basic.py](python/pyspark/sql/tests/connect/test_connect_basic.py)
- [python/pyspark/sql/tests/connect/test_connect_plan.py](python/pyspark/sql/tests/connect/test_connect_plan.py)
- [python/pyspark/sql/tests/connect/test_connect_session.py](python/pyspark/sql/tests/connect/test_connect_session.py)
- [python/pyspark/sql/tests/connect/test_parity_dataframe.py](python/pyspark/sql/tests/connect/test_parity_dataframe.py)
- [python/pyspark/sql/tests/test_conversion.py](python/pyspark/sql/tests/test_conversion.py)
- [python/pyspark/sql/tests/test_dataframe.py](python/pyspark/sql/tests/test_dataframe.py)
- [python/pyspark/worker.py](python/pyspark/worker.py)
- [resource-managers/kubernetes/integration-tests/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/PythonTestsSuite.scala](resource-managers/kubernetes/integration-tests/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/PythonTestsSuite.scala)
- [resource-managers/kubernetes/integration-tests/tests/pyfiles_connect.py](resource-managers/kubernetes/integration-tests/tests/pyfiles_connect.py)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ColumnResolutionHelper.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ColumnResolutionHelper.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/IdentifierResolution.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/IdentifierResolution.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ParameterizedQueryArgumentsValidator.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ParameterizedQueryArgumentsValidator.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveIdentifierClause.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveIdentifierClause.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/parameters.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/parameters.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/unresolved.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/unresolved.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/QueryExecutionMetering.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/QueryExecutionMetering.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/RuleExecutor.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/RuleExecutor.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/sources/FakeCommandRunner.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/sources/FakeCommandRunner.scala)
- [sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/SparkSessionE2ESuite.scala](sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/SparkSessionE2ESuite.scala)
- [sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/UnsupportedFeaturesSuite.scala](sql/connect/client/jvm/src/test/scala/org/apache/spark/sql/connect/UnsupportedFeaturesSuite.scala)
- [sql/connect/common/src/main/protobuf/spark/connect/relations.proto](sql/connect/common/src/main/protobuf/spark/connect/relations.proto)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/ConnectClientUnsupportedErrors.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/ConnectClientUnsupportedErrors.scala)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/SparkSession.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/SparkSession.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/InvalidInputErrors.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/InvalidInputErrors.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/SparkConnectPlanner.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/SparkConnectPlanner.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/InvalidInputErrorsSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/InvalidInputErrorsSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectPlannerSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectPlannerSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectProtoSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/planner/SparkConnectProtoSuite.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/classic/SparkSession.scala](sql/core/src/main/scala/org/apache/spark/sql/classic/SparkSession.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/jdbc/connection/ConnectionProvider.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/jdbc/connection/ConnectionProvider.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/python/BatchEvalPythonExec.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/python/BatchEvalPythonExec.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/python/BatchEvalPythonUDTFExec.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/python/BatchEvalPythonUDTFExec.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/ParametersSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/ParametersSuite.scala)
- [sql/gen-sql-api-docs.py](sql/gen-sql-api-docs.py)

</details>



## Purpose and Scope

This page provides a high-level overview of PySpark, the Python API for Apache Spark, and the integration of other languages like R and the new language-agnostic UDF framework. PySpark bridges the Python runtime with Spark's JVM-based engine through two primary execution models: **Classic PySpark** (using Py4J) and **Spark Connect** (using gRPC).

The architecture supports distributed DataFrame operations, complex Python function execution (UDFs/UDTFs), and seamless interoperability with the Python data science ecosystem (Pandas, Arrow, Numpy).

For detailed technical specifications, refer to the following child pages:
- [PySpark DataFrame API and Session Management](#5.1) — Details on `SparkSession` creation, the unified `DataFrame` interface, and lifecycle management.
- [Spark Connect Architecture](#5.2) — Deep dive into the gRPC protocol, client-server decoupling, and `LogicalPlan` serialization.
- [Python Function Execution (UDFs and UDTFs)](#5.3) — Technical details on worker process management, `PythonEvalType` dispatch, and UDTF lifecycles.
- [Data Serialization and Arrow Integration](#5.4) — In-depth look at `ArrowStreamSerializer`, type conversion, and zero-copy data transfer strategies.
- [Pandas API on Spark](#5.5) — Documentation on the pandas-compatible layer (formerly Koalas) and its implementation on Spark.
- [SparkR (R API)](#5.6) — Overview of the R language integration and `SparkR` package architecture.
- [Language-Agnostic UDF Worker Framework](#5.7) — Details on the experimental framework for multi-language UDF execution using gRPC.

## High-Level Component Architecture

PySpark provides a polymorphic `DataFrame` interface [python/pyspark/sql/dataframe.py:78-150]() that abstracts away the underlying communication layer. Depending on the session configuration, operations are either proxied to the JVM via Py4J or serialized into Protobuf plans for Spark Connect.

### System Overview Diagram

```mermaid
graph TB
    subgraph PythonRuntime["Python Runtime"]
        UserApp["User Application"]
        PySession["pyspark.sql.SparkSession"]
        PyDF["pyspark.sql.DataFrame"]
        PyWorker["pyspark/worker.py"]
    end
    
    subgraph Communication["Communication Layer"]
        Py4J["Py4J (Classic)"]
        gRPC["gRPC / Protobuf (Connect)"]
    end
    
    subgraph JVMRuntime["Spark JVM (Driver/Executors)"]
        JSession["org.apache.spark.sql.SparkSession"]
        JDF["org.apache.spark.sql.Dataset"]
        ConnectServer["SparkConnectService"]
        Planner["SparkConnectPlanner"]
    end

    UserApp --> PySession
    PySession --> PyDF
    
    PyDF -- "Classic Mode" --> Py4J
    Py4J --> JSession
    
    PyDF -- "Connect Mode" --> gRPC
    gRPC --> ConnectServer
    ConnectServer --> Planner
    Planner --> JSession
    
    JSession --> JDF
    JDF -- "UDF Execution" --> PyWorker
```

**Sources:**
- [python/pyspark/sql/dataframe.py:78-150]()
- [python/pyspark/sql/session.py:180-214]()
- [python/pyspark/sql/connect/dataframe.py:113-141]()
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/SparkConnectPlanner.scala:90-100]()

## Key Subsystems

### 1. DataFrame API and Session Management
PySpark's entry point is the `SparkSession` [python/pyspark/sql/session.py:180](). In Classic mode, it manages the local JVM lifecycle. In Connect mode, it utilizes a `SparkConnectClient` [python/pyspark/sql/connect/session.py:55](). The `DataFrame` class provides a DSL for relational operations like `select`, `filter`, and `join`, which is shared between classic and remote modes [python/pyspark/sql/dataframe.py:78]().
*For details, see [PySpark DataFrame API and Session Management](#5.1).*

### 2. Spark Connect Architecture
Spark Connect introduces a thin-client architecture. The Python client builds a `LogicalPlan` [python/pyspark/sql/connect/dataframe.py:129]() which is serialized into Protobuf and sent over gRPC to the `SparkConnectPlanner` [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/SparkConnectPlanner.scala:90](). This allows for decoupled upgrades and better stability for client applications.
*For details, see [Spark Connect Architecture](#5.2).*

### 3. Python Function Execution (UDFs)
When a query requires Python logic (e.g., Scalar UDFs or UDTFs), Spark launches a `pyspark/worker.py` process on executors [python/pyspark/worker.py:18](). The worker communicates with the JVM using various `PythonEvalType` codes [python/pyspark/worker.py:62]() to handle different execution modes like pandas UDFs or iterator-based UDFs.
*For details, see [Python Function Execution (UDFs and UDTFs)](#5.3).*

### 4. Data Serialization and Arrow Integration
To minimize the cost of Python-JVM data transfer, Spark utilizes Apache Arrow. Classes like `ArrowStreamSerializer` [python/pyspark/sql/pandas/serializers.py:88]() and `ArrowBatchTransformer` [python/pyspark/sql/conversion.py:74]() enable efficient, columnar data exchange, especially for Pandas-based operations where `pa.RecordBatch` is the primary unit of transfer [python/pyspark/sql/pandas/serializers.py:113]().
*For details, see [Data Serialization and Arrow Integration](#5.4).*

### 5. Pandas API on Spark
This subsystem allows users to run existing Pandas code on Spark with minimal changes. It implements the Pandas `DataFrame` and `Series` objects on top of Spark's distributed engine, leveraging the `pyspark.pandas` module.
*For details, see [Pandas API on Spark](#5.5).*

### 6. SparkR (R Integration)
SparkR provides an R-native interface to Spark. It includes a distributed DataFrame implementation and allows R users to run R functions on Spark executors through a mechanism similar to PySpark's worker architecture.
*For details, see [SparkR (R API)](#5.6).*

### 7. Language-Agnostic UDF Worker Framework
A new experimental framework (SPIP SPARK-55278) introduces a `WorkerDispatcher` and gRPC-based protocol to support UDFs in any language [dev/sparktestsupport/modules.py:225](). This framework standardizes how Spark interacts with external language workers.
*For details, see [Language-Agnostic UDF Worker Framework](#5.7).*

## Code Entity Mapping

The following diagram bridges the natural language concepts of "UDF Execution" and "Connect Protocol" to the specific classes and files in the codebase.

```mermaid
graph LR
    subgraph "Logical Space"
        UDFExec["UDF Execution"]
        ConnectProto["Connect Protocol"]
        WorkerMgmt["Worker Management"]
    end

    subgraph "Code Entity Space"
        WorkerPy["python/pyspark/worker.py"]
        ConnectPlanner["SparkConnectPlanner.scala"]
        ArrowSer["ArrowStreamSerializer"]
        RunnerConf["RunnerConf"]
    end

    UDFExec --- WorkerPy
    UDFExec --- ArrowSer
    ConnectProto --- ConnectPlanner
    WorkerMgmt --- RunnerConf
```

**Sources:**
- [python/pyspark/worker.py:18-45]()
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/planner/SparkConnectPlanner.scala:90-100]()
- [python/pyspark/sql/pandas/serializers.py:88-103]()
- [python/pyspark/worker.py:124-196]()

## Language Interoperability Matrix

| Feature | PySpark (Classic) | PySpark (Connect) | SparkR | UDF Worker (SPIP) |
| :--- | :--- | :--- | :--- | :--- |
| **Bridge** | Py4J | gRPC | R-JVM Socket | gRPC |
| **Serialization** | Pickle / Arrow | Protobuf / Arrow | R Serialization | gRPC / Arrow |
| **Lazy Execution** | JVM-side | Python-side | JVM-side | Shared |
| **Client Type** | Thick (requires JVM) | Thin (Pure Python) | Thick (requires JVM) | Agnostic |
| **UDF Worker** | `worker.py` | `worker.py` | `RWorker` | `WorkerDispatcher` |

**Sources:**
- [python/pyspark/sql/session.py:180-214]()
- [python/pyspark/sql/connect/session.py:117-124]()
- [python/pyspark/worker.py:63-96]()
- [dev/sparktestsupport/modules.py:225-235]()

---

