<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Array Creation and Initialization · fetched 2026-11-19 -->

# Array Creation and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/creation.py](dask/array/creation.py)
- [dask/array/random.py](dask/array/random.py)
- [dask/array/tests/test_creation.py](dask/array/tests/test_creation.py)
- [dask/array/tests/test_cupy_random.py](dask/array/tests/test_cupy_random.py)
- [dask/array/tests/test_random.py](dask/array/tests/test_random.py)
- [dask/array/tests/test_wrap.py](dask/array/tests/test_wrap.py)
- [dask/array/wrap.py](dask/array/wrap.py)
- [docs/source/array-random.rst](docs/source/array-random.rst)
- [docs/source/array-stats.rst](docs/source/array-stats.rst)

</details>



This page documents the technical implementation of Dask array creation and initialization. Dask arrays are lazily evaluated collections of smaller array-like "chunks" (typically NumPy or CuPy arrays). The creation process involves defining a task graph that, when executed, generates these chunks in parallel.

## Overview of Creation Mechanisms

Dask mirrors the NumPy API for array creation while introducing a `chunks` parameter to manage data distribution. The system uses a dispatch mechanism to support multiple backends (e.g., NumPy, CuPy).

### Creation Data Flow

```mermaid
graph TD
    subgraph "Entry Points"
        F1["da.zeros, da.ones, da.empty"]
        F2["da.arange, da.linspace"]
        F3["da.random.Generator"]
        F4["da.from_array, da.from_delayed"]
    end

    subgraph "Processing Logic"
        PC["normalize_chunks()"]
        WP["_parse_wrap_args()"]
        BT["broadcast_trick()"]
    end

    subgraph "Graph Generation"
        BW["blockwise()"]
        HLG["HighLevelGraph"]
    end

    F1 --> WP
    F2 --> PC
    F3 --> HLG
    WP --> BT
    BT --> BW
    BW --> AR["dask.array.core.Array"]
```

Sources: [dask/array/creation.py:1-33](), [dask/array/wrap.py:18-45](), [dask/array/random.py:113-160]()

## Basic Constructors and the "Broadcast Trick"

Dask implements `zeros`, `ones`, and `empty` using a "broadcast trick" to minimize memory usage for uniform arrays.

### Implementation Details
Functions like `ones` and `zeros` are registered via `array_creation_dispatch` [dask/array/wrap.py:168-183](). They utilize `broadcast_trick`, a decorator that wraps common NumPy functions. Instead of creating a full chunk of data, it creates a 0-dimensional or 1-element array and uses `np.broadcast_to` to represent the full chunk shape [dask/array/wrap.py:143-165](). This ensures that Dask serialization is aware of the "real" size while only sending a single value across the network [dask/array/wrap.py:155-157]().

### Core Wrapper Functions
*   `wrap_func_shape_as_first_arg`: Used for functions where `shape` is the primary argument. It uses `blockwise` to generate the graph [dask/array/wrap.py:48-81]().
*   `wrap_func_like`: Used for `*_like` functions. It iterates over chunks and applies the creation function to each partition [dask/array/wrap.py:84-109]().

| Function | Source Definition | Logic |
| :--- | :--- | :--- |
| `ones` | [dask/array/wrap.py:168]() | `broadcast_trick(np.ones_like)` |
| `zeros` | [dask/array/wrap.py:174]() | `broadcast_trick(np.zeros_like)` |
| `full` | [dask/array/wrap.py:213]() | Validates scalar `fill_value`, then calls `_full` |
| `empty_like` | [dask/array/creation.py:60]() | Handles `NaN` shapes via `map_blocks` |

Sources: [dask/array/wrap.py:132-225](), [dask/array/creation.py:60-119]()

## Sequence and Grid Creation

### arange and linspace
`da.arange` calculates the number of elements based on `start`, `stop`, and `step`, then partitions the range into chunks [dask/array/creation.py:306-381](). `da.linspace` follows a similar pattern but focuses on the number of samples (`num`) and handles the `endpoint` logic [dask/array/creation.py:384-467]().

### Grid Generation
*   `meshgrid`: Takes 1D Dask arrays and creates coordinate matrices. It uses `broadcast_to` internally to expand vectors into the grid [dask/array/creation.py:470-506]().
*   `indices`: Generates a grid of indices for a given shape. It constructs 1D `arange` arrays for each dimension and passes them to `meshgrid` [dask/array/creation.py:509-559]().

Sources: [dask/array/creation.py:306-559]()

## Random Number Generation

Dask provides two primary interfaces for random numbers: the modern `Generator` and the legacy `RandomState`.

### The Generator Class
`dask.array.random.Generator` (instantiated via `default_rng`) is the recommended interface [dask/array/random.py:30-93](). It relies on a `BitGenerator` (like `PCG64`) to manage state.

**Key Design Patterns:**
1.  **BitGenerator Spawning:** To ensure independent random streams in parallel, Dask "spawns" new `BitGenerator` states for each chunk using `_spawn_bitgens` [dask/array/random.py:148]().
2.  **Function Wrapping:** Most distribution methods (e.g., `beta`, `normal`) use `_wrap_func`, which handles parameter broadcasting and graph construction [dask/array/random.py:114-124]().
3.  **Determinism:** Names for random tasks include tokens of the bit generator state and parameters to ensure consistency across re-computations [dask/array/random.py:150]().

### Backend Dispatch in Random
The `Generator` class determines its backend (NumPy or CuPy) by inspecting the type of the provided `bit_generator` [dask/array/random.py:102-112]().

```mermaid
graph LR
    subgraph "Random Graph Construction"
        DG["da.random.default_rng(seed)"]
        SP["_spawn_bitgens(n_chunks)"]
        TK["Task(key, _choice_rng, bitgen, ...)"]
        HLG["HighLevelGraph.from_collections"]
    end

    DG --> SP
    SP --> TK
    TK --> HLG
    HLG --> DA["dask.array.core.Array"]
```

Sources: [dask/array/random.py:30-158](), [docs/source/array-random.rst:1-55]()

## Backend Dispatch and Interoperability

Dask uses a dispatch system to allow different array libraries (like CuPy) to provide their own implementations of creation functions.

### `array_creation_dispatch`
This object manages the registration of backend-specific creation functions [dask/array/backends.py]().
*   `to_backend(x, backend=...)`: Moves an existing Dask array to a new backend (e.g., from CPU to GPU) by dispatching to the `to_backend` method of the target library's entrypoint [dask/array/creation.py:35-57]().
*   **Registration:** Backends register their functions (like `ones`, `zeros`) using `register_inplace` [dask/array/wrap.py:168-174]().

### Implementation of `empty_like` and `zeros_like`
These functions check for `NaN` shapes (common in Dask DataFrames). If a shape is unknown, they fall back to `map_blocks` to apply the underlying library's `like` function at compute time [dask/array/creation.py:109-110](), [dask/array/creation.py:164-165]().

Sources: [dask/array/creation.py:14-57](), [dask/array/wrap.py:168-185](), [dask/array/tests/test_cupy_random.py:16-36]()

## Summary of Key Classes and Functions

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `Array` | [dask/array/core.py]() | The primary collection class returned by all creation functions. |
| `Generator` | [dask/array/random.py:30]() | Container for modern BitGenerators and random distributions. |
| `wrap_func_shape_as_first_arg` | [dask/array/wrap.py:48]() | Core utility for converting NumPy-style shape-based functions to Dask. |
| `array_creation_dispatch` | [dask/array/backends.py]() | Registry for backend-specific array creation logic. |
| `normalize_chunks` | [dask/array/core.py]() | Ensures chunk specifications are consistent with the array shape. |

Sources: [dask/array/creation.py:1-25](), [dask/array/random.py:30-93](), [dask/array/wrap.py:48-81]()

---

