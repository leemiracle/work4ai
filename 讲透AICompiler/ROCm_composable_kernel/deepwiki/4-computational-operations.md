<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 4 Computational Operations · fetched 2026-11-17 -->

# Computational Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ck_tile/03_gemm/CMakeLists.txt](example/ck_tile/03_gemm/CMakeLists.txt)
- [example/ck_tile/03_gemm/gemm_basic.cpp](example/ck_tile/03_gemm/gemm_basic.cpp)
- [example/ck_tile/03_gemm/gemm_splitk_two_stage_invoker.hpp](example/ck_tile/03_gemm/gemm_splitk_two_stage_invoker.hpp)
- [example/ck_tile/03_gemm/gemm_utils.hpp](example/ck_tile/03_gemm/gemm_utils.hpp)
- [example/ck_tile/03_gemm/run_gemm_example.inc](example/ck_tile/03_gemm/run_gemm_example.inc)
- [example/ck_tile/03_gemm/universal_gemm.cpp](example/ck_tile/03_gemm/universal_gemm.cpp)
- [example/ck_tile/03_gemm/universal_gemm_invoker.hpp](example/ck_tile/03_gemm/universal_gemm_invoker.hpp)
- [example/ck_tile/16_batched_gemm/batched_gemm.cpp](example/ck_tile/16_batched_gemm/batched_gemm.cpp)
- [example/ck_tile/16_batched_gemm/batched_gemm.hpp](example/ck_tile/16_batched_gemm/batched_gemm.hpp)
- [example/ck_tile/16_batched_gemm/run_batched_gemm_example.inc](example/ck_tile/16_batched_gemm/run_batched_gemm_example.inc)
- [example/ck_tile/18_flatmm/CMakeLists.txt](example/ck_tile/18_flatmm/CMakeLists.txt)
- [example/ck_tile/18_flatmm/flatmm_basic.cpp](example/ck_tile/18_flatmm/flatmm_basic.cpp)
- [example/ck_tile/18_flatmm/flatmm_basic.hpp](example/ck_tile/18_flatmm/flatmm_basic.hpp)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm.cpp](example/ck_tile/18_flatmm/mxgemm/mx_flatmm.cpp)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm.hpp](example/ck_tile/18_flatmm/mxgemm/mx_flatmm.hpp)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cmake](example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cmake)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cpp.in](example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cpp.in)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.hpp](example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.hpp)
- [example/ck_tile/18_flatmm/mxgemm/run_mx_flatmm.inc](example/ck_tile/18_flatmm/mxgemm/run_mx_flatmm.inc)
- [example/ck_tile/18_flatmm/run_flatmm_example.inc](example/ck_tile/18_flatmm/run_flatmm_example.inc)
- [example/ck_tile/gemm_common/vector_size_fallback_dispatch.hpp](example/ck_tile/gemm_common/vector_size_fallback_dispatch.hpp)
- [include/ck_tile/core/tensor/transpose_tile.hpp](include/ck_tile/core/tensor/transpose_tile.hpp)
- [include/ck_tile/ops/flatmm/block/block_flatmm_asmem_bsmem_creg_v1.hpp](include/ck_tile/ops/flatmm/block/block_flatmm_asmem_bsmem_creg_v1.hpp)
- [include/ck_tile/ops/flatmm/kernel/flatmm_kernel.hpp](include/ck_tile/ops/flatmm/kernel/flatmm_kernel.hpp)
- [include/ck_tile/ops/flatmm/kernel/mx_flatmm_kernel.hpp](include/ck_tile/ops/flatmm/kernel/mx_flatmm_kernel.hpp)
- [include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp](include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp)
- [include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp](include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp)
- [include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1.hpp](include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1.hpp)
- [include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp](include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp)
- [include/ck_tile/ops/gemm.hpp](include/ck_tile/ops/gemm.hpp)
- [include/ck_tile/ops/gemm/block/block_mx_asmem_breg_creg.hpp](include/ck_tile/ops/gemm/block/block_mx_asmem_breg_creg.hpp)
- [include/ck_tile/ops/gemm/kernel/batched_gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/batched_gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/kernel/universal_gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/universal_gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_default_policy.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_default_policy.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v5.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v5.hpp)
- [include/ck_tile/ops/gemm/pipeline/tile_gemm_shape.hpp](include/ck_tile/ops/gemm/pipeline/tile_gemm_shape.hpp)
- [include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1.hpp](include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1.hpp)
- [include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1_policy.hpp](include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1_policy.hpp)
- [script/run_ck_profiler_gemm_with_csv_shapes.py](script/run_ck_profiler_gemm_with_csv_shapes.py)
- [test/ck_tile/batched_gemm/test_batched_gemm_util.hpp](test/ck_tile/batched_gemm/test_batched_gemm_util.hpp)
- [test/ck_tile/gemm/CMakeLists.txt](test/ck_tile/gemm/CMakeLists.txt)
- [test/ck_tile/gemm/test_gemm_pipeline_kernel_types.hpp](test/ck_tile/gemm/test_gemm_pipeline_kernel_types.hpp)
- [test/ck_tile/gemm/test_gemm_pipeline_ut_cases.inc](test/ck_tile/gemm/test_gemm_pipeline_ut_cases.inc)
- [test/ck_tile/gemm/test_gemm_pipeline_util.hpp](test/ck_tile/gemm/test_gemm_pipeline_util.hpp)
- [test/ck_tile/gemm/test_universal_gemm_argument_validation.cpp](test/ck_tile/gemm/test_universal_gemm_argument_validation.cpp)

</details>





## Purpose and Scope

This section provides a high-level overview of the principal computational operations implemented in Composable Kernel (CK). These operations represent the specialized GPU kernels for compute-intensive tasks such as matrix multiplication, transformer attention, convolutions, and normalization. They build upon the core abstractions like data types, memory buffers, and tile operations defined in [Core Infrastructure](#3).

For detailed technical implementations and usage, each major operation has its dedicated child page:

- GEMM (General Matrix Multiplication)  
- FMHA (Fused Multi-Head Attention)  
- Grouped Convolution Operations  
- Fused Mixture of Experts (MoE) Operations  
- Normalization, Reduction and Elementwise Operations  
- Contraction and Other Tensor Operations  

This page confines itself to concise descriptions of these computational families and their roles within the library.

## Operation Families Overview

Composable Kernel organizes its computational kernels into the following primary families, each optimized for specific linear algebra and neural network primitives:

| Family                              | Description                                         | Use Cases                                   | Child Page                                            |
|-----------------------------------|-----------------------------------------------------|---------------------------------------------|-------------------------------------------------------|
| **GEMM**                          | General Matrix Multiplication and variants           | Dense linear algebra, MLP layers            | [GEMM (General Matrix Multiplication)](#4.1)         |
| **FMHA**                         | Fused Multi-Head Attention Kernels                    | Transformer models, LLM inference/training  | [FMHA (Fused Multi-Head Attention)](#4.2)            |
| **Grouped Convolution**           | Forward, backward convolutions with group support    | CNN layers, grouped convolution              | [Grouped Convolution Operations](#4.3)                |
| **Fused Mixture of Experts (MoE)** | Mixture of Experts routing, sorting, and specialized kernels | Sparse mixture of experts models             | [Fused Mixture of Experts (MoE) Operations](#4.4)     |
| **Normalization, Reduction and Elementwise** | Layernorm, softmax, topk, pooling, permute, and more | Normalization, activation, and reduction ops | [Normalization, Reduction and Elementwise Operations](#4.5) |
| **Tensor Contraction and Other Tensor Ops** | General tensor contractions, image-to-column, rearrange | High-dimensional tensor operations            | [Contraction and Other Tensor Operations](#4.6)       |

Each family encapsulates specialized GPU kernels that follow CK's tile and pipeline abstractions for efficient parallelization on AMD GPUs.

---

## GEMM (General Matrix Multiplication)

GEMM operations implement the fundamental matrix multiplication and accumulation:

```
C = α·A×B + β·C
```

extensively configurable for data types, tensor layouts, batching, and fused epilogues.

### Key GEMM Variants

- **Standard GEMM:** Single matrix multiplication over M×N×K dimensions supporting row-major and column-major layouts, configurable strides, and data types including FP16, BF16, FP8, and INT8.  
- **Batched and Grouped GEMM:** Batched GEMM kernels support multiple independent GEMMs with fixed or variable layouts, while grouped GEMM kernels efficiently handle collections of GEMMs of varying sizes as a group.  
- **Multi-D and Multi-ABD GEMM:** Supports multi-dimensional batching and additional auxiliary tensors fused into computation for advanced use cases.  
- **Split-K and Stream-K GEMM:** Strategies to parallelize large K dimension accumulation by splitting the reduction, including two-stage and persistent kernel execution to maximize parallelism and memory efficiency.  
- **Quantized GEMM and Block-Scaling (MX):** Supports quantization modes such as AQuant, BQuant, ABQuant, row/column-wise, and tensor-wide scaling, with specialized block scale GEMM kernels and pipelines to efficiently handle quantized inputs and output scaling.  
- **FlatMM:** Optimized GEMM variant using pre-shuffled B matrices to improve memory access patterns and kernel throughput.

### Pipeline Implementations

CK provides multiple GEMM pipeline variants optimized for different computational workloads:

- **Memory Pipeline:** Prefetch-heavy pipeline optimized for memory-bound workloads with multiple prefetch stages.  
- **Compute Pipelines (V3, V4, V5, V6):** Progressive versions with enhanced data partitioning, double-buffer LDS usage, instruction scheduling, wave group support, and architectural tuning to maximize compute utilization.  
- **Async Pipeline:** Uses asynchronous LDS loads to hide latency on supported hardware (gfx950).  
- **Warp-Level GEMM and Hardware Instructions:** Utilizes MFMA, WMMA, SMFMAC instructions with warp-level dispatchers managing instruction attributes and tile sizes for performance.

### Execution Flow

The GEMM execution proceeds through the following layers:

1. **Host API Layer:** User constructs `GemmHostArgs` specifying pointers to device memory, tensor dimensions, strides, and batch info.  
2. **Kernel Layer:** The `GemmKernel` class (and variants) translate host arguments into device kernel dispatches, configuring pipeline selection and tile partitioning.  
3. **Pipeline Layer:** The core computation is implemented via selectable `GemmPipeline` types implementing blockwise GEMM using prefetching, LDS tiling, and accumulation loops.  
4. **Block and Warp Layer:** Data tiles are loaded collaboratively, and warp-level instructions perform matrix multiply-accumulates with epilogue fusion for storing results.

This modular structure enables tuning and extension by swapping pipeline policies or kernel implementations.

_For detailed descriptions and examples, see [GEMM (General Matrix Multiplication)](#4.1)._

---

## FMHA (Fused Multi-Head Attention)

FMHA kernels implement the scaled dot-product attention operation pivotal to transformer models:

```
S = Q × K^T
S' = scale × S
S'' = S' + bias
P = softmax(S'', mask)
O = P × V
```

### Overview

CK offers comprehensive FMHA support including:

- **Forward Kernels:** Fused implementations that integrate attention score computation, scaling, masking, biasing, softmax, and output product in one kernel.  
- **SplitKV Variants:** Segment key/value tensors to reduce memory usage for very long sequences.  
- **AppendKV and PagedKV:** Support incremental caching and paged storage for transformer decoding with KV caches.  
- **Backward Pass:** Gradient computation kernels supporting deterministic and non-deterministic modes with workspace management.  
- **Pipeline Variants:** QR (register-resident Q), QS (shared-memory Q), and QR Async that leverages asynchronous loads for latency hiding.  

### Features

- Supports various attention masks (causal, general, window) and bias mechanisms (including ALiBi).  
- Dropout with seed granularity for reproducibility.  
- FP8 and BF16 quantization support for transformer fine-tuning and inference.  
- Log-sum-exp storage for stable gradient computation.

FMHA kernels play a critical role in accelerating modern large language model training and inference.

_Refer to [FMHA (Fused Multi-Head Attention)](#4.2) for full technical details._

---

## Grouped Convolution Operations

Grouped convolutions split convolution layers into independent groups to reduce complexity and enable channel-wise efficiency.

- Support 2D and 3D grouped convolution forward, backward data, and backward weight operations.  
- Handle diverse data layouts such as `NGCHW`, `NHWGC`, `GKCYX`, and `GKYXC` for conv-to-GEMM transformations.  
- Underlying implementation uses XDL, WMMA, and DL algorithms targeting optimized kernel throughput.  
- Experimental support and instance generation provided in the `ck_tile` framework for grouped convolutions.

Group convolutions are fundamental for modern CNN architectures emphasizing sparsity or multi-path feature extraction.

Refer to [Grouped Convolution Operations](#4.3) for further details and child pages.

---

## Fused Mixture of Experts (MoE) Operations

MoE computation fuses expert token sorting, routing, and specialized GEMM kernels for sparse model acceleration:

- Implements sorting and dispatch of tokens to specific experts for parallel processing.  
- Includes MoE-specific grouped GEMM and FlatMM kernels with efficient pipelines tailored to MoE patterns.  
- Combines routing, GEMM, and weighted aggregation steps into fused pipelines for throughput and efficiency.

The MoE fusion strategy minimizes memory overhead and maximizes performance for large, sparse transformer models.

Full documentation is available in [Fused Mixture of Experts (MoE) Operations](#4.4).

---

## Normalization, Reduction and Elementwise Operations

This category includes kernels for:

- Normalization layers: layernorm, rmsnorm, groupnorm.  
- Reduction and activation: softmax, topk, smoothquant.  
- Elementwise arithmetic: unary and binary operations, permute, and transpose transformations.  
- Pooling kernels used in CNNs.  
- Implementations exist in both legacy CK and the newer ck_tile framework for flexibility.

These kernels provide essential primitives for building neural network layers and activation functions efficiently.

See [Normalization, Reduction and Elementwise Operations](#4.5) for comprehensive details.

---

## Contraction and Other Tensor Operations

This group supports generalized tensor operations extending matrix multiplication concepts:

- Multi-dimensional tensor contraction allowing flexible non-matrix shapes and batch dimensions.  
- Batched contraction kernels for operating over batch hierarchies.  
- Image-to-column and tensor rearrangement transformations for conv lowering and layout conversions.  
- CK wrapper layout/tensor APIs facilitate custom data layout interactions and kernel integrations.

These operations enable supporting workloads with complex tensor algebra beyond simple GEMM.

Refer to [Contraction and Other Tensor Operations](#4.6) for full technical documentation.

---

## Diagram: Computational Operations and Corresponding Code Entities

```mermaid
graph TB
    %% Natural Language Entities
    subgraph "Computational Operations"
      GEMM["GEMM (General Matrix Multiplication)"]
      FMHA["FMHA (Fused Multi-Head Attention)"]
      Conv["Grouped Convolution Operations"]
      MoE["Fused Mixture of Experts (MoE) Operations"]
      NormRed["Normalization, Reduction and Elementwise Operations"]
      Contract["Contraction and Other Tensor Operations"]
    end

    %% Code Entities for GEMM family
    subgraph "GEMM Code Entities"
        g_gemm["ck_tile::GemmKernel\nck_tile::BatchedGemmKernel\nck_tile::GroupedGemmKernel\nck_tile::StreamKGemmKernel"]
        g_pipe["GemmPipeline implementations\n(memory, compV3-V6, async)"]
        g_warp["WarpGemmDispatcher\n(kernel/warp/warp_gemm_dispatcher.hpp)"]
        g_block["BlockUniversalGemm\n(kernel/block/...)"]
    end

    %% Code Entities for FMHA family
    subgraph "FMHA Code Entities"
        f_fwd["FmhaFwdKernel (kernel/fmha_fwd_kernel.hpp)"]
        f_fwd_splitkv["FmhaFwdSplitKVKernel"]
        f_fwd_v3["FmhaFwdV3Kernel"]
        f_bwd["FmhaBwdKernel"]
        f_pipeline["FmhaPipeline (qr, qs, qr_async)"]
    end

    %% Code Entities for Convolution
    subgraph "Convolution Code Entities"
        c_fwd["ConvFwdKernel"]
        c_bwd_data["ConvBwdDataKernel"]
        c_bwd_weight["ConvBwdWeightKernel"]
        c_ck_tile["ck_tile GroupedConv kernels and utils"]
    end

    %% Code Entities for MoE
    subgraph "MoE Code Entities"
        m_sort["MoESort module"]
        m_gemm["MoEGemm and FlatMM kernels"]
        m_pipeline["MoEPipeline specialized pipelines"]
    end

    %% Code Entities for Norm/Reductions
    subgraph "Norm/Reduction Code Entities"
        nr_ln["LayerNorm, RMSNorm, GroupNorm kernels"]
        nr_softmax["Softmax, TopK kernels"]
        nr_elementwise["Elementwise and permute/transpose ops"]
        nr_pooling["Pooling kernels"]
    end

    %% Code Entities for Contraction
    subgraph "Contraction Code Entities"
        ct_contract["ContractionKernel"]
        ct_batched["BatchedContractionKernel"]
        ct_img2col["ImageToColumn operators"]
        ct_rearrange["TensorRearrange kernels and APIs"]
    end

    %% Links from natural language to code
    GEMM --> g_gemm
    GEMM --> g_pipe
    g_block --> g_warp

    FMHA --> f_fwd
    FMHA --> f_bwd
    FMHA --> f_fwd_splitkv
    FMHA --> f_fwd_v3
    FMHA --> f_pipeline

    Conv --> c_fwd
    Conv --> c_bwd_data
    Conv --> c_bwd_weight
    Conv --> c_ck_tile

    MoE --> m_sort
    MoE --> m_gemm
    MoE --> m_pipeline

    NormRed --> nr_ln
    NormRed --> nr_softmax
    NormRed --> nr_elementwise
    NormRed --> nr_pooling

    Contract --> ct_contract
    Contract --> ct_batched
    Contract --> ct_img2col
    Contract --> ct_rearrange
```

This diagram links the high-level computational operations to primary code entities, kernel files, and classes in the CK codebase to facilitate developer navigation and understanding.

---

## Summary

- The Composable Kernel library provides a structured collection of GPU kernels optimized for AMD hardware covering major linear algebra and neural network primitives.  
- Fundamental dense matrix multiplication is implemented through flexible, high-performance GEMM kernels with variants for batching, grouping, quantization, and specialized pipelines.  
- FMHA kernels implement modern transformer attention mechanisms with fused computation and quantization support.  
- Grouped convolution kernels address scalable convolutional operations for CNN architectures.  
- Mixture-of-Experts operations blend routing and GEMM for sparse conditional models efficiently fused in specialized kernels.  
- Normalization, reduction, elementwise, and tensor contraction kernels round out the computational capabilities for deep learning workloads.  
- Detailed design, examples, tuning, and kernel instance management are covered in each family's child pages.

Users and developers are encouraged to consult those child pages for technical depth, API usage, and implementation strategies.

---

**Sources:**  
- [example/ck_tile/03_gemm/gemm_utils.hpp:1-165]()  
- [example/ck_tile/03_gemm/run_gemm_example.inc:1-159]()  
- [example/ck_tile/03_gemm/universal_gemm.cpp:1-153]()  
- [include/ck_tile/ops/gemm.hpp:1-101]()  
- [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp:1-180]()  
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp:1-166]()  
- [example/ck_tile/18_flatmm/flatmm_basic.cpp:1-154]()  
- [example/ck_tile/18_flatmm/run_flatmm_example.inc:1-154]()

---

