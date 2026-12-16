<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page DataFrame Core Operations · fetched 2026-11-19 -->

# DataFrame Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/accessor.py](dask/dataframe/accessor.py)
- [dask/dataframe/categorical.py](dask/dataframe/categorical.py)
- [dask/dataframe/core.py](dask/dataframe/core.py)
- [dask/dataframe/indexing.py](dask/dataframe/indexing.py)
- [dask/dataframe/rolling.py](dask/dataframe/rolling.py)
- [dask/dataframe/tests/test_accessors.py](dask/dataframe/tests/test_accessors.py)
- [dask/dataframe/tests/test_categorical.py](dask/dataframe/tests/test_categorical.py)
- [dask/dataframe/tests/test_dataframe.py](dask/dataframe/tests/test_dataframe.py)
- [dask/dataframe/tests/test_indexing.py](dask/dataframe/tests/test_indexing.py)
- [dask/dataframe/tests/test_reshape.py](dask/dataframe/tests/test_reshape.py)
- [dask/dataframe/tests/test_rolling.py](dask/dataframe/tests/test_rolling.py)
- [dask/dataframe/tests/test_ufunc.py](dask/dataframe/tests/test_ufunc.py)
- [dask/dataframe/tests/test_utils_dataframe.py](dask/dataframe/tests/test_utils_dataframe.py)
- [dask/dataframe/utils.py](dask/dataframe/utils.py)

</details>



## Purpose and Scope

This document covers the fundamental operations, metadata management, divisions, and partition-wise operations that form the foundation of Dask DataFrame and Series. These core concepts enable Dask to parallelize pandas-like operations across multiple partitions while maintaining correctness and type safety.

Related topics covered elsewhere:
- For groupby and aggregation operations, see [3.1.2]()
- For shuffling and repartitioning, see [3.1.3]()  
- For merge, join, and concat operations, see [3.1.4]()
- For query planning with dask-expr, see [3.1.5]()
- For I/O operations, see [3.1.6]()

## Metadata Management

### The _meta Attribute

Every Dask DataFrame and Series has a `_meta` attribute storing an empty pandas object with the same dtypes, column names, and index information as the expected result. This metadata is essential for:
- Type checking without triggering computation.
- Determining output structure before execution.
- Validating operations produce correct output types.

### Creating and Validating Metadata

The `make_meta` function [dask/dataframe/utils.py:23-24]() creates appropriate metadata objects from various inputs:
- Dict of `{column: dtype}` pairs [dask/dataframe/tests/test_utils_dataframe.py:88-96]().
- Iterable of `(column, dtype)` tuples [dask/dataframe/tests/test_utils_dataframe.py:99-107]().
- For Series: tuple of `(name, dtype)` [dask/dataframe/tests/test_utils_dataframe.py:110-114]().
- Empty pandas DataFrame/Series/Index [dask/dataframe/tests/test_utils_dataframe.py:35-81]().

The `check_meta` function [dask/dataframe/utils.py:20]() (tested in [dask/dataframe/tests/test_utils_dataframe.py:20]()) validates that computed results match expected metadata.

### Categorical Handling

Dask uses `UNKNOWN_CATEGORIES` [dask/dataframe/utils.py:173]() as a sentinel for categorical columns with unknown categories. This is critical because pandas often requires known categories for operations like `get_dummies` [dask/dataframe/tests/test_reshape.py:175-188]().

| Function | Location | Purpose |
|----------|----------|---------|
| `has_known_categories` | [dask/dataframe/utils.py:176-188]() | Returns True if `UNKNOWN_CATEGORIES` is not in the cat.categories. |
| `strip_unknown_categories` | [dask/dataframe/utils.py:191-217]() | Replaces unknown categoricals with empty categoricals to prevent leaking the sentinel into results. |

**Metadata Management Architecture**

```mermaid
graph TB
    UserOp["User Operation<br/>df.map_partitions(func)"]
    MetaInfer["Metadata Inference<br/>Sample Execution"]
    MakeMeta["make_meta()<br/>dask/dataframe/utils.py"]
    
    UserOp -->|"no meta provided"| MetaInfer
    UserOp -->|"meta provided"| MakeMeta
    MetaInfer -->|"raise_on_meta_error"| MakeMeta
    MakeMeta --> MetaStore["_meta attribute"]
    
    CheckMeta["check_meta()<br/>utils.py"]
    ComputeResult["Computed Result"]
    
    MetaStore --> CheckMeta
    ComputeResult --> CheckMeta
    CheckMeta -->|"types match"| ValidResult["Valid Result"]
    CheckMeta -->|"types differ"| ErrorMsg["Metadata Mismatch Error"]
    
    CatOps["Categorical Operations"]
    HasKnown["has_known_categories<br/>utils.py:176-188"]
    StripUnknown["strip_unknown_categories<br/>utils.py:191-217"]
    Sentinel["UNKNOWN_CATEGORIES sentinel"]
    
    MetaStore --> CatOps
    CatOps --> HasKnown
    CatOps --> StripUnknown
    HasKnown -.->|"checks for"| Sentinel
    StripUnknown -.->|"removes"| Sentinel
```
Sources: [dask/dataframe/utils.py:173-217](), [dask/dataframe/tests/test_utils_dataframe.py:35-200]()

## Divisions

Divisions are the boundaries between partitions that define which index values belong to which partition. They enable efficient partition pruning and aligned operations.

### Division Structure

For a DataFrame with `n` partitions, there are `n+1` division values: `[div0, div1, div2, ..., divn]` [dask/dataframe/indexing.py:18-26]().

- Partition 0: rows with index `div0 <= idx < div1`.
- Partition i: rows with index `divi <= idx < divi+1`.
- Partition n-1: rows with index `divn-1 <= idx <= divn` (inclusive both ends).

### Division Management

The `valid_divisions` function [dask/dataframe/utils.py:30]() checks if a sequence of divisions is valid. Divisions must be sorted and, except for the last element, unique [dask/dataframe/core.py:87-89]().

**Known vs Unknown Divisions**
- **Known divisions**: Specific values (e.g., timestamps or integers) allowing partition pruning in `.loc` [dask/dataframe/indexing.py:31-32]().
- **Unknown divisions**: Represented by `None` values (e.g., `[None, None, None]`) [dask/dataframe/indexing.py:27-29]().

### Index Value Mapping

Dask provides utilities to locate partitions for specific index values:
- `_partition_of_index_value`: Finds the single partition index for a value using `bisect_right` [dask/dataframe/indexing.py:15-32]().
- `_partitions_of_index_values`: Maps a list of values to their respective partitions [dask/dataframe/indexing.py:35-65]().

**Division System Diagram**

```mermaid
graph TB
    subgraph "Partition Layout"
        Div["Divisions:<br/>[0, 5, 10]"]
        P0["Partition 0<br/>index: [0, 5)"]
        P1["Partition 1<br/>index: [5, 10]"]
    end
    
    subgraph "Division Logic"
        PartVal["_partition_of_index_value()<br/>indexing.py:15-32"]
        PartsVals["_partitions_of_index_values()<br/>indexing.py:35-65"]
        Coerce["_coerce_loc_index()<br/>indexing.py:68-77"]
    end
    
    subgraph "Operations Using Divisions"
        LocIndexing["loc Indexing<br/>dask/dataframe/indexing.py"]
        Bisect["bisect_right"]
    end
    
    Div --> P0
    Div --> P1
    
    PartVal --> Bisect
    PartsVals --> Bisect
    PartVal --> Coerce
    
    LocIndexing --> PartVal
    LocIndexing --> PartsVals
```
Sources: [dask/dataframe/indexing.py:15-77](), [dask/dataframe/core.py:63-89]()

## Partition-wise Operations

Partition-wise operations apply functions independently to each partition, forming the foundation of Dask DataFrame's parallelism.

### The apply_and_enforce Pattern

The `apply_and_enforce` function [dask/dataframe/core.py:92-114]() wraps user functions to ensure outputs match metadata. It is frequently used in `map_partitions` to guarantee consistency.

1. Extracts `_func` and `_meta` from keyword arguments [dask/dataframe/core.py:96-97]().
2. Executes the function [dask/dataframe/core.py:98]().
3. If the result is a scalar but meta is a Series, it converts the scalar [dask/dataframe/core.py:104-105]().
4. Validates columns match via `check_matching_columns` [dask/dataframe/core.py:109]().
5. Renames the result to match the metadata's name or columns using `_rename` [dask/dataframe/core.py:113]().

### Concatenation with _concat

The `_concat` function [dask/dataframe/core.py:35-54]() combines partition results. It filters out empty partitions because pandas frequently has inconsistent dtypes in results between empty and non-empty frames [dask/dataframe/core.py:45-49]().

### Column and Name Management

The `_rename` function [dask/dataframe/core.py:117-160]() efficiently renames columns for DataFrames or the `name` attribute for Series/Indices. It uses `copy(deep=False)` for DataFrames to avoid expensive data copies [dask/dataframe/core.py:150-151]().

**Partition-wise Operation Flow**

```mermaid
graph TB
    subgraph "Input"
        UserFunc["User Function"]
        MapPart["map_partitions Call"]
    end
    
    subgraph "Per-Partition Execution"
        Wrap["apply_and_enforce<br/>core.py:92-114"]
        FuncExec["Execute _func"]
        CheckMatch["check_matching_columns<br/>utils.py"]
        RenameSub["_rename()<br/>core.py:117-160"]
        
        Wrap --> FuncExec
        FuncExec --> CheckMatch
        CheckMatch --> RenameSub
    end
    
    subgraph "Combination Phase"
        Concat["_concat()<br/>core.py:35-54"]
        FilterEmpty["Filter len(i) > 0"]
        ActualConcat["methods.concat()"]
        
        FilterEmpty --> ActualConcat
    end
    
    UserFunc --> MapPart
    MapPart --> Wrap
    RenameSub --> Concat
    Concat --> FilterEmpty
```
Sources: [dask/dataframe/core.py:35-160](), [dask/dataframe/utils.py:108-113]()

## Indexing Operations

### Label-based Indexing: loc

Dask supports `.loc` indexing for both known and unknown divisions.
- **Known Divisions**: Dask uses the divisions to determine which partitions to load [dask/dataframe/indexing.py:15-32]().
- **Partial String Selection**: Supported for `DatetimeIndex` and `PeriodIndex` via `_maybe_partial_time_string` [dask/dataframe/indexing.py:80-115](). This converts strings like "2023" into appropriate slices.

### Overlapping Operations

For operations that require data from adjacent partitions (e.g., rolling windows or shifts), Dask uses `map_overlap`.
- `overlap_chunk`: Handles the logic of combining data and trimming the result [dask/dataframe/rolling.py:8-32]().
- `CombinedOutput`: A specialized type used to pass partition length information alongside the data [dask/dataframe/rolling.py:5]().

## Covariance and Correlation

Dask implements covariance and correlation using a parallel chunk-combine pattern to handle large datasets that don't fit in memory.

### Implementation Pattern

1. **Chunk**: `_cov_corr_chunk` [dask/dataframe/core.py:163-199]() calculates sums, counts, and covariance matrices per partition. It converts data to `float64` for stability [dask/dataframe/core.py:167]().
2. **Combine**: `_cov_corr_combine` [dask/dataframe/core.py:202-235]() merges the statistics from all chunks.
3. **Aggregate**: `_cov_corr_agg` [dask/dataframe/core.py:238-254]() performs final normalization and division by degrees of freedom (`ddof`).

**Covariance/Correlation Pipeline**

```mermaid
graph LR
    subgraph "Stage 1: Chunk"
        Chunk["_cov_corr_chunk<br/>core.py:163-199"]
    end
    
    subgraph "Stage 2: Combine"
        Combine["_cov_corr_combine<br/>core.py:202-235"]
    end
    
    subgraph "Stage 3: Aggregate"
        Agg["_cov_corr_agg<br/>core.py:238-254"]
    end
    
    Chunk -->|"dict(sum, count, cov)"| Combine
    Combine --> Agg
    Agg -->|"pd.DataFrame"| Result["Final Matrix"]
```
Sources: [dask/dataframe/core.py:163-254]()

## Accessors and Extensions

Dask mirrors the pandas accessor pattern (`.str`, `.dt`, `.cat`) by registering custom accessors on Dask collections.

### Accessor Registration

Utilities in `dask/dataframe/accessor.py` allow registering custom accessors:
- `register_dataframe_accessor`: [dask/dataframe/accessor.py:105-113]()
- `register_series_accessor`: [dask/dataframe/accessor.py:116-124]()
- `register_index_accessor`: [dask/dataframe/accessor.py:127-135]()

These use `CachedAccessor` [dask/dataframe/accessor.py:57-85]() to ensure the accessor object is only created once per collection instance.

### Binding Methods and Properties

Accessors are built by binding pandas methods to Dask:
- `_bind_method`: Wraps a pandas method to call `_function_map` on the Dask object [dask/dataframe/accessor.py:12-22]().
- `_bind_property`: Wraps a pandas property to call `_property_map` [dask/dataframe/accessor.py:25-44]().

Sources: [dask/dataframe/accessor.py:1-135](), [dask/dataframe/tests/test_accessors.py:29-60]()

---

