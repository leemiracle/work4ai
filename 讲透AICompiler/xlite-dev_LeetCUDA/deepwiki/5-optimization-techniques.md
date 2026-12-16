<!-- source: DeepWiki mcp.deepwiki.com · repo xlite-dev/LeetCUDA · page 5 Optimization Techniques · fetched 2026-11-17 -->

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of cross-cutting optimization strategies employed throughout the LeetCUDA kernel implementations. These techniques are fundamental building blocks that combine to achieve high performance across the 200+ kernels in the repository, from simple elementwise operations to complex FlashAttention variants.

The optimization techniques covered here fall into three primary categories: **memory optimizations** (bandwidth), **compute optimizations** (throughput), and **pipeline optimizations** (latency hiding). Each technique can be applied independently, but maximum performance is achieved by systematically combining multiple strategies.

For detailed information on specific optimization topics, see:
- Data type selection and precision tradeoffs: [Data Types and Precision](#5.1)
- Vectorization patterns and packed memory access: [Vectorization and Memory Packing](#5.2)
- Shared memory bank conflict elimination: [SMEM Swizzling Patterns](#5.3)

For implementation-specific optimizations, see:
- HGEMM optimization progression: [HGEMM Implementations](#3)
- FlashAttention memory sharing strategies: [FlashAttention Implementations](#2)
- Kernel library fundamentals: [Kernel Library](#4)

## Optimization Taxonomy

The following diagram categorizes the major optimization techniques and shows how they map to performance objectives:

```mermaid
graph TB
    subgraph "Memory Optimizations"
        VEC["Vectorization<br/>x2, x4, x8, x16"]
        COAL["Coalesced Access<br/>128-bit loads/stores"]
        SMEM_TILE["SMEM Tiling<br/>Block/Thread tiles"]
        SWIZZLE["SMEM Swizzling<br/>Bank conflict free"]
        PAD["SMEM Padding<br/>+8/16 bytes"]
    end
    
    subgraph "Compute Optimizations"
        TC["Tensor Cores<br/>WMMA/MMA/CuTe"]
        MMA_TILE["MMA Tiling<br/>m16n8k16, etc."]
        WARP_COOP["Warp Cooperation<br/>Tile warps"]
        REG_REUSE["Register Reuse<br/>Double buffers"]
        FMA["FMA Instructions<br/>Fused ops"]
    end
    
    subgraph "Pipeline Optimizations"
        ASYNC["Async Copy<br/>cp.async"]
        MULTI_STAGE["Multi-Stage<br/>2/3/4 stages"]
        PREFETCH["Prefetching<br/>s2r, g2s"]
        HIDE_LAT["Latency Hiding<br/>Overlap compute+mem"]
    end
    
    subgraph "Data Type Optimizations"
        FP32_T["FP32<br/>Baseline"]
        TF32_T["TF32<br/>Tensor Cores"]
        FP16_T["FP16/BF16<br/>Half precision"]
        FP8_T["FP8 E4M3/E5M2<br/>Low precision"]
        INT8_T["INT8<br/>Integer"]
    end
    
    VEC --> COAL
    COAL --> SMEM_TILE
    SMEM_TILE --> SWIZZLE
    SMEM_TILE --> PAD
    
    TC --> MMA_TILE
    MMA_TILE --> WARP_COOP
    WARP_COOP --> REG_REUSE
    
    ASYNC --> MULTI_STAGE
    MULTI_STAGE --> PREFETCH
    PREFETCH --> HIDE_LAT
    
    FP16_T --> TC
    FP8_T --> TC
    TF32_T --> TC
```

**Optimization Categories and Performance Impact**

| Category | Techniques | Typical Speedup | Primary Bottleneck Addressed |
|----------|-----------|-----------------|------------------------------|
| Memory | Vectorization (x2/x4/x8) | 2-4x | Global memory bandwidth |
| Memory | 128-bit packed loads/stores | 1.5-2x | Memory transaction efficiency |
| Memory | SMEM tiling | 3-10x | Global memory latency |
| Memory | SMEM swizzling | 1.2-1.5x | Bank conflicts |
| Compute | Tensor Cores (WMMA/MMA) | 8-16x | Arithmetic throughput |
| Compute | MMA tiling (m16n8k16) | 1.5-2x | Tensor Core utilization |
| Compute | Warp cooperation | 1.3-1.8x | Thread-level parallelism |
| Pipeline | Async copy (cp.async) | 1.2-1.5x | Memory latency |
| Pipeline | Multi-stage (2/3/4) | 1.5-2x | Compute/memory overlap |
| Data Type | FP16 vs FP32 | 2x (theoretical) | Memory and compute |
| Data Type | TF32 (Tensor Cores) | 8x (vs FP32 CUDA) | Tensor Core efficiency |

Sources: [README.md:86-91](), [README.md:100-106]()

## Optimization Progression Hierarchy

The following diagram illustrates how optimizations build upon each other in a typical kernel development progression, using HGEMM as an example:

```mermaid
graph LR
    NAIVE["hgemm_naive_f16<br/>Global mem only<br/>~0.1 TFLOPS"]
    
    SLICED["hgemm_sliced_k_f16<br/>+ Block tiling<br/>~0.5 TFLOPS"]
    
    THREAD_TILE["hgemm_t_8x8_sliced_k<br/>+ Thread tiling<br/>~1.5 TFLOPS"]
    
    VEC["hgemm_t_8x8_f16x8_pack<br/>+ Vectorization<br/>~3 TFLOPS"]
    
    SMEM["hgemm_t_8x8_smem_pad<br/>+ SMEM + padding<br/>~8 TFLOPS"]
    
    DBUF["hgemm_t_8x8_dbuf<br/>+ Double buffering<br/>~12 TFLOPS"]
    
    ASYNC["hgemm_t_8x8_async<br/>+ cp.async<br/>~15 TFLOPS"]
    
    TC["hgemm_wmma/mma<br/>+ Tensor Cores<br/>~40 TFLOPS"]
    
    STAGES["hgemm_mma_stages<br/>+ Multi-stage (2/3/4)<br/>~80 TFLOPS"]
    
    SWIZZLE["hgemm_mma_swizzle<br/>+ SMEM swizzle<br/>~100+ TFLOPS<br/>98-100% cuBLAS"]
    
    NAIVE --> SLICED
    SLICED --> THREAD_TILE
    THREAD_TILE --> VEC
    VEC --> SMEM
    SMEM --> DBUF
    DBUF --> ASYNC
    ASYNC --> TC
    TC --> STAGES
    STAGES --> SWIZZLE
```

**Key Observations:**
- Each optimization layer provides incremental improvements
- Tensor Cores provide the largest single performance jump (8-16x)
- Final performance requires combining all techniques systematically
- The progression from naive (~0.1 TFLOPS) to optimized (~100+ TFLOPS) represents ~1000x improvement

Sources: [kernels/hgemm/naive/hgemm.cu](), [kernels/hgemm/naive/hgemm_async.cu](), [kernels/hgemm/wmma/hgemm_wmma_stage.cu](), [kernels/hgemm/mma/swizzle/hgemm_mma_stage_swizzle.cu](), [README.md:363-385]()

## Code Entity Mapping: Optimization Techniques to Implementation

```mermaid
graph TB
    subgraph "Vectorization Implementations"
        VEC_ELEM["elementwise_f16x8_pack<br/>kernels/elementwise/elementwise.cu"]
        VEC_SOFT["safe_softmax_f16x8_pack_f32_per_tok<br/>kernels/softmax/softmax.cu"]
        VEC_NORM["layer_norm_f16x8_pack_f32<br/>kernels/layer-norm/layer_norm.cu"]
        VEC_HGEMM["hgemm_t_8x8_sliced_k_f16x8_pack<br/>kernels/hgemm/naive/hgemm.cu"]
    end
    
    subgraph "SMEM Swizzle Implementations"
        SWIZ_MMA["hgemm_mma_stage_tn_swizzle_x4<br/>kernels/hgemm/mma/swizzle/"]
        SWIZ_CUTE["hgemm_mma_stage_tn_cute<br/>kernels/hgemm/cutlass/<br/>Swizzle<3,3,3>"]
        SWIZ_FA["flash_attn_mma_share_kv_swizzle_qkv<br/>kernels/flash-attn/mma/swizzle/"]
        SWIZ_SIMPLE["mma_simple_swizzle<br/>kernels/swizzle/mma_simple_swizzle.cu"]
    end
    
    subgraph "Tensor Core APIs"
        WMMA_API["hgemm_wmma_m16n16k16<br/>nvcuda::wmma<br/>kernels/hgemm/wmma/"]
        MMA_PTX["hgemm_mma_m16n8k16<br/>mma.sync.aligned.m16n8k16<br/>kernels/hgemm/mma/"]
        CUTE_API["hgemm_mma_cute<br/>CuTe TiledMMA<br/>kernels/hgemm/cutlass/"]
    end
    
    subgraph "Multi-Stage Pipeline"
        STAGE2["hgemm_wmma_stages<br/>kStage=2<br/>Double buffering"]
        STAGE3["hgemm_mma_stages<br/>kStage=3<br/>Triple buffering"]
        STAGE4["flash_attn_mma_stages<br/>kStage=2<br/>KV pipeline"]
    end
    
    subgraph "Async Copy Operations"
        CP_ASYNC["cp.async.ca.shared.global<br/>hgemm_async.cu<br/>__pipeline_memcpy_async"]
        PREFETCH_Q["Prefetch Q s2r<br/>flash_attn_mma_share_qkv<br/>ldmatrix"]
        PREFETCH_KV["Prefetch KV g2s<br/>flash_attn_mma stages<br/>128-bit loads"]
    end
    
    subgraph "Data Type Variants"
        F16_F16["Elem: f16, Acc: f16<br/>*_f16_f16 kernels"]
        F16_F32["Elem: f16, Acc: f32<br/>*_f16_f32 kernels"]
        FP8_F16["Elem: fp8_e4m3, Acc: f16<br/>block_all_reduce_fp8"]
        TF32_F32["Elem: tf32, Acc: f32<br/>sgemm_wmma_tf32"]
    end
```

**Implementation Pattern Summary:**

| Optimization | File Pattern | Key API/Instruction | Configuration |
|-------------|--------------|---------------------|---------------|
| Vectorization x8 | `*_f16x8_pack.cu` | `float4` (128-bit) | `sizeof(half)*8 = 16 bytes` |
| Vectorization x4 | `*_f32x4*.cu` | `float4` (128-bit) | `sizeof(float)*4 = 16 bytes` |
| SMEM Swizzle | `*_swizzle*.cu` | `swizzle_permuted_j()` | `Swizzle<B,M,S>` (CuTe) |
| WMMA Tensor Core | `*_wmma*.cu` | `nvcuda::wmma::*` | `m16n16k16` (FP16) |
| MMA Tensor Core | `*_mma*.cu` | `mma.sync.aligned.*` | `m16n8k16` (FP16) |
| CuTe Tensor Core | `*_cute.cu` | `TiledMMA<>` | Layout abstraction |
| Async Copy | `*_async.cu` | `cp.async.ca.shared.global` | `__pipeline_memcpy_async` |
| Multi-Stage | `*_stage*.cu` | `kStage=2/3/4` | SMEM buffers × stages |

Sources: [kernels/elementwise/elementwise.cu:220-226](), [kernels/softmax/softmax.cu:315](), [kernels/hgemm/mma/swizzle/](), [kernels/flash-attn/mma/swizzle/](), [kernels/swizzle/mma_simple_swizzle.cu]()

## Memory Hierarchy and Optimization Flow

```mermaid
graph TB
    subgraph "Global Memory (HBM)"
        GMEM["Global Memory<br/>~1.5-2 TB/s bandwidth<br/>~400-800 cycle latency"]
    end
    
    subgraph "L2 Cache"
        L2["L2 Cache<br/>~40 MB (A100)<br/>Automatic caching"]
    end
    
    subgraph "Shared Memory (SMEM)"
        SMEM_RAW["Raw SMEM Access<br/>~19 TB/s (A100)<br/>Bank conflicts: 32x slowdown"]
        SMEM_SWIZ["Swizzled SMEM<br/>Bank conflict free<br/>Full bandwidth"]
        SMEM_PAD["Padded SMEM<br/>Partial conflict mitigation<br/>+8/16 bytes per row"]
    end
    
    subgraph "Register File"
        REG["Registers<br/>~28 TB/s (theoretical)<br/>Zero latency<br/>256 KB per SM"]
    end
    
    subgraph "Compute Units"
        CUDA_CORE["CUDA Cores<br/>FP32/INT32<br/>~20 TFLOPS (A100)"]
        TENSOR_CORE["Tensor Cores<br/>FP16/BF16/TF32/FP8<br/>~312 TFLOPS (A100 FP16)"]
    end
    
    GMEM -->|"Vectorized Load<br/>128-bit (x8 f16)"| L2
    GMEM -->|"cp.async<br/>Async copy"| SMEM_RAW
    
    L2 -->|"Coalesced<br/>32-thread warp"| SMEM_RAW
    
    SMEM_RAW -->|"Apply swizzle<br/>swizzle_permuted_j"| SMEM_SWIZ
    SMEM_RAW -->|"Add padding<br/>+PAD bytes"| SMEM_PAD
    
    SMEM_SWIZ -->|"ldmatrix<br/>8x8 load"| REG
    SMEM_PAD -->|"Normal load<br/>LDS.128"| REG
    
    REG --> CUDA_CORE
    REG -->|"mma.sync<br/>WMMA"| TENSOR_CORE
```

**Memory Access Patterns by Kernel Type:**

| Kernel Type | Global→SMEM | SMEM Layout | SMEM→Register | Compute |
|-------------|-------------|-------------|---------------|---------|
| Elementwise | 128-bit vectorized | N/A (no SMEM) | Direct register | CUDA Cores |
| Softmax/Norm | 128-bit vectorized | Linear | Block reduce | CUDA Cores |
| Matrix Transpose | Coalesced | Tiled + padding | Coalesced out | Memory-bound |
| GEMV | Vectorized loads | Row/col buffering | Dot product | Mixed |
| GEMM (Naive) | Scalar | Tiled (conflicts) | Inefficient | Underutilized |
| GEMM (Optimized) | cp.async 128-bit | Swizzled | ldmatrix | Tensor Cores |
| FlashAttention | Multi-stage g2s | QKV swizzled/shared | ldmatrix | MMA (QK, PV) |

Sources: [kernels/elementwise/elementwise.cu](), [kernels/softmax/softmax.cu](), [kernels/mat-transpose/mat_transpose.cu](), [kernels/hgemm/](), [kernels/flash-attn/]()

## Integration of Multiple Techniques

Real-world high-performance kernels combine multiple optimization strategies. The following table shows how techniques are integrated in flagship implementations:

**HGEMM Optimization Stack**

| Technique Category | HGEMM Naive | HGEMM Optimized | HGEMM MMA Swizzle | Performance |
|-------------------|-------------|-----------------|-------------------|-------------|
| **Memory: Vectorization** | Scalar | f16x8 (128-bit) | f16x8 (128-bit) | 2-4x |
| **Memory: SMEM Tiling** | None | 128×128 BK=16 | 128×128 BK=32 | 5-10x |
| **Memory: SMEM Layout** | Linear | Padded (+8 bytes) | Swizzled (3,3,3) | 1.2-1.5x |
| **Compute: Instructions** | FMA | FMA | MMA (m16n8k16) | 8-16x |
| **Compute: Tiling** | None | Thread 8×8 | MMA 2×4 tiles | 1.5-2x |
| **Pipeline: Buffering** | None | Double (2 slots) | Multi-stage (2-4) | 1.5-2x |
| **Pipeline: Async** | None | None | cp.async | 1.2-1.5x |
| **Overall vs cuBLAS** | <1% | ~10-20% | 98-100% | ~1000x total |

Sources: [kernels/hgemm/naive/hgemm.cu](), [kernels/hgemm/mma/basic/hgemm_mma_stage.cu](), [kernels/hgemm/mma/swizzle/hgemm_mma_stage_swizzle.cu](), [README.md:76-91]()

**FlashAttention-2 Optimization Stack**

| Technique Category | Split KV | Split Q | Shared KV | Shared QKV | Tiling QKV |
|-------------------|----------|---------|-----------|------------|------------|
| **Memory: SRAM Usage** | O(4×Br×d) | O(4×Br×d) | O(2×Br×d) | O(Br×d) | O(Br×16) |
| **Memory: SMEM Sharing** | None | None | K,V share | Q,K,V share | + Fine tiling |
| **Memory: Swizzle** | Optional | Optional | Q only | QKV all | QKV all |
| **Compute: MMA Strategy** | Split QKV | Split Q only | Split Q | Split Q | Split Q |
| **Compute: Warp Layout** | 2×4 (8 warps) | 4×1 (4 warps) | 4×1 | 4×1 | 4×1 |
| **Pipeline: Stages** | 1-2 | 1-2 | 1-2 | 2 | 1-2 |
| **Pipeline: Prefetch** | None | None | None | Q s2r, KV g2s | Q s2r |
| **Head Dim Support** | ≤128 | ≤128 | ≤128 | ≤256 | ≤1024 |
| **vs FA2 (D=64)** | ~0.8x | ~1.0x | ~1.3x | ~1.5x | ~1.8x (SDPA) |

Sources: [kernels/flash-attn/mma/basic/flash_attn_mma_split_kv.cu](), [kernels/flash-attn/mma/basic/flash_attn_mma_split_q.cu](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_kv.cu](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_qkv.cu](), [kernels/flash-attn/mma/basic/flash_attn_mma_tiling_qkv.cu](), [README.md:92-119]()

## Data Type and Precision Strategy

```mermaid
graph TB
    subgraph "Element Data Types"
        FP32["FP32<br/>4 bytes/elem<br/>Full precision"]
        FP16["FP16<br/>2 bytes/elem<br/>Half precision"]
        BF16["BF16<br/>2 bytes/elem<br/>Brain Float"]
        TF32["TF32<br/>4→2 bytes<br/>Tensor Float"]
        FP8_E4M3["FP8 E4M3<br/>1 byte/elem<br/>4-bit exp"]
        FP8_E5M2["FP8 E5M2<br/>1 byte/elem<br/>5-bit exp"]
        INT8["INT8<br/>1 byte/elem<br/>Integer"]
    end
    
    subgraph "Accumulator Types"
        FP32_ACC["FP32 Accumulator<br/>High accuracy<br/>Slower"]
        FP16_ACC["FP16 Accumulator<br/>Lower accuracy<br/>Faster"]
        INT32_ACC["INT32 Accumulator<br/>Integer ops"]
    end
    
    subgraph "Hardware Support"
        CUDA_CORES["CUDA Cores<br/>FP32, INT32"]
        TC_VOLTA["Tensor Cores (Volta)<br/>FP16"]
        TC_AMPERE["Tensor Cores (Ampere)<br/>FP16, BF16, TF32, INT8"]
        TC_HOPPER["Tensor Cores (Hopper)<br/>+ FP8 E4M3/E5M2"]
    end
    
    FP32 --> CUDA_CORES
    FP32 --> FP32_ACC
    
    FP16 --> TC_VOLTA
    FP16 --> TC_AMPERE
    FP16 --> TC_HOPPER
    FP16 --> FP16_ACC
    FP16 --> FP32_ACC
    
    BF16 --> TC_AMPERE
    BF16 --> TC_HOPPER
    BF16 --> FP32_ACC
    
    TF32 --> TC_AMPERE
    TF32 --> TC_HOPPER
    TF32 --> FP32_ACC
    
    FP8_E4M3 --> TC_HOPPER
    FP8_E5M2 --> TC_HOPPER
    FP8_E4M3 --> FP16_ACC
    FP8_E5M2 --> FP16_ACC
    
    INT8 --> TC_AMPERE
    INT8 --> TC_HOPPER
    INT8 --> INT32_ACC
```

**Precision Configuration Examples:**

| Kernel Pattern | Element Type | Accumulator | Use Case | Error Tolerance |
|---------------|--------------|-------------|----------|-----------------|
| `*_f32` | FP32 | FP32 | Baseline, debugging | Highest accuracy |
| `*_f16_f16` | FP16 | FP16 | Max performance | Lower precision acceptable |
| `*_f16_f32` | FP16 | FP32 | Balanced | Need numerically stable |
| `*_bf16_f32` | BF16 | FP32 | Training | Wide dynamic range |
| `flash_attn_*_F16F16F16` | FP16 | QK: FP16, PV: FP16 | Speed priority | Attention patterns |
| `flash_attn_*_F32F16F16F32` | FP16 | QK: FP32, PV: FP32 | Accuracy priority | Long sequences |
| `flash_attn_*_mixed_acc` | FP16 | QK: FP32, PV: FP16 | Balanced | Hybrid approach |
| `block_all_reduce_fp8_e4m3` | FP8 E4M3 | FP16 | Ultra-low precision | Aggressive quantization |

Sources: [kernels/softmax/softmax.cu:313-315](), [kernels/layer-norm/layer_norm.cu:320-327](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_kv.cu](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_kv_F32F16F16F32.cu](), [kernels/reduce/block_all_reduce.cu:298-301](), [README.md:218-340]()

## Vectorization Patterns

Vectorization improves memory bandwidth utilization by issuing fewer, wider memory transactions. The LeetCUDA kernels demonstrate systematic vectorization strategies:

**Vectorization Hierarchy:**

```mermaid
graph LR
    SCALAR["Scalar Access<br/>1 elem/thread<br/>1 transaction"]
    
    VEC2["Vector2 (x2)<br/>2 elem/thread<br/>half/half2"]
    
    VEC4["Vector4 (x4)<br/>4 elem/thread<br/>float/float4"]
    
    VEC8["Vector8 (x8)<br/>8 elem/thread<br/>float4 (2x)"]
    
    VEC8_PACK["Vector8 Pack<br/>8 elem/thread<br/>128-bit aligned"]
    
    VEC16["Vector16 (x16)<br/>16 elem/thread<br/>FP8/INT8 only"]
    
    SCALAR -->|"2x bandwidth"| VEC2
    VEC2 -->|"2x bandwidth"| VEC4
    VEC4 -->|"2x bandwidth"| VEC8
    VEC8 -->|"Alignment opt"| VEC8_PACK
    VEC8_PACK -->|"Lower precision"| VEC16
```

**Implementation Examples:**

| Vectorization | Data Type | CUDA Type | Bytes/Transaction | Kernel Example |
|--------------|-----------|-----------|-------------------|----------------|
| Scalar | FP32 | `float` | 4 | `elementwise_f32` |
| x2 | FP16 | `half2` | 4 | `elementwise_f16x2` |
| x4 | FP32 | `float4` | 16 | `elementwise_f32x4` |
| x4 | FP16 | `half2[2]` or custom | 8 | `hgemm_t_8x8_f16x4` |
| x8 | FP16 | `half[8]` | 16 | `elementwise_f16x8` |
| **x8 Pack** | FP16 | `float4` (reinterpret) | **16** | `elementwise_f16x8_pack` |
| x16 | FP8/INT8 | Custom struct | 16 | `block_all_reduce_fp8_e4m3x16_pack` |

The "pack" variants use `float4` to ensure 128-bit aligned loads/stores, which is critical for maximum bandwidth on modern GPUs.

Sources: [kernels/elementwise/elementwise.cu:220-226](), [kernels/hgemm/naive/hgemm.cu:365-368](), [kernels/reduce/block_all_reduce.cu:300-301](), [README.md:220-276]()

## Shared Memory (SMEM) Optimization Strategies

Shared memory is a critical resource for achieving high performance, but requires careful optimization to avoid bank conflicts:

```mermaid
graph TB
    subgraph "SMEM Layout Strategies"
        LINEAR["Linear Layout<br/>No optimization<br/>32x bank conflicts"]
        
        PADDED["Padded Layout<br/>+ PAD bytes per row<br/>Reduces conflicts"]
        
        SWIZZLED["Swizzled Layout<br/>XOR permutation<br/>Conflict-free"]
    end
    
    subgraph "Bank Conflict Impact"
        BC_32X["32-way Conflict<br/>Throughput: 1/32<br/>~32x slowdown"]
        
        BC_PARTIAL["Partial Conflicts<br/>Throughput: ~1/4<br/>~4x slowdown"]
        
        BC_FREE["Conflict-Free<br/>Full throughput<br/>No slowdown"]
    end
    
    subgraph "Implementation Approaches"
        MANUAL_PAD["Manual Padding<br/>smem[N][M + PAD]<br/>Simple, limited"]
        
        MANUAL_SWIZ["Manual Swizzle<br/>swizzle_permuted_j()<br/>Custom calculation"]
        
        CUTE_SWIZ["CuTe Swizzle<br/>Swizzle<B,M,S><br/>Layout algebra"]
    end
    
    LINEAR --> BC_32X
    PADDED --> BC_PARTIAL
    SWIZZLED --> BC_FREE
    
    LINEAR --> MANUAL_PAD
    PADDED --> MANUAL_PAD
    SWIZZLED --> MANUAL_SWIZ
    SWIZZLED --> CUTE_SWIZ
```

**SMEM Configuration Examples:**

| Kernel | SMEM Layout | Configuration | Bank Conflicts | Implementation |
|--------|-------------|---------------|----------------|----------------|
| `hgemm_naive` | Linear | `smem_a[BM][BK]` | 32-way on col access | N/A |
| `hgemm_sliced_k` | Padded | `smem_a[BM][BK+8]` | Reduced | `+8` or `+16` bytes |
| `hgemm_mma_stage` | Padded | `smem[stages][BM][BK+8]` | Reduced | Per-stage padding |
| `hgemm_mma_swizzle` | Swizzled | `swizzle_permuted_j()` | Free | Manual XOR |
| `hgemm_mma_cute` | Swizzled | `Swizzle<3,3,3>` | Free | CuTe layout |
| `flash_attn_share_kv_swizzle_qkv` | Swizzled (all) | Q, K, V swizzled | Free | Per-matrix swizzle |

For detailed swizzle mathematics and implementation, see [SMEM Swizzling Patterns](#5.3).

Sources: [kernels/hgemm/naive/hgemm.cu](), [kernels/hgemm/mma/basic/hgemm_mma_stage.cu](), [kernels/hgemm/mma/swizzle/hgemm_mma_stage_swizzle.cu](), [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu](), [kernels/flash-attn/mma/swizzle/](), [kernels/swizzle/mma_simple_swizzle.cu]()

## Tensor Core Utilization

Tensor Cores provide massive compute throughput but require specific APIs and data layouts:

**Tensor Core API Comparison:**

| API | CUDA Version | Tile Sizes | Ease of Use | Performance Ceiling | Flexibility |
|-----|--------------|------------|-------------|---------------------|-------------|
| **WMMA** | CUDA 9.0+ | m16n16k16 (FP16)<br/>m16n16k8 (TF32) | High (C++ API) | 95-98% | Low (fixed tiles) |
| **MMA PTX** | CUDA 10.0+ | m16n8k16 (FP16)<br/>m16n8k8 (TF32) | Medium (inline asm) | 98-100% | Medium (manual control) |
| **CuTe** | CUTLASS 3.0+ | Configurable via layouts | Low (learning curve) | 98-100% | High (composable) |

**Tensor Core Instruction Patterns:**

```mermaid
graph LR
    subgraph "WMMA API"
        WMMA_LOAD["wmma::load_matrix_sync<br/>Load from SMEM"]
        WMMA_MMA["wmma::mma_sync<br/>Perform 16×16×16"]
        WMMA_STORE["wmma::store_matrix_sync<br/>Store to SMEM/GMEM"]
        
        WMMA_LOAD --> WMMA_MMA
        WMMA_MMA --> WMMA_STORE
    end
    
    subgraph "MMA PTX"
        MMA_LDM["ldmatrix.sync.aligned<br/>8×8 matrix load"]
        MMA_INST["mma.sync.aligned.m16n8k16<br/>Perform 16×8×16"]
        MMA_STS["Collective store<br/>warp shuffle + store"]
        
        MMA_LDM --> MMA_INST
        MMA_INST --> MMA_STS
    end
    
    subgraph "CuTe"
        CUTE_COPY["TiledCopy<><br/>Abstracted copy"]
        CUTE_MMA["TiledMMA<><br/>Abstracted MMA"]
        CUTE_LAYOUT["Layout algebra<br/>Automatic swizzle"]
        
        CUTE_COPY --> CUTE_MMA
        CUTE_MMA --> CUTE_LAYOUT
    end
```

**Usage Examples:**

| Implementation | File | Key Code Patterns |
|---------------|------|-------------------|
| WMMA (m16n16k16) | [kernels/hgemm/wmma/hgemm_wmma.cu]() | `nvcuda::wmma::fragment<>`, `load_matrix_sync`, `mma_sync` |
| MMA (m16n8k16) | [kernels/hgemm/mma/basic/hgemm_mma.cu]() | `ldmatrix.sync.aligned.m8n8.x4.shared.b16`, `mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16` |
| CuTe GEMM | [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu]() | `TiledMMA<>`, `TiledCopy<>`, `Swizzle<3,3,3>` |
| CuTe FlashAttn | [kernels/flash-attn/cutlass/flash_attn_cute.cu]() | `TiledMMA<>` for QK and PV matmuls |

Sources: [kernels/hgemm/wmma/hgemm_wmma.cu:371-377](), [kernels/hgemm/mma/basic/hgemm_mma.cu:378-383](), [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:384](), [README.md:371-385]()

## Pipeline Optimizations: Latency Hiding

Multi-stage pipelining overlaps memory operations with compute to hide latency:

```mermaid
graph TB
    subgraph "Single-Stage (No Pipeline)"
        S1_LOAD["Load tile from GMEM<br/>~400 cycles"]
        S1_COMPUTE["Compute on tile<br/>~100 cycles"]
        S1_NEXT["Next iteration"]
        
        S1_LOAD --> S1_COMPUTE
        S1_COMPUTE --> S1_NEXT
    end
    
    subgraph "Double-Buffering (2 Stages)"
        D1_LOAD["Load tile N+1<br/>(async)"]
        D1_COMPUTE["Compute tile N<br/>(overlapped)"]
        D1_SWAP["Swap buffers"]
        
        D1_LOAD -.parallel.-> D1_COMPUTE
        D1_COMPUTE --> D1_SWAP
    end
    
    subgraph "Multi-Stage (3-4 Stages)"
        M1_LOAD["Load tile N+2<br/>(async)"]
        M1_WAIT["Wait tile N+1<br/>(barrier)"]
        M1_COMPUTE["Compute tile N<br/>(overlapped)"]
        M1_ADVANCE["Advance pipeline"]
        
        M1_LOAD -.parallel.-> M1_COMPUTE
        M1_WAIT -.sync.-> M1_COMPUTE
        M1_COMPUTE --> M1_ADVANCE
    end
```

**Pipeline Configuration Impact:**

| Stages | SMEM Usage | Latency Hiding | Occupancy | Performance | Example Kernels |
|--------|------------|----------------|-----------|-------------|-----------------|
| 1 (None) | 1× base | None | High | Baseline | `hgemm_naive`, `hgemm_sliced_k` |
| 2 (Double) | 2× base | Partial (~50%) | Medium | +50-80% | `hgemm_wmma_dbuf`, `flash_attn_share_qkv` |
| 3 (Triple) | 3× base | Good (~70%) | Lower | +70-100% | `hgemm_wmma_stages<3>` |
| 4 (Quad) | 4× base | Best (~85%) | Lowest | +80-100% | `hgemm_mma_stages<4>` |

**SMEM Allocation Pattern (Multi-Stage):**

```cpp
// Example: 2-stage (double buffering)
__shared__ half smem_a[2][BM][BK + PAD];  // 2 buffers for A
__shared__ half smem_b[2][BN][BK + PAD];  // 2 buffers for B
int write_stage = 0, read_stage = 1;

// Example: 3-stage pipeline
constexpr int kStage = 3;
__shared__ half smem_a[kStage][BM][BK + PAD];
__shared__ half smem_b[kStage][BN][BK + PAD];
```

Sources: [kernels/hgemm/wmma/hgemm_wmma.cu:374-377](), [kernels/hgemm/wmma/hgemm_wmma_stage.cu:376-377](), [kernels/hgemm/mma/basic/hgemm_mma_stage.cu:380-381](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_qkv.cu:400]()

## Async Copy and Prefetching

The `cp.async` instruction enables asynchronous data movement from global to shared memory:

**Async Copy Benefits:**

| Technique | Mechanism | Benefit | Overhead | Requirements |
|-----------|-----------|---------|----------|--------------|
| Synchronous copy | `LDG + STS` | Simple | Blocking | None |
| `cp.async` | Hardware DMA | Non-blocking | Barrier sync | Compute 8.0+ |
| Prefetch Q (s2r) | `ldmatrix` early | Reduce reg pressure | Register allocation | Careful planning |
| Prefetch KV (g2s) | Issue loads early | Hide latency | SMEM management | Multi-stage |

**Implementation Examples:**

```cpp
// Traditional synchronous copy
half value = global_ptr[idx];  // LDG (blocking)
smem[smem_idx] = value;        // STS

// Async copy (cp.async)
__pipeline_memcpy_async(&smem[smem_idx], &global_ptr[idx], sizeof(half));
__pipeline_commit();
// ... do other work ...
__pipeline_wait_prior(0);  // Synchronize before use
```

**Async Copy Usage:**

| Kernel | Async Copy | Configuration | Purpose |
|--------|-----------|---------------|---------|
| `hgemm_t_8x8_async` | cp.async | 16-byte copies | GMEM→SMEM bandwidth |
| `hgemm_mma_stages` | cp.async | With multi-stage | Overlap copy+compute |
| `flash_attn_mma_share_qkv` | Prefetch Q | ldmatrix early | Reduce Q SMEM I/O |
| `flash_attn_mma_share_qkv` | Prefetch KV | Issue g2s early | Hide KV load latency |

Sources: [kernels/hgemm/naive/hgemm_async.cu:369-370](), [kernels/hgemm/mma/basic/hgemm_mma_stage.cu:380-381](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_qkv.cu:400](), [README.md:165-170]()

## Performance Analysis and Debugging

**Profiling Tools:**

| Tool | Purpose | Key Metrics | Usage |
|------|---------|-------------|-------|
| `nsys` (Nsight Systems) | Timeline profiling | Kernel duration, memory transfers, gaps | Timeline visualization |
| `ncu` (Nsight Compute) | Detailed kernel analysis | SMEM bank conflicts, occupancy, warp stalls | Per-kernel deep dive |
| Custom benchmarking | TFLOPS measurement | TFLOPS, bandwidth utilization | [kernels/nvidia-nsight/]() |

**Common Performance Issues:**

| Issue | Symptom | Detection | Solution |
|-------|---------|-----------|----------|
| Bank conflicts | Low SMEM throughput | ncu: `l1tex__data_bank_conflicts_pipe_lsu` | Apply padding or swizzling |
| Low occupancy | Underutilized SMs | ncu: `sm__warps_active.avg` | Reduce register usage or SMEM |
| Uncoalesced access | Low DRAM bandwidth | ncu: `l1tex__t_sectors_pipe_lsu` | Align accesses, vectorize |
| Warp divergence | Low IPC | ncu: `smsp__thread_inst_executed_per_inst_executed` | Reduce branching |
| Register spilling | Slow kernel | ncu: Local memory usage | Reduce register pressure |

Sources: [kernels/nvidia-nsight/](), [README.md:340]()

## Summary: Optimization Decision Tree

```mermaid
graph TB
    START["Identify Bottleneck"]
    
    MEMORY_BOUND{"Memory-Bound?<br/>(Low compute util)"}
    COMPUTE_BOUND{"Compute-Bound?<br/>(Low mem bandwidth)"}
    
    VEC_OPT["Apply Vectorization<br/>x2/x4/x8 pack"]
    COAL_OPT["Ensure Coalescing<br/>Align accesses"]
    SMEM_OPT["Add SMEM Tiling<br/>Reduce GMEM trips"]
    SWIZ_OPT["Apply Swizzling<br/>Eliminate conflicts"]
    
    TC_OPT["Use Tensor Cores<br/>WMMA/MMA/CuTe"]
    TILE_OPT["Optimize Tiling<br/>MMA tiles, warps"]
    
    PIPELINE_OPT["Multi-Stage Pipeline<br/>2/3/4 stages"]
    ASYNC_OPT["Async Copy<br/>cp.async"]
    PREFETCH_OPT["Prefetching<br/>Early loads"]
    
    DTYPE_OPT["Lower Precision<br/>FP16/BF16/FP8"]
    
    START --> MEMORY_BOUND
    START --> COMPUTE_BOUND
    
    MEMORY_BOUND -->|Yes| VEC_OPT
    VEC_OPT --> COAL_OPT
    COAL_OPT --> SMEM_OPT
    SMEM_OPT --> SWIZ_OPT
    
    COMPUTE_BOUND -->|Yes| TC_OPT
    TC_OPT --> TILE_OPT
    TILE_OPT --> DTYPE_OPT
    
    SWIZ_OPT --> PIPELINE_OPT
    DTYPE_OPT --> PIPELINE_OPT
    PIPELINE_OPT --> ASYNC_OPT
    ASYNC_OPT --> PREFETCH_OPT
```

**Optimization Priority Guide:**

1. **First**: Profile to identify bottleneck (memory vs compute)
2. **Memory-bound**: Vectorization → Coalescing → SMEM tiling → Swizzling
3. **Compute-bound**: Tensor Cores → Tiling optimization → Lower precision
4. **Final**: Pipeline optimizations (multi-stage, async, prefetch)
5. **Always**: Validate correctness, measure performance, iterate

Sources: [README.md:76-119](), [README.md:199-426]()

---

