<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 3 Optimized Operations · fetched 2026-11-19 -->

# Optimized Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_rmsnorm.py](tests/test_rmsnorm.py)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/_triton/k_index_select_cat.py](xformers/ops/_triton/k_index_select_cat.py)
- [xformers/ops/_triton/k_scaled_index_add.py](xformers/ops/_triton/k_scaled_index_add.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/rmsnorm.py](xformers/ops/rmsnorm.py)
- [xformers/ops/swiglu_op.py](xformers/ops/swiglu_op.py)

</details>



This page provides an overview of the high-performance operations available in `xformers.ops`, excluding memory-efficient attention. These operations implement fused kernels and memory-optimized implementations for common transformer building blocks including activation functions, normalization layers, positional embeddings, sparsity support, and indexing primitives.

**Scope**: This page covers operations in the `xformers.ops` module beyond attention. For memory-efficient attention, see [Memory-Efficient Attention (FMHA)](#2). For distributed training features, see [Distributed Training Support](#4). For activation checkpointing, see [Memory Optimization](#5).

## Operation Categories

The `xformers.ops` module provides several categories of optimized operations that address performance and memory bottlenecks in transformer models:

```mermaid
graph TB
    subgraph "xformers.ops Module"
        INIT["__init__.py<br/>Public API"]
    end
    
    subgraph "Activation Functions"
        SWIGLU["SwiGLU<br/>Module class"]
        SWIGLU_FUNC["swiglu<br/>Functional interface"]
        SWIGLU_DISPATCH["SwiGLUOpDispatch<br/>Operator selection"]
        SWIGLU_EAGER["SwiGLUEagerOp<br/>PyTorch eager fallback"]
    end
    
    subgraph "Normalization & Embeddings"
        RMSNORM["RMSNorm<br/>Module class"]
        ROPE["rope_padded<br/>Functional interface"]
    end
    
    subgraph "Sparsity Support"
        SPARSE24_TENSOR["Sparse24Tensor<br/>Tensor subclass"]
        SPARSIFY24["sparsify24<br/>Convert to 2:4 sparse"]
    end
    
    subgraph "Memory Utilities"
        UNBIND["unbind<br/>Zero-copy view creation"]
        STACK_OR_NONE["stack_or_none<br/>Detect stacked tensors"]
    end
    
    subgraph "Indexing Operations"
        INDEX_SELECT_CAT["index_select_cat<br/>Fused indexing"]
        SCALED_INDEX_ADD["scaled_index_add<br/>Scaled scatter-add"]
    end
    
    INIT --> SWIGLU
    INIT --> SWIGLU_FUNC
    INIT --> RMSNORM
    INIT --> ROPE
    INIT --> SPARSE24_TENSOR
    INIT --> SPARSIFY24
    INIT --> UNBIND
    INIT --> INDEX_SELECT_CAT
    
    SWIGLU_FUNC --> SWIGLU_DISPATCH
    SWIGLU_DISPATCH --> SWIGLU_EAGER
    SWIGLU --> SWIGLU_FUNC
    
    UNBIND --> STACK_OR_NONE
```

**Diagram: Operation Categories in xformers.ops**

Sources: [xformers/ops/__init__.py:10-46]()

### Available Operations Summary

| Category | Operations | Purpose |
|----------|-----------|---------|
| **Activation Functions** | `SwiGLU`, `swiglu`, `SwiGLUOpDispatch` | Fused SwiGLU (Swish-Gated Linear Unit) with packed weights optimization |
| **Normalization** | `RMSNorm`, `rms_norm`, `rms_norm_add` | Root Mean Square normalization with fused addition support |
| **Positional Embeddings** | `rope_padded` | Rotary Positional Embeddings with padding token support |
| **Sparsity** | `Sparse24Tensor`, `sparsify24`, `sparsify24_like` | 2:4 structured sparsity with cuSparseLt backend support |
| **Memory Utilities** | `unbind`, `stack_or_none`, `get_stack_strides` | Zero-copy tensor views and efficient stacking detection |
| **Indexing** | `index_select_cat`, `scaled_index_add` | Triton-optimized fused indexing and scatter operations |

Sources: [xformers/ops/__init__.py:71-123](), [xformers/ops/rmsnorm.py:13-70]()

## SwiGLU Activation Function

SwiGLU (Swish-Gated Linear Unit) is a gated activation function used in modern LLMs. The `xformers.ops` implementation provides a functional interface and a module wrapper with automatic operator dispatch.

### Mathematical Definition

The SwiGLU operation computes:
1. `x1 = Linear(x, w1, b1)`
2. `x2 = Linear(x, w2, b2)`
3. `hidden = SiLU(x1) * x2`
4. `output = Linear(hidden, w3, b3)`

Sources: [xformers/ops/swiglu_op.py:111-123](), [xformers/ops/swiglu_op.py:204-211]()

### Operator Dispatch and Packed Weights

The `SwiGLUOpDispatch` class selects implementations based on device, dtype, and whether weights are "packed" (sharing contiguous storage).

| Operator | Packed Weights | Constraints | Implementation |
|----------|---------------|-------------|----------------|
| `SwiGLUEagerOp` | No | None | Pure PyTorch functional [xformers/ops/swiglu_op.py:111-123]() |
| `_SwiGLUDecomposedOp` | No | `bias_enabled=True` | Custom autograd function [xformers/ops/swiglu_op.py:16-69]() |

For details, see [SwiGLU Activation](#3.1).

Sources: [xformers/ops/swiglu_op.py:126-168](), [xformers/ops/swiglu_op.py:174-182]()

## Normalization Layers

### RMSNorm

Root Mean Square Layer Normalization (RMSNorm) simplifies standard LayerNorm by removing the mean-centering step. `xformers` provides a Triton-optimized implementation.

**Key features:**
- **Fused Addition**: `rms_norm_add` (and `increment_and_forward_`) fuses the residual connection addition with normalization to save memory bandwidth.
- **Experimental Support**: Highly optimized for large sequence lengths.

For details, see [Normalization Layers](#3.2).

Sources: [xformers/ops/rmsnorm.py:42-69](), [xformers/ops/rmsnorm.py:102-113]()

## RoPE Embeddings

The `rope_padded` function implements Rotary Positional Embeddings with support for padding tokens. It rotates embedding pairs in complex space to encode relative positions.

For details, see [RoPE Embeddings](#3.3).

Sources: [xformers/ops/__init__.py:33](), [xformers/ops/__init__.py:96]()

## 2:4 Structured Sparsity

The 2:4 structured sparsity system enables training and inference with tensors where exactly 2 non-zero values exist per 4 consecutive elements.

| Component | Role |
|-----------|------|
| `Sparse24Tensor` | Tensor subclass storing compressed values and metadata. |
| `sparsify24` | Converts dense tensors to 2:4 sparse format. |
| `sparsify24_ste` | Straight-Through Estimator for training sparse networks. |

For details, see [2:4 Structured Sparsity](#3.4).

Sources: [xformers/ops/sp24.py:43](), [xformers/ops/__init__.py:118-120]()

## Memory and Indexing Utilities

### Memory-Optimized Operations

`xformers` provides zero-copy alternatives to standard PyTorch operations:
- **`unbind`**: Returns views sharing storage with the original tensor when possible [xformers/ops/unbind.py:46]().
- **`stack_or_none`**: Detects if a list of tensors already forms a contiguous stack [xformers/ops/unbind.py:46]().

### Triton-Optimized Indexing

These operations use custom Triton kernels to fuse indexing and arithmetic:
- **`index_select_cat`**: Fused index selection with concatenation [xformers/ops/_triton/k_index_select_cat.py:38-79]().
- **`scaled_index_add`**: Scatter-add with an optional per-column scaling factor [xformers/ops/_triton/k_scaled_index_add.py:77-172]().

For details, see [Memory Utilities](#3.5).

Sources: [xformers/ops/__init__.py:28](), [xformers/ops/__init__.py:46]()

## Integration with PyTorch

```mermaid
graph LR
    subgraph "PyTorch Interface"
        AUTOGRAD["torch.autograd.Function"]
        DISPATCH["__torch_function__"]
    end
    
    subgraph "xformers.ops"
        SWIGLU_BW["_SwiGLUDecomposedFunc"]
        MASKED_MATMUL["masked_matmul"]
        SCALED_ADD["scaled_index_add"]
    end
    
    MASKED_MATMUL --> DISPATCH
    SWIGLU_BW --> AUTOGRAD
    SCALED_ADD --> AUTOGRAD
```

**Diagram: PyTorch Integration Points**

Sources: [xformers/ops/__init__.py:49-53](), [xformers/ops/swiglu_op.py:16-17]()

---

