<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 4 VTP Model Usage · fetched 2026-12-14 -->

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

