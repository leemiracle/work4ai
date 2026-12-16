<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Block-Sparse-Attention · page 3 API Reference · fetched 2026-11-24 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block_sparse_attn/__init__.py](block_sparse_attn/__init__.py)
- [block_sparse_attn/block_sparse_attn_interface.py](block_sparse_attn/block_sparse_attn_interface.py)
- [block_sparse_attn/utils/__init__.py](block_sparse_attn/utils/__init__.py)

</details>



This document provides comprehensive documentation for the Block-Sparse-Attention library's public API. It covers the three main attention functions, their parameters, and configuration options. For information about the theoretical foundations of different attention mechanisms, see [Attention Mechanisms](#2). For implementation details and internal architecture, see [Implementation Details](#4).

## Overview of the API

The Block-Sparse-Attention library exposes three main attention functions that implement different sparse attention patterns. Each function supports configuring the attention pattern at the head level through the `head_mask_type` parameter [block_sparse_attn/block_sparse_attn_interface.py:33-42]().

```mermaid
flowchart LR
    A["API Entry Points"] --> B["block_sparse_attn_func"]
    A --> C["block_streaming_attn_func"]
    A --> D["token_streaming_attn_func"]
    
    B --> E["Attention Patterns"]
    C --> E
    D --> E
    
    E --> F["Dense\n(head_mask_type=0)"]
    E --> G["Block Sparse\n(head_mask_type=1+)"]
    E --> H["Streaming\n(head_mask_type=-1)"]
    
    H --> I["Token Streaming\n(exact_streaming=True)"]
    H --> J["Block Streaming\n(exact_streaming=False)"]
```

Sources: [block_sparse_attn/__init__.py:3-7](), [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

## Common Parameters

All three attention functions share several common parameters. For a detailed explanation of each, see [Parameters and Configuration](#3.2).

| Parameter | Type | Description |
|-----------|------|-------------|
| `q` | Tensor | Query tensor (unpadded), shape `[total_q, num_heads, head_dim]` [block_sparse_attn/block_sparse_attn_interface.py:1261]() |
| `k` | Tensor | Key tensor (unpadded), shape `[total_k, num_heads_k, head_dim]` [block_sparse_attn/block_sparse_attn_interface.py:1262]() |
| `v` | Tensor | Value tensor (unpadded), shape `[total_k, num_heads_k, head_dim]` [block_sparse_attn/block_sparse_attn_interface.py:1263]() |
| `cu_seqlens_q` | Tensor | Cumulative sum of query sequence lengths, shape `[batch_size + 1]` [block_sparse_attn/block_sparse_attn_interface.py:1264]() |
| `cu_seqlens_k` | Tensor | Cumulative sum of key sequence lengths, shape `[batch_size + 1]` [block_sparse_attn/block_sparse_attn_interface.py:1265]() |
| `head_mask_type` | List[int] | Specifies attention pattern for each head (0=dense, -1=streaming, 1+=blocksparse) [block_sparse_attn/block_sparse_attn_interface.py:1266]() |
| `streaming_info` | Tuple | Contains `(sink_k, sink_v, sink_len, local_len)` for streaming configuration [block_sparse_attn/block_sparse_attn_interface.py:1267]() |
| `max_seqlen_q_` | int | Maximum query sequence length [block_sparse_attn/block_sparse_attn_interface.py:1269]() |
| `max_seqlen_k_` | int | Maximum key sequence length [block_sparse_attn/block_sparse_attn_interface.py:1270]() |
| `return_attn_probs` | bool | Whether to return attention probabilities [block_sparse_attn/block_sparse_attn_interface.py:1276]() |

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

### Head Mask Type Parameter

The `head_mask_type` parameter is a list of integers (converted to a `torch.Tensor` internally) with length equal to the number of query heads. Each integer specifies the attention pattern for the corresponding head:

- `0`: Dense attention (full attention matrix).
- `-1`: Streaming attention (either token-level or block-level).
- `1+`: Block-sparse attention using the provided block mask at index `head_mask_type - 1`.

```mermaid
flowchart TD
    A["head_mask_type = [1, 1, 0, 0, -1, -1]"] --> B["Head 0, 1: Block Sparse"]
    A --> C["Head 2, 3: Dense"]
    A --> D["Head 4, 5: Streaming"]
    
    B --> E["Uses base_blockmask[0]"]
    D --> F["Uses streaming_info config"]
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1336-1345]()

## Main Functions

For details on signatures and usage patterns, see [Main Functions](#3.1).

### block_sparse_attn_func

This is the primary entry point, supporting dense, streaming, and block-sparse patterns simultaneously via the `BlockSparseAttnFunc` autograd class [block_sparse_attn/block_sparse_attn_interface.py:1260-1384]().

#### Unique Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `base_blockmask` | List[Tensor] | List of 0-1 block masks for block-sparse heads [block_sparse_attn/block_sparse_attn_interface.py:1268]() |
| `p_dropout` | float | Dropout probability [block_sparse_attn/block_sparse_attn_interface.py:1271]() |
| `softmax_scale` | float | Scale factor for softmax, defaults to `1/sqrt(head_dim)` [block_sparse_attn/block_sparse_attn_interface.py:1272]() |
| `is_causal` | bool | Whether to use causal attention [block_sparse_attn/block_sparse_attn_interface.py:1273]() |
| `exact_streaming` | bool | If True, uses token-level streaming; if False, uses block-level streaming [block_sparse_attn/block_sparse_attn_interface.py:1274]() |

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

### block_streaming_attn_func

A specialized wrapper for block-level streaming attention (fixed 128x128 block size). It sets `exact_streaming=False` and `is_causal=True` by default [block_sparse_attn/block_sparse_attn_interface.py:1416-1443]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1416-1429]()

### token_streaming_attn_func

A specialized wrapper for token-level streaming attention as described in StreamingLLM. It sets `exact_streaming=True` [block_sparse_attn/block_sparse_attn_interface.py:1387-1413]().

**Note**: Backward pass is not supported for token-level streaming [block_sparse_attn/block_sparse_attn_interface.py:1412]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1387-1400]()

## Data Structures

### streaming_info

The `streaming_info` parameter is a tuple that configures streaming attention [block_sparse_attn/block_sparse_attn_interface.py:1267]():

```python
streaming_info = (sink_k, sink_v, sink_len, local_len)
```

- **sink_k / sink_v**: Tensors containing key/value sinks.
- **sink_len / local_len**: Represent token counts for `token_streaming` and block counts for `block_streaming`.

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1309-1324]()

### base_blockmask

A list of 0-1 tensors representing block-level masks. These are internally converted using `convert_blockmask` to a format compatible with the CUDA kernels [block_sparse_attn/block_sparse_attn_interface.py:41-72]().

```mermaid
flowchart TD
    A["base_blockmask = [mask1, mask2]"]
    
    B["Head with head_mask_type=1"] --> C["Uses mask1"]
    D["Head with head_mask_type=2"] --> E["Uses mask2"]
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:1336-1345]()

## Input/Output Tensor Flow

The following diagram illustrates how data flows through the attention functions:

```mermaid
flowchart LR
    A["Input: q, k, v\n(Unpadded)"] --> B["maybe_contiguous\ncheck"]
    
    B --> C["Select attention function"]
    C --> D["block_sparse_attn_func"]
    C --> E["block_streaming_attn_func"]
    C --> F["token_streaming_attn_func"]
    
    D & E & F --> G["BlockSparseAttnFunc.apply"]
    
    G --> H["CUDA kernel execution\n(fwd_block / bwd_block)"]
    
    H --> I["Output: out\n(Unpadded)"]
    H --> J["Optional: softmax_lse / rng_state"]
```

Sources: [block_sparse_attn/block_sparse_attn_interface.py:147-186](), [block_sparse_attn/block_sparse_attn_interface.py:1260-1282]()

## Supported Configurations

The library supports the following hardware and software configurations:

1. **Data types**: `fp16` and `bf16` [block_sparse_attn/block_sparse_attn_interface.py:1293-1294]().
2. **Head dimensions**: Up to 256, with optimized kernels for 32, 64, 128, 160, 192, 224, 256 [block_sparse_attn/block_sparse_attn_interface.py:9-37]().
3. **GPU Architectures**: SM80 (A100), SM86/89 (Ada/Ampere), and SM90 (Hopper) [block_sparse_attn/block_sparse_attn_interface.py:12-15]().

Sources: [block_sparse_attn/block_sparse_attn_interface.py:9-38]()

---

