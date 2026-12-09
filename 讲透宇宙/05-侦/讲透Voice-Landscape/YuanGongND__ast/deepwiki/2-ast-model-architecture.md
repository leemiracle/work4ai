<!-- source: DeepWiki mcp.deepwiki.com · repo YuanGongND/ast · page 2 AST Model Architecture · fetched 2026-12-09 -->

# AST Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/demo.py](src/demo.py)
- [src/models/__pycache__/ast_models.cpython-37.pyc](src/models/__pycache__/ast_models.cpython-37.pyc)
- [src/models/ast_models.py](src/models/ast_models.py)

</details>



## Purpose

This document provides a detailed explanation of the Audio Spectrogram Transformer (AST) model architecture. It covers the internal structure of the model, including the patch embedding mechanism, transformer components, and the forward pass. For information about the data processing pipeline that feeds into this model, see [Data Processing Pipeline](#3), and for details on training and evaluation, see [Training and Evaluation](#4).

## Overview

The Audio Spectrogram Transformer (AST) is a convolution-free, purely attention-based model for audio classification. It adapts the Vision Transformer (ViT) architecture to process audio spectrograms, treating them as image-like inputs. AST divides spectrograms into patches, processes them through a transformer encoder, and makes predictions using a classification head.

Sources: [src/models/ast_models.py:35-46](), [README.md:29-35]()

## Model Architecture Diagram

```mermaid
flowchart TD
    subgraph "AST Model Architecture"
        Input["Input Spectrogram
        (batch_size × time_frames × frequency_bins)"] --> Reshape["Reshape & Transpose
        (batch_size × 1 × frequency_bins × time_frames)"]
        
        Reshape --> PatchEmbed["PatchEmbed
        Patch size: 16×16
        Stride: fstride×tstride"]
        
        PatchEmbed --> Flatten["Flatten Patches"]
        
        Flatten --> TokensCat["Add CLS & Distillation Tokens"]
        
        TokensCat --> AddPosEmbed["Add Positional Embeddings"]
        
        AddPosEmbed --> Transformer["Transformer Encoder
        (Multiple Self-Attention Blocks)"]
        
        Transformer --> LayerNorm["Layer Normalization"]
        
        LayerNorm --> AverageCLSandDist["Average CLS & 
        Distillation Tokens"]
        
        AverageCLSandDist --> MLPHead["MLP Head
        (LayerNorm + Linear Layer)"]
        
        MLPHead --> Output["Output Predictions
        (batch_size × num_classes)"]
    end
```

Sources: [src/models/ast_models.py:35-187](), [README.md:85-94]()

## Key Components

### PatchEmbed Class

The `PatchEmbed` class is a customized implementation that divides the input spectrogram into patches and projects them into an embedding space:

```mermaid
classDiagram
    class PatchEmbed {
        +img_size: tuple
        +patch_size: tuple
        +num_patches: int
        +proj: nn.Conv2d
        +__init__(img_size, patch_size, in_chans, embed_dim)
        +forward(x)
    }
```

Key features:
- Overrides the timm package's implementation to handle audio spectrograms
- Uses a convolutional layer (`nn.Conv2d`) to divide input into patches and project them
- Configurable patch size and stride to control overlap

Sources: [src/models/ast_models.py:18-33]()

### ASTModel Class

The `ASTModel` is the main class that implements the AST architecture:

```mermaid
classDiagram
    class ASTModel {
        +v: Vision Transformer Model
        +original_embedding_dim: int
        +mlp_head: nn.Sequential
        +__init__(label_dim, fstride, tstride, input_fdim, input_tdim, imagenet_pretrain, audioset_pretrain, model_size)
        +get_shape(fstride, tstride, input_fdim, input_tdim)
        +forward(x)
    }
```

Key parameters:
- `label_dim`: Number of output classes (527 for AudioSet, 50 for ESC-50, 35 for Speech Commands)
- `fstride`, `tstride`: Stride sizes for patch splitting (10 means 6 pixel overlap for 16×16 patches)
- `input_fdim`, `input_tdim`: Dimensions of input spectrogram (frequency bins and time frames)
- `imagenet_pretrain`: Whether to use ImageNet pretrained weights
- `audioset_pretrain`: Whether to use AudioSet pretrained weights
- `model_size`: Model variant ('tiny224', 'small224', 'base224', 'base384')

Sources: [src/models/ast_models.py:35-133](), [README.md:86-94]()

## Initialization Process

The AST model can be initialized in three ways:

```mermaid
flowchart TD
    Start["Model Initialization"] --> PretrainCheck{"Pretraining Type?"}
    
    PretrainCheck -->|"ImageNet Only"| ImageNetPath["Load ImageNet Weights
    From timm Models"]
    PretrainCheck -->|"ImageNet + AudioSet"| AudioSetPath["Load Full AudioSet 
    Pretrained Weights"]
    PretrainCheck -->|"None"| RandomPath["Random Initialization"]
    
    ImageNetPath --> ModifyModel["Modify for Audio:
    - Create new patch embedding
    - Adapt positional embeddings"]
    AudioSetPath --> ModifyModel
    RandomPath --> ModifyModel
    
    ModifyModel --> ReadyModel["AST Model Ready"]
```

The initialization involves:
1. Loading base model (ViT) from timm library with specified size
2. Modifying patch embedding layer for audio input
3. Adapting positional embeddings to match audio spectrogram dimensions
4. Setting up classification head

Sources: [src/models/ast_models.py:47-154]()

## Patch Embedding Process

```mermaid
flowchart LR
    subgraph "Patch Embedding Process"
        Input["Spectrogram Input
        (B × T × F)"] --> Reshape["Reshape to
        (B × 1 × F × T)"]
        
        Reshape --> Conv2D["Convolutional Projection
        kernel_size=(16,16)
        stride=(fstride,tstride)"]
        
        Conv2D --> PatchesOut["Embedded Patches
        (B × embed_dim × f_dim × t_dim)"]
        
        PatchesOut --> Flatten["Flatten to
        (B × embed_dim × num_patches)"]
        
        Flatten --> Transpose["Transpose to
        (B × num_patches × embed_dim)"]
    end
```

Where:
- B = batch size
- T = time frames
- F = frequency bins
- f_dim, t_dim = output dimensions after patch embedding

Sources: [src/models/ast_models.py:76-88](), [src/models/ast_models.py:164-176]()

## Positional Embedding Adaptation

When using pretrained models, positional embeddings must be adapted to the new audio spectrogram dimensions:

```mermaid
flowchart TD
    Start["Original Positional Embeddings
    From ImageNet/AudioSet Pretraining"] --> Reshape["Reshape to 2D Form
    (1 × embed_dim × orig_size × orig_size)"]
    
    Reshape --> SizeCheck{"Target Size vs Original Size"}
    
    SizeCheck -->|"Target < Original"| Cut["Cut Middle Portion"]
    SizeCheck -->|"Target > Original"| Interpolate["Bilinear Interpolation"]
    
    Cut --> Combine["Combine with CLS and 
    Distillation Token Embeddings"]
    Interpolate --> Combine
    
    Combine --> FinalPosEmbed["Final Positional Embeddings"]
```

This process ensures that regardless of input dimensions, the positional embeddings align properly with the patched spectrogram.

Sources: [src/models/ast_models.py:90-113](), [src/models/ast_models.py:141-154]()

## Forward Pass

The forward pass processes an input spectrogram through the entire model:

```mermaid
sequenceDiagram
    participant Input as "Input Spectrogram (B×T×F)"
    participant Reshape as "Reshape & Transpose"
    participant PatchEmbed as "Patch Embedding"
    participant Tokens as "Token Processing"
    participant Transformer as "Transformer Encoder"
    participant ClassHead as "Classification Head"
    participant Output as "Output Predictions"
    
    Input->>Reshape: Unsqueeze & Transpose
    Reshape->>PatchEmbed: Project to patches
    PatchEmbed->>Tokens: Add CLS & distillation tokens
    Tokens->>Tokens: Add positional embeddings
    Tokens->>Transformer: Process through transformer blocks
    Transformer->>ClassHead: Apply layer normalization
    ClassHead->>ClassHead: Average CLS & distillation tokens
    ClassHead->>Output: Apply MLP head
```

Key steps:
1. Input spectrogram is reshaped to (batch_size, 1, frequency_bins, time_frames)
2. Patch embedding converts it to (batch_size, num_patches, embed_dim)
3. Classification and distillation tokens are concatenated
4. Positional embeddings are added
5. Transformer encoder processes the sequence
6. Layer normalization is applied
7. Classification and distillation tokens are averaged
8. MLP head produces final predictions

Sources: [src/models/ast_models.py:164-187]()

## Model Size Variants

AST comes in multiple size variants, each with different parameter counts and computational requirements:

| Model Size | Description | Base Model | Parameter Count |
|------------|-------------|------------|-----------------|
| tiny224    | Smallest variant | ViT-DeiT-Tiny | ~6 million |
| small224   | Medium-sized variant | ViT-DeiT-Small | ~22 million |
| base224    | Full-sized variant (224px) | ViT-DeiT-Base | ~86 million |
| base384    | Full-sized variant (384px) | ViT-DeiT-Base | ~86 million |

The number in the model name refers to the input resolution used during pretraining on ImageNet.

Sources: [src/models/ast_models.py:59-69](), [README.md:94]()

## Pretraining Options

AST leverages transfer learning through two pretraining approaches:

1. **ImageNet Pretraining**:
   - Initializes with weights from a ViT model pretrained on ImageNet
   - Adapts the first convolutional layer to handle single-channel audio spectrograms
   - Modifies positional embeddings to match audio dimensions

2. **AudioSet Pretraining**:
   - Uses weights from a model pretrained on both ImageNet and AudioSet
   - Available only for the base384 model with fstride=tstride=10
   - Provides better starting point for audio classification tasks

Sources: [src/models/ast_models.py:58-154](), [README.md:187-193]()

## Usage Example

The following is a simple example of how to instantiate and use the AST model:

```python
# Create an AST model
ast_model = ASTModel(
    label_dim=527,          # Number of output classes
    fstride=10,             # Frequency stride
    tstride=10,             # Time stride
    input_fdim=128,         # Input frequency dimension
    input_tdim=1024,        # Input time dimension
    imagenet_pretrain=True, # Use ImageNet pretrained weights
    audioset_pretrain=False,# Don't use AudioSet pretrained weights
    model_size='base384'    # Model size variant
)

# Process a batch of spectrograms
# Shape: [batch_size, time_frames, frequency_bins]
input_spec = torch.rand([10, 1024, 128])
output = ast_model(input_spec)
# Output shape: [10, 527] (10 samples, 527 classes)
```

Sources: [src/models/ast_models.py:189-204](), [README.md:99-121]()

## Technical Constraints

- AST requires timm version 0.4.5 for compatibility
- Input spectrograms should be normalized with dataset mean and std
- For pretrained models, 16kHz audio is recommended
- When using AudioSet pretraining, only base384 model with fstride=tstride=10 is supported

Sources: [src/models/ast_models.py:50](), [README.md:96-97](), [README.md:191-193]()

---

