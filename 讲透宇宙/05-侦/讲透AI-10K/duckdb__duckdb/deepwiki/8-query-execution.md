<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 8 Query Execution · fetched 2026-11-19 -->

# Query Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/execution/nested_loop_join/nested_loop_join_inner.cpp](src/execution/nested_loop_join/nested_loop_join_inner.cpp)
- [src/execution/nested_loop_join/nested_loop_join_mark.cpp](src/execution/nested_loop_join/nested_loop_join_mark.cpp)
- [src/execution/operator/join/physical_cross_product.cpp](src/execution/operator/join/physical_cross_product.cpp)
- [src/execution/operator/join/physical_join.cpp](src/execution/operator/join/physical_join.cpp)
- [src/execution/operator/set/physical_union.cpp](src/execution/operator/set/physical_union.cpp)
- [src/execution/physical_operator.cpp](src/execution/physical_operator.cpp)
- [src/include/duckdb/execution/executor.hpp](src/include/duckdb/execution/executor.hpp)
- [src/include/duckdb/execution/operator/join/physical_cross_product.hpp](src/include/duckdb/execution/operator/join/physical_cross_product.hpp)
- [src/include/duckdb/execution/operator/join/physical_join.hpp](src/include/duckdb/execution/operator/join/physical_join.hpp)
- [src/include/duckdb/execution/operator/set/physical_union.hpp](src/include/duckdb/execution/operator/set/physical_union.hpp)
- [src/include/duckdb/execution/physical_operator.hpp](src/include/duckdb/execution/physical_operator.hpp)
- [src/include/duckdb/execution/physical_operator_states.hpp](src/include/duckdb/execution/physical_operator_states.hpp)
- [src/include/duckdb/parallel/meta_pipeline.hpp](src/include/duckdb/parallel/meta_pipeline.hpp)
- [src/include/duckdb/parallel/pipeline.hpp](src/include/duckdb/parallel/pipeline.hpp)
- [src/include/duckdb/parallel/pipeline_executor.hpp](src/include/duckdb/parallel/pipeline_executor.hpp)
- [src/parallel/executor.cpp](src/parallel/executor.cpp)
- [src/parallel/meta_pipeline.cpp](src/parallel/meta_pipeline.cpp)
- [src/parallel/pipeline.cpp](src/parallel/pipeline.cpp)
- [src/parallel/pipeline_executor.cpp](src/parallel/pipeline_executor.cpp)

</details>



## Purpose and Scope

Query execution turns a physical plan into results. DuckDB’s execution engine represents work as physical operators, organizes that work into pipelines, and schedules pipeline tasks for execution. This page gives a high-level map of those components and points to child pages for implementation details. [src/include/duckdb/execution/physical_operator.hpp:42-64](), [src/include/duckdb/execution/executor.hpp:40-58](), [src/include/duckdb/parallel/pipeline.hpp:137-165]()

For deeper coverage, see:
- [Execution Pipeline and Scheduler](#8.1)
- [Hash Join Implementation](#8.2)
- [Other Join Algorithms](#8.3)
- [Aggregation](#8.4)
- [Window Functions](#8.5)
- [Sorting and Top-N](#8.6)
- [Table Scans and Expression Execution](#8.7)
- [Recursive CTEs and Set Operations](#8.8)

Sources: [src/include/duckdb/execution/physical_operator.hpp:42-64](), [src/include/duckdb/execution/executor.hpp:40-58](), [src/include/duckdb/parallel/pipeline.hpp:137-165]()

---

## Architecture Overview

The `Executor` owns the physical plan’s pipelines and coordinates their execution. A `Pipeline` has a source, intermediate operators, and optionally a sink; its tasks run through `PipelineExecutor`. Pipeline dependencies determine which work can begin, while the `TaskScheduler` limits parallel execution to available threads and the parallelism supported by the pipeline’s source, operators, and sink. [src/include/duckdb/execution/executor.hpp:181-198](), [src/include/duckdb/parallel/pipeline.hpp:137-165](), [src/parallel/pipeline.cpp:150-188](), [src/parallel/pipeline_executor.cpp:32-78]()

**Diagram: From physical plan to pipeline execution**

```mermaid
graph LR
    PhysicalPlan["PhysicalOperator physical plan"] --> Executor["Executor"]
    Executor --> MetaPipeline["MetaPipeline"]
    MetaPipeline --> Pipeline["Pipeline: source, operators, sink"]
    Pipeline --> PipelineTask["PipelineTask"]
    PipelineTask --> PipelineExecutor["PipelineExecutor"]
    PipelineExecutor --> TaskScheduler["TaskScheduler"]
    PipelineExecutor --> DataChunk["DataChunk flow"]
```

Sources: [src/include/duckdb/execution/physical_operator.hpp:42-64](), [src/include/duckdb/execution/executor.hpp:181-198](), [src/parallel/meta_pipeline.cpp:93-126](), [src/parallel/pipeline.cpp:43-85](), [src/parallel/pipeline_executor.cpp:32-78]()

The same model connects execution concepts to the physical-operator interface: operators can process chunks, provide source data, or participate as pipeline sinks. `PipelineExecutor` creates intermediate chunks and operator states for the operators in a pipeline. [src/include/duckdb/execution/physical_operator.hpp:105-163](), [src/parallel/pipeline_executor.cpp:58-78]()

**Diagram: Operator roles and execution entities**

```mermaid
flowchart LR
    Source["PhysicalOperator source: GetData"] --> ChunkA["DataChunk"]
    ChunkA --> Operator["PhysicalOperator operator: Execute"]
    Operator --> ChunkB["DataChunk"]
    ChunkB --> Sink["PhysicalOperator sink"]
    Pipeline["Pipeline"] --> PipelineTask["PipelineTask"]
    PipelineTask --> PipelineExecutor["PipelineExecutor"]
    PipelineExecutor --> Source
    PipelineExecutor --> Operator
    PipelineExecutor --> Sink
```

Sources: [src/include/duckdb/execution/physical_operator.hpp:105-163](), [src/include/duckdb/parallel/pipeline.hpp:52-79](), [src/parallel/pipeline_executor.cpp:32-78]()

### Pipeline construction and scheduling

`MetaPipeline::Build` starts pipeline construction by calling `BuildPipelines` on the physical operator tree. Operators can add pipelines and dependencies; for example, `PhysicalJoin::BuildJoinPipelines` constructs a child meta-pipeline for the build side and continues building the current pipeline on the probe side. The executor turns pipeline schedule stages into events, connects event dependencies, and schedules events that have no dependencies. [src/parallel/meta_pipeline.cpp:93-97](), [src/execution/operator/join/physical_join.cpp:31-83](), [src/parallel/executor.cpp:92-135]()

**Diagram: Pipeline work and dependency scheduling**

```mermaid
flowchart TD
    Build["MetaPipeline::Build"] --> BuildPipelines["PhysicalOperator::BuildPipelines"]
    BuildPipelines --> Pipelines["Pipeline objects and dependencies"]
    Pipelines --> Schedule["Executor::ScheduleEventsInternal"]
    Schedule --> Events["PipelineInitializeEvent / PipelineEvent / PipelineFinishEvent"]
    Events --> Ready["ScheduleReadyEvents"]
    Ready --> Tasks["PipelineTask"]
    Tasks --> Run["PipelineExecutor::Execute"]
```

Sources: [src/parallel/meta_pipeline.cpp:93-97](), [src/execution/operator/join/physical_join.cpp:31-83](), [src/parallel/executor.cpp:70-89](), [src/parallel/executor.cpp:92-143](), [src/parallel/pipeline.cpp:43-85]()

### Parallel execution

A pipeline can use parallel tasks when its source, sink, operators, and state allow it. `Pipeline::TryGetMaxThreads` checks those capabilities and caps the result at the scheduler’s active thread count. `PhysicalUnion` may create multiple pipelines for its children, while dependencies can preserve required ordering or constrain execution. [src/parallel/pipeline.cpp:150-188](), [src/execution/operator/set/physical_union.cpp:35-109]()

Sources: [src/parallel/pipeline.cpp:150-188](), [src/execution/operator/set/physical_union.cpp:35-109]()

---

## 1. Execution Pipeline and Scheduler

`Executor` initializes execution for a physical plan and tracks pipelines and their events. A `PipelineTask` creates a `PipelineExecutor`, which processes source data through the pipeline operators and into the sink. Tasks can execute in partial slices, allowing the caller to regain control before a pipeline is fully consumed. [src/include/duckdb/execution/executor.hpp:40-70](), [src/parallel/pipeline.cpp:43-85](), [src/parallel/pipeline_executor.cpp:32-78]()

For details on the executor, meta-pipelines, pipeline construction and scheduling, the physical-operator interface, and column binding resolution, see [Execution Pipeline and Scheduler](#8.1).

Sources: [src/include/duckdb/execution/executor.hpp:40-70](), [src/parallel/pipeline.cpp:43-85](), [src/parallel/pipeline_executor.cpp:32-78]()

---

## 2. Hash Join Implementation

Join operators can build a child pipeline for one input and use the current pipeline for the other. `PhysicalJoin::BuildJoinPipelines` adds the join to the current pipeline, builds the RHS in a child `MetaPipeline` when requested, then continues building from the LHS. Some joins can also become a source operator, which adds another child pipeline. [src/execution/operator/join/physical_join.cpp:31-83]()

For details on `JoinHashTable`, build and probe phases, external joins, partitioning, and join memory management, see [Hash Join Implementation](#8.2).

Sources: [src/execution/operator/join/physical_join.cpp:31-83]()

---

## 3. Other Join Algorithms

Join operators share pipeline construction concepts, but their execution strategies differ. For instance, `PhysicalCrossProduct` materializes its RHS in a `ColumnDataCollection` and combines it with incoming chunks; its pipeline construction is handled through the join pipeline logic. [src/execution/operator/join/physical_cross_product.cpp:22-69](), [src/execution/operator/join/physical_join.cpp:31-83]()

For details on alternative join algorithms and comparison-join plan selection, see [Other Join Algorithms](#8.3).

Sources: [src/execution/operator/join/physical_cross_product.cpp:22-69](), [src/execution/operator/join/physical_join.cpp:31-83]()

---

## 4. Aggregation

Aggregation is one of the operator families executed within the pipeline model. Depending on the operator’s role, it can consume pipeline input and may also produce output during a later execution phase; `PhysicalOperator` exposes operator execution and final-execution interfaces. [src/include/duckdb/execution/physical_operator.hpp:105-124]()

For details on aggregation operators, hash tables, aggregate functions, and ordered aggregates, see [Aggregation](#8.4).

Sources: [src/include/duckdb/execution/physical_operator.hpp:105-124]()

---

## 5. Window Functions

Window functions are another execution-operator family. Their implementation details are covered separately; at this level, they fit into the same physical-plan and pipeline execution framework as other operators. [src/include/duckdb/execution/physical_operator.hpp:42-64](), [src/include/duckdb/execution/physical_operator.hpp:105-124]()

For details on window execution and its specialized state and aggregation strategies, see [Window Functions](#8.5).

Sources: [src/include/duckdb/execution/physical_operator.hpp:42-64](), [src/include/duckdb/execution/physical_operator.hpp:105-124]()

---

## 6. Sorting and Top-N

Sorting and Top-N are execution topics covered by their own child page. The general operator interface supports per-operator state and execution, while pipelines provide the mechanism for passing chunks between operators. [src/include/duckdb/execution/physical_operator.hpp:105-124](), [src/parallel/pipeline_executor.cpp:58-78]()

For details on sorting, sorted runs, `PhysicalOrder`, `PhysicalTopN`, and related algorithms, see [Sorting and Top-N](#8.6).

Sources: [src/include/duckdb/execution/physical_operator.hpp:105-124](), [src/parallel/pipeline_executor.cpp:58-78]()

---

## 7. Table Scans and Expression Execution

A physical operator can act as a source by providing source state and data-fetching behavior. Pipelines use the source to produce chunks for intermediate operators; `PhysicalOperator` also exposes source parallelism and progress hooks. [src/include/duckdb/execution/physical_operator.hpp:155-167](), [src/parallel/pipeline_executor.cpp:52-78]()

For details on table scans, table functions, filter pushdown, and expression evaluation, see [Table Scans and Expression Execution](#8.7).

Sources: [src/include/duckdb/execution/physical_operator.hpp:155-167](), [src/parallel/pipeline_executor.cpp:52-78]()

---

## 8. Recursive CTEs and Set Operations

Set operators can expand a physical plan into multiple pipelines. `PhysicalUnion::BuildPipelines` creates pipelines for its children and uses dependencies where ordering or parallelism constraints require them. The executor also tracks recursive CTE operators as part of its execution state. [src/execution/operator/set/physical_union.cpp:35-109](), [src/include/duckdb/execution/executor.hpp:191-198]()

For details on recursive CTE execution, set operators, and CTE materialization and inlining, see [Recursive CTEs and Set Operations](#8.8).

Sources: [src/execution/operator/set/physical_union.cpp:35-109](), [src/include/duckdb/execution/executor.hpp:191-198]()

---

