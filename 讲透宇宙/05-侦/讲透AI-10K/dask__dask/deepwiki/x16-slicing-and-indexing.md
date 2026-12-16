<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Slicing and Indexing · fetched 2026-11-19 -->

# Slicing and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/_array_expr/_shuffle.py](dask/array/_array_expr/_shuffle.py)
- [dask/array/_array_expr/_slicing.py](dask/array/_array_expr/_slicing.py)
- [dask/array/_shuffle.py](dask/array/_shuffle.py)
- [dask/array/einsumfuncs.py](dask/array/einsumfuncs.py)
- [dask/array/slicing.py](dask/array/slicing.py)
- [dask/array/tests/test_shuffle.py](dask/array/tests/test_shuffle.py)
- [dask/array/tests/test_slicing.py](dask/array/tests/test_slicing.py)
- [docs/source/array-slicing.rst](docs/source/array-slicing.rst)
- [docs/source/array-stack.rst](docs/source/array-stack.rst)

</details>



This page documents how Dask Array implements slicing and indexing operations across distributed arrays. It covers both basic slicing (with slice objects and integers) and advanced indexing (with lists, boolean arrays, and Dask arrays). For array creation, see [Array Creation and Initialization](#3.2.2). For reshaping operations like rechunking, see [Rechunking and Optimization](#3.2.7).

## Overview

Dask Array provides NumPy-compatible slicing and indexing semantics, but with the additional complexity of working with chunked, distributed data. When you slice a Dask array, the operation must be translated into tasks that apply the appropriate slices to each underlying chunk.

### Slicing Data Flow

The following diagram illustrates the transformation from a high-level user slice to a set of low-level tasks in the Dask graph.

```mermaid
flowchart TD
    subgraph "User API"
        UserSlice["Array.__getitem__(index)"]
    end
    
    subgraph "Normalization & Sanitization"
        NI["normalize_index()"]
        SI["sanitize_index()"]
    end
    
    subgraph "Core Logic (dask/array/slicing.py)"
        SA["slice_array()"]
        SWN["slice_with_newaxes()"]
        SWL["slice_wrap_lists()"]
        SSAI["slice_slices_and_integers()"]
    end
    
    subgraph "Graph Generation"
        GI["getitem()"]
        Task["Task(out_name, getitem, TaskRef(in_name), slice)"]
    end
    
    UserSlice --> NI
    NI --> SI
    SI --> SA
    SA --> SWN
    SWN --> SWL
    SWL --> SSAI
    SSAI --> Task
    Task --> GI
```

Sources: [dask/array/slicing.py:42-97](), [dask/array/slicing.py:101-175](), [dask/array/slicing.py:178-213](), [dask/array/slicing.py:233-288](), [dask/array/slicing.py:349-366]().

## Basic Slicing Operations

Basic slicing in Dask Array includes slices (`:`), integers, and `None` (newaxis). The implementation relies on `_slice_1d` to calculate how a slice across a dimension maps to the underlying chunks.

### 1D Slicing Logic
For a given slice operation, Dask identifies which chunks are affected and how to slice within each chunk. `_slice_1d` takes the total length, the list of chunk sizes (blockdims), and the indexer to return a dictionary mapping chunk indices to the relevant sub-slices.

```mermaid
graph TD
    subgraph "Original Array (Total length 100, Chunks [25, 25, 25, 25])"
        C0["Chunk 0\n[0-24]"]
        C1["Chunk 1\n[25-49]"]
        C2["Chunk 2\n[50-74]"]
        C3["Chunk 3\n[75-99]"]
    end
    
    subgraph "Operation: x[10:51]"
        OC0["Output Chunk 0\n[10-24]"]
        OC1["Output Chunk 1\n[25-49]"]
        OC2["Output Chunk 2\n[50-50]"]
    end
    
    C0 --"slice(10, 25, 1)"--> OC0
    C1 --"slice(None, None, None)"--> OC1
    C2 --"slice(0, 1, 1)"--> OC2
```

Sources: [dask/array/slicing.py:786-852](), [dask/array/tests/test_slicing.py:31-173]().

### Chunk Size Calculation
Slicing operations often change chunk sizes. The `new_blockdim` function calculates the new dimensions for each chunk after slicing. If a slice selects 15 elements from a chunk of 20, the new block dimension for that index will be 15.

Sources: [dask/array/slicing.py:702-726](), [dask/array/tests/test_slicing.py:21-27]().

## Advanced Indexing

Advanced indexing includes fancy indexing with lists or arrays, boolean indexing, and indexing with Dask arrays.

### Fancy Indexing with Lists
When indexing with a list of integers, Dask uses `slice_wrap_lists`. If only one list is present, it can often be handled by mapping indices to chunks. If multiple lists are used, Dask currently restricts this unless using `vindex`.

Dask partitions indices according to chunk boundaries. For example, if indexing `x[[5, 27]]` on an array with chunks of size 20, the index `5` maps to chunk 0 and `27` maps to chunk 1 (as index 7 within that chunk).

Sources: [dask/array/slicing.py:233-288](), [dask/array/slicing.py:566-634]().

### Boolean Indexing
Boolean indexing works by converting boolean masks into integer indices using `np.nonzero`.
1. **1D Boolean Indexing**: The boolean array is converted to integer indices, which are then handled by the fancy indexing logic.
2. **ND Boolean Indexing**: If the boolean array has the same shape as the Dask array, it triggers a more complex graph that filters elements chunk-wise.

Sources: [dask/array/slicing.py:77-85](), [dask/array/slicing.py:1047-1136]().

## Indexing with Dask Arrays

Dask supports indexing one Dask array with another. This is common in operations like `x[x > 0]`.

```mermaid
flowchart TD
    subgraph "Input Entities"
        X["Array: x"]
        IND["Array: index"]
    end
    
    subgraph "Processing (dask/array/_array_expr/_slicing.py)"
        SIDA["slice_with_int_dask_array()"]
        SIDAA["slice_with_int_dask_array_on_axis()"]
    end
    
    subgraph "Internal Mechanics"
        BW["blockwise()"]
        AOD["ArrayOffsetDep"]
        CSID["chunk.slice_with_int_dask_array"]
    end
    
    X --> SIDA
    IND --> SIDA
    SIDA --> SIDAA
    SIDAA --> BW
    BW --> AOD
    BW --> CSID
```

The implementation uses `blockwise` to align the chunks of the data array with the chunks of the indexer array. `ArrayOffsetDep` is used to track the cumulative offset of chunks so that local indices in the indexer array can be correctly mapped to the global data.

Sources: [dask/array/_array_expr/_slicing.py:29-79](), [dask/array/_array_expr/_slicing.py:151-210](), [dask/array/_array_expr/_slicing.py:213-223]().

## Shuffle Operations

Shuffling reorders elements along an axis based on a provided indexer (a list of lists of positional indices). Unlike simple slicing, shuffling is designed to reorganize data into specific chunk groups, often to prepare for operations like joins or to reduce fragmentation.

### Shuffle Logic
The `shuffle` function in `dask/array/_shuffle.py` performs the following:
1. **Validation**: Ensures the indexer is valid and chunk sizes are known [dask/array/_shuffle.py:74-79]().
2. **Rechunking**: Automatically rechunks other dimensions using `_rechunk_other_dimensions` to maintain consistent chunk sizes if the shuffle groups are large [dask/array/_shuffle.py:81]().
3. **Task Generation**: Creates `shuffle-split`, `shuffle-sorter`, and `shuffle-taker` nodes to move data between chunks [dask/array/_array_expr/_shuffle.py:116-121]().

### Chunk Size Tolerance
The configuration `array.chunk-size-tolerance` (default 1.25) controls how much a chunk is allowed to grow during shuffling before it is split. This prevents the creation of massive, unmanageable chunks during reordering.

Sources: [dask/array/_shuffle.py:20-93](), [dask/array/_shuffle.py:95-140](), [dask/array/_shuffle.py:142-163]().

## Efficiency and Performance

### Slicing Optimization
Dask attempts to avoid computation for no-op slices. If a slice is equivalent to `[:]` across all dimensions, `slice_array` raises a `SlicingNoop`, allowing the system to simply return the original array or an `Alias`.

Sources: [dask/array/slicing.py:161-164]().

### Large Chunk Warnings
If a slice (especially with repeated indices) would produce a chunk significantly larger than the configured `array.chunk-size`, Dask issues a warning. Users can control this behavior via the `array.slicing.split_large_chunks` configuration:
- `True`: Automatically split the large chunk into smaller ones.
- `False`: Allow the large chunk and silence the warning.

Sources: [docs/source/array-slicing.rst:71-98]().

## Summary of Key Functions

| Function | File | Description |
|:---|:---|:---|
| `slice_array` | `dask/array/slicing.py` | Primary entry point for generating the slicing task graph. |
| `_slice_1d` | `dask/array/slicing.py` | Computes the mapping of a 1D slice to a sequence of chunks. |
| `sanitize_index` | `dask/array/slicing.py` | Converts various index types (bool, float, etc.) into standard integer/slice forms. |
| `shuffle` | `dask/array/_shuffle.py` | Reorders an array along an axis based on grouped positional indices. |
| `normalize_index` | `dask/array/_array_expr/_slicing.py` | Handles Ellipsis, adds missing slices, and canonicalizes the index tuple. |

Sources: [dask/array/slicing.py:42-175](), [dask/array/slicing.py:786-852](), [dask/array/_shuffle.py:20-93](), [dask/array/_array_expr/_slicing.py:82-148]().

---

