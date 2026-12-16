<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 9 Understanding Latent Spaces · fetched 2026-12-14 -->

# Understanding Latent Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generation/latent_stats/vtp_b/latents_stats.pt](generation/latent_stats/vtp_b/latents_stats.pt)
- [generation/latent_stats/vtp_l/latents_stats.pt](generation/latent_stats/vtp_l/latents_stats.pt)
- [generation/latent_stats/vtp_s/latents_stats.pt](generation/latent_stats/vtp_s/latents_stats.pt)
- [generation/tokenizer/vtp_tokenizer.py](generation/tokenizer/vtp_tokenizer.py)

</details>



## Purpose and Scope

This page provides a technical deep-dive into VTP's latent space representation, including the **f16d64** format specification, spatial compression ratios, encoding/decoding procedures, normalization schemes, and latent statistics. This material is essential for understanding how VTP bridges raw image data to a compressed representation suitable for downstream generation tasks.

For information about using VTP as an auto-encoder in practice, see [Auto-encoder Mode](#4.1). For information about extracting latent features for generation workflows, see [Extracting Latent Features](#5.2). For the broader context of how VTP's three learning paradigms create this latent space, see [Core Concepts](#3).

---

## Latent Space Overview

VTP produces a **latent space** that compresses input images into a lower-dimensional representation while preserving both high-level semantic information and low-level reconstruction details. Unlike traditional autoencoders that optimize purely for pixel reconstruction, VTP's latent space is shaped by three concurrent objectives: contrastive learning, self-supervised learning, and reconstruction.

```mermaid
graph LR
    subgraph "Input Space"
        IMG["Image<br/>256x256x3<br/>RGB pixels"]
    end
    
    subgraph "VTP Encoding"
        TRUNK["Vision Encoder<br/>trunk"]
        NORM["Normalization<br/>ImageNet stats"]
    end
    
    subgraph "Latent Space"
        LAT["Latent Tensor<br/>16x16x64<br/>f16d64 format"]
        STATS["Statistics<br/>mean/std per channel"]
    end
    
    subgraph "VTP Decoding"
        DEC["Pixel Decoder<br/>pixel_decoder"]
        DENORM["Denormalization"]
    end
    
    subgraph "Output Space"
        RECON["Reconstructed Image<br/>256x256x3<br/>RGB pixels"]
    end
    
    IMG --> NORM
    NORM --> TRUNK
    TRUNK --> LAT
    LAT --> STATS
    LAT --> DEC
    DEC --> DENORM
    DENORM --> RECON
```

**Sources:** [README.md:88-100](), [generation/tokenizer/vtp_tokenizer.py:83-111]()

---

## The f16d64 Format

The **f16d64** notation describes VTP's latent space dimensions:
- **f16**: Spatial resolution of 16×16 (factor of 16 compression from 256×256 input)
- **d64**: 64-dimensional feature vector at each spatial location

| Property | Value | Description |
|----------|-------|-------------|
| **Spatial Resolution** | 16×16 | Height and width of latent grid |
| **Channel Dimension** | 64 | Feature dimensionality per spatial location |
| **Downsampling Factor** | 16 | Patch size used by vision encoder |
| **Total Latent Elements** | 16,384 | 16 × 16 × 64 |
| **Compression Ratio** | 768:1 | From 256×256×3 = 196,608 to 16,384 |

The latent tensor shape for a batch is `(B, 64, 16, 16)` where:
- `B` is the batch size
- `64` is the number of channels (`embed_dim`)
- `16×16` is the spatial grid (`latent_size×latent_size`)

**Sources:** [generation/tokenizer/vtp_tokenizer.py:46-54](), [README.md:52-55]()

---

## Spatial Compression

VTP achieves 16× spatial compression through its vision encoder's patch mechanism. A 256×256 input image is divided into non-overlapping patches, where each patch corresponds to one spatial location in the latent grid.

```mermaid
graph TD
    subgraph "Input Image 256x256"
        I1["Patch 1<br/>16x16 pixels"]
        I2["Patch 2<br/>16x16 pixels"]
        I3["..."]
        I256["Patch 256<br/>16x16 pixels"]
    end
    
    subgraph "Vision Encoder Processing"
        ENC["trunk<br/>patch embedding<br/>+ transformer blocks"]
    end
    
    subgraph "Latent Grid 16x16"
        L1["Position 0,0<br/>64-dim vector"]
        L2["Position 0,1<br/>64-dim vector"]
        L3["..."]
        L256["Position 15,15<br/>64-dim vector"]
    end
    
    I1 --> ENC
    I2 --> ENC
    I3 --> ENC
    I256 --> ENC
    
    ENC --> L1
    ENC --> L2
    ENC --> L3
    ENC --> L256
```

The compression parameters are computed as:
```python
downsample_ratio = patch_size  # 16
latent_size = img_size // downsample_ratio  # 256 // 16 = 16
```

**Sources:** [generation/tokenizer/vtp_tokenizer.py:46-54]()

---

## Encoding Process

The `VTP_Tokenizer.encode_images()` method converts normalized images to latents using the vision encoder's reconstruction pathway.

```mermaid
graph LR
    subgraph "Preprocessing"
        RAW["Raw PIL Image"]
        CROP["Center Crop<br/>center_crop_arr"]
        FLIP["Random H-Flip<br/>p=horizon_flip"]
        TOTENSOR["ToTensor<br/>[0,1] range"]
        NORMALIZE["Normalize<br/>ImageNet stats"]
    end
    
    subgraph "Encoding"
        CUDA["Transfer to CUDA"]
        MODEL["model.get_reconstruction_latents"]
        DETACH["Detach + CPU"]
    end
    
    subgraph "Output"
        LATENTS["Latent Tensor<br/>B x 64 x 16 x 16"]
    end
    
    RAW --> CROP
    CROP --> FLIP
    FLIP --> TOTENSOR
    TOTENSOR --> NORMALIZE
    NORMALIZE --> CUDA
    CUDA --> MODEL
    MODEL --> DETACH
    DETACH --> LATENTS
```

The encoding method signature and implementation:

```python
# From generation/tokenizer/vtp_tokenizer.py:83-93
def encode_images(self, images):
    with torch.no_grad():
        if not images.is_cuda:
            images = images.cuda()
        B, C, H, W = images.shape
        self._current_img_h = H
        self._current_img_w = W
        latents = self.model.get_reconstruction_latents(images)
        return latents.detach().cpu()
```

Key points:
- Expects images normalized with ImageNet statistics (default) or "half" normalization
- Operates in `torch.no_grad()` mode for inference
- Returns CPU tensors to conserve GPU memory
- Stores original image dimensions for later decoding

**Sources:** [generation/tokenizer/vtp_tokenizer.py:83-93](), [generation/tokenizer/vtp_tokenizer.py:74-81]()

---

## Decoding Process

The `VTP_Tokenizer.decode_to_images()` method reconstructs images from latents using the pixel decoder.

```mermaid
graph LR
    subgraph "Input"
        LATENTS["Latent Tensor<br/>B x 64 x 16 x 16"]
    end
    
    subgraph "Decoding"
        CUDA["Transfer to CUDA"]
        CALC_SIZE["Calculate dimensions<br/>H = H_latent * patch_size"]
        DECODER["model.get_latents_decoded_images"]
    end
    
    subgraph "Post-processing"
        INV_NORM["Inverse Normalize<br/>transform_inv"]
        SCALE["Scale to [0, 255]<br/>clamp + multiply"]
        UINT8["Convert to uint8"]
        PERMUTE["Permute to HWC"]
    end
    
    subgraph "Output"
        IMAGES["NumPy Array<br/>B x H x W x 3"]
    end
    
    LATENTS --> CUDA
    CUDA --> CALC_SIZE
    CALC_SIZE --> DECODER
    DECODER --> INV_NORM
    INV_NORM --> SCALE
    SCALE --> UINT8
    UINT8 --> PERMUTE
    PERMUTE --> IMAGES
```

The decoding method signature and implementation:

```python
# From generation/tokenizer/vtp_tokenizer.py:95-111
def decode_to_images(self, z):
    with torch.no_grad():
        if not z.is_cuda:
            z = z.cuda()
        B, C, H_latent, W_latent = z.shape
        self._current_img_h = H_latent * self.patch_size
        self._current_img_w = W_latent * self.patch_size
        decoded = self.model.get_latents_decoded_images(z)
        # Apply inverse normalization to get [0, 1] range
        decoded = self.transform_inv(decoded)
        # Convert to [0, 255] uint8
        images = torch.clamp(decoded * 255, 0, 255)
        images = images.permute(0, 2, 3, 1).to("cpu", dtype=torch.uint8).numpy()
        return images
```

The inverse normalization reverses the preprocessing:
```python
# x_original = (x_normalized * std) + mean
inv_mean = [-m / s for m, s in zip(norm_mean, norm_std)]
inv_std = [1.0 / s for s in norm_std]
```

**Sources:** [generation/tokenizer/vtp_tokenizer.py:95-111](), [generation/tokenizer/vtp_tokenizer.py:68-72]()

---

## Normalization Schemes

VTP supports two normalization schemes for preprocessing images before encoding.

### ImageNet Normalization (Default)

Uses standard ImageNet statistics from TIMM:

| Channel | Mean | Std |
|---------|------|-----|
| Red | 0.485 | 0.229 |
| Green | 0.456 | 0.224 |
| Blue | 0.406 | 0.225 |

```python
# From generation/tokenizer/vtp_tokenizer.py:11
NORMALIZE_IMAGENET = {"mean": list(IMAGENET_DEFAULT_MEAN), "std": list(IMAGENET_DEFAULT_STD)}
```

### Half Normalization

Alternative scheme using uniform 0.5 values:

| Channel | Mean | Std |
|---------|------|-----|
| Red | 0.5 | 0.5 |
| Green | 0.5 | 0.5 |
| Blue | 0.5 | 0.5 |

```python
# From generation/tokenizer/vtp_tokenizer.py:10
NORMALIZE_HALF = {"mean": [0.5, 0.5, 0.5], "std": [0.5, 0.5, 0.5]}
```

The normalization scheme is specified during tokenizer initialization:

```python
tokenizer = VTP_Tokenizer(
    hf_model_path="/path/to/model",
    normalize_type="imagenet"  # or "half"
)
```

**Recommendation:** Use ImageNet normalization (default) as VTP models are pre-trained with these statistics.

**Sources:** [generation/tokenizer/vtp_tokenizer.py:9-11](), [generation/tokenizer/vtp_tokenizer.py:56-72]()

---

## Latent Statistics

For each VTP model variant (S/B/L), pre-computed latent statistics are stored in PyTorch files containing channel-wise mean and standard deviation across the ImageNet training set.

### Statistics Files

| Model Variant | Path | Purpose |
|---------------|------|---------|
| VTP-S | `generation/latent_stats/vtp_s/latents_stats.pt` | Small model statistics |
| VTP-B | `generation/latent_stats/vtp_b/latents_stats.pt` | Base model statistics |
| VTP-L | `generation/latent_stats/vtp_l/latents_stats.pt` | Large model statistics |

### Statistics Structure

Each `.pt` file contains a dictionary with two tensors:

```python
{
    'mean': torch.Tensor,  # shape: (1, 64, 1, 1)
    'std': torch.Tensor    # shape: (1, 64, 1, 1)
}
```

Both tensors have 64 values (one per channel) formatted for broadcasting with latent tensors of shape `(B, 64, 16, 16)`.

```mermaid
graph TD
    subgraph "ImageNet Training Set"
        IMG1["Image 1<br/>256x256x3"]
        IMG2["Image 2<br/>256x256x3"]
        IMGN["Image N<br/>256x256x3"]
    end
    
    subgraph "Encoding"
        ENC["VTP Encoder<br/>get_reconstruction_latents"]
    end
    
    subgraph "Latent Collection"
        LAT1["Latent 1<br/>16x16x64"]
        LAT2["Latent 2<br/>16x16x64"]
        LATN["Latent N<br/>16x16x64"]
    end
    
    subgraph "Statistics Computation"
        MEAN["Compute Mean<br/>per channel across all images"]
        STD["Compute Std<br/>per channel across all images"]
    end
    
    subgraph "Saved Statistics"
        STATS["latents_stats.pt<br/>mean: 1x64x1x1<br/>std: 1x64x1x1"]
    end
    
    IMG1 --> ENC
    IMG2 --> ENC
    IMGN --> ENC
    
    ENC --> LAT1
    ENC --> LAT2
    ENC --> LATN
    
    LAT1 --> MEAN
    LAT2 --> MEAN
    LATN --> MEAN
    
    LAT1 --> STD
    LAT2 --> STD
    LATN --> STD
    
    MEAN --> STATS
    STD --> STATS
```

### Usage in Generation Pipeline

Latent statistics are critical for training Diffusion Transformers (DiT) on VTP latents:

1. **Normalization:** Latents are standardized during training: `z_norm = (z - mean) / std`
2. **Denormalization:** Generated latents are rescaled during inference: `z = z_norm * std + mean`
3. **Stability:** Ensures the DiT trains on zero-mean, unit-variance data

The statistics are loaded and used by the DiT training configuration:

```yaml
# From generation/configs/train_vtp_l_dit_xl.yaml
latent_stats: "generation/latent_stats/vtp_l/latents_stats.pt"
```

**Sources:** [generation/latent_stats/vtp_s/latents_stats.pt:1-13](), [generation/latent_stats/vtp_b/latents_stats.pt:1-13](), [generation/latent_stats/vtp_l/latents_stats.pt:1-13]()

---

## Latent Space Properties

VTP's latent space exhibits unique properties that distinguish it from traditional autoencoder latents:

### Semantic-Rich Representation

Through contrastive and self-supervised learning, VTP latents encode high-level semantic concepts:

```mermaid
graph TB
    subgraph "Traditional Autoencoder"
        AE_IN["Input Image"]
        AE_LAT["Latent Space<br/>Pixel-focused<br/>Low-level details"]
        AE_OUT["Reconstructed Image"]
        
        AE_IN --> AE_LAT
        AE_LAT --> AE_OUT
    end
    
    subgraph "VTP Latent Space"
        VTP_IN["Input Image"]
        VTP_LAT["Latent Space<br/>Semantic + Pixel<br/>High-level concepts<br/>+ Low-level details"]
        VTP_OUT["Reconstructed Image"]
        
        VTP_IN --> VTP_LAT
        VTP_LAT --> VTP_OUT
        
        VTP_LAT --> CLIP["Zero-shot: 78.2%<br/>Text alignment"]
        VTP_LAT --> SSL["Linear probe: 85.7%<br/>Feature quality"]
        VTP_LAT --> RECON["rFID: 0.36<br/>Reconstruction"]
    end
```

### Multi-Objective Optimization

The latent representation balances three learning signals:

| Objective | Impact on Latent Space | Performance Metric |
|-----------|------------------------|-------------------|
| **Contrastive Learning** | Text-image alignment, semantic understanding | Zero-shot classification: 78.2% |
| **Self-Supervised Learning** | Visual feature extraction, object recognition | Linear probing: 85.7% |
| **Reconstruction Learning** | Pixel-level accuracy, detail preservation | rFID: 0.36 |

### Generation Suitability

VTP latents enable superior generation performance compared to reconstruction-only tokenizers:

| Property | Traditional VAE | VTP Advantage |
|----------|----------------|---------------|
| **Convergence Speed** | Baseline | 3× faster to target FID |
| **Final Quality** | Baseline FID | 65.8% FID improvement |
| **Scalability** | Stagnates at low compute | Scales with pre-training compute |

The semantic richness directly translates to improved generation because diffusion models learn to denoise in a space that already encodes meaningful visual concepts rather than raw pixels.

**Sources:** [README.md:166-173](), [README.md:136-163]()

---

## Code Entity Reference

Key classes and methods for working with VTP latent spaces:

| Entity | Location | Purpose |
|--------|----------|---------|
| `VTP_Tokenizer` | [generation/tokenizer/vtp_tokenizer.py:14-112]() | Main class for encoding/decoding |
| `VTP_Tokenizer.encode_images()` | [generation/tokenizer/vtp_tokenizer.py:83-93]() | Encode images to latents |
| `VTP_Tokenizer.decode_to_images()` | [generation/tokenizer/vtp_tokenizer.py:95-111]() | Decode latents to images |
| `VTPModel.get_reconstruction_latents()` | Referenced in [README.md:97]() | Core encoding method |
| `VTPModel.get_latents_decoded_images()` | Referenced in [README.md:98]() | Core decoding method |
| `NORMALIZE_IMAGENET` | [generation/tokenizer/vtp_tokenizer.py:11]() | ImageNet normalization constants |
| `NORMALIZE_HALF` | [generation/tokenizer/vtp_tokenizer.py:10]() | Half normalization constants |

---

## Summary

VTP's latent space is a 16×16×64 representation (f16d64) that achieves 768:1 compression while preserving both semantic and reconstruction information. The space is shaped by three concurrent learning objectives, resulting in latents that are optimized for downstream generation tasks. Pre-computed statistics enable stable DiT training, and flexible normalization schemes support various use cases. This design allows VTP to scale effectively: increased compute investment in pre-training directly improves generation quality.

**Sources:** [README.md:1-252](), [generation/tokenizer/vtp_tokenizer.py:1-112]()

---

