<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 7 Advanced Features · fetched 2026-11-17 -->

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

