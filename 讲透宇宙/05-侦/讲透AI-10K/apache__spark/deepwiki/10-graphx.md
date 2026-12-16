<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 10 GraphX · fetched 2026-11-19 -->

# GraphX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-binary](LICENSE-binary)
- [NOTICE-binary](NOTICE-binary)
- [assembly/pom.xml](assembly/pom.xml)
- [connector/kafka-0-10-assembly/pom.xml](connector/kafka-0-10-assembly/pom.xml)
- [connector/kafka-0-10-sql/pom.xml](connector/kafka-0-10-sql/pom.xml)
- [connector/kafka-0-10-token-provider/pom.xml](connector/kafka-0-10-token-provider/pom.xml)
- [connector/kafka-0-10/pom.xml](connector/kafka-0-10/pom.xml)
- [connector/kinesis-asl-assembly/pom.xml](connector/kinesis-asl-assembly/pom.xml)
- [connector/kinesis-asl/pom.xml](connector/kinesis-asl/pom.xml)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala)
- [core/pom.xml](core/pom.xml)
- [core/src/main/scala/org/apache/spark/ContextCleaner.scala](core/src/main/scala/org/apache/spark/ContextCleaner.scala)
- [core/src/main/scala/org/apache/spark/MapOutputTracker.scala](core/src/main/scala/org/apache/spark/MapOutputTracker.scala)
- [core/src/main/scala/org/apache/spark/StreamingShuffleOutputTracker.scala](core/src/main/scala/org/apache/spark/StreamingShuffleOutputTracker.scala)
- [core/src/main/scala/org/apache/spark/scheduler/ActiveJob.scala](core/src/main/scala/org/apache/spark/scheduler/ActiveJob.scala)
- [core/src/main/scala/org/apache/spark/scheduler/DAGScheduler.scala](core/src/main/scala/org/apache/spark/scheduler/DAGScheduler.scala)
- [core/src/main/scala/org/apache/spark/scheduler/ShuffleMapStage.scala](core/src/main/scala/org/apache/spark/scheduler/ShuffleMapStage.scala)
- [core/src/main/scala/org/apache/spark/scheduler/Stage.scala](core/src/main/scala/org/apache/spark/scheduler/Stage.scala)
- [core/src/main/scala/org/apache/spark/scheduler/TaskSet.scala](core/src/main/scala/org/apache/spark/scheduler/TaskSet.scala)
- [core/src/main/scala/org/apache/spark/scheduler/TaskSetManager.scala](core/src/main/scala/org/apache/spark/scheduler/TaskSetManager.scala)
- [core/src/main/scala/org/apache/spark/shuffle/streaming/StreamingShuffleManager.scala](core/src/main/scala/org/apache/spark/shuffle/streaming/StreamingShuffleManager.scala)
- [core/src/test/scala/org/apache/spark/ContextCleanerSuite.scala](core/src/test/scala/org/apache/spark/ContextCleanerSuite.scala)
- [core/src/test/scala/org/apache/spark/MapOutputTrackerSuite.scala](core/src/test/scala/org/apache/spark/MapOutputTrackerSuite.scala)
- [core/src/test/scala/org/apache/spark/StreamingShuffleOutputTrackerSuite.scala](core/src/test/scala/org/apache/spark/StreamingShuffleOutputTrackerSuite.scala)
- [core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala](core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala)
- [core/src/test/scala/org/apache/spark/scheduler/DAGSchedulerSuite.scala](core/src/test/scala/org/apache/spark/scheduler/DAGSchedulerSuite.scala)
- [core/src/test/scala/org/apache/spark/scheduler/TaskSetManagerSuite.scala](core/src/test/scala/org/apache/spark/scheduler/TaskSetManagerSuite.scala)
- [core/src/test/scala/org/apache/spark/shuffle/PipelinedShuffleRoutingSuite.scala](core/src/test/scala/org/apache/spark/shuffle/PipelinedShuffleRoutingSuite.scala)
- [dev/.scalafmt.conf](dev/.scalafmt.conf)
- [dev/deps/spark-deps-hadoop-3-hive-2.3](dev/deps/spark-deps-hadoop-3-hive-2.3)
- [hadoop-cloud/pom.xml](hadoop-cloud/pom.xml)
- [launcher/pom.xml](launcher/pom.xml)
- [launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java](launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java)
- [pom.xml](pom.xml)
- [project/SparkBuild.scala](project/SparkBuild.scala)
- [project/plugins.sbt](project/plugins.sbt)
- [repl/pom.xml](repl/pom.xml)
- [resource-managers/kubernetes/core/pom.xml](resource-managers/kubernetes/core/pom.xml)
- [resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala](resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala)
- [resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala](resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala)
- [resource-managers/kubernetes/integration-tests/pom.xml](resource-managers/kubernetes/integration-tests/pom.xml)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala)
- [resource-managers/yarn/pom.xml](resource-managers/yarn/pom.xml)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala)
- [sql/hive-thriftserver/pom.xml](sql/hive-thriftserver/pom.xml)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java)
- [sql/hive/pom.xml](sql/hive/pom.xml)
- [streaming/pom.xml](streaming/pom.xml)

</details>



GraphX is Apache Spark's component for graphs and graph-parallel computation. It extends the distributed RDD abstraction with a property graph model, enabling expressive and performant graph analytics within the Spark ecosystem.

The core idea of GraphX is to represent a directed multigraph, where:
- Each vertex can have associated user-defined properties.
- Each edge can have user-defined properties.
- Graph computations are expressed as operations on this graph, supporting both structural and attribute transformations.

GraphX provides a rich set of operators and an optimized Pregel API for iterative algorithms, as well as a library of built-in graph algorithms and utilities to simplify graph analytics.

GraphX is integrated into Spark's core build modules, appearing as a project module in `pom.xml` and within the SBT build configuration, confirming its status as a first-class Spark component [pom.xml:91-91](), [project/SparkBuild.scala:62-63]().

---

## Graph Abstraction

The foundational abstraction in GraphX is the `Graph[VD, ED]` type parameterized by vertex data type `VD` and edge data type `ED`.

Key components include:
- **Vertices:** Represented internally as a `VertexRDD[VD]`. This is an RDD of pairs `(VertexId, VD)` where `VertexId` uniquely identifies each vertex.
- **Edges:** Represented internally as an `EdgeRDD[ED]`, essentially an RDD of `Edge` objects parameterized by `ED`.
- **Triplets:** The `EdgeTriplet[VD, ED]` view pairs each edge with the data of its source and destination vertices, facilitating computations that combine edge and vertex attributes.

This rich representation enables graph-specific joins, aggregations, and transformations to be performed as distributed operations while leveraging Spark's optimization.

For a detailed exposition of the property graph model, operational primitives (`subgraph`, `joinVertices`, `aggregateMessages`), and structural types like `EdgeTriplet`, see the child page **[Graph API and Pregel](#10.1)**.

---

## Computation Model and Pregel API

GraphX implements a highly optimized version of the Pregel API, a Bulk Synchronous Parallel computation model originally from Google. Pregel abstracts a vertex-centric message-passing paradigm where graph algorithms are expressed as a sequence of supersteps involving:
- A vertex program to update vertex state based on received messages.
- A message sending procedure for vertices to send messages along edges.
- A message combiner function to aggregate messages destined to the same vertex.

The computation proceeds in iterations until a termination condition is met.

In addition to Pregel, GraphX equips the `Graph` abstraction with:
- **GraphOps:** A set of commonly used operators and algorithms (implicitly available on `Graph` instances) for tasks like subgraph extraction, vertex joins, and message aggregation.
- **PartitionStrategy:** Strategies that govern how vertices and edges are partitioned across the cluster to reduce communication and balance load. This directly impacts the efficiency of graph computations.
- **GraphLoader:** Utilities to construct graphs from external datasets, like edge lists on disk.

Refer to **[Graph API and Pregel](#10.1)** for implementation details of Pregel, partition strategies, and graph loading mechanisms.

---

## Built-in Graph Algorithms

GraphX ships with a collection of standard graph algorithms implemented on top of its core abstractions. These algorithms illustrate practical applications of GraphX’s expressive API and computational model, and include:

- **PageRank:** Computes the ranking of vertices by importance, useful in web page ranking and social network analysis.
- **Connected Components:** Detects maximal connected subsets of vertices within the graph.
- **Triangle Count:** Counts the number of triangles passing through each vertex, often used to measure clustering coefficients in social networks.
- **Shortest Paths:** Provides shortest paths from given landmark vertices to all other vertices in the graph.
- **Strongly Connected Components:** Identifies strongly connected subgraphs.

Alongside algorithms, GraphX provides utility classes and functions to help with graph manipulations and optimizations.

See **[Graph Algorithms and Utilities](#10.2)** for a deep-dive into these algorithms, example usage, and supporting utilities.

---

## System Architecture and Entity Mapping

GraphX is built on top of Spark Core's distributed execution engine. The graph abstractions (`Graph`, `VertexRDD`, `EdgeRDD`, etc.) are ultimately backed by Spark Core `RDD`s, which are scheduled and executed in Spark's job scheduler framework.

The diagram below illustrates the mapping from GraphX’s high-level graph abstractions to the internal Spark Core entities:

### GraphX to Spark Core Entity Mapping
```mermaid
graph TD
    subgraph "GraphX API Space"
        G["Graph[VD, ED]"]
        V["VertexRDD[VD]"]
        E["EdgeRDD[ED]"]
        T["EdgeTriplet[VD, ED]"]
    end

    subgraph "Spark Core Entity Space"
        R1["RDD[(VertexId, VD)]"]
        R2["RDD[Edge[ED]]"]
        DS["DAGScheduler"]
        TS["TaskScheduler"]
    end

    G --> V
    G --> E
    V --> R1
    E --> R2
    R1 --> DS
    R2 --> DS
    DS --> TS
```

- The `Graph[VD, ED]` holds vertices as a `VertexRDD[VD]` and edges as an `EdgeRDD[ED]`.
- Each `VertexRDD` and `EdgeRDD` internally wraps Spark `RDD`s.
- These RDDs are submitted to Spark's `DAGScheduler` for stage planning and task execution.
- The `DAGScheduler` sends tasks to the `TaskScheduler` responsible for cluster-wide task dispatch.

This layered architecture allows GraphX to leverage Spark's fault tolerance, scheduling, and resource management while focusing on graph-specific abstractions and optimizations.

Sources for this overview include the SBT project references in [project/SparkBuild.scala:62-68]() and the scheduler components in Spark Core [core/src/main/scala/org/apache/spark/scheduler/DAGScheduler.scala:59-72]().

---

## Module Dependencies

GraphX depends fundamentally on the `spark-core` module for distributed data processing and task scheduling and often integrates with `spark-mllib` for graph-related machine learning.

| Module            | Purpose                                     | Source Reference            |
|-------------------|---------------------------------------------|-----------------------------|
| `spark-core`      | RDD abstraction, task scheduling, DAG execution | [core/pom.xml:28-30]()      |
| `spark-graphx`    | Graph-parallel computation                    | [pom.xml:91-91]()           |
| `spark-mllib`     | Machine learning algorithms (graph pipelines) | [mllib/pom.xml:28-30]()     |

---

## Code Entity Relationship Diagram

The diagram below shows key GraphX classes and their relationships within the Spark codebase:

```mermaid
classDiagram
    class Graph {
        +VertexRDD vertices
        +EdgeRDD edges
        +GraphOps ops
        +subgraph()
        +mapVertices()
        +aggregateMessages()
    }
    class VertexRDD {
        +RDD[(VertexId, VD)]
    }
    class EdgeRDD {
        +RDD[Edge[ED]]
    }
    class Pregel {
        +apply(graph, initialMsg)
    }
    class GraphOps {
        +pageRank()
        +connectedComponents()
        +triangleCount()
        +shortestPaths()
    }
    Graph *-- VertexRDD
    Graph *-- EdgeRDD
    Graph ..> Pregel : uses
    Graph --> GraphOps : implicit ops
```

- `Graph` is composed of `VertexRDD` and `EdgeRDD`.
- `Pregel` provides the iterative computation model applied on `Graph` objects.
- `GraphOps` grants access to built-in algorithms available as implicit extensions on `Graph`.
- Operations like `subgraph`, `mapVertices`, and `aggregateMessages` are available on `Graph` for graph transformations.

---

## Child Pages

For detailed documentation on GraphX components, see the child pages:

- **[Graph API and Pregel](#10.1):** Covers the `Graph[VD,ED]` abstraction, vertex and edge RDDs, edge triplets, graph operations, partitioning strategies, the Pregel API, and graph loading utilities.
- **[Graph Algorithms and Utilities](#10.2):** Documents built-in graph algorithms (PageRank, Connected Components, Triangle Count, Shortest Paths, Strongly Connected Components), supportive utilities, and common example patterns.

---

Sources:  
- [pom.xml:91-91]()  
- [project/SparkBuild.scala:62-68]()  
- [core/src/main/scala/org/apache/spark/scheduler/DAGScheduler.scala:59-72]()  
- [core/pom.xml:28-30]()  
- [assembly/pom.xml:63-66]()

---

