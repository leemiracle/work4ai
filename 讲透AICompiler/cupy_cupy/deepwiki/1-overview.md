<!-- source: DeepWiki mcp.deepwiki.com · repo cupy/cupy · page 1 Overview · fetched 2026-11-17 -->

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

