<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page T2T-ViT · fetched 2026-11-19 -->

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

