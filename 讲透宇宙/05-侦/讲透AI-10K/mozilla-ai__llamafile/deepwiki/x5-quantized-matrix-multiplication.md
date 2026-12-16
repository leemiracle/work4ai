<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · extra page Quantized Matrix Multiplication · fetched 2026-11-19 -->

# Quantized Matrix Multiplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/building_dlls.md](docs/building_dlls.md)
- [llamafile/iqk_mul_mat.inc](llamafile/iqk_mul_mat.inc)
- [llamafile/iqk_mul_mat_amd_avx2.cpp](llamafile/iqk_mul_mat_amd_avx2.cpp)
- [llamafile/iqk_mul_mat_amd_zen4.cpp](llamafile/iqk_mul_mat_amd_zen4.cpp)
- [llamafile/tinyblas_cpu_sgemm_amd_zen4.cpp](llamafile/tinyblas_cpu_sgemm_amd_zen4.cpp)
- [llamafile/vulkan.bat](llamafile/vulkan.bat)
- [tests/backend_ops_harness.cpp](tests/backend_ops_harness.cpp)

</details>



## Purpose and Scope

This page documents the IQK (Iwan's Quant Kernels) quantized matrix multiplication implementation for CPU backends. These kernels perform matrix-matrix and matrix-vector multiplication on quantized weight matrices (Q4_0, Q8_0, Q8_K, and other formats) using SIMD-optimized unpacking and computation strategies. The implementation achieves 150-400% speedup over baseline approaches for prompt processing by reusing unpacked quantized values across multiple Q8 columns through sophisticated tiling.

For floating-point matrix multiplication (F32, F16, BF16), see [CPU GEMM Optimization](4.2.1). For GPU-based quantized kernels, see [GPU GEMM Kernels](4.3.4).

**Sources:** [llamafile/iqk_mul_mat.inc:61-77]()

## Supported Quantization Formats

The IQK kernels support the following quantization formats for the weight matrix (A):

| Format | Bits per Weight | Block Size | Architecture Support |
|--------|----------------|------------|---------------------|
| Q4_0 | 4-bit | 32 elements | AVX2, AVX512, ARM DOTPROD |
| Q8_0 | 8-bit | 32 elements | AVX2, AVX512, ARM DOTPROD |
| Q8_K | 8-bit | 256 elements | AVX2, AVX512, ARM DOTPROD |
| Q4_K | 4-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q5_K | 5-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q6_K | 6-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q2_K | 2-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q3_K | 3-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| IQ4_XS | 4-bit i-quant | 256 elements | AVX2, AVX512 (Zen4) |

All formats operate on block-quantized data where each block contains packed integer values and associated scaling factors. The activation matrix (B) is typically quantized to `GGML_TYPE_Q8_0` or `GGML_TYPE_Q8_K` format at runtime for optimal dot product computation.

**Sources:** [llamafile/iqk_mul_mat.inc:61-77](), [llamafile/iqk_mul_mat.inc:145-148]()

## Architecture-Specific Implementations

### Compilation Targets

The build system compiles separate kernel variants for different CPU architectures by including the template header with specific macros. For instance, Zen4-specific optimizations for matrix multiplication and MoE are gated by architecture defines.

```mermaid
graph TB
    subgraph "Source Files"
        IQK_INC["iqk_mul_mat.inc<br/>Template Implementation"]
    end
    
    subgraph "x86_64 Variants"
        AVX2["iqk_mul_mat_amd_avx2.cpp<br/>Includes .inc directly"]
        ZEN4["iqk_mul_mat_amd_zen4.cpp<br/>Defines iqk_mul_mat_zen4"]
    end
    
    subgraph "Code Entities"
        IQK_DEFAULT["iqk_mul_mat()"]
        IQK_ZEN4["iqk_mul_mat_zen4()"]
        IQK_MOE_ZEN4["iqk_mul_mat_moe_zen4()"]
    end
    
    IQK_INC --> AVX2
    IQK_INC --> ZEN4
    
    AVX2 -.defines.-> IQK_DEFAULT
    ZEN4 -.defines.-> IQK_ZEN4
    ZEN4 -.defines.-> IQK_MOE_ZEN4
```

**Sources:** [llamafile/iqk_mul_mat_amd_avx2.cpp:1-3](), [llamafile/iqk_mul_mat_amd_zen4.cpp:1-5]()

### Runtime Dispatch

The selection logic identifies the best kernel based on the `GGML_TYPE` of the input tensors and CPU features. The `llamafile_sgemm` dispatcher (often aliased to architecture-specific versions like `llamafile_sgemm_amd_zen4`) selects between floating-point BLAS and IQK quantized paths.

```mermaid
graph TD
    START["llamafile_sgemm_impl()"]
    TYPE_CHECK{"Atype?"}
    
    TYPE_F32["GGML_TYPE_F32"]
    TYPE_Q4_0["GGML_TYPE_Q4_0"]
    TYPE_Q8_0["GGML_TYPE_Q8_0"]
    
    SIMD_LEVEL{"SIMD Level?"}
    
    ZEN4_IQK["iqk_mul_mat_zen4"]
    AVX2_IQK["iqk_mul_mat (AVX2)"]
    TINYBLAS["tinyBLAS CPU Kernel"]
    
    START --> TYPE_CHECK
    TYPE_CHECK --> TYPE_F32 --> TINYBLAS
    TYPE_CHECK --> TYPE_Q4_0 --> SIMD_LEVEL
    TYPE_CHECK --> TYPE_Q8_0 --> SIMD_LEVEL
    
    SIMD_LEVEL -->|Zen4| ZEN4_IQK
    SIMD_LEVEL -->|AVX2| AVX2_IQK
```

**Sources:** [llamafile/tinyblas_cpu_sgemm_amd_zen4.cpp:1-5](), [llamafile/iqk_mul_mat.inc:145-148]()

## IQK Implementation Architecture

### Core Abstraction: MulMat Class

The IQK implementation uses a `MulMat` class that manages function pointers for different row-tile sizes (up to 8 rows). It uses `IQK_NOINLINE` to prevent compiler regressions in critical paths and `IQK_ALWAYS_INLINE` for performance-sensitive helper functions.

```mermaid
classDiagram
    class MulMat {
        +array~mul_mat_t, 8~ funcs
        +mul_mat_NxM(n, vx, bx, info, nrc_x, nrc_y)
        +set_mul_mat(typeA, ne00, mm, row_size_q8, Ny) bool$
        +set_functions~Dequantizer~(m) void$
    }
    
    class mul_mat_t {
        <<function pointer>>
        void (n, vx, bx, info, nrc_x)
    }
    
    class DataInfo {
        +float* s
        +const char* cy
        +size_t bs, by
        +int cur_y, ne11
        +mmid_row_mapping* row_mapping
        +src1_row(iy) const char*
        +dst_row(iy) float*
        +store(ix, iy, result)
    }
    
    MulMat --> mul_mat_t : uses specialized variants
    MulMat ..> DataInfo : state container
```

**Sources:** [llamafile/iqk_mul_mat.inc:33-39](), [llamafile/iqk_mul_mat.inc:85-148]()

### Data Flow and Tiling

The `mul_mat_NxM` function implements a tiling strategy with a default `k_x_step = 64`. This works by partitioning the work into tiles that fit efficiently in CPU caches.

1.  **Tile Iteration**: The outer loops iterate over columns (`ix`) in steps of 64.
2.  **Row Batching**: It batches rows (`iy`) based on the number of available specialized functions in `funcs`.
3.  **Kernel Execution**: The specialized kernel (e.g., `funcs.back()`) is called to perform the dot products for the current tile.

**Sources:** [llamafile/iqk_mul_mat.inc:125-144]()

### Memory Mapping and Indirect Addressing

The `DataInfo` struct provides `src1_row` and `dst_row` methods that support both direct contiguous access and indirect mapping via `mmid_row_mapping`. This indirection is crucial for Mixture of Experts (MoE) where tokens may be routed to non-contiguous expert weights.

**Sources:** [llamafile/iqk_mul_mat.inc:90-118]()

## SIMD Unpacking Strategies

### ARM NEON Optimization
For ARM architectures, IQK utilizes packed block types to minimize load instructions and ensure correct alignment for NEON intrinsics:
- `block_q8_1_x4`: Groups 4 `block_q8_1` structures.
- `block_q8_0_x4`: Groups 4 `block_q8_0` structures.

**Sources:** [llamafile/iqk_mul_mat.inc:46-57]()

### Q4 Scale Processing
The `make_q4_scales` function efficiently unpacks 4-bit scales into 32-bit auxiliary buffers using bitwise shifts and masks, preparing them for vectorized scaling of dot product results.

**Sources:** [llamafile/iqk_mul_mat.inc:150-159]()

### Bit Manipulation Helpers
The implementation includes large lookup tables like `keven_signs` (128 entries) to accelerate sign extraction and bit-level manipulations during the unpacking of i-quant and k-quant formats.

**Sources:** [llamafile/iqk_mul_mat.inc:161-176]()

## Numerical Consistency and Validation

To ensure that these optimized quantized kernels maintain mathematical parity with standard implementations, llamafile provides the `backend_ops_test` harness. This tool compares the output of the IQK-accelerated CPU path against reference implementations.

- **Gate Mechanism**: The harness wires `test-backend-ops` into llamafile's runtime loading path through functions like `llamafile_has_metal` or `llamafile_has_cuda`.
- **Toggle**: Users can set `LLAMAFILE_DISABLE_SGEMM=1` to bypass IQK/tinyBLAS and use vanilla GGML code for attribution of numerical discrepancies.

**Sources:** [tests/backend_ops_harness.cpp:18-78](), [docs/building_dlls.md:78-109]()

---

