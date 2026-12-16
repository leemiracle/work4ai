<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 5 BLAS Level 2 Operations · fetched 2026-11-17 -->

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

