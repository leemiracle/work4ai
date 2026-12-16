<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 10 Model Execution Layers · fetched 2026-11-22 -->

# Model Execution Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/developer_guide/layer_boundary.mdx](docs/docs/developer_guide/layer_boundary.mdx)
- [python/sglang/srt/layers/flashinfer_mnnvl_cutedsl.py](python/sglang/srt/layers/flashinfer_mnnvl_cutedsl.py)
- [python/sglang/srt/layers/layer_boundary/__init__.py](python/sglang/srt/layers/layer_boundary/__init__.py)
- [python/sglang/srt/layers/layer_boundary/adapters/attention.py](python/sglang/srt/layers/layer_boundary/adapters/attention.py)
- [python/sglang/srt/layers/layer_boundary/boundary.py](python/sglang/srt/layers/layer_boundary/boundary.py)
- [python/sglang/srt/layers/layer_boundary/construction.py](python/sglang/srt/layers/layer_boundary/construction.py)
- [python/sglang/srt/layers/layer_boundary/contracts.py](python/sglang/srt/layers/layer_boundary/contracts.py)
- [python/sglang/srt/layers/layer_boundary/exit.py](python/sglang/srt/layers/layer_boundary/exit.py)
- [python/sglang/srt/layers/layer_boundary/factories.py](python/sglang/srt/layers/layer_boundary/factories.py)
- [python/sglang/srt/layers/layer_boundary/fusions/cutedsl.py](python/sglang/srt/layers/layer_boundary/fusions/cutedsl.py)
- [python/sglang/srt/layers/layer_boundary/layout.py](python/sglang/srt/layers/layer_boundary/layout.py)
- [python/sglang/srt/layers/layer_boundary/ops.py](python/sglang/srt/layers/layer_boundary/ops.py)
- [python/sglang/srt/layers/layer_boundary/output.py](python/sglang/srt/layers/layer_boundary/output.py)
- [python/sglang/srt/layers/layer_boundary/prepare.py](python/sglang/srt/layers/layer_boundary/prepare.py)
- [python/sglang/srt/layers/layer_boundary/residual/__init__.py](python/sglang/srt/layers/layer_boundary/residual/__init__.py)
- [python/sglang/srt/layers/layer_boundary/residual/attn_bank.py](python/sglang/srt/layers/layer_boundary/residual/attn_bank.py)
- [python/sglang/srt/layers/layer_boundary/residual/batch.py](python/sglang/srt/layers/layer_boundary/residual/batch.py)
- [python/sglang/srt/layers/layer_boundary/residual/gated.py](python/sglang/srt/layers/layer_boundary/residual/gated.py)
- [python/sglang/srt/layers/layer_boundary/residual/ihc.py](python/sglang/srt/layers/layer_boundary/residual/ihc.py)
- [python/sglang/srt/layers/layer_boundary/residual/mhc.py](python/sglang/srt/layers/layer_boundary/residual/mhc.py)
- [python/sglang/srt/layers/layer_boundary/residual/post_norm.py](python/sglang/srt/layers/layer_boundary/residual/post_norm.py)
- [python/sglang/srt/layers/layer_boundary/residual/stream.py](python/sglang/srt/layers/layer_boundary/residual/stream.py)
- [python/sglang/srt/layers/layer_boundary/stage.py](python/sglang/srt/layers/layer_boundary/stage.py)
- [python/sglang/test/boundary_fixtures.py](python/sglang/test/boundary_fixtures.py)
- [test/registered/unit/layer_boundary/test_append_stages.py](test/registered/unit/layer_boundary/test_append_stages.py)
- [test/registered/unit/layer_boundary/test_attn_bank_residual_ops.py](test/registered/unit/layer_boundary/test_attn_bank_residual_ops.py)
- [test/registered/unit/layer_boundary/test_aux_capture_deferred_allreduce.py](test/registered/unit/layer_boundary/test_aux_capture_deferred_allreduce.py)
- [test/registered/unit/layer_boundary/test_aux_hidden_states.py](test/registered/unit/layer_boundary/test_aux_hidden_states.py)
- [test/registered/unit/layer_boundary/test_boundary_output_contracts.py](test/registered/unit/layer_boundary/test_boundary_output_contracts.py)
- [test/registered/unit/layer_boundary/test_boundary_output_policy.py](test/registered/unit/layer_boundary/test_boundary_output_policy.py)
- [test/registered/unit/layer_boundary/test_cutedsl_ar_fusion.py](test/registered/unit/layer_boundary/test_cutedsl_ar_fusion.py)
- [test/registered/unit/layer_boundary/test_declared_attention_cp.py](test/registered/unit/layer_boundary/test_declared_attention_cp.py)
- [test/registered/unit/layer_boundary/test_declared_decoder_boundary.py](test/registered/unit/layer_boundary/test_declared_decoder_boundary.py)
- [test/registered/unit/layer_boundary/test_independent_stage_construction.py](test/registered/unit/layer_boundary/test_independent_stage_construction.py)
- [test/registered/unit/layer_boundary/test_kimi_k3_stage_kernels.py](test/registered/unit/layer_boundary/test_kimi_k3_stage_kernels.py)
- [test/registered/unit/layer_boundary/test_nemotron_h_stages.py](test/registered/unit/layer_boundary/test_nemotron_h_stages.py)
- [test/registered/unit/layer_boundary/test_residual_stream.py](test/registered/unit/layer_boundary/test_residual_stream.py)

</details>



## Purpose and scope

This page gives a high-level map of SGLang’s model execution layers: reusable model-building components, hardware-specific implementations, distributed layer operations, and the layer boundary transition framework [python/sglang/srt/layers/layer_boundary/factories.py:1-60](). It introduces how these concerns connect and points to the child pages for implementation details. For model-family examples, the codebase includes architectures like LLaMA, Qwen2, and Gemma 3 text and multimodal models [python/sglang/srt/models/llama.py:82-182](), [python/sglang/srt/models/qwen2.py:79-178](), [python/sglang/srt/models/gemma3_mm.py:108-188]().

Sources: [python/sglang/srt/layers/layer_boundary/factories.py:1-60](), [python/sglang/srt/models/llama.py:82-182](), [python/sglang/srt/models/qwen2.py:79-178](), [python/sglang/srt/models/gemma3_mm.py:108-188]()

## Overview

Model implementations assemble layer-level operations such as attention, normalization, and linear projections. For example, `LlamaAttention` and `LlamaMLP` use `QKVParallelLinear`, `MergedColumnParallelLinear`, and `RowParallelLinear` [python/sglang/srt/models/llama.py:82-112](). These examples show how model code composes reusable layer APIs rather than implementing every operation inside a model class.

Layer implementations also connect model semantics to platform, distributed execution, and stage transitions managed by `sglang.srt.layers.layer_boundary` [python/sglang/srt/layers/layernorm.py:40-65](), [python/sglang/srt/layers/layer_boundary/construction.py:70-118](). Backend files like `xpu_backend.py` provide hardware-specific attention implementations [python/sglang/srt/layers/attention/xpu_backend.py:149-160]().

| Concern | Representative code entity | Where to look |
|---|---|---|
| Attention execution | `XPUAttentionBackend`, `FlashAttentionBackend` | [python/sglang/srt/layers/attention/xpu_backend.py:149-160]() |
| Normalization | `RMSNorm`, fused normalization operators | [python/sglang/srt/layers/layernorm.py:14-35]() |
| Parallel projections | `QKVParallelLinear`, `RowParallelLinear` | [python/sglang/srt/models/llama.py:95-112]() |
| Stage boundaries | `StagePlan`, `StageBoundary` | [python/sglang/srt/layers/layer_boundary/construction.py:70-118]() |

Sources: [python/sglang/srt/layers/layernorm.py:14-65](), [python/sglang/srt/layers/attention/xpu_backend.py:149-160](), [python/sglang/srt/models/llama.py:82-112](), [python/sglang/srt/layers/layer_boundary/construction.py:70-118]()

## Layer composition and execution path

The diagram connects familiar model-layer concepts to symbols that can be searched in the repository. It illustrates how `LlamaAttention` and `LlamaMLP` use standard parallel linear layers and activation functions alongside stage planning [python/sglang/srt/models/llama.py:82-112](), [python/sglang/srt/layers/layer_boundary/construction.py:93-138]().

### Diagram: Model-layer concepts mapped to LLaMA code entities

```mermaid
graph LR
    AttentionConcept["Attention operation"] --> LlamaAttention["LlamaAttention"]
    LlamaAttention --> QKVParallelLinear["QKVParallelLinear"]
    LlamaAttention --> RowParallelLinear["RowParallelLinear"]
    LlamaAttention --> RadixAttention["RadixAttention"]
    MLPConcept["Feed-forward operation"] --> LlamaMLP["LlamaMLP"]
    LlamaMLP --> MergedColumnParallelLinear["MergedColumnParallelLinear"]
    LlamaMLP --> SiluAndMul["SiluAndMul"]
    LlamaMLP --> RowParallelLinear
    LlamaAttention --> StagePlan["StagePlan"]
    StagePlan --> ConstructionFile["python/sglang/srt/layers/layer_boundary/construction.py"]
    LlamaAttention --> LlamaFile["python/sglang/srt/models/llama.py"]
```

Sources: [python/sglang/srt/models/llama.py:82-112](), [python/sglang/srt/layers/layer_boundary/construction.py:93-138]()

## Platform abstraction and distributed operations

Layer modules select or import implementations according to available platform support. In `layernorm.py`, platform checks include CUDA, HIP, NPU, CPU, XPU, MLU, and MUSA; optional paths include FlashInfer, AITER, sgl_kernel, and JIT-compiled norms [python/sglang/srt/layers/layernorm.py:37-65](). Attention backends like `XPUAttentionBackend` handle platform-specific metadata and execution strategies [python/sglang/srt/layers/attention/xpu_backend.py:149-160](). Additionally, layer boundary factories and contracts coordinate reduction strategies (`_resolve_ffn`) and multi-stage parallel topologies [python/sglang/srt/layers/layer_boundary/factories.py:132-184](), [python/sglang/srt/layers/layer_boundary/contracts.py:29-54]().

### Diagram: Hardware and distributed concepts mapped to code entities

```mermaid
graph LR
    HardwareSelection["Hardware-specific implementation"] --> LayernormFlags["is_cuda / is_hip / is_npu / is_xpu"]
    LayernormFlags --> LayernormProviders["FlashInfer / sgl_kernel / JITNorm"]
    LayernormProviders --> LayernormFile["python/sglang/srt/layers/layernorm.py"]
    XPUAttention["Intel XPU attention"] --> XPUAttnBackend["XPUAttentionBackend"]
    XPUAttnBackend --> AttentionBackend["AttentionBackend"]
    XPUAttnBackend --> XPUBackendFile["python/sglang/srt/layers/attention/xpu_backend.py"]
    BoundaryReduction["Boundary reduction strategy"] --> ResolveFFN["_resolve_ffn"]
    ResolveFFN --> FactoriesFile["python/sglang/srt/layers/layer_boundary/factories.py"]
```

Sources: [python/sglang/srt/layers/layernorm.py:37-65](), [python/sglang/srt/layers/attention/xpu_backend.py:149-160](), [python/sglang/srt/layers/layer_boundary/factories.py:132-184]()

## Sub-topics and child pages

The child pages cover individual layer families and their implementation details. This parent page describes how those topics fit together; it does not specify backend-selection rules or kernel-level behavior.

### 10.1 Multi-Platform Layer Abstraction

Covers platform detection, hardware dispatch, the NPU/XPU/MLX `hardware_backend` packages, and the custom-op framework. The normalization implementation illustrates platform checks and conditional imports [python/sglang/srt/layers/layernorm.py:37-65](). For details, see [Multi-Platform Layer Abstraction](#10.1).

Sources: [python/sglang/srt/layers/layernorm.py:37-65]()

### 10.2 Attention Mechanisms and Backends

Covers MHA, MLA, GQA, attention backends, the registry, and backend selection. Concrete backends include `XPUAttentionBackend`, `FlashAttentionBackend`, `TritonAttnBackend`, `FlashInferAttnBackend`, and others [python/sglang/srt/layers/attention/xpu_backend.py:149-160](). For details, see [Attention Mechanisms and Backends](#10.2).

Sources: [python/sglang/srt/layers/attention/xpu_backend.py:149-160]()

### 10.3 Positional Embeddings

Covers RoPE, YaRN, MRoPE, and other positional embedding implementations. Model definitions import `get_rope` and rotary embedding functions [python/sglang/srt/models/llama.py:55-55](); implementation details belong in the child page. For details, see [Positional Embeddings](#10.3).

Sources: [python/sglang/srt/models/llama.py:55-55]()

### 10.4 Normalization and Activation Layers

Covers RMSNorm, LayerNorm, SiLU, GELU, and fused operations. The normalization module contains fused-operator integrations and platform-specific imports [python/sglang/srt/layers/layernorm.py:14-35](). For details, see [Normalization and Activation Layers](#10.4).

Sources: [python/sglang/srt/layers/layernorm.py:14-35]()

### 10.5 Linear Layers and Distributed Communication

Covers `LinearBase`, parallel linear layers (`ColumnParallelLinear`, `RowParallelLinear`, `QKVParallelLinear`), `LayerCommunicator`, layer boundaries, and communication fusion [python/sglang/srt/layers/layer_boundary/factories.py:151-160](), [python/sglang/srt/layers/layer_boundary/contracts.py:133-143](). For details, see [Linear Layers and Distributed Communication](#10.5).

Sources: [python/sglang/srt/layers/layer_boundary/factories.py:151-160](), [python/sglang/srt/layers/layer_boundary/contracts.py:133-143]()

### 10.6 Hybrid and Linear Attention Models

Covers hybrid attention backends, linear-attention families, and models such as Qwen3-Next and Kimi-Linear [python/sglang/srt/models/llama.py:82-112](). For details, see [Hybrid and Linear Attention Models](#10.6).

Sources: [python/sglang/srt/models/llama.py:82-112]()

## Summary

Model execution layers provide reusable operations that model implementations compose, while platform-specific backends and distributed helpers adapt execution to the target runtime. The child pages expand on each layer family, from attention and normalization to projections and hybrid models [python/sglang/srt/models/llama.py:82-182](), [python/sglang/srt/layers/layernorm.py:37-65]().

Sources: [python/sglang/srt/models/llama.py:82-182](), [python/sglang/srt/layers/layernorm.py:37-65]()

---

# Child Pages

- **10.1 Multi-Platform Layer Abstraction**
- **10.2 Attention Mechanisms and Backends**
- **10.3 Positional Embeddings**
- **10.4 Normalization and Activation Layers**
- **10.5 Linear Layers and Distributed Communication**
- **10.6 Hybrid and Linear Attention Models**

Sources: [python/sglang/srt/layers/layernorm.py:37-65]()

---

