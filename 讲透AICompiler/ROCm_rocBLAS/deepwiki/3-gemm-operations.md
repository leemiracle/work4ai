<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 3 GEMM Operations · fetched 2026-11-17 -->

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

