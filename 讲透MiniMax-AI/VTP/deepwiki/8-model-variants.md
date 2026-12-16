<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 8 Model Variants · fetched 2026-12-14 -->

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generation/configs/train_vtp_b_dit_xl.yaml](generation/configs/train_vtp_b_dit_xl.yaml)
- [generation/configs/train_vtp_l_dit_xl.yaml](generation/configs/train_vtp_l_dit_xl.yaml)
- [generation/configs/train_vtp_s_dit_xl.yaml](generation/configs/train_vtp_s_dit_xl.yaml)

</details>



## Purpose and Scope

This page documents the available pre-trained VTP model variants (VTP-S, VTP-B, VTP-L), their architectural specifications, parameter counts, and performance characteristics. Each variant represents a different scale of the VTP architecture, offering different trade-offs between computational cost and performance across understanding, reconstruction, and generation tasks.

For information about how to use these models programmatically, see [VTP Model Usage](#4). For details about the generation pipeline configurations that use these variants, see [Configuration Files](#5.5). For understanding the latent space properties shared across all variants, see [Understanding Latent Spaces](#9).

---

## Available Model Variants

VTP provides three pre-trained model variants with increasing capacity:

| Variant | Size | HuggingFace Model ID |
|---------|------|---------------------|
| VTP-S | Small | `MiniMaxAI/VTP-Small-f16d64` |
| VTP-B | Base | `MiniMaxAI/VTP-Base-f16d64` |
| VTP-L | Large | `MiniMaxAI/VTP-Large-f16d64` |

All variants use the **f16d64** latent format, which represents:
- **f16**: 16x spatial downsampling (256×256 images → 16×16 latent grids)
- **d64**: 64-dimensional latent channels per spatial location

**Sources:** [README.md:50-54]()

---

## Model Architecture Components

Each VTP variant consists of three trainable components that are jointly optimized during pre-training:

```mermaid
graph TB
    subgraph VTP_Variant["VTP Model Variant"]
        VE["Vision Encoder (trunk)<br/>~300M params (L)"]
        PD["Pixel Decoder<br/>~50M params (L)"]
        TE["Text Encoder (text_transformer)<br/>~60M params (L)"]
    end
    
    subgraph Capabilities["Three Learning Paradigms"]
        SSL["Self-Supervised Learning<br/>get_last_layer_feature()"]
        CLIP["Contrastive Learning<br/>get_clip_image_feature()"]
        RECON["Reconstruction Learning<br/>get_reconstruction_latents()"]
    end
    
    VE --> SSL
    VE --> CLIP
    VE --> RECON
    TE --> CLIP
    VE --> PD
    PD --> RECON
    
    subgraph Outputs["Output Types"]
        SSL_OUT["SSL Features<br/>(B, 1024)"]
        CLIP_OUT["Image Embeddings<br/>(B, 1024)"]
        LAT["Latents<br/>(B, 16, 16, 64)"]
    end
    
    SSL --> SSL_OUT
    CLIP --> CLIP_OUT
    RECON --> LAT
```

**Diagram: Component Architecture of VTP Variants**

The three components scale differently across variants:

- **Vision Encoder (`trunk`)**: The primary visual feature extractor, based on DINOv3 architecture. This is the largest component and scales most significantly across variants.
- **Pixel Decoder (`pixel_decoder`)**: Reconstructs images from latent representations. Shared decoder architecture across variants with moderate parameter count.
- **Text Encoder (`text_transformer`)**: Encodes text prompts for contrastive learning. Maintains relatively consistent size across variants.

**Sources:** [README.md:76-80]()

---

## Parameter Counts by Variant

The following table shows approximate parameter counts for each component across the three variants:

| Component | VTP-S | VTP-B | VTP-L |
|-----------|-------|-------|-------|
| Vision Encoder | ~100M | ~200M | ~300M |
| Pixel Decoder | ~50M | ~50M | ~50M |
| Text Encoder | ~60M | ~60M | ~60M |
| **Total** | **~210M** | **~310M** | **~410M** |

To inspect parameter counts programmatically:

```python
from vtp.models.vtp_hf import VTPModel

model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

def count_params(m): 
    return sum(p.numel() for p in m.parameters()) / 1e6

print(f"Vision Encoder: {count_params(model.trunk):.1f}M")
print(f"Pixel Decoder:  {count_params(model.pixel_decoder):.1f}M")
print(f"Text Encoder:   {count_params(model.text_transformer):.1f}M")
```

**Sources:** [README.md:76-80]()

---

## Performance Metrics

The three VTP variants demonstrate clear scaling properties across all evaluation tasks:

### Comprehensive Performance Table

| Model | Zero-shot Acc. | Linear Probing | rFID | LightningDiT-XL 80ep FID-50K |
|-------|----------------|----------------|------|------------------------------|
| **VTP-S-f16d64** | 66.7 | 77.5 | 0.98 | 5.46 |
| **VTP-B-f16d64** | 73.2 | 81.0 | 0.74 | 3.88 |
| **VTP-L-f16d64** | 78.2 | 85.7 | 0.36 | 2.81 |

**Key Observations:**

1. **Understanding Tasks Scale Consistently**: Both zero-shot classification and linear probing improve substantially with model size
2. **Reconstruction Quality Improves**: Lower rFID (better) with larger models, from 0.98 (S) to 0.36 (L)
3. **Generation Benefits Most**: FID improves by 65.8% from VTP-S to VTP-L (5.46 → 2.81)
4. **VTP-L Competitive Profile**: Achieves 78.2% zero-shot accuracy (approaching CLIP at 75.5%) while maintaining strong reconstruction (0.36 rFID) and best-in-class generation (2.81 FID)

**Sources:** [README.md:137-163]()

---

## Model Variant Selection Matrix

```mermaid
graph LR
    subgraph Variant_Selection["Model Variant Selection"]
        USE_CASE["Use Case Requirements"]
        
        subgraph Small["VTP-S<br/>Small Scale"]
            S_CASE["Limited compute<br/>Fast prototyping"]
            S_PERF["66.7% zero-shot<br/>5.46 FID"]
        end
        
        subgraph Base["VTP-B<br/>Balanced"]
            B_CASE["Balanced performance<br/>Moderate resources"]
            B_PERF["73.2% zero-shot<br/>3.88 FID"]
        end
        
        subgraph Large["VTP-L<br/>Best Performance"]
            L_CASE["Production quality<br/>Maximum performance"]
            L_PERF["78.2% zero-shot<br/>2.81 FID"]
        end
    end
    
    USE_CASE --> S_CASE
    USE_CASE --> B_CASE
    USE_CASE --> L_CASE
    
    S_CASE --> S_PERF
    B_CASE --> B_PERF
    L_CASE --> L_PERF
```

**Diagram: Model Variant Selection Guide**

**Sources:** [README.md:137-163]()

---

## HuggingFace Model Identifiers

All VTP variants are hosted on HuggingFace Hub under the `MiniMaxAI` organization:

### Loading Models from HuggingFace

```python
from vtp.models.vtp_hf import VTPModel, VTPConfig

# Load VTP-Small
model_s = VTPModel.from_pretrained("MiniMaxAI/VTP-Small-f16d64")

# Load VTP-Base
model_b = VTPModel.from_pretrained("MiniMaxAI/VTP-Base-f16d64")

# Load VTP-Large
model_l = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

# All models can be used with the same API
model = model_l.eval()
```

### Model Path Configuration

In generation configuration files, specify the local or HuggingFace path:

```yaml
vae:
  model_name: vtp
  hf_model_path: /path/to/pretrained/vtp-l-hf  # or use HuggingFace ID
  downsample_ratio: 16
  normalize_type: imagenet
```

**Sources:** [README.md:50-54](), [README.md:73]()

---

## Configuration File Mappings

Each VTP variant has dedicated configuration files for generation pipeline integration:

```mermaid
graph TB
    subgraph VTP_Models["VTP Model Variants"]
        VTP_S["VTP-S-f16d64<br/>MiniMaxAI/VTP-Small-f16d64"]
        VTP_B["VTP-B-f16d64<br/>MiniMaxAI/VTP-Base-f16d64"]
        VTP_L["VTP-L-f16d64<br/>MiniMaxAI/VTP-Large-f16d64"]
    end
    
    subgraph Config_Files["Generation Config Files"]
        CFG_S["train_vtp_s_dit_xl.yaml"]
        CFG_B["train_vtp_b_dit_xl.yaml"]
        CFG_L["train_vtp_l_dit_xl.yaml"]
        CFG_L_DEMO["train_vtp_l_dit_b_demo.yaml"]
    end
    
    subgraph Latent_Stats["Latent Statistics"]
        STATS_S["vtp_s/latents_stats.pt"]
        STATS_B["vtp_b/latents_stats.pt"]
        STATS_L["vtp_l/latents_stats.pt"]
    end
    
    subgraph DiT_Models["DiT Architectures"]
        DIT_XL["DiT-XL/1<br/>Extra Large"]
        DIT_B["DiT-B<br/>Base Demo"]
    end
    
    VTP_S --> STATS_S
    VTP_B --> STATS_B
    VTP_L --> STATS_L
    
    STATS_S --> CFG_S
    STATS_B --> CFG_B
    STATS_L --> CFG_L
    STATS_L --> CFG_L_DEMO
    
    VTP_S --> CFG_S
    VTP_B --> CFG_B
    VTP_L --> CFG_L
    VTP_L --> CFG_L_DEMO
    
    DIT_XL --> CFG_S
    DIT_XL --> CFG_B
    DIT_XL --> CFG_L
    DIT_B --> CFG_L_DEMO
```

**Diagram: Configuration File Organization by Variant**

### Configuration File Details

| Config File | VTP Variant | DiT Model | Latent Stats Path | Purpose |
|-------------|-------------|-----------|-------------------|---------|
| `train_vtp_s_dit_xl.yaml` | VTP-S | DiT-XL/1 | `generation/latent_stats/vtp_s` | Small-scale training |
| `train_vtp_b_dit_xl.yaml` | VTP-B | DiT-XL/1 | `generation/latent_stats/vtp_b` | Base-scale training |
| `train_vtp_l_dit_xl.yaml` | VTP-L | DiT-XL/1 | `generation/latent_stats/vtp_l` | Full-scale training |
| `train_vtp_l_dit_b_demo.yaml` | VTP-L | DiT-B | `generation/latent_stats/vtp_l` | Demo configuration |

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml](), [generation/configs/train_vtp_b_dit_xl.yaml](), [generation/configs/train_vtp_l_dit_xl.yaml]()

---

## Variant-Specific Configuration Parameters

Different VTP variants use slightly different hyperparameters for optimal generation performance:

### Log-Normal Distribution Parameters

Each variant uses variant-specific log-normal distribution parameters for timestep sampling during DiT training:

| Variant | `lognorm_mu` | `lognorm_sigma` | Configuration File |
|---------|--------------|-----------------|-------------------|
| VTP-S | -0.5 | 1.25 | `train_vtp_s_dit_xl.yaml` |
| VTP-B | -0.5 | 1.25 | `train_vtp_b_dit_xl.yaml` |
| VTP-L | -0.75 | 1.0 | `train_vtp_l_dit_xl.yaml` |

Configuration example for VTP-L:

```yaml
transport:
  loss_weight: null
  path_type: Linear
  prediction: velocity
  use_cosine_loss: true
  use_lognorm: true
  lognorm_mu: -0.75      # VTP-L specific
  lognorm_sigma: 1.0     # VTP-L specific
```

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml:51-54](), [generation/configs/train_vtp_b_dit_xl.yaml:51-54](), [generation/configs/train_vtp_l_dit_xl.yaml:51-54]()

---

## Shared Configuration Parameters

All variants share the following common settings for generation:

### VAE Configuration (Consistent Across Variants)

```yaml
vae:
  downsample_ratio: 16          # All use f16 spatial compression
  model_name: vtp               # Model type identifier
  normalize_type: imagenet      # ImageNet normalization
  per_proc_batch_size: 50       # Batch size per process
```

### Model Configuration (Consistent Across Variants)

```yaml
model:
  in_chans: 64                  # f16d64: 64 latent channels
  model_type: LightningDiT-XL/1 # DiT architecture
  use_qknorm: false
  use_rmsnorm: true
  use_rope: true
  use_swiglu: true
```

### Data Configuration (Consistent Across Variants)

```yaml
data:
  image_size: 256               # Input image resolution
  latent_multiplier: 1.0        # Latent scaling factor
  latent_norm: true             # Enable latent normalization
  num_classes: 1000             # ImageNet-1K
```

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:1-61]()

---

## Latent Space Properties by Variant

```mermaid
graph TB
    subgraph Input["Input Image"]
        IMG["256x256x3<br/>RGB Image"]
    end
    
    subgraph Encoding["VTP Encoding Process"]
        ENC_S["VTP-S Encoder<br/>~100M params"]
        ENC_B["VTP-B Encoder<br/>~200M params"]
        ENC_L["VTP-L Encoder<br/>~300M params"]
    end
    
    subgraph Latent["Shared Latent Format"]
        LAT["16x16x64<br/>f16d64 latents"]
        NORM["Normalized using<br/>variant-specific stats"]
    end
    
    subgraph Stats["Latent Statistics"]
        STATS_S["vtp_s/latents_stats.pt<br/>mean, std for VTP-S"]
        STATS_B["vtp_b/latents_stats.pt<br/>mean, std for VTP-B"]
        STATS_L["vtp_l/latents_stats.pt<br/>mean, std for VTP-L"]
    end
    
    IMG --> ENC_S
    IMG --> ENC_B
    IMG --> ENC_L
    
    ENC_S --> LAT
    ENC_B --> LAT
    ENC_L --> LAT
    
    LAT --> NORM
    
    NORM --> STATS_S
    NORM --> STATS_B
    NORM --> STATS_L
```

**Diagram: Latent Space Encoding Across Variants**

All VTP variants produce latents in the same f16d64 format, but:

1. **Different Statistical Properties**: Each variant's latent space has different mean/std statistics computed on ImageNet
2. **Variant-Specific Normalization**: DiT training normalizes latents using variant-specific statistics
3. **Consistent Spatial Compression**: All variants use 16x downsampling (256×256 → 16×16)
4. **Consistent Channel Dimensionality**: All variants produce 64-channel latents

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml:4](), [generation/configs/train_vtp_b_dit_xl.yaml:4](), [generation/configs/train_vtp_l_dit_xl.yaml:4]()

---

## Using Different Variants

### Quick Start Example for Each Variant

```python
from vtp.models.vtp_hf import VTPModel
from PIL import Image
from torchvision import transforms

# Choose variant
variant = "Large"  # or "Small", "Base"
model_path = f"MiniMaxAI/VTP-{variant}-f16d64"

# Load model
model = VTPModel.from_pretrained(model_path).eval()

# Prepare image
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406], 
        std=[0.229, 0.224, 0.225]
    )
])
image = preprocess(Image.open("example.png")).unsqueeze(0)

# All variants use the same API
with torch.no_grad(), torch.autocast("cuda"):
    # Auto-encoder mode
    latents = model.get_reconstruction_latents(image)
    
    # CLIP mode  
    image_features = model.get_clip_image_feature(image, normalize=True)
    
    # SSL mode
    features = model.get_last_layer_feature(image)
```

### Variant-Specific Use Cases

**VTP-S (Small)**
- **Best for**: Rapid prototyping, resource-constrained environments
- **Trade-off**: Lower accuracy but faster inference (~100M vision encoder params)
- **Typical use**: Initial experiments, demo applications

**VTP-B (Base)**
- **Best for**: Balanced performance/cost, production with moderate requirements
- **Trade-off**: Good accuracy with reasonable resource usage (~200M vision encoder params)
- **Typical use**: Production systems with quality requirements

**VTP-L (Large)**
- **Best for**: Maximum quality, research benchmarking, high-end production
- **Trade-off**: Highest accuracy but largest model (~300M vision encoder params)
- **Typical use**: State-of-art results, quality-critical applications

**Sources:** [README.md:61-131]()

---

## Scaling Properties Demonstrated

The VTP model family demonstrates effective scaling across three dimensions:

### 1. Parameter Scaling

```mermaid
graph LR
    subgraph Scaling["Parameter Scaling Results"]
        PARAMS["Parameter Count"]
        
        subgraph Metrics["Performance Metrics"]
            ZERO["Zero-Shot Accuracy"]
            LINEAR["Linear Probing"]
            RFID["Reconstruction rFID"]
            FID["Generation FID"]
        end
    end
    
    PARAMS -->|"~100M → ~410M"| ZERO
    PARAMS -->|"~100M → ~410M"| LINEAR
    PARAMS -->|"~100M → ~410M"| RFID
    PARAMS -->|"~100M → ~410M"| FID
    
    ZERO -->|"66.7% → 78.2%<br/>+17.2%"| Z_RESULT["Understanding ↑"]
    LINEAR -->|"77.5% → 85.7%<br/>+10.6%"| L_RESULT["Representation ↑"]
    RFID -->|"0.98 → 0.36<br/>-63.3%"| R_RESULT["Reconstruction ↑"]
    FID -->|"5.46 → 2.81<br/>-48.5%"| F_RESULT["Generation ↑"]
```

**Diagram: Performance Scaling Across Model Variants**

### 2. Scaling Law Summary

| Metric | VTP-S | VTP-B | VTP-L | Improvement (S→L) |
|--------|-------|-------|-------|-------------------|
| Zero-Shot | 66.7% | 73.2% | 78.2% | +17.2% |
| Linear Probe | 77.5% | 81.0% | 85.7% | +10.6% |
| rFID | 0.98 | 0.74 | 0.36 | -63.3% (lower is better) |
| Generation FID | 5.46 | 3.88 | 2.81 | -48.5% (lower is better) |

**Key Insight**: Generation benefits most from VTP scaling (48.5% FID improvement), demonstrating that understanding-focused pre-training directly improves downstream generation quality.

**Sources:** [README.md:137-163](), [README.md:33-42]()

---

## Comparison with Other Methods

### VTP Variants vs. Specialized Models

| Model Type | Zero-shot | Linear Probe | rFID | Generation FID |
|------------|-----------|--------------|------|----------------|
| **Understanding-Only Models** |
| OpenCLIP | 74.0 | - | - | - |
| CLIP | 75.5 | - | - | - |
| SigLIP | **80.5** | - | - | - |
| MAE | - | 85.9 | - | - |
| DINOv2 | - | **86.7** | - | - |
| **Reconstruction-Only Models** |
| VA-VAE-f16d64 | - | - | **0.15** | - |
| **Multi-Purpose Models** |
| UniTok | 70.8 | - | 0.41 | - |
| VILA-U | 73.3 | - | 1.80 | - |
| RAE-f16d768 | - | 84.5 | 0.57 | 4.28 |
| **VTP Variants** |
| VTP-S-f16d64 | 66.7 | 77.5 | 0.98 | 5.46 |
| VTP-B-f16d64 | 73.2 | 81.0 | 0.74 | 3.88 |
| VTP-L-f16d64 | 78.2 | 85.7 | 0.36 | **2.81** |

**Key Advantages of VTP Variants**:
- **Unified Model**: Single set of weights serves three purposes (CLIP, SSL, reconstruction)
- **Best Generation**: VTP-L achieves lowest FID (2.81) while maintaining competitive understanding metrics
- **Scalable**: Clear progression from S→B→L shows effective parameter scaling

**Sources:** [README.md:137-163]()

---

## Summary

VTP provides three model variants (S, B, L) that demonstrate effective scaling across all evaluation dimensions:

| Variant | Parameters | Best Use Case | Key Strength |
|---------|-----------|---------------|--------------|
| **VTP-S** | ~210M | Prototyping | Fast, resource-efficient |
| **VTP-B** | ~310M | Production | Balanced performance/cost |
| **VTP-L** | ~410M | Research/High-end | Best-in-class generation |

All variants:
- Share the same f16d64 latent format
- Support identical APIs (`get_reconstruction_latents`, `get_clip_image_feature`, `get_last_layer_feature`)
- Are available on HuggingFace Hub under `MiniMaxAI` organization
- Can be used interchangeably in generation pipelines with appropriate configuration files

**Sources:** [README.md:1-252](), [generation/configs/]()

---

