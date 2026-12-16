<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/radial-attention · page 3 Model Integrations · fetched 2026-11-22 -->

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [radial_attn/models/hunyuan/inference.py](radial_attn/models/hunyuan/inference.py)
- [radial_attn/models/wan/inference.py](radial_attn/models/wan/inference.py)

</details>



This document describes how Radial Attention integrates with pre-trained video diffusion models through a plugin architecture that replaces dense attention mechanisms with sparse radial attention processors. The integration system supports HunyuanVideo and Wan models, with planned support for additional models.

For detailed implementation of specific model integrations, see [HunyuanVideo Integration](#3.1) and [WAN Model Integration](#3.2). For core radial attention mechanisms, see [Core Radial Attention System](#2).

## Integration Architecture Overview

The Radial Attention system uses a **replacement-based integration pattern** that dynamically substitutes attention processors in pre-trained models without requiring model architecture changes or retraining.

### Integration Pattern Flow

```mermaid
graph TD
    PretrainedModel["Pretrained Model Pipeline"]
    LoadModel["Load Model with Dense Attention"]
    ReplaceFunction["replace_*_attention()"]
    ConfigParams["Configuration Parameters"]
    MaskMapInit["MaskMap Initialization"]
    ProcessorReplacement["Attention Processor Replacement"]
    SparseTransformer["Sparse Transformer Forward Pass"]
    ModifiedModel["Modified Model with Radial Attention"]

    PretrainedModel --> LoadModel
    ConfigParams --> ReplaceFunction
    LoadModel --> ReplaceFunction
    ReplaceFunction --> MaskMapInit
    ReplaceFunction --> ProcessorReplacement
    ReplaceFunction --> SparseTransformer
    MaskMapInit --> ModifiedModel
    ProcessorReplacement --> ModifiedModel
    SparseTransformer --> ModifiedModel
```

Sources: [radial_attn/models/hunyuan/inference.py:7-47](), [radial_attn/models/wan/inference.py:7-41]()

### Common Integration Components

The integration system consists of several key components shared across model implementations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `MaskMap` | Manages attention mask generation and caching | Initialized with video dimensions |
| Attention Processor | Replaces dense attention with sparse radial attention | Model-specific: `HunyuanVideoAttnSparseProcessor2_0`, `WanSparseAttnProcessor2_0` |
| Sparse Transformer | Modifies forward pass for block-sparse attention | `replace_sparse_forward()` |
| Layer Indexing | Assigns layer indices for configuration | Iterates through transformer blocks |

Sources: [radial_attn/models/hunyuan/inference.py:21-26](), [radial_attn/models/wan/inference.py:22-27]()

## Replacement Function Pattern

Both HunyuanVideo and Wan integrations follow a consistent replacement pattern implemented through dedicated functions:

### Function Signature and Parameters

```mermaid
graph LR
    ReplaceFunction["replace_*_attention()"]
    Pipeline["pipe"]
    Dimensions["height, width, num_frames"]
    DenseConfig["dense_layers, dense_timesteps"]
    SparsityConfig["decay_factor, sparsity_type"]
    
    Pipeline --> ReplaceFunction
    Dimensions --> ReplaceFunction
    DenseConfig --> ReplaceFunction
    SparsityConfig --> ReplaceFunction
    
    ReplaceFunction --> TokenCalculation["Token Number Calculation"]
    ReplaceFunction --> MaskMapCreation["MaskMap Creation"]
    ReplaceFunction -->ProcessorConfig["Attention Processor Configuration"]
    ReplaceFunction --> LayerIteration["Layer Index Assignment"]
    ReplaceFunction --> AttentionReplacement["Attention Module Replacement"]
```

### Core Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `dense_layers` | `int` | Number of layers to keep dense | `0` |
| `dense_timesteps` | `int` | Number of timesteps to keep dense | `0` |
| `decay_factor` | `float` | Exponential decay factor for sparsity pattern | `1.0` |
| `sparsity_type` | `str` | Type of sparsity pattern | `"radial"` |

Sources: [radial_attn/models/hunyuan/inference.py:12-16](), [radial_attn/models/wan/inference.py:12-16]()

## Token Dimension Calculation

Each model integration includes model-specific logic for calculating video token dimensions based on VAE scaling factors and patch sizes:

### HunyuanVideo Token Calculation

```mermaid
graph TD
    InputFrames["num_frames"]
    VAEScale["pipe.vae_scale_factor_temporal"]
    PatchSize["pipe.transformer.config.patch_size"]
    SpatialScale["pipe.vae_scale_factor_spatial"]
    
    FrameCalc["num_frames = 1 + (num_frames - 1) // vae_scale_factor_temporal"]
    ModValue["mod_value = vae_scale_factor_spatial * patch_size"]
    FrameSize["frame_size = (height // mod_value) * (width // mod_value)"]
    
    InputFrames --> FrameCalc
    VAEScale --> FrameCalc
    PatchSize --> ModValue
    SpatialScale --> ModValue
    ModValue --> FrameSize
```

Sources: [radial_attn/models/hunyuan/inference.py:17-19]()

### Wan Token Calculation

```mermaid
graph TD
    InputFrames["num_frames"]
    VAETemporal["pipe.vae_scale_factor_temporal"]
    PatchTemp["pipe.transformer.config.patch_size[0]"]
    PatchSpatial["pipe.transformer.config.patch_size[1]"]
    VAESpatial["pipe.vae_scale_factor_spatial"]
    
    FrameCalc["num_frames = 1 + num_frames // (vae_scale_factor_temporal * patch_size[0])"]
    ModValue["mod_value = vae_scale_factor_spatial * patch_size[1]"]
    FrameSize["frame_size = (height // mod_value) * (width // mod_value)"]
    
    InputFrames --> FrameCalc
    VAETemporal --> FrameCalc
    PatchTemp --> FrameCalc
    PatchSpatial --> ModValue
    VAESpatial --> ModValue
    ModValue --> FrameSize
```

Sources: [radial_attn/models/wan/inference.py:18-20]()

## Attention Processor Replacement Process

The integration process iterates through transformer layers and replaces attention processors:

### Layer Indexing and Replacement

```mermaid
graph TD
    TransformerBlocks["pipe.transformer.transformer_blocks"]
    SingleBlocks["pipe.transformer.single_transformer_blocks"]
    LayerIteration["Layer Index Assignment"]
    AttentionSearch["Search for Attention Modules"]
    ProcessorReplacement["Set New Attention Processor"]
    
    TransformerBlocks --> LayerIteration
    SingleBlocks --> LayerIteration
    LayerIteration --> AttentionSearch
    AttentionSearch --> ProcessorCheck{"Has processor.layer_idx?"}
    ProcessorCheck -->|Yes| ProcessorReplacement
    ProcessorCheck -->|No| Skip["Skip Module"]
    
    ProcessorReplacement --> AttnModule["AttnModule(layer_idx)"]
```

The replacement process searches for `Attention` modules and assigns new processors based on layer indices:

**HunyuanVideo Layer Assignment:**
- `transformer_blocks`: layers 0-19
- `single_transformer_blocks`: layers 20+ (offset by 20)

**Wan Layer Assignment:**
- `blocks`: sequential layer numbering starting from 0

Sources: [radial_attn/models/hunyuan/inference.py:34-47](), [radial_attn/models/wan/inference.py:35-41]()

## Supported Model Matrix

| Model | Status | Attention Processor | Transformer Blocks | Integration Function |
|-------|--------|-------------------|-------------------|---------------------|
| HunyuanVideo | ✅ Supported | `HunyuanVideoAttnSparseProcessor2_0` | `transformer_blocks` + `single_transformer_blocks` | `replace_hunyuan_attention` |
| Wan2.1-14B | ✅ Supported | `WanSparseAttnProcessor2_0` | `blocks` | `replace_wan_attention` |
| Mochi-1 | 🚧 Planned | TBD | TBD | TBD |

Sources: [README.md:95-100](), [radial_attn/models/hunyuan/inference.py:3](), [radial_attn/models/wan/inference.py:3]()

## Integration Output and Logging

Both integration functions provide detailed logging of the replacement process:

```
Replacing {Model} attention with {sparsity_type} attention
video token num: {video_token_num}, num frames: {num_frames}
dense layers: {dense_layers}, dense timesteps: {dense_timesteps}, decay factor: {decay_factor}
```

This logging helps verify correct configuration and debug integration issues during model setup.

Sources: [radial_attn/models/hunyuan/inference.py:28-30](), [radial_attn/models/wan/inference.py:29-31]()

---

