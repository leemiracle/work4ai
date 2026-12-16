<!-- source: DeepWiki mcp.deepwiki.com · repo xlite-dev/LeetCUDA · page 4 Kernel Library · fetched 2026-11-17 -->

# Kernel Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the fundamental kernel implementations (Easy ⭐ to Medium ⭐⭐ difficulty) in the LeetCUDA repository. These kernels serve as building blocks for deep learning operations, implementing common operations with progressive optimization techniques. The library covers over 150 kernel variants spanning elementwise operations, activation functions, normalization layers, reduction operations, and matrix utilities.

The kernels are organized by difficulty level following the "using first, then using well" philosophy, starting with simple scalar implementations and progressing to highly optimized vectorized and shared memory versions.

## Kernel Categories Overview

```mermaid
graph TB
    subgraph "Kernel Library (Easy ⭐ to Medium ⭐⭐)"
        Elementwise["Elementwise Operations"]
        Activations["Activation Functions"]
        Norms["Normalization Layers"]
        Softmax["Softmax Variants"]
        Transpose["Matrix Transpose"]
        Reduce["Reduction Operations"]
        Utilities["Utility Operations"]
    end
    
    subgraph "Elementwise & Point-wise"
        Elementwise --> elem_add["elementwise_f32/f16"]
        Elementwise --> elem_vec["elementwise_f32x4/f16x8"]
        Activations --> relu["relu_f32/f16"]
        Activations --> gelu["gelu_f32/f16"]
        Activations --> sigmoid["sigmoid_f32/f16"]
        Activations --> swish["swish_f32/f16"]
        Activations --> elu["elu_f32/f16"]
        Activations --> hardswish["hardswish_f32/f16"]
        Activations --> hardshrink["hardshrink_f32/f16"]
    end
    
    subgraph "Normalization & Aggregation"
        Norms --> layer_norm["layer_norm_f32/f16"]
        Norms --> rms_norm["rms_norm_f32/f16"]
        Softmax --> safe_softmax["safe_softmax_f32"]
        Softmax --> online_softmax["online_safe_softmax"]
        Reduce --> warp_reduce["warp_reduce_*"]
        Reduce --> block_reduce["block_all_reduce_*"]
    end
    
    subgraph "Matrix Operations"
        Transpose --> trans_naive["mat_trans_f32_col2row"]
        Transpose --> trans_vec["mat_trans_f32x4"]
        Transpose --> trans_cute["mat_trans_cute"]
        Utilities --> dot_prod["dot_product_f32/f16"]
        Utilities --> embedding["embedding_f32/f16"]
        Utilities --> rope["rope_f32"]
        Utilities --> histogram["histogram_i32"]
    end
    
    subgraph "Optimization Levels"
        O1["Scalar (baseline)"]
        O2["Vectorized (x2/x4/x8)"]
        O3["Packed LDST (128-bit)"]
        O4["Shared Memory + Tiling"]
        O5["Bank Conflict Free"]
    end
    
    elem_add & relu & layer_norm --> O1
    elem_vec & gelu & rms_norm --> O2
    Activations & Norms --> O3
    Transpose & Softmax --> O4
    trans_cute & trans_vec --> O5
```

Sources:
- README.md:215-341
- kernels/elementwise/elementwise.cu
- kernels/relu/relu.cu
- kernels/gelu/gelu.cu
- kernels/sigmoid/sigmoid.cu
- kernels/layer-norm/layer_norm.cu
- kernels/rms-norm/rms_norm.cu
- kernels/softmax/softmax.cu
- kernels/mat-transpose/mat_transpose.cu
- kernels/reduce/block_all_reduce.cu

## Kernel Organization and Progression

The kernel library follows a systematic progression from simple to optimized implementations:

| Difficulty | Optimization Focus | Example Kernels | Performance Gain |
|------------|-------------------|-----------------|------------------|
| Easy ⭐ | Scalar operations, basic parallelism | `elementwise_f32`, `relu_f32`, `sigmoid_f32` | Baseline |
| Easy ⭐ | Simple vectorization (x2/x4) | `elementwise_f32x4`, `relu_f16x2` | 2-3x |
| Medium ⭐⭐ | Advanced vectorization (x8) | `elementwise_f16x8`, `gelu_f16x8` | 3-5x |
| Medium ⭐⭐ | Packed memory access (128-bit) | `elementwise_f16x8_pack`, `sigmoid_f16x8_pack` | 4-6x |
| Medium ⭐⭐ | Shared memory + tiling | `mat_trans_f32x4_shared`, `softmax_f32x4` | 5-10x |
| Medium ⭐⭐ | Bank conflict free + swizzle | `mat_trans_f32x4_shared_bcf`, `block_all_reduce` | 6-12x |

Each kernel demonstrates specific optimization techniques that are progressively introduced:

**Easy Kernels** teach:
- Basic thread-to-data mapping
- Coalesced memory access
- Simple vectorization (float4, half2)

**Medium Kernels** introduce:
- Advanced vectorization (half8, 128-bit packed loads/stores)
- Shared memory usage and tiling
- Warp-level and block-level reductions
- Bank conflict avoidance
- Online algorithms for single-pass computation

Sources:
- README.md:213-217
- CONTRIBUTE.md:1-100

## Data Type Support

The kernel library provides comprehensive support for multiple data types with varying precision and performance characteristics:

```mermaid
graph LR
    subgraph "Element Types"
        FP32["FP32 (float)"]
        FP16["FP16 (half)"]
        BF16["BF16 (bfloat16)"]
        FP8_E4M3["FP8 E4M3"]
        FP8_E5M2["FP8 E5M2"]
        INT32["INT32"]
        INT8["INT8"]
    end
    
    subgraph "Accumulation Types"
        ACC_FP32["FP32 Accumulation"]
        ACC_FP16["FP16 Accumulation"]
        ACC_BF16["BF16 Accumulation"]
        ACC_INT32["INT32 Accumulation"]
    end
    
    subgraph "Vectorization"
        VEC_X2["x2 (64-bit)"]
        VEC_X4["x4 (128-bit)"]
        VEC_X8["x8 (256-bit)"]
        VEC_X16["x16 (512-bit)"]
    end
    
    FP32 --> VEC_X4
    FP16 --> VEC_X2
    FP16 --> VEC_X8
    BF16 --> VEC_X8
    FP8_E4M3 --> VEC_X16
    FP8_E5M2 --> VEC_X16
    INT8 --> VEC_X16
    
    FP16 --> ACC_FP32
    FP16 --> ACC_FP16
    BF16 --> ACC_FP32
    BF16 --> ACC_BF16
    FP8_E4M3 --> ACC_FP16
    FP8_E5M2 --> ACC_FP16
    INT8 --> ACC_INT32
```

**Precision Strategies:**
- `f32`: Standard FP32 computation for maximum accuracy
- `f16_f16`: FP16 input/output with FP16 accumulation for maximum speed
- `f16_f32`: FP16 input/output with FP32 accumulation for balanced speed/accuracy
- `bf16_f32`: BF16 input/output with FP32 accumulation for training stability
- `fp8_f16`: FP8 input with FP16 accumulation for modern GPU acceleration
- `i8_i32`: INT8 input with INT32 accumulation for quantized inference

Sources:
- README.md:218-303
- kernels/reduce/block_all_reduce.cu:1-50
- kernels/layer-norm/layer_norm.cu:1-30
- kernels/rms-norm/rms_norm.cu:1-30

## Common Optimization Techniques

All kernels in the library employ a common set of optimization techniques that are progressively introduced across difficulty levels:

### Memory Access Optimizations

1. **Vectorization**: Using vector types (float4, half2, half8) to reduce memory transactions
   - Scalar: 1 element per load/store
   - x2: 2 elements (64-bit)
   - x4: 4 elements (128-bit)
   - x8: 8 elements (256-bit, for FP16/BF16)
   - x16: 16 elements (512-bit, for FP8/INT8)

2. **Packed Memory Access**: 128-bit aligned loads and stores for maximum bandwidth
   - Implemented via `_pack` suffixed kernels
   - Requires proper alignment of input/output tensors

3. **Coalesced Access**: Ensuring adjacent threads access adjacent memory locations

### Compute Optimizations

1. **Warp-level Primitives**: Using warp shuffle operations for efficient intra-warp communication
   - `__shfl_xor_sync`, `__shfl_down_sync` for reductions
   - Enables fast parallel reductions without shared memory

2. **Block-level Reductions**: Hierarchical reduction combining warp and block levels
   - Warp-level reduction first
   - Shared memory for inter-warp communication
   - Final reduction by single warp

3. **Online Algorithms**: Single-pass algorithms that avoid multiple memory passes
   - Online softmax using Welford's method
   - Reduces memory bandwidth requirements

### Shared Memory Optimizations

1. **Shared Memory Tiling**: Using on-chip shared memory as a cache
   - Reduces global memory accesses
   - Enables data reuse across threads

2. **Bank Conflict Avoidance**: Techniques to eliminate shared memory bank conflicts
   - Padding: Adding extra columns to arrays
   - Swizzling: XOR-based address transformation

3. **Double Buffering**: Overlapping computation and memory access
   - Used in transpose and reduction kernels

Sources:
- kernels/mat-transpose/mat_transpose.cu:1-274
- kernels/softmax/softmax.cu:1-390
- kernels/reduce/block_all_reduce.cu:1-200

## Matrix Transpose

Matrix transpose operations are fundamental in optimizing memory access patterns for tensor operations. The LeetCUDA repository implements multiple variants of matrix transpose with different optimization techniques.

### Matrix Transpose Kernel Hierarchy

```mermaid
graph TD
    subgraph "Matrix Transpose Kernels"
        Basic["Basic Implementations"]
        Vectorized["Vectorized Access"]
        SharedMem["Shared Memory Optimizations"]
        CuTe["CuTe API Implementations"]
    end
    
    Basic --> col2row["mat_transpose_f32_col2row"]
    Basic --> row2col["mat_transpose_f32_row2col"]
    Basic --> diag["mat_transpose_f32_diagonal2d"]
    
    Vectorized --> vec_col2row["mat_transpose_f32x4_col2row"]
    Vectorized --> vec_row2col["mat_transpose_f32x4_row2col"]
    
    SharedMem --> shared_col2row["mat_transpose_f32x4_shared_col2row2d"]
    SharedMem --> shared_row2col["mat_transpose_f32x4_shared_row2col2d"]
    SharedMem --> bcf_col2row["mat_transpose_f32x4_shared_bcf_col2row2d"]
    SharedMem --> bcf_row2col["mat_transpose_f32x4_shared_bcf_row2col2d"]
    
    CuTe --> cute_reg["mat_transpose_cute_*_reg"]
    CuTe --> cute_smem["mat_transpose_cute_*_smem"]
    CuTe --> cute_swizzle["mat_transpose_cute_*_swizzled"]
    CuTe --> cute_vec["mat_transpose_cute_*_vectorized"]
```

Sources:
- kernels/mat-transpose/mat_transpose.cu
- kernels/mat-transpose/mat_transpose_cute.cu

### Implementation Variants

The matrix transpose implementations include:

1. **Basic Implementations**:
   - `mat_transpose_f32_col2row_kernel`: Basic column-to-row transposition
   - `mat_transpose_f32_row2col_kernel`: Basic row-to-column transposition

2. **Vectorized Implementations**:
   - `mat_transpose_f32x4_col2row_kernel`: Uses float4 vectorized memory access 
   - `mat_transpose_f32x4_row2col_kernel`: Uses float4 vectorized memory access

3. **Shared Memory Implementations**:
   - `mat_transpose_f32x4_shared_col2row2d_kernel`: Uses shared memory as a buffer
   - `mat_transpose_f32x4_shared_row2col2d_kernel`: Uses shared memory as a buffer
   - `mat_transpose_f32x4_shared_bcf_col2row2d_kernel`: Bank conflict free version
   - `mat_transpose_f32x4_shared_bcf_row2col2d_kernel`: Bank conflict free version

4. **CuTe API Implementations**:
   - Register-based: Direct register-to-register copying
   - Shared memory: Using SMEM as intermediate storage
   - Swizzled: SMEM with address swizzling to avoid bank conflicts
   - Vectorized: Using CuTe's vectorization capabilities

These implementations use various memory access patterns, threading schemes, and optimization techniques to maximize performance for different matrix shapes and sizes.

Sources:
- kernels/mat-transpose/mat_transpose.cu:27-274
- kernels/mat-transpose/mat_transpose_cute.cu:10-449

### Performance Optimizations

The matrix transpose utilities employ several optimization techniques:

1. **Vectorization**: Using vector load/store operations (float4) to reduce memory transactions
2. **Shared Memory**: Using on-chip shared memory for faster access
3. **Bank Conflict Resolution**: Adding padding or using swizzling to avoid bank conflicts
4. **Diagonal Block Access**: Special optimization for square matrices
5. **2D Thread Blocks**: For better spatial locality in memory access

The bank-conflict-free (BCF) implementations are particularly important as they avoid shared memory bank conflicts by adjusting the memory layout:

```mermaid
flowchart LR
    subgraph "Shared Memory Access"
        Standard["Standard Access Pattern"]
        BCF["Bank Conflict Free Pattern"]
    end
    
    Standard --> |"Threads access same bank"| Conflicts["Bank Conflicts"]
    BCF --> |"Padding/swizzling"| NoBankConflict["No Bank Conflicts"]
    
    subgraph "Implementation"
        BCF_Array["__shared__ float tile[DIM][DIM+PAD]"]
        Swizzle["Swizzle<S, 0, S>{}"]
    end
```

Sources:
- kernels/mat-transpose/mat_transpose.cu:205-274
- kernels/mat-transpose/mat_transpose_cute.cu:195-243

### Performance Comparison

According to the benchmarks provided in `mat_transpose.py`, the optimized implementations show significant performance improvements over basic versions:

| Implementation | Performance Characteristics |
|----------------|----------------------------|
| Basic | Simple but inefficient memory access patterns |
| Vectorized | 2-3x faster due to coalesced memory access |
| Shared Memory | 3-5x faster for large matrices |
| Bank Conflict Free | Additional 10-20% improvement over shared memory |
| CuTe Vectorized | Best performance for aligned data |

For a 4096×4096 matrix, the most optimized implementations (`mat_transpose_cute_row_rvectorized` and `mat_transpose_f32x4_shared_bcf`) are up to 5x faster than the basic implementation.

Sources:
- kernels/mat-transpose/README.md:41-266
- kernels/mat-transpose/mat_transpose.py:27-112

## Softmax

Softmax is a critical operation in attention mechanisms, used to normalize attention scores. The LeetCUDA repository implements several variants of softmax with different optimization techniques.

### Softmax Kernel Hierarchy

```mermaid
graph TD
    subgraph "Softmax Kernels"
        Standard["Standard Softmax"]
        Safe["Safe Softmax"]
        Online["Online Softmax"]
    end
    
    Standard --> f32_per_token["softmax_f32_per_token_kernel"]
    Standard --> f32x4_per_token["softmax_f32x4_per_token_kernel"]
    
    Safe --> safe_f32["safe_softmax_f32_per_token_kernel"]
    Safe --> safe_f32x4["safe_softmax_f32x4_per_token_kernel"]
    Safe --> safe_f16_f32["safe_softmax_f16_f32_per_token_kernel"]
    Safe --> safe_f16x2["safe_softmax_f16x2_f32_per_token_kernel"]
    Safe --> safe_f16x8["safe_softmax_f16x8_pack_f32_per_token_kernel"]
    
    Online --> online_f32["online_safe_softmax_f32_per_token_kernel"]
    Online --> online_f32x4["online_safe_softmax_f32x4_pack_per_token_kernel"]
    
    subgraph "Reduction Operations"
        warp_reduce["warp_reduce_*"]
        block_reduce["block_reduce_*"]
    end
    
    Standard & Safe & Online --> warp_reduce
    Standard & Safe & Online --> block_reduce
```

Sources:
- kernels/softmax/softmax.cu:20-390

### Implementation Variants

The softmax implementations include:

1. **Standard Softmax**:
   - `softmax_f32_per_token_kernel`: Basic per-token softmax
   - `softmax_f32x4_per_token_kernel`: Vectorized version using float4

2. **Safe Softmax**:
   - `safe_softmax_f32_per_token_kernel`: Numerically stable softmax using max subtraction
   - `safe_softmax_f32x4_per_token_kernel`: Vectorized safe softmax
   - Mixed precision variants: `safe_softmax_f16_f32_per_token_kernel`, `safe_softmax_f16x2_f32_per_token_kernel`, `safe_softmax_f16x8_pack_f32_per_token_kernel`

3. **Online Softmax**:
   - `online_safe_softmax_f32_per_token_kernel`: Single-pass online algorithm
   - `online_safe_softmax_f32x4_pack_per_token_kernel`: Vectorized online algorithm

Each of these variants is optimized for different use cases, precision requirements, and performance targets.

Sources:
- kernels/softmax/softmax.cu:153-390
- kernels/softmax/README.md:5-16

### Optimization Techniques

The softmax implementations employ several optimization techniques:

1. **Numerical Stability**: Safe variants subtract the maximum value to avoid overflow
2. **Vectorization**: Using float4/half2/half8 vectorized memory access
3. **Warp and Block Reduction**: Efficient parallel reductions for sum and max
4. **Online Algorithm**: Single-pass algorithm that avoids a separate max-finding pass
5. **Mixed Precision**: Computing in FP32 while storing in FP16/BF16 for accuracy

The online algorithm is particularly interesting as it computes max and sum in a single pass:

```mermaid
flowchart LR
    subgraph "Softmax Algorithms"
        Standard["Two-Pass Algorithm"]
        Online["Online Algorithm"]
    end
    
    Standard --> FindMax["Find max(x)"]
    FindMax --> SubMax["x - max(x)"]
    SubMax --> Exp["exp(x - max(x))"]
    Exp --> Sum["Sum exp values"]
    Sum --> Div["Normalize by sum"]
    
    Online --> MD["Track max and denominator"]
    MD --> |"For each x"| Update["Update (max, denom)"]
    Update --> |"Loop"| MD
    MD --> Final["Compute final result"]
```

The online algorithm uses an MD (max-denominator) data structure to track both the maximum value and the denominator in a single pass, which is more efficient for large tensors.

Sources:
- kernels/softmax/softmax.cu:21-61
- kernels/softmax/softmax.cu:314-390

### Performance Comparison

According to the benchmarks provided in `softmax.py`, the optimized implementations show significant performance improvements:

| Implementation | Performance Characteristics for 4096×1024 |
|----------------|------------------------------------------|
| Standard | Baseline performance |
| Vectorized (float4) | 3-4x faster than standard |
| Safe | Numerically stable but ~1.5x slower |
| Online | Similar to vectorized but numerically stable |
| FP16 Vectorized | Fastest (up to 5x over standard) for half precision |

The `safe_softmax_f16x8_pack_f32_per_token_kernel` implementation is particularly efficient for large matrices, offering the best performance when using half precision.

Sources:
- kernels/softmax/README.md:30-112
- kernels/softmax/softmax.py:70-139


## Integration with Main Components

The utility kernels integrate with the main LeetCUDA components in several ways:

1. **Matrix Transpose**:
   - Used in FlashAttention to optimize memory access patterns for Q, K, and V tensors
   - Supports efficient tensor layout transformations in HGEMM implementations

2. **Softmax**:
   - Core operation in attention mechanisms to normalize attention scores
   - Different variants (standard, safe, online) are used depending on precision requirements

3. **Merge Attention States**:
   - Specifically designed for FlashAttention split key-value processing
   - Enables efficient distributed processing of attention computation

```mermaid
flowchart TD
    subgraph "FlashAttention Pipeline"
        QKV["QKV Tensors"]
        QK_Mult["Q·K^T Multiplication"]
        Attn_Scores["Attention Scores"]
        Attn_Output["Attention Output"]
    end
    
    subgraph "Utility Kernels"
        MT["Matrix Transpose"]
        SM["Softmax"]
        MAS["Merge Attention States"]
    end
    
    QKV --> |"Layout transformation"| MT
    MT --> QK_Mult
    QK_Mult --> Attn_Scores
    Attn_Scores --> |"Score normalization"| SM
    SM --> |"Split-KV processing"| MAS
    MAS --> Attn_Output
```

Sources:
- kernels/openai-triton/merge-attn-states/README.md:1-5
- kernels/openai-triton/merge-attn-states/test_merge_attn_states.py:11-12

## Summary

The utility kernels in LeetCUDA provide optimized implementations of common operations needed for high-performance GPU computing. These kernels demonstrate various optimization techniques including:

1. **Memory access optimization**: Vectorization, shared memory usage, bank conflict resolution
2. **Algorithmic optimizations**: Numerically stable computation, online algorithms
3. **CUDA programming practices**: Templating, kernel specialization, thread organization

By providing these optimized utility kernels, LeetCUDA enables higher performance in its main components (FlashAttention and HGEMM), particularly for operations that are frequently executed or are potential bottlenecks in deep learning workloads.

---

