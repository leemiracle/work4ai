<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 4 Primitive Layer · fetched 2026-11-22 -->

# Primitive Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/primitive/modules/__init__.py](experimental/lite/megatron/lite/primitive/modules/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa.py](experimental/lite/megatron/lite/primitive/modules/gqa.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa_utils.py](experimental/lite/megatron/lite/primitive/modules/gqa_utils.py)
- [experimental/lite/megatron/lite/primitive/modules/moe.py](experimental/lite/megatron/lite/primitive/modules/moe.py)
- [experimental/lite/megatron/lite/primitive/modules/mrope.py](experimental/lite/megatron/lite/primitive/modules/mrope.py)
- [experimental/lite/megatron/lite/primitive/parallel/linear.py](experimental/lite/megatron/lite/primitive/parallel/linear.py)
- [experimental/lite/megatron/lite/primitive/parallel/thd.py](experimental/lite/megatron/lite/primitive/parallel/thd.py)
- [experimental/lite/megatron/lite/primitive/transformer_engine.py](experimental/lite/megatron/lite/primitive/transformer_engine.py)

</details>



The **Primitive Layer** (`megatron.lite.primitive`) provides the reusable, model-agnostic building blocks that form the foundation of the Megatron Lite architecture. These components abstract hardware-specific optimizations (like custom CUDA kernels and Transformer Engine integrations) and distributed computing patterns (like 5D parallelism and MoE dispatching) into a clean API used by the [Model Implementations](#3).

By centralizing these primitives, Megatron Lite ensures that optimizations—such as FP8 support, context-parallel-aware attention, or fused kernels—are implemented once and shared across all supported model families (Qwen, DeepSeek, GLM, etc.).

### System Architecture Overview

The following diagram illustrates how Primitives serve as the bridge between raw hardware/library capabilities (CUDA, NCCL, Transformer Engine) and the high-level Model Layer.

**Primitive Layer Integration Map**
```mermaid
graph TD
    subgraph Model_Layer ["Model Layer (megatron.lite.models)"]
        Qwen["Qwen3/3.5"]
        DS4["DeepSeek-V4"]
        K2["Kimi K2"]
    end

    subgraph Primitive_Layer ["Primitive Layer (megatron.lite.primitive)"]
        PS["ParallelState"]
        Linear["Parallel Linear (TE/Vanilla)"]
        Attn["Attention Library (GQA, MLA, DSA)"]
        MoE["MoE Dispatcher & Experts"]
        Opt["Optimizers (FSDP2/DistOpt)"]
        Quant["Quantization (MXFP4/FP8)"]
    end

    subgraph Backend_Libs ["Backend Libraries"]
        TE["Transformer Engine"]
        NCCL["NCCL / torch.distributed"]
        Kernels["Custom CUDA Kernels"]
    end

    Qwen --> Attn
    Qwen --> MoE
    DS4 --> Linear
    DS4 --> PS
    K2 --> Attn
    
    Attn --> TE
    Attn --> Kernels
    MoE --> NCCL
    Linear --> TE
    PS --> NCCL
```
**Sources:** [experimental/lite/megatron/lite/primitive/modules/__init__.py:6-24](), [experimental/lite/megatron/lite/primitive/transformer_engine.py:12-30]()

---

### Parallelism Primitives
The parallelism subsystem manages the 5D parallel state (TP, PP, DP, CP, EP) and provides the core linear layers that handle tensor sharding. It includes `ParallelState` for group management and `ColumnParallelLinear` / `RowParallelLinear` for distributed GEMMs.

*   **ParallelState:** The source of truth for all process groups.
*   **Linear Layers:** Supports both **Transformer Engine (TE)** paths for high-performance FP8 training and **Vanilla** paths (using `torch.matmul`) for bit-for-bit parity with reference implementations [experimental/lite/megatron/lite/primitive/parallel/linear.py:21-34]().
*   **THD Support:** Utilities for handling "Packed" (variable length) sequences, specifically zigzag slicing for Context Parallelism [experimental/lite/megatron/lite/primitive/parallel/thd.py:17-31]().

For details, see [Parallelism Primitives](#4.1).

### Attention Modules
A library of model-agnostic attention primitives that support modern LLM architectures. These modules are designed to be "CP-aware," meaning they correctly handle sequence partitioning across Context Parallel ranks.

*   **GQAttention:** Grouped Query Attention with support for Multi-modal RoPE (MRoPE) [experimental/lite/megatron/lite/primitive/modules/gqa.py:44-70]().
*   **MLA/CSA/DSA:** Advanced attention mechanisms used in DeepSeek and Kimi models, featuring latent compression and sparse indexing.
*   **MRoPE:** Multimodal Rotary Position Embeddings for vision-language tasks [experimental/lite/megatron/lite/primitive/modules/mrope.py:15-31]().

For details, see [Attention Modules](#4.2).

### Mixture-of-Experts (MoE) Primitives
The MoE subsystem provides the building blocks for sparse models. It decouples routing logic from token dispatching and expert execution.

*   **Routers:** Implements `TopKRouter` and `SigmoidTopKRouter`.
*   **Dispatcher:** Handles token routing via NCCL `AllToAll` or optimized `DeepEP` paths [experimental/lite/megatron/lite/primitive/modules/moe.py:49-64]().
*   **Auxiliary Loss:** The `MoEAuxLossAutoScaler` ensures load balancing loss is correctly scaled during micro-batch orchestration [experimental/lite/megatron/lite/primitive/modules/moe.py:23-42]().

For details, see [Mixture-of-Experts (MoE) Primitives](#4.3).

### Optimizers
Megatron Lite supports two primary optimizer paths:
1.  **DistributedOptimizer:** A wrapper for Megatron-Core's optimizer that handles grad-element sharding.
2.  **FSDP2 Optimizer Suite:** A high-performance suite including `FP32AdamW` and `ChainedOptimizer`, featuring CPU offload and sharded gradient clipping.

For details, see [Optimizers](#4.4).

### Checkpoint & Weight I/O
This subsystem manages the lifecycle of model weights, including loading from HuggingFace, saving in distributed formats (DCP), and streaming weights across pipeline stages. It defines the `HFWeights` protocol used by all models for interoperability.

For details, see [Checkpoint & Weight I/O](#4.5).

### Quantization Primitives
Provides implementation for low-precision training and inference.
*   **MXFP4:** Support for Microscaling formats (E2M1 elements, E8M0 scales) with block size 32.
*   **Block-FP8:** Fine-grained FP8 quantization (E4M3) with 128x128 block scaling.

For details, see [Quantization Primitives](#4.6).

### Custom Kernels & Ops
The lowest level of the primitive layer, containing hand-written CUDA kernels and JIT-compiled operations for bottlenecks not covered by standard libraries.
*   **DSA Kernels:** Fused indexers for Dynamic Sparse Attention.
*   **Gated Delta Rule:** Custom ops for linear recurrence layers.
*   **SwiGLU JIT:** Fused activation kernels for MLP blocks.

For details, see [Custom Kernels & Ops](#4.7).

---

### Code Mapping: Primitives to Entities

The following diagram maps the logical primitive categories to their specific class implementations in the codebase.

**Primitive Entity Map**
```mermaid
graph LR
    subgraph Parallel_Linear ["parallel/linear.py"]
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
        VCPL["VanillaColumnParallelLinear"]
    end

    subgraph Attn_Modules ["modules/gqa.py & mrope.py"]
        GQA["GQAttention"]
        MR["MultimodalRotaryEmbedding"]
    end

    subgraph MoE_System ["modules/moe.py & dispatcher.py"]
        A2A["_AllToAll"]
        ALS["MoEAuxLossAutoScaler"]
        TD["TokenDispatcher"]
    end

    subgraph THD_Utils ["parallel/thd.py"]
        PTB["PackedTHDBatch"]
        PSP["PackedSeqParams"]
    end
```
**Sources:** [experimental/lite/megatron/lite/primitive/parallel/linear.py:170-180](), [experimental/lite/megatron/lite/primitive/modules/gqa.py:44-50](), [experimental/lite/megatron/lite/primitive/modules/moe.py:23-26](), [experimental/lite/megatron/lite/primitive/parallel/thd.py:17-27]()

---

