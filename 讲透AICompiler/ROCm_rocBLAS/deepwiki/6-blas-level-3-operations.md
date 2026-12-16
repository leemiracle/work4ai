<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 6 BLAS Level 3 Operations · fetched 2026-11-17 -->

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

