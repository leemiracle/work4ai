<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 4 BLAS Level 1 Operations · fetched 2026-11-17 -->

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

