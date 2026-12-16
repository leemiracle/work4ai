<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Array Operations and Routines · fetched 2026-11-19 -->

# Array Operations and Routines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/_array_expr/_gufunc.py](dask/array/_array_expr/_gufunc.py)
- [dask/array/blockwise.py](dask/array/blockwise.py)
- [dask/array/gufunc.py](dask/array/gufunc.py)
- [dask/array/numpy_compat.py](dask/array/numpy_compat.py)
- [dask/array/overlap.py](dask/array/overlap.py)
- [dask/array/routines.py](dask/array/routines.py)
- [dask/array/tests/test_array_function.py](dask/array/tests/test_array_function.py)
- [dask/array/tests/test_gufunc.py](dask/array/tests/test_gufunc.py)
- [dask/array/tests/test_map_blocks.py](dask/array/tests/test_map_blocks.py)
- [dask/array/tests/test_overlap.py](dask/array/tests/test_overlap.py)
- [dask/array/tests/test_routines.py](dask/array/tests/test_routines.py)
- [dask/array/tests/test_sparse.py](dask/array/tests/test_sparse.py)
- [dask/array/tests/test_ufunc.py](dask/array/tests/test_ufunc.py)
- [dask/array/ufunc.py](dask/array/ufunc.py)
- [dask/dataframe/tseries/tests/test_resample_expr.py](dask/dataframe/tseries/tests/test_resample_expr.py)
- [docs/source/array-api.rst](docs/source/array-api.rst)

</details>



This page explains Dask Array's manipulation functions, universal functions (ufuncs), generalized ufuncs (gufuncs), and interoperability protocols. Dask Array mirrors the NumPy API to provide a familiar interface for distributed array manipulation, including support for `einsum`, stacking, and axis swapping.

## Overview of Array Routines

Dask Array routines are high-level functions that manipulate the structure and content of arrays by coordinating operations across multiple chunks. These functions typically return a new `dask.array.Array` object with a task graph that represents the transformation.

```mermaid
flowchart TD
    subgraph "Manipulation Routines"
        trans["transpose() / swapaxes()"]
        stack["stack() / concatenate()"]
        flip["flip() / rot90()"]
    end

    subgraph "Element-wise & Ufuncs"
        ufunc["Universal Functions (ufunc)"]
        elem["elemwise()"]
        gufunc["apply_gufunc()"]
    end

    subgraph "Core Primitives"
        bw["blockwise()"]
        mb["map_blocks()"]
    end

    trans --> bw
    elem --> bw
    ufunc --> elem
    gufunc --> bw
    stack --> Array
```

Sources: [dask/array/routines.py:170-195](), [dask/array/ufunc.py:176-237](), [dask/array/gufunc.py:172-185]()

## Array Manipulation Functions

Manipulation routines allow for reordering axes, combining multiple arrays, or flipping data within chunks.

### Transpose and Axis Swapping
Transposition in Dask is implemented using `blockwise`, which reorders the indices of the chunks and applies `np.transpose` or `np.swapaxes` to each individual chunk during execution.

*   **`transpose(a, axes=None)`**: Reverses or permutes the axes of an array [dask/array/routines.py:185-195]().
*   **`swapaxes(a, axis1, axis2)`**: Interchanges two axes of an array [dask/array/routines.py:170-182]().
*   **`moveaxis(a, source, destination)`**: Moves axes of an array to new positions [dask/array/numpy_compat.py:155-170]().

### Joining and Splitting
Dask provides functions to combine arrays along existing or new axes.

*   **`concatenate(tup, axis=0)`**: Joins a sequence of arrays along an existing axis [dask/array/core.py:22]().
*   **`stack(tup, axis=0)`**: Joins a sequence of arrays along a new axis [dask/array/core.py:28]().
*   **`vstack`, `hstack`, `dstack`**: Specialized versions of concatenate that ensure minimum dimensionality (e.g., `vstack` uses `atleast_2d`) [dask/array/routines.py:131-167]().

### Flipping and Rotation
Flipping operations are implemented by slicing the array with a step of `-1` across the specified axes.

*   **`flip(m, axis=None)`**: Reverses the order of elements along the given axis [dask/array/routines.py:197-229]().
*   **`rot90(m, k=1, axes=(0, 1))`**: Rotates an array by 90 degrees in the plane specified by axes [dask/array/routines.py:242-270]().

Sources: [dask/array/routines.py:131-270](), [dask/array/numpy_compat.py:155-191]()

## Universal Functions (ufunc)

Dask supports NumPy universal functions (ufuncs) through the `dask.array.ufunc` module. These functions operate element-wise on arrays.

### Implementation and Data Flow
When a ufunc is called on a Dask Array, it is wrapped such that it calls `Array._elemwise`. This internal method dispatches the operation to `dask.array.core.elemwise`, which uses `blockwise` to apply the NumPy ufunc to every chunk in parallel.

```mermaid
sequenceDiagram
    participant User
    participant UFunc as da.log
    participant ArrayObj as dask.array.Array
    participant Elem as dask.array.core.elemwise
    participant BW as dask.array.core.blockwise

    User->>UFunc: call(dask_array)
    UFunc->>ArrayObj: _elemwise(np.log, ...)
    ArrayObj->>Elem: elemwise(np.log, ...)
    Elem->>BW: blockwise(np.log, ...)
    BW-->>User: Return new Dask Array
```

### Supported Ufuncs
Dask implements a vast majority of NumPy's ufuncs, including:
*   **Math**: `add`, `subtract`, `multiply`, `divide`, `log`, `exp`, `sqrt` [dask/array/ufunc.py:176-203]().
*   **Trigonometric**: `sin`, `cos`, `tan`, `arcsin` [dask/array/ufunc.py:205-221]().
*   **Comparison**: `greater`, `less`, `equal`, `not_equal` [dask/array/ufunc.py:223-237]().

Sources: [dask/array/ufunc.py:16-119](), [dask/array/ufunc.py:176-237]()

## Generalized Ufuncs (gufunc)

Generalized ufuncs (`gufuncs`) operate on "core dimensions" rather than just single elements. A common example is matrix multiplication (`(m,n),(n,p)->(m,p)`).

### `apply_gufunc`
The `apply_gufunc` function provides a way to apply functions that consume or produce core dimensions to Dask Arrays. It handles:
1.  **Signature Parsing**: Validates signatures like `(i)->()` [dask/array/gufunc.py:31-59]().
2.  **Dimension Alignment**: Ensures that core dimensions are not chunked (or rechunks them if `allow_rechunk=True`) [dask/array/gufunc.py:172-185]().
3.  **Loop Dimensions**: Automatically handles broadcasting of non-core (loop) dimensions across chunks [dask/array/gufunc.py:189-197]().

Sources: [dask/array/gufunc.py:31-185](), [dask/array/tests/test_gufunc.py:120-130]()

## Einstein Summation (`einsum`)

Dask Array provides an implementation of `einsum` for multi-dimensional linear algebra. It uses the `einsum` notation to specify complex contractions and summations.

Usage:
```python
import dask.array as da
result = da.einsum('ij,jk->ik', a, b)
```

The implementation dispatches to the optimized `einsum` functions of the underlying chunk library (like NumPy or CuPy).

Sources: [dask/array/routines.py:32](), [dask/array/einsumfuncs.py]()

## NumPy Compatibility via `__array_function__`

Dask Array implements the `__array_function__` protocol (NEP-18), allowing it to be passed directly into NumPy functions.

### How Dispatch Works
When a NumPy function (e.g., `np.concatenate([da1, da2])`) is called with Dask Arrays, NumPy delegates the execution to `dask.array.core.Array.__array_function__`. Dask then looks up its own implementation of that function and returns a Dask Array instead of a NumPy array.

```mermaid
flowchart LR
    subgraph "NumPy Space"
        np_call["np.sum(dask_array)"]
    end

    subgraph "Dask Dispatch"
        proto["Array.__array_function__"]
        lookup["Lookup 'sum' in dask.array"]
        da_impl["dask.array.reductions.sum"]
    end

    np_call --> proto
    proto --> lookup
    lookup --> da_impl
    da_impl -->|"Returns"| result["Dask Array"]
```

### Supported Protocols
*   **`__array_function__`**: Handles high-level NumPy functions [dask/array/tests/test_array_function.py:43-51]().
*   **`__array_ufunc__`**: Handles element-wise operations like `+`, `-`, and `np.log`.
*   **Type Precedence**: Dask Array respects type precedence, ensuring that if a Dask Array is mixed with a higher-priority type (like a sparse array), the correct dispatch occurs [dask/array/tests/test_array_function.py:223-230]().

Sources: [dask/array/tests/test_array_function.py:15-41](), [dask/array/tests/test_array_function.py:223-230]()

## Sparse and Custom Backends

Dask Array is backend-agnostic and can wrap any array-like object that follows the NumPy protocol, including `sparse.COO` or `cupy.ndarray`.

### Sparse Integration
When Dask Array wraps `sparse.COO` objects:
1.  Metadata (`_meta`) is stored as a zero-sized sparse array to track types and dtypes [dask/array/tests/test_sparse.py:113-132]().
2.  Operations like `transpose` or `sum` are performed by calling the corresponding method on the sparse chunk [dask/array/tests/test_sparse.py:21-75]().

Sources: [dask/array/tests/test_sparse.py:21-75](), [dask/array/tests/test_sparse.py:113-132]()

---

