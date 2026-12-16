<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/radial-attention · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the Radial Attention system, a sparse attention mechanism designed to accelerate video diffusion models with O(n log n) computational complexity. This page covers the system's purpose, key benefits, supported models, and overall architecture.

For detailed information about the core attention mechanism and sparsity patterns, see [Core Radial Attention System](#2). For specific model integration details, see [Model Integrations](#3). For usage instructions, see [Usage and Inference](#4).

## What is Radial Attention

Radial Attention is a sparse attention mechanism that reduces the computational complexity of attention from O(n²) to O(n log n) for video diffusion models. It implements physics-inspired sparsity patterns based on spatiotemporal energy decay, where attention density decreases exponentially with temporal distance between tokens.

The system works by replacing dense attention layers in pre-trained video diffusion models with sparse attention processors that enforce static attention masks. These masks maintain full attention density in the central temporal band while progressively reducing density in outer bands, creating a radial pattern that preserves video quality while dramatically reducing computational requirements.

**Sources:** [README.md:1-120]()

## Key Benefits and Performance

Radial Attention delivers significant performance improvements across multiple dimensions:

| Metric | Improvement | Context |
|--------|-------------|---------|
| Computational Complexity | O(n²) → O(n log n) | Fundamental algorithmic improvement |
| Inference Speedup | 1.8× - 3.7× | Depends on video length and model |
| Memory Savings | Up to 4.6× | For long video generation |
| Cost Reduction | Up to 4.4× | Training/tuning costs |
| Video Length Extension | 4× longer videos | With LoRA tuning |
| Attention Computation | 9× reduction | For 500-frame 720p video |

The system maintains comparable video quality to dense attention while enabling generation of significantly longer videos that would otherwise be computationally prohibitive.

**Sources:** [README.md:33-48]()

## Supported Models

Radial Attention currently supports the following video diffusion models:

### Currently Supported
- **Wan2.1-14B**: Full integration with sparse attention processors and transformers
- **HunyuanVideo**: Complete support including LoRA compatibility for length extension

### Future Support
- **Mochi-1**: Planned integration (open-source roadmap item)

Each supported model has dedicated integration modules that replace the original dense attention mechanisms with radial attention processors while preserving the model's existing functionality and compatibility with extensions like LoRA.

**Sources:** [README.md:5, 95-100]()

## System Architecture

The following diagram shows the high-level architecture of the Radial Attention system, mapping natural language concepts to actual code entities:

### Core System Components

```mermaid
graph TB
    subgraph "radial_attn/"
        RADIAL_CORE["RadialAttention Function<br/>radial_attn/attn_mask.py"]
        MASK_MAP["MaskMap Class<br/>radial_attn/attn_mask.py"]
        UTILS["Utility Functions<br/>radial_attn/utils.py"]
    end
    
    subgraph "Model-Specific Processors"
        HV_PROC["HunyuanVideoAttnSparseProcessor2_0<br/>hunyuan_video_sparse/attention_processor.py"]
        WAN_PROC["WanSparseAttnProcessor2_0<br/>wan_sparse/attention_processor.py"]
    end
    
    subgraph "Sparse Transformers"
        HV_TRANS["HunyuanVideoSparseTransformer3DModel<br/>hunyuan_video_sparse/transformer_3d.py"]
        WAN_TRANS["WanSparseTransformer3DModel<br/>wan_sparse/transformer_3d.py"]
    end
    
    subgraph "Inference Scripts"
        HV_INF["hunyuan_t2v_inference.py"]
        WAN_INF["wan_t2v_inference.py"]
        HV_SHELL["scripts/hunyuan_t2v_inference.sh"]
        WAN_SHELL["scripts/wan_t2v_inference.sh"]
    end
    
    subgraph "External Dependencies"
        FLASHINFER["FlashInfer Integration<br/>Block-Sparse Attention"]
        DIFFUSERS["Diffusers Pipeline<br/>replace_*_attention functions"]
    end
    
    RADIAL_CORE --> MASK_MAP
    MASK_MAP --> HV_PROC
    MASK_MAP --> WAN_PROC
    
    HV_PROC --> HV_TRANS
    WAN_PROC --> WAN_TRANS
    
    HV_TRANS --> HV_INF
    WAN_TRANS --> WAN_INF
    
    HV_INF --> HV_SHELL
    WAN_INF --> WAN_SHELL
    
    FLASHINFER --> MASK_MAP
    DIFFUSERS --> HV_PROC
    DIFFUSERS --> WAN_PROC
```

**Sources:** [README.md:1-120]()

### Integration Pattern

The following diagram illustrates how Radial Attention integrates with pre-trained models through dynamic attention replacement:

```mermaid
graph LR
    subgraph "Pre-trained Models"
        PTM_HV["HunyuanVideo<br/>Dense Attention Layers"]
        PTM_WAN["Wan2.1-14B<br/>Dense Attention Layers"]
    end
    
    subgraph "Replacement Functions"
        REPLACE_HV["replace_hunyuan_video_attention<br/>hunyuan_video_sparse/inference.py"]
        REPLACE_WAN["replace_wan_attention<br/>wan_sparse/inference.py"]
    end
    
    subgraph "Sparse Components"
        SPARSE_PROC["Sparse Attention Processors<br/>*SparseAttnProcessor2_0"]
        MASK_GEN["Attention Mask Generation<br/>RadialAttention function"]
        BLOCK_SPARSE["Block-Sparse Implementation<br/>FlashInfer backend"]
    end
    
    subgraph "Modified Models"
        MOD_HV["HunyuanVideo + Radial Attention<br/>O(n log n) complexity"]
        MOD_WAN["Wan2.1-14B + Radial Attention<br/>O(n log n) complexity"]
    end
    
    PTM_HV --> REPLACE_HV
    PTM_WAN --> REPLACE_WAN
    
    REPLACE_HV --> SPARSE_PROC
    REPLACE_WAN --> SPARSE_PROC
    
    SPARSE_PROC --> MASK_GEN
    MASK_GEN --> BLOCK_SPARSE
    
    BLOCK_SPARSE --> MOD_HV
    BLOCK_SPARSE --> MOD_WAN
```

**Sources:** [README.md:18-30]()

## How Radial Attention Works

Radial Attention implements a sparse attention pattern based on spatiotemporal energy decay principles:

1. **Temporal Distance Bands**: The attention map is divided into `2⌈log₂(max(f,2))⌉ - 1` bands based on temporal distance between tokens
2. **Exponential Density Decay**: Central band has full compute density, with each outer band having half the density of the previous band
3. **Diagonal Width Doubling**: Each band (except ±1) doubles the diagonal width of its predecessor
4. **Attention Sink**: Special attention pattern for enhanced performance
5. **Block-Sparse Implementation**: Efficient computation using FlashInfer backend

The system generates static attention masks during initialization and caches them using the `MaskMap` class for efficient reuse across inference steps.

**Sources:** [README.md:23-30]()

## Configuration and Usage

The system supports several key configuration parameters:

- `pattern`: Set to `'radial'` to enable sparse attention (vs `'dense'` for original behavior)
- `decay_factor`: Controls the exponential decay rate of attention density
- `dense_layers`: Specifies which layers remain dense
- `dense_timesteps`: Defines timesteps that use dense attention
- `sparsity_type`: Determines the specific sparsity pattern variant

These parameters can be configured through the inference scripts or shell scripts, allowing fine-tuning of the sparsity-performance tradeoff for specific use cases.

**Sources:** [README.md:77-94]()

---

