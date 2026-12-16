<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 9 Declarative Pipelines (SDP) · fetched 2026-11-19 -->

# Declarative Pipelines (SDP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/spark-pipelines](bin/spark-pipelines)
- [core/src/main/scala/org/apache/spark/deploy/SparkPipelines.scala](core/src/main/scala/org/apache/spark/deploy/SparkPipelines.scala)
- [core/src/test/scala/org/apache/spark/deploy/SparkPipelinesSuite.scala](core/src/test/scala/org/apache/spark/deploy/SparkPipelinesSuite.scala)
- [docs/declarative-pipelines-programming-guide.md](docs/declarative-pipelines-programming-guide.md)
- [python/pyspark/pipelines/__init__.py](python/pyspark/pipelines/__init__.py)
- [python/pyspark/pipelines/api.py](python/pyspark/pipelines/api.py)
- [python/pyspark/pipelines/cli.py](python/pyspark/pipelines/cli.py)
- [python/pyspark/pipelines/flow.py](python/pyspark/pipelines/flow.py)
- [python/pyspark/pipelines/graph_element_registry.py](python/pyspark/pipelines/graph_element_registry.py)
- [python/pyspark/pipelines/init_cli.py](python/pyspark/pipelines/init_cli.py)
- [python/pyspark/pipelines/output.py](python/pyspark/pipelines/output.py)
- [python/pyspark/pipelines/spark_connect_graph_element_registry.py](python/pyspark/pipelines/spark_connect_graph_element_registry.py)
- [python/pyspark/pipelines/spark_connect_pipeline.py](python/pyspark/pipelines/spark_connect_pipeline.py)
- [python/pyspark/pipelines/tests/local_graph_element_registry.py](python/pyspark/pipelines/tests/local_graph_element_registry.py)
- [python/pyspark/pipelines/tests/test_auto_cdc_flow.py](python/pyspark/pipelines/tests/test_auto_cdc_flow.py)
- [python/pyspark/pipelines/tests/test_cli.py](python/pyspark/pipelines/tests/test_cli.py)
- [python/pyspark/pipelines/tests/test_decorators.py](python/pyspark/pipelines/tests/test_decorators.py)
- [python/pyspark/pipelines/tests/test_graph_element_registry.py](python/pyspark/pipelines/tests/test_graph_element_registry.py)
- [python/pyspark/pipelines/tests/test_init_cli.py](python/pyspark/pipelines/tests/test_init_cli.py)
- [python/pyspark/pipelines/tests/test_spark_connect.py](python/pyspark/pipelines/tests/test_spark_connect.py)
- [python/pyspark/sql/connect/proto/pipelines_pb2.py](python/pyspark/sql/connect/proto/pipelines_pb2.py)
- [python/pyspark/sql/connect/proto/pipelines_pb2.pyi](python/pyspark/sql/connect/proto/pipelines_pb2.pyi)
- [sql/connect/common/src/main/protobuf/spark/connect/pipelines.proto](sql/connect/common/src/main/protobuf/spark/connect/pipelines.proto)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelineEventSender.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelineEventSender.scala)
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelinesHandler.scala](sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelinesHandler.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/PythonTestDepsChecker.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/PythonTestDepsChecker.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/EndToEndAPISuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/EndToEndAPISuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PipelineEventSenderSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PipelineEventSenderSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PipelineEventStreamSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PipelineEventStreamSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PipelineRefreshFunctionalSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PipelineRefreshFunctionalSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/SparkDeclarativePipelinesServerSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/SparkDeclarativePipelinesServerSuite.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/SparkDeclarativePipelinesServerTest.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/SparkDeclarativePipelinesServerTest.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/TestPipelineDefinition.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/TestPipelineDefinition.scala)
- [sql/pipelines/pom.xml](sql/pipelines/pom.xml)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/AutoCdcReservedNames.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/AutoCdcReservedNames.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/ChangeArgs.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/ChangeArgs.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/Scd1BatchProcessor.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/Scd1BatchProcessor.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/Scd2BatchProcessor.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/Scd2BatchProcessor.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/common/GraphStates.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/common/GraphStates.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/Flow.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/Flow.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/FlowExecution.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/FlowExecution.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/FlowPlanner.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/FlowPlanner.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/PipelineExecution.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/PipelineExecution.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/PipelineUpdateContext.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/PipelineUpdateContext.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/PipelineUpdateContextImpl.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/PipelineUpdateContextImpl.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/QueryOrigin.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/QueryOrigin.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/logging/ConstructPipelineEvent.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/logging/ConstructPipelineEvent.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/logging/FlowProgressEventLogger.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/logging/FlowProgressEventLogger.scala)
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/logging/PipelineEvent.scala](sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/logging/PipelineEvent.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/AutoCdcCatalogExecutionTestBase.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/AutoCdcCatalogExecutionTestBase.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/AutoCdcFlowSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/AutoCdcFlowSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/ChangeArgsSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/ChangeArgsSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd1BatchProcessorMergeSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd1BatchProcessorMergeSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd1BatchProcessorSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd1BatchProcessorSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd1ForeachBatchHandlerSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd1ForeachBatchHandlerSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd2BatchProcessorMergeSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd2BatchProcessorMergeSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd2BatchProcessorSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/autocdc/Scd2BatchProcessorSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcGraphExecutionTestMixin.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcGraphExecutionTestMixin.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcOutOfOrderConvergenceSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcOutOfOrderConvergenceSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1AuxiliaryTableDurabilitySuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1AuxiliaryTableDurabilitySuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1FullRefreshSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1FullRefreshSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1KeyDriftSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1KeyDriftSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1MultiPipelineSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1MultiPipelineSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1SchemaEvolutionSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1SchemaEvolutionSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1SinglePipelineSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1SinglePipelineSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1TargetTableDurabilitySuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/graph/AutoCdcScd1TargetTableDurabilitySuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/logging/ConstructPipelineEventSuite.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/logging/ConstructPipelineEventSuite.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/utils/APITest.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/utils/APITest.scala)
- [sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/utils/ExecutionTest.scala](sql/pipelines/src/test/scala/org/apache/spark/sql/pipelines/utils/ExecutionTest.scala)

</details>



Spark Declarative Pipelines (SDP) is a framework for building reliable and maintainable ETL pipelines using a declarative model [docs/declarative-pipelines-programming-guide.md:25-28](). Instead of manually orchestrating task dependencies, users define the desired state of datasets (Tables, Materialized Views, etc.) and the "flows" of data between them. The SDP engine then constructs a dataflow graph, handles dependency resolution, and manages execution across batch and streaming workloads [docs/declarative-pipelines-programming-guide.md:34-36]().

---

### Core Architecture and Entity Mapping

The following diagram bridges the high-level pipeline concepts to the internal code entities used in the Spark Connect protocol and the Python API. This illustrates how user-facing pipeline constructs map to the underlying Scala and protobuf definitions, as well as to Python API classes and CLI components.

**SDP Concept to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserPipeline["Pipeline Project"]
        UserFlow["Flow (Transformation)"]
        UserDataset["Dataset (Target)"]
    end

    subgraph "Code Entity Space (Python/Proto)"
        PSpec["PipelineSpec (pyspark.pipelines.cli)"]
        GERegistry["GraphElementRegistry\n(pyspark.pipelines.graph_element_registry)"]
        PCommand["PipelineCommand (pipelines.proto)"]
        PFlow["DefineFlow (pipelines.proto)"]
        POutput["DefineOutput (pipelines.proto)"]
    end

    subgraph "Server Side (Scala)"
        PipelinesHandler["PipelinesHandler\n(sql/connect/server/src/main/scala)"]
        DataflowGraph["DataflowGraph\n(sql/connect/server/src/test/scala)"]
        FlowClass["Flow, AutoCdcFlow\n(sql/pipelines/src/main/scala)"]
    end

    UserPipeline --> PSpec
    UserPipeline --> GERegistry
    UserFlow --> PFlow
    UserDataset --> POutput
    GERegistry --> PCommand
    PCommand --> PipelinesHandler
    PipelinesHandler --> DataflowGraph
    DataflowGraph --> FlowClass
```

**Sources:**  
- [python/pyspark/pipelines/cli.py:92-109](),  
- [sql/connect/common/src/main/protobuf/spark/connect/pipelines.proto:33-44](),  
- [python/pyspark/sql/connect/proto/pipelines_pb2.pyi:93-184](),  
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelinesHandler.scala:18-139](),  
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/Flow.scala:17-180]()

---

### Key Concepts

#### Flows and Datasets

* **Flows**: The foundational unit of processing in SDP. A flow encapsulates a transformation that reads from input datasets, applies user-defined logic, and writes to a target dataset. Flows support both batch and streaming execution semantics. Flows are represented as `DefineFlow` messages in the Spark Connect proto and `Flow` classes on the server side [docs/declarative-pipelines-programming-guide.md:50-52](), [sql/connect/common/src/main/protobuf/spark/connect/pipelines.proto:125-148]().

* **Datasets**: Entities that flows write to. SDP supports multiple dataset types:
  - **Streaming Tables**: Tables with one or many streaming flows writing incrementally [docs/declarative-pipelines-programming-guide.md:67]().
  - **Materialized Views**: Batch-only precomputed views materialized into tables [docs/declarative-pipelines-programming-guide.md:68]().
  - **Temporary Views**: Session-scoped intermediate views referenced by flows [docs/declarative-pipelines-programming-guide.md:69]().
  
These datasets correspond to the `DefineOutput` proto message, and are registered through the `GraphElementRegistry` on the client, which relays commands to the Spark Connect server [python/pyspark/pipelines/spark_connect_graph_element_registry.py:40-135]().

---

### Pipeline Execution Lifecycle

SDP operates by first creating a **DataflowGraph** on the Spark Connect server that tracks all flows and datasets, manages dependencies, and validates the pipeline. The user registers flows and outputs via the `GraphElementRegistry` interface, implemented on the client side by `SparkConnectGraphElementRegistry` which converts Python API objects into protobuf commands sent over gRPC [python/pyspark/pipelines/spark_connect_graph_element_registry.py:40-135](). 

The Spark Connect server implements `PipelinesHandler` that dispatches these pipeline commands—such as creating or dropping dataflow graphs, defining flows and outputs, and starting pipeline runs—to the underlying analysis and execution engines [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelinesHandler.scala:47-140]().

During runtime, the pipeline state is analyzed and planned using components such as `FlowAnalysis`, `FlowPlanner`, and `PipelineExecution`, which coordinate the orchestration of batch and streaming tasks according to the logical dependencies modeled in the dataflow graph [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala:52-134]().

**Execution Component Interaction**

```mermaid
graph LR
    subgraph "Client (PySpark)"
        CLI["spark-pipelines CLI"]
        PyAPI["pyspark.pipelines API"]
        GERegistry["SparkConnectGraphElementRegistry"]
    end

    subgraph "Server (Spark Connect)"
        PH["PipelinesHandler"]
        DFG["DataflowGraph"]
        PE["PipelineExecution"]
    end

    CLI --> PyAPI
    PyAPI --> GERegistry
    GERegistry -- "PipelineCommand (gRPC)" --> PH
    PH -- "manage and execute" --> DFG
    PH -- "execute pipeline runs" --> PE
    PE -- "orchestrates flows and datasets" --> DFG
```

**Sources:**  
- [python/pyspark/pipelines/cli.py:47-51](),  
- [sql/connect/server/src/main/scala/org/apache/spark/sql/connect/pipelines/PipelinesHandler.scala:18-140](),  
- [python/pyspark/pipelines/spark_connect_graph_element_registry.py:40-135](),  
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala:52-134]()

---

### Component Overview

#### [Pipeline Graph Model and Execution](#9.1)

This module encapsulates the internal representation of a pipeline's logical structure as a dataflow graph composed of `Flow` and `Dataset` elements.  

- **DataflowGraph** tracks the elements and their dependencies.  
- **Flows** represent the transformation logic, including typed flows like `AutoCdcFlow` for CDC streaming.  
- **FlowAnalysis** ensures graph correctness (e.g., acyclicity, valid inputs).  
- **GraphExecution** and **PipelineExecution** manage execution phases and orchestration.  
- **FlowPlanner** generates physical plans and handles CDC semantics with AutoCDC SCD1/SCD2 support.

This complex lifecycle manages streaming and batch semantics seamlessly. 

For detailed design and API, see [Pipeline Graph Model and Execution](#9.1).  

**Sources:**  
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala:52-134](),  
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/graph/Flow.scala:17-180](),  
- [sql/pipelines/src/main/scala/org/apache/spark/sql/pipelines/autocdc/Scd2BatchProcessor.scala:18-141]()

#### [Pipelines Python API and CLI](#9.2)

User interaction with SDP typically happens through the Python API and CLI tools:

- **Python API**: The `pyspark.pipelines` namespace provides decorators such as `@dp.table`, `@dp.materialized_view`, and `@dp.flow` to declaratively define pipeline components in Python. The API supports specifying table details, spark configurations, schemas, and more. Flow functions execute Spark SQL transformations.  
- **CLI (`spark-pipelines`)**: Commands like `init`, `run`, and others empower users to create pipeline projects, launch executions, and monitor progress. The CLI parses pipeline spec YAML files (`spark-pipeline.yaml`) describing pipeline metadata and source code locations.  
- **SparkConnectGraphElementRegistry**: Bridges the Python API and server, serializing pipeline components into protobuf commands, supporting remote execution using Spark Connect.

For the full API surface, example usage, and interaction with pipeline management commands, see [Pipelines Python API and CLI](#9.2).

**Sources:**  
- [python/pyspark/pipelines/api.py:35-185](),  
- [python/pyspark/pipelines/cli.py:18-151](),  
- [python/pyspark/pipelines/spark_connect_graph_element_registry.py:40-135](),  
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/pipelines/PythonPipelineSuite.scala:40-134]()

---

### Pipeline Specification

Pipelines are configured via a YAML specification file conventionally named `spark-pipeline.yaml` or `spark-pipeline.yml` located in the project directory [docs/declarative-pipelines-programming-guide.md:79-88]().

This spec file defines top-level metadata and runtime parameters:

| Field             | Description                                         | Source                                  |
|-------------------|-----------------------------------------------------|----------------------------------------|
| `name`            | Unique identifier for the pipeline                   | [python/pyspark/pipelines/cli.py:103]()  |
| `storage`         | Root directory for checkpoint and streaming metadata | [python/pyspark/pipelines/cli.py:104]()  |
| `libraries`       | List of glob patterns identifying pipeline source files | [python/pyspark/pipelines/cli.py:108]()  |
| `catalog`         | Default catalog name for pipeline datasets            | [python/pyspark/pipelines/cli.py:105]()  |
| `database`        | Default database/schema name for pipeline datasets     | [python/pyspark/pipelines/cli.py:106]()  |
| `configuration`   | Map of Spark SQL configurations at pipeline runtime    | [python/pyspark/pipelines/cli.py:107]()  |

The `spark-pipelines init` command assists in bootstrapping a pipeline project along with this spec file.

**Sources:**  
- [python/pyspark/pipelines/cli.py:55-190](),  
- [docs/declarative-pipelines-programming-guide.md:79-88]()

---

This page offers a high-level overview of Spark Declarative Pipelines (SDP), highlighting the key abstractions, system architecture, and user interfaces. For detailed information, please consult the child pages:

- [Pipeline Graph Model and Execution](#9.1)  
- [Pipelines Python API and CLI](#9.2)

---

