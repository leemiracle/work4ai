<!-- source: DeepWiki mcp.deepwiki.com · repo david-cortes/contextualbandits · page 4 Performance and Optimization · fetched 2026-12-07 -->

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/_cy_utils.pyx](contextualbandits/_cy_utils.pyx)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document covers the performance optimization strategies employed throughout the contextualbandits package to achieve high computational efficiency for contextual bandit algorithms. The optimizations span from build-time compiler configurations to runtime numerical libraries and parallel processing capabilities.

For information about the high-level contextual bandit algorithms that benefit from these optimizations, see [Core Modules](#2). For details on specific Cython and C++ implementations, see [Cython Extensions](#4.1) and [C++ Helper Functions](#4.2).

## Build System Performance Optimizations

The package employs a sophisticated build system that automatically detects compiler capabilities and applies optimal performance flags across different platforms and compilers.

### Compiler Optimization Strategy

**Custom Build Extension Class**
```mermaid
graph TD
    setup["setup.py"]
    build_ext_subclass["build_ext_subclass"]
    compiler_detection["Compiler Detection"]
    flag_testing["Flag Testing"]
    optimization["Optimization Application"]
    
    setup --> build_ext_subclass
    build_ext_subclass --> compiler_detection
    compiler_detection --> flag_testing
    flag_testing --> optimization
    
    subgraph "Platform Detection"
        msvc["MSVC Compiler"]
        gcc_clang["GCC/Clang"]
        apple["Apple/Darwin"]
    end
    
    subgraph "Optimization Flags"
        o3["-O3"]
        march["-march=native"]
        openmp["-fopenmp"]
        cpp11["-std=c++11"]
    end
    
    compiler_detection --> msvc
    compiler_detection --> gcc_clang
    compiler_detection --> apple
    
    optimization --> o3
    optimization --> march
    optimization --> openmp
    optimization --> cpp11
```

The `build_ext_subclass` in [setup.py:19-171]() implements intelligent compiler flag detection and application. It performs runtime testing of compiler capabilities using the `test_supports_compile_arg` method to ensure compatibility across different systems.

### Cross-Platform Optimization Handling

| Platform | Compiler | Optimization Flags | OpenMP Strategy |
|----------|----------|-------------------|-----------------|
| Windows | MSVC | `/O2`, `/openmp` | Native MSVC OpenMP |
| Linux/Unix | GCC/Clang | `-O3`, `-march=native`, `-fopenmp` | Standard OpenMP linking |
| macOS | Clang | `-O3`, `-march=native`, `-Xclang -fopenmp` | Homebrew libomp detection |

Sources: [setup.py:21-36](), [setup.py:75-129]()

### Architecture-Specific Optimizations

The build system includes sophisticated architecture detection to avoid conflicts with user-specified compiler flags:

```mermaid
graph LR
    env_check["Environment Check"]
    cflags["CFLAGS Analysis"]
    cxxflags["CXXFLAGS Analysis"]
    march_detection["Architecture Flag Detection"]
    native_optimization["Native Optimization Application"]
    
    env_check --> cflags
    env_check --> cxxflags
    cflags --> march_detection
    cxxflags --> march_detection
    march_detection --> native_optimization
    
    subgraph "Architecture Flags"
        march_flag["-march"]
        mcpu_flag["-mcpu"]
        sse_flags["SSE variants"]
        avx_flags["AVX variants"]
    end
    
    march_detection --> march_flag
    march_detection --> mcpu_flag
    march_detection --> sse_flags
    march_detection --> avx_flags
```

The system checks for existing architecture flags in `CFLAGS` and `CXXFLAGS` environment variables to prevent double-specification, using methods like `check_cflags_contain_arch` and `check_cxxflags_contain_arch`.

Sources: [setup.py:39-74]()

## Cython Extensions for Numerical Performance

The package implements performance-critical operations in Cython to achieve near-C performance while maintaining Python integration.

### Core Numerical Utilities

**Cython Function Architecture**
```mermaid
graph TB
    python_api["Python API Layer"]
    cython_wrapper["Cython Wrapper Functions"]
    cpp_backend["C++ Backend Functions"]
    lapack_blas["BLAS/LAPACK Integration"]
    
    subgraph "Key Functions"
        choice_over_rows["_choice_over_rows"]
        matrix_inv_symm["_matrix_inv_symm"]
        topN_byrow["topN_byrow"]
        topN_softmax["topN_byrow_softmax"]
    end
    
    python_api --> cython_wrapper
    cython_wrapper --> choice_over_rows
    cython_wrapper --> matrix_inv_symm
    cython_wrapper --> topN_byrow
    cython_wrapper --> topN_softmax
    
    choice_over_rows --> cpp_backend
    topN_byrow --> cpp_backend
    topN_softmax --> cpp_backend
    matrix_inv_symm --> lapack_blas
```

### Memory Management and Array Operations

The Cython extensions implement efficient array handling with C-contiguous memory layouts and direct pointer access:

| Function | Purpose | Performance Strategy |
|----------|---------|---------------------|
| `_choice_over_rows` | Random selection over matrix rows | C++ parallel implementation with direct array pointers |
| `_matrix_inv_symm` | Symmetric matrix inversion | Direct LAPACK calls with in-place operations |
| `topN_byrow` | Top-N selection per row | Parallel C++ sorting with memory-efficient output |
| `topN_byrow_softmax` | Softmax-weighted top-N selection | Combined probability and selection in single pass |

The functions use `np.require` with specific requirements like `["C_CONTIGUOUS", "OWNDATA"]` to ensure optimal memory layout for C++ processing.

Sources: [contextualbandits/_cy_utils.pyx:36-60](), [contextualbandits/_cy_utils.pyx:100-153]()

### BLAS/LAPACK Integration

Direct integration with high-performance linear algebra libraries is achieved through SciPy's Cython LAPACK interface:

```mermaid
graph LR
    matrix_operation["Matrix Operations"]
    cython_lapack["scipy.linalg.cython_lapack"]
    lapack_routines["LAPACK Routines"]
    
    subgraph "LAPACK Functions"
        dpotrf["dpotrf - Cholesky Factorization"]
        dpotri["dpotri - Matrix Inversion"]
    end
    
    matrix_operation --> cython_lapack
    cython_lapack --> lapack_routines
    lapack_routines --> dpotrf
    lapack_routines --> dpotri
```

The `_matrix_inv_symm` function demonstrates this integration by performing symmetric positive definite matrix inversion using Cholesky decomposition, with direct LAPACK calls executed under `nogil` for maximum performance.

Sources: [contextualbandits/_cy_utils.pyx:5](), [contextualbandits/_cy_utils.pyx:62-78]()

## C++ Backend Integration

Performance-critical algorithms are implemented in C++ and accessed through Cython interfaces to leverage compiler optimizations and parallel processing capabilities.

### C++ Function Interface

The package defines external C++ functions that are compiled and linked with the Cython extensions:

| C++ Function | Purpose | Parallelization |
|-------------|---------|-----------------|
| `choice_over_rows_cpp` | Multinomial sampling across rows | OpenMP parallel rows |
| `topN_byrow_cpp` | Deterministic top-N selection | OpenMP parallel sorting |
| `topN_softmax_cpp` | Probabilistic top-N with softmax | OpenMP with thread-safe RNG |

These functions accept raw array pointers and dimensions, enabling zero-copy data transfer between Python and C++ with explicit thread count control.

Sources: [contextualbandits/_cy_utils.pyx:8-34]()

### Parallel Processing Architecture

```mermaid
graph TB
    python_call["Python Function Call"]
    cython_wrapper["Cython Wrapper"]
    cpp_function["C++ Function"]
    openmp_dispatch["OpenMP Thread Dispatch"]
    
    subgraph "Thread Pool"
        thread1["Thread 1"]
        thread2["Thread 2"]
        threadn["Thread N"]
    end
    
    subgraph "Memory Access"
        contiguous_arrays["C-Contiguous Arrays"]
        direct_pointers["Direct Pointer Access"]
    end
    
    python_call --> cython_wrapper
    cython_wrapper --> contiguous_arrays
    contiguous_arrays --> direct_pointers
    cython_wrapper --> cpp_function
    cpp_function --> openmp_dispatch
    openmp_dispatch --> thread1
    openmp_dispatch --> thread2
    openmp_dispatch --> threadn
```

The architecture ensures that Python's GIL is released during C++ execution (`nogil` context), allowing true parallel processing across multiple threads while maintaining memory safety through proper array handling.

Sources: [contextualbandits/_cy_utils.pyx:52-59](), [contextualbandits/_cy_utils.pyx:115-123]()

## Performance-Critical Extension Modules

The build system creates optimized extension modules for different components of the contextual bandit algorithms:

### Extension Module Configuration

**Build Target Architecture**
```mermaid
graph TD
    setup_py["setup.py"]
    extension_config["Extension Configuration"]
    
    subgraph "Extension Modules"
        linreg_double["contextualbandits.linreg._wrapper_double"]
        linreg_float["contextualbandits.linreg._wrapper_float"]
        cy_utils["contextualbandits._cy_utils"]
    end
    
    subgraph "Source Files"
        linreg_double_pyx["linreg_double.pyx"]
        linreg_float_pyx["linreg_float.pyx"]
        cy_utils_pyx["_cy_utils.pyx"]
    end
    
    subgraph "Compilation Targets"
        numpy_integration["NumPy C API"]
        cpp_language["C++ Language Support"]
        optimization_flags["Compiler Optimizations"]
    end
    
    setup_py --> extension_config
    extension_config --> linreg_double
    extension_config --> linreg_float
    extension_config --> cy_utils
    
    linreg_double --> linreg_double_pyx
    linreg_float --> linreg_float_pyx
    cy_utils --> cy_utils_pyx
    
    extension_config --> numpy_integration
    extension_config --> cpp_language
    extension_config --> optimization_flags
```

Each extension module is configured with NumPy include directories and platform-specific optimization flags applied by the custom build class.

Sources: [setup.py:192-202]()

### Precision-Optimized Linear Regression

The package provides both single and double precision implementations of linear regression algorithms to balance performance and memory usage:

| Module | Precision | Use Case |
|--------|-----------|----------|
| `_wrapper_double` | 64-bit double | High-precision requirements |
| `_wrapper_float` | 32-bit float | Memory-constrained environments |

This dual-precision approach allows users to choose the appropriate trade-off between numerical accuracy and computational efficiency based on their specific contextual bandit requirements.

Sources: [setup.py:193-198]()

## Runtime Performance Considerations

The optimized components work together to provide high-performance contextual bandit implementations with several key performance characteristics:

### Memory Efficiency Strategies

- **C-contiguous array layouts** for optimal cache performance
- **In-place operations** where mathematically feasible  
- **Direct pointer access** to eliminate Python object overhead
- **Preallocated output arrays** to minimize memory allocation

### Computational Efficiency Features

- **Parallel execution** with OpenMP for multi-core utilization
- **BLAS/LAPACK integration** for optimized linear algebra
- **Compiler auto-vectorization** through appropriate flags
- **Thread-safe random number generation** for concurrent operations

Sources: [contextualbandits/_cy_utils.pyx:1-154](), [setup.py:1-203]()

---

