<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page NesT · fetched 2026-11-19 -->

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

