<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 3 Ray Data · fetched 2026-11-13 -->

# Ray Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vale/styles/config/vocabularies/Data/accept.txt](.vale/styles/config/vocabularies/Data/accept.txt)
- [ci/lint/check-documentation-style.sh](ci/lint/check-documentation-style.sh)
- [doc/source/data/aggregating-data.md](doc/source/data/aggregating-data.md)
- [doc/source/data/api/expressions.rst](doc/source/data/api/expressions.rst)
- [doc/source/data/batch-inference.md](doc/source/data/batch-inference.md)
- [doc/source/data/batch-iteration-threads.svg](doc/source/data/batch-iteration-threads.svg)
- [doc/source/data/concurrent-dataset-execution.md](doc/source/data/concurrent-dataset-execution.md)
- [doc/source/data/custom-datasource-example.md](doc/source/data/custom-datasource-example.md)
- [doc/source/data/execution-configurations.md](doc/source/data/execution-configurations.md)
- [doc/source/data/how-to-avoid-ooms.md](doc/source/data/how-to-avoid-ooms.md)
- [doc/source/data/index.md](doc/source/data/index.md)
- [doc/source/data/inspecting-data.md](doc/source/data/inspecting-data.md)
- [doc/source/data/internals.md](doc/source/data/internals.md)
- [doc/source/data/iterating-over-data.md](doc/source/data/iterating-over-data.md)
- [doc/source/data/joining-data.md](doc/source/data/joining-data.md)
- [doc/source/data/key-concepts.md](doc/source/data/key-concepts.md)
- [doc/source/data/loading-data.md](doc/source/data/loading-data.md)
- [doc/source/data/mixing-data.md](doc/source/data/mixing-data.md)
- [doc/source/data/monitoring-your-workload.md](doc/source/data/monitoring-your-workload.md)
- [doc/source/data/performance-tips.md](doc/source/data/performance-tips.md)
- [doc/source/data/quickstart.md](doc/source/data/quickstart.md)
- [doc/source/data/saving-data.md](doc/source/data/saving-data.md)
- [doc/source/data/scaling-collation-functions.md](doc/source/data/scaling-collation-functions.md)
- [doc/source/data/shuffling-data.md](doc/source/data/shuffling-data.md)
- [doc/source/data/transforming-data.md](doc/source/data/transforming-data.md)
- [doc/source/data/working-with-images.md](doc/source/data/working-with-images.md)
- [doc/source/data/working-with-llms.md](doc/source/data/working-with-llms.md)
- [doc/source/data/working-with-pytorch.md](doc/source/data/working-with-pytorch.md)
- [doc/source/data/working-with-text.md](doc/source/data/working-with-text.md)
- [doc/source/train/user-guides/data-loading-preprocessing.md](doc/source/train/user-guides/data-loading-preprocessing.md)
- [python/ray/data/__init__.py](python/ray/data/__init__.py)
- [python/ray/data/_internal/datasource/range_datasource.py](python/ray/data/_internal/datasource/range_datasource.py)
- [python/ray/data/_internal/logical/interfaces/logical_operator.py](python/ray/data/_internal/logical/interfaces/logical_operator.py)
- [python/ray/data/_internal/logical/operators/all_to_all_operator.py](python/ray/data/_internal/logical/operators/all_to_all_operator.py)
- [python/ray/data/_internal/logical/operators/count_operator.py](python/ray/data/_internal/logical/operators/count_operator.py)
- [python/ray/data/_internal/logical/operators/from_operators.py](python/ray/data/_internal/logical/operators/from_operators.py)
- [python/ray/data/_internal/logical/operators/input_data_operator.py](python/ray/data/_internal/logical/operators/input_data_operator.py)
- [python/ray/data/_internal/logical/operators/map_operator.py](python/ray/data/_internal/logical/operators/map_operator.py)
- [python/ray/data/_internal/logical/operators/n_ary_operator.py](python/ray/data/_internal/logical/operators/n_ary_operator.py)
- [python/ray/data/_internal/logical/operators/one_to_one_operator.py](python/ray/data/_internal/logical/operators/one_to_one_operator.py)
- [python/ray/data/_internal/logical/operators/read_operator.py](python/ray/data/_internal/logical/operators/read_operator.py)
- [python/ray/data/_internal/logical/operators/streaming_split_operator.py](python/ray/data/_internal/logical/operators/streaming_split_operator.py)
- [python/ray/data/_internal/logical/operators/write_operator.py](python/ray/data/_internal/logical/operators/write_operator.py)
- [python/ray/data/_internal/logical/rules/limit_pushdown.py](python/ray/data/_internal/logical/rules/limit_pushdown.py)
- [python/ray/data/_internal/logical/rules/predicate_pushdown.py](python/ray/data/_internal/logical/rules/predicate_pushdown.py)
- [python/ray/data/_internal/logical/rules/projection_pushdown.py](python/ray/data/_internal/logical/rules/projection_pushdown.py)
- [python/ray/data/_internal/planner/plan_expression/expression_evaluator.py](python/ray/data/_internal/planner/plan_expression/expression_evaluator.py)
- [python/ray/data/_internal/planner/plan_expression/expression_visitors.py](python/ray/data/_internal/planner/plan_expression/expression_visitors.py)
- [python/ray/data/_internal/planner/plan_udf_map_op.py](python/ray/data/_internal/planner/plan_udf_map_op.py)
- [python/ray/data/dataset.py](python/ray/data/dataset.py)
- [python/ray/data/exceptions.py](python/ray/data/exceptions.py)
- [python/ray/data/expressions.py](python/ray/data/expressions.py)
- [python/ray/data/read_api.py](python/ray/data/read_api.py)
- [python/ray/data/tests/test_exceptions.py](python/ray/data/tests/test_exceptions.py)
- [python/ray/data/tests/test_execution_optimizer_limit_pushdown.py](python/ray/data/tests/test_execution_optimizer_limit_pushdown.py)
- [python/ray/data/tests/test_map.py](python/ray/data/tests/test_map.py)
- [python/ray/data/tests/test_predicate_pushdown.py](python/ray/data/tests/test_predicate_pushdown.py)
- [python/ray/data/tests/test_projection_fusion.py](python/ray/data/tests/test_projection_fusion.py)
- [python/ray/data/tests/unit/test_logical_plan.py](python/ray/data/tests/unit/test_logical_plan.py)
- [python/ray/data/tests/unit/test_no_progress_guard.py](python/ray/data/tests/unit/test_no_progress_guard.py)

</details>



## Purpose and Scope

Ray Data is Ray's distributed data processing library that provides scalable data loading, transformation, and output capabilities. The core abstraction is the `Dataset` class [python/ray/data/dataset.py:201-203](), which represents a distributed data collection produced by a pipeline of blocks. Ray Data enables memory-efficient processing through streaming execution and backpressure control, allowing datasets larger than cluster memory to be processed seamlessly across distributed nodes.

This page covers a high-level overview of Ray Data's core architecture, including the Dataset API, execution planning, data sources/sinks, streaming execution, and LLM-specific capabilities. For deep technical details, refer to the child pages:
- [Dataset API and Transformations](#3.1)
- [Data Sources and Sinks](#3.2)
- [Streaming Execution and Resource Management](#3.3)
- [Ray Data for LLMs](#3.4)

Sources: [python/ray/data/dataset.py:201-203](), [python/ray/data/_internal/logical/interfaces/logical_operator.py:16-21]()

## Architecture Overview

Ray Data uses a multi-stage compilation pipeline that translates high-level user API calls into a `LogicalPlan` [python/ray/data/_internal/logical/interfaces/logical_operator.py:16-21](), applies optimizer rules (such as predicate and limit pushdown), and lowers the plan into physical operators executed by the execution engine.

Diagram: Natural Language to Code Entity Space for Ray Data Compilation
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCode["User Dataset Definitions & Reads"]
        LogicalPlanning["Logical Plan Optimization"]
        PhysicalExecution["Streaming Execution Engine"]
    end

    subgraph "Code Entity Space"
        DatasetClass["Dataset<br/>python/ray/data/dataset.py:201-203"]
        LogicalOp["LogicalOperator<br/>python/ray/data/_internal/logical/interfaces/logical_operator.py:16-21"]
        ReadOp["Read<br/>python/ray/data/_internal/logical/operators/read_operator.py:43-49"]
        MapOp["AbstractMap<br/>python/ray/data/_internal/logical/operators/map_operator.py:56-60"]
        LimitRule["LimitPushdownRule<br/>python/ray/data/_internal/logical/rules/limit_pushdown.py:26-44"]
        PredicateRule["PredicatePushdown<br/>python/ray/data/_internal/logical/rules/predicate_pushdown.py:49-64"]
    end

    UserCode --> DatasetClass
    DatasetClass --> LogicalOp
    LogicalPlanning --> LimitRule
    LogicalPlanning --> PredicateRule
    LogicalOp --> ReadOp
    LogicalOp --> MapOp
```
Sources: [python/ray/data/dataset.py:201-203](), [python/ray/data/_internal/logical/interfaces/logical_operator.py:16-21](), [python/ray/data/_internal/logical/operators/read_operator.py:43-49](), [python/ray/data/_internal/logical/operators/map_operator.py:56-60](), [python/ray/data/_internal/logical/rules/limit_pushdown.py:26-44]()

## Dataset API and Transformations

The `Dataset` API provides core transformation primitives like `map`, `map_batches`, `filter`, `project`, and `repartition`. Transformations are lazily evaluated: operations build up a logical plan that is optimized and compiled only when an execution trigger (such as `take()`, `iter_batches()`, or a write operation) is invoked.

For details on creation methods, advanced transformations, logical/physical planning, optimizer rules, operator fusion, checkpointing, and block/Arrow integration, see [Dataset API and Transformations](#3.1).

Sources: [python/ray/data/dataset.py:201-203](), [python/ray/data/_internal/logical/operators/map_operator.py:56-60]()

## Data Sources and Sinks

Ray Data includes an extensible I/O system supporting reading from and writing to various file formats, object stores, and catalogs (Parquet, CSV, JSON, Iceberg, Delta, Lance, Kafka, ClickHouse). The I/O subsystem handles file indexing, partitioning, metadata management, and pushdown optimizations directly at the datasource boundary.

Diagram: Natural Language to Code Entity Space for Data Ingestion
```mermaid
graph TB
    subgraph "Natural Language Space"
        LoadData["Loading Data from Storage"]
        SaveData["Saving Data to Sinks"]
    end

    subgraph "Code Entity Space"
        ReadOp["Read<br/>python/ray/data/_internal/logical/operators/read_operator.py:43-49"]
        ReadFiles["ReadFiles<br/>python/ray/data/_internal/logical/operators/read_operator.py:38"]
        ExprVisitor["_ExprVisitor<br/>python/ray/data/expressions.py:98-126"]
    end

    LoadData --> ReadOp
    LoadData --> ReadFiles
    SaveData --> ExprVisitor
```

For details on datasource abstractions, read/write APIs, catalog integration, and metadata providers, see [Data Sources and Sinks](#3.2).

Sources: [python/ray/data/_internal/logical/operators/read_operator.py:38](), [python/ray/data/_internal/logical/operators/read_operator.py:43-49](), [python/ray/data/expressions.py:98-126]()

## Streaming Execution and Resource Management

The physical execution engine relies on streaming execution semantics, which schedules tasks across task pools or actor pools (`TaskPoolMapOperator`, `ActorPoolMapOperator`). It manages object reference passing, memory accounting, and dynamic backpressure propagation to prevent out-of-memory errors on large datasets.

For details on the scheduling loop, physical operators, metrics collection, and batch iteration, see [Streaming Execution and Resource Management](#3.3).

Sources: [python/ray/data/_internal/logical/operators/map_operator.py:56-60](), [python/ray/data/_internal/logical/rules/limit_pushdown.py:26-44]()

## Ray Data for LLMs

Ray Data provides specialized integration for large language model (LLM) workloads via the `ray.data.llm` module. This includes native support for high-throughput batch inference engines like vLLM and SGLang, pre-processing processor pipelines with chat templates, and scalable HTTP request orchestration.

For details on LLM capabilities and integration patterns, see [Ray Data for LLMs](#3.4).

Sources: [python/ray/data/dataset.py:201-203]()

---

