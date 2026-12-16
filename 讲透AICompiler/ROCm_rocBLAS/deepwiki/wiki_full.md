# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/common/CMakeLists.txt](clients/common/CMakeLists.txt)
- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/gtest/set_get_matrix_gtest.cpp](clients/gtest/set_get_matrix_gtest.cpp)
- [clients/gtest/set_get_matrix_gtest.yaml](clients/gtest/set_get_matrix_gtest.yaml)
- [clients/gtest/set_get_pointer_mode_gtest.cpp](clients/gtest/set_get_pointer_mode_gtest.cpp)
- [clients/gtest/set_get_vector_gtest.cpp](clients/gtest/set_get_vector_gtest.cpp)
- [clients/gtest/set_get_vector_gtest.yaml](clients/gtest/set_get_vector_gtest.yaml)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [clients/include/testing_set_get_matrix.hpp](clients/include/testing_set_get_matrix.hpp)
- [clients/include/testing_set_get_matrix_async.hpp](clients/include/testing_set_get_matrix_async.hpp)
- [clients/include/testing_set_get_vector.hpp](clients/include/testing_set_get_vector.hpp)
- [clients/include/testing_set_get_vector_async.hpp](clients/include/testing_set_get_vector_async.hpp)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/rocblas_auxiliary.cpp](library/src/rocblas_auxiliary.cpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



The Core Architecture of rocBLAS defines the foundational structure and components that enable high-performance Basic Linear Algebra Subprograms (BLAS) operations on AMD GPUs. This document explains the key architectural components, their relationships, and how they work together to provide efficient linear algebra functionality.

For details on specific implementations and components, see the related pages:
- [BLAS Function Organization](#2.1)
- [Handle and Memory Management](#2.2)
- [Tensile and hipBLASLt Integration](#2.3)
- [GEMM Operations](#3)

## Overall Architecture

rocBLAS is designed as a layered system that maps high-level BLAS operations to efficient GPU implementations. The architecture bridges the gap between the standard BLAS interface and the underlying hardware-specific optimizations required for peak performance on AMD GPUs.

### Layered Architecture Diagram

```mermaid
graph TD
    subgraph "Client Applications"
        Benchmarks["Benchmarks"] --> API
        Tests["Tests"] --> API
        Samples["Sample Code"] --> API
    end
    
    subgraph "rocBLAS Library"
        API["API Layer"] --> ImplLayer
        ImplLayer["Implementation Layer"] --> OptLayer
        OptLayer["Optimization Layer"] --> HWLayer
        HWLayer["Hardware Abstraction Layer"]
        
        subgraph "Core Components"
            ImplLayer --- HandleMgmt["Handle Management"]
            ImplLayer --- BLAS["BLAS Operations"]
            ImplLayer --- Aux["Auxiliary Functions"]
        end
        
        subgraph "BLAS Operations"
            BLAS --- L1["Level 1: Vector Operations"]
            BLAS --- L2["Level 2: Matrix-Vector Operations"]
            BLAS --- L3["Level 3: Matrix-Matrix Operations"]
            BLAS --- EX["BLAS Extensions"]
        end
        
        subgraph "Optimization Engines"
            OptLayer --- Tensile["Tensile Integration"]
            OptLayer --- HipBLASLt["hipBLASLt Integration"]
        end
    end
    
    HWLayer --> HIP["HIP Runtime"]
    HIP --> GPU["AMD GPU Hardware"]
```

Sources: [CMakeLists.txt:35-77](), [library/src/CMakeLists.txt:24-93]()

## Key Components

### Handle System

The central component of rocBLAS is the handle system, implemented primarily through the `_rocblas_handle` class. The handle encapsulates state, manages resources, and provides context for BLAS operations.

```mermaid
classDiagram
    class "_rocblas_handle" {
        -int device
        -int arch
        -hipStream_t stream
        -void* device_memory
        -size_t device_memory_size
        -rocblas_atomics_mode atomics_mode
        -rocblas_pointer_mode pointer_mode
        +create()
        +destroy()
        +set_stream()
        +get_stream()
        +device_malloc()
        +device_free()
    }
    
    class "rocblas_device_malloc" {
        +alloc()
        +free()
    }
    
    "_rocblas_handle" "1" -- "1" "rocblas_device_malloc" : uses
    "_rocblas_handle" "1" -- "1" "hipStream_t" : contains
    "_rocblas_handle" "0..1" -- "0..1" "hipblasLtHandle_t" : contains when enabled
```

Sources: [library/src/handle.cpp:163-281](), [library/src/include/handle.hpp:118-704]()

Key aspects of the handle system:

- **Device Management**: Tracks the GPU device being used
- **Memory Management**: Allocates and manages GPU memory
- **Stream Management**: Manages the HIP stream for asynchronous operations
- **State Configuration**: Manages settings like pointer mode and atomics mode
- **Optimization Integration**: Links to Tensile and hipBLASLt resources when enabled

### Memory Management System

rocBLAS uses a sophisticated memory management system to minimize allocation overhead and improve performance. The memory system typically allocates a large block of device memory when a handle is created, then manages this memory as a pool for BLAS operations.

```mermaid
graph TD
    subgraph "Device Memory Management"
        HandleCreate["Handle Creation"] --> InitMem["Initialize Memory System"]
        InitMem --> AllocPool["Allocate Memory Pool"]
        
        Function["BLAS Function Call"] --> CheckMem["Check Available Memory"]
        CheckMem --> EnoughMem{"Enough Memory?"}
        EnoughMem -->|"Yes"| AllocFromPool["Allocate from Pool"]
        EnoughMem -->|"No"| Realloc["Reallocate Larger Pool"]
        
        HandleDestroy["Handle Destruction"] --> FreeMem["Free All Device Memory"]
    end
```

Sources: [library/src/handle.cpp:190-242](), [library/src/include/rocblas_device_malloc.hpp:1-100]()

The memory management system supports:

- **Pooled Allocation**: Reduces overhead of frequent allocations
- **Dynamic Resizing**: Can grow the pool if needed
- **Memory Reuse**: Efficiently reuses memory across operations
- **Stream-ordered Allocation**: Optional feature for newer ROCm versions (5.3+)

### BLAS Operation Organization

rocBLAS implements BLAS operations organized by levels, following the standard BLAS classification:

```mermaid
graph TD
    subgraph "BLAS Implementation Hierarchy"
        BLAS["BLAS API"] --- L1["Level 1: Vector-Vector"]
        BLAS --- L2["Level 2: Matrix-Vector"]
        BLAS --- L3["Level 3: Matrix-Matrix"]
        BLAS --- EX["BLAS Extensions"]
        
        L1 --- L1Ops["AXPY, DOT, ASUM, etc."]
        L2 --- L2Ops["GEMV, GER, TRSV, etc."]
        L3 --- L3Ops["GEMM, TRSM, SYRK, etc."]
        EX --- EXOps["GEMM_EX, TRSM_EX, etc."]
        
        L3Ops --- GEMM["GEMM Implementation"]
        GEMM --- TensileGEMM["Tensile GEMM"]
        GEMM --- HipBLASLtGEMM["hipBLASLt GEMM"]
        GEMM --- FallbackGEMM["Fallback GEMM"]
    end
```

Sources: [library/src/CMakeLists.txt:336-387](), [library/src/CMakeLists.txt:229-227](), [library/src/CMakeLists.txt:129-165]()

The implementation is organized into:

- **Level 1**: Vector-vector operations (generally memory bandwidth bound)
  - Examples: ASUM, AXPY, DOT, COPY, SCAL
- **Level 2**: Matrix-vector operations (generally memory bandwidth bound)
  - Examples: GEMV, GER, TRSV, SYMV
- **Level 3**: Matrix-matrix operations (generally compute bound)
  - Examples: GEMM, TRSM, SYRK, SYMM
- **BLAS Extensions**: Extended precision and specialized variants
  - Examples: GEMM_EX, TRSM_EX, AXPY_EX

### Tensile Integration

Tensile is a key component of rocBLAS that provides highly optimized matrix multiplication kernels. The integration is primarily managed through the `tensile_host.cpp` file.

```mermaid
graph TD
    subgraph "Tensile Integration"
        GEMM_API["GEMM API Functions"] --> Dispatcher["GEMM Dispatcher"]
        
        Dispatcher --> TensilePath["Tensile Path"]
        
        TensilePath --> TensileHost["Tensile Host Interface"]
        TensileHost --> ProblemAnalysis["Problem Analysis"]
        ProblemAnalysis --> SolutionSelection["Solution Selection"]
        SolutionSelection --> KernelLaunch["Kernel Launch"]
        
        SolutionSelection --> SolutionLibrary["Solution Library"]
        SolutionLibrary --> ArchSpecific["Architecture-Specific Solutions"]
    end
```

Sources: [library/src/tensile_host.cpp:22-457](), [library/src/include/tensile_host.hpp:26-72]()

Key aspects of the Tensile integration:

- **Problem Analysis**: Converts rocBLAS problem definitions to Tensile format
- **Solution Selection**: Chooses optimal kernels based on problem characteristics
- **Architecture-Specific Solutions**: Different optimized code paths for different GPU architectures (gfx803, gfx900, gfx906, etc.)
- **Lazy Loading**: Can load specific solutions on demand to improve initialization time

### hipBLASLt Integration

When enabled, rocBLAS can also leverage hipBLASLt for additional optimization options, particularly for GEMM operations. This integration is managed through the `hipblaslt_host.cpp` file.

```mermaid
graph TD
    subgraph "hipBLASLt Integration"
        GEMM_API["GEMM API Functions"] --> Dispatcher["GEMM Dispatcher"]
        
        Dispatcher --> HipBLASLtPath["hipBLASLt Path"]
        
        HipBLASLtPath --> HipBLASLtHost["hipBLASLt Host Interface"]
        HipBLASLtHost --> ProblemConversion["Problem Conversion"]
        ProblemConversion --> HipBLASLtExecution["hipBLASLt Execution"]
    end
```

Sources: [library/src/hipblaslt_host.cpp:22-40](), [library/src/include/hipblaslt_host.hpp:1-30](), [CMakeLists.txt:148-162]()

The hipBLASLt integration:

- **Environment Detection**: Checks if hipBLASLt should be used based on environment variables
- **Problem Mapping**: Converts rocBLAS problem definitions to hipBLASLt format
- **Alternative Optimization**: Provides different optimization strategies than Tensile

## Execution Flow

The typical flow of using rocBLAS involves these steps:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant rocBLAS as "rocBLAS Library"
    participant Tensile as "Tensile/hipBLASLt"
    participant GPU as "GPU Hardware"
    
    App->>rocBLAS: rocblas_create_handle()
    rocBLAS->>rocBLAS: Initialize handle
    rocBLAS->>rocBLAS: Allocate device memory
    rocBLAS-->>App: Return handle
    
    App->>rocBLAS: Set handle properties
    
    App->>rocBLAS: BLAS function call
    rocBLAS->>rocBLAS: Validate parameters
    rocBLAS->>rocBLAS: Prepare operation
    
    alt Level 3 Operation
        rocBLAS->>Tensile: Forward to optimization engine
        Tensile->>GPU: Launch optimized kernel
    else Level 1/2 or Simple Operation
        rocBLAS->>GPU: Launch kernel directly
    end
    
    GPU-->>App: Results
    
    App->>rocBLAS: rocblas_destroy_handle()
    rocBLAS->>rocBLAS: Free resources
```

Sources: [library/src/handle.cpp:163-295](), [library/src/tensile_host.cpp:320-440]()

## Build System and Configuration

The rocBLAS build system is based on CMake and provides multiple configuration options:

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        rmake["rmake.py"]
        install["install.sh"]
        cmake["Direct CMake"]
    end
    
    subgraph "CMake Configuration"
        CMakeList["Top-level CMakeLists.txt"]
        libCMake["library/CMakeLists.txt"]
        srcCMake["library/src/CMakeLists.txt"]
    end
    
    subgraph "Build Options"
        TensileOpt["BUILD_WITH_TENSILE"]
        HipBLASLtOpt["BUILD_WITH_HIPBLASLT"]
        ClientOpt["BUILD_CLIENTS"]
        GPUTargets["GPU_TARGETS"]
    end
    
    subgraph "Dependencies"
        Tensile["Tensile"]
        HIP["HIP Runtime"]
        ROCm["ROCm Platform"]
    end
    
    rmake --> CMakeList
    install --> rmake
    cmake --> CMakeList
    
    CMakeList --> libCMake
    libCMake --> srcCMake
    
    CMakeList --> TensileOpt
    CMakeList --> HipBLASLtOpt
    CMakeList --> ClientOpt
    CMakeList --> GPUTargets
    
    TensileOpt -->|"If enabled"| Tensile
    CMakeList --> HIP
    CMakeList --> ROCm
```

Sources: [install.sh:75-246](), [CMakeLists.txt:82-146](), [CMakeLists.txt:183-202]()

Key build configuration options include:

- **Tensile Integration**: Can be enabled/disabled via `BUILD_WITH_TENSILE`
- **hipBLASLt Integration**: Can be enabled/disabled via `BUILD_WITH_HIPBLASLT`
- **Client Applications**: Can build benchmarks, tests, and samples
- **Target Architectures**: Can specify which GPU architectures to optimize for via `GPU_TARGETS`
- **Shared/Static Library**: Controls whether rocBLAS is built as shared or static library

## Client Applications

rocBLAS includes several client applications that showcase usage and verify correctness:

```mermaid
graph TD
    subgraph "Client Applications"
        Clients["rocBLAS Clients"] --> Benchmarks["Benchmarks"]
        Clients --> Tests["Tests"]
        Clients --> Samples["Code Samples"]
        
        Benchmarks --> BenchExe["rocblas-bench"]
        Benchmarks --> TuneExe["rocblas-gemm-tune"]
        
        Tests --> TestExe["rocblas-test"]
        
        Samples --> C_Samples["C Examples"]
        Samples --> CPP_Samples["C++ Examples"]
        Samples --> Fortran_Samples["Fortran Examples"]
    end
```

Sources: [clients/CMakeLists.txt:1-262](), [clients/benchmarks/CMakeLists.txt:1-112](), [clients/gtest/CMakeLists.txt:1-216](), [clients/samples/CMakeLists.txt:1-126]()

The client applications provide:

- **Benchmarks**: Performance measurements and tuning tools
- **Tests**: Comprehensive correctness tests using GoogleTest
- **Samples**: Example code showing proper API usage
- **Multi-language Support**: Examples in C, C++, and Fortran

## Architecture-Specific Optimizations

rocBLAS includes optimizations for various AMD GPU architectures:

```mermaid
graph TD
    subgraph "Architecture-Specific Optimizations"
        OptLib["Optimization Library"] --> ArchDetect["Architecture Detection"]
        
        ArchDetect --> GFX8["GFX8 (e.g., gfx803)"]
        ArchDetect --> GFX9["GFX9 (e.g., gfx900, gfx906)"]
        ArchDetect --> GFX90A["GFX90A (MI100, MI200)"]
        ArchDetect --> GFX10["GFX10 (RDNA/RDNA2)"]
        ArchDetect --> GFX11["GFX11 (RDNA3)"]
        
        GFX8 --> Kernels8["Optimized Kernels"]
        GFX9 --> Kernels9["Optimized Kernels"]
        GFX90A --> Kernels90A["Optimized Kernels"]
        GFX10 --> Kernels10["Optimized Kernels"]
        GFX11 --> Kernels11["Optimized Kernels"]
    end
```

Sources: [library/src/handle.cpp:81-158](), [library/src/tensile_host.cpp:232-297](), [CMakeLists.txt:82-146]()

The architecture-specific optimizations:

- **Architecture Detection**: Automatically detects GPU architecture at runtime
- **Specialized Kernels**: Different code paths optimized for specific architectures
- **Build-Time Selection**: Can build for specific target architectures
- **Performance Tuning**: Architecture-specific tuning parameters for algorithms

This overview captures the essential components and relationships that form the Core Architecture of rocBLAS. For details on specific implementations, refer to the related wiki pages.

---

# Page: BLAS Function Organization

# BLAS Function Organization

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



This page describes how the Basic Linear Algebra Subprograms (BLAS) functions are organized within the rocBLAS library. It covers the hierarchical structure of BLAS levels, the various function variants available in rocBLAS, and how these functions are implemented in the codebase. For information about handle and memory management, see [Handle and Memory Management](#2.2).

## BLAS Levels Hierarchy

BLAS functions are traditionally organized into three levels based on the computational complexity and the types of operations performed:

```mermaid
graph TD
    subgraph "BLAS Function Hierarchy"
        BLAS["rocBLAS BLAS Functions"]
        BLAS --> Level1["Level 1: Vector Operations"]
        BLAS --> Level2["Level 2: Matrix-Vector Operations"]
        BLAS --> Level3["Level 3: Matrix-Matrix Operations"]
        BLAS --> BLAS_EX["BLAS Extensions"]
        
        Level1 --> L1_OPS["Low Computational Intensity
                        O(n) operations on O(n) data"]
        Level2 --> L2_OPS["Medium Computational Intensity
                        O(n²) operations on O(n²) data"]
        Level3 --> L3_OPS["High Computational Intensity
                        O(n³) operations on O(n²) data"]
        BLAS_EX --> EX_OPS["Mixed Precision and
                        Additional Functionality"]
    end
```

Sources: [docs/how-to/Programmers_Guide.rst:37-63](), [docs/reference/level-1.rst:1-16](), [docs/reference/level-2.rst:1-15](), [docs/reference/level-3.rst:1-15]()

### Level 1: Vector Operations

Level 1 BLAS functions perform operations on vectors, with O(n) operations on O(n) data. They include:

| Function Type | Operations | Examples |
|---------------|------------|----------|
| Reductions | Compute scalar result from vector | DOT, ASUM, NRM2, AMAX, AMIN |
| Vector updates | Modify vector elements | AXPY, SCAL, COPY, SWAP |
| Rotations | Apply rotations to pairs of vectors | ROT, ROTG, ROTM, ROTMG |

Sources: [docs/reference/level-1.rst:11-13](), [docs/reference/data-type-support.rst:50-210]()

### Level 2: Matrix-Vector Operations

Level 2 BLAS functions perform matrix-vector operations, with O(n²) operations on O(n²) data. They include:

| Function Type | Operations | Examples |
|---------------|------------|----------|
| General matrix operations | Operations with general matrices | GEMV, GER, GERU, GERC |
| Symmetric matrix operations | Operations with symmetric matrices | SYMV, SYR, SYR2, SBMV, SPMV, SPR, SPR2 |
| Triangular matrix operations | Operations with triangular matrices | TRMV, TRSV, TBMV, TBSV, TPMV, TPSV |
| Hermitian matrix operations | Operations with hermitian matrices | HEMV, HER, HER2, HBMV, HPMV, HPR, HPR2 |

Sources: [docs/reference/level-2.rst:11-14](), [docs/reference/data-type-support.rst:211-396]()

### Level 3: Matrix-Matrix Operations

Level 3 BLAS functions perform matrix-matrix operations, with O(n³) operations on O(n²) data. They include:

| Function Type | Operations | Examples |
|---------------|------------|----------|
| General matrix operations | Operations with general matrices | GEMM |
| Symmetric matrix operations | Operations with symmetric matrices | SYMM, SYRK, SYR2K, SYRKX |
| Triangular matrix operations | Operations with triangular matrices | TRMM, TRSM, TRTRI |
| Hermitian matrix operations | Operations with hermitian matrices | HEMM, HERK, HER2K, HERKX |

Sources: [docs/reference/level-3.rst:11-14](), [docs/reference/data-type-support.rst:397-615]()

### BLAS Extensions

rocBLAS also provides extensions to the standard BLAS functionality, particularly for mixed precision operations:

- Extended precision functionality (e.g., `gemm_ex`, `axpy_ex`, `dot_ex`)
- Support for half-precision (FP16) and bfloat16 data types
- Extensions for AI and machine learning applications

Sources: [docs/how-to/Programmers_Guide.rst:59-62](), [docs/what-is-rocblas.rst:23-27]()

## Function Variants in rocBLAS

rocBLAS implements multiple variants of each BLAS function to support different usage patterns:

```mermaid
graph TD
    subgraph "Function Variants"
        BaseFunc["Base Function (e.g., gemm)"]
        
        BaseFunc --> Standard["Standard Variant
                           Single operation"]
        BaseFunc --> Batched["Batched Variant
                          Multiple same-sized operations
                          with different input/output pointers"]
        BaseFunc --> StridedBatched["Strided Batched Variant
                                 Multiple same-sized operations
                                 with fixed memory stride"]
        BaseFunc --> Extended["Extended Variant (_ex)
                           Mixed-precision support"]
    end
```

Sources: [docs/what-is-rocblas.rst:23-27](), [docs/conceptual/rocblas-design-notes.rst:682-692]()

### Standard Functions

The standard functions perform a single BLAS operation, such as `rocblas_sgemm` for a single-precision general matrix multiplication.

Example signature:
```c
rocblas_status rocblas_sgemm(rocblas_handle handle,
                            rocblas_operation transA, rocblas_operation transB,
                            rocblas_int m, rocblas_int n, rocblas_int k,
                            const float* alpha,
                            const float* A, rocblas_int lda,
                            const float* B, rocblas_int ldb,
                            const float* beta,
                            float* C, rocblas_int ldc);
```

### Batched Functions

Batched functions execute the same operation on multiple sets of data with different pointers.

Example signature:
```c
rocblas_status rocblas_sgemm_batched(rocblas_handle handle,
                                    rocblas_operation transA, rocblas_operation transB,
                                    rocblas_int m, rocblas_int n, rocblas_int k,
                                    const float* alpha,
                                    const float* const A[], rocblas_int lda,
                                    const float* const B[], rocblas_int ldb,
                                    const float* beta,
                                    float* const C[], rocblas_int ldc,
                                    rocblas_int batch_count);
```

### Strided Batched Functions

Strided batched functions execute the same operation on multiple sets of data using fixed strides for memory access.

Example signature:
```c
rocblas_status rocblas_sgemm_strided_batched(rocblas_handle handle,
                                           rocblas_operation transA, rocblas_operation transB,
                                           rocblas_int m, rocblas_int n, rocblas_int k,
                                           const float* alpha,
                                           const float* A, rocblas_int lda, rocblas_stride stride_a,
                                           const float* B, rocblas_int ldb, rocblas_stride stride_b,
                                           const float* beta,
                                           float* C, rocblas_int ldc, rocblas_stride stride_c,
                                           rocblas_int batch_count);
```

### Extended Precision Functions

Extended precision functions (with suffix `_ex`) support mixed precision computations.

Example signature:
```c
rocblas_status rocblas_gemm_ex(rocblas_handle handle,
                              rocblas_operation transA, rocblas_operation transB,
                              rocblas_int m, rocblas_int n, rocblas_int k,
                              const void* alpha,
                              const void* A, rocblas_datatype a_type, rocblas_int lda,
                              const void* B, rocblas_datatype b_type, rocblas_int ldb,
                              const void* beta,
                              const void* C, rocblas_datatype c_type, rocblas_int ldc,
                              void* D, rocblas_datatype d_type, rocblas_int ldd,
                              rocblas_datatype compute_type,
                              rocblas_gemm_algo algo, int32_t solution_index, uint32_t flags);
```

Sources: [docs/reference/level-3.rst:16-58](), [docs/conceptual/rocblas-design-notes.rst:682-692]()

## Implementation Structure

The rocBLAS library implements BLAS functions using a layered approach:

```mermaid
flowchart TD
    subgraph "rocBLAS Function Implementation Layers"
        API["Public C API Function
            (e.g., rocblas_sgemm)"]
        ImplFunc["Implementation Function
                (_impl extension)"]
        TemplateFunc["Template Function
                   (_template extension)"]
        Launcher["Kernel Launcher
                (_launcher function)"]
        Kernel["Device Kernel
              (_kernel function)"]
        
        API --> ImplFunc
        ImplFunc --> TemplateFunc
        TemplateFunc --> Launcher
        Launcher --> Kernel
        
        ArgCheck["Argument Checking"]
        Logging["Logging"]
        ImplFunc --- ArgCheck
        ImplFunc --- Logging
    end
```

Sources: [docs/how-to/Programmers_Guide.rst:37-63]()

### Source Code Organization

The rocBLAS source code is organized by BLAS level:

| Directory | Content |
|-----------|---------|
| `library/src/blas1/` | Level 1 BLAS functions |
| `library/src/blas2/` | Level 2 BLAS functions |
| `library/src/blas3/` | Level 3 BLAS functions |
| `library/src/blas_ex/` | Extensions to BLAS functions |
| `library/src/src64/` | ILP64 interfaces with 64-bit integer arguments |

Sources: [docs/how-to/Programmers_Guide.rst:37-73]()

### Implementation Pattern

Each BLAS function follows a consistent pattern in the source code:

1. C wrapper function in `.cpp` files that serves as the public API entry point
2. Implementation function with `_impl` suffix that handles argument checking and logging
3. Template function with `_template` suffix that handles the logic
4. Launcher function with `_launcher` suffix that invokes the kernel
5. Kernel function with `_kernel` suffix that runs on the device

Example for a GEMM implementation:

```
rocblas_sgemm() -> rocblas_gemm_impl() -> rocblas_gemm_template() -> rocblas_gemm_launcher() -> rocblas_gemm_kernel()
```

Sources: [docs/how-to/Programmers_Guide.rst:39-58](), [library/src/blas3/rocblas_gemm.cpp:1-26]()

## Backend Integration for High Performance

Level 3 BLAS functions, particularly GEMM, use specialized backends for high-performance implementations:

```mermaid
graph TD
    subgraph "High-Performance GEMM Implementation"
        GEMM["rocBLAS GEMM Function"]
        Dispatcher["GEMM Dispatcher"]
        
        GEMM --> Dispatcher
        
        Dispatcher --> TensilePath["Tensile Path"]
        Dispatcher --> hipBLASLtPath["hipBLASLt Path"]
        Dispatcher --> GEMVPath["GEMV Path (for small matrices)"]
        Dispatcher --> FallbackPath["Fallback Path"]
        
        TensilePath --> TensileKernels["Architecture-Specific Tensile Kernels"]
        hipBLASLtPath --> hipBLASLtKernels["hipBLASLt Kernels"]
        
        TensileKernels --> GFX9["GFX9 (Vega) Kernels"]
        TensileKernels --> MI100["MI100 Kernels"]
        TensileKernels --> MI200["MI200 Kernels"]
        TensileKernels --> RDNA3["RDNA3 Kernels"]
    end
```

The choice of backend is determined automatically based on:
- Problem size and characteristics
- GPU architecture
- Data types
- Environmental settings

Sources: [docs/conceptual/rocblas-design-notes.rst:14-39]()

## Data Type Support

rocBLAS supports a variety of data types across different BLAS levels:

- Single precision (float)
- Double precision (double)
- Half precision (rocblas_half / float16)
- BFloat16 (rocblas_bfloat16)
- Complex single precision (rocblas_float_complex)
- Complex double precision (rocblas_double_complex)
- INT8 (for specific operations like GEMM)

Different BLAS functions support different subsets of these data types. For detailed data type support information, refer to the [Data Type Support](#reference/data-type-support.rst) page.

Sources: [docs/reference/data-type-support.rst:1-18](), [docs/reference/datatypes.rst:1-54]()

## ILP64 Interface

rocBLAS provides two interfaces for integer arguments:

1. **LP64 Interface**: Default implementation where `rocblas_int` arguments are 32-bit
2. **ILP64 Interface**: Alternative interface where all integer arguments use `int64_t` (64-bit)

ILP64 functions use the same naming convention as the standard functions but with a `_64` suffix:

```c
// LP64 interface (32-bit integers)
rocblas_status rocblas_sgemm(rocblas_handle handle, ...);

// ILP64 interface (64-bit integers)
rocblas_status rocblas_sgemm_64(rocblas_handle handle, ...);
```

The ILP64 interface allows for handling larger problem sizes but has some limitations on maximum supported dimensions for certain functions.

Sources: [docs/reference/level-3.rst:13-14](), [docs/conceptual/rocblas-design-notes.rst:156-177](), [docs/how-to/Programmers_Guide.rst:64-73]()

## Function Execution Flow

When a rocBLAS function is called, it goes through several stages:

```mermaid
sequenceDiagram
    participant App as User Application
    participant CAPI as rocBLAS C API
    participant Impl as Implementation (_impl)
    participant Template as Template (_template)
    participant Launcher as Kernel Launcher
    participant GPU as Device Kernel

    App->>CAPI: Call rocBLAS function
    CAPI->>Impl: Pass arguments
    Impl->>Impl: Check arguments
    Impl->>Impl: Log function call (if enabled)
    Impl->>Template: Call template function
    Template->>Template: Allocate workspace (if needed)
    Template->>Launcher: Call kernel launcher
    Launcher->>GPU: Launch kernel on device
    
    Note over GPU: Asynchronous execution
    
    alt If pointer_mode_host and function returns scalar
        GPU-->>App: Synchronize and return result
    else Otherwise
        GPU-->>App: Asynchronous return
    end
```

Most rocBLAS functions are asynchronous, meaning they return to the host before the GPU computation completes. However, functions become synchronous when:

1. The function allocates device memory
2. The function returns a scalar result from the GPU to the CPU (when in `rocblas_pointer_mode_host`)

Sources: [docs/conceptual/rocblas-design-notes.rst:220-284]()

## Summary

rocBLAS organizes BLAS functions into three levels based on their computational characteristics, with multiple variants (standard, batched, strided batched, and extended precision) to support different usage patterns. The implementation follows a layered approach with a consistent pattern across functions, and leverages specialized backends like Tensile and hipBLASLt for high-performance matrix-matrix operations. The library supports various data types and provides both LP64 and ILP64 interfaces to accommodate different problem sizes.

---

# Page: Handle and Memory Management

# Handle and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/common/CMakeLists.txt](clients/common/CMakeLists.txt)
- [clients/gtest/set_get_matrix_gtest.cpp](clients/gtest/set_get_matrix_gtest.cpp)
- [clients/gtest/set_get_matrix_gtest.yaml](clients/gtest/set_get_matrix_gtest.yaml)
- [clients/gtest/set_get_pointer_mode_gtest.cpp](clients/gtest/set_get_pointer_mode_gtest.cpp)
- [clients/gtest/set_get_vector_gtest.cpp](clients/gtest/set_get_vector_gtest.cpp)
- [clients/gtest/set_get_vector_gtest.yaml](clients/gtest/set_get_vector_gtest.yaml)
- [clients/include/testing_set_get_matrix.hpp](clients/include/testing_set_get_matrix.hpp)
- [clients/include/testing_set_get_matrix_async.hpp](clients/include/testing_set_get_matrix_async.hpp)
- [clients/include/testing_set_get_vector.hpp](clients/include/testing_set_get_vector.hpp)
- [clients/include/testing_set_get_vector_async.hpp](clients/include/testing_set_get_vector_async.hpp)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/rocblas_auxiliary.cpp](library/src/rocblas_auxiliary.cpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



This document explains the core functionality of rocBLAS handle management and memory transfer operations. Handles serve as the primary interface for controlling rocBLAS behavior, while memory management functions facilitate data transfer between host and device memory.

## Handle Overview

The rocBLAS handle (`rocblas_handle`) is an opaque pointer to the internal `_rocblas_handle` structure that encapsulates all state needed for rocBLAS operations. It manages execution configuration (stream, pointer mode, atomics mode, math mode), device memory allocation, logging, and architecture-specific settings.

### _rocblas_handle Structure

```mermaid
classDiagram
    class _rocblas_handle {
        +hipStream_t stream
        +rocblas_pointer_mode pointer_mode
        +rocblas_atomics_mode atomics_mode
        +rocblas_math_mode math_mode
        +rocblas_layer_mode layer_mode
        +const int device
        +const int arch
        +void* device_memory
        +size_t device_memory_size
        +rocblas_device_memory_ownership device_memory_owner
        +bool stream_order_alloc
        +shared_ptr~hipblasLtHandle_t~ hipblasLtHandle
        +unique_ptr~rocblas_internal_ostream~ log_trace_os
        +unique_ptr~rocblas_internal_ostream~ log_bench_os
        +unique_ptr~rocblas_internal_ostream~ log_profile_os
        +shared_ptr~void~ data_ptr
        +_rocblas_handle()
        +~_rocblas_handle()
        +push_device_id() _rocblas_saved_device_id
        +get_stream() hipStream_t
        +is_device_memory_size_query() bool
        +device_malloc(sizes...) _device_malloc
    }
    
    class rocblas_device_memory_ownership {
        <<enumeration>>
        rocblas_managed
        user_managed
        user_owned
    }
    
    _rocblas_handle --> rocblas_device_memory_ownership
    
    class "Public C API" {
        rocblas_create_handle()
        rocblas_destroy_handle()
        rocblas_set_stream()
        rocblas_get_stream()
        rocblas_set_pointer_mode()
        rocblas_get_pointer_mode()
        rocblas_set_atomics_mode()
        rocblas_get_atomics_mode()
        rocblas_set_math_mode()
        rocblas_get_math_mode()
        rocblas_set_device_memory_size()
        rocblas_set_workspace()
        rocblas_start_device_memory_size_query()
        rocblas_stop_device_memory_size_query()
    }
    
    _rocblas_handle -- "Public C API" : exposed through
```

Sources: [library/src/include/handle.hpp:118-887](), [library/src/include/handle.hpp:69-74](), [library/src/rocblas_auxiliary.cpp:196-237](), [library/src/rocblas_auxiliary.cpp:132-192](), [library/src/rocblas_auxiliary.cpp:88-127](), [library/src/rocblas_auxiliary.cpp:47-86](), [library/src/rocblas_auxiliary.cpp:243-309]()

## Handle Creation and Destruction

Before performing any rocBLAS operations, you must create a handle using `rocblas_create_handle()`. When you're done, you should destroy it with `rocblas_destroy_handle()` to free associated resources.

```c
rocblas_handle handle;
rocblas_status status = rocblas_create_handle(&handle);
if (status != rocblas_status_success) {
    // Handle error
}

// Use handle for rocBLAS operations

status = rocblas_destroy_handle(handle);
if (status != rocblas_status_success) {
    // Handle error
}
```

Sources: [library/src/rocblas_auxiliary.cpp:196-237]()

### Handle Lifecycle

The handle is initialized with the active device ID and architecture at creation time. The constructor `_rocblas_handle::_rocblas_handle()` initializes device memory based on environment variables or defaults, sets up logging, and optionally creates a hipBLASLt handle. The destructor `_rocblas_handle::~_rocblas_handle()` releases device memory (unless user-owned) and cleans up hipBLASLt resources.

```mermaid
flowchart TD
    start["Application Start"] --> create["rocblas_create_handle(&handle)"]
    create --> constructor["_rocblas_handle::_rocblas_handle()"]
    constructor --> getDevice["getActiveDevice()"]
    constructor --> getArch["getActiveArch(deviceId)"]
    constructor --> initMem["Initialize device_memory\nBased on ROCBLAS_DEVICE_MEMORY_SIZE\nor default size"]
    constructor --> initLog["init_logging()"]
    constructor --> initHipBLASLt["Create hipblasLtHandle\nif BUILD_WITH_HIPBLASLT"]
    
    initHipBLASLt --> configure["Configure Handle\n- Set stream\n- Set pointer mode\n- Set atomics mode\n- Set math mode\n- Set device memory"]
    configure --> use["Use Handle for BLAS Operations"]
    
    use --> destroy["rocblas_destroy_handle(handle)"]
    destroy --> destructor["_rocblas_handle::~_rocblas_handle()"]
    destructor --> checkInUse{"device_memory_in_use?"}
    checkInUse -->|Yes| abort["rocblas_abort()"]
    checkInUse -->|No| freeMemCheck{"device_memory_owner\n!= user_owned?"}
    freeMemCheck -->|Yes| freeMem["hipFree() or hipFreeAsync()"]
    freeMemCheck -->|No| skipFree["Skip memory free"]
    freeMem --> destroyHipBLASLt["Destroy hipblasLtHandle"]
    skipFree --> destroyHipBLASLt
    destroyHipBLASLt --> end["Application End"]
    
    %% Error handling branches
    create -->|"status != rocblas_status_success"| handle_error["Handle Error"]
    configure -->|"status != rocblas_status_success"| handle_error
    use -->|"status != rocblas_status_success"| handle_error
    destroy -->|"status != rocblas_status_success"| handle_error
    handle_error --> cleanup["Cleanup Resources"]
    cleanup --> end
```

Sources: [library/src/include/handle.hpp:215-216](), [library/src/handle.cpp:163-281](), [library/src/handle.cpp:286-369](), [library/src/rocblas_auxiliary.cpp:196-237]()

## Handle Configuration Options

### Stream Management

The `rocblas_set_stream()` function assigns a HIP stream to the handle. The stream is validated by checking if it's in capture mode using `hipStreamIsCapturing()` and querying its status with `hipStreamQuery()` (unless in capture mode). All subsequent operations on the handle use this stream. The default stream is 0 (NULL stream).

```c
// Create a custom stream
hipStream_t stream;
hipStreamCreate(&stream);

// Associate the stream with the handle
status = rocblas_set_stream(handle, stream);
if (status != rocblas_status_success) {
    // Handle error
}

// Later, retrieve the stream if needed
hipStream_t current_stream;
status = rocblas_get_stream(handle, &current_stream);
```

The `is_stream_in_capture_mode()` method checks if the handle's stream is in HIP graph capture mode, which affects certain operations like batched hipBLASLt dispatch.

Sources: [library/src/rocblas_auxiliary.cpp:244-286](), [library/src/rocblas_auxiliary.cpp:292-309](), [library/src/include/handle.hpp:482-505]()

### Pointer Mode

The `pointer_mode` member of `_rocblas_handle` determines whether scalar parameters (like alpha and beta in BLAS operations) are located in host or device memory. The default is `rocblas_pointer_mode_host`. The `push_pointer_mode()` method temporarily changes the pointer mode and automatically restores it on destruction using RAII.

```c
// Set pointer mode to device (scalars are in device memory)
status = rocblas_set_pointer_mode(handle, rocblas_pointer_mode_device);

// Or set pointer mode to host (scalars are in host memory, the default)
status = rocblas_set_pointer_mode(handle, rocblas_pointer_mode_host);

// Get current pointer mode
rocblas_pointer_mode mode;
status = rocblas_get_pointer_mode(handle, &mode);
```

Sources: [library/src/rocblas_auxiliary.cpp:48-64](), [library/src/rocblas_auxiliary.cpp:69-86](), [library/src/include/handle.hpp:361](), [library/src/include/handle.hpp:462-465]()

### Atomics Mode

The `atomics_mode` member controls whether atomic operations are allowed in kernels, which affects determinism. The default is `rocblas_atomics_not_allowed`. This mode is passed to Tensile through the `setDeterministicMode()` method during problem construction. The mode can be set via the `ROCBLAS_DEFAULT_ATOMICS_MODE` environment variable during handle construction.

```c
// Set atomics mode
status = rocblas_set_atomics_mode(handle, rocblas_atomics_allowed);
// or
status = rocblas_set_atomics_mode(handle, rocblas_atomics_not_allowed);

// Get current atomics mode
rocblas_atomics_mode mode;
status = rocblas_get_atomics_mode(handle, &mode);
```

Sources: [library/src/rocblas_auxiliary.cpp:91-107](), [library/src/rocblas_auxiliary.cpp:112-127](), [library/src/handle.cpp:183-188](), [library/src/include/handle.hpp:367](), [library/src/tensile_host.cpp:459-460]()

### Math Mode

The `math_mode` member allows control over mathematical operation precision, particularly for float32 operations using the XF32 XDL math operation mode. The mode is validated by checking if Tensile supports it using `rocblas_internal_tensile_supports_xdl_math_op()`. When set to `rocblas_xf32_xdl_math_op`, it enables the XFloat32 data type in Tensile via `setF32XdlMathOp()`.

```c
// Set math mode
status = rocblas_set_math_mode(handle, rocblas_default_math);
// or
status = rocblas_set_math_mode(handle, rocblas_xf32_xdl_math_op);

// Get current math mode
rocblas_math_mode mode;
status = rocblas_get_math_mode(handle, &mode);
```

Sources: [library/src/rocblas_auxiliary.cpp:132-147](), [library/src/rocblas_auxiliary.cpp:152-192](), [library/src/include/handle.hpp:376](), [library/src/tensile_host.cpp:474-475]()

## Device Memory Management

rocBLAS provides sophisticated device memory management with multiple modes and query mechanisms to optimize memory usage. The handle manages a device memory buffer that can be allocated and controlled in several ways.

### Device Memory Ownership Modes

```mermaid
graph TD
    subgraph "Device Memory Ownership Modes"
        rocblas_managed["rocblas_managed<br/>rocBLAS allocates and manages<br/>Can reallocate on demand"]
        user_managed["user_managed<br/>User pre-allocates via<br/>rocblas_set_device_memory_size()"]
        user_owned["user_owned<br/>User provides external workspace via<br/>rocblas_set_workspace()"]
    end
    
    subgraph "Allocation Mechanisms"
        hipMalloc["hipMalloc()<br/>Standard synchronous allocation"]
        hipMallocAsync["hipMallocAsync()<br/>Stream-ordered allocation<br/>Requires HIP 5.3+"]
    end
    
    subgraph "Configuration"
        env_var["ROCBLAS_DEVICE_MEMORY_SIZE<br/>environment variable"]
        default_size["DEFAULT_DEVICE_MEMORY_SIZE<br/>32MB or 128MB based on arch"]
    end
    
    env_var -->|"If set and non-zero"| user_managed
    env_var -->|"If not set or zero"| rocblas_managed
    default_size --> rocblas_managed
    
    rocblas_managed -->|"stream_order_alloc=false"| hipMalloc
    rocblas_managed -->|"stream_order_alloc=true"| hipMallocAsync
    user_managed -->|"stream_order_alloc=false"| hipMalloc
    user_managed -->|"stream_order_alloc=true"| hipMallocAsync
    user_owned -.->|"No allocation"| external["External memory provided"]
```

Sources: [library/src/include/handle.hpp:69-74](), [library/src/handle.cpp:163-242](), [library/src/handle.cpp:540-590](), [library/src/handle.cpp:595-624](), [library/src/include/handle.hpp:343-354](), [library/src/include/handle.hpp:509-511]()

### Device Memory Query Mechanism

rocBLAS provides APIs to determine the optimal device memory size needed for operations before allocating memory. This is particularly useful for managing limited GPU memory.

```mermaid
sequenceDiagram
    participant App as Application
    participant Handle as rocblas_handle
    participant Query as Memory Query State
    
    App->>Handle: rocblas_start_device_memory_size_query(handle)
    Handle->>Query: device_memory_size_query = true
    Handle->>Query: device_memory_query_size = 0
    
    App->>Handle: Call BLAS operation (e.g., gemm)
    Handle->>Query: set_optimal_device_memory_size(size)
    Query->>Query: device_memory_query_size = max(current, size)
    Handle-->>App: Return success (no actual computation)
    
    App->>Handle: Call another BLAS operation
    Handle->>Query: set_optimal_device_memory_size(size)
    Query->>Query: Update max if larger
    Handle-->>App: Return success
    
    App->>Handle: rocblas_stop_device_memory_size_query(handle, &size)
    Query-->>App: size = device_memory_query_size
    Handle->>Query: device_memory_size_query = false
    
    App->>Handle: rocblas_set_device_memory_size(handle, size)
    Handle->>Handle: Allocate optimal memory
```

Sources: [library/src/handle.cpp:448-462](), [library/src/handle.cpp:467-483](), [library/src/include/handle.hpp:416-419](), [library/src/include/handle.hpp:438-459](), [clients/samples/example_solver_rocblas.cpp:36-55]()

### Device Memory Allocation APIs

```c
// Query mode: determine optimal size
size_t optimal_size;
rocblas_start_device_memory_size_query(handle);
// ... call BLAS operations that will query memory needs ...
rocblas_stop_device_memory_size_query(handle, &optimal_size);

// Pre-allocate device memory (user_managed mode)
rocblas_set_device_memory_size(handle, optimal_size);

// Or provide external workspace (user_owned mode)
void* workspace;
hipMalloc(&workspace, workspace_size);
rocblas_set_workspace(handle, workspace, workspace_size);

// Check memory management mode
if (rocblas_is_managing_device_memory(handle)) {
    // rocBLAS is managing memory (rocblas_managed)
}
if (rocblas_is_user_managing_device_memory(handle)) {
    // User allocated via set_device_memory_size (user_managed)
}
```

Sources: [library/src/handle.cpp:448-483](), [library/src/handle.cpp:488-501](), [library/src/handle.cpp:540-590](), [library/src/handle.cpp:595-624](), [library/src/handle.cpp:629-646]()

### Internal Device Memory Allocator (_device_malloc)

The `_device_malloc` class provides RAII-based temporary allocation from the handle's device memory pool. It uses a LIFO (Last-In-First-Out) allocation strategy when `ROCBLAS_REALLOC_ON_DEMAND` is enabled.

```mermaid
graph TD
    subgraph "_device_malloc Lifecycle"
        construct["_device_malloc(handle, sizes...)"]
        allocate["allocate_pointers()"]
        compute_offsets["Compute offsets with<br/>roundup_device_memory_size()"]
        check_space{"Space available?"}
        use_memory["Use allocated memory"]
        destruct["~_device_malloc()"]
        restore["Restore device_memory_in_use"]
    end
    
    construct --> allocate
    allocate --> compute_offsets
    compute_offsets --> check_space
    check_space -->|"stream_order_alloc"| hipMallocAsync_call["hipMallocAsync()"]
    check_space -->|"!stream_order_alloc"| check_realloc{"ROCBLAS_REALLOC_ON_DEMAND<br/>& not enough space?"}
    check_realloc -->|"Yes"| device_allocator["device_allocator()<br/>Reallocate if needed"]
    check_realloc -->|"No"| check_available{"size <= available?"}
    device_allocator --> check_available
    check_available -->|"Yes"| increment["device_memory_in_use += size"]
    check_available -->|"No"| fail["success = false"]
    hipMallocAsync_call --> increment
    increment --> use_memory
    use_memory --> destruct
    fail --> destruct
    destruct --> restore
```

Sources: [library/src/include/handle.hpp:550-700](), [library/src/handle.cpp:374-408](), [library/src/handle.cpp:701-823]()

## Memory Transfer Operations

rocBLAS provides functions to transfer data between host and device memory. These operations are essential for preparing input data and retrieving results. All transfer functions perform argument validation and support both contiguous and strided data layouts.

### Memory Transfer Functions Architecture

```mermaid
flowchart TD
    subgraph "Vector Transfer API"
        set_vector["rocblas_set_vector()<br/>rocblas_set_vector_64()"]
        get_vector["rocblas_get_vector()<br/>rocblas_get_vector_64()"]
        set_vector_async["rocblas_set_vector_async()<br/>rocblas_set_vector_async_64()"]
        get_vector_async["rocblas_get_vector_async()<br/>rocblas_get_vector_async_64()"]
    end
    
    subgraph "Matrix Transfer API"
        set_matrix["rocblas_set_matrix()<br/>rocblas_set_matrix_64()"]
        get_matrix["rocblas_get_matrix()<br/>rocblas_get_matrix_64()"]
        set_matrix_async["rocblas_set_matrix_async()<br/>rocblas_set_matrix_async_64()"]
        get_matrix_async["rocblas_get_matrix_async()<br/>rocblas_get_matrix_async_64()"]
    end
    
    subgraph "HIP Memory Operations"
        hipMemcpy_sync["hipMemcpy()<br/>Synchronous transfer"]
        hipMemcpy2D["hipMemcpy2D()<br/>2D strided transfer"]
        hipMemcpyAsync["hipMemcpyAsync()<br/>Async on stream"]
        hipMemcpy2DAsync["hipMemcpy2DAsync()<br/>2D async on stream"]
    end
    
    set_vector --> hipMemcpy_sync
    set_vector --> hipMemcpy2D
    get_vector --> hipMemcpy_sync
    get_vector --> hipMemcpy2D
    set_vector_async --> hipMemcpyAsync
    set_vector_async --> hipMemcpy2DAsync
    get_vector_async --> hipMemcpyAsync
    get_vector_async --> hipMemcpy2DAsync
    
    set_matrix --> hipMemcpy_sync
    set_matrix --> hipMemcpy2D
    get_matrix --> hipMemcpy_sync
    get_matrix --> hipMemcpy2D
    set_matrix_async --> hipMemcpyAsync
    set_matrix_async --> hipMemcpy2DAsync
    get_matrix_async --> hipMemcpyAsync
    get_matrix_async --> hipMemcpy2DAsync
```

Sources: [library/src/rocblas_auxiliary.cpp:316-408](), [library/src/rocblas_auxiliary.cpp:414-522](), [library/src/rocblas_auxiliary.cpp:558-668]()

### Vector Memory Operations

Vector memory operations transfer 1D arrays between host and device. They support non-unit strides via `incx` and `incy`. When both strides are 1, `hipMemcpy()` is used; otherwise, `hipMemcpy2D()` treats the data as a 2D array with height=1 to handle non-contiguous layouts.

```c
// Copy vector from host to device
rocblas_status rocblas_set_vector(
    rocblas_int n,        // Number of elements
    rocblas_int elem_size, // Size of each element in bytes
    const void* x,        // Host source
    rocblas_int incx,     // Stride between elements in host source
    void* y,              // Device destination
    rocblas_int incy      // Stride between elements in device destination
);

// Copy vector from device to host
rocblas_status rocblas_get_vector(
    rocblas_int n,        
    rocblas_int elem_size,
    const void* x,        // Device source
    rocblas_int incx,     
    void* y,              // Host destination
    rocblas_int incy      
);
```

Example usage:

```c
float host_x[100];
float* device_x;
hipMalloc(&device_x, 100 * sizeof(float));

// Fill host_x with data...

// Transfer from host to device
rocblas_set_vector(100, sizeof(float), host_x, 1, device_x, 1);

// Perform computation with device_x...

// Transfer result back to host
rocblas_get_vector(100, sizeof(float), device_x, 1, host_x, 1);
```

Sources: [library/src/rocblas_auxiliary.cpp:316-359](), [library/src/rocblas_auxiliary.cpp:365-408](), [clients/include/testing_set_get_vector.hpp:28-142]()

### Matrix Memory Operations

Matrix memory operations transfer 2D arrays between host and device using column-major layout. They support different leading dimensions for source and destination via `lda` and `ldb`. When leading dimensions equal the number of rows (contiguous), `hipMemcpy()` is used; otherwise, `hipMemcpy2D()` handles the strided layout.

```c
// Copy matrix from host to device
rocblas_status rocblas_set_matrix(
    rocblas_int rows,     // Number of rows
    rocblas_int cols,     // Number of columns
    rocblas_int elem_size, // Size of each element in bytes
    const void* a,        // Host source
    rocblas_int lda,      // Leading dimension of source
    void* b,              // Device destination
    rocblas_int ldb       // Leading dimension of destination
);

// Copy matrix from device to host
rocblas_status rocblas_get_matrix(
    rocblas_int rows,
    rocblas_int cols,
    rocblas_int elem_size,
    const void* a,        // Device source
    rocblas_int lda,
    void* b,              // Host destination
    rocblas_int ldb
);
```

Example usage:

```c
float host_a[500 * 500];
float* device_a;
hipMalloc(&device_a, 500 * 500 * sizeof(float));

// Fill host_a with data...

// Transfer from host to device
rocblas_set_matrix(500, 500, sizeof(float), host_a, 500, device_a, 500);

// Perform computation with device_a...

// Transfer result back to host
rocblas_get_matrix(500, 500, sizeof(float), device_a, 500, host_a, 500);
```

Sources: [library/src/rocblas_auxiliary.cpp:558-609](), [library/src/rocblas_auxiliary.cpp:617-668](), [clients/include/testing_set_get_matrix.hpp:28-158]()

## Asynchronous Memory Operations

Asynchronous versions use `hipMemcpyAsync()` and `hipMemcpy2DAsync()` to perform non-blocking transfers on the specified stream. These operations return immediately, allowing overlap of data transfer with computation. Host memory should ideally be pinned (allocated with `hipHostMalloc()`) for optimal async transfer performance.

### Asynchronous Vector Operations

```c
rocblas_status rocblas_set_vector_async(
    rocblas_int n,
    rocblas_int elem_size,
    const void* x,
    rocblas_int incx,
    void* y,
    rocblas_int incy,
    hipStream_t stream    // Stream for asynchronous execution
);

rocblas_status rocblas_get_vector_async(
    rocblas_int n,
    rocblas_int elem_size,
    const void* x,
    rocblas_int incx,
    void* y,
    rocblas_int incy,
    hipStream_t stream
);
```

### Asynchronous Matrix Operations

```c
rocblas_status rocblas_set_matrix_async(
    rocblas_int rows,
    rocblas_int cols,
    rocblas_int elem_size,
    const void* a,
    rocblas_int lda,
    void* b,
    rocblas_int ldb,
    hipStream_t stream    // Stream for asynchronous execution
);

rocblas_status rocblas_get_matrix_async(
    rocblas_int rows,
    rocblas_int cols,
    rocblas_int elem_size,
    const void* a,
    rocblas_int lda,
    void* b,
    rocblas_int ldb,
    hipStream_t stream
);
```

Example of asynchronous memory operations with a custom stream:

```c
hipStream_t stream;
hipStreamCreate(&stream);

// Set the stream on the handle
rocblas_set_stream(handle, stream);

// Perform asynchronous transfers
rocblas_set_vector_async(100, sizeof(float), host_x, 1, device_x, 1, stream);

// Launch kernel on the same stream
// ...

// Asynchronous transfer of results
rocblas_get_vector_async(100, sizeof(float), device_x, 1, host_x, 1, stream);

// Need to synchronize before using host_x
hipStreamSynchronize(stream);
```

Sources: [library/src/rocblas_auxiliary.cpp:414-465](), [library/src/rocblas_auxiliary.cpp:471-522](), [clients/include/testing_set_get_vector_async.hpp:28-158](), [clients/include/testing_set_get_matrix_async.hpp:28-175]()

## Integration with BLAS Operations

The typical workflow for using rocBLAS involves:

1. Creating and configuring a handle
2. Allocating device memory
3. Transferring data to the device
4. Executing BLAS operations
5. Retrieving results
6. Cleaning up resources

```mermaid
sequenceDiagram
    participant App as Application
    participant Handle as rocBLAS Handle
    participant Memory as Memory Operations
    participant Compute as BLAS Operations
    
    App->>Handle: rocblas_create_handle()
    App->>Handle: Configure (stream, pointer_mode, etc.)
    App->>App: Allocate device memory
    App->>Memory: rocblas_set_vector/matrix()
    App->>Compute: BLAS operation (using handle)
    App->>Memory: rocblas_get_vector/matrix()
    App->>App: Free device memory
    App->>Handle: rocblas_destroy_handle()
```

Complete example workflow:

```c
// Create handle
rocblas_handle handle;
rocblas_create_handle(&handle);

// Configure handle
rocblas_set_pointer_mode(handle, rocblas_pointer_mode_host);

// Allocate host and device memory
float host_x[100], host_y[100];
float alpha = 2.0f;

float *device_x, *device_y;
hipMalloc(&device_x, 100 * sizeof(float));
hipMalloc(&device_y, 100 * sizeof(float));

// Initialize host_x and host_y with data...

// Transfer data to device
rocblas_set_vector(100, sizeof(float), host_x, 1, device_x, 1);
rocblas_set_vector(100, sizeof(float), host_y, 1, device_y, 1);

// Perform BLAS operation
rocblas_saxpy(handle, 100, &alpha, device_x, 1, device_y, 1);

// Transfer results back to host
rocblas_get_vector(100, sizeof(float), device_y, 1, host_y, 1);

// Cleanup
hipFree(device_x);
hipFree(device_y);
rocblas_destroy_handle(handle);
```

Sources: [clients/benchmarks/client.cpp:32-40]()

## Error Handling

All rocBLAS functions return a `rocblas_status` code that should be checked for errors:

| Status Code | Description |
|-------------|-------------|
| `rocblas_status_success` | Operation completed successfully |
| `rocblas_status_invalid_handle` | Handle is null or not initialized |
| `rocblas_status_not_implemented` | Function is not implemented |
| `rocblas_status_invalid_pointer` | Pointer argument is null |
| `rocblas_status_invalid_size` | Size argument has invalid value |
| `rocblas_status_memory_error` | Failed to allocate memory |
| `rocblas_status_internal_error` | Internal operation failed |

Example error handling:

```c
rocblas_status status = rocblas_set_vector(n, sizeof(float), host_x, 1, device_x, 1);
if (status != rocblas_status_success) {
    const char* error_msg;
    switch (status) {
        case rocblas_status_invalid_handle:
            error_msg = "Invalid handle";
            break;
        case rocblas_status_invalid_pointer:
            error_msg = "Invalid pointer";
            break;
        case rocblas_status_invalid_size:
            error_msg = "Invalid size";
            break;
        // Handle other error cases
        default:
            error_msg = "Unknown error";
    }
    fprintf(stderr, "rocBLAS error: %s\n", error_msg);
    // Handle error, potentially clean up and exit
}
```

Sources: [library/src/rocblas_auxiliary.cpp:60-64](), [library/src/rocblas_auxiliary.cpp:83-86](), [library/src/rocblas_auxiliary.cpp:125-127](), [library/src/rocblas_auxiliary.cpp:190-192](), [library/src/rocblas_auxiliary.cpp:213-215](), [library/src/rocblas_auxiliary.cpp:235-237](), [library/src/rocblas_auxiliary.cpp:306-309]()

## 64-bit API Support

All memory transfer functions have 64-bit variants suffixed with `_64` that accept `int64_t` parameters for sizes and strides. The 32-bit variants internally call the 64-bit implementations. This supports arrays and matrices exceeding 2^31 elements.

```c
rocblas_status rocblas_set_vector_64(
    int64_t n, 
    int64_t elem_size,
    const void* x, 
    int64_t incx,
    void* y, 
    int64_t incy
);

rocblas_status rocblas_get_vector_64(
    int64_t n, 
    int64_t elem_size,
    const void* x, 
    int64_t incx,
    void* y, 
    int64_t incy
);

rocblas_status rocblas_set_matrix_64(
    int64_t rows,
    int64_t cols,
    int64_t elem_size,
    const void* a,
    int64_t lda,
    void* b,
    int64_t ldb
);

rocblas_status rocblas_get_matrix_64(/* similar signature */);
```

Example with large matrix (over 2 billion elements):

```c
int64_t rows = 2147483649LL;  // > INT32_MAX
int64_t cols = 1;
float* large_host_matrix;
float* large_device_matrix;

// Allocate memory...

rocblas_set_matrix_64(rows, cols, sizeof(float), 
                     large_host_matrix, rows, 
                     large_device_matrix, rows);
```

Sources: [library/src/rocblas_auxiliary.cpp:316-359](), [library/src/rocblas_auxiliary.cpp:365-408](), [library/src/rocblas_auxiliary.cpp:558-609](), [clients/gtest/set_get_vector_gtest.yaml:93-106](), [clients/gtest/set_get_matrix_gtest.yaml:113-123]()

## Best Practices

1. **Handle Reuse**: Create handles once and reuse them for multiple operations to avoid overhead.

2. **Stream Management**: 
   - Use a single stream for related operations to ensure proper execution order
   - Consider creating multiple handles with different streams for independent operation pipelines

3. **Memory Transfer Optimization**:
   - Use asynchronous versions of memory functions when possible
   - Batch memory operations to reduce API call overhead
   - Consider using pinned (page-locked) host memory for faster transfer

4. **Error Checking**:
   - Always check return status codes
   - Implement proper cleanup in error handling paths

5. **Memory Management**:
   - Reuse allocated device memory when possible to avoid allocation overhead
   - Free all device memory and destroy all handles to prevent memory leaks

Sources: [clients/benchmarks/client.cpp:32-40](), [clients/gtest/set_get_matrix_gtest.cpp:31-99](), [clients/gtest/set_get_vector_gtest.cpp:31-99]()

---

# Page: Tensile and hipBLASLt Integration

# Tensile and hipBLASLt Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/cmake/client-build-options.cmake](clients/cmake/client-build-options.cmake)
- [clients/common/gtest_helpers.cpp](clients/common/gtest_helpers.cpp)
- [clients/gtest/get_solutions_gtest.yaml](clients/gtest/get_solutions_gtest.yaml)
- [clients/gtest/multiheaded_gtest.cpp](clients/gtest/multiheaded_gtest.cpp)
- [clients/gtest/rocblas_gtest_main.cpp](clients/gtest/rocblas_gtest_main.cpp)
- [clients/gtest/rocblas_test.cpp](clients/gtest/rocblas_test.cpp)
- [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp)
- [clients/include/gtest_helpers.hpp](clients/include/gtest_helpers.hpp)
- [clients/include/rocblas_test.hpp](clients/include/rocblas_test.hpp)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_ex_kernels.cpp](library/src/blas_ex/rocblas_gemm_ex_kernels.cpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/hipblaslt_host.cpp](library/src/hipblaslt_host.cpp)
- [library/src/include/definitions.hpp](library/src/include/definitions.hpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/hipblaslt_host.hpp](library/src/include/hipblaslt_host.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



This document describes how rocBLAS integrates and leverages two key optimization backends - Tensile and hipBLASLt - to deliver high-performance GEMM operations. It covers the architecture, selection logic, and mechanisms for how rocBLAS chooses between these backends based on hardware, problem characteristics, and user preferences.

## 1. Integration Architecture

rocBLAS provides optimized BLAS operations on AMD GPUs by integrating specialized backend libraries, particularly for GEMM operations (General Matrix Multiplication). Both Tensile and hipBLASLt serve as optimization backends that provide architecture-specific implementations of matrix multiplication kernels.

```mermaid
flowchart TB
    subgraph "rocBLAS"
        API["rocBLAS API Layer"]
        Dispatcher["Backend Dispatcher"]
        TensileInterface["Tensile Interface<br>(tensile_host.cpp)"]
        hipBLASLtInterface["hipBLASLt Interface<br>(hipblaslt_host.cpp)"]
        FallbackImpl["Fallback Implementation"]
        
        API --> Dispatcher
        Dispatcher --> TensileInterface
        Dispatcher --> hipBLASLtInterface
        Dispatcher --> FallbackImpl
    end
    
    subgraph "External Optimization Backends"
        Tensile["Tensile Library"]
        hipBLASLt["hipBLASLt Library"]
    end
    
    TensileInterface --> Tensile
    hipBLASLtInterface --> hipBLASLt
```

Sources: [library/src/tensile_host.cpp:23-31](), [library/src/hipblaslt_host.cpp:23-32]()

### Key Components

1. **RocblasContractionProblem**: Core abstraction used to represent GEMM operations across both backends
2. **TensileHost**: Class that manages the interface with Tensile library
3. **Handle Integration**: rocBLAS handle contains methods to determine which backend to use
4. **Backend Selection Logic**: Logic to choose between Tensile, hipBLASLt, or fallback implementations

## 2. Backend Selection Logic

rocBLAS dynamically selects the appropriate backend based on multiple factors:

```mermaid
flowchart TD
    Start["GEMM Operation"] --> ArchCheck["Check Architecture Support"]
    ArchCheck -- "gfx12xx (CDNA3/RDNA3)" --> HipBLASLtEnvVar["Check ROCBLAS_USE_HIPBLASLT<br>Environment Variable"]
    ArchCheck -- "Other Architecture" --> TensileDefault["Default to Tensile"]
    
    HipBLASLtEnvVar -- "Set to 1" --> HipBLASLtPath["Use hipBLASLt"]
    HipBLASLtEnvVar -- "Set to 0" --> TensilePath["Use Tensile"]
    HipBLASLtEnvVar -- "Not Set" --> ArchDefault["Use Architecture Default<br>(hipBLASLt for gfx12xx)"]
    
    ArchDefault --> BatchedCheck["Is Batched Operation?"]
    BatchedCheck -- "Yes" --> StreamCheck["Is Stream in Capture Mode?"]
    BatchedCheck -- "No" --> HipBLASLtPath
    
    StreamCheck -- "Yes" --> TensilePath
    StreamCheck -- "No" --> HipBLASLtPath
    
    TensilePath --> SolutionIndex["Apply Solution Index<br>Selection Logic"]
    HipBLASLtPath --> HipBLASLtSolution["Apply hipBLASLt<br>Solution Selection"]
    
    SolutionIndex --> Execute["Execute GEMM Operation"]
    HipBLASLtSolution --> Execute
```

Sources: [library/src/include/handle.hpp:298-341](), [library/src/handle.cpp:248-268]()

The selection process relies on:

1. **GPU Architecture Detection**: Automatically identifies the GPU architecture to make informed decisions
   - hipBLASLt is the default for gfx1200/gfx1201 architectures
   - Tensile is used for other architectures

2. **Environment Variable Control**: `ROCBLAS_USE_HIPBLASLT` environment variable can override the default selection:
   - `1`: Use hipBLASLt when possible
   - `0`: Use Tensile even on architectures where hipBLASLt would be the default
   - Not set: Use architecture-based defaults

3. **Batched Operation Constraints**: hipBLASLt is disabled for batched operations when in stream capture mode

## 3. Tensile Integration Details

Tensile provides architecture-specific optimized GEMM kernels that are loaded dynamically based on the detected GPU architecture.

```mermaid
flowchart TD
    subgraph "Tensile Integration"
        ContractionProblem["RocblasContractionProblem"]
        Constructor["ConstructTensileProblem()"]
        TypedInputs["GetTensileInputs()"]
        TensileExecution["runContractionProblem()"]
        
        ContractionProblem --> Constructor
        Constructor --> TensileProblem["Tensile::ContractionProblem"]
        ContractionProblem --> TypedInputs
        TypedInputs --> TensileInputs["Tensile::TypedContractionInputs"]
        
        TensileProblem --> TensileExecution
        TensileInputs --> TensileExecution
        
        TensileExecution --> TensileLibrary["Tensile Solution Library"]
        TensileLibrary --> CodeObjects["Architecture-specific<br>Code Objects"]
    end
```

Sources: [library/src/tensile_host.cpp:307-512](), [library/src/tensile_host.cpp:567-568]()

### Key Tensile Integration Features:

1. **Dynamic Library Loading**: Tensile loads optimized kernels based on the detected GPU architecture

2. **Type Mapping**: rocBLAS maps its data types to Tensile-compatible types:
   ```
   rocblas_half -> Tensile::Half
   rocblas_bfloat16 -> Tensile::BFloat16
   rocblas_float_complex -> std::complex<float>
   rocblas_double_complex -> std::complex<double>
   ```

3. **Architecture Detection**:
   - Identifies GPU architecture (gfx803, gfx900, gfx906, gfx908, gfx90a, etc.)
   - Loads appropriate code objects based on architecture

4. **Problem Construction**: Maps rocBLAS parameters to Tensile-specific problem representation:
   - Matrix dimensions and strides
   - Transpose operations
   - Alpha/beta handling
   - Batch information
   - Workspace allocation

## 4. hipBLASLt Integration Details

hipBLASLt is a lightweight GEMM-focused library optimized for the latest AMD GPU architectures, especially CDNA3 and RDNA3.

```mermaid
flowchart TD
    subgraph "hipBLASLt Integration"
        ContractionProblem["RocblasContractionProblem"]
        GemmConstructor["ConstructHipBlasLTGemm()"]
        GroupedConstructor["ConstructHipBlasLTGroupedGemm()"]
        Initialization["hipBlasLTInit()"]
        Execution["gemm.run()"]
        
        ContractionProblem --> BatchCheck["Is Batched?"]
        BatchCheck -- "No" --> GemmConstructor
        BatchCheck -- "Yes" --> GroupedConstructor
        
        GemmConstructor --> GemmObj["hipblaslt_ext::Gemm"]
        GroupedConstructor --> GroupedGemmObj["hipblaslt_ext::GroupedGemm"]
        
        GemmObj --> Initialization
        GroupedGemmObj --> Initialization
        
        Initialization --> HeuristicResults["hipblasLtMatmulHeuristicResult_t"]
        HeuristicResults --> Execution
        
        Execution --> HipBLASLtKernels["hipBLASLt Optimized Kernels"]
    end
```

Sources: [library/src/hipblaslt_host.cpp:127-175](), [library/src/hipblaslt_host.cpp:180-300](), [library/src/hipblaslt_host.cpp:305-428]()

### Key hipBLASLt Integration Features:

1. **Architecture Detection**: Automatically identifies if the current GPU is supported by hipBLASLt
   - Primary support for gfx1200/gfx1201 architectures (CDNA3)
   - Controlled via `isDefaultHipBLASLtArch()` method

2. **Type Mapping**: rocBLAS maps its data types to hipBLASLt-compatible types:
   ```
   rocblas_half -> HIP_R_16F
   rocblas_bfloat16 -> HIP_R_16BF
   rocblas_float_complex -> HIP_C_32F
   rocblas_double_complex -> HIP_C_64F
   ```

3. **Handle Management**: The rocBLAS handle contains a hipBLASLt handle created during initialization

4. **Solution Selection**:
   - Uses heuristics to find optimal implementation
   - Supports solution indices for explicit selection
   - Manages workspace allocation

## 5. Solution Management

Both backends support the concept of "solutions" - specific implementations optimized for different problem characteristics.

```mermaid
flowchart TD
    subgraph "Solution Management"
        direction LR
        APIs["Solution Query APIs"]
        GetSolutions["rocblas_gemm_ex_get_solutions()"]
        GetSolutionsByType["rocblas_gemm_ex_get_solutions_by_type()"]
        SolutionSelection["Solution Selection Logic"]
        
        APIs --> GetSolutions
        APIs --> GetSolutionsByType
        
        GetSolutions --> SolutionIndex["Solution Indices"]
        GetSolutionsByType --> TypeBasedSolutions["Type-Compatible Solutions"]
        
        SolutionIndex --> SolutionSelection
        TypeBasedSolutions --> SolutionSelection
        
        SolutionSelection --> TensileBackend["Tensile Backend"]
        SolutionSelection --> HipBLASLtBackend["hipBLASLt Backend"]
    end
```

Sources: [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp:119-185](), [library/src/include/tensile_host.hpp:286-299]()

### Solution Selection Features:

1. **Solution Indices**:
   - Default solution: `0` or `-1`
   - Tensile solutions: negative values (< -10)
   - hipBLASLt solutions: positive values (> 0)

2. **Solution Query APIs**:
   - `rocblas_gemm_ex_get_solutions`: Get valid solutions for a specific problem
   - `rocblas_gemm_ex_get_solutions_by_type`: Get valid solutions for specific data types

3. **Performance Metrics**:
   - Can be set using `rocblas_set_performance_metric`
   - Affects solution selection criteria (CU efficiency vs device efficiency)

## 6. Configuration Options

Several environment variables and handle properties control the behavior of Tensile and hipBLASLt integration:

| Configuration | Type | Description |
|---------------|------|-------------|
| `ROCBLAS_USE_HIPBLASLT` | Environment Variable | Controls whether to use hipBLASLt (`1`) or Tensile (`0`) |
| `ROCBLAS_TENSILE_LIBPATH` | Environment Variable | Specifies custom path to Tensile library files |
| `ROCBLAS_DEFAULT_ATOMICS_MODE` | Environment Variable | Controls atomics usage in kernels |
| `ROCBLAS_LAYER` | Environment Variable | Controls logging behavior |
| `handle->atomics_mode` | Handle Property | Controls atomics usage within a specific handle |
| `handle->performance_metric` | Handle Property | Sets preferred performance metric for solution selection |
| `solution_index` | API Parameter | Explicitly selects a specific solution implementation |

Sources: [library/src/handle.cpp:171-188](), [library/src/handle.cpp:251-267](), [library/src/tensile_host.cpp:683-803]()

## 7. Workspace Management

Both Tensile and hipBLASLt require workspace memory for certain operations:

1. **GSU Workspace**:
   - Allocated from the device memory pool in the rocBLAS handle
   - Size rounded to multiples of `HPA_GSU_WORKSPACE_SIZE_GRANULARITY` (256 bytes)
   - Used for intermediate calculations by both backends

2. **Allocation Strategy**:
   - Tensile queries available workspace size from handle
   - hipBLASLt uses `handle->get_available_workspace()` to determine maximum workspace size
   - Solutions requiring more workspace than available are skipped

Sources: [library/src/tensile_host.cpp:421-427](), [library/src/hipblaslt_host.cpp:314-316]()

## 8. Usage for Developers

When implementing GEMM operations in rocBLAS, follow these practices:

1. **Use `runContractionProblem` API**:
   - Construct a `RocblasContractionProblem` with appropriate parameters
   - Let the backend selection logic choose optimal implementation

2. **Solution Experimentation**:
   - Use solution query APIs to find optimal solutions for specific problem sizes
   - Explicitly specify solution indices for known optimal implementations

3. **Architecture-Specific Optimizations**:
   - For gfx1200/gfx1201 (CDNA3), hipBLASLt will be used by default
   - For other architectures, Tensile will be used unless overridden

4. **Testing Functions**:
   - Use the test functions in the clients directory to verify solution selection is working correctly

Sources: [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp](), [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp](), [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp]()

---

# Page: GEMM Operations

# GEMM Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/common/cblas_interface.cpp](clients/common/cblas_interface.cpp)
- [clients/gtest/gemm_batched_gtest.yaml](clients/gtest/gemm_batched_gtest.yaml)
- [clients/gtest/gemm_gtest.yaml](clients/gtest/gemm_gtest.yaml)
- [clients/gtest/gemm_strided_batched_gtest.yaml](clients/gtest/gemm_strided_batched_gtest.yaml)
- [clients/include/blas3/testing_gemm.hpp](clients/include/blas3/testing_gemm.hpp)
- [clients/include/blas3/testing_gemm_batched.hpp](clients/include/blas3/testing_gemm_batched.hpp)
- [clients/include/blas3/testing_gemm_strided_batched.hpp](clients/include/blas3/testing_gemm_strided_batched.hpp)
- [clients/include/blas_ex/testing_gemm_batched_ex.hpp](clients/include/blas_ex/testing_gemm_batched_ex.hpp)
- [clients/include/blas_ex/testing_gemm_ex.hpp](clients/include/blas_ex/testing_gemm_ex.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



## Purpose and Scope

This page provides comprehensive documentation of General Matrix Multiplication (GEMM) operations within rocBLAS. GEMM is the most critical and heavily optimized operation in the library, forming the computational core of BLAS Level 3. This page covers the API surface, execution pipeline, backend selection strategy, and integration with Tensile and hipBLASLt.

**Related Subsections:**
- **Page 3.1**: GEMM API and Execution Flow - Detailed API documentation, argument validation, and execution pipeline
- **Page 3.2**: Batched and Strided Batched GEMM - Variants for processing multiple matrix multiplications
- **Page 3.3**: Architecture-Specific GEMM Tuning - Tensile configurations and GPU-specific optimizations  
- **Page 3.4**: Solution Selection and Query APIs - Beta APIs for kernel selection and performance tuning

## Overview of GEMM Operations

GEMM performs the matrix-matrix operation:

```
C = alpha * op(A) * op(B) + beta * C
```

where:
- `op(X)` is one of `X`, `X^T` (transpose), or `X^H` (conjugate transpose)
- `alpha` and `beta` are scalars
- `A`, `B`, and `C` are matrices
- `op(A)` is an m×k matrix, `op(B)` is a k×n matrix, and `C` is an m×n matrix

GEMM operations are the foundation for many higher-level linear algebra operations and are heavily optimized for performance.

```mermaid
graph LR
    subgraph "GEMM Operation Flow"
        Input["Input Parameters
        A, B, C, alpha, beta"]
        --> Preprocessing["Parameter Validation
        Memory Layout Analysis"]
        --> Implementation["Implementation Selection
        Based on size/type/arch"]
        --> Execution["Kernel Execution
        (Tensile or hipBLASLt)"]
        --> Output["Output
        Updated Matrix D"]
    end
```

Sources: [library/src/tensile_host.cpp:23-51](). [library/src/tensile_host.hpp:76-195]()

## GEMM Variants and API Functions

rocBLAS provides several GEMM variants to handle different use cases and data types:

| Variant | Function Name | Key Features | Details |
|---------|---------------|--------------|---------|
| Standard GEMM | `rocblas_sgemm`, `rocblas_dgemm`, `rocblas_cgemm`, `rocblas_zgemm` | Single data type for all matrices | See Page 3.1 |
| Extended GEMM | `rocblas_gemm_ex` | Mixed precision, flexible input/output types | See Page 3.1 |
| Batched GEMM | `rocblas_sgemm_batched`, `rocblas_gemm_batched_ex` | Array of matrix pointers | See Page 3.2 |
| Strided Batched GEMM | `rocblas_sgemm_strided_batched`, `rocblas_gemm_strided_batched_ex` | Contiguous batches with strides | See Page 3.2 |

All GEMM functions also have 64-bit integer variants with `_64` suffix for handling large problem sizes.

**Type-Specific Prefixes:**
- `s` = `float` (single precision real)
- `d` = `double` (double precision real)
- `c` = `rocblas_float_complex` (single precision complex)
- `z` = `rocblas_double_complex` (double precision complex)

**Extended Precision Types:**
Extended GEMM (`rocblas_gemm_ex`) supports additional types: `rocblas_half`, `rocblas_bfloat16`, `int8_t`, `int32_t`, and mixed-precision combinations.

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:173-205](), [library/src/tensile_host.hpp:129-195]()

## Implementation Architecture

#### GEMM Layered Architecture

The GEMM implementation in rocBLAS uses a layered architecture separating the C API from optimized GPU kernels through multiple dispatch layers.

```mermaid
flowchart TD
    subgraph "API_Layer"
        API_C["rocblas_gemm_ex
        rocblas_sgemm
        rocblas_gemm_batched_ex"]
        API_Fortran["Fortran Bindings
        rocblas_gemm_ex_fortran"]
    end
    
    subgraph "Template_Dispatch"
        TemplateEntry["rocblas_gemm_ex_template<BATCHED>"]
        TypeDispatch["Type Instantiation
        Ti, To, Tc combinations"]
    end
    
    subgraph "Problem_Construction"
        ProblemStruct["RocblasContractionProblem<Ti,To,Tc>
        Encapsulates all GEMM parameters"]
        TensileProblem["ConstructTensileProblem()
        Converts to Tensile::ContractionProblem"]
    end
    
    subgraph "Backend_Selection"
        BackendRouter["Backend Selection Logic"]
        TensilePath["runContractionProblem()
        Tensile backend"]
        HipBLASLtPath["hipblaslt_ext::Gemm
        hipBLASLt backend"]
        GemvPath["rocblas_internal_gemv
        Degenerate GEMM fallback"]
    end
    
    subgraph "Kernel_Execution"
        TensileKernel["TensileHost::getSolution()
        adapter->launchKernels()"]
        HipBLASLtKernel["hipblasLtMatmul()
        gfx12+ optimized"]
        GemvKernel["GEMV source kernels"]
    end
    
    API_C --> TemplateEntry
    API_Fortran --> API_C
    TemplateEntry --> TypeDispatch
    TypeDispatch --> ProblemStruct
    ProblemStruct --> TensileProblem
    TensileProblem --> BackendRouter
    
    BackendRouter --> TensilePath
    BackendRouter --> HipBLASLtPath
    BackendRouter --> GemvPath
    
    TensilePath --> TensileKernel
    HipBLASLtPath --> HipBLASLtKernel
    GemvPath --> GemvKernel
```

**Key Components:**
- **`rocblas_gemm_ex_template<BATCHED>`**: Main template function handling all GEMM variants [library/src/blas_ex/rocblas_gemm_ex.hpp:173-205]()
- **`RocblasContractionProblem`**: Structure encapsulating all GEMM parameters [library/src/include/tensile_host.hpp:76-195]()
- **`ConstructTensileProblem()`**: Converts rocBLAS parameters to Tensile format [library/src/tensile_host.cpp:320-512]()
- **`runContractionProblem()`**: Main Tensile execution entry point [library/src/tensile_host.cpp:1198-1347]()

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:173-205](), [library/src/tensile_host.cpp:320-512](), [library/src/tensile_host.cpp:1198-1347](), [library/src/include/tensile_host.hpp:76-195]()

## Backend Selection Strategy

#### Backend Selection Decision Tree

GEMM execution routes through one of three backend implementations based on problem characteristics, architecture, and environment settings.

```mermaid
flowchart TD
    Entry["rocblas_gemm_ex_template"] --> ArgCheck["rocblas_gemm_ex_arg_check()
    Validate arguments"]
    
    ArgCheck --> QuickReturn{"Quick return?
    m==0 || n==0 || batch_count==0"}
    QuickReturn -->|"Yes"| Return["Return rocblas_status_success"]
    
    QuickReturn -->|"No"| CheckGEMV{"Degenerate GEMM?
    (m==1 || n==1) && k!=0"}
    
    CheckGEMV -->|"Yes"| GEMVConstraints{"rocblas_can_use_gemv_in_gemm()
    Check in-place, stride constraints"}
    GEMVConstraints -->|"Valid"| UseGEMV["rocblas_internal_gemv()
    Optimized for vector operations"]
    GEMVConstraints -->|"Invalid"| CheckHipBLASLt
    
    CheckGEMV -->|"No"| CheckHipBLASLt{"handle->tryHipBLASLt(batched)
    gfx1200, gfx1201, gfx950"}
    
    CheckHipBLASLt -->|"Enabled"| HipBLASLt["hipblaslt_ext::Gemm()
    hipBLASLt backend
    gfx12+ optimized kernels"]
    
    CheckHipBLASLt -->|"Disabled"| UseTensile["runContractionProblem()
    Tensile backend
    Architecture-specific kernels"]
    
    UseTensile --> TensileExec["get_library_and_adapter()
    adapter->launchKernels()"]
    
    UseGEMV --> Complete["Complete Execution"]
    HipBLASLt --> Complete
    TensileExec --> Complete
```

**Backend Selection Functions:**

1. **`rocblas_use_gemv_in_gemm<BATCHED>()`**: Determines if GEMV kernels are optimal for degenerate GEMM [library/src/blas_ex/rocblas_gemm_ex.hpp:154-170]()
2. **`handle->tryHipBLASLt(batched)`**: Checks architecture and environment for hipBLASLt [library/src/include/handle.hpp:300-322]()
3. **`runContractionProblem()`**: Executes via Tensile with solution selection [library/src/tensile_host.cpp:1198-1347]()

**Environment Variables:**
- `ROCBLAS_USE_HIPBLASLT`: Override hipBLASLt selection (0=disable, 1=enable)
- `ROCBLAS_TENSILE_LIBPATH`: Override Tensile library path

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:113-170](), [library/src/include/handle.hpp:300-322](), [library/src/tensile_host.cpp:1198-1347]()

## Problem Representation and Type Conversion

#### RocblasContractionProblem Structure

GEMM operations are internally represented as `RocblasContractionProblem<Ti, To, Tc>` template structures, which are then converted to Tensile's `ContractionProblem` format.

```mermaid
classDiagram
    class RocblasContractionProblem~Ti,To,Tc~ {
        +rocblas_handle handle
        +rocblas_gemm_flags flags
        +rocblas_operation trans_a
        +rocblas_operation trans_b
        +size_t m, n, k
        +const Tc* alpha
        +const Ti* A
        +const Ti* const* batch_A
        +size_t row_stride_a, col_stride_a
        +size_t batch_stride_a, buffer_offset_a
        +const Ti* B
        +const Ti* const* batch_B
        +size_t row_stride_b, col_stride_b
        +size_t batch_stride_b, buffer_offset_b
        +const Tc* beta
        +const To* C
        +const To* const* batch_C
        +size_t row_stride_c, col_stride_c
        +size_t batch_stride_c, buffer_offset_c
        +To* D
        +To* const* batch_D
        +size_t row_stride_d, col_stride_d
        +size_t batch_stride_d, buffer_offset_d
        +size_t batch_count
        +bool strided_batch
    }
    
    class TensileContractionProblem {
        +TensorDescriptor a, b, c, d
        +TensorOps aops, bops, cops, dops
        +FreeIndices freeIndex
        +BoundIndices boundIndex
        +BatchIndices batchIndex
        +ScalarValue beta
        +size_t workspace_size
    }
    
    RocblasContractionProblem --> TensileContractionProblem : ConstructTensileProblem()
```

**Type Template Parameters:**
- `Ti`: Input type (A, B matrices)
- `To`: Output type (C, D matrices)  
- `Tc`: Compute type (alpha, beta scalars)

**Key Conversion Steps:**

1. **Type Mapping**: `rocblas_to_tensile_type<T>` converts rocBLAS types to Tensile types [library/src/tensile_host.cpp:150-184]()
2. **Problem Construction**: `ConstructTensileProblem()` builds `Tensile::ContractionProblem` [library/src/tensile_host.cpp:320-512]()
3. **Input Preparation**: `GetTensileInputs()` wraps matrix pointers and scalars [library/src/tensile_host.cpp:517-567]()

**Workspace Calculation:**

Workspace size is rounded to `HPA_GSU_WORKSPACE_SIZE_GRANULARITY` (256 bytes) to reduce fragmentation in Tensile's solution cache [library/src/tensile_host.cpp:216-427]().

Sources: [library/src/include/tensile_host.hpp:76-195](), [library/src/tensile_host.cpp:150-184](), [library/src/tensile_host.cpp:320-512](), [library/src/tensile_host.cpp:517-567]()

## Device Memory Management for GEMM

#### Workspace Memory Allocation Flow

GEMM operations may require temporary workspace memory for GSU (Global Split-K) algorithms. The rocBLAS handle provides sophisticated memory management with multiple ownership modes.

```mermaid
flowchart TD
    GEMMCall["GEMM Execution Begins"] --> SizeQuery{"handle->is_device_memory_size_query()"}
    
    SizeQuery -->|"Yes"| QueryMode["Memory Size Query Mode
    Record max workspace needed"]
    QueryMode --> SetOptimal["set_optimal_device_memory_size()
    Update handle->device_memory_query_size"]
    SetOptimal --> Return["Return rocblas_status_size_increased/unchanged"]
    
    SizeQuery -->|"No"| CheckWorkspace["Calculate workspace_size
    Rounded to HPA_GSU_WORKSPACE_SIZE_GRANULARITY"]
    
    CheckWorkspace --> DeviceMalloc["handle->device_malloc(workspace_size)
    Allocate from handle pool"]
    
    DeviceMalloc --> CheckOwnership{"handle->device_memory_owner"}
    
    CheckOwnership -->|"rocblas_managed"| RocBLASAlloc["Allocate from handle->device_memory
    LIFO stack allocation"]
    CheckOwnership -->|"user_managed"| UserAlloc["Use pre-allocated workspace
    Fixed size set by user"]
    CheckOwnership -->|"user_owned"| UserPtr["Use external workspace pointer
    Provided by rocblas_set_workspace()"]
    
    RocBLASAlloc --> CheckSufficient{"Size <= available?"}
    CheckSufficient -->|"Yes"| Allocate["Return workspace pointer"]
    CheckSufficient -->|"No, REALLOC_ON_DEMAND"| Realloc["device_allocator(size)
    Expand handle->device_memory"]
    CheckSufficient -->|"No, !REALLOC_ON_DEMAND"| MemError["Return rocblas_status_memory_error"]
    
    Realloc --> Allocate
    UserAlloc --> Allocate
    UserPtr --> Allocate
    
    Allocate --> GEMMExec["Execute GEMM kernel
    Pass workspace to Tensile"]
    GEMMExec --> Cleanup["~_device_malloc()
    LIFO release (rocblas_managed only)"]
```

**Memory Ownership Modes:**

| Mode | Enum Value | Allocation Strategy | Use Case |
|------|-----------|-------------------|----------|
| rocBLAS Managed | `rocblas_device_memory_ownership::rocblas_managed` | Automatic LIFO allocation, can reallocate | Default mode, automatic sizing |
| User Managed | `rocblas_device_memory_ownership::user_managed` | Pre-allocated fixed size via `rocblas_set_device_memory_size()` | Known workspace requirements |
| User Owned | `rocblas_device_memory_ownership::user_owned` | External workspace via `rocblas_set_workspace()` | Custom memory management |

**Key APIs:**
- `rocblas_start_device_memory_size_query()`: Begin recording workspace requirements [library/src/handle.cpp:448-462]()
- `rocblas_stop_device_memory_size_query()`: Get maximum workspace size [library/src/handle.cpp:467-483]()
- `rocblas_set_device_memory_size()`: Pre-allocate workspace [library/src/handle.cpp:540-590]()
- `rocblas_set_workspace()`: Provide external workspace pointer [library/src/handle.cpp:595-624]()

Sources: [library/src/include/handle.hpp:509-746](), [library/src/handle.cpp:374-408](), [library/src/handle.cpp:448-624](), [library/src/tensile_host.cpp:422-427]()

## Solution Selection and Performance Tuning

#### Solution Index Interpretation

rocBLAS provides beta APIs for querying available GEMM kernels and selecting specific implementations. Solution indices determine which backend and kernel are used (see Page 3.4 for detailed APIs).

```mermaid
flowchart TD
    SolutionIndex["solution_index parameter"] --> CheckValue{"Interpret solution_index"}
    
    CheckValue -->|"rocblas_default_solution_index (-1)
    c_rocblas_default_solution (0)"| DefaultPath["Default Selection
    Use heuristics"]
    
    CheckValue -->|"solution_index > 0"| HipBLASLtIndex["hipBLASLt Solution
    rocblas_hipblaslt_index()
    Positive indices"]
    
    CheckValue -->|"solution_index < -c_rocblas_solutions_reserved"| TensileIndex["Tensile Solution
    rocblas_tensile_index()
    Negative indices beyond reserved range"]
    
    DefaultPath --> DefaultLogic["TensileHost::get_library_and_adapter()
    library->findTopSolutions()
    Select best kernel"]
    
    HipBLASLtIndex --> HipBLASLtPath["hipblaslt_ext::Gemm
    Use specified hipBLASLt algorithm"]
    
    TensileIndex --> TensileSpecific["library->getSolutionByIndex()
    Use specific Tensile solution"]
    
    DefaultLogic --> Execute["Launch kernel"]
    HipBLASLtPath --> Execute
    TensileSpecific --> Execute
```

**Solution Index Ranges:**

| Range | Backend | Interpretation |
|-------|---------|----------------|
| `-1` or `0` | Default | Automatic heuristic selection |
| `> 0` | hipBLASLt | Positive indices for hipBLASLt algorithms |
| `< -c_rocblas_solutions_reserved` | Tensile | Negative indices for Tensile solutions (converted to 1-based) |

**Query APIs** (Beta, see Page 3.4):
- `rocblas_gemm_ex_get_solutions()`: Query available solutions for a GEMM problem
- `rocblas_gemm_ex_get_solutions_by_type()`: Query solutions matching data types
- Solution list returned as array of indices via `list_array` parameter

**Helper Functions:**
- `rocblas_default_solution_index()`: Test if using default selection [library/src/include/tensile_host.hpp:56-59]()
- `rocblas_hipblaslt_index()`: Test if hipBLASLt solution [library/src/include/tensile_host.hpp:61-64]()
- `rocblas_tensile_index()`: Test if Tensile solution [library/src/include/tensile_host.hpp:66-70]()

Sources: [library/src/include/tensile_host.hpp:43-70](), [library/src/blas_ex/rocblas_gemm_ex.cpp:32-146](), [library/src/tensile_host.cpp:1198-1347]()

## Performance Considerations

Several factors affect GEMM performance:

| Factor | Impact |
|--------|--------|
| Matrix Size | Larger matrices generally achieve better computational efficiency |
| Data Type | Lower precision types can offer higher throughput |
| Memory Layout | Contiguous, aligned access patterns perform better |
| GPU Architecture | Different architectures have specialized optimizations |
| Tensor Cores | Operations that can leverage tensor cores achieve significant speedups |
| Workspace Size | Sufficient workspace memory enables more optimized algorithms |

Sources: [library/src/tensile_host.cpp:219-312](). [library/src/handle.hpp:343-353]()

## Architecture-Specific Optimizations and Lazy Loading

#### Tensile Library Lazy Loading by Architecture

rocBLAS loads architecture-specific Tensile kernels on-demand, reducing initialization overhead and memory footprint. See Page 3.3 for detailed tuning configurations.

```mermaid
flowchart TD
    Init["TensileHost::initialize()"] --> GetArch["getLazyLoadingArch(deviceId)
    Query hipDeviceProp_t.gcnArchName"]
    
    GetArch --> MapArch{"Map to Tensile::LazyLoadingInit"}
    
    MapArch --> gfx803["gfx803"]
    MapArch --> gfx900["gfx900"]
    MapArch --> gfx906["gfx906"]
    MapArch --> gfx908["gfx908"]
    MapArch --> gfx90a["gfx90a"]
    MapArch --> gfx942["gfx942"]
    MapArch --> gfx950["gfx950"]
    MapArch --> gfx10["gfx1010/1011/1012/1030"]
    MapArch --> gfx11["gfx1100/1101/1102"]
    
    gfx803 --> LibPath["Construct library path:
    base_path/TensileLibrary_lazy_gfxXXXX.dat"]
    gfx900 --> LibPath
    gfx906 --> LibPath
    gfx908 --> LibPath
    gfx90a --> LibPath
    gfx942 --> LibPath
    gfx950 --> LibPath
    gfx10 --> LibPath
    gfx11 --> LibPath
    
    LibPath --> LoadLib["Tensile::LoadLibraryFilePreload()
    Async load with std::async()"]
    
    LoadLib --> LoadCO["Load Code Objects (*.co files)
    adapter->loadCodeObjectFile()
    Skip xnack mismatches"]
    
    LoadCO --> Ready["Library Ready
    MasterSolutionLibrary initialized"]
```

**Architecture Detection:**
- Strips xnack/ecc suffixes from `hipDeviceProp_t.gcnArchName` [library/src/tensile_host.cpp:236-238]()
- Maps to `Tensile::LazyLoadingInit` enum [library/src/tensile_host.cpp:232-296]()

**Lazy Loading Benefits:**
1. **Reduced Memory**: Only loads kernels for detected GPU architectures
2. **Faster Initialization**: Asynchronous library loading with `std::async()` [library/src/tensile_host.cpp:840-845]()
3. **Selective Code Object Loading**: Skips incompatible xnack modes and experimental libraries [library/src/tensile_host.cpp:860-893]()

**Environment Variable Overrides:**
- `ROCBLAS_TENSILE_LIBPATH`: Override Tensile library path [library/src/tensile_host.cpp:684-753]()

**File Naming Convention:**
- Lazy loading: `TensileLibrary_lazy_<arch>.dat` (e.g., `TensileLibrary_lazy_gfx90a.dat`)
- Full loading: `TensileLibrary_<arch>.dat` or `TensileLibrary.dat` as fallback

Sources: [library/src/tensile_host.cpp:232-296](), [library/src/tensile_host.cpp:654-915](), [library/src/handle.cpp:81-157]()

## Integration with Tensile and hipBLASLt Backends

#### Tensile Integration Architecture

rocBLAS integrates with Tensile through the `TensileHost` singleton and adapter pattern, providing a clean abstraction over Tensile's C++ interface.

```mermaid
flowchart TD
    subgraph "rocBLAS_Layer"
        GEMMCall["rocblas_gemm_ex_template()"]
        ProblemStruct["RocblasContractionProblem<Ti,To,Tc>"]
        RunProblem["runContractionProblem()"]
    end
    
    subgraph "TensileHost_Singleton"
        GetHost["get_library_and_adapter()
        Thread-safe singleton access"]
        LibInstance["m_library
        MasterSolutionLibrary<ContractionProblem>"]
        AdapterArray["m_adapters[deviceId]
        SolutionAdapter per GPU"]
    end
    
    subgraph "Tensile_Library"
        MasterLib["MasterSolutionLibrary
        Loaded from .dat/.yaml file"]
        FindSolution["findTopSolutions()
        or getSolutionByIndex()"]
        SolutionTable["Solution Table
        Kernels for problem types"]
    end
    
    subgraph "Adapter_Layer"
        Adapter["hip::SolutionAdapter
        Device-specific wrapper"]
        LaunchKernel["launchKernels()
        Execute on hipStream_t"]
        CodeObjects["Code Object Cache
        *.co files loaded per arch"]
    end
    
    GEMMCall --> ProblemStruct
    ProblemStruct --> RunProblem
    RunProblem --> GetHost
    
    GetHost --> LibInstance
    GetHost --> AdapterArray
    
    LibInstance --> MasterLib
    MasterLib --> FindSolution
    FindSolution --> SolutionTable
    
    AdapterArray --> Adapter
    Adapter --> CodeObjects
    Adapter --> LaunchKernel
    
    LaunchKernel --> GPU["GPU Kernel Execution"]
```

**Key Classes and Functions:**

- **`TensileHost`**: Singleton managing Tensile library lifecycle [library/src/tensile_host.cpp:572-621]()
  - `m_library`: Shared pointer to `MasterSolutionLibrary` [library/src/tensile_host.cpp:575]()
  - `m_adapters`: Vector of `SolutionAdapter*` per device [library/src/tensile_host.cpp:587]()
  
- **`get_library_and_adapter()`**: Thread-safe accessor with lazy initialization [library/src/tensile_host.cpp:980-1087]()

- **`runContractionProblem()`**: Main execution path [library/src/tensile_host.cpp:1198-1347]()
  1. Constructs `Tensile::ContractionProblem` via `ConstructTensileProblem()`
  2. Gets inputs via `GetTensileInputs()`
  3. Queries solution via `library->findTopSolutions()` or `getSolutionByIndex()`
  4. Launches via `adapter->launchKernels()`

#### hipBLASLt Integration

For gfx12xx architectures (gfx1200, gfx1201, gfx950), rocBLAS can route to hipBLASLt for optimized GEMM execution.

**Integration Points:**
- **Handle Storage**: `handle->hipblasLtHandle` stores shared `hipblasLtHandle_t` [library/src/include/handle.hpp:545]()
- **Dispatch Logic**: `handle->tryHipBLASLt(batched)` determines if hipBLASLt should be used [library/src/include/handle.hpp:300-322]()
- **Execution**: `hipblaslt_ext::Gemm()` wrapper constructs and executes hipBLASLt problem

**Conditional Compilation:**
- hipBLASLt integration only available when `BUILD_WITH_HIPBLASLT` is defined
- Handle creation initializes hipBLASLt handle on supported architectures [library/src/handle.cpp:250-280]()

Sources: [library/src/tensile_host.cpp:572-1347](), [library/src/include/handle.hpp:277-341](), [library/src/handle.cpp:250-280]()

## Argument Validation and Error Handling

#### GEMM Argument Validation Flow

All GEMM functions perform comprehensive argument validation before execution, returning appropriate `rocblas_status` codes.

```mermaid
flowchart TD
    Entry["rocblas_gemm_ex()"] --> CheckHandle{"handle != nullptr"}
    CheckHandle -->|"No"| ReturnInvalidHandle["return rocblas_status_invalid_handle"]
    
    CheckHandle -->|"Yes"| CheckOperation{"trans_a, trans_b valid?
    N, T, or C"}
    CheckOperation -->|"No"| ReturnInvalidValue["return rocblas_status_invalid_value"]
    
    CheckOperation -->|"Yes"| CheckSizes{"m, n, k, batch_count >= 0"}
    CheckSizes -->|"No"| ReturnInvalidSize["return rocblas_status_invalid_size"]
    
    CheckSizes -->|"Yes"| CheckLD{"lda, ldb, ldc, ldd
    satisfy minimum requirements"}
    CheckLD -->|"No"| ReturnInvalidSize
    
    CheckLD -->|"Yes"| QuickReturn{"m==0 || n==0 || batch_count==0"}
    QuickReturn -->|"Yes"| ReturnSuccess["return rocblas_status_success"]
    
    QuickReturn -->|"No"| CheckQuery{"handle->is_device_memory_size_query()"}
    CheckQuery -->|"Yes"| ReturnContinue["return rocblas_status_continue"]
    
    CheckQuery -->|"No"| CheckPointers{"Validate pointers:
    alpha, a, b, beta, c, d"}
    
    CheckPointers -->|"k && !alpha"| ReturnInvalidPointer["return rocblas_status_invalid_pointer"]
    CheckPointers -->|"!beta"| ReturnInvalidPointer
    CheckPointers -->|"k && (!a || !b)"| CheckAlphaZero{"*alpha == 0?"}
    CheckPointers -->|"!c"| CheckBetaZero{"*beta == 0?"}
    CheckPointers -->|"!d"| ReturnInvalidPointer
    
    CheckAlphaZero -->|"No"| ReturnInvalidPointer
    CheckAlphaZero -->|"Yes"| ReturnContinue
    CheckBetaZero -->|"No"| ReturnInvalidPointer
    CheckBetaZero -->|"Yes"| ReturnContinue
    
    CheckPointers -->|"All valid"| ReturnContinue
```

**Validation Function:**

`rocblas_gemm_ex_arg_check<API_INT>()` performs comprehensive validation [library/src/blas_ex/rocblas_gemm_ex.hpp:208-327]():

**Leading Dimension Requirements:**
- `lda >= (trans_a == N ? m : k)`
- `ldb >= (trans_b == N ? k : n)`
- `ldc >= m`
- `ldd >= m`

**Pointer Validation Special Cases:**
1. If `k == 0`, `alpha`, `a`, and `b` can be `nullptr` (no A·B computation needed)
2. If `*alpha == 0`, `a` and `b` can be `nullptr` (only computing β·C)
3. If `*beta == 0`, `c` can be `nullptr` (only computing α·A·B)
4. If aliased `c == d`, must have `ldc == ldd` and matching offsets/strides

**Return Status Codes:**
- `rocblas_status_success`: Quick return (zero-sized problem)
- `rocblas_status_continue`: Validation passed, proceed with execution
- `rocblas_status_invalid_handle`: Null handle
- `rocblas_status_invalid_value`: Invalid enum (trans_a, trans_b)
- `rocblas_status_invalid_size`: Invalid dimensions or leading dimensions
- `rocblas_status_invalid_pointer`: Required pointer is null

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:208-327]()

## Example GEMM Workflow

The typical workflow for a GEMM operation in rocBLAS is:

1. Create and initialize a rocBLAS handle
2. Allocate and prepare input/output matrices on device
3. Call the appropriate GEMM function with desired parameters
4. Process the result
5. Clean up resources

For complex use cases, additional steps might include:
- Querying for optimal workspace size
- Selecting specific solution implementations
- Using batched variants for multiple operations

Sources: [library/src/blas3/Tensile/gemm_tensile.hpp:37-195](). [library/src/tensile_host.hpp:282-287]()

---

# Page: GEMM API and Execution Flow

# GEMM API and Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/gtest/gemm_batched_gtest.yaml](clients/gtest/gemm_batched_gtest.yaml)
- [clients/gtest/gemm_gtest.yaml](clients/gtest/gemm_gtest.yaml)
- [clients/gtest/gemm_strided_batched_gtest.yaml](clients/gtest/gemm_strided_batched_gtest.yaml)
- [clients/include/blas3/testing_gemm.hpp](clients/include/blas3/testing_gemm.hpp)
- [clients/include/blas3/testing_gemm_batched.hpp](clients/include/blas3/testing_gemm_batched.hpp)
- [clients/include/blas3/testing_gemm_strided_batched.hpp](clients/include/blas3/testing_gemm_strided_batched.hpp)
- [clients/include/blas_ex/testing_gemm_batched_ex.hpp](clients/include/blas_ex/testing_gemm_batched_ex.hpp)
- [clients/include/blas_ex/testing_gemm_ex.hpp](clients/include/blas_ex/testing_gemm_ex.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



## Purpose and Scope

This page documents the API surface and execution flow for General Matrix Multiply (GEMM) operations in rocBLAS, which compute `D = α·op(A)·op(B) + β·C` where `op()` denotes optional transposition or conjugate transposition. This covers the basic GEMM execution pipeline including argument validation, backend selection logic, and the dispatch to either GEMV kernels, hipBLASLt, or Tensile.

For batched GEMM variants (`gemm_batched_ex`, `gemm_strided_batched_ex`), see [Batched and Strided Batched GEMM](#3.2). For architecture-specific kernel tuning and configuration, see [Architecture-Specific GEMM Tuning](#3.3). For querying and selecting specific solution kernels, see [Solution Selection and Query APIs](#3.4).

## GEMM API Entry Points

rocBLAS provides multiple GEMM API functions to support different data types, batching modes, and integer sizes:

```mermaid
graph TB
    subgraph "Standard GEMM APIs"
        gemm["rocblas_gemm&lt;T&gt;()"]
        gemm_64["rocblas_gemm_64&lt;T&gt;()"]
    end
    
    subgraph "Extended GEMM APIs"
        gemm_ex["rocblas_gemm_ex()"]
        gemm_ex_64["rocblas_gemm_ex_64()"]
        gemm_batched_ex["rocblas_gemm_batched_ex()"]
        gemm_batched_ex_64["rocblas_gemm_batched_ex_64()"]
        gemm_strided_batched_ex["rocblas_gemm_strided_batched_ex()"]
        gemm_strided_batched_ex_64["rocblas_gemm_strided_batched_ex_64()"]
    end
    
    subgraph "Solution Query APIs"
        get_solutions["rocblas_gemm_ex_get_solutions()"]
        get_solutions_type["rocblas_gemm_ex_get_solutions_by_type()"]
    end
    
    gemm --> gemm_ex_template["rocblas_gemm_ex_template&lt;false&gt;()"]
    gemm_ex --> gemm_ex_template
    gemm_batched_ex --> gemm_ex_template_batched["rocblas_gemm_ex_template&lt;true&gt;()"]
    gemm_strided_batched_ex --> gemm_ex_template_batched
    
    gemm_ex_template --> backend_dispatch["Backend Dispatch Logic"]
    gemm_ex_template_batched --> backend_dispatch
    
    get_solutions --> gemm_ex_get_solutions_template["rocblas_gemm_ex_get_solutions_template()"]
    get_solutions_type --> gemm_ex_get_solutions_template
```

**API Function Signatures:**

The primary extended GEMM API is `rocblas_gemm_ex()`, which accepts:
- `rocblas_handle handle` - execution context
- `rocblas_operation trans_a, trans_b` - transpose operations
- `rocblas_int m, n, k` - matrix dimensions
- `const void* alpha, beta` - scalars (type determined by `compute_type`)
- `const void* a, b, c` - input matrices
- `void* d` - output matrix
- `rocblas_datatype a_type, b_type, c_type, d_type, compute_type` - data type specifiers
- `rocblas_int lda, ldb, ldc, ldd` - leading dimensions
- `rocblas_gemm_algo algo` - algorithm selection
- `int32_t solution_index` - specific kernel selection (default: -1)
- `uint32_t flags` - operation flags (e.g., `rocblas_gemm_flags_fp16_alt_impl`)

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:173-205](), [library/src/blas_ex/rocblas_gemm_ex.cpp:1-146]()

## Argument Validation

### Validation Flow

```mermaid
graph TD
    entry["rocblas_gemm_ex()"] --> check_handle{"handle != NULL?"}
    check_handle -->|No| invalid_handle["return rocblas_status_invalid_handle"]
    check_handle -->|Yes| check_operations{"trans_a, trans_b valid?"}
    
    check_operations -->|No| invalid_value["return rocblas_status_invalid_value"]
    check_operations -->|Yes| check_sizes{"m,n,k,batch_count >= 0?"}
    
    check_sizes -->|No| invalid_size["return rocblas_status_invalid_size"]
    check_sizes -->|Yes| check_ld{"lda,ldb,ldc,ldd valid?"}
    
    check_ld -->|No| invalid_size
    check_ld -->|Yes| quick_return{"m==0 || n==0 || batch_count==0?"}
    
    quick_return -->|Yes| success["return rocblas_status_success"]
    quick_return -->|No| size_query{"is_device_memory_size_query()?"}
    
    size_query -->|Yes| continue["return rocblas_status_continue"]
    size_query -->|No| check_pointers{"alpha,beta,d != NULL?"}
    
    check_pointers -->|No| invalid_pointer["return rocblas_status_invalid_pointer"]
    check_pointers -->|Yes| check_k{"k > 0?"}
    
    check_k -->|No| check_beta{"Check beta, C conditions"}
    check_k -->|Yes| check_ab{"a,b != NULL?"}
    
    check_ab -->|No| check_alpha_zero{"alpha == 0?"}
    check_alpha_zero -->|No| invalid_pointer
    check_alpha_zero -->|Yes| continue
    
    check_ab -->|Yes| continue
    check_beta -->|Valid| continue
```

The validation logic in `rocblas_gemm_ex_arg_check()` performs these checks in order:

1. **Handle validation**: Ensures `handle != nullptr`
2. **Operation validation**: Validates `trans_a` and `trans_b` are valid `rocblas_operation` values
3. **Size validation**: Ensures `m, n, k, batch_count >= 0`
4. **Leading dimension validation**: 
   - `ldc >= m` and `ldd >= m`
   - `lda >= (trans_a == none ? m : k)`
   - `ldb >= (trans_b == none ? k : n)`
5. **Quick return check**: Returns success if `m==0 || n==0 || batch_count==0`
6. **Pointer validation**: 
   - If `k > 0`: `alpha`, `a`, `b` must not be null (unless `alpha == 0`)
   - `beta` and `d` must not be null
   - If `c == nullptr`, then `beta` must be zero

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:207-327]()

## Quick Return Conditions

GEMM operations have several quick return paths that avoid computation:

| Condition | Action | C→D Copy Required |
|-----------|--------|-------------------|
| `m == 0 \|\| n == 0 \|\| batch_count == 0` | Return immediately | No |
| `k == 0` | Apply `D = β·C` | Yes |
| `alpha == 0` | Apply `D = β·C` | Yes |
| `alpha == 0 && beta == 0` | Zero-initialize `D` | No |
| `alpha == 0 && beta == 1` | Copy `C` to `D` | Yes |

**Important**: Even when `k == 0` or `alpha == 0`, the operation must still compute `D = β·C`, so execution continues through the pipeline (though the A·B multiplication is skipped). This is implemented by setting `k = 0` in the problem construction when `alpha == 0`.

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:250-253](), [library/src/tensile_host.cpp:348]()

## Backend Selection Strategy

rocBLAS uses a multi-tier backend selection strategy to route GEMM operations:

### Backend Selection Diagram

```mermaid
graph TD
    start["GEMM Request"] --> check_degenerate{"m==1 or n==1?"}
    
    check_degenerate -->|Yes| check_gemv_types{"Supported GEMV types?"}
    check_gemv_types -->|Yes| check_gemv_constraints{"In-place C==D?<br/>Valid transpose ops?"}
    check_gemv_constraints -->|Yes| use_gemv["Use GEMV Kernels<br/>rocblas_internal_gemv()"]
    
    check_degenerate -->|No| check_hipblaslt_env{"ROCBLAS_USE_HIPBLASLT set?"}
    check_gemv_types -->|No| check_hipblaslt_env
    check_gemv_constraints -->|No| check_hipblaslt_env
    
    check_hipblaslt_env -->|"Set to 1"| use_hipblaslt["Use hipBLASLt Backend<br/>hipblaslt_ext::Gemm"]
    check_hipblaslt_env -->|"Set to 0"| use_tensile["Use Tensile Backend<br/>runContractionProblem()"]
    check_hipblaslt_env -->|"Not set"| check_default_arch{"gfx1200, gfx1201,<br/>or gfx950?"}
    
    check_default_arch -->|Yes| check_batched{"Batched operation?"}
    check_batched -->|Yes| check_stream_capture{"Stream in capture mode?"}
    check_stream_capture -->|Yes| use_tensile
    check_stream_capture -->|No| use_hipblaslt
    check_batched -->|No| use_hipblaslt
    
    check_default_arch -->|No| use_tensile
    
    use_gemv --> solution_idx_gemv["solution_index = -9<br/>GEMM_EX_GEMV_SOLUTION_IDX"]
    use_hipblaslt --> solution_idx_hipblaslt["solution_index > 0"]
    use_tensile --> solution_idx_tensile["solution_index < -100"]
```

### Backend Selection Logic

**1. GEMV Fallback (Degenerate Cases)**

When `m == 1` or `n == 1`, GEMM degenerates to a matrix-vector operation. The system checks:
- Type compatibility: Only certain type combinations support GEMV (e.g., `float`, `double`, `rocblas_half` with `float` compute)
- In-place requirement: `C == D`, `ldc == ldd`, `stride_c == stride_d`, `offset_c == offset_d`
- Transpose constraints: Cannot use GEMV if conjugate transpose would be required in unsupported cases

If all constraints are met, `solution_index` is set to `-9` (`GEMM_EX_GEMV_SOLUTION_IDX`) and execution proceeds via `rocblas_internal_gemv()`.

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:33](), [library/src/blas_ex/rocblas_gemm_ex.hpp:70-147]()

**2. hipBLASLt Backend**

hipBLASLt is used when:
- Environment variable `ROCBLAS_USE_HIPBLASLT=1` is set, OR
- The GPU architecture is gfx1200, gfx1201, or gfx950 (default hipBLASLt architectures)
- AND the operation is not batched OR the handle's stream is not in capture mode (hipBLASLt batched dispatch uses synchronous memory copies)

The decision is made in `_rocblas_handle::tryHipBLASLt()`:

Sources: [library/src/include/handle.hpp:300-322]()

**3. Tensile Backend (Default)**

Tensile is the default backend for all other cases. It provides:
- Architecture-specific optimized kernels
- Support for all data type combinations
- Lazy-loaded solution libraries
- User-selectable solution indices

Sources: [library/src/tensile_host.cpp:1-1500]()

## Execution Paths

### GEMV Path

```mermaid
graph LR
    gemv_check["rocblas_use_gemv_in_gemm()"] --> valid{"Type & constraint<br/>checks pass?"}
    valid -->|Yes| set_idx["solution_index = -9"]
    set_idx --> dispatch_gemv["rocblas_internal_gemv()"]
    
    dispatch_gemv --> gemv_kernel["Launch GEMV kernel<br/>(device code)"]
    
    valid -->|No| continue_selection["Continue to<br/>hipBLASLt/Tensile"]
```

The GEMV path handles degenerate GEMM cases efficiently by recognizing that when one dimension is 1, the operation simplifies to matrix-vector multiplication. This avoids the overhead of full GEMM kernels.

**Type Support**: GEMV fallback supports these type combinations (via `rocblas_is_gemv_supported_types()`):
- S/D/C/Z GEMV: All types match (e.g., float input/output/compute)
- HSH/HSS GEMV: `rocblas_half` input with `float` compute and `rocblas_half` or `float` output
- TST/TSS GEMV: `rocblas_bfloat16` input with `float` compute and `rocblas_bfloat16` or `float` output

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:70-111](), [library/src/blas_ex/rocblas_gemm_ex.hpp:117-147]()

### hipBLASLt Path

```mermaid
graph LR
    hipblaslt_check["tryHipBLASLt(batched)"] --> enabled{"hipBLASLt enabled?"}
    enabled -->|Yes| construct["hipblaslt_ext::Gemm<br/>Construct problem"]
    construct --> algo_select["Algorithm selection<br/>(heuristic or index)"]
    algo_select --> execute["Execute via hipBLASLt"]
    
    enabled -->|No| tensile_path["Proceed to Tensile"]
```

When hipBLASLt is selected, the execution delegates to the hipBLASLt library, which provides optimized GEMM implementations for newer GPU architectures (particularly gfx12xx series).

Sources: [library/src/include/handle.hpp:300-322](), [library/src/include/handle.hpp:277-285]()

### Tensile Path

The Tensile path is the most sophisticated, involving lazy library loading, solution selection, and kernel launch:

```mermaid
graph TD
    tensile_start["Enter Tensile Path"] --> construct_prob["ConstructTensileProblem()"]
    construct_prob --> create_problem["Create Tensile::ContractionProblem<br/>with tensor descriptors"]
    
    create_problem --> get_adapter["get_library_and_adapter()"]
    get_adapter --> lazy_load{"Library loaded?"}
    
    lazy_load -->|No| load_lib["Load MasterSolutionLibrary<br/>from TensileLibrary_*.yaml/dat"]
    lazy_load -->|Yes| check_adapter{"Adapter for device exists?"}
    
    load_lib --> load_code_objects["Load code object files *.co<br/>for current GPU architecture"]
    load_code_objects --> check_adapter
    
    check_adapter -->|No| create_adapter["Create SolutionAdapter<br/>for device"]
    check_adapter -->|Yes| solution_query{"solution_index specified?"}
    create_adapter --> solution_query
    
    solution_query -->|Yes| get_by_index["library->getSolutionByIndex()"]
    solution_query -->|No| find_top["library->findTopSolutions()"]
    
    get_by_index --> prepare_inputs["GetTensileInputs()"]
    find_top --> prepare_inputs
    
    prepare_inputs --> launch["adapter->launchKernels()"]
    launch --> execute_kernel["Execute assembly kernel on GPU"]
```

**Key Tensile Components:**

1. **RocblasContractionProblem**: rocBLAS-side problem representation containing all GEMM parameters
2. **Tensile::ContractionProblem**: Tensile's problem representation with tensor descriptors
3. **MasterSolutionLibrary**: The loaded library containing all available solutions
4. **SolutionAdapter**: Device-specific adapter that manages code objects and kernel launches
5. **Code Objects (*.co)**: Pre-compiled assembly kernels for specific GPU architectures

Sources: [library/src/tensile_host.cpp:320-512](), [library/src/tensile_host.cpp:654-915]()

## Type Conversions and Problem Construction

### rocBLAS to Tensile Type Mapping

```mermaid
graph LR
    subgraph "rocBLAS Types"
        rb_half["rocblas_half"]
        rb_bf16["rocblas_bfloat16"]
        rb_fc["rocblas_float_complex"]
        rb_dc["rocblas_double_complex"]
        rb_int8["int8_t"]
        rb_prim["float, double, int32_t"]
    end
    
    subgraph "Tensile Types"
        t_half["Tensile::Half"]
        t_bf16["Tensile::BFloat16"]
        t_fc["std::complex&lt;float&gt;"]
        t_dc["std::complex&lt;double&gt;"]
        t_int8["int8_t"]
        t_prim["float, double, int32_t"]
    end
    
    rb_half --> t_half
    rb_bf16 --> t_bf16
    rb_fc --> t_fc
    rb_dc --> t_dc
    rb_int8 --> t_int8
    rb_prim --> t_prim
```

The type mapping is handled by the `rocblas_to_tensile_type` template and `tensile_datatype` variable templates:

**Type Mapping Table:**

| rocBLAS Type | Tensile Type | Tensile::DataType |
|--------------|--------------|-------------------|
| `rocblas_half` | `Tensile::Half` | `Tensile::DataType::Half` |
| `rocblas_bfloat16` | `Tensile::BFloat16` | `Tensile::DataType::BFloat16` |
| `float` | `float` | `Tensile::DataType::Float` |
| `double` | `double` | `Tensile::DataType::Double` |
| `rocblas_float_complex` | `std::complex<float>` | `Tensile::DataType::ComplexFloat` |
| `rocblas_double_complex` | `std::complex<double>` | `Tensile::DataType::ComplexDouble` |
| `int8_t` | `int8_t` | `Tensile::DataType::Int8` |
| `int32_t` | `int32_t` | `Tensile::DataType::Int32` |

Sources: [library/src/tensile_host.cpp:150-214]()

### Problem Construction Process

The `ConstructTensileProblem()` function transforms rocBLAS parameters into Tensile's representation:

**1. Tensor Descriptor Creation**

For matrix A (similar process for B, C, D):
```
If trans_a != none:
    TensorDescriptor a = {
        datatype: Tensile_Ti,
        sizes: [k, m, batch_count],
        strides: [row_stride_a, col_stride_a, batch_stride_a],
        offset: buffer_offset_a
    }
Else:
    TensorDescriptor a = {
        datatype: Tensile_Ti,
        sizes: [m, k, batch_count],
        strides: [row_stride_a, col_stride_a, batch_stride_a],
        offset: buffer_offset_a
    }
```

**2. Free and Bound Index Setup**

Tensile uses index notation for contractions:
- **Free indices**: Output dimensions (M and N)
- **Bound indices**: Summation dimension (K)

```
freeIndex[0] = {isA: true, c: 0, d: 0, i: (trans_a ? 1 : 0)}
freeIndex[1] = {isA: false, c: 1, d: 1, i: (trans_b ? 0 : 1)}
boundIndex[0] = {a: (trans_a ? 0 : 1), b: (trans_b ? 1 : 0)}
```

**3. Additional Problem Properties**

- **High-Precision Accumulate (HPA)**: Set when `sizeof(Tc) > sizeof(Ti)`
- **Beta value category**: `rocblas_internal_value_category(*beta)` determines if beta is zero, one, or arbitrary
- **Deterministic mode**: Set from `handle->atomics_mode`
- **Batch mode**: `strided_batch` flag
- **Performance metric**: From handle or flags
- **Math mode**: XF32 acceleration for float types
- **Alpha restriction**: Determines if alpha is zero, one, or arbitrary
- **C equals D predicate**: Optimization hint when `C == D`

**4. Workspace Size Calculation**

The workspace size is rounded to multiples of `HPA_GSU_WORKSPACE_SIZE_GRANULARITY` (256 bytes) to reduce fragmentation:
```cpp
size_t workspace_size = 
    is_size_query ? ~size_t{0} :
    (handle->get_available_workspace() / 256) * 256;
```

Sources: [library/src/tensile_host.cpp:320-512](), [library/src/tensile_host.cpp:216-218]()

### Input Preparation

`GetTensileInputs()` prepares the actual data pointers and scalar values:

```mermaid
graph TD
    prepare["GetTensileInputs()"] --> cast_pointers["Cast pointers to Tensile types:<br/>Ti* → Tensile_Ti*<br/>To* → Tensile_To*"]
    cast_pointers --> set_matrices["Set matrix pointers:<br/>inputs.a, inputs.b<br/>inputs.c, inputs.d"]
    set_matrices --> set_batch{"Batched operation?"}
    set_batch -->|Yes| set_batch_ptrs["Set batch pointer arrays:<br/>inputs.batchA, inputs.batchB<br/>inputs.batchC, inputs.batchD"]
    set_batch -->|No| set_workspace["Set workspace pointer:<br/>inputs.ws = handle->gsu_workspace"]
    set_batch_ptrs --> set_workspace
    
    set_workspace --> copy_alpha{"k > 0?"}
    copy_alpha -->|Yes| copy_alpha_val["AlphaBeta::copy(&inputs.alpha, alpha)"]
    copy_alpha -->|No| zero_alpha["memset(&inputs.alpha, 0)"]
    copy_alpha_val --> copy_beta["AlphaBeta::copy(&inputs.beta, beta)"]
    zero_alpha --> copy_beta
```

The `AlphaBeta` helper class handles copying scalar values between rocBLAS and Tensile types using `memcpy()` with compile-time type checking to ensure sizes match.

Sources: [library/src/tensile_host.cpp:517-567](), [library/src/tensile_host.cpp:303-315]()

## Complete GEMM Execution Flow

```mermaid
graph TD
    api_call["rocblas_gemm_ex()"] --> validate["rocblas_gemm_ex_arg_check()"]
    validate --> valid_result{"Validation result"}
    
    valid_result -->|"invalid"| return_error["return error status"]
    valid_result -->|"success (quick return)"| return_success["return rocblas_status_success"]
    valid_result -->|"continue"| copy_scalars{"Pointer mode<br/>== device?"}
    
    copy_scalars -->|Yes| copy_to_host["rocblas_copy_alpha_beta_to_host_if_on_device()"]
    copy_scalars -->|No| template_call["rocblas_gemm_ex_template()"]
    copy_to_host --> template_call
    
    template_call --> check_gemv_use["rocblas_use_gemv_in_gemm()"]
    check_gemv_use --> use_gemv_decision{"Use GEMV?"}
    
    use_gemv_decision -->|Yes| gemv_path["GEMV Execution<br/>solution_index = -9"]
    use_gemv_decision -->|No| check_hipblaslt["handle->tryHipBLASLt(batched)"]
    
    check_hipblaslt --> use_hipblaslt_decision{"Use hipBLASLt?"}
    use_hipblaslt_decision -->|Yes| hipblaslt_path["hipBLASLt Execution<br/>solution_index > 0"]
    use_hipblaslt_decision -->|No| tensile_path["Tensile Execution<br/>solution_index < -100"]
    
    gemv_path --> return_status["return status"]
    hipblaslt_path --> return_status
    tensile_path --> return_status
```

This complete flow shows how a GEMM API call is processed from entry to execution, including all major decision points and the three possible execution backends.

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:173-205](), [library/src/blas_ex/rocblas_gemm_ex.hpp:207-327](), [library/src/blas_ex/rocblas_gemm_ex.hpp:70-170]()

---

# Page: Batched and Strided Batched GEMM

# Batched and Strided Batched GEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/gtest/gemm_batched_gtest.yaml](clients/gtest/gemm_batched_gtest.yaml)
- [clients/gtest/gemm_gtest.yaml](clients/gtest/gemm_gtest.yaml)
- [clients/gtest/gemm_strided_batched_gtest.yaml](clients/gtest/gemm_strided_batched_gtest.yaml)
- [clients/include/blas3/testing_gemm.hpp](clients/include/blas3/testing_gemm.hpp)
- [clients/include/blas3/testing_gemm_batched.hpp](clients/include/blas3/testing_gemm_batched.hpp)
- [clients/include/blas3/testing_gemm_strided_batched.hpp](clients/include/blas3/testing_gemm_strided_batched.hpp)
- [clients/include/blas_ex/testing_gemm_batched_ex.hpp](clients/include/blas_ex/testing_gemm_batched_ex.hpp)
- [clients/include/blas_ex/testing_gemm_ex.hpp](clients/include/blas_ex/testing_gemm_ex.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



## Overview

This document describes the batched and strided batched variants of General Matrix Multiply (GEMM) operations in rocBLAS. These variants enable efficient execution of multiple independent GEMM operations in a single API call, which is critical for applications performing many small or medium-sized matrix multiplications.

For information about the standard GEMM API and execution flow, see [GEMM API and Execution Flow](#3.1). For architecture-specific kernel optimizations, see [Architecture-Specific GEMM Tuning](#3.3).

**Scope**: This page covers the two batched GEMM variants (`rocblas_gemm_batched_ex` and `rocblas_gemm_strided_batched_ex`), their memory layouts, API structure, execution pipeline, and backend-specific considerations.

## Batched GEMM Concepts

Batched GEMM operations perform multiple independent matrix multiplications in a single function call:

```
For i = 0 to batch_count-1:
    D[i] = alpha * op(A[i]) * op(B[i]) + beta * C[i]
```

rocBLAS provides two batched variants that differ in how matrices are organized in memory:

| Variant | Memory Organization | Use Case |
|---------|-------------------|----------|
| **Batched GEMM** | Array of pointers to matrices | Non-contiguous matrices, flexible layouts |
| **Strided Batched GEMM** | Contiguous memory with fixed strides | Regular spacing, better cache locality |

Both variants share the same computational semantics but differ significantly in memory access patterns and performance characteristics.

Sources: [library/src/include/tensile_host.hpp:76-126](), [library/src/tensile_host.cpp:462-463]()

## API Functions

### rocblas_gemm_batched_ex

Performs batched GEMM using arrays of pointers to matrices:

```c
rocblas_status rocblas_gemm_batched_ex(
    rocblas_handle    handle,
    rocblas_operation trans_a,
    rocblas_operation trans_b,
    rocblas_int       m,
    rocblas_int       n,
    rocblas_int       k,
    const void*       alpha,
    const void*       a[],        // Array of pointers
    rocblas_datatype  a_type,
    rocblas_int       lda,
    const void*       b[],        // Array of pointers
    rocblas_datatype  b_type,
    rocblas_int       ldb,
    const void*       beta,
    const void*       c[],        // Array of pointers
    rocblas_datatype  c_type,
    rocblas_int       ldc,
    void*             d[],        // Array of pointers
    rocblas_datatype  d_type,
    rocblas_int       ldd,
    rocblas_int       batch_count,
    rocblas_datatype  compute_type,
    rocblas_gemm_algo algo,
    int32_t           solution_index,
    uint32_t          flags);
```

### rocblas_gemm_strided_batched_ex

Performs batched GEMM with fixed strides between consecutive matrices:

```c
rocblas_status rocblas_gemm_strided_batched_ex(
    rocblas_handle    handle,
    rocblas_operation trans_a,
    rocblas_operation trans_b,
    rocblas_int       m,
    rocblas_int       n,
    rocblas_int       k,
    const void*       alpha,
    const void*       a,          // Single pointer
    rocblas_datatype  a_type,
    rocblas_int       lda,
    rocblas_stride    stride_a,   // Stride between A matrices
    const void*       b,          // Single pointer
    rocblas_datatype  b_type,
    rocblas_int       ldb,
    rocblas_stride    stride_b,   // Stride between B matrices
    const void*       beta,
    const void*       c,          // Single pointer
    rocblas_datatype  c_type,
    rocblas_int       ldc,
    rocblas_stride    stride_c,   // Stride between C matrices
    void*             d,          // Single pointer
    rocblas_datatype  d_type,
    rocblas_int       ldd,
    rocblas_stride    stride_d,   // Stride between D matrices
    rocblas_int       batch_count,
    rocblas_datatype  compute_type,
    rocblas_gemm_algo algo,
    int32_t           solution_index,
    uint32_t          flags);
```

Sources: [library/src/blas_ex/rocblas_gemm_batched_ex.cpp:25](), [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp:25](), [clients/include/blas_ex/testing_gemm_batched_ex.hpp:30-226](), [clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp:30-225]()

## Memory Layout Comparison

### Batched GEMM Memory Layout

```mermaid
graph LR
    subgraph "Host_Memory"
        PtrArrayA["Pointer Array A[]<br/>a[0], a[1], ..., a[n-1]"]
        PtrArrayB["Pointer Array B[]<br/>b[0], b[1], ..., b[n-1]"]
    end
    
    subgraph "Device_Memory"
        A0["Matrix A[0]<br/>M×K"]
        A1["Matrix A[1]<br/>M×K"]
        An["Matrix A[n-1]<br/>M×K"]
        
        B0["Matrix B[0]<br/>K×N"]
        B1["Matrix B[1]<br/>K×N"]
        Bn["Matrix B[n-1]<br/>K×N"]
    end
    
    PtrArrayA -->|"a[0]"| A0
    PtrArrayA -->|"a[1]"| A1
    PtrArrayA -->|"a[n-1]"| An
    
    PtrArrayB -->|"b[0]"| B0
    PtrArrayB -->|"b[1]"| B1
    PtrArrayB -->|"b[n-1]"| Bn
```

**Batched GEMM Layout**: Pointer arrays for flexible, non-contiguous matrix placement

### Strided Batched GEMM Memory Layout

```mermaid
graph TB
    subgraph "Contiguous_Device_Memory"
        direction TB
        A0["Matrix A[0]<br/>offset: 0"]
        Gap1["stride_a bytes"]
        A1["Matrix A[1]<br/>offset: stride_a"]
        Gap2["stride_a bytes"]
        An["Matrix A[n-1]<br/>offset: (n-1)×stride_a"]
    end
    
    A0 --> Gap1
    Gap1 --> A1
    A1 --> Gap2
    Gap2 --> An
```

**Strided Batched GEMM Layout**: Contiguous memory with fixed stride offsets

Sources: [library/src/include/tensile_host.hpp:94-122](), [library/src/tensile_host.cpp:544-552]()

## RocblasContractionProblem Data Structure

The `RocblasContractionProblem` template structure unifies standard, batched, and strided batched GEMM operations:

```mermaid
graph TB
    subgraph "RocblasContractionProblem_Template"
        direction TB
        
        MatrixA["Matrix A Fields<br/>• const Ti* A<br/>• const Ti* const* batch_A<br/>• size_t batch_stride_a<br/>• size_t buffer_offset_a<br/>• size_t row_stride_a, col_stride_a"]
        
        MatrixB["Matrix B Fields<br/>• const Ti* B<br/>• const Ti* const* batch_B<br/>• size_t batch_stride_b<br/>• size_t buffer_offset_b<br/>• size_t row_stride_b, col_stride_b"]
        
        MatrixC["Matrix C Fields<br/>• const To* C<br/>• const To* const* batch_C<br/>• size_t batch_stride_c<br/>• size_t buffer_offset_c<br/>• size_t row_stride_c, col_stride_c"]
        
        MatrixD["Matrix D Fields<br/>• To* D<br/>• To* const* batch_D<br/>• size_t batch_stride_d<br/>• size_t buffer_offset_d<br/>• size_t row_stride_d, col_stride_d"]
        
        BatchControl["Batch Control<br/>• size_t batch_count<br/>• bool strided_batch"]
    end
    
    MatrixA --> BatchControl
    MatrixB --> BatchControl
    MatrixC --> BatchControl
    MatrixD --> BatchControl
```

**Field Usage by Variant**:

| Field | Standard GEMM | Batched GEMM | Strided Batched GEMM |
|-------|---------------|--------------|----------------------|
| `A`, `B`, `C`, `D` | Used | Not used | Used |
| `batch_A`, `batch_B`, `batch_C`, `batch_D` | Not used | Used | Not used |
| `batch_stride_*` | 0 | 0 | Used |
| `strided_batch` | false | false | true |
| `batch_count` | 1 | N | N |

Sources: [library/src/include/tensile_host.hpp:76-126](), [library/src/include/tensile_host.hpp:128-191]()

## Execution Pipeline

### Template-Based Dispatch

Both batched variants use the same `rocblas_gemm_ex_template` function with a compile-time `BATCHED` flag:

```mermaid
graph TD
    API_Call["API Function Called"]
    
    CheckBatched{"BATCHED<br/>template param?"}
    
    StandardPath["rocblas_gemm_ex_template<false><br/>• Single matrix pointers<br/>• batch_count = 1"]
    
    BatchedPath["rocblas_gemm_ex_template<true><br/>• Pointer arrays or strides<br/>• batch_count > 1"]
    
    ConstructProblem["Construct RocblasContractionProblem<br/>• Set A/B/C/D pointers<br/>• Set batch_A/B/C/D or strides<br/>• Set strided_batch flag"]
    
    BackendSelect{"Backend<br/>Selection"}
    
    HipBLASLt["hipBLASLt Path<br/>• Check stream capture<br/>• Disabled for batched in capture"]
    
    Tensile["Tensile Path<br/>• ConstructTensileProblem<br/>• Set strided_batch flag<br/>• Launch kernels"]
    
    API_Call --> CheckBatched
    CheckBatched -->|"false"| StandardPath
    CheckBatched -->|"true"| BatchedPath
    
    StandardPath --> ConstructProblem
    BatchedPath --> ConstructProblem
    
    ConstructProblem --> BackendSelect
    BackendSelect --> HipBLASLt
    BackendSelect --> Tensile
```

**Template Instantiation Flow**

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:172-205](), [library/src/blas_ex/rocblas_gemm_batched_ex.cpp:1-146](), [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp:1-126]()

### Tensile Problem Construction

The `ConstructTensileProblem` function maps `RocblasContractionProblem` to Tensile's problem representation:

```mermaid
graph LR
    subgraph "RocblasContractionProblem"
        RCP_batch_A["batch_A (batched)"]
        RCP_A["A (strided)"]
        RCP_stride_a["batch_stride_a"]
        RCP_strided_flag["strided_batch: bool"]
    end
    
    subgraph "Tensile_ContractionProblem"
        TP_inputs["TypedContractionInputs<br/>• a, b, c, d pointers<br/>• batchA, batchB, batchC, batchD<br/>• alpha, beta values"]
        TP_descriptors["TensorDescriptors<br/>• Sizes: m, n, k, batch_count<br/>• Strides: row, col, batch"]
        TP_batch_mode["setStridedBatched(bool)"]
    end
    
    RCP_batch_A --> TP_inputs
    RCP_A --> TP_inputs
    RCP_stride_a --> TP_descriptors
    RCP_strided_flag --> TP_batch_mode
```

**Key Mapping Operations**:

1. **Pointer Assignment** ([library/src/tensile_host.cpp:544-552]()):
   - Batched: `inputs.batchA = reinterpret_cast<Tensile_Ti const* const*>(prob.batch_A)`
   - Strided: `inputs.a = reinterpret_cast<const Tensile_Ti*>(prob.A)`

2. **Stride Configuration** ([library/src/tensile_host.cpp:356-403]()):
   - Set `batch_stride_a/b/c/d` in tensor descriptors
   - Used for address calculation: `base + batch_index * batch_stride`

3. **Batch Mode Flag** ([library/src/tensile_host.cpp:462-463]()):
   - `tensileProblem.setStridedBatched(prob.strided_batch)`
   - Controls Tensile's kernel selection

Sources: [library/src/tensile_host.cpp:320-512](), [library/src/tensile_host.cpp:518-567]()

## Backend Selection and Stream Capture

### hipBLASLt Batched Handling

The `tryHipBLASLt` method in `_rocblas_handle` includes special logic for batched operations:

```mermaid
graph TD
    CheckEnv{"ROCBLAS_USE_HIPBLASLT<br/>env variable set?"}
    
    CheckArch{"Default hipBLASLt<br/>architecture?<br/>gfx1200, gfx1201, gfx950"}
    
    CheckBatched{"batched<br/>parameter true?"}
    
    CheckCapture{"Stream in<br/>capture mode?"}
    
    EnableHBL["Enable hipBLASLt"]
    DisableHBL["Disable hipBLASLt<br/>Use Tensile"]
    
    CheckEnv -->|"Yes, =1"| CheckBatched
    CheckEnv -->|"Yes, =0"| DisableHBL
    CheckEnv -->|"No"| CheckArch
    
    CheckArch -->|"Yes"| CheckBatched
    CheckArch -->|"No"| DisableHBL
    
    CheckBatched -->|"true"| CheckCapture
    CheckBatched -->|"false"| EnableHBL
    
    CheckCapture -->|"Yes"| DisableHBL
    CheckCapture -->|"No"| EnableHBL
```

**Stream Capture Constraint**: hipBLASLt batched dispatch performs synchronous memory copies, which are incompatible with CUDA/HIP graph capture. When a stream is in capture mode and the operation is batched, rocBLAS falls back to Tensile.

Sources: [library/src/include/handle.hpp:300-322](), [library/src/include/handle.hpp:277-285]()

## Batched GEMM Execution Path Comparison

```mermaid
graph TB
    subgraph "Batched_GEMM_batched_ex"
        B_API["rocblas_gemm_batched_ex"]
        B_Template["rocblas_gemm_ex_template<true>"]
        B_Problem["RocblasContractionProblem<br/>• batch_A/B/C/D set<br/>• strided_batch = false"]
        B_Tensile["Tensile Execution<br/>• inputs.batchA/B/C/D used<br/>• Batch-specific kernels"]
    end
    
    subgraph "Strided_Batched_GEMM_strided_batched_ex"
        S_API["rocblas_gemm_strided_batched_ex"]
        S_Template["rocblas_gemm_ex_template<true>"]
        S_Problem["RocblasContractionProblem<br/>• A/B/C/D set<br/>• batch_stride_* set<br/>• strided_batch = true"]
        S_Tensile["Tensile Execution<br/>• inputs.a/b/c/d used<br/>• Stride calculations<br/>• Strided-batch kernels"]
    end
    
    subgraph "Standard_GEMM_gemm_ex"
        G_API["rocblas_gemm_ex"]
        G_Template["rocblas_gemm_ex_template<false>"]
        G_Problem["RocblasContractionProblem<br/>• A/B/C/D set<br/>• batch_count = 1<br/>• strided_batch = false"]
        G_Tensile["Tensile Execution<br/>• inputs.a/b/c/d used<br/>• Single matrix kernels"]
    end
    
    B_API --> B_Template --> B_Problem --> B_Tensile
    S_API --> S_Template --> S_Problem --> S_Tensile
    G_API --> G_Template --> G_Problem --> G_Tensile
```

**Key Differences**:

| Aspect | Batched | Strided Batched | Standard |
|--------|---------|-----------------|----------|
| Template Parameter | `BATCHED=true` | `BATCHED=true` | `BATCHED=false` |
| Pointer Fields Used | `batch_A/B/C/D` | `A/B/C/D` | `A/B/C/D` |
| Stride Fields Used | None | `batch_stride_*` | None |
| `strided_batch` Flag | `false` | `true` | `false` |
| `batch_count` | N > 1 | N > 1 | 1 |
| Tensile Kernel Type | Batch kernels | Strided kernels | Standard kernels |

Sources: [library/src/blas_ex/rocblas_gemm_ex.cpp:25](), [library/src/blas_ex/rocblas_gemm_batched_ex.cpp:25](), [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp:25]()

## Performance Considerations

### Memory Access Patterns

**Batched GEMM** (`rocblas_gemm_batched_ex`):
- Requires pointer array dereferencing for each batch
- Flexible: matrices can be anywhere in memory
- Overhead: Additional memory accesses to read pointers
- Best for: Irregularly spaced matrices, pre-existing pointer arrays

**Strided Batched GEMM** (`rocblas_gemm_strided_batched_ex`):
- Direct address calculation: `base + batch_index * stride`
- Predictable memory access patterns
- Better cache locality when matrices are contiguous
- Best for: Regularly spaced matrices, tensor operations

### Workspace and Device Memory

Both batched variants share workspace management through the handle ([library/src/handle.cpp:374-408]()):

1. **Device Memory Size Query** ([library/src/handle.cpp:448-462]()):
   ```c
   rocblas_start_device_memory_size_query(handle);
   // Call batched GEMM function
   size_t size;
   rocblas_stop_device_memory_size_query(handle, &size);
   rocblas_set_device_memory_size(handle, size);
   ```

2. **Workspace Granularity** ([library/src/tensile_host.cpp:216-218]()):
   - Workspace sizes rounded to `HPA_GSU_WORKSPACE_SIZE_GRANULARITY` (256 bytes)
   - Reduces fragmentation in Tensile solution cache

Sources: [library/src/handle.cpp:374-408](), [library/src/handle.cpp:448-462](), [library/src/tensile_host.cpp:216-218](), [library/src/tensile_host.cpp:422-427]()

## Testing and Validation

### Test Configuration Structure

YAML test files define batched test cases with specific stride configurations:

**Batched GEMM Tests** ([clients/gtest/gemm_batched_gtest.yaml:1-100]()):
- Uses `batch_count` parameter
- Tests various matrix sizes and leading dimensions
- No stride parameters (pointer arrays used)

**Strided Batched GEMM Tests** ([clients/gtest/gemm_strided_batched_gtest.yaml:1-100]()):
- Uses `stride_a`, `stride_b`, `stride_c`, `stride_d` parameters
- Tests include zero strides (overlapping matrices)
- Tests non-contiguous strides for padding

### Test Coverage Matrix

| Test Category | Regular GEMM | Batched | Strided Batched |
|---------------|--------------|---------|-----------------|
| Small matrices (M,N,K < 100) | ✓ | ✓ | ✓ |
| Medium matrices (100-1000) | ✓ | ✓ | ✓ |
| Large matrices (> 1000) | ✓ | ✓ | ✓ |
| Zero stride tests | N/A | N/A | ✓ |
| Non-contiguous strides | N/A | N/A | ✓ |
| Fortran API | ✓ | ✓ | ✓ |
| 64-bit indexing | ✓ | ✓ | ✓ |
| DeepBench workloads | ✓ | ✓ | ✓ |

Sources: [clients/gtest/gemm_batched_gtest.yaml:1-300](), [clients/gtest/gemm_strided_batched_gtest.yaml:1-300](), [clients/include/blas_ex/testing_gemm_batched_ex.hpp:1-650](), [clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp:1-650]()

## Solution Query APIs

Both batched variants support querying available Tensile solutions:

```c
// Query available solutions for batched GEMM
rocblas_status rocblas_gemm_batched_ex_get_solutions(
    rocblas_handle handle,
    // ... problem parameters ...
    rocblas_int* list_array,    // Output: solution indices
    rocblas_int* list_size);    // Output: number of solutions

// Query available solutions for strided batched GEMM  
rocblas_status rocblas_gemm_strided_batched_ex_get_solutions(
    rocblas_handle handle,
    // ... problem parameters ...
    rocblas_int* list_array,    // Output: solution indices
    rocblas_int* list_size);    // Output: number of solutions
```

These functions use `rocblas_gemm_ex_get_solutions_template<BATCHED>` internally with appropriate template parameters to query Tensile's solution library.

For detailed information on solution selection and performance tuning, see [Solution Selection and Query APIs](#3.4).

Sources: [library/src/blas_ex/rocblas_gemm_batched_ex.cpp:32-146](), [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp:32-126]()

---

# Page: Architecture-Specific GEMM Tuning

# Architecture-Specific GEMM Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bump_develop_version.sh](bump_develop_version.sh)
- [bump_release-staging_version.sh](bump_release-staging_version.sh)
- [clients/CMakeLists.txt](clients/CMakeLists.txt)
- [clients/benchmarks/CMakeLists.txt](clients/benchmarks/CMakeLists.txt)
- [clients/cmake/FindROCmSMI.cmake](clients/cmake/FindROCmSMI.cmake)
- [clients/gtest/CMakeLists.txt](clients/gtest/CMakeLists.txt)
- [clients/samples/CMakeLists.txt](clients/samples/CMakeLists.txt)
- [install.sh](install.sh)
- [library/CMakeLists.txt](library/CMakeLists.txt)
- [library/src/CMakeLists.txt](library/src/CMakeLists.txt)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8B8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8B8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8F8B8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8F8B8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8B8B8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8B8B8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8F8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8F8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_SB.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_SB.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_SB.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_SB.yaml)
- [tensile_tag.txt](tensile_tag.txt)

</details>



## Purpose and Scope

This document details how the rocBLAS library implements architecture-specific optimizations for General Matrix Multiplication (GEMM) operations. It explains the tuning parameters, configuration files, and mechanisms used to achieve optimal performance across different AMD GPU architectures. For information about the overall GEMM implementation, see [GEMM Operations](#3) and for information about extended precision GEMM, see [Extended Precision GEMM](#3.1).

## Overview of Architecture-Specific Tuning

rocBLAS achieves high performance across diverse GPU architectures by utilizing architecture-specific tuning configurations. These configurations define optimal kernel parameters for each combination of:

- GPU architecture (e.g., MI100, MI200, RDNA3)
- GEMM operation variant (transposed vs non-transposed)
- Data type combination (e.g., fp16, bf16, fp32)
- Problem size characteristics

The tuning system is primarily implemented through Tensile, a performance-oriented code generator that creates highly optimized kernels for specific hardware targets.

```mermaid
flowchart TD
    subgraph "Architecture-Specific Tuning System"
        TensileYAML["Tensile YAML\nTuning Configurations"]
        TensileGenerator["Tensile Code Generator"]
        OptimizedKernels["Architecture-Specific\nOptimized Kernels"]
        
        TensileYAML -->|"Defines optimal\nparameters"| TensileGenerator
        TensileGenerator -->|"Generates"| OptimizedKernels
    end
    
    subgraph "rocBLAS Runtime"
        GEMMDispatcher["GEMM Dispatcher"]
        ProblemAnalysis["Problem Analysis"]
        KernelSelection["Kernel Selection Logic"]
        
        GEMMDispatcher --> ProblemAnalysis
        ProblemAnalysis --> KernelSelection
        KernelSelection -->|"Selects optimal kernel"| OptimizedKernels
    end
    
    APICall["rocBLAS GEMM API Call"] --> GEMMDispatcher
    OptimizedKernels --> Execution["Kernel Execution"]
```

*Diagram: Architecture-Specific GEMM Tuning System Overview*

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_SB.yaml

## Tuning Configuration Files

Tensile uses YAML configuration files to store optimized parameters for each architecture and operation type. These files follow a specific naming convention that encodes their purpose:

```
<architecture>_Cijk_<matrixLayout>_<dataTypeCode>.yaml
```

For example:
- `aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml`: Configuration for gfx942 architecture with A transposed, B not transposed, using half precision with high precision accumulation (HHS_BH)
- `aquavanjaram942_Cijk_Ailk_Bjlk_BBS_BH.yaml`: Configuration for gfx942 with neither matrix transposed, using BF16 precision with high precision accumulation (BBS_BH)

### File Organization

The configuration files are organized in directories by architecture and generation method:

```mermaid
flowchart TD
    TensileLogic["library/src/blas3/Tensile/Logic/"]
    TensileLogic --> AsmFull["asm_full/"]
    TensileLogic --> Archive["archive/"]
    TensileLogic --> AsmCi["asm_ci/"]
    
    AsmFull --> ArchDirs["Architecture-specific\ndirectories"]
    Archive --> LegacyArchs["Legacy architecture\nconfigurations"]
    
    ArchDirs --> Vega20["vega20/"]
    ArchDirs --> MI100["mi100/"]
    ArchDirs --> MI200["mi200/"]
    ArchDirs --> Aqua["aquavanjaram942X/"]
    
    Aqua --> AquaFiles["Tuning files for gfx942\n(e.g., aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml)"]
    Vega20 --> VegaFiles["Tuning files for gfx906\n(e.g., vega20_Cijk_Ailk_Bljk_SB.yaml)"]
```

*Diagram: Organization of Architecture-Specific Tuning Files*

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml
- library/src/blas3/Tensile/Logic/archive/vega20_Cijk_Ailk_Bljk_SB.yaml
- library/src/blas3/Tensile/Logic/asm_ci/vega20_Cijk_Ailk_Bljk_SB.yaml

## Anatomy of Tuning Configuration Files

Each YAML configuration file contains a hierarchical structure defining:

1. Architecture information (name, device IDs)
2. Problem type definition (data types, matrix layouts)
3. Multiple solution candidates with different parameter sets
4. Performance characteristics for each solution

Here's a breakdown of key sections in these files:

```
- Architecture and device information
- Problem type definition
  - Matrix layouts
  - Data types
  - Precision settings
- Solution candidates
  - Memory access parameters
  - Tiling parameters
  - Thread allocation
  - Prefetch settings
  - Loop control
```

### Example YAML Structure

```yaml
- {MinimumRequiredVersion: 4.36.0}
- aquavanjaram942                     # Architecture
- {Architecture: gfx942, IsAPU: 0}    # Hardware details
- [Device 74a1]                       # Device IDs
- AllowNoFreeDims: false
  AssignedDerivedParameters: true
  Batched: true
  ComplexConjugateA: false
  ComplexConjugateB: false
  DataType: 4                         # Data type code (e.g., 4=half)  
  HighPrecisionAccumulate: true       # Use higher precision for accumulation
  IndexAssignmentsA: [3, 0, 2]        # Matrix layout for A
  IndexAssignmentsB: [3, 1, 2]        # Matrix layout for B
  TransposeA: true                    # A is transposed
  TransposeB: false                   # B is not transposed
- - Solution 1 parameters...          # First solution candidate
  - Solution 2 parameters...          # Second solution candidate
    ...
```

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:1-60
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml:1-60

## Key Tuning Parameters

The solution candidates within each YAML file contain numerous parameters that affect performance. The following table outlines the most critical parameters that vary between architectures:

| Parameter Category | Examples | Description |
|-------------------|----------|-------------|
| Matrix Instruction | MatrixInstruction, MIBlock, MIWaveTile | Hardware-specific matrix operation configuration |
| Tile Sizes | MacroTile0, MacroTile1, ThreadTile | Work division across compute units and threads |
| Memory Access | GlobalLoadVectorWidth, LocalReadVectorWidth | Vector width for memory operations |
| Prefetching | PrefetchGlobalRead, PrefetchLocalRead | Prefetch distance for hiding memory latency |
| Unrolling | DepthU, InnerUnroll, LoopUnroll | Loop unrolling factors |
| Work Group | WorkGroup, WorkGroupMapping | Thread organization parameters |
| Scheduling | ScheduleGlobalRead, ScheduleIterAlg | Instruction scheduling strategies |

### Architecture-Specific Matrix Instruction Parameters

Different GPU architectures support different matrix instruction capabilities, which are reflected in the tuning parameters:

```mermaid
flowchart LR
    subgraph "Matrix Instruction Parameters"
        direction TB
        MI["MatrixInstruction:\n[M, N, K, B]"]
        MFMA["MFMA_BF16_1K:\nSpecial BF16 mode"]
        MIArch["MIArchVgpr:\nRegister allocation strategy"]
        MIBlock["MIBlock:\nBlock dimensions"]
        MIWaveGroup["MIWaveGroup:\nWave organization"]
    end
    
    subgraph "Hardware Architectures"
        direction TB
        GFX9["GFX9 (Vega)"]
        GFX10["GFX10 (RDNA)"]
        GFX11["GFX11 (RDNA3)"]
        GFX90A["GFX90A (MI100)"]
        GFX942["GFX942 (MI300/Aqua)"]
    end
    
    GFX9 --> MI
    GFX10 --> MI
    GFX11 --> MI
    GFX90A --> MI
    GFX942 --> MI
    GFX942 --> MFMA
```

*Diagram: Matrix Instruction Parameters by Architecture*

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:98-99, 163-175
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml:97-99, 163-176

## Tile Sizing and Work Distribution

One of the most critical aspects of architecture-specific tuning is the tile size configuration. This determines how the matrix multiplication workload is divided among compute units and threads.

```mermaid
flowchart TD
    subgraph "Tile Hierarchy"
        MacroTile["MacroTile\n(Per Work Group)"]
        ThreadTile["ThreadTile\n(Per Thread)"]
        MITile["MatrixInstruction Tile\n(Hardware execution unit)"]
        
        MacroTile --> ThreadTile
        ThreadTile --> MITile
    end
    
    subgraph "Implementation Parameters"
        MT0["MacroTile0/MacroTileA\ne.g., 256"]
        MT1["MacroTile1/MacroTileB\ne.g., 256"]
        
        TT0["ThreadTile0\ne.g., 32"]
        TT1["ThreadTile1\ne.g., 8"]
        
        MI["MatrixInstruction\ne.g., [32, 32, 8, 1]"]
        
        MT0 --> TT0
        MT1 --> TT1
        TT0 --> MI
        TT1 --> MI
    end
```

*Diagram: Tile Size Hierarchy and Work Distribution*

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:173-176, 303-311
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml:173-176, 302-313

### Example Tile Size Configurations

The optimal tile sizes vary significantly across architectures:

| Architecture | Typical MacroTile Values | Typical ThreadTile Values | Matrix Instruction Format |
|--------------|--------------------------|---------------------------|---------------------------|
| GFX942 (MI300) | 256x256, 256x224, 128x128 | 32x8, 16x14, 16x4 | [32, 32, 8, 1], [16, 16, 16, 1] |
| GFX906 (Vega20) | 128x16, 64x32, 32x32 | 8x2, 4x8, 4x4 | N/A (pre-MFMA architecture) |

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:173-176, 303-311
- library/src/blas3/Tensile/Logic/archive/vega20_Cijk_Alik_Bljk_SB.yaml:106-110, 176-180

## Memory Access Patterns

Memory access patterns are critical for GEMM performance and vary based on architecture capabilities:

```mermaid
flowchart TD
    subgraph "Memory Hierarchy"
        Global["Global Memory"]
        LDS["Local Data Share (LDS)"]
        Registers["Vector Registers"]
        
        Global -->|"GlobalLoad\nParameters"| LDS
        LDS -->|"LocalRead\nParameters"| Registers
        Registers -->|"Computation"| Result["Computation Result"]
        Result -->|"Store\nParameters"| Global
    end
    
    subgraph "Tuning Parameters"
        GLV["GlobalLoadVectorWidth"]
        LRV["LocalReadVectorWidth"]
        PG["PrefetchGlobalRead"]
        PL["PrefetchLocalRead"]
        NSO["NonTemporalC/D"]
        SSO["StoreSyncOpt"]
        
        GLV --> Global
        LRV --> LDS
        PG --> Global
        PL --> LDS
        NSO --> Global
        SSO --> Global
    end
```

*Diagram: Memory Access Pattern Parameters*

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:103-114, 142-154, 195-199, 222-230
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml:107-117, 138-151, 196-201, 226-229

## Data Type and Precision Configurations

Different data types require different optimizations. The tuning files contain specific configurations for various data type combinations:

| File Pattern | Data Types | Description |
|--------------|------------|-------------|
| *_SB.yaml | Single precision (FP32) | Configurations for FP32 operations |
| *_HHS_BH.yaml | Half precision (FP16) | FP16 with high precision accumulation |
| *_BBS_BH.yaml | BF16 precision | BF16 with high precision accumulation |
| *_F8F8S_BH.yaml | FP8 precision | FP8 with high precision accumulation |

Special parameters for precision handling include:

- HighPrecisionAccumulate: Whether to use higher precision for accumulation
- MFMA_BF16_1K: Special instruction support for BF16
- DataType/DestDataType: Numeric codes indicating data types
- TPA/TPB: Tensor cast operations for mixed precision

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:12-18, 163-164
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml:12-18, 163-164

## Solution Selection Mechanism

The tuning files contain multiple solution candidates with different parameter combinations. At runtime, rocBLAS selects the optimal solution based on:

1. Hardware architecture detection
2. Problem characteristics (matrix dimensions, data types)
3. Performance heuristics

```mermaid
flowchart TD
    subgraph "Runtime Kernel Selection"
        ProblemAnalysis["Problem Analysis"]
        ArchDetect["Architecture Detection"]
        ValidSolutions["Valid Solution Filtering"]
        SolutionRanking["Solution Ranking"]
        KernelDispatch["Kernel Dispatch"]
        
        ProblemAnalysis --> ValidSolutions
        ArchDetect --> ValidSolutions
        ValidSolutions --> SolutionRanking
        SolutionRanking --> KernelDispatch
    end
    
    subgraph "Solution Validation Criteria"
        AssertionChecks["Assertion Checks:\n- Matrix size constraints\n- Dimension multiples\n- Summation size"]
        ProblemTypeMatch["Problem Type Match:\n- Data types\n- Transpose flags\n- Batch mode"]
        
        AssertionChecks --> ValidSolutions
        ProblemTypeMatch --> ValidSolutions
    end
```

*Diagram: Solution Selection Mechanism*

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:65-76, 281-290
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml:65-76, 286-296

## Performance Optimization Techniques

The tuning parameters implement several key optimization techniques that vary by architecture:

### Prefetching Strategies

Prefetching is used to hide memory latency by loading data before it's needed:

- PrefetchGlobalRead: Distance ahead to prefetch from global memory
- PrefetchLocalRead: Distance ahead to prefetch from LDS
- OptNoLoadLoop: Optimization for the no-load-loop case

### Loop Unrolling

Loop unrolling reduces branch overhead and increases instruction-level parallelism:

- DepthU: The unroll factor for the K dimension
- InnerUnroll: Additional unrolling within the K loop
- LoopUnroll: Total loop unroll amount
- LoopTail: Whether to handle non-multiple-of-unroll remainders

### Work Group Mapping

How work is distributed across compute units:

- WorkGroup: Dimensions of thread work groups
- WorkGroupMapping: Mapping between problems and compute units
- SubGroup0/1: Subdivisions within work groups

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:152-162, 222-230, 298-302, 325-327
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml:158-165, 226-229, 303-308, 334-335

## Architecture-Specific Optimizations

Different AMD GPU architectures have distinct optimization points:

### GFX942 (MI300/Aqua) Optimizations

- Utilizes larger matrix instruction tiles ([32,32,8,1] or [16,16,16,1])
- Special MFMA_BF16_1K support for BF16 operations
- Aggressive GlobalLoadVectorWidth values (4-8)
- Higher occupancy targets (MaxOccupancy: 40)
- Specialized WorkGroupMapping values (8, 16, 18, 24, 32)

### GFX906 (Vega20) Optimizations

- Pre-matrix-instruction architecture
- Smaller tile sizes
- Higher GlobalSplitU values for parallelism
- Different workgroup sizes and mappings
- Different prefetch distances

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:122-128, 166-189
- library/src/blas3/Tensile/Logic/archive/vega20_Cijk_Alik_Bljk_SB.yaml:52-76, 106-110

## Integration with rocBLAS

The architecture-specific tuning configurations are used by rocBLAS in the following workflow:

```mermaid
flowchart TD
    subgraph "GEMM API Entry Points"
        gemm["rocblas_gemm"]
        gemm_ex["rocblas_gemm_ex"]
        batched["rocblas_gemm_batched"]
        strided["rocblas_gemm_strided_batched"]
    end
    
    subgraph "Problem Type Detection"
        DTDispatch["Data Type Dispatch"]
        TransposeAnalysis["Transpose Flag Analysis"]
        BatchMode["Batch Mode Detection"]
    end
    
    subgraph "Solution Selection"
        ProblemHash["Problem Hash Generation"]
        CachedSolution["Solution Cache Lookup"]
        HeuristicSelection["Heuristic-based Selection"]
    end
    
    subgraph "Kernel Execution"
        KernelLaunch["Launch Selected Kernel"]
        PerformanceTracking["Performance Tracking"]
    end
    
    gemm --> DTDispatch
    gemm_ex --> DTDispatch
    batched --> DTDispatch
    strided --> DTDispatch
    
    DTDispatch --> TransposeAnalysis
    TransposeAnalysis --> BatchMode
    BatchMode --> ProblemHash
    
    ProblemHash --> CachedSolution
    CachedSolution --> HeuristicSelection
    HeuristicSelection --> KernelLaunch
    
    KernelLaunch --> PerformanceTracking
```

*Diagram: Integration of Tuning with rocBLAS GEMM Functions*

Sources:
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml
- library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml

## Conclusion

Architecture-specific GEMM tuning is a critical component of rocBLAS's performance optimization strategy. The tuning system uses detailed YAML configuration files to store optimal parameters for different GPU architectures, data types, and operation variants. These parameters control memory access patterns, thread organization, tile sizes, and other aspects that significantly impact performance.

The system allows rocBLAS to deliver near-optimal performance across AMD's diverse GPU product line while using a unified code base and API. As new GPU architectures are introduced, new tuning files can be added to support them without changing the core library code.

---

# Page: Solution Selection and Query APIs

# Solution Selection and Query APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/cmake/client-build-options.cmake](clients/cmake/client-build-options.cmake)
- [clients/common/gtest_helpers.cpp](clients/common/gtest_helpers.cpp)
- [clients/gtest/get_solutions_gtest.yaml](clients/gtest/get_solutions_gtest.yaml)
- [clients/gtest/multiheaded_gtest.cpp](clients/gtest/multiheaded_gtest.cpp)
- [clients/gtest/rocblas_gtest_main.cpp](clients/gtest/rocblas_gtest_main.cpp)
- [clients/gtest/rocblas_test.cpp](clients/gtest/rocblas_test.cpp)
- [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp)
- [clients/include/gtest_helpers.hpp](clients/include/gtest_helpers.hpp)
- [clients/include/rocblas_test.hpp](clients/include/rocblas_test.hpp)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_ex_kernels.cpp](library/src/blas_ex/rocblas_gemm_ex_kernels.cpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/hipblaslt_host.cpp](library/src/hipblaslt_host.cpp)
- [library/src/include/definitions.hpp](library/src/include/definitions.hpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/hipblaslt_host.hpp](library/src/include/hipblaslt_host.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



This document describes the beta APIs for querying available GEMM solutions and selecting specific kernel implementations for performance tuning. These APIs allow users to discover which optimized kernels can solve a given GEMM problem and explicitly request execution with a particular solution.

For general GEMM execution and backend selection, see [GEMM API and Execution Flow](#3.1). For architecture-specific kernel configurations, see [Architecture-Specific GEMM Tuning](#3.3).

## Purpose and Scope

The solution query APIs provide programmatic access to rocBLAS's kernel selection mechanism. They enable:

- **Discovery**: Enumerate all available solutions that can solve a specific GEMM problem
- **Type-based querying**: Find all solutions supporting particular data types without specifying a complete problem
- **Performance tuning**: Select and benchmark individual kernel implementations
- **Reproducibility**: Specify exact kernel implementations across different runs

These APIs are designated as beta features and require defining `ROCBLAS_BETA_FEATURES_API` to access them.

Sources: [library/src/blas_ex/rocblas_gemm_ex.cpp:32-146](), [library/include/rocblas/internal/rocblas-beta.h]()

## Solution Index Numbering Scheme

### Index Ranges

rocBLAS uses a partitioned integer space to identify different solution sources:

```mermaid
graph TD
    IndexSpace["Solution Index Integer Space"]
    DefaultRange["0, -1<br/>Default Solution<br/>c_rocblas_default_solution"]
    ReservedRange["-2 to -10<br/>Reserved<br/>c_rocblas_solutions_reserved"]
    SourceFallback["-2<br/>rocBLAS Source Fallback<br/>c_rocblas_source_solution"]
    TensileRange["< -10<br/>Tensile Solutions<br/>Negative 1-based indices"]
    HipBLASLtRange["> 0<br/>hipBLASLt Solutions<br/>Positive 1-based indices"]
    
    IndexSpace --> DefaultRange
    IndexSpace --> ReservedRange
    IndexSpace --> TensileRange
    IndexSpace --> HipBLASLtRange
    
    ReservedRange --> SourceFallback
```

**Solution Index Interpretation**

| Index Value | Meaning | Helper Function |
|------------|---------|----------------|
| `0` or `-1` | Use default solution (backend-selected optimal) | `rocblas_default_solution_index()` |
| `-2` | Force rocBLAS source implementation | `c_rocblas_source_solution` |
| `-3` to `-10` | Reserved for future use | - |
| `< -10` | Tensile solution (converted from 0-based Tensile index) | `rocblas_tensile_index()` |
| `> 0` | hipBLASLt solution (1-based index) | `rocblas_hipblaslt_index()` |

The conversion between rocBLAS indices and backend indices is handled internally. Tensile solutions use negative indices to avoid collision with hipBLASLt's positive indices.

Sources: [library/src/include/definitions.hpp:31-34](), [library/src/include/tensile_host.hpp:56-70]()

## Query API Functions

### Primary Query Functions

```mermaid
graph LR
    UserCode["User Application"]
    
    GetSol["rocblas_gemm_ex_get_solutions()"]
    GetBatched["rocblas_gemm_batched_ex_get_solutions()"]
    GetStrided["rocblas_gemm_strided_batched_ex_get_solutions()"]
    GetByType["rocblas_gemm_ex_get_solutions_by_type()"]
    
    Template["rocblas_gemm_ex_get_solutions_template&lt;BATCHED&gt;()"]
    
    GetSol --> Template
    GetBatched --> Template
    GetStrided --> Template
    
    GetByType --> Template
    
    UserCode --> GetSol
    UserCode --> GetBatched
    UserCode --> GetStrided
    UserCode --> GetByType
    
    Template --> Backend["Backend Solution Query"]
```

**Function Signatures**

All query functions share a similar signature pattern:

```c
rocblas_status rocblas_gemm_ex_get_solutions(
    rocblas_handle    handle,
    rocblas_operation trans_a,
    rocblas_operation trans_b,
    rocblas_int       m, n, k,
    const void*       alpha,
    const void*       a, rocblas_datatype a_type, rocblas_int lda,
    const void*       b, rocblas_datatype b_type, rocblas_int ldb,
    const void*       beta,
    const void*       c, rocblas_datatype c_type, rocblas_int ldc,
    void*             d, rocblas_datatype d_type, rocblas_int ldd,
    rocblas_datatype  compute_type,
    rocblas_gemm_algo algo,
    uint32_t          flags,
    rocblas_int*      list_array,  // Output: solution indices
    rocblas_int*      list_size    // In/Out: array size / actual count
);
```

**Query Modes**

The `list_array` and `list_size` parameters control query behavior:

| `list_array` | `list_size` | Behavior |
|-------------|------------|----------|
| `nullptr` | Valid pointer | Returns count of available solutions in `*list_size` |
| Valid pointer | Valid pointer | Fills array with up to `*list_size` solutions, returns actual count |

The returned array is padded with zeros beyond the actual solution count.

Sources: [library/src/blas_ex/rocblas_gemm_ex.cpp:32-56](), [library/src/blas_ex/rocblas_gemm_batched_ex.cpp:32-57](), [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp:32-61]()

### Type-Based Query Function

```c
rocblas_status rocblas_gemm_ex_get_solutions_by_type(
    rocblas_handle   handle,
    rocblas_datatype input_type,
    rocblas_datatype output_type,
    rocblas_datatype compute_type,
    uint32_t         flags,
    rocblas_int*     list_array,
    rocblas_int*     list_size
);
```

This function queries all solutions that support the specified type combination, regardless of problem dimensions. It constructs a dummy 4×4×4 GEMM problem internally to leverage the templated query infrastructure.

Sources: [library/src/blas_ex/rocblas_gemm_ex.cpp:148-199](), [library/src/blas_ex/rocblas_gemm_batched_ex.cpp:149-200]()

## Solution Selection in GEMM Execution

### Specifying Solution Index

All `gemm_ex` variants accept `algo` and `solution_index` parameters:

```c
rocblas_status rocblas_gemm_ex(
    /* ... standard GEMM parameters ... */
    rocblas_datatype  compute_type,
    rocblas_gemm_algo algo,
    int32_t           solution_index,  // Specifies which kernel to use
    uint32_t          flags
);
```

**Algorithm Parameter Values**

| `algo` Value | Behavior |
|-------------|----------|
| `rocblas_gemm_algo_standard` | Use default backend selection (ignores `solution_index`) |
| `rocblas_gemm_algo_solution_index` | Execute with specified `solution_index` |

**Flags for Solution Validation**

| Flag | Purpose |
|------|---------|
| `rocblas_gemm_flags_check_solution_index` | Validates solution index without execution |
| `rocblas_gemm_flags_none` | Normal execution (default) |

Sources: [library/src/blas_ex/rocblas_gemm_ex.hpp:202-205]()

### Integration with GEMM Execution Flow

```mermaid
graph TD
    GemmEx["rocblas_gemm_ex()"]
    ArgCheck["Argument Validation"]
    
    AlgoCheck{"algo ==<br/>solution_index?"}
    DefaultPath["Default Backend<br/>Selection"]
    
    IndexCheck{"solution_index<br/>value"}
    DefaultIndex["0 or -1<br/>Use Default"]
    TensileIndex["< -10<br/>Tensile Solution"]
    HipBLASLtIndex["> 0<br/>hipBLASLt Solution"]
    SourceIndex["-2<br/>Source Fallback"]
    
    TensileExec["runContractionProblem()<br/>with solution_index"]
    HipBLASLtExec["runContractionProblemHipBlasLT()<br/>with solution_index"]
    SourceExec["rocBLAS Source<br/>Implementation"]
    
    GemmEx --> ArgCheck
    ArgCheck --> AlgoCheck
    
    AlgoCheck -->|standard| DefaultPath
    AlgoCheck -->|solution_index| IndexCheck
    
    IndexCheck --> DefaultIndex
    IndexCheck --> TensileIndex
    IndexCheck --> HipBLASLtIndex
    IndexCheck --> SourceIndex
    
    DefaultIndex --> DefaultPath
    TensileIndex --> TensileExec
    HipBLASLtIndex --> HipBLASLtExec
    SourceIndex --> SourceExec
    
    DefaultPath --> TensileExec
```

Sources: [library/src/blas_ex/rocblas_gemm_ex_kernels.cpp:40-150](), [library/src/include/tensile_host.hpp:284-286]()

## Internal Implementation Flow

### Query Template Infrastructure

The internal implementation uses a templated approach to share logic across different GEMM variants:

```mermaid
graph TD
    PublicAPI["Public get_solutions APIs"]
    Template["rocblas_gemm_ex_get_solutions_template&lt;BATCHED&gt;()"]
    
    ArgCheck["rocblas_gemm_ex_arg_check()<br/>with get_solutions=true"]
    
    TypeDispatch["Type Dispatch<br/>Based on a_type, c_type, compute_type"]
    
    GetRocblasSol["getRocblasSolutions()"]
    GetAllSol["getAllSolutions()"]
    
    OptionCheck{"option"}
    
    PublicAPI --> Template
    Template --> ArgCheck
    ArgCheck --> TypeDispatch
    
    TypeDispatch --> GetRocblasSol
    
    GetRocblasSol --> OptionCheck
    
    OptionCheck -->|CAN_SOLVE| TensileSolve["Query Tensile:<br/>Can solve this problem?"]
    OptionCheck -->|MATCHES_TYPE| TensileType["Query Tensile:<br/>Matches types?"]
    
    GetRocblasSol --> GetAllSol
    GetAllSol --> HipBLASLtQuery["getAllSolutionsHipBlasLT()"]
    GetAllSol --> TensileQuery["Tensile solution query"]
    
    HipBLASLtQuery --> MergeResults["Merge and deduplicate<br/>solution indices"]
    TensileQuery --> MergeResults
```

**Query Options**

The internal `rocblas_tensile_get_solution_option` enum controls query behavior:

- `CAN_SOLVE`: Return solutions that can execute the specific problem
- `MATCHES_TYPE`: Return all solutions matching the type signature

Sources: [library/src/include/tensile_host.hpp:50-54](), [library/src/tensile_host.cpp:1300-1450]()

### Solution Query Flow in Tensile Backend

```mermaid
graph TD
    GetSolutions["getRocblasSolutions()"]
    
    BuildProblem["Construct<br/>RocblasContractionProblem"]
    BuildTensileProblem["ConstructTensileProblem()"]
    
    GetLibAdapter["get_library_and_adapter()"]
    Library["MasterSolutionLibrary"]
    Adapter["SolutionAdapter"]
    
    QueryType{"Query<br/>Option"}
    
    FindTopSol["library->findTopSolutions()"]
    GetMatching["Get all matching solutions<br/>from library"]
    
    ConvertIndices["Convert Tensile indices<br/>to rocBLAS indices<br/>offset by -c_rocblas_solutions_reserved - 1"]
    
    GetSolutions --> BuildProblem
    BuildProblem --> BuildTensileProblem
    BuildTensileProblem --> GetLibAdapter
    
    GetLibAdapter --> Library
    GetLibAdapter --> Adapter
    
    Library --> QueryType
    
    QueryType -->|CAN_SOLVE| FindTopSol
    QueryType -->|MATCHES_TYPE| GetMatching
    
    FindTopSol --> ConvertIndices
    GetMatching --> ConvertIndices
    
    ConvertIndices --> ReturnList["Return solution list<br/>to caller"]
```

**Index Conversion**

Tensile uses 0-based solution indices internally. rocBLAS converts these to negative indices:

```
rocblas_index = -(tensile_index + c_rocblas_solutions_reserved + 1)
```

For example:
- Tensile index 0 → rocBLAS index -11
- Tensile index 1 → rocBLAS index -12
- Tensile index 50 → rocBLAS index -61

Sources: [library/src/tensile_host.cpp:1350-1450](), [library/src/include/tensile_host.hpp:32-34]()

### Solution Query in hipBLASLt Backend

```mermaid
graph TD
    GetAllHBL["getAllSolutionsHipBlasLT()"]
    
    BuildProblem["Construct<br/>RocblasContractionProblem"]
    
    CheckBatched{"Batched<br/>variant?"}
    
    ConstructGemm["ConstructHipBlasLTGemm()"]
    ConstructGrouped["ConstructHipBlasLTGroupedGemm()"]
    
    GetHeuristic["gemm.algoGetHeuristic()<br/>with large request count"]
    
    ExtractIndices["Extract solution indices<br/>from heuristic results"]
    
    ConvertIndices["Convert to rocBLAS indices<br/>Positive 1-based"]
    
    GetAllHBL --> BuildProblem
    BuildProblem --> CheckBatched
    
    CheckBatched -->|No| ConstructGemm
    CheckBatched -->|Yes| ConstructGrouped
    
    ConstructGemm --> GetHeuristic
    ConstructGrouped --> GetHeuristic
    
    GetHeuristic --> ExtractIndices
    ExtractIndices --> ConvertIndices
    
    ConvertIndices --> ReturnList["Return solution list"]
```

hipBLASLt solutions use positive 1-based indices in the rocBLAS API. The internal hipBLASLt indices are 0-based, so:

```
rocblas_index = hipblaslt_index + 1
```

Sources: [library/src/hipblaslt_host.cpp:500-650]()

## Backend-Specific Solution Details

### Tensile Solution Library Structure

```mermaid
graph LR
    MasterLib["MasterSolutionLibrary"]
    
    ProblemType["Problem Type"]
    HardwarePred["Hardware Predicates<br/>gfx906, gfx90a, etc."]
    
    Solutions["Solution List"]
    Sol1["Solution 0<br/>KernelName, Parameters"]
    Sol2["Solution 1<br/>KernelName, Parameters"]
    SolN["Solution N<br/>KernelName, Parameters"]
    
    CodeObjects["Code Object Files<br/>*.co"]
    
    MasterLib --> ProblemType
    MasterLib --> HardwarePred
    
    ProblemType --> Solutions
    
    Solutions --> Sol1
    Solutions --> Sol2
    Solutions --> SolN
    
    Sol1 --> CodeObjects
    Sol2 --> CodeObjects
    SolN --> CodeObjects
```

The Tensile library is organized hierarchically:
1. **MasterSolutionLibrary**: Top-level container loaded from YAML/DAT files
2. **Problem Types**: Groups solutions by operation signature (data types, transpose, etc.)
3. **Hardware Predicates**: Filters solutions by GPU architecture
4. **Solutions**: Individual kernel implementations with performance characteristics
5. **Code Objects**: Compiled GPU assembly kernels

When querying solutions, Tensile filters by problem type and hardware, then returns ranked solutions based on predicted performance.

Sources: [library/src/tensile_host.cpp:574-636]()

### hipBLASLt Algorithm Selection

hipBLASLt provides solutions through its heuristic system:

```mermaid
graph TD
    Problem["GemmProblem"]
    Preference["GemmPreference<br/>Max workspace size"]
    
    AlgoGetHeuristic["gemm.algoGetHeuristic()"]
    
    InternalDB["hipBLASLt Internal<br/>Performance Database"]
    
    Heuristics["HeuristicResult List<br/>Ranked by performance"]
    
    Problem --> AlgoGetHeuristic
    Preference --> AlgoGetHeuristic
    
    AlgoGetHeuristic --> InternalDB
    InternalDB --> Heuristics
    
    Heuristics --> Extract["Extract algorithm indices"]
```

hipBLASLt ranks solutions based on:
- Predicted performance on target architecture
- Workspace memory requirements
- Data type and operation support

rocBLAS queries a large number of solutions and returns them as a list for user selection.

Sources: [library/src/hipblaslt_host.cpp:287-350]()

## Testing and Validation

### Test Infrastructure

```mermaid
graph TD
    TestFunc["testing_gemm_ex_get_solutions()"]
    
    QueryCount["Query solution count<br/>list_array=nullptr"]
    
    AllocArray["Allocate array<br/>size * 2"]
    
    QuerySubset["Query subset<br/>size / 2"]
    VerifySubset["Verify padding with 0"]
    
    QueryFull["Query full set<br/>size * 2"]
    VerifyPadding["Verify padding<br/>beyond actual size"]
    
    TestEachSol["Test each solution:<br/>Execute GEMM with<br/>rocblas_gemm_flags_check_solution_index"]
    
    TestDefaults["Test default indices<br/>0, -1"]
    
    QueryByType["Query solutions by type"]
    VerifySuperset["Verify type solutions<br/>⊇ problem solutions"]
    
    TestFunc --> QueryCount
    QueryCount --> AllocArray
    AllocArray --> QuerySubset
    QuerySubset --> VerifySubset
    
    VerifySubset --> QueryFull
    QueryFull --> VerifyPadding
    
    VerifyPadding --> TestEachSol
    TestEachSol --> TestDefaults
    TestDefaults --> QueryByType
    QueryByType --> VerifySuperset
```

**Test Validation Steps**

1. **Count Query**: Verify solution count can be retrieved
2. **Partial Query**: Request fewer solutions than available, verify proper truncation
3. **Oversized Query**: Request more solutions than available, verify zero padding
4. **Solution Validation**: Execute GEMM with each solution using `check_solution_index` flag
5. **Default Index Testing**: Verify indices 0 and -1 work as defaults
6. **Type Query Validation**: Ensure type-based query returns superset of problem-specific query

The test harness uses `sorted_unique_solutions()` to deduplicate and sort solution lists before comparison, as default solutions (0, -1) may appear multiple times.

Sources: [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp:29-185](), [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp:29-202](), [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp:29-201]()

### YAML Test Configuration

Test cases are defined in `get_solutions_gtest.yaml`:

```yaml
- name: gemm_ex_get_solutions
  category: pre_checkin
  function: gemm_ex_get_solutions
  M: 250
  N: 250
  K: 250
  transA_transB: *transA_transB_range
  precision: *real_precisions
```

Special test cases include:
- GEMV-like cases (M=1 or N=1) to verify degenerate problem handling
- Custom solution index testing using `solution_index: -2` to iterate through all solutions
- Type-based query testing across multiple data types

Sources: [clients/gtest/get_solutions_gtest.yaml:1-105]()

## Usage Examples

### Querying and Using Solutions

```c
// Query solution count
rocblas_int count;
rocblas_gemm_ex_get_solutions(handle, transA, transB, m, n, k,
    alpha, A, a_type, lda, B, b_type, ldb,
    beta, C, c_type, ldc, D, d_type, ldd,
    compute_type, algo, flags,
    nullptr, &count);

// Allocate and retrieve solutions
rocblas_int* solutions = malloc(count * sizeof(rocblas_int));
rocblas_gemm_ex_get_solutions(handle, transA, transB, m, n, k,
    alpha, A, a_type, lda, B, b_type, ldb,
    beta, C, c_type, ldc, D, d_type, ldd,
    compute_type, algo, flags,
    solutions, &count);

// Execute with specific solution
rocblas_gemm_ex(handle, transA, transB, m, n, k,
    alpha, A, a_type, lda, B, b_type, ldb,
    beta, C, c_type, ldc, D, d_type, ldd,
    compute_type,
    rocblas_gemm_algo_solution_index,
    solutions[0],  // Use first returned solution
    flags);
```

### Type-Based Solution Discovery

```c
// Find all FP32 solutions
rocblas_int count;
rocblas_gemm_ex_get_solutions_by_type(handle,
    rocblas_datatype_f32_r,  // input
    rocblas_datatype_f32_r,  // output
    rocblas_datatype_f32_r,  // compute
    flags, nullptr, &count);

rocblas_int* solutions = malloc(count * sizeof(rocblas_int));
rocblas_gemm_ex_get_solutions_by_type(handle,
    rocblas_datatype_f32_r, rocblas_datatype_f32_r, rocblas_datatype_f32_r,
    flags, solutions, &count);
```

Sources: [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp:119-180]()

---

# Page: BLAS Level 1 Operations

# BLAS Level 1 Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/benchmarks/client.cpp](clients/benchmarks/client.cpp)
- [clients/common/rocblas_arguments.cpp](clients/common/rocblas_arguments.cpp)
- [clients/common/rocblas_gentest.py](clients/common/rocblas_gentest.py)
- [clients/common/rocblas_parse_data.cpp](clients/common/rocblas_parse_data.cpp)
- [clients/gtest/blas1_gtest.yaml](clients/gtest/blas1_gtest.yaml)
- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/gtest/rocblas_gtest.yaml](clients/gtest/rocblas_gtest.yaml)
- [clients/include/cblas_interface.hpp](clients/include/cblas_interface.hpp)
- [clients/include/flops.hpp](clients/include/flops.hpp)
- [clients/include/rocblas.hpp](clients/include/rocblas.hpp)
- [clients/include/rocblas_arguments.hpp](clients/include/rocblas_arguments.hpp)
- [clients/include/rocblas_common.yaml](clients/include/rocblas_common.yaml)
- [clients/include/rocblas_data.hpp](clients/include/rocblas_data.hpp)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [clients/include/rocblas_template.yaml](clients/include/rocblas_template.yaml)
- [clients/include/testing_ostream_threadsafety.hpp](clients/include/testing_ostream_threadsafety.hpp)
- [clients/include/type_dispatch.hpp](clients/include/type_dispatch.hpp)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/include/rocblas_ostream.hpp](library/src/include/rocblas_ostream.hpp)
- [library/src/include/tuple_helper.hpp](library/src/include/tuple_helper.hpp)
- [library/src/rocblas_ostream.cpp](library/src/rocblas_ostream.cpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)

</details>



BLAS Level 1 operations provide vector-vector computations with O(n) computational complexity. This page documents the complete set of Level 1 functions in rocBLAS, their API variants, supported data types, implementation structure, and testing infrastructure.

For matrix-vector operations (O(n²) complexity), see [BLAS Level 2 Operations](#5). For matrix-matrix operations (O(n³) complexity), see [BLAS Level 3 Operations](#6).

## Overview

BLAS Level 1 operations perform fundamental vector operations on 1-dimensional arrays. These operations are characterized by:

- **Linear computational complexity**: O(n) floating point operations
- **Memory-bound performance**: Typically limited by memory bandwidth rather than compute
- **High memory traffic to compute ratio**: Low arithmetic intensity
- **Simple data access patterns**: Strided vector access with increment parameters

rocBLAS implements the complete BLAS Level 1 specification with extensions for batched operations, 64-bit integer indexing, and mixed-precision arithmetic.

Sources: [library/include/internal/rocblas-functions.h:50-53](), [clients/include/flops.hpp:39-43]()

## Operation Categories

BLAS Level 1 operations are organized into four functional categories:

### Basic Vector Operations

| Operation | Mathematical Form | Description |
|-----------|------------------|-------------|
| `scal` | x := α·x | Scale vector by scalar |
| `copy` | y := x | Copy vector |
| `swap` | x ↔ y | Exchange two vectors |
| `axpy` | y := α·x + y | Scaled vector addition |

### Reduction Operations

| Operation | Mathematical Form | Description |
|-----------|------------------|-------------|
| `dot`/`dotc` | result := x·y | Dot product (conjugate for `dotc`) |
| `asum` | result := Σ\|x\| | Sum of absolute values |
| `nrm2` | result := \\|x\\|₂ | Euclidean norm |
| `iamax` | result := argmax\|x\| | Index of maximum absolute value |
| `iamin` | result := argmin\|x\| | Index of minimum absolute value |

### Rotation Operations

| Operation | Mathematical Form | Description |
|-----------|------------------|-------------|
| `rot` | Apply [c s; -s c] | Apply Givens rotation |
| `rotg` | Generate [c s] | Generate Givens rotation parameters |
| `rotm` | Apply modified rotation | Apply modified Givens rotation |
| `rotmg` | Generate modified rotation | Generate modified Givens parameters |

Sources: [clients/benchmarks/client.cpp:204-234](), [library/include/internal/rocblas-functions.h:55-373]()

## API Variant Expansion

Each BLAS Level 1 operation is systematically expanded across multiple API variants to support different use cases:

```mermaid
graph TB
    subgraph "Base Operation Example: scal"
        BaseOp["rocblas_sscal<br/>(n, alpha, x, incx)"]
    end
    
    subgraph "Batching Variants"
        Batched["rocblas_sscal_batched<br/>(n, alpha, x[], incx, batch_count)<br/>Array of pointers"]
        StridedBatched["rocblas_sscal_strided_batched<br/>(n, alpha, x, incx, stride_x, batch_count)<br/>Contiguous with stride"]
    end
    
    subgraph "64-bit Integer Variants"
        Base64["rocblas_sscal_64<br/>(int64_t n, alpha, x, int64_t incx)"]
        Batched64["rocblas_sscal_batched_64<br/>(int64_t n, ..., int64_t batch_count)"]
        StridedBatched64["rocblas_sscal_strided_batched_64<br/>(int64_t n, ..., int64_t batch_count)"]
    end
    
    subgraph "Fortran Bindings"
        FortranBase["rocblas_sscal_fortran<br/>ISO C binding wrapper"]
        Fortran64["rocblas_sscal_64_fortran<br/>64-bit Fortran wrapper"]
    end
    
    BaseOp --> Batched
    BaseOp --> StridedBatched
    BaseOp --> Base64
    
    Batched --> Batched64
    StridedBatched --> StridedBatched64
    
    BaseOp -.-> FortranBase
    Base64 -.-> Fortran64
    
    style BaseOp fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Batched fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StridedBatched fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [library/include/internal/rocblas-functions.h:78-373](), [clients/include/rocblas.hpp:166-262]()

### Variant Descriptions

**Standard variant**: Single vector operation
- Function signature: `rocblas_sscal(handle, n, alpha, x, incx)`
- Operates on one vector `x` with `n` elements and increment `incx`

**Batched variant**: Multiple independent operations with pointer array
- Function signature: `rocblas_sscal_batched(handle, n, alpha, x[], incx, batch_count)`
- `x[]` is a device array of `batch_count` device pointers
- Each pointer references an independent vector of size `n`
- Useful when vectors are not contiguously allocated

**Strided batched variant**: Multiple operations on contiguous memory
- Function signature: `rocblas_sscal_strided_batched(handle, n, alpha, x, incx, stride_x, batch_count)`
- Single device pointer `x` with `stride_x` elements between consecutive vectors
- More efficient when vectors can be allocated contiguously
- `stride_x` typically equals `n * incx` but can be larger for padding

**64-bit integer variants**: Support for large problem sizes exceeding 2³¹-1
- All dimension parameters use `int64_t` instead of `rocblas_int` (int32_t)
- Function names suffixed with `_64`
- Enable indexing beyond 2.1 billion elements
- See [64-bit Integer Support (ILP64)](#7.2) for implementation details

Sources: [library/include/internal/rocblas-functions.h:134-373](), [clients/include/rocblas.hpp:196-262]()

## Data Type Support

Each operation is instantiated for multiple numeric types using a prefix naming convention:

```mermaid
graph LR
    subgraph "Operation Template: scal"
        OpBase["scal(n, alpha, x, incx)"]
    end
    
    subgraph "Real Precision Types"
        SScal["rocblas_sscal<br/>float (32-bit)"]
        DScal["rocblas_dscal<br/>double (64-bit)"]
        HScal["rocblas_hscal (extended)<br/>rocblas_half (16-bit)"]
    end
    
    subgraph "Complex Types"
        CScal["rocblas_cscal<br/>rocblas_float_complex"]
        ZScal["rocblas_zscal<br/>rocblas_double_complex"]
        CsScal["rocblas_csscal<br/>complex vector, real scalar"]
        ZdScal["rocblas_zdscal<br/>complex vector, real scalar"]
    end
    
    subgraph "Extended Precision (EX APIs)"
        ScalEx["rocblas_scal_ex<br/>Mixed precision variants"]
    end
    
    OpBase --> SScal
    OpBase --> DScal
    OpBase --> HScal
    OpBase --> CScal
    OpBase --> ZScal
    OpBase --> CsScal
    OpBase --> ZdScal
    OpBase --> ScalEx
    
    style OpBase fill:#f9f9f9,stroke:#333,stroke-width:3px
```

### Type Prefix Convention

| Prefix | Data Type | C++ Type | Size |
|--------|-----------|----------|------|
| `s` | Single precision real | `float` | 32-bit |
| `d` | Double precision real | `double` | 64-bit |
| `c` | Single precision complex | `rocblas_float_complex` | 2×32-bit |
| `z` | Double precision complex | `rocblas_double_complex` | 2×64-bit |
| `h` | Half precision (extended) | `rocblas_half` | 16-bit |
| `bf` | BFloat16 (extended) | `rocblas_bfloat16` | 16-bit |
| `cs` | Complex vector, real scalar | `rocblas_float_complex`, `float` | Mixed |
| `zd` | Complex vector, real scalar | `rocblas_double_complex`, `double` | Mixed |

### Extended Precision APIs

Selected operations provide `_ex` variants for mixed-precision computation:

- **`axpy_ex`**: Mixed precision support for y := α·x + y
  - Supports combinations like half-precision vectors with float execution
  - Defined in [library/include/internal/rocblas-beta.h]()
  
- **`dot_ex`/`dotc_ex`**: Mixed precision dot products
  - Can accumulate in higher precision than input types
  - Example: half inputs with float accumulation
  
- **`nrm2_ex`**: Mixed precision norm computation
- **`rot_ex`**: Mixed precision rotations
- **`scal_ex`**: Mixed precision scaling

Sources: [library/include/internal/rocblas-functions.h:78-107](), [clients/include/rocblas.hpp:175-180](), [clients/include/rocblas_common.yaml:260-299]()

## Complete Operation Reference

### Diagram: BLAS Level 1 Operation Taxonomy

```mermaid
graph TB
    subgraph "BLAS Level 1 Operations"
        L1["Level 1<br/>Vector-Vector<br/>O(n) complexity"]
    end
    
    subgraph "Basic Vector Ops"
        Scal["scal: x := α·x<br/>32 function variants"]
        Copy["copy: y := x<br/>20 function variants"]
        Swap["swap: x ↔ y<br/>20 function variants"]
        Axpy["axpy: y := α·x + y<br/>24 function variants"]
    end
    
    subgraph "Reduction Ops"
        Dot["dot/dotc: x·y<br/>28 dot + 16 dotc variants"]
        Asum["asum: Σ|x|<br/>20 function variants"]
        Nrm2["nrm2: ||x||₂<br/>16 function variants"]
        Iamax["iamax: argmax|x|<br/>16 function variants"]
        Iamin["iamin: argmin|x|<br/>16 function variants"]
    end
    
    subgraph "Rotation Ops"
        Rot["rot: Givens rotation<br/>24 function variants"]
        Rotg["rotg: Generate rotation<br/>12 function variants"]
        Rotm["rotm: Modified rotation<br/>12 function variants"]
        Rotmg["rotmg: Generate modified<br/>12 function variants"]
    end
    
    L1 --> Scal
    L1 --> Copy
    L1 --> Swap
    L1 --> Axpy
    L1 --> Dot
    L1 --> Asum
    L1 --> Nrm2
    L1 --> Iamax
    L1 --> Iamin
    L1 --> Rot
    L1 --> Rotg
    L1 --> Rotm
    L1 --> Rotmg
    
    style L1 fill:#f9f9f9,stroke:#333,stroke-width:4px
```

Sources: [clients/benchmarks/client.cpp:205-234](), [library/include/internal/rocblas-functions.h:55-1200]()

### Scal (Scale Vector)

**Operation**: `x := α·x`

**Function Variants**:
```cpp
// Standard precision
rocblas_sscal(handle, n, alpha, x, incx)                    // float
rocblas_dscal(handle, n, alpha, x, incx)                    // double
rocblas_cscal(handle, n, alpha, x, incx)                    // complex float
rocblas_zscal(handle, n, alpha, x, incx)                    // complex double
rocblas_csscal(handle, n, alpha, x, incx)                   // complex vector, real scalar
rocblas_zdscal(handle, n, alpha, x, incx)                   // complex vector, real scalar

// Batched variants (add _batched suffix)
// Strided batched variants (add _strided_batched suffix)
// 64-bit variants (add _64 suffix to all above)
```

**Parameters**:
- `handle`: rocBLAS library context
- `n`: Number of elements in vector x
- `alpha`: Scalar multiplier (host or device pointer based on pointer mode)
- `x`: Device pointer to vector
- `incx`: Storage spacing between elements of x

**FLOP Count**: n multiplications (6n for complex-complex multiply)

Sources: [library/include/internal/rocblas-functions.h:55-132](), [clients/include/flops.hpp:126-150]()

### Copy (Copy Vector)

**Operation**: `y := x`

**Function Variants**:
```cpp
rocblas_scopy(handle, n, x, incx, y, incy)                  // float
rocblas_dcopy(handle, n, x, incx, y, incy)                  // double
rocblas_ccopy(handle, n, x, incx, y, incy)                  // complex float
rocblas_zcopy(handle, n, x, incx, y, incy)                  // complex double

// Batched and 64-bit variants follow same pattern
```

**Parameters**:
- `n`: Number of elements to copy
- `x`: Source vector (device pointer)
- `incx`: Storage spacing for x
- `y`: Destination vector (device pointer)
- `incy`: Storage spacing for y

Sources: [library/include/internal/rocblas-functions.h:375-448](), [clients/include/cblas_interface.hpp:132-156]()

### Axpy (Scaled Vector Addition)

**Operation**: `y := α·x + y`

**Function Variants**:
```cpp
rocblas_saxpy(handle, n, alpha, x, incx, y, incy)           // float
rocblas_daxpy(handle, n, alpha, x, incx, y, incy)           // double
rocblas_caxpy(handle, n, alpha, x, incx, y, incy)           // complex float
rocblas_zaxpy(handle, n, alpha, x, incx, y, incy)           // complex double
rocblas_haxpy(handle, n, alpha, x, incx, y, incy)           // half (extended)

// Extended precision: axpy_ex with mixed types
```

**FLOP Count**: 2n operations (8n for complex: 6 for multiply, 2 for add)

Sources: [library/include/internal/rocblas-functions.h:450-608](), [clients/include/flops.hpp:63-77]()

### Dot (Dot Product)

**Operation**: `result := x·y` (dot) or `result := x̄·y` (dotc, complex conjugate)

**Function Variants**:
```cpp
// Dot product (unconjugated)
rocblas_sdot(handle, n, x, incx, y, incy, result)           // float
rocblas_ddot(handle, n, x, incx, y, incy, result)           // double
rocblas_hdot(handle, n, x, incx, y, incy, result)           // half
rocblas_bfdot(handle, n, x, incx, y, incy, result)          // bfloat16
rocblas_cdotu(handle, n, x, incx, y, incy, result)          // complex (unconjugated)
rocblas_zdotu(handle, n, x, incx, y, incy, result)          // complex (unconjugated)

// Dot product (conjugated for complex)
rocblas_cdotc(handle, n, x, incx, y, incy, result)          // complex conjugate
rocblas_zdotc(handle, n, x, incx, y, incy, result)          // complex conjugate
```

**Parameters**:
- `result`: Scalar result (host or device pointer)
- Other parameters same as axpy

**FLOP Count**: 2n operations (8n for dot, 9n for dotc to include conjugation)

Sources: [library/include/internal/rocblas-functions.h:610-735](), [clients/include/flops.hpp:80-104]()

### Asum (Sum of Absolute Values)

**Operation**: `result := Σ|xᵢ|` (sum of |real| + |imag| for complex)

**Function Variants**:
```cpp
rocblas_sasum(handle, n, x, incx, result)                   // float
rocblas_dasum(handle, n, x, incx, result)                   // double
rocblas_scasum(handle, n, x, incx, result)                  // complex float -> float
rocblas_dzasum(handle, n, x, incx, result)                  // complex double -> double
```

**FLOP Count**: 2n for real (4n for complex)

Sources: [library/include/internal/rocblas-functions.h:737-835](), [clients/include/flops.hpp:46-60]()

### Nrm2 (Euclidean Norm)

**Operation**: `result := sqrt(Σ|xᵢ|²)`

**Function Variants**:
```cpp
rocblas_snrm2(handle, n, x, incx, result)                   // float
rocblas_dnrm2(handle, n, x, incx, result)                   // double
rocblas_scnrm2(handle, n, x, incx, result)                  // complex float -> float
rocblas_dznrm2(handle, n, x, incx, result)                  // complex double -> double
```

**FLOP Count**: 2n operations (8n for complex: 6 for |z|², 2 for accumulation)

Sources: [library/include/internal/rocblas-functions.h:837-935](), [clients/include/flops.hpp:107-123]()

### Iamax/Iamin (Index of Max/Min Absolute Value)

**Operation**: `result := argmax|xᵢ|` or `argmin|xᵢ|`

**Function Variants**:
```cpp
// Index of maximum absolute value
rocblas_isamax(handle, n, x, incx, result)                  // float
rocblas_idamax(handle, n, x, incx, result)                  // double
rocblas_icamax(handle, n, x, incx, result)                  // complex float
rocblas_izamax(handle, n, x, incx, result)                  // complex double

// Index of minimum absolute value
rocblas_isamin(handle, n, x, incx, result)                  // float
rocblas_idamin(handle, n, x, incx, result)                  // double
rocblas_icamin(handle, n, x, incx, result)                  // complex float
rocblas_izamin(handle, n, x, incx, result)                  // complex double
```

**Note**: Result is a 1-based index for compatibility with Fortran BLAS

Sources: [library/include/internal/rocblas-functions.h:937-1095](), [clients/include/cblas_interface.hpp:44-69]()

### Rotation Operations

**Rot (Apply Givens Rotation)**:
```cpp
// Apply rotation: [x; y] := [c s; -s c] * [x; y]
rocblas_srot(handle, n, x, incx, y, incy, c, s)             // float
rocblas_drot(handle, n, x, incx, y, incy, c, s)             // double
rocblas_crot(handle, n, x, incx, y, incy, c, s)             // complex, real cs
rocblas_zrot(handle, n, x, incx, y, incy, c, s)             // complex, real cs
rocblas_csrot(handle, n, x, incx, y, incy, c, s)            // complex, complex cs
rocblas_zdrot(handle, n, x, incx, y, incy, c, s)            // complex, complex cs
```

**FLOP Count**: 6n operations (4 muls, 1 add, 1 sub per element)

**Rotg (Generate Givens Rotation)**: Computes rotation parameters
**Rotm (Modified Rotation)**: Applies modified Givens rotation  
**Rotmg (Generate Modified Rotation)**: Generates modified parameters

Sources: [library/include/internal/rocblas-functions.h:1097-1200](), [clients/include/flops.hpp:153-202]()

## Implementation Architecture

### Source File Organization

```mermaid
graph TB
    subgraph "Public API Headers"
        FunctionsH["library/include/internal/<br/>rocblas-functions.h<br/>C API declarations"]
        TypesH["library/include/internal/<br/>rocblas-types.h<br/>Type definitions"]
        BetaH["library/include/internal/<br/>rocblas-beta.h<br/>Extended APIs (_ex)"]
    end
    
    subgraph "Template Interface"
        RocblasHPP["clients/include/<br/>rocblas.hpp<br/>Templated C++ wrappers"]
    end
    
    subgraph "Fortran Bindings"
        FortranModule["library/include/<br/>rocblas_module.f90<br/>Fortran interface module"]
        FortranHPP["clients/include/<br/>rocblas_fortran.hpp<br/>Fortran C++ wrappers"]
    end
    
    subgraph "Reference Implementation"
        CblasInterface["clients/include/<br/>cblas_interface.hpp<br/>CBLAS reference calls"]
    end
    
    subgraph "Testing Headers"
        CommonHeaders["clients/include/blas1/<br/>common_*.hpp<br/>(scal, copy, axpy, dot, etc.)"]
    end
    
    subgraph "Source Implementations"
        Blas1Src["library/src/blas1/<br/>Source kernel implementations"]
        Blas1Src64["library/src/src64/blas1/<br/>64-bit integer implementations"]
    end
    
    FunctionsH --> RocblasHPP
    FunctionsH --> FortranHPP
    BetaH --> RocblasHPP
    
    RocblasHPP --> CommonHeaders
    FortranModule --> FortranHPP
    
    CommonHeaders --> CblasInterface
    CommonHeaders --> Blas1Src
    
    Blas1Src --> Blas1Src64
    
    style FunctionsH fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Blas1Src fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [library/include/internal/rocblas-functions.h:1-53](), [clients/include/rocblas.hpp:1-43]()

### API Entry Point to Implementation Flow

```mermaid
graph TB
    subgraph "User Code"
        UserCall["Application calls<br/>rocblas_sscal(handle, n, alpha, x, incx)"]
    end
    
    subgraph "Public C API"
        CAPI["library/include/internal/<br/>rocblas-functions.h:78-79<br/>rocblas_sscal declaration"]
    end
    
    subgraph "Implementation Layer"
        ImplEntry["rocblas_sscal implementation<br/>Argument validation<br/>Quick return checks"]
        InternalCall["rocblas_internal_scal<br/>Template instantiation<br/>rocblas_internal_scal<float>"]
    end
    
    subgraph "Kernel Launch"
        LaunchKernel["rocblas_scal_template<br/>Select kernel configuration<br/>Launch HIP kernel"]
        DeviceKernel["scal_kernel<float><br/>GPU execution<br/>x[i] := alpha * x[i]"]
    end
    
    subgraph "Batched Variant Dispatch"
        BatchedEntry["rocblas_sscal_batched<br/>Additional batch validation"]
        BatchedInternal["Loop over batches or<br/>single batched kernel launch"]
    end
    
    UserCall --> CAPI
    CAPI --> ImplEntry
    ImplEntry --> InternalCall
    InternalCall --> LaunchKernel
    LaunchKernel --> DeviceKernel
    
    CAPI -.->|batched variant| BatchedEntry
    BatchedEntry -.-> BatchedInternal
    BatchedInternal -.-> InternalCall
    
    style UserCall fill:#f9f9f9,stroke:#333,stroke-width:3px
    style DeviceKernel fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [library/include/internal/rocblas-functions.h:78-79](), [clients/include/rocblas.hpp:166-181]()

## Testing Infrastructure

### Test Configuration System

BLAS Level 1 operations use a YAML-based test configuration system that generates test cases automatically:

**Test Organization**:
```
clients/gtest/blas1_gtest.yaml          # Master include file
├── include: asum_gtest.yaml            # asum test configurations
├── include: axpy_gtest.yaml            # axpy test configurations
├── include: copy_gtest.yaml            # copy test configurations
├── include: dot_gtest.yaml             # dot test configurations
├── include: iamax_iamin_gtest.yaml     # iamax/iamin configurations
├── include: nrm2_gtest.yaml            # nrm2 test configurations
├── include: rot_gtest.yaml             # rotation test configurations
├── include: scal_gtest.yaml            # scal test configurations
└── include: swap_gtest.yaml            # swap test configurations
```

Sources: [clients/gtest/blas1_gtest.yaml:1-11]()

### Test Generation Pipeline

```mermaid
graph LR
    subgraph "Test Definition"
        YAMLTests["YAML Test Files<br/>blas1/*_gtest.yaml<br/>Matrix sizes, types, parameters"]
        CommonYAML["rocblas_common.yaml<br/>Type definitions<br/>Common arguments"]
    end
    
    subgraph "Code Generation"
        GenTestPy["rocblas_gentest.py<br/>Parse YAML<br/>Expand parameter combinations"]
        BinaryData["Binary Test Data<br/>Arguments struct instances"]
    end
    
    subgraph "Test Execution"
        GTestMain["rocblas_gtest_main.cpp<br/>GTest initialization"]
        TestData["RocBLAS_TestData<br/>Read binary data<br/>Filter by category"]
        TypeDispatch["Type Dispatch<br/>rocblas_simple_dispatch<br/>Template selection"]
    end
    
    subgraph "Test Implementation"
        TestingFunc["testing_scal<T><br/>testing_axpy<T><br/>etc."]
        AllocMem["Allocate host/device memory<br/>Initialize test data"]
        CallRocBLAS["Call rocBLAS function<br/>Measure performance"]
        CallCBLAS["Call CBLAS reference<br/>Compute ground truth"]
        Validate["Compare results<br/>unit_check_general<br/>norm_check_general"]
    end
    
    YAMLTests --> GenTestPy
    CommonYAML --> GenTestPy
    GenTestPy --> BinaryData
    
    BinaryData --> GTestMain
    GTestMain --> TestData
    TestData --> TypeDispatch
    TypeDispatch --> TestingFunc
    
    TestingFunc --> AllocMem
    AllocMem --> CallRocBLAS
    CallRocBLAS --> CallCBLAS
    CallCBLAS --> Validate
    
    style YAMLTests fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Validate fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [clients/common/rocblas_gentest.py:1-479](), [clients/include/rocblas_common.yaml:421-458]()

### Common Test Arguments for BLAS Level 1

The test system defines standard argument patterns for Level 1 operations:

**Standard test arguments** (from [clients/include/rocblas_common.yaml:424-431]()):
```yaml
blas1_nan_common_args:
  N: [ 5 ]
  batch_count: [ 3 ]
  incx: [ 1, 2 ]
  incy: [ 2, 1 ]
  alpha: .NaN
  stride_scale: [ 1 ]
```

**Graph test arguments** (from [clients/include/rocblas_common.yaml:432-439]()):
```yaml
blas1_graph_test_common_args:
  N: [ 20000 ]
  batch_count: [ 3 ]
  incx: [ 1 ]
  incy: [ 1 ]
  alpha: [ 1 ]
  stride_scale: [ 1 ]
  graph_test: true
```

**Repeatability test arguments** (from [clients/include/rocblas_common.yaml:445-458]()):
```yaml
blas1_repeatability_common_args:
  N: [ -1, 0, 5, 10, 500, 1000, 1024, 1025, 7111, 10000, 33792 ]
  incx_incy: *blas1_repeatability_incx_incy
  batch_count: [2]
  stride_scale: [ 1 ]
  alpha: 0.5
  beta: 0.5
  initialization: hpl
  iters: 5
  pointer_mode_host: false
  devices: 4
  repeatability_check: true
  atomics_mode: 0
```

Sources: [clients/include/rocblas_common.yaml:424-458]()

## Benchmarking and Performance

### FLOP Counting

Each BLAS Level 1 operation has a defined FLOP count formula for performance measurement:

| Operation | Real Types | Complex Types | Note |
|-----------|-----------|---------------|------|
| `scal` | n | 6n | Complex-complex multiply is 6 ops |
| `axpy` | 2n | 8n | 6 for multiply, 2 for add |
| `dot` | 2n | 8n | Multiply-add per element |
| `dotc` | 2n | 9n | Additional conjugation |
| `asum` | 2n | 4n | Absolute value and sum |
| `nrm2` | 2n | 8n | Square, sum, sqrt |
| `rot` | 6n | 20n | 4 muls, 1 add, 1 sub per element |
| `copy` | 0 | 0 | Memory operation, no FLOPs |
| `swap` | 0 | 0 | Memory operation, no FLOPs |

**FLOP formula example for `scal`** (from [clients/include/flops.hpp:126-150]()):
```cpp
template <typename T>
constexpr double scal_gflop_count(int64_t n)
{
    return (1.0 * n) / 1e9;  // Real types: n multiplications
}

template <>
constexpr double scal_gflop_count<rocblas_float_complex, rocblas_float_complex>(int64_t n)
{
    return (6.0 * n) / 1e9;  // Complex multiply: (a+bi)(c+di) = 6 ops
}
```

Sources: [clients/include/flops.hpp:45-202]()

### Benchmark Execution

The `rocblas-bench` tool provides command-line performance measurement:

```bash
# Benchmark single precision scal
./rocblas-bench -f scal -r f32_r -n 1000000 --incx 1

# Benchmark batched double precision axpy
./rocblas-bench -f axpy_batched -r f64_r -n 100000 --incx 1 --incy 1 --batch_count 100

# Benchmark with different pointer modes
./rocblas-bench -f dot -r f32_r -n 1000000 --pointer_mode_host 1
```

**Benchmark implementation** dispatches to testing functions defined in `clients/include/blas1/common_*.hpp`:
- `common_scal.hpp`: scal operation testing
- `common_axpy.hpp`: axpy operation testing  
- `common_dot.hpp`: dot product testing
- `common_copy.hpp`: copy operation testing
- etc.

Sources: [clients/benchmarks/client.cpp:124-131](), [clients/benchmarks/client.cpp:205-234]()

## Performance Characteristics

### Memory Bandwidth Limitations

BLAS Level 1 operations are typically **memory-bound** rather than compute-bound:

**Arithmetic Intensity Analysis**:
- `scal`: 1 FLOP per element, 2 memory operations (read x, write x) → 0.5 FLOP/byte
- `axpy`: 2 FLOPs per element, 3 memory operations (read x, read/write y) → 0.5 FLOP/byte  
- `dot`: 2 FLOPs per element, 2 memory operations (read x, read y) → 1.0 FLOP/byte
- `copy`: 0 FLOPs, 2 memory operations → pure memory bandwidth

**Implication**: Performance is limited by memory bandwidth, not GPU compute capability. Achieving high efficiency requires:
1. Coalesced memory accesses
2. Proper use of `incx`/`incy` stride parameters
3. Batched operations to amortize kernel launch overhead
4. Large enough `n` to saturate memory bandwidth

### Batching Benefits

Batched and strided batched variants provide significant performance improvements:

1. **Reduced kernel launch overhead**: Single kernel launch for multiple operations
2. **Better memory locality**: Strided batched keeps data contiguous
3. **Increased parallelism**: Multiple independent operations execute concurrently
4. **Grid saturation**: More work to occupy all GPU compute units

**When to use batched operations**:
- Processing multiple small vectors (n < 10,000)
- Repeated operations on different data
- Parallel solve or decomposition algorithms

Sources: [clients/include/flops.hpp:45-202]()

## Extended Precision Operations

Selected BLAS Level 1 operations provide `_ex` extended APIs for mixed-precision computation:

### Scal_ex

Supports mixed precision scaling with different types for alpha, x, and execution:

**Supported type combinations** (from [clients/include/rocblas_common.yaml:276-299]()):
- Half precision: `alpha=half, x=half, compute=half`
- HPA (High Precision Accumulate): `alpha=half, x=half, compute=float`
- Mixed alpha: `alpha=float, x=half, compute=float`
- BFloat16 variants: `alpha=bf16, x=bf16, compute=float`

### Axpy_ex

Extended axpy supporting mixed precision combinations:

**Example combinations** (from [clients/include/rocblas_common.yaml:392-403]()):
```yaml
- { a_type: f16_r, b_type: f16_r, c_type: f16_r, compute_type: f32_r }  # HPA half
- { a_type: f32_r, b_type: f16_r, c_type: f16_r, compute_type: f32_r }  # Float alpha
- { a_type: bf16_r, b_type: bf16_r, c_type: bf16_r, compute_type: f32_r }  # HPA bfloat
```

### Dot_ex / Nrm2_ex / Rot_ex

Extended versions support:
- Higher precision accumulation than input types
- Mixed input/output types
- Optimized implementations for specific type combinations

Sources: [clients/include/rocblas_common.yaml:275-334](), [clients/benchmarks/client.cpp:556-697]()

## Usage Examples

### Basic Vector Scaling (scal)

```cpp
#include <rocblas/rocblas.h>

rocblas_handle handle;
rocblas_create_handle(&handle);

const int n = 1000000;
const float alpha = 2.5f;
float *d_x;  // Device vector
hipMalloc(&d_x, n * sizeof(float));

// Scale: x := 2.5 * x
rocblas_sscal(handle, n, &alpha, d_x, 1);

rocblas_destroy_handle(handle);
```

### Batched Operations

```cpp
// Batched scal: scale 100 independent vectors
const int batch_count = 100;
float **d_x_array;  // Array of device pointers
hipMalloc(&d_x_array, batch_count * sizeof(float*));

rocblas_sscal_batched(handle, n, &alpha, d_x_array, 1, batch_count);
```

### Strided Batched Operations

```cpp
// Strided batched: vectors stored contiguously with stride
const rocblas_stride stride_x = n;  // Vectors are contiguous
float *d_x_batch;  // Single allocation for all vectors
hipMalloc(&d_x_batch, n * batch_count * sizeof(float));

rocblas_sscal_strided_batched(handle, n, &alpha, d_x_batch, 1, stride_x, batch_count);
```

### 64-bit Integer Support

```cpp
// Large problem size exceeding 2^31 - 1
const int64_t n_large = 3000000000;  // 3 billion elements
double *d_x_large;
hipMalloc(&d_x_large, n_large * sizeof(double));

rocblas_dscal_64(handle, n_large, &alpha, d_x_large, 1);
```

## See Also

- [BLAS Level 2 Operations](#5) - Matrix-vector operations
- [BLAS Level 3 Operations](#6) - Matrix-matrix operations
- [Handle and Memory Management](#2.2) - Context and memory configuration
- [64-bit Integer Support (ILP64)](#7.2) - Large problem size support
- [Fortran Bindings](#7.1) - Fortran interface details
- [Testing Framework](#9) - Comprehensive testing infrastructure

Sources: [clients/benchmarks/client.cpp:199-323](), [clients/include/rocblas.hpp:166-578]()

---

# Page: BLAS Level 2 Operations

# BLAS Level 2 Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/blas2/rocblas_trsv.cpp](library/src/blas2/rocblas_trsv.cpp)
- [library/src/blas2/rocblas_trsv.hpp](library/src/blas2/rocblas_trsv.hpp)
- [library/src/blas2/rocblas_trsv_batched.cpp](library/src/blas2/rocblas_trsv_batched.cpp)
- [library/src/blas2/rocblas_trsv_kernels.cpp](library/src/blas2/rocblas_trsv_kernels.cpp)
- [library/src/blas2/rocblas_trsv_strided_batched.cpp](library/src/blas2/rocblas_trsv_strided_batched.cpp)
- [library/src/blas3/rocblas_trsm.cpp](library/src/blas3/rocblas_trsm.cpp)
- [library/src/blas3/rocblas_trsm.hpp](library/src/blas3/rocblas_trsm.hpp)
- [library/src/blas3/rocblas_trsm_batched.cpp](library/src/blas3/rocblas_trsm_batched.cpp)
- [library/src/blas3/rocblas_trsm_strided_batched.cpp](library/src/blas3/rocblas_trsm_strided_batched.cpp)
- [library/src/blas3/rocblas_trtri.cpp](library/src/blas3/rocblas_trtri.cpp)
- [library/src/blas3/rocblas_trtri.hpp](library/src/blas3/rocblas_trtri.hpp)
- [library/src/blas3/rocblas_trtri_batched.cpp](library/src/blas3/rocblas_trtri_batched.cpp)
- [library/src/blas3/trtri_trsm.hpp](library/src/blas3/trtri_trsm.hpp)
- [library/src/blas_ex/rocblas_trsv_inverse.hpp](library/src/blas_ex/rocblas_trsv_inverse.hpp)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)

</details>



## Introduction

BLAS Level 2 Operations involve matrix-vector operations with computational complexity of O(n²). In rocBLAS, these operations are implemented with various optimizations for AMD GPU architectures. This document covers the implementation details, optimizations, and usage patterns of BLAS Level 2 Operations in rocBLAS.

Key operations covered:

- GEMV: General Matrix-Vector multiplication
- SYMV/HEMV: Symmetric/Hermitian Matrix-Vector multiplication
- GER: General rank-1 update
- Batched and Strided Batched variants

For BLAS Level 1 Vector Operations, see [BLAS Level 1 Operations](#3), and for BLAS Level 3 Matrix-Matrix Operations, see [BLAS Level 3 Operations](#5).

Sources: [library/src/blas2/rocblas_gemv.hpp:23-133](), [library/src/blas2/rocblas_hemv_symv_kernels.cpp:79-87]()

## Overview of BLAS Level 2 Operations

BLAS Level 2 Operations primarily consist of matrix-vector operations. These operations have higher computational intensity than Level 1 operations but less than Level 3 operations. The following diagram shows the main Level 2 operations implemented in rocBLAS:

```mermaid
graph TD
    subgraph "BLAS Level 2 Operations"
        GEMV["GEMV: General Matrix-Vector Multiplication"]
        SYMV["SYMV: Symmetric Matrix-Vector Multiplication"]
        HEMV["HEMV: Hermitian Matrix-Vector Multiplication"]
        GER["GER: General Rank-1 Update"]
        TRSV["TRSV: Triangular Solve Vector"]
    end
    
    subgraph "Operation Variants"
        GEMV_N["Non-Transposed GEMV"]
        GEMV_T["Transposed GEMV"]
        GEMV_C["Conjugate-Transposed GEMV"]
        
        GEMV_Batched["GEMV Batched"]
        GEMV_Strided_Batched["GEMV Strided Batched"]
        
        GER_Batched["GER Batched"]
        GER_Strided_Batched["GER Strided Batched"]
    end
    
    GEMV --> GEMV_N
    GEMV --> GEMV_T
    GEMV --> GEMV_C
    GEMV --> GEMV_Batched
    GEMV --> GEMV_Strided_Batched
    
    GER --> GER_Batched
    GER --> GER_Strided_Batched
```

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:23-31](), [library/src/blas2/rocblas_gemv_batched.cpp:23-26](), [library/src/blas2/rocblas_gemv_strided_batched.cpp:23-26](), [library/src/blas2/rocblas_ger_batched.cpp:23-26](), [library/src/blas2/rocblas_ger_strided_batched.cpp:23-26]()

## GEMV (General Matrix-Vector Multiplication)

GEMV performs the operation:

```
y = alpha * op(A) * x + beta * y
```

where:
- A is an m×n matrix
- x is a vector
- y is a vector
- alpha and beta are scalars
- op(A) can be A, A^T (transpose of A), or A^H (conjugate transpose of A)

### GEMV Data Flow

The following diagram illustrates the data flow in GEMV operations:

```mermaid
graph LR
    A["Matrix A"] --> GEMV
    x["Vector x"] --> GEMV
    y1["Vector y\n(Input)"] --> GEMV
    
    subgraph "GEMV Operation"
        computation["y = alpha * op(A) * x + beta * y"]
    end
    
    GEMV --> y2["Vector y\n(Output)"]
    
    alpha["Scalar alpha"] --> GEMV
    beta["Scalar beta"] --> GEMV
```

Sources: [library/src/blas2/rocblas_gemv.hpp:34-55]()

### GEMV Implementation

rocBLAS implements GEMV with multiple specialized kernels optimized for different scenarios. The kernel selection depends on:

1. Operation type (normal, transpose, conjugate transpose)
2. Matrix dimensions and shape
3. GPU architecture
4. Data type
5. Atomics mode

The following diagram shows the high-level kernel selection process for GEMV:

```mermaid
flowchart TD
    Start["rocblas_gemv"] --> CheckArgs["Check Arguments"]
    CheckArgs --> QuickReturn{"M=0 or N=0?"}
    
    QuickReturn -->|"Yes"| Return["Return Success"]
    QuickReturn -->|"No"| CheckTransA{"TransA?"}
    
    CheckTransA -->|"None"| GEMVN["Non-Transposed GEMV"]
    CheckTransA -->|"Transpose"| GEMVT["Transposed GEMV"]
    CheckTransA -->|"ConjTranspose"| GEMVC["Conj-Transposed GEMV"]
    
    GEMVN --> CheckSmMN{"Small m&n,\nLarge Batch?"}
    CheckSmMN -->|"Yes"| GEMVN_SmMN["Small m&n Batched Kernel"]
    
    CheckSmMN -->|"No"| CheckSkinnyN{"Skinny Matrix?\nn<=128, m>=2048*n"}
    CheckSkinnyN -->|"Yes"| GEMVN_Skinny["Skinny Kernel"]
    
    CheckSkinnyN -->|"No"| CheckDoubleBuffered{"Square Matrix?\nArch Supported?"}
    CheckDoubleBuffered -->|"Yes"| GEMVN_DoubleBuf["Double-Buffered Kernel"]
    
    CheckDoubleBuffered -->|"No"| CheckArch{"Architecture?"}
    CheckArch -->|"GFX908, GFX906"| GEMVN_Arch["Architecture-Specific Kernel"]
    CheckArch -->|"Other"| GEMVN_Generic["Generic Kernel"]
    
    GEMVT --> CheckQMCPack{"Small m, Large Batch?"}
    CheckQMCPack -->|"Yes"| GEMVT_QMCPack["QMCPack Optimized Kernel"]
    
    CheckQMCPack -->|"No"| CheckWorkspace{"Workspace Available?\nSkinny n?"}
    CheckWorkspace -->|"Yes"| GEMVT_SkinnyN["Skinny n Kernel"]
    
    CheckWorkspace -->|"No"| CheckTDoubleBuffered{"Double Buffered\nSupported?"}
    CheckTDoubleBuffered -->|"Yes"| GEMVT_DoubleBuf["Double-Buffered Kernel"]
    
    CheckTDoubleBuffered -->|"No"| CheckTReduce{"Reduction Method?"}
    CheckTReduce -->|"Shared Mem"| GEMVT_Shared["Shared Memory Reduction"]
    CheckTReduce -->|"Warp"| GEMVT_Warp["Warp Reduction"]
```

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:118-761](), [library/src/blas2/gemv_device.hpp:116-834]()

#### Non-Transposed GEMV (GEMVN)

For non-transposed GEMV, rocBLAS provides the following specialized kernels:

1. **Small Matrix Kernel**: Optimized for matrices where both m and n are small (≤ 32) and batch count is large
   - Uses a thread block of dimensions 32 × 24 (rows × batch count)
   - Each thread processes multiple elements to maximize throughput

2. **Skinny Matrix Kernel**: Optimized for tall-skinny matrices (n ≤ 128, m ≥ 2048 × n)
   - Uses a thread block of dimensions 64 × 4 or 64 × 1 based on data type
   - Tuned for matrices with few columns but many rows

3. **Double-Buffered Kernel**: Optimized for square matrices (m = n) on specific architectures
   - Uses double-buffered loads to hide memory latency
   - Requires m to be a multiple of the warp size (64)
   - Enabled only when atomics are allowed

4. **Architecture-Specific Kernels**: Different optimizations for:
   - gfx908 (m, n ≤ 15000 for float, double, complex float; different threshold for complex double)
   - gfx906 (various thresholds based on data type and dimensions)
   - gfx90a, gfx942, gfx11xx, gfx12xx (optimized when m < 2 × n)

5. **Generic Kernel**: Fallback implementation for other cases
   - Uses a thread block of dimensions 64 × 16
   - Each thread processes multiple elements for better throughput

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:192-441](), [library/src/blas2/gemv_device.hpp:117-573]()

#### Transposed GEMV (GEMVT) and Conjugate-Transposed GEMV

For transposed and conjugate-transposed GEMV, rocBLAS provides:

1. **QMCPack Kernel**: Optimized for few rows (m ≤ 64) and large batch count (> 8)
   - Uses a thread block of 256 threads
   - Named after the Quantum Monte Carlo Package, which commonly uses this pattern

2. **Skinny n Kernel**: Optimized for matrices with many rows but few columns
   - Uses workspace memory for partial results
   - Requires availability of temporary workspace memory

3. **Double-Buffered Kernel**: Optimized for square matrices on gfx908 and gfx942
   - Uses double-buffered loads to hide memory latency
   - Requires atomics to be allowed

4. **Shared Memory Reduction Kernel**: Used for smaller matrices
   - Uses shared memory for efficient reduction operations
   - Better for float data type or when m or n is small

5. **Warp Reduction Kernel**: Used for larger matrices
   - Uses warp-level reduction operations for better performance
   - Two variants: 256 threads and 1024 threads per block

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:443-758](), [library/src/blas2/gemv_device.hpp:574-873]()

### Architecture-Specific Optimizations

rocBLAS includes thresholds and optimizations specific to different AMD GPU architectures:

| Architecture | GEMVN Optimizations | GEMVT Optimizations | Notes |
|--------------|---------------------|---------------------|-------|
| gfx90a (MI100) | Double-buffered loads for square matrices | Double-buffered loads for large matrices | Atomics required for double-buffered loads |
| gfx942 (MI200 Series) | Double-buffered loads with size thresholds | Double-buffered loads for large matrices | Different thresholds for single/double precision |
| gfx908 | Thread block size 32 × 16 for matrices ≤ 15000 | Double-buffered loads for matrices > specific thresholds | Different thresholds for complex data types |
| gfx906 | Thread block size 32 × 16 for specific matrix sizes | - | Special cases for double precision |
| gfx10xx, gfx11xx, gfx12xx | - | Warp reduction kernel preferred | Different thresholds for single precision |

Sources: [library/src/blas2/rocblas_level2_threshold.hpp:27-48](), [library/src/blas2/rocblas_gemv_kernels.cpp:175-188]()

## Batched and Strided Batched Operations

For processing multiple similar operations efficiently, rocBLAS provides batched and strided batched variants of GEMV.

### GEMV Batched

GEMV Batched performs multiple independent matrix-vector multiplications in a single call:

```mermaid
graph LR
    subgraph "Batch 0"
        A0["Matrix A[0]"]
        x0["Vector x[0]"]
        y0["Vector y[0]"]
    end
    
    subgraph "Batch 1"
        A1["Matrix A[1]"]
        x1["Vector x[1]"]
        y1["Vector y[1]"]
    end
    
    subgraph "Batch N-1"
        AN["Matrix A[N-1]"]
        xN["Vector x[N-1]"]
        yN["Vector y[N-1]"]
    end
    
    BatchedGEMV["GEMV Batched"] --> Output
    
    A0 --> BatchedGEMV
    x0 --> BatchedGEMV
    y0 --> BatchedGEMV
    
    A1 --> BatchedGEMV
    x1 --> BatchedGEMV
    y1 --> BatchedGEMV
    
    AN --> BatchedGEMV
    xN --> BatchedGEMV
    yN --> BatchedGEMV
    
    subgraph "Output"
        y0_out["Updated y[0]"]
        y1_out["Updated y[1]"]
        yN_out["Updated y[N-1]"]
    end
```

Each matrix A[i], vector x[i], and vector y[i] can have different memory addresses, which are passed as arrays of pointers.

Sources: [library/src/blas2/rocblas_gemv_batched.cpp:22-27](), [clients/include/blas2/testing_gemv_batched.hpp:31-40]()

### GEMV Strided Batched

GEMV Strided Batched is similar to GEMV Batched, but matrices and vectors are stored with fixed strides:

```
for i = 0 to batch_count-1
    y[y_offset + i*stride_y] = alpha * op(A[A_offset + i*stride_A]) * x[x_offset + i*stride_x] + beta * y[y_offset + i*stride_y]
```

This can be more efficient when the data is laid out with regular strides in memory.

Sources: [library/src/blas2/rocblas_gemv_strided_batched.cpp:22-27](), [clients/include/blas2/testing_gemv_strided_batched.hpp:31-40]()

## Other Level 2 Operations

Besides GEMV, rocBLAS implements other Level 2 operations:

### SYMV/HEMV

Symmetric/Hermitian Matrix-Vector multiplication computes:

```
y = alpha * A * x + beta * y
```

where A is symmetric (A = A^T) or Hermitian (A = A^H).

The implementation has optimizations for:
- Upper and lower triangular storage formats
- Different GPU architectures
- Double-buffered loads for specific matrix sizes

Sources: [library/src/blas2/rocblas_hemv_symv_kernels.cpp:88-142]()

### GER

General Rank-1 Update performs:

```
A = alpha * x * y^T + A
```

where x and y are vectors, and alpha is a scalar.

GER also has batched and strided batched variants for processing multiple operations efficiently.

Sources: [library/src/blas2/rocblas_ger_batched.cpp:22-27](), [library/src/blas2/rocblas_ger_strided_batched.cpp:22-27]()

## Testing and Performance

rocBLAS includes extensive testing for BLAS Level 2 operations, with:

- Unit tests for all operation variants
- Tests for different matrix sizes and shapes
- Tests for different data types
- Architecture-specific tests
- Batched and strided batched operation tests

The testing framework uses YAML-defined test configurations and supports both correctness and performance testing.

Sources: [clients/gtest/gemv_gtest.yaml:1-99](), [clients/include/blas2/testing_gemv.hpp:155-208](), [clients/include/blas2/testing_gemv_batched.hpp:31-196](), [clients/include/blas2/testing_gemv_strided_batched.hpp:31-296]()

## Performance Considerations

When using BLAS Level 2 Operations in rocBLAS, consider:

1. **Matrix Shape**: Different kernels are optimized for different matrix shapes:
   - Small square matrices (m, n ≤ 32) with large batch counts: use batched operations
   - Tall-skinny matrices (n ≤ 128, m ≥ 2048 × n): special optimizations available
   - Square matrices (m = n): can use double-buffered optimizations on supported hardware

2. **GPU Architecture**: Performance varies across AMD GPU architectures:
   - gfx90a, gfx942 (MI100, MI200 series): best performance with double-buffered kernels when applicable
   - gfx908, gfx906: different threshold values for optimal performance
   - gfx10xx, gfx11xx, gfx12xx: different optimizations for transposed operations

3. **Data Type**: Different data types have different optimal kernels:
   - Single precision (float): generally faster with shared memory reduction
   - Double precision (double): may prefer warp reduction for large matrices
   - Complex types: have specialized thresholds and implementations

4. **Batching**: For multiple similar operations:
   - Use GEMV batched when matrices and vectors are at different memory locations
   - Use GEMV strided batched when matrices and vectors have regular strides

5. **Atomics Mode**: Some optimizations (like double-buffered loads) require atomics to be allowed:
   - Set atomics mode to `rocblas_atomics_allowed` to enable these optimizations

Sources: [library/src/blas2/rocblas_level2_threshold.hpp:27-66](), [library/src/blas2/rocblas_gemv_kernels.cpp:271-283](), [clients/gtest/gemv_gtest.yaml:251-259]()

---

# Page: GEMV Implementation

# GEMV Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [clients/samples/example_solver_rocblas.cpp](clients/samples/example_solver_rocblas.cpp)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/blas3/Tensile/gemm_tensile.hpp](library/src/blas3/Tensile/gemm_tensile.hpp)
- [library/src/blas_ex/rocblas_gemm_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_batched_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.cpp](library/src/blas_ex/rocblas_gemm_ex.cpp)
- [library/src/blas_ex/rocblas_gemm_ex.hpp](library/src/blas_ex/rocblas_gemm_ex.hpp)
- [library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp](library/src/blas_ex/rocblas_gemm_strided_batched_ex.cpp)
- [library/src/handle.cpp](library/src/handle.cpp)
- [library/src/include/handle.hpp](library/src/include/handle.hpp)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/include/tensile_host.hpp](library/src/include/tensile_host.hpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)
- [library/src/tensile_host.cpp](library/src/tensile_host.cpp)

</details>



## Purpose and Scope

This document details the implementation of the General Matrix-Vector multiplication (GEMV) operations in the rocBLAS library. GEMV performs the operation `y = alpha*op(A)*x + beta*y`, where `A` is a matrix, `x` and `y` are vectors, and `alpha` and `beta` are scalars. 

The GEMV implementation serves two primary purposes in rocBLAS:
1. **Direct GEMV API**: Provides optimized matrix-vector multiplication through the Level 2 BLAS API
2. **GEMM Fallback**: Serves as a performance optimization for degenerate GEMM cases where M=1 or N=1, routing these matrix-vector operations to specialized GEMV kernels instead of general GEMM

This document covers the kernel selection logic, architecture-specific optimizations, special case handling, and the integration with GEMM operations for degenerate cases.

For information about other Level 2 BLAS operations, see the related pages in the BLAS Level 2 Operations section. For information about GEMM (matrix-matrix multiplication), see [GEMM Operations](#3).

## GEMV Operation Definition

GEMV computes a matrix-vector product with a general matrix. The operation is defined as:

```
y = alpha*op(A)*x + beta*y
```

Where:
- `op(A)` is either A, A^T (transpose), or A^H (conjugate transpose)
- `A` is an m×n matrix
- `x` and `y` are vectors
- `alpha` and `beta` are scalar values

### API Variants

**GEMV API Variants and Entry Points**

```mermaid
graph TD
    subgraph "Direct GEMV API"
        gemv["rocblas_sgemv/dgemv/cgemv/zgemv
        Single GEMV operation"]
        gemv_batched["rocblas_sgemv_batched/...
        Array of matrix pointers"]
        gemv_strided["rocblas_sgemv_strided_batched/...
        Regular stride between matrices"]
    end
    
    subgraph "Internal Entry Points"
        gemv --> internal_gemv["rocblas_internal_gemv_template"]
        gemv_batched --> internal_gemv
        gemv_strided --> internal_gemv
        
        internal_gemv --> launcher["rocblas_internal_gemv_launcher"]
    end
    
    subgraph "GEMM Fallback Path"
        gemm_ex["rocblas_gemm_ex_template"]
        check_degenerate{"rocblas_use_gemv_in_gemm
        M=1 or N=1?"}
        gemm_ex --> check_degenerate
        check_degenerate -->|"Yes"| internal_gemv_call["rocblas_internal_gemv_template
        with GEMM_EX_GEMV_SOLUTION_IDX=-9"]
        check_degenerate -->|"No"| tensile["Tensile GEMM kernels"]
    end
```

Sources: [library/src/blas2/rocblas_gemv.hpp:106-129](), [library/src/blas_ex/rocblas_gemm_ex.hpp:33](), [library/src/blas_ex/rocblas_gemm_ex.hpp:154-170]()

## Kernel Selection Logic

The GEMV implementation uses a sophisticated dispatch system to select the most efficient kernel based on multiple factors. This selection is primarily handled in the `rocblas_internal_gemv_launcher` function.

### Key Selection Factors

```mermaid
flowchart TD
    subgraph "GEMV Kernel Selection"
        Start["Input: m, n, transA, datatype, GPU arch"]
        
        CheckSpecial{"Special Cases?"}
        CheckSpecial -->|"m=0, n=0, or batch_count=0"| QuickReturn["Quick Return"]
        
        CheckSpecial -->|"Normal Case"| CheckTrans{"Operation Type?"}
        
        CheckTrans -->|"Non-Transposed"| NonTrans["Non-Transposed Kernels"]
        CheckTrans -->|"Transposed"| Trans["Transposed Kernels"]
        CheckTrans -->|"Conjugate Transposed"| ConjTrans["Conjugate Transposed Kernels"]
        
        NonTrans --> checkNonTransCase{"Matrix Size & GPU Arch?"}
        checkNonTransCase -->|"Small m & n with large batch"| SmMnBatched["SM_MN Batched Kernel"]
        checkNonTransCase -->|"Skinny matrix (n≤128, m≥2048*n)"| SkinnyKernel["Skinny Optimized Kernel"]
        checkNonTransCase -->|"Square matrix, atomics allowed, gfx90a/942"| DoubleBuffered["Double Buffered Kernel"]
        checkNonTransCase -->|"Other cases"| StandardKernel["Standard GEMV Kernel"]
        
        Trans --> checkTransCase{"Matrix Size & GPU Arch?"}
        checkTransCase -->|"m≤64, batch_count>8"| Qmcpack["QMCPack Kernel"]
        checkTransCase -->|"Skinny transposed"| SkinnyTrans["Skinny Transposed Kernel"]
        checkTransCase -->|"Square matrix, atomics allowed, gfx908/942"| DoubleBufferedT["Double Buffered Transposed"]
        checkTransCase -->|"gfx10/11/12 architecture"| WarpReduce["Warp Reduction Kernel"]
        checkTransCase -->|"Other cases"| ShMem["Shared Memory Kernel"]
    end
```

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:118-758]()

### Non-Transposed Kernel Selection

The selection of non-transposed kernels follows these criteria:

1. **Small Matrix-Small N Batched**: For problems where both m and n are small (≤32) but with a large batch count (≥256 for gfx90a, ≥1024 for gfx942)
2. **Skinny Matrix Optimization**: For tall, skinny matrices where n ≤ 128 and m ≥ 2048*n
3. **Double-Buffered Optimization**: For square matrices (m=n) where m is a multiple of the block size, atomics are allowed, and running on gfx90a/gfx942
4. **Architecture-Specific Optimizations**: Various cases for gfx908, gfx906, gfx90a, gfx942, gfx11xx and gfx12xx
5. **Default Case**: Standard implementation for other cases

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:191-442](), [library/src/blas2/rocblas_level2_threshold.hpp:27-48]()

### Transposed Kernel Selection

The selection of transposed kernels follows these criteria:

1. **QMCPack**: For matrices with few rows (m ≤ 64) and large batch count (> 8)
2. **Skinny Transposed**: For specialized tall, skinny matrices with a workspace buffer
3. **Double-Buffered Transposed**: For square matrices on gfx908/gfx942 with atomics allowed
4. **Warp Reduction**: For gfx10/11/12 architectures
5. **Shared Memory Reduction**: For float precision or when m or n is less than threshold
6. **Default Case**: Standard implementation for other cases

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:443-758](), [library/src/blas2/rocblas_level2_threshold.hpp:27-48]()

## Kernel Implementations

### Key Kernel Types

**GEMV Device Kernel Functions**

```mermaid
classDiagram
    class GEMVDeviceKernels {
        <<gemv_device.hpp>>
    }
    
    class NonTransposedKernels {
        +rocblas_gemvn_kernel~T~()
        +rocblas_gemvn_double_buffered_kernel~T~()
        +rocblas_gemvn_sm_mn_batched_kernel~T~()
    }
    
    class TransposedKernels {
        +rocblas_gemvt_kernel~T~()
        +rocblas_gemvt_warp_reduce_kernel~T~()
        +rocblas_gemvt_double_buffered_kernel~T~()
        +rocblas_gemvt_sn_kernel~T~()
        +rocblas_gemvtsm_kernel~T~()
    }
    
    class UtilityKernels {
        +rocblas_gemv_scal_kernel~T~()
    }
    
    GEMVDeviceKernels <|-- NonTransposedKernels
    GEMVDeviceKernels <|-- TransposedKernels
    GEMVDeviceKernels <|-- UtilityKernels
    
    note for NonTransposedKernels "Used when transA = rocblas_operation_none"
    note for TransposedKernels "Used when transA = rocblas_operation_transpose
    or rocblas_operation_conjugate_transpose"
    note for UtilityKernels "For scaling y by beta when alpha = 0"
```

Sources: [library/src/blas2/gemv_device.hpp:60-873]()

### Non-Transposed Kernels

#### Standard Non-Transposed Kernel

The standard non-transposed kernel (`rocblas_gemvn_kernel`) implements the GEMV operation through a thread block approach where each thread computes elements of the output vector. The implementation:

1. Uses a 2D thread block (DIM_X × DIM_Y threads)
2. Each thread loads and processes multiple elements
3. Uses shared memory for partial results
4. Supports different data types through templates
5. Has special handling for complex double precision

Sources: [library/src/blas2/gemv_device.hpp:321-487]()

#### Double-Buffered Non-Transposed Kernel

The double-buffered implementation (`rocblas_gemvn_double_buffered_kernel`) enhances memory access patterns:

1. Uses double-buffered reads to overlap computation and memory access
2. Each thread loads multiple elements and processes them
3. Uses shared memory for data reuse
4. Atomic adds for the final results
5. Optimized specifically for gfx90a and gfx942 architectures

Sources: [library/src/blas2/gemv_device.hpp:118-214](), [library/src/blas2/rocblas_gemv_kernels.cpp:271-353]()

### Transposed Kernels

#### Shared Memory Transposed Kernel

The shared memory transposed kernel (`rocblas_gemvt_kernel`) uses a reduction approach:

1. Each thread processes a partial sum for one output element
2. Uses shared memory to store partial sums
3. Performs a tree reduction to compute the final result
4. Optimized for cases where m or n is smaller than threshold value

Sources: [library/src/blas2/gemv_device.hpp:575-641]()

#### Warp Reduction Transposed Kernel

The warp reduction kernel (`rocblas_gemvt_warp_reduce_kernel`) uses warp-level reductions:

1. Divides work among threads in a warp
2. Uses warp shuffle operations for faster reduction
3. Particularly effective on RDNA architectures (gfx10xx, gfx11xx, gfx12xx)
4. More efficient than shared memory for large matrices

Sources: [library/src/blas2/gemv_device.hpp:644-708]()

#### Double-Buffered Transposed Kernel

Similar to the non-transposed version, uses double-buffering for memory access optimization but adapted for the transposed operation.

Sources: [library/src/blas2/gemv_device.hpp:216-313](), [library/src/blas2/rocblas_gemv_kernels.cpp:577-662]()

## Architecture-Specific Optimizations

rocBLAS's GEMV implementation includes specific optimizations for different AMD GPU architectures:

### Architecture Detection and Optimization 

```mermaid
flowchart LR
    subgraph "Architecture Optimization Path"
        Detect["Detect GPU Architecture"]
        Detect --> IsGCN{"Is GCN Architecture?"}
        IsGCN -->|"Yes (gfx908, gfx90a, gfx942)"| GCN["GCN-Specific Kernels"]
        IsGCN -->|"No"| IsRDNA{"Is RDNA Architecture?"}
        IsRDNA -->|"Yes (gfx10xx, gfx11xx, gfx12xx)"| RDNA["RDNA-Specific Kernels"]
        
        GCN --> GCNOpt["- Double-buffered loads
                        - Wave64 optimizations
                        - Matrix Cores utilization"]
        
        RDNA --> RDNAOpt["- Warp reduction (Wave32)
                          - Different thread block configs
                          - Memory access patterns"]
    end
```

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:177-187](), [library/src/blas2/rocblas_level2_threshold.hpp:27-48]()

### GCN Architecture (gfx908, gfx90a, gfx942)

1. **Double-Buffered Optimizations**: Special threshold values for m and n to determine when to use double-buffered kernels
2. **Wave64 Optimizations**: Optimizations that leverage the 64-thread wavefront size of GCN architectures
3. **Atomics**: Utilization of atomic operations when supported for better performance

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:271-404](), [library/src/blas2/rocblas_level2_threshold.hpp:27-48]()

### RDNA Architecture (gfx10xx/gfx11xx/gfx12xx)

1. **Warp Reduction**: Specialized kernels using warp reduction for transposed operations
2. **Wave32 Optimizations**: Optimizations specific to the 32-thread wavefront size of RDNA architectures
3. **Different Thresholds**: Architecture-specific thresholds for kernel selection

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:670-757](), [library/src/blas2/rocblas_level2_threshold.hpp:36-37]()

## Special Case Handling

### Skinny Matrix Optimization

For matrices where n ≤ 128 and m ≥ 2048*n, specialized kernels are used with custom block sizes and thread organization:

```mermaid
flowchart TD
    subgraph "Skinny Matrix Optimization"
        Skinny["Tall, Skinny Matrix
                n ≤ 128, m ≥ 2048*n"]
        Skinny --> NonTrans["Non-Transposed Case"]
        Skinny --> Trans["Transposed Case"]
        
        NonTrans --> NTImpl["- Custom block size (64×4)
                             - Thread coarsening
                             - Special memory access pattern"]
        
        Trans --> TImpl["- Uses workspace buffer
                         - Separate kernel for reduction
                         - Two-phase computation"]
    end
```

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:104-116](), [library/src/blas2/rocblas_gemv_kernels.cpp:234-268](), [library/src/blas2/rocblas_gemv_kernels.cpp:510-574]()

### Small Matrix with Large Batch Count

For problems where m and n are small (≤32) but batch count is large (≥256 for gfx90a, ≥1024 for gfx942), specialized batched kernels are used:

1. Uses a different thread organization (32×24)
2. Processes multiple matrices simultaneously
3. Optimized memory access pattern for small matrices

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:198-232](), [library/src/blas2/rocblas_level2_threshold.hpp:39-41]()

### QMCPack Specialized Kernel

For transposed matrices with m ≤ 64 and batch_count > 8:

1. Specialized kernel for quantum Monte Carlo package workloads
2. One thread block per batch for better occupancy
3. Optimized for small row counts

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:449-508](), [library/src/blas2/gemv_device.hpp:874-900]()

## Workspace Memory Management

Some GEMV variants (particularly for skinny transposed matrices) require temporary workspace memory:

```mermaid
flowchart TD
    subgraph "GEMV Workspace Management"
        WorkspaceCheck["Check if workspace needed"]
        WorkspaceCheck -->|"Skinny transposed matrix"| Need["Workspace Needed"]
        WorkspaceCheck -->|"Other cases"| NoNeed["No Workspace Needed"]
        
        Need --> SizeCalc["Calculate workspace size:
                           blocks * n * batch_count * sizeof(T)"]
        SizeCalc --> Alloc["Allocate workspace"]
        Alloc --> TwoPhase["Two-phase execution:
                            1. Compute partial results
                            2. Reduce partial results"]
        
        NoNeed --> Direct["Direct execution"]
    end
```

The workspace size calculation is handled by `rocblas_internal_gemv_kernel_workspace_size`:

1. Calculates the required size based on matrix dimensions, batch count, and data type
2. For skinny transposed matrices: `blocks * n * batch_count * sizeof(T)`
3. Zero for other cases

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:104-116](), [library/src/blas2/rocblas_gemv.hpp:30-32]()

## Performance Considerations

### Thread Block Configurations

Different thread block configurations are used for different kernels to optimize performance:

| Kernel Type | Thread Block Size | Notes |
|-------------|-------------------|-------|
| Standard non-transposed | 64×16 | Default case |
| Small matrix-small n batched | 32×24 | For m,n ≤ 32 with large batch count |
| Skinny non-transposed | 64×4 | For n ≤ 128, m ≥ 2048*n |
| Double-buffered non-transposed | 128×4/8 | For square matrices on gfx90a/942 |
| Standard transposed | 256 | With shared memory reduction |
| Warp reduction transposed | 1024 | For large matrices |
| QMCPack | 256×1 | One block per batch |

Sources: [library/src/blas2/rocblas_gemv_kernels.cpp:198-440](), [library/src/blas2/rocblas_gemv_kernels.cpp:449-757]()

### Kernel Selection Thresholds

Architecture-specific thresholds determine which kernel implementation to use:

| Architecture | Operation | Threshold | Purpose |
|--------------|-----------|-----------|---------|
| gfx908 | Non-transposed | 15000 | Thread block size |
| gfx906 | Non-transposed | 6000 | Thread block size |
| All | Transposed | 6000 | Double-buffered vs standard |
| gfx908 | Transposed | 7000 (float), 3000 (double) | Double-buffered lower threshold |
| gfx10/11/12 | Transposed | 4000 (float) | Shared memory vs warp reduction |

Sources: [library/src/blas2/rocblas_level2_threshold.hpp:27-48]()

## Testing Framework

The GEMV implementation includes comprehensive testing through:

```mermaid
flowchart TD
    subgraph "GEMV Testing Framework"
        YAMLConfig["YAML Test Configurations"]
        CodeTests["C++ Test Implementation"]
        
        YAMLConfig --> Categories["Test Categories:
                                   - Quick
                                   - Pre-checkin
                                   - Nightly
                                   - Stress"]
        
        Categories --> TestTypes["Test Types:
                                  - Bad arguments
                                  - Performance
                                  - Correctness
                                  - Special cases"]
        
        CodeTests --> BadArgTest["Bad argument detection"]
        CodeTests --> CorrectnessTest["Correctness validation"]
        CodeTests --> PerformanceTest["Performance measurement"]
    end
```

### Key Test Categories

1. **Bad Argument Tests**: Validate error handling for invalid inputs
2. **NaN Tests**: Verify proper handling of NaN values
3. **Matrix Size Tests**: Test various matrix dimensions:
   - Small matrices
   - Medium matrices
   - Large matrices
   - Skinny matrices
   - Double-buffered optimized cases
4. **Architecture Tests**: Tests for specific hardware features
5. **Batched Tests**: For batched and strided batched variants
6. **Multi-GPU/Multi-Thread Tests**: Verify correct behavior across multiple devices

Sources: [clients/gtest/gemv_gtest.yaml:1-717](), [clients/include/blas2/testing_gemv.hpp:1-398]()

## Integration with Other BLAS Operations

GEMV plays a key role within the overall BLAS operation hierarchy in rocBLAS:

```mermaid
graph TD
    subgraph "BLAS Level Hierarchy"
        L1["Level 1: Vector-Vector Operations"]
        L2["Level 2: Matrix-Vector Operations"]
        L3["Level 3: Matrix-Matrix Operations"]
        
        L1 --> L2
        L2 --> L3
        
        L2 --> GEMV[GEMV]
        L2 --> SYMV[SYMV/HEMV]
        L2 --> TRMV[TRMV]
        L2 --> GER[GER]
        
        GEMV --> SYMV
    end
```

The GEMV implementation shares components with other Level 2 BLAS operations:
- Reduction primitives used in transposed GEMV are also used in other operations
- Similar kernel selection logic patterns are used in SYMV/HEMV
- Detection of architecture features is unified across operations

Sources: [library/src/blas2/rocblas_hemv_symv_kernels.cpp:80-87](), [library/src/blas2/gemv_device.hpp:55-59]()

---

# Page: Triangular Solvers (TRSV)

# Triangular Solvers (TRSV)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/blas2/rocblas_trsv.cpp](library/src/blas2/rocblas_trsv.cpp)
- [library/src/blas2/rocblas_trsv.hpp](library/src/blas2/rocblas_trsv.hpp)
- [library/src/blas2/rocblas_trsv_batched.cpp](library/src/blas2/rocblas_trsv_batched.cpp)
- [library/src/blas2/rocblas_trsv_kernels.cpp](library/src/blas2/rocblas_trsv_kernels.cpp)
- [library/src/blas2/rocblas_trsv_strided_batched.cpp](library/src/blas2/rocblas_trsv_strided_batched.cpp)
- [library/src/blas3/rocblas_trsm.cpp](library/src/blas3/rocblas_trsm.cpp)
- [library/src/blas3/rocblas_trsm.hpp](library/src/blas3/rocblas_trsm.hpp)
- [library/src/blas3/rocblas_trsm_batched.cpp](library/src/blas3/rocblas_trsm_batched.cpp)
- [library/src/blas3/rocblas_trsm_strided_batched.cpp](library/src/blas3/rocblas_trsm_strided_batched.cpp)
- [library/src/blas3/rocblas_trtri.cpp](library/src/blas3/rocblas_trtri.cpp)
- [library/src/blas3/rocblas_trtri.hpp](library/src/blas3/rocblas_trtri.hpp)
- [library/src/blas3/rocblas_trtri_batched.cpp](library/src/blas3/rocblas_trtri_batched.cpp)
- [library/src/blas3/trtri_trsm.hpp](library/src/blas3/trtri_trsm.hpp)
- [library/src/blas_ex/rocblas_trsv_inverse.hpp](library/src/blas_ex/rocblas_trsv_inverse.hpp)

</details>



This document details the implementation of TRSV (TRiangular Solve Vector) operations in rocBLAS. TRSV is a Level 2 BLAS operation that solves triangular systems of linear equations involving a vector. For matrix-matrix triangular solvers (TRSM/TRTRI), see section 6.1.

## Overview

TRSV solves one of the following triangular systems of equations:

```
A * x = b  (rocblas_operation_none)
A^T * x = b  (rocblas_operation_transpose)
A^H * x = b  (rocblas_operation_conjugate_transpose)
```

Where:
- `A` is an n×n triangular matrix (upper or lower)
- `x` is the solution vector (length n)
- `b` is the right-hand side vector (length n)

The triangular structure enables efficient solution through substitution without requiring full matrix inversion. rocBLAS implements TRSV using two primary approaches:

1. **Direct substitution**: Sequential forward/backward substitution with block processing
2. **Inversion-based**: Compute A^(-1) using TRTRI, then apply as matrix-vector multiply

The implementation includes standard, batched, and strided batched variants, all leveraging shared kernel infrastructure.

Sources:
- [library/src/blas2/rocblas_trsv.hpp:30-75]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:475-498]()

## API and Implementation Architecture

TRSV API functions and internal implementation structure:

```mermaid
flowchart TD
    subgraph "Public API Layer"
        API_S["rocblas_strsv"]
        API_D["rocblas_dtrsv"]
        API_C["rocblas_ctrsv"]
        API_Z["rocblas_ztrsv"]
        API_B["rocblas_*trsv_batched"]
        API_SB["rocblas_*trsv_strided_batched"]
    end
    
    subgraph "Template Implementation"
        IMPL["rocblas_internal_trsv_template<T>"]
        IMPL_B["rocblas_internal_trsv_batched_template<T>"]
        SUB["rocblas_internal_trsv_substitution_template<DIM_X, T>"]
    end
    
    subgraph "Kernel Execution"
        INIT["rocblas_trsv_init"]
        DEVICE["rocblas_trsv_device<DIM_X, DIM_Y, LOWER, TRANS, CONJ, UNIT>"]
    end
    
    subgraph "Substitution Methods"
        LOWER_SUB["rocblas_trsv_block_solve_lower<BLOCK, UNIT>"]
        UPPER_SUB["rocblas_trsv_block_solve_upper<BLOCK, UNIT>"]
        INV_SUB["rocblas_trsv_block_solve_inverse<N, DIM_Y, UPPER>"]
    end
    
    subgraph "Block Inversion Path"
        INVERT["rocblas_trsv_invert<N, LDA, DIM_X, DIM_Y, UNIT, TRANS>"]
        INVERT_UPPER["rocblas_trsv_invert_upper<N, LDA, DIM_X, DIM_Y, UNIT, TRANS>"]
        SOLVE_A21["rocblas_invert_solve_A21<T, N, LDA, DIM_X, DIM_Y, UNIT>"]
        SOLVE_A12["rocblas_invert_solve_A12<T, N, LDA, DIM_X, DIM_Y, UNIT>"]
    end
    
    API_S --> IMPL
    API_D --> IMPL
    API_C --> IMPL
    API_Z --> IMPL
    API_B --> IMPL_B
    API_SB --> IMPL
    
    IMPL --> SUB
    IMPL_B --> SUB
    
    SUB --> INIT
    SUB --> DEVICE
    
    DEVICE --> LOWER_SUB
    DEVICE --> UPPER_SUB
    DEVICE --> INV_SUB
    
    DEVICE --> INVERT
    DEVICE --> INVERT_UPPER
    
    INVERT --> SOLVE_A21
    INVERT_UPPER --> SOLVE_A12
```

The `rocblas_trsv_device` kernel handles both substitution and block inversion approaches. After `INV_AFTER` iterations (default 5), the kernel switches to using block inversion for remaining blocks to improve parallelism.

Sources:
- [library/src/blas2/rocblas_trsv.hpp:94-148]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:462-467]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:475-498]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:232-268]()

## Substitution Method with Block Inversion

The primary TRSV implementation (`rocblas_trsv_device`) uses block-based forward or backward substitution. The algorithm divides the matrix into `DIM_X × DIM_X` blocks (typically 32×32) and processes them sequentially with dependencies.

### Substitution Algorithm

Lower triangular substitution flow in `rocblas_trsv_device`:

```mermaid
flowchart TD
    INIT["Initialize: Load block_row from A and b"]
    CACHE["Cache diagonal block in shared memory sAdiag"]
    FIRST{"First block\n(no dependencies)?"}
    WAIT["Wait for previous block completion\nusing w_completed_sec"]
    UPDATE["Update current block with previous results\nusing sAoff register cache"]
    SWITCH{"block_iter\n>= INV_AFTER?"}
    SUB["Apply substitution:\nrocblas_trsv_block_solve_lower/upper"]
    INV["Apply block inverse:\nrocblas_trsv_block_solve_inverse"]
    SYNC["Mark block complete,\nsynchronize threads"]
    NEXT{"More blocks?"}
    DONE["Solution complete"]
    
    INIT --> CACHE
    CACHE --> FIRST
    FIRST -- "Yes" --> SWITCH
    FIRST -- "No" --> WAIT
    WAIT --> UPDATE
    UPDATE --> SWITCH
    SWITCH -- "No" --> SUB
    SWITCH -- "Yes" --> INV
    SUB --> SYNC
    INV --> SYNC
    SYNC --> NEXT
    NEXT -- "Yes" --> WAIT
    NEXT -- "No" --> DONE
```

**Key kernel functions:**
- `rocblas_trsv_block_solve_lower<BLOCK, UNIT>`: Forward substitution for lower triangular block [library/src/blas2/rocblas_trsv_kernels.cpp:403-431]()
- `rocblas_trsv_block_solve_upper<BLOCK, UNIT>`: Backward substitution for upper triangular block [library/src/blas2/rocblas_trsv_kernels.cpp:433-460]()
- `rocblas_trsv_block_solve_inverse<N, DIM_Y, UPPER>`: Multiply by precomputed block inverse [library/src/blas2/rocblas_trsv_kernels.cpp:343-401]()

### Block Inversion Optimization

After processing `INV_AFTER` blocks (default 5), the kernel switches to an inversion-based approach. The diagonal block is inverted once using recursive inversion, then subsequent solves use matrix-vector multiplication:

```mermaid
flowchart TD
    START["Early blocks: Use substitution"]
    THRESHOLD{"Reached\nINV_AFTER?"}
    RECURSE["Call rocblas_trsv_invert or\nrocblas_trsv_invert_upper"]
    
    subgraph "Recursive Inversion (N=32 example)"
        R1["Divide into 2x2 block structure:\nA11(16x16), A21(16x16), A22(16x16)"]
        R2["Recursively invert A11 (16x16)"]
        R3["Solve A21 using:\nrocblas_invert_solve_A21"]
        R4["Recursively invert A22 (16x16)"]
        R5["Base case (N=2): Direct inversion"]
    end
    
    MULTIPLY["Subsequent blocks:\nUse rocblas_trsv_block_solve_inverse"]
    
    START --> THRESHOLD
    THRESHOLD -- "No" --> START
    THRESHOLD -- "Yes" --> RECURSE
    RECURSE --> R1
    R1 --> R2
    R2 --> R3
    R3 --> R4
    R4 --> R5
    R5 --> MULTIPLY
```

The inversion functions recursively divide blocks until reaching base case size 2, where direct inversion is applied [library/src/blas2/rocblas_trsv_kernels.cpp:199-230]().

Sources:
- [library/src/blas2/rocblas_trsv_kernels.cpp:473-474]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:627-638]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:232-268]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:54-114]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:116-177]()

## Alternative: Full Matrix Inversion Path

For cases with user-supplied invA or when handling non-exact block sizes, rocBLAS provides `rocblas_internal_trsv_inverse_template` which:

1. Computes full matrix inverse using `rocblas_trtri_trsm_template` [library/src/blas3/trtri_trsm.hpp:124-400]()
2. Applies solution as GEMV: `x = invA * b` [library/src/blas_ex/rocblas_trsv_inverse.hpp:160-598]()

This path is used in TRSM implementations where the same triangular matrix is solved with multiple right-hand sides.

Sources:
- [library/src/blas_ex/rocblas_trsv_inverse.hpp:709-946]()
- [library/src/blas3/trtri_trsm.hpp:42-400]()

## API Parameters

Standard TRSV function signature:

```cpp
rocblas_status rocblas_strsv(
    rocblas_handle    handle,
    rocblas_fill      uplo,      // rocblas_fill_upper or rocblas_fill_lower
    rocblas_operation transA,    // none, transpose, or conjugate_transpose
    rocblas_diagonal  diag,      // rocblas_diagonal_unit or non_unit
    rocblas_int       n,         // Matrix size
    const float*      A,         // Triangular matrix
    rocblas_int       lda,       // Leading dimension (>= n)
    float*            x,         // Right-hand side / solution vector
    rocblas_int       incx       // Stride for x (non-zero)
);
```

**Parameter validation** in `rocblas_trsv_arg_check`:
- Validates enumeration values for `uplo`, `transA`, `diag`
- Checks `n >= 0`, `lda >= n`, `incx != 0`, `batch_count >= 0`
- Allocates device memory for completion tracking: `sizeof(rocblas_int) * batch_count`

**Batched variants:**
- `rocblas_*trsv_batched`: Accepts `const T* const A[]` and `T* const x[]` arrays
- `rocblas_*trsv_strided_batched`: Uses `stride_A` and `stride_x` with single base pointers

Sources:
- [library/src/blas2/rocblas_trsv.hpp:30-75]()
- [library/src/blas2/rocblas_trsv.cpp:1-25]()

## Memory Management and Data Layout

### Shared Memory Usage

The `rocblas_trsv_device` kernel uses shared memory to cache critical data:

```
__shared__ T sum[DIM_X * DIM_Y];      // Accumulation buffer
__shared__ T sAdiag[DIM_X * DIM_X];   // Diagonal block of A
__shared__ T sx[DIM_X];                // Block portion of x
```

**Register file storage:**
```cpp
T sAoff[DIM_X / DIM_Y];  // Off-diagonal block elements (one row per thread)
```

Each thread block handles one `DIM_X × DIM_X` block of the triangular matrix. Typical dimensions:
- `DIM_X = 32` (block size)
- `DIM_Y = 8` (threads per column for accumulation)

### Grid Configuration

Kernel launch configuration in `rocblas_internal_trsv_substitution_template`:

```cpp
rocblas_int num_blocks = (n - 1) / DIM_X + 1;
dim3 grid(num_blocks, 1, batches);
dim3 threads(DIM_X, DIM_Y);
```

**Block execution order:**
- Forward substitution (lower triangular): blocks process from index 0 to `num_blocks-1`
- Backward substitution (upper triangular): blocks process from `num_blocks-1` to 0

Synchronization between blocks uses device memory array `w_completed_sec[batch_count]` to track completion.

### Remainder Handling

When `n % DIM_X != 0`, the last block is a remainder block. Special handling:
- `row_is_remainder = ((n - 1) / DIM_X == block_row && remainder != 0)`
- Conditional thread execution based on `tx < remainder`
- Diagonal block cached with zero-padding for out-of-bounds elements

Sources:
- [library/src/blas2/rocblas_trsv_kernels.cpp:515-624]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:537-547]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:597-623]()

## Kernel Variants and Template Instantiation

The `rocblas_trsv_device` kernel is instantiated with multiple template parameters to generate specialized versions:

```cpp
template <rocblas_int DIM_X,
          rocblas_int DIM_Y,
          bool        LOWER,      // uplo
          bool        TRANS,      // transA
          bool        CONJ,       // conjugate
          bool        UNIT,       // diag
          typename T,
          typename ALPHATYPE,
          typename ATYPE,
          typename XTYPE>
ROCBLAS_KERNEL(DIM_X* DIM_Y)
rocblas_trsv_device(...)
```

**Template dispatch strategy:**
- `LOWER`: `true` for lower triangular, `false` for upper
- `TRANS`: `true` for transpose operations, `false` for normal
- `CONJ`: `true` for conjugate transpose (complex types only)
- `UNIT`: `true` for unit diagonal (diagonal elements assumed to be 1)

This produces optimized code paths with compile-time branching elimination.

### Transpose Handling

Transposed operations modify memory access patterns:
- Normal: column-major access of A
- Transpose: row-major access of A (via transposed indexing)
- Cache strategy: `cache_transpose` flag controls sAdiag layout [library/src/blas2/rocblas_trsv_kernels.cpp:563-569]()

### Negative Increment Workaround

The implementation includes special handling for `incx < 0`:
1. Flip vector before solve: `rocblas_internal_flip_vector` [library/src/blas_ex/rocblas_trsv_inverse.hpp:41-102]()
2. Perform solve with `abs(incx)`
3. Flip vector back if needed

Sources:
- [library/src/blas2/rocblas_trsv_kernels.cpp:475-498]()
- [library/src/blas2/rocblas_trsv_kernels.cpp:563-596]()
- [library/src/blas_ex/rocblas_trsv_inverse.hpp:863-866]()

## Batched Operations

rocBLAS provides batched and strided batched versions of TRSV operations to efficiently solve multiple triangular systems simultaneously:

### Batched TRSV

Solves multiple triangular systems with different matrices and right-hand sides:
```
A[i] * x[i] = b[i] for i = 0, 1, ..., batch_count-1
```

Uses arrays of pointers to matrices and vectors.

### Strided Batched TRSV

Similar to batched TRSV but uses stride parameters to access consecutive matrices and vectors:
```
A + i*stride_A and x + i*stride_x for i = 0, 1, ..., batch_count-1
```

This approach requires less memory overhead (no pointer arrays) and can be more efficient when matrices and vectors are stored contiguously.

```mermaid
graph TD
    subgraph "Batched TRSV"
        BA1["A[0]"] --- BX1["x[0]"]
        BA2["A[1]"] --- BX2["x[1]"]
        BA3["..."]  --- BX3["..."]
        BA4["A[batch_count-1]"] --- BX4["x[batch_count-1]"]
    end
    
    subgraph "Strided Batched TRSV"
        SA1["A + 0*stride_A"] --- SX1["x + 0*stride_x"]
        SA2["A + 1*stride_A"] --- SX2["x + 1*stride_x"]
        SA3["..."] --- SX3["..."]
        SA4["A + (batch_count-1)*stride_A"] --- SX4["x + (batch_count-1)*stride_x"]
    end
```

Both versions leverage the same core TRSV implementation, but with specialized handling for memory access patterns.

Sources:
- [library/src/blas2/rocblas_trsv_batched.cpp:22-24]()
- [library/src/blas2/rocblas_trsv_strided_batched.cpp:22-24]()
- [library/src/blas2/rocblas_trsv.hpp:132-147]()

## Integration with TRSM

TRSM (TRiangular Solve Matrix, Level 3) uses TRSV substitution kernels for small problem sizes. The connection:

**TRSM Small Size Path** [library/src/blas3/rocblas_trsm.hpp:87-105]():
```cpp
template <bool BATCHED, typename T, typename TConstPtr, typename TPtr>
rocblas_status rocblas_internal_trsm_small_substitution_launcher(
    rocblas_handle handle, rocblas_side side, rocblas_fill uplo,
    rocblas_operation transA, rocblas_diagonal diag,
    int64_t m, int64_t n, T alpha_h, TConstPtr A, ...);
```

This launcher calls `rocblas_internal_trsv_substitution_template` when appropriate, treating each column of the right-hand side matrix B as an independent TRSV problem.

**Shared infrastructure:**
- Both use `rocblas_trtri_trsm_template` for block inversion [library/src/blas3/trtri_trsm.hpp:124-400]()
- Block recursive inversion algorithm shared between TRSV and TRSM
- Common kernel functions: `rocblas_trtri_trsm_kernel`, `rocblas_trtri_fill`

```mermaid
flowchart LR
    subgraph "TRSM Implementation"
        TRSM_API["rocblas_*trsm"]
        TRSM_TEMPLATE["rocblas_internal_trsm_template"]
        TRSM_LAUNCHER["rocblas_internal_trsm_launcher"]
        TRSM_SMALL["rocblas_internal_trsm_small_substitution_launcher"]
    end
    
    subgraph "Shared Components"
        TRTRI["rocblas_trtri_trsm_template\n(Block inversion)"]
        TRSV_SUB["rocblas_internal_trsv_substitution_template\n(Column solve)"]
    end
    
    subgraph "TRSV Implementation"
        TRSV_API["rocblas_*trsv"]
        TRSV_TEMPLATE["rocblas_internal_trsv_template"]
    end
    
    TRSM_API --> TRSM_TEMPLATE
    TRSM_TEMPLATE --> TRSM_LAUNCHER
    TRSM_LAUNCHER --> TRSM_SMALL
    TRSM_LAUNCHER --> TRTRI
    TRSM_SMALL --> TRSV_SUB
    
    TRSV_API --> TRSV_TEMPLATE
    TRSV_TEMPLATE --> TRSV_SUB
    TRSV_TEMPLATE --> TRTRI
```

Sources:
- [library/src/blas3/rocblas_trsm.hpp:87-105]()
- [library/src/blas3/trtri_trsm.hpp:42-80]()
- [library/src/blas3/trtri_trsm.hpp:124-400]()

## Error Handling and Numerics Checking

### Argument Validation

`rocblas_trsv_arg_check` performs validation [library/src/blas2/rocblas_trsv.hpp:30-75]():

```cpp
if(uplo != rocblas_fill_lower && uplo != rocblas_fill_upper)
    return rocblas_status_invalid_value;
if(transA != rocblas_operation_none && 
   transA != rocblas_operation_transpose &&
   transA != rocblas_operation_conjugate_transpose)
    return rocblas_status_invalid_value;
if(diag != rocblas_diagonal_unit && diag != rocblas_diagonal_non_unit)
    return rocblas_status_invalid_value;
if(n < 0 || lda < n || lda < 1 || !incx || batch_count < 0)
    return rocblas_status_invalid_size;
if(!A || !B)
    return rocblas_status_invalid_pointer;
```

Quick return for empty problems: `n == 0` or `batch_count == 0`.

### Numerical Checking

When `handle->check_numerics` is enabled, the implementation validates for NaN/Inf:

```cpp
rocblas_status rocblas_internal_trsv_check_numerics(
    const char* function_name, rocblas_handle handle,
    rocblas_fill uplo, int64_t n, T A, rocblas_stride offset_a,
    int64_t lda, rocblas_stride stride_a, U x, rocblas_stride offset_x,
    int64_t inc_x, rocblas_stride stride_x, int64_t batch_count,
    const rocblas_int check_numerics, bool is_input);
```

Checks are performed on:
- Input vector (before solve)
- Output vector (after solve)
- Matrix A (input only)

Sources:
- [library/src/blas2/rocblas_trsv.hpp:30-75]()
- [library/src/blas2/rocblas_trsv.hpp:77-92]()

## Usage Example

Here's a basic example of how to use the TRSV function in rocBLAS:

```cpp
// Initialize rocBLAS
rocblas_handle handle;
rocblas_create_handle(&handle);

// Matrix and vector dimensions
rocblas_int n = 1000;
rocblas_int lda = n;
rocblas_int incx = 1;

// Allocate device memory
float *d_A, *d_x;
hipMalloc(&d_A, n * lda * sizeof(float));
hipMalloc(&d_x, n * incx * sizeof(float));

// Transfer data to device and setup matrix/vector
// ...

// Solve the triangular system (lower triangular, non-transpose, non-unit diagonal)
rocblas_status status = rocblas_strsv(
    handle,
    rocblas_fill_lower,
    rocblas_operation_none,
    rocblas_diagonal_non_unit,
    n,
    d_A, lda,
    d_x, incx
);

// Solution is now in d_x
// ...

// Clean up
hipFree(d_A);
hipFree(d_x);
rocblas_destroy_handle(handle);
```

For batched operations or when reusing the same triangular matrix for multiple right-hand sides, consider using the batched variants or the inversion-based approach for potentially better performance.

---

# Page: BLAS Level 3 Operations

# BLAS Level 3 Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/blas2/rocblas_trsv.cpp](library/src/blas2/rocblas_trsv.cpp)
- [library/src/blas2/rocblas_trsv.hpp](library/src/blas2/rocblas_trsv.hpp)
- [library/src/blas2/rocblas_trsv_batched.cpp](library/src/blas2/rocblas_trsv_batched.cpp)
- [library/src/blas2/rocblas_trsv_kernels.cpp](library/src/blas2/rocblas_trsv_kernels.cpp)
- [library/src/blas2/rocblas_trsv_strided_batched.cpp](library/src/blas2/rocblas_trsv_strided_batched.cpp)
- [library/src/blas3/rocblas_trsm.cpp](library/src/blas3/rocblas_trsm.cpp)
- [library/src/blas3/rocblas_trsm.hpp](library/src/blas3/rocblas_trsm.hpp)
- [library/src/blas3/rocblas_trsm_batched.cpp](library/src/blas3/rocblas_trsm_batched.cpp)
- [library/src/blas3/rocblas_trsm_strided_batched.cpp](library/src/blas3/rocblas_trsm_strided_batched.cpp)
- [library/src/blas3/rocblas_trtri.cpp](library/src/blas3/rocblas_trtri.cpp)
- [library/src/blas3/rocblas_trtri.hpp](library/src/blas3/rocblas_trtri.hpp)
- [library/src/blas3/rocblas_trtri_batched.cpp](library/src/blas3/rocblas_trtri_batched.cpp)
- [library/src/blas3/trtri_trsm.hpp](library/src/blas3/trtri_trsm.hpp)
- [library/src/blas_ex/rocblas_trsv_inverse.hpp](library/src/blas_ex/rocblas_trsv_inverse.hpp)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)

</details>



This document describes the BLAS Level 3 operations (matrix-matrix operations) implemented in rocBLAS. These operations offer high computational intensity and form the foundation for many high-performance linear algebra algorithms. For GEMM operations, which are also Level 3 operations but have special optimizations, see [GEMM Operations](#3).

## Overview of BLAS Level 3 Operations

BLAS Level 3 operations are characterized by O(n³) computation with O(n²) data, resulting in a compute-to-memory ratio that scales with problem size. This makes them ideal candidates for GPU acceleration, as they can efficiently utilize the massive parallelism available on modern GPUs.

In rocBLAS, Level 3 operations include:

- **TRSM**: Triangular Solve with Multiple Right-Hand Sides
- **TRTRI**: Triangular Matrix Inversion
- **SYMM/HEMM**: Symmetric/Hermitian Matrix-Matrix Multiplication
- **SYR2K/HER2K**: Symmetric/Hermitian Rank-2k Update
- **SYRK/HERK**: Symmetric/Hermitian Rank-k Update

This page focuses primarily on the TRSM and TRTRI implementations, as they represent the most complex Level 3 operations outside of GEMM.

Sources: [library/src/blas3/rocblas_trsm.hpp:23-250](), [library/src/blas3/rocblas_trtri.hpp:23-435]()

## Architecture and Implementation

### TRSM Implementation

TRSM solves a triangular system with multiple right-hand sides, represented as:

```
op(A) * X = alpha * B  (if side = left)
X * op(A) = alpha * B  (if side = right)
```

where:
- A is a triangular matrix
- X and B are general matrices
- op(A) can be A, A^T, or A^H (transpose or conjugate transpose)
- alpha is a scalar

The rocBLAS implementation combines a triangular matrix inversion with matrix-matrix multiplication, enabling better parallelism than a direct solver approach.

```mermaid
flowchart TD
    subgraph "TRSM Implementation Architecture"
        trsm["rocblas_trsm API"]
        trsm_c["TRSM C/C++ API Functions"]
        trsm_batched["Batched TRSM"]
        trsm_strided["Strided Batched TRSM"]
        trsm_ex["Extended Precision TRSM"]
        
        trsm --> trsm_c
        trsm_c --> trsm_batched
        trsm_c --> trsm_strided
        trsm_c --> trsm_ex
        
        subgraph "Core Implementation"
            trsm_impl["TRSM Template Implementation"]
            trtri_trsm["TRTRI for TRSM (invA computation)"]
            gemm_block["GEMM Block Operations"]
            
            trsm_impl --> arg_check["Argument Validation"]
            trsm_impl --> trtri_trsm
            trsm_impl --> gemm_block
            trsm_impl --> workspace["Workspace Management"]
        end
        
        trsm_batched --> trsm_impl
        trsm_strided --> trsm_impl
        trsm_ex --> trsm_impl
    end
```

Sources: [library/src/blas3/rocblas_trsm.cpp:23-73](), [library/src/blas3/rocblas_trsm.hpp:23-250]()

### Block Algorithm for TRSM

The TRSM implementation uses a block algorithm that divides the problem into smaller sub-problems:

```mermaid
flowchart TD
    subgraph "TRSM Block Algorithm"
        start["Start TRSM Operation"]
        invert_diag["Invert Diagonal Blocks of A using TRTRI"]
        step1["Compute X for First Block"]
        update_b["Update Remaining RHS"]
        solve_next["Solve Next Block"]
        continue["Continue until all blocks processed"]
        
        start --> invert_diag
        invert_diag --> step1
        step1 --> update_b
        update_b --> solve_next
        solve_next --> continue
        continue -->|"More blocks"| update_b
    end
```

The block algorithm provides the following advantages:
- Better cache utilization
- Increased parallelism across blocks
- Reduced data dependencies

Sources: [library/src/blas3/trtri_trsm.hpp:42-400]()

### TRTRI Implementation

TRTRI computes the inverse of a triangular matrix. It serves as a helper for TRSM but is also exposed as a standalone API. The implementation uses a recursive approach:

```mermaid
flowchart TD
    subgraph "TRTRI Implementation"
        trtri["rocblas_trtri API"]
        trtri_batched["Batched TRTRI"]
        
        trtri --> trtri_impl["TRTRI Template Implementation"]
        trtri_batched --> trtri_impl
        
        subgraph "Recursive Algorithm"
            divide["Divide Matrix into Blocks"]
            direction{"Direction?"}
            
            subgraph "Lower Triangular"
                divide_lower["A = [A11   0 ]
                              [A21  A22]"]
                
                inv_a11["Compute A11^(-1) recursively"]
                inv_a22["Compute A22^(-1) recursively"]
                compute_a21["Compute -A22^(-1) * A21 * A11^(-1)"]
                
                divide_lower --> inv_a11 
                divide_lower --> inv_a22
                inv_a11 --> compute_a21
                inv_a22 --> compute_a21
            end
            
            subgraph "Upper Triangular"
                divide_upper["A = [A11  A12]
                              [0    A22]"]
                
                inv_a11_upper["Compute A11^(-1) recursively"]
                inv_a22_upper["Compute A22^(-1) recursively"]
                compute_a12["Compute -A11^(-1) * A12 * A22^(-1)"]
                
                divide_upper --> inv_a11_upper
                divide_upper --> inv_a22_upper
                inv_a11_upper --> compute_a12
                inv_a22_upper --> compute_a12
            end
            
            divide --> direction
            direction -->|"Lower"| divide_lower
            direction -->|"Upper"| divide_upper
        end
        
        trtri_impl --> divide
    end
```

Sources: [library/src/blas3/rocblas_trtri.hpp:23-435](), [library/src/blas3/rocblas_trtri.cpp:23-234]()

## Code Structure and API

### Key Data Structures and Parameters

The TRSM and TRTRI operations share similar parameters with consistent naming conventions:

| Parameter | Description |
|-----------|-------------|
| `handle` | rocBLAS handle containing the stream and HIP device |
| `side` | Specifies whether op(A) appears on the left or right of X |
| `uplo` | Specifies whether A is upper or lower triangular |
| `transA` | Specifies op(A) as A, A^T, or A^H |
| `diag` | Specifies whether A is unit triangular or not |
| `m` | Number of rows of B |
| `n` | Number of columns of B |
| `alpha` | Scalar multiplier for B |
| `A` | Pointer to triangular matrix A |
| `lda` | Leading dimension of A |
| `B` | Pointer to matrix B |
| `ldb` | Leading dimension of B |
| `batch_count` | Number of matrices in batched operations |
| `invA` | Pre-computed inverse of A (optional) |
| `invA_size` | Size of pre-computed invA buffer |

Sources: [library/src/blas3/rocblas_trsm.hpp:30-74](), [library/src/blas3/rocblas_trtri.hpp:32-59]()

### TRSM API Variants

rocBLAS provides several variants of the TRSM API to handle different scenarios:

```mermaid
classDiagram
    class "rocblas_trsm" {
        +Basic TRSM operation
        +Single matrix A, B
    }
    class "rocblas_trsm_batched" {
        +Batched TRSM operation
        +Array of matrices A, B
    }
    class "rocblas_trsm_strided_batched" {
        +Strided batched TRSM
        +Single pointer with stride
    }
    class "rocblas_trsm_ex" {
        +Extended precision TRSM
        +Pre-computed invA support
        +Specific compute type
    }
    
    rocblas_trsm <|-- rocblas_trsm_batched
    rocblas_trsm <|-- rocblas_trsm_strided_batched
    rocblas_trsm <|-- rocblas_trsm_ex
    rocblas_trsm_batched <|-- "rocblas_trsm_batched_ex"
    rocblas_trsm_strided_batched <|-- "rocblas_trsm_strided_batched_ex"
```

Sources: [library/src/blas3/rocblas_trsm.cpp:23-73](), [library/src/blas3/rocblas_trsm_batched.cpp:23-74](), [library/src/blas3/rocblas_trsm_strided_batched.cpp:23-79]()

## Implementation Optimizations

### Block-Level Parallelism

The TRSM and TRTRI implementations use block algorithms to exploit parallelism at multiple levels:

1. **Diagonal Block Inversion**: Done in parallel using TRTRI
2. **Block Triangular Solve**: Each block can be processed once its dependencies are resolved
3. **GEMM Updates**: Matrix-matrix multiplications to update the right-hand side

```mermaid
flowchart TD
    subgraph "Blocked Algorithm for TRSM"
        A["Matrix A (Triangular)"] 
        B["Matrix B (Right-hand sides)"]
        invA["Inverse of block-diagonal of A"]
        X["Solution X"]
        
        direction TB
        
        A -->|"TRTRI"| invA
        invA -->|"Block solve"| partial["Partial solutions"]
        B --> partial
        partial -->|"GEMM updates"| updated["Updated right-hand sides"]
        updated --> X
    end
```

Sources: [library/src/blas3/trtri_trsm.hpp:121-400]()

### Memory Optimization

rocBLAS optimizes memory usage for TRSM and TRTRI:

1. **Workspace Memory**: Allocated dynamically based on problem size
2. **Matrix Inversion Caching**: The `invA` parameter allows reusing the inverse for multiple solves
3. **Batched Memory Layout**: Optimized for accessing matrices in batched operations

Example workspace allocation for TRSM:

```cpp
// Compute sizes for temporary memory
size_t invA_bytes = sizeof(T) * BLOCK * m * batch_count;
size_t x_temp_bytes = sizeof(T) * m * batch_count;
size_t c_temp_bytes = (m / BLOCK) * (sizeof(T) * (BLOCK / 2) * (BLOCK / 2)) * batch_count;
```

Sources: [library/src/blas3/trtri_trsm.hpp:121-400](), [library/src/blas_ex/rocblas_trsv_inverse.hpp:709-792]()

## Related Operations

### Relationship between TRSM and TRSV

TRSV (Triangular Solve with Vector) is the BLAS Level 2 equivalent of TRSM. The implementation of TRSM can leverage TRSV algorithms for small problem sizes or as building blocks. The relationship is shown below:

```mermaid
flowchart LR
    subgraph "Triangular Solve Hierarchy"
        trsv["TRSV (Level 2)
              One right-hand side"]
        trsm["TRSM (Level 3)
              Multiple right-hand sides"]
        
        trsv <-->|"Building block"| trsm
        
        trsm -->|"Uses"| trtri["TRTRI
                                Matrix inversion"]
        trsm -->|"Uses"| gemm["GEMM
                               Matrix-matrix multiply"]
    end
```

Sources: [library/src/blas2/rocblas_trsv.hpp:23-147](), [library/src/blas_ex/rocblas_trsv_inverse.hpp:600-707]()

## Performance Considerations

### When to Use Pre-computed Inverse

The extended TRSM functions (`rocblas_trsm_ex`, `rocblas_trsm_batched_ex`, `rocblas_trsm_strided_batched_ex`) allow for a pre-computed inverse matrix `invA`. This is beneficial when:

1. Solving multiple systems with the same coefficient matrix A
2. The cost of computing the inverse can be amortized
3. Memory is available to store the inverse

```
// Example size requirement for invA in TRSM
invA_size ≥ BLOCK * m
```

Sources: [library/src/blas3/rocblas_trsm.cpp:28-73](), [library/src/blas3/rocblas_trsm_batched.cpp:28-74](), [library/src/blas3/rocblas_trsm_strided_batched.cpp:28-79]()

### Batch Processing Efficiency

Batched and strided batched variants offer significant performance improvements for small matrices:

| Variant | Best Use Case |
|---------|---------------|
| Standard TRSM | Large single matrices |
| Batched TRSM | Many small matrices with different memory locations |
| Strided Batched TRSM | Many small matrices with regular memory layout |

Sources: [library/src/blas3/rocblas_trsm_batched.cpp:23-74](), [library/src/blas3/rocblas_trsm_strided_batched.cpp:23-79]()

## Error Handling and Edge Cases

rocBLAS implements thorough error checking for all Level 3 operations:

1. **Argument Validation**: Checks for valid parameters before computation
2. **Edge Cases**: Special handling for zero-sized matrices and other edge cases
3. **Numerical Stability**: Optional checks for numerical issues

Example argument validation for TRSM:

```cpp
// Validate arguments
if(side != rocblas_side_left && side != rocblas_side_right)
    return rocblas_status_invalid_value;

if(uplo != rocblas_fill_lower && uplo != rocblas_fill_upper)
    return rocblas_status_invalid_value;

// Check sizes
if(m < 0 || n < 0 || lda < k || ldb < m)
    return rocblas_status_invalid_size;

// Check for null pointers
if(!B || !alpha || (handle->pointer_mode == rocblas_pointer_mode_host && *alpha != 0 && !A))
    return rocblas_status_invalid_pointer;
```

Sources: [library/src/blas3/rocblas_trsm.hpp:30-74]()

## Conclusion

BLAS Level 3 operations in rocBLAS provide highly optimized implementations for matrix-matrix operations on AMD GPUs. The TRSM and TRTRI operations use sophisticated blocking algorithms and memory optimizations to achieve high performance. By leveraging pre-computed inverses and batch processing, users can further optimize performance for specific workloads.

For more details on GEMM operations, refer to [GEMM Operations](#3), and for triangular solvers specialized for Level 3, see [Triangular Solvers (Level 3)](#5.1).

---

# Page: Triangular Solvers (TRSM/TRTRI)

# Triangular Solvers (TRSM/TRTRI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [library/src/blas2/rocblas_trsv.cpp](library/src/blas2/rocblas_trsv.cpp)
- [library/src/blas2/rocblas_trsv.hpp](library/src/blas2/rocblas_trsv.hpp)
- [library/src/blas2/rocblas_trsv_batched.cpp](library/src/blas2/rocblas_trsv_batched.cpp)
- [library/src/blas2/rocblas_trsv_kernels.cpp](library/src/blas2/rocblas_trsv_kernels.cpp)
- [library/src/blas2/rocblas_trsv_strided_batched.cpp](library/src/blas2/rocblas_trsv_strided_batched.cpp)
- [library/src/blas3/rocblas_trsm.cpp](library/src/blas3/rocblas_trsm.cpp)
- [library/src/blas3/rocblas_trsm.hpp](library/src/blas3/rocblas_trsm.hpp)
- [library/src/blas3/rocblas_trsm_batched.cpp](library/src/blas3/rocblas_trsm_batched.cpp)
- [library/src/blas3/rocblas_trsm_strided_batched.cpp](library/src/blas3/rocblas_trsm_strided_batched.cpp)
- [library/src/blas3/rocblas_trtri.cpp](library/src/blas3/rocblas_trtri.cpp)
- [library/src/blas3/rocblas_trtri.hpp](library/src/blas3/rocblas_trtri.hpp)
- [library/src/blas3/rocblas_trtri_batched.cpp](library/src/blas3/rocblas_trtri_batched.cpp)
- [library/src/blas3/trtri_trsm.hpp](library/src/blas3/trtri_trsm.hpp)
- [library/src/blas_ex/rocblas_trsv_inverse.hpp](library/src/blas_ex/rocblas_trsv_inverse.hpp)

</details>



This document covers the triangular solver operations in rocBLAS Level 3: **TRSM** (Triangular Solve with Multiple right-hand sides) and **TRTRI** (Triangular Matrix Inversion). These operations solve linear systems involving triangular matrices using block-based inversion algorithms.

**Scope**: This page focuses on Level 3 matrix-matrix triangular operations. For Level 2 vector triangular solvers (TRSV), see [5.2](#5.2).

## Overview

TRSM and TRTRI are closely coupled operations that work together using a block inversion strategy:

- **TRSM** solves triangular systems `A·X = α·B` or `X·A = α·B` where A is triangular
- **TRTRI** computes the inverse of a triangular matrix A → A⁻¹
- TRSM internally uses TRTRI to invert diagonal blocks for efficient parallel solving
- TRTRI recursively uses GEMM to compute off-diagonal blocks of the inverse

```mermaid
graph TB
    subgraph "Public API"
        TRSM_API["rocblas_trsm<br/>rocblas_[sdcz]trsm"]
        TRTRI_API["rocblas_trtri<br/>rocblas_[sdcz]trtri"]
    end
    
    subgraph "Core Templates"
        TRSM_TEMPLATE["rocblas_internal_trsm_template<br/>Main TRSM execution"]
        TRTRI_TEMPLATE["rocblas_internal_trtri_template<br/>Main TRTRI execution"]
        TRTRI_TRSM["rocblas_trtri_trsm_template<br/>Block diagonal inversion"]
    end
    
    subgraph "Kernel Implementations"
        TRSM_LAUNCHER["rocblas_internal_trsm_launcher<br/>Launch substitution kernels"]
        TRSM_SUB["rocblas_internal_trsm_small_substitution_launcher<br/>Small matrix substitution"]
        TRTRI_SMALL["rocblas_trtri_small<br/>Small matrix inversion"]
        TRTRI_LARGE["rocblas_trtri_large<br/>Large matrix recursive inversion"]
        TRTRI_KERNEL["rocblas_trtri_trsm_kernel<br/>Diagonal block inversion"]
        TRTRI_DEVICE["rocblas_trtri_device<br/>Device-level recursive inversion"]
    end
    
    subgraph "Support Operations"
        GEMM["rocblas_internal_gemm<br/>Matrix multiplication"]
        TRTRI_GEMM["rocblas_trtri_gemm_block<br/>Off-diagonal block computation"]
    end
    
    TRSM_API --> TRSM_TEMPLATE
    TRTRI_API --> TRTRI_TEMPLATE
    
    TRSM_TEMPLATE --> TRTRI_TRSM
    TRSM_TEMPLATE --> TRSM_LAUNCHER
    TRSM_LAUNCHER --> TRSM_SUB
    
    TRTRI_TEMPLATE --> TRTRI_SMALL
    TRTRI_TEMPLATE --> TRTRI_LARGE
    
    TRTRI_TRSM --> TRTRI_KERNEL
    TRTRI_SMALL --> TRTRI_DEVICE
    TRTRI_LARGE --> TRTRI_DEVICE
    
    TRTRI_KERNEL --> TRTRI_DEVICE
    
    TRTRI_TRSM --> TRTRI_GEMM
    TRTRI_LARGE --> TRTRI_GEMM
    TRTRI_GEMM --> GEMM
    
    style TRSM_API fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TRTRI_API fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TRTRI_TRSM fill:#e9e9e9,stroke:#333,stroke-width:2px
```

**Sources**: [library/src/blas3/rocblas_trsm.hpp:1-250](), [library/src/blas3/rocblas_trtri.hpp:1-850](), [library/src/blas3/trtri_trsm.hpp:1-401]()

## TRSM: Triangular Solve with Multiple RHS

### API and Parameters

TRSM solves one of the triangular matrix equations:
- `side = left`: `op(A)·X = α·B`
- `side = right`: `X·op(A) = α·B`

where A is a triangular matrix, B and X are m×n matrices, and op(A) is A, Aᵀ, or Aᴴ.

| Parameter | Type | Description |
|-----------|------|-------------|
| `handle` | `rocblas_handle` | rocBLAS context |
| `side` | `rocblas_side` | Side of triangular matrix (left/right) |
| `uplo` | `rocblas_fill` | Upper or lower triangular |
| `transA` | `rocblas_operation` | Transpose operation on A |
| `diag` | `rocblas_diagonal` | Unit or non-unit diagonal |
| `m` | `rocblas_int` | Number of rows in B |
| `n` | `rocblas_int` | Number of columns in B |
| `alpha` | `const T*` | Scalar multiplier |
| `A` | `const T*` | Triangular matrix (k×k, k=m or n) |
| `lda` | `rocblas_int` | Leading dimension of A |
| `B` | `T*` | Input/output matrix (m×n) |
| `ldb` | `rocblas_int` | Leading dimension of B |

**Extended API**: `rocblas_trsm_ex` allows user to supply pre-computed inverse (`invA`) to improve performance.

**Sources**: [library/src/blas3/rocblas_trsm.hpp:29-74](), [library/src/blas3/rocblas_trsm.cpp:28-73]()

### TRSM Execution Flow

```mermaid
graph TD
    START["rocblas_[sdcz]trsm"]
    ARG_CHECK["rocblas_trsm_arg_check<br/>Validate arguments"]
    QUICK_RETURN{"Quick return?<br/>m=0, n=0, batch_count=0"}
    ALPHA_CHECK{"alpha == 0?"}
    
    WORKSPACE["rocblas_internal_trsm_workspace_size<br/>Calculate memory requirements"]
    MEM_ALLOC["rocblas_internal_trsm_template_mem<br/>Allocate device memory"]
    
    SUPPLIED_INVA{"User supplied<br/>invA?"}
    COMPUTE_INVA["rocblas_trtri_trsm_template<br/>Compute inverse of diagonal blocks"]
    USE_INVA["Use supplied invA"]
    
    SIZE_CHECK{"Matrix size<br/>check"}
    SMALL_PATH["rocblas_internal_trsm_small_substitution_launcher<br/>Direct substitution for small matrices"]
    LARGE_PATH["rocblas_internal_trsm_launcher<br/>Block-based solver for large matrices"]
    
    CLEANUP["Free workspace<br/>Return status"]
    
    START --> ARG_CHECK
    ARG_CHECK --> QUICK_RETURN
    QUICK_RETURN -->|Yes| CLEANUP
    QUICK_RETURN -->|No| ALPHA_CHECK
    ALPHA_CHECK -->|Yes| CLEANUP
    ALPHA_CHECK -->|No| WORKSPACE
    
    WORKSPACE --> MEM_ALLOC
    MEM_ALLOC --> SUPPLIED_INVA
    
    SUPPLIED_INVA -->|No| COMPUTE_INVA
    SUPPLIED_INVA -->|Yes| USE_INVA
    
    COMPUTE_INVA --> SIZE_CHECK
    USE_INVA --> SIZE_CHECK
    
    SIZE_CHECK -->|Small| SMALL_PATH
    SIZE_CHECK -->|Large| LARGE_PATH
    
    SMALL_PATH --> CLEANUP
    LARGE_PATH --> CLEANUP
```

**Sources**: [library/src/blas3/rocblas_trsm.hpp:76-250]()

### Block Inversion Algorithm

TRSM uses a block-based algorithm that inverts diagonal blocks (using TRTRI) and then solves using substitution:

**For lower triangular A (left side, no transpose)**:

The algorithm partitions the matrix into blocks of size `BLOCK`:

```
A = [ A11   0    0  ]     B = [ B1 ]
    [ A21  A22   0  ]         [ B2 ]
    [ A31  A32  A33 ]         [ B3 ]
```

Solving `A·X = α·B`:
1. Compute `X1 = α·A11⁻¹·B1` (using inverted diagonal block)
2. Update `B2 := B2 - A21·X1`
3. Compute `X2 = α·A22⁻¹·B2`
4. Continue for remaining blocks...

The diagonal blocks A11, A22, A33 are inverted once at the beginning using `rocblas_trtri_trsm_template`.

**Sources**: [library/src/blas3/trtri_trsm.hpp:82-120]()

### Implementation Components

#### Workspace Calculation

```mermaid
graph LR
    WS["rocblas_internal_trsm_workspace_size"]
    
    X_TEMP["w_x_tmp_size<br/>Temporary X storage<br/>m×n×sizeof(T)"]
    X_TEMP_ARR["w_x_tmp_arr_size<br/>Pointer array for batched<br/>batch_count×sizeof(T*)"]
    INVA["w_invA_size<br/>Inverted diagonal blocks<br/>NB×k×batch_count×sizeof(T)"]
    INVA_ARR["w_invA_arr_size<br/>Pointer array for batched<br/>batch_count×sizeof(T*)"]
    X_TEMP_BACKUP["w_x_tmp_size_backup<br/>Backup temporary storage"]
    
    WS --> X_TEMP
    WS --> X_TEMP_ARR
    WS --> INVA
    WS --> INVA_ARR
    WS --> X_TEMP_BACKUP
```

**Sources**: [library/src/blas3/rocblas_trsm.hpp:135-177]()

#### Substitution Kernels

For small matrices (typically m,n ≤ 128), direct substitution kernels are used:

- `rocblas_internal_trsm_small_substitution_launcher`: Launches kernels that perform substitution directly in shared memory without requiring inverted blocks
- Block size is tuned based on matrix dimensions

**Sources**: [library/src/blas3/rocblas_trsm.hpp:87-105]()

#### Main TRSM Launcher

`rocblas_internal_trsm_launcher` coordinates the block-based solve:
- Determines optimal block size (BLOCK parameter, typically 128)
- Calls TRTRI to invert diagonal blocks if not supplied
- Iteratively solves blocks using GEMV for matrix-vector updates
- Handles different combinations of side/uplo/trans

**Sources**: [library/src/blas3/rocblas_trsm.hpp:107-133]()

### Batched Variants

| Variant | Description | API |
|---------|-------------|-----|
| Standard | Single matrix pair | `rocblas_[sdcz]trsm` |
| Batched | Array of pointers to matrices | `rocblas_[sdcz]trsm_batched` |
| Strided Batched | Contiguous batch with fixed strides | `rocblas_[sdcz]trsm_strided_batched` |
| Extended | Accepts pre-computed invA | `rocblas_trsm_ex`, `rocblas_trsm_batched_ex`, `rocblas_trsm_strided_batched_ex` |

All variants use the same core template functions with different pointer types.

**Sources**: [library/src/blas3/rocblas_trsm_batched.cpp:1-75](), [library/src/blas3/rocblas_trsm_strided_batched.cpp:1-80]()

## TRTRI: Triangular Matrix Inversion

### API and Parameters

TRTRI computes the inverse of a triangular matrix: `A⁻¹`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `handle` | `rocblas_handle` | rocBLAS context |
| `uplo` | `rocblas_fill` | Upper or lower triangular |
| `diag` | `rocblas_diagonal` | Unit or non-unit diagonal |
| `n` | `rocblas_int` | Order of matrix A |
| `A` | `const T*` | Input triangular matrix (n×n) |
| `lda` | `rocblas_int` | Leading dimension of A |
| `invA` | `T*` | Output inverse matrix (n×n) |
| `ldinvA` | `rocblas_int` | Leading dimension of invA |

**Sources**: [library/src/blas3/rocblas_trtri.hpp:31-59]()

### Recursive Block Algorithm

TRTRI uses a recursive divide-and-conquer algorithm. For a lower triangular matrix:

```
A = [ A11   0  ]
    [ A21  A22 ]
```

The inverse is computed as:

```
A⁻¹ = [ A11⁻¹              0      ]
      [ -A22⁻¹·A21·A11⁻¹   A22⁻¹  ]
```

**Algorithm Steps**:
1. Recursively compute `A11⁻¹` (upper-left block)
2. Recursively compute `A22⁻¹` (lower-right block)
3. Compute off-diagonal: `-A22⁻¹·A21·A11⁻¹` using two GEMM calls:
   - `C = A21·A11⁻¹`
   - `Result = -A22⁻¹·C`

For upper triangular matrices, the formula is:

```
A⁻¹ = [ A11⁻¹   -A11⁻¹·A12·A22⁻¹ ]
      [   0              A22⁻¹   ]
```

**Sources**: [library/src/blas3/trtri_trsm.hpp:160-184]()

### Device Kernels

#### Small Matrix Inversion

`rocblas_trtri_device<NB>` inverts matrices up to size NB×NB (typically NB=16 or NB=32) entirely in shared memory:

**Algorithm**:
1. Load triangular matrix into shared memory
2. Invert diagonal elements: `A[i,i] ← 1/A[i,i]` (or set to 1 if unit diagonal)
3. Column-by-column forward/backward substitution to solve remaining elements
4. Write result to global memory

**Sources**: [library/src/blas3/rocblas_trtri.hpp:252-352]()

#### Custom TRTRI Device

For slightly larger blocks (up to IB×IB where IB=NB/2), `rocblas_custom_trtri_device<IB>` is used with an optimized algorithm that processes multiple elements per thread.

**Sources**: [library/src/blas3/rocblas_trtri.hpp:62-249]()

### TRTRI-TRSM Integration

```mermaid
graph TB
    subgraph "rocblas_trtri_trsm_template"
        direction TB
        TRTRI_TRSM_START["Split n into sub_blocks of size NB"]
        
        PHASE1["Phase 1: Invert IB×IB diagonal blocks<br/>rocblas_trtri_trsm_kernel"]
        FILL1["Fill non-triangular portions with zeros"]
        
        PHASE2A["Phase 2a: GEMM to compute first off-diagonal blocks<br/>Size IB×2"]
        PHASE2B["Phase 2b: GEMM to compute second off-diagonal blocks<br/>Size IB×2"]
        PHASE2C["Phase 2c: GEMM to compute third off-diagonal blocks<br/>Size JB×JB where JB=IB×4"]
        
        REMAINDER["Remainder: If n % NB != 0<br/>Call rocblas_internal_trtri_template<br/>for final incomplete block"]
        
        TRTRI_TRSM_START --> PHASE1
        PHASE1 --> FILL1
        FILL1 --> PHASE2A
        PHASE2A --> PHASE2B
        PHASE2B --> PHASE2C
        PHASE2C --> REMAINDER
    end
    
    PHASE1 --> CUSTOM_TRTRI["rocblas_custom_trtri_device<IB><br/>Device-level recursive inversion"]
    PHASE2A --> GEMM_BLOCK["rocblas_trtri_gemm_block<br/>Off-diagonal computation via GEMM"]
    PHASE2B --> GEMM_BLOCK
    PHASE2C --> GEMM_BLOCK
```

`rocblas_trtri_trsm_template` is the key function that inverts diagonal blocks of A for use by TRSM:

**Block structure** (for NB=128, IB=16, IBD=8):
- Divides n into blocks of size NB×NB
- Each NB×NB block is subdivided into IBD diagonal blocks of size IB×IB
- Inverts the IB×IB diagonal blocks using `rocblas_trtri_trsm_kernel`
- Fills off-diagonal portions using GEMM operations

**Sources**: [library/src/blas3/trtri_trsm.hpp:124-400]()

### Large Matrix Path

For matrices larger than NB, `rocblas_trtri_large` uses the recursive algorithm:

```mermaid
graph TD
    START["rocblas_trtri_large"]
    
    DIAG_INVERT["Invert NB×NB diagonal blocks<br/>rocblas_trtri_diagonal_kernel"]
    FILL_ZEROS["Fill non-triangular elements with zeros"]
    
    LOOP_START["For each NB×NB block"]
    OFF_DIAG["Compute off-diagonal blocks<br/>rocblas_trtri_gemm_block"]
    LOOP_END{"More blocks?"}
    
    REMAINDER{"n % NB != 0?"}
    REM_INVERT["Invert remainder block<br/>rocblas_trtri_remainder_kernel"]
    
    DONE["Return"]
    
    START --> DIAG_INVERT
    DIAG_INVERT --> FILL_ZEROS
    FILL_ZEROS --> LOOP_START
    LOOP_START --> OFF_DIAG
    OFF_DIAG --> LOOP_END
    LOOP_END -->|Yes| LOOP_START
    LOOP_END -->|No| REMAINDER
    REMAINDER -->|Yes| REM_INVERT
    REMAINDER -->|No| DONE
    REM_INVERT --> DONE
```

**Sources**: [library/src/blas3/rocblas_trtri.hpp:780-850]()

### Small Matrix Path

For matrices where n ≤ NB, `rocblas_trtri_small` directly inverts the matrix:

1. Fills non-triangular portion with zeros
2. Launches `rocblas_trtri_small_kernel` which calls `rocblas_trtri_device<NB>`
3. Entire computation done in shared memory on GPU

**Sources**: [library/src/blas3/rocblas_trtri.hpp:512-583]()

## Block Size Configuration

The block sizes are critical for performance and are defined in `rocblas_block_sizes.h`:

| Constant | Typical Value | Purpose |
|----------|---------------|---------|
| `ROCBLAS_TRSM_NB` | 128 | Block size for TRSM operations |
| `ROCBLAS_TRTRI_NB` | 16 | Block size for small TRTRI |
| `NB` | 128 | Large block size in templates |
| `IB` | NB/8 = 16 | Small block size (1/8 of NB) |
| `IBD` | 8 | Number of diagonal blocks in NB |
| `JB` | IB×4 = 64 | Medium block size |

These values are tuned for AMD GPU architectures and balance:
- Shared memory usage
- Thread occupancy
- Memory bandwidth
- Instruction throughput

**Sources**: [library/src/blas3/trtri_trsm.hpp:154-156](), [library/src/blas3/trtri_trsm.hpp:230]()

## Memory Management and Workspace

### TRSM Workspace Allocation

TRSM requires temporary device memory for:

| Workspace | Size | Purpose |
|-----------|------|---------|
| `w_x_temp` | `m×n×sizeof(T)` or smaller | Temporary solution storage |
| `w_x_temparr` | `batch_count×sizeof(T*)` | Batched pointer array |
| `invA` | `NB×k×batch_count×sizeof(T)` | Inverted diagonal blocks |
| `invAarr` | `batch_count×sizeof(T*)` | Batched invA pointer array |

If user supplies `invA` via extended API, memory for invA is not allocated.

**Memory Query**: Applications can query required memory size by setting the handle to device memory size query mode before calling TRSM.

**Sources**: [library/src/blas3/rocblas_trsm.hpp:148-163]()

### TRTRI Workspace Allocation

TRTRI requires temporary memory for intermediate computations:

```cpp
size_t els = rocblas_internal_trtri_temp_elements(n, 1);
size_t size = els * batch_count * sizeof(T);
```

The `rocblas_internal_trtri_temp_elements` function calculates required workspace based on:
- Matrix size n
- Block size NB
- Whether exact blocks (n % NB == 0)

**Sources**: [library/src/blas3/rocblas_trtri.cpp:54-59]()

## Numerical Considerations

### Diagonal Handling

For non-unit diagonal triangular matrices:
- Diagonal elements are inverted: `A[i,i] ← 1/A[i,i]`
- Zero diagonal elements result in `NaN` or `Inf` (undefined behavior)
- Checking for singularity is user's responsibility

For unit diagonal triangular matrices:
- Diagonal is assumed to be 1.0 and not accessed
- Saves computation and avoids potential numerical issues

**Sources**: [library/src/blas3/rocblas_trtri.hpp:128-142]()

### Fill Mode and Zero Padding

When inverting or solving with triangular matrices:
- Non-triangular portions are explicitly zeroed
- `rocblas_trtri_fill` kernel zeros appropriate triangle
- Ensures numerical correctness when blocks don't align perfectly

**Sources**: [library/src/blas3/rocblas_trtri.hpp:389-434]()

## Performance Optimization Strategies

### Supplied invA Optimization

For repeated TRSM calls with the same matrix A:
1. Compute `invA` once using `rocblas_trtri_trsm_template`
2. Supply pre-computed `invA` to subsequent `rocblas_trsm_ex` calls
3. Eliminates redundant inversion computation

```cpp
// First call: compute and save invA
rocblas_trsm_ex(..., invA, invA_size, ...);

// Subsequent calls: reuse invA
rocblas_trsm_ex(..., invA, invA_size, ...);
```

**Sources**: [library/src/blas3/rocblas_trsm.cpp:28-73]()

### Batched Processing

Batched variants improve performance for multiple independent solves:
- Amortizes kernel launch overhead
- Better GPU utilization
- Single API call for multiple operations

**Strided batched** is most efficient when matrices are contiguous in memory.

**Sources**: [library/src/blas3/rocblas_trsm_batched.cpp:1-75](), [library/src/blas3/rocblas_trsm_strided_batched.cpp:1-80]()

### Shared Memory Optimization

Small matrix paths exploit shared memory:
- Entire matrix fits in shared memory (≤16×16 or ≤32×32)
- Eliminates global memory traffic during computation
- Significantly faster than large matrix path for small problems

**Sources**: [library/src/blas3/rocblas_trtri.hpp:512-583]()

## Data Type Support

All functions support four data types with corresponding type prefixes:

| Prefix | Type | Description |
|--------|------|-------------|
| `s` | `float` | Single precision real |
| `d` | `double` | Double precision real |
| `c` | `rocblas_float_complex` | Single precision complex |
| `z` | `rocblas_double_complex` | Double precision complex |

Example: `rocblas_strsm`, `rocblas_dtrsm`, `rocblas_ctrsm`, `rocblas_ztrsm`

**Sources**: [library/src/blas3/rocblas_trtri.cpp:30-39](), [library/src/blas3/rocblas_trtri_batched.cpp:31-40]()

## Error Handling and Validation

### Argument Validation

Both TRSM and TRTRI perform comprehensive argument validation:

**TRSM validation** ([library/src/blas3/rocblas_trsm.hpp:30-74]()):
- `side` must be left or right
- `uplo` must be lower or upper
- `transA` must be none, transpose, or conjugate transpose
- `diag` must be unit or non-unit
- Dimension checks: `m, n, batch_count ≥ 0`
- Leading dimension checks: `lda ≥ k`, `ldb ≥ m` where k = m (left) or n (right)
- Pointer validation (unless quick return or device memory size query)

**TRTRI validation** ([library/src/blas3/rocblas_trtri.hpp:32-59]()):
- `uplo` must be lower or upper
- `diag` must be unit or non-unit
- Dimension checks: `n, batch_count ≥ 0`
- Leading dimension checks: `lda ≥ n`, `ldinvA ≥ n`
- Pointer validation for A and invA

### Return Status Codes

| Status | Condition |
|--------|-----------|
| `rocblas_status_success` | Operation completed successfully |
| `rocblas_status_invalid_handle` | NULL handle |
| `rocblas_status_invalid_value` | Invalid enum value (side, uplo, trans, diag) |
| `rocblas_status_invalid_size` | Invalid dimension (negative or inconsistent) |
| `rocblas_status_invalid_pointer` | NULL pointer when required |
| `rocblas_status_memory_error` | Device memory allocation failed |
| `rocblas_status_not_implemented` | Feature not yet implemented |

**Sources**: [library/src/blas3/rocblas_trsm.hpp:30-74](), [library/src/blas3/rocblas_trtri.hpp:32-59]()

---

# Page: Symmetric and Hermitian Operations

# Symmetric and Hermitian Operations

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



## Purpose and Scope

This document describes the symmetric and Hermitian matrix operations in rocBLAS Level 3. These operations efficiently exploit the symmetry properties of matrices to perform matrix-matrix computations with reduced memory access and computational requirements.

This page covers:
- **SYMM/HEMM**: Matrix multiply with a symmetric or Hermitian matrix
- **SYRK/HERK**: Symmetric or Hermitian rank-k update
- **SYR2K/HER2K**: Symmetric or Hermitian rank-2k update  
- **SYRKX/HERKX**: Symmetric or Hermitian rank-k update with separate input matrices

For general matrix multiply operations (GEMM), see page 3. For triangular matrix operations (TRSM/TRMM), see [6.1](#6.1).

Sources: [docs/reference/level-3.rst:59-389](), [CHANGELOG.md:74-509]()

## Function Categories

### SYMM and HEMM: Matrix Multiply with Symmetric/Hermitian Matrix

```mermaid
graph TB
    subgraph "SYMM/HEMM Operation"
        Input["C ← α·A·B + β·C<br/>or<br/>C ← α·B·A + β·C"]
        A["Matrix A<br/>(Symmetric/Hermitian)"]
        B["Matrix B<br/>(General)"]
        C["Matrix C<br/>(General)"]
        Side["rocblas_side<br/>left or right"]
        Uplo["rocblas_fill<br/>upper or lower"]
    end
    
    Input --> A
    Input --> B
    Input --> C
    Side --> Input
    Uplo --> A
    
    subgraph "Data Type Variants"
        SSYMM["rocblas_ssymm<br/>float"]
        DSYMM["rocblas_dsymm<br/>double"]
        CSYMM["rocblas_csymm<br/>complex float"]
        ZSYMM["rocblas_zsymm<br/>complex double"]
        CHEMM["rocblas_chemm<br/>complex float"]
        ZHEMM["rocblas_zhemm<br/>complex double"]
    end
    
    subgraph "Batched Variants"
        Regular["Standard"]
        Batched["_batched<br/>Array of pointers"]
        StridedBatched["_strided_batched<br/>Strided offsets"]
    end
```

**SYMM** performs matrix multiplication where matrix A is symmetric. **HEMM** is the Hermitian variant where matrix A is Hermitian (complex conjugate transpose equals itself). Only the upper or lower triangle of A is accessed, specified by the `uplo` parameter. The `side` parameter determines whether A is on the left (C = α·A·B + β·C) or right (C = α·B·A + β·C).

Sources: [docs/reference/level-3.rst:59-96](), [docs/reference/level-3.rst:287-311]()

### SYRK and HERK: Rank-K Updates

```mermaid
graph TB
    subgraph "SYRK/HERK Operation"
        Operation["C ← α·A·A^T + β·C<br/>or<br/>C ← α·A^T·A + β·C"]
        InputA["Matrix A"]
        OutputC["Matrix C<br/>(Symmetric/Hermitian)"]
        Trans["rocblas_operation<br/>N or T/C"]
        Uplo["rocblas_fill<br/>upper or lower"]
    end
    
    Operation --> InputA
    Operation --> OutputC
    Trans --> Operation
    Uplo --> OutputC
    
    subgraph "Parameters"
        N["n: Dimension of C"]
        K["k: Inner dimension"]
        Alpha["α: Scalar multiplier"]
        Beta["β: Scalar multiplier"]
    end
    
    subgraph "Use Cases"
        Covariance["Covariance matrices"]
        Gram["Gram matrices"]
        Normal["Normal equations"]
    end
```

**SYRK** performs a symmetric rank-k update: C ← α·op(A)·op(A)^T + β·C where C is symmetric. **HERK** is the Hermitian variant where C is Hermitian and the operation uses conjugate transpose. Only the upper or lower triangle of C is updated.

When `trans == rocblas_operation_none`:
- C ← α·A·A^T + β·C  
- A is n×k, C is n×n

When `trans == rocblas_operation_transpose` (or `conjugate_transpose` for HERK):
- C ← α·A^T·A + β·C
- A is k×n, C is n×n

Sources: [docs/reference/level-3.rst:97-134](), [docs/reference/level-3.rst:313-337](), [CHANGELOG.md:74]()

### SYR2K and HER2K: Rank-2K Updates

```mermaid
graph TB
    subgraph "SYR2K/HER2K Operation"
        Operation["C ← α·A·B^T + α·B·A^T + β·C<br/>or<br/>C ← α·A^T·B + α·B^T·A + β·C"]
        InputA["Matrix A"]
        InputB["Matrix B"]
        OutputC["Matrix C<br/>(Symmetric/Hermitian)"]
    end
    
    Operation --> InputA
    Operation --> InputB
    Operation --> OutputC
    
    subgraph "Key Properties"
        Symmetric["Result is symmetric:<br/>α·A·B^T + α·B·A^T"]
        TwoInputs["Two input matrices<br/>A and B"]
        SingleAlpha["Single scalar α<br/>for both terms"]
    end
```

**SYR2K** performs a symmetric rank-2k update: C ← α·(A·B^T + B·A^T) + β·C where C is symmetric. **HER2K** is the Hermitian variant. These operations are useful for updating symmetric/Hermitian matrices with two separate rank-k contributions.

The key difference from SYRK is that SYR2K/HER2K use two different matrices (A and B) rather than using A twice.

Sources: [docs/reference/level-3.rst:135-172](), [docs/reference/level-3.rst:339-363](), [CHANGELOG.md:251-252,338]()

### SYRKX and HERKX: Extended Rank-K Updates

```mermaid
graph TB
    subgraph "SYRKX/HERKX vs SYRK/HERK"
        SYRK_OP["SYRK:<br/>C ← α·A·A^T + β·C"]
        SYRKX_OP["SYRKX:<br/>C ← α·A·B^T + β·C"]
        
        SYRK_OP -.Generalization.-> SYRKX_OP
    end
    
    subgraph "SYRKX Flexibility"
        SameMatrix["When A == B:<br/>Equivalent to SYRK"]
        DiffMatrix["When A != B:<br/>More general update"]
        Performance["Can leverage<br/>optimized kernels"]
    end
    
    SYRKX_OP --> SameMatrix
    SYRKX_OP --> DiffMatrix
    SYRKX_OP --> Performance
```

**SYRKX** performs C ← α·op(A)·op(B)^T + β·C where C is symmetric. **HERKX** is the Hermitian variant. These are generalizations of SYRK/HERK that allow A and B to be different matrices. When A and B are the same, SYRKX/HERKX behave identically to SYRK/HERK.

The implementation leverages the optimized SYRKX/HERKX kernels even for SYRK/HERK operations to improve performance.

Sources: [docs/reference/level-3.rst:173-210](), [docs/reference/level-3.rst:365-389](), [CHANGELOG.md:366-367,509]()

## API Structure and Variants

### Function Naming Convention

```mermaid
graph LR
    Prefix["rocblas_"]
    DataType["s/d/c/z/cs/zd"]
    Operation["symm/hemm/syrk/herk/syr2k/her2k/syrkx/herkx"]
    Suffix["_batched/_strided_batched/_64"]
    
    Prefix --> DataType
    DataType --> Operation
    Operation --> Suffix
    
    subgraph "Data Types"
        S["s: float"]
        D["d: double"]
        C["c: complex float"]
        Z["z: complex double"]
    end
```

All symmetric and Hermitian operations follow rocBLAS naming conventions:
- Prefix: `rocblas_`
- Data type letter: `s` (float), `d` (double), `c` (complex float), `z` (complex double)
- Operation name: `symm`, `hemm`, `syrk`, `herk`, `syr2k`, `her2k`, `syrkx`, `herkx`
- Optional suffix: `_batched`, `_strided_batched`, `_64`

Sources: [library/include/internal/rocblas-functions.h]()

### Data Type Support

| Operation | Real (s/d) | Complex (c/z) | Notes |
|-----------|------------|---------------|-------|
| SYMM | ✓ | ✓ | All 4 types |
| HEMM | ✗ | ✓ | Complex only (c/z) |
| SYRK | ✓ | ✓ | All 4 types |
| HERK | ✗ | ✓ | Complex only (c/z) |
| SYR2K | ✓ | ✓ | All 4 types |
| HER2K | ✗ | ✓ | Complex only (c/z) |
| SYRKX | ✓ | ✓ | All 4 types |
| HERKX | ✗ | ✓ | Complex only (c/z) |

**Note**: Hermitian operations (HEMM, HERK, HER2K, HERKX) only support complex data types because Hermitian matrices require complex conjugation. For real matrices, symmetric operations provide equivalent functionality.

Sources: [docs/reference/level-3.rst:59-389]()

### Batched Operation Variants

```mermaid
graph TB
    subgraph "Standard Operation"
        Std["rocblas_Xsymm<br/>Single matrix operation"]
    end
    
    subgraph "Batched Variant"
        Batch["rocblas_Xsymm_batched"]
        PtrArray["Array of device pointers:<br/>const T* const A[]<br/>const T* const B[]<br/>T* const C[]"]
        BatchCount["batch_count parameter"]
        
        Batch --> PtrArray
        Batch --> BatchCount
    end
    
    subgraph "Strided Batched Variant"
        Strided["rocblas_Xsymm_strided_batched"]
        SinglePtr["Single device pointer:<br/>const T* A<br/>const T* B<br/>T* C"]
        Strides["Stride parameters:<br/>stride_A<br/>stride_B<br/>stride_C"]
        StridedCount["batch_count parameter"]
        
        Strided --> SinglePtr
        Strided --> Strides
        Strided --> StridedCount
    end
    
    Std -.Multiple problems.-> Batch
    Std -.Contiguous problems.-> Strided
```

Each symmetric/Hermitian operation has three variants:

1. **Standard**: Operates on a single pair/triple of matrices
2. **Batched** (`_batched`): Operates on multiple independent problems using arrays of device pointers
3. **Strided Batched** (`_strided_batched`): Operates on multiple problems stored contiguously in memory with regular strides

The batched variants allow processing multiple independent operations in a single function call, which can improve performance by amortizing kernel launch overhead and enabling better resource utilization.

Sources: [docs/reference/level-3.rst:59-389]()

### ILP64 Support

All symmetric and Hermitian operations support the ILP64 interface with `_64` suffix. In the ILP64 API:
- All `rocblas_int` parameters become `int64_t`
- The `_64` suffix is appended to function names (e.g., `rocblas_ssymm_64`)
- Behavior is identical to the standard API for values within the 32-bit range

**Current Limitations**:
- **SYMM/HEMM**: Parameter `m` (for left side) or `n` (for right side) larger than `int32_t` max value not supported
- **SYRK/HERK/SYR2K/HER2K/SYRKX/HERKX**: Parameter `n` larger than `int32_t` max value not supported

These limitations exist because the internal implementations have not yet been extended to handle such large matrix dimensions, which would require impractical amounts of memory.

Sources: [docs/reference/level-3.rst:72-389](), [docs/conceptual/rocblas-design-notes.rst:168-182]()

## Mathematical Operations

### SYMM/HEMM Mathematical Formulation

**SYMM (Symmetric Matrix Multiply)**:
```
If side == rocblas_side_left:
    C := α·A·B + β·C
    where A is m×m symmetric

If side == rocblas_side_right:
    C := α·B·A + β·C
    where A is n×n symmetric
```

**HEMM (Hermitian Matrix Multiply)**:
```
If side == rocblas_side_left:
    C := α·A·B + β·C
    where A is m×m Hermitian (A^H = A)

If side == rocblas_side_right:
    C := α·B·A + β·C
    where A is n×n Hermitian
```

For both operations:
- `uplo` specifies whether to read upper (`rocblas_fill_upper`) or lower (`rocblas_fill_lower`) triangle of A
- Only the specified triangle is accessed; the other triangle is assumed by symmetry
- For Hermitian matrices, diagonal elements must be real

Sources: [library/include/internal/rocblas-functions.h]()

### SYRK/HERK Mathematical Formulation

**SYRK (Symmetric Rank-K Update)**:
```
If trans == rocblas_operation_none:
    C := α·A·A^T + β·C
    A is n×k, C is n×n

If trans == rocblas_operation_transpose:
    C := α·A^T·A + β·C
    A is k×n, C is n×n
```

**HERK (Hermitian Rank-K Update)**:
```
If trans == rocblas_operation_none:
    C := α·A·A^H + β·C
    A is n×k, C is n×n

If trans == rocblas_operation_conjugate_transpose:
    C := α·A^H·A + β·C
    A is k×n, C is n×n
```

Where:
- `A^T` denotes transpose
- `A^H` denotes conjugate transpose (Hermitian transpose)
- Only upper or lower triangle of C is updated (specified by `uplo`)
- For HERK, `alpha` is real but C is complex

Sources: [library/include/internal/rocblas-functions.h]()

### SYR2K/HER2K Mathematical Formulation

**SYR2K (Symmetric Rank-2K Update)**:
```
If trans == rocblas_operation_none:
    C := α·(A·B^T + B·A^T) + β·C
    A and B are n×k, C is n×n

If trans == rocblas_operation_transpose:
    C := α·(A^T·B + B^T·A) + β·C
    A and B are k×n, C is n×n
```

**HER2K (Hermitian Rank-2K Update)**:
```
If trans == rocblas_operation_none:
    C := α·A·B^H + conj(α)·B·A^H + β·C
    A and B are n×k, C is n×n

If trans == rocblas_operation_conjugate_transpose:
    C := α·A^H·B + conj(α)·B^H·A + β·C
    A and B are k×n, C is n×n
```

Note the special handling in HER2K where the second term uses `conj(α)` to ensure the result remains Hermitian.

Sources: [library/include/internal/rocblas-functions.h]()

### SYRKX/HERKX Mathematical Formulation

**SYRKX** (Symmetric Rank-K Update with different matrices):
```
If trans == rocblas_operation_none:
    C := α·A·B^T + β·C
    A and B are n×k, C is n×n

If trans == rocblas_operation_transpose:
    C := α·A^T·B + β·C
    A and B are k×n, C is n×n
```

**HERKX** (Hermitian Rank-K Update with different matrices):
```
If trans == rocblas_operation_none:
    C := α·A·B^H + β·C
    A and B are n×k, C is n×n

If trans == rocblas_operation_conjugate_transpose:
    C := α·A^H·B + β·C
    A and B are k×n, C is n×n
```

When A == B, SYRKX/HERKX produce the same results as SYRK/HERK respectively.

Sources: [library/include/internal/rocblas-functions.h]()

## Implementation Architecture

### Block-Recursive Algorithm Strategy

```mermaid
graph TB
    subgraph "Traditional Approach"
        TradSimple["Simple blocked algorithm"]
        TradPerf["Limited recursion depth"]
        TradCache["Less cache-efficient"]
    end
    
    subgraph "Block-Recursive Algorithm"
        RecPartition["Partition matrix<br/>into blocks"]
        RecRecurse["Recursive subdivision<br/>for large blocks"]
        RecBase["Base case:<br/>Small block direct compute"]
        RecCombine["Combine results"]
        
        RecPartition --> RecRecurse
        RecRecurse --> RecBase
        RecBase --> RecCombine
    end
    
    subgraph "Benefits"
        CacheOpt["Improved cache locality"]
        Parallel["Better parallelism"]
        Scalability["Better scaling for<br/>large matrices"]
    end
    
    RecCombine --> CacheOpt
    RecCombine --> Parallel
    RecCombine --> Scalability
```

The symmetric and Hermitian operations use a **block-recursive algorithm** for improved performance. This algorithm was introduced to significantly enhance performance across various problem sizes.

Key features:
- **Recursive partitioning**: Large matrices are recursively subdivided into smaller blocks
- **Cache optimization**: Block sizes are chosen to maximize cache reuse
- **Improved parallelism**: Recursive structure exposes more parallelism
- **Better scaling**: Performance improvements particularly noticeable for large matrices

Operations using block-recursive algorithm:
- SYMM/HEMM (introduced in ROCm 5.3)
- SYRK/HERK (optimized using SYRKX/HERKX implementation)
- SYR2K/HER2K (introduced in ROCm 5.2)
- SYRKX/HERKX (base implementation, others leverage this)

Sources: [CHANGELOG.md:338,366-368]()

### Performance Optimization History

```mermaid
gantt
    title Symmetric/Hermitian Operations Performance Improvements
    dateFormat YYYY-MM
    axisFormat %Y-%m
    
    section SYMM/HEMM
    Block-recursive algorithm :2022-06, 2022-08
    
    section SYR2K/HER2K
    Initial optimization :2022-04, 2022-06
    Block-recursive algorithm :2022-06, 2022-08
    
    section SYRKX/HERKX
    HERKX optimization :2022-06, 2022-08
    
    section SYRK/HERK
    Leverage SYRKX/HERKX :2022-06, 2022-08
    Specific size optimization :2024-01, 2024-03
```

**Major optimization milestones**:

1. **ROCm 5.2 (2022)**:
   - SYR2K/HER2K: Significant performance improvement using block-recursive algorithm
   - Performance gains for single, double, and complex precisions

2. **ROCm 5.3 (2022)**:
   - TRMM block-recursive: Foundation algorithm developed
   - HERKX: Performance improvements for all sizes and data types
   - SYRK/HERK: Improved by leveraging optimized SYRKX/HERKX code
   - SYMM/HEMM: Performance improvements for all sizes using block-recursive algorithm

3. **ROCm 6.4 (2024)**:
   - SYRK/HERK: Targeted optimization for specific problem sizes (k > 500 && n < 4000)

Sources: [CHANGELOG.md:74,251-252,338,366-368,509]()

### Code Organization

```mermaid
graph TB
    subgraph "API Layer"
        API_SYMM["rocblas_Xsymm<br/>rocblas_Xsymm_batched<br/>rocblas_Xsymm_strided_batched"]
        API_HEMM["rocblas_Xhemm<br/>rocblas_Xhemm_batched<br/>rocblas_Xhemm_strided_batched"]
        API_SYRK["rocblas_Xsyrk<br/>rocblas_Xsyr2k<br/>rocblas_Xsyrkx"]
        API_HERK["rocblas_Xherk<br/>rocblas_Xher2k<br/>rocblas_Xherkx"]
    end
    
    subgraph "Implementation Layer"
        IMPL["library/src/blas3/"]
        IMPL_SYMM["rocblas_symm.cpp"]
        IMPL_HEMM["rocblas_hemm.cpp"]
        IMPL_SYRK["rocblas_syrk.cpp<br/>rocblas_syr2k.cpp<br/>rocblas_syrkx.cpp"]
        IMPL_HERK["rocblas_herk.cpp<br/>rocblas_her2k.cpp<br/>rocblas_herkx.cpp"]
    end
    
    subgraph "Source Implementation"
        SRC["Source kernels"]
        SRC_FALLBACK["Fallback implementations<br/>for non-Tensile builds"]
        SRC_SMALL["Optimized small size<br/>kernels"]
    end
    
    subgraph "Backend Selection"
        TENSILE["Tensile Backend<br/>Architecture-specific<br/>optimized kernels"]
        HIPBLASLT["hipBLASLt Backend<br/>(gfx12+)"]
    end
    
    API_SYMM --> IMPL_SYMM
    API_HEMM --> IMPL_HEMM
    API_SYRK --> IMPL_SYRK
    API_HERK --> IMPL_HERK
    
    IMPL_SYMM --> SRC
    IMPL_HEMM --> SRC
    IMPL_SYRK --> SRC
    IMPL_HERK --> SRC
    
    IMPL_SYMM --> TENSILE
    IMPL_SYRK --> TENSILE
    
    SRC --> SRC_FALLBACK
    SRC --> SRC_SMALL
```

Symmetric and Hermitian operations are organized as follows:

**Source files** (located in `library/src/blas3/`):
- Individual `.cpp` files for each operation type
- Implementation files (`.hpp`) with templated internal functions
- Kernel files (`_kernels.cpp`) with device code

**ILP64 implementations** (located in `library/src/src64/blas3/`):
- Separate `_64.cpp` files for ILP64 variants
- Share core implementation with standard API through templates

**Integration points**:
- Most operations can use Tensile backend for optimized execution
- Source implementations provide fallback for builds without Tensile
- Backend selection handled automatically based on problem characteristics

Sources: [library/src/blas3/](), [docs/how-to/Programmers_Guide.rst:37-93]()

## Common Parameters and Enumerations

### rocblas_fill Enumeration

```mermaid
graph LR
    subgraph "Matrix Storage"
        Full["Full matrix stored"]
        UpperOnly["Upper triangle only<br/>rocblas_fill_upper"]
        LowerOnly["Lower triangle only<br/>rocblas_fill_lower"]
    end
    
    subgraph "Upper Triangle"
        UpperViz["■ ■ ■ ■<br/>· ■ ■ ■<br/>· · ■ ■<br/>· · · ■"]
    end
    
    subgraph "Lower Triangle"
        LowerViz["■ · · ·<br/>■ ■ · ·<br/>■ ■ ■ ·<br/>■ ■ ■ ■"]
    end
    
    UpperOnly --> UpperViz
    LowerOnly --> LowerViz
```

The `rocblas_fill` parameter specifies which triangle of a symmetric/Hermitian matrix is stored and accessed:

- `rocblas_fill_upper = 121`: Upper triangle and diagonal are stored
- `rocblas_fill_lower = 122`: Lower triangle and diagonal are stored
- `rocblas_fill_full = 123`: Full matrix (not typically used for symmetric operations)

**Usage**: All symmetric and Hermitian operations use this parameter to determine which triangle of the matrix to read. The other triangle is never accessed and can contain arbitrary data.

Sources: [library/include/internal/rocblas-types.h:133-138]()

### rocblas_side Enumeration

```mermaid
graph TB
    subgraph "SYMM/HEMM Side Parameter"
        LeftSide["rocblas_side_left<br/>C = α·A·B + β·C<br/>A is m×m"]
        RightSide["rocblas_side_right<br/>C = α·B·A + β·C<br/>A is n×n"]
    end
    
    subgraph "Matrix Dimensions"
        LeftDim["Left: A is m×m<br/>B is m×n<br/>C is m×n"]
        RightDim["Right: A is n×n<br/>B is m×n<br/>C is m×n"]
    end
    
    LeftSide --> LeftDim
    RightSide --> RightDim
```

The `rocblas_side` parameter is used in SYMM/HEMM to specify the position of the symmetric/Hermitian matrix:

- `rocblas_side_left = 141`: A is on the left in the product (C = α·A·B + β·C)
- `rocblas_side_right = 142`: A is on the right in the product (C = α·B·A + β·C)

This parameter affects the dimensions of matrix A and the order of operations.

Sources: [library/include/internal/rocblas-types.h:149-157]()

### Common Function Parameters

All symmetric and Hermitian operations share these common parameter types:

| Parameter | Type | Description |
|-----------|------|-------------|
| `handle` | `rocblas_handle` | Handle to rocBLAS context |
| `uplo` | `rocblas_fill` | Upper or lower triangle specification |
| `trans` | `rocblas_operation` | Transpose operation (N, T, or C) |
| `side` | `rocblas_side` | Left or right (SYMM/HEMM only) |
| `n`, `k` | `rocblas_int` or `int64_t` | Matrix dimensions |
| `alpha`, `beta` | Pointer to scalar | Scaling factors |
| Leading dimensions | `rocblas_int` or `int64_t` | Array strides (lda, ldb, ldc) |
| `batch_count` | `rocblas_int` or `int64_t` | Number of batches (batched variants) |
| Strides | `rocblas_stride` | Offsets between batches (strided variants) |

Sources: [library/include/internal/rocblas-functions.h]()

## Usage Considerations

### Pointer Mode

Symmetric and Hermitian operations support both host and device pointer modes for scalar parameters (`alpha` and `beta`):

**Host pointer mode** (`rocblas_pointer_mode_host`):
- Scalars are passed from host memory
- Function call is synchronous for scalar access
- More convenient for simple applications

**Device pointer mode** (`rocblas_pointer_mode_device`):
- Scalars are passed from device memory
- Enables fully asynchronous execution
- Required for optimal performance in pipelined applications

Set pointer mode using:
```c
rocblas_set_pointer_mode(handle, rocblas_pointer_mode_device);
```

Sources: [docs/conceptual/rocblas-design-notes.rst:196-225](), [library/include/internal/rocblas-auxiliary.h:54-61]()

### Special Cases and Quick Returns

These operations implement quick-return paths for common edge cases:

**Zero dimensions**: When `m == 0` or `n == 0`, functions return immediately with `rocblas_status_success`

**Beta special values**:
- When `beta == 1` and `alpha == 0`: C is unchanged, quick return
- When `beta == 0`: C is overwritten without reading initial values

**Alpha zero**: When `alpha == 0`, only the beta scaling is applied (C := β·C)

These optimizations avoid unnecessary computation and memory access.

Sources: [CHANGELOG.md:568]()

### Memory Requirements

Symmetric and Hermitian operations typically do not require temporary device memory allocation. They operate directly on input and output matrices. This makes them:

- **Asynchronous by default**: No synchronization for memory allocation
- **Predictable performance**: No allocation-related overhead
- **Simple to use**: No need to pre-allocate workspace

For batched variants with large batch counts, ensure sufficient device memory is available for all matrix instances.

Sources: [docs/how-to/Programmers_Guide.rst:319-542]()

### Numerical Considerations

**Hermitian matrix requirements**:
- Diagonal elements must be real (imaginary part ignored)
- Off-diagonal elements satisfy: A[j,i] = conj(A[i,j])
- The library only verifies the upper or lower triangle as specified

**Symmetric matrix requirements**:
- Matrix satisfies: A[j,i] = A[i,j]
- Only the specified triangle is accessed

**Precision considerations**:
- For HERK operations, `alpha` is real but matrices are complex
- For HER2K, the second term uses `conj(alpha)` to maintain Hermitian property
- Results may differ slightly between different implementations due to floating-point rounding

Sources: [library/include/internal/rocblas-functions.h]()

---

# Page: Advanced Features

# Advanced Features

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



This document describes specialized capabilities of rocBLAS that extend beyond the standard BLAS API. These features enable integration with Fortran applications and support for large-scale problems requiring 64-bit integer addressing.

For core BLAS functionality, see [BLAS Function Organization](#2.1). For general programming guidance, see [Program with rocBLAS](#2.2).

## Fortran Bindings

rocBLAS provides comprehensive Fortran interfaces that allow Fortran applications to call rocBLAS functions using native Fortran syntax and conventions. The Fortran bindings are automatically generated and maintained alongside the C API.

### Architecture Overview

```mermaid
graph TD
    subgraph "Fortran Application Layer"
        FortranApp["Fortran User Code"]
        FortranModule["rocblas_module.f90<br/>USE rocblas"]
    end
    
    subgraph "Fortran Interface Layer"
        FortranEnums["rocblas_enums module<br/>Enumerations & Constants"]
        FortranFuncs["rocblas module<br/>Function Interfaces"]
    end
    
    subgraph "ISO C Binding Layer"
        ISOCBindings["ISO_C_BINDING interfaces<br/>bind(c, name='...')"]
        TypeConversion["Type Mapping<br/>c_int, c_ptr, c_float, etc."]
    end
    
    subgraph "C Library Layer"
        CAPI["rocblas C API<br/>librocblas.so"]
        CHeaders["rocblas-functions.h<br/>rocblas-auxiliary.h"]
    end
    
    FortranApp --> FortranModule
    FortranModule --> FortranEnums
    FortranModule --> FortranFuncs
    FortranFuncs --> ISOCBindings
    ISOCBindings --> TypeConversion
    TypeConversion --> CAPI
    CAPI --> CHeaders
    
    FortranEnums -.->|"Mirrors"| CHeaders
```

**Fortran Binding Architecture**

The Fortran bindings use Fortran's ISO C binding feature to create direct, type-safe interfaces to the rocBLAS C library without requiring additional wrapper libraries.

Sources: [library/include/rocblas_module.f90:1-46](), [clients/include/rocblas_fortran.f90:1-30]()

### Module Structure

The Fortran interface is organized into two modules contained in `rocblas_module.f90`:

#### rocblas_enums Module

Defines enumerated types matching the C API enumerations:

| Enumeration | Fortran Constants | C Equivalent |
|-------------|-------------------|--------------|
| `rocblas_operation_` | `rocblas_operation_none`, `rocblas_operation_transpose`, `rocblas_operation_conjugate_transpose` | `rocblas_operation` |
| `rocblas_fill_` | `rocblas_fill_upper`, `rocblas_fill_lower`, `rocblas_fill_full` | `rocblas_fill` |
| `rocblas_diagonal_` | `rocblas_diagonal_non_unit`, `rocblas_diagonal_unit` | `rocblas_diagonal` |
| `rocblas_side_` | `rocblas_side_left`, `rocblas_side_right`, `rocblas_side_both` | `rocblas_side` |
| `rocblas_status_` | `rocblas_status_success`, `rocblas_status_invalid_handle`, etc. | `rocblas_status` |
| `rocblas_datatype_` | `rocblas_datatype_f32_r`, `rocblas_datatype_f64_r`, etc. | `rocblas_datatype` |
| `rocblas_pointer_mode_` | `rocblas_pointer_mode_host`, `rocblas_pointer_mode_device` | `rocblas_pointer_mode` |

Sources: [library/include/rocblas_module.f90:24-104]()

#### rocblas Module

Provides function interfaces using ISO C binding. Each function uses `bind(c, name='...')` to link directly to the C implementation:

```fortran
function rocblas_sscal(handle, n, alpha, x, incx) &
    bind(c, name='rocblas_sscal')
    use iso_c_binding
    use rocblas_enums
    implicit none
    integer(kind(rocblas_status_success)) :: rocblas_sscal
    type(c_ptr), value :: handle
    integer(c_int), value :: n
    type(c_ptr), value :: alpha
    type(c_ptr), value :: x
    integer(c_int), value :: incx
end function rocblas_sscal
```

Sources: [library/include/rocblas_module.f90:353-365]()

### Type Mapping

The Fortran interface uses ISO C binding types to ensure binary compatibility:

| Fortran Type | C Type | Usage |
|--------------|--------|-------|
| `type(c_ptr)` | `void*` or specific pointer types | Handles, arrays, scalar pointers |
| `integer(c_int)` | `int32_t` / `rocblas_int` | Dimensions, increments, batch counts |
| `integer(c_int64_t)` | `int64_t` | ILP64 function arguments |
| `real(c_float)` | `float` | Single precision scalars (when passed by value) |
| `real(c_double)` | `double` | Double precision scalars (when passed by value) |
| `complex(c_float_complex)` | `rocblas_float_complex` | Single precision complex |
| `complex(c_double_complex)` | `rocblas_double_complex` | Double precision complex |

Scalar parameters (`alpha`, `beta`) are passed as `type(c_ptr)` because they can be located on either host or device memory, controlled by the pointer mode setting.

Sources: [library/include/rocblas_module.f90:195-258]()

### Testing Interface

For testing purposes, rocBLAS provides an additional Fortran interface layer that wraps rocBLAS calls:

```mermaid
graph LR
    subgraph "Test Framework"
        GTest["Google Test C++ Framework"]
        FortranTestWrapper["Fortran Test Wrapper Functions<br/>rocblas_*_fortran()"]
    end
    
    subgraph "Fortran Interface Module"
        FortranInterfaceModule["rocblas_interface module<br/>rocblas_fortran.f90"]
        FortranCalls["Fortran rocblas module calls"]
    end
    
    subgraph "C API"
        RocBLAS["rocBLAS C Library"]
    end
    
    GTest --> FortranTestWrapper
    FortranTestWrapper --> FortranInterfaceModule
    FortranInterfaceModule --> FortranCalls
    FortranCalls --> RocBLAS
```

**Fortran Testing Architecture**

The test interface adds `_fortran` suffix functions that are callable from C++ and internally call the Fortran module functions. This validates that the Fortran bindings work correctly.

Sources: [clients/include/rocblas_fortran.f90:1-30](), [clients/include/rocblas_fortran.hpp:1-42]()

### Code Generation

The Fortran bindings are partially generated using template files:

- **Template**: [clients/include/rocblas_fortran.h.in:1-18]()
- **Processing**: The template is processed with `#define ROCBLAS_INTERNAL_ILP64` to generate both LP64 and ILP64 versions
- **Output**: Generated bindings for all BLAS Level 1, 2, 3, and extension functions

The generation mechanism uses preprocessor directives to create:
1. Standard LP64 functions (using `rocblas_int` = `int32_t`)
2. ILP64 functions with `_64` suffix (using `int64_t` for all integer arguments)

Sources: [clients/include/rocblas_fortran.hpp:39-42](), [clients/include/rocblas_fortran.h.in:1-18]()

### Usage Example

Fortran applications can use rocBLAS by importing the module:

```fortran
program example
    use iso_c_binding
    use rocblas
    implicit none
    
    type(c_ptr) :: handle
    integer(kind(rocblas_status_success)) :: status
    
    ! Create handle
    status = rocblas_create_handle(handle)
    
    ! Call BLAS functions
    ! ...
    
    ! Destroy handle
    status = rocblas_destroy_handle(handle)
end program
```

The Fortran interface provides the same functionality as the C API, including all auxiliary functions for handle management, data transfer, and configuration.

Sources: [library/include/rocblas_module.f90:114-341]()

---

## 64-bit Integer Support (ILP64)

rocBLAS provides ILP64 (Integer Large Problem 64-bit) interfaces that use 64-bit integers for all integer arguments, enabling support for problems with dimensions exceeding 32-bit integer limits.

### Purpose and Design

The ILP64 API addresses the limitation of the standard LP64 interface where `rocblas_int` is a 32-bit integer (`int32_t`), restricting matrix dimensions to approximately 2 billion elements. The ILP64 interface replaces all `rocblas_int` arguments with `int64_t`, allowing much larger problem sizes.

```mermaid
graph TB
    subgraph "API Variants"
        LP64["LP64 API (Standard)<br/>rocblas_sgemm<br/>rocblas_int = int32_t<br/>Max dimension: 2^31-1"]
        ILP64["ILP64 API<br/>rocblas_sgemm_64<br/>int64_t arguments<br/>Larger dimensions supported"]
    end
    
    subgraph "Implementation Layer"
        CommonTemplate["Template Implementation<br/>_impl and _template functions<br/>Parameterized by integer type"]
        ChunkingLogic["Chunking Strategy<br/>Divide large problems<br/>into 32-bit chunks"]
    end
    
    subgraph "Kernel Dispatch"
        LP64Kernels["LP64 Kernels<br/>32-bit indexing<br/>Standard instantiations"]
        ILP64Kernels["ILP64 Kernels<br/>64-bit indexing<br/>_64 suffix instantiations"]
    end
    
    LP64 --> CommonTemplate
    ILP64 --> CommonTemplate
    
    CommonTemplate --> ChunkingLogic
    ChunkingLogic --> LP64Kernels
    ChunkingLogic --> ILP64Kernels
```

**ILP64 API Architecture**

Sources: [library/include/internal/rocblas-types.h:74-83](), [docs/conceptual/rocblas-design-notes.rst:168-183]()

### Naming Convention

All ILP64 functions follow a consistent naming pattern:

| LP64 Function | ILP64 Function | Integer Type Change |
|---------------|----------------|---------------------|
| `rocblas_sscal` | `rocblas_sscal_64` | `rocblas_int` → `int64_t` |
| `rocblas_sgemv` | `rocblas_sgemv_64` | All `rocblas_int` → `int64_t` |
| `rocblas_sgemm` | `rocblas_sgemm_64` | All `rocblas_int` → `int64_t` |
| `rocblas_sgemm_batched` | `rocblas_sgemm_batched_64` | All `rocblas_int` → `int64_t` |
| `rocblas_set_vector` | `rocblas_set_vector_64` | All `rocblas_int` → `int64_t` |

The `_64` suffix is appended to all function names, and **all** `rocblas_int` parameters become `int64_t`. Note that `rocblas_stride` remains `int64_t` in both APIs.

Sources: [library/include/internal/rocblas-functions.h:109-132](), [CHANGELOG.md:91-150]()

### Function Coverage

ILP64 support has been progressively added across rocBLAS versions:

| Release | Functions Added |
|---------|----------------|
| ROCm 6.1 | Level 1 and Level 1 Extension functions |
| ROCm 6.2 | Level 2 functions and Level 3 `trsm` |
| ROCm 6.3 | Level 3 and Extension functions |

All major BLAS functions now support the ILP64 interface, including batched and strided-batched variants.

Sources: [CHANGELOG.md:91-150]()

### Source Code Organization

```mermaid
graph TB
    subgraph "Directory Structure"
        LibrarySrc["library/src/"]
        Blas1["blas1/"]
        Blas2["blas2/"]
        Blas3["blas3/"]
        BlasEx["blas_ex/"]
        Src64["src64/<br/>ILP64 Implementations"]
    end
    
    subgraph "LP64 Files (Standard API)"
        LP64Cpp["rocblas_gemm.cpp<br/>Instantiates LP64"]
        LP64Impl["rocblas_gemm_imp.hpp<br/>_impl functions"]
        LP64Template["Template code<br/>Parameterized by int type"]
    end
    
    subgraph "ILP64 Files (_64 API)"
        ILP64Dir["src64/blas3/"]
        ILP64Cpp["rocblas_gemm_64.cpp<br/>Instantiates ILP64"]
        ILP64Kernels["rocblas_gemm_kernels_64.cpp<br/>64-bit kernel dispatches"]
    end
    
    subgraph "Shared Components"
        Templates["_template functions<br/>Reused for both APIs"]
        Helpers["int64_helpers.hpp<br/>Chunking utilities"]
    end
    
    LibrarySrc --> Blas1
    LibrarySrc --> Blas2
    LibrarySrc --> Blas3
    LibrarySrc --> BlasEx
    LibrarySrc --> Src64
    
    Blas3 --> LP64Cpp
    LP64Cpp --> LP64Impl
    LP64Impl --> LP64Template
    
    Src64 --> ILP64Dir
    ILP64Dir --> ILP64Cpp
    ILP64Dir --> ILP64Kernels
    ILP64Cpp --> LP64Template
    
    LP64Template --> Templates
    ILP64Kernels --> Helpers
```

**ILP64 Code Organization**

The ILP64 implementation uses a directory structure that mirrors the main source tree:

- **library/src/blas[1,2,3]**: LP64 implementations
- **library/src/src64**: ILP64 implementations organized by level
- **Shared templates**: The `_impl` and `_template` functions are parameterized and reused
- **Kernel level divergence**: Only kernel dispatch code differs between LP64 and ILP64

Sources: [docs/how-to/Programmers_Guide.rst:64-74](), [library/src/blas3/rocblas_gemm.cpp:1-26]()

### Implementation Strategy

The ILP64 implementation uses C++ templates to share most code between LP64 and ILP64 variants:

#### Template Instantiation

```
// LP64 instantiation (rocblas_gemm.cpp)
INST_GEMM_C_API(rocblas_int);  // rocblas_int = int32_t

// ILP64 instantiation (rocblas_gemm_64.cpp)  
INST_GEMM_C_API(int64_t);
```

The `INST_GEMM_C_API` macro instantiates:
1. External C API function (`rocblas_sgemm` or `rocblas_sgemm_64`)
2. Implementation function with type checking
3. Template function for computational logic

Sources: [library/src/blas3/rocblas_gemm.cpp:25]()

#### Chunking for Large Problems

When problem dimensions exceed 32-bit limits, rocBLAS uses a chunking strategy to divide work into manageable pieces:

```mermaid
graph TD
    subgraph "Large Problem Input"
        Input["User call: rocblas_sgemm_64<br/>m = 3×10^9, n = 2000, k = 1000"]
    end
    
    subgraph "Chunking Logic"
        Check{{"Problem size<br/>> int32_t max?"}}
        Chunk["Divide into chunks<br/>Each chunk: m_chunk ≤ 2^31-1"]
        OffsetCalc["Calculate offsets<br/>Using 64-bit arithmetic"]
    end
    
    subgraph "Kernel Execution"
        Launch1["Launch chunk 1<br/>m = 2^31-1"]
        Launch2["Launch chunk 2<br/>m = 2^31-1"]  
        Launch3["Launch chunk 3<br/>m = remaining"]
    end
    
    subgraph "Utilities"
        Helpers["int64_helpers.hpp<br/>Safe offset calculations<br/>Overflow protection"]
    end
    
    Input --> Check
    Check -->|Yes| Chunk
    Check -->|No| Launch1
    Chunk --> OffsetCalc
    OffsetCalc --> Helpers
    OffsetCalc --> Launch1
    OffsetCalc --> Launch2
    OffsetCalc --> Launch3
```

**Chunking Strategy for Large ILP64 Problems**

The chunking approach:
1. Checks if any dimension exceeds 32-bit integer limits
2. Divides the problem along the largest dimension
3. Uses 64-bit arithmetic for all offset calculations
4. Launches kernels with 32-bit dimensions (avoiding kernel changes)
5. Ensures safe handling to prevent integer overflow

Sources: [library/src/include/int64_helpers.hpp:1-10](), [CHANGELOG.md:219-227]()

### Size Limitations

While ILP64 functions accept 64-bit integers, not all problem sizes are currently supported due to practical memory and implementation constraints:

| Function Category | Limitation | Example |
|------------------|------------|---------|
| GEMM (standard) | Arguments up to `int32_max * 16` | [docs/reference/level-3.rst:30-31]() |
| GEMM batched | Only `batch_count > int32_max * 16` | [docs/reference/level-3.rst:43-44]() |
| GEMV | Full `int64_t` range supported | [docs/reference/level-2.rst:68]() |
| TRMM | `m` or `n` up to `2^28` | [docs/reference/level-3.rst:224]() |
| Symmetric ops (SYMM, SYRK) | Leading dimension up to `int32_max` | [docs/reference/level-3.rst:72-73]() |
| GER | Full `int64_t` range supported | [docs/reference/level-2.rst:125]() |

When a size limitation is exceeded, the function returns `rocblas_status_invalid_size`.

Sources: [docs/reference/level-3.rst:30-31](), [docs/reference/level-3.rst:224-225](), [docs/conceptual/rocblas-design-notes.rst:180-182]()

### API Examples

#### Level 1 Example (SCAL)

```c
// LP64 version
rocblas_int n = 10000;
rocblas_sscal(handle, n, &alpha, x, incx);

// ILP64 version - same call signature with int64_t
int64_t n_large = 3000000000LL;  // > 2^31
rocblas_sscal_64(handle, n_large, &alpha, x, incx);
```

#### Level 2 Example (GEMV)

```c
// LP64 version
rocblas_sgemv(handle, trans, m, n, &alpha, A, lda, x, incx, &beta, y, incy);

// ILP64 version
int64_t m_large = 4000000000LL;
int64_t n_large = 2000000000LL;
rocblas_sgemv_64(handle, trans, m_large, n_large, &alpha, A, lda, x, incx, &beta, y, incy);
```

#### Level 3 Example (GEMM)

```c
// LP64 version  
rocblas_sgemm(handle, transA, transB, m, n, k, &alpha, A, lda, B, ldb, &beta, C, ldc);

// ILP64 version
int64_t m64 = 50000000000LL;  // Chunked internally if needed
rocblas_sgemm_64(handle, transA, transB, m64, n, k, &alpha, A, lda, B, ldb, &beta, C, ldc);
```

Sources: [library/include/internal/rocblas-functions.h:78-132]()

### Auxiliary Functions

All auxiliary and helper functions also have ILP64 variants:

| Function | Purpose |
|----------|---------|
| `rocblas_set_vector_64` | Copy vector from host to device with 64-bit size |
| `rocblas_get_vector_64` | Copy vector from device to host with 64-bit size |
| `rocblas_set_matrix_64` | Copy matrix from host to device with 64-bit dimensions |
| `rocblas_get_matrix_64` | Copy matrix from device to host with 64-bit dimensions |
| `rocblas_set_vector_async_64` | Async vector copy with 64-bit size |
| `rocblas_get_vector_async_64` | Async vector copy with 64-bit size |
| `rocblas_set_matrix_async_64` | Async matrix copy with 64-bit dimensions |
| `rocblas_get_matrix_async_64` | Async matrix copy with 64-bit dimensions |

These functions are essential for transferring large data arrays that exceed 32-bit addressing.

Sources: [library/include/internal/rocblas-auxiliary.h:117-386]()

### Fortran ILP64 Support

The Fortran bindings include full ILP64 support. Functions use the `_64` suffix and accept `integer(c_int64_t)` arguments:

```fortran
! LP64 version
integer(c_int) :: n
status = rocblas_sscal(handle, n, alpha, x, incx)

! ILP64 version  
integer(c_int64_t) :: n_large
status = rocblas_sscal_64(handle, n_large, alpha, x, incx)
```

The Fortran interface generation automatically creates both LP64 and ILP64 bindings from the same template by processing with `ROCBLAS_INTERNAL_ILP64` defined.

Sources: [clients/include/rocblas_fortran.f90:134-229](), [library/include/rocblas_module.f90:1-46]()

### Performance Considerations

- **LP64 and ILP64 performance is identical** for problem sizes within 32-bit limits
- **Chunking overhead** is minimal for well-sized chunks (typically << 1%)
- **Memory addressing** uses 64-bit pointers in both APIs
- **Kernel execution** is the same for equivalent problem sizes
- **Choose ILP64** only when problem dimensions exceed 32-bit integer limits

The ILP64 API adds no runtime overhead when problems fit within 32-bit dimensions, as the implementation uses the same template code and kernels.

Sources: [docs/conceptual/rocblas-design-notes.rst:177-179]()

---

# Page: Fortran Bindings

# Fortran Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)

</details>



## Purpose and Scope

This document describes rocBLAS's Fortran interface architecture, which enables Fortran applications to call rocBLAS functions through ISO C bindings. The bindings provide a type-safe Fortran module that wraps the C API, including support for all BLAS levels (1, 2, 3), auxiliary functions, and 64-bit integer (ILP64) variants.

For information about the underlying C API functions being wrapped, see [BLAS Function Organization](#2.1). For details on 64-bit integer support, see [64-bit Integer Support (ILP64)](#7.2).

## Architecture Overview

The Fortran bindings use a two-layer architecture: a user-facing module for production use and a testing wrapper layer for validation.

### Fortran Binding Architecture

```mermaid
graph TB
    subgraph "Fortran Application Space"
        FortranApp["Fortran Application Code<br/>Uses: use rocblas"]
    end
    
    subgraph "Fortran Module Layer"
        RocblasModule["rocblas_module.f90<br/>Public Module: rocblas<br/>Public Module: rocblas_enums"]
        EnumsModule["Enum Definitions<br/>rocblas_operation<br/>rocblas_status<br/>rocblas_datatype"]
        InterfaceBlocks["Interface Blocks<br/>bind(c, name='rocblas_*')"]
    end
    
    subgraph "C API Layer"
        CFunctions["C Functions<br/>rocblas-functions.h<br/>rocblas-auxiliary.h"]
        CTypes["C Types<br/>rocblas-types.h<br/>rocblas_handle<br/>rocblas_int"]
    end
    
    subgraph "Testing Infrastructure"
        TestWrapper["rocblas_fortran.f90<br/>rocblas_interface module<br/>*_fortran wrappers"]
        TestHeader["rocblas_fortran.hpp<br/>C++ test declarations"]
        TestTemplate["rocblas_fortran.h.in<br/>Template for wrappers"]
    end
    
    FortranApp --> RocblasModule
    RocblasModule --> EnumsModule
    RocblasModule --> InterfaceBlocks
    InterfaceBlocks -->|"ISO C Binding"| CFunctions
    CFunctions --> CTypes
    
    TestWrapper -->|"Calls"| RocblasModule
    TestHeader -->|"Declares"| TestWrapper
    TestTemplate -->|"Generates"| TestHeader
    
    style RocblasModule fill:#f9f9f9,stroke:#333,stroke-width:3px
    style InterfaceBlocks fill:#e8e8e8,stroke:#333,stroke-width:2px
    style CFunctions fill:#d8d8d8,stroke:#333,stroke-width:2px
```

**Sources:** [library/include/rocblas_module.f90:1-46](), [clients/include/rocblas_fortran.f90:1-32](), [clients/include/rocblas_fortran.hpp:1-43](), [clients/include/rocblas_fortran.h.in:1-29]()

## User-Facing Fortran Module

The primary interface is provided by `rocblas_module.f90`, which defines two modules that Fortran applications import.

### Module Structure

```mermaid
graph LR
    subgraph "rocblas_module.f90"
        RocblasEnums["module rocblas_enums<br/>Enumeration definitions"]
        RocblasMain["module rocblas<br/>Function interfaces<br/>uses: iso_c_binding<br/>uses: rocblas_enums"]
    end
    
    subgraph "Enumerations in rocblas_enums"
        OpEnum["rocblas_operation_*<br/>111: none<br/>112: transpose<br/>113: conjugate_transpose"]
        FillEnum["rocblas_fill_*<br/>121: upper<br/>122: lower<br/>123: full"]
        StatusEnum["rocblas_status_*<br/>0: success<br/>1: invalid_handle<br/>..."]
        DataEnum["rocblas_datatype_*<br/>150: f16_r<br/>151: f32_r<br/>152: f64_r<br/>..."]
        PtrEnum["rocblas_pointer_mode_*<br/>0: host<br/>1: device"]
    end
    
    subgraph "Categories in rocblas"
        AuxFunc["Auxiliary Functions<br/>rocblas_create_handle<br/>rocblas_set_stream<br/>rocblas_set_pointer_mode<br/>rocblas_set/get_vector/matrix"]
        Blas1["BLAS Level 1<br/>scal, copy, axpy<br/>dot, asum, nrm2<br/>Variants: base, _batched<br/>_strided_batched, _64"]
        Blas2["BLAS Level 2<br/>gemv, ger, symv<br/>trmv, trsv"]
        Blas3["BLAS Level 3<br/>gemm, trsm, symm<br/>syrk, trmm"]
    end
    
    RocblasEnums --> OpEnum
    RocblasEnums --> FillEnum
    RocblasEnums --> StatusEnum
    RocblasEnums --> DataEnum
    RocblasEnums --> PtrEnum
    
    RocblasMain --> AuxFunc
    RocblasMain --> Blas1
    RocblasMain --> Blas2
    RocblasMain --> Blas3
    RocblasMain -.uses.-> RocblasEnums
    
    style RocblasEnums fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RocblasMain fill:#e8e8e8,stroke:#333,stroke-width:3px
```

**Sources:** [library/include/rocblas_module.f90:24-104](), [library/include/rocblas_module.f90:106-342]()

### Type Mapping Between C and Fortran

The bindings use ISO C binding to map between Fortran and C types:

| Fortran Type | C Type | Usage |
|--------------|--------|-------|
| `type(c_ptr), value` | `rocblas_handle` / pointers | Opaque handles and device pointers |
| `integer(c_int), value` | `rocblas_int` (int32_t) | Matrix dimensions, increments |
| `integer(c_int64_t), value` | `int64_t` | 64-bit dimensions (ILP64 variants) |
| `integer(kind(rocblas_status_success))` | `rocblas_status` | Return status codes |
| `integer(c_int), value` | enum types | Operations, fill modes, etc. |

**Sources:** [library/include/rocblas_module.f90:114-122](), [library/include/rocblas-types.h:62-84]()

## Interface Block Pattern

Every C function is exposed to Fortran through an interface block that uses `bind(c)` to specify the C function name.

### Example Interface Block Structure

```mermaid
graph TD
    InterfaceBlock["interface block<br/>declares function signature"]
    BindAttribute["bind(c, name='rocblas_sscal')<br/>Links to C function"]
    FortranSig["Fortran function signature<br/>type(c_ptr) handle<br/>integer(c_int) n<br/>type(c_ptr) alpha<br/>..."]
    ReturnType["Return type<br/>integer(kind(rocblas_status_success))"]
    UseStatements["use iso_c_binding<br/>use rocblas_enums"]
    
    InterfaceBlock --> UseStatements
    InterfaceBlock --> FortranSig
    InterfaceBlock --> BindAttribute
    InterfaceBlock --> ReturnType
    
    BindAttribute -.maps to.-> CFunc["C Function<br/>rocblas_sscal(...)<br/>in librocblas.so"]
    
    style InterfaceBlock fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BindAttribute fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Example for `rocblas_sscal`:**
```fortran
interface
    function rocblas_sscal(handle, n, alpha, x, incx) &
        bind(c, name='rocblas_sscal')
        use iso_c_binding
        use rocblas_enums
        implicit none
        integer(kind(rocblas_status_success)) :: rocblas_sscal
        type(c_ptr), value :: handle
        integer(c_int), value :: n
        type(c_ptr), value :: alpha
        type(c_ptr), value :: x
        integer(c_int), value :: incx
    end function rocblas_sscal
end interface
```

**Sources:** [library/include/rocblas_module.f90:352-365]()

## Function Variants

Each BLAS function is provided in multiple variants to support different data types, batching modes, and integer sizes.

### BLAS Function Variant Expansion

```mermaid
graph TD
    BaseFunc["Base Function<br/>e.g., 'scal'"]
    
    subgraph "Data Type Variants"
        SScal["rocblas_sscal<br/>float"]
        DScal["rocblas_dscal<br/>double"]
        CScal["rocblas_cscal<br/>complex float"]
        ZScal["rocblas_zscal<br/>complex double"]
        CSScal["rocblas_csscal<br/>real alpha, complex x"]
        ZDScal["rocblas_zdscal<br/>real alpha, complex x"]
    end
    
    subgraph "Batching Variants"
        Standard["Standard<br/>Single operation"]
        Batched["_batched<br/>Array of pointers"]
        StridedBatched["_strided_batched<br/>Strided access"]
    end
    
    subgraph "Integer Size Variants"
        Int32["32-bit integers<br/>rocblas_int"]
        Int64["64-bit integers<br/>_64 suffix"]
    end
    
    BaseFunc --> SScal
    BaseFunc --> DScal
    BaseFunc --> CScal
    BaseFunc --> ZScal
    BaseFunc --> CSScal
    BaseFunc --> ZDScal
    
    SScal --> Standard
    SScal --> Batched
    SScal --> StridedBatched
    
    Standard --> Int32
    Standard --> Int64
    Batched --> Int32
    Batched --> Int64
    StridedBatched --> Int32
    StridedBatched --> Int64
    
    Int64 -.example.-> Example["rocblas_sscal_64<br/>rocblas_sscal_batched_64<br/>rocblas_sscal_strided_batched_64"]
    
    style BaseFunc fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Sources:** [library/include/rocblas_module.f90:351-531](), [library/include/rocblas_module.f90:533-725](), [library/include/rocblas_module.f90:727-892]()

## Enumeration Definitions

All C enumeration types are replicated in Fortran using `enum, bind(c)` blocks to ensure binary compatibility.

### Key Enumerations

| Enumeration | Purpose | Key Values |
|-------------|---------|------------|
| `rocblas_operation_` | Matrix transpose operations | `none=111`, `transpose=112`, `conjugate_transpose=113` |
| `rocblas_fill_` | Triangle specification | `upper=121`, `lower=122`, `full=123` |
| `rocblas_diagonal_` | Unit diagonal flag | `non_unit=131`, `unit=132` |
| `rocblas_side_` | Matrix side in products | `left=141`, `right=142`, `both=143` |
| `rocblas_status_` | Return status codes | `success=0`, `invalid_handle=1`, `not_implemented=2`, ... |
| `rocblas_datatype_` | Precision/type specification | `f16_r=150`, `f32_r=151`, `f64_r=152`, `f16_c=153`, ... |
| `rocblas_pointer_mode_` | Scalar location | `host=0`, `device=1` |
| `rocblas_gemm_algo_` | GEMM algorithm selection | `standard=0`, `solution_index=1` |

**Sources:** [library/include/rocblas_module.f90:30-103](), [library/include/rocblas-types.h:122-183](), [library/include/rocblas-types.h:189-337]()

## Auxiliary Functions

The Fortran module exposes all auxiliary functions for handle management, memory transfer, and configuration.

### Auxiliary Function Categories

```mermaid
graph LR
    subgraph "Handle Management"
        CreateHandle["rocblas_create_handle<br/>Initialize library context"]
        DestroyHandle["rocblas_destroy_handle<br/>Clean up resources"]
        SetStream["rocblas_set_stream<br/>Associate HIP stream"]
        GetStream["rocblas_get_stream<br/>Query current stream"]
    end
    
    subgraph "Configuration"
        SetPtrMode["rocblas_set_pointer_mode<br/>Set scalar location host/device"]
        GetPtrMode["rocblas_get_pointer_mode<br/>Query pointer mode"]
        PtrToMode["rocblas_pointer_to_mode<br/>Detect pointer location"]
    end
    
    subgraph "Data Transfer"
        SetVector["rocblas_set_vector<br/>Host to device copy"]
        GetVector["rocblas_get_vector<br/>Device to host copy"]
        SetMatrix["rocblas_set_matrix<br/>2D host to device"]
        GetMatrix["rocblas_get_matrix<br/>2D device to host"]
        AsyncVariants["Async variants:<br/>*_async functions<br/>Use HIP streams"]
    end
    
    subgraph "Events (Internal)"
        StartStopEvents["rocblas_set_start_stop_events<br/>For internal timing"]
    end
    
    style CreateHandle fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SetPtrMode fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SetVector fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [library/include/rocblas_module.f90:114-342](), [library/include/rocblas-auxiliary.h:38-436]()

## ILP64 Support (_64 Functions)

The Fortran bindings provide `_64` suffixed variants of all functions to support 64-bit integer dimensions.

### Regular vs _64 Variant Comparison

```mermaid
graph LR
    subgraph "Regular Function (32-bit)"
        Reg32["rocblas_sscal<br/>integer(c_int) n<br/>integer(c_int) incx"]
    end
    
    subgraph "_64 Variant (64-bit)"
        Reg64["rocblas_sscal_64<br/>integer(c_int64_t) n<br/>integer(c_int64_t) incx"]
    end
    
    subgraph "C Implementation"
        CImpl32["rocblas_sscal(...)<br/>Uses int32_t rocblas_int"]
        CImpl64["rocblas_sscal_64(...)<br/>Uses int64_t for dimensions<br/>Chunking for large sizes"]
    end
    
    Reg32 -.binds to.-> CImpl32
    Reg64 -.binds to.-> CImpl64
    
    CImpl64 -.may call.-> CImpl32
    CImpl64 --> ChunkLoop["Loop over chunks<br/>c_i64_grid_X_chunk<br/>c_i64_grid_YZ_chunk"]
    
    style Reg64 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CImpl64 fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Example showing both variants:**
```fortran
! 32-bit version
function rocblas_sscal(handle, n, alpha, x, incx) &
    bind(c, name='rocblas_sscal')
    integer(c_int), value :: n
    integer(c_int), value :: incx
end function

! 64-bit version
function rocblas_sscal_64(handle, n, alpha, x, incx) &
    bind(c, name='rocblas_sscal_64')
    integer(c_int64_t), value :: n
    integer(c_int64_t), value :: incx
end function
```

**Sources:** [library/include/rocblas_module.f90:442-531](), [library/src/include/int64_helpers.hpp:28-77](), [library/src/src64/blas2/rocblas_ger_kernels_64.cpp:29-104]()

## Testing Infrastructure

The testing infrastructure provides an additional wrapper layer to validate the Fortran bindings.

### Testing Wrapper Architecture

```mermaid
graph TD
    subgraph "C++ Test Code"
        GTest["Google Test Framework<br/>gemm_gtest.cpp"]
        FortranTestCalls["C++ calls Fortran wrappers<br/>rocblas_*_fortran()"]
    end
    
    subgraph "Fortran Wrapper Layer"
        FortranWrapper["rocblas_fortran.f90<br/>module rocblas_interface"]
        WrapperFunc["rocblas_sscal_fortran()<br/>bind(c, name='rocblas_sscal_fortran')"]
    end
    
    subgraph "User Fortran Module"
        RocblasModule["rocblas_module.f90<br/>module rocblas"]
        ActualFunc["rocblas_sscal()"]
    end
    
    subgraph "C Library"
        CFunc["librocblas.so<br/>rocblas_sscal()"]
    end
    
    GTest --> FortranTestCalls
    FortranTestCalls -->|"extern C"| WrapperFunc
    WrapperFunc -->|"calls"| ActualFunc
    ActualFunc -->|"bind(c)"| CFunc
    
    style FortranWrapper fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WrapperFunc fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Example wrapper pattern:**
```fortran
! In rocblas_fortran.f90
function rocblas_sscal_fortran(handle, n, alpha, x, incx) &
    bind(c, name='rocblas_sscal_fortran')
    use rocblas_enums
    implicit none
    integer(kind(rocblas_status_success)) :: rocblas_sscal_fortran
    type(c_ptr), value :: handle
    integer(c_int), value :: n
    type(c_ptr), value :: alpha
    type(c_ptr), value :: x
    integer(c_int), value :: incx
    ! Calls the actual Fortran binding
    rocblas_sscal_fortran = rocblas_sscal(handle, n, alpha, x, incx)
    return
end function
```

**Sources:** [clients/include/rocblas_fortran.f90:38-52](), [clients/include/rocblas_fortran.hpp:36-43](), [clients/gtest/blas3/gemm_gtest.cpp:117-124]()

## Wrapper Generation Template

The testing wrapper declarations are generated using a template system that handles both regular and `_64` variants.

### Template Processing Flow

```mermaid
graph LR
    Template["rocblas_fortran.h.in<br/>Template with ROCBLAS_FAPI macro"]
    Preprocessor["C Preprocessor<br/>Expands macros"]
    
    subgraph "Two Processing Passes"
        Pass1["Pass 1: Regular API<br/>ROCBLAS_INTERNAL_ILP64 not defined<br/>ROCBLAS_FAPI(f) = f_fortran<br/>rocblas_int = int32_t"]
        Pass2["Pass 2: _64 API<br/>ROCBLAS_INTERNAL_ILP64 defined<br/>ROCBLAS_FAPI(f) = f_64_fortran<br/>rocblas_int = int64_t"]
    end
    
    Output["rocblas_fortran.hpp<br/>Contains both variants"]
    
    Template --> Pass1
    Template --> Pass2
    Pass1 --> Output
    Pass2 --> Output
    
    style Template fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Output fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Template macro definitions:**
```c
// In rocblas_fortran.h.in
#if defined(ROCBLAS_INTERNAL_ILP64)
#define ROCBLAS_FAPI(_f) _f##_64_fortran
#define rocblas_int int64_t
#else
#define ROCBLAS_FAPI(_f) _f##_fortran
#endif
```

**Sources:** [clients/include/rocblas_fortran.h.in:23-28](), [clients/include/rocblas_fortran.hpp:38-42](), [library/src/include/int64_helpers.hpp:28-52]()

## Function Coverage

The Fortran module provides comprehensive coverage of all rocBLAS functions.

### Function Coverage by Category

| Category | Functions Included | Variants |
|----------|-------------------|----------|
| **BLAS Level 1** | scal, copy, swap, axpy, dot, dotc, asum, nrm2, iamax, iamin, rot, rotg, rotm, rotmg | base, _batched, _strided_batched, _64 for each |
| **BLAS Level 2** | gemv, ger, gerc, syr, syr2, symv, trmv, trsv, gbmv, sbmv, spmv, tbmv, tbsv, tpmv, tpsv, hemv, hbmv, hpmv, her, her2 | base, _batched, _strided_batched, _64 for each |
| **BLAS Level 3** | gemm, symm, hemm, syrk, herk, syr2k, her2k, trmm, trsm, geam | base, _batched, _strided_batched, _64 for each |
| **Auxiliary** | create_handle, destroy_handle, set_stream, get_stream, set_pointer_mode, get_pointer_mode, set/get_vector, set/get_matrix, async variants | N/A |
| **Extensions** | gemm_ex, gemm_batched_ex, gemm_strided_batched_ex, axpy_ex, dot_ex, scal_ex, nrm2_ex, rot_ex | Mixed precision variants |

**Sources:** [library/include/rocblas_module.f90:347-27000]() (approximate line range for complete function definitions)

## Usage Example

A simple example demonstrating how Fortran applications use the rocBLAS Fortran module:

```fortran
program example
    use iso_c_binding
    use rocblas
    implicit none
    
    ! Declare variables
    type(c_ptr) :: handle
    integer(kind(rocblas_status_success)) :: status
    integer(c_int) :: n
    real(c_float), target :: alpha
    real(c_float), dimension(:), allocatable, target :: x
    integer(c_int) :: incx
    
    ! Initialize
    n = 100
    incx = 1
    alpha = 2.0
    allocate(x(n))
    x = 1.0
    
    ! Create rocBLAS handle
    status = rocblas_create_handle(c_loc(handle))
    if (status /= rocblas_status_success) then
        print *, "Error creating handle"
        stop
    end if
    
    ! Call BLAS function: x = alpha * x
    status = rocblas_sscal(handle, n, c_loc(alpha), c_loc(x), incx)
    
    ! Clean up
    status = rocblas_destroy_handle(handle)
    deallocate(x)
    
end program example
```

**Key points:**
- Use `c_loc()` to get C pointers from Fortran variables
- Status checking using enumeration values from `rocblas_enums`
- Type correspondence via ISO C binding

**Sources:** [library/include/rocblas_module.f90:114-365]()

## Binary Compatibility Guarantees

The Fortran bindings maintain binary compatibility with the C library through:

1. **ISO C Binding**: All interfaces use `bind(c)` with explicit C function names
2. **Enumeration Value Matching**: Fortran enums use identical integer values to C enums
3. **Value Parameters**: Scalar arguments passed by value using `value` attribute
4. **Opaque Handles**: Handles represented as `type(c_ptr)` matching C pointer ABI
5. **Stride Types**: `rocblas_stride` consistently uses `integer(c_int64_t)` for 64-bit strides

**Sources:** [library/include/rocblas_module.f90:30-103](), [library/include/rocblas-types.h:122-183](), [library/include/rocblas-types.h:83]()

---

# Page: 64-bit Integer Support (ILP64)

# 64-bit Integer Support (ILP64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/gtest/blas3/gemm_gtest.cpp](clients/gtest/blas3/gemm_gtest.cpp)
- [clients/gtest/blas_ex/gemm_ex_gtest.cpp](clients/gtest/blas_ex/gemm_ex_gtest.cpp)
- [clients/include/rocblas_fortran.f90](clients/include/rocblas_fortran.f90)
- [clients/include/rocblas_fortran.h.in](clients/include/rocblas_fortran.h.in)
- [clients/include/rocblas_fortran.hpp](clients/include/rocblas_fortran.hpp)
- [clients/include/rocblas_fortran_tensile.f90](clients/include/rocblas_fortran_tensile.f90)
- [library/include/internal/rocblas-auxiliary.h](library/include/internal/rocblas-auxiliary.h)
- [library/include/internal/rocblas-beta.h](library/include/internal/rocblas-beta.h)
- [library/include/internal/rocblas-functions.h](library/include/internal/rocblas-functions.h)
- [library/include/internal/rocblas-types.h](library/include/internal/rocblas-types.h)
- [library/include/rocblas_module.f90](library/include/rocblas_module.f90)
- [library/src/blas2/rocblas_trsv.cpp](library/src/blas2/rocblas_trsv.cpp)
- [library/src/blas2/rocblas_trsv.hpp](library/src/blas2/rocblas_trsv.hpp)
- [library/src/blas2/rocblas_trsv_batched.cpp](library/src/blas2/rocblas_trsv_batched.cpp)
- [library/src/blas2/rocblas_trsv_kernels.cpp](library/src/blas2/rocblas_trsv_kernels.cpp)
- [library/src/blas2/rocblas_trsv_strided_batched.cpp](library/src/blas2/rocblas_trsv_strided_batched.cpp)
- [library/src/blas3/rocblas_trsm.cpp](library/src/blas3/rocblas_trsm.cpp)
- [library/src/blas3/rocblas_trsm.hpp](library/src/blas3/rocblas_trsm.hpp)
- [library/src/blas3/rocblas_trsm_batched.cpp](library/src/blas3/rocblas_trsm_batched.cpp)
- [library/src/blas3/rocblas_trsm_strided_batched.cpp](library/src/blas3/rocblas_trsm_strided_batched.cpp)
- [library/src/blas3/rocblas_trtri.cpp](library/src/blas3/rocblas_trtri.cpp)
- [library/src/blas3/rocblas_trtri.hpp](library/src/blas3/rocblas_trtri.hpp)
- [library/src/blas3/rocblas_trtri_batched.cpp](library/src/blas3/rocblas_trtri_batched.cpp)
- [library/src/blas3/trtri_trsm.hpp](library/src/blas3/trtri_trsm.hpp)
- [library/src/blas_ex/rocblas_trsv_inverse.hpp](library/src/blas_ex/rocblas_trsv_inverse.hpp)
- [library/src/include/int64_helpers.hpp](library/src/include/int64_helpers.hpp)
- [library/src/src64/blas2/rocblas_ger_kernels_64.cpp](library/src/src64/blas2/rocblas_ger_kernels_64.cpp)

</details>



## Purpose and Scope

This page documents rocBLAS's support for 64-bit integer indexing (ILP64), which enables BLAS operations on matrices and vectors with dimensions and element counts exceeding the 32-bit signed integer limit (2^31-1 ≈ 2.1 billion elements). The ILP64 interface provides a separate set of API functions with `_64` suffix that accept `int64_t` parameters instead of `rocblas_int` (typically `int32_t`).

For information about standard BLAS API organization, see [2.1 BLAS Function Organization](#2.1). For Fortran interface details, see [7.1 Fortran Bindings](#7.1).

**Key Features:**
- Parallel API with `_64` suffix for all BLAS operations (Level 1, 2, 3)
- Chunking strategy to decompose large problems into int32-sized sub-problems
- Transparent handling of problems exceeding 32-bit limits
- Full Fortran interface support for both 32-bit and 64-bit APIs

---

## API Naming Convention and Function Signatures

### Standard vs. ILP64 Function Pairs

Every rocBLAS BLAS function has two variants: a standard 32-bit version and a 64-bit version with `_64` suffix. The signature differs only in integer parameter types.

**Example: SCAL (Vector Scaling)**

```mermaid
graph LR
    subgraph "32-bit API"
        SCAL32["rocblas_sscal"]
        SCAL32_SIG["rocblas_int n<br/>rocblas_int incx"]
    end
    
    subgraph "64-bit API"
        SCAL64["rocblas_sscal_64"]
        SCAL64_SIG["int64_t n<br/>int64_t incx"]
    end
    
    SCAL32 --> SCAL32_SIG
    SCAL64 --> SCAL64_SIG
    
    SCAL64_SIG -.->|"chunks if n > 2^31-1"| SCAL32
```

**Function Signature Examples:**

| Function Type | 32-bit API | 64-bit API |
|---------------|------------|------------|
| **BLAS Level 1** | `rocblas_sscal(handle, rocblas_int n, ...)` | `rocblas_sscal_64(handle, int64_t n, ...)` |
| **BLAS Level 2** | `rocblas_sgemv(handle, rocblas_int m, rocblas_int n, ...)` | `rocblas_sgemv_64(handle, int64_t m, int64_t n, ...)` |
| **BLAS Level 3** | `rocblas_sgemm(handle, rocblas_int m, rocblas_int n, rocblas_int k, ...)` | `rocblas_sgemm_64(handle, int64_t m, int64_t n, int64_t k, ...)` |
| **Auxiliary** | `rocblas_set_vector(rocblas_int n, ...)` | `rocblas_set_vector_64(int64_t n, ...)` |

**Sources:** [library/include/internal/rocblas-functions.h:78-132](), [library/include/internal/rocblas-auxiliary.h:110-146]()

---

## Implementation Architecture

### Chunking Strategy Overview

The ILP64 implementation uses a **chunking strategy** to handle large problems. Instead of modifying all GPU kernels to support 64-bit indexing (which would require extensive kernel rewrites), the 64-bit API functions decompose large problems into multiple smaller chunks that fit within 32-bit limits, then call the existing 32-bit kernels multiple times.

```mermaid
graph TB
    subgraph "User Application"
        UserCall["rocblas_sgemm_64<br/>(M=5B, N=5B, K=1000)"]
    end
    
    subgraph "ILP64 Chunking Layer"
        Check{{"Problem size<br/>> 2^31-1?"}}
        ChunkM["Chunk M dimension<br/>(M_chunks)"]
        ChunkN["Chunk N dimension<br/>(N_chunks)"]
        ChunkBatch["Chunk batch_count<br/>(batch_chunks)"]
        LoopControl["Nested loops over chunks"]
    end
    
    subgraph "32-bit API Layer"
        AdjustPtrs["adjust_ptr_batch()<br/>Calculate pointer offsets"]
        Call32["rocblas_sgemm<br/>(m=chunk_size, ...)"]
    end
    
    subgraph "GPU Execution"
        Kernel["GEMM Kernel<br/>(32-bit indices)"]
    end
    
    UserCall --> Check
    Check -->|Yes| ChunkM
    Check -->|No| Call32
    ChunkM --> ChunkN
    ChunkN --> ChunkBatch
    ChunkBatch --> LoopControl
    LoopControl --> AdjustPtrs
    AdjustPtrs --> Call32
    Call32 --> Kernel
    LoopControl -.->|"Next chunk"| LoopControl
```

**Why Chunking?**
1. **GPU kernel compatibility:** Existing optimized kernels use 32-bit indexing
2. **Grid dimension limits:** GPU hardware limits grid dimensions (X: 2^32-1, Y/Z: 2^16-1)
3. **Code reuse:** Avoids duplicating thousands of lines of kernel code
4. **Tensile integration:** Tensile-generated kernels remain unchanged

**Sources:** [library/src/include/int64_helpers.hpp:1-118](), [library/src/src64/blas2/rocblas_ger_kernels_64.cpp:29-91]()

---

## Chunking Configuration and Constants

### Critical Constants

The chunking mechanism uses predefined constants to determine chunk sizes for different dimensions:

```mermaid
graph LR
    subgraph "Chunking Constants"
        X_CHUNK["c_i64_grid_X_chunk<br/>= 2^28 (268M)"]
        YZ_CHUNK["c_i64_grid_YZ_chunk<br/>= 65,520<br/>(max uint16 & ~0xf)"]
        I32_MAX["c_ILP64_i32_max<br/>= 2^31-1 (2.1B)"]
    end
    
    subgraph "Usage"
        M_N["M, N dimensions<br/>(matrix rows/cols)"]
        BATCH["batch_count<br/>(batched operations)"]
        BYPASS["Bypass chunking<br/>if size < i32_max"]
    end
    
    X_CHUNK -.->|"Chunks for"| M_N
    YZ_CHUNK -.->|"Chunks for"| BATCH
    I32_MAX -.->|"Controls"| BYPASS
```

| Constant | Value | Purpose | Alignment |
|----------|-------|---------|-----------|
| `c_i64_grid_X_chunk` | 2^28 (268,435,456) | Chunk size for M/N dimensions | Maps to GPU grid X dimension |
| `c_i64_grid_YZ_chunk` | 65,520 | Chunk size for batch_count | Maps to GPU grid Y/Z dimensions, 16-byte aligned |
| `c_ILP64_i32_max` | 2^31-1 (2,147,483,647) | Threshold for using 32-bit API directly | Standard int32_t max |
| `c_i32_max` | 2^31-1 | int32_t maximum value | Type limit constant |

**Developer Testing Mode:**

The library includes a compile-time option `ROCBLAS_DEV_TEST_ILP64` to test chunking logic with smaller sizes:

```cpp
#ifdef ROCBLAS_DEV_TEST_ILP64
constexpr int64_t c_ILP64_i32_max = 0;         // Force chunking always
constexpr int64_t c_i64_grid_X_chunk  = 512;   // Small chunks for testing
constexpr int64_t c_i64_grid_YZ_chunk = 512;
#endif
```

**Sources:** [library/src/include/int64_helpers.hpp:54-77]()

---

## Detailed Chunking Implementation

### Multi-Dimensional Chunking Example: GER (Rank-1 Update)

The `rocblas_ger_64` implementation demonstrates the complete chunking pattern used throughout the library:

```mermaid
graph TD
    Start["rocblas_sger_64<br/>(m=3B, n=4B, batch=100K)"]
    
    OuterBatch["FOR b_base = 0 to batch<br/>STEP c_i64_grid_YZ_chunk<br/>(65,520)"]
    AdjustBatch["Adjust pointers:<br/>x_ptr, y_ptr, A_ptr"]
    CalcBatch["batch_count =<br/>min(batch - b_base, chunk)"]
    
    LoopN["FOR n_base = 0 to n<br/>STEP c_i64_grid_X_chunk<br/>(268M)"]
    CalcN["n_chunk =<br/>min(n - n_base, chunk)"]
    ShiftY["shifty = offsety +<br/>(incy < 0 ? calc_neg : n_base*incy)"]
    
    LoopM["FOR m_base = 0 to m<br/>STEP c_i64_grid_X_chunk<br/>(268M)"]
    CalcM["m_chunk =<br/>min(m - m_base, chunk)"]
    ShiftX["shiftx = offsetx +<br/>(incx < 0 ? calc_neg : m_base*incx)"]
    ShiftA["shiftA = offsetA +<br/>lda*n_base + m_base"]
    
    Call32["rocblas_internal_ger_launcher<br/>(m_chunk, n_chunk,<br/>x_ptr+shiftx, y_ptr+shifty,<br/>A_ptr+shiftA, batch_count)"]
    
    Start --> OuterBatch
    OuterBatch --> AdjustBatch
    AdjustBatch --> CalcBatch
    CalcBatch --> LoopN
    LoopN --> CalcN
    CalcN --> ShiftY
    ShiftY --> LoopM
    LoopM --> CalcM
    CalcM --> ShiftX
    ShiftX --> ShiftA
    ShiftA --> Call32
    Call32 -.->|"Next m_base"| LoopM
    LoopM -.->|"Next n_base"| LoopN
    LoopN -.->|"Next b_base"| OuterBatch
```

**Key Implementation Details:**

1. **Negative Strides Handling:** When `incx < 0` or `incy < 0`, offsets are calculated to ensure correct element access:
   ```cpp
   int64_t shiftx = (incx_64 < 0 ? -incx_64 * (m_64 - m - m_base) : m_base * incx_64);
   ```

2. **Pointer Adjustment for Batching:** The `adjust_ptr_batch` helper handles both strided batching and pointer arrays:
   ```cpp
   auto x_ptr = adjust_ptr_batch(x, b_base, stridex);  // For strided: x + b_base*stridex
                                                         // For batched: x + b_base
   ```

3. **2D Offset Calculation:** For matrix `A` with leading dimension `lda`:
   ```cpp
   auto shiftA = lda_64 * n_base + m_base + offsetA;  // Column-major layout
   ```

**Sources:** [library/src/src64/blas2/rocblas_ger_kernels_64.cpp:29-91](), [library/src/include/int64_helpers.hpp:82-117]()

---

## Pointer Adjustment Utilities

### Template Functions for Different Pointer Types

The `adjust_ptr_batch` function is overloaded to handle different pointer types used by standard, strided_batched, and batched APIs:

| API Variant | Pointer Type | Adjustment Logic |
|-------------|--------------|------------------|
| **Standard** | `T*` | `p + block * stride` |
| **Strided Batched** | `T*` | `p + block * stride` |
| **Batched** | `T* const*` | `p + block` (array of pointers) |
| **Batched (mutable)** | `T**` | `p + block` |

**Implementation:**

```cpp
// For device pointers (non-batched and strided_batched)
template <typename T>
auto adjust_ptr_batch(T* p, int64_t block, rocblas_stride stride) {
    return p + block * stride;
}

// For device array of device pointers (batched)
template <typename T>
auto adjust_ptr_batch(T* const* p, int64_t block, rocblas_stride stride) {
    return p + block;  // Stride parameter ignored for pointer arrays
}
```

This design enables the same chunking code to work across all API variants (standard, strided_batched, and batched).

**Sources:** [library/src/include/int64_helpers.hpp:82-117]()

---

## Build System Configuration

### Compile-Time API Selection

The build system uses preprocessor macros to control ILP64 compilation and API generation:

```mermaid
graph TB
    subgraph "Build Configuration"
        ILP64_DEFINE["ROCBLAS_INTERNAL_ILP64<br/>preprocessor define"]
        ROCBLAS_INT["rocblas_int type definition"]
    end
    
    subgraph "API Macros"
        API_MACRO["ROCBLAS_API macro"]
        API_STR["ROCBLAS_API_STR macro"]
        SUFFIX["rocblas_api_suffix template"]
    end
    
    subgraph "Code Generation"
        C_API["C API function names"]
        FORTRAN_API["Fortran API wrappers"]
        BENCH_API["Benchmark tool API"]
    end
    
    ILP64_DEFINE -->|"Defined"| ROCBLAS_INT
    ROCBLAS_INT -->|"typedef int64_t"| API_MACRO
    ROCBLAS_INT -.->|"Not defined:<br/>typedef int32_t"| API_MACRO
    
    API_MACRO --> C_API
    API_STR --> FORTRAN_API
    SUFFIX --> BENCH_API
    
    C_API --> |"ROCBLAS_API(scal)<br/>→ scal_64"| FORTRAN_API
    API_STR --> |"ROCBLAS_API_STR(scal)<br/>→ \"scal_64\""| BENCH_API
```

**Macro Definitions:**

```cpp
// API function name selection
#if defined(ROCBLAS_INTERNAL_ILP64)
#define ROCBLAS_API(_f) _f##_64
#else
#define ROCBLAS_API(_f) _f
#endif

// String version for logging
#if defined(ROCBLAS_INTERNAL_ILP64)
#define ROCBLAS_API_STR(_f) #_f "_64"
#else
#define ROCBLAS_API_STR(_f) #_f
#endif

// Template-based suffix for generic code
template <typename T>
inline constexpr char rocblas_api_suffix[] = "";
template <>
inline constexpr char rocblas_api_suffix<int64_t>[] = "_64";
```

**Usage Example:**
```cpp
// In implementation file
INST_TRSM_C_API(rocblas_int);  // Generates rocblas_strsm for 32-bit build
                                // or rocblas_strsm_64 for ILP64 build
```

**Sources:** [library/src/include/int64_helpers.hpp:28-52](), [library/src/blas3/rocblas_trsm.cpp:23-25]()

---

## Fortran Interface Support

### Dual API Fortran Bindings

Both 32-bit and 64-bit APIs have complete Fortran bindings with proper integer type mapping:

```mermaid
graph LR
    subgraph "Fortran Module"
        FMOD["rocblas_module.f90"]
        F32["rocblas_sscal<br/>(integer(c_int) n)"]
        F64["rocblas_sscal_64<br/>(integer(c_int64_t) n)"]
    end
    
    subgraph "Fortran Wrapper Layer"
        FWRAP["rocblas_fortran.f90"]
        FWRAP32["rocblas_sscal_fortran"]
        FWRAP64["rocblas_sscal_64_fortran"]
    end
    
    subgraph "C API"
        C32["rocblas_sscal"]
        C64["rocblas_sscal_64"]
    end
    
    FMOD --> F32
    FMOD --> F64
    
    F32 -.->|"bind(c)"| C32
    F64 -.->|"bind(c)"| C64
    
    FWRAP --> FWRAP32
    FWRAP --> FWRAP64
    
    FWRAP32 --> F32
    FWRAP64 --> F64
```

**Fortran Declaration Example:**

```fortran
! 32-bit interface
interface
    function rocblas_sscal(handle, n, alpha, x, incx) &
        bind(c, name='rocblas_sscal')
        use iso_c_binding
        integer(c_int), value :: n
        integer(c_int), value :: incx
        ! ... other parameters
    end function rocblas_sscal
end interface

! 64-bit interface
interface
    function rocblas_sscal_64(handle, n, alpha, x, incx) &
        bind(c, name='rocblas_sscal_64')
        use iso_c_binding
        integer(c_int64_t), value :: n
        integer(c_int64_t), value :: incx
        ! ... other parameters
    end function rocblas_sscal_64
end interface
```

**Type Mapping:**

| Fortran Type | C Type | Purpose |
|--------------|--------|---------|
| `integer(c_int)` | `int32_t` | 32-bit dimensions, increments |
| `integer(c_int64_t)` | `int64_t` | 64-bit dimensions, increments |
| `type(c_ptr)` | `void*` | Opaque pointers (handle, data) |

**Sources:** [library/include/rocblas_module.f90:443-456](), [clients/include/rocblas_fortran.f90:134-229](), [clients/include/rocblas_fortran.h.in:23-28]()

---

## API Coverage

### Complete Function Coverage

All rocBLAS functions have corresponding `_64` variants across all BLAS levels and variants:

**BLAS Level 1 Functions (64-bit versions):**
- Vector scaling: `rocblas_sscal_64`, `rocblas_dscal_64`, `rocblas_cscal_64`, `rocblas_zscal_64`
- Vector copy: `rocblas_scopy_64`, `rocblas_dcopy_64`, `rocblas_ccopy_64`, `rocblas_zcopy_64`
- Vector addition: `rocblas_saxpy_64`, `rocblas_daxpy_64`, `rocblas_caxpy_64`, `rocblas_zaxpy_64`
- Dot products: `rocblas_sdot_64`, `rocblas_ddot_64`, `rocblas_cdot_64`, `rocblas_zdot_64`
- Norms: `rocblas_snrm2_64`, `rocblas_dnrm2_64`, `rocblas_scnrm2_64`, `rocblas_dznrm2_64`
- Index functions: `rocblas_isamax_64`, `rocblas_idamax_64`, `rocblas_icamax_64`, `rocblas_izamax_64`

**BLAS Level 2 Functions (64-bit versions):**
- Matrix-vector multiply: `rocblas_sgemv_64`, `rocblas_dgemv_64`, `rocblas_cgemv_64`, `rocblas_zgemv_64`
- Rank-1 update: `rocblas_sger_64`, `rocblas_dger_64`, `rocblas_cger_64`, `rocblas_zger_64`
- Triangular solve: `rocblas_strsv_64`, `rocblas_dtrsv_64`, `rocblas_ctrsv_64`, `rocblas_ztrsv_64`
- Symmetric operations: `rocblas_ssymv_64`, `rocblas_ssyr_64`, etc.

**BLAS Level 3 Functions (64-bit versions):**
- Matrix multiply: `rocblas_sgemm_64`, `rocblas_dgemm_64`, `rocblas_cgemm_64`, `rocblas_zgemm_64`
- Triangular solve with multiple RHS: `rocblas_strsm_64`, `rocblas_dtrsm_64`, `rocblas_ctrsm_64`, `rocblas_ztrsm_64`
- Symmetric/Hermitian operations: `rocblas_ssymm_64`, `rocblas_ssyrk_64`, etc.
- Triangular operations: `rocblas_strmm_64`, `rocblas_strtri_64`, etc.

**Batched and Strided Batched Variants:**
- All `_batched` functions: `rocblas_sgemm_batched_64`, etc.
- All `_strided_batched` functions: `rocblas_sgemm_strided_batched_64`, etc.

**Auxiliary Functions (64-bit versions):**
- `rocblas_set_vector_64`, `rocblas_get_vector_64`
- `rocblas_set_matrix_64`, `rocblas_get_matrix_64`
- `rocblas_set_vector_async_64`, `rocblas_get_vector_async_64`
- `rocblas_set_matrix_async_64`, `rocblas_get_matrix_async_64`

**Current Limitations:**
- Extended precision functions (`_ex` suffix) currently only support 32-bit integers:
  - `rocblas_trsm_ex`, `rocblas_trsm_batched_ex`, `rocblas_trsm_strided_batched_ex` (no `_64` versions)
  - Note in code: "only 32-bit trsm_ex for now"

**Sources:** [library/include/internal/rocblas-functions.h:108-448](), [library/include/internal/rocblas-auxiliary.h:117-220](), [library/src/blas3/rocblas_trsm.cpp:27-28]()

---

## Usage Guidelines

### When to Use ILP64 API

**Use the `_64` API when:**
- Problem dimensions exceed 2^31-1 elements in any dimension
- Batch counts exceed 2^31-1
- Leading dimensions exceed 2^31-1
- Working with very large strided_batched problems where strides exceed int32_t range
- Interfacing with other libraries using ILP64 interfaces (e.g., MKL ILP64)

**Performance Considerations:**

1. **Small to moderate problems:** The 32-bit API has slightly less overhead (no chunking logic)
2. **Large problems (> 2^31-1):** The `_64` API provides the only solution
3. **Near-threshold problems:** Chunking overhead is minimal when only one or two chunks are needed

**Example Usage:**

```cpp
// Problem with 3 billion elements
int64_t n = 3000000000LL;
int64_t incx = 1;

// Must use _64 API
rocblas_sscal_64(handle, n, &alpha, x, incx);

// 32-bit API would overflow:
// rocblas_sscal(handle, (rocblas_int)n, &alpha, x, incx);  // INCORRECT
```

**Memory Requirements:**
- Large problems require proportionally large GPU memory
- A vector of 3 billion single-precision floats requires 12 GB of memory
- Ensure sufficient device memory before attempting large operations

**Sources:** [library/include/internal/rocblas-functions.h:78-132](), [library/src/include/int64_helpers.hpp:54-77]()

---

## Implementation Pattern Summary

### Code Entity Mapping

Key files and entities implementing ILP64 support:

```mermaid
graph TB
    subgraph "Public API Headers"
        FUNCTIONS["rocblas-functions.h<br/>All _64 function declarations"]
        AUXILIARY["rocblas-auxiliary.h<br/>Auxiliary _64 functions"]
        TYPES["rocblas-types.h<br/>rocblas_int typedef"]
    end
    
    subgraph "Implementation Utilities"
        HELPERS["int64_helpers.hpp<br/>ROCBLAS_API macro<br/>adjust_ptr_batch<br/>chunk constants"]
    end
    
    subgraph "64-bit Implementation Files"
        SRC64["library/src/src64/<br/>blas1/blas2/blas3/<br/>*_64.cpp files"]
        LAUNCHER64["*_launcher_64 functions<br/>Chunking implementation"]
    end
    
    subgraph "32-bit API (Called by chunks)"
        SRC32["library/src/<br/>blas1/blas2/blas3/<br/>*.cpp files"]
        INTERNAL32["rocblas_internal_* functions<br/>32-bit kernels"]
    end
    
    FUNCTIONS -.->|"Declares"| SRC64
    AUXILIARY -.->|"Declares"| SRC64
    
    HELPERS -.->|"Provides macros/utils"| SRC64
    HELPERS -.->|"Provides macros/utils"| SRC32
    
    SRC64 -->|"Implements chunking"| LAUNCHER64
    LAUNCHER64 -->|"Calls in chunks"| INTERNAL32
    INTERNAL32 -.->|"Defined in"| SRC32
```

**Key Entities:**

| Category | Entity | Purpose |
|----------|--------|---------|
| **Macros** | `ROCBLAS_API(_f)` | Appends `_64` suffix when `ROCBLAS_INTERNAL_ILP64` defined |
| **Macros** | `ROCBLAS_API_STR(_f)` | String version for logging |
| **Constants** | `c_i64_grid_X_chunk` | M/N dimension chunk size (268M) |
| **Constants** | `c_i64_grid_YZ_chunk` | batch_count chunk size (65,520) |
| **Functions** | `adjust_ptr_batch<T>()` | Template for pointer arithmetic across chunk boundaries |
| **Pattern** | `rocblas_*_launcher_64()` | 64-bit launcher with chunking loops |
| **Pattern** | `rocblas_internal_*_launcher()` | 32-bit internal API called by chunks |

**Sources:** [library/src/include/int64_helpers.hpp:1-118](), [library/include/internal/rocblas-functions.h:1-132](), [library/src/src64/blas2/rocblas_ger_kernels_64.cpp:1-91]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bump_develop_version.sh](bump_develop_version.sh)
- [bump_release-staging_version.sh](bump_release-staging_version.sh)
- [clients/CMakeLists.txt](clients/CMakeLists.txt)
- [clients/benchmarks/CMakeLists.txt](clients/benchmarks/CMakeLists.txt)
- [clients/cmake/FindROCmSMI.cmake](clients/cmake/FindROCmSMI.cmake)
- [clients/gtest/CMakeLists.txt](clients/gtest/CMakeLists.txt)
- [clients/samples/CMakeLists.txt](clients/samples/CMakeLists.txt)
- [install.sh](install.sh)
- [library/CMakeLists.txt](library/CMakeLists.txt)
- [library/src/CMakeLists.txt](library/src/CMakeLists.txt)
- [tensile_tag.txt](tensile_tag.txt)

</details>



The rocBLAS build system provides tools and configurations to compile, test, and package the rocBLAS library. This document explains how to build rocBLAS from source code, detailing the build infrastructure, configuration options, and supporting scripts. For information about installing pre-built packages, see the main documentation.

## Build System Architecture

The rocBLAS build system is based primarily on CMake with supporting Python and shell scripts to simplify the build process. It's designed to work across multiple platforms with a focus on Linux and Windows support.

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        rmake["rmake.py (Python script)"]
        install["install.sh (Linux script)"]
        cmake["Direct CMake usage"]
    end
    
    subgraph "Configuration"
        CMakeLists["CMakeLists.txt"]
        libCMake["library/CMakeLists.txt"]
        srcCMake["library/src/CMakeLists.txt"]
        clientCMake["clients/CMakeLists.txt"]
        BOptions["Build options"]
        TOptions["Toolchain options"]
    end
    
    subgraph "Dependencies"
        Tensile["Tensile"]
        HIP["HIP Runtime"]
        ROCm["ROCm Platform"]
        hipBLASLt["hipBLASLt"]
        BLAS["BLAS Library"]
    end
    
    subgraph "Build Artifacts"
        Library["rocBLAS Library"]
        ClientBin["Client Binaries"]
        Package["DEB/RPM Packages"]
        Tests["Test Suite"]
    end
    
    rmake --> CMakeLists
    install --> rmake
    cmake --> CMakeLists
    
    CMakeLists --> libCMake
    CMakeLists --> clientCMake
    CMakeLists --> BOptions
    CMakeLists --> TOptions
    libCMake --> srcCMake
    
    CMakeLists --> Tensile
    CMakeLists --> HIP
    CMakeLists --> ROCm
    CMakeLists --> hipBLASLt
    clientCMake --> BLAS
    
    srcCMake --> Library
    clientCMake --> ClientBin
    clientCMake --> Tests
    
    Library --> Package
    ClientBin --> Package
```

Sources: [CMakeLists.txt:23-367](), [library/CMakeLists.txt:22-148](), [library/src/CMakeLists.txt:22-100](), [clients/CMakeLists.txt:22-100]()

## Build Tools

### CMake

rocBLAS requires CMake 3.16.8 or newer. CMake is used to configure the build, generate build files, and handle dependencies. The main configuration happens in the top-level CMakeLists.txt files.

### Build Scripts

Two primary scripts simplify the build process:

1. **rmake.py**: A Python script that acts as the primary build tool, providing a simplified interface to CMake with many rocBLAS-specific options.

2. **install.sh** (Linux only): A bash script that handles dependency installation and invokes rmake.py for the actual build process.

```mermaid
flowchart TD
    subgraph "Entry Points"
        install["install.sh"]
        rmake["rmake.py"]
        cmake["Direct CMake"]
    end
    
    subgraph "Build Process"
        deps["Install Dependencies"]
        config["Configure with CMake"]
        compile["Compile Sources"]
        pack["Package/Install"]
    end
    
    install --> deps
    install --> rmake
    rmake --> config
    cmake --> config
    config --> compile
    compile --> pack
```

Sources: [install.sh:245-500](), [rmake.py:245-400](), [CMakeLists.txt:22-100]()

## Building rocBLAS from Source

### Basic Build Process

The basic process to build rocBLAS is:

1. Clone the repository:
   ```
   git clone https://github.com/ROCm/rocBLAS.git
   cd rocBLAS
   ```

2. Choose a build approach:

   **Linux with install.sh (recommended):**
   ```
   ./install.sh -d    # Install dependencies
   ./install.sh       # Build library
   ```

   **Using rmake.py directly:**
   ```
   python3 rmake.py [options]
   ```

   **Using CMake directly:**
   ```
   mkdir build && cd build
   cmake ..
   make -j$(nproc)
   ```

3. Find the built library in the output directory (default: `./build/release/rocblas-install`)

### Key Build Options

The most common build options can be specified either to install.sh, rmake.py, or directly to CMake:

| Option | Description | Default |
|--------|-------------|---------|
| `--build_dir` | Directory for build files | `./build` |
| `-c`, `--clients` | Build benchmark and test clients | OFF |
| `-g`, `--debug` | Build in debug mode | OFF (Release) |
| `-i`, `--install` | Install library after building | OFF |
| `-a`, `--architecture` | Specify GPU architectures to build for | "all" |
| `-s`, `--static` | Build static libraries | OFF (shared) |
| `--no_tensile` | Build without Tensile integration | OFF (with Tensile) |
| `--no_hipblaslt` | Build without hipBLASLt | OFF (with hipBLASLt) |

Sources: [rmake.py:40-175](), [install.sh:280-339](), [CMakeLists.txt:80-142]()

### GPU Architecture Selection

rocBLAS can be built for specific AMD GPU architectures by specifying the `-a/--architecture` option:

```
./install.sh -a "gfx900;gfx906:xnack-;gfx908:xnack-"
```

The architecture list is specified in the CMakeLists.txt file and depends on the ROCm version. For example:

```
gfx900 - Vega 10
gfx906 - Vega 20
gfx908 - MI100
gfx90a - MI200 series
gfx1030 - RDNA2 (Navi 2x)
gfx1100 - RDNA3 (Navi 3x)
```

Setting this to "all" builds for all supported architectures. Setting it to "auto" builds only for the architectures detected on the build machine.

Sources: [CMakeLists.txt:84-113](), [rmake.py:49-51]()

## Dependencies

### Core Dependencies

- **ROCm Platform**: Foundation for GPU computing on AMD hardware
- **HIP Runtime**: HIP libraries and compiler
- **CMake**: Build system generator (minimum 3.16.8)
- **Python**: Required for build scripts (Python 3)

### Optional Dependencies

- **Tensile**: High-performance GEMM implementation for AMD GPUs
- **hipBLASLt**: Lightweight BLAS-like library for AMD GPUs
- **BLAS Library**: Required for reference implementations in testing (BLIS or OpenBLAS)
- **GTest**: Google Test framework for unit testing

### Tensile Integration

Tensile provides optimized matrix multiplication kernels for AMD GPUs. The integration works in two ways:

1. **Default mode**: Tensile is downloaded and built during the rocBLAS build process
2. **Local development mode**: A local Tensile directory can be specified with `--test_local_path`

The Tensile version is controlled by:
- `tensile_tag.txt`: Specifies the Git commit hash to use
- `CMakeLists.txt`: Specifies the Tensile version number

```mermaid
flowchart TD
    subgraph "Tensile Integration"
        tensileBuild["TensileCreateLibraryFiles()"]
        TensileLib["TensileHost Library"]
        tensileTag["tensile_tag.txt"]
        tensileVer["TENSILE_VERSION in CMakeLists.txt"]
    end
    
    subgraph "rocBLAS Build"
        rocBuild["rocBLAS Library Build"]
        gemm["GEMM Implementation"]
    end
    
    tensileTag --> tensileBuild
    tensileVer --> tensileBuild
    tensileBuild --> TensileLib
    TensileLib --> rocBuild
    rocBuild --> gemm
```

Sources: [CMakeLists.txt:182-208](), [library/src/CMakeLists.txt:33-109](), [tensile_tag.txt:1]()

## Building Client Applications

rocBLAS includes several client applications for benchmarking, testing, and examples.

### Types of Clients

1. **Benchmarks**: Performance measurement tools
2. **Tests**: Correctness verification tests
3. **Samples**: Example code demonstrating library usage

### Building Clients

To build the client applications:

```
./install.sh -c    # Build with clients
```

or using rmake.py:
```
python3 rmake.py --clients
```

Client binaries are placed in `<build_dir>/release/clients/staging`.

### Client Build Configuration

Client applications have their own CMake configuration in the `clients/` directory:

- `clients/CMakeLists.txt`: Main client build configuration
- `clients/benchmarks/CMakeLists.txt`: Benchmark-specific configuration
- `clients/gtest/CMakeLists.txt`: Test-specific configuration
- `clients/samples/CMakeLists.txt`: Sample code configuration

Clients require additional dependencies like Google Test and a reference BLAS implementation (BLIS or OpenBLAS).

Sources: [clients/CMakeLists.txt:22-263](), [clients/benchmarks/CMakeLists.txt:22-113](), [clients/gtest/CMakeLists.txt:22-216](), [clients/samples/CMakeLists.txt:22-127]()

## Testing Infrastructure

rocBLAS includes a comprehensive testing infrastructure with multiple test levels.

```mermaid
flowchart TD
    subgraph "Test Configuration"
        YAML["YAML Test Definitions"]
        gentest["rocblas_gentest.py"]
        testData["Generated Test Data"]
    end
    
    subgraph "Test Execution"
        rtest["rtest.py"]
        gtest["Google Test Framework"]
        rtestXML["rtest.xml Test Sets"]
    end
    
    subgraph "Test Categories"
        smoke["Smoke Tests"]
        quick["Quick Tests"]
        nightly["Nightly Tests"]
        reg["Regression Tests"]
    end
    
    YAML --> gentest
    gentest --> testData
    testData --> gtest
    rtestXML --> rtest
    rtest --> gtest
    gtest --> smoke
    gtest --> quick
    gtest --> nightly
    gtest --> reg
```

### Test Configuration

Tests are defined in YAML files and processed by `rocblas_gentest.py` to generate test data. The main YAML files include:

- `rocblas_common.yaml`: Common definitions
- `rocblas_template.yaml`: Function templates
- `rocblas_smoke.yaml`: Minimal smoke tests
- `rocblas_gtest.yaml`: Main test suite

### Running Tests

Tests can be run using the `rtest.py` script or directly using the built test binaries:

```
cd <build_dir>/release/clients/staging
./rtest.py -t smoke    # Run smoke tests
./rocblas-test --gtest_filter=*quick*  # Run quick tests
```

Test sets are defined in `rtest.xml` and include options for smoke, regression, nightly, and other test categories.

Sources: [clients/common/rocblas_gentest.py:22-100](), [rtest.py:22-60](), [rtest.xml:1-30](), [clients/gtest/rocblas_gtest.yaml:1-6](), [clients/include/rocblas_smoke.yaml:1-50]()

## Packaging and Installation

rocBLAS can be packaged for distribution in various formats.

### Package Generation

To generate installable packages:

```
./install.sh -i    # Build and install
```

This will create DEB/RPM packages on Linux, depending on the distribution.

### Installation Structure

The installation includes:

- Headers in `${CMAKE_INSTALL_PREFIX}/include/rocblas/`
- Libraries in `${CMAKE_INSTALL_PREFIX}/lib/`
- Clients (if built) in `${CMAKE_INSTALL_PREFIX}/bin/`
- Tensile library files (if built with Tensile) in `${CMAKE_INSTALL_PREFIX}/lib/rocblas/`

### CMake Package Config

rocBLAS installs CMake package configuration files to make it easier for other projects to find and use rocBLAS:

- `rocblas-config.cmake`
- `rocblas-config-version.cmake`

Sources: [CMakeLists.txt:315-369](), [library/CMakeLists.txt:249-283](), [install.sh:540-577]()

## Advanced Topics

### Building for Multiple Architectures

rocBLAS supports building for multiple GPU architectures simultaneously:

```
./install.sh -a "gfx900;gfx906;gfx908"
```

### Static Library Build

To build rocBLAS as a static library:

```
./install.sh -s
```

### Code Coverage Build

For development and testing, rocBLAS supports code coverage builds:

```
python3 rmake.py --codecoverage --debug
```

### Custom Tensile Fork

For Tensile development, you can specify a custom fork and branch:

```
python3 rmake.py --fork MyGitHubUsername --branch my-feature-branch
```

Sources: [CMakeLists.txt:373-424](), [rmake.py:88-92](), [rmake.py:94-96]()

## Troubleshooting

### Common Build Issues

1. **CMake Version**: Ensure CMake 3.16.8 or newer is installed
2. **Missing Dependencies**: Run `./install.sh -d` to install required dependencies
3. **GPU Architecture Issues**: Specify the correct architecture with `-a/--architecture`
4. **Build Failures**: Check logs in the build directory for error details

### Getting Help

For build-related issues, refer to:
- GitHub Issues: Report problems on the rocBLAS repository
- ROCm Documentation: For information on ROCm installation and compatibility

Sources: [install.sh:455-480](), [rmake.py:450-475]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bump_develop_version.sh](bump_develop_version.sh)
- [bump_release-staging_version.sh](bump_release-staging_version.sh)
- [clients/CMakeLists.txt](clients/CMakeLists.txt)
- [clients/benchmarks/CMakeLists.txt](clients/benchmarks/CMakeLists.txt)
- [clients/cmake/FindROCmSMI.cmake](clients/cmake/FindROCmSMI.cmake)
- [clients/gtest/CMakeLists.txt](clients/gtest/CMakeLists.txt)
- [clients/samples/CMakeLists.txt](clients/samples/CMakeLists.txt)
- [install.sh](install.sh)
- [library/CMakeLists.txt](library/CMakeLists.txt)
- [library/src/CMakeLists.txt](library/src/CMakeLists.txt)
- [tensile_tag.txt](tensile_tag.txt)

</details>



This document describes the CMake-based build configuration system for rocBLAS, including key variables, options, GPU target selection, and dependency management. For information about Tensile code generation and integration, see [8.2](#8.2). For version management and packaging details, see [8.3](#8.3).

## Overview

The rocBLAS build system uses CMake as the primary configuration tool to orchestrate library compilation, Tensile kernel generation, dependency resolution, and client application builds. The main configuration file is [CMakeLists.txt:1-466](), which defines project structure, version management, GPU targets, and build options. The build system supports multiple platforms (Linux, Windows), GPU architectures (gfx803 through gfx1201), and build configurations (shared/static libraries, debug/release modes).

## CMake Version Requirements

rocBLAS requires CMake version 3.16.8 or later. The minimum version is enforced in [CMakeLists.txt:23](). If the system CMake is outdated, the [install.sh:463-481]() script can automatically download and build CMake 3.16.8 when invoked with the `--cmake_install` flag.

**Sources:** [CMakeLists.txt:23](), [install.sh:459-481]()

## Key CMake Variables

The following table summarizes the primary CMake variables used to configure the rocBLAS build:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `CMAKE_BUILD_TYPE` | STRING | Release | Build configuration: None, Debug, Release, RelWithDebInfo, MinSizeRel |
| `BUILD_SHARED_LIBS` | BOOL | ON | Build shared library (.so) instead of static (.a) |
| `GPU_TARGETS` | STRING | all | Semicolon-separated list of GPU architectures (e.g., "gfx90a;gfx942") |
| `BUILD_WITH_TENSILE` | BOOL | ON | Enable Tensile backend for optimized GEMM kernels |
| `BUILD_WITH_HIPBLASLT` | BOOL | ON | Enable hipBLASLt backend for gfx12+ architectures |
| `BUILD_CLIENTS` | BOOL | OFF | Build client applications (samples, tests, benchmarks) |
| `BUILD_CLIENTS_TESTS` | BOOL | OFF | Build Google Test suite |
| `BUILD_CLIENTS_BENCHMARKS` | BOOL | OFF | Build rocblas-bench performance tool |
| `BUILD_CLIENTS_SAMPLES` | BOOL | OFF | Build example programs |
| `BUILD_FORTRAN_CLIENTS` | BOOL | ON | Build Fortran interface and examples |
| `ROCM_PATH` | PATH | /opt/rocm | ROCm installation directory |
| `BUILD_ADDRESS_SANITIZER` | BOOL | OFF | Enable Address Sanitizer build |
| `BUILD_CODE_COVERAGE` | BOOL | OFF | Enable code coverage instrumentation |

**Sources:** [CMakeLists.txt:27-30,148-154,239-298](), [cmake/build-options.cmake]()

## GPU Target Configuration

### Target Selection Mechanism

GPU targets are specified using the `GPU_TARGETS` CMake variable. The build system supports version-specific default target lists that vary by ROCm platform version:

```mermaid
flowchart TD
    Start["User sets GPU_TARGETS or uses default 'all'"]
    CheckDeprecated{"AMDGPU_TARGETS set<br/>(deprecated)?"}
    UseAMDGPU["Use AMDGPU_TARGETS value<br/>Issue deprecation warning"]
    CheckAll{"GPU_TARGETS == 'all'?"}
    GetVersion["Determine ROCM_PLATFORM_VERSION"]
    SelectList["Select appropriate TARGET_LIST_ROCM_X.X"]
    UseSpecified["Use user-specified GPU_TARGETS"]
    ValidateTargets["rocm_check_target_ids()<br/>Validate compiler support"]
    CheckEmpty{"target_list empty?"}
    FatalError["FATAL_ERROR:<br/>Unsupported targets"]
    SetFinal["Set GPU_TARGETS and AMDGPU_TARGETS<br/>CACHE variables FORCE"]
    End["GPU targets configured"]

    Start --> CheckDeprecated
    CheckDeprecated -->|Yes| UseAMDGPU
    CheckDeprecated -->|No| CheckAll
    UseAMDGPU --> CheckAll
    CheckAll -->|Yes| GetVersion
    CheckAll -->|No| UseSpecified
    GetVersion --> SelectList
    SelectList --> ValidateTargets
    UseSpecified --> ValidateTargets
    ValidateTargets --> CheckEmpty
    CheckEmpty -->|Yes| FatalError
    CheckEmpty -->|No| SetFinal
    SetFinal --> End
```

**Sources:** [CMakeLists.txt:115-146]()

### Supported GPU Architectures by ROCm Version

The [CMakeLists.txt:84-113]() file defines version-specific target lists:

- **ROCm 5.6**: gfx803, gfx900, gfx906:xnack-, gfx908:xnack-, gfx90a:xnack+/-, gfx1010, gfx1012, gfx1030, gfx1100, gfx1101, gfx1102
- **ROCm 5.7**: Adds gfx942
- **ROCm 6.0**: Removes gfx803
- **ROCm 6.3**: Adds gfx1151, gfx1200, gfx1201; simplifies gfx90a (no explicit xnack variants)
- **ROCm 6.5**: Adds gfx950

For Address Sanitizer builds (`BUILD_ADDRESS_SANITIZER=ON`), only xnack+ architectures are supported: gfx908:xnack+, gfx90a:xnack+, gfx942:xnack+, gfx950:xnack+.

**Sources:** [CMakeLists.txt:84-95]()

### Target ID Syntax

Target IDs may include feature modifiers using the syntax `gfxXXX:feature+` or `gfxXXX:feature-`. The most common feature is `xnack` (extended non-uniform memory access):

- `gfx90a:xnack+` - gfx90a with xnack enabled
- `gfx90a:xnack-` - gfx90a with xnack disabled
- `gfx90a` - Both variants will be built (ROCm 6.3+)

The `rocm_check_target_ids()` function from ROCm-cmake validates that the specified targets are supported by the compiler.

**Sources:** [CMakeLists.txt:130-141]()

## Build Type Configuration

### Standard CMake Build Types

The build type is controlled by `CMAKE_BUILD_TYPE` and defaults to `Release`:

- **Release**: Optimizations enabled (`-O3`), no debug symbols
- **Debug**: No optimizations, debug symbols (`-g`)
- **RelWithDebInfo**: Optimizations with debug symbols
- **MinSizeRel**: Optimize for size

The default is set in [CMakeLists.txt:27-30]() before the `project()` command to ensure proper propagation.

**Sources:** [CMakeLists.txt:27-30](), [clients/CMakeLists.txt:26-29]()

### Special Build Modes

**Address Sanitizer Build**

Enabled via `BUILD_ADDRESS_SANITIZER=ON`, this mode:
- Restricts GPU targets to xnack+ architectures only
- Links against `hip-runtime-amd-asan` instead of standard runtime
- Used for detecting memory errors

**Code Coverage Build**

Enabled via `BUILD_CODE_COVERAGE=ON`, this mode:
- Adds `-fprofile-arcs -ftest-coverage` compiler flags
- Links with `--coverage -lgcov`
- Supports `make coverage` targets for generating coverage reports

**Sources:** [CMakeLists.txt:83-95,321-330,375-426](), [library/CMakeLists.txt:143-147]()

## Dependency Configuration

### Tensile Integration

Tensile is the primary backend for GEMM operations and is controlled by `BUILD_WITH_TENSILE`:

```mermaid
flowchart TD
    Start["BUILD_WITH_TENSILE enabled?"]
    CheckPip{"BUILD_WITH_PIP?"}
    LocalPath{"Tensile_TEST_LOCAL_PATH set?"}
    VirtualenvInstallLocal["virtualenv_install(Tensile_TEST_LOCAL_PATH)<br/>Copy local Tensile"]
    ReadTag["Read tensile_tag.txt<br/>Get commit hash"]
    VirtualenvInstallGit["virtualenv_install()<br/>git+https://github.com/ROCm/Tensile.git@{tag}"]
    FindPackage["find_package(Tensile EXACT REQUIRED)"]
    SetupArch["Set Tensile_ARCHITECTURE = GPU_TARGETS<br/>Expand gfx90a variants"]
    DefineVars["Define TENSILE_DEFINES:<br/>BUILD_WITH_TENSILE<br/>ROCBLAS_TENSILE_SEPARATE_ARCH<br/>ROCBLAS_TENSILE_LAZY_LOAD"]
    End["Tensile configured"]

    Start -->|Yes| CheckPip
    Start -->|No| End
    CheckPip -->|Yes| LocalPath
    CheckPip -->|No| FindPackage
    LocalPath -->|Yes| VirtualenvInstallLocal
    LocalPath -->|No| ReadTag
    VirtualenvInstallLocal --> FindPackage
    ReadTag --> VirtualenvInstallGit
    VirtualenvInstallGit --> FindPackage
    FindPackage --> SetupArch
    SetupArch --> DefineVars
    DefineVars --> End
```

**Sources:** [CMakeLists.txt:176-209]()

**Key Tensile Variables:**

- `Tensile_ARCHITECTURE`: Set to `GPU_TARGETS` with special handling for gfx90a (expands to both xnack+ and xnack-)
- `TENSILE_VERSION`: Required exact version (4.44.0 as of ROCm 6.5)
- `tensile_tag`: Git commit hash read from [tensile_tag.txt:1]()
- `Tensile_TEST_LOCAL_PATH`: Path to local Tensile for development (bypasses git download)
- `Tensile_SEPARATE_ARCHITECTURES`: Controls whether Tensile generates separate libraries per architecture
- `Tensile_LAZY_LIBRARY_LOADING`: Enables lazy loading of Tensile solution libraries

**Sources:** [CMakeLists.txt:176-232](), [library/src/CMakeLists.txt:33-122]()

### hipBLASLt Integration

hipBLASLt provides an alternative GEMM backend optimized for newer architectures (gfx12+):

- **Default**: ON for shared library builds with Tensile enabled
- **Disabled when**: Windows build, static library, or `BUILD_WITH_TENSILE=OFF`
- **Version Requirement**: Configurable via `HIPBLASLT_VERSION` (default 1.0.0)
- **Path**: Configurable via `hipblaslt_path` (default /opt/rocm)

The [CMakeLists.txt:148-162]() section ensures hipBLASLt is found early if enabled, and [CMakeLists.txt:234-237]() defines `BUILD_WITH_HIPBLASLT` preprocessor macro and adds package dependencies.

**Sources:** [CMakeLists.txt:148-162,234-237]()

### Python and Virtualenv

Python 3 is required for Tensile code generation. The build system:

1. Searches for `Python3::Interpreter` via `find_package(Python3 REQUIRED)` [CMakeLists.txt:45-48]()
2. Creates a Python virtual environment in `${CMAKE_BINARY_DIR}/virtualenv` via [cmake/virtualenv.cmake]()
3. Installs Tensile from git or local path into the virtualenv
4. Adds the virtualenv to `CMAKE_PREFIX_PATH` for subsequent `find_package(Tensile)` calls

**Sources:** [CMakeLists.txt:45-48,184-206](), [cmake/virtualenv.cmake]()

### HIP and ROCm Dependencies

The build system locates HIP and ROCm components:

- **HIP**: Found via `find_package(hip REQUIRED CONFIG)` with search paths including `ROCM_PATH`, `/opt/rocm`
- **ROCm-cmake**: Automatically downloaded if not found via [cmake/get-rocm-cmake.cmake]()
- **Runtime Dependencies**: Enforces minimum `hip-runtime-amd >= 4.5.0` for shared builds

The [CMakeLists.txt:78-80]() appends multiple ROCm paths to `CMAKE_PREFIX_PATH` to work around symlink issues in llvm and hip cmake modules.

**Sources:** [CMakeLists.txt:56-67,78-81,214-216,318-331]()

### Client Dependencies

When building clients (`BUILD_CLIENTS=true`), additional dependencies are required:

**Core Dependencies:**
- OpenMP (`libomp-dev` on Ubuntu, `libgomp` on RHEL/CentOS)
- Fortran compiler (`gfortran`, `gcc-fortran`) if `BUILD_FORTRAN_CLIENTS=ON`
- GTest for testing framework
- BLIS or OpenBLAS for reference BLAS implementation

**Platform-Specific Packages:**

The [install.sh:117-186]() script defines platform-specific dependency lists:
- Ubuntu: `python3-venv`, `python3-pip`, `gfortran`, `libomp-dev`
- CentOS/RHEL 7: `devtoolset-7-gcc-gfortran`, `libgomp`
- CentOS/RHEL 8+: `gcc-gfortran`, `libgomp`
- SLES: `gcc-fortran`, `libgomp1`

**Sources:** [install.sh:104-248](), [clients/CMakeLists.txt:69-212]()

## CMake Workflow and Subdirectories

The build process follows this hierarchical structure:

```mermaid
flowchart TD
    Root["Root CMakeLists.txt"]
    SetupVersion["rocm_setup_version(VERSION 5.1.0)<br/>Set version from VERSION_STRING"]
    ConfigureGPU["Configure GPU_TARGETS<br/>Validate with rocm_check_target_ids()"]
    FindTensile["find_package(Tensile) if BUILD_WITH_TENSILE"]
    FindHipBLASLt["find_package(hipblaslt) if BUILD_WITH_HIPBLASLT"]
    FindHip["find_package(hip REQUIRED)"]
    SetupClients["Setup client components and dependencies<br/>if BUILD_CLIENTS"]
    LibrarySubdir["add_subdirectory(library)"]
    ClientsSubdir["add_subdirectory(clients)"]
    CreatePackage["rocm_create_package()<br/>Generate DEB/RPM packages"]
    
    LibraryCMake["library/CMakeLists.txt"]
    LibSrcSubdir["add_subdirectory(src)"]
    
    SrcCMake["library/src/CMakeLists.txt"]
    TensileCreate["TensileCreateLibraryFiles()<br/>Generate Tensile kernels"]
    AddLibrary["add_library(rocblas)<br/>Compile BLAS1/2/3 sources"]
    LinkTensile["Link TensileHost if BUILD_SHARED_LIBS"]
    GenerateExport["generate_export_header()"]
    
    ClientsCMake["clients/CMakeLists.txt"]
    SamplesSubdir["add_subdirectory(samples)"]
    GtestSubdir["add_subdirectory(gtest)"]
    BenchSubdir["add_subdirectory(benchmarks)"]

    Root --> SetupVersion
    SetupVersion --> ConfigureGPU
    ConfigureGPU --> FindTensile
    FindTensile --> FindHipBLASLt
    FindHipBLASLt --> FindHip
    FindHip --> SetupClients
    SetupClients --> LibrarySubdir
    LibrarySubdir --> ClientsSubdir
    ClientsSubdir --> CreatePackage
    
    LibrarySubdir -.-> LibraryCMake
    LibraryCMake --> LibSrcSubdir
    
    LibSrcSubdir -.-> SrcCMake
    SrcCMake --> TensileCreate
    TensileCreate --> AddLibrary
    AddLibrary --> LinkTensile
    LinkTensile --> GenerateExport
    
    ClientsSubdir -.-> ClientsCMake
    ClientsCMake --> SamplesSubdir
    ClientsCMake --> GtestSubdir
    ClientsCMake --> BenchSubdir
```

**Sources:** [CMakeLists.txt:1-466](), [library/CMakeLists.txt:1-296](), [library/src/CMakeLists.txt:1-854](), [clients/CMakeLists.txt:1-264]()

## Environment Variables

Several environment variables influence the CMake configuration:

| Variable | Purpose | Example |
|----------|---------|---------|
| `ROCM_PATH` | Override ROCm installation path | `/opt/rocm-6.5.0` |
| `GPU_TARGETS` | Set GPU architectures (alternative to CMake var) | `gfx90a;gfx942` |
| `ROCBLAS_TENSILE_LIBPATH` | Override Tensile library path at runtime | `/custom/path/to/tensile` |
| `ROCBLAS_USE_HIPBLASLT` | Force hipBLASLt usage at runtime | `1` or `0` |
| `HIP_DIR` | Override HIP installation directory | `/opt/rocm/hip` |
| `CMAKE_PREFIX_PATH` | Additional paths for find_package() | `/usr/local;/custom` |

The [CMakeLists.txt:80]() explicitly adds multiple ROCm paths to `CMAKE_PREFIX_PATH` to handle various installation layouts.

**Sources:** [CMakeLists.txt:33,78-81,115-122]()

## Preprocessor Definitions

The build system defines several preprocessor macros that control compilation:

**Tensile-related:**
- `BUILD_WITH_TENSILE`: Tensile backend enabled
- `ROCBLAS_TENSILE_SEPARATE_ARCH`: Tensile uses separate libraries per architecture (0 or 1)
- `ROCBLAS_TENSILE_LAZY_LOAD`: Tensile solution libraries loaded on demand (0 or 1)

**hipBLASLt-related:**
- `BUILD_WITH_HIPBLASLT`: hipBLASLt backend enabled

**General:**
- `ROCM_USE_FLOAT16`: Enable float16 support
- `ROCBLAS_INTERNAL_API`: Enable internal API functions
- `ROCBLAS_BETA_FEATURES_API`: Enable beta/experimental APIs
- `rocblas_EXPORTS`: Building library (for symbol visibility)
- `ROCBLAS_INTERNAL_ILP64`: Source file compiled for 64-bit integer API

These are set in [CMakeLists.txt:220-237]() and [library/src/CMakeLists.txt:667-669,736]().

**Sources:** [CMakeLists.txt:220-237](), [library/src/CMakeLists.txt:667-669,736](), [library/CMakeLists.txt:68-71]()

## Version Management

Version information is managed through multiple mechanisms:

**Version String:**
- Defined in [CMakeLists.txt:75]() as `VERSION_STRING "5.1.0"`
- Passed to `rocm_setup_version()` from ROCm-cmake [CMakeLists.txt:76]()
- Used for package naming and library SOVERSION

**SOVERSION:**
- Library ABI version defined in [library/CMakeLists.txt:162]() as `rocblas_SOVERSION 5.1`
- Set via `rocm_set_soversion()` in [library/CMakeLists.txt:149]()

**Commit Hashes:**
- rocBLAS commit hash: Extracted via `git rev-parse HEAD` [library/CMakeLists.txt:204-208]()
- Tensile commit hash: Read from [tensile_tag.txt:1]()
- Both written to `rocblas-version.h` via `configure_file()` [library/CMakeLists.txt:227-228]()

**Version Bumping Scripts:**
- [bump_develop_version.sh](): Updates Tensile version, rocBLAS version, and SOVERSION for develop branch
- [bump_release-staging_version.sh](): Updates only Tensile version for release-staging branch

**Sources:** [CMakeLists.txt:75-76](), [library/CMakeLists.txt:162,204-228](), [bump_develop_version.sh:1-29]()

## Configuration Example

A typical CMake configuration command:

```bash
cmake -S . -B build \
  -DCMAKE_BUILD_TYPE=Release \
  -DGPU_TARGETS="gfx90a;gfx942;gfx1100" \
  -DBUILD_WITH_TENSILE=ON \
  -DBUILD_WITH_HIPBLASLT=ON \
  -DBUILD_CLIENTS_TESTS=ON \
  -DBUILD_CLIENTS_BENCHMARKS=ON \
  -DROCM_PATH=/opt/rocm
```

This configures:
- Release build with optimizations
- Three GPU architectures (MI200, MI300A/X, Navi31)
- Tensile and hipBLASLt backends enabled
- Client tests and benchmarks built
- ROCm installation at /opt/rocm

**Sources:** [install.sh:532](), [CMakeLists.txt]()

---

# Page: Tensile Integration and Code Generation

# Tensile Integration and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bump_develop_version.sh](bump_develop_version.sh)
- [bump_release-staging_version.sh](bump_release-staging_version.sh)
- [clients/CMakeLists.txt](clients/CMakeLists.txt)
- [clients/benchmarks/CMakeLists.txt](clients/benchmarks/CMakeLists.txt)
- [clients/cmake/FindROCmSMI.cmake](clients/cmake/FindROCmSMI.cmake)
- [clients/gtest/CMakeLists.txt](clients/gtest/CMakeLists.txt)
- [clients/samples/CMakeLists.txt](clients/samples/CMakeLists.txt)
- [install.sh](install.sh)
- [library/CMakeLists.txt](library/CMakeLists.txt)
- [library/src/CMakeLists.txt](library/src/CMakeLists.txt)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8B8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8B8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8F8B8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_B8F8B8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8B8B8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8B8B8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8F8S_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942/aquavanjaram942_Cijk_Ailk_Bjlk_F8F8S_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bjlk_SB.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Ailk_Bljk_SB.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bjlk_SB.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml)
- [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_SB.yaml](library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_SB.yaml)
- [tensile_tag.txt](tensile_tag.txt)

</details>



## Purpose and Scope

This document describes how Tensile, AMD's tensor operation compiler, is integrated into the rocBLAS build system and how it generates optimized GPU kernels for GEMM operations. The focus is on build-time processes: downloading Tensile, configuring kernel libraries via YAML files, generating architecture-specific code, and compiling the results into the rocBLAS library.

For runtime Tensile usage, including the TensileHost singleton and solution selection, see [Tensile and hipBLASLt Integration](#2.3). For GEMM execution flow, see [GEMM API and Execution Flow](#3.1). For architecture-specific kernel tuning strategies, see [Architecture-Specific GEMM Tuning](#3.3).

## Overview of Tensile Integration

Tensile is an external code generator that produces highly optimized GPU kernels for matrix multiplication operations. During the rocBLAS build process, Tensile:

1. Is downloaded from a specific git commit specified in `tensile_tag.txt`
2. Reads YAML configuration files that define problem types and solution parameters
3. Generates GPU assembly kernels (`.co` code object files) for target architectures
4. Produces a library structure that rocBLAS loads at runtime

The integration is controlled primarily through CMake configuration variables and occurs entirely at build time. The generated kernels are then compiled and either statically linked or dynamically loaded by rocBLAS.

**Sources:** [CMakeLists.txt:176-208](), [library/src/CMakeLists.txt:33-122]()

## Tensile Version Management

### Version Pinning Mechanism

```mermaid
graph TB
    subgraph "Version Control"
        TensileTag["tensile_tag.txt<br/>Git commit hash"]
        CMakeLists["CMakeLists.txt<br/>TENSILE_VERSION"]
        BumpScript["bump_develop_version.sh<br/>Version update script"]
    end
    
    subgraph "CMake Configuration"
        ReadTag["Read tensile_tag variable<br/>CMakeLists.txt:199"]
        SetVersion["Set TENSILE_VERSION<br/>CMakeLists.txt:182"]
        ConfigureTensile["Configure Tensile download<br/>CMakeLists.txt:201"]
    end
    
    subgraph "Download Source"
        GitHubURL["github.com/ROCm/Tensile.git<br/>@{tensile_tag}"]
        Virtualenv["Python virtualenv<br/>BUILD_WITH_PIP"]
        TensileInstall["Tensile installation<br/>in virtualenv"]
    end
    
    TensileTag --> ReadTag
    CMakeLists --> SetVersion
    BumpScript --> TensileTag
    BumpScript --> CMakeLists
    
    ReadTag --> ConfigureTensile
    SetVersion --> ConfigureTensile
    ConfigureTensile --> GitHubURL
    GitHubURL --> Virtualenv
    Virtualenv --> TensileInstall
```

rocBLAS pins to specific Tensile versions using two mechanisms:

- **`tensile_tag.txt`**: Contains the exact git commit hash to use (e.g., `f86b000fb88bb144fc568d91aeb9b70ea3059125`)
- **`TENSILE_VERSION`**: Declared in CMakeLists.txt as the required Tensile version (e.g., `4.44.0`)

The version bump scripts (`bump_develop_version.sh`, `bump_release-staging_version.sh`) update both values atomically to maintain consistency between rocBLAS releases and Tensile versions.

**Sources:** [tensile_tag.txt:1](), [CMakeLists.txt:182](), [bump_develop_version.sh:5-22]()

### Tensile Fork and Tag Configuration

The build system allows specifying a custom Tensile fork and tag:

```cmake
set( tensile_fork "ROCm" CACHE STRING "Tensile fork to use" )
file (STRINGS "tensile_tag.txt" read_tensile_tag)
set( tensile_tag ${read_tensile_tag} CACHE STRING "Tensile tag to download" )
virtualenv_install("git+https://github.com/${tensile_fork}/Tensile.git@${tensile_tag}")
```

This flexibility enables testing with custom Tensile branches during development while maintaining reproducible production builds.

**Sources:** [CMakeLists.txt:198-202]()

## Build-Time Tensile Setup

### Dependency Installation

```mermaid
graph LR
    subgraph "install.sh Execution"
        DetectOS["Detect OS distribution<br/>install.sh:265-273"]
        InstallPkgs["install_packages()<br/>Python, PyYAML, virtualenv"]
    end
    
    subgraph "CMake Configuration"
        FindPython["Find Python3<br/>CMakeLists.txt:45-48"]
        CheckTensileFlag["BUILD_WITH_TENSILE?<br/>CMakeLists.txt:176"]
        SetupVirtualenv["virtualenv module<br/>CMakeLists.txt:191"]
    end
    
    subgraph "Tensile Installation"
        CreateVenv["Create Python virtualenv<br/>BUILD_WITH_PIP"]
        DownloadTensile["Download from GitHub<br/>virtualenv_install()"]
        InstallDeps["Install Tensile dependencies<br/>requirements.txt"]
        FindTensilePackage["find_package Tensile<br/>CMakeLists.txt:207"]
    end
    
    DetectOS --> InstallPkgs
    InstallPkgs --> FindPython
    FindPython --> CheckTensileFlag
    CheckTensileFlag -->|Yes| SetupVirtualenv
    SetupVirtualenv --> CreateVenv
    CreateVenv --> DownloadTensile
    DownloadTensile --> InstallDeps
    InstallDeps --> FindTensilePackage
```

The Tensile setup process involves:

1. **System Dependencies**: `install.sh` installs Python 3, PyYAML, and virtualenv packages for the detected OS
2. **Python Virtualenv**: CMake creates an isolated Python environment to avoid conflicts
3. **Tensile Download**: The specific commit is cloned from GitHub via pip's git URL syntax
4. **Package Discovery**: CMake's `find_package(Tensile)` locates the installed Tensile module

**Sources:** [install.sh:117-145](), [CMakeLists.txt:176-208](), [CMakeLists.txt:45-48]()

### Architecture Target Configuration

```mermaid
graph TD
    subgraph "Target Selection"
        GPUTargets["GPU_TARGETS CMake variable<br/>User-specified or 'all'"]
        SupportedList["SUPPORTED_TARGETS<br/>Per-ROCm version lists"]
        CheckTargets["rocm_check_target_ids()<br/>Validate compiler support"]
    end
    
    subgraph "Target List Expansion"
        TargetList["target_list result<br/>Validated gfx architectures"]
        ReplaceGfx90a["list_replace gfx90a<br/>→ gfx90a:xnack+ gfx90a:xnack-"]
        TensileArch["Tensile_ARCHITECTURE<br/>Final target list"]
    end
    
    subgraph "Example Target Lists"
        ROCM65["ROCm 6.5:<br/>gfx900, gfx906:xnack-,<br/>gfx942, gfx1200, etc."]
        ROCM63["ROCm 6.3:<br/>gfx900, gfx906:xnack-,<br/>gfx90a, gfx942, etc."]
    end
    
    GPUTargets --> CheckTargets
    SupportedList --> CheckTargets
    CheckTargets --> TargetList
    TargetList --> ReplaceGfx90a
    ReplaceGfx90a --> TensileArch
    
    ROCM65 -.-> SupportedList
    ROCM63 -.-> SupportedList
```

GPU target architectures are configured through:

| CMake Variable | Description |
|----------------|-------------|
| `GPU_TARGETS` | User-specified list of gfx targets (e.g., `gfx906;gfx942`) |
| `Tensile_ARCHITECTURE` | Expanded list passed to Tensile, includes xnack variants |
| `SUPPORTED_TARGETS` | Per-ROCm version defaults based on `ROCM_PLATFORM_VERSION` |

The build system automatically expands certain targets (e.g., `gfx90a` becomes `gfx90a:xnack+;gfx90a:xnack-`) to generate kernels for all memory model variants.

**Sources:** [CMakeLists.txt:82-146](), [CMakeLists.txt:178-180]()

## YAML Logic Files and Kernel Configuration

### YAML File Structure

Tensile YAML files define the kernels to generate for specific problem types. They are organized hierarchically:

```
library/src/blas3/Tensile/Logic/
└── asm_full/
    ├── aquavanjaram942X/          # gfx942 with xnack variants
    │   ├── aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml
    │   ├── aquavanjaram942_Cijk_Alik_Bljk_BBS_BH.yaml
    │   └── ...
    └── aquavanjaram942/           # gfx942 without xnack variants
        ├── aquavanjaram942_Cijk_Ailk_Bjlk_B8F8B8S_BH.yaml
        └── ...
```

The directory structure separates kernels by architecture family and memory model variants.

**Sources:** [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:1-60]()

### Problem Type Definition

Each YAML file begins with a problem type specification:

```yaml
- AllowNoFreeDims: false
  AssignedDerivedParameters: true
  Batched: true
  ComplexConjugateA: false
  ComplexConjugateB: false
  DataType: 4                      # Half precision
  DestDataType: 4
  HighPrecisionAccumulate: true
  IndexAssignmentsA: [3, 0, 2]     # K, M, Batch
  IndexAssignmentsB: [3, 1, 2]     # K, N, Batch
  IndicesFree: [0, 1]              # M, N
  IndicesSummation: [3]            # K
  OperationType: GEMM
  TransposeA: true
  TransposeB: false
```

This defines a batched GEMM with transposed A matrix, operating on FP16 data with FP32 accumulation.

**Sources:** [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:5-59]()

### Solution Configurations

```mermaid
graph TB
    subgraph "YAML Solution Entry"
        ProblemType["ProblemType definition<br/>Data types, transposes"]
        SolutionParams["Solution parameters:<br/>MacroTile, DepthU, etc."]
        MatrixInst["MatrixInstruction<br/>[32, 32, 8, 1]"]
    end
    
    subgraph "Key Parameters"
        MacroTile["MacroTile0/1<br/>256x256 work-group tile"]
        ThreadTile["ThreadTile<br/>Per-thread work"]
        DepthU["DepthU: 32<br/>Unroll depth"]
        VectorWidth["VectorWidth: 2<br/>Store width"]
    end
    
    subgraph "Architecture Specifics"
        ISA["ISA: [9, 4, 2]<br/>gfx942"]
        MFMABF16["MFMA_BF16_1K: false<br/>Matrix instruction type"]
        GlobalLoad["GlobalLoadVectorWidth: 8<br/>Load coalescing"]
    end
    
    subgraph "Performance Tuning"
        Prefetch["PrefetchGlobalRead: 2<br/>PrefetchLocalRead: 5"]
        StaggerU["StaggerU: 32<br/>Loop scheduling"]
        NonTemporal["NonTemporalC: 2<br/>NonTemporalD: 3"]
    end
    
    ProblemType --> SolutionParams
    SolutionParams --> MatrixInst
    
    MatrixInst --> MacroTile
    MatrixInst --> ThreadTile
    MatrixInst --> DepthU
    MatrixInst --> VectorWidth
    
    MatrixInst --> ISA
    MatrixInst --> MFMABF16
    MatrixInst --> GlobalLoad
    
    MatrixInst --> Prefetch
    MatrixInst --> StaggerU
    MatrixInst --> NonTemporal
```

Each solution contains hundreds of parameters controlling:

| Parameter Category | Examples |
|-------------------|----------|
| **Tiling** | `MacroTile0: 256`, `ThreadTile: [2, 256]`, `WorkGroup: [128, 2, 1]` |
| **Memory Access** | `GlobalLoadVectorWidthA: 8`, `LocalReadVectorWidth: 8` |
| **Loop Structure** | `DepthU: 32`, `LoopUnroll: 32`, `LoopIters: 4` |
| **Matrix Instructions** | `MatrixInstruction: [32, 32, 8, 1]`, `MIWaveTile: [2, 8]` |
| **Prefetching** | `PrefetchGlobalRead: 2`, `PrefetchLocalRead: 5` |
| **Optimizations** | `NonTemporalC: 2`, `StaggerU: 32`, `VectorStore: -1` |

**Sources:** [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:60-336]()

### YAML File Naming Convention

The naming convention encodes problem characteristics:

```
aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml
│               │    │    │    │   │
│               │    │    │    │   └─ Batched + HighPrecisionAccumulate
│               │    │    │    └───── Half precision (H), Half precision (H), Single precision (S)
│               │    │    └────────── B layout: K,N (transposed)
│               │    └─────────────── A layout: K,M (transposed)
│               └──────────────────── Output layout: M,N,Batch
└──────────────────────────────────── Architecture: gfx942
```

This allows quick identification of which YAML file handles specific GEMM configurations.

**Sources:** [library/src/blas3/Tensile/Logic/asm_full/aquavanjaram942X/aquavanjaram942_Cijk_Alik_Bljk_HHS_BH.yaml:1]()

## Kernel Code Generation Process

### TensileCreateLibraryFiles Invocation

```mermaid
graph TB
    subgraph "CMake Configuration"
        TensileOptions["Build Tensile_Options list<br/>MERGE_FILES, SEPARATE_ARCHITECTURES, etc."]
        SetTensileVars["Set Tensile_* variables<br/>ARCHITECTURE, CODE_OBJECT_VERSION, etc."]
    end
    
    subgraph "TensileCreateLibraryFiles"
        YAMLPath["YAML logic path:<br/>src/blas3/Tensile/Logic/Tensile_LOGIC"]
        OutputPath["Output directory:<br/>PROJECT_BINARY_DIR/Tensile"]
        Parameters["Parameters:<br/>ARCHITECTURE<br/>CODE_OBJECT_VERSION<br/>COMPILER<br/>LIBRARY_FORMAT<br/>CPU_THREADS"]
    end
    
    subgraph "Tensile Processing"
        ParseYAML["Parse YAML files<br/>Load problem types and solutions"]
        GenerateKernels["Generate assembly kernels<br/>*.s source files"]
        CreateCodeObjects["Compile to code objects<br/>*.co files"]
        BuildLibrary["Build library metadata<br/>YAML/MessagePack index"]
    end
    
    subgraph "Build Targets"
        TensileLibTarget["TENSILE_LIBRARY_TARGET<br/>Custom target for kernel generation"]
        TensileHost["TensileHost library<br/>Runtime loader"]
    end
    
    TensileOptions --> SetTensileVars
    SetTensileVars --> YAMLPath
    SetTensileVars --> OutputPath
    SetTensileVars --> Parameters
    
    YAMLPath --> ParseYAML
    OutputPath --> ParseYAML
    Parameters --> ParseYAML
    
    ParseYAML --> GenerateKernels
    GenerateKernels --> CreateCodeObjects
    CreateCodeObjects --> BuildLibrary
    
    BuildLibrary --> TensileLibTarget
    TensileLibTarget --> TensileHost
```

The core CMake code that invokes Tensile:

```cmake
TensileCreateLibraryFiles(
  "${CMAKE_CURRENT_SOURCE_DIR}/blas3/Tensile/Logic/${Tensile_LOGIC}"
  "${PROJECT_BINARY_DIR}/Tensile"
  ARCHITECTURE        ${Tensile_ARCHITECTURE}
  CODE_OBJECT_VERSION ${Tensile_CODE_OBJECT_VERSION}
  COMPILER            ${Tensile_COMPILER}
  LIBRARY_FORMAT      ${Tensile_LIBRARY_FORMAT}
  CPU_THREADS         ${Tensile_CPU_THREADS}
  ${Tensile_Options}
)
```

Key CMake variables controlling generation:

| Variable | Purpose | Example |
|----------|---------|---------|
| `Tensile_ARCHITECTURE` | Target GPU architectures | `gfx900;gfx906;gfx942` |
| `Tensile_CODE_OBJECT_VERSION` | HIP code object version | `default` |
| `Tensile_LIBRARY_FORMAT` | Index format | `yaml` or `msgpack` |
| `Tensile_MERGE_FILES` | Combine solutions | Boolean |
| `Tensile_SEPARATE_ARCHITECTURES` | Per-arch libraries | Boolean |
| `Tensile_LAZY_LIBRARY_LOADING` | Deferred loading | Boolean |

**Sources:** [library/src/CMakeLists.txt:74-94](), [library/src/CMakeLists.txt:48-66]()

### Code Object Generation Pipeline

Tensile generates kernels through multiple stages:

1. **YAML Parsing**: Reads problem types and solution configurations
2. **Kernel Generation**: Produces GPU assembly (GCN ISA) source files (`.s`)
3. **Assembly**: Compiles assembly to machine code objects (`.co` files)
4. **Library Indexing**: Creates searchable index of solutions (YAML or MessagePack)

The generated code objects are architecture-specific and contain highly optimized matrix multiplication kernels using MFMA (Matrix Fused Multiply-Add) instructions.

**Sources:** [library/src/CMakeLists.txt:74-94]()

## Compilation and Library Creation

### Static vs. Dynamic Linking

```mermaid
graph LR
    subgraph "BUILD_SHARED_LIBS=ON"
        SharedBuild["Build TensileHost as static<br/>library/src/CMakeLists.txt:36-40"]
        LinkTensile["Link TensileHost into rocblas<br/>library/src/CMakeLists.txt:689"]
        OutputShared["librocblas.so<br/>librocblas-tensile.so optional"]
    end
    
    subgraph "BUILD_SHARED_LIBS=OFF"
        StaticBuild["Build TensileHost as static<br/>Get compile properties"]
        MergeArchives["merge_archives.py<br/>Combine rocblas + TensileHost"]
        OutputStatic["librocblas.a<br/>Single archive"]
    end
    
    subgraph "TensileHost Target"
        TensileHostLib["TensileHost library<br/>OUTPUT_NAME: rocblas-tensile"]
        TensileSrc["tensile_host.cpp<br/>Runtime solution loader"]
        TensileLibDep["Depends on TENSILE_LIBRARY_TARGET<br/>Kernel generation"]
    end
    
    SharedBuild --> TensileHostLib
    TensileHostLib --> TensileSrc
    TensileHostLib --> TensileLibDep
    TensileLibDep --> LinkTensile
    LinkTensile --> OutputShared
    
    StaticBuild --> TensileHostLib
    TensileHostLib --> MergeArchives
    MergeArchives --> OutputStatic
```

The build configuration determines how Tensile is integrated:

**Shared Library Build** (`BUILD_SHARED_LIBS=ON`):
- TensileHost is built as a static library
- Linked directly into `librocblas.so`
- Tensile data files installed alongside library

**Static Library Build** (`BUILD_SHARED_LIBS=OFF`):
- TensileHost built as static library
- Merged into `librocblas.a` using `merge_archives.py`
- Requires LLVM ObjectYAML library for YAML format

**Sources:** [library/src/CMakeLists.txt:33-122](), [library/src/CMakeLists.txt:786-804]()

### TensileHost and Library Dependencies

```cmake
set( Tensile_SRC
  tensile_host.cpp
)

# Create unique name for TensileHost compiled for rocBLAS
set_target_properties( TensileHost PROPERTIES OUTPUT_NAME rocblas-tensile CXX_EXTENSIONS NO )

# Tensile host depends on libs build target
add_dependencies( TensileHost TENSILE_LIBRARY_TARGET )

target_link_libraries( rocblas PRIVATE TensileHost )
```

The `TensileHost` target:
- Compiles `tensile_host.cpp`, which provides the runtime solution loader
- Depends on `TENSILE_LIBRARY_TARGET` to ensure kernels are generated first
- Is renamed to `rocblas-tensile` to avoid naming conflicts

**Sources:** [library/src/CMakeLists.txt:107-109](), [library/src/CMakeLists.txt:97-100]()

### Compile Definitions

```mermaid
graph TB
    subgraph "Tensile Feature Flags"
        BuildWithTensile["BUILD_WITH_TENSILE<br/>Enable Tensile backend"]
        SeparateArch["ROCBLAS_TENSILE_SEPARATE_ARCH<br/>0 or 1"]
        LazyLoad["ROCBLAS_TENSILE_LAZY_LOAD<br/>0 or 1"]
    end
    
    subgraph "Applied To"
        RocblasLib["rocblas library target<br/>library/src/CMakeLists.txt:736"]
        ClientTargets["Client executables<br/>rocblas-test, rocblas-bench"]
    end
    
    subgraph "Effects"
        ConditionalCompile["Conditional compilation<br/>#ifdef BUILD_WITH_TENSILE"]
        RuntimeBehavior["Runtime behavior<br/>Library loading strategy"]
    end
    
    BuildWithTensile --> RocblasLib
    SeparateArch --> RocblasLib
    LazyLoad --> RocblasLib
    
    BuildWithTensile --> ClientTargets
    SeparateArch --> ClientTargets
    LazyLoad --> ClientTargets
    
    RocblasLib --> ConditionalCompile
    RocblasLib --> RuntimeBehavior
```

Compile definitions control Tensile integration:

```cmake
if( BUILD_WITH_TENSILE )
    list(APPEND TENSILE_DEFINES BUILD_WITH_TENSILE)
    if( Tensile_SEPARATE_ARCHITECTURES )
        list(APPEND TENSILE_DEFINES ROCBLAS_TENSILE_SEPARATE_ARCH=1)
    else()
        list(APPEND TENSILE_DEFINES ROCBLAS_TENSILE_SEPARATE_ARCH=0)
    endif()
    if( Tensile_LAZY_LIBRARY_LOADING )
        list(APPEND TENSILE_DEFINES ROCBLAS_TENSILE_LAZY_LOAD=1)
    else()
        list(APPEND TENSILE_DEFINES ROCBLAS_TENSILE_LAZY_LOAD=0)
    endif()
endif()

target_compile_definitions( rocblas PRIVATE ${TENSILE_DEFINES} )
```

**Sources:** [CMakeLists.txt:220-232](), [library/src/CMakeLists.txt:736]()

## Generated Artifacts

### Directory Structure

After a successful build, the Tensile artifacts are organized as:

```
PROJECT_BINARY_DIR/Tensile/
├── library/                          # Tensile library files
│   ├── TensileLibrary.yaml           # Library index (YAML format)
│   ├── TensileLibrary.dat            # Library index (MessagePack format)
│   ├── TensileManifest.txt           # List of all files
│   └── <arch>/                       # Per-architecture subdirectories
│       ├── *.co                      # Code object files (kernels)
│       └── *.yaml                    # Solution metadata
└── build/
    └── *.s                           # Intermediate assembly source
```

The `library/` directory is installed to `<install_prefix>/lib/rocblas/` or `<install_prefix>/bin/rocblas/` (Windows).

**Sources:** [library/src/CMakeLists.txt:822-839]()

### Library Index Files

```mermaid
graph TB
    subgraph "Index Formats"
        YAMLIndex["TensileLibrary.yaml<br/>Human-readable index"]
        MsgPackIndex["TensileLibrary.dat<br/>Binary MessagePack index"]
        Manifest["TensileManifest.txt<br/>File listing"]
    end
    
    subgraph "Index Contents"
        ProblemTypes["Problem type definitions<br/>Data types, transposes"]
        SolutionList["Solution list per problem<br/>Ranked by performance"]
        CodeObjectRefs["Code object references<br/>*.co file paths"]
    end
    
    subgraph "Runtime Usage"
        TensileHostLoad["TensileHost loads index<br/>At initialization or lazy"]
        QuerySolution["Query for problem<br/>Match parameters"]
        LoadKernel["Load .co file<br/>On first use"]
    end
    
    YAMLIndex --> ProblemTypes
    MsgPackIndex --> ProblemTypes
    
    ProblemTypes --> SolutionList
    SolutionList --> CodeObjectRefs
    
    CodeObjectRefs --> TensileHostLoad
    TensileHostLoad --> QuerySolution
    QuerySolution --> LoadKernel
```

The library index enables runtime solution lookup:

**YAML Format** (`Tensile_LIBRARY_FORMAT=yaml`):
- Text-based, human-readable
- Requires LLVM ObjectYAML for parsing
- Larger file size but easier debugging

**MessagePack Format** (`Tensile_LIBRARY_FORMAT=msgpack`):
- Binary format, compact
- Header-only dependencies
- Faster loading, smaller size
- Preferred for production

**Sources:** [library/src/CMakeLists.txt:720-728](), [CMakeLists.txt:182]()

### Code Object Files

Code objects (`.co` files) contain compiled GPU kernels:

| File Type | Description |
|-----------|-------------|
| `*.co` | HIP code object with executable GPU kernels |
| Contents | Machine code for specific ISA (e.g., gfx942) |
| Format | ELF container with metadata and code sections |
| Loading | Loaded via `hipModuleLoad()` at runtime |

Each code object typically contains a single highly-optimized GEMM kernel variant. The combination of solution parameters in the YAML file determines the exact kernel implementation.

**Sources:** [library/src/CMakeLists.txt:822-839]()

### Installation Layout

```mermaid
graph TB
    subgraph "Build Artifacts"
        BuildTensile["PROJECT_BINARY_DIR/Tensile/<br/>library/"]
        BuildRocblas["PROJECT_BINARY_DIR/library/<br/>librocblas.so"]
    end
    
    subgraph "Installation Paths"
        InstallLib["CMAKE_INSTALL_LIBDIR/<br/>librocblas.so"]
        InstallTensileLinux["CMAKE_INSTALL_LIBDIR/rocblas/<br/>library/"]
        InstallTensileWin["bin/rocblas/<br/>library/"]
    end
    
    subgraph "Runtime Discovery"
        EnvVar["ROCBLAS_TENSILE_LIBPATH<br/>Environment variable override"]
        DefaultPath["Default: <libdir>/rocblas/library/<br/>Windows: <bin>/rocblas/library/"]
    end
    
    BuildTensile --> InstallTensileLinux
    BuildTensile --> InstallTensileWin
    BuildRocblas --> InstallLib
    
    InstallTensileLinux --> DefaultPath
    InstallTensileWin --> DefaultPath
    EnvVar --> DefaultPath
```

Installation paths vary by platform:

**Linux/Unix**:
```
<prefix>/lib/
  └── librocblas.so
<prefix>/lib/rocblas/
  └── library/
      ├── TensileLibrary.yaml
      └── *.co
```

**Windows**:
```
<prefix>/bin/
  └── rocblas.dll
<prefix>/bin/rocblas/
  └── library/
      ├── TensileLibrary.yaml
      └── *.co
```

The environment variable `ROCBLAS_TENSILE_LIBPATH` can override the default search path.

**Sources:** [library/src/CMakeLists.txt:822-839](), [CMakeLists.txt:148-154]()

### Integration with rocBLAS Source

The `tensile_host.cpp` file bridges rocBLAS to generated Tensile kernels:

| Source File | Purpose |
|-------------|---------|
| `library/src/tensile_host.cpp` | TensileHost implementation, solution queries |
| `library/src/blas3/Tensile/gemm_templates.cpp` | GEMM template instantiations |
| `library/src/blas3/rocblas_gemm.cpp` | GEMM API implementations calling Tensile |
| `library/src/blas_ex/rocblas_gemm_ex.cpp` | Extended GEMM APIs using Tensile |

These source files are compiled with the `BUILD_WITH_TENSILE` definition and link against TensileHost.

**Sources:** [library/src/CMakeLists.txt:107-120](), [library/src/CMakeLists.txt:117-120]()

---

# Page: Version Management and Packaging

# Version Management and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bump_develop_version.sh](bump_develop_version.sh)
- [bump_release-staging_version.sh](bump_release-staging_version.sh)
- [clients/CMakeLists.txt](clients/CMakeLists.txt)
- [clients/benchmarks/CMakeLists.txt](clients/benchmarks/CMakeLists.txt)
- [clients/cmake/FindROCmSMI.cmake](clients/cmake/FindROCmSMI.cmake)
- [clients/gtest/CMakeLists.txt](clients/gtest/CMakeLists.txt)
- [clients/samples/CMakeLists.txt](clients/samples/CMakeLists.txt)
- [install.sh](install.sh)
- [library/CMakeLists.txt](library/CMakeLists.txt)
- [library/src/CMakeLists.txt](library/src/CMakeLists.txt)
- [tensile_tag.txt](tensile_tag.txt)

</details>



## Purpose and Scope

This document describes how rocBLAS manages library versions, tracks dependencies, and creates distribution packages. It covers version string management, SOVERSION handling for ABI compatibility, Tensile version pinning, and the packaging workflow that generates DEB, RPM, and ZIP packages for distribution across multiple Linux platforms.

For information about the overall build system configuration, see [CMake Configuration](#8.1). For details on Tensile integration, see [Tensile Integration and Code Generation](#8.2).

## Version Components

rocBLAS tracks multiple version identifiers to ensure proper library compatibility and dependency management:

### rocBLAS Library Version

The main rocBLAS version is defined in [CMakeLists.txt:75]():

```cmake
set ( VERSION_STRING "5.1.0" )
rocm_setup_version( VERSION ${VERSION_STRING} )
```

The `rocm_setup_version()` function from `rocm-cmake` parses this version and sets CMake variables including `${PROJECT_VERSION}`, `${PROJECT_VERSION_MAJOR}`, `${PROJECT_VERSION_MINOR}`, and `${PROJECT_VERSION_PATCH}`. This version appears in:
- Package names: `rocblas-5.1.0-*.deb`, `rocblas-5.1.0-*.rpm`
- Generated version header: `rocblas-version.h`
- Library filename metadata

The version is also used to generate [library/include/internal/rocblas-version.h.in:227-228]() which gets configured at build time.

**Sources:** [CMakeLists.txt:75-76](), [library/include/internal/rocblas-version.h.in]()

### SOVERSION for ABI Compatibility

The shared object version tracks ABI compatibility independently from the release version:

```cmake
set( rocblas_SOVERSION 5.1 )
rocm_set_soversion( ${lib_target_} ${rocblas_SOVERSION} )
```

This creates library files like `librocblas.so.5.1`, allowing multiple minor versions to coexist and enabling applications to link against a specific ABI version. The SOVERSION should be incremented when breaking ABI changes are introduced.

**Sources:** [library/CMakeLists.txt:162](), [library/CMakeLists.txt:149]()

### Tensile Version Management

Tensile, the GEMM kernel generator, is tracked using two mechanisms:

1. **Tensile Version String** in [CMakeLists.txt:182]():
   ```cmake
   set( TENSILE_VERSION 4.44.0 CACHE STRING "The version of Tensile to be used")
   ```

2. **Exact Git Commit Hash** in [tensile_tag.txt:1]():
   ```
   f86b000fb88bb144fc568d91aeb9b70ea3059125
   ```

The build system reads the commit hash and clones the exact Tensile version:

```cmake
file (STRINGS "tensile_tag.txt" read_tensile_tag)
set( tensile_tag ${read_tensile_tag} CACHE STRING "Tensile tag to download" )
virtualenv_install("git+https://github.com/${tensile_fork}/Tensile.git@${tensile_tag}")
```

This ensures reproducible builds by pinning to a specific tested Tensile version rather than relying on semantic versioning which might introduce unexpected behavior changes.

**Sources:** [CMakeLists.txt:182](), [CMakeLists.txt:199-202](), [tensile_tag.txt:1]()

### Dependency Version Requirements

rocBLAS declares minimum version requirements for runtime dependencies:

- **HIP Runtime**: Minimum version 4.5.0 ([CMakeLists.txt:326-327]())
- **hipBLASLt**: Version 1.0.0 for optional GEMM backend ([CMakeLists.txt:150]())

These dependencies are encoded into package metadata:

```cmake
rocm_package_add_dependencies(SHARED_DEPENDS "${DEPENDS_HIP_RUNTIME} >= ${HIP_RUNTIME_MINIMUM}")
rocm_package_add_dependencies(DEPENDS "hipblaslt >= ${HIPBLASLT_VERSION}")
```

**Sources:** [CMakeLists.txt:148-150](), [CMakeLists.txt:326-330](), [CMakeLists.txt:236]()

## Version Information Flow

```mermaid
graph TB
    subgraph "Version Sources"
        VERSION_STRING["VERSION_STRING<br/>CMakeLists.txt:75<br/>5.1.0"]
        SOVERSION["rocblas_SOVERSION<br/>library/CMakeLists.txt:162<br/>5.1"]
        TENSILE_VERSION["TENSILE_VERSION<br/>CMakeLists.txt:182<br/>4.44.0"]
        TENSILE_TAG["tensile_tag.txt<br/>Git commit hash"]
        HIPBLASLT_VERSION["HIPBLASLT_VERSION<br/>CMakeLists.txt:150<br/>1.0.0"]
    end
    
    subgraph "Version Processing"
        ROCM_SETUP["rocm_setup_version()"]
        CONFIGURE_FILE["configure_file()"]
        ROCM_SET_SOVERSION["rocm_set_soversion()"]
        TENSILE_INSTALL["virtualenv_install()"]
    end
    
    subgraph "Generated Artifacts"
        VERSION_HEADER["rocblas-version.h<br/>PROJECT_BINARY_DIR/include"]
        LIBRARY_FILES["librocblas.so<br/>librocblas.so.5.1<br/>librocblas.so.5.1.0"]
        TENSILE_LIB["Tensile kernels<br/>PROJECT_BINARY_DIR/Tensile"]
        PACKAGE_META["Package metadata<br/>DEB/RPM dependencies"]
    end
    
    VERSION_STRING --> ROCM_SETUP
    VERSION_STRING --> CONFIGURE_FILE
    ROCM_SETUP --> VERSION_HEADER
    CONFIGURE_FILE --> VERSION_HEADER
    
    SOVERSION --> ROCM_SET_SOVERSION
    ROCM_SET_SOVERSION --> LIBRARY_FILES
    
    TENSILE_VERSION --> TENSILE_INSTALL
    TENSILE_TAG --> TENSILE_INSTALL
    TENSILE_INSTALL --> TENSILE_LIB
    
    HIPBLASLT_VERSION --> PACKAGE_META
    VERSION_STRING --> PACKAGE_META
```

**Sources:** [CMakeLists.txt:60-76](), [library/CMakeLists.txt:149-162](), [CMakeLists.txt:182-207](), [library/include/internal/rocblas-version.h.in]()

## Version Bumping Scripts

rocBLAS provides shell scripts to systematically update all version references across the repository:

### Development Branch Version Bumping

The script [bump_develop_version.sh]() updates versions for the `develop` branch:

| Component | Script Updates |
|-----------|----------------|
| Tensile Version | `TENSILE_VERSION` in [CMakeLists.txt:182]() |
| Tensile Commit | Git hash in [tensile_tag.txt:1]() |
| rocBLAS Version | `VERSION_STRING` in [CMakeLists.txt:75]() |
| SOVERSION | `rocblas_SOVERSION` in [library/CMakeLists.txt:162]() |
| hipBLASLt Version | `HIPBLASLT_VERSION` in [CMakeLists.txt:150]() |

Example update pattern from [bump_develop_version.sh:5-28]():
```bash
OLD_TENSILE_VERSION="TENSILE_VERSION 4.44.0"
NEW_TENSILE_VERSION="TENSILE_VERSION 4.44.0"

OLD_TENSILE_HASH="7126604cd7ff65bd9eb7d458830e67fb15d78cac"
NEW_TENSILE_HASH="32c3cadb0ed68e3471ab48810a20e3282d30c279"

OLD_ROCBLAS_VERSION="5.0.0"
NEW_ROCBLAS_VERSION="5.1.0"

OLD_SO_VERSION="rocblas_SOVERSION 5.0"
NEW_SO_VERSION="rocblas_SOVERSION 5.1"

sed -i "s/${OLD_TENSILE_VERSION}/${NEW_TENSILE_VERSION}/g" CMakeLists.txt
sed -i "s/${OLD_TENSILE_HASH}/${NEW_TENSILE_HASH}/g" tensile_tag.txt
sed -i "s/${OLD_ROCBLAS_VERSION}/${NEW_ROCBLAS_VERSION}/g" CMakeLists.txt
sed -i "s/${OLD_SO_VERSION}/${NEW_SO_VERSION}/g" library/CMakeLists.txt
```

### Release Staging Branch Version Bumping

A separate script [bump_release-staging_version.sh]() handles version updates for the `release-staging` branch, updating only Tensile-related versions:

```bash
OLD_TENSILE_VERSION="TENSILE_VERSION 4.40.0"
NEW_TENSILE_VERSION="TENSILE_VERSION 4.41.0"

OLD_TENSILE_HASH="d2813593f97e892303c8870a3efb301d48ba52f3"
NEW_TENSILE_HASH="dbc2062dced66e0591d76e0a1588a4c70"
```

This more conservative approach allows stabilization of Tensile without changing the main rocBLAS version.

**Sources:** [bump_develop_version.sh:1-29](), [bump_release-staging_version.sh:1-14]()

## Package Generation Workflow

```mermaid
graph TB
    subgraph "Build Artifacts"
        ROCBLAS_LIB["librocblas.so<br/>Main library"]
        TENSILE_LIB["librocblas-tensile.so<br/>Tensile backend"]
        TENSILE_DATA["Tensile/library/<br/>YAML/DAT kernel data"]
        HEADERS["include/rocblas/*.h<br/>Public headers"]
        TEST_BINS["rocblas-test<br/>rocblas-bench<br/>Test executables"]
    end
    
    subgraph "Package Components Setup"
        MAIN_COMP["CMAKE_INSTALL_DEFAULT_COMPONENT_NAME<br/>Main runtime component"]
        DEVEL_COMP["devel component<br/>Headers and static libs"]
        CLIENTS_COMP["clients-common component<br/>YAML test configs"]
        TESTS_COMP["tests component<br/>Test executables"]
        BENCH_COMP["benchmarks component<br/>Benchmark executables"]
    end
    
    subgraph "CPack Configuration"
        CPACK_VARS["CPACK variables:<br/>CPACK_GENERATOR<br/>CPACK_PACKAGE_INSTALL_DIRECTORY<br/>CPACK_PACKAGING_INSTALL_PREFIX"]
        ROCM_CREATE["rocm_create_package()<br/>NAME: rocblas<br/>DESCRIPTION<br/>MAINTAINER"]
        PLATFORM_DEPS["Platform-specific deps:<br/>hip-runtime-amd<br/>libgomp/libomp-dev<br/>libgfortran"]
    end
    
    subgraph "Generated Packages"
        DEB["rocblas_5.1.0-*.deb<br/>rocblas-dev_5.1.0-*.deb<br/>rocblas-tests_5.1.0-*.deb"]
        RPM["rocblas-5.1.0-*.rpm<br/>rocblas-devel-5.1.0-*.rpm<br/>rocblas-tests-5.1.0-*.rpm"]
        ZIP["rocblas-5.1.0-*.zip<br/>Windows builds"]
    end
    
    ROCBLAS_LIB --> MAIN_COMP
    TENSILE_LIB --> MAIN_COMP
    TENSILE_DATA --> MAIN_COMP
    HEADERS --> DEVEL_COMP
    TEST_BINS --> TESTS_COMP
    
    MAIN_COMP --> CPACK_VARS
    DEVEL_COMP --> CPACK_VARS
    CLIENTS_COMP --> CPACK_VARS
    TESTS_COMP --> CPACK_VARS
    BENCH_COMP --> CPACK_VARS
    
    CPACK_VARS --> ROCM_CREATE
    PLATFORM_DEPS --> ROCM_CREATE
    
    ROCM_CREATE --> DEB
    ROCM_CREATE --> RPM
    ROCM_CREATE --> ZIP
```

**Sources:** [CMakeLists.txt:309-371](), [CMakeLists.txt:239-298](), [library/src/CMakeLists.txt:816-840]()

### Package Component Structure

rocBLAS uses CMake component-based packaging to split functionality across multiple packages:

| Component | Contents | Package Name |
|-----------|----------|--------------|
| `<default>` | Runtime libraries (`librocblas.so`, Tensile data) | `rocblas` (main package) |
| `devel` | Headers, CMake configs, static libraries | `rocblas-dev` (DEB) / `rocblas-devel` (RPM) |
| `clients-common` | YAML test configs, `rocblas_gentest.py` | `rocblas-clients-common` |
| `tests` | `rocblas-test`, test data files | `rocblas-tests` |
| `benchmarks` | `rocblas-bench`, `rocblas-gemm-tune` | `rocblas-benchmarks` |
| `samples` | Example source code | `rocblas-samples` |

Components are set up using `rocm_package_setup_component()` and `rocm_package_setup_client_component()`:

```cmake
rocm_package_setup_component(clients)
rocm_package_setup_client_component(clients-common)
rocm_package_setup_client_component(
  tests
  DEPENDS
    COMPONENT clients-common
    DEB "${OPENMP_DEB}"
    RPM "${OPENMP_RPM}"
)
```

**Sources:** [CMakeLists.txt:262-298](), [clients/gtest/CMakeLists.txt:199-216](), [clients/benchmarks/CMakeLists.txt:109-112]()

### CPack Configuration

The main package is created using `rocm_create_package()` from `rocm-cmake`:

```cmake
rocm_create_package(
    NAME ${package_name}
    DESCRIPTION "rocBLAS is the AMD library for BLAS in ROCm"
    MAINTAINER "rocBLAS Maintainer <rocblas-maintainer@amd.com>"
    LDCONFIG
    LDCONFIG_DIR ${ROCBLAS_CONFIG_DIR}
)
```

Key CPack variables configured:
- **CPACK_GENERATOR**: Set to `"DEB"`, `"RPM"`, or `"ZIP"` based on platform ([CMakeLists.txt:311-312]())
- **CPACK_PACKAGING_INSTALL_PREFIX**: Defaults to `/opt/rocm` on Linux ([CMakeLists.txt:346-348]())
- **CPACK_RESOURCE_FILE_LICENSE**: Points to `LICENSE.md` ([CMakeLists.txt:333]())
- **CPACK_RPM_PACKAGE_LICENSE**: Set to `"MIT and BSD"` ([CMakeLists.txt:334]())

Platform-specific packaging for Windows uses different paths:
```cmake
SET( CMAKE_INSTALL_PREFIX "C:/hipSDK" CACHE PATH "Install path" FORCE )
SET( CPACK_GENERATOR "ZIP" )
```

**Sources:** [CMakeLists.txt:309-371](), [CMakeLists.txt:336-349]()

### Package Dependencies

Dependencies are declared using `rocm_package_add_dependencies()` and platform-specific variants:

```cmake
# HIP runtime dependency
rocm_package_add_dependencies(SHARED_DEPENDS "${DEPENDS_HIP_RUNTIME} >= ${HIP_RUNTIME_MINIMUM}")

# hipBLASLt dependency (optional)
rocm_package_add_dependencies(DEPENDS "hipblaslt >= ${HIPBLASLT_VERSION}")

# Static library dependencies
rocm_package_add_deb_dependencies(STATIC_DEPENDS "hip-static-dev >= ${HIP_RUNTIME_MINIMUM}")
rocm_package_add_rpm_dependencies(STATIC_DEPENDS "hip-static-devel >= ${HIP_RUNTIME_MINIMUM}")
```

Client packages have additional dependencies for testing and benchmarking:
```cmake
rocm_package_add_rpm_dependencies(COMPONENT tests DEPENDS "${GFORTRAN_RPM}")
rocm_package_add_deb_dependencies(COMPONENT tests DEPENDS "${GFORTRAN_DEB}")
```

The dependency package names vary by distribution:

| Distribution | OpenMP Package | Fortran Package |
|--------------|----------------|-----------------|
| Ubuntu >= 20.04 | `libomp-dev` | `libgfortran5` |
| Ubuntu < 20.04 | `libomp-dev` | `libgfortran4` |
| CentOS/RHEL 7 | `libgomp` | `libgfortran4` |
| CentOS/RHEL >= 8 | `libgomp` | `libgfortran` |
| SLES | `libgomp1` | `gcc-fortran` |

**Sources:** [CMakeLists.txt:318-331](), [CMakeLists.txt:236-237](), [CMakeLists.txt:246-297]()

## Installation Layout

```mermaid
graph TB
    subgraph "Installation Root: /opt/rocm"
        INCLUDE["include/rocblas/<br/>Public headers"]
        LIB["lib/<br/>Shared libraries"]
        LIB64["lib64/<br/>Alias to lib on some systems"]
        BIN["bin/<br/>Test executables and scripts"]
        ROCBLAS_DIR["lib/rocblas/<br/>Tensile kernel data"]
    end
    
    subgraph "Headers: include/rocblas/"
        MAIN_H["rocblas.h<br/>Main API header"]
        INTERNAL["internal/<br/>rocblas-types.h<br/>rocblas-functions.h<br/>rocblas-version.h"]
        FORTRAN["rocblas_module.f90<br/>Fortran module"]
    end
    
    subgraph "Libraries: lib/"
        SO["librocblas.so<br/>Symbolic link"]
        SO_MAJOR["librocblas.so.5<br/>Major version link"]
        SO_FULL["librocblas.so.5.1.0<br/>Full version"]
        STATIC["librocblas.a<br/>Static library (devel)"]
        CMAKE_CONFIG["cmake/rocblas/<br/>rocblasConfig.cmake<br/>rocblasTargets.cmake"]
    end
    
    subgraph "Tensile Data: lib/rocblas/"
        LIBRARY_DIR["library/<br/>Kernel libraries"]
        YAML_LOGIC["*.yaml<br/>Logic files"]
        CO_FILES["*.co<br/>Code object files"]
        DAT_FILES["*.dat<br/>Serialized data"]
    end
    
    subgraph "Executables: bin/"
        TEST["rocblas-test<br/>Test suite"]
        BENCH["rocblas-bench<br/>Benchmark tool"]
        GEMM_TUNE["rocblas-gemm-tune<br/>Tuning utility"]
        GENTEST["rocblas_gentest.py<br/>Test generator"]
        RTEST["rocblas_rtest.py<br/>Test runner"]
    end
    
    INCLUDE --> MAIN_H
    INCLUDE --> INTERNAL
    INCLUDE --> FORTRAN
    
    LIB --> SO
    LIB --> SO_MAJOR
    LIB --> SO_FULL
    LIB --> STATIC
    LIB --> CMAKE_CONFIG
    
    ROCBLAS_DIR --> LIBRARY_DIR
    LIBRARY_DIR --> YAML_LOGIC
    LIBRARY_DIR --> CO_FILES
    LIBRARY_DIR --> DAT_FILES
    
    BIN --> TEST
    BIN --> BENCH
    BIN --> GEMM_TUNE
    BIN --> GENTEST
    BIN --> RTEST
```

**Sources:** [library/src/CMakeLists.txt:816-853](), [library/CMakeLists.txt:253-289](), [clients/gtest/CMakeLists.txt:199-216](), [clients/benchmarks/CMakeLists.txt:109-112]()

### Runtime Library Installation

The main library files are installed using `rocm_install_targets()`:

```cmake
rocm_install_targets(
  TARGETS ${package_targets}
  INCLUDE
    ${CMAKE_BINARY_DIR}/${CMAKE_INSTALL_INCLUDEDIR}
)
```

This installs:
- `librocblas.so.5.1.0` with SOVERSION symbolic links
- Public headers to `include/rocblas/`
- CMake configuration files to `lib/cmake/rocblas/`

**Sources:** [library/src/CMakeLists.txt:816-820]()

### Tensile Library Installation

Tensile-generated kernel libraries are installed to a separate subdirectory:

```cmake
set( ROCBLAS_TENSILE_LIBRARY_DIR "\${CPACK_PACKAGING_INSTALL_PREFIX}${CMAKE_INSTALL_LIBDIR}/rocblas" )
rocm_install(
  DIRECTORY ${CMAKE_BINARY_DIR}/Tensile/library
  DESTINATION ${ROCBLAS_TENSILE_LIBRARY_DIR}
  COMPONENT ${TENSILE_DATA_COMPONENT_NAME}
)
```

The `library/` directory contains:
- YAML or MessagePack serialized logic files describing problem-to-solution mappings
- Code object files (`.co`) with compiled GPU kernels for each architecture
- Metadata files (`.dat`) for optimized solution selection

For Windows builds, the path is adjusted to `bin/rocblas` instead of `lib/rocblas` ([library/src/CMakeLists.txt:823-826]()).

**Sources:** [library/src/CMakeLists.txt:822-840]()

### Client and Test Installation

Test executables and supporting files are installed to the `bin/` directory:

```cmake
rocm_install(TARGETS rocblas-test COMPONENT tests)
rocm_install(FILES ${ROCBLAS_TEST_DATA} DESTINATION "${CMAKE_INSTALL_BINDIR}" COMPONENT tests)
rocm_install(PROGRAMS ${ROCBLAS_CLIENTS_RTEST} DESTINATION "${CMAKE_INSTALL_BINDIR}" COMPONENT tests)
```

This includes:
- `rocblas-test` executable
- `rocblas_gtest.data` binary test parameters
- `rocblas_rtest.py` test runner script
- YAML configuration files (`rocblas_smoke.yaml`, `rocblas_extras.yaml`)

**Sources:** [clients/gtest/CMakeLists.txt:199-216](), [clients/benchmarks/CMakeLists.txt:109-112](), [clients/CMakeLists.txt:246-263]()

## Package Installation Process

The [install.sh]() script provides a high-level interface for building and installing rocBLAS packages:

```bash
./install.sh --install              # Build and install via package manager
./install.sh --clients --install    # Include test clients
```

### Installation by Package Manager

After building, packages are installed using the appropriate package manager ([install.sh:550-569]()):

```bash
case "${ID}" in
  ubuntu)
    elevate_if_not_root dpkg -i rocblas[_\-]*.deb
  ;;
  centos|rhel)
    elevate_if_not_root yum -y localinstall rocblas-*.rpm
  ;;
  fedora)
    elevate_if_not_root dnf install rocblas-*.rpm
  ;;
  sles|opensuse-leap)
    elevate_if_not_root zypper -n --no-gpg-checks install rocblas-*.rpm
  ;;
esac
```

### ldconfig Configuration

For Linux systems, the package includes ldconfig configuration to register the library location:

```cmake
rocm_create_package(
    NAME ${package_name}
    LDCONFIG
    LDCONFIG_DIR ${ROCBLAS_CONFIG_DIR}
)
```

This creates a configuration file in `/etc/ld.so.conf.d/` pointing to `/opt/rocm/lib`, allowing the dynamic linker to find `librocblas.so` without requiring `LD_LIBRARY_PATH` environment variables.

**Sources:** [CMakeLists.txt:363-371](), [install.sh:550-569]()

### Package Uninstallation

Packages can be cleanly removed using standard package management tools:

```bash
# Debian/Ubuntu
sudo apt-get remove rocblas rocblas-dev rocblas-tests

# RHEL/CentOS/Fedora
sudo yum remove rocblas rocblas-devel rocblas-tests

# SLES/OpenSUSE
sudo zypper remove rocblas rocblas-devel rocblas-tests
```

Component-based packaging allows selective installation and removal of runtime libraries, development files, and test utilities independently.

**Sources:** [CMakeLists.txt:262-298]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/benchmarks/client.cpp](clients/benchmarks/client.cpp)
- [clients/cmake/client-build-options.cmake](clients/cmake/client-build-options.cmake)
- [clients/common/gtest_helpers.cpp](clients/common/gtest_helpers.cpp)
- [clients/common/rocblas_arguments.cpp](clients/common/rocblas_arguments.cpp)
- [clients/common/rocblas_gentest.py](clients/common/rocblas_gentest.py)
- [clients/common/rocblas_parse_data.cpp](clients/common/rocblas_parse_data.cpp)
- [clients/gtest/blas1_gtest.yaml](clients/gtest/blas1_gtest.yaml)
- [clients/gtest/get_solutions_gtest.yaml](clients/gtest/get_solutions_gtest.yaml)
- [clients/gtest/multiheaded_gtest.cpp](clients/gtest/multiheaded_gtest.cpp)
- [clients/gtest/rocblas_gtest.yaml](clients/gtest/rocblas_gtest.yaml)
- [clients/gtest/rocblas_gtest_main.cpp](clients/gtest/rocblas_gtest_main.cpp)
- [clients/gtest/rocblas_test.cpp](clients/gtest/rocblas_test.cpp)
- [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp)
- [clients/include/cblas_interface.hpp](clients/include/cblas_interface.hpp)
- [clients/include/flops.hpp](clients/include/flops.hpp)
- [clients/include/gtest_helpers.hpp](clients/include/gtest_helpers.hpp)
- [clients/include/rocblas.hpp](clients/include/rocblas.hpp)
- [clients/include/rocblas_arguments.hpp](clients/include/rocblas_arguments.hpp)
- [clients/include/rocblas_common.yaml](clients/include/rocblas_common.yaml)
- [clients/include/rocblas_data.hpp](clients/include/rocblas_data.hpp)
- [clients/include/rocblas_template.yaml](clients/include/rocblas_template.yaml)
- [clients/include/rocblas_test.hpp](clients/include/rocblas_test.hpp)
- [clients/include/testing_ostream_threadsafety.hpp](clients/include/testing_ostream_threadsafety.hpp)
- [clients/include/type_dispatch.hpp](clients/include/type_dispatch.hpp)
- [library/src/blas_ex/rocblas_gemm_ex_kernels.cpp](library/src/blas_ex/rocblas_gemm_ex_kernels.cpp)
- [library/src/hipblaslt_host.cpp](library/src/hipblaslt_host.cpp)
- [library/src/include/definitions.hpp](library/src/include/definitions.hpp)
- [library/src/include/hipblaslt_host.hpp](library/src/include/hipblaslt_host.hpp)
- [library/src/include/rocblas_ostream.hpp](library/src/include/rocblas_ostream.hpp)
- [library/src/include/tuple_helper.hpp](library/src/include/tuple_helper.hpp)
- [library/src/rocblas_ostream.cpp](library/src/rocblas_ostream.cpp)

</details>



The rocBLAS testing framework provides comprehensive infrastructure for validating the correctness and performance of all BLAS operations across multiple data types, problem sizes, and hardware configurations. The framework consists of four major subsystems: YAML-based test configuration, Google Test integration for unit testing, CBLAS reference validation, and performance benchmarking tools.

## Overview

The testing framework is built on Google Test and uses a data-driven approach where test cases are defined declaratively in YAML files, converted to binary test data, and executed through parameterized test instantiation. This architecture enables systematic testing across the large parameter space of BLAS operations.

**High-level Testing Architecture**

```mermaid
flowchart TB
    subgraph "Test Definition Layer"
        YAML["YAML Test Files<br/>blas1_gtest.yaml<br/>blas2_gtest.yaml<br/>blas3_gtest.yaml"]
        CommonYAML["rocblas_common.yaml<br/>Data Types<br/>Argument Definitions"]
        GenTest["rocblas_gentest.py<br/>Python Generator"]
    end
    
    subgraph "Test Data Layer"
        BinaryData["Binary Test Data<br/>rocblas_gtest.data"]
        Arguments["Arguments Structure<br/>C-compatible Layout"]
    end
    
    subgraph "Test Execution Layer"
        GTestMain["rocblas_gtest_main.cpp<br/>Initialization<br/>Signal Handling"]
        TestData["RocBLAS_TestData<br/>Test Stream Iterator"]
        TypeDispatch["Type Dispatch<br/>rocblas_simple_dispatch<br/>rocblas_gemm_dispatch"]
    end
    
    subgraph "Test Implementation Layer"
        TestingFunctions["testing_*.hpp<br/>testing_gemm&lt;T&gt;<br/>testing_scal&lt;T&gt;"]
        CBLASRef["CBLAS Reference<br/>cblas_interface.hpp<br/>ref_gemm, ref_scal"]
        Validation["Result Validation<br/>unit_check_general<br/>norm_check_general"]
    end
    
    subgraph "Benchmarking Layer"
        BenchClient["client.cpp<br/>rocblas-bench"]
        PerfMetrics["flops.hpp<br/>GFLOP Calculations"]
        Timing["get_time_us_sync<br/>Microsecond Timer"]
    end
    
    YAML --> GenTest
    CommonYAML --> GenTest
    GenTest --> BinaryData
    BinaryData --> Arguments
    
    Arguments --> GTestMain
    GTestMain --> TestData
    TestData --> TypeDispatch
    TypeDispatch --> TestingFunctions
    
    TestingFunctions --> CBLASRef
    TestingFunctions --> Validation
    
    Arguments --> BenchClient
    BenchClient --> PerfMetrics
    BenchClient --> Timing
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:1-349]()
- [clients/common/rocblas_gentest.py:1-678]()
- [clients/include/rocblas_test.hpp:1-446]()
- [clients/benchmarks/client.cpp:1-1850]()

## Core Components

The testing framework is built around several key data structures and abstractions that enable systematic testing across the large parameter space of BLAS operations.

**Core Testing Components**

```mermaid
classDiagram
    class Arguments {
        +char function[64]
        +char name[64]
        +char category[64]
        +rocblas_datatype a_type
        +rocblas_datatype b_type
        +rocblas_datatype c_type
        +rocblas_datatype d_type
        +int64_t M, N, K
        +int64_t lda, ldb, ldc
        +double alpha, beta
        +char transA, transB
        +int8_t norm_check
        +int8_t unit_check
        +int8_t timing
        +validate() bool
        +init() void
    }
    
    class RocBLAS_TestData {
        +set_filename(string)
        +begin(filter) iterator
        +end() iterator
        -binary_file: ifstream
        -signature: array
    }
    
    class RocBLAS_Test~TEST~ {
        +type_filter_functor
        +PrintToStringParamName
        +function_filter(Arguments) bool
        +type_filter(Arguments) bool
    }
    
    class TypeDispatch {
        +rocblas_simple_dispatch()
        +rocblas_blas1_dispatch()
        +rocblas_blas2_dispatch()
        +rocblas_gemm_dispatch()
        +rocblas_gemm_ex_dispatch()
    }
    
    class ConfigurableEventListener {
        -eventListener: TestEventListener
        -skipped_tests: atomic_size_t
        +OnTestStart(TestInfo)
        +OnTestPartResult(TestPartResult)
        +OnTestEnd(TestInfo)
    }
    
    RocBLAS_TestData --> Arguments : streams
    RocBLAS_Test --> Arguments : receives
    RocBLAS_Test --> TypeDispatch : dispatches via
    ConfigurableEventListener --> RocBLAS_Test : monitors
```

Sources:
- [clients/include/rocblas_arguments.hpp:70-342]()
- [clients/include/rocblas_data.hpp:1-166]()
- [clients/include/rocblas_test.hpp:306-388]()
- [clients/include/type_dispatch.hpp:88-380]()
- [clients/gtest/rocblas_gtest_main.cpp:35-175]()

### Arguments Structure

The `Arguments` structure ([clients/include/rocblas_arguments.hpp:70-190]()) is a C-compatible POD structure that encapsulates all test parameters. It is layout-compatible with the binary test data format generated by `rocblas_gentest.py`, enabling efficient deserialization.

**Arguments Structure Layout**

| Field Category | Fields | Type | Description |
|---------------|--------|------|-------------|
| **Function Identity** | function | char[64] | BLAS function name (e.g., "gemm", "axpy") |
| | name | char[64] | Test case name |
| | category | char[64] | Test category (quick, pre_checkin, nightly) |
| **Data Types** | a_type, b_type, c_type, d_type | rocblas_datatype | Input/output data types |
| | compute_type | rocblas_datatype | Computation precision |
| **Scalars** | alpha, alphai | double | Complex alpha (real, imag) |
| | beta, betai | double | Complex beta (real, imag) |
| **Dimensions** | M, N, K | int64_t | Matrix dimensions |
| | lda, ldb, ldc, ldd | int64_t | Leading dimensions |
| | incx, incy | int64_t | Vector increments |
| **Batching** | batch_count | int64_t | Number of batched operations |
| | stride_a, stride_b, stride_c, stride_d | rocblas_stride | Batch strides |
| **Transpose** | transA, transB | char | Transpose operations ('N', 'T', 'C') |
| | side, uplo, diag | char | Matrix properties |
| **Validation** | unit_check | int8_t | Enable unit testing (exact comparison) |
| | norm_check | int8_t | Enable norm checking (tolerance-based) |
| | timing | int8_t | Enable performance timing |
| **Performance** | iters | int32_t | Number of hot iterations |
| | cold_iters | int32_t | Number of cold iterations |
| **Platform** | api | rocblas_client_api | API variant (C, C_64, FORTRAN, etc.) |
| | gpu_arch | char[4] | Target GPU architecture filter |

The structure includes helper methods:
- `init()`: Initialize to default values matching [clients/include/rocblas_common.yaml]()
- `validate()`: Apply scan values and validation rules
- `get_alpha<T>()`, `get_beta<T>()`: Type-safe scalar conversion

Sources:
- [clients/include/rocblas_arguments.hpp:70-342]()
- [clients/common/rocblas_arguments.cpp:52-244]()
- [clients/include/rocblas_common.yaml:1-662]()

## Test Execution Flow

Tests are executed through a parameterized Google Test framework that reads binary test data, dispatches to type-specific test implementations, and validates results.

**Test Execution Pipeline**

```mermaid
sequenceDiagram
    participant Main as rocblas_gtest_main
    participant Parser as rocblas_parse_data
    participant GTest as Google Test
    participant Listener as ConfigurableEventListener
    participant TestData as RocBLAS_TestData
    participant Dispatch as Type Dispatch
    participant TestFunc as testing_gemm&lt;T&gt;
    participant Validation as unit_check/norm_check

    Main->>Main: rocblas_client_init()
    Main->>Main: rocblas_set_test_device()
    Main->>Parser: rocblas_parse_data(argv, "rocblas_gtest.data")
    Parser->>TestData: set_filename()
    Parser-->>Main: Data loaded
    
    Main->>GTest: InitGoogleTest(&argc, argv)
    Main->>Listener: Set ConfigurableEventListener
    Main->>GTest: RUN_ALL_TESTS()
    
    loop For each test case
        GTest->>TestData: begin(filter_function)
        TestData-->>GTest: Arguments iterator
        GTest->>Listener: OnTestStart(test_info)
        GTest->>Dispatch: rocblas_simple_dispatch(arg)
        Dispatch->>TestFunc: operator()(arg)
        TestFunc->>TestFunc: Allocate memory
        TestFunc->>TestFunc: Initialize data
        TestFunc->>TestFunc: Call rocBLAS API
        TestFunc->>Validation: Compare results
        Validation-->>TestFunc: Pass/Fail
        TestFunc-->>Dispatch: Test result
        Dispatch-->>GTest: Test status
        GTest->>Listener: OnTestEnd(test_info)
    end
    
    GTest-->>Main: All tests complete
    Main->>Main: print_rocblas_version_string()
    Main->>Main: rocblas_client_shutdown()
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:294-349]()
- [clients/common/rocblas_parse_data.cpp:35-130]()
- [clients/include/rocblas_data.hpp:1-166]()
- [clients/include/type_dispatch.hpp:88-380]()

### Test Initialization

The `rocblas_gtest_main.cpp` entry point ([clients/gtest/rocblas_gtest_main.cpp:294-349]()) performs several initialization steps:

1. **Client Initialization**: `rocblas_client_init()` sets up the testing environment
2. **Command-line Parsing**: Captures arguments and applies default filters (e.g., auto-excludes stress tests)
3. **Signal Handling**: Installs signal handlers via `rocblas_test_sigaction()` unless disabled
4. **Device Setup**: `rocblas_set_test_device()` queries and selects GPU device
5. **Test Data Loading**: `rocblas_parse_data()` loads binary test data from `rocblas_gtest.data`
6. **Google Test Setup**: `InitGoogleTest()` initializes the test framework
7. **Event Listener**: Installs `ConfigurableEventListener` for customized test output

**Default Test Filtering**

The framework automatically filters out stress tests unless explicitly requested:

```cpp
// From rocblas_gtest_main.cpp:251-268
if(filter_str.empty() || only_less_known_bugs) {
    if(!filter_removal_pos)
        filter_str += "-";
    filter_str += ":*stress*";
    rocblas_client_set_gtest_filter(filter_str.c_str());
}
```

This prevents long-running stress tests from executing by default during development.

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:294-349]()
- [clients/gtest/rocblas_gtest_main.cpp:225-271]()
- [clients/gtest/rocblas_test.cpp:125-151]()

### Type Dispatching System

The type dispatch system ([clients/include/type_dispatch.hpp:1-480]()) maps runtime `rocblas_datatype` values to compile-time template instantiations. This enables testing all type combinations without code duplication.

**Type Dispatch Architecture**

```mermaid
flowchart TB
    subgraph "Runtime Arguments"
        Args["Arguments struct"]
        atype["a_type: rocblas_datatype"]
        btype["b_type: rocblas_datatype"]
        ctype["c_type: rocblas_datatype"]
    end
    
    subgraph "Dispatch Functions"
        SimpleDispatch["rocblas_simple_dispatch&lt;TEST&gt;<br/>Single type param"]
        Blas1Dispatch["rocblas_blas1_dispatch&lt;TEST&gt;<br/>Two type params (Tx, Ta)"]
        GemmDispatch["rocblas_gemm_dispatch&lt;TEST&gt;<br/>Three type params (Ti, To, Tc)"]
        GemmExDispatch["rocblas_gemm_ex_dispatch&lt;TEST&gt;<br/>Five type params"]
    end
    
    subgraph "Template Instantiation"
        TestFloat["TEST&lt;float&gt;"]
        TestDouble["TEST&lt;double&gt;"]
        TestHalf["TEST&lt;rocblas_half&gt;"]
        TestComplex["TEST&lt;rocblas_float_complex&gt;"]
        TestMixed["TEST&lt;Ti=int8_t, To=int32_t, Tc=int32_t&gt;"]
    end
    
    Args --> SimpleDispatch
    Args --> Blas1Dispatch
    Args --> GemmDispatch
    Args --> GemmExDispatch
    
    SimpleDispatch --> TestFloat
    SimpleDispatch --> TestDouble
    SimpleDispatch --> TestHalf
    
    Blas1Dispatch --> TestMixed
    
    GemmDispatch --> TestComplex
    
    GemmExDispatch --> TestMixed
```

**Dispatch Function Categories**

| Function | Type Parameters | Use Case |
|----------|----------------|----------|
| `rocblas_simple_dispatch` | T | Single data type (e.g., GEMV, TRSV) |
| `rocblas_blas1_dispatch` | Tx, Ta | BLAS-1 with potential type mixing (e.g., SCAL) |
| `rocblas_blas1_ex_dispatch` | Ta, Tx, Ty, Tex | Extended BLAS-1 (e.g., AXPY_EX with mixed precision) |
| `rocblas_blas2_dispatch` | T, U | BLAS-2 operations |
| `rocblas_gemm_dispatch` | Ti, To, Tc | GEMM with input, output, compute types |
| `rocblas_gemm_ex_dispatch` | Ti, To, Tc, TScal | GEMM_EX with scalar type override |

**Type Filtering**

Each test template can inherit from `rocblas_test_valid` or `rocblas_test_invalid` to indicate whether a type combination is supported:

```cpp
// From type_dispatch.hpp example
template <typename T>
struct testing_gemm : rocblas_test_valid {
    void operator()(const Arguments& arg) {
        // Test implementation for valid type T
    }
};

template <>
struct testing_gemm<void> : rocblas_test_invalid {
    // Invalid type combination - TEST<void> called for unrecognized types
};
```

Sources:
- [clients/include/type_dispatch.hpp:88-380]()
- [clients/include/rocblas_test.hpp:398-445]()
- [clients/benchmarks/client.cpp:136-186]()

### Multi-threading and Multi-GPU Support

The framework supports concurrent execution across multiple threads, streams, and GPUs to validate thread safety and multi-device correctness.

**Multi-threading Infrastructure**

```mermaid
flowchart TB
    subgraph "Thread Management"
        ThreadPool["thread_pool<br/>Worker thread queue"]
        OMPManager["client_omp_manager<br/>OpenMP control"]
    end
    
    subgraph "Stream Management"
        StreamPool["stream_pool<br/>Per-device stream vectors"]
        Device0["Device 0<br/>streams[0]"]
        Device1["Device 1<br/>streams[1]"]
        DeviceN["Device N<br/>streams[N]"]
    end
    
    subgraph "Test Execution"
        LaunchOnThreads["LAUNCH_TEST_ON_THREADS<br/>Thread pool dispatch"]
        LaunchOnStreams["LAUNCH_TEST_ON_STREAMS<br/>Stream pool dispatch"]
        TestImpl["Test Implementation<br/>Per-thread/stream instance"]
    end
    
    ThreadPool --> LaunchOnThreads
    OMPManager --> LaunchOnThreads
    LaunchOnThreads --> TestImpl
    
    StreamPool --> Device0
    StreamPool --> Device1
    StreamPool --> DeviceN
    
    Device0 --> LaunchOnStreams
    Device1 --> LaunchOnStreams
    DeviceN --> LaunchOnStreams
    
    LaunchOnStreams --> TestImpl
```

**Multi-GPU Test Invocation**

Tests can specify thread, stream, and device counts via the `Arguments` structure:

```cpp
// From rocblas_test.hpp:223-260
#define RUN_TEST_ON_THREADS_STREAMS(test)
    const auto& arg = GetParam();
    size_t threads = arg.threads;
    size_t streams = arg.streams;
    size_t devices = arg.devices;
    
    // Validate device availability
    CHECK_HIP_ERROR(hipGetDeviceCount(&availDevices));
    if(devices > availDevices) {
        GTEST_SKIP() << TOO_FEW_DEVICES_PRESENT_STRING;
    }
    
    g_stream_pool.reset(devices, streams);
    if(threads) {
        client_omp_manager manager(threads);
        LAUNCH_TEST_ON_THREADS(test, threads, streams, devices);
    } else {
        LAUNCH_TEST_ON_STREAMS(test, streams, devices);
    }
```

Sources:
- [clients/include/rocblas_test.hpp:223-298]()
- [clients/gtest/rocblas_test.cpp:40-151]()
- [clients/gtest/multiheaded_gtest.cpp:1-315]()

### Test Output and Event Handling

The `ConfigurableEventListener` ([clients/gtest/rocblas_gtest_main.cpp:35-175]()) customizes Google Test output to reduce verbosity while preserving essential diagnostic information.

**Event Listener Configuration**

| Environment Variable | Effect |
|---------------------|--------|
| `GTEST_LISTENER=PASS_LINE_IN_LOG` | Show individual test pass lines |
| `GTEST_LISTENER=NO_PASS_LINE_IN_LOG` | Hide pass lines (default) |

**Skipped Test Handling**

The listener tracks and categorizes skipped tests:

| Skip Reason | Message Constant | Display Behavior |
|------------|-----------------|------------------|
| Limited RAM | `LIMITED_RAM_STRING` | Show inline if `showInlineSkips=true` |
| Limited VRAM | `LIMITED_VRAM_STRING` | Show inline if `showInlineSkips=true` |
| HMM unsupported | `HMM_NOT_SUPPORTED_STRING` | Show inline if `showInlineSkips=true` |
| Too few GPUs | `TOO_FEW_DEVICES_PRESENT_STRING` | Show in summary only (default) |

At test completion, the listener displays a summary:
```
[ SKIPPED  ] N tests.
[ PASSED   ] M tests.
[ FAILED   ] K tests.
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:35-175]()
- [clients/gtest/rocblas_gtest_main.cpp:177-215]()

### Command-line Interface

The test executables (`rocblas-test`, `rocblas-bench`) accept various command-line options for controlling test execution and filtering.

**Google Test Options**

| Option | Description |
|--------|-------------|
| `--gtest_filter=<pattern>` | Run only tests matching pattern (supports wildcards) |
| `--gtest_list_tests` | List all available tests without running |
| `--gtest_repeat=<n>` | Repeat tests N times |
| `--gtest_output=<format>` | Output format (xml, json) |

**rocBLAS-specific Options**

| Option | Description |
|--------|-------------|
| `--yaml <path>` | Load YAML test file directly (bypasses binary data) |
| `--data <path>` | Specify binary test data file path |
| `-I <path>` | Add include path for YAML processing |

**Environment Variables**

| Variable | Effect |
|----------|--------|
| `GTEST_LISTENER` | Control test output verbosity |
| `ROCBLAS_TEST_NO_SIGACTION` | Disable signal handlers |
| `ROCBLAS_VERBOSE_HIPBLASLT_ERROR` | Show hipBLASLt errors |

**Example Usage**

```bash
# Run only GEMM tests on single precision
./rocblas-test --gtest_filter="*gemm*single_precision*"

# Run pre_checkin tests excluding known bugs
./rocblas-test --gtest_filter="pre_checkin*:-*known_bug*"

# Benchmark GEMM with custom parameters
./rocblas-bench -f gemm -m 1024 -n 1024 -k 1024 --precision f32_r
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:225-277]()
- [clients/gtest/rocblas_gtest_main.cpp:303-312]()
- [clients/common/rocblas_parse_data.cpp:67-130]()

## Test Categories and Filtering

Tests are organized into categories that correspond to different testing tiers in the CI/CD pipeline.

**Test Categories**

| Category | Purpose | Typical Size | Run Frequency |
|----------|---------|--------------|---------------|
| `quick` | Smoke tests, basic functionality | Small problems | Every build |
| `pre_checkin` | Comprehensive correctness | Medium problems | Before merge |
| `nightly` | Extended parameter coverage | Large problems | Nightly |
| `stress` | Memory/edge cases | Extreme sizes | Weekly |
| `multi_gpu` | Multi-device validation | Varies | CI matrix |
| `HMM` | Heterogeneous memory tests | Varies | CI matrix |
| `known_bug` | Documented failures | Varies | Tracked separately |

**Category Filtering**

Test names are prefixed with their category, enabling pattern-based filtering:

```cpp
// From rocblas_test.cpp match_test_category
bool match_test_category(const Arguments& arg, const char* category) {
    if(!rocblas_client_global_filters(arg))
        return false;
    
    // Match category prefix
    return !strcmp(arg.category, category) 
           || (arg.category[0] == '\0' && category[0] == '_');
}
```

**Platform-specific Filtering**

Tests can specify platform restrictions via `os_flags` and `gpu_arch`:

```cpp
// From rocblas_arguments.hpp
rocblas_client_os os_flags;  // LINUX=1, WINDOWS=2, ALL=3
char gpu_arch[4];             // "942", "90a", etc. ('?' is wildcard)
```

The `gpu_arch_match()` function validates whether a test should run on the current GPU architecture.

Sources:
- [clients/gtest/rocblas_test.cpp:198-212]()
- [clients/common/rocblas_arguments.cpp:33-50]()
- [clients/include/rocblas_arguments.hpp:140-144]()

## Specialized Testing Components

### Performance Testing

The framework includes specialized components for performance testing:

- Timer functions for accurate measurement
- Support for iteration to reduce noise
- Cold runs vs. hot runs

```mermaid
flowchart TD
    subgraph "Performance Testing"
        coldIters["Cold Iterations"]
        hotIters["Hot Iterations"]
        timer["get_time_us_sync()"]
        results["Performance Results"]
    end
    
    coldIters --> hotIters
    hotIters --> timer
    timer --> results
```

Sources:
- [clients/common/client_utility.cpp:248-283]()
- [clients/include/rocblas_arguments.hpp:120-121]()

### Thread Safety Testing

The framework includes specialized tests for thread safety, particularly for output streams:

- Multi-threaded testing with concurrent output
- Signature verification to detect garbled output

Sources:
- [clients/include/testing_ostream_threadsafety.hpp]()

## Integration with CI/CD

The testing framework is integrated with a CI/CD pipeline for automated testing on different hardware configurations.

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:293-349]()

In summary, the rocBLAS Testing Framework provides a robust, flexible, and comprehensive system for ensuring the correctness and performance of the rocBLAS library across various operations, data types, and hardware configurations.

---

# Page: YAML Test Configuration

# Test Configuration with YAML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/benchmarks/client.cpp](clients/benchmarks/client.cpp)
- [clients/common/rocblas_arguments.cpp](clients/common/rocblas_arguments.cpp)
- [clients/common/rocblas_gentest.py](clients/common/rocblas_gentest.py)
- [clients/common/rocblas_parse_data.cpp](clients/common/rocblas_parse_data.cpp)
- [clients/gtest/blas1_gtest.yaml](clients/gtest/blas1_gtest.yaml)
- [clients/gtest/gemm_batched_gtest.yaml](clients/gtest/gemm_batched_gtest.yaml)
- [clients/gtest/gemm_gtest.yaml](clients/gtest/gemm_gtest.yaml)
- [clients/gtest/gemm_strided_batched_gtest.yaml](clients/gtest/gemm_strided_batched_gtest.yaml)
- [clients/gtest/rocblas_gtest.yaml](clients/gtest/rocblas_gtest.yaml)
- [clients/include/blas3/testing_gemm.hpp](clients/include/blas3/testing_gemm.hpp)
- [clients/include/blas3/testing_gemm_batched.hpp](clients/include/blas3/testing_gemm_batched.hpp)
- [clients/include/blas3/testing_gemm_strided_batched.hpp](clients/include/blas3/testing_gemm_strided_batched.hpp)
- [clients/include/blas_ex/testing_gemm_batched_ex.hpp](clients/include/blas_ex/testing_gemm_batched_ex.hpp)
- [clients/include/blas_ex/testing_gemm_ex.hpp](clients/include/blas_ex/testing_gemm_ex.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex.hpp)
- [clients/include/cblas_interface.hpp](clients/include/cblas_interface.hpp)
- [clients/include/flops.hpp](clients/include/flops.hpp)
- [clients/include/rocblas.hpp](clients/include/rocblas.hpp)
- [clients/include/rocblas_arguments.hpp](clients/include/rocblas_arguments.hpp)
- [clients/include/rocblas_common.yaml](clients/include/rocblas_common.yaml)
- [clients/include/rocblas_data.hpp](clients/include/rocblas_data.hpp)
- [clients/include/rocblas_template.yaml](clients/include/rocblas_template.yaml)
- [clients/include/testing_ostream_threadsafety.hpp](clients/include/testing_ostream_threadsafety.hpp)
- [clients/include/type_dispatch.hpp](clients/include/type_dispatch.hpp)
- [library/src/include/rocblas_ostream.hpp](library/src/include/rocblas_ostream.hpp)
- [library/src/include/tuple_helper.hpp](library/src/include/tuple_helper.hpp)
- [library/src/rocblas_ostream.cpp](library/src/rocblas_ostream.cpp)

</details>



This page documents how rocBLAS uses YAML files to configure its comprehensive testing framework. The YAML-based test configuration system provides a flexible way to define test parameters for validating the correctness and performance of various BLAS operations across different data types, matrix sizes, and other parameters.

For information about executing tests, see [Testing Framework](#7), and for information about test validation against reference implementations, see [Reference Implementation and Validation](#7.2).

## Overview of the Test Configuration System

The rocBLAS testing framework uses YAML files to define test parameters which are then converted into C++ test cases. This approach makes it easy to:

1. Define reusable test configurations
2. Cover a wide range of test cases with minimal code
3. Maintain and extend test coverage as new features are added

```mermaid
flowchart TD
    subgraph "Test Configuration"
        YAML["YAML Test Definitions<br>*.yaml files"]
        gentest["rocblas_gentest.py"]
        ArgumentsStruct["Arguments Struct<br>rocblas_arguments.hpp"]
    end
    
    subgraph "Test Execution"
        TestMain["rocblas_gtest_main.cpp"]
        TypeDisp["Type Dispatch System"]
        TestFunctions["Test Functions"]
    end
    
    YAML --> gentest
    gentest --> ArgumentsStruct
    ArgumentsStruct --> TestFunctions
    TestMain --> TestFunctions
    TestFunctions --> TypeDisp
```

Sources: [clients/include/rocblas_arguments.hpp:65-69](), [clients/gtest/gemm_gtest.yaml:1-10]()

## YAML File Structure

### Basic Structure

The YAML test files in rocBLAS typically follow this structure:

1. **Includes** - Reference to other YAML files for common definitions
2. **Definitions** - Named collections of test parameters (using YAML anchors)
3. **Test cases** - Specific test configurations that use the definitions

For example:

```yaml
---
include: rocblas_common.yaml
include: known_bugs.yaml

Definitions:
  - &small_matrix_size_range
    - { M: 8, N: 8, K: 8, lda: 8, ldb: 8, ldc: 8, ldd: 8 }
    - { M: 16, N: 16, K: 16, lda: 16, ldb: 16, ldc: 16, ldd: 16 }
    
Tests:
  - name: gemm_small
    category: quick
    function: gemm
    precision: *single_precision
    matrix_size: *small_matrix_size_range
    transA: N
    transB: N
    alpha: 1.0
    beta: 0.0
    ...
```

Sources: [clients/gtest/gemm_gtest.yaml:1-40](), [clients/gtest/gemm_batched_gtest.yaml:1-40]()

### Include Directives

YAML files can include other YAML files to reuse common definitions:

```yaml
include: rocblas_common.yaml
include: known_bugs.yaml
```

This allows defining common test parameters in a single place and reusing them across multiple test files.

Sources: [clients/gtest/blas1_gtest.yaml:1-11](), [clients/gtest/gemm_gtest.yaml:1-4]()

### Anchors and References

YAML anchors (`&`) and references (`*`) are heavily used to define reusable test configurations:

```yaml
Definitions:
  - &small_matrix_size_range
    - { M: 1, N: 1, K: 1, lda: 1, ldb: 1, ldc: 1, ldd: 1 }
    - { M: 2, N: 2, K: 2, lda: 2, ldb: 2, ldc: 2, ldd: 2 }
    
Tests:
  - matrix_size: *small_matrix_size_range  # References the anchor
```

Sources: [clients/gtest/gemm_gtest.yaml:6-40](), [clients/include/rocblas_common.yaml:74-106]()

## The Arguments Structure

The YAML test configurations map directly to the `Arguments` struct defined in `rocblas_arguments.hpp`, which contains all parameters that can be passed to test functions.

```mermaid
classDiagram
    class Arguments {
        +char function[64]
        +char name[64]
        +char category[64]
        +double alpha, alphai
        +double beta, betai
        +rocblas_stride stride_a, stride_b, stride_c
        +int64_t M, N, K, lda, ldb, ldc, ldd
        +int64_t batch_count
        +rocblas_datatype a_type, b_type, c_type
        +char transA, transB
        +rocblas_initialization initialization
        +int norm_check, unit_check, timing
        +init()
        +validate()
        +get_alpha~T~()
        +get_beta~T~()
    }
```

Sources: [clients/include/rocblas_arguments.hpp:70-342]()

### Key Fields in Arguments Structure

The Arguments structure contains numerous fields that control test execution:

| Category | Fields | Description |
|----------|--------|-------------|
| Identification | `function`, `name`, `category` | Identifies the test case |
| Matrix Parameters | `M`, `N`, `K`, `lda`, `ldb`, `ldc` | Matrix dimensions and leading dimensions |
| Data Parameters | `a_type`, `b_type`, `c_type`, `compute_type` | Data types for matrices and computation |
| Operation Parameters | `transA`, `transB`, `alpha`, `beta` | Operation-specific parameters |
| Batch Parameters | `batch_count`, `stride_a`, `stride_b`, `stride_c` | Parameters for batched operations |
| Validation | `norm_check`, `unit_check`, `timing` | Test validation options |

Sources: [clients/include/rocblas_arguments.hpp:77-189](), [clients/include/rocblas_common.yaml:485-550]()

## Test Configuration to Code Path

Understanding how YAML configurations map to actual test execution provides insight into how to effectively configure tests:

```mermaid
flowchart TD
    yamlDef["YAML Test Definition"] --> gentest["rocblas_gentest.py"]
    gentest --> argStruct["Arguments Struct Instances"]
    argStruct --> testFunc["Test Function Call"]
    testFunc --> typeDisp["Type Dispatching"]
    typeDisp --> precTest["Precision-Specific Test"]
    precTest --> refImpl["Reference Implementation"]
    precTest --> rocImpl["rocBLAS Implementation"]
    refImpl --> compare["Compare Results"]
    rocImpl --> compare
    compare --> result["Test Result"]
```

Sources: [clients/include/type_dispatch.hpp:33-62](), [clients/include/blas_ex/testing_gemm_ex.hpp:229-467]()

## Common Test Parameters

### Matrix Size Ranges

Matrix size ranges define the dimensions (`M`, `N`, `K`) and leading dimensions (`lda`, `ldb`, `ldc`, `ldd`) to test:

```yaml
- &small_matrix_size_range
  - { M: 0, N: 8, K: 8, lda: 8, ldb: 8, ldc: 8, ldd: 8 } # m==0
  - { M: 8, N: 0, K: 8, lda: 8, ldb: 8, ldc: 8, ldd: 8 } # n==0
  - { M: 8, N: 8, K: 0, lda: 8, ldb: 8, ldc: 8, ldd: 8 } # k==0
  - { M: 8, N: 9, K: 10, lda: 8, ldb: 10, ldc: 8, ldd: 8 }
```

These configurations often include edge cases (zero dimensions) and various matrix shapes (square, rectangular, etc.).

Sources: [clients/gtest/gemm_gtest.yaml:19-39](), [clients/gtest/gemm_strided_batched_gtest.yaml:11-41]()

### Precision Configurations

Precision configurations define the data types to use for matrices and computation:

```yaml
- &single_precision
  { a_type: f32_r, b_type: f32_r, c_type: f32_r, d_type: f32_r, compute_type: f32_r }
- &double_precision
  { a_type: f64_r, b_type: f64_r, c_type: f64_r, d_type: f64_r, compute_type: f64_r }
- &half_precision
  { a_type: f16_r, b_type: f16_r, c_type: f16_r, d_type: f16_r, compute_type: f16_r }
```

Sources: [clients/include/rocblas_common.yaml:81-143]()

### Alpha and Beta Values

Alpha and beta are scalar multipliers in BLAS operations. The testing framework allows testing different values:

```yaml
- &alpha_beta_range
  - { alpha: 5, beta: 0 }
  - { alpha: 0, beta: 3 }
  - { alpha: 1, beta: 3 }
  - { alpha: 1, beta: 1 }
```

For complex numbers, both real and imaginary parts can be specified:

```yaml
- &complex_alpha_beta_range
  - { alpha: 2, beta: 0, alphai: 0, betai: 0 }
  - { alpha: 0, beta: 3, alphai: 0, betai: 0 }
  - { alpha: 5, beta: 0, alphai: 0, betai: 5 }
```

Sources: [clients/gtest/gemm_gtest.yaml:187-202]()

### Transposition Options

Transposition options for matrices A and B:

```yaml
- &transA_transB_range
  - { transA: N, transB: N }
  - { transA: N, transB: T }
  - { transA: T, transB: N }
  - { transA: T, transB: T }
```

Sources: [clients/gtest/gemm_gtest.yaml:206-211]()

### Batch Parameters

For batched operations, additional parameters are defined:

```yaml
batch_count: 3
stride_a: 4096  # Stride between matrices in batch for matrix A
stride_b: 4096  # Stride between matrices in batch for matrix B
stride_c: 4096  # Stride between matrices in batch for matrix C
```

Sources: [clients/gtest/gemm_strided_batched_gtest.yaml:11-41]()

## Example: Configuring a GEMM Test

Here's a comprehensive example of configuring a GEMM test in YAML:

```yaml
Tests:
  - name: gemm_ex_medium
    category: quick
    function: gemm_ex
    precision: *single_precision
    matrix_size: *medium_matrix_size_range
    transA: [ N, T ]
    transB: [ N, T ]
    alpha_beta: *alpha_beta_range
    batch_count: 1
    norm_check: true
    unit_check: true
    timing: true
    iters: 5
```

This test configuration:
1. Tests the `gemm_ex` function
2. Uses single precision
3. Tests with medium-sized matrices
4. Tests all combinations of transA and transB (N/T)
5. Tests multiple alpha/beta value combinations
6. Performs both norm and unit checking
7. Times the execution over 5 iterations

Sources: [clients/gtest/gemm_gtest.yaml:500-1000](), [clients/include/blas_ex/testing_gemm_ex.hpp:229-467]()

## Test Generation Process

The test configurations defined in YAML files are processed by the `rocblas_gentest.py` script, which:

1. Parses YAML files and resolves includes
2. Expands test configurations into all possible combinations
3. Generates C++ code that creates `Arguments` instances
4. These instances are then passed to the appropriate test functions

```mermaid
flowchart LR
    subgraph "Input Files"
        yaml1["gemm_gtest.yaml"]
        yaml2["common.yaml"]
        yaml3["bugs.yaml"]
    end

    subgraph "Process"
        parse["Parse YAML"]
        expand["Expand Combinations"]
        generate["Generate C++ Code"]
    end

    subgraph "Output"
        testCases["Test Case Instances"]
        execTest["Test Execution"]
    end

    yaml1 --> parse
    yaml2 --> parse
    yaml3 --> parse
    parse --> expand
    expand --> generate
    generate --> testCases
    testCases --> execTest
```

Sources: [clients/include/rocblas_arguments.hpp:277-287]()

## Best Practices for Test Configuration

When creating or modifying test configurations, consider the following best practices:

1. **Reuse common definitions** - Define common test parameters using YAML anchors and references
2. **Cover edge cases** - Include tests for zero dimensions, NaN values, and other edge cases
3. **Group related tests** - Use the `category` field to group related tests for selective execution
4. **Balance coverage and execution time** - Use different matrix size ranges (small, medium, large) appropriately
5. **Document test-specific properties** - Use comments to explain the purpose of specific test cases
6. **Handle known bugs** - Use the `known_bug_platforms` field to mark tests that are expected to fail on specific platforms

Sources: [clients/gtest/gemm_gtest.yaml:3](), [clients/include/rocblas_arguments.hpp:70-189]()

## Conclusion

The YAML-based test configuration system in rocBLAS provides a flexible and powerful way to define comprehensive test suites. By understanding the structure and capabilities of this system, you can efficiently create tests that verify the correctness and performance of rocBLAS operations across a wide range of parameters and edge cases.

---

# Page: Google Test Infrastructure

# Google Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/cmake/client-build-options.cmake](clients/cmake/client-build-options.cmake)
- [clients/common/cblas_interface.cpp](clients/common/cblas_interface.cpp)
- [clients/common/gtest_helpers.cpp](clients/common/gtest_helpers.cpp)
- [clients/gtest/get_solutions_gtest.yaml](clients/gtest/get_solutions_gtest.yaml)
- [clients/gtest/multiheaded_gtest.cpp](clients/gtest/multiheaded_gtest.cpp)
- [clients/gtest/rocblas_gtest_main.cpp](clients/gtest/rocblas_gtest_main.cpp)
- [clients/gtest/rocblas_test.cpp](clients/gtest/rocblas_test.cpp)
- [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp)
- [clients/include/gtest_helpers.hpp](clients/include/gtest_helpers.hpp)
- [clients/include/rocblas_test.hpp](clients/include/rocblas_test.hpp)
- [library/src/blas_ex/rocblas_gemm_ex_kernels.cpp](library/src/blas_ex/rocblas_gemm_ex_kernels.cpp)
- [library/src/hipblaslt_host.cpp](library/src/hipblaslt_host.cpp)
- [library/src/include/definitions.hpp](library/src/include/definitions.hpp)
- [library/src/include/hipblaslt_host.hpp](library/src/include/hipblaslt_host.hpp)

</details>



This document describes the Google Test (GTest) framework integration in rocBLAS, including the test execution pipeline, type dispatch system, signal handling mechanisms, and validation infrastructure. For information about YAML-based test configuration and data generation, see [YAML Test Configuration](#9.1). For reference implementation details used in validation, see [Reference Implementation and Validation](#9.3).

## Purpose and Scope

The rocBLAS Google Test infrastructure provides a comprehensive testing framework that:

- Executes parameterized tests across multiple data types and configurations
- Catches and reports signals (segfaults, aborts) as test failures rather than crashes
- Supports multi-threaded and multi-stream test execution
- Validates rocBLAS results against CBLAS reference implementations
- Provides customizable test output and filtering
- Integrates with YAML-based test data streams

## Test Execution Pipeline

The test execution begins in `rocblas_gtest_main.cpp` and flows through initialization, test discovery, execution, and reporting phases.

```mermaid
graph TD
    Main["main()<br/>rocblas_gtest_main.cpp:295"] --> Init["Initialization"]
    Init --> SetDevice["rocblas_set_test_device()<br/>Query GPU, set device 0"]
    Init --> ParseData["rocblas_parse_data()<br/>Load rocblas_gtest.data"]
    Init --> InitGTest["testing::InitGoogleTest()<br/>Parse command-line args"]
    
    InitGTest --> SetListener["rocblas_set_listener()<br/>Install ConfigurableEventListener"]
    SetListener --> RunTests["RUN_ALL_TESTS()<br/>Execute test suite"]
    
    RunTests --> TestIter["For each test in suite"]
    TestIter --> TypeFilter["Type filter check<br/>type_filter_functor"]
    TypeFilter --> FuncFilter["Function filter check<br/>function_filter()"]
    FuncFilter --> Execute["Execute test via<br/>rocblas_simple_dispatch"]
    
    Execute --> TypeDispatch["Type dispatch<br/>Template instantiation"]
    TypeDispatch --> TestFunc["testing_function<T>()<br/>Actual test logic"]
    TestFunc --> Validate["Validation against CBLAS"]
    
    Validate --> Report["Report results<br/>PASS/FAIL/SKIP"]
    Report --> Next{More tests?}
    Next -->|Yes| TestIter
    Next -->|No| Summary["Print summary<br/>Pass/Fail counts"]
```

**Sources:** [clients/gtest/rocblas_gtest_main.cpp:295-349](), [clients/include/rocblas_test.hpp:356-389]()

### Main Entry Point

The `main()` function orchestrates the entire test lifecycle:

1. **Client Initialization** - Calls `rocblas_client_init()` to set up OMP thread limits
2. **Argument Capture** - Parses command-line arguments and applies default filters
3. **Signal Handling** - Installs signal handlers via `rocblas_test_sigaction()` unless disabled by `ROCBLAS_TEST_NO_SIGACTION`
4. **Device Setup** - Queries available GPUs and sets device 0 as the test device
5. **Data Loading** - Parses test data from `rocblas_gtest.data` binary file
6. **GTest Initialization** - Calls `testing::InitGoogleTest()` to set up the framework
7. **Listener Installation** - Replaces default GTest listener with custom `ConfigurableEventListener`
8. **Test Execution** - Runs all tests via `RUN_ALL_TESTS()`
9. **Cleanup** - Prints version info and command-line arguments, calls `rocblas_client_shutdown()`

**Sources:** [clients/gtest/rocblas_gtest_main.cpp:295-349]()

### Custom Event Listener

The `ConfigurableEventListener` class provides fine-grained control over test output formatting:

```mermaid
graph LR
    Listener["ConfigurableEventListener"] --> Flags["Output Control Flags"]
    Flags --> ShowTestNames["showTestNames<br/>Display test names"]
    Flags --> ShowSuccesses["showSuccesses<br/>Display passing tests"]
    Flags --> ShowInlineFailures["showInlineFailures<br/>Display failures inline"]
    Flags --> ShowInlineSkips["showInlineSkips<br/>Display skip reasons"]
    
    Listener --> Events["Event Handlers"]
    Events --> OnTestStart["OnTestStart()<br/>Before each test"]
    Events --> OnTestPartResult["OnTestPartResult()<br/>Test assertions"]
    Events --> OnTestEnd["OnTestEnd()<br/>After each test"]
    Events --> OnTestProgramEnd["OnTestProgramEnd()<br/>Print summary"]
    
    OnTestPartResult --> SkipCheck["Check skip reasons"]
    SkipCheck --> LimitedRAM["LIMITED_RAM_STRING"]
    SkipCheck --> LimitedVRAM["LIMITED_VRAM_STRING"]
    SkipCheck --> HMMNotSupported["HMM_NOT_SUPPORTED_STRING"]
    SkipCheck --> TooFewDevices["TOO_FEW_DEVICES_PRESENT_STRING"]
```

The default configuration (when `GTEST_LISTENER` is not set) hides individual test names and successes for cleaner output, showing only the overall summary and failures.

**Sources:** [clients/gtest/rocblas_gtest_main.cpp:35-215]()

## Type Dispatch System

The type dispatch system allows single test implementations to run across multiple data type combinations using template metaprogramming.

```mermaid
graph TD
    TestMacro["INSTANTIATE_TEST_CATEGORIES(testclass)"] --> ValuesIn["testing::ValuesIn()"]
    ValuesIn --> DataStream["RocBLAS_TestData::begin/end<br/>Filtered argument iterator"]
    
    DataStream --> Filter1["match_test_category()<br/>Category filter"]
    Filter1 --> Filter2["testclass::function_filter()<br/>Function name filter"]
    Filter2 --> Filter3["testclass::type_filter()<br/>Data type filter"]
    
    Filter3 --> TypeFunctor["type_filter_functor<T...>"]
    TypeFunctor --> GlobalFilters["rocblas_client_global_filters()<br/>OS/GPU arch checks"]
    TypeFunctor --> FilterCheck["FILTER<T...>::operator bool()"]
    
    FilterCheck --> Valid{Valid?}
    Valid -->|Yes| Instantiate["Instantiate test with<br/>specific types T..."]
    Valid -->|No| Skip["Skip instantiation"]
    
    Instantiate --> Dispatch["rocblas_simple_dispatch<TEST>"]
    Dispatch --> TestFunc["TEST::operator()<br/>Actual test implementation"]
```

**Sources:** [clients/include/rocblas_test.hpp:168-189](), [clients/include/rocblas_test.hpp:356-389]()

### Type Filter Architecture

The type dispatch uses a two-level filtering system:

1. **Base Class Template** - `RocBLAS_Test<TEST, FILTER>` provides the infrastructure
2. **Filter Functor** - `type_filter_functor<T...>` validates type combinations
3. **Test Implementation** - Derived classes implement `operator()(const Arguments&)`

Example structure:

```mermaid
classDiagram
    class RocBLAS_Test {
        +type_filter_functor~T...~
        +PrintToStringParamName
    }
    
    class type_filter_functor {
        +operator()(Arguments&) bool
        -rocblas_client_global_filters()
        -FILTER~T...~::operator bool()
    }
    
    class rocblas_test_valid {
        +operator bool() true
        +operator()(Arguments&)* abstract
    }
    
    class rocblas_test_invalid {
        +operator bool() false
        +operator()(Arguments&) FAIL
    }
    
    RocBLAS_Test --> type_filter_functor
    type_filter_functor --> FILTER
    FILTER --|> rocblas_test_valid : valid types
    FILTER --|> rocblas_test_invalid : invalid types
```

**Sources:** [clients/include/rocblas_test.hpp:356-446]()

### Global Filters

Before type-specific filtering, all tests pass through global filters that check:

- **OS Compatibility** - Windows vs Linux via `os_flags` bitfield
- **GPU Architecture** - Matches `gpu_arch` string against current GPU using `gpu_arch_match()`
- **Build Configuration** - Skips denorm initialization when `BUILD_WITH_TENSILE` is off

**Sources:** [clients/gtest/rocblas_test.cpp:217-238]()

## Signal Handling and Safety

The signal handling infrastructure catches crashes and timeouts, converting them into GTest failures instead of terminating the entire test suite.

```mermaid
graph TD
    Setup["rocblas_test_sigaction()<br/>gtest_helpers.cpp:137"] --> InstallHandlers["Install signal handlers"]
    InstallHandlers --> Signals["SIGABRT, SIGBUS, SIGFPE<br/>SIGILL, SIGSEGV, SIGALRM"]
    
    TestRun["Test Execution"] --> CatchWrapper["catch_signals_and_exceptions_as_failures()"]
    CatchWrapper --> SaveHandler["Save old handler state"]
    SaveHandler --> SetJumpPoint["sigsetjmp()<br/>Set return point"]
    
    SetJumpPoint --> EnableHandler["t_handler.enabled = true"]
    EnableHandler --> SetAlarm["alarm(test_timeout)<br/>Default: 600 seconds"]
    SetAlarm --> TryBlock["try { test() }"]
    
    TryBlock --> SignalRaised{Signal?}
    SignalRaised -->|Yes| Handler["rocblas_test_signal_handler()"]
    Handler --> CheckEnabled{Handler<br/>enabled?}
    CheckEnabled -->|No| ReRaise["Restore SIG_DFL<br/>raise(sig)"]
    CheckEnabled -->|Yes| CheckAlarm{SIGALRM?}
    CheckAlarm -->|Yes| Abort["write() error message<br/>rocblas_abort()"]
    CheckAlarm -->|No| LongJump["siglongjmp()<br/>Back to setjmp point"]
    
    LongJump --> FailTest["FAIL() with signal name"]
    
    TryBlock --> Exception{Exception?}
    Exception -->|bad_alloc| SkipRAM["GTEST_SKIP()<br/>LIMITED_RAM_STRING"]
    Exception -->|std::exception| FailException["FAIL() with e.what()"]
    Exception -->|...| FailUnknown["FAIL() unknown exception"]
    
    SignalRaised -->|No| Success["Test completes"]
    Exception -->|No| Success
    Success --> CancelAlarm["alarm(0)"]
    CancelAlarm --> RestoreHandler["Restore old handler"]
```

**Sources:** [clients/common/gtest_helpers.cpp:92-234]()

### Handler State Machine

The signal handler uses thread-local state to manage re-entrancy:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `t_handler.enabled` | `volatile sig_atomic_t` | Indicates whether handler should catch signals |
| `t_handler.sigjmp_buf` | `sigjmp_buf` | Stack frame to return to on signal |
| `t_handler.signal` | `volatile sig_atomic_t` | The signal number that was caught |

When a signal is raised outside of test execution (handler disabled), the signal disposition is restored to `SIG_DFL` and re-raised to maintain normal crash behavior.

**Sources:** [clients/common/gtest_helpers.cpp:75-89]()

### Timeout Protection

The `SIGALRM` handler provides deadlock detection:

1. Before each test, `alarm(test_timeout)` is set (default 600 seconds, configurable via `ROCBLAS_TEST_TIMEOUT`)
2. If the alarm fires, it's treated as a fatal error requiring process abort
3. Rationale: Deadlocks could leave mutexes locked, making further testing unreliable
4. The alarm is cancelled with `alarm(0)` after successful test completion

**Sources:** [clients/common/gtest_helpers.cpp:154-161](), [clients/common/gtest_helpers.cpp:189-218]()

## Thread and Stream Management

The infrastructure supports multi-threaded and multi-stream testing for concurrency validation.

```mermaid
graph TD
    subgraph "Thread Pool"
        ThreadPool["thread_pool<br/>rocblas_test.cpp:63"]
        Workers["Worker threads<br/>hardware_concurrency()"]
        WorkQueue["m_work_queue<br/>function, promise pairs"]
        
        ThreadPool --> Workers
        ThreadPool --> WorkQueue
        Workers --> WorkerThread["worker_thread()<br/>Consume tasks from queue"]
    end
    
    subgraph "Stream Pool"
        StreamPool["stream_pool<br/>rocblas_test.cpp:91"]
        DeviceStreams["m_streams<br/>vector<vector<hipStream_t>>"]
        
        StreamPool --> DeviceStreams
        DeviceStreams --> PerDevice["Streams per device"]
    end
    
    subgraph "Test Execution"
        TestMacro["RUN_TEST_ON_THREADS_STREAMS<br/>rocblas_test.hpp:223"]
        CheckDevices["Check available devices<br/>hipGetDeviceCount()"]
        CheckHMM["Check HMM support<br/>if arg.HMM"]
        ResetPools["g_stream_pool.reset()<br/>devices, streams"]
        
        TestMacro --> CheckDevices
        CheckDevices --> CheckHMM
        CheckHMM --> ResetPools
        ResetPools --> ThreadBranch{arg.threads > 0?}
        
        ThreadBranch -->|Yes| LaunchThreads["LAUNCH_TEST_ON_THREADS<br/>Thread pool execution"]
        ThreadBranch -->|No| LaunchStreams["LAUNCH_TEST_ON_STREAMS<br/>Single-threaded"]
        
        LaunchThreads --> ThreadPool
        LaunchStreams --> StreamPool
    end
```

**Sources:** [clients/gtest/rocblas_test.cpp:45-156](), [clients/include/rocblas_test.hpp:223-260]()

### Thread Pool Implementation

The global `thread_pool` manages concurrent test execution:

- **Worker Threads** - Created based on `std::thread::hardware_concurrency()`
- **Work Queue** - Thread-safe queue of `(function, promise)` pairs
- **Submission** - `submit()` method adds tasks and notifies workers via condition variable
- **Synchronization** - Each task has an associated `std::promise<void>` for completion signaling

When `RUN_TEST_ON_THREADS_STREAMS` detects `arg.threads > 0`, it submits the test function to the thread pool multiple times, with each execution using different streams.

**Sources:** [clients/gtest/rocblas_test.cpp:45-86]()

### Stream Pool Implementation

The global `stream_pool` manages HIP streams for asynchronous testing:

- **Organization** - Two-level structure: `vector<vector<hipStream_t>>`
  - Outer vector: One entry per device
  - Inner vector: Multiple streams per device
- **Reset** - `reset(numDevices, numStreams)` destroys old streams and creates new ones
- **Access** - `operator[](deviceId)` returns the vector of streams for that device
- **Callback** - Tests can set `t_set_stream_callback` to customize stream assignment to handles

**Sources:** [clients/gtest/rocblas_test.cpp:91-112](), [clients/gtest/rocblas_test.cpp:120-156]()

## Test Naming and Organization

The test naming system generates unique, readable names for each parameter combination.

```mermaid
graph LR
    Arguments["Arguments object<br/>From YAML"] --> NameSuffix["TEST::name_suffix(arg)"]
    NameSuffix --> RocBLAS_TestName["RocBLAS_TestName~TEST~"]
    
    RocBLAS_TestName --> StreamOps["operator<< for each param"]
    StreamOps --> Normalize["Normalization"]
    
    Normalize --> RemoveTrailing["Remove trailing '_'"]
    Normalize --> ReplaceChars["Replace non-alphanumeric<br/>- to 'n', . to 'p'"]
    Normalize --> ComplexFormat["(A,B) to ArBi"]
    
    Normalize --> Deduplicate["Check table for duplicates"]
    Deduplicate --> HasDuplicate{Duplicate?}
    HasDuplicate -->|Yes| AppendSuffix["Append _t{counter}"]
    HasDuplicate -->|No| Return["Return name"]
    
    AppendSuffix --> Return
```

The `RocBLAS_TestName` class template maintains a static hash table per test class to track duplicate names and append numeric suffixes when parameters collide.

**Sources:** [clients/include/rocblas_test.hpp:302-347](), [clients/gtest/rocblas_test.cpp:159-201]()

### Category-Based Filtering

Tests are organized into categories defined in YAML:

- `quick` - Fast smoke tests
- `pre_checkin` - Standard pre-commit validation
- `nightly` - Extensive nightly regression tests
- `multi_gpu` - Multi-GPU specific tests
- `HMM` - Heterogeneous Memory Management tests
- `known_bug` - Tests documenting known issues

The `match_test_category()` function processes `arg.known_bug_platforms`, checking if the current GPU architecture matches any platform in the comma/space-separated list. If matched, the test is automatically recategorized as `"known_bug"`.

**Sources:** [clients/gtest/rocblas_test.cpp:203-281]()

## Validation Infrastructure

Tests validate rocBLAS results against reference implementations from CBLAS.

```mermaid
graph TD
    TestFunc["testing_function<T>(arg)"] --> AllocateHost["Allocate host vectors<br/>hA, hB, hC, hD"]
    AllocateHost --> AllocateDevice["Allocate device memory<br/>dA, dB, dC, dD"]
    AllocateDevice --> Initialize["Initialize test data<br/>Random or special values"]
    
    Initialize --> CopyToDevice["Copy host to device<br/>hipMemcpy()"]
    CopyToDevice --> CreateHandle["rocblas_create_handle()"]
    CreateHandle --> CallRocBLAS["rocblas_function()<br/>Execute on GPU"]
    
    CallRocBLAS --> CopyToHost["Copy device to host<br/>hipMemcpy()"]
    CopyToHost --> CallCBLAS["ref_function()<br/>cblas_interface.cpp"]
    
    CallCBLAS --> Compare["Validation"]
    Compare --> UnitCheck["unit_check_general()<br/>Exact comparison"]
    Compare --> NormCheck["norm_check_general()<br/>Relative error"]
    
    UnitCheck --> Report{Pass?}
    NormCheck --> Report
    Report -->|Fail| AssertFail["EXPECT/ASSERT macros<br/>GTest failure"]
    Report -->|Pass| AssertSuccess["Continue"]
```

**Sources:** [clients/common/cblas_interface.cpp:1-2677]()

### CBLAS Reference Implementation

The `cblas_interface.cpp` file provides CPU reference implementations for validation:

| Function Pattern | Purpose | Example |
|------------------|---------|---------|
| `ref_nrm2<T>()` | Vector 2-norm | Float uses double precision internally |
| `ref_scal<T>()` | Vector scaling | Custom implementation (not BLIS) to match rocBLAS NaN behavior |
| `ref_dot<T>()` | Dot product | Half/bfloat16 promoted to float |
| `ref_gemv<Ti,To,Ta>()` | Matrix-vector | Mixed precision support |
| `ref_gemm<Ti,To,Tc>()` | Matrix-matrix | Small sizes use custom implementation to avoid BLIS bugs |

**Key Design Decisions:**

1. **Precision Promotion** - Half and bfloat16 operations often promoted to float for accuracy
2. **NaN Handling** - Custom `ref_scal()` matches rocBLAS behavior when alpha=0 and x contains NaNs (produces NaN, not zero)
3. **Small Size Fallback** - For GEMM with dimensions ≤600, uses `small_gemm()` to avoid random NaN issues in BLIS
4. **OpenMP** - Many reference functions use `#pragma omp parallel for` for performance

**Sources:** [clients/common/cblas_interface.cpp:36-1677]()

### Validation Macros

The testing infrastructure provides macros for common validation patterns:

| Macro | Purpose | Behavior on Failure |
|-------|---------|---------------------|
| `CHECK_HIP_ERROR()` | Validate HIP calls | Fail test with error message |
| `CHECK_DEVICE_ALLOCATION()` | Check device memory allocation | Skip test if out of memory, fail otherwise |
| `EXPECT_ROCBLAS_STATUS()` | Verify rocBLAS return status | Catch signals, compare status, assert match |
| `CHECK_ROCBLAS_ERROR()` | Verify success status | Equivalent to `EXPECT_ROCBLAS_STATUS(..., rocblas_status_success)` |
| `CHECK_ALLOC_QUERY()` | Verify allocation query | Check for `size_increased` or `size_unchanged` |

**Sources:** [clients/include/rocblas_test.hpp:59-158]()

## Solution Query Testing

The infrastructure includes special support for testing solution selection APIs.

```mermaid
graph TD
    TestFunc["testing_gemm_ex_get_solutions()"] --> BadArgs["Test nullptr arguments<br/>Expect invalid_pointer"]
    BadArgs --> GetSize["Get solution count<br/>list_array=nullptr"]
    
    GetSize --> CheckZero{size == 0?}
    CheckZero -->|Yes| Skip["GTEST_SKIP()<br/>No solutions available"]
    CheckZero -->|No| AllocArray["Allocate solution array<br/>size * 2"]
    
    AllocArray --> TestSubset["Get subset of solutions<br/>size_small = size / 2"]
    TestSubset --> VerifyPadding["Verify ary[size_small] == 0"]
    
    VerifyPadding --> GetFull["Get full solution list<br/>size_large = size * 2"]
    GetFull --> VerifyPad1["Verify ary[size] == 0"]
    VerifyPad1 --> VerifyPad2["Verify ary[size_large-1] == 0"]
    
    VerifyPad2 --> TestEach["For each solution index"]
    TestEach --> CheckSolution["Call gemm_ex with<br/>rocblas_gemm_flags_check_solution_index"]
    CheckSolution --> ExpectSuccess["Expect success<br/>or skip if invalid"]
    
    ExpectSuccess --> TestDefaults["Test default solutions<br/>index 0, -1"]
    TestDefaults --> GetByType["Get solutions by type<br/>gemm_ex_get_solutions_by_type()"]
    
    GetByType --> SortUnique["sorted_unique_solutions()<br/>Remove 0, -1, sort, unique"]
    SortUnique --> CheckSubset["Verify ary is subset of ary_type"]
```

**Sources:** [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp:28-186]()

### Solution Index Constants

The solution selection system uses special index values:

| Constant | Value | Meaning |
|----------|-------|---------|
| `c_rocblas_default_solution` | 0 | Use default/heuristic solution |
| `c_rocblas_source_solution` | -2 | Use rocBLAS source implementation |
| `c_rocblas_bad_solution_index` | 0x7fffffff | Invalid/unavailable solution marker |

Positive indices refer to backend-specific solutions (Tensile or hipBLASLt, 1-indexed). The testing validates that:

1. All returned solution indices can be used successfully
2. Default solutions (0, -1) always work
3. Solutions returned by type queries are a superset of problem-specific solutions

**Sources:** [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp:1-202](), [library/src/include/definitions.hpp:31-34]()

## Integration Example: Multiheaded Testing

The multiheaded test demonstrates integration of all infrastructure components for concurrent execution.

```mermaid
graph TD
    Test["multiheaded test"] --> CheckInit{Tensile<br/>initialized?}
    CheckInit -->|Yes| Fail["FAIL: Not first test"]
    CheckInit -->|No| ParallelInit["rocblas_parallel_initialize(count)"]
    
    ParallelInit --> CreateThreads["Create thread array<br/>count threads"]
    CreateThreads --> Launch["For each device ID"]
    Launch --> ThreadFunc["thread[id] = std::thread(thread_function)"]
    
    ThreadFunc --> SetDevice["hipSetDevice(id)"]
    SetDevice --> AllocMem["Allocate matrices<br/>A, B, C on device"]
    AllocMem --> CreateHandle["rocblas_create_handle()"]
    CreateHandle --> Sgemm["rocblas_sgemm()"]
    
    Sgemm --> CopyBack["Copy result to host"]
    CopyBack --> RefCompute["mat_mat_mult()<br/>CPU reference"]
    RefCompute --> CheckError["Compare results<br/>max_relative_error"]
    CheckError --> CleanupThread["Free device memory<br/>Destroy handle"]
    
    CleanupThread --> Join["Join all threads<br/>Wait for completion"]
    Join --> Success["Test complete"]
```

This test verifies that rocBLAS can safely initialize Tensile concurrently across multiple devices, which is critical for multi-GPU applications.

**Sources:** [clients/gtest/multiheaded_gtest.cpp:66-201]()

---

**Page Sources:**
- [clients/gtest/rocblas_gtest_main.cpp]()
- [clients/include/rocblas_test.hpp]()
- [clients/gtest/rocblas_test.cpp]()
- [clients/common/gtest_helpers.cpp]()
- [clients/include/gtest_helpers.hpp]()
- [clients/common/cblas_interface.cpp]()
- [clients/gtest/get_solutions_gtest.yaml]()
- [clients/gtest/multiheaded_gtest.cpp]()
- [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp]()
- [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp]()
- [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp]()

---

# Page: Reference Implementation and Validation

# Reference Implementation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/benchmarks/client.cpp](clients/benchmarks/client.cpp)
- [clients/common/cblas_interface.cpp](clients/common/cblas_interface.cpp)
- [clients/common/rocblas_arguments.cpp](clients/common/rocblas_arguments.cpp)
- [clients/common/rocblas_gentest.py](clients/common/rocblas_gentest.py)
- [clients/common/rocblas_parse_data.cpp](clients/common/rocblas_parse_data.cpp)
- [clients/gtest/blas1_gtest.yaml](clients/gtest/blas1_gtest.yaml)
- [clients/gtest/rocblas_gtest.yaml](clients/gtest/rocblas_gtest.yaml)
- [clients/include/cblas_interface.hpp](clients/include/cblas_interface.hpp)
- [clients/include/flops.hpp](clients/include/flops.hpp)
- [clients/include/rocblas.hpp](clients/include/rocblas.hpp)
- [clients/include/rocblas_arguments.hpp](clients/include/rocblas_arguments.hpp)
- [clients/include/rocblas_common.yaml](clients/include/rocblas_common.yaml)
- [clients/include/rocblas_data.hpp](clients/include/rocblas_data.hpp)
- [clients/include/rocblas_template.yaml](clients/include/rocblas_template.yaml)
- [clients/include/testing_ostream_threadsafety.hpp](clients/include/testing_ostream_threadsafety.hpp)
- [clients/include/type_dispatch.hpp](clients/include/type_dispatch.hpp)
- [library/src/include/rocblas_ostream.hpp](library/src/include/rocblas_ostream.hpp)
- [library/src/include/tuple_helper.hpp](library/src/include/tuple_helper.hpp)
- [library/src/rocblas_ostream.cpp](library/src/rocblas_ostream.cpp)

</details>



## Purpose and Scope

This document describes the reference implementation and validation infrastructure used by rocBLAS to verify correctness of GPU-accelerated BLAS operations. The testing framework executes each rocBLAS function on the GPU and compares results against CPU-based reference implementations to ensure numerical accuracy.

For information about the overall testing framework architecture and test execution, see [Testing Framework](#9). For details on YAML test configuration and test data generation, see [YAML Test Configuration](#9.1). For Google Test infrastructure and test dispatch, see [Google Test Infrastructure](#9.2). For performance measurement and benchmarking, see [Benchmarking and Performance Measurement](#9.4).

## Reference Implementation Architecture

The rocBLAS testing infrastructure uses CBLAS (C interface to BLAS) as the ground truth reference implementation. Each rocBLAS operation is executed on both GPU (via rocBLAS) and CPU (via CBLAS), with results compared to validate correctness. This dual-execution model ensures that rocBLAS produces numerically correct results across all supported data types and operation modes.

```mermaid
graph TD
    TestCase["Test Case Execution"]
    AllocMem["Allocate Memory<br/>Host & Device"]
    InitData["Initialize Input Data<br/>Random or Specified"]
    
    ExecRocBLAS["Execute rocBLAS<br/>GPU Operation"]
    CopyToHost["Copy GPU Results<br/>to Host Memory"]
    
    ExecCBLAS["Execute CBLAS<br/>Reference Implementation"]
    
    Compare["Compare Results<br/>unit_check or norm_check"]
    Report["Report Pass/Fail"]
    
    TestCase --> AllocMem
    AllocMem --> InitData
    InitData --> ExecRocBLAS
    InitData --> ExecCBLAS
    ExecRocBLAS --> CopyToHost
    CopyToHost --> Compare
    ExecCBLAS --> Compare
    Compare --> Report
```

**Sources:** [clients/benchmarks/client.cpp:1-131](), [clients/common/cblas_interface.cpp:1-50]()

## CBLAS Reference Interface

The reference implementation layer provides wrappers around standard CBLAS functions, with specialized handling for data types not natively supported by CBLAS. All reference functions follow the naming convention `ref_<operation>` and are templated to support multiple data types.

### Standard Type Reference Functions

For standard floating-point types (`float`, `double`, `rocblas_float_complex`, `rocblas_double_complex`), reference implementations directly invoke CBLAS functions:

| Operation | Float | Double | Complex Float | Complex Double |
|-----------|-------|--------|---------------|----------------|
| **BLAS 1** |
| `asum` | `cblas_sasum` | `cblas_dasum` | `cblas_scasum` | `cblas_dzasum` |
| `axpy` | `cblas_saxpy` | `cblas_daxpy` | `cblas_caxpy` | `cblas_zaxpy` |
| `copy` | `cblas_scopy` | `cblas_dcopy` | `cblas_ccopy` | `cblas_zcopy` |
| `dot` | `cblas_sdot` | `cblas_ddot` | `cblas_cdotu` | `cblas_zdotu` |
| `dotc` | - | - | `cblas_cdotc` | `cblas_zdotc` |
| `iamax` | `cblas_isamax` | `cblas_idamax` | `cblas_icamax` | `cblas_izamax` |
| `nrm2` | `cblas_snrm2` | `cblas_dnrm2` | `cblas_scnrm2` | `cblas_dznrm2` |
| `rot` | `cblas_srot` | `cblas_drot` | `cblas_crot` | `cblas_zrot` |
| `scal` | Custom | Custom | Custom | Custom |
| **BLAS 2** |
| `gemv` | `cblas_sgemv` | `cblas_dgemv` | `cblas_cgemv` | `cblas_zgemv` |
| `ger` | `cblas_sger` | `cblas_dger` | `cblas_cgeru`/`cblas_cgerc` | `cblas_zgeru`/`cblas_zgerc` |
| `trsv` | `cblas_strsv` | `cblas_dtrsv` | `cblas_ctrsv` | `cblas_ztrsv` |
| **BLAS 3** |
| `gemm` | `cblas_sgemm` | `cblas_dgemm` | `cblas_cgemm` | `cblas_zgemm` |
| `trsm` | `cblas_strsm` | `cblas_dtrsm` | `cblas_ctrsm` | `cblas_ztrsm` |

**Sources:** [clients/include/cblas_interface.hpp:40-90](), [clients/include/cblas_interface.hpp:162-177]()

### Custom Reference Implementations

Several operations require custom CPU implementations because CBLAS behavior differs from rocBLAS requirements or because CBLAS lacks support:

#### SCAL Operation

The `ref_scal` function uses a custom implementation instead of BLIS `scal` because of different behavior when `alpha == 0` and input vector `x` contains NaN values:
- **BLIS behavior:** Produces zeros in output
- **rocBLAS/cuBLAS/MAGMA behavior:** Preserves NaN values in output
- **Reference implementation:** Matches rocBLAS behavior

```mermaid
graph LR
    Input["Input: n, alpha, x, incx"]
    CheckIncx{"incx == 1?"}
    ParallelLoop["Parallel Loop<br/>x[i] = alpha * x[i]"]
    StridedLoop["Strided Loop<br/>x[i*incx] = alpha * x[i*incx]"]
    
    Input --> CheckIncx
    CheckIncx -->|"Yes"| ParallelLoop
    CheckIncx -->|"No"| StridedLoop
```

**Sources:** [clients/common/cblas_interface.cpp:120-161](), [clients/common/cblas_interface.cpp:164-188]()

#### ASUM for Float

The `ref_asum<float>` uses a custom block-based summation algorithm to reduce rounding errors for large vector sizes (64-bit `n`):

```mermaid
graph TD
    Input["Input: n, x, incx"]
    ComputeBlocks["Compute blocks<br/>block_size = 1024*512<br/>blocks = (n-1)/block_size + 1"]
    InitSum["sum = 0"]
    BlockLoop["For each block b"]
    PartialSum["partial_sum = 0"]
    InnerLoop["For i in block:<br/>partial_sum += |x[idx*incx]|"]
    AddPartial["sum += partial_sum"]
    Done["result = sum"]
    
    Input --> ComputeBlocks
    ComputeBlocks --> InitSum
    InitSum --> BlockLoop
    BlockLoop --> PartialSum
    PartialSum --> InnerLoop
    InnerLoop --> AddPartial
    AddPartial --> BlockLoop
    BlockLoop --> Done
```

**Sources:** [clients/common/cblas_interface.cpp:97-118]()

### Half-Precision and BFloat16 Reference Implementations

Since CBLAS does not natively support `rocblas_half` or `rocblas_bfloat16`, reference functions convert to higher precision for computation:

```mermaid
graph TD
    HalfInput["Half/BFloat16 Input"]
    ConvertToFloat["Convert to Float<br/>host_vector&lt;float&gt;"]
    CallCBLAS["Execute CBLAS Float Operation"]
    ConvertBack["Convert Result Back<br/>to Half/BFloat16"]
    Output["Half/BFloat16 Output"]
    
    HalfInput --> ConvertToFloat
    ConvertToFloat --> CallCBLAS
    CallCBLAS --> ConvertBack
    ConvertBack --> Output
```

#### NRM2 for Half/BFloat16

```cpp
// Implementation converts to float for computation
template <>
void ref_nrm2<rocblas_half>(int64_t n, const rocblas_half* x, 
                            int64_t incx, rocblas_half* result)
{
    host_vector<float> x_float(n * incx);
    for(size_t i = 0; i < n; i++)
        x_float[i * incx] = x[i * incx];
    *result = rocblas_half(cblas_snrm2(n, x_float, incx));
}
```

**Sources:** [clients/common/cblas_interface.cpp:50-61](), [clients/common/cblas_interface.cpp:64-78]()

#### GEMV for Half/BFloat16

GEMV supports mixed-precision modes with half/bfloat16 inputs and float or half/bfloat16 outputs:

```mermaid
graph TD
    Input["GEMV Input<br/>Ti = half/bfloat16<br/>To = half/bfloat16 or float<br/>Ta = float"]
    ConvertA["Convert Matrix A<br/>to float"]
    ConvertX["Convert Vector x<br/>to float"]
    CheckOutputType{"Output Type?"}
    ConvertY["Convert Vector y<br/>to float"]
    CallCBLAS["cblas_sgemv"]
    ConvertBack["Convert result<br/>to half/bfloat16"]
    DirectOutput["Use float output<br/>directly"]
    
    Input --> ConvertA
    ConvertA --> ConvertX
    ConvertX --> CheckOutputType
    CheckOutputType -->|"half/bfloat16"| ConvertY
    CheckOutputType -->|"float"| CallCBLAS
    ConvertY --> CallCBLAS
    CallCBLAS --> ConvertBack
    CallCBLAS --> DirectOutput
```

**Sources:** [clients/common/cblas_interface.cpp:402-506]()

#### DOT for Half/BFloat16

The DOT reference for half-precision types uses float accumulation to match rocBLAS behavior:

```cpp
template <>
void ref_dot<>(int64_t n, const rocblas_half* x, int64_t incx, 
               const rocblas_half* y, int64_t incy, rocblas_half* result)
{
    int64_t ix = incx >= 0 ? 0 : (1 - n) * incx;
    int64_t iy = incy >= 0 ? 0 : (1 - n) * incy;
    float r = 0.0f;
    for(int64_t i = 0; i < n; i++)
    {
        r += float(x[ix]) * float(y[iy]);
        ix += incx;
        iy += incy;
    }
    *result = rocblas_half(r);
}
```

**Sources:** [clients/common/cblas_interface.cpp:209-228](), [clients/common/cblas_interface.cpp:231-250]()

## Validation Methodology

The rocBLAS testing infrastructure provides multiple validation strategies to accommodate different numerical characteristics of BLAS operations.

### Validation Function Types

```mermaid
graph TD
    ValidationEntry["Validation Entry Point"]
    CheckType{"Validation Type?"}
    
    UnitCheck["unit_check_general<br/>Element-wise comparison<br/>with absolute/relative tolerance"]
    NormCheck["norm_check_general<br/>Norm-based comparison<br/>||A - B|| / ||A||"]
    
    ComputeTolerance["Compute Tolerance<br/>Based on data type,<br/>operation, problem size"]
    
    CompareElements["Compare each element:<br/>|gpu[i] - cpu[i]|<br/>≤ tolerance"]
    ComputeNorm["Compute matrix/vector norm<br/>and difference norm"]
    
    ReportPass["Report PASS"]
    ReportFail["Report FAIL<br/>with details"]
    
    ValidationEntry --> CheckType
    CheckType -->|"unit_check"| UnitCheck
    CheckType -->|"norm_check"| NormCheck
    
    UnitCheck --> ComputeTolerance
    NormCheck --> ComputeTolerance
    
    ComputeTolerance --> CompareElements
    ComputeTolerance --> ComputeNorm
    
    CompareElements --> ReportPass
    CompareElements --> ReportFail
    ComputeNorm --> ReportPass
    ComputeNorm --> ReportFail
```

**Sources:** [clients/include/rocblas_arguments.hpp:164-167]()

### Unit Check Validation

The `unit_check_general` function performs element-wise comparison between GPU and CPU results. It is suitable for operations where exact or near-exact agreement is expected.

**Validation Formula:**
```
For each element i:
  error = |result_gpu[i] - result_cpu[i]|
  if (error > tolerance):
    FAIL
```

**Tolerance Computation:**
- **Absolute tolerance:** Used for values near zero
- **Relative tolerance:** Scaled by magnitude of reference value
- **Data type dependent:** Half-precision has larger tolerance than double

**Use Cases:**
- Level 1 BLAS operations (scal, copy, axpy)
- Level 2 BLAS with small matrices
- Operations with predictable error accumulation

**Sources:** [clients/include/rocblas_arguments.hpp:164-165]()

### Norm Check Validation

The `norm_check_general` function computes the relative error between result matrices/vectors using norms. It is suitable for operations where accumulated rounding errors are expected.

**Validation Formula:**
```
error_norm = ||result_gpu - result_cpu|| / ||result_cpu||
if (error_norm > tolerance):
  FAIL
```

**Norm Types:**
- **Frobenius norm:** For matrices (GEMM, TRSM)
- **L2 norm:** For vectors (GEMV, DOT)
- **Infinity norm:** For worst-case error analysis

**Tolerance Scaling:**
```
tolerance = base_tolerance * sqrt(problem_size) * machine_epsilon
```

**Use Cases:**
- Level 3 BLAS operations (GEMM, TRSM, SYRK)
- Large matrix operations
- Operations with significant error accumulation

**Sources:** [clients/include/rocblas_arguments.hpp:164-167]()

### Arguments Structure for Validation Control

The `Arguments` structure controls validation behavior through test configuration:

```mermaid
graph LR
    Arguments["Arguments Structure"]
    
    ValidationFlags["Validation Flags"]
    unit_check["unit_check: bool"]
    norm_check["norm_check: bool"]
    timing["timing: bool"]
    
    NumericalParams["Numerical Parameters"]
    alpha["alpha/alphai: double"]
    beta["beta/betai: double"]
    initialization["initialization: enum"]
    
    TestControl["Test Control"]
    iters["iters: iterations"]
    cold_iters["cold_iters: warmup"]
    repeatability["repeatability_check: bool"]
    
    Arguments --> ValidationFlags
    Arguments --> NumericalParams
    Arguments --> TestControl
    
    ValidationFlags --> unit_check
    ValidationFlags --> norm_check
    ValidationFlags --> timing
    
    NumericalParams --> alpha
    NumericalParams --> beta
    NumericalParams --> initialization
    
    TestControl --> iters
    TestControl --> cold_iters
    TestControl --> repeatability
```

**Sources:** [clients/include/rocblas_arguments.hpp:70-190]()

## Testing Function Architecture

Each BLAS operation has a corresponding `testing_<operation>` function that orchestrates the validation process. These functions follow a common pattern:

```mermaid
graph TD
    TestEntry["testing_&lt;operation&gt;&lt;T&gt;<br/>(const Arguments& arg)"]
    
    ArgExtract["Extract Arguments<br/>M, N, K, alpha, beta, etc."]
    
    AllocHost["Allocate Host Memory<br/>host_vector&lt;T&gt;"]
    AllocDevice["Allocate Device Memory<br/>device_vector&lt;T&gt;"]
    
    InitData["Initialize Input Data<br/>rocblas_init_matrix/vector"]
    
    CopyToDevice["Copy Input to Device<br/>hipMemcpy"]
    
    WarmupIters["Warmup Iterations<br/>cold_iters"]
    
    CheckUnitCheck{"unit_check<br/>enabled?"}
    
    ExecRocBLAS["Execute rocblas_&lt;operation&gt;<br/>on GPU"]
    CopyFromDevice["Copy Result from Device"]
    
    ExecReference["Execute ref_&lt;operation&gt;<br/>on CPU"]
    
    UnitCheckCall["unit_check_general<br/>(gpu_result, cpu_result)"]
    
    CheckNormCheck{"norm_check<br/>enabled?"}
    NormCheckCall["norm_check_general<br/>(gpu_result, cpu_result)"]
    
    CheckTiming{"timing<br/>enabled?"}
    BenchmarkLoop["Performance Benchmark Loop<br/>hipEventRecord timing"]
    ReportPerf["Report GFLOPS<br/>flops.hpp calculations"]
    
    TestEntry --> ArgExtract
    ArgExtract --> AllocHost
    AllocHost --> AllocDevice
    AllocDevice --> InitData
    InitData --> CopyToDevice
    CopyToDevice --> WarmupIters
    WarmupIters --> CheckUnitCheck
    
    CheckUnitCheck -->|"Yes"| ExecRocBLAS
    CheckUnitCheck -->|"No"| CheckNormCheck
    ExecRocBLAS --> CopyFromDevice
    CopyFromDevice --> ExecReference
    ExecReference --> UnitCheckCall
    UnitCheckCall --> CheckNormCheck
    
    CheckNormCheck -->|"Yes"| NormCheckCall
    CheckNormCheck -->|"No"| CheckTiming
    NormCheckCall --> CheckTiming
    
    CheckTiming -->|"Yes"| BenchmarkLoop
    CheckTiming -->|"No"| Done["Complete"]
    BenchmarkLoop --> ReportPerf
    ReportPerf --> Done
```

**Sources:** [clients/benchmarks/client.cpp:124-131]()

### Type Dispatch for Reference Functions

The testing framework uses template specialization to dispatch to appropriate reference implementations based on data types:

```mermaid
graph TD
    Dispatch["rocblas_simple_dispatch&lt;TEST&gt;"]
    
    CheckType{"arg.a_type"}
    
    F16["TEST&lt;rocblas_half&gt;"]
    BF16["TEST&lt;rocblas_bfloat16&gt;"]
    F32["TEST&lt;float&gt;"]
    F64["TEST&lt;double&gt;"]
    CF32["TEST&lt;rocblas_float_complex&gt;"]
    CF64["TEST&lt;rocblas_double_complex&gt;"]
    Invalid["TEST&lt;void&gt;<br/>Invalid test case"]
    
    RefF16["ref_operation&lt;rocblas_half&gt;<br/>Converts to float"]
    RefBF16["ref_operation&lt;rocblas_bfloat16&gt;<br/>Converts to float"]
    RefF32["ref_operation&lt;float&gt;<br/>Direct CBLAS call"]
    RefF64["ref_operation&lt;double&gt;<br/>Direct CBLAS call"]
    RefCF32["ref_operation&lt;rocblas_float_complex&gt;<br/>Direct CBLAS call"]
    RefCF64["ref_operation&lt;rocblas_double_complex&gt;<br/>Direct CBLAS call"]
    
    Dispatch --> CheckType
    CheckType -->|"f16_r"| F16
    CheckType -->|"bf16_r"| BF16
    CheckType -->|"f32_r"| F32
    CheckType -->|"f64_r"| F64
    CheckType -->|"f32_c"| CF32
    CheckType -->|"f64_c"| CF64
    CheckType -->|"other"| Invalid
    
    F16 --> RefF16
    BF16 --> RefBF16
    F32 --> RefF32
    F64 --> RefF64
    CF32 --> RefCF32
    CF64 --> RefCF64
```

**Sources:** [clients/include/type_dispatch.hpp:88-110]()

## Special Validation Cases

### Complex Number Validation

Complex number validation requires special handling due to CBLAS storage format:

```mermaid
graph LR
    RocBLASComplex["rocBLAS Complex<br/>rocblas_float_complex<br/>rocblas_double_complex"]
    
    CBLASComplex["CBLAS Complex<br/>void* pointer<br/>to packed real/imag"]
    
    Reinterpret["Reinterpret Cast<br/>in reference calls"]
    
    Validation["Validation<br/>Compare real and<br/>imaginary parts separately"]
    
    RocBLASComplex --> Reinterpret
    Reinterpret --> CBLASComplex
    CBLASComplex --> Validation
```

**DOTC Conjugate Validation:**
The `dotc` operation conjugates the first operand. Reference implementation validates this behavior:

```cpp
template <>
void ref_dotc<>(int64_t n, const rocblas_float_complex* x, int64_t incx,
                const rocblas_float_complex* y, int64_t incy, 
                rocblas_float_complex* result)
{
    cblas_cdotc_sub(n, x, incx, y, incy, result);
}
```

**Sources:** [clients/common/cblas_interface.cpp:252-271](), [clients/include/cblas_interface.hpp:180-241]()

### NaN and Infinity Handling

Special validation is required for operations that may produce or consume NaN/Inf values:

```mermaid
graph TD
    Input["Input with NaN/Inf"]
    CheckAlpha{"alpha == 0?"}
    
    ScalZero["SCAL with alpha=0<br/>Should preserve NaN"]
    ScalNonZero["SCAL with alpha≠0<br/>Should propagate NaN"]
    
    ValidateNaN["Validate NaN preservation<br/>Check bit patterns match"]
    ValidateValue["Validate standard<br/>numeric comparison"]
    
    Input --> CheckAlpha
    CheckAlpha -->|"Yes"| ScalZero
    CheckAlpha -->|"No"| ScalNonZero
    ScalZero --> ValidateNaN
    ScalNonZero --> ValidateValue
```

**NaN Test Configuration:**
Test YAML files include specific test cases with `alpha: .NaN` to verify NaN handling:

```yaml
- &blas1_nan_common_args
  N: [ 5 ]
  batch_count: [ 3 ]
  incx: [ 1, 2 ]
  incy: [ 2, 1 ]
  alpha: .NaN
  stride_scale: [ 1 ]
```

**Sources:** [clients/include/rocblas_common.yaml:424-430](), [clients/common/cblas_interface.cpp:120-161]()

### Repeatability Validation

Repeatability checks verify that operations produce identical results across multiple executions:

```mermaid
graph TD
    RepeatTest["Repeatability Test<br/>repeatability_check = true"]
    
    FirstExec["Execute Operation<br/>First time"]
    SaveResult["Save First Result"]
    
    Loop["Loop for N iterations<br/>iters = 5"]
    SubsequentExec["Execute Operation<br/>Again"]
    ExactCompare["Exact Bit-wise<br/>Comparison"]
    
    CheckMatch{"Results<br/>Identical?"}
    Pass["PASS: Deterministic"]
    Fail["FAIL: Non-deterministic"]
    
    RepeatTest --> FirstExec
    FirstExec --> SaveResult
    SaveResult --> Loop
    Loop --> SubsequentExec
    SubsequentExec --> ExactCompare
    ExactCompare --> CheckMatch
    CheckMatch -->|"Yes"| Loop
    CheckMatch -->|"No"| Fail
    Loop -->|"Complete"| Pass
```

**Repeatability Configuration:**
```yaml
- &blas1_repeatability_common_args
  N: [ -1, 0, 5, 10, 500, 1000, 1024, 1025, 7111, 10000, 33792 ]
  incx_incy: *blas1_repeatability_incx_incy
  batch_count: [2]
  stride_scale: [ 1 ]
  alpha:  0.5
  beta:  0.5
  initialization: hpl
  iters: 5
  pointer_mode_host: false
  devices: 4
  repeatability_check: true
  atomics_mode: 0
```

**Sources:** [clients/include/rocblas_common.yaml:441-458](), [clients/include/rocblas_arguments.hpp:182]()

### Multi-GPU Validation

Multi-GPU tests verify correct operation across multiple devices:

```mermaid
graph TD
    MultiGPU["Multi-GPU Test<br/>devices = 4"]
    
    InitDevices["Initialize All Devices<br/>Create rocblas_handle per device"]
    
    DistributeData["Distribute Test Data<br/>Across Devices"]
    
    ParallelExec["Execute Operations<br/>in Parallel on All Devices"]
    
    GatherResults["Gather Results<br/>from All Devices"]
    
    CrossValidate["Cross-Validate Results<br/>All devices should match<br/>CPU reference"]
    
    MultiGPU --> InitDevices
    InitDevices --> DistributeData
    DistributeData --> ParallelExec
    ParallelExec --> GatherResults
    GatherResults --> CrossValidate
```

**Sources:** [clients/include/rocblas_arguments.hpp:136](), [clients/include/rocblas_common.yaml:455]()

## FLOP Counting for Performance Validation

The testing framework includes precise FLOP (floating-point operation) counting for performance validation. Each BLAS operation has a corresponding `<operation>_gflop_count` function that computes theoretical FLOP counts.

### FLOP Count Functions

```mermaid
graph TD
    FLOPCount["FLOP Count Functions<br/>flops.hpp"]
    
    BLAS1["BLAS Level 1"]
    axpy_flops["axpy_gflop_count<br/>2n operations"]
    dot_flops["dot_gflop_count<br/>2n operations"]
    scal_flops["scal_gflop_count<br/>n operations"]
    nrm2_flops["nrm2_gflop_count<br/>2n operations"]
    
    BLAS2["BLAS Level 2"]
    gemv_flops["gemv_gflop_count<br/>2mn + O(m or n)"]
    ger_flops["ger_gflop_count<br/>2mn"]
    trsv_flops["trsv_gflop_count<br/>n²"]
    
    BLAS3["BLAS Level 3"]
    gemm_flops["gemm_gflop_count<br/>2mnk + O(mn)"]
    trsm_flops["trsm_gflop_count<br/>Side dependent"]
    syrk_flops["syrk_gflop_count<br/>nk² + n²k"]
    
    FLOPCount --> BLAS1
    FLOPCount --> BLAS2
    FLOPCount --> BLAS3
    
    BLAS1 --> axpy_flops
    BLAS1 --> dot_flops
    BLAS1 --> scal_flops
    BLAS1 --> nrm2_flops
    
    BLAS2 --> gemv_flops
    BLAS2 --> ger_flops
    BLAS2 --> trsv_flops
    
    BLAS3 --> gemm_flops
    BLAS3 --> trsm_flops
    BLAS3 --> syrk_flops
```

**Sources:** [clients/include/flops.hpp:1-50]()

### Data Type-Specific FLOP Counts

Complex operations require different FLOP counts:

| Operation | Real Types | Complex Types |
|-----------|-----------|---------------|
| `axpy` | 2n | 8n (6 for multiply, 2 for add) |
| `dot` | 2n | 8n (6 for multiply, 2 for add) |
| `dotc` | 2n | 9n (8n for dot + n for conjugate) |
| `scal` | n | 6n (complex-complex multiply) |
| `nrm2` | 2n | 8n (6n for magnitude, 2n for sum) |
| `gemv` | 2mn + 2(m or n) | 8mn + 6(m or n) |
| `gemm` | 2mnk + 2mn | 8mnk + 8mn |

**Example FLOP Count Specializations:**
```cpp
// Real type: 2 FLOPs per element
template <typename T>
constexpr double axpy_gflop_count(int64_t n)
{
    return (2.0 * n) / 1e9;
}

// Complex type: 8 FLOPs per element (6 for multiply, 2 for add)
template <>
constexpr double axpy_gflop_count<rocblas_float_complex>(int64_t n)
{
    return (8.0 * n) / 1e9;
}
```

**Sources:** [clients/include/flops.hpp:62-77](), [clients/include/flops.hpp:126-150]()

### GEMM FLOP Count Computation

GEMM FLOP counting includes both the matrix multiply and the accumulation:

```
FLOPS = 2 * M * N * K    (matrix multiply)
      + 2 * M * N        (beta scaling and accumulation)
```

For complex GEMM, each multiply requires 6 FLOPs and each add requires 2 FLOPs, resulting in 8× the real FLOP count.

**Sources:** [clients/include/flops.hpp:730-775]()

## Output and Reporting

The validation framework uses thread-safe output streams for reporting results:

```mermaid
graph TD
    Output["rocblas_internal_ostream"]
    
    StdOut["rocblas_cout<br/>Standard Output<br/>Thread-local"]
    StdErr["rocblas_cerr<br/>Error Output<br/>Thread-local"]
    FileOut["File Output<br/>Worker thread<br/>Atomic writes"]
    
    Format["Output Formats"]
    YAML["YAML Format<br/>m_yaml flag"]
    CSV["CSV Format<br/>m_csv flag"]
    Plain["Plain Text<br/>Default"]
    
    Output --> StdOut
    Output --> StdErr
    Output --> FileOut
    
    Output --> Format
    Format --> YAML
    Format --> CSV
    Format --> Plain
```

**Result Reporting Format:**
Each test result is formatted with key-value pairs showing test parameters and outcomes:
```
{ function: "gemm", transA: "N", transB: "N", M: 128, N: 128, K: 128, 
  alpha: 1.0, beta: 0.0, unit_check: 1, norm_check: 0, result: "PASS" }
```

**Sources:** [library/src/include/rocblas_ostream.hpp:60-254](), [clients/common/rocblas_arguments.cpp:210-229]()

## Summary of Reference Implementation Files

| File | Purpose |
|------|---------|
| `clients/common/cblas_interface.cpp` | CBLAS reference function implementations with special handling for half/bfloat16 |
| `clients/include/cblas_interface.hpp` | CBLAS reference function declarations and template specializations |
| `clients/include/flops.hpp` | FLOP counting functions for performance validation |
| `clients/include/rocblas_arguments.hpp` | Arguments structure defining test parameters and validation flags |
| `clients/benchmarks/client.cpp` | Test dispatch and execution framework for benchmarking and validation |

**Sources:** [clients/common/cblas_interface.cpp:1-22](), [clients/include/cblas_interface.hpp:1-23](), [clients/include/flops.hpp:1-32](), [clients/include/rocblas_arguments.hpp:1-22](), [clients/benchmarks/client.cpp:1-22]()

---

# Page: Benchmarking and Performance Measurement

# Benchmarking and Performance Measurement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/benchmarks/client.cpp](clients/benchmarks/client.cpp)
- [clients/common/rocblas_arguments.cpp](clients/common/rocblas_arguments.cpp)
- [clients/common/rocblas_gentest.py](clients/common/rocblas_gentest.py)
- [clients/common/rocblas_parse_data.cpp](clients/common/rocblas_parse_data.cpp)
- [clients/gtest/blas1_gtest.yaml](clients/gtest/blas1_gtest.yaml)
- [clients/gtest/rocblas_gtest.yaml](clients/gtest/rocblas_gtest.yaml)
- [clients/include/cblas_interface.hpp](clients/include/cblas_interface.hpp)
- [clients/include/flops.hpp](clients/include/flops.hpp)
- [clients/include/rocblas.hpp](clients/include/rocblas.hpp)
- [clients/include/rocblas_arguments.hpp](clients/include/rocblas_arguments.hpp)
- [clients/include/rocblas_common.yaml](clients/include/rocblas_common.yaml)
- [clients/include/rocblas_data.hpp](clients/include/rocblas_data.hpp)
- [clients/include/rocblas_template.yaml](clients/include/rocblas_template.yaml)
- [clients/include/testing_ostream_threadsafety.hpp](clients/include/testing_ostream_threadsafety.hpp)
- [clients/include/type_dispatch.hpp](clients/include/type_dispatch.hpp)
- [library/src/include/rocblas_ostream.hpp](library/src/include/rocblas_ostream.hpp)
- [library/src/include/tuple_helper.hpp](library/src/include/tuple_helper.hpp)
- [library/src/rocblas_ostream.cpp](library/src/rocblas_ostream.cpp)

</details>



## Purpose and Scope

This page documents the rocBLAS performance benchmarking infrastructure, which measures execution time and throughput (GFLOPS) for BLAS operations. The benchmarking system is implemented in the `rocblas-bench` executable and provides tools for performance characterization, regression testing, and optimization validation.

For correctness validation and unit testing, see [Reference Implementation and Validation](#9.3). For general test infrastructure and YAML test configuration, see [YAML Test Configuration](#9.1) and [Google Test Infrastructure](#9.2).

Sources: [clients/benchmarks/client.cpp:1-131]()

---

## rocblas-bench Architecture

The `rocblas-bench` executable provides a command-line interface for performance measurement. It accepts test parameters either from command-line arguments or YAML configuration files, dispatches tests through a type-based template system, and reports timing results and GFLOPS calculations.

```mermaid
graph TD
    CLI["Command-Line Arguments<br/>or YAML Data File"]
    Parser["Argument Parser<br/>rocblas_parse_data"]
    Args["Arguments Structure<br/>iters, cold_iters, timing"]
    
    Dispatch["Performance Dispatch<br/>perf_blas<T,U><br/>perf_gemm_ex<Ti,To,Tc>"]
    FuncMap["Function Map<br/>std::map<const char*, void(*)(const Arguments&)>"]
    
    TestFunc["Testing Function<br/>testing_gemm<T><br/>testing_axpy<T>"]
    Timing["Timing Loop<br/>Cold Iterations<br/>Warm Iterations"]
    
    Flops["FLOP Counter<br/>gemm_gflop_count<T><br/>axpy_gflop_count<T>"]
    Output["Output Formatter<br/>rocblas_cout<br/>YAML/CSV Mode"]
    
    CLI --> Parser
    Parser --> Args
    Args --> Dispatch
    Dispatch --> FuncMap
    FuncMap --> TestFunc
    TestFunc --> Timing
    Timing --> Flops
    Flops --> Output
    
    style Dispatch fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Timing fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Flops fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**rocblas-bench Execution Flow**

The benchmark client follows a type-driven dispatch pattern where the `Arguments` structure specifies data types, problem sizes, and timing parameters. The system instantiates appropriate template specializations and executes the benchmarking function.

Sources: [clients/benchmarks/client.cpp:120-131](), [clients/include/rocblas_arguments.hpp:70-190]()

---

## Performance Dispatch System

The benchmark client uses template metaprogramming to dispatch performance tests based on data types. Each BLAS level has specialized dispatch templates that validate type combinations and route to appropriate testing functions.

```mermaid
graph LR
    subgraph "Dispatch Templates"
        PerfBLAS["perf_blas<T,U><br/>BLAS 1,2,3 Operations"]
        PerfGEMMEx["perf_gemm_ex<Ti,To,Tc><br/>Mixed-Precision GEMM"]
        PerfGEMMStridedEx["perf_gemm_strided_batched_ex<Ti,To,Tc>"]
        PerfAxpyEx["perf_blas_axpy_ex<Ta,Tx,Ty,Tex>"]
        PerfDotEx["perf_blas_dot_ex<Tx,Ty,Tr,Tex>"]
        PerfScalEx["perf_blas_scal_ex<Ta,Tx,Tex>"]
    end
    
    subgraph "Function Maps"
        Map1["Level 1 Map<br/>scal, copy, axpy, dot<br/>asum, nrm2, iamax"]
        Map2["Level 2 Map<br/>gemv, ger, trsv<br/>symv, hemv"]
        Map3["Level 3 Map<br/>gemm, trsm, syrk<br/>symm, trmm"]
    end
    
    subgraph "Testing Functions"
        TestGEMM["testing_gemm<T>"]
        TestAXPY["testing_axpy<T>"]
        TestGEMV["testing_gemv<T>"]
        TestTRSM["testing_trsm<T>"]
    end
    
    PerfBLAS --> Map1
    PerfBLAS --> Map2
    PerfBLAS --> Map3
    PerfGEMMEx --> Map3
    PerfAxpyEx --> Map1
    
    Map1 --> TestAXPY
    Map2 --> TestGEMV
    Map3 --> TestGEMM
    Map3 --> TestTRSM
    
    style PerfBLAS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PerfGEMMEx fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Type Dispatch Template Hierarchy**

### BLAS Level 1, 2, 3 Dispatch

The `perf_blas<T, U>` template handles standard BLAS operations for real and complex types. It is specialized for `float`, `double`, `rocblas_float_complex`, `rocblas_double_complex`, `rocblas_half`, and `rocblas_bfloat16`:

- **Real precision specialization** [clients/benchmarks/client.cpp:188-324](): Handles `float` and `double` types, mapping to functions like `testing_axpy<T>`, `testing_gemv<T>`, `testing_gemm<T>`, `testing_trsm<T>`.

- **Half precision specialization** [clients/benchmarks/client.cpp:340-361](): Limited support for `rocblas_half` with `axpy`, `dot`, `geam_ex`, and conditionally `gemm` (when `BUILD_WITH_TENSILE` is defined).

- **Complex precision specialization** [clients/benchmarks/client.cpp:396-553](): Full BLAS support for `rocblas_float_complex` and `rocblas_double_complex`, including Hermitian operations (`hemv`, `her`, `herk`).

### Mixed-Precision GEMM Dispatch

The `perf_gemm_ex<Ti, To, Tc>` template handles mixed-precision matrix multiplication where input type (Ti), output type (To), and compute type (Tc) can differ. Invalid combinations (e.g., all types equal to `rocblas_bfloat16`) are marked as `rocblas_test_invalid` [clients/benchmarks/client.cpp:133-159]().

Sources: [clients/benchmarks/client.cpp:188-324](), [clients/benchmarks/client.cpp:133-186](), [clients/benchmarks/client.cpp:555-862]()

---

## FLOP Counting System

Performance is measured in GFLOPS (billions of floating-point operations per second). The `flops.hpp` header provides template functions that compute theoretical FLOP counts for each BLAS operation based on problem dimensions.

```mermaid
graph TD
    subgraph "Level 1 FLOP Counters"
        ASUM["asum_gflop_count<T>(n)<br/>Real: 2n / 1e9<br/>Complex: 4n / 1e9"]
        AXPY["axpy_gflop_count<T>(n)<br/>Real: 2n / 1e9<br/>Complex: 8n / 1e9"]
        DOT["dot_gflop_count<CONJ,T>(n)<br/>Real: 2n / 1e9<br/>Complex: 8n or 9n / 1e9"]
        NRM2["nrm2_gflop_count<T>(n)<br/>Real: 2n / 1e9<br/>Complex: 8n / 1e9"]
        SCAL["scal_gflop_count<T,U>(n)<br/>Real: n / 1e9<br/>Complex-Complex: 6n / 1e9"]
    end
    
    subgraph "Level 2 FLOP Counters"
        GEMV["gemv_gflop_count<T>(transA,m,n)<br/>Real: (2mn + 2m or 2n) / 1e9<br/>Complex: (8mn + 6m or 6n) / 1e9"]
        GER["ger_gflop_count<T>(m,n)<br/>Real: (2mn + min(m,n)) / 1e9<br/>Complex: (6(mn+min(m,n)) + 2mn) / 1e9"]
        TRSV["trsv_gflop_count<T>(m)<br/>Real: m² / 1e9<br/>Complex: 4m² / 1e9"]
    end
    
    subgraph "Level 3 FLOP Counters"
        GEMM["gemm_gflop_count<T>(m,n,k)<br/>Real: 2mnk / 1e9<br/>Complex: 8mnk / 1e9"]
        TRSM["trsm_gflop_count<T>(side,m,n)<br/>Real: n²m or m²n / 1e9<br/>Complex: 4(n²m or m²n) / 1e9"]
        SYRK["syrk_gflop_count<T>(n,k)<br/>Real: nk(n+1) / 1e9<br/>Complex: 4nk(n+1) / 1e9"]
    end
    
    Formula["GFLOPS = FLOP_count / time_seconds"]
    
    GEMM --> Formula
    AXPY --> Formula
    GEMV --> Formula
    TRSM --> Formula
    
    style GEMM fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Formula fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**FLOP Counting Formula Hierarchy**

### FLOP Count Implementation

FLOP counts are computed using `constexpr` template functions specialized by data type:

| Operation | Real Precision | Complex Precision | Notes |
|-----------|----------------|-------------------|-------|
| **GEMM** | 2mnk | 8mnk | Most critical operation |
| **AXPY** | 2n | 8n | 6 ops for multiply, 2 for add |
| **DOT** | 2n | 8n (dotu) / 9n (dotc) | Extra op for conjugate |
| **SCAL** | n | 6n (complex-complex) / 2n (real-complex) | Depends on alpha type |
| **GEMV** | 2mn + 2m/n | 8mn + 6m/n | Vector dimension for beta term |
| **TRSV** | m² | 4m² | Triangular solve |
| **TRSM** | n²m or m²n | 4(n²m or m²n) | Multiple RHS triangular solve |

The template specializations handle different type combinations. For example, `scal_gflop_count<rocblas_float_complex, float>` (real alpha scaling complex vector) computes 2n operations [clients/include/flops.hpp:142-150](), while `scal_gflop_count<rocblas_float_complex, rocblas_float_complex>` computes 6n operations [clients/include/flops.hpp:132-140]().

Sources: [clients/include/flops.hpp:34-77](), [clients/include/flops.hpp:534-560](), [clients/include/flops.hpp:294-313]()

---

## Timing Methodology

The benchmarking system employs a two-phase timing approach with cold and warm iterations to account for GPU initialization overhead and provide stable performance measurements.

```mermaid
graph TD
    Start["Initialize rocBLAS Handle<br/>Allocate Device Memory"]
    
    ColdIters["Cold Iterations Loop<br/>cold_iters (default: 2)<br/>Purpose: Warm up GPU<br/>Initialize Tensile library"]
    ColdExec["Execute BLAS Operation<br/>Discard timing results"]
    
    Sync1["hipDeviceSynchronize<br/>Ensure completion"]
    
    StartTimer["Start High-Resolution Timer<br/>gpu_time_used = 0"]
    
    WarmIters["Warm Iterations Loop<br/>iters (default: 10)<br/>Purpose: Stable measurement"]
    TimerStart["Record Start Time"]
    WarmExec["Execute BLAS Operation"]
    Sync2["hipDeviceSynchronize"]
    TimerEnd["Record End Time<br/>Accumulate gpu_time_used"]
    
    AvgTime["Average Time<br/>gpu_time_used / iters"]
    CalcGFLOPS["Calculate GFLOPS<br/>flop_count / avg_time"]
    
    Output["Output Results<br/>rocblas_cout"]
    
    Start --> ColdIters
    ColdIters --> ColdExec
    ColdExec --> |Repeat cold_iters times| ColdIters
    ColdExec --> Sync1
    Sync1 --> StartTimer
    StartTimer --> WarmIters
    WarmIters --> TimerStart
    TimerStart --> WarmExec
    WarmExec --> Sync2
    Sync2 --> TimerEnd
    TimerEnd --> |Repeat iters times| WarmIters
    TimerEnd --> AvgTime
    AvgTime --> CalcGFLOPS
    CalcGFLOPS --> Output
    
    style ColdIters fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WarmIters fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CalcGFLOPS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Timing Execution Flow**

### Timing Parameters

The `Arguments` structure controls timing behavior through several fields:

- **`timing`** [clients/include/rocblas_arguments.hpp:167](): Boolean flag (0/1) indicating whether to perform timing measurements
- **`cold_iters`** [clients/include/rocblas_arguments.hpp:121](): Number of cold iterations (default: 2) executed before timing to warm up caches and initialize libraries
- **`iters`** [clients/include/rocblas_arguments.hpp:120](): Number of warm iterations (default: 10) for stable timing measurements
- **`flush_batch_count`** [clients/include/rocblas_arguments.hpp:154](): Number of array copies to allocate for context-sensitive benchmarking
- **`flush_memory_size`** [clients/include/rocblas_arguments.hpp:155](): Memory size for cache flushing between iterations

Default values are defined in `rocblas_common.yaml`:
```yaml
iters: 10
cold_iters: 2
```

### GPU Synchronization

Each timing iteration requires explicit synchronization via `hipDeviceSynchronize()` to ensure the GPU operation has completed before recording the end time. The average time is computed across all warm iterations, and GFLOPS is calculated by dividing the operation's FLOP count by the average execution time.

Sources: [clients/include/rocblas_arguments.hpp:120-121](), [clients/include/rocblas_arguments.hpp:154-167](), [clients/include/rocblas_common.yaml:99-101]()

---

## Output Formats and Reporting

The benchmarking system supports multiple output formats for integration with performance tracking tools and regression detection systems.

```mermaid
graph LR
    subgraph "Output Stream System"
        RocBLASCout["rocblas_cout<br/>Thread-Safe Output<br/>rocblas_internal_ostream"]
        Worker["Worker Thread<br/>Serializes Output<br/>Prevents Interleaving"]
        Buffer["String Buffer<br/>std::ostringstream"]
    end
    
    subgraph "Format Modes"
        YAML["YAML Mode<br/>m_yaml = true<br/>Key: Value Pairs"]
        CSV["CSV Mode<br/>m_csv = true<br/>Comma-Separated"]
        Default["Default Mode<br/>Human Readable"]
    end
    
    subgraph "Output Fields"
        Function["function<br/>BLAS operation name"]
        ProblemSize["M, N, K, lda, ldb, ldc<br/>Problem dimensions"]
        Precision["a_type, b_type, compute_type<br/>Data types"]
        Time["rocblas-Gflops, us<br/>Performance metrics"]
        Params["transA, transB, alpha, beta<br/>Operation parameters"]
    end
    
    RocBLASCout --> YAML
    RocBLASCout --> CSV
    RocBLASCout --> Default
    
    YAML --> Function
    CSV --> Function
    Function --> ProblemSize
    ProblemSize --> Precision
    Precision --> Time
    Time --> Params
    
    RocBLASCout --> Worker
    Worker --> Buffer
    
    style RocBLASCout fill:#f9f9f9,stroke:#333,stroke-width:2px
    style YAML fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CSV fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Output System Architecture**

### Thread-Safe Output Implementation

The `rocblas_internal_ostream` class [library/src/include/rocblas_ostream.hpp:68-267]() implements atomic IO through a worker thread pattern:

1. **Worker Thread Pool**: Each file descriptor (device ID + inode) has a dedicated worker thread [library/src/include/rocblas_ostream.hpp:74-136]()
2. **Task Queue**: Output strings are enqueued as tasks with completion promises [library/src/include/rocblas_ostream.hpp:77-107]()
3. **Serialized Writes**: The worker thread processes tasks sequentially, preventing garbled output when multiple threads benchmark concurrently

### Output Format Modes

**YAML Mode** (`m_yaml = true`): Produces key-value pairs suitable for machine parsing:
```yaml
{ function: gemm, transA: N, transB: N, M: 1024, N: 1024, K: 1024, 
  alpha: 1.0, lda: 1024, ldb: 1024, beta: 0.0, ldc: 1024, 
  rocblas-Gflops: 8234.5, us: 261.2 }
```

**CSV Mode** (`m_csv = true`): Comma-separated values with special handling for complex numbers [library/src/include/rocblas_ostream.hpp:247-250]():
- Complex numbers formatted as `(real: imag)` instead of `(real,imag)` to avoid confusion with CSV delimiters

**Default Mode**: Human-readable format with standard stream operators

The output mode is controlled through `set_csv()` and internal flags. Complex number output is specialized to avoid comma conflicts in CSV mode [library/src/include/rocblas_ostream.hpp:328-340]().

Sources: [library/src/include/rocblas_ostream.hpp:61-267](), [library/src/include/rocblas_ostream.hpp:328-340](), [library/src/rocblas_ostream.cpp:47-228]()

---

## Benchmark Execution Pipeline

The complete benchmark execution flow integrates argument parsing, type dispatch, timing loops, FLOP counting, and output formatting.

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Parser as rocblas_parse_data
    participant Data as RocBLAS_TestData
    participant Client as client.cpp main
    participant Dispatch as Type Dispatch
    participant Testing as testing_function
    participant FLOPS as FLOP Counter
    participant Output as rocblas_cout
    
    CLI->>Parser: --data file.yaml or<br/>--yaml file.yaml
    Parser->>Data: set_filename()
    Data->>Data: Validate binary format<br/>Arguments::validate()
    
    loop For each test case
        Data->>Client: Stream Arguments
        Client->>Client: Filter by category<br/>timing flag check
        Client->>Dispatch: rocblas_simple_dispatch<br/>or rocblas_gemm_dispatch
        Dispatch->>Dispatch: Match arg.a_type,<br/>b_type, c_type
        Dispatch->>Testing: Instantiate template<br/>testing_gemm<float>()
        
        Testing->>Testing: Allocate device memory<br/>Initialize data
        
        loop cold_iters times
            Testing->>Testing: Execute BLAS call<br/>Warm up GPU
        end
        
        Testing->>Testing: Start timer
        
        loop iters times
            Testing->>Testing: Execute BLAS call
            Testing->>Testing: hipDeviceSynchronize
            Testing->>Testing: Accumulate time
        end
        
        Testing->>Testing: avg_time = total / iters
        Testing->>FLOPS: Calculate FLOP count<br/>gemm_gflop_count(m,n,k)
        FLOPS->>Testing: Return FLOP value
        Testing->>Testing: GFLOPS = FLOP / avg_time
        
        Testing->>Output: Stream results<br/>YAML or CSV format
        Output->>Output: Enqueue to worker thread
    end
    
    Output->>Output: Flush all output<br/>Wait for workers
```

**End-to-End Benchmark Execution Sequence**

### Argument Parsing and Data Loading

The `rocblas_parse_data()` function [clients/common/rocblas_parse_data.cpp:68-130]() processes command-line arguments:
- `--yaml <file>` triggers Python script `rocblas_gentest.py` to convert YAML to binary format
- `--data <file>` directly loads binary test data
- Binary data format validated with header "rocBLAS" and trailer "ROCblas" [clients/common/rocblas_arguments.cpp:260-274]()

### Type Dispatch and Function Mapping

The `run_function()` helper [clients/benchmarks/client.cpp:123-131]() uses `std::map<const char*, void(*)(const Arguments&), str_less>` to map function names to testing implementations. For example, the `perf_blas<float, float>` specialization maps:
```cpp
"gemm" -> testing_gemm<float>
"axpy" -> testing_axpy<float>
"gemv" -> testing_gemv<float>
```

Each testing function template is instantiated for the specific type combination determined by `arg.a_type`, `arg.b_type`, `arg.c_type`, etc.

### Performance Calculation and Reporting

After timing loop completion, the testing function:
1. Computes average time: `avg_time = gpu_time_used / arg.iters`
2. Calls appropriate FLOP counter: `gemm_gflop_count<T>(arg.M, arg.N, arg.K)`
3. Calculates GFLOPS: `performance = flop_count / avg_time`
4. Outputs results via `rocblas_cout` with all relevant parameters

Sources: [clients/benchmarks/client.cpp:123-131](), [clients/common/rocblas_parse_data.cpp:68-130](), [clients/common/rocblas_arguments.cpp:240-290]()

---

## Command-Line Interface

The `rocblas-bench` executable accepts both command-line arguments and YAML/binary data files for batch execution.

### Basic Usage

```bash
# Single benchmark from command line
./rocblas-bench -f gemm -m 1024 -n 1024 -k 1024 --transposeA N --transposeB N \
                --alpha 1.0 --beta 0.0 -i 10 --cold_iters 2

# Batch benchmarks from YAML
./rocblas-bench --yaml gemm_performance.yaml

# Batch benchmarks from pre-generated binary data
./rocblas-bench --data gemm_performance.dat
```

### Key Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-f, --function` | string | required | BLAS function name (e.g., gemm, axpy) |
| `-m, -M` | int64 | 128 | Matrix/vector dimension M |
| `-n, -N` | int64 | 128 | Matrix/vector dimension N |
| `-k, -K` | int64 | 128 | Matrix dimension K (for GEMM) |
| `--lda` | int64 | auto | Leading dimension of A |
| `--ldb` | int64 | auto | Leading dimension of B |
| `--ldc` | int64 | auto | Leading dimension of C |
| `-i, --iters` | int32 | 10 | Number of timing iterations |
| `--cold_iters` | int32 | 2 | Number of cold iterations |
| `--a_type` | datatype | f32_r | Input A data type |
| `--b_type` | datatype | f32_r | Input B data type |
| `--c_type` | datatype | f32_r | Output C data type |
| `--compute_type` | datatype | f32_r | Computation type |
| `--alpha` | double | 1.0 | Scalar alpha value |
| `--beta` | double | 0.0 | Scalar beta value |
| `--transposeA` | char | N | Transpose operation for A (N/T/C) |
| `--transposeB` | char | N | Transpose operation for B (N/T/C) |
| `--batch_count` | int64 | 1 | Batch count for batched operations |
| `--device` | int | 0 | GPU device ID |

### YAML Configuration Example

YAML files provide a structured way to define multiple benchmark configurations. The `rocblas_gentest.py` script converts YAML to binary format:

```yaml
Tests:
  - { function: gemm, transA: N, transB: N, M: 1024, N: 1024, K: 1024, 
      alpha: 1.0, beta: 0.0, lda: 1024, ldb: 1024, ldc: 1024 }
  - { function: gemm, transA: T, transB: N, M: 2048, N: 2048, K: 2048,
      alpha: 1.5, beta: 0.5, lda: 2048, ldb: 2048, ldc: 2048 }
```

The `--yaml` option automatically invokes:
```bash
rocblas_gentest.py --template rocblas_template.yaml -o temp.dat input.yaml
```

Sources: [clients/include/rocblas_arguments.hpp:70-190](), [clients/common/rocblas_parse_data.cpp:35-65](), [clients/common/rocblas_gentest.py:53-104]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/asan.groovy](.jenkins/asan.groovy)
- [.jenkins/common.groovy](.jenkins/common.groovy)
- [.jenkins/debug.groovy](.jenkins/debug.groovy)
- [.jenkins/extended.groovy](.jenkins/extended.groovy)
- [.jenkins/multigpu.groovy](.jenkins/multigpu.groovy)
- [.jenkins/precheckin.groovy](.jenkins/precheckin.groovy)
- [.jenkins/static.groovy](.jenkins/static.groovy)
- [.jenkins/staticanalysis.groovy](.jenkins/staticanalysis.groovy)
- [.jenkins/staticlibrary.groovy](.jenkins/staticlibrary.groovy)
- [.jenkins/weekly.groovy](.jenkins/weekly.groovy)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by the rocBLAS project. It covers the automated build, test, and release process implemented through Jenkins and supporting scripts. For information about the build system itself, see [Build System](#6).

## Overview of the CI/CD Infrastructure

rocBLAS uses a Jenkins-based CI/CD system implemented with Groovy pipeline scripts. The pipelines leverage the `rocJenkins` shared library (version `@pong`) and utilize Docker containers for consistent build environments across multiple operating systems and GPU architectures.

### Jenkins Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Trigger Sources"
        PR["Pull Request Event"]
        CRON["Cron Triggers<br/>pipelineTriggers"]
        MANUAL["Manual Build"]
    end

    subgraph "Pipeline Definitions .jenkins/*.groovy"
        PRE["precheckin.groovy<br/>rocProject 'PreCheckin'<br/>gfilter: *quick*:*pre_checkin*"]
        EXT["extended.groovy<br/>rocProject 'Extended'<br/>gfilter: *nightly*"]
        DEBUG["debug.groovy<br/>rocProject 'Debug'<br/>-g flag"]
        WEEKLY["weekly.groovy<br/>rocProject 'weekly'<br/>gfilter: *stress*:*HMM*"]
        MULTIGPU["multigpu.groovy<br/>rocProject 'MultiGPU'<br/>gfilter: *multi_gpu*"]
        STATICLIB["staticlibrary.groovy<br/>rocProject 'StaticLibrary'<br/>--static flag"]
        STATIC["static.groovy<br/>rocProject 'static'<br/>-cs flags"]
        ASAN["asan.groovy<br/>rocProject 'address-sanitizer'<br/>--address-sanitizer"]
        ANALYSIS["staticanalysis.groovy<br/>rocProject 'StaticAnalysis'<br/>formatCheck: true"]
    end

    subgraph "Shared Library common.groovy"
        COMPILE["runCompileCommand()<br/>install.sh execution<br/>dependency fetching"]
        TEST["runTestCommand()<br/>rocblas-test binary<br/>gtest_filter application"]
        PACKAGE["runPackageCommand()<br/>CPack packaging<br/>artifact archival"]
        COVERAGE["runCoverageCommand()<br/>lcoverage report"]
    end

    subgraph "Docker Infrastructure"
        NODES["dockerNodes class<br/>platform configuration<br/>jenkinsLabel"]
        UBUNTU["ubuntu18/20/22<br/>dpkg -i *.deb"]
        CENTOS["centos7/8<br/>rpm -i *.rpm"]
        SLES["sles15sp1<br/>rpm -i *.rpm"]
    end

    subgraph "Execution Platform"
        BUILDPROJ["buildProject()<br/>orchestration"]
    end

    PR --> PRE
    PR --> EXT
    PR --> DEBUG
    PR --> MULTIGPU
    PR --> STATICLIB
    PR --> STATIC
    PR --> ASAN
    PR --> ANALYSIS
    
    CRON --> WEEKLY
    CRON --> PRE
    CRON --> EXT
    
    PRE --> COMPILE
    EXT --> COMPILE
    DEBUG --> COMPILE
    WEEKLY --> COMPILE
    MULTIGPU --> COMPILE
    STATICLIB --> COMPILE
    STATIC --> COMPILE
    ASAN --> COMPILE
    ANALYSIS --> BUILDPROJ
    
    COMPILE --> TEST
    TEST --> PACKAGE
    PACKAGE --> COVERAGE
    
    COMPILE --> NODES
    TEST --> NODES
    NODES --> UBUNTU
    NODES --> CENTOS
    NODES --> SLES
```

Sources: [.jenkins/common.groovy:1-280](), [.jenkins/precheckin.groovy:1-133](), [.jenkins/extended.groovy:1-134](), [.jenkins/debug.groovy:1-94](), [.jenkins/weekly.groovy:1-98](), [.jenkins/multigpu.groovy:1-128](), [.jenkins/staticlibrary.groovy:1-120](), [.jenkins/static.groovy:1-126](), [.jenkins/asan.groovy:1-132](), [.jenkins/staticanalysis.groovy:1-67]()

## Shared Library Functions in common.groovy

The [.jenkins/common.groovy]() file provides reusable functions called by all pipeline scripts. These functions encapsulate the build, test, and package workflows.

### runCompileCommand Function

```mermaid
flowchart TD
    subgraph "Function Entry"
        ENTRY["runCompileCommand(platform, project, jobName, settings, sameOrg)"]
    end

    subgraph "Build Configuration"
        PREFIX["project.paths.construct_build_prefix()"]
        CENTOS7["centos7 check:<br/>source scl_source enable devtoolset-7"]
        DEPS["getDependenciesCommand:<br/>auxiliary.getLibrary()"]
        PARSER["auxiliary.gfxTargetParser()"]
    end

    subgraph "PR Label Processing"
        NOTENSILE["noTensile label<br/>add -n flag"]
        NOHIPBLASLT["noHipblasLT label<br/>add --no_hipblaslt flag"]
        DEPENDENCIES["dependencies label<br/>add -d flag"]
        GFXALL["gfxall label check"]
        GFXARCH["no gfxall<br/>add -a $gfx_arch"]
        STATICLIB["ci:static-libraries label<br/>add --static flag"]
        CILABELS["other labels<br/>--ci_labels parameter"]
    end

    subgraph "Build Execution"
        COMMAND["dynamicBuildCommand<br/>./install.sh -c + dynamicOptions"]
        RUN["platform.runCommand(this, command)"]
    end

    ENTRY --> PREFIX
    PREFIX --> CENTOS7
    CENTOS7 --> DEPS
    DEPS --> PARSER
    PARSER --> NOTENSILE
    NOTENSILE --> NOHIPBLASLT
    NOHIPBLASLT --> DEPENDENCIES
    DEPENDENCIES --> GFXALL
    GFXALL -->|"no gfxall"| GFXARCH
    GFXALL -->|"gfxall"| STATICLIB
    GFXARCH --> STATICLIB
    STATICLIB --> CILABELS
    CILABELS --> COMMAND
    COMMAND --> RUN
```

The `runCompileCommand` function at [.jenkins/common.groovy:5-86]() orchestrates the build process:

1. **Build Prefix Construction**: Calls `project.paths.construct_build_prefix()` to set up build directories
2. **CentOS 7 Toolchain**: For CentOS 7 platforms, sources devtoolset-7 via `scl_source enable devtoolset-7`
3. **Dependency Fetching**: If `project.installLibraryDependenciesFromCI` is true, calls `auxiliary.getLibrary()` for each library in `project.libraryDependencies` (typically `hipBLAS-common` and `hipBLASLt`)
4. **Architecture Parsing**: Executes `auxiliary.gfxTargetParser()` to set `$gfx_arch` environment variable
5. **Label-Based Flags**: Processes PR labels to add build flags:
   - `noTensile` → `-n` flag
   - `noHipblasLT` → `--no_hipblaslt` flag
   - `dependencies` → `-d` flag
   - `ci:static-libraries` → `--static` flag
   - Other labels → `--ci_labels "label1;label2"` parameter
6. **Architecture Selection**: If `gfxall` label is not present and targeting develop branch, adds `-a $gfx_arch` to build only CI-tested architectures
7. **Command Execution**: Constructs final shell command and executes via `platform.runCommand()`

Sources: [.jenkins/common.groovy:5-86]()

### runTestCommand Function

```mermaid
flowchart TD
    subgraph "Function Entry"
        ENTRY["runTestCommand(platform, project, settings)"]
    end

    subgraph "Platform-Specific Setup"
        PKGINSTALL["Package Installation"]
        CENTOS["centos/sles:<br/>sudo rpm -i rocblas*.rpm"]
        UBUNTU["ubuntu:<br/>sudo dpkg -i rocblas*.deb"]
    end

    subgraph "Environment Variables"
        RAMGB["ROCBLAS_CLIENT_RAM_GB_LIMIT=90"]
        CHECKNUMERICS["ROCBLAS_CHECK_NUMERICS=6<br/>report 4 + log 2"]
        HELPWANTED["helpWanted label<br/>GTEST_LISTENER=PASS_LINE_IN_LOG"]
        USEHIPBLASLT["envUseHipblasLT label<br/>ROCBLAS_USE_HIPBLASLT=1"]
    end

    subgraph "Test Execution Paths"
        UBUNTUPATH["Ubuntu:<br/>ROCBLAS_TEST=/opt/rocm/bin/rocblas-test<br/>ROCBLAS_SMOKE=/opt/rocm/bin/rocblas_smoke.yaml"]
        OTHERPATH["Other:<br/>ROCBLAS_TEST=./rocblas-test<br/>ROCBLAS_SMOKE=./rocblas_smoke.yaml"]
    end

    subgraph "Test Commands"
        MAINTESTS["rocBLASTestCommand:<br/>$ROCBLAS_TEST --gtest_output=xml<br/>--gtest_filter=settings.gfilter-*known_bug*"]
        HMMTESTS["hmmTestCommand (gfx90a/942):<br/>HSA_XNACK=1 --gtest_filter=*HMM*-*known_bug*"]
        CHECKNUMTESTS["checkNumericsTestCommand (weekly):<br/>ROCBLAS_CHECK_NUMERICS=6 --yaml $ROCBLAS_SMOKE"]
    end

    subgraph "ASAN Support"
        ASANLD["LD_LIBRARY_PATH setup:<br/>/opt/rocm/llvm/lib/clang/18/lib/linux<br/>/opt/rocm/lib/asan"]
        ASANENV["HSA_XNACK=1<br/>ASAN_OPTIONS=detect_leaks=0<br/>ASAN_SYMBOLIZER_PATH=/opt/rocm/llvm/bin/llvm-symbolizer"]
    end

    ENTRY --> PKGINSTALL
    PKGINSTALL --> CENTOS
    PKGINSTALL --> UBUNTU
    CENTOS --> RAMGB
    UBUNTU --> RAMGB
    RAMGB --> CHECKNUMERICS
    CHECKNUMERICS --> HELPWANTED
    HELPWANTED --> USEHIPBLASLT
    USEHIPBLASLT --> UBUNTUPATH
    USEHIPBLASLT --> OTHERPATH
    UBUNTUPATH --> MAINTESTS
    OTHERPATH --> MAINTESTS
    MAINTESTS --> HMMTESTS
    HMMTESTS --> CHECKNUMTESTS
    CHECKNUMTESTS --> ASANLD
    ASANLD --> ASANENV
```

The `runTestCommand` function at [.jenkins/common.groovy:88-229]() executes tests:

1. **Package Installation**: Installs built packages using `rpm -i` (CentOS/SLES) or `dpkg -i` (Ubuntu)
2. **Environment Configuration**:
   - `ROCBLAS_CLIENT_RAM_GB_LIMIT=90` - Memory limit for test client
   - `ROCBLAS_CHECK_NUMERICS=6` - Numeric checking mode (report status 4 + log 2 on failure)
   - `GTEST_LISTENER=PASS_LINE_IN_LOG` - Enabled if `helpWanted` label present
   - `ROCBLAS_USE_HIPBLASLT=1` - Enabled if `envUseHipblasLT` label present on gfx942
3. **Test Binary Location**:
   - Ubuntu: `/opt/rocm/bin/rocblas-test` (installed package)
   - Other: `./rocblas-test` (build staging directory)
4. **Test Execution**:
   - Main tests: `--gtest_filter=${settings.gfilter}-*known_bug*`
   - HMM tests (gfx90a/942 on nightly): `HSA_XNACK=1 --gtest_filter=*HMM*-*known_bug*`
   - Check numerics (weekly): Additional run with `ROCBLAS_CHECK_NUMERICS=6` and smoke test YAML
5. **ASAN Configuration** (if `settings.addressSanitizer`):
   - Adds ASAN library paths to `LD_LIBRARY_PATH`
   - Sets `HSA_XNACK=1` for unified memory support
   - Configures `ASAN_OPTIONS=detect_leaks=0`
   - Sets `ASAN_SYMBOLIZER_PATH` for stack trace symbolization
6. **XML Output**: All tests output to `test_detail*.xml` for Jenkins parsing

Sources: [.jenkins/common.groovy:88-229]()

### runPackageCommand Function

The `runPackageCommand` function at [.jenkins/common.groovy:263-278]() creates distributable packages:

1. **Build Type Selection**: Uses `debug` or `release` directory based on `debug` parameter
2. **Package Creation**: Calls `platform.makePackage()` which invokes CPack
3. **Artifact Archival**: Calls `platform.archiveArtifacts()` to save packages to Jenkins
4. **Cleanup**: Removes intermediate build artifacts to reduce disk usage:
   - `*.o.d` dependency files
   - `*.o` object files
   - `*build_tmp*` temporary directories
   - `*_CPack_Packages*` CPack staging directories

Sources: [.jenkins/common.groovy:263-278]()

### runCoverageCommand Function

The `runCoverageCommand` function at [.jenkins/common.groovy:231-261]() generates code coverage reports:

1. **Directory**: Operates in `build/release-debug` or custom `cmddir`
2. **CentOS 7 Workaround**: Sets `LD_LIBRARY_PATH=/opt/rocm/lib64/` for library compatibility
3. **Coverage Targets**: Executes `make coverage_cleanup coverage` with `GTEST_FILTER=${gfilter}-*known_bug*`
4. **HTML Report**: Publishes coverage report from `lcoverage/index.html` using `publishHTML` Jenkins plugin

Sources: [.jenkins/common.groovy:231-261]()

## Pipeline Definitions and Configuration

Each pipeline is defined in a separate `.groovy` file that instantiates a `rocProject` object and configures execution parameters.

### Pipeline Configuration Table

| Pipeline File | rocProject Name | build_command | gfilter | libraryDependencies | timeout.compile | timeout.test | Cron Schedule |
|---------------|-----------------|---------------|---------|---------------------|-----------------|--------------|---------------|
| [precheckin.groovy]() | `'PreCheckin'` | `./install.sh -c` | `*quick*:*pre_checkin*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 360 min | `0 1 * * 6` (Sat 1 AM) |
| [extended.groovy]() | `'Extended'` | `./install.sh -c` | `*nightly*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 600 min | `0 1 * * 0` (Sun 1 AM) |
| [debug.groovy]() | `'Debug'` | `./install.sh -c -g` | `*quick*:*pre_checkin*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | N/A | `0 1 * * 0` (Sun 1 AM) |
| [weekly.groovy]() | `'weekly'` | `./install.sh -c` | `*stress*:*HMM*:` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 600 min | `0 1 * * 6` (Sat 1 AM) |
| [multigpu.groovy]() | `'MultiGPU'` | `./install.sh -c` | `*multi_gpu*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | N/A | `0 1 * * 6` (Sat 1 AM) |
| [staticlibrary.groovy]() | `'StaticLibrary'` | `./install.sh -c --static` | `*quick*:*pre_checkin*` | None | 480 min | N/A | `0 1 * * 6` (Sat 1 AM) |
| [static.groovy]() | `'static'` | `./install.sh -cs` | `*quick*:*pre_checkin*` | None | 480 min | 360 min | `0 1 * * 6` (Sat 1 AM) |
| [asan.groovy]() | `'address-sanitizer'` | `./install.sh -c --address-sanitizer` | `*quick*:*pre_checkin*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 360 min | `0 1 * * 6` (Sat 1 AM) |
| [staticanalysis.groovy]() | `'StaticAnalysis'` | N/A | `*quick*:*pre_checkin*` | None | N/A | N/A | `0 1 * * 6` (Sat 1 AM) |

### Pipeline Structure

Each pipeline follows this structure:

```groovy
@Library('rocJenkins@pong') _

def runCI = {
    nodeDetails, jobName->
    
    def settings = [formatCheck: false, addressSanitizer: false, gfilter: "..."]
    def prj = new rocProject('rocBLAS', 'PipelineName')
    prj.paths.build_command = './install.sh -c [flags]'
    prj.libraryDependencies = [...]
    prj.timeout.compile = 480
    prj.timeout.test = 360
    
    def nodes = new dockerNodes(nodeDetails, jobName, prj)
    
    def compileCommand = { platform, project ->
        commonGroovy = load "${project.paths.project_src_prefix}/.jenkins/common.groovy"
        commonGroovy.runCompileCommand(platform, project, jobName, settings)
    }
    
    def testCommand = { platform, project ->
        // PR label processing for test filter modification
        commonGroovy.runTestCommand(platform, project, settings)
    }
    
    def packageCommand = { platform, project ->
        commonGroovy.runPackageCommand(platform, project)
    }
    
    buildProject(prj, settings.formatCheck, nodes.dockerArray, compileCommand, testCommand, packageCommand)
}

ci: {
    String urlJobName = auxiliary.getTopJobName(env.BUILD_URL)
    def propertyList = ["job-name":[pipelineTriggers([cron('...')])]]
    def jobNameList = ["job-name":([ubuntu18:['gfx900'], ...])]
    // Property and job configuration...
}
```

### Platform and Architecture Configuration

The `jobNameList` maps Jenkins job names to platform-architecture combinations:

```groovy
// Example from precheckin.groovy
def jobNameList = [
    "compute-rocm-dkms-no-npi":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        sles15sp1:['gfx906']
    ]),
    "compute-rocm-dkms-no-npi-hipclang":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        centos8:['gfx906'],
        sles15sp1:['gfx908']
    ])
]
```

Sources: [.jenkins/precheckin.groovy:12-93](), [.jenkins/extended.groovy:13-94](), [.jenkins/debug.groovy:13-54](), [.jenkins/weekly.groovy:12-61](), [.jenkins/multigpu.groovy:12-92](), [.jenkins/staticlibrary.groovy:12-84](), [.jenkins/static.groovy:12-86](), [.jenkins/asan.groovy:12-92](), [.jenkins/staticanalysis.groovy:12-27]()

## PR Label Processing

The CI/CD system processes GitHub Pull Request labels to modify build and test behavior. Label detection occurs in `runCompileCommand` and `runTestCommand`, and in per-pipeline test filter customization.

### Build-Time Label Processing

```mermaid
flowchart TD
    subgraph "Label Detection env.BRANCH_NAME =~ /PR-\d+/"
        NOTENSILE["pullRequest.labels.contains('noTensile')"]
        NOHIPBLASLT["pullRequest.labels.contains('noHipblasLT')"]
        DEPENDENCIES["pullRequest.labels.contains('dependencies')"]
        GFXALL["pullRequest.labels.contains('gfxall')"]
        STATICLIBS["pullRequest.labels.contains('ci:static-libraries')"]
        OTHERLABELS["pullRequest.labels.size() > 0"]
    end

    subgraph "Build Command Modification"
        ADDN["dynamicBuildCommand += ' -n'<br/>skip Tensile build"]
        ADDNOHIPBLASLT["dynamicBuildCommand += ' --no_hipblaslt'<br/>skip hipBLASLt integration"]
        ADDD["dynamicBuildCommand += ' -d'<br/>build dependencies"]
        SKIPGFX["skip architecture filtering<br/>build all in GPU_TARGETS"]
        ADDGFX["dynamicOptions += ' -a $gfx_arch'<br/>build only CI arch"]
        ADDSTATIC["dynamicOptions += ' --static'<br/>build static libraries"]
        ADDLABELS["dynamicOptions += ' --ci_labels \"label1;label2\"'<br/>pass labels to install.sh"]
    end

    subgraph "install.sh Flag Processing"
        FLAGN["-n flag<br/>BUILD_WITH_TENSILE=OFF"]
        FLAGNOHIPBLASLT["--no_hipblaslt flag<br/>skip hipBLASLt dependency"]
        FLAGD["-d flag<br/>install dependencies"]
        FLAGA["-a flag<br/>set GPU_TARGETS"]
        FLAGSTATIC["--static flag<br/>BUILD_SHARED_LIBS=OFF"]
        FLAGCILABELS["--ci_labels flag<br/>environment variable export"]
    end

    NOTENSILE --> ADDN
    NOHIPBLASLT --> ADDNOHIPBLASLT
    DEPENDENCIES --> ADDD
    GFXALL -.->|"not present"| ADDGFX
    GFXALL -.->|"present"| SKIPGFX
    STATICLIBS --> ADDSTATIC
    OTHERLABELS --> ADDLABELS
    
    ADDN --> FLAGN
    ADDNOHIPBLASLT --> FLAGNOHIPBLASLT
    ADDD --> FLAGD
    ADDGFX --> FLAGA
    ADDSTATIC --> FLAGSTATIC
    ADDLABELS --> FLAGCILABELS
```

#### Build Label Details

**Label: `noTensile`**
- Detection: [.jenkins/common.groovy:25-28]()
- Effect: Adds `-n` flag to build command
- Result: Sets CMake variable `BUILD_WITH_TENSILE=OFF`, excludes Tensile kernel generation

**Label: `noHipblasLT`**
- Detection: [.jenkins/common.groovy:30-33]()
- Effect: Adds `--no_hipblaslt` flag
- Result: Skips hipBLASLt dependency fetch, excludes hipBLASLt backend code

**Label: `dependencies`**
- Detection: [.jenkins/common.groovy:35-39]()
- Effect: Adds `-d` flag (only on PRs targeting `develop` branch)
- Result: Builds and installs dependencies from source

**Label: `gfxall`**
- Detection: [.jenkins/common.groovy:42-55]()
- Effect: Prevents architecture filtering
- Result: Builds for all architectures in `GPU_TARGETS` instead of single `$gfx_arch`

**Label: `ci:static-libraries`**
- Detection: [.jenkins/common.groovy:57-61]()
- Effect: Adds `--static` flag (only on PRs targeting `develop` branch)
- Result: Sets CMake variable `BUILD_SHARED_LIBS=OFF`

**Other Labels**
- Detection: [.jenkins/common.groovy:63-67]()
- Effect: Passes all labels as semicolon-separated string via `--ci_labels "label1;label2"`
- Result: Labels exported as environment variables in build scripts

Sources: [.jenkins/common.groovy:23-67]()

### Test-Time Label Processing

```mermaid
flowchart TD
    subgraph "Test Filter Labels"
        TENSILEONLY["pullRequest.labels.contains('TestTensileOnly')"]
        LEVEL3["pullRequest.labels.contains('TestLevel3Only')"]
        LEVEL2["pullRequest.labels.contains('TestLevel2Only')"]
        LEVEL1["pullRequest.labels.contains('TestLevel1Only')"]
    end

    subgraph "Filter Modification precheckin/extended/multigpu"
        TENSILEFILTER["testFilter += '*blas3_tensile/*'<br/>testFilter += '*blas2_tensile/*'"]
        LEVEL3FILTER["testFilter += '*blas3*'"]
        LEVEL2FILTER["testFilter += '*blas2*'"]
        LEVEL1FILTER["testFilter += '*blas1*'"]
        CHOPCOLON["settings.gfilter = testFilter.substring(0, length-1)"]
    end

    subgraph "Environment Variable Labels"
        HELPWANTED["pullRequest.labels.contains('helpWanted')"]
        USEHIPBLASLT["pullRequest.labels.contains('envUseHipblasLT')"]
    end

    subgraph "Test Environment Modification"
        PASSLINE["gtestCommonEnv += ' GTEST_LISTENER=PASS_LINE_IN_LOG'"]
        USEHIPBLASLTENV["gtestCommonEnv += ' ROCBLAS_USE_HIPBLASLT=1'<br/>only on gfx942"]
    end

    TENSILEONLY --> TENSILEFILTER
    LEVEL3 --> LEVEL3FILTER
    LEVEL2 --> LEVEL2FILTER
    LEVEL1 --> LEVEL1FILTER
    TENSILEFILTER --> CHOPCOLON
    LEVEL3FILTER --> CHOPCOLON
    LEVEL2FILTER --> CHOPCOLON
    LEVEL1FILTER --> CHOPCOLON
    
    HELPWANTED --> PASSLINE
    USEHIPBLASLT --> USEHIPBLASLTENV
```

#### Test Label Details

**Test Filter Labels**

Processed in individual pipeline files (e.g., [.jenkins/precheckin.groovy:53-82]()):

- **`TestTensileOnly`**: Sets `testFilter` to `*blas3_tensile/quick*:*blas3_tensile/pre_checkin*:*blas2_tensile/quick*:*blas2_tensile/pre_checkin*`
- **`TestLevel3Only`**: Sets `testFilter` to `*blas3*quick*:*blas3*pre_checkin*`
- **`TestLevel2Only`**: Sets `testFilter` to `*blas2*quick*:*blas2*pre_checkin*`
- **`TestLevel1Only`**: Sets `testFilter` to `*blas1*quick*:*blas1*pre_checkin*`

The final filter appends the pipeline's category (e.g., `*nightly*`) unless completely overridden by labels.

**Environment Variable Labels**

Processed in `runTestCommand` at [.jenkins/common.groovy:110-120]():

- **`helpWanted`**: Sets `GTEST_LISTENER=PASS_LINE_IN_LOG` to enable verbose per-test logging
- **`envUseHipblasLT`**: Sets `ROCBLAS_USE_HIPBLASLT=1` (only on gfx942 platforms) to force hipBLASLt backend usage

Sources: [.jenkins/common.groovy:110-120](), [.jenkins/precheckin.groovy:52-82](), [.jenkins/extended.groovy:52-84](), [.jenkins/multigpu.groovy:49-81]()

## Docker Platform Configuration

The CI/CD pipeline uses the `dockerNodes` class to configure platform-specific Docker containers. Each pipeline specifies a `jobNameList` mapping Jenkins job names to platform-architecture pairs.

### Platform Specifications

| Platform Label | Operating System | Package Manager | Package Install Command | Test Binary Location |
|----------------|------------------|-----------------|-------------------------|----------------------|
| `ubuntu18` | Ubuntu 18.04 | dpkg | `sudo dpkg -i rocblas*.deb` | `/opt/rocm/bin/rocblas-test` |
| `ubuntu20` | Ubuntu 20.04 | dpkg | `sudo dpkg -i rocblas*.deb` | `/opt/rocm/bin/rocblas-test` |
| `ubuntu22` | Ubuntu 22.04 | dpkg | `sudo dpkg -i rocblas*.deb` | `/opt/rocm/bin/rocblas-test` |
| `centos7` | CentOS 7 | rpm | `sudo rpm -i rocblas*.rpm` | `./rocblas-test` (staging) |
| `centos8` | CentOS 8 | rpm | `sudo rpm -i rocblas*.rpm` | `./rocblas-test` (staging) |
| `sles15sp1` | SLES 15 SP1 | rpm | `sudo rpm -i rocblas*.rpm` | `./rocblas-test` (staging) |

### Platform-Specific Build Handling

**CentOS 7 Toolchain Setup**

CentOS 7 requires devtoolset-7 for modern C++ compiler:
```bash
source scl_source enable devtoolset-7
```
This is conditionally applied in [.jenkins/common.groovy:9-10]() when `platform.jenkinsLabel.contains('centos7')`.

**Ubuntu Test Execution**

Ubuntu platforms install the package and run tests from the installed location:
```bash
pushd ${project.paths.project_build_prefix}
mv build build_BAK
ROCBLAS_TEST=/opt/rocm/bin/rocblas-test
ROCBLAS_SMOKE=/opt/rocm/bin/rocblas_smoke.yaml
# run tests
mv build_BAK build
popd
```
Test output location: `${project.paths.project_build_prefix}/test_detail*.xml`

**CentOS/SLES Test Execution**

Non-Ubuntu platforms run tests from the build staging directory:
```bash
cd ${project.paths.project_build_prefix}/build/release/clients/staging
ROCBLAS_TEST=./rocblas-test
ROCBLAS_SMOKE=./rocblas_smoke.yaml
# run tests
```
Test output location: `${project.paths.project_build_prefix}/build/release/clients/staging/*.xml`

Sources: [.jenkins/common.groovy:9-10,93-196]()

## GPU Architecture Selection

The CI/CD pipeline controls which GPU architectures are built using the `auxiliary.gfxTargetParser()` function and build flags.

### Architecture Selection Logic

```mermaid
flowchart TD
    subgraph "Jenkins Job Configuration"
        JOBNAMELIST["jobNameList definition<br/>ubuntu18:['gfx900']<br/>centos7:['gfx906']<br/>sles15sp1:['gfx906']"]
    end

    subgraph "auxiliary.gfxTargetParser()"
        PARSER["Parse platform.jenkinsLabel<br/>extract architecture<br/>set gfx_arch variable"]
    end

    subgraph "PR Label Check"
        GFXALL["pullRequest.labels.contains('gfxall')"]
    end

    subgraph "Build Flag Decision"
        NOGFXALL["NO gfxall label:<br/>dynamicOptions += ' -a $gfx_arch'<br/>Build single architecture"]
        YESGFXALL["YES gfxall label:<br/>No -a flag added<br/>Build all GPU_TARGETS"]
    end

    subgraph "install.sh Processing"
        AFLAG["-a flag:<br/>GPU_TARGETS=$gfx_arch"]
        NOAFLAG["No -a flag:<br/>GPU_TARGETS from CMakeLists.txt<br/>or environment variable"]
    end

    subgraph "CMake Configuration"
        GPUTARGETS["set GPU_TARGETS CMake variable"]
        TENSILE["Pass to Tensile:<br/>TensileCreateLibraryFiles"]
    end

    JOBNAMELIST --> PARSER
    PARSER --> GFXALL
    GFXALL -->|"No"| NOGFXALL
    GFXALL -->|"Yes"| YESGFXALL
    NOGFXALL --> AFLAG
    YESGFXALL --> NOAFLAG
    AFLAG --> GPUTARGETS
    NOAFLAG --> GPUTARGETS
    GPUTARGETS --> TENSILE
```

### Architecture Assignment by Pipeline

Each pipeline's `jobNameList` specifies which GPU architectures are tested on each platform:

**PreCheckin Pipeline** ([.jenkins/precheckin.groovy:104-106]()):
```groovy
def jobNameList = [
    "compute-rocm-dkms-no-npi":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        sles15sp1:['gfx906']
    ]),
    "compute-rocm-dkms-no-npi-hipclang":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        centos8:['gfx906'],
        sles15sp1:['gfx908']
    ])
]
```

**Extended Pipeline** ([.jenkins/extended.groovy:105-107]()):
Similar to PreCheckin with same architectures.

**Weekly Pipeline** ([.jenkins/weekly.groovy:70]()):
```groovy
def jobNameList = ["main":([ubuntu20:['gfx90a']])]
```

**MultiGPU Pipeline** ([.jenkins/multigpu.groovy:101]()):
```groovy
def jobNameList = ["compute-rocm-dkms-no-npi-hipclang":([ubuntu18:['4gfx906']])]
```
Note: `4gfx906` indicates a node with 4 GPUs of architecture gfx906.

### gfxTargetParser Function

The `auxiliary.gfxTargetParser()` function (from rocJenkins shared library) performs:
1. Parses `platform.jenkinsLabel` to extract architecture string (e.g., `'gfx900'`)
2. Handles multi-GPU labels (e.g., `'4gfx906'` → `'gfx906'`)
3. Handles xnack variants (e.g., `'gfx906:xnack+'` on ASAN builds)
4. Sets shell variable `$gfx_arch` for use in build commands

Referenced at [.jenkins/common.groovy:82]().

### Architecture-Specific Considerations

**Develop Branch Special Case** ([.jenkins/common.groovy:71-75]()):
```groovy
else if (env.BRANCH_NAME ==~ /develop/ && platform.jenkinsLabel.contains('gfx908'))
{
    // gfx908 nodes have too few CPU cores to build full fat library
    dynamicOptions = dynamicOptions + ' -a "gfx908;gfx1101"'
}
```
On develop branch for gfx908 nodes, builds minimal fat binary with gfx908 and gfx1101 only.

**ASAN Builds** ([.jenkins/common.groovy:45-50]()):
For address sanitizer builds, the `$gfx_arch` may include xnack specification (e.g., `gfx906:xnack+`), which is passed through to the `-a` flag.

**Supported Architectures**

The full list of supported architectures is defined in the top-level CMakeLists.txt. Common CI-tested architectures:
- `gfx900` (Vega 10) - Primary testing on Ubuntu 18
- `gfx906` (Vega 20, MI50/MI60) - Testing on CentOS 7, SLES 15
- `gfx908` (MI100) - Testing on SLES 15
- `gfx90a` (MI200 series) - Weekly testing on Ubuntu 20
- `gfx942` (MI300 series) - Special testing with hipBLASLt
- `gfx1101` (RDNA 2) - Minimal coverage in develop builds

Sources: [.jenkins/common.groovy:42-75,82](), [.jenkins/precheckin.groovy:104-107](), [.jenkins/extended.groovy:105-107](), [.jenkins/weekly.groovy:70](), [.jenkins/multigpu.groovy:101]()

## Test Execution Details

The CI/CD pipeline executes the `rocblas-test` binary (Google Test executable) with environment variables and command-line filters to control test behavior.

### Test Command Construction

```mermaid
flowchart TD
    subgraph "Test Binary Location"
        UBUNTUBINARY["Ubuntu platforms:<br/>ROCBLAS_TEST=/opt/rocm/bin/rocblas-test<br/>ROCBLAS_SMOKE=/opt/rocm/bin/rocblas_smoke.yaml"]
        OTHERBINARY["CentOS/SLES:<br/>ROCBLAS_TEST=./rocblas-test<br/>ROCBLAS_SMOKE=./rocblas_smoke.yaml"]
    end

    subgraph "Base Environment"
        RAMGB["ROCBLAS_CLIENT_RAM_GB_LIMIT=90"]
        HELPWANTED["GTEST_LISTENER=PASS_LINE_IN_LOG<br/>if helpWanted label"]
        USEHIPBLASLT["ROCBLAS_USE_HIPBLASLT=1<br/>if envUseHipblasLT label + gfx942"]
    end

    subgraph "Test Execution Variants"
        MAINTESTS["Main Test Run:<br/>$ROCBLAS_TEST --gtest_output=xml<br/>--gtest_color=yes<br/>--gtest_filter=\${settings.gfilter}-*known_bug*"]
        HMMTESTS["HMM Test Run (nightly + gfx90a/942):<br/>HSA_XNACK=1 $ROCBLAS_TEST<br/>--gtest_output=xml:test_detail_hmm.xml<br/>--gtest_filter=*HMM*-*known_bug*"]
        CHECKNUMTESTS["Check Numerics (weekly only):<br/>ROCBLAS_CHECK_NUMERICS=6 $ROCBLAS_TEST<br/>--gtest_output=xml --yaml $ROCBLAS_SMOKE"]
    end

    subgraph "Exit Code Checking"
        EXITCHECK["if (( $? != 0 )); then exit 1; fi<br/>after each test command"]
    end

    UBUNTUBINARY --> RAMGB
    OTHERBINARY --> RAMGB
    RAMGB --> HELPWANTED
    HELPWANTED --> USEHIPBLASLT
    USEHIPBLASLT --> MAINTESTS
    MAINTESTS --> EXITCHECK
    EXITCHECK --> HMMTESTS
    HMMTESTS --> EXITCHECK
    EXITCHECK --> CHECKNUMTESTS
    CHECKNUMTESTS --> EXITCHECK
```

### Environment Variables

| Variable | Value | Purpose | Set Location |
|----------|-------|---------|--------------|
| `ROCBLAS_CLIENT_RAM_GB_LIMIT` | `90` | Memory limit for test client (was 95, reduced due to OOM kills) | [.jenkins/common.groovy:108]() |
| `ROCBLAS_CHECK_NUMERICS` | `6` | Enable numeric checking: report status (4) + log on fail (2) | [.jenkins/common.groovy:109]() |
| `GTEST_LISTENER` | `PASS_LINE_IN_LOG` | Verbose per-test output (enabled by `helpWanted` label) | [.jenkins/common.groovy:114]() |
| `ROCBLAS_USE_HIPBLASLT` | `1` | Force hipBLASLt backend (enabled by `envUseHipblasLT` label on gfx942) | [.jenkins/common.groovy:118]() |
| `HSA_XNACK` | `1` | Enable unified memory for HMM tests and ASAN builds | [.jenkins/common.groovy:126,213]() |
| `LD_LIBRARY_PATH` | ASAN paths | ASAN runtime library paths for address sanitizer builds | [.jenkins/common.groovy:202-214]() |
| `ASAN_OPTIONS` | `detect_leaks=0` | Disable leak detection in ASAN builds | [.jenkins/common.groovy:214]() |
| `ASAN_SYMBOLIZER_PATH` | `/opt/rocm/llvm/bin/llvm-symbolizer` | Symbolizer for ASAN stack traces | [.jenkins/common.groovy:210]() |

### Test Categories and GTest Filters

Test categories are defined in YAML files and filtered via `--gtest_filter`:

| Pipeline | settings.gfilter | Excluded Pattern | Test Categories Included |
|----------|------------------|------------------|--------------------------|
| PreCheckin | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |
| Extended | `*nightly*` | `-*known_bug*` | Comprehensive nightly tests |
| Debug | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |
| Weekly | `*stress*:*HMM*:` | `-*known_bug*` | Stress tests + Heterogeneous Memory Management |
| MultiGPU | `*multi_gpu*` | `-*known_bug*` | Multi-GPU scenarios |
| Static/StaticLibrary | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |
| ASAN | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |

Test naming convention: `*blas{1,2,3}[_tensile]/{category}*`
- Examples: `*blas3_tensile/pre_checkin*`, `*blas2/nightly*`, `*blas1/quick*`

### Test XML Output

All test runs produce XML output for Jenkins:
- Standard location: `${project.paths.project_build_prefix}/build/release/clients/staging/*.xml`
- Ubuntu installed tests: `${project.paths.project_build_prefix}/test_detail*.xml`
- HMM tests: `test_detail_hmm.xml`

The XML files are parsed by Jenkins to display test results, track failures, and generate trends.

Sources: [.jenkins/common.groovy:88-229](), [.jenkins/precheckin.groovy:16-18](), [.jenkins/extended.groovy:17-19](), [.jenkins/weekly.groovy:16-18]()

## Package Creation and Artifact Management

The `runPackageCommand` function creates distributable packages using CPack and archives them as Jenkins artifacts.

### Package Generation Process

```mermaid
flowchart TD
    subgraph "Input Artifacts"
        LIBSO["librocblas.so<br/>librocblas.so.5<br/>librocblas.so.5.0.0"]
        TENSILELIB["librocblas-tensile.so<br/>Tensile kernels"]
        HEADERS["Include files:<br/>rocblas.h<br/>rocblas-functions.h<br/>rocblas-types.h"]
        CLIENTS["Client binaries:<br/>rocblas-test<br/>rocblas-bench"]
        YAML["rocblas_smoke.yaml<br/>test configuration"]
    end

    subgraph "runPackageCommand()"
        BUILDTYPEDIR["buildTypeDir selection:<br/>debug ? 'debug' : 'release'"]
        MAKEPACKAGE["platform.makePackage():<br/>invokes CPack<br/>path: project_build_prefix/build/buildTypeDir"]
        ARCHIVE["platform.archiveArtifacts():<br/>saves to Jenkins"]
    end

    subgraph "Package Output"
        DEBPKG["rocblas_5.0.0-*.deb<br/>Debian/Ubuntu package"]
        RPMPKG["rocblas-5.0.0-*.rpm<br/>RPM package (CentOS/SLES)"]
    end

    subgraph "Cleanup"
        CLEANCMD["Remove build intermediates:<br/>find -name '*.o.d' -delete<br/>find -name '*.o' -delete<br/>find -type d -name '*build_tmp*' -exec rm -rf {}<br/>find -type d -name '*_CPack_Packages*' -exec rm -rf {}"]
    end

    LIBSO --> MAKEPACKAGE
    TENSILELIB --> MAKEPACKAGE
    HEADERS --> MAKEPACKAGE
    CLIENTS --> MAKEPACKAGE
    YAML --> MAKEPACKAGE
    
    BUILDTYPEDIR --> MAKEPACKAGE
    MAKEPACKAGE --> DEBPKG
    MAKEPACKAGE --> RPMPKG
    MAKEPACKAGE --> ARCHIVE
    ARCHIVE --> CLEANCMD
```

### Package Contents

**DEB Package** (Ubuntu):
- Libraries: `/opt/rocm/lib/librocblas.so*`, `/opt/rocm/lib/librocblas-tensile.so`
- Headers: `/opt/rocm/include/rocblas/`
- Binaries: `/opt/rocm/bin/rocblas-test`, `/opt/rocm/bin/rocblas-bench`
- Configuration: `/opt/rocm/bin/rocblas_smoke.yaml`
- Dependencies: `hip-rocclr`, optionally `hipblaslt` and others

**RPM Package** (CentOS/SLES):
Similar structure with RPM-specific metadata and dependencies.

### Cleanup Operations

The cleanup step at [.jenkins/common.groovy:269-276]() removes:
- `*.o.d` - Dependency files
- `*.o` - Object files
- `*build_tmp*` - Temporary build directories
- `*_CPack_Packages*` - CPack staging directories

This reduces disk usage on CI nodes after package creation.

Sources: [.jenkins/common.groovy:263-278]()

## Pipeline Scheduling and Triggering

Each pipeline defines cron-based scheduling in its `propertyList` configuration.

### Cron Schedule Table

| Pipeline | Cron Expression | Schedule Description | Configuration Location |
|----------|-----------------|----------------------|------------------------|
| precheckin.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/precheckin.groovy:99-101]() |
| extended.groovy | `0 1 * * 0` | Sunday at 1:00 AM | [.jenkins/extended.groovy:100-102]() |
| debug.groovy | `0 1 * * 0` | Sunday at 1:00 AM | [.jenkins/debug.groovy:60-62]() |
| weekly.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/weekly.groovy:67]() |
| multigpu.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/multigpu.groovy:98]() |
| staticlibrary.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/staticlibrary.groovy:90]() |
| static.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/static.groovy:92-94]() |
| asan.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/asan.groovy:98-100]() |
| staticanalysis.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/staticanalysis.groovy:33-35]() |

### Pipeline Trigger Configuration

Pipelines use `pipelineTriggers([cron('...')])` to configure automated builds:

```groovy
def propertyList = [
    "compute-rocm-dkms-no-npi":[pipelineTriggers([cron('0 1 * * 6')])],
    "compute-rocm-dkms-no-npi-hipclang":[pipelineTriggers([cron('0 1 * * 6')])]
]
```

This is processed by `auxiliary.addCommonProperties()` from the rocJenkins shared library.

### Manual and PR-Triggered Builds

All pipelines can be manually triggered through Jenkins UI. Pull request builds are triggered automatically when:
- A pull request is created or updated
- The PR targets a branch configured in the pipeline (typically `develop` or `main`)

PR builds may skip certain pipelines based on configuration or run with modified parameters based on PR labels.

Sources: [.jenkins/precheckin.groovy:99-114](), [.jenkins/extended.groovy:100-115](), [.jenkins/debug.groovy:60-75](), [.jenkins/weekly.groovy:67-78](), [.jenkins/multigpu.groovy:98-109]()

## Common Issues and Troubleshooting

Common CI/CD pipeline issues and their solutions:

1. **Test failures on specific architectures**:
   - Check architecture-specific optimizations
   - Verify test parameters are appropriate for the architecture

2. **Dependency issues**:
   - Ensure required libraries are available in the Docker image
   - Check compatibility of dependency versions

3. **Memory-related issues**:
   - Adjust `ROCBLAS_CLIENT_RAM_GB_LIMIT` environment variable (default: 90GB)
   - Split large test cases or reduce batch sizes

4. **Build timeout issues**:
   - Build only necessary GPU architectures using `-a` flag
   - Disable components not needed for testing with appropriate flags

5. **HipBLASLt integration issues**:
   - Add "noHipblasLT" label to PR if necessary
   - Check compatibility between rocBLAS and HipBLASLt versions

Sources: [.jenkins/common.groovy:102-127](), [.jenkins/common.groovy:33-66]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/conceptual/rocblas-design-notes.rst](docs/conceptual/rocblas-design-notes.rst)
- [docs/conf.py](docs/conf.py)
- [docs/doxygen/Doxyfile](docs/doxygen/Doxyfile)
- [docs/how-to/Contributors_Guide.rst](docs/how-to/Contributors_Guide.rst)
- [docs/how-to/Programmers_Guide.rst](docs/how-to/Programmers_Guide.rst)
- [docs/how-to/logging-in-rocblas.rst](docs/how-to/logging-in-rocblas.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install/Linux_Install_Guide.rst](docs/install/Linux_Install_Guide.rst)
- [docs/install/Windows_Install_Guide.rst](docs/install/Windows_Install_Guide.rst)
- [docs/license.rst](docs/license.rst)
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
- [docs/sphinx/requirements.in](docs/sphinx/requirements.in)
- [docs/sphinx/requirements.txt](docs/sphinx/requirements.txt)
- [docs/what-is-rocblas.rst](docs/what-is-rocblas.rst)
- [library/src/blas3/rocblas_gemm.cpp](library/src/blas3/rocblas_gemm.cpp)

</details>



## Purpose and Scope

The rocBLAS Documentation System is a comprehensive framework for generating, maintaining, and publishing documentation for the rocBLAS library. This document explains the architecture, components, and workflow of the documentation system, including how API reference documentation is generated from code comments and how standalone documentation files are organized and processed.

The documentation system is designed to produce several output formats including HTML, PDF, and XML, making the documentation accessible through the ROCm documentation website and other channels.

## Documentation Architecture

```mermaid
graph TD
    subgraph "Documentation Sources"
        APIHeaders["API Headers<br>(.h files)"]
        RST["reStructuredText<br>(.rst files)"]
        MD["Markdown<br>(.md files)"]
        Examples["Example Code<br>(.cpp files)"]
    end

    subgraph "Documentation Tools"
        Doxygen["Doxygen<br>API Extractor"]
        Sphinx["Sphinx<br>Doc Generator"]
        ROCmDocs["rocm-docs-core<br>Integration"]
        Breathe["Breathe<br>Doxygen-Sphinx Bridge"]
    end

    subgraph "Configuration"
        ConfPy["docs/conf.py<br>Sphinx Config"]
        DoxyFile["docs/doxygen/Doxyfile<br>Doxygen Config"]
        RTDYaml[".readthedocs.yaml<br>ReadTheDocs Config"]
        Requirements["docs/sphinx/requirements.txt<br>Dependencies"]
    end

    subgraph "Documentation Outputs"
        HTML["HTML Documentation"]
        PDF["PDF Manual"]
        XML["XML for Integration"]
    end

    APIHeaders --> Doxygen
    RST --> Sphinx
    MD --> Sphinx
    Examples --> Sphinx

    Doxygen --> DoxygenXML["Doxygen XML"]
    DoxygenXML --> Breathe
    Breathe --> Sphinx

    ConfPy --> Sphinx
    DoxyFile --> Doxygen
    RTDYaml --> ROCmDocs
    Requirements --> ROCmDocs

    ROCmDocs --> Sphinx

    Sphinx --> HTML
    Sphinx --> PDF
    Sphinx --> XML
```

Sources:
- [docs/sphinx/requirements.in:1-2]()
- [docs/sphinx/requirements.txt:1-279]()
- [docs/doxygen/Doxyfile:1-163]()
- [.readthedocs.yaml:1-19]()

The documentation system architecture follows a multi-stage process that converts source code comments and dedicated documentation files into user-facing documentation in various formats. The central component is Sphinx, which integrates with Doxygen-generated API reference information through the Breathe extension. The rocm-docs-core package provides ROCm-specific styling and integration.

## Documentation Sources

### API Documentation

API documentation is primarily generated from:

1. **Header Files**: Special formatted comments in C/C++ header files
2. **Implementation Files**: Additional comments in implementation files

```mermaid
flowchart LR
    subgraph "Header Files"
        rocblasH["rocblas.h"]
        rocblasTypes["rocblas-types.h"]
        rocblasFunctions["rocblas-functions.h"]
    end

    subgraph "Implementation Files"
        srcFiles["BLAS Implementation<br>(.cpp files)"]
    end

    subgraph "Doxygen Process"
        extractor["Comment Extractor"]
        parser["Documentation Parser"]
        xmlGen["XML Generator"]
    end

    rocblasH --> extractor
    rocblasTypes --> extractor
    rocblasFunctions --> extractor
    srcFiles --> extractor

    extractor --> parser
    parser --> xmlGen
    xmlGen --> doxygenXML["XML Documentation"]
```

Sources:
- [docs/how-to/Programmers_Guide.rst:1-32]()
- [library/include/internal/rocblas-beta.h:1-37]()

API documentation is generated through Doxygen, which extracts specially formatted comments from header files like `rocblas.h` and implementation files. The main headers for API documentation are located in `library/include`, with the most important being `rocblas.h`, which defines the public API.

### Standalone Documentation

Standalone documentation consists of:

1. **reStructuredText (.rst) Files**: Most documentation content
2. **Markdown (.md) Files**: Some documentation content, like CHANGELOG.md
3. **Example Code**: Sample code to demonstrate library usage

The documentation is organized into logical sections:

| Section | Description | Location |
|---------|-------------|----------|
| Overview | Introduction to rocBLAS | docs/what-is-rocblas.rst |
| Installation | Installation guides for Linux and Windows | docs/install/ |
| Conceptual | Design notes and architecture | docs/conceptual/ |
| How-to | Programming guides and tutorials | docs/how-to/ |
| Examples | Sample code | clients/samples/ |
| API Reference | Reference documentation | docs/reference/ |

Sources:
- [docs/index.rst:1-52]()
- [docs/sphinx/_toc.yml.in:1-63]()
- [docs/how-to/Programmers_Guide.rst:1-32]()
- [docs/conceptual/rocblas-design-notes.rst:1-20]()

## Documentation Build Process

```mermaid
flowchart TB
    subgraph "Build Entry Points"
        sphinx["sphinx-build"]
        rtd["ReadTheDocs Build"]
        localBuild["Local Build"]
    end

    subgraph "Build Process"
        confPy["Load conf.py"]
        runDoxygen["Run Doxygen"]
        processRST["Process RST Files"]
        integrateDoxy["Integrate Doxygen Output"]
        generateHTML["Generate HTML"]
        generatePDF["Generate PDF"]
    end

    subgraph "Outputs"
        htmlDocs["HTML Documentation"]
        pdfDocs["PDF Documentation"]
        epubDocs["EPUB Documentation"]
    end

    sphinx --> confPy
    rtd --> confPy
    localBuild --> confPy

    confPy --> runDoxygen
    confPy --> processRST
    
    runDoxygen --> doxygenXML["Doxygen XML"]
    doxygenXML --> integrateDoxy
    processRST --> integrateDoxy
    
    integrateDoxy --> generateHTML
    integrateDoxy --> generatePDF
    
    generateHTML --> htmlDocs
    generatePDF --> pdfDocs
    generateHTML --> epubDocs
```

Sources:
- [docs/conf.py:1-35]()
- [.readthedocs.yaml:1-19]()

The documentation build process is orchestrated by Sphinx, which is configured through `docs/conf.py`. When building the documentation:

1. Sphinx loads the configuration from `conf.py`
2. The `rocm_docs` object runs Doxygen to generate XML from code comments
3. Sphinx processes the RST files and integrates the Doxygen output
4. Sphinx generates HTML, PDF, and EPUB documentation

The documentation can be built through:
- ReadTheDocs automated builds
- Local builds using `sphinx-build`

## Documentation Content Organization

The documentation content is organized according to the table of contents defined in `docs/sphinx/_toc.yml.in`. This structure is processed by Sphinx to generate the navigation for the documentation website.

The main sections are:

1. **Introduction**: What is rocBLAS
2. **Installation**: Linux and Windows installation guides
3. **Conceptual**: Design notes and architecture
4. **How-to**: Programming guides and tutorials
5. **Examples**: Sample code
6. **API Reference**:
   - Data types
   - Enumerations
   - Helper functions
   - Level 1, 2, and 3 BLAS functions
   - Extensions
   - Beta features
   - Memory allocation
   - Deprecations
7. **About**: License, references, acknowledgements

Sources:
- [docs/sphinx/_toc.yml.in:1-63]()
- [docs/index.rst:1-52]()

## Contributing to Documentation

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        identify["Identify Documentation Need"]
        create["Create/Edit Documentation Files"]
        test["Test Documentation Locally"]
        submit["Submit Pull Request"]
        review["Code Review"]
        merge["Merge and Publish"]
    end

    identify --> create
    create --> test
    test --> submit
    submit --> review
    review --> merge
```

Sources:
- [.github/CODEOWNERS:1-11]()
- [docs/how-to/Contributors_Guide.rst:1-13]()

Contributing to rocBLAS documentation follows a standard GitHub workflow:

1. Identify documentation needs or issues
2. Create or edit documentation files
3. Test the documentation locally using Sphinx
4. Submit a pull request
5. Undergo code review by documentation owners
6. Merge and publish

Documentation changes are reviewed by the rocBLAS team and the ROCm documentation team, as specified in the `.github/CODEOWNERS` file.

## CI/CD and Maintenance

The documentation system is integrated with CI/CD pipelines to ensure quality and up-to-date content:

1. **Dependency Management**: Dependabot automatically updates documentation dependencies
2. **Testing**: Documentation builds are tested as part of the CI pipeline
3. **Ownership**: Documentation is owned by both the rocBLAS team and the ROCm documentation team

Sources:
- [.github/dependabot.yml:1-20]()
- [.github/CODEOWNERS:1-11]()
- [CHANGELOG.md:1-69]()

## Documentation Outputs and Access

The documentation is published in several formats:

1. **HTML**: Available on the [ROCm Documentation website](https://rocm.docs.amd.com/projects/rocBLAS/en/latest/index.html)
2. **PDF**: Available for download from the website
3. **EPUB**: Available for download from the website

The documentation is also accessible through ReadTheDocs directly.

Sources:
- [CHANGELOG.md:1-5]()
- [.readthedocs.yaml:1-19]()

## Logging Documentation

One notable feature of the rocBLAS documentation is the comprehensive coverage of the logging system, which is important for debugging and performance analysis:

```mermaid
flowchart TD
    subgraph "Logging Configuration"
        envVars["Environment Variables<br>ROCBLAS_LAYER, ROCBLAS_LOG_*"]
        handleConfig["Handle Configuration<br>rocblas_handle"]
    end

    subgraph "Logging Types"
        trace["Trace Logging<br>Function Calls"]
        bench["Bench Logging<br>Benchmark Commands"]
        profile["Profile Logging<br>YAML Performance Data"]
        internal["Internal API Logging<br>Backend Info"]
    end

    subgraph "Logging Outputs"
        stdErr["Standard Error<br>(Default)"]
        logFiles["Log Files<br>(Configurable)"]
        rocTX["rocTX Integration<br>(Advanced Profiling)"]
    end

    envVars --> trace
    envVars --> bench
    envVars --> profile
    envVars --> internal
    
    handleConfig --> trace
    handleConfig --> bench
    handleConfig --> profile
    
    trace --> stdErr
    trace --> logFiles
    trace --> rocTX
    
    bench --> stdErr
    bench --> logFiles
    bench --> rocTX
    
    profile --> stdErr
    profile --> logFiles
    
    internal --> stdErr
    internal --> logFiles
```

Sources:
- [docs/how-to/logging-in-rocblas.rst:1-126]()

The logging system in rocBLAS is extensively documented, providing users with multiple options for debugging and performance analysis. It supports four types of logging (trace, bench, profile, and internal API) that can be configured through environment variables and directed to standard error or log files.