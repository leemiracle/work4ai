<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page PiT and TwinsSVT · fetched 2026-11-19 -->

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

