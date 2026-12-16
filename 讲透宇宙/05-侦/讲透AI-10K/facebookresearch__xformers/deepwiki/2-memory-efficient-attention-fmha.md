<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 2 Memory-Efficient Attention (FMHA) · fetched 2026-11-19 -->

# Memory-Efficient Attention (FMHA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_fmha_merge_attentions.py](tests/test_fmha_merge_attentions.py)
- [tests/test_mem_eff_attention.py](tests/test_mem_eff_attention.py)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/fmha/__init__.py](xformers/ops/fmha/__init__.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/fmha/dispatch.py](xformers/ops/fmha/dispatch.py)
- [xformers/ops/fmha/merge_training.py](xformers/ops/fmha/merge_training.py)

</details>



This document provides a comprehensive overview of the memory-efficient attention system, the flagship feature of xFormers. This system implements optimized attention mechanisms with $O(1)$ memory complexity relative to sequence length by avoiding the materialization of the full $N \times N$ attention matrix. It provides a unified interface to multiple high-performance backends including Flash Attention, CUTLASS, Composable Kernel, and Triton implementations with automatic operator selection.

For details on specific backends, see [Attention Operators](#2.1). For information on how xFormers selects the best kernel, see [Dispatch System](#2.2).

## System Architecture

The memory-efficient attention system follows a layered architecture that bridges high-level PyTorch APIs to low-level hardware-specific kernels.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Public API Layer [xformers/ops/fmha/__init__.py]"
        MEA["memory_efficient_attention"]
        MEA_FW["memory_efficient_attention_forward"] 
        MEA_BW["memory_efficient_attention_backward"]
        MEA_PARTIAL["memory_efficient_attention_partial"]
    end
    
    subgraph "Core Orchestration [mslk/attention/fmha]"
        FMHA["_fMHA (torch.autograd.Function)"]
        DISPATCH_FW["_dispatch_fw"]
        DISPATCH_BW["_dispatch_bw"]
        INPUTS["Inputs dataclass"]
        CONTEXT["Context dataclass"]
    end
    
    subgraph "Operator Implementations"
        FLASH["flash.FwOp / flash.BwOp"]
        CUTLASS["cutlass.FwOp / cutlass.BwOp"] 
        CK["ck.FwOp / ck.BwOp"]
        TRITON["triton_splitk.FwOp"]
        FLASH3["flash3.FwOp"]
    end
    
    subgraph "Attention Bias System [xformers/ops/fmha/attn_bias.py]"
        ATTN_BIAS["AttentionBias base class"]
        LTM["LowerTriangularMask"]
        BDM["BlockDiagonalMask"]
        PAGED["PagedBlockDiagonalMask"]
    end
    
    MEA --> FMHA
    MEA_FW --> DISPATCH_FW
    MEA_BW --> DISPATCH_BW
    MEA_PARTIAL --> DISPATCH_FW
    
    FMHA --> DISPATCH_FW
    FMHA --> DISPATCH_BW
    DISPATCH_FW --> FLASH
    DISPATCH_FW --> CUTLASS
    DISPATCH_FW --> CK
    DISPATCH_FW --> TRITON
    DISPATCH_FW --> FLASH3
    
    DISPATCH_BW --> FLASH
    DISPATCH_BW --> CUTLASS
    DISPATCH_BW --> CK
    
    INPUTS --> DISPATCH_FW
    CONTEXT --> DISPATCH_BW
    
    INPUTS --> ATTN_BIAS
```

Sources: [xformers/ops/fmha/__init__.py:12-50](), [xformers/ops/fmha/common.py:6-20](), [xformers/ops/fmha/dispatch.py:6-10]()

### Data Flow and Entity Mapping

This diagram maps natural language concepts to the specific code entities that handle them during an attention computation.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        QKV["Input Tensors"]
        STRATEGY["Selection Logic"]
        KERNEL["Execution Kernel"]
        GRAD["Gradient Logic"]
    end

    subgraph "Code Entity Space"
        INPUTS_DATA["fmha.Inputs"]
        DISPATCH_LOGIC["fmha.dispatch._dispatch_fw"]
        OP_BASE["fmha.common.AttentionFwOpBase"]
        BW_OP["fmha.common.AttentionBwOpBase"]
        MERGE["fmha.merge_training.merge_attentions"]
    end

    QKV --- INPUTS_DATA
    STRATEGY --- DISPATCH_LOGIC
    KERNEL --- OP_BASE
    GRAD --- BW_OP
    
    INPUTS_DATA --> DISPATCH_LOGIC
    DISPATCH_LOGIC --> OP_BASE
    OP_BASE --> BW_OP
    OP_BASE -.-> MERGE
```

Sources: [xformers/ops/fmha/common.py:9-17](), [xformers/ops/fmha/dispatch.py:6-10](), [xformers/ops/fmha/merge_training.py:6-10]()

## Main API Entry Points

The system provides several entry points in `xformers.ops` for different use cases.

### Primary Interface
The `memory_efficient_attention` function is the main entry point that handles both forward and backward passes via `torch.autograd`. For details, see [Forward and Backward Passes](#2.4).

### Partial and Merged Attention
For long-context or distributed scenarios, xFormers supports computing attention in chunks and merging them using Log-Sum-Exp (LSE) values.
- `memory_efficient_attention_partial`: Computes attention on a subset of keys/values and returns the output along with LSE. [xformers/ops/fmha/__init__.py:42-42]()
- `merge_attentions`: Combines results from partial computations. [xformers/ops/fmha/__init__.py:49-49]()

## Attention Operators
The system supports multiple high-performance backends. Each backend is represented by a class inheriting from `AttentionFwOpBase` or `AttentionBwOpBase`.

| Backend | Implementation File | Key Characteristics |
|---------|---------------------|---------------------|
| **Flash Attention** | `xformers/ops/fmha/flash.py` | State-of-the-art for SM80+ (A100/H100). |
| **CUTLASS** | `xformers/ops/fmha/cutlass.py` | Broad compatibility, supports large head dims and different value dims. |
| **Triton Split-K** | `xformers/ops/fmha/triton_splitk.py` | Optimized for decoding and FP8 quantization. |
| **CK (Composable Kernel)** | `xformers/ops/fmha/ck.py` | Specialized backend for AMD ROCm hardware. |

For details, see [Attention Operators](#2.1).

## Dispatch System
The dispatch system automatically selects the optimal operator based on hardware (e.g., CUDA compute capability), dtypes, and the specific attention bias used.
- `_dispatch_fw_priority_list`: Defines the order in which operators are attempted. [xformers/ops/fmha/dispatch.py:7-7]()
- `op.supports(inp)`: Each operator implementation defines its own support constraints (e.g., maximum head dimension or supported bias types). [tests/test_mem_eff_attention.py:138-138]()

For details, see [Dispatch System](#2.2).

## Attention Bias Types
xFormers supports a wide variety of attention biases beyond simple additive masks:
- **Causal**: `LowerTriangularMask`. [xformers/ops/fmha/__init__.py:37-37]()
- **Varlen/Block-Diagonal**: Efficiently handles batches of sequences with different lengths without padding. [xformers/ops/fmha/__init__.py:34-34]()
- **Paged Attention**: Used for efficient KV cache management in LLM serving. [tests/test_fmha_merge_attentions.py:179-186]()

For details, see [Attention Bias Types](#2.3).

## Forward and Backward Passes
The attention computation is orchestrated through the `Inputs` and `Context` dataclasses.
- `Inputs`: Encapsulates $Q, K, V$, dropout probability $p$, and the attention bias. [xformers/ops/fmha/common.py:17-17]()
- `Context`: Stores the $LSE$ and $Output$ tensors required for the backward gradient computation. [xformers/ops/fmha/common.py:15-15]()

For details, see [Forward and Backward Passes](#2.4).

Sources: [xformers/ops/fmha/__init__.py:12-70](), [xformers/ops/fmha/common.py:6-20](), [tests/test_mem_eff_attention.py:27-35](), [tests/test_fmha_merge_attentions.py:12-18]()

---

