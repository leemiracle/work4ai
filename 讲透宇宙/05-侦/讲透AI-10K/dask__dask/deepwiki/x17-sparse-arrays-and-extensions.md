<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Sparse Arrays and Extensions · fetched 2026-11-19 -->

# Sparse Arrays and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/array/chunk_types.py](dask/array/chunk_types.py)
- [dask/array/ma.py](dask/array/ma.py)
- [dask/array/numpy_compat.py](dask/array/numpy_compat.py)
- [dask/array/routines.py](dask/array/routines.py)
- [dask/array/tests/test_array_function.py](dask/array/tests/test_array_function.py)
- [dask/array/tests/test_cupy_core.py](dask/array/tests/test_cupy_core.py)
- [dask/array/tests/test_cupy_creation.py](dask/array/tests/test_cupy_creation.py)
- [dask/array/tests/test_cupy_linalg.py](dask/array/tests/test_cupy_linalg.py)
- [dask/array/tests/test_cupy_overlap.py](dask/array/tests/test_cupy_overlap.py)
- [dask/array/tests/test_cupy_percentile.py](dask/array/tests/test_cupy_percentile.py)
- [dask/array/tests/test_cupy_routines.py](dask/array/tests/test_cupy_routines.py)
- [dask/array/tests/test_dispatch.py](dask/array/tests/test_dispatch.py)
- [dask/array/tests/test_masked.py](dask/array/tests/test_masked.py)
- [dask/array/tests/test_routines.py](dask/array/tests/test_routines.py)
- [dask/array/tests/test_sparse.py](dask/array/tests/test_sparse.py)
- [docs/source/array-api.rst](docs/source/array-api.rst)

</details>



**Purpose**: This document explains Dask Array's support for sparse arrays and extension array types through the `__array_function__` protocol. It covers integration with the `sparse` library (particularly `sparse.COO`), type precedence mechanisms, and interoperability with alternative backends like CuPy and custom array types.

For core array concepts and metadata propagation, see [Array Core Concepts](#3.2.1). For array creation and backend dispatch basics, see [Array Creation and Initialization](#3.2.2).

## Overview

Dask Array extends beyond standard NumPy arrays to support alternative array implementations through two main mechanisms:

1. **Sparse Array Integration**: Native support for `sparse.COO` sparse arrays from the `sparse` library.
2. **`__array_function__` Protocol**: NumPy's extension mechanism for custom array types, enabling interoperability with CuPy, custom wrappers, and other NumPy-compatible libraries.

These extension mechanisms allow Dask to operate on specialized array types while preserving their semantics and storage characteristics throughout the computation graph.

Sources: [dask/array/tests/test_sparse.py:1-192](), [dask/array/tests/test_array_function.py:1-266]()

## Sparse Array Integration

### Sparse Array Support Architecture

```mermaid
graph TB
    subgraph "User Operations"
        DenseArray["Dask Array<br/>(dense)"]
        SparseArray["Dask Array<br/>(sparse.COO)"]
        Operations["Operations<br/>arithmetic, slicing,<br/>reductions, rechunking"]
    end
    
    subgraph "Conversion Layer"
        MapBlocks["map_blocks()<br/>sparse.COO.from_numpy"]
        FromArray["from_array()<br/>sparse.COO object"]
        FromDelayed["from_delayed()<br/>meta=sparse.COO"]
    end
    
    subgraph "Metadata System"
        MetaAttr["_meta attribute<br/>sparse.COO instance"]
        MetaFromArray["meta_from_array()<br/>sparse type handling"]
        MetaPropagation["Metadata Propagation<br/>through operations"]
    end
    
    subgraph "Operation Dispatch"
        BlockwisePrim["blockwise primitive<br/>preserves sparsity"]
        Reductions["Reduction functions<br/>sum, mean, var, etc."]
        ArrayFunc["__array_function__<br/>protocol dispatch"]
    end
    
    DenseArray --> MapBlocks
    MapBlocks --> SparseArray
    FromArray --> SparseArray
    FromDelayed --> SparseArray
    
    SparseArray --> MetaAttr
    MetaAttr --> MetaPropagation
    MetaFromArray --> MetaAttr
    
    SparseArray --> Operations
    Operations --> BlockwisePrim
    Operations --> Reductions
    BlockwisePrim --> ArrayFunc
    Reductions --> ArrayFunc
    
    ArrayFunc --> MetaPropagation
```

Sources: [dask/array/tests/test_sparse.py:79-94](), [dask/array/tests/test_sparse.py:147-171]()

### Creating Sparse Dask Arrays

Dask supports three primary methods for creating sparse arrays:

#### Method 1: Converting Existing Arrays with `map_blocks`

The most common approach uses `map_blocks` to convert dense blocks to sparse:

```python
# Convert dense array to sparse by applying sparse.COO to each block
x = da.random.random((100, 100), chunks=(50, 50))
x[x < 0.9] = 0  # Make mostly sparse
y = x.map_blocks(sparse.COO.from_numpy)
```

This approach is demonstrated in `test_basic` in [dask/array/tests/test_sparse.py:79-84]().

#### Method 2: Using `from_array`

When you already have a sparse array object:

```python
x = sparse.COO.from_numpy(np.eye(10))
d = da.from_array(x, chunks=(5, 5))
# d._meta is automatically a sparse.COO instance
```

The `from_array` function automatically detects and preserves the sparse type, as tested in [dask/array/tests/test_sparse.py:157-164]().

#### Method 3: Using `from_delayed` with Meta

For lazy construction from delayed objects:

```python
def f():
    return sparse.COO.from_numpy(np.eye(3))

d = dask.delayed(f)()
x = da.from_delayed(d, shape=(3, 3), meta=sparse.COO.from_numpy(np.eye(1)))
```

The `meta` parameter must be provided to establish the sparse type, as shown in [dask/array/tests/test_sparse.py:147-155]().

Sources: [dask/array/tests/test_sparse.py:147-171]()

### Metadata Propagation

The `_meta` attribute is critical for preserving sparse types through operations. Dask ensures that the chunk type remains consistent across transformations.

| Operation Type | Metadata Behavior | Test Reference |
|---------------|-------------------|----------------|
| Arithmetic (`y + 1`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:120]() |
| Reductions (`y.sum(axis=0)`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:121]() |
| Statistical (`y.var(axis=0)`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:122]() |
| Slicing (`y[:5, ::2]`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:123]() |
| Rechunking (`y.rechunk((2, 2))`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:124]() |
| Mixed ops (`y - z`) | Preserves `sparse.COO` | [dask/array/tests/test_sparse.py:125]() |
| Concatenate (`np.concatenate([y, y])`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:127]() |
| Stack (`np.stack([y, y])`) | Returns `sparse.COO` | [dask/array/tests/test_sparse.py:129]() |

The metadata system ensures type consistency throughout the computation graph. The `meta_from_array` utility specifically handles sparse types as tested in [dask/array/tests/test_sparse.py:173-177]().

Sources: [dask/array/tests/test_sparse.py:113-132](), [dask/array/tests/test_sparse.py:173-177]()

### Supported Operations on Sparse Arrays

#### Arithmetic and Element-wise Operations

```mermaid
graph LR
    SparseInput["sparse.COO<br/>Dask Array"]
    
    subgraph "Element-wise"
        Arithmetic["2 * x, x / 2, x + x"]
        Comparison["x > 0.5"]
        Unary["abs(x), x**2"]
        UFuncs["da.expm1(x)"]
    end
    
    subgraph "Array Manipulation"
        Indexing["x[0], x[:, 1]<br/>x[:1, None, 1:3]"]
        Transpose["x.T<br/>da.transpose(x)"]
        Reshape["x.reshape(...)"]
    end
    
    subgraph "Reductions"
        BasicRed["sum(), mean()<br/>std(), var()"]
        NanRed["nanmean(), nanmax()<br/>nanmin(), nansum()"]
        AxisRed["sum(axis=0)<br/>mean(axis=1)"]
    end
    
    SparseInput --> Arithmetic
    SparseInput --> Comparison
    SparseInput --> Unary
    SparseInput --> UFuncs
    SparseInput --> Indexing
    SparseInput --> Transpose
    SparseInput --> Reshape
    SparseInput --> BasicRed
    SparseInput --> NanRed
    SparseInput --> AxisRed
```

The test suite in [dask/array/tests/test_sparse.py:21-75]() defines a comprehensive list of supported operations, including:

- **Arithmetic**: `2 * x`, `x / 2`, `x**2`, `x + x`, `x * x`.
- **Indexing**: `x[0]`, `x[:, 1]`, `x[:1, None, 1:3]`.
- **Transpose**: `x.T`, `da.transpose(x, (1, 2, 0))`.
- **Reductions**: `nanmean`, `nanmax`, `nanmin`, `nanprod`, `nanstd`, `nanvar`, `nansum`, `sum`, `mean`, `std`, `var`.
- **Linear Algebra**: `x.dot(array)`, `da.tensordot(x, y, axes=...)`.
- **Utilities**: `astype`, `map_blocks`, `map_overlap`, `round`, `abs`, `rechunk`.
- **Creation**: `np.zeros_like(x)`, `np.ones_like(x)`, `np.full_like(x, fill_value=2)`.

Sources: [dask/array/tests/test_sparse.py:21-94](), [dask/array/tests/test_sparse.py:96-111]()

#### Linear Algebra Operations

Sparse arrays support tensor operations with special handling:

```python
# Dot product
result = x.dot(np.arange(x.shape[-1]))

# Tensor dot with multiple axes
result = da.tensordot(x, y, axes=(2, 0))
result = da.tensordot(x, y, axes=((1, 2), (1, 0)))
```

The `tensordot` operation preserves sparsity when both inputs are sparse, as demonstrated in [dask/array/tests/test_sparse.py:96-111]().

Sources: [dask/array/tests/test_sparse.py:54-56](), [dask/array/tests/test_sparse.py:96-111]()

#### Special Reductions: numel and nannumel

Sparse arrays require special handling for counting elements:

```python
from dask.array.reductions import numel, nannumel

# Count total elements (handles sparse fill values)
total = numel(sparse_array, axis=None, keepdims=False)

# Count non-NaN elements (sparse-aware)
non_nan = nannumel(sparse_array, axis=0, keepdims=True)
```

These functions are tested across various axis configurations and keepdims settings in [dask/array/tests/test_sparse.py:179-192]().

Sources: [dask/array/tests/test_sparse.py:179-192]()

## Masked Arrays and Sparsity

Dask provides a `da.ma` module for masked arrays, which often interact with sparse workflows. Masked arrays are registered as valid chunk types via `register_chunk_type(np.ma.MaskedArray)` [dask/array/chunk_types.py:6]().

Operations on masked arrays like `da.ma.masked_equal` [dask/array/ma.py:51-56]() or `da.ma.masked_where` [dask/array/ma.py:77-90]() use `blockwise` or `map_blocks` to preserve the masking logic across partitions. Mixed operations between dense and masked arrays result in masked output types [dask/array/tests/test_masked.py:159-170]().

Sources: [dask/array/ma.py:1-229](), [dask/array/tests/test_masked.py:1-250]()

## The `__array_function__` Protocol

### Protocol Overview

The `__array_function__` protocol (NEP 18) allows custom array types to override NumPy function behavior. When a NumPy function is called with a Dask array or other custom array type, NumPy delegates to the type's `__array_function__` implementation.

```mermaid
graph TB
    subgraph "Function Call"
        NPFunc["np.concatenate([x, y])"]
        NPMean["np.mean(x)"]
        NPDot["np.dot(x, y)"]
    end
    
    subgraph "Dispatch Mechanism"
        ArrayFunc["__array_function__<br/>protocol check"]
        TypeCheck["Type precedence<br/>evaluation"]
        Delegate["Delegate to<br/>appropriate implementation"]
    end
    
    subgraph "Implementations"
        DaskImpl["Dask Array<br/>implementation"]
        SparseImpl["sparse.COO<br/>implementation"]
        CuPyImpl["CuPy<br/>implementation"]
        CustomImpl["Custom type<br/>implementation"]
        FallbackNumPy["Fallback to<br/>NumPy (with warning)"]
    end
    
    NPFunc --> ArrayFunc
    NPMean --> ArrayFunc
    NPDot --> ArrayFunc
    
    ArrayFunc --> TypeCheck
    TypeCheck --> Delegate
    
    Delegate --> DaskImpl
    Delegate --> SparseImpl
    Delegate --> CuPyImpl
    Delegate --> CustomImpl
    Delegate --> FallbackNumPy
```

Sources: [dask/array/tests/test_array_function.py:15-51]()

### Dask Array Protocol Implementation

Dask implements `__array_function__` to support a wide range of NumPy functions. This allows users to pass Dask arrays directly to NumPy routines:

| Function Category | Examples | Test Reference |
|------------------|----------|----------------|
| Array creation | `append`, `block` | [dask/array/tests/test_array_function.py:18-28]() |
| Concatenation | `concatenate`, `hstack`, `vstack`, `dstack`, `stack` | [dask/array/tests/test_array_function.py:19-31]() |
| Linear algebra | `dot`, `matmul`, `linalg.norm` | [dask/array/tests/test_array_function.py:21-32]() |
| Statistics | `mean`, `var`, `sum`, `cov` | [dask/array/tests/test_array_function.py:20-30]() |
| Manipulation | `flip`, `transpose`, `round`, `insert`, `delete`, `select` | [dask/array/tests/test_array_function.py:23-40]() |
| Reductions | `min`, `amin`, `max` | [dask/array/tests/test_array_function.py:33-34]() |
| FFT | `fft.fft`, `fft.fft2` | [dask/array/tests/test_array_function.py:71-81]() |

Sources: [dask/array/tests/test_array_function.py:15-81]()

### Not Implemented Functions

For functions Dask hasn't implemented, a `FutureWarning` is issued and the function falls back to NumPy (potentially triggering computation or raising errors if the array cannot be converted):

```python
# Functions that trigger warnings
np.min_scalar_type(dask_array)  # Warns: not implemented by Dask
np.linalg.det(dask_array)       # Warns: not implemented by Dask
np.sort(dask_array)             # Warns: not implemented by Dask
```

This behavior is tested in [dask/array/tests/test_array_function.py:83-99]() and [dask/array/tests/test_array_function.py:187-194]().

Sources: [dask/array/tests/test_array_function.py:83-99](), [dask/array/tests/test_array_function.py:187-194]()

### Type Precedence and Interoperability

Dask manages a registry of "handled" chunk types. By default, this includes `numpy.ndarray`, `numpy.ma.MaskedArray`, `cupy.ndarray`, and `sparse.SparseArray` [dask/array/chunk_types.py:6-37]().

#### Type Precedence Hierarchy
Dask follows NEP 13/18 type casting hierarchies. Dask defers to types that wrap it (upcast types) and expects types it wraps (downcast types) to defer to Dask.

```mermaid
graph LR
    subgraph "Type Precedence"
        Upcast["WrappedArray<br/>(Wraps Dask)"]
        DaskArray["Dask Array"]
        Downcast["EncapsulateNDArray<br/>(Registered Chunk Type)"]
    end
    
    Upcast -- "Highest" --> DaskArray
    DaskArray -- "Medium" --> Downcast
    
    subgraph "Binary Operations"
        BinOp["np.matmul(x, y)"]
    end
    
    BinOp --> ResultType["Returns highest<br/>precedence type"]
```

If a type is registered via `register_chunk_type` [dask/array/chunk_types.py:9](), Dask treats it as a valid internal chunk type and does not defer to it in arithmetic operations. If a type is unknown and below Dask in the hierarchy, a `TypeError` is raised as both types return `NotImplemented` [dask/array/chunk_types.py:87-94]().

Sources: [dask/array/chunk_types.py:1-158](), [dask/array/tests/test_array_function.py:197-229]()

## Interoperability with GPU Arrays (CuPy)

Dask Array supports GPU-backed chunks via CuPy. This is achieved by registering `cupy.ndarray` as a valid chunk type [dask/array/chunk_types.py:112]() and using `asarray=False` during creation:

```python
import cupy
import dask.array as da

# Create CuPy array on GPU
c = cupy.random.default_rng().random((100, 100))

# Wrap in Dask without moving to CPU
dc = da.from_array(c, chunks=(50, 50), asarray=False)

# Operations maintain GPU residence
result = dc.sum(axis=0)
assert type(result._meta) is cupy.ndarray
```

Dask also supports GPU-specific reductions like `da.percentile` for CuPy [dask/array/tests/test_cupy_percentile.py:18-35]() and linear algebra routines like `da.linalg.svd` [dask/array/tests/test_array_function.py:132-145]().

Sources: [dask/array/tests/test_cupy_core.py:128-146](), [dask/array/tests/test_cupy_percentile.py:1-85](), [dask/array/chunk_types.py:109-114]()

## Implementation Details

### Valid Chunk Types
The system maintains `_HANDLED_CHUNK_TYPES` [dask/array/chunk_types.py:6](). Functions like `is_valid_chunk_type(type)` [dask/array/chunk_types.py:145]() and `is_valid_array_chunk(array)` [dask/array/chunk_types.py:155]() are used to validate if an object can be stored inside a Dask Array partition.

### Backend Dispatch
Dask Array uses a dispatch mechanism for backend-specific logic. For example, `register_cupy()` [dask/array/tests/test_cupy_percentile.py:15]() configures Dask to use CuPy-specific implementations for certain routines.

### HTML Representation for Sparse Arrays
Sparse Dask arrays provide specialized HTML representations in Jupyter. This is important because sparse arrays do not have a fixed byte size in the same way dense arrays do, so the "Bytes" field is often omitted or replaced with sparsity metrics [dask/array/tests/test_sparse.py:134-145]().

Sources: [dask/array/chunk_types.py:1-158](), [dask/array/tests/test_sparse.py:134-145](), [dask/array/ma.py:1-229]()

---

