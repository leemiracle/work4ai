<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Block-Sparse-Attention · page 2 Attention Mechanisms · fetched 2026-11-24 -->

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)

</details>



## Purpose and Scope

This document describes the attention mechanisms supported by the Block-Sparse-Attention library, including their theoretical foundations, implementation characteristics, and usage patterns. The library provides optimized attention mechanisms that leverage sparsity patterns to improve performance of Large Language Models (LLMs), especially for long sequences.

For specific implementation details of each mechanism, see [Block Sparse Attention](#2.1) and [Streaming Attention](#2.2). For information about combining different attention patterns, see [Mixing Attention Patterns](#2.3).

## Attention Types Overview

The Block-Sparse-Attention library supports four primary attention patterns, each optimized for different use cases:

```mermaid
flowchart TD
    A["Attention Mechanisms"] --> B["Dense Attention"]
    A --> C["Sparse Attention"]
    C --> D["Streaming Attention"]
    C --> E["Blocksparse Attention"]
    D --> F["Token Granularity"]
    D --> G["Block Granularity"]
    
    B -->|"head_mask_type = 0"| H["Full Attention Matrix"]
    E -->|"head_mask_type = 1"| I["Uses base_blockmask"]
    F -->|"head_mask_type = -1"| J["Sink Tokens + Local Tokens"]
    G -->|"head_mask_type = -1"| K["Sink Blocks + Local Blocks"]

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Hierarchy of attention mechanisms and their mask types*

Sources: [README.md:27-46]()

## Dense Attention

Dense attention is the traditional attention mechanism that calculates the full attention matrix without any sparsity optimizations. Every token attends to every other token, resulting in quadratic computational complexity with respect to sequence length.

### Implementation

The dense attention (when `head_mask_type = 0`) computes the standard attention operation. In the codebase, this corresponds to a mask type of 0 [README.md:29-31, 46]().

Sources: [README.md:29-31, 46]()

## Sparse Attention Patterns

Sparse attention patterns reduce computational complexity by having each token attend to only a subset of other tokens, based on various strategies.

### Block Sparse Attention

Block sparse attention divides the attention matrix into blocks (typically 128×128 tokens) and computes attention only for selected blocks based on a block mask. This approach reduces computational complexity by focusing on the most relevant blocks.

```mermaid
flowchart LR
    subgraph "Block Sparse Attention"
        A["Input\nQ, K, V"] --> B["Divide into Blocks\n(block_size=128)"]
        B --> C["Apply Block Mask\n(base_blockmask)"]
        C --> D["Compute Attention\nOnly for Selected Blocks"]
        D --> E["Output\nAttention Result"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Block sparse attention workflow*

Block sparse attention uses `head_mask_type = 1` and requires a `base_blockmask` parameter. The library includes utility functions like `convert_blockmask` [block_sparse_attn/block_sparse_attn_interface.py:41-72]() to transform 0-1 tensors into the format required by the CUDA kernels.

For details, see [Block Sparse Attention](#2.1).

Sources: [README.md:38-40, 46](), [block_sparse_attn/block_sparse_attn_interface.py:9-38, 41-72]()

### Streaming Attention

Streaming attention is designed for processing long sequences efficiently by focusing attention on specific tokens or blocks rather than the entire sequence.

#### Token Granularity Streaming

Token granularity streaming (or exact streaming) calculates attention with a fixed number of sink tokens and local tokens. This approach is based on the [StreamingLLM](https://arxiv.org/abs/2309.17453) architecture.

```mermaid
flowchart LR
    subgraph "Token Streaming Attention"
        A["Input Sequence"] --> B["Identify Sink Tokens\n(Global Attention)"]
        A --> C["Identify Local Tokens\n(Window Around Current Position)"]
        B & C --> D["Compute Attention Only\nBetween Selected Tokens"]
        D --> E["Output\nAttention Result"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Token granularity streaming attention*

Sources: [README.md:32-34]()

#### Block Granularity Streaming

Block granularity streaming operates at the block level (block_size = 128). It calculates attention with a fixed number of sink blocks and local blocks.

```mermaid
flowchart LR
    subgraph "Block Streaming Attention"
        A["Input Sequence"] --> B["Divide into 128-token Blocks"]
        B --> C["Identify Sink Blocks\n(Global Attention)"]
        B --> D["Identify Local Blocks\n(Window Around Current Position)"]
        C & D --> E["Compute Attention Only\nBetween Selected Blocks"]
        E --> F["Output\nAttention Result"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Block granularity streaming attention*

For details, see [Streaming Attention](#2.2).

Sources: [README.md:35-37]()

## Attention Mechanism Selection

The library provides three main Python functions that interface with the underlying CUDA kernels via `block_sparse_attn_cuda` [block_sparse_attn/block_sparse_attn_interface.py:3]().

```mermaid
graph TD
    subgraph "Python Interface Selection"
        A["q_unpad, k_unpad, v_unpad"] --> B{"Select API Function"}
        
        B --> C["block_sparse_attn_func"]
        B --> D["block_streaming_attn_func"]
        B --> E["token_streaming_attn_func"]
        
        C --> F["General Blocksparse API"]
        D --> G["Optimized Block Streaming"]
        E --> H["Exact Token Streaming"]
        
        F & G & H --> I["block_sparse_attn_cuda.fwd_block"]
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

*Diagram: Association between Python API functions and CUDA backend*

### Interface Comparison

| Function | Primary Use Case | Supports Mixed Patterns | Backward Pass |
|----------|------------------|-------------------------|---------------|
| `block_sparse_attn_func` | General block-sparse/dense hybrid | Yes | Yes |
| `block_streaming_attn_func` | Block granularity streaming | Yes | Yes |
| `token_streaming_attn_func` | Token granularity streaming | Yes | Not yet supported |

Sources: [README.md:59-105](), [block_sparse_attn/block_sparse_attn_interface.py:146-187]()

## Mixing Attention Patterns

A core feature is the ability to assign different patterns to different heads within the same model, as utilized in the Duo Attention hybrid approach.

### Head Mask Type Configuration

The `head_mask_type` parameter [README.md:44-46]() controls the pattern per head:

- `mask_type = 0`: Dense attention
- `mask_type = -1`: Streaming attention
- `mask_type = 1`: Block sparse attention (uses `base_blockmask`)

### Example Configuration

For example, with 8 heads:
```python
head_mask_type = [1, 1, 0, 0, 0, -1, 0, -1]
```
- Heads 0, 1: Blocksparse
- Heads 2-4, 6: Dense
- Heads 5, 7: Streaming

For details, see [Mixing Attention Patterns](#2.3).

Sources: [README.md:42-55]()

## Implementation Details

The library implements these mechanisms using optimized CUDA kernels modified from FlashAttention 2.4.2 [README.md:5]().

### Supported Configurations

1. **Data types**: `fp16` and `bf16` (bf16 requires SM80+ GPUs) [README.md:143]().
2. **Head dimensions**: 32, 64, 128 [README.md:144]().
3. **Hardware**: Support for Hopper (H100) and Blackwell (B200) GPUs [README.md:12]().

Sources: [README.md:11-15, 141-144]()

## Performance Characteristics

Block Sparse Attention provides speedups over dense FlashAttention2 baselines, particularly as sequence length increases. These speedups are measured on A100 GPUs and vary based on the sparsity pattern and head configuration [README.md:107-123]().

Sources: [README.md:107-123]()

---

