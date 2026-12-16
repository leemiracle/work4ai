<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · extra page 3D VAE · fetched 2026-11-19 -->

# 3D VAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyvideo/vae/__init__.py](hyvideo/vae/__init__.py)
- [hyvideo/vae/autoencoder_kl_causal_3d.py](hyvideo/vae/autoencoder_kl_causal_3d.py)
- [hyvideo/vae/unet_causal_3d_blocks.py](hyvideo/vae/unet_causal_3d_blocks.py)
- [hyvideo/vae/vae.py](hyvideo/vae/vae.py)

</details>



## Purpose and Scope

The 3D VAE (Variational Autoencoder) is a core component of HunyuanVideo responsible for compressing video data into a compact latent representation and reconstructing videos from latent space. This document covers the architecture, implementation, and mechanisms of the Causal 3D VAE, including its encoder/decoder structure, causal convolution layers, and memory-efficient tiling strategies.

For information about how the VAE integrates into the complete video generation pipeline, see [Pipeline Flow](#2.2). For memory optimization techniques that leverage VAE tiling, see [Memory Optimization Techniques](#5.3).

## Architecture Overview

The 3D VAE implements a causal variational autoencoder architecture designed specifically for video data. It compresses video inputs by **4× in the temporal dimension** and **8× in the spatial dimensions**, encoding videos into a compact latent representation suitable for diffusion-based generation.

**3D VAE System Architecture**

```mermaid
graph TB
    subgraph Input["Input Video"]
        VideoIn["Video Tensor<br/>Shape: (B, 3, T, H, W)"]
    end
    
    subgraph AutoencoderKLCausal3D["AutoencoderKLCausal3D"]
        QuantConv["quant_conv<br/>Conv3d(2*C, 2*C, 1)"]
        PostQuantConv["post_quant_conv<br/>Conv3d(C, C, 1)"]
        
        subgraph Encoder["EncoderCausal3D"]
            EncConvIn["conv_in<br/>CausalConv3d"]
            EncDownBlocks["down_blocks<br/>DownEncoderBlockCausal3D[]"]
            EncMidBlock["mid_block<br/>UNetMidBlockCausal3D"]
            EncConvOut["conv_out<br/>CausalConv3d"]
        end
        
        subgraph LatentSpace["Latent Space"]
            Posterior["DiagonalGaussianDistribution<br/>mean, logvar"]
            Sampling["sample() or mode()"]
        end
        
        subgraph Decoder["DecoderCausal3D"]
            DecConvIn["conv_in<br/>CausalConv3d"]
            DecMidBlock["mid_block<br/>UNetMidBlockCausal3D"]
            DecUpBlocks["up_blocks<br/>UpDecoderBlockCausal3D[]"]
            DecConvOut["conv_out<br/>CausalConv3d"]
        end
    end
    
    subgraph Output["Output Video"]
        VideoOut["Reconstructed Video<br/>Shape: (B, 3, T, H, W)"]
    end
    
    VideoIn --> EncConvIn
    EncConvIn --> EncDownBlocks
    EncDownBlocks --> EncMidBlock
    EncMidBlock --> EncConvOut
    EncConvOut --> QuantConv
    QuantConv --> Posterior
    Posterior --> Sampling
    Sampling --> PostQuantConv
    PostQuantConv --> DecConvIn
    DecConvIn --> DecMidBlock
    DecMidBlock --> DecUpBlocks
    DecUpBlocks --> DecConvOut
    DecConvOut --> VideoOut
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:53-116](), [hyvideo/vae/vae.py:32-133](), [hyvideo/vae/vae.py:136-291]()

## Core Components

### AutoencoderKLCausal3D

The `AutoencoderKLCausal3D` class is the top-level wrapper that orchestrates encoding, decoding, and latent space operations.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `encoder` | `EncoderCausal3D` | Encodes video to latent representation |
| `decoder` | `DecoderCausal3D` | Decodes latent representation to video |
| `quant_conv` | `nn.Conv3d` | Projects encoder output to 2× latent channels (mean, logvar) |
| `post_quant_conv` | `nn.Conv3d` | Projects latent samples back to decoder input channels |
| `time_compression_ratio` | `int` | Temporal compression factor (default: 4) |
| `spatial_compression_ratio` | `int` | Spatial compression factor (default: 8) |
| `scaling_factor` | `float` | Latent scaling factor (default: 0.18215) |

**Key Methods:**

- **`encode(x)`** - Encodes input video to latent distribution. Returns `AutoencoderKLOutput` containing `DiagonalGaussianDistribution`.
- **`decode(z)`** - Decodes latent representation to video. Returns `DecoderOutput` with reconstructed video.
- **`forward(sample)`** - Full encode-decode cycle with optional posterior sampling.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:53-116](), [hyvideo/vae/autoencoder_kl_causal_3d.py:260-295](), [hyvideo/vae/autoencoder_kl_causal_3d.py:314-341]()

### EncoderCausal3D

The encoder progressively downsamples video input through multiple stages while maintaining temporal causality.

**Architecture Flow:**

```mermaid
graph LR
    Input["Input Video<br/>(B, 3, T, H, W)"] --> ConvIn["conv_in<br/>CausalConv3d<br/>3 → C₀"]
    ConvIn --> DownBlock1["DownEncoderBlock 1<br/>Spatial/Temporal Downsample"]
    DownBlock1 --> DownBlock2["DownEncoderBlock 2"]
    DownBlock2 --> DownBlockN["DownEncoderBlock N"]
    DownBlockN --> MidBlock["UNetMidBlockCausal3D<br/>with Attention"]
    MidBlock --> Norm["GroupNorm + SiLU"]
    Norm --> ConvOut["conv_out<br/>CausalConv3d<br/>C → 2*latent_channels"]
    ConvOut --> Output["Encoded Latent<br/>(B, 2*C, T/4, H/8, W/8)"]
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `in_channels` | 3 | Input video channels (RGB) |
| `out_channels` | 3 | Output channels |
| `down_block_types` | `("DownEncoderBlockCausal3D",)` | Types of downsampling blocks |
| `block_out_channels` | `(64,)` | Channel dimensions at each block |
| `layers_per_block` | 2 | Number of ResNet layers per block |
| `norm_num_groups` | 32 | Group normalization groups |
| `double_z` | `True` | Output 2× channels for mean and logvar |

**Downsampling Strategy:**

The encoder uses a staged downsampling approach where spatial downsampling occurs in earlier blocks and temporal downsampling in later blocks:

- Spatial downsampling: First `log₂(spatial_compression_ratio)` blocks
- Temporal downsampling: Last `log₂(time_compression_ratio)` blocks (excluding final block)

**Sources:** [hyvideo/vae/vae.py:32-133](), [hyvideo/vae/vae.py:48-113]()

### DecoderCausal3D

The decoder mirrors the encoder structure, progressively upsampling from latent space to reconstruct the video.

**Architecture Flow:**

```mermaid
graph LR
    Input["Latent Tensor<br/>(B, C, T/4, H/8, W/8)"] --> ConvIn["conv_in<br/>CausalConv3d"]
    ConvIn --> MidBlock["UNetMidBlockCausal3D<br/>with Attention"]
    MidBlock --> UpBlock1["UpDecoderBlock 1<br/>Spatial/Temporal Upsample"]
    UpBlock1 --> UpBlock2["UpDecoderBlock 2"]
    UpBlock2 --> UpBlockN["UpDecoderBlock N"]
    UpBlockN --> Norm["GroupNorm/SpatialNorm<br/>+ SiLU"]
    Norm --> ConvOut["conv_out<br/>CausalConv3d<br/>C → 3"]
    ConvOut --> Output["Reconstructed Video<br/>(B, 3, T, H, W)"]
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `in_channels` | 3 | Input latent channels |
| `out_channels` | 3 | Output video channels (RGB) |
| `up_block_types` | `("UpDecoderBlockCausal3D",)` | Types of upsampling blocks |
| `norm_type` | `"group"` | Normalization type (`"group"` or `"spatial"`) |
| `gradient_checkpointing` | `False` | Enable gradient checkpointing for memory efficiency |

**Upsampling Strategy:**

The decoder reverses the encoder's downsampling pattern:
- Spatial upsampling: First `log₂(spatial_compression_ratio)` blocks  
- Temporal upsampling: Remaining blocks (excluding final block)

**Sources:** [hyvideo/vae/vae.py:136-291](), [hyvideo/vae/vae.py:141-223]()

### DiagonalGaussianDistribution

Represents the latent distribution with diagonal covariance, implementing the variational bottleneck.

**Key Methods:**

```mermaid
graph TB
    Parameters["Encoded Parameters<br/>(B, 2*C, T, H, W)"] --> Split["torch.chunk(2, dim=1)"]
    Split --> Mean["mean<br/>(B, C, T, H, W)"]
    Split --> LogVar["logvar<br/>(B, C, T, H, W)<br/>clamped to [-30, 20]"]
    
    Mean --> Sample["sample(generator)"]
    LogVar --> Std["std = exp(0.5 * logvar)"]
    Std --> Sample
    Sample --> Latent["Sampled Latent<br/>z = mean + std * ε"]
    
    Mean --> Mode["mode()"]
    Mode --> DeterministicLatent["Deterministic Latent<br/>z = mean"]
    
    Mean --> KL["kl(other)"]
    LogVar --> KL
    KL --> KLDivergence["KL Divergence<br/>for loss computation"]
```

**Methods:**

- **`sample(generator)`** - Samples from the distribution: `z = mean + std * ε` where `ε ~ N(0, 1)`
- **`mode()`** - Returns the mean (deterministic, used during inference)
- **`kl(other)`** - Computes KL divergence with another distribution (or standard normal if `other=None`)
- **`nll(sample)`** - Computes negative log-likelihood of a sample

**Sources:** [hyvideo/vae/vae.py:294-355]()

## Causal 3D Convolution

The `CausalConv3d` layer is fundamental to maintaining temporal causality in video generation. Each position can only depend on previous timesteps and current spatial locations.

**Causal Padding Mechanism:**

```mermaid
graph TB
    subgraph PaddingStrategy["Causal Padding Strategy"]
        Input["Input Tensor<br/>(B, C, T, H, W)"]
        
        Pad["F.pad with mode='replicate'<br/>padding = (W_pad, W_pad, H_pad, H_pad, T_past, 0)"]
        
        Input --> Pad
        
        Spatial["Spatial: Symmetric padding<br/>pad_size = kernel_size // 2"]
        Temporal["Temporal: Left-only padding<br/>pad_size = kernel_size - 1"]
        
        Pad --> Conv3D["nn.Conv3d<br/>Standard 3D convolution"]
        Conv3D --> Output["Output Tensor<br/>Same shape as input"]
    end
    
    Spatial -.-> Pad
    Temporal -.-> Pad
```

**Implementation Details:**

The padding tuple `(kernel_size // 2, kernel_size // 2, kernel_size // 2, kernel_size // 2, kernel_size - 1, 0)` represents padding in order `(W_left, W_right, H_left, H_right, T_left, T_right)`. The temporal dimension receives asymmetric padding (`kernel_size - 1` on left, 0 on right), ensuring each frame only sees current and previous frames.

**Key Attributes:**

| Attribute | Description |
|-----------|-------------|
| `time_causal_padding` | Tuple of 6 integers defining padding for (W, H, T) dimensions |
| `pad_mode` | Padding mode (default: `'replicate'`) |
| `conv` | Underlying `nn.Conv3d` layer |

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:48-74]()

## Building Blocks

### ResnetBlockCausal3D

The basic residual block with causal 3D convolutions, forming the foundation of encoder and decoder layers.

**Block Structure:**

```mermaid
graph TB
    Input["Input Tensor"] --> Norm1["norm1<br/>GroupNorm/AdaGroupNorm/SpatialNorm"]
    Norm1 --> NonLin1["Activation<br/>SiLU/Swish"]
    NonLin1 --> UpDown1["Optional Upsample/Downsample"]
    UpDown1 --> Conv1["conv1<br/>CausalConv3d(3×3×3)"]
    
    Conv1 --> TimeEmb["time_emb_proj<br/>Optional temporal embedding"]
    TimeEmb --> Norm2["norm2<br/>GroupNorm"]
    Norm2 --> NonLin2["Activation<br/>SiLU/Swish"]
    NonLin2 --> Dropout["Dropout"]
    Dropout --> Conv2["conv2<br/>CausalConv3d(3×3×3)"]
    
    Input --> Shortcut["Optional conv_shortcut<br/>CausalConv3d(1×1×1)"]
    Input --> UpDown2["Optional Upsample/Downsample"]
    
    Conv2 --> Add["Add + Scale"]
    Shortcut --> Add
    UpDown2 -.-> Shortcut
    Add --> Output["Output Tensor"]
```

**Normalization Options:**

| `time_embedding_norm` | Normalization Type | Use Case |
|-----------------------|-------------------|----------|
| `"default"` | `GroupNorm` | Standard encoder/decoder |
| `"ada_group"` | `AdaGroupNorm` | Adaptive group normalization with temporal conditioning |
| `"spatial"` | `SpatialNorm` | Spatial normalization for decoder with latent embeddings |
| `"scale_shift"` | `GroupNorm` + modulation | Scale and shift modulation |

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:249-415]()

### UNetMidBlockCausal3D

The middle block combining residual blocks with optional causal attention mechanisms.

**Structure:**

```mermaid
graph TB
    Input["Input Tensor<br/>(B, C, T, H, W)"] --> ResNet1["ResnetBlockCausal3D 1"]
    ResNet1 --> Attention["Optional Causal Attention<br/>Attention with causal mask"]
    Attention --> ResNet2["ResnetBlockCausal3D 2"]
    ResNet2 --> MoreLayers["... more layers"]
    MoreLayers --> Output["Output Tensor<br/>(B, C, T, H, W)"]
    
    subgraph CausalAttention["Causal Attention Mechanism"]
        Reshape["Rearrange (B,C,T,H,W) → (B,T*H*W,C)"]
        AttentionMask["prepare_causal_attention_mask<br/>Each position sees only current and past"]
        AttnCompute["Attention computation"]
        ReshapeBack["Rearrange back to (B,C,T,H,W)"]
        
        Reshape --> AttentionMask
        AttentionMask --> AttnCompute
        AttnCompute --> ReshapeBack
    end
```

**Causal Attention Mask:**

The `prepare_causal_attention_mask` function creates a mask where position `i` at frame `t` can attend to all positions in frames `0` to `t`:

```
mask[i, j] = 0 if frame(j) <= frame(i)
mask[i, j] = -inf otherwise
```

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:526-628](), [hyvideo/vae/unet_causal_3d_blocks.py:37-45]()

### DownEncoderBlockCausal3D

Encoder block that progressively reduces spatial and temporal dimensions.

**Components:**

| Component | Description |
|-----------|-------------|
| `resnets` | List of `ResnetBlockCausal3D` layers (typically 2 per block) |
| `downsamplers` | Optional `DownsampleCausal3D` with stride (2,2,2) or (1,2,2) |

**Downsampling Logic:**

```mermaid
graph TB
    Input["Input<br/>(B, C_in, T, H, W)"] --> ResNet1["ResnetBlockCausal3D 1<br/>C_in → C_out"]
    ResNet1 --> ResNet2["ResnetBlockCausal3D 2<br/>C_out → C_out"]
    ResNet2 --> Decision{"Has<br/>Downsample?"}
    Decision -->|Yes| Downsample["DownsampleCausal3D<br/>CausalConv3d with stride"]
    Decision -->|No| Output1["Output<br/>(B, C_out, T, H, W)"]
    Downsample --> Output2["Output<br/>(B, C_out, T', H', W')<br/>T' = T/s_t, H' = H/s_h, W' = W/s_w"]
```

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:631-694](), [hyvideo/vae/unet_causal_3d_blocks.py:185-246]()

### UpDecoderBlockCausal3D

Decoder block that progressively increases spatial and temporal dimensions.

**Components:**

| Component | Description |
|-----------|-------------|
| `resnets` | List of `ResnetBlockCausal3D` layers (typically 3 per block) |
| `upsamplers` | Optional `UpsampleCausal3D` with scale factor (2,2,2) or (1,2,2) |

**Upsampling Logic:**

```mermaid
graph TB
    Input["Input<br/>(B, C_in, T, H, W)"] --> ResNet1["ResnetBlockCausal3D 1<br/>C_in → C_out"]
    ResNet1 --> ResNet2["ResnetBlockCausal3D 2<br/>C_out → C_out"]
    ResNet2 --> ResNetN["ResnetBlockCausal3D N"]
    ResNetN --> Decision{"Has<br/>Upsample?"}
    Decision -->|Yes| Upsample["UpsampleCausal3D<br/>F.interpolate + optional CausalConv3d"]
    Decision -->|No| Output1["Output<br/>(B, C_out, T, H, W)"]
    Upsample --> Output2["Output<br/>(B, C_out, T', H', W')<br/>T' = T*s_t, H' = H*s_h, W' = W*s_w"]
```

**Sources:** [hyvideo/vae/unet_causal_3d_blocks.py:697-764](), [hyvideo/vae/unet_causal_3d_blocks.py:77-182]()

## Compression and Scaling

### Compression Ratios

The VAE achieves significant compression through staged downsampling:

**Compression Factors:**

| Dimension | Compression Ratio | Example |
|-----------|-------------------|---------|
| Temporal (T) | 4× | 129 frames → 33 latent frames |
| Height (H) | 8× | 720 pixels → 90 latent pixels |
| Width (W) | 8× | 1280 pixels → 160 latent pixels |
| Channels (C) | Variable | 3 RGB → 16 latent channels |

**Overall Compression:** For a 720×1280×129 video (3 channels), the latent representation is 16×33×90×160, achieving approximately **185× compression** in total elements.

**Latent Scaling:**

The `scaling_factor` (default 0.18215) is applied to normalize latent magnitudes:
```
z_scaled = z * scaling_factor
z = z_scaled / scaling_factor
```

This ensures latent distributions have appropriate variance for the diffusion process.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:77-85](), [hyvideo/vae/vae.py:48-49](), [hyvideo/vae/vae.py:152-153]()

## Tiling Mechanisms

The VAE implements sophisticated tiling strategies to handle videos that exceed available memory, splitting encode/decode operations into overlapping tiles that are blended together.

### Spatial Tiling

Spatial tiling splits the height and width dimensions into overlapping rectangular tiles.

**Spatial Tiling Strategy:**

```mermaid
graph TB
    subgraph TilingParams["Tiling Parameters"]
        TileSize["tile_sample_min_size<br/>Minimum tile size in pixels"]
        OverlapFactor["tile_overlap_factor = 0.25<br/>Fraction of tile that overlaps"]
        OverlapSize["overlap_size = tile_size * (1 - overlap_factor)"]
        BlendExtent["blend_extent = tile_latent_min_size * overlap_factor"]
    end
    
    subgraph EncodingProcess["Spatial Tiled Encoding"]
        SplitTiles["Split video into overlapping tiles<br/>Loop: i in [0, H, overlap_size]<br/>Loop: j in [0, W, overlap_size]"]
        EncodeTile["Encode each tile independently<br/>encoder(tile) → latent_tile"]
        BlendTiles["Blend overlapping regions<br/>blend_v() for vertical<br/>blend_h() for horizontal"]
        ConcatResult["Concatenate blended tiles"]
    end
    
    TileSize --> SplitTiles
    OverlapSize --> SplitTiles
    SplitTiles --> EncodeTile
    EncodeTile --> BlendTiles
    BlendExtent --> BlendTiles
    BlendTiles --> ConcatResult
```

**Blending Functions:**

The blending functions create smooth transitions between tiles using linear interpolation:

```
blend_h(a, b, extent):
    for x in range(extent):
        alpha = x / extent
        b[:,:,:,:,x] = a[:,:,:,:,-extent+x] * (1 - alpha) + b[:,:,:,:,x] * alpha

blend_v(a, b, extent):
    for y in range(extent):
        alpha = y / extent
        b[:,:,:,y,:] = a[:,:,:,-extent+y,:] * (1 - alpha) + b[:,:,:,y,:] * alpha
```

**Enable/Disable API:**

```python
vae.enable_spatial_tiling()   # Enable spatial tiling
vae.disable_spatial_tiling()  # Disable spatial tiling
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:361-463](), [hyvideo/vae/autoencoder_kl_causal_3d.py:343-353](), [hyvideo/vae/autoencoder_kl_causal_3d.py:144-148]()

### Temporal Tiling

Temporal tiling splits the time dimension into overlapping segments, essential for handling long videos.

**Temporal Tiling Strategy:**

```mermaid
graph TB
    subgraph TemporalParams["Temporal Tiling Parameters"]
        TileTSize["tile_sample_min_tsize<br/>Minimum tile temporal size"]
        OverlapSize["overlap_size = tsize * (1 - 0.25)"]
        BlendExtent["blend_extent = tile_latent_min_tsize * 0.25"]
    end
    
    subgraph TemporalEncode["Temporal Tiled Encoding"]
        SplitTime["Split time dimension<br/>Loop: i in [0, T, overlap_size]"]
        ExtractTile["Extract tile: video[:, :, i:i+tsize+1, :, :]<br/>+1 for causal boundary handling"]
        CheckSpatial{"Spatial<br/>tiling<br/>needed?"}
        EncodeTile["Encode tile"]
        RemoveFirst["if i > 0: tile = tile[:,:,1:,:,:]<br/>Remove duplicate first frame"]
        BlendTemporal["blend_t() between consecutive tiles"]
        ConcatTime["Concatenate along time dimension"]
    end
    
    TileTSize --> SplitTime
    OverlapSize --> SplitTime
    SplitTime --> ExtractTile
    ExtractTile --> CheckSpatial
    CheckSpatial -->|Yes| SpatialEncode["spatial_tiled_encode()"]
    CheckSpatial -->|No| DirectEncode["encoder() + quant_conv()"]
    SpatialEncode --> EncodeTile
    DirectEncode --> EncodeTile
    EncodeTile --> RemoveFirst
    RemoveFirst --> BlendTemporal
    BlendExtent --> BlendTemporal
    BlendTemporal --> ConcatTime
```

**Temporal Blending:**

```
blend_t(a, b, extent):
    for x in range(extent):
        alpha = x / extent
        b[:,:,x,:,:] = a[:,:,-extent+x,:,:] * (1 - alpha) + b[:,:,x,:,:] * alpha
```

**Enable/Disable API:**

```python
vae.enable_temporal_tiling()   # Enable temporal tiling
vae.disable_temporal_tiling()  # Disable temporal tiling

# Enable both spatial and temporal tiling
vae.enable_tiling()
```

**Tile Overlap Handling:**

The `+1` in tile extraction (`i:i+tsize+1`) accounts for the causal boundary. When processing consecutive tiles, the first frame of tile `n+1` overlaps with the last frame of tile `n`, enabling smooth temporal blending.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:465-531](), [hyvideo/vae/autoencoder_kl_causal_3d.py:355-359](), [hyvideo/vae/autoencoder_kl_causal_3d.py:138-165]()

### Combined Tiling

When both spatial and temporal tiling are enabled, the VAE applies temporal tiling at the outer level and spatial tiling within each temporal tile:

```mermaid
graph TB
    Input["Large Video<br/>(B, 3, T_large, H_large, W_large)"] --> TemporalSplit["Temporal Tiling<br/>Split into temporal segments"]
    
    TemporalSplit --> Tile1["Temporal Tile 1"]
    TemporalSplit --> Tile2["Temporal Tile 2"]
    TemporalSplit --> TileN["Temporal Tile N"]
    
    Tile1 --> SpatialCheck1{"Size exceeds<br/>spatial limit?"}
    Tile2 --> SpatialCheck2{"Size exceeds<br/>spatial limit?"}
    TileN --> SpatialCheckN{"Size exceeds<br/>spatial limit?"}
    
    SpatialCheck1 -->|Yes| SpatialTile1["Spatial Tiling<br/>on temporal tile 1"]
    SpatialCheck1 -->|No| DirectEncode1["Direct Encoding"]
    
    SpatialCheck2 -->|Yes| SpatialTile2["Spatial Tiling<br/>on temporal tile 2"]
    SpatialCheck2 -->|No| DirectEncode2["Direct Encoding"]
    
    SpatialCheckN -->|Yes| SpatialTileN["Spatial Tiling<br/>on temporal tile N"]
    SpatialCheckN -->|No| DirectEncodeN["Direct Encoding"]
    
    SpatialTile1 --> LatentTile1["Latent Tile 1"]
    DirectEncode1 --> LatentTile1
    SpatialTile2 --> LatentTile2["Latent Tile 2"]
    DirectEncode2 --> LatentTile2
    SpatialTileN --> LatentTileN["Latent Tile N"]
    DirectEncodeN --> LatentTileN
    
    LatentTile1 --> TemporalBlend["Temporal Blending<br/>blend_t()"]
    LatentTile2 --> TemporalBlend
    LatentTileN --> TemporalBlend
    
    TemporalBlend --> Output["Complete Latent<br/>(B, C, T/4, H/8, W/8)"]
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:465-498](), [hyvideo/vae/autoencoder_kl_causal_3d.py:476-480]()

## Usage and Loading

### Loading the VAE

The `load_vae()` function provides a convenient interface for loading pretrained VAE models:

**Function Signature:**

```python
def load_vae(
    vae_type: str = "884-16c-hy",
    vae_precision: str = None,
    sample_size: tuple = None,
    vae_path: str = None,
    logger = None,
    device = None
) -> Tuple[AutoencoderKLCausal3D, str, int, int]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vae_type` | `str` | VAE model identifier (default: `"884-16c-hy"`) |
| `vae_precision` | `str` | Precision type (`"fp16"`, `"bf16"`, `"fp32"`) |
| `sample_size` | `tuple` | Tiling size for spatial dimensions |
| `vae_path` | `str` | Path to VAE checkpoint directory |
| `logger` | Logger | Optional logger instance |
| `device` | `torch.device` | Device to load model onto |

**Returns:**

Tuple of `(vae, vae_path, spatial_compression_ratio, time_compression_ratio)`

**Loading Process:**

```mermaid
graph TB
    Start["load_vae()"] --> LoadConfig["Load config from vae_path<br/>AutoencoderKLCausal3D.load_config()"]
    LoadConfig --> CreateModel["Create model from config<br/>AutoencoderKLCausal3D.from_config()"]
    CreateModel --> LoadCheckpoint["Load checkpoint<br/>pytorch_model.pt"]
    LoadCheckpoint --> StripPrefix["Strip 'vae.' prefix if present"]
    StripPrefix --> LoadState["vae.load_state_dict()"]
    LoadState --> SetPrecision["Convert to specified precision<br/>vae.to(dtype)"]
    SetPrecision --> FreezeParams["vae.requires_grad_(False)"]
    FreezeParams --> MoveDevice["Move to device<br/>vae.to(device)"]
    MoveDevice --> SetEval["vae.eval()"]
    SetEval --> Return["Return vae, path, compression ratios"]
```

**Example Usage:**

```python
from hyvideo.vae import load_vae

# Load VAE with default settings
vae, vae_path, spatial_ratio, temporal_ratio = load_vae(
    vae_type="884-16c-hy",
    vae_precision="bf16",
    device="cuda"
)

# spatial_ratio = 8, temporal_ratio = 4
```

**Sources:** [hyvideo/vae/__init__.py:8-62]()

### Inference Examples

**Encoding a Video:**

```python
# Input video: (B, 3, T, H, W)
video = torch.randn(1, 3, 129, 720, 1280).to(device)

# Encode to latent distribution
posterior = vae.encode(video).latent_dist

# Sample from distribution (for training)
z = posterior.sample()  # (1, 16, 33, 90, 160)

# Or use mode (deterministic, for inference)
z = posterior.mode()
```

**Decoding a Latent:**

```python
# Latent: (B, C, T/4, H/8, W/8)
z = torch.randn(1, 16, 33, 90, 160).to(device)

# Decode to video
reconstructed = vae.decode(z).sample  # (1, 3, 129, 720, 1280)
```

**Using Tiling for Large Videos:**

```python
# Enable tiling for memory efficiency
vae.enable_tiling()

# Encode large video
large_video = torch.randn(1, 3, 257, 1080, 1920).to(device)
posterior = vae.encode(large_video).latent_dist
z = posterior.mode()

# Decode with tiling
reconstructed = vae.decode(z).sample

# Disable tiling
vae.disable_tiling()
```

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:260-295](), [hyvideo/vae/autoencoder_kl_causal_3d.py:314-341](), [hyvideo/vae/autoencoder_kl_causal_3d.py:150-165]()

## Configuration

### Default VAE Configuration

The HunyuanVideo VAE uses the following default configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `in_channels` | 3 | RGB input channels |
| `out_channels` | 3 | RGB output channels |
| `latent_channels` | 16 | Latent space channels |
| `block_out_channels` | `(128, 256, 512, 512)` | Channel dimensions at each block level |
| `down_block_types` | `("DownEncoderBlockCausal3D",) * 4` | Four downsampling blocks |
| `up_block_types` | `("UpDecoderBlockCausal3D",) * 4` | Four upsampling blocks |
| `layers_per_block` | 2 | ResNet layers per encoder/decoder block |
| `norm_num_groups` | 32 | Group normalization groups |
| `spatial_compression_ratio` | 8 | Spatial downsampling factor (2³) |
| `time_compression_ratio` | 4 | Temporal downsampling factor (2²) |
| `mid_block_add_attention` | `True` | Enable attention in middle block |
| `scaling_factor` | 0.18215 | Latent scaling normalization |

**Block Channel Progression:**

```
Input (3) → 128 → 256 → 512 → 512 (latent 16) → 512 → 512 → 256 → 128 → Output (3)
          ↓2x    ↓2x    ↓2x    ↓2x            ↑2x    ↑2x    ↑2x    ↑2x
```

With spatial 8× and temporal 4× compression, a 720×1280×129 frame video becomes a 90×160×33 latent.

**Sources:** [hyvideo/vae/autoencoder_kl_causal_3d.py:64-82](), [hyvideo/vae/vae.py:37-50](), [hyvideo/vae/vae.py:141-154]()

---

