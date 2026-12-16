<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/segment-anything · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Segment Anything Model (SAM), a foundation model for image segmentation developed by Meta AI Research (FAIR). It summarizes the purpose, capabilities, and high-level architecture of SAM, serving as an entry point to understanding the system. For detailed installation instructions, see [Getting Started](#2); for in-depth explanation of components, see [Core Components](#3).

## Purpose and Capabilities

The Segment Anything Model (SAM) is designed to produce high-quality object masks from input prompts such as points or boxes. It can also generate masks for all objects in an image without specific prompts. SAM has been trained on a dataset of 11 million images and 1.1 billion masks, giving it strong zero-shot performance on a variety of segmentation tasks.

Key capabilities of SAM include:
- Interactive segmentation using point or box prompts
- Automatic segmentation of all objects in an image
- High-quality mask generation with stability scoring
- Zero-shot transfer to unseen image domains
- Efficient processing through a modular architecture

Sources: [README.md:13-23]()

## High-Level Architecture

SAM follows a modular architecture with three primary components:

```mermaid
flowchart TD
    subgraph "Segment Anything Model"
        A["Image Encoder (ViT)"] --> C["Mask Decoder"]
        B["Prompt Encoder"] --> C
        C --> D["Mask Output"]
    end
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

1. **Image Encoder**: A Vision Transformer (ViT) that processes the input image to create image embeddings
2. **Prompt Encoder**: Encodes user inputs (points, boxes) into prompt embeddings
3. **Mask Decoder**: Combines image and prompt embeddings to produce high-quality segmentation masks

The model is available in three sizes based on the Vision Transformer backbone:
- ViT-H (default): Largest and most accurate model
- ViT-L: Medium-sized model balancing performance and efficiency
- ViT-B: Smallest model optimized for speed

Sources: [README.md:21-23](), [README.md:102-114]()

## System Interfaces

SAM provides multiple interfaces for users to interact with the model:

```mermaid
graph TD
    User --> |"Interactive\nPrompts"| A["SamPredictor"]
    User --> |"Automatic\nSegmentation"| B["SamAutomaticMaskGenerator"]
    User --> |"Command Line"| C["amg.py Script"]
    User --> |"Web Interface"| D["ONNX Web Demo"]
    
    A --> E["SAM Model"]
    B --> E
    C --> B
    D --> F["ONNX Runtime"]
    E --> |"Export"| F
    
    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

### Primary Interfaces

1. **SamPredictor**: For interactive segmentation using points, boxes, or masks as prompts
   ```python
   from segment_anything import SamPredictor, sam_model_registry
   sam = sam_model_registry["vit_h"](checkpoint="path/to/checkpoint")
   predictor = SamPredictor(sam)
   predictor.set_image(image)
   masks, _, _ = predictor.predict(input_prompts)
   ```

2. **SamAutomaticMaskGenerator**: For generating masks for all objects in an image without user prompts
   ```python
   from segment_anything import SamAutomaticMaskGenerator, sam_model_registry
   sam = sam_model_registry["vit_h"](checkpoint="path/to/checkpoint")
   mask_generator = SamAutomaticMaskGenerator(sam)
   masks = mask_generator.generate(image)
   ```

3. **Command Line Interface**: For batch processing images
   ```
   python scripts/amg.py --checkpoint <path/to/checkpoint> --model-type <model_type> --input <image_or_folder> --output <path/to/output>
   ```

4. **Web Demo**: Browser-based interactive interface using ONNX runtime

Sources: [README.md:53-80](), [README.md:87-99]()

## Code Organization and Workflow

The SAM codebase is organized to support different usage patterns, from interactive segmentation to batch processing:

```mermaid
flowchart TD
    subgraph "Code Entity Relationships"
        A["segment_anything.build_sam"] --> B["segment_anything.Sam"]
        B --> C["ImageEncoderViT"]
        B --> D["PromptEncoder"]
        B --> E["MaskDecoder"]
        E --> F["TwoWayTransformer"]
        
        G["segment_anything.SamPredictor"] --> B
        H["segment_anything.SamAutomaticMaskGenerator"] --> G
        
        I["scripts/amg.py"] --> H
        J["scripts/export_onnx_model.py"] --> B
    end
    style B stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

### Typical Workflow

```mermaid
flowchart LR
    subgraph "Image Processing"
        A["Input Image"] --> B["ResizeLongestSide\nTransform"]
        B --> C["Image\nEncoder"]
        C --> D["Image\nEmbeddings"]
    end
    
    subgraph "Prompt Processing"
        E["User Prompts\n(Points/Boxes)"] --> F["Prompt\nEncoder"]
        F --> G["Prompt\nEmbeddings"]
    end
    
    subgraph "Mask Generation"
        D --> H["Mask\nDecoder"]
        G --> H
        H --> I["Predicted\nMasks"]
    end
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style I stroke-width:2px
```

1. **Image Processing**: The input image is resized using `ResizeLongestSide` and processed by the image encoder to produce embeddings
2. **Prompt Processing**: User prompts (points, boxes) are encoded into embeddings
3. **Mask Generation**: Image and prompt embeddings are combined in the mask decoder to produce segmentation masks

For automatic mask generation, SAM uses a grid of points as prompts and applies filtering to select high-quality masks.

Sources: [README.md:53-80]()

## Deployment Options

SAM can be deployed in various environments:

1. **Python Environment**: Using the PyTorch model directly
2. **ONNX Export**: For deployment in environments supporting ONNX runtime
   ```
   python scripts/export_onnx_model.py --checkpoint <path/to/checkpoint> --model-type <model_type> --output <path/to/output>
   ```
3. **Web Browser**: Using the ONNX model with JavaScript runtime
4. **Command Line Tool**: For batch processing

The lightweight mask decoder can be exported to ONNX format, allowing the model to be run in any environment that supports ONNX runtime, including browsers as shown in the demo.

Sources: [README.md:87-99]()

## Relationship to SAM 2

A newer version, SAM 2, extends the capabilities to video segmentation. SAM 2 considers images as videos with a single frame and uses a transformer architecture with streaming memory for real-time video processing. For more information about SAM 2, see the separate repository at https://github.com/facebookresearch/segment-anything-2.

Sources: [README.md:1-11]()

---

