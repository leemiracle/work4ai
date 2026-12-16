<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · extra page FIT Architecture · fetched 2026-11-24 -->

# FIT Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [architectures/transformers.py](architectures/transformers.py)

</details>



## Introduction and Purpose

This document describes the Feature Interaction Transformer (FIT) architecture, which is a specialized transformer architecture designed for efficient modeling of feature interactions in vision tasks. FIT can function as an encoder, a diffusion decoder, or an autoregressive decoder within the Pix2Seq framework. This page focuses on the core architecture, its variants, and implementation details.

FIT was introduced in the paper [FIT: Far-reaching Interleaved Transformers](https://arxiv.org/abs/2305.12689) and has been implemented as part of the Pix2Seq codebase. For information about other transformer architectures in the system, see [Transformer Encoders and Decoders](#3.1.1).

Sources: [README.md:13-15]()

## Core Architecture Overview

FIT introduces a unique approach to transformer architecture by separating processing into two parallel networks that interact with each other:

1. **Data Network** (x_network): Processes the input data features directly
2. **Latent Network** (l_network): Maintains a set of latent tokens that interact with the data features

These networks communicate through cross-attention mechanisms, allowing for efficient modeling of complex interactions while maintaining a more manageable computational complexity compared to full attention mechanisms.

```mermaid
flowchart TD
    subgraph "FIT Architecture"
        Input["Input Data\n(b, t, n, c)"] --> DataEmbed["Data Embedding + Position Encoding"]
        LatentInit["Latent Token Initialization\n(b, t, m, d)"]
        
        DataEmbed --> XNetwork["X Network\n(Transformer Encoder)"]
        LatentInit --> LNetwork["L Network\n(Transformer Encoder)"]
        
        XNetwork <-- "X2L Cross-Attention" --> LNetwork
        LNetwork <-- "L2X Cross-Attention" --> XNetwork
        
        XNetwork --> OutputX["X Output\n(b, t, n, d)"]
        LNetwork --> OutputL["Latent Output\n(b, t, m, d)"]
    end
```

Sources: [architectures/transformers.py:957-1097]()

## Layer Configuration Format

FIT uses a unique string format for specifying the layer structure of the model. The format follows the pattern:

```
(local-layers)global-layers(local-layers)global-layers...
```

Where:
- **local-layers**: Number of layers in the data network (x_network)
- **global-layers**: Number of layers in the latent network (l_network)

For example:
- `(2)4(2)` indicates 2 local layers, followed by 4 global layers, followed by 2 local layers
- `(3)6` indicates 3 local layers followed by 6 global layers

The layer configuration is parsed by the `get_layer_config` function which converts the string into a list of tuples.

```mermaid
graph TD
    subgraph "Layer Configuration Example: (2)4(2)"
        XL1["X Layer 1"] --> XL2["X Layer 2"]
        XL2 --> X2L1["X2L Cross-Attention"]
        
        X2L1 --> LL1["L Layer 1"]
        LL1 --> LL2["L Layer 2"]
        LL2 --> LL3["L Layer 3"]
        LL3 --> LL4["L Layer 4"]
        
        LL4 --> L2X1["L2X Cross-Attention"]
        L2X1 --> XL3["X Layer 3"]
        XL3 --> XL4["X Layer 4"]
    end
```

Sources: [architectures/transformers.py:942-954](), [architectures/transformers.py:984-990]()

## FIT Class Implementation

The core `FIT` class processes input data through a series of data and latent transformer layers with cross-attention between them.

### Parameters

| Parameter | Description |
|-----------|-------------|
| `layers` | String specifying the layer configuration |
| `x_size` | Size of input data sequences |
| `num_groups` | Number of groups to divide the input data into |
| `latents_per_group` | Number of latent tokens per group |
| `x_dim` | Dimension of data tokens |
| `latent_dim` | Dimension of latent tokens |
| `x_num_heads` | Number of attention heads in data network |
| `latent_num_heads` | Number of attention heads in latent network |
| `mlp_ratio` | Ratio of MLP hidden dimension to token dimension |
| `mask` | Masking strategy ('none' or 'causal') |

Sources: [architectures/transformers.py:959-975]()

### Internal Components

The FIT architecture consists of several key internal components:

1. **Stem Layers**: Convert input features to the working dimension
   - `stem` and `stem_ln`: Process data inputs
   - `stem_y` and `stem_y_ln`: Process optional conditioning inputs

2. **Positional Embeddings**:
   - `x_pos_emb`: Position embeddings for data tokens
   - `latent_pos_emb`: Position embeddings for latent tokens

3. **Network Layers**:
   - `x_network`: Transformer encoder layers for data
   - `l_network`: Transformer encoder layers for latents
   - `x2l_cross_attn`: Cross-attention from data to latents
   - `l2x_cross_attn`: Cross-attention from latents to data

4. **Output Normalization**:
   - `x_output_ln`: Layer normalization for data output
   - `l_output_ln`: Layer normalization for latent output

```mermaid
classDiagram
    class FIT {
        +layers: str
        +x_size: int
        +num_groups: int
        +latents_per_group: int
        +x_dim: int
        +latent_dim: int
        +x_num_heads: int
        +latent_num_heads: int
        +mlp_ratio: float
        +mask: tensor
        +stem: Dense
        +stem_ln: LayerNormalization
        +x_pos_emb: tensor
        +latent_pos_emb: tensor
        +x_network: dict[TransformerEncoder]
        +l_network: dict[TransformerEncoder]
        +x2l_cross_attn: dict[TransformerDecoderLayer]
        +l2x_cross_attn: dict[TransformerDecoderLayer]
        +x_output_ln: LayerNormalization
        +l_output_ln: LayerNormalization
        +call(x, y, training): tuple
    }
```

Sources: [architectures/transformers.py:991-1067]()

### Data Flow

The data flow through the FIT architecture follows these steps:

1. Input tensor `x` of shape `[batch_size, num_groups, tokens_per_group, channels]` is processed through the stem layers
2. Position embeddings are added to both data and latent tokens
3. For each layer configuration:
   - Process data through x_network
   - If global layers > 0:
     - Apply cross-attention from latents to data
     - Reshape latents and process through l_network
     - If not the last layer block, apply cross-attention from data to latents
4. Output normalized data and latent representations

```mermaid
sequenceDiagram
    participant Input as "Input Data (x)"
    participant Stem as "Stem Layers"
    participant PosEmb as "Position Embeddings"
    participant XNet as "X Network"
    participant L2X as "L2X Cross-Attention"
    participant LNet as "L Network"
    participant X2L as "X2L Cross-Attention"
    participant Output as "Output Layers"
    
    Input->>Stem: Raw data
    Stem->>PosEmb: Processed features
    PosEmb->>XNet: Positional data
    XNet->>L2X: Processed data features
    L2X->>LNet: Updated latent features
    LNet->>X2L: Processed latent features
    X2L->>XNet: Update data features
    XNet->>Output: Final features
```

Sources: [architectures/transformers.py:1069-1097]()

## FIT Variants

### FITDenoiser

`FITDenoiser` extends the FIT architecture for use in diffusion models. It adds time embedding and conditioning features specifically designed for the denoising process.

Key differences from the base FIT:
- Includes time embedding for diffusion timesteps
- Supports self-conditioning via the `self_cond` parameter
- Incorporates conditioning projection layers
- Produces output appropriate for denoising tasks

```mermaid
flowchart TD
    subgraph "FITDenoiser Architecture"
        Input["Input (Noisy Data)"] --> Stem["Stem Layer"]
        Time["Time Step"] --> TimeEmb["Time Embedding"]
        Cond["Conditioning"] --> CondProj["Conditioning Projection"]
        
        Stem --> XNet["X Network"]
        TimeEmb --> LNet["L Network"]
        CondProj --> LNet
        
        XNet <-- "Cross-Attention" --> LNet
        
        XNet --> Output["Denoised Output"]
    end
```

Sources: [architectures/transformers.py:1100-1298]()

### FITAR (FIT Autoregressive)

`FITAR` adapts the FIT architecture specifically for autoregressive sequence generation. It implements token embedding, causal masking, and other features needed for autoregressive modeling.

Key features:
- Uses autoregressive masking for both data and latent networks
- Incorporates token embeddings for vocabulary items
- Implements shifting operations for proper autoregressive conditioning
- Outputs logits for next-token prediction

```mermaid
flowchart TD
    subgraph "FITAR Architecture"
        Input["Token Ids"] --> TokenEmb["Token Embedding"]
        TokenEmb --> XNet["X Network (AR)"]
        LatentInit["Latent Initialization"] --> L2X["L2X Cross-Attention"]
        
        XNet --> L2X
        L2X --> LNet["L Network (AR)"]
        LNet --> X2L["X2L Cross-Attention"]
        X2L --> XNet
        
        XNet --> XOutput["X Output"]
        XOutput --> Logits["Output Logits"]
    end
```

Sources: [architectures/transformers.py:1335-1492]()

## Implementation Details

### Cross-Attention Mechanism

The cross-attention mechanism is at the heart of FIT's ability to model complex interactions. It uses `TransformerDecoderLayer` with only the cross-attention component enabled (self-attention and MLP are disabled) to efficiently transfer information between the data and latent networks.

For each layer block:
1. Data tokens are processed through the x_network
2. Latent tokens attend to data via l2x_cross_attention
3. Latent tokens are processed through the l_network
4. Data tokens attend to latents via x2l_cross_attention (if not the final block)

This bidirectional communication allows the model to capture complex dependencies while maintaining computational efficiency.

Sources: [architectures/transformers.py:1017-1063]()

### Positional Encodings

FIT supports multiple types of positional encodings:
- `learned`: Learnable position embeddings
- `sin_cos`: Sinusoidal position encodings
- `sin_cos2d`: 2D sinusoidal position encodings (for spatial data)

These are applied to both data and latent tokens to provide positional information. The implementation allows for flexible configuration of positional encoding types for both data and latent parts of the network.

```mermaid
graph TD
    subgraph "Positional Encoding Options"
        LearnedPE["Learned\n(Trainable Parameters)"]
        SinCosPE["Sin/Cos\n(Fixed Fourier Features)"]
        SinCos2DPE["Sin/Cos 2D\n(Spatial Fourier Features)"]
        
        Config["Configuration Parameter"] --> LearnedPE
        Config --> SinCosPE
        Config --> SinCos2DPE
    end
```

Sources: [architectures/transformers.py:1001-1011]()

### Tensor Reshaping

FIT makes extensive use of tensor reshaping to efficiently handle grouped data and latent tokens. The `einops.rearrange` function is used to transform tensor shapes at various points in the architecture:

1. Reshaping to process groups in parallel: `b t m d -> (b t) m d`
2. Reshaping to process groups globally: `(b t) m d -> b (t m) d`
3. Reshaping back to the grouped format: `b (t m) d -> b t m d`

This reshaping enables efficient processing while maintaining the hierarchical structure of the data.

Sources: [architectures/transformers.py:1080-1097]()

## Integration with Pix2Seq

FIT integrates with the Pix2Seq system as a modular architecture that can serve multiple roles:

1. As an encoder, replacing traditional Vision Transformers (ViT) or ResNet-based encoders
2. As a diffusion decoder for generative tasks
3. As an autoregressive decoder for sequence generation tasks

The system provides flexibility to choose the appropriate variant based on the task requirements.

```mermaid
flowchart TD
    subgraph "FIT in Pix2Seq System"
        Input["Input Image"] --> Choice{"Architecture Choice"}
        
        Choice -->|"Encoder"| FITEnc["FIT Encoder"]
        Choice -->|"Diffusion"| FITDiff["FITDenoiser"]
        Choice -->|"Autoregressive"| FITAR["FITAR"]
        
        FITEnc --> Features["Image Features"]
        Features --> Decoder["Autoregressive Decoder"]
        Decoder --> Output["Task Output\n(Boxes, Masks, etc.)"]
        
        FITDiff --> DiffOutput["Generated Image"]
        FITAR --> AROutput["Generated Sequence"]
    end
```

Sources: [README.md:15](), [README.md:19-21]()

## References

FIT was introduced in the paper "FIT: Far-reaching Interleaved Transformers" by Chen and Li (2023). The official implementation in the Pix2Seq codebase allows for using FIT in various vision tasks leveraging the sequence generation framework.

Sources: [README.md:236-244]()

---

