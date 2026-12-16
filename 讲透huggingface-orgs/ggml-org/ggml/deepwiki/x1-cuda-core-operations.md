<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · extra page CUDA Core Operations · fetched 2026-11-18 -->

# CUDA Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/yolo/README.md](examples/yolo/README.md)
- [src/ggml-cpu/unary-ops.cpp](src/ggml-cpu/unary-ops.cpp)
- [src/ggml-cpu/unary-ops.h](src/ggml-cpu/unary-ops.h)
- [src/ggml-cuda/argsort.cu](src/ggml-cuda/argsort.cu)
- [src/ggml-cuda/argsort.cuh](src/ggml-cuda/argsort.cuh)
- [src/ggml-cuda/binbcast.cu](src/ggml-cuda/binbcast.cu)
- [src/ggml-cuda/binbcast.cuh](src/ggml-cuda/binbcast.cuh)
- [src/ggml-cuda/clamp.cu](src/ggml-cuda/clamp.cu)
- [src/ggml-cuda/concat.cu](src/ggml-cuda/concat.cu)
- [src/ggml-cuda/conv2d.cu](src/ggml-cuda/conv2d.cu)
- [src/ggml-cuda/conv2d.cuh](src/ggml-cuda/conv2d.cuh)
- [src/ggml-cuda/convert.cu](src/ggml-cuda/convert.cu)
- [src/ggml-cuda/convert.cuh](src/ggml-cuda/convert.cuh)
- [src/ggml-cuda/cp-async.cuh](src/ggml-cuda/cp-async.cuh)
- [src/ggml-cuda/cpy-utils.cuh](src/ggml-cuda/cpy-utils.cuh)
- [src/ggml-cuda/cpy.cu](src/ggml-cuda/cpy.cu)
- [src/ggml-cuda/cpy.cuh](src/ggml-cuda/cpy.cuh)
- [src/ggml-cuda/cross-entropy-loss.cuh](src/ggml-cuda/cross-entropy-loss.cuh)
- [src/ggml-cuda/cumsum.cu](src/ggml-cuda/cumsum.cu)
- [src/ggml-cuda/fwht.cu](src/ggml-cuda/fwht.cu)
- [src/ggml-cuda/fwht.cuh](src/ggml-cuda/fwht.cuh)
- [src/ggml-cuda/gated_delta_net.cu](src/ggml-cuda/gated_delta_net.cu)
- [src/ggml-cuda/gated_delta_net.cuh](src/ggml-cuda/gated_delta_net.cuh)
- [src/ggml-cuda/getrows.cu](src/ggml-cuda/getrows.cu)
- [src/ggml-cuda/getrows.cuh](src/ggml-cuda/getrows.cuh)
- [src/ggml-cuda/mean.cu](src/ggml-cuda/mean.cu)
- [src/ggml-cuda/mean.cuh](src/ggml-cuda/mean.cuh)
- [src/ggml-cuda/mmf.cu](src/ggml-cuda/mmf.cu)
- [src/ggml-cuda/mmf.cuh](src/ggml-cuda/mmf.cuh)
- [src/ggml-cuda/mmid.cu](src/ggml-cuda/mmid.cu)
- [src/ggml-cuda/mmid.cuh](src/ggml-cuda/mmid.cuh)
- [src/ggml-cuda/mmq-few.cu](src/ggml-cuda/mmq-few.cu)
- [src/ggml-cuda/mmq-few.cuh](src/ggml-cuda/mmq-few.cuh)
- [src/ggml-cuda/mmq-load-tiles.cuh](src/ggml-cuda/mmq-load-tiles.cuh)
- [src/ggml-cuda/mmq-vec-dot.cuh](src/ggml-cuda/mmq-vec-dot.cuh)
- [src/ggml-cuda/mmvf.cu](src/ggml-cuda/mmvf.cu)
- [src/ggml-cuda/mmvf.cuh](src/ggml-cuda/mmvf.cuh)
- [src/ggml-cuda/norm.cu](src/ggml-cuda/norm.cu)
- [src/ggml-cuda/norm.cuh](src/ggml-cuda/norm.cuh)
- [src/ggml-cuda/quantize.cu](src/ggml-cuda/quantize.cu)
- [src/ggml-cuda/quantize.cuh](src/ggml-cuda/quantize.cuh)
- [src/ggml-cuda/reduce_rows.cuh](src/ggml-cuda/reduce_rows.cuh)
- [src/ggml-cuda/rope.cu](src/ggml-cuda/rope.cu)
- [src/ggml-cuda/rope.cuh](src/ggml-cuda/rope.cuh)
- [src/ggml-cuda/set-rows.cu](src/ggml-cuda/set-rows.cu)
- [src/ggml-cuda/softmax.cu](src/ggml-cuda/softmax.cu)
- [src/ggml-cuda/ssm-conv.cu](src/ggml-cuda/ssm-conv.cu)
- [src/ggml-cuda/ssm-conv.cuh](src/ggml-cuda/ssm-conv.cuh)
- [src/ggml-cuda/ssm-scan.cu](src/ggml-cuda/ssm-scan.cu)
- [src/ggml-cuda/ssm-scan.cuh](src/ggml-cuda/ssm-scan.cuh)
- [src/ggml-cuda/sum.cu](src/ggml-cuda/sum.cu)
- [src/ggml-cuda/sumrows.cu](src/ggml-cuda/sumrows.cu)
- [src/ggml-cuda/sumrows.cuh](src/ggml-cuda/sumrows.cuh)
- [src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu](src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu)
- [src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu](src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu)
- [src/ggml-cuda/top-k.cu](src/ggml-cuda/top-k.cu)
- [src/ggml-cuda/top-k.cuh](src/ggml-cuda/top-k.cuh)
- [src/ggml-cuda/topk-moe.cu](src/ggml-cuda/topk-moe.cu)
- [src/ggml-cuda/topk-moe.cuh](src/ggml-cuda/topk-moe.cuh)
- [src/ggml-cuda/unary.cu](src/ggml-cuda/unary.cu)
- [src/ggml-cuda/unary.cuh](src/ggml-cuda/unary.cuh)
- [src/ggml-cuda/vecdotq.cuh](src/ggml-cuda/vecdotq.cuh)
- [src/ggml-metal/ggml-metal-fusion.cpp](src/ggml-metal/ggml-metal-fusion.cpp)
- [src/ggml-metal/ggml-metal-fusion.h](src/ggml-metal/ggml-metal-fusion.h)
- [src/ggml-metal/kernels/argsort.metal](src/ggml-metal/kernels/argsort.metal)
- [src/ggml-metal/kernels/norm.metal](src/ggml-metal/kernels/norm.metal)
- [src/ggml-metal/kernels/ssm.metal](src/ggml-metal/kernels/ssm.metal)
- [src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp](src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp)

</details>



## Purpose and Scope

This document describes the core computational operations of the CUDA backend, including quantization type support, matrix multiplication kernels for quantized data (`MMQ`/`MMVQ`), memory management primitives, tensor copy/conversion, rotary embeddings, normalization, SSM scans, argsort/top-k, reductions, convolutions, and vendor abstraction mechanisms (HIP, MUSA). For higher-level backend architecture and device initialization, see [CUDA Backend](#3.2). For FlashAttention-specific kernels, see [FlashAttention Implementation](#3.2.2).

The CUDA backend supports three vendor platforms through abstraction headers: NVIDIA CUDA, AMD ROCm/HIP, and Moore Threads MUSA. All core operations are implemented to work across these platforms with minimal code divergence.

Sources: [src/ggml-cuda/common.cuh:1-44](), [src/ggml-cuda/common.cuh:104-106]()

---

## Vendor Abstraction Layer

The vendor abstraction layer uses preprocessor macros to map a unified API to platform-specific implementations. For example, `cudaMalloc` maps to `hipMalloc` on AMD or `musaMalloc` on Moore Threads. This allows the same kernel code to compile for all target platforms.

### Vendor Selection Diagram
"Natural Language Space" to "Code Entity Space" mapping for vendor headers and macros.

```mermaid
graph TB
    subgraph "Source Code"
        CUDACode["CUDABackendCode<br/>src/ggml-cuda/*.cu"]
    end
    
    subgraph "Vendor Headers"
        CUDAHeader["vendors/cuda.h<br/>NVIDIA CUDA"]
        HIPHeader["vendors/hip.h<br/>AMD ROCm/HIP"]
        MUSAHeader["vendors/musa.h<br/>Moore Threads MUSA"]
    end
    
    subgraph "Platform APIs"
        CUDAAPI["CUDA Runtime<br/>cuda_runtime.h<br/>cublas_v2.h"]
        HIPAPI["HIP Runtime<br/>hip_runtime.h<br/>hipblas.h"]
        MUSAAPI["MUSA Runtime<br/>musa_runtime.h<br/>mublas.h"]
    end
    
    subgraph "Compile-Time Selection"
        CUDADef["GGML_USE_CUDA"]
        HIPDef["GGML_USE_HIP"]
        MUSADef["GGML_USE_MUSA"]
    end
    
    CUDACode -->|"#include vendors/cuda.h"| CUDAHeader
    CUDACode -->|"#include vendors/hip.h"| HIPHeader
    CUDACode -->|"#include vendors/musa.h"| MUSAHeader
    
    CUDADef --> CUDAHeader
    HIPDef --> HIPHeader
    MUSADef --> MUSAHeader
    
    CUDAHeader --> CUDAAPI
    HIPHeader --> HIPAPI
    MUSAHeader --> MUSAAPI
```

**Key Abstraction Mechanisms:**

| Unified Symbol | NVIDIA CUDA | AMD HIP | Moore Threads MUSA |
|----------------|-------------|---------|-------------------|
| `cudaMalloc` | `cudaMalloc` | `hipMalloc` [src/ggml-cuda/vendors/hip.h:86]() | `musaMalloc` |
| `cublasGemmEx` | `cublasGemmEx` | `hipblasGemmEx` [src/ggml-cuda/vendors/hip.h:44]() | `mublasGemmEx` |
| `cudaStream_t` | `cudaStream_t` | `hipStream_t` [src/ggml-cuda/vendors/hip.h:147]() | `musaStream_t` |
| `__shfl_sync` | `__shfl_sync` | `__shfl` [src/ggml-cuda/vendors/hip.h:36]() | `__shfl_sync` |

Sources: [src/ggml-cuda/common.cuh:12-22](), [src/ggml-cuda/vendors/hip.h:1-150]()

---

## Architecture and Compute Capability Detection

Each device's compute capability is encoded as an integer. This value determines which kernel variants and hardware features are available (e.g., `dp4a`, `MMA`, `MFMA`).

### Architecture Hierarchy
Mapping of compute capability macros to hardware families.

```mermaid
graph LR
    subgraph "Compute Capability Constants"
        NVIDIA["NVIDIA<br/>GGML_CUDA_CC_PASCAL=600<br/>GGML_CUDA_CC_VOLTA=700<br/>GGML_CUDA_CC_TURING=750<br/>GGML_CUDA_CC_BLACKWELL=1200"]
        AMD["AMD<br/>GGML_CUDA_CC_OFFSET_AMD=0x1000000<br/>GGML_CUDA_CC_CDNA1=0x1000908<br/>GGML_CUDA_CC_CDNA3=0x1000942<br/>GGML_CUDA_CC_RDNA3=0x1001100"]
        MTHREADS["Moore Threads<br/>GGML_CUDA_CC_OFFSET_MTHREADS=0x0100000<br/>GGML_CUDA_CC_QY1=0x0100210<br/>GGML_CUDA_CC_PH1=0x0100310"]
    end
    
    subgraph "Hardware Features"
        DP4A["GGML_CUDA_CC_DP4A (610)"]
        VOLTA["GGML_CUDA_CC_VOLTA (700)"]
        BW["GGML_CUDA_CC_BLACKWELL (1200)"]
    end
    
    NVIDIA --> DP4A
    NVIDIA --> VOLTA
    NVIDIA --> BW
```

The system uses `ggml_cuda_highest_compiled_arch` to determine the best available code path based on the architectures targeted during compilation. Specialized support for Blackwell includes native FP4 Tensor Core instructions [src/ggml-cuda/common.cuh:59]().

Sources: [src/ggml-cuda/common.cuh:50-109](), [src/ggml-cuda/common.cuh:135-150]()

---

## Quantized Matrix Multiplication (MMQ) and Tile Loading

### MMQ Execution Flow
Natural Language to Code Entity mapping for the MMQ pipeline.

```mermaid
graph TB
    subgraph "Entry Point"
        Start["ggml_cuda_mul_mat_q"]
    end
    
    subgraph "Data Preparation"
        Quant["quantize_mmq_q8_1_cuda"]
        Pool["ggml_cuda_pool_alloc"]
    end
    
    subgraph "Kernel Dispatch"
        Switch["ggml_cuda_mul_mat_q_switch_type"]
        Case["mul_mat_q_case"]
    end
    
    subgraph "Tile Loading Functions"
        LoadQ1["ggml_cuda_mmq_load_tiles_q1_0"]
        LoadQ2["ggml_cuda_mmq_load_tiles_q2_0"]
    end
    
    subgraph "Hardware Kernels"
        MMA["MMA Kernels (Volta+)"]
        DP4A["DP4A Kernels (Pascal)"]
        WMMA["WMMA Kernels (RDNA3)"]
    end
    
    Start --> Pool
    Start --> Quant
    Quant --> Switch
    Switch --> Case
    Case --> LoadQ1
    Case --> LoadQ2
    LoadQ1 --> MMA
    LoadQ2 --> DP4A
    Case --> WMMA
```

MMQ kernels perform matrix multiplication where the left matrix (`src0`) is quantized and the right matrix (`src1`) is converted to an internal `block_q8_1_mmq` format on-the-fly. For Blackwell, `src1` is quantized to FP4 using `quantize_mmq_nvfp4` [src/ggml-cuda/quantize.cu:128](). Tile loading helpers such as `ggml_cuda_mmq_load_tiles_q1_0` and `ggml_cuda_mmq_load_tiles_q2_0` fetch quantized blocks into shared memory [src/ggml-cuda/mmq-load-tiles.cuh:7-121]().

**Supported Internal Layouts:**
- `MMQ_Q8_1_DS_LAYOUT_D4`: 1 scale per 32 values [src/ggml-cuda/mmq.cuh:19]().
- `MMQ_Q8_1_DS_LAYOUT_DS4`: 1 scale + 1 partial sum per 32 values [src/ggml-cuda/mmq.cuh:20]().
- `MMQ_Q8_1_DS_LAYOUT_D2S6`: 1 scale per 64 values + 1 partial sum per 16 values [src/ggml-cuda/mmq.cuh:21]().

Sources: [src/ggml-cuda/mmq.cu:79-164](), [src/ggml-cuda/mmq.cuh:18-100](), [src/ggml-cuda/mmq-load-tiles.cuh:1-140]()

### MMQ Tile Organization
MMQ uses shared memory tiles to optimize data access. Tiles are padded to avoid bank conflicts [src/ggml-cuda/mmq.cuh:114]().

| Parameter | Definition | Value |
|-----------|------------|-------|
| `MMQ_TILE_NE_K` | K dimension tile base size | 32 [src/ggml-cuda/mmq.cuh:115]() |
| `MMQ_ITER_K` | K iteration size (standard) | 256 [src/ggml-cuda/mmq.cuh:9]() |
| `MMQ_ITER_K_FP4` | K iteration size (FP4) | 512 [src/ggml-cuda/mmq.cuh:10]() |
| `MMQ_NWARPS` | Warps per block | 8 [src/ggml-cuda/mmq.cuh:11]() |

Sources: [src/ggml-cuda/mmq.cuh:9-11](), [src/ggml-cuda/mmq.cuh:115-150]()

---

## Matrix-Vector Multiplication (MMVQ)

MMVQ kernels are specialized for small batch sizes. They use a different parallelization strategy, assigning multiple warps to reduce partial products for a single row.

**Key MMVQ Logic:**
- `get_vec_dot_q_cuda(type)`: Selects the appropriate dot product implementation for the quantization type [src/ggml-cuda/mmvq.cu:10-36]().
- `get_device_table_id(cc)`: Maps compute capability to architecture-tuned parameter tables [src/ggml-cuda/mmvq.cu:89-106]().
- `get_mmvq_mmid_max_batch_pascal_older`: Thresholds for using MMVQ on older hardware [src/ggml-cuda/mmvq.cu:112-137]().

Sources: [src/ggml-cuda/mmvq.cu:1-150]()

---

## Dequantization and Copy Operations

The CUDA backend provides support for converting between formats and copying tensors across memory spaces.

### Copy Kernel Selection
The copy system dispatches to specialized kernels:
- `cpy_scalar`: General purpose copy for flattened tensors [src/ggml-cuda/cpy.cu:15-42]().
- `cpy_scalar_transpose`: Optimized transpose copy using shared memory tiles and double buffering [src/ggml-cuda/cpy.cu:45-98]().
- `cpy_blck_q8_0_f32`: Specific block dequantization during copy [src/ggml-cuda/cpy.cu:100-110]().

### Specialized Dequantization & Conversion
- `dequantize_block`: Generic block dequantizer handling various Q and IQ formats [src/ggml-cuda/convert.cu:9-41]().
- `dequantize_block_q8_0_f16`: Uses shared memory to coalesce loads for Q8_0 to FP16 conversion on Pascal+ [src/ggml-cuda/convert.cu:44-82]().
- `dequantize_block_q4_0` / `dequantize_block_q4_1`: 4-bit dequantization routines [src/ggml-cuda/convert.cu:85-137]().
- `dequantize_block_q2_K` through `dequantize_block_q6_K`: K-quant dequantization pipelines [src/ggml-cuda/convert.cu:142-174]().

Sources: [src/ggml-cuda/cpy.cu:1-165](), [src/ggml-cuda/convert.cu:1-206]()

---

## Unary, Binary Broadcast, and Get Rows Operations

- **Unary Ops**: Standard operations like `op_silu`, `op_gelu`, `op_abs`, and `op_neg` are invoked via `unary_op_kernel` or `unary_op_kernel_strided` managed by `ggml_cuda_op_unary` [src/ggml-cuda/unary.cu:4-199]().
- **Binary Broadcast Operations**: `k_bin_bcast` and `k_bin_bcast_unravel` handle broadcasting arithmetic (`op_add`, `op_mul`, `op_div`, etc.) across differently-shaped tensors [src/ggml-cuda/binbcast.cu:9-156]().
- **Get Rows**: `k_get_rows`, `k_get_rows_kq`, and `k_get_rows_float` extract rows based on index tensors for embedding layers [src/ggml-cuda/getrows.cu:5-130]().

Sources: [src/ggml-cuda/unary.cu:4-199](), [src/ggml-cuda/binbcast.cu:1-156](), [src/ggml-cuda/getrows.cu:1-150]()

---

## RoPE, Normalization, and Softmax

### RoPE (Rotary Positional Embedding)
The `rope.cu` module implements Rotary Positional Embedding, including the YaRN (Yet another RoPE Next) scaling algorithm.
- `rope_yarn_ramp`: Calculates the ramp function for YaRN [src/ggml-cuda/rope.cu:15-18]().
- `rope_yarn`: Applies frequency scaling and extrapolation factors to compute `cos_theta` and `sin_theta` [src/ggml-cuda/rope.cu:22-41]().
- `rope_norm` and `rope_neox`: Templated kernels supporting standard and Neox layout variations, along with fusion optimizations like `VIEW` and `SET_ROWS` [src/ggml-cuda/rope.cu:44-164]().

### Normalization and Softmax
- Normalization operations (`norm.cu`) and Softmax (`softmax.cu`) perform row-wise statistics and exponential reductions using warp-level primitives.

Sources: [src/ggml-cuda/rope.cu:1-164](), [src/ggml-cuda/norm.cu](), [src/ggml-cuda/softmax.cu]()

---

## State Space Models (SSM) and Gated Delta Net

The `ssm-scan.cu` module provides kernels for State Space Models (e.g., Mamba).
- `SSM_SSD_MIN_TOKENS`: Threshold (128 tokens) determining whether to use the SSD (State Space Duality) matmul path or the recurrent scan path [src/ggml-cuda/ssm-scan.cu:13]().
- `ssm_scan_f32`: Templated kernel processing sequence items using `cub::BlockLoad` and `cub::BlockStore` when `USE_CUB` is defined [src/ggml-cuda/ssm-scan.cu:33-137]().
- `ssm_scan_f32_group`: Grouped SSM scan variant [src/ggml-cuda/ssm-scan.cu:144-161]().
- `gated_delta_net_cuda`: Implements Gated Delta Net recurrence updates [src/ggml-cuda/gated_delta_net.cu:11-158]().

Sources: [src/ggml-cuda/ssm-scan.cu:1-161](), [src/ggml-cuda/gated_delta_net.cu:1-158]()

---

## Argsort, Top-K, and Mixture-of-Experts (MoE)

- **Argsort**: `argsort_f32_i32_cuda_cub` uses NVIDIA CUB (`DeviceRadixSort`, `DeviceSegmentedRadixSort`) to sort rows concurrently, supporting stream capture for CUDA Graphs [src/ggml-cuda/argsort.cu:3-135]().
- **Mixture-of-Experts (MoE) Top-K**: `topk_moe_cuda` fuses pre-softmax/sigmoid calculations, top-k argmax reductions, and expert index writes [src/ggml-cuda/topk-moe.cu:139-186](). It relies on warp-local helpers like `softmax_warp_inplace`, `sigmoid_warp_inplace`, and `sqrt_softplus_warp_inplace` [src/ggml-cuda/topk-moe.cu:18-81]().

Sources: [src/ggml-cuda/argsort.cu:3-135](), [src/ggml-cuda/topk-moe.cu:1-186]()

---

## Reductions and Conv2D

- **Reductions**: `sum.cu`, `mean.cu`, and `sumrows.cu` provide parallel reduction across tensor dimensions using shared memory and warp intrinsics, supported by `reduce_rows.cuh` [src/ggml-cuda/sum.cu](), [src/ggml-cuda/mean.cu](), [src/ggml-cuda/sumrows.cu](), [src/ggml-cuda/reduce_rows.cuh]().
- **Conv2D**: Convolutional forward and backward passes are handled in `conv2d.cu` and `ssm-conv.cu`.

Sources: [src/ggml-cuda/conv2d.cu](), [src/ggml-cuda/ssm-conv.cu]()

---

## Quantization and Conversion Pipelines

The `quantize.cu` module contains kernels for packing float data into quantized GGML formats.
- `quantize_q8_1`: Quantizes float vectors into `block_q8_1` with warp-level reductions for scale factors [src/ggml-cuda/quantize.cu:54-101]().
- `compute_e8m0_scale`: Computes E8M0 scale factors for FP4 / NVFP4 formats [src/ggml-cuda/quantize.cu:103-124]().
- `quantize_mmq_nvfp4`: Quantizes activations to NVFP4 for Blackwell Tensor Core execution paths [src/ggml-cuda/quantize.cu:128-187]().

Sources: [src/ggml-cuda/quantize.cu:1-187]()

---

