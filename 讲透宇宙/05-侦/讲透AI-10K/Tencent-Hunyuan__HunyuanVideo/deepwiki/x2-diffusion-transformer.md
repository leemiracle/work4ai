<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · extra page Diffusion Transformer · fetched 2026-11-19 -->

# Diffusion Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/modules/attenion.py](hyvideo/modules/attenion.py)
- [hyvideo/modules/models.py](hyvideo/modules/models.py)
- [tests/test_attention.py](tests/test_attention.py)

</details>



## Purpose and Scope

This document details the Diffusion Transformer architecture used in HunyuanVideo for video generation. The transformer serves as the core denoising model that operates in the latent space, iteratively refining noisy latent representations into clean video latents guided by text embeddings and timestep information.

For information about the complete video generation pipeline that orchestrates this transformer with other components, see [Pipeline Flow](#2.2). For details on how text inputs are prepared before reaching the transformer, see [Text Encoders](#2.1.2). For information on how latent representations are converted to/from pixel space, see [3D VAE](#2.1.1).

## Architecture Overview

The `HYVideoDiffusionTransformer` class implements a "Dual-stream to Single-stream" hybrid architecture inspired by Flux.1 and SD3's MMDiT design. The transformer processes video and text tokens through two distinct phases:

1. **Dual-Stream Phase**: 20 `MMDoubleStreamBlock` layers process video tokens and text tokens in separate streams with independent attention and MLP operations
2. **Single-Stream Phase**: 40 `MMSingleStreamBlock` layers process concatenated video+text tokens in a unified stream

This design enables each modality to learn appropriate representations independently before fusing them for multimodal reasoning.

### Model Class Hierarchy

```mermaid
graph TB
    subgraph "Main Transformer"
        HYVideo["HYVideoDiffusionTransformer<br/>(ModelMixin, ConfigMixin)<br/>models.py:396-736"]
    end
    
    subgraph "Embedding Layers"
        PatchEmbed["PatchEmbed<br/>Video → Tokens<br/>embed_layers.py"]
        TextProj["Text Projection<br/>SingleTokenRefiner or TextProjection<br/>token_refiner.py / embed_layers.py"]
        TimeEmb["TimestepEmbedder<br/>Timestep → Embedding<br/>embed_layers.py"]
        VecEmb["MLPEmbedder<br/>Text States → Vec<br/>mlp_layers.py"]
        GuidEmb["GuidanceEmbedder<br/>Optional for distillation<br/>embed_layers.py"]
    end
    
    subgraph "Transformer Blocks"
        DoubleBlocks["20x MMDoubleStreamBlock<br/>models.py:21-253<br/>Separate img/txt processing"]
        SingleBlocks["40x MMSingleStreamBlock<br/>models.py:255-394<br/>Concatenated processing"]
    end
    
    subgraph "Output Layer"
        FinalLayer["FinalLayer<br/>Latent → Unpatchified Output<br/>mlp_layers.py"]
    end
    
    HYVideo --> PatchEmbed
    HYVideo --> TextProj
    HYVideo --> TimeEmb
    HYVideo --> VecEmb
    HYVideo --> GuidEmb
    HYVideo --> DoubleBlocks
    HYVideo --> SingleBlocks
    HYVideo --> FinalLayer
```

**Sources**: [hyvideo/modules/models.py:396-736]()

## Configuration Variants

The transformer supports two model configurations defined in `HUNYUAN_VIDEO_CONFIG`:

| Configuration | Double Blocks | Single Blocks | Hidden Size | Attention Heads | MLP Ratio | Guidance Embed |
|---------------|---------------|---------------|-------------|-----------------|-----------|----------------|
| HYVideo-T/2 | 20 | 40 | 3072 | 24 | 4.0 | False |
| HYVideo-T/2-cfgdistill | 20 | 40 | 3072 | 24 | 4.0 | True |

The `cfgdistill` variant includes a `GuidanceEmbedder` for classifier-free guidance distillation, allowing guidance scale to be modulated as an input parameter rather than requiring dual forward passes.

**Sources**: [hyvideo/modules/models.py:742-760]()

## Dual-Stream Phase: MMDoubleStreamBlock

### Block Architecture

The `MMDoubleStreamBlock` processes image tokens and text tokens through separate attention and MLP pathways, each with independent modulation. This separation allows each modality to maintain distinct representation characteristics.

```mermaid
graph TB
    subgraph "MMDoubleStreamBlock Structure"
        Input["Input:<br/>img [B, L_img, D]<br/>txt [B, L_txt, D]<br/>vec [B, D]"]
        
        subgraph "Image Stream"
            ImgMod1["img_mod (ModulateDiT)<br/>→ 6 factors<br/>models.py:48-53"]
            ImgNorm1["img_norm1 (LayerNorm)<br/>models.py:54-56"]
            ImgQKV["img_attn_qkv (Linear)<br/>D → 3D<br/>models.py:58-60"]
            ImgQNorm["img_attn_q_norm<br/>img_attn_k_norm<br/>models.py:62-71"]
            ImgProj["img_attn_proj (Linear)<br/>D → D<br/>models.py:72-74"]
            ImgNorm2["img_norm2 (LayerNorm)<br/>models.py:76-78"]
            ImgMLP["img_mlp (MLP)<br/>models.py:79-85"]
        end
        
        subgraph "Text Stream"
            TxtMod1["txt_mod (ModulateDiT)<br/>→ 6 factors<br/>models.py:87-92"]
            TxtNorm1["txt_norm1 (LayerNorm)<br/>models.py:93-95"]
            TxtQKV["txt_attn_qkv (Linear)<br/>D → 3D<br/>models.py:97-99"]
            TxtQNorm["txt_attn_q_norm<br/>txt_attn_k_norm<br/>models.py:100-109"]
            TxtProj["txt_attn_proj (Linear)<br/>D → D<br/>models.py:110-112"]
            TxtNorm2["txt_norm2 (LayerNorm)<br/>models.py:114-116"]
            TxtMLP["txt_mlp (MLP)<br/>models.py:117-123"]
        end
        
        subgraph "Joint Attention"
            ConcatQKV["Concatenate<br/>q = [img_q; txt_q]<br/>k = [img_k; txt_k]<br/>v = [img_v; txt_v]<br/>models.py:195-197"]
            Attn["attention() or parallel_attention()<br/>Flash Attention<br/>models.py:203-225"]
            Split["Split Result<br/>img_attn, txt_attn<br/>models.py:228"]
        end
        
        Output["Output:<br/>img [B, L_img, D]<br/>txt [B, L_txt, D]"]
    end
    
    Input --> ImgMod1
    Input --> TxtMod1
    
    ImgMod1 --> ImgNorm1
    ImgNorm1 --> ImgQKV
    ImgQKV --> ImgQNorm
    ImgQNorm --> ConcatQKV
    
    TxtMod1 --> TxtNorm1
    TxtNorm1 --> TxtQKV
    TxtQKV --> TxtQNorm
    TxtQNorm --> ConcatQKV
    
    ConcatQKV --> Attn
    Attn --> Split
    
    Split --> ImgProj
    ImgProj --> ImgNorm2
    ImgNorm2 --> ImgMLP
    ImgMLP --> Output
    
    Split --> TxtProj
    TxtProj --> TxtNorm2
    TxtNorm2 --> TxtMLP
    TxtMLP --> Output
```

**Sources**: [hyvideo/modules/models.py:21-253]()

### Modulation Mechanism

Each stream uses a `ModulateDiT` layer that produces 6 modulation factors from the conditioning vector `vec`:

- **shift_1, scale_1, gate_1**: Modulate pre-attention normalization and gate attention output
- **shift_2, scale_2, gate_2**: Modulate pre-MLP normalization and gate MLP output

The modulation follows the formula: `output = modulate(norm(x), shift, scale) = norm(x) * (1 + scale) + shift`, with gated residual connections via `apply_gate(x, gate) = x * gate.sigmoid()`.

**Sources**: [hyvideo/modules/models.py:143-158](), [hyvideo/modules/modulate_layers.py]()

### Attention Computation

The block computes joint attention over concatenated image and text tokens:

1. Generate Q, K, V for both streams independently
2. Apply QK normalization (RMSNorm by default)
3. Apply RoPE (Rotary Position Embeddings) to image tokens only
4. Concatenate: `[img_q; txt_q]`, `[img_k; txt_k]`, `[img_v; txt_v]`
5. Compute attention using flash attention with variable sequence lengths
6. Split output back into image and text components

The attention uses cumulative sequence length indexing (`cu_seqlens_q`, `cu_seqlens_kv`) to handle variable-length text sequences efficiently within batches.

**Sources**: [hyvideo/modules/models.py:160-228](), [hyvideo/modules/attenion.py:60-176]()

## Single-Stream Phase: MMSingleStreamBlock

### Block Architecture

The `MMSingleStreamBlock` processes concatenated video+text tokens through a single unified stream. It uses a parallel computation design where QKV projection and MLP input are computed simultaneously, then attention and MLP outputs are concatenated before the final projection.

```mermaid
graph TB
    subgraph "MMSingleStreamBlock Structure"
        Input["Input:<br/>x [B, L_img + L_txt, D]<br/>vec [B, D]<br/>txt_len"]
        
        Mod["modulation (ModulateDiT)<br/>→ 3 factors (shift, scale, gate)<br/>models.py:312-317"]
        PreNorm["pre_norm (LayerNorm)<br/>models.py:307-309"]
        Modulate["modulate(norm(x), shift, scale)<br/>models.py:338"]
        
        Linear1["linear1 (Linear)<br/>D → 3D + mlp_hidden_dim<br/>models.py:287-289"]
        
        Split["Split into:<br/>qkv [B, L, 3D]<br/>mlp [B, L, mlp_hidden_dim]<br/>models.py:339-341"]
        
        subgraph "Attention Path"
            QKV["Reshape QKV<br/>→ q, k, v [B, L, H, D//H]<br/>models.py:343"]
            QKNorm["q_norm, k_norm<br/>models.py:346-347"]
            RoPE["Apply RoPE to img tokens<br/>txt tokens unchanged<br/>models.py:350-359"]
            Attn["attention() or parallel_attention()<br/>models.py:367-389"]
        end
        
        subgraph "MLP Path"
            MLPAct["mlp_act (GELU_TANH)<br/>models.py:311, 392"]
        end
        
        Concat["Concatenate<br/>[attn_out; mlp_out]<br/>models.py:392"]
        Linear2["linear2 (Linear)<br/>(D + mlp_hidden_dim) → D<br/>models.py:291-293"]
        Gate["apply_gate(output, gate)<br/>models.py:393"]
        Residual["x + gated_output<br/>models.py:393"]
        
        Output["Output: x [B, L_img + L_txt, D]"]
    end
    
    Input --> Mod
    Input --> PreNorm
    Mod --> Modulate
    PreNorm --> Modulate
    Modulate --> Linear1
    
    Linear1 --> Split
    Split --> QKV
    Split --> MLPAct
    
    QKV --> QKNorm
    QKNorm --> RoPE
    RoPE --> Attn
    
    Attn --> Concat
    MLPAct --> Concat
    Concat --> Linear2
    Linear2 --> Gate
    Gate --> Residual
    Residual --> Output
```

**Sources**: [hyvideo/modules/models.py:255-394]()

### Parallel Linear Projection Design

The block uses two linear layers (`linear1` and `linear2`) to implement parallel computation:

- **linear1**: Projects hidden states to `3 * hidden_size + mlp_hidden_dim`, simultaneously computing QKV and MLP input
- **linear2**: Projects concatenated attention output and MLP output back to `hidden_size`

This design reduces memory access compared to sequential computation and is described in the DiT paper (arXiv:2302.05442).

**Sources**: [hyvideo/modules/models.py:287-293]()

### RoPE Application Strategy

Within single-stream blocks, RoPE (Rotary Position Embeddings) is applied only to image tokens, not text tokens:

1. Split Q and K into image and text portions: `img_q = q[:, :-txt_len]`, `txt_q = q[:, -txt_len:]`
2. Apply `apply_rotary_emb()` to image Q and K
3. Concatenate back: `q = [img_q; txt_q]`, `k = [img_k; txt_k]`

This preserves spatial-temporal positional information for video tokens while allowing text tokens to remain position-invariant.

**Sources**: [hyvideo/modules/models.py:350-359](), [hyvideo/modules/posemb_layers.py]()

## Attention Mechanisms

### Flash Attention with Variable Sequence Lengths

The transformer uses Flash Attention v2 for efficient attention computation with support for variable-length text sequences within batches. The `attention()` function in [hyvideo/modules/attenion.py:60-176]() supports three modes:

| Mode | Implementation | Use Case |
|------|----------------|----------|
| `flash` | `flash_attn_varlen_func` | Default, most efficient |
| `torch` | `F.scaled_dot_product_attention` | Fallback for compatibility |
| `vanilla` | Manual softmax computation | Debugging and testing |

### Cumulative Sequence Length Indexing

Flash attention uses cumulative sequence length arrays (`cu_seqlens_q`, `cu_seqlens_kv`) to index variable-length sequences within a batch:

```mermaid
graph LR
    subgraph "Batch Layout"
        B1["Batch 1:<br/>img tokens [L_img]<br/>txt tokens [L_txt1]<br/>padding [P1]"]
        B2["Batch 2:<br/>img tokens [L_img]<br/>txt tokens [L_txt2]<br/>padding [P2]"]
    end
    
    subgraph "cu_seqlens Computation"
        Compute["get_cu_seqlens(text_mask, img_len)<br/>attenion.py:34-57"]
        Array["cu_seqlens = [0, L_img+L_txt1, 2*L_img+L_txt2, ...]<br/>Marks actual sequence boundaries"]
    end
    
    B1 --> Compute
    B2 --> Compute
    Compute --> Array
```

The `get_cu_seqlens()` function computes cumulative sequence lengths by summing image length and actual text length (excluding padding) for each batch element. This allows flash attention to skip padding tokens efficiently.

**Sources**: [hyvideo/modules/attenion.py:34-57]()

### Parallel Attention with xDiT

For multi-GPU inference, the transformer supports sequence parallel attention via xDiT's `xFuserLongContextAttention`. The `parallel_attention()` function in [hyvideo/modules/attenion.py:178-231]() implements hybrid attention:

1. **Image + Text Joint Attention**: Processed by `xFuserLongContextAttention` with `joint_strategy="rear"` to append text tokens
2. **Padding Tokens**: Processed separately by `_flash_attn_forward` since padding doesn't need sequence parallelism

This hybrid approach maximizes efficiency by applying expensive sequence parallel communication only to actual content tokens.

**Sources**: [hyvideo/modules/attenion.py:178-231](), [tests/test_attention.py:44-175]()

## Embedding Layers

### Input Embeddings

The transformer processes three types of inputs, each with dedicated embedding layers:

```mermaid
graph LR
    subgraph "Input Embeddings"
        Video["Video Latent<br/>[B, C, T, H, W]"]
        Text["Text States<br/>[B, L, D_text]"]
        Time["Timestep t<br/>[B]"]
        TextVec["Text States 2<br/>[B, D_text2]"]
        Guidance["Guidance Scale<br/>[B] (optional)"]
    end
    
    subgraph "Embedding Layers"
        ImgIn["img_in: PatchEmbed<br/>Conv3D(C, D, kernel=patch_size)<br/>models.py:502-504"]
        TxtIn["txt_in: SingleTokenRefiner or TextProjection<br/>models.py:507-521"]
        TimeIn["time_in: TimestepEmbedder<br/>Sinusoidal + MLP<br/>models.py:524-526"]
        VecIn["vector_in: MLPEmbedder<br/>Linear + SiLU + Linear<br/>models.py:529-531"]
        GuidIn["guidance_in: TimestepEmbedder (optional)<br/>models.py:534-540"]
    end
    
    subgraph "Conditioning Vector"
        Vec["vec = time_in(t) + vector_in(text_states_2)<br/>[+ guidance_in(guidance)]<br/>models.py:618-631"]
    end
    
    Video --> ImgIn
    Text --> TxtIn
    Time --> TimeIn
    TextVec --> VecIn
    Guidance --> GuidIn
    
    TimeIn --> Vec
    VecIn --> Vec
    GuidIn --> Vec
```

**Sources**: [hyvideo/modules/models.py:502-540](), [hyvideo/modules/models.py:618-631]()

### PatchEmbed: Video Tokenization

The `PatchEmbed` layer converts video latents into tokens using 3D convolution with stride equal to `patch_size = [1, 2, 2]`:

- **Input**: `[B, C=4, T, H, W]` latent video
- **Operation**: `Conv3d(in_channels=4, out_channels=3072, kernel_size=[1,2,2], stride=[1,2,2])`
- **Output**: `[B, (T/1)*(H/2)*(W/2), 3072]` flattened tokens

This produces one token per patch, reducing spatial resolution by 2× while maintaining temporal resolution.

**Sources**: [hyvideo/modules/embed_layers.py](), [hyvideo/modules/models.py:502-504]()

### Text Projection: SingleTokenRefiner vs Linear

The transformer supports two text projection strategies controlled by `text_projection` parameter:

1. **`linear`** ([hyvideo/modules/embed_layers.py]()): Simple linear projection with SiLU activation
2. **`single_refiner`** ([hyvideo/modules/token_refiner.py]()): Bidirectional token refiner with 2 transformer layers

The `SingleTokenRefiner` enhances text features through bidirectional self-attention, compensating for the causal (unidirectional) attention of the MLLM text encoder. This design is inspired by the LI-DiT paper (arXiv:2406.11831).

**Sources**: [hyvideo/modules/models.py:507-521](), [hyvideo/modules/token_refiner.py]()

### TimestepEmbedder: Sinusoidal Encoding

The `TimestepEmbedder` converts scalar timesteps into high-dimensional embeddings:

1. **Sinusoidal Encoding**: Projects timestep to `hidden_size` dimensions using frequency-based features
2. **MLP**: Two-layer MLP with SiLU activation refines the embedding

This follows the diffusion model convention where timesteps are normalized to [0, 1000] and embedded into the model's hidden space.

**Sources**: [hyvideo/modules/embed_layers.py](), [hyvideo/modules/models.py:524-526]()

## Forward Pass Data Flow

The complete forward pass through the transformer follows this sequence:

```mermaid
graph TD
    Input["Input:<br/>x [B, C, T, H, W]<br/>t [B]<br/>text_states [B, L, D1]<br/>text_states_2 [B, D2]<br/>freqs_cos, freqs_sin<br/>guidance [B] (optional)"]
    
    EmbedImg["img = img_in(x)<br/>[B, L_img, D]<br/>models.py:634"]
    EmbedTxt["txt = txt_in(text_states, t, mask)<br/>[B, L_txt, D]<br/>models.py:635-642"]
    ComputeVec["vec = time_in(t) + vector_in(text_states_2)<br/>[+ guidance_in(guidance)]<br/>models.py:618-631"]
    ComputeCU["cu_seqlens_q = get_cu_seqlens(text_mask, img_seq_len)<br/>models.py:648"]
    
    DoubleLoop["for block in double_blocks:<br/>  img, txt = block(img, txt, vec, cu_seqlens, freqs_cis)<br/>models.py:655-667"]
    
    Concat["x = cat([img, txt], dim=1)<br/>models.py:670"]
    
    SingleLoop["for block in single_blocks:<br/>  x = block(x, vec, txt_len, cu_seqlens, freqs_cis)<br/>models.py:672-684"]
    
    ExtractImg["img = x[:, :img_seq_len]<br/>models.py:686"]
    
    Final["img = final_layer(img, vec)<br/>models.py:689"]
    
    Unpatch["img = unpatchify(img, t, h, w)<br/>→ [B, C, T, H, W]<br/>models.py:691"]
    
    Output["Output: [B, C, T, H, W]"]
    
    Input --> EmbedImg
    Input --> EmbedTxt
    Input --> ComputeVec
    Input --> ComputeCU
    
    EmbedImg --> DoubleLoop
    EmbedTxt --> DoubleLoop
    ComputeVec --> DoubleLoop
    ComputeCU --> DoubleLoop
    
    DoubleLoop --> Concat
    Concat --> SingleLoop
    ComputeVec --> SingleLoop
    ComputeCU --> SingleLoop
    
    SingleLoop --> ExtractImg
    ExtractImg --> Final
    ComputeVec --> Final
    Final --> Unpatch
    Unpatch --> Output
```

**Sources**: [hyvideo/modules/models.py:595-696]()

## RoPE (Rotary Position Embeddings)

The transformer uses RoPE to encode spatial-temporal positions. The `rope_dim_list = [16, 56, 56]` splits the head dimension (128) into three components for temporal (T), height (H), and width (W) positions.

### Frequency Computation

Rotary frequencies are pre-computed for the video dimensions and passed to the transformer as `freqs_cos` and `freqs_sin`. The `apply_rotary_emb()` function applies these frequencies to Q and K tensors:

- **Input**: `q, k [B, L, H, 128]`, `freqs_cis = (freqs_cos, freqs_sin)`
- **Operation**: Rotate pairs of dimensions using complex number rotation
- **Output**: `q, k` with positional information encoded

RoPE is applied only to image tokens in both dual-stream and single-stream blocks, preserving spatial-temporal structure while allowing text tokens to remain position-agnostic.

**Sources**: [hyvideo/modules/posemb_layers.py](), [hyvideo/modules/models.py:174-179](), [hyvideo/modules/models.py:350-359]()

## FinalLayer and Unpatchify

### FinalLayer

The `FinalLayer` converts transformer outputs back to patch space with modulation:

1. **Modulation**: Applies shift and scale from conditioning vector
2. **Linear Projection**: Projects from `hidden_size` to `patch_size[0] * patch_size[1] * patch_size[2] * out_channels`
3. **Gate**: Applies sigmoid gating before residual connection

**Sources**: [hyvideo/modules/mlp_layers.py](), [hyvideo/modules/models.py:575-581](), [hyvideo/modules/models.py:689]()

### Unpatchify

The `unpatchify()` method reshapes flattened patch tokens back into video format:

- **Input**: `[B, T*H*W, patch_size[0]*patch_size[1]*patch_size[2]*C]`
- **Reshape**: `[B, T, H, W, C, pt, ph, pw]`
- **Rearrange**: `einsum('nthwcopq->nctohpwq')`
- **Output**: `[B, C, T*pt, H*ph, W*pw]`

This reconstructs the full-resolution latent video from patch-based tokens.

**Sources**: [hyvideo/modules/models.py:697-710]()

## Memory and Performance Characteristics

### Parameter Count

The model architecture breakdown:

| Component | Parameters | Notes |
|-----------|------------|-------|
| Double Blocks (20×) | ~8.6B | Separate img/txt QKV, proj, MLP |
| Single Blocks (40×) | ~4.5B | Parallel linear layers |
| Embeddings | ~0.1B | PatchEmbed, text projection, timestep |
| **Total** | **~13.1B** | Largest open-source video model |

Use `params_count()` method to compute exact parameter counts for different configurations.

**Sources**: [hyvideo/modules/models.py:712-735]()

### Memory Footprint

For 720p×1280×129f generation:
- **Model Weights**: ~52GB (BF16) or ~26GB (FP8 quantized)
- **Activation Memory**: ~8GB (depends on batch size and sequence length)
- **Attention Memory**: Flash attention reduces from O(n²) to O(n) for sequence length n

The transformer supports multiple memory optimization techniques documented in [Memory Optimization Techniques](#5.3).

**Sources**: [README.md:221-234]()

---

