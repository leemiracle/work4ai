<!-- source: DeepWiki mcp.deepwiki.com · repo cupy/cupy · page 2 Core Array System · fetched 2026-11-19 -->

# Core Array System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/__init__.py](cupy/__init__.py)
- [cupy/_core/_carray.pxd](cupy/_core/_carray.pxd)
- [cupy/_core/_carray.pyx](cupy/_core/_carray.pyx)
- [cupy/_core/core.pxd](cupy/_core/core.pxd)
- [cupy/_core/core.pyx](cupy/_core/core.pyx)
- [cupy/_core/dlpack.pxd](cupy/_core/dlpack.pxd)
- [cupy/_core/dlpack.pyx](cupy/_core/dlpack.pyx)
- [cupy/_creation/from_data.py](cupy/_creation/from_data.py)
- [cupy/_io/__init__.py](cupy/_io/__init__.py)
- [cupy/_io/npz.py](cupy/_io/npz.py)
- [cupy/_io/text.py](cupy/_io/text.py)
- [cupy_backends/cuda/libs/nvtx.pyx](cupy_backends/cuda/libs/nvtx.pyx)
- [cupy_backends/cupy_tx.h](cupy_backends/cupy_tx.h)
- [cupy_backends/stub/cupy_nvtx.h](cupy_backends/stub/cupy_nvtx.h)
- [docs/source/reference/creation.rst](docs/source/reference/creation.rst)
- [tests/cupy_tests/core_tests/test_dlpack.py](tests/cupy_tests/core_tests/test_dlpack.py)
- [tests/cupy_tests/core_tests/test_internal.py](tests/cupy_tests/core_tests/test_internal.py)
- [tests/cupy_tests/core_tests/test_mdspan.py](tests/cupy_tests/core_tests/test_mdspan.py)
- [tests/cupy_tests/core_tests/test_ndarray.py](tests/cupy_tests/core_tests/test_ndarray.py)
- [tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py](tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py)
- [tests/cupy_tests/core_tests/test_ndarray_cuda_array_interface.py](tests/cupy_tests/core_tests/test_ndarray_cuda_array_interface.py)
- [tests/cupy_tests/core_tests/test_ndarray_indexing.py](tests/cupy_tests/core_tests/test_ndarray_indexing.py)
- [tests/cupy_tests/core_tests/test_reduction.py](tests/cupy_tests/core_tests/test_reduction.py)
- [tests/cupy_tests/creation_tests/test_from_data.py](tests/cupy_tests/creation_tests/test_from_data.py)
- [tests/cupy_tests/manipulation_tests/test_basic.py](tests/cupy_tests/manipulation_tests/test_basic.py)
- [tests/cupy_tests/manipulation_tests/test_dims.py](tests/cupy_tests/manipulation_tests/test_dims.py)
- [tests/cupy_tests/manipulation_tests/test_join.py](tests/cupy_tests/manipulation_tests/test_join.py)
- [tests/cupy_tests/manipulation_tests/test_rearrange.py](tests/cupy_tests/manipulation_tests/test_rearrange.py)
- [tests/cupy_tests/test_numpy_interop.py](tests/cupy_tests/test_numpy_interop.py)

</details>



The Core Array System is the foundation of CuPy, implementing the multi-dimensional array (`cupy.ndarray`) class that serves as the primary data structure for GPU-accelerated computation. This page documents the internal architecture of the array system, including its class structure, memory management, initialization process, and NumPy compatibility mechanisms.

For array creation functions and manipulation operations, see [Array Creation and Manipulation](#2.1). For zero-copy interoperability with other frameworks, see [Interoperability Protocols](#2.2).

## Class Architecture

CuPy's array system is implemented using a two-layer class hierarchy that separates low-level Cython operations from the high-level Python interface. The base functionality is implemented in `_ndarray_base`, while `ndarray` provides the user-facing API.

**Class Hierarchy and Entity Mapping**
```mermaid
classDiagram
    class _ndarray_base {
        <<cupy._core.core.pxd>>
        +shape_t _shape
        +strides_t _strides
        +dtype dtype
        +MemoryPointer data
        +Py_ssize_t size
        +_ndarray_base base
        +bint _c_contiguous
        +bint _f_contiguous
        +bint _index_32_bits
        +_init(shape, dtype, memptr, strides, order)
        +_init_fast(shape, dtype, c_order)
        +astype(dtype, order, casting, subok, copy)
        +copy(order)
        +view(dtype, array_class)
        +reshape(shape, order)
    }
    
    class ndarray {
        <<cupy._core.core.pyx>>
        +__new__(cls, shape, dtype, memptr, strides, order)
        +__init__()
        +__array_finalize__(obj)
        +__cuda_array_interface__: dict
        +__dlpack__(stream, max_version, dl_device, copy)
        +__dlpack_device__(): tuple
        +view(dtype, type): ndarray
    }
    
    _ndarray_base <|-- ndarray : inherits
```

### `_ndarray_base` (Cython Extension Type)

The `_ndarray_base` class is a Cython `cdef class` that implements core array functionality with direct access to CUDA memory. It is declared in [cupy/_core/core.pxd:10-83]() and serves as the internal engine for all array operations.

**Key responsibilities:**
- Memory allocation and management via `MemoryPointer` [cupy/_core/core.pxd:22]().
- Shape and stride calculation using C++ vectors (`shape_t`, `strides_t`) [cupy/_core/core.pxd:14-15]().
- Contiguity tracking for optimization (`_c_contiguous`, `_f_contiguous`) [cupy/_core/core.pxd:18-19]().
- Core array operations like `reshape`, `transpose`, and `astype`.

This class cannot be directly instantiated by users; its `__init__` is designed to prevent accidental direct instantiation of the underlying extension [cupy/_core/core.pyx:181-185]().

### `ndarray` (Python Class)

The `ndarray` class is the public-facing Python class that inherits from `_ndarray_base`. It is defined in [cupy/_core/core.pyx:134-204]().

**Key responsibilities:**
- User-facing constructor with proper initialization via `__new__` [cupy/_core/core.pyx:172-179]().
- Support for NumPy's subclassing protocol via `__array_finalize__` [cupy/_core/core.pyx:187-188]().
- Implementation of modern interoperability protocols including `__cuda_array_interface__` and `__dlpack__` [cupy/_core/dlpack.pyx:119-154]().
- Python-level `view` method that matches the NumPy API signature [cupy/_core/core.pyx:195-203]().

Sources: [cupy/_core/core.pyx:134-204](), [cupy/_core/core.pxd:10-83](), [cupy/_core/dlpack.pyx:119-154]()

## Memory Structure

Each `cupy.ndarray` instance contains metadata that describes how to interpret the underlying GPU memory buffer.

**Array Memory and Code Entity Association**
```mermaid
graph TB
    subgraph "Array Metadata (_ndarray_base)"
        SH["_shape (shape_t)"]
        ST["_strides (strides_t)"]
        DT["dtype (numpy.dtype)"]
        SZ["size (Py_ssize_t)"]
        I32["_index_32_bits (bint)"]
    end
    
    subgraph "Memory Management (cupy.cuda.memory)"
        PTR["data (MemoryPointer)"]
        MEM["memory.Memory"]
    end

    PTR --> MEM
    SH -.-> SZ
    ST -.-> I32
    
    style PTR stroke-width:2px
    style MEM stroke-width:2px
```

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `_shape` | `shape_t` | C++ vector containing the length of each axis [cupy/_core/core.pxd:14](). |
| `_strides` | `strides_t` | C++ vector containing the byte-step for each axis [cupy/_core/core.pxd:15](). |
| `dtype` | `numpy.dtype` | Data type of the array elements [cupy/_core/core.pxd:21](). |
| `data` | `MemoryPointer` | Pointer to the head of the array content on GPU [cupy/_core/core.pxd:22](). |
| `size` | `Py_ssize_t` | Total number of elements (product of shape) [cupy/_core/core.pxd:13](). |
| `base` | `_ndarray_base` | The original array if this instance is a view [cupy/_core/core.pxd:25](). |
| `_index_32_bits` | `bint` | Flag indicating if 32-bit indexing is safe for this array [cupy/_core/core.pxd:20](). |

The `_index_32_bits` flag is an internal optimization that allows CuPy kernels to use 32-bit integer arithmetic for indexing when the total memory range is within `INT32_MAX` [cupy/_core/core.pyx:28]().

Sources: [cupy/_core/core.pxd:10-25](), [cupy/_core/core.pyx:28-55]()

## Array Initialization Process

Array initialization in CuPy sets up metadata and allocates GPU memory through the CuPy memory pool.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant U as User
    participant N as ndarray.__new__
    participant I as _ndarray_base._init
    participant M as cupy.cuda.memory

    U->>N: ndarray(shape, dtype, ...)
    N->>I: self._init(shape, dtype, ...)
    I->>I: Resolve dtype (get_dtype)
    I->>I: Compute strides/contiguity
    alt memptr is None
        I->>M: memory.alloc(size * itemsize)
        M-->>I: MemoryPointer
    else memptr provided
        I->>I: Use provided memptr
    end
    I-->>N: Metadata set
    N-->>U: cupy.ndarray instance
```

### Code Flow Detail
1. **`__new__`**: Entry point for instantiation. It calls `super().__new__` and then triggers `_init` [cupy/_core/core.pyx:172-179]().
2. **`_init`**: Handles the heavy lifting of setting `_shape`, `_strides`, and `dtype`. If no `memptr` is provided, it allocates device memory [cupy/_core/core.pyx:136-150]().
3. **Stride Calculation**: If `strides` are omitted, they are calculated based on the `order` ('C' or 'F') [cupy/_core/core.pyx:148-150]().

Sources: [cupy/_core/core.pyx:172-179](), [cupy/_core/core.pyx:134-167]()

## Data Type System

CuPy relies on NumPy's data type system but enforces GPU-compatible types. Standard types are imported directly from NumPy into the `cupy` namespace.

**Supported Types (Partial List):**
- **Integers**: `int8`, `int16`, `int32`, `int64` [cupy/__init__.py:116-119]().
- **Unsigned Integers**: `uint8`, `uint16`, `uint32`, `uint64` [cupy/__init__.py:130-133]().
- **Floating Point**: `float16` (half), `float32` (single), `float64` (double) [cupy/__init__.py:143-145]().
- **Complex**: `complex64`, `complex128` [cupy/__init__.py:159-160]().

CuPy does not support certain NumPy types like `object_`, `bytes_`, or `unicode_` on the GPU [cupy/__init__.py:171-175]().

Sources: [cupy/__init__.py:87-175]()

## Views vs Copies

The system distinguishes between operations that create a new memory buffer and those that merely provide a new way to look at existing memory.

- **Views**: Methods like `view()` [cupy/_core/core.pyx:195]() and basic slicing create a new `ndarray` object pointing to the same `MemoryPointer`. These instances have their `base` attribute set to the original array [cupy/_core/core.pxd:25]().
- **Copies**: The `copy()` function [cupy/_creation/from_data.py:130-161]() and `astype(copy=True)` [cupy/_creation/basic.py:191]() allocate new memory and perform a device-to-device copy.

Sources: [cupy/_core/core.pyx:195-203](), [cupy/_creation/from_data.py:130-161](), [cupy/_core/core.pxd:25]()

## Summary

The Core Array System provides the fundamental `cupy.ndarray` structure, mirroring NumPy's behavior while managing GPU-specific resources like device memory and CUDA streams. It serves as the bridge between high-level Python code and low-level CUDA kernels.

For further details, see:
- [Array Creation and Manipulation](#2.1)
- [Interoperability Protocols](#2.2)

---

