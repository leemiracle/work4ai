<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 7 Model Architecture · fetched 2026-11-12 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- wan/modules/__init__.py
- wan/modules/model_dora_lightx2v.py

</details>



This document provides a comprehensive technical overview of the neural network architecture underlying Wan-Alpha. It covers the core diffusion transformer model, its components, and how they interact to generate RGBA videos. For detailed information about specific subsystems, see:
- Base model specifications and variants: [Base Models](#7.1)
- Text encoding system: [Text Encoder (T5)](#7.2)
- Separate RGB and Alpha decoding: [Dual-VAE Architecture](#7.3)
- Low-rank adaptation layers: [LoRA Adapters](#7.4)
- Attention mechanism implementations: [Attention Mechanisms](#7.5)
- Image conditioning system: [CLIP Integration](#7.6)

## Overview

Wan-Alpha's architecture is built on a Diffusion Transformer (DiT) backbone that processes video latents through a series of attention blocks. The model supports multiple modes of operation including text-to-video (`t2v`), image-to-video (`i2v`), first-last-frame-to-video (`flf2v`), and video-assisted composition editing (`vace`).

The primary model class is `WanModel_dora_lightx2v`, which implements a 14-billion parameter transformer with support for:
- 3D patch-based video embedding
- Rotary positional embeddings (RoPE) for spatial-temporal awareness
- Self-attention and cross-attention mechanisms
- Adaptive layer normalization with timestep conditioning
- LoRA and DoRA adaptation for specialized tasks

### High-Level Architecture Flow

```mermaid
graph TB
    INPUT["Input Video Latents<br/>[C_in, F, H, W]"]
    PROMPT["Text Prompt<br/>Natural Language"]
    TIMESTEP["Diffusion Timestep<br/>t ∈ [0,1000]"]
    
    T5["T5EncoderModel<br/>UMT5-XXL<br/>text_dim=4096"]
    PATCH["PatchEmbedding<br/>Conv3d<br/>patch_size=(1,2,2)"]
    TIME_EMB["TimeEmbedding<br/>SinusoidalEmbedding<br/>freq_dim=256"]
    TEXT_EMB["TextEmbedding<br/>MLP: 4096→2048"]
    
    BLOCKS["WanAttentionBlock × 32<br/>dim=2048, num_heads=16"]
    SELF_ATTN["WanSelfAttention<br/>with RoPE"]
    CROSS_ATTN["WanT2VCrossAttention<br/>or WanI2VCrossAttention"]
    FFN["FeedForward<br/>2048→8192→2048"]
    
    HEAD["Head<br/>Unpatchify + Linear"]
    OUTPUT["Output Latents<br/>[C_out, F, H/8, W/8]"]
    
    VAE_RGB["VAE RGB Decoder"]
    VAE_ALPHA["VAE Alpha Decoder"]
    RGBA["RGBA Video<br/>4 channels"]
    
    INPUT --> PATCH
    PROMPT --> T5
    T5 --> TEXT_EMB
    TIMESTEP --> TIME_EMB
    
    PATCH --> BLOCKS
    TEXT_EMB --> BLOCKS
    TIME_EMB --> BLOCKS
    
    BLOCKS --> SELF_ATTN
    SELF_ATTN --> CROSS_ATTN
    CROSS_ATTN --> FFN
    FFN --> BLOCKS
    
    BLOCKS --> HEAD
    HEAD --> OUTPUT
    
    OUTPUT --> VAE_RGB
    OUTPUT --> VAE_ALPHA
    VAE_RGB --> RGBA
    VAE_ALPHA --> RGBA
```

**Sources:** [wan/modules/model_dora_lightx2v.py:374-564]()

## Core Model Class: WanModel_dora_lightx2v

The `WanModel_dora_lightx2v` class [wan/modules/model_dora_lightx2v.py:374-704]() is the central diffusion model implementation. It inherits from `ModelMixin` and `ConfigMixin` to provide compatibility with the diffusers library ecosystem.

### Model Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_type` | `'t2v'` | Model variant: `'t2v'`, `'i2v'`, `'flf2v'`, or `'vace'` |
| `patch_size` | `(1, 2, 2)` | 3D patch dimensions (temporal, height, width) |
| `text_len` | `512` | Fixed text embedding sequence length |
| `in_dim` | `16` | Input latent channels |
| `dim` | `2048` | Hidden dimension of transformer |
| `ffn_dim` | `8192` | Feed-forward network intermediate dimension |
| `freq_dim` | `256` | Timestep embedding dimension |
| `text_dim` | `4096` | Input text embedding dimension (from T5) |
| `out_dim` | `16` | Output latent channels |
| `num_heads` | `16` | Number of attention heads |
| `num_layers` | `32` | Number of transformer blocks |
| `window_size` | `(-1, -1)` | Attention window size (-1 = global) |
| `qk_norm` | `True` | Enable query/key normalization |
| `cross_attn_norm` | `True` | Enable cross-attention normalization |
| `eps` | `1e-6` | Numerical stability epsilon |

**Sources:** [wan/modules/model_dora_lightx2v.py:385-435]()

### Model Variants

The model supports four operational modes specified by `model_type`:

```mermaid
graph LR
    subgraph "Model Variants"
        T2V["t2v<br/>Text-to-Video<br/>Text → Video"]
        I2V["i2v<br/>Image-to-Video<br/>Image + Text → Video"]
        FLF2V["flf2v<br/>First-Last-Frame<br/>2 Frames + Text → Video"]
        VACE["vace<br/>Video-Assisted<br/>Composition Editing"]
    end
    
    T2V --> CROSS_T2V["WanT2VCrossAttention"]
    I2V --> CROSS_I2V["WanI2VCrossAttention"]
    FLF2V --> CROSS_I2V
    VACE --> CROSS_T2V
    
    I2V --> IMG_EMB["img_emb: MLPProj<br/>CLIP 1280→2048"]
    FLF2V --> IMG_EMB_POS["img_emb: MLPProj<br/>+ positional embedding"]
```

**Sources:** [wan/modules/model_dora_lightx2v.py:439-440, 469, 489-490]()

## Embedding Layers

### Patch Embedding

Video latents are converted to tokens using 3D convolution with kernel size and stride equal to `patch_size`:

```python
# wan/modules/model_dora_lightx2v.py:458-459
self.patch_embedding = nn.Conv3d(
    in_dim, dim, kernel_size=patch_size, stride=patch_size)
```

For the default configuration with `patch_size=(1, 2, 2)`:
- Temporal dimension: no change (1x downsampling)
- Spatial dimensions: 2x downsampling each
- Input `[16, F, H, W]` → Output `[2048, F, H/2, W/2]`

After patching, the spatial-temporal dimensions are flattened into a sequence of tokens.

**Sources:** [wan/modules/model_dora_lightx2v.py:458-459, 606-615]()

### Text Embedding

Text features from T5 (dimension 4096) are projected to the model's hidden dimension (2048) through a two-layer MLP with GELU activation:

```python
# wan/modules/model_dora_lightx2v.py:460-462
self.text_embedding = nn.Sequential(
    nn.Linear(text_dim, dim), nn.GELU(approximate='tanh'),
    nn.Linear(dim, dim))
```

**Sources:** [wan/modules/model_dora_lightx2v.py:460-462, 626-631]()

### Time Embedding

Diffusion timesteps are encoded using sinusoidal embeddings [wan/modules/model_dora_lightx2v.py:20-30]() and processed through two MLPs:

1. **Time Embedding MLP**: Maps sinusoidal features to hidden dimension
2. **Time Projection MLP**: Expands to 6× hidden dimension for adaptive normalization

```mermaid
graph LR
    T["Timestep t<br/>scalar"]
    SIN["sinusoidal_embedding_1d<br/>256-dim"]
    EMB["time_embedding<br/>Linear-SiLU-Linear<br/>256→2048"]
    PROJ["time_projection<br/>SiLU-Linear<br/>2048→12288"]
    UNFLATTEN["unflatten<br/>[B, 6, 2048]"]
    
    T --> SIN
    SIN --> EMB
    EMB --> PROJ
    PROJ --> UNFLATTEN
    
    UNFLATTEN --> MOD["Modulation Parameters<br/>for AdaLN"]
```

The 6 modulation parameters control adaptive layer normalization (AdaLN) within each attention block.

**Sources:** [wan/modules/model_dora_lightx2v.py:464-466, 618-622]()

## Transformer Blocks

The model consists of 32 `WanAttentionBlock` layers [wan/modules/model_dora_lightx2v.py:470-474](). Each block contains:

```mermaid
graph TB
    INPUT["x: Input Features<br/>[B, L, 2048]"]
    E["e: Time Modulation<br/>[B, 6, 2048]"]
    
    subgraph "WanAttentionBlock"
        NORM1["LayerNorm<br/>+ AdaLN modulation"]
        SELF["WanSelfAttention<br/>with RoPE"]
        GATE1["× modulation[2]"]
        ADD1["Residual Add"]
        
        NORM3["LayerNorm<br/>optional"]
        CROSS["Cross-Attention<br/>T2V or I2V variant"]
        
        NORM2["LayerNorm<br/>+ AdaLN modulation"]
        MLP["FFN: 2048→8192→2048<br/>Linear-GELU-Linear"]
        GATE2["× modulation[5]"]
        ADD2["Residual Add"]
    end
    
    OUTPUT["Output Features<br/>[B, L, 2048]"]
    
    INPUT --> NORM1
    E --> NORM1
    NORM1 --> SELF
    SELF --> GATE1
    E --> GATE1
    INPUT --> ADD1
    GATE1 --> ADD1
    
    ADD1 --> NORM3
    NORM3 --> CROSS
    ADD1 --> ADD2
    
    CROSS --> NORM2
    E --> NORM2
    NORM2 --> MLP
    MLP --> GATE2
    E --> GATE2
    GATE2 --> ADD2
    
    ADD2 --> OUTPUT
```

### Adaptive Layer Normalization (AdaLN)

The time embedding provides 6 modulation parameters per block [wan/modules/model_dora_lightx2v.py:278-279]():

```python
e = (self.modulation + e).chunk(6, dim=1)
# e[0], e[1]: shift and scale for self-attention input
# e[2]: gate for self-attention output
# e[3], e[4]: shift and scale for FFN input
# e[5]: gate for FFN output
```

This allows the model to adapt its behavior based on the diffusion timestep.

**Sources:** [wan/modules/model_dora_lightx2v.py:240-319]()

## Rotary Positional Embeddings (RoPE)

The model uses 3D RoPE to encode spatial-temporal positions without learned positional embeddings. RoPE parameters are computed once during initialization:

```python
# wan/modules/model_dora_lightx2v.py:482-487
d = dim // num_heads  # 128 per head
self.freqs = torch.cat([
    rope_params(1024, d - 4 * (d // 6)),  # temporal frequency
    rope_params(1024, 2 * (d // 6)),       # height frequency
    rope_params(1024, 2 * (d // 6))        # width frequency
], dim=1)
```

The frequencies are split into three components for frame (F), height (H), and width (W) dimensions, enabling the model to understand 3D structure.

During attention computation, `rope_apply` [wan/modules/model_dora_lightx2v.py:45-72]() applies rotations to query and key vectors based on their positions in the 3D grid.

**Sources:** [wan/modules/model_dora_lightx2v.py:34-72, 482-487]()

## LoRA and DoRA Integration

### LightX2V LoRA Loading

The model supports loading LightX2V LoRA weights for inference acceleration:

```python
# wan/modules/model_dora_lightx2v.py:495-498
def load_lightx2v_lora(self, lora_path):
    lora_wrapper = WanLoraWrapper(self)
    lora_name = lora_wrapper.load_lora(lora_path)
    lora_wrapper.apply_lora(lora_name, 1.0)
```

The `WanLoraWrapper` class [wan/modules/lightx2v_lora_adapter.py]() handles LoRA parameter injection.

**Sources:** [wan/modules/model_dora_lightx2v.py:495-498]()

### DoRA (Weight-Decomposed Low-Rank Adaptation)

DoRA extends LoRA by decomposing weight updates into magnitude and direction components. The `load_dora` method [wan/modules/model_dora_lightx2v.py:500-563]() implements this:

```mermaid
graph TB
    ORIGINAL["Original Weight<br/>W"]
    LORA_A["LoRA Matrix A<br/>low-rank"]
    LORA_B["LoRA Matrix B<br/>low-rank"]
    MAG["Magnitude Vector<br/>m"]
    
    DELTA["ΔW = α × B × A"]
    UPDATED["W' = W + ΔW"]
    NORM["||W'||<br/>Compute norm"]
    FINAL["W_final = (m / ||W'||) × W'"]
    
    ORIGINAL --> UPDATED
    LORA_A --> DELTA
    LORA_B --> DELTA
    DELTA --> UPDATED
    
    UPDATED --> NORM
    MAG --> FINAL
    NORM --> FINAL
    UPDATED --> FINAL
```

The magnitude normalization ensures stable training and better performance compared to standard LoRA.

**Sources:** [wan/modules/model_dora_lightx2v.py:500-563]()

## Forward Pass

The forward method [wan/modules/model_dora_lightx2v.py:565-654]() orchestrates the complete generation process:

### Input Processing

```mermaid
graph TB
    X["Video Latents<br/>List[Tensor]<br/>[C_in, F, H, W]"]
    T["Timesteps<br/>[B]"]
    CTX["Text Context<br/>List[Tensor]<br/>[L, 4096]"]
    
    PATCH["patch_embedding<br/>Conv3d"]
    FLATTEN["Flatten & Pad<br/>to max_seq_len"]
    
    TIME["time_embedding<br/>+ time_projection"]
    TEXT["text_embedding"]
    
    X_EMB["Video Tokens<br/>[B, seq_len, 2048]"]
    T_EMB["Time Modulation<br/>[B, 6, 2048]"]
    CTX_EMB["Text Tokens<br/>[B, 512, 2048]"]
    
    X --> PATCH
    PATCH --> FLATTEN
    FLATTEN --> X_EMB
    
    T --> TIME
    TIME --> T_EMB
    
    CTX --> TEXT
    TEXT --> CTX_EMB
```

### Sequence Length Handling

Videos in a batch may have different lengths. The model handles this by:

1. Computing `seq_lens` for each sample [wan/modules/model_dora_lightx2v.py:610]()
2. Padding all sequences to `seq_len` (maximum length) [wan/modules/model_dora_lightx2v.py:612-615]()
3. Passing `seq_lens` to attention modules to apply appropriate masking

**Sources:** [wan/modules/model_dora_lightx2v.py:565-654]()

### Output Unpatchification

The `unpatchify` method [wan/modules/model_dora_lightx2v.py:656-679]() reconstructs video tensors from patch embeddings:

```python
# Reshape from [L, C_out * prod(patch_size)] to [C_out, F, H, W]
u = u[:math.prod(v)].view(*v, *self.patch_size, c)
u = torch.einsum('fhwpqrc->cfphqwr', u)
u = u.reshape(c, *[i * j for i, j in zip(v, self.patch_size)])
```

This reverses the patching operation, restoring the original spatial-temporal structure.

**Sources:** [wan/modules/model_dora_lightx2v.py:656-679]()

## Model Initialization

Weight initialization follows a careful strategy [wan/modules/model_dora_lightx2v.py:681-703]():

| Component | Initialization |
|-----------|----------------|
| Linear layers | Xavier uniform |
| Biases | Zeros |
| Patch embedding | Xavier uniform (flattened) |
| Text embedding MLP | Normal (std=0.02) |
| Time embedding MLP | Normal (std=0.02) |
| Output head | **Zeros** (critical for stable training) |

The zero initialization of the output head ensures the model initially predicts no change, which is important for diffusion model training stability.

**Sources:** [wan/modules/model_dora_lightx2v.py:681-703]()

## Integration with Other Components

The model interacts with several external components:

```mermaid
graph TB
    subgraph "Model Ecosystem"
        WAN["WanModel_dora_lightx2v<br/>Core DiT"]
        
        T5["T5EncoderModel<br/>wan/modules/t5.py"]
        VAE["WanVAE<br/>wan/modules/vae.py"]
        CLIP["MLPProj<br/>CLIP integration"]
        ATTN["flash_attention<br/>wan/modules/attention.py"]
        
        WAN --> T5
        WAN --> VAE
        WAN --> CLIP
        WAN --> ATTN
    end
    
    subgraph "External"
        DIFFSYNTH["DiffSynth-Studio<br/>Training framework"]
        LIGHTX2V["LightX2V<br/>LoRA weights"]
        DORA["Wan-Alpha<br/>DoRA weights"]
    end
    
    DIFFSYNTH --> WAN
    LIGHTX2V --> WAN
    DORA --> WAN
```

**Sources:** [wan/modules/__init__.py:1-17](), [wan/modules/model_dora_lightx2v.py:1-18]()

## Memory and Computational Considerations

The 14B parameter model requires substantial computational resources:

- **Parameter Count**: 14 billion parameters across 32 transformer blocks
- **Hidden Dimension**: 2048 with 16 attention heads (128 dimensions per head)
- **FFN Expansion**: 4× expansion ratio (2048 → 8192)
- **Sequence Length**: Default 81 frames × (H/2) × (W/2) patches
- **Precision**: Supports mixed precision with fp16/bf16 training and fp8 T5 encoder

The model is designed to work with FSDP (Fully Sharded Data Parallel) for distributed training and inference across multiple GPUs. See [Distributed Computing](#9) for details on parallelization strategies.

**Sources:** [readme.md:76-89](), [wan/modules/model_dora_lightx2v.py:374-704]()

---

