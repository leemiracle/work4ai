<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page CrossViT · fetched 2026-11-19 -->

# CrossViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/cross_vit.py](vit_pytorch/cross_vit.py)

</details>



CrossViT is a multi-scale vision transformer architecture that processes images at two different patch resolutions simultaneously, enabling it to capture both fine-grained and global features efficiently. This implementation is part of the vit-pytorch library, providing a feature-rich, flexible implementation of the CrossViT architecture as described in the paper "CrossViT: Cross-Attention Multi-Scale Vision Transformer for Image Classification".

## Purpose and Scope

This document covers the implementation details of the CrossViT architecture in the vit-pytorch library. It explains:
- The dual-branch architecture for multi-scale feature processing
- Cross-attention mechanism between different resolution branches
- The overall data flow and component interactions

For more general information about Vision Transformers, see [Base ViT](#2.1).
For other multi-scale transformer variants, see [Multi-Scale Transformers](#3.1).

## Architecture Overview

CrossViT employs a dual-branch architecture that processes the same input image at different patch resolutions. This multi-scale approach allows the model to capture both fine-grained details (with smaller patches) and global context (with larger patches).

```mermaid
flowchart TD
    subgraph "CrossViT Architecture"
        Input["Input Image"] --> SmallPatch["Small Patch Embedder\n(Fine-grained features)"]
        Input --> LargePatch["Large Patch Embedder\n(Global features)"]
        
        SmallPatch --> SmallTokens["Small Tokens"]
        LargePatch --> LargeTokens["Large Tokens"]
        
        SmallTokens --> MultiScaleEnc["MultiScaleEncoder"]
        LargeTokens --> MultiScaleEnc
        
        MultiScaleEnc --> SmallOut["Small Branch Output"]
        MultiScaleEnc --> LargeOut["Large Branch Output"]
        
        SmallOut --> SmallCLS["Small CLS Token"]
        LargeOut --> LargeCLS["Large CLS Token"]
        
        SmallCLS --> SmallHead["Small MLP Head"]
        LargeCLS --> LargeHead["Large MLP Head"]
        
        SmallHead --> Out["Output Logits"]
        LargeHead --> Out
    end
```

Sources: [vit_pytorch/cross_vit.py:204-270]()

## Key Components

### 1. Image Embedders

CrossViT utilizes two separate image embedders for processing images at different patch sizes.

```mermaid
classDiagram
    class ImageEmbedder {
        +dim: int
        +image_size: int
        +patch_size: int
        +to_patch_embedding: Sequential
        +pos_embedding: Parameter
        +cls_token: Parameter
        +dropout: Dropout
        +forward(img): tensor
    }
    
    class CrossViT {
        +sm_image_embedder: ImageEmbedder
        +lg_image_embedder: ImageEmbedder
    }
    
    CrossViT --> ImageEmbedder : small patches
    CrossViT --> ImageEmbedder : large patches
```

The embedders:
- Divide the input image into patches (small and large)
- Project patch tokens to their respective embedding dimensions
- Add learnable class tokens and positional embeddings

Sources: [vit_pytorch/cross_vit.py:166-200](), [vit_pytorch/cross_vit.py:231-232]()

### 2. Multi-Scale Encoder

The heart of CrossViT is the multi-scale encoder, which processes tokens from both branches and enables cross-branch information exchange.

```mermaid
flowchart TD
    subgraph "MultiScaleEncoder"
        SmTokens["Small Branch Tokens"] --> SmEnc["Small Transformer Encoder"]
        LgTokens["Large Branch Tokens"] --> LgEnc["Large Transformer Encoder"]
        
        SmEnc --> SmEncOut["Small Encoded Tokens"]
        LgEnc --> LgEncOut["Large Encoded Tokens"]
        
        SmEncOut --> CrossAttn["CrossTransformer\n(Cross-Attention)"]
        LgEncOut --> CrossAttn
        
        CrossAttn --> SmOut["Updated Small Tokens"]
        CrossAttn --> LgOut["Updated Large Tokens"]
        
        SmOut --"Next Layer"--> SmEnc
        LgOut --"Next Layer"--> LgEnc
    end
```

Sources: [vit_pytorch/cross_vit.py:134-162]()

### 3. Cross-Transformer

The cross-transformer facilitates information exchange between the small and large branch token representations.

```mermaid
flowchart LR
    subgraph "CrossTransformer"
        SmCLS["Small CLS Token"] --> SmAttendLg["Small Attends to Large"]
        LgPatches["Large Patch Tokens"] --> SmAttendLg
        
        LgCLS["Large CLS Token"] --> LgAttendSm["Large Attends to Small"]
        SmPatches["Small Patch Tokens"] --> LgAttendSm
        
        SmAttendLg --> SmCLSOut["Updated Small CLS"]
        LgAttendSm --> LgCLSOut["Updated Large CLS"]
    end
```

The cross-transformer:
- Extracts CLS tokens and patch tokens from both branches
- Allows CLS tokens from each branch to attend to patch tokens from the other branch
- Combines updated CLS tokens with original patch tokens

Sources: [vit_pytorch/cross_vit.py:111-130]()

## Implementation Details

### CrossViT Class

The main `CrossViT` class orchestrates the entire architecture:

```mermaid
classDiagram
    class CrossViT {
        +sm_image_embedder: ImageEmbedder
        +lg_image_embedder: ImageEmbedder
        +multi_scale_encoder: MultiScaleEncoder
        +sm_mlp_head: Sequential
        +lg_mlp_head: Sequential
        +forward(img): tensor
    }
    
    class MultiScaleEncoder {
        +layers: ModuleList
        +forward(sm_tokens, lg_tokens): tuple
    }
    
    class ImageEmbedder {
        +to_patch_embedding: Sequential
        +pos_embedding: Parameter
        +cls_token: Parameter
        +forward(img): tensor
    }
    
    CrossViT --> ImageEmbedder : sm_image_embedder
    CrossViT --> ImageEmbedder : lg_image_embedder
    CrossViT --> MultiScaleEncoder : multi_scale_encoder
```

Key parameters of the CrossViT class:
- `image_size`: Size of input images
- `num_classes`: Number of output classes
- `sm_dim`/`lg_dim`: Embedding dimensions for small/large branches
- `sm_patch_size`/`lg_patch_size`: Patch sizes for each branch
- Various encoder parameters for each branch

Sources: [vit_pytorch/cross_vit.py:204-258]()

### Forward Pass

The forward pass flows as follows:

1. Images are embedded into tokens through both small and large embedders
2. Tokens are processed through the multi-scale encoder, which includes:
   - Self-attention within each branch
   - Cross-attention between branches
3. CLS tokens are extracted from both branches
4. MLP heads convert CLS tokens to logits
5. The logits from both branches are summed for final prediction

```mermaid
sequenceDiagram
    participant I as Input Image
    participant SE as Small Embedder
    participant LE as Large Embedder
    participant MSE as Multi-Scale Encoder
    participant SH as Small MLP Head
    participant LH as Large MLP Head
    participant O as Output
    
    I->>SE: embed
    I->>LE: embed
    SE->>MSE: small tokens
    LE->>MSE: large tokens
    MSE->>MSE: self-attention + cross-attention
    MSE->>SH: small CLS token
    MSE->>LH: large CLS token
    SH->>O: small logits
    LH->>O: large logits
    O->>O: sum logits
```

Sources: [vit_pytorch/cross_vit.py:259-270]()

### Attention Mechanism

The attention module supports both self-attention and cross-attention:

```mermaid
flowchart LR
    subgraph "Attention"
        X["Input Tokens"] --> Norm["LayerNorm"]
        Norm --> Q["Query Projection"]
        
        Context["Context Tokens\n(self or cross)"] --> KV["Key-Value Projection"]
        
        Q --> QH["Query Heads"]
        KV --> KH["Key Heads"]
        KV --> VH["Value Heads"]
        
        QH --> Dots["Attention Scores"]
        KH --> Dots
        
        Dots --> Softmax["Softmax"]
        Softmax --> AttnDrop["Attention Dropout"]
        
        AttnDrop --> WeightedSum["Weighted Sum"]
        VH --> WeightedSum
        
        WeightedSum --> Concat["Concat Heads"]
        Concat --> Out["Output Projection"]
        Out --> OutDrop["Output Dropout"]
    end
```

Sources: [vit_pytorch/cross_vit.py:34-71]()

## Component Integration

The following diagram shows how all components work together:

```mermaid
flowchart TD
    Input["Input Image"] --> SmEmb["sm_image_embedder\nSmall Patch Embedding"]
    Input --> LgEmb["lg_image_embedder\nLarge Patch Embedding"]
    
    SmEmb --> SmTokens["Small Tokens\n(CLS + Patches)"]
    LgEmb --> LgTokens["Large Tokens\n(CLS + Patches)"]
    
    subgraph "multi_scale_encoder"
        SmTokens --> SmTransformer["Small Transformer\n(Self-Attention)"]
        LgTokens --> LgTransformer["Large Transformer\n(Self-Attention)"]
        
        SmTransformer --> SmEncoded["Encoded Small Tokens"]
        LgTransformer --> LgEncoded["Encoded Large Tokens"]
        
        SmEncoded --> CrossTr["CrossTransformer"]
        LgEncoded --> CrossTr
        
        CrossTr --> SmCrossed["Cross-Attended Small Tokens"]
        CrossTr --> LgCrossed["Cross-Attended Large Tokens"]
        
        SmCrossed --"Next Layer"--> SmTransformer
        LgCrossed --"Next Layer"--> LgTransformer
        
        SmCrossed -- "Final Output" --> SmOut["Small Output Tokens"]
        LgCrossed -- "Final Output" --> LgOut["Large Output Tokens"]
    end
    
    SmOut --> SmCLS["Small CLS Token Extract"]
    LgOut --> LgCLS["Large CLS Token Extract"]
    
    SmCLS --> SmHead["sm_mlp_head"]
    LgCLS --> LgHead["lg_mlp_head"]
    
    SmHead --> SmLogits["Small Logits"]
    LgHead --> LgLogits["Large Logits"]
    
    SmLogits --> Sum["+"]
    LgLogits --> Sum
    
    Sum --> Output["Final Prediction"]
```

Sources: [vit_pytorch/cross_vit.py:204-270]()

## Usage

Here's how to instantiate and use a CrossViT model:

```python
from vit_pytorch import CrossViT

model = CrossViT(
    image_size = 224,
    num_classes = 1000,
    sm_dim = 192,                  # Small patch embedding dimension
    lg_dim = 384,                  # Large patch embedding dimension
    sm_patch_size = 16,            # Small patch size
    lg_patch_size = 32,            # Large patch size
    sm_enc_depth = 2,              # Small encoder depth
    lg_enc_depth = 3,              # Large encoder depth
    sm_enc_heads = 8,              # Small encoder heads
    lg_enc_heads = 8,              # Large encoder heads
    sm_enc_mlp_dim = 2048,         # Small encoder MLP dimension
    lg_enc_mlp_dim = 2048,         # Large encoder MLP dimension
    cross_attn_depth = 2,          # Cross attention layers
    cross_attn_heads = 8,          # Cross attention heads
    dropout = 0.1,
    emb_dropout = 0.1
)

img = torch.randn(1, 3, 224, 224)
prediction = model(img)  # shape: (1, 1000)
```

Sources: [vit_pytorch/cross_vit.py:204-270]()

## Summary

CrossViT is a multi-scale vision transformer that:
1. Processes images at two different patch resolutions (small and large)
2. Uses separate transformer blocks for each resolution branch
3. Employs cross-attention to exchange information between branches
4. Combines predictions from both branches for the final output

This dual-branch approach allows the model to capture both fine-grained details and global context, potentially improving performance on image classification tasks.

---

