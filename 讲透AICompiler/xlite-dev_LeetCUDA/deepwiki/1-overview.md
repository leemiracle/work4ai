<!-- source: DeepWiki mcp.deepwiki.com · repo xlite-dev/LeetCUDA · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



LeetCUDA is a learning-focused repository containing 200+ CUDA kernel implementations with PyTorch bindings, organized by difficulty from Easy ⭐ to Hard++ ⭐⭐⭐⭐⭐. The repository demonstrates progressive optimization techniques for GPU computing, with flagship implementations achieving 98-100% of cuBLAS performance for HGEMM and ~1.5x speedup over FlashAttention-2 for certain attention workloads.

## Purpose and Philosophy

LeetCUDA serves as both a learning resource and performance reference for CUDA kernel development:

- **Structured Learning Path**: Kernels are organized in five difficulty levels, teaching CUDA optimization techniques from basic vectorization to advanced Tensor Core programming
- **"Using First, Then Using Well"**: Start with simple implementations to understand concepts, then progressively optimize
- **Performance Benchmarking**: All implementations include performance comparisons against established baselines (cuBLAS, FlashAttention-2, SDPA)
- **Production-Quality Code**: Flagship implementations (HGEMM, FlashAttention-2 MMA, FFPA Attention) achieve competitive or superior performance to industry-standard libraries

The repository contains 200+ kernels spanning element-wise operations, matrix transpose, reductions, normalization layers, softmax, GEMV/GEMM, and attention mechanisms.

Sources: [README.md:1-16](), [README.md:199-214]()

## Kernel Organization by Difficulty

LeetCUDA organizes 200+ kernels into five difficulty levels, each introducing progressively advanced optimization techniques:

#### Kernel Difficulty Progression

```mermaid
graph TB
    subgraph "Easy ⭐ (40+ kernels)"
        E1["elementwise_f32/f16"]
        E2["histogram_i32"]
        E3["sigmoid/relu/gelu/swish"]
        E4["embedding_f32/f16"]
        E1 -.teaches.-> VEC1["Vectorization x2/x4/x8"]
        E1 -.teaches.-> PACK1["128-bit packed LDST"]
    end
    
    subgraph "Medium ⭐⭐ (80+ kernels)"
        M1["mat_transpose"]
        M2["block_all_reduce"]
        M3["softmax/safe_softmax"]
        M4["layer_norm/rms_norm"]
        M5["rope/dot_product"]
        M1 -.teaches.-> SMEM1["Shared memory tiling"]
        M2 -.teaches.-> WARP1["Warp-level primitives"]
        M3 -.teaches.-> ONLINE["Online algorithms"]
    end
    
    subgraph "Hard ⭐⭐⭐ (60+ kernels)"
        H1["sgemv/hgemv"]
        H2["sgemm/hgemm naive"]
        H3["hgemm_sliced_k"]
        H4["hgemm_wmma/mma"]
        H2 -.teaches.-> TILE1["Block/thread tiling"]
        H3 -.teaches.-> DBUF["Double buffering"]
        H4 -.teaches.-> TC1["Tensor Cores WMMA/MMA"]
    end
    
    subgraph "Hard+ ⭐⭐⭐⭐ (30+ kernels)"
        HP1["flash_attn_mma_split_kv"]
        HP2["flash_attn_mma_split_q"]
        HP3["flash_attn_shared_kv/qkv"]
        HP4["flash_attn_tiling_qk/qkv"]
        HP1 -.teaches.-> SWIZ1["SMEM swizzling"]
        HP3 -.teaches.-> PREFETCH["Prefetching s2r/g2s"]
        HP4 -.teaches.-> STAGE["Multi-stage pipeline"]
    end
    
    subgraph "Hard++ ⭐⭐⭐⭐⭐ (10+ kernels)"
        HPP1["ffpa_attn L1/L2/L3"]
        HPP2["ffpa mixed precision"]
        HPP1 -.teaches.-> TILING["Fine-grained tiling"]
        HPP1 -.teaches.-> O1["O(1) SRAM complexity"]
    end
    
    E1 --> M1
    M1 --> H1
    H1 --> HP1
    HP1 --> HPP1
```

Sources: [README.md:199-214](), [README.md:216-346](), [README.md:387-442]()

#### Technology Stack by Abstraction Level

```mermaid
graph LR
    subgraph "User Interface"
        PY["Python/PyTorch"]
    end
    
    subgraph "Binding Layer"
        PYBIND["pybind11<br/>flash_attn.cc<br/>hgemm.cc"]
    end
    
    subgraph "Kernel Implementations"
        TRITON["OpenAI Triton<br/>⭐⭐⭐<br/>vector_add<br/>fused_softmax<br/>layer_norm"]
        CUTLASS["CUTLASS/CuTe<br/>⭐⭐⭐<br/>hgemm_cute<br/>flash_attn_cute"]
        CUSTOM["Custom CUDA<br/>⭐-⭐⭐⭐⭐⭐<br/>200+ kernels"]
    end
    
    subgraph "Hardware APIs"
        WMMA["WMMA<br/>m16n16k16"]
        MMA["MMA PTX<br/>m16n8k16"]
        ASYNC["cp.async<br/>Async Copy"]
    end
    
    subgraph "Hardware"
        TC["Tensor Cores"]
        CC["CUDA Cores"]
        SMEM["Shared Memory"]
    end
    
    PY --> PYBIND
    PYBIND --> TRITON
    PYBIND --> CUTLASS
    PYBIND --> CUSTOM
    
    CUSTOM --> WMMA
    CUSTOM --> MMA
    CUSTOM --> ASYNC
    
    WMMA --> TC
    MMA --> TC
    TC --> SMEM
    ASYNC --> SMEM
    CUSTOM --> CC
```

Sources: [README.md:443-468](), [kernels/flash-attn/pybind/flash_attn.cc:1-50](), [kernels/hgemm/pybind/hgemm.cc:1-100]()

## Directory Structure

The repository is organized into the following main directories:

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `kernels/` | All CUDA kernel implementations | Core library of 200+ optimized kernels |
| `kernels/flash-attn/` | FlashAttention variants | MMA-based attention with split strategies, shared memory optimizations, and tiling |
| `kernels/hgemm/` | Half-precision GEMM | WMMA, MMA PTX, and CuTe implementations achieving 98-100% cuBLAS performance |
| `kernels/sgemm/`, `kernels/sgemv/`, `kernels/hgemv/` | Matrix operations | Single/half precision GEMM and GEMV implementations |
| `kernels/elementwise/`, `kernels/sigmoid/`, `kernels/relu/`, etc. | Activation functions | Element-wise operations with vectorization levels x2/x4/x8 |
| `kernels/layer-norm/`, `kernels/rms-norm/` | Normalization | Layer and RMS normalization with mixed precision support |
| `kernels/softmax/`, `kernels/reduce/` | Reductions | Softmax (standard, safe, online) and block reduction operations |
| `kernels/mat-transpose/` | Matrix transpose | Naive, vectorized, diagonal, and CuTe implementations |
| `kernels/openai-triton/` | Triton kernels | Vector add, softmax, layer norm, merge attention states |
| `kernels/swizzle/` | SMEM swizzling | Visualization and implementation of bank conflict elimination |
| `third-party/` | External dependencies | CUTLASS, ffpa-attn, HGEMM submodules |

Sources: [README.md:1-507]()

## Flagship Implementations

### FlashAttention-2 MMA Variants

LeetCUDA implements FlashAttention-2 using pure MMA PTX instructions with multiple optimization strategies, achieving ~1.5x speedup over official FlashAttention-2 for small-scale attention on certain GPUs.

#### FlashAttention-2 Optimization Evolution

```mermaid
graph TB
    BASE["flash_attn_mma_split_kv<br/>FA-1 style baseline"]
    
    BASE --> SPLITQ["flash_attn_mma_split_q<br/>FA-2 style: Split Q across warps"]
    
    SPLITQ --> SHAREKV["flash_attn_mma_share_kv<br/>K,V share SMEM<br/>1/2 SRAM vs FA2"]
    SPLITQ --> SHAREQKV["flash_attn_mma_share_qkv<br/>Q,K,V share SMEM + prefetch Q s2r<br/>1/4 SRAM vs FA2"]
    
    SHAREQKV --> TILINGQK["flash_attn_mma_tiling_qk<br/>QK fine-grained tiling<br/>O(16×d) SRAM"]
    TILINGQK --> TILINGQKV["flash_attn_mma_tiling_qkv<br/>QKV fine-grained tiling<br/>O(1) SRAM complexity"]
    
    SHAREKV --> SWIZ1["Swizzle variants<br/>_swizzle_q/qk/qkv"]
    SHAREQKV --> SWIZ2["Swizzle variants<br/>_swizzle_q/qk/qkv"]
    TILINGQK --> SWIZ3["Swizzle variants<br/>_swizzle_q/qk/qkv"]
    TILINGQKV --> SWIZ4["Swizzle variants<br/>_swizzle_q/qk/qkv"]
    
    SHAREKV --> ACC1["Precision variants<br/>F16F16F16 / F32F16F16F32"]
    SHAREQKV --> ACC2["Precision variants<br/>F16F16F16 / F32F16F16F32"]
    TILINGQK --> ACC3["Precision variants<br/>F16F16F16 / F32F16F16F32"]
    TILINGQKV --> ACC4["Precision variants<br/>F16F16F16 / F32F16F16F32"]
```

Sources: [README.md:92-197](), [kernels/flash-attn/mma/basic/](), [kernels/flash-attn/mma/swizzle/]()

#### Implementation Variants and SRAM Complexity

| Variant | Kernel Function | SRAM Complexity | Supported Headdim | Key Features |
|---------|----------------|-----------------|-------------------|--------------|
| **Split KV** | `flash_attn_mma_split_kv_kernel` | O(Br×d + Bc×d) | ≤128 | Split QKV across MMA warps (FA-1 style) |
| **Split Q** | `flash_attn_mma_split_q_kernel` | O(Br×d + Bc×d) | ≤128 | Split Q across warps, all warps access KV (FA-2 style) |
| **Shared KV** | `flash_attn_mma_share_kv_kernel` | O(Br×d + Bc×d/2) | ≤128 | K,V share same SMEM (1/2 SRAM vs FA2) |
| **Shared QKV** | `flash_attn_mma_share_qkv_kernel` | O(max(Br,Bc)×d/4) | ≤128 | Q,K,V share SMEM + prefetch Q s2r (1/4 SRAM) |
| **Tiling QK** | `flash_attn_mma_tiling_qk_kernel` | O(16×d) | ≤1024 | Fine-grained QK tiling, constant Q,K SRAM |
| **Tiling QKV** | `flash_attn_mma_tiling_qkv_kernel` | O(Br×16) ~ O(1) | ≤1024 | Full QKV tiling, near-constant SRAM |

Each variant supports:
- **Swizzling**: `_swizzle_q`, `_swizzle_qk`, `_swizzle_qkv` for bank conflict elimination
- **Precision**: `F16F16F16` (FP16 accumulation) or `F32F16F16F32` (FP32 MMA accumulation)
- **Stages**: 1-stage or 2-stage pipeline for g2s prefetching

Sources: [README.md:120-197](), [kernels/flash-attn/mma/basic/flash_attn_mma_split_kv.cu:1-500](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_qkv.cu:1-600](), [kernels/flash-attn/mma/basic/flash_attn_mma_tiling_qkv.cu:1-700]()

### FFPA Attention (Hard++ ⭐⭐⭐⭐⭐)

FFPA (Faster Flash Prefill Attention) achieves 1.8-3x speedup over SDPA Efficient Attention for large head dimensions (D>256) where official FA2 is not supported. Located in the external submodule [ffpa-attn](https://github.com/xlite-dev/ffpa-attn).

| Implementation | Kernel | Accumulation | Performance |
|---------------|--------|--------------|-------------|
| L1 FP16 | `ffpa_attn_F16F16F16_L1.cu` | FP16 | Fastest, slightly lower precision |
| L1 FP32 | `ffpa_attn_F16F16F32_L1.cu` | FP32 | Balanced speed/accuracy |
| L1 Mixed | `ffpa_attn_F16F16F32_L1.cu` | QK:FP32, PV:FP16 | Recommended for most cases |

Sources: [README.md:427-441]()

### HGEMM Implementations (98-100% cuBLAS Performance)

HGEMM (Half-precision GEMM) implementations progress from naive CUDA Cores to optimized Tensor Core kernels, achieving 98-100% of cuBLAS performance on L20, RTX 4090, and RTX 3080 Laptop GPUs.

#### HGEMM Optimization Progression

```mermaid
graph TB
    NAIVE["hgemm_naive_f16<br/>Basic implementation"]
    
    NAIVE --> SLICE["hgemm_sliced_k_f16<br/>+ Loop over K dimension"]
    SLICE --> TILE["hgemm_t_8x8_sliced_k<br/>+ Thread tiling 8×8"]
    TILE --> VEC["hgemm_f16x4/x8_pack<br/>+ Vectorization f16x4/x8<br/>+ 128-bit LDST"]
    VEC --> SMEM["+ SMEM tiling + padding"]
    SMEM --> DBUF["+ Double buffering"]
    DBUF --> ASYNC["hgemm_async<br/>+ cp.async k16/k32"]
    
    ASYNC --> TC["Tensor Core APIs"]
    
    TC --> WMMA["WMMA Path<br/>m16n16k16"]
    TC --> MMA["MMA PTX Path<br/>m16n8k16"]
    TC --> CUTE["CuTe Path<br/>Layout abstraction"]
    
    WMMA --> WMMA_NAIVE["hgemm_wmma_naive"]
    WMMA_NAIVE --> WMMA_MMA["hgemm_wmma_mma4x2/4x4<br/>+ Tile MMA"]
    WMMA_MMA --> WMMA_STAGE["hgemm_wmma_stages<br/>+ Multi-stage 2/3/4"]
    WMMA_STAGE --> WMMA_SWIZ["hgemm_wmma_swizzle<br/>+ SMEM swizzle<br/>98-100% cuBLAS"]
    
    MMA --> MMA_NAIVE["hgemm_mma_naive"]
    MMA_NAIVE --> MMA_TILE["hgemm_mma_mma2x4<br/>+ Tile MMA 2×4"]
    MMA_TILE --> MMA_STAGE["hgemm_mma_stages<br/>+ Multi-stage"]
    MMA_STAGE --> MMA_SWIZ["hgemm_mma_swizzle<br/>+ SMEM swizzle<br/>+ Swizzle<3,3,3><br/>98-100% cuBLAS"]
    
    CUTE --> CUTE_STAGE["hgemm_mma_cute<br/>+ CuTe Copy/MMA<br/>+ Swizzle<3,3,3><br/>98-100% cuBLAS"]
```

Sources: [README.md:76-93](), [kernels/hgemm/]()

#### HGEMM Implementation Matrix

| Category | Implementation | Tile Config | API | Key Features | Performance |
|----------|---------------|-------------|-----|--------------|-------------|
| **Naive** | `hgemm_naive_f16` | - | CUDA Cores | Baseline | Low |
| **Optimized CUDA** | `hgemm_t_8x8_sliced_k_f16x8_pack` | 8×8 thread | CUDA Cores | Vectorization + SMEM + double buffer | Medium |
| **Async** | `hgemm_async_k16/k32` | 8×8/16×8 | CUDA Cores | cp.async copy | Medium-High |
| **WMMA** | `hgemm_wmma_m16n16k16_mma4x4` | m16n16k16 | WMMA | 4×4 MMA tiles | High |
| **WMMA Staged** | `hgemm_wmma_stages` | m16n16k16 | WMMA | 2/3/4-stage pipeline | High |
| **WMMA Swizzle** | `hgemm_wmma_swizzle` | m16n16k16 | WMMA | SMEM swizzle | **98-100%** |
| **MMA PTX** | `hgemm_mma_m16n8k16_mma2x4` | m16n8k16 | MMA PTX | 2×4 warp tiles | High |
| **MMA Swizzle** | `hgemm_mma_stage_tn_swizzle` | m16n8k16 | MMA PTX | Swizzle + TN layout | **98-100%** |
| **CuTe** | `hgemm_mma_stage_tn_cute` | m16n8k16 | CuTe | Layout composition + Swizzle<3,3,3> | **98-100%** |

Sources: [README.md:363-386](), [kernels/hgemm/naive/](), [kernels/hgemm/wmma/](), [kernels/hgemm/mma/](), [kernels/hgemm/cutlass/]()

#### Tensor Core API Comparison

| API | Abstraction Level | Tile Size | Flexibility | Code Complexity |
|-----|------------------|-----------|-------------|-----------------|
| **WMMA** | High | m16n16k16 | Medium | Low (fragment-based) |
| **MMA PTX** | Low | m16n8k16 | High | High (register management) |
| **CuTe** | Medium-High | Flexible | High | Medium (layout algebra) |

All three APIs achieve 98-100% of cuBLAS performance with proper optimizations (swizzling, multi-stage pipeline, block/warp tiling).

Sources: [kernels/hgemm/wmma/hgemm_wmma.cu:1-500](), [kernels/hgemm/mma/basic/hgemm_mma.cu:1-600](), [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:1-400]()

## Data Types and Precision Support

LeetCUDA supports a comprehensive range of data types across element, accumulation, and vectorization dimensions:

#### Data Type Coverage

```mermaid
graph TB
    subgraph "Element Types (Input/Output)"
        F32["FP32 (4 bytes)"]
        TF32["TF32 (Tensor Cores)"]
        F16["FP16 (2 bytes)"]
        BF16["BF16 (2 bytes)"]
        FP8_E4M3["FP8 E4M3 (1 byte)"]
        FP8_E5M2["FP8 E5M2 (1 byte)"]
        INT8["INT8 (1 byte)"]
    end
    
    subgraph "Accumulation Types (Intermediate)"
        F32_ACC["FP32 Accum<br/>High accuracy"]
        F16_ACC["FP16 Accum<br/>Max speed"]
        I32_ACC["INT32 Accum<br/>Integer ops"]
    end
    
    subgraph "Vectorization Levels"
        VEC_SCALAR["Scalar (x1)"]
        VEC_2["Vector x2"]
        VEC_4["Vector x4"]
        VEC_8["Vector x8"]
        VEC_8_PACK["Vector x8 packed<br/>128-bit LDST"]
        VEC_16["Vector x16"]
    end
    
    F32 --> VEC_4
    F32 --> VEC_8_PACK
    F16 --> VEC_2
    F16 --> VEC_8
    F16 --> VEC_8_PACK
    BF16 --> VEC_8
    BF16 --> VEC_8_PACK
    FP8_E4M3 --> VEC_16
    FP8_E5M2 --> VEC_16
    INT8 --> VEC_16
    
    F16 -.can accumulate to.-> F32_ACC
    F16 -.can accumulate to.-> F16_ACC
    BF16 -.can accumulate to.-> F32_ACC
    FP8_E4M3 -.can accumulate to.-> F16_ACC
    FP8_E5M2 -.can accumulate to.-> F16_ACC
    INT8 -.uses.-> I32_ACC
```

Sources: [README.md:220-346]()

#### Precision Strategy by Kernel Type

| Kernel Category | Typical Element Type | Accumulation Type | Rationale |
|-----------------|---------------------|-------------------|-----------|
| Element-wise ops | FP32, FP16, BF16 | Same as element | No accumulation needed |
| Reductions | FP16, BF16, FP8 | FP32 | High accuracy for sum operations |
| Layer/RMS Norm | FP16 input | FP32 accum | Numerical stability for variance |
| Softmax | FP16 input | FP32 accum | Prevents overflow in exp() |
| HGEMM | FP16, BF16 | FP16 or FP32 | Trade-off: F16 (speed) vs F32 (accuracy) |
| FlashAttention | FP16 | QK: FP32, PV: FP16/F32 | Softmax needs FP32; MMA configurable |

Sources: [README.md:284-336](), [kernels/layer-norm/layer_norm.cu:1-400](), [kernels/softmax/softmax.cu:1-300]()

## Utility Kernels (Easy ⭐ - Medium ⭐⭐)

LeetCUDA provides 120+ utility kernels that serve as building blocks and learning materials:

| Category | Key Implementations | Vectorization | Precision Support |
|----------|-------------------|---------------|-------------------|
| **Element-wise** | `elementwise_f32`, `elementwise_f16`, `elementwise_f16x8_pack` | x1, x2, x4, x8, x8_pack | FP32, FP16 |
| **Activation** | `relu`, `gelu`, `sigmoid`, `swish`, `elu`, `hardswish`, `hardshrink` | x1, x2, x4, x8, x8_pack | FP32, FP16 |
| **Matrix Transpose** | `mat_trans_f32_col2row`, `mat_trans_f32_diagonal2d`, `mat_transpose_cute` | x1, x4 | FP32 |
| **Reduction** | `block_all_reduce_f16_f32`, `block_all_reduce_f16x8_pack_f32` | x1, x2, x8_pack, x16_pack | FP32, FP16, BF16, FP8, INT8 |
| **Softmax** | `safe_softmax_f16x8_pack_f32`, `online_safe_softmax_f32x4` | x1, x2, x4, x8_pack | FP32, FP16 (accum F32) |
| **Normalization** | `layer_norm_f16x8_pack_f32`, `rms_norm_f16x8_pack_f32` | x1, x2, x8, x8_pack | FP16 elem, FP16/F32 accum |
| **Embedding** | `embedding_f32x4_pack`, `embedding_f16x8_pack` | x1, x4, x8, x8_pack | FP32, FP16 |
| **RoPE** | `rope_f32`, `rope_f32x4_pack` | x1, x4_pack | FP32 |
| **Dot Product** | `dot_product_f16x8_pack_f32` | x1, x4, x8_pack | FP16 elem, F32 accum |

Sources: [README.md:216-341](), [kernels/elementwise/](), [kernels/relu/](), [kernels/softmax/](), [kernels/layer-norm/]()

#### Triton and CUTLASS Utilities

| Framework | Kernels | Purpose |
|-----------|---------|---------|
| **OpenAI Triton** | `triton_vector_add`, `triton_fused_softmax`, `triton_layer_norm`, `triton_merge_attn_states` | High-level GPU programming abstraction |
| **CUTLASS/CuTe** | `mat_transpose_cute`, `flash_attn_cute`, `hgemv_cute`, `hgemm_mma_cute` | Template-based layout and copy abstractions |

Sources: [README.md:443-468](), [kernels/openai-triton/](), [kernels/mat-transpose/mat_transpose_cute.cu:1-200]()

## Performance Benchmarks

### FlashAttention-2 MMA Performance

Performance on small-scale attention (B≤4, H≤48, SeqLen≤8192, D≤64):

| Configuration | GPU | FA2 Official | LeetCUDA share-qkv+stage2 | Speedup |
|--------------|-----|--------------|---------------------------|---------|
| (1,8,8192,64) | RTX 3080 Laptop | 37 TFLOPS | **55 TFLOPS** | **1.49x** |
| (1,8,8192,64) | L20 | 100 TFLOPS | 99 TFLOPS | 0.99x |
| (1,8,8192,64) | RTX 4090 | 145 TFLOPS | **221 TFLOPS** | **1.52x** |
| (1,48,8192,64) | RTX 3080 Laptop | 37 TFLOPS | **48 TFLOPS** | **1.30x** |
| (1,48,8192,64) | L20 | 109 TFLOPS | 107 TFLOPS | 0.98x |
| (1,48,8192,64) | RTX 4090 | 163 TFLOPS | **224 TFLOPS** | **1.37x** |

**Precision Errors vs FA2**: max < ~1e-3, min ~0.0, mean < ~1e-5

Sources: [README.md:107-118]()

### FFPA Attention Performance (Large Headdim)

Performance for D=512 where official FA2 is not supported:

| Configuration | GPU | SDPA (EFFICIENT ATTENTION) | FFPA Attention | Speedup |
|--------------|-----|----------------------------|----------------|---------|
| (1,48,8192,512) | RTX 3080 Laptop | 16 TFLOPS | **39 TFLOPS** | **2.44x** |
| (1,48,8192,512) | L20 | 58 TFLOPS | **104 TFLOPS** | **1.79x** |
| (1,48,8192,512) | RTX 4090 | 85 TFLOPS | **200 TFLOPS** | **2.35x** |

Sources: [README.md:115-117]()

### HGEMM Performance (vs cuBLAS)

Achieves **98-100%** of cuBLAS performance on L20, RTX 4090, RTX 3080 Laptop across various matrix sizes (M,N,K). Key implementations:
- `hgemm_wmma_swizzle`: 98-100% for NN layout
- `hgemm_mma_stage_tn_swizzle`: 98-100% for TN layout  
- `hgemm_mma_stage_tn_cute`: 98-100% for TN layout with CuTe

Sources: [README.md:76-82](), [kernels/hgemm/README.md:1-50]()

### Triton Merge Attention States

The `merge_attn_states` CUDA kernel achieves **3-4x speedup** over the Triton implementation for combining partial attention results in split-KV attention.

Sources: [README.md:338](), [kernels/openai-triton/merge-attn-states/]()

## Ecosystem Integration

LeetCUDA is designed to integrate seamlessly with the PyTorch ecosystem:

1. **PyTorch Bindings**: All kernels have Python bindings for easy integration with PyTorch workflows
2. **Benchmarking Tools**: Scripts for comparing performance against established baselines
3. **External Libraries**: Integration with libraries like CUTLASS and cuBLAS for benchmarking
4. **Extension Mechanisms**: Support for custom compilation and extension of CUDA kernels

The repository serves as both a learning resource and a practical toolkit for high-performance deep learning implementations.

Sources: [kernels/flash-attn/flash_attn_mma.py:1-100](kernels/flash-attn/flash_attn_mma.py:1-100), [kernels/flash-attn/pybind/flash_attn.cc:1-50](kernels/flash-attn/pybind/flash_attn.cc:1-50)

---

