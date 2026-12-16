<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · extra page FlashAttention Implementation · fetched 2026-11-19 -->

# FlashAttention Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-cuda/fattn-common.cuh](src/ggml-cuda/fattn-common.cuh)
- [src/ggml-cuda/fattn-mma-f16.cuh](src/ggml-cuda/fattn-mma-f16.cuh)
- [src/ggml-cuda/fattn-tile.cu](src/ggml-cuda/fattn-tile.cu)
- [src/ggml-cuda/fattn-tile.cuh](src/ggml-cuda/fattn-tile.cuh)
- [src/ggml-cuda/fattn-vec.cuh](src/ggml-cuda/fattn-vec.cuh)
- [src/ggml-cuda/fattn.cu](src/ggml-cuda/fattn.cu)
- [src/ggml-cuda/lightning-indexer.cu](src/ggml-cuda/lightning-indexer.cu)
- [src/ggml-cuda/lightning-indexer.cuh](src/ggml-cuda/lightning-indexer.cuh)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu)
- [src/ggml-cuda/template-instances/generate_cu_files.py](src/ggml-cuda/template-instances/generate_cu_files.py)
- [src/ggml-metal/kernels/fa_aux.metal](src/ggml-metal/kernels/fa_aux.metal)

</details>



This document describes the CUDA FlashAttention implementation in GGML, which provides memory-efficient attention computation for transformer models. For the broader CUDA backend architecture, see [CUDA Backend](#3.2). For other attention-related operations, see the core operation documentation in [Tensor Operations and Computation Graphs](#2.1).

## Purpose and Scope

The FlashAttention implementation provides optimized computation of the attention mechanism $\text{softmax}(Q K^T) V$ using tiled algorithms that minimize HBM (High Bandwidth Memory) traffic. The implementation includes:

- Multiple kernel variants optimized for different GPU architectures (Volta, Turing, Ampere, Ada Lovelace, Blackwell).
- Support for various head dimensions (40, 64, 72, 80, 96, 112, 128, 192, 256, 320, 512, 576).
- Quantized K/V tensor support (Q4_0, Q4_1, Q5_0, Q5_1, Q8_0, BF16, F16, F8_E4M3).
- Grouped Query Attention (GQA) optimizations for varied query/key head ratios.
- ALiBi positional bias and logit softcapping.
- Numerical stability enhancements for softmax calculations using specific thresholds and offsets.

Sources: [src/ggml-cuda/fattn.cu:1-170](), [src/ggml-cuda/fattn-common.cuh:1-43](), [src/ggml-cuda/template-instances/generate_cu_files.py:6-12]()

## Architecture Overview

The FlashAttention implementation uses a dispatcher pattern that selects the optimal kernel variant based on GPU compute capability and input characteristics.

**FlashAttention Kernel Dispatcher Architecture**
```mermaid
graph TB
    subgraph "Entry Point"
        ENTRY["ggml_cuda_flash_attn_ext()"]
    end
    
    subgraph "Kernel Selection Logic"
        MMA_S1["ggml_cuda_flash_attn_ext_mma_f16_shall_use_sparse()"]
        TILE_DISP["ggml_cuda_flash_attn_ext_tile()"]
    end
    
    subgraph "Kernel Variants"
        MMA["MMA Kernel<br/>(Turing+ Tensor Cores)<br/>fattn-mma-f16.cuh"]
        WMMA["WMMA Kernel<br/>(Volta/HIP/MUSA)<br/>fattn-wmma-f16.cu"]
        VEC["Vector Kernel<br/>(Quantized/Small Batch)<br/>fattn-vec.cuh"]
        TILE["Tile Kernel<br/>(Fallback/Generic)<br/>fattn-tile.cuh"]
    end
    
    subgraph "Common Utilities"
        COMMON["fattn-common.cuh"]
        VDOT["vec_dot_fattn_vec_KQ_*"]
    end
    
    ENTRY --> MMA_S1
    ENTRY --> TILE_DISP
    MMA_S1 --> MMA
    TILE_DISP --> TILE
    
    MMA --> COMMON
    VEC --> VDOT
    TILE --> WMMA
```
Sources: [src/ggml-cuda/fattn.cu:117-170](), [src/ggml-cuda/fattn-tile.cu:4-59](), [src/ggml-cuda/fattn-common.cuh:21-43]()

## Kernel Selection Logic

The kernel selection process prioritizes hardware-specific optimizations while providing fallbacks for edge cases.

### Selection Criteria

The dispatcher evaluates multiple factors to choose the kernel path:

| Factor | Impact on Selection |
|--------|-------------------|
| **Compute Capability** | Determines MMA vs WMMA. Turing (75) and higher use MMA paths. [src/ggml-cuda/fattn.cu:139-169]() |
| **Head Dimension (D)** | Templates are specialized for specific sizes. `DKQ` (Query/Key) and `DV` (Value) can differ (e.g., DeepSeek 576/512, MiMo 192/128). [src/ggml-cuda/fattn-tile.cu:8-55]() |
| **Batch Size** | Very small batches trigger smaller tiled MMA kernels or vector paths. [src/ggml-cuda/fattn-vec.cuh:19-21]() |
| **GQA Ratio** | Grouped Query Attention ratio determines `ncols2` (number of columns processed in parallel). [src/ggml-cuda/fattn-vec.cuh:110-112]() |
| **Quantization** | Quantized tensors fall back to `fattn-vec` or specialized tile paths if MMA is not available. [src/ggml-cuda/fattn-vec.cuh:98-99]() |

Sources: [src/ggml-cuda/fattn.cu:117-170](), [src/ggml-cuda/fattn-common.cuh:44-53]()

## MMA Implementation Architecture

The MMA (Matrix Multiply-Accumulate) kernel is the primary implementation for modern GPUs. It uses native tensor core instructions via the `ggml_cuda_mma` namespace.

### Configuration System
MMA execution is governed by `fattn_mma_config`, which tunes parameters for specific architectures (Ampere, Turing, Volta).

| Parameter | Purpose |
|-----------|---------|
| `nthreads` | Threads per CUDA block. [src/ggml-cuda/fattn-mma-f16.cuh:11]() |
| `nbatch_fa` | KV rows per softmax rescaling iteration. [src/ggml-cuda/fattn-mma-f16.cuh:13]() |
| `nstages_target`| Pipeline stages (1 for synchronous, 2 for `cp.async` preloading). [src/ggml-cuda/fattn-mma-f16.cuh:17]() |
| `Q_in_reg` | Whether to keep Query values permanently in registers. [src/ggml-cuda/fattn-mma-f16.cuh:18]() |

The kernel uses specialized configs for head sizes up to 576, including asymmetric cases where DKQ=576 and DV=512. [src/ggml-cuda/fattn-mma-f16.cuh:92-93]()

Sources: [src/ggml-cuda/fattn-mma-f16.cuh:10-37](), [src/ggml-cuda/fattn-mma-f16.cuh:92-93]()

## WMMA and Tile Kernels

The WMMA (Warp Matrix Multiply-Accumulate) implementation supports Volta architecture and non-NVIDIA backends (HIP, MUSA).

- **WMMA**: Uses `nvcuda::wmma` or `rocwmma` fragments, handling padded dimensions to reduce shared memory bank conflicts. [src/ggml-cuda/fattn-tile.cuh:10-19]()
- **Tile Kernel**: A more generic tiled implementation (`ggml_cuda_flash_attn_ext_tile`) used as a fallback or for specific head sizes like 40, 72, or 320. [src/ggml-cuda/fattn-tile.cu:4-59]()

Sources: [src/ggml-cuda/fattn-tile.cuh:10-88](), [src/ggml-cuda/fattn-tile.cu:4-59]()

## Quantization and Vector Support

The `fattn-vec` variant (`flash_attn_ext_vec`) is optimized for small batches and quantized K/V caches.

### Vector Dot Products
Specialized dot product functions are implemented for various types:

- `vec_dot_fattn_vec_KQ_f16`: Uses `half2` accumulation. [src/ggml-cuda/fattn-common.cuh:88-116]()
- `vec_dot_fattn_vec_KQ_bf16`: Supports BFloat16 via `nv_bfloat162`. [src/ggml-cuda/fattn-common.cuh:118-147]()
- `vec_dot_fattn_vec_KQ_f8_e4m3`: FP8 E4M3 dot product implementation. [src/ggml-cuda/fattn-common.cuh:149-168]()

Sources: [src/ggml-cuda/fattn-common.cuh:88-168](), [src/ggml-cuda/fattn-vec.cuh:19-43]()

## Lightning Indexer

The Lightning Indexer (`lightning-indexer.cu`) provides accelerated sparse attention index calculation using WMMA/Tensor Core operations (`lightning_indexer_kernel_mma`) to compute scores prior to full attention routing.

**Lightning Indexer Data Flow**
```mermaid
graph TB
    subgraph "Inputs"
        Q_IN["Q Tensor (Queries)"]
        K_IN["K Tensor (Keys)"]
        W_IN["W Tensor (Weights)"]
        M_IN["M Tensor (Mask)"]
    end
    
    subgraph "Kernel Processing"
        LD_SH["lightning_indexer_kernel_mma()"]
        PH1["Phase 1: Load Weights & Q Tile to Shared Memory"]
        PH2["Phase 2: Load & Dequantize K to Shared Memory"]
        PH3["Phase 3: MMA Matrix Multiplication (Q x K^T)"]
    end
    
    subgraph "Output"
        DST["Sparse Indices / Scores Output"]
    end
    
    Q_IN --> LD_SH
    K_IN --> LD_SH
    W_IN --> LD_SH
    M_IN --> LD_SH
    
    LD_SH --> PH1
    LD_SH --> PH2
    PH1 --> PH3
    PH2 --> PH3
    PH3 --> DST
```
Sources: [src/ggml-cuda/lightning-indexer.cu:19-141]()

## Stream-K Optimization and Sparse Mask Compaction

To handle varying workload distributions across highly parallel streaming multiprocessors, GGML implements mask compaction and chunked execution strategies:

- `ggml_cuda_flash_attn_ext_compact_mask`: Compacts sparse attention masks into active indices using `flash_attn_mask_to_sparse_indices` to skip fully masked blocks. [src/ggml-cuda/fattn.cu:117-137]()
- **Stream-K Load Balancing**: Workloads are distributed dynamically across CUDA thread blocks to prevent tail effects during long-context decoding phases.

Sources: [src/ggml-cuda/fattn.cu:11-137]()

## Softmax and Numerical Stability

FlashAttention in GGML implements specific offsets and thresholds to prevent `NaN` and overflow:

- `FATTN_KQ_MAX_OFFSET`: Shifts the VKQ accumulator range up by a factor of 8 (`3.0f * 0.6931f`) to reduce numerical overflow. [src/ggml-cuda/fattn-common.cuh:19]()
- `SOFTMAX_FTZ_THRESHOLD`: Flushes softmax exponents to zero if values are smaller than `-20.0f` to avoid subnormal/NaN issues. [src/ggml-cuda/fattn-common.cuh:11]()
- `HALF_MAX_HALF`: Used to initialize KQ maximums to avoid `NaN` during subtraction. [src/ggml-cuda/fattn-common.cuh:10]()

Sources: [src/ggml-cuda/fattn-common.cuh:9-20]()

## Build Infrastructure

The kernels are heavily specialized via template metaprogramming. To manage compile times and binary size, GGML uses a generation script.

**Template Instance Generation**
```mermaid
graph LR
    GEN["generate_cu_files.py"]
    HEADS["HEAD_SIZES_KQ<br/>(40, 64, 72, 80, 96, 112, 128, 192, 256, 320, 512, 576)"]
    TYPES["TYPES_KV<br/>(F16, Q4_0, Q4_1, Q5_0, Q5_1, Q8_0, BF16, F8_E4M3)"]
    
    GEN -->|Iterates| HEADS
    GEN -->|Iterates| TYPES
    GEN --> T_TILE["fattn-tile-instance-*.cu"]
    GEN --> T_VEC["fattn-vec-instance-*.cu"]
    GEN --> T_MMA["fattn-mma-f16-instance-*.cu"]
```
The script `generate_cu_files.py` creates individual `.cu` files for each required head size and quantization type combination, allowing for parallel compilation and target-specific pruning for models like DeepSeek (576) or MiMo (192). [src/ggml-cuda/template-instances/generate_cu_files.py:1-115]()

Sources: [src/ggml-cuda/template-instances/generate_cu_files.py:1-115]()

---

