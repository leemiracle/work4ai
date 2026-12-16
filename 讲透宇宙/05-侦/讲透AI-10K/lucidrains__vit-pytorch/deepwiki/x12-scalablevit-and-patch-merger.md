<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page ScalableViT and Patch Merger · fetched 2026-11-19 -->

# ScalableViT and Patch Merger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/patch_merger.png](images/patch_merger.png)
- [images/scalable-vit-1.png](images/scalable-vit-1.png)
- [images/scalable-vit-2.png](images/scalable-vit-2.png)
- [vit_pytorch/scalable_vit.py](vit_pytorch/scalable_vit.py)
- [vit_pytorch/vit_with_patch_merger.py](vit_pytorch/vit_with_patch_merger.py)

</details>



This document covers two Vision Transformer variants in the vit-pytorch library: ScalableViT and Vision Transformer with Patch Merger. Both architectures aim to improve the efficiency and scalability of Vision Transformers through different approaches to token reduction and attention mechanisms.

## 1. Overview

### ScalableViT

ScalableViT is a hierarchical vision transformer that combines two types of attention mechanisms - Scalable Self Attention (SSA) and Interactive Windowed Self Attention (IWSA) - to process images efficiently at multiple scales. It employs a stage-based architecture with progressive downsampling between stages.

### Patch Merger

Patch Merger is a token reduction mechanism that can be integrated into a standard Vision Transformer. It uses learnable query vectors to consolidate information from multiple tokens into a smaller set, reducing computational complexity in later transformer layers.

Sources: [vit_pytorch/scalable_vit.py](), [vit_pytorch/vit_with_patch_merger.py]()

## 2. ScalableViT Architecture

ScalableViT processes images through multiple stages, with each stage operating at a different resolution. The architecture efficiently handles multi-scale feature learning using specialized attention mechanisms.

### Component Architecture

```mermaid
flowchart TB
    subgraph "ScalableViT"
        direction TB
        patches["to_patches<br/>7x7 Conv, stride 4"] --> stage1[Stage 1]
        stage1 --> downsample1[Downsample]
        downsample1 --> stage2[Stage 2]
        stage2 --> downsample2[Downsample]
        downsample2 --> stage3[Stage 3]
        stage3 --> mlpHead["MLP Head<br/>Pooling + Classification"]
        
        subgraph "Each Stage Contains"
            direction TB
            transformer["Transformer Block"] --> layerNorm["Layer Normalization"]
            
            subgraph "Transformer Block"
                direction TB
                ssa["Scalable Self Attention"] --> ff1["Feed Forward"]
                ff1 --> peg["Position Encoding Generator<br/>(First block only)"]
                peg --> iwsa["Interactive Windowed Self Attention"]
                iwsa --> ff2["Feed Forward"]
            end
        end
    end
```

Sources: [vit_pytorch/scalable_vit.py:240-304]()

### Key Components

#### Scalable Self Attention (SSA)

SSA is an attention mechanism that uses downsampled key and value projections to reduce computational complexity. The reduction factor parameter controls the degree of downsampling.

```mermaid
flowchart LR
    subgraph "ScalableSelfAttention"
        direction TB
        input["Input Features"] --> norm["Channel Layer Norm"]
        norm --> q["Query Projection<br/>Conv 1x1"]
        norm --> k["Key Projection<br/>Conv RxR, stride R"]
        norm --> v["Value Projection<br/>Conv RxR, stride R"]
        
        q --> split_q["Split Heads"]
        k --> split_k["Split Heads"]
        v --> split_v["Split Heads"]
        
        split_q & split_k --> attn["Compute Attention<br/>QK^T / sqrt(d)"]
        attn --> softmax["Softmax"]
        softmax & split_v --> matmul["Matrix Multiply"]
        matmul --> merge["Merge Heads"]
        merge --> out["Output Projection<br/>Conv 1x1"]
    end
```

Sources: [vit_pytorch/scalable_vit.py:71-124]()

#### Interactive Windowed Self Attention (IWSA)

IWSA divides the feature map into windows and computes self-attention within each window, complemented by a local interactive module that captures interactions between neighboring pixels.

```mermaid
flowchart TB
    subgraph "InteractiveWindowedSelfAttention"
        direction TB
        input["Input Features"] --> norm["Channel Layer Norm"]
        
        norm --> lim["Local Interactive Module<br/>Conv 3x3"]
        
        norm --> q["Query Projection<br/>Conv 1x1"]
        norm --> k["Key Projection<br/>Conv 1x1"]
        norm --> v["Value Projection<br/>Conv 1x1"]
        
        q & k & v --> windows["Divide into Windows"]
        windows --> attn["Window Self-Attention"]
        attn --> unwindow["Restore Spatial Dimensions"]
        
        unwindow & lim --> add["Add"]
        add --> out["Output Projection<br/>Conv 1x1"]
    end
```

Sources: [vit_pytorch/scalable_vit.py:126-194]()

### ScalableViT Transformer Block

Each transformer block in ScalableViT combines SSA and IWSA with feed-forward networks and positional encodings:

```mermaid
flowchart TB
    input["Input Features"] --> ssa["Scalable Self Attention"]
    ssa --> add1["+"]
    input --> add1
    add1 --> ff1["Feed Forward"]
    ff1 --> add2["+"]
    add1 --> add2
    
    add2 --> cond{{"First Block?"}}
    cond -->|"Yes"| peg["Position Encoding Generator"]
    cond -->|"No"| skip[" "]
    peg & skip --> next[" "]
    
    next --> iwsa["Interactive Windowed Self Attention"]
    iwsa --> add3["+"]
    next --> add3
    add3 --> ff2["Feed Forward"]
    ff2 --> add4["+"]
    add3 --> add4
    add4 --> output["Output Features"]
```

Sources: [vit_pytorch/scalable_vit.py:196-238]()

## 3. Patch Merger Mechanism

The Patch Merger is a token reduction technique that consolidates information from a large number of tokens into a smaller set of tokens using a learnable attention-based aggregation.

### Patch Merger Concept

```mermaid
flowchart TB
    subgraph "PatchMerger"
        direction TB
        input["Input Tokens<br/>(N tokens)"] --> norm["Layer Norm"]
        norm & queries["Learnable Query Vectors<br/>(M tokens, M < N)"] --> sim["Compute Similarity<br/>QK^T * scale"]
        sim --> attn["Softmax Attention"]
        attn & norm --> agg["Aggregate Tokens<br/>Attention * V"]
        agg --> output["Output Tokens<br/>(M tokens)"]
    end
```

Sources: [vit_pytorch/vit_with_patch_merger.py:20-31]()

### Patch Merger Integration with Vision Transformer

The Patch Merger is integrated into a Vision Transformer at a specific layer (by default, halfway through the transformer):

```mermaid
flowchart TB
    subgraph "Vision Transformer with Patch Merger"
        direction TB
        input["Image"] --> embedding["Patch Embedding"]
        embedding --> pos["Add Position Embedding"]
        pos --> blocks["Transformer Blocks 1 to K"]
        blocks --> merger["Patch Merger<br/>Reduces N tokens to M tokens"]
        merger --> remaining["Transformer Blocks K+1 to D"]
        remaining --> norm["Layer Norm"]
        norm --> mlp["MLP Head"]
        mlp --> output["Class Probabilities"]
    end
```

Sources: [vit_pytorch/vit_with_patch_merger.py:83-105](), [vit_pytorch/vit_with_patch_merger.py:107-144]()

## 4. Implementation Details

### ScalableViT Implementation

The ScalableViT class takes several key parameters:

```
ScalableViT(
    num_classes,      # Number of output classes
    dim,              # Base dimension
    depth,            # Tuple of depths for each stage
    heads,            # Number of attention heads
    reduction_factor, # Reduction factor for SSA
    window_size=None, # Window size for IWSA
    ...
)
```

The model supports multi-stage processing with different hyperparameters per stage:

1. Initial patch embedding using a 7x7 convolution with stride 4
2. Multiple stages of transformer blocks
3. Downsampling between stages (except the last)
4. Final pooling and classification head

Sources: [vit_pytorch/scalable_vit.py:240-304]()

### Patch Merger Implementation

The PatchMerger class is implemented with the following logic:

1. Normalize input tokens with Layer Normalization
2. Compute similarity between learnable query vectors and input tokens
3. Apply softmax to get attention weights
4. Use attention weights to aggregate tokens into a reduced set

The ViT with Patch Merger is constructed as:

```
ViT(
    image_size,          # Input image size
    patch_size,          # Patch size for embedding
    num_classes,         # Number of output classes
    dim,                 # Model dimension
    depth,               # Number of transformer blocks
    heads,               # Number of attention heads
    mlp_dim,             # MLP hidden dimension
    patch_merge_layer,   # Which layer to apply patch merging
    patch_merge_num_tokens, # Number of tokens after merging
    ...
)
```

Sources: [vit_pytorch/vit_with_patch_merger.py:20-31](), [vit_pytorch/vit_with_patch_merger.py:107-144]()

## 5. Usage Examples

### ScalableViT Usage

```python
from vit_pytorch import ScalableViT

model = ScalableViT(
    num_classes = 1000,
    dim = 64,                 # base dimension
    depth = (2, 2, 20),       # layers per stage
    heads = (2, 4, 8),        # heads per stage
    reduction_factor = 4,     # reduction factor for SSA
    window_size = 7           # window size for IWSA
)

# Forward pass
pred = model(img)  # img has shape [batch_size, channels, height, width]
```

### ViT with Patch Merger Usage

```python
from vit_pytorch import ViT

model = ViT(
    image_size = 256,
    patch_size = 16,
    num_classes = 1000,
    dim = 512,
    depth = 12,
    heads = 8,
    mlp_dim = 1024,
    patch_merge_layer = 6,     # apply patch merger after 6th transformer block
    patch_merge_num_tokens = 8  # reduce to 8 tokens after patch merger
)

# Forward pass
pred = model(img)  # img has shape [batch_size, channels, height, width]
```

Sources: [vit_pytorch/scalable_vit.py:240-304](), [vit_pytorch/vit_with_patch_merger.py:107-144]()

## 6. Key Characteristics and Benefits

### ScalableViT

- **Hierarchical Processing**: Multi-stage design with increasing feature dimensions
- **Dual Attention Mechanisms**: Combines scalable and windowed attention for efficiency
- **Progressive Downsampling**: Reduces spatial dimensions between stages
- **Configurable Per-Stage**: Different hyperparameters can be set for each stage

### Patch Merger

- **Token Reduction**: Reduces sequence length in the middle of processing
- **Attention-Based Aggregation**: Uses learnable queries to intelligently merge tokens
- **Computational Efficiency**: Reduces computation in later transformer blocks
- **Maintains Performance**: Preserves important information while reducing tokens

Sources: [vit_pytorch/scalable_vit.py](), [vit_pytorch/vit_with_patch_merger.py]()

## 7. Relationship to Other ViT Variants

```mermaid
graph TD
    baseViT["Base Vision Transformer"]
    
    baseViT --> scalableViT["ScalableViT<br/>Hierarchical processing with<br/>dual attention mechanisms"]
    baseViT --> patchMergerViT["ViT with Patch Merger<br/>Token reduction via<br/>learnable aggregation"]
    
    baseViT --> hierarchical["Hierarchical ViTs<br/>(PiT, NesT, etc.)"]
    baseViT --> efficient["Efficient ViTs<br/>(MobileViT, LeViT, etc.)"]
    
    hierarchical -.-> scalableViT
    efficient -.-> scalableViT
    
    baseViT --> windowedViTs["Windowed Attention ViTs<br/>(Swin Transformer, etc.)"]
    windowedViTs -.-> scalableViT
    
    baseViT --> tokenReduction["Token Reduction Methods"]
    tokenReduction -.-> patchMergerViT
```

ScalableViT combines concepts from hierarchical ViTs, efficient ViTs, and windowed attention approaches. The Patch Merger mechanism represents a novel token reduction approach that can be integrated with standard Vision Transformers.

Sources: [vit_pytorch/scalable_vit.py](), [vit_pytorch/vit_with_patch_merger.py]()

---

