<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 2 Getting Started · fetched 2026-12-14 -->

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

