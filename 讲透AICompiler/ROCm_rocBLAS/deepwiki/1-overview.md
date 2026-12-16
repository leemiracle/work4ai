<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [docs/conceptual/rocblas-design-notes.rst](docs/conceptual/rocblas-design-notes.rst)
- [docs/how-to/Contributors_Guide.rst](docs/how-to/Contributors_Guide.rst)
- [docs/how-to/Programmers_Guide.rst](docs/how-to/Programmers_Guide.rst)
- [docs/how-to/logging-in-rocblas.rst](docs/how-to/logging-in-rocblas.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install/Linux_Install_Guide.rst](docs/install/Linux_Install_Guide.rst)
- [docs/install/Windows_Install_Guide.rst](docs/install/Windows_Install_Guide.rst)
- [docs/reference/API_Reference-Guide.rst](docs/reference/API_Reference-Guide.rst)
- [docs/reference/acknowledge.rst](docs/reference/acknowledge.rst)
- [docs/reference/beta-features.rst](docs/reference/beta-features.rst)
- [docs/reference/data-type-support.rst](docs/reference/data-type-support.rst)
- [docs/reference/datatypes.rst](docs/reference/datatypes.rst)
- [docs/reference/deprecations.rst](docs/reference/deprecations.rst)
- [docs/reference/level-1.rst](docs/reference/level-1.rst)
- [docs/reference/level-2.rst](docs/reference/level-2.rst)
- [docs/reference/level-3.rst](docs/reference/level-3.rst)
- [docs/reference/memory-alloc.rst](docs/reference/memory-alloc.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/what-is-rocblas.rst](docs/what-is-rocblas.rst)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/blas3/rocblas_gemm.cpp](library/src/blas3/rocblas_gemm.cpp)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)

</details>



rocBLAS is the Radeon Open Compute (ROCm) Basic Linear Algebra Subprograms (BLAS) library, providing high-performance implementations of standard BLAS routines optimized for AMD GPUs. This document introduces the fundamental concepts, architecture, and components of the rocBLAS library to help developers understand its structure and functionality.

For detailed information on programming with rocBLAS, see [Programmers Guide](#2.2). For information about specific API functions, refer to the corresponding reference documentation ([Level 1](#4), [Level 2](#4.1), [Level 3](#4.2)).

Sources: [docs/index.rst:1-41](). [docs/what-is-rocblas.rst]() (referenced but not provided).

## Architecture Overview

rocBLAS implements the standard BLAS interface for matrix and vector operations with several key extensions designed for modern GPU architectures. The library is built on HIP (Heterogeneous-Computing Interface for Portability) for hardware portability and leverages specialized kernel generators for performance.

### Core Components

```mermaid
graph TD
    subgraph "rocBLAS Architecture"
        Core["Core Library API"]
        Core --> L1["Level 1 (Vector-Vector)<br>asum, axpy, dot, etc."]
        Core --> L2["Level 2 (Matrix-Vector)<br>gemv, trsv, symv, etc."]
        Core --> L3["Level 3 (Matrix-Matrix)<br>gemm, trsm, syrk, etc."]
        Core --> EX["Extended Precision API<br>_ex functions"]
        Core --> AUX["Auxiliary Functions<br>handles, device memory, etc."]
        
        L3 --> GEMM["GEMM Implementation"]
        
        GEMM --> TensileInt["Tensile Integration"]
        GEMM --> hipBLASLtInt["hipBLASLt Integration"]
        
        TensileInt --> TensileGen["Tensile Kernel Generator"]
        
        AUX --> HandleMgmt["Handle Management"]
        AUX --> DevMem["Device Memory Management"]
        AUX --> Logging["Logging & Profiling"]
    end
```

Sources: [CMakeLists.txt:34-63](), [CMakeLists.txt:148-231](), [library/src/CMakeLists.txt:24-137](), [docs/conceptual/rocblas-design-notes.rst:14-19]().

## Core Functionality

rocBLAS implements the three standard BLAS levels, plus extensions for mixed precision and architecture-specific optimizations:

1. **Level 1 BLAS**: Vector operations like dot products, vector norms, and scaling
2. **Level 2 BLAS**: Matrix-vector operations like matrix-vector multiplication
3. **Level 3 BLAS**: Matrix-matrix operations like matrix multiplication (GEMM), triangular solvers
4. **BLAS Extensions**: Mixed-precision operations, batched operations, strided-batched operations

### Function Organization Hierarchy

```mermaid
graph TD
    subgraph "External API"
        CFunc["C API Functions<br>rocblas_Xgemm()"]
        FortranFunc["Fortran API Functions<br>rocblas_Xgemm_fortran()"]
        ILP64Func["ILP64 API Functions<br>rocblas_Xgemm_64()"]
    end
    
    subgraph "Implementation Layers"
        ImplLayer["_impl Functions<br>rocblas_Xgemm_impl()"]
        TemplateLayer["_template Functions<br>rocblas_Xgemm_template()"]
        LauncherLayer["_launcher Functions"]
        KernelLayer["_kernel Device Functions"]
    end
    
    CFunc --> ImplLayer
    FortranFunc --> ImplLayer
    ILP64Func --> ImplLayer
    
    ImplLayer --> TemplateLayer
    TemplateLayer --> LauncherLayer
    LauncherLayer --> KernelLayer
    
    subgraph "Special Implementations"
        TensileKernels["Tensile-Generated Kernels"]
        HipBLASLt["hipBLASLt Kernels"]
    end
    
    LauncherLayer --> TensileKernels
    LauncherLayer --> HipBLASLt
```

Sources: [library/src/CMakeLists.txt:337-387](), [library/src/CMakeLists.txt:397-640](), [library/src/blas3/rocblas_gemm.cpp:1-19](), [docs/how-to/Programmers_Guide.rst:30-70]().

## Integration with Tensile and hipBLASLt

rocBLAS leverages two key components for optimized performance:

1. **Tensile**: A template library and code generator that produces highly optimized GPU kernels for specific matrix dimensions and data types. It generates specialized kernels for each AMD GPU architecture to maximize performance.

2. **hipBLASLt**: A lightweight BLAS-like library focused on GEMM operations with advanced features like activation functions, bias vectors, and specialized data layouts.

```mermaid
flowchart TD
    subgraph "Function Call Flow"
        UserCode["User Application"]
        rocBLASAPI["rocBLAS API"]
        Dispatcher["Problem Dispatcher"]
        
        UserCode --> rocBLASAPI
        rocBLASAPI --> Dispatcher
        
        Dispatcher --> |"Matrix-Matrix Operations"| GEMMPath["GEMM Path"]
        Dispatcher --> |"Matrix-Vector Operations"| GEMVPath["GEMV Path"]
        Dispatcher --> |"Other Operations"| OtherPath["Direct Kernels"]
        
        GEMMPath --> SolutionSelect["Solution Selection"]
        SolutionSelect --> |"Size/Type-specific solution"| TensileKernel["Tensile Kernel"]
        SolutionSelect --> |"For specific patterns"| hipBLASLtKernel["hipBLASLt Kernel"]
        SolutionSelect --> |"Fallback"| SourceGEMMKernel["Source GEMM Kernel"]
    end
```

Sources: [CMakeLists.txt:146-208](), [library/src/CMakeLists.txt:33-122](), [docs/conceptual/rocblas-design-notes.rst:14-20]().

## Source Code Organization

The rocBLAS repository is organized into three primary components:

1. **Library**: Contains the core rocBLAS implementation
2. **Clients**: Contains test, benchmark, and sample applications
3. **Infrastructure**: Contains build scripts, documentation, and other supporting files

```mermaid
graph TD
    subgraph "rocBLAS Repository Structure"
        Root["Repository Root"]
        
        Root --> Library["library/"]
        Root --> Clients["clients/"]
        Root --> Scripts["Build Scripts"]
        Root --> Docs["docs/"]
        
        Library --> LibInclude["include/ - Public headers"]
        Library --> LibSrc["src/ - Implementation"]
        
        LibSrc --> Blas1["blas1/ - Vector operations"]
        LibSrc --> Blas2["blas2/ - Matrix-vector operations"]
        LibSrc --> Blas3["blas3/ - Matrix-matrix operations"]
        LibSrc --> BlasEx["blas_ex/ - Extended precision"]
        LibSrc --> Src64["src64/ - ILP64 implementation"]
        
        Clients --> Tests["gtest/ - Unit tests"]
        Clients --> Benchmarks["benchmarks/ - Performance tests"]
        Clients --> Samples["samples/ - Example code"]
    end
```

Sources: [docs/how-to/Programmers_Guide.rst:15-70](), [library/src/CMakeLists.txt:23-250](), [clients/CMakeLists.txt:1-263]().

## Key Features

### Data Type Support

rocBLAS supports a wide range of data types to accommodate different precision requirements:

| Data Type | Description | APIs |
|-----------|-------------|------|
| float | Single precision | rocblas_sXXX functions |
| double | Double precision | rocblas_dXXX functions |
| rocblas_half | Half precision (16-bit) | rocblas_hXXX functions |
| rocblas_bfloat16 | Brain floating-point | Mixed precision APIs |
| rocblas_float_complex | Complex single precision | rocblas_cXXX functions |
| rocblas_double_complex | Complex double precision | rocblas_zXXX functions |
| int8_t | 8-bit integer | Mixed precision APIs |

Sources: [clients/benchmarks/client.cpp:133-363](), [docs/reference/data-type-support.rst:1-2]().

### API Variants

Each BLAS function comes in multiple variants to address different use cases:

| Variant | Description | Example |
|---------|-------------|---------|
| Standard | Single operation | rocblas_sgemm |
| Batched | Multiple independent operations with separate matrices | rocblas_sgemm_batched |
| Strided Batched | Multiple operations with matrices at regular memory intervals | rocblas_sgemm_strided_batched |
| Extended Precision | Mixed precision input/output/computation | rocblas_gemm_ex |
| ILP64 | 64-bit indexing for large matrices | rocblas_sgemm_64 |

Sources: [clients/include/rocblas.hpp:167-194](), [docs/reference/level-3.rst:13-57](), [docs/reference/level-2.rst:13-51]().

## Build System

rocBLAS uses CMake as its build system, with several helper scripts to simplify the build process:

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        Install["install.sh - Main installation script"]
        RMake["rmake.py - Build script"]
        CMakeDirect["Direct CMake invocation"]
    end
    
    subgraph "Build Configuration"
        Config["CMake Configuration"]
        TensileConfig["Tensile Configuration"]
        Targets["GPU Architecture Targets"]
    end
    
    subgraph "Build Artifacts"
        Library["librocblas.so - Shared library"]
        Tests["rocblas-test - Test executable"]
        Bench["rocblas-bench - Benchmark executable"]
        Samples["Sample executables"]
    end
    
    Install --> RMake
    RMake --> Config
    CMakeDirect --> Config
    
    Config --> TensileConfig
    Config --> Targets
    
    TensileConfig --> |"Generates optimized kernels"| TensileLib["Tensile Library"]
    
    Config --> Library
    Config --> Tests
    Config --> Bench
    Config --> Samples
    
    TensileLib --> Library
```

Sources: [CMakeLists.txt:73-136](), [install.sh:1-120](), [bump_develop_version.sh:1-28]().

## Performance Considerations

rocBLAS is highly optimized for AMD GPUs through several mechanisms:

1. **Architecture-specific code**: Each AMD GPU architecture (e.g., gfx908, gfx90a, gfx1030) has specialized implementations.

2. **Automatic kernel selection**: For operations like GEMM, rocBLAS automatically selects the best performing kernel based on matrix dimensions, data types, and GPU architecture.

3. **Batched operations**: For many small operations, batched variants provide much higher performance than sequential calls.

4. **Memory management**: Internal workspace memory is optimized to minimize allocations and transfers.

Sources: [CMakeLists.txt:83-113](), [clients/benchmarks/CMakeLists.txt:32-49](), [clients/gtest/CMakeLists.txt:26-40]().

## Testing and Benchmarking

rocBLAS includes comprehensive testing and benchmarking tools:

1. **rocblas-test**: Unit tests based on Google Test framework that verify correctness against reference implementations.

2. **rocblas-bench**: Performance benchmarking tool that measures FLOPS (floating-point operations per second) and execution time.

3. **rocblas-gemm-tune**: Specialized tool for tuning GEMM kernels to specific problem sizes and architectures.

Sources: [clients/benchmarks/CMakeLists.txt:1-112](), [clients/gtest/CMakeLists.txt:1-216](), [CHANGELOG.md:16-102]().

## Function Logging and Debugging

rocBLAS provides extensive logging capabilities for debugging and performance analysis through environment variables:

| Environment Variable | Purpose |
|----------------------|---------|
| ROCBLAS_LAYER | Controls logging layers (API trace, parameter values, etc.) |
| ROCBLAS_LOG_TRACE_PATH | Path for function trace output |
| ROCBLAS_LOG_BENCH_PATH | Path for benchmark-style logging output |
| ROCBLAS_LOG_PROFILE_PATH | Path for profile information |

Sources: [docs/how-to/logging-in-rocblas.rst:1-25]().

## Version History and Compatibility

rocBLAS follows semantic versioning, with detailed changes tracked in the CHANGELOG.md file. Major version updates may introduce API changes, while minor versions maintain backward compatibility.

The most recent major changes include:
- Addition of ILP64 API for handling matrices larger than 2 billion elements
- Integration with hipBLASLt for specialized GEMM operations
- Optimization for newer AMD GPU architectures like RDNA3 and CDNA3

Sources: [CHANGELOG.md:1-84](), [docs/reference/deprecations.rst:1-34]().

---

