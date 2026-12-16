<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



SAM2 (Segment Anything Model 2) is a foundation model for promptable visual segmentation designed to work with both images and videos. This document provides a high-level introduction to the SAM2 system architecture, its core components, and its capabilities.

For detailed installation instructions, see [Installation](#2). For usage guides, see [Using SAM2 for Image Segmentation](#5) and [Using SAM2 for Video Segmentation](#6).

## Purpose and Scope

SAM2 extends the original Segment Anything Model with video segmentation capabilities while maintaining all the original image segmentation functionality. The system uses a transformer architecture with streaming memory for real-time video processing. Key innovations include:

- Treating images as single-frame videos for architectural consistency
- Memory-augmented design for tracking objects in videos
- Multiple prompt types (points, boxes, masks) for flexible segmentation
- Various model sizes to accommodate different performance needs
- Real-time video processing with optimization options

Sources: [README.md:10-11]()

## System Architecture Overview

SAM2's architecture consists of several key components arranged in a hierarchical structure:

```mermaid
graph TD
    subgraph "Core Components"
        SAM2Base["SAM2Base"] --> SAM2ImagePredictor["SAM2ImagePredictor"]
        SAM2Base --> SAM2VideoPredictor["SAM2VideoPredictor"]
        SAM2VideoPredictor --> SAM2VideoPredictorVOS["SAM2VideoPredictorVOS"]
        SAM2ImagePredictor --> SAM2AutomaticMaskGenerator["SAM2AutomaticMaskGenerator"]
    end
    
    subgraph "Model Building"
        build_sam2["build_sam2()"] --> SAM2Base
        build_sam2_video_predictor["build_sam2_video_predictor()"] --> SAM2VideoPredictor
        build_sam2_video_predictor --> SAM2VideoPredictorVOS
    end
    
    subgraph "Loading Methods"
        local_ckpt["Local Checkpoint"] --> build_sam2
        local_ckpt --> build_sam2_video_predictor
        hf_models["Hugging Face Models"] --> from_pretrained["from_pretrained()"]
        from_pretrained --> SAM2ImagePredictor
        from_pretrained --> SAM2VideoPredictor
    end
```

Sources: [README.md:32-39](), [README.md:124-158]()

## Core Components and Functionality

The system is built around these main components:

| Component | Purpose | Typical Usage |
|-----------|---------|---------------|
| **SAM2Base** | The foundational model containing image encoder, memory systems, and decoders | Not used directly by end users |
| **SAM2ImagePredictor** | Interface for image segmentation tasks | Static image segmentation with various prompts |
| **SAM2VideoPredictor** | Interface for video segmentation and tracking | Multi-object tracking with memory-based propagation |
| **SAM2VideoPredictorVOS** | Optimized video predictor with `torch.compile` support | Performance-critical video applications |
| **SAM2AutomaticMaskGenerator** | Unsupervised segmentation generator | Automatic segmentation without user prompts |

Sources: [README.md:76-93](), [README.md:101-122]()

## Data Flow in SAM2

```mermaid
flowchart LR
    subgraph "Image Segmentation Flow"
        direction LR
        img["Input Image"] --> img_transform["Transform Image"]
        img_transform --> img_embed["Compute Image Embedding"]
        img_embed --> add_prompts["Add Prompts (Points/Box/Mask)"]
        add_prompts --> generate_masks["Generate Masks"]
        generate_masks --> output_masks["Output Segmentation Masks"]
    end
    
    subgraph "Video Segmentation Flow"
        direction LR
        vid["Input Video"] --> init_state["Initialize State"]
        init_state --> add_vid_prompts["Add Prompts on Key Frame"]
        add_vid_prompts --> mem_encode["Memory Encoding"]
        mem_encode --> propagate["Propagate Through Video"]
        propagate --> tracked_masks["Output Tracked Masks"]
    end
```

Sources: [README.md:76-93](), [README.md:101-122]()

## Model Variants

SAM2 comes in multiple model sizes to accommodate different performance and resource constraints:

| Model | Parameters | Speed (FPS) | Use Case |
|-------|------------|-------------|----------|
| **Tiny** | 38.9M | ~91 | Resource-constrained environments, mobile applications |
| **Small** | 46M | ~85 | Balanced performance for standard applications |
| **Base-Plus** | 80.8M | ~64 | Higher accuracy with reasonable speed |
| **Large** | 224.4M | ~40 | Maximum accuracy for demanding applications |

Sources: [README.md:162-171]()

## Implementation and Code Structure

The SAM2 codebase is organized around several key classes that implement the architecture described above:

```mermaid
classDiagram
    class SAM2Base {
        +image_encoder
        +memory_attention
        +memory_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
        +forward_image()
        +track_step()
    }
    
    class SAM2ImagePredictor {
        +SAM2Base model
        +set_image()
        +predict()
    }
    
    class SAM2VideoPredictor {
        +SAM2Base model
        +init_state()
        +add_new_points_or_box()
        +add_new_mask()
        +propagate_in_video()
    }
    
    class SAM2VideoPredictorVOS {
        +_compile_all_components()
    }
    
    class SAM2AutomaticMaskGenerator {
        +SAM2Base model
        +generate()
    }
    
    SAM2Base <|-- SAM2ImagePredictor : uses
    SAM2Base <|-- SAM2VideoPredictor : uses
    SAM2VideoPredictor <|-- SAM2VideoPredictorVOS : extends
    SAM2ImagePredictor <|-- SAM2AutomaticMaskGenerator : extends
```

Sources: [README.md:76-93](), [README.md:101-122]()

## Usage Patterns

### Image Segmentation

```python
# Basic image segmentation workflow
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(your_image)
    masks, _, _ = predictor.predict(input_prompts)
```

Sources: [README.md:76-93]()

### Video Segmentation

```python
# Basic video segmentation workflow
import torch
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint)

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(your_video)
    
    # Add prompts (points or box)
    frame_idx, object_ids, masks = predictor.add_new_points_or_box(state, your_prompts)
    
    # Propagate through video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process masks for each frame
        pass
```

Sources: [README.md:101-122]()

## Key Features

1. **Unified Architecture**: Single framework handling both images and videos
2. **Flexible Prompting**: Supports point, box, and mask prompts for guided segmentation
3. **Multi-object Tracking**: Tracks multiple objects simultaneously through video frames
4. **Performance Optimization**: Supports `torch.compile` for accelerated video processing
5. **Model Sizes**: Multiple checkpoints to accommodate different computational requirements
6. **Hugging Face Integration**: Native support for loading models from Hugging Face Hub

Sources: [README.md:10-11](), [README.md:76-93](), [README.md:101-122](), [README.md:124-158]()

## Recent Updates

The latest version (SAM 2.1) includes:
- Improved model checkpoints with better performance
- Full model compilation for significant VOS (Video Object Segmentation) speedup
- Updated `SAM2VideoPredictor` with independent per-object inference
- Support for multi-object tracking and adding new objects after tracking starts

Sources: [README.md:15-28]()

---

