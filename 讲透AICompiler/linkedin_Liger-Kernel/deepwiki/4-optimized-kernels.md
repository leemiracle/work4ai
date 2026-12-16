<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 4 Optimized Kernels · fetched 2026-11-17 -->

# Optimized Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/fused_add_rms_norm.py](src/liger_kernel/ops/fused_add_rms_norm.py)
- [src/liger_kernel/ops/group_norm.py](src/liger_kernel/ops/group_norm.py)
- [src/liger_kernel/ops/layer_norm.py](src/liger_kernel/ops/layer_norm.py)
- [src/liger_kernel/ops/poly_norm.py](src/liger_kernel/ops/poly_norm.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)
- [src/liger_kernel/utils.py](src/liger_kernel/utils.py)
- [test/transformers/test_utils.py](test/transformers/test_utils.py)

</details>



This document provides a comprehensive overview of all optimized Triton kernel implementations in Liger-Kernel, organized by functional category. These kernels replace standard PyTorch operations with memory-efficient, GPU-optimized implementations that reduce memory usage by up to 60-80% while maintaining numerical accuracy.

For information about how these kernels integrate with HuggingFace models, see [Integration Patterns](#2.2). For details about alignment and distillation losses, see [Chunked Loss System (FlexChunkLoss)](#5).

---

## Kernel Architecture Overview

Liger-Kernel provides two primary categories of optimized kernels: **Model Training Kernels** for standard LLM training operations, and **Post-Training Kernels** for alignment and distillation tasks. All kernels are implemented using Triton for GPU acceleration and are exposed through both high-level `torch.nn.Module` wrappers and low-level functional APIs.

### Kernel Organization Diagram

```mermaid
graph TB
    subgraph API["Public API Layer (transformers/functional.py)"]
        MODULES["nn.Module Wrappers<br/>LigerRMSNorm<br/>LigerSwiGLUMLP<br/>LigerFusedLinearCrossEntropyLoss"]
        FUNCTIONAL["Functional APIs<br/>liger_cross_entropy()<br/>liger_fused_linear_cross_entropy()<br/>liger_rotary_pos_emb()"]
    end
    
    subgraph OPS["Core Operations (liger_kernel.ops)"]
        NORM_OPS["Normalization Functions<br/>LigerRMSNormFunction<br/>LigerLayerNormFunction<br/>LigerPolyNormFunction<br/>LigerGroupNormFunction"]
        
        ACT_OPS["Activation Functions<br/>LigerSiLUMulFunction<br/>LigerGELUMulFunction<br/>LigerReLUSquaredFunction"]
        
        LOSS_OPS["Loss Functions<br/>LigerCrossEntropyFunction<br/>LigerFusedLinearCrossEntropyFunction<br/>LigerKLDivLossFunction"]
        
        POS_OPS["Positional Encoding<br/>LigerRopeFunction<br/>LigerQwen2VLMRopeFunction<br/>LigerLlama4RopeFunction"]
        
        ATT_OPS["Attention Components<br/>LigerSoftmaxFunction<br/>LigerSparsemaxFunction<br/>LigerMultiTokenAttentionFunction"]
    end
    
    subgraph KERNELS["Triton Kernel Layer"]
        RMS_K["@triton.jit<br/>_rms_norm_forward_kernel"]
        CE_K["@triton.jit<br/>liger_cross_entropy_kernel"]
        ROPE_K["@triton.jit<br/>_triton_rope"]
        SOFTMAX_K["@triton.jit<br/>_softmax_kernel"]
        LN_K["@triton.jit<br/>_layer_norm_forward_kernel"]
    end
    
    MODULES --> FUNCTIONAL
    FUNCTIONAL --> NORM_OPS
    FUNCTIONAL --> ACT_OPS
    FUNCTIONAL --> LOSS_OPS
    FUNCTIONAL --> POS_OPS
    FUNCTIONAL --> ATT_OPS
    
    NORM_OPS --> RMS_K
    NORM_OPS --> LN_K
    LOSS_OPS --> CE_K
    POS_OPS --> ROPE_K
    ATT_OPS --> SOFTMAX_K
```

**Sources:** [src/liger_kernel/transformers/functional.py:6-31](), [src/liger_kernel/ops/__init__.py:35-100](), [src/liger_kernel/ops/layer_norm.py:27-43]()

---

## Model Training Kernels

Model training kernels optimize the core computational operations used during LLM pre-training and fine-tuning. These kernels are organized into functional categories.

### Kernel Taxonomy by Category

```mermaid
graph TB
    subgraph NORM["Normalization Kernels"]
        RMS["LigerRMSNorm<br/>src/liger_kernel/ops/rms_norm.py"]
        LAYER["LigerLayerNorm<br/>src/liger_kernel/ops/layer_norm.py"]
        POLY["LigerPolyNorm<br/>src/liger_kernel/ops/poly_norm.py"]
        GROUP["LigerGroupNorm<br/>src/liger_kernel/ops/group_norm.py"]
        FUSED_ADD["LigerFusedAddRMSNorm<br/>src/liger_kernel/ops/fused_add_rms_norm.py"]
        MOD_RMS["LigerModulatedRMSNorm<br/>src/liger_kernel/ops/modulated_rms_norm.py"]
    end
    
    subgraph ACT["Activation Kernels"]
        SWIGLU["LigerSiLUMulFunction<br/>src/liger_kernel/ops/swiglu.py"]
        GEGLU["LigerGELUMulFunction<br/>src/liger_kernel/ops/geglu.py"]
        RELU2["LigerReLUSquaredFunction<br/>src/liger_kernel/ops/relu_squared.py"]
        DYT["LigerDyTFunction<br/>Dynamic Tanh"]
    end
    
    subgraph LOSS["Loss Function Kernels"]
        CE["LigerCrossEntropyFunction<br/>src/liger_kernel/ops/cross_entropy.py"]
        FLCE["LigerFusedLinearCrossEntropyFunction<br/>src/liger_kernel/ops/fused_linear_cross_entropy.py"]
        VPC["LigerVocabParallelCEFunction<br/>Distributed CE"]
    end
    
    subgraph POS["Positional Encoding Kernels"]
        ROPE["LigerRopeFunction<br/>src/liger_kernel/ops/rope.py"]
        L4_ROPE["LigerLlama4RopeFunction<br/>src/liger_kernel/ops/llama4_rope.py"]
        MROPE["LigerQwen2VLMRopeFunction<br/>src/liger_kernel/ops/qwen2vl_mrope.py"]
    end
    
    subgraph ATT["Attention Component Kernels"]
        SOFTMAX["LigerSoftmaxFunction<br/>src/liger_kernel/ops/softmax.py"]
        SPARSE["LigerSparsemaxFunction<br/>src/liger_kernel/ops/sparsemax.py"]
        MTA["LigerMultiTokenAttentionFunction<br/>src/liger_kernel/ops/multi_token_attention.py"]
        ATTN_RES["LigerAttnResFunction<br/>Residual Attention"]
    end
```

**Sources:** [src/liger_kernel/ops/__init__.py:35-100](), [src/liger_kernel/transformers/functional.py:6-31]()

### Category Details

| Category | Key Kernels | Key Optimization | Link |
|----------|-------------|------------------|------|
| **Normalization** | RMSNorm, LayerNorm, PolyNorm, GroupNorm | In-place computation, casting modes (Llama/Gemma), NPU/XPU optimizations | [Normalization Layers](#4.2) |
| **Activation** | SwiGLU, GeGLU, ReLU² | Fused gate + up projection, memory-efficient backward | [Activation Functions](#4.4) |
| **Loss** | CrossEntropy, FusedLinearCE | Chunked processing, online softmax, no full logit materialization | [Cross Entropy and Fused Linear Cross Entropy](#4.1) |
| **Positional** | RoPE, MRoPE, Llama4 RoPE | Unified forward/backward kernel, multimodal dimension handling | [Rotary Position Embeddings](#4.3) |
| **Attention** | Softmax, Sparsemax, MTA | Online algorithms, block processing, Medusa multi-head support | [Attention Mechanisms](#4.5) |
| **Mixture of Experts** | FusedMoE, MHC | Fused expert-parallel kernels, manifold-constrained connections | [Mixture of Experts Kernels](#4.7) |

---

## Functional API Reference

All kernels expose functional APIs in `liger_kernel.transformers.functional` for direct usage. These mirror PyTorch's functional conventions and return the `CrossEntropyOutput` dataclass for loss functions.

### CrossEntropyOutput Dataclass
```python
@dataclass
class CrossEntropyOutput:
    loss: torch.Tensor
    z_loss: Optional[torch.Tensor] = None
    token_accuracy: Optional[torch.Tensor] = None
    predicted_tokens: Optional[torch.Tensor] = None
```
**Sources:** [src/liger_kernel/transformers/functional.py:34-40]()

For a complete list of parameters and return types, see [Functional API Reference](#4.6).

---

## Kernel Implementation Details

### Normalization Layers
Normalization kernels like `LigerLayerNormFunction` and `LigerRMSNormFunction` use online statistics computation to avoid multiple passes over input data. They support `casting_mode` parameters to match specific model behaviors (e.g., Llama vs. Gemma).
- **LayerNorm**: Implements statistics in fp32 for numerical stability [src/liger_kernel/ops/layer_norm.py:69-75]().
- **FusedAddRMSNorm**: Fuses `residual + hidden_states` followed by RMSNorm, a common pattern in Llama4 and Qwen3 [src/liger_kernel/ops/fused_add_rms_norm.py:53-65]().
- **PolyNorm**: Implements an experimental polynomial normalization formula $y = w_0 \cdot \text{norm}(x^3) + w_1 \cdot \text{norm}(x^2) + w_2 \cdot \text{norm}(x) + b$ [src/liger_kernel/ops/poly_norm.py:38-44]().

For details, see [Normalization Layers](#4.2).

### Hardware Backends and Dispatch
Liger-Kernel uses an implementation discovery and dispatch system to select the best kernel for the current hardware.
- **Backend Selection**: `select_impl()` picks implementations based on `infer_device()` (CUDA, NPU, XPU) or the `LIGER_KERNEL_IMPL` environment variable [src/liger_kernel/ops/__init__.py:112-125]().
- **Device Arch Detection**: `infer_device_arch()` detects specific families like `blackwell`, `hopper`, `cdna3`, or `pvc` to apply hardware-specific tuning [src/liger_kernel/utils.py:126-152]().

For details on hardware-specific backends, see [Hardware Backends](#7).

---

## Memory Reduction Example: Fused Linear Cross Entropy

The `LigerFusedLinearCrossEntropyFunction` achieves up to 80% memory savings by processing logits in chunks. Instead of materializing a `[Batch * Seq, Vocab]` tensor (which can be several gigabytes), it computes the loss and gradients chunk-by-chunk.

```mermaid
graph TB
    subgraph CHUNK_LOGIC["Fused Linear CE Chunking Strategy"]
        CALC_SIZE["Calculate optimal chunk_size based on H and V<br/>(src/liger_kernel/ops/fused_linear_cross_entropy.py)"]
        LOOP["Loop through input in chunks"]
        MATMUL["Logit Chunk = Input Chunk @ Weight.T"]
        KERNEL["Triton CE Kernel (In-place Grad)"]
        ACCUM["Accumulate grad_weight += Logit Chunk.T @ Input Chunk"]
        FREE["Discard Logit Chunk"]
    end
    
    INPUT["Input (BT x H)"] --> CALC_SIZE
    CALC_SIZE --> LOOP
    LOOP --> MATMUL
    MATMUL --> KERNEL
    KERNEL --> ACCUM
    ACCUM --> FREE
    FREE -- Next Chunk --> LOOP
```

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:46-68](), [benchmark/data/all_benchmark_data.csv:26-37]() (Memory benchmarks showing Liger vs HF).

---

