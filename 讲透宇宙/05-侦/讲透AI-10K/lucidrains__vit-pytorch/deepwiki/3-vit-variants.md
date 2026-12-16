<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · page 3 ViT Variants · fetched 2026-11-19 -->

# ViT Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_pytorch/__init__.py](vit_pytorch/__init__.py)
- [vit_pytorch/dino.py](vit_pytorch/dino.py)
- [vit_pytorch/mpp.py](vit_pytorch/mpp.py)

</details>



## Purpose and Scope

This page documents the diverse Vision Transformer (ViT) architectural variants implemented in the vit-pytorch repository. These variants introduce modifications to the original ViT architecture to address various challenges including computational efficiency, multi-scale feature learning, and specialized use cases. For information about self-supervised learning techniques with ViTs, see [Training Techniques](#5). For details about the core ViT architecture, see [Core Architecture](#2).

## Overview of ViT Variants

The vit-pytorch library implements numerous Vision Transformer variants, each with specific architectural modifications to address different requirements. These variants can be categorized based on their primary focus or architectural modifications.

```mermaid
flowchart TD
    ViT["Base Vision Transformer"] --> Efficiency["Efficiency-Focused<br/>Variants"]
    ViT --> MultiScale["Multi-Scale<br/>Variants"]
    ViT --> ConvHybrid["Convolutional<br/>Hybrid Variants"]
    ViT --> Attention["Attention<br/>Mechanism Variants"]
    ViT --> Specialized["Specialized<br/>Architectures"]
    ViT --> DataTypes["Data Type<br/>Variants"]
    
    Efficiency --> SimpleViT["SimpleViT<br/>Simplified architecture"]
    Efficiency --> NaViT["NaViT<br/>Variable resolution"]
    Efficiency --> LeViT["LeViT<br/>Fast inference"]
    Efficiency --> MobileViT["MobileViT<br/>Mobile-friendly"]
    
    MultiScale --> CrossViT["CrossViT<br/>Dual-branch processing"]
    MultiScale --> NesT["NesT<br/>Hierarchical aggregation"]
    MultiScale --> PiT["PiT<br/>Progressive downsampling"]
    
    ConvHybrid --> CvT["CvT<br/>Conv projections for Q,K,V"]
    ConvHybrid --> CCT["CCT<br/>Conv tokenization"]
    ConvHybrid --> T2TViT["T2T-ViT<br/>Token-to-token"]
    ConvHybrid --> MaxViT["MaxViT<br/>MBConv + axial attention"]
    
    Attention --> DeepViT["DeepViT<br/>Re-attention"]
    Attention --> CaiT["CaiT<br/>Class-attention"]
    Attention --> XCiT["XCiT<br/>Cross-covariance attention"]
    
    Specialized --> RegionViT["RegionViT<br/>Local-regional tokens"]
    Specialized --> ScalableViT["ScalableViT<br/>SSA + IWSA"]
    Specialized --> SepViT["SepViT<br/>Depthwise-pointwise attn"]
    Specialized --> TwinsSVT["Twins SVT<br/>Local + global attention"]
    
    DataTypes --> ViT1D["ViT-1D<br/>For sequences"]
    DataTypes --> ViT3D["ViT-3D<br/>For volumetric data"]
    DataTypes --> ViViT["ViViT<br/>For video"]
```

Sources: [README.md:5-48]()

## Efficiency-Focused Variants

These variants aim to reduce computational requirements or improve inference speed while maintaining competitive performance.

### SimpleViT

SimpleViT proposes simplifications to the original ViT that enable faster training and better performance. Key changes include:

- 2D sinusoidal positional embeddings (rather than learned)
- Global average pooling instead of CLS token
- No dropout
- Simple linear projection head instead of MLP

```python
from vit_pytorch import SimpleViT

v = SimpleViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048
)
```

Sources: [README.md:117-142]()

### NaViT

NaViT (Neighborhood Attention Vision Transformer) leverages the flexibility of attention mechanisms to process images of multiple resolutions in a single batch. This allows for much faster training and improved accuracies.

Key features:
- Processes variable-sized inputs in a single batch
- Uses factorized 2D positional encodings
- Implements token dropping to reduce computation
- Employs query-key normalization for stable training

```mermaid
graph TB
    subgraph "NaViT Architecture"
        Input["Input Images<br/>(Variable Resolutions)"] --> Tokenize["Tokenize<br/>Images to Patches"]
        Tokenize --> PosEmbed["Add Factorized<br/>2D Position Encodings"]
        PosEmbed --> OptionalTokenDrop["Optional<br/>Token Dropout"]
        OptionalTokenDrop --> TransformerBlocks["Transformer Blocks<br/>with QK Normalization"]
        TransformerBlocks --> AvgPool["Global<br/>Average Pooling"]
        AvgPool --> Classification["Classification<br/>Head"]
    end
```

Sources: [README.md:144-231]()

### LeViT

LeViT is designed specifically for fast inference, making several modifications to the original ViT:

1. Convolutional embedding instead of patch-wise projection
2. Downsampling in stages (similar to CNNs)
3. Extra non-linearity in attention
4. 2D relative positional biases instead of absolute positional embeddings
5. BatchNorm in place of LayerNorm

```python
from vit_pytorch.levit import LeViT

levit = LeViT(
    image_size = 224,
    num_classes = 1000,
    stages = 3,
    dim = (256, 384, 512),
    depth = 4,
    heads = (4, 6, 8),
    mlp_mult = 2,
    dropout = 0.1
)
```

Sources: [README.md:496-522]()

### MobileViT

MobileViT is designed for mobile devices, combining the benefits of CNNs (local processing) and transformers (global reasoning):

- Light-weight architecture suitable for resource-constrained devices
- Uses mobile inverted bottleneck convolution blocks
- Integrates transformer modules for global feature extraction
- Maintains a balance between accuracy and computational efficiency

```python
from vit_pytorch.mobile_vit import MobileViT

mbvit_xs = MobileViT(
    image_size = (256, 256),
    dims = [96, 120, 144],
    channels = [16, 32, 48, 48, 64, 64, 80, 80, 96, 96, 384],
    num_classes = 1000
)
```

Sources: [README.md:783-807]()

## Multi-Scale Processing Variants

These variants handle multi-scale features, allowing them to better capture both fine-grained details and global context.

### CrossViT

CrossViT uses dual-branch transformers to process images at different scales simultaneously:

```mermaid
graph TB
    Image["Input Image"] --> Split["Split to Patches"]
    Split --> SmallPatches["Small Patches<br/>(high resolution)"]
    Split --> LargePatches["Large Patches<br/>(low resolution)"]
    
    SmallPatches --> SmallEncoder["Small-Patch<br/>Encoder"]
    LargePatches --> LargeEncoder["Large-Patch<br/>Encoder"]
    
    SmallEncoder --> CrossAttention["Cross<br/>Attention"]
    LargeEncoder --> CrossAttention
    
    CrossAttention --> Fusion["Feature<br/>Fusion"]
    Fusion --> Classification["Classification<br/>Head"]
```

- Processes images at two different scales with separate transformer branches
- Uses cross-attention to fuse multi-scale features
- Better captures both fine-grained details and global contexts

```python
from vit_pytorch.cross_vit import CrossViT

v = CrossViT(
    image_size = 256,
    num_classes = 1000,
    depth = 4,
    sm_dim = 192,
    sm_patch_size = 16,
    sm_enc_depth = 2,
    sm_enc_heads = 8,
    sm_enc_mlp_dim = 2048,
    lg_dim = 384,
    lg_patch_size = 64,
    lg_enc_depth = 3,
    lg_enc_heads = 8,
    lg_enc_mlp_dim = 2048,
    cross_attn_depth = 2,
    cross_attn_heads = 8
)
```

Sources: [README.md:432-465]()

### NesT

NesT (Nested Transformer) processes images in hierarchical stages, with attention operating within local blocks that aggregate as the hierarchy progresses:

- Divides the image into local blocks that form a hierarchical structure
- Performs self-attention within tokens of local blocks only
- Uses convolution and max pooling for aggregation across block boundaries
- Creates a hierarchical feature representation similar to CNNs

```python
from vit_pytorch.nest import NesT

nest = NesT(
    image_size = 224,
    patch_size = 4,
    dim = 96,
    heads = 3,
    num_hierarchies = 3,
    block_repeats = (2, 2, 8),
    num_classes = 1000
)
```

Sources: [README.md:756-782]()

### PiT

PiT (Pooling Vision Transformer) introduces downsampling of tokens through a pooling procedure:

- Uses depth-wise convolutions for token pooling
- Progressively reduces spatial dimensions while increasing channel dimensions
- Creates a hierarchical feature representation
- Reduces computational complexity for deeper layers

```python
from vit_pytorch.pit import PiT

v = PiT(
    image_size = 224,
    patch_size = 14,
    dim = 256,
    num_classes = 1000,
    depth = (3, 3, 3),
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1
)
```

Sources: [README.md:467-494]()

## Convolutional Hybrid Variants

These variants integrate convolutional operations with transformer architectures to combine the benefits of both approaches.

### CvT

Convolutional Vision Transformer (CvT) introduces convolutions in several places:

```mermaid
graph TB
    subgraph "CvT Architecture"
        Image["Input Image"] --> ConvEmbed["Convolutional<br/>Embedding"]
        ConvEmbed --> Stage1["Stage 1<br/>Conv-Transformer"]
        Stage1 --> Stage2["Stage 2<br/>Conv-Transformer"]
        Stage2 --> Stage3["Stage 3<br/>Conv-Transformer"]
        Stage3 --> AvgPool["Global<br/>Average Pooling"]
        AvgPool --> Classification["Classification<br/>Head"]
        
        subgraph "Each Stage"
            ConvProj["Convolutional<br/>Projection"]
            ConvQKV["Conv Projection<br/>for Q, K, V"]
            Attention["Multi-Head<br/>Attention"]
            FFN["Feed-Forward<br/>Network"]
            ConvProj --> ConvQKV
            ConvQKV --> Attention
            Attention --> FFN
        end
    end
```

- Convolutional token embedding
- Convolutional projection for queries, keys, and values
- Progressive reduction of spatial resolution across stages
- Introduces inductive biases of CNNs while maintaining the global processing of transformers

```python
from vit_pytorch.cvt import CvT

v = CvT(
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
    # ... and similar parameters for stages 2 and 3
)
```

Sources: [README.md:523-566]()

### CCT

Compact Convolutional Transformer (CCT) replaces the standard patching with convolutional tokenization:

- Uses a sequence of convolution layers instead of patch embedding
- Performs sequence pooling for token aggregation
- Achieves high accuracy with a low number of parameters
- Particularly suitable for smaller datasets

```python
from vit_pytorch.cct import CCT

cct = CCT(
    img_size = (224, 448),
    embedding_dim = 384,
    n_conv_layers = 2,
    kernel_size = 7,
    stride = 2,
    padding = 3,
    pooling_kernel_size = 3,
    pooling_stride = 2,
    pooling_padding = 1,
    num_layers = 14,
    num_heads = 6,
    mlp_ratio = 3.,
    num_classes = 1000,
    positional_embedding = 'learnable'
)
```

Sources: [README.md:373-431]()

### T2T-ViT

Token-to-Token ViT progressively tokenizes the image through a series of transformations:

- Performs overlapped patching through iterative unfolding
- Creates tokens that contain overlapping image information
- Captures local structure more effectively than standard patching
- Maintains better image information through the tokenization process

```python
from vit_pytorch.t2t import T2TViT

v = T2TViT(
    dim = 512,
    image_size = 224,
    depth = 5,
    heads = 8,
    mlp_dim = 512,
    num_classes = 1000,
    t2t_layers = ((7, 4), (3, 2), (3, 2))  # tuples of the kernel size and stride
)
```

Sources: [README.md:348-372]()

### MaxViT

MaxViT combines MBConv (from mobile networks) with block/grid axial sparse attention:

- Uses MBConv blocks from efficient CNN architectures
- Applies block-like and grid-like attention mechanisms
- Processes features in a multi-axis fashion
- Suitable for both classification and generative models

```python
from vit_pytorch.max_vit import MaxViT

v = MaxViT(
    num_classes = 1000,
    dim_conv_stem = 64,
    dim = 96,
    dim_head = 32,
    depth = (2, 2, 5, 2),
    window_size = 7,
    mbconv_expansion_rate = 4,
    mbconv_shrinkage_rate = 0.25,
    dropout = 0.1
)
```

Sources: [README.md:724-754]()

## Attention Mechanism Variants

These variants modify the standard self-attention mechanism to improve performance, efficiency, or depth scaling.

### DeepViT

DeepViT addresses the problem of attention collapse in deep ViT models:

- Introduces Re-attention, which mixes attention of each head post-softmax
- Enables better scaling to greater depths (beyond 12 layers)
- Improves gradient flow and feature diversity in deep networks
- Similar in concept to "Talking Heads" attention from NLP

```python
from vit_pytorch.deepvit import DeepViT

v = DeepViT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1
)
```

Sources: [README.md:290-315]()

### CaiT

Class-Attention in Image Transformers (CaiT) improves training at greater depths:

```mermaid
graph TB
    subgraph "CaiT Architecture"
        Image["Input Image"] --> PatchEmbed["Patch<br/>Embedding"]
        PatchEmbed --> SelfAttention["Self-Attention<br/>Layers"]
        SelfAttention --> ClassAttention["Class Attention<br/>Layers"]
        ClassAttention --> Classification["Classification<br/>Head"]
        
        subgraph "Improvements"
            LayerScale["Layer Scale<br/>(Per-channel multiplier)"]
            TalkingHeads["Talking Heads<br/>Attention"]
            ClassAttentionMech["Class Token only<br/>attends to patches<br/>in final layers"]
        end
    end
```

Key modifications:
- Adds per-channel multiplication for residual connections (LayerScale)
- Separates self-attention for patches from class token attention
- Patch tokens attend to each other first, then class token attends to patches
- Incorporates Talking Heads attention for improved feature representation

```python
from vit_pytorch.cait import CaiT

v = CaiT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 12,          # depth of transformer for patch to patch attention
    cls_depth = 2,       # depth of cross attention of CLS tokens to patch
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1,
    layer_dropout = 0.05  # randomly dropout 5% of the layers
)
```

Sources: [README.md:317-346]()

### XCiT

Cross-Covariance attention in Image Transformers (XCiT) modifies the attention mechanism:

- Performs attention across the feature dimension instead of the spatial dimension
- Transposes queries, keys, and values before applying attention
- Uses cosine similarity attention with learned temperature
- Acts like a dynamic 1x1 convolution with a kernel defined by spatial correlations

```python
from vit_pytorch.xcit import XCiT

v = XCiT(
    image_size = 256,
    patch_size = 32,
    num_classes = 1000,
    dim = 1024,
    depth = 12,
    cls_depth = 2,
    heads = 16,
    mlp_dim = 2048,
    dropout = 0.1,
    emb_dropout = 0.1,
    layer_dropout = 0.05,
    local_patch_kernel_size = 3
)
```

Sources: [README.md:808-839]()

## Specialized Architectures

These architectures propose more unique modifications to the ViT design for specific use cases or improved performance.

### RegionViT

RegionViT divides the feature map into local regions with dedicated regional tokens:

- Each local region has its own tokens that attend to each other
- Each region also has a regional token that attends to its local tokens
- Regional tokens attend to other regional tokens for global context
- Creates a hierarchical attention structure that balances local and global processing

```python
from vit_pytorch.regionvit import RegionViT

model = RegionViT(
    dim = (64, 128, 256, 512),      # dimensions at each stage
    depth = (2, 2, 8, 2),           # depth at each stage
    window_size = 7,                # window size for local attention
    num_classes = 1000,
    tokenize_local_3_conv = False,  # whether to use 3 layer conv for local tokens
    use_peg = False                 # positional encoding generator
)
```

Sources: [README.md:609-637]()

### ScalableViT

ScalableViT proposes two key modules:

1. Scalable Self Attention (SSA) - Reduces computation by reducing key/value feature maps
2. Interactive Windowed Self Attention (IWSA) - Performs self-attention within local windows with a residual connection through a convolutional layer

```python
from vit_pytorch.scalable_vit import ScalableViT

model = ScalableViT(
    num_classes = 1000,
    dim = 64,                      # starting dimension
    heads = (2, 4, 8, 16),         # heads at each stage
    depth = (2, 2, 20, 2),         # transformer blocks at each stage
    ssa_dim_key = (40, 40, 40, 32),  # dimension for SSA queries/keys
    reduction_factor = (8, 4, 2, 1),  # downsampling factors
    window_size = (64, 32, None, None)  # window sizes for IWSA
)
```

Sources: [README.md:638-694]()

### SepViT

SepViT introduces a depthwise-pointwise self-attention layer inspired by depthwise-separable convolutions:

- Separates self-attention into depthwise and pointwise operations
- Reuses feature maps from depthwise attention as values for pointwise attention
- Reduces computational requirements while maintaining performance
- Offers a more efficient attention mechanism

```python
from vit_pytorch.sep_vit import SepViT

v = SepViT(
    num_classes = 1000,
    dim = 32,              # dimensions of first stage
    dim_head = 32,         # attention head dimension
    heads = (1, 2, 4, 8),  # heads per stage
    depth = (1, 2, 6, 2),  # blocks per stage
    window_size = 7        # window size for attention
)
```

Sources: [README.md:696-723]()

### Twins SVT

Twins SVT combines local and global attention with position encoding generators:

- Uses locally-grouped self-attention for efficient local processing
- Employs global sub-sampled attention for global context
- Integrates a position encoding generator instead of fixed positional embeddings
- Uses global average pooling instead of class tokens

```python
from vit_pytorch.twins_svt import TwinsSVT

model = TwinsSVT(
    num_classes = 1000,
    s1_emb_dim = 64,          # stage 1 embedding dimension
    s1_patch_size = 4,        # stage 1 patch size
    s1_local_patch_size = 7,  # stage 1 local attention patch size
    s1_global_k = 7,          # stage 1 global attention reduction factor
    s1_depth = 1,             # stage 1 depth
    # ... similar parameters for stages 2-4
)
```

Sources: [README.md:568-607]()

## Data Type Variants

These variants adapt the Vision Transformer architecture to different types of data.

### 1D Vision Transformer

1D Vision Transformer adapts the ViT architecture for sequence data:

- Processes 1D sequences instead of 2D images
- Maintains the core transformer architecture
- Suitable for time-series data, audio, or other sequential data
- Adjusts positional embeddings for 1D sequences

### 3D Vision Transformer

3D Vision Transformer extends ViT to volumetric data:

```mermaid
graph TB
    subgraph "3D ViT Architecture"
        Input["3D Input<br/>(e.g., video, medical)"] --> Patches["3D Patch<br/>Embedding"]
        Patches --> PosEmbed["3D Positional<br/>Embedding"]
        PosEmbed --> Transformer["Transformer<br/>Encoder"]
        Transformer --> Classification["Classification<br/>Head"]
    end
```

- Processes volumetric data like video or medical imaging
- Extends patching to three dimensions
- Adapts positional embeddings to account for the additional dimension
- Maintains the same transformer architecture

```python
from vit_pytorch.vit_3d import ViT

v = ViT(
    image_size = 128,          # spatial dimensions
    frames = 16,               # temporal dimension
    image_patch_size = 16,     # spatial patch size
    frame_patch_size = 2,      # temporal patch size
    num_classes = 1000,
    dim = 1024,
    depth = 6,
    heads = 8,
    mlp_dim = 2048
)
```

Sources: [README.md:1134-1186]()

### ViViT

Video Vision Transformer (ViViT) specializes in processing video data:

- Offers different variants for factorizing attention across space and time
- Factorized encoder: spatial transformer followed by temporal transformer
- Factorized self-attention: alternating spatial and temporal attention layers
- Efficiently processes spatio-temporal data

```python
from vit_pytorch.vivit import ViT

v = ViT(
    image_size = 128,
    frames = 16,
    image_patch_size = 16,
    frame_patch_size = 2,
    num_classes = 1000,
    dim = 1024,
    spatial_depth = 6,      # depth of spatial transformer
    temporal_depth = 6,     # depth of temporal transformer
    heads = 8,
    mlp_dim = 2048,
    variant = 'factorized_encoder'  # or 'factorized_self_attention'
)
```

Sources: [README.md:1217-1245]()

## Conclusion

The vit-pytorch repository provides a rich ecosystem of Vision Transformer variants addressing different requirements and use cases. Each variant makes specific architectural modifications to the base ViT design to improve efficiency, capture multi-scale features, integrate convolutions, or handle different data types.

These implementations allow researchers and practitioners to experiment with different transformer architectures for computer vision tasks, facilitating both research and practical applications of Vision Transformers.

---

