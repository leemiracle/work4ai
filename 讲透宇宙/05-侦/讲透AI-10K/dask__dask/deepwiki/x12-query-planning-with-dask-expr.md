<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Query Planning with dask-expr · fetched 2026-11-19 -->

# Query Planning with dask-expr

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_expr.py](dask/_expr.py)
- [dask/dataframe/dask_expr/_collection.py](dask/dataframe/dask_expr/_collection.py)
- [dask/dataframe/dask_expr/_expr.py](dask/dataframe/dask_expr/_expr.py)
- [dask/dataframe/dask_expr/_groupby.py](dask/dataframe/dask_expr/_groupby.py)
- [dask/dataframe/dask_expr/_indexing.py](dask/dataframe/dask_expr/_indexing.py)
- [dask/dataframe/dask_expr/_reductions.py](dask/dataframe/dask_expr/_reductions.py)
- [dask/dataframe/dask_expr/_repartition.py](dask/dataframe/dask_expr/_repartition.py)
- [dask/dataframe/dask_expr/_util.py](dask/dataframe/dask_expr/_util.py)
- [dask/dataframe/dask_expr/diagnostics/_analyze.py](dask/dataframe/dask_expr/diagnostics/_analyze.py)
- [dask/dataframe/dask_expr/io/_delayed.py](dask/dataframe/dask_expr/io/_delayed.py)
- [dask/dataframe/dask_expr/io/io.py](dask/dataframe/dask_expr/io/io.py)
- [dask/dataframe/dask_expr/io/parquet.py](dask/dataframe/dask_expr/io/parquet.py)
- [dask/dataframe/dask_expr/io/tests/test_distributed.py](dask/dataframe/dask_expr/io/tests/test_distributed.py)
- [dask/dataframe/dask_expr/io/tests/test_io.py](dask/dataframe/dask_expr/io/tests/test_io.py)
- [dask/dataframe/dask_expr/io/tests/test_parquet.py](dask/dataframe/dask_expr/io/tests/test_parquet.py)
- [dask/dataframe/dask_expr/tests/test_collection.py](dask/dataframe/dask_expr/tests/test_collection.py)
- [dask/dataframe/dask_expr/tests/test_core.py](dask/dataframe/dask_expr/tests/test_core.py)
- [dask/dataframe/dask_expr/tests/test_groupby.py](dask/dataframe/dask_expr/tests/test_groupby.py)
- [dask/dataframe/dask_expr/tests/test_indexing.py](dask/dataframe/dask_expr/tests/test_indexing.py)
- [dask/tests/test_expr.py](dask/tests/test_expr.py)
- [docs/source/dataframe-best-practices.rst](docs/source/dataframe-best-practices.rst)
- [docs/source/dataframe-categoricals.rst](docs/source/dataframe-categoricals.rst)
- [docs/source/dataframe-design.rst](docs/source/dataframe-design.rst)
- [docs/source/dataframe-hive.rst](docs/source/dataframe-hive.rst)
- [docs/source/dataframe-joins.rst](docs/source/dataframe-joins.rst)
- [docs/source/dataframe-parquet.rst](docs/source/dataframe-parquet.rst)
- [docs/source/how-to/selecting-the-collection-backend.rst](docs/source/how-to/selecting-the-collection-backend.rst)

</details>



## Purpose and Scope

This document covers the `dask-expr` backend for Dask DataFrame, which provides logical query planning and optimization. It explains how DataFrame operations are represented as expression trees, optimized through multiple passes (including column projection and predicate pushdown), and materialized into task graphs for execution.

The `dask-expr` system is built on a standalone expression engine designed to look and feel like a standard Dask DataFrame while providing a logical layer for query optimization [dask/dataframe/dask_expr/_expr.py:71-76]().

---

## Architecture Overview

The `dask-expr` system transforms DataFrame operations into an intermediate expression representation before generating task graphs. This enables global optimization across multiple operations before any execution planning occurs.

Title: Dask-Expr Architecture and Execution Flow
```mermaid
graph TB
    subgraph "User Code Space"
        API["FrameBase API Calls<br/>(dask/dataframe/dask_expr/_collection.py)"]
    end
    
    subgraph "Logical Planning Space"
        EXPR["Expr Tree Node<br/>(dask/dataframe/dask_expr/_expr.py)"]
        OPT["Optimizer.optimize()<br/>(dask/_expr.py)"]
    end
    
    subgraph "Physical Execution Space"
        HLG["HighLevelGraph<br/>(dask/highlevelgraph.py)"]
        TASK["Task Specification<br/>(dask/_task_spec.py)"]
        SCHED["Scheduler<br/>(distributed/scheduler.py)"]
    end
    
    API -- "instantiates" --> EXPR
    EXPR -- "optimized by" --> OPT
    OPT -- "materializes via _layer()" --> HLG
    HLG -- "converted to" --> TASK
    TASK -- "executed by" --> SCHED
```

**Key Components:**
- `dask/dataframe/dask_expr/_collection.py`: Contains the high-level API classes like `DataFrame`, `Series`, and `Index` which wrap expressions [dask/dataframe/dask_expr/_collection.py:25-27]().
- `dask/dataframe/dask_expr/_expr.py`: Defines the `Expr` base class and specific expression nodes for dataframe operations [dask/dataframe/dask_expr/_expr.py:71-76]().
- `dask/_expr.py`: The core expression engine providing tree traversal, hashing, and the base `optimize` function [dask/_expr.py:45-51]().

**Sources:** [dask/dataframe/dask_expr/_collection.py:160-169](), [dask/dataframe/dask_expr/_expr.py:71-99](), [dask/_expr.py:45-69]()

---

## Expression System

### Expression Tree Structure

Each DataFrame operation creates an `Expr` node that references parent expressions. Unlike eager evaluation, no task graph is built until `.compute()` or `.persist()` is called, allowing the optimizer to view and optimize the entire logical plan. Expressions are immutable and rely on `deterministic_token` for identification [dask/_expr.py:136-143]().

Title: Expression Entity Relationship
```mermaid
graph TD
    DF["DataFrame<br/>(dask_expr._collection)"]
    EXPR["Expr<br/>(dask_expr._expr)"]
    OPERANDS["operands list<br/>(dask._expr)"]
    
    DF -- "wraps .expr" --> EXPR
    EXPR -- "contains" --> OPERANDS
    OPERANDS -- "refers to" --> EXPR
```

**Common Expression Classes:**

| Expression Class | Purpose | Location |
|-----------------|---------|----------|
| `ReadParquet` | Logical read from Parquet | `dask/dataframe/dask_expr/io/parquet.py` |
| `Projection` | Column selection (`df[['a']]`) | `dask/dataframe/dask_expr/_expr.py` |
| `Filter` | Boolean indexing (`df[df.x > 0]`) | `dask/dataframe/dask_expr/_expr.py` |
| `Merge` | Join operations | `dask/dataframe/dask_expr/_merge.py` |
| `GroupByChunk` | Partition-wise grouping | `dask/dataframe/dask_expr/_groupby.py` |
| `BlockwiseIO` | Base for optimized I/O | `dask/dataframe/dask_expr/io/io.py` |

**Sources:** [dask/dataframe/dask_expr/_expr.py:163-168](), [dask/dataframe/dask_expr/io/parquet.py:30-46](), [dask/dataframe/dask_expr/io/io.py:69-71](), [dask/dataframe/dask_expr/_groupby.py:195-200]()

---

## Optimization Pipeline

The optimization process is triggered via `Expr.optimize()` [dask/dataframe/dask_expr/_expr.py:97-98](). It uses several `OptimizerStage` levels to transform the tree [dask/_expr.py:23-30]().

### Column Projection

Column projection (or "selection pushdown") is handled primarily in `BlockwiseIO._simplify_up` [dask/dataframe/dask_expr/io/io.py:76-94](). When a `Projection` is found above an I/O node, the I/O node is updated to only read the required columns.

- **Mechanism**: The function `determine_column_projection` calculates the minimal set of columns needed by the parent and its dependents [dask/dataframe/dask_expr/io/io.py:84-86]().
- **Benefit**: Reduces I/O bandwidth and memory usage by never loading unneeded data from the backend [dask/dataframe/dask_expr/io/parquet.py:120-137]().

### Predicate Pushdown

Predicate pushdown moves `Filter` expressions into the I/O layer. For Parquet, this is implemented in `ReadParquet` and `ReadParquetPyarrowFS` [dask/dataframe/dask_expr/io/parquet.py:193-205]().

- **Parquet Integration**: Filters are converted to PyArrow expressions and passed to the fragment reader [dask/dataframe/dask_expr/io/parquet.py:196-202]().
- **Row Group Skipping**: The engine uses Parquet statistics (min/max) to skip row groups that cannot satisfy the predicate [dask/dataframe/dask_expr/io/parquet.py:52-60]().

### Fusion and Tuning

- **Blockwise Fusion**: Adjacent partition-wise operations are fused into a single `Task` to reduce graph overhead [dask/dataframe/dask_expr/io/io.py:92-101]().
- **Tuning**: Expressions can implement `_tune_up` and `_tune_down` to suggest optimizations based on their position in the tree [dask/_expr.py:72-76](). For example, `FusedIO` uses `_fusion_buckets` to combine multiple small partitions into larger ones [dask/dataframe/dask_expr/io/io.py:154-172]().

**Sources:** [dask/dataframe/dask_expr/io/io.py:76-94](), [dask/dataframe/dask_expr/io/parquet.py:193-205](), [dask/_expr.py:72-76](), [dask/dataframe/dask_expr/io/io.py:154-172]()

---

## GroupBy and Aggregations

The `Aggregation` class allows defining custom map-reduce operations [dask/dataframe/dask_expr/_groupby.py:98-151](). The logical plan for a GroupBy operation typically involves:

1. **GroupByChunk**: Partition-wise grouping and partial aggregation [dask/dataframe/dask_expr/_groupby.py:195-200]().
2. **Shuffle/RearrangeByColumn**: Moving data across partitions so that all values for a key are co-located [dask/dataframe/dask_expr/_groupby.py:44-45]().
3. **Aggregation**: Final reduction on the shuffled data.

The optimizer can adjust `split_out` (the number of output partitions) based on the grouping keys to balance partition sizes [dask/dataframe/dask_expr/_groupby.py:92-96]().

**Sources:** [dask/dataframe/dask_expr/_groupby.py:98-151](), [dask/dataframe/dask_expr/_groupby.py:195-200](), [dask/dataframe/dask_expr/_groupby.py:92-96]()

---

## Materialization to Task Graphs

Once optimized, the `Expr` tree must be converted into a Dask `HighLevelGraph`.

1. **__dask_graph__**: The entry point for materialization [dask/dataframe/dask_expr/_expr.py:101-105]().
2. **_layer()**: Each expression node implements `_layer()` to return a dictionary of tasks or a `Blockwise` layer [dask/dataframe/dask_expr/io/io.py:60-66]().
3. **_task()**: Defines the actual Python function call and arguments for a specific partition [dask/dataframe/dask_expr/io/io.py:142-152]().

Title: Materialization Detail
```mermaid
graph LR
    subgraph "Expression Node"
        EX["Expr Instance"]
        L_FUNC["_layer()"]
        T_FUNC["_task(key, index)"]
    end
    
    subgraph "Task Spec"
        TASK["Task(fn, *args, **kwargs)"]
        EXEC["execute_graph()"]
    end
    
    EX -- "calls" --> L_FUNC
    L_FUNC -- "generates" --> T_FUNC
    T_FUNC -- "returns" --> TASK
    TASK -- "run by" --> EXEC
```

**Sources:** [dask/dataframe/dask_expr/_expr.py:101-105](), [dask/dataframe/dask_expr/io/io.py:60-66](), [dask/dataframe/dask_expr/io/io.py:142-152](), [dask/_expr.py:225-235]()

---

## Integration with Parquet I/O

The Parquet implementation in `dask-expr` is highly optimized to interact with the logical planner.

- **FragmentWrapper**: Wraps PyArrow fragments to delay serialization until the task is actually executed on a worker [dask/dataframe/dask_expr/io/parquet.py:115-130]().
- **FusedParquetIO**: A specialized I/O node that can load multiple Parquet files in a single task to reduce overhead [dask/dataframe/dask_expr/io/io.py:178-185]().
- **Metadata Management**: Uses `pq.FileMetaData` and global `_metadata` files to calculate divisions and partition boundaries without reading data [dask/dataframe/dask_expr/io/parquet.py:233-240]().

**Sources:** [dask/dataframe/dask_expr/io/parquet.py:115-130](), [dask/dataframe/dask_expr/io/io.py:178-185](), [dask/dataframe/dask_expr/io/parquet.py:233-240]()

---

