<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page GroupBy and Aggregation · fetched 2026-11-19 -->

# GroupBy and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/_compat.py](dask/dataframe/_compat.py)
- [dask/dataframe/groupby.py](dask/dataframe/groupby.py)
- [dask/dataframe/tests/test_arithmetics_reduction.py](dask/dataframe/tests/test_arithmetics_reduction.py)
- [dask/dataframe/tests/test_groupby.py](dask/dataframe/tests/test_groupby.py)
- [docs/source/dataframe-groupby.rst](docs/source/dataframe-groupby.rst)

</details>



## Purpose and Scope

This document describes Dask DataFrame's GroupBy and Aggregation system, which implements split-apply-combine operations for distributed data analysis. The system provides pandas-compatible groupby functionality with parallel execution across partitions. This page details the implementation of the `Aggregation` class, the chunk/combine/agg/finalize pattern, and the mechanics of shuffling required for unaligned groupings.

## Overview

GroupBy operations in Dask DataFrame follow a map-reduce pattern optimized for distributed computation. The system decomposes aggregations into stages that can be executed in parallel across partitions, then combined to produce final results. This approach minimizes data movement while maintaining compatibility with pandas groupby semantics.

### Architecture Diagram: Natural Language to Code Entity Space

This diagram maps the high-level concepts of the GroupBy system to specific functions and classes in the codebase.

```mermaid
graph TB
    subgraph "User API (dask.dataframe.groupby)"
        GB["DataFrameGroupBy / SeriesGroupBy"]
        AGG_METHOD["Aggregation Methods<br/>.sum(), .mean(), .var()"]
        CUSTOM["Custom Aggregation<br/>Aggregation class"]
    end
    
    subgraph "Logic & Decomposition"
        NORMALIZE["_normalize_spec()<br/>dask/dataframe/groupby.py"]
        BUILD_ARGS["_build_agg_args()<br/>dask/dataframe/groupby.py"]
        RAISE_UNALIGNED["_groupby_raise_unaligned()<br/>dask/dataframe/groupby.py"]
    end
    
    subgraph "Execution Primitives"
        CHUNK["_apply_chunk()<br/>_var_chunk()<br/>_cov_chunk()"]
        COMBINE["_var_agg()<br/>_cov_agg()"]
        FINALIZE["_cov_finalizer()<br/>finalize callables"]
    end
    
    subgraph "Data Movement (dask.dataframe.shuffle)"
        PARTITION_IDX["partitioning_index()<br/>Deterministic Hashing"]
        SHUFFLE_GRP["shuffle_group()<br/>Data Redistribution"]
    end
    
    GB --> AGG_METHOD
    GB --> CUSTOM
    
    AGG_METHOD --> NORMALIZE
    CUSTOM --> BUILD_ARGS
    NORMALIZE --> BUILD_ARGS
    
    BUILD_ARGS --> CHUNK
    BUILD_ARGS --> COMBINE
    BUILD_ARGS --> FINALIZE
    
    RAISE_UNALIGNED -->|Check Alignment| GB
    GB -->|If Unaligned| PARTITION_IDX
    PARTITION_IDX --> SHUFFLE_GRP
    SHUFFLE_GRP --> CHUNK
```

**Sources:** [dask/dataframe/groupby.py:1-200](), [dask/dataframe/groupby.py:610-767](), [dask/dataframe/shuffle.py:69-212]()

## The Aggregation Pattern

Dask implements aggregations using a four-stage pattern: **chunk**, **combine**, **agg**, and **finalize**. This pattern allows parallel computation across partitions while producing correct results for both associative and non-associative operations.

### Pattern Stages

| Stage | Purpose | Execution |
|-------|---------|-----------|
| **chunk** | Process each partition independently | Parallel across all partitions |
| **combine** | Combine intermediate results from chunks | Tree reduction (optional) |
| **agg** | Final aggregation of combined results | Single partition operation |
| **finalize** | Transform aggregated data to final form | Post-processing step |

### The Aggregation Class

Custom aggregations are defined using the `Aggregation` class, which encapsulates the chunk/agg/finalize pattern [dask/dataframe/groupby.py:197-256]().

```mermaid
graph LR
    subgraph "Aggregation Class [dask/dataframe/groupby.py]"
        AGG_CLASS["Aggregation"]
        NAME["name: str<br/>Unique ID"]
        CHUNK_FUNC["chunk: callable<br/>Input: SeriesGroupBy"]
        AGG_FUNC["agg: callable<br/>Input: SeriesGroupBy"]
        FINAL_FUNC["finalize: callable<br/>Optional post-process"]
    end
    
    AGG_CLASS --> NAME
    AGG_CLASS --> CHUNK_FUNC
    AGG_CLASS --> AGG_FUNC
    AGG_CLASS --> FINAL_FUNC
    
    CHUNK_FUNC --> |"Per Partition"| CHUNK_OUT["Series/Tuple"]
    AGG_FUNC --> |"Combine Chunks"| AGG_OUT["Series/Tuple"]
    FINAL_FUNC --> |"Transform"| FINAL_OUT["Final Result"]
```

**Sources:** [dask/dataframe/groupby.py:197-256]()

## Aggregation Specification and Normalization

The system accepts multiple specification formats for aggregations, which are normalized into a standard form by `_normalize_spec()` [dask/dataframe/groupby.py:610-693]().

### Normalization Flow

The normalization process ensures that whether a user provides a string, a list, or a nested dictionary, the execution engine receives a uniform list of tuples containing `(result_column, function, input_column)`.

```mermaid
graph TD
    INPUT["User Spec<br/>(func, list, or dict)"]
    NORM["_normalize_spec()<br/>dask/dataframe/groupby.py:610"]
    
    subgraph "Normalization Logic"
        IS_DICT{"is dict?"}
        ITER_COLS["Iterate Columns"]
        MAP_NESTED["Map Nested Dicts"]
    end
    
    OUTPUT["List of Tuples<br/>(res_col, func, in_col)"]
    
    INPUT --> NORM
    NORM --> IS_DICT
    IS_DICT -->|No| ITER_COLS
    IS_DICT -->|Yes| MAP_NESTED
    ITER_COLS --> OUTPUT
    MAP_NESTED --> OUTPUT
```

**Sources:** [dask/dataframe/groupby.py:610-693]()

## Statistical Aggregation Implementations

### Variance and Standard Deviation
The variance computation uses a numerically stable two-pass algorithm tracking sums, squared sums, and counts [dask/dataframe/groupby.py:352-394]().
- **Chunk Stage (`_var_chunk`)**: Computes `sum(x)`, `sum(x^2)`, and `count(x)` per partition [dask/dataframe/groupby.py:352-370]().
- **Aggregate Stage (`_var_agg`)**: Sums the components across partitions and applies the variance formula: `(sum_x2 - sum_x^2 / n) / (n - ddof)` [dask/dataframe/groupby.py:373-394]().

### Covariance and Correlation
Covariance requires tracking pairwise products between columns [dask/dataframe/groupby.py:435-554]().
- **`_mul_cols`**: Generates all pairwise column products for the covariance matrix [dask/dataframe/groupby.py:435-452]().
- **`_cov_chunk`**: Computes sums and products per partition [dask/dataframe/groupby.py:455-501]().
- **`_cov_finalizer`**: Computes the final matrix entries and optionally applies standard deviations for correlation [dask/dataframe/groupby.py:397-432]().

**Sources:** [dask/dataframe/groupby.py:352-554]()

## Shuffling and Alignment

When grouping by a column that is not the index, Dask must shuffle data to ensure all records for a given key reside in the same partition.

### Alignment Enforcement
Dask enforces alignment between the DataFrame and the grouping keys via `_groupby_raise_unaligned()` [dask/dataframe/groupby.py:57-101](). This prevents non-thread-safe pandas reindexing issues [dask/dataframe/groupby.py:58-65]().

### Shuffle Logic
1. **`partitioning_index`**: Uses deterministic hashing to assign each row to a target partition based on the grouping keys [dask/dataframe/shuffle.py:69-95]().
2. **`shuffle_group`**: Redistributes the data according to these indices [dask/dataframe/shuffle.py:168-212]().

**Sources:** [dask/dataframe/groupby.py:57-101](), [dask/dataframe/shuffle.py:69-212]()

## Specialized GroupBy Operations

### nunique (Unique Value Counting)
`nunique` is implemented as a multi-stage reduction to avoid double-counting across partitions:
1. **Chunk**: `drop_duplicates` on `[group_keys + value_col]` [dask/dataframe/groupby.py:562-580]().
2. **Combine**: Aggregate unique values from chunks and call `unique()` again [dask/dataframe/groupby.py:583-590]().
3. **Aggregate**: Perform final `nunique()` count.

### Transform and Shift
- **`_groupby_slice_transform`**: Handles `transform` operations, which require the output to have the same length as the input. It uses shuffling to align groups before applying the pandas transform [dask/dataframe/groupby.py:125-148]().
- **`_groupby_slice_shift`**: Implements group-aware shifting. If data was shuffled, it performs a `sort_index()` within partitions to maintain order before shifting [dask/dataframe/groupby.py:151-172]().

**Sources:** [dask/dataframe/groupby.py:125-172](), [dask/dataframe/groupby.py:562-590]()

## Key Code Entities Reference

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `Aggregation` | Class | [dask/dataframe/groupby.py:197]() | User-defined aggregation specification |
| `_normalize_spec` | Function | [dask/dataframe/groupby.py:610]() | Normalizes aggregation inputs |
| `_build_agg_args` | Function | [dask/dataframe/groupby.py:696]() | Constructs the chunk/agg/finalize callables |
| `_var_chunk` / `_var_agg` | Functions | [dask/dataframe/groupby.py:352]() | Variance implementation |
| `_cov_chunk` / `_cov_agg` | Functions | [dask/dataframe/groupby.py:455]() | Covariance implementation |
| `_groupby_raise_unaligned`| Function | [dask/dataframe/groupby.py:57]() | Safety check for unaligned grouping keys |
| `partitioning_index` | Function | [dask/dataframe/shuffle.py:69]() | Deterministic hashing for shuffles |

**Sources:** [dask/dataframe/groupby.py:1-800](), [dask/dataframe/shuffle.py:1-241]()

---

