<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page LeViT · fetched 2026-11-19 -->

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

