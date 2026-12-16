<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Array Core Concepts · fetched 2026-11-19 -->

# Array Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/__init__.py](dask/array/__init__.py)
- [dask/array/core.py](dask/array/core.py)
- [dask/array/tests/test_array_core.py](dask/array/tests/test_array_core.py)
- [dask/array/tests/test_atop.py](dask/array/tests/test_atop.py)
- [dask/blockwise.py](dask/blockwise.py)
- [dask/highlevelgraph.py](dask/highlevelgraph.py)
- [dask/tests/test_distributed.py](dask/tests/test_distributed.py)
- [dask/tests/test_highgraph.py](dask/tests/test_highgraph.py)
- [docs/source/array-design.rst](docs/source/array-design.rst)
- [docs/source/array-overlap.rst](docs/source/array-overlap.rst)

</details>



This page provides a comprehensive overview of Dask Array's core architecture and fundamental concepts. Dask Array is a parallel, larger-than-memory N-dimensional array library that mimics NumPy's API while distributing computation across multiple cores or machines.

## Core Architecture

Dask Array provides a NumPy-like interface for distributed array computation. It achieves this by breaking large arrays into many smaller chunks and organizing them into a task graph, which is then executed in parallel.

### Natural Language to Code Entity Mapping: Array System

The following diagram bridges high-level array concepts to the specific code entities in the `dask.array` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User NumPy Code"]
        DistributedArray["Distributed N-D Array"]
        ComputationGraph["Computation Graph"]
        Subdivision["Chunking Strategy"]
    end

    subgraph "Code Entity Space"
        ArrayClass["dask.array.core.Array"]
        HLG["dask.highlevelgraph.HighLevelGraph"]
        ChunksTuple["Array.chunks (tuple[tuple[int, ...], ...])"]
        BlockwiseOp["dask.blockwise.Blockwise (Layer)"]
        MapBlocks["dask.array.core.map_blocks"]
    end

    User --> ArrayClass
    DistributedArray --> ArrayClass
    ComputationGraph --> HLG
    Subdivision --> ChunksTuple
    ArrayClass -->|"contains"| HLG
    ArrayClass -->|"defined by"| ChunksTuple
    MapBlocks -->|"generates"| BlockwiseOp
    BlockwiseOp -->|"member of"| HLG
```
Sources: [dask/array/core.py:383-402](), [dask/blockwise.py:123-130]()

### The Array Class

The `Array` class is the primary entry point for working with distributed arrays in Dask. It implements the `DaskMethodsMixin` to support standard operations like `compute` and `persist`.

```mermaid
classDiagram
    class Array {
        +name: str
        +chunks: tuple
        +dask: HighLevelGraph
        +dtype: numpy.dtype
        +shape: tuple
        +ndim: int
        +numblocks: tuple
        +__dask_keys__()
        +compute()
        +persist()
        +rechunk()
        +map_blocks()
        +map_overlap()
    }
```

The `Array` class represents a logical N-dimensional array composed of chunks, with the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `name`    | Unique identifier for the array in the task graph [dask/array/core.py:383]() |
| `chunks`  | Tuple of tuples describing the chunk sizes along each dimension [dask/array/core.py:384]() |
| `dask`    | A `HighLevelGraph` representing the computation [dask/array/core.py:382]() |
| `dtype`   | NumPy data type of the array [dask/array/core.py:385]() |
| `_meta`   | Metadata propagation object (usually an empty NumPy array) [dask/array/core.py:1120-1130]() |

Sources: [dask/array/core.py:381-402](), [docs/source/array-design.rst:12-24]()

## Chunking and Metadata

Chunking is the strategy of dividing a large array into smaller, manageable blocks. Dask tracks the size of every block in every dimension.

### Normalizing Chunks
Dask Array uses `normalize_chunks` to convert various user inputs (like integers, dictionaries, or "auto") into a canonical `tuple[tuple[int, ...], ...]` format.
- `len(chunks) == ndim`: The number of outer tuples matches the dimensions [docs/source/array-design.rst:97]().
- `tuple(map(sum, chunks)) == shape`: The sum of chunk sizes equals the total array size [docs/source/array-design.rst:98]().

### Metadata Propagation
Dask Array uses a `_meta` attribute to track the underlying array type (e.g., NumPy, CuPy, Sparse) and its `dtype` without performing actual computation.
- Functions like `compute_meta` and `meta_from_array` ensure that Dask knows the result type of an operation (like `x + 1`) before it runs [dask/array/utils.py:52-54]().
- This allows Dask to dispatch to the correct backend (e.g., using `cupy` if the chunks are CuPy arrays) [dask/array/core.py:1120-1135]().

Sources: [dask/array/core.py:247-354](), [docs/source/array-design.rst:78-107](), [docs/source/array-design.rst:108-133]()

## Blockwise and map_blocks

`Blockwise` is the fundamental primitive for array operations in Dask. Most element-wise operations, simple re-arrangements, and `map_blocks` calls are implemented as `Blockwise` layers in the `HighLevelGraph`.

### Data Flow in Blockwise Operations

The following diagram shows how `Blockwise` layers bridge the logical indexing of an array to the physical task generation.

```mermaid
graph TD
    subgraph "Logic: Blockwise Layer"
        TaskTemplate["Task Template: func(_0, _1)"]
        OutputIndices["Output Indices: (i, j)"]
        InputA["Input A: (i, j)"]
        InputB["Input B: (j, k)"]
    end

    subgraph "Implementation: HighLevelGraph"
        Layer["dask.layers.Blockwise"]
        Gen["_make_blockwise_graph"]
    end

    subgraph "Materialized: Task Graph"
        Task1["('out', 0, 0): (func, ('A', 0, 0), ('B', 0, 0))"]
        Task2["('out', 0, 1): (func, ('A', 0, 1), ('B', 1, 0))"]
    end

    TaskTemplate --> Layer
    OutputIndices --> Layer
    Layer --> Gen
    Gen --> Task1
    Gen --> Task2
```
Sources: [dask/blockwise.py:123-130](), [dask/array/tests/test_array_core.py:131-158]()

### map_blocks
`map_blocks` is the user-facing API for applying a function to every chunk of a Dask array.
- It accepts a function `func` and applies it to each block independently [dask/array/core.py:551]().
- It can provide `block_id` or `block_info` to the function to allow coordinate-aware processing [docs/source/array-overlap.rst:137-147]().
- It handles multiple input arrays, provided they can be broadcast together [dask/array/core.py:560-580]().

Sources: [dask/array/core.py:551-1031](), [docs/source/array-overlap.rst:109-148]()

## HighLevelGraph for Arrays

Dask Array computations are represented as `HighLevelGraph` objects, which consist of high-level `Layer` objects rather than individual task dictionaries.

### Key Layer Types
1.  **MaterializedLayer**: A standard dictionary-backed layer for arbitrary tasks [dask/highlevelgraph.py:139]().
2.  **Blockwise**: A symbolic layer representing an operation applied across many blocks [dask/layers.py:67]().
3.  **ArrayBlockIdDep / ArraySliceDep**: Dependencies used within Blockwise layers to provide block indices or slices to tasks [dask/array/core.py:70]().

### Optimization
The `HighLevelGraph` allows for optimizations like **Layer Fusion**. If two `Blockwise` operations are sequential (e.g., `x + 1` followed by `x * 2`), Dask can fuse them into a single `Blockwise` layer that performs `(x + 1) * 2` in one task per chunk, reducing overhead [dask/array/optimization.py:178]().

Sources: [dask/highlevelgraph.py:51-65](), [dask/blockwise.py:16-17](), [dask/array/tests/test_atop.py:31-70]()

## Execution and Lazy Evaluation

Dask Arrays are lazy. No computation happens when defining the graph.

- **`compute()`**: Triggers the materialization of the graph and executes it using the configured scheduler (e.g., `threads`, `processes`, or `distributed`) [dask/array/core.py:375]().
- **`persist()`**: Similar to compute, but instead of returning a NumPy array to the local process, it triggers computation and keeps the resulting chunks in memory on the workers, returning a new Dask Array pointing to those materialized chunks [dask/array/core.py:376]().
- **`__array_function__`**: Dask Array implements this protocol to allow NumPy functions (like `np.sum(dask_array)`) to be redirected to Dask's distributed implementations [dask/array/core.py:184-204]().

Sources: [dask/array/core.py:375-402](), [dask/base.py:55-63](), [dask/array/tests/test_distributed.py:71-77]()

---

