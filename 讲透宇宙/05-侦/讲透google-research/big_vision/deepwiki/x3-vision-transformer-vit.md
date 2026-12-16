<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · extra page Vision Transformer (ViT) · fetched 2026-11-24 -->

# Vision Transformer (ViT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [big_vision/models/vit.py](big_vision/models/vit.py)

</details>



## Purpose and Scope

This document describes the Vision Transformer (ViT) implementation in big_vision, including its architecture, model variants, positional embeddings, checkpoint loading mechanisms, and available pretrained models. The ViT implementation serves as a core backbone for both standalone image classification and as a component in multimodal models.

For information about training ViT models, see [Training Orchestration](#2.1). For transfer learning workflows using ViT, see [Transfer Learning](#5.1). For ViT's use in image-text models, see [Two-Tower Architecture](#3.1) and [SigLIP](#3.2).

## Architecture Overview

The ViT model implements the Vision Transformer architecture introduced in "An Image is Worth 16x16 Words". It processes images by:

1. Splitting the image into fixed-size patches
2. Linearly embedding each patch
3. Adding positional embeddings
4. Processing through a transformer encoder
5. Pooling and producing final representations

```mermaid
graph TB
    Input["Input Image<br/>[batch, H, W, 3]"]
    
    Conv["nn.Conv<br/>name='embedding'<br/>Patch Extraction"]
    Reshape["Reshape to Sequence<br/>[batch, h*w, width]"]
    
    PosEmb["Positional Embedding<br/>get_posemb()<br/>learnable or sincos2d"]
    
    ClsToken["Optional CLS Token<br/>self.param('cls')<br/>if pool_type='tok'"]
    
    Dropout1["nn.Dropout<br/>Input dropout"]
    
    Encoder["Encoder<br/>depth transformer blocks<br/>MHSA + MLP"]
    
    Pool["Pooling Strategy<br/>pool_type:<br/>gap, map, tok, 0, none"]
    
    PreLogits["Optional pre_logits<br/>nn.Dense(rep_size)<br/>+ tanh"]
    
    Head["Classification Head<br/>nn.Dense(num_classes)<br/>name='head'"]
    
    Output["Outputs<br/>logits, pre_logits<br/>logits_2d, pre_logits_2d<br/>encoded, encoder"]
    
    Input --> Conv
    Conv --> Reshape
    Reshape --> PosEmb
    PosEmb --> ClsToken
    ClsToken --> Dropout1
    Dropout1 --> Encoder
    Encoder --> Pool
    Pool --> PreLogits
    PreLogits --> Head
    Head --> Output
    
    style Encoder fill:#f9f9f9
    style Pool fill:#f9f9f9
```

**Architecture Flow Diagram**

Sources: [big_vision/models/vit.py:186-277]()

### Core Components

The implementation is organized into several key classes:

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Main Model | `_Model` | Top-level model definition with patch extraction, encoder, and head |
| Factory | `Model()` | Factory function that decodes variants and instantiates `_Model` |
| MLP Block | `MlpBlock` | Feed-forward block with two linear layers and GELU |
| Encoder Block | `Encoder1DBlock` | Single transformer block (MHSA + MLP with residual connections) |
| Encoder | `Encoder` | Stack of encoder blocks, supports scan or python loop |
| MAP Pooling | `MAPHead` | Multihead attention pooling for global representation |

```mermaid
graph LR
    subgraph "Model Factory"
        Factory["Model(num_classes, variant, **kw)"]
        DecodeVariant["decode_variant(variant)"]
        Factory --> DecodeVariant
        DecodeVariant --> ModelClass["_Model(...)"]
    end
    
    subgraph "_Model Components"
        ModelClass --> Stem["Patch Extraction<br/>nn.Conv"]
        ModelClass --> PosEmb["Positional Embedding<br/>get_posemb()"]
        ModelClass --> TransformerEnc["Encoder"]
        ModelClass --> PoolLayer["Pooling Layer"]
        ModelClass --> ClassHead["Classification Head"]
    end
    
    subgraph "Encoder Implementation"
        TransformerEnc --> Scan["Scan Mode<br/>nn.scan + nn.remat"]
        TransformerEnc --> PyLoop["Python Loop Mode<br/>for lyr in range(depth)"]
        Scan --> Block["Encoder1DBlock"]
        PyLoop --> Block
    end
    
    subgraph "Encoder1DBlock"
        Block --> LN1["LayerNorm"]
        LN1 --> MHSA["MultiHeadDotProductAttention"]
        MHSA --> Residual1["+ Residual"]
        Residual1 --> LN2["LayerNorm"]
        LN2 --> MLP["MlpBlock"]
        MLP --> Residual2["+ Residual"]
    end
```

**Component Hierarchy**

Sources: [big_vision/models/vit.py:57-277]()

## Model Variants

ViT supports multiple predefined variants that scale the model size. Variants are specified as strings like `"B/16"` where the letter indicates the model size and the number (optional) specifies the patch size.

### Variant Parameters

| Variant | Width | Depth | MLP Dim | Num Heads | Parameters |
|---------|-------|-------|---------|-----------|------------|
| `Ti` | 192 | 12 | 768 | 3 | ~5M |
| `S` | 384 | 12 | 1536 | 6 | ~22M |
| `M` | 512 | 12 | 2048 | 8 | ~39M |
| `B` | 768 | 12 | 3072 | 12 | ~86M |
| `L` | 1024 | 24 | 4096 | 16 | ~304M |
| `So400m` | 1152 | 27 | 4304 | 16 | ~400M |
| `H` | 1280 | 32 | 5120 | 16 | ~632M |
| `g` | 1408 | 40 | 6144 | 16 | ~1B |
| `g-opt` | 1536 | 40 | 6144 | 16 | ~1.1B |
| `G` | 1664 | 48 | 8192 | 16 | ~1.8B |
| `G-opt` | 1536 | 48 | 8192 | 16 | ~1.5B |
| `e` | 1792 | 56 | 15360 | 16 | ~4B |

The `decode_variant()` function converts these string specifications into parameter dictionaries:

```mermaid
graph LR
    Input["Variant String<br/>e.g., 'B/16'"]
    
    Split["Split by '/'"]
    
    Size["Model Size<br/>'B'"]
    Patch["Patch Size<br/>'16'"]
    
    Lookup["Lookup in Tables<br/>width, depth,<br/>mlp_dim, num_heads"]
    
    PatchDict["patch_size: (16, 16)"]
    
    Output["Parameter Dict<br/>{width: 768,<br/>depth: 12,<br/>mlp_dim: 3072,<br/>num_heads: 12,<br/>patch_size: (16, 16)}"]
    
    Input --> Split
    Split --> Size
    Split --> Patch
    Size --> Lookup
    Patch --> PatchDict
    Lookup --> Output
    PatchDict --> Output
```

**Variant Decoding Process**

Sources: [big_vision/models/vit.py:284-303]()

## Positional Embeddings

ViT supports two types of positional embeddings, controlled by the `posemb` parameter:

### Learnable Positional Embeddings (`posemb="learn"`)

Standard learnable embeddings initialized from a normal distribution:

- Parameters: `[1, num_patches, width]`
- Initialized with `stddev=1/sqrt(width)`
- Default option for most models

### Sinusoidal 2D Positional Embeddings (`posemb="sincos2d"`)

Fixed sinusoidal embeddings based on 2D spatial coordinates, following MoCo v3:

- No learnable parameters
- Width must be divisible by 4
- Combines sine and cosine of x and y coordinates at different frequencies

```mermaid
graph TB
    GetPosEmb["get_posemb(self, typ, seqshape, width, name)"]
    
    Learn["typ == 'learn'"]
    SinCos["typ == 'sincos2d'"]
    
    LearnParam["self.param(name,<br/>nn.initializers.normal,<br/>(1, h*w, width))"]
    
    SinCosFunc["posemb_sincos_2d(h, w, width)"]
    
    Grid["Create 2D grid<br/>y, x = mgrid[:h, :w]"]
    Omega["Compute frequencies<br/>omega = 1/temperature^(i/(width/4-1))"]
    Products["Compute products<br/>y*omega, x*omega"]
    Concat["Concatenate<br/>sin(x), cos(x),<br/>sin(y), cos(y)"]
    
    GetPosEmb --> Learn
    GetPosEmb --> SinCos
    
    Learn --> LearnParam
    SinCos --> SinCosFunc
    
    SinCosFunc --> Grid
    Grid --> Omega
    Omega --> Products
    Products --> Concat
```

**Positional Embedding Types**

Sources: [big_vision/models/vit.py:34-54]()

### High-Resolution Finetuning

When finetuning a pretrained model at a different resolution, positional embeddings are resampled using bilinear interpolation via `resample_posemb()`:

1. Reshape embeddings to 2D grid: `[gs_old, gs_old, width]`
2. Apply `scipy.ndimage.zoom` with bilinear interpolation
3. Reshape back to sequence: `[1, gs_new*gs_new, width]`

This enables using models pretrained at 224×224 for inference at 384×384 or other resolutions.

Sources: [big_vision/models/vit.py:306-321]()

## Pooling Strategies

The `pool_type` parameter controls how the sequence of patch embeddings is aggregated into a single representation:

| Pool Type | Description | Use Case |
|-----------|-------------|----------|
| `"gap"` | Global Average Pooling - mean across all patches | Default, general purpose |
| `"tok"` | CLS token - prepends learnable token, uses first position | BERT-style, classification |
| `"0"` | First token - uses first patch (no extra token) | Efficient alternative to tok |
| `"map"` | Multihead Attention Pooling - learned query attends to patches | Advanced pooling for large models |
| `"none"` | No pooling - returns full sequence | For dense prediction tasks |

```mermaid
graph TB
    Encoded["Encoded Sequence<br/>[batch, num_patches, width]"]
    
    PoolType{"pool_type"}
    
    GAP["Global Average Pooling<br/>jnp.mean(x, axis=1)"]
    
    Tok["CLS Token<br/>x[:, 0]<br/>encoded = x[:, 1:]"]
    
    Zero["First Token<br/>x[:, 0]"]
    
    MAP["MAPHead<br/>Attention pooling<br/>with learnable probe"]
    
    None["No Pooling<br/>return full sequence"]
    
    HeadInput["head_input<br/>[batch, width]"]
    
    Encoded --> PoolType
    PoolType -->|gap| GAP
    PoolType -->|tok| Tok
    PoolType -->|0| Zero
    PoolType -->|map| MAP
    PoolType -->|none| None
    
    GAP --> HeadInput
    Tok --> HeadInput
    Zero --> HeadInput
    MAP --> HeadInput
```

**Pooling Strategy Selection**

Sources: [big_vision/models/vit.py:242-256](), [big_vision/models/vit.py:163-183]()

## Transformer Encoder

The `Encoder` class implements the transformer encoder with two execution modes:

### Python Loop Mode (Default)

Each encoder block is a separate module with unique parameters:
- Easier to debug and inspect
- Clear module hierarchy in checkpoints
- Used by default

### Scan Mode (`scan=True`)

All encoder blocks share the same parameter structure, stacked along a new dimension:
- More memory efficient with `nn.remat`
- Faster compilation
- Requires checkpoint conversion with `pyloop_to_scan()` or `scan_to_pyloop()`

```mermaid
graph LR
    subgraph "Python Loop Mode"
        Input1["Input<br/>[batch, len, width]"]
        Block0["encoderblock_0<br/>Encoder1DBlock"]
        Block1["encoderblock_1<br/>Encoder1DBlock"]
        BlockN["encoderblock_N<br/>Encoder1DBlock"]
        Output1["Output"]
        
        Input1 --> Block0
        Block0 --> Block1
        Block1 -->|...| BlockN
        BlockN --> Output1
    end
    
    subgraph "Scan Mode"
        Input2["Input<br/>[batch, len, width]"]
        ScanBlock["nn.scan(<br/>Encoder1DBlock,<br/>length=depth)"]
        Remat["nn.remat<br/>for memory efficiency"]
        Output2["Output"]
        
        Input2 --> Remat
        Remat --> ScanBlock
        ScanBlock --> Output2
    end
    
    Convert["pyloop_to_scan()<br/>scan_to_pyloop()"]
    
    Output1 -.->|checkpoint conversion| Convert
    Convert -.-> Input2
```

**Encoder Execution Modes**

Sources: [big_vision/models/vit.py:115-160](), [big_vision/models/vit.py:363-405]()

### Encoder Block Structure

Each `Encoder1DBlock` consists of:
1. Layer normalization
2. Multi-head self-attention (MHSA)
3. Residual connection
4. Layer normalization
5. MLP block (two dense layers with GELU)
6. Residual connection

The block returns both the output and a dictionary of intermediate activations for debugging/analysis.

Sources: [big_vision/models/vit.py:81-112]()

## Checkpoint Loading and Compatibility

The `load()` function provides sophisticated checkpoint loading with backward compatibility and flexible initialization:

```mermaid
graph TB
    LoadFunc["load(init_params, init_file,<br/>model_cfg, dont_load)"]
    
    Vanity["Check VANITY_NAMES<br/>mapping"]
    
    LoadParams["utils.load_params(init_file)"]
    
    FixOld["fix_old_checkpoints(params)"]
    
    subgraph "Compatibility Fixes"
        OldPosEmb["Move pos_embedding<br/>from Transformer"]
        ClsPosEmb["Split cls+posemb<br/>if combined"]
        MAPInline["Extract inlined<br/>MAPHead params"]
    end
    
    ScanCheck{"Model uses scan?"}
    
    PyToScan["pyloop_to_scan(params)"]
    ScanToPy["scan_to_pyloop(params)"]
    
    Merge["common.merge_params()<br/>Respect dont_load"]
    
    ResampleCheck{"Different resolution?"}
    
    Resample["resample_posemb()"]
    
    Return["Return restored_params"]
    
    LoadFunc --> Vanity
    Vanity --> LoadParams
    LoadParams --> FixOld
    FixOld --> OldPosEmb
    OldPosEmb --> ClsPosEmb
    ClsPosEmb --> MAPInline
    MAPInline --> ScanCheck
    
    ScanCheck -->|scan but not in ckpt| PyToScan
    ScanCheck -->|not scan but in ckpt| ScanToPy
    ScanCheck -->|match| Merge
    PyToScan --> Merge
    ScanToPy --> Merge
    
    Merge --> ResampleCheck
    ResampleCheck -->|yes| Resample
    ResampleCheck -->|no| Return
    Resample --> Return
```

**Checkpoint Loading Pipeline**

### Backward Compatibility Features

1. **Old Positional Embedding Location**: Moves `pos_embedding` from `Transformer` module to root level
2. **Combined CLS+PosEmb**: Splits old checkpoints where CLS token position embedding was part of the positional embedding array
3. **Inlined MAP Head**: Extracts MAP head parameters that were stored at module root in early ViT-G checkpoints
4. **Pre-Linen Checkpoints**: Converts very old Flax checkpoints using `convert_pre_linen()`

### Selective Parameter Loading

The `dont_load` parameter accepts patterns to exclude from loading:
- Useful for transfer learning (e.g., `dont_load=["head/*"]`)
- Allows mixing pretrained and random initialization
- Merged via `common.merge_params()`

Sources: [big_vision/models/vit.py:408-433](), [big_vision/models/vit.py:324-360]()

## Pretrained Model Zoo

The `VANITY_NAMES` dictionary provides friendly names for pretrained checkpoints stored in Google Cloud Storage:

### Available Checkpoint Collections

| Collection | Description | Variants | Source Paper |
|------------|-------------|----------|--------------|
| **howto-i21k-*** | ImageNet-21k pretrained with augmentation and regularization | Ti/16, S/32, S/16, B/32, B/16, B/8, L/16 | [How to train your ViT?](https://arxiv.org/abs/2106.10270) |
| **i1k-s16-*** | Plain ViT-S/16 baselines on ImageNet-1k | 90ep, 150ep, 300ep | [Better plain ViT baselines](https://arxiv.org/abs/2205.01580) |
| **deit3_*** | DeiT-3 models (converted from PyTorch) | S/B/L at 224/384, 1k/21k | [DeiT-3](https://github.com/facebookresearch/deit) |
| **SigLIP*** | Vision encoders from SigLIP image-text models | B/16, L/16, So400m/14 at multiple resolutions | [SigLIP paper](https://arxiv.org/abs/2303.15343) |
| **SigLIP2*** | Enhanced SigLIP 2 vision encoders | B/16, B/32, L/16, So400m/14, So400m/16, g-opt/16 | [SigLIP 2 paper](https://arxiv.org/abs/2502.14786) |

### Usage Example

Checkpoints can be referenced by friendly name in configurations:

```python
# In a configuration file
config.model_init = "howto-i21k-B/16"  # Resolves to gs://vit_models/augreg/...
config.model_init = "SigLIP2 B/16 256"  # Resolves to gs://big_vision/siglip2/...
```

The `:img` suffix extracts only the image encoder from two-tower models:

```python
"SigLIP B/16 224": "gs://big_vision/siglip/webli_en_b16_224_63724782.npz:img"
```

Sources: [big_vision/models/vit.py:436-502]()

## Model Outputs

The `_Model.__call__()` method returns a tuple `(x, out)` where:

- `x`: Primary output (logits or pooled representation)
- `out`: Dictionary of intermediate outputs for analysis and debugging

### Output Dictionary Contents

| Key | Shape | Description |
|-----|-------|-------------|
| `"stem"` | `[batch, h, w, width]` | Patch embeddings before reshaping |
| `"with_posemb"` | `[batch, num_patches, width]` | After adding positional embeddings |
| `"encoder"` | dict | All encoder block outputs |
| `"encoder/block{N:02d}"` | dict | Outputs from specific encoder block |
| `"encoded"` | `[batch, seq_len, width]` | Final encoder output |
| `"head_input"` | `[batch, width]` | After pooling |
| `"pre_logits"` | `[batch, width or rep_size]` | Before classification head |
| `"pre_logits_2d"` | `[batch, h, w, width or rep_size]` | 2D representation (for dense tasks) |
| `"logits"` | `[batch, num_classes]` | Classification logits (if num_classes set) |
| `"logits_2d"` | `[batch, h, w, num_classes]` | 2D logits (for dense tasks) |

This rich output dictionary enables:
- Feature extraction at different depths
- Analysis of attention patterns
- Dense prediction tasks
- Transfer learning at various levels

Sources: [big_vision/models/vit.py:206-276]()

## Integration with Training System

```mermaid
graph TB
    Config["Configuration<br/>config.model_name = 'vit'<br/>config.model.variant = 'B/16'"]
    
    Factory["Model Factory<br/>models.{model_name}.Model()"]
    
    InitParams["Initialize Parameters<br/>init_fn = jax.jit(model.init)"]
    
    LoadCkpt["Load Checkpoint<br/>model.load(init_params,<br/>model_init, model_cfg,<br/>dont_load)"]
    
    TrainStep["Training Step<br/>update_fn(params, batch)"]
    
    Eval["Evaluation<br/>predict_fn(params, batch)"]
    
    Config --> Factory
    Factory --> InitParams
    InitParams --> LoadCkpt
    LoadCkpt --> TrainStep
    LoadCkpt --> Eval
    
    subgraph "Model Usage"
        TrainStep
        Eval
    end
```

**ViT in Training Pipeline**

The ViT model integrates with the training system through:

1. **Configuration**: Model variant and hyperparameters specified in config files (see [Configuration System](#2.2))
2. **Factory Pattern**: `Model()` function instantiates the model with decoded variant parameters
3. **Initialization**: JAX transforms create initialized parameter pytree
4. **Checkpoint Loading**: `load()` function handles pretrained weights with compatibility fixes
5. **Training/Evaluation**: Model is JIT-compiled and called in training loops

Sources: [big_vision/models/vit.py:279-281](), [README.md:287-294]()

## Advanced Features

### Representation Size

The `rep_size` parameter adds a bottleneck layer before the classification head:

- `rep_size=True`: Uses `width` as bottleneck size
- `rep_size=int`: Uses specified size
- Applies `tanh` activation
- Useful for few-shot learning and transfer learning

### Stochastic Depth

Controlled via the `dropout` parameter, applies dropout to:
- Residual connections after attention
- Residual connections after MLP
- Input embeddings

### Mixed Precision

The `dtype_mm` parameter controls computation dtype:
- `"float32"`: Full precision (default)
- `"bfloat16"`: Mixed precision for memory efficiency
- Applied to `nn.Dense` and `nn.MultiHeadDotProductAttention` operations

### Distributed Training

Logical axis constraints enable automatic sharding (see [Sharding and Distributed Training](#2.7)):
- `("act_batch", "act_len", "act_emb")` - annotates activation dimensions
- Enables FSDP and other sharding strategies
- Applied via `nn.with_logical_constraint()`

Sources: [big_vision/models/vit.py:259-265](), [big_vision/models/vit.py:73-74](), [big_vision/models/vit.py:86](), [big_vision/models/vit.py:91-111]()

---

