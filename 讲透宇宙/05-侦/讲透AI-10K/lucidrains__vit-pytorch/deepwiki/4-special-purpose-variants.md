<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · page 4 Special Purpose Variants · fetched 2026-11-19 -->

# Special Purpose Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test.yml](.github/workflows/python-test.yml)
- [images/vivit.png](images/vivit.png)
- [tests/test.py](tests/test.py)
- [vit_pytorch/na_vit_nested_tensor.py](vit_pytorch/na_vit_nested_tensor.py)
- [vit_pytorch/na_vit_nested_tensor_3d.py](vit_pytorch/na_vit_nested_tensor_3d.py)
- [vit_pytorch/simple_vit_1d.py](vit_pytorch/simple_vit_1d.py)
- [vit_pytorch/vit_1d.py](vit_pytorch/vit_1d.py)
- [vit_pytorch/vivit.py](vit_pytorch/vivit.py)

</details>



This page documents the specialized Vision Transformer variants in the vit-pytorch library that are designed for specific data types beyond standard 2D images. While the core Vision Transformer (ViT) architecture was originally designed for image classification, these variants adapt the transformer architecture to handle 1D sequences, video data, and 3D volumetric data.

For information about the core Vision Transformer implementation, see [Core Architecture](#2). For efficiency-focused variants, see [Mobile and Efficient Variants](#3.4).

## Overview of Special Purpose Variants

```mermaid
graph TD
    subgraph "Special Purpose Variants"
        ViT["Base ViT<br/>2D Images"] --> ViT1D["ViT-1D<br/>1D Sequences"]
        ViT --> SimpleViT1D["SimpleViT-1D<br/>Simplified 1D"]
        ViT --> ViViT["ViViT<br/>Video Data"]
        ViT --> NaViT2D["NaViT<br/>Variable Resolution Images"]
        ViT --> NaViT3D["NaViT-3D<br/>Volumetric 3D Data"]
    end

    subgraph "Data Types"
        ViT1D --- Seq["Time Series<br/>Sequences"]
        SimpleViT1D --- Seq
        ViViT --- Vid["Video<br/>Temporal Data"]
        NaViT3D --- Vol["3D Volumes<br/>Medical Imaging"]
        NaViT2D --- VarImg["Variable Resolution<br/>Images"]
    end

    subgraph "Key Features"
        ViT1D -.- Patch1D["1D Patching<br/>Sequential Processing"]
        SimpleViT1D -.- SinCos["Sinusoidal Position<br/>Embeddings"]
        ViViT -.- FactAttn["Factorized<br/>Space-Time Attention"]
        NaViT2D -.- Nested["Nested Tensor<br/>No Padding"]
        NaViT3D -.- TokenDrop["Token Dropout<br/>Efficiency"]
    end
```

Sources: [vit_pytorch/vit_1d.py](), [vit_pytorch/simple_vit_1d.py](), [vit_pytorch/vivit.py](), [vit_pytorch/na_vit_nested_tensor.py](), [vit_pytorch/na_vit_nested_tensor_3d.py]()

## 1D and Sequence Transformers

The vit-pytorch library includes specialized Vision Transformer variants for processing 1D sequential data. These models adapt the core ViT architecture to handle time series, audio features, or any sequence-based data.

### ViT-1D

The ViT-1D implementation modifies the standard ViT to work with one-dimensional sequence data. Key adaptations include:

1. **1D Patching**: Divides input sequences into non-overlapping 1D patches
2. **Sequence Length Handling**: Works with fixed-length sequences divided by patch size
3. **Classification Token**: Uses a learnable classification token prepended to the sequence

The implementation is found in [vit_pytorch/vit_1d.py](), and follows a similar architecture to the standard ViT, with modified patching and embedding operations.

```mermaid
flowchart LR
    subgraph "ViT-1D Architecture"
        Input["Input Sequence<br/>(b, c, seq_len)"] --> Patching["to_patch_embedding<br/>Rearrange+Linear"]
        Patching --> AddCLS["Add CLS Token"]
        AddCLS --> AddPos["Add Position<br/>Embeddings"]
        AddPos --> Transformer["Transformer<br/>Encoder"]
        Transformer --> ExtractCLS["Extract CLS<br/>Token"]
        ExtractCLS --> MLP["MLP Head"]
        MLP --> Output["Class<br/>Predictions"]
    end
```

Sources: [vit_pytorch/vit_1d.py:72-97]()

### SimpleViT-1D

SimpleViT-1D is a more streamlined implementation of a 1D Vision Transformer, with some key differences:

1. **No CLS Token**: Uses mean pooling over all sequence patches instead of a CLS token
2. **Sinusoidal Position Encoding**: Implements sinusoidal positional embeddings rather than learned ones
3. **Simplified Architecture**: Uses fewer normalization layers and a simplified implementation

The implementation demonstrates how to adapt the SimpleViT architecture for 1D data with minimal components.

```python
# Example usage of SimpleViT-1D
v = SimpleViT(
    seq_len = 256,        # Length of the input sequence
    patch_size = 16,      # Size of each 1D patch
    num_classes = 1000,   # Number of output classes
    dim = 1024,           # Model dimension
    depth = 6,            # Number of transformer layers
    heads = 8,            # Number of attention heads
    mlp_dim = 2048        # Hidden dimension in MLP
)

time_series = torch.randn(4, 3, 256)  # Batch of 4, 3 channels, 256 length
logits = v(time_series)  # Output shape: (4, 1000)
```

Sources: [vit_pytorch/simple_vit_1d.py:78-110](), [vit_pytorch/simple_vit_1d.py:113-125]()

## Video and 3D Transformers

### ViViT (Video Vision Transformer)

ViViT extends the Vision Transformer architecture to efficiently process video data by handling the additional temporal dimension. The implementation supports two main variants:

1. **Factorized Encoder**: Processes spatial and temporal dimensions separately
2. **Factorized Self-Attention**: Alternates between spatial and temporal attention in each transformer block

```mermaid
graph TD
    subgraph "ViViT Architecture"
        Input["Input Video<br/>(b, c, frames, h, w)"] --> Patching["3D Patching<br/>Space+Time"]
        Patching --> PosEmbed["Position Embedding"]
        PosEmbed --> Variants["Attention Variants"]
        
        subgraph "Variants"
            direction LR
            FE["Factorized Encoder"] --> SpatialTrans["Spatial Transformer"] --> TemporalTrans["Temporal Transformer"]
            FSA["Factorized Self-Attention"] --> SpatialAttn["Spatial Attention"] --> TemporalAttn["Temporal Attention"] --> FF["FeedForward"]
        end
        
        Variants --> Pooling["Token/Mean Pooling"]
        Pooling --> MLP["MLP Head"]
        MLP --> Output["Class Predictions"]
    end
```

Sources: [vit_pytorch/vivit.py:105-214]()

#### Key Implementation Details:

1. **3D Patching**: Divides video input into space-time patches
   ```python
   # From vit_pytorch/vivit.py
   self.to_patch_embedding = nn.Sequential(
       Rearrange('b c (f pf) (h p1) (w p2) -> b f (h w) (p1 p2 pf c)', 
                 p1=patch_height, p2=patch_width, pf=frame_patch_size),
       nn.LayerNorm(patch_dim),
       nn.Linear(patch_dim, dim),
       nn.LayerNorm(dim)
   )
   ```

2. **Factorized Encoder**:
   - Processes tokens with a spatial transformer first
   - Then processes the results with a temporal transformer

3. **Factorized Self-Attention**:
   - Alternates between spatial and temporal attention in each layer
   - Maintains the full spatio-temporal structure throughout

Sources: [vit_pytorch/vivit.py:81-103](), [vit_pytorch/vivit.py:143-162]()

## NaViT for Variable Resolution Data

NaViT (Nested Attention Vision Transformer) implements a transformer architecture that efficiently handles variable-sized inputs without requiring padding, using PyTorch's nested tensor feature. The library provides two implementations:

1. **NaViT for 2D images**: Handles images of different resolutions
2. **NaViT for 3D volumetric data**: Extends to 3D volumes like medical scans or videos

### NaViT Architecture

```mermaid
flowchart TD
    subgraph "NaViT Processing"
        direction TB
        Images["Variable Size Inputs"] --> Patches["Extract Patches"]
        Patches --> Embed["Patch Embedding"]
        Embed --> PosEmbed["Factorized Position<br/>Embedding"]
        PosEmbed --> TokenDrop["Token Dropout<br/>(Training Only)"]
        TokenDrop --> NT["Create Nested Tensor"]
        NT --> Trans["Transformer<br/>Encoder"]
        Trans --> AttnPool["Attention Pooling"]
        AttnPool --> MLP["MLP Head"]
        MLP --> Output["Predictions"]
    end
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:134-301](), [vit_pytorch/na_vit_nested_tensor_3d.py:135-323]()

### Key Features of NaViT

#### 1. Factorized Positional Embeddings

Rather than using a single positional embedding for each token position, NaViT uses factorized embeddings:

- In 2D NaViT: Separate embeddings for height and width dimensions
- In 3D NaViT: Separate embeddings for frame (temporal), height, and width dimensions

This approach allows the model to generalize to unseen resolutions and input sizes:

```python
# 2D NaViT positional embeddings
self.pos_embed_height = nn.Parameter(torch.randn(patch_height_dim, dim))
self.pos_embed_width = nn.Parameter(torch.randn(patch_width_dim, dim))

# 3D NaViT positional embeddings
self.pos_embed_frame = nn.Parameter(torch.zeros(patch_frame_dim, dim))
self.pos_embed_height = nn.Parameter(torch.zeros(patch_height_dim, dim))
self.pos_embed_width = nn.Parameter(torch.zeros(patch_width_dim, dim))
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:183-184](), [vit_pytorch/na_vit_nested_tensor_3d.py:187-189]()

#### 2. Token Dropout

NaViT implements token dropout during training, which randomly drops a portion of the tokens to improve efficiency and model robustness:

```python
if self.training and self.token_dropout_prob > 0:
    keep_seq_lens = ((1. - self.token_dropout_prob) * seq_lens).int().clamp(min = 1)
    
    kept_tokens = []
    kept_positions = []
    
    for one_image_tokens, one_image_positions, seq_len, num_keep in zip(tokens, positions, seq_lens, keep_seq_lens):
        keep_indices = torch.randn((seq_len,), device = device).topk(num_keep, dim = -1).indices
        
        one_image_kept_tokens = one_image_tokens[keep_indices]
        one_image_kept_positions = one_image_positions[keep_indices]
        
        kept_tokens.append(one_image_kept_tokens)
        kept_positions.append(one_image_kept_positions)
    
    tokens, positions, seq_lens = kept_tokens, kept_positions, keep_seq_lens
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:236-253](), [vit_pytorch/na_vit_nested_tensor_3d.py:252-269]()

#### 3. Nested Tensor Processing

Instead of padding inputs to the same size, NaViT uses PyTorch's nested tensor feature to process variable-sized inputs efficiently:

```python
# Create a nested tensor from the list of different-sized tokens
tokens = nested_tensor(tokens.split(seq_lens.tolist()), layout = torch.jagged, device = device)

# The transformer can process the nested tensor directly
tokens = self.transformer(tokens)
```

Sources: [vit_pytorch/na_vit_nested_tensor.py:274-282](), [vit_pytorch/na_vit_nested_tensor_3d.py:296-304]()

### NaViT for 3D Data

The 3D version of NaViT extends the 2D implementation to handle volumetric data with an additional temporal dimension. This makes it suitable for video processing, medical imaging (like CT scans), and other 3D data formats.

Key differences in the 3D implementation:

1. **Three-dimensional Patching**: Extracts patches across frame, height, and width dimensions
2. **Temporal Position Embedding**: Adds frame-specific positional embeddings
3. **Register Tokens**: Implements special register tokens that act as aggregation points

```python
# Example usage of NaViT for 3D data
v = NaViT(
    image_size = 256,          # Spatial dimensions (height, width)
    max_frames = 8,            # Maximum number of frames
    patch_size = 32,           # Spatial patch size
    frame_patch_size = 2,      # Temporal patch size
    num_classes = 1000,        # Number of output classes
    dim = 1024,                # Model dimension
    depth = 6,                 # Number of transformer layers
    heads = 16,                # Number of attention heads
    mlp_dim = 2048,            # Hidden dimension in MLP
    token_dropout_prob = 0.1   # Percentage of tokens to drop during training
)

# 5 volumetric data examples of different resolutions
volumes = [
    torch.randn(3, 2, 256, 256),  # Different number of frames and spatial dimensions
    torch.randn(3, 8, 128, 128),
    torch.randn(3, 4, 128, 256),
    torch.randn(3, 2, 256, 128),
    torch.randn(3, 4, 64, 256)
]

# Forward pass handles the varying input sizes
predictions = v(volumes)  # Output shape: (5, 1000)
```

Sources: [vit_pytorch/na_vit_nested_tensor_3d.py:331-356]()

## Usage Considerations

### When to Use Special Purpose Variants

| Variant | Best For | Key Advantages |
|---------|----------|----------------|
| ViT-1D | Time series, sequential data | Simple adaptation of ViT for 1D data |
| SimpleViT-1D | Lightweight sequence processing | More efficient with sinusoidal positioning |
| ViViT | Video classification | Efficient processing of spatio-temporal data |
| NaViT (2D) | Batches with varying image sizes | No need for padding, efficient processing |
| NaViT (3D) | Medical volumes, video of varying sizes | Handles 3D data with different resolutions |

### Implementation Requirements

- NaViT requires PyTorch 2.5+ for nested tensor support
- For working with NaViT-3D, volumetric data should have the shape `(channels, frames, height, width)`
- Most variants require divisible dimensions (e.g., image size must be divisible by patch size)

Sources: [vit_pytorch/na_vit_nested_tensor.py:154-155](), [vit_pytorch/na_vit_nested_tensor_3d.py:159-160]()

---

