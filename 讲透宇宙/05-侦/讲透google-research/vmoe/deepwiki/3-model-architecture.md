<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 3 Model Architecture · fetched 2026-11-24 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/moe.py](vmoe/moe.py)
- [vmoe/moe_test.py](vmoe/moe_test.py)
- [vmoe/nn/external.py](vmoe/nn/external.py)
- [vmoe/nn/vit_moe.py](vmoe/nn/vit_moe.py)
- [vmoe/nn/vit_moe_test.py](vmoe/nn/vit_moe_test.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Vision Transformer with Mixture of Experts (VMoE) model architecture. It covers the core architectural components, including patch and position embeddings, the transformer encoder with sparse MoE layers, and classification heads. 

For detailed information about specific components:
- See [VisionTransformerMoe](#3.1) for implementation details of the top-level model class
- See [MoE Layers and Routing](#3.2) for in-depth coverage of routing strategies and dispatcher implementations
- See [Distributed Computing](#5) for information about how the model is parallelized across devices

## Architecture Overview

VMoE extends the Vision Transformer (ViT) architecture by replacing selected dense MLP layers with sparse Mixture of Experts (MoE) layers. This design scales model capacity without proportionally increasing computational cost during inference, as each token is routed to only a subset of experts.

The model processes images through the following stages:

1. **Patch Embedding**: Converts input images into sequences of tokens via a convolutional layer
2. **Position Embedding**: Adds positional information (learned, sinusoidal, or none)
3. **Transformer Encoder**: Processes tokens through multiple encoder blocks, where selected blocks use MoE layers instead of dense MLPs
4. **Classification Head**: Aggregates the sequence representation and produces class logits

```mermaid
graph TB
    Input["Input Image<br/>(B, H, W, C)"]
    PatchEmbed["Patch Embedding<br/>nn.Conv<br/>patch_size stride"]
    PosEmbed["Position Embedding<br/>AddPositionEmbs /<br/>sincos2d / none"]
    
    subgraph EncoderMoe["EncoderMoe"]
        Block0["EncoderBlock 0<br/>MlpBlock (dense)"]
        BlockN["EncoderBlock N<br/>MlpMoeBlock (sparse)"]
        BlockM["EncoderBlock M<br/>MlpBlock (dense)"]
        
        Block0 --> BlockN
        BlockN -.-> BlockM
    end
    
    Classifier["Classification Head<br/>token / gap / map"]
    Head["Dense Head<br/>nn.Dense<br/>num_classes"]
    Output["Logits<br/>(B, num_classes)"]
    
    Input --> PatchEmbed
    PatchEmbed --> PosEmbed
    PosEmbed --> Block0
    BlockM --> Classifier
    Classifier --> Head
    Head --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
    style EncoderMoe fill:#e8e8e8
```

**Sources:** [vmoe/nn/vit_moe.py:311-383]()

## Core Model Components

### VisionTransformerMoe

The `VisionTransformerMoe` class serves as the top-level model container, orchestrating all architectural components. It is defined in [vmoe/nn/vit_moe.py:311-383]().

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_classes` | `Optional[int]` | Number of output classes; if None, returns representations |
| `patch_size` | `Tuple[int, int]` | Size of image patches (height, width) |
| `hidden_size` | `int` | Dimensionality of token embeddings |
| `encoder` | `KwArgs` | Configuration dictionary for the EncoderMoe |
| `classifier` | `str` | Classifier type: 'token', 'gap', or 'map' |
| `representation_size` | `Optional[int]` | If set, adds a pre-logits dense layer |
| `deterministic` | `bool` | Whether to run in deterministic mode (no dropout) |

The model returns a tuple of `(logits, metrics)` where metrics include auxiliary losses from MoE routing.

**Sources:** [vmoe/nn/vit_moe.py:311-326]()

### Patch Embedding

Patch embedding converts 2D images into sequences of 1D tokens using a convolutional layer with kernel size and stride equal to `patch_size`. This operation is implemented at [vmoe/nn/vit_moe.py:337-339]().

For an input image of shape `(B, H, W, C)` and patch size `(P, P)`:
- Output shape after convolution: `(B, H/P, W/P, hidden_size)`
- After reshaping to sequence: `(B, (H/P)×(W/P), hidden_size)`

If using the `'token'` classifier, a learnable `cls` token is prepended, resulting in sequence length `(H/P)×(W/P) + 1`.

**Sources:** [vmoe/nn/vit_moe.py:337-353]()

### Position Embeddings

VMoE supports three position embedding strategies, configured via the `position_emb` parameter in the encoder configuration:

#### Learned Position Embeddings (default)
- Uses `AddPositionEmbs` from vit_jax
- Adds a learnable embedding matrix of shape `(1, seq_len, hidden_size)`
- Initialized with normal distribution (stddev=0.02, from BERT)
- Implementation: [vmoe/nn/vit_moe.py:273-276]()

#### Sinusoidal 2D Position Embeddings
- Uses 2D sinusoidal embeddings like MoCo v3
- Requires `position_emb={'name': 'sincos2d', 'h': height, 'w': width}`
- Optional `temperature` parameter (default: 10,000)
- Separately encodes x and y coordinates using sine/cosine functions
- For `cls` token classifier, the first token receives zero positional embedding
- Implementation: [vmoe/nn/vit_moe.py:277-307]()

#### No Position Embeddings
- Configured with `position_emb={'name': 'none'}`
- Returns input unchanged
- Implementation: [vmoe/nn/vit_moe.py:271-272]()

**Sources:** [vmoe/nn/vit_moe.py:266-308]()

### Encoder Architecture

The encoder is implemented by the `EncoderMoe` class [vmoe/nn/vit_moe.py:186-264](), which constructs a stack of encoder blocks with selective MoE layer placement.

```mermaid
graph TD
    subgraph Config["Configuration"]
        NumLayers["num_layers: int<br/>Total encoder blocks"]
        MlpDim["mlp_dim: int<br/>MLP hidden dimension"]
        MoeConfig["moe: dict<br/>'layers': (6, 7)<br/>'num_experts': 8<br/>'group_size': 256"]
    end
    
    subgraph EncoderMoe["EncoderMoe.__call__()"]
        AddPosEmb["add_position_emb()<br/>Apply position embedding"]
        Dropout1["nn.Dropout"]
        
        subgraph Loop["for block in range(num_layers)"]
            CheckMoe{"block in<br/>moe['layers']?"}
            DenseBlock["EncoderBlock<br/>mlp_block=MlpBlock"]
            MoeBlock["EncoderBlock<br/>mlp_block=MlpMoeBlock"]
        end
        
        FinalNorm["nn.LayerNorm<br/>encoder_norm"]
        SumLosses["Sum auxiliary_loss<br/>from all MoE blocks"]
    end
    
    Input["Input Tokens<br/>(B, S, D)"] --> AddPosEmb
    AddPosEmb --> Dropout1
    Dropout1 --> Loop
    CheckMoe -->|No| DenseBlock
    CheckMoe -->|Yes| MoeBlock
    DenseBlock --> CheckMoe
    MoeBlock --> CheckMoe
    Loop --> FinalNorm
    FinalNorm --> Output["Encoded Tokens<br/>(B, S, D)"]
    FinalNorm --> SumLosses
    SumLosses --> Metrics["metrics dict<br/>auxiliary_loss"]
    
    Config --> EncoderMoe
```

**Encoder Block Structure:**

Each `EncoderBlock` [vmoe/nn/vit_moe.py:151-183]() follows the standard transformer architecture:

1. **Self-Attention Sub-layer:**
   - Layer normalization
   - Multi-head self-attention
   - Dropout (if enabled)
   - Residual connection

2. **MLP Sub-layer:**
   - Layer normalization
   - MLP block (either `MlpBlock` for dense or `MlpMoeBlock` for sparse)
   - Residual connection

**MoE Layer Selection:**

The `moe` configuration dictionary specifies which encoder blocks use MoE layers via the `'layers'` key. For example:
```python
encoder_config = {
    'num_layers': 12,
    'moe': {
        'layers': (8, 9, 10, 11),  # Last 4 blocks use MoE
        'num_experts': 8,
        'group_size': 256,
        # ... other MoE parameters
    }
}
```

**Sources:** [vmoe/nn/vit_moe.py:186-264](), [vmoe/nn/vit_moe.py:151-183]()

### Classification Heads

VMoE supports three methods for aggregating the sequence representation before the final classification layer, configured via the `classifier` attribute:

#### Token Classifier (`'token'` or `'0'`)
- Uses the first token (typically the `cls` token) as the sequence representation
- Shape: `(B, S, D)` → `(B, D)` via `x[:, 0]`
- Most common in ViT architectures
- Implementation: [vmoe/nn/vit_moe.py:358-359]()

#### Global Average Pooling (`'gap'`)
- Averages all token representations across the sequence dimension
- Shape: `(B, S, D)` → `(B, D)` via `x.mean(axis=1)`
- No learnable parameters
- Implementation: [vmoe/nn/vit_moe.py:360-361]()

#### Multi-head Attention Pooling (`'map'`)
- Uses a learnable probe token with multi-head attention
- Implemented by `MapHead` class [vmoe/nn/vit_moe.py:127-148]()
- Attention mechanism: `probe` (query) attends to all `x` (keys/values)
- Followed by LayerNorm and MLP
- Shape: `(B, S, D)` → `(B, 1, D)` → `(B, D)`
- More expressive but adds parameters
- Implementation: [vmoe/nn/vit_moe.py:362-366]()

**Optional Pre-logits Layer:**

If `representation_size` is specified, a dense layer with tanh activation is inserted before the final classification layer [vmoe/nn/vit_moe.py:369-373]().

**Sources:** [vmoe/nn/vit_moe.py:127-148](), [vmoe/nn/vit_moe.py:358-373]()

## Mixture of Experts Integration

### MoE Layer Architecture

The `MlpMoeBlock` class [vmoe/nn/vit_moe.py:48-124]() implements sparse MoE layers that replace standard dense MLP blocks in selected encoder layers.

**Key Components:**

```mermaid
graph LR
    Input["Input Tokens<br/>(num_seqs, seq_length, D)"]
    Reshape1["Reshape to Groups<br/>(num_groups, group_size, D)"]
    
    subgraph Router["Router (e.g., NoisyTopExpertsPerItemRouter)"]
        Logits["Compute Expert Logits<br/>nn.Dense(num_experts)"]
        Noise["Add Noise (training)"]
        Selection["Select Top-K Experts"]
        CreateDisp["Create Dispatcher<br/>(combine_weights, indices)"]
    end
    
    subgraph SparseMoe["sparse_moe_spmd"]
        Dispatch["dispatcher.dispatch()<br/>Route tokens to experts"]
        VmapExperts["vmap(MlpBlock)<br/>Apply experts in parallel"]
        Combine["dispatcher.combine()<br/>Aggregate expert outputs"]
    end
    
    Reshape2["Reshape to Original<br/>(num_seqs, seq_length, D)"]
    Output["Output Tokens<br/>(num_seqs, seq_length, D)"]
    Metrics["Routing Metrics<br/>(auxiliary_loss, etc.)"]
    
    Input --> Reshape1
    Reshape1 --> Router
    Router --> CreateDisp
    CreateDisp --> SparseMoe
    Dispatch --> VmapExperts
    VmapExperts --> Combine
    SparseMoe --> Reshape2
    Reshape2 --> Output
    Router --> Metrics
```

**MlpMoeBlock Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `mlp_dim` | `int` | Bottleneck dimension in expert MLPs |
| `num_experts` | `int` | Total number of experts (E) |
| `group_size` | `int` | Number of tokens processed together (S) |
| `dropout_rate` | `float` | Dropout rate in expert MLPs |
| `router` | `Optional[KwArgs]` | Router configuration (type, capacity, etc.) |
| `split_rngs` | `Union[bool, Iterable[str]]` | Whether to use different RNG for each expert |

**Sources:** [vmoe/nn/vit_moe.py:48-124]()

### Router Creation

The router is created dynamically based on the `router` configuration dictionary [vmoe/nn/vit_moe.py:76-88]():

```python
router_kwargs = {
    'num_experts': 8,
    'num_selected_experts': 2,  # K experts per token
    'noise_std': 1e-2,
    'importance_loss_weight': 0.01,
    'load_loss_weight': 0.01,
    'dispatcher': {
        'name': 'einsum',
        'capacity_factor': 1.25,
        'batch_priority': True,
    }
}
```

The router class is resolved via `vmoe.utils.parse_call()`, defaulting to `NoisyTopExpertsPerItemRouter`. The router returns a `(dispatcher, metrics)` tuple where:
- `dispatcher`: A `BaseDispatcher` instance (e.g., `EinsumDispatcher`, `ExpertIndicesDispatcher`)
- `metrics`: Dictionary containing routing metrics like auxiliary losses

**Sources:** [vmoe/nn/vit_moe.py:76-88]()

### SPMD Expert Application

The `sparse_moe_spmd` function [vmoe/moe.py:388-448]() is a Flax lift transformation that applies the same expert function (an `MlpBlock`) to different data and parameters using `vmap`:

**Key Features:**

1. **Single Program, Multiple Data (SPMD)**: All experts share the same code but operate on different parameters
2. **Variable Axes**: Specifies which axes to vectorize (typically `{'params': 0}` to shard along expert dimension)
3. **RNG Splitting**: Controls whether each expert uses a different random seed
4. **Dispatcher Integration**: Uses dispatcher for token routing and output combination

**Usage in MlpMoeBlock:**

```python
mlp_moe_layer = vmoe.moe.sparse_moe_spmd(
    MlpBlock,
    has_aux=False,
    variable_axes={'params': 0, 'intermediates': 0},
    split_rngs=self.create_split_rngs())(
        mlp_dim=self.mlp_dim,
        dropout_rate=self.dropout_rate,
        dtype=self.dtype,
        deterministic=self.deterministic,
        name='Mlp')
outputs = mlp_moe_layer(dispatcher, inputs)
```

This creates `num_experts` instances of `MlpBlock`, each with independent parameters, and applies them in parallel using JAX's `vmap`.

**Sources:** [vmoe/moe.py:388-448](), [vmoe/nn/vit_moe.py:110-120]()

## Dispatcher Abstraction

Dispatchers handle the mechanics of routing tokens to experts and combining their outputs. All dispatchers implement the `BaseDispatcher` interface [vmoe/moe.py:50-91]():

```mermaid
graph TD
    subgraph BaseDispatcher["BaseDispatcher (Abstract)"]
        DispatchMethod["dispatch(data)<br/>(G, S, ...) → (E, G×C, ...)"]
        CombineMethod["combine(data)<br/>(E, G×C, ...) → (G, S, ...)"]
    end
    
    subgraph Implementations["Concrete Implementations"]
        EinsumDisp["EinsumDispatcher<br/>Uses einsum operations<br/>combine_weights: (G,S,E,C)"]
        IndicesDisp["ExpertIndicesDispatcher<br/>Uses gather/scatter<br/>indices: (G,S,K,2)"]
        DenseDisp["DenseEinsumDispatcher<br/>All tokens to all experts<br/>combine_weights: (G,S,E)"]
        Bfloat16Disp["Bfloat16Dispatcher<br/>Wraps another dispatcher<br/>Converts to bfloat16"]
    end
    
    BaseDispatcher --> EinsumDisp
    BaseDispatcher --> IndicesDisp
    BaseDispatcher --> DenseDisp
    BaseDispatcher --> Bfloat16Disp
```

**Array Shape Notation:**
- **G**: Number of groups (batch is divided into independent groups)
- **S**: Group size (tokens per group)
- **E**: Number of experts
- **C**: Capacity (buffer size per expert per group)
- **K**: Number of selected experts per token

**Key Dispatcher Types:**

| Dispatcher | Use Case | Key Attributes |
|------------|----------|----------------|
| `EinsumDispatcher` | Sparse routing with einsum operations | `combine_weights: (G,S,E,C)` |
| `ExpertIndicesDispatcher` | Sparse routing with gather/scatter | `indices: (G,S,K,2)`, more memory efficient |
| `DenseEinsumDispatcher` | Dense routing (all tokens to all experts) | `combine_weights: (G,S,E)` where C=S |
| `Bfloat16Dispatcher` | Wrapper to reduce bandwidth | Wraps another dispatcher |

**Sources:** [vmoe/moe.py:50-228]()

## Complete Data Flow

The following diagram illustrates the complete end-to-end data flow through VisionTransformerMoe, mapping natural language concepts to specific code entities:

```mermaid
graph TB
    InputImage["Input: Image Tensor<br/>(batch, height, width, channels)"]
    
    subgraph VisionTransformerMoe["VisionTransformerMoe.__call__()"]
        Conv["nn.Conv layer<br/>name='embedding'<br/>kernel_size=patch_size<br/>strides=patch_size"]
        ReshapeSeq["Reshape<br/>(B,H/P,W/P,D) → (B,S,D)"]
        AddCls["Add cls token (if classifier=='token')<br/>jnp.concatenate([cls, x], axis=1)"]
        
        subgraph EncoderMoeBlock["EncoderMoe (encoder_cls)"]
            PosEmb["add_position_emb()<br/>AddPositionEmbs / sincos2d / none"]
            Drop1["nn.Dropout<br/>dropout_rate"]
            
            subgraph EncoderLoop["For block 0..num_layers-1"]
                IsMoe{"block in<br/>moe['layers']?"}
                
                subgraph DenseEncoder["EncoderBlock (mlp_block=MlpBlock)"]
                    LN1["nn.LayerNorm"]
                    MHSA["MultiHeadDotProductAttention<br/>num_heads"]
                    Drop2["nn.Dropout"]
                    Res1["Residual +"]
                    LN2["nn.LayerNorm"]
                    DenseMLP["MlpBlock<br/>mlp_dim"]
                    Res2["Residual +"]
                end
                
                subgraph MoeEncoder["EncoderBlock (mlp_block=MlpMoeBlock)"]
                    LN3["nn.LayerNorm"]
                    MHSA2["MultiHeadDotProductAttention"]
                    Drop3["nn.Dropout"]
                    Res3["Residual +"]
                    LN4["nn.LayerNorm"]
                    
                    subgraph MlpMoeBlockInner["MlpMoeBlock"]
                        ReshapeGroups["Reshape<br/>(B,S,D) → (G,group_size,D)"]
                        RouterCall["Router (create_router())<br/>→ (dispatcher, metrics)"]
                        SpmdCall["sparse_moe_spmd(MlpBlock)<br/>vmap over experts"]
                        ReshapeBack["Reshape<br/>(G,group_size,D) → (B,S,D)"]
                    end
                    
                    Res4["Residual +"]
                end
            end
            
            EncNorm["nn.LayerNorm<br/>name='encoder_norm'"]
        end
        
        GetRepr["Get Representation"]
        TokenClass["classifier=='token'<br/>x[:, 0]"]
        GapClass["classifier=='gap'<br/>x.mean(axis=1)"]
        MapClass["classifier=='map'<br/>MapHead(x)"]
        
        PreLogits["representation_size layer<br/>nn.Dense + nn.tanh (optional)"]
        HeadDense["nn.Dense<br/>name='head'<br/>features=num_classes"]
    end
    
    OutputLogits["Output: Logits<br/>(batch, num_classes)"]
    OutputMetrics["Output: Metrics<br/>{'auxiliary_loss': ...}"]
    
    InputImage --> Conv
    Conv --> ReshapeSeq
    ReshapeSeq --> AddCls
    AddCls --> PosEmb
    PosEmb --> Drop1
    Drop1 --> EncoderLoop
    
    IsMoe -->|No| DenseEncoder
    DenseEncoder --> IsMoe
    
    IsMoe -->|Yes| MoeEncoder
    ReshapeGroups --> RouterCall
    RouterCall --> SpmdCall
    SpmdCall --> ReshapeBack
    MoeEncoder --> IsMoe
    
    EncoderLoop --> EncNorm
    EncNorm --> GetRepr
    
    GetRepr --> TokenClass
    GetRepr --> GapClass
    GetRepr --> MapClass
    
    TokenClass --> PreLogits
    GapClass --> PreLogits
    MapClass --> PreLogits
    
    PreLogits --> HeadDense
    HeadDense --> OutputLogits
    EncNorm --> OutputMetrics
```

**Key Code Entity Mappings:**

| Natural Language | Code Entity | Location |
|------------------|-------------|----------|
| Model Container | `VisionTransformerMoe` | [vmoe/nn/vit_moe.py:311]() |
| Patch Embedding | `nn.Conv` with `name='embedding'` | [vmoe/nn/vit_moe.py:337-339]() |
| Encoder Stack | `EncoderMoe` | [vmoe/nn/vit_moe.py:186]() |
| Encoder Block | `EncoderBlock` | [vmoe/nn/vit_moe.py:151]() |
| Dense MLP | `MlpBlock` | [vmoe/nn/vit_moe.py:38]() |
| Sparse MoE Layer | `MlpMoeBlock` | [vmoe/nn/vit_moe.py:48]() |
| Router | `create_router()` method | [vmoe/nn/vit_moe.py:76-88]() |
| Expert Application | `sparse_moe_spmd` | [vmoe/moe.py:388]() |
| Token Dispatcher | `BaseDispatcher` subclasses | [vmoe/moe.py:50-228]() |
| Attention Pooling | `MapHead` | [vmoe/nn/vit_moe.py:127]() |

**Sources:** [vmoe/nn/vit_moe.py:311-383](), [vmoe/nn/vit_moe.py:186-264](), [vmoe/nn/vit_moe.py:48-124](), [vmoe/moe.py:388-448]()

## Expert Parameter Initialization

The `split_rngs` parameter in `MlpMoeBlock` controls whether each expert is initialized with a different random seed. This is implemented via the `create_split_rngs()` method [vmoe/nn/vit_moe.py:90-99]():

**Options:**
- `split_rngs=False`: All experts share the same initialization (identical parameters at initialization)
- `split_rngs=True`: Both `params` and `dropout` RNGs are split per expert
- `split_rngs=('params',)`: Only parameter RNGs are split; dropout RNGs are shared
- `split_rngs=('dropout',)`: Only dropout RNGs are split; parameter RNGs are shared

The split RNGs mapping is passed to `sparse_moe_spmd`, which uses Flax's `vmap` with the `split_rngs` argument to control RNG behavior across experts.

**Sources:** [vmoe/nn/vit_moe.py:90-99](), [vmoe/nn/vit_moe.py:110-120]()

## External Model Support

The codebase also provides wrappers for external models to work with the VMoE training infrastructure [vmoe/nn/external.py:1-50]():

- `MlpMixer`: Official MLP-Mixer implementation wrapped with deterministic mode
- `VisionTransformer`: Official ViT implementation wrapped with deterministic mode

Both wrappers:
1. Convert `deterministic` flag to `train` flag (inverted logic)
2. Return a tuple `(output, {})` to match VMoE's `(output, metrics)` signature
3. Handle `ml_collections.ConfigDict` conversions for patches/resnet configurations

**Sources:** [vmoe/nn/external.py:1-50]()

---

