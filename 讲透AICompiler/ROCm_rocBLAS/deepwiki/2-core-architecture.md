<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 2 Core Architecture · fetched 2026-11-17 -->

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

