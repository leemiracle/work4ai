<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 11 Version History and Updates · fetched 2026-11-12 -->

# Version History and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/changelog_v1.5.md
- docs/changelog_v1.6.md
- docs/syncnet_arch.md
- latentsync/models/stable_syncnet.py
- train_unet.sh

</details>



This document provides a comprehensive overview of LatentSync version history, documenting major releases, feature additions, performance improvements, and architectural changes across different versions of the system.

For information about the current system architecture and components, see [System Architecture](#2). For training procedures specific to each version, refer to [Training](#5).

## Version Overview

LatentSync has evolved through several major versions, each addressing specific performance issues and adding new capabilities:

| Version | Release Focus | Key Improvements | Resolution Support |
|---------|---------------|------------------|-------------------|
| 1.0 | Initial release | Basic lip-sync functionality | 256×256 |
| 1.5 | Temporal consistency & efficiency | Temporal layers, Chinese video support, VRAM optimization | 256×256 |
| 1.6 | Visual quality | High-resolution training, improved detail | 512×512 |

## Version 1.5 - Temporal Consistency and Efficiency

### Major Features

**Temporal Layer Integration**
Version 1.5 introduced properly implemented temporal layers to address temporal consistency issues. The previous version had a bug in the temporal layer implementation that was incorrectly blamed on the temporal layer concept itself.

**Chinese Video Support** 
Added Chinese language video data to the training dataset to improve performance on Chinese content, addressing numerous user reports of poor performance on Chinese videos.

**VRAM Optimization**
Reduced stage2 training VRAM requirements from >32GB to 20GB through multiple optimizations:

- Gradient checkpointing implementation in core components
- Replacement of xFormers with PyTorch native FlashAttention-2
- CUDA cache clearing after checkpoint loading
- Selective training of only temporal layer and audio cross-attention layer in stage2

### Technical Implementation

#### Gradient Checkpointing Integration

The `StableSyncNet` model was updated to support gradient checkpointing:

```python
class StableSyncNet(nn.Module):
    def __init__(self, config, gradient_checkpointing=False):
        super().__init__()
        self.audio_encoder = DownEncoder2D(
            # ... config parameters
            gradient_checkpointing=gradient_checkpointing,
        )
        self.visual_encoder = DownEncoder2D(
            # ... config parameters  
            gradient_checkpointing=gradient_checkpointing,
        )
```

#### Dependency Optimization

```mermaid
graph TD
    V14["LatentSync 1.4"] --> V15["LatentSync 1.5"]
    
    subgraph "Removed Dependencies"
        XFORMERS["xFormers"] 
        TRITON["Triton"]
    end
    
    subgraph "Added Dependencies"
        FLASH2["PyTorch FlashAttention-2"]
        DIFFUSERS_32["diffusers 0.32.2"]
    end
    
    V14 --> XFORMERS
    V14 --> TRITON
    V15 --> FLASH2
    V15 --> DIFFUSERS_32
    
    subgraph "Training Efficiency"
        VRAM_OLD["32GB+ VRAM Required"]
        VRAM_NEW["20GB VRAM Required"]
        RTX3090["RTX 3090 Compatible"]
    end
    
    V14 --> VRAM_OLD
    V15 --> VRAM_NEW
    V15 --> RTX3090
```

### Training Pipeline Changes

The stage2 training configuration was optimized with `configs/unet/stage2_efficient.yaml`:

```mermaid
graph TB
    subgraph "Stage 2 Training Evolution"
        FULL_PARAM["Full Parameter Fine-tuning<br/>(v1.4)"]
        SELECTIVE["Selective Training<br/>(v1.5)"]
        
        FULL_PARAM --> SELECTIVE
    end
    
    subgraph "Trainable Components v1.5"
        TEMPORAL["Temporal Layer"]
        AUDIO_CROSS["Audio Cross-Attention Layer"]
    end
    
    subgraph "Memory Optimizations"
        GRAD_CHECK["Gradient Checkpointing<br/>UNet, VAE, SyncNet, VideoMAE"]
        CUDA_CLEAR["CUDA Cache Clearing"]
        FLASH_ATTN["FlashAttention-2"]
    end
    
    SELECTIVE --> TEMPORAL
    SELECTIVE --> AUDIO_CROSS
    SELECTIVE --> GRAD_CHECK
    SELECTIVE --> CUDA_CLEAR
    SELECTIVE --> FLASH_ATTN
```

Sources: [docs/changelog_v1.5.md:9-16](), [latentsync/models/stable_syncnet.py:29-37]()

## Version 1.6 - High Resolution Support

### Resolution Upgrade

Version 1.6 addressed the blurry teeth and lips issue reported by users by upgrading the training dataset to 512×512 resolution videos. This was achieved without any changes to the model architecture or training strategy.

### Compatibility and Migration

The codebase maintains full compatibility between versions 1.5 and 1.6:

| Component | Version 1.5 | Version 1.6 | Migration Required |
|-----------|-------------|-------------|-------------------|
| Model Architecture | Unchanged | Unchanged | No |
| Training Strategy | Unchanged | Unchanged | No |
| Configuration | `resolution: 256` | `resolution: 512` | Yes |
| Checkpoints | v1.5 weights | v1.6 weights | Yes |

### Version Selection Process

```mermaid
graph TD
    INPUT["Input Requirements"] --> RESOLUTION_CHECK{Required Resolution?}
    
    RESOLUTION_CHECK -->|256x256| V15_PATH["Use LatentSync 1.5"]
    RESOLUTION_CHECK -->|512x512| V16_PATH["Use LatentSync 1.6"]
    
    V15_PATH --> V15_CONFIG["Load v1.5 checkpoint<br/>Set resolution: 256"]
    V16_PATH --> V16_CONFIG["Load v1.6 checkpoint<br/>Set resolution: 512"]
    
    V15_CONFIG --> INFERENCE["Run Inference"]
    V16_CONFIG --> INFERENCE
    
    subgraph "Configuration Files"
        UNET_CONFIG["configs/unet/stage2*.yaml"]
        RESOLUTION_PARAM["resolution parameter"]
    end
    
    V15_CONFIG --> UNET_CONFIG
    V16_CONFIG --> UNET_CONFIG
    UNET_CONFIG --> RESOLUTION_PARAM
```

Sources: [docs/changelog_v1.6.md:3-6]()

## Training Configuration Evolution

### Stage-based Training Evolution

```mermaid
graph TD
    subgraph "Training Stages Across Versions"
        STAGE1["Stage 1: Basic UNet Training"]
        STAGE2_V14["Stage 2 v1.4<br/>Full Parameter Training"]
        STAGE2_V15["Stage 2 v1.5<br/>Selective Training"]
        STAGE2_V16["Stage 2 v1.6<br/>High Resolution"]
    end
    
    STAGE1 --> STAGE2_V14
    STAGE2_V14 --> STAGE2_V15
    STAGE2_V15 --> STAGE2_V16
    
    subgraph "Configuration Files"
        STAGE1_CONFIG["configs/unet/stage1_512.yaml"]
        STAGE2_CONFIG["configs/unet/stage2_efficient.yaml"]
    end
    
    STAGE1 --> STAGE1_CONFIG
    STAGE2_V15 --> STAGE2_CONFIG
    STAGE2_V16 --> STAGE2_CONFIG
    
    subgraph "Hardware Requirements"
        V14_HW["32GB+ VRAM"]
        V15_HW["20GB VRAM<br/>RTX 3090"]
        V16_HW["20GB VRAM<br/>RTX 3090"]
    end
    
    STAGE2_V14 --> V14_HW
    STAGE2_V15 --> V15_HW
    STAGE2_V16 --> V16_HW
```

### Training Script Evolution

The training invocation has remained consistent across versions:

```bash
torchrun --nnodes=1 --nproc_per_node=1 --master_port=25679 -m scripts.train_unet \
    --unet_config_path "configs/unet/stage1_512.yaml"
```

Sources: [train_unet.sh:3-4](), [docs/changelog_v1.5.md:16]()

## Performance Improvements by Version

### Memory Usage Optimization

| Component | v1.4 | v1.5 | v1.6 |
|-----------|------|------|------|
| Stage2 Training VRAM | 32GB+ | 20GB | 20GB |
| Gradient Checkpointing | No | Yes | Yes |
| FlashAttention-2 | No | Yes | Yes |
| Selective Training | No | Yes | Yes |

### Quality Improvements

| Aspect | v1.4 | v1.5 | v1.6 |
|--------|------|------|------|
| Temporal Consistency | Limited | Improved | Improved |
| Chinese Video Support | Limited | Enhanced | Enhanced |
| Visual Detail | 256×256 | 256×256 | 512×512 |
| Lip/Teeth Clarity | Standard | Standard | Enhanced |

## Migration Guide

### From v1.5 to v1.6

1. **Update checkpoint path** in inference configuration
2. **Modify resolution parameter** in UNet config from 256 to 512
3. **No code changes required** - full backward compatibility maintained

### Hardware Requirements

All recent versions support training on RTX 3090 with 20GB VRAM when using the efficient stage2 configuration.

Sources: [docs/changelog_v1.5.md:1-22](), [docs/changelog_v1.6.md:1-6]()

## Future Version Considerations

The version history shows a clear progression toward efficiency and quality improvements while maintaining architectural compatibility. Future versions are likely to continue this pattern of optimization without breaking changes to the core pipeline structure.