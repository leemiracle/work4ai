# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [vit_pytorch/__init__.py](vit_pytorch/__init__.py)
- [vit_pytorch/dino.py](vit_pytorch/dino.py)
- [vit_pytorch/mpp.py](vit_pytorch/mpp.py)

</details>



The vit-pytorch repository provides a comprehensive implementation of Vision Transformer (ViT) architectures and their variants in PyTorch. It offers a collection of modular, ready-to-use transformer-based models designed for computer vision tasks, with a focus on accessibility and adaptability.

This page gives a high-level overview of the repository structure, core components, and the relationships between them. For detailed information about installation and setup, see [Installation and Setup](#1.1). For a quick introduction to using the basic models, see [Quick Start Guide](#1.2).

## Repository Purpose

The vit-pytorch library aims to:

1. Implement the original Vision Transformer architecture as described in the paper "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale"
2. Provide various efficiency-focused and performance-optimized variants of ViT
3. Offer implementations of self-supervised learning methods for training Vision Transformers
4. Support specialized variants for different data types (1D sequences, videos, 3D data)

The repository makes it easy to experiment with transformer-based approaches for computer vision without needing to implement complex architectures from scratch.

Sources: [setup.py:6-21](), [README.md:50-56]()

## Core Architecture

```mermaid
graph TD
    subgraph "Vision Transformer Core Components"
        ViT["ViT
        Primary Vision Transformer"]
        SimpleViT["SimpleViT
        Simplified implementation"]
        
        subgraph "Common Components"
            PatchEmbed["Patch Embedding
            Convert image to tokens"]
            PosEmbed["Positional Embedding
            Add spatial information"]
            TransformerBlocks["Transformer Encoder Blocks
            Process token relationships"]
            ClassToken["CLS Token
            Special classification token"]
            MLP["MLP Head
            Classification layer"]
        end
        
        ViT --> PatchEmbed
        ViT --> PosEmbed
        ViT --> TransformerBlocks
        ViT --> ClassToken
        ViT --> MLP
        
        SimpleViT --> PatchEmbed
        SimpleViT --> PosEmbed
        SimpleViT --> TransformerBlocks
        SimpleViT --> MLP
        
        subgraph "Transformer Block"
            Attention["Multi-Head Self-Attention
            Relate tokens to each other"]
            FFN["Feed Forward Network
            Process individual tokens"]
            LayerNorm["Layer Normalization
            Stabilize training"]
            ResConn["Residual Connections
            Improve gradient flow"]
        end
        
        TransformerBlocks --> Attention
        TransformerBlocks --> FFN
        TransformerBlocks --> LayerNorm
        TransformerBlocks --> ResConn
    end
```

The core of the library is built around the Vision Transformer (ViT) implementation, which follows the original design of dividing images into patches, embedding these patches, adding positional embeddings, and processing them through transformer encoder blocks. 

The base ViT contains:
- Patch embedding layer to convert image patches to embedding vectors
- Positional embeddings to maintain spatial information 
- Transformer encoder blocks with multi-head self-attention
- Classification token (CLS) for aggregating image features
- MLP head for final classification

SimpleViT provides a streamlined implementation with improvements suggested in follow-up research, such as using global average pooling instead of a CLS token.

Sources: [README.md:117-123](), [vit_pytorch/__init__.py:1-3]()

## Repository Structure

```mermaid
flowchart TD
    subgraph "Package Organization"
        setup["setup.py
        Package definition"]
        init["__init__.py
        Main exports"]
        
        subgraph "Core Implementations"
            vit["vit.py
            Base Vision Transformer"]
            simple_vit["simple_vit.py
            Simplified Vision Transformer"]
        end
        
        subgraph "Model Variants"
            efficiency["Efficiency-Focused:
            navit.py, levit.py, mobile_vit.py"]
            performance["Performance-Focused:
            cait.py, deep_vit.py, xcit.py"]
            specialized["Specialized:
            cross_vit.py, pit.py, region_vit.py"]
            hybrid["Hybrid CNN-Transformer:
            cvt.py, t2t.py, cct.py, max_vit.py"]
        end
        
        subgraph "Training Methods"
            ssl["Self-Supervised Learning:
            mae.py, dino.py, mpp.py"]
            distill["Knowledge Distillation:
            distill.py"]
        end
        
        subgraph "Data Types"
            seq["Sequence Data:
            vit_1d.py"]
            video["Video Data:
            vivit.py"]
            vol["Volumetric Data:
            vit_3d.py"]
        end
        
        subgraph "Utilities"
            recorder["recorder.py
            Attention visualization"]
            extractor["extractor.py
            Feature extraction"]
        end
        
        setup --> init
        init --> vit
        init --> simple_vit
        init --> ssl
    end
```

The repository is structured as a PyTorch package, with the core functionality exposed through the `vit_pytorch` module. The main components include the base Vision Transformer implementations, various specialized variants, self-supervised learning methods, and utility functions.

Sources: [setup.py:1-42](), [vit_pytorch/__init__.py:1-6]()

## Model Taxonomy

The repository implements a diverse range of Vision Transformer variants which can be categorized based on their design principles:

| Category | Variants | Key Characteristics |
|----------|----------|---------------------|
| Core Models | ViT, SimpleViT | Standard Vision Transformer implementation |
| Efficiency-Focused | NaViT, LeViT, MobileViT | Optimized for inference speed and memory efficiency |
| Performance-Focused | CaiT, DeepViT, XCiT | Enhanced accuracy through architectural innovations |
| Multi-Scale | CrossViT, PiT, NesT | Processing at multiple resolutions for better feature hierarchy |
| Hybrid CNN-Transformer | CvT, CCT, T2T-ViT, MaxViT | Combining convolutional layers with transformer blocks |
| Special Data Types | ViT-1D, ViViT, ViT-3D | Adapted for sequences, videos, and volumetric data |

Each variant introduces specific architectural modifications to address different requirements such as computational efficiency, performance on small datasets, or specialized data types.

Sources: [README.md:3-49]()

## Training Approaches

```mermaid
flowchart TD
    subgraph "Training Methods"
        Standard["Standard Supervised Learning"]
        SSL["Self-Supervised Learning"]
        KD["Knowledge Distillation"]
        
        subgraph "Self-Supervised Techniques"
            MAE["Masked Autoencoder
            Reconstruct masked patches"]
            MPP["Masked Patch Prediction
            Predict content of masked patches"]
            DINO["DINO
            Self-distillation with no labels"]
            SimMIM["Simple Masked Image Modeling
            Linear projection for masked tokens"]
        end
        
        subgraph "Distillation Approach"
            DistillWrapper["DistillWrapper
            Teacher-student framework"]
            DistillableViT["DistillableViT
            Modified ViT for distillation"]
        end
        
        SSL --> MAE
        SSL --> MPP
        SSL --> DINO
        SSL --> SimMIM
        
        KD --> DistillWrapper
        KD --> DistillableViT
    end
```

The repository provides multiple approaches for training Vision Transformers:

1. **Self-Supervised Learning**: Techniques like Masked Autoencoder (MAE), Masked Patch Prediction (MPP), and DINO allow pretraining models without requiring labeled data.

2. **Knowledge Distillation**: The distillation framework enables knowledge transfer from larger teacher models to more compact student models.

3. **Standard Supervised Learning**: All models support conventional supervised training on labeled datasets.

These methods enable efficient pretraining and fine-tuning of Vision Transformers for various downstream tasks.

Sources: [vit_pytorch/__init__.py:4-6](), [vit_pytorch/mpp.py:1-176](), [vit_pytorch/dino.py:1-304](), [README.md:879-923](), [README.md:234-288]()

## Basic Usage Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ViT as "Vision Transformer"
    participant Encoder as "Transformer Encoder"
    participant Head as "Classification Head"
    
    User->>ViT: Initialize model with parameters
    Note over ViT: Configure image_size, patch_size, dim, depth, heads, etc.
    
    User->>ViT: Forward pass (img)
    ViT->>ViT: Convert image to patches
    ViT->>ViT: Embed patches
    ViT->>ViT: Add positional embeddings
    ViT->>Encoder: Process embeddings
    
    loop For each transformer block
        Encoder->>Encoder: Self-attention mechanism
        Encoder->>Encoder: Feed-forward network
    end
    
    Encoder->>ViT: Return processed tokens
    ViT->>Head: Pass features to MLP head
    Head->>User: Return class predictions
```

Using the library follows a straightforward pattern:

1. **Installation**: Install the package via pip
   ```bash
   pip install vit-pytorch
   ```

2. **Initialization**: Import and initialize the desired model
   ```python
   from vit_pytorch import ViT
   
   model = ViT(
       image_size = 256,
       patch_size = 32,
       num_classes = 1000,
       dim = 1024,
       depth = 6,
       heads = 8,
       mlp_dim = 2048
   )
   ```

3. **Forward Pass**: Process images through the model
   ```python
   import torch
   
   img = torch.randn(1, 3, 256, 256)
   predictions = model(img)  # Shape: (1, num_classes)
   ```

4. **Training/Inference**: Use standard PyTorch training loops and optimizers

The consistent API across different model variants makes it easy to experiment with different architectures while maintaining the same training pipeline.

Sources: [README.md:62-89](), [README.md:124-142]()

## Component Relationships

The library is designed with modularity and extensibility in mind. Most model variants extend or modify the core Vision Transformer architecture while maintaining compatible interfaces:

| Component | Relationship | Description |
|-----------|--------------|-------------|
| SimpleViT | Simplification of ViT | Removes CLS token, uses sinusoidal position embedding |
| DistillableViT | Extension of ViT | Adds distillation token for knowledge transfer |
| MAE, DINO, MPP | Use ViT as backbone | Wrap ViT for self-supervised pretraining |
| Specialized variants | Modification of ViT | Alter patch embedding, attention mechanism, or architecture |
| Analysis tools | Operate on ViT | Extract features or visualize attention patterns |

This organization allows researchers and practitioners to easily compare different approaches and build upon existing implementations for their specific use cases.

Sources: [README.md:50-56](), [vit_pytorch/__init__.py:1-6]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing and setting up the vit-pytorch package, which implements various Vision Transformer (ViT) architectures in PyTorch. For information on how to use the package after installation, see the [Quick Start Guide](#1.2).

## System Requirements

Before installing vit-pytorch, ensure your system meets the following requirements:

- Python 3.6 or higher
- CUDA-compatible GPU (recommended but not required)
- Sufficient disk space (~100MB for the package and dependencies)

## Installation Options

### Standard Installation with pip

The recommended method for installing vit-pytorch is using pip:

```bash
pip install vit-pytorch
```

This will install the latest stable version of the package along with all required dependencies.

Sources: [setup.py:6-8]()

### Installation from Source

For developers or users who need the latest features, you can install directly from the GitHub repository:

```bash
git clone https://github.com/lucidrains/vit-pytorch.git
cd vit-pytorch
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the code and have the changes take effect without reinstalling.

## Dependencies

vit-pytorch has the following dependencies, which are automatically installed when using pip:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| PyTorch    | 1.10            | Core deep learning framework |
| torchvision| -               | Image processing utilities |
| einops     | 0.7.0           | Tensor operations and reshaping |

Sources: [setup.py:22-26]()

## Installation Workflow

Below is a diagram illustrating the installation process and dependency management for vit-pytorch:

### Installation Flow Diagram

```mermaid
flowchart TD
    A["User"] -->|"pip install vit-pytorch"| B["PyPI Package Registry"]
    B --> C["vit-pytorch Package"]
    C --> D["Install Dependencies"]
    D --> E["torch>=1.10"]
    D --> F["torchvision"]
    D --> G["einops>=0.7.0"]
    E --> H["Complete Installation"]
    F --> H
    G --> H
    
    A -->|"git clone + install"| I["GitHub Repository"]
    I --> J["Development Installation"]
    J --> D
```

Sources: [setup.py:6-26]()

## Verifying Installation

After installation, you can verify that vit-pytorch was installed correctly by importing it in Python:

```python
import vit_pytorch
from vit_pytorch import ViT

# If no errors occur, the installation was successful
```

## Package Structure and Integration

The following diagram shows how vit-pytorch integrates with your project and its relationship with dependencies:

### Package Integration Diagram

```mermaid
graph TD
    subgraph "User Application"
        UserCode["User Code"] --> ImportViT["import vit_pytorch"]
        ImportViT --> InstantiateModel["model = ViT(...)"]
    end
    
    subgraph "vit_pytorch Package"
        ViTModule["vit_pytorch Module"]
        CoreModels["Core Models\n(ViT, SimpleViT, etc.)"]
        Variants["Model Variants"]
        TrainingMethods["Training Methods\n(MAE, DINO, etc.)"]
        Utils["Utilities"]
        
        ViTModule --> CoreModels
        ViTModule --> Variants
        ViTModule --> TrainingMethods
        ViTModule --> Utils
    end
    
    subgraph "Dependencies"
        PyTorch["torch>=1.10"]
        TorchVision["torchvision"]
        Einops["einops>=0.7.0"]
    end
    
    ImportViT --> ViTModule
    CoreModels --> PyTorch
    CoreModels --> Einops
    Variants --> PyTorch
    Variants --> Einops
    TrainingMethods --> PyTorch
    TrainingMethods --> TorchVision
```

Sources: [setup.py:6-26]()

## Troubleshooting

### Common Installation Issues

1. **PyTorch compatibility issues**:
   - Ensure you have the correct PyTorch version (≥1.10)
   - For GPU support, install PyTorch with CUDA support

2. **Version conflicts**:
   - If you encounter version conflicts with existing packages, consider using a virtual environment:
   ```bash
   python -m venv vit_env
   source vit_env/bin/activate  # On Windows: vit_env\Scripts\activate
   pip install vit-pytorch
   ```

3. **Import errors after installation**:
   - Verify that all dependencies were correctly installed
   - Try reinstalling with `pip install --force-reinstall vit-pytorch`

## For Developers

If you're contributing to vit-pytorch or running tests, additional setup is required:

```bash
pip install -e ".[dev]"  # Install development dependencies
pytest  # Run tests
```

The repository uses pytest for testing, with test requirements specified in setup.py.

Sources: [setup.py:27-34]()

## Next Steps

After successful installation, proceed to the [Quick Start Guide](#1.2) to learn how to use vit-pytorch to create and train Vision Transformer models.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_pytorch/recorder.py](vit_pytorch/recorder.py)
- [vit_pytorch/simple_vit.py](vit_pytorch/simple_vit.py)
- [vit_pytorch/vit.py](vit_pytorch/vit.py)

</details>



This guide provides a brief introduction to using the Vision Transformer (ViT) models available in the vit-pytorch repository. It covers basic installation, model initialization, and inference patterns. For more in-depth information about specific model variants and training techniques, please refer to the corresponding sections in this documentation.

## Introduction

Vision Transformer (ViT) is an architecture that applies the transformer model to image classification by dividing an image into patches and processing them as tokens, similar to how transformers process text. The vit-pytorch repository provides implementations of various Vision Transformer architectures in PyTorch.

```mermaid
flowchart LR
    subgraph "Basic ViT Usage Flow"
        A["Install package"] --> B["Import model"]
        B --> C["Initialize model"]
        C --> D["Forward pass"]
        D --> E["Get predictions"]
    end
```

Sources: [README.md:62-89]()

## Installation

You can install the vit-pytorch package using pip:

```bash
pip install vit-pytorch
```

Sources: [README.md:62-66]()

## Basic Usage

### Using the Core ViT Model

The core Vision Transformer implementation provides a flexible model with configurable parameters:

```python
import torch
from vit_pytorch import ViT

v = ViT(
    image_size = 256,        # Input image size
    patch_size = 32,         # Size of each patch
    num_classes = 1000,      # Number of output classes
    dim = 1024,              # Token dimension
    depth = 6,               # Number of transformer blocks
    heads = 16,              # Number of attention heads
    mlp_dim = 2048,          # Hidden dimension in feedforward layers
    dropout = 0.1,           # Dropout rate
    emb_dropout = 0.1        # Embedding dropout rate
)

# Create a batch of images (batch_size, channels, height, width)
img = torch.randn(1, 3, 256, 256)

# Get predictions
preds = v(img)  # Shape: (1, 1000)
```

Sources: [README.md:68-89](), [vit_pytorch/vit.py:83-127]()

### Using SimpleViT

SimpleViT is a streamlined implementation with some architectural simplifications that make it easier to train:

```python
import torch
from vit_pytorch import SimpleViT

v = SimpleViT(
    image_size = 256,        # Input image size
    patch_size = 32,         # Size of each patch
    num_classes = 1000,      # Number of output classes
    dim = 1024,              # Token dimension
    depth = 6,               # Number of transformer blocks
    heads = 16,              # Number of attention heads
    mlp_dim = 2048           # Hidden dimension in feedforward layers
)

img = torch.randn(1, 3, 256, 256)
preds = v(img)  # Shape: (1, 1000)
```

The SimpleViT model differs from the original ViT in several ways:
- Uses sinusoidal positional embeddings instead of learned embeddings
- Uses global average pooling instead of a CLS token
- Removes dropout for simplicity
- Uses a simpler architecture overall

Sources: [README.md:117-142](), [vit_pytorch/simple_vit.py:80-120]()

## Architecture Overview

The following diagram illustrates the core components and data flow in the Vision Transformer architecture:

```mermaid
flowchart TD
    subgraph "Vision Transformer Architecture"
        Input["Input Image"] --> Patches["Image Patches"]
        Patches --> PatchEmbedding["to_patch_embedding"]
        
        PatchEmbedding --> TokenSeq["Token Sequence"]
        
        subgraph "ViT"
            TokenSeq --> A["Add Positional Embeddings"]
            A --> B["Transformer Encoder"]
            B --> C["Pool (CLS or Mean)"]
            C --> D["MLP Head"]
        end
        
        D --> Output["Class Predictions"]
    end
```

Sources: [vit_pytorch/vit.py:83-127]()

## Component Mapping to Code

This diagram shows how the conceptual components of Vision Transformers map to specific classes and methods in the codebase:

```mermaid
flowchart TD
    subgraph "Code Entity Mapping"
        I["Image"] --> PE["to_patch_embedding\nnn.Sequential with Rearrange"]
        PE --> TS["Token Sequence"]
        
        TS --> POS["pos_embedding\nParameter or posemb_sincos_2d"]
        POS --> EMB["Embedded Sequence"]
        
        EMB --> TR["transformer\nTransformer class"]
        TR --> P["Pool\nCLS token or mean pooling"]
        P --> MH["mlp_head/linear_head\nnn.Linear"]
        MH --> OUT["Output Predictions"]
        
        subgraph "Transformer Module"
            A1["Attention\nAttention class"] --- FF1["FeedForward\nFeedForward class"]
            A2["Attention\nAttention class"] --- FF2["FeedForward\nFeedForward class"]
            AX["..."] --- FFX["..."]
        end
        
        TR --- Transformer
    end
```

Sources: [vit_pytorch/vit.py:13-82](), [vit_pytorch/simple_vit.py:25-78]()

## Key Parameters Table

The following table summarizes the key parameters for configuring Vision Transformer models:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `image_size` | Input image dimensions | 224, 256, 384 |
| `patch_size` | Size of each image patch | 16, 32 |
| `num_classes` | Number of output classes | Depends on dataset (e.g., 1000 for ImageNet) |
| `dim` | Dimension of token embeddings | 768, 1024 |
| `depth` | Number of transformer blocks | 6, 12 |
| `heads` | Number of attention heads | 8, 16 |
| `mlp_dim` | Hidden dimension in feedforward networks | 2048, 3072 |
| `pool` | Pooling type ("cls" or "mean") | "cls" for ViT, "mean" for SimpleViT |
| `channels` | Number of input image channels | 3 for RGB images |
| `dropout` | Dropout rate | 0.0 to 0.1 |

Sources: [vit_pytorch/vit.py:84](), [vit_pytorch/simple_vit.py:81]()

## Analyzing Attention Patterns

The repository includes a `Recorder` class to visualize and analyze attention patterns:

```python
import torch
from vit_pytorch import ViT, Recorder

v = ViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048
)

# Wrap the model with the Recorder
recorder = Recorder(v)

# Forward pass with recording
img = torch.randn(1, 3, 256, 256)
preds, attns = recorder(img)

# attns will contain the attention maps from all layers
# Shape: (batch_size, num_layers, heads, num_patches+1, num_patches+1)
```

Sources: [vit_pytorch/recorder.py:10-59]()

## Common Usage Patterns

### Training a Model

```python
import torch
from vit_pytorch import ViT

# Initialize model
model = ViT(
    image_size = 224,
    patch_size = 16,
    num_classes = 10,  # Adjust based on your dataset
    dim = 768,
    depth = 12,
    heads = 12,
    mlp_dim = 3072
)

# Setup optimizer
optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)

# Setup loss function
criterion = torch.nn.CrossEntropyLoss()

# Training loop (pseudo-code)
for epoch in range(num_epochs):
    for batch_idx, (images, labels) in enumerate(train_loader):
        # Forward pass
        outputs = model(images)
        
        # Calculate loss
        loss = criterion(outputs, labels)
        
        # Backward pass and optimize
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

### Inference

```python
import torch
from vit_pytorch import ViT
from torchvision import transforms
from PIL import Image

# Load model
model = ViT(
    image_size = 224,
    patch_size = 16,
    num_classes = 1000,
    dim = 768,
    depth = 12,
    heads = 12,
    mlp_dim = 3072
)
model.load_state_dict(torch.load('path/to/model.pth'))
model.eval()

# Preprocess image
transform = transforms.Compose([
    transforms.Resize(224),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Load and transform image
image = Image.open('path/to/image.jpg')
image = transform(image).unsqueeze(0)

# Get predictions
with torch.no_grad():
    outputs = model(image)
    _, predicted = torch.max(outputs, 1)
```

## Next Steps

Once you're comfortable with the basic Vision Transformer models, you can explore:

1. Different model variants such as CrossViT, CaiT, and others - see [ViT Variants](#3)
2. Self-supervised learning approaches - see [Self-Supervised Learning](#5.2)
3. Knowledge distillation techniques - see [Knowledge Distillation](#5.1)
4. Special purpose variants for different data types - see [Special Purpose Variants](#4)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_pytorch/recorder.py](vit_pytorch/recorder.py)
- [vit_pytorch/simple_vit.py](vit_pytorch/simple_vit.py)
- [vit_pytorch/vit.py](vit_pytorch/vit.py)

</details>



This document describes the fundamental architecture of the Vision Transformer (ViT) implementation in the vit-pytorch library. It explains the core components that make up the base Vision Transformer and how they work together to transform images into classification predictions. For specific variant implementations, see [ViT Variants](#3).

## Overview of Vision Transformer

Vision Transformer (ViT) adapts the transformer architecture, originally designed for natural language processing, to computer vision tasks. The core idea is to treat an image as a sequence of patches, similar to how text is treated as a sequence of tokens in NLP transformers.

```mermaid
flowchart TD
    subgraph "ViT Architecture"
        Input["Input Image"]
        Patches["Image Patches"]
        Embeddings["Patch Embeddings"]
        PosEmb["Positional Embeddings"]
        TransEnc["Transformer Encoder"]
        ClassHead["Classification Head"]
        Output["Class Probabilities"]
        
        Input --> Patches
        Patches --> Embeddings
        Embeddings --> PosEmb
        PosEmb --> TransEnc
        TransEnc --> ClassHead
        ClassHead --> Output
    end
```

Sources: [vit_pytorch/vit.py:83-127](), [README.md:50-56]()

## Core Components

### Patch Embedding

The first step in ViT is to divide the input image into fixed-size patches and linearly project them to obtain patch embeddings.

```mermaid
flowchart LR
    subgraph "Patch Embedding Process"
        RawImg["Raw Image\n(B, C, H, W)"]
        Reshape["Reshape to Patches\nRearrange(B, C, H, W) → B, (H/P × W/P), (P² × C)"]
        Norm1["LayerNorm"]
        Project["Linear Projection"]
        Norm2["LayerNorm"]
        PatchEmb["Patch Embeddings\nB, N, D"]
        
        RawImg --> Reshape
        Reshape --> Norm1
        Norm1 --> Project
        Project --> Norm2
        Norm2 --> PatchEmb
    end
```

In the standard ViT implementation:
- The image is divided into patches of size `patch_height × patch_width`
- Each patch is flattened and linearly projected to an embedding dimension `dim`
- The total number of patches is `(image_height // patch_height) × (image_width // patch_width)`

Sources: [vit_pytorch/vit.py:95-100](), [vit_pytorch/simple_vit.py:90-95]()

### Positional Embedding

To retain spatial information lost during patching, ViT adds positional embeddings to the patch embeddings.

There are two main approaches implemented:

1. **Learned positional embeddings** (in `ViT`): Random embeddings are initialized and learned during training
   ```python
   self.pos_embedding = nn.Parameter(torch.randn(1, num_patches + 1, dim))
   ```

2. **Sinusoidal positional embeddings** (in `SimpleViT`): Fixed embeddings based on sine and cosine functions
   ```python
   self.pos_embedding = posemb_sincos_2d(
       h = image_height // patch_height,
       w = image_width // patch_width,
       dim = dim,
   )
   ```

Sources: [vit_pytorch/vit.py:102](), [vit_pytorch/simple_vit.py:97-101]()

### CLS Token

The standard ViT adds a special classification token (CLS token) to the sequence of patch embeddings, which is used for final classification.

```mermaid
flowchart LR
    subgraph "Token Processing"
        PatchEmb["Patch Embeddings\nB, N, D"]
        CLSToken["CLS Token\n1, 1, D"]
        Concat["Concatenate"]
        TokenSeq["Token Sequence\nB, N+1, D"]
        
        PatchEmb --> Concat
        CLSToken --> Concat
        Concat --> TokenSeq
    end
```

SimpleViT eliminates the CLS token and uses mean pooling instead, which simplifies the architecture.

Sources: [vit_pytorch/vit.py:103, 117-118]()

### Transformer Encoder

The core of ViT is the transformer encoder, which consists of multiple layers of self-attention and feed-forward blocks.

```mermaid
flowchart TD
    subgraph "Transformer Encoder"
        Input["Input Tokens"]
        
        subgraph "Transformer Layer (×depth)"
            SelfAttn["Self-Attention"]
            FF["Feed-Forward"]
            
            SelfAttn --> |"+ Residual"| FF
        end
        
        FinalNorm["Layer Normalization"]
        Output["Output Tokens"]
        
        Input --> SelfAttn
        FF --> |"+ Residual"| FinalNorm
        FinalNorm --> Output
    end
```

Each transformer layer consists of:
1. **Multi-head self-attention**: Processes relationships between tokens
2. **Feed-forward network**: Transforms each token independently
3. **Residual connections**: Help gradient flow during training
4. **Layer normalization**: Stabilizes training

Sources: [vit_pytorch/vit.py:65-81](), [vit_pytorch/simple_vit.py:64-78]()

### Self-Attention Mechanism

The self-attention mechanism enables each token to attend to all other tokens, allowing the model to capture global dependencies across the image.

```mermaid
flowchart TD
    subgraph "Self-Attention"
        Input["Input (B, N, D)"]
        Norm["Layer Normalization"]
        QKV["Linear Projection to Q, K, V\n(B, N, 3×H×Dh)"]
        Split["Split and Reshape\nto B, H, N, Dh"]
        Attn["Compute Attention Weights\nQK^T / √Dh"]
        Softmax["Softmax"]
        WeightedV["Compute Weighted Values"]
        Reshape["Reshape to B, N, H×Dh"]
        Project["Linear Projection\n(B, N, D)"]
        Output["Output (B, N, D)"]
        
        Input --> Norm
        Norm --> QKV
        QKV --> Split
        Split --> Attn
        Attn --> Softmax
        Softmax --> WeightedV
        WeightedV --> Reshape
        Reshape --> Project
        Project --> Output
    end
```

Where:
- B = batch size
- N = number of tokens
- D = embedding dimension
- H = number of attention heads
- Dh = dimension per head

Sources: [vit_pytorch/vit.py:29-63](), [vit_pytorch/simple_vit.py:37-62]()

### Feed-Forward Network

The feed-forward network processes each token independently after the self-attention mechanism.

```mermaid
flowchart LR
    subgraph "Feed-Forward Network"
        Input["Input (B, N, D)"]
        Norm["Layer Normalization"]
        FC1["Linear (D → MLP_dim)"]
        GELU["GELU Activation"]
        Dropout1["Dropout (standard ViT only)"]
        FC2["Linear (MLP_dim → D)"]
        Dropout2["Dropout (standard ViT only)"]
        Output["Output (B, N, D)"]
        
        Input --> Norm
        Norm --> FC1
        FC1 --> GELU
        GELU --> Dropout1
        Dropout1 --> FC2
        FC2 --> Dropout2
        Dropout2 --> Output
    end
```

SimpleViT omits the dropout layers for simplicity.

Sources: [vit_pytorch/vit.py:14-27](), [vit_pytorch/simple_vit.py:25-35]()

### Classification Head

After processing through the transformer encoder, the final representation is used for classification:

1. In standard ViT: Either the CLS token or mean pooling of all tokens
2. In SimpleViT: Only mean pooling is used

This representation is then passed through a linear layer to produce class predictions.

```mermaid
flowchart LR
    subgraph "Classification Process"
        Tokens["Processed Tokens\nB, N, D"]
        Pooling{"Pooling Strategy"}
        CLS["CLS Token\nB, D"]
        Mean["Mean Pooling\nB, D"]
        ToLatent["Identity (to_latent)"]
        MLPHead["Linear Classifier"]
        Output["Class Probabilities\nB, num_classes"]
        
        Tokens --> Pooling
        Pooling -->|"pool=cls"| CLS
        Pooling -->|"pool=mean"| Mean
        CLS --> ToLatent
        Mean --> ToLatent
        ToLatent --> MLPHead
        MLPHead --> Output
    end
```

Sources: [vit_pytorch/vit.py:124-127](), [vit_pytorch/simple_vit.py:117-120]()

## Implementation Details

The repository provides two main implementations of the Vision Transformer:

### 1. Standard ViT

The standard implementation follows the original Vision Transformer paper and includes:
- Learned positional embeddings
- CLS token for classification
- Dropout in various parts of the network
- Option to choose between CLS token or mean pooling

Key parameters:
- `image_size`: Input image resolution
- `patch_size`: Size of each image patch
- `num_classes`: Number of output classes
- `dim`: Embedding dimension
- `depth`: Number of transformer layers
- `heads`: Number of attention heads
- `mlp_dim`: Hidden dimension in feed-forward network
- `pool`: Pooling strategy ('cls' or 'mean')
- `dropout` and `emb_dropout`: Dropout rates

Sources: [vit_pytorch/vit.py:83-127]()

### 2. SimpleViT

A simplified implementation based on the paper "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale" with updates that simplify the architecture:
- Sinusoidal positional embeddings instead of learned ones
- No CLS token (only mean pooling)
- No dropout
- Simplified structure overall

Sources: [vit_pytorch/simple_vit.py:80-120]()

## Analysis Tools

To analyze and understand the behavior of Vision Transformers, the repository includes a `Recorder` class that captures attention patterns during inference.

```mermaid
flowchart TD
    subgraph "Attention Analysis"
        ViT["Vision Transformer"]
        Recorder["Recorder Wrapper"]
        Hook["Forward Hook on\nAttention Modules"]
        
        Recorder -->|"wraps"| ViT
        Recorder -->|"registers"| Hook
        Hook -->|"records attention\npatterns"| Recorder
        
        Input["Input Image"] --> Recorder
        Recorder --> Output["Predictions"]
        Recorder --> Attn["Attention Maps"]
    end
```

The `Recorder` can:
- Wrap any ViT model
- Register hooks on attention modules
- Record attention patterns during forward pass
- Return both predictions and attention maps

Sources: [vit_pytorch/recorder.py:10-59]()

## From Core to Variants

The core Vision Transformer architecture described in this document serves as the foundation for various model variants implemented in the repository. These variants modify different aspects of the architecture to improve efficiency, performance, or adapt to specific use cases.

```mermaid
flowchart TD
    Core["Core ViT Architecture"]
    
    Core --> Efficient["Efficiency Variants"]
    Core --> Performance["Performance Variants"]
    Core --> DataTypes["Data Type Variants"]
    Core --> Hybrid["Hybrid CNN-Transformer"]
    
    Efficient --> SimpleViT["SimpleViT\n(Simplified implementation)"]
    Efficient --> NaViT["NaViT\n(Variable resolution)"]
    Efficient --> LeViT["LeViT\n(Lightweight)"]
    
    Performance --> DeepViT["DeepViT\n(Deeper networks)"]
    Performance --> CaiT["CaiT\n(Class-attention)"]
    
    DataTypes --> ViT1D["ViT-1D\n(For sequences)"]
    DataTypes --> ViT3D["ViT-3D\n(For 3D data)"]
    DataTypes --> ViViT["ViViT\n(For videos)"]
    
    Hybrid --> CvT["CvT\n(Convolutional transformer)"]
    Hybrid --> CCT["CCT\n(Convolutional context)"]
    Hybrid --> T2TViT["T2T-ViT\n(Token-to-token)"]
```

For more details on these variants, see [ViT Variants](#3).

Sources: [README.md:3-48]()

## Core Architecture Class Diagram

The following diagram shows the main classes and their relationships in the core ViT implementation:

```mermaid
classDiagram
    class ViT {
        +to_patch_embedding: Sequential
        +pos_embedding: Parameter
        +cls_token: Parameter
        +dropout: Dropout
        +transformer: Transformer
        +pool: str
        +to_latent: Identity
        +mlp_head: Linear
        +forward(img): tensor
    }
    
    class SimpleViT {
        +to_patch_embedding: Sequential
        +pos_embedding: tensor
        +transformer: Transformer
        +pool: str
        +to_latent: Identity
        +linear_head: Linear
        +forward(img): tensor
    }
    
    class Transformer {
        +norm: LayerNorm
        +layers: ModuleList
        +forward(x): tensor
    }
    
    class Attention {
        +heads: int
        +scale: float
        +norm: LayerNorm
        +attend: Softmax
        +dropout: Dropout
        +to_qkv: Linear
        +to_out: Sequential
        +forward(x): tensor
    }
    
    class FeedForward {
        +net: Sequential
        +forward(x): tensor
    }
    
    class Recorder {
        +vit: ViT
        +data: None
        +recordings: list
        +hooks: list
        +hook_registered: bool
        +ejected: bool
        +device: device
        +eject(): ViT
        +clear(): None
        +record(attn): None
        +forward(img): tuple
    }
    
    ViT --> Transformer
    SimpleViT --> Transformer
    Transformer --> Attention
    Transformer --> FeedForward
    Recorder --> ViT
```

Sources: [vit_pytorch/vit.py:83-127](), [vit_pytorch/simple_vit.py:80-120](), [vit_pytorch/recorder.py:10-59]()

## Table of Core Classes

| Class | File | Purpose |
|-------|------|---------|
| `ViT` | `vit_pytorch/vit.py` | Standard Vision Transformer implementation |
| `SimpleViT` | `vit_pytorch/simple_vit.py` | Simplified Vision Transformer implementation |
| `Transformer` | Both files | Stack of transformer layers (attention + feed-forward) |
| `Attention` | Both files | Multi-head self-attention mechanism |
| `FeedForward` | Both files | Feed-forward network for token transformation |
| `Recorder` | `vit_pytorch/recorder.py` | Tool for capturing attention patterns |

Sources: [vit_pytorch/vit.py](), [vit_pytorch/simple_vit.py](), [vit_pytorch/recorder.py]()

---

# Page: Vision Transformer (ViT)

# Vision Transformer (ViT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/efficient.py](vit_pytorch/efficient.py)
- [vit_pytorch/recorder.py](vit_pytorch/recorder.py)
- [vit_pytorch/vit.py](vit_pytorch/vit.py)

</details>



## Purpose and Scope

This document details the implementation of the original Vision Transformer (ViT) architecture within the vit-pytorch library. It covers the core components, architecture, and functionality of the base ViT model as described in the original "An Image is Worth 16x16 Words" paper. For simpler implementations of Vision Transformers, see [SimpleViT](#2.2). For analysis tools to inspect ViT models, see [Analysis Tools](#2.3).

## Overview

The Vision Transformer (ViT) adapts the transformer architecture, originally designed for natural language processing, to computer vision tasks. Unlike traditional convolutional neural networks (CNNs), ViT treats an image as a sequence of fixed-size patches, processes them through a transformer encoder, and uses the resulting representations for classification or other vision tasks.

```mermaid
flowchart TD
    subgraph "Vision Transformer Pipeline"
        direction LR
        A["Image Input"] --> B["Patch Embedding"]
        B --> C["Add Position Embeddings"]
        C --> D["Transformer Encoder"]
        D --> E["Classification Head"]
        E --> F["Output"]
    end
```

Sources: [vit_pytorch/vit.py:83-127]()

## Architecture Components

The ViT implementation in this library consists of several key components that work together to process images:

```mermaid
classDiagram
    class ViT {
        +image_size
        +patch_size
        +num_classes
        +dim
        +depth
        +heads
        +mlp_dim
        +forward(img)
    }
    class Transformer {
        +dim
        +depth
        +heads
        +mlp_dim
        +forward(x)
    }
    class Attention {
        +dim
        +heads
        +dim_head
        +forward(x)
    }
    class FeedForward {
        +dim
        +hidden_dim
        +forward(x)
    }
    
    ViT --> Transformer : contains
    Transformer --> Attention : contains
    Transformer --> FeedForward : contains
```

Sources: [vit_pytorch/vit.py:14-82]()

### Patch Embedding

The first step in ViT is to divide the input image into fixed-size patches and project them into a latent space:

1. The image is divided into non-overlapping patches (typically 16×16 pixels)
2. Each patch is flattened into a vector
3. A linear projection maps each patch vector to the model dimension
4. Layer normalization is applied before and after projection

```mermaid
flowchart LR
    subgraph "Patch Embedding"
        A["Image\n(b, c, h, w)"] --> B["Rearrange to Patches\n(b, n, p1×p2×c)"]
        B --> C["LayerNorm"]
        C --> D["Linear Projection\n(p1×p2×c → dim)"]
        D --> E["LayerNorm"]
        E --> F["Embedded Patches\n(b, n, dim)"]
    end
```

Sources: [vit_pytorch/vit.py:95-100]()

### Position Embedding and CLS Token

Since transformers don't inherently understand the spatial relationships between patches, positional information is added:

1. A learnable positional embedding is added to each patch embedding
2. A special classification token (CLS) is prepended to the sequence
3. This CLS token's final representation will be used for classification

```mermaid
flowchart LR
    A["Patch Embeddings\n(b, n, dim)"] --> B["Prepend CLS Token\n(b, n+1, dim)"]
    B --> C["Add Position Embeddings\n(b, n+1, dim)"]
    C --> D["Dropout"]
    D --> E["Final Sequence\n(b, n+1, dim)"]
```

Sources: [vit_pytorch/vit.py:102-104](), [vit_pytorch/vit.py:113-120]()

### Transformer Encoder

The sequence of patch embeddings is processed through a series of transformer encoder layers:

```mermaid
flowchart TD
    subgraph "Transformer Encoder"
        A["Input Sequence"] --> B["Attention Layer"]
        B --> C["Residual Connection"]
        C --> D["FeedForward Layer"]
        D --> E["Residual Connection"]
        E --> F["Next Layer or Output"]
    end
```

Each transformer layer consists of:
1. Multi-head self-attention
2. Residual connection
3. Feed-forward network
4. Another residual connection
5. Layer normalization at the end of the complete encoder

Sources: [vit_pytorch/vit.py:65-81]()

#### Multi-Head Attention

The attention mechanism allows each token to attend to all other tokens:

```mermaid
flowchart TD
    A["Input (b, n, dim)"] --> B["LayerNorm"]
    B --> C["Project to Q, K, V\n(Linear)"]
    C --> D["Split Heads\n(b, h, n, d)"]
    D --> E["Compute Attention Scores\n(Q·K^T/√d)"]
    E --> F["Softmax"]
    F --> G["Apply Attention to V"]
    G --> H["Combine Heads\n(b, n, dim)"]
    H --> I["Project to Output\n(Linear)"]
    I --> J["Dropout"]
```

Sources: [vit_pytorch/vit.py:29-63]()

#### Feed-Forward Network

Each feed-forward network consists of:
1. Layer normalization
2. First linear projection expanding the dimension
3. GELU activation
4. Dropout
5. Second linear projection reducing the dimension back
6. Final dropout

Sources: [vit_pytorch/vit.py:14-27]()

### Classification Head

After the transformer encoder processes the sequence, the model performs classification:

1. Extract the representation of the CLS token or calculate mean pooling across all tokens
2. Apply a linear layer to map to class logits

```mermaid
flowchart LR
    A["Transformer Output\n(b, n+1, dim)"] --> B{"Pool Type?"}
    B -- "cls" --> C["Extract CLS Token\n(b, dim)"]
    B -- "mean" --> D["Mean Pooling\n(b, dim)"]
    C --> E["Linear Projection\n(dim → num_classes)"]
    D --> E
    E --> F["Class Logits\n(b, num_classes)"]
```

Sources: [vit_pytorch/vit.py:124-127]()

## Implementation Details

### ViT Class

The main `ViT` class brings all components together:

```python
class ViT(nn.Module):
    def __init__(self, *, image_size, patch_size, num_classes, dim, depth, heads, mlp_dim, 
                 pool='cls', channels=3, dim_head=64, dropout=0., emb_dropout=0.):
        # ... initialization code
        
    def forward(self, img):
        # ... forward pass code
```

Key parameters:
- `image_size`: Input image dimensions (height, width)
- `patch_size`: Size of image patches to extract
- `num_classes`: Number of output classes
- `dim`: Embedding dimension
- `depth`: Number of transformer layers
- `heads`: Number of attention heads
- `mlp_dim`: Hidden dimension in feed-forward networks
- `pool`: Pooling type ('cls' or 'mean')

Sources: [vit_pytorch/vit.py:83-112]()

### Forward Pass

The forward pass of the ViT model follows these steps:

1. Convert the input image to patch embeddings
2. Prepend the CLS token
3. Add positional embeddings
4. Apply embedding dropout
5. Pass the sequence through the transformer encoder
6. Extract the CLS token or apply mean pooling
7. Project to class logits

Sources: [vit_pytorch/vit.py:113-127]()

## Efficient ViT Implementation

The library also includes an alternative, more flexible ViT implementation in `efficient.py`. This version allows passing in a custom transformer implementation:

```mermaid
classDiagram
    class EfficientViT {
        +image_size
        +patch_size
        +num_classes
        +dim
        +transformer
        +forward(img)
    }
    
    EfficientViT --> "CustomTransformer" : accepts
```

This enables greater flexibility in the transformer architecture while maintaining the same overall ViT structure.

Sources: [vit_pytorch/efficient.py:9-49]()

## Analysis Tools: Recorder

The `Recorder` class allows for capturing attention maps during the forward pass:

```mermaid
flowchart LR
    A["ViT Model"] --> B["Recorder Wrapper"]
    B -- "Forward Pass" --> C["Predictions"]
    B -- "Captures" --> D["Attention Maps"]
```

The recorder works by:
1. Finding all attention modules in the ViT transformer
2. Registering hooks to capture their outputs
3. Returning both predictions and attention maps during inference

This is useful for model interpretability and visualizing what the model attends to.

Sources: [vit_pytorch/recorder.py:10-59]()

## Usage Example

Below is a conceptual example of how to instantiate and use a ViT model:

```python
from vit_pytorch import ViT

# Create a ViT model
model = ViT(
    image_size = 256,        # Input image size
    patch_size = 16,         # Patch size
    num_classes = 1000,      # Number of classes
    dim = 768,               # Embedding dimension
    depth = 12,              # Number of transformer layers
    heads = 12,              # Number of attention heads
    mlp_dim = 3072,          # Hidden dimension in feed-forward networks
    dropout = 0.1,           # Dropout rate
    emb_dropout = 0.1        # Embedding dropout rate
)

# Forward pass
img = torch.randn(1, 3, 256, 256)  # Batch of 1 RGB image
preds = model(img)  # Shape: [1, 1000]
```

Sources: [vit_pytorch/vit.py:83-127]()

## Relationship to Other Components

The base ViT implementation serves as the foundation for many other variants in the repository:

```mermaid
flowchart TD
    ViT["Base ViT"] --> Efficient["Efficient Variants"]
    ViT --> MultiScale["Multi-Scale Variants"]
    ViT --> Convolutional["Convolutional Variants"]
    ViT --> Special["Special Purpose Variants"]
    
    Efficient --> LeViT["LeViT"]
    Efficient --> MobileViT["MobileViT"]
    
    MultiScale --> CrossViT["CrossViT"]
    MultiScale --> NesT["NesT"]
    
    Convolutional --> CvT["CvT"]
    Convolutional --> CCT["CCT"]
    
    Special --> ViT1D["ViT-1D"]
    Special --> ViViT["ViViT"]
    
    ViT --> Analysis["Analysis Tools"]
    Analysis --> Recorder["Recorder"]
```

The base ViT implementation provides the core architecture and functionality that is extended, modified, or specialized in other variants in the library.

Sources: [vit_pytorch/vit.py](), [vit_pytorch/recorder.py]()

---

# Page: SimpleViT

# SimpleViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/simple_vit.py](vit_pytorch/simple_vit.py)

</details>



## Purpose and Scope

SimpleViT is a streamlined implementation of the Vision Transformer (ViT) architecture that maintains the core functionality while simplifying several components. This document covers the SimpleViT implementation in the vit-pytorch library, focusing on its architecture, components, and usage. For information about the original Vision Transformer implementation, see [Vision Transformer (ViT)](#2.1).

## Overview

SimpleViT represents a more accessible version of Vision Transformers, designed with clarity and simplicity in mind. It processes images by:

1. Dividing input images into fixed-size patches
2. Embedding these patches into tokens
3. Adding sinusoidal positional embeddings (rather than learned ones)
4. Processing tokens through transformer encoder blocks
5. Applying mean pooling for classification (instead of using a special [CLS] token)

This implementation provides an excellent starting point for understanding Vision Transformers without the complexity of the full ViT model.

Sources: [vit_pytorch/simple_vit.py:80-120]()

## Architecture

### High-Level Architecture

```mermaid
flowchart LR
    subgraph "SimpleViT"
        direction TB
        Input["Input Image"] --> PatchEmbed["to_patch_embedding()"]
        PatchEmbed --> AddPos["Add Positional Embeddings"]
        AddPos --> Trans["transformer()"]
        Trans --> MeanPool["Mean Pooling"]
        MeanPool --> Linear["linear_head()"]
        Linear --> Output["Class Probabilities"]
    end
```

Sources: [vit_pytorch/simple_vit.py:80-120](), [vit_pytorch/simple_vit.py:110-120]()

### Detailed Component Diagram

```mermaid
flowchart TB
    subgraph "SimpleViT Architecture"
        direction TB
        img["Input Image (b, c, h, w)"] --> patches["Image Patches"]
        patches --> embeddings["Patch Embeddings"]
        pos["Sinusoidal Position Embeddings"] --> add["+ (Addition)"]
        embeddings --> add
        
        add --> transformer["Transformer Encoder"]
        
        subgraph "Transformer Encoder"
            direction TB
            for["For each layer in depth"]
            for --> attn["Multi-Head Attention + Residual"]
            attn --> ff["FeedForward + Residual"]
            ff --> norm["LayerNorm"]
        end
        
        transformer --> meanpool["Mean Pooling across patches"]
        meanpool --> latent["to_latent (Identity)"]
        latent --> head["Linear Classification Head"]
        head --> output["Output Class Probabilities"]
    end
```

Sources: [vit_pytorch/simple_vit.py:80-120]()

## Key Components

### Patch Embedding

The patch embedding process converts the input image into a sequence of embeddings:

```mermaid
flowchart LR
    subgraph "to_patch_embedding"
        direction LR
        img["Image\n(b, c, h, w)"] --> rearrange["Rearrange to Patches\n(b, h×w, p1×p2×c)"]
        rearrange --> norm1["LayerNorm"]
        norm1 --> linear["Linear Projection\n(to dimension 'd')"]
        linear --> norm2["LayerNorm"]
        norm2 --> embeddings["Patch Embeddings\n(b, h×w, d)"]
    end
```

The module:
1. Reshapes the image into a sequence of flattened patches
2. Normalizes the flattened patches
3. Projects them to the desired embedding dimension
4. Normalizes again

Sources: [vit_pytorch/simple_vit.py:90-95]()

### Positional Encoding

SimpleViT uses fixed sinusoidal positional embeddings instead of learned embeddings:

| Feature | SimpleViT | Standard ViT |
|---------|-----------|--------------|
| Type | Sinusoidal (fixed) | Learned |
| Implementation | `posemb_sincos_2d` | Learned parameter |
| Dimensionality | 2D-aware | 1D sequence |

The sinusoidal encoding provides spatial information about the relative positions of patches within the original image.

Sources: [vit_pytorch/simple_vit.py:12-21](), [vit_pytorch/simple_vit.py:97-101]()

### Transformer Encoder

The transformer encoder consists of multiple layers of:
- Multi-head self-attention
- Feed-forward networks
- Residual connections
- Layer normalization

Each layer is structured as:
```
x = Attention(LayerNorm(x)) + x  # Attention with pre-norm and residual
x = FeedForward(LayerNorm(x)) + x  # FeedForward with pre-norm and residual
```

With a final layer normalization applied at the end of all transformer layers.

Sources: [vit_pytorch/simple_vit.py:64-78]()

### Multi-Head Attention

The Attention class implements multi-head self-attention:

```mermaid
flowchart TB
    subgraph "Attention"
        direction TB
        input["Input (b, n, d)"] --> norm["LayerNorm"]
        norm --> qkv["Linear Projection to Q, K, V"]
        qkv --> split["Split into heads\n(b, h, n, d_h)"]
        split --> qk["Q·K^T / sqrt(d_h)"]
        qk --> softmax["Softmax (Attention Weights)"]
        softmax --> av["A·V"]
        av --> concat["Concatenate Heads"]
        concat --> proj["Linear Projection\n(to dimension 'd')"]
        proj --> output["Output (b, n, d)"]
    end
```

Sources: [vit_pytorch/simple_vit.py:37-62]()

### Feed-Forward Network

The feed-forward network consists of:
1. Layer normalization
2. First linear layer (dimension expansion)
3. GELU activation
4. Second linear layer (dimension reduction)

Sources: [vit_pytorch/simple_vit.py:25-35]()

### Classification Head

Unlike the standard ViT which uses a special [CLS] token for classification, SimpleViT applies mean pooling across all patch tokens, followed by a linear projection to the number of classes:

```mermaid
flowchart LR
    subgraph "Classification Process"
        direction LR
        tokens["Patch Tokens\n(b, n, d)"] --> mean["Mean Pooling\n(b, d)"]
        mean --> identity["to_latent (Identity)"]
        identity --> linear["Linear Head\n(d → num_classes)"]
        linear --> output["Class Logits\n(b, num_classes)"]
    end
```

Sources: [vit_pytorch/simple_vit.py:105-108](), [vit_pytorch/simple_vit.py:117-120]()

## Implementation Details

### Model Parameters

The SimpleViT constructor accepts the following parameters:

| Parameter | Description |
|-----------|-------------|
| image_size | Size of the input image (height, width) |
| patch_size | Size of each patch (height, width) |
| num_classes | Number of output classes |
| dim | Embedding dimension |
| depth | Number of transformer layers |
| heads | Number of attention heads |
| mlp_dim | Dimension of feed-forward network |
| channels | Number of input channels (default: 3) |
| dim_head | Dimension of each attention head (default: 64) |

Sources: [vit_pytorch/simple_vit.py:81-82]()

### Forward Pass

The forward pass of SimpleViT follows these steps:

1. Convert the input image to patch embeddings
2. Add positional embeddings
3. Process through the transformer
4. Apply mean pooling across patch dimension
5. Pass through the linear classification head

Sources: [vit_pytorch/simple_vit.py:110-120]()

## SimpleViT vs. Standard ViT

```mermaid
flowchart LR
    subgraph "Standard ViT"
        vit1["Input Image"] --> vit2["Patch + Position\nEmbedding"]
        vit2 --> vit3["Add CLS Token"]
        vit3 --> vit4["Transformer\nEncoder"]
        vit4 --> vit5["CLS Token\nRepresentation"]
        vit5 --> vit6["Classification\nHead"]
    end
    
    subgraph "SimpleViT"
        svit1["Input Image"] --> svit2["Patch Embedding\n+ Sinusoidal Position"]
        svit2 --> svit4["Transformer\nEncoder"]
        svit4 --> svit5["Mean Pooling\nAcross Patches"]
        svit5 --> svit6["Classification\nHead"]
    end
```

Key differences:

| Feature | SimpleViT | Standard ViT |
|---------|-----------|--------------|
| Positional Encoding | Fixed sinusoidal | Learned embeddings |
| Classification Strategy | Mean pooling | CLS token |
| Implementation | More streamlined | More complex |
| Layer Normalization | Pre-norm (before attention/MLP) | Post-norm in original paper |

Sources: [vit_pytorch/simple_vit.py:80-120]()

## Usage Example

To instantiate and use a SimpleViT model:

```python
from vit_pytorch import SimpleViT

# Create the model
model = SimpleViT(
    image_size = 256,
    patch_size = 16,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048
)

# Forward pass with a batch of images
batch_size = 4
img = torch.randn(batch_size, 3, 256, 256)  # [B, C, H, W]
logits = model(img)  # [B, num_classes]
```

Sources: [vit_pytorch/simple_vit.py:80-120]()

## Summary

SimpleViT provides a clean, accessible implementation of the Vision Transformer architecture. It maintains the core principles of the original ViT while simplifying several components, making it an excellent resource for learning and experimentation. Its key simplifications—using sinusoidal positional embeddings and mean pooling for classification—make it more straightforward to understand while still providing competitive performance for image classification tasks.

Sources: [vit_pytorch/simple_vit.py:80-120]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/vit_for_small_datasets.png](images/vit_for_small_datasets.png)
- [vit_pytorch/extractor.py](vit_pytorch/extractor.py)
- [vit_pytorch/vit_for_small_dataset.py](vit_pytorch/vit_for_small_dataset.py)

</details>



This document covers the analysis tools available in the vit-pytorch library for inspecting, debugging, and extracting information from Vision Transformer models. These tools allow researchers and practitioners to analyze model behavior, extract intermediate representations, and gain insights into how transformers process visual data.

## Overview

The vit-pytorch repository provides utilities to analyze trained Vision Transformer models. Currently, the primary analysis tool is the `Extractor` class, which allows users to extract intermediate layer representations from a trained model. This is particularly useful for feature extraction, transfer learning, and model behavior analysis.

### Role in the vit-pytorch Ecosystem

```mermaid
graph TD
    subgraph "vit-pytorch Ecosystem"
        A["Vision Transformer Models"] --> B["Training Methods"]
        A --> C["Analysis Tools"]
        C --> D["Extractor: Extract features from layers"]
        C --> E["Recorder: Capture attention maps (mentioned in docs)"]
    end
```

Sources: [vit_pytorch/extractor.py]()

## Extractor

The `Extractor` class is designed to wrap a trained Vision Transformer model and extract intermediate representations from specified layers during forward passes. This allows users to access and analyze the internal representations generated by the model.

### Architecture and Mechanism

```mermaid
graph TD
    A["User Code"] --> |"Initialize"| B["Extractor(vit, layer_name)"]
    B --> |"Wraps"| C["ViT Model"]
    A --> |"forward(images)"| B
    B --> |"_register_hook()"| B
    B --> |"vit(img)"| C
    C --> |"Forward Pass"| D["Specified Layer"]
    D --> |"_hook(inputs, output)"| B
    B --> |"Store in latents"| E["Extracted Representations"]
    B --> |"Return"| F["Predictions and/or Latents"]
```

The Extractor works by:
1. Wrapping a Vision Transformer model
2. Registering a forward hook on a specified layer
3. Capturing either the input or output of that layer during forward passes
4. Providing access to both the model's predictions and the extracted representations

Sources: [vit_pytorch/extractor.py:18-90]()

### Class Structure

```mermaid
graph TD
    subgraph "Extractor Class"
        A["__init__()"] --> B["Setup configuration & wrap ViT"]
        C["_hook()"] --> D["Capture layer output/input"]
        E["_register_hook()"] --> F["Register forward hook on specified layer"]
        G["eject()"] --> H["Remove hooks and return original ViT"]
        I["clear()"] --> J["Delete stored latents"]
        K["forward()"] --> L["Process image and extract features"]
    end
```

Sources: [vit_pytorch/extractor.py:18-90]()

### Configuration Options

The Extractor class offers several configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vit` | ViT model | required | The Vision Transformer model to extract from |
| `device` | str | None | Device to move extracted tensors to |
| `layer` | Module | None | Specific layer to extract from (overrides layer_name) |
| `layer_name` | str | 'transformer' | Name of the layer to extract from |
| `layer_save_input` | bool | False | Whether to save layer input instead of output |
| `return_embeddings_only` | bool | False | Whether to return only embeddings or both predictions and embeddings |
| `detach` | bool | True | Whether to detach extracted tensors from computation graph |

Sources: [vit_pytorch/extractor.py:19-27]()

### Key Methods

The Extractor class provides several methods for interaction:

- `_hook(_, inputs, output)`: Internal method that captures layer input/output during forward passes
- `_register_hook()`: Registers the hook on the specified layer
- `eject()`: Removes hooks and returns the original ViT model
- `clear()`: Deletes stored latent representations
- `forward(img, return_embeddings_only)`: Processes images and extracts representations

Sources: [vit_pytorch/extractor.py:46-90]()

### Extraction Workflow

```mermaid
sequenceDiagram
    participant User
    participant Extractor
    participant ViT
    participant Layer

    User->>Extractor: Create(vit, layer_name)
    Extractor->>ViT: Wrap model
    User->>Extractor: forward(images)
    Extractor->>Extractor: clear()
    Extractor->>ViT: forward(images)
    ViT->>Layer: process
    Layer-->>Extractor: hook captures output
    ViT-->>Extractor: return predictions
    Extractor-->>User: return predictions, latents
```

Sources: [vit_pytorch/extractor.py:72-90]()

## Usage Examples

### Basic Usage Pattern

```python
from vit_pytorch import ViT, Extractor

# Initialize a ViT model
model = ViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048
)

# Load pretrained weights (not shown)
# ...

# Create an extractor to extract from the transformer layer
extractor = Extractor(
    vit = model,
    layer_name = 'transformer'
)

# Forward pass with images
img = torch.randn(1, 3, 256, 256)
predictions, embeddings = extractor(img)

# Use embeddings for downstream tasks
# e.g., visualization, clustering, etc.
```

### Extracting from Different Layers

The Extractor can be configured to extract from different layers of the model by specifying either the `layer_name` or directly providing the `layer`:

```python
# Extract from a specific layer by name
extractor_1 = Extractor(
    model,
    layer_name = 'mlp_head'
)

# Extract from a specific layer by direct reference
specific_layer = model.transformer.layers[3]
extractor_2 = Extractor(
    model,
    layer = specific_layer
)
```

### Getting Only Embeddings

For tasks that only require the embeddings and not the model predictions:

```python
# Configure to return only embeddings
extractor = Extractor(
    model,
    return_embeddings_only = True
)

# Get only embeddings
embeddings = extractor(images)
```

Or for a one-time extraction:

```python
predictions, embeddings = extractor(images, return_embeddings_only=False)
embeddings_only = extractor(images, return_embeddings_only=True)
```

### Ejecting the Original Model

After analysis, you can retrieve the original model without hooks:

```python
extractor = Extractor(model)
# Use extractor for analysis
# ...
# Get back the original model without hooks
original_model = extractor.eject()
```

Sources: [vit_pytorch/extractor.py:61-66]()

## Applications of Extracted Features

The intermediate representations extracted using the Extractor can be used for various purposes:

1. **Feature Visualization**: Visualize what different layers of the model have learned
2. **Transfer Learning**: Use extracted features for downstream tasks
3. **Dimensionality Reduction**: Apply techniques like PCA or t-SNE to visualize the feature space
4. **Similarity Search**: Calculate similarity between images in the feature space
5. **Model Debugging**: Analyze how features evolve through the network

## Other Analysis Tools

While not covered in detail in this document, the vit-pytorch ecosystem also mentions a "Recorder" tool designed for capturing attention maps from Vision Transformer models, which can be useful for visualizing what parts of an image the model is attending to.

---

# Page: ViT Variants

# ViT Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_pytorch/__init__.py](vit_pytorch/__init__.py)
- [vit_pytorch/dino.py](vit_pytorch/dino.py)
- [vit_pytorch/mpp.py](vit_pytorch/mpp.py)

</details>



## Purpose and Scope

This page documents the diverse Vision Transformer (ViT) architectural variants implemented in the vit-pytorch repository. These variants introduce modifications to the original ViT architecture to address various challenges including computational efficiency, multi-scale feature learning, and specialized use cases. For information about self-supervised learning techniques with ViTs, see [Training Techniques](#5). For details about the core ViT architecture, see [Core Architecture](#2).

## Overview of ViT Variants

The vit-pytorch library implements numerous Vision Transformer variants, each with specific architectural modifications to address different requirements. These variants can be categorized based on their primary focus or architectural modifications.

```mermaid
flowchart TD
    ViT["Base Vision Transformer"] --> Efficiency["Efficiency-Focused<br/>Variants"]
    ViT --> MultiScale["Multi-Scale<br/>Variants"]
    ViT --> ConvHybrid["Convolutional<br/>Hybrid Variants"]
    ViT --> Attention["Attention<br/>Mechanism Variants"]
    ViT --> Specialized["Specialized<br/>Architectures"]
    ViT --> DataTypes["Data Type<br/>Variants"]
    
    Efficiency --> SimpleViT["SimpleViT<br/>Simplified architecture"]
    Efficiency --> NaViT["NaViT<br/>Variable resolution"]
    Efficiency --> LeViT["LeViT<br/>Fast inference"]
    Efficiency --> MobileViT["MobileViT<br/>Mobile-friendly"]
    
    MultiScale --> CrossViT["CrossViT<br/>Dual-branch processing"]
    MultiScale --> NesT["NesT<br/>Hierarchical aggregation"]
    MultiScale --> PiT["PiT<br/>Progressive downsampling"]
    
    ConvHybrid --> CvT["CvT<br/>Conv projections for Q,K,V"]
    ConvHybrid --> CCT["CCT<br/>Conv tokenization"]
    ConvHybrid --> T2TViT["T2T-ViT<br/>Token-to-token"]
    ConvHybrid --> MaxViT["MaxViT<br/>MBConv + axial attention"]
    
    Attention --> DeepViT["DeepViT<br/>Re-attention"]
    Attention --> CaiT["CaiT<br/>Class-attention"]
    Attention --> XCiT["XCiT<br/>Cross-covariance attention"]
    
    Specialized --> RegionViT["RegionViT<br/>Local-regional tokens"]
    Specialized --> ScalableViT["ScalableViT<br/>SSA + IWSA"]
    Specialized --> SepViT["SepViT<br/>Depthwise-pointwise attn"]
    Specialized --> TwinsSVT["Twins SVT<br/>Local + global attention"]
    
    DataTypes --> ViT1D["ViT-1D<br/>For sequences"]
    DataTypes --> ViT3D["ViT-3D<br/>For volumetric data"]
    DataTypes --> ViViT["ViViT<br/>For video"]
```

Sources: [README.md:5-48]()

## Efficiency-Focused Variants

These variants aim to reduce computational requirements or improve inference speed while maintaining competitive performance.

### SimpleViT

SimpleViT proposes simplifications to the original ViT that enable faster training and better performance. Key changes include:

- 2D sinusoidal positional embeddings (rather than learned)
- Global average pooling instead of CLS token
- No dropout
- Simple linear projection head instead of MLP

```python
from vit_pytorch import SimpleViT

v = SimpleViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048
)
```

Sources: [README.md:117-142]()

### NaViT

NaViT (Neighborhood Attention Vision Transformer) leverages the flexibility of attention mechanisms to process images of multiple resolutions in a single batch. This allows for much faster training and improved accuracies.

Key features:
- Processes variable-sized inputs in a single batch
- Uses factorized 2D positional encodings
- Implements token dropping to reduce computation
- Employs query-key normalization for stable training

```mermaid
graph TB
    subgraph "NaViT Architecture"
        Input["Input Images<br/>(Variable Resolutions)"] --> Tokenize["Tokenize<br/>Images to Patches"]
        Tokenize --> PosEmbed["Add Factorized<br/>2D Position Encodings"]
        PosEmbed --> OptionalTokenDrop["Optional<br/>Token Dropout"]
        OptionalTokenDrop --> TransformerBlocks["Transformer Blocks<br/>with QK Normalization"]
        TransformerBlocks --> AvgPool["Global<br/>Average Pooling"]
        AvgPool --> Classification["Classification<br/>Head"]
    end
```

Sources: [README.md:144-231]()

### LeViT

LeViT is designed specifically for fast inference, making several modifications to the original ViT:

1. Convolutional embedding instead of patch-wise projection
2. Downsampling in stages (similar to CNNs)
3. Extra non-linearity in attention
4. 2D relative positional biases instead of absolute positional embeddings
5. BatchNorm in place of LayerNorm

```python
from vit_pytorch.levit import LeViT

levit = LeViT(
    image_size = 224,
    num_classes = 1000,
    stages = 3,
    dim = (256, 384, 512),
    depth = 4,
    heads = (4, 6, 8),
    mlp_mult = 2,
    dropout = 0.1
)
```

Sources: [README.md:496-522]()

### MobileViT

MobileViT is designed for mobile devices, combining the benefits of CNNs (local processing) and transformers (global reasoning):

- Light-weight architecture suitable for resource-constrained devices
- Uses mobile inverted bottleneck convolution blocks
- Integrates transformer modules for global feature extraction
- Maintains a balance between accuracy and computational efficiency

```python
from vit_pytorch.mobile_vit import MobileViT

mbvit_xs = MobileViT(
    image_size = (256, 256),
    dims = [96, 120, 144],
    channels = [16, 32, 48, 48, 64, 64, 80, 80, 96, 96, 384],
    num_classes = 1000
)
```

Sources: [README.md:783-807]()

## Multi-Scale Processing Variants

These variants handle multi-scale features, allowing them to better capture both fine-grained details and global context.

### CrossViT

CrossViT uses dual-branch transformers to process images at different scales simultaneously:

```mermaid
graph TB
    Image["Input Image"] --> Split["Split to Patches"]
    Split --> SmallPatches["Small Patches<br/>(high resolution)"]
    Split --> LargePatches["Large Patches<br/>(low resolution)"]
    
    SmallPatches --> SmallEncoder["Small-Patch<br/>Encoder"]
    LargePatches --> LargeEncoder["Large-Patch<br/>Encoder"]
    
    SmallEncoder --> CrossAttention["Cross<br/>Attention"]
    LargeEncoder --> CrossAttention
    
    CrossAttention --> Fusion["Feature<br/>Fusion"]
    Fusion --> Classification["Classification<br/>Head"]
```

- Processes images at two different scales with separate transformer branches
- Uses cross-attention to fuse multi-scale features
- Better captures both fine-grained details and global contexts

```python
from vit_pytorch.cross_vit import CrossViT

v = CrossViT(
    image_size = 256,
    num_classes = 1000,
    depth = 4,
    sm_dim = 192,
    sm_patch_size = 16,
    sm_enc_depth = 2,
    sm_enc_heads = 8,
    sm_enc_mlp_dim = 2048,
    lg_dim = 384,
    lg_patch_size = 64,
    lg_enc_depth = 3,
    lg_enc_heads = 8,
    lg_enc_mlp_dim = 2048,
    cross_attn_depth = 2,
    cross_attn_heads = 8
)
```

Sources: [README.md:432-465]()

### NesT

NesT (Nested Transformer) processes images in hierarchical stages, with attention operating within local blocks that aggregate as the hierarchy progresses:

- Divides the image into local blocks that form a hierarchical structure
- Performs self-attention within tokens of local blocks only
- Uses convolution and max pooling for aggregation across block boundaries
- Creates a hierarchical feature representation similar to CNNs

```python
from vit_pytorch.nest import NesT

nest = NesT(
    image_size = 224,
    patch_size = 4,
    dim = 96,
    heads = 3,
    num_hierarchies = 3,
    block_repeats = (2, 2, 8),
    num_classes = 1000
)
```

Sources: [README.md:756-782]()

### PiT

PiT (Pooling Vision Transformer) introduces downsampling of tokens through a pooling procedure:

- Uses depth-wise convolutions for token pooling
- Progressively reduces spatial dimensions while increasing channel dimensions
- Creates a hierarchical feature representation
- Reduces computational complexity for deeper layers

```python
from vit_pytorch.pit import PiT

v = PiT(
    image_size = 224,
    patch_size = 14,
    dim = 256,
    num_classes = 1000,
    depth = (3, 3, 3),
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1
)
```

Sources: [README.md:467-494]()

## Convolutional Hybrid Variants

These variants integrate convolutional operations with transformer architectures to combine the benefits of both approaches.

### CvT

Convolutional Vision Transformer (CvT) introduces convolutions in several places:

```mermaid
graph TB
    subgraph "CvT Architecture"
        Image["Input Image"] --> ConvEmbed["Convolutional<br/>Embedding"]
        ConvEmbed --> Stage1["Stage 1<br/>Conv-Transformer"]
        Stage1 --> Stage2["Stage 2<br/>Conv-Transformer"]
        Stage2 --> Stage3["Stage 3<br/>Conv-Transformer"]
        Stage3 --> AvgPool["Global<br/>Average Pooling"]
        AvgPool --> Classification["Classification<br/>Head"]
        
        subgraph "Each Stage"
            ConvProj["Convolutional<br/>Projection"]
            ConvQKV["Conv Projection<br/>for Q, K, V"]
            Attention["Multi-Head<br/>Attention"]
            FFN["Feed-Forward<br/>Network"]
            ConvProj --> ConvQKV
            ConvQKV --> Attention
            Attention --> FFN
        end
    end
```

- Convolutional token embedding
- Convolutional projection for queries, keys, and values
- Progressive reduction of spatial resolution across stages
- Introduces inductive biases of CNNs while maintaining the global processing of transformers

```python
from vit_pytorch.cvt import CvT

v = CvT(
    num_classes = 1000,
    s1_emb_dim = 64,
    s1_emb_kernel = 7,
    s1_emb_stride = 4,
    s1_proj_kernel = 3,
    s1_kv_proj_stride = 2,
    s1_heads = 1,
    s1_depth = 1,
    s1_mlp_mult = 4,
    s2_emb_dim = 192,
    # ... and similar parameters for stages 2 and 3
)
```

Sources: [README.md:523-566]()

### CCT

Compact Convolutional Transformer (CCT) replaces the standard patching with convolutional tokenization:

- Uses a sequence of convolution layers instead of patch embedding
- Performs sequence pooling for token aggregation
- Achieves high accuracy with a low number of parameters
- Particularly suitable for smaller datasets

```python
from vit_pytorch.cct import CCT

cct = CCT(
    img_size = (224, 448),
    embedding_dim = 384,
    n_conv_layers = 2,
    kernel_size = 7,
    stride = 2,
    padding = 3,
    pooling_kernel_size = 3,
    pooling_stride = 2,
    pooling_padding = 1,
    num_layers = 14,
    num_heads = 6,
    mlp_ratio = 3.,
    num_classes = 1000,
    positional_embedding = 'learnable'
)
```

Sources: [README.md:373-431]()

### T2T-ViT

Token-to-Token ViT progressively tokenizes the image through a series of transformations:

- Performs overlapped patching through iterative unfolding
- Creates tokens that contain overlapping image information
- Captures local structure more effectively than standard patching
- Maintains better image information through the tokenization process

```python
from vit_pytorch.t2t import T2TViT

v = T2TViT(
    dim = 512,
    image_size = 224,
    depth = 5,
    heads = 8,
    mlp_dim = 512,
    num_classes = 1000,
    t2t_layers = ((7, 4), (3, 2), (3, 2))  # tuples of the kernel size and stride
)
```

Sources: [README.md:348-372]()

### MaxViT

MaxViT combines MBConv (from mobile networks) with block/grid axial sparse attention:

- Uses MBConv blocks from efficient CNN architectures
- Applies block-like and grid-like attention mechanisms
- Processes features in a multi-axis fashion
- Suitable for both classification and generative models

```python
from vit_pytorch.max_vit import MaxViT

v = MaxViT(
    num_classes = 1000,
    dim_conv_stem = 64,
    dim = 96,
    dim_head = 32,
    depth = (2, 2, 5, 2),
    window_size = 7,
    mbconv_expansion_rate = 4,
    mbconv_shrinkage_rate = 0.25,
    dropout = 0.1
)
```

Sources: [README.md:724-754]()

## Attention Mechanism Variants

These variants modify the standard self-attention mechanism to improve performance, efficiency, or depth scaling.

### DeepViT

DeepViT addresses the problem of attention collapse in deep ViT models:

- Introduces Re-attention, which mixes attention of each head post-softmax
- Enables better scaling to greater depths (beyond 12 layers)
- Improves gradient flow and feature diversity in deep networks
- Similar in concept to "Talking Heads" attention from NLP

```python
from vit_pytorch.deepvit import DeepViT

v = DeepViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1
)
```

Sources: [README.md:290-315]()

### CaiT

Class-Attention in Image Transformers (CaiT) improves training at greater depths:

```mermaid
graph TB
    subgraph "CaiT Architecture"
        Image["Input Image"] --> PatchEmbed["Patch<br/>Embedding"]
        PatchEmbed --> SelfAttention["Self-Attention<br/>Layers"]
        SelfAttention --> ClassAttention["Class Attention<br/>Layers"]
        ClassAttention --> Classification["Classification<br/>Head"]
        
        subgraph "Improvements"
            LayerScale["Layer Scale<br/>(Per-channel multiplier)"]
            TalkingHeads["Talking Heads<br/>Attention"]
            ClassAttentionMech["Class Token only<br/>attends to patches<br/>in final layers"]
        end
    end
```

Key modifications:
- Adds per-channel multiplication for residual connections (LayerScale)
- Separates self-attention for patches from class token attention
- Patch tokens attend to each other first, then class token attends to patches
- Incorporates Talking Heads attention for improved feature representation

```python
from vit_pytorch.cait import CaiT

v = CaiT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 12,          # depth of transformer for patch to patch attention
    cls_depth = 2,       # depth of cross attention of CLS tokens to patch
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1,
    layer_dropout = 0.05  # randomly dropout 5% of the layers
)
```

Sources: [README.md:317-346]()

### XCiT

Cross-Covariance attention in Image Transformers (XCiT) modifies the attention mechanism:

- Performs attention across the feature dimension instead of the spatial dimension
- Transposes queries, keys, and values before applying attention
- Uses cosine similarity attention with learned temperature
- Acts like a dynamic 1x1 convolution with a kernel defined by spatial correlations

```python
from vit_pytorch.xcit import XCiT

v = XCiT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 12,
    cls_depth = 2,
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1,
    layer_dropout = 0.05,
    local_patch_kernel_size = 3
)
```

Sources: [README.md:808-839]()

## Specialized Architectures

These architectures propose more unique modifications to the ViT design for specific use cases or improved performance.

### RegionViT

RegionViT divides the feature map into local regions with dedicated regional tokens:

- Each local region has its own tokens that attend to each other
- Each region also has a regional token that attends to its local tokens
- Regional tokens attend to other regional tokens for global context
- Creates a hierarchical attention structure that balances local and global processing

```python
from vit_pytorch.regionvit import RegionViT

model = RegionViT(
    dim = (64, 128, 256, 512),      # dimensions at each stage
    depth = (2, 2, 8, 2),           # depth at each stage
    window_size = 7,                # window size for local attention
    num_classes = 1000,
    tokenize_local_3_conv = False,  # whether to use 3 layer conv for local tokens
    use_peg = False                 # positional encoding generator
)
```

Sources: [README.md:609-637]()

### ScalableViT

ScalableViT proposes two key modules:

1. Scalable Self Attention (SSA) - Reduces computation by reducing key/value feature maps
2. Interactive Windowed Self Attention (IWSA) - Performs self-attention within local windows with a residual connection through a convolutional layer

```python
from vit_pytorch.scalable_vit import ScalableViT

model = ScalableViT(
    num_classes = 1000,
    dim = 64,                      # starting dimension
    heads = (2, 4, 8, 16),         # heads at each stage
    depth = (2, 2, 20, 2),         # transformer blocks at each stage
    ssa_dim_key = (40, 40, 40, 32),  # dimension for SSA queries/keys
    reduction_factor = (8, 4, 2, 1),  # downsampling factors
    window_size = (64, 32, None, None)  # window sizes for IWSA
)
```

Sources: [README.md:638-694]()

### SepViT

SepViT introduces a depthwise-pointwise self-attention layer inspired by depthwise-separable convolutions:

- Separates self-attention into depthwise and pointwise operations
- Reuses feature maps from depthwise attention as values for pointwise attention
- Reduces computational requirements while maintaining performance
- Offers a more efficient attention mechanism

```python
from vit_pytorch.sep_vit import SepViT

v = SepViT(
    num_classes = 1000,
    dim = 32,              # dimensions of first stage
    dim_head = 32,         # attention head dimension
    heads = (1, 2, 4, 8),  # heads per stage
    depth = (1, 2, 6, 2),  # blocks per stage
    window_size = 7        # window size for attention
)
```

Sources: [README.md:696-723]()

### Twins SVT

Twins SVT combines local and global attention with position encoding generators:

- Uses locally-grouped self-attention for efficient local processing
- Employs global sub-sampled attention for global context
- Integrates a position encoding generator instead of fixed positional embeddings
- Uses global average pooling instead of class tokens

```python
from vit_pytorch.twins_svt import TwinsSVT

model = TwinsSVT(
    num_classes = 1000,
    s1_emb_dim = 64,          # stage 1 embedding dimension
    s1_patch_size = 4,        # stage 1 patch size
    s1_local_patch_size = 7,  # stage 1 local attention patch size
    s1_global_k = 7,          # stage 1 global attention reduction factor
    s1_depth = 1,             # stage 1 depth
    # ... similar parameters for stages 2-4
)
```

Sources: [README.md:568-607]()

## Data Type Variants

These variants adapt the Vision Transformer architecture to different types of data.

### 1D Vision Transformer

1D Vision Transformer adapts the ViT architecture for sequence data:

- Processes 1D sequences instead of 2D images
- Maintains the core transformer architecture
- Suitable for time-series data, audio, or other sequential data
- Adjusts positional embeddings for 1D sequences

### 3D Vision Transformer

3D Vision Transformer extends ViT to volumetric data:

```mermaid
graph TB
    subgraph "3D ViT Architecture"
        Input["3D Input<br/>(e.g., video, medical)"] --> Patches["3D Patch<br/>Embedding"]
        Patches --> PosEmbed["3D Positional<br/>Embedding"]
        PosEmbed --> Transformer["Transformer<br/>Encoder"]
        Transformer --> Classification["Classification<br/>Head"]
    end
```

- Processes volumetric data like video or medical imaging
- Extends patching to three dimensions
- Adapts positional embeddings to account for the additional dimension
- Maintains the same transformer architecture

```python
from vit_pytorch.vit_3d import ViT

v = ViT(
    image_size = 128,          # spatial dimensions
    frames = 16,               # temporal dimension
    image_patch_size = 16,     # spatial patch size
    frame_patch_size = 2,      # temporal patch size
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 8,
    mlp_dim = 2048
)
```

Sources: [README.md:1134-1186]()

### ViViT

Video Vision Transformer (ViViT) specializes in processing video data:

- Offers different variants for factorizing attention across space and time
- Factorized encoder: spatial transformer followed by temporal transformer
- Factorized self-attention: alternating spatial and temporal attention layers
- Efficiently processes spatio-temporal data

```python
from vit_pytorch.vivit import ViT

v = ViT(
    image_size = 128,
    frames = 16,
    image_patch_size = 16,
    frame_patch_size = 2,
    num_classes = 1000,
    dim = 1024,
    spatial_depth = 6,      # depth of spatial transformer
    temporal_depth = 6,     # depth of temporal transformer
    heads = 8,
    mlp_dim = 2048,
    variant = 'factorized_encoder'  # or 'factorized_self_attention'
)
```

Sources: [README.md:1217-1245]()

## Conclusion

The vit-pytorch repository provides a rich ecosystem of Vision Transformer variants addressing different requirements and use cases. Each variant makes specific architectural modifications to the base ViT design to improve efficiency, capture multi-scale features, integrate convolutions, or handle different data types.

These implementations allow researchers and practitioners to experiment with different transformer architectures for computer vision tasks, facilitating both research and practical applications of Vision Transformers.

---

# Page: Multi-Scale Transformers

# Multi-Scale Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cats_and_dogs.ipynb](examples/cats_and_dogs.ipynb)
- [images/nest.png](images/nest.png)
- [vit_pytorch/cross_vit.py](vit_pytorch/cross_vit.py)
- [vit_pytorch/mobile_vit.py](vit_pytorch/mobile_vit.py)
- [vit_pytorch/nest.py](vit_pytorch/nest.py)
- [vit_pytorch/pit.py](vit_pytorch/pit.py)

</details>



## Purpose and Scope

This document covers the implementation of Multi-Scale Vision Transformers in the `vit-pytorch` library. Multi-scale transformers process visual information at different scales or resolutions, allowing the model to capture both fine-grained details and broader contextual information. This page focuses specifically on architectural variants that incorporate multi-scale processing, including CrossViT, NesT (Nested Transformer), and PiT (Pooling Vision Transformer).

For information about convolutional transformer variants, see [Convolutional Transformers](#3.2).

## What Are Multi-Scale Transformers?

Multi-scale transformers extend the standard Vision Transformer (ViT) architecture by incorporating mechanisms to process images at multiple resolutions or scales. While the original ViT processes all image patches at a single scale, multi-scale approaches allow the model to:

1. Capture both local fine-grained details and global context
2. Improve computational efficiency through hierarchical processing
3. Create more powerful feature representations by combining information across scales

### Multi-Scale Processing Patterns

The `vit-pytorch` library implements three main patterns for multi-scale processing:

```mermaid
flowchart TD
    subgraph "Multi-Scale Transformer Patterns"
        direction LR
        A["Parallel Branches<br/>(CrossViT)"] --> D["Feature Fusion"]
        B["Hierarchical Processing<br/>(NesT)"] --> D
        C["Progressive Downsampling<br/>(PiT)"] --> D
    end

    subgraph "Benefits"
        direction TB
        D --> E["Multi-Scale Feature<br/>Representation"]
        E --> F["Improved Performance<br/>on Various Tasks"]
    end
```

Sources: [vit_pytorch/cross_vit.py](), [vit_pytorch/nest.py](), [vit_pytorch/pit.py]()

## CrossViT: Parallel Multi-Scale Processing

CrossViT utilizes a dual-branch transformer architecture, where each branch processes the input image at a different patch size (scale). This allows the model to capture both fine details (with smaller patches) and global context (with larger patches).

```mermaid
flowchart TD
    Input["Input Image"] --> SmallPatches["Small Patch Embedding<br/>(Fine Details)"]
    Input --> LargePatches["Large Patch Embedding<br/>(Global Context)"]
    
    SmallPatches --> SmallCLS["Small CLS Token"]
    LargePatches --> LargeCLS["Large CLS Token"]
    
    SmallCLS --> SmallTrans["Small-Scale Transformer"]
    LargeCLS --> LargeTrans["Large-Scale Transformer"]
    
    SmallTrans --> Cross["Cross-Transformer<br/>Exchange Information"]
    LargeTrans --> Cross
    
    Cross --> SmallHead["Small-Scale MLP Head"]
    Cross --> LargeHead["Large-Scale MLP Head"]
    
    SmallHead --> Output["Output Logits<br/>(Sum of both branches)"]
    LargeHead --> Output
```

Sources: [vit_pytorch/cross_vit.py:204-270]()

### Key Components of CrossViT

#### 1. Dual Image Embedders

CrossViT uses two separate image embedders, each with different patch sizes:

```mermaid
classDiagram
    class ImageEmbedder {
        +dim: int
        +image_size: int
        +patch_size: int
        +to_patch_embedding: Sequential
        +pos_embedding: Parameter
        +cls_token: Parameter
        +forward(img): tensor
    }
    
    class CrossViT {
        +sm_image_embedder: ImageEmbedder
        +lg_image_embedder: ImageEmbedder
        +multi_scale_encoder: MultiScaleEncoder
        +sm_mlp_head: Sequential
        +lg_mlp_head: Sequential
        +forward(img): tensor
    }
    
    CrossViT *-- ImageEmbedder : sm_image_embedder
    CrossViT *-- ImageEmbedder : lg_image_embedder
```

Sources: [vit_pytorch/cross_vit.py:166-200](), [vit_pytorch/cross_vit.py:204-270]()

#### 2. Cross-Transformer for Information Exchange

The heart of CrossViT is the cross-transformer, which allows information to flow between the two scales:

```python
# CrossTransformer allows small-scale features to attend to large-scale features and vice versa
class CrossTransformer(nn.Module):
    def __init__(self, sm_dim, lg_dim, depth, heads, dim_head, dropout):
        # ...implementation...
    
    def forward(self, sm_tokens, lg_tokens):
        # Extract CLS tokens and patch tokens
        (sm_cls, sm_patch_tokens), (lg_cls, lg_patch_tokens) = map(lambda t: (t[:, :1], t[:, 1:]), (sm_tokens, lg_tokens))
        
        # Cross-attention between CLS tokens and the other branch's patch tokens
        for sm_attend_lg, lg_attend_sm in self.layers:
            sm_cls = sm_attend_lg(sm_cls, context = lg_patch_tokens, kv_include_self = True) + sm_cls
            lg_cls = lg_attend_sm(lg_cls, context = sm_patch_tokens, kv_include_self = True) + lg_cls
        
        # Recombine CLS tokens with patch tokens
        sm_tokens = torch.cat((sm_cls, sm_patch_tokens), dim = 1)
        lg_tokens = torch.cat((lg_cls, lg_patch_tokens), dim = 1)
        return sm_tokens, lg_tokens
```

Sources: [vit_pytorch/cross_vit.py:111-130]()

#### 3. Multi-Scale Encoder

The multi-scale encoder wraps the transformer blocks and cross-attention mechanisms:

```mermaid
flowchart TD
    subgraph "MultiScaleEncoder"
        SmallTokens["Small-Scale Tokens"] --> SmallTransformer["Small-Scale Transformer"]
        LargeTokens["Large-Scale Tokens"] --> LargeTransformer["Large-Scale Transformer"]
        
        SmallTransformer --> CrossAttention["Cross-Transformer"]
        LargeTransformer --> CrossAttention
        
        CrossAttention --> SmallOut["Updated Small-Scale Tokens"]
        CrossAttention --> LargeOut["Updated Large-Scale Tokens"]
    end
```

Sources: [vit_pytorch/cross_vit.py:134-162]()

## NesT: Hierarchical Multi-Scale Processing

NesT (Nested Transformer) takes a hierarchical approach to multi-scale processing by dividing the image into blocks and processing each block separately before aggregating information across blocks.

```mermaid
flowchart TD
    Input["Input Image"] --> PatchEmbed["Patch Embedding"]
    PatchEmbed --> Blocks["Divide into Blocks"]
    
    Blocks --> Block1["Block Transformer 1"]
    Blocks --> Block2["Block Transformer 2"]
    Blocks --> BlockN["Block Transformer N"]
    
    Block1 --> Agg1["Aggregate Layer"]
    Block2 --> Agg1
    BlockN --> Agg1
    
    Agg1 --> Block1_2["Block Transformer 1'"]
    Agg1 --> Block2_2["Block Transformer 2'"]
    Agg1 --> BlockM["Block Transformer M'"]
    
    Block1_2 --> Agg2["Aggregate Layer"]
    Block2_2 --> Agg2
    BlockM --> Agg2
    
    Agg2 --> FinalBlock["Final Block Transformer"]
    FinalBlock --> ClassToken["Classification Token"]
    ClassToken --> Output["Output Logits"]
```

Sources: [vit_pytorch/nest.py:106-180]()

### Key Components of NesT

#### 1. Hierarchical Structure

NesT organizes tokens in a hierarchical structure with multiple levels:

```python
class NesT(nn.Module):
    def __init__(
        self,
        *,
        image_size,
        patch_size,
        num_classes,
        dim,
        heads,
        num_hierarchies,  # Number of hierarchical levels
        block_repeats,    # Number of transformer blocks at each level
        mlp_mult = 4,
        channels = 3,
        dim_head = 64,
        dropout = 0.
    ):
        # ...initialization...
        
    def forward(self, img):
        x = self.to_patch_embedding(img)
        b, c, h, w = x.shape
        
        # Process each hierarchical level
        for level, (transformer, aggregate) in zip(reversed(range(num_hierarchies)), self.layers):
            block_size = 2 ** level
            # Rearrange tokens into blocks
            x = rearrange(x, 'b c (b1 h) (b2 w) -> (b b1 b2) c h w', b1 = block_size, b2 = block_size)
            # Apply transformer to each block
            x = transformer(x)
            # Rearrange back to original format but with updated features
            x = rearrange(x, '(b b1 b2) c h w -> b c (b1 h) (b2 w)', b1 = block_size, b2 = block_size)
            # Aggregate information across blocks
            x = aggregate(x)
```

Sources: [vit_pytorch/nest.py:106-180]()

#### 2. Aggregation Mechanism

NesT uses a convolutional aggregation mechanism to combine information across blocks:

```python
def Aggregate(dim, dim_out):
    return nn.Sequential(
        nn.Conv2d(dim, dim_out, 3, padding = 1),
        LayerNorm(dim_out),
        nn.MaxPool2d(3, stride = 2, padding = 1)
    )
```

This aggregation reduces spatial dimensions while increasing feature dimensions, creating a multi-scale feature representation.

Sources: [vit_pytorch/nest.py:76-81]()

## PiT: Progressive Downsampling

Pooling Vision Transformer (PiT) takes a different approach by introducing progressive downsampling between transformer blocks, similar to how traditional convolutional neural networks reduce spatial dimensions while increasing channel dimensions.

```mermaid
flowchart TD
    Input["Input Image"] --> PatchEmbed["Patch Embedding"]
    PatchEmbed --> Trans1["Transformer Block(s)<br/>Scale 1"]
    Trans1 --> Pool1["Pooling Layer<br/>Reduce Resolution"]
    Pool1 --> Trans2["Transformer Block(s)<br/>Scale 2"]
    Trans2 --> Pool2["Pooling Layer<br/>Reduce Resolution"]
    Pool2 --> Trans3["Transformer Block(s)<br/>Scale 3"]
    Trans3 --> CLS["CLS Token"]
    CLS --> Output["Output Logits"]
```

Sources: [vit_pytorch/pit.py:117-182]()

### Key Components of PiT

#### 1. Pooling Mechanism

The key innovation in PiT is the pooling layer between transformer blocks:

```python
class Pool(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.downsample = DepthWiseConv2d(dim, dim * 2, kernel_size = 3, stride = 2, padding = 1)
        self.cls_ff = nn.Linear(dim, dim * 2)
    
    def forward(self, x):
        # Separate CLS token and patch tokens
        cls_token, tokens = x[:, :1], x[:, 1:]
        
        # Transform CLS token
        cls_token = self.cls_ff(cls_token)
        
        # Downsample patch tokens using depthwise convolution
        tokens = rearrange(tokens, 'b (h w) c -> b c h w', h = int(sqrt(tokens.shape[1])))
        tokens = self.downsample(tokens)
        tokens = rearrange(tokens, 'b c h w -> b (h w) c')
        
        # Recombine CLS token with downsampled patch tokens
        return torch.cat((cls_token, tokens), dim = 1)
```

Sources: [vit_pytorch/pit.py:98-113]()

#### 2. Progressive Feature Dimension Increase

As the spatial resolution decreases, PiT increases the feature dimension:

```python
def __init__(self, ...):
    # ...
    layers = []
    
    for ind, (layer_depth, layer_heads) in enumerate(zip(depth, heads)):
        not_last = ind < (len(depth) - 1)
        
        layers.append(Transformer(dim, layer_depth, layer_heads, dim_head, mlp_dim, dropout))
        
        if not_last:
            layers.append(Pool(dim))
            dim *= 2  # Double the dimension after pooling
    
    self.layers = nn.Sequential(*layers)
```

This progressive increase in feature dimensions allows the model to capture increasingly abstract representations.

Sources: [vit_pytorch/pit.py:153-164]()

## Comparison of Multi-Scale Transformer Approaches

| Approach | Key Mechanism | Advantages | Implementation |
|----------|---------------|------------|----------------|
| CrossViT | Parallel branches with different patch sizes, cross-attention | Captures both fine details and global context simultaneously | [vit_pytorch/cross_vit.py]() |
| NesT | Hierarchical processing with local-to-global aggregation | Efficient local processing with global information exchange | [vit_pytorch/nest.py]() |
| PiT | Progressive downsampling with pooling between transformer blocks | Reduces spatial dimensions while increasing feature dimensions | [vit_pytorch/pit.py]() |

## When to Use Multi-Scale Transformers

Multi-scale transformers are particularly beneficial for:

1. Tasks requiring both fine-grained details and global context
2. Scenarios where computational efficiency is important
3. Applications where the model needs to identify objects at multiple scales
4. Problems where hierarchical feature representation is beneficial

For most general image classification tasks, these multi-scale variants typically outperform the standard Vision Transformer due to their enhanced ability to capture information at different scales.

Sources: [vit_pytorch/cross_vit.py](), [vit_pytorch/nest.py](), [vit_pytorch/pit.py]()

---

# Page: CrossViT

# CrossViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/cross_vit.py](vit_pytorch/cross_vit.py)

</details>



CrossViT is a multi-scale vision transformer architecture that processes images at two different patch resolutions simultaneously, enabling it to capture both fine-grained and global features efficiently. This implementation is part of the vit-pytorch library, providing a feature-rich, flexible implementation of the CrossViT architecture as described in the paper "CrossViT: Cross-Attention Multi-Scale Vision Transformer for Image Classification".

## Purpose and Scope

This document covers the implementation details of the CrossViT architecture in the vit-pytorch library. It explains:
- The dual-branch architecture for multi-scale feature processing
- Cross-attention mechanism between different resolution branches
- The overall data flow and component interactions

For more general information about Vision Transformers, see [Base ViT](#2.1).
For other multi-scale transformer variants, see [Multi-Scale Transformers](#3.1).

## Architecture Overview

CrossViT employs a dual-branch architecture that processes the same input image at different patch resolutions. This multi-scale approach allows the model to capture both fine-grained details (with smaller patches) and global context (with larger patches).

```mermaid
flowchart TD
    subgraph "CrossViT Architecture"
        Input["Input Image"] --> SmallPatch["Small Patch Embedder\n(Fine-grained features)"]
        Input --> LargePatch["Large Patch Embedder\n(Global features)"]
        
        SmallPatch --> SmallTokens["Small Tokens"]
        LargePatch --> LargeTokens["Large Tokens"]
        
        SmallTokens --> MultiScaleEnc["MultiScaleEncoder"]
        LargeTokens --> MultiScaleEnc
        
        MultiScaleEnc --> SmallOut["Small Branch Output"]
        MultiScaleEnc --> LargeOut["Large Branch Output"]
        
        SmallOut --> SmallCLS["Small CLS Token"]
        LargeOut --> LargeCLS["Large CLS Token"]
        
        SmallCLS --> SmallHead["Small MLP Head"]
        LargeCLS --> LargeHead["Large MLP Head"]
        
        SmallHead --> Out["Output Logits"]
        LargeHead --> Out
    end
```

Sources: [vit_pytorch/cross_vit.py:204-270]()

## Key Components

### 1. Image Embedders

CrossViT utilizes two separate image embedders for processing images at different patch sizes.

```mermaid
classDiagram
    class ImageEmbedder {
        +dim: int
        +image_size: int
        +patch_size: int
        +to_patch_embedding: Sequential
        +pos_embedding: Parameter
        +cls_token: Parameter
        +dropout: Dropout
        +forward(img): tensor
    }
    
    class CrossViT {
        +sm_image_embedder: ImageEmbedder
        +lg_image_embedder: ImageEmbedder
    }
    
    CrossViT --> ImageEmbedder : small patches
    CrossViT --> ImageEmbedder : large patches
```

The embedders:
- Divide the input image into patches (small and large)
- Project patch tokens to their respective embedding dimensions
- Add learnable class tokens and positional embeddings

Sources: [vit_pytorch/cross_vit.py:166-200](), [vit_pytorch/cross_vit.py:231-232]()

### 2. Multi-Scale Encoder

The heart of CrossViT is the multi-scale encoder, which processes tokens from both branches and enables cross-branch information exchange.

```mermaid
flowchart TD
    subgraph "MultiScaleEncoder"
        SmTokens["Small Branch Tokens"] --> SmEnc["Small Transformer Encoder"]
        LgTokens["Large Branch Tokens"] --> LgEnc["Large Transformer Encoder"]
        
        SmEnc --> SmEncOut["Small Encoded Tokens"]
        LgEnc --> LgEncOut["Large Encoded Tokens"]
        
        SmEncOut --> CrossAttn["CrossTransformer\n(Cross-Attention)"]
        LgEncOut --> CrossAttn
        
        CrossAttn --> SmOut["Updated Small Tokens"]
        CrossAttn --> LgOut["Updated Large Tokens"]
        
        SmOut --"Next Layer"--> SmEnc
        LgOut --"Next Layer"--> LgEnc
    end
```

Sources: [vit_pytorch/cross_vit.py:134-162]()

### 3. Cross-Transformer

The cross-transformer facilitates information exchange between the small and large branch token representations.

```mermaid
flowchart LR
    subgraph "CrossTransformer"
        SmCLS["Small CLS Token"] --> SmAttendLg["Small Attends to Large"]
        LgPatches["Large Patch Tokens"] --> SmAttendLg
        
        LgCLS["Large CLS Token"] --> LgAttendSm["Large Attends to Small"]
        SmPatches["Small Patch Tokens"] --> LgAttendSm
        
        SmAttendLg --> SmCLSOut["Updated Small CLS"]
        LgAttendSm --> LgCLSOut["Updated Large CLS"]
    end
```

The cross-transformer:
- Extracts CLS tokens and patch tokens from both branches
- Allows CLS tokens from each branch to attend to patch tokens from the other branch
- Combines updated CLS tokens with original patch tokens

Sources: [vit_pytorch/cross_vit.py:111-130]()

## Implementation Details

### CrossViT Class

The main `CrossViT` class orchestrates the entire architecture:

```mermaid
classDiagram
    class CrossViT {
        +sm_image_embedder: ImageEmbedder
        +lg_image_embedder: ImageEmbedder
        +multi_scale_encoder: MultiScaleEncoder
        +sm_mlp_head: Sequential
        +lg_mlp_head: Sequential
        +forward(img): tensor
    }
    
    class MultiScaleEncoder {
        +layers: ModuleList
        +forward(sm_tokens, lg_tokens): tuple
    }
    
    class ImageEmbedder {
        +to_patch_embedding: Sequential
        +pos_embedding: Parameter
        +cls_token: Parameter
        +forward(img): tensor
    }
    
    CrossViT --> ImageEmbedder : sm_image_embedder
    CrossViT --> ImageEmbedder : lg_image_embedder
    CrossViT --> MultiScaleEncoder : multi_scale_encoder
```

Key parameters of the CrossViT class:
- `image_size`: Size of input images
- `num_classes`: Number of output classes
- `sm_dim`/`lg_dim`: Embedding dimensions for small/large branches
- `sm_patch_size`/`lg_patch_size`: Patch sizes for each branch
- Various encoder parameters for each branch

Sources: [vit_pytorch/cross_vit.py:204-258]()

### Forward Pass

The forward pass flows as follows:

1. Images are embedded into tokens through both small and large embedders
2. Tokens are processed through the multi-scale encoder, which includes:
   - Self-attention within each branch
   - Cross-attention between branches
3. CLS tokens are extracted from both branches
4. MLP heads convert CLS tokens to logits
5. The logits from both branches are summed for final prediction

```mermaid
sequenceDiagram
    participant I as Input Image
    participant SE as Small Embedder
    participant LE as Large Embedder
    participant MSE as Multi-Scale Encoder
    participant SH as Small MLP Head
    participant LH as Large MLP Head
    participant O as Output
    
    I->>SE: embed
    I->>LE: embed
    SE->>MSE: small tokens
    LE->>MSE: large tokens
    MSE->>MSE: self-attention + cross-attention
    MSE->>SH: small CLS token
    MSE->>LH: large CLS token
    SH->>O: small logits
    LH->>O: large logits
    O->>O: sum logits
```

Sources: [vit_pytorch/cross_vit.py:259-270]()

### Attention Mechanism

The attention module supports both self-attention and cross-attention:

```mermaid
flowchart LR
    subgraph "Attention"
        X["Input Tokens"] --> Norm["LayerNorm"]
        Norm --> Q["Query Projection"]
        
        Context["Context Tokens\n(self or cross)"] --> KV["Key-Value Projection"]
        
        Q --> QH["Query Heads"]
        KV --> KH["Key Heads"]
        KV --> VH["Value Heads"]
        
        QH --> Dots["Attention Scores"]
        KH --> Dots
        
        Dots --> Softmax["Softmax"]
        Softmax --> AttnDrop["Attention Dropout"]
        
        AttnDrop --> WeightedSum["Weighted Sum"]
        VH --> WeightedSum
        
        WeightedSum --> Concat["Concat Heads"]
        Concat --> Out["Output Projection"]
        Out --> OutDrop["Output Dropout"]
    end
```

Sources: [vit_pytorch/cross_vit.py:34-71]()

## Component Integration

The following diagram shows how all components work together:

```mermaid
flowchart TD
    Input["Input Image"] --> SmEmb["sm_image_embedder\nSmall Patch Embedding"]
    Input --> LgEmb["lg_image_embedder\nLarge Patch Embedding"]
    
    SmEmb --> SmTokens["Small Tokens\n(CLS + Patches)"]
    LgEmb --> LgTokens["Large Tokens\n(CLS + Patches)"]
    
    subgraph "multi_scale_encoder"
        SmTokens --> SmTransformer["Small Transformer\n(Self-Attention)"]
        LgTokens --> LgTransformer["Large Transformer\n(Self-Attention)"]
        
        SmTransformer --> SmEncoded["Encoded Small Tokens"]
        LgTransformer --> LgEncoded["Encoded Large Tokens"]
        
        SmEncoded --> CrossTr["CrossTransformer"]
        LgEncoded --> CrossTr
        
        CrossTr --> SmCrossed["Cross-Attended Small Tokens"]
        CrossTr --> LgCrossed["Cross-Attended Large Tokens"]
        
        SmCrossed --"Next Layer"--> SmTransformer
        LgCrossed --"Next Layer"--> LgTransformer
        
        SmCrossed -- "Final Output" --> SmOut["Small Output Tokens"]
        LgCrossed -- "Final Output" --> LgOut["Large Output Tokens"]
    end
    
    SmOut --> SmCLS["Small CLS Token Extract"]
    LgOut --> LgCLS["Large CLS Token Extract"]
    
    SmCLS --> SmHead["sm_mlp_head"]
    LgCLS --> LgHead["lg_mlp_head"]
    
    SmHead --> SmLogits["Small Logits"]
    LgHead --> LgLogits["Large Logits"]
    
    SmLogits --> Sum["+"]
    LgLogits --> Sum
    
    Sum --> Output["Final Prediction"]
```

Sources: [vit_pytorch/cross_vit.py:204-270]()

## Usage

Here's how to instantiate and use a CrossViT model:

```python
from vit_pytorch import CrossViT

model = CrossViT(
    image_size = 224,
    num_classes = 1000,
    sm_dim = 192,                  # Small patch embedding dimension
    lg_dim = 384,                  # Large patch embedding dimension
    sm_patch_size = 16,            # Small patch size
    lg_patch_size = 32,            # Large patch size
    sm_enc_depth = 2,              # Small encoder depth
    lg_enc_depth = 3,              # Large encoder depth
    sm_enc_heads = 8,              # Small encoder heads
    lg_enc_heads = 8,              # Large encoder heads
    sm_enc_mlp_dim = 2048,         # Small encoder MLP dimension
    lg_enc_mlp_dim = 2048,         # Large encoder MLP dimension
    cross_attn_depth = 2,          # Cross attention layers
    cross_attn_heads = 8,          # Cross attention heads
    dropout = 0.1,
    emb_dropout = 0.1
)

img = torch.randn(1, 3, 224, 224)
prediction = model(img)  # shape: (1, 1000)
```

Sources: [vit_pytorch/cross_vit.py:204-270]()

## Summary

CrossViT is a multi-scale vision transformer that:
1. Processes images at two different patch resolutions (small and large)
2. Uses separate transformer blocks for each resolution branch
3. Employs cross-attention to exchange information between branches
4. Combines predictions from both branches for the final output

This dual-branch approach allows the model to capture both fine-grained details and global context, potentially improving performance on image classification tasks.

---

# Page: NesT

# NesT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cats_and_dogs.ipynb](examples/cats_and_dogs.ipynb)
- [images/nest.png](images/nest.png)
- [vit_pytorch/mobile_vit.py](vit_pytorch/mobile_vit.py)
- [vit_pytorch/nest.py](vit_pytorch/nest.py)

</details>



NesT (Nested Transformer) is a hierarchical vision transformer architecture implemented in the vit-pytorch library. This document explains the design, components, and usage of the NesT implementation. 

NesT introduces a hierarchical structure to vision transformers, efficiently processing images at multiple scales with local and global attention. Unlike standard Vision Transformers that process the entire image as a sequence of patches, NesT applies a nested framework where image blocks are processed separately before being combined.

## Overview

NesT modifies the standard Vision Transformer architecture by introducing a hierarchical design. It partitions the image representation into nested blocks, applies separate transformer blocks to each partition, and then combines them, creating a multi-scale feature representation.

```mermaid
graph TD
    subgraph "NesT Architecture"
        Input["Input Image"] --> Patch["Patch Embedding"]
        Patch --> H1["Hierarchy Level 1"]
        H1 --> H2["Hierarchy Level 2"]
        H2 --> H3["Hierarchy Level 3"]
        H3 --> MLP["MLP Head"]
        MLP --> Output["Class Predictions"]
    end
    
    subgraph "For Each Hierarchy Level"
        Block["Partition into Blocks"] --> Trans["Apply Transformer to Each Block"]
        Trans --> Regroup["Recombine Blocks"]
        Regroup --> Aggr["Aggregate (Downsample)"]
    end
```

Sources: [vit_pytorch/nest.py:106-180]()

## Architecture Details

NesT consists of several key components that work together to create its hierarchical processing capability:

### Main Components

```mermaid
classDiagram
    class NesT {
        to_patch_embedding()
        layers[]
        mlp_head()
        forward()
    }
    
    class Transformer {
        layers[]
        pos_emb
        forward()
    }
    
    class Attention {
        heads
        scale
        norm()
        to_qkv()
        to_out()
        forward()
    }
    
    class FeedForward {
        net()
        forward()
    }
    
    class Aggregate {
        Conv2d
        LayerNorm
        MaxPool2d
    }
    
    NesT --> Transformer : uses
    Transformer --> Attention : contains
    Transformer --> FeedForward : contains
    NesT --> Aggregate : uses for downsampling
```

Sources: [vit_pytorch/nest.py:15-180]()

### Component Details

1. **LayerNorm**: Custom implementation of layer normalization for 2D data
2. **FeedForward**: MLP with GELU activation used in transformer blocks
3. **Attention**: Multi-head self-attention mechanism
4. **Aggregate**: Function for downsampling features between hierarchies using convolution and max-pooling
5. **Transformer**: Transformer encoder block with multi-head self-attention and feed-forward network
6. **NesT**: Main model class implementing the hierarchical nested transformer

Sources: [vit_pytorch/nest.py:15-104]()

## Hierarchical Processing

The key innovation in NesT is its hierarchical processing approach:

```mermaid
flowchart TD
    subgraph "Hierarchical Processing in NesT"
        input["Input Feature Map"] --> rearrange1["Rearrange into Blocks"]
        rearrange1 --> process["Process Each Block with Transformer"]
        process --> rearrange2["Rearrange Back"]
        rearrange2 --> aggregate["Aggregate/Downsample"]
    end
    
    subgraph "Block Processing (at level i)"
        blockSize["Block Size = 2^level"]
        input2["Feature Map X"] --> reorg["Reorganize as (b*b1*b2, c, h, w)"]
        reorg --> trans["Apply Transformer"]
        trans --> restore["Restore to (b, c, b1*h, b2*w)"]
    end
```

Sources: [vit_pytorch/nest.py:167-178]()

The hierarchical processing occurs as follows:

1. The input image is divided into patches and embedded
2. For each hierarchical level (starting from the highest):
   - The feature map is rearranged into blocks of size `2^level × 2^level`
   - Each block is processed independently through a transformer
   - The blocks are then recombined into a single feature map
   - The feature map is downsampled with the Aggregate function (except at the last level)
3. The final feature map is passed through an MLP head for classification

This approach allows NesT to capture both local details (within blocks) and global context (across hierarchies).

Sources: [vit_pytorch/nest.py:167-178]()

## Implementation Details

### Initialization

The NesT class is initialized with several key parameters:

```python
NesT(
    image_size,       # Size of input image
    patch_size,       # Size of patch
    num_classes,      # Number of output classes
    dim,              # Base dimension
    heads,            # Number of attention heads
    num_hierarchies,  # Number of hierarchy levels
    block_repeats,    # Number of transformer blocks in each hierarchy
    mlp_mult = 4,     # Multiplier for MLP hidden dim
    channels = 3,     # Number of image channels
    dim_head = 64,    # Dimension of each attention head
    dropout = 0.      # Dropout rate
)
```

Sources: [vit_pytorch/nest.py:107-121]()

### Key Mechanisms

The two critical mechanisms in NesT are:

1. **Block Partitioning and Processing**:
   ```python
   # Rearrange into blocks
   x = rearrange(x, 'b c (b1 h) (b2 w) -> (b b1 b2) c h w', b1=block_size, b2=block_size)
   # Process each block with transformer
   x = transformer(x)
   # Rearrange back
   x = rearrange(x, '(b b1 b2) c h w -> b c (b1 h) (b2 w)', b1=block_size, b2=block_size)
   ```

2. **Hierarchical Scaling**:
   - Each hierarchy level uses a different number of heads and channel dimensions
   - Dimensions are scaled by powers of 2 across hierarchies
   - Earlier layers have larger spatial dimensions but fewer channels
   - Later layers have smaller spatial dimensions but more channels

Sources: [vit_pytorch/nest.py:130-138](), [vit_pytorch/nest.py:167-178]()

## Forward Pass

The forward pass in NesT follows these steps:

```mermaid
sequenceDiagram
    participant Img as Input Image
    participant Patch as Patch Embedding
    participant H as Hierarchical Processing
    participant MLP as MLP Head
    participant Out as Output

    Img->>Patch: to_patch_embedding
    Patch->>H: Process through hierarchies
    loop Each hierarchy level
        H->>H: Rearrange into blocks
        H->>H: Apply transformer
        H->>H: Rearrange back
        H->>H: Aggregate (downsample)
    end
    H->>MLP: Final features
    MLP->>Out: Class predictions
```

Sources: [vit_pytorch/nest.py:167-180]()

## Usage Example

To use NesT in your project:

```python
import torch
from vit_pytorch.nest import NesT

# Initialize the model
model = NesT(
    image_size = 224,
    patch_size = 4,
    dim = 96,
    heads = 3,
    num_classes = 1000,
    num_hierarchies = 3,
    block_repeats = (2, 2, 8)
)

# Create a dummy input
img = torch.randn(1, 3, 224, 224)

# Forward pass
preds = model(img)  # Shape: [1, 1000]
```

## Comparison with Standard ViT

```mermaid
graph TD
    subgraph "Standard ViT"
        vInput["Input Image"] --> vPatch["Patch Embedding"]
        vPatch --> vTrans["Single Transformer\nfor All Patches"]
        vTrans --> vMLP["MLP Head"]
    end
    
    subgraph "NesT"
        nInput["Input Image"] --> nPatch["Patch Embedding"]
        nPatch --> nHier1["Hierarchy 1\n(block processing)"]
        nHier1 --> nAgg1["Aggregation/Downsampling"]
        nAgg1 --> nHier2["Hierarchy 2\n(block processing)"]
        nHier2 --> nAgg2["Aggregation/Downsampling"]
        nAgg2 --> nHier3["Hierarchy 3\n(block processing)"]
        nHier3 --> nMLP["MLP Head"]
    end
```

Sources: [vit_pytorch/nest.py:106-180]()

Key differences from standard ViT:

1. **Hierarchical Structure**: NesT uses multiple levels of processing with different resolutions
2. **Block Processing**: Image features are processed in independent blocks before being combined
3. **Progressive Downsampling**: Features are aggregated and downsampled between hierarchy levels
4. **Scaled Dimensions**: Channel dimensions and number of attention heads scale with hierarchy level

## Performance Considerations

NesT offers several advantages over standard Vision Transformers:

1. **Efficiency**: The hierarchical structure reduces computational complexity
2. **Multi-scale Features**: The model captures both fine and coarse details
3. **Locality**: Block processing introduces a locality bias similar to CNNs
4. **Parameter Scaling**: The model's capacity increases with depth but in a controlled manner

Sources: [vit_pytorch/nest.py:106-180]()

## Internal Implementation Details

### Transformer Block

The transformer blocks in NesT are implemented as follows:

```mermaid
graph TD
    subgraph "Transformer Block"
        Input --> LN1["Layer Norm"]
        LN1 --> Attn["Multi-head\nSelf-Attention"]
        Attn --> Add1["Add (Residual)"]
        Input --> Add1
        Add1 --> LN2["Layer Norm"]
        LN2 --> FF["Feed Forward Network"]
        FF --> Add2["Add (Residual)"]
        Add1 --> Add2
    end
```

Sources: [vit_pytorch/nest.py:83-104]()

### Attention Mechanism

```mermaid
graph LR
    subgraph "Multi-head Attention"
        X["Input"] --> Norm["Layer Norm"]
        Norm --> QKV["to_qkv (Conv2d)"]
        QKV --> Q["Query\nb h i d"]
        QKV --> K["Key\nb h j d"]
        QKV --> V["Value\nb h j d"]
        Q --> Dot["Matrix Multiply\nb h i j"]
        K --> Dot
        Dot --> Scale["Scale by\n1/sqrt(dim_head)"]
        Scale --> Softmax["Softmax"]
        Softmax --> AttnW["Attention Weights"]
        AttnW --> Mult["Matrix Multiply\nb h i d"]
        V --> Mult
        Mult --> Reshape["Reshape\nb (h d) x y"]
        Reshape --> Out["to_out (Conv2d)"]
    end
```

Sources: [vit_pytorch/nest.py:41-74]()

### Aggregation

The `Aggregate` function downsamples features between hierarchies:

```
Conv2d (kernel_size=3, padding=1) -> LayerNorm -> MaxPool2d (kernel_size=3, stride=2, padding=1)
```

This enables the model to gradually reduce spatial dimensions while increasing channel dimensions across hierarchy levels.

Sources: [vit_pytorch/nest.py:76-81]()

## Conclusion

NesT is a hierarchical vision transformer that brings multi-scale processing to vision transformers. By processing image regions in blocks and at multiple resolutions, it efficiently captures both local and global image features. The implementation in vit-pytorch provides a flexible architecture that can be adjusted for various computational budgets and performance requirements.

---

# Page: PiT and TwinsSVT

# PiT and TwinsSVT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/twins_svt.png](images/twins_svt.png)
- [vit_pytorch/pit.py](vit_pytorch/pit.py)
- [vit_pytorch/twins_svt.py](vit_pytorch/twins_svt.py)

</details>



This page documents two multi-scale transformer architectures implemented in the vit-pytorch library: Pooling Vision Transformer (PiT) and Twins Spatial Vision Transformer (TwinsSVT). Both architectures incorporate hierarchical designs with progressive downsampling to improve efficiency and performance compared to standard Vision Transformers.

For information on other multi-scale transformer variants, see [CrossViT](#3.1.1) and [NesT](#3.1.2).

## Overview

Both PiT and TwinsSVT modify the standard Vision Transformer architecture by incorporating hierarchical designs with progressive downsampling, similar to how Convolutional Neural Networks (CNNs) operate. This enables them to:

1. Reduce computational complexity 
2. Capture multi-scale features
3. Create hierarchical representations
4. Maintain spatial relationships more effectively

```mermaid
graph LR
    subgraph "Multi-Scale Transformers"
        PiT["PiT
        (Pooling Vision Transformer)"]
        TwinsSVT["TwinsSVT
        (Twins Spatial Vision Transformer)"]
    end
    
    PiT --> Pooling["Pooling between
    transformer layers"]
    TwinsSVT --> LocalGlobal["Local + Global 
    attention mechanisms"]
    
    Pooling --> HierarchicalRepresentation["Hierarchical
    representation"]
    LocalGlobal --> HierarchicalRepresentation
```

Sources: [vit_pytorch/pit.py](). [vit_pytorch/twins_svt.py]().

## Pooling Vision Transformer (PiT)

PiT introduces pooling layers between transformer blocks, enabling it to progressively reduce spatial dimensions while doubling the channel dimensions, similar to how CNNs operate.

### Architecture

The PiT architecture consists of the following components:

```mermaid
flowchart TD
    Input["Input Image"] --> PatchEmbed["Patch Embedding
    Unfold + Linear projection"]
    PatchEmbed --> AddCLS["Add CLS Token +
    Positional Embedding"]
    AddCLS --> Trans1["Transformer Block(s)
    (first depth value)"]
    Trans1 --> Pool1["Pooling Layer
    Downsample + Double channels"]
    Pool1 --> Trans2["Transformer Block(s)
    (second depth value)"]
    Trans2 --> Pool2["Pooling Layer
    Downsample + Double channels"]
    Pool2 --> Trans3["Transformer Block(s)
    (third depth value)"]
    Trans3 --> MLPHead["MLP Head
    LayerNorm + Linear"]
    MLPHead --> Output["Class Predictions"]
```

Sources: [vit_pytorch/pit.py:117-182]().

### Key Components

1. **Patch Embedding**: Unlike standard ViT, PiT uses overlapping patches with a stride of half the patch size.
   
   ```python
   self.to_patch_embedding = nn.Sequential(
       nn.Unfold(kernel_size=patch_size, stride=patch_size // 2),
       Rearrange('b c n -> b n c'),
       nn.Linear(patch_dim, dim)
   )
   ```

2. **Pool Layer**: Performs spatial downsampling between transformer blocks:
   - Handles the CLS token separately with a linear projection
   - Applies depthwise convolution to downsample spatial tokens and double channels
   - Recombines the CLS token with the processed tokens

3. **Transformer**: Standard transformer blocks with multi-head self-attention and feed-forward networks

4. **Progressive Architecture**: The `depth` parameter is a tuple specifying the number of transformer blocks before each downsampling

Sources: [vit_pytorch/pit.py:84-114](), [vit_pytorch/pit.py:69-82]().

### Implementation Details

The `PiT` class is implemented in [vit_pytorch/pit.py:117-182]() with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `image_size` | Size of input images |
| `patch_size` | Size of patches to extract |
| `num_classes` | Number of output classes |
| `dim` | Initial embedding dimension |
| `depth` | Tuple of integers specifying blocks before downsampling |
| `heads` | Number of attention heads (per stage) |
| `mlp_dim` | Dimension of the MLP layer |
| `dim_head` | Dimension of each attention head |
| `dropout` | Dropout rate |
| `emb_dropout` | Embedding dropout rate |
| `channels` | Number of input channels |

The Pool layer architecture is shown below:

```mermaid
graph TD
    Input["Input tokens (b, n, c)"] --> Split["Split into CLS token
    and spatial tokens"]
    
    Split --> CLSBranch["CLS token branch"]
    Split --> SpatialBranch["Spatial tokens branch"]
    
    CLSBranch --> LinearProj["Linear projection
    dim → dim*2"]
    
    SpatialBranch --> Reshape1["Reshape to 2D
    (b, c, h, w)"]
    Reshape1 --> DepthwiseConv["Depthwise Conv
    stride=2, channels*2"]
    DepthwiseConv --> Reshape2["Reshape to 1D
    (b, n/4, c*2)"]
    
    LinearProj --> Concat["Concatenate tokens"]
    Reshape2 --> Concat
    
    Concat --> Output["Output tokens
    (b, n/4+1, c*2)"]
```

Sources: [vit_pytorch/pit.py:98-113]().

## Twins Spatial Vision Transformer (TwinsSVT)

TwinsSVT implements a hierarchical vision transformer architecture that uses both local and global attention mechanisms across multiple stages with progressive downsampling.

### Architecture

The TwinsSVT architecture is organized into four stages, each with increasing embedding dimensions:

```mermaid
flowchart TD
    Input["Input Image"] --> Stage1["Stage 1
    Patch Embedding + Transformer"]
    Stage1 --> Stage2["Stage 2
    Patch Embedding + Transformer"]
    Stage2 --> Stage3["Stage 3
    Patch Embedding + Transformer"]
    Stage3 --> Stage4["Stage 4
    Patch Embedding + Transformer"]
    Stage4 --> AvgPool["Global Average Pooling"]
    AvgPool --> Linear["Linear Classifier"]
    Linear --> Output["Class Predictions"]
    
    subgraph "Each Stage Structure"
        StageInput["Stage Input"] --> PatchEmbed["Patch Embedding
        Reshape + Conv"]
        PatchEmbed --> Trans1["Initial Transformer Block
        Local + Global Attention"]
        Trans1 --> PEG["PEG
        Positional Encoding Generator"]
        PEG --> MainTrans["Main Transformer Blocks
        LocalAttention + GlobalAttention"]
        MainTrans --> StageOutput["Stage Output"]
    end
```

Sources: [vit_pytorch/twins_svt.py:178-235]().

### Key Components

1. **PatchEmbedding**: Transforms input feature maps into embeddings with a higher dimension:
   ```python
   self.proj = nn.Sequential(
       LayerNorm(patch_size ** 2 * dim),
       nn.Conv2d(patch_size ** 2 * dim, dim_out, 1),
       LayerNorm(dim_out)
   )
   ```

2. **PEG (Positional Encoding Generator)**: Adds positional information through a depthwise convolution with residual connection:
   ```python
   self.proj = Residual(nn.Conv2d(dim, dim, kernel_size=kernel_size, padding=kernel_size // 2, groups=dim, stride=1))
   ```

3. **Attention Mechanisms**:
   - **LocalAttention**: Applies self-attention within local patches (window-based)
   - **GlobalAttention**: Applies self-attention across downsampled feature maps (global context)

4. **Transformer**: Each transformer block consists of:
   - LocalAttention + FeedForward (except in the last stage)
   - GlobalAttention + FeedForward

Sources: [vit_pytorch/twins_svt.py:59-75](), [vit_pytorch/twins_svt.py:77-83](), [vit_pytorch/twins_svt.py:85-121](), [vit_pytorch/twins_svt.py:122-157]().

### Implementation Details

The `TwinsSVT` class in [vit_pytorch/twins_svt.py:178-235]() implements the complete architecture with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `num_classes` | Number of output classes |
| `s1_emb_dim`, `s2_emb_dim`, etc. | Embedding dimensions for each stage |
| `s1_patch_size`, `s2_patch_size`, etc. | Patch sizes for each stage |
| `s1_local_patch_size`, `s2_local_patch_size`, etc. | Local attention patch sizes |
| `s1_global_k`, `s2_global_k`, etc. | Global attention downsampling factors |
| `s1_depth`, `s2_depth`, etc. | Number of transformer blocks in each stage |
| `peg_kernel_size` | Kernel size for the PEG module |
| `dropout` | Dropout rate |

The attention mechanisms in TwinsSVT are illustrated below:

```mermaid
graph TD
    subgraph "Local Attention"
        LA_Input["Feature map"] --> LA_Norm["LayerNorm"]
        LA_Norm --> LA_Split["Split into patches"]
        LA_Split --> LA_Attn["Self-attention within each patch"]
        LA_Attn --> LA_Merge["Merge patches"]
        LA_Merge --> LA_Output["Output feature map"]
    end
    
    subgraph "Global Attention"
        GA_Input["Feature map"] --> GA_Norm["LayerNorm"]
        GA_Norm --> GA_QKV["Generate Q, K, V"]
        GA_QKV --> GA_Downsample["Downsample K, V (stride=k)"]
        GA_Downsample --> GA_Attn["Self-attention across entire map"]
        GA_Attn --> GA_Output["Output feature map"]
    end
```

Sources: [vit_pytorch/twins_svt.py:85-121](), [vit_pytorch/twins_svt.py:122-157]().

## Comparison

Here's a comparison of the key characteristics of PiT and TwinsSVT:

| Feature | PiT | TwinsSVT |
|---------|-----|----------|
| **Downsampling method** | Depthwise convolution between transformer blocks | Multiple stages with patch embedding |
| **Attention mechanism** | Standard self-attention | Dual attention (local + global) |
| **Positional encoding** | Fixed additive positional embeddings | Positional Encoding Generator (PEG) |
| **Patch extraction** | Overlapping patches (stride = patch_size/2) | Non-overlapping patches with increased channels |
| **Hierarchical structure** | Variable depth per stage (specified by tuple) | Four progressive stages (s1-s4) |
| **CLS token** | Uses special CLS token | Uses global average pooling |

Sources: [vit_pytorch/pit.py](), [vit_pytorch/twins_svt.py]().

## Usage

Below are examples of how to instantiate and use both architectures:

### PiT Example

```python
from vit_pytorch import PiT

# Create a PiT model
pit = PiT(
    image_size = 224,
    patch_size = 14,
    dim = 256,
    num_classes = 1000,
    depth = (3, 3, 3),  # Three stages with 3 transformer blocks each
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1
)

# Forward pass
img = torch.randn(1, 3, 224, 224)
logits = pit(img)  # (1, 1000)
```

### TwinsSVT Example

```python
from vit_pytorch import TwinsSVT

# Create a TwinsSVT model
twins_svt = TwinsSVT(
    num_classes = 1000,
    s1_emb_dim = 64,
    s1_patch_size = 4,
    s1_depth = 1,
    s2_emb_dim = 128,
    s2_patch_size = 2,
    s2_depth = 2,
    s3_emb_dim = 256,
    s3_patch_size = 2,
    s3_depth = 6,
    s4_emb_dim = 512,
    s4_patch_size = 2,
    s4_depth = 3
)

# Forward pass
img = torch.randn(1, 3, 224, 224)
logits = twins_svt(img)  # (1, 1000)
```

Sources: [vit_pytorch/pit.py:117-182](), [vit_pytorch/twins_svt.py:178-235]().

---

# Page: Convolutional Transformers

# Convolutional Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/esvit.png](images/esvit.png)
- [vit_pytorch/cct.py](vit_pytorch/cct.py)
- [vit_pytorch/cct_3d.py](vit_pytorch/cct_3d.py)
- [vit_pytorch/cvt.py](vit_pytorch/cvt.py)
- [vit_pytorch/distill.py](vit_pytorch/distill.py)
- [vit_pytorch/es_vit.py](vit_pytorch/es_vit.py)
- [vit_pytorch/t2t.py](vit_pytorch/t2t.py)

</details>



This page documents the convolutional transformer implementations in the vit-pytorch repository. Convolutional transformers incorporate convolutional neural network (CNN) operations into transformer architectures, combining the strengths of both approaches for vision tasks. For information about other transformer variants like multi-scale transformers, see [Multi-Scale Transformers](#3.1).

## Introduction

Vision Transformers (ViT) excel at modeling long-range dependencies but lack the inductive biases that make CNNs effective for vision tasks. Convolutional transformers address this limitation by incorporating convolutional operations at strategic points in the transformer architecture. The vit-pytorch repository implements three main convolutional transformer variants:

1. **CvT** (Convolutional Vision Transformer)
2. **CCT** (Compact Convolutional Transformer) 
3. **T2T-ViT** (Token-to-Token Vision Transformer)

These implementations differ in how and where they integrate convolutional operations into the transformer pipeline.

Sources: [vit_pytorch/cvt.py](), [vit_pytorch/cct.py](), [vit_pytorch/t2t.py]()

## Architectural Patterns

Convolutional transformers typically incorporate convolutions in one or more of the following ways:

### Convolutional Transformer Architecture Patterns

```mermaid
flowchart TD
    subgraph "Common Integration Points for Convolutions"
        A["Image Input"] --> B["Tokenization/Embedding"]
        B --> C["Transformer Encoder"]
        C --> D["Classification Head"]

        subgraph "Option 1: Convolutional Tokenization"
            B1["Replace patch embedding with\nconvolutional tokenization"]
        end

        subgraph "Option 2: Convolutional Projection"
            C1["Replace linear projections in\nattention with convolutions"]
        end

        subgraph "Option 3: Progressive Tokenization"
            B2["Multiple stages of convolutional\ntokenization with transformers in between"]
        end
    end
```

Sources: [vit_pytorch/cvt.py:114-173](), [vit_pytorch/cct.py:306-350](), [vit_pytorch/t2t.py:26-80]()

## CvT (Convolutional Vision Transformer)

The Convolutional Vision Transformer (CvT) introduces convolutions into two critical components of the vision transformer:

1. It uses **convolutional token embedding** to generate tokens from images
2. It employs **convolutional projection** for the attention mechanism

### CvT Architecture

```mermaid
flowchart TD
    subgraph "CvT Architecture"
        Input["Image"] --> Stage1["Stage 1"]
        Stage1 --> Stage2["Stage 2"]
        Stage2 --> Stage3["Stage 3"] 
        Stage3 --> AvgPool["Adaptive Average Pooling"]
        AvgPool --> Classifier["Linear Classifier"]

        subgraph "Each Stage"
            ConvEmbed["Conv2d Embedding"] --> LayerNorm["LayerNorm"]
            LayerNorm --> Transformer["Transformer Block"]
            
            subgraph "Transformer Block"
                Attn["Convolutional Attention"] --> AddNorm1["Add & Norm"]
                AddNorm1 --> FF["Feed Forward\n(Conv1d + GELU + Conv1d)"]
                FF --> AddNorm2["Add & Norm"]
            end
        end
    end
```

The CvT class in `cvt.py` hierarchically stacks multiple stages, each with increasing embedding dimensions and decreasing spatial resolution.

Key components:

1. **Convolutional Embedding**: Each stage uses a convolutional layer with different kernel sizes and strides to transform the representation.

2. **Convolutional Attention**: Instead of using linear projections for Q, K, V, CvT uses the `DepthWiseConv2d` layer which consists of a depthwise convolution followed by a pointwise convolution.

```mermaid
classDiagram
    class CvT {
        +__init__(num_classes, ...)
        +forward(x)
    }
    
    class Transformer {
        +__init__(dim, proj_kernel, kv_proj_stride, ...)
        +forward(x)
    }
    
    class Attention {
        +__init__(dim, proj_kernel, kv_proj_stride, ...)
        +to_q: DepthWiseConv2d
        +to_kv: DepthWiseConv2d
        +forward(x)
    }
    
    class DepthWiseConv2d {
        +__init__(dim_in, dim_out, kernel_size, ...)
        +forward(x)
    }
    
    class FeedForward {
        +__init__(dim, mult=4, dropout=0.)
        +forward(x)
    }
    
    class LayerNorm {
        +__init__(dim, eps=1e-5)
        +forward(x)
    }
    
    CvT --> Transformer : uses
    Transformer --> Attention : contains
    Transformer --> FeedForward : contains
    Attention --> DepthWiseConv2d : uses for Q, K, V
    FeedForward --> LayerNorm : uses
```

Sources: [vit_pytorch/cvt.py:114-173](), [vit_pytorch/cvt.py:51-60](), [vit_pytorch/cvt.py:62-97]()

## CCT (Compact Convolutional Transformer)

The Compact Convolutional Transformer (CCT) improves the standard Vision Transformer by replacing the traditional patch embedding with a convolutional tokenizer. CCT also uses attention pooling rather than class tokens for classification.

### CCT Architecture

```mermaid
flowchart TD
    Image["Input Image"] --> Tokenizer["Convolutional Tokenizer"]
    Tokenizer --> PositionalEmbedding["Positional Embedding"]
    PositionalEmbedding --> TransformerBlocks["Transformer Encoder Blocks"]
    TransformerBlocks --> AttnPooling["Attention Pooling"]
    AttnPooling --> Classification["Linear Classifier"]
    
    subgraph "Convolutional Tokenizer"
        Conv["Conv2d Layers"]
        Activation["ReLU Activation"]
        MaxPool["Max Pooling"]
        Conv --> Activation --> MaxPool
    end
```

The CCT architecture consists of two main components:

1. **Convolutional Tokenizer**: A sequence of convolutional layers, activation functions, and pooling layers that convert the input image into tokens.

2. **Transformer Classifier**: A standard transformer encoder with positional embeddings (either learnable or sinusoidal) and an attention pooling mechanism for classification.

The CCT implementation provides several pre-configured models (`cct_2`, `cct_4`, `cct_6`, etc.) with different numbers of layers and heads.

```mermaid
classDiagram
    class CCT {
        +__init__(img_size, embedding_dim, ...)
        +tokenizer: Tokenizer
        +classifier: TransformerClassifier
        +forward(x)
    }
    
    class Tokenizer {
        +__init__(kernel_size, stride, padding, ...)
        +conv_layers: Sequential
        +forward(x)
    }
    
    class TransformerClassifier {
        +__init__(seq_pool, embedding_dim, ...)
        +blocks: ModuleList
        +attention_pool: Linear
        +forward(x)
    }
    
    class TransformerEncoderLayer {
        +__init__(d_model, nhead, ...)
        +self_attn: Attention
        +forward(src)
    }
    
    CCT --> Tokenizer : contains
    CCT --> TransformerClassifier : contains
    TransformerClassifier --> TransformerEncoderLayer : contains multiple
```

Sources: [vit_pytorch/cct.py:306-350](), [vit_pytorch/cct.py:162-207](), [vit_pytorch/cct.py:209-302]()

## T2T-ViT (Token-to-Token Vision Transformer)

The Token-to-Token Vision Transformer (T2T-ViT) addresses the limitations of standard ViT by progressively tokenizing the image through a series of token-to-token transformations. This approach better preserves local structure information.

### T2T-ViT Architecture

```mermaid
flowchart TD
    Image["Input Image"] --> T2TLayers["T2T Transformation Layers"]
    T2TLayers --> PosEmbed["Positional Embedding"]
    PosEmbed --> TransformerEncoder["Transformer Encoder"]
    TransformerEncoder --> ClassToken["Class Token"]
    ClassToken --> MLPHead["MLP Head"]
    
    subgraph "Token-to-Token Transformation"
        Unfold["Image Unfolding"]
        Reshape["Reshape Tokens"]
        T2TTransformer["Transformer Layer"]
        Unfold --> Reshape --> T2TTransformer
    end
```

Key aspects of T2T-ViT:

1. **Progressive Tokenization**: T2T-ViT uses a sequence of "unfold-reshape-transform" operations. Each iteration reduces the token sequence length while increasing the token dimension.

2. **Structural Information Preservation**: The iterative reshaping and transformation helps maintain spatial relationships between tokens, which are often lost in the standard ViT's single patch embedding.

```mermaid
classDiagram
    class T2TViT {
        +__init__(image_size, num_classes, dim, ...)
        +to_patch_embedding: Sequential
        +transformer: Transformer
        +forward(img)
    }
    
    class RearrangeImage {
        +forward(x)
    }
    
    class Transformer {
        +__init__(dim, depth, heads, ...)
        +forward(x)
    }
    
    T2TViT --> Transformer : contains
    T2TViT --> "RearrangeImage" : uses in to_patch_embedding
```

The T2T-ViT transformation process:

1. Starts with the raw image
2. Unfolds the image or previous tokens with a kernel
3. Reshapes the unfolded patches into a sequence
4. Applies a transformer layer to model relationships
5. Repeats this process multiple times
6. Final embedding is passed to the main transformer encoder

Sources: [vit_pytorch/t2t.py:26-80](), [vit_pytorch/t2t.py:20-22]()

## 3D Convolutional Transformers

The repository also includes a 3D version of CCT designed for video or volumetric data. It extends the 2D CCT with 3D convolutions in the tokenizer.

### 3D-CCT Architecture

```mermaid
flowchart TD
    Video["Input Video/3D Data"] --> Tokenizer3D["3D Convolutional Tokenizer"]
    Tokenizer3D --> PositionalEmbedding["Positional Embedding"]
    PositionalEmbedding --> TransformerBlocks["Transformer Encoder Blocks"]
    TransformerBlocks --> AttnPooling["Attention Pooling"]
    AttnPooling --> Classification["Linear Classifier"]
    
    subgraph "3D Convolutional Tokenizer"
        Conv3D["Conv3d Layers"]
        Activation["ReLU Activation"]
        MaxPool3D["3D Max Pooling"]
        Conv3D --> Activation --> MaxPool3D
    end
```

The key difference from the 2D CCT is the tokenizer:

- Uses `nn.Conv3d` instead of `nn.Conv2d`
- Configurable temporal (frame) dimension parameters
- Handles 5D input tensors (batch, channels, frames, height, width)

Sources: [vit_pytorch/cct_3d.py:162-226](), [vit_pytorch/cct_3d.py:325-388]()

## Comparison of Convolutional Transformer Approaches

| Model   | Tokenization Method                | Attention Mechanism          | Key Features                                       |
|---------|-----------------------------------|------------------------------|---------------------------------------------------|
| CvT     | Convolutional embedding           | Convolutional projection     | Hierarchical design with multiple stages           |
| CCT     | Convolutional tokenizer           | Standard attention           | Compact design, attention pooling, no class token  |
| T2T-ViT | Progressive tokenization          | Standard attention           | Iterative transformation, preserves local structure |
| 3D-CCT  | 3D convolutional tokenizer        | Standard attention           | Extended for video/volumetric data                 |

Sources: [vit_pytorch/cvt.py](), [vit_pytorch/cct.py](), [vit_pytorch/t2t.py](), [vit_pytorch/cct_3d.py]()

## Usage Examples

### Instantiating CvT

```python
from vit_pytorch import CvT

model = CvT(
    num_classes = 1000,
    s1_emb_dim = 64,        # stage 1 - embedding dimension
    s1_emb_kernel = 7,      # stage 1 - embedding kernel size
    s1_emb_stride = 4,      # stage 1 - embedding stride
    s1_proj_kernel = 3,     # stage 1 - attention projection kernel
    s1_kv_proj_stride = 2,  # stage 1 - attention key/value projection stride
    s1_heads = 1,           # stage 1 - heads
    s1_depth = 1,           # stage 1 - depth
    s1_mlp_mult = 4,        # stage 1 - feedforward expansion factor
    s2_emb_dim = 192,       # stage 2 parameters
    s2_emb_kernel = 3,
    s2_emb_stride = 2,
    s2_proj_kernel = 3,
    s2_kv_proj_stride = 2,
    s2_heads = 3,
    s2_depth = 2,
    s2_mlp_mult = 4,
    s3_emb_dim = 384,       # stage 3 parameters
    s3_emb_kernel = 3,
    s3_emb_stride = 2,
    s3_proj_kernel = 3,
    s3_kv_proj_stride = 2,
    s3_heads = 6,
    s3_depth = 10,
    s3_mlp_mult = 4,
    dropout = 0.
)
```

### Instantiating CCT

```python
from vit_pytorch import cct_14

model = cct_14(
    img_size = 224,
    n_conv_layers = 1,
    kernel_size = 7,
    stride = 2,
    padding = 3,
    pooling_kernel_size = 3,
    pooling_stride = 2,
    pooling_padding = 1,
    num_classes = 1000,
    positional_embedding = 'learnable', # ['sine', 'learnable', 'none']
)
```

### Instantiating T2T-ViT

```python
from vit_pytorch import T2TViT

model = T2TViT(
    dim = 512,
    image_size = 224,
    depth = 5,
    heads = 8,
    mlp_dim = 512,
    num_classes = 1000,
    t2t_layers = ((7, 4), (3, 2), (3, 2)), # kernel_size, stride for each t2t layer
)
```

Sources: [vit_pytorch/cvt.py:114-173](), [vit_pytorch/cct.py:306-350](), [vit_pytorch/t2t.py:26-80]()

## Integration with Knowledge Distillation

The convolutional transformer models can be used with the knowledge distillation framework provided in the repository. This allows creating distillable versions of T2T-ViT for training with a teacher model.

```mermaid
flowchart TD
    Teacher["Teacher Model"] --> Distillation["Distillation Process"]
    Student["Distillable T2T-ViT"] --> Distillation
    Distillation --> DistilledModel["Trained Student Model"]
    
    subgraph "DistillWrapper"
        StudentForward["Student Forward Pass"]
        TeacherForward["Teacher Forward Pass"]
        DistillToken["Distillation Token"]
        KLDivLoss["KL Divergence Loss"]
        
        StudentForward --> DistillToken
        TeacherForward --> KLDivLoss
        DistillToken --> KLDivLoss
    end
```

The distillation framework creates special versions of the convolutional transformers that can accept a distillation token and use it to learn from a teacher model.

Sources: [vit_pytorch/distill.py:69-85]()

---

# Page: CvT

# CvT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/esvit.png](images/esvit.png)
- [vit_pytorch/cvt.py](vit_pytorch/cvt.py)
- [vit_pytorch/es_vit.py](vit_pytorch/es_vit.py)

</details>



## Purpose and Scope

This document covers the CvT (Convolutional Vision Transformer) implementation in the vit-pytorch library. CvT is a hybrid approach that introduces convolutional operations into the Vision Transformer architecture to create a more efficient and effective model for image classification tasks. This page focuses specifically on the implementation details and architecture of the CvT model, which combines the strengths of CNNs and transformers.

Sources: [vit_pytorch/cvt.py:114-173]()

## CvT Architecture Overview

CvT is a hierarchical vision transformer that incorporates convolutional projections into both the token embedding process and the attention operations. The model consists of multiple stages, each progressively reducing spatial dimensions while increasing the feature dimensions.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "CvT Model"
        Input["Input Image"] --> S1["Stage 1"]
        S1 --> S2["Stage 2"]
        S2 --> S3["Stage 3"]
        S3 --> Pool["Global Average Pooling"]
        Pool --> Linear["Linear Classifier"]
        Linear --> Output["Class Probabilities"]
    end
```

Sources: [vit_pytorch/cvt.py:114-173]()

### Detailed Architecture

```mermaid
flowchart TD
    subgraph "CvT Architecture"
        Input["Input Image (channels × H × W)"]
        
        subgraph "Stage 1"
            Conv1["Conv2d Embedding\n(channels → s1_emb_dim)"]
            LN1["LayerNorm"]
            Trans1["Transformer Block\n(s1_depth layers)"]
        end
        
        subgraph "Stage 2"
            Conv2["Conv2d Embedding\n(s1_emb_dim → s2_emb_dim)"]
            LN2["LayerNorm"]
            Trans2["Transformer Block\n(s2_depth layers)"]
        end
        
        subgraph "Stage 3"
            Conv3["Conv2d Embedding\n(s2_emb_dim → s3_emb_dim)"]
            LN3["LayerNorm"]
            Trans3["Transformer Block\n(s3_depth layers)"]
        end
        
        ClassHead["Classification Head\n- AdaptiveAvgPool2d\n- Linear"]
        
        Input --> Conv1
        Conv1 --> LN1
        LN1 --> Trans1
        
        Trans1 --> Conv2
        Conv2 --> LN2
        LN2 --> Trans2
        
        Trans2 --> Conv3
        Conv3 --> LN3
        LN3 --> Trans3
        
        Trans3 --> ClassHead
        ClassHead --> Output["Class Probabilities"]
    end
```

Sources: [vit_pytorch/cvt.py:114-173](), [vit_pytorch/cvt.py:154-169]()

## Key Components

### 1. Convolutional Token Embedding

Unlike the standard ViT which uses a simple patchify operation to create tokens, CvT uses convolutional layers to embed the image into tokens. This convolutional embedding occurs at each stage with different kernel sizes and strides, allowing the network to progressively downsample the spatial dimensions while increasing the feature dimension.

```mermaid
flowchart LR
    subgraph "Convolutional Token Embedding"
        Image["Input Feature Map\n(dim_in × H × W)"] --> Conv["Conv2d\n(kernel=emb_kernel, stride=emb_stride)"]
        Conv --> LN["LayerNorm"]
        LN --> Output["Output Feature Map\n(emb_dim × H' × W')"]
    end
```

Sources: [vit_pytorch/cvt.py:155-158]()

### 2. Transformer Block

Each stage contains a Transformer block that processes the token embeddings. The Transformer block consists of multiple layers of self-attention followed by feed-forward networks, with residual connections around each.

```mermaid
flowchart TD
    subgraph "Transformer Block"
        Input["Input Tokens"] --> Attn["Attention Layer"]
        Attn --> Add1["Add (Residual)"]
        Add1 --> FF["FeedForward Layer"]
        FF --> Add2["Add (Residual)"]
        Add2 --> Output["Output Tokens"]
    end
```

Sources: [vit_pytorch/cvt.py:99-112]()

### 3. Convolutional Attention Mechanism

A key innovation in CvT is the use of convolutional projections in the attention mechanism instead of linear projections used in standard ViT. This helps introduce inductive biases from CNNs and improves the model's ability to capture local patterns.

```mermaid
flowchart TD
    subgraph "Convolutional Attention"
        Input["Input Tokens"] --> LN["LayerNorm"]
        
        LN --> QConv["DepthWiseConv2d (q)\nStride=1"]
        LN --> KVConv["DepthWiseConv2d (k,v)\nStride=kv_proj_stride"]
        
        QConv --> QReshape["Reshape Q"]
        KVConv --> SplitKV["Split into K, V"]
        SplitKV --> KReshape["Reshape K"]
        SplitKV --> VReshape["Reshape V"]
        
        QReshape --> AttentionMatrix["Attention Matrix\nQ·K^T / sqrt(dim)"]
        KReshape --> AttentionMatrix
        
        AttentionMatrix --> Softmax["Softmax"]
        Softmax --> Dropout1["Dropout"]
        
        Dropout1 --> WeightedSum["Weighted Sum with V"]
        VReshape --> WeightedSum
        
        WeightedSum --> Reshape["Reshape to 2D"]
        Reshape --> OutProj["Conv2d 1×1"]
        OutProj --> Dropout2["Dropout"]
        
        Dropout2 --> Output["Output Tokens"]
    end
```

Sources: [vit_pytorch/cvt.py:62-97]()

### 4. Feed-Forward Network

The feed-forward network follows each attention layer and consists of a layer normalization, two 1×1 convolutions with a GELU activation in between, and dropout layers.

```mermaid
flowchart LR
    subgraph "Feed-Forward Network"
        Input["Input"] --> LN["LayerNorm"]
        LN --> Conv1["Conv2d 1×1\n(dim → dim*mult)"]
        Conv1 --> GELU["GELU Activation"]
        GELU --> Dropout1["Dropout"]
        Dropout1 --> Conv2["Conv2d 1×1\n(dim*mult → dim)"]
        Conv2 --> Dropout2["Dropout"]
        Dropout2 --> Output["Output"]
    end
```

Sources: [vit_pytorch/cvt.py:37-49]()

### 5. DepthWiseConv2d

CvT uses depthwise separable convolutions for efficiency. This consists of a depthwise convolution followed by a pointwise (1×1) convolution, with batch normalization in between.

```mermaid
flowchart LR
    subgraph "DepthWiseConv2d"
        Input["Input"] --> DWConv["Conv2d\n(groups=dim_in)"]
        DWConv --> BN["BatchNorm2d"]
        BN --> PWConv["Conv2d 1×1"]
        PWConv --> Output["Output"]
    end
```

Sources: [vit_pytorch/cvt.py:51-60]()

## Implementation Details

### CvT Class

The main `CvT` class is implemented with a modular structure that allows for configuring the three stages independently. Each stage has its own set of parameters for embedding dimensions, kernel sizes, strides, and transformer depths.

```mermaid
classDiagram
    class CvT {
        +layers: Sequential
        +to_logits: Sequential
        +forward(x)
    }
    class Stage {
        +Conv2d
        +LayerNorm
        +Transformer
    }
    class Transformer {
        +layers: ModuleList
        +forward(x)
    }
    class Attention {
        +norm: LayerNorm
        +to_q: DepthWiseConv2d
        +to_kv: DepthWiseConv2d
        +to_out: Sequential
        +forward(x)
    }
    class FeedForward {
        +net: Sequential
        +forward(x)
    }
    
    CvT --> Stage : "contains 3 stages"
    Stage --> Transformer : "contains"
    Transformer --> Attention : "contains"
    Transformer --> FeedForward : "contains"
```

Sources: [vit_pytorch/cvt.py:114-173](), [vit_pytorch/cvt.py:99-112](), [vit_pytorch/cvt.py:62-97](), [vit_pytorch/cvt.py:37-49]()

### Key Parameters

The `CvT` class accepts numerous parameters to configure the model architecture:

| Parameter Group | Description | Example Parameters |
|----------------|-------------|-------------------|
| Stage 1 | Controls the first stage configuration | `s1_emb_dim`, `s1_emb_kernel`, `s1_emb_stride`, `s1_proj_kernel`, `s1_kv_proj_stride`, `s1_heads`, `s1_depth`, `s1_mlp_mult` |
| Stage 2 | Controls the second stage configuration | `s2_emb_dim`, `s2_emb_kernel`, `s2_emb_stride`, `s2_proj_kernel`, `s2_kv_proj_stride`, `s2_heads`, `s2_depth`, `s2_mlp_mult` |
| Stage 3 | Controls the third stage configuration | `s3_emb_dim`, `s3_emb_kernel`, `s3_emb_stride`, `s3_proj_kernel`, `s3_kv_proj_stride`, `s3_heads`, `s3_depth`, `s3_mlp_mult` |
| General | Applies to the entire model | `num_classes`, `dropout`, `channels` |

Sources: [vit_pytorch/cvt.py:114-145]()

### Forward Pass

The forward pass through the CvT model is straightforward:

1. The input image passes through all stages in sequence
2. The output of the last stage is global average pooled to a single feature vector
3. This vector is passed through a linear classifier to get class probabilities

Sources: [vit_pytorch/cvt.py:171-173]()

## Usage Example

To use the CvT model for image classification:

```python
from vit_pytorch import CvT

# Initialize the model
model = CvT(
    num_classes = 1000,
    s1_emb_dim = 64,
    s1_emb_kernel = 7,
    s1_emb_stride = 4,
    s1_proj_kernel = 3,
    s1_kv_proj_stride = 2,
    s1_heads = 1,
    s1_depth = 1,
    s1_mlp_mult = 4,
    s2_emb_dim = 192,
    s2_emb_kernel = 3,
    s2_emb_stride = 2,
    s2_proj_kernel = 3,
    s2_kv_proj_stride = 2,
    s2_heads = 3,
    s2_depth = 2,
    s2_mlp_mult = 4,
    s3_emb_dim = 384,
    s3_emb_kernel = 3,
    s3_emb_stride = 2,
    s3_proj_kernel = 3,
    s3_kv_proj_stride = 2,
    s3_heads = 6,
    s3_depth = 10,
    s3_mlp_mult = 4,
    dropout = 0.
)

# Forward pass
img = torch.randn(1, 3, 224, 224)
preds = model(img)  # (1, 1000)
```

Sources: [vit_pytorch/cvt.py:114-173]()

## Advantages of CvT

1. **Locality Inductive Bias**: The convolutional operations introduce locality biases that help with recognizing local patterns, which pure transformers lack.

2. **Hierarchical Structure**: The multi-stage design progressively reduces spatial dimensions while increasing feature dimensions, similar to CNNs.

3. **Efficiency**: Using depthwise separable convolutions reduces the parameter count and computational complexity compared to standard convolutions.

4. **Feature Diversity**: The varying number of attention heads across stages (1, 3, 6 in the default configuration) allows for different levels of feature representation.

Sources: [vit_pytorch/cvt.py:114-173]()

## Relationship to Other Models

CvT is one of several hybrid CNN-Transformer models in the repository. Other related models include:

- CCT (Compact Convolutional Transformer): For information about this related model, see [CCT](#3.2.2)
- T2T-ViT (Token-to-Token ViT): For information about this related model, see [T2T-ViT](#3.2.3)

These models all seek to incorporate the strengths of both CNNs and transformers but do so in different ways.

Sources: [vit_pytorch/cvt.py:114-173]()

---

# Page: CCT

# CCT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/cct.py](vit_pytorch/cct.py)
- [vit_pytorch/cct_3d.py](vit_pytorch/cct_3d.py)

</details>



## Purpose and Overview

The Compact Convolutional Transformer (CCT) is a variant of the Vision Transformer that uses convolutions for efficient tokenization. It aims to address some of the limitations of the standard Vision Transformer architecture by integrating convolutional operations for feature extraction before the transformer processing. CCT provides good performance with reduced model size, making it more efficient for deployment.

For standard Vision Transformer, see [Core Architecture](#2), and for other hybrid CNN-transformer models like CvT and T2T-ViT, see their respective wiki pages at [CvT](#3.2.1) and [T2T-ViT](#3.2.3).

Sources: [vit_pytorch/cct.py:306-350]()

## Architecture Overview

CCT combines convolution-based tokenization with a transformer encoder to process images. Unlike the standard ViT which divides images into fixed-size patches, CCT uses a convolutional tokenizer to create tokens with built-in inductive biases, followed by a transformer-based sequence classifier.

```mermaid
flowchart LR
    subgraph "CCT Architecture"
        direction LR
        input["Input Image"] --> tokenizer["Tokenizer"]
        tokenizer --> tokens["Sequence Tokens"]
        tokens --> classifier["TransformerClassifier"]
        classifier --> output["Class Probabilities"]
    end

    subgraph "Tokenizer Components"
        direction TB
        conv["Conv Layers"] --> act["Activation"]
        act --> pool["Max Pooling"]
        pool --> reshape["Reshape to Sequence"]
    end

    subgraph "TransformerClassifier Components"
        direction TB
        pos["Positional Embedding"] --> drop["Dropout"]
        drop --> blocks["Transformer Blocks"]
        blocks --> norm["LayerNorm"]
        norm --> attnpool["Attention Pooling"]
        attnpool --> fc["Classification Head"]
    end

    tokenizer -.- conv
    classifier -.- pos
```

Sources: [vit_pytorch/cct.py:306-350](), [vit_pytorch/cct.py:347-350]()

## Key Components

### Tokenizer

The Tokenizer processes the input image through convolutional layers to create token embeddings. It serves as a feature extractor and replaces the standard patch embedding used in ViT.

```mermaid
classDiagram
    class Tokenizer {
        +conv_layers: nn.Sequential
        +init_weight()
        +sequence_length()
        +forward()
    }
    
    class nn.Conv2d {
        +kernel_size
        +stride
        +padding
    }
    
    class nn.MaxPool2d {
        +kernel_size
        +stride
        +padding
    }
    
    Tokenizer --> "n_conv_layers" nn.Conv2d
    Tokenizer --> nn.MaxPool2d
    Tokenizer --> "n_conv_layers" nn.ReLU
```

Key features:
- Configurable number of convolutional layers
- Customizable kernel size, stride, and padding
- Max pooling operation
- Converts spatial features to sequence format

Sources: [vit_pytorch/cct.py:162-207](), [vit_pytorch/cct.py:324-335]()

### TransformerClassifier

The TransformerClassifier processes tokenized features through transformer encoder blocks to perform classification.

```mermaid
classDiagram
    class TransformerClassifier {
        +seq_pool: bool
        +embedding_dim: int
        +positional_emb: nn.Parameter
        +blocks: nn.ModuleList
        +norm: nn.LayerNorm
        +fc: nn.Linear
        +forward()
    }
    
    class TransformerEncoderLayer {
        +pre_norm: nn.LayerNorm
        +self_attn: Attention
        +linear1: nn.Linear
        +linear2: nn.Linear
        +forward()
    }
    
    class Attention {
        +heads: int
        +scale: float
        +qkv: nn.Linear
        +proj: nn.Linear
        +forward()
    }
    
    TransformerClassifier --> "num_layers" TransformerEncoderLayer
    TransformerEncoderLayer --> Attention
```

Key features:
- Positional embeddings (sine, learnable, or none)
- Sequence pooling or class token for classification
- Stacked transformer encoder layers
- Dropout and layer normalization

Sources: [vit_pytorch/cct.py:209-302](), [vit_pytorch/cct.py:337-346]()

### Attention Mechanism

CCT uses a standard multi-head self-attention mechanism similar to the original transformer architecture.

```mermaid
flowchart LR
    input["Input Tokens"] --> qkv["QKV Linear Projection"]
    qkv --> q["Query"]
    qkv --> k["Key"]
    qkv --> v["Value"]
    q --> scale["Scale"]
    scale --> attn["Attention Scores"]
    k --> attn
    attn --> softmax["Softmax"]
    softmax --> dropout["Attention Dropout"]
    dropout --> weighted["Weighted Value"]
    v --> weighted
    weighted --> proj["Linear Projection"]
    proj --> output["Output"]
```

Sources: [vit_pytorch/cct.py:84-111]()

### TransformerEncoderLayer

The TransformerEncoderLayer implements a single transformer encoder block with pre-layer normalization, self-attention, and feed-forward networks.

```mermaid
flowchart TB
    input["Input"] --> prenorm["Pre-Norm"]
    prenorm --> attn["Self-Attention"]
    attn --> droppath1["DropPath"]
    input --> add1["Add"]
    droppath1 --> add1
    add1 --> norm1["LayerNorm"]
    norm1 --> ff1["Linear 1"]
    ff1 --> gelu["GELU"]
    gelu --> dropout1["Dropout"]
    dropout1 --> ff2["Linear 2"]
    ff2 --> dropout2["Dropout"]
    dropout2 --> droppath2["DropPath"]
    norm1 --> add2["Add"]
    droppath2 --> add2
    add2 --> output["Output"]
```

Sources: [vit_pytorch/cct.py:114-142]()

## CCT Models

The library provides several predefined CCT model configurations with different depths and capacities:

| Model | Layers | Heads | MLP Ratio | Embedding Dim | Typical Use Case |
|-------|--------|-------|-----------|---------------|------------------|
| cct_2 | 2      | 2     | 1         | 128           | Very small models, limited resources |
| cct_4 | 4      | 2     | 1         | 128           | Small models |
| cct_6 | 6      | 4     | 2         | 256           | Medium-sized models |
| cct_7 | 7      | 4     | 2         | 256           | Medium-sized models |
| cct_8 | 8      | 4     | 2         | 256           | Medium to large models |
| cct_14| 14     | 6     | 3         | 384           | Large models |
| cct_16| 16     | 6     | 3         | 384           | Very large models |

Sources: [vit_pytorch/cct.py:20-55](), [vit_pytorch/cct.py:58-71]()

## Implementation Details

### Positional Embedding

CCT supports three types of positional embeddings:
1. Sinusoidal: Fixed, non-learnable positional encodings
2. Learnable: Trainable positional embeddings
3. None: No positional information is added

The code implements sinusoidal embedding using the standard formula from the original Transformer paper.

Sources: [vit_pytorch/cct.py:75-80](), [vit_pytorch/cct.py:242-268]()

### Sequence Pooling

CCT implements two methods for classification:
1. Sequence Pooling: Uses attention weights to pool the sequence tokens
2. Class Token: Uses a learnable class token similar to the original ViT

The sequence pooling approach is the default and uses a learnable attention mechanism to weight the importance of each token for classification.

Sources: [vit_pytorch/cct.py:257-290]()

### DropPath

CCT implements stochastic depth through a DropPath mechanism, which randomly drops entire paths during training for better regularization.

Sources: [vit_pytorch/cct.py:144-160]()

## CCT for 3D Data

The library also includes CCT3D, an extension of CCT for processing 3D data such as videos. The main differences are:

1. 3D convolutions in the tokenizer (instead of 2D)
2. Additional parameters for frame-level processing
3. Support for temporal data processing

```mermaid
classDiagram
    class CCT3D {
        +tokenizer: Tokenizer3D
        +classifier: TransformerClassifier
        +forward()
    }
    
    class Tokenizer3D {
        +conv_layers: nn.Sequential
        +sequence_length()
        +forward()
    }
    
    class nn.Conv3d {
        +kernel_size
        +stride
        +padding
    }
    
    class nn.MaxPool3d {
        +kernel_size
        +stride
        +padding
    }
    
    CCT3D --> Tokenizer3D
    CCT3D --> TransformerClassifier
    Tokenizer3D --> "n_conv_layers" nn.Conv3d
    Tokenizer3D --> "n_conv_layers" nn.MaxPool3d
```

Sources: [vit_pytorch/cct_3d.py:162-225](), [vit_pytorch/cct_3d.py:325-388]()

## Usage Example

To use CCT in your application, you can instantiate one of the predefined models or create a custom configuration:

```python
# Using a predefined model
from vit_pytorch import cct_2

model = cct_2(
    img_size=224,
    n_input_channels=3,
    num_classes=1000
)

# Forward pass
preds = model(images)  # images shape: [batch_size, channels, height, width]
```

For 3D data:

```python
# Using a predefined model for 3D data
from vit_pytorch import cct_2  # From cct_3d

model = cct_2(
    img_size=224,
    num_frames=8,
    n_input_channels=3,
    num_classes=1000
)

# Forward pass
preds = model(videos)  # videos shape: [batch_size, channels, frames, height, width]
```

Sources: [vit_pytorch/cct.py:23-26](), [vit_pytorch/cct.py:347-350]()

---

# Page: T2T-ViT

# T2T-ViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/distill.py](vit_pytorch/distill.py)
- [vit_pytorch/t2t.py](vit_pytorch/t2t.py)

</details>



## Purpose and Scope

This document describes the Token-to-Token Vision Transformer (T2T-ViT) implementation in the vit-pytorch library. T2T-ViT is a variant of Vision Transformer that employs a progressive tokenization process to overcome limitations of the standard ViT when dealing with local structure modeling. Unlike standard ViT which directly splits images into fixed-size patches, T2T-ViT transforms the image into tokens through a recursive process, better preserving local structures while modeling global dependencies. For information about other convolutional transformer hybrids, see [CvT](#3.2.1) and [CCT](#3.2.2).

## Architectural Overview

T2T-ViT introduces the Token-to-Token (T2T) module that progressively transforms image patches into tokens through multiple layers of transformation. Each layer consists of unfolding, re-structuring, and transformation steps, gradually aggregating local information before feeding tokens to the main transformer encoder.

```mermaid
flowchart TD
    subgraph "T2T-ViT Architecture"
        Image["Input Image"] --> T2TModule["Token-to-Token Module"]
        T2TModule --> Tokens["Patch Tokens"]
        Tokens --> AddCLS["Add CLS Token + Position Embeddings"]
        AddCLS --> TransformerEncoder["Transformer Encoder"]
        TransformerEncoder --> ClassToken["Extract CLS Token/Mean"]
        ClassToken --> MLP["MLP Head"]
        MLP --> Output["Classification Output"]
    end
    
    subgraph "T2T Module Detail"
        direction TB
        T2TFirst["First T2T Layer"]
        T2TSecond["Second T2T Layer"] 
        T2TLast["Final T2T Layer"]
        
        T2TFirst --> T2TSecond --> T2TLast
        T2TLast --> LinearProj["Linear Projection to Dimension"]
    end
    
    T2TModule -.- T2TFirst
```

Sources: [vit_pytorch/t2t.py:26-80](). 

## Token-to-Token Transformation Process

The T2T-ViT architecture differs from standard ViT through its progressive tokenization approach, which addresses the lack of local structure modeling in original ViT designs.

```mermaid
flowchart LR
    subgraph "Token-to-Token Process"
        direction TB
        Image["Image"] --> 
        Unfold1["Unfold\n(kernel=7, stride=4)"] -->
        Transform1["Transformer Layer"] -->
        Unfold2["Unfold\n(kernel=3, stride=2)"] -->
        Transform2["Transformer Layer"] -->
        Unfold3["Unfold\n(kernel=3, stride=2)"] -->
        Linear["Linear Projection"] -->
        Tokens["Final Tokens"]
    end
```

Sources: [vit_pytorch/t2t.py:31-49]().

Each transformation layer in the T2T module follows this process:
1. **Rearrange** the tensor if not the first layer
2. **Unfold** patches with kernel_size, stride, and padding parameters
3. **Rearrange** dimensions to prepare for transformer
4. Apply a small **Transformer** (except in the last layer)

The final step is a linear projection to match the desired embedding dimension of the main transformer.

## Key Components

### T2TViT Class

The main `T2TViT` class handles the entire token-to-token vision transformer architecture:

| Component | Purpose |
|-----------|---------|
| `to_patch_embedding` | Sequential module containing T2T transformation layers |
| `pos_embedding` | Learnable positional embedding for tokens |
| `cls_token` | Classification token prepended to sequence of patch tokens |
| `transformer` | Main transformer encoder that processes tokens |
| `mlp_head` | Final classification layer |

Sources: [vit_pytorch/t2t.py:26-65]().

### T2T Module Implementation

The T2T module consists of multiple layers with configurable settings. The default configuration uses three layers with the following kernel sizes and strides:
- Layer 1: kernel_size=7, stride=4
- Layer 2: kernel_size=3, stride=2
- Layer 3: kernel_size=3, stride=2

Each layer progressively restructures the image data, increasing the channel dimension while reducing spatial dimensions.

Sources: [vit_pytorch/t2t.py:31-49]().

## Forward Pass Process

During the forward pass, T2T-ViT:

1. Transforms the input image through the T2T module into tokens
2. Adds a learnable classification token
3. Adds positional embeddings
4. Passes the resulting sequence through the transformer encoder
5. Extracts either the classification token or the mean of all tokens (based on configuration)
6. Processes through the final MLP head for classification

```mermaid
sequenceDiagram
    participant I as "Input Image"
    participant T as "T2T Module"
    participant C as "CLS Token"
    participant P as "Position Embedding"
    participant E as "Transformer Encoder"
    participant M as "MLP Head"
    participant O as "Output"
    
    I->>T: image
    T->>+E: tokens
    C->>E: Add CLS token
    P->>E: Add position embeddings
    E->>+M: processed tokens
    Note over E,M: Either CLS token or mean pooling
    M->>O: class probabilities
```

Sources: [vit_pytorch/t2t.py:66-80]().

## Distillable Version

The library also implements a distillable version of T2T-ViT for knowledge distillation, which allows the model to learn from a teacher model.

```mermaid
flowchart TD
    Teacher["Teacher Model"] --> DistillWrapper["DistillWrapper"]
    Student["DistillableT2TViT"] --> DistillWrapper
    DistillWrapper --> Loss["Combined Loss"]
    
    subgraph "DistillableT2TViT"
        Student_Input["Input Image"] --> Student_T2T["T2T Module"]
        Student_T2T --> Student_Tokens["Tokens"]
        Student_Tokens --> Student_AddTokens["Add CLS & Distill Tokens"]
        Student_AddTokens --> Student_Transformer["Transformer"]
        Student_Transformer --> Student_Output["Student Prediction"]
        Student_Transformer --> Distill_Token["Distillation Token"]
        Distill_Token --> Distill_MLP["Distillation MLP"]
        Distill_MLP --> Distill_Logits["Distillation Logits"]
    end
    
    Teacher -.-> Teacher_Logits["Teacher Logits"]
    Teacher_Logits -.-> Loss
    Student_Output -.-> Loss
    Distill_Logits -.-> Loss
```

Sources: [vit_pytorch/distill.py:69-85]().

The `DistillableT2TViT` class inherits from the standard `T2TViT` and the `DistillMixin`, allowing it to process a distillation token alongside the standard classification process. This enables the model to be trained with knowledge distillation, where it learns both from ground truth labels and from a teacher model's outputs.

## Usage Example

To use T2T-ViT in your project:

```python
from vit_pytorch import T2TViT

model = T2TViT(
    image_size = 224,
    num_classes = 1000,
    dim = 512,
    depth = 6,
    heads = 8,
    mlp_dim = 1024,
    t2t_layers = ((7, 4), (3, 2), (3, 2))  # kernel_size, stride pairs
)

# For an input image of shape [batch_size, channels, height, width]
preds = model(img)  # Shape: [batch_size, num_classes]
```

For knowledge distillation:

```python
from vit_pytorch import T2TViT, DistillableT2TViT, DistillWrapper

# Create a pre-trained teacher model
teacher = T2TViT(...)

# Create a student model
student = DistillableT2TViT(...)

# Create the distillation wrapper
distiller = DistillWrapper(
    teacher = teacher,
    student = student,
    temperature = 3,       # Temperature for soft targets
    alpha = 0.5            # Weight for distillation loss
)

# During training
loss = distiller(img, labels)
optimizer.zero_grad()
loss.backward()
optimizer.step()
```

Sources: [vit_pytorch/t2t.py:26-80](), [vit_pytorch/distill.py:69-85]().

## Summary

T2T-ViT improves upon the original Vision Transformer by introducing a progressive tokenization process that better captures local structures while maintaining the global modeling capabilities of transformers. The implementation in vit-pytorch provides a flexible interface for using T2T-ViT in various computer vision tasks, with additional support for knowledge distillation to improve model performance and efficiency.

---

# Page: Attention Mechanism Variants

# Attention Mechanism Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/cait.png](images/cait.png)
- [images/scalable-vit-1.png](images/scalable-vit-1.png)
- [images/scalable-vit-2.png](images/scalable-vit-2.png)
- [vit_pytorch/cait.py](vit_pytorch/cait.py)
- [vit_pytorch/normalized_vit.py](vit_pytorch/normalized_vit.py)
- [vit_pytorch/rvt.py](vit_pytorch/rvt.py)
- [vit_pytorch/scalable_vit.py](vit_pytorch/scalable_vit.py)

</details>



This page documents the various attention mechanism implementations found in the vit-pytorch repository. Attention mechanisms form the core of Vision Transformer (ViT) models, allowing them to capture relationships between different parts of an image. The repository implements several specialized variants of attention that modify the standard self-attention mechanism to achieve specific improvements in performance, efficiency, or capabilities.

For information about specific transformer architecture variants that use these attention mechanisms, see [ViT Variants](#3). For details on Convolutional Transformer approaches, see [Convolutional Transformers](#3.2).

## Overview of Attention Mechanisms

The attention mechanisms in the repository build upon the standard multi-head self-attention used in the original Vision Transformer, adding specialized features such as rotary embeddings, talking heads, windowed operation, and normalization techniques.

```mermaid
flowchart TD
    subgraph "Attention Mechanism Variants"
        direction TB
        StandardAttn["Standard Self-Attention"]
        
        StandardAttn --> RotaryAttn["Rotary Attention (RvT)"]
        StandardAttn --> ClassAttn["Class-Attention (CaiT)"]
        StandardAttn --> NormalizedAttn["Normalized Attention (nViT)"]
        
        StandardAttn --> ScalableAttention["Scalable Attention Variants"]
        ScalableAttention --> SSA["ScalableSelfAttention"]
        ScalableAttention --> IWSA["InteractiveWindowedSelfAttention"]
    end
```

Sources: [vit_pytorch/rvt.py](), [vit_pytorch/cait.py](), [vit_pytorch/normalized_vit.py](), [vit_pytorch/scalable_vit.py]()

## Standard Self-Attention

Before exploring the variants, let's briefly review the standard self-attention mechanism that serves as the foundation for all variants.

```mermaid
flowchart TD
    subgraph "Standard Multi-Head Self-Attention"
        direction TB
        Input["Input Tokens"] --> Norm["Layer Normalization"]
        Norm --> QKV["Query, Key, Value Projections"]
        QKV --> Split["Split into Heads"]
        Split --> Scores["Attention Scores = Q·K^T/√d"]
        Scores --> Softmax["Softmax"]
        Softmax --> WeightedSum["Weighted Sum with Values"]
        WeightedSum --> Merge["Merge Heads"]
        Merge --> Output["Output Projection"]
        Output --> Out["Attention Output"]
    end
```

Standard attention computes compatibility scores between query and key vectors, normalizes these scores using softmax, and applies them as weights to aggregate value vectors. The basic formula is:

```
Attention(Q, K, V) = softmax(QK^T/√d)V
```

Where:
- Q, K, V are query, key, and value matrices
- d is the dimension of the key vectors (used for scaling)

Sources: [vit_pytorch/rvt.py:94-156](), [vit_pytorch/cait.py:61-103]()

## Rotary Attention (RvT)

Rotary Vision Transformer (RvT) incorporates rotary positional embeddings directly into the attention mechanism. This technique encodes relative position information through rotation operations in the complex plane, enabling better modeling of spatial relationships.

### Implementation Details

```mermaid
flowchart TD
    subgraph "Rotary Attention Mechanism"
        direction TB
        Input["Input Tokens"] --> Norm["Layer Normalization"]
        Norm --> QKVProj["Query, Key, Value Projections"]
        QKVProj --> SplitCLS["Split CLS Token and Content Tokens"]
        PosEmb["Axial Rotary Embeddings"] --> Rotation["Apply Rotation to Q,K (Content Only)"]
        SplitCLS --> Rotation
        Rotation --> MergeCLS["Merge CLS Token Back"]
        MergeCLS --> Attn["Compute Attention with Scaling"]
        Attn --> Out["Attention Output"]
    end
```

Key features of Rotary Attention:

1. **Axial Rotary Embeddings**: Applies a 2D version of rotary embeddings specifically designed for images.
2. **Special CLS Token Handling**: CLS tokens are kept separate from content tokens during the rotation process.
3. **Optional Depth-Wise Convolution**: Can use spatial convolution for query generation.

### Code Structure

The rotary embeddings implementation consists of:

- `AxialRotaryEmbedding`: Generates 2D positional encodings
- `rotate_every_two()`: Helper function that performs the core rotation operation
- `Attention` class with `use_rotary` and `use_ds_conv` options

The Attention class applies rotary embeddings like this:

```python
# Apply positional embeddings to queries and keys
if self.use_rotary:
    # Split out CLS tokens
    (q_cls, q), (k_cls, k) = map(lambda t: (t[:, :1], t[:, 1:]), (q, k))
    
    # Apply rotation only to content tokens (not CLS tokens)
    q, k = map(lambda t: (t * cos) + (rotate_every_two(t) * sin), (q, k))
    
    # Merge back the CLS tokens
    q = torch.cat((q_cls, q), dim=1)
    k = torch.cat((k_cls, k), dim=1)
```

Sources: [vit_pytorch/rvt.py:13-156](), [vit_pytorch/rvt.py:20-47](), [vit_pytorch/rvt.py:94-156]()

## Class-Attention (CaiT)

Class-Attention in Image Transformers (CaiT) introduces a specialized attention mechanism with two distinctive features: the "talking heads" technique and a two-phase transformer architecture.

```mermaid
flowchart TD
    subgraph "CaiT Architecture"
        direction TB
        Input["Input Tokens"] --> PatchTrans["Patch Transformer"]
        PatchTrans --> ClsTrans["Class Transformer"]
        ClsTrans --> Output["Classification Output"]
        
        subgraph "Talking Heads Attention"
            direction TB
            Q["Query"] --> QHeads["Q Heads"]
            K["Key"] --> KHeads["K Heads"]
            V["Value"] --> VHeads["V Heads"]
            QHeads --> DotProduct["Dot Product"]
            KHeads --> DotProduct
            DotProduct --> PreMix["Pre-Softmax Mixing"]
            PreMix --> Softmax["Softmax"]
            Softmax --> PostMix["Post-Softmax Mixing"]
            PostMix --> Aggregate["Aggregate Values"]
            VHeads --> Aggregate
            Aggregate --> MergeHeads["Merge Heads"]
        end
    end
```

### Key Features

1. **Talking Heads**: Unlike standard multi-head attention where heads operate independently, CaiT allows communication between attention heads using learnable mixing matrices:
   - Pre-softmax mixing: Mixes attention scores across heads before softmax
   - Post-softmax mixing: Mixes attention weights across heads after softmax

2. **Two-Phase Architecture**:
   - Patch Transformer: Processes patch tokens normally
   - Class Transformer: Separately processes the class token, using patch tokens as context

3. **LayerScale**: Special scaling parameters that help with training deeper networks

### Code Structure

The CaiT attention mechanism is implemented in the `Attention` class with these key components:

```python
# Pre-softmax talking heads
dots = einsum('b h i j, h g -> b g i j', dots, self.mix_heads_pre_attn)

# Post-softmax talking heads
attn = einsum('b h i j, h g -> b g i j', attn, self.mix_heads_post_attn)
```

Sources: [vit_pytorch/cait.py:61-103](), [vit_pytorch/cait.py:124-178]()

## Normalized Attention (nViT)

The Normalized Vision Transformer (nViT) uses a modified attention mechanism that applies L2 normalization to key components in the attention computation. This approach stabilizes training and can improve model performance.

```mermaid
flowchart TD
    subgraph "Normalized Attention"
        direction TB
        Input["Input Tokens"] --> QKV["L2 Normalized Q,K,V Projections"]
        QKV --> Split["Split Heads"]
        Split --> L2Norm["Additional L2 Normalization"]
        L2Norm --> Scale["Apply Q,K Scaling Factors"]
        Scale --> Attn["Scaled Dot-Product Attention"]
        Attn --> Merge["Merge Heads"]
        Merge --> L2Out["L2 Normalized Output Projection"]
    end
```

### Key Features

1. **Parameter-free normalization**: Uses L2 normalization instead of LayerNorm
2. **Learned scaling factors**: Applies learnable scale factors to queries and keys
3. **Explicit scale control**: Uses a fixed scale of 1.0 for dot-product attention

The attention computation follows this sequence:
1. Project inputs to queries, keys, and values using normalized weights
2. Apply L2 normalization to queries and keys
3. Scale queries and keys with learnable scaling factors
4. Compute attention with fixed scale factor (1.0)

### Code Structure

The normalization is applied both at the weight level through `NormLinear` and at runtime:

```python
# Parametrize weights to always be L2 normalized
parametrize.register_parametrization(
    self.linear,
    'weight',
    L2Norm(dim = -1 if norm_dim_in else 0)
)

# Runtime normalization in attention mechanism
q, k = map(l2norm, (q, k))
q = q * self.q_scale
k = k * self.k_scale
```

Sources: [vit_pytorch/normalized_vit.py:62-111](), [vit_pytorch/normalized_vit.py:24-36]()

## Scalable Attention Variants

The ScalableViT architecture implements two specialized attention mechanisms designed to improve efficiency and performance:

1. **ScalableSelfAttention (SSA)**: Uses downsampling to reduce computational complexity
2. **InteractiveWindowedSelfAttention (IWSA)**: Combines windowed attention with a local interaction module

```mermaid
flowchart TD
    subgraph "ScalableViT Attention Variants"
        direction TB
        
        subgraph "ScalableSelfAttention (SSA)"
            SSAInput["Input Tokens"] --> SSANorm["Channel LayerNorm"]
            SSANorm --> SSAProj["Q,K,V Projections"]
            SSAProj --> SSADownsample["K,V Downsampling with Stride"]
            SSADownsample --> SSAAttn["Attention Computation"]
            SSAAttn --> SSAOut["Output Projection"]
        end
        
        subgraph "InteractiveWindowedSelfAttention (IWSA)"
            IWSAInput["Input Tokens"] --> IWSANorm["Channel LayerNorm"]
            IWSANorm --> IWSAProj["Q,K,V Projections"]
            IWSAProj --> IWSAWindow["Window Partitioning"]
            IWSAProj --> LIM["Local Interactive Module"]
            IWSAWindow --> IWSAAttn["Window Attention"]
            IWSAAttn --> IWSAMerge["Window Merge"]
            IWSAMerge --> IWSACombine["Combine with LIM Output"]
            LIM --> IWSACombine
            IWSACombine --> IWSAOut["Output Projection"]
        end
    end
```

### ScalableSelfAttention (SSA)

The key innovation in SSA is the use of strided convolution to downsample keys and values:

```python
self.to_k = nn.Conv2d(dim, dim_key * heads, reduction_factor, 
                      stride=reduction_factor, bias=False)
self.to_v = nn.Conv2d(dim, dim_value * heads, reduction_factor, 
                      stride=reduction_factor, bias=False)
```

This reduces the sequence length of keys and values by a factor of `reduction_factor², which significantly decreases computational cost when computing attention.

### InteractiveWindowedSelfAttention (IWSA)

IWSA combines two techniques:

1. **Windowed Attention**: Divides the input into non-overlapping windows and computes attention within each window
2. **Local Interactive Module**: A 3×3 convolution that captures local relationships between tokens

The outputs of both components are combined to form the final attention output. This approach helps balance local and global information processing.

### Code Structure

Both attention variants use the following general pattern:
1. Apply `ChanLayerNorm` normalization
2. Create queries, keys, and values with appropriate projections
3. Process according to the specific attention variant
4. Compute attention scores, apply softmax, and aggregate values
5. Merge heads and project to output dimension

Sources: [vit_pytorch/scalable_vit.py:71-125](), [vit_pytorch/scalable_vit.py:126-194]()

## Comparison of Attention Variants

This table highlights the key differences between the attention mechanism variants:

| Attention Variant | Key Innovation | Positional Encoding | Multi-Head Communication | Computational Efficiency |
|-------------------|----------------|---------------------|--------------------------|--------------------------|
| Standard Attention | Base implementation | Additive positional embeddings | Independent heads | O(n²d) |
| Rotary Attention (RvT) | 2D rotary embeddings | Integrated into attention | Independent heads | O(n²d) |
| Class-Attention (CaiT) | Talking heads + two-phase processing | Additive positional embeddings | Pre/post softmax mixing | O(n²d + h²) |
| Normalized Attention (nViT) | L2 normalization + learned scaling | L2-normalized positional embeddings | Independent heads | O(n²d) |
| ScalableSelfAttention | Key/value downsampling | Through PEG module | Independent heads | O((n/r)²d) where r is reduction factor |
| InteractiveWindowedSelfAttention | Window attention + local module | Through PEG module | Independent heads | O(w²d × n/w²) where w is window size |

### Implementation Detail Comparison

```mermaid
flowchart TD
    subgraph "Attention Implementation Comparison"
        direction TB
        
        subgraph "Query/Key Processing"
            Standard["Standard: Linear Projection"]
            Rotary["Rotary: Apply Rotation"]
            Class["CaiT: Pre-softmax Mixing"]
            Norm["nViT: L2 Normalize + Scale"]
            SSA["SSA: Downsample K,V"]
            IWSA["IWSA: Window Partitioning"]
        end
        
        subgraph "Output Processing"
            StandardOut["Standard: Linear Projection"]
            RotaryOut["Rotary: Standard Output"]
            ClassOut["CaiT: Post-softmax Mixing"]
            NormOut["nViT: L2 Normalize Output"]
            SSAOut["SSA: Standard Output"]
            IWSAOut["IWSA: Combine with LIM"]
        end
    end
```

Sources: [vit_pytorch/rvt.py:94-156](), [vit_pytorch/cait.py:61-103](), [vit_pytorch/normalized_vit.py:62-111](), [vit_pytorch/scalable_vit.py:71-125](), [vit_pytorch/scalable_vit.py:126-194]()

## Code Examples and API Usage

Here are examples of how each attention variant is initialized and configured:

### Rotary Attention (RvT)

```python
attention = Attention(
    dim=768,
    heads=12,
    dim_head=64,
    dropout=0.1,
    use_rotary=True,  # Enable rotary embeddings
    use_ds_conv=True, # Use depth-wise conv for queries
    conv_query_kernel=5
)
```

### Class-Attention (CaiT)

```python
patch_transformer = Transformer(
    dim=768, 
    depth=12, 
    heads=12, 
    dim_head=64, 
    mlp_dim=3072, 
    dropout=0.1
)

cls_transformer = Transformer(
    dim=768, 
    depth=2,  # Separate depth for class processing
    heads=12, 
    dim_head=64, 
    mlp_dim=3072, 
    dropout=0.1
)
```

### Normalized Attention (nViT)

```python
attention = Attention(
    dim=768,
    dim_head=64,
    heads=12,
    dropout=0.1
)
# L2 normalization and scaling happens internally
```

### Scalable Attention Variants

```python
ssa = ScalableSelfAttention(
    dim=768,
    heads=12,
    dim_key=32,
    dim_value=32,
    dropout=0.1,
    reduction_factor=2  # Downsample keys and values by factor of 2
)

iwsa = InteractiveWindowedSelfAttention(
    dim=768,
    window_size=7,  # Size of local attention windows
    heads=12,
    dim_key=32,
    dim_value=32,
    dropout=0.1
)
```

Sources: [vit_pytorch/rvt.py:94-156](), [vit_pytorch/cait.py:105-115](), [vit_pytorch/normalized_vit.py:62-111](), [vit_pytorch/scalable_vit.py:71-125](), [vit_pytorch/scalable_vit.py:126-194]()

## Performance Considerations

When choosing between attention variants, consider these performance tradeoffs:

1. **Computational Efficiency**:
   - ScalableSelfAttention offers the largest reduction in computation through downsampling
   - InteractiveWindowedSelfAttention scales linearly with sequence length
   - Other variants maintain the quadratic complexity of standard attention

2. **Memory Usage**:
   - Rotary Attention requires additional memory for positional embeddings
   - Class-Attention needs memory for the mixing matrices
   - Normalized Attention is memory-efficient due to parameter-free normalization

3. **Model Capabilities**:
   - Rotary Attention excels at capturing relative positional relationships
   - Class-Attention improves classification by specialized processing of the class token
   - Normalized Attention improves training stability, especially for deeper networks
   - ScalableViT variants balance efficiency with expressivity

Sources: [vit_pytorch/rvt.py](), [vit_pytorch/cait.py](), [vit_pytorch/normalized_vit.py](), [vit_pytorch/scalable_vit.py]()

---

# Page: RvT

# RvT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/normalized_vit.py](vit_pytorch/normalized_vit.py)
- [vit_pytorch/rvt.py](vit_pytorch/rvt.py)

</details>



## Purpose and Scope

This document details the Rotary Vision Transformer (RvT) implementation, a specialized Vision Transformer variant that incorporates rotary positional embeddings and optional depthwise separable convolutions. RvT enhances spatial relationship modeling in vision tasks by using rotation-based relative positional encoding.

## Overview

The Rotary Vision Transformer (RvT) extends the standard Vision Transformer architecture by integrating axial rotary embeddings for improved positional encoding. It focuses on capturing relative spatial relationships without requiring additional parameters for positional embeddings beyond the initial frequency allocation.

```mermaid
flowchart TD
    subgraph "RvT Architecture"
        Input["Image Input"] --> Patching["Patch Embedding"]
        Patching --> TokenCls["Add CLS Token"]
        TokenCls --> Transformer["Transformer with\nRotary Embeddings"]
        Transformer --> MLPHead["MLP Head"]
        MLPHead --> Output["Classification Output"]
    end

    subgraph "Key Innovations"
        RotEmb["AxialRotaryEmbedding"] -.-> Transformer
        DSConv["Optional Depthwise\nSeparable Convolutions"] -.-> Transformer
    end
```

Sources: [vit_pytorch/rvt.py:178-211]()

## Architecture Details

RvT follows the standard Vision Transformer paradigm but with significant modifications to the attention mechanism. The architecture processes images by first splitting them into fixed-size patches, projecting these patches to an embedding dimension, adding a classification token, and then processing them through a transformer encoder with rotary embeddings.

```mermaid
graph TD
    subgraph "RvT Model Components"
        Image["Input Image"] --> Patches["Image Patches"]
        Patches --> PatchEmbed["Patch Embeddings"]
        PatchEmbed --> Cat["Concatenate with CLS Token"]
        Cat --> TransformerBlock["Transformer Blocks"]
        TransformerBlock --> ClassToken["Extract CLS Token"]
        ClassToken --> MLPHead["MLP Head"]
        MLPHead --> Classes["Class Probabilities"]
        
        subgraph "Transformer Block Details"
            Attn["Rotary Attention"] --> AddNorm1["Add & Norm"]
            AddNorm1 --> FF["Feed Forward"]
            FF --> AddNorm2["Add & Norm"]
        end
        
        AxialRotEmb["Axial Rotary\nEmbedding"] -.-> Attn
    end
```

Sources: [vit_pytorch/rvt.py:178-211](), [vit_pytorch/rvt.py:158-174]()

### Key Components

#### 1. Axial Rotary Embeddings

The core innovation in RvT is the use of 2D rotary positional embeddings implemented in the `AxialRotaryEmbedding` class. This approach:

- Generates sinusoidal patterns separately for x and y dimensions
- Applies rotation to queries and keys in the attention mechanism
- Preserves relative positional information without additional learnable parameters

```mermaid
graph LR
    subgraph "AxialRotaryEmbedding"
        Scales["Frequency Scales"] --> XSeq["X-axis Sequences"]
        Scales --> YSeq["Y-axis Sequences"]
        XSeq --> Sin["Sin Values"]
        YSeq --> Sin
        XSeq --> Cos["Cos Values"]
        YSeq --> Cos
        Sin --> Output["sin, cos tensors"]
        Cos --> Output
    end
```

Sources: [vit_pytorch/rvt.py:20-47]()

#### 2. Attention with Rotary Embeddings

The attention mechanism in RvT incorporates the rotary embeddings and offers additional flexibility:

- Option to use rotary embeddings (`use_rotary` parameter)
- Option to use depthwise separable convolutions for query projection (`use_ds_conv` parameter)
- Special handling for the CLS token, which doesn't receive rotary embedding

```mermaid
flowchart TD
    subgraph "Attention with Rotary Embeddings"
        Input["Input Tokens"] --> Norm["Layer Norm"]
        Norm --> Queries["Generate Queries"]
        Norm --> KeysValues["Generate Keys & Values"]
        
        Queries --> QCls["Split CLS Token"]
        KeysValues --> KCls["Split CLS Token"]
        
        QCls --> ApplyRotary["Apply Rotary Embeddings"]
        KCls --> ApplyRotary
        
        ApplyRotary --> MergeTokens["Merge with CLS Token"]
        MergeTokens --> Attention["Scaled Dot-Product Attention"]
        Attention --> Output["Attention Output"]
    end
```

Sources: [vit_pytorch/rvt.py:94-156]()

#### 3. Depthwise Separable Convolutions

As an optional feature, RvT can use depthwise separable convolutions for the query projection in the attention mechanism:

- Implemented through the `SpatialConv` and `DepthWiseConv2d` classes
- Processes spatial tokens (excluding CLS token) using 2D convolutions
- Enhances local feature extraction while maintaining global context through attention

Sources: [vit_pytorch/rvt.py:49-73]()

## Implementation Details

### Class Hierarchy

The RvT implementation consists of several interconnected classes:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `RvT` | Main model class | Patch embedding, transformer, classification head |
| `Transformer` | Stacks transformer blocks | Contains attention and feedforward layers |
| `Attention` | Self-attention mechanism | Incorporates rotary embeddings, optional convolutions |
| `AxialRotaryEmbedding` | Generates positional information | Creates 2D rotary embeddings |
| `SpatialConv` | Processes spatial tokens | Uses depthwise convolutions |
| `DepthWiseConv2d` | Efficient convolution | Separates depth and spatial dimensions |
| `FeedForward` | Token transformation | Includes GELU activation, optional GLU |

Sources: [vit_pytorch/rvt.py]()

### Key Parameters

The `RvT` class accepts several important parameters:

```python
RvT(
    image_size,        # Size of input images
    patch_size,        # Size of each image patch
    num_classes,       # Number of output classes
    dim,               # Model dimension
    depth,             # Number of transformer layers
    heads,             # Number of attention heads
    mlp_dim,           # Dimension of MLP in transformer
    channels=3,        # Number of image channels
    dim_head=64,       # Dimension of each attention head
    dropout=0.,        # Dropout rate
    emb_dropout=0.,    # Embedding dropout rate
    use_rotary=True,   # Whether to use rotary embeddings
    use_ds_conv=True,  # Whether to use depthwise separable convolutions
    use_glu=True       # Whether to use Gated Linear Units in FFN
)
```

Sources: [vit_pytorch/rvt.py:178-198]()

### Processing Flow

The overall processing flow of RvT is as follows:

1. Input image is divided into patches and embedded into tokens
2. A classification (CLS) token is prepended to the sequence
3. The transformer processes the tokens with rotary positional embeddings
4. The CLS token is extracted and passed through an MLP head
5. The output represents class probabilities

```mermaid
sequenceDiagram
    participant Img as Image
    participant Patch as Patch Embedding
    participant Trans as Transformer
    participant Cls as Classification Head

    Img->>Patch: Split into patches
    Patch->>Patch: Project to embedding dimension
    Patch->>Trans: Add CLS token
    Trans->>Trans: Generate rotary embeddings
    
    loop For each transformer layer
        Trans->>Trans: Apply rotary attention
        Trans->>Trans: Apply feedforward network
    end
    
    Trans->>Cls: Extract CLS token
    Cls->>Cls: Process through MLP head
```

Sources: [vit_pytorch/rvt.py:199-211]()

## Technical Details

### Rotary Embeddings Implementation

The rotary embeddings in RvT are implemented through the `rotate_every_two` function and the `AxialRotaryEmbedding` class. The function applies rotation to pairs of elements in a tensor, while the class generates the sinusoidal patterns used for rotation.

The rotation operation works by:
1. Reshaping the input tensor to group adjacent dimensions in pairs
2. For each pair (x, y), computing (-y, x) which is equivalent to a 90° rotation
3. Reshaping back to the original tensor shape

Sources: [vit_pytorch/rvt.py:13-18](), [vit_pytorch/rvt.py:20-47]()

### Attention Mechanism

The attention mechanism in RvT combines standard multi-head attention with rotary embeddings and optional depthwise separable convolutions for the query projection. The important aspects of this implementation include:

- Layer normalization before attention computation
- Special handling for the CLS token (it doesn't receive rotary embeddings)
- Option to use depthwise separable convolutions for the query projection
- Support for partial rotary embeddings (when rotary dimension < head dimension)

Sources: [vit_pytorch/rvt.py:94-156]()

## Usage Example

To use the RvT model in your projects:

```python
from vit_pytorch import RvT

# Create an RvT model
model = RvT(
    image_size = 224,        # Input image size
    patch_size = 16,         # Patch size
    num_classes = 1000,      # Number of classes
    dim = 512,               # Model dimension
    depth = 6,               # Number of transformer layers
    heads = 8,               # Number of attention heads
    mlp_dim = 1024,          # MLP dimension
    use_rotary = True,       # Enable rotary embeddings
    use_ds_conv = True       # Enable depthwise separable convolutions
)

# Forward pass with a batch of images
preds = model(images)  # images shape: [batch_size, channels, height, width]
```

The key advantages of RvT compared to standard ViT include:
- Better handling of spatial relationships through rotary embeddings
- Potential for improved performance on tasks requiring spatial understanding
- Option for enhanced local feature extraction through depthwise separable convolutions

Sources: [vit_pytorch/rvt.py:178-211]()

---

# Page: CaiT

# CaiT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/cait.png](images/cait.png)
- [vit_pytorch/cait.py](vit_pytorch/cait.py)

</details>



## Purpose and Scope

This document describes the CaiT (Class-Attention in Image Transformers) model as implemented in the vit-pytorch repository. CaiT is a variant of the Vision Transformer that introduces a novel "class-attention" mechanism, separating the processing of patch tokens and class tokens into two sequential stages, which improves both performance and scalability for deeper networks.

For information about standard Vision Transformer implementations, see [Vision Transformer (ViT)](#2.1).

## Architecture Overview

CaiT builds upon the standard Vision Transformer architecture with several key innovations that enhance its performance for image classification tasks:

1. **Two-stage processing**: Separates the processing of image patches from the classification token
2. **Talking heads attention**: Introduces cross-head parameter matrices that facilitate information exchange between attention heads
3. **Layer scale**: Employs depth-dependent scaling of residual connections to stabilize training of deeper networks

### Key Architectural Differences

```mermaid
flowchart TD
    subgraph "Standard ViT"
        v_input["Image Input"] --> v_patchemb["Patch Embedding"]
        v_patchemb --> v_addcls["Add CLS Token"]
        v_addcls --> v_trans["Transformer Blocks"]
        v_trans --> v_mlp["Classification MLP"]
    end

    subgraph "CaiT"
        c_input["Image Input"] --> c_patchemb["Patch Embedding"]
        c_patchemb --> c_pattrans["Patch Transformer\nProcesses only patch tokens"]
        c_pattrans --> c_addcls["Add CLS Token"]
        c_addcls --> c_clstrans["Class Transformer\nUses patch tokens as context"]
        c_clstrans --> c_mlp["Classification MLP"]
    end
```

Sources: [vit_pytorch/cait.py:124-178]()

### Talking Heads Attention Mechanism

```mermaid
flowchart LR
    subgraph "Standard Attention"
        sa_q["Q"] --> sa_attn["Attention Scores"]
        sa_k["K"] --> sa_attn
        sa_attn --> sa_softmax["Softmax"]
        sa_softmax --> sa_weighted["Weighted Sum"]
        sa_v["V"] --> sa_weighted
    end

    subgraph "Talking Heads Attention"
        q["Query"] --> qh["Split into\nHeads"]
        k["Key"] --> kh["Split into\nHeads"]
        v["Value"] --> vh["Split into\nHeads"]
        
        qh --> attn["Compute\nAttention Scores"]
        kh --> attn
        
        attn --> mix_pre["Mix Heads\nPre-Softmax"]
        mix_pre --> softmax["Softmax"]
        softmax --> mix_post["Mix Heads\nPost-Softmax"]
        
        mix_post --> weighted["Weighted Sum"]
        vh --> weighted
        
        weighted --> out["Concat & Project"]
    end
```

Sources: [vit_pytorch/cait.py:61-103]()

## Implementation Details

CaiT is implemented with a clear separation of concerns and specialized components for each aspect of the architecture.

### Core Components

```mermaid
classDiagram
    class CaiT {
        +to_patch_embedding
        +pos_embedding
        +cls_token
        +patch_transformer
        +cls_transformer
        +mlp_head
        +forward(img)
    }
    
    class Transformer {
        +layers
        +layer_dropout
        +forward(x, context)
    }
    
    class Attention {
        +heads
        +scale
        +norm
        +to_q
        +to_kv
        +mix_heads_pre_attn
        +mix_heads_post_attn
        +to_out
        +forward(x, context)
    }
    
    class LayerScale {
        +scale
        +fn
        +forward(x)
    }
    
    class FeedForward {
        +net
        +forward(x)
    }
    
    CaiT --> Transformer: uses
    Transformer --> LayerScale: contains
    LayerScale --> Attention: wraps
    LayerScale --> FeedForward: wraps
```

Sources: [vit_pytorch/cait.py:31-178]()

### Processing Flow

```mermaid
sequenceDiagram
    participant Image as Input Image
    participant Patch as Patch Embedding
    participant PT as Patch Transformer
    participant CLS as CLS Token
    participant CT as Class Transformer
    participant MLP as MLP Head
    
    Image->>Patch: Split image into patches & embed
    Patch->>Patch: Add positional embeddings
    Patch->>PT: Process patch tokens
    PT->>PT: Self-attention between patch tokens
    CLS->>CT: Initialize class token
    PT->>CT: Provide processed patch tokens as context
    CT->>CT: Self-attention for class token with patch context
    CT->>MLP: Extract class token
    MLP->>MLP: Classify
```

Sources: [vit_pytorch/cait.py:166-178]()

### Key Implementation Features

1. **Layer Scale**: A mechanism that scales the output of each attention and feed-forward block by a learnable parameter. The initial value of this parameter depends on the depth of the layer, allowing deeper networks to train more stably.

```
if depth <= 18:
    init_eps = 0.1
elif depth > 18 and depth <= 24:
    init_eps = 1e-5
else:
    init_eps = 1e-6
```

Sources: [vit_pytorch/cait.py:31-45]()

2. **Talking Heads Attention**: The attention mechanism allows information exchange between different attention heads through learnable mixing matrices.

```
dots = einsum('b h i j, h g -> b g i j', dots, self.mix_heads_pre_attn)    # pre-softmax
attn = einsum('b h i j, h g -> b g i j', attn, self.mix_heads_post_attn)   # post-softmax
```

Sources: [vit_pytorch/cait.py:94-99]()

3. **Two-Stage Processing**: The model first processes all patch tokens through the patch transformer, then processes the class token separately with the processed patch tokens as context.

```
x = self.patch_transformer(x)
cls_tokens = repeat(self.cls_token, '() n d -> b n d', b = b)
x = self.cls_transformer(cls_tokens, context = x)
```

Sources: [vit_pytorch/cait.py:173-176]()

4. **Layer Dropout**: CaiT implements stochastic depth by randomly dropping layers during training, improving regularization and generalization.

```python
def dropout_layers(layers, dropout):
    if dropout == 0:
        return layers

    num_layers = len(layers)
    to_drop = torch.zeros(num_layers).uniform_(0., 1.) < dropout

    # make sure at least one layer makes it
    if all(to_drop):
        rand_index = randrange(num_layers)
        to_drop[rand_index] = False

    layers = [layer for (layer, drop) in zip(layers, to_drop) if not drop]
    return layers
```

Sources: [vit_pytorch/cait.py:14-27](), [vit_pytorch/cait.py:116-121]()

## Usage Example

The CaiT model can be instantiated with various parameters to control its architecture and behavior:

```python
from vit_pytorch import CaiT

model = CaiT(
    image_size = 224,        # Input image size
    patch_size = 16,         # Patch size
    num_classes = 1000,      # Number of output classes
    dim = 768,               # Embedding dimension
    depth = 24,              # Number of transformer layers for patches
    cls_depth = 2,           # Number of transformer layers for class token
    heads = 16,              # Number of attention heads
    mlp_dim = 3072,          # Hidden dimension of the MLP
    dropout = 0.1,           # Dropout probability
    emb_dropout = 0.1,       # Embedding dropout probability
    layer_dropout = 0.05     # Layer dropout probability
)

# Forward pass
img = torch.randn(1, 3, 224, 224)
logits = model(img)  # Shape: [1, 1000]
```

Sources: [vit_pytorch/cait.py:124-178]()

## Performance Characteristics

CaiT provides several advantages over standard Vision Transformers:

1. **Improved performance for deeper networks**: The layer scaling mechanism allows building deeper transformer networks without the optimization difficulties typically encountered.

2. **Better representation learning**: Separating the processing of patch tokens from the class token improves the quality of the learned representations.

3. **Reduced computational overhead**: The class transformer only needs to process a single token (the class token), making this part of the model more efficient.

| Configuration | Parameters | Top-1 Accuracy (ImageNet) |
|---------------|------------|---------------------------|
| CaiT-XS24     | 26.6M      | 82.7%                     |
| CaiT-S24      | 46.9M      | 83.5%                     |
| CaiT-S36      | 68.2M      | 83.9%                     |
| CaiT-M36      | 270.9M     | 85.1%                     |
| CaiT-M48      | 356.0M     | 85.2%                     |

Note: These are reference values from the original paper and may vary in actual implementation.

## Related Models

Within the vit-pytorch repository, CaiT can be compared with:

- [Vision Transformer (ViT)](#2.1): The base model upon which CaiT builds, which processes class and patch tokens together.
- [XCiT](#3.3.3): Another attention-variant that uses cross-covariance attention instead of self-attention.
- [DeepViT](#3.3.1): Another approach to building deeper transformer networks.

Sources: [vit_pytorch/cait.py:124-178]()

---

# Page: ScalableViT and Patch Merger

# ScalableViT and Patch Merger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/patch_merger.png](images/patch_merger.png)
- [images/scalable-vit-1.png](images/scalable-vit-1.png)
- [images/scalable-vit-2.png](images/scalable-vit-2.png)
- [vit_pytorch/scalable_vit.py](vit_pytorch/scalable_vit.py)
- [vit_pytorch/vit_with_patch_merger.py](vit_pytorch/vit_with_patch_merger.py)

</details>



This document covers two Vision Transformer variants in the vit-pytorch library: ScalableViT and Vision Transformer with Patch Merger. Both architectures aim to improve the efficiency and scalability of Vision Transformers through different approaches to token reduction and attention mechanisms.

## 1. Overview

### ScalableViT

ScalableViT is a hierarchical vision transformer that combines two types of attention mechanisms - Scalable Self Attention (SSA) and Interactive Windowed Self Attention (IWSA) - to process images efficiently at multiple scales. It employs a stage-based architecture with progressive downsampling between stages.

### Patch Merger

Patch Merger is a token reduction mechanism that can be integrated into a standard Vision Transformer. It uses learnable query vectors to consolidate information from multiple tokens into a smaller set, reducing computational complexity in later transformer layers.

Sources: [vit_pytorch/scalable_vit.py](), [vit_pytorch/vit_with_patch_merger.py]()

## 2. ScalableViT Architecture

ScalableViT processes images through multiple stages, with each stage operating at a different resolution. The architecture efficiently handles multi-scale feature learning using specialized attention mechanisms.

### Component Architecture

```mermaid
flowchart TB
    subgraph "ScalableViT"
        direction TB
        patches["to_patches<br/>7x7 Conv, stride 4"] --> stage1[Stage 1]
        stage1 --> downsample1[Downsample]
        downsample1 --> stage2[Stage 2]
        stage2 --> downsample2[Downsample]
        downsample2 --> stage3[Stage 3]
        stage3 --> mlpHead["MLP Head<br/>Pooling + Classification"]
        
        subgraph "Each Stage Contains"
            direction TB
            transformer["Transformer Block"] --> layerNorm["Layer Normalization"]
            
            subgraph "Transformer Block"
                direction TB
                ssa["Scalable Self Attention"] --> ff1["Feed Forward"]
                ff1 --> peg["Position Encoding Generator<br/>(First block only)"]
                peg --> iwsa["Interactive Windowed Self Attention"]
                iwsa --> ff2["Feed Forward"]
            end
        end
    end
```

Sources: [vit_pytorch/scalable_vit.py:240-304]()

### Key Components

#### Scalable Self Attention (SSA)

SSA is an attention mechanism that uses downsampled key and value projections to reduce computational complexity. The reduction factor parameter controls the degree of downsampling.

```mermaid
flowchart LR
    subgraph "ScalableSelfAttention"
        direction TB
        input["Input Features"] --> norm["Channel Layer Norm"]
        norm --> q["Query Projection<br/>Conv 1x1"]
        norm --> k["Key Projection<br/>Conv RxR, stride R"]
        norm --> v["Value Projection<br/>Conv RxR, stride R"]
        
        q --> split_q["Split Heads"]
        k --> split_k["Split Heads"]
        v --> split_v["Split Heads"]
        
        split_q & split_k --> attn["Compute Attention<br/>QK^T / sqrt(d)"]
        attn --> softmax["Softmax"]
        softmax & split_v --> matmul["Matrix Multiply"]
        matmul --> merge["Merge Heads"]
        merge --> out["Output Projection<br/>Conv 1x1"]
    end
```

Sources: [vit_pytorch/scalable_vit.py:71-124]()

#### Interactive Windowed Self Attention (IWSA)

IWSA divides the feature map into windows and computes self-attention within each window, complemented by a local interactive module that captures interactions between neighboring pixels.

```mermaid
flowchart TB
    subgraph "InteractiveWindowedSelfAttention"
        direction TB
        input["Input Features"] --> norm["Channel Layer Norm"]
        
        norm --> lim["Local Interactive Module<br/>Conv 3x3"]
        
        norm --> q["Query Projection<br/>Conv 1x1"]
        norm --> k["Key Projection<br/>Conv 1x1"]
        norm --> v["Value Projection<br/>Conv 1x1"]
        
        q & k & v --> windows["Divide into Windows"]
        windows --> attn["Window Self-Attention"]
        attn --> unwindow["Restore Spatial Dimensions"]
        
        unwindow & lim --> add["Add"]
        add --> out["Output Projection<br/>Conv 1x1"]
    end
```

Sources: [vit_pytorch/scalable_vit.py:126-194]()

### ScalableViT Transformer Block

Each transformer block in ScalableViT combines SSA and IWSA with feed-forward networks and positional encodings:

```mermaid
flowchart TB
    input["Input Features"] --> ssa["Scalable Self Attention"]
    ssa --> add1["+"]
    input --> add1
    add1 --> ff1["Feed Forward"]
    ff1 --> add2["+"]
    add1 --> add2
    
    add2 --> cond{{"First Block?"}}
    cond -->|"Yes"| peg["Position Encoding Generator"]
    cond -->|"No"| skip[" "]
    peg & skip --> next[" "]
    
    next --> iwsa["Interactive Windowed Self Attention"]
    iwsa --> add3["+"]
    next --> add3
    add3 --> ff2["Feed Forward"]
    ff2 --> add4["+"]
    add3 --> add4
    add4 --> output["Output Features"]
```

Sources: [vit_pytorch/scalable_vit.py:196-238]()

## 3. Patch Merger Mechanism

The Patch Merger is a token reduction technique that consolidates information from a large number of tokens into a smaller set of tokens using a learnable attention-based aggregation.

### Patch Merger Concept

```mermaid
flowchart TB
    subgraph "PatchMerger"
        direction TB
        input["Input Tokens<br/>(N tokens)"] --> norm["Layer Norm"]
        norm & queries["Learnable Query Vectors<br/>(M tokens, M < N)"] --> sim["Compute Similarity<br/>QK^T * scale"]
        sim --> attn["Softmax Attention"]
        attn & norm --> agg["Aggregate Tokens<br/>Attention * V"]
        agg --> output["Output Tokens<br/>(M tokens)"]
    end
```

Sources: [vit_pytorch/vit_with_patch_merger.py:20-31]()

### Patch Merger Integration with Vision Transformer

The Patch Merger is integrated into a Vision Transformer at a specific layer (by default, halfway through the transformer):

```mermaid
flowchart TB
    subgraph "Vision Transformer with Patch Merger"
        direction TB
        input["Image"] --> embedding["Patch Embedding"]
        embedding --> pos["Add Position Embedding"]
        pos --> blocks["Transformer Blocks 1 to K"]
        blocks --> merger["Patch Merger<br/>Reduces N tokens to M tokens"]
        merger --> remaining["Transformer Blocks K+1 to D"]
        remaining --> norm["Layer Norm"]
        norm --> mlp["MLP Head"]
        mlp --> output["Class Probabilities"]
    end
```

Sources: [vit_pytorch/vit_with_patch_merger.py:83-105](), [vit_pytorch/vit_with_patch_merger.py:107-144]()

## 4. Implementation Details

### ScalableViT Implementation

The ScalableViT class takes several key parameters:

```
ScalableViT(
    num_classes,      # Number of output classes
    dim,              # Base dimension
    depth,            # Tuple of depths for each stage
    heads,            # Number of attention heads
    reduction_factor, # Reduction factor for SSA
    window_size=None, # Window size for IWSA
    ...
)
```

The model supports multi-stage processing with different hyperparameters per stage:

1. Initial patch embedding using a 7x7 convolution with stride 4
2. Multiple stages of transformer blocks
3. Downsampling between stages (except the last)
4. Final pooling and classification head

Sources: [vit_pytorch/scalable_vit.py:240-304]()

### Patch Merger Implementation

The PatchMerger class is implemented with the following logic:

1. Normalize input tokens with Layer Normalization
2. Compute similarity between learnable query vectors and input tokens
3. Apply softmax to get attention weights
4. Use attention weights to aggregate tokens into a reduced set

The ViT with Patch Merger is constructed as:

```
ViT(
    image_size,          # Input image size
    patch_size,          # Patch size for embedding
    num_classes,         # Number of output classes
    dim,                 # Model dimension
    depth,               # Number of transformer blocks
    heads,               # Number of attention heads
    mlp_dim,             # MLP hidden dimension
    patch_merge_layer,   # Which layer to apply patch merging
    patch_merge_num_tokens, # Number of tokens after merging
    ...
)
```

Sources: [vit_pytorch/vit_with_patch_merger.py:20-31](), [vit_pytorch/vit_with_patch_merger.py:107-144]()

## 5. Usage Examples

### ScalableViT Usage

```python
from vit_pytorch import ScalableViT

model = ScalableViT(
    num_classes = 1000,
    dim = 64,                 # base dimension
    depth = (2, 2, 20),       # layers per stage
    heads = (2, 4, 8),        # heads per stage
    reduction_factor = 4,     # reduction factor for SSA
    window_size = 7           # window size for IWSA
)

# Forward pass
pred = model(img)  # img has shape [batch_size, channels, height, width]
```

### ViT with Patch Merger Usage

```python
from vit_pytorch import ViT

model = ViT(
    image_size = 256,
    patch_size = 16,
    num_classes = 1000,
    dim = 512,
    depth = 12,
    heads = 8,
    mlp_dim = 1024,
    patch_merge_layer = 6,     # apply patch merger after 6th transformer block
    patch_merge_num_tokens = 8  # reduce to 8 tokens after patch merger
)

# Forward pass
pred = model(img)  # img has shape [batch_size, channels, height, width]
```

Sources: [vit_pytorch/scalable_vit.py:240-304](), [vit_pytorch/vit_with_patch_merger.py:107-144]()

## 6. Key Characteristics and Benefits

### ScalableViT

- **Hierarchical Processing**: Multi-stage design with increasing feature dimensions
- **Dual Attention Mechanisms**: Combines scalable and windowed attention for efficiency
- **Progressive Downsampling**: Reduces spatial dimensions between stages
- **Configurable Per-Stage**: Different hyperparameters can be set for each stage

### Patch Merger

- **Token Reduction**: Reduces sequence length in the middle of processing
- **Attention-Based Aggregation**: Uses learnable queries to intelligently merge tokens
- **Computational Efficiency**: Reduces computation in later transformer blocks
- **Maintains Performance**: Preserves important information while reducing tokens

Sources: [vit_pytorch/scalable_vit.py](), [vit_pytorch/vit_with_patch_merger.py]()

## 7. Relationship to Other ViT Variants

```mermaid
graph TD
    baseViT["Base Vision Transformer"]
    
    baseViT --> scalableViT["ScalableViT<br/>Hierarchical processing with<br/>dual attention mechanisms"]
    baseViT --> patchMergerViT["ViT with Patch Merger<br/>Token reduction via<br/>learnable aggregation"]
    
    baseViT --> hierarchical["Hierarchical ViTs<br/>(PiT, NesT, etc.)"]
    baseViT --> efficient["Efficient ViTs<br/>(MobileViT, LeViT, etc.)"]
    
    hierarchical -.-> scalableViT
    efficient -.-> scalableViT
    
    baseViT --> windowedViTs["Windowed Attention ViTs<br/>(Swin Transformer, etc.)"]
    windowedViTs -.-> scalableViT
    
    baseViT --> tokenReduction["Token Reduction Methods"]
    tokenReduction -.-> patchMergerViT
```

ScalableViT combines concepts from hierarchical ViTs, efficient ViTs, and windowed attention approaches. The Patch Merger mechanism represents a novel token reduction approach that can be integrated with standard Vision Transformers.

Sources: [vit_pytorch/scalable_vit.py](), [vit_pytorch/vit_with_patch_merger.py]()

---

# Page: Mobile and Efficient Variants

# Mobile and Efficient Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/max-vit.png](images/max-vit.png)
- [vit_pytorch/crossformer.py](vit_pytorch/crossformer.py)
- [vit_pytorch/levit.py](vit_pytorch/levit.py)
- [vit_pytorch/max_vit.py](vit_pytorch/max_vit.py)
- [vit_pytorch/max_vit_with_registers.py](vit_pytorch/max_vit_with_registers.py)
- [vit_pytorch/regionvit.py](vit_pytorch/regionvit.py)

</details>



This document explains the lightweight and efficient Vision Transformer variants implemented in the vit-pytorch library. These models are designed for deployment on resource-constrained devices like mobile phones or edge devices where compute and memory limitations require optimized architectures. For specialized variants focused on specific data types, see [Special Purpose Variants](#4).

## Introduction

Vision Transformers are powerful but can be computationally expensive. The variants in this section introduce architectural modifications that maintain accuracy while reducing computation and parameter count. Common optimization techniques include:

- Convolutional stems and hybrid architectures
- Hierarchical feature processing
- Efficient attention mechanisms
- MobileNet-inspired designs (depthwise separable convolutions)

```mermaid
flowchart TD
    subgraph "Efficiency Strategies"
        ConvStem["Convolutional Stem<br>Replace patch embedding with conv layers"]
        HierFeat["Hierarchical Features<br>Process at multiple resolutions"]
        EffAttn["Efficient Attention<br>Window-based or specialized patterns"]
        MbConv["MBConv Blocks<br>Depthwise separable convolutions"]
    end
    
    subgraph "Mobile ViT Variants"
        LeViT["LeViT<br>Lightweight Vision Transformer"]
        MaxViT["MaxViT<br>MBConv + Transformer fusion"]
        RegionViT["RegionViT<br>Region-to-local processing"]
        CrossFormer["CrossFormer<br>Multi-scale feature processing"]
    end
    
    ConvStem --> LeViT
    HierFeat --> LeViT
    HierFeat --> CrossFormer
    HierFeat --> RegionViT
    EffAttn --> LeViT
    EffAttn --> MaxViT
    EffAttn --> RegionViT
    MbConv --> MaxViT
```

Sources: [vit_pytorch/levit.py](), [vit_pytorch/max_vit.py](), [vit_pytorch/regionvit.py](), [vit_pytorch/crossformer.py]()

## LeViT (Lightweight Vision Transformer)

LeViT is a hybrid CNN-transformer architecture designed for fast inference, especially on mobile devices. It uses a convolutional stem followed by multiple transformer stages with gradual downsampling.

### Key Features

- **Convolutional Embedding**: Uses a 4-layer convolutional stem with strided convolutions to downsample the input by 16×
- **Hierarchical Structure**: Multi-stage design with different dimensions and transformer depths
- **Efficient Attention**: Employs positional bias embedding and downsampling in the query projection
- **Distillation Support**: Optional distillation head for knowledge distillation from a teacher model

### Architecture

```mermaid
classDiagram
    class LeViT {
        +conv_embedding
        +backbone
        +pool
        +mlp_head
        +distill_head
        +forward(img)
    }
    
    class Transformer {
        +layers
        +attn_residual
        +forward(x)
    }
    
    class Attention {
        +heads
        +scale
        +to_q, to_k, to_v
        +pos_bias
        +apply_pos_bias(fmap)
        +forward(x)
    }
    
    class FeedForward {
        +net
        +forward(x)
    }
    
    LeViT --> "4" Transformer : backbone
    Transformer --> "*" Attention : contains
    Transformer --> "*" FeedForward : contains
    LeViT --> "1" DistillHead : optional
```

LeViT follows this processing flow:

1. Input images are processed through the convolutional embedding
2. The resulting feature maps are fed through multiple transformer stages
3. Features are pooled globally and passed to classification head(s)

Sources: [vit_pytorch/levit.py:129-195]()

### Implementation Details

LeViT's convolutional stem consists of 4 convolutional layers with stride 2, reducing spatial dimensions by 16× total:

```python
self.conv_embedding = nn.Sequential(
    nn.Conv2d(3, 32, 3, stride = 2, padding = 1),
    nn.Conv2d(32, 64, 3, stride = 2, padding = 1),
    nn.Conv2d(64, 128, 3, stride = 2, padding = 1),
    nn.Conv2d(128, dims[0], 3, stride = 2, padding = 1)
)
```

The transformer layers use a specialized attention mechanism with positional bias and a batch normalization-based feed-forward network:

```mermaid
flowchart LR
    subgraph "LeViT Architecture"
        ImgInput["Image Input"]
        ConvStem["Convolutional Stem<br>(4 Conv layers)"]
        Stage1["Stage 1<br>Transformer Blocks"]
        Stage2["Stage 2<br>Transformer Blocks"]
        Stage3["Stage 3<br>Transformer Blocks"]
        AvgPool["Global Average<br>Pooling"]
        ClassHead["Classification<br>Head"]
        DistHead["Distillation<br>Head (optional)"]
        
        ImgInput --> ConvStem
        ConvStem --> Stage1
        Stage1 --> Stage2
        Stage2 --> Stage3
        Stage3 --> AvgPool
        AvgPool --> ClassHead
        AvgPool --> DistHead
    end
```

Sources: [vit_pytorch/levit.py:40-108](), [vit_pytorch/levit.py:110-127](), [vit_pytorch/levit.py:153-158]()

## MaxViT (Maximum Vision Transformer)

MaxViT combines MBConv blocks (from MobileNetV2) with transformer attention mechanisms for an efficient architecture. It uses both local (block) and global (grid) attention patterns.

### Key Features

- **Hybrid Architecture**: Alternates between MBConv blocks and transformer blocks
- **Dual Attention Pattern**: Uses both block-like and grid-like attention for local and global feature extraction
- **MBConv**: Uses depthwise separable convolutions with squeeze-and-excitation for efficiency
- **Progressive Scaling**: Increases channel dimensions through stages while reducing spatial dimensions

### Architecture Components

```mermaid
classDiagram
    class MaxViT {
        +conv_stem
        +layers
        +mlp_head
        +forward(x)
    }
    
    class MBConv {
        +hidden_dim
        +conv layers
        +squeeze-excitation
        +batch normalization
    }
    
    class Attention {
        +heads
        +scale
        +rel_pos_bias
        +forward(x)
    }
    
    class FeedForward {
        +norm
        +linear layers
        +GELU
        +dropout
    }
    
    MaxViT --> "1" ConvStem
    MaxViT --> "*" MBConv
    MaxViT --> "*" Attention : "Block-like"
    MaxViT --> "*" Attention : "Grid-like"
    MaxViT --> "*" FeedForward
    MaxViT --> "1" MLPHead
```

### Processing Flow

MaxViT processes inputs through the following steps:

1. Initial feature extraction with convolutional stem
2. Multiple stages of processing, each containing:
   - MBConv block (with optional downsampling)
   - Block-like attention (window-based local attention)
   - Feed-forward network
   - Grid-like attention (rearranging windows for global context)
   - Another feed-forward network
3. Global average pooling and classification

```mermaid
flowchart TD
    subgraph "MaxViT Processing Block"
        Input["Input Features"]
        MBConvB["MBConv Block<br>Efficient Convolutions"]
        BlockAttn["Block Attention<br>Local Context"]
        BlockFF["Block FeedForward"]
        GridAttn["Grid Attention<br>Global Context"]
        GridFF["Grid FeedForward"]
        Output["Output Features"]
        
        Input --> MBConvB
        MBConvB --> BlockAttn
        BlockAttn --> BlockFF
        BlockFF --> GridAttn
        GridAttn --> GridFF
        GridFF --> Output
    end
```

Sources: [vit_pytorch/max_vit.py:85-117](), [vit_pytorch/max_vit.py:121-206](), [vit_pytorch/max_vit.py:208-291]()

### MBConv Block

The MBConv (Mobile Inverted Bottleneck Convolution) block is a key efficiency component:

- Expands channels first (increasing expressivity)
- Uses depthwise separable convolutions (reducing parameters)
- Includes squeeze-excitation (focusing on important channels)
- Projects back to output dimension

```mermaid
flowchart LR
    subgraph "MBConv Block"
        In["Input<br>dim_in"]
        Expand["Expansion<br>1x1 Conv"]
        DepthConv["Depthwise Conv<br>3x3 Groups=hidden_dim"]
        SE["Squeeze-Excitation<br>Channel Attention"]
        Project["Projection<br>1x1 Conv"]
        Out["Output<br>dim_out"]
        
        In --> Expand
        Expand --> DepthConv
        DepthConv --> SE
        SE --> Project
        Project --> Out
    end
```

Sources: [vit_pytorch/max_vit.py:42-117]()

## CrossFormer and RegionViT

Besides LeViT and MaxViT, the library implements other efficient transformer variants including CrossFormer and RegionViT, each with their own efficiency strategies.

### CrossFormer

CrossFormer uses a multi-scale approach with cross-embedding layers that process inputs at different spatial scales.

Key features:
- **Cross-Embed Layer**: Processes input through parallel convolutional paths with different kernel sizes
- **Short and Long Attention**: Dedicated attention modules for local and distant interactions
- **Dynamic Positional Bias**: Learned position encoding based on relative positions

```mermaid
flowchart TD
    subgraph "CrossFormer"
        Input["Image Input"]
        CrossEmbed["Cross-Embed Layer<br>Multi-scale Processing"]
        ShortAttn["Short Attention<br>Local Context"]
        ShortFF["FeedForward"]
        LongAttn["Long Attention<br>Global Context"]
        LongFF["FeedForward"]
        Output["Output Features"]
        
        Input --> CrossEmbed
        CrossEmbed --> ShortAttn
        ShortAttn --> ShortFF
        ShortFF --> LongAttn
        LongAttn --> LongFF
        LongFF --> Output
    end
```

Sources: [vit_pytorch/crossformer.py:14-36](), [vit_pytorch/crossformer.py:78-172](), [vit_pytorch/crossformer.py:174-204]()

### RegionViT

RegionViT processes images at two levels - local tokens and region tokens - allowing for efficient hierarchical processing.

Key features:
- **Dual Token Approach**: Local tokens for fine details, region tokens for broader context
- **Region-to-Local Transformer**: Efficiently relates information between local and region tokens
- **Progressive Downsampling**: Gradually reduces spatial dimensions while increasing channels
- **Positional Bias**: Uses relative positional bias for more efficient attention

```mermaid
flowchart TD
    subgraph "RegionViT"
        Input["Image Input"]
        LocalEnc["Local Encoder<br>Fine-grained Features"]
        RegionEnc["Region Encoder<br>Coarse Features"]
        R2L["Region-to-Local<br>Transformer"]
        PEG["Positional Encoding<br>Generator (optional)"]
        Down["Downsampling<br>(if needed)"]
        Output["Output Features"]
        
        Input --> LocalEnc
        Input --> RegionEnc
        LocalEnc --> R2L
        RegionEnc --> R2L
        R2L --> PEG
        PEG --> Down
        Down --> Output
    end
```

Sources: [vit_pytorch/regionvit.py:114-190](), [vit_pytorch/regionvit.py:194-281]()

## Comparison of Efficient Variants

The following table compares key characteristics of the mobile and efficient Vision Transformer variants:

| Model | Key Efficiency Features | Best Use Cases | Distinctive Elements |
|-------|-------------------------|----------------|---------------------|
| LeViT | Convolutional stem, hierarchical design | Mobile inference, real-time applications | Distillation support, positional bias embedding |
| MaxViT | MBConv blocks, dual attention pattern | Balance of accuracy and efficiency | Block + grid attention, mobile-friendly convolutions |
| CrossFormer | Multi-scale processing, dual attention types | Complex scenes with multi-scale features | Cross-embed layer, dynamic positional bias |
| RegionViT | Region-to-local transformers | Scenes with hierarchical structure | Dual token representation, efficient regional processing |

## Implementation Guidance

### When to Use Each Variant

- **LeViT**: When extreme efficiency is required for mobile or edge deployment
- **MaxViT**: For a good balance between performance and efficiency
- **CrossFormer**: When processing images with features at multiple scales
- **RegionViT**: When hierarchical processing would benefit the task

### MaxViT with Registers

An extended version of MaxViT is also available with register tokens for enhanced representation power:

```mermaid
flowchart LR
    subgraph "MaxViT with Registers"
        Input["Input Features"]
        RegisterTokens["Register Tokens<br>Learned Parameters"]
        BlockAttn["Block Attention<br>With Registers"]
        GridAttn["Grid Attention<br>With Registers"]
        Output["Enhanced Features"]
        
        Input --> BlockAttn
        RegisterTokens --> BlockAttn
        BlockAttn --> GridAttn
        RegisterTokens --> GridAttn
        GridAttn --> Output
    end
```

Register tokens act as learnable memory that can store and retrieve global context information, enhancing model capacity with minimal computational overhead.

Sources: [vit_pytorch/max_vit_with_registers.py:116-198](), [vit_pytorch/max_vit_with_registers.py:200-340]()

## Conclusion

The mobile and efficient Vision Transformer variants in vit-pytorch provide several options for deploying transformer-based vision models in resource-constrained environments. Each model makes different tradeoffs between efficiency and expressiveness, offering flexibility for various deployment scenarios.

For specialized variants focused on specific data types like sequences, videos, or 3D data, refer to [Special Purpose Variants](#4). For specific implementation details about LeViT, see [LeViT](#3.4.1), and for MaxViT and MobileViT, see [MaxViT and MobileViT](#3.4.2).

---

# Page: LeViT

# LeViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/max-vit.png](images/max-vit.png)
- [vit_pytorch/crossformer.py](vit_pytorch/crossformer.py)
- [vit_pytorch/levit.py](vit_pytorch/levit.py)
- [vit_pytorch/regionvit.py](vit_pytorch/regionvit.py)

</details>



## Purpose and Scope

This document details the LeViT (Lightweight Vision Transformer) implementation in the vit-pytorch library. LeViT is designed for efficient inference, combining convolutional neural networks and transformers to create a lightweight architecture optimized for speed while maintaining competitive accuracy. Unlike standard Vision Transformers, LeViT employs a hybrid approach with convolutional embeddings and specialized attention mechanisms to reduce computational requirements.

For information about other efficient ViT variants like MobileViT, see [Mobile and Efficient Variants](#3.4.2).

## Architecture Overview

LeViT uses a multi-stage architecture that progressively processes image data through convolutional embedding followed by transformer stages of varying dimensions and depths. It incorporates positional bias in its attention mechanism and supports knowledge distillation for improved performance.

```mermaid
flowchart TD
    subgraph "LeViT Architecture"
        Input["Input Image"] --> ConvEmbed["Convolutional Embedding"]
        ConvEmbed --> Stage1["Transformer Stage 1"]
        Stage1 --> Stage2["Transformer Stage 2"]
        Stage2 --> Stage3["Transformer Stage 3"]
        Stage3 --> Pool["Global Pooling"]
        Pool --> ClassHead["Classification Head"]
        Pool --> DistillHead["Distillation Head\n(optional)"]
        ClassHead --> Output["Classification Output"]
        DistillHead --> DistillOutput["Distillation Output"]
    end
```

Sources: [vit_pytorch/levit.py:129-195]()

## Core Components

### Convolutional Embedding

LeViT uses a sequence of four convolutional layers with stride 2 to process and downsample the input image, creating an efficient initial representation before transformer processing.

```mermaid
flowchart LR
    subgraph "conv_embedding"
        Input["Input Image"] --> Conv1["Conv2d\n3→32, s=2"]
        Conv1 --> Conv2["Conv2d\n32→64, s=2"]
        Conv2 --> Conv3["Conv2d\n64→128, s=2"]
        Conv3 --> Conv4["Conv2d\n128→dims[0], s=2"]
        Conv4 --> Output["Embedded Features"]
    end
```

Sources: [vit_pytorch/levit.py:153-158]()

### Transformer Stages

LeViT employs multiple transformer stages that can have different dimensions, depths, and numbers of attention heads. Each stage consists of transformer blocks, with optional downsampling between stages to reduce spatial dimensions and increase channel capacity.

```mermaid
flowchart TD
    subgraph "Transformer Stages"
        Input["Stage Input"] --> TBlock1["Transformer Block"]
        TBlock1 --> TBlock2["Transformer Block"]
        TBlock2 --> TBlockN["..."]
        TBlockN --> LastBlock["Last Block in Stage"]
        LastBlock --> Downsample{"Is Last Stage?"}
        Downsample -->|"No"| DownTrans["Downsampling Transformer"]
        Downsample -->|"Yes"| Output["Stage Output"]
        DownTrans --> NextStage["Next Stage"]
    end
```

Sources: [vit_pytorch/levit.py:161-172]()

### Attention Mechanism

LeViT implements a specialized attention mechanism with positional bias for better spatial awareness. The attention module uses batch normalization and a GELU activation in the output projection.

```mermaid
flowchart TD
    subgraph "Attention"
        Input["Input Features"] --> QProj["Query Projection\nw/ BatchNorm"]
        Input --> KProj["Key Projection\nw/ BatchNorm"]
        Input --> VProj["Value Projection\nw/ BatchNorm"]
        QProj --> Scale["Scale Query"]
        KProj --> MatMul1["Matrix Multiply"]
        Scale --> MatMul1
        MatMul1 --> AddBias["Add Positional Bias"]
        AddBias --> Softmax["Softmax"]
        Softmax --> Dropout1["Dropout"]
        Dropout1 --> MatMul2["Matrix Multiply"]
        VProj --> MatMul2
        MatMul2 --> Rearrange["Rearrange Dimensions"]
        Rearrange --> GELU["GELU Activation"]
        GELU --> OutProj["Output Projection"]
        OutProj --> BatchNorm["BatchNorm"]
        BatchNorm --> Dropout2["Dropout"]
        Dropout2 --> Output["Attention Output"]
    end
```

Sources: [vit_pytorch/levit.py:40-108]()

### Positional Bias

A distinctive feature of LeViT is its positional bias mechanism. Instead of using absolute positional embeddings like standard ViT, LeViT uses a learned embedding for relative positions between query and key pixels.

```mermaid
flowchart LR
    subgraph "Positional Bias Computation"
        QPos["Query Positions"] --> RelPos["Compute Relative\nPositions"]
        KPos["Key Positions"] --> RelPos
        RelPos --> PosIndices["Position Indices"]
        PosIndices --> Embedding["Positional Bias\nEmbedding"]
        Embedding --> BiasMatrix["Position Bias Matrix"]
        BiasMatrix --> AddToAttn["Add to Attention\nScores"]
    end
```

Sources: [vit_pytorch/levit.py:67-88]()

### FeedForward Block

The FeedForward network in LeViT uses convolutional layers with Hardswish activation instead of the MLPs with GELU activations used in standard ViT.

```mermaid
flowchart LR
    subgraph "FeedForward"
        Input["Input Features"] --> Conv1["Conv2d 1x1\ndim→dim*mult"]
        Conv1 --> Hardswish["Hardswish\nActivation"]
        Hardswish --> Dropout1["Dropout"]
        Dropout1 --> Conv2["Conv2d 1x1\ndim*mult→dim"]
        Conv2 --> Dropout2["Dropout"]
        Dropout2 --> Output["FF Output"]
    end
```

Sources: [vit_pytorch/levit.py:27-38]()

## Implementation Details

### Class Structure

The LeViT implementation in vit-pytorch consists of three main classes:

1. `FeedForward`: Implements the feed-forward network with convolutions
2. `Attention`: Implements the multi-head attention with positional bias
3. `Transformer`: Organizes attention and feed-forward into transformer blocks
4. `LeViT`: Main class that assembles all components into the complete architecture

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `image_size` | Size of input images |
| `num_classes` | Number of output classes |
| `dim` | Feature dimensions for each stage |
| `depth` | Number of transformer blocks per stage |
| `heads` | Number of attention heads per stage |
| `mlp_mult` | Multiplier for feed-forward network dimension |
| `stages` | Number of transformer stages |
| `dim_key` | Dimension of attention keys per head |
| `dim_value` | Dimension of attention values per head |
| `dropout` | Dropout rate |
| `num_distill_classes` | Number of classes for distillation (optional) |

Sources: [vit_pytorch/levit.py:129-146]()

## LeViT vs Standard ViT

```mermaid
flowchart TB
    subgraph "Standard ViT"
        VitInput["Input Image"] --> VitPatch["Patch Embedding\n(Linear Projection)"]
        VitPatch --> VitPos["Positional\nEmbedding (Absolute)"]
        VitPos --> VitTrans["Transformer Blocks\n(Same Dimensions)"]
        VitTrans --> VitMLP["MLP Head"]
        VitMLP --> VitOut["Output"]
    end

    subgraph "LeViT"
        LevitInput["Input Image"] --> LevitEmbed["Conv Embedding\n(4 Conv Layers)"]
        LevitEmbed --> LevitStages["Multi-Stage Transformers\n(Variable Dimensions)"]
        LevitStages --> LevitPool["Global Pooling"]
        LevitPool --> LevitHead["Classification Head"]
        LevitPool --> DistillHead["Distillation Head\n(optional)"]
        LevitHead --> LevitOut["Output"]
    end
```

Sources: [vit_pytorch/levit.py:129-195]()

## Usage Example

To use LeViT in your project, you need to instantiate the `LeViT` class with appropriate parameters:

```python
from vit_pytorch import LeViT

model = LeViT(
    image_size = 224,          # Input image size
    num_classes = 1000,        # Number of output classes
    dim = (128, 256, 384),     # Dimensions for each stage
    depth = (2, 3, 4),         # Depth for each stage
    heads = (4, 6, 8),         # Number of heads per stage
    mlp_mult = 2,              # Feed-forward dimension multiplier
    dropout = 0.1,             # Dropout rate
    num_distill_classes = 1000 # Optional distillation classes
)
```

The model will return a tuple of `(output, distill_output)` if `num_distill_classes` is specified, otherwise just the main output.

Sources: [vit_pytorch/levit.py:129-195]()

## Implementation Insights

LeViT achieves its efficiency through several key architectural choices:

1. **Progressive downsampling**: Using convolutional layers with stride 2 for initial embedding and between transformer stages
2. **Convolution-based feed-forward**: Using 1x1 convolutions instead of MLPs in feed-forward networks
3. **Efficient attention**: Using separate dimensions for keys and values, often smaller than in standard ViT
4. **Batch normalization**: Using batch normalization in attention projections for more stable training
5. **Knowledge distillation support**: Built-in support for distillation to improve performance

These choices make LeViT particularly suitable for applications where inference speed is critical.

Sources: [vit_pytorch/levit.py:27-195]()

---

# Page: MaxViT and MobileViT

# MaxViT and MobileViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cats_and_dogs.ipynb](examples/cats_and_dogs.ipynb)
- [images/nest.png](images/nest.png)
- [vit_pytorch/max_vit.py](vit_pytorch/max_vit.py)
- [vit_pytorch/max_vit_with_registers.py](vit_pytorch/max_vit_with_registers.py)
- [vit_pytorch/mobile_vit.py](vit_pytorch/mobile_vit.py)
- [vit_pytorch/nest.py](vit_pytorch/nest.py)

</details>



This document covers the implementation of MaxViT and MobileViT architectures in the vit-pytorch library. Both architectures are designed to be efficient variants of Vision Transformers, specifically optimized for mobile and resource-constrained environments while maintaining competitive performance.

## Overview

```mermaid
graph TD
    subgraph "Efficient Vision Transformer Architectures"
        MaxViT["MaxViT<br/>Hybrid MBConv + Block/Grid Attention"]
        MobileViT["MobileViT<br/>Hybrid MV2 + Transformer"]
    end

    MaxViT --> MBConv["MBConv<br/>Mobile Inverted Bottleneck"]
    MaxViT --> BlockAttention["Block Attention<br/>Window-based processing"]
    MaxViT --> GridAttention["Grid Attention<br/>Cross-window processing"]

    MobileViT --> MV2Block["MV2Block<br/>MobileNetV2 Block"]
    MobileViT --> MobileViTBlock["MobileViTBlock<br/>Local + Global fusion"]
    MobileViT --> TransformerBlock["Transformer<br/>Standard self-attention"]

    MBConv --> SE["SqueezeExcitation<br/>Channel attention"]
    MobileViTBlock --> LocalRep["Local Representations<br/>Convolutional processing"]
    MobileViTBlock --> GlobalRep["Global Representations<br/>Transformer processing"]
```

Sources: [vit_pytorch/max_vit.py:208-291](), [vit_pytorch/mobile_vit.py:173-243]()

Both architectures combine the efficiency of mobile-optimized convolutional networks with the representational power of transformers, but employ different strategies:

1. **MaxViT** utilizes MBConv blocks (from MobileNet family) and introduces efficient block and grid attention patterns
2. **MobileViT** uses MobileNetV2-like blocks and alternates between local (convolutional) and global (transformer) processing

## MaxViT Architecture

MaxViT (Maximum Vision Transformer) combines MBConv blocks with an efficient dual attention mechanism: block-like and grid-like attention patterns.

```mermaid
flowchart TB
    subgraph "MaxViT Architecture"
        Input["Input Image"] --> ConvStem["Convolutional Stem<br/>Initial feature extraction"]
        ConvStem --> Stage1["Stage 1"]
        Stage1 --> Stage2["Stage 2"]
        Stage2 --> Stage3["Stage 3"]
        Stage3 --> MLP["MLP Head<br/>Classification"]
    end

    subgraph "Stage Structure"
        direction LR
        MBConv1["MBConv<br/>Feature processing"] --> BlockAttn["Block Attention<br/>Local dependencies"]
        BlockAttn --> BlockFF["Feed Forward"]
        BlockFF --> GridAttn["Grid Attention<br/>Global dependencies"]
        GridAttn --> GridFF["Feed Forward"]
    end

    subgraph "MBConv Structure"
        direction LR
        Conv1x1_1["1x1 Conv<br/>Expand"] --> Conv3x3["3x3 DWConv<br/>Spatial"] --> SE1["Squeeze-Excitation"] --> Conv1x1_2["1x1 Conv<br/>Project"]
    end
```

Sources: [vit_pytorch/max_vit.py:90-117](), [vit_pytorch/max_vit.py:208-291]()

### Key Components of MaxViT

#### MBConv (Mobile Bottleneck Convolution)

The MBConv block is an efficient convolution block adapted from mobile architectures:

1. 1×1 convolution to expand channels
2. 3×3 depthwise convolution for spatial processing 
3. Squeeze-Excitation for channel attention
4. 1×1 convolution to project back to output dimension

```mermaid
graph TD
    subgraph "MBConv"
        Input["Input<br/>dim_in channels"] --> Expand["Expansion<br/>1x1 Conv"]
        Expand --> DWConv["Depthwise Conv<br/>3x3 spatial filter"]
        DWConv --> SE["Squeeze-Excitation<br/>Channel attention"]
        SE --> Project["Projection<br/>1x1 Conv to dim_out"]
        Project --> Output["Output<br/>dim_out channels"]
        
        Input -.-> |"If dim_in = dim_out<br/>and not downsample"| Residual["Residual Connection"]
        Residual -.-> Output
    end
```

Sources: [vit_pytorch/max_vit.py:85-117]()

#### Attention Mechanism

MaxViT employs a dual attention mechanism:

1. **Block Attention**: Window-based local attention
2. **Grid Attention**: Cross-window global attention

Each attention operation includes:
- Layer normalization
- Multi-head self-attention with relative positional bias
- Residual connection

```mermaid
graph TD
    subgraph "MaxViT Attention Flow"
        Input["Feature map<br/>B×C×H×W"] --> Rearrange1["Rearrange to blocks<br/>B×X×Y×W1×W2×D"]
        Rearrange1 --> BlockAttn["Block Attention<br/>Process within windows"]
        BlockAttn --> Rearrange2["Rearrange back<br/>B×C×H×W"]
        Rearrange2 --> Rearrange3["Rearrange to grid<br/>B×X×Y×W1×W2×D"]
        Rearrange3 --> GridAttn["Grid Attention<br/>Process across windows"]
        GridAttn --> Rearrange4["Rearrange back<br/>B×C×H×W"]
    end
```

Sources: [vit_pytorch/max_vit.py:121-206](), [vit_pytorch/max_vit.py:264-273]()

#### Overall MaxViT Architecture

The complete MaxViT implementation consists of:

1. Convolutional stem (two 3×3 convolutions)
2. Series of stages with increasing channel dimensions
3. Each stage contains several blocks, each with:
   - MBConv
   - Block attention + FF
   - Grid attention + FF
4. Global average pooling and classification head

The network gradually increases channel dimensions while reducing spatial dimensions through downsampling in the MBConv layers.

Sources: [vit_pytorch/max_vit.py:208-291]()

## MobileViT Architecture

MobileViT combines MobileNetV2-like blocks with transformer encoders to create a lightweight vision transformer. It aims to be efficient for mobile devices while maintaining strong representational capabilities.

```mermaid
flowchart TB
    subgraph "MobileViT Architecture"
        Input["Input Image"] --> ConvStem["Initial Conv<br/>Stride 2"]
        ConvStem --> Stem["Stem<br/>4 MV2 Blocks"]
        Stem --> Trunk["Trunk<br/>3 Stages"]
        Trunk --> Logits["Classification Head"]
    end

    subgraph "Stage in Trunk"
        MV2["MV2Block<br/>Downsample"] --> MVTBlock["MobileViTBlock<br/>Local-Global Processing"]
    end

    subgraph "MobileViTBlock Structure"
        direction TB
        Input2["Input"] --> Local["Local Representations<br/>Convolutions"]
        Input2 --> Skip["Skip Connection"]
        Local --> Global["Global Representations<br/>Transformer"]
        Global --> Fusion["Fusion<br/>Concat + Conv"]
        Skip --> Fusion
    end
```

Sources: [vit_pytorch/mobile_vit.py:173-243]()

### Key Components of MobileViT

#### MV2Block

The MV2Block is based on MobileNetV2's inverted residual block:

1. 1×1 convolution to expand channels
2. 3×3 depthwise convolution
3. 1×1 convolution to project back
4. Residual connection if stride=1 and dimensions match

```mermaid
graph TD
    subgraph "MV2Block"
        Input["Input<br/>inp channels"] --> Expand["Expansion<br/>1x1 Conv to hidden_dim"]
        Expand --> DWConv["Depthwise Conv<br/>3x3 filter with stride"]
        DWConv --> Project["Projection<br/>1x1 Conv to oup"]
        Project --> Output["Output<br/>oup channels"]
        
        Input -.-> |"If stride=1 and inp=oup"| Residual["Residual Connection"]
        Residual -.-> Output
    end
```

Sources: [vit_pytorch/mobile_vit.py:94-139]()

#### MobileViTBlock

The MobileViTBlock is the core component that fuses local and global representations:

1. **Local representations**: Processes input with convolutions
2. **Global representations**: Reshapes features into patches and processes with transformer
3. **Fusion**: Combines original features with transformer-processed features

```mermaid
graph TD
    subgraph "MobileViTBlock"
        Input["Input<br/>channel features"] --> Conv1["Conv nxn<br/>Local processing"]
        Input --> Clone["Clone for skip connection"]
        Conv1 --> Conv2["Conv 1x1<br/>dim channels"]
        Conv2 --> Reshape["Reshape to tokens<br/>B×(ph×pw)×(h×w)×d"]
        Reshape --> Trans["Transformer<br/>depth layers"]
        Trans --> Reshape2["Reshape back<br/>B×d×h×w"]
        Reshape2 --> Conv3["Conv 1x1<br/>Back to channel"]
        Clone --> Concat["Concatenate<br/>Channel-wise"]
        Conv3 --> Concat
        Concat --> Conv4["Conv nxn<br/>Fusion"]
    end
```

Sources: [vit_pytorch/mobile_vit.py:141-171]()

#### Transformer Block

MobileViT uses a standard transformer encoder with:

1. Multi-head self-attention with layer normalization
2. Feed-forward network with SiLU activation
3. Residual connections

```mermaid
graph TD
    subgraph "Transformer"
        direction LR
        Input["Input Tokens"] --> Att["Multi-Head Attention"]
        Att --> ResConn1["Residual Connection"]
        ResConn1 --> FF["Feed Forward"]
        FF --> ResConn2["Residual Connection"]
        ResConn2 --> Output["Output Tokens"]
    end
```

Sources: [vit_pytorch/mobile_vit.py:73-92]()

#### Overall MobileViT Architecture

The complete MobileViT architecture consists of:

1. Initial convolution (stride 2)
2. Stem of MV2 blocks
3. Trunk with three stages, each containing:
   - MV2Block for downsampling
   - MobileViTBlock for feature processing
4. Classification head with global average pooling

The model gradually increases channel dimensions while reducing spatial resolution.

Sources: [vit_pytorch/mobile_vit.py:173-243]()

## Implementation Details

### MaxViT Implementation

The MaxViT class in `vit_pytorch/max_vit.py` takes several key parameters:

| Parameter | Description |
|-----------|-------------|
| `num_classes` | Number of output classes |
| `dim` | Base dimension for the model |
| `depth` | Tuple specifying number of blocks at each stage |
| `dim_head` | Dimension per attention head (default: 32) |
| `window_size` | Size of attention windows (default: 7) |
| `mbconv_expansion_rate` | Expansion rate for MBConv blocks (default: 4) |
| `mbconv_shrinkage_rate` | Shrinkage rate for squeeze-excitation (default: 0.25) |
| `dropout` | Dropout rate (default: 0.1) |

MaxViT processes images through:
1. A convolutional stem
2. Series of layers combining MBConv and attention blocks
3. Global pooling and classification head

Sources: [vit_pytorch/max_vit.py:208-291]()

### MobileViT Implementation

The MobileViT class in `vit_pytorch/mobile_vit.py` takes these key parameters:

| Parameter | Description |
|-----------|-------------|
| `image_size` | Input image dimensions (height, width) |
| `dims` | Transformer dimensions (tuple of 3) |
| `channels` | Channel dimensions throughout the network |
| `num_classes` | Number of output classes |
| `expansion` | Expansion factor for MV2 blocks (default: 4) |
| `kernel_size` | Kernel size for convolutions (default: 3) |
| `patch_size` | Size of patches for transformers (default: (2, 2)) |
| `depths` | Transformer depths at each stage (default: (2, 4, 3)) |

MobileViT processes images through:
1. Initial convolution
2. Stem of MV2 blocks
3. Trunk with three stages (each with MV2Block + MobileViTBlock)
4. Classification head

Sources: [vit_pytorch/mobile_vit.py:173-243]()

## Advanced Variant: MaxViT with Registers

The repository also includes an advanced variant of MaxViT that utilizes "register tokens" - learnable tokens that participate in the attention mechanism to enhance modeling capabilities.

Key differences from standard MaxViT:
- Addition of learnable register tokens that get passed between attention blocks
- Enhanced attention mechanism that incorporates these register tokens
- More complex packing and unpacking operations to handle the register tokens

Sources: [vit_pytorch/max_vit_with_registers.py:200-340]()

## Comparison with Other ViT Variants

Both MaxViT and MobileViT differ from standard Vision Transformers in several ways:

| Feature | MaxViT | MobileViT | Standard ViT |
|---------|--------|-----------|--------------|
| Base architecture | Hybrid | Hybrid | Pure transformer |
| Convolution usage | MBConv blocks | MV2 blocks | Only in patch embedding |
| Attention pattern | Block + Grid | Standard | Standard |
| Positional encoding | Relative positional bias | Implicit | Absolute positional embeddings |
| Parameter efficiency | Higher | Higher | Lower |
| Computational efficiency | Higher | Higher | Lower |
| Mobile-friendliness | High | High | Lower |

Both models represent efficient adaptations of the transformer architecture specifically designed for vision tasks on resource-constrained devices.

## Usage Examples

To create a basic MaxViT model:

```python
from vit_pytorch import MaxViT

model = MaxViT(
    num_classes = 1000,
    dim = 64,
    depth = (2, 2, 5, 2),
    dim_head = 32,
    window_size = 7,
    mbconv_expansion_rate = 4,
    mbconv_shrinkage_rate = 0.25,
    dropout = 0.1
)
```

To create a MobileViT model:

```python
from vit_pytorch import MobileViT

model = MobileViT(
    image_size = (256, 256),
    dims = [96, 120, 144],
    channels = [16, 32, 48, 48, 64, 64, 80, 80, 96, 96, 384],
    num_classes = 1000
)
```

---

# Page: Special Purpose Variants

# Special Purpose Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test.yml](.github/workflows/python-test.yml)
- [images/vivit.png](images/vivit.png)
- [tests/test.py](tests/test.py)
- [vit_pytorch/na_vit_nested_tensor.py](vit_pytorch/na_vit_nested_tensor.py)
- [vit_pytorch/na_vit_nested_tensor_3d.py](vit_pytorch/na_vit_nested_tensor_3d.py)
- [vit_pytorch/simple_vit_1d.py](vit_pytorch/simple_vit_1d.py)
- [vit_pytorch/vit_1d.py](vit_pytorch/vit_1d.py)
- [vit_pytorch/vivit.py](vit_pytorch/vivit.py)

</details>



This page documents the specialized Vision Transformer variants in the vit-pytorch library that are designed for specific data types beyond standard 2D images. While the core Vision Transformer (ViT) architecture was originally designed for image classification, these variants adapt the transformer architecture to handle 1D sequences, video data, and 3D volumetric data.

For information about the core Vision Transformer implementation, see [Core Architecture](#2). For efficiency-focused variants, see [Mobile and Efficient Variants](#3.4).

## Overview of Special Purpose Variants

```mermaid
graph TD
    subgraph "Special Purpose Variants"
        ViT["Base ViT<br/>2D Images"] --> ViT1D["ViT-1D<br/>1D Sequences"]
        ViT --> SimpleViT1D["SimpleViT-1D<br/>Simplified 1D"]
        ViT --> ViViT["ViViT<br/>Video Data"]
        ViT --> NaViT2D["NaViT<br/>Variable Resolution Images"]
        ViT --> NaViT3D["NaViT-3D<br/>Volumetric 3D Data"]
    end

    subgraph "Data Types"
        ViT1D --- Seq["Time Series<br/>Sequences"]
        SimpleViT1D --- Seq
        ViViT --- Vid["Video<br/>Temporal Data"]
        NaViT3D --- Vol["3D Volumes<br/>Medical Imaging"]
        NaViT2D --- VarImg["Variable Resolution<br/>Images"]
    end

    subgraph "Key Features"
        ViT1D -.- Patch1D["1D Patching<br/>Sequential Processing"]
        SimpleViT1D -.- SinCos["Sinusoidal Position<br/>Embeddings"]
        ViViT -.- FactAttn["Factorized<br/>Space-Time Attention"]
        NaViT2D -.- Nested["Nested Tensor<br/>No Padding"]
        NaViT3D -.- TokenDrop["Token Dropout<br/>Efficiency"]
    end
```

Sources: [vit_pytorch/vit_1d.py](), [vit_pytorch/simple_vit_1d.py](), [vit_pytorch/vivit.py](), [vit_pytorch/na_vit_nested_tensor.py](), [vit_pytorch/na_vit_nested_tensor_3d.py]()

## 1D and Sequence Transformers

The vit-pytorch library includes specialized Vision Transformer variants for processing 1D sequential data. These models adapt the core ViT architecture to handle time series, audio features, or any sequence-based data.

### ViT-1D

The ViT-1D implementation modifies the standard ViT to work with one-dimensional sequence data. Key adaptations include:

1. **1D Patching**: Divides input sequences into non-overlapping 1D patches
2. **Sequence Length Handling**: Works with fixed-length sequences divided by patch size
3. **Classification Token**: Uses a learnable classification token prepended to the sequence

The implementation is found in [vit_pytorch/vit_1d.py](), and follows a similar architecture to the standard ViT, with modified patching and embedding operations.

```mermaid
flowchart LR
    subgraph "ViT-1D Architecture"
        Input["Input Sequence<br/>(b, c, seq_len)"] --> Patching["to_patch_embedding<br/>Rearrange+Linear"]
        Patching --> AddCLS["Add CLS Token"]
        AddCLS --> AddPos["Add Position<br/>Embeddings"]
        AddPos --> Transformer["Transformer<br/>Encoder"]
        Transformer --> ExtractCLS["Extract CLS<br/>Token"]
        ExtractCLS --> MLP["MLP Head"]
        MLP --> Output["Class<br/>Predictions"]
    end
```

Sources: [vit_pytorch/vit_1d.py:72-97]()

### SimpleViT-1D

SimpleViT-1D is a more streamlined implementation of a 1D Vision Transformer, with some key differences:

1. **No CLS Token**: Uses mean pooling over all sequence patches instead of a CLS token
2. **Sinusoidal Position Encoding**: Implements sinusoidal positional embeddings rather than learned ones
3. **Simplified Architecture**: Uses fewer normalization layers and a simplified implementation

The implementation demonstrates how to adapt the SimpleViT architecture for 1D data with minimal components.

```python
# Example usage of SimpleViT-1D
v = SimpleViT(
    seq_len = 256,        # Length of the input sequence
    patch_size = 16,      # Size of each 1D patch
    num_classes = 1000,   # Number of output classes
    dim = 1024,           # Model dimension
    depth = 6,            # Number of transformer layers
    heads = 8,            # Number of attention heads
    mlp_dim = 2048        # Hidden dimension in MLP
)

time_series = torch.randn(4, 3, 256)  # Batch of 4, 3 channels, 256 length
logits = v(time_series)  # Output shape: (4, 1000)
```

Sources: [vit_pytorch/simple_vit_1d.py:78-110](), [vit_pytorch/simple_vit_1d.py:113-125]()

## Video and 3D Transformers

### ViViT (Video Vision Transformer)

ViViT extends the Vision Transformer architecture to efficiently process video data by handling the additional temporal dimension. The implementation supports two main variants:

1. **Factorized Encoder**: Processes spatial and temporal dimensions separately
2. **Factorized Self-Attention**: Alternates between spatial and temporal attention in each transformer block

```mermaid
graph TD
    subgraph "ViViT Architecture"
        Input["Input Video<br/>(b, c, frames, h, w)"] --> Patching["3D Patching<br/>Space+Time"]
        Patching --> PosEmbed["Position Embedding"]
        PosEmbed --> Variants["Attention Variants"]
        
        subgraph "Variants"
            direction LR
            FE["Factorized Encoder"] --> SpatialTrans["Spatial Transformer"] --> TemporalTrans["Temporal Transformer"]
            FSA["Factorized Self-Attention"] --> SpatialAttn["Spatial Attention"] --> TemporalAttn["Temporal Attention"] --> FF["FeedForward"]
        end
        
        Variants --> Pooling["Token/Mean Pooling"]
        Pooling --> MLP["MLP Head"]
        MLP --> Output["Class Predictions"]
    end
```

Sources: [vit_pytorch/vivit.py:105-214]()

#### Key Implementation Details:

1. **3D Patching**: Divides video input into space-time patches
   ```python
   # From vit_pytorch/vivit.py
   self.to_patch_embedding = nn.Sequential(
       Rearrange('b c (f pf) (h p1) (w p2) -> b f (h w) (p1 p2 pf c)', 
                 p1=patch_height, p2=patch_width, pf=frame_patch_size),
       nn.LayerNorm(patch_dim),
       nn.Linear(patch_dim, dim),
       nn.LayerNorm(dim)
   )
   ```

2. **Factorized Encoder**:
   - Processes tokens with a spatial transformer first
   - Then processes the results with a temporal transformer

3. **Factorized Self-Attention**:
   - Alternates between spatial and temporal attention in each layer
   - Maintains the full spatio-temporal structure throughout

Sources: [vit_pytorch/vivit.py:81-103](), [vit_pytorch/vivit.py:143-162]()

## NaViT for Variable Resolution Data

NaViT (Nested Attention Vision Transformer) implements a transformer architecture that efficiently handles variable-sized inputs without requiring padding, using PyTorch's nested tensor feature. The library provides two implementations:

1. **NaViT for 2D images**: Handles images of different resolutions
2. **NaViT for 3D volumetric data**: Extends to 3D volumes like medical scans or videos

### NaViT Architecture

```mermaid
flowchart TD
    subgraph "NaViT Processing"
        direction TB
        Images["Variable Size Inputs"] --> Patches["Extract Patches"]
        Patches --> Embed["Patch Embedding"]
        Embed --> PosEmbed["Factorized Position<br/>Embedding"]
        PosEmbed --> TokenDrop["Token Dropout<br/>(Training Only)"]
        TokenDrop --> NT["Create Nested Tensor"]
        NT --> Trans["Transformer<br/>Encoder"]
        Trans --> AttnPool["Attention Pooling"]
        AttnPool --> MLP["MLP Head"]
        MLP --> Output["Predictions"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:134-301](), [vit_pytorch/na_vit_nested_tensor_3d.py:135-323]()

### Key Features of NaViT

#### 1. Factorized Positional Embeddings

Rather than using a single positional embedding for each token position, NaViT uses factorized embeddings:

- In 2D NaViT: Separate embeddings for height and width dimensions
- In 3D NaViT: Separate embeddings for frame (temporal), height, and width dimensions

This approach allows the model to generalize to unseen resolutions and input sizes:

```python
# 2D NaViT positional embeddings
self.pos_embed_height = nn.Parameter(torch.randn(patch_height_dim, dim))
self.pos_embed_width = nn.Parameter(torch.randn(patch_width_dim, dim))

# 3D NaViT positional embeddings
self.pos_embed_frame = nn.Parameter(torch.zeros(patch_frame_dim, dim))
self.pos_embed_height = nn.Parameter(torch.zeros(patch_height_dim, dim))
self.pos_embed_width = nn.Parameter(torch.zeros(patch_width_dim, dim))
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:183-184](), [vit_pytorch/na_vit_nested_tensor_3d.py:187-189]()

#### 2. Token Dropout

NaViT implements token dropout during training, which randomly drops a portion of the tokens to improve efficiency and model robustness:

```python
if self.training and self.token_dropout_prob > 0:
    keep_seq_lens = ((1. - self.token_dropout_prob) * seq_lens).int().clamp(min = 1)
    
    kept_tokens = []
    kept_positions = []
    
    for one_image_tokens, one_image_positions, seq_len, num_keep in zip(tokens, positions, seq_lens, keep_seq_lens):
        keep_indices = torch.randn((seq_len,), device = device).topk(num_keep, dim = -1).indices
        
        one_image_kept_tokens = one_image_tokens[keep_indices]
        one_image_kept_positions = one_image_positions[keep_indices]
        
        kept_tokens.append(one_image_kept_tokens)
        kept_positions.append(one_image_kept_positions)
    
    tokens, positions, seq_lens = kept_tokens, kept_positions, keep_seq_lens
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:236-253](), [vit_pytorch/na_vit_nested_tensor_3d.py:252-269]()

#### 3. Nested Tensor Processing

Instead of padding inputs to the same size, NaViT uses PyTorch's nested tensor feature to process variable-sized inputs efficiently:

```python
# Create a nested tensor from the list of different-sized tokens
tokens = nested_tensor(tokens.split(seq_lens.tolist()), layout = torch.jagged, device = device)

# The transformer can process the nested tensor directly
tokens = self.transformer(tokens)
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:274-282](), [vit_pytorch/na_vit_nested_tensor_3d.py:296-304]()

### NaViT for 3D Data

The 3D version of NaViT extends the 2D implementation to handle volumetric data with an additional temporal dimension. This makes it suitable for video processing, medical imaging (like CT scans), and other 3D data formats.

Key differences in the 3D implementation:

1. **Three-dimensional Patching**: Extracts patches across frame, height, and width dimensions
2. **Temporal Position Embedding**: Adds frame-specific positional embeddings
3. **Register Tokens**: Implements special register tokens that act as aggregation points

```python
# Example usage of NaViT for 3D data
v = NaViT(
    image_size = 256,          # Spatial dimensions (height, width)
    max_frames = 8,            # Maximum number of frames
    patch_size = 32,           # Spatial patch size
    frame_patch_size = 2,      # Temporal patch size
    num_classes = 1000,        # Number of output classes
    dim = 1024,                # Model dimension
    depth = 6,                 # Number of transformer layers
    heads = 16,                # Number of attention heads
    mlp_dim = 2048,            # Hidden dimension in MLP
    token_dropout_prob = 0.1   # Percentage of tokens to drop during training
)

# 5 volumetric data examples of different resolutions
volumes = [
    torch.randn(3, 2, 256, 256),  # Different number of frames and spatial dimensions
    torch.randn(3, 8, 128, 128),
    torch.randn(3, 4, 128, 256),
    torch.randn(3, 2, 256, 128),
    torch.randn(3, 4, 64, 256)
]

# Forward pass handles the varying input sizes
predictions = v(volumes)  # Output shape: (5, 1000)
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:331-356]()

## Usage Considerations

### When to Use Special Purpose Variants

| Variant | Best For | Key Advantages |
|---------|----------|----------------|
| ViT-1D | Time series, sequential data | Simple adaptation of ViT for 1D data |
| SimpleViT-1D | Lightweight sequence processing | More efficient with sinusoidal positioning |
| ViViT | Video classification | Efficient processing of spatio-temporal data |
| NaViT (2D) | Batches with varying image sizes | No need for padding, efficient processing |
| NaViT (3D) | Medical volumes, video of varying sizes | Handles 3D data with different resolutions |

### Implementation Requirements

- NaViT requires PyTorch 2.5+ for nested tensor support
- For working with NaViT-3D, volumetric data should have the shape `(channels, frames, height, width)`
- Most variants require divisible dimensions (e.g., image size must be divisible by patch size)

Sources: [vit_pytorch/na_vit_nested_tensor.py:154-155](), [vit_pytorch/na_vit_nested_tensor_3d.py:159-160]()

---

# Page: 1D and Sequence Transformers

# 1D and Sequence Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/simple_vit_1d.py](vit_pytorch/simple_vit_1d.py)
- [vit_pytorch/vit_1d.py](vit_pytorch/vit_1d.py)

</details>



## Purpose and Scope

This document describes the 1D and sequence-based transformer implementations in the vit-pytorch library. These models adapt the Vision Transformer architecture to work with 1D sequential data (like time series, audio signals, or any sequence data) rather than 2D images. For transformers designed for video and 3D data, see [Video and 3D Transformers](#4.2).

## Overview

The vit-pytorch library provides two implementations for processing 1D sequence data:

1. **ViT-1D** - A direct adaptation of the Vision Transformer with a classification token
2. **SimpleViT-1D** - A streamlined implementation using sinusoidal positional embeddings and mean pooling

Both implementations follow the core transformer architecture while making specific adaptations for 1D sequence processing.

## Architecture Diagram

```mermaid
flowchart TD
    subgraph "1D Sequence Data Flow"
        Input["Input Sequence\n(b, c, seq_len)"]
        Patches["Sequence Patches\n(b, n, patch_dim)"]
        Embeddings["Patch Embeddings\n(b, n, dim)"]
        PosEmbed["+ Positional Embeddings"]
        Transformer["Transformer Encoder\n(Attention + FFN layers)"]
        Pooling["Sequence Representation\n(CLS token or mean pooling)"]
        Output["Classification Output\n(b, num_classes)"]
        
        Input --> Patches
        Patches --> Embeddings
        Embeddings --> PosEmbed
        PosEmbed --> Transformer
        Transformer --> Pooling
        Pooling --> Output
    end
```

Sources: [vit_pytorch/vit_1d.py:72-113](), [vit_pytorch/simple_vit_1d.py:78-110]()

## Core Components

### 1D Sequence Patching

Both ViT-1D variants convert a continuous sequence into discrete patches, similar to how 2D Vision Transformers divide images into patches. The patching process for 1D sequences works as follows:

```mermaid
flowchart LR
    subgraph "1D Sequence Patching"
        A["1D Sequence\n(b, c, seq_len)"] --> B["Reshape to Patches\n(b, n, p×c)"]
        B --> C["Linear Projection\n(b, n, dim)"]
        
        note["n = seq_len ÷ patch_size\np = patch_size"]
    end
```

Sources: [vit_pytorch/vit_1d.py:80-85](), [vit_pytorch/simple_vit_1d.py:87-92]()

The patching process:
1. Divides the input sequence of length `seq_len` into `n` non-overlapping patches of size `patch_size`
2. Reshapes each patch into a flat vector of dimension `patch_dim = channels * patch_size`
3. Projects each patch vector to the model dimension `dim` using a linear layer

### Positional Embedding Approaches

The two implementations differ in their positional embedding approach:

| Feature | ViT-1D | SimpleViT-1D |
|---------|--------|--------------|
| Positional Embedding | Learned parameter | Sinusoidal fixed encoding |
| Implementation | `nn.Parameter(torch.randn(1, num_patches + 1, dim))` | `posemb_sincos_1d(x)` function |
| Class Token | Yes, prepended to sequence | No class token |

Sources: [vit_pytorch/vit_1d.py:87-89](), [vit_pytorch/simple_vit_1d.py:9-19](), [vit_pytorch/simple_vit_1d.py:102-104]()

### Attention Mechanism

Both implementations use a standard multi-head self-attention mechanism followed by a feed-forward network in each transformer layer:

```mermaid
flowchart TD
    subgraph "Transformer Layer Structure"
        Input["Layer Input"] --> LN1["LayerNorm"]
        LN1 --> QKV["QKV Projection"]
        QKV --> MHA["Multi-Head Attention"]
        MHA --> AttnOut["Attention Output"]
        AttnOut --> AddNorm1["+ Input (Residual)"]
        AddNorm1 --> FFN["Feed Forward Network\n(LayerNorm → Linear → GELU → Linear)"]
        FFN --> AddNorm2["+ AddNorm1 (Residual)"]
        AddNorm2 --> Output["Layer Output"]
    end
```

Sources: [vit_pytorch/vit_1d.py:23-55](), [vit_pytorch/vit_1d.py:57-70](), [vit_pytorch/simple_vit_1d.py:35-60](), [vit_pytorch/simple_vit_1d.py:62-76]()

### Sequence Representation & Classification

The final sequence representation differs between the two implementations:

| ViT-1D | SimpleViT-1D |
|--------|--------------|
| Uses the first token (CLS token) for classification | Uses mean pooling across all tokens |
| `self.mlp_head(cls_tokens)` | `x = x.mean(dim=1)` then `self.linear_head(x)` |

Sources: [vit_pytorch/vit_1d.py:93-113](), [vit_pytorch/simple_vit_1d.py:106-110]()

## Implementation Comparison

Below is a detailed comparison of the two 1D transformer implementations:

```mermaid
classDiagram
    class "ViT1D" {
        +seq_len: int
        +patch_size: int
        +num_classes: int
        +dim: int
        +depth: int
        +heads: int
        +mlp_dim: int
        +channels: int
        +to_patch_embedding()
        +pos_embedding: Parameter
        +cls_token: Parameter
        +transformer()
        +mlp_head()
    }
    
    class "SimpleViT1D" {
        +seq_len: int
        +patch_size: int
        +num_classes: int
        +dim: int
        +depth: int
        +heads: int
        +mlp_dim: int
        +channels: int
        +to_patch_embedding()
        +posemb_sincos_1d()
        +transformer()
        +to_latent()
        +linear_head()
    }
    
    "ViT1D" --> "nn.Module"
    "SimpleViT1D" --> "nn.Module"
```

Sources: [vit_pytorch/vit_1d.py:72-113](), [vit_pytorch/simple_vit_1d.py:78-110]()

### Key Differences

1. **Positional Encoding**:
   - ViT-1D uses learned positional embeddings
   - SimpleViT-1D uses fixed sinusoidal positional encodings

2. **Classification Approach**:
   - ViT-1D uses a dedicated CLS token as the sequence representation
   - SimpleViT-1D uses mean pooling across all token representations

3. **Implementation Details**:
   - SimpleViT-1D has a final layer normalization in the transformer
   - ViT-1D includes dropout options, while SimpleViT-1D omits them
   - SimpleViT-1D has an explicit `to_latent` identity layer for potential future extensions

## Usage Examples

Both implementations can be used with similar parameters:

```python
# Example ViT-1D
v = ViT(
    seq_len = 256,        # Length of input sequence
    patch_size = 16,      # Size of each patch
    num_classes = 1000,   # Number of output classes
    dim = 1024,           # Embedding dimension
    depth = 6,            # Number of transformer layers
    heads = 8,            # Number of attention heads
    mlp_dim = 2048,       # Dimension of the MLP in transformer
    dropout = 0.1,        # Dropout rate
    emb_dropout = 0.1     # Embedding dropout rate
)

# Example SimpleViT-1D
v = SimpleViT(
    seq_len = 256,        # Length of input sequence
    patch_size = 16,      # Size of each patch
    num_classes = 1000,   # Number of output classes
    dim = 1024,           # Embedding dimension
    depth = 6,            # Number of transformer layers
    heads = 8,            # Number of attention heads
    mlp_dim = 2048        # Dimension of the MLP in transformer
)

# Forward pass for both models
time_series = torch.randn(4, 3, 256)  # Batch of 4, 3 channels, sequence length 256
logits = v(time_series)  # (4, 1000)
```

Sources: [vit_pytorch/vit_1d.py:115-130](), [vit_pytorch/simple_vit_1d.py:112-125]()

## Important Parameters

| Parameter | Description |
|-----------|-------------|
| `seq_len` | Length of the input sequence |
| `patch_size` | Size of each patch (must divide seq_len evenly) |
| `num_classes` | Number of output classes for classification |
| `dim` | Dimension of token embeddings |
| `depth` | Number of transformer layers |
| `heads` | Number of attention heads |
| `dim_head` | Dimension of each attention head (default: 64) |
| `mlp_dim` | Hidden dimension in feed-forward network |
| `channels` | Number of input channels (default: 3) |
| `dropout` | Dropout rate in attention and feed-forward (ViT-1D only) |
| `emb_dropout` | Dropout rate for embeddings (ViT-1D only) |

Sources: [vit_pytorch/vit_1d.py:73-74](), [vit_pytorch/simple_vit_1d.py:79-80]()

## Application Scenarios

1D Vision Transformers are particularly useful for:

- Time series analysis (financial data, sensor readings)
- Audio signal processing
- Sequence classification tasks
- Genomic sequence analysis
- Text classification when combined with tokenization

These models can process any data that can be represented as a 1D sequence, making them versatile alternatives to RNNs and 1D CNNs for sequence modeling tasks.

---

# Page: Video and 3D Transformers

# Video and 3D Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/vivit.png](images/vivit.png)
- [vit_pytorch/cct.py](vit_pytorch/cct.py)
- [vit_pytorch/cct_3d.py](vit_pytorch/cct_3d.py)
- [vit_pytorch/vivit.py](vit_pytorch/vivit.py)

</details>



This page documents the implementations of transformer architectures designed specifically for video and three-dimensional data in the vit-pytorch library. These models extend the core Vision Transformer concept to efficiently process temporal or volumetric information. For implementations focused on 1D sequential data, see [1D and Sequence Transformers](#4.1).

## Overview

The vit-pytorch library provides two primary models for processing video and 3D data:

1. **ViViT (Video Vision Transformer)** - A specialized transformer that can process video data using factorized spatial-temporal attention mechanisms.
2. **CCT-3D (3D Compact Convolutional Transformer)** - An extension of the Compact Convolutional Transformer that uses 3D convolutions to efficiently tokenize video or volumetric data.

## Video Vision Transformer (ViViT)

ViViT extends the Vision Transformer architecture to video data by factorizing the self-attention mechanism to handle the additional temporal dimension efficiently.

### Architecture

The ViViT implementation supports two main variants:
- **Factorized Encoder**: Uses separate transformers for spatial and temporal processing
- **Factorized Self-Attention**: Alternates between spatial and temporal attention within each transformer layer

```mermaid
flowchart TD
    subgraph "ViViT Architecture"
        input["Video Input\n(b, c, frames, h, w)"]
        patching["Patch Embedding\nSpatiotemporal patches"]
        pos["Positional Embedding"]
        
        subgraph "Factorized Encoder Variant"
            spatial_transformer["Spatial Transformer\nProcess each frame separately"]
            temporal_transformer["Temporal Transformer\nProcess across frames"]
        end
        
        subgraph "Factorized Self-Attention Variant"
            factorized_transformer["Factorized Transformer\nAlternate spatial & temporal attention"]
        end
        
        pooling["Pooling (CLS token or mean)"]
        mlp["MLP Head"]
        output["Classification Output"]
    
        input --> patching
        patching --> pos
        
        pos --> spatial_transformer
        spatial_transformer --> temporal_transformer
        
        pos --> factorized_transformer
        
        temporal_transformer --> pooling
        factorized_transformer --> pooling
        
        pooling --> mlp
        mlp --> output
    end
```

Sources: [vit_pytorch/vivit.py:105-168]()

### Key Components

#### Patch and Positional Embedding

ViViT first divides the input video into spatiotemporal patches and projects them into an embedding space. Each patch encompasses multiple frames and spatial regions.

```mermaid
graph TD
    subgraph "Patch Embedding Process"
        vid["Video Input\n(b, c, frames, height, width)"]
        patch["Rearrange to Patches\n(b, f, h×w, patch_dim)"]
        norm1["Layer Normalization"]
        proj["Linear Projection"]
        norm2["Layer Normalization"]
        pos["Add Positional Embedding"]
        
        vid --> patch
        patch --> norm1
        norm1 --> proj
        proj --> norm2
        norm2 --> pos
    end
```

Sources: [vit_pytorch/vivit.py:143-147](), [vit_pytorch/vivit.py:150]()

#### Factorized Attention Mechanisms

The ViViT implementation provides two approaches to handle spatiotemporal attention efficiently:

1. **Factorized Encoder**:
   - Processes spatial dimensions using one transformer
   - Then processes temporal dimensions with another transformer
   - Uses separate CLS tokens for spatial and temporal dimensions

2. **Factorized Self-Attention**:
   - Within each transformer layer, alternates between:
   - Spatial attention (across patches within each frame)
   - Temporal attention (across frames for each spatial position)

Sources: [vit_pytorch/vivit.py:81-103](), [vit_pytorch/vivit.py:157-161]()

### Implementation Details

The main `ViT` class accepts parameters for:
- Image dimensions and patch size
- Number of frames and frame patch size
- Model dimensions and attention configuration
- Choice of factorization variant

```python
ViT(
    image_size,          # Image height and width
    image_patch_size,    # Patch size for spatial dimensions
    frames,              # Number of frames in video
    frame_patch_size,    # Number of frames per temporal patch
    num_classes,         # Number of output classes
    dim,                 # Model dimension
    spatial_depth,       # Number of spatial transformer layers
    temporal_depth,      # Number of temporal transformer layers
    heads,               # Number of attention heads
    mlp_dim,             # Hidden dimension of feedforward networks
    pool='cls',          # Pooling type ('cls' or 'mean')
    variant='factorized_encoder'  # Attention factorization approach
)
```

Sources: [vit_pytorch/vivit.py:106-126]()

### Forward Pass Flow

For a clearer understanding of the data flow in ViViT:

```mermaid
sequenceDiagram
    participant Input as "Video Input"
    participant Embed as "Patch Embedder"
    participant PosEmb as "Positional Embedding"
    
    alt Factorized Encoder
        participant SpatialTrans as "Spatial Transformer"
        participant TemporalTrans as "Temporal Transformer"
    else Factorized Self-Attention
        participant FactTrans as "Factorized Transformer"
    end
    
    participant Pool as "Pooling Layer"
    participant MLP as "MLP Head"
    
    Input->>Embed: Raw video (b, c, f, h, w)
    Embed->>PosEmb: Patches (b, f, n, d)
    
    alt Factorized Encoder
        PosEmb->>SpatialTrans: Add spatial CLS tokens
        SpatialTrans->>TemporalTrans: Spatial features
        TemporalTrans->>Pool: Add temporal CLS token
    else Factorized Self-Attention
        PosEmb->>FactTrans: Embedded patches
        FactTrans->>Pool: Processed features
    end
    
    Pool->>MLP: Pooled features
    MLP->>Output: Class probabilities
```

Sources: [vit_pytorch/vivit.py:169-214]()

## 3D Compact Convolutional Transformer (CCT-3D)

CCT-3D extends the Compact Convolutional Transformer to efficiently process 3D data like videos or volumetric medical images. It uses 3D convolutions for tokenization before applying transformer layers.

### Architecture

The CCT-3D architecture consists of two main components:
- A 3D convolutional tokenizer that converts video/volumetric data into tokens
- A transformer classifier that processes these tokens to produce the final output

```mermaid
flowchart TD
    subgraph "CCT-3D Architecture"
        input["3D Input\n(b, c, frames, h, w)"]
        
        subgraph "3D Tokenizer"
            conv3d["3D Convolutions"]
            pooling["3D Max Pooling"]
            flatten["Flatten to Sequence"]
        end
        
        subgraph "Transformer Classifier"
            pos_emb["Positional Embedding"]
            transformer["Transformer Encoder Blocks"]
            attention_pool["Attention Pooling"]
            cls_head["Classification Head"]
        end
        
        output["Classification Output"]
        
        input --> conv3d
        conv3d --> pooling
        pooling --> flatten
        
        flatten --> pos_emb
        pos_emb --> transformer
        transformer --> attention_pool
        attention_pool --> cls_head
        
        cls_head --> output
    end
```

Sources: [vit_pytorch/cct_3d.py:325-349](), [vit_pytorch/cct_3d.py:162-220](), [vit_pytorch/cct_3d.py:228-321]()

### Key Components

#### 3D Tokenizer

The 3D tokenizer uses 3D convolutions and pooling operations to convert the input video or volumetric data into a sequence of tokens:

```mermaid
graph TD
    subgraph "3D Tokenizer"
        input["Input: (b, c, frames, h, w)"]
        
        conv["3D Convolution\n(frame_kernel_size × kernel_size × kernel_size)"]
        
        activation["ReLU Activation"]
        
        pool["3D Max Pooling\n(frame_pooling_kernel_size × pooling_kernel_size × pooling_kernel_size)"]
        
        reshape["Reshape to Sequence\nb, c, f, h, w → b, (f×h×w), c"]
        
        input --> conv
        conv --> activation
        activation --> pool
        pool --> reshape
    end
```

Sources: [vit_pytorch/cct_3d.py:162-220]()

#### Transformer Classification

The transformer classifier processes the tokens from the 3D tokenizer and produces the final classification:

```mermaid
graph TD
    subgraph "Transformer Classifier"
        input["Token Sequence\n(b, seq_len, dim)"]
        
        pos["Add Positional Embedding"]
        
        blocks["Transformer Encoder Blocks"]
        
        norm["Layer Normalization"]
        
        subgraph "Sequence Pooling"
            attn_pool["Attention Pooling\nOr CLS Token Selection"]
        end
        
        fc["Fully Connected Layer"]
        
        output["Classification Output"]
        
        input --> pos
        pos --> blocks
        blocks --> norm
        norm --> attn_pool
        attn_pool --> fc
        fc --> output
    end
```

Sources: [vit_pytorch/cct_3d.py:228-321]()

### Implementation Details

The CCT-3D model can be configured with different parameters to control the tokenization and transformer parts:

```python
CCT(
    img_size=224,                 # Image height and width
    num_frames=8,                 # Number of frames in video
    embedding_dim=768,            # Model dimension
    n_input_channels=3,           # Number of input channels
    n_conv_layers=1,              # Number of convolutional layers
    frame_kernel_size=3,          # Kernel size for temporal dimension
    kernel_size=7,                # Kernel size for spatial dimensions
    stride=2,                     # Convolution stride
    padding=3,                    # Convolution padding
    pooling_kernel_size=3,        # Pooling kernel size
    pooling_stride=2,             # Pooling stride
    num_layers=12,                # Number of transformer layers
    num_heads=12,                 # Number of attention heads
    mlp_ratio=4.0,                # Expansion ratio for MLP
    num_classes=1000,             # Number of output classes
)
```

Sources: [vit_pytorch/cct_3d.py:325-384]()

## Comparison Between Models

| Feature | ViViT | CCT-3D |
|---------|-------|--------|
| **Input Tokenization** | Direct patch embedding | 3D convolutional tokenization |
| **Temporal Handling** | Factorized attention mechanisms | Integrated in 3D convolutions |
| **Positional Encoding** | Learned positional embedding | Supports learnable or sinusoidal |
| **Model Complexity** | Higher parameter count | More efficient with fewer parameters |
| **Inductive Bias** | Minimal (mostly from factorization) | Stronger (from convolutions) |
| **Typical Use Cases** | Action recognition, video classification | Video classification, medical imaging |

Sources: [vit_pytorch/vivit.py:105-168](), [vit_pytorch/cct_3d.py:325-384]()

## Usage Examples

### Using ViViT for Video Classification

```python
import torch
from vit_pytorch import ViViT

# Create a model for 16-frame video clips
model = ViViT(
    image_size=224,
    image_patch_size=16,
    frames=16,
    frame_patch_size=2,
    num_classes=1000,
    dim=512,
    spatial_depth=6,
    temporal_depth=6,
    heads=8,
    mlp_dim=2048
)

# Forward pass with a batch of videos
# Shape: [batch_size, channels, frames, height, width]
video = torch.randn(4, 3, 16, 224, 224)
prediction = model(video)  # Shape: [batch_size, num_classes]
```

Sources: [vit_pytorch/vivit.py:105-168](), [vit_pytorch/vivit.py:169-214]()

### Using CCT-3D for Video Classification

```python
import torch
from vit_pytorch import CCT_3D

# Create a model for 8-frame video clips
model = CCT_3D(
    img_size=224,
    num_frames=8,
    embedding_dim=384,
    n_conv_layers=2,
    frame_kernel_size=3,
    kernel_size=7,
    num_layers=8,
    num_heads=6,
    mlp_ratio=3.0,
    num_classes=1000
)

# Forward pass with a batch of videos
# Shape: [batch_size, channels, frames, height, width]
video = torch.randn(4, 3, 8, 224, 224)
prediction = model(video)  # Shape: [batch_size, num_classes]
```

Sources: [vit_pytorch/cct_3d.py:325-388]()

## Conclusion

Both ViViT and CCT-3D provide effective approaches for applying transformer architectures to video and 3D data. ViViT offers more flexibility with its factorization options, while CCT-3D provides a more parameter-efficient approach through its convolutional tokenization. The choice between them depends on the specific requirements of your application, including computational constraints and the nature of the data being processed.

---

# Page: NaViT for 3D Data

# NaViT for 3D Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test.yml](.github/workflows/python-test.yml)
- [tests/test.py](tests/test.py)
- [vit_pytorch/na_vit_nested_tensor.py](vit_pytorch/na_vit_nested_tensor.py)
- [vit_pytorch/na_vit_nested_tensor_3d.py](vit_pytorch/na_vit_nested_tensor_3d.py)

</details>



## Purpose and Scope

This document covers the implementation and architecture of NaViT (Nested Attention Vision Transformer) adapted for 3D volumetric data. The NaViT 3D model is designed to efficiently process variable-resolution volumetric inputs such as videos and CT scans by extending the nested tensor approach to three dimensions. 

For information about the standard NaViT model for 2D image data, see [Variable Resolution Training](#5.3).

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:135-324]()

## Architecture Overview

NaViT for 3D data extends the Vision Transformer architecture to effectively handle volumetric data (with temporal or depth dimension) while supporting variable resolutions across different inputs in a batch. It employs nested tensors to efficiently process these variable-sized inputs without padding.

```mermaid
flowchart TD
    subgraph "NaViT 3D Processing Pipeline"
        Input["3D Volumes List<br>variable resolutions"] --> PatchEmbed["Patch Embedding<br>to_patches + to_patch_embedding"]
        PatchEmbed --> PosEmbed["Factorized Positional<br>Embedding<br>(frame + height + width)"]
        PosEmbed --> TokenDrop["Token Dropout<br>(training only)"]
        TokenDrop --> RegisterTokens["Add Register Tokens"]
        RegisterTokens --> NestedTensor["Convert to Nested Tensor"]
        NestedTensor --> Transformer["Transformer Encoder"]
        Transformer --> AttnPool["Attention Pooling"]
        AttnPool --> MLP["MLP Head"]
        MLP --> Output["Class Logits"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:135-323](), [vit_pytorch/na_vit_nested_tensor_3d.py:222-323]()

## Data Representation

NaViT 3D processes volumetric data as a list of tensors, with each tensor potentially having different dimensions. This allows for efficient batch processing of variable-sized 3D inputs.

```mermaid
graph TD
    subgraph "Input Data Structure"
        Volume1["Volume 1<br>[C, F1, H1, W1]"] 
        Volume2["Volume 2<br>[C, F2, H2, W2]"]
        Volume3["Volume 3<br>[C, F3, H3, W3]"]
        VolumeN["...<br>Volume N<br>[C, FN, HN, WN]"]
    end

    subgraph "NaViT3D"
        Patch["Patch Embedding"]
        Process["Processing<br>without padding"]
    end

    Volume1 --> Patch
    Volume2 --> Patch
    Volume3 --> Patch
    VolumeN --> Patch
    Patch --> Process
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:224-229]()

## Key Components

### 1. Patch Embedding

The NaViT 3D model divides volumetric input data into 3D patches and embeds them into a fixed-dimensional space.

```mermaid
flowchart LR
    subgraph "Patch Embedding Process"
        Volume["Volume<br>[C, F, H, W]"] --> Patches["3D Patches<br>[F/PF, H/P, W/P, C×P×P×PF]"]
        Patches --> Linear["Linear Projection"] --> LayerNorm["Layer Normalization"] --> Embedding["Patch Embeddings"]
    end
```

- **Channels**: Number of input channels (e.g., 3 for RGB)
- **Patch Size**: Size of spatial patches (height and width)
- **Frame Patch Size**: Size of temporal patches

The implementation uses `Rearrange` from `einops` to reshape the input volumes into patches, followed by embedding projection:

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:179-185]()

### 2. Factorized Positional Embedding

NaViT 3D uses factorized positional embeddings for frame, height, and width dimensions. This approach reduces the number of parameters while maintaining spatial-temporal awareness.

```mermaid
flowchart TD
    subgraph "Factorized Positional Embedding"
        Indices["Position Indices<br>(f, h, w)"] --> Split["Split into Components"]
        Split --> FrameIndices["Frame Indices"]
        Split --> HeightIndices["Height Indices"]
        Split --> WidthIndices["Width Indices"]
        FrameIndices --> FrameEmbed["Frame Embeddings<br>pos_embed_frame"]
        HeightIndices --> HeightEmbed["Height Embeddings<br>pos_embed_height"]
        WidthIndices --> WidthEmbed["Width Embeddings<br>pos_embed_width"]
        FrameEmbed --> Sum(("+"))
        HeightEmbed --> Sum
        WidthEmbed --> Sum
        Sum --> Combined["Combined Positional<br>Embedding"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:187-190](), [vit_pytorch/na_vit_nested_tensor_3d.py:272-276]()

### 3. Token Dropout

During training, NaViT can randomly drop tokens to improve regularization and efficiency. The proportion of tokens to drop is controlled by the `token_dropout_prob` parameter.

```mermaid
flowchart LR
    subgraph "Token Dropout (Training Only)"
        Tokens["All Tokens"] --> Compute["Compute Keep Ratio<br>(1-dropout_prob)"]
        Compute --> Select["Randomly Select<br>Tokens to Keep"]
        Select --> ReducedTokens["Reduced Token Set"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:252-268]()

### 4. Register Tokens

NaViT includes additional learnable "register tokens" that are appended to the sequence of patch tokens. These help in capturing global context.

```mermaid
flowchart LR
    subgraph "Register Token Addition"
        PatchTokens["Patch Tokens"] --> Concat["Concatenate"]
        RegisterTokens["Register Tokens<br>(Learnable Parameters)"] --> Concat
        Concat --> Combined["Combined Tokens<br>for Transformer"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:191-193](), [vit_pytorch/na_vit_nested_tensor_3d.py:292]()

### 5. Nested Tensor Processing

The key innovation in NaViT is the use of nested tensors to efficiently process variable-sized inputs without padding.

```mermaid
flowchart TD
    subgraph "Nested Tensor Handling"
        Tokens["Tokens from<br>Different Volumes"] --> Convert["Convert to<br>Nested Tensor"]
        Convert --> Transformer["Process Through<br>Transformer"]
        Transformer --> Pool["Attention Pooling"]
        Pool --> Stack["Stack Results"]
        Stack --> Output["Final Output"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:296](), [vit_pytorch/na_vit_nested_tensor_3d.py:304]()

### 6. Transformer Architecture

The transformer component follows the standard architecture with multi-head self-attention and feed-forward networks. The model applies Layer Normalization and residual connections.

```mermaid
flowchart TD
    subgraph "Transformer Block"
        Input["Input"] --> LN1["Layer Norm"]
        LN1 --> MHSA["Multi-Head<br>Self-Attention"]
        MHSA --> Add1(("+"))
        Input --> Add1
        Add1 --> LN2["Layer Norm"]
        LN2 --> FF["Feed Forward"]
        FF --> Add2(("+"))
        Add1 --> Add2
        Add2 --> Output["Output"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:114-133]()

### 7. Attention Pooling

After transformer processing, attention pooling is used to generate a single representation for classification:

```mermaid
flowchart LR
    subgraph "Attention Pooling"
        PoolQueries["Pooling Queries<br>attn_pool_queries"] --> Attention["Cross-Attention"]
        TransformerOutput["Transformer<br>Output"] --> Attention
        Attention --> Pooled["Pooled Representation"]
        Pooled --> MLP["MLP Head"]
        MLP --> Output["Class Logits"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:309-323]()

## Implementation Details

The `NaViT` class is initialized with several key parameters:

| Parameter | Description |
|-----------|-------------|
| `image_size` | Spatial dimensions of input volumes |
| `max_frames` | Maximum number of frames in temporal dimension |
| `patch_size` | Size of spatial patches |
| `frame_patch_size` | Size of temporal patches |
| `num_classes` | Number of output classes |
| `dim` | Embedding dimension |
| `depth` | Number of transformer layers |
| `heads` | Number of attention heads |
| `mlp_dim` | Dimension of the feed-forward network |
| `token_dropout_prob` | Probability of dropping tokens during training |

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:135-156]()

## Code Integration

The NaViT 3D model takes a list of variable-sized 3D volumes as input. Here's the expected usage pattern:

```mermaid
flowchart LR
    subgraph "Using NaViT for 3D Data"
        Init["Initialize Model<br>NaViT(...)"] --> Create["Create Input Data<br>List of 3D Volumes"]
        Create --> Forward["Forward Pass<br>model(volumes)"]
        Forward --> Process["Process Output<br>Logits"]
    end
```

Example instantiation and usage:

```python
model = NaViT(
    image_size = 256,
    max_frames = 8,
    patch_size = 32,
    frame_patch_size = 2,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048,
    token_dropout_prob = 0.1
)

# Example input: List of variable-sized 3D volumes
volumes = [
    torch.randn(3, 2, 256, 256),  # [C, F, H, W]
    torch.randn(3, 8, 128, 128),
    torch.randn(3, 4, 128, 256)
]

# Forward pass
output = model(volumes)  # Shape: [batch_size, num_classes]
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:331-354]()

## Technical Requirements

NaViT 3D relies on PyTorch's nested tensor functionality, which requires PyTorch 2.5 or newer:

```mermaid
flowchart TD
    subgraph "Technical Requirements"
        PyTorch["PyTorch 2.5+<br>with nested tensor support"]
        EinOps["einops<br>for tensor manipulations"]
    end
    PyTorch --> NaViT["NaViT 3D<br>Implementation"]
    EinOps --> NaViT
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:159-160]()

## Applications and Use Cases

NaViT for 3D data is particularly well-suited for:

1. **Medical Imaging**: Processing 3D medical scans (CT, MRI) of varying sizes
2. **Video Analysis**: Handling videos with different temporal and spatial dimensions
3. **Volumetric Data Classification**: Any task requiring classification of 3D data with variable resolutions

The architecture's ability to efficiently handle variable-sized inputs without padding makes it particularly useful for datasets where input dimensions vary significantly.

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:346-352]()

---

# Page: Training Techniques

# Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/mae.png](images/mae.png)
- [vit_pytorch/distill.py](vit_pytorch/distill.py)
- [vit_pytorch/mae.py](vit_pytorch/mae.py)
- [vit_pytorch/t2t.py](vit_pytorch/t2t.py)

</details>



This page describes the various training techniques available in the vit-pytorch library for effectively training Vision Transformer models. While traditional supervised learning with labeled data is always an option, this library implements several advanced training methodologies that can improve performance, reduce data requirements, or enable pre-training on unlabeled data.

For detailed information about specific model architectures, see [Core Architecture](#2) and [ViT Variants](#3).

## Overview of Training Approaches

```mermaid
flowchart TD
    subgraph "ViT Training Techniques"
        direction TB
        
        SL["Supervised Learning"] --> |"Requires labeled data"| CE["Cross-entropy loss<br/>with labeled data"]
        
        KD["Knowledge Distillation"] --> |"Teacher-student"| DW["DistillWrapper<br/>Transfer knowledge from<br/>larger to smaller models"]
        
        SSL["Self-Supervised Learning"] --> MAE["Masked Autoencoder<br/>Reconstruct masked patches"]
        SSL --> SimMIM["SimMIM<br/>Simple mask reconstruction"]
        SSL --> MPP["Masked Patch Prediction<br/>Predict masked tokens"]
        SSL --> DINO["DINO<br/>Self-distillation with no labels"]
        SSL --> ES["EsViT<br/>Emerging properties"]
        
        VR["Variable Resolution"] --> NaViT["NaViT<br/>Train with multiple<br/>image resolutions"]
    end
```

Sources: [README.md:30-42]()

The vit-pytorch library provides implementations for several modern training techniques that have shown significant improvements for Vision Transformers:

1. **Knowledge Distillation**: Transferring knowledge from a larger "teacher" model to a smaller "student" ViT
2. **Self-Supervised Learning**: Training on large amounts of unlabeled data using tasks like:
   - Masked patch reconstruction
   - Masked token prediction
   - Self-distillation approaches
3. **Variable Resolution Training**: Training with images at multiple resolutions to improve efficiency and performance

Let's examine each approach in detail.

## Knowledge Distillation

```mermaid
flowchart LR
    subgraph "Knowledge Distillation Architecture"
        direction LR
        
        IMG["Input Image"]
        
        subgraph "Teacher Model"
            TM["Pretrained<br/>CNN/ViT"]
        end
        
        subgraph "Student Model"
            SM["DistillableViT"]
            DT["Distillation Token"]
            SM --> DT
        end
        
        IMG --> TM
        IMG --> SM
        
        TM --> |"Teacher logits<br/>(frozen)"| DL["Distillation Loss"]
        DT --> |"Distillation logits"| DL
        SM --> |"Student logits"| CL["Classification Loss"]
        
        DL --> TL["Total Loss"]
        CL --> TL
        
        TL --> |"Backprop"| SM
    end
```

Sources: [vit_pytorch/distill.py:21-68](), [vit_pytorch/distill.py:105-159](), [README.md:233-287]()

Knowledge distillation enables training a smaller, more efficient ViT model (the student) by leveraging the knowledge of a pre-trained, typically larger model (the teacher). The implementation in vit-pytorch consists of:

1. **Distillable Model Variants**: 
   - `DistillableViT` - A version of the standard ViT that can accept distillation tokens
   - `DistillableT2TViT` - A distillable version of the Token-to-Token ViT
   - `DistillableEfficientViT` - A distillable version of the Efficient ViT

2. **Distillation Wrapper**: 
   - `DistillWrapper` class that manages the distillation process between teacher and student models
   - Accepts a temperature parameter that controls the softness of probability distribution
   - Blends classification loss and distillation loss with an alpha parameter

### Implementation Details

The distillation mechanism works by:

1. Adding a learnable distillation token to the student model (similar to the CLS token)
2. Passing the input image through both teacher and student models
3. Computing two losses:
   - Standard classification loss between student outputs and labels
   - Distillation loss between teacher outputs and the distillation token projection
4. Combining these losses with a weighting factor alpha

```mermaid
sequenceDiagram
    participant I as "Image"
    participant T as "Teacher Model"
    participant S as "DistillableViT"
    participant D as "DistillWrapper"
    
    I ->> T: Forward pass (frozen)
    I ->> S: Forward pass with distillation token
    T ->> D: Teacher logits
    S ->> D: Student logits & distillation token
    D ->> D: Compute classification loss
    D ->> D: Compute distillation loss
    D ->> D: Combine losses with alpha weighting
    D ->> S: Backpropagate gradients
```

Sources: [vit_pytorch/distill.py:105-159]()

### Example Usage

To use knowledge distillation with a ViT model:

1. Create a `DistillableViT` student model
2. Create or load a teacher model (e.g., ResNet or another ViT)
3. Wrap both in a `DistillWrapper`
4. Train with the combined loss

After training, you can convert the distilled model back to a standard ViT using the `to_vit()` method.

Sources: [README.md:233-287](), [vit_pytorch/distill.py:59-62]()

## Self-Supervised Learning

Self-supervised learning enables pre-training Vision Transformers on large amounts of unlabeled data by designing pretext tasks that create artificial supervision signals. The vit-pytorch library implements several approaches:

### Masked Autoencoder (MAE)

```mermaid
flowchart TD
    subgraph "Masked Autoencoder Architecture"
        direction TB
        
        IMG["Input Image"] --> PATCH["Patch Embedding"]
        PATCH --> MASK["Random Masking<br/>(~75% of patches)"]
        
        subgraph "Encoder (ViT)"
            ENC["Process only<br/>unmasked patches"]
        end
        
        subgraph "Decoder (Light Transformer)"
            DEC["Reconstruct<br/>masked patches"]
        end
        
        MASK --> |"Unmasked<br/>tokens"| ENC
        ENC --> |"Encoded<br/>features"| DEC
        MASK --> |"Mask<br/>tokens"| DEC
        
        DEC --> |"Predicted<br/>pixel values"| LOSS["MSE Loss"]
        MASK --> |"Original<br/>masked patches"| LOSS
    end
```

Sources: [vit_pytorch/mae.py:8-104](), [README.md:880-923]()

The Masked Autoencoder (MAE) is a self-supervised pretraining approach proposed by Kaiming He et al. The implementation in vit-pytorch:

1. Randomly masks a high portion (75% recommended) of image patches
2. Processes only the unmasked patches through the ViT encoder
3. Uses a smaller decoder to reconstruct the masked patches
4. Trains the encoder to learn useful representations by minimizing reconstruction error

Key components of the MAE implementation:
- Masking is done by randomly selecting indices to mask
- The encoder only processes unmasked tokens (saving computation)
- The decoder receives both encoded tokens and mask tokens with position embeddings
- Reconstruction loss is calculated only on the masked patches

### Simple Masked Image Modeling (SimMIM)

```mermaid
flowchart LR
    subgraph "Simple Masked Image Modeling"
        direction LR
        
        IMG["Input Image"] --> PATCH["Patch Embedding"]
        PATCH --> MASK["Random Masking<br/>(~50% of patches)"]
        
        MASK --> |"All tokens with<br/>masked positions"| ENC["ViT Encoder"]
        
        ENC --> |"Features at<br/>masked positions"| PROJ["Linear Projection"]
        
        PROJ --> |"Predicted<br/>pixel values"| LOSS["L1 Loss"]
        MASK --> |"Original<br/>masked patches"| LOSS
    end
```

Sources: [README.md:840-877]()

SimMIM (Simple Masked Image Modeling) is a simpler approach to masked image modeling where:

1. A portion of image patches are randomly masked (50% recommended)
2. All tokens (including masked ones) are processed by the ViT encoder
3. A simple linear projection maps encoder features to pixel values at masked positions
4. The model is trained to minimize the L1 loss between predicted and actual pixel values

### Masked Patch Prediction (MPP)

```mermaid
flowchart TD
    subgraph "Masked Patch Prediction"
        direction TB
        
        IMG["Input Image"] --> PATCH["Patch Embedding"]
        PATCH --> SEL["Select tokens for prediction<br/>(~15% of patches)"]
        
        SEL --> |"70% of selected<br/>tokens"| MASK["Replace with<br/>MASK token"]
        SEL --> |"30% of selected<br/>tokens"| RAND["Replace with<br/>random patch"]
        
        PATCH --> |"All tokens"| ENC["ViT Encoder"]
        MASK --> ENC
        RAND --> ENC
        
        ENC --> |"Features at<br/>masked positions"| PRED["Predict original<br/>patch embeddings"]
        
        PRED --> LOSS["Prediction Loss"]
        SEL --> |"Original<br/>embeddings"| LOSS
    end
```

Sources: [README.md:925-969]()

Masked Patch Prediction (MPP) is similar to the masked language modeling approach used in BERT:

1. A small percentage (~15%) of patches are selected for prediction
2. Selected patches are replaced with:
   - A special MASK token (50% of the time)
   - A random patch from elsewhere in the image (30% of the time)
   - Left unchanged (20% of the time)
3. The model is trained to predict the original patch embeddings for the selected positions

## Variable Resolution Training (NaViT)

```mermaid
flowchart TD
    subgraph "NaViT Variable Resolution Training"
        direction TB
        
        IMGS["Images of Different<br/>Resolutions"] --> PACK["Pack into<br/>batch elements"]
        
        PACK --> PATCH["Patch Embedding"]
        
        PATCH --> SEQ["Variable-length<br/>token sequences"]
        
        SEQ --> |"Masked self-attention<br/>with padding"| ATT["Attention Layers"]
        
        ATT --> |"Different outputs<br/>per image"| OUT["Model Outputs"]
    end
```

Sources: [README.md:144-231]()

NaViT (Native Vision Transformer) is an approach that allows training with images of multiple resolutions packed into a single batch:

1. Images with different resolutions generate different numbers of patches
2. These variable-length token sequences are processed with masked self-attention
3. The model learns to handle variations in image size and aspect ratio
4. This flexibility leads to both faster training and improved accuracy

Key components of NaViT include:
- Factorized 2D positional encodings
- Query-key normalization
- Token dropping for regularization
- Ability to process images with arbitrary dimensions

## Comparison of Self-Supervised Methods

| Method | Masking Ratio | Decoder | Loss Type | Distinctive Feature |
|--------|--------------|---------|-----------|---------------------|
| MAE    | 75%          | Light transformer | MSE on pixels | Only processes unmasked patches in encoder |
| SimMIM | 50%          | Linear layer | L1 on pixels | Extreme simplicity |
| MPP    | 15%          | None (direct prediction) | CE on patch embeddings | Uses BERT-like masking strategy |
| DINO   | None (no masking) | None | Self-distillation | Uses momentum teacher and student networks |

Sources: [README.md:840-1003]()

## Integration with Model Variants

The training techniques in this library are designed to work with various ViT model variants. For example:

1. The `DistillWrapper` can work with:
   - `DistillableViT` (standard Vision Transformer)
   - `DistillableT2TViT` (Token-to-Token Vision Transformer)
   - `DistillableEfficientViT` (Efficient Vision Transformer)

2. The `MAE` class accepts any encoder with the standard ViT interface

3. Self-supervised techniques generally train a standard ViT which can then be fine-tuned for specific downstream tasks

Sources: [vit_pytorch/distill.py:21-101](), [vit_pytorch/mae.py:8-40]()

## Training Process Workflow

```mermaid
flowchart LR
    subgraph "Training Process"
        direction LR
        
        START["Initialize Model<br/>& Training Technique"] --> BATCH["Load Batch"]
        
        BATCH --> FWD["Forward Pass<br/>(model-specific)"]
        
        FWD --> LOSS["Compute Loss<br/>(technique-specific)"]
        
        LOSS --> BACK["Backward Pass"]
        
        BACK --> OPT["Optimizer Step"]
        
        OPT --> |"Next<br/>batch"| BATCH
        
        OPT --> |"Training<br/>complete"| SAVE["Save Model"]
        
        SAVE --> FINE["Fine-tune or<br/>Deploy Model"]
    end
```

Sources: [README.md:840-1003]()

The general workflow for training a ViT model using any of these techniques follows a standard PyTorch training loop pattern, but with technique-specific forward passes and loss calculations. After pre-training with self-supervised techniques or knowledge distillation, the model can be fine-tuned on downstream tasks or used directly.

## Model Checkpointing and Conversion

After training with specialized techniques, models can be converted or checkpointed:

1. **Distillation**: `DistillableViT` can be converted to a standard `ViT` using the `to_vit()` method
2. **Self-Supervised**: After pre-training with MAE, SimMIM, or MPP, the encoder can be saved and used for downstream tasks

Sources: [vit_pytorch/distill.py:59-62](), [README.md:875-877](), [README.md:921-922]()

---

# Page: Knowledge Distillation

# Knowledge Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/distill.py](vit_pytorch/distill.py)
- [vit_pytorch/t2t.py](vit_pytorch/t2t.py)

</details>



## Overview

Knowledge Distillation is a technique implemented in vit-pytorch that enables training smaller, more efficient Vision Transformer models (students) by leveraging the knowledge from larger pre-trained models (teachers). This approach allows for creating compact models that maintain competitive performance while requiring fewer computational resources during inference.

This page documents the Knowledge Distillation implementation in vit-pytorch, covering the architecture, components, and usage patterns. For information about self-supervised learning techniques, see [Self-Supervised Learning](#5.2).

Sources: [vit_pytorch/distill.py:1-159]()

## Architecture

The knowledge distillation system in vit-pytorch consists of two main components:
1. Distillable model variants that can accept distillation signals
2. A wrapper class that coordinates the distillation process between teacher and student models

```mermaid
flowchart TD
    subgraph "Knowledge Distillation System"
        Teacher["Teacher Model
        (pre-trained ViT)"]
        
        Student["Student Model
        (DistillableViT variants)"]
        
        DistillWrapper["DistillWrapper
        Coordinates distillation"]
        
        Teacher -->|"Forward pass (frozen)"| TeacherLogits["Teacher Logits"]
        Student -->|"Forward pass"| StudentOutput["Student Outputs
        1. Regular Logits
        2. Distillation Logits"]
        
        TeacherLogits -->|"Knowledge transfer"| DistillWrapper
        StudentOutput -->|"Student predictions"| DistillWrapper
        
        DistillWrapper -->|"Combined loss"| TotalLoss["Total Loss
        α·Distill_Loss + (1-α)·CE_Loss"]
    end
```

Sources: [vit_pytorch/distill.py:105-159]()

### Distillable Model Variants

The library provides distillable versions of several Vision Transformer architectures:

```mermaid
classDiagram
    class DistillMixin {
        +forward(img, distill_token)
        #_attend(x)
    }
    
    class ViT {
        Base Vision Transformer
    }
    
    class T2TViT {
        Token-to-Token Vision Transformer
    }
    
    class EfficientViT {
        Efficient Vision Transformer
    }
    
    class DistillableViT {
        +to_vit()
        +_attend(x)
    }
    
    class DistillableT2TViT {
        +to_vit()
        +_attend(x)
    }
    
    class DistillableEfficientViT {
        +to_vit()
        +_attend(x)
    }
    
    DistillMixin <|-- DistillableViT
    DistillMixin <|-- DistillableT2TViT
    DistillMixin <|-- DistillableEfficientViT
    
    ViT <|-- DistillableViT
    T2TViT <|-- DistillableT2TViT
    EfficientViT <|-- DistillableEfficientViT
```

Each distillable model variant inherits from both the original ViT implementation and the `DistillMixin` class. The mixin adds the necessary functionality to:
- Process a special distillation token
- Return both regular output logits and distillation token representations

Sources: [vit_pytorch/distill.py:22-101]()

### DistillMixin

The `DistillMixin` class modifies the forward pass of Vision Transformer models to handle a special distillation token:

1. It accepts an optional distillation token in the forward method
2. If present, the token is appended to the sequence of tokens after the class and patch tokens
3. After transformer processing, the distillation token is extracted and returned separately
4. This allows the distillation token to learn to mimic the teacher's knowledge

Sources: [vit_pytorch/distill.py:22-49]()

### DistillWrapper

The `DistillWrapper` class coordinates the distillation process:

```mermaid
flowchart LR
    subgraph "DistillWrapper Components"
        direction TB
        
        TeacherModel["Teacher Model
        (frozen)"]
        
        StudentModel["Student Model
        (trainable)"]
        
        DistillToken["Distillation Token
        (learnable parameter)"]
        
        DistillMLP["Distillation MLP
        projects token to logits"]
        
        CombineLoss["Loss Combination
        α·Distill + (1-α)·CE"]
    end
    
    Image["Input Image"] --> TeacherModel
    Image --> StudentModel
    
    DistillToken -->|"Provided to"| StudentModel
    
    TeacherModel -->|"Teacher logits"| SoftTargets["Soft targets"]
    
    StudentModel -->|"Regular logits"| RegularLoss["CE Loss
    with ground truth"]
    
    StudentModel -->|"Distill token"| DistillMLP
    DistillMLP -->|"Distill logits"| DistillLoss["Distillation Loss
    KL-div or CE"]
    
    Labels["Ground Truth
    Labels"] --> RegularLoss
    
    SoftTargets --> DistillLoss
    
    RegularLoss --> CombineLoss
    DistillLoss --> CombineLoss
    
    CombineLoss --> FinalLoss["Final Loss"]
```

The wrapper takes care of:
1. Running the teacher model (with gradients disabled)
2. Running the student model with the distillation token
3. Computing the standard cross-entropy loss with ground truth labels
4. Computing the distillation loss (KL divergence or cross-entropy)
5. Combining these losses based on the `alpha` parameter

Sources: [vit_pytorch/distill.py:105-159]()

## Usage Guide

### Creating Distillable Models

To use knowledge distillation, first create a distillable student model:

```python
from vit_pytorch.distill import DistillableViT

# Create a distillable Vision Transformer
student = DistillableViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 384,
    depth = 6,
    heads = 6,
    mlp_dim = 1536
)
```

You also need a pre-trained teacher model, which can be any standard Vision Transformer:

```python
from vit_pytorch import ViT

# Create a larger teacher model
teacher = ViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 512,
    depth = 12,
    heads = 8,
    mlp_dim = 2048
)

# Load pre-trained weights
teacher.load_state_dict(torch.load('path/to/teacher/weights.pt'))
```

### Setting Up Distillation

Set up the distillation process by creating a `DistillWrapper`:

```python
from vit_pytorch.distill import DistillWrapper

# Create the distillation wrapper
distiller = DistillWrapper(
    teacher = teacher,
    student = student,
    temperature = 3.0,  # Temperature for soft targets
    alpha = 0.5         # Weight balance between distillation and regular loss
)
```

### Training Loop

The training loop uses the wrapper for combined loss calculation:

```python
optimizer = torch.optim.Adam(distiller.parameters(), lr=1e-4)

for epoch in range(num_epochs):
    for batch, labels in dataloader:
        optimizer.zero_grad()
        
        # Combined loss (cross-entropy + distillation)
        loss = distiller(batch, labels)
        
        loss.backward()
        optimizer.step()
```

### Converting Back to Standard ViT

After training, you can convert the distilled model back to a standard ViT:

```python
# Convert to standard ViT (removing distillation-specific components)
vit_model = student.to_vit()

# Use for inference
predictions = vit_model(images)
```

Sources: [vit_pytorch/distill.py:105-159]()

## Distillation Process Details

### Internal Architecture

The knowledge distillation implementation adds a special distillation token to the student model's token sequence:

```mermaid
flowchart LR
    subgraph "Token Processing in DistillableViT"
        direction LR
        
        img["Input Image"] -->|"Patch embedding"| patches["Patch Tokens"]
        
        cls["CLS Token"] --> concat1["Concatenate"]
        patches --> concat1
        
        concat1 -->|"+ Position Embeddings"| tokens1["CLS + Patch Tokens"]
        
        distill["Distillation Token"] --> concat2["Concatenate"]
        tokens1 --> concat2
        
        concat2 --> transformer["Transformer Encoder"]
        
        transformer --> split["Split Tokens"]
        
        split -->|"CLS + Patch Tokens"| regular["Regular Processing"]
        split -->|"Distillation Token"| distillMLP["Distillation MLP"]
        
        regular --> studentLogits["Student Logits"]
        distillMLP --> distillLogits["Distillation Logits"]
    end
```

During the forward pass with distillation:
1. The input image is processed into patch tokens
2. The CLS token and patch tokens are combined and positional embeddings added
3. If distillation is enabled, a distillation token is appended to the sequence
4. The entire sequence passes through the transformer
5. The distillation token is extracted and processed through a separate MLP
6. The model returns both regular logits and the processed distillation token

Sources: [vit_pytorch/distill.py:22-49]()

### Loss Calculation

The distillation process uses two loss components:

1. **Standard Cross-Entropy Loss**: Between student's regular output and ground truth labels
2. **Distillation Loss**: Either KL divergence loss (soft) or cross-entropy loss (hard) between:
   - Student's distillation logits
   - Teacher's output logits

These are combined using the alpha parameter: `total_loss = (1-α) * ce_loss + α * distill_loss`

For soft distillation, the temperature parameter `T` controls the softness of the probability distribution, making the distillation process focus more on the relative relationships between classes.

Sources: [vit_pytorch/distill.py:135-159]()

## Advanced Configuration

### Controlling the Distillation Process

The `DistillWrapper` accepts several parameters to tune the distillation process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| temperature | float | 1.0 | Controls the softness of teacher probability distribution |
| alpha | float | 0.5 | Weight balance between distillation loss and CE loss |
| hard | bool | False | Whether to use hard (argmax) or soft targets |
| mlp_layernorm | bool | False | Whether to use LayerNorm in the distillation MLP |

These parameters can be adjusted to optimize the knowledge transfer based on your specific task and model sizes.

Sources: [vit_pytorch/distill.py:105-115]()

### Supported Model Types

The library supports distillation for multiple ViT variants:

1. **Base Vision Transformer**: Through `DistillableViT`
2. **Token-to-Token ViT**: Through `DistillableT2TViT`  
3. **Efficient ViT**: Through `DistillableEfficientViT`

Each variant follows the same distillation pattern but maintains the architecture-specific components of its parent class.

Sources: [vit_pytorch/distill.py:51-101]()

## Best Practices

1. **Teacher Model Selection**: Choose a well-performing teacher model, typically larger than the student
2. **Temperature Tuning**: Higher temperatures (2-4) often work better as they soften the probability distribution
3. **Alpha Balance**: Start with α=0.5 and adjust based on validation performance
4. **Student Capacity**: Ensure the student model has sufficient capacity to learn from the teacher
5. **Initialization**: Initialize the student model with random weights rather than partial teacher weights
6. **Learning Rate**: Often a smaller learning rate is beneficial for distillation compared to standard training

Knowledge distillation is particularly effective when:
- Deploying models to resource-constrained environments
- Reducing inference time while maintaining reasonable accuracy
- Converting large pre-trained models into more efficient versions

---

# Page: Self-Supervised Learning

# Self-Supervised Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/mae.png](images/mae.png)
- [vit_pytorch/__init__.py](vit_pytorch/__init__.py)
- [vit_pytorch/dino.py](vit_pytorch/dino.py)
- [vit_pytorch/mae.py](vit_pytorch/mae.py)
- [vit_pytorch/mpp.py](vit_pytorch/mpp.py)

</details>



This document describes the self-supervised learning methods implemented in the vit-pytorch library. Self-supervised learning allows Vision Transformers to learn meaningful representations from unlabeled data by solving pretext tasks. The library implements several state-of-the-art approaches, including Masked Autoencoder (MAE), Masked Patch Prediction (MPP), and DINO. For specific details about individual implementations, see [MAE (Masked Autoencoder)](#5.2.1) and [DINO and EsViT](#5.2.2).

## Overview of Self-Supervised Learning in ViT

Self-supervised learning enables models to learn useful representations without requiring explicit labels. The vit-pytorch library implements three main approaches:

```mermaid
flowchart LR
    subgraph "Self-Supervised Learning Approaches"
        MAE["MAE (Masked Autoencoder)"]
        MPP["MPP (Masked Patch Prediction)"]
        DINO["DINO (Distillation with No Labels)"]
    end
    
    subgraph "Key Principles"
        Masking["Patch Masking"]
        Reconstruction["Reconstruction Tasks"]
        Contrastive["Contrastive Learning"]
    end
    
    MAE --> Masking
    MAE --> Reconstruction
    MPP --> Masking
    MPP --> Reconstruction
    DINO --> Contrastive
```

Sources: [vit_pytorch/__init__.py:4-5](), [vit_pytorch/mae.py:8-104](), [vit_pytorch/mpp.py:79-175](), [vit_pytorch/dino.py:184-303]()

## Masked Autoencoder (MAE)

MAE is a self-supervised approach that trains Vision Transformers by masking random patches of an input image and reconstructing the missing patches.

```mermaid
flowchart TB
    Image["Input Image"] --> Patches["Divide into Patches"]
    Patches --> Masking["Mask Random Patches\n(75% by default)"]
    Masking --> Split["Split into Masked/Unmasked"]
    
    Split --> Unmasked["Unmasked Patches"]
    Split --> Masked["Masked Patches"]
    
    Unmasked --> Encoder["ViT Encoder"]
    Encoder --> EncodedTokens["Encoded Tokens"]
    
    EncodedTokens --> Decoder["Lightweight Decoder"]
    MaskToken["Mask Tokens"] --> Decoder
    
    Decoder --> PredictedPatches["Predicted Patches"]
    Masked --> Loss["MSE Loss"]
    PredictedPatches --> Loss
```

### Implementation Details

The MAE class in vit-pytorch takes an encoder (Vision Transformer) and builds a decoder on top of it:

- **Masking Strategy**: Randomly masks patches with a high ratio (75% by default)
- **Encoder**: Processes only the unmasked patches to create a latent representation
- **Decoder**: Lightweight transformer that takes encoded tokens and mask tokens to predict pixels
- **Loss Function**: Mean squared error between predicted and original masked patches

Sources: [vit_pytorch/mae.py:8-104]()

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Encoder | Process unmasked patches | Uses the provided Vision Transformer |
| Masking Ratio | Control percentage of patches to mask | Default is 0.75 (75%) |
| Decoder | Reconstruct masked patches | Lightweight transformer with configurable depth |
| Mask Token | Learnable token for masked positions | Parameter that is repeated for all masked positions |
| Reconstruction Loss | Train the model | MSE loss between original and predicted patches |

Sources: [vit_pytorch/mae.py:8-40]()

### MAE Forward Process

1. Divide input image into patches
2. Randomly select patches to mask based on masking ratio
3. Process unmasked patches through the encoder
4. Pass encoded representations to decoder along with mask tokens
5. Predict pixel values for masked patches
6. Calculate reconstruction loss

Sources: [vit_pytorch/mae.py:41-104]()

## Masked Patch Prediction (MPP)

MPP is another masked modeling approach that focuses on predicting discretized representations of masked patches rather than reconstructing exact pixel values.

```mermaid
flowchart TB
    Image["Input Image"] --> Patches["Divide into Patches"]
    Patches --> Masking["Mask Random Patches\n(15% by default)"]
    
    Masking --> MaskedInput["Masked Input"]
    MaskedInput --> Transformer["ViT Transformer"]
    
    Transformer --> Prediction["Predict Discretized Values"]
    Prediction --> Loss["Classification Loss"]
    
    subgraph "Discretization Process"
        OriginalPatches["Original Patches"] --> AvgPool["Average Pool"]
        AvgPool --> Discretize["Discretize to Bins"]
        Discretize --> Labels["Target Labels"]
    end
    
    Labels --> Loss
```

### Implementation Details

MPP differs from MAE in several ways:

- **Masking Strategy**: Uses a lower masking ratio (15% by default)
- **Target Representation**: Discretizes patch values into bins for classification
- **Processing**: Processes the entire input with masks, rather than only unmasked tokens
- **Loss Function**: Cross-entropy classification loss instead of MSE

Sources: [vit_pytorch/mpp.py:33-73](), [vit_pytorch/mpp.py:79-175]()

## DINO (Distillation with No Labels)

DINO is a self-distillation approach that uses a teacher-student framework without requiring labels.

```mermaid
flowchart TB
    Image["Input Image"] --> Aug1["Augmentation 1"]
    Image --> Aug2["Augmentation 2"]
    
    Aug1 --> LocalCrop1["Local Crop"]
    Aug1 --> GlobalCrop1["Global Crop"]
    Aug2 --> LocalCrop2["Local Crop"]
    Aug2 --> GlobalCrop2["Global Crop"]
    
    LocalCrop1 --> Student["Student Encoder"]
    LocalCrop2 --> Student
    GlobalCrop1 --> Teacher["Teacher Encoder"]
    GlobalCrop2 --> Teacher
    
    Student --> StudentProj["Student Projection"]
    Teacher --> TeacherProj["Teacher Projection"]
    
    StudentProj --> Loss["Distillation Loss"]
    TeacherProj --> Loss
    
    Student -- "EMA\nUpdate" --> Teacher
```

### Implementation Details

DINO implements a self-distillation framework:

- **Dual Architecture**: Uses a student network that learns from a teacher network
- **Teacher Updates**: Teacher is updated using exponential moving average (EMA) of student weights
- **Multi-crop Strategy**: Applies different crops (local and global) to create different views
- **Centering Mechanism**: Prevents representation collapse with a centering approach
- **Temperature Parameters**: Different temperatures for student and teacher to control softness of distributions

Sources: [vit_pytorch/dino.py:40-53](), [vit_pytorch/dino.py:184-303]()

### Key Components of DINO

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Student Encoder | Learn representations | Regular Vision Transformer |
| Teacher Encoder | Provide targets | Copy of student, updated with EMA |
| Augmentation | Create different views | Random crops, color jitter, grayscale, etc. |
| Multi-crop | Different scale views | Local (small) and global (large) crops |
| Loss Function | Align student with teacher | Cross-entropy between probability distributions |
| Centering | Prevent collapse | Moving average of teacher outputs |

Sources: [vit_pytorch/dino.py:184-267]()

## Code Structure and Relationships

```mermaid
classDiagram
    class MAE {
        +encoder: ViT
        +decoder: Transformer
        +masking_ratio: float
        +mask_token: Parameter
        +forward(img): loss
    }
    
    class MPP {
        +transformer: ViT
        +mask_prob: float
        +replace_prob: float
        +random_patch_prob: float
        +forward(input): loss
    }
    
    class Dino {
        +student_encoder: NetWrapper
        +teacher_encoder: NetWrapper
        +augment1: Module
        +augment2: Module
        +student_temp: float
        +teacher_temp: float
        +forward(x): loss
        +update_moving_average()
    }
    
    class ViT {
        +to_patch_embedding: Sequential
        +transformer: Transformer
        +forward(img): classification
    }
    
    ViT <-- MAE: uses
    ViT <-- MPP: uses
    ViT <-- Dino: uses
```

Sources: [vit_pytorch/mae.py:8-40](), [vit_pytorch/mpp.py:79-116](), [vit_pytorch/dino.py:184-246]()

## Usage Patterns

The self-supervised learning implementations share a common usage pattern:

1. Create a Vision Transformer model
2. Wrap it in the self-supervised learning class (MAE, MPP, or DINO)
3. Train the model using unlabeled data
4. Use the pre-trained encoder for downstream tasks

```mermaid
flowchart LR
    subgraph "Setup"
        CreateViT["Create ViT Model"]
        CreateSSL["Create Self-Supervised Wrapper\n(MAE, MPP, or DINO)"]
    end
    
    subgraph "Training"
        Forward["Forward Pass\nwith Unlabeled Images"]
        Loss["Calculate Loss"]
        Backprop["Backpropagation"]
        UpdateWeights["Update Weights"]
    end
    
    subgraph "Usage"
        ExtractEncoder["Extract Pre-trained Encoder"]
        Finetune["Fine-tune on Downstream Task"]
        or["or"]
        UseFeatures["Use as Feature Extractor"]
    end
    
    CreateViT --> CreateSSL
    CreateSSL --> Forward
    Forward --> Loss
    Loss --> Backprop
    Backprop --> UpdateWeights
    UpdateWeights --> Forward
    
    UpdateWeights --> ExtractEncoder
    ExtractEncoder --> Finetune
    ExtractEncoder --> or
    or --> UseFeatures
```

Sources: [vit_pytorch/__init__.py:1-5](), [vit_pytorch/mae.py:8-104](), [vit_pytorch/mpp.py:79-175](), [vit_pytorch/dino.py:184-303]()

## Comparison of Self-Supervised Methods

| Method | Key Principle | Masking Strategy | Loss Type | Strengths |
|--------|--------------|------------------|-----------|-----------|
| MAE | Reconstruction | High ratio (75%) | MSE | Efficient training, only processes unmasked tokens |
| MPP | Classification | Lower ratio (15%) | Cross-entropy | Focuses on semantic understanding |
| DINO | Self-distillation | None (uses crops) | Soft cross-entropy | Good for learning invariant features |

Sources: [vit_pytorch/mae.py:8-20](), [vit_pytorch/mpp.py:79-93](), [vit_pytorch/dino.py:184-201]()

## Summary

The vit-pytorch library implements three major self-supervised learning approaches for Vision Transformers:

1. **MAE (Masked Autoencoder)**: Reconstructs masked patches from unmasked patches
2. **MPP (Masked Patch Prediction)**: Predicts discretized values of masked patches
3. **DINO**: Uses self-distillation between a student and teacher network with different views

These methods enable training Vision Transformers on unlabeled data, producing powerful representations that can be used for downstream tasks through fine-tuning or feature extraction.

---

# Page: MAE (Masked Autoencoder)

# MAE (Masked Autoencoder)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/mae.png](images/mae.png)
- [vit_pytorch/mae.py](vit_pytorch/mae.py)

</details>



## Purpose and Scope

This document describes the implementation of Masked Autoencoder (MAE) in the vit-pytorch library, a self-supervised learning technique for pre-training Vision Transformers. MAE works by masking random patches of an image and training the model to reconstruct the missing patches. This page covers the architecture, workflow, and implementation details of the MAE class. For other self-supervised learning techniques like DINO and EsViT, see [DINO and EsViT](#5.2.2).

## Overview

Masked Autoencoder (MAE) is a self-supervised pre-training approach for Vision Transformers that:

1. Randomly masks a large portion (typically 75%) of image patches
2. Processes only the visible (unmasked) patches through an encoder
3. Uses a lightweight decoder to reconstruct the masked patches
4. Trains the model by minimizing the reconstruction error

This approach enables Vision Transformers to learn useful visual representations without requiring labeled data, which is especially valuable when labeled datasets are limited.

```mermaid
flowchart LR
    subgraph "MAE Training Process"
        A["Input Image"] --> B["Patch Embedding"]
        B --> C["Mask 75% Patches"]
        C --> D["Encode Visible Patches"]
        D --> E["Decode with Mask Tokens"]
        E --> F["Reconstruct Masked Patches"]
        F --> G["MSE Loss"]
    end
```

Sources: [vit_pytorch/mae.py:8-104]()

## Architecture

The MAE implementation consists of two main components: an encoder (which is the Vision Transformer to be trained) and a lightweight decoder that reconstructs the masked patches.

```mermaid
graph TD
    subgraph "MAE Architecture"
        img["Input Image"] --> patches["Image Patches"]
        patches --> |"Random Masking"| visPatches["Visible Patches (25%)"]
        patches --> |"Random Masking"| maskedPatches["Masked Patches (75%)"]
        
        visPatches --> |"Patch Embedding"| visTokens["Visible Tokens"]
        visTokens --> |"Position Embedding"| posVisTokens["Positioned Visible Tokens"]
        
        posVisTokens --> encoder["Encoder (ViT)"]
        encoder --> encTokens["Encoded Tokens"]
        
        encTokens --> |"Projection"| decTokens["Decoder Tokens"]
        
        decTokens --> |"+ Position Embeddings"| posDecTokens["Positioned Decoder Tokens"]
        maskToken["Learnable Mask Token"] --> |"+ Position Embeddings"| posMaskTokens["Positioned Mask Tokens"]
        
        posDecTokens --> concat["Token Concatenation"]
        posMaskTokens --> concat
        
        concat --> decoder["Lightweight Decoder"]
        decoder --> decodedTokens["Decoded Tokens"]
        
        decodedTokens --> |"Extract Mask Positions"| maskedDecoded["Decoded Mask Tokens"]
        maskedDecoded --> |"Projection to Pixels"| predPatches["Predicted Patches"]
        
        predPatches --> loss["MSE Loss"]
        maskedPatches --> loss
    end
```

Sources: [vit_pytorch/mae.py:8-39]()

## Implementation Details

### Class Definition and Initialization

The `MAE` class is defined with the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `encoder` | Vision Transformer model to be trained | Required |
| `decoder_dim` | Dimension of decoder's latent space | Required |
| `masking_ratio` | Fraction of patches to mask | 0.75 |
| `decoder_depth` | Number of transformer layers in decoder | 1 |
| `decoder_heads` | Number of attention heads in decoder | 8 |
| `decoder_dim_head` | Dimension of each attention head | 64 |

The initialization:
1. Saves the encoder and extracts hyperparameters like number of patches and encoder dimension
2. Extracts patch embedding functions from the encoder
3. Creates a learnable mask token
4. Initializes the decoder transformer
5. Creates decoder positional embeddings
6. Sets up projection layers between different dimensions

Sources: [vit_pytorch/mae.py:8-39]()

### Forward Pass

The forward pass of the MAE model follows these steps:

```mermaid
sequenceDiagram
    participant Image
    participant PatchEmbedder
    participant RandomMasker
    participant Encoder
    participant Decoder
    participant Loss
    
    Image->>PatchEmbedder: Input image
    PatchEmbedder->>RandomMasker: Image patches
    RandomMasker->>Encoder: Unmasked patches (25%)
    RandomMasker-->>Loss: Masked patches (75%)
    Encoder->>Decoder: Encoded unmasked tokens
    Decoder->>Decoder: Add mask tokens at masked positions
    Decoder->>Loss: Reconstructed masked patches
    Loss->>Loss: Compare predictions with original masked patches
```

In detail:
1. Convert input images to patches
2. Apply patch embedding to get tokens
3. Add positional embeddings
4. Randomly select patches to mask (75% by default)
5. Process only unmasked tokens through the encoder
6. Project encoder outputs to decoder dimensions
7. Create mask tokens for masked positions and add positional embeddings
8. Combine unmasked tokens and mask tokens in their original sequence positions
9. Process through the decoder
10. Extract predictions for masked positions
11. Calculate MSE loss between predicted and actual pixels

Sources: [vit_pytorch/mae.py:41-104]()

## Code Components

### Masking Mechanism

The masking mechanism randomly selects patches to mask:

```python
num_masked = int(self.masking_ratio * num_patches)
rand_indices = torch.rand(batch, num_patches, device=device).argsort(dim=-1)
masked_indices, unmasked_indices = rand_indices[:, :num_masked], rand_indices[:, num_masked:]
```

This creates a random permutation of indices and then splits them into masked and unmasked sets based on the masking ratio.

Sources: [vit_pytorch/mae.py:58-61]()

### Encoder-Decoder Bridge

The encoder processes only unmasked tokens, and then the decoder reconstructs all tokens with special attention to the masked positions:

```python
# Process unmasked tokens through encoder
tokens = tokens[batch_range, unmasked_indices]
encoded_tokens = self.encoder.transformer(tokens)

# Project to decoder dimension
decoder_tokens = self.enc_to_dec(encoded_tokens)
```

Sources: [vit_pytorch/mae.py:65-78]()

### Reconstruction Process

The reconstruction process involves:
1. Creating mask tokens for masked positions
2. Combining unmasked encoded tokens with mask tokens
3. Processing through the decoder
4. Extracting predictions for masked positions

```python
# Create mask tokens with positional embeddings
mask_tokens = repeat(self.mask_token, 'd -> b n d', b=batch, n=num_masked)
mask_tokens = mask_tokens + self.decoder_pos_emb(masked_indices)

# Combine tokens at their correct positions
decoder_tokens = torch.zeros(batch, num_patches, self.decoder_dim, device=device)
decoder_tokens[batch_range, unmasked_indices] = unmasked_decoder_tokens
decoder_tokens[batch_range, masked_indices] = mask_tokens

# Decode and extract predictions
decoded_tokens = self.decoder(decoder_tokens)
mask_tokens = decoded_tokens[batch_range, masked_indices]
pred_pixel_values = self.to_pixels(mask_tokens)
```

Sources: [vit_pytorch/mae.py:86-99]()

## Usage Pattern

To use MAE for self-supervised pre-training:

```python
# 1. Create a Vision Transformer encoder
encoder = ViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048
)

# 2. Create the MAE model
mae = MAE(
    encoder = encoder,
    decoder_dim = 512,  # Smaller dimension for decoder
    masking_ratio = 0.75
)

# 3. Train the MAE model
optimizer = torch.optim.Adam(mae.parameters(), lr=1e-4)

for images in dataloader:
    optimizer.zero_grad()
    loss = mae(images)
    loss.backward()
    optimizer.step()

# 4. After training, the encoder can be used for downstream tasks
```

Sources: [vit_pytorch/mae.py:8-104]()

## Relationship to Other Components

MAE fits into the broader self-supervised learning ecosystem of the vit-pytorch library:

```mermaid
graph TD
    subgraph "Self-Supervised Learning Methods"
        MAE["MAE (Masked Autoencoder)"]
        DINO["DINO (Self-Distillation)"]
        EsViT["EsViT (Emerging Structures)"]
    end
    
    subgraph "Core Components"
        ViT["Vision Transformer"]
        SimpleViT["Simple Vision Transformer"]
    end
    
    MAE --> ViT["Uses as encoder"]
    MAE --> Transformer["Uses for decoder"]
    DINO --> ViT
    EsViT --> ViT
    
    subgraph "Training Pipeline"
        Pretraining["Self-Supervised Pretraining"]
        Finetuning["Supervised Finetuning"]
        Downstream["Downstream Tasks"]
    end
    
    MAE --> Pretraining
    Pretraining --> Finetuning
    Finetuning --> Downstream
```

Sources: [vit_pytorch/mae.py:6-7](), [vit_pytorch/mae.py:24-25]()

## Conclusion

The MAE implementation in vit-pytorch provides an efficient self-supervised learning approach for pre-training Vision Transformers. By masking a high percentage of image patches and training the model to reconstruct them, it forces the encoder to learn meaningful representations of the visual data. The asymmetric encoder-decoder design (with a heavier encoder and lighter decoder) makes the approach computationally efficient while still achieving strong performance on various downstream tasks.

---

# Page: DINO and EsViT

# DINO and EsViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/esvit.png](images/esvit.png)
- [vit_pytorch/cvt.py](vit_pytorch/cvt.py)
- [vit_pytorch/es_vit.py](vit_pytorch/es_vit.py)

</details>



## Purpose and Scope

This document covers the implementation of DINO (Self-Distillation with No Labels) and EsViT (Emerging Properties in Self-Supervised Vision Transformers) self-supervised learning methods in the vit-pytorch codebase. These methods enable training Vision Transformers without labeled data, through knowledge distillation between differently augmented views of the same image. For other self-supervised learning approaches like Masked Autoencoder (MAE), see [MAE (Masked Autoencoder)](#5.2.1).

## Overview of Self-Distillation Approaches

DINO and EsViT are self-supervised learning techniques that employ a teacher-student framework where both networks are derived from the same model. Unlike traditional knowledge distillation which requires a pre-trained teacher, these methods simultaneously train both networks using different views of the same images and a self-distillation mechanism.

```mermaid
flowchart LR
    subgraph "Self-Supervised Learning Framework"
        direction LR
        Image["Input Image"] --> Augment["Image Augmentation"]
        Augment --> GlobalView["Global Views"]
        Augment --> LocalView["Local Views"]
        
        GlobalView --> Teacher["Teacher Network"]
        LocalView --> Student["Student Network"]
        
        Teacher --> TeacherProj["Teacher Projections"]
        Student --> StudentProj["Student Projections"]
        
        TeacherProj --> Loss["Self-Distillation Loss"]
        StudentProj --> Loss
        
        Loss --> Update["Parameter Updates"]
        Update --> Student
        
        Teacher -..-> |"EMA Update"| Teacher
    end
```

Sources: [vit_pytorch/es_vit.py:223-368]()

## EsViT Architecture and Components

EsViT extends DINO by incorporating both global (view-level) and local (region-level) feature learning, capturing both holistic and fine-grained visual representations.

```mermaid
classDiagram
    class EsViTTrainer {
        -net: nn.Module
        -student_encoder: NetWrapper
        -teacher_encoder: NetWrapper
        -student_temp: float
        -teacher_temp: float
        -teacher_ema_updater: EMA
        -teacher_view_centers: Buffer
        -teacher_region_centers: Buffer
        +forward(): loss
        +update_moving_average()
        +reset_moving_average()
    }
    
    class NetWrapper {
        -net: nn.Module
        -layer: int
        -view_projector: MLP
        -region_projector: MLP
        +get_embedding()
        +forward()
    }
    
    class MLP {
        -net: nn.Sequential
        +forward()
    }
    
    class EMA {
        -beta: float
        +update_average()
    }
    
    EsViTTrainer -- NetWrapper : uses >
    NetWrapper -- MLP : contains >
    EsViTTrainer -- EMA : uses >
```

Sources: [vit_pytorch/es_vit.py:118-141](), [vit_pytorch/es_vit.py:146-220](), [vit_pytorch/es_vit.py:223-368]()

### Key Components

1. **NetWrapper**: Wraps the base Vision Transformer, intercepting outputs from a specified hidden layer to extract both global and local representations.

2. **MLP Projector/Predictor**: Transforms the extracted features into a space where the self-distillation loss is computed.

3. **EMA (Exponential Moving Average)**: Updates the teacher network parameters as a moving average of the student parameters.

4. **Centering Mechanism**: Maintains a moving average of the teacher's output distributions to prevent collapse.

Sources: [vit_pytorch/es_vit.py:97-110](), [vit_pytorch/es_vit.py:118-141](), [vit_pytorch/es_vit.py:146-220]()

## Training Process

The EsViT training process involves creating multiple views of each image and using them to train the student network while the teacher network provides targets through a momentum-updated copy.

```mermaid
sequenceDiagram
    participant I as "Input Images"
    participant A as "Augmentation Pipeline"
    participant LC as "Local Crop"
    participant GC as "Global Crop"
    participant S as "Student Network"
    participant T as "Teacher Network"
    participant L as "Loss Function"
    
    I->>A: Raw images
    A->>LC: Augmented images
    A->>GC: Augmented images
    
    LC->>S: Local views
    GC->>T: Global views
    
    S->>L: Student projections
    T->>L: Teacher projections (detached)
    
    L->>S: Gradient update
    S-->>T: EMA update (no gradients)
```

Sources: [vit_pytorch/es_vit.py:313-367]()

### Multi-Level Representations

EsViT processes both view-level (global) and region-level (local) representations:

1. **View-Level**: Represents the entire image through a global pooling of feature maps.
2. **Region-Level**: Preserves spatial information by processing each patch/region individually.

```mermaid
flowchart TD
    subgraph "Representation Learning Hierarchy"
        Image["Input Image"] --> Patches["Image Patches"]
        Patches --> RegionFeatures["Region Features"]
        RegionFeatures --> GlobalFeature["Global Feature (pooled)"]
        
        RegionFeatures --> RegionProj["Region Projector"]
        GlobalFeature --> ViewProj["View Projector"]
        
        RegionProj --> RegionLoss["Region-Level Loss"]
        ViewProj --> ViewLoss["View-Level Loss"]
        
        ViewLoss --> TotalLoss["Combined Loss"]
        RegionLoss --> TotalLoss
    end
```

Sources: [vit_pytorch/es_vit.py:207-219](), [vit_pytorch/es_vit.py:359-367]()

## Loss Functions

EsViT employs two complementary loss functions:

### View-Level Loss

The view-level loss performs standard self-distillation between the global representations of different views:

```
view_loss = (view_loss_fn_(teacher_view_proj_one, student_view_proj_two) + 
             view_loss_fn_(teacher_view_proj_two, student_view_proj_one)) / 2
```

Sources: [vit_pytorch/es_vit.py:48-59](), [vit_pytorch/es_vit.py:359-360]()

### Region-Level Loss

The region-level loss aligns local regions between views based on feature similarity:

```
region_loss = (region_loss_fn_(teacher_region_proj_one, student_region_proj_two, teacher_latent_one, student_latent_two) + 
               region_loss_fn_(teacher_region_proj_two, student_region_proj_one, teacher_latent_two, student_latent_one)) / 2
```

This loss function finds the most similar regions between teacher and student views and applies self-distillation on those matched regions.

Sources: [vit_pytorch/es_vit.py:61-80](), [vit_pytorch/es_vit.py:364-365]()

## Implementation Details

### EsViTTrainer Class

The main implementation is contained in the `EsViTTrainer` class, which orchestrates the training process.

Key parameters:

| Parameter | Description |
|-----------|-------------|
| `net` | Base Vision Transformer network |
| `image_size` | Size of input images |
| `hidden_layer` | Layer from which to extract features (default: -2) |
| `num_classes_K` | Dimensionality of projection space (default: 65336) |
| `student_temp` | Temperature for student network (default: 0.9) |
| `teacher_temp` | Temperature for teacher network (default: 0.04) |
| `local_upper_crop_scale` | Upper scale limit for local crops (default: 0.4) |
| `global_lower_crop_scale` | Lower scale limit for global crops (default: 0.5) |
| `moving_average_decay` | EMA decay rate for teacher update (default: 0.9) |
| `center_moving_average_decay` | EMA decay rate for centering (default: 0.9) |

Sources: [vit_pytorch/es_vit.py:224-292]()

### Image Augmentation

EsViT employs a comprehensive augmentation pipeline including:

1. Color jittering
2. Random grayscale conversion
3. Horizontal flipping
4. Gaussian blur
5. Normalization
6. Random cropping at different scales (local and global)

The different crop scales help the model learn invariances to scale and position.

Sources: [vit_pytorch/es_vit.py:246-268]()

### Teacher-Student Mechanism

The student network is updated via gradient descent, while the teacher is updated using an exponential moving average of the student parameters:

```python
def update_moving_average(self):
    assert self.teacher_encoder is not None, 'target encoder has not been created yet'
    update_moving_average(self.teacher_ema_updater, self.teacher_encoder, self.student_encoder)
    
    # Update centering buffers
    new_teacher_view_centers = self.teacher_centering_ema_updater.update_average(
        self.teacher_view_centers, self.last_teacher_view_centers)
    self.teacher_view_centers.copy_(new_teacher_view_centers)
    
    new_teacher_region_centers = self.teacher_centering_ema_updater.update_average(
        self.teacher_region_centers, self.last_teacher_region_centers)
    self.teacher_region_centers.copy_(new_teacher_region_centers)
```

Sources: [vit_pytorch/es_vit.py:303-311]()

## Technical Implementation Highlights

### Feature Extraction Process

```mermaid
flowchart TD
    subgraph "NetWrapper Feature Extraction"
        Input["Input Image"] --> Net["Base Network (ViT)"]
        Net --> HiddenLayer["Hidden Layer Output"]
        HiddenLayer --> GlobalPool["Global Pooling"]
        HiddenLayer --> RegionFeatures["Region Features"]
        
        GlobalPool --> ViewProjector["View Projector"]
        RegionFeatures --> Reshape["Reshape (b c h w -> b (h w) c)"]
        Reshape --> RegionProjector["Region Projector"]
        
        ViewProjector --> ViewProjections["View Projections"]
        RegionProjector --> RegionProjections["Region Projections"]
    end
```

Sources: [vit_pytorch/es_vit.py:146-220]()

### The Centering Mechanism

To prevent representation collapse (where all inputs map to the same output), EsViT employs a centering mechanism. This involves maintaining running averages of the teacher's output distributions and subtracting them before applying the softmax normalization:

```python
teacher_probs = ((teacher_logits - centers) / teacher_temp).softmax(dim = -1)
```

Sources: [vit_pytorch/es_vit.py:58](), [vit_pytorch/es_vit.py:73]()

## Usage Example

To use EsViT for self-supervised training of a Vision Transformer:

1. Initialize a base Vision Transformer model
2. Wrap it with the EsViTTrainer
3. Train using unlabeled images
4. Extract the trained encoder for downstream tasks

```python
# Initialize base ViT
vit = ViT(
    image_size = 256,
    patch_size = 16,
    num_classes = 1000,
    dim = 384,
    depth = 12,
    heads = 6,
    mlp_dim = 1536
)

# Create EsViT trainer
trainer = EsViTTrainer(
    vit,
    image_size = 256,
    hidden_layer = -2,
    projection_hidden_size = 256,
    num_classes_K = 65536,
    projection_layers = 4,
    student_temp = 0.9,
    teacher_temp = 0.04
)

# Training loop (pseudocode)
for epoch in range(epochs):
    for images in dataloader:
        loss = trainer(images)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        trainer.update_moving_average()  # Update teacher
        
# Extract trained encoder for downstream tasks
encoder = trainer.student_encoder
```

## Conclusion

DINO and EsViT provide powerful self-supervised learning approaches for Vision Transformers. The EsViT implementation in vit-pytorch extends DINO by incorporating region-level learning to capture both global and local visual features. This multi-level approach helps the model learn rich representations that can transfer well to downstream tasks like classification, detection, and segmentation.

---

# Page: Variable Resolution Training

# Variable Resolution Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test.yml](.github/workflows/python-test.yml)
- [images/navit.png](images/navit.png)
- [tests/test.py](tests/test.py)
- [vit_pytorch/na_vit.py](vit_pytorch/na_vit.py)
- [vit_pytorch/na_vit_nested_tensor.py](vit_pytorch/na_vit_nested_tensor.py)
- [vit_pytorch/na_vit_nested_tensor_3d.py](vit_pytorch/na_vit_nested_tensor_3d.py)

</details>



## Purpose and Scope

This document describes the implementation and usage of variable resolution training capabilities in the vit-pytorch library. Variable resolution training allows Vision Transformers to process images of different sizes without requiring them to be resized to a fixed resolution, preserving original image details and increasing model flexibility. This page focuses on the NaViT (Nested Attention Vision Transformer) implementation, which is specifically designed to handle variable-sized inputs efficiently.

For information about self-supervised learning approaches, see [Self-Supervised Learning](#5.2).

## Overview of Variable Resolution Training

Traditional Vision Transformer implementations require all images to have the same dimensions, usually achieved through resizing or padding. This presents several challenges:

1. Loss of detail when downsampling high-resolution images
2. Introduction of redundant information when upsampling low-resolution images
3. Wasted computation on padded regions
4. Inconsistent spatial relationships due to resizing

NaViT addresses these issues by allowing processing of differently sized images within the same batch, using techniques like token dropout and attention masking to handle varying sequence lengths efficiently.

```mermaid
flowchart TD
    subgraph "Variable Resolution Training"
        direction LR
        Input["Input images with\ndifferent resolutions"] --> Patching["Patch Extraction\n(same patch size,\ndifferent #patches)"]
        Patching --> TokenDropout["Token Dropout\n(optional)"]
        TokenDropout --> PosEmbed["Positional\nEmbedding"]
        PosEmbed --> Transformer["Transformer\nProcessing"]
        Transformer --> AttnPool["Attention\nPooling"]
        AttnPool --> Output["Classification\nOutput"]
    end
```

Sources: [vit_pytorch/na_vit.py:189-396](), [vit_pytorch/na_vit_nested_tensor.py:134-301]()

## NaViT Architecture

NaViT extends the standard Vision Transformer to efficiently handle variable-sized inputs through several key architectural modifications:

```mermaid
graph TD
    subgraph "NaViT Architecture Components"
        direction LR
        Images["Variable-sized\nImages"] --> Patches["Patch\nExtraction"]
        Patches --> PatchEmbed["Patch\nEmbedding"]
        PatchEmbed --> FactPos["Factorized\nPositional Embedding"]
        FactPos --> Drop["Embedding\nDropout"]
        Drop --> Trans["Transformer\nEncoder"]
        Trans --> AttPool["Attention\nPooling"]
        AttPool --> MLP["MLP\nHead"]
        MLP --> Classes["Class\nPredictions"]
        
        subgraph "Implementation Components"
            direction TB
            TokDrop["Token Dropout"] -.-> Patches
            NestTensor["Nested Tensor\nSupport"] -.-> Trans
            AttMask["Attention\nMasking"] -.-> Trans
        end
    end
```

### Key Components

1. **Patch Embedding**: Transforms image patches into token embeddings with consistent dimensionality regardless of image size
2. **Factorized Positional Embedding**: Separates height and width dimensions for more efficient encoding of position
3. **Token Dropout**: Randomly drops tokens during training to improve efficiency and prevent overfitting
4. **Attention Masking**: Ensures attention is only computed between valid tokens
5. **Nested Tensor Support**: Provides efficient processing for varying sequence lengths

Sources: [vit_pytorch/na_vit.py:189-247](), [vit_pytorch/na_vit_nested_tensor.py:134-202]()

## Implementation Variants

The library provides three implementations of NaViT for different use cases:

| Implementation | File | Purpose | Key Features |
|----------------|------|---------|-------------|
| Standard NaViT | `na_vit.py` | General variable resolution processing | Manual padding and attention masking |
| Nested Tensor NaViT | `na_vit_nested_tensor.py` | Optimized variable resolution for PyTorch 2.5+ | Uses PyTorch's nested tensor functionality |
| 3D NaViT | `na_vit_nested_tensor_3d.py` | Processing volumetric data | Handles 3D data like videos or CT scans |

Sources: [vit_pytorch/na_vit.py](), [vit_pytorch/na_vit_nested_tensor.py](), [vit_pytorch/na_vit_nested_tensor_3d.py]()

## Token Dropout Mechanism

Token dropout is a key technique in NaViT that randomly drops a percentage of tokens during training, which:
1. Improves computational efficiency
2. Serves as a form of regularization
3. Encourages the model to learn from incomplete information

```mermaid
flowchart TD
    subgraph "Token Dropout Process"
        direction TB
        Tokens["Image Tokens\n(h×w patches)"] --> HasDropout{"Using\nToken Dropout?"}
        HasDropout -->|"Yes"| CalcKeep["Calculate # tokens\nto keep"]
        HasDropout -->|"No"| Skip["Keep all tokens"]
        CalcKeep --> Random["Generate random\nscores for tokens"]
        Random --> TopK["Keep top-k tokens\nbased on random scores"]
        TopK --> Reduced["Reduced token set"]
        Skip --> Continue["Continue with\nall tokens"]
        Reduced --> Process["Process with\nTransformer"]
        Continue --> Process
    end
```

The token dropout can be configured in multiple ways:
- Fixed percentage: `token_dropout_prob = 0.1`
- Dynamic function based on image dimensions: `token_dropout_prob = lambda h, w: 0.2 if h > 256 else 0.1`

Sources: [vit_pytorch/na_vit.py:197-206](), [vit_pytorch/na_vit.py:305-311](), [vit_pytorch/na_vit_nested_tensor.py:237-253]()

## Processing Flow for Variable Resolution

The complete processing flow for variable resolution images shows how multiple images of different sizes are handled within a single batch:

```mermaid
sequenceDiagram
    participant User
    participant NaViT as "NaViT"
    participant Transformer as "Transformer"
    participant AttentionPool as "Attention Pooling"
    
    User->>NaViT: Forward pass with images of different resolutions
    Note over NaViT: List[Tensor] with varying shapes
    
    NaViT->>NaViT: Optional grouping of images
    NaViT->>NaViT: Extract patches from each image
    NaViT->>NaViT: Create positional indices for each patch
    
    alt Token Dropout Enabled
        NaViT->>NaViT: Calculate keep probability
        NaViT->>NaViT: Randomly select tokens to keep
    end
    
    NaViT->>NaViT: Apply patch embedding
    NaViT->>NaViT: Add factorized positional embeddings
    
    alt Using Nested Tensor
        NaViT->>NaViT: Create nested tensor from token sequences
    else Using Padding
        NaViT->>NaViT: Pad sequences and create attention mask
    end
    
    NaViT->>Transformer: Process tokens through transformer
    Transformer->>NaViT: Return processed tokens
    
    NaViT->>AttentionPool: Pool tokens with learnable queries
    AttentionPool->>NaViT: Return pooled representations
    
    NaViT->>User: Return classification logits
```

Sources: [vit_pytorch/na_vit.py:248-396](), [vit_pytorch/na_vit_nested_tensor.py:208-301]()

## Code Structure and Relationships

```mermaid
classDiagram
    class NaViT {
        +image_size
        +patch_size
        +num_classes
        +dim
        +token_dropout_prob
        +forward(images)
        -to_patch_embedding()
        -pos_embed_height
        -pos_embed_width
    }
    
    class Transformer {
        +dim
        +depth
        +heads
        +forward(x, mask)
        -layers[]
    }
    
    class Attention {
        +dim
        +heads
        +dim_head
        +forward(x, context, mask)
        -to_q/k/v()
        -q/k_norm()
    }
    
    class FeedForward {
        +dim
        +hidden_dim
        +dropout
    }
    
    NaViT --> Transformer: uses
    Transformer --> Attention: contains
    Transformer --> FeedForward: contains
    NaViT --> Attention: for pooling
```

Sources: [vit_pytorch/na_vit.py:100-186](), [vit_pytorch/na_vit_nested_tensor.py:33-132]()

## Usage Examples

### Basic Usage with Variable Sized Images

```python
from vit_pytorch import NaViT
import torch

# Initialize model
model = NaViT(
    image_size = 256,          # Base image size
    patch_size = 32,           # Patch size
    num_classes = 1000,        # Number of output classes
    dim = 1024,                # Transformer dimension
    depth = 6,                 # Transformer depth
    heads = 16,                # Number of attention heads
    mlp_dim = 2048,            # MLP hidden dimension
    token_dropout_prob = 0.1   # Random token dropout rate
)

# Create a batch of variable-sized images
images = [
    torch.randn(3, 256, 256),  # Original size
    torch.randn(3, 128, 128),  # Half size
    torch.randn(3, 128, 256),  # Mixed dimensions
    torch.randn(3, 256, 128),  # Mixed dimensions
    torch.randn(3, 64, 256)    # Custom size
]

# Forward pass with variable resolution
output = model(images)  # Shape: (5, 1000)
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:306-330]()

### With Nested Tensor Support (PyTorch 2.5+)

```python
from vit_pytorch import NaViT  # Imports the appropriate NaViT implementation based on PyTorch version
import torch

# Create a model for 3D data (e.g., videos)
model = NaViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048,
    token_dropout_prob = 0.1
)

# Process with nested tensor support
output = model(images)  # Automatically uses nested tensors if supported
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:154-161]()

## Considerations and Limitations

1. **Computational Efficiency**: While variable resolution training avoids resizing/padding, it may introduce overhead in handling variable sequence lengths.

2. **Memory Requirements**: Processing very high-resolution images may require significant memory resources.

3. **PyTorch Version Dependency**: The nested tensor implementation requires PyTorch 2.5+ for optimal performance.

4. **Token Dropout**: While beneficial for training, should typically be disabled during inference.

5. **Resolution Constraints**: Image dimensions must be divisible by the patch size (`divisible_by(image_height, patch_size)`).

Sources: [vit_pytorch/na_vit.py:209](), [vit_pytorch/na_vit_nested_tensor.py:168](), [vit_pytorch/na_vit_nested_tensor.py:154-161]()

## Advanced Usage: 3D Data with Variable Resolution

The library also supports processing 3D volumetric data (videos, medical scans) with variable resolution through the `na_vit_nested_tensor_3d.py` implementation:

```mermaid
flowchart LR
    subgraph "3D NaViT Processing"
        direction TB
        Videos["Variable-sized\n3D Volumes"] --> Extract["Extract 3D patches\n(frame × height × width)"]
        Extract --> Embed["Patch Embedding"]
        Embed --> Position["3D Positional\nEmbedding\n(f + h + w)"]
        Position --> Register["Add register\ntokens"]
        Register --> Process["Process with\nTransformer"]
        Process --> Pool["Attention\nPooling"]
        Pool --> Output["Classification"]
    end
```

Key differences for 3D data:
- Additional frame dimension with separate positional embedding
- Frame patch size parameter for temporal downsampling
- Register tokens for global information aggregation
- 3D factorized positional embeddings (frame + height + width)

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:135-323]()