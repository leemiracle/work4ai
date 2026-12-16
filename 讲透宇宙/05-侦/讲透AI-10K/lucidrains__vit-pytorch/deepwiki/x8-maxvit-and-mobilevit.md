<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page MaxViT and MobileViT · fetched 2026-11-19 -->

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

