<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · page 2 Core Architecture · fetched 2026-11-19 -->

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

