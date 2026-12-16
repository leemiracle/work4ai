<!-- source: DeepWiki mcp.deepwiki.com · repo cupy/cupy · page 4 Mathematical Operations · fetched 2026-11-19 -->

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

