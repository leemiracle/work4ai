<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 1 Home · fetched 2026-12-14 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This wiki documents **VTP (Visual Tokenizer Pre-training)**, a unified framework for training visual tokenizers that serve both understanding and generation tasks. VTP addresses the fundamental "pre-training scaling problem" in visual tokenizers by jointly optimizing three learning paradigms: contrastive learning, self-supervised learning, and reconstruction learning.

This page provides an architectural overview of VTP, its core problem statement, and the three-paradigm approach. For installation and setup details, see [Getting Started](#2). For detailed explanations of the learning paradigms, see [Core Concepts](#3). For practical usage examples, see [VTP Model Usage](#4) and [Generation Pipeline](#5).

**Sources:** [README.md:1-26]()

---

## The Pre-training Scaling Problem

VTP addresses a critical limitation in existing visual tokenizers: **better pixel-level reconstruction accuracy does not translate to higher-quality generation**. Traditional auto-encoders (VAEs) trained solely on reconstruction objectives produce latent spaces biased toward low-level pixel information, making them ineffective for generative models like diffusion transformers.

This creates the **pre-training scaling problem**: investing extensive compute into traditional visual tokenizer pre-training yields minimal improvements in downstream generation performance. VTP solves this by recognizing that effective generative latent spaces must concisely represent high-level semantics, not just low-level pixel accuracy.

### Key Findings

| Finding | Impact |
|---------|--------|
| Understanding drives generation | Joint optimization with contrastive and SSL losses creates semantically rich latent spaces |
| Improved scaling properties | Generation quality scales effectively with compute, parameters, and data invested in VTP pre-training |
| 65.8% FID improvement | Solely increasing VTP pre-training compute (same DiT training spec) improves generation, while traditional auto-encoders stagnate at 1/10 FLOPs |
| 3× faster convergence | VTP achieves competitive generation quality 3× faster than advanced distillation methods |

**Sources:** [README.md:166-173]()

---

## VTP Architecture: Three-Paradigm Learning

VTP integrates three learning objectives into a unified pre-training framework, creating a latent space that balances high-level semantics with low-level detail:

```mermaid
graph TB
    subgraph Input["Input Data"]
        Images["Images<br/>(256×256)"]
        Text["Image-Text Pairs"]
    end
    
    subgraph VTPArchitecture["VTP Model Architecture"]
        VisionEncoder["Vision Encoder<br/>model.trunk<br/>(~300M params)"]
        PixelDecoder["Pixel Decoder<br/>model.pixel_decoder<br/>(~50M params)"]
        TextEncoder["Text Encoder<br/>model.text_transformer<br/>(~60M params)"]
    end
    
    subgraph Paradigms["Three Learning Paradigms"]
        Contrastive["Contrastive Learning<br/>CLIP-style alignment"]
        SSL["Self-Supervised Learning<br/>DINOv2-style features"]
        Reconstruction["Reconstruction Learning<br/>Pixel-level accuracy"]
    end
    
    subgraph Latent["Unified Latent Space"]
        LatentSpace["f16d64 Latents<br/>(16×16×64)"]
    end
    
    Images --> VisionEncoder
    Text --> TextEncoder
    
    VisionEncoder --> Contrastive
    TextEncoder --> Contrastive
    VisionEncoder --> SSL
    VisionEncoder --> LatentSpace
    LatentSpace --> PixelDecoder
    PixelDecoder --> Reconstruction
    
    Contrastive -.->|High-level semantics| LatentSpace
    SSL -.->|Feature quality| LatentSpace
    Reconstruction -.->|Low-level detail| LatentSpace
```

**Diagram: VTP Three-Paradigm Architecture - Code Entity Mapping**

The `VTPModel` class ([vtp/models/vtp_hf.py]()) contains three primary components that map directly to the learning paradigms:

- **`model.trunk`**: Vision encoder shared across all three objectives, outputs features for contrastive, SSL, and reconstruction
- **`model.text_transformer`**: Text encoder for contrastive learning (CLIP-style)
- **`model.pixel_decoder`**: Decoder for reconstruction learning, converts latents back to pixels

**Sources:** [README.md:34-42](), [README.md:76-80]()

---

## Core Components and Their Roles

```mermaid
graph LR
    subgraph VTPModel["VTPModel Class"]
        Config["VTPConfig<br/>vtp_hf.py"]
        Trunk["trunk: VisionTransformer<br/>Shared encoder"]
        PD["pixel_decoder: Decoder<br/>Latent → Image"]
        TextTrans["text_transformer: TextEncoder<br/>Text → Features"]
    end
    
    subgraph APIs["API Methods"]
        ReconLatents["get_reconstruction_latents()"]
        DecodeImages["get_latents_decoded_images()"]
        ClipImage["get_clip_image_feature()"]
        ClipText["get_clip_text_feature()"]
        LastLayer["get_last_layer_feature()"]
        IntermediateLayers["get_intermediate_layers_feature()"]
    end
    
    Trunk --> ReconLatents
    Trunk --> ClipImage
    Trunk --> LastLayer
    Trunk --> IntermediateLayers
    PD --> DecodeImages
    TextTrans --> ClipText
    
    ReconLatents -.->|Auto-encoder| UseCase1["Image Reconstruction<br/>rFID: 0.36"]
    ClipImage -.->|Zero-shot| UseCase2["Classification<br/>Acc: 78.2%"]
    ClipText -.->|Zero-shot| UseCase2
    LastLayer -.->|Features| UseCase3["Linear Probing<br/>Acc: 85.7%"]
    IntermediateLayers -.->|Features| UseCase3
```

**Diagram: VTPModel Code Structure and Usage Modes**

### Component Parameter Counts

The model architecture is composed of three distinct modules with the following parameter distributions (for VTP-L):

| Component | Parameter Count | Role |
|-----------|----------------|------|
| `model.trunk` | ~300M | Vision encoder, shared across all three learning paradigms |
| `model.pixel_decoder` | ~50M | Decodes latents back to pixel space for reconstruction |
| `model.text_transformer` | ~60M | Encodes text for contrastive learning |

These can be inspected programmatically as shown in [README.md:77-80]().

**Sources:** [README.md:73-131]()

---

## Three Usage Modes

VTP provides three distinct usage modes, each leveraging a different aspect of the multi-paradigm training:

### 1. Auto-encoder Mode

Encodes images to `f16d64` latents and decodes back to pixels. Achieves **rFID 0.36** on ImageNet reconstruction.

**Key Methods:**
- `model.get_reconstruction_latents(image)` - Encodes to latents ([README.md:97]())
- `model.get_latents_decoded_images(latents)` - Decodes to images ([README.md:98]())

**Typical Use:** Visual tokenization for generation models. See [Auto-encoder Mode](#4.1) for details.

### 2. Zero-shot Classification

Uses CLIP-style contrastive learning for zero-shot classification. Achieves **78.2% accuracy** on ImageNet.

**Key Methods:**
- `model.get_clip_image_feature(image, normalize=True)` - Image embeddings ([README.md:109]())
- `model.get_clip_text_feature(text, normalize=True)` - Text embeddings ([README.md:110]())

**Typical Use:** Zero-shot image classification with text prompts. See [Zero-Shot Classification](#4.2) for details.

### 3. SSL Feature Extraction

Extracts self-supervised learning features for downstream tasks. Achieves **85.7% accuracy** with linear probing on ImageNet.

**Key Methods:**
- `model.get_last_layer_feature(image)` - Final layer features ([README.md:119]())
- `model.get_intermediate_layers_feature(image, n=4)` - Multi-layer features ([README.md:124-126]())

**Typical Use:** Feature extraction for linear probing or other downstream tasks. See [Feature Extraction](#4.3) for details.

**Sources:** [README.md:89-131]()

---

## Model Variants

VTP is available in three sizes, all using the `f16d64` latent format (16×16 spatial resolution, 64 channels):

| Model | HuggingFace ID | Zero-shot Acc. | Linear Probing | rFID | Generation FID |
|-------|---------------|----------------|----------------|------|----------------|
| **VTP-S-f16d64** | `MiniMaxAI/VTP-Small-f16d64` | 66.7% | 77.5% | 0.98 | 5.46 |
| **VTP-B-f16d64** | `MiniMaxAI/VTP-Base-f16d64` | 73.2% | 81.0% | 0.74 | 3.88 |
| **VTP-L-f16d64** | `MiniMaxAI/VTP-Large-f16d64` | 78.2% | 85.7% | 0.36 | **2.81** |

All models are available on HuggingFace and can be loaded using:

```python
from vtp.models.vtp_hf import VTPModel
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
```

The generation FID scores are measured using LightningDiT-XL trained for 80 epochs without classifier-free guidance. For more details on model variants, see [Model Variants](#8).

**Sources:** [README.md:48-55](), [README.md:137-163]()

---

## Performance Benchmarks

VTP achieves competitive performance across all three paradigms compared to specialized models:

### Understanding Tasks

- **Zero-shot Classification:** 78.2% (VTP-L), competitive with CLIP (75.5%) and approaching SigLIP (80.5%)
- **Linear Probing:** 85.7% (VTP-L), approaching DINOv2 (86.7%) and MAE (85.9%)

### Reconstruction Quality

- **rFID:** 0.36 (VTP-L), better than UniTok (0.41) and competitive with VA-VAE-f16d32 (0.28)

### Generation Quality

- **LightningDiT FID-50K:** 2.81 (VTP-L + DiT-XL, 80 epochs, no CFG), significantly outperforming VA-VAE-f16d32 (4.29) and RAE-f16d768 (4.28)

The key insight is that VTP achieves strong performance across **all three tasks simultaneously** from a single set of weights, demonstrating the effectiveness of joint multi-paradigm optimization.

**Sources:** [README.md:137-163]()

---

## Repository Structure

```mermaid
graph TB
    subgraph Core["Core VTP System"]
        VTPModels["vtp/models/<br/>vtp_hf.py<br/>VTPModel, VTPConfig"]
        VTPTokenizers["vtp/tokenizers/<br/>get_tokenizer()"]
    end
    
    subgraph Generation["Generation System"]
        GenScripts["generation/scripts/<br/>extract_features_vtp.sh<br/>train_lightningdit_vtp.sh<br/>inference_lightningdit_vtp.sh"]
        GenConfigs["generation/configs/<br/>train_vtp_*_dit_*.yaml"]
        GenTools["generation/tools/<br/>extract_features_vtp.py<br/>train_lightningdit_vtp.py<br/>inference_lightningdit_vtp.py"]
        VTPTokenizer["generation/VTP_Tokenizer.py<br/>VTP_Tokenizer class"]
    end
    
    subgraph Evaluation["Evaluation System"]
        EvalScripts["scripts/<br/>test_zero_shot_hf.sh<br/>test_linear_probing_hf.sh<br/>test_reconstruction_hf.sh"]
        EvalTools["tools/<br/>test_zero_shot_hf.py<br/>test_linear_probing_hf.py<br/>test_reconstruction_hf.py"]
        ToolsPackage["tools/__init__.py<br/>zero_shot, linear_probing,<br/>reconstruction modules"]
    end
    
    VTPModels --> VTPTokenizer
    VTPModels --> EvalTools
    VTPTokenizers --> EvalTools
    
    VTPTokenizer --> GenTools
    GenConfigs --> GenTools
    GenScripts --> GenTools
    
    EvalScripts --> EvalTools
    EvalTools --> ToolsPackage
```

**Diagram: Repository Structure and Entry Points**

The codebase is organized into three main systems:

1. **Core VTP System**: Model definitions and tokenizers
2. **Generation System**: LightningDiT integration for image generation (see [Generation Pipeline](#5))
3. **Evaluation System**: Scripts for benchmarking VTP's three capabilities (see [Evaluation and Benchmarking](#6))

**Sources:** [README.md:189-228]()

---

## Quick Start Example

The following example demonstrates all three usage modes in a single script:

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPModel
from vtp.tokenizers import get_tokenizer

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()

# Preprocess image
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])
image = preprocess(Image.open("dog.png")).unsqueeze(0)

# Mode 1: Auto-encoder (reconstruction)
with torch.no_grad():
    latents = model.get_reconstruction_latents(image)  # (B, 16, 16, 64)
    recon = model.get_latents_decoded_images(latents)  # (B, 3, 256, 256)

# Mode 2: Zero-shot classification
tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)
text = tokenizer(["a diagram", "a dog", "a cat", "a person"])
with torch.no_grad():
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text, normalize=True)
    probs = (100.0 * image_features @ text_features.T).softmax(dim=-1)

# Mode 3: SSL feature extraction
with torch.no_grad():
    features = model.get_last_layer_feature(image)
    cls_token = features['cls_token']           # (B, 1024)
    patch_tokens = features['patch_tokens']     # (B, 256, 1024)
```

For complete installation and setup instructions, see [Getting Started](#2).

**Sources:** [README.md:59-131]()

---

## Next Steps

- **Installation:** See [Getting Started](#2) for dependencies and setup
- **Understanding VTP:** See [Core Concepts](#3) for deep dive into the three learning paradigms
- **Using VTP:** See [VTP Model Usage](#4) for detailed API documentation and examples
- **Generation:** See [Generation Pipeline](#5) for using VTP with LightningDiT
- **Evaluation:** See [Evaluation and Benchmarking](#6) for running benchmarks
- **API Reference:** See [API Reference](#7) for complete method documentation
- **Latent Space:** See [Understanding Latent Spaces](#9) for details on the f16d64 format

**Sources:** [README.md:1-252]()

---

