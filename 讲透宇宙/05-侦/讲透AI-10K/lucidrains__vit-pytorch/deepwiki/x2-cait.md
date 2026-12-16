<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page CaiT · fetched 2026-11-19 -->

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

