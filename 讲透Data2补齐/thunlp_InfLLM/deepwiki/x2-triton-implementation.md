<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · extra page Triton Implementation · fetched 2026-11-22 -->

# Triton Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/triton_impl.py](inf_llm/attention/dot_production_attention/triton_impl.py)

</details>



This document covers the high-performance GPU kernel implementation of multi-stage attention using Triton. The `TritonMultiStageDotProductionAttention` class provides a fused, memory-efficient implementation of the Flash Attention v2 algorithm optimized for infinite context scenarios with sliding window support.

For the standard PyTorch fallback implementation, see [PyTorch Implementation](#3.3.2). For the broader attention mechanism overview, see [Dot Product Attention Implementations](#3.3).

## Overview

The Triton implementation provides GPU-optimized kernels for computing multi-stage attention with support for sliding windows, complement sliding windows, and incremental processing. It implements the Flash Attention v2 algorithm using Triton's JIT compilation for maximum performance on modern GPUs.

**Core Components:**
- **Attention Kernels**: `_attn_fwd` and `_attn_fwd_inner` for fused attention computation
- **Score Kernels**: `_score_kernel` for computing attention scores separately  
- **Main Class**: `TritonMultiStageDotProductionAttention` for orchestrating multi-stage processing
- **Resource Management**: Automatic block size reduction when GPU memory is limited

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:1-557]()

## Kernel Architecture

### Attention Forward Kernels

```mermaid
graph TB
    subgraph "Triton Attention Kernels"
        ATTN_FWD["_attn_fwd"]
        ATTN_INNER["_attn_fwd_inner"] 
        SCORE_KERNEL["_score_kernel"]
    end
    
    subgraph "Memory Management"
        Q_PTR["Q_block_ptr<br/>Query Pointers"]
        K_PTR["K_block_ptr<br/>Key Pointers"] 
        V_PTR["V_block_ptr<br/>Value Pointers"]
        O_PTR["O_block_ptr<br/>Output Pointers"]
    end
    
    subgraph "Sliding Window Logic"
        WINDOW_OFFSET["sliding_window_offset"]
        WINDOW_SIZE["sliding_window_size"]
        COMPLEMENT["COMPLEMENT_SLIDING_WINDOW"]
        MASK["Attention Mask Computation"]
    end
    
    subgraph "Block Processing"
        BLOCK_M["BLOCK_M=64<br/>Query Block Size"]
        BLOCK_N["BLOCK_N=64<br/>Key/Value Block Size"] 
        BLOCK_DMODEL["BLOCK_DMODEL<br/>Feature Dimension"]
    end
    
    ATTN_FWD --> ATTN_INNER
    ATTN_FWD --> Q_PTR
    ATTN_FWD --> K_PTR
    ATTN_FWD --> V_PTR
    ATTN_FWD --> O_PTR
    
    ATTN_INNER --> WINDOW_OFFSET
    ATTN_INNER --> WINDOW_SIZE
    ATTN_INNER --> COMPLEMENT
    ATTN_INNER --> MASK
    
    ATTN_INNER --> BLOCK_M
    ATTN_INNER --> BLOCK_N
    ATTN_INNER --> BLOCK_DMODEL
    
    SCORE_KERNEL --> Q_PTR
    SCORE_KERNEL --> K_PTR
    SCORE_KERNEL --> MASK
```

The `_attn_fwd` kernel [inf_llm/attention/dot_production_attention/triton_impl.py:121-223]() orchestrates the main attention computation, while `_attn_fwd_inner` [inf_llm/attention/dot_production_attention/triton_impl.py:25-111]() handles the core matrix multiplication and softmax operations in a fused manner.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:24-223]()

### Sliding Window Implementation

```mermaid
graph LR
    subgraph "Sliding Window Processing"
        INPUT_DIST["dist = query_pos - key_pos + offset"]
        NORMAL_MASK["mask = (dist >= 0) & (dist < window_size)"]
        COMPLEMENT_MASK["mask = (dist >= window_size)"]
        APPLY_MASK["qk = where(mask, qk, -inf)"]
    end
    
    subgraph "Window Parameters"
        OFFSET["sliding_window_offset<br/>Position adjustment"]
        SIZE["sliding_window_size<br/>Window span"]
        COMP_FLAG["COMPLEMENT_SLIDING_WINDOW<br/>Boolean flag"]
    end
    
    OFFSET --> INPUT_DIST
    SIZE --> NORMAL_MASK
    SIZE --> COMPLEMENT_MASK
    COMP_FLAG --> NORMAL_MASK
    COMP_FLAG --> COMPLEMENT_MASK
    
    INPUT_DIST --> NORMAL_MASK
    INPUT_DIST --> COMPLEMENT_MASK
    NORMAL_MASK --> APPLY_MASK
    COMPLEMENT_MASK --> APPLY_MASK
```

The sliding window logic [inf_llm/attention/dot_production_attention/triton_impl.py:66-75]() computes relative distances between query and key positions and applies masks to restrict attention to specific ranges. The `COMPLEMENT_SLIDING_WINDOW` flag allows attending to tokens outside the normal sliding window.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:66-88](), [inf_llm/attention/dot_production_attention/triton_impl.py:303-318]()

## Multi-Stage Attention Class

### TritonMultiStageDotProductionAttention Interface

```mermaid
graph TB
    subgraph "Class State Management"
        INIT_STATE["__init__<br/>Initialize buffers and state"]
        O_BUFFER["self.o<br/>Output accumulator"]
        M_BUFFER["self.m<br/>Max values buffer"]
        L_BUFFER["self.l<br/>Sum values buffer"]
    end
    
    subgraph "Processing Pipeline"
        APPEND["append()<br/>Process Q,K,V chunk"]
        FORWARD_CALL["_forward()<br/>Call Triton kernel"]
        UPDATE_STATE["Update o, m, l buffers"]
    end
    
    subgraph "Score Tracking"
        Q_LIST["self.q_list<br/>Query tensors"]
        K_LIST["self.k_list<br/>Key tensors"]
        WINDOW_LIST["self.sliding_window_list<br/>Window parameters"]
        GET_SCORE_FUNC["get_score()<br/>Compute attention scores"]
    end
    
    subgraph "Finalization"
        FINALIZE["finalize()<br/>Complete processing"]
        SCORE_COMPUTE["Compute final scores"]
        RETURN_RESULT["self.ret<br/>Final output"]
    end
    
    INIT_STATE --> O_BUFFER
    INIT_STATE --> M_BUFFER  
    INIT_STATE --> L_BUFFER
    
    APPEND --> FORWARD_CALL
    FORWARD_CALL --> UPDATE_STATE
    UPDATE_STATE --> O_BUFFER
    UPDATE_STATE --> M_BUFFER
    UPDATE_STATE --> L_BUFFER
    
    APPEND --> Q_LIST
    APPEND --> K_LIST
    APPEND --> WINDOW_LIST
    
    FINALIZE --> GET_SCORE_FUNC
    GET_SCORE_FUNC --> SCORE_COMPUTE
    SCORE_COMPUTE --> RETURN_RESULT
```

The `TritonMultiStageDotProductionAttention` class [inf_llm/attention/dot_production_attention/triton_impl.py:488-557]() manages incremental attention computation across multiple stages, maintaining running statistics in the `o`, `m`, and `l` buffers for efficient Flash Attention-style processing.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:488-557]()

## Resource Management and Error Handling

The implementation includes automatic resource management that handles GPU memory limitations:

| Component | Behavior | Fallback Strategy |
|-----------|----------|-------------------|
| `_BLOCK_N` | Initial: 64 | Halve on `triton.OutOfResources` |
| `_BLOCK_M` | Initial: 64 | Halve on `triton.OutOfResources` |
| Kernel Launch | Primary attempt | Retry with smaller blocks |
| Memory Allocation | Round query length to 64 multiples | Ensures aligned access |

The error handling logic [inf_llm/attention/dot_production_attention/triton_impl.py:380-399]() and [inf_llm/attention/dot_production_attention/triton_impl.py:452-478]() automatically reduces block sizes when GPU resources are insufficient, ensuring the kernels can run on various hardware configurations.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:21-22](), [inf_llm/attention/dot_production_attention/triton_impl.py:380-399](), [inf_llm/attention/dot_production_attention/triton_impl.py:452-478]()

## Key Functions and Parameters

### Core Forward Function

The `_forward` function [inf_llm/attention/dot_production_attention/triton_impl.py:403-484]() serves as the main entry point for kernel execution:

**Parameters:**
- `q`, `k`, `v`: Query, key, value tensors
- `sm_scale`: Scaling factor (1/√d_k)
- `o`, `m`, `l`: Output, max, and sum buffers for incremental processing
- `sliding_window`: Tuple of (offset, size) for windowed attention
- `init`: Boolean indicating first stage initialization
- `end`: Boolean indicating final stage processing
- `complement_sliding_window`: Boolean for attending outside window

**Kernel Constraints:**
- Supports feature dimensions: 16, 32, 64, 128
- Query length rounded to 64-byte boundaries for alignment
- Block sizes adapt automatically based on GPU memory

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:403-484]()

### Score Computation

The `get_score` function [inf_llm/attention/dot_production_attention/triton_impl.py:337-401]() computes attention scores separately from value aggregation, useful for analyzing attention patterns:

**Returns:** Tensor of shape `(batch_size, num_heads, key_length)` containing attention scores for each key position.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:337-401]()

---

