<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page CvT · fetched 2026-11-19 -->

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

