<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · extra page TurboMind CUDA Kernels · fetched 2026-11-19 -->

# TurboMind CUDA Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/turbomind/builders/ffn.py](lmdeploy/turbomind/builders/ffn.py)
- [lmdeploy/turbomind/linear.py](lmdeploy/turbomind/linear.py)
- [lmdeploy/turbomind/models/interns2_mobius.py](lmdeploy/turbomind/models/interns2_mobius.py)
- [src/turbomind/core/copy.cc](src/turbomind/core/copy.cc)
- [src/turbomind/engine/engine.h](src/turbomind/engine/engine.h)
- [src/turbomind/engine/model_executor.cc](src/turbomind/engine/model_executor.cc)
- [src/turbomind/engine/model_request.cc](src/turbomind/engine/model_request.cc)
- [src/turbomind/kernels/attention/attention_params.h](src/turbomind/kernels/attention/attention_params.h)
- [src/turbomind/kernels/attention/attention_template.h](src/turbomind/kernels/attention/attention_template.h)
- [src/turbomind/kernels/attention/attention_universal.h](src/turbomind/kernels/attention/attention_universal.h)
- [src/turbomind/kernels/attention/cp_utils.cu](src/turbomind/kernels/attention/cp_utils.cu)
- [src/turbomind/kernels/attention/cp_utils.h](src/turbomind/kernels/attention/cp_utils.h)
- [src/turbomind/kernels/attention/decoding.cu](src/turbomind/kernels/attention/decoding.cu)
- [src/turbomind/kernels/attention/decoding_template.h](src/turbomind/kernels/attention/decoding_template.h)
- [src/turbomind/kernels/attention/kernel/decoding_sm75_256.cu](src/turbomind/kernels/attention/kernel/decoding_sm75_256.cu)
- [src/turbomind/kernels/attention/kv_cache_utils_v2.cu](src/turbomind/kernels/attention/kv_cache_utils_v2.cu)
- [src/turbomind/kernels/attention/kv_cache_utils_v2.h](src/turbomind/kernels/attention/kv_cache_utils_v2.h)
- [src/turbomind/kernels/attention/reduce.cu](src/turbomind/kernels/attention/reduce.cu)
- [src/turbomind/kernels/attention/reduce.h](src/turbomind/kernels/attention/reduce.h)
- [src/turbomind/kernels/attention/test_attention.cu](src/turbomind/kernels/attention/test_attention.cu)
- [src/turbomind/kernels/ban_bad_words.cu](src/turbomind/kernels/ban_bad_words.cu)
- [src/turbomind/kernels/gemm/CMakeLists.txt](src/turbomind/kernels/gemm/CMakeLists.txt)
- [src/turbomind/kernels/gemm/arch.h](src/turbomind/kernels/gemm/arch.h)
- [src/turbomind/kernels/gemm/arch/mma_sm70.h](src/turbomind/kernels/gemm/arch/mma_sm70.h)
- [src/turbomind/kernels/gemm/arch/mma_sm80.h](src/turbomind/kernels/gemm/arch/mma_sm80.h)
- [src/turbomind/kernels/gemm/cast.cu](src/turbomind/kernels/gemm/cast.cu)
- [src/turbomind/kernels/gemm/convert_v3.cu](src/turbomind/kernels/gemm/convert_v3.cu)
- [src/turbomind/kernels/gemm/cublas.cu](src/turbomind/kernels/gemm/cublas.cu)
- [src/turbomind/kernels/gemm/gemm.cu](src/turbomind/kernels/gemm/gemm.cu)
- [src/turbomind/kernels/gemm/gemm.h](src/turbomind/kernels/gemm/gemm.h)
- [src/turbomind/kernels/gemm/gemm_universal_sm90_fp8_wa.h](src/turbomind/kernels/gemm/gemm_universal_sm90_fp8_wa.h)
- [src/turbomind/kernels/gemm/gemm_universal_sm90_v3.h](src/turbomind/kernels/gemm/gemm_universal_sm90_v3.h)
- [src/turbomind/kernels/gemm/gemm_universal_sm90_v5.h](src/turbomind/kernels/gemm/gemm_universal_sm90_v5.h)
- [src/turbomind/kernels/gemm/kernel_impl_sm90.h](src/turbomind/kernels/gemm/kernel_impl_sm90.h)
- [src/turbomind/kernels/gemm/kernel_impl_sm90_bf16.h](src/turbomind/kernels/gemm/kernel_impl_sm90_bf16.h)
- [src/turbomind/kernels/gemm/moe_utils_v2.cu](src/turbomind/kernels/gemm/moe_utils_v2.cu)
- [src/turbomind/kernels/gemm/moe_utils_v2.h](src/turbomind/kernels/gemm/moe_utils_v2.h)
- [src/turbomind/kernels/gemm/registry.cu](src/turbomind/kernels/gemm/registry.cu)
- [src/turbomind/kernels/gemm/registry.h](src/turbomind/kernels/gemm/registry.h)
- [src/turbomind/kernels/gemm/scaled_gmma_fp8_sm90.h](src/turbomind/kernels/gemm/scaled_gmma_fp8_sm90.h)
- [src/turbomind/kernels/gemm/scheduler.cuh](src/turbomind/kernels/gemm/scheduler.cuh)
- [src/turbomind/kernels/gemm/test/test_moe_utils.cu](src/turbomind/kernels/gemm/test/test_moe_utils.cu)
- [src/turbomind/kernels/gemm/tuner/params.h](src/turbomind/kernels/gemm/tuner/params.h)
- [src/turbomind/kernels/gemm/types.h](src/turbomind/kernels/gemm/types.h)
- [src/turbomind/kernels/gpt_kernels.cu](src/turbomind/kernels/gpt_kernels.cu)
- [src/turbomind/kernels/quantization.cu](src/turbomind/kernels/quantization.cu)
- [src/turbomind/kernels/quantization.h](src/turbomind/kernels/quantization.h)
- [src/turbomind/kernels/reduce_kernel_utils.cuh](src/turbomind/kernels/reduce_kernel_utils.cuh)
- [src/turbomind/kernels/sampling_kernels.cu](src/turbomind/kernels/sampling_kernels.cu)
- [src/turbomind/kernels/sampling_penalty_kernels.cu](src/turbomind/kernels/sampling_penalty_kernels.cu)
- [src/turbomind/kernels/sampling_topk_kernels.cu](src/turbomind/kernels/sampling_topk_kernels.cu)
- [src/turbomind/kernels/sampling_topk_kernels.h](src/turbomind/kernels/sampling_topk_kernels.h)
- [src/turbomind/kernels/sampling_topp_kernels.cu](src/turbomind/kernels/sampling_topp_kernels.cu)
- [src/turbomind/kernels/sampling_topp_kernels.h](src/turbomind/kernels/sampling_topp_kernels.h)
- [src/turbomind/models/linear_weight.cc](src/turbomind/models/linear_weight.cc)
- [src/turbomind/models/linear_weight.h](src/turbomind/models/linear_weight.h)
- [src/turbomind/models/llama/LlamaLinear.cu](src/turbomind/models/llama/LlamaLinear.cu)
- [src/turbomind/models/llama/LlamaLinear.h](src/turbomind/models/llama/LlamaLinear.h)
- [src/turbomind/models/llama/context.h](src/turbomind/models/llama/context.h)
- [src/turbomind/models/llama/llama_kernels.cu](src/turbomind/models/llama/llama_kernels.cu)
- [src/turbomind/models/llama/llama_kernels.h](src/turbomind/models/llama/llama_kernels.h)
- [src/turbomind/models/llama/llama_params.h](src/turbomind/models/llama/llama_params.h)
- [src/turbomind/models/llama/mla_utils.cu](src/turbomind/models/llama/mla_utils.cu)
- [src/turbomind/models/llama/moe_ffn_layer.cc](src/turbomind/models/llama/moe_ffn_layer.cc)
- [src/turbomind/models/llama/moe_ffn_layer.h](src/turbomind/models/llama/moe_ffn_layer.h)
- [src/turbomind/models/llama/unified_attention_layer.cc](src/turbomind/models/llama/unified_attention_layer.cc)
- [src/turbomind/models/llama/unified_attention_layer.h](src/turbomind/models/llama/unified_attention_layer.h)
- [src/turbomind/models/moe_weight.cc](src/turbomind/models/moe_weight.cc)
- [src/turbomind/models/moe_weight.h](src/turbomind/models/moe_weight.h)
- [src/turbomind/python/linear_bind.cpp](src/turbomind/python/linear_bind.cpp)
- [src/turbomind/turbomind.cc](src/turbomind/turbomind.cc)

</details>



This page provides an in-depth technical overview of the TurboMind CUDA kernels implemented within the LMDeploy codebase under `src/turbomind/kernels`. These kernels form the compute backbone of the TurboMind inference engine, supporting highly optimized large language model (LLM) inference on NVIDIA GPUs. The key kernel categories covered here include:

- **Attention kernels**: Efficient multi-head attention implementations with key-value cache threading optimizations and rotary embeddings.
- **GEMM kernels and tuner**: GPU-accelerated generalized matrix-multiply operations customized for quantized and expert-mixture (MoE) workloads, including support for heterogeneous precision and kernel autotuning.
- **Mixture of Experts (MoE) utilities**: Specialized kernels for token routing, gating, and expert selection required in MoE transformer layers.
- **Sampling and penalty kernels**: Kernels implementing token sampling adjustments such as temperature scaling, repetition penalty, and top-p (nucleus) sampling.
- **Normalization kernels**: RMSNorm and other normalization operations integral to transformer layers.
- **Quantization casts**: Kernels supporting efficient precision casting and data layout transformations for quantized inference.

Through detailed discussions of kernel design, data flow, critical classes/functions, and configuration strategies, this page exposes the core computational layer enabling TurboMind’s strong inferencing performance.

---

## 1. Attention Kernels

The attention kernels implement scaled dot-product multi-head attention optimized for transformer models such as LLaMA. These kernels feature advanced handling of rotary positional embeddings, token caching, and partial result reduction. The core attention implementation is encapsulated in the `UnifiedAttentionLayer` class, which orchestrates CUDA kernel dispatches for both prefill and decode phases.

### 1.1. `UnifiedAttentionLayer`

Defined in `src/turbomind/models/llama/unified_attention_layer.cc/.h`, the `UnifiedAttentionLayer` class serves as the unified interface for all attention-related CUDA operations. It manages buffers for key/value cache blocks, rotary embedding parameters, and intermediate partial accumulators.

- **Key data structures**:
  - `BlockConfig`: Defines kernel configuration parameters such as head dimension, number of heads, block length, quantization bit-width, and whether key/value share data.
  - `AttentionData`: Holds runtime buffers and metadata for key/value caches, token masks, and rotary embedding offsets relevant to decoding or prefill.

- **Lifecycle**:
  - The constructor initializes buffer layouts based on weights and device configurations, sets up CUDA streams and events for auxiliary compute, and prepares rope (rotary embedding) kernel parameters.
  - The `Forward` method is the primary interface which triggers computation for each attention layer given input queries and cached keys/values.
  - Internal template methods such as `core_attention` dispatch the actual CUDA kernels, templated on data types and kernel launch policies.
  - The `qk_norm` method applies normalization to query/key tensors.

- **Integration**:
  - Interacts directly with rotary embedding kernels from `llama_rope.h`.
  - Uses block pointers and tiled cache layout for efficient slicing and access of KV caches.
  - Adapts based on configured quantization policy (`quant_policy_`).

```mermaid
flowchart TB
    subgraph AttentionKernelEntities
        UAL[UnifiedAttentionLayer]
        AD[AttentionData]
        BC[BlockConfig]
        Rope[Rotary Embeddings (rope_param_)]
    end

    UAL --> AD
    UAL --> BC
    UAL --> Rope
```

### 1.2. Attention Kernel Implementation Details

The actual GPU attention computations are implemented in templated kernels and helpers inside `src/turbomind/kernels/attention`. The key abstractions and components include:

- `attention::AttentionUniversal`: A core templated CUDA kernel receiver that generalizes attention computations across different block sizes, vectorization strategies, and compute architectures.

- **Bias and rotary embedding application**: Implemented in device functions like `ApplyBias` for adding Q/K/V biases and rotary embeddings before matrix multiplication.

- **Cache iteration and block-wise process optimizations**: Using thread mapping strategies to improve throughput and thread cooperation over cache slices.

- **Decoding support**: Specializations for decoding phases where KD caches are incrementally updated using efficient CTA-to-thread block mappings (`DecodingCtaMap`).

---

## 2. GEMM Kernels and Tuner

The GEMM kernels compute core matrix multiplications in transformer layers such as linear projections and feedforwards. Given the complexity of LLM workloads and quantization, TurboMind provides a custom GEMM kernel infrastructure optimized across NVIDIA GPU architectures from SM70 to SM90+.

### 2.1. Kernel Families and Architecture Support

- The build system (CMake, see `src/turbomind/kernels/gemm/CMakeLists.txt`) organizes kernel source files targeting different CUDA SM architectures, from SM70 (Volta) through SM90 (H100) with specialized SM90 mixed-precision support.

- Each kernel family optimizes for specific MMA configurations and data types (FP16, BF16, INT4/8).

- The gemm kernel dispatch uses architecture detection to select the optimal kernel variant for the current GPU.

### 2.2. GEMM Kernel API and Kernel Launch

- Defined in `src/turbomind/kernels/gemm/gemm.cu` and related files.

- `gemm2_core` library contains core GEMM kernels, autotuners (for block sizing, tiling), packing/unpacking routines, and utility functions.

- The main interface involves:

  - `Gemm::Arguments` data structure holding pointers and matrix layouts for inputs/outputs.

  - Epilogue functions to apply activation, quantization, or bias after GEMM.

  - Workspace management for temporary buffers.

- GEMM kernels support both dense and sparse scenarios, including MoE expert routing.

### 2.3. cuBLAS Integration

- A `CublasKernel` wrapper is implemented (see `src/turbomind/kernels/gemm/cublas.cu`) to invoke cuBLAS GEMM for standard FP16/BF16 dense cases.

- The wrapper handles stream and workspace management, feasibility checks, and kernel availability based on GPU architecture.

---

## 3. Mixture-of-Experts (MoE) Utilities

MoE models require specialized kernels for token gating, expert routing, and combining expert outputs.

### 3.1. MoE Routing and Scan Kernels

- Implemented primarily in `src/turbomind/kernels/gemm/moe_utils_v2.cu/.h`.

- The token-to-expert routing problem is solved using parallel prefix-scan and hierarchical scan kernels:

  - `MoeScanKernel_v2_classic`: Performs a scan of token assignments per expert and tile.

  - `MoeScanPrefixPhase1Kernel` and `MoeScanPrefixPhase2Kernel`: Hierarchical exclusive scans to aggregate intermediate prefix sums efficiently for many experts.

  - `MoeScanKernel_v2`: Main scan kernel using precomputed expert/tile prefixes for accelerated mapping.

- These kernels compute mappings:

  - `f2n` (flat-to-token): maps flattened token indices.

  - `f2E` (flat-to-expert): maps to expert IDs.

  - `en2f` (expert and token to flat): reverse mapping used during accumulation/combine.

- These utilities enable fine-grained MoE token distribution, scaling, and routing before expert FFN evaluation.

### 3.2. MoE FeedForward Layer

- The `MoeFfnLayer` implementation (see `src/turbomind/models/llama/moe_ffn_layer.cc`) leverages the routing kernels to:

  - Compute gating logits per token.

  - Run token dispatching and routing to local experts.

  - Use shared dense FFN kernels to compute expert outputs.

  - Accumulate and scale routed outputs.

---

## 4. Sampling and Penalty Kernels

Sampling kernels modify the logits output before final token selection to shape output generation behavior.

### 4.1. Temperature Penalty and Scaling

- Kernel `batchApplyTemperaturePenalty_v2` implements scaling of logits by inverse temperature per batch item, efficiently vectorized.

- Invoked in `invokeBatchApplyTemperaturePenalty_v2` wrapper with dynamic vector size dispatch for memory alignment.

### 4.2. Repetition Penalty Kernel

- Kernel `RepetitionPenaltyKernel` applies penalties to logits corresponding to tokens already generated, discouraging repetition bias.

- Uses shared memory bitmasks for token occurrence tracking and atomic operations for safety.

### 4.3. Additional Sampling Kernels

- Top-p sampling (nucleus sampling) and top-k filtering kernels reside in files like `sampling_topp_kernels.cu` and `sampling_topk_kernels.cu`.

---

## 5. Normalization Kernels

Normalization layers such as RMSNorm are implemented as CUDA kernels in `src/turbomind/kernels/norm/rms_norm.h/.cu` used in attention and feedforward layers.

- Kernels leverage warp reduction primitives for efficient mean and variance calculation.

- Support for fused bias-add and normalization to reduce memory IO.

---

## 6. Quantization Casts and Layout Transforms

Given TurboMind supports quantized inference (INT4/8, FP8 variants), the kernels include:

- Casting kernels to efficiently convert between data formats, implemented in `src/turbomind/kernels/quantization.cu`.

- Layout transformations for packing/unpacking weights and activations adapted to the CUDA kernel backend.

- These cast kernels are critical for supporting the quant_policy mechanism visible in attention and GEMM layers.

---

## 7. Data Flow and Execution Summary

The typical data flow through TurboMind CUDA kernels in a forward pass involves:

1. Input tokens are embedded and passed to the attention layer.

2. `UnifiedAttentionLayer` uses attention kernels to compute multi-head attention, applying rotary embeddings and utilizing block-wise KV cache layouts.

3. GEMM kernels perform dense and expert FFN linear projections with quantized precision as configured.

4. MoE utilities compute expert routing and gating, dispatching tokens to appropriate expert FFNs.

5. Sampling kernels transform output logits for controlled generation, including temperature scaling and repetition penalty.

6. Normalization kernels finalize activations to maintain model stability.

Each stage relies on finely tuned GPU kernels using shared memory, thread cooperation, and architecture-targeted code to maximize throughput.

```mermaid
flowchart LR
    subgraph TurboMind_CUDA_Kernels
        Attention["Attention Kernels\n(src/turbomind/models/llama/unified_attention_layer)"]
        GEMM["GEMM Kernels\n(src/turbomind/kernels/gemm/)"]
        MoEUtils["MoE Utilities\n(src/turbomind/kernels/gemm/moe_utils_v2.cu)"]
        Sampling["Sampling/Penalty Kernels\n(src/turbomind/kernels/sampling_penalty_kernels.cu)"]
        Norm["Normalization Kernels\n(src/turbomind/kernels/norm/rms_norm.cu)"]
        Quant["Quantization Casts\n(src/turbomind/kernels/quantization.cu)"]
    end

    InputTokens --> Attention
    Attention --> GEMM
    GEMM --> MoEUtils
    MoEUtils --> GEMM
    GEMM --> Sampling
    Sampling --> Norm
    Norm --> OutputLogits
    Quant --> Attention
    Quant --> GEMM
    Quant --> MoEUtils
```

---

## 8. Key Classes and Functions with Source References

| Kernel Category      | Key Components / Classes               | Description                                   | Source Location or Filename                 |
|---------------------|--------------------------------------|-----------------------------------------------|---------------------------------------------|
| Attention           | `UnifiedAttentionLayer`               | Manages attention kernel dispatch and buffers | `src/turbomind/models/llama/unified_attention_layer.cc` (1-190) and `.h` (42-115) |
|                     | `attention::AttentionUniversal`       | Templated core attention kernel implementation | `src/turbomind/kernels/attention/attention_universal.h` (3-199)       |
| GEMM                | GEMM kernels, autotuner, scheduler    | Matrix multiplication kernels and tuning tools | `src/turbomind/kernels/gemm/*.cu` and `CMakeLists.txt` (3-178)         |
|                     | `CublasKernel`                        | cuBLAS GEMM wrapper for FP16/BF16             | `src/turbomind/kernels/gemm/cublas.cu` (22-184)                       |
| MoE Utilities       | MoeScan kernels (e.g. `MoeScanKernel_v2`) | Token routing and prefix scan logic for MoE    | `src/turbomind/kernels/gemm/moe_utils_v2.cu` (24-182)                 |
|                     | `MoeFfnLayerImpl`                     | MoE feed-forward layer implementation          | `src/turbomind/models/llama/moe_ffn_layer.cc` (32-184)                |
| Sampling and Penalty| Temperature penalty kernel (`batchApplyTemperaturePenalty_v2`) | Logits modification for temperature scaling    | `src/turbomind/kernels/sampling_penalty_kernels.cu` (27-182)          |
|                     | Repetition penalty kernel             | Applies repetition discouragement               | `src/turbomind/kernels/sampling_penalty_kernels.cu` (135-170)         |
| Normalization       | RMSNorm kernel                       | Normalizes inputs in attention and FFN         | `src/turbomind/kernels/norm/rms_norm.cu`, `rms_norm.h`                |
| Quantization        | Quantization casting kernels          | Data type casts for quantized inference         | `src/turbomind/kernels/quantization.cu`                              |

---

## 9. Summary

The TurboMind CUDA kernel library is a highly specialized and finely optimized computational infrastructure designed to accelerate Transformer-based LLM inference. It provides:

- **Unified and configurable attention computations** supporting rotary embeddings and tiled key-value caching.

- **State-of-the-art GEMM kernels** tuned for mixed precision and quantization formats, capable of handling dense and MoE transformer FFNs.

- **Advanced MoE token routing kernels** utilizing hierarchical prefix scans for scalable expert selection.

- **Flexible sampling kernels** that modify logits dynamically during generation for controlled decoding behaviors.

- **Normalization and quantization kernels** seamlessly integrated in the pipeline for efficiency.

This kernel stack is integral to TurboMind’s ability to execute large-scale LLMs efficiently across various NVIDIA GPU architectures with quantization and expert model support.

---

# Diagrams Associating Natural Language Concepts to Code Entities

```mermaid
graph TD
    Attention[("Attention Layer")]
    UAL["UnifiedAttentionLayer (src/turbomind/models/llama/unified_attention_layer.cc)"]
    AttendanceKernel["attention::AttentionUniversal\n(src/turbomind/kernels/attention/attention_universal.h)"]
    Rope["Rotary Embeddings\n(rope kernel param)"]

    Attention --> |"Implemented by"| UAL
    UAL --> |"Dispatches"| AttendanceKernel
    UAL --> |"Uses"| Rope
```

```mermaid
graph TD
    GEMM["GEMM Operations"]
    Kernels["GEMM Kernels\n(src/turbomind/kernels/gemm/)"]
    Tuner["GEMM Tuner & Scheduler"]
    cuBLAS["cuBLAS Wrapper (CublasKernel)\n(src/turbomind/kernels/gemm/cublas.cu)"]

    GEMM --> |"Implemented by"| Kernels
    Kernels --> |"Includes"| Tuner
    Kernels --> |"Falls back to"| cuBLAS
```

---

## Sources

- `src/turbomind/models/llama/unified_attention_layer.cc` (1-190)  
- `src/turbomind/models/llama/unified_attention_layer.h` (42-115)  
- `src/turbomind/kernels/attention/attention_universal.h` (3-199)  
- `src/turbomind/kernels/gemm/moe_utils_v2.cu` (1-182)  
- `src/turbomind/models/llama/moe_ffn_layer.cc` (1-184)  
- `src/turbomind/kernels/gemm/cublas.cu` (22-184)  
- `src/turbomind/kernels/gemm/CMakeLists.txt` (3-178)  
- `src/turbomind/kernels/sampling_penalty_kernels.cu` (27-182)  
- `src/turbomind/kernels/norm/rms_norm.h`/`.cu` (referenced)  
- `src/turbomind/kernels/quantization.cu` (referenced)

---

