<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · extra page Transformer Architecture (2.5 torch) · fetched 2026-11-24 -->

# Transformer Architecture (2.5 torch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/torch/__init__.py](src/timesfm/torch/__init__.py)
- [src/timesfm/torch/dense.py](src/timesfm/torch/dense.py)
- [src/timesfm/torch/normalization.py](src/timesfm/torch/normalization.py)
- [src/timesfm/torch/transformer.py](src/timesfm/torch/transformer.py)
- [src/timesfm/torch/util.py](src/timesfm/torch/util.py)

</details>



## Purpose and Scope

This page documents the PyTorch transformer implementation and attention mechanics in the archived TimesFM 2.5 codebase (`src/timesfm/torch`). It covers the core `Transformer` and `MultiHeadAttention` classes, rotary positional embeddings (`RotaryPositionalEmbedding`), per-dimension scaling (`PerDimScale`), RMS normalization (`RMSNorm`), decode caching (`DecodeCache`), attention masking (`make_attn_mask`), as well as auxiliary dense and utility components like `ResidualBlock`, `RandomFourierFeatures`, and `revin`. 

Sources: [src/timesfm/torch/transformer.py:15-370](), [src/timesfm/torch/normalization.py:21-39](), [src/timesfm/torch/util.py:24-94](), [src/timesfm/torch/dense.py:15-94]()

---

## 1. Overview and Aliases

TimesFM employs a decoder-only transformer architecture consisting of stacked layers. Each layer integrates multi-head self-attention and feed-forward networks with residual connections and RMS normalization. 

At the top of the module, standard layers and utilities are imported and aliased for convenience [src/timesfm/torch/transformer.py:27-29]():

| Alias | Bound To | Source File |
|-------|----------|-------------|
| `LayerNorm` | `nn.LayerNorm` | PyTorch built-in |
| `RMSNorm` | `normalization.RMSNorm` | [src/timesfm/torch/normalization.py:21-39]() |
| `DecodeCache` | `util.DecodeCache` | [src/timesfm/torch/util.py:24-30]() |

Sources: [src/timesfm/torch/transformer.py:27-29](), [src/timesfm/torch/normalization.py:21-39](), [src/timesfm/torch/util.py:24-30]()

---

## 2. Single Transformer Layer Architecture

The following diagram bridges the conceptual transformer layer description to the concrete code entities in `src/timesfm/torch/transformer.py`:

Title: Transformer Layer Code Entity Flow
```mermaid
graph TB
    Input["InputEmbeddings"]
    
    subgraph "src/timesfm/torch/transformer.py"
        PreAttnNorm["pre_attn_ln RMSNorm"]
        Attention["MultiHeadAttention"]
        PostAttnNorm["post_attn_ln RMSNorm"]
        ResAdd1["ResidualAddition1"]
        
        PreFFNorm["pre_ff_ln RMSNorm"]
        FF0["ff0 nn.Linear"]
        Activation["activation SiLU/ReLU"]
        FF1["ff1 nn.Linear"]
        PostFFNorm["post_ff_ln RMSNorm"]
        ResAdd2["ResidualAddition2"]
    end
    
    Output["OutputEmbeddings"]
    
    Input --> PreAttnNorm
    PreAttnNorm --> Attention
    Attention --> PostAttnNorm
    PostAttnNorm --> ResAdd1
    Input --> ResAdd1
    
    ResAdd1 --> PreFFNorm
    PreFFNorm --> FF0
    FF0 --> Activation
    Activation --> FF1
    FF1 --> PostFFNorm
    PostFFNorm --> ResAdd2
    ResAdd1 --> ResAdd2
    
    ResAdd2 --> Output
    
    DecodeCache["util.DecodeCache"]
    PatchMask["patch_mask"]
    
    DecodeCache -.->|"cached kv"| Attention
    PatchMask -.->|"attn_mask"| Attention
```

Sources: [src/timesfm/torch/transformer.py:307-370](), [src/timesfm/torch/normalization.py:21-39](), [src/timesfm/torch/util.py:24-30]()

---

## 3. MultiHeadAttention Internals

The `MultiHeadAttention` class [src/timesfm/torch/transformer.py:169-304]() implements multi-head self-attention with query-key normalization, rotary positional embeddings, and optional QKV fusion.

Title: MultiHeadAttention Execution Flow
```mermaid
graph TB
    InputQ["inputs_q"]
    
    subgraph "src/timesfm/torch/transformer.py"
        QProjOpt["Option1: fuse_qkv=True qkv_proj"]
        SepProj["Option2: fuse_qkv=False query/key/value"]
        
        QKV["QKVTensors"]
        
        RotaryEmbed["RotaryPositionalEmbedding"]
        
        QNorm["query_ln RMSNorm"]
        KNorm["key_ln RMSNorm"]
        
        PerDim["PerDimScale"]
        
        AttnMask["make_attn_mask"]
        DotProduct["_torch_dot_product_attention"]
        
        CacheUpdate["util.DecodeCache update"]
        CacheRead["util.DecodeCache read"]
    end
    
    OutputProj["out nn.Linear"]
    OutputTensor["OutputTensor"]
    
    InputQ --> QProjOpt
    InputQ --> SepProj
    QProjOpt --> QKV
    SepProj --> QKV
    
    QKV --> RotaryEmbed
    RotaryEmbed --> QNorm
    RotaryEmbed --> KNorm
    
    QNorm --> PerDim
    PerDim --> DotProduct
    KNorm --> DotProduct
    
    QKV --> CacheUpdate
    CacheUpdate --> CacheRead
    CacheRead --> DotProduct
    
    AttnMask --> DotProduct
    DotProduct --> OutputProj
    OutputProj --> OutputTensor
```

Sources: [src/timesfm/torch/transformer.py:169-304](), [src/timesfm/torch/util.py:24-30]()

---

## 4. Rotary Positional Embeddings (RoPE)

`RotaryPositionalEmbedding` [src/timesfm/torch/transformer.py:56-112]() applies relative positional information directly to query and key tensors without adding explicit position embedding tensors to the inputs.

1. **Timescales:** Computes geometric spacing between `min_timescale` (1.0) and `max_timescale` (10000.0) [src/timesfm/torch/transformer.py:62-89]().
2. **Rotation:** Splits the input channel dimension in half and applies sine and cosine modulations [src/timesfm/torch/transformer.py:108-111]().
3. **Position Adjustment:** During decoding, positions are offset by `next_index - num_masked` [src/timesfm/torch/transformer.py:256-262]().

Sources: [src/timesfm/torch/transformer.py:56-112]()

---

## 5. Per-Dimension Scaling and Normalization

- **`PerDimScale`:** [src/timesfm/torch/transformer.py:154-166]() applies learnable scaling factors per dimension using `F.softplus` to guarantee positive scaling values, normalized by `1.442695041 / sqrt(num_dims)`.
- **`RMSNorm`:** [src/timesfm/torch/normalization.py:21-39]() performs Root Mean Square normalization across the feature dimension with an epsilon of `1e-6`.

Sources: [src/timesfm/torch/transformer.py:154-166](), [src/timesfm/torch/normalization.py:21-39]()

---

## 6. Decode Cache and Masking Helpers

- **`DecodeCache`:** [src/timesfm/torch/util.py:24-30]() dataclass storing `next_index`, `num_masked`, `key`, and `value` tensors to avoid recomputation during autoregressive generation.
- **`make_attn_mask`:** [src/timesfm/torch/transformer.py:32-53]() constructs boolean attention masks combining causal constraints (`q_index >= kv_index`) and patch masking (`kv_index >= num_all_masked_kv`).

Sources: [src/timesfm/torch/transformer.py:32-53](), [src/timesfm/torch/util.py:24-30]()

---

## 7. Dense and Utility Helpers

- **`ResidualBlock`:** [src/timesfm/torch/dense.py:23-57]() implements a feed-forward block with two linear projections, a residual connection, and configurable activation (`relu`, `swish`, or `none`).
- **`RandomFourierFeatures`:** [src/timesfm/torch/dense.py:59-94]() generates random Fourier feature projections for input representations.
- **`revin` & `update_running_stats`:** [src/timesfm/torch/util.py:33-94]() provide Reversible Instance Normalization and running statistics tracking for batch inputs.

Sources: [src/timesfm/torch/dense.py:23-94](), [src/timesfm/torch/util.py:33-94]()

---

