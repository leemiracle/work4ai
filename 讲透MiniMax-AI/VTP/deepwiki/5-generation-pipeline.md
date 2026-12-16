<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 5 Generation Pipeline · fetched 2026-12-14 -->

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generation/tokenizer/vtp_tokenizer.py](generation/tokenizer/vtp_tokenizer.py)

</details>



## Purpose and Scope

The Generation Pipeline describes how VTP serves as a visual tokenizer for training diffusion-based generative models, specifically the LightningDiT framework. This pipeline transforms VTP's pre-trained understanding-focused latent space into a foundation for high-quality image generation.

This page provides an overview of the four-stage pipeline: VTP pre-training, feature extraction, DiT training, and inference. For detailed information about specific components:
- VTP tokenizer wrapper class: see [VTP Tokenizer](#5.1)
- Dataset preparation: see [Extracting Latent Features](#5.2)
- Training diffusion models: see [Training LightningDiT](#5.3)
- Generating images: see [Inference and Sampling](#5.4)
- YAML configuration files: see [Configuration Files](#5.5)

For using VTP as an auto-encoder outside the generation context, see [Auto-encoder Mode](#4.1).

**Sources:** [README.md:210-228](), [generation/tokenizer/vtp_tokenizer.py:1-112]()

## Overview

The generation pipeline demonstrates VTP's key capability: enabling faster convergence and better scaling properties for diffusion models compared to traditional auto-encoders. By training on VTP's understanding-focused latent space (which jointly optimizes contrastive, self-supervised, and reconstruction objectives), diffusion models achieve:

- **3× faster convergence** compared to advanced distillation methods
- **65.8% FID improvement** when scaling VTP pre-training compute
- **2.81 FID** on ImageNet 256×256 with VTP-L + DiT-XL

Traditional auto-encoders focus solely on pixel-level reconstruction, producing latent spaces biased toward low-level information. VTP addresses the "pre-training scaling problem" by creating a latent space that concisely represents high-level semantics, which translates directly to better generation performance.

**Sources:** [README.md:1-177]()

## Pipeline Architecture

The generation pipeline consists of four sequential stages:

```mermaid
graph TB
    subgraph Stage1["Stage 1: VTP Pre-training"]
        S1_Data["Large-scale<br/>Image-Text Data"]
        S1_Train["Multi-objective Training<br/>Contrastive + SSL + Reconstruction"]
        S1_Weights["Pre-trained VTP Weights<br/>HuggingFace Hub<br/>VTP-S/B/L-f16d64"]
        
        S1_Data --> S1_Train
        S1_Train --> S1_Weights
    end
    
    subgraph Stage2["Stage 2: Feature Extraction"]
        S2_Data["ImageNet 256×256"]
        S2_Script["extract_features_vtp.sh"]
        S2_Class["VTP_Tokenizer class"]
        S2_Method["encode_images method"]
        S2_Output["Latent safetensors shards<br/>16×16×64 per image"]
        S2_Stats["latents_stats.pt<br/>mean and std"]
        
        S2_Data --> S2_Script
        S1_Weights --> S2_Class
        S2_Script --> S2_Class
        S2_Class --> S2_Method
        S2_Method --> S2_Output
        S2_Output --> S2_Stats
    end
    
    subgraph Stage3["Stage 3: DiT Training"]
        S3_Config["train_vtp_l_dit_xl.yaml"]
        S3_Script["train_lightningdit_vtp.sh"]
        S3_Model["LightningDiT-XL/B"]
        S3_Loss["Velocity prediction<br/>Transport losses"]
        S3_Ckpt["DiT checkpoint"]
        
        S3_Config --> S3_Script
        S2_Output --> S3_Script
        S2_Stats --> S3_Script
        S3_Script --> S3_Model
        S3_Model --> S3_Loss
        S3_Loss --> S3_Ckpt
    end
    
    subgraph Stage4["Stage 4: Inference"]
        S4_Script["inference_lightningdit_vtp.sh"]
        S4_Sampler["ODE Solver<br/>Dopri5/Euler"]
        S4_Latents["Generated Latents<br/>16×16×64"]
        S4_Decoder["decode_to_images method"]
        S4_Output["Generated Images<br/>256×256"]
        
        S3_Ckpt --> S4_Script
        S4_Script --> S4_Sampler
        S4_Sampler --> S4_Latents
        S4_Latents --> S4_Decoder
        S2_Class --> S4_Decoder
        S4_Decoder --> S4_Output
    end
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
```

**Diagram: Four-Stage Generation Pipeline**

Each stage is independent, allowing researchers to experiment with different configurations without repeating upstream computation:

| Stage | Input | Output | Duration | Reusable |
|-------|-------|--------|----------|----------|
| 1. Pre-training | Image-text pairs | VTP weights | Days-weeks | ✓ Across all datasets |
| 2. Feature Extraction | Raw images | Latent tensors | Hours | ✓ For different DiT sizes |
| 3. DiT Training | Latent tensors | DiT checkpoint | Days | ✓ For inference |
| 4. Inference | Random noise | Generated images | Minutes | ✗ Per generation |

**Sources:** [README.md:210-228](), [generation/tokenizer/vtp_tokenizer.py:14-112]()

## Key Component Interactions

The following diagram shows how code entities interact across the generation pipeline:

```mermaid
graph LR
    subgraph HF["HuggingFace Models"]
        VTPModel["VTPModel<br/>from_pretrained"]
        VTPConfig["VTPConfig"]
    end
    
    subgraph Tokenizer["generation/tokenizer/"]
        VTP_Tok["VTP_Tokenizer class"]
        Encode["encode_images"]
        Decode["decode_to_images"]
        GetLatents["get_reconstruction_latents"]
        DecodeLatents["get_latents_decoded_images"]
    end
    
    subgraph Scripts["generation/scripts/"]
        ExtractSh["extract_features_vtp.sh"]
        TrainSh["train_lightningdit_vtp.sh"]
        InferSh["inference_lightningdit_vtp.sh"]
    end
    
    subgraph Configs["generation/configs/"]
        YamlS["train_vtp_s_dit_xl.yaml"]
        YamlB["train_vtp_b_dit_xl.yaml"]
        YamlL["train_vtp_l_dit_xl.yaml"]
    end
    
    subgraph Data["Data Outputs"]
        Safetensors["*.safetensors shards"]
        Stats["latents_stats.pt"]
        Checkpoint["DiT checkpoint.pt"]
    end
    
    VTPModel --> VTP_Tok
    VTPConfig --> VTP_Tok
    VTP_Tok --> Encode
    VTP_Tok --> Decode
    Encode --> GetLatents
    Decode --> DecodeLatents
    
    ExtractSh --> VTP_Tok
    ExtractSh --> Safetensors
    Safetensors --> Stats
    
    YamlS --> TrainSh
    YamlB --> TrainSh
    YamlL --> TrainSh
    Stats --> TrainSh
    TrainSh --> Checkpoint
    
    Checkpoint --> InferSh
    InferSh --> Decode
```

**Diagram: Code Entity Relationships in Generation Pipeline**

**Sources:** [generation/tokenizer/vtp_tokenizer.py:14-112](), [README.md:214-228]()

## Core Components

### VTP_Tokenizer Class

The `VTP_Tokenizer` class [generation/tokenizer/vtp_tokenizer.py:14-112]() wraps `VTPModel` for generation workflows. It provides:

- **Initialization**: Loads pre-trained VTP weights from HuggingFace paths
- **Image encoding**: `encode_images(images)` method [generation/tokenizer/vtp_tokenizer.py:83-93]() calls `model.get_reconstruction_latents()`
- **Image decoding**: `decode_to_images(z)` method [generation/tokenizer/vtp_tokenizer.py:95-111]() calls `model.get_latents_decoded_images()`
- **Normalization handling**: Supports both ImageNet and 0.5-mean/std normalization schemes

Key attributes:
- `patch_size`: Spatial downsampling factor (default: 16)
- `embed_dim`: Latent feature dimensionality (default: 64)
- `latent_size`: Spatial size of latent representation (e.g., 16×16 for 256×256 input)

See [VTP Tokenizer](#5.1) for detailed API documentation.

**Sources:** [generation/tokenizer/vtp_tokenizer.py:14-112]()

### Shell Scripts

Three bash scripts orchestrate the pipeline:

1. **extract_features_vtp.sh** [README.md:214-217]()
   - Reads raw ImageNet images
   - Uses `VTP_Tokenizer` to encode images to latents
   - Saves latents as sharded safetensors files
   - Computes dataset-level statistics (mean, std)

2. **train_lightningdit_vtp.sh** [README.md:219-222]()
   - Loads pre-extracted latent tensors
   - Trains LightningDiT model on latent space
   - Supports distributed training across GPUs

3. **inference_lightningdit_vtp.sh** [README.md:224-228]()
   - Samples from trained DiT model
   - Decodes latents to images using `VTP_Tokenizer`
   - Supports various ODE solvers and CFG parameters

See [Extracting Latent Features](#5.2), [Training LightningDiT](#5.3), and [Inference and Sampling](#5.4) for detailed usage.

**Sources:** [README.md:210-228]()

### Configuration Files

YAML configuration files specify hyperparameters for DiT training. Available configurations:

| Config File | VTP Model | DiT Model | Purpose |
|-------------|-----------|-----------|---------|
| `train_vtp_s_dit_xl.yaml` | VTP-S | DiT-XL | Smallest VTP, largest DiT |
| `train_vtp_b_dit_xl.yaml` | VTP-B | DiT-XL | Balanced configuration |
| `train_vtp_l_dit_xl.yaml` | VTP-L | DiT-XL | Best generation quality |
| `train_vtp_l_dit_b_demo.yaml` | VTP-L | DiT-B | Demo configuration |

Each configuration references:
- Path to VTP pre-trained weights
- Path to latent statistics (`latents_stats.pt`)
- DiT architecture parameters
- Training hyperparameters (learning rate, batch size, epochs)

See [Configuration Files](#5.5) for detailed parameter descriptions.

**Sources:** [README.md:214-228]()

## Latent Space Properties

VTP encodes 256×256 RGB images to 16×16×64 latent representations:

```
Input Image:    [B, 3, 256, 256]
                      ↓
            VTP Encoder (trunk)
                      ↓
Latent Space:   [B, 64, 16, 16]
                      ↓
            VTP Decoder (pixel_decoder)
                      ↓
Output Image:   [B, 3, 256, 256]
```

The latent space achieves:
- **16× spatial compression**: 256×256 → 16×16
- **Semantic richness**: Joint optimization preserves high-level semantics
- **Reconstruction quality**: rFID of 0.36 for VTP-L
- **Generation efficiency**: 3× faster DiT convergence vs. distillation methods

Latent statistics (mean and standard deviation) computed during feature extraction are used to normalize latents during DiT training, stabilizing the training process.

**Sources:** [generation/tokenizer/vtp_tokenizer.py:45-54](), [README.md:162-163]()

## Scaling Properties

The pipeline demonstrates novel scaling properties when VTP pre-training compute is increased:

| VTP Model | Pre-training Compute | Zero-shot Acc. | Linear Probe | Generation FID (DiT-XL 80ep) |
|-----------|---------------------|----------------|--------------|------------------------------|
| VTP-S | Baseline | 66.7% | 77.5% | 5.46 |
| VTP-B | ~3× | 73.2% | 81.0% | 3.88 |
| VTP-L | ~10× | 78.2% | 85.7% | **2.81** |

Key insight: **Understanding drives generation performance**. By scaling VTP's understanding capabilities (contrastive + SSL objectives), downstream generation quality improves proportionally—a 65.8% FID improvement from VTP-S to VTP-L without changing DiT training specifications.

Traditional auto-encoders show no such scaling properties, stagnating early at 1/10 the compute investment.

**Sources:** [README.md:31-46](), [README.md:137-163]()

## Typical Workflow

A typical generation workflow proceeds as follows:

1. **Select VTP model size** (S/B/L) based on compute budget
2. **Download pre-trained weights** from HuggingFace: `MiniMaxAI/VTP-{Size}-f16d64`
3. **Extract dataset features**:
   ```bash
   bash generation/scripts/extract_features_vtp.sh generation/configs/train_vtp_l_dit_xl.yaml
   ```
   This produces latent tensors and `latents_stats.pt`

4. **Train DiT model**:
   ```bash
   bash generation/scripts/train_lightningdit_vtp.sh generation/configs/train_vtp_l_dit_xl.yaml
   ```
   Monitor training convergence (typically 80-400 epochs)

5. **Generate images**:
   ```bash
   bash generation/scripts/inference_lightningdit_vtp.sh generation/configs/train_vtp_l_dit_xl.yaml
   ```
   Produces 50K samples for FID evaluation

Each stage can be run independently once upstream artifacts are available. This modularity enables rapid experimentation with different DiT architectures, training schedules, and sampling parameters without re-encoding the dataset.

**Sources:** [README.md:210-228]()

## Integration with LightningDiT

The pipeline uses the [LightningDiT](https://github.com/hustvl/LightningDiT) framework, which provides:

- **Velocity prediction**: Flow-based training objective
- **Transport losses**: Improved training dynamics
- **Efficient training**: Optimized implementation for latent-space diffusion
- **Multiple samplers**: Dopri5, Euler, and other ODE solvers

VTP serves as the visual tokenizer that encodes/decodes images to/from the latent space where LightningDiT operates. The combination achieves state-of-the-art generation performance: **2.81 FID** on ImageNet 256×256 with VTP-L + DiT-XL.

The integration is achieved through:
- `VTP_Tokenizer` class providing encoding/decoding APIs
- Configuration files specifying VTP model paths and latent statistics
- Training scripts that load pre-computed latent datasets

**Sources:** [README.md:210-235]()

---

