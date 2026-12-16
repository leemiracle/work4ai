<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Reductions and Statistical Operations · fetched 2026-11-19 -->

# Reductions and Statistical Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/backends.py](dask/array/backends.py)
- [dask/array/chunk.py](dask/array/chunk.py)
- [dask/array/cupy_entry_point.py](dask/array/cupy_entry_point.py)
- [dask/array/dispatch.py](dask/array/dispatch.py)
- [dask/array/fft.py](dask/array/fft.py)
- [dask/array/numpy_compat.py](dask/array/numpy_compat.py)
- [dask/array/percentile.py](dask/array/percentile.py)
- [dask/array/reductions.py](dask/array/reductions.py)
- [dask/array/routines.py](dask/array/routines.py)
- [dask/array/stats.py](dask/array/stats.py)
- [dask/array/tests/test_array_function.py](dask/array/tests/test_array_function.py)
- [dask/array/tests/test_fft.py](dask/array/tests/test_fft.py)
- [dask/array/tests/test_percentiles.py](dask/array/tests/test_percentiles.py)
- [dask/array/tests/test_reductions.py](dask/array/tests/test_reductions.py)
- [dask/array/tests/test_routines.py](dask/array/tests/test_routines.py)
- [dask/array/tests/test_sparse.py](dask/array/tests/test_sparse.py)
- [dask/array/tests/test_stats.py](dask/array/tests/test_stats.py)
- [dask/cache.py](dask/cache.py)
- [dask/distributed.py](dask/distributed.py)
- [dask/ml.py](dask/ml.py)
- [docs/source/array-api.rst](docs/source/array-api.rst)

</details>



## Purpose and Scope

This document describes Dask Array's reduction and statistical operations system. Reductions are operations that compute aggregate values by combining data across one or more array axes (e.g., `sum`, `mean`, `std`). Statistical operations include reductions as well as cumulative operations (e.g., `cumsum`) and specialized functions (e.g., `topk`, `histogram`).

The reduction framework provides a generic pattern for implementing distributed reductions efficiently using a chunk-combine-aggregate approach. This enables parallel computation while maintaining correctness for various aggregation types.

For array creation and initialization, see [3.2.2](). For array operations and routines, see [3.2.4]().

## Reduction Framework Architecture

The core of Dask Array's reduction system is built around a generic `reduction` function that orchestrates distributed computation using a tree-based aggregation pattern.

### Natural Language to Code Entity Space: Reduction Orchestration
Title: Reduction System Mapping
```mermaid
graph TB
    subgraph "User API (Natural Language Space)"
        SUM["sum()"]
        MEAN["mean()"]
        STD["std()"]
        VAR["var()"]
        MIN["min()"]
        MAX["max()"]
        PROD["prod()"]
    end
    
    subgraph "Dask Core (Code Entity Space)"
        REDUCTION["dask.array.reductions.reduction<br/>Core orchestration"]
        TREE_REDUCE["dask.array._reductions_generic._tree_reduce<br/>Build reduction tree"]
    end
    
    subgraph "Computation Logic (Code Entity Space)"
        CHUNK["dask.array.reductions.mean_chunk<br/>dask.array.reductions.moment_chunk"]
        COMBINE["dask.array.reductions.mean_combine<br/>dask.array.reductions.moment_combine"]
        AGG["dask.array.reductions.mean_agg<br/>dask.array.reductions.moment_agg"]
    end
    
    subgraph "Graph Execution (Code Entity Space)"
        HLG["dask.highlevelgraph.HighLevelGraph"]
        BLOCKWISE["dask.array.core.blockwise<br/>Parallel primitives"]
    end
    
    SUM --> REDUCTION
    MEAN --> REDUCTION
    STD --> REDUCTION
    VAR --> REDUCTION
    MIN --> REDUCTION
    MAX --> REDUCTION
    PROD --> REDUCTION
    
    REDUCTION --> TREE_REDUCE
    REDUCTION --> CHUNK
    REDUCTION --> COMBINE
    REDUCTION --> AGG
    
    TREE_REDUCE --> HLG
    CHUNK --> BLOCKWISE
    COMBINE --> BLOCKWISE
    AGG --> BLOCKWISE
```
Sources: [dask/array/reductions.py:1-81](), [dask/array/reductions.py:102-115](), [dask/array/reductions.py:47-51]()

### The Reduction Function

The `reduction` function is the core abstraction that handles the complexity of distributed reductions. It is imported from either `dask.array._reductions_generic` or `dask.array._array_expr` depending on whether query planning is enabled [dask/array/reductions.py:47-51]().

Title: reduction() Execution Flow
```mermaid
graph LR
    subgraph "reduction() Parameters"
        X["x: Array<br/>Input array"]
        CHUNK_F["chunk: callable<br/>Per-chunk operation"]
        AGG_F["aggregate: callable<br/>Final aggregation"]
        COMBINE_F["combine: callable<br/>Tree combine (optional)"]
        AXIS["axis: int | tuple<br/>Reduction axes"]
        KEEPDIMS["keepdims: bool<br/>Preserve dimensions"]
        DTYPE["dtype<br/>Output type"]
        SPLIT_EVERY["split_every: int<br/>Tree branching factor"]
    end
    
    subgraph "Execution Flow"
        APPLY_CHUNK["Apply chunk() to<br/>each input block"]
        BUILD_TREE["Build reduction tree<br/>using split_every"]
        APPLY_COMBINE["Apply combine() at<br/>intermediate levels"]
        APPLY_AGG["Apply aggregate() at<br/>root level"]
    end
    
    X --> APPLY_CHUNK
    CHUNK_F --> APPLY_CHUNK
    AXIS --> APPLY_CHUNK
    
    APPLY_CHUNK --> BUILD_TREE
    SPLIT_EVERY --> BUILD_TREE
    
    BUILD_TREE --> APPLY_COMBINE
    COMBINE_F --> APPLY_COMBINE
    
    APPLY_COMBINE --> APPLY_AGG
    AGG_F --> APPLY_AGG
    KEEPDIMS --> APPLY_AGG
    DTYPE --> APPLY_AGG
```
Sources: [dask/array/reductions.py:68-81](), [dask/array/reductions.py:102-115]()

## Basic Reductions

Basic reductions are operations that reduce arrays to scalars or lower-dimensional arrays using simple aggregation functions.

### Sum and Product

The `sum` and `prod` functions reduce arrays by addition and multiplication respectively. Both use the same chunk function for the initial reduction and the tree combination [dask/array/reductions.py:68-99]().

| Function | Chunk Function | Aggregate Function | Identity | Handles NaN |
|----------|---------------|-------------------|----------|-------------|
| `sum` | `chunk.sum` | `chunk.sum` | 0 | No |
| `prod` | `chunk.prod` | `chunk.prod` | 1 | No |
| `nansum` | `chunk.nansum` | `chunk.sum` | 0 | Yes |
| `nanprod` | `chunk.nanprod` | `chunk.prod` | 1 | Yes |

```python
# Implementation of sum in dask/array/reductions.py
@derived_from(np)
def sum(a, axis=None, dtype=None, keepdims=False, split_every=None, out=None):
    if dtype is None:
        dtype = getattr(np.zeros(1, dtype=a.dtype).sum(), "dtype", object)
    result = reduction(
        a,
        chunk.sum,
        chunk.sum,
        axis=axis,
        keepdims=keepdims,
        dtype=dtype,
        split_every=split_every,
        out=out,
    )
    return result
```
Sources: [dask/array/reductions.py:68-81](), [dask/array/reductions.py:178-194]()

### Min and Max

Min and max reductions require special handling for empty chunks to avoid introducing spurious values [dask/array/reductions.py:118-124]().

Title: Min/Max Empty Handling
```mermaid
graph TB
    subgraph "Min/Max Pattern"
        INPUT["Input chunks"]
        CHUNK_MIN["chunk_min()<br/>Skip empty chunks"]
        COMBINE["chunk.min/max<br/>Combine results"]
        OUTPUT["Final result"]
    end
    
    INPUT --> CHUNK_MIN
    CHUNK_MIN --> |"size > 0"| COMBINE
    CHUNK_MIN --> |"size == 0"| EMPTY["Return empty array"]
    COMBINE --> OUTPUT
    EMPTY -.-> OUTPUT
```
Sources: [dask/array/reductions.py:102-115](), [dask/array/reductions.py:118-124]()

### Boolean Reductions

The `any` and `all` functions check for boolean conditions across arrays using the `chunk.any` and `chunk.all` primitives [dask/array/reductions.py:150-175]().

## Statistical Operations

### Mean Calculation

Mean is computed using a chunk-combine-aggregate pattern that tracks both the sum and count separately to handle distributed computation correctly [dask/array/reductions.py:332-402]().

Title: Mean Computation Logic
```mermaid
graph TB
    subgraph "Chunk Phase"
        C1["Chunk 1<br/>sum=50, n=10"]
        C2["Chunk 2<br/>sum=30, n=5"]
        C3["Chunk 3<br/>sum=20, n=4"]
    end
    
    subgraph "Combine Phase"
        COMB1["Combine<br/>sum=80, n=15"]
        COMB2["Combine<br/>sum=20, n=4"]
    end
    
    subgraph "Aggregate Phase"
        AGG["Aggregate<br/>sum=100, n=19<br/>mean=5.26"]
    end
    
    C1 --> COMB1
    C2 --> COMB1
    C3 --> COMB2
    
    COMB1 --> AGG
    COMB2 --> AGG
```
Sources: [dask/array/reductions.py:332-380]()

### Variance and Standard Deviation

Variance and standard deviation use the `moment` computation framework, which tracks multiple statistical moments simultaneously using Welford's online algorithm [dask/array/reductions.py:425-548]().

Title: Variance/Std Logic Mapping
```mermaid
graph LR
    subgraph "Moment Logic (Natural Language)"
        INPUT["Input array"]
        MOMENT_CHUNK["Compute sum, n, M2"]
        MOMENT_COMBINE["Combine moments"]
        MOMENT_AGG["Final calculation"]
        OUTPUT["Variance/Std"]
    end
    
    subgraph "Code Entities (Code Space)"
        D_M_C["dask.array.reductions.moment_chunk"]
        D_M_CO["dask.array.reductions.moment_combine"]
        D_M_A["dask.array.reductions.moment_agg"]
        D_VAR["dask.array.reductions.var"]
    end
    
    INPUT --> D_M_C
    D_M_C --> D_M_CO
    D_M_CO --> D_M_A
    D_M_A --> D_VAR
    D_VAR --> OUTPUT
```
Sources: [dask/array/reductions.py:425-548](), [dask/array/reductions.py:550-677]()

## Cumulative Operations

Cumulative operations (cumsum, cumprod, nancumsum, nancumprod) compute running aggregates along an axis. Unlike reductions, they preserve the array shape [dask/array/reductions.py:729-904]().

Title: Cumulative Reduction Methods
```mermaid
graph TB
    subgraph "Cumulative Operation Methods"
        SEQUENTIAL["method='sequential'<br/>Process each block<br/>with prior total"]
        BLELLOCH["method='blelloch'<br/>Work-efficient parallel<br/>tree-based algorithm"]
    end
    
    subgraph "Sequential Method"
        B1["Block 1<br/>cumsum"]
        B2["Block 2<br/>offset + cumsum"]
        B3["Block 3<br/>offset + cumsum"]
        
        B1 --> |"last value"| B2
        B2 --> |"last value"| B3
    end
    
    subgraph "Blelloch Method"
        UP["Upsweep<br/>Compute block sums"]
        TREE["Tree reduction<br/>Cumulative sums"]
        DOWN["Downsweep<br/>Apply offsets"]
        
        UP --> TREE
        TREE --> DOWN
    end
```
Sources: [dask/array/reductions.py:214-237](), [dask/array/reductions.py:729-904]()

## Specialized Reductions

### Top-K Operations

The `topk` and `argtopk` functions extract the k largest (or smallest) elements from an array along an axis [dask/array/reductions.py:907-1040]().

Title: topk() Implementation
```mermaid
graph LR
    subgraph "topk() Implementation"
        INPUT["Input array"]
        PARTITION["np.partition()<br/>Per-chunk top-k"]
        COMBINE["Combine top-k<br/>from each chunk"]
        SORT["np.sort()<br/>Final sorting"]
        OUTPUT["Top k elements"]
    end
    
    INPUT --> PARTITION
    PARTITION --> COMBINE
    COMBINE --> SORT
    SORT --> OUTPUT
```
Sources: [dask/array/chunk.py:173-189](), [dask/array/chunk.py:191-207]()

### Histogram Functions

Histogram operations bin data and count frequencies. The implementation handles both 1D and multidimensional histograms (`histogram`, `histogram2d`, `histogramdd`) [dask/array/routines.py:697-943]().

Title: Histogram Computation
```mermaid
graph TB
    subgraph "Histogram Computation"
        INPUT["Input data"]
        CHUNK_HIST["Per-chunk histogram<br/>with shared bins"]
        COMBINE["Sum histograms<br/>across chunks"]
        OUTPUT["Final histogram"]
    end
    
    subgraph "Bin Determination"
        AUTO_BINS["Automatic binning<br/>(sample data)"]
        MANUAL_BINS["Manual bins<br/>(user-provided)"]
    end
    
    AUTO_BINS --> CHUNK_HIST
    MANUAL_BINS --> CHUNK_HIST
    INPUT --> CHUNK_HIST
    CHUNK_HIST --> COMBINE
    COMBINE --> OUTPUT
```
Sources: [dask/array/routines.py:720-740](), [dask/array/routines.py:760-780]()

## Implementation Details

### Key Files and Components

| File | Key Components | Description |
|------|---------------|-------------|
| [dask/array/reductions.py]() | `reduction`, `sum`, `mean`, `var`, `std`, `moment` | Main reduction implementations. |
| [dask/array/chunk.py]() | `sum`, `mean`, `topk`, `argtopk` | Per-chunk NumPy wrappers ensuring `keepdims` support [dask/array/chunk.py:16-47](). |
| [dask/array/percentile.py]() | `percentile`, `quantile` | Approximate percentile algorithms [dask/array/percentile.py:70-204](). |
| [dask/array/routines.py]() | `histogram`, `atleast_nd` | Statistical routines and shape utilities [dask/array/routines.py:71-127](). |
| [dask/array/dispatch.py]() | `numel_lookup`, `divide_lookup` | Dispatch mechanism for different backend arrays (NumPy, CuPy, Sparse) [dask/array/reductions.py:28-28](). |

### Split-Every Parameter

The `split_every` parameter controls the branching factor of the reduction tree. It determines how many intermediate results are combined at each level of the tree-reduction [dask/array/reductions.py:68-81]().

Sources: [dask/array/reductions.py:1-1250](), [dask/array/chunk.py:1-249](), [dask/array/routines.py:1-3000](), [dask/array/percentile.py:1-250]()

---

