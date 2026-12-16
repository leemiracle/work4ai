# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cupy/__init__.py](cupy/__init__.py)
- [cupy/_creation/from_data.py](cupy/_creation/from_data.py)
- [cupy/_io/__init__.py](cupy/_io/__init__.py)
- [cupy/_io/npz.py](cupy/_io/npz.py)
- [cupy/_io/text.py](cupy/_io/text.py)
- [cupy/cuda/cupy_cufilt.c](cupy/cuda/cupy_cufilt.c)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/reference/array_api.rst](docs/source/reference/array_api.rst)
- [docs/source/reference/creation.rst](docs/source/reference/creation.rst)
- [docs/source/reference/dtype.rst](docs/source/reference/dtype.rst)
- [docs/source/reference/index.rst](docs/source/reference/index.rst)
- [docs/source/reference/misc.rst](docs/source/reference/misc.rst)
- [docs/source/reference/routines.rst](docs/source/reference/routines.rst)
- [docs/source/user_guide/basic.rst](docs/source/user_guide/basic.rst)
- [docs/source/user_guide/cuda_api.rst](docs/source/user_guide/cuda_api.rst)
- [docs/source/user_guide/difference.rst](docs/source/user_guide/difference.rst)
- [docs/source/user_guide/index.rst](docs/source/user_guide/index.rst)
- [docs/source/user_guide/kernel.rst](docs/source/user_guide/kernel.rst)
- [docs/source/user_guide/memory.rst](docs/source/user_guide/memory.rst)
- [docs/source/user_guide/performance.rst](docs/source/user_guide/performance.rst)
- [setup.py](setup.py)

</details>



This document provides a high-level overview of CuPy's architecture, explaining how the library enables GPU-accelerated array computing with a NumPy-compatible interface. It covers the major subsystems, their interactions, and the data flow from user code to GPU execution.

For detailed information about specific subsystems:
- Array data structures and manipulation: see **Core Array System** (Section 2)
- GPU-specific functionality and CUDA integration: see **GPU Acceleration and CUDA Integration** (Section 3)
- Mathematical operations and specialized algorithms: see **Mathematical Operations** (Section 4)
- Random number generation, sparse matrices, and other specialized features: see **Specialized Functionality** (Section 5)
- Build process, testing infrastructure, and CI/CD: see **Development and Testing** (Section 6)

## What is CuPy?

CuPy is a NumPy/SciPy-compatible array library for GPU-accelerated computing with Python. It acts as a drop-in replacement to run existing NumPy/SciPy code on NVIDIA CUDA or AMD ROCm platforms [docs/source/overview.rst:6-7]().

The library implements:
- **NumPy-compatible ndarray**: The `cupy.ndarray` class resides in GPU memory but supports semantics identical to `numpy.ndarray`, including indexing and broadcasting [docs/source/overview.rst:11-14]().
- **GPU memory management**: Efficient memory pooling and allocation strategies to avoid the overhead of frequent device allocations [docs/source/overview.rst:52-52]().
- **Kernel compilation and execution**: Automatic generation and caching of CUDA/HIP kernels from Python or C++ source [docs/source/overview.rst:40-45]().
- **Integration with GPU libraries**: Routines are backed by optimized libraries such as cuBLAS, cuFFT, cuSPARSE, cuSOLVER, cuRAND, Thrust, CUB, and cuTENSOR [docs/source/overview.rst:38-38]().
- **Zero-copy interoperability**: Support for standard protocols including `__cuda_array_interface__`, DLPack, and the Array API Standard [docs/source/overview.rst:56-57]().

**Sources**: [cupy/__init__.py:50-57](), [docs/source/overview.rst:6-57]()

## High-Level Architecture

CuPy is structured into several layers, ranging from high-level Python APIs to low-level Cython wrappers for GPU runtimes.

```mermaid
graph TB
    subgraph "User API Layer"
        API_array["cupy.ndarray<br/>cupy.array, cupy.zeros"]
        API_math["Mathematical Operations<br/>cupy.linalg, cupy.fft"]
        API_random["cupy.random<br/>Generator, RandomState"]
        API_scipy["cupyx.scipy<br/>signal, ndimage, sparse"]
    end
    
    subgraph "Core Array System"
        CORE_ndarray["ndarray class<br/>cupy._core.ndarray"]
        CORE_creation["Array Creation<br/>cupy._creation"]
        CORE_ufunc["ufunc engine<br/>cupy._core.ufunc"]
    end
    
    subgraph "Kernel Execution Layer"
        KERNEL_elem["ElementwiseKernel<br/>cupy.ElementwiseKernel"]
        KERNEL_reduction["ReductionKernel<br/>cupy.ReductionKernel"]
        KERNEL_jit["cupyx.jit<br/>JIT Transpiler"]
        KERNEL_compile["Compiler Pipeline<br/>cupy.cuda.compiler"]
    end
    
    subgraph "Memory Management"
        MEM_pool["MemoryPool<br/>cupy.cuda.MemoryPool"]
        MEM_ptr["MemoryPointer<br/>cupy.cuda.MemoryPointer"]
    end
    
    subgraph "Backend Strategy"
        BACK_cuda["CUDA Backend<br/>cupy_backends.cuda"]
        BACK_rocm["ROCm Backend<br/>cupy_backends.hip"]
    end
    
    API_array --> CORE_ndarray
    API_math --> KERNEL_elem
    API_math --> KERNEL_reduction
    API_random --> BACK_cuda
    API_scipy --> CORE_ndarray
    
    CORE_ndarray --> MEM_ptr
    
    KERNEL_elem --> KERNEL_compile
    KERNEL_reduction --> KERNEL_compile
    KERNEL_jit --> KERNEL_compile
    
    KERNEL_compile --> BACK_cuda
    KERNEL_compile --> BACK_rocm
    
    MEM_pool --> BACK_cuda
    MEM_ptr --> MEM_pool
```

**Sources**: [cupy/__init__.py:50-57](), [docs/source/overview.rst:40-60](), [setup.py:36-37]()

## Core Components

### Array System (`cupy.ndarray`)

The `cupy.ndarray` is the fundamental data structure. It mimics `numpy.ndarray` but resides in GPU memory. CuPy v14 targets compatibility with NumPy 2.0-2.3 and SciPy 1.14-1.16 [docs/source/install.rst:26-30]().

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Primary Class | `cupy.ndarray` | Implementation of the N-dimensional array [cupy/__init__.py:56-56](). |
| Creation | `cupy.array` | Creates an array on the current device, supporting asynchronous H2D copies [cupy/_creation/from_data.py:9-56](). |
| Buffer Conversion | `cupy.frombuffer` | Coerces host buffers to CuPy arrays via NumPy [cupy/_creation/from_data.py:164-173](). |
| Availability Check | `cupy.is_available` | Queries if the driver and at least one GPU device are usable [cupy/__init__.py:33-44](). |

**Sources**: [cupy/__init__.py:33-56](), [cupy/_creation/from_data.py:9-173](), [docs/source/install.rst:26-30]()

### GPU Execution and Backend Strategy

CuPy uses a dual-backend strategy to support both NVIDIA (CUDA) and AMD (ROCm) platforms. Under AMD ROCm environments, CuPy automatically translates CUDA API calls to ROCm HIP equivalents (e.g., hipBLAS, hipFFT), allowing the same Python code to run on both platforms [docs/source/overview.rst:59-60]().

**Kernel Authoring Frameworks**:
- **Kernel Templates**: `ElementwiseKernel` and `ReductionKernel` for high-level abstractions [docs/source/overview.rst:42-42]().
- **Raw Kernels**: `RawKernel` and `RawModule` for importing existing CUDA C/C++ code [docs/source/overview.rst:43-43]().
- **JIT Transpiler**: `cupyx.jit` for generating CUDA kernels from Python source [docs/source/overview.rst:44-44]().
- **Fusion**: Combining multiple operations into a single kernel launch to reduce overhead [docs/source/overview.rst:45-45]().

**Sources**: [docs/source/overview.rst:40-60]()

### Memory and Device Management

CuPy manages GPU resources through device contexts and streams.
- **Memory Pool**: A customizable allocator with a built-in pool to manage device memory efficiently [docs/source/overview.rst:52-52]().
- **Stream and Event**: All APIs support CUDA streams and the per-thread default stream (PTDS) for asynchronous execution [docs/source/overview.rst:51-51]().
- **Soft-linking**: The `cupy_backends` layer uses a soft-link mechanism to handle dynamic library loading and version compatibility [setup.py:36-36]().

**Sources**: [docs/source/overview.rst:51-52](), [setup.py:36-36]()

## Data Flow: Code to Kernel

The following diagram bridges user-level Python code to the internal execution flow and specific backend entities.

```mermaid
graph LR
    subgraph "Python API"
        USER["User Code<br/>cp.array([1,2])"]
        ARRAY_FN["cupy.array<br/>cupy/_creation/from_data.py"]
    end
    
    subgraph "Core Dispatch"
        CORE_ARRAY["_core.array<br/>cupy/_core (Cython)"]
        ALLOC["Memory Allocation<br/>cupy.cuda.memory"]
    end
    
    subgraph "Backend / Runtime"
        SOFTLINK["_softlink.pxd<br/>cupy_backends/cuda"]
        RUNTIME["CUDA/HIP Runtime<br/>cudaMalloc / hipMalloc"]
    end
    
    USER --> ARRAY_FN
    ARRAY_FN --> CORE_ARRAY
    CORE_ARRAY --> ALLOC
    ALLOC --> SOFTLINK
    SOFTLINK --> RUNTIME
```

**Sources**: [cupy/_creation/from_data.py:56-56](), [setup.py:36-36](), [docs/source/overview.rst:51-52]()

## Package Layout and Submodules

CuPy's distribution includes several key packages and third-party submodules:
- **`cupy`**: Main package containing NumPy-compatible routines and the core array class [cupy/__init__.py:1-57]().
- **`cupyx`**: Extensions and SciPy-compatible routines (e.g., `cupyx.scipy.ndimage`, `cupyx.distributed`) [docs/source/overview.rst:29-37]().
- **`cupy_backends`**: Thin Cython wrappers for CUDA and HIP runtime APIs [setup.py:36-36]().
- **Third-Party Integration**:
    - **CCCL / CUB**: High-performance primitives for reductions and scans [docs/source/overview.rst:38-38]().
    - **Thrust**: Used for high-level algorithms like sorting [setup.py:29-29]().
    - **DLPack**: Memory exchange protocol [docs/source/overview.rst:56-56]().
    - **cuTENSOR**: Accelerated tensor operations [cupy/__init__.py:14-14]().

**Sources**: [cupy/__init__.py:14-57](), [docs/source/overview.rst:29-57](), [setup.py:29-36]()

---

# Page: Core Array System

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

# Page: Array Creation and Manipulation

# Array Creation and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/__init__.py](cupy/__init__.py)
- [cupy/_core/_routines_indexing.pyx](cupy/_core/_routines_indexing.pyx)
- [cupy/_core/_routines_math.pyx](cupy/_core/_routines_math.pyx)
- [cupy/_core/_routines_sorting.pyx](cupy/_core/_routines_sorting.pyx)
- [cupy/_core/_routines_statistics.pyx](cupy/_core/_routines_statistics.pyx)
- [cupy/_core/numpy_allocator.pyx](cupy/_core/numpy_allocator.pyx)
- [cupy/_creation/from_data.py](cupy/_creation/from_data.py)
- [cupy/_creation/matrix.py](cupy/_creation/matrix.py)
- [cupy/_functional/__init__.py](cupy/_functional/__init__.py)
- [cupy/_functional/piecewise.py](cupy/_functional/piecewise.py)
- [cupy/_indexing/generate.py](cupy/_indexing/generate.py)
- [cupy/_indexing/insert.py](cupy/_indexing/insert.py)
- [cupy/_io/__init__.py](cupy/_io/__init__.py)
- [cupy/_io/npz.py](cupy/_io/npz.py)
- [cupy/_io/text.py](cupy/_io/text.py)
- [cupy/_manipulation/add_remove.py](cupy/_manipulation/add_remove.py)
- [cupy/_misc/memory_ranges.py](cupy/_misc/memory_ranges.py)
- [cupy/_statistics/meanvar.py](cupy/_statistics/meanvar.py)
- [cupy/_util.pyx](cupy/_util.pyx)
- [cupy/exceptions/__init__.py](cupy/exceptions/__init__.py)
- [cupy/lib/_shape_base.py](cupy/lib/_shape_base.py)
- [cupy/polynomial/__init__.py](cupy/polynomial/__init__.py)
- [cupy/polynomial/polynomial.py](cupy/polynomial/polynomial.py)
- [cupy/polynomial/polyutils.py](cupy/polynomial/polyutils.py)
- [cupy/testing/_array.py](cupy/testing/_array.py)
- [cupy/testing/_attr.py](cupy/testing/_attr.py)
- [cupy/testing/_hypothesis.py](cupy/testing/_hypothesis.py)
- [cupy/testing/_parameterized.py](cupy/testing/_parameterized.py)
- [cupyx/scipy/sparse/_sputils.py](cupyx/scipy/sparse/_sputils.py)
- [cupyx/scipy/sparse/linalg/_interface.py](cupyx/scipy/sparse/linalg/_interface.py)
- [docs/source/reference/binary.rst](docs/source/reference/binary.rst)
- [docs/source/reference/creation.rst](docs/source/reference/creation.rst)
- [docs/source/reference/environment.rst](docs/source/reference/environment.rst)
- [docs/source/reference/functional.rst](docs/source/reference/functional.rst)
- [docs/source/reference/indexing.rst](docs/source/reference/indexing.rst)
- [docs/source/reference/logic.rst](docs/source/reference/logic.rst)
- [tests/cupy_tests/core_tests/test_bfloat16.py](tests/cupy_tests/core_tests/test_bfloat16.py)
- [tests/cupy_tests/core_tests/test_internal.py](tests/cupy_tests/core_tests/test_internal.py)
- [tests/cupy_tests/core_tests/test_ndarray.py](tests/cupy_tests/core_tests/test_ndarray.py)
- [tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py](tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py)
- [tests/cupy_tests/core_tests/test_ndarray_cuda_array_interface.py](tests/cupy_tests/core_tests/test_ndarray_cuda_array_interface.py)
- [tests/cupy_tests/core_tests/test_ndarray_indexing.py](tests/cupy_tests/core_tests/test_ndarray_indexing.py)
- [tests/cupy_tests/core_tests/test_ndarray_scatter.py](tests/cupy_tests/core_tests/test_ndarray_scatter.py)
- [tests/cupy_tests/core_tests/test_reduction.py](tests/cupy_tests/core_tests/test_reduction.py)
- [tests/cupy_tests/creation_tests/test_from_data.py](tests/cupy_tests/creation_tests/test_from_data.py)
- [tests/cupy_tests/functional_tests/test_piecewise.py](tests/cupy_tests/functional_tests/test_piecewise.py)
- [tests/cupy_tests/indexing_tests/test_generate.py](tests/cupy_tests/indexing_tests/test_generate.py)
- [tests/cupy_tests/indexing_tests/test_indexing.py](tests/cupy_tests/indexing_tests/test_indexing.py)
- [tests/cupy_tests/indexing_tests/test_insert.py](tests/cupy_tests/indexing_tests/test_insert.py)
- [tests/cupy_tests/indexing_tests/test_iterate.py](tests/cupy_tests/indexing_tests/test_iterate.py)
- [tests/cupy_tests/lib_tests/test_shape_base.py](tests/cupy_tests/lib_tests/test_shape_base.py)
- [tests/cupy_tests/manipulation_tests/test_add_remove.py](tests/cupy_tests/manipulation_tests/test_add_remove.py)
- [tests/cupy_tests/manipulation_tests/test_basic.py](tests/cupy_tests/manipulation_tests/test_basic.py)
- [tests/cupy_tests/manipulation_tests/test_dims.py](tests/cupy_tests/manipulation_tests/test_dims.py)
- [tests/cupy_tests/manipulation_tests/test_join.py](tests/cupy_tests/manipulation_tests/test_join.py)
- [tests/cupy_tests/manipulation_tests/test_rearrange.py](tests/cupy_tests/manipulation_tests/test_rearrange.py)
- [tests/cupy_tests/manipulation_tests/test_shape.py](tests/cupy_tests/manipulation_tests/test_shape.py)
- [tests/cupy_tests/padding_tests/test_pad.py](tests/cupy_tests/padding_tests/test_pad.py)
- [tests/cupy_tests/polynomial_tests/test_polynomial.py](tests/cupy_tests/polynomial_tests/test_polynomial.py)
- [tests/cupy_tests/polynomial_tests/test_polyutils.py](tests/cupy_tests/polynomial_tests/test_polyutils.py)
- [tests/cupy_tests/statistics_tests/test_meanvar.py](tests/cupy_tests/statistics_tests/test_meanvar.py)
- [tests/cupy_tests/test_numpy_interop.py](tests/cupy_tests/test_numpy_interop.py)

</details>



This page documents CuPy's array creation and manipulation functionality, which forms the foundation for working with GPU-accelerated arrays. The functions described here allow you to create arrays from various sources and transform them through operations like reshaping, joining, and splitting.

## Overview

CuPy's array creation and manipulation functions closely mimic NumPy's API to provide a familiar interface while leveraging GPU acceleration. These functions are implemented across several submodules and exposed through the top-level `cupy` package.

```mermaid
flowchart TD
    subgraph "Array System"
        Creation["Array Creation"]
        Manipulation["Array Manipulation"]
    end

    Creation --> FromScratch["From Scratch\n(empty, zeros, ones, full)"]
    Creation --> FromData["From Existing Data\n(array, asarray, copy)"]
    Creation --> Ranges["Numerical Ranges\n(arange, linspace, logspace)"]
    Creation --> Matrices["Matrices\n(diag, tri, tril, triu)"]
    
    Manipulation --> Shape["Changing Shape\n(reshape, ravel)"]
    Manipulation --> Transpose["Transpose-like\n(transpose, swapaxes)"]
    Manipulation --> Dimensions["Changing Dimensions\n(atleast_Nd, expand_dims)"]
    Manipulation --> Join["Joining\n(concatenate, stack)"]
    Manipulation --> Split["Splitting\n(split, hsplit, vsplit)"]
    Manipulation --> Rearrange["Rearranging\n(flip, roll, rot90)"]
    Manipulation --> AddRemove["Adding/Removing\n(append, delete)"]

    style Creation stroke-dasharray: 5 5
    style Manipulation stroke-dasharray: 5 5
```

Sources: [cupy/__init__.py:181-232](), [cupy/_core/core.pyx:133-166]()

## Array Creation

### Creating Arrays from Scratch

CuPy provides several functions to create arrays with predefined values. These functions are defined in `cupy._creation.basic` and exposed via the top-level `cupy` namespace.

| Function | Description |
|----------|-------------|
| `empty(shape[, dtype, order])` | Create an array with uninitialized values [cupy/__init__.py:192]() |
| `zeros(shape[, dtype, order])` | Create an array filled with zeros [cupy/__init__.py:200]() |
| `ones(shape[, dtype, order])` | Create an array filled with ones [cupy/__init__.py:198]() |
| `full(shape, fill_value[, dtype])` | Create an array filled with a specific value [cupy/__init__.py:195]() |
| `eye(N[, M, k, dtype])` | Create a 2D array with ones on the diagonal [cupy/__init__.py:194]() |
| `identity(n[, dtype])` | Create a square identity matrix [cupy/__init__.py:197]() |

Similar functions with the `_like` suffix create arrays with the same shape and type as a reference array [cupy/__init__.py:193-201]().

### Creating Arrays from Existing Data

The `cupy.array` function is the primary entry point for constructing new `cupy.ndarray` objects from Python data structures, NumPy arrays, or other CuPy arrays [cupy/_core/core.pyx:133-178]().

```mermaid
flowchart TD
    Input["Input Object (list, numpy.ndarray, cupy.ndarray)"] --> arrayCall["cupy.array(obj, ...)"]
    arrayCall --> CopyCheck{"Copy required?"}
    CopyCheck -->|"Yes"| Alloc["Allocate GPU Memory"]
    Alloc --> Transfer["Transfer data to GPU"]
    Transfer --> Result["New cupy.ndarray"]
    
    CopyCheck -->|"No (View possible)"| View["Create View"]
    View --> Result
    
    subgraph "Implementation Entities"
        arrayCall["cupy.array"]
        Result["cupy._core.ndarray"]
    end
```

Key functions:

| Function | Description |
|----------|-------------|
| `array(obj[, dtype, copy, order, ...])` | Create an array from an arbitrary sequence-like object [cupy/__init__.py:204]() |
| `asarray(a[, dtype, order])` | Convert input to an array without copying if possible [cupy/__init__.py:206]() |
| `asanyarray(a[, dtype, order])` | Similar to `asarray` but preserves subclasses [cupy/__init__.py:205]() |
| `ascontiguousarray(a[, dtype])` | Return a C-contiguous array in memory [cupy/__init__.py:207]() |
| `copy(a[, order])` | Create a full copy of an array [cupy/__init__.py:203]() |

Sources: [cupy/_core/core.pyx:133-178](), [tests/cupy_tests/creation_tests/test_from_data.py:16-107]()

### Numerical Ranges

Functions to generate arrays with regularly spaced values are implemented in `cupy._creation.ranges` [cupy/__init__.py:210-216]().

| Function | Description |
|----------|-------------|
| `arange([start,] stop[, step, dtype])` | Values within a given interval [cupy/__init__.py:210]() |
| `linspace(start, stop[, num, endpoint, ...])` | Evenly spaced values over an interval [cupy/__init__.py:212]() |
| `logspace(start, stop[, num, endpoint, base, ...])` | Logarithmically spaced values [cupy/__init__.py:213]() |

The `arange` implementation handles various dtypes, and follows NumPy behavior regarding scalar inputs [tests/cupy_tests/creation_tests/test_from_data.py:50-52]().

## Array Manipulation

### Basic Operations and Memory Layout

The `cupy.ndarray` class supports both 'C' (row-major) and 'F' (column-major) memory orders [tests/cupy_tests/core_tests/test_ndarray.py:90-96](). Memory layout is critical for performance; `cupy.ascontiguousarray` ensures the data is in C-order [cupy/__init__.py:207]().

The `copyto` function is a fundamental primitive for moving data between arrays, supporting broadcasting and conditional masking via the `where` parameter [tests/cupy_tests/manipulation_tests/test_basic.py:19-102](). It also supports multi-GPU copies where peer-to-peer access is available [tests/cupy_tests/manipulation_tests/test_basic.py:168-174]().

### Changing Array Shape and Transposition

| Function | Description |
|----------|-------------|
| `reshape(a, newshape[, order])` | Reshape without changing data [cupy/_core/_routines_manipulation.pyx:73-93]() |
| `ravel(a[, order])` | Flatten an array [cupy/_core/_routines_manipulation.pyx:182-201]() |
| `transpose(a[, axes])` | Permute dimensions [cupy/_core/_routines_manipulation.pyx:96-105]() |
| `swapaxes(a, axis1, axis2)` | Interchange two axes [cupy/_core/_routines_manipulation.pyx:108-119]() |

The `reshape` operation tries to return a view. If the requested shape is incompatible with a no-copy reshape (due to strides), it may return a copy depending on the call context [cupy/_core/_routines_manipulation.pyx:60-71]().

### Joining and Splitting

Joining operations combine multiple arrays. CuPy implements these in `cupy._manipulation.join` and `cupy._core._routines_manipulation`.

| Function | Description |
|----------|-------------|
| `concatenate(tup[, axis, out])` | Join along an existing axis [tests/cupy_tests/manipulation_tests/test_join.py:43-55]() |
| `stack(arrays[, axis, out])` | Join along a new axis [tests/cupy_tests/manipulation_tests/test_join.py:12-22]() |
| `column_stack(tup)` | Stack 1D arrays as columns [tests/cupy_tests/manipulation_tests/test_join.py:17-21]() |

Splitting operations like `split`, `hsplit`, and `vsplit` divide an array into multiple sub-arrays [tests/cupy_tests/manipulation_tests/test_join.py:145-157]().

## Indexing and Slicing

CuPy supports basic indexing, advanced indexing (integer and boolean masks), and scatter operations.

### Advanced Indexing
Advanced indexing is triggered when the selection object is a non-tuple sequence, a `ndarray` (integer or bool), or a tuple with at least one sequence or `ndarray` [tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py:15-35]().

```mermaid
flowchart LR
    idx["Indexing Request\na[indices]"] --> TypeCheck{"Type of\nindices?"}
    TypeCheck -->|"Basic"| Slice["_view_getitem\n(Returns View)"]
    TypeCheck -->|"Advanced"| Adv["_getitem_multiple\n(Returns Copy)"]
    
    Adv --> Kernel["_routines_indexing.pyx\nKernels"]
    Kernel --> Result["Gathered Data Array"]

    subgraph "Core Logic"
        Slice
        Adv
    end
```

### Specialized Indexing Routines
| Function | Description |
|----------|-------------|
| `take(a, indices[, axis, out, mode])` | Extract elements along an axis [cupy/_core/_routines_indexing.pyx:144-154]() |
| `take_along_axis(a, indices, axis)` | Take values from input array at 1D indices [tests/cupy_tests/indexing_tests/test_indexing.py:55-64]() |
| `diagonal(a[, offset, axis1, axis2])` | Return specified diagonals [tests/cupy_tests/indexing_tests/test_indexing.py:111-131]() |
| `unravel_index(indices, shape)` | Convert flat indices to coordinate tuples [tests/cupy_tests/indexing_tests/test_generate.py:156-164]() |
| `put(a, indices, values[, mode])` | Replaces specified elements of an array with given values [cupy/_core/_routines_indexing.pyx:157-180]() |

Sources: [cupy/_core/_routines_indexing.pyx:27-56](), [tests/cupy_tests/indexing_tests/test_indexing.py:12-200](), [tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py:38-139]()

## NumPy 2.0 Compatibility Layer

CuPy maintains a compatibility layer for NumPy 2.0. This includes:
- Handling dtypes and constants borrowed from NumPy [cupy/__init__.py:63-160]().
- Providing aliases for constants that may be removed in NumPy 2.0 (e.g., `PINF`, `NAN`) [cupy/__init__.py:70-77]().
- Detecting the NumPy version at runtime to adjust behavior, such as for `indices` or `expand_dims` [tests/cupy_tests/indexing_tests/test_generate.py:32-37](), [tests/cupy_tests/manipulation_tests/test_dims.py:131-137]().

Sources: [cupy/__init__.py:63-160](), [cupy/_core/core.pyx:61]()

---

# Page: Interoperability Protocols

# Interoperability Protocols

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
- [cupy/cuda/graph.pxd](cupy/cuda/graph.pxd)
- [cupy/cuda/graph.pyx](cupy/cuda/graph.pyx)
- [cupy/cuda/stream.pyx](cupy/cuda/stream.pyx)
- [cupy_backends/cuda/libs/nvtx.pyx](cupy_backends/cuda/libs/nvtx.pyx)
- [cupy_backends/cuda/stream.pxd](cupy_backends/cuda/stream.pxd)
- [cupy_backends/cuda/stream.pyx](cupy_backends/cuda/stream.pyx)
- [cupy_backends/cupy_tx.h](cupy_backends/cupy_tx.h)
- [cupy_backends/stub/cupy_nvtx.h](cupy_backends/stub/cupy_nvtx.h)
- [docs/source/reference/creation.rst](docs/source/reference/creation.rst)
- [docs/source/upgrade.rst](docs/source/upgrade.rst)
- [docs/source/user_guide/interoperability.rst](docs/source/user_guide/interoperability.rst)
- [tests/cupy_tests/core_tests/test_dlpack.py](tests/cupy_tests/core_tests/test_dlpack.py)
- [tests/cupy_tests/core_tests/test_mdspan.py](tests/cupy_tests/core_tests/test_mdspan.py)
- [tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py](tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py)
- [tests/cupy_tests/cuda_tests/test_graph.py](tests/cupy_tests/cuda_tests/test_graph.py)
- [tests/cupy_tests/cuda_tests/test_stream.py](tests/cupy_tests/cuda_tests/test_stream.py)

</details>



## Purpose and Scope

This page documents CuPy's zero-copy data exchange protocols that enable seamless interoperability with other GPU array libraries such as PyTorch, Numba, JAX, and TensorFlow. These protocols allow efficient sharing of GPU memory without explicit copying, which is critical for performance in multi-framework workflows.

CuPy acts as both a producer and consumer of these protocols, allowing external arrays to be viewed as `cupy.ndarray` and vice versa. It also provides high-level dispatching mechanisms like `get_array_module` to write hardware-agnostic code.

---

## Supported Protocols Overview

CuPy implements several primary interoperability mechanisms for GPU data and a bridge for C++ kernel integration:

| Protocol | Purpose | Supported Libraries | File Reference |
|----------|---------|---------------------|----------------|
| `__cuda_array_interface__` | Zero-copy GPU array sharing (CUDA/ROCm) | PyTorch, Numba, JAX, CuPy | [cupy/_core/core.pyx:133-170]() |
| `DLPack` | Cross-framework tensor exchange | PyTorch, TensorFlow, JAX | [cupy/_core/dlpack.pyx:119-154]() |
| `__cupy_get_ndarray__` | CuPy-specific fast path | CuPy subclasses | [cupy/_core/core.pxd:130-142]() |
| `mdspan` bridge | C++ kernel integration | Custom CUDA/C++ kernels | [cupy/_core/core.pyx:82-86]() |
| `__array_ufunc__` | NumPy ufunc compatibility | NumPy | [docs/source/user_guide/interoperability.rst:10-21]() |

Sources: [cupy/_core/core.pyx:82-170](), [cupy/_core/dlpack.pyx:119-154](), [docs/source/user_guide/interoperability.rst:50-182]()

---

## CUDA Array Interface Protocol

### Protocol Specification

The CUDA Array Interface (`__cuda_array_interface__`) is the primary protocol for zero-copy GPU data sharing. CuPy exports this interface from all `cupy.ndarray` objects and can consume it from external objects via `cupy.asarray` [cupy/_creation/from_data.py:59-71]().

**Diagram: CUDA Array Interface Structure**

```mermaid
graph TB
    subgraph "CuPy_Array_Export"
        A["cupy.ndarray<br/>.__cuda_array_interface__"]
        A --> B["dict_with_keys"]
    end
    
    subgraph "Required_Fields_v3"
        B --> C["'version': 3"]
        B --> D["'shape': tuple"]
        B --> E["'typestr': str<br/>e.g. '<f8'"]
        B --> F["'data': (ptr, readonly)<br/>GPU_memory_pointer"]
    end
    
    subgraph "Optional_Fields_v3"
        B --> G["'descr': list<br/>NumPy_dtype_descriptor"]
        B --> H["'strides': None_or_tuple<br/>None_if_C-contiguous"]
        B --> I["'stream': int<br/>CUDA_stream_pointer"]
    end
    
    subgraph "Consumer_Logic"
        J["cupy.asarray(obj)"]
        J --> K["_convert_object_with_cuda_array_interface"]
        K --> L["cupy.ndarray(view)"]
    end
    
    F --> K
```

Sources: [docs/source/user_guide/interoperability.rst:50-52](), [cupy/_core/core.pxd:117-118](), [cupy/_creation/from_data.py:59-71]()

### Stream Synchronization

The protocol includes the `stream` field to ensure proper synchronization in multi-stream workflows. CuPy uses environment variables like `CUPY_CUDA_ARRAY_INTERFACE_SYNC` to control whether to synchronize on the current stream during exchange [docs/source/user_guide/interoperability.rst:95-96]().

**Stream field semantics in CuPy:**

| Stream Value | Meaning | CuPy Implementation |
|--------------|---------|---------------------|
| `None` | Legacy/unspecified | Uses current default stream |
| `1` | Legacy default stream | `cuda.Stream.null` [cupy/cuda/stream.pyx:75]() |
| `2` | Per-thread default stream (PTDS) | `cuda.Stream.ptds` [cupy/cuda/stream.pyx:75]() |
| Pointer (int) | Specific stream handle | `backends_stream.set_current_stream_ptr` [cupy/cuda/stream.pyx:61]() |

Sources: [cupy/cuda/stream.pyx:56-75](), [docs/source/user_guide/interoperability.rst:95-96]()

---

## DLPack Protocol

DLPack is a cross-framework protocol for zero-copy tensor exchange. CuPy implements both the versioned (`DLManagedTensorVersioned`) and unversioned structures [cupy/_core/dlpack.pyx:35-38]().

**Diagram: DLPack Code Entity Flow**

```mermaid
graph LR
    subgraph "CuPy_Export_Logic"
        A["cupy.ndarray"]
        A --> B["ndarray.toDlpack()"]
        B --> C["_toDlpack<br/>(cupy/_core/dlpack.pyx)"]
        C --> D["DLManagedTensorVersioned<br/>or DLManagedTensor"]
    end
    
    subgraph "Transfer_Object"
        D --> E["PyCapsule<br/>'dltensor'"]
    end
    
    subgraph "CuPy_Import_Logic"
        E --> F["cupy.fromDlpack"]
        F --> G["_from_dlpack<br/>(cupy/_core/dlpack.pyx)"]
        G --> H["cupy.ndarray<br/>(Zero-copy_view)"]
    end
```

### Exporting and Memory Management
When exporting via `toDlpack`, CuPy allocates a `DLManagedTensor` and provides a deleter function `pycapsule_deleter` that handles memory cleanup once the consuming framework is done with the capsule.

**Key Components:**
- `IMPL_VER_MAJOR` / `IMPL_VER_MINOR`: Current DLPack version supported (1.0) [cupy/_core/dlpack.pyx:37-38]().
- `pycapsule_deleter`: C-level callback for PyCapsule destruction that ensures `Py_DECREF` on the managing array [cupy/_core/dlpack.pyx:41-57]().
- `get_dlpack_device`: Detects if memory is standard CUDA or Managed (Unified Memory) [cupy/_core/dlpack.pyx:98-114]().

Sources: [cupy/_core/dlpack.pyx:41-73](), [cupy/_core/dlpack.pyx:157-194](), [tests/cupy_tests/core_tests/test_dlpack.py:47-58]()

---

## Array Dispatch and Metadata

### get_array_module
CuPy provides `get_array_module` to enable writing code that works with both NumPy and CuPy. It checks the type of input arrays and returns the corresponding module (`numpy` or `cupy`).

**Dispatching Example:**
The `ndarray` class implements `__array_ufunc__` and `__array_function__` (NEP 13/18) to allow NumPy functions to operate on CuPy arrays [docs/source/user_guide/interoperability.rst:10-25]().

Sources: [cupy/_core/core.pyx:108-119](), [docs/source/user_guide/interoperability.rst:10-25]()

### mdspan C++ Bridge
For deep integration with custom CUDA kernels, CuPy supports metadata for `mdspan` integration. This allows passing CuPy arrays to C++ functions expecting a `std::experimental::mdspan`-like structure.

**Internal State:**
CuPy maintains `_MDSPAN_SUPPORTED_INDEX_TYPES` and `_MDSPAN_INDEX_TYPE_TO_ITEMSIZE` to facilitate the translation between Python array shapes/strides and C++ mdspan descriptors [cupy/_core/core.pyx:82-86]().

Sources: [cupy/_core/core.pyx:81-86](), [tests/cupy_tests/core_tests/test_mdspan.py]()

---

## Data Flow: From Host to Protocol

**Diagram: Data Import and Protocol Selection**

```mermaid
graph TD
    A["Input_Object"] --> B{"Is_CuPy_ndarray?"}
    B -- "Yes" --> C["Return_Input"]
    B -- "No" --> D{"Has_cupy_get_ndarray?"}
    D -- "Yes" --> E["Call_Protocol_Method"]
    D -- "No" --> F{"Has_cuda_array_interface?"}
    F -- "Yes" --> G["_convert_object_with_cuda_array_interface"]
    F -- "No" --> H{"Has_dlpack?"}
    H -- "Yes" --> I["cupy.from_dlpack"]
    H -- "No" --> J["NumPy_Conversion<br/>(Copy_to_Device)"]
    
    G --> K["cupy.ndarray.__new__"]
    E --> K
    I --> K
    J --> K
```

Sources: [cupy/_core/core.pyx:171-188](), [cupy/_core/core.pxd:125-150](), [docs/source/user_guide/interoperability.rst:168-182]()

### Conversion Utilities
- `asnumpy`: Copies GPU data to a host NumPy array, often used to bridge to CPU-only libraries [docs/source/user_guide/interoperability.rst:223]().
- `cupy.asarray`: The universal entry point for protocol-based zero-copy conversion. It handles both `__cuda_array_interface__` and `__cupy_get_ndarray__` [cupy/_creation/from_data.py:59-94]().
- `frombuffer`: Coerces host buffers to CuPy arrays via NumPy [cupy/_creation/from_data.py:164-173]().

Sources: [cupy/_creation/from_data.py:59-173](), [docs/source/user_guide/interoperability.rst:76-87]()

---

## Performance and Synchronization

1. **Zero-Copy**: Both `__cuda_array_interface__` and `DLPack` (when on the same device) are zero-copy, meaning they only exchange metadata and pointers [docs/source/user_guide/interoperability.rst:132]().
2. **Managed Memory Support**: CuPy detects managed memory via `pointerGetAttributes` during DLPack export, setting `device_type` to `kDLCUDAManaged` [cupy/_core/dlpack.pyx:105-110]().
3. **Blocking vs Async**: Array creation from host data via `cupy.array` or `cupy.asarray` supports a `blocking` parameter. If `False` (default), host-to-device copies run asynchronously on the current stream [cupy/_creation/from_data.py:35-40]().

Sources: [cupy/_core/dlpack.pyx:102-114](), [cupy/_creation/from_data.py:35-40](), [docs/source/user_guide/interoperability.rst:132-135]()

---

# Page: GPU Acceleration and CUDA Integration

# GPU Acceleration and CUDA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/cuda/__init__.py](cupy/cuda/__init__.py)
- [cupy/cuda/function.pxd](cupy/cuda/function.pxd)
- [cupy/cuda/function.pyx](cupy/cuda/function.pyx)
- [cupy/cuda/texture.pxd](cupy/cuda/texture.pxd)
- [cupy/cuda/texture.pyx](cupy/cuda/texture.pyx)
- [cupy_backends/cuda/api/_driver_extern.pxi](cupy_backends/cuda/api/_driver_extern.pxi)
- [cupy_backends/cuda/api/_runtime_enum.pxd](cupy_backends/cuda/api/_runtime_enum.pxd)
- [cupy_backends/cuda/api/_runtime_extern.pxi](cupy_backends/cuda/api/_runtime_extern.pxi)
- [cupy_backends/cuda/api/_runtime_typedef.pxi](cupy_backends/cuda/api/_runtime_typedef.pxi)
- [cupy_backends/cuda/api/driver.pxd](cupy_backends/cuda/api/driver.pxd)
- [cupy_backends/cuda/api/driver.pyx](cupy_backends/cuda/api/driver.pyx)
- [cupy_backends/cuda/api/runtime.pxd](cupy_backends/cuda/api/runtime.pxd)
- [cupy_backends/cuda/api/runtime.pyx](cupy_backends/cuda/api/runtime.pyx)
- [docs/source/reference/_deprecated.rst](docs/source/reference/_deprecated.rst)
- [docs/source/reference/cuda.rst](docs/source/reference/cuda.rst)
- [tests/cupy_tests/cuda_tests/test_driver.py](tests/cupy_tests/cuda_tests/test_driver.py)
- [tests/cupy_tests/cuda_tests/test_runtime.py](tests/cupy_tests/cuda_tests/test_runtime.py)
- [tests/cupy_tests/cuda_tests/test_texture.py](tests/cupy_tests/cuda_tests/test_texture.py)

</details>



This page provides a high-level overview of CuPy's low-level integration with the NVIDIA CUDA and AMD ROCm platforms. CuPy leverages these technologies to provide a NumPy-compatible API that executes on GPUs with high performance.

## Architecture and Backend Strategy

CuPy utilizes a dual-backend strategy, supporting both NVIDIA CUDA and AMD ROCm (via HIP). The core of this integration lies in the `cupy_backends` layer, which provides thin Cython wrappers around the respective runtime and library APIs. The library is designed to be hardware-agnostic where possible, abstracting platform differences through header files like `cupy_backend.h` [cupy/cuda/function.pyx:23-24]() and `cupy_backend_runtime.h` [cupy_backends/cuda/api/runtime.pyx:83-84]().

### Bridge between Python and Native APIs

```mermaid
graph TD
    subgraph "Python Layer (cupy.*)"
        User["User Code"] --> NDArray["ndarray (core.core)"]
        NDArray --> CUDA_Mod["cupy.cuda (Device, Stream, Memory)"]
    end

    subgraph "Backend Wrapper Layer (cupy_backends.cuda.api)"
        CUDA_Mod --> Runtime["runtime.pyx (cudaRuntime API)"]
        CUDA_Mod --> Driver["driver.pyx (cudaDriver API)"]
        NDArray --> Function["function.pyx (Module/Function management)"]
    end

    subgraph "Hardware Native Layer"
        Runtime --> NV_RT["CUDART (NVIDIA)"]
        Runtime --> HIP_RT["HIP Runtime (AMD)"]
        Driver --> NV_DRV["CUDA Driver"]
        Function --> NVRTC["NVRTC / JIT Linker"]
    end

    style User stroke-width:2px
    style Runtime stroke-dasharray: 5 5
```

Sources: [cupy/cuda/__init__.py:1-25](), [cupy_backends/cuda/api/runtime.pyx:1-11](), [cupy_backends/cuda/api/driver.pyx:1-13](), [cupy/cuda/function.pyx:14-19]()

## Subsystem Overviews

### Memory Management
CuPy implements a sophisticated memory management system to mitigate the overhead of frequent GPU memory allocations. It features an LRU-based memory pool and supports various memory types including standard device memory, unified (managed) memory, and pinned host memory.
*   **Key Entities**: `MemoryPool` [cupy/cuda/__init__.py:140](), `MemoryPointer` [cupy/cuda/__init__.py:139](), `ManagedMemory` [cupy/cuda/__init__.py:136](), `PinnedMemoryPool` [cupy/cuda/__init__.py:151]().
*   **For details, see [Memory Management](#3.1)**.

Sources: [cupy/cuda/__init__.py:132-152](), [cupy_backends/cuda/api/runtime.pxd:201-218](), [docs/source/reference/cuda.rst:16-44]()

### Device Management
Device management handles the selection of GPUs, context management, and stream-based asynchronous execution. It also provides support for CUDA Graphs to capture and replay sequences of operations.
*   **Key Entities**: `Device` [cupy/cuda/__init__.py:127](), `Stream` [cupy/cuda/__init__.py:156](), `Event` [cupy/cuda/__init__.py:153](), `Graph` [cupy/cuda/__init__.py:158]().
*   **For details, see [Device Management](#3.2)**.

Sources: [cupy/cuda/__init__.py:127-129](), [cupy/cuda/__init__.py:153-158](), [cupy_backends/cuda/api/runtime.pyx:191-206](), [docs/source/reference/cuda.rst:4-14]()

### Kernel Compilation and Execution
CuPy provides multiple ways to compile and execute GPU kernels. It supports Just-In-Time (JIT) compilation via NVRTC (for CUDA) and HIPRTC (for ROCm), as well as offline compilation via NVCC. The `Module` class [cupy/cuda/function.pyx:20-21]() handles loading CUBIN or PTX data, while `Function` [cupy/cuda/function.pyx:9-10]() represents an executable kernel.
*   **Key Entities**: `compiler` [cupy/cuda/__init__.py:13](), `Function` [cupy/cuda/function.pxd:9](), `Module` [cupy/cuda/function.pxd:20](), `LinkState` [cupy/cuda/function.pxd:34]().
*   **For details, see [Kernel Compilation and Execution](#3.3)**.

Sources: [cupy/cuda/__init__.py:13-15](), [cupy/cuda/function.pyx:210-240](), [cupy_backends/cuda/api/driver.pyx:210-245]()

### Texture and Surface Memory
For specialized spatial access patterns, CuPy wraps CUDA's texture and surface memory APIs. This is particularly useful for hardware-accelerated interpolation in image processing.
*   **Key Entities**: `CUDAarray` [cupy/cuda/texture.pyx:24](), `TextureObject` [cupy/cuda/texture.pyx:37](), `SurfaceObject` [cupy/cuda/texture.pyx:44](), `ResourceDescriptor` [cupy/cuda/texture.pyx:75]().
*   **For details, see [Texture and Surface Memory](#3.4)**.

Sources: [cupy/cuda/texture.pyx:25-150](), [cupy/cuda/texture.pxd:1-48](), [docs/source/reference/cuda.rst:83-95]()

### CUB and cuTENSOR Integration
CuPy integrates NVIDIA’s CUB library (via the CCCL submodule) for high-performance collective primitives like reductions and scans. It also integrates cuTENSOR for optimized tensor contractions. These are exposed via dynamic loading of library backends.
*   **Key Entities**: `cupy.cuda.cub` [cupy/cuda/__init__.py:38](), `cupy.cuda.cutensor` (loaded via `__getattr__` [cupy/cuda/__init__.py:52]()).
*   **For details, see [CUB and cuTENSOR Library Integration](#3.5)**.

Sources: [cupy/cuda/__init__.py:38](), [cupy/cuda/__init__.py:52-85]()

### JIT Kernel Authoring
The `cupyx.jit` module allows users to write custom CUDA kernels directly in Python. The transpiler converts Python source code into CUDA C++ at runtime, providing access to low-level intrinsics like warp shuffles and shared memory.
*   **Key Entities**: `@cupyx.jit.rawkernel`, `threadIdx`, `shared_memory`.
*   **For details, see [JIT Kernel Authoring](#3.6)**.

Sources: [cupy/cuda/__init__.py:69-75]()

## Library Loading and Soft-linking

To maintain portability and handle different toolkit versions, CuPy uses a soft-link mechanism. This allows the backend to dynamically load shared libraries (like `libcufft.so` or `libnvrtc.so`) and resolve function pointers at runtime without hard dependencies at compile time.

```mermaid
sequenceDiagram
    participant App as CuPy Application
    participant RT as runtime.pyx
    participant SL as _runtime_softlink.pxi
    participant Lib as libnvidia-ml.so / libcudart.so

    App->>RT: get_local_runtime_version()
    RT->>SL: DYN_cudaRuntimeGetVersion()
    Note over SL: Resolves symbol via<br/>dynamic library loader
    SL->>Lib: dlsym("cudaRuntimeGetVersion")
    Lib-->>SL: symbol_ptr
    SL-->>RT: version_int
    RT-->>App: version
```

Sources: [cupy_backends/cuda/api/runtime.pyx:74](), [cupy_backends/cuda/api/runtime.pyx:179-184](), [cupy/cuda/__init__.py:76-85]()

## Summary of CUDA/HIP Runtime Mapping

CuPy maps standard CUDA Runtime API calls to its own internal functions, maintaining a 1:1 relationship with slightly modified naming conventions (e.g., removing the `cuda` prefix).

| Feature | CUDA Runtime API | CuPy Backend (runtime.pyx) |
| :--- | :--- | :--- |
| **Error Handling** | `cudaGetLastError` | `check_status` [cupy_backends/cuda/api/runtime.pyx:142-147]() |
| **Device Selection** | `cudaSetDevice` | `setDevice` [cupy_backends/cuda/api/runtime.pxd:188]() |
| **Memory Alloc** | `cudaMalloc` | `malloc` [cupy_backends/cuda/api/runtime.pxd:204]() |
| **Stream Create** | `cudaStreamCreate` | `streamCreate` [docs/source/reference/cuda.rst:195]() |
| **Module Load** | `cuModuleLoad` | `moduleLoad` [cupy_backends/cuda/api/driver.pyx:210]() |
| **Texture Creation**| `cudaCreateTextureObject`| `TextureObject` [cupy/cuda/texture.pyx:37]() |

Sources: [cupy_backends/cuda/api/runtime.pyx:1-206](), [cupy_backends/cuda/api/driver.pyx:1-237](), [cupy/cuda/texture.pyx:1-150]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pretest.yml](.github/workflows/pretest.yml)
- [cupy/_core/_memory_range.pxd](cupy/_core/_memory_range.pxd)
- [cupy/_core/_memory_range.pyx](cupy/_core/_memory_range.pyx)
- [cupy/_core/_routines_manipulation.pyx](cupy/_core/_routines_manipulation.pyx)
- [cupy/_core/internal.pxd](cupy/_core/internal.pxd)
- [cupy/_core/internal.pyx](cupy/_core/internal.pyx)
- [cupy/_manipulation/tiling.py](cupy/_manipulation/tiling.py)
- [cupy/cuda/memory.pxd](cupy/cuda/memory.pxd)
- [cupy/cuda/memory.pyx](cupy/cuda/memory.pyx)
- [cupy/cuda/memory_hook.pxd](cupy/cuda/memory_hook.pxd)
- [cupy/cuda/memory_hook.pyx](cupy/cuda/memory_hook.pyx)
- [cupy/cuda/memory_hooks/__init__.py](cupy/cuda/memory_hooks/__init__.py)
- [cupy/cuda/memory_hooks/debug_print.py](cupy/cuda/memory_hooks/debug_print.py)
- [cupy/cuda/memory_hooks/line_profile.py](cupy/cuda/memory_hooks/line_profile.py)
- [cupy/cuda/pinned_memory.pxd](cupy/cuda/pinned_memory.pxd)
- [cupy/cuda/pinned_memory.pyx](cupy/cuda/pinned_memory.pyx)
- [cupy/cuda/stream.pxd](cupy/cuda/stream.pxd)
- [cupy/fft/_cache.pyx](cupy/fft/_cache.pyx)
- [tests/cupy_tests/core_tests/test_multithreading.py](tests/cupy_tests/core_tests/test_multithreading.py)
- [tests/cupy_tests/cuda_tests/memory_hooks_tests/test_debug_print.py](tests/cupy_tests/cuda_tests/memory_hooks_tests/test_debug_print.py)
- [tests/cupy_tests/cuda_tests/memory_hooks_tests/test_line_profile.py](tests/cupy_tests/cuda_tests/memory_hooks_tests/test_line_profile.py)
- [tests/cupy_tests/cuda_tests/test_compiler.py](tests/cupy_tests/cuda_tests/test_compiler.py)
- [tests/cupy_tests/cuda_tests/test_memory.py](tests/cupy_tests/cuda_tests/test_memory.py)
- [tests/cupy_tests/cuda_tests/test_memory_hook.py](tests/cupy_tests/cuda_tests/test_memory_hook.py)
- [tests/cupy_tests/cuda_tests/test_pinned_memory.py](tests/cupy_tests/cuda_tests/test_pinned_memory.py)
- [tests/cupy_tests/manipulation_tests/test_tiling.py](tests/cupy_tests/manipulation_tests/test_tiling.py)
- [tests/cupy_tests/misc_tests/test_memory_ranges.py](tests/cupy_tests/misc_tests/test_memory_ranges.py)
- [tests/example_tests/example_test.py](tests/example_tests/example_test.py)
- [tests/example_tests/test_finance.py](tests/example_tests/test_finance.py)
- [tests/example_tests/test_gemm.py](tests/example_tests/test_gemm.py)
- [tests/example_tests/test_gmm.py](tests/example_tests/test_gmm.py)
- [tests/example_tests/test_kmeans.py](tests/example_tests/test_kmeans.py)

</details>



This document details CuPy's memory management system, which provides efficient GPU memory allocation, pooling, and transfer capabilities. Memory management in CuPy is designed to minimize allocation overhead and optimize GPU memory usage for high-performance scientific computing.

For information about kernel compilation and execution, see page 3.3. For device context management, see page 3.2.

## 1. Memory Architecture Overview

CuPy implements a comprehensive memory management system that provides multiple memory types and allocation strategies. The system is implemented primarily in [cupy/cuda/memory.pyx]() and [cupy/cuda/pinned_memory.pyx](), with core abstractions including `BaseMemory`, `MemoryPointer`, and memory pool classes.

### Memory Class Hierarchy

```mermaid
classDiagram
    class BaseMemory {
        +intptr_t ptr
        +size_t size
        +int device_id
        +__int__()
        +device property
    }
    
    class Memory {
        +__init__(size_t size)
        +__dealloc__()
    }
    
    class MemoryAsync {
        +object stream_ref
        +__init__(size_t size, stream)
        +__dealloc__()
    }
    
    class ManagedMemory {
        +__init__(size_t size)
        +prefetch(stream, device_id)
        +advise(int advise, Device dev)
        +__dealloc__()
    }
    
    class SystemMemory {
        +object _owner
        +__init__(size_t size)
        +from_external(ptr, size, owner)
        +prefetch(stream, device_id)
        +advise(int advise, Device dev)
        +__dealloc__()
    }
    
    class UnownedMemory {
        +object _owner
        +__init__(intptr_t ptr, size_t size, object owner, int device_id)
    }
    
    class PooledMemory {
        +object pool
        +str identity
        +free()
        +__dealloc__()
    }
    
    class PinnedMemory {
        +size_t size
        +intptr_t ptr
        +__init__(size_t size, unsigned int flags)
        +__del__()
    }
    
    BaseMemory <|-- Memory
    BaseMemory <|-- MemoryAsync
    BaseMemory <|-- ManagedMemory
    BaseMemory <|-- SystemMemory
    BaseMemory <|-- UnownedMemory
    BaseMemory <|-- PooledMemory
    
    class MemoryPointer {
        +intptr_t ptr
        +BaseMemory mem
        +int device_id
        +copy_from_device(MemoryPointer src, size_t size)
        +copy_from_device_async(src, size, stream)
        +copy_from_host(mem, size_t size)
        +copy_from_host_async(mem, size, stream)
        +copy_from(mem, size_t size)
        +copy_from_async(mem, size, stream)
        +copy_to_host(mem, size_t size)
        +copy_to_host_async(mem, size, stream)
        +memset(int value, size_t size)
        +memset_async(value, size, stream)
    }
    
    class PinnedMemoryPointer {
        +object mem
        +intptr_t ptr
        +size_t size()
    }
    
    BaseMemory --o MemoryPointer : wraps
    PinnedMemory --o PinnedMemoryPointer : wraps
```

Sources: [cupy/cuda/memory.pyx:85-102](), [cupy/cuda/memory.pyx:105-125](), [cupy/cuda/memory.pyx:146-179](), [cupy/cuda/memory.pyx:181-220](), [cupy/cuda/memory.pyx:222-271](), [cupy/cuda/memory.pyx:275-355](), [cupy/cuda/memory.pxd:11-50](), [cupy/cuda/pinned_memory.pyx:15-41](), [cupy/cuda/pinned_memory.pyx:43-118]().

## 2. Memory Types

CuPy provides several memory types to address different use cases:

### 2.1 Device Memory

Standard CUDA device memory is the most commonly used memory type in CuPy.

- **Memory**: Basic CUDA device memory allocation with the `runtime.malloc` interface [cupy/cuda/memory.pyx:105-125](). This is the default memory type used by CuPy arrays.
- **MemoryAsync**: Stream-ordered memory allocation introduced in CUDA 11.2, allowing more efficient memory allocation tied to a specific CUDA stream via `runtime.mallocAsync` [cupy/cuda/memory.pyx:146-179]().

### 2.2 Unified Memory

Unified memory enables seamless access from both CPU and GPU.

- **ManagedMemory**: Uses CUDA Unified Memory through `runtime.mallocManaged` to provide memory that is accessible by both CPU and GPU [cupy/cuda/memory.pyx:222-271](). This enables oversubscription of GPU memory for GPUs that support it.

```mermaid
flowchart LR
    subgraph "Host"
        CPU["CPU"]
    end
    subgraph "Device"
        GPU["GPU"]
    end
    
    CPU <-->|"Direct Access"| UM["Unified Memory\n(ManagedMemory)"]
    GPU <-->|"Direct Access"| UM
```

Sources: [cupy/cuda/memory.pyx:222-271]().

### 2.3 Special Memory Types

CuPy also provides specialized memory types for specific use cases:

- **SystemMemory**: For systems with Heterogeneous Memory Management (HMM) or Address Translation Services (ATS) that allow system-allocated memory to be accessible by both CPU and GPU [cupy/cuda/memory.pyx:275-355]().
- **UnownedMemory**: Wraps externally allocated memory that isn't owned by CuPy, allowing CuPy arrays to reference external data without copying [cupy/cuda/memory.pyx:181-220]().
- **PinnedMemory**: Non-pageable (pinned) host memory allocated with `runtime.hostAlloc`, which enables faster host-device data transfers [cupy/cuda/pinned_memory.pyx:15-41]().

### 2.4 Memory Pointer Classes

Memory pointer classes provide an interface to work with allocated memory:

- **MemoryPointer**: A wrapper around device memory with methods for memory operations like copying and setting values [cupy/cuda/memory.pxd:29-50]().
- **PinnedMemoryPointer**: A wrapper around pinned host memory with similar functionality [cupy/cuda/pinned_memory.pyx:43-118]().

Sources: [cupy/cuda/memory.pyx:434-741](), [cupy/cuda/memory.pxd:29-50](), [cupy/cuda/pinned_memory.pyx:43-118]().

## 3. Memory Allocation System

### 3.1 Allocator Functions

CuPy provides several allocator functions for different memory types:

| Allocator Function | Memory Type | Description |
|-------------------|-------------|-------------|
| `_malloc` | Regular device memory | Default allocator using `runtime.malloc` [cupy/cuda/memory.pyx:743-747]() |
| `malloc_async` | Stream-ordered memory | Uses CUDA's Stream Ordered Memory Allocator (CUDA 11.2+) [cupy/cuda/memory.pyx:754-762]() |
| `malloc_managed` | Unified memory | Allocates memory accessible from both CPU and GPU [cupy/cuda/memory.pyx:810-815]() |
| `malloc_system` | System memory | For HMM/ATS enabled systems [cupy/cuda/memory.pyx:825-831]() |
| `alloc_pinned_memory` | Pinned host memory | Allocates non-pageable memory on the host [cupy/cuda/pinned_memory.pyx:180-194]() |

The current memory allocator can be set with `set_allocator()` and retrieved with `get_allocator()` [cupy/cuda/memory.pyx:868-915]().

### 3.2 Memory Allocation Process

The allocation process uses a hierarchical allocator system with thread-local and global contexts. The function `alloc()` calls `get_allocator()` to retrieve the current allocator.

**Allocator Resolution Flow**

```mermaid
flowchart TD
    start["cupy.ndarray creation"] --> alloc["alloc(size)"]
    alloc --> get_alloc["get_allocator()"]
    get_alloc --> check_tl["Check _thread_local.allocator"]
    check_tl -->|"Not None"| use_thread["Return thread-local allocator"]
    check_tl -->|"None"| use_global["Return _current_allocator"]
    
    use_thread --> invoke["Invoke allocator(size)"]
    use_global --> invoke
    
    invoke --> pool_check{"Is allocator\na pool?"}
    pool_check -->|"Yes"| pool["MemoryPool.malloc(size)"]
    pool_check -->|"No"| direct["Direct malloc\n_malloc() or malloc_async()"]
    
    pool --> get_device["device.get_device_id()"]
    get_device --> get_pool["_pools[device_id]"]
    get_pool --> sdmp["SingleDeviceMemoryPool"]
    
    sdmp --> round["_round_size(size)"]
    round --> stream["_get_stream_identifier()"]
    stream --> arena["_Arena lookup"]
    
    arena --> avail{"Free chunk\navailable?"}
    avail -->|"Yes"| reuse["Pop chunk from bin"]
    avail -->|"No"| new_alloc["Allocate via\nself._allocator"]
    
    reuse --> pooled["Create PooledMemory"]
    new_alloc --> pooled
    direct --> memptr["MemoryPointer(Memory, 0)"]
    
    pooled --> memptr2["MemoryPointer(PooledMemory, 0)"]
    memptr --> ndarray["Create ndarray"]
    memptr2 --> ndarray
```

Sources: [cupy/cuda/memory.pyx:868-880](), [cupy/cuda/memory.pyx:903-916](), [cupy/cuda/memory.pyx:838-850](), [cupy/cuda/memory.pyx:745-747](), [cupy/cuda/memory.pyx:1161-1266]().

## 4. Memory Pool System

CuPy implements a memory pool system to reduce the overhead of CUDA memory allocations by reusing previously allocated memory blocks. The pool uses an LRU (Least Recently Used) strategy with size-based bins for efficient memory reuse.

### 4.1 Memory Pool Architecture

The memory pool system consists of three main classes:

| Class | Purpose | Location |
|-------|---------|----------|
| `MemoryPool` | Per-device pool manager, creates `SingleDeviceMemoryPool` instances | [cupy/cuda/memory.pyx:1403-1628]() |
| `SingleDeviceMemoryPool` | Manages allocation/deallocation for a single device with LRU caching | [cupy/cuda/memory.pyx:1084-1398]() |
| `PinnedMemoryPool` | Manages pinned host memory allocations | [cupy/cuda/pinned_memory.pyx:245-365]() |

### 4.2 Memory Chunk Management

Memory in the pool is managed through `_Chunk` objects that form doubly-linked lists representing contiguous memory blocks. The `_Arena` class organizes chunks into size-based bins for fast lookup.

**Chunk and Arena Structure**

```mermaid
classDiagram
    class _Chunk {
        +BaseMemory mem
        +ptrdiff_t offset
        +size_t size
        +intptr_t stream_ident
        +_Chunk prev
        +_Chunk next
        +intptr_t ptr()
        +_Chunk split(size_t size)
        +merge(_Chunk remaining)
    }
    
    class _Arena {
        -list[_Chunk] _free
        -dict _index
        +append_to_free_list(_Chunk chunk)
        +remove_from_free_list(_Chunk chunk)
        +_compact_index(bin_index, mem_size)
    }
    
    class SingleDeviceMemoryPool {
        -dict[intptr_t, _Arena] _arenas
        -object _allocator
        -size_t _allocation_unit_size
        -size_t _free_size_counters
        -size_t _total_size_counters
        +malloc(size_t size)
        +free(intptr_t ptr, size_t size)
        +free_all_blocks(stream)
        +used_bytes()
        +free_bytes()
        +total_bytes()
    }
    
    class PooledMemory {
        +intptr_t ptr
        +size_t size
        +object pool
        +str identity
        +free()
    }
    
    _Arena --o _Chunk : organizes in bins
    SingleDeviceMemoryPool --o _Arena : per stream
    PooledMemory ..> SingleDeviceMemoryPool : freed to
```

**Key Implementation Details:**

- **Allocation Unit**: Memory sizes are rounded to `ALLOCATION_UNIT_SIZE` (512 bytes) via `_round_size()` at [cupy/cuda/memory.pyx:1017-1021]().
- **Bin Indexing**: `_bin_index_from_size()` computes bin index as `(size - 1) // ALLOCATION_UNIT_SIZE` at [cupy/cuda/memory.pyx:1023-1026]().
- **Stream Ordering**: Each allocation is tagged with a `stream_ident` from `_get_stream_identifier()` at [cupy/cuda/memory.pyx:853-865](), which handles PTDS (Per-Thread Default Stream) isolation.
- **Chunk Splitting**: Large chunks are split via `_Chunk.split()` when a smaller allocation is needed at [cupy/cuda/memory.pyx:409-425]().
- **Chunk Merging**: Adjacent free chunks are merged via `_Chunk.merge()` to prevent fragmentation at [cupy/cuda/memory.pyx:427-433]().

Sources: [cupy/cuda/memory.pyx:361-433](), [cupy/cuda/memory.pyx:1084-1154](), [cupy/cuda/memory.pyx:923-1011](), [cupy/cuda/memory.pyx:1017-1026](), [cupy/cuda/memory.pyx:853-865]().

### 4.3 Memory Pool Allocation Process with LRU Caching

The `SingleDeviceMemoryPool.malloc()` method implements an LRU caching strategy where recently freed blocks are reused first.

**Allocation Flow in SingleDeviceMemoryPool**

```mermaid
flowchart TD
    malloc["SingleDeviceMemoryPool.malloc(size)"] --> lock["Acquire _lock with GC disabled\n_lock_no_gc()"]
    lock --> round["_round_size(size)"]
    round --> bin_idx["_bin_index_from_size(rounded_size)"]
    bin_idx --> stream["_get_stream_identifier(stream_ptr)"]
    stream --> arena_lookup["_arenas[stream_ident]"]
    
    arena_lookup --> arena_exists{"Arena exists?"}
    arena_exists -->|"No"| create_arena["Create new _Arena()"]
    create_arena --> check_free
    arena_exists -->|"Yes"| check_free["Check _free[bin_index]"]
    
    check_free --> has_free{"Free chunks\nin bin?"}
    has_free -->|"Yes"| pop_chunk["Pop chunk from _free list\nLRU: last element used first"]
    has_free -->|"No"| check_limit["Check allocation limit"]
    
    check_limit --> limit_ok{"limit == 0 or\ntotal + size <= limit?"}
    limit_ok -->|"No"| oom["Raise OutOfMemoryError"]
    limit_ok -->|"Yes"| cuda_alloc["self._allocator(size)"]
    
    cuda_alloc --> wrap_chunk["Wrap in _Chunk object"]
    wrap_chunk --> split_check
    pop_chunk --> split_check{"size < chunk.size?"}
    
    split_check -->|"Yes"| split["chunk.split(size)\nReturn remainder to pool"]
    split_check -->|"No"| mark_used
    split --> mark_used["Mark chunk in-use\n_in_use[ptr] = chunk"]
    
    mark_used --> update_counters["Update _free_size_counters\nand _total_size_counters"]
    update_counters --> unlock["Release _lock\nRe-enable GC if needed"]
    unlock --> create_pooled["PooledMemory(chunk, weakref(pool))"]
    create_pooled --> return["Return MemoryPointer"]
```

**Index Compaction**: When a bin's index grows beyond `_index_compaction_threshold` (512 entries), the pool compacts the index via `_Arena._compact_index()` at [cupy/cuda/memory.pyx:1101-1124]().

Sources: [cupy/cuda/memory.pyx:1161-1266](), [cupy/cuda/memory.pyx:1268-1357](), [cupy/cuda/memory.pyx:1029-1052](), [cupy/cuda/memory.pyx:1101-1124](), [cupy/cuda/memory.pyx:970-1006]().

## 5. Memory Transfer

The `MemoryPointer` class provides several methods for memory copying:

- **Device to Host**: `copy_to_host()`, `copy_to_host_async()` [cupy/cuda/memory.pyx:654-695]().
- **Host to Device**: `copy_from_host()`, `copy_from_host_async()` [cupy/cuda/memory.pyx:598-652]().
- **Device to Device**: `copy_from_device()`, `copy_from_device_async()` [cupy/cuda/memory.pyx:498-548]().
- **Generic Copy**: `copy_from()`, `copy_from_async()` [cupy/cuda/memory.pyx:550-596]().

Sources: [cupy/cuda/memory.pyx:498-695](), [tests/cupy_tests/cuda_tests/test_memory.py:155-200]().

## 6. Peer Memory Access

CuPy supports peer memory access between compatible GPUs via P2P DMA.

**Peer Access Flow**

```mermaid
flowchart TD
    copy["MemoryPointer.copy_from_device(src, size)"] --> check{"src.device_id !=\nself.device_id?"}
    check -->|"Yes"| peer_call["device._enable_peer_access(src.device_id, self.device_id)"]
    check -->|"No"| memcpy["runtime.memcpy(self.ptr, src.ptr, size,\nruntime.memcpyDefault)"]
    
    peer_call --> can_access["can_access = runtime.deviceCanAccessPeer(device, peer)"]
    can_access -->|"False"| memcpy
    can_access -->|"True"| get_current["current = runtime.getDevice()"]
    
    get_current --> set_device["runtime.setDevice(device)"]
    set_device --> ensure["runtime._deviceEnsurePeerAccess(peer)"]
    ensure --> restore["runtime.setDevice(current)"]
    restore --> memcpy
```

Sources: [cupy/cuda/memory.pyx:504-529]().

## 7. Advanced Memory Features

### 7.1 Unified Memory Management

The `ManagedMemory` class provides access to CUDA's Unified Memory via `runtime.mallocManaged`.

- **Prefetching**: `prefetch(stream, device_id)` asynchronously migrates data to device [cupy/cuda/memory.pyx:258-262]().
- **Usage Hints**: `advise(advise, dev)` provides hints for memory access patterns [cupy/cuda/memory.pyx:264-271]().

### 7.2 Stream-Ordered Memory Allocation

CUDA 11.2 stream-ordered memory allocation is supported through `MemoryAsync` and `malloc_async`.

- `MemoryAsync.__init__()` calls `runtime.mallocAsync(size, stream.ptr)` at [cupy/cuda/memory.pyx:167]().
- `MemoryAsync.__dealloc__()` calls `runtime.freeAsync(self.ptr, stream.ptr)` at [cupy/cuda/memory.pyx:178]().

### 7.3 Heterogeneous Memory Management (HMM)

`SystemMemory` uses standard system `malloc()` to allocate memory accessible by both CPU and GPU on supported systems [cupy/cuda/memory.pyx:302-306]().

### 7.4 Memory Hooks

CuPy provides memory hooks for profiling and debugging memory allocations. Hooks like `DebugPrintHook` and `LineProfileHook` can be used to track allocation behavior [cupy/cuda/memory_hook.pyx:11-30]().

Sources: [cupy/cuda/memory.pyx:146-179](), [cupy/cuda/memory.pyx:222-271](), [cupy/cuda/memory.pyx:275-355](), [cupy/cuda/memory_hook.pyx:11-30]().

## 8. Memory Management Best Practices

### 8.1 Using Memory Pools

Memory pools are enabled by default. The default pool can be retrieved via `cupy.get_default_memory_pool()` [cupy/cuda/memory.pyx:3139-3156]().

### 8.2 Using Pinned Memory for Transfers

Pinned (page-locked) memory allocated with `alloc_pinned_memory()` provides higher host-device transfer bandwidth. The default allocator uses `runtime.hostAlloc` with `hostAllocPortable` [cupy/cuda/pinned_memory.pyx:160-162]().

Sources: [cupy/cuda/pinned_memory.pyx:180-194](), [cupy/cuda/pinned_memory.pyx:245-365]().

## 9. Memory-Related Error Handling

- **OutOfMemoryError**: Raised when allocation fails, providing size and total allocated [cupy/cuda/memory.pyx:55-82]().

Sources: [cupy/cuda/memory.pyx:55-82]().

---

# Page: Device Management

# Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/cuda/__init__.py](cupy/cuda/__init__.py)
- [cupy/cuda/device.pxd](cupy/cuda/device.pxd)
- [cupy/cuda/device.pyx](cupy/cuda/device.pyx)
- [cupy/cuda/graph.pxd](cupy/cuda/graph.pxd)
- [cupy/cuda/graph.pyx](cupy/cuda/graph.pyx)
- [cupy/cuda/stream.pyx](cupy/cuda/stream.pyx)
- [cupy/cuda/texture.pxd](cupy/cuda/texture.pxd)
- [cupy/cuda/texture.pyx](cupy/cuda/texture.pyx)
- [cupy_backends/cuda/cupy_cutensor.h](cupy_backends/cuda/cupy_cutensor.h)
- [cupy_backends/cuda/libs/cutensor.pxd](cupy_backends/cuda/libs/cutensor.pxd)
- [cupy_backends/cuda/libs/cutensor.pyx](cupy_backends/cuda/libs/cutensor.pyx)
- [cupy_backends/cuda/stream.pxd](cupy_backends/cuda/stream.pxd)
- [cupy_backends/cuda/stream.pyx](cupy_backends/cuda/stream.pyx)
- [cupyx/cutensor.pyx](cupyx/cutensor.pyx)
- [docs/source/reference/_deprecated.rst](docs/source/reference/_deprecated.rst)
- [docs/source/reference/cuda.rst](docs/source/reference/cuda.rst)
- [docs/source/upgrade.rst](docs/source/upgrade.rst)
- [docs/source/user_guide/interoperability.rst](docs/source/user_guide/interoperability.rst)
- [examples/cutensor/contraction.py](examples/cutensor/contraction.py)
- [examples/cutensor/elementwise_binary.py](examples/cutensor/elementwise_binary.py)
- [examples/cutensor/elementwise_trinary.py](examples/cutensor/elementwise_trinary.py)
- [examples/cutensor/reduction.py](examples/cutensor/reduction.py)
- [tests/cupy_tests/cuda_tests/test_device.py](tests/cupy_tests/cuda_tests/test_device.py)
- [tests/cupy_tests/cuda_tests/test_graph.py](tests/cupy_tests/cuda_tests/test_graph.py)
- [tests/cupy_tests/cuda_tests/test_stream.py](tests/cupy_tests/cuda_tests/test_stream.py)
- [tests/cupy_tests/cuda_tests/test_texture.py](tests/cupy_tests/cuda_tests/test_texture.py)
- [tests/cupyx_tests/test_cutensor.py](tests/cupyx_tests/test_cutensor.py)

</details>



This document explains CuPy's device management system, which controls CUDA device selection, context switching, multi-GPU support, peer-to-peer memory access, and asynchronous execution via streams and graphs. Device management is fundamental to GPU computing in CuPy, enabling users to work with multiple GPUs and manage device contexts across threads.

## Overview

CuPy's device management system is built around the `Device` class, which provides an object-oriented interface to CUDA devices. The system maintains thread-local device state, supports context managers for temporary device switching, and automatically manages library handles (cuBLAS, cuSOLVER, cuSPARSE, cuTENSOR) per device. It also provides high-level abstractions for CUDA Streams and CUDA Graphs to enable asynchronous execution and kernel replay.

**Sources:** [cupy/cuda/device.pyx:125-150](), [cupy/cuda/stream.pyx:194-207](), [cupy/cuda/__init__.py:127-159]()

## Device Class Architecture

```mermaid
graph TB
    subgraph "Device Class cupy.cuda.device.Device"
        Device["Device<br/>id: int"]
        Device --> Use["use()<br/>Set as current device"]
        Device --> Sync["synchronize()<br/>Block until device idle"]
        Device --> Context["__enter__/__exit__<br/>Context manager"]
    end
    
    subgraph "Device Properties"
        Props["Device Properties"]
        Props --> CC["compute_capability<br/>e.g., '75', '80'"]
        Props --> Attrs["attributes<br/>dict of device attributes"]
        Props --> MemInfo["mem_info<br/>free/total memory"]
        Props --> PCI["pci_bus_id<br/>PCI identifier"]
    end
    
    subgraph "Library Handles Per-Device Cached"
        Handles["Library Handles"]
        Handles --> cuBLAS["cublas_handle<br/>get_cublas_handle()"]
        Handles --> cuSOLVER["cusolver_handle<br/>get_cusolver_handle()"]
        Handles --> cuSPARSE["cusparse_handle<br/>get_cusparse_handle()"]
        Handles --> cuTENSOR["cutensor_handle<br/>get_cutensor_handle()"]
    end
    
    subgraph "Thread-Local Management"
        TLS["_ThreadLocalStack"]
        TLS --> Push["push(device_id)<br/>Save current device"]
        TLS --> Pop["pop()<br/>Restore device"]
    end
    
    Device --> Props
    Device --> Handles
    Context --> TLS
    
    subgraph "Global State"
        GlobalDevices["_devices dict<br/>Device cache"]
        GlobalCC["_compute_capabilities<br/>CC cache"]
    end
    
    Device -.-> GlobalDevices
    CC -.-> GlobalCC
```

**Sources:** [cupy/cuda/device.pyx:125-150](), [cupy/cuda/device.pyx:17-36](), [cupy/cuda/device.pyx:52-81](), [cupy/cuda/device.pyx:11-15]()

## Device Selection and Context Management

The `Device` class provides multiple ways to select and work with CUDA devices:

### Basic Device Selection

| Operation | Function/Method | Description |
|-----------|----------------|-------------|
| Get current device ID | `cupy.cuda.device.get_device_id()` | Returns integer device ID via `runtime.getDevice()` |
| Get Device object | `cupy.cuda.Device()` | Creates Device for current device |
| Get Device by ID | `cupy.cuda.Device(device_id)` | Creates Device for specified ID |
| Set current device | `device.use()` | Makes device current via `runtime.setDevice()` |
| Get by PCI Bus ID | `Device.from_pci_bus_id(pci_bus_id)` | Creates Device from PCI identifier |

**Sources:** [cupy/cuda/device.pyx:39-49](), [cupy/cuda/device.pyx:151-197](), [cupy/cuda/device.pyx:158-172]()

### Context Manager Protocol

The `Device` class implements the context manager protocol for temporary device switching. It uses a thread-local stack `_ThreadLocalStack` to ensure that the previous device state is restored correctly upon exiting a `with` block.

**Sources:** [cupy/cuda/device.pyx:177-185](), [cupy/cuda/device.pyx:17-36]()

## Stream Management

CUDA streams are used to manage asynchronous execution. CuPy provides a `Stream` class that wraps `cudaStream_t`.

### Stream Types and PTDS
CuPy supports three types of streams:
1.  **Null Stream (`Stream.null`)**: The default legacy CUDA stream.
2.  **Per-Thread Default Stream (PTDS)**: Enabled via `CUPY_CUDA_PER_THREAD_DEFAULT_STREAM=1`.
3.  **User Streams**: Created via `cupy.cuda.Stream()`.

```mermaid
graph TD
    subgraph "cupy.cuda.stream.Stream"
        S[Stream Instance] --> P[ptr: intptr_t]
        S --> D[device_id: int]
    end

    subgraph "Thread Local Management"
        TLS["_ThreadLocal (stream.pyx)"]
        TLS --> CS["current_stream[device_id]"]
        TLS --> CSS["current_stream_stack[device_id]"]
    end

    subgraph "Backend Stream Layer"
        BTLS["_ThreadLocal (cupy_backends)"]
        BTLS --> PTR["get_current_stream_ptr()"]
    end

    S -- "use()" --> TLS
    TLS -- "set_current_stream()" --> BTLS
    TLS -- "get_current_stream()" --> S
```

**Sources:** [cupy/cuda/stream.pyx:14-72](), [cupy_backends/cuda/stream.pyx:10-11](), [cupy_backends/cuda/stream.pyx:14-44]()

### Stream Callbacks and Host Functions
Streams support synchronization with the host via:
*   `add_callback(callback, arg)`: Adds a callback to be called on the host after all previous commands in the stream have completed.
*   `launch_host_func(func, arg)`: Launches a host function asynchronously (CUDA 10+).

**Sources:** [cupy/cuda/stream.pyx:338-372](), [tests/cupy_tests/cuda_tests/test_stream.py:90-126]()

## CUDA Graphs

CUDA Graphs allow for capturing a sequence of kernel launches and memory operations to be replayed with low overhead.

### Capture and Launch Flow
1.  **Begin Capture**: Call `stream.begin_capture()`.
2.  **Record Operations**: Execute CuPy operations within the stream context.
3.  **End Capture**: Call `stream.end_capture()` to return a `Graph` object.
4.  **Launch**: Call `graph.launch(stream)` to replay the recorded operations.

```mermaid
sequenceDiagram
    participant S as Stream
    participant R as Runtime (CUDA)
    participant G as Graph
    
    S->>R: cudaStreamBeginCapture
    Note over S: Record CuPy Kernels/Ops
    S->>R: cudaStreamEndCapture
    R-->>G: cudaGraph_t
    G->>R: cudaGraphInstantiate
    Note over G: Graph is ready
    G->>S: graph.launch(stream)
    S->>R: cudaGraphLaunch
```

**Sources:** [cupy/cuda/stream.pyx:403-417](), [cupy/cuda/stream.pyx:424-431](), [cupy/cuda/graph.pyx:8-63]()

## Peer-to-Peer Memory Access

CuPy automatically enables peer-to-peer (P2P) access between devices when copying memory across GPUs if supported by the hardware.

### P2P Enablement Logic
The internal function `_enable_peer_access(device, peer)` checks `runtime.deviceCanAccessPeer` and calls `runtime._deviceEnsurePeerAccess(peer)` after switching to the requesting device.

**Sources:** [cupy/cuda/device.pyx:90-107]()

## cuTENSOR Integration

CuPy integrates with NVIDIA's cuTENSOR library for high-performance tensor operations.

### CutensorHandle
CuPy manages `CutensorHandle` objects on a per-device, per-thread basis. These handles cache descriptors and plans to avoid the overhead of repeated creation.

| Component | Code Entity | Role |
|-----------|-------------|------|
| Handle | `cupyx.cutensor.CutensorHandle` | Owns `cutensorHandle_t` and co-located caches |
| Descriptor | `cupyx.cutensor.TensorDescriptor` | Encapsulates `cutensorTensorDescriptor_t` |
| Plan | `cupyx.cutensor.Plan` | Encapsulates `cutensorPlan_t` for execution |

**Sources:** [cupyx/cutensor.pyx:35-71](), [cupyx/cutensor.pyx:88-110](), [cupyx/cutensor.pyx:203-220]()

## Multi-GPU Support and Thread Safety

Device and Stream management are thread-safe. Each thread maintains its own:
*   `_ThreadLocalStack` for devices in `cupy/cuda/device.pyx`.
*   `_ThreadLocal` for streams in `cupy/cuda/stream.pyx`.
*   Library handles (cuBLAS, cuSPARSE, etc.) in `cupy/cuda/device.pyx`.

This isolation allows multiple threads to work on different devices or streams without interference.

**Sources:** [cupy/cuda/device.pyx:11-36](), [cupy/cuda/stream.pyx:11-72](), [tests/cupy_tests/cuda_tests/test_device.py:198-230]()

## Texture and Surface Memory

CuPy provides low-level access to CUDA texture and surface memory through the `cupy.cuda.texture` module.

| Entity | Description |
|--------|-------------|
| `CUDAarray` | Represents a CUDA array (`cudaArray_t`) used for textures/surfaces. |
| `TextureObject` | Wraps a CUDA texture object (`cudaTextureObject_t`). |
| `SurfaceObject` | Wraps a CUDA surface object (`cudaSurfaceObject_t`). |
| `ResourceDescriptor` | Encapsulates `cudaResourceDesc` for object creation. |

**Sources:** [cupy/cuda/texture.pyx:75-150](), [cupy/cuda/texture.pyx:230-260](), [cupy/cuda/texture.pyx:400-430]()

## API Reference Summary

| Class/Function | Location | Purpose |
|----------------|----------|---------|
| `Device` | [cupy/cuda/device.pyx:125]() | Object-oriented CUDA device management |
| `Stream` | [cupy/cuda/stream.pyx:235]() | Asynchronous execution stream |
| `Event` | [cupy/cuda/stream.pyx:101]() | Synchronization point for streams |
| `Graph` | [cupy/cuda/graph.pyx:8]() | CUDA Graph for kernel replay |
| `get_cublas_handle()` | [cupy/cuda/device.pyx:62]() | Thread-local cuBLAS handle |
| `CutensorHandle` | [cupyx/cutensor.pyx:35]() | Device-level cuTENSOR integration |

**Sources:** [cupy/cuda/device.pyx:1-366](), [cupy/cuda/stream.pyx:1-300](), [cupy/cuda/graph.pyx:1-107]()

---

# Page: Kernel Compilation and Execution

# Kernel Compilation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pfnci/linux/tests/cuda13x-py314t.Dockerfile](.pfnci/linux/tests/cuda13x-py314t.Dockerfile)
- [cupy/_core/_cub_reduction.pyx](cupy/_core/_cub_reduction.pyx)
- [cupy/_core/_dtype.pxd](cupy/_core/_dtype.pxd)
- [cupy/_core/_dtype.pyx](cupy/_core/_dtype.pyx)
- [cupy/_core/_fusion_interface.py](cupy/_core/_fusion_interface.py)
- [cupy/_core/_fusion_trace.pyx](cupy/_core/_fusion_trace.pyx)
- [cupy/_core/_kernel.pxd](cupy/_core/_kernel.pxd)
- [cupy/_core/_kernel.pyx](cupy/_core/_kernel.pyx)
- [cupy/_core/_reduction.pyx](cupy/_core/_reduction.pyx)
- [cupy/_core/_scalar.pxd](cupy/_core/_scalar.pxd)
- [cupy/_core/_scalar.pyx](cupy/_core/_scalar.pyx)
- [cupy/_core/include/cupy/structview.cuh](cupy/_core/include/cupy/structview.cuh)
- [cupy/_core/include/cupy/unstructured_void.cuh](cupy/_core/include/cupy/unstructured_void.cuh)
- [cupy/_environment.py](cupy/_environment.py)
- [cupy/_manipulation/basic.py](cupy/_manipulation/basic.py)
- [cupy/cuda/_compiler_cache.py](cupy/cuda/_compiler_cache.py)
- [cupy/cuda/compiler.py](cupy/cuda/compiler.py)
- [cupy/cuda/cupy_jitify.h](cupy/cuda/cupy_jitify.h)
- [cupy/cuda/function.pxd](cupy/cuda/function.pxd)
- [cupy/cuda/function.pyx](cupy/cuda/function.pyx)
- [cupy/cuda/jitify.pyx](cupy/cuda/jitify.pyx)
- [cupy_backends/cuda/_softlink.pxd](cupy_backends/cuda/_softlink.pxd)
- [cupy_backends/cuda/_softlink.pyx](cupy_backends/cuda/_softlink.pyx)
- [cupy_backends/cuda/api/_driver_enum.pxd](cupy_backends/cuda/api/_driver_enum.pxd)
- [cupy_backends/cuda/api/_driver_enum.pyx](cupy_backends/cuda/api/_driver_enum.pyx)
- [cupy_backends/cuda/api/_driver_extern.pxi](cupy_backends/cuda/api/_driver_extern.pxi)
- [cupy_backends/cuda/api/_runtime_enum.pxd](cupy_backends/cuda/api/_runtime_enum.pxd)
- [cupy_backends/cuda/api/_runtime_enum.pyx](cupy_backends/cuda/api/_runtime_enum.pyx)
- [cupy_backends/cuda/api/_runtime_extern.pxi](cupy_backends/cuda/api/_runtime_extern.pxi)
- [cupy_backends/cuda/api/_runtime_softlink.pxi](cupy_backends/cuda/api/_runtime_softlink.pxi)
- [cupy_backends/cuda/api/_runtime_typedef.pxi](cupy_backends/cuda/api/_runtime_typedef.pxi)
- [cupy_backends/cuda/api/driver.pxd](cupy_backends/cuda/api/driver.pxd)
- [cupy_backends/cuda/api/driver.pyx](cupy_backends/cuda/api/driver.pyx)
- [cupy_backends/cuda/api/runtime.pxd](cupy_backends/cuda/api/runtime.pxd)
- [cupy_backends/cuda/api/runtime.pyx](cupy_backends/cuda/api/runtime.pyx)
- [cupy_backends/cuda/libs/__init__.py](cupy_backends/cuda/libs/__init__.py)
- [cupy_backends/cuda/libs/_cnvrtc.pxi](cupy_backends/cuda/libs/_cnvrtc.pxi)
- [cupy_backends/cuda/libs/nvrtc.pxd](cupy_backends/cuda/libs/nvrtc.pxd)
- [cupy_backends/cuda/libs/nvrtc.pyx](cupy_backends/cuda/libs/nvrtc.pyx)
- [cupy_backends/stub/cupy_nvrtc.h](cupy_backends/stub/cupy_nvrtc.h)
- [cupyx/scipy/interpolate/_fitpack_repro.py](cupyx/scipy/interpolate/_fitpack_repro.py)
- [cupyx/tools/install_library.py](cupyx/tools/install_library.py)
- [examples/custom_struct/README.md](examples/custom_struct/README.md)
- [examples/custom_struct/builtin_vectors.py](examples/custom_struct/builtin_vectors.py)
- [examples/custom_struct/complex_struct.py](examples/custom_struct/complex_struct.py)
- [examples/custom_struct/packed_matrix.py](examples/custom_struct/packed_matrix.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/cupy_tests/_gcp_kernel_cache_backend.py](tests/cupy_tests/_gcp_kernel_cache_backend.py)
- [tests/cupy_tests/core_tests/fusion_tests/test_misc.py](tests/cupy_tests/core_tests/fusion_tests/test_misc.py)
- [tests/cupy_tests/core_tests/test_carray.py](tests/cupy_tests/core_tests/test_carray.py)
- [tests/cupy_tests/core_tests/test_function.py](tests/cupy_tests/core_tests/test_function.py)
- [tests/cupy_tests/core_tests/test_include.py](tests/cupy_tests/core_tests/test_include.py)
- [tests/cupy_tests/core_tests/test_raw.py](tests/cupy_tests/core_tests/test_raw.py)
- [tests/cupy_tests/core_tests/test_structured.py](tests/cupy_tests/core_tests/test_structured.py)
- [tests/cupy_tests/core_tests/test_userkernel.py](tests/cupy_tests/core_tests/test_userkernel.py)
- [tests/cupy_tests/cuda_tests/test_compiler_cache.py](tests/cupy_tests/cuda_tests/test_compiler_cache.py)
- [tests/cupy_tests/cuda_tests/test_driver.py](tests/cupy_tests/cuda_tests/test_driver.py)
- [tests/cupy_tests/cuda_tests/test_runtime.py](tests/cupy_tests/cuda_tests/test_runtime.py)
- [tests/cupyx_tests/tools_tests/__init__.py](tests/cupyx_tests/tools_tests/__init__.py)
- [tests/cupyx_tests/tools_tests/test_install_library.py](tests/cupyx_tests/tools_tests/test_install_library.py)

</details>



This page describes the technical implementation of CuPy's kernel compilation pipeline, including support for NVRTC, NVCC, HIPRTC, and Jitify. It details the disk-based caching mechanisms, specialized kernel frameworks (Elementwise/Reduction), and the low-level execution layer.

## Overview

CuPy translates high-level Python/NumPy operations into GPU kernels through a multi-stage pipeline. This involves code generation, compilation into PTX or CUBIN/HSACO, caching the resulting binaries on disk, and executing them via the CUDA/HIP Driver API.

**Kernel Compilation and Execution Flow**

```mermaid
flowchart TD
    subgraph "Code Generation Space [_core._kernel.pyx]"
        EK["ElementwiseKernel"]
        RK["ReductionKernel"]
        RawK["RawKernel / RawModule"]
    end
    
    subgraph "Compilation Pipeline [cuda.compiler.py]"
        CC["compile_with_cache()"]
        DKCB["DiskKernelCacheBackend"]
        Jitify["Jitify Header Resolver"]
        NVRTC["cupy_backends.cuda.libs.nvrtc"]
    end
    
    subgraph "Execution Space [cuda.function.pyx]"
        MOD["cupy.cuda.function.Module"]
        FUNC["cupy.cuda.function.Function"]
        DRV["cupy_backends.cuda.api.driver"]
    end
    
    EK --> CC
    RK --> CC
    RawK --> CC
    CC --> DKCB
    DKCB -- "Cache Miss" --> Jitify
    Jitify --> NVRTC
    NVRTC -- "Binary" --> DKCB
    DKCB -- "Load" --> MOD
    MOD --> FUNC
    FUNC -- "launchKernel" --> DRV
```
Sources: [cupy/cuda/compiler.py:1-61](), [cupy/cuda/function.pyx:174-207](), [cupy/_core/_kernel.pyx:78-111]()

## Compilation Pipeline

CuPy abstracts the differences between NVIDIA (CUDA) and AMD (ROCm) using a unified compilation interface.

### Backends: NVRTC, NVCC, and HIPRTC
The primary compilation path uses runtime compilation libraries (`nvrtc` or `hiprtc`) to avoid dependencies on external compiler binaries like `nvcc` during runtime.

*   **NVRTC/HIPRTC**: Used for most dynamic kernels. `compile_using_nvrtc` [cupy/cuda/compiler.py:330-375]() handles source encoding and option passing to the thin Cython wrapper `cupy_backends.cuda.libs.nvrtc` [cupy_backends/cuda/libs/nvrtc.pyx:84-114]().
*   **NVCC/HIPCC**: Fallback or optional backend for kernels requiring features not supported by RTC (e.g., complex linking). Handled via `_run_cc` [cupy/cuda/compiler.py:88-114](), which manages environment variables and MSVC paths on Windows [cupy/cuda/compiler.py:94-106]().
*   **Function Enumeration**: In CUDA 12.4+, CuPy supports function enumeration via `_is_function_enum_supported` [cupy/cuda/compiler.py:35-51]() using `cuModuleEnumerateFunctions`.

### Jitify Header Resolution
For kernels including standard headers (e.g., `<type_traits>`, `<cub/block/block_reduce.cuh>`), CuPy uses a modified version of **Jitify**.
*   **Jitify Integration**: Located in `cupy/cuda/jitify.pyx` [cupy/cuda/jitify.pyx:26-36]().
*   **Header Caching**: It resolves headers from the CUDA installation path or bundled headers and caches them in a persistent JSON-based cache `jitify_*.json` [cupy/cuda/jitify.pyx:111-132]() to reduce overhead.
*   **Warm-up**: A `warmup_kernel` [cupy/cuda/jitify.pyx:137-151]() is used to pre-populate the cache with common headers like `<cuda_fp16.h>` and CUB components.

Sources: [cupy/cuda/compiler.py:330-463](), [cupy/cuda/jitify.pyx:154-208](), [cupy_backends/cuda/libs/nvrtc.pyx:1-13]()

## Disk-Based Caching (DiskKernelCacheBackend)

To minimize overhead, CuPy hashes the source code, compiler options, and GPU architecture to cache binaries on disk.

### Implementation Details
*   **Global Backend**: The `_kernel_cache_backend` defaults to `DiskKernelCacheBackend` [cupy/cuda/compiler.py:61-62]().
*   **Key Generation**: A unique hash is generated using `_hash_hexdigest` [cupy/cuda/_compiler_cache.py:16-20](). This hash incorporates the CuPy version (`CUPY_CACHE_KEY`) [cupy/cuda/compiler.py:202-204](), CUDA version, and architecture [cupy/cuda/compiler.py:228-245]().
*   **Storage**: Binaries (CUBIN/PTX) are stored in the user's home directory (e.g., `~/.cupy/kernel_cache`) [cupy/cuda/_compiler_cache.py:40-60]().

**Caching Logic Entity Map**

```mermaid
flowchart LR
    subgraph "Code Entity Space [cuda._compiler_cache.py]"
        CWC["compile_with_cache()"]
        DKCB["DiskKernelCacheBackend"]
        HHD["_hash_hexdigest()"]
    end
    
    subgraph "File System"
        JSON[".json metadata"]
        CUBIN[".cubin / .ptx binary"]
    end
    
    CWC --> HHD
    HHD -- "Hash Key" --> DKCB
    DKCB -- "get()" --> JSON
    JSON -- "Hit" --> CUBIN
    DKCB -- "Miss" --> COMP["Compiler Backend"]
```
Sources: [cupy/cuda/compiler.py:61-73](), [cupy/cuda/_compiler_cache.py:1-80]()

## Kernel Frameworks

CuPy provides specialized classes to generate C++ code for common array patterns.

### ElementwiseKernel
Generates a kernel that iterates over array indices. It handles broadcasting and type promotion automatically.
*   **Code Template**: Defined in `_get_simple_elementwise_kernel_code` [cupy/_core/_kernel.pyx:78-107]().
*   **Loop Macro**: Uses `CUPY_FOR(i, _ind.size())` to abstract index calculation [cupy/_core/_kernel.pyx:92-95]().

### ReductionKernel
Handles parallel reductions (sum, max, etc.).
*   **Hierarchical Reduction**: Implements multi-stage reductions using shared memory and atomics [cupy/_core/_reduction.pyx:1-50]().
*   **CUB Integration**: Optimized reductions can dispatch to CUB-based implementations via `_cub_reduction` [cupy/_core/_cub_reduction.pyx:1-30]().

Sources: [cupy/_core/_kernel.pyx:78-125](), [cupy/_core/_reduction.pyx:1-100](), [cupy/_core/_cub_reduction.pyx:1-50]()

## Execution Layer (RawKernel/RawModule)

Low-level access to CUDA kernels is provided via `RawKernel` and `RawModule`.

### Data Flow
1.  **Module Loading**: `cupy.cuda.function.Module` [cupy/cuda/function.pyx:174-181]() uses `driver.moduleLoadData` [cupy_backends/cuda/api/driver.pyx:221-228]() to load the binary into the current CUDA context.
2.  **Function Retrieval**: `module.get_function(name)` returns a `Function` object [cupy/cuda/function.pyx:202-205]().
3.  **Kernel Launch**: The `_launch` function [cupy/cuda/function.pyx:92-132]() prepares arguments using `CPointer` [cupy/cuda/function.pyx:197-200]() and calls `driver.launchKernel` [cupy_backends/cuda/api/driver.pyx:243-258]().

### Name Demangling
CuPy uses `libcufilt` to demangle C++ function names in modules, allowing users to retrieve kernels by their original C++ names [cupy/cuda/function.pyx:111-141]().

### Argument Processing
CuPy converts Python objects to C-compatible pointers:
*   `cupy.ndarray` -> device pointer via `get_ptr()` [cupy/cuda/function.pyx:232-233]().
*   `CScalar` -> raw scalar value formatted for the kernel [cupy/_core/_scalar.pyx:86-114]().

Sources: [cupy/cuda/function.pyx:92-152](), [cupy/cuda/function.pyx:174-207](), [cupy/_core/_scalar.pyx:14-29]()

## Dynamic Library Loading (cupy_backends)

CuPy uses a "soft-link" layer to load CUDA/HIP libraries at runtime without hard-linking at compile time.

*   **Soft-link Layer**: `cupy_backends.cuda._softlink` [cupy_backends/cuda/_softlink.pyx:1-20]() provides a mechanism to dynamically resolve symbols.
*   **Environment Discovery**: `cupy._environment` [cupy/_environment.py:142-191]() locates the CUDA/ROCm path by searching standard locations, environment variables (`CUDA_PATH`), or using `cuda.pathfinder` [cupy/_environment.py:157-163]().
*   **NVCC Path**: Specifically resolved via `get_nvcc_path` [cupy/_environment.py:194-211]() which honors the `NVCC` environment variable.

Sources: [cupy_backends/cuda/_softlink.pyx:1-20](), [cupy/_environment.py:75-113](), [cupy_backends/cuda/api/driver.pyx:1-13]()

---

# Page: Texture and Surface Memory

# Texture and Surface Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/cuda/__init__.py](cupy/cuda/__init__.py)
- [cupy/cuda/texture.pxd](cupy/cuda/texture.pxd)
- [cupy/cuda/texture.pyx](cupy/cuda/texture.pyx)
- [cupyx/_texture.py](cupyx/_texture.py)
- [cupyx/scipy/ndimage/_filters.py](cupyx/scipy/ndimage/_filters.py)
- [cupyx/scipy/ndimage/_filters_core.py](cupyx/scipy/ndimage/_filters_core.py)
- [cupyx/scipy/ndimage/_filters_generic.py](cupyx/scipy/ndimage/_filters_generic.py)
- [cupyx/scipy/ndimage/_fourier.py](cupyx/scipy/ndimage/_fourier.py)
- [cupyx/scipy/ndimage/_interp_kernels.py](cupyx/scipy/ndimage/_interp_kernels.py)
- [cupyx/scipy/ndimage/_interpolation.py](cupyx/scipy/ndimage/_interpolation.py)
- [cupyx/scipy/ndimage/_morphology.py](cupyx/scipy/ndimage/_morphology.py)
- [cupyx/scipy/ndimage/_spline_kernel_weights.py](cupyx/scipy/ndimage/_spline_kernel_weights.py)
- [cupyx/scipy/ndimage/_spline_prefilter_core.py](cupyx/scipy/ndimage/_spline_prefilter_core.py)
- [cupyx/scipy/ndimage/_util.py](cupyx/scipy/ndimage/_util.py)
- [docs/source/reference/_deprecated.rst](docs/source/reference/_deprecated.rst)
- [docs/source/reference/cuda.rst](docs/source/reference/cuda.rst)
- [tests/cupy_tests/cuda_tests/test_texture.py](tests/cupy_tests/cuda_tests/test_texture.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_filters.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_filters.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_interpolation.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_interpolation.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_morphology.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_morphology.py)

</details>



## Purpose and Scope

This document describes CuPy's support for CUDA texture and surface memory, specialized GPU memory types that provide hardware-accelerated spatial locality optimizations and boundary handling. This functionality is exposed through the `cupy.cuda.texture` module and enables advanced CUDA programming patterns when standard device memory is insufficient.

For general GPU memory management including device memory and memory pools, see [Memory Management](#3.1). For kernel execution mechanisms that can utilize texture objects, see [Kernel Compilation and Execution](#3.3).

**Note**: Texture and surface memory support is currently available for NVIDIA CUDA only. ROCm/HIP support is not yet implemented [tests/cupy_tests/cuda_tests/test_texture.py:13-15]().

## Overview

CUDA texture and surface memory provide specialized memory access patterns with hardware support for:
- **Texture Memory**: Read-only memory with hardware-accelerated interpolation, boundary handling, and caching optimized for 2D/3D spatial locality.
- **Surface Memory**: Read-write memory with similar spatial optimizations but without interpolation.

These memory types are accessed in CUDA kernels through texture objects (`cudaTextureObject_t`) and surface objects (`cudaSurfaceObject_t`), which CuPy wraps to enable their use with `cupy.RawKernel` and `cupy.ElementwiseKernel`.

**System Architecture Overview**

```mermaid
graph TB
    subgraph "User Code"
        UK["User Kernel (RawKernel)"]
        UD["Data Preparation (ndarray/numpy.ndarray)"]
    end
    
    subgraph "Memory Allocation"
        CA["CUDAarray<br/>(cudaArray_t wrapper)"]
        ND["cupy.ndarray<br/>(linear/pitch2D)"]
    end
    
    subgraph "Descriptor Configuration"
        CFD["ChannelFormatDescriptor<br/>(cudaChannelFormatDesc)"]
        RD["ResourceDescriptor<br/>(cudaResourceDesc)"]
        TD["TextureDescriptor<br/>(cudaTextureDesc)"]
    end
    
    subgraph "Memory Objects"
        TO["TextureObject<br/>(cudaTextureObject_t)"]
        SO["SurfaceObject<br/>(cudaSurfaceObject_t)"]
    end
    
    subgraph "CUDA Runtime"
        API["cudaCreateTextureObject<br/>cudaCreateSurfaceObject<br/>cudaMalloc3DArray"]
    end
    
    UD --> CA
    UD --> ND
    
    CA --> CFD
    ND --> CFD
    
    CFD --> RD
    CA --> RD
    ND --> RD
    
    RD --> TO
    RD --> SO
    TD --> TO
    
    TO --> UK
    SO --> UK
    
    CA --> API
    TO --> API
    SO --> API
```

**Sources**: [cupy/cuda/texture.pyx:1-562](), [cupy/cuda/__init__.py:22]()

## Core Components

### ChannelFormatDescriptor

The `ChannelFormatDescriptor` class wraps CUDA's `cudaChannelFormatDesc` structure, which specifies the memory layout of texture data including bit depth and data type for up to four channels (x, y, z, w).

```mermaid
classDiagram
    class ChannelFormatDescriptor {
        +intptr_t ptr
        +__init__(x, y, z, w, f)
        +get_channel_format() dict
    }
    
    class ChannelFormatKind {
        <<enumeration>>
        cudaChannelFormatKindSigned
        cudaChannelFormatKindUnsigned
        cudaChannelFormatKindFloat
    }
    
    ChannelFormatDescriptor --> ChannelFormatKind
    
    note for ChannelFormatDescriptor "x, y, z, w: bits per channel\nf: channel format kind"
```

**Key Parameters**:
- `x`, `y`, `z`, `w` (int): Number of bits for each channel (0 if unused) [cupy/cuda/texture.pyx:30-33]().
- `f` (int): Channel format kind constant [cupy/cuda/texture.pyx:34-35]():
  - `runtime.cudaChannelFormatKindSigned`: Signed integers (int8, int16, int32).
  - `runtime.cudaChannelFormatKindUnsigned`: Unsigned integers (uint8, uint16, uint32).
  - `runtime.cudaChannelFormatKindFloat`: Floating point (float16, float32).

**Sources**: [cupy/cuda/texture.pyx:25-73](), [cupy/cuda/texture.pxd:6-9]()

### CUDAarray

The `CUDAarray` class allocates and manages CUDA array memory (`cudaArray_t`), which is required for texture and surface memory operations. Unlike standard `cupy.ndarray`, CUDA arrays are opaque memory structures optimized for spatial access patterns.

```mermaid
graph LR
    subgraph "CUDAarray Lifecycle"
        INIT["__init__<br/>(desc, width, height, depth, flags)"]
        ALLOC["runtime.malloc3DArray"]
        COPY_FROM["copy_from<br/>(in_arr, stream)"]
        COPY_TO["copy_to<br/>(out_arr, stream)"]
        FREE["__dealloc__<br/>runtime.freeArray"]
    end
    
    INIT --> ALLOC
    ALLOC --> COPY_FROM
    COPY_FROM --> COPY_TO
    COPY_TO --> FREE
    
    note1["Supports 1D, 2D, 3D arrays<br/>Handles ndarray and numpy.ndarray"]
    COPY_FROM -.-> note1
    COPY_TO -.-> note1
```

**Key Attributes**:
- `ptr` (intptr_t): Pointer to underlying `cudaArray_t` [cupy/cuda/texture.pxd:26]().
- `desc` (ChannelFormatDescriptor): Channel format descriptor [cupy/cuda/texture.pxd:27]().
- `width`, `height`, `depth` (size_t): Dimensions in elements [cupy/cuda/texture.pxd:28]().
- `ndim` (int): Number of dimensions (1, 2, or 3) [cupy/cuda/texture.pxd:30]().

**Memory Management**:
- `CUDAarray` instances allocate memory via `runtime.malloc3DArray` or `runtime.mallocArray` [cupy/cuda/texture.pyx:304-323]().
- Data transfers are handled by `copy_from` and `copy_to` using `runtime.memcpy3D` or `runtime.memcpy2DToArray` [cupy/cuda/texture.pyx:444-456]().
- Memory is allocated outside CuPy's memory pool due to CUDA limitations [cupy/cuda/texture.pyx:277-280]().

**Sources**: [cupy/cuda/texture.pyx:262-513](), [cupy/cuda/texture.pxd:24-34]()

### ResourceDescriptor

The `ResourceDescriptor` class wraps `cudaResourceDesc`, which describes the memory resource backing a texture or surface object. It supports three resource types:

| Resource Type | Required Parameters |
|--------------|---------------------|
| `cudaResourceTypeArray` | `cuArr` (CUDAarray) |
| `cudaResourceTypeLinear` | `arr` (ndarray), `chDesc` (ChannelFormatDescriptor), `sizeInBytes` |
| `cudaResourceTypePitch2D` | `arr` (ndarray), `chDesc` (ChannelFormatDescriptor), `width`, `height`, `pitchInBytes` |

**Sources**: [cupy/cuda/texture.pyx:75-178](), [cupy/cuda/texture.pxd:11-16]()

### TextureDescriptor

The `TextureDescriptor` class wraps `cudaTextureDesc`, which specifies how texture data should be sampled and filtered when accessed in CUDA kernels.

**Configuration Parameters**:
- `addressModes`: Boundary handling per dimension (`cudaAddressModeClamp`, `cudaAddressModeWrap`, etc.) [cupy/cuda/texture.pyx:183-185]().
- `filterMode`: Interpolation mode (`cudaFilterModePoint` or `cudaFilterModeLinear`) [cupy/cuda/texture.pyx:186-187]().
- `readMode`: Data conversion on read (`cudaReadModeElementType` or `cudaReadModeNormalizedFloat`) [cupy/cuda/texture.pyx:188-189]().
- `normalizedCoords`: 0 for element indices, 1 for normalized [0,1] coordinates [cupy/cuda/texture.pyx:190-191]().

**Sources**: [cupy/cuda/texture.pyx:180-260](), [cupy/cuda/texture.pxd:19-21]()

### TextureObject and SurfaceObject

These classes create and manage texture and surface objects that can be passed to CUDA kernels.

**TextureObject** [cupy/cuda/texture.pyx:515-538]():
- Wraps `cudaTextureObject_t`.
- Provides read-only texture access with hardware acceleration.
- Created from `ResourceDescriptor` and `TextureDescriptor`.

**SurfaceObject** [cupy/cuda/texture.pyx:541-561]():
- Wraps `cudaSurfaceObject_t`.
- Provides read-write surface access.
- Created from `ResourceDescriptor` only.
- Requires `cudaArraySurfaceLoadStore` flag in `CUDAarray` creation [tests/cupy_tests/cuda_tests/test_texture.py:374-380]().

**Sources**: [cupy/cuda/texture.pyx:515-561](), [cupy/cuda/texture.pxd:37-47]()

## Integration with ndimage

CuPy's `cupyx.scipy.ndimage` module utilizes texture memory for performance-critical interpolation and filtering operations.

### Interpolation Kernels

Interpolation functions like `map_coordinates`, `zoom`, and `affine_transform` generate specialized CUDA kernels that can utilize texture fetching logic.

```mermaid
graph TB
    subgraph "ndimage Interpolation Flow"
        API["cupyx.scipy.ndimage.map_coordinates"]
        GEN["_generate_interp_custom"]
        COORD["_get_coord_map / _get_coord_affine"]
        KERNEL["ElementwiseKernel / RawKernel"]
    end
    
    API --> GEN
    GEN --> COORD
    COORD --> KERNEL
```

- `_generate_interp_custom` constructs kernels based on the required coordinate transformation [cupyx/scipy/ndimage/_interp_kernels.py:230-232]().
- Boundary conditions (e.g., `reflect`, `nearest`, `mirror`) are implemented via generated C++ snippets in `_generate_boundary_condition_ops` [cupyx/scipy/ndimage/_util.py:169-172]().

**Sources**: [cupyx/scipy/ndimage/_interp_kernels.py:20-207](), [cupyx/scipy/ndimage/_util.py:169-199]()

### Filter Kernels

Generic filters can be implemented using either `ReductionKernel` or `RawKernel` passed to `generic_filter`.

- `_get_generic_filter_red` implements a filter based on a reduction over a local neighborhood [cupyx/scipy/ndimage/_filters_generic.py:34-37]().
- `_get_generic_filter_raw` allows users to provide custom C++ logic for the filter operation [cupyx/scipy/ndimage/_filters_generic.py:133-136]().

**Sources**: [cupyx/scipy/ndimage/_filters_generic.py:34-64](), [cupyx/scipy/ndimage/_filters_generic.py:133-155]()

## Usage Workflow

### Step-by-Step Example: 2D Texture Fetch

```python
import cupy
from cupy.cuda import runtime
from cupy.cuda.texture import (
    ChannelFormatDescriptor, CUDAarray,
    ResourceDescriptor, TextureDescriptor, TextureObject
)

# 1. Create channel format descriptor (single-channel float32)
ch = ChannelFormatDescriptor(32, 0, 0, 0, runtime.cudaChannelFormatKindFloat)

# 2. Allocate CUDA array
width, height = 64, 32
cu_arr = CUDAarray(ch, width, height)

# 3. Copy data to CUDA array
input_data = cupy.random.random((height, width), dtype=cupy.float32)
cu_arr.copy_from(input_data)

# 4. Create descriptors
res_desc = ResourceDescriptor(runtime.cudaResourceTypeArray, cuArr=cu_arr)
tex_desc = TextureDescriptor(
    addressModes=(runtime.cudaAddressModeClamp, runtime.cudaAddressModeClamp),
    filterMode=runtime.cudaFilterModePoint,
    readMode=runtime.cudaReadModeElementType,
    normalizedCoords=0
)

# 5. Create texture object and use in RawKernel
tex_obj = TextureObject(res_desc, tex_desc)
```

**Sources**: [tests/cupy_tests/cuda_tests/test_texture.py:174-263]()

## Limitations and Constraints

- **Mipmap Arrays**: Not currently supported [cupy/cuda/texture.pyx:108, 119-122]().
- **ROCm/HIP**: Support is not yet ready for production use [tests/cupy_tests/cuda_tests/test_texture.py:13-15]().
- **Memory Pool**: CUDA arrays are allocated outside the standard CuPy memory pool [cupy/cuda/texture.pyx:277-280]().
- **Contiguity**: Data passed to `copy_from` must be C-contiguous or will be made so internally [cupy/cuda/texture.pyx:478-486]().

**Sources**: [cupy/cuda/texture.pyx:108-122](), [cupy/cuda/texture.pyx:277-280](), [tests/cupy_tests/cuda_tests/test_texture.py:13-15]()

---

# Page: CUB and cuTENSOR Library Integration

# CUB and cuTENSOR Library Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/_core/_accelerator.pxd](cupy/_core/_accelerator.pxd)
- [cupy/_core/_accelerator.pyx](cupy/_core/_accelerator.pyx)
- [cupy/cuda/cub.pxd](cupy/cuda/cub.pxd)
- [cupy/cuda/cub.pyx](cupy/cuda/cub.pyx)
- [cupy/cuda/cupy_cub.cu](cupy/cuda/cupy_cub.cu)
- [cupy/cuda/cupy_cub.h](cupy/cuda/cupy_cub.h)
- [cupy/cuda/device.pxd](cupy/cuda/device.pxd)
- [cupy/cuda/device.pyx](cupy/cuda/device.pyx)
- [cupy/linalg/_einsum.py](cupy/linalg/_einsum.py)
- [cupy/linalg/_einsum_cutn.py](cupy/linalg/_einsum_cutn.py)
- [cupy_backends/cuda/cupy_cusparse.h](cupy_backends/cuda/cupy_cusparse.h)
- [cupy_backends/cuda/cupy_cutensor.h](cupy_backends/cuda/cupy_cutensor.h)
- [cupy_backends/cuda/libs/cusparse.pxd](cupy_backends/cuda/libs/cusparse.pxd)
- [cupy_backends/cuda/libs/cusparse.pyx](cupy_backends/cuda/libs/cusparse.pyx)
- [cupy_backends/cuda/libs/cutensor.pxd](cupy_backends/cuda/libs/cutensor.pxd)
- [cupy_backends/cuda/libs/cutensor.pyx](cupy_backends/cuda/libs/cutensor.pyx)
- [cupy_backends/cupy_profiler.h](cupy_backends/cupy_profiler.h)
- [cupy_backends/cupy_sparse.h](cupy_backends/cupy_sparse.h)
- [cupy_backends/hip/cupy_hipsparse.h](cupy_backends/hip/cupy_hipsparse.h)
- [cupy_backends/stub/cupy_cusparse.h](cupy_backends/stub/cupy_cusparse.h)
- [cupyx/cutensor.pyx](cupyx/cutensor.pyx)
- [cupyx/tools/_hipsparse_stub_mapper.py](cupyx/tools/_hipsparse_stub_mapper.py)
- [examples/cutensor/contraction.py](examples/cutensor/contraction.py)
- [examples/cutensor/elementwise_binary.py](examples/cutensor/elementwise_binary.py)
- [examples/cutensor/elementwise_trinary.py](examples/cutensor/elementwise_trinary.py)
- [examples/cutensor/reduction.py](examples/cutensor/reduction.py)
- [tests/cupy_tests/cuda_tests/test_device.py](tests/cupy_tests/cuda_tests/test_device.py)
- [tests/cupyx_tests/test_cutensor.py](tests/cupyx_tests/test_cutensor.py)

</details>



## Purpose and Scope

This page documents CuPy's integration with NVIDIA's high-performance acceleration libraries: **CUB** (delivered via the CCCL submodule) and **cuTENSOR**. These integrations provide highly optimized GPU primitives for reductions, scans, tensor contractions, and element-wise operations that outperform generic kernels.

The integration serves as an accelerator backend in CuPy's hierarchical dispatch system, where CuPy first attempts to use CUB or cuTENSOR for compatible operations before falling back to its internal `ReductionKernel` or `ElementwiseKernel` frameworks.

This page covers:
- **CUB Integration:** High-performance reductions, scans, and histograms.
- **Accelerator Dispatch:** The `get_routine_accelerators` system.
- **cuTENSOR Integration:** Multi-dimensional tensor contractions and binary/trinary element-wise operations.

---

## Accelerator Dispatch System

CuPy uses a centralized dispatch mechanism to select the most efficient backend for mathematical routines. This is managed via `cupy._core._accelerator`.

### Dispatch Logic

When a routine like `sum()` or `matmul()` is called, CuPy checks the global accelerator settings. Users can control this via `cupy._core._accelerator.set_reduction_accelerators()` and `set_routine_accelerators()`.

| Accelerator Constant | Library | Purpose |
| :--- | :--- | :--- |
| `ACCELERATOR_CUB` | CUB | Reductions, Scans, Histograms |
| `ACCELERATOR_CUTENSOR` | cuTENSOR | Tensor Contractions, Reductions, Element-wise |
| `ACCELERATOR_CUTENSORNET` | cuTensorNet | Large-scale tensor network contractions |

**Sources:** [cupy/_core/_accelerator.pyx:1-50](), [cupy/linalg/_einsum_cutn.py:83-86](), [cupy/linalg/_einsum.py:10-15]()

---

## CUB Library Integration

CUB (CUDA Unbound) provides state-of-the-art GPU primitives. CuPy integrates CUB via the `cupy.cuda.cub` module, which wraps C++ templates into a unified Python interface.

### Component Structure

```mermaid
graph TB
    subgraph "Python Layer"
        A["cupy.sum() / cupy.cumsum()"]
        B["cub_reduction()"]
        C["cub_scan()"]
    end
    
    subgraph "Cython Wrapper (cupy/cuda/cub.pyx)"
        D["device_reduce()"]
        E["device_segmented_reduce()"]
        F["device_scan()"]
        G["device_histogram_even()"]
    end
    
    subgraph "C++ Layer (cupy/cuda/cupy_cub.cu)"
        H["cub_device_reduce"]
        I["cub_device_scan"]
        J["cub_device_histogram_even"]
    end
    
    subgraph "Native Library (CCCL/CUB or hipCUB)"
        K["cub::DeviceReduce"]
        L["cub::DeviceScan"]
        M["cub::DeviceHistogram"]
    end
    
    A --> B
    B --> D
    B --> E
    C --> F
    D --> H
    F --> I
    G --> J
    H --> K
    I --> L
    J --> M
```

**Sources:** [cupy/cuda/cub.pyx:1-15](), [cupy/cuda/cupy_cub.cu:4-21](), [cupy/cuda/cupy_cub.h:28-37]()

### CUB Operation Mapping

CUB operations are exposed through an enumeration mapping high-level CuPy calls to C++ primitives:

| Constant | Value | CUB Function |
| :--- | :--- | :--- |
| `CUPY_CUB_SUM` | 0 | `DeviceReduce::Sum` |
| `CUPY_CUB_MIN` | 1 | `DeviceReduce::Min` |
| `CUPY_CUB_MAX` | 2 | `DeviceReduce::Max` |
| `CUPY_CUB_ARGMIN` | 3 | `DeviceReduce::ArgMin` |
| `CUPY_CUB_ARGMAX` | 4 | `DeviceReduce::ArgMax` |
| `CUPY_CUB_CUMSUM` | 5 | `DeviceScan::InclusiveSum` |
| `CUPY_CUB_PROD` | 7 | `DeviceReduce::Reduce (Multiplication)` |

**Sources:** [cupy/cuda/cupy_cub.h:4-11](), [cupy/cuda/cub.pyx:160-164]()

### Reduction Implementation

CUB reductions handle two primary cases:
1. **Full Reduction:** Reducing an entire array to a single value via `device_reduce`. [cupy/cuda/cub.pyx:137-211]()
2. **Segmented Reduction:** Reducing along specific axes of a multi-dimensional array via `device_segmented_reduce`. [cupy/cuda/cub.pyx:214-275]()

For `argmin` and `argmax`, CUB returns a `KeyValuePair`. CuPy manages the alignment and extraction of these keys (indices) to match NumPy's expected output. For complex types, the key-value pair size is calculated based on alignment requirements. [cupy/cuda/cub.pyx:172-182]()

---

## cuTENSOR Integration

cuTENSOR is NVIDIA's library for high-performance tensor operations. It is integrated into CuPy via `cupyx.cutensor`.

### Handle and Descriptor Management

cuTENSOR operations require complex setup, including tensor descriptors and plan preferences. CuPy manages these through the `CutensorHandle` class, which caches descriptors to minimize overhead.

```mermaid
graph LR
    subgraph "cuTENSOR Entities (cupyx/cutensor.pyx)"
        H["CutensorHandle"]
        TD["TensorDescriptor"]
        OD["OperationDescriptor"]
        P["Plan"]
    end

    subgraph "Resource Caching"
        H -- "_tensor_descriptors" --> TD
        H -- "_plans" --> P
    end

    subgraph "Backend Execution (cupy_backends/cuda/libs/cutensor.pyx)"
        P -- "cutensorContract" --> Contract["Native Contraction"]
        P -- "cutensorReduce" --> Reduce["Native Reduction"]
    end
```

**Sources:** [cupyx/cutensor.pyx:35-62](), [cupyx/cutensor.pyx:88-111](), [cupyx/cutensor.pyx:118-174]()

### Supported Operations

1. **Tensor Contraction:** Generalization of matrix multiplication to N-dimensional tensors. [cupyx/cutensor.pyx:160-169]()
2. **Reduction:** High-dimensional reductions with support for complex axis permutations. [cupyx/cutensor.pyx:150-159]()
3. **Element-wise:** Optimized binary and trinary operations (e.g., $D = \alpha A + \beta B + \gamma C$). [cupyx/cutensor.pyx:129-149]()

### Availability and Device Support

cuTENSOR integration requires Pascal architecture (Compute Capability 6.0) or newer. Availability is checked per-routine via `check_availability`. [cupyx/cutensor.pyx:26-32](), [cupyx/cutensor.pyx:75-80]()

---

## Memory and Data Flow

Both CUB and cuTENSOR require temporary workspace memory on the GPU. CuPy handles this by:
1. Querying the library for the required workspace size. [cupy/cuda/cub.pyx:188-189](), [cupy_backends/cuda/libs/cusparse.pyx:89-96]()
2. Allocating memory from CuPy's internal memory pool using `memory.alloc`. [cupy/cuda/cub.pyx:190](), [cupy/cuda/device.pyx:233-240]()
3. Passing the workspace pointer to the execution kernel. [cupy/cuda/cub.pyx:191]()

### Complex Number Support

CUB's default behavior for complex numbers is extended in `cupy_cub.cu` by providing custom `numeric_limits` specializations for `thrust::complex<float>` and `thrust::complex<double>`. This ensures that lexical ordering and infinity/lowest values are correctly handled during reductions. [cupy/cuda/cupy_cub.cu:35-85]()

### HIP/ROCm Compatibility

For AMD GPUs, CuPy uses **hipCUB** as a drop-in replacement for CUB. The mapping is handled in `cupy_cub.cu` using macros to switch between `cub::` and `hipcub::` namespaces. [cupy/cuda/cupy_cub.cu:14-21](), [cupy/cuda/cupy_cub.cu:152-154]()

---

## Implementation Summary Table

| Feature | Implementation Path | File References |
| :--- | :--- | :--- |
| **CUB Reductions** | `cupy.cuda.cub.device_reduce` | [cupy/cuda/cub.pyx:137-211]() |
| **CUB Scans** | `cupy.cuda.cub.device_scan` | [cupy/cuda/cub.pyx:334-364]() |
| **CUB Histograms** | `cupy.cuda.cub.device_histogram_even` | [cupy/cuda/cub.pyx:396-419]() |
| **cuTENSOR Handle** | `cupyx.cutensor.CutensorHandle` | [cupyx/cutensor.pyx:35-71]() |
| **cuTENSOR Descriptors**| `cupyx.cutensor.TensorDescriptor` | [cupyx/cutensor.pyx:88-111]() |
| **Device Handles** | `cupy.cuda.device.Device` | [cupy/cuda/device.pyx:125-156]() |

**Sources:** [cupy/cuda/cub.pyx:1-419](), [cupyx/cutensor.pyx:1-174](), [cupy/cuda/device.pyx:125-240]()

---

# Page: JIT Kernel Authoring

# JIT Kernel Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/_core/__init__.py](cupy/_core/__init__.py)
- [cupy/_core/include/cupy/atomics.cuh](cupy/_core/include/cupy/atomics.cuh)
- [cupy/_core/include/cupy/bfloat16.cuh](cupy/_core/include/cupy/bfloat16.cuh)
- [cupy/_core/include/cupy/carray.cuh](cupy/_core/include/cupy/carray.cuh)
- [cupy/_core/include/cupy/float16.cuh](cupy/_core/include/cupy/float16.cuh)
- [cupy/_core/include/cupy/hip_workaround.cuh](cupy/_core/include/cupy/hip_workaround.cuh)
- [cupy/_functional/vectorize.py](cupy/_functional/vectorize.py)
- [cupyx/jit/__init__.py](cupyx/jit/__init__.py)
- [cupyx/jit/_builtin_funcs.py](cupyx/jit/_builtin_funcs.py)
- [cupyx/jit/_compile.py](cupyx/jit/_compile.py)
- [cupyx/jit/_cuda_typerules.py](cupyx/jit/_cuda_typerules.py)
- [cupyx/jit/_cuda_types.py](cupyx/jit/_cuda_types.py)
- [cupyx/jit/_interface.py](cupyx/jit/_interface.py)
- [cupyx/jit/_internal_types.py](cupyx/jit/_internal_types.py)
- [cupyx/jit/cg.py](cupyx/jit/cg.py)
- [cupyx/jit/cub.py](cupyx/jit/cub.py)
- [cupyx/jit/thrust.py](cupyx/jit/thrust.py)
- [docs/source/reference/kernel.rst](docs/source/reference/kernel.rst)
- [examples/custom_struct/README.md](examples/custom_struct/README.md)
- [examples/custom_struct/builtin_vectors.py](examples/custom_struct/builtin_vectors.py)
- [examples/custom_struct/complex_struct.py](examples/custom_struct/complex_struct.py)
- [examples/custom_struct/packed_matrix.py](examples/custom_struct/packed_matrix.py)
- [install/cupy_builder/_environment.py](install/cupy_builder/_environment.py)
- [tests/cupy_tests/core_tests/test_function.py](tests/cupy_tests/core_tests/test_function.py)
- [tests/cupy_tests/core_tests/test_userkernel.py](tests/cupy_tests/core_tests/test_userkernel.py)
- [tests/cupy_tests/functional_tests/test_vectorize.py](tests/cupy_tests/functional_tests/test_vectorize.py)
- [tests/cupyx_tests/jit_tests/test_cooperative_groups.py](tests/cupyx_tests/jit_tests/test_cooperative_groups.py)
- [tests/cupyx_tests/jit_tests/test_cub.py](tests/cupyx_tests/jit_tests/test_cub.py)
- [tests/cupyx_tests/jit_tests/test_raw.py](tests/cupyx_tests/jit_tests/test_raw.py)
- [tests/cupyx_tests/jit_tests/test_thrust.py](tests/cupyx_tests/jit_tests/test_thrust.py)

</details>



The `cupyx.jit` module provides a Just-In-Time (JIT) transpiler that converts Python source code into high-performance CUDA C++ kernels. This system allows developers to write custom GPU kernels using Python syntax while leveraging low-level CUDA features such as shared memory, atomic operations, warp shuffles, and Cooperative Groups.

## Architecture and Data Flow

The JIT pipeline transforms a Python function into a compiled kernel through several stages: AST parsing, type inference, transpilation to C++, and compilation via NVRTC or NVCC.

**JIT Transpilation Pipeline**

```mermaid
flowchart TD
    subgraph "Python Space"
        Func["@jit.rawkernel\ndef my_func(a, b):"]
        AST["ast.parse(Source)"]
    end

    subgraph "cupyx.jit Engine"
        Typer["_cuda_typerules.get_ctype_from_scalar"]
        Transpiler["_compile.transpile()"]
        TypeInf["Type Inference & Validation"]
        CodeGen["C++ Code Generation"]
    end

    subgraph "CUDA Backend"
        NVRTC["NVRTC / NVCC"]
        Binary["cubin / PTX"]
        Function["cupy.cuda.function.Function"]
    end

    Func --> AST
    AST --> Transpiler
    Transpiler --> TypeInf
    TypeInf --> Typer
    TypeInf --> CodeGen
    CodeGen --> NVRTC
    NVRTC --> Binary
    Binary --> Function
```

Sources: [cupyx/jit/_compile.py:191-205](), [cupyx/jit/_interface.py:48-62](), [cupyx/jit/_interface.py:117-122]()

## Core Components

### `rawkernel` Decorator
The `jit.rawkernel` decorator converts a Python function into a `_JitRawKernel` object [cupyx/jit/_interface.py:48-54](). Compilation is deferred until the first call, at which point argument types are inferred from the `cupy.ndarray` or scalar inputs [cupyx/jit/_interface.py:85-94](). The resulting kernel is cached in `_cache` to speed up subsequent calls with the same argument types [cupyx/jit/_interface.py:60-61]().

### Type System
The transpiler maps Python/NumPy types to CUDA C++ types via `cupyx.jit._cuda_types`.
- **Scalar**: Maps to standard C++ types (e.g., `float`, `int`, `double`) [cupyx/jit/_cuda_types.py:49-60]().
- **CArray**: Represents a `cupy.ndarray` in the kernel. It maps to the `CArray` C++ template in `cupy/carray.cuh` [cupy/_core/include/cupy/carray.cuh:228-242](), providing metadata like `.ndim`, `.size`, and `.shape` [cupyx/jit/_cuda_types.py:119-142]().
- **Pointers**: Managed via `PointerBase` and `CArrayIterator` for iterator-based algorithms used in Thrust or CUB [cupyx/jit/_cuda_types.py:90-116](), [cupyx/jit/_cuda_types.py:200-208]().

Sources: [cupyx/jit/_cuda_types.py:1-213](), [cupyx/jit/_interface.py:85-94](), [cupy/_core/include/cupy/carray.cuh:228-242]()

## Built-in CUDA Intrinsics

CuPy's JIT provides Pythonic access to CUDA hardware features and intrinsics.

### Threading and Grid Constants
Standard CUDA variables are available as built-ins:
- `threadIdx`, `blockDim`, `blockIdx`, `gridDim`, `warpsize` [cupyx/jit/__init__.py:3-7]().
- `grid(n)` and `gridsize(n)`: Helper functions for 1D/2D/3D grid indexing that simplify calculating global thread IDs [cupyx/jit/_builtin_funcs.py:24-25](), [tests/cupyx_tests/jit_tests/test_raw.py:16-54]().

### Memory and Synchronization
- `shared_memory(dtype, size, alignment=None)`: Allocates static or dynamic shared memory [cupyx/jit/_builtin_funcs.py:202-205]().
- `syncthreads()`: Barrier synchronization for all threads in a block [cupyx/jit/_builtin_funcs.py:152-165]().
- `syncwarp(mask)`: Synchronization within a warp, with optional mask [cupyx/jit/_builtin_funcs.py:168-183]().

### Atomic Operations
Atomic functions ensure thread-safe updates to global or shared memory:
- `atomic_add`, `atomic_sub`, `atomic_exch`, `atomic_min`, `atomic_max`, `atomic_inc`, `atomic_dec`, `atomic_cas`, `atomic_and`, `atomic_or`, `atomic_xor` [cupyx/jit/__init__.py:13-23]().

### Warp Shuffle
Warp-level primitives for high-speed data exchange without shared memory:
- `shfl_sync`, `shfl_up_sync`, `shfl_down_sync`, `shfl_xor_sync` [cupyx/jit/__init__.py:27-30]().

Sources: [cupyx/jit/_builtin_funcs.py:1-205](), [cupyx/jit/__init__.py:1-34]()

## Advanced Library Integration

### Cooperative Groups (`cupyx.jit.cg`)
The JIT supports CUDA Cooperative Groups for flexible thread synchronization and asynchronous data movement.
- `this_grid()` and `this_thread_block()`: Access group handles [cupyx/jit/cg.py:13-14]().
- `memcpy_async()`: Leverages hardware-accelerated asynchronous memory copies [cupyx/jit/cg.py:14]().
- Calling `.sync()` on a grid group automatically enables the cooperative launch API in the compiler [cupyx/jit/cg.py:82-85]().

### CUB and Thrust Integration
CuPy exposes CUB block/warp algorithms and Thrust parallel primitives within JIT kernels.

**Thrust Interface**
The `cupyx.jit.thrust` module allows calling Thrust functions directly on `CArray` iterators [cupyx/jit/thrust.py:118-128]().
- **Algorithms**: `count`, `adjacent_difference`, `binary_search`, `copy`, `equal`, `exclusive_scan`, `inclusive_scan`, `reduce`, `sort` [cupyx/jit/thrust.py:69-206]().
- **Execution Policies**: `thrust.device`, `thrust.host`, `thrust.seq` [cupyx/jit/thrust.py:64-66]().
- Functions in this module automatically add required headers like `<thrust/execution_policy.h>` and switch the backend to `nvcc` [cupyx/jit/thrust.py:12-16]().

**Entity Mapping: JIT to C++**

```mermaid
classDiagram
    class PythonJIT {
        +jit.rawkernel()
        +jit.shared_memory()
        +jit.thrust.sort()
        +jit.cg.this_grid()
    }
    class InternalTranspiler {
        +_compile.transpile()
        +_internal_types.Data
        +_cuda_types.CArray
    }
    class CUDA_CPP {
        +__global__
        +__shared__
        +thrust::sort()
        +cooperative_groups::grid_group
    }

    PythonJIT --> InternalTranspiler : AST Analysis
    InternalTranspiler --> CUDA_CPP : Code Generation
```

Sources: [cupyx/jit/thrust.py:1-206](), [tests/cupyx_tests/jit_tests/test_thrust.py:13-180](), [cupyx/jit/cg.py:1-224](), [cupyx/jit/_compile.py:155-183]()

## Compilation Control and Options

The `Generated` class in `_compile.py` manages the state of the transpilation process, including required headers and compiler flags [cupyx/jit/_compile.py:155-175]().

- **Backend Selection**: Defaults to `nvrtc` but switches to `nvcc` when using Thrust or certain CUB features that require full compiler support [cupyx/jit/_compile.py:176-182](), [cupyx/jit/thrust.py:16]().
- **Jitify**: Can be enabled to resolve complex headers (like CUB/libcudacxx) at runtime [cupyx/jit/_compile.py:182-183]().
- **Loop Unrolling**: `jit.range` supports an `unroll` parameter which injects `#pragma unroll` into the generated C++ [cupyx/jit/_builtin_funcs.py:24-50]().
- **C++ Standard**: The compiler is hardcoded to use `--std=c++17` [cupyx/jit/_compile.py:173]().

Sources: [cupyx/jit/_compile.py:155-190](), [cupyx/jit/_builtin_funcs.py:22-109](), [cupyx/jit/_interface.py:114-123]()

---

# Page: Mathematical Operations

# Mathematical Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/_core/_routines_indexing.pyx](cupy/_core/_routines_indexing.pyx)
- [cupy/_core/_routines_math.pyx](cupy/_core/_routines_math.pyx)
- [cupy/_core/_routines_sorting.pyx](cupy/_core/_routines_sorting.pyx)
- [cupy/_core/_routines_statistics.pyx](cupy/_core/_routines_statistics.pyx)
- [cupy/_core/numpy_allocator.pyx](cupy/_core/numpy_allocator.pyx)
- [cupy/_math/misc.py](cupy/_math/misc.py)
- [cupy/_statistics/meanvar.py](cupy/_statistics/meanvar.py)
- [cupy/_util.pyx](cupy/_util.pyx)
- [docs/source/reference/environment.rst](docs/source/reference/environment.rst)
- [docs/source/reference/math.rst](docs/source/reference/math.rst)
- [tests/cupy_tests/core_tests/fusion_tests/test_routines.py](tests/cupy_tests/core_tests/fusion_tests/test_routines.py)
- [tests/cupy_tests/core_tests/test_bfloat16.py](tests/cupy_tests/core_tests/test_bfloat16.py)
- [tests/cupy_tests/core_tests/test_ndarray_elementwise_op.py](tests/cupy_tests/core_tests/test_ndarray_elementwise_op.py)
- [tests/cupy_tests/core_tests/test_ndarray_unary_op.py](tests/cupy_tests/core_tests/test_ndarray_unary_op.py)
- [tests/cupy_tests/logic_tests/test_ops.py](tests/cupy_tests/logic_tests/test_ops.py)
- [tests/cupy_tests/math_tests/test_arithmetic.py](tests/cupy_tests/math_tests/test_arithmetic.py)
- [tests/cupy_tests/math_tests/test_explog.py](tests/cupy_tests/math_tests/test_explog.py)
- [tests/cupy_tests/math_tests/test_floating.py](tests/cupy_tests/math_tests/test_floating.py)
- [tests/cupy_tests/math_tests/test_misc.py](tests/cupy_tests/math_tests/test_misc.py)
- [tests/cupy_tests/math_tests/test_rounding.py](tests/cupy_tests/math_tests/test_rounding.py)
- [tests/cupy_tests/math_tests/test_window.py](tests/cupy_tests/math_tests/test_window.py)
- [tests/cupy_tests/statistics_tests/test_meanvar.py](tests/cupy_tests/statistics_tests/test_meanvar.py)

</details>



This page documents the mathematical operations available in CuPy, which provide GPU-accelerated implementations of NumPy-compatible mathematical functions. CuPy's mathematical operations are built on top of the core array system and utilize a sophisticated dispatch mechanism to leverage optimized libraries like CUB, cuTENSOR, and cuFFT for maximum performance.

## Overview and Dispatch Architecture

CuPy's mathematical operations employ a hierarchical dispatch system that automatically selects the most efficient implementation based on the operation type, array properties, and available accelerators. This architecture ensures optimal performance while maintaining NumPy compatibility.

**Mathematical Operation Dispatch Flow**
```mermaid
flowchart TD
    UserOp["User Operation<br/>(e.g., cupy.sum, cupy.fft.fft)"]
    UserOp --> DispatchLayer["Operation Dispatch Layer"]
    
    DispatchLayer --> CheckAccel{"Check Available<br/>Accelerators<br/>(CUPY_ACCELERATORS)"}
    
    CheckAccel -->|"CUB Available"| CUBPath["cupy.cuda.cub<br/>cub_reduction()"]
    CheckAccel -->|"cuTENSOR Available"| TensorPath["cupyx.cutensor<br/>_try_reduction_routine()"]
    CheckAccel -->|"cuFFT Available"| FFTPath["cupy.fft<br/>Plan Management"]
    CheckAccel -->|"No Accelerator"| FallbackPath["Custom Kernel Path"]
    
    CUBPath --> CUBImpl["CUB Device/Segmented<br/>Primitives"]
    TensorPath --> TensorImpl["cuTENSOR API"]
    FFTPath --> FFTImpl["cuFFT Exec Functions"]
    FallbackPath --> CustomImpl["ElementwiseKernel<br/>ReductionKernel"]
    
    CUBImpl --> Result["GPU Execution"]
    TensorImpl --> Result
    FFTImpl --> Result
    CustomImpl --> Result
```
Sources: [docs/source/reference/environment.rst:92-98](), [cupy/_core/_routines_math.pyx:88-128](), [cupy/_core/_routines_statistics.pyx:27-66]()

### Mathematical Operation Categories

CuPy's mathematical operations are organized into four main categories, each leveraging specific hardware accelerators:

| Category | Description | Key Components | See Page |
|----------|-------------|----------------|----------|
| **Reduction Operations** | Aggregate operations across array dimensions | `sum()`, `prod()`, `min()`, `max()`, `mean()` | [Reduction Operations](#4.1) |
| **FFT Operations** | Fast Fourier Transform and related operations | `fft()`, `ifft()`, `rfft()`, `irfft()` | [FFT (Fast Fourier Transform)](#4.2) |
| **Element-wise / ufuncs** | Operations applied element-by-element | `add()`, `sin()`, `exp()`, `clip()`, `sqrt()` | [Element-wise and Universal Functions](#4.3) |
| **Linear Algebra** | Matrix products and decompositions | `dot()`, `matmul()`, `svd()`, `inv()` | [Linear Algebra](#4.4) |

Sources: [docs/source/reference/math.rst:1-197](), [cupy/_math/misc.py:1-260]()

## Reduction Operations Overview

Reduction operations compute aggregates across specified dimensions of an array. CuPy implements a hierarchical dispatch system that checks for `CUB` or `cuTENSOR` accelerators before falling back to native `ReductionKernel` implementations.

**Code-to-System Mapping: Reduction Dispatch**
```mermaid
graph LR
    subgraph "Python API Space"
        sum["cupy.sum()"]
        max["cupy.max()"]
        mean["cupy.mean()"]
    end

    subgraph "Core Dispatch (Cython)"
        math_pyx["cupy/_core/_routines_math.pyx"]
        stats_pyx["cupy/_core/_routines_statistics.pyx"]
    end

    subgraph "Backend Space"
        cub["cupy.cuda.cub.cub_reduction"]
        cutensor["cupyx.cutensor._try_reduction_routine"]
        native["cupy._core._reduction.ReductionKernel"]
    end

    sum --> math_pyx
    max --> stats_pyx
    mean --> stats_pyx

    math_pyx --> cub
    math_pyx --> cutensor
    stats_pyx --> cub
    stats_pyx --> native
```
Sources: [cupy/_core/_routines_math.pyx:109-129](), [cupy/_core/_routines_statistics.pyx:27-45](), [cupy/_core/_routines_statistics.pyx:128-171]()

### Key Reduction Functions

CuPy provides the following reduction operations, with automatic dispatch:

| Operation | Implementation Function | Accelerator Support |
|-----------|-------------------------|---------------------|
| Sum | `_ndarray_sum` | CUB, cuTENSOR |
| Product | `_ndarray_prod` | CUB, cuTENSOR |
| Min / Max | `_ndarray_min` / `_ndarray_max` | CUB, cuTENSOR |
| Mean | `_ndarray_mean` | CUB, cuTENSOR |
| Argmin / Argmax | `_ndarray_argmin` / `_ndarray_argmax` | CUB |

Sources: [cupy/_core/_routines_math.pyx:88-129](), [cupy/_core/_routines_statistics.pyx:27-126]()

For detailed information on reduction operations, see [Reduction Operations](#4.1).

## Element-wise and Universal Functions

Universal functions (ufuncs) handle element-by-element operations. They support broadcasting and type resolution, including support for specialized types like `bfloat16` when `ml_dtypes` is available.

- **Arithmetic**: Standard operations like `add`, `multiply`, and `power` are implemented as ufuncs [tests/cupy_tests/math_tests/test_arithmetic.py:29-39]().
- **Miscellaneous**: Specialized ufuncs include `sqrt`, `cbrt`, `square`, and `sign` [cupy/_math/misc.py:183-242]().
- **Complex Numbers**: Functions like `real`, `imag`, and `conj` are handled as views or element-wise copies depending on the input dtype [cupy/_core/_routines_math.pyx:36-86]().
- **Fusion**: The `cupy.fuse()` mechanism allows combining multiple ufuncs into a single kernel launch [cupy/_math/misc.py:174-178]().

For details on ufunc implementation and fusion, see [Element-wise and Universal Functions](#4.3).

## FFT (Fast Fourier Transform)

FFT operations in CuPy primarily wrap the **cuFFT** library. The system manages a plan cache to reuse execution plans and supports multi-GPU configurations.

- **Implementation**: Wraps cuFFT execution functions (e.g., `cufftExecC2C`).
- **Compatibility**: Drop-in replacements for `numpy.fft` and `scipy.fft` are provided via `cupy.fft` and `cupyx.scipy.fft` [cupy/_math/misc.py:96-97]().
- **Convolution**: The `convolve` function can automatically select between direct and FFT-based methods [cupy/_math/misc.py:25-35]().

For details on FFT management and multi-GPU support, see [FFT (Fast Fourier Transform)](#4.2).

## Linear Algebra

CuPy's linear algebra module integrates with high-performance NVIDIA/AMD libraries for matrix math.

- **Matrix Products**: `dot` and `matmul` operations utilize `cuBLAS` or optimized internal kernels like `_dot_kernel` [cupy/_math/misc.py:14-22]().
- **Decompositions**: SVD, QR, and Cholesky decompositions are implemented via `cuSOLVER`.
- **Einsum**: High-performance tensor contractions are available with `cuTensorNet` integration.

For details on backend integration and solver performance, see [Linear Algebra](#4.4).

## Miscellaneous Operations

CuPy also provides optimized implementations for various specialized mathematical tasks:
- **Clipping**: `cupy.clip` provides efficient value range limiting, integrated with the fusion system [cupy/_math/misc.py:149-178]().
- **Scanning**: Operations like `cumsum` and `cumprod` are implemented using hierarchical scan primitives [cupy/_core/_routines_math.pyx:131-136]().
- **Interpolation**: 1D linear interpolation is provided via `cupy.interp` [docs/source/reference/math.rst:196]().

Sources: [cupy/_math/misc.py:149-178](), [cupy/_core/_routines_math.pyx:131-136]()

---

# Page: Reduction Operations

# Reduction Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/_core/_cub_reduction.pyx](cupy/_core/_cub_reduction.pyx)
- [cupy/_core/_dtype.pxd](cupy/_core/_dtype.pxd)
- [cupy/_core/_dtype.pyx](cupy/_core/_dtype.pyx)
- [cupy/_core/_fusion_trace.pyx](cupy/_core/_fusion_trace.pyx)
- [cupy/_core/_kernel.pxd](cupy/_core/_kernel.pxd)
- [cupy/_core/_kernel.pyx](cupy/_core/_kernel.pyx)
- [cupy/_core/_reduction.pyx](cupy/_core/_reduction.pyx)
- [cupy/_core/_scalar.pxd](cupy/_core/_scalar.pxd)
- [cupy/_core/_scalar.pyx](cupy/_core/_scalar.pyx)
- [cupy/_core/include/cupy/structview.cuh](cupy/_core/include/cupy/structview.cuh)
- [cupy/_core/include/cupy/unstructured_void.cuh](cupy/_core/include/cupy/unstructured_void.cuh)
- [cupy/_manipulation/basic.py](cupy/_manipulation/basic.py)
- [cupy/_math/sumprod.py](cupy/_math/sumprod.py)
- [cupy/_sorting/sort.py](cupy/_sorting/sort.py)
- [cupy/cuda/common.pxd](cupy/cuda/common.pxd)
- [cupy/cuda/common.pyx](cupy/cuda/common.pyx)
- [cupy/cuda/cub.pxd](cupy/cuda/cub.pxd)
- [cupy/cuda/cub.pyx](cupy/cuda/cub.pyx)
- [cupy/cuda/cupy_cub.cu](cupy/cuda/cupy_cub.cu)
- [cupy/cuda/cupy_cub.h](cupy/cuda/cupy_cub.h)
- [cupy/cuda/cupy_thrust.cu](cupy/cuda/cupy_thrust.cu)
- [cupy/cuda/cupy_thrust.h](cupy/cuda/cupy_thrust.h)
- [cupy/cuda/thrust.pyx](cupy/cuda/thrust.pyx)
- [tests/cupy_tests/core_tests/test_ndarray_reduction.py](tests/cupy_tests/core_tests/test_ndarray_reduction.py)
- [tests/cupy_tests/core_tests/test_structured.py](tests/cupy_tests/core_tests/test_structured.py)
- [tests/cupy_tests/creation_tests/test_basic.py](tests/cupy_tests/creation_tests/test_basic.py)
- [tests/cupy_tests/math_tests/test_sumprod.py](tests/cupy_tests/math_tests/test_sumprod.py)
- [tests/cupy_tests/random_tests/test_permutations.py](tests/cupy_tests/random_tests/test_permutations.py)
- [tests/cupy_tests/sorting_tests/test_search.py](tests/cupy_tests/sorting_tests/test_search.py)
- [tests/cupy_tests/sorting_tests/test_sort.py](tests/cupy_tests/sorting_tests/test_sort.py)

</details>



## Purpose and Scope

This document describes CuPy's reduction operation system, which implements operations like `sum`, `prod`, `max`, `min`, `mean`, `var`, `std`, `argmax`, and `argmin`. These operations reduce arrays along specified axes using a hierarchical dispatch mechanism that prioritizes optimized NVIDIA/AMD libraries (CUB/hipCUB and cuTENSOR) before falling back to custom CUDA kernels.

For element-wise operations and universal functions, see [Element-wise and Universal Functions](4.3). For scan operations (`cumsum`, `cumprod`), see the CUB integration in [CUB and cuTENSOR Library Integration](3.5).

## Overview of Reduction Operations

CuPy implements reduction operations on `cupy.ndarray` objects by dispatching to specialized routines.

| Operation | Description | CUB Support | cuTENSOR Support |
|-----------|-------------|-------------|------------------|
| `sum()` | Sum of array elements | Yes | Yes |
| `prod()` | Product of array elements | Yes | Yes |
| `max()` | Maximum value | Yes | Yes (real types only) |
| `min()` | Minimum value | Yes | Yes (real types only) |
| `argmax()` | Index of maximum value | Yes (full reduction) | No |
| `argmin()` | Index of minimum value | Yes (full reduction) | No |
| `mean()` | Arithmetic mean | Via sum | No |
| `var()` | Variance | Via sum | No |
| `std()` | Standard deviation | Via sum | No |

These operations support various configurations:
- **Full Reduction**: `arr.sum()` reduces the entire array to a scalar [tests/cupy_tests/math_tests/test_sumprod.py:26-28]().
- **Axis Reduction**: `arr.sum(axis=1)` reduces along a specific dimension [tests/cupy_tests/math_tests/test_sumprod.py:62-64]().
- **Multi-axis**: `arr.sum(axis=(0, 2))` reduces multiple dimensions simultaneously [tests/cupy_tests/math_tests/test_sumprod.py:123-125]().
- **Keep Dimensions**: `keepdims=True` preserves reduced axes as size-1 dimensions [tests/cupy_tests/math_tests/test_sumprod.py:32-34]().

**Sources:** [cupy/_math/sumprod.py:13-42](), [tests/cupy_tests/math_tests/test_sumprod.py:16-167]()

## Hierarchical Dispatch System

The dispatch system for reductions (e.g., in `_ndarray_max` or `_ndarray_min`) iterates through a list of available accelerators defined in `cupy._core._accelerator`.

Title: Reduction Dispatch Flow
```mermaid
flowchart TD
    User["User calls: arr.max(axis=1)"]
    Dispatch["_ndarray_max() / _ndarray_min()"]
    AccelLoop["Loop through _accelerator._routine_accelerators"]
    
    CheckCUB["Check ACCELERATOR_CUB"]
    CUBCall["cub.device_reduce()"]
    CUBResult{{"CUB returns result?"}}
    
    CheckCutensor["Check ACCELERATOR_CUTENSOR"]
    CutensorCall["cutensor._try_reduction_routine()"]
    CutensorResult{{"cuTENSOR returns result?"}}
    
    Fallback["Custom ReductionKernel fallback"]
    Return["Return result"]
    
    User --> Dispatch
    Dispatch --> AccelLoop
    AccelLoop --> CheckCUB
    CheckCUB --> CUBCall
    CUBCall --> CUBResult
    CUBResult -->|"None (incompatible)"| CheckCutensor
    CUBResult -->|"ndarray"| Return
    
    CheckCutensor --> CutensorCall
    CutensorCall --> CutensorResult
    CutensorResult -->|"None (incompatible)"| Fallback
    CutensorResult -->|"ndarray"| Return
    
    Fallback --> Return
```

The system prioritizes `ACCELERATOR_CUB` and `ACCELERATOR_CUTENSOR`. If an accelerator returns `None`, it implies the specific array shape, dtype, or axis configuration is not supported by that backend, and the loop continues to the next option or the fallback kernel.

**Sources:** [cupy/cuda/cub.pyx:137-164](), [tests/cupy_tests/math_tests/test_sumprod.py:9-11]()

## Accelerated Backends

### CUB / hipCUB Integration
CUB is utilized for high-performance reductions via `cupy.cuda.cub`. It provides `device_reduce` for global reductions and `device_scan` for prefix sums [cupy/cuda/cub.pyx:54-58]().
- **DType Support**: Supports standard numeric types including `float16` (depending on CUDA version) [cupy/cuda/cub.pyx:26-44]().
- **Complex Numbers**: CuPy provides custom operator specializations in `cupy_cub.cu` to support `thrust::complex` in CUB templates, handling lexical ordering for `max`/`min` [cupy/cuda/cupy_cub.cu:24-85]().
- **Arg-Reductions**: `argmax` and `argmin` use CUB's `KeyValuePair` to track indices during reduction [cupy/cuda/cub.pyx:172-182]().

### Thrust Integration
Thrust is primarily used for sorting and related search operations like `lexsort` and `argsort` [cupy/cuda/thrust.pyx:62-69]().
- **Custom Comparators**: `cupy_thrust.cu` defines `complex_less` and `real_less` to match NumPy's NaN-handling behavior (sorting NaNs to the end) [cupy/cuda/cupy_thrust.cu:58-123]().
- **Memory Management**: Thrust calls back into CuPy's memory pool via `cupy_malloc` and `cupy_free` to avoid external allocations [cupy/cuda/thrust.pyx:34-51]().

**Sources:** [cupy/cuda/cub.pyx:137-191](), [cupy/cuda/thrust.pyx:86-106](), [cupy/cuda/cupy_cub.cu:1-94](), [cupy/cuda/cupy_thrust.cu:31-55]()

## Large Array Handling

CuPy supports arrays exceeding the `INT32_MAX` limit (2^31 elements).
- **Indexing**: Core logic uses 64-bit indexing for large arrays [tests/cupy_tests/sorting_tests/test_search.py:90-93]().
- **CUB Limits**: While CUB's `int` parameters may impose limits, CuPy's `device_reduce` handles size checks and workspace allocation [cupy/cuda/cub.pyx:187-190]().
- **Validation**: Tests verify that `argmax` and `argmin` correctly handle indices beyond 2^32 [tests/cupy_tests/sorting_tests/test_search.py:168-174]().

**Sources:** [tests/cupy_tests/sorting_tests/test_search.py:90-93](), [tests/cupy_tests/creation_tests/test_basic.py:67-73](), [cupy/cuda/cub.pyx:187-190]()

## Scan Operations (Cumulative Reductions)

Scan operations (`cumsum`, `cumprod`) are implemented using CUB's prefix scan routines [cupy/cuda/cub.pyx:58]().
- **Identity Elements**: Operations replace `NaN` with identity (0 for sum, 1 for prod) for `nancumsum`/`nancumprod` variants.
- **Hierarchical Call**: `cupy.cuda.cub.device_scan` manages the workspace size query and kernel launch [cupy/cuda/cub.pyx:67-68]().

Title: Scan Execution Logic
```mermaid
flowchart LR
    CS["cumsum(a)"] --> CUBScan["cub.device_scan"]
    CUBScan --> WS["Get Workspace Size"]
    WS --> Alloc["memory.alloc(ws_size)"]
    Alloc --> Launch["cub_device_scan kernel"]
```

**Sources:** [cupy/cuda/cub.pyx:58-72](), [cupy/cuda/cupy_cub.h:28-37]()

## Implementation Details

### Kernel Generation
For custom reductions not handled by CUB/cuTENSOR, CuPy uses `_get_simple_elementwise_kernel_code` and related templates to generate specialized CUDA C++ kernels [cupy/_core/_kernel.pyx:78-107]().
- **Type Mapping**: `get_typename` maps NumPy dtypes to CUDA types (e.g., `complex128` to `thrust::complex<double>`) [cupy/_core/_scalar.pyx:14-29]().
- **Preamble**: Custom C++ code (preambles) can be injected for complex types or `float16` support [cupy/_core/_scalar.pyx:86-99]().

### Statistics
Statistical operations like `mean`, `var`, and `std` are built as composite operations:
- **Mean**: Calculated by performing a `sum` reduction followed by an element-wise division by the total count.
- **Precision**: `float16` reductions often use `float32` accumulators to maintain precision, as seen in `test_sum_axis2_float16` [tests/cupy_tests/math_tests/test_sumprod.py:88-95]().

**Sources:** [cupy/_core/_kernel.pyx:78-124](), [cupy/_core/_scalar.pyx:14-29](), [tests/cupy_tests/math_tests/test_sumprod.py:88-95]()

---

# Page: FFT (Fast Fourier Transform)

# FFT (Fast Fourier Transform)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pretest.yml](.github/workflows/pretest.yml)
- [.github/workflows/scripts/backport_reminder.py](.github/workflows/scripts/backport_reminder.py)
- [cupy/_core/_routines_manipulation.pyx](cupy/_core/_routines_manipulation.pyx)
- [cupy/_core/internal.pxd](cupy/_core/internal.pxd)
- [cupy/_core/internal.pyx](cupy/_core/internal.pyx)
- [cupy/_manipulation/tiling.py](cupy/_manipulation/tiling.py)
- [cupy/cuda/cufft.pxd](cupy/cuda/cufft.pxd)
- [cupy/cuda/cufft.pyx](cupy/cuda/cufft.pyx)
- [cupy/cuda/cupy_cufft.h](cupy/cuda/cupy_cufft.h)
- [cupy/cuda/memory_hook.pxd](cupy/cuda/memory_hook.pxd)
- [cupy/cuda/memory_hook.pyx](cupy/cuda/memory_hook.pyx)
- [cupy/cuda/pinned_memory.pyx](cupy/cuda/pinned_memory.pyx)
- [cupy/cuda/stream.pxd](cupy/cuda/stream.pxd)
- [cupy/fft/__init__.py](cupy/fft/__init__.py)
- [cupy/fft/_cache.pyx](cupy/fft/_cache.pyx)
- [cupy/fft/_callback.pyx](cupy/fft/_callback.pyx)
- [cupy/fft/_fft.py](cupy/fft/_fft.py)
- [cupy/linalg/_einsum_opt.py](cupy/linalg/_einsum_opt.py)
- [cupyx/scipy/fft/__init__.py](cupyx/scipy/fft/__init__.py)
- [cupyx/scipy/fft/_fft.py](cupyx/scipy/fft/_fft.py)
- [cupyx/scipy/fft/_fftlog.py](cupyx/scipy/fft/_fftlog.py)
- [cupyx/scipy/fft/_realtransforms.py](cupyx/scipy/fft/_realtransforms.py)
- [cupyx/scipy/fftpack/__init__.py](cupyx/scipy/fftpack/__init__.py)
- [cupyx/scipy/fftpack/_fft.py](cupyx/scipy/fftpack/_fft.py)
- [docs/source/_comparison_generator.py](docs/source/_comparison_generator.py)
- [docs/source/reference/fft.config.rst](docs/source/reference/fft.config.rst)
- [docs/source/reference/fft.rst](docs/source/reference/fft.rst)
- [docs/source/reference/fftpack.rst](docs/source/reference/fftpack.rst)
- [docs/source/reference/scipy.rst](docs/source/reference/scipy.rst)
- [docs/source/reference/scipy_fft.rst](docs/source/reference/scipy_fft.rst)
- [docs/source/reference/signal.rst](docs/source/reference/signal.rst)
- [docs/source/reference/sorting.rst](docs/source/reference/sorting.rst)
- [docs/source/reference/special.rst](docs/source/reference/special.rst)
- [docs/source/reference/statistics.rst](docs/source/reference/statistics.rst)
- [docs/source/reference/stats.rst](docs/source/reference/stats.rst)
- [docs/source/user_guide/fft.rst](docs/source/user_guide/fft.rst)
- [examples/cufft/callback/jit_r2c_c2r_string.py](examples/cufft/callback/jit_r2c_c2r_string.py)
- [examples/cufft/callback/jit_string.py](examples/cufft/callback/jit_string.py)
- [examples/cufft/callback/jit_string2.py](examples/cufft/callback/jit_string2.py)
- [examples/cufft/callback/legacy.py](examples/cufft/callback/legacy.py)
- [examples/stream/cufft.py](examples/stream/cufft.py)
- [tests/cupy_tests/core_tests/fusion_tests/test_reduction.py](tests/cupy_tests/core_tests/fusion_tests/test_reduction.py)
- [tests/cupy_tests/cuda_tests/test_cufft.py](tests/cupy_tests/cuda_tests/test_cufft.py)
- [tests/cupy_tests/fft_tests/test_cache.py](tests/cupy_tests/fft_tests/test_cache.py)
- [tests/cupy_tests/fft_tests/test_callback.py](tests/cupy_tests/fft_tests/test_callback.py)
- [tests/cupy_tests/fft_tests/test_fft.py](tests/cupy_tests/fft_tests/test_fft.py)
- [tests/cupy_tests/manipulation_tests/test_tiling.py](tests/cupy_tests/manipulation_tests/test_tiling.py)
- [tests/cupyx_tests/scipy_tests/fft_tests/test_fft.py](tests/cupyx_tests/scipy_tests/fft_tests/test_fft.py)
- [tests/cupyx_tests/scipy_tests/fft_tests/test_fftlog.py](tests/cupyx_tests/scipy_tests/fft_tests/test_fftlog.py)
- [tests/cupyx_tests/scipy_tests/fft_tests/test_realtransforms.py](tests/cupyx_tests/scipy_tests/fft_tests/test_realtransforms.py)
- [tests/cupyx_tests/scipy_tests/fftpack_tests/test_fftpack.py](tests/cupyx_tests/scipy_tests/fftpack_tests/test_fftpack.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_erf.py](tests/cupyx_tests/scipy_tests/special_tests/test_erf.py)

</details>



## Introduction

This document describes CuPy's Fast Fourier Transform (FFT) implementation, which provides GPU-accelerated FFT functions that are compatible with NumPy's FFT API. The implementation is built on three main layers:

1.  **High-level Python API** in [cupy/fft/_fft.py]() and [cupy/fft/__init__.py]() that provides NumPy-compatible functions.
2.  **Cython wrapper** in [cupy/cuda/cufft.pyx]() that interfaces with NVIDIA's cuFFT library through [cupy/cuda/cupy_cufft.h]().
3.  **NVIDIA cuFFT library** for GPU execution.

The implementation supports standard 1D, 2D, and N-D transforms, real-to-complex and complex-to-real transforms, multi-GPU execution, plan caching via [cupy/fft/_cache.pyx](), and custom callbacks through [cupy/fft/_callback.pyx](). For ROCm/HIP environments, the same wrapper provides compatibility with hipFFT through conditional compilation and C++ wrappers in [cupy/cuda/cupy_cufft.h:1-150]().

Sources: [cupy/cuda/cufft.pyx:1-20](), [cupy/fft/_fft.py:1-15](), [cupy/cuda/cupy_cufft.h:1-150]()

## Architecture Overview

CuPy's FFT implementation consists of several interconnected components that work together to provide high-performance Fourier transforms while maintaining a familiar API for NumPy users.

**Title: FFT System Component Map**

```mermaid
flowchart TD
    subgraph "User API Space"
        UserCode["User Code"] --> FFTNP["cupy.fft (NumPy-compatible)"]
        UserCode --> FFTScipy["cupyx.scipy.fftpack (Legacy)"]
        UserCode --> SciPyFFT["cupyx.scipy.fft (Backend Layer)"]
    end

    subgraph "High-level Implementation Space"
        FFTNP --> FFTCore["_exec_fft (_fft.py)"]
        FFTScipy --> FFTCore
        SciPyFFT --> FFTCore
    end

    subgraph "Optimization & Resource Space"
        FFTCore --> PlanCache["PlanCache (_cache.pyx)"]
        FFTCore --> Config["config.py"]
    end

    subgraph "Low-level Backend Space"
        FFTCore --> CuFFTWrapper["cufft.pyx Wrapper"]
        CuFFTWrapper --> Plan1D["Plan1d Class"]
        CuFFTWrapper --> PlanND["PlanNd Class"]
        PlanCache -.-> Plan1D
        PlanCache -.-> PlanND
        Config --> MultiGPU["Multi-GPU cufftXt Support"]
        Config --> Callbacks["_CallbackManager (_callback.pyx)"]
        MultiGPU -.-> Plan1D
        Callbacks -.-> Plan1D
    end

    subgraph "Hardware Library Space"
        Plan1D --> CuFFT["NVIDIA cuFFT / AMD hipFFT"]
        PlanND --> CuFFT
    end
```

Sources: [cupy/fft/__init__.py:1-19](), [cupy/fft/_fft.py:1-15](), [cupy/cuda/cufft.pyx:84-93](), [cupy/fft/_cache.pyx:1-10](), [cupy/fft/_callback.pyx:45-51]()

## Core FFT Functionality

CuPy's FFT module provides various Fourier transform functions that match NumPy's API. The primary execution logic is handled by `_exec_fft` in [cupy/fft/_fft.py:83-206](), which manages plan retrieval, data type conversion, and output array allocation.

| Function | Description |
| :--- | :--- |
| `fft` | One-dimensional discrete Fourier Transform |
| `ifft` | One-dimensional inverse discrete Fourier Transform |
| `fft2` | Two-dimensional discrete Fourier Transform |
| `ifft2` | Two-dimensional inverse discrete Fourier Transform |
| `fftn` | N-dimensional discrete Fourier Transform |
| `ifftn` | N-dimensional inverse discrete Fourier Transform |
| `rfft` | Real FFT (real input, complex output) |
| `irfft` | Inverse real FFT (complex input, real output) |
| `rfft2` | 2D real FFT |
| `irfft2` | 2D inverse real FFT |
| `rfftn` | N-dimensional real FFT |
| `irfftn` | N-dimensional inverse real FFT |

Sources: [cupy/fft/__init__.py:1-20](), [cupy/fft/_fft.py:83-206](), [docs/source/reference/fft.rst:10-47]()

## Plan Types and Management

CuPy's FFT implementation uses cuFFT plans to optimize transform execution. Plans are represented as Cython classes that wrap cuFFT handles and manage work area memory.

### Plan Types

**Title: FFT Plan Entity Space**

```mermaid
classDiagram
    class Plan1d {
        +intptr_t handle
        +int nx
        +int batch
        +Type fft_type
        +object work_area
        +list gpus
        +fft(a, out, direction)
        +_single_gpu_get_plan()
        +_multi_gpu_get_plan()
    }
    
    class PlanNd {
        +intptr_t handle
        +tuple shape
        +Type fft_type
        +str order
        +int last_axis
        +object work_area
    }
    
    class XtPlanNd {
        +intptr_t handle
        +tuple shape
        +int itype
        +int otype
        +int etype
        +str order
        +int last_axis
        +object work_area
    }
```

Sources: [cupy/cuda/cufft.pxd:52-104](), [cupy/cuda/cufft.pyx:84-93]()

### Plan Selection Logic

The plan search precedence in `_exec_fft` follows this order:
1.  **Explicit Argument**: Plan passed in as an argument to the FFT function.
2.  **Context Manager**: Plan active via `with plan:` (using `get_current_plan`).
3.  **Cache**: Cached plan retrieved from `get_plan_cache` using transform parameters as keys.
4.  **Creation**: Instantiation of a new `Plan1d` or `PlanNd` object.

Sources: [cupy/fft/_fft.py:128-141](), [cupy/cuda/cufft.pyx:84-92]()

## Performance Optimization: Plan Caching

CuPy implements an LRU (Least Recently Used) cache for cuFFT plans in `cupy.fft._cache` to avoid the overhead of repeatedly creating plans for the same transform dimensions. The cache is managed by the `PlanCache` class [cupy/fft/_cache.pyx:131-173]().

**Title: Plan Cache Structure**

```mermaid
classDiagram
    class PlanCache {
        -int size
        -int curr_size
        -int memsize
        -int curr_memsize
        -dict cache
        -_LinkedList lru
        +get(key)
        +set(key, plan)
        +clear()
    }
    
    class _LinkedList {
        -_Node head
        -_Node tail
        -int count
        +append_node(node)
        +remove_node(node)
    }
    
    class _Node {
        -tuple key
        -object plan
        -int memsize
        -_Node prev
        -_Node next
    }
    
    PlanCache --> _LinkedList
    _LinkedList --> _Node
```

Sources: [cupy/fft/_cache.pyx:64-97](), [cupy/fft/_cache.pyx:131-173](), [cupy/fft/_cache.pyx:179-263]()

## Multi-GPU Support

CuPy's `Plan1d` class supports multi-GPU FFT using cuFFT's `cufftXt*` API. This allows distributing a single transform across multiple GPUs in the same node.

**Title: Multi-GPU Data Flow**

```mermaid
sequenceDiagram
    participant User as "cupy.fft.fft"
    participant Plan as "Plan1d (Multi-GPU)"
    participant Buffer as "XtArrayDesc (xtArr)"
    participant cuFFT as "cufftXtExecDescriptor"
    
    User->>Plan: fft(a, out, direction)
    Plan->>Plan: _multi_gpu_setup_buffer()
    Note over Plan: Uses cufftXtSetGPUs
    Plan->>Buffer: _multi_gpu_memcpy (Scatter)
    Plan->>cuFFT: cufftXtExecDescriptorC2C/Z2Z
    cuFFT-->>Plan: Execution across GPUs
    Plan->>Buffer: _multi_gpu_memcpy (Gather)
    Plan-->>User: out
```

Sources: [cupy/cuda/cufft.pyx:294-338](), [cupy/cuda/cufft.pyx:595-658](), [cupy/cuda/cufft.pyx:746-765](), [cupy/cuda/cufft.pxd:60-67]()

## FFT Callbacks

CuPy supports cuFFT callbacks for merging pre- and post-processing kernels with FFT routines. It supports two versions: **Legacy** and **JIT**.

### Callback Implementation

*   **Legacy Callbacks**: Compiles a Python module using Cython and NVCC that statically links against cuFFT. Only available on Linux [cupy/fft/_callback.pyx:153-154]().
*   **JIT Callbacks (CUDA 12.8+)**: Uses NVRTC to compile callbacks at runtime and sets them via `cufftXtSetJITCallback` [cupy/cuda/cufft.pyx:19-46]().

**Title: JIT Callback Integration**

```mermaid
flowchart LR
    Source["Callback C++ Source"] --> Compiler["_compile_with_cache_cuda"]
    Compiler --> LTO["LTO-IR / PTX"]
    LTO --> cuFFT["_cufftXtSetJITCallback"]
    cuFFT --> Plan["cuFFT Handle with Callback"]
```

Sources: [cupy/fft/_callback.pyx:139-168](), [cupy/fft/_callback.pyx:523-648](), [cupy/cuda/cufft.pyx:19-46](), [tests/cupy_tests/fft_tests/test_callback.py:49-52]()

## SciPy Compatibility Layers

CuPy provides compatibility layers for SciPy's FFT APIs in the `cupyx.scipy.fft` and `cupyx.scipy.fftpack` modules.

*   **`cupyx.scipy.fft`**: Implements the modern SciPy FFT backend mechanism [cupyx/scipy/fft/_fft.py](). Users can register CuPy as the backend via `scipy.fft.set_backend`.
*   **`cupyx.scipy.fftpack`**: Provides a legacy interface compatible with `scipy.fftpack` [cupyx/scipy/fftpack/_fft.py]().

Sources: [cupyx/scipy/fft/_fft.py:1-20](), [cupyx/scipy/fftpack/_fft.py:1-15](), [docs/source/user_guide/fft.rst:21-49]()

---

# Page: Element-wise and Universal Functions

# Element-wise and Universal Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/_core/_codeblock.py](cupy/_core/_codeblock.py)
- [cupy/_core/_cub_reduction.pyx](cupy/_core/_cub_reduction.pyx)
- [cupy/_core/_dtype.pxd](cupy/_core/_dtype.pxd)
- [cupy/_core/_dtype.pyx](cupy/_core/_dtype.pyx)
- [cupy/_core/_fusion_kernel.pyx](cupy/_core/_fusion_kernel.pyx)
- [cupy/_core/_fusion_op.py](cupy/_core/_fusion_op.py)
- [cupy/_core/_fusion_trace.pyx](cupy/_core/_fusion_trace.pyx)
- [cupy/_core/_fusion_variable.pyx](cupy/_core/_fusion_variable.pyx)
- [cupy/_core/_kernel.pxd](cupy/_core/_kernel.pxd)
- [cupy/_core/_kernel.pyx](cupy/_core/_kernel.pyx)
- [cupy/_core/_reduction.pyx](cupy/_core/_reduction.pyx)
- [cupy/_core/_routines_logic.pyx](cupy/_core/_routines_logic.pyx)
- [cupy/_core/_scalar.pxd](cupy/_core/_scalar.pxd)
- [cupy/_core/_scalar.pyx](cupy/_core/_scalar.pyx)
- [cupy/_core/_ufuncs.py](cupy/_core/_ufuncs.py)
- [cupy/_core/fusion.pyx](cupy/_core/fusion.pyx)
- [cupy/_core/include/cupy/structview.cuh](cupy/_core/include/cupy/structview.cuh)
- [cupy/_core/include/cupy/unstructured_void.cuh](cupy/_core/include/cupy/unstructured_void.cuh)
- [cupy/_core/new_fusion.pyx](cupy/_core/new_fusion.pyx)
- [cupy/_core/raw.pyx](cupy/_core/raw.pyx)
- [cupy/_creation/ranges.py](cupy/_creation/ranges.py)
- [cupy/_logic/comparison.py](cupy/_logic/comparison.py)
- [cupy/_manipulation/basic.py](cupy/_manipulation/basic.py)
- [cupy/_manipulation/dims.py](cupy/_manipulation/dims.py)
- [cupy/_sorting/count.py](cupy/_sorting/count.py)
- [cupyx/scipy/fft/_helper.py](cupyx/scipy/fft/_helper.py)
- [tests/cupy_tests/core_tests/fusion_tests/test_routines.py](tests/cupy_tests/core_tests/fusion_tests/test_routines.py)
- [tests/cupy_tests/core_tests/test_elementwise.py](tests/cupy_tests/core_tests/test_elementwise.py)
- [tests/cupy_tests/core_tests/test_ndarray_complex_ops.py](tests/cupy_tests/core_tests/test_ndarray_complex_ops.py)
- [tests/cupy_tests/core_tests/test_ndarray_contiguity.py](tests/cupy_tests/core_tests/test_ndarray_contiguity.py)
- [tests/cupy_tests/core_tests/test_ndarray_conversion.py](tests/cupy_tests/core_tests/test_ndarray_conversion.py)
- [tests/cupy_tests/core_tests/test_ndarray_elementwise_op.py](tests/cupy_tests/core_tests/test_ndarray_elementwise_op.py)
- [tests/cupy_tests/core_tests/test_ndarray_owndata.py](tests/cupy_tests/core_tests/test_ndarray_owndata.py)
- [tests/cupy_tests/core_tests/test_ndarray_unary_op.py](tests/cupy_tests/core_tests/test_ndarray_unary_op.py)
- [tests/cupy_tests/core_tests/test_scan.py](tests/cupy_tests/core_tests/test_scan.py)
- [tests/cupy_tests/core_tests/test_structured.py](tests/cupy_tests/core_tests/test_structured.py)
- [tests/cupy_tests/core_tests/test_syncdetect.py](tests/cupy_tests/core_tests/test_syncdetect.py)
- [tests/cupy_tests/creation_tests/test_ranges.py](tests/cupy_tests/creation_tests/test_ranges.py)
- [tests/cupy_tests/logic_tests/test_comparison.py](tests/cupy_tests/logic_tests/test_comparison.py)
- [tests/cupy_tests/logic_tests/test_ops.py](tests/cupy_tests/logic_tests/test_ops.py)
- [tests/cupy_tests/math_tests/test_arithmetic.py](tests/cupy_tests/math_tests/test_arithmetic.py)
- [tests/cupy_tests/math_tests/test_explog.py](tests/cupy_tests/math_tests/test_explog.py)
- [tests/cupy_tests/math_tests/test_floating.py](tests/cupy_tests/math_tests/test_floating.py)
- [tests/cupy_tests/math_tests/test_rounding.py](tests/cupy_tests/math_tests/test_rounding.py)

</details>



This page documents the architecture and implementation of CuPy's universal function (ufunc) system, element-wise kernels, and the operation fusion mechanism. These systems enable NumPy-compatible mathematical operations to execute efficiently on the GPU by generating and compiling specialized CUDA/ROCm kernels at runtime.

## Overview

The CuPy ufunc system is built on top of a sophisticated code generation engine. When a ufunc like `cupy.add` is called, the system performs type resolution, broadcasting, and then either retrieves a pre-compiled kernel from a cache or generates new CUDA C++ source code to be compiled via NVRTC or HIPRTC.

```mermaid
graph TD
    subgraph "Python API"
        UFUNC["cupy.ufunc (e.g., add)"]
        EWK["ElementwiseKernel"]
        FUSION["@fusion.fuse"]
    end

    subgraph "Core Logic (_kernel.pyx)"
        TYPE_RES["Type Resolution (_Ops.guess_routine)"]
        BROADCAST["Broadcasting (_broadcast)"]
        CODE_GEN["Code Generation (_get_simple_elementwise_kernel_code)"]
    end

    subgraph "Compilation & Execution"
        CACHE["Disk/Memory Cache"]
        COMPILER["NVRTC / HIPRTC"]
        LAUNCH["Kernel Launch (cuLaunchKernel)"]
    end

    UFUNC --> TYPE_RES
    EWK --> CODE_GEN
    FUSION --> CODE_GEN
    TYPE_RES --> BROADCAST
    BROADCAST --> CODE_GEN
    CODE_GEN --> CACHE
    CACHE -- Miss --> COMPILER
    COMPILER --> LAUNCH
    CACHE -- Hit --> LAUNCH
```

Sources: [cupy/_core/_kernel.pyx:78-107](), [cupy/_core/_kernel.pyx:110-114](), [cupy/_core/_kernel.pxd:141-144]()

## Universal Functions (ufunc)

CuPy ufuncs are instances of the `cupy._core._kernel.ufunc` class. They mimic the behavior of `numpy.ufunc`, supporting features like broadcasting, type casting, and specialized methods like `reduce`, `accumulate`, and `outer`.

### Type Resolution and Dispatch
The `_Ops` class manages multiple type signatures for a single ufunc. When a ufunc is invoked, `_Ops.guess_routine` determines the appropriate C++ types for the operation based on input dtypes [cupy/_core/_kernel.pxd:127-136]().
1. **Weak Type Handling**: Python scalars are treated as "weak" types, allowing them to be promoted to the precision of array arguments [cupy/_core/_dtype.pyx:149-182]().
2. **Casting**: The system follows NumPy's casting rules (e.g., `same_kind`, `safe`, `unsafe`) and raises `TypeError` if an invalid cast is requested [cupy/_core/_dtype.pyx:149-182]().

### Kernel Generation
The core of the ufunc system is `_get_simple_elementwise_kernel_code`. It uses a string template to inject user-defined operations into a standard CUDA global function wrapper [cupy/_core/_kernel.pyx:78-107]().

| Component | Role | Code Pointer |
| :--- | :--- | :--- |
| `Indexer` | Manages N-dimensional coordinates for broadcasting | [cupy/_core/_kernel.pyx:219-220]() |
| `_TypeMap` | Maps NumPy dtypes to C++ type strings (e.g., `float64` to `double`) | [cupy/_core/_kernel.pxd:80-88]() |
| `CUPY_FOR` | A macro defining the grid-stride loop over the array size | [cupy/_core/_kernel.pyx:92-95]() |

Sources: [cupy/_core/_kernel.pyx:78-124](), [cupy/_core/_kernel.pxd:80-108](), [cupy/_core/_scalar.pyx:14-29]()

## Element-wise Kernels

The `ElementwiseKernel` class allows users to define custom GPU kernels by providing only the C++ fragment for the operation.

```python
# Example: Custom element-wise kernel
my_kernel = cupy.ElementwiseKernel(
    'T x, T y', # Input params
    'T z',      # Output params
    'z = x + y', # Operation
    'my_kernel'  # Name
)
```

### Argument Processing
Before launch, arguments are pre-processed in `_preprocess_args` [cupy/_core/_kernel.pyx:159-170]():
- **NDArrays**: Checked for device compatibility; peer access is enabled automatically if available [cupy/_core/_kernel.pyx:128-145]().
- **Scalars**: Wrapped in `CScalar` objects, which provide pointers to data that can be passed directly to CUDA kernels [cupy/_core/_kernel.pyx:153-154]().
- **Texture Objects**: Passed as specialized CUDA texture types [cupy/_core/_kernel.pyx:151-152]().

Sources: [cupy/_core/_kernel.pyx:128-170](), [cupy/_core/_scalar.pyx:86-128]()

## Fusion Mechanism

CuPy's Fusion mechanism combines multiple element-wise and reduction operations into a single kernel launch, reducing overhead and memory traffic.

### The Fusion System
When a function is decorated with `@cupy.fuse`, CuPy enters a "fusing" state. Instead of executing operations immediately, it records them into a trace.

1. **_FusionVarArray / _ArrayProxy**: These classes act as placeholders for arrays during the recording phase.
2. **_FusionVarScalar**: Represents scalar variables within the fused block [cupy/_manipulation/basic.py:43-46]().
3. **_FusionOp**: Represents a specific call to a submodule or ufunc with specific variable instances.

### Code Generation for Fusion
The fusion engine generates a complex CUDA kernel that includes:
- **Declarations**: Stable formatting of type declarations to ensure cache hits [cupy/_core/_scalar.pyx:62-83]().
- **Structured Dtypes**: Supports structured dtypes in fused kernels by generating C structs [cupy/_core/_scalar.pyx:115-121]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        FUSE_REQ["'Fuse these 3 math ops'"]
        VARS["'Intermediate variables'"]
    end

    subgraph "Code Entity Space"
        subgraph "cupy._core.fusion"
            HIST["_FusionHistory"]
            SUBM["_Submodule"]
            FVAR["_FusionVarArray"]
            FOP["_FusionOp"]
        end
        
        subgraph "cupy._core._kernel"
            TEMPL["_get_simple_elementwise_kernel_code"]
        end
    end

    FUSE_REQ --> HIST
    HIST --> SUBM
    HIST --> FVAR
    VARS --> FVAR
    SUBM & FVAR --> FOP
    FOP --> TEMPL
```

Sources: [cupy/_core/_kernel.pyx:78-107](), [cupy/_core/_scalar.pyx:62-83](), [cupy/_manipulation/basic.py:67-76]()

## Reduction Operations in ufuncs

Ufuncs also provide `reduce` methods. While standard element-wise operations use a simple loop, reductions use a hierarchical approach.

### CUB and cuTENSOR Integration
CuPy attempts to dispatch reductions to highly optimized libraries before falling back to custom kernels:
1. **CUB**: Used for standard reductions on contiguous arrays, utilizing `cub::BlockReduce` [cupy/_core/_cub_reduction.pyx:117-124]().
2. **cuTENSOR**: Used for complex tensor reductions if the `cutensor` library is available [cupy/_core/_kernel.pyx:33-36]().
3. **ReductionKernel**: A fallback implementation that uses shared memory and parallel reduction loops [cupy/_core/_reduction.pyx:59-112]().

### Two-Pass Reduction
For very large arrays, CuPy performs a two-pass reduction using `FIRST_PASS` and `SECOND_PASS` macros in the generated CUB code [cupy/_core/_cub_reduction.pyx:80-92]().
- **Pass 1**: Reduces segments of the array into intermediate results [cupy/_core/_cub_reduction.pyx:146-157]().
- **Pass 2**: Finalizes the reduction from the intermediate array [cupy/_core/_cub_reduction.pyx:84-87]().

Sources: [cupy/_core/_reduction.pyx:59-126](), [cupy/_core/_cub_reduction.pyx:27-104](), [cupy/_core/_cub_reduction.pyx:117-164]()

## Technical Implementation Details

### Broadcasting and Indexing
The system handles broadcasting by calculating the strides of the output shape. The `Indexer` class translates a linear thread index `i` into N-dimensional coordinates to fetch elements from input arrays with different shapes [cupy/_core/_kernel.pyx:92-95]().

### Warp-Level Primitives and Masks
CuPy uses warp-level primitives for efficiency, particularly in reductions and scans.
- `_get_warpsize()`: Detects if the hardware warp size is 32 (NVIDIA) or 64 (some AMD GPUs) [cupy/_core/_kernel.pyx:48-51]().
- `_full_mask_hex()`: Generates the appropriate bitmask for sync primitives, including the `ULL` suffix for ROCm 7+ environments [cupy/_core/_kernel.pyx:71-75]().

### Dtype and Alignment
Alignment is critical for performance on GPU hardware.
- `get_typename()`: Fetches the C type name and adds necessary headers (e.g., `cupy/float16.cuh`) [cupy/_core/_scalar.pyx:86-114]().
- `get_cuda_alignment()`: Uses a specialized `ElementwiseKernel` to determine the `alignof` a type on the device [cupy/_core/_scalar.pyx:150-189]().

Sources: [cupy/_core/_kernel.pyx:48-75](), [cupy/_core/_scalar.pyx:14-29](), [cupy/_core/_scalar.pyx:150-189](), [cupy/_core/_dtype.pyx:185-202]()

---

# Page: Linear Algebra

# Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/_core/_accelerator.pxd](cupy/_core/_accelerator.pxd)
- [cupy/_core/_accelerator.pyx](cupy/_core/_accelerator.pyx)
- [cupy/_core/_gufuncs.py](cupy/_core/_gufuncs.py)
- [cupy/_core/_routines_linalg.pyx](cupy/_core/_routines_linalg.pyx)
- [cupy/cublas.py](cupy/cublas.py)
- [cupy/linalg/__init__.py](cupy/linalg/__init__.py)
- [cupy/linalg/_decomposition.py](cupy/linalg/_decomposition.py)
- [cupy/linalg/_eigenvalue.py](cupy/linalg/_eigenvalue.py)
- [cupy/linalg/_einsum.py](cupy/linalg/_einsum.py)
- [cupy/linalg/_einsum_cutn.py](cupy/linalg/_einsum_cutn.py)
- [cupy/linalg/_norms.py](cupy/linalg/_norms.py)
- [cupy/linalg/_product.py](cupy/linalg/_product.py)
- [cupy/linalg/_solve.py](cupy/linalg/_solve.py)
- [cupy/linalg/_util.py](cupy/linalg/_util.py)
- [cupy_backends/cuda/cupy_cublas.h](cupy_backends/cuda/cupy_cublas.h)
- [cupy_backends/cuda/cupy_cuda.h](cupy_backends/cuda/cupy_cuda.h)
- [cupy_backends/cuda/cupy_cusolver.h](cupy_backends/cuda/cupy_cusolver.h)
- [cupy_backends/cuda/libs/cublas.pxd](cupy_backends/cuda/libs/cublas.pxd)
- [cupy_backends/cuda/libs/cublas.pyx](cupy_backends/cuda/libs/cublas.pyx)
- [cupy_backends/cuda/libs/curand.pyx](cupy_backends/cuda/libs/curand.pyx)
- [cupy_backends/cuda/libs/cusolver.pxd](cupy_backends/cuda/libs/cusolver.pxd)
- [cupy_backends/cuda/libs/cusolver.pyx](cupy_backends/cuda/libs/cusolver.pyx)
- [cupy_backends/cupy_lapack.h](cupy_backends/cupy_lapack.h)
- [cupy_backends/hip/cupy_hipblas.h](cupy_backends/hip/cupy_hipblas.h)
- [cupy_backends/hip/cupy_rocsolver.h](cupy_backends/hip/cupy_rocsolver.h)
- [cupy_backends/stub/cupy_cublas.h](cupy_backends/stub/cupy_cublas.h)
- [cupy_backends/stub/cupy_cusolver.h](cupy_backends/stub/cupy_cusolver.h)
- [cupyx/lapack.py](cupyx/lapack.py)
- [cupyx/linalg/sparse/_solve.py](cupyx/linalg/sparse/_solve.py)
- [cupyx/tools/_generate_wheel_metadata.py](cupyx/tools/_generate_wheel_metadata.py)
- [docs/source/reference/linalg.rst](docs/source/reference/linalg.rst)
- [docs/source/reference/manipulation.rst](docs/source/reference/manipulation.rst)
- [docs/source/user_guide/compatibility.rst](docs/source/user_guide/compatibility.rst)
- [tests/cupy_tests/core_tests/test_gufuncs.py](tests/cupy_tests/core_tests/test_gufuncs.py)
- [tests/cupy_tests/cuda_tests/test_nvtx.py](tests/cupy_tests/cuda_tests/test_nvtx.py)
- [tests/cupy_tests/cuda_tests/test_profile.py](tests/cupy_tests/cuda_tests/test_profile.py)
- [tests/cupy_tests/linalg_tests/test_decomposition.py](tests/cupy_tests/linalg_tests/test_decomposition.py)
- [tests/cupy_tests/linalg_tests/test_eigenvalue.py](tests/cupy_tests/linalg_tests/test_eigenvalue.py)
- [tests/cupy_tests/linalg_tests/test_einsum.py](tests/cupy_tests/linalg_tests/test_einsum.py)
- [tests/cupy_tests/linalg_tests/test_norms.py](tests/cupy_tests/linalg_tests/test_norms.py)
- [tests/cupy_tests/linalg_tests/test_product.py](tests/cupy_tests/linalg_tests/test_product.py)
- [tests/cupy_tests/linalg_tests/test_solve.py](tests/cupy_tests/linalg_tests/test_solve.py)
- [tests/cupy_tests/math_tests/test_matmul.py](tests/cupy_tests/math_tests/test_matmul.py)
- [tests/cupy_tests/random_tests/test_sample.py](tests/cupy_tests/random_tests/test_sample.py)
- [tests/cupy_tests/test_cublas.py](tests/cupy_tests/test_cublas.py)
- [tests/cupyx_tests/linalg_tests/sparse_tests/test_solve.py](tests/cupyx_tests/linalg_tests/sparse_tests/test_solve.py)
- [tests/cupyx_tests/scipy_tests/linalg_tests/test_solve_triangular.py](tests/cupyx_tests/scipy_tests/linalg_tests/test_solve_triangular.py)
- [tests/cupyx_tests/test_cusolver.py](tests/cupyx_tests/test_cusolver.py)
- [tests/cupyx_tests/test_lapack.py](tests/cupyx_tests/test_lapack.py)

</details>



This page documents the technical implementation of linear algebra operations in CuPy. The `cupy.linalg` module provides a GPU-accelerated interface compatible with `numpy.linalg`, leveraging high-performance backends including **cuBLAS** for matrix products and **cuSOLVER** for decompositions and linear system solvers.

## Overview

CuPy's linear algebra system is built on top of NVIDIA's CUDA libraries (and ROCm's equivalents). The architecture transitions from high-level Python APIs to optimized C++ kernels and library calls via Cython wrappers.

```mermaid
flowchart TD
    subgraph "Frontend API (Python)"
        cupy_linalg["cupy.linalg"]
        cupy_core["cupy._core._routines_linalg"]
    end

    subgraph "Dispatch & Logic"
        accel["_accelerator.pyx"]
        util["_util.py"]
        lapack_wrapper["cupyx.lapack"]
    end

    subgraph "Backends (Cython/C++)"
        cublas["cupy.cublas (cuBLAS)"]
        cusolver["cupy_backends.cusolver"]
        cutensornet["cuTensorNet (einsum)"]
        custom_kernels["Custom CUDA Kernels"]
    end

    cupy_linalg --> util
    cupy_linalg --> lapack_wrapper
    lapack_wrapper --> cusolver
    cupy_core --> cublas
    cupy_core --> custom_kernels
    cupy_linalg --> cutensornet
```

Sources: [cupy/linalg/__init__.py:1-79](), [cupy/_core/_routines_linalg.pyx:1-30](), [cupy/cublas.py:1-20]()

## Matrix Products

CuPy implements `dot`, `matmul`, and `tensordot` using cuBLAS for floating-point/complex types and custom CUDA kernels for integer types.

### Implementation Details
- **cuBLAS Integration**: For `float32`, `float64`, `complex64`, and `complex128`, CuPy dispatches to library calls like `cublasSgemm` and `cublasDgemm` [cupy_backends/cuda/libs/cublas.pyx:151-160]().
- **Integer GEMM**: Standard cuBLAS does not support all integer matrix products. CuPy provides a custom implementation `_tensordot_core_int_kernel_impl` which uses a tiled GEMM algorithm with shared memory [cupy/_core/_routines_linalg.pyx:95-215]().
- **Compute Types**: CuPy allows setting the internal compute precision (e.g., `COMPUTE_TYPE_TF32` or `COMPUTE_TYPE_BF16`) via `set_compute_type`, which affects how cuBLAS executes floating-point operations on compatible hardware [cupy/_core/_routines_linalg.pyx:40-85]().

| Function | Code Entity | Backend |
| :--- | :--- | :--- |
| `dot` | `cupy.dot` | `cublas.dot` / Custom |
| `matmul` | `cupy.matmul` | `cublas.gemm` / Custom |
| `tensordot`| `cupy.tensordot`| `cublas.gemm` / Custom |

Sources: [cupy/_core/_routines_linalg.pyx:95-215](), [cupy/cublas.py:228-245](), [tests/cupy_tests/math_tests/test_matmul.py:61-76]()

## Matrix Decompositions

Decompositions are primarily handled by the **cuSOLVER** library via the `cupyx.lapack` intermediate layer.

### SVD (Singular Value Decomposition)
Implemented in `cupy.linalg.svd`. It supports `full_matrices` and handles batch operations [tests/cupy_tests/linalg_tests/test_decomposition.py:183-187]().
- **Backend**: Uses `cusolverDn<t>gesvd` or `cusolverDn<t>gesvdj` (Jacobi method) for small matrices or specific accuracy requirements.
- **Data Flow**: The input array is typically converted to Fortran-contiguous order before being passed to cuSOLVER routines.

### QR and Cholesky
- **QR**: Uses `cupyx.lapack.geqrf` for Householder reflections and `orgqr`/`ungqr` to generate the Q matrix [tests/cupy_tests/linalg_tests/test_decomposition.py:117-134]().
- **Cholesky**: Uses `cusolverDn<t>potrf`. CuPy supports `potrfBatched` for high-throughput decomposition of many small matrices [tests/cupy_tests/linalg_tests/test_decomposition.py:73-80]().

Sources: [cupy/linalg/_decomposition.py:1-100](), [tests/cupy_tests/linalg_tests/test_decomposition.py:53-80](), [cupy_backends/cuda/libs/cusolver.pyx:1-50]()

## Linear System Solvers

### `solve` and `tensorsolve`
The `cupy.linalg.solve` function computes the solution to $ax = b$ for square matrices [cupy/linalg/_solve.py:13-36]().
- **Batched Solver**: For systems where the matrix size is below a specific limit (controlled by `set_batched_gesv_limit`, default 256), CuPy uses `cublas<t>getrfBatched` and `cublas<t>getrsBatched` [cupy/cublas.py:16-30](), [cupy/linalg/_solve.py:58-61]().
- **Standard Solver**: For larger matrices, it dispatches to `cupyx.lapack.gesv` which utilizes cuSOLVER's LU factorization [cupy/linalg/_solve.py:67-72]().

### Least Squares (`lstsq`)
Solves $ax = b$ by minimizing $||b - ax||^2$ using an SVD-based approach [cupy/linalg/_solve.py:134-184]().

Sources: [cupy/linalg/_solve.py:13-84](), [cupy/cublas.py:29-116](), [cupy/linalg/_solve.py:134-172]()

## Eigenvalue Solvers

CuPy provides solvers for general and symmetric/Hermitian matrices.

```mermaid
flowchart LR
    subgraph "Eigenvalue API Space"
        eig["cupy.linalg.eig"]
        eigh["cupy.linalg.eigh"]
        eigvals["cupy.linalg.eigvals"]
        eigvalsh["cupy.linalg.eigvalsh"]
    end

    subgraph "cuSOLVER Backend Space"
        syevd["cusolverDn<t>syevd"]
        sygvd["cusolverDn<t>sygvd"]
        gesvd["cusolverDn<t>gesvd"]
    end

    eigh --> syevd
    eigvalsh --> syevd
    eig --> gesvd
```

- **`eigh`**: Specifically optimized for symmetric (real) or Hermitian (complex) matrices using the Divide and Conquer algorithm (`syevd`) [cupy/linalg/_eigenvalue.py:1-50]().
- **`eig`**: Computes eigenvalues and right eigenvectors of a non-symmetric square array.

Sources: [cupy/linalg/_eigenvalue.py:1-150](), [tests/cupy_tests/linalg_tests/test_eigenvalue.py:1-50]()

## Norms and Other Operations

### Norms
`cupy.linalg.norm` supports various vector and matrix norms (Frobenius, Nuclear, infinity, etc.) [tests/cupy_tests/linalg_tests/test_norms.py:28-56]().
- **Vector Norms**: Often use `cublas<t>nrm2` for the Euclidean norm [cupy/cublas.py:87-92]().
- **Matrix Norms**: Implemented using combinations of `cupy.sum`, `cupy.abs`, and `cupy.linalg.svd` [cupy/linalg/_norms.py:1-100]().

### Einsum
CuPy's `einsum` provides a powerful interface for tensor contractions [tests/cupy_tests/linalg_tests/test_einsum.py:65-100]().
- **cuTensorNet**: If available and enabled in `CUPY_ACCELERATORS`, CuPy dispatches to the **cuTensorNet** library for highly optimized contraction path finding and execution [cupy/linalg/_einsum_cutn.py:1-50]().

Sources: [cupy/linalg/_norms.py:1-50](), [cupy/cublas.py:87-92](), [tests/cupy_tests/linalg_tests/test_norms.py:28-62](), [cupy/linalg/_einsum.py:1-40]()

## Configuration and Error Handling

CuPy allows users to configure the behavior of linear algebra routines through `cupyx.errstate`.
- **`linalg='raise'`**: If set, errors from backends (like singular matrices in LU factorization) will raise a `numpy.linalg.LinAlgError` [tests/cupy_tests/linalg_tests/test_solve.py:149-167](), [tests/cupy_tests/linalg_tests/test_decomposition.py:102-104]().
- **Synchronization**: `_check_cublas_info_array_if_synchronization_allowed` is used to check for errors in batched operations while respecting the user's synchronization preferences [cupy/cublas.py:106-106]().

Sources: [cupy/linalg/_util.py:1-30](), [tests/cupy_tests/linalg_tests/test_decomposition.py:97-104](), [cupy/cublas.py:106-114]()

---

# Page: Specialized Functionality

# Specialized Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/fft/_config.py](cupy/fft/_config.py)
- [cupy_backends/cuda/libs/cusparselt.pxd](cupy_backends/cuda/libs/cusparselt.pxd)
- [cupy_backends/cuda/libs/cusparselt.pyx](cupy_backends/cuda/libs/cusparselt.pyx)
- [cupy_backends/cupy_cusparselt.h](cupy_backends/cupy_cusparselt.h)
- [cupy_backends/stub/cupy_cusparselt.h](cupy_backends/stub/cupy_cusparselt.h)
- [cupyx/__init__.py](cupyx/__init__.py)
- [cupyx/_runtime.py](cupyx/_runtime.py)
- [cupyx/_ufunc_config.py](cupyx/_ufunc_config.py)
- [cupyx/profiler/__init__.py](cupyx/profiler/__init__.py)
- [cupyx/profiler/_time.py](cupyx/profiler/_time.py)
- [cupyx/profiler/_time_range.py](cupyx/profiler/_time_range.py)
- [cupyx/profiler/_timeit_magic.py](cupyx/profiler/_timeit_magic.py)
- [cupyx/time.py](cupyx/time.py)
- [docs/source/reference/scipy_fftpack.rst](docs/source/reference/scipy_fftpack.rst)
- [examples/cusparselt/matmul.py](examples/cusparselt/matmul.py)
- [tests/cupyx_tests/profiler_tests/test_benchmark.py](tests/cupyx_tests/profiler_tests/test_benchmark.py)
- [tests/cupyx_tests/profiler_tests/test_timeit_magic.py](tests/cupyx_tests/profiler_tests/test_timeit_magic.py)
- [tests/cupyx_tests/test_cupyx.py](tests/cupyx_tests/test_cupyx.py)
- [tests/cupyx_tests/test_time.py](tests/cupyx_tests/test_time.py)

</details>



This document covers CuPy's specialized subsystems that extend beyond basic array operations. These include the random number generation system with its modern Generator API and cuRAND integration, sparse matrix operations with SciPy-compatible formats, distributed computing primitives for multi-GPU scaling, and the expanded `cupyx.scipy` ecosystem.

## Overview

CuPy provides specialized subsystems to handle domain-specific GPU acceleration, often mirroring the APIs of NumPy and SciPy while leveraging NVIDIA CUDA and AMD ROCm libraries.

| Subsystem | Key Components | Purpose |
|-----------|----------------|---------|
| [Random Number Generation](#5.1) | `RandomState`, `Generator`, `BitGenerators` | High-performance PRNGs using cuRAND and custom CUDA kernels. |
| [Sparse Matrix Operations](#5.2) | `csr_matrix`, `csc_matrix`, `coo_matrix`, `dia_matrix` | Memory-efficient storage and operations for sparse data using cuSPARSE. |
| [Distributed Computing](#5.3) | `NCCLBackend`, `DistributedArray` | Multi-GPU and multi-node collective communication and sharding. |
| [cupyx.scipy Ecosystem](#5.4) | `ndimage`, `signal`, `sparse.linalg`, `special` | GPU-accelerated versions of SciPy algorithms. |

Sources: [cupyx/__init__.py:1-26](), [cupyx/_runtime.py:83-130](), [cupyx/time.py:13-62]()

---

## 5.1 Random Number Generation

The random number generation system follows the NumPy 1.17+ architecture, separating the user-facing `Generator` from the underlying `BitGenerator` algorithms. CuPy provides high-performance PRNG engines that interface with `cuRAND` and `hipRAND`.

```mermaid
graph TB
    subgraph "User Interface (cupy.random)"
        DEF_RNG["default_rng(seed)"]
        GEN_CLASS["Generator<br/>(cupy.random.Generator)"]
        LEGACY["RandomState<br/>(cupy.random.RandomState)"]
    end
    
    subgraph "BitGenerators (PRNG Engines)"
        XORWOW["XORWOW<br/>(cuRAND default)"]
        PHILOX["Philox4x3210<br/>(Counter-based)"]
        MRG["MRG32k3a<br/>(Combined MRG)"]
    end
    
    subgraph "Execution Layer"
        CURAND_API["cuRAND Host API<br/>(curand_kernel.h)"]
        C_KERNELS["cupy_distributions.cu<br/>(Device-side kernels)"]
        PY_KERNELS["_kernels.py<br/>(ElementwiseKernels)"]
    end
    
    DEF_RNG --> GEN_CLASS
    GEN_CLASS --> XORWOW
    GEN_CLASS --> PHILOX
    GEN_CLASS --> MRG
    
    LEGACY --> CURAND_API
    XORWOW --> C_KERNELS
    PHILOX --> C_KERNELS
    
    C_KERNELS --> PY_KERNELS
```
**Diagram: Random Number Generation System Mapping**

CuPy utilizes a hybrid approach for distributions:
- **cuRAND Integration**: Standard distributions like `normal` and `uniform` are often dispatched to cuRAND host APIs. The runtime environment detects `curand_version` and `curand_path` during initialization [cupyx/_runtime.py:103-104](), [cupyx/_runtime.py:190-195]().
- **Device-side Kernels**: Complex distributions are implemented in C++ and wrapped via Cython.
- **Custom PRNG State**: Each thread maintains its own state for parallel generation, managed per-device.

For details, see [Random Number Generation](#5.1).

Sources: [cupyx/_runtime.py:103-104](), [cupyx/_runtime.py:190-195]()

---

## 5.2 Sparse Matrix Operations

CuPy provides GPU-accelerated sparse matrices that mirror the `scipy.sparse` API, leveraging the `cuSPARSE` and `cuSPARSELt` libraries for performance.

```mermaid
graph LR
    subgraph "Sparse Formats"
        CSR["csr_matrix<br/>(Compressed Sparse Row)"]
        CSC["csc_matrix<br/>(Compressed Sparse Column)"]
        COO["coo_matrix<br/>(Coordinate)"]
        DIA["dia_matrix<br/>(Diagonal)"]
    end

    subgraph "Backend Libraries"
        CUSPARSE["cuSPARSE<br/>(Standard Sparse Ops)"]
        CUSPARSELT["cuSPARSELt<br/>(2:4 Structured Sparsity)"]
    end

    subgraph "Core Entities"
        MAT_DESC["cusparselt.MatDescriptor"]
        PLAN["cusparselt.MatmulPlan"]
        HANDLE["cusparselt.Handle"]
    end

    CSR --> CUSPARSE
    CSC --> CUSPARSE
    CSR --> CUSPARSELT
    CUSPARSELT --> MAT_DESC
    CUSPARSELT --> PLAN
    PLAN --> HANDLE
```
**Diagram: Sparse Matrix Backend Mapping**

CuPy integrates specialized libraries for sparse operations:
- **cuSPARSE**: Handles standard sparse linear algebra, matrix-vector products, and triangular solves [cupyx/_runtime.py:204-213]().
- **cuSPARSELt**: Provides support for structured sparsity (e.g., 2:4 pruning) and compressed matrix multiplication [cupy_backends/cuda/libs/cusparselt.pyx:60-147](), [examples/cusparselt/matmul.py:24-31]().
- **Structured Sparsity**: Operations like `spMMAPrune` and `spMMACompress` allow for high-performance sparse tensor core utilization [cupy_backends/cuda/libs/cusparselt.pyx:149-156](), [examples/cusparselt/matmul.py:63-78]().

For details, see [Sparse Matrix Operations](#5.2).

Sources: [cupy_backends/cuda/libs/cusparselt.pyx:1-147](), [cupyx/_runtime.py:204-213](), [examples/cusparselt/matmul.py:24-97]()

---

## 5.3 Distributed Computing

The `cupyx.distributed` module enables multi-GPU and multi-node execution through collective communication and distributed array abstractions.

Key features include:
- **NCCL Integration**: Wraps NVIDIA's Collective Communications Library for high-bandwidth primitives like `allreduce`, `broadcast`, and `reduce_scatter`. The runtime tracks `nccl_build_version` and `nccl_path` [cupyx/_runtime.py:115-117]().
- **DistributedArray**: A high-level abstraction that shards a single logical array across multiple GPUs, handling communication automatically.
- **Rendezvous**: A `KVStore` implementation for process discovery and synchronization during initialization.

For details, see [Distributed Computing](#5.3).

Sources: [cupyx/_runtime.py:115-117](), [cupyx/__init__.py:1-26]()

---

## 5.4 cupyx.scipy Ecosystem

CuPy implements a significant subset of SciPy algorithms under the `cupyx.scipy` namespace. This ecosystem provides GPU-accelerated versions of common scientific routines while maintaining API compatibility with SciPy.

### Core Modules and Performance
- **ndimage**: Multi-dimensional image processing including filters and interpolation.
- **signal**: Signal processing tools for filtering and spectral analysis.
- **sparse.linalg**: Solvers for sparse linear systems, including iterative methods and eigenvalue solvers.
- **Profiling**: Utilities in `cupyx.profiler` and `cupyx.time` allow developers to benchmark these algorithms, measuring both CPU and GPU execution times via `cupyx.profiler.benchmark` [cupyx/profiler/_time.py:84-135]() and `cupyx.time.repeat` [cupyx/time.py:13-62]().
- **Error Handling**: The `cupyx._ufunc_config` module provides `errstate`, `geterr`, and `seterr` to manage floating-point error handling and `linalg` error behavior across these scientific routines [cupyx/_ufunc_config.py:54-108]().

For details, see [cupyx.scipy Ecosystem](#5.4).

Sources: [cupyx/__init__.py:12](), [cupyx/time.py:13-62](), [cupyx/profiler/_time.py:12-78](), [cupyx/_ufunc_config.py:98-108]()

---

# Page: Random Number Generation

# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/random/__init__.py](cupy/random/__init__.py)
- [cupy/random/_bit_generator.pyx](cupy/random/_bit_generator.pyx)
- [cupy/random/_distributions.py](cupy/random/_distributions.py)
- [cupy/random/_generator.py](cupy/random/_generator.py)
- [cupy/random/_generator_api.pyx](cupy/random/_generator_api.pyx)
- [cupy/random/_kernels.py](cupy/random/_kernels.py)
- [cupy/random/_permutations.py](cupy/random/_permutations.py)
- [cupy/random/_sample.py](cupy/random/_sample.py)
- [cupy/random/cupy_distributions.cu](cupy/random/cupy_distributions.cu)
- [cupy/random/cupy_distributions.cuh](cupy/random/cupy_distributions.cuh)
- [cupyx/scipy/signal/_wavelets.py](cupyx/scipy/signal/_wavelets.py)
- [cupyx/signal/__init__.py](cupyx/signal/__init__.py)
- [cupyx/signal/_filtering/__init__.py](cupyx/signal/_filtering/__init__.py)
- [cupyx/signal/_filtering/_filtering.py](cupyx/signal/_filtering/_filtering.py)
- [cupyx/signal/_radartools/__init__.py](cupyx/signal/_radartools/__init__.py)
- [cupyx/signal/_radartools/_beamformers.py](cupyx/signal/_radartools/_beamformers.py)
- [cupyx/signal/_radartools/_radartools.py](cupyx/signal/_radartools/_radartools.py)
- [docs/source/reference/ext.rst](docs/source/reference/ext.rst)
- [docs/source/reference/random.rst](docs/source/reference/random.rst)
- [tests/cupy_tests/random_tests/common_distributions.py](tests/cupy_tests/random_tests/common_distributions.py)
- [tests/cupy_tests/random_tests/test_bit_generator.py](tests/cupy_tests/random_tests/test_bit_generator.py)
- [tests/cupy_tests/random_tests/test_distributions.py](tests/cupy_tests/random_tests/test_distributions.py)
- [tests/cupy_tests/random_tests/test_generator.py](tests/cupy_tests/random_tests/test_generator.py)
- [tests/cupy_tests/random_tests/test_generator_api.py](tests/cupy_tests/random_tests/test_generator_api.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_wavelets.py](tests/cupyx_tests/scipy_tests/signal_tests/test_wavelets.py)
- [tests/cupyx_tests/signal_tests/filtering_tests/test_filtering.py](tests/cupyx_tests/signal_tests/filtering_tests/test_filtering.py)
- [tests/cupyx_tests/signal_tests/radartools_tests/__init__.py](tests/cupyx_tests/signal_tests/radartools_tests/__init__.py)
- [tests/cupyx_tests/signal_tests/radartools_tests/test_radartools.py](tests/cupyx_tests/signal_tests/radartools_tests/test_radartools.py)

</details>



This document describes CuPy's random number generation system, which provides GPU-accelerated pseudo-random number generation with a NumPy-compatible API. The system supports both a legacy `RandomState` interface (wrapping the cuRAND host API) and a modern `Generator`/`BitGenerator` API (using cuRAND device-side kernels), integrating NVIDIA's cuRAND library with custom CUDA kernels for distributions not provided by the library.

## System Architecture

The random number generation system consists of three main layers: a high-level API that mimics NumPy, a state management layer that maintains per-device random generators, and a low-level execution layer that dispatches to either cuRAND library functions, cuRAND device kernels, or custom CUDA kernels.

**Architecture Diagram: Random Number Generation System**

```mermaid
graph TB
    subgraph "High-Level API Layer"
        API1["cupy.random module functions<br/>(beta, normal, randint, etc.)"]
        API2["RandomState class<br/>cupy.random._generator.RandomState"]
        API3["Generator class<br/>cupy.random._generator_api.Generator"]
        API4["default_rng()<br/>cupy.random.default_rng"]
    end
    
    subgraph "State Management Layer"
        STATE1["_random_states dict<br/>(device_id -> RandomState)"]
        STATE2["get_random_state()<br/>cupy.random._generator"]
        STATE4["seed()<br/>Global seed management"]
        BIT1["BitGenerator classes<br/>(XORWOW, MRG32k3a, Philox4x3210)"]
    end
    
    subgraph "Distribution Layer"
        DIST1["_distributions module<br/>Distribution functions"]
        DIST2["RandomState methods<br/>(normal, uniform, poisson, etc.)"]
        KERN1["_kernels.py<br/>Custom distribution kernels"]
        CDIST["cupy_distributions.cu<br/>Device-side kernels"]
    end
    
    subgraph "Execution Layer"
        CURAND1["cuRAND Host API<br/>(Legacy RandomState)"]
        CURAND2["cuRAND Device API<br/>(Modern Generator)"]
        CUSTOM1["ElementwiseKernel<br/>(Legacy Custom Kernels)"]
        RK_STATE["rk_state struct<br/>xor128 PRNG state"]
    end
    
    API1 --> STATE2
    API2 --> STATE1
    API3 --> BIT1
    API4 --> BIT1
    
    STATE2 --> STATE1
    STATE4 --> STATE1
    BIT1 --> CDIST
    
    API1 --> DIST1
    API2 --> DIST2
    DIST1 --> API2
    DIST2 --> KERN1
    DIST2 --> CURAND1
    
    CDIST --> CURAND2
    KERN1 --> RK_STATE
    CUSTOM1 --> RK_STATE
```

Sources: [cupy/random/__init__.py:22-118](), [cupy/random/_generator.py:46-72](), [cupy/random/_generator_api.pyx:81-101](), [cupy/random/_kernels.py:72-117](), [cupy/random/cupy_distributions.cu:16-66]()

## Modern Generator API

The modern API follows the NumPy 1.17+ design, separating the user-facing `Generator` from the underlying `BitGenerator`.

### BitGenerators and cuRAND Device API
Unlike the legacy `RandomState`, which uses the cuRAND Host API, the new `BitGenerator` classes (`XORWOW`, `MRG32k3a`, `Philox4x3210`) allocate and manage PRNG states directly on the GPU using cuRAND device-side structures.

| BitGenerator | cuRAND Device State | Implementation |
|--------------|---------------------|----------------|
| `XORWOW` | `curandState` | [cupy/random/_bit_generator.pyx:129-148]() |
| `MRG32k3a` | `curandStateMRG32k3a` | [cupy/random/_bit_generator.pyx:150-169]() |
| `Philox4x3210` | `curandStatePhilox4_32_10_t` | [cupy/random/_bit_generator.pyx:171-187]() |

These states are initialized via `init_curand_generator` in [cupy/random/cupy_distributions.cu:105-109](), which launches the `init_curand` kernel to set up states for thousands of threads.

### Distribution Dispatch (cupy_distributions.cu)
The `Generator` API dispatches calls to C++ templates in `cupy_distributions.cu`. A `generator_dispatcher` [cupy/random/cupy_distributions.cu:70-79]() uses the generator ID to select the correct `curand_pseudo_state` wrapper, allowing the same distribution logic to work across different BitGenerators.

**Modern Distribution Implementation:**
- **Standard Normal:** Uses `curand_normal` or `curand_normal_double` [cupy/random/cupy_distributions.cu:59-65]().
- **Gamma:** Implements the Marsaglia and Tsang method [cupy/random/cupy_distributions.cu:128-166]().
- **Beta:** Implements Johnk's algorithm or uses the Gamma-based approach [cupy/random/cupy_distributions.cu:169-197]().
- **Binomial:** Uses a specialized `rk_binomial_state` [cupy/random/cupy_distributions.cuh:22-26]() for performance.

Sources: [cupy/random/_generator_api.pyx:17-74](), [cupy/random/cupy_distributions.cu:70-109](), [cupy/random/_bit_generator.pyx:70-88]()

## Legacy RandomState System

The `RandomState` class [cupy/random/_generator.py:46-72]() provides the legacy interface. It maintains a cuRAND host-side generator handle created via `curand.createGenerator` [cupy/random/_generator.py:84]().

### Custom Distribution Kernels (_kernels.py)
For distributions not natively supported by the cuRAND host API (like `beta`, `binomial`, or `chisquare`), `RandomState` uses custom `ElementwiseKernel` implementations found in `_kernels.py`. These kernels rely on a per-thread `rk_state` [cupy/random/_kernels.py:73-87]() which implements a XOR128 PRNG.

**Key Custom Kernels:**
- `beta_kernel`: [cupy/random/_generator.py:129]() calls kernel defined in `_kernels.py`.
- `binomial_kernel`: [cupy/random/_generator.py:144]() calls kernel defined in `_kernels.py`.
- `standard_gamma_kernel`: [cupy/random/_generator.py:178]() used for Dirichlet and Gamma distributions.

Sources: [cupy/random/_generator.py:74-130](), [cupy/random/_kernels.py:72-117]()

## State and Device Management

CuPy maintains per-device state to ensure that random sequences are isolated and reproducible across multi-GPU setups.

### Per-Device RandomState
The global random state for the current device is managed via `get_random_state()` [cupy/random/_generator.py:97](). This function retrieves or creates a `RandomState` instance stored in a per-device cache.

### SeedSequence Integration
The modern `BitGenerator` uses `numpy.random.SeedSequence` to derive initial states [cupy/random/_bit_generator.pyx:47-52](). This ensures that seeds provided as integers or arrays are expanded into high-quality entropy for the thousands of GPU threads required by cuRAND device states.

**Data Flow: Seeding a BitGenerator**
```mermaid
graph LR
    S["User Seed (int/array)"] --> SS["numpy.random.SeedSequence"]
    SS --> BG["BitGenerator.__init__"]
    BG --> GEN["generate_state(1, uint32)"]
    GEN --> INIT["init_curand (CUDA Kernel)"]
    INIT --> STATE["Device-side curandState array"]
```

Sources: [cupy/random/_generator.py:1368-1398](), [cupy/random/_bit_generator.pyx:41-54](), [cupy/random/_bit_generator.pyx:72-87]()

## Summary of Implementation Paths

| Feature | Modern API (`Generator`) | Legacy API (`RandomState`) |
|---------|-------------------------|----------------------------|
| **Backend** | cuRAND Device API kernels | cuRAND Host API library calls |
| **State Location** | GPU Memory (`_state` ndarray) | cuRAND Internal (Host-managed) |
| **Seeding** | `SeedSequence` | Simple `uint64` seed |
| **Distributions** | `cupy_distributions.cu` (C++) | `_kernels.py` (Python/CUDA strings) |
| **ROCm Support** | Requires ROCm 4.3+ | Available in older versions |

Sources: [cupy/random/__init__.py:40-47](), [cupy/random/_generator_api.pyx:103-105](), [cupy/random/_bit_generator.pyx:84-87](), [cupy/random/cupy_distributions.cu:13-15]()

---

# Page: Sparse Matrix Operations

# Sparse Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy_backends/cuda/cupy_cusparse.h](cupy_backends/cuda/cupy_cusparse.h)
- [cupy_backends/cuda/libs/cusparse.pxd](cupy_backends/cuda/libs/cusparse.pxd)
- [cupy_backends/cuda/libs/cusparse.pyx](cupy_backends/cuda/libs/cusparse.pyx)
- [cupy_backends/cuda/libs/cusparselt.pxd](cupy_backends/cuda/libs/cusparselt.pxd)
- [cupy_backends/cuda/libs/cusparselt.pyx](cupy_backends/cuda/libs/cusparselt.pyx)
- [cupy_backends/cupy_cusparselt.h](cupy_backends/cupy_cusparselt.h)
- [cupy_backends/cupy_profiler.h](cupy_backends/cupy_profiler.h)
- [cupy_backends/cupy_sparse.h](cupy_backends/cupy_sparse.h)
- [cupy_backends/hip/cupy_hipsparse.h](cupy_backends/hip/cupy_hipsparse.h)
- [cupy_backends/stub/cupy_cusparse.h](cupy_backends/stub/cupy_cusparse.h)
- [cupy_backends/stub/cupy_cusparselt.h](cupy_backends/stub/cupy_cusparselt.h)
- [cupyx/_runtime.py](cupyx/_runtime.py)
- [cupyx/cusparse.py](cupyx/cusparse.py)
- [cupyx/scipy/sparse/__init__.py](cupyx/scipy/sparse/__init__.py)
- [cupyx/scipy/sparse/_base.py](cupyx/scipy/sparse/_base.py)
- [cupyx/scipy/sparse/_compressed.py](cupyx/scipy/sparse/_compressed.py)
- [cupyx/scipy/sparse/_construct.py](cupyx/scipy/sparse/_construct.py)
- [cupyx/scipy/sparse/_coo.py](cupyx/scipy/sparse/_coo.py)
- [cupyx/scipy/sparse/_csc.py](cupyx/scipy/sparse/_csc.py)
- [cupyx/scipy/sparse/_csr.py](cupyx/scipy/sparse/_csr.py)
- [cupyx/scipy/sparse/_data.py](cupyx/scipy/sparse/_data.py)
- [cupyx/scipy/sparse/_dia.py](cupyx/scipy/sparse/_dia.py)
- [cupyx/scipy/sparse/_index.py](cupyx/scipy/sparse/_index.py)
- [cupyx/scipy/sparse/linalg/__init__.py](cupyx/scipy/sparse/linalg/__init__.py)
- [cupyx/scipy/sparse/linalg/_eigen.py](cupyx/scipy/sparse/linalg/_eigen.py)
- [cupyx/scipy/sparse/linalg/_iterative.py](cupyx/scipy/sparse/linalg/_iterative.py)
- [cupyx/scipy/sparse/linalg/_lobpcg.py](cupyx/scipy/sparse/linalg/_lobpcg.py)
- [cupyx/scipy/sparse/linalg/_norm.py](cupyx/scipy/sparse/linalg/_norm.py)
- [cupyx/scipy/sparse/linalg/_solve.py](cupyx/scipy/sparse/linalg/_solve.py)
- [cupyx/tools/_hipsparse_stub_mapper.py](cupyx/tools/_hipsparse_stub_mapper.py)
- [docs/source/reference/sparse.rst](docs/source/reference/sparse.rst)
- [examples/cusparselt/matmul.py](examples/cusparselt/matmul.py)
- [pyproject.toml](pyproject.toml)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_base.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_base.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_construct.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_construct.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_coo.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_coo.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_csc.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_csc.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_csr.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_csr.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_dia.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_dia.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_linalg.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_linalg.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_sparse_int64_indices.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_sparse_int64_indices.py)

</details>



This page documents CuPy's implementation of sparse matrices, which are specialized data structures for efficiently storing and manipulating matrices containing mostly zero elements. CuPy provides GPU-accelerated sparse matrix operations that are compatible with SciPy's sparse module.

## Sparse Matrix Architecture

CuPy implements several sparse matrix formats that inherit from the `spmatrix` base class [cupyx/scipy/sparse/_base.py:26-576](). CSR and CSC formats additionally use `IndexMixin` for advanced indexing [cupyx/scipy/sparse/_index.py:1-20](). These operations are heavily accelerated using `cuSPARSE` on NVIDIA GPUs and `hipSPARSE` on AMD GPUs [cupyx/cusparse.py:1-50]().

**Architecture Diagram**
```mermaid
graph TD
    spmatrix["spmatrix<br/>(cupyx.scipy.sparse._base)"]
    IndexMixin["IndexMixin<br/>(cupyx.scipy.sparse._index)"]
    
    csr["csr_matrix<br/>(cupyx.scipy.sparse._csr)"]
    csc["csc_matrix<br/>(cupyx.scipy.sparse._csc)"]
    coo["coo_matrix<br/>(cupyx.scipy.sparse._coo)"]
    dia["dia_matrix<br/>(cupyx.scipy.sparse._dia)"]
    
    spmatrix --> csr
    spmatrix --> csc
    spmatrix --> coo
    spmatrix --> dia
    
    IndexMixin --> csr
    IndexMixin --> csc
    
    cusparse_py["cupyx.cusparse"]
    cusparse_backend["cupy_backends.cuda.libs.cusparse"]
    
    csr -.->|"dispatch"| cusparse_py
    csc -.->|"dispatch"| cusparse_py
    cusparse_py --> cusparse_backend
    
    subgraph "Hardware Libraries"
        cuSPARSE["cuSPARSE (CUDA)"]
        hipSPARSE["hipSPARSE (ROCm)"]
    end
    
    cusparse_backend --> cuSPARSE
    cusparse_backend --> hipSPARSE
```
Sources: [cupyx/scipy/sparse/_base.py:26-576](), [cupyx/scipy/sparse/_index.py:1-20](), [cupyx/scipy/sparse/__init__.py:1-45](), [cupyx/cusparse.py:1-50]()

## Sparse Matrix Formats

CuPy implements several sparse matrix formats, each optimized for different usage patterns [cupyx/scipy/sparse/__init__.py:6-13]():

| Format | Class Name | Storage Arrays | Best For |
|--------|-----------|----------------|----------|
| CSR | `csr_matrix` | `data`, `indices`, `indptr` | Row operations, matrix-vector products |
| CSC | `csc_matrix` | `data`, `indices`, `indptr` | Column operations |
| COO | `coo_matrix` | `data`, `row`, `col` | Construction, conversion |
| DIA | `dia_matrix` | `data` (2D), `offsets` | Diagonal-dominant matrices |

Sources: [cupyx/scipy/sparse/__init__.py:6-13](), [cupyx/scipy/sparse/_base.py:26-90](), [cupyx/scipy/sparse/_csr.py:23-52](), [cupyx/scipy/sparse/_csc.py:18-40]()

### CSR (Compressed Sparse Row)

CSR (`cupyx.scipy.sparse.csr_matrix`) stores a sparse matrix using three arrays [cupyx/scipy/sparse/_csr.py:36-41]():
- `data`: Non-zero values.
- `indices`: Column indices for each non-zero value.
- `indptr`: Pointers to the start of each row in `data` and `indices`.

By default, indices and indptr use `int32`. However, CuPy supports `int64` indices for matrices where the index values or the number of non-zero elements exceed `INT32_MAX` [tests/cupyx_tests/scipy_tests/sparse_tests/test_sparse_int64_indices.py:14-35]().

**CSR Storage Layout**
```mermaid
graph TD
    subgraph "Matrix View"
        M["[[0, 1, 0, 0],<br/> [0, 0, 0, 2],<br/> [0, 0, 3, 0]]"]
    end
    
    subgraph "CSR Code Entities"
        data["csr_matrix.data = [1, 2, 3]"]
        indices["csr_matrix.indices = [1, 3, 2]"]
        indptr["csr_matrix.indptr = [0, 1, 2, 3]"]
    end
    
    M --> data
    M --> indices
    M --> indptr
```
Sources: [cupyx/scipy/sparse/_csr.py:23-76](), [tests/cupyx_tests/scipy_tests/sparse_tests/test_csr.py:25-32](), [tests/cupyx_tests/scipy_tests/sparse_tests/test_sparse_int64_indices.py:26-35]()

## Advanced Indexing with IndexMixin

CSR and CSC matrices support advanced indexing through the `IndexMixin` class [cupyx/scipy/sparse/_index.py:30](). This provides NumPy-style indexing using specialized ElementwiseKernels to maintain performance on the GPU.

**Indexing Data Flow**
```mermaid
graph TD
    getitem["__getitem__(key)"]
    setitem["__setitem__(key, value)"]
    
    subgraph "Indexing Logic (IndexMixin)"
        parse["_parse_indices(key)"]
        major["_get_csr_submatrix_major_axis"]
        minor["_get_csr_submatrix_minor_axis"]
    end
    
    subgraph "GPU Kernels (cupy._core.ElementwiseKernel)"
        K1["_compress_getitem_kern"]
        K2["_csr_row_index_ker"]
        K3["_insert_many_populate_arrays"]
    end
    
    getitem --> parse
    setitem --> parse
    
    parse -->|"Major Slice"| major
    parse -->|"Minor Slice"| minor
    parse -->|"Integer Index"| K1
    parse -->|"Row Array"| K2
    setitem -->|"Batch Update"| K3
```
Sources: [cupyx/scipy/sparse/_index.py:28-31](), [cupyx/scipy/sparse/_index.py:46-68](), [cupyx/scipy/sparse/_index.py:71-85](), [cupyx/scipy/sparse/_index.py:115-138](), [cupyx/scipy/sparse/_index.py:184-215]()

## Sparse Linear Algebra

CuPy provides a high-performance linear algebra suite for sparse matrices in `cupyx.scipy.sparse.linalg`.

### Iterative Solvers
CuPy implements several iterative methods for solving `Ax = b`:
- `lsqr`: Solves linear systems with QR decomposition using `cuSOLVER` [cupyx/scipy/sparse/linalg/_solve.py:24-87]().
- `lsmr`: Iterative solver for least-squares problems [cupyx/scipy/sparse/linalg/_solve.py:90-165]().
- Iterative methods like `cg`, `gmres`, and `cgs` are available in `cupyx.scipy.sparse.linalg._iterative`.

### Eigenvalue Solvers
- `eigsh`: Find eigenvalues and eigenvectors of a real symmetric or complex Hermitian matrix [tests/cupyx_tests/scipy_tests/sparse_tests/test_linalg.py:136-162]().
- `lobpcg`: Locally Optimal Block Preconditioned Conjugate Gradient method for large symmetric eigenvalue problems [cupyx/scipy/sparse/linalg/_lobpcg.py:1-20]().

### Matrix Norms
The `cupyx.scipy.sparse.linalg.norm` function supports various matrix and vector norms (Frobenius, infinity, 1-norm, etc.) optimized for sparse structures [tests/cupyx_tests/scipy_tests/sparse_tests/test_linalg.py:82-93]().

Sources: [cupyx/scipy/sparse/linalg/_solve.py:24-165](), [tests/cupyx_tests/scipy_tests/sparse_tests/test_linalg.py:82-162](), [cupyx/scipy/sparse/linalg/_eigen.py:14-40]()

## Construction and Utilities

CuPy provides utilities for building and manipulating sparse matrices:
- **Stacking**: `vstack`, `hstack`, and `bmat` for combining matrices [cupyx/scipy/sparse/_construct.py:1-50]().
- **Kronecker Product**: `kron` for sparse matrices.
- **Random Generation**: `cupyx.scipy.sparse.random` generates random sparse matrices with specified density [tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py:91-91]().
- **Reductions**: `_compressed_sparse_matrix` implements GPU-side reductions for `min`, `max`, `argmin`, and `argmax` using `RawModule` kernels [cupyx/scipy/sparse/_compressed.py:32-172]().

Sources: [cupyx/scipy/sparse/_construct.py:1-50](), [cupyx/scipy/sparse/_compressed.py:32-172](), [tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py:91-91]()

## cuSPARSE and hipSPARSE Integration

CuPy abstracts the underlying vendor library (cuSPARSE for NVIDIA, hipSPARSE for AMD) through a unified interface in `cupyx.cusparse`.

**Library Dispatch Table**
| Feature | cuSPARSE Function (CUDA) | hipSPARSE Function (ROCm) |
|---------|--------------------------|---------------------------|
| SpMV | `cusparseSpMV` | `hipsparseSpMV` |
| SpMM | `cusparseSpMM` | `hipsparseSpMM` |
| CSR to COO | `cusparseXcsr2coo` | `hipsparseXcsr2coo` |
| CSR to CSC | `cusparseXcsr2csc` | `hipsparseXcsr2csc` |
| Matrix Addition | `csrgeam2` / `csrgeam` | `hipsparseXcsrgeam` |

Sources: [cupyx/cusparse.py:156-200](), [cupyx/scipy/sparse/_index.py:141-162](), [cupy_backends/cuda/libs/cusparse.pyx:62-160](), [cupy_backends/hip/cupy_hipsparse.h:164-240]()

## Performance and Compatibility

1. **Int64 Support**: CuPy handles large matrices by promoting indices to `int64` when necessary [tests/cupyx_tests/scipy_tests/sparse_tests/test_sparse_int64_indices.py:18-24](). If cuSPARSE generic APIs are unavailable for `int64`, CuPy falls back to pure-CuPy implementations like `searchsorted` for `indptr` expansion [cupyx/cusparse.py:68-98]().
2. **Canonical Format**: Operations like `sum_duplicates()` and `sort_indices()` ensure the matrix is in a canonical form expected by many cuSPARSE routines [cupyx/scipy/sparse/_csr.py:87-90]().
3. **Efficiency Warnings**: Comparing sparse matrices using `==` or `!=` with scalars can be inefficient (triggering densification); CuPy issues `SparseEfficiencyWarning` in these cases [cupyx/scipy/sparse/_csr.py:145-155]().

Sources: [tests/cupyx_tests/scipy_tests/sparse_tests/test_sparse_int64_indices.py:18-24](), [cupyx/cusparse.py:68-98](), [cupyx/scipy/sparse/_csr.py:145-155](), [cupyx/scipy/sparse/_compressed.py:175-186]()

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/cuda/nccl.py](cupy/cuda/nccl.py)
- [cupy_backends/cuda/cupy_nccl.h](cupy_backends/cuda/cupy_nccl.h)
- [cupy_backends/cuda/libs/nccl.pxd](cupy_backends/cuda/libs/nccl.pxd)
- [cupy_backends/cuda/libs/nccl.pyx](cupy_backends/cuda/libs/nccl.pyx)
- [cupy_backends/cupy_nccl.h](cupy_backends/cupy_nccl.h)
- [cupy_backends/hip/cupy_rccl.h](cupy_backends/hip/cupy_rccl.h)
- [cupy_backends/stub/cupy_nccl.h](cupy_backends/stub/cupy_nccl.h)
- [cupyx/distributed/__init__.py](cupyx/distributed/__init__.py)
- [cupyx/distributed/_comm.py](cupyx/distributed/_comm.py)
- [cupyx/distributed/_init.py](cupyx/distributed/_init.py)
- [cupyx/distributed/_klv_utils.py](cupyx/distributed/_klv_utils.py)
- [cupyx/distributed/_nccl_comm.py](cupyx/distributed/_nccl_comm.py)
- [cupyx/distributed/_store.py](cupyx/distributed/_store.py)
- [cupyx/distributed/_store_actions.py](cupyx/distributed/_store_actions.py)
- [cupyx/distributed/array/__init__.py](cupyx/distributed/array/__init__.py)
- [cupyx/distributed/array/_array.py](cupyx/distributed/array/_array.py)
- [cupyx/distributed/array/_chunk.py](cupyx/distributed/array/_chunk.py)
- [cupyx/distributed/array/_data_transfer.py](cupyx/distributed/array/_data_transfer.py)
- [cupyx/distributed/array/_elementwise.py](cupyx/distributed/array/_elementwise.py)
- [cupyx/distributed/array/_index_arith.py](cupyx/distributed/array/_index_arith.py)
- [cupyx/distributed/array/_linalg.py](cupyx/distributed/array/_linalg.py)
- [cupyx/distributed/array/_modes.py](cupyx/distributed/array/_modes.py)
- [cupyx/distributed/array/_reduction.py](cupyx/distributed/array/_reduction.py)
- [docs/source/reference/distributed.rst](docs/source/reference/distributed.rst)
- [tests/cupy_tests/cuda_tests/test_cusolver.py](tests/cupy_tests/cuda_tests/test_cusolver.py)
- [tests/cupy_tests/cuda_tests/test_nccl.py](tests/cupy_tests/cuda_tests/test_nccl.py)
- [tests/cupyx_tests/distributed_tests/comm_runner.py](tests/cupyx_tests/distributed_tests/comm_runner.py)
- [tests/cupyx_tests/distributed_tests/test_array_nccl.py](tests/cupyx_tests/distributed_tests/test_array_nccl.py)
- [tests/cupyx_tests/distributed_tests/test_comm.py](tests/cupyx_tests/distributed_tests/test_comm.py)
- [tests/cupyx_tests/distributed_tests/test_linalg.py](tests/cupyx_tests/distributed_tests/test_linalg.py)
- [tests/cupyx_tests/distributed_tests/test_store.py](tests/cupyx_tests/distributed_tests/test_store.py)

</details>



The `cupyx.distributed` module provides high-level and low-level abstractions for multi-GPU and multi-node computing. It leverages NVIDIA's Collective Communications Library (NCCL) for optimized communication primitives and provides a `DistributedArray` abstraction for transparent data sharding across multiple devices.

## Collective Communication and NCCL Backend

CuPy utilizes NCCL to perform collective operations such as `all_reduce`, `broadcast`, `scatter`, and `gather`. The core interface for these operations is the `NCCLBackend` class [cupyx/distributed/_nccl_comm.py:60](), which manages the lifecycle of NCCL communicators and maps CuPy array types to NCCL-compatible data types.

### Initialization and Rendezvous
To initialize a distributed environment, CuPy uses a "Rendezvous" mechanism to exchange NCCL unique IDs across processes.
*   **TCP Store**: A built-in `TCPStore` [cupyx/distributed/_store.py:47-58]() runs on rank 0 to coordinate the exchange of the NCCL ID. It uses a `server_loop` [cupyx/distributed/_store.py:79-97]() to process requests from other ranks.
*   **MPI**: If `mpi4py` is available, initialization can be delegated to MPI, where rank 0 calls `nccl.get_unique_id()` and broadcasts it via `MPI.COMM_WORLD.bcast` [cupyx/distributed/_nccl_comm.py:86-98]().
*   **Process Group**: The `init_process_group` function is the entry point for setting up the communication backend [cupyx/distributed/_init.py:12-25]().

### Collective Operations Flow
The `NCCLBackend` dispatches calls to specialized communicators based on the input type. It supports both dense arrays and sparse matrices by selecting between `_DenseNCCLCommunicator` and `_SparseNCCLCommunicator` [cupyx/distributed/_nccl_comm.py:129-138]().

| Operation | Description | Implementation |
| :--- | :--- | :--- |
| `all_reduce` | Reduces values across all GPUs and distributes the result to all. | [cupyx/distributed/_nccl_comm.py:139-152]() |
| `broadcast` | Copies a buffer from one root rank to all other ranks. | [cupyx/distributed/_nccl_comm.py:172-185]() |
| `reduce_scatter` | Reduces values and scatters the result across ranks. | [cupyx/distributed/_nccl_comm.py:187-204]() |
| `all_gather` | Gathers data from all ranks and distributes the combined result to all. | [cupyx/distributed/_nccl_comm.py:206-221]() |
| `send`/`recv` | Point-to-point communication between specific ranks. | [cupyx/distributed/_nccl_comm.py:223-252]() |
| `barrier` | Synchronizes all ranks in the group. | [cupyx/distributed/_nccl_comm.py:289-293]() |

**Sources:** [cupyx/distributed/_nccl_comm.py:60-110](), [cupyx/distributed/_store.py:47-114](), [cupy_backends/cuda/libs/nccl.pyx:159-171](), [cupyx/distributed/_nccl_comm.py:129-138]()

## Distributed Array Abstraction

The `DistributedArray` class [cupyx/distributed/array/_array.py:65-117]() extends `cupy.ndarray` to represent an array split into "chunks" across multiple CUDA devices.

### Sharding and Chunk Management
A `DistributedArray` is defined by a `chunks_map`, which maps device IDs to lists of `_Chunk` objects [cupyx/distributed/array/_array.py:96-100]().
*   **_Chunk**: Represents a slice of the global array residing on a specific device [cupyx/distributed/array/_chunk.py:51-70](). It contains the actual `ndarray` (or an `_ArrayPlaceholder` [cupyx/distributed/array/_chunk.py:24-49]()) and a CUDA `Event` [cupyx/distributed/array/_chunk.py:53]() to track when data is ready.
*   **Index Mapping**: Defines how the global array space is partitioned. Each chunk stores its global index slice [cupyx/distributed/array/_chunk.py:54]().
*   **Async Updates**: Chunks support partial updates through an internal `updates` list, allowing for asynchronous communication and lazy evaluation. Updates are applied in-place during a `flush()` call [cupyx/distributed/array/_chunk.py:114-135]().

### Execution and Mode Management
`DistributedArray` uses "Modes" to determine how overlapping chunks are combined.
*   **REPLICA**: Overlapping segments are guaranteed to have identical values [cupyx/distributed/array/_array.py:132-133]().
*   **SUM/MIN/MAX/PROD**: Overlapping segments represent partial results that must be reduced (e.g., in a distributed sum-reduction) [cupyx/distributed/array/_array.py:137-140]().

#### Data Flow: Distributed Element-wise Operations
When a `ufunc` or `ElementwiseKernel` is called on a `DistributedArray`, the execution follows this flow:
1.  **Mode Alignment**: Arguments are converted to `REPLICA` mode via `_to_op_mode` [cupyx/distributed/array/_elementwise.py:68-76]().
2.  **Update Flushing**: Any pending asynchronous updates on chunks are applied using `chunk.flush()` [cupyx/distributed/array/_elementwise.py:45-48]().
3.  **Kernel Execution**: The operation is dispatched to each device owning chunks [cupyx/distributed/array/_elementwise.py:95-128](). If arguments have different `index_map` configurations, peer-to-peer access or resharding is triggered [cupyx/distributed/array/_elementwise.py:174-193]().

**Sources:** [cupyx/distributed/array/_array.py:65-184](), [cupyx/distributed/array/_chunk.py:51-112](), [cupyx/distributed/array/_elementwise.py:77-171]()

## System Architecture Diagrams

### Distributed Communication Entity Mapping
This diagram bridges the high-level `NCCLBackend` with the low-level `nccl` wrappers and the synchronization `TCPStore`.

```mermaid
graph TD
    subgraph "cupyx.distributed (Python Space)"
        A["NCCLBackend"] -- "initializes" --> B["NcclCommunicator"]
        A -- "synchronizes via" --> C["TCPStoreProxy"]
        C -- "requests" --> D["TCPStore"]
    end

    subgraph "cupy_backends (C++/Cython Space)"
        B -- "wraps" --> E["ncclComm_t"]
        B -- "invokes" --> F["ncclCommInitRank"]
        B -- "invokes" --> G["_ncclAllReduce"]
        B -- "invokes" --> H["ncclSend/ncclRecv"]
    end

    subgraph "Network/Inter-process"
        D -- "listens on" --> I["_DEFAULT_PORT (13333)"]
        J["Rank N"] -- "connects to" --> I
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [cupyx/distributed/_nccl_comm.py:60-109](), [cupyx/distributed/_store.py:47-156](), [cupy_backends/cuda/libs/nccl.pyx:37-81]()

### DistributedArray Data Flow
This diagram illustrates how a global operation on a `DistributedArray` is decomposed into local chunk operations and cross-device transfers.

```mermaid
graph TD
    subgraph "DistributedArray (Global Object)"
        DA["DistributedArray"] -- "manages" --> CM["_chunks_map"]
    end

    subgraph "Device Execution (Local)"
        CM -- "contains" --> CH["_Chunk"]
        CH -- "wraps" --> ND["cupy.ndarray"]
        CH -- "queues" --> UP["_PartialUpdate"]
    end

    subgraph "Data Transfer Logic"
        TR["_data_transfer._transfer"] -- "uses" --> COMM["_Communicator"]
        COMM -- "records" --> EV["cupy.cuda.Event"]
    end

    DA -- "reshard()" --> TR
    TR -- "populates" --> UP
    CH -- "flush()" --> ND
    UP -- "waits for" --> EV
    EV -- "signals" --> ND
```
**Sources:** [cupyx/distributed/array/_array.py:65-117](), [cupyx/distributed/array/_chunk.py:114-135](), [cupyx/distributed/array/_data_transfer.py:13-55]()

## Key Components Table

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `NCCLBackend` | [cupyx/distributed/_nccl_comm.py:60]() | High-level interface for collective communication. |
| `NcclCommunicator` | [cupy/cuda/nccl.py:44]() | Core wrapper for the NCCL communicator handle. |
| `TCPStore` | [cupyx/distributed/_store.py:47]() | Server-side implementation for multi-process coordination. |
| `TCPStoreProxy` | [cupyx/distributed/_store.py:115]() | Client-side proxy for ranks to communicate with `TCPStore`. |
| `DistributedArray` | [cupyx/distributed/array/_array.py:65]() | Main container for multi-GPU sharded arrays. |
| `_Chunk` | [cupyx/distributed/array/_chunk.py:51]() | Local data fragment and its associated update queue. |
| `_AsyncData` | [cupyx/distributed/array/_data_transfer.py:13]() | Internal wrapper for asynchronous data and completion events. |
| `Mode` | [cupyx/distributed/array/_modes.py:12]() | Base class for reduction/replica semantics (SUM, MAX, etc.). |

**Sources:** [cupyx/distributed/_nccl_comm.py:60-61](), [cupyx/distributed/_store.py:47-50](), [cupyx/distributed/array/_array.py:65-69](), [cupyx/distributed/array/_chunk.py:51-54](), [cupyx/distributed/array/_data_transfer.py:13-16]()

---

# Page: cupyx.scipy Ecosystem

# cupyx.scipy Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.pfnci/linux/tests/cuda-rapids.Dockerfile](.pfnci/linux/tests/cuda-rapids.Dockerfile)
- [.pfnci/linux/tests/cuda-rapids.sh](.pfnci/linux/tests/cuda-rapids.sh)
- [cupy/_statistics/order.py](cupy/_statistics/order.py)
- [cupyx/_texture.py](cupyx/_texture.py)
- [cupyx/scipy/_lib/__init__.py](cupyx/scipy/_lib/__init__.py)
- [cupyx/scipy/_lib/_util.py](cupyx/scipy/_lib/_util.py)
- [cupyx/scipy/interpolate/__init__.py](cupyx/scipy/interpolate/__init__.py)
- [cupyx/scipy/interpolate/_bspline.py](cupyx/scipy/interpolate/_bspline.py)
- [cupyx/scipy/interpolate/_bspline2.py](cupyx/scipy/interpolate/_bspline2.py)
- [cupyx/scipy/interpolate/_cubic.py](cupyx/scipy/interpolate/_cubic.py)
- [cupyx/scipy/interpolate/_interpnd.py](cupyx/scipy/interpolate/_interpnd.py)
- [cupyx/scipy/interpolate/_interpolate.py](cupyx/scipy/interpolate/_interpolate.py)
- [cupyx/scipy/interpolate/_ndbspline.py](cupyx/scipy/interpolate/_ndbspline.py)
- [cupyx/scipy/interpolate/_polyint.py](cupyx/scipy/interpolate/_polyint.py)
- [cupyx/scipy/interpolate/_rbfinterp.py](cupyx/scipy/interpolate/_rbfinterp.py)
- [cupyx/scipy/interpolate/_rgi.py](cupyx/scipy/interpolate/_rgi.py)
- [cupyx/scipy/linalg/__init__.py](cupyx/scipy/linalg/__init__.py)
- [cupyx/scipy/linalg/_decomp_lu.py](cupyx/scipy/linalg/_decomp_lu.py)
- [cupyx/scipy/linalg/_matfuncs.py](cupyx/scipy/linalg/_matfuncs.py)
- [cupyx/scipy/linalg/_solve_triangular.py](cupyx/scipy/linalg/_solve_triangular.py)
- [cupyx/scipy/linalg/_special_matrices.py](cupyx/scipy/linalg/_special_matrices.py)
- [cupyx/scipy/linalg/_uarray.py](cupyx/scipy/linalg/_uarray.py)
- [cupyx/scipy/ndimage/__init__.py](cupyx/scipy/ndimage/__init__.py)
- [cupyx/scipy/ndimage/_bbox_slices.pxd](cupyx/scipy/ndimage/_bbox_slices.pxd)
- [cupyx/scipy/ndimage/_bbox_slices.pyx](cupyx/scipy/ndimage/_bbox_slices.pyx)
- [cupyx/scipy/ndimage/_filters.py](cupyx/scipy/ndimage/_filters.py)
- [cupyx/scipy/ndimage/_filters_core.py](cupyx/scipy/ndimage/_filters_core.py)
- [cupyx/scipy/ndimage/_filters_generic.py](cupyx/scipy/ndimage/_filters_generic.py)
- [cupyx/scipy/ndimage/_fourier.py](cupyx/scipy/ndimage/_fourier.py)
- [cupyx/scipy/ndimage/_interp_kernels.py](cupyx/scipy/ndimage/_interp_kernels.py)
- [cupyx/scipy/ndimage/_interpolation.py](cupyx/scipy/ndimage/_interpolation.py)
- [cupyx/scipy/ndimage/_measurements.py](cupyx/scipy/ndimage/_measurements.py)
- [cupyx/scipy/ndimage/_morphology.py](cupyx/scipy/ndimage/_morphology.py)
- [cupyx/scipy/ndimage/_spline_kernel_weights.py](cupyx/scipy/ndimage/_spline_kernel_weights.py)
- [cupyx/scipy/ndimage/_spline_prefilter_core.py](cupyx/scipy/ndimage/_spline_prefilter_core.py)
- [cupyx/scipy/ndimage/_util.py](cupyx/scipy/ndimage/_util.py)
- [cupyx/scipy/signal/__init__.py](cupyx/scipy/signal/__init__.py)
- [cupyx/scipy/signal/_arraytools.py](cupyx/scipy/signal/_arraytools.py)
- [cupyx/scipy/signal/_bsplines.py](cupyx/scipy/signal/_bsplines.py)
- [cupyx/scipy/signal/_filter_design.py](cupyx/scipy/signal/_filter_design.py)
- [cupyx/scipy/signal/_fir_filter_design.py](cupyx/scipy/signal/_fir_filter_design.py)
- [cupyx/scipy/signal/_iir_filter_conversions.py](cupyx/scipy/signal/_iir_filter_conversions.py)
- [cupyx/scipy/signal/_iir_filter_design.py](cupyx/scipy/signal/_iir_filter_design.py)
- [cupyx/scipy/signal/_iir_utils.py](cupyx/scipy/signal/_iir_utils.py)
- [cupyx/scipy/signal/_ltisys.py](cupyx/scipy/signal/_ltisys.py)
- [cupyx/scipy/signal/_max_len_seq.py](cupyx/scipy/signal/_max_len_seq.py)
- [cupyx/scipy/signal/_peak_finding.py](cupyx/scipy/signal/_peak_finding.py)
- [cupyx/scipy/signal/_polyutils.py](cupyx/scipy/signal/_polyutils.py)
- [cupyx/scipy/signal/_resample.py](cupyx/scipy/signal/_resample.py)
- [cupyx/scipy/signal/_savitzky_golay.py](cupyx/scipy/signal/_savitzky_golay.py)
- [cupyx/scipy/signal/_signaltools.py](cupyx/scipy/signal/_signaltools.py)
- [cupyx/scipy/signal/_signaltools_core.py](cupyx/scipy/signal/_signaltools_core.py)
- [cupyx/scipy/signal/_spectral.py](cupyx/scipy/signal/_spectral.py)
- [cupyx/scipy/signal/_spectral_impl.py](cupyx/scipy/signal/_spectral_impl.py)
- [cupyx/scipy/signal/_splines.py](cupyx/scipy/signal/_splines.py)
- [cupyx/scipy/signal/_upfirdn.py](cupyx/scipy/signal/_upfirdn.py)
- [cupyx/scipy/signal/_waveforms.py](cupyx/scipy/signal/_waveforms.py)
- [cupyx/scipy/signal/windows/__init__.py](cupyx/scipy/signal/windows/__init__.py)
- [cupyx/scipy/signal/windows/_windows.py](cupyx/scipy/signal/windows/_windows.py)
- [cupyx/scipy/spatial/__init__.py](cupyx/scipy/spatial/__init__.py)
- [cupyx/scipy/spatial/_delaunay.py](cupyx/scipy/spatial/_delaunay.py)
- [cupyx/scipy/spatial/_kdtree.py](cupyx/scipy/spatial/_kdtree.py)
- [cupyx/scipy/spatial/_kdtree_utils.py](cupyx/scipy/spatial/_kdtree_utils.py)
- [cupyx/scipy/spatial/delaunay_2d/__init__.py](cupyx/scipy/spatial/delaunay_2d/__init__.py)
- [cupyx/scipy/spatial/delaunay_2d/_kernels.py](cupyx/scipy/spatial/delaunay_2d/_kernels.py)
- [cupyx/scipy/spatial/delaunay_2d/_schewchuk.py](cupyx/scipy/spatial/delaunay_2d/_schewchuk.py)
- [cupyx/scipy/spatial/delaunay_2d/_tri.py](cupyx/scipy/spatial/delaunay_2d/_tri.py)
- [cupyx/scipy/spatial/distance.py](cupyx/scipy/spatial/distance.py)
- [cupyx/scipy/special/__init__.py](cupyx/scipy/special/__init__.py)
- [cupyx/scipy/special/_basic.py](cupyx/scipy/special/_basic.py)
- [cupyx/scipy/special/_bessel.py](cupyx/scipy/special/_bessel.py)
- [cupyx/scipy/special/_beta.py](cupyx/scipy/special/_beta.py)
- [cupyx/scipy/special/_convex_analysis.py](cupyx/scipy/special/_convex_analysis.py)
- [cupyx/scipy/special/_digamma.py](cupyx/scipy/special/_digamma.py)
- [cupyx/scipy/special/_ellip.py](cupyx/scipy/special/_ellip.py)
- [cupyx/scipy/special/_erf.py](cupyx/scipy/special/_erf.py)
- [cupyx/scipy/special/_gamma.py](cupyx/scipy/special/_gamma.py)
- [cupyx/scipy/special/_gammaln.py](cupyx/scipy/special/_gammaln.py)
- [cupyx/scipy/special/_loggamma.py](cupyx/scipy/special/_loggamma.py)
- [cupyx/scipy/special/_logsoftmax.py](cupyx/scipy/special/_logsoftmax.py)
- [cupyx/scipy/special/_logsumexp.py](cupyx/scipy/special/_logsumexp.py)
- [cupyx/scipy/special/_polygamma.py](cupyx/scipy/special/_polygamma.py)
- [cupyx/scipy/special/_statistics.py](cupyx/scipy/special/_statistics.py)
- [cupyx/scipy/special/_stats_distributions.py](cupyx/scipy/special/_stats_distributions.py)
- [cupyx/scipy/special/_xlogy.py](cupyx/scipy/special/_xlogy.py)
- [cupyx/scipy/special/_zeta.py](cupyx/scipy/special/_zeta.py)
- [cupyx/scipy/stats/__init__.py](cupyx/scipy/stats/__init__.py)
- [cupyx/scipy/stats/_distributions.py](cupyx/scipy/stats/_distributions.py)
- [cupyx/scipy/stats/_morestats.py](cupyx/scipy/stats/_morestats.py)
- [cupyx/scipy/stats/_stats.py](cupyx/scipy/stats/_stats.py)
- [cupyx/scipy/stats/_stats_py.py](cupyx/scipy/stats/_stats_py.py)
- [docs/source/reference/fftpack.rst](docs/source/reference/fftpack.rst)
- [docs/source/reference/ndimage.rst](docs/source/reference/ndimage.rst)
- [docs/source/reference/scipy.rst](docs/source/reference/scipy.rst)
- [docs/source/reference/scipy_interpolate.rst](docs/source/reference/scipy_interpolate.rst)
- [docs/source/reference/scipy_linalg.rst](docs/source/reference/scipy_linalg.rst)
- [docs/source/reference/scipy_signal.rst](docs/source/reference/scipy_signal.rst)
- [docs/source/reference/scipy_signal_windows.rst](docs/source/reference/scipy_signal_windows.rst)
- [docs/source/reference/scipy_spatial.rst](docs/source/reference/scipy_spatial.rst)
- [docs/source/reference/scipy_spatial_distance.rst](docs/source/reference/scipy_spatial_distance.rst)
- [docs/source/reference/scipy_special.rst](docs/source/reference/scipy_special.rst)
- [docs/source/reference/scipy_stats.rst](docs/source/reference/scipy_stats.rst)
- [docs/source/reference/signal.rst](docs/source/reference/signal.rst)
- [docs/source/reference/special.rst](docs/source/reference/special.rst)
- [docs/source/reference/statistics.rst](docs/source/reference/statistics.rst)
- [docs/source/reference/stats.rst](docs/source/reference/stats.rst)
- [tests/cupy_tests/statistics_tests/test_order.py](tests/cupy_tests/statistics_tests/test_order.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/__init__.py](tests/cupyx_tests/scipy_tests/interpolate_tests/__init__.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_bspline.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_bspline.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_bspline2.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_bspline2.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_fitpack2.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_fitpack2.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_interpnd.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_interpnd.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_ndbspline.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_ndbspline.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_polyint.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_polyint.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_ppoly.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_ppoly.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_rbfinterp.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_rbfinterp.py)
- [tests/cupyx_tests/scipy_tests/interpolate_tests/test_rgi.py](tests/cupyx_tests/scipy_tests/interpolate_tests/test_rgi.py)
- [tests/cupyx_tests/scipy_tests/linalg_tests/test_matfuncs.py](tests/cupyx_tests/scipy_tests/linalg_tests/test_matfuncs.py)
- [tests/cupyx_tests/scipy_tests/linalg_tests/test_special_matrices.py](tests/cupyx_tests/scipy_tests/linalg_tests/test_special_matrices.py)
- [tests/cupyx_tests/scipy_tests/linalg_tests/test_uarray.py](tests/cupyx_tests/scipy_tests/linalg_tests/test_uarray.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_filters.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_filters.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_fourier.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_fourier.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_interpolation.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_interpolation.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_measurements.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_measurements.py)
- [tests/cupyx_tests/scipy_tests/ndimage_tests/test_morphology.py](tests/cupyx_tests/scipy_tests/ndimage_tests/test_morphology.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_bsplines.py](tests/cupyx_tests/scipy_tests/signal_tests/test_bsplines.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_cont2discrete.py](tests/cupyx_tests/scipy_tests/signal_tests/test_cont2discrete.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_dltisys.py](tests/cupyx_tests/scipy_tests/signal_tests/test_dltisys.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_filter_design.py](tests/cupyx_tests/scipy_tests/signal_tests/test_filter_design.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_fir_filter_design.py](tests/cupyx_tests/scipy_tests/signal_tests/test_fir_filter_design.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_iir_filter_conversion.py](tests/cupyx_tests/scipy_tests/signal_tests/test_iir_filter_conversion.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_iir_filter_design.py](tests/cupyx_tests/scipy_tests/signal_tests/test_iir_filter_design.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_iir_utils.py](tests/cupyx_tests/scipy_tests/signal_tests/test_iir_utils.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_ltisys.py](tests/cupyx_tests/scipy_tests/signal_tests/test_ltisys.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_max_len_seq.py](tests/cupyx_tests/scipy_tests/signal_tests/test_max_len_seq.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_peak_finding.py](tests/cupyx_tests/scipy_tests/signal_tests/test_peak_finding.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_polyutils.py](tests/cupyx_tests/scipy_tests/signal_tests/test_polyutils.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_resample.py](tests/cupyx_tests/scipy_tests/signal_tests/test_resample.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_savitzky_golay.py](tests/cupyx_tests/scipy_tests/signal_tests/test_savitzky_golay.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_signaltools.py](tests/cupyx_tests/scipy_tests/signal_tests/test_signaltools.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_spectral.py](tests/cupyx_tests/scipy_tests/signal_tests/test_spectral.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_splines.py](tests/cupyx_tests/scipy_tests/signal_tests/test_splines.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_upfirdn.py](tests/cupyx_tests/scipy_tests/signal_tests/test_upfirdn.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_waveforms.py](tests/cupyx_tests/scipy_tests/signal_tests/test_waveforms.py)
- [tests/cupyx_tests/scipy_tests/signal_tests/test_windows.py](tests/cupyx_tests/scipy_tests/signal_tests/test_windows.py)
- [tests/cupyx_tests/scipy_tests/spatial_tests/__init__.py](tests/cupyx_tests/scipy_tests/spatial_tests/__init__.py)
- [tests/cupyx_tests/scipy_tests/spatial_tests/test_delaunay.py](tests/cupyx_tests/scipy_tests/spatial_tests/test_delaunay.py)
- [tests/cupyx_tests/scipy_tests/spatial_tests/test_distance.py](tests/cupyx_tests/scipy_tests/spatial_tests/test_distance.py)
- [tests/cupyx_tests/scipy_tests/spatial_tests/test_kdtree.py](tests/cupyx_tests/scipy_tests/spatial_tests/test_kdtree.py)
- [tests/cupyx_tests/scipy_tests/spatial_tests/test_kdtree_cuvs.py](tests/cupyx_tests/scipy_tests/spatial_tests/test_kdtree_cuvs.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_basic.py](tests/cupyx_tests/scipy_tests/special_tests/test_basic.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_bessel.py](tests/cupyx_tests/scipy_tests/special_tests/test_bessel.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_beta.py](tests/cupyx_tests/scipy_tests/special_tests/test_beta.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_ellipk.py](tests/cupyx_tests/scipy_tests/special_tests/test_ellipk.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_erf.py](tests/cupyx_tests/scipy_tests/special_tests/test_erf.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_log_softmax.py](tests/cupyx_tests/scipy_tests/special_tests/test_log_softmax.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_logsumexp.py](tests/cupyx_tests/scipy_tests/special_tests/test_logsumexp.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_statistics.py](tests/cupyx_tests/scipy_tests/special_tests/test_statistics.py)
- [tests/cupyx_tests/scipy_tests/special_tests/test_ufunc_dispatch.py](tests/cupyx_tests/scipy_tests/special_tests/test_ufunc_dispatch.py)
- [tests/cupyx_tests/scipy_tests/stats_tests/test_distributions.py](tests/cupyx_tests/scipy_tests/stats_tests/test_distributions.py)
- [tests/cupyx_tests/scipy_tests/stats_tests/test_morestats.py](tests/cupyx_tests/scipy_tests/stats_tests/test_morestats.py)
- [tests/cupyx_tests/scipy_tests/stats_tests/test_stats.py](tests/cupyx_tests/scipy_tests/stats_tests/test_stats.py)

</details>



The `cupyx.scipy` namespace provides a GPU-accelerated subset of the SciPy library. It implements high-performance algorithms for signal processing, image manipulation, interpolation, and spatial analysis by leveraging CUDA/ROCm kernels. The ecosystem is designed to be a drop-in replacement for `scipy`, maintaining API compatibility while shifting the heavy computational load to the GPU.

### Architecture Overview

The ecosystem is organized into submodules that mirror SciPy's structure. Internally, it relies on a combination of `cupy.RawModule` for complex C++ kernels, `cupy.ElementwiseKernel` for parallel transformations, and external libraries like `cuVS` or `pylibraft` for specialized spatial algorithms.

#### Code Map: Ecosystem Structure
| Submodule | Core Functionality | Key Entities |
| :--- | :--- | :--- |
| `ndimage` | N-dimensional image processing | `convolve`, `map_coordinates`, `label`, `zoom` |
| `signal` | Signal processing & LTI systems | `convolve`, `lfilter`, `iirfilter`, `welch`, `czt` |
| `interpolate` | Splines and grid interpolation | `BSpline`, `PPoly`, `RegularGridInterpolator`, `Rbf` |
| `special` | Mathematical special functions | `gamma`, `erf`, `bessel`, `logit`, `softmax` |
| `spatial` | Distance metrics & KD-Trees | `distance.pdist`, `KDTree`, `Delaunay` |
| `stats` | Statistical distributions | `zscore`, `entropy`, `norm`, `binom` |

---

### Signal Processing (`cupyx.scipy.signal`)

The `signal` module provides tools for convolution, filtering, and spectral analysis. It implements both direct and FFT-based algorithms, often selecting the most efficient method automatically based on input size [cupyx/scipy/signal/_signaltools.py:40-47]().

#### Filter Design and IIR Utilities
Infinite Impulse Response (IIR) filters are implemented using a parallel prefix sum approach to handle recursive dependencies on the GPU. The module supports various filter types including Butterworth, Chebyshev, and Elliptic [cupyx/scipy/signal/_iir_filter_design.py:96-100]().

**IIR Filter Data Flow:**
1. **Factor Computation**: `compute_correction_factors` calculates the recursive weights for the parallel scan [cupyx/scipy/signal/_iir_utils.py:45-63]().
2. **First Pass**: Local IIR filtering within blocks [cupyx/scipy/signal/_iir_utils.py:66-133]().
3. **Carry Correction**: Global synchronization and carry propagation between blocks [cupyx/scipy/signal/_iir_utils.py:136-159]().
4. **Second Pass**: Final output adjustment using corrected carries [cupyx/scipy/signal/_iir_utils.py:162-191]().

#### Signal Entity Relationship
Title: Signal Processing Implementation Mapping
```mermaid
graph TD
    subgraph "Public API (cupyx.scipy.signal)"
        A["convolve()"]
        B["lfilter()"]
        C["iirfilter()"]
        D["welch()"]
        W["windows.get_window()"]
    end

    subgraph "Core Logic (_signaltools.py)"
        A --> E["_correlate()"]
        E --> F["fftconvolve()"]
        E --> G["_st_core._direct_correlate()"]
    end

    subgraph "IIR Engine (_iir_utils.py)"
        B --> H["apply_iir()"]
        H --> I["IIR_KERNEL"]
        I --> J["compute_correction_factors"]
    end

    subgraph "Backends"
        F --> K["cupyx.scipy.fft"]
        J --> L["cupy.RawModule"]
        W --> M["cupyx.scipy.signal.windows._windows"]
    end
```
Sources: [cupyx/scipy/signal/__init__.py:1-134](), [cupyx/scipy/signal/_signaltools.py:20-141](), [cupyx/scipy/signal/_iir_utils.py:38-191](), [cupyx/scipy/signal/_iir_filter_design.py:96-105]().

---

### N-Dimensional Image Processing (`cupyx.scipy.ndimage`)

The `ndimage` module focuses on filters, interpolation, and morphology. It utilizes specialized kernels to handle boundary conditions (modes) such as `reflect`, `constant`, and `nearest` [tests/cupyx_tests/scipy_tests/ndimage_tests/test_interpolation.py:26-28]().

#### Interpolation and Splines
Interpolation routines like `map_coordinates` and `affine_transform` use `_interp_kernels.py` to perform sub-pixel sampling. For higher-order splines, a pre-filtering step is required to convert input values into B-spline coefficients [cupyx/scipy/ndimage/_spline_prefilter_core.py:1-20]().

#### Multi-dimensional Filters and Measurements
Generic filtering is supported through `_filters_core.py`, which manages the dispatching of weights and footprints to the GPU. It enforces a 2 GiB limit on weight arrays to ensure they fit within standard CUDA memory constraints [cupyx/scipy/ndimage/_filters_core.py:81-84](). The `measurements` submodule provides `label` for connected component analysis and statistical operations like `center_of_mass` and `standard_deviation` [tests/cupyx_tests/scipy_tests/ndimage_tests/test_measurements.py:22-23]().

**Filter Execution Flow:**
1. **Argument Validation**: `_check_nd_args` verifies shapes and origins [cupyx/scipy/ndimage/_filters_core.py:62-101]().
2. **Kernel Selection**: If the filter is separable, `_run_1d_filters` executes a sequence of 1D kernels [cupyx/scipy/ndimage/_filters_core.py:104-144]().
3. **Execution**: `_call_kernel` launches the `ElementwiseKernel` with the appropriate boundary handling [cupyx/scipy/ndimage/_filters_core.py:147-168]().

Sources: [cupyx/scipy/ndimage/_filters_core.py:62-168](), [tests/cupyx_tests/scipy_tests/ndimage_tests/test_interpolation.py:114-140](), [tests/cupyx_tests/scipy_tests/ndimage_tests/test_measurements.py:22-67]().

---

### Interpolation (`cupyx.scipy.interpolate`)

This module provides classes for 1D and ND interpolation. The core engine for piecewise polynomials is implemented in `_interpolate.py` using `RawModule` for high-performance evaluation.

#### PPoly and B-Splines
Piecewise polynomials (`PPoly`) use a binary search kernel (`find_breakpoint_position`) to locate the correct interval for each input point on the GPU [cupyx/scipy/interpolate/_interpolate.py:33-81](). Once located, `eval_poly_1` evaluates the polynomial using Horner's method or direct power summation [cupyx/scipy/interpolate/_interpolate.py:131-181]().

Title: Interpolation Kernel Dispatch
```mermaid
graph LR
    subgraph "Python Interface"
        PP["PPoly"]
        BS["BSpline"]
        RGI["RegularGridInterpolator"]
        RBF["RBFInterpolator"]
    end

    subgraph "C++ Device Kernels"
        FB["find_breakpoint_position"]
        EP["eval_ppoly"]
        EPND["eval_ppoly_nd"]
        IK["INTERVAL_KERNEL"]
    end

    PP --> FB
    PP --> EP
    RGI --> EPND
    BS --> EP
    FB --> IK
```
Sources: [cupyx/scipy/interpolate/_interpolate.py:33-119](), [cupyx/scipy/interpolate/_interpolate.py:184-225](), [cupyx/scipy/interpolate/_bspline.py:10-15]().

---

### Spatial Algorithms and Distance Metrics (`cupyx.scipy.spatial`)

The `spatial` module provides distance computations, KD-trees, and triangulation.

#### Distance Metrics
`cupyx.scipy.spatial.distance` provides GPU-accelerated versions of `pdist`, `cdist`, and specific metrics like `minkowski`, `canberra`, and `chebyshev` [cupyx/scipy/spatial/distance.py:123-246]().
* **Soft Dependencies**: These functions require `cuVS` (>= 24.12) or `pylibraft` (< 24.12) for the underlying distance primitives [cupyx/scipy/spatial/distance.py:5-17]().
* **Validation**: `_validate_pdist_input` ensures data types and memory layouts (C vs F contiguous) are optimized for the library backends [cupyx/scipy/spatial/distance.py:24-36]().

#### KD-Tree and Delaunay
* **KDTree**: Implements fast nearest-neighbor searches using GPU-optimized tree structures and utility kernels [cupyx/scipy/spatial/_kdtree_utils.py:1-20]().
* **Delaunay**: Provides 2D triangulation via specialized kernels in `cupyx/scipy/spatial/delaunay_2d/_kernels.py` and triangulation logic in `_tri.py` [cupyx/scipy/spatial/delaunay_2d/_tri.py:1-30]().

Sources: [cupyx/scipy/spatial/distance.py:1-106](), [cupyx/scipy/spatial/distance.py:123-151](), [cupyx/scipy/spatial/distance.py:248-250]().

---

### Special Functions and Statistics

#### Special Functions (`cupyx.scipy.special`)
Provides a vast library of element-wise mathematical functions including:
* **Bessel Functions**: `i0`, `j1`, `k0`, `y1`, and spherical variants [cupyx/scipy/special/__init__.py:4-18]().
* **Gamma/Beta**: `gamma`, `gammaln`, `beta`, `betainc`, and `polygamma` [cupyx/scipy/special/__init__.py:59-75]().
* **Information Theory**: `entr`, `kl_div`, `rel_entr`, `huber` [cupyx/scipy/special/__init__.py:52-56]().
* **Statistical Primitives**: `ndtr`, `logit`, `expit`, `boxcox` [cupyx/scipy/special/__init__.py:40-49]().

#### Stats (`cupyx.scipy.stats`)
Implements statistical distributions and tests. It leverages the `special` module for Cumulative Distribution Functions (CDF) and Probability Density Functions (PDF).
* **Functions**: Includes `zmap`, `zscore`, `entropy`, and various distribution-specific methods [tests/cupyx_tests/scipy_tests/stats_tests/test_stats.py:1-50]().
* **Order Statistics**: Implements `scoreatpercentile` and related order-based operations [cupy/_statistics/order.py:1-40]().

Sources: [cupyx/scipy/special/__init__.py:1-127](), [docs/source/reference/scipy_special.rst:1-30](), [cupy/_statistics/order.py:1-20]().

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-cc.yml](.github/workflows/auto-cc.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/flexci.yml](.github/workflows/flexci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scripts/flexci_dispatcher.py](.github/workflows/scripts/flexci_dispatcher.py)
- [.github/workflows/scripts/pretest-rocm-test.sh](.github/workflows/scripts/pretest-rocm-test.sh)
- [.pfnci/BRANCH](.pfnci/BRANCH)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cupy/_version.py](cupy/_version.py)
- [cupy/cuda/cupy_cufilt.c](cupy/cuda/cupy_cufilt.c)
- [docker/python3/Dockerfile](docker/python3/Dockerfile)
- [docker/rocm/Dockerfile](docker/rocm/Dockerfile)
- [docker/rocm/README.md](docker/rocm/README.md)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [install/cupy_builder/__init__.py](install/cupy_builder/__init__.py)
- [install/cupy_builder/_command.py](install/cupy_builder/_command.py)
- [install/cupy_builder/_compiler.py](install/cupy_builder/_compiler.py)
- [install/cupy_builder/_context.py](install/cupy_builder/_context.py)
- [install/cupy_builder/_features.py](install/cupy_builder/_features.py)
- [install/cupy_builder/_preflight.py](install/cupy_builder/_preflight.py)
- [install/cupy_builder/cupy_setup_build.py](install/cupy_builder/cupy_setup_build.py)
- [install/cupy_builder/install_build.py](install/cupy_builder/install_build.py)
- [install/cupy_builder/install_utils.py](install/cupy_builder/install_utils.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the infrastructure supporting CuPy's development, including the build system, testing framework, and continuous integration (CI) pipelines. CuPy maintains a rigorous quality assurance process to ensure compatibility across a vast matrix of CUDA/ROCm versions, operating systems, and Python configurations.

## Build System Architecture

CuPy uses a sophisticated build system managed by the internal `cupy_builder` package to handle the complexities of compiling Cython extensions and CUDA C++ code.

### Build Process Overview
The build system is initialized via `setup.py`, which leverages `cupy_builder` to detect the environment and configure the compiler [setup.py:13-19](). It identifies CUDA installations using `cuda-pathfinder` [setup.py:82]() or ROCm installations via `ROCM_HOME` [install/cupy_builder/install_build.py:54-55]().

The core of the build orchestration resides in `cupy_builder.Context`, which maintains the state of the build environment [install/cupy_builder/_context.py:1-50]().

### Build Pipeline Diagram
The following diagram maps the high-level build stages to the specific code entities in `cupy_builder` that execute them.

```mermaid
graph TD
    subgraph "Build Orchestration"
        Setup["setup.py"]
        Ctx["cupy_builder.Context"]
        Feat["cupy_builder._features.get_features"]
    end

    subgraph "Compiler Logic"
        Cmd["cupy_builder._command.custom_build_ext"]
        DevComp["cupy_builder._compiler.DeviceCompilerBase"]
        InstBuild["cupy_builder.install_build.get_compiler_setting"]
    end

    Setup --> Ctx
    Ctx --> Feat
    Feat --> InstBuild
    InstBuild --> Cmd
    Cmd --> DevComp
    DevComp --> Binary["cupy.ndarray & Extensions"]
```

For detailed information on the build internals, platform detection, and wheel packaging, see **[Installation and Build System](#6.1)**.

Sources: [setup.py:10-100](), [install/cupy_builder/cupy_setup_build.py:94-170](), [install/cupy_builder/_command.py:96-155](), [install/cupy_builder/install_build.py:133-223]()

## Testing Framework

CuPy's testing infrastructure is built on `pytest` and provides extensive utilities to validate GPU kernels against NumPy reference implementations.

### Testing Utilities and Patterns
The framework emphasizes "NumPy-CuPy consistency." Developers use decorators to automatically run a test function twice—once with NumPy and once with CuPy—and compare the results.

| Tool | Purpose | Code Entity |
|:---|:---|:---|
| **Dtype Loops** | Parameterize tests over all supported dtypes | `for_all_dtypes` |
| **Consistency** | Compare CuPy output to NumPy | `numpy_cupy_allclose` |
| **CI Acceleration** | Cache compiled kernels | `DiskKernelCacheBackend` |
| **Platform Checks** | Skip tests based on CUDA/ROCm version | `cupy.testing._condition` |

The `cupy_builder` also provides preflight checks to ensure the development environment is sane before compilation begins [install/cupy_builder/_preflight.py:1-20]().

For details on writing tests, using decorators, and the hypothesis integration, see **[Testing Framework](#6.2)**.

Sources: [setup.py:74-80](), [install/cupy_builder/cupy_setup_build.py:59-77](), [docs/source/contribution.rst:110-111]()

## CI/CD Infrastructure

CuPy employs a matrix-driven CI system to validate every commit across dozens of hardware and software combinations, including NVIDIA CUDA and AMD ROCm platforms.

### Matrix Generation and Execution
The CI configuration defines a vast matrix of supported versions. For example, CuPy v14 is tested against NumPy 2.0-2.3 and SciPy 1.14-1.16 [docs/source/install.rst:26-30]().

```mermaid
graph LR
    subgraph "CI Definition"
        GHA["GitHub Actions (.github/workflows/)"]
        Flex["FlexCI Dispatcher (flexci_dispatcher.py)"]
    end

    subgraph "Environment Space"
        CUDADocker["docker/python3/Dockerfile"]
        ROCmDocker["docker/rocm/Dockerfile"]
    end

    subgraph "Automated Tasks"
        Pub["publish.yml"]
        Back["backport.yml"]
        Dock["docker.yml"]
    end

    GHA --> Pub
    GHA --> Back
    Flex --> CUDADocker
    Flex --> ROCmDocker
    Dock --> CUDADocker
```

### Coverage and Platforms
The CI system handles:
*   **Linux**: Docker-based testing for various CUDA and ROCm versions [docker/python3/Dockerfile:1-11](), [docker/rocm/Dockerfile:1-11]().
*   **Automation**: Automated backporting of PRs [docs/source/contribution.rst:104-121]() and automated release publishing [.github/workflows/publish.yml:1-50]().
*   **Cross-Platform**: Support for Windows Server 2016+ and various Linux distributions (Ubuntu, CentOS) [docs/source/install.rst:19-21]().

For details on the CI matrix, FlexCI integration, and GitHub Actions workflows, see **[CI/CD System](#6.3)**.

Sources: [docs/source/install.rst:7-30](), [docker/python3/Dockerfile:1-11](), [docker/rocm/Dockerfile:1-11](), [.github/workflows/backport.yml:1-30]()

## Development Workflow

Contributors are expected to follow the release cycle and branching strategy:
*   **Versioning**: Follows PEP 440 and Semantic Versioning [docs/source/contribution.rst:31-37]().
*   **`main` branch**: Used for development of the next major version (pre-releases like `15.0.0a1`) [docs/source/contribution.rst:84-87](), [cupy/_version.py:3-3]().
*   **`vN` branches**: Versioned branches (e.g., `v13`) for stable maintenance and revision updates [docs/source/contribution.rst:88-90]().
*   **Backports**: Bug fixes are typically merged to `main` and then backported to the current stable branch using the `[backport]` prefix [docs/source/contribution.rst:104-121]().

Sources: [docs/source/contribution.rst:31-121](), [cupy/_version.py:1-3](), [README.md:80-82]()

---

# Page: Installation and Build System

# Installation and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cupy/cuda/cupy_cufilt.c](cupy/cuda/cupy_cufilt.c)
- [cupyx/scipy/linalg/_array_utils.py](cupyx/scipy/linalg/_array_utils.py)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [install/cupy_builder/__init__.py](install/cupy_builder/__init__.py)
- [install/cupy_builder/_command.py](install/cupy_builder/_command.py)
- [install/cupy_builder/_compiler.py](install/cupy_builder/_compiler.py)
- [install/cupy_builder/_context.py](install/cupy_builder/_context.py)
- [install/cupy_builder/_features.py](install/cupy_builder/_features.py)
- [install/cupy_builder/_preflight.py](install/cupy_builder/_preflight.py)
- [install/cupy_builder/cupy_setup_build.py](install/cupy_builder/cupy_setup_build.py)
- [install/cupy_builder/install_build.py](install/cupy_builder/install_build.py)
- [install/cupy_builder/install_utils.py](install/cupy_builder/install_utils.py)
- [install/mypy.ini](install/mypy.ini)
- [setup.py](setup.py)
- [tests/cupyx_tests/scipy_tests/linalg_tests/test_array_utils.py](tests/cupyx_tests/scipy_tests/linalg_tests/test_array_utils.py)
- [tests/install_tests/__init__.py](tests/install_tests/__init__.py)
- [tests/install_tests/test_build.py](tests/install_tests/test_build.py)
- [tests/install_tests/test_cupy_builder/__init__.py](tests/install_tests/test_cupy_builder/__init__.py)
- [tests/install_tests/test_cupy_builder/test_context.py](tests/install_tests/test_cupy_builder/test_context.py)
- [tests/install_tests/test_cupy_builder/test_features.py](tests/install_tests/test_cupy_builder/test_features.py)
- [tests/install_tests/test_utils.py](tests/install_tests/test_utils.py)

</details>



## Purpose and Scope

This document explains CuPy's installation process and build system architecture. It covers the various installation methods available to users, the internal `cupy_builder` package, platform detection (CUDA vs. ROCm), compilation of Cython and CUDA code, and wheel packaging.

## Installation Methods Overview

CuPy offers multiple installation options to accommodate different user needs and environments. The appropriate method depends on your CUDA version, platform, and specific requirements.

### Installation Methods Diagram

```mermaid
flowchart TD
    UserInstall["User Installation"] --> InstallMethod{"Installation Method"}
    
    InstallMethod -->|"Pre-compiled Wheels"| Wheels["PyPI Wheels"]
    InstallMethod -->|"Package Manager"| Conda["Conda-Forge"]
    InstallMethod -->|"Custom Build"| Source["Source Installation"]
    InstallMethod -->|"Container"| Docker["Docker Container"]
    
    Wheels --> WheelPlatform{"Platform/CUDA"}
    WheelPlatform -->|"CUDA 12.x"| CUDA12["cupy-cuda12x"]
    WheelPlatform -->|"CUDA 13.x"| CUDA13["cupy-cuda13x"]
    WheelPlatform -->|"ROCm 7.0"| ROCm["cupy-rocm-7-0"]
    
    Conda --> CondaOptions{"Conda Options"}
    CondaOptions -->|"Full"| CondaFull["conda install -c conda-forge cupy"]
    CondaOptions -->|"Minimal"| CondaCore["conda install -c conda-forge cupy-core"]
    CondaOptions -->|"Specific CUDA"| CondaCUDA["conda + cuda-version=X.Y"]
    
    Source --> SourceOptions{"Source Options"}
    SourceOptions -->|"PyPI"| PyPISource["pip install cupy"]
    SourceOptions -->|"Git Repository"| GitSource["git clone + pip install ."]
    
    Docker --> DockerRun["docker run --gpus all -it cupy/cupy"]
```

Sources: [docs/source/install.rst:71-148](), [README.md:36-74]()

### Using PyPI Wheels (Pre-compiled Binaries)

CuPy provides pre-compiled binary packages (wheels) for Linux and Windows platforms. Package names are version-specific to match the CUDA Toolkit:

- CUDA 12.x: `pip install cupy-cuda12x` [docs/source/install.rst:83]()
- CUDA 13.x: `pip install cupy-cuda13x` [docs/source/install.rst:85]()
- ROCm 7.0: `pip install cupy-rocm-7-0` [README.md:47]()

By default, wheels assume a CUDA Toolkit is already on the system. Users can use the `[ctk]` extra to install NVIDIA's component wheels (e.g., `pip install "cupy-cuda12x[ctk]"`), which allows running CuPy with only a driver installed [docs/source/install.rst:87-92]().

### Using Conda-Forge

For Linux and Windows, CuPy can be installed via `conda-forge`:

- **Standard**: `conda install -c conda-forge cupy` [docs/source/install.rst:123]()
- **Minimal**: `conda install -c conda-forge cupy-core` (only depends on `numpy`) [docs/source/install.rst:131]()
- **Version Pinning**: `conda install -c conda-forge cupy cuda-version=12.9` [docs/source/install.rst:139]()

### Dependencies and Requirements

CuPy requires NumPy and has several optional dependencies:
- **Core**: `numpy>=2.0,<2.6` [setup.py:65-67]()
- **Optional**: `scipy>=1.14,<1.17`, `Cython>=3`, `optuna>=2.0` [setup.py:68-73]()
- **Test**: `packaging`, `pytest>=7.2`, `hypothesis`, `mpmath` [setup.py:74-79]()

## Build System Architecture

The build system is centered around `setup.py` and an internal package named `cupy_builder`. This package abstracts platform-specific logic and handles the complexities of GPU code compilation.

### Core Build Flow

```mermaid
sequenceDiagram
    participant S as "setup.py"
    participant C as "cupy_builder.Context"
    participant F as "cupy_builder._features"
    participant B as "cupy_builder.cupy_setup_build"
    participant D as "DeviceCompiler (Unix/Win32)"

    S->>C: "Context(source_root)"
    S->>F: "get_features(ctx)"
    S->>B: "get_ext_modules(True, ctx)"
    B->>B: "preconfigure_modules()"
    B->>D: "compile_device_code()"
    D->>D: "nvcc/hipcc execution"
    S->>S: "setuptools.setup(ext_modules=...)"
```

Sources: [setup.py:16-17](), [setup.py:56](), [install/cupy_builder/cupy_setup_build.py:94](), [install/cupy_builder/_command.py:34-70]()

### cupy_builder Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `Context` | [install/cupy_builder/_context.py:31]() | Stores build state, paths, and user-provided flags (e.g., `use_hip`, `use_stub`). |
| `_features` | [install/cupy_builder/_features.py:11]() | Defines buildable modules (e.g., `cuda`, `nccl`, `cutensor`) and their required libraries/headers. |
| `_command` | [install/cupy_builder/_command.py:96]() | Implements `custom_build_ext`, which handles Cythonization and device code compilation. |
| `_compiler` | [install/cupy_builder/_compiler.py:146]() | Wraps `nvcc` and `hipcc` invocations, including GPU architecture generation logic. |
| `install_build` | [install/cupy_builder/install_build.py]() | Provides low-level utilities for path detection and library checking. |

### Platform Detection and Pathfinder

CuPy detects the GPU environment (CUDA or ROCm) to determine which backend to build.
- **CUDA Detection**: Uses `cuda-pathfinder` [setup.py:82]() and `get_cuda_path()` [install/cupy_builder/install_build.py:58](). It searches `CUDA_PATH`, the `nvcc` path, and `/usr/local/cuda`.
- **ROCm Detection**: Triggered by `CUPY_INSTALL_USE_HIP=1` [install/cupy_builder/_context.py:64](). It uses `ROCM_HOME` and searches for `hipcc` [install/cupy_builder/install_build.py:46-55]().

### Device Code Compilation

CuPy contains several `.cu` files (e.g., `cupy_thrust.cu`, `cupy_cub.cu`, `cupy_distributions.cu`) that must be compiled into object files before linking into Cython extensions [setup.py:28-38]().

1. **Architecture Selection**: `_nvcc_gencode_options` generates `--generate-code` flags based on the CUDA version. For CUDA 13+, it targets `sm_75` through `sm_120`, including PTX for `compute_120` [install/cupy_builder/_compiler.py:86-94]().
2. **Compiler Invocation**: `DeviceCompilerUnix` or `DeviceCompilerWin32` executes the compiler [install/cupy_builder/_command.py:51-54]().
3. **Caching**: The system checks timestamps to reuse existing `.o`/`.obj` files in `build/temp.device_objects/` [install/cupy_builder/_command.py:61-64]().

### Cython and C++ Configuration

Cython modules are configured with compile-time constants like `CUPY_CUDA_VERSION` or `CUPY_HIP_VERSION` [install/cupy_builder/_command.py:131-142](). The build system enforces C++ standards:
- **ROCm**: Requires `-std=c++14` [install/cupy_builder/install_build.py:171]().
- **CUDA**: Requires `c++17` (due to CCCL 3.x requirements) [install/cupy_builder/install_build.py:173-178]().

## Configuration Files

### MANIFEST.in and pyproject.toml
- **MANIFEST.in**: Explicitly includes/excludes files from the source distribution to ensure only necessary binaries and headers are shipped.
- **package_data**: Includes internal headers (e.g., `cupy/_core/include/cupy/**`) and specific CUDA source files required for runtime compilation and callbacks [setup.py:28-53]().
- **setup.py**: Orchestrates the entire process, including dependency resolution for the `ctk` extra [setup.py:83-87]().

### Module Mapping (Code Entity Space)

The following table maps conceptual features to their build definitions in `cupy_builder`.

| Feature | Feature Name in Code | Defining Module Sources |
| :--- | :--- | :--- |
| Core CUDA | `cuda` | `_cuda_files` in [install/cupy_builder/_features.py:96-149]() |
| NCCL | `nccl` | `CUDA_nccl` in [install/cupy_builder/_features.py:211]() |
| cuTENSOR | `cutensor` | `CUDA_cutensor` in [install/cupy_builder/_features.py:236]() |
| cuSPARSELt | `cusparselt` | `CUDA_cusparselt` in [install/cupy_builder/_features.py:259]() |

Sources: [install/cupy_builder/_features.py:157-270](), [install/cupy_builder/cupy_setup_build.py:137-154]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pfnci/linux/tests/cuda13x-py314t.Dockerfile](.pfnci/linux/tests/cuda13x-py314t.Dockerfile)
- [cupy/cuda/_compiler_cache.py](cupy/cuda/_compiler_cache.py)
- [cupy/testing/__init__.py](cupy/testing/__init__.py)
- [cupy/testing/_array.py](cupy/testing/_array.py)
- [cupy/testing/_attr.py](cupy/testing/_attr.py)
- [cupy/testing/_bundle.py](cupy/testing/_bundle.py)
- [cupy/testing/_helper.py](cupy/testing/_helper.py)
- [cupy/testing/_hypothesis.py](cupy/testing/_hypothesis.py)
- [cupy/testing/_loops.py](cupy/testing/_loops.py)
- [cupy/testing/_parameterized.py](cupy/testing/_parameterized.py)
- [cupy/testing/_pytest_impl.py](cupy/testing/_pytest_impl.py)
- [cupyx/optimizing/_optimize.py](cupyx/optimizing/_optimize.py)
- [cupyx/scipy/__init__.py](cupyx/scipy/__init__.py)
- [cupyx/scipy/interpolate/_fitpack_repro.py](cupyx/scipy/interpolate/_fitpack_repro.py)
- [docs/source/reference/testing.rst](docs/source/reference/testing.rst)
- [tests/conftest.py](tests/conftest.py)
- [tests/cupy_tests/_gcp_kernel_cache_backend.py](tests/cupy_tests/_gcp_kernel_cache_backend.py)
- [tests/cupy_tests/core_tests/fusion_tests/test_kernel_cache.py](tests/cupy_tests/core_tests/fusion_tests/test_kernel_cache.py)
- [tests/cupy_tests/core_tests/fusion_tests/test_optimization.py](tests/cupy_tests/core_tests/fusion_tests/test_optimization.py)
- [tests/cupy_tests/core_tests/test_core.py](tests/cupy_tests/core_tests/test_core.py)
- [tests/cupy_tests/core_tests/test_cub_reduction.py](tests/cupy_tests/core_tests/test_cub_reduction.py)
- [tests/cupy_tests/core_tests/test_iter.py](tests/cupy_tests/core_tests/test_iter.py)
- [tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py](tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py)
- [tests/cupy_tests/core_tests/test_ndarray_scatter.py](tests/cupy_tests/core_tests/test_ndarray_scatter.py)
- [tests/cupy_tests/cuda_tests/test_compiler_cache.py](tests/cupy_tests/cuda_tests/test_compiler_cache.py)
- [tests/cupy_tests/io_tests/test_base_n.py](tests/cupy_tests/io_tests/test_base_n.py)
- [tests/cupy_tests/logic_tests/test_type_test.py](tests/cupy_tests/logic_tests/test_type_test.py)
- [tests/cupy_tests/testing_tests/test_array.py](tests/cupy_tests/testing_tests/test_array.py)
- [tests/cupy_tests/testing_tests/test_condition.py](tests/cupy_tests/testing_tests/test_condition.py)
- [tests/cupy_tests/testing_tests/test_helper.py](tests/cupy_tests/testing_tests/test_helper.py)
- [tests/cupy_tests/testing_tests/test_loops.py](tests/cupy_tests/testing_tests/test_loops.py)
- [tests/cupy_tests/testing_tests/test_parameterized.py](tests/cupy_tests/testing_tests/test_parameterized.py)
- [tests/cupyx_tests/test_optimize.py](tests/cupyx_tests/test_optimize.py)

</details>



The `cupy.testing` module provides utilities for testing NumPy-CuPy consistency, parameterized dtype testing, array generation, and assertion functions. The framework enables writing tests that execute identical code paths for both NumPy and CuPy, comparing results to verify compatibility.

## Overview

The testing framework consists of decorators that inject array module parameters (`xp`), assertion functions that compare arrays with configurable tolerances, and helper functions for generating test data. All utilities are exposed through [cupy/testing/__init__.py:1-52]().

### Module Structure

```mermaid
graph TB
    subgraph "cupy.testing Module"
        Init["cupy/testing/__init__.py"]
        Init --> Array["cupy/testing/_array.py<br/>assert_allclose<br/>assert_array_equal"]
        Init --> Loops["cupy/testing/_loops.py<br/>numpy_cupy_allclose<br/>for_all_dtypes"]
        Init --> Helper["cupy/testing/_helper.py<br/>shaped_random<br/>with_requires"]
        Init --> Param["cupy/testing/_parameterized.py<br/>parameterize<br/>product"]
        Init --> Attr["cupy/testing/_attr.py<br/>slow<br/>multi_gpu"]
        Init --> Random["cupy/testing/_random.py<br/>fix_random"]
        Init --> Hypo["cupy/testing/_hypothesis.py<br/>Integration"]
    end
    
    subgraph "Core Functions"
        Loops --> CallFuncNumpy["_call_func_numpy()<br/>Execute with numpy"]
        Loops --> CallFuncCupy["_call_func_cupy()<br/>Execute with cupy"]
        Loops --> CheckError["_check_cupy_numpy_error()<br/>Verify error compatibility"]
        Loops --> MakeDecorator["_make_decorator()<br/>Create test wrapper"]
    end
```

Sources:
- [cupy/testing/__init__.py:1-52]()
- [cupy/testing/_loops.py:1-30]()
- [cupy/testing/_helper.py:1-26]()

## NumPy-CuPy Consistency Testing

The primary testing pattern uses decorators that execute a test function twice: once with `xp=numpy` and once with `xp=cupy`, then compare results. The core implementation is in [cupy/testing/_loops.py:261-366]().

### Execution Flow

```mermaid
graph LR
    TestFunc["@numpy_cupy_allclose()<br/>def test_func(self, xp):<br/>  return xp.array([1, 2, 3])"]
    
    TestFunc --> CallNumpy["_call_func_numpy()<br/>kw['xp'] = numpy"]
    TestFunc --> CallCupy["_call_func_cupy()<br/>kw['xp'] = cupy"]
    
    CallNumpy --> NumpyResult["numpy_result<br/>numpy_error"]
    CallCupy --> CupyResult["cupy_result<br/>cupy_error"]
    
    NumpyResult --> CheckErrors["_check_cupy_numpy_error()"]
    CupyResult --> CheckErrors
    
    CheckErrors --> CheckValues["check_func()<br/>assert_allclose()"]
    CheckValues --> Pass["Test Pass/Fail"]
```

Sources:
- [cupy/testing/_loops.py:94-106]()
- [cupy/testing/_loops.py:137-210]()
- [cupy/testing/_loops.py:261-366]()

### Key Decorators

| Decorator | Implementation | Purpose |
|-----------|----------------|---------|
| `numpy_cupy_allclose` | [cupy/testing/_loops.py:38]() | Compare arrays with relative/absolute tolerance |
| `numpy_cupy_array_equal` | [cupy/testing/_loops.py:41]() | Exact equality comparison |
| `numpy_cupy_equal` | [cupy/testing/_loops.py:45]() | Compare scalar return values |
| `numpy_cupy_raises` | [cupy/testing/_loops.py:46]() | Verify both raise same exception type |

### Error Compatibility Checking

The function `_check_cupy_numpy_error()` at [cupy/testing/_loops.py:146-220]() verifies that CuPy and NumPy raise compatible exception types. It checks against a list of standard NumPy error classes defined at [cupy/testing/_loops.py:117-121]():

```python
_numpy_errors = [
    AttributeError, Exception, IndexError, TypeError, ValueError,
    NotImplementedError, DeprecationWarning,
    AxisError, numpy.linalg.LinAlgError,
]
```

The compatibility check at [cupy/testing/_loops.py:124-129]() ensures that for each error class, `isinstance(cupy_error, err) == isinstance(numpy_error, err)`.

Sources:
- [cupy/testing/_loops.py:117-220]()
- [tests/cupy_tests/testing_tests/test_loops.py:48-218]()

## Dtype Parameterization

Dtype testing decorators automatically parameterize tests over NumPy data types. The implementation uses nested decorators that inject `dtype` keyword arguments into the test function.

### Dtype Decorator Categories

| Decorator | Source | Types Included |
|-----------|--------|----------------|
| `for_all_dtypes` | [cupy/testing/_loops.py:23]() | All standard NumPy dtypes |
| `for_float_dtypes` | [cupy/testing/_loops.py:30]() | `float16`, `float32`, `float64` |
| `for_int_dtypes` | [cupy/testing/_loops.py:31]() | All integer types |
| `for_complex_dtypes` | [cupy/testing/_loops.py:26]() | `complex64`, `complex128` |

### Usage Example

Dtype decorators stack with consistency decorators as seen in [tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py:40-42]():

```python
@testing.for_all_dtypes()
@testing.numpy_cupy_array_equal()
def test_adv_getitem(self, xp, dtype):
    a = testing.shaped_arange(self.shape, xp, dtype)
    return a[self.indexes]
```

Sources:
- [cupy/testing/_loops.py:23-37]()
- [tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py:40-44]()

## Array Generation Helpers

The `cupy.testing` module provides utilities for creating test arrays with controlled properties at [cupy/testing/_helper.py:83-280]().

### Array Generation Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `shaped_random` | [cupy/testing/_helper.py:136-168]() | Random values in range [0, scale) |
| `shaped_arange` | [cupy/testing/_helper.py:83-107]() | Sequential values 1, 2, 3, ... |
| `shaped_reverse_arange` | [cupy/testing/_helper.py:110-133]() | Reverse sequential values N, ..., 1 |
| `shaped_linspace` | [cupy/testing/_helper.py:204-225]() | Linearly spaced values |
| `generate_matrix` | [cupy/testing/_helper.py:228-279]() | Matrices with specified singular values |

### Implementation Details

The `shaped_random` function at [cupy/testing/_helper.py:136-168]() uses NumPy's `RandomState` to ensure reproducible data across host and device:

```python
def shaped_random(shape, xp=cupy, dtype=numpy.float32, scale=10, seed=0, order='C'):
    rng = numpy.random.RandomState(seed)
    # ... logic for bool, complex, and real dtypes ...
    return xp.asarray(a, dtype=dtype, order=order)
```

Sources:
- [cupy/testing/_helper.py:83-280]()
- [tests/cupy_tests/testing_tests/test_helper.py:32-176]()

## Assertion Functions

Array assertion functions at [cupy/testing/_array.py]() compare NumPy and CuPy arrays. All functions accept both array types and convert CuPy arrays to NumPy before comparison.

| Assertion Function | Implementation Source |
|--------------------|-----------------------|
| `assert_allclose` | [cupy/testing/_array.py:1]() |
| `assert_array_equal` | [cupy/testing/_array.py:4]() |
| `assert_array_less` | [cupy/testing/_array.py:5]() |

Sources:
- [cupy/testing/__init__.py:1-7]()
- [cupy/testing/_array.py:1-6]()

## Parameterized Testing

The `parameterize` decorator at [cupy/testing/_parameterized.py]() and [cupy/testing/_pytest_impl.py:46-72]() creates multiple test cases from parameter combinations.

### Parameter Product Generation

The `product` function at [cupy/testing/_parameterized.py:48]() generates Cartesian products of parameter dictionaries.

```python
@testing.parameterize(
    *testing.product({
        'shape': [(4, 4, 4)],
        'indexes': ([1, 0], slice(None))
    })
)
class TestArray:
    # ...
```

Sources:
- [cupy/testing/_parameterized.py:47-49]()
- [tests/cupy_tests/core_tests/test_ndarray_adv_indexing.py:15-37]()
- [tests/cupy_tests/testing_tests/test_parameterized.py:13-25]()

## Infrastructure and CI Acceleration

### Pytest Conftest and Environment Setup
The `tests/conftest.py` file manages global test configuration, including GPU rotation for `pytest-xdist` workers at [tests/conftest.py:41-73](). It sets `CUDA_VISIBLE_DEVICES` for each worker to ensure parallel tests do not collide on the same device. It also enables NEP 50 weak promotion rules for NumPy 2.0 compatibility [tests/conftest.py:11-14]().

### GCP Kernel Cache Backend
To accelerate CI runs, CuPy implements an experimental Google Cloud Storage (GCS) backend for the disk kernel cache. 
- **Initialization**: Triggered in `conftest.py` via the `CUPY_CI_ENABLE_GCP_KERNEL_CACHE` environment variable [tests/conftest.py:94-105]().
- **Implementation**: `GCPStorageCacheBackend` (defined in [tests/cupy_tests/_gcp_kernel_cache_backend.py:53-188]()) downloads pre-compiled kernel binaries from GCS to the local disk cache at startup.
- **Key Logic**: It uses `nvrtc.getVersion()` and `_get_cupy_cache_key()` to ensure cache entries match the specific CUDA/CuPy environment [tests/cupy_tests/_gcp_kernel_cache_backend.py:92-96]().

Sources:
- [tests/conftest.py:41-105]()
- [tests/cupy_tests/_gcp_kernel_cache_backend.py:53-188]()

### Test Attributes and Conditions
Decorators in `cupy.testing._attr` and `cupy.testing._condition` allow marking tests based on hardware requirements or execution speed:
- `@testing.multi_gpu(n)`: Marks a test requiring `n` GPUs [cupy/testing/_attr.py:8]().
- `@testing.slow`: Marks a test as time-consuming [cupy/testing/_attr.py:9]().
- `@testing.with_requires`: Skips tests if specific package versions are not installed [cupy/testing/_helper.py:27-48]().
- `installed()`: Checks for package requirements at runtime [cupy/testing/_helper.py:51-71]().

Sources:
- [cupy/testing/_attr.py:8-9]()
- [cupy/testing/_helper.py:27-71]()
- [tests/cupy_tests/testing_tests/test_helper.py:13-30]()

---

# Page: CI/CD System

# CI/CD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-cc.yml](.github/workflows/auto-cc.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/flexci.yml](.github/workflows/flexci.yml)
- [.github/workflows/pretest.yml](.github/workflows/pretest.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scripts/flexci_dispatcher.py](.github/workflows/scripts/flexci_dispatcher.py)
- [.github/workflows/scripts/pretest-rocm-test.sh](.github/workflows/scripts/pretest-rocm-test.sh)
- [.pfnci/BRANCH](.pfnci/BRANCH)
- [.pfnci/README.md](.pfnci/README.md)
- [.pfnci/config.pbtxt](.pfnci/config.pbtxt)
- [.pfnci/config.tags.json](.pfnci/config.tags.json)
- [.pfnci/coverage.rst](.pfnci/coverage.rst)
- [.pfnci/flexci_notify.py](.pfnci/flexci_notify.py)
- [.pfnci/generate.py](.pfnci/generate.py)
- [.pfnci/linux/README.md](.pfnci/linux/README.md)
- [.pfnci/linux/main-flexci-prep.sh](.pfnci/linux/main-flexci-prep.sh)
- [.pfnci/linux/main-flexci.sh](.pfnci/linux/main-flexci.sh)
- [.pfnci/linux/run.sh](.pfnci/linux/run.sh)
- [.pfnci/linux/tests/actions/_environment.sh](.pfnci/linux/tests/actions/_environment.sh)
- [.pfnci/linux/tests/actions/benchmark.sh](.pfnci/linux/tests/actions/benchmark.sh)
- [.pfnci/linux/tests/actions/build.sh](.pfnci/linux/tests/actions/build.sh)
- [.pfnci/linux/tests/actions/cleanup.sh](.pfnci/linux/tests/actions/cleanup.sh)
- [.pfnci/linux/tests/actions/unittest.sh](.pfnci/linux/tests/actions/unittest.sh)
- [.pfnci/linux/tests/benchmark.Dockerfile](.pfnci/linux/tests/benchmark.Dockerfile)
- [.pfnci/linux/tests/benchmark.head.Dockerfile](.pfnci/linux/tests/benchmark.head.Dockerfile)
- [.pfnci/linux/tests/benchmark.sh](.pfnci/linux/tests/benchmark.sh)
- [.pfnci/linux/tests/cuda-example.Dockerfile](.pfnci/linux/tests/cuda-example.Dockerfile)
- [.pfnci/linux/tests/cuda-head.Dockerfile](.pfnci/linux/tests/cuda-head.Dockerfile)
- [.pfnci/linux/tests/cuda-slow.Dockerfile](.pfnci/linux/tests/cuda-slow.Dockerfile)
- [.pfnci/linux/tests/cuda120.Dockerfile](.pfnci/linux/tests/cuda120.Dockerfile)
- [.pfnci/linux/tests/cuda120.multi.Dockerfile](.pfnci/linux/tests/cuda120.multi.Dockerfile)
- [.pfnci/linux/tests/cuda121.Dockerfile](.pfnci/linux/tests/cuda121.Dockerfile)
- [.pfnci/linux/tests/cuda121.multi.Dockerfile](.pfnci/linux/tests/cuda121.multi.Dockerfile)
- [.pfnci/linux/tests/cuda122.Dockerfile](.pfnci/linux/tests/cuda122.Dockerfile)
- [.pfnci/linux/tests/cuda122.multi.Dockerfile](.pfnci/linux/tests/cuda122.multi.Dockerfile)
- [.pfnci/linux/tests/cuda123.Dockerfile](.pfnci/linux/tests/cuda123.Dockerfile)
- [.pfnci/linux/tests/cuda123.multi.Dockerfile](.pfnci/linux/tests/cuda123.multi.Dockerfile)
- [.pfnci/linux/tests/cuda124.Dockerfile](.pfnci/linux/tests/cuda124.Dockerfile)
- [.pfnci/linux/tests/cuda124.multi.Dockerfile](.pfnci/linux/tests/cuda124.multi.Dockerfile)
- [.pfnci/linux/tests/cuda125.Dockerfile](.pfnci/linux/tests/cuda125.Dockerfile)
- [.pfnci/linux/tests/cuda125.multi.Dockerfile](.pfnci/linux/tests/cuda125.multi.Dockerfile)
- [.pfnci/linux/tests/cuda126.Dockerfile](.pfnci/linux/tests/cuda126.Dockerfile)
- [.pfnci/linux/tests/cuda126.multi.Dockerfile](.pfnci/linux/tests/cuda126.multi.Dockerfile)
- [.pfnci/linux/tests/cuda130.Dockerfile](.pfnci/linux/tests/cuda130.Dockerfile)
- [.pfnci/linux/tests/cuda130.multi.Dockerfile](.pfnci/linux/tests/cuda130.multi.Dockerfile)
- [.pfnci/linux/tests/cuda131.Dockerfile](.pfnci/linux/tests/cuda131.Dockerfile)
- [.pfnci/linux/tests/cuda131.multi.Dockerfile](.pfnci/linux/tests/cuda131.multi.Dockerfile)
- [.pfnci/linux/tests/cuda132.Dockerfile](.pfnci/linux/tests/cuda132.Dockerfile)
- [.pfnci/linux/tests/cuda132.multi.Dockerfile](.pfnci/linux/tests/cuda132.multi.Dockerfile)
- [.pfnci/linux/tests/cuda132.multi.sh](.pfnci/linux/tests/cuda132.multi.sh)
- [.pfnci/linux/tests/cuda132.sh](.pfnci/linux/tests/cuda132.sh)
- [.pfnci/linux/update-cuda-driver.sh](.pfnci/linux/update-cuda-driver.sh)
- [.pfnci/matrix.yaml](.pfnci/matrix.yaml)
- [.pfnci/schema.yaml](.pfnci/schema.yaml)
- [.pfnci/trim_cupy_kernel_cache.py](.pfnci/trim_cupy_kernel_cache.py)
- [.pfnci/windows/_error_handler.ps1](.pfnci/windows/_error_handler.ps1)
- [.pfnci/windows/_flexci.ps1](.pfnci/windows/_flexci.ps1)
- [.pfnci/windows/run.bat](.pfnci/windows/run.bat)
- [.pfnci/windows/test.ps1](.pfnci/windows/test.ps1)
- [cupy/_core/_routines_manipulation.pyx](cupy/_core/_routines_manipulation.pyx)
- [cupy/_core/internal.pxd](cupy/_core/internal.pxd)
- [cupy/_core/internal.pyx](cupy/_core/internal.pyx)
- [cupy/_manipulation/tiling.py](cupy/_manipulation/tiling.py)
- [cupy/_version.py](cupy/_version.py)
- [cupy/cuda/memory_hook.pxd](cupy/cuda/memory_hook.pxd)
- [cupy/cuda/memory_hook.pyx](cupy/cuda/memory_hook.pyx)
- [cupy/cuda/pinned_memory.pyx](cupy/cuda/pinned_memory.pyx)
- [cupy/cuda/stream.pxd](cupy/cuda/stream.pxd)
- [cupy/fft/_cache.pyx](cupy/fft/_cache.pyx)
- [docker/python3/Dockerfile](docker/python3/Dockerfile)
- [docker/rocm/Dockerfile](docker/rocm/Dockerfile)
- [docker/rocm/README.md](docker/rocm/README.md)
- [tests/cupy_tests/manipulation_tests/test_tiling.py](tests/cupy_tests/manipulation_tests/test_tiling.py)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) system used by the CuPy project. The CI/CD system ensures that every code change is tested across a wide variety of hardware and software configurations before being merged into the main codebase.

## Overview of CuPy's CI/CD System

CuPy's CI/CD system is designed to test code across a comprehensive matrix of configurations, including different CUDA versions, ROCm versions, Python versions, NumPy versions, and more. This ensures compatibility across a wide range of user environments.

The system relies on a matrix-driven configuration where YAML files define the environment parameters, which are then processed by Python scripts to generate platform-specific build and test artifacts (Dockerfiles, shell scripts, and PowerShell scripts).

### System Architecture Diagram

```mermaid
graph TD
    Developer["Developer"] -->|"Push/PR"| GitHub["GitHub"]
    GitHub -->|"Trigger"| FlexCI["FlexCI Runner"]
    FlexCI -->|"Read"| ConfigPBTXT[".pfnci/config.pbtxt"]
    FlexCI -->|"Read"| MatrixYAML[".pfnci/matrix.yaml"]
    MatrixYAML -->|"Input to"| GeneratePY[".pfnci/generate.py"]
    GeneratePY -->|"Generate"| Dockerfiles["Dockerfiles (.pfnci/linux/tests/*.Dockerfile)"]
    GeneratePY -->|"Generate"| TestScripts["Test Scripts (.pfnci/linux/tests/*.sh)"]
    Dockerfiles -->|"Build"| DockerImages["Docker Images"]
    DockerImages -->|"Run"| TestScripts
    TestScripts -->|"Execute"| MainFlexCI["main-flexci.sh"]
    MainFlexCI -->|"Execute"| RunSH["run.sh"]
    RunSH -->|"Report"| Results["Test Results (GCS)"]
    Results -->|"Update Status"| GitHub
```

Sources: [.pfnci/matrix.yaml:1-296](), [.pfnci/config.pbtxt:1-352](), [.pfnci/generate.py:1-47](), [.pfnci/linux/main-flexci.sh:1-63]()

## Test Matrix Configuration

The core of CuPy's CI/CD system is the test matrix, which defines all the configurations to be tested. The matrix is defined in `.pfnci/matrix.yaml` and validated against the schema in `.pfnci/schema.yaml`.

### Matrix Structure

Each entry in the test matrix represents a specific configuration to test. The `Matrix` class in `.pfnci/generate.py` parses these entries and handles inheritance and environment variable extraction.

```mermaid
graph TD
    MatrixEntry["Matrix Entry (.pfnci/matrix.yaml)"] -->|"Project"| ProjectID["project: cupy.linux.cuda120"]
    MatrixEntry -->|"Target"| Target["target: cuda120"]
    MatrixEntry -->|"Inheritance"| Inherits["_inherits: base_config"]
    MatrixEntry -->|"Platform"| Platform["system: linux/windows"]
    MatrixEntry -->|"GPU Backend"| GPU["cuda: 12.0 / rocm: 7.1"]
    MatrixEntry -->|"Libraries"| Libs["nccl, cutensor, cusparselt"]
    MatrixEntry -->|"Python Env"| PyEnv["python, numpy, scipy, cython"]
    MatrixEntry -->|"Custom Env"| EnvVars["env:CUPY_ACCELERATORS"]
```

Sources: [.pfnci/matrix.yaml:5-25](), [.pfnci/schema.yaml:1-213](), [.pfnci/generate.py:19-45]()

### Schema Validation

The `.pfnci/schema.yaml` file defines the valid versions and dependencies for the matrix. It includes mappings for:
*   **CUDA**: Maps short versions (e.g., "12.0") to full versions ("12.0.1") and Docker repositories [ .pfnci/schema.yaml:35-74 ]().
*   **ROCm**: Maps versions to specific packages [ .pfnci/schema.yaml:75-82 ]().
*   **Libraries**: Defines compatibility between library versions (NCCL, cuTENSOR) and CUDA versions [ .pfnci/schema.yaml:90-208 ]().
*   **Python/NumPy**: Defines supported version ranges for dependencies [ .pfnci/schema.yaml:217-274 ]().

## Docker and Script Generation

For Linux targets, the `LinuxGenerator` class in `.pfnci/generate.py` automates the creation of testing environments.

### Dockerfile Generation
The `generate_dockerfile` method [ .pfnci/generate.py:53-190 ]() constructs a `Dockerfile` based on the matrix entry. It handles:
1.  **Base Image Selection**: Selecting `nvidia/cuda` or `rocm/dev` images based on the platform [ .pfnci/generate.py:60-68 ]().
2.  **Package Management**: Installing system tools via `apt` (Ubuntu) or `yum` (CentOS) [ .pfnci/generate.py:77-151 ]().
3.  **Library Paths**: Exporting `CUPY_INCLUDE_PATH` and `CUPY_LIBRARY_PATH` for optional libraries like cuTENSOR and cuSPARSELt [ .pfnci/generate.py:154-190 ]().

### Test Execution Scripts
The generator also creates shell scripts that orchestrate the build and test process. These scripts typically invoke:
*   `build.sh`: Compiles CuPy within the container.
*   `unittest.sh`: Executes `pytest` with specific filters (e.g., excluding slow or multi-GPU tests for standard runs).

Sources: [.pfnci/generate.py:47-190](), [.pfnci/linux/run.sh:81-136]()

## FlexCI Integration

CuPy uses FlexCI as its primary runner for GPU-enabled tests. The integration is configured via `.pfnci/config.pbtxt`.

### Configuration Parameters
The `configs` blocks define the resource requirements for each job:
*   **Resources**: CPU cores, memory (GB), disk space (GB), and GPU count [ .pfnci/config.pbtxt:9-13 ]().
*   **Timeouts**: Maximum execution time [ .pfnci/config.pbtxt:15-17 ]().
*   **Command**: The entry point script, usually `.pfnci/linux/main-flexci.sh` [ .pfnci/config.pbtxt:19 ]().

### Execution Lifecycle (`main-flexci.sh`)
1.  **Bootstrap**: Extracts PR ID and updates CUDA drivers [ .pfnci/linux/main-flexci.sh:13-20 ]().
2.  **Stages**: Runs `cache_get`, `build`, and `test` stages [ .pfnci/linux/main-flexci.sh:27-31 ]().
3.  **Caching**: Uploads the build/kernel cache to Google Cloud Storage (GCS) if the test succeeds or if it's a branch build [ .pfnci/linux/main-flexci.sh:37-53 ]().
4.  **Logging**: Uploads the full log to a public GCS bucket for debugging [ .pfnci/linux/main-flexci.sh:55-61 ]().

Sources: [.pfnci/config.pbtxt:1-352](), [.pfnci/linux/main-flexci.sh:1-64]()

## Windows CI System

Windows testing is performed using PowerShell scripts and specific CI runners.

### Test Environment Setup
The `ActivateCUDA` and `ActivatePython` functions in `.pfnci/windows/_flexci.ps1` modify the `PATH` and environment variables to point to the correct versions of the toolchain [ .pfnci/windows/_flexci.ps1:1-51 ]().

### Execution Flow (`test.ps1`)
The `Main` function in `.pfnci/windows/test.ps1` performs the following:
1.  **Build**: Installs dependencies and builds CuPy using `pip install --no-build-isolation` [ .pfnci/windows/test.ps1:76-89 ]().
2.  **Kernel Cache**: Downloads/Uploads the CuPy kernel cache from/to GCS to accelerate repeated test runs [ .pfnci/windows/test.ps1:15-44 ]().
3.  **Test Execution**: Runs `pytest` with a timeout using `RunWithTimeout` [ .pfnci/windows/test.ps1:138-144 ]().
4.  **Artifacts**: Publishes build and test logs to GCS [ .pfnci/windows/test.ps1:46-55 ]().

Sources: [.pfnci/windows/test.ps1:1-164](), [.pfnci/windows/_flexci.ps1:1-75]()

## GitHub Actions Workflows

CuPy uses GitHub Actions for pre-review checks, publishing, and maintenance tasks.

### Pre-review Tests (`pretest.yml`)
*   **Static Checks**: Runs `pre-commit` hooks for linting [ .github/workflows/pretest.yml:6-38 ]().
*   **Type Checking**: Validates type hints using `mypy` [ .github/workflows/pretest.yml:40-46 ]().
*   **Build Verification**: Performs a "dry" build on standard Ubuntu runners to catch compilation errors early [ .github/workflows/pretest.yml:48-84 ]().
*   **Docs Build**: Ensures documentation can be generated without errors [ .github/workflows/pretest.yml:101-108 ]().
*   **ROCm Build**: A basic build check using a ROCm Docker image [ .github/workflows/pretest.yml:115-128 ]().

### Maintenance Workflows
*   **Publish**: Handles wheel creation and uploading to PyPI [ .github/workflows/publish.yml ]().
*   **Backport**: Automates the process of backporting PRs to stable branches [ .github/workflows/backport.yml ]().
*   **Docker**: Builds and pushes official CuPy Docker images [ .github/workflows/docker.yml ]().

Sources: [.github/workflows/pretest.yml:1-128]()

## Coverage Monitoring

The CI system tracks test coverage across the configuration matrix. This is documented in `.pfnci/coverage.rst`, which is an auto-generated file showing the status of different parameters (OS, CUDA, Python, etc.) across all CI targets.

| Target Category | Coverage Details |
| :--- | :--- |
| **Operating Systems** | Ubuntu 20.04, Ubuntu 22.04, CentOS 7/8, Windows Server 2022 [ .pfnci/coverage.rst:214-383 ]() |
| **Backends** | CUDA 12.0 through 13.2, ROCm 7.1 [ .pfnci/coverage.rst:384-565 ]() |
| **Python** | Python 3.10 through 3.14 [ .pfnci/coverage.rst:766-835 ]() |

Sources: [.pfnci/coverage.rst:1-182]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pfnci/config.pbtxt](.pfnci/config.pbtxt)
- [.pfnci/config.tags.json](.pfnci/config.tags.json)
- [.pfnci/coverage.rst](.pfnci/coverage.rst)
- [.pfnci/generate.py](.pfnci/generate.py)
- [.pfnci/linux/tests/actions/unittest.sh](.pfnci/linux/tests/actions/unittest.sh)
- [.pfnci/linux/tests/cuda132.Dockerfile](.pfnci/linux/tests/cuda132.Dockerfile)
- [.pfnci/linux/tests/cuda132.multi.Dockerfile](.pfnci/linux/tests/cuda132.multi.Dockerfile)
- [.pfnci/linux/tests/cuda132.multi.sh](.pfnci/linux/tests/cuda132.multi.sh)
- [.pfnci/linux/tests/cuda132.sh](.pfnci/linux/tests/cuda132.sh)
- [.pfnci/matrix.yaml](.pfnci/matrix.yaml)
- [.pfnci/schema.yaml](.pfnci/schema.yaml)
- [.pfnci/trim_cupy_kernel_cache.py](.pfnci/trim_cupy_kernel_cache.py)
- [.pfnci/windows/_error_handler.ps1](.pfnci/windows/_error_handler.ps1)
- [.pfnci/windows/_flexci.ps1](.pfnci/windows/_flexci.ps1)
- [.pfnci/windows/run.bat](.pfnci/windows/run.bat)
- [.pfnci/windows/test.ps1](.pfnci/windows/test.ps1)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cupy/__init__.py](cupy/__init__.py)
- [cupy/_core/__init__.py](cupy/_core/__init__.py)
- [cupy/_core/_carray.pxd](cupy/_core/_carray.pxd)
- [cupy/_core/_carray.pyx](cupy/_core/_carray.pyx)
- [cupy/_core/_fusion_interface.py](cupy/_core/_fusion_interface.py)
- [cupy/_core/_memory_range.pxd](cupy/_core/_memory_range.pxd)
- [cupy/_core/_memory_range.pyx](cupy/_core/_memory_range.pyx)
- [cupy/_core/core.pxd](cupy/_core/core.pxd)
- [cupy/_core/core.pyx](cupy/_core/core.pyx)
- [cupy/_core/dlpack.pxd](cupy/_core/dlpack.pxd)
- [cupy/_core/dlpack.pyx](cupy/_core/dlpack.pyx)
- [cupy/_creation/from_data.py](cupy/_creation/from_data.py)
- [cupy/_environment.py](cupy/_environment.py)
- [cupy/_functional/vectorize.py](cupy/_functional/vectorize.py)
- [cupy/_io/__init__.py](cupy/_io/__init__.py)
- [cupy/_io/npz.py](cupy/_io/npz.py)
- [cupy/_io/text.py](cupy/_io/text.py)
- [cupy/cuda/compiler.py](cupy/cuda/compiler.py)
- [cupy/cuda/cub.pxd](cupy/cuda/cub.pxd)
- [cupy/cuda/cub.pyx](cupy/cuda/cub.pyx)
- [cupy/cuda/cupy_cub.cu](cupy/cuda/cupy_cub.cu)
- [cupy/cuda/cupy_cub.h](cupy/cuda/cupy_cub.h)
- [cupy/cuda/cupy_cufilt.c](cupy/cuda/cupy_cufilt.c)
- [cupy/cuda/cupy_jitify.h](cupy/cuda/cupy_jitify.h)
- [cupy/cuda/jitify.pyx](cupy/cuda/jitify.pyx)
- [cupy/cuda/memory.pxd](cupy/cuda/memory.pxd)
- [cupy/cuda/memory.pyx](cupy/cuda/memory.pyx)
- [cupy/cuda/pinned_memory.pxd](cupy/cuda/pinned_memory.pxd)
- [cupy/random/__init__.py](cupy/random/__init__.py)
- [cupy/random/_bit_generator.pyx](cupy/random/_bit_generator.pyx)
- [cupy/random/_generator_api.pyx](cupy/random/_generator_api.pyx)
- [cupy/random/_kernels.py](cupy/random/_kernels.py)
- [cupy/random/cupy_distributions.cu](cupy/random/cupy_distributions.cu)
- [cupy/random/cupy_distributions.cuh](cupy/random/cupy_distributions.cuh)
- [cupy_backends/cuda/libs/nvtx.pyx](cupy_backends/cuda/libs/nvtx.pyx)
- [cupy_backends/cupy_tx.h](cupy_backends/cupy_tx.h)
- [cupy_backends/stub/cupy_nvtx.h](cupy_backends/stub/cupy_nvtx.h)
- [cupyx/jit/__init__.py](cupyx/jit/__init__.py)
- [cupyx/jit/_builtin_funcs.py](cupyx/jit/_builtin_funcs.py)
- [cupyx/jit/_compile.py](cupyx/jit/_compile.py)
- [cupyx/jit/_cuda_typerules.py](cupyx/jit/_cuda_typerules.py)
- [cupyx/jit/_cuda_types.py](cupyx/jit/_cuda_types.py)
- [cupyx/jit/_interface.py](cupyx/jit/_interface.py)
- [cupyx/jit/_internal_types.py](cupyx/jit/_internal_types.py)
- [cupyx/jit/cg.py](cupyx/jit/cg.py)
- [cupyx/jit/cub.py](cupyx/jit/cub.py)
- [cupyx/scipy/sparse/_base.py](cupyx/scipy/sparse/_base.py)
- [cupyx/tools/install_library.py](cupyx/tools/install_library.py)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/reference/creation.rst](docs/source/reference/creation.rst)
- [docs/source/reference/kernel.rst](docs/source/reference/kernel.rst)
- [docs/source/reference/random.rst](docs/source/reference/random.rst)
- [install/cupy_builder/_environment.py](install/cupy_builder/_environment.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/cupy_tests/core_tests/fusion_tests/test_misc.py](tests/cupy_tests/core_tests/fusion_tests/test_misc.py)
- [tests/cupy_tests/core_tests/test_carray.py](tests/cupy_tests/core_tests/test_carray.py)
- [tests/cupy_tests/core_tests/test_dlpack.py](tests/cupy_tests/core_tests/test_dlpack.py)
- [tests/cupy_tests/core_tests/test_include.py](tests/cupy_tests/core_tests/test_include.py)
- [tests/cupy_tests/core_tests/test_mdspan.py](tests/cupy_tests/core_tests/test_mdspan.py)
- [tests/cupy_tests/core_tests/test_multithreading.py](tests/cupy_tests/core_tests/test_multithreading.py)
- [tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py](tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py)
- [tests/cupy_tests/core_tests/test_raw.py](tests/cupy_tests/core_tests/test_raw.py)
- [tests/cupy_tests/cuda_tests/test_memory.py](tests/cupy_tests/cuda_tests/test_memory.py)
- [tests/cupy_tests/functional_tests/test_vectorize.py](tests/cupy_tests/functional_tests/test_vectorize.py)
- [tests/cupy_tests/misc_tests/test_memory_ranges.py](tests/cupy_tests/misc_tests/test_memory_ranges.py)
- [tests/cupy_tests/random_tests/common_distributions.py](tests/cupy_tests/random_tests/common_distributions.py)
- [tests/cupy_tests/random_tests/test_distributions.py](tests/cupy_tests/random_tests/test_distributions.py)
- [tests/cupy_tests/random_tests/test_generator.py](tests/cupy_tests/random_tests/test_generator.py)
- [tests/cupy_tests/random_tests/test_generator_api.py](tests/cupy_tests/random_tests/test_generator_api.py)
- [tests/cupyx_tests/jit_tests/test_cooperative_groups.py](tests/cupyx_tests/jit_tests/test_cooperative_groups.py)
- [tests/cupyx_tests/jit_tests/test_cub.py](tests/cupyx_tests/jit_tests/test_cub.py)
- [tests/cupyx_tests/jit_tests/test_raw.py](tests/cupyx_tests/jit_tests/test_raw.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_base.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_base.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_coo.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_coo.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_csc.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_csc.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_csr.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_csr.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_dia.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_dia.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py)
- [tests/cupyx_tests/tools_tests/__init__.py](tests/cupyx_tests/tools_tests/__init__.py)
- [tests/cupyx_tests/tools_tests/test_install_library.py](tests/cupyx_tests/tools_tests/test_install_library.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the CuPy project. It is intended to help onboarding engineers navigate the internal architecture and understand the relationships between Python-level APIs and low-level CUDA/ROCm implementations.

## Core Concepts

### ndarray
The fundamental multi-dimensional array object. Unlike `numpy.ndarray`, CuPy's `ndarray` resides in GPU memory. It is defined in Cython for performance and provides a pointer-based interface to the underlying GPU buffer.
*   **Implementation**: [cupy/_core/core.pyx:134-167]()
*   **Data Pointer**: Access via `x.data` which is a `cupy.cuda.MemoryPointer` [cupy/_core/core.pyx:155-155]().

### ufunc (Universal Function)
A function that operates on `ndarrays` in an element-by-element fashion. CuPy's `ufunc` system generates CUDA kernels on-the-fly to execute these operations.
*   **Implementation**: [cupy/__init__.py:57-57]() (imported from `_core`)
*   **Creation**: [cupy/_core/core.pyx:13-13]() (via `create_ufunc`)

### Accelerator
A backend library used to optimize specific operations (e.g., `cub`, `cutensor`). The system dispatches calls to these libraries if available and enabled via environment variables.
*   **Environment Config**: `CUPY_ACCELERATORS` is checked in CI and builder logic [ .pfnci/matrix.yaml:24-24]().
*   **Dispatch Logic**: Managed via `get_routine_accelerators` and related utilities in [cupy/_core/_accelerator.py:1-20]().

---

## Memory Management Terms

### Memory Pool
A performance optimization that caches GPU memory allocations to avoid the high overhead of `cudaMalloc` and `cudaFree`.
*   **Base Class**: [cupy/cuda/memory.pyx:624-624]() (`MemoryPool`)
*   **Allocation Unit**: Memory is aligned to 512 bytes [cupy/cuda/memory.pyx:40-42]().

### MemoryPointer
A Python object that holds a reference to a `BaseMemory` object and an offset. It represents a specific location in GPU memory.
*   **Implementation**: [cupy/cuda/memory.pyx:504-504]()
*   **Unowned Memory**: Wraps pointers not managed by CuPy, such as those from `__cuda_array_interface__` [cupy/cuda/memory.pyx:181-191]().

### Pinned Memory
Host memory that is "page-locked," allowing for faster asynchronous transfers between host and device.
*   **Implementation**: [cupy/cuda/pinned_memory.pyx:31-31]() (`PinnedMemory`)
*   **Pool**: [cupy/cuda/pinned_memory.pyx:198-198]() (`PinnedMemoryPool`)

---

## Compilation & Kernels

### NVRTC (NVIDIA Runtime Compilation)
The library used by CuPy to compile CUDA C++ source code into PTX at runtime.
*   **Wrapper**: [cupy_backends/cuda/libs/nvrtc.pyx:24-24]()
*   **Compiler Logic**: [cupy/cuda/compiler.py:193-198]() (version retrieval) and [cupy/cuda/compiler.py:228-230]() (architecture detection).

### RawKernel / RawModule
APIs that allow users to compile and launch custom CUDA C++ kernels directly from Python source strings.
*   **Kernel Wrapper**: [cupy/cuda/function.pyx:198-198]() (`Function`)
*   **Module Wrapper**: [cupy/cuda/function.pyx:158-158]() (`Module`)

### Jitify
A CuPy-integrated header-only library that simplifies the use of CUDA standard headers (like `cuComplex.h`) within NVRTC by resolving includes at runtime.
*   **Cython Bridge**: [cupy/cuda/jitify.pyx:10-10]()
*   **Exception Handling**: [cupy/cuda/compiler.py:84-85]() (`JitifyException`)

---

## Code Entity Mapping Diagrams

### Array Memory Architecture
The following diagram bridges the natural language concept of "GPU Array" to the specific code entities that manage its lifecycle and data.

**Natural Language to Code Space: Memory**
```mermaid
graph TD
    subgraph "Python Space"
        A["cupy.ndarray"] -- "holds" --> B["cupy.cuda.MemoryPointer"]
    end

    subgraph "Memory Management (Code Space)"
        B -- "references" --> C["cupy.cuda.BaseMemory"]
        C <|-- D["cupy.cuda.Memory (Owned)"]
        C <|-- E["cupy.cuda.UnownedMemory (External)"]
        C <|-- F["cupy.cuda.MemoryAsync (Stream-ordered)"]
        
        G["cupy.cuda.MemoryPool"] -- "manages" --> D
    end

    subgraph "Backend API (Code Space)"
        D -- "calls" --> H["cupy_backends.cuda.api.runtime.malloc"]
        F -- "calls" --> I["cupy_backends.cuda.api.runtime.mallocAsync"]
    end
```
**Sources**: [cupy/_core/core.pyx:134-167](), [cupy/cuda/memory.pyx:85-181](), [cupy/cuda/memory.pyx:504-504](), [cupy/cuda/memory.pyx:624-624]()

### Kernel Compilation Flow
This diagram maps the process of turning a string of C++ code into an executable GPU kernel.

**Natural Language to Code Space: Compilation**
```mermaid
graph LR
    subgraph "User Interface"
        Source["'extern C __global__ ...'"] --> RK["cupy.RawKernel"]
    end

    subgraph "Compilation Pipeline (Code Space)"
        RK -- "uses" --> Comp["cupy.cuda.compiler.compile_using_nvrtc"]
        Comp -- "checks" --> Cache["cupy.cuda._compiler_cache.DiskKernelCacheBackend"]
        Comp -- "calls" --> NVRTC["cupy_backends.cuda.libs.nvrtc"]
    end

    subgraph "Execution (Code Space)"
        NVRTC -- "produces" --> Cubin["CUBIN / PTX"]
        Cubin -- "loaded by" --> Mod["cupy.cuda.function.Module"]
        Mod -- "gets" --> Func["cupy.cuda.function.Function"]
        Func -- "launched via" --> Launch["cupy_backends.cuda.api.driver.launchKernel"]
    end
```
**Sources**: [cupy/cuda/compiler.py:16-23](), [cupy/cuda/function.pyx:158-198](), [tests/cupy_tests/core_tests/test_raw.py:27-34]()

---

## Development Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CTK** | CUDA Toolkit. Often refers to the optional dependency `[ctk]` which installs NVIDIA's component wheels (cudart, nvrtc, etc.). | [setup.py:85-87]() |
| **Softlink** | A mechanism in `cupy_backends` to dynamically load CUDA libraries at runtime rather than linking at compile time. | [setup.py:36-36]() |
| **PTDS** | Per-Thread Default Stream. A CUDA feature where each host thread has its own default stream. | [cupy/cuda/stream.pyx:10-10]() |
| **CUB** | CUDA Unbound. A library of high-performance primitives (sort, scan, reduce) used as an accelerator. | [cupy/cuda/cub.pyx:1-10]() |
| **HIP** | Heterogeneous-compute Interface for Portability. The AMD equivalent of CUDA used for ROCm support. | [setup.py:81-81]() |
| **UMP** | Unified Memory Parallelism / Unified Memory Prefetch. Often controlled via environment variables. | [cupy/cuda/memory.pyx:47-47]() |

**Sources**: [setup.py:81-87](), [cupy/cuda/stream.pyx:10-10](), [cupy/cuda/cub.pyx:1-10](), [cupy/cuda/memory.pyx:47-47]()