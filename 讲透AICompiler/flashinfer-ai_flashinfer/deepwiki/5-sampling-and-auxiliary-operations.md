<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 5 Sampling and Auxiliary Operations · fetched 2026-11-17 -->

# Sampling and Auxiliary Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_cute_dsl_add_rmsnorm_fp4quant.py](benchmarks/bench_cute_dsl_add_rmsnorm_fp4quant.py)
- [benchmarks/bench_cute_dsl_rmsnorm_fp4quant.py](benchmarks/bench_cute_dsl_rmsnorm_fp4quant.py)
- [benchmarks/routines/norm.py](benchmarks/routines/norm.py)
- [csrc/batch_decode.cu](csrc/batch_decode.cu)
- [csrc/batch_decode_mla_plan.cu](csrc/batch_decode_mla_plan.cu)
- [csrc/batch_decode_mla_run.cu](csrc/batch_decode_mla_run.cu)
- [csrc/batch_mla_plan.cu](csrc/batch_mla_plan.cu)
- [csrc/cake_blackwell_softmax.cu](csrc/cake_blackwell_softmax.cu)
- [csrc/cake_blackwell_softmax_bootstrap.cu](csrc/cake_blackwell_softmax_bootstrap.cu)
- [csrc/cake_blackwell_softmax_cached_cluster.cu](csrc/cake_blackwell_softmax_cached_cluster.cu)
- [csrc/cake_blackwell_softmax_cached_cluster_persistent.cu](csrc/cake_blackwell_softmax_cached_cluster_persistent.cu)
- [csrc/cake_blackwell_softmax_rowwise.cu](csrc/cake_blackwell_softmax_rowwise.cu)
- [csrc/cake_blackwell_softmax_warp.cu](csrc/cake_blackwell_softmax_warp.cu)
- [csrc/flashinfer_norm_binding.cu](csrc/flashinfer_norm_binding.cu)
- [csrc/flashinfer_sampling_binding.cu](csrc/flashinfer_sampling_binding.cu)
- [csrc/norm.cu](csrc/norm.cu)
- [csrc/renorm.cu](csrc/renorm.cu)
- [csrc/sampling.cu](csrc/sampling.cu)
- [csrc/tvm_ffi_utils.h](csrc/tvm_ffi_utils.h)
- [flashinfer/cute_dsl/__init__.py](flashinfer/cute_dsl/__init__.py)
- [flashinfer/cute_dsl/add_rmsnorm_fp4quant.py](flashinfer/cute_dsl/add_rmsnorm_fp4quant.py)
- [flashinfer/cute_dsl/attention/compat.py](flashinfer/cute_dsl/attention/compat.py)
- [flashinfer/cute_dsl/rmsnorm_fp4quant.py](flashinfer/cute_dsl/rmsnorm_fp4quant.py)
- [flashinfer/gemm/kernels/__init__.py](flashinfer/gemm/kernels/__init__.py)
- [flashinfer/jit/cake_blackwell_softmax.py](flashinfer/jit/cake_blackwell_softmax.py)
- [flashinfer/norm/__init__.py](flashinfer/norm/__init__.py)
- [flashinfer/norm/kernels/__init__.py](flashinfer/norm/kernels/__init__.py)
- [flashinfer/norm/kernels/fused_add_rmsnorm.py](flashinfer/norm/kernels/fused_add_rmsnorm.py)
- [flashinfer/norm/kernels/layernorm.py](flashinfer/norm/kernels/layernorm.py)
- [flashinfer/norm/kernels/rmsnorm.py](flashinfer/norm/kernels/rmsnorm.py)
- [flashinfer/norm/utils.py](flashinfer/norm/utils.py)
- [flashinfer/sampling.py](flashinfer/sampling.py)
- [flashinfer/trace/template.py](flashinfer/trace/template.py)
- [flashinfer/trace/templates/norm.py](flashinfer/trace/templates/norm.py)
- [include/flashinfer/air_top_p.cuh](include/flashinfer/air_top_p.cuh)
- [include/flashinfer/cake_blackwell_softmax.cuh](include/flashinfer/cake_blackwell_softmax.cuh)
- [include/flashinfer/cake_blackwell_softmax_pdl.cuh](include/flashinfer/cake_blackwell_softmax_pdl.cuh)
- [include/flashinfer/norm.cuh](include/flashinfer/norm.cuh)
- [include/flashinfer/sampling.cuh](include/flashinfer/sampling.cuh)
- [tests/norm/test_add_rmsnorm_fp4_quant_cute_dsl.py](tests/norm/test_add_rmsnorm_fp4_quant_cute_dsl.py)
- [tests/norm/test_fp4quant_norm_output_buffers.py](tests/norm/test_fp4quant_norm_output_buffers.py)
- [tests/norm/test_rmsnorm_fp4_quant_cute_dsl.py](tests/norm/test_rmsnorm_fp4_quant_cute_dsl.py)
- [tests/utils/test_logits_processor.py](tests/utils/test_logits_processor.py)
- [tests/utils/test_norm.py](tests/utils/test_norm.py)
- [tests/utils/test_sampling.py](tests/utils/test_sampling.py)

</details>



## Purpose and Scope

This page presents a high-level overview of FlashInfer's sampling infrastructure and associated auxiliary operations critical to large language model inference. Sampling transforms raw logits predicted by the model into discrete token selections via stochastic or deterministic strategies such as Top-K, Top-P (nucleus), Min-P, and speculative decoding. These sampling kernels are GPU-optimized for high throughput and numerical stability [include/flashinfer/sampling.cuh:51-70](), [tests/utils/test_sampling.py:107-133]().

Supporting these are auxiliary operations encompassing position encoding (RoPE), normalization (RMSNorm, LayerNorm), activation functions, fused quantization paths, and specialized kernels for linear-attention and state-space models (e.g., Gated Delta Rule, Mamba/SSM) [include/flashinfer/norm.cuh:64-143](), [flashinfer/cute_dsl/add_rmsnorm_fp4quant.py:185-210](). These primitives provide essential transformations and fused operations to accelerate inference pipelines end-to-end.

For comprehensive technical details on each specific topic, please refer to the dedicated child pages:

- [Sampling Operations](#5.1) — Sampling algorithms, radix select, Blackwell cached-cluster softmax, logits pipeline abstractions [flashinfer/sampling.py:25-50]()
- [RoPE, Normalization and Activations](#5.2) — Position encoding, normalization, fused add-RMSNorm+FP4 quantization CuTe DSL kernels [flashinfer/cute_dsl/add_rmsnorm_fp4quant.py:185-210](), [csrc/norm.cu:24-80]()
- [Gated Delta Rule and Mamba/SSM](#5.3) — Linear attention decode/prefill and state update kernels
- [Diffusion and Model-Specific Ops](#5.4) — Diffusion kernels, routing GEMM, and model-specific optimizations
- [Batch-Invariant Operations](#5.5) — Deterministic, batch-size-independent kernel variants under `flashinfer/batch_invariant`

Sources: `include/flashinfer/sampling.cuh:1-43`, `flashinfer/sampling.py:1-45`, `flashinfer/norm/__init__.py:1-25`, `csrc/norm.cu:1-20`

---

## System Architecture

Sampling and auxiliary components serve as the critical layer bridging raw model predictions (logits) to actionable token outputs, and provide complementary mathematical transformations required by transformer architectures. The following diagram contextualizes key system entities both in "Natural Language Space" — the domain of tokens, probabilities, and logits — and their implementation artifacts in "Code Entity Space" — CUDA kernels, tensor views, and internal APIs.

### Token Generation Pipeline

```mermaid
graph TB
    subgraph "LogitsProcessingNaturalLanguageSpace"
        L_IN["Raw Logits [B, V]"]
        TEMP_SC["Temperature Scaling"]
        SOFTMAX_NL["Softmax Probability Distribution"]
        STRAT["Sampling Strategy (Top-K, Top-P, Min-P)"]
        TOKEN_OUT["Selected Token ID"]
    end

    subgraph "CodeEntitySpace"
        LOGITS_T["logits: TensorView"]
        OSM["sampling::OnlineSoftmax (sampling.cuh)"]
        SFP["sampling::SamplingFromProb (sampling.cu)"]
        RTK["sampling::top_k_renorm_probs (renorm.cu)"]
        ATP["sampling::air_top_p::AirTopPRenormProb (air_top_p.cuh)"]
        SAMP_T["output: TensorView (IdType)"]
    end

    L_IN --> LOGITS_T
    TEMP_SC --> OSM
    LOGITS_T --> OSM
    OSM --> SOFTMAX_NL
    SOFTMAX_NL --> RTK
    SOFTMAX_NL --> ATP
    RTK --> SFP
    ATP --> SFP
    SFP --> SAMP_T
    SAMP_T --> TOKEN_OUT
```

Sources: `include/flashinfer/sampling.cuh:159-175`, `csrc/sampling.cu:47-102`, `csrc/flashinfer_sampling_binding.cu:81-102`

---

## Logits Processing and Softmax

A robust and numerically stable softmax operation is fundamental to sampling. FlashInfer implements `sampling::OnlineSoftmax`, a CUDA kernel transforming raw logits into normalized probability distributions with careful handling of floating point edge cases including subnormal numbers via inline PTX instructions (`ieee_mul`, `ieee_add`, `ieee_div`) [include/flashinfer/sampling.cuh:51-70](). 

For advanced hardware architectures such as Blackwell (SM100/SM103/SM107), specialized cached-cluster softmax routes (`csrc/cake_blackwell_softmax.cu`) optimize multi-CTA execution paths, persistent dispatch, and parallel reduction [csrc/cake_blackwell_softmax.cu:32-133](), [csrc/cake_blackwell_softmax_cached_cluster.cu:25-75]().

For details, see [Sampling Operations](#5.1).

Sources: `include/flashinfer/sampling.cuh:51-70`, `csrc/cake_blackwell_softmax.cu:32-133`, `csrc/cake_blackwell_softmax_cached_cluster.cu:25-75`

---

## Sampling Strategies and Kernels

FlashInfer supports an extensive set of sampling algorithms optimized for large vocabulary sizes and parallel execution on GPUs, ranging from basic probability sampling to Top-K, Top-P, Min-P, joint filtering, and speculative chain sampling [tests/utils/test_sampling.py:135-178](). Radix select mechanisms (`air_top_p.cuh`) provide deterministic sorting for large vocabulary spaces.

For details, see [Sampling Operations](#5.1).

Sources: `include/flashinfer/sampling.cuh:146-180`, `flashinfer/sampling.py:56-83`, `tests/utils/test_sampling.py:135-178`

---

## RoPE, Normalization and Activations

Beyond sampling, auxiliary operations provide crucial tensor transformations within transformer blocks:
- **Rotary Position Embeddings (RoPE)**: Fused position encoding applied directly during attention or KV-cache updates.
- **RMSNorm and LayerNorm**: Warp-level reductions and CTA-parallelized normalization kernels supporting FP32, FP16, and BF16 data types [include/flashinfer/norm.cuh:64-143](), [csrc/norm.cu:24-80]().
- **Fused Add + RMSNorm + FP4 Quantization**: High-performance CuTe DSL kernels that combine residual addition, RMS normalization, and NVFP4/MXFP4 quantization in a single pass [flashinfer/cute_dsl/add_rmsnorm_fp4quant.py:185-210](), [flashinfer/cute_dsl/rmsnorm_fp4quant.py:78-140]().
- **Fused Activations**: Combined operations such as RMSNorm-SiLU gating for modern LLM architectures [flashinfer/norm/__init__.py:87-105]().

For details, see [RoPE, Normalization and Activations](#5.2).

Sources: `include/flashinfer/norm.cuh:64-143`, `csrc/norm.cu:24-80`, `flashinfer/cute_dsl/add_rmsnorm_fp4quant.py:185-210`, `flashinfer/cute_dsl/rmsnorm_fp4quant.py:78-140`, `flashinfer/norm/__init__.py:87-105`

---

## Linear Attention, SSM, and Specialized Models

FlashInfer integrates highly specialized kernels for recurrent and state-space architectures:
- **Gated Delta Rule (GDN)**: Optimized decode and prefill kernels for linear attention variants supporting context-parallel and CAKE backends.
- **Mamba / SSM**: Selective state update (SSM) kernels, checkpointing support, and causal `conv1d` primitives.
- **Diffusion & Model-Specific Ops**: Diffusion model normalization and attention primitives (`diffusion_ops`), routing GEMM kernels for DeepSeek-V3 (`dsv3_ops`), and other architecture-specific optimizations [csrc/norm.cu:17-19]().

For details, see [Gated Delta Rule and Mamba/SSM](#5.3) and [Diffusion and Model-Specific Ops](#5.4).

Sources: `csrc/norm.cu:17-19`, `benchmarks/routines/norm.py:61-86`

---

## Batch-Invariant Operations

To support deterministic execution independent of batch size and padding layouts, FlashInfer provides dedicated module variants under the `flashinfer/batch_invariant` subpackage. These guarantee bit-exact parity across varying batch dimensions for attention, GEMM, MoE, quantization, and sampling.

For details, see [Batch-Invariant Operations](#5.5).

Sources: `flashinfer/sampling.py:1-45`, `flashinfer/norm/__init__.py:1-25`

---

## Subsystem Map

The dependencies and relationships between code modules related to sampling and auxiliary operations are illustrated below, mapping conceptual operations to underlying CUDA kernels and dispatcher files.

### Normalization and Sampling Subsystem Mapping

```mermaid
graph LR
    subgraph "ConceptualOperations"
        NORM_OP["RMSNorm / LayerNorm"]
        QUANT_OP["FP4 / FP8 Quantization"]
        SAMP_OP["Top-K / Top-P Sampling"]
    end

    subgraph "CodeEntitySpace"
        N_CUH["include/flashinfer/norm.cuh"]
        N_CU["csrc/norm.cu"]
        DSL_ADD["flashinfer/cute_dsl/add_rmsnorm_fp4quant.py"]
        S_CUH["include/flashinfer/sampling.cuh"]
        S_PY["flashinfer/sampling.py"]
    end

    NORM_OP --> N_CUH
    N_CUH --> N_CU
    QUANT_OP --> DSL_ADD
    SAMP_OP --> S_CUH
    S_CUH --> S_PY
```

Sources: `include/flashinfer/sampling.cuh:45-100`, `csrc/sampling.cu:1-50`, `include/flashinfer/norm.cuh:30-35`, `flashinfer/norm/__init__.py:12-42`, `flashinfer/cute_dsl/add_rmsnorm_fp4quant.py:185-210`

---

## Related Child Pages for Details

- **[Sampling Operations](#5.1)** — Detail sampling algorithms (Top-K, Top-P, Min-P), softmax (including Blackwell cached-cluster routes), radix select (AIR Top-P), speculative chain sampling, topk/topk_varlen kernels, CAKE sampling kernels, and the LogitsPipe abstraction.
- **[RoPE, Normalization and Activations](#5.2)** — Document RoPE, RMSNorm, LayerNorm, fused add-RMSNorm+FP4 quant CuTe DSL kernels, fused rmsnorm-silu, and activation kernels.
- **[Gated Delta Rule and Mamba/SSM](#5.3)** — Document Gated Delta Rule (GDN) decode and prefill kernels, GDN context-parallel and CAKE GDN backends, GDP, Mamba selective state update, checkpointing SSU, causal conv1d, and SSD combined kernels.
- **[Diffusion and Model-Specific Ops](#5.4)** — Document diffusion_ops (MiniMax H3 pre-attention, FC1-SwiGLU, MLP, out-proj kernels, NVFP4/quant varlen attention), dsv3_ops, mega_mhc, dense/paged MQA, and other model-specific optimization kernels.
- **[Batch-Invariant Operations](#5.5)** — Document the `flashinfer/batch_invariant` and per-module batch_invariant subpackages (attention, gemm, fused_moe, quantization, sampling) that provide deterministic, batch-size-independent kernel variants.

---

