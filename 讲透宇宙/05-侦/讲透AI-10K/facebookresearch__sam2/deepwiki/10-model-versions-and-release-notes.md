<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 10 Model Versions and Release Notes · fetched 2026-11-19 -->

# Model Versions and Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Segment Anything Model 2 (SAM2) versions, their release timeline, specific features, and performance characteristics. It serves as a reference for understanding the evolution of the SAM2 model family and guides users in selecting the appropriate model variant for their needs. For information about model architecture, see [Core Architecture](#3).

## Release Timeline

```mermaid
timeline
    title "SAM2 Release Timeline"
    section 2024
        July 29 : "Initial SAM2 Release" : "First public release of SAM2 models"
        September 30 : "SAM2.1 Developer Suite" : "Improved checkpoints, training code, web demo"
        December 11 : "Video Optimization Update" : "Full model compilation for VOS speedup, improved multi-object tracking"
```

Sources: [README.md:15-21](), [RELEASE_NOTES.md:1-28]()

## Model Variants Overview

SAM2 is available in four size variants, each offering different tradeoffs between performance and computational requirements. The model variants follow a progression from smallest to largest:

```mermaid
graph LR
    subgraph "SAM2 Model Variants"
        Tiny["Tiny\n(38.9M parameters)"] --> Small["Small\n(46M parameters)"]
        Small --> BasePlus["Base Plus\n(80.8M parameters)"]
        BasePlus --> Large["Large\n(224.4M parameters)"]
    end
    
    subgraph "Performance Tradeoffs"
        Speed["Speed"] -.-> Tiny
        Accuracy["Accuracy"] -.-> Large
    end
```

Sources: [README.md:164-182]()

### Model Characteristics

All model variants share the same architecture but differ in parameter count and performance:

| Model       | Parameter Count | Description                                               |
|-------------|----------------|-----------------------------------------------------------|
| Tiny        | 38.9M          | Fastest variant, suitable for resource-constrained environments |
| Small       | 46M            | Balanced performance with modest resource requirements     |
| Base Plus   | 80.8M          | Enhanced capabilities with moderate resource requirements  |
| Large       | 224.4M         | Highest accuracy, requires more computational resources    |

Sources: [README.md:164-182]()

## SAM2.1 Release (September 2024)

The SAM2.1 release introduced significant improvements to the model's performance across all variants. Released on September 30, 2024, this update included:

1. Improved model checkpoints with better performance on benchmark datasets
2. Training and fine-tuning code release
3. Web demo code (frontend + backend) release

### SAM2.1 Checkpoint Performance

```mermaid
graph TD
    subgraph "SAM2.1 Models and Checkpoints"
        Tiny["sam2.1_hiera_tiny\nconfig: sam2.1_hiera_t.yaml\n38.9M params"]
        Small["sam2.1_hiera_small\nconfig: sam2.1_hiera_s.yaml\n46M params"]
        BasePlus["sam2.1_hiera_base_plus\nconfig: sam2.1_hiera_b+.yaml\n80.8M params"]
        Large["sam2.1_hiera_large\nconfig: sam2.1_hiera_l.yaml\n224.4M params"]
    end
```

| Model                 | Speed (FPS) | SA-V test (J&F) | MOSE val (J&F) | LVOS v2 (J&F) |
|-----------------------|-------------|-----------------|----------------|---------------|
| sam2.1_hiera_tiny     | 91.2        | 76.5            | 71.8           | 77.3          |
| sam2.1_hiera_small    | 84.8        | 76.6            | 73.5           | 78.3          |
| sam2.1_hiera_base_plus| 64.1        | 78.2            | 73.7           | 78.2          |
| sam2.1_hiera_large    | 39.5        | 79.5            | 74.6           | 80.6          |

Sources: [README.md:164-171]()

## Original SAM2 Release (July 2024)

The initial SAM2 models were released on July 29, 2024. These models represented the first version of the Segment Anything Model 2, extending segmentation capabilities from images to videos.

### SAM2 Original Checkpoint Performance

| Model               | Speed (FPS) | SA-V test (J&F) | MOSE val (J&F) | LVOS v2 (J&F) |
|---------------------|-------------|-----------------|----------------|---------------|
| sam2_hiera_tiny     | 91.5        | 75.0            | 70.9           | 75.3          |
| sam2_hiera_small    | 85.6        | 74.9            | 71.5           | 76.4          |
| sam2_hiera_base_plus| 64.8        | 74.7            | 72.8           | 75.8          |
| sam2_hiera_large    | 39.7        | 76.0            | 74.6           | 79.8          |

Sources: [README.md:176-182]()

## December 2024 Update

Released on December 11, 2024, this update focused on performance optimization for video object segmentation (VOS) and improvements to the multi-object tracking capabilities.

### Video Optimization Features

```mermaid
flowchart TD
    subgraph "December 2024 Update Features"
        ModelCompile["Full Model Compilation\n(torch.compile)"]
        MultiObject["Independent Per-Object Inference"]
        TrackingRelaxation["Relaxed Multi-Object Tracking\nAssumptions"]
        NewObjects["Support for Adding Objects\nAfter Tracking Starts"]
    end
    
    subgraph "Implementation Details"
        VosOptimized["vos_optimized=True option in\nbuild_sam2_video_predictor()"]
        SAM2VideoPredictorVOS["SAM2VideoPredictorVOS class"]
        SAM2VideoPredictor["Updated SAM2VideoPredictor class"]
        PyTorch["Requires PyTorch 2.5.1+"]
    end
    
    ModelCompile --> VosOptimized
    ModelCompile --> SAM2VideoPredictorVOS
    ModelCompile --> PyTorch
    MultiObject --> SAM2VideoPredictor
    TrackingRelaxation --> SAM2VideoPredictor
    NewObjects --> SAM2VideoPredictor
```

Sources: [RELEASE_NOTES.md:3-13]()

Key features of this update include:

1. **Full Model Compilation**:
   - Enabled `torch.compile` for the entire SAM2 model for video processing
   - Activated via `vos_optimized=True` in `build_sam2_video_predictor`
   - Implemented in the new `SAM2VideoPredictorVOS` class
   - Requires PyTorch 2.5.1 or higher for full support

2. **Improved Multi-Object Tracking**:
   - Updated `SAM2VideoPredictor` to handle each object independently
   - Relaxed assumptions about non-prompted objects during tracking
   - Added support for adding new objects after tracking has started
   - Previous implementation preserved in `sam2_video_predictor_legacy.py`

Sources: [RELEASE_NOTES.md:3-13]()

## Performance Benchmarks

The table below shows the performance improvement between SAM2 (July 2024) and SAM2.1 (September 2024) across different benchmarks:

| Model Size | Version | SA-V test (J&F) Improvement | MOSE val (J&F) Improvement | LVOS v2 (J&F) Improvement |
|------------|---------|------------------------------|----------------------------|---------------------------|
| Tiny       | 2.0→2.1 | +1.5                         | +0.9                       | +2.0                      |
| Small      | 2.0→2.1 | +1.7                         | +2.0                       | +1.9                      |
| Base Plus  | 2.0→2.1 | +3.5                         | +0.9                       | +2.4                      |
| Large      | 2.0→2.1 | +3.5                         | 0                          | +0.8                      |

Sources: [README.md:164-182]()

## Using Specific Model Versions

### Loading SAM2.1 Models

```python
# From local files
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))

# From Hugging Face
from sam2.sam2_image_predictor import SAM2ImagePredictor
predictor = SAM2ImagePredictor.from_pretrained("facebook/sam2-hiera-large")
```

Sources: [README.md:55-140]()

### Enabling Video Optimization

To utilize the video optimization features from the December 2024 update:

```python
import torch
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
# Enable the optimized video predictor
predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)
```

Sources: [RELEASE_NOTES.md:5-9]()

## Migration Notes

When upgrading between versions:

1. **SAM2 to SAM2.1**:
   - Uninstall previous version: `pip uninstall SAM-2`
   - Pull latest code: `git pull`
   - Reinstall following standard installation instructions
   - Update checkpoint paths to use the SAM2.1 checkpoints

2. **Pre-December 2024 to December 2024 Update**:
   - Update to PyTorch 2.5.1 or higher for full support
   - Review multi-object tracking code if using custom implementations
   - Note that the previous multi-object tracking behavior is preserved in `sam2_video_predictor_legacy.py`

Sources: [README.md:25-27](), [RELEASE_NOTES.md:3-13]()