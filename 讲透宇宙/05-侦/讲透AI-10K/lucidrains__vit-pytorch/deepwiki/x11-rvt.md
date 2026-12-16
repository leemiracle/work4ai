<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page RvT · fetched 2026-11-19 -->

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

