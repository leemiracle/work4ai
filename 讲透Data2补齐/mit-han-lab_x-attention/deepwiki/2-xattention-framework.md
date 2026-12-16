<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/x-attention · page 2 XAttention Framework · fetched 2026-11-22 -->

# XAttention Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/demo.py](demo/demo.py)
- [xattn/src/Xattention.py](xattn/src/Xattention.py)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This document covers the core XAttention framework, a plug-and-play sparse attention system that accelerates long-context inference in Transformer models. XAttention introduces block sparse attention with antidiagonal scoring to achieve up to 13.5× speedup while maintaining accuracy comparable to full attention.

For information about HunyuanVideo integration with XAttention, see [HunyuanVideo System](#3). For evaluation benchmarks and performance metrics, see [Evaluation and Benchmarking](#4). For installation and setup instructions, see [Installation and Setup](#5).

## Overview

XAttention operates by estimating attention block importance using a lightweight metric based on antidiagonal sums, then performing sparse computation only on the selected important blocks. The framework consists of two main phases: estimation and computation.

### High-Level Architecture

```mermaid
graph TD
    INPUT[Query, Key, Value States] --> ESTIMATE["xattn_estimate()"]
    ESTIMATE --> BLOCK_SELECT["find_blocks_chunked()"]
    ESTIMATE --> MASK_CREATE["create_causal_mask()"]
    
    subgraph "Estimation Phase"
        ESTIMATE
        BLOCK_SELECT
        MASK_CREATE
    end
    
    subgraph "Computation Backends"
        TRITON["Triton Kernels"]
        PYTORCH["PyTorch Fallback"]
    end
    
    ESTIMATE --> TRITON
    ESTIMATE --> PYTORCH
    
    INPUT --> PREFILL["Xattention_prefill()"]
    BLOCK_SELECT --> PREFILL
    MASK_CREATE --> PREFILL
    
    PREFILL --> SPARSE_ATTN["block_sparse_attn_func()"]
    SPARSE_ATTN --> OUTPUT["Sparse Attention Output"]
    
    subgraph "Block Sparse Library"
        SPARSE_ATTN
    end
```

**Sources:** [xattn/src/Xattention.py:1-401](), [xattn/src/utils.py:1-193]()

## Core Algorithm: Antidiagonal Scoring

XAttention's key innovation is using the sum of antidiagonal values in attention matrices as a proxy for block importance. This approach provides an efficient way to identify critical attention patterns without computing full attention weights.

### Estimation Pipeline

```mermaid
graph LR
    QKV[Query, Key, Value] --> RESHAPE["Reshape with Stride"]
    RESHAPE --> MATMUL["Matrix Multiplication"]
    MATMUL --> SOFTMAX["Softmax/Exponential"]
    SOFTMAX --> BLOCK_SUM["Block-wise Summation"]
    BLOCK_SUM --> ANTIDIAG["Antidiagonal Pattern Detection"]
    ANTIDIAG --> THRESHOLD["Threshold-based Selection"]
    THRESHOLD --> MASK["Block Selection Mask"]
```

**Sources:** [xattn/src/Xattention.py:13-298]()

The estimation process involves several key steps:

1. **Stride-based Reshaping**: Query and key states are reshaped using configurable stride patterns to create lightweight representations
2. **Attention Weight Approximation**: Compute approximate attention weights using reduced dimensionality
3. **Block Aggregation**: Sum attention weights within each block to create block-level importance scores
4. **Threshold Selection**: Apply threshold-based filtering to select the most important blocks

### Core Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `xattn_estimate` | Estimates block importance using antidiagonal scoring | `stride`, `threshold`, `block_size`, `chunk_size` |
| `Xattention_prefill` | Main interface for sparse attention computation | `query_states`, `key_states`, `value_states`, `stride` |
| `find_blocks_chunked` | Selects blocks based on importance scores and thresholds | `threshold`, `num_to_choose`, `causal` |
| `create_causal_mask` | Creates causal attention masks for transformer models | `block_size`, `block_num`, `divide_block_num` |

**Sources:** [xattn/src/Xattention.py:13-401](), [xattn/src/utils.py:3-193]()

## Implementation Details

### Block Sparse Attention Flow

```mermaid
graph TD
    CHUNKED["Chunked Processing"] --> ESTIMATE_LOOP["For each chunk"]
    ESTIMATE_LOOP --> BACKEND_SELECT{"Backend Selection"}
    
    BACKEND_SELECT -->|use_triton=True| TRITON_PATH["flat_group_gemm_fuse_reshape()"]
    BACKEND_SELECT -->|use_triton=False| PYTORCH_PATH["torch.matmul()"]
    
    TRITON_PATH --> TRITON_SOFTMAX["softmax_fuse_block_sum()"]
    PYTORCH_PATH --> PYTORCH_SOFTMAX["F.softmax()"]
    
    TRITON_SOFTMAX --> BLOCK_SELECTION["find_blocks_chunked()"]
    PYTORCH_SOFTMAX --> BLOCK_SELECTION
    
    BLOCK_SELECTION --> MASK_ACCUMULATE["Accumulate Block Masks"]
    MASK_ACCUMULATE --> SPARSE_COMPUTE["block_sparse_attn_func()"]
    SPARSE_COMPUTE --> RESULT["Sparse Attention Result"]
```

**Sources:** [xattn/src/Xattention.py:136-298](), [xattn/src/kernels.py]()

### Key Implementation Features

#### Stride Patterns
The framework supports multiple stride selection modes for attention estimation:
- **Inverse Mode** (`select_mode="inverse"`): Uses antidiagonal patterns for optimal block importance detection
- **Random Mode** (`select_mode="random"`): Random stride patterns for comparison
- **Slash Mode** (`select_mode="slash"`): Diagonal stride patterns

#### Backend Support
XAttention provides two computational backends:
- **Triton Backend**: Optimized GPU kernels for maximum performance [xattn/src/Xattention.py:137-170]()
- **PyTorch Backend**: Fallback implementation using standard PyTorch operations [xattn/src/Xattention.py:171-251]()

#### Causal Masking
The framework maintains causal constraints through specialized masking:
```
causal_mask[:, :, :, chunk_start:chunk_end] = torch.triu(...)
causal_mask[:, :, :, chunk_end:] = float("-inf")
```

**Sources:** [xattn/src/Xattention.py:189-223](), [xattn/src/utils.py:98-190]()

## Configuration Parameters

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stride` | int | 16 | Stride for antidiagonal pattern detection |
| `threshold` | float | 0.8-0.9 | Block selection threshold (higher = more sparse) |
| `block_size` | int | 128 | Size of attention blocks |
| `chunk_size` | int | auto | Processing chunk size for memory efficiency |
| `use_triton` | bool | True | Enable Triton kernel acceleration |
| `causal` | bool | True | Apply causal masking for autoregressive models |

### Advanced Options

| Parameter | Purpose | Usage |
|-----------|---------|-------|
| `norm` | Attention weight normalization factor | Fine-tuning attention scaling |
| `kdb` | Key dimension broadcast factor | Multi-head attention optimization |
| `keep_sink` | Preserve first block attention | Maintain model stability |
| `keep_recent` | Preserve recent token attention | Local attention preservation |

**Sources:** [xattn/src/Xattention.py:300-344](), [demo/demo.py:14-17]()

## Integration Interface

### Basic Usage Pattern

The primary integration point is the `Xattention_prefill` function, which serves as a drop-in replacement for standard attention computation:

```python
# Standard interface
attention_output = Xattention_prefill(
    query_states=q,
    key_states=k, 
    value_states=v,
    stride=16,
    block_size=128,
    use_triton=True,
    chunk_size=2048
)
```

### Transformer Integration Points

```mermaid
graph LR
    TRANSFORMER["Transformer Layer"] --> ATTENTION_CALL["Attention Forward"]
    ATTENTION_CALL --> XATTN_CHECK{"XAttention Enabled?"}
    XATTN_CHECK -->|Yes| XATTN_PREFILL["Xattention_prefill()"]
    XATTN_CHECK -->|No| STANDARD_ATTN["Standard Attention"]
    XATTN_PREFILL --> OUTPUT["Attention Output"]
    STANDARD_ATTN --> OUTPUT
```

**Sources:** [README.md:76-90](), [demo/demo.py:1-72]()

### Memory and Device Management

XAttention handles device placement and memory optimization automatically:
- Automatic device synchronization between query, key, and value tensors
- Memory-efficient chunked processing for long sequences  
- GPU memory cleanup and cache management

**Sources:** [xattn/src/Xattention.py:346-352](), [demo/demo.py:48-72]()

---

