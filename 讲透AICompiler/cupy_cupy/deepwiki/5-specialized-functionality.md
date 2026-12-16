<!-- source: DeepWiki mcp.deepwiki.com · repo cupy/cupy · page 5 Specialized Functionality · fetched 2026-11-17 -->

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

