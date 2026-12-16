<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 3 Model Architecture · fetched 2026-11-26 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama4/args.py](models/llama4/args.py)
- [models/llama4/model.py](models/llama4/model.py)

</details>



This document provides a comprehensive technical overview of the Transformer architecture implementation in the llama-models repository. It covers the core architectural components, attention mechanisms, layer implementations, and specialized features across different Llama model versions.

For information about model loading and generation APIs, see [Model Loading and Generation](#6). For details about tokenization and input processing, see [Tokenization System](#4). For quantization and optimization techniques, see [Quantization and Optimization](#5).

## Core Transformer Architecture

The Llama models are built on a standard Transformer decoder architecture with several key innovations. The main implementation is found in the `Transformer` class, which orchestrates the entire model pipeline from token embeddings to output logits.

### Transformer Pipeline Architecture

```mermaid
graph TD
    Input["TransformerInput"] --> TokEmb["tok_embeddings<br/>(VocabParallelEmbedding)"]
    TokEmb --> VisionProj["vision_projection<br/>(ColumnParallelLinear)"]
    VisionProj --> Layer0["layers[0]<br/>(TransformerBlock)"]
    Layer0 --> Layer1["layers[1]<br/>(TransformerBlock)"]
    Layer1 --> LayerN["layers[n_layers-1]<br/>(TransformerBlock)"]
    LayerN --> Norm["norm<br/>(RMSNorm)"]
    Norm --> Output["output<br/>(ColumnParallelLinear)"]
    Output --> Result["TransformerOutput"]
    
    subgraph "Vision Integration"
        VisionEmb["vision_embeddings<br/>(VisionEmbeddings)"]
        VisionEmb --> VisionProj
    end
    
    subgraph "Position Encoding"
        FreqsCis["freqs_cis<br/>(precompute_freqs_cis)"]
        FreqsCis --> Layer0
        FreqsCis --> Layer1
        FreqsCis --> LayerN
    end
```

The `Transformer` class serves as the main model entry point, coordinating token embeddings, vision integration, positional encoding, and the transformer layer stack.

**Sources:** [models/llama4/model.py:337-427]()

### TransformerBlock Layer Structure

Each `TransformerBlock` implements the standard transformer decoder pattern with pre-normalization and residual connections:

```mermaid
graph TD
    Input["Input Tensor"] --> AttnNorm["attention_norm<br/>(RMSNorm)"]
    AttnNorm --> Attention["attention<br/>(Attention)"]
    Attention --> Add1["Residual Add"]
    Input --> Add1
    Add1 --> FFNNorm["ffn_norm<br/>(RMSNorm)"]
    FFNNorm --> FFN["feed_forward<br/>(FeedForward | MoE)"]
    FFN --> Add2["Residual Add"]
    Add1 --> Add2
    Add2 --> Output["Output Tensor"]
    
    subgraph "Conditional Components"
        MoECheck["MoE Layer?<br/>(interleave_moe_layer_step)"]
        MoECheck --> FeedForward["FeedForward"]
        MoECheck --> MoELayer["MoE"]
    end
    
    subgraph "Position Encoding Type"
        NopeCheck["NoPE Layer?<br/>(nope_layer_interval)"]
        NopeCheck --> RoPE["use_rope = True"]
        NopeCheck --> NoPE["use_rope = False"]
    end
```

The `TransformerBlock` dynamically configures attention and feed-forward components based on layer position and model arguments.

**Sources:** [models/llama4/model.py:251-335]()

## Attention Mechanism

The `Attention` class implements multi-head attention with several architectural innovations including Rotary Position Embedding (RoPE), Query-Key normalization, and temperature tuning.

### Attention Architecture Components

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Query Projection | `wq` (ColumnParallelLinear) | Projects input to query space |
| Key Projection | `wk` (ColumnParallelLinear) | Projects input to key space |
| Value Projection | `wv` (ColumnParallelLinear) | Projects input to value space |
| Output Projection | `wo` (RowParallelLinear) | Projects attention output back to model dimension |
| KV Cache | `cache_k`, `cache_v` | Stores past key-value pairs for efficient generation |
| Position Encoding | `apply_rotary_emb` | Applies rotary position embedding to queries and keys |
| Normalization | `rmsnorm` | Query-key normalization for stability |

### Attention Forward Pass Flow

```mermaid
graph TD
    InputX["x: Input Tensor"] --> WQ["wq(x): Query Projection"]
    InputX --> WK["wk(x): Key Projection"] 
    InputX --> WV["wv(x): Value Projection"]
    
    WQ --> ReshapeQ["Reshape to<br/>[bsz, seqlen, n_local_heads, head_dim]"]
    WK --> ReshapeK["Reshape to<br/>[bsz, seqlen, n_local_kv_heads, head_dim]"]
    WV --> ReshapeV["Reshape to<br/>[bsz, seqlen, n_local_kv_heads, head_dim]"]
    
    ReshapeQ --> RoPECheck{"use_rope?"}
    ReshapeK --> RoPECheck
    RoPECheck -->|Yes| RoPE["apply_rotary_emb(xq, xk, freqs_cis)"]
    RoPECheck -->|No| QKNormCheck{"use_qk_norm?"}
    RoPE --> QKNormCheck
    
    QKNormCheck -->|Yes| QKNorm["rmsnorm(xq), rmsnorm(xk)"]
    QKNormCheck -->|No| TempCheck{"attn_temperature_tuning?"}
    QKNorm --> TempCheck
    
    TempCheck -->|Yes| TempTune["Apply temperature scaling"]
    TempCheck -->|No| CacheUpdate["Update cache_k, cache_v"]
    TempTune --> CacheUpdate
    
    ReshapeV --> CacheUpdate
    CacheUpdate --> SDPA["F.scaled_dot_product_attention"]
    SDPA --> OutputProj["wo(attn_output)"]
    OutputProj --> Result["Attention Output"]
```

**Sources:** [models/llama4/model.py:102-249]()

### Rotary Position Embedding (RoPE)

RoPE is implemented through several key functions that enable relative position encoding:

```mermaid
graph LR
    subgraph "RoPE Implementation"
        PrecompFreqs["precompute_freqs_cis<br/>(dim, end, theta)"] --> ApplyScaling["apply_scaling<br/>(scale_factor, high_freq_factor)"]
        ApplyScaling --> FreqsCis["freqs_cis<br/>(Complex Tensor)"]
        FreqsCis --> ApplyRoPE["apply_rotary_emb<br/>(xq, xk, freqs_cis)"]
        ApplyRoPE --> RotatedQK["Rotated Query/Key Tensors"]
    end
    
    subgraph "Scaling Parameters"
        UseScaled["use_scaled_rope"] --> ScaleFactor["rope_scaling_factor"]
        UseScaled --> HighFreq["rope_high_freq_factor"]
        ScaleFactor --> ApplyScaling
        HighFreq --> ApplyScaling
    end
```

The RoPE implementation supports scaled RoPE for extended context lengths, with frequency scaling applied selectively based on wavelength ranges.

**Sources:** [models/llama4/model.py:44-100]()

## Layer Components

### RMSNorm Implementation

The `RMSNorm` class provides layer normalization without mean centering, using only the root mean square for normalization:

```python
def rmsnorm(x, eps):
    def _norm(y):
        return y * torch.rsqrt(y.pow(2).mean(-1, keepdim=True) + eps)
    return _norm(x.float()).type_as(x)
```

**Sources:** [models/llama4/model.py:27-42]()

### Feed-Forward Network Architecture

Each transformer block includes either a standard `FeedForward` network or a `MoE` (Mixture of Experts) layer, determined by the `interleave_moe_layer_step` parameter:

| Configuration | Layer Type | Implementation |
|---------------|------------|----------------|
| Standard Layer | `FeedForward` | SwiGLU activation with hidden dimension scaling |
| MoE Layer | `MoE` | Multiple expert networks with routing |

The hidden dimension calculation follows the standard transformer scaling:
- Base hidden dimension: `4 * args.dim`
- SwiGLU adjustment: `int(2 * hidden_dim / 3)`
- Multiplier scaling: `args.ffn_dim_multiplier * hidden_dim`
- Multiple alignment: Round to nearest `args.multiple_of`

**Sources:** [models/llama4/model.py:265-284]()

## Position Encoding Strategies

Llama 4 implements multiple position encoding strategies depending on layer configuration:

### NoPE (No Position Encoding) Layers

Certain layers can operate without position encoding when `nope_layer_interval` is specified:

```mermaid
graph TD
    LayerID["layer_id"] --> NopeCheck{"(layer_id + 1) % nope_layer_interval == 0"}
    NopeCheck -->|True| NopeLayer["is_nope_layer = True<br/>use_rope = False<br/>use_qk_norm = False"]
    NopeCheck -->|False| StandardLayer["is_nope_layer = False<br/>use_rope = True<br/>use_qk_norm = use_qk_norm"]
    
    NopeLayer --> TempTuning["attn_temperature_tuning<br/>Applied"]
    StandardLayer --> RoPE["apply_rotary_emb<br/>Applied"]
```

NoPE layers use attention temperature tuning instead of positional encoding, with scaling based on sequence position.

**Sources:** [models/llama4/model.py:258-262](), [models/llama4/model.py:220-230]()

### Chunked Attention for Long Context

The architecture supports chunked local attention for efficient long-context processing:

```python
def create_chunked_attention_mask(seq_len: int, attention_chunk_size: int, device: torch.device) -> torch.Tensor:
    block_pos = torch.abs(
        (torch.arange(seq_len).unsqueeze(0) // attention_chunk_size)
        - (torch.arange(seq_len).unsqueeze(1) // attention_chunk_size)
    )
    token_pos = torch.arange(seq_len).unsqueeze(0) - torch.arange(seq_len).unsqueeze(1)
    mask = (block_pos == 0) & (token_pos <= 0)
    return mask.to(device)
```

**Sources:** [models/llama4/model.py:431-438]()

## Multimodal Architecture

Llama 4 supports native multimodal processing through vision integration:

### Vision Integration Pipeline

```mermaid
graph TD
    subgraph "Vision Processing"
        VisionArgs["vision_args<br/>(VisionArgs)"] --> VisionEmb["vision_embeddings<br/>(VisionEmbeddings)"]
        VisionEmb --> VisionProj["vision_projection<br/>(ColumnParallelLinear)"]
    end
    
    subgraph "Token Processing"
        Tokens["tokens"] --> TokEmb["tok_embeddings<br/>(VocabParallelEmbedding)"]
    end
    
    subgraph "Multimodal Fusion"
        TokEmb --> Fusion["h * ~image_mask +<br/>h_image * image_mask"]
        VisionProj --> Fusion
        ImageMask["image_embedding.mask"] --> Fusion
    end
    
    Fusion --> TransformerLayers["Transformer Layers"]
```

The vision system processes images through a separate encoder and projects the embeddings to the text model dimension before fusion.

**Sources:** [models/llama4/model.py:362-374](), [models/llama4/model.py:400-403]()

## Model Configuration

The `ModelArgs` class defines all architectural parameters:

### Core Architecture Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `dim` | int | Model dimension |
| `n_layers` | int | Number of transformer layers |
| `n_heads` | int | Number of attention heads |
| `n_kv_heads` | Optional[int] | Number of key-value heads (for GQA) |
| `vocab_size` | int | Vocabulary size |
| `max_seq_len` | int | Maximum sequence length |

### Advanced Features

| Parameter | Type | Purpose |
|-----------|------|---------|
| `nope_layer_interval` | Optional[int] | Interval for NoPE layers |
| `attention_chunk_size` | Optional[int] | Chunk size for local attention |
| `attn_temperature_tuning` | bool | Enable temperature tuning |
| `use_qk_norm` | bool | Enable query-key normalization |
| `vision_args` | Optional[VisionArgs] | Multimodal vision configuration |
| `moe_args` | Optional[MoEArgs] | Mixture of Experts configuration |

**Sources:** [models/llama4/args.py:58-110]()

---

