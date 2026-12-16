<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Rechunking and Optimization · fetched 2026-11-19 -->

# Rechunking and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/_array_expr/__init__.py](dask/array/_array_expr/__init__.py)
- [dask/array/_array_expr/_blockwise.py](dask/array/_array_expr/_blockwise.py)
- [dask/array/_array_expr/_collection.py](dask/array/_array_expr/_collection.py)
- [dask/array/_array_expr/_creation.py](dask/array/_array_expr/_creation.py)
- [dask/array/_array_expr/_expr.py](dask/array/_array_expr/_expr.py)
- [dask/array/_array_expr/_io.py](dask/array/_array_expr/_io.py)
- [dask/array/_array_expr/_map_blocks.py](dask/array/_array_expr/_map_blocks.py)
- [dask/array/_array_expr/_ufunc.py](dask/array/_array_expr/_ufunc.py)
- [dask/array/_array_expr/tests/test_collection.py](dask/array/_array_expr/tests/test_collection.py)
- [dask/array/optimization.py](dask/array/optimization.py)
- [dask/array/rechunk.py](dask/array/rechunk.py)
- [dask/array/reshape.py](dask/array/reshape.py)
- [dask/array/tests/test_optimization.py](dask/array/tests/test_optimization.py)
- [dask/array/tests/test_rechunk.py](dask/array/tests/test_rechunk.py)
- [dask/array/tests/test_reshape.py](dask/array/tests/test_reshape.py)
- [dask/layers.py](dask/layers.py)
- [dask/tests/test_layers.py](dask/tests/test_layers.py)
- [dask/tests/test_spark_compat.py](dask/tests/test_spark_compat.py)

</details>



## Purpose and Scope

This document describes Dask Array's rechunking system, which redistributes data across different chunk patterns to optimize computation and memory usage. Rechunking transforms an array from one chunking scheme to another while preserving the array's logical shape and values.

For general information about Dask Array chunking concepts, see [Array Core Concepts](#3.2.1). For information about array creation with initial chunk specifications, see [Array Creation and Initialization](#3.2.2).

## Rechunk Operation Overview

The `rechunk()` function is the primary interface for changing an array's chunk structure. It takes an existing Dask array and produces a new array with different chunk boundaries.

**Key Use Cases:**
- Preparing data for operations that require specific chunk patterns (e.g., matrix multiplication).
- Reducing memory usage by splitting large chunks.
- Improving parallelism by creating more uniform chunks.
- Consolidating small chunks to reduce task graph overhead.

```python
# Basic rechunking examples
x = da.ones((1000, 1000), chunks=(100, 100))  # 10x10 grid of chunks
y = x.rechunk((1000, 10))  # Rechunk to 1x100 grid
z = x.rechunk({0: -1, 1: 'auto'})  # Single chunk in axis 0, auto in axis 1
```

The rechunk operation accepts several formats for specifying target chunks:
- **Tuple**: Explicit chunk sizes per dimension.
- **Dict**: Specify chunks for specific axes only.
- **Integer**: Uniform chunk size.
- **Special values**: `-1` (single chunk), `'auto'` (automatic sizing), `None` (preserve current).

Sources: [dask/array/rechunk.py:270-391]()

## Rechunk Function Parameters

The `rechunk()` function provides several parameters to control the rechunking behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | Array | The Dask array to rechunk. |
| `chunks` | int, tuple, dict, or str | Target chunk specification (default: `"auto"`). |
| `threshold` | int | Graph growth factor threshold for intermediate steps. |
| `block_size_limit` | int | Maximum block size in bytes (default: config `array.chunk-size`). |
| `balance` | bool | Whether to make chunks uniformly sized (default: `False`). |
| `method` | str | Rechunking method: `'tasks'` or `'p2p'` (default: automatic). |

The `balance` parameter is particularly useful when you want evenly-sized chunks:

```python
# Without balance: leftover chunks may be small
x.rechunk(chunks=(400, -1)).chunks  # ((400, 400, 200), (1000,))

# With balance: chunks are more uniform
x.rechunk(chunks=(400, -1), balance=True).chunks  # ((500, 500), (1000,))
```

Sources: [dask/array/rechunk.py:270-391](), [dask/array/rechunk.py:617-644]()

## Rechunk Planning Algorithm

### Multi-Step Planning

Rechunking can be computationally expensive when converting between very different chunk patterns. The `plan_rechunk()` function implements a planning algorithm that may introduce intermediate rechunking steps to optimize both memory usage and task graph size.

**Planning Goals:**
1. Minimize peak memory usage during rechunking.
2. Minimize the total number of tasks in the computation graph.
3. Balance these two competing objectives.

Title: Rechunk Planning Decision Flow
```mermaid
graph TB
    subgraph "Planning_Process"
        Start["Input: old_chunks, new_chunks"]
        CheckDirect["Check if direct<br/>rechunk is feasible"]
        Estimate["estimate_graph_size()"]
        FindIntermediate["find_merge_rechunk()"]
        MultiStep["Generate intermediate steps"]
        SingleStep["Single-step rechunk"]
        End["Output: List of chunk steps"]
        
        Start --> CheckDirect
        CheckDirect -->|"Same chunks"| End
        CheckDirect -->|"Different"| Estimate
        Estimate -->|"Small graph"| SingleStep
        Estimate -->|"Large graph"| FindIntermediate
        FindIntermediate --> MultiStep
        SingleStep --> End
        MultiStep --> End
    end
```

Sources: [dask/array/rechunk.py:501-616]()

### Memory-Aware Intermediate Steps

When direct rechunking would create excessive memory pressure or graph complexity, the planner introduces intermediate chunk patterns.

Title: Multi-Step Rechunking Example
```mermaid
graph LR
    Old["Old Chunks:<br/>(2,2,...) x1000<br/>Fine-grained"] 
    Inter1["Intermediate 1:<br/>(10,10,...) x100<br/>Merged"]
    Inter2["Intermediate 2:<br/>(100,2,...)<br/>Partially split"]
    New["New Chunks:<br/>(1000,2,...)<br/>Coarse-grained"]
    
    Old -->|"merge_to_number()"| Inter1
    Inter1 -->|"divide_to_width()"| Inter2
    Inter2 -->|"Final step"| New
```

Each intermediate step either:
- **Merges** adjacent chunks via `merge_to_number()` to reduce the number of chunks (reduces graph size).
- **Splits** large chunks via `divide_to_width()` to respect memory limits.

Sources: [dask/array/rechunk.py:432-499](), [dask/array/rechunk.py:501-616]()

## Chunk Mapping and Intersection

### Old-to-New Chunk Mapping

The `old_to_new()` function computes how old chunks map to new chunks. This mapping is the foundation for constructing the rechunking task graph.

Title: Chunk Intersection Algorithm Components
```mermaid
graph TB
    subgraph "Chunk_Intersection_Logic"
        OldChunks["old_chunks = ((10,10,10), (5,5,5,5))"]
        NewChunks["new_chunks = ((15,15), (10,10))"]
        
        CumDims["cumdims_label()<br/>Cumulative breakpoints"]
        Breakpoints["_breakpoints()<br/>Merge and sort breakpoints"]
        Intersect["_intersect_1d()<br/>Compute slice intersections"]
        CrossProd["Cross product of dimensions<br/>intersect_chunks()"]
        
        OldChunks --> CumDims
        NewChunks --> CumDims
        CumDims --> Breakpoints
        Breakpoints --> Intersect
        Intersect --> CrossProd
    end
```

The intersection algorithm works in multiple stages:
1. **Cumulative dimensions** (`cumdims_label()`): Convert chunk sizes to cumulative breakpoint positions [dask/array/rechunk.py:33-43]().
2. **Breakpoint merging** (`_breakpoints()`): Combine old and new breakpoints into a sorted list [dask/array/rechunk.py:46-58]().
3. **1D intersection** (`_intersect_1d()`): For each dimension, determine which old chunks contribute to each new chunk [dask/array/rechunk.py:60-157]().
4. **Cross-product** (`intersect_chunks()`): Combine 1D intersections across all dimensions [dask/array/rechunk.py:218-241]().

Sources: [dask/array/rechunk.py:33-241]()

### Handling Unknown Chunk Sizes

When arrays have unknown chunk sizes (represented as `np.nan`), rechunking requires special handling. The `old_to_new()` function validates that dimensions with unknown sizes remain unchanged [dask/array/rechunk.py:159-216](). The algorithm treats unknown chunks as full slices `slice(0, None)` that capture all data in that dimension.

Sources: [dask/array/rechunk.py:159-216]()

## Optimization Strategies

### Graph Size Reduction with Merging

The `merge_to_number()` function reduces the number of chunks by merging adjacent chunks while minimizing the maximum chunk size [dask/array/rechunk.py:447-499]().

**Algorithm:**
1. If target number of chunks is sufficient, return original chunks.
2. For homogeneous chunks, compute balanced distribution directly.
3. For heterogeneous chunks, use a greedy heap-based approach to merge the smallest adjacent pairs.

Sources: [dask/array/rechunk.py:447-499]()

### Memory Limits with Division

The `divide_to_width()` function splits chunks that exceed a maximum width constraint, ensuring memory limits are respected [dask/array/rechunk.py:432-444]().

Sources: [dask/array/rechunk.py:432-444]()

### Chunk Balance Optimization

The `balance` parameter triggers an additional optimization pass using `_balance_chunksizes()` [dask/array/rechunk.py:617-644](). This function redistributes elements across chunks to make them more uniform in size.

Sources: [dask/array/rechunk.py:617-644]()

## Rechunking Methods

### Task-Based Rechunking

The default `'tasks'` method constructs a task graph that explicitly represents data movement between old and new chunks.

Title: Task-Based Rechunk Execution
```mermaid
graph TB
    subgraph "Task-Based_Rechunk_Execution"
        OldChunks["Old Array Chunks<br/>(source tasks)"]
        GetItem["getitem tasks<br/>Slice old chunks"]
        Concat["concatenate tasks<br/>Assemble new chunks"]
        NewChunks["New Array Chunks<br/>(result)"]
        
        OldChunks --> GetItem
        GetItem --> Concat
        Concat --> NewChunks
    end
    
    subgraph "Implementation_Entities"
        ComputeRechunk["_compute_rechunk()"]
        IntersectChunks["intersect_chunks()"]
        BuildGraph["Build task graph"]
        
        ComputeRechunk --> IntersectChunks
        IntersectChunks --> BuildGraph
    end
```

Sources: [dask/array/rechunk.py:647-732]()

### Distributed and P2P Rechunking

The `'p2p'` (peer-to-peer) method is designed for distributed execution on Dask clusters. It uses the distributed shuffle infrastructure to move data directly between workers [dask/array/rechunk.py:378-407]().

Title: Rechunking Method Selection
```mermaid
graph TD
    Start["rechunk() called"]
    CheckConfig["Check config<br/>array.rechunk.method"]
    CheckClient["Check for<br/>distributed client"]
    EstimateSize["Estimate graph size"]
    CompareThreshold["Size > threshold?"]
    UseTasks["Use 'tasks' method"]
    UseP2P["Use 'p2p' method"]
    
    Start --> CheckConfig
    CheckConfig -->|"Set in config"| UseTasks
    CheckConfig -->|"Not set"| CheckClient
    CheckClient -->|"No client"| UseTasks
    CheckClient -->|"Client active"| EstimateSize
    EstimateSize --> CompareThreshold
    CompareThreshold -->|"No"| UseTasks
    CompareThreshold -->|"Yes"| UseP2P
```

Sources: [dask/array/rechunk.py:393-407]()

## Reshape-Related Rechunking

The `reshape_rechunk()` function in `dask/array/reshape.py` handles the specialized rechunking logic required when changing an array's shape [dask/array/reshape.py:33-126](). It calculates necessary input and output chunk adjustments to ensure that reshaped blocks align with the target dimensions while respecting C-contiguous constraints via `_smooth_chunks()` [dask/array/reshape.py:140-170]().

Sources: [dask/array/reshape.py:33-170]()

## Optimization Framework Integration

Rechunking is also optimized within the broader array optimization framework in `dask/array/optimization.py`. This includes:
- **Slice Fusion**: Merging repeated slice operations (e.g., `x[5:][2:6]` into `x[7:11]`) via `_optimize_slices()` [dask/array/optimization.py:94-187]().
- **Linear Fusion**: Fusing linear task specifications to reduce graph size [dask/array/optimization.py:37-65]().

Sources: [dask/array/optimization.py:37-187]()

## Expression-Based Rechunking

In the `dask-expr` backend, rechunking is represented as a high-level `Rechunk` expression [dask/array/_array_expr/_expr.py:113-129](). This allows for logical optimization before the graph is materialized.

Sources: [dask/array/_array_expr/_expr.py:113-129]()

---

