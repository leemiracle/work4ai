<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/segment-anything · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/amg.py](scripts/amg.py)
- [segment_anything/build_sam.py](segment_anything/build_sam.py)

</details>



This document provides an overview of the main components that make up the Segment Anything Model (SAM) system. It describes the architecture, key classes, and how they interact to perform image segmentation tasks. For detailed information about how to use these components, see [Usage Examples](#4). For deployment options, see [Deployment](#5).

## System Architecture Overview

The Segment Anything Model consists of several core components that work together to enable flexible and powerful image segmentation. The system is designed to support both interactive segmentation with user prompts and automatic segmentation of all objects in an image.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Core SAM Model"
        Sam["Sam"] --> ImageEncoderViT["ImageEncoderViT"]
        Sam --> PromptEncoder["PromptEncoder"]
        Sam --> MaskDecoder["MaskDecoder"]
        MaskDecoder --> TwoWayTransformer["TwoWayTransformer"]
    end
    
    subgraph "High-Level Interfaces"
        SamPredictor["SamPredictor"] --> Sam
        SamAutomaticMaskGenerator["SamAutomaticMaskGenerator"] --> SamPredictor
    end
    
    subgraph "Model Building"
        ModelRegistry["sam_model_registry"] --> Sam
        BuildSam["build_sam functions"] --> Sam
    end
    
    subgraph "Input/Output"
        Image[/"Input Image"/] --> ResizeLongestSide["ResizeLongestSide"]
        ResizeLongestSide --> ImageEncoderViT
        Prompts[/"User Prompts (points, boxes, masks)"/] --> PromptEncoder
        MaskDecoder --> Masks[/"Segmentation Masks"/]
    end
```

Sources: [segment_anything/build_sam.py](), [README.md:21-55]()

## Data Flow

To better understand how these components work together, this diagram illustrates the data flow from input to output:

```mermaid
flowchart LR
    Image[/"Input Image"/] --> Resize["ResizeLongestSide"] 
    Resize --> ImgEncoder["ImageEncoderViT"]
    ImgEncoder --> ImgEmbed["Image Embeddings"]
    
    Prompts[/"User Prompts"/] --> PromptEnc["PromptEncoder"]
    PromptEnc --> PromptEmbed["Prompt Embeddings"]
    
    ImgEmbed --> MaskDec["MaskDecoder"]
    PromptEmbed --> MaskDec
    MaskDec --> |"Masks & IoU Predictions"| PostProc["Postprocessing"]
    PostProc --> FinalMasks[/"Final Masks"/]
```

Sources: [README.md:21-23]()

## Core Components Details

### Sam Class

The `Sam` class is the central component that integrates all other parts of the model. It orchestrates the flow of data through the system and handles preprocessing and postprocessing of images and masks.

```mermaid
classDiagram
    class Sam {
        +image_encoder: ImageEncoderViT
        +prompt_encoder: PromptEncoder
        +mask_decoder: MaskDecoder
        +pixel_mean: List[float]
        +pixel_std: List[float]
        +forward(images, prompts)
        +preprocess(images)
        +postprocess_masks(masks, input_size, original_size)
    }
```

Sources: [segment_anything/build_sam.py:66-101]()

### Image Encoder (ViT)

The image encoder uses a Vision Transformer (ViT) architecture to process input images and produce dense image embeddings. These embeddings capture the visual features needed for segmentation.

Key characteristics:
- Based on Vision Transformer architecture
- Processes the entire image at once
- Outputs embeddings with dimension matching the prompt encoder

```mermaid
classDiagram
    class ImageEncoderViT {
        +depth: int
        +embed_dim: int
        +img_size: int
        +patch_size: int
        +window_size: int
        +global_attn_indexes: List[int]
        +forward(x)
    }
```

Sources: [segment_anything/build_sam.py:67-80]()

### Prompt Encoder

The prompt encoder processes different types of user inputs (points, boxes, and masks) and converts them into embeddings that can be used by the mask decoder. It standardizes various input types into a consistent representation.

```mermaid
classDiagram
    class PromptEncoder {
        +embed_dim: int
        +image_embedding_size: Tuple[int, int]
        +input_image_size: Tuple[int, int]
        +mask_in_chans: int
        +forward(points, boxes, masks)
    }
```

Sources: [segment_anything/build_sam.py:81-86]()

### Mask Decoder

The mask decoder takes the image embeddings and prompt embeddings and produces segmentation masks. It uses a TwoWayTransformer to combine information from both sources and generate accurate mask predictions.

```mermaid
classDiagram
    class MaskDecoder {
        +transformer: TwoWayTransformer
        +transformer_dim: int
        +num_multimask_outputs: int
        +iou_head_depth: int
        +iou_head_hidden_dim: int
        +forward(image_embeddings, prompt_embeddings)
    }
    
    class TwoWayTransformer {
        +depth: int
        +embedding_dim: int
        +mlp_dim: int
        +num_heads: int
        +forward(image_embeddings, prompt_embeddings)
    }
    
    MaskDecoder --> TwoWayTransformer
```

Sources: [segment_anything/build_sam.py:87-98]()

## High-Level Interfaces

SAM provides two main high-level interfaces for users:

### SamPredictor

The `SamPredictor` class provides an interface for interactive segmentation with user prompts. It handles:
- Setting and preprocessing images
- Computing and caching image embeddings (computed once per image)
- Processing prompt inputs
- Generating masks based on different prompts

```mermaid
classDiagram
    class SamPredictor {
        -model: Sam
        -transform: ResizeLongestSide
        -is_image_set: bool
        +set_image(image)
        +predict(point_coords, point_labels, box, mask_input)
        +get_image_embedding()
    }
    
    SamPredictor --> Sam
```

Sources: [README.md:58-62]()

### SamAutomaticMaskGenerator

The `SamAutomaticMaskGenerator` class automatically generates masks for all objects in an image without requiring user prompts. It operates by:
- Creating a grid of points across the image
- Using these points as prompts for the model
- Filtering and processing the results to produce high-quality masks

```mermaid
classDiagram
    class SamAutomaticMaskGenerator {
        -predictor: SamPredictor
        -points_per_side: int
        -points_per_batch: int
        -pred_iou_thresh: float
        -stability_score_thresh: float
        -box_nms_thresh: float
        -crop_n_layers: int
        -min_mask_region_area: int
        +generate(image)
    }
    
    SamAutomaticMaskGenerator --> SamPredictor
```

Sources: [README.md:68-71](), [scripts/amg.py:152-201]()

## Model Creation and Registry

SAM provides helper functions to create models with different configurations:

```mermaid
flowchart TD
    ModelRegistry["sam_model_registry"] --> BuildVitH["build_sam_vit_h()"]
    ModelRegistry --> BuildVitL["build_sam_vit_l()"]
    ModelRegistry --> BuildVitB["build_sam_vit_b()"]
    
    BuildVitH --> BuildSam["_build_sam()"]
    BuildVitL --> BuildSam
    BuildVitB --> BuildSam
    
    BuildSam --> |"Creates"| Sam["Sam instance"]
```

Sources: [segment_anything/build_sam.py:47-52]()

## Model Variants

SAM is available in three different sizes, each with different computational requirements and capabilities:

| Model Type | Encoder Type | Encoder Depth | Encoder Embed Dim | Number of Heads | Relative Size |
|------------|--------------|---------------|-------------------|-----------------|--------------|
| `default`/`vit_h` | Vision Transformer | 32 | 1280 | 16 | Largest |
| `vit_l` | Vision Transformer | 24 | 1024 | 16 | Medium |
| `vit_b` | Vision Transformer | 12 | 768 | 12 | Smallest |

The choice of model depends on the available computational resources and the required accuracy. The larger models generally provide better segmentation quality but require more memory and computation.

Sources: [segment_anything/build_sam.py:14-44](), [README.md:112-114]()

## Practical Usage

Using these core components typically follows one of two patterns:

1. **Interactive segmentation** with `SamPredictor`:
   - Load a model using `sam_model_registry`
   - Create a `SamPredictor` instance
   - Set an image
   - Generate masks using different prompts

2. **Automatic segmentation** with `SamAutomaticMaskGenerator`:
   - Load a model using `sam_model_registry`
   - Create a `SamAutomaticMaskGenerator` instance with desired parameters
   - Generate masks for entire images automatically

For detailed usage examples of these components, see [Usage Examples](#4).

Sources: [README.md:54-80]()

---

