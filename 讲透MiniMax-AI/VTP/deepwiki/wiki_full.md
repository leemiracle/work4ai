# Page: Home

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page covers the installation process for the VTP repository, including dependency setup, git submodule initialization, and accessing pre-trained models from HuggingFace. After completing these steps, you will be able to use VTP models for reconstruction, zero-shot classification, and feature extraction, as well as train generative models using the LightningDiT framework.

For information about using VTP models after installation, see [VTP Model Usage](#4). For training generative models, see [Generation Pipeline](#5). For running evaluations, see [Evaluation and Benchmarking](#6).

## Prerequisites

The VTP repository requires the following environment:

| Requirement | Version/Specification |
|-------------|----------------------|
| Python | 3.10 |
| CUDA | Compatible with PyTorch |
| Package Manager | conda (recommended) |
| Git | For submodule management |

**Sources:** [README.md:182-187]()

## Installation Workflow

The following diagram shows the complete installation process:

```mermaid
graph TD
    START["Start Installation"]
    ENV["Create conda environment<br/>conda create -n vtp python=3.10"]
    ACTIVATE["Activate environment<br/>conda activate vtp"]
    SUBMODULE["Initialize git submodules<br/>git submodule update --init --recursive"]
    DEPS["Install dependencies<br/>pip install -r requirements.txt"]
    MODEL["Download pre-trained models<br/>from HuggingFace"]
    VERIFY["Verify installation<br/>import vtp.models.vtp_hf"]
    END["Installation Complete"]
    
    START --> ENV
    ENV --> ACTIVATE
    ACTIVATE --> SUBMODULE
    SUBMODULE --> DEPS
    DEPS --> MODEL
    MODEL --> VERIFY
    VERIFY --> END
```

**Sources:** [README.md:182-187]()

## Step 1: Create Python Environment

Create a new conda environment with Python 3.10:

```bash
conda create -n vtp python=3.10
conda activate vtp
```

The environment name `vtp` is the standard convention used throughout the repository's documentation and scripts.

**Sources:** [README.md:183-184]()

## Step 2: Initialize Git Submodules

The repository includes the LightningDiT framework as a git submodule, which is required for the generation pipeline. Initialize all submodules:

```bash
git submodule update --init --recursive
```

This command downloads the `LightningDiT` submodule referenced in the repository. The submodule configuration specifies:

- **Submodule path:** `LightningDiT`
- **Repository URL:** `https://github.com/JingfengYao/LightningDiT`

**Sources:** [README.md:185](), [.gitmodules:1-4]()

## Step 3: Install Dependencies

Install all required Python packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

### Core Dependencies

The following table lists the required packages and their purposes:

| Package | Purpose |
|---------|---------|
| `torch` | Core deep learning framework |
| `torchvision` | Vision-specific utilities and transforms |
| `omegaconf` | Configuration management for training scripts |
| `tqdm` | Progress bars for data processing |
| `torchmetrics` | Evaluation metrics computation |
| `timm` | Vision model architectures |
| `scipy` | Scientific computing utilities |
| `pytorch_fid` | FID score calculation for generation evaluation |
| `transformers` | HuggingFace model loading interface |

**Sources:** [requirements.txt:1-9](), [README.md:186]()

## Dependency Architecture

The following diagram shows how VTP's components depend on external packages:

```mermaid
graph TB
    subgraph "Core VTP Components"
        VTPModel["VTPModel<br/>(vtp.models.vtp_hf)"]
        VTPConfig["VTPConfig<br/>(vtp.models.vtp_hf)"]
        Tokenizers["get_tokenizer<br/>(vtp.tokenizers)"]
    end
    
    subgraph "Generation Components"
        VTPTokenizer["VTP_Tokenizer<br/>(generation.tokenizer_vtp)"]
        ExtractFeatures["extract_features_vtp.py"]
        TrainDiT["train_lightningdit_vtp.py"]
        InferenceDiT["inference_lightningdit_vtp.py"]
    end
    
    subgraph "Evaluation Tools"
        ZeroShot["test_zero_shot_hf.py<br/>(tools/)"]
        LinearProbe["test_linear_probing_hf.py<br/>(tools/)"]
        Reconstruction["test_reconstruction_hf.py<br/>(tools/)"]
    end
    
    subgraph "External Dependencies"
        Transformers["transformers<br/>(HuggingFace)"]
        Torch["torch + torchvision"]
        Timm["timm"]
        Metrics["torchmetrics"]
        FID["pytorch_fid"]
        Config["omegaconf"]
    end
    
    VTPModel --> Transformers
    VTPModel --> Torch
    VTPModel --> Timm
    VTPConfig --> Transformers
    
    VTPTokenizer --> VTPModel
    ExtractFeatures --> VTPTokenizer
    ExtractFeatures --> Torch
    TrainDiT --> Config
    TrainDiT --> VTPTokenizer
    InferenceDiT --> VTPTokenizer
    InferenceDiT --> FID
    
    ZeroShot --> VTPModel
    ZeroShot --> Metrics
    LinearProbe --> VTPModel
    LinearProbe --> Metrics
    Reconstruction --> VTPModel
    Reconstruction --> FID
```

**Sources:** [requirements.txt:1-9](), [README.md:70-71]()

## Step 4: Access Pre-trained Models

VTP provides three pre-trained model variants on HuggingFace:

| Model | HuggingFace Repository |
|-------|------------------------|
| VTP-S-f16d64 | `MiniMaxAI/VTP-Small-f16d64` |
| VTP-B-f16d64 | `MiniMaxAI/VTP-Base-f16d64` |
| VTP-L-f16d64 | `MiniMaxAI/VTP-Large-f16d64` |

### Loading Models with HuggingFace

Models are loaded using the `VTPModel.from_pretrained()` method from the `transformers` library interface:

```python
from vtp.models.vtp_hf import VTPModel

# Load from HuggingFace (automatic download)
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

# Or load from local path after manual download
model = VTPModel.from_pretrained("/path/to/MiniMaxAI/VTP-Large-f16d64")
```

The models will be automatically downloaded to your HuggingFace cache directory (typically `~/.cache/huggingface/`) on first use.

**Sources:** [README.md:48-56](), [README.md:73]()

## Step 5: Verify Installation

Test your installation with the following minimal example:

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPConfig, VTPModel

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()

# Print model parameters to verify structure
def count_params(m):
    return sum(p.numel() for p in m.parameters()) / 1e6

print(f"Vision Encoder: {count_params(model.trunk):.1f}M")
print(f"Pixel Decoder:  {count_params(model.pixel_decoder):.1f}M")
print(f"Text Encoder:   {count_params(model.text_transformer):.1f}M")

# Test image preprocessing
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Test forward pass (requires sample image)
# image = preprocess(Image.open("path/to/image.png")).unsqueeze(0)
# with torch.no_grad(), torch.autocast("cuda"):
#     latents = model.get_reconstruction_latents(image)
```

### Expected Output

For VTP-Large-f16d64, you should see:

```
Vision Encoder: ~300M
Pixel Decoder:  ~50M
Text Encoder:   ~60M
```

**Sources:** [README.md:73-80]()

## VTP Model Component Structure

The following diagram maps the high-level VTP architecture to specific code components:

```mermaid
graph TB
    subgraph "VTPModel Class"
        VTPModelClass["VTPModel<br/>(vtp/models/vtp_hf.py)"]
        
        Trunk["model.trunk<br/>(Vision Encoder)"]
        PixelDecoder["model.pixel_decoder<br/>(Pixel Decoder)"]
        TextTransformer["model.text_transformer<br/>(Text Encoder)"]
    end
    
    subgraph "Configuration"
        VTPConfigClass["VTPConfig<br/>(vtp/models/vtp_hf.py)"]
        YAMLConfigs["Training configs<br/>(generation/configs/*.yaml)"]
    end
    
    subgraph "Model Methods"
        ReconLatents["get_reconstruction_latents()"]
        DecodeLatents["get_latents_decoded_images()"]
        ClipImage["get_clip_image_feature()"]
        ClipText["get_clip_text_feature()"]
        LastLayer["get_last_layer_feature()"]
        IntermediateLayers["get_intermediate_layers_feature()"]
    end
    
    VTPModelClass --> Trunk
    VTPModelClass --> PixelDecoder
    VTPModelClass --> TextTransformer
    
    VTPConfigClass --> VTPModelClass
    YAMLConfigs --> VTPConfigClass
    
    VTPModelClass --> ReconLatents
    VTPModelClass --> DecodeLatents
    VTPModelClass --> ClipImage
    VTPModelClass --> ClipText
    VTPModelClass --> LastLayer
    VTPModelClass --> IntermediateLayers
    
    Trunk --> ReconLatents
    Trunk --> ClipImage
    Trunk --> LastLayer
    Trunk --> IntermediateLayers
    
    PixelDecoder --> DecodeLatents
    TextTransformer --> ClipText
```

**Sources:** [README.md:70-131]()

## Directory Structure After Installation

After completing installation, your repository structure should look like this:

```
VTP/
├── generation/
│   ├── configs/                    # Training configuration YAML files
│   ├── scripts/                    # Shell scripts for generation pipeline
│   ├── tokenizer_vtp.py           # VTP_Tokenizer wrapper class
│   ├── extract_features_vtp.py    # Feature extraction script
│   ├── train_lightningdit_vtp.py  # DiT training script
│   └── inference_lightningdit_vtp.py  # DiT inference script
├── LightningDiT/                   # Git submodule (after initialization)
│   └── [LightningDiT repository contents]
├── scripts/
│   ├── test_zero_shot_hf.sh       # Zero-shot evaluation
│   ├── test_linear_probing_hf.sh  # Linear probing evaluation
│   └── test_reconstruction_hf.sh  # Reconstruction evaluation
├── tools/
│   ├── test_zero_shot_hf.py       # Zero-shot evaluation tool
│   ├── test_linear_probing_hf.py  # Linear probing tool
│   └── test_reconstruction_hf.py  # Reconstruction evaluation tool
├── vtp/
│   ├── models/
│   │   └── vtp_hf.py              # VTPModel and VTPConfig classes
│   └── tokenizers/                 # Text tokenizer utilities
├── requirements.txt                # Python dependencies
├── LICENSE                         # MIT License with MiniMax addendum
└── README.md                       # Repository documentation
```

**Sources:** [README.md:1-252](), [.gitmodules:1-4]()

## Common Installation Issues

### Issue: Submodule Not Downloaded

If the `LightningDiT` directory is empty after cloning:

```bash
git submodule update --init --recursive
```

### Issue: CUDA Compatibility

Ensure your PyTorch installation matches your CUDA version. You may need to install PyTorch separately:

```bash
# Example for CUDA 11.8
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue: HuggingFace Access

If models fail to download automatically, you can manually download them:

1. Visit the HuggingFace model page (e.g., `https://huggingface.co/MiniMaxAI/VTP-Large-f16d64`)
2. Use `git lfs` to clone the repository
3. Pass the local path to `VTPModel.from_pretrained()`

**Sources:** [README.md:182-187]()

## Next Steps

After completing installation, you can:

1. **Test VTP's capabilities:** See [VTP Model Usage](#4) for examples of using VTP as an auto-encoder, for zero-shot classification, or feature extraction
2. **Run evaluations:** See [Evaluation and Benchmarking](#6) to reproduce the benchmark results
3. **Train generative models:** See [Generation Pipeline](#5) to train LightningDiT models on VTP latents
4. **Understand the architecture:** See [Core Concepts](#3) for a deep dive into VTP's three-paradigm learning approach

## Quick Start Example

Here is a complete minimal example to verify your installation works:

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPModel

# Load pre-trained model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()

# Prepare image
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])
image = preprocess(Image.open("your_image.png")).unsqueeze(0)

# Test reconstruction
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)

with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)  # Encode
    recon = model.get_latents_decoded_images(latents)  # Decode

recon_image = denormalize(recon[0]).clamp(0, 1).permute(1, 2, 0).cpu().numpy()
Image.fromarray((recon_image * 255).astype("uint8")).save("output.png")
print("Reconstruction saved to output.png")
```

This example demonstrates encoding an image to latents and decoding back to pixel space, verifying that all components are correctly installed.

**Sources:** [README.md:61-100]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical deep-dive into VTP's core innovation: the joint optimization of three learning paradigms and how this solves the pre-training scaling problem in visual tokenizers. For practical usage of the resulting model, see [VTP Model Usage](#4). For details on using VTP in generation pipelines, see [Generation Pipeline](#5).

## The Pre-training Scaling Problem

Traditional visual tokenizers (e.g., VAEs) are trained exclusively with reconstruction objectives, which biases their latent spaces toward low-level pixel information rather than high-level semantics. This creates a fundamental scaling issue: **investing more compute into reconstruction-only pre-training does not improve downstream generation quality**.

### Problem Manifestation

The core issue can be expressed as:

| Training Paradigm | Latent Space Bias | Generation Scalability |
|-------------------|-------------------|------------------------|
| Reconstruction Only | Low-level pixels, texture details | Stagnates at ~1/10 FLOPs |
| Understanding + Reconstruction | High-level semantics + reconstruction | Scales effectively with compute |

As documented in [README.md:168-172](), conventional autoencoders exhibit poor scaling: "better pixel-level accuracy does not lead to higher-quality generation" and "pouring extensive compute into visual tokenizer pre-training translates poorly to improved performance in generation."

### The VTP Solution

VTP addresses this by introducing **understanding-oriented objectives** (contrastive and self-supervised learning) alongside reconstruction. This creates a latent space that balances semantic understanding with pixel-level fidelity, enabling effective scaling:

- **65.8% FID improvement** in downstream generation by scaling VTP pre-training [README.md:172]()
- **3× faster convergence** compared to distillation-based methods [README.md:172]()
- Scaling works across parameters, data, and training compute [README.md:42]()

**Sources**: [README.md:168-172]()

---

## Three Learning Paradigms

VTP jointly optimizes three distinct learning objectives, each targeting different aspects of visual representation:

```mermaid
graph TB
    subgraph Input["Input Data"]
        IMG["Image Batch<br/>(B, 3, 256, 256)"]
        TXT["Text Batch<br/>(B, context_length)"]
    end
    
    subgraph Encoder["VTPModel Architecture"]
        TRUNK["trunk<br/>(Vision Encoder)<br/>~300M params"]
        PD["pixel_decoder<br/>~50M params"]
        TE["text_transformer<br/>(Text Encoder)<br/>~60M params"]
    end
    
    subgraph Objectives["Three Learning Objectives"]
        CONTRA["Contrastive Loss<br/>Image-Text Alignment"]
        SSL["Self-Supervised Loss<br/>DINOv2-style"]
        RECON["Reconstruction Loss<br/>Pixel-level MSE/LPIPS"]
    end
    
    subgraph Outputs["Model Capabilities"]
        CLIP_OUT["get_clip_image_feature()<br/>get_clip_text_feature()"]
        SSL_OUT["get_last_layer_feature()<br/>get_intermediate_layers_feature()"]
        RECON_OUT["get_reconstruction_latents()<br/>get_latents_decoded_images()"]
    end
    
    IMG --> TRUNK
    TXT --> TE
    
    TRUNK --> CONTRA
    TE --> CONTRA
    TRUNK --> SSL
    TRUNK --> PD
    PD --> RECON
    
    CONTRA --> CLIP_OUT
    SSL --> SSL_OUT
    RECON --> RECON_OUT
```

### Paradigm 1: Contrastive Learning

The contrastive objective aligns visual and textual representations, following CLIP-style training. This teaches the model high-level semantic understanding and category discrimination.

| Component | Implementation | Output |
|-----------|----------------|--------|
| Vision Branch | `trunk` (Vision Encoder) | Image embeddings |
| Text Branch | `text_transformer` (Text Encoder) | Text embeddings |
| API Methods | `get_clip_image_feature()`, `get_clip_text_feature()` | Normalized features for similarity |
| Performance | Zero-shot ImageNet classification | 78.2% accuracy (VTP-L) |

The contrastive loss operates in a shared embedding space where semantically similar image-text pairs are pulled together while dissimilar pairs are pushed apart.

**Code References**: [README.md:104-112]() demonstrates zero-shot classification using the contrastive features.

### Paradigm 2: Self-Supervised Learning

The self-supervised objective uses a DINOv2-style approach, learning rich visual features without labels through techniques like masked image modeling or invariance-based learning.

| Component | Implementation | Output |
|-----------|----------------|--------|
| Backbone | `trunk` (Vision Encoder) | Multi-layer feature hierarchy |
| Feature APIs | `get_last_layer_feature()` | CLS token + patch tokens |
|              | `get_intermediate_layers_feature(n=4)` | Multiple layer outputs |
| Performance | Linear probing on ImageNet | 85.7% accuracy (VTP-L) |

The SSL objective enables extraction of both global (`cls_token`) and spatial (`patch_tokens`) features at multiple depths, useful for downstream tasks.

**Code References**: [README.md:115-130]() shows feature extraction APIs.

### Paradigm 3: Reconstruction Learning

The reconstruction objective ensures the latent space retains sufficient low-level information for high-fidelity image reconstruction.

| Component | Implementation | Output |
|-----------|----------------|--------|
| Encoder | `trunk` → latent bottleneck | Compressed representation (f16d64) |
| Decoder | `pixel_decoder` | Reconstructed images |
| Encoding API | `get_reconstruction_latents(images)` | Latent codes |
| Decoding API | `get_latents_decoded_images(latents)` | Reconstructed images |
| Performance | Reconstruction FID (rFID) | 0.36 (VTP-L) |

The f16d64 notation indicates 16× spatial compression (256×256 → 16×16) with 64 latent channels.

**Code References**: [README.md:90-100]() demonstrates the auto-encoder usage.

**Sources**: [README.md:34-42](), [README.md:66-131]()

---

## Joint Optimization Architecture

The three paradigms share the vision encoder (`trunk`) but diverge for their specific tasks:

```mermaid
graph LR
    subgraph Shared["Shared Components"]
        INPUT["Input Images<br/>(B, 3, H, W)"]
        TRUNK["trunk<br/>Vision Encoder<br/>Shared across all 3 objectives"]
    end
    
    subgraph Branch1["Contrastive Branch"]
        PROJ_IMG["Image Projection"]
        TEXT_IN["Text Input"]
        TEXT_ENC["text_transformer"]
        PROJ_TXT["Text Projection"]
        CONTRA_LOSS["Contrastive Loss<br/>InfoNCE"]
    end
    
    subgraph Branch2["SSL Branch"]
        SSL_HEAD["SSL Head<br/>(optional)"]
        SSL_LOSS["Self-Supervised Loss<br/>DINOv2-style"]
    end
    
    subgraph Branch3["Reconstruction Branch"]
        LATENT["Latent Bottleneck<br/>(B, 64, H/16, W/16)"]
        DEC["pixel_decoder"]
        RECON_LOSS["Reconstruction Loss<br/>MSE + LPIPS"]
    end
    
    INPUT --> TRUNK
    
    TRUNK --> PROJ_IMG
    PROJ_IMG --> CONTRA_LOSS
    TEXT_IN --> TEXT_ENC
    TEXT_ENC --> PROJ_TXT
    PROJ_TXT --> CONTRA_LOSS
    
    TRUNK --> SSL_HEAD
    SSL_HEAD --> SSL_LOSS
    
    TRUNK --> LATENT
    LATENT --> DEC
    DEC --> RECON_LOSS
    
    CONTRA_LOSS --> TOTAL["Total Loss = α·L_contra + β·L_ssl + γ·L_recon"]
    SSL_LOSS --> TOTAL
    RECON_LOSS --> TOTAL
```

### Architecture Components

The `VTPModel` class encapsulates all three paradigms:

```
VTPModel
├── trunk (Vision Encoder)           # Shared by all 3 objectives
├── text_transformer (Text Encoder)  # Used for contrastive learning
├── pixel_decoder (Decoder)          # Used for reconstruction
└── [projection heads]               # Task-specific projections
```

Parameter distribution for VTP-L [README.md:76-80]():
- Vision Encoder (`trunk`): ~300M parameters
- Pixel Decoder (`pixel_decoder`): ~50M parameters  
- Text Encoder (`text_transformer`): ~60M parameters

### Training Strategy

The joint optimization balances three objectives through weighted loss terms:

```
L_total = α · L_contrastive + β · L_ssl + γ · L_reconstruction
```

Where:
- `L_contrastive`: Image-text alignment via InfoNCE loss
- `L_ssl`: Self-supervised feature learning (DINOv2-style)
- `L_reconstruction`: Pixel-level fidelity via MSE/LPIPS

This multi-objective training is mentioned in the acknowledgments [README.md:232-233](): "Our pre-training codes are built upon OpenCLIP and DINOv2."

**Sources**: [README.md:76-80](), [README.md:232-236]()

---

## Latent Space Properties

The joint optimization creates a latent space with unique properties that distinguish it from reconstruction-only tokenizers:

### Semantic Richness vs. Reconstruction Fidelity

```mermaid
graph TD
    subgraph Traditional["Traditional VAE Latent Space"]
        TRAD_LAT["Latent Codes"]
        TRAD_PROP["Properties:<br/>- High reconstruction fidelity<br/>- Low semantic structure<br/>- Poor for generation"]
    end
    
    subgraph VTP_Space["VTP Latent Space (f16d64)"]
        VTP_LAT["Latent Codes<br/>(B, 64, 16, 16)"]
        VTP_PROP["Properties:<br/>- Balanced fidelity (rFID: 0.36)<br/>- Rich semantics (78.2% zero-shot)<br/>- Strong features (85.7% linear probe)<br/>- Excellent for generation (FID: 2.81)"]
    end
    
    TRAD_LAT --> TRAD_PROP
    VTP_LAT --> VTP_PROP
```

### Quantitative Comparison

The VTP-L model demonstrates superior balance across all three capabilities:

| Metric | Value | Paradigm Contribution |
|--------|-------|----------------------|
| Zero-shot Accuracy | 78.2% | Contrastive learning |
| Linear Probing Accuracy | 85.7% | Self-supervised learning |
| Reconstruction rFID | 0.36 | Reconstruction learning |
| Generation FID (LightningDiT-XL) | 2.81 | **All three paradigms** |

The generation FID improvement is the key validation: by scaling VTP pre-training while keeping DiT training constant, the system achieves 65.8% FID improvement over baselines [README.md:172]().

### Latent Format: f16d64

The notation "f16d64" specifies the latent space dimensionality:
- **f16**: 16× spatial downsampling (256×256 input → 16×16 latent grid)
- **d64**: 64 latent channels per spatial location

This creates a total latent dimensionality of (64, 16, 16) per image, representing a 256× compression from the input (3×256×256 → 64×16×16).

**Sources**: [README.md:137-163](), [README.md:168-172]()

---

## Scaling Properties

VTP's multi-objective approach enables scaling laws that are absent in reconstruction-only tokenizers:

### Scaling Dimensions

```mermaid
graph TB
    subgraph Scaling["Three Scaling Dimensions"]
        PARAM["Parameter Scaling<br/>VTP-S → VTP-B → VTP-L"]
        DATA["Data Scaling<br/>Larger pre-training datasets"]
        COMPUTE["Compute Scaling<br/>More training FLOPs"]
    end
    
    subgraph Mechanism["Why VTP Scales"]
        UNDER["Understanding Objectives<br/>(Contrastive + SSL)"]
        RICH["Semantically Rich<br/>Latent Space"]
        GEN["Better Generation<br/>Performance"]
    end
    
    subgraph Results["Empirical Results"]
        CONV["3× faster DiT convergence"]
        FID["65.8% FID improvement"]
        SCALE["Scales where VAEs stagnate"]
    end
    
    PARAM --> UNDER
    DATA --> UNDER
    COMPUTE --> UNDER
    
    UNDER --> RICH
    RICH --> GEN
    
    GEN --> CONV
    GEN --> FID
    GEN --> SCALE
```

### Key Scaling Results

From [README.md:34-42](), VTP demonstrates four critical scaling properties:

1. **Same DiT FLOPs, Better Generation**: "Same FLOPs in DiT Training, VTP scaling helps better generation"
2. **VAE Scaling Failure**: "Traditional auto-encoders CANNOT be scaled up for diffusion generative models"
3. **Understanding Drives Scaling**: "Understanding is the key driver for improving the learnability scaling"
4. **Multi-dimensional Scaling**: "Parameter, data and training scalability can be seen while representation learning involved"

### Model Variant Performance

The three VTP variants demonstrate clear parameter scaling:

| Model | Zero-shot | Linear Probe | rFID | Generation FID |
|-------|-----------|--------------|------|----------------|
| VTP-S | 66.7% | 77.5% | 0.98 | 5.46 |
| VTP-B | 73.2% | 81.0% | 0.74 | 3.88 |
| VTP-L | 78.2% | 85.7% | 0.36 | **2.81** |

Each increase in model size improves performance across **all four metrics**, demonstrating that the understanding objectives create a latent space that scales effectively for generation.

**Sources**: [README.md:34-46](), [README.md:160-162]()

---

## Comparison with Specialized Models

VTP's joint optimization approach achieves competitive performance with specialized models trained on single objectives:

### Understanding Tasks

| Model | Training Objective | Zero-shot | Linear Probe |
|-------|-------------------|-----------|--------------|
| OpenCLIP | Contrastive only | 74.0% | - |
| CLIP | Contrastive only | 75.5% | - |
| SigLIP | Contrastive only | **80.5%** | - |
| MAE | SSL only | - | 85.9% |
| DINOv2 | SSL only | - | **86.7%** |
| **VTP-L** | **All three** | **78.2%** | **85.7%** |

VTP achieves near-specialist performance on both tasks from a single model [README.md:150-162]().

### Reconstruction + Generation

| Model | Training Focus | rFID | Generation FID |
|-------|---------------|------|----------------|
| VA-VAE-f16d32 | Reconstruction | 0.28 | 4.29 |
| VA-VAE-f16d64 | Reconstruction | **0.15** | - |
| UniTok | Reconstruction + some understanding | 0.41 | - |
| VILA-U | Reconstruction + some understanding | 1.80 | - |
| RAE-f16d768 | Reconstruction + features | 0.57 | 4.28 |
| **VTP-L** | **All three paradigms** | **0.36** | **2.81** |

VTP demonstrates that incorporating understanding objectives actually **improves** generation performance compared to reconstruction-focused models, despite having comparable reconstruction quality.

**Sources**: [README.md:137-163]()

---

## Summary

The core innovation of VTP is the joint optimization of three learning paradigms:

1. **Contrastive Learning** provides high-level semantic understanding
2. **Self-Supervised Learning** provides rich multi-scale features  
3. **Reconstruction Learning** provides pixel-level fidelity

This combination creates a latent space that:
- Balances semantic richness with reconstruction quality
- Enables effective scaling with compute, parameters, and data
- Dramatically improves downstream generation performance (65.8% FID improvement)
- Maintains strong performance on all three individual tasks

The `VTPModel` architecture implements this through:
- Shared `trunk` (vision encoder) across all objectives
- Task-specific components (`text_transformer`, `pixel_decoder`)
- Unified API for accessing all three capabilities

For practical usage of these capabilities, see [VTP Model Usage](#4). For understanding the resulting latent space format and properties, see [Understanding Latent Spaces](#9).

**Sources**: [README.md:34-42](), [README.md:166-176]()

---

# Page: VTP Model Usage

# VTP Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the `VTPModel` class and its three primary usage modes: auto-encoding (reconstruction), zero-shot classification, and feature extraction. Each mode leverages different components and methods of the VTP architecture to support distinct downstream tasks.

For detailed implementation guides of each usage mode, see:
- Auto-encoder mode with reconstruction examples: [Auto-encoder Mode](#4.1)
- Zero-shot classification with CLIP functionality: [Zero-Shot Classification](#4.2)
- SSL feature extraction for downstream tasks: [Feature Extraction](#4.3)

For information about using VTP as a visual tokenizer in generation pipelines, see [Generation Pipeline](#5).

## VTPModel Architecture

The `VTPModel` class implements VTP's three-paradigm learning approach through three main components:

```mermaid
graph TB
    subgraph "VTPModel Components"
        VTPModel["VTPModel<br/>(from vtp.models.vtp_hf)"]
        
        Trunk["trunk<br/>(Vision Encoder)<br/>~300M params"]
        PixelDecoder["pixel_decoder<br/>(Pixel Decoder)<br/>~50M params"]
        TextTransformer["text_transformer<br/>(Text Encoder)<br/>~60M params"]
        
        VTPModel --> Trunk
        VTPModel --> PixelDecoder
        VTPModel --> TextTransformer
    end
    
    subgraph "Input Processing"
        ImageInput["Image Input<br/>(256x256 RGB)"]
        TextInput["Text Input<br/>(tokenized text)"]
    end
    
    subgraph "Three Usage Modes"
        AutoEncoder["Auto-encoder Mode<br/>Reconstruction"]
        ZeroShot["Zero-Shot Mode<br/>Classification"]
        SSL["SSL Mode<br/>Feature Extraction"]
    end
    
    ImageInput --> Trunk
    TextInput --> TextTransformer
    
    Trunk --> AutoEncoder
    Trunk --> ZeroShot
    Trunk --> SSL
    PixelDecoder --> AutoEncoder
    TextTransformer --> ZeroShot
```

**Sources:** [README.md:76-80]()

## Three Usage Modes

`VTPModel` supports three distinct usage patterns, each accessing different components and methods:

| Usage Mode | Primary Component | Key Methods | Output | Performance Metric |
|------------|------------------|-------------|---------|-------------------|
| **Auto-encoder** | `trunk` + `pixel_decoder` | `get_reconstruction_latents()`<br/>`get_latents_decoded_images()` | Reconstructed images | rFID: 0.36 |
| **Zero-Shot Classification** | `trunk` + `text_transformer` | `get_clip_image_feature()`<br/>`get_clip_text_feature()` | Image-text similarity scores | Accuracy: 78.2% |
| **Feature Extraction** | `trunk` | `get_last_layer_feature()`<br/>`get_intermediate_layers_feature()` | SSL features (CLS + patch tokens) | Linear probing: 85.7% |

**Sources:** [README.md:89-131](), [README.md:137-163]()

## Method-to-Capability Mapping

The following diagram maps `VTPModel` methods to their corresponding capabilities and internal components:

```mermaid
graph LR
    subgraph "Reconstruction Methods"
        GetLatents["get_reconstruction_latents()"]
        DecodeLatents["get_latents_decoded_images()"]
    end
    
    subgraph "CLIP Methods"
        GetImageFeature["get_clip_image_feature()"]
        GetTextFeature["get_clip_text_feature()"]
    end
    
    subgraph "SSL Methods"
        GetLastLayer["get_last_layer_feature()"]
        GetIntermediate["get_intermediate_layers_feature()"]
    end
    
    subgraph "Internal Components"
        TrunkEncode["trunk.forward()<br/>(encode)"]
        PixelDecode["pixel_decoder.forward()<br/>(decode)"]
        TextEncode["text_transformer.forward()"]
    end
    
    subgraph "Outputs"
        Latents["Latent Tensor<br/>(B, 16, 16, 64)"]
        ReconImage["Reconstructed Image<br/>(B, 3, 256, 256)"]
        ClipImage["Image Features<br/>(B, 1024)"]
        ClipText["Text Features<br/>(B, 1024)"]
        SSLFeatures["SSL Features<br/>cls_token + patch_tokens"]
    end
    
    GetLatents --> TrunkEncode
    TrunkEncode --> Latents
    DecodeLatents --> PixelDecode
    PixelDecode --> ReconImage
    
    GetImageFeature --> TrunkEncode
    TrunkEncode --> ClipImage
    GetTextFeature --> TextEncode
    TextEncode --> ClipText
    
    GetLastLayer --> TrunkEncode
    GetIntermediate --> TrunkEncode
    TrunkEncode --> SSLFeatures
```

**Sources:** [README.md:89-131]()

## Loading VTPModel from HuggingFace

The `VTPModel` class supports loading pre-trained weights from HuggingFace Hub. Three model variants are available:

```python
from vtp.models.vtp_hf import VTPConfig, VTPModel

# Load model from HuggingFace
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()

# Model variants:
# - MiniMaxAI/VTP-Small-f16d64
# - MiniMaxAI/VTP-Base-f16d64
# - MiniMaxAI/VTP-Large-f16d64
```

Each variant has different parameter counts and performance characteristics. For detailed specifications, see [Model Variants](#8).

**Sources:** [README.md:73-74](), [README.md:50-54]()

## Model Component Parameters

The `VTPModel` architecture allocates parameters across three components:

```mermaid
graph TB
    subgraph "Parameter Distribution - VTP-Large"
        Total["VTP-Large Total<br/>~410M parameters"]
        
        V["Vision Encoder trunk<br/>~300M params<br/>(73%)"]
        P["Pixel Decoder pixel_decoder<br/>~50M params<br/>(12%)"]
        T["Text Encoder text_transformer<br/>~60M params<br/>(15%)"]
        
        Total --> V
        Total --> P
        Total --> T
    end
    
    subgraph "Usage Access Patterns"
        V --> Mode1["Auto-encoder Mode<br/>(trunk + pixel_decoder)"]
        V --> Mode2["Zero-Shot Mode<br/>(trunk + text_transformer)"]
        V --> Mode3["SSL Mode<br/>(trunk only)"]
        
        P --> Mode1
        T --> Mode2
    end
```

The parameter counts can be inspected programmatically:

```python
def count_params(m):
    return sum(p.numel() for p in m.parameters()) / 1e6

print(f"Vision Encoder: {count_params(model.trunk):.1f}M")
print(f"Pixel Decoder:  {count_params(model.pixel_decoder):.1f}M")
print(f"Text Encoder:   {count_params(model.text_transformer):.1f}M")
```

**Sources:** [README.md:76-80]()

## Input Preprocessing

`VTPModel` expects images to be preprocessed with specific normalization constants:

```python
from torchvision import transforms
from PIL import Image

# Standard preprocessing pipeline
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                        std=[0.229, 0.224, 0.225])
])

# Load and preprocess image
image = preprocess(Image.open("path/to/image.png")).unsqueeze(0)
```

The normalization uses ImageNet statistics and is required for all three usage modes. For reconstruction output, denormalization is needed:

```python
# Denormalization for visualization
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)
```

**Sources:** [README.md:82-95]()

## Inference Context

All `VTPModel` methods should be called within inference context to disable gradient computation and enable automatic mixed precision:

```python
with torch.no_grad(), torch.autocast("cuda"):
    # Auto-encoder mode
    latents = model.get_reconstruction_latents(image)
    reconstructed = model.get_latents_decoded_images(latents)
    
    # Zero-shot mode
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text, normalize=True)
    
    # SSL mode
    features = model.get_last_layer_feature(image)
```

The `torch.autocast("cuda")` context enables mixed precision inference for improved performance.

**Sources:** [README.md:96-98](), [README.md:108-111](), [README.md:117-131]()

## Usage Mode Summary

Each usage mode is designed for specific downstream applications:

| Mode | Application | Typical Workflow | See Details |
|------|-------------|------------------|-------------|
| **Auto-encoder** | Image generation, compression, reconstruction quality testing | Encode image → Process/modify latents → Decode to image | [Auto-encoder Mode](#4.1) |
| **Zero-Shot Classification** | Image classification without training, image-text retrieval, semantic similarity | Encode image + text → Compute similarity → Classify | [Zero-Shot Classification](#4.2) |
| **Feature Extraction** | Transfer learning, linear probing, supervised fine-tuning | Extract features → Train linear classifier → Evaluate | [Feature Extraction](#4.3) |

**Sources:** [README.md:89-131]()

## Quick Start Code Patterns

### Auto-encoder Pattern

```python
# Encode image to latents
latents = model.get_reconstruction_latents(image)  # (B, 16, 16, 64)

# Decode latents to image
reconstructed = model.get_latents_decoded_images(latents)  # (B, 3, 256, 256)
```

### Zero-Shot Classification Pattern

```python
# Get image and text features
image_features = model.get_clip_image_feature(image, normalize=True)
text_features = model.get_clip_text_feature(text_tokens, normalize=True)

# Compute similarity scores
similarity = 100.0 * image_features @ text_features.T
probabilities = similarity.softmax(dim=-1)
```

### Feature Extraction Pattern

```python
# Extract last layer features
features = model.get_last_layer_feature(image)
cls_token = features['cls_token']          # (B, 1024)
patch_tokens = features['patch_tokens']    # (B, 256, 1024)

# Or extract intermediate layers
intermediate = model.get_intermediate_layers_feature(
    image, n=4, return_class_token=True
)
```

**Sources:** [README.md:89-131]()

## Configuration and Model Variants

`VTPModel` is initialized with `VTPConfig`, which specifies architectural parameters. The configuration is automatically loaded when using `from_pretrained()`:

```python
from vtp.models.vtp_hf import VTPConfig, VTPModel

# Automatic configuration loading
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

# Access configuration
print(model.config.text_context_length)  # Text encoder context length
```

For detailed specifications of VTP-S, VTP-B, and VTP-L variants, including parameter counts and performance benchmarks, see [Model Variants](#8).

**Sources:** [README.md:70-74](), [README.md:106]()

---

# Page: Auto-encoder Mode

# Auto-encoder Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents how to use VTPModel in auto-encoder mode for image reconstruction. In this mode, VTP encodes input images into a compressed latent representation and decodes them back to pixel space. This functionality is essential for evaluating reconstruction quality and serves as the foundation for generative modeling workflows.

For using VTP's other capabilities, see [Zero-Shot Classification](#4.2) and [Feature Extraction](#4.3). For using VTP as a visual tokenizer in generative pipelines, see [VTP Tokenizer](#5.1).

**Sources:** [README.md:89-100]()

---

## Architecture Overview

VTP's auto-encoder functionality is implemented through two primary components within the `VTPModel` class:

```mermaid
graph TB
    subgraph "VTPModel Components"
        INPUT["Input Image<br/>(3, 256, 256)"]
        TRUNK["trunk<br/>(Vision Encoder)<br/>~300M params"]
        LATENT["Latent Representation<br/>f16d64<br/>(16, 16, 64)"]
        DECODER["pixel_decoder<br/>(Pixel Decoder)<br/>~50M params"]
        OUTPUT["Reconstructed Image<br/>(3, 256, 256)"]
    end
    
    INPUT --> TRUNK
    TRUNK --> LATENT
    LATENT --> DECODER
    DECODER --> OUTPUT
    
    ENCODE["get_reconstruction_latents()"]
    DECODE["get_latents_decoded_images()"]
    
    TRUNK -.-> ENCODE
    DECODER -.-> DECODE
```

**Component Responsibilities:**

| Component | Role | Parameter Count | Code Entity |
|-----------|------|----------------|-------------|
| Vision Encoder | Compress images to latent space | ~300M | `model.trunk` |
| Pixel Decoder | Reconstruct images from latents | ~50M | `model.pixel_decoder` |

The encoding process compresses a 256×256 RGB image (196,608 values) into a 16×16×64 latent representation (16,384 values), achieving 12× compression while preserving visual fidelity.

**Sources:** [README.md:76-80](), [README.md:89-100]()

---

## Latent Space Format

VTP uses the **f16d64** latent format:

```mermaid
graph LR
    subgraph "f16d64 Specification"
        F["f16<br/>Spatial dimension<br/>16×16 grid"]
        D["d64<br/>Channel dimension<br/>64 channels"]
        SHAPE["Final Shape<br/>(B, 64, 16, 16)"]
    end
    
    F --> SHAPE
    D --> SHAPE
```

**Format Details:**

| Property | Value | Description |
|----------|-------|-------------|
| Spatial Resolution | 16×16 | Downsampled from 256×256 input (16× spatial compression) |
| Channel Dimension | 64 | Latent feature channels |
| Tensor Shape | `(B, 64, 16, 16)` | Batch × Channels × Height × Width |
| Compression Ratio | 12× | Total compression including spatial and channel dimensions |

For more information on latent space properties and statistics, see [Understanding Latent Spaces](#9).

**Sources:** [README.md:52-54]()

---

## Key API Methods

### `get_reconstruction_latents()`

Encodes input images into the f16d64 latent space.

```mermaid
graph LR
    IMAGE["Input Tensor<br/>(B, 3, 256, 256)<br/>Normalized ImageNet"] --> METHOD["get_reconstruction_latents()"]
    METHOD --> LATENT["Latent Tensor<br/>(B, 64, 16, 16)<br/>f16d64 format"]
    
    subgraph "Internal Processing"
        PREPROCESS["Normalization<br/>Already Applied"]
        ENCODE["Vision Encoder<br/>trunk forward pass"]
        POSTPROCESS["Latent formatting"]
    end
    
    METHOD -.-> PREPROCESS
    PREPROCESS -.-> ENCODE
    ENCODE -.-> POSTPROCESS
    POSTPROCESS -.-> LATENT
```

**Method Signature:**
```python
def get_reconstruction_latents(self, images: torch.Tensor) -> torch.Tensor
```

**Input Requirements:**
- Shape: `(B, 3, H, W)` where H=W=256
- Dtype: `torch.float32` or `torch.float16` (with autocast)
- Normalization: ImageNet mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`
- Value Range: Approximately [-2.5, 2.5] after normalization

**Output:**
- Shape: `(B, 64, 16, 16)`
- Contains encoded latent representation in f16d64 format

### `get_latents_decoded_images()`

Decodes latent representations back to pixel space.

```mermaid
graph LR
    LATENT["Latent Tensor<br/>(B, 64, 16, 16)<br/>f16d64 format"] --> METHOD["get_latents_decoded_images()"]
    METHOD --> IMAGE["Reconstructed Image<br/>(B, 3, 256, 256)<br/>Normalized ImageNet"]
    
    subgraph "Internal Processing"
        DECODE["Pixel Decoder<br/>pixel_decoder forward pass"]
        UPSAMPLE["Upsampling<br/>16×16 → 256×256"]
        FORMAT["Output formatting"]
    end
    
    METHOD -.-> DECODE
    DECODE -.-> UPSAMPLE
    UPSAMPLE -.-> FORMAT
    FORMAT -.-> IMAGE
```

**Method Signature:**
```python
def get_latents_decoded_images(self, latents: torch.Tensor) -> torch.Tensor
```

**Input Requirements:**
- Shape: `(B, 64, 16, 16)`
- Latent representation from `get_reconstruction_latents()` or external source

**Output:**
- Shape: `(B, 3, 256, 256)`
- Normalized using ImageNet statistics (requires denormalization for visualization)
- Value Range: Approximately [-2.5, 2.5]

**Sources:** [README.md:96-98]()

---

## Complete Workflow

The complete auto-encoder workflow involves preprocessing, encoding, decoding, and postprocessing:

```mermaid
graph TB
    subgraph "1. Preprocessing"
        RAW["Raw Image<br/>PIL Image or np.array"]
        RESIZE["Resize to 256×256"]
        TOTENSOR["Convert to Tensor<br/>(3, 256, 256)"]
        NORMALIZE["Apply ImageNet<br/>Normalization"]
        BATCH["Add Batch Dimension<br/>(1, 3, 256, 256)"]
        
        RAW --> RESIZE
        RESIZE --> TOTENSOR
        TOTENSOR --> NORMALIZE
        NORMALIZE --> BATCH
    end
    
    subgraph "2. Encoding"
        ENCODE_INPUT["Normalized Tensor"]
        ENCODE_METHOD["get_reconstruction_latents()"]
        LATENTS["Latent Tensor<br/>(1, 64, 16, 16)"]
        
        BATCH --> ENCODE_INPUT
        ENCODE_INPUT --> ENCODE_METHOD
        ENCODE_METHOD --> LATENTS
    end
    
    subgraph "3. Decoding"
        DECODE_METHOD["get_latents_decoded_images()"]
        RECON["Reconstructed Tensor<br/>(1, 3, 256, 256)"]
        
        LATENTS --> DECODE_METHOD
        DECODE_METHOD --> RECON
    end
    
    subgraph "4. Postprocessing"
        DENORM["Denormalize<br/>Inverse ImageNet stats"]
        CLAMP["Clamp to [0, 1]"]
        PERMUTE["Permute to HWC"]
        NUMPY["Convert to NumPy"]
        UINT8["Scale to [0, 255] uint8"]
        SAVE["Save as Image"]
        
        RECON --> DENORM
        DENORM --> CLAMP
        CLAMP --> PERMUTE
        PERMUTE --> NUMPY
        NUMPY --> UINT8
        UINT8 --> SAVE
    end
```

### Preprocessing Pipeline

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Resize to 256×256 | `transforms.Resize((256, 256))` |
| 2 | Convert to Tensor | `transforms.ToTensor()` |
| 3 | Normalize | `transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])` |
| 4 | Add batch dimension | `.unsqueeze(0)` |

### Postprocessing Pipeline

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Denormalize | `transforms.Normalize(mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225], std=[1/0.229, 1/0.224, 1/0.225])` |
| 2 | Clamp values | `.clamp(0, 1)` |
| 3 | Rearrange dimensions | `.permute(1, 2, 0)` (CHW → HWC) |
| 4 | Convert to NumPy | `.cpu().numpy()` |
| 5 | Scale to uint8 | `(recon_image * 255).astype("uint8")` |
| 6 | Create PIL Image | `Image.fromarray(...)` |

**Sources:** [README.md:82-86](), [README.md:92-100]()

---

## Complete Code Example

The following example demonstrates the full auto-encoder workflow from loading a model to saving a reconstructed image:

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPConfig, VTPModel

# Load pre-trained VTP model
model = VTPModel.from_pretrained("/path/to/MiniMaxAI/VTP-Large-f16d64")
model.eval()

# Define preprocessing transform
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Load and preprocess image
image = preprocess(Image.open("figures/dog.png")).unsqueeze(0)

# Define denormalization transform
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)

# Encode and decode with mixed precision
with torch.no_grad(), torch.autocast("cuda"):
    # Encode to latents
    latents = model.get_reconstruction_latents(image)  # (1, 64, 16, 16)
    
    # Decode back to image
    recon = model.get_latents_decoded_images(latents)  # (1, 3, 256, 256)

# Postprocess for visualization
recon_image = denormalize(recon[0]).clamp(0, 1).permute(1, 2, 0).cpu().numpy()
Image.fromarray((recon_image * 255).astype("uint8")).save("output/reconstructed.png")
```

### Key Implementation Notes

1. **Model Evaluation Mode**: Always call `model.eval()` to disable dropout and batch normalization training behavior
2. **No Gradient Computation**: Use `torch.no_grad()` to reduce memory usage during inference
3. **Mixed Precision**: `torch.autocast("cuda")` enables faster inference with minimal quality loss
4. **Batch Processing**: The API supports batched inputs; simply pass tensors with shape `(B, 3, 256, 256)`
5. **Device Management**: Move model and tensors to the same device (CPU or CUDA)

**Sources:** [README.md:65-100]()

---

## Performance Characteristics

### Reconstruction Quality

VTP achieves state-of-the-art reconstruction quality measured by rFID (reconstruction Fréchet Inception Distance):

| Model | rFID | Spatial Compression | Channel Dimension | Total Params |
|-------|------|---------------------|-------------------|--------------|
| VTP-S-f16d64 | 0.98 | 16× | 64 | ~350M |
| VTP-B-f16d64 | 0.74 | 16× | 64 | ~360M |
| VTP-L-f16d64 | **0.36** | 16× | 64 | ~410M |

For comparison with other reconstruction methods:

| Method | rFID | Notes |
|--------|------|-------|
| VA-VAE-f16d64 | 0.15 | Best reconstruction, but poor generation |
| UniTok | 0.41 | Joint understanding + reconstruction |
| RAE-f16d768 | 0.57 | Higher channel dimension |
| VTP-L-f16d64 | **0.36** | Balanced reconstruction + understanding + generation |

### Computational Efficiency

```mermaid
graph LR
    subgraph "Encoding Performance"
        ENC_INPUT["256×256×3<br/>196,608 values"]
        ENC_OUTPUT["16×16×64<br/>16,384 values"]
        ENC_COMP["12× compression"]
        
        ENC_INPUT --> ENC_OUTPUT
        ENC_OUTPUT -.-> ENC_COMP
    end
    
    subgraph "Component Costs"
        TRUNK_COST["Vision Encoder<br/>~300M params<br/>~10 GFLOPs"]
        DECODER_COST["Pixel Decoder<br/>~50M params<br/>~2 GFLOPs"]
    end
```

**Typical Inference Times** (single image on A100 GPU):
- Encoding: ~5ms
- Decoding: ~2ms
- Total round-trip: ~7ms

### Key Trade-offs

The f16d64 format balances three competing objectives:

| Objective | Impact on f16d64 | Design Decision |
|-----------|------------------|-----------------|
| Reconstruction Quality | rFID 0.36 | Sufficient for high-quality reconstruction |
| Semantic Understanding | 78.2% zero-shot, 85.7% linear probe | Strong high-level feature preservation |
| Generation Quality | FID 2.81 with LightningDiT | Optimal latent space for diffusion models |

Unlike pure reconstruction auto-encoders (e.g., VA-VAE with rFID 0.15), VTP trades some reconstruction accuracy for semantic richness, enabling superior downstream generation performance.

**Sources:** [README.md:137-163](), [README.md:168-172]()

---

## Integration with Generation Pipeline

While auto-encoder mode can be used standalone for reconstruction tasks, it also serves as the foundation for generative modeling. The same encoding/decoding methods are used in the generation pipeline:

```mermaid
graph TB
    subgraph "Standalone Reconstruction"
        SR_IMAGE["Input Image"]
        SR_ENC["get_reconstruction_latents()"]
        SR_LAT["Latents"]
        SR_DEC["get_latents_decoded_images()"]
        SR_OUT["Reconstructed Image"]
        
        SR_IMAGE --> SR_ENC
        SR_ENC --> SR_LAT
        SR_LAT --> SR_DEC
        SR_DEC --> SR_OUT
    end
    
    subgraph "Generation Pipeline"
        GEN_NOISE["Random Noise"]
        GEN_DIT["LightningDiT<br/>Diffusion Model"]
        GEN_LAT["Generated Latents"]
        GEN_DEC["get_latents_decoded_images()"]
        GEN_OUT["Generated Image"]
        
        GEN_NOISE --> GEN_DIT
        GEN_DIT --> GEN_LAT
        GEN_LAT --> GEN_DEC
        GEN_DEC --> GEN_OUT
    end
    
    SR_DEC -.->|"Same decoder"| GEN_DEC
```

The `VTP_Tokenizer` wrapper class (see [VTP Tokenizer](#5.1)) provides a higher-level interface for generation workflows while using the same underlying `get_reconstruction_latents()` and `get_latents_decoded_images()` methods.

**Sources:** [README.md:210-228]()

---

# Page: Zero-Shot Classification

# Zero-Shot Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents how to use VTPModel for zero-shot image classification using its CLIP-style contrastive learning capabilities. Zero-shot classification allows classifying images into categories without training on those specific categories, by computing similarity between image and text embeddings.

For feature extraction using VTP's self-supervised learning capabilities, see [Feature Extraction](#4.3). For image reconstruction functionality, see [Auto-encoder Mode](#4.1). For evaluating zero-shot performance on ImageNet, see [Zero-Shot Evaluation](#6.1).

**Sources:** [README.md:1-252]()

---

## Architecture Overview

VTP's zero-shot classification capability stems from its contrastive learning paradigm, where a Vision Encoder and Text Encoder are trained to align image and text representations in a shared embedding space.

```mermaid
graph TB
    subgraph Input["Input Data"]
        IMG["Image Tensor<br/>(B, 3, 256, 256)"]
        TXT["Text Tokens<br/>(N, context_length)"]
    end
    
    subgraph VTPModel["VTPModel Components"]
        VE["Vision Encoder<br/>model.trunk<br/>~300M params"]
        TE["Text Encoder<br/>model.text_transformer<br/>~60M params"]
        PROJ["Projection Heads<br/>visual_projection<br/>text_projection"]
    end
    
    subgraph Features["Feature Space"]
        IMG_FEAT["Image Features<br/>(B, embed_dim)"]
        TXT_FEAT["Text Features<br/>(N, embed_dim)"]
    end
    
    subgraph Output["Zero-Shot Classification"]
        SIM["Cosine Similarity<br/>image @ text.T"]
        PROBS["Softmax Probabilities<br/>(B, N)"]
    end
    
    IMG --> VE
    TXT --> TE
    VE --> PROJ
    TE --> PROJ
    PROJ --> IMG_FEAT
    PROJ --> TXT_FEAT
    IMG_FEAT --> SIM
    TXT_FEAT --> SIM
    SIM --> PROBS
```

The contrastive learning objective trained VTP to:
1. Map images through the vision encoder (`trunk`) to produce visual features
2. Map text through the text encoder (`text_transformer`) to produce textual features
3. Project both into a shared embedding space where semantically similar image-text pairs have high cosine similarity

This enables zero-shot classification by comparing an image against multiple text descriptions and selecting the most similar one.

**Sources:** [README.md:33-42](), [README.md:103-112]()

---

## Key API Methods

VTPModel provides two primary methods for zero-shot classification:

### get_clip_image_feature

```python
model.get_clip_image_feature(image, normalize=True)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `torch.Tensor` | Input image tensor of shape `(B, 3, H, W)`, preprocessed with ImageNet normalization |
| `normalize` | `bool` | Whether to L2-normalize the output features (default: `True`) |
| **Returns** | `torch.Tensor` | Image features of shape `(B, embed_dim)` |

This method encodes images into the CLIP feature space using the vision encoder.

### get_clip_text_feature

```python
model.get_clip_text_feature(text, normalize=True)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `torch.Tensor` | Tokenized text tensor of shape `(N, context_length)` |
| `normalize` | `bool` | Whether to L2-normalize the output features (default: `True`) |
| **Returns** | `torch.Tensor` | Text features of shape `(N, embed_dim)` |

This method encodes text descriptions into the CLIP feature space using the text encoder.

**Sources:** [README.md:108-111]()

---

## Usage Example

### Complete Zero-Shot Classification Workflow

The following example demonstrates loading VTPModel and performing zero-shot classification:

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPConfig, VTPModel
from vtp.tokenizers import get_tokenizer

# Load pre-trained model
model = VTPModel.from_pretrained("/path/to/MiniMaxAI/VTP-Large-f16d64")
model.eval()

# Prepare image preprocessing
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])
image = preprocess(Image.open("figures/dog.png")).unsqueeze(0)

# Prepare text tokenizer
tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)
text = tokenizer(["a diagram", "a dog", "a cat", "a person"])

# Perform zero-shot classification
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text, normalize=True)
    text_probs = (100.0 * image_features @ text_features.T).softmax(dim=-1)

print("Label probs:", [f"{p:.4f}" for p in text_probs[0].tolist()])
```

**Sources:** [README.md:65-112]()

---

## Implementation Details

### Tokenizer Selection

```mermaid
graph LR
    subgraph Tokenization["Text Tokenization"]
        INPUT["Text Strings<br/>e.g., ['a dog', 'a cat']"]
        GET_TOK["get_tokenizer()<br/>from vtp.tokenizers"]
        TOK["Tokenizer Instance<br/>'ViT-B-32'"]
        TOKENS["Token Tensor<br/>(N, context_length)"]
    end
    
    subgraph Config["Model Configuration"]
        CFG["model.config"]
        CTX_LEN["text_context_length"]
    end
    
    INPUT --> GET_TOK
    CFG --> CTX_LEN
    CTX_LEN --> GET_TOK
    GET_TOK --> TOK
    TOK --> TOKENS
```

The tokenizer must be instantiated with the correct context length from the model configuration:
- The `get_tokenizer` function accepts a tokenizer name (e.g., `'ViT-B-32'`) and `context_length` parameter
- The context length should match `model.config.text_context_length` to ensure compatibility
- Tokenized text is padded/truncated to the specified context length

### Similarity Computation

The zero-shot classification probability is computed as:

```
similarity = image_features @ text_features.T  # (B, N)
probabilities = (temperature * similarity).softmax(dim=-1)
```

Where:
- `image_features`: L2-normalized image embeddings `(B, embed_dim)`
- `text_features`: L2-normalized text embeddings `(N, embed_dim)`
- `temperature`: Scaling factor (typically 100.0, as shown in the example)
- The matrix multiplication computes cosine similarity due to L2 normalization

**Sources:** [README.md:106-112]()

---

## Evaluation Workflow

```mermaid
graph TB
    subgraph Script["Shell Script Entry Point"]
        SH["scripts/test_zero_shot_hf.sh"]
    end
    
    subgraph Tool["Python Evaluation Tool"]
        PY["tools/test_zero_shot_hf.py"]
        IMPL["tools/__init__.py<br/>zero_shot module"]
    end
    
    subgraph Model["Model Components"]
        HF["VTPModel.from_pretrained()"]
        IMG_API["get_clip_image_feature()"]
        TXT_API["get_clip_text_feature()"]
    end
    
    subgraph Data["Evaluation Data"]
        IMGNET["ImageNet Validation Set"]
        TEMPLATES["Text Templates<br/>e.g., 'a photo of a {}'"]
        CLASSES["1000 Class Names"]
    end
    
    subgraph Results["Evaluation Output"]
        ACC["Top-1 Accuracy<br/>VTP-L: 78.2%"]
        METRICS["Additional Metrics<br/>Top-5, per-class"]
    end
    
    SH --> PY
    PY --> IMPL
    IMPL --> HF
    HF --> IMG_API
    HF --> TXT_API
    
    IMGNET --> IMG_API
    TEMPLATES --> TXT_API
    CLASSES --> TXT_API
    
    IMG_API --> ACC
    TXT_API --> ACC
    ACC --> METRICS
```

### Running Zero-Shot Evaluation

To evaluate VTP's zero-shot classification performance on ImageNet:

1. Modify paths in the evaluation script [scripts/test_zero_shot_hf.sh]()
2. Run the script:
   ```bash
   bash scripts/test_zero_shot_hf.sh
   ```

The evaluation script:
- Loads the VTPModel from HuggingFace
- Processes the ImageNet validation set
- Encodes all class names with text templates
- Computes image-text similarities for each validation image
- Reports top-1 and top-5 accuracy metrics

**Sources:** [README.md:189-194]()

---

## Performance Metrics

VTP demonstrates competitive zero-shot classification performance compared to specialized CLIP models:

| Model | Zero-Shot Accuracy (ImageNet) | Notes |
|-------|-------------------------------|-------|
| OpenCLIP | 74.0% | Specialized contrastive model |
| CLIP | 75.5% | Original OpenAI CLIP |
| **VTP-S-f16d64** | **66.7%** | Small variant, joint training |
| **VTP-B-f16d64** | **73.2%** | Base variant, joint training |
| **VTP-L-f16d64** | **78.2%** | Large variant, joint training |
| SigLIP | 80.5% | State-of-the-art specialized model |

Key observations:
- VTP-Large achieves 78.2% accuracy, competitive with specialized CLIP models
- Performance scales with model size (S < B < L)
- This is achieved while **simultaneously** training for reconstruction and self-supervised learning
- Unlike pure CLIP models, VTP provides additional capabilities (reconstruction, SSL features)

The zero-shot capability is one of three emergent properties from VTP's joint optimization paradigm. See [Core Concepts](#3) for details on the multi-objective training approach.

**Sources:** [README.md:137-163]()

---

## Architecture Components

The following table maps the zero-shot classification functionality to specific model components:

| Component | Module Path | Parameter Count | Role |
|-----------|-------------|-----------------|------|
| Vision Encoder | `model.trunk` | ~300M (Large) | Encodes images to visual features |
| Text Encoder | `model.text_transformer` | ~60M (Large) | Encodes text to textual features |
| Visual Projection | `model.visual_projection` | - | Projects vision features to shared space |
| Text Projection | `model.text_projection` | - | Projects text features to shared space |

These components are jointly trained with contrastive loss to align image-text pairs, enabling the zero-shot classification capability.

**Sources:** [README.md:76-80]()

---

## Related Functionality

Zero-shot classification is enabled by VTP's contrastive learning paradigm. The same Vision Encoder and Text Encoder components that enable this functionality are part of a larger multi-objective training framework:

- **Contrastive Learning**: Enables zero-shot classification (this page)
- **Self-Supervised Learning**: Enables feature extraction ([Feature Extraction](#4.3))
- **Reconstruction Learning**: Enables image reconstruction ([Auto-encoder Mode](#4.1))

For evaluation scripts and benchmarking procedures, see [Zero-Shot Evaluation](#6.1).

**Sources:** [README.md:33-42](), [README.md:166-176]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents how to extract self-supervised learning (SSL) features from VTP for downstream tasks such as linear probing and fine-tuning. VTP's vision encoder is trained with DINOv2-style self-supervised objectives alongside contrastive and reconstruction objectives, producing high-quality visual representations suitable for transfer learning.

For using VTP as an auto-encoder for image reconstruction, see [Auto-encoder Mode](#4.1). For CLIP-style zero-shot classification, see [Zero-Shot Classification](#4.2). For evaluating linear probing performance, see [Linear Probing Evaluation](#6.2).

## Overview

VTP's feature extraction capability stems from its multi-paradigm training approach. The vision encoder (trunk) is jointly optimized with three objectives:

1. **Contrastive learning** - aligns image and text representations
2. **Self-supervised learning** - learns visual features through DINOv2-style objectives
3. **Reconstruction learning** - preserves fine-grained visual details

The SSL component produces features that achieve 85.7% linear probing accuracy on ImageNet with VTP-L, competitive with state-of-the-art self-supervised methods like DINOv2 (86.7%) and MAE (85.9%).

```mermaid
graph TB
    subgraph Input
        IMG["Image<br/>(256x256)"]
    end
    
    subgraph VTPModel
        TRUNK["Vision Encoder<br/>(trunk)"]
        LAYERS["Transformer Layers<br/>(24 layers for VTP-L)"]
    end
    
    subgraph "Feature Extraction APIs"
        LAST["get_last_layer_feature()"]
        INTER["get_intermediate_layers_feature()"]
    end
    
    subgraph "Output Features"
        CLS["CLS Token<br/>(B, 1024)"]
        PATCH["Patch Tokens<br/>(B, 256, 1024)"]
        MULTI["Multi-layer Features<br/>[(patches, cls), ...]"]
    end
    
    subgraph "Downstream Tasks"
        LINEAR["Linear Probing<br/>85.7% accuracy"]
        FINETUNE["Fine-tuning"]
        DENSE["Dense Prediction<br/>(segmentation, detection)"]
    end
    
    IMG --> TRUNK
    TRUNK --> LAYERS
    LAYERS --> LAST
    LAYERS --> INTER
    
    LAST --> CLS
    LAST --> PATCH
    INTER --> MULTI
    
    CLS --> LINEAR
    PATCH --> DENSE
    MULTI --> FINETUNE
    
    style TRUNK fill:#f9f9f9
    style LAST fill:#e8f4f8
    style INTER fill:#e8f4f8
```

**Sources:** [README.md:114-131]()

## Feature Extraction Methods

VTP provides two primary methods for extracting SSL features from the `VTPModel` class:

### get_last_layer_feature()

Extracts features from the final transformer layer of the vision encoder.

**Method Signature:**
```python
model.get_last_layer_feature(image)
```

**Returns:** Dictionary containing:
- `cls_token`: Class token features with shape `(B, D)` where D=1024 for VTP-L
- `patch_tokens`: Spatial patch features with shape `(B, N, D)` where N=256 for 256×256 images (16×16 patches)

**Use Case:** Suitable for image-level classification tasks via linear probing or as global image representations.

### get_intermediate_layers_feature()

Extracts features from multiple intermediate transformer layers, useful for fine-tuning and dense prediction tasks.

**Method Signature:**
```python
model.get_intermediate_layers_feature(
    image, 
    n=4, 
    return_class_token=True
)
```

**Parameters:**
- `n`: Number of last layers to extract (e.g., n=4 returns features from last 4 layers)
- `return_class_token`: Whether to include CLS token in addition to patch tokens

**Returns:** List of tuples `[(patch_tokens, cls_token), ...]` for the last `n` layers, where:
- Each `patch_tokens` has shape `(B, N, D)`
- Each `cls_token` has shape `(B, D)`

**Use Case:** Multi-scale features for fine-tuning, feature pyramid networks, or tasks requiring hierarchical representations.

**Sources:** [README.md:117-131]()

## Feature Dimensions and Format

VTP produces features with dimensions that vary by model size:

| Model Variant | Embedding Dim (D) | Patch Grid | Num Patches (N) | Params (Vision Encoder) |
|---------------|-------------------|------------|-----------------|-------------------------|
| VTP-S         | 768              | 16×16      | 256             | ~150M                   |
| VTP-B         | 768              | 16×16      | 256             | ~300M                   |
| VTP-L         | 1024             | 16×16      | 256             | ~300M                   |

For a 256×256 input image:
- **CLS token shape:** `(batch_size, embedding_dim)`
- **Patch token shape:** `(batch_size, 256, embedding_dim)`
- Each patch corresponds to a 16×16 pixel region in the original image

```mermaid
graph LR
    subgraph "Input Image"
        IMG["256×256×3<br/>RGB Image"]
    end
    
    subgraph "Patchification"
        PATCHES["16×16 Patches<br/>(256 patches total)"]
    end
    
    subgraph "Vision Encoder"
        EMB["Patch Embeddings<br/>+ Positional Encoding"]
        TRANS["Transformer Blocks"]
    end
    
    subgraph "Output Features"
        CLS_OUT["CLS Token<br/>(1, D)"]
        PATCH_OUT["Patch Tokens<br/>(256, D)"]
    end
    
    IMG --> PATCHES
    PATCHES --> EMB
    EMB --> TRANS
    TRANS --> CLS_OUT
    TRANS --> PATCH_OUT
```

**Sources:** [README.md:76-80](), [README.md:119-121]()

## Usage Example

### Basic Feature Extraction

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPModel

# Load pre-trained model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()

# Prepare image
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])
image = preprocess(Image.open("path/to/image.jpg")).unsqueeze(0)

# Extract last layer features
with torch.no_grad(), torch.autocast("cuda"):
    features = model.get_last_layer_feature(image)
    cls_token = features['cls_token']        # (1, 1024)
    patch_tokens = features['patch_tokens']  # (1, 256, 1024)
```

### Multi-layer Feature Extraction

```python
# Extract features from last 4 layers
with torch.no_grad(), torch.autocast("cuda"):
    intermediate = model.get_intermediate_layers_feature(
        image, n=4, return_class_token=True
    )
    
    # Access features from each layer
    for i, (patches, cls) in enumerate(intermediate):
        print(f"Layer {i}: patches {patches.shape}, cls {cls.shape}")
        # Layer 0: patches torch.Size([1, 256, 1024]), cls torch.Size([1, 1024])
        # Layer 1: patches torch.Size([1, 256, 1024]), cls torch.Size([1, 1024])
        # Layer 2: patches torch.Size([1, 256, 1024]), cls torch.Size([1, 1024])
        # Layer 3: patches torch.Size([1, 256, 1024]), cls torch.Size([1, 1024])
```

**Sources:** [README.md:117-131]()

## Feature Type Selection Guide

Different feature types suit different downstream tasks:

```mermaid
graph TD
    TASK["Downstream Task"]
    
    TASK --> CLS_TASK["Image Classification"]
    TASK --> DENSE_TASK["Dense Prediction"]
    TASK --> FINETUNE_TASK["Fine-tuning"]
    
    CLS_TASK --> CLS_FEAT["Use CLS Token<br/>from get_last_layer_feature()"]
    
    DENSE_TASK --> PATCH_FEAT["Use Patch Tokens<br/>from get_last_layer_feature()"]
    
    FINETUNE_TASK --> INTER_FEAT["Use Multi-layer Features<br/>from get_intermediate_layers_feature()"]
    
    CLS_FEAT --> LINEAR["Linear Probing<br/>Single layer classifier"]
    
    PATCH_FEAT --> SEG["Semantic Segmentation<br/>Object Detection"]
    
    INTER_FEAT --> FPN["Feature Pyramid<br/>Networks"]
```

### CLS Token Features
- **Best for:** Image-level classification, retrieval, clustering
- **Characteristics:** Global image representation, fixed dimensionality
- **Typical usage:** Linear probing, k-NN classification

### Patch Token Features
- **Best for:** Semantic segmentation, object detection, dense prediction
- **Characteristics:** Spatial structure preserved, 16×16 patch resolution
- **Typical usage:** Pixel-wise tasks, spatial attention mechanisms

### Multi-layer Features
- **Best for:** Transfer learning with fine-tuning, multi-scale tasks
- **Characteristics:** Hierarchical representations from shallow to deep layers
- **Typical usage:** Feature pyramids, progressive fine-tuning

**Sources:** [README.md:117-131]()

## Performance Benchmarks

VTP's SSL features achieve strong linear probing performance on ImageNet:

| Model | Linear Probing Acc. | Zero-shot Acc. | Vision Encoder Params |
|-------|---------------------|----------------|----------------------|
| VTP-S | 77.5%              | 66.7%          | ~150M                |
| VTP-B | 81.0%              | 73.2%          | ~300M                |
| VTP-L | **85.7%**          | 78.2%          | ~300M                |

Comparison with state-of-the-art SSL methods:

| Method | Linear Probing Acc. | Architecture |
|--------|---------------------|--------------|
| DINOv2 | **86.7%**          | ViT-L        |
| MAE    | 85.9%              | ViT-L        |
| VTP-L  | **85.7%**          | ViT-L        |
| RAE    | 84.5%              | ViT-L        |

VTP-L achieves competitive performance while also providing zero-shot classification (78.2%) and high-quality reconstruction (0.36 rFID) capabilities from the same model.

**Sources:** [README.md:137-163]()

## Evaluation Tools

The repository includes tools for evaluating linear probing performance:

### Linear Probing Evaluation Script

**Location:** `scripts/test_linear_probing_hf.sh`

This shell script runs distributed linear probing evaluation on ImageNet:

```bash
bash scripts/test_linear_probing_hf.sh
```

**Key configuration steps:**
1. Set model path to pre-trained VTP checkpoint
2. Specify ImageNet dataset path
3. Configure number of GPUs for distributed evaluation
4. Set output directory for results

### Python Evaluation Tool

**Location:** `tools/test_linear_probing_hf.py`

This script:
- Loads VTP model from HuggingFace or local checkpoint
- Extracts features using `get_last_layer_feature()` or `get_intermediate_layers_feature()`
- Trains a linear classifier on frozen features
- Reports top-1 and top-5 accuracy on ImageNet validation set

```mermaid
graph LR
    subgraph "Evaluation Pipeline"
        MODEL["Load VTPModel"]
        EXTRACT["Extract Features<br/>get_last_layer_feature()"]
        TRAIN["Train Linear Classifier<br/>(freeze backbone)"]
        EVAL["Evaluate on Val Set"]
        REPORT["Report Accuracy"]
    end
    
    subgraph "Inputs"
        CKPT["Pre-trained Checkpoint<br/>HuggingFace or Local"]
        DATA["ImageNet Dataset<br/>train + val splits"]
    end
    
    subgraph "Outputs"
        METRICS["Metrics<br/>Top-1: 85.7%<br/>Top-5: 97.x%"]
        LOGS["Training Logs"]
    end
    
    CKPT --> MODEL
    DATA --> EXTRACT
    MODEL --> EXTRACT
    EXTRACT --> TRAIN
    DATA --> TRAIN
    TRAIN --> EVAL
    EVAL --> REPORT
    REPORT --> METRICS
    TRAIN --> LOGS
```

For detailed documentation of the evaluation tools, see [Evaluation Tools](#6.4).

**Sources:** [README.md:196-201]()

## Integration with Downstream Tasks

### Linear Probing Example

```python
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

# Extract features for entire dataset
def extract_dataset_features(model, dataloader):
    all_features = []
    all_labels = []
    
    model.eval()
    with torch.no_grad(), torch.autocast("cuda"):
        for images, labels in dataloader:
            features = model.get_last_layer_feature(images.cuda())
            cls_features = features['cls_token']
            all_features.append(cls_features.cpu())
            all_labels.append(labels)
    
    return torch.cat(all_features), torch.cat(all_labels)

# Train linear classifier
train_features, train_labels = extract_dataset_features(model, train_loader)
val_features, val_labels = extract_dataset_features(model, val_loader)

classifier = nn.Linear(1024, num_classes).cuda()
optimizer = torch.optim.Adam(classifier.parameters(), lr=1e-3)

# Training loop
for epoch in range(100):
    optimizer.zero_grad()
    logits = classifier(train_features.cuda())
    loss = nn.CrossEntropyLoss()(logits, train_labels.cuda())
    loss.backward()
    optimizer.step()
```

### Dense Prediction Example

For tasks requiring spatial information (e.g., segmentation):

```python
# Extract patch tokens for dense prediction
with torch.no_grad(), torch.autocast("cuda"):
    features = model.get_last_layer_feature(image)
    patch_tokens = features['patch_tokens']  # (B, 256, 1024)
    
    # Reshape to 2D spatial grid
    B, N, D = patch_tokens.shape
    H = W = int(N ** 0.5)  # 16 for 256 patches
    spatial_features = patch_tokens.reshape(B, H, W, D)  # (B, 16, 16, 1024)
    
    # Apply dense prediction head
    # predictions = segmentation_head(spatial_features)
```

**Sources:** [README.md:117-131]()

## Implementation Details

### Model Architecture

VTP's feature extraction leverages the vision encoder trunk, which follows a Vision Transformer architecture:

- **Patch embedding layer:** Converts 16×16 patches to embeddings
- **Positional encoding:** Learnable positional embeddings added to patch embeddings
- **CLS token:** Learnable token prepended to patch sequence
- **Transformer blocks:** Self-attention and feed-forward layers (24 blocks for VTP-L)
- **Layer normalization:** Applied before extraction

### Feature Normalization

Features extracted from VTP are not automatically normalized. For tasks requiring normalized features:

```python
# L2 normalize features
features = model.get_last_layer_feature(image)
cls_token = features['cls_token']
cls_token_normalized = torch.nn.functional.normalize(cls_token, dim=-1)
```

### Computational Efficiency

Feature extraction is significantly faster than full forward passes:

| Operation | Relative Cost | Use Case |
|-----------|--------------|----------|
| `get_clip_image_feature()` | 1.0× | Zero-shot classification (includes projection head) |
| `get_last_layer_feature()` | ~0.9× | Linear probing (trunk only) |
| `get_intermediate_layers_feature(n=4)` | ~0.9× | Multi-layer features (minimal overhead) |
| `get_reconstruction_latents()` | 1.2× | Includes quantization for generation |

For batch processing of large datasets, feature extraction can be accelerated using mixed precision (`torch.autocast`) and larger batch sizes.

**Sources:** [README.md:96-131]()

---

# Page: Generation Pipeline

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

# Page: VTP Tokenizer

# VTP Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generation/tokenizer/__init__.py](generation/tokenizer/__init__.py)
- [generation/tokenizer/vtp_tokenizer.py](generation/tokenizer/vtp_tokenizer.py)

</details>



## Purpose and Scope

The `VTP_Tokenizer` class provides a high-level wrapper around `VTPModel` specifically designed for generative modeling workflows. It handles image preprocessing, normalization, encoding to latent space, and decoding back to images. This class is used in the generation pipeline to convert between pixel space and VTP's latent space.

For information about using `VTPModel` directly for auto-encoding, see [Auto-encoder Mode](#4.1). For the broader generation pipeline context, see [Generation Pipeline](#5). For feature extraction workflows, see [Extracting Latent Features](#5.2).

**Sources:** [generation/tokenizer/vtp_tokenizer.py:1-112]()

---

## Architecture Overview

The `VTP_Tokenizer` acts as an interface layer between raw images and the latent space used by diffusion models. It encapsulates both preprocessing logic and the VTP model's encoding/decoding functionality.

```mermaid
graph TB
    subgraph "VTP_Tokenizer Class"
        INIT["__init__()"]
        ENCODE["encode_images()"]
        DECODE["decode_to_images()"]
        TRANSFORM["img_transform()"]
        SETUP["_setup_normalization()"]
    end
    
    subgraph "VTPModel (from HuggingFace)"
        MODEL["VTPModel.from_pretrained()"]
        GET_LATENTS["get_reconstruction_latents()"]
        GET_DECODED["get_latents_decoded_images()"]
    end
    
    subgraph "Transforms & Normalization"
        CENTER["center_crop_arr()"]
        NORM["Normalize (mean, std)"]
        INV_NORM["Inverse Normalize"]
        FLIP["RandomHorizontalFlip"]
    end
    
    INIT --> MODEL
    INIT --> SETUP
    SETUP --> NORM
    SETUP --> INV_NORM
    
    TRANSFORM --> CENTER
    TRANSFORM --> FLIP
    TRANSFORM --> NORM
    
    ENCODE --> GET_LATENTS
    DECODE --> GET_DECODED
    DECODE --> INV_NORM
    
    MODEL --> GET_LATENTS
    MODEL --> GET_DECODED
```

**Diagram: VTP_Tokenizer Architecture and Component Relationships**

**Sources:** [generation/tokenizer/vtp_tokenizer.py:14-112]()

---

## Class Attributes and Methods

The following table summarizes the key attributes and methods of `VTP_Tokenizer`:

| Attribute/Method | Type | Description |
|-----------------|------|-------------|
| `model` | `VTPModel` | Loaded HuggingFace VTP model in eval mode |
| `img_size` | `int` | Target image size (default: 256) |
| `patch_size` | `int` | Vision encoder patch size from model config |
| `embed_dim` | `int` | Latent embedding dimension (d in f16d64) |
| `downsample_ratio` | `int` | Spatial downsampling ratio (equals patch_size) |
| `latent_size` | `int` | Latent spatial dimension (img_size / patch_size) |
| `fp16` | `bool` | Whether to use FP16 precision |
| `normalize_type` | `str` | Normalization mode ("half" or "imagenet") |
| `encode_images()` | Method | Convert images to latent representations |
| `decode_to_images()` | Method | Convert latents back to pixel space |
| `img_transform()` | Method | Get preprocessing transform pipeline |

**Sources:** [generation/tokenizer/vtp_tokenizer.py:14-112]()

---

## Initialization

The `VTP_Tokenizer` is initialized with the following parameters:

```python
VTP_Tokenizer(
    hf_model_path,        # Path to HuggingFace model
    img_size=256,         # Input image size
    horizon_flip=0.5,     # Horizontal flip probability
    fp16=True,            # Use FP16 precision
    normalize_type="imagenet"  # Normalization mode
)
```

### Initialization Process

```mermaid
graph LR
    START["VTP_Tokenizer.__init__()"] --> SETUP["_setup_normalization()"]
    SETUP --> LOAD["VTPModel.from_pretrained()"]
    LOAD --> CONFIG["Extract config parameters"]
    CONFIG --> COMPUTE["Compute derived values"]
    
    SETUP --> NORM_CFG["norm_mean, norm_std"]
    SETUP --> INV_NORM["transform_inv"]
    
    CONFIG --> PATCH["patch_size"]
    CONFIG --> EMBED["embed_dim"]
    
    COMPUTE --> DOWN["downsample_ratio"]
    COMPUTE --> LAT["latent_size"]
    
    LOAD --> CUDA["Move to CUDA"]
    CUDA --> EVAL["Set to eval mode"]
```

**Diagram: VTP_Tokenizer Initialization Flow**

The initialization process:

1. **Normalization Setup** [generation/tokenizer/vtp_tokenizer.py:56-72](): Configures forward and inverse normalization transforms based on `normalize_type`
2. **Model Loading** [generation/tokenizer/vtp_tokenizer.py:41-43](): Loads pre-trained `VTPModel` from HuggingFace hub
3. **Configuration Extraction** [generation/tokenizer/vtp_tokenizer.py:45-50](): Retrieves `vision_patch_size` and `vision_feature_bottleneck` from model config
4. **Derived Parameters** [generation/tokenizer/vtp_tokenizer.py:49-50](): Computes `downsample_ratio` and `latent_size`

**Sources:** [generation/tokenizer/vtp_tokenizer.py:15-54]()

---

## Normalization Modes

`VTP_Tokenizer` supports two normalization modes defined at [generation/tokenizer/vtp_tokenizer.py:10-11]():

| Mode | Mean | Std | Use Case |
|------|------|-----|----------|
| `"half"` | `[0.5, 0.5, 0.5]` | `[0.5, 0.5, 0.5]` | Simple normalization to [-1, 1] range |
| `"imagenet"` | `[0.485, 0.456, 0.406]` | `[0.229, 0.224, 0.225]` | ImageNet statistics (default) |

### Inverse Normalization

The class computes inverse normalization transforms [generation/tokenizer/vtp_tokenizer.py:68-72]() to convert decoded images back to [0, 1] range:

```
inv_mean = -mean / std
inv_std = 1 / std
```

This inverse transform is applied during decoding to ensure output images are in the correct range.

**Sources:** [generation/tokenizer/vtp_tokenizer.py:10-11](), [generation/tokenizer/vtp_tokenizer.py:56-72]()

---

## Image Transformation Pipeline

The `img_transform()` method [generation/tokenizer/vtp_tokenizer.py:74-81]() creates a preprocessing pipeline:

```mermaid
graph LR
    PIL["PIL Image"] --> CROP["center_crop_arr()"]
    CROP --> FLIP["RandomHorizontalFlip (p)"]
    FLIP --> TENSOR["ToTensor()"]
    TENSOR --> NORM["Normalize (mean, std)"]
    NORM --> OUTPUT["Normalized Tensor"]
```

**Diagram: Image Preprocessing Transform Chain**

The pipeline includes:

1. **Center Crop**: Uses `center_crop_arr()` from `vtp.utils.image_utils` to crop to target size
2. **Horizontal Flip**: Optional augmentation controlled by `p_hflip` parameter
3. **Tensor Conversion**: Converts PIL image to PyTorch tensor
4. **Normalization**: Applies configured mean/std normalization

**Sources:** [generation/tokenizer/vtp_tokenizer.py:74-81]()

---

## Image Encoding

The `encode_images()` method [generation/tokenizer/vtp_tokenizer.py:83-93]() converts image tensors to latent representations:

```mermaid
graph TB
    INPUT["images: Tensor (B, 3, H, W)"]
    CHECK{"is_cuda?"}
    TOCUDA["Move to CUDA"]
    STORE["Store H, W dimensions"]
    CALL["model.get_reconstruction_latents()"]
    DETACH["Detach & move to CPU"]
    OUTPUT["latents: Tensor (B, D, H/P, W/P)"]
    
    INPUT --> CHECK
    CHECK -->|"No"| TOCUDA
    CHECK -->|"Yes"| STORE
    TOCUDA --> STORE
    STORE --> CALL
    CALL --> DETACH
    DETACH --> OUTPUT
```

**Diagram: Image Encoding Data Flow**

### Encoding Process

1. **Device Check** [generation/tokenizer/vtp_tokenizer.py:85-86](): Ensures images are on CUDA device
2. **Dimension Storage** [generation/tokenizer/vtp_tokenizer.py:88-90](): Caches input dimensions for potential use
3. **VTP Encoding** [generation/tokenizer/vtp_tokenizer.py:92](): Calls `VTPModel.get_reconstruction_latents()` to obtain latents
4. **CPU Transfer** [generation/tokenizer/vtp_tokenizer.py:93](): Detaches and moves result to CPU

**Output Shape**: For 256×256 images with patch_size=16, output is (B, 64, 16, 16) - the f16d64 format.

**Sources:** [generation/tokenizer/vtp_tokenizer.py:83-93]()

---

## Image Decoding

The `decode_to_images()` method [generation/tokenizer/vtp_tokenizer.py:95-111]() converts latent representations back to images:

```mermaid
graph TB
    INPUT["z: Tensor (B, D, H_latent, W_latent)"]
    CHECK{"is_cuda?"}
    TOCUDA["Move to CUDA"]
    COMPUTE["Compute output dimensions"]
    CALL["model.get_latents_decoded_images()"]
    INV["Apply inverse normalization"]
    CLAMP["Clamp to [0, 255]"]
    CONVERT["Permute & convert to uint8"]
    OUTPUT["images: NumPy (B, H, W, 3)"]
    
    INPUT --> CHECK
    CHECK -->|"No"| TOCUDA
    CHECK -->|"Yes"| COMPUTE
    TOCUDA --> COMPUTE
    COMPUTE --> CALL
    CALL --> INV
    INV --> CLAMP
    CLAMP --> CONVERT
    CONVERT --> OUTPUT
```

**Diagram: Image Decoding Data Flow**

### Decoding Process

1. **Device Check** [generation/tokenizer/vtp_tokenizer.py:97-98](): Ensures latents are on CUDA device
2. **Dimension Computation** [generation/tokenizer/vtp_tokenizer.py:100-102](): Calculates output image size from latent dimensions
3. **VTP Decoding** [generation/tokenizer/vtp_tokenizer.py:104](): Calls `VTPModel.get_latents_decoded_images()` to reconstruct images
4. **Inverse Normalization** [generation/tokenizer/vtp_tokenizer.py:107](): Applies `transform_inv` to convert from normalized space to [0, 1]
5. **Quantization** [generation/tokenizer/vtp_tokenizer.py:109-110](): Scales to [0, 255] and converts to uint8
6. **Format Conversion** [generation/tokenizer/vtp_tokenizer.py:110](): Permutes to (B, H, W, 3) and converts to NumPy array

**Output Format**: NumPy array of shape (B, H, W, 3) with dtype uint8, values in [0, 255].

**Sources:** [generation/tokenizer/vtp_tokenizer.py:95-111]()

---

## Complete Encode-Decode Pipeline

The following diagram illustrates the complete data flow through `VTP_Tokenizer`:

```mermaid
graph TB
    subgraph "Input Processing"
        RAW["Raw Images (PIL)"]
        TRANS["img_transform()"]
        NORMED["Normalized Tensor (B, 3, H, W)"]
    end
    
    subgraph "Encoding Phase"
        ENC_INPUT["images: Tensor (B, 3, 256, 256)"]
        VTP_ENC["VTPModel.get_reconstruction_latents()"]
        LATENTS["latents: Tensor (B, 64, 16, 16)"]
    end
    
    subgraph "Latent Space Operations"
        LAT_STORE["Save to safetensors"]
        LAT_LOAD["Load from safetensors"]
        DIT["LightningDiT Training/Inference"]
    end
    
    subgraph "Decoding Phase"
        DEC_INPUT["z: Tensor (B, 64, 16, 16)"]
        VTP_DEC["VTPModel.get_latents_decoded_images()"]
        DECODED["Decoded Tensor (B, 3, 256, 256)"]
        INV_TRANS["Inverse Normalize + Quantize"]
        OUTPUT["NumPy Images (B, 256, 256, 3)"]
    end
    
    RAW --> TRANS
    TRANS --> NORMED
    NORMED --> ENC_INPUT
    ENC_INPUT --> VTP_ENC
    VTP_ENC --> LATENTS
    
    LATENTS --> LAT_STORE
    LAT_STORE --> LAT_LOAD
    LAT_LOAD --> DIT
    DIT --> DEC_INPUT
    
    DEC_INPUT --> VTP_DEC
    VTP_DEC --> DECODED
    DECODED --> INV_TRANS
    INV_TRANS --> OUTPUT
```

**Diagram: Complete VTP_Tokenizer Data Pipeline**

This pipeline shows how `VTP_Tokenizer` fits into the broader generation workflow:

1. **Preprocessing**: Raw images are transformed using `img_transform()` with center cropping, optional flipping, and normalization
2. **Encoding**: The `encode_images()` method converts normalized images to f16d64 latents (16×16 spatial, 64 channels)
3. **Latent Operations**: Encoded latents can be saved, loaded, or used for DiT training/inference (see [Training LightningDiT](#5.3))
4. **Decoding**: The `decode_to_images()` method reconstructs images from latents, applying inverse normalization and quantization

**Sources:** [generation/tokenizer/vtp_tokenizer.py:74-111]()

---

## Usage in Generation Workflows

`VTP_Tokenizer` is used in two main generation scripts:

### Feature Extraction

In `extract_features_vtp.py`, the tokenizer encodes entire datasets:

```
VTP_Tokenizer → encode_images() → Save latents as safetensors
```

See [Extracting Latent Features](#5.2) for details.

### Generation Inference

In `inference_lightningdit_vtp.py`, the tokenizer decodes generated latents:

```
Load latents from DiT → decode_to_images() → Save as images
```

See [Inference and Sampling](#5.4) for details.

**Sources:** [generation/tokenizer/vtp_tokenizer.py:1-112]()

---

## Code Location and Exports

The `VTP_Tokenizer` class is defined in:
- **Implementation**: [generation/tokenizer/vtp_tokenizer.py:14-112]()
- **Package Export**: [generation/tokenizer/__init__.py:1]()

The class can be imported as:

```python
from generation.tokenizer import VTP_Tokenizer
```

**Sources:** [generation/tokenizer/__init__.py:1](), [generation/tokenizer/vtp_tokenizer.py:1-112]()

---

# Page: Extracting Latent Features

# Extracting Latent Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generation/latent_stats/vtp_b/latents_stats.pt](generation/latent_stats/vtp_b/latents_stats.pt)
- [generation/latent_stats/vtp_l/latents_stats.pt](generation/latent_stats/vtp_l/latents_stats.pt)
- [generation/latent_stats/vtp_s/latents_stats.pt](generation/latent_stats/vtp_s/latents_stats.pt)
- [generation/scripts/extract_features_vtp.sh](generation/scripts/extract_features_vtp.sh)
- [generation/tools/extract_features_vtp.py](generation/tools/extract_features_vtp.py)

</details>



This page documents the process of extracting and saving latent representations from image datasets using VTP as a visual tokenizer. This is a preprocessing step required before training LightningDiT models in latent space.

For information about the VTP_Tokenizer class itself, see [VTP Tokenizer](#5.1). For training diffusion models on the extracted latents, see [Training LightningDiT](#5.3).

## Purpose and Scope

The latent extraction pipeline encodes raw images into VTP's f16d64 latent space and saves them in sharded safetensors files. This preprocessing enables efficient training of diffusion models without repeated encoding operations. The pipeline also computes dataset-wide latent statistics (mean and standard deviation) used for normalization during training.

## Overview

The extraction process transforms a dataset of images into a dataset of latent representations. This is performed once per dataset and VTP model variant, producing reusable latent embeddings for subsequent training runs.

### Extraction Pipeline

```mermaid
graph TB
    subgraph "Input"
        RAW["Raw Images<br/>(ImageFolder)"]
        CONFIG["Config YAML<br/>(data.raw_image_path)"]
        HF["HuggingFace Model<br/>(vae.hf_model_path)"]
    end
    
    subgraph "Initialization"
        TOKENIZER["VTP_Tokenizer<br/>(img_size, normalize_type)"]
        TRANSFORM["Image Transform<br/>(p_hflip=0.0/1.0)"]
        LOADER["DistributedSampler<br/>DataLoader"]
    end
    
    subgraph "Processing"
        ENCODE["tokenizer.encode_images()<br/>(batch processing)"]
        COLLECT["Collect batches<br/>(10000 images)"]
        SHARD["safetensors shard<br/>(latents, latents_flip, labels)"]
    end
    
    subgraph "Output"
        SHARDS["latents_rank{XX}_shard{YYY}.safetensors"]
        STATS["ImgLatentDataset<br/>(compute statistics)"]
        STATSFILE["latents_stats.pt<br/>(mean, std tensors)"]
    end
    
    CONFIG --> TOKENIZER
    HF --> TOKENIZER
    RAW --> TRANSFORM
    TOKENIZER --> TRANSFORM
    TRANSFORM --> LOADER
    LOADER --> ENCODE
    TOKENIZER --> ENCODE
    ENCODE --> COLLECT
    COLLECT --> SHARD
    SHARD --> SHARDS
    SHARDS --> STATS
    STATS --> STATSFILE
```

**Sources:** [generation/tools/extract_features_vtp.py:1-147]()

## Running the Extraction Script

### Using the Shell Wrapper

The recommended way to run extraction is through the shell script, which handles distributed setup:

```bash
bash generation/scripts/extract_features_vtp.sh generation/configs/train_vtp_l_dit_xl.yaml
```

The script automatically configures distributed training parameters from environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `GPUS_PER_NODE` | 8 | Number of GPUs per node |
| `WORLD_SIZE` | 1 | Total number of nodes |
| `RANK` | 0 | Node rank in multi-node setup |
| `MASTER_ADDR` | 127.0.0.1 | Master node address |
| `MASTER_PORT` | 1236 | Communication port |

**Sources:** [generation/scripts/extract_features_vtp.sh:1-19]()

### Configuration Parameters

The extraction script reads parameters from a YAML configuration file:

| Config Path | Purpose | Example |
|-------------|---------|---------|
| `data.raw_image_path` | Path to ImageFolder dataset | `/path/to/imagenet/train` |
| `train.output_dir` | Base directory for outputs | `./generation/latents` |
| `data.image_size` | Image resolution | `256` |
| `vae.per_proc_batch_size` | Batch size per GPU | `32` |
| `vae.hf_model_path` | VTP model identifier | `MiniMax-AI/VTP-L-f16d64` |
| `vae.normalize_type` | Normalization method | `imagenet` |

**Sources:** [generation/tools/extract_features_vtp.py:135-145]()

## Processing Pipeline Details

### VTP_Tokenizer Initialization

The tokenizer is configured with the target image size and normalization method:

```python
tokenizer = VTP_Tokenizer(
    hf_model_path=args.hf_model_path,
    img_size=args.image_size,
    horizon_flip=0.0,
    fp16=args.fp16,
    normalize_type=args.normalize_type
)
```

**Sources:** [generation/tools/extract_features_vtp.py:46-52]()

### Dual-Loader Strategy

The script creates two data loaders to process each image twice: once normally and once with horizontal flip augmentation. This doubles the effective dataset size:

```mermaid
graph LR
    subgraph "Dataset Setup"
        IMG["ImageFolder"]
        TRANSFORM0["transform<br/>(p_hflip=0.0)"]
        TRANSFORM1["transform<br/>(p_hflip=1.0)"]
        DS0["Dataset 0<br/>(no flip)"]
        DS1["Dataset 1<br/>(flipped)"]
    end
    
    subgraph "Sampling"
        SAMP0["DistributedSampler 0"]
        SAMP1["DistributedSampler 1"]
        LOAD0["DataLoader 0"]
        LOAD1["DataLoader 1"]
    end
    
    subgraph "Batch Processing"
        BATCH["zip(*loaders)"]
        ENC0["encode_images()<br/>(latents)"]
        ENC1["encode_images()<br/>(latents_flip)"]
    end
    
    IMG --> TRANSFORM0
    IMG --> TRANSFORM1
    TRANSFORM0 --> DS0
    TRANSFORM1 --> DS1
    DS0 --> SAMP0
    DS1 --> SAMP1
    SAMP0 --> LOAD0
    SAMP1 --> LOAD1
    LOAD0 --> BATCH
    LOAD1 --> BATCH
    BATCH --> ENC0
    BATCH --> ENC1
```

**Sources:** [generation/tools/extract_features_vtp.py:54-66]()

### Encoding Process

For each batch from both loaders:

1. **Encode**: Images are passed through `tokenizer.encode_images()` to produce latent tensors
2. **Detach**: Latents are detached from the computation graph and moved to CPU
3. **Accumulate**: Latents are collected in lists until 10,000 images are processed
4. **Save**: Accumulated latents are concatenated and saved as a safetensors shard

```python
for loader_idx, (x, y) in enumerate(batch_data):
    z = tokenizer.encode_images(x).detach().cpu()
    (latents if loader_idx == 0 else latents_flip).append(z)
    if loader_idx == 0:
        labels.append(y)
```

**Sources:** [generation/tools/extract_features_vtp.py:79-85]()

### Shard Saving

Every 10,000 images (approximately), the accumulated latents are saved to disk:

```python
save_dict = {
    'latents': torch.cat(latents, dim=0).contiguous(),
    'latents_flip': torch.cat(latents_flip, dim=0).contiguous(),
    'labels': torch.cat(labels, dim=0).contiguous()
}
save_file(save_dict, 
          os.path.join(output_dir, f'latents_rank{rank:02d}_shard{saved_files:03d}.safetensors'),
          metadata={'total_size': f'{save_dict["latents"].shape[0]}',
                   'dtype': f'{save_dict["latents"].dtype}',
                   'device': f'{save_dict["latents"].device}'})
```

**Sources:** [generation/tools/extract_features_vtp.py:88-99]()

## Output Structure

### Directory Organization

The extraction process creates a structured output directory:

```
{output_path}/latents/{model_name}/imgnet{size}_norm{type}/
├── latents_rank00_shard000.safetensors
├── latents_rank00_shard001.safetensors
├── ...
├── latents_rank07_shard012.safetensors
└── latents_stats.pt
```

**Directory Path Components:**
- `{model_name}`: Extracted from `hf_model_path` (e.g., `VTP-L-f16d64`)
- `imgnet{size}`: Image resolution (e.g., `imgnet256`)
- `norm{type}`: Normalization type (e.g., `normimagenet`)

**Sources:** [generation/tools/extract_features_vtp.py:38-43]()

### Safetensors Shard Format

Each shard file contains three tensors:

| Key | Shape | Description |
|-----|-------|-------------|
| `latents` | `[N, 64, 16, 16]` | Encoded latents (no augmentation) |
| `latents_flip` | `[N, 64, 16, 16]` | Encoded latents (horizontal flip) |
| `labels` | `[N]` | Class labels from ImageFolder |

Where `N` is approximately 10,000 divided by the number of ranks (typically ~1,250 per rank with 8 GPUs).

**Sources:** [generation/tools/extract_features_vtp.py:88-92](), [generation/tools/extract_features_vtp.py:106-110]()

### Latent Statistics File

After all shards are saved, the rank-0 process computes dataset-wide statistics:

```mermaid
graph LR
    subgraph "Statistics Computation"
        SHARDS["All safetensors shards"]
        DATASET["ImgLatentDataset<br/>(latent_norm=True)"]
        COMPUTE["Compute mean & std<br/>across all latents"]
        SAVE["latents_stats.pt"]
    end
    
    SHARDS --> DATASET
    DATASET --> COMPUTE
    COMPUTE --> SAVE
    
    subgraph "Statistics Contents"
        MEAN["mean: Tensor[1, 64, 1, 1]"]
        STD["std: Tensor[1, 64, 1, 1]"]
    end
    
    SAVE --> MEAN
    SAVE --> STD
```

The `latents_stats.pt` file is a PyTorch checkpoint containing two tensors:
- `mean`: Channel-wise mean across the entire dataset
- `std`: Channel-wise standard deviation across the entire dataset

**Sources:** [generation/tools/extract_features_vtp.py:121-124]()

### Pre-computed Statistics

The repository includes pre-computed latent statistics for three VTP model variants:

| Model Variant | Statistics File | Purpose |
|---------------|-----------------|---------|
| VTP-S-f16d64 | [generation/latent_stats/vtp_s/latents_stats.pt]() | Statistics for smallest model |
| VTP-B-f16d64 | [generation/latent_stats/vtp_b/latents_stats.pt]() | Statistics for base model |
| VTP-L-f16d64 | [generation/latent_stats/vtp_l/latents_stats.pt]() | Statistics for large model |

These files follow the standard PyTorch checkpoint format with `mean` and `std` tensors, enabling immediate training without re-extracting ImageNet latents.

**Sources:** [generation/latent_stats/vtp_s/latents_stats.pt:1-15](), [generation/latent_stats/vtp_b/latents_stats.pt:1-15](), [generation/latent_stats/vtp_l/latents_stats.pt:1-15]()

## Distributed Processing

### Multi-GPU Coordination

The script uses PyTorch's distributed package for parallel processing:

```mermaid
graph TB
    subgraph "Process Group"
        INIT["dist.init_process_group('nccl')"]
        RANK["rank = dist.get_rank()"]
        WORLD["world_size = dist.get_world_size()"]
    end
    
    subgraph "Data Partitioning"
        SAMPLER["DistributedSampler<br/>(rank, world_size)"]
        SUBSET["Each rank processes<br/>1/world_size of data"]
    end
    
    subgraph "Independent Processing"
        PROC0["Rank 0: shard000, shard001, ..."]
        PROC1["Rank 1: shard000, shard001, ..."]
        PROCN["Rank N: shard000, shard001, ..."]
    end
    
    subgraph "Synchronization"
        BARRIER1["dist.barrier()<br/>(wait for all ranks)"]
        STATS["Rank 0 computes statistics"]
        BARRIER2["dist.barrier()<br/>(ensure completion)"]
    end
    
    INIT --> RANK
    INIT --> WORLD
    RANK --> SAMPLER
    WORLD --> SAMPLER
    SAMPLER --> SUBSET
    SUBSET --> PROC0
    SUBSET --> PROC1
    SUBSET --> PROCN
    PROC0 --> BARRIER1
    PROC1 --> BARRIER1
    PROCN --> BARRIER1
    BARRIER1 --> STATS
    STATS --> BARRIER2
```

Each rank:
1. Processes a disjoint subset of the dataset (via `DistributedSampler`)
2. Saves its own shard files with rank identifier
3. Synchronizes at barriers to ensure completion
4. Only rank 0 computes final statistics from all shards

**Sources:** [generation/tools/extract_features_vtp.py:25-36](), [generation/tools/extract_features_vtp.py:58-66](), [generation/tools/extract_features_vtp.py:121-126]()

## Latent Tensor Properties

### Shape and Format

The output latents follow VTP's f16d64 format:

| Property | Value | Description |
|----------|-------|-------------|
| Spatial Compression | 16x | 256×256 images → 16×16 latents |
| Channel Dimension | 64 | Latent feature dimension |
| Data Type | `torch.float16` (if `--fp16`) or `torch.float32` | Half or full precision |
| Layout | `[batch, channels, height, width]` | Standard PyTorch format |

For a 256×256 input image, the latent shape is `[1, 64, 16, 16]`.

**Sources:** [generation/tools/extract_features_vtp.py:80-82]()

### Memory Considerations

With `per_proc_batch_size=32` and `image_size=256`:
- Input batch: 32 × 3 × 256 × 256 × 4 bytes ≈ 25 MB
- Output batch: 32 × 64 × 16 × 16 × 4 bytes ≈ 2 MB
- Compression ratio: ~12.5x in memory

This efficient compression enables training on much larger effective batch sizes in latent space.

## Example Workflow

### Complete Extraction Process

```mermaid
graph TB
    START["Start Extraction"]
    
    subgraph "Step 1: Prepare Configuration"
        YAML["Create/Edit YAML config<br/>Set paths and parameters"]
    end
    
    subgraph "Step 2: Launch Script"
        SHELL["bash extract_features_vtp.sh config.yaml"]
        TORCH["torchrun launches distributed processes"]
    end
    
    subgraph "Step 3: Processing"
        LOAD["Load VTP model from HuggingFace"]
        DATASET["Setup ImageFolder + transforms"]
        ENCODE["Encode images to latents"]
        SAVE["Save safetensors shards"]
    end
    
    subgraph "Step 4: Finalization"
        BARRIER["Synchronize all ranks"]
        STATS["Compute latent statistics"]
        DONE["Output ready for training"]
    end
    
    START --> YAML
    YAML --> SHELL
    SHELL --> TORCH
    TORCH --> LOAD
    LOAD --> DATASET
    DATASET --> ENCODE
    ENCODE --> SAVE
    SAVE --> BARRIER
    BARRIER --> STATS
    STATS --> DONE
```

### Expected Output

For ImageNet (1.28M training images) with 8 GPUs:
- Processing time: ~2-4 hours depending on hardware
- Number of shards: ~13 per rank (104 total)
- Total storage: ~20-30 GB for latents + statistics
- Files created: 104 `.safetensors` files + 1 `latents_stats.pt`

**Sources:** [generation/tools/extract_features_vtp.py:1-147]()

## Integration with Training Pipeline

The extracted latents are consumed by the LightningDiT training pipeline:

```mermaid
graph LR
    subgraph "Extraction Output"
        LATENTS["latents_rank*_shard*.safetensors"]
        STATS["latents_stats.pt"]
    end
    
    subgraph "Training Configuration"
        CONFIG["train_vtp_*_dit_*.yaml<br/>data.latent_path"]
        LATSTATS["data.latent_stats_path"]
    end
    
    subgraph "Training Process"
        DATASET["ImgLatentDataset<br/>(loads shards)"]
        NORM["Normalize using stats"]
        DIT["LightningDiT training"]
    end
    
    LATENTS --> DATASET
    STATS --> NORM
    CONFIG --> DATASET
    LATSTATS --> NORM
    DATASET --> NORM
    NORM --> DIT
```

The training configuration references the extraction output directory via `data.latent_path` and the statistics file via `data.latent_stats_path`. For details, see [Training LightningDiT](#5.3).

**Sources:** [generation/tools/extract_features_vtp.py:122-124]()

---

# Page: Training LightningDiT

# Training LightningDiT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generation/configs/train_vtp_b_dit_xl.yaml](generation/configs/train_vtp_b_dit_xl.yaml)
- [generation/scripts/train_lightningdit_vtp.sh](generation/scripts/train_lightningdit_vtp.sh)
- [generation/tools/train_lightningdit_vtp.py](generation/tools/train_lightningdit_vtp.py)

</details>



This page documents the process of training LightningDiT diffusion models on VTP latents. This includes the training scripts, distributed training setup, and configuration parameters.

**Scope**: This page covers the training phase of the generation pipeline. For extracting latents before training, see [Extracting Latent Features](#5.2). For running inference after training, see [Inference and Sampling](#5.4). For detailed configuration reference, see [Configuration Files](#5.5).

---

## Training Workflow Overview

The LightningDiT training process operates on pre-extracted VTP latents. The workflow consists of three main components:

1. **Configuration File**: YAML file specifying model architecture, training hyperparameters, and data paths
2. **Shell Script**: Distributed training launcher using Hugging Face Accelerate
3. **Training Script**: Python wrapper that integrates VTP with LightningDiT's training loop

```mermaid
graph LR
    subgraph "Prerequisites"
        LATENTS["Pre-extracted Latents<br/>(from 5.2)"]
        VTP_MODEL["VTP HuggingFace Model"]
        CONFIG["Configuration YAML"]
    end
    
    subgraph "Training Execution"
        SHELL["train_lightningdit_vtp.sh"]
        ACCELERATE["accelerate launch"]
        TRAIN_PY["train_lightningdit_vtp.py"]
    end
    
    subgraph "LightningDiT Framework"
        LOAD_CFG["load_config()"]
        DO_TRAIN["do_train()"]
        CKPT["Model Checkpoints"]
    end
    
    CONFIG --> SHELL
    SHELL --> ACCELERATE
    ACCELERATE --> TRAIN_PY
    TRAIN_PY --> LOAD_CFG
    LOAD_CFG --> DO_TRAIN
    VTP_MODEL --> TRAIN_PY
    LATENTS --> DO_TRAIN
    DO_TRAIN --> CKPT
```

**Sources**: [generation/scripts/train_lightningdit_vtp.sh:1-20](), [generation/tools/train_lightningdit_vtp.py:1-51]()

---

## Training Script Architecture

The training script [generation/tools/train_lightningdit_vtp.py:1-51]() serves as a thin wrapper that connects VTP with LightningDiT's training infrastructure.

### Script Components

```mermaid
graph TB
    subgraph "train_lightningdit_vtp.py"
        MAIN["main()"]
        PARSER["argparse.ArgumentParser"]
        ACCEL["Accelerator"]
        LOAD["load_config()"]
        CONFIG_MOD["Config Modification"]
        VTP_CFG["VTPConfig.from_pretrained()"]
        TRAIN["do_train()"]
    end
    
    subgraph "Mocking Layer"
        MOCK["Mock diffusers module<br/>(lines 8-13)"]
    end
    
    subgraph "External Dependencies"
        LIGHTNING["LightningDiT.train module"]
        VTP_HF["vtp.models.vtp_hf"]
    end
    
    MAIN --> PARSER
    MAIN --> ACCEL
    MAIN --> LOAD
    LOAD --> CONFIG_MOD
    CONFIG_MOD --> VTP_CFG
    VTP_CFG --> TRAIN
    ACCEL --> TRAIN
    
    MOCK --> MAIN
    LIGHTNING --> LOAD
    LIGHTNING --> TRAIN
    VTP_HF --> VTP_CFG
```

**Sources**: [generation/tools/train_lightningdit_vtp.py:1-51]()

### Key Initialization Steps

The script performs several critical initialization steps before training:

| Step | Code Location | Purpose |
|------|---------------|---------|
| Disable xformers | [generation/tools/train_lightningdit_vtp.py:5-6]() | Prevents xformers library conflicts |
| Mock diffusers | [generation/tools/train_lightningdit_vtp.py:8-13]() | Avoids importing unused diffusers dependencies |
| Set VTP model | [generation/tools/train_lightningdit_vtp.py:32]() | Configures `train_config['vae']['model_name'] = 'vtp'` |
| Load VTP config | [generation/tools/train_lightningdit_vtp.py:39-41]() | Extracts `downsample_ratio` from `VTPConfig` |
| Validate path | [generation/tools/train_lightningdit_vtp.py:36-37]() | Ensures `hf_model_path` is specified |

**Sources**: [generation/tools/train_lightningdit_vtp.py:5-42]()

---

## Distributed Training Setup

The shell script [generation/scripts/train_lightningdit_vtp.sh:1-20]() configures distributed training using Hugging Face Accelerate.

### Environment Variables

The following environment variables control the distributed training configuration:

```mermaid
graph LR
    subgraph "Environment Variables"
        GPUS["GPUS_PER_NODE<br/>(default: 8)"]
        NNODES["WORLD_SIZE/NNODES<br/>(default: 1)"]
        RANK["RANK/NODE_RANK<br/>(default: 0)"]
        ADDR["MASTER_ADDR<br/>(default: 127.0.0.1)"]
        PORT["MASTER_PORT<br/>(default: 1235)"]
    end
    
    subgraph "Accelerate Parameters"
        IP["--main_process_ip"]
        PORT_ARG["--main_process_port"]
        MRANK["--machine_rank"]
        NPROC["--num_processes"]
        NMACH["--num_machines"]
        MIXED["--mixed_precision bf16"]
    end
    
    ADDR --> IP
    PORT --> PORT_ARG
    RANK --> MRANK
    GPUS --> NPROC
    NNODES --> NPROC
    NNODES --> NMACH
```

**Sources**: [generation/scripts/train_lightningdit_vtp.sh:4-18]()

### Accelerate Launch Command

The script constructs the `accelerate launch` command as follows:

```
accelerate launch \
    --main_process_ip $MASTER_ADDR \
    --main_process_port $MASTER_PORT \
    --machine_rank $NODE_RANK \
    --num_processes $(($GPUS_PER_NODE*$NNODES)) \
    --num_machines $NNODES \
    --mixed_precision bf16 \
    generation/tools/train_lightningdit_vtp.py --config "$CONFIG"
```

Key features:
- **Total processes**: `GPUS_PER_NODE * NNODES` (automatically calculated)
- **Mixed precision**: `bf16` for memory efficiency and speed
- **Multi-node support**: Coordinates using `MASTER_ADDR` and `MASTER_PORT`

**Sources**: [generation/scripts/train_lightningdit_vtp.sh:12-19]()

---

## Configuration Structure

The YAML configuration file defines all training parameters. Below is the structure with key sections:

### Configuration Sections

```mermaid
graph TB
    subgraph "train_vtp_b_dit_xl.yaml"
        DATA["data:<br/>- data_path<br/>- raw_image_path<br/>- fid_reference_file<br/>- image_size: 256<br/>- num_classes: 1000"]
        MODEL["model:<br/>- model_type: LightningDiT-XL/1<br/>- in_chans: 64<br/>- use_rope: true<br/>- use_swiglu: true<br/>- use_rmsnorm: true"]
        TRAIN["train:<br/>- global_batch_size: 1024<br/>- max_steps: 100000<br/>- ckpt_every: 20000<br/>- exp_name: vtp_b_dit_xl"]
        TRANSPORT["transport:<br/>- prediction: velocity<br/>- path_type: Linear<br/>- use_cosine_loss: true<br/>- use_lognorm: true"]
        VAE["vae:<br/>- model_name: vtp<br/>- hf_model_path<br/>- downsample_ratio: 16<br/>- normalize_type: imagenet"]
        OPTIMIZER["optimizer:<br/>- lr: 0.0002<br/>- beta2: 0.95"]
    end
    
    DATA --> TRAIN
    MODEL --> TRAIN
    TRANSPORT --> TRAIN
    VAE --> TRAIN
    OPTIMIZER --> TRAIN
```

**Sources**: [generation/configs/train_vtp_b_dit_xl.yaml:1-61]()

### Required Modifications

Before training, you must modify the following paths in the configuration:

| Field | Line | Description |
|-------|------|-------------|
| `data.data_path` | [generation/configs/train_vtp_b_dit_xl.yaml:4]() | Path to pre-extracted latents directory (e.g., `generation/latent_stats/vtp_b`) |
| `data.raw_image_path` | [generation/configs/train_vtp_b_dit_xl.yaml:3]() | Path to ImageNet training images (used for some metrics) |
| `data.fid_reference_file` | [generation/configs/train_vtp_b_dit_xl.yaml:5]() | Path to FID reference statistics (e.g., `VIRTUAL_imagenet256_labeled.npz`) |
| `vae.hf_model_path` | [generation/configs/train_vtp_b_dit_xl.yaml:58]() | Path to pre-trained VTP HuggingFace model |

**Sources**: [generation/configs/train_vtp_b_dit_xl.yaml:3-5,58]()

### Model Architecture Parameters

The `model` section configures the LightningDiT architecture:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_type` | `LightningDiT-XL/1` | Model size variant (XL or B) |
| `in_chans` | `64` | Input channels (matches VTP latent dimension) |
| `use_rope` | `true` | Rotary positional embeddings |
| `use_swiglu` | `true` | SwiGLU activation function |
| `use_rmsnorm` | `true` | RMSNorm instead of LayerNorm |
| `use_qknorm` | `false` | Query-key normalization |
| `wo_shift` | `false` | Whether to disable adaptive layer norm shift |

**Sources**: [generation/configs/train_vtp_b_dit_xl.yaml:11-18]()

### Transport Configuration

The `transport` section defines the flow matching / optimal transport training objective:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `prediction` | `velocity` | Predict velocity field for ODE |
| `path_type` | `Linear` | Straight-line interpolation path |
| `use_cosine_loss` | `true` | Cosine-weighted loss over time |
| `use_lognorm` | `true` | Log-normal timestep sampling |
| `lognorm_mu` | `-0.5` | Mean of log-normal distribution |
| `lognorm_sigma` | `1.25` | Standard deviation of log-normal |

**Sources**: [generation/configs/train_vtp_b_dit_xl.yaml:45-54]()

---

## Training Execution Flow

### Command-Line Usage

To launch single-node training:

```bash
bash generation/scripts/train_lightningdit_vtp.sh generation/configs/train_vtp_b_dit_xl.yaml
```

To launch multi-node training, set environment variables:

```bash
# On node 0 (master)
export GPUS_PER_NODE=8
export WORLD_SIZE=2
export RANK=0
export MASTER_ADDR=192.168.1.100
export MASTER_PORT=1235
bash generation/scripts/train_lightningdit_vtp.sh generation/configs/train_vtp_b_dit_xl.yaml

# On node 1
export GPUS_PER_NODE=8
export WORLD_SIZE=2
export RANK=1
export MASTER_ADDR=192.168.1.100
export MASTER_PORT=1235
bash generation/scripts/train_lightningdit_vtp.sh generation/configs/train_vtp_b_dit_xl.yaml
```

**Sources**: [generation/scripts/train_lightningdit_vtp.sh:1-20]()

### Training Process Flow

```mermaid
graph TB
    START["Start Training"]
    PARSE["Parse --config argument"]
    LOAD_CFG["load_config(args.config)"]
    SET_VTP["Set vae.model_name = 'vtp'"]
    LOAD_HF["Load VTPConfig from hf_model_path"]
    EXTRACT_DS["Extract downsample_ratio from VTPConfig"]
    DO_TRAIN["do_train(train_config, accelerator)"]
    
    subgraph "do_train() - LightningDiT"
        INIT_MODEL["Initialize LightningDiT model"]
        LOAD_LATENTS["Load latent dataset"]
        LOAD_VTP["Load VTP decoder for visualization"]
        TRAIN_LOOP["Training loop:<br/>- Sample timesteps<br/>- Forward pass<br/>- Compute loss<br/>- Backward pass"]
        CHECKPOINT["Save checkpoint every ckpt_every steps"]
        VALIDATE["Periodic validation and FID computation"]
    end
    
    START --> PARSE
    PARSE --> LOAD_CFG
    LOAD_CFG --> SET_VTP
    SET_VTP --> LOAD_HF
    LOAD_HF --> EXTRACT_DS
    EXTRACT_DS --> DO_TRAIN
    DO_TRAIN --> INIT_MODEL
    INIT_MODEL --> LOAD_LATENTS
    LOAD_LATENTS --> LOAD_VTP
    LOAD_VTP --> TRAIN_LOOP
    TRAIN_LOOP --> CHECKPOINT
    TRAIN_LOOP --> VALIDATE
    VALIDATE --> TRAIN_LOOP
    CHECKPOINT --> TRAIN_LOOP
```

**Sources**: [generation/tools/train_lightningdit_vtp.py:24-46]()

### VTP Integration Points

The training script integrates VTP at specific points:

1. **Configuration Phase** [generation/tools/train_lightningdit_vtp.py:32]():
   - Sets `train_config['vae']['model_name'] = 'vtp'` to signal use of VTP instead of standard VAE

2. **Downsample Ratio Extraction** [generation/tools/train_lightningdit_vtp.py:39-41]():
   - Loads `VTPConfig` from HuggingFace path
   - Extracts `vision_patch_size` and sets as `downsample_ratio`
   - This ensures spatial dimensions match the latent space

3. **Training Loop** (executed by `do_train()` in LightningDiT):
   - Loads VTP model for decoding latents during visualization
   - Uses VTP's normalization parameters for proper denormalization
   - References pre-extracted latents from `data.data_path`

**Sources**: [generation/tools/train_lightningdit_vtp.py:32-41]()

---

## Training Hyperparameters

### Core Training Settings

From [generation/configs/train_vtp_b_dit_xl.yaml:35-44]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `global_batch_size` | `1024` | Total batch size across all GPUs |
| `max_steps` | `100000` | Total training steps (100K) |
| `ckpt_every` | `20000` | Checkpoint save frequency |
| `log_every` | `100` | Logging frequency |
| `global_seed` | `0` | Random seed for reproducibility |
| `exp_name` | `vtp_b_dit_xl` | Experiment name for output directory |
| `output_dir` | `output/generation` | Base directory for checkpoints and logs |

### Optimizer Settings

From [generation/configs/train_vtp_b_dit_xl.yaml:19-21]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `lr` | `0.0002` | Learning rate (2e-4) |
| `beta2` | `0.95` | Adam optimizer beta2 parameter |

The optimizer uses AdamW with default `beta1=0.9` and weight decay as specified in LightningDiT.

### Data Settings

From [generation/configs/train_vtp_b_dit_xl.yaml:2-10]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `image_size` | `256` | Original image size (before encoding) |
| `latent_multiplier` | `1.0` | Scaling factor for latents |
| `latent_norm` | `true` | Whether to normalize latents |
| `num_classes` | `1000` | Number of ImageNet classes |
| `num_workers` | `8` | DataLoader workers per process |

**Sources**: [generation/configs/train_vtp_b_dit_xl.yaml:2-44]()

---

## Output and Checkpointing

### Directory Structure

Training outputs are saved to `output/generation/<exp_name>/`:

```
output/generation/vtp_b_dit_xl/
├── checkpoints/
│   ├── 0020000.pt
│   ├── 0040000.pt
│   ├── 0060000.pt
│   └── ...
├── logs/
│   └── training.log
└── samples/
    └── step_<N>/
        └── generated_images.png
```

### Checkpoint Contents

Each checkpoint file contains:
- Model state dict
- Optimizer state dict
- Training step number
- Random number generator states
- Configuration snapshot

**Sources**: [generation/configs/train_vtp_b_dit_xl.yaml:37-44]()

---

## Summary

The LightningDiT training system provides a streamlined pipeline for training diffusion models on VTP latents:

1. **Distributed Training**: Use `train_lightningdit_vtp.sh` with environment variables for multi-node training
2. **VTP Integration**: The training script automatically configures VTP as the tokenizer
3. **Configuration**: YAML files control all aspects of model architecture and training
4. **Checkpointing**: Regular checkpoints enable resumption and model selection

For next steps, see [Inference and Sampling](#5.4) to learn how to generate images with trained models.

**Sources**: [generation/scripts/train_lightningdit_vtp.sh:1-20](), [generation/tools/train_lightningdit_vtp.py:1-51](), [generation/configs/train_vtp_b_dit_xl.yaml:1-61]()

---

# Page: Inference and Sampling

# Inference and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generation/scripts/inference_lightningdit_vtp.sh](generation/scripts/inference_lightningdit_vtp.sh)
- [generation/tools/inference_lightningdit_vtp.py](generation/tools/inference_lightningdit_vtp.py)

</details>



This page documents the inference and sampling process for generating images using trained LightningDiT models with VTP tokenizers. It covers the sampling scripts, configuration parameters including ODE solvers and Classifier-Free Guidance (CFG), and FID evaluation.

For information about training LightningDiT models, see [Training LightningDiT](#5.3). For details about the VTP tokenizer used for encoding and decoding, see [VTP Tokenizer](#5.1).

## Overview

The inference pipeline generates images by sampling from a trained LightningDiT model in VTP's latent space, then decoding the latent samples back to pixel space using VTP's decoder. The process supports distributed sampling across multiple GPUs and nodes, configurable sampling methods, and automatic FID calculation for evaluation.

**Sources:** [generation/tools/inference_lightningdit_vtp.py:1-165](), [README.md:225-228]()

## Inference Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Configuration"
        CONFIG["Config YAML<br/>train_vtp_*_dit_*.yaml"]
        CKPT["DiT Checkpoint<br/>ckpt_path"]
        HFVTP["HuggingFace VTP Model<br/>hf_model_path"]
    end
    
    subgraph "Model Loading"
        VTPCONFIG["VTPConfig.from_pretrained<br/>patch_size, in_chans"]
        TOKENIZER["VTP_Tokenizer<br/>decode latents → images"]
        DITMODEL["LightningDiT Model<br/>XL or B variant"]
    end
    
    subgraph "Sampling Process"
        DOSAMPLE["do_sample()<br/>from LightningDiT"]
        NOISE["Random Noise<br/>z ~ N(0,I)"]
        ODE["ODE Solver<br/>timestep_shift, num_steps"]
        CFG["Classifier-Free Guidance<br/>cfg_scale"]
        LATENTS["Sampled Latents<br/>16x16x64"]
    end
    
    subgraph "Decoding & Evaluation"
        DECODE["VTP Decoder<br/>latents → pixels"]
        SAMPLES["Generated Images<br/>256x256 PNG"]
        FID["FID Calculation<br/>vs reference stats"]
    end
    
    CONFIG --> VTPCONFIG
    CONFIG --> DITMODEL
    CONFIG --> DOSAMPLE
    CKPT --> DITMODEL
    HFVTP --> VTPCONFIG
    HFVTP --> TOKENIZER
    
    VTPCONFIG --> DITMODEL
    DITMODEL --> DOSAMPLE
    TOKENIZER --> DECODE
    
    NOISE --> DOSAMPLE
    ODE --> DOSAMPLE
    CFG --> DOSAMPLE
    DOSAMPLE --> LATENTS
    
    LATENTS --> DECODE
    DECODE --> SAMPLES
    SAMPLES --> FID
    
    style DOSAMPLE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TOKENIZER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SAMPLES fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [generation/tools/inference_lightningdit_vtp.py:69-161]()

## Script Usage

### Basic Command

The primary script for inference is `inference_lightningdit_vtp.sh`, which wraps the Python inference script with distributed execution support:

```bash
bash generation/scripts/inference_lightningdit_vtp.sh generation/configs/train_vtp_l_dit_xl.yaml
```

**Sources:** [README.md:225-228](), [generation/scripts/inference_lightningdit_vtp.sh:1-20]()

### Distributed Sampling Configuration

The shell script supports multi-node distributed sampling through environment variables:

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `GPUS_PER_NODE` | 8 | Number of GPUs per node |
| `WORLD_SIZE` | 1 | Total number of nodes |
| `RANK` | 0 | Current node rank |
| `MASTER_ADDR` | 127.0.0.1 | Master node address |
| `MASTER_PORT` | 1235 | Master node port |

Example for multi-node sampling:
```bash
# Node 0
GPUS_PER_NODE=8 WORLD_SIZE=2 RANK=0 MASTER_ADDR=192.168.1.100 \
bash generation/scripts/inference_lightningdit_vtp.sh config.yaml

# Node 1
GPUS_PER_NODE=8 WORLD_SIZE=2 RANK=1 MASTER_ADDR=192.168.1.100 \
bash generation/scripts/inference_lightningdit_vtp.sh config.yaml
```

**Sources:** [generation/scripts/inference_lightningdit_vtp.sh:4-19]()

### Command-Line Arguments

The Python inference script accepts the following arguments:

| Argument | Required | Description |
|----------|----------|-------------|
| `--config` | Yes | Path to training config YAML file |
| `--demo` | No | Enable demo mode for quick testing (no FID calculation) |

Example with demo mode:
```bash
accelerate launch generation/tools/inference_lightningdit_vtp.py \
    --config generation/configs/train_vtp_l_dit_xl.yaml \
    --demo
```

**Sources:** [generation/tools/inference_lightningdit_vtp.py:69-73]()

## Configuration Parameters

```mermaid
graph LR
    subgraph "sample: Configuration Section"
        METHOD["sampling_method<br/>ODE solver type"]
        STEPS["num_sampling_steps<br/>denoising iterations"]
        SHIFT["timestep_shift<br/>rectified flow adjustment"]
        CFG["cfg_scale<br/>guidance strength"]
        FIDNUM["fid_num<br/>samples for evaluation"]
    end
    
    subgraph "train: Configuration Section"
        SEED["global_seed<br/>random seed"]
        EXPNAME["exp_name<br/>experiment identifier"]
        OUTDIR["output_dir<br/>base directory"]
    end
    
    subgraph "vae: Configuration Section"
        HFPATH["hf_model_path<br/>VTP model location"]
        NORMALIZE["normalize_type<br/>half or full"]
    end
    
    subgraph "Derived Settings"
        LOGDIR["logs/{exp_name}<br/>inference logs"]
        SAMPLEDIR["samples/{exp_name}<br/>generated images"]
    end
    
    EXPNAME --> LOGDIR
    EXPNAME --> SAMPLEDIR
    OUTDIR --> LOGDIR
    OUTDIR --> SAMPLEDIR
    
    METHOD -.-> DOSAMPLE["do_sample() function"]
    STEPS -.-> DOSAMPLE
    SHIFT -.-> DOSAMPLE
    CFG -.-> DOSAMPLE
    SEED -.-> DOSAMPLE
    
    style METHOD fill:#f9f9f9,stroke:#333
    style STEPS fill:#f9f9f9,stroke:#333
    style SHIFT fill:#f9f9f9,stroke:#333
    style CFG fill:#f9f9f9,stroke:#333
```

**Sources:** [generation/tools/inference_lightningdit_vtp.py:76-94]()

### Sampling Method Parameters

The sampling configuration is specified in the `sample` section of the YAML config:

| Parameter | Type | Description |
|-----------|------|-------------|
| `sampling_method` | string | ODE solver algorithm (e.g., "euler", "dopri5") |
| `num_sampling_steps` | int | Number of denoising iterations |
| `timestep_shift` | float | Rectified flow timestep adjustment |
| `cfg_scale` | float | Classifier-Free Guidance scale (1.0 = no guidance) |
| `fid_num` | int | Number of samples to generate for FID calculation |

The script logs these parameters at startup for reproducibility:

```
Sampling config: method=euler, steps=50, shift=1.0, cfg=1.5, fid_num=50000, seed=42
```

**Sources:** [generation/tools/inference_lightningdit_vtp.py:85-94]()

### VTP Tokenizer Configuration

The VTP tokenizer is configured through the `vae` section:

```python
normalize_type = train_config['vae'].get('normalize_type', 'half')
vae = VTP_Tokenizer(
    hf_model_path=hf_model_path,
    img_size=train_config['data']['image_size'],
    normalize_type=normalize_type
)
```

The `hf_model_path` must point to a HuggingFace model directory or identifier. The tokenizer is used to decode generated latents back to pixel space.

**Sources:** [generation/tools/inference_lightningdit_vtp.py:98-139]()

## Sampling Process

```mermaid
graph TB
    subgraph "Initialization"
        LOADCONFIG["Load Config YAML"]
        LOADVTP["Load VTPConfig<br/>get patch_size, in_chans"]
        CREATEMODEL["Create LightningDiT Model"]
        CREATEVAE["Create VTP_Tokenizer"]
        LOADCKPT["Load Checkpoint<br/>ckpt_path"]
    end
    
    subgraph "Sampling Loop (do_sample)"
        INITNOISE["Initialize Noise<br/>z_T ~ N(0, I)"]
        TIMESTEPS["Generate Timesteps<br/>T → 0 with shift"]
        DENOISE["Denoising Loop"]
        PREDICT["Model Prediction<br/>velocity or noise"]
        CFGAPPLY["Apply CFG<br/>conditional + unconditional"]
        ODEUPDATE["ODE Solver Step<br/>z_t → z_(t-1)"]
        FINALLATENT["Final Latents z_0"]
    end
    
    subgraph "Decoding"
        VTPDECODE["VTP Decoder<br/>decode(z_0)"]
        SAVEIMAGES["Save PNG Images<br/>output/{exp_name}/samples"]
    end
    
    LOADCONFIG --> LOADVTP
    LOADVTP --> CREATEMODEL
    LOADVTP --> CREATEVAE
    CREATEMODEL --> LOADCKPT
    LOADCKPT --> INITNOISE
    
    INITNOISE --> TIMESTEPS
    TIMESTEPS --> DENOISE
    DENOISE --> PREDICT
    PREDICT --> CFGAPPLY
    CFGAPPLY --> ODEUPDATE
    ODEUPDATE --> DENOISE
    DENOISE --> FINALLATENT
    
    FINALLATENT --> VTPDECODE
    CREATEVAE --> VTPDECODE
    VTPDECODE --> SAVEIMAGES
    
    style DENOISE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VTPDECODE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [generation/tools/inference_lightningdit_vtp.py:119-141]()

### Model Instantiation

The LightningDiT model is instantiated with configuration parameters derived from the YAML config and VTP model:

```python
latent_size = train_config['data']['image_size'] // train_config['vae']['downsample_ratio']

model = LightningDiT_models[train_config['model']['model_type']](
    input_size=latent_size,
    num_classes=train_config['data']['num_classes'],
    use_qknorm=train_config['model']['use_qknorm'],
    use_swiglu=train_config['model'].get('use_swiglu', False),
    use_rope=train_config['model'].get('use_rope', False),
    use_rmsnorm=train_config['model'].get('use_rmsnorm', False),
    wo_shift=train_config['model'].get('wo_shift', False),
    in_channels=train_config['model'].get('in_chans', in_chans),
    learn_sigma=train_config['model'].get('learn_sigma', False),
)
```

The `latent_size` is computed by dividing the image size by the downsample ratio (patch size), which is extracted from the VTP model configuration.

**Sources:** [generation/tools/inference_lightningdit_vtp.py:103-131]()

### Core Sampling Function

The actual sampling is performed by calling `do_sample()` from LightningDiT, which implements the ODE-based generation:

```python
sample_folder_dir = do_sample(
    train_config, 
    accelerator, 
    ckpt_path=ckpt_path, 
    model=model, 
    vae=vae, 
    demo_sample_mode=args.demo
)
```

This function handles:
- Random noise initialization
- ODE integration with the specified solver
- Classifier-Free Guidance application
- Distributed sampling across multiple GPUs
- Saving generated images to disk

**Sources:** [generation/tools/inference_lightningdit_vtp.py:141]()

## ODE Solvers and Timestep Shifting

### Timestep Shift

The `timestep_shift` parameter adjusts the timestep schedule for rectified flow models. A shift value transforms the linear timestep schedule t ∈ [0, 1] to improve sampling quality. Common values are:

- `1.0`: No shift (linear schedule)
- `3.0`: Typical shift for improved quality
- Higher values: More emphasis on early denoising steps

### Sampling Methods

The `sampling_method` parameter specifies the ODE solver algorithm. Common options include:

| Method | Description | Speed | Quality |
|--------|-------------|-------|---------|
| `euler` | First-order Euler method | Fast | Good |
| `heun` | Second-order Heun method | Medium | Better |
| `dopri5` | Adaptive Runge-Kutta | Slow | Best |

The choice of solver balances sampling speed against quality. Euler is typically used for fast iteration, while higher-order methods improve quality at the cost of more function evaluations.

**Sources:** [generation/tools/inference_lightningdit_vtp.py:86-90]()

## Classifier-Free Guidance (CFG)

The `cfg_scale` parameter controls the strength of Classifier-Free Guidance during sampling. CFG improves sample quality by guiding the generation toward class-conditional distributions.

**CFG Mechanism:**
```
z_predicted = z_unconditional + cfg_scale * (z_conditional - z_unconditional)
```

| CFG Scale | Effect |
|-----------|--------|
| `1.0` | No guidance (unconditional sampling) |
| `1.5-2.0` | Moderate guidance (typical range) |
| `>2.0` | Strong guidance (may reduce diversity) |

Higher CFG values produce samples more aligned with class labels but may sacrifice diversity and introduce artifacts.

**Sources:** [generation/tools/inference_lightningdit_vtp.py:91]()

## FID Evaluation

After sampling completes, the script automatically calculates the FID (Fréchet Inception Distance) score to evaluate generation quality.

```mermaid
graph LR
    SAMPLES["Generated Samples<br/>output/{exp_name}/samples"]
    REFERENCE["Reference Statistics<br/>fid_reference_file"]
    CALCULATE["calculate_fid_given_paths"]
    FID["FID Score"]
    
    SAMPLES --> CALCULATE
    REFERENCE --> CALCULATE
    CALCULATE --> FID
    
    style CALCULATE fill:#f9f9f9,stroke:#333
```

### FID Calculation Process

```python
if not args.demo and accelerator.process_index == 0:
    fid = calculate_fid_given_paths(
        [train_config['data']['fid_reference_file'], sample_folder_dir],
        batch_size=50,
        dims=2048,
        device='cuda',
        num_workers=8,
        sp_len=train_config['sample']['fid_num']
    )
    logger.info(f'FID: {fid}')
```

**Key parameters:**
- `fid_reference_file`: Path to pre-computed Inception statistics for the reference dataset (typically ImageNet validation set)
- `fid_num`: Number of generated samples to use for FID calculation (typically 50,000 for standard evaluation)
- `batch_size`: Batch size for Inception feature extraction (50)
- `dims`: Inception feature dimensionality (2048)

FID calculation only runs on rank 0 process and is skipped in demo mode for faster iteration.

**Sources:** [generation/tools/inference_lightningdit_vtp.py:143-161]()

### Reference Statistics

The configuration must specify the reference statistics file:

```yaml
data:
  fid_reference_file: "/path/to/VIRTUAL_imagenet256_labeled.npz"
```

This file contains pre-computed Inception-v3 statistics for the reference dataset, which are compared against the generated samples to compute FID.

**Sources:** [generation/tools/inference_lightningdit_vtp.py:151-159]()

## Demo Mode

Demo mode provides fast sampling for testing without FID calculation:

```bash
accelerate launch generation/tools/inference_lightningdit_vtp.py \
    --config config.yaml \
    --demo
```

**Differences from standard mode:**

| Feature | Standard Mode | Demo Mode |
|---------|--------------|-----------|
| Sample Count | `fid_num` (e.g., 50,000) | Small number (e.g., 100) |
| FID Calculation | Yes | No |
| Use Case | Final evaluation | Quick testing, visualization |

Demo mode is useful for:
- Verifying checkpoint loading
- Testing sampling parameters
- Visual inspection of samples
- Debugging inference pipeline

**Sources:** [generation/tools/inference_lightningdit_vtp.py:72-73](), [generation/tools/inference_lightningdit_vtp.py:141](), [generation/tools/inference_lightningdit_vtp.py:143]()

## Logging

The inference script maintains comprehensive logging for reproducibility and debugging:

```mermaid
graph TB
    LOGGER["Logger Setup"]
    CONSOLE["Console Output<br/>all ranks"]
    LOGFILE["Log File<br/>logs/{exp_name}/inference_YYYYMMDD_HHMMSS.log<br/>rank 0 only"]
    
    CONFIG_LOG["Sampling Config<br/>method, steps, shift, cfg, seed"]
    VTP_LOG["VTP Model<br/>hf_model_path"]
    CKPT_LOG["Checkpoint Path<br/>ckpt_path"]
    FID_LOG["FID Result<br/>final score"]
    
    LOGGER --> CONSOLE
    LOGGER --> LOGFILE
    
    CONFIG_LOG --> LOGGER
    VTP_LOG --> LOGGER
    CKPT_LOG --> LOGGER
    FID_LOG --> LOGGER
    
    style LOGGER fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Log File Location

Log files are saved to:
```
{output_dir}/{exp_name}/logs/inference_YYYYMMDD_HHMMSS.log
```

### Logged Information

The script logs:
1. **Startup**: Sampling configuration (method, steps, shift, cfg_scale, fid_num, seed)
2. **Model**: VTP model path and checkpoint path
3. **Progress**: Sampling progress from do_sample()
4. **Results**: FID score after calculation

Example log output:
```
[2025-01-15 10:30:00] Log file: output/vtp_l_dit_xl/logs/inference_20250115_103000.log
[2025-01-15 10:30:01] Sampling config: method=euler, steps=50, shift=3.0, cfg=1.5, fid_num=50000, seed=42
[2025-01-15 10:30:02] Using VTP model: /path/to/MiniMaxAI/VTP-Large-f16d64
[2025-01-15 10:30:03] Using ckpt: output/vtp_l_dit_xl/checkpoints/0080000.pt
[2025-01-15 10:35:00] Calculating FID with 50000 samples
[2025-01-15 10:37:30] FID: 2.81
```

**Sources:** [generation/tools/inference_lightningdit_vtp.py:44-66](), [generation/tools/inference_lightningdit_vtp.py:79-94](), [generation/tools/inference_lightningdit_vtp.py:109-117](), [generation/tools/inference_lightningdit_vtp.py:150-160]()

## Output Directory Structure

After inference, the output directory has the following structure:

```
{output_dir}/{exp_name}/
├── samples/
│   ├── 00000.png
│   ├── 00001.png
│   └── ...
└── logs/
    └── inference_YYYYMMDD_HHMMSS.log
```

- `samples/`: Contains all generated images in PNG format
- `logs/`: Contains timestamped inference logs

**Sources:** [generation/tools/inference_lightningdit_vtp.py:79-82](), [generation/tools/inference_lightningdit_vtp.py:141]()

## Complete Workflow Example

```mermaid
graph TD
    START["Start Inference"]
    PREPARE["Prepare Configuration<br/>train_vtp_l_dit_xl.yaml"]
    LAUNCH["Launch Script<br/>inference_lightningdit_vtp.sh"]
    
    LOAD["Load Models<br/>VTP + DiT checkpoint"]
    SAMPLE["Sample Images<br/>50,000 samples"]
    DECODE["Decode Latents<br/>VTP decoder"]
    SAVE["Save Images<br/>output/*/samples/"]
    
    FID["Calculate FID<br/>vs ImageNet reference"]
    LOG["Log Results<br/>FID: 2.81"]
    
    START --> PREPARE
    PREPARE --> LAUNCH
    LAUNCH --> LOAD
    LOAD --> SAMPLE
    SAMPLE --> DECODE
    DECODE --> SAVE
    SAVE --> FID
    FID --> LOG
    
    style SAMPLE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FID fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Typical usage:**

1. Train a LightningDiT model (see [Training LightningDiT](#5.3))
2. Prepare a config YAML with sampling parameters
3. Run inference script:
   ```bash
   bash generation/scripts/inference_lightningdit_vtp.sh generation/configs/train_vtp_l_dit_xl.yaml
   ```
4. Wait for sampling and FID calculation
5. Find results in `{output_dir}/{exp_name}/samples/` and log file

**Sources:** [README.md:225-228](), [generation/tools/inference_lightningdit_vtp.py:69-161]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generation/configs/train_vtp_b_dit_xl.yaml](generation/configs/train_vtp_b_dit_xl.yaml)
- [generation/configs/train_vtp_l_dit_b_demo.yaml](generation/configs/train_vtp_l_dit_b_demo.yaml)
- [generation/configs/train_vtp_l_dit_xl.yaml](generation/configs/train_vtp_l_dit_xl.yaml)
- [generation/configs/train_vtp_s_dit_xl.yaml](generation/configs/train_vtp_s_dit_xl.yaml)

</details>



This document provides a reference guide for the YAML configuration files used to train LightningDiT models on VTP latents. These files control all aspects of the training pipeline including model architecture, data loading, optimization, and sampling parameters.

For information about the training process itself, see [Training LightningDiT](#5.3). For inference and sampling parameters, see [Inference and Sampling](#5.4).

## Overview

The repository provides four pre-configured YAML files for different VTP and DiT model size combinations:

| Configuration File | VTP Variant | DiT Model | Purpose |
|-------------------|-------------|-----------|---------|
| `train_vtp_s_dit_xl.yaml` | VTP-S | DiT-XL/1 | Small tokenizer with extra-large diffusion model |
| `train_vtp_b_dit_xl.yaml` | VTP-B | DiT-XL/1 | Base tokenizer with extra-large diffusion model |
| `train_vtp_l_dit_xl.yaml` | VTP-L | DiT-XL/1 | Large tokenizer with extra-large diffusion model (highest quality) |
| `train_vtp_l_dit_b_demo.yaml` | VTP-L | DiT-B/1 | Large tokenizer with base diffusion model (demo configuration) |

All configuration files are located at [generation/configs/]().

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml](), [generation/configs/train_vtp_b_dit_xl.yaml](), [generation/configs/train_vtp_l_dit_xl.yaml](), [generation/configs/train_vtp_l_dit_b_demo.yaml]()

## Configuration Structure

Each YAML file is organized into seven main sections:

```mermaid
graph TB
    CONFIG["Configuration File<br/>(*.yaml)"]
    
    CKPT["ckpt_path<br/>Model checkpoint path"]
    DATA["data<br/>Dataset and latent settings"]
    MODEL["model<br/>DiT architecture"]
    OPT["optimizer<br/>Training optimizer"]
    SAMPLE["sample<br/>Inference parameters"]
    TRAIN["train<br/>Training loop settings"]
    TRANSPORT["transport<br/>Flow matching/ODE"]
    VAE["vae<br/>VTP tokenizer config"]
    
    CONFIG --> CKPT
    CONFIG --> DATA
    CONFIG --> MODEL
    CONFIG --> OPT
    CONFIG --> SAMPLE
    CONFIG --> TRAIN
    CONFIG --> TRANSPORT
    CONFIG --> VAE
    
    DATA --> LOAD["train_lightningdit_vtp.py<br/>Data loading"]
    MODEL --> LOAD
    VAE --> LOAD
    
    TRAIN --> LOOP["Training loop"]
    OPT --> LOOP
    TRANSPORT --> LOOP
    
    SAMPLE --> INFER["inference_lightningdit_vtp.py<br/>Sampling"]
    CKPT --> INFER
```

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:1-61]()

## Model Size Combinations

The four configurations represent different combinations of VTP tokenizer sizes and DiT model architectures:

```mermaid
graph LR
    subgraph VTP_Variants["VTP Tokenizer Variants"]
        VTP_S["VTP-S<br/>~300M params"]
        VTP_B["VTP-B<br/>~300M params"]
        VTP_L["VTP-L<br/>~300M params"]
    end
    
    subgraph DiT_Variants["DiT Model Variants"]
        DiT_B["DiT-B/1<br/>Base"]
        DiT_XL["DiT-XL/1<br/>Extra Large"]
    end
    
    subgraph Configs["Configuration Files"]
        C1["train_vtp_s_dit_xl.yaml"]
        C2["train_vtp_b_dit_xl.yaml"]
        C3["train_vtp_l_dit_xl.yaml"]
        C4["train_vtp_l_dit_b_demo.yaml"]
    end
    
    VTP_S --> C1
    VTP_B --> C2
    VTP_L --> C3
    VTP_L --> C4
    
    DiT_XL --> C1
    DiT_XL --> C2
    DiT_XL --> C3
    DiT_B --> C4
    
    C1 --> STATS1["latent_stats/vtp_s/"]
    C2 --> STATS2["latent_stats/vtp_b/"]
    C3 --> STATS3["latent_stats/vtp_l/"]
    C4 --> STATS3
```

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml:4](), [generation/configs/train_vtp_b_dit_xl.yaml:4](), [generation/configs/train_vtp_l_dit_xl.yaml:4](), [generation/configs/train_vtp_l_dit_b_demo.yaml:4]()

## Parameters Requiring Modification

Before training or inference, certain paths in the configuration files must be updated to match your local environment:

### Required Path Updates

| Parameter | Location | Purpose | Example |
|-----------|----------|---------|---------|
| `data.raw_image_path` | [train_vtp_l_dit_xl.yaml:3]() | Path to ImageNet training images | `/path/to/imagenet/train` |
| `data.data_path` | [train_vtp_l_dit_xl.yaml:4]() | Path to pre-extracted VTP latents | `generation/latent_stats/vtp_l` |
| `data.fid_reference_file` | [train_vtp_l_dit_xl.yaml:5]() | FID reference statistics file | `/path/to/VIRTUAL_imagenet256_labeled.npz` |
| `vae.hf_model_path` | [train_vtp_l_dit_xl.yaml:58]() | Path to VTP HuggingFace model | `/path/to/pretrained/vtp-l-hf` |
| `ckpt_path` | [train_vtp_l_dit_xl.yaml:1]() | Path to DiT checkpoint for inference | `output/.../checkpoints/0100000.pt` |

### Path Configuration by VTP Variant

```mermaid
graph TD
    USER["User Configuration"]
    
    VTP_S_PATH["VTP-S Paths"]
    VTP_B_PATH["VTP-B Paths"]
    VTP_L_PATH["VTP-L Paths"]
    
    USER --> VTP_S_PATH
    USER --> VTP_B_PATH
    USER --> VTP_L_PATH
    
    VTP_S_PATH --> DS["data.data_path:<br/>latent_stats/vtp_s"]
    VTP_S_PATH --> HS["vae.hf_model_path:<br/>/path/to/vtp-s-hf"]
    
    VTP_B_PATH --> DB["data.data_path:<br/>latent_stats/vtp_b"]
    VTP_B_PATH --> HB["vae.hf_model_path:<br/>/path/to/vtp-b-hf"]
    
    VTP_L_PATH --> DL["data.data_path:<br/>latent_stats/vtp_l"]
    VTP_L_PATH --> HL["vae.hf_model_path:<br/>/path/to/vtp-l-hf"]
```

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml:3-4,58](), [generation/configs/train_vtp_b_dit_xl.yaml:3-4,58](), [generation/configs/train_vtp_l_dit_xl.yaml:3-4,58]()

## Data Section

The `data` section configures dataset loading and latent preprocessing:

| Parameter | Type | Description | Default Values |
|-----------|------|-------------|----------------|
| `raw_image_path` | string | Path to raw ImageNet images | `/path/to/imagenet/train` |
| `data_path` | string | Path to pre-extracted latents or latent statistics | `generation/latent_stats/vtp_{s\|b\|l}` |
| `fid_reference_file` | string | Path to reference statistics for FID computation | `/path/to/VIRTUAL_imagenet256_labeled.npz` |
| `image_size` | int | Input image resolution | `256` |
| `latent_multiplier` | float | Scaling factor for latents | `1.0` |
| `latent_norm` | bool | Whether to normalize latents using statistics | `true` |
| `num_classes` | int | Number of class labels (ImageNet-1K) | `1000` |
| `num_workers` | int | Number of data loader workers | `8` |

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:2-10]()

## Model Section

The `model` section defines the DiT architecture parameters:

| Parameter | Type | Description | Values |
|-----------|------|-------------|--------|
| `in_chans` | int | Input channels (VTP latent dimension) | `64` |
| `model_type` | string | DiT model variant | `LightningDiT-XL/1` or `LightningDiT-B/1` |
| `use_qknorm` | bool | Use QK normalization in attention | `false` |
| `use_rmsnorm` | bool | Use RMSNorm instead of LayerNorm | `true` |
| `use_rope` | bool | Use Rotary Position Embeddings | `true` |
| `use_swiglu` | bool | Use SwiGLU activation | `true` |
| `wo_shift` | bool | Disable timestep shift | `false` |

All configurations use the same architectural features (RMSNorm, RoPE, SwiGLU) but differ in `model_type`:
- DiT-XL/1: Extra-large model for highest quality
- DiT-B/1: Base model for faster training (demo only)

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:11-18](), [generation/configs/train_vtp_l_dit_b_demo.yaml:11-18]()

## Optimizer Section

The `optimizer` section configures the AdamW optimizer:

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `lr` | float | Learning rate | `0.0002` |
| `beta2` | float | Second moment decay rate | `0.95` |

These parameters are consistent across all configurations.

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:19-21]()

## Training Section

The `train` section controls the training loop behavior:

| Parameter | Type | Description | Default Values |
|-----------|------|-------------|----------------|
| `exp_name` | string | Experiment name (determines output subdirectory) | `vtp_{s\|b\|l}_dit_{xl\|b}` |
| `output_dir` | string | Base output directory for checkpoints and logs | `output/generation` |
| `global_batch_size` | int | Total batch size across all GPUs | `1024` |
| `global_seed` | int | Random seed for reproducibility | `0` |
| `max_steps` | int | Maximum training steps | `100000` |
| `ckpt_every` | int | Save checkpoint every N steps | `20000` |
| `log_every` | int | Log metrics every N steps | `100` |
| `ckpt` | string/null | Path to checkpoint for resuming | `null` |
| `resume` | bool | Whether to resume training | `false` |

The `exp_name` varies by configuration to organize outputs by model combination.

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:35-44]()

## Transport Section

The `transport` section configures the flow matching and ODE transport dynamics:

| Parameter | Type | Description | Values |
|-----------|------|-------------|--------|
| `path_type` | string | Interpolation path type | `Linear` |
| `prediction` | string | What the model predicts | `velocity` |
| `loss_weight` | float/null | Custom loss weighting | `null` |
| `sample_eps` | float/null | Sampling epsilon | `null` |
| `train_eps` | float/null | Training epsilon | `null` |
| `use_cosine_loss` | bool | Use cosine loss weighting | `true` |
| `use_lognorm` | bool | Use log-normal timestep sampling | `true` |
| `lognorm_mu` | float | Log-normal mean | `-0.5` (S/B) or `-0.75` (L) |
| `lognorm_sigma` | float | Log-normal std | `1.25` (S/B) or `1.0` (L) |

### Log-Normal Parameter Differences

The log-normal timestep sampling parameters differ between VTP variants:

| Configuration | `lognorm_mu` | `lognorm_sigma` |
|---------------|--------------|-----------------|
| VTP-S + DiT-XL | `-0.5` | `1.25` |
| VTP-B + DiT-XL | `-0.5` | `1.25` |
| VTP-L + DiT-XL | `-0.75` | `1.0` |
| VTP-L + DiT-B | `-0.75` | `1.0` |

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml:45-54](), [generation/configs/train_vtp_l_dit_xl.yaml:45-54]()

## Sample Section

The `sample` section configures inference and sampling behavior:

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `mode` | string | Sampling mode | `ODE` |
| `sampling_method` | string | ODE solver method | `euler` or `dopri5` |
| `num_sampling_steps` | int | Number of solver steps | `250` (XL) or `50` (B) |
| `cfg_scale` | float | Classifier-free guidance scale | `1.0` |
| `cfg_interval_start` | float | Start CFG at this timestep | `0.0` |
| `timestep_shift` | float | Shift timestep schedule | `0.075` (S/B) or `0.0` (L) |
| `rtol` | float | Relative tolerance for ODE solver | `0.001` |
| `atol` | float | Absolute tolerance for ODE solver | `1.0e-06` |
| `per_proc_batch_size` | int | Batch size per GPU for sampling | `4` |
| `fid_num` | int | Number of images to generate for FID | `50000` (XL) or `10000` (B) |
| `likelihood` | bool | Compute log-likelihood | `false` |
| `reverse` | bool | Reverse ODE direction | `false` |

### Sampling Parameter Differences

```mermaid
graph TB
    XL_CONFIGS["DiT-XL Configs<br/>(S/B/L + XL)"]
    B_CONFIGS["DiT-B Config<br/>(L + B demo)"]
    
    XL_CONFIGS --> XL_SOLVER["sampling_method: euler<br/>num_sampling_steps: 250<br/>fid_num: 50000"]
    XL_CONFIGS --> XL_SHIFT_SB["timestep_shift: 0.075<br/>(VTP-S/B)"]
    XL_CONFIGS --> XL_SHIFT_L["timestep_shift: 0.075<br/>(VTP-L)"]
    
    B_CONFIGS --> B_SOLVER["sampling_method: dopri5<br/>num_sampling_steps: 50<br/>fid_num: 10000"]
    B_CONFIGS --> B_SHIFT["timestep_shift: 0.0"]
```

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:22-34](), [generation/configs/train_vtp_l_dit_b_demo.yaml:22-34]()

## VAE Section

The `vae` section configures the VTP tokenizer:

| Parameter | Type | Description | Values |
|-----------|------|-------------|--------|
| `model_name` | string | Tokenizer type identifier | `vtp` |
| `hf_model_path` | string | Path to VTP HuggingFace model | `/path/to/pretrained/vtp-{s\|b\|l}-hf` |
| `downsample_ratio` | int | Spatial downsampling factor | `16` |
| `normalize_type` | string | Normalization strategy | `imagenet` |
| `per_proc_batch_size` | int | Batch size per GPU for encoding | `50` |

The `hf_model_path` must point to the appropriate VTP variant (S, B, or L) matching the configuration's intended VTP model.

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:55-60]()

## Configuration Usage in Training Pipeline

The configuration files are loaded and used by the training script:

```mermaid
graph LR
    CONFIG["train_vtp_*_dit_*.yaml"]
    SCRIPT["train_lightningdit_vtp.py"]
    
    CONFIG --> SCRIPT
    
    SCRIPT --> DATA_MODULE["LightningDiT DataModule"]
    SCRIPT --> MODEL_INIT["DiT Model Init"]
    SCRIPT --> TRAINER["PyTorch Lightning Trainer"]
    SCRIPT --> TOKENIZER["VTP_Tokenizer"]
    
    DATA_MODULE --> D_RAW["data.raw_image_path<br/>data.data_path"]
    DATA_MODULE --> D_CFG["data.num_workers<br/>data.num_classes"]
    
    MODEL_INIT --> M_ARCH["model.model_type<br/>model.in_chans"]
    MODEL_INIT --> M_FEAT["model.use_rope<br/>model.use_swiglu"]
    
    TRAINER --> T_LOOP["train.max_steps<br/>train.log_every"]
    TRAINER --> T_OPT["optimizer.lr<br/>optimizer.beta2"]
    
    TOKENIZER --> V_PATH["vae.hf_model_path"]
    TOKENIZER --> V_CFG["vae.downsample_ratio"]
```

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:1-61]()

## Configuration Usage in Inference Pipeline

During inference, the configuration provides sampling parameters:

```mermaid
graph LR
    CONFIG["Config with ckpt_path set"]
    INFER["inference_lightningdit_vtp.py"]
    
    CONFIG --> INFER
    
    INFER --> LOAD_CKPT["Load DiT checkpoint<br/>from ckpt_path"]
    INFER --> LOAD_VTP["Load VTP tokenizer<br/>from vae.hf_model_path"]
    INFER --> SAMPLER["ODE Sampler"]
    INFER --> DECODER["VTP Decoder"]
    
    SAMPLER --> S_METHOD["sample.sampling_method<br/>sample.num_sampling_steps"]
    SAMPLER --> S_CFG["sample.cfg_scale<br/>sample.timestep_shift"]
    SAMPLER --> S_TOL["sample.rtol<br/>sample.atol"]
    
    DECODER --> DECODE["Decode latents to images"]
    DECODE --> FID_EVAL["FID Evaluation<br/>sample.fid_num images"]
```

**Sources:** [generation/configs/train_vtp_l_dit_xl.yaml:1](), [generation/configs/train_vtp_l_dit_xl.yaml:22-34]()

## Summary of Configuration Differences

| Feature | VTP-S + XL | VTP-B + XL | VTP-L + XL | VTP-L + B (demo) |
|---------|------------|------------|------------|------------------|
| Config File | `train_vtp_s_dit_xl.yaml` | `train_vtp_b_dit_xl.yaml` | `train_vtp_l_dit_xl.yaml` | `train_vtp_l_dit_b_demo.yaml` |
| VTP Model Path | `vtp-s-hf` | `vtp-b-hf` | `vtp-l-hf` | `vtp-l-hf` |
| Latent Path | `latent_stats/vtp_s` | `latent_stats/vtp_b` | `latent_stats/vtp_l` | User-specified |
| DiT Model | `LightningDiT-XL/1` | `LightningDiT-XL/1` | `LightningDiT-XL/1` | `LightningDiT-B/1` |
| Log-Normal μ | `-0.5` | `-0.5` | `-0.75` | `-0.75` |
| Log-Normal σ | `1.25` | `1.25` | `1.0` | `1.0` |
| Timestep Shift | `0.075` | `0.075` | `0.075` | `0.0` |
| Sampling Steps | `250` | `250` | `250` | `50` |
| Sampling Method | `euler` | `euler` | `euler` | `dopri5` |
| FID Samples | `50000` | `50000` | `50000` | `10000` |

**Sources:** [generation/configs/train_vtp_s_dit_xl.yaml](), [generation/configs/train_vtp_b_dit_xl.yaml](), [generation/configs/train_vtp_l_dit_xl.yaml](), [generation/configs/train_vtp_l_dit_b_demo.yaml]()

---

# Page: Evaluation and Benchmarking

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of VTP's evaluation system, which tests the model's three core capabilities: zero-shot classification, linear probing, and image reconstruction. The evaluation framework demonstrates VTP's multi-paradigm learning approach by measuring performance across understanding (CLIP-style and SSL) and reconstruction tasks.

For detailed instructions on running specific evaluations, see:
- [Zero-Shot Evaluation](#6.1) for CLIP-style classification
- [Linear Probing Evaluation](#6.2) for SSL feature quality
- [Reconstruction Evaluation](#6.3) for pixel-level accuracy
- [Evaluation Tools](#6.4) for the underlying tools package

For information about using VTP for inference rather than evaluation, see [VTP Model Usage](#4).

## Overview

VTP's evaluation system is designed to verify the three learning paradigms used during pre-training:

| Evaluation Task | Measured Capability | VTP API Used | Metric | VTP-L Performance |
|----------------|---------------------|--------------|--------|-------------------|
| Zero-Shot Classification | Contrastive learning (CLIP-style) | `get_clip_image_feature`, `get_clip_text_feature` | ImageNet accuracy | 78.2% |
| Linear Probing | Self-supervised learning (SSL) | `get_last_layer_feature`, `get_intermediate_layers_feature` | ImageNet accuracy | 85.7% |
| Reconstruction | Pixel-level reconstruction | `get_reconstruction_latents`, `get_latents_decoded_images` | rFID | 0.36 |

Each evaluation task validates a different aspect of VTP's latent space quality, demonstrating that joint optimization produces a unified representation suitable for both understanding and generation tasks.

Sources: [README.md:136-163]()

## Evaluation System Architecture

The evaluation system consists of three layers: shell scripts for distributed execution, Python evaluation scripts that handle data loading and metrics, and the tools package that provides reusable evaluation utilities.

```mermaid
graph TB
    subgraph "Shell Scripts Layer"
        ZS_SH["test_zero_shot_hf.sh"]
        LP_SH["test_linear_probing_hf.sh"]
        RC_SH["test_reconstruction_hf.sh"]
    end
    
    subgraph "Python Evaluation Scripts"
        ZS_PY["tools/test_zero_shot_hf.py"]
        LP_PY["tools/test_linear_probing_hf.py"]
        RC_PY["tools/test_reconstruction_hf.py"]
    end
    
    subgraph "Tools Package"
        TOOLS_INIT["tools/__init__.py"]
        ZS_TOOLS["zero_shot module"]
        LP_TOOLS["linear_probing module"]
        RC_TOOLS["reconstruction module"]
        
        TOOLS_INIT --> ZS_TOOLS
        TOOLS_INIT --> LP_TOOLS
        TOOLS_INIT --> RC_TOOLS
    end
    
    subgraph "VTP Model APIs"
        MODEL["VTPModel"]
        CLIP_API["get_clip_image_feature<br/>get_clip_text_feature"]
        SSL_API["get_last_layer_feature<br/>get_intermediate_layers_feature"]
        RECON_API["get_reconstruction_latents<br/>get_latents_decoded_images"]
        
        MODEL --> CLIP_API
        MODEL --> SSL_API
        MODEL --> RECON_API
    end
    
    subgraph "Data Sources"
        IMAGENET["ImageNet Dataset"]
        CLASSNAMES["ImageNet Class Names"]
    end
    
    ZS_SH --> ZS_PY
    LP_SH --> LP_PY
    RC_SH --> RC_PY
    
    ZS_PY --> ZS_TOOLS
    LP_PY --> LP_TOOLS
    RC_PY --> RC_TOOLS
    
    ZS_TOOLS --> CLIP_API
    LP_TOOLS --> SSL_API
    RC_TOOLS --> RECON_API
    
    IMAGENET --> ZS_PY
    IMAGENET --> LP_PY
    IMAGENET --> RC_PY
    CLASSNAMES --> ZS_PY
```

Sources: [README.md:178-208](), Diagram 4 from high-level architecture

## Evaluation Tasks

### Zero-Shot Classification

Zero-shot classification evaluates VTP's contrastive learning capability by testing its CLIP-style understanding of images and text. The evaluation computes cosine similarity between image features and text features for ImageNet class names, measuring top-1 accuracy without any fine-tuning.

**Key components:**
- Shell script: `scripts/test_zero_shot_hf.sh`
- Python script: `tools/test_zero_shot_hf.py`
- VTP methods: `get_clip_image_feature()`, `get_clip_text_feature()`

See [Zero-Shot Evaluation](#6.1) for detailed usage.

### Linear Probing

Linear probing evaluates the quality of VTP's self-supervised features by training a linear classifier on frozen features. This tests whether the learned representations contain semantic information useful for downstream classification tasks.

**Key components:**
- Shell script: `scripts/test_linear_probing_hf.sh`
- Python script: `tools/test_linear_probing_hf.py`
- VTP methods: `get_last_layer_feature()`, `get_intermediate_layers_feature()`

See [Linear Probing Evaluation](#6.2) for detailed usage.

### Reconstruction

Reconstruction evaluation measures VTP's ability to encode and decode images with minimal loss of visual information. The metric used is rFID (reconstruction FID), which compares reconstructed images to originals in feature space.

**Key components:**
- Shell script: `scripts/test_reconstruction_hf.sh`
- Python script: `tools/test_reconstruction_hf.py`
- VTP methods: `get_reconstruction_latents()`, `get_latents_decoded_images()`

See [Reconstruction Evaluation](#6.3) for detailed usage.

Sources: [README.md:189-208]()

## Performance Benchmarks

VTP achieves competitive performance across all three evaluation tasks, demonstrating the effectiveness of joint multi-paradigm learning. The following table compares VTP against specialized models:

### Comparison with State-of-the-Art Models

| Model | Zero-shot Acc. | Linear Probing | rFID | Generation FID |
|-------|----------------|----------------|------|----------------|
| **Understanding-focused** | | | | |
| OpenCLIP | 74.0 | - | - | - |
| CLIP | 75.5 | - | - | - |
| SigLIP | **80.5** | - | - | - |
| MAE | - | 85.9 | - | - |
| DINOv2 | - | **86.7** | - | - |
| **Reconstruction-focused** | | | | |
| UniTok | 70.8 | - | 0.41 | - |
| VILA-U | 73.3 | - | 1.80 | - |
| VA-VAE-f16d32 | - | - | 0.28 | 4.29 |
| VA-VAE-f16d64 | - | - | **0.15** | - |
| RAE-f16d768 | - | 84.5 | 0.57 | 4.28 |
| **Multi-paradigm (VTP)** | | | | |
| VTP-S-f16d64 | 66.7 | 77.5 | 0.98 | 5.46 |
| VTP-B-f16d64 | 73.2 | 81.0 | 0.74 | 3.88 |
| VTP-L-f16d64 | 78.2 | 85.7 | 0.36 | **2.81** |

**Key observations:**
- VTP-L achieves 78.2% zero-shot accuracy, approaching specialized CLIP models (75.5%)
- VTP-L achieves 85.7% linear probing accuracy, approaching specialized DINOv2 (86.7%)
- VTP-L achieves 0.36 rFID, balancing reconstruction quality with semantic understanding
- VTP-L achieves the best generation FID (2.81), demonstrating that multi-paradigm learning creates latent spaces more suitable for generation than reconstruction-only approaches

Sources: [README.md:137-163]()

## Evaluation Workflow

The following diagram illustrates the complete workflow for running evaluations, from script invocation to metric computation:

```mermaid
graph LR
    subgraph "User Actions"
        USER_ZS["bash scripts/<br/>test_zero_shot_hf.sh"]
        USER_LP["bash scripts/<br/>test_linear_probing_hf.sh"]
        USER_RC["bash scripts/<br/>test_reconstruction_hf.sh"]
    end
    
    subgraph "Script Processing"
        PARSE["Parse config:<br/>- model_path<br/>- data_path<br/>- num_workers<br/>- batch_size"]
        LAUNCH["Launch torchrun<br/>for distributed eval"]
    end
    
    subgraph "Data Pipeline"
        LOAD["Load ImageNet<br/>validation set"]
        PREP["Image preprocessing:<br/>resize to 256x256<br/>normalize"]
        BATCH["Create batches<br/>with DistributedSampler"]
    end
    
    subgraph "Model Inference"
        LOAD_MODEL["Load VTPModel<br/>from HuggingFace"]
        FORWARD["Forward pass:<br/>extract features<br/>or reconstruct"]
        GATHER["Gather results<br/>across GPUs"]
    end
    
    subgraph "Metric Computation"
        COMPUTE["Compute metrics:<br/>- Accuracy (top-1/top-5)<br/>- rFID<br/>- Linear probe loss"]
        REPORT["Report final<br/>performance"]
    end
    
    USER_ZS --> PARSE
    USER_LP --> PARSE
    USER_RC --> PARSE
    
    PARSE --> LAUNCH
    LAUNCH --> LOAD
    LOAD --> PREP
    PREP --> BATCH
    BATCH --> LOAD_MODEL
    LOAD_MODEL --> FORWARD
    FORWARD --> GATHER
    GATHER --> COMPUTE
    COMPUTE --> REPORT
```

Sources: [README.md:189-208]()

## Script Execution

All evaluation scripts follow a common pattern for distributed execution:

### Basic Usage Pattern

Each evaluation task is invoked through its shell script, which must be modified to set the appropriate paths:

**For zero-shot classification:**
```bash
bash scripts/test_zero_shot_hf.sh
```

**For linear probing:**
```bash
bash scripts/test_linear_probing_hf.sh
```

**For reconstruction:**
```bash
bash scripts/test_reconstruction_hf.sh
```

### Required Path Modifications

Before running any evaluation script, modify the following paths within the shell script:
- `model_path`: Path to VTP model on HuggingFace (e.g., `MiniMaxAI/VTP-Large-f16d64`)
- `data_path`: Path to ImageNet validation set
- `num_workers`: Number of data loading workers (default: 8)
- `batch_size`: Batch size per GPU (default: 256)

### Distributed Execution

The shell scripts use `torchrun` for multi-GPU evaluation, automatically distributing the workload across available GPUs. The scripts handle:
- Distributed data loading with `DistributedSampler`
- Feature gathering across GPUs with `torch.distributed.all_gather`
- Synchronized metric computation on rank 0

Sources: [README.md:189-208]()

## Model API Methods

VTP exposes specific methods for each evaluation task. The following table maps evaluation tasks to their corresponding model methods:

| Evaluation Task | VTPModel Methods | Input | Output |
|----------------|------------------|-------|--------|
| Zero-Shot | `get_clip_image_feature(image, normalize=True)` | `(B, 3, 256, 256)` | `(B, embed_dim)` |
| | `get_clip_text_feature(text, normalize=True)` | `(B, context_length)` | `(B, embed_dim)` |
| Linear Probing | `get_last_layer_feature(image)` | `(B, 3, 256, 256)` | dict with `cls_token`, `patch_tokens` |
| | `get_intermediate_layers_feature(image, n=4)` | `(B, 3, 256, 256)` | list of `(patch_tokens, cls_token)` tuples |
| Reconstruction | `get_reconstruction_latents(image)` | `(B, 3, 256, 256)` | `(B, 64, 16, 16)` |
| | `get_latents_decoded_images(latents)` | `(B, 64, 16, 16)` | `(B, 3, 256, 256)` |

**Common parameters:**
- All methods support automatic mixed precision with `torch.autocast("cuda")`
- Image inputs should be normalized with ImageNet mean/std: `[0.485, 0.456, 0.406]` / `[0.229, 0.224, 0.225]`
- Text inputs require tokenization using `get_tokenizer()` from `vtp.tokenizers`

Sources: [README.md:89-131]()

## Tools Package Structure

The evaluation system relies on a modular tools package that provides reusable components:

```mermaid
graph TB
    subgraph "tools/__init__.py"
        INIT["Package initialization"]
    end
    
    subgraph "Zero-Shot Module"
        ZS_UTILS["Classification utilities"]
        ZS_PROMPT["Prompt templates"]
        ZS_METRIC["Accuracy computation"]
    end
    
    subgraph "Linear Probing Module"
        LP_TRAIN["Linear classifier training"]
        LP_EVAL["Feature extraction"]
        LP_METRIC["Validation accuracy"]
    end
    
    subgraph "Reconstruction Module"
        RC_ENCODE["Batch encoding"]
        RC_DECODE["Batch decoding"]
        RC_FID["rFID computation"]
    end
    
    subgraph "Common Utilities"
        DATA["ImageNet data loading"]
        DIST["Distributed helpers"]
        METRICS["Metric aggregation"]
    end
    
    INIT --> ZS_UTILS
    INIT --> LP_TRAIN
    INIT --> RC_ENCODE
    
    ZS_UTILS --> DATA
    ZS_UTILS --> DIST
    ZS_UTILS --> METRICS
    
    LP_TRAIN --> DATA
    LP_TRAIN --> DIST
    LP_TRAIN --> METRICS
    
    RC_ENCODE --> DATA
    RC_ENCODE --> DIST
    RC_FID --> METRICS
```

The tools package is organized to support:
- **Modularity**: Each evaluation task has dedicated utilities
- **Reusability**: Common functions (data loading, distributed training) are shared
- **Extensibility**: New evaluation tasks can easily integrate with existing infrastructure

For detailed documentation of the tools package API, see [Evaluation Tools](#6.4).

Sources: Diagram 4 from high-level architecture

## Integration with VTP Model

The evaluation system directly interfaces with VTP's three main components:

1. **Vision Encoder (trunk)**: Provides features for linear probing and reconstruction latents
2. **Text Encoder (text_transformer)**: Provides text embeddings for zero-shot classification
3. **Pixel Decoder (pixel_decoder)**: Reconstructs images from latents for reconstruction evaluation

This architecture ensures that each evaluation task tests a specific component while leveraging the shared vision encoder, validating VTP's unified multi-paradigm approach.

Sources: [README.md:76-80](), Diagram 2 from high-level architecture

---

# Page: Zero-Shot Evaluation

# Zero-Shot Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/test_zero_shot_hf.sh](scripts/test_zero_shot_hf.sh)

</details>



## Purpose and Scope

This page documents how to evaluate VTP's zero-shot image classification capabilities on ImageNet. Zero-shot evaluation measures the model's CLIP-style performance by testing its ability to classify images using only text descriptions, without any task-specific fine-tuning. VTP-L achieves 78.2% top-1 accuracy on ImageNet using this approach.

For information about using VTP for zero-shot classification in your own applications, see [Zero-Shot Classification](#4.2). For other evaluation methods, see [Linear Probing Evaluation](#6.2) and [Reconstruction Evaluation](#6.3). For the complete API reference, see [API Reference](#7).

**Sources:** [README.md:189-194]()

## Overview

Zero-shot evaluation tests VTP's contrastive learning capability by measuring how well the model can classify images into ImageNet's 1000 classes using only textual class descriptions. This evaluation:

- Uses the ImageNet validation set (50,000 images)
- Compares image embeddings against text embeddings for all class names
- Requires no training or fine-tuning on ImageNet
- Measures the quality of VTP's joint vision-text embedding space

The evaluation process encodes both images and class names into a shared embedding space, then performs nearest-neighbor classification based on cosine similarity.

```mermaid
graph TB
    subgraph "Input Data"
        IMG["ImageNet Validation Set<br/>50,000 images"]
        LABELS["1000 Class Labels<br/>text descriptions"]
    end
    
    subgraph "VTPModel Methods"
        VTP["VTPModel<br/>from_pretrained()"]
        IMG_ENC["get_clip_image_feature()<br/>normalize=True"]
        TXT_ENC["get_clip_text_feature()<br/>normalize=True"]
    end
    
    subgraph "Evaluation Logic"
        SIMILARITY["Cosine Similarity<br/>image @ text.T"]
        SOFTMAX["Softmax<br/>temperature=100.0"]
        PRED["Predicted Class"]
    end
    
    subgraph "Output"
        ACC["Top-1 Accuracy<br/>VTP-L: 78.2%"]
    end
    
    IMG --> IMG_ENC
    LABELS --> TXT_ENC
    VTP --> IMG_ENC
    VTP --> TXT_ENC
    IMG_ENC --> SIMILARITY
    TXT_ENC --> SIMILARITY
    SIMILARITY --> SOFTMAX
    SOFTMAX --> PRED
    PRED --> ACC
```

**Sources:** [README.md:104-112](), [README.md:145-149]()

## Evaluation Pipeline

The zero-shot evaluation system consists of three main components that work together to measure CLIP-style classification performance.

```mermaid
graph LR
    subgraph "Shell Script Layer"
        SCRIPT["test_zero_shot_hf.sh<br/>Environment variables<br/>Distributed execution"]
    end
    
    subgraph "Tool Layer"
        TOOL["tools/test_zero_shot_hf.py<br/>Main evaluation script"]
        UTIL["tools/__init__.py<br/>zero_shot utilities"]
    end
    
    subgraph "Model Layer"
        MODEL["VTPModel<br/>from_pretrained()"]
        TRUNK["model.trunk<br/>Vision Encoder"]
        TEXT_XFRM["model.text_transformer<br/>Text Encoder"]
    end
    
    subgraph "API Methods"
        IMG_FEAT["get_clip_image_feature()"]
        TXT_FEAT["get_clip_text_feature()"]
    end
    
    SCRIPT --> TOOL
    TOOL --> UTIL
    TOOL --> MODEL
    MODEL --> IMG_FEAT
    MODEL --> TXT_FEAT
    IMG_FEAT --> TRUNK
    TXT_FEAT --> TEXT_XFRM
```

**Sources:** [scripts/test_zero_shot_hf.sh](), [README.md:189-194]()

## Running the Evaluation

### Configuration

The evaluation is configured through environment variables in the shell script. Edit [scripts/test_zero_shot_hf.sh]() to set:

| Variable | Description | Example Value |
|----------|-------------|---------------|
| `MODEL_PATH` | Path to pre-trained VTP model (local or HuggingFace) | `/path/to/vtp-l-hf` or `MiniMaxAI/VTP-Large-f16d64` |
| `DATA_PATH` | Path to ImageNet validation directory | `/path/to/imagenet/val` |
| `BATCH_SIZE` | Batch size for inference | `50` |
| `PRECISION` | Inference precision (fp32, fp16, bf16) | `bf16` |
| `DEVICE` | CUDA device to use | `cuda:0` |

**Sources:** [scripts/test_zero_shot_hf.sh:3-7]()

### Execution

After configuring the paths, run the evaluation:

```bash
bash scripts/test_zero_shot_hf.sh
```

The script executes [tools/test_zero_shot_hf.py]() with the configured parameters:

```bash
python tools/test_zero_shot_hf.py \
    --model_path $MODEL_PATH \
    --data_path $DATA_PATH \
    --batch_size $BATCH_SIZE \
    --precision $PRECISION \
    --device $DEVICE
```

**Sources:** [scripts/test_zero_shot_hf.sh:9-14](), [README.md:191-194]()

### Data Requirements

The evaluation expects the ImageNet validation set organized in the standard format:

```
imagenet/val/
├── n01440764/
│   ├── ILSVRC2012_val_00000293.JPEG
│   └── ...
├── n01443537/
│   ├── ILSVRC2012_val_00000236.JPEG
│   └── ...
└── ...
```

Each subdirectory corresponds to one of the 1000 ImageNet classes, identified by its WordNet synset ID.

**Sources:** [scripts/test_zero_shot_hf.sh:4]()

## Evaluation Process

The zero-shot evaluation follows a standard contrastive learning evaluation protocol:

```mermaid
sequenceDiagram
    participant Script as test_zero_shot_hf.py
    participant Model as VTPModel
    participant VisionEnc as Vision Encoder
    participant TextEnc as Text Encoder
    
    Note over Script: Load VTPModel
    Script->>Model: from_pretrained(MODEL_PATH)
    
    Note over Script: Initialize text embeddings
    Script->>Model: get_clip_text_feature(class_names)
    Model->>TextEnc: encode text
    TextEnc-->>Model: text_features [1000, D]
    Model-->>Script: normalized text_features
    
    Note over Script: Process images in batches
    loop For each batch
        Script->>Model: get_clip_image_feature(images)
        Model->>VisionEnc: encode images
        VisionEnc-->>Model: image_features [B, D]
        Model-->>Script: normalized image_features
        
        Note over Script: Compute similarity
        Script->>Script: logits = 100 * image @ text.T
        Script->>Script: predictions = logits.argmax(dim=1)
        Script->>Script: update accuracy metrics
    end
    
    Note over Script: Report final accuracy
```

### Step-by-Step Workflow

1. **Model Loading**: Load VTP model from HuggingFace or local path using `VTPModel.from_pretrained()`
2. **Text Encoding**: Encode all 1000 ImageNet class names into text embeddings using `get_clip_text_feature()` with normalization
3. **Image Processing**: For each batch of images:
   - Preprocess images (resize to 256×256, normalize with ImageNet statistics)
   - Encode images using `get_clip_image_feature()` with normalization
4. **Similarity Computation**: Calculate cosine similarity between image and text embeddings by matrix multiplication
5. **Prediction**: Apply temperature scaling (×100) and argmax to get predicted class
6. **Accuracy Calculation**: Compare predictions against ground truth labels

**Sources:** [README.md:104-112]()

## Understanding the Results

### Expected Performance

The following table shows zero-shot ImageNet top-1 accuracy for VTP variants compared to other models:

| Model | Zero-Shot Accuracy | Notes |
|-------|-------------------|-------|
| OpenCLIP | 74.0% | Pure contrastive learning baseline |
| CLIP | 75.5% | OpenAI's original CLIP model |
| **SigLIP** | **80.5%** | State-of-the-art contrastive learning |
| UniTok | 70.8% | Visual tokenizer with understanding |
| VILA-U | 73.3% | Unified visual tokenizer |
| VTP-S-f16d64 | 66.7% | Smallest VTP variant |
| VTP-B-f16d64 | 73.2% | Base VTP variant |
| **VTP-L-f16d64** | **78.2%** | Large VTP variant |

**Key Observations:**
- VTP-L achieves 78.2% accuracy, approaching pure CLIP models despite also optimizing for reconstruction and SSL
- The accuracy scales with model size (S → B → L), demonstrating effective parameter scaling
- VTP outperforms other unified visual tokenizers (UniTok, VILA-U) that attempt to balance understanding and reconstruction

**Sources:** [README.md:137-163]()

### Output Format

The evaluation script outputs:
- Progress indicators for batch processing
- Per-batch accuracy metrics
- Final top-1 accuracy averaged across all 50,000 validation images

The results demonstrate VTP's strong contrastive learning capability, which contributes to its effectiveness as a visual tokenizer for generation tasks.

**Sources:** [README.md:189-194]()

## Technical Implementation Details

### Text Tokenization

VTP uses a CLIP-compatible text tokenizer for processing class names. The tokenizer must match the text context length configured in the model:

```python
from vtp.tokenizers import get_tokenizer

tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)
text_tokens = tokenizer(class_names)
```

**Sources:** [README.md:106]()

### Image Preprocessing

Images are preprocessed using standard ImageNet normalization:

```python
from torchvision import transforms

preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                       std=[0.229, 0.224, 0.225])
])
```

**Sources:** [README.md:82-86]()

### Feature Normalization

Both image and text features are L2-normalized before computing similarity:

```python
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text, normalize=True)
    # Normalized features: ||features||_2 = 1
```

The `normalize=True` parameter ensures features lie on the unit hypersphere, making cosine similarity equivalent to dot product.

**Sources:** [README.md:109-110]()

### Temperature Scaling

The similarity scores are scaled by a temperature parameter (100.0) before softmax:

```python
text_probs = (100.0 * image_features @ text_features.T).softmax(dim=-1)
```

This temperature scaling sharpens the probability distribution, making the model more confident in its predictions.

**Sources:** [README.md:111]()

## Relationship to Other Evaluations

Zero-shot evaluation is one of three evaluation modes that test VTP's multi-paradigm learning:

```mermaid
graph TB
    subgraph "VTP Model Capabilities"
        VTP["VTPModel<br/>Joint Optimization"]
        CONTRA["Contrastive Learning<br/>Image-Text Alignment"]
        SSL["Self-Supervised Learning<br/>Feature Extraction"]
        RECON["Reconstruction Learning<br/>Pixel Accuracy"]
        
        VTP --> CONTRA
        VTP --> SSL
        VTP --> RECON
    end
    
    subgraph "Evaluation Methods"
        ZERO["Zero-Shot Evaluation<br/>test_zero_shot_hf.py"]
        LINEAR["Linear Probing Evaluation<br/>test_linear_probing_hf.py"]
        RECON_TEST["Reconstruction Evaluation<br/>test_reconstruction_hf.py"]
    end
    
    subgraph "Results"
        ZERO_RES["78.2% ImageNet<br/>Zero-Shot Accuracy"]
        LINEAR_RES["85.7% ImageNet<br/>Linear Probe Accuracy"]
        RECON_RES["0.36 rFID<br/>Reconstruction Quality"]
    end
    
    CONTRA --> ZERO
    SSL --> LINEAR
    RECON --> RECON_TEST
    
    ZERO --> ZERO_RES
    LINEAR --> LINEAR_RES
    RECON_TEST --> RECON_RES
```

- **Zero-Shot Evaluation** (this page): Tests contrastive learning via CLIP-style classification
- **Linear Probing** ([page 6.2](#6.2)): Tests self-supervised features via linear classifier training
- **Reconstruction** ([page 6.3](#6.3)): Tests reconstruction quality via rFID metric

Each evaluation measures a different aspect of VTP's learned representations, validating the effectiveness of the three-paradigm joint optimization approach.

**Sources:** [README.md:137-163](), [README.md:189-208]()

---

# Page: Linear Probing Evaluation

# Linear Probing Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/test_linear_probing_hf.sh](scripts/test_linear_probing_hf.sh)

</details>



## Purpose and Scope

This page documents the linear probing evaluation workflow for measuring the quality of VTP's self-supervised learning (SSL) representations. Linear probing trains a simple linear classifier on top of frozen VTP features to assess how well the visual encoder has learned semantic representations.

For information about extracting features for downstream tasks, see [Feature Extraction](#4.3). For other evaluation methods, see [Zero-Shot Evaluation](#6.1) (CLIP-style classification) and [Reconstruction Evaluation](#6.3) (pixel-level quality). For the underlying evaluation utilities, see [Evaluation Tools](#6.4).

**Sources:** [README.md:196-201]()

## Overview

Linear probing evaluation follows a standard SSL benchmarking protocol:

1. **Freeze** the VTP vision encoder (trunk)
2. **Extract** features from ImageNet training images
3. **Train** a linear classifier on these features
4. **Evaluate** classification accuracy on ImageNet validation set

This measures whether VTP's latent space contains discriminative semantic information, independent of its CLIP or reconstruction capabilities. VTP-L achieves **85.7% accuracy**, demonstrating competitive SSL representation quality.

**Sources:** [README.md:144-163](), [README.md:115-131]()

## Linear Probing Workflow

The following diagram shows the complete evaluation pipeline:

```mermaid
graph TB
    subgraph "Input Data"
        TRAIN["ImageNet Train Split<br/>(1.28M images)"]
        VAL["ImageNet Val Split<br/>(50K images)"]
    end
    
    subgraph "VTP Model Loading"
        CKPT["Pre-trained Checkpoint<br/>VTP-S/B/L-f16d64<br/>HuggingFace"]
        MODEL["VTPModel.from_pretrained()"]
        TRUNK["model.trunk<br/>(Vision Encoder)<br/>Frozen"]
        
        CKPT --> MODEL
        MODEL --> TRUNK
    end
    
    subgraph "Feature Extraction"
        PREP["Image Preprocessing<br/>Resize(256, 256)<br/>Normalize"]
        FEAT["get_last_layer_feature()<br/>or get_intermediate_layers_feature()"]
        CLS["cls_token extraction<br/>(B, 1024) for VTP-L"]
        
        TRAIN --> PREP
        VAL --> PREP
        PREP --> FEAT
        TRUNK --> FEAT
        FEAT --> CLS
    end
    
    subgraph "Linear Classifier Training"
        LINEAR["nn.Linear(1024, 1000)<br/>Trainable"]
        OPT["Optimizer<br/>SGD/AdamW"]
        LOSS["CrossEntropyLoss"]
        
        CLS --> LINEAR
        LINEAR --> LOSS
        LOSS --> OPT
        OPT --> LINEAR
    end
    
    subgraph "Evaluation"
        ACC["Top-1 Accuracy<br/>on Val Set"]
        RESULTS["Results JSON<br/>output_dir/results.json"]
        
        LINEAR --> ACC
        ACC --> RESULTS
    end
    
    style TRUNK fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LINEAR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ACC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Components:**
- **Frozen encoder**: The VTP trunk parameters are never updated during linear probing
- **cls_token**: Global image representation from the encoder's class token
- **Linear layer**: Single fully-connected layer mapping features to 1000 ImageNet classes
- **Training**: Typically 10 epochs with standard classification loss

**Sources:** [README.md:115-131](), [README.md:196-201](), [scripts/test_linear_probing_hf.sh:1-21]()

## Feature Extraction API

VTP provides two methods for extracting SSL features used in linear probing:

### Last Layer Features

```python
features = model.get_last_layer_feature(image)
cls_token = features['cls_token']        # (B, 1024) for VTP-L
patch_tokens = features['patch_tokens']  # (B, 256, 1024) for 256x256 images
```

The `cls_token` is typically used for linear probing as it provides a global image representation.

### Intermediate Layer Features

```python
intermediate = model.get_intermediate_layers_feature(
    image, n=4, return_class_token=True
)
# Returns list of 4 tuples: [(patch_tokens, cls_token), ...]
# Each cls_token has shape (B, 1024) for VTP-L
```

This allows probing representations at different depths of the vision encoder. Linear probing often uses features from the last few layers concatenated together.

**Sources:** [README.md:117-131]()

## Running the Evaluation Script

The evaluation is executed via a shell script wrapper that handles distributed training:

```bash
bash scripts/test_linear_probing_hf.sh
```

### Script Configuration

The script [scripts/test_linear_probing_hf.sh:1-21]() defines the following configuration:

| Environment Variable | Purpose | Example Value |
|---------------------|---------|---------------|
| `MODEL_PATH` | Path to VTP checkpoint | `/path/to/vtp-l-hf` |
| `DATA_PATH` | ImageNet directory | `/path/to/imagenet/val` |
| `OUTPUT_DIR` | Results output directory | `output/linear_probing_results` |
| `BATCH_SIZE` | Batch size per GPU | `128` |
| `EPOCHS` | Training epochs | `10` |
| `PRECISION` | Training precision | `bf16` |
| `NUM_GPUS` | Number of GPUs | Auto-detected |

### Distributed Execution

The script uses PyTorch's `torchrun` for multi-GPU training:

```bash
torchrun --nproc_per_node=$NUM_GPUS \
    tools/test_linear_probing_hf.py \
    --model_path $MODEL_PATH \
    --imagenet_root $IMAGENET_ROOT \
    --output_dir $OUTPUT_DIR \
    --batch_size $BATCH_SIZE \
    --epochs $EPOCHS \
    --precision $PRECISION \
    --use_ddp
```

**Sources:** [scripts/test_linear_probing_hf.sh:1-21]()

## Code Entity Mapping

The following diagram maps the evaluation workflow to specific code entities:

```mermaid
graph LR
    subgraph "Shell Script Layer"
        SCRIPT["test_linear_probing_hf.sh"]
    end
    
    subgraph "Python Script Layer"
        PY["tools/test_linear_probing_hf.py"]
    end
    
    subgraph "VTP Model API"
        VTP["VTPModel"]
        CONFIG["VTPConfig"]
        FROM_PT["from_pretrained()"]
        GET_FEAT["get_last_layer_feature()"]
        GET_INTER["get_intermediate_layers_feature()"]
        
        VTP --> FROM_PT
        VTP --> GET_FEAT
        VTP --> GET_INTER
        CONFIG --> VTP
    end
    
    subgraph "Model Components"
        TRUNK["model.trunk<br/>(Vision Encoder)"]
        CLS["cls_token output"]
        PATCH["patch_tokens output"]
        
        GET_FEAT --> CLS
        GET_FEAT --> PATCH
        TRUNK --> GET_FEAT
        TRUNK --> GET_INTER
    end
    
    subgraph "Tools Package"
        TOOLS_INIT["tools/__init__.py"]
        LP_MODULE["linear_probing module"]
        
        TOOLS_INIT --> LP_MODULE
    end
    
    SCRIPT --> PY
    PY --> VTP
    PY --> TOOLS_INIT
    
    style VTP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TRUNK fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PY fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [scripts/test_linear_probing_hf.sh:1-21](), [README.md:117-131]()

## Expected Results

The linear probing accuracy varies by VTP model size:

| Model | Parameters (Encoder) | Linear Probing Accuracy | Training Time (10 epochs) |
|-------|---------------------|------------------------|---------------------------|
| VTP-S | ~150M | 77.5% | ~2 hours (8 GPUs) |
| VTP-B | ~200M | 81.0% | ~3 hours (8 GPUs) |
| VTP-L | ~300M | **85.7%** | ~4 hours (8 GPUs) |

### Comparison with State-of-the-Art

| Method | Linear Probing Accuracy | Notes |
|--------|------------------------|-------|
| MAE | 85.9% | Masked autoencoder baseline |
| **DINOv2** | **86.7%** | Best SSL method |
| RAE | 84.5% | Reconstruction-based autoencoder |
| VTP-L (ours) | 85.7% | Multi-objective learning |

VTP achieves competitive SSL performance while also providing strong zero-shot (78.2%) and reconstruction (0.36 rFID) capabilities from the same model.

**Sources:** [README.md:144-163]()

## Feature Dimensionality

The feature dimensions depend on the VTP model variant:

```mermaid
graph TB
    subgraph "VTP-S"
        S_INPUT["Input: 256x256x3"]
        S_PATCH["Patch Tokens: 256x768"]
        S_CLS["CLS Token: 768"]
        S_LINEAR["Linear: 768 -> 1000"]
        
        S_INPUT --> S_PATCH
        S_PATCH --> S_CLS
        S_CLS --> S_LINEAR
    end
    
    subgraph "VTP-B"
        B_INPUT["Input: 256x256x3"]
        B_PATCH["Patch Tokens: 256x896"]
        B_CLS["CLS Token: 896"]
        B_LINEAR["Linear: 896 -> 1000"]
        
        B_INPUT --> B_PATCH
        B_PATCH --> B_CLS
        B_CLS --> B_LINEAR
    end
    
    subgraph "VTP-L"
        L_INPUT["Input: 256x256x3"]
        L_PATCH["Patch Tokens: 256x1024"]
        L_CLS["CLS Token: 1024"]
        L_LINEAR["Linear: 1024 -> 1000"]
        
        L_INPUT --> L_PATCH
        L_PATCH --> L_CLS
        L_CLS --> L_LINEAR
    end
    
    style S_LINEAR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B_LINEAR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style L_LINEAR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The `cls_token` from `get_last_layer_feature()` has dimensionality matching the encoder's hidden dimension. The patch tokens have spatial structure (16x16 = 256 patches for 256x256 images).

**Sources:** [README.md:117-131]()

## Training Hyperparameters

Typical linear probing configuration:

| Parameter | Default Value | Notes |
|-----------|--------------|-------|
| **Optimizer** | SGD or AdamW | SGD common for linear probing |
| **Learning Rate** | 0.001 - 0.01 | Tuned per model |
| **Weight Decay** | 0.0 | Typically no regularization |
| **Batch Size** | 128 per GPU | 1024 total for 8 GPUs |
| **Epochs** | 10 | Standard SSL benchmark |
| **Precision** | bf16 | Mixed precision training |
| **Scheduler** | Cosine or Step | Optional LR decay |
| **Augmentation** | Minimal | Only resize/crop/normalize |

The frozen encoder means training is fast and memory-efficient compared to full fine-tuning.

**Sources:** [scripts/test_linear_probing_hf.sh:1-21]()

## Output Format

The evaluation script produces:

1. **Console Output**: Real-time accuracy during training
2. **Checkpoints**: `output_dir/checkpoint_best.pth` (best validation accuracy)
3. **Results JSON**: `output_dir/results.json` with final metrics
4. **Logs**: Training loss and accuracy curves

Example results structure:
```json
{
    "model": "VTP-L-f16d64",
    "top1_accuracy": 85.7,
    "top5_accuracy": 97.8,
    "epochs": 10,
    "batch_size": 128,
    "num_gpus": 8
}
```

**Sources:** [scripts/test_linear_probing_hf.sh:1-21]()

## Relationship to Other Evaluation Methods

```mermaid
graph TB
    subgraph "VTP Model Components"
        TRUNK["Vision Encoder<br/>(trunk)"]
        TEXT["Text Encoder<br/>(text_transformer)"]
        DECODER["Pixel Decoder<br/>(pixel_decoder)"]
    end
    
    subgraph "Evaluation Methods"
        ZERO["Zero-Shot Classification<br/>test_zero_shot_hf.py"]
        LINEAR["Linear Probing<br/>test_linear_probing_hf.py"]
        RECON["Reconstruction<br/>test_reconstruction_hf.py"]
    end
    
    subgraph "API Methods Used"
        CLIP_IMG["get_clip_image_feature()"]
        CLIP_TXT["get_clip_text_feature()"]
        LAST_FEAT["get_last_layer_feature()"]
        INTER_FEAT["get_intermediate_layers_feature()"]
        RECON_LAT["get_reconstruction_latents()"]
        DECODE["get_latents_decoded_images()"]
    end
    
    subgraph "Measured Capabilities"
        CAP_ZERO["Semantic Alignment<br/>78.2% accuracy"]
        CAP_LINEAR["Discriminative Features<br/>85.7% accuracy"]
        CAP_RECON["Pixel Accuracy<br/>0.36 rFID"]
    end
    
    TRUNK --> CLIP_IMG
    TEXT --> CLIP_TXT
    TRUNK --> LAST_FEAT
    TRUNK --> INTER_FEAT
    TRUNK --> RECON_LAT
    DECODER --> DECODE
    
    CLIP_IMG --> ZERO
    CLIP_TXT --> ZERO
    LAST_FEAT --> LINEAR
    INTER_FEAT --> LINEAR
    RECON_LAT --> RECON
    DECODE --> RECON
    
    ZERO --> CAP_ZERO
    LINEAR --> CAP_LINEAR
    RECON --> CAP_RECON
    
    style LINEAR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LAST_FEAT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CAP_LINEAR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Differences:**
- **Zero-Shot**: Tests CLIP-style image-text alignment using contrastive learning features
- **Linear Probing**: Tests SSL representation quality using frozen encoder features (this page)
- **Reconstruction**: Tests pixel-level accuracy using encoder + decoder

All three evaluations use the same VTP checkpoint but probe different aspects of the learned representations.

**Sources:** [README.md:89-131](), [README.md:189-208]()

## Technical Implementation Notes

### Feature Normalization

The features extracted by `get_last_layer_feature()` are **not normalized** by default. Linear probing typically works with unnormalized features, unlike zero-shot classification which uses normalized CLIP features.

### Multi-Layer Probing

Advanced linear probing may concatenate features from multiple layers:

```python
# Extract last 4 layers
intermediate = model.get_intermediate_layers_feature(image, n=4, return_class_token=True)
# Concatenate cls_tokens: (B, 4*1024) for VTP-L
cls_concat = torch.cat([layer[1] for layer in intermediate], dim=-1)
# Train linear classifier on concatenated features
```

This can improve accuracy at the cost of larger linear classifier dimensions.

### Data Augmentation

Linear probing uses minimal augmentation compared to full fine-tuning:
- **Training**: Random crop + horizontal flip
- **Validation**: Center crop only
- **Normalization**: ImageNet mean/std

Strong augmentation (e.g., AutoAugment) is typically not used as it can mask the quality of the frozen features.

**Sources:** [README.md:117-131]()

## Debugging and Common Issues

| Issue | Likely Cause | Solution |
|-------|-------------|----------|
| OOM Error | Batch size too large | Reduce `BATCH_SIZE` in script |
| Low accuracy (<70%) | Wrong model path | Verify VTP checkpoint loaded correctly |
| Slow training | CPU mode | Ensure CUDA available, check `--precision` |
| NaN loss | Learning rate too high | Reduce learning rate |
| Features shape mismatch | Model variant mismatch | Check VTP-S/B/L feature dimensions |

### Verifying Feature Extraction

Test feature extraction before running full evaluation:

```python
import torch
from vtp.models.vtp_hf import VTPModel

model = VTPModel.from_pretrained("/path/to/vtp-l-hf")
model.eval()

# Dummy input
x = torch.randn(1, 3, 256, 256)

# Check feature dimensions
with torch.no_grad():
    features = model.get_last_layer_feature(x)
    print(f"CLS token shape: {features['cls_token'].shape}")  # Should be (1, 1024)
    print(f"Patch tokens shape: {features['patch_tokens'].shape}")  # Should be (1, 256, 1024)
```

**Sources:** [README.md:117-131](), [scripts/test_linear_probing_hf.sh:1-21]()

---

# Page: Reconstruction Evaluation

# Reconstruction Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/test_reconstruction_hf.sh](scripts/test_reconstruction_hf.sh)

</details>



## Purpose and Scope

This page documents the reconstruction evaluation pipeline for VTP models. Reconstruction evaluation measures VTP's ability to accurately encode images into latent representations and decode them back to pixel space using the rFID (reconstruction FID) metric on ImageNet validation set.

For information about VTP's other evaluation capabilities, see [Zero-Shot Evaluation](#6.1) and [Linear Probing Evaluation](#6.2). For the underlying model API used in reconstruction, see [Auto-encoder Mode](#4.1). For shared evaluation utilities, see [Evaluation Tools](#6.4).

## Overview

Reconstruction evaluation validates the third learning paradigm in VTP's three-way training approach. It measures how well VTP preserves visual information through the encode-decode cycle. Unlike traditional auto-encoders that focus solely on pixel-level reconstruction, VTP balances reconstruction quality with semantic understanding, making the learned latent space suitable for generative modeling.

The evaluation computes rFID (reconstruction FID) by comparing original ImageNet images with their reconstructed counterparts. Lower rFID scores indicate better reconstruction quality.

**Sources:** [README.md:1-177]()

## Reconstruction Architecture

The reconstruction evaluation utilizes VTP's auto-encoder architecture consisting of the vision encoder trunk and pixel decoder.

```mermaid
graph TB
    subgraph Input["Input Processing"]
        IMG["Input Image<br/>256x256x3"]
        NORM["Normalization<br/>ImageNet stats"]
        IMG --> NORM
    end
    
    subgraph VTPModel["VTPModel Components"]
        TRUNK["model.trunk<br/>(Vision Encoder)"]
        DECODER["model.pixel_decoder<br/>(Pixel Decoder)"]
    end
    
    subgraph Encoding["Encoding Phase"]
        ENC_API["get_reconstruction_latents()"]
        LATENT["Latent Tensor<br/>f16d64 format<br/>16x16x64"]
        
        NORM --> ENC_API
        ENC_API --> TRUNK
        TRUNK --> LATENT
    end
    
    subgraph Decoding["Decoding Phase"]
        DEC_API["get_latents_decoded_images()"]
        RECON["Reconstructed Image<br/>256x256x3"]
        
        LATENT --> DEC_API
        DEC_API --> DECODER
        DECODER --> RECON
    end
    
    subgraph Evaluation["Metric Computation"]
        ORIG["Original Images"]
        REC["Reconstructed Images"]
        FID["rFID Calculator"]
        SCORE["rFID Score"]
        
        IMG --> ORIG
        RECON --> REC
        ORIG --> FID
        REC --> FID
        FID --> SCORE
    end
```

The diagram shows the end-to-end reconstruction pipeline. The vision encoder compresses 256×256 images into 16×16×64 latents (16× spatial compression), and the pixel decoder reconstructs the original resolution.

**Sources:** [README.md:89-100](), [README.md:136-163]()

## Running the Evaluation

### Shell Script Execution

The standard way to run reconstruction evaluation is through the provided shell script:

[scripts/test_reconstruction_hf.sh:1-18]()

```bash
bash scripts/test_reconstruction_hf.sh
```

### Configuration Parameters

The shell script defines several environment variables that must be configured:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `MODEL_PATH` | Path to pre-trained VTP model (local or HuggingFace) | `/path/to/vtp-l-hf` |
| `DATA_PATH` | Path to ImageNet validation set | `/path/to/imagenet/val` |
| `OUTPUT_PATH` | Directory for saving reconstructed images | `output/reconstruction/vtp-l-hf` |
| `BATCH_SIZE` | Batch size per GPU | `50` |
| `PRECISION` | Computation precision | `bf16` or `fp32` |
| `NUM_GPUS` | Number of GPUs to use | Auto-detected via `nvidia-smi` |

### Distributed Execution

The script uses `torchrun` for distributed evaluation across multiple GPUs:

```bash
torchrun --nproc_per_node=$NUM_GPUS \
    tools/test_reconstruction_hf.py \
    --model_path $MODEL_PATH \
    --data_path $DATA_PATH \
    --output_path $OUTPUT_PATH \
    --batch_size $BATCH_SIZE \
    --precision $PRECISION \
    --use_ddp
```

The `--use_ddp` flag enables DistributedDataParallel for efficient multi-GPU processing.

**Sources:** [scripts/test_reconstruction_hf.sh:1-18](), [README.md:203-208]()

## Evaluation Pipeline Flow

```mermaid
graph TD
    subgraph Initialization["1. Initialization"]
        LOAD_MODEL["Load VTPModel<br/>VTPModel.from_pretrained()"]
        LOAD_DATA["Load ImageNet Val<br/>ImageFolder dataset"]
        SETUP_DDP["Setup DDP<br/>if --use_ddp"]
        
        LOAD_MODEL --> SETUP_DDP
        LOAD_DATA --> SETUP_DDP
    end
    
    subgraph DataLoading["2. Data Loading"]
        DATALOADER["DataLoader<br/>DistributedSampler"]
        PREPROCESS["Preprocessing<br/>Resize 256x256<br/>Normalize"]
        BATCH["Batch of Images<br/>(B, 3, 256, 256)"]
        
        SETUP_DDP --> DATALOADER
        DATALOADER --> PREPROCESS
        PREPROCESS --> BATCH
    end
    
    subgraph Reconstruction["3. Reconstruction Loop"]
        ENCODE["model.get_reconstruction_latents()<br/>Image → Latent"]
        DECODE["model.get_latents_decoded_images()<br/>Latent → Image"]
        DENORM["Denormalize<br/>Reverse ImageNet stats"]
        SAVE["Save Images<br/>to OUTPUT_PATH"]
        
        BATCH --> ENCODE
        ENCODE --> DECODE
        DECODE --> DENORM
        DENORM --> SAVE
    end
    
    subgraph Metrics["4. Metric Computation"]
        COLLECT["Collect All Images<br/>across GPUs"]
        COMPUTE_FID["Compute rFID<br/>Original vs Reconstructed"]
        REPORT["Report Results"]
        
        SAVE --> COLLECT
        COLLECT --> COMPUTE_FID
        COMPUTE_FID --> REPORT
    end
    
    Initialization --> DataLoading
    DataLoading --> Reconstruction
    Reconstruction --> Metrics
```

The evaluation process proceeds in four stages: initialization loads the model and dataset, data loading prepares batches with proper preprocessing, reconstruction performs the encode-decode cycle for all validation images, and metrics computation calculates the final rFID score.

**Sources:** [README.md:203-208](), [scripts/test_reconstruction_hf.sh:10-17]()

## Model API Usage

The reconstruction evaluation relies on two key methods from `VTPModel`:

### Encoding to Latents

```python
latents = model.get_reconstruction_latents(image)
```

- **Input:** Preprocessed image tensor `(B, 3, 256, 256)`
- **Output:** Latent tensor `(B, 64, 16, 16)` in f16d64 format
- **Processing:** Passes through `model.trunk` (vision encoder)
- **Precision:** Uses autocast for bf16/fp16 computation

### Decoding to Images

```python
recon = model.get_latents_decoded_images(latents)
```

- **Input:** Latent tensor `(B, 64, 16, 16)`
- **Output:** Reconstructed image tensor `(B, 3, 256, 256)`
- **Processing:** Passes through `model.pixel_decoder`
- **Format:** Output is normalized (requires denormalization for visualization)

### Example Code Flow

[README.md:96-100]()

```python
with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)  # encode
    recon = model.get_latents_decoded_images(latents)  # decode
```

**Sources:** [README.md:89-100]()

## Preprocessing and Postprocessing

### Input Preprocessing

Images undergo standard ImageNet preprocessing before encoding:

```python
transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                        std=[0.229, 0.224, 0.225])
])
```

### Output Denormalization

Reconstructed images must be denormalized before saving or visualization:

```python
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)
```

This reverses the ImageNet normalization to restore pixel values to [0, 1] range.

**Sources:** [README.md:82-99]()

## Metrics and Benchmarks

### rFID Score

The primary metric is **rFID** (reconstruction FID), which measures the distribution distance between original and reconstructed images using Inception features. Lower scores indicate better reconstruction quality.

### VTP Model Performance

The following table shows reconstruction performance across VTP model sizes:

| Model | Parameters (Encoder/Decoder) | rFID Score |
|-------|------------------------------|------------|
| VTP-S-f16d64 | ~300M / ~50M | 0.98 |
| VTP-B-f16d64 | ~300M / ~50M | 0.74 |
| VTP-L-f16d64 | ~300M / ~50M | 0.36 |

VTP-L achieves the best reconstruction quality at 0.36 rFID, competitive with specialized auto-encoders while maintaining strong understanding capabilities.

### Comparison with Other Methods

| Method | rFID Score | Primary Focus |
|--------|------------|---------------|
| VA-VAE-f16d64 | **0.15** | Reconstruction only |
| **VTP-L-f16d64** | **0.36** | Balanced (3 paradigms) |
| UniTok | 0.41 | Unified tokenization |
| RAE-f16d768 | 0.57 | Representation + reconstruction |
| VTP-B-f16d64 | 0.74 | Balanced (3 paradigms) |
| VTP-S-f16d64 | 0.98 | Balanced (3 paradigms) |
| VILA-U | 1.80 | Universal representation |

VTP's reconstruction quality is competitive despite jointly optimizing for understanding and generation, demonstrating the effectiveness of multi-objective pre-training.

**Sources:** [README.md:136-163]()

## Technical Implementation Details

### Compression Ratio

VTP uses f16d64 format:
- **f16:** 16× spatial compression (256×256 → 16×16)
- **d64:** 64 latent dimensions per spatial location
- **Total compression:** From 256×256×3 = 196,608 values to 16×16×64 = 16,384 values

### Precision Settings

The evaluation supports multiple precision modes:
- `bf16`: BFloat16 for faster computation (recommended)
- `fp16`: Float16 for memory efficiency
- `fp32`: Full precision for maximum accuracy

### Memory Considerations

| Configuration | Memory per Image | Recommended Batch Size |
|---------------|------------------|------------------------|
| bf16 precision | ~5 MB | 50-100 per GPU |
| fp32 precision | ~10 MB | 25-50 per GPU |

### Output Directory Structure

Reconstructed images are saved to `OUTPUT_PATH` with the following organization:
- Individual reconstructed images (PNG format)
- rFID computation results
- Evaluation logs and statistics

**Sources:** [scripts/test_reconstruction_hf.sh:1-18](), [README.md:89-100]()

## Code Entities Reference

```mermaid
graph LR
    subgraph Scripts["Shell Scripts"]
        SCRIPT["test_reconstruction_hf.sh"]
    end
    
    subgraph PythonTools["Python Tools"]
        TOOL["tools/test_reconstruction_hf.py"]
    end
    
    subgraph ModelClasses["Model Classes"]
        VTP["VTPModel"]
        CONFIG["VTPConfig"]
    end
    
    subgraph ModelMethods["VTPModel Methods"]
        GET_LAT["get_reconstruction_latents()"]
        GET_IMG["get_latents_decoded_images()"]
    end
    
    subgraph Components["Model Components"]
        TRUNK["model.trunk"]
        DECODER["model.pixel_decoder"]
    end
    
    SCRIPT --> TOOL
    TOOL --> VTP
    VTP --> GET_LAT
    VTP --> GET_IMG
    GET_LAT --> TRUNK
    GET_IMG --> DECODER
    VTP --> CONFIG
```

This diagram maps the evaluation system's code entities, showing how the shell script invokes the Python tool, which uses the VTPModel class and its reconstruction methods that internally access the trunk (encoder) and pixel_decoder components.

**Sources:** [scripts/test_reconstruction_hf.sh:1-18](), [README.md:73-100]()

## Key Insights

1. **Balanced Design:** VTP achieves 0.36 rFID while maintaining 78.2% zero-shot accuracy and 85.7% linear probing, demonstrating successful multi-objective optimization.

2. **Scaling Properties:** Reconstruction quality improves with model size (S: 0.98 → B: 0.74 → L: 0.36), following predictable scaling trends.

3. **Generation Enabler:** The reconstruction paradigm ensures VTP's latent space preserves pixel-level details necessary for high-quality image generation (2.81 FID with DiT-XL).

4. **Efficient Compression:** 16× spatial compression maintains reconstruction quality while enabling faster downstream generation training (3× convergence speedup).

**Sources:** [README.md:31-46](), [README.md:136-163](), [README.md:166-177]()

---

# Page: Evaluation Tools

# Evaluation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/__init__.py](tools/__init__.py)
- [tools/bpe_simple_vocab_16e6.txt.gz](tools/bpe_simple_vocab_16e6.txt.gz)

</details>



The `tools` package provides reusable utilities and helper functions for evaluating VTP models across their three core capabilities. This page documents the package structure and the evaluation utilities used by the test scripts.

For instructions on running specific evaluation workflows, see [Zero-Shot Evaluation](#6.1), [Linear Probing Evaluation](#6.2), and [Reconstruction Evaluation](#6.3).

---

## Package Overview

The `tools` package is organized as a Python module with three submodules, each corresponding to one of VTP's evaluation paradigms. The package exposes all evaluation utilities through its top-level imports.

```mermaid
graph TB
    subgraph "tools Package"
        INIT["tools/__init__.py"]
        
        subgraph "Submodules"
            ZERO["tools/zero_shot.py"]
            LINEAR["tools/linear_probing.py"]
            RECON["tools/reconstruction.py"]
        end
    end
    
    subgraph "Usage by Test Scripts"
        ZERO_TEST["tools/test_zero_shot_hf.py"]
        LINEAR_TEST["tools/test_linear_probing_hf.py"]
        RECON_TEST["tools/test_reconstruction_hf.py"]
    end
    
    subgraph "VTPModel APIs"
        CLIP_API["get_clip_image_feature<br/>get_clip_text_feature"]
        SSL_API["get_last_layer_feature<br/>get_intermediate_layers_feature"]
        RECON_API["get_reconstruction_latents<br/>get_latents_decoded_images"]
    end
    
    INIT --> ZERO
    INIT --> LINEAR
    INIT --> RECON
    
    ZERO_TEST --> ZERO
    LINEAR_TEST --> LINEAR
    RECON_TEST --> RECON
    
    ZERO --> CLIP_API
    LINEAR --> SSL_API
    RECON --> RECON_API
```

**Package Structure**

The package initializer [tools/__init__.py:1-3]() imports all symbols from the three submodules, making them available directly from the `tools` package namespace.

**Sources:** [tools/__init__.py:1-4]()

---

## Module Architecture

Each evaluation submodule provides specialized utilities for its respective evaluation task, encapsulating common patterns like data loading, metric computation, and result aggregation.

### Module Responsibilities

| Module | Primary APIs Used | Evaluation Task | Metrics |
|--------|------------------|-----------------|---------|
| `zero_shot` | `get_clip_image_feature`<br/>`get_clip_text_feature` | CLIP-style zero-shot classification | Top-1/Top-5 accuracy |
| `linear_probing` | `get_last_layer_feature`<br/>`get_intermediate_layers_feature` | SSL feature quality assessment | Linear probe accuracy |
| `reconstruction` | `get_reconstruction_latents`<br/>`get_latents_decoded_images` | Auto-encoder reconstruction quality | rFID, PSNR, SSIM |

**Sources:** Architecture diagram "Evaluation & Testing System", [tools/__init__.py:1-4]()

---

## Zero-Shot Evaluation Tools

The `tools.zero_shot` module provides utilities for CLIP-style zero-shot image classification evaluation. It wraps VTPModel's contrastive learning capabilities to compute similarity between image and text embeddings.

```mermaid
graph LR
    subgraph "zero_shot Module"
        ZS_UTILS["Utility Functions"]
        ZS_DATA["Dataset Loaders"]
        ZS_METRICS["Accuracy Metrics"]
    end
    
    subgraph "VTPModel Integration"
        IMG_EMBED["get_clip_image_feature()"]
        TXT_EMBED["get_clip_text_feature()"]
    end
    
    subgraph "Workflow"
        LOAD["Load ImageNet"]
        ENCODE_IMG["Encode Images"]
        ENCODE_TXT["Encode Class Names"]
        COMPUTE["Compute Similarity"]
        EVAL["Calculate Top-1/Top-5"]
    end
    
    ZS_UTILS --> IMG_EMBED
    ZS_UTILS --> TXT_EMBED
    
    LOAD --> ZS_DATA
    ZS_DATA --> ENCODE_IMG
    ENCODE_IMG --> IMG_EMBED
    ENCODE_TXT --> TXT_EMBED
    IMG_EMBED --> COMPUTE
    TXT_EMBED --> COMPUTE
    COMPUTE --> EVAL
    EVAL --> ZS_METRICS
```

**Typical Usage Pattern:**
1. Load ImageNet validation set with class names
2. Extract image features using `get_clip_image_feature`
3. Extract text features from class name templates using `get_clip_text_feature`
4. Compute cosine similarity between image and text embeddings
5. Aggregate top-1 and top-5 accuracy metrics

**Sources:** [tools/__init__.py:1](), Architecture diagram "Evaluation & Testing System"

---

## Linear Probing Tools

The `tools.linear_probing` module provides utilities for evaluating VTP's self-supervised learning features through linear classification tasks. These tools extract frozen features and train simple linear classifiers on top.

```mermaid
graph TB
    subgraph "linear_probing Module"
        LP_EXTRACT["Feature Extraction"]
        LP_TRAIN["Linear Classifier Training"]
        LP_EVAL["Evaluation"]
    end
    
    subgraph "VTPModel SSL APIs"
        LAST_LAYER["get_last_layer_feature()"]
        INTER_LAYERS["get_intermediate_layers_feature()"]
    end
    
    subgraph "Linear Probing Pipeline"
        DATASET["ImageNet Train/Val"]
        FEATURES["Frozen Features"]
        CLASSIFIER["Linear Layer"]
        METRICS["Accuracy"]
    end
    
    DATASET --> LP_EXTRACT
    LP_EXTRACT --> LAST_LAYER
    LP_EXTRACT --> INTER_LAYERS
    LAST_LAYER --> FEATURES
    INTER_LAYERS --> FEATURES
    FEATURES --> LP_TRAIN
    LP_TRAIN --> CLASSIFIER
    CLASSIFIER --> LP_EVAL
    LP_EVAL --> METRICS
```

**Typical Usage Pattern:**
1. Extract features from ImageNet training set using `get_last_layer_feature` or `get_intermediate_layers_feature`
2. Train a linear classifier (e.g., logistic regression) on frozen features
3. Evaluate on ImageNet validation set
4. Report linear probe accuracy (85.7% for VTP-L)

The module supports probing at different feature layer depths to analyze representation quality throughout the vision encoder.

**Sources:** [tools/__init__.py:3](), Architecture diagram "Evaluation & Testing System"

---

## Reconstruction Tools

The `tools.reconstruction` module provides utilities for evaluating VTP's auto-encoder reconstruction quality. These tools handle encoding/decoding workflows and reconstruction metric computation.

```mermaid
graph LR
    subgraph "reconstruction Module"
        RC_ENCODE["Encoding Utilities"]
        RC_DECODE["Decoding Utilities"]
        RC_METRICS["Quality Metrics"]
    end
    
    subgraph "VTPModel Reconstruction APIs"
        GET_LAT["get_reconstruction_latents()"]
        DECODE["get_latents_decoded_images()"]
    end
    
    subgraph "Reconstruction Workflow"
        ORIG["Original Images"]
        LAT["Latents<br/>16x16x64"]
        RECON["Reconstructed Images"]
        RFID["rFID Score"]
        PSNR_SSIM["PSNR/SSIM"]
    end
    
    RC_ENCODE --> GET_LAT
    RC_DECODE --> DECODE
    
    ORIG --> GET_LAT
    GET_LAT --> LAT
    LAT --> DECODE
    DECODE --> RECON
    ORIG --> RFID
    RECON --> RFID
    RFID --> RC_METRICS
    RECON --> PSNR_SSIM
    PSNR_SSIM --> RC_METRICS
```

**Typical Usage Pattern:**
1. Load images from ImageNet validation set
2. Encode to latents using `get_reconstruction_latents`
3. Decode back to pixel space using `get_latents_decoded_images`
4. Compute reconstruction quality metrics:
   - **rFID (reconstruction FID):** Measures perceptual quality (0.36 for VTP-L)
   - **PSNR:** Peak signal-to-noise ratio
   - **SSIM:** Structural similarity index

The module handles batch processing and metric aggregation across large validation sets.

**Sources:** [tools/__init__.py:2](), Architecture diagram "Evaluation & Testing System"

---

## Import Structure and Usage

The package design allows for flexible imports depending on use case:

```python
# Import all evaluation utilities
from tools import *

# Import specific modules
from tools.zero_shot import <utilities>
from tools.linear_probing import <utilities>
from tools.reconstruction import <utilities>

# Import from package namespace
import tools
tools.<function_from_any_module>()
```

The flat namespace exposure via `__init__.py` [tools/__init__.py:1-3]() simplifies imports for test scripts while maintaining module organization for code clarity.

---

## Integration with Test Scripts

The evaluation tools are consumed by three main test scripts, each leveraging the corresponding module:

| Test Script | Tools Module Used | Shell Wrapper |
|-------------|-------------------|---------------|
| `tools/test_zero_shot_hf.py` | `tools.zero_shot` | `test_zero_shot_hf.sh` |
| `tools/test_linear_probing_hf.py` | `tools.linear_probing` | `test_linear_probing_hf.sh` |
| `tools/test_reconstruction_hf.py` | `tools.reconstruction` | `test_reconstruction_hf.sh` |

```mermaid
graph TB
    subgraph "Shell Scripts Layer"
        SH1["test_zero_shot_hf.sh"]
        SH2["test_linear_probing_hf.sh"]
        SH3["test_reconstruction_hf.sh"]
    end
    
    subgraph "Python Scripts Layer"
        PY1["tools/test_zero_shot_hf.py"]
        PY2["tools/test_linear_probing_hf.py"]
        PY3["tools/test_reconstruction_hf.py"]
    end
    
    subgraph "Tools Package Layer"
        TOOLS["tools/__init__.py"]
        MOD1["tools/zero_shot"]
        MOD2["tools/linear_probing"]
        MOD3["tools/reconstruction"]
    end
    
    subgraph "VTPModel Layer"
        MODEL["VTPModel from HuggingFace"]
        API1["CLIP APIs"]
        API2["SSL APIs"]
        API3["Reconstruction APIs"]
    end
    
    SH1 --> PY1
    SH2 --> PY2
    SH3 --> PY3
    
    PY1 --> TOOLS
    PY2 --> TOOLS
    PY3 --> TOOLS
    
    TOOLS --> MOD1
    TOOLS --> MOD2
    TOOLS --> MOD3
    
    MOD1 --> API1
    MOD2 --> API2
    MOD3 --> API3
    
    API1 --> MODEL
    API2 --> MODEL
    API3 --> MODEL
```

Each test script:
1. Loads a VTPModel from HuggingFace
2. Imports utilities from the appropriate `tools` submodule
3. Executes evaluation workflow using those utilities
4. Reports metrics to stdout/files

**Sources:** [tools/__init__.py:1-4](), Architecture diagram "Evaluation & Testing System"

---

## Design Principles

The `tools` package follows several design principles to support robust evaluation:

### Separation of Concerns
- **Data handling:** Loading and preprocessing datasets
- **Model interaction:** Calling VTPModel APIs with proper batching
- **Metric computation:** Calculating and aggregating evaluation metrics
- **Distributed execution:** Supporting multi-GPU/multi-node evaluation

### Reusability
The utilities abstract common patterns across evaluation tasks, such as:
- Batch processing large datasets
- Computing embeddings with proper normalization
- Aggregating metrics across distributed workers
- Handling edge cases (e.g., batch size mismatches)

### Extensibility
The modular structure allows adding new evaluation types without modifying existing code. New evaluation paradigms would add a new submodule to `tools/` and import it in `__init__.py`.

**Sources:** [tools/__init__.py:1-4](), Architecture analysis

---

## Common Utility Patterns

While specific utility functions are implemented in each submodule, common patterns across the tools include:

### Data Loading Utilities
- ImageNet dataset loaders with proper transforms
- Batch samplers for distributed evaluation
- Text template generation for zero-shot prompts

### Feature Extraction Utilities
- Batch processing with automatic device placement
- Memory-efficient extraction for large datasets
- Feature normalization and post-processing

### Metric Computation Utilities
- Distributed metric aggregation
- Top-k accuracy computation
- Perceptual quality metrics (FID, IS, PSNR, SSIM)
- Result formatting and logging

**Sources:** Architecture analysis, context from evaluation system design

---

## Relationship to VTPModel APIs

The tools package serves as an intermediary layer between high-level test scripts and low-level VTPModel APIs:

| Layer | Responsibility | Examples |
|-------|---------------|----------|
| **Test Scripts** | CLI interface, argument parsing, orchestration | `test_zero_shot_hf.py` |
| **Tools Package** | Evaluation logic, data processing, metrics | `tools.zero_shot.*` |
| **VTPModel APIs** | Feature extraction, encoding/decoding | `get_clip_image_feature()` |

This layering promotes:
- **Testability:** Tools functions can be unit tested independently
- **Maintainability:** API changes only affect tool modules, not test scripts
- **Flexibility:** Multiple test scripts can use the same tools with different configurations

**Sources:** [tools/__init__.py:1-4](), Architecture diagram "Evaluation & Testing System"

---

## Summary

The `tools` package provides the evaluation infrastructure for VTP's three-paradigm learning approach. By organizing utilities into focused submodules and exposing them through a unified namespace, it enables efficient, maintainable evaluation workflows that validate VTP's performance across zero-shot classification (78.2%), linear probing (85.7%), and reconstruction (rFID 0.36).

**Sources:** [tools/__init__.py:1-4](), Architecture diagrams, README benchmarks

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive API documentation for the VTP (Visual Tokenizer Pre-training) model and its core components. It covers class interfaces, methods, parameters, return types, and usage patterns for the three primary use cases: reconstruction, zero-shot classification, and feature extraction.

For higher-level conceptual information about VTP's three learning paradigms, see [Core Concepts](#3). For practical examples of using these APIs, see [VTP Model Usage](#4) and its sub-pages.

---

## Overview of API Organization

The VTP API is organized into three functional categories based on the three learning paradigms:

| Category | Primary Classes | Key Methods | Documentation |
|----------|----------------|-------------|---------------|
| **Model Configuration** | `VTPConfig`, `VTPModel` | `from_pretrained()`, `from_config()` | [Model Classes](#model-classes) |
| **Reconstruction** | `VTPModel` | `get_reconstruction_latents()`, `get_latents_decoded_images()` | [Reconstruction API](#reconstruction-api) |
| **Zero-Shot Classification** | `VTPModel` | `get_clip_image_feature()`, `get_clip_text_feature()` | [CLIP API](#clip-api) |
| **SSL Feature Extraction** | `VTPModel` | `get_last_layer_feature()`, `get_intermediate_layers_feature()` | [Feature Extraction API](#feature-extraction-api) |

---

## API Architecture Diagram

```mermaid
graph TB
    subgraph "Model Loading"
        Config["VTPConfig"]
        Model["VTPModel.from_pretrained()"]
        Config --> Model
    end
    
    subgraph "Model Components"
        Trunk["model.trunk<br/>(Vision Encoder)"]
        PixelDec["model.pixel_decoder<br/>(Pixel Decoder)"]
        TextTrans["model.text_transformer<br/>(Text Encoder)"]
        Model --> Trunk
        Model --> PixelDec
        Model --> TextTrans
    end
    
    subgraph "Reconstruction API"
        EncLatents["get_reconstruction_latents()"]
        DecLatents["get_latents_decoded_images()"]
        Trunk --> EncLatents
        PixelDec --> DecLatents
    end
    
    subgraph "CLIP API"
        ClipImg["get_clip_image_feature()"]
        ClipText["get_clip_text_feature()"]
        Trunk --> ClipImg
        TextTrans --> ClipText
    end
    
    subgraph "Feature API"
        LastLayer["get_last_layer_feature()"]
        IntermediateLayers["get_intermediate_layers_feature()"]
        Trunk --> LastLayer
        Trunk --> IntermediateLayers
    end
```

**Sources:** [README.md:66-131]()

---

## Model Classes

### VTPConfig

Configuration class for VTPModel parameters. This class follows the HuggingFace `PretrainedConfig` pattern and is automatically loaded when using `VTPModel.from_pretrained()`.

**Module Path:** `vtp.models.vtp_hf.VTPConfig`

#### Key Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `text_context_length` | `int` | Maximum text sequence length for text encoder |
| Model architecture parameters inherited from base config classes | Various | Vision encoder, pixel decoder, and text encoder specifications |

**Usage:**

```python
from vtp.models.vtp_hf import VTPConfig, VTPModel

# Automatically loaded with pretrained model
model = VTPModel.from_pretrained("/path/to/MiniMaxAI/VTP-Large-f16d64")
config = model.config

# Access configuration
print(f"Text context length: {config.text_context_length}")
```

**Sources:** [README.md:70-73]()

---

### VTPModel

Main model class providing unified interface for reconstruction, zero-shot classification, and feature extraction. Extends HuggingFace's `PreTrainedModel` for seamless integration with the HuggingFace ecosystem.

**Module Path:** `vtp.models.vtp_hf.VTPModel`

#### Model Components

The VTPModel contains three primary sub-modules:

```mermaid
graph LR
    VTPModel["VTPModel"]
    
    Trunk["trunk<br/>(Vision Encoder)<br/>~300M params"]
    PixelDecoder["pixel_decoder<br/>(Pixel Decoder)<br/>~50M params"]
    TextTransformer["text_transformer<br/>(Text Encoder)<br/>~60M params"]
    
    VTPModel --> Trunk
    VTPModel --> PixelDecoder
    VTPModel --> TextTransformer
    
    Trunk -.->|"Shared backbone for all tasks"| Tasks["Reconstruction<br/>CLIP<br/>SSL Features"]
```

#### Model Loading

**Method:** `VTPModel.from_pretrained(pretrained_model_name_or_path, **kwargs)`

**Parameters:**
- `pretrained_model_name_or_path` (str): Path to pretrained model directory or HuggingFace model identifier
- `**kwargs`: Additional arguments passed to HuggingFace's `from_pretrained()`

**Returns:** `VTPModel` instance with loaded weights

**Example:**

```python
import torch
from vtp.models.vtp_hf import VTPModel

# Load from local path
model = VTPModel.from_pretrained("/path/to/MiniMaxAI/VTP-Large-f16d64")

# Load from HuggingFace Hub
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

# Set to evaluation mode
model.eval()

# Move to GPU if available
if torch.cuda.is_available():
    model = model.cuda()
```

#### Parameter Counting

```python
def count_params(m):
    return sum(p.numel() for p in m.parameters()) / 1e6

print(f"Vision Encoder: {count_params(model.trunk):.1f}M")
print(f"Pixel Decoder:  {count_params(model.pixel_decoder):.1f}M")
print(f"Text Encoder:   {count_params(model.text_transformer):.1f}M")
```

**Sources:** [README.md:70-80]()

---

## Reconstruction API

The reconstruction API provides methods for encoding images to latent representations and decoding latents back to images. This API uses the vision encoder (`trunk`) for encoding and the pixel decoder (`pixel_decoder`) for decoding.

### Method: get_reconstruction_latents()

Encodes input images into latent representations using the vision encoder.

**Signature:**
```python
def get_reconstruction_latents(
    self,
    images: torch.Tensor
) -> torch.Tensor
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
  - Expected to be normalized with ImageNet statistics: mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
  - Typical resolution: 256x256

**Returns:**
- `torch.Tensor`: Latent representations with shape `(B, 64, H/16, W/16)`
  - For 256x256 images: output shape is `(B, 64, 16, 16)`
  - Data type: typically float16 (f16) with 64 channels (d64), hence "f16d64"

**Example:**

```python
import torch
from PIL import Image
from torchvision import transforms

# Preprocessing
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])
image = preprocess(Image.open("image.png")).unsqueeze(0)

# Encode to latents
with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)
    print(f"Latent shape: {latents.shape}")  # (1, 64, 16, 16)
```

---

### Method: get_latents_decoded_images()

Decodes latent representations back into pixel space images using the pixel decoder.

**Signature:**
```python
def get_latents_decoded_images(
    self,
    latents: torch.Tensor
) -> torch.Tensor
```

**Parameters:**
- `latents` (torch.Tensor): Latent representations with shape `(B, 64, H/16, W/16)`
  - Must match the output format of `get_reconstruction_latents()`

**Returns:**
- `torch.Tensor`: Reconstructed images with shape `(B, 3, H, W)`
  - Output is normalized with ImageNet statistics (needs denormalization for display)
  - Resolution matches the input to the encoder (typically 256x256)

**Example:**

```python
# Decode latents back to images
with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)
    reconstructed = model.get_latents_decoded_images(latents)

# Denormalize for display
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)
recon_image = denormalize(reconstructed[0]).clamp(0, 1)
recon_image = recon_image.permute(1, 2, 0).cpu().numpy()

# Save
from PIL import Image
Image.fromarray((recon_image * 255).astype("uint8")).save("reconstructed.png")
```

### Reconstruction Data Flow

```mermaid
graph LR
    Input["Input Image<br/>(B, 3, 256, 256)<br/>Normalized"]
    
    EncMethod["get_reconstruction_latents()"]
    Trunk["model.trunk<br/>(Vision Encoder)"]
    Latents["Latent Tensor<br/>(B, 64, 16, 16)<br/>f16d64 format"]
    
    DecMethod["get_latents_decoded_images()"]
    PixelDec["model.pixel_decoder"]
    Output["Reconstructed Image<br/>(B, 3, 256, 256)<br/>Normalized"]
    
    Input --> EncMethod
    EncMethod --> Trunk
    Trunk --> Latents
    Latents --> DecMethod
    DecMethod --> PixelDec
    PixelDec --> Output
```

**Performance:** VTP-L achieves rFID=0.36 on ImageNet reconstruction.

**Sources:** [README.md:89-100]()

---

## CLIP API

The CLIP API enables zero-shot image classification by computing similarity between image and text features in a shared embedding space. This functionality uses both the vision encoder and text encoder.

### Method: get_clip_image_feature()

Extracts CLIP-style image features from the vision encoder for contrastive learning and zero-shot classification.

**Signature:**
```python
def get_clip_image_feature(
    self,
    images: torch.Tensor,
    normalize: bool = False
) -> torch.Tensor
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
  - Expected to be normalized with ImageNet statistics
- `normalize` (bool): If `True`, L2-normalize the output features for cosine similarity computation

**Returns:**
- `torch.Tensor`: Image features with shape `(B, D)` where D is the embedding dimension
  - If `normalize=True`: features are unit vectors suitable for cosine similarity

**Example:**

```python
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(images, normalize=True)
    print(f"Image features shape: {image_features.shape}")  # (B, embedding_dim)
```

---

### Method: get_clip_text_feature()

Extracts CLIP-style text features from the text encoder for contrastive learning and zero-shot classification.

**Signature:**
```python
def get_clip_text_feature(
    self,
    text_tokens: torch.Tensor,
    normalize: bool = False
) -> torch.Tensor
```

**Parameters:**
- `text_tokens` (torch.Tensor): Tokenized text with shape `(B, context_length)`
  - Must be tokenized using a compatible tokenizer (e.g., from `vtp.tokenizers.get_tokenizer()`)
- `normalize` (bool): If `True`, L2-normalize the output features for cosine similarity computation

**Returns:**
- `torch.Tensor`: Text features with shape `(B, D)` where D is the embedding dimension
  - If `normalize=True`: features are unit vectors suitable for cosine similarity

### Zero-Shot Classification Example

```python
from vtp.tokenizers import get_tokenizer

# Get tokenizer
tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)

# Prepare text prompts
text = tokenizer(["a diagram", "a dog", "a cat", "a person"])

# Extract features
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text, normalize=True)
    
    # Compute similarity and probabilities
    similarity = 100.0 * image_features @ text_features.T
    text_probs = similarity.softmax(dim=-1)

print("Label probs:", [f"{p:.4f}" for p in text_probs[0].tolist()])
```

### CLIP Data Flow

```mermaid
graph TB
    subgraph "Image Path"
        Img["Input Image<br/>(B, 3, 256, 256)"]
        ImgMethod["get_clip_image_feature()"]
        TrunkImg["model.trunk"]
        ImgFeat["Image Features<br/>(B, D)<br/>normalized"]
    end
    
    subgraph "Text Path"
        Text["Text Tokens<br/>(B, context_length)"]
        TextMethod["get_clip_text_feature()"]
        TextTrans["model.text_transformer"]
        TextFeat["Text Features<br/>(B, D)<br/>normalized"]
    end
    
    subgraph "Similarity Computation"
        Matmul["Cosine Similarity<br/>@ @ .T"]
        Softmax["Softmax"]
        Probs["Classification Probs<br/>(B, num_classes)"]
    end
    
    Img --> ImgMethod
    ImgMethod --> TrunkImg
    TrunkImg --> ImgFeat
    
    Text --> TextMethod
    TextMethod --> TextTrans
    TextTrans --> TextFeat
    
    ImgFeat --> Matmul
    TextFeat --> Matmul
    Matmul --> Softmax
    Softmax --> Probs
```

**Performance:** VTP-L achieves 78.2% zero-shot accuracy on ImageNet.

**Sources:** [README.md:103-112]()

---

## Feature Extraction API

The SSL (self-supervised learning) feature extraction API provides access to deep features from the vision encoder for downstream tasks like linear probing and transfer learning.

### Method: get_last_layer_feature()

Extracts features from the final layer of the vision encoder, including both the class token and patch tokens.

**Signature:**
```python
def get_last_layer_feature(
    self,
    images: torch.Tensor
) -> Dict[str, torch.Tensor]
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
  - Expected to be normalized with ImageNet statistics

**Returns:**
- `Dict[str, torch.Tensor]`: Dictionary containing:
  - `'cls_token'`: Class token features with shape `(B, D)` where D is embedding dimension
  - `'patch_tokens'`: Patch token features with shape `(B, N, D)` where N is number of patches
    - For 256x256 images: N=256 (16x16 patches)

**Example:**

```python
with torch.no_grad(), torch.autocast("cuda"):
    features = model.get_last_layer_feature(image)
    cls_token = features['cls_token']      # (B, 1024)
    patch_tokens = features['patch_tokens']  # (B, 256, 1024)
    
    print(f"CLS token shape: {cls_token.shape}")
    print(f"Patch tokens shape: {patch_tokens.shape}")
```

---

### Method: get_intermediate_layers_feature()

Extracts features from multiple intermediate layers of the vision encoder, useful for multi-scale feature extraction and comprehensive linear probing.

**Signature:**
```python
def get_intermediate_layers_feature(
    self,
    images: torch.Tensor,
    n: int = 1,
    return_class_token: bool = False
) -> List[Union[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]]
```

**Parameters:**
- `images` (torch.Tensor): Input images with shape `(B, 3, H, W)`
- `n` (int): Number of last layers to extract features from
  - `n=1`: returns only the last layer
  - `n=4`: returns the last 4 layers
- `return_class_token` (bool): If `True`, returns both patch tokens and class token for each layer

**Returns:**
- `List[Union[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]]`:
  - If `return_class_token=False`: List of patch token tensors, each with shape `(B, N, D)`
  - If `return_class_token=True`: List of tuples `(patch_tokens, cls_token)` for each layer
    - `patch_tokens`: shape `(B, N, D)`
    - `cls_token`: shape `(B, D)`

**Example:**

```python
with torch.no_grad(), torch.autocast("cuda"):
    # Extract from last 4 layers with class tokens
    intermediate = model.get_intermediate_layers_feature(
        image, n=4, return_class_token=True
    )
    
    # Iterate through layers
    for i in range(1, 5):
        patch_tokens, cls_token = intermediate[-i]
        print(f'Last {i} layer(s):')
        print(f'  Patch tokens shape: {patch_tokens.shape}')
        print(f'  CLS token shape: {cls_token.shape}')
```

### Feature Extraction Data Flow

```mermaid
graph TB
    Input["Input Image<br/>(B, 3, 256, 256)"]
    
    subgraph "Last Layer Features"
        LastMethod["get_last_layer_feature()"]
        LastOut["Dict with:<br/>cls_token: (B, D)<br/>patch_tokens: (B, N, D)"]
    end
    
    subgraph "Intermediate Layer Features"
        IntMethod["get_intermediate_layers_feature()"]
        IntParams["Parameters:<br/>n=num_layers<br/>return_class_token=bool"]
        IntOut["List of tuples:<br/>(patch_tokens, cls_token)<br/>for each of last n layers"]
    end
    
    subgraph "Vision Encoder"
        Trunk["model.trunk"]
        L1["Layer 1"]
        L2["Layer 2"]
        Ln["Layer N"]
        
        Trunk --> L1
        L1 --> L2
        L2 --> Ln
    end
    
    Input --> LastMethod
    Input --> IntMethod
    
    LastMethod --> Trunk
    IntMethod --> Trunk
    
    Trunk --> LastOut
    Trunk --> IntOut
    IntParams --> IntMethod
```

**Performance:** VTP-L achieves 85.7% linear probing accuracy on ImageNet using features from the last 4 layers.

**Sources:** [README.md:115-131]()

---

## Common Usage Patterns

### Pattern 1: Full Reconstruction Pipeline

```python
import torch
from PIL import Image
from torchvision import transforms
from vtp.models.vtp_hf import VTPModel

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()
model = model.cuda()

# Preprocess
preprocess = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Denormalize
denormalize = transforms.Normalize(
    mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
    std=[1/0.229, 1/0.224, 1/0.225]
)

# Load and process image
image = preprocess(Image.open("input.png")).unsqueeze(0).cuda()

# Encode and decode
with torch.no_grad(), torch.autocast("cuda"):
    latents = model.get_reconstruction_latents(image)
    reconstructed = model.get_latents_decoded_images(latents)

# Save result
recon_image = denormalize(reconstructed[0]).clamp(0, 1)
recon_image = recon_image.permute(1, 2, 0).cpu().numpy()
Image.fromarray((recon_image * 255).astype("uint8")).save("output.png")
```

### Pattern 2: Zero-Shot Classification

```python
from vtp.models.vtp_hf import VTPModel
from vtp.tokenizers import get_tokenizer

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()
model = model.cuda()

# Get tokenizer
tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)

# Prepare inputs (image preprocessing omitted for brevity)
text_labels = ["a cat", "a dog", "a bird", "a car"]
text_tokens = tokenizer(text_labels).cuda()

# Classify
with torch.no_grad(), torch.autocast("cuda"):
    image_features = model.get_clip_image_feature(image, normalize=True)
    text_features = model.get_clip_text_feature(text_tokens, normalize=True)
    logits = 100.0 * image_features @ text_features.T
    probs = logits.softmax(dim=-1)

# Get prediction
predicted_idx = probs.argmax(dim=-1).item()
print(f"Predicted: {text_labels[predicted_idx]} ({probs[0, predicted_idx]:.4f})")
```

### Pattern 3: Feature Extraction for Linear Probing

```python
from vtp.models.vtp_hf import VTPModel
import torch.nn as nn

# Load model
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")
model.eval()
model = model.cuda()

# Extract features from multiple layers
features_list = []
with torch.no_grad(), torch.autocast("cuda"):
    intermediate = model.get_intermediate_layers_feature(
        images, n=4, return_class_token=True
    )
    for patch_tokens, cls_token in intermediate:
        features_list.append(cls_token)

# Concatenate features from multiple layers
features = torch.cat(features_list, dim=-1)  # (B, 4*D)

# Train linear classifier
classifier = nn.Linear(features.shape[-1], num_classes).cuda()
# ... training code ...
```

**Sources:** [README.md:89-131]()

---

## Return Type Reference

### Reconstruction Methods

| Method | Return Type | Shape | Description |
|--------|-------------|-------|-------------|
| `get_reconstruction_latents()` | `torch.Tensor` | `(B, 64, H/16, W/16)` | Latent representation in f16d64 format |
| `get_latents_decoded_images()` | `torch.Tensor` | `(B, 3, H, W)` | Reconstructed images (normalized) |

### CLIP Methods

| Method | Return Type | Shape | Description |
|--------|-------------|-------|-------------|
| `get_clip_image_feature()` | `torch.Tensor` | `(B, D)` | Image embeddings (optionally normalized) |
| `get_clip_text_feature()` | `torch.Tensor` | `(B, D)` | Text embeddings (optionally normalized) |

### Feature Extraction Methods

| Method | Return Type | Shape | Description |
|--------|-------------|-------|-------------|
| `get_last_layer_feature()` | `Dict[str, Tensor]` | `cls_token: (B, D)`<br/>`patch_tokens: (B, N, D)` | Last layer features |
| `get_intermediate_layers_feature()` | `List[Tuple[Tensor, Tensor]]` (if `return_class_token=True`) | Each tuple: `(B, N, D), (B, D)` | Features from last n layers |
| `get_intermediate_layers_feature()` | `List[Tensor]` (if `return_class_token=False`) | Each: `(B, N, D)` | Patch tokens from last n layers |

---

## Model Component Access

### Direct Component Access

The VTPModel exposes its internal components as public attributes for advanced users who need direct access:

```python
model = VTPModel.from_pretrained("MiniMaxAI/VTP-Large-f16d64")

# Access vision encoder
vision_encoder = model.trunk
print(f"Vision encoder params: {sum(p.numel() for p in vision_encoder.parameters()) / 1e6:.1f}M")

# Access pixel decoder
pixel_decoder = model.pixel_decoder
print(f"Pixel decoder params: {sum(p.numel() for p in pixel_decoder.parameters()) / 1e6:.1f}M")

# Access text encoder
text_encoder = model.text_transformer
print(f"Text encoder params: {sum(p.numel() for p in text_encoder.parameters()) / 1e6:.1f}M")
```

```mermaid
graph LR
    Model["VTPModel instance"]
    
    Trunk["model.trunk"]
    PixelDec["model.pixel_decoder"]
    TextTrans["model.text_transformer"]
    Config["model.config"]
    
    Model --> Trunk
    Model --> PixelDec
    Model --> TextTrans
    Model --> Config
    
    Trunk -.->|"300M params (VTP-L)"| TrunkUse["Direct forward() calls<br/>Advanced use only"]
    PixelDec -.->|"50M params (VTP-L)"| DecUse["Direct forward() calls<br/>Advanced use only"]
    TextTrans -.->|"60M params (VTP-L)"| TextUse["Direct forward() calls<br/>Advanced use only"]
```

**Warning:** Direct component access is intended for advanced users. For standard use cases, prefer the high-level API methods documented above.

**Sources:** [README.md:76-80]()

---

## Auxiliary Functions

### get_tokenizer()

Helper function for obtaining text tokenizers compatible with VTP's text encoder.

**Module Path:** `vtp.tokenizers.get_tokenizer`

**Signature:**
```python
def get_tokenizer(
    model_name: str,
    context_length: int
) -> Callable[[List[str]], torch.Tensor]
```

**Parameters:**
- `model_name` (str): Name of the tokenizer model (e.g., `'ViT-B-32'`)
- `context_length` (int): Maximum context length for tokenization (from `model.config.text_context_length`)

**Returns:**
- `Callable`: Tokenizer function that takes a list of strings and returns tokenized tensor

**Example:**
```python
from vtp.tokenizers import get_tokenizer

tokenizer = get_tokenizer('ViT-B-32', context_length=model.config.text_context_length)
tokens = tokenizer(["a photo of a cat", "a photo of a dog"])
# tokens is now ready to pass to get_clip_text_feature()
```

**Sources:** [README.md:106]()

---

## Complete API Method Summary

```mermaid
graph TB
    VTPModel["VTPModel"]
    
    subgraph "Model Loading"
        FromPretrained["from_pretrained()"]
    end
    
    subgraph "Reconstruction API"
        EncLatents["get_reconstruction_latents()"]
        DecImages["get_latents_decoded_images()"]
    end
    
    subgraph "CLIP API"
        ClipImage["get_clip_image_feature()"]
        ClipText["get_clip_text_feature()"]
    end
    
    subgraph "Feature Extraction API"
        LastLayer["get_last_layer_feature()"]
        IntermediateLayers["get_intermediate_layers_feature()"]
    end
    
    subgraph "Model Components"
        Trunk["trunk"]
        PixelDecoder["pixel_decoder"]
        TextTransformer["text_transformer"]
        Config["config"]
    end
    
    FromPretrained --> VTPModel
    
    VTPModel --> EncLatents
    VTPModel --> DecImages
    VTPModel --> ClipImage
    VTPModel --> ClipText
    VTPModel --> LastLayer
    VTPModel --> IntermediateLayers
    
    VTPModel --> Trunk
    VTPModel --> PixelDecoder
    VTPModel --> TextTransformer
    VTPModel --> Config
```

**Sources:** [README.md:66-131]()

---

## Related Pages

- For conceptual background on VTP's three learning paradigms, see [Core Concepts](#3)
- For practical usage examples, see [VTP Model Usage](#4)
- For auto-encoder usage details, see [Auto-encoder Mode](#4.1)
- For zero-shot classification examples, see [Zero-Shot Classification](#4.2)
- For feature extraction examples, see [Feature Extraction](#4.3)
- For information on available model variants, see [Model Variants](#8)
- For latent space properties and normalization, see [Understanding Latent Spaces](#9)

---

# Page: Model Variants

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

# Page: Understanding Latent Spaces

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

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document describes the licensing terms for the VTP repository and specifies the attribution requirements for commercial use. The VTP project is released under an MIT License with a specific commercial use modification that requires attribution above certain usage thresholds.

For information about getting started with the codebase, see [Getting Started](#2). For information about model usage, see [VTP Model Usage](#4).

## Purpose and Scope

This page covers:
- The MIT License terms governing the VTP software
- The commercial use threshold modification unique to this project
- When and how to display "MiniMax VTP" attribution
- Practical guidance for determining if attribution applies to your use case

**Sources:** [LICENSE:1-29]()

---

## License Structure

The VTP project uses a **Modified MIT License** with an additional commercial attribution requirement. The license consists of two main components:

### Standard MIT License Terms

The base license is the standard MIT License, granting broad permissions to use, modify, and distribute the software with minimal restrictions.

| Permission | Status |
|------------|--------|
| Commercial use | ✓ Permitted |
| Modification | ✓ Permitted |
| Distribution | ✓ Permitted |
| Private use | ✓ Permitted |
| Sublicense | ✓ Permitted |

| Condition | Requirement |
|-----------|-------------|
| License and copyright notice | Must be included in all copies or substantial portions |

| Limitation | Status |
|------------|--------|
| Liability | No liability accepted |
| Warranty | No warranty provided |

**Copyright holder:** MiniMax AI (2025)

**Sources:** [LICENSE:1-21]()

---

### Commercial Use Modification

The VTP license includes a **commercial attribution requirement** that applies when your usage exceeds specific thresholds:

```mermaid
graph TD
    Start["Using VTP Software<br/>or Derivative Works"]
    Commercial{"Is it used in<br/>commercial products<br/>or services?"}
    Threshold{"Does product/service<br/>exceed thresholds?"}
    MAU["Monthly Active Users<br/>> 100 million"]
    ARR["Annual Recurring Revenue<br/>> 30 million USD<br/>(or equivalent)"]
    Attribution["Display 'MiniMax VTP'<br/>prominently on UI"]
    NoAttribution["No attribution<br/>requirement"]
    
    Start --> Commercial
    Commercial -->|Yes| Threshold
    Commercial -->|No| NoAttribution
    Threshold --> MAU
    Threshold --> ARR
    MAU -->|Yes| Attribution
    ARR -->|Yes| Attribution
    MAU -->|No| NoAttribution
    ARR -->|No| NoAttribution
```

**Threshold Criteria (Either condition triggers attribution):**

| Metric | Threshold | Notes |
|--------|-----------|-------|
| Monthly Active Users (MAU) | > 100 million | Applies to any single product or service |
| Annual Recurring Revenue (ARR) | > 30 million USD | Or equivalent in other currencies |

**Sources:** [LICENSE:23-28]()

---

## Attribution Requirements

When the commercial use thresholds are exceeded, you must display **"MiniMax VTP"** on your product's user interface.

### Display Specifications

The license requires the attribution to be **"prominently displayed"** but does not specify exact placement or formatting. The following diagram shows the requirement flow:

```mermaid
graph LR
    VTP["VTP Software<br/>or Derivatives"]
    Product["Commercial Product<br/>or Service"]
    UI["User Interface"]
    Display["Display Text:<br/>'MiniMax VTP'"]
    
    VTP -->|"integrated into"| Product
    Product -->|"exceeds thresholds"| UI
    UI -->|"must show"| Display
```

**Key Requirements:**
- **Text:** Exactly "MiniMax VTP"
- **Location:** User interface of the product or service
- **Visibility:** Must be "prominently displayed" (visible to users)
- **Scope:** Applies to each product/service that exceeds thresholds

**Sources:** [LICENSE:23-28]()

---

## Usage Scenarios

### Scenario 1: Research and Development

```mermaid
graph TB
    Researcher["Researcher/Developer"]
    VTP["VTP Model"]
    Experiments["Research<br/>Experiments"]
    Papers["Academic Papers"]
    
    Researcher -->|"downloads"| VTP
    VTP -->|"used for"| Experiments
    Experiments -->|"results in"| Papers
    
    Note1["No attribution required<br/>(non-commercial use)"]
    Note1 -.->|"applies to"| Experiments
```

**Attribution Required:** No

**Rationale:** Research and academic use is non-commercial. Standard MIT License terms apply.

**Sources:** [LICENSE:1-21]()

---

### Scenario 2: Small Commercial Service

```mermaid
graph TB
    Startup["Startup Company"]
    Service["Image Generation<br/>Service"]
    Users["5 million MAU"]
    Revenue["$2 million ARR"]
    
    Startup -->|"launches"| Service
    Service -->|"has"| Users
    Service -->|"generates"| Revenue
    
    Note2["No attribution required<br/>(below thresholds)"]
    Note2 -.->|"applies to"| Service
```

**Attribution Required:** No

**Rationale:** Service has 5M MAU (< 100M) and $2M ARR (< $30M). Below both thresholds.

**Sources:** [LICENSE:23-28]()

---

### Scenario 3: Large-Scale Commercial Product

```mermaid
graph TB
    Corp["Large Corporation"]
    App["Social Media App<br/>with VTP-powered features"]
    Users["150 million MAU"]
    UI["App User Interface"]
    Attribution["'MiniMax VTP'<br/>displayed in UI"]
    
    Corp -->|"operates"| App
    App -->|"has"| Users
    Users -->|"exceeds threshold"| UI
    UI -->|"must show"| Attribution
    
    Note3["Attribution required<br/>(exceeds MAU threshold)"]
    Note3 -.->|"triggers"| Attribution
```

**Attribution Required:** Yes

**Rationale:** App has 150M MAU (> 100M threshold). Must display "MiniMax VTP" prominently in the user interface.

**Sources:** [LICENSE:23-28]()

---

## Threshold Determination

### Decision Tree

Use this decision tree to determine if attribution is required for your use case:

```mermaid
graph TD
    Q1{"Is VTP used in<br/>a commercial product<br/>or service?"}
    Q2{"Does the product have<br/>more than 100M<br/>monthly active users?"}
    Q3{"Does the product have<br/>more than $30M USD<br/>annual recurring revenue?"}
    Required["Attribution Required:<br/>Display 'MiniMax VTP'<br/>on user interface"]
    NotRequired["Attribution Not Required"]
    
    Q1 -->|"No<br/>(research, personal, etc.)"| NotRequired
    Q1 -->|"Yes"| Q2
    Q2 -->|"Yes"| Required
    Q2 -->|"No"| Q3
    Q3 -->|"Yes"| Required
    Q3 -->|"No"| NotRequired
```

### Measuring Monthly Active Users

The license refers to **"monthly active users" (MAU)** without defining the exact measurement methodology. Common industry practice defines MAU as:

- Unique users who interact with the product/service at least once in a calendar month
- Counted per product/service (if you operate multiple products, count each separately)

### Currency Equivalents

The license specifies **"30 million US dollars (or equivalent in other currencies)"**. The conversion rate should be determined at the time of evaluation using market exchange rates.

**Sources:** [LICENSE:23-28]()

---

## License File Location

The complete license text is located at the repository root:

```
VTP/
└── LICENSE                    # Full license text with commercial modification
```

The `LICENSE` file [LICENSE:1-29]() contains:
- Lines 1-21: Standard MIT License text
- Lines 23-28: Commercial use modification specifying thresholds and attribution requirements

**Sources:** [LICENSE:1-29]()

---

## Copyright Notice

All copies or substantial portions of the VTP software must include:

1. **Copyright notice:** `Copyright 2025 MiniMax AI.`
2. **License text:** The full MIT License terms
3. **Permission notice:** The standard MIT License permission statement
4. **Commercial modification:** The commercial use threshold and attribution requirement

These notices must be included even if attribution is not required for your specific use case (i.e., even below commercial thresholds).

**Sources:** [LICENSE:1-29]()

---

## Derivative Works

The license applies to **"the Software (or any derivative works thereof)"**. This means:

```mermaid
graph TD
    VTP["VTP Repository<br/>Original Software"]
    
    Modified["Modified VTP Code"]
    Integrated["VTP Integrated<br/>into Larger System"]
    FineTuned["Fine-tuned<br/>VTP Models"]
    Generated["Models Trained<br/>on VTP Latents"]
    
    VTP -->|"you modify"| Modified
    VTP -->|"you integrate"| Integrated
    VTP -->|"you fine-tune"| FineTuned
    VTP -->|"you use for training"| Generated
    
    Modified -->|"is a derivative"| License["Same license<br/>and thresholds apply"]
    Integrated -->|"is a derivative"| License
    FineTuned -->|"is a derivative"| License
    Generated -->|"uses VTP"| License
```

**Examples of derivative works:**
- Modified versions of VTP code
- Systems that integrate VTP as a component
- Fine-tuned VTP models
- Applications built using VTP's APIs
- Diffusion models trained on VTP latents (e.g., using VTP_Tokenizer)

**Sources:** [LICENSE:23-28]()

---

## Practical Guidance

### When to Add Attribution

| Your Situation | Attribution Required? | Action |
|----------------|----------------------|--------|
| Building a research prototype | No | Standard MIT License applies |
| Operating a service with 50M users | No | Below 100M MAU threshold |
| Operating a service with $25M ARR | No | Below $30M USD threshold |
| Operating a service with 110M users | Yes | Must display "MiniMax VTP" on UI |
| Operating a service with $35M ARR | Yes | Must display "MiniMax VTP" on UI |
| Operating a service with 120M users AND $40M ARR | Yes | Both thresholds exceeded |

### Attribution Display Examples

While the license does not specify exact formatting, "prominently displayed" typically means:

**Acceptable locations:**
- About/Credits screen
- Settings menu
- Application footer
- Splash screen
- Model information dialog

**Format suggestions:**
- Plain text: "Powered by MiniMax VTP"
- Link: "Image generation using [MiniMax VTP](link)"
- Credits list: "Technologies used: ... MiniMax VTP ..."

The key requirement is that the text "MiniMax VTP" appears prominently and is visible to users.

**Sources:** [LICENSE:23-28]()

---

## Contact and Questions

For licensing questions or clarifications:

- **Copyright Holder:** MiniMax AI
- **Repository:** https://github.com/MiniMax-AI/VTP
- **License Version:** 2025

For questions about whether the commercial thresholds apply to your specific use case, consult with legal counsel familiar with software licensing.

**Sources:** [LICENSE:1-29]()

---

## Summary

| License Component | Details |
|------------------|---------|
| **Base License** | MIT License (permissive) |
| **Copyright** | MiniMax AI (2025) |
| **Key Permissions** | Use, modify, distribute, sublicense (with notice) |
| **Commercial Threshold 1** | > 100 million monthly active users |
| **Commercial Threshold 2** | > $30 million USD annual recurring revenue |
| **Attribution Requirement** | Display "MiniMax VTP" prominently on UI when thresholds exceeded |
| **License File** | [LICENSE:1-29]() |

**Sources:** [LICENSE:1-29]()