<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 6 Attention System · fetched 2026-11-12 -->

# Attention System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/attention.py
- longcat_video/modules/avatar/attention.py

</details>



The attention mechanisms in LongCat-Video enable efficient processing of high-resolution video sequences through optimized self-attention and cross-attention operations. The system supports multiple backend implementations (FlashAttention-2/3, xFormers, Block Sparse Attention) with automatic dispatching, 3D rotary positional encoding for spatial-temporal modeling, and KV caching for efficient video continuation inference.

**Sources:** [longcat_video/modules/attention.py:1-276]()

---

## Attention Module Architecture

The core attention functionality is implemented in the `Attention` class at [longcat_video/modules/attention.py:14-181](). This module provides self-attention operations for the transformer blocks in `LongCatVideoTransformer3DModel`.

### Class Structure

```mermaid
graph TB
    subgraph "Attention Class"
        INIT["__init__<br/>(dim, num_heads, backend flags)"]
        QKV["self.qkv<br/>nn.Linear(dim, dim*3)"]
        QNORM["self.q_norm<br/>RMSNorm_FP32"]
        KNORM["self.k_norm<br/>RMSNorm_FP32"]
        PROJ["self.proj<br/>nn.Linear(dim, dim)"]
        ROPE["self.rope_3d<br/>RotaryPositionalEmbedding"]
    end
    
    subgraph "Forward Pass Methods"
        FWD["forward()<br/>Standard attention"]
        FWD_KV["forward_with_kv_cache()<br/>With cached K/V"]
        PROCESS["_process_attn()<br/>Backend dispatch"]
    end
    
    subgraph "Backend Support"
        BSA["Block Sparse Attention<br/>flash_attn_bsa_3d"]
        FA3["FlashAttention-3<br/>flash_attn_func"]
        FA2["FlashAttention-2<br/>flash_attn_func"]
        XF["xFormers<br/>memory_efficient_attention"]
    end
    
    INIT --> QKV
    INIT --> QNORM
    INIT --> KNORM
    INIT --> PROJ
    INIT --> ROPE
    
    FWD --> PROCESS
    FWD_KV --> PROCESS
    
    PROCESS --> BSA
    PROCESS --> FA3
    PROCESS --> FA2
    PROCESS --> XF
    
    style INIT fill:#f9f9f9
    style PROCESS fill:#f9f9f9
```

**Diagram: Attention Class Components and Methods**

The `Attention` class maintains several key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `qkv` | `nn.Linear` | Projects input to query, key, value tensors (3x expansion) |
| `q_norm` | `RMSNorm_FP32` | Normalizes query vectors after projection |
| `k_norm` | `RMSNorm_FP32` | Normalizes key vectors after projection |
| `proj` | `nn.Linear` | Output projection after attention computation |
| `rope_3d` | `RotaryPositionalEmbedding` | 3D rotary positional encoding for (T, H, W) |

For details on initialization and RoPE integration, see [Attention Module Architecture](#6.1).

**Sources:** [longcat_video/modules/attention.py:14-47]()

---

## Forward Pass Flow

The attention forward pass performs the following sequence of operations:

```mermaid
graph TB
    INPUT["Input Tensor<br/>x: [B, N, C]<br/>shape: (T, H, W)"]
    
    subgraph "QKV Projection & Normalization"
        QKV_PROJ["QKV Projection<br/>qkv = self.qkv(x)"]
        RESHAPE["Reshape<br/>[B, N, 3, H, D] → [3, B, H, N, D]"]
        UNBIND["Unbind<br/>q, k, v = qkv.unbind(0)"]
        NORM["Normalization<br/>q = q_norm(q), k = k_norm(k)"]
    end
    
    subgraph "Positional Encoding"
        ROPE_3D["3D RoPE<br/>q, k = rope_3d(q, k, shape)"]
    end
    
    subgraph "Conditional Processing Check"
        CHECK{"num_cond_latents<br/>> 0?"}
        SPLIT_COND["Split Conditioning<br/>q_cond, k_cond, v_cond"]
        SPLIT_NOISE["Split Noise<br/>q_noise"]
        ATTN_COND["Self-Attention<br/>on condition"]
        ATTN_NOISE["Cross-Attention<br/>q_noise with full k, v"]
        MERGE["Merge<br/>cat([x_cond, x_noise])"]
    end
    
    subgraph "Standard Processing"
        ATTN["Self-Attention<br/>_process_attn(q, k, v)"]
    end
    
    subgraph "Output Projection"
        TRANS["Transpose<br/>[B, H, N, D] → [B, N, H, D]"]
        RESHAPE_OUT["Reshape<br/>[B, N, H, D] → [B, N, C]"]
        PROJ_OUT["Output Projection<br/>x = self.proj(x)"]
    end
    
    OUTPUT["Output Tensor<br/>[B, N, C]"]
    
    INPUT --> QKV_PROJ
    QKV_PROJ --> RESHAPE
    RESHAPE --> UNBIND
    UNBIND --> NORM
    NORM --> ROPE_3D
    
    ROPE_3D --> CHECK
    CHECK -->|"Yes"| SPLIT_COND
    CHECK -->|"No"| ATTN
    
    SPLIT_COND --> ATTN_COND
    SPLIT_NOISE --> ATTN_NOISE
    ATTN_COND --> MERGE
    ATTN_NOISE --> MERGE
    MERGE --> TRANS
    
    ATTN --> TRANS
    
    TRANS --> RESHAPE_OUT
    RESHAPE_OUT --> PROJ_OUT
    PROJ_OUT --> OUTPUT
    
    style CHECK fill:#f9f9f9
    style ROPE_3D fill:#f9f9f9
```

**Diagram: Attention Forward Pass Flow**

The forward pass at [longcat_video/modules/attention.py:107-147]() supports a "cond mode" for video continuation and image-to-video tasks. When `num_cond_latents > 0`, conditioning tokens attend only to themselves, while noise tokens attend to the full sequence.

**Sources:** [longcat_video/modules/attention.py:107-147]()

---

## Attention Backend Selection

The `_process_attn()` method at [longcat_video/modules/attention.py:49-105]() dispatches to different attention backends based on configuration flags. The backends are checked in priority order:

1. **Block Sparse Attention (BSA)**: Priority 1, used for high-resolution video [longcat_video/modules/attention.py:58-67]().
2. **FlashAttention-3**: Priority 2, optimized for H100 GPUs [longcat_video/modules/attention.py:68-79]().
3. **FlashAttention-2**: Priority 3, the default high-performance backend [longcat_video/modules/attention.py:80-92]().
4. **xFormers**: Priority 4, memory-efficient fallback [longcat_video/modules/attention.py:93-101]().

For logic details and selection criteria, see [Attention Backend Selection](#6.2).

**Sources:** [longcat_video/modules/attention.py:49-105]()

---

## Block Sparse Attention (BSA)

Block Sparse Attention (BSA) is an optimization technique for high-resolution video processing that selectively computes attention only on the most important spatial-temporal blocks. BSA is typically enabled during the refinement stage when upscaling to 720p resolution.

The implementation at [longcat_video/modules/attention.py:58-67]() computes `latent_shape_q` and `latent_shape_k` before calling the `flash_attn_bsa_3d` interface.

For details on block selection strategies and parameters, see [Block Sparse Attention (BSA)](#6.3).

**Sources:** [longcat_video/modules/attention.py:58-67](), [longcat_video/block_sparse_attention/bsa_interface.py:10]()

---

## Multi-Head Cross Attention

The `MultiHeadCrossAttention` class at [longcat_video/modules/attention.py:184-276]() handles text and audio conditioning. Unlike self-attention, it uses separate linear layers for queries and key-values and supports variable-length text embeddings through cumulative sequence offsets (`cu_seqlens`).

For documentation on variable-length handling and conditioning, see [Multi-Head Cross Attention](#6.4).

**Sources:** [longcat_video/modules/attention.py:184-276]()

---

## KV Caching for Inference

The `forward_with_kv_cache()` method at [longcat_video/modules/attention.py:149-181]() enables efficient video continuation by reusing key and value tensors from previous frames. This method handles RoPE padding to ensure that new tokens are assigned correct spatial-temporal indices relative to the cached context.

For details on the caching mechanism and RoPE alignment, see [KV Caching for Inference](#6.5).

**Sources:** [longcat_video/modules/attention.py:149-181]()

---

