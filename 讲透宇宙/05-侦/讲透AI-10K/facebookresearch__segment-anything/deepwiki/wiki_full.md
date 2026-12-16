# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides step-by-step instructions for installing and setting up the Segment Anything Model (SAM) and demonstrates basic usage patterns. By the end of this guide, you'll be able to use SAM for interactive and automatic mask generation. For more advanced usage and customization options, see [Advanced Topics](#7) or [Deployment](#5).

## Installation Requirements

The Segment Anything Model requires:
- Python 3.8 or higher
- PyTorch 1.7 or higher
- TorchVision 0.8 or higher

Installing PyTorch and TorchVision with CUDA support is strongly recommended for better performance.

Sources: [README.md:30-32]()

## Installation Steps

You can install SAM directly from the GitHub repository using pip:

```bash
pip install git+https://github.com/facebookresearch/segment-anything.git
```

Alternatively, you can clone the repository and install it locally:

```bash
git clone git@github.com:facebookresearch/segment-anything.git
cd segment-anything
pip install -e .
```

For full functionality, install these optional dependencies:

```bash
pip install opencv-python pycocotools matplotlib onnxruntime onnx
```

These packages support mask post-processing, COCO format exports, visualization, and ONNX model export.

Sources: [README.md:34-51]()

## SAM Workflow Overview

```mermaid
flowchart TD
    subgraph "1. Setup"
        A["Download Model Checkpoint"] --> B["Initialize SAM Model"]
        B --> C["Setup Predictor/Generator"]
    end
    
    subgraph "2. Usage Paths"
        C --> D["Interactive Prediction"]
        C --> E["Automatic Mask Generation"]
        C --> F["Command Line Tool"]
    end
    
    subgraph "3. Input & Output"
        D --> G["Input: Image + Prompts"]
        G --> H["Output: Masks"]
        
        E --> I["Input: Image Only"]
        I --> J["Output: All Masks"]
        
        F --> K["Input: Image Files"]
        K --> L["Output: Mask Files"]
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:53-78]()

## Downloading Model Checkpoints

SAM offers three model variants with different backbone sizes, trading off between accuracy and computational requirements:

| Model Type | Description | Checkpoint Link |
|------------|-------------|----------------|
| `vit_h` (default) | ViT-H SAM model (largest) | [sam_vit_h_4b8939.pth](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth) |
| `vit_l` | ViT-L SAM model (medium) | [sam_vit_l_0b3195.pth](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_l_0b3195.pth) |
| `vit_b` | ViT-B SAM model (smallest) | [sam_vit_b_01ec64.pth](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth) |

Download the desired checkpoint file to a location accessible to your code.

Sources: [README.md:101-114]()

## SAM Model Architecture and Components

```mermaid
classDiagram
    class "sam_model_registry" {
        +__getitem__(model_type)
    }
    
    class "Sam" {
        +image_encoder: ImageEncoderViT
        +prompt_encoder: PromptEncoder
        +mask_decoder: MaskDecoder
        +forward()
    }
    
    class "SamPredictor" {
        -model: Sam
        -transform: ResizeLongestSide
        +set_image(image)
        +predict(point_coords, point_labels, box, mask_input)
        +get_image_embedding()
    }
    
    class "SamAutomaticMaskGenerator" {
        -model: Sam
        -points_per_side: int
        -pred_iou_thresh: float
        +generate(image)
    }
    
    sam_model_registry --> Sam: creates
    Sam <-- SamPredictor: uses
    Sam <-- SamAutomaticMaskGenerator: uses
```

Sources: [README.md:53-72]()

## Basic Usage

### Initializing the Model

First, initialize the SAM model using the checkpoint you downloaded:

```python
from segment_anything import sam_model_registry

# Initialize the model
sam = sam_model_registry["vit_h"](checkpoint="path/to/sam_vit_h_4b8939.pth")
```

Replace `"vit_h"` with your chosen model type and provide the path to the corresponding checkpoint.

Sources: [README.md:58-59](), [README.md:106-107]()

### Interactive Mask Generation with SamPredictor

For interactive segmentation using points, boxes, or masks as prompts:

```python
from segment_anything import SamPredictor

# Initialize the predictor
predictor = SamPredictor(sam)

# Set the image (this computes the image embedding)
predictor.set_image(your_image)

# Get masks from prompts
# Point prompts: [[x1, y1], [x2, y2], ...] 
# Point labels: [1, 1, ...] (1 for foreground, 0 for background)
masks, scores, logits = predictor.predict(
    point_coords=point_coordinates,
    point_labels=point_labels,
    box=bounding_box,  # Optional [x, y, w, h]
    mask_input=mask_input  # Optional
)
```

The `predict()` method can accept different types of prompts:
- Point coordinates with corresponding labels
- A bounding box
- A previous mask

Sources: [README.md:57-63]()

### Automatic Mask Generation

To generate masks for all objects in an image without user prompts:

```python
from segment_anything import SamAutomaticMaskGenerator

# Initialize the mask generator
mask_generator = SamAutomaticMaskGenerator(sam)

# Generate masks for an image
masks = mask_generator.generate(your_image)

# Each mask in 'masks' is a dictionary with:
# - segmentation: The mask in COCO RLE format
# - bbox: The boundary box [x, y, w, h]
# - area: The mask area
# - predicted_iou: Model's prediction of mask quality
# - stability_score: Another quality measure
# - crop_box: Image crop used for generation
# - point_coords: Points used to generate mask
```

The `SamAutomaticMaskGenerator` automatically samples points across the image and returns all valid masks.

Sources: [README.md:68-72]()

### Command Line Mask Generation

For batch processing images without writing Python code:

```bash
python scripts/amg.py --checkpoint path/to/checkpoint --model-type vit_h --input image_or_folder --output path/to/output
```

This script processes individual images or all images in a folder and saves the masks in the specified output location.

Sources: [README.md:74-78]()

## Example Notebooks

SAM includes example notebooks to demonstrate key functionality:

1. **Interactive Prediction**: [notebooks/predictor_example.ipynb]() - Shows how to use SAM with different types of prompts
2. **Automatic Mask Generation**: [notebooks/automatic_mask_generator_example.ipynb]() - Demonstrates generating and visualizing masks for entire images

These notebooks provide complete examples with visualization code to help you understand the model's capabilities.

Sources: [README.md:80-85]()

## ONNX Export

SAM's mask decoder can be exported to ONNX format for deployment in environments that support ONNX runtime:

```bash
python scripts/export_onnx_model.py --checkpoint path/to/checkpoint --model-type vit_h --output path/to/output
```

For details on using the exported ONNX model, see [ONNX Export](#5.1) and the example notebook at [notebooks/onnx_model_example.ipynb]().

Sources: [README.md:87-95]()

## Next Steps

After getting started with SAM, you may want to explore:

- [SAM Model Architecture](#3.1) for technical details of how the model works
- [Customizing Mask Generation](#7.1) for advanced parameters and options
- [ONNX Export](#5.1) for deploying SAM in different environments
- [Web Demo](#5.2) for running SAM in a browser

Each of these pages provides more detailed information about specific aspects of the Segment Anything Model.

---

# Page: Core Components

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

# Page: SAM Model Architecture

# SAM Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segment_anything/modeling/image_encoder.py](segment_anything/modeling/image_encoder.py)
- [segment_anything/modeling/sam.py](segment_anything/modeling/sam.py)
- [segment_anything/modeling/transformer.py](segment_anything/modeling/transformer.py)
- [segment_anything/utils/onnx.py](segment_anything/utils/onnx.py)

</details>



This document provides a detailed technical overview of the Segment Anything Model (SAM) architecture. It focuses on the internal design and components of the model itself. For information about using the model through its interfaces, see [SamPredictor](#3.2) and [Automatic Mask Generator](#3.3).

## 1. Overview

SAM consists of three primary components that work together to perform segmentation:

```mermaid
flowchart LR
    subgraph "SAM Model"
        IE["ImageEncoderViT"] --> |"image embeddings"| MD["MaskDecoder"]
        PE["PromptEncoder"] --> |"prompt embeddings"| MD
        MD --> |"mask predictions"| Output
    end

    Input["Input Image"] --> IE
    Prompts["User Prompts<br/>(points, boxes, masks)"] --> PE
```

Sources: [segment_anything/modeling/sam.py:18-48]()

## 2. Model Components

### 2.1 Image Encoder

The image encoder is a modified Vision Transformer (ViT) that processes the input image into a feature representation.

```mermaid
flowchart TD
    subgraph "ImageEncoderViT"
        direction TB
        PE["PatchEmbed"] --> POS["Positional<br/>Embedding"]
        POS --> BLOCKS["ViT Blocks (x depth)"]
        BLOCKS --> NECK["Convolutional Neck"]
    end
    
    Input["Input Image"] --> PE
    NECK --> Output["Image Embeddings<br/>(B×C×H×W)"]
    
    subgraph "ViT Block"
        direction TB
        NORM1["LayerNorm"] --> ATTN["Self-Attention"]
        ATTN --> RES1["+ Residual"]
        RES1 --> NORM2["LayerNorm"]
        NORM2 --> MLP["MLP Block"]
        MLP --> RES2["+ Residual"]
    end
    
    BLOCKS -.-> ViT["ViT Block"]
```

The `ImageEncoderViT` has the following key characteristics:

- **Patch Embedding**: Divides the image into fixed-size patches and projects them to the embedding dimension
- **Positional Embedding**: Can use both absolute and relative positional embeddings
- **Transformer Blocks**: Series of self-attention blocks, some with window attention for efficiency
- **Convolutional Neck**: Two-layer convolutional network that adjusts the output feature dimensions

#### Configuration Parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `img_size` | Input image size | 1024 |
| `patch_size` | Size of image patches | 16 |
| `embed_dim` | Embedding dimension | 768 |
| `depth` | Number of transformer blocks | 12 |
| `num_heads` | Number of attention heads | 12 |
| `out_chans` | Output feature channels | 256 |
| `window_size` | Window size for local attention | 0 (global) |

Sources: [segment_anything/modeling/image_encoder.py:16-116]()

### 2.2 Prompt Encoder

The Prompt Encoder converts different types of user prompts (points, boxes, or masks) into embeddings that can be used by the Mask Decoder.

```mermaid
flowchart TD
    subgraph "PromptEncoder"
        direction TB
        
        subgraph "Point Encoding"
            POINTS["Point Coordinates"] --> POS_EMBED["Positional Encoding"]
            LABELS["Point Labels"] --> POINT_EMBED["Point Embeddings"]
            POS_EMBED --> COMBINE["Combine"]
            POINT_EMBED --> COMBINE
        end
        
        subgraph "Box Encoding"
            BOX["Box Coordinates"] --> BOX_EMBED["Corner Embeddings"]
        end
        
        subgraph "Mask Encoding"
            MASK["Input Mask"] --> CONV["Convolutional<br/>Downsampling"]
        end
        
        COMBINE --> SPARSE["Sparse Embeddings"]
        BOX_EMBED --> SPARSE
        CONV --> DENSE["Dense Embeddings"]
    end
    
    P_IN["Point Prompts"] --> POINTS
    P_IN --> LABELS
    B_IN["Box Prompts"] --> BOX
    M_IN["Mask Prompts"] --> MASK
    
    SPARSE --> OUT_S["Sparse Prompt<br/>Embeddings"]
    DENSE --> OUT_D["Dense Prompt<br/>Embeddings"]
```

The Prompt Encoder handles three types of prompts:

1. **Points**: Each point is encoded with its position and label (foreground/background)
2. **Boxes**: Box corners are encoded as special point embeddings
3. **Masks**: Previous masks are encoded with a convolutional network to dense embeddings

Sources: [segment_anything/modeling/sam.py:106-110]()

### 2.3 Mask Decoder

The Mask Decoder combines image embeddings and prompt embeddings to predict segmentation masks.

```mermaid
flowchart TD
    subgraph "MaskDecoder"
        direction TB
        PE["Image Positional<br/>Embeddings"] --> TWT
        IE["Image<br/>Embeddings"] --> TWT
        SPE["Sparse Prompt<br/>Embeddings"] --> TWT
        DPE["Dense Prompt<br/>Embeddings"] --> MLA
        
        subgraph "TwoWayTransformer"
            SATT["Self-Attention<br/>(Sparse)"]
            CATT1["Cross-Attention<br/>(Sparse→Dense)"]
            MLP["MLP Block"]
            CATT2["Cross-Attention<br/>(Dense→Sparse)"]
            FA["Final Attention<br/>(Sparse→Dense)"]
            
            SATT --> CATT1
            CATT1 --> MLP
            MLP --> CATT2
            CATT2 --> FA
        end
        
        TWT --> |"Transformed<br/>Token Embeddings"| MLD["Mask Prediction<br/>& IoU Prediction"]
        MLA["Masked<br/>Attention"] --> MLD
    end
    
    IMG["Image Embeddings"] --> IE
    SPARSE["Sparse Prompt<br/>Embeddings"] --> SPE
    DENSE["Dense Prompt<br/>Embeddings"] --> DPE
    
    MLD --> MASKS["Predicted Masks"]
    MLD --> IOU["IoU Scores"]
```

The Mask Decoder features:

- **TwoWayTransformer**: Processes both sparse and dense tokens with interleaved self and cross-attention
- **Masked Attention**: Applies the transformed features to the image embeddings
- **Multiple Outputs**: Produces both mask logits and IoU (quality) predictions

The Two-Way Transformer enables information to flow between the sparse prompt tokens and the dense image tokens in both directions, allowing effective integration of these different modalities.

Sources: [segment_anything/modeling/transformer.py:16-240]()

## 3. End-to-End Processing Flow

The following diagram shows the complete data flow through the SAM model from inputs to outputs:

```mermaid
flowchart TD
    subgraph "Image Processing"
        direction TB
        IMG["Input Image"] --> PREPROC["Preprocess<br/>(Normalize & Pad)"]
        PREPROC --> IE["ImageEncoderViT"]
        IE --> EMBED["Image Embeddings"]
    end
    
    subgraph "Prompt Processing"
        direction TB
        POINTS["Point Coordinates<br/>& Labels"] --> PE["PromptEncoder"]
        BOXES["Box Coordinates"] --> PE
        MASKS["Input Masks"] --> PE
        PE --> SEMBED["Sparse Embeddings"]
        PE --> DEMBED["Dense Embeddings"]
    end
    
    subgraph "Mask Prediction"
        direction TB
        EMBED --> MD["MaskDecoder"]
        SEMBED --> MD
        DEMBED --> MD
        POS["Image Position<br/>Embeddings"] --> MD
        MD --> OUT_MASKS["Low-Res Masks"]
        MD --> OUT_IOU["IoU Predictions"]
        OUT_MASKS --> POST["Postprocess<br/>(Upscale & Threshold)"]
        POST --> FINAL["Final Binary Masks"]
    end
    
    IMG -.-> NORM_SIZE["Resized to<br/>1024×1024"]
    NORM_SIZE -.-> IE
```

### Model Forward Flow

1. The input image is normalized, padded to a square shape, and processed by the `ImageEncoderViT` to produce embeddings
2. User prompts (points, boxes, masks) are encoded by the `PromptEncoder` into sparse and dense embeddings
3. The `MaskDecoder` uses the `TwoWayTransformer` to process these embeddings and predict masks
4. Low-resolution mask logits are upscaled and thresholded to produce the final binary masks

Sources: [segment_anything/modeling/sam.py:54-174](), [segment_anything/utils/onnx.py:107-144]()

## 4. Model Variants

SAM comes in three sizes, depending on the ViT backbone used for the image encoder:

| Variant | Image Encoder | Parameters | Features |
|---------|---------------|------------|----------|
| SAM-B | ViT-B | ~91M | Smallest model, fastest inference |
| SAM-L | ViT-L | ~308M | Medium size, good balance |
| SAM-H | ViT-H | ~636M | Largest model, highest quality results |

Each variant uses the same architecture but with different sizes for the ViT backbone. For more information on model size considerations, see [Working with Different Model Sizes](#7.2).

Sources: [segment_anything/modeling/sam.py:18-48]()

## 5. Technical Implementation Details

### Image Encoder Details

The image encoder uses a Vision Transformer architecture that processes images as follows:

1. The image is divided into non-overlapping patches (default 16×16 pixels)
2. Each patch is linearly projected to the embedding dimension
3. Positional embeddings (absolute or relative) are added
4. The embeddings pass through a series of transformer blocks with self-attention
5. A convolutional "neck" transforms the output to the desired feature dimension

Key implementation notes:
- Window attention is optionally used to reduce computational complexity for larger images
- The final output has shape (B, out_chans, H/patch_size, W/patch_size)

Sources: [segment_anything/modeling/image_encoder.py:119-182](), [segment_anything/modeling/image_encoder.py:185-240]()

### Two-Way Transformer Details

The Two-Way Transformer is a key innovation in SAM's architecture:

1. Each transformer block has four components:
   - Self-attention on the sparse tokens (prompts)
   - Cross-attention from sparse tokens to dense tokens (prompts → image)
   - MLP for sparse tokens
   - Cross-attention from dense tokens to sparse tokens (image → prompts)

2. This bidirectional flow allows information to pass between the prompt and image representations

3. The final attention layer performs a final interaction from token to image embeddings

Sources: [segment_anything/modeling/transformer.py:109-182]()

---

# Page: SamPredictor

# SamPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/automatic_mask_generator_example.ipynb](notebooks/automatic_mask_generator_example.ipynb)
- [notebooks/onnx_model_example.ipynb](notebooks/onnx_model_example.ipynb)
- [notebooks/predictor_example.ipynb](notebooks/predictor_example.ipynb)
- [segment_anything/predictor.py](segment_anything/predictor.py)

</details>



The `SamPredictor` class provides an interactive interface to the Segment Anything Model (SAM), allowing users to efficiently predict segmentation masks based on various prompts. It handles image embedding computation once and enables repeated, fast mask prediction with different prompts without recomputing the image embedding.

For automatic mask generation without prompts, see [Automatic Mask Generator](#3.3).

## Overview

The `SamPredictor` serves as a convenient wrapper around the SAM model, designed for interactive segmentation scenarios where users want to quickly generate masks by providing points, boxes, or previous masks as prompts. 

### Purpose and Functionality

`SamPredictor` is responsible for:
- Processing input images to calculate embeddings
- Handling different prompt types (points, boxes, masks)
- Transforming coordinates and preparing inputs for the model
- Producing segmentation masks with quality scores
- Supporting efficient iterative refinement of masks

## Architecture and Workflow

### Workflow Diagram

```mermaid
flowchart TD
    subgraph "SamPredictor Workflow"
        A["Input Image"] -->|"set_image()"| B["Preprocess\nImage"]
        B --> C["Calculate Image\nEmbeddings"]
        C --> D["Store Embeddings"]
        
        E["User Prompts\n(points, boxes, masks)"] -->|"predict()"| F["Transform\nPrompts"]
        F --> G["Encode\nPrompts"]
        
        D --> H["Mask\nDecoder"]
        G --> H
        H --> I["Generate\nMasks"]
        I --> J["Return Results\n(masks, scores, low-res masks)"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [segment_anything/predictor.py:34-166](segment_anything/predictor.py:34-166)

### Object Interactions

```mermaid
classDiagram
    class SamPredictor {
        -model: Sam
        -transform: ResizeLongestSide
        -is_image_set: bool
        -features: torch.Tensor
        -original_size: tuple
        -input_size: tuple
        +__init__(sam_model)
        +set_image(image, image_format)
        +set_torch_image(transformed_image, original_image_size)
        +predict(point_coords, point_labels, box, mask_input, multimask_output, return_logits)
        +predict_torch(point_coords, point_labels, boxes, mask_input, multimask_output, return_logits)
        +get_image_embedding()
        +reset_image()
    }
    
    class Sam {
        +image_encoder
        +prompt_encoder
        +mask_decoder
        +preprocess()
        +postprocess_masks()
    }
    
    class ResizeLongestSide {
        +apply_image()
        +apply_coords()
        +apply_boxes()
    }
    
    SamPredictor --> Sam: uses
    SamPredictor --> ResizeLongestSide: uses
```

Sources: [segment_anything/predictor.py:17-270](segment_anything/predictor.py:17-270)

## Key Components

### Initialization

The `SamPredictor` is initialized with a pre-trained SAM model:

```python
predictor = SamPredictor(sam_model)
```

Sources: [segment_anything/predictor.py:17-32](segment_anything/predictor.py:17-32)

### Image Processing

Before predicting masks, an image must be set using the `set_image` method. This step calculates and stores the image embeddings, which is computationally expensive but only needs to be done once per image:

```python
predictor.set_image(image, image_format="RGB")
```

The method performs these operations:
1. Checks the image format
2. Transforms the image using `ResizeLongestSide`
3. Converts the image to a PyTorch tensor
4. Calls the model's image encoder to compute embeddings

Sources: [segment_anything/predictor.py:34-60](segment_anything/predictor.py:34-60)

### Prompt Types and Mask Prediction

After setting an image, you can predict masks using different types of prompts:

1. **Point prompts**: Specify foreground (label=1) and background (label=0) points
2. **Box prompts**: Provide a bounding box in XYXY format
3. **Mask prompts**: Supply a low-resolution mask from a previous prediction

The `predict` method handles these prompts and returns predicted masks:

```python
masks, scores, logits = predictor.predict(
    point_coords=points,
    point_labels=labels,
    box=box,
    mask_input=prev_mask,
    multimask_output=True,
    return_logits=False
)
```

Sources: [segment_anything/predictor.py:92-166](segment_anything/predictor.py:92-166)

### Output Format

The `predict` method returns three items:
1. `masks`: Binary masks in CxHxW format (C is the number of masks, H and W are the original image dimensions)
2. `scores`: Quality scores for each mask
3. `logits`: Low-resolution mask logits that can be used as input for subsequent predictions

Sources: [segment_anything/predictor.py:124-131](segment_anything/predictor.py:124-131)

## Implementation Details

### Image Transformation

The `SamPredictor` uses the `ResizeLongestSide` transform to resize images to a standard size while maintaining aspect ratio. It also provides methods to transform coordinates and boxes between the original image space and the model input space.

Sources: [segment_anything/predictor.py:31](segment_anything/predictor.py:31), [segment_anything/predictor.py:142-148](segment_anything/predictor.py:142-148)

### Handling PyTorch Tensors

For advanced users, `SamPredictor` provides lower-level methods that work directly with PyTorch tensors:
- `set_torch_image`: Sets an already-transformed image
- `predict_torch`: Predicts masks from tensor inputs

These methods avoid redundant conversions and are useful for integration with PyTorch workflows.

Sources: [segment_anything/predictor.py:63-90](segment_anything/predictor.py:63-90), [segment_anything/predictor.py:169-243](segment_anything/predictor.py:169-243)

### Embedding Reuse

The key efficiency advantage of `SamPredictor` is its ability to reuse the same image embeddings for multiple predictions. Once `set_image` is called, the embeddings are stored and can be reused for any number of subsequent `predict` calls with different prompts.

Sources: [segment_anything/predictor.py:89](segment_anything/predictor.py:89), [segment_anything/predictor.py:230-231](segment_anything/predictor.py:230-231)

## Usage Example

Here's a simplified example of how to use `SamPredictor`:

```python
# Load model and predictor
sam = sam_model_registry["<model_type>"](checkpoint="<checkpoint_path>")
predictor = SamPredictor(sam)

# Set the image
predictor.set_image(image)

# Predict with point prompts
input_points = np.array([[500, 375]])  # Example coordinates
input_labels = np.array([1])  # 1 for foreground point
masks, scores, logits = predictor.predict(
    point_coords=input_points,
    point_labels=input_labels,
    multimask_output=True
)

# Optional: refine with additional points
input_points = np.concatenate([input_points, np.array([[300, 500]])], axis=0)
input_labels = np.concatenate([input_labels, np.array([0])], axis=0)  # 0 for background point
masks, scores, logits = predictor.predict(
    point_coords=input_points,
    point_labels=input_labels,
    multimask_output=True
)

# Select the highest-quality mask
best_mask_idx = np.argmax(scores)
best_mask = masks[best_mask_idx]
```

Sources: [notebooks/predictor_example.ipynb](notebooks/predictor_example.ipynb)

## Parameters and Return Values

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `sam_model` | `Sam` | A Segment Anything Model instance to use for mask prediction |

### `set_image` Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `np.ndarray` | The image in HWC uint8 format with pixel values in [0, 255] |
| `image_format` | `str` | The color format of the image, either 'RGB' or 'BGR' |

### `predict` Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `point_coords` | `np.ndarray` or `None` | An Nx2 array of point prompts with (X,Y) pixel coordinates |
| `point_labels` | `np.ndarray` or `None` | A length N array of labels for the points (1=foreground, 0=background) |
| `box` | `np.ndarray` or `None` | A length 4 array giving a box prompt in XYXY format |
| `mask_input` | `np.ndarray` or `None` | A low-resolution mask input from a previous prediction |
| `multimask_output` | `bool` | If True, returns three masks instead of one |
| `return_logits` | `bool` | If True, returns unthresholded mask logits instead of binary masks |

### `predict` Return Values

| Return Value | Type | Description |
|--------------|------|-------------|
| masks | `np.ndarray` | Binary masks in CxHxW format (C = number of masks, H,W = original image size) |
| scores | `np.ndarray` | Quality predictions for each mask, shape (C,) |
| logits | `np.ndarray` | Low-resolution logits in CxHxW format (H=W=256) that can be used as mask input |

Sources: [segment_anything/predictor.py:17-32](segment_anything/predictor.py:17-32), [segment_anything/predictor.py:34-60](segment_anything/predictor.py:34-60), [segment_anything/predictor.py:92-166](segment_anything/predictor.py:92-166)

## Best Practices

1. **Set the image once**: Always set the image once and then make multiple predictions with different prompts. Avoid calling `set_image` repeatedly for the same image.

2. **Use multimask output wisely**: 
   - For ambiguous prompts (like a single point), set `multimask_output=True` to get multiple mask options
   - For clear prompts (like multiple points or boxes), set `multimask_output=False` for better results

3. **Iterative refinement**: Use previously generated masks as input to subsequent predictions to refine segmentation results.

4. **Quality scores**: When using `multimask_output=True`, use the returned quality scores to select the best mask.

Sources: [segment_anything/predictor.py:115-122](segment_anything/predictor.py:115-122), [notebooks/predictor_example.ipynb](notebooks/predictor_example.ipynb)

## Relation to Other Components

```mermaid
flowchart TD
    subgraph "User Interfaces"
        SP["SamPredictor"]
        AMG["SamAutomaticMaskGenerator"]
    end
    
    subgraph "Core Model"
        SAM["Sam Model"]
        IE["Image Encoder"]
        PE["Prompt Encoder"]
        MD["Mask Decoder"]
    end

    subgraph "Utilities"
        TR["ResizeLongestSide Transform"]
    end
    
    SP -->|"uses"| SAM
    SP -->|"uses"| TR
    AMG -->|"uses"| SP
    
    SAM -->|"contains"| IE
    SAM -->|"contains"| PE
    SAM -->|"contains"| MD

    style SP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [segment_anything/predictor.py:17-32](segment_anything/predictor.py:17-32), [notebooks/automatic_mask_generator_example.ipynb](notebooks/automatic_mask_generator_example.ipynb)

## Summary

The `SamPredictor` class provides an efficient interface for interactive segmentation with the Segment Anything Model. It handles the complex details of image preprocessing, prompt encoding, and mask decoding, allowing users to focus on providing prompts to achieve the desired segmentation results. By calculating image embeddings once and reusing them across multiple predictions, it enables fast iterative refinement of segmentation masks.

---

# Page: Automatic Mask Generator

# Automatic Mask Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/automatic_mask_generator_example.ipynb](notebooks/automatic_mask_generator_example.ipynb)
- [notebooks/onnx_model_example.ipynb](notebooks/onnx_model_example.ipynb)
- [notebooks/predictor_example.ipynb](notebooks/predictor_example.ipynb)
- [segment_anything/automatic_mask_generator.py](segment_anything/automatic_mask_generator.py)
- [segment_anything/utils/amg.py](segment_anything/utils/amg.py)

</details>



The Automatic Mask Generator provides a way to automatically generate high-quality segmentation masks for all objects in an image without requiring user prompts or interaction. This component of the Segment Anything Model (SAM) is particularly useful for batch processing of images, dataset generation, and applications where manual prompting is impractical.

For interactive, prompt-based mask generation, see [SamPredictor](#3.2).

## Overview

The `SamAutomaticMaskGenerator` class creates masks by:
1. Generating a grid of point prompts across the image
2. Processing each point to predict potential object masks
3. Filtering masks based on quality metrics
4. Deduplicating overlapping masks
5. Optionally post-processing to remove small disconnected regions

```mermaid
flowchart TD
    subgraph "Automatic Mask Generation Process"
        A["Input Image"] --> B["Generate Point Grid"]
        B --> C["Process Points in Batches"]
        C --> D["Predict Masks per Point"]
        D --> E["Filter by Quality Metrics"]
        E --> F["Deduplicate Masks"]
        F --> G["Post-process"]
        G --> H["Output Masks"]
    end
```

Sources: [segment_anything/automatic_mask_generator.py:35-373]()

## Key Components and Relationships

The Automatic Mask Generator depends on several components of the SAM system:

```mermaid
flowchart TD
    subgraph "Architecture"
        AMG["SamAutomaticMaskGenerator"] --> SP["SamPredictor"]
        SP --> SAM["Sam Model"]
        SAM --> IE["Image Encoder"]
        SAM --> PE["Prompt Encoder"]
        SAM --> MD["Mask Decoder"]
        AMG --> UTILS["Mask Utilities"]
    end
    
    IE -- "image embeddings" --> SP
    SP -- "predictions" --> AMG
    UTILS -- "filtering, processing" --> AMG
```

Sources: [segment_anything/automatic_mask_generator.py:123-134]()

## Constructor Parameters

The `SamAutomaticMaskGenerator` has many parameters to control its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Sam` | Required | The SAM model to use for mask prediction |
| `points_per_side` | `int` | 32 | Number of points to sample along one side of the image |
| `points_per_batch` | `int` | 64 | Number of points processed simultaneously |
| `pred_iou_thresh` | `float` | 0.88 | Minimum predicted IoU for a mask to be kept |
| `stability_score_thresh` | `float` | 0.95 | Minimum stability score for a mask to be kept |
| `stability_score_offset` | `float` | 1.0 | Offset for calculating stability score |
| `box_nms_thresh` | `float` | 0.7 | IoU threshold for box-based non-maximum suppression |
| `crop_n_layers` | `int` | 0 | Number of image crop layers |
| `crop_nms_thresh` | `float` | 0.7 | IoU threshold for NMS between crop layers |
| `crop_overlap_ratio` | `float` | 512/1500 | Overlap ratio between crops |
| `crop_n_points_downscale_factor` | `int` | 1 | Downscaling factor for points in deeper layers |
| `point_grids` | `List[np.ndarray]` | None | Explicit point sampling grids (alternative to `points_per_side`) |
| `min_mask_region_area` | `int` | 0 | Minimum area for regions within masks |
| `output_mode` | `str` | "binary_mask" | Format for mask output ("binary_mask", "uncompressed_rle", or "coco_rle") |

Sources: [segment_anything/automatic_mask_generator.py:36-96]()

## Mask Generation Process

### 1. Initialization and Grid Generation

When initializing the generator, a grid of points is created based on the provided parameters. These points will be used as prompts for mask generation.

```mermaid
flowchart LR
    A["Input parameters"] --> B["Initialize SamAutomaticMaskGenerator"]
    B --> C["Build point grids"]
    C --> D["Ready for mask generation"]
```

Sources: [segment_anything/automatic_mask_generator.py:98-110](), [segment_anything/utils/amg.py:179-197]()

### 2. Generate Method

The `generate` method takes an input image and returns a list of dictionaries, each representing a detected object mask:

```python
def generate(self, image: np.ndarray) -> List[Dict[str, Any]]:
    # Process image and generate masks
    # Return a list of mask dictionaries
```

Each mask dictionary contains:
- `segmentation`: The actual mask (format depends on `output_mode`)
- `bbox`: Bounding box in XYWH format
- `area`: Area of the mask in pixels
- `predicted_iou`: Model's prediction of mask quality
- `point_coords`: Point coordinates used to generate the mask
- `stability_score`: A measure of mask stability
- `crop_box`: The region of the image used for this mask

Sources: [segment_anything/automatic_mask_generator.py:136-195]()

### 3. Internal Processing Pipeline

The following diagram shows the internal processing pipeline for mask generation:

```mermaid
flowchart TD
    subgraph "Generate Method Internals"
        A["Input Image"] --> B["_generate_masks"]
        B --> |"For each crop box"| C["_process_crop"]
        C --> |"For each batch of points"| D["_process_batch"]
        D --> E["Predict masks & filter"]
        E --> F["Calculate stability score"]
        E --> G["Threshold & convert to boxes"]
        E --> H["Filter edge masks"]
        D --> I["Compress to RLE format"]
        C --> J["Remove duplicates within crop"]
        B --> K["Remove duplicates between crops"]
        K --> L["Post-process small regions"]
        L --> M["Format masks according to output_mode"]
        M --> N["Return mask records"]
    end
```

Sources: [segment_anything/automatic_mask_generator.py:197-223](), [segment_anything/automatic_mask_generator.py:225-321]()

## Detailed Implementation Aspects

### Crop-based Processing

For large images, the generator can process the image in crops to maintain efficiency:

```mermaid
flowchart LR
    A["Original Image"] --> B["Divide into Crops"]
    B --> C["Process Each Crop"]
    C --> D["Merge Results"]
    D --> E["Filter Duplicates"]
```

The crop system is controlled by:
- `crop_n_layers`: Number of crop layers (0 means no cropping)
- `crop_overlap_ratio`: How much crops overlap
- `crop_nms_thresh`: IoU threshold for removing duplicates between crops

Sources: [segment_anything/automatic_mask_generator.py:197-223](), [segment_anything/utils/amg.py:200-234]()

### Quality Filtering

Masks are filtered based on several quality metrics:

1. **Predicted IoU**: Model's prediction of mask quality
2. **Stability Score**: How stable the mask is to changes in threshold
3. **Size and Position**: Filters masks near crop edges and small disconnected regions

```mermaid
flowchart LR
    A["Raw Masks"] --> B["Filter by predicted IoU"]
    B --> C["Filter by stability score"]
    C --> D["Filter masks at crop edges"]
    D --> E["Remove small regions"]
    E --> F["Final Masks"]
```

Sources: [segment_anything/automatic_mask_generator.py:294-305](), [segment_anything/utils/amg.py:156-176]()

### Mask Representation

Masks can be output in three formats:
- `binary_mask`: Direct binary mask arrays
- `uncompressed_rle`: Run-length encoding in uncompressed format
- `coco_rle`: COCO-compatible RLE format (requires pycocotools)

Sources: [segment_anything/automatic_mask_generator.py:174-179]()

## Batched Processing

The generator processes points in batches for efficiency:

```mermaid
flowchart TD
    A["Grid of Points"] --> B["Divide into Batches"]
    B --> C["Process Each Batch"]
    C --> D["Combine Results"]
```

The batch size is controlled by `points_per_batch` parameter.

Sources: [segment_anything/automatic_mask_generator.py:243-247](), [segment_anything/utils/amg.py:98-104]()

## Post-Processing

The `postprocess_small_regions` method removes small disconnected regions and holes in masks:

```mermaid
flowchart LR
    A["Masks with small regions"] --> B["Identify small connected components"]
    B --> C["Remove small islands"]
    C --> D["Fill small holes"]
    D --> E["Re-run NMS"]
    E --> F["Clean Masks"]
```

This is controlled by the `min_mask_region_area` parameter.

Sources: [segment_anything/automatic_mask_generator.py:323-371](), [segment_anything/utils/amg.py:267-291]()

## Usage Example

Here's a basic example of using the Automatic Mask Generator:

```python
# Import required libraries
import cv2
from segment_anything import sam_model_registry, SamAutomaticMaskGenerator

# Load the SAM model
sam = sam_model_registry["vit_h"](checkpoint="sam_vit_h_4b8939.pth")

# Create the mask generator
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    points_per_side=32,
    pred_iou_thresh=0.88,
    stability_score_thresh=0.95,
    crop_n_layers=1,
    crop_n_points_downscale_factor=2,
    min_mask_region_area=100
)

# Load an image
image = cv2.imread("image.jpg")
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# Generate masks
masks = mask_generator.generate(image)

# Each mask in masks is a dict with keys:
# - 'segmentation': the mask
# - 'bbox': bounding box
# - 'area': area of the mask
# - 'predicted_iou': model's estimate of mask quality
# - 'point_coords': point used to generate the mask
# - 'stability_score': mask stability score
# - 'crop_box': region of the image used to generate the mask
```

Sources: [notebooks/automatic_mask_generator_example.ipynb:10-174]()

## Performance Considerations

- Higher `points_per_side` produces more masks but increases processing time
- Using crops (`crop_n_layers > 0`) can help with large images but may produce mask duplications
- `points_per_batch` can be adjusted based on available GPU memory
- For memory-constrained environments, use smaller SAM models (e.g., ViT-B instead of ViT-H)

Sources: [segment_anything/automatic_mask_generator.py:53-95]()

## MaskData Structure

The generator uses a `MaskData` class for efficiently storing and filtering masks during processing:

```mermaid
classDiagram
    class MaskData {
        +_stats: Dict
        +__setitem__(key, item)
        +__getitem__(key)
        +items()
        +filter(keep)
        +cat(new_stats)
        +to_numpy()
    }
```

This structure helps with batch operations like filtering and concatenation.

Sources: [segment_anything/utils/amg.py:16-76]()

## Internal Methods

The class has several internal methods for the mask generation pipeline:

### _generate_masks
Main coordinator that handles crop generation and integration of results from each crop.

### _process_crop
Processes a single image crop, generating points and running prediction on batches.

### _process_batch
Processes a batch of points, generating and filtering mask predictions.

### postprocess_small_regions
Post-processes masks to remove small disconnected regions and holes.

Sources: [segment_anything/automatic_mask_generator.py:197-371]()

## Summary

The Automatic Mask Generator provides a powerful, flexible system for generating segmentation masks without user prompts. By adjusting its parameters, you can control:

- The density of point sampling
- Quality thresholds for keeping masks
- How overlapping masks are handled
- Whether to process the image in crops
- Minimum size for mask regions
- Output format for the masks

This makes it suitable for a wide range of applications, from dataset creation to automated image analysis.

---

# Page: Image Processing Pipeline

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segment_anything/predictor.py](segment_anything/predictor.py)
- [segment_anything/utils/transforms.py](segment_anything/utils/transforms.py)

</details>



This page documents the image processing pipeline in the Segment Anything Model (SAM), detailing how input images are transformed, processed, and flowed through the model architecture to generate masks. This pipeline is a critical component that ensures images of various sizes and formats can be efficiently processed by the model. For information about the overall model architecture, see [SAM Model Architecture](#3.1).

## Overview of the Pipeline

The SAM image processing pipeline consists of several key stages that prepare an image for processing, extract features, and transform the results back to the original image space. Understanding this pipeline is essential for both using the model effectively and for extending its functionality.

```mermaid
flowchart TD
    A["Input Image (HWC, uint8)"] --> B["ResizeLongestSide Transformation"]
    B --> C["Format Conversion to Tensor"]
    C --> D["Permute to Channel First (BCHW)"]
    D --> E["Model Preprocessing"]
    E --> F["Image Encoding"]
    F --> G["Image Embeddings"]
    G --> H["Mask Prediction"]
    H --> I["Upscale Masks to Original Size"]
    I --> J["Final Masks"]

    style A stroke-width:2px
    style G stroke-width:2px
    style J stroke-width:2px
```

Sources: [segment_anything/predictor.py:34-90](), [segment_anything/utils/transforms.py:16-102]()

## Image Resizing and Transformation

The first step in the pipeline is to transform the input image to a format suitable for the model. This is handled by the `ResizeLongestSide` class, which resizes images to a target length along their longest dimension while preserving aspect ratio.

### ResizeLongestSide Transformation

```mermaid
classDiagram
    class "ResizeLongestSide" {
        +target_length: int
        +apply_image(image: np.ndarray): np.ndarray
        +apply_coords(coords: np.ndarray, original_size: Tuple): np.ndarray
        +apply_boxes(boxes: np.ndarray, original_size: Tuple): np.ndarray
        +get_preprocess_shape(oldh: int, oldw: int, long_side_length: int): Tuple
    }
```

Sources: [segment_anything/utils/transforms.py:16-102]()

The `ResizeLongestSide` class provides methods to:
1. Resize images while maintaining aspect ratio
2. Transform coordinates from the original image space to the resized space
3. Transform bounding boxes to match the resized image

This transformation is crucial because:
- SAM's image encoder expects a specific input size (typically 1024×1024 pixels)
- Preserving aspect ratio prevents distortion of image features
- Consistent scaling ensures coordinate-based prompts work correctly

### Image Transformation Process

```mermaid
flowchart LR
    subgraph "Original Image"
        A["Input Image (H×W×3)"]
    end
    
    subgraph "Transformation Process"
        B["Calculate Scaling Factor"]
        C["Resize Image"]
        D["Convert to Tensor"]
        E["Add Batch Dimension"]
        F["Permute Dimensions"]
    end
    
    subgraph "Model Ready Format"
        G["Tensor (1×3×H'×W')"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [segment_anything/predictor.py:34-62](), [segment_anything/utils/transforms.py:26-32]()

The transformation process in `SamPredictor.set_image()` includes:

1. **Format Validation**: Ensuring the image is in the expected color format (RGB or BGR)
2. **Resizing**: Using `ResizeLongestSide.apply_image()` to resize the image
3. **Tensor Conversion**: Converting the numpy array to a PyTorch tensor
4. **Dimension Permutation**: Changing from HWC (Height, Width, Channel) to CHW (Channel, Height, Width) format
5. **Batch Dimension Addition**: Adding a batch dimension to create BCHW format

## Feature Extraction

Once the image is properly transformed, it is passed through the model's preprocessing function and into the image encoder to extract image embeddings.

```mermaid
flowchart TD
    A["Transformed Image"] --> B["Model Preprocessing"]
    B --> C["Image Encoder (ViT)"]
    C --> D["Image Embeddings"]
    
    subgraph "SamPredictor.set_torch_image"
        B
        S["Store Original Size"]
        I["Store Input Size"]
    end
    
    subgraph "Model Components"
        C
    end
    
    A --> S
    A --> I
    D --> E["Store Features for Reuse"]
```

Sources: [segment_anything/predictor.py:62-90]()

The feature extraction process:

1. The transformed image is processed by the model's `preprocess` method
2. The preprocessed image is passed to the image encoder
3. The resulting features (embeddings) are stored in the `SamPredictor` instance
4. Both the original image size and input size (after transformation) are stored for later use

This step is performed only once per image, allowing multiple prompts to be processed efficiently without re-encoding the image.

## Prompt Transformation

When using SAM with interactive prompts (points, boxes, or masks), these prompts must be transformed to match the scaled image space.

```mermaid
flowchart LR
    subgraph "Original Coordinate Space"
        A["Point Coordinates"]
        B["Bounding Boxes"]
    end
    
    subgraph "Transformation Functions"
        C["transform.apply_coords()"]
        D["transform.apply_boxes()"]
    end
    
    subgraph "Transformed Coordinate Space"
        E["Scaled Point Coordinates"]
        F["Scaled Bounding Boxes"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
```

Sources: [segment_anything/predictor.py:136-152](), [segment_anything/utils/transforms.py:33-53]()

The prompt transformation:

1. Point coordinates are transformed using `ResizeLongestSide.apply_coords()`
2. Bounding boxes are transformed using `ResizeLongestSide.apply_boxes()`
3. The transformation applies the same scaling factors used for the image
4. The transformed prompts are converted to PyTorch tensors

This ensures that prompts provided in the original image coordinate space correctly align with the features extracted from the resized image.

## Mask Prediction and Postprocessing

After image encoding and prompt transformation, the model predicts masks that are then upscaled to the original image dimensions.

```mermaid
flowchart TD
    A["Image Embeddings"] --> D["Mask Decoder"]
    B["Sparse Prompt Embeddings"] --> D
    C["Dense Prompt Embeddings"] --> D
    D --> E["Low Resolution Masks"]
    E --> F["Upscale to Original Size"]
    F --> G["Apply Threshold"]
    G --> H["Final Binary Masks"]
    
    subgraph "Prompt Processing"
        I["Prompt Encoder"]
        J["Points/Boxes/Masks Input"]
        J --> I
        I --> B
        I --> C
    end
```

Sources: [segment_anything/predictor.py:168-243]()

The mask prediction process:

1. Prompts are encoded to sparse and dense embeddings using the model's prompt encoder
2. The mask decoder uses these embeddings along with the previously computed image embeddings
3. Low-resolution masks (typically 256×256) are generated by the decoder
4. These masks are upscaled to the original image size using the model's `postprocess_masks` method
5. A threshold is applied to convert the masks from logits to binary masks (unless `return_logits=True`)

The upscaling process takes into account the scaling factors between the model's internal resolution, the transformed input size, and the original image size.

## Complete Data Flow

The following diagram illustrates the complete data flow through the image processing pipeline:

```mermaid
flowchart TD
    A["Input Image"] --> B["ResizeLongestSide.apply_image()"]
    B --> C["Convert to Tensor"]
    C --> D["Permute Dimensions"]
    D --> E["Model.preprocess()"]
    E --> F["ImageEncoder()"]
    F --> G["Image Embeddings"]
    
    H["User Prompts"] --> I["Transform Coordinates"]
    I --> J["Convert to Tensor"]
    J --> K["PromptEncoder()"]
    K --> L["Prompt Embeddings"]
    
    G --> M["MaskDecoder()"]
    L --> M
    M --> N["Low-Res Masks"]
    N --> O["Model.postprocess_masks()"]
    O --> P["Final Masks"]
    
    subgraph "SamPredictor.set_image()"
        B
        C
        D
        E
        F
        G
    end
    
    subgraph "SamPredictor.predict()"
        I
        J
        K
        L
        M
        N
        O
        P
    end
```

Sources: [segment_anything/predictor.py:34-243]()

## Key Implementation Details

### Image Size Handling

The pipeline carefully tracks three different image sizes:
1. **Original Size**: The dimensions of the input image (H, W)
2. **Input Size**: The dimensions after ResizeLongestSide transformation (H', W')
3. **Model Size**: The internal dimensions used by the image encoder (typically 1024×1024)

These sizes are used to ensure proper scaling of inputs and outputs.

### Dimension Formatting

SAM expects images in BCHW format (Batch, Channel, Height, Width), which differs from the commonly used HWC format for images. The pipeline handles this conversion:

```
Input: HWC format (numpy array)
↓ transform.apply_image()
Resized: HWC format (numpy array)
↓ torch.as_tensor()
Tensor: HWC format (torch tensor)
↓ permute(2, 0, 1).contiguous()[None, :, :, :]
Output: BCHW format (torch tensor)
```

Sources: [segment_anything/predictor.py:55-60]()

### Caching Mechanism

A key optimization in the pipeline is caching the image embeddings. This allows:
1. Computing image embeddings once per image
2. Processing multiple prompts efficiently without recomputing embeddings
3. Enabling interactive segmentation with low latency

This is implemented through the `set_image()` and `set_torch_image()` methods, which store the embeddings in the `self.features` attribute.

Sources: [segment_anything/predictor.py:34-90](), [segment_anything/predictor.py:245-256]()

## API for Image Processing

The primary interface for the image processing pipeline is the `SamPredictor` class, which provides the following key methods:

| Method | Purpose |
|--------|---------|
| `set_image(image, image_format)` | Processes an image and computes embeddings |
| `set_torch_image(transformed_image, original_image_size)` | Sets an already transformed image |
| `predict(point_coords, point_labels, box, mask_input, ...)` | Predicts masks from prompts |
| `get_image_embedding()` | Returns the stored image embeddings |
| `reset_image()` | Clears the currently set image |

Sources: [segment_anything/predictor.py:17-268]()

These methods encapsulate the various stages of the image processing pipeline, providing a clean interface for using SAM in applications.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/automatic_mask_generator_example.ipynb](notebooks/automatic_mask_generator_example.ipynb)
- [notebooks/onnx_model_example.ipynb](notebooks/onnx_model_example.ipynb)
- [notebooks/predictor_example.ipynb](notebooks/predictor_example.ipynb)

</details>



This page provides comprehensive examples demonstrating how to use the Segment Anything Model (SAM) for different image segmentation tasks. We'll cover using both the interactive `SamPredictor` and the automatic `SamAutomaticMaskGenerator` interfaces, as well as command line tools and deployment options. For installation instructions and basic setup, see [Getting Started](#2), and for technical details about SAM's architecture, see [Core Components](#3).

## Understanding SAM's Workflow

SAM offers two primary interfaces for generating masks:

```mermaid
flowchart TD
    subgraph "Interactive Prompting with SamPredictor"
        A1["Input Image"] --> B1["Set Image\nSamPredictor.set_image()"]
        B1 --> C1["Calculate Image Embeddings"]
        D1["User Prompts\n(points/boxes/masks)"] --> E1["Predict Masks\nSamPredictor.predict()"]
        C1 --> E1
        E1 --> F1["Output Masks"]
    end
    
    subgraph "Automatic Generation with SamAutomaticMaskGenerator"
        A2["Input Image"] --> B2["Generate Point Grid"]
        B2 --> C2["Predict Masks from Each Point"]
        C2 --> D2["Filter and Deduplicate"]
        D2 --> E2["Output Masks"]
    end
```

Sources: [notebooks/predictor_example.ipynb:20-30](), [notebooks/automatic_mask_generator_example.ipynb:18-30]()

## Using SamPredictor for Interactive Segmentation

The `SamPredictor` class enables interactive segmentation by allowing you to provide specific prompts (points, boxes, or masks) to indicate which objects you want to segment.

### Setting Up SamPredictor

```python
# Import required modules
from segment_anything import SamPredictor, sam_model_registry

# Load the SAM model
sam = sam_model_registry["vit_h"](checkpoint="sam_vit_h_4b8939.pth")

# Create predictor instance
predictor = SamPredictor(sam)

# Set the image (this computes the image embeddings)
predictor.set_image(your_image)

# Now you can make multiple predictions with different prompts on this image
```

Sources: [README.md:55-65](), [notebooks/predictor_example.ipynb:80-90]()

### Using Point Prompts

Point prompts allow you to click on an object to generate a mask for it. Each point can be labeled as either a foreground point (inside the object) or a background point (outside the object).

```python
# Input points as an Nx2 array of (x, y) coordinates
# Input labels as an N-length array of 1 (foreground) or 0 (background)
input_points = np.array([[500, 375]])
input_labels = np.array([1])  # 1 for foreground point

# Get masks from the points
masks, scores, logits = predictor.predict(
    point_coords=input_points,
    point_labels=input_labels,
    multimask_output=True  # Return multiple mask options
)
```

The `multimask_output=True` parameter instructs SAM to return three different mask predictions for the same prompt, allowing you to choose the best one.

Sources: [notebooks/predictor_example.ipynb:180-200]()

### Using Box Prompts

Box prompts allow you to draw a bounding box around an object to get a precise mask for it.

```python
# Input box as [x1, y1, x2, y2]
input_box = np.array([425, 600, 700, 875])

# Get masks from the box
masks, scores, logits = predictor.predict(
    point_coords=None,
    point_labels=None,
    box=input_box,
    multimask_output=True
)
```

Sources: [notebooks/predictor_example.ipynb:220-240]()

### Combining Multiple Prompt Types

You can combine point and box prompts for more precise control:

```python
# Use both box and points
masks, scores, logits = predictor.predict(
    point_coords=input_points,
    point_labels=input_labels,
    box=input_box,
    multimask_output=True
)
```

You can also use previously generated mask logits to refine predictions:

```python
# Refine with a new point, using the previous mask logits
new_point = np.array([[550, 400]])
new_label = np.array([0])  # Background point

masks, scores, logits = predictor.predict(
    point_coords=new_point,
    point_labels=new_label,
    mask_input=logits[0],  # Use the first mask's logits from previous prediction
    multimask_output=True
)
```

Sources: [notebooks/predictor_example.ipynb:250-270]()

### SamPredictor Workflow

```mermaid
sequenceDiagram
    participant U as "User"
    participant SP as "SamPredictor"
    participant IE as "Image Encoder"
    participant PE as "Prompt Encoder"
    participant MD as "Mask Decoder"
    
    U->>SP: set_image(image)
    SP->>IE: encode_image(image)
    IE-->>SP: image_embeddings
    
    U->>SP: predict(point_coords, point_labels, box)
    SP->>PE: encode_points(points, labels)
    SP->>PE: encode_box(box)
    PE-->>SP: prompt_embeddings
    
    SP->>MD: decode(image_embeddings, prompt_embeddings)
    MD-->>SP: masks, scores
    SP-->>U: masks, scores, logits
```

Sources: [notebooks/predictor_example.ipynb:20-40](), [README.md:55-70]()

## Automatic Mask Generation

The `SamAutomaticMaskGenerator` class allows you to generate all potential object masks in an image without providing specific prompts.

### Setting Up Automatic Mask Generator

```python
from segment_anything import SamAutomaticMaskGenerator, sam_model_registry

# Load the SAM model
sam = sam_model_registry["vit_h"](checkpoint="sam_vit_h_4b8939.pth")

# Create mask generator instance
mask_generator = SamAutomaticMaskGenerator(sam)

# Generate masks
masks = mask_generator.generate(your_image)
```

Sources: [README.md:68-72](), [notebooks/automatic_mask_generator_example.ipynb:120-130]()

### Customizing Automatic Mask Generation

You can customize the behavior of the automatic mask generator with various parameters:

```python
mask_generator = SamAutomaticMaskGenerator(
    sam,
    points_per_side=32,         # Number of points to sample along each side
    pred_iou_thresh=0.88,       # Threshold for prediction IoU
    stability_score_thresh=0.95, # Threshold for stability score
    crop_n_layers=1,            # Number of crop layers
    crop_n_points_downscale_factor=2, # Downscale factor for points in crop layers
    min_mask_region_area=100,   # Minimum area for mask regions
)
```

The main parameters that affect the quality and quantity of masks:

- `points_per_side`: Controls the density of point sampling (more points = more masks)
- `pred_iou_thresh`: Higher values produce higher quality masks but fewer of them
- `stability_score_thresh`: Higher values select masks more robust to changes in point placement
- `min_mask_region_area`: Removes small disconnected regions and holes in masks

Sources: [notebooks/automatic_mask_generator_example.ipynb:130-150]()

### Automatic Mask Generation Process

```mermaid
flowchart TD
    A["Input Image"] --> B["Sample Points in Grid"]
    B --> C["Generate Masks for Each Point"]
    C --> D["Calculate Prediction IoU\nand Stability Scores"]
    D --> E["Filter by Quality Thresholds"]
    E --> F["Remove Duplicates\n(Non-maximal Suppression)"]
    F --> G["Post-process Masks\n(Remove Small Regions)"]
    G --> H["Final Masks"]
```

Sources: [notebooks/automatic_mask_generator_example.ipynb:18-30]()

### Understanding the Mask Output Format

The `generate()` method returns a list of dictionaries, each containing information about a mask:

```python
# Example of accessing mask information
for i, mask_data in enumerate(masks):
    mask = mask_data["segmentation"]  # The binary mask
    score = mask_data["predicted_iou"]  # Predicted IoU score
    stability = mask_data["stability_score"] # Stability score
    bbox = mask_data["bbox"]  # Bounding box in XYWH format
    
    # Use the mask...
```

Each mask dictionary contains:
- `segmentation`: The binary mask
- `bbox`: Bounding box in XYWH format
- `area`: Area of the mask in pixels
- `predicted_iou`: Model's predicted IoU score
- `stability_score`: Mask stability score
- `crop_box`: The crop of the image used to generate this mask
- `point_coords`: The point coordinates used to generate this mask

Sources: [notebooks/automatic_mask_generator_example.ipynb:140-160](), [README.md:118-145]()

## Command Line Interface

SAM includes a command line script for generating masks automatically for images:

```bash
python scripts/amg.py --checkpoint <path/to/checkpoint> --model-type <model_type> --input <image_or_folder> --output <path/to/output>
```

For example:
```bash
python scripts/amg.py --checkpoint sam_vit_h_4b8939.pth --model-type vit_h --input ./examples/ --output ./outputs/
```

The script supports the following optional arguments:
- `--checkpoint`: Path to the model checkpoint
- `--model-type`: Type of model to load (default: "vit_h")
- `--input`: Path to image file or directory of images
- `--output`: Path to the output directory
- `--amg-kwargs`: JSON-serialized string of arguments for SamAutomaticMaskGenerator

Sources: [README.md:76-78]()

## ONNX Export and Deployment

For deployment in environments that support ONNX, you can export SAM's mask decoder to ONNX format.

### Exporting to ONNX

```bash
python scripts/export_onnx_model.py --checkpoint <path/to/checkpoint> --model-type <model_type> --output <path/to/output>
```

For example:
```bash
python scripts/export_onnx_model.py --checkpoint sam_vit_h_4b8939.pth --model-type vit_h --output sam_mask_decoder.onnx
```

Sources: [README.md:88-96]()

### ONNX Model Architecture

```mermaid
flowchart LR
    subgraph "Python Process"
        A["Input Image"] --> B["Image Encoder\n(PyTorch)"]
        B --> C["Image Embeddings"]
    end
    
    subgraph "ONNX Runtime"
        D["User Prompts"] --> E["Prompt Encoder\n(ONNX)"]
        E --> F["Prompt Embeddings"]
        C --> G["Mask Decoder\n(ONNX)"]
        F --> G
        G --> H["Output Masks"]
    end
```

The ONNX export breaks the model into two parts:
1. The image encoder remains in PyTorch and pre-computes image embeddings
2. The prompt encoder and mask decoder are exported to ONNX for efficient inference

Sources: [README.md:88-95]()

## Working with Different Model Sizes

SAM offers three model sizes that balance accuracy and computational requirements:

| Model Type | Description | Checkpoint Size | Performance |
|------------|-------------|-----------------|------------|
| `vit_h` (default) | ViT-H SAM model | 2.4 GB | Highest accuracy, slowest |
| `vit_l` | ViT-L SAM model | 1.2 GB | Good balance of accuracy and speed |
| `vit_b` | ViT-B SAM model | 375 MB | Fastest, lower accuracy |

To use a specific model:

```python
# Import the model registry
from segment_anything import sam_model_registry

# Load a specific model size
sam = sam_model_registry["vit_l"](checkpoint="sam_vit_l_0b3195.pth")

# Continue with SamPredictor or SamAutomaticMaskGenerator as normal
predictor = SamPredictor(sam)
```

Sources: [README.md:101-115]()

## Tips and Best Practices

1. **Compute Embeddings Once**: When using `SamPredictor`, call `set_image()` once and then make multiple prompt-based predictions, rather than reloading the image for each prediction.

2. **Prompt Selection**:
   - Point prompts work well for smaller, clear objects
   - Box prompts are better for larger objects or when points don't give satisfactory results
   - Combining points and boxes often gives the best results

3. **Multiple Mask Output**: Set `multimask_output=True` to get several alternative mask predictions, then choose the best one.

4. **Automatic Mask Generator Performance**:
   - Decrease `points_per_side` for faster processing
   - Increase `pred_iou_thresh` and `stability_score_thresh` for higher quality masks
   - If you're getting too many small masks, increase `min_mask_region_area`

5. **Memory Optimization**: If you encounter memory issues, especially with the ViT-H model:
   - Use a smaller model like ViT-L or ViT-B
   - Process images in smaller batches
   - Reduce image resolution (but be aware this may affect quality)

Sources: [notebooks/predictor_example.ipynb:30-40](), [notebooks/automatic_mask_generator_example.ipynb:25-30]()

## Visualization Utilities

For displaying masks and prompts in notebooks or applications, you can use these helper functions:

```python
# For displaying masks
def show_mask(mask, ax, random_color=False):
    color = np.random.random(3) if random_color else np.array([30/255, 144/255, 255/255])
    h, w = mask.shape[-2:]
    mask_image = mask.reshape(h, w, 1) * color.reshape(1, 1, -1)
    ax.imshow(mask_image)
    
# For displaying points
def show_points(coords, labels, ax, marker_size=375):
    pos_points = coords[labels==1]
    neg_points = coords[labels==0]
    ax.scatter(pos_points[:, 0], pos_points[:, 1], color='green', marker='*', s=marker_size)
    ax.scatter(neg_points[:, 0], neg_points[:, 1], color='red', marker='*', s=marker_size)
    
# For displaying boxes
def show_box(box, ax):
    x0, y0 = box[0], box[1]
    w, h = box[2] - box[0], box[3] - box[1]
    ax.add_patch(plt.Rectangle((x0, y0), w, h, edgecolor='green', facecolor=(0,0,0,0), lw=2))
```

Sources: [notebooks/predictor_example.ipynb:145-170]()

## SAM Output Format

When working with SAM's output, it's important to understand the mask data format:

### SamPredictor Output

The `predict()` method returns three values:
1. `masks`: A tensor of shape [num_masks, H, W] with boolean values
2. `scores`: A list of prediction confidence scores
3. `logits`: Raw logits that can be used for further refinement

### SamAutomaticMaskGenerator Output

The `generate()` method returns a list of dictionaries, each with:

```python
{
    "segmentation": np.ndarray,  # Binary mask
    "area": int,                 # Area of mask in pixels
    "bbox": [x, y, w, h],        # Bounding box in XYWH format
    "predicted_iou": float,      # Predicted IoU score
    "stability_score": float,    # Mask stability score
    "crop_box": [x, y, w, h],    # Crop box used to generate the mask
    "point_coords": [[x, y]],    # Point coordinates used to generate the mask
}
```

For storing masks in COCO format:

```python
from pycocotools import mask as mask_utils

# Convert mask to RLE format
rle = mask_utils.encode(np.asfortranarray(mask.astype(np.uint8)))
rle["counts"] = rle["counts"].decode("utf-8")  # Convert to string for JSON serialization

# Later, to decode the mask
mask = mask_utils.decode(rle)
```

Sources: [README.md:118-155]()

## Integration with Existing Workflows

```mermaid
flowchart LR
    subgraph "Data Preparation"
        A["Raw Images"] --> B["Preprocessing"]
        B --> C["Input Images"]
    end
    
    subgraph "SAM Processing"
        C --> D["Interactive\nSegmentation\nSamPredictor"]
        C --> E["Automatic\nSegmentation\nSamAutomaticMaskGenerator"]
        D --> F["Selected Masks"]
        E --> G["All Possible Masks"]
    end
    
    subgraph "Downstream Tasks"
        F --> H["Training Data\nPreparation"]
        G --> I["Object Detection"]
        F --> J["Image Editing"]
        G --> K["Scene Understanding"]
    end
```

SAM can be integrated into various computer vision workflows:

1. **Data Annotation**: Use `SamPredictor` to speed up manual annotation of training data
2. **Pre-processing for Other Models**: Use generated masks to isolate objects before further processing
3. **Image Editing**: Extract objects using masks for compositing, removal, or enhancement
4. **Medical Imaging**: Segment anatomical structures with point or box prompts
5. **Robotics**: Identify objects of interest through prompts for pick-and-place operations

Sources: [README.md:20-30]()

## Common Issues and Solutions

1. **Model Loading Errors**:
   - Ensure you're using the correct model type with its matching checkpoint
   - Check that you have enough RAM/VRAM for the model (especially for vit_h)

2. **Slow Performance**:
   - The first prediction is slower due to model initialization
   - Use batched processing when possible
   - Consider using a smaller model or the ONNX export for deployment

3. **Unsatisfactory Masks**:
   - Try different prompt types or combinations
   - Adjust parameters for `SamAutomaticMaskGenerator`
   - Enable `multimask_output` and select the best mask from alternatives

4. **Memory Issues**:
   - Process large images in tiles
   - Use a smaller model variant
   - Reduce batch sizes when processing multiple images

5. **ONNX Export Problems**:
   - Use the latest stable version of PyTorch for export
   - Check compatibility with your target runtime

Sources: [README.md:95-100](), [notebooks/predictor_example.ipynb:40-50](), [notebooks/automatic_mask_generator_example.ipynb:30-40]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/export_onnx_model.py](scripts/export_onnx_model.py)

</details>



This document outlines the various options for deploying the Segment Anything Model (SAM) in different environments. It covers deployment through Python APIs, exporting to ONNX format for broader compatibility, and running SAM in web browsers. For specific details on ONNX export options, see [ONNX Export](#5.1), and for information about the web demo application, see [Web Demo](#5.2).

## Deployment Options

SAM provides multiple deployment options depending on your use case, performance requirements, and target environment:

```mermaid
flowchart TD
    subgraph "SAM Deployment Options"
        A["SAM PyTorch Model"] --> B["Python API Deployment"]
        A --> C["ONNX Export"]
        C --> D["Browser Deployment"]
        C --> E["Mobile/Edge Deployment"]
        C --> F["Server Deployment"]
    end

    subgraph "Python API Options"
        B --> BA["SamPredictor"]
        B --> BB["SamAutomaticMaskGenerator"]
    end

    subgraph "ONNX Deployment"
        C --> CA["Standard ONNX Model"]
        C --> CB["Quantized ONNX Model"]
    end
```

**Diagram: SAM Deployment Options**

Sources: [README.md:87-99]()</file>

## Python API Deployment

The most straightforward deployment option is using SAM directly within Python applications through its provided APIs. This approach is ideal for server-side applications or local tools where you have control over the environment.

### Using SamPredictor

The `SamPredictor` class provides an interface for interactive segmentation with user-defined prompts:

```python
from segment_anything import SamPredictor, sam_model_registry
sam = sam_model_registry["<model_type>"](checkpoint="<path/to/checkpoint>")
predictor = SamPredictor(sam)
predictor.set_image(<your_image>)
masks, _, _ = predictor.predict(<input_prompts>)
```

### Using SamAutomaticMaskGenerator

For automatic generation of all potential masks in an image without user prompts:

```python
from segment_anything import SamAutomaticMaskGenerator, sam_model_registry
sam = sam_model_registry["<model_type>"](checkpoint="<path/to/checkpoint>")
mask_generator = SamAutomaticMaskGenerator(sam)
masks = mask_generator.generate(<your_image>)
```

### Command Line Interface

For quick mask generation from the command line:

```bash
python scripts/amg.py --checkpoint <path/to/checkpoint> --model-type <model_type> --input <image_or_folder> --output <path/to/output>
```

Sources: [README.md:53-80]()</file>

## ONNX Export and Deployment

Exporting SAM to ONNX format enables deployment across various environments that support ONNX runtime, including browsers, mobile devices, and edge computing platforms.

### ONNX Export Process

```mermaid
flowchart TD
    A["SAM PyTorch Model"] --> B["export_onnx_model.py"]
    B --> C["ONNX Model"]
    
    C -.-> D["Optional Quantization"]
    D -.-> E["Quantized ONNX Model"]
    
    subgraph "Export Script Components"
        F["sam_model_registry"]
        G["SamOnnxModel"]
        H["torch.onnx.export"]
    end
    
    B --> F
    B --> G
    B --> H
```

**Diagram: SAM ONNX Export Process**

Sources: [scripts/export_onnx_model.py:97-167]()</file>

### Export Command

The lightweight mask decoder can be exported to ONNX format using:

```bash
python scripts/export_onnx_model.py --checkpoint <path/to/checkpoint> --model-type <model_type> --output <path/to/output>
```

### Export Options

The export script offers several customization options:

| Parameter | Description |
|-----------|-------------|
| `--checkpoint` | Path to the SAM model checkpoint |
| `--output` | Filename to save the ONNX model |
| `--model-type` | Type of SAM model (default, vit_h, vit_l, vit_b) |
| `--return-single-mask` | Export model that returns only the best mask |
| `--opset` | ONNX opset version to use (default: 17) |
| `--quantize-out` | Optional path to save a quantized version of the model |
| `--gelu-approximate` | Replace GELU with tanh approximations |
| `--use-stability-score` | Use stability score instead of predicted quality score |
| `--return-extra-metrics` | Return additional metrics (stability scores, areas, etc.) |

Sources: [scripts/export_onnx_model.py:22-94]()</file>

### ONNX Model Architecture

```mermaid
graph TD
    subgraph "ONNX Model Interface"
        A["Inputs"] --> M["SAM ONNX Model"]
        M --> B["Outputs"]
    end

    subgraph "Input Components"
        A --> C["image_embeddings"]
        A --> D["point_coords"]
        A --> E["point_labels"]
        A --> F["mask_input"]
        A --> G["has_mask_input"]
        A --> H["orig_im_size"]
    end

    subgraph "Output Components"
        B --> I["masks"]
        B --> J["iou_predictions"]
        B --> K["low_res_masks"]
    end
```

**Diagram: SAM ONNX Model Interface**

Sources: [scripts/export_onnx_model.py:122-141]()</file>

### Using the Exported ONNX Model

The exported ONNX model expects specific inputs:
- `image_embeddings`: Output from the image encoder (which is not part of the ONNX model)
- `point_coords`: Coordinates of input points
- `point_labels`: Labels for input points
- `mask_input`: Optional input mask
- `has_mask_input`: Boolean indicating if a mask input is provided
- `orig_im_size`: Original image dimensions

And produces the following outputs:
- `masks`: Binary mask predictions
- `iou_predictions`: Predicted IoU scores for masks
- `low_res_masks`: Low-resolution mask outputs

Sources: [scripts/export_onnx_model.py:130-142]()</file>

## Web Browser Deployment

SAM can be deployed in web browsers using the exported ONNX model and ONNX Runtime Web.

### Web Demo Architecture

```mermaid
graph TD
    subgraph "Browser Environment"
        A["Web Interface"] --> B["ONNX Runtime Web"]
        B --> C["SAM ONNX Model"]
        D["Image"] --> E["Image Preprocessing"]
        E --> F["Feature Extraction"]
        F --> G["Image Embeddings"]
        G --> C
        A --> H["User Prompts"] --> C
        C --> I["Predicted Masks"]
        I --> A
    end
```

**Diagram: Web Demo Architecture**

Sources: [README.md:97-99]()</file>

### Web Demo Implementation

The SAM repository includes a React-based web demo in the `demo/` folder that demonstrates how to:
- Load and run the ONNX model in a browser
- Process images and generate embeddings
- Handle user interactions for prompts
- Visualize the segmentation masks

The web demo uses multithreading to maintain a responsive interface while performing model inference.

Sources: [README.md:97-99]()</file>

## Performance Considerations

### Model Size Options

SAM offers three model variants with different backbone sizes:

| Model Type | Description | Checkpoint |
|------------|-------------|------------|
| `default` or `vit_h` | ViT-H SAM model (largest) | sam_vit_h_4b8939.pth |
| `vit_l` | ViT-L SAM model (medium) | sam_vit_l_0b3195.pth |
| `vit_b` | ViT-B SAM model (smallest) | sam_vit_b_01ec64.pth |

Smaller models sacrifice some accuracy for faster inference and lower memory requirements.

Sources: [README.md:101-114]()</file>

### Optimization Techniques

Several options are available to optimize model performance:

1. **Model Quantization**
   - The ONNX export script provides options to quantize the model
   - Reduces model size and improves inference speed
   - Use the `--quantize-out` parameter with the export script

2. **Single Mask Return**
   - For high-resolution images, returning only the best mask can improve runtime
   - Use the `--return-single-mask` parameter with the export script

3. **GELU Approximation**
   - Replace GELU operations with approximations using tanh
   - Useful for runtimes with slow or unimplemented erf operations
   - Use the `--gelu-approximate` parameter with the export script

Sources: [scripts/export_onnx_model.py:42-74]()</file>

## Deployment Workflow Summary

```mermaid
flowchart LR
    subgraph "Development Environment"
        A["SAM PyTorch Model"] --> B["Python Development/Testing"]
        A --> C["ONNX Export"]
    end
    
    subgraph "Deployment Targets"
        C --> D["Python Server Deployment"]
        C --> E["Web Browser Deployment"]
        C --> F["Mobile/Edge Deployment"]
    end
    
    subgraph "User Interfaces"
        D --> G["API Endpoints"]
        E --> H["Interactive Web Demo"]
        F --> I["Mobile Applications"]
    end
```

**Diagram: SAM Deployment Workflow**

Sources: [README.md:87-99]()</file>

## Required Dependencies

Depending on your deployment target, different dependencies are required:

### Python API Deployment
- Python ≥ 3.8
- PyTorch ≥ 1.7
- TorchVision ≥ 0.8

### Additional Dependencies
- OpenCV (for mask post-processing)
- pycocotools (for COCO format)
- matplotlib (for visualization)
- ONNX Runtime (for running ONNX models)
- ONNX (for export)

### Web Deployment
- ONNX Runtime Web
- Web application framework (e.g., React)

Sources: [README.md:30-51]()</file>

---

# Page: ONNX Export

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/automatic_mask_generator_example.ipynb](notebooks/automatic_mask_generator_example.ipynb)
- [notebooks/onnx_model_example.ipynb](notebooks/onnx_model_example.ipynb)
- [notebooks/predictor_example.ipynb](notebooks/predictor_example.ipynb)
- [scripts/export_onnx_model.py](scripts/export_onnx_model.py)
- [segment_anything/modeling/image_encoder.py](segment_anything/modeling/image_encoder.py)
- [segment_anything/utils/onnx.py](segment_anything/utils/onnx.py)

</details>



This page documents the process of exporting the Segment Anything Model (SAM) to ONNX format and using the exported model. The ONNX export functionality allows for deploying SAM's prompt encoder and mask decoder components to different platforms that support the ONNX runtime, while excluding the computationally intensive image encoder which is best run separately.

For information about the core SAM architecture, see [SAM Model Architecture](#3.1). For details on using the model without ONNX, see [SamPredictor](#3.2).

## Overview of ONNX Export

ONNX (Open Neural Network Exchange) is an open format for representing deep learning models. SAM's ONNX export feature enables:

1. Running the prompt encoder and mask decoder on various platforms, including web browsers
2. Separating the image embedding computation (which is more computationally intensive) from the interactive prompting
3. Optimizing mask generation for inference in resource-constrained environments

```mermaid
flowchart TD
    subgraph "SAM Pipeline with ONNX"
        A["Input Image"] --> B["Image Encoder (PyTorch)"]
        B --> C["Image Embeddings"]
        C --> D["ONNX Exported Model"]
        E["User Prompts (points/boxes)"] --> D
        D --> F["Predicted Masks"]
    end

    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333,stroke-width:2
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

Sources:
- [scripts/export_onnx_model.py]()
- [notebooks/onnx_model_example.ipynb]()

## Components Exported to ONNX

The ONNX export process only exports specific components of the SAM model. This architectural decision allows for efficient deployment while maintaining performance.

```mermaid
flowchart TD
    subgraph "SAM Full Architecture"
        I["Input Image"] --> IE["Image Encoder (ViT)"]
        IE --> EMB["Image Embeddings"]
        EMB --> MD["Mask Decoder"]
        PE["Prompt Encoder"] --> MD
        P["Prompts (points/boxes/masks)"] --> PE
        MD --> M["Predicted Masks"]
    end
    
    subgraph "ONNX Export Scope" 
        EMB2["Image Embeddings"] -.-> MD2["Mask Decoder"]
        PE2["Prompt Encoder"] --> MD2
        P2["Prompts (points/boxes/masks)"] --> PE2
        MD2 --> M2["Predicted Masks"]
        PP["Post-processing"] --> M2
    end
    
    EMB --> EMB2
    
    style PE2 fill:#f5f5f5,stroke:#333
    style MD2 fill:#f5f5f5,stroke:#333
    style PP fill:#f5f5f5,stroke:#333
    style EMB2 fill:#f5f5f5,stroke:#333
    style P2 fill:#f5f5f5,stroke:#333
    style M2 fill:#f5f5f5,stroke:#333
```

The components exported to ONNX include:
- **Prompt Encoder**: Processes input prompts (points, boxes, or existing masks)
- **Mask Decoder**: Generates mask predictions based on image embeddings and encoded prompts
- **Mask Post-processing**: Resizes and prepares the final masks

The heavy **Image Encoder** (ViT) is excluded from the ONNX export, as it's typically run once per image and is more efficiently executed separately on GPU.

Sources:
- [segment_anything/utils/onnx.py:17-144]()
- [scripts/export_onnx_model.py:110-166]()

## Exporting to ONNX Format

SAM models can be exported to ONNX format using the export script or programmatically. The export process creates an ONNX model that takes image embeddings and prompts as inputs and outputs predicted masks.

### Using the Export Script

The primary method to export a SAM model to ONNX is using the export script:

```
python scripts/export_onnx_model.py \
  --checkpoint path/to/sam_checkpoint.pth \
  --output sam_onnx_model.onnx \
  --model-type vit_h \
  --return-single-mask
```

| Option | Description | Default |
|--------|-------------|---------|
| `--checkpoint` | Path to the SAM model checkpoint | Required |
| `--output` | Path to save the ONNX model | Required |
| `--model-type` | SAM model type (`vit_h`, `vit_l`, `vit_b`) | Required |
| `--return-single-mask` | Return only the best mask instead of multiple masks | False |
| `--opset` | ONNX opset version to use (must be ≥11) | 17 |
| `--quantize-out` | Path to save a quantized model (if specified) | None |
| `--gelu-approximate` | Replace GELU with tanh approximation | False |
| `--use-stability-score` | Use stability score instead of predicted quality | False |
| `--return-extra-metrics` | Return additional metrics (slower for high-res) | False |

Sources:
- [scripts/export_onnx_model.py:22-94]()

### Programmatic Export

For more control, you can export the model programmatically:

```python
from segment_anything import sam_model_registry
from segment_anything.utils.onnx import SamOnnxModel
import torch

# Load the SAM model
sam = sam_model_registry["vit_h"](checkpoint="sam_vit_h_4b8939.pth")

# Create the ONNX model wrapper
onnx_model = SamOnnxModel(
    model=sam,
    return_single_mask=True,
    use_stability_score=False,
    return_extra_metrics=False,
)

# Set up dummy inputs
dummy_inputs = {
    "image_embeddings": torch.randn(1, embed_dim, *embed_size),
    "point_coords": torch.randint(0, 1024, (1, 5, 2)),
    "point_labels": torch.randint(0, 4, (1, 5)),
    "mask_input": torch.randn(1, 1, *mask_input_size),
    "has_mask_input": torch.tensor([1]),
    "orig_im_size": torch.tensor([1500, 2250]),
}

# Export to ONNX
torch.onnx.export(
    onnx_model,
    tuple(dummy_inputs.values()),
    "sam_onnx_model.onnx",
    opset_version=17,
    input_names=list(dummy_inputs.keys()),
    output_names=["masks", "iou_predictions", "low_res_masks"],
    dynamic_axes={"point_coords": {1: "num_points"}, "point_labels": {1: "num_points"}},
)
```

Sources:
- [notebooks/onnx_model_example.ipynb:234-274]()
- [scripts/export_onnx_model.py:97-166]()

### Quantization

You can optionally quantize the exported ONNX model to reduce its size and improve inference speed. This is especially useful for web deployment:

```python
from onnxruntime.quantization import QuantType
from onnxruntime.quantization.quantize import quantize_dynamic

quantize_dynamic(
    model_input="sam_onnx_model.onnx",
    model_output="sam_onnx_quantized_model.onnx",
    optimize_model=True,
    per_channel=False,
    reduce_range=False,
    weight_type=QuantType.QUInt8,
)
```

Sources:
- [notebooks/onnx_model_example.ipynb:293-301]()
- [scripts/export_onnx_model.py:187-201]()

## Using the ONNX Model

Using the exported ONNX model requires:
1. Computing image embeddings with the SAM image encoder
2. Preparing prompts in the correct format
3. Running the ONNX model with appropriate inputs
4. Post-processing the output masks

### Input Format

The ONNX model requires specific inputs in a format different from the standard `SamPredictor`:

| Input | Description | Shape | Type |
|-------|-------------|-------|------|
| `image_embeddings` | Output from image encoder | `[1, embed_dim, embed_h, embed_w]` | float32 |
| `point_coords` | Point/box coordinates in 1024×1024 space | `[1, num_points, 2]` | float32 |
| `point_labels` | Labels for points (0=neg, 1=pos, 2=box-tl, 3=box-br, -1=padding) | `[1, num_points]` | float32 |
| `mask_input` | Previous mask as input (zeros if none) | `[1, 1, 256, 256]` | float32 |
| `has_mask_input` | Indicator if mask input is used (0/1) | `[1]` | float32 |
| `orig_im_size` | Original image dimensions (H, W) | `[2]` | float32 |

The model produces three outputs:
- `masks`: The predicted masks, with shape `[1, 1, H, W]`
- `iou_predictions`: Predicted IoU scores
- `low_res_masks`: Low-resolution mask logits

Sources:
- [notebooks/onnx_model_example.ipynb:416-425]()
- [segment_anything/utils/onnx.py:108-144]()

### Workflow Example

The typical workflow for using the ONNX model involves:

```mermaid
sequenceDiagram
    participant App
    participant ImageEncoder as "SAM Image Encoder (PyTorch)"
    participant ONNXModel as "SAM ONNX Model"
    
    App->>ImageEncoder: Input image
    ImageEncoder->>App: Image embeddings
    Note over App: User provides prompt (points/boxes)
    App->>App: Transform coordinates to 1024×1024 space
    App->>ONNXModel: Image embeddings + Transformed prompts
    ONNXModel->>App: Predicted masks + IoU scores
    App->>App: Threshold masks and display
```

Sources:
- [notebooks/onnx_model_example.ipynb:359-399]()
- [notebooks/onnx_model_example.ipynb:426-529]()

### Code Example

Here's a simplified example of using the ONNX model:

```python
# 1. Compute image embeddings
sam = sam_model_registry["vit_h"](checkpoint="sam_vit_h_4b8939.pth")
sam.to(device="cuda")
predictor = SamPredictor(sam)
predictor.set_image(image)
image_embedding = predictor.get_image_embedding().cpu().numpy()

# 2. Initialize ONNX runtime session
import onnxruntime
ort_session = onnxruntime.InferenceSession("sam_onnx_model.onnx")

# 3. Prepare inputs
# Point input example
input_point = np.array([[500, 375]])
input_label = np.array([1])

# Transform points to the input space
onnx_coord = np.concatenate([input_point, np.array([[0.0, 0.0]])], axis=0)[None, :, :]
onnx_label = np.concatenate([input_label, np.array([-1])], axis=0)[None, :].astype(np.float32)
onnx_coord = predictor.transform.apply_coords(onnx_coord, image.shape[:2]).astype(np.float32)

# Create empty mask input
onnx_mask_input = np.zeros((1, 1, 256, 256), dtype=np.float32)
onnx_has_mask_input = np.zeros(1, dtype=np.float32)

# 4. Run the model
ort_inputs = {
    "image_embeddings": image_embedding,
    "point_coords": onnx_coord,
    "point_labels": onnx_label,
    "mask_input": onnx_mask_input,
    "has_mask_input": onnx_has_mask_input,
    "orig_im_size": np.array(image.shape[:2], dtype=np.float32)
}

masks, iou_predictions, low_res_masks = ort_session.run(None, ort_inputs)

# 5. Post-process the output
masks = masks > sam.mask_threshold  # Convert to binary mask
```

Sources:
- [notebooks/onnx_model_example.ipynb:377-528]()

## Performance Considerations

When using the ONNX exported model, consider the following performance aspects:

1. **Image Encoder Separation**: The image encoder (heaviest part) is excluded from the ONNX export and should be run separately, typically on GPU.

2. **Quantization Benefits**: Quantizing the model can significantly reduce size and improve inference speed, especially for web deployment.

3. **Single vs. Multiple Masks**: The `return_single_mask` option improves performance for high-resolution images by avoiding upscaling multiple mask candidates.

4. **GELU Approximation**: The `gelu-approximate` option can improve performance on runtimes that have slow or unimplemented erf operations.

5. **Extra Metrics**: Returning extra metrics can slow down processing for high-resolution outputs.

The ONNX export process is specifically designed to enable efficient interactive segmentation where the image is processed once, and then various prompts can be quickly processed without recomputing the image embeddings.

Sources:
- [scripts/export_onnx_model.py:42-94]()
- [notebooks/onnx_model_example.ipynb:282-301]()

## Deployment Scenarios

The ONNX exported model is particularly useful in these scenarios:

1. **Web Applications**: The lightweight ONNX model can run in web browsers using ONNX Web Runtime, while the image encoder can run on a server or using WebGL.

2. **Mobile Devices**: The separation of components allows for efficient deployment on resource-constrained devices.

3. **Multi-framework Environments**: Organizations using multiple ML frameworks can integrate SAM into their existing pipelines.

4. **Edge Devices**: Quantized models can run efficiently on edge devices with limited computing resources.

```mermaid
flowchart TD
    subgraph "ONNX Deployment Options"
        A["SAM ONNX Model"]
        A --> B["Web Browser (ONNX Web Runtime)"]
        A --> C["Mobile App (ONNX Mobile Runtime)"]
        A --> D["Server (ONNX Runtime)"]
        A --> E["Edge Devices (Quantized Model)"]
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
```

Sources:
- [notebooks/onnx_model_example.ipynb:17-27]()
- [scripts/export_onnx_model.py:62-73]()

## Technical Implementation Details

The ONNX export functionality is built around the `SamOnnxModel` class, which wraps the standard SAM model and makes necessary adaptations for ONNX compatibility.

### SamOnnxModel Structure

The `SamOnnxModel` class includes:

1. **Point embedding**: Adapts the prompt encoder's point embedding for ONNX tracing.
2. **Mask embedding**: Processes mask inputs for the model.
3. **Mask postprocessing**: Handles resizing masks to the original image dimensions.
4. **Mask selection**: Implements logic for selecting the best mask when `return_single_mask` is enabled.

Key implementation details:

```python
class SamOnnxModel(nn.Module):
    def __init__(
        self,
        model: Sam,
        return_single_mask: bool,
        use_stability_score: bool = False,
        return_extra_metrics: bool = False,
    ) -> None:
        # Initialize with the SAM model and export options
        # ...
        
    def forward(
        self,
        image_embeddings: torch.Tensor,
        point_coords: torch.Tensor,
        point_labels: torch.Tensor,
        mask_input: torch.Tensor,
        has_mask_input: torch.Tensor,
        orig_im_size: torch.Tensor,
    ):
        # Embed points and masks
        # Run mask decoder
        # Apply post-processing
        # Return masks and metrics
        # ...
```

The implementation avoids control flow operations that might not be compatible with ONNX export and uses tensor operations that can be properly traced.

Sources:
- [segment_anything/utils/onnx.py:17-144]()

## Troubleshooting Common Issues

When exporting or using SAM in ONNX format, you might encounter these common issues:

1. **ONNX Version Compatibility**: Ensure the ONNX opset version (default 17) is compatible with your runtime environment. Use the `--opset` parameter to select a different version if needed.

2. **Input Preparation**: The ONNX model requires inputs in a specific format. Most errors are related to incorrect input shapes or types.

3. **Point Coordinates**: Remember that point coordinates must be transformed to the model's 1024×1024 coordinate space before being passed to the ONNX model.

4. **Padding Points**: For box inputs or when no points are provided, padding points with label -1 must be included.

5. **Quantization Issues**: If the quantized model produces incorrect results, try using the non-quantized version which might be more accurate but slower.

Sources:
- [notebooks/onnx_model_example.ipynb:416-425]()
- [notebooks/onnx_model_example.ipynb:451-464]()

## Conclusion

The ONNX export functionality in SAM provides a flexible way to deploy the interactive segmentation capabilities of the model across various platforms. By separating the one-time image embedding computation from the interactive prompting process, it enables efficient workflows for real-time segmentation applications.

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/src/App.tsx](demo/src/App.tsx)
- [demo/src/components/Stage.tsx](demo/src/components/Stage.tsx)
- [demo/src/components/Tool.tsx](demo/src/components/Tool.tsx)

</details>



The Segment Anything Web Demo is a front-end React application that demonstrates the capabilities of the Segment Anything Model (SAM) running directly in the browser. This page documents the web demo architecture, how it works, and how to run and customize it. For information about ONNX export that is used by the web demo, see [ONNX Export](#5.1).

## Overview

The web demo showcases SAM's real-time segmentation capabilities by running the model directly in the browser using WebAssembly. The demo allows users to move their cursor over an image, and the model predicts object masks in real-time based on the cursor position.

```mermaid
flowchart TB
    subgraph "Client Browser"
        direction TB
        ReactApp["React Web App"]
        ONNXRuntime["ONNX Runtime Web"]
        WebAssembly["WebAssembly/WASM"]
        
        ReactApp --> ONNXRuntime
        ONNXRuntime --> WebAssembly
    end
    
    Image["Pre-computed Image"]
    Embedding["Pre-computed Embedding (.npy)"]
    Model["SAM ONNX Model"]
    
    Image --> ReactApp
    Embedding --> ReactApp
    Model --> ONNXRuntime
```

Sources: [demo/README.md:1-23](), [demo/src/App.tsx:21-23]()

## Architecture

The web demo is structured as a React application that loads a pre-computed image embedding and runs the SAM ONNX model directly in the browser. It uses multithreading with Web Workers and SIMD128 optimizations for performance.

```mermaid
classDiagram
    class App {
        +loadImage()
        +loadNpyTensor()
        +runONNX()
    }
    
    class Stage {
        +handleMouseMove()
        +getClick()
    }
    
    class Tool {
        +render image
        +render mask
    }
    
    class onnxModelAPI {
        +modelData()
    }
    
    class maskUtils {
        +onnxMaskToImage()
    }
    
    class scaleHelper {
        +handleImageScale()
    }
    
    App --> Stage : renders
    Stage --> Tool : renders
    App --> onnxModelAPI : formats input
    App --> maskUtils : processes output
    App --> scaleHelper : scales image
```

Sources: [demo/README.md:96-123](), [demo/src/App.tsx:25-130](), [demo/src/components/Stage.tsx:1-49](), [demo/src/components/Tool.tsx:1-73]()

## Key Components

### App Component

The `App` component serves as the main entry point and is responsible for:

1. Initializing the ONNX model
2. Loading the pre-computed image embedding
3. Running the model when the user interacts with the image
4. Processing the model output to generate a visual mask

Sources: [demo/src/App.tsx:25-130](), [demo/README.md:98-103]()

### Stage Component

The `Stage` component manages user interactions:

1. Captures mouse movements over the image
2. Converts cursor coordinates to the proper scale
3. Generates click prompts for the model
4. Updates the application state to trigger model inference

Sources: [demo/src/components/Stage.tsx:13-47](), [demo/README.md:104-107]()

### Tool Component

The `Tool` component handles the visualization:

1. Renders the input image
2. Overlays the predicted mask on top of the image
3. Manages image scaling to fit the viewport

Sources: [demo/src/components/Tool.tsx:12-73](), [demo/README.md:108-111]()

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Stage as "Stage Component"
    participant App as "App Component"
    participant ONNXModel as "ONNX Runtime"
    participant Tool as "Tool Component"
    
    Note over App: On initialization
    App->>App: Load image
    App->>App: Load embedding (.npy)
    App->>ONNXModel: Initialize ONNX model
    
    Note over User: During interaction
    User->>Stage: Move mouse over image
    Stage->>App: Generate click prompt
    App->>ONNXModel: Run inference with prompt
    ONNXModel->>App: Return mask prediction
    App->>Tool: Update mask image
    Tool->>User: Display mask overlay
```

Sources: [demo/src/App.tsx:38-96](), [demo/src/components/Stage.tsx:19-37](), [demo/src/components/Tool.tsx:12-70]()

## Running the Web Demo

### Prerequisites

1. Pre-computed image embedding (.npy file)
2. Quantized ONNX model 
3. Node.js and Yarn

### Installation and Setup

1. Install Yarn:
   ```
   npm install --g yarn
   ```

2. Build and run the application:
   ```
   yarn && yarn start
   ```

3. Navigate to http://localhost:8081/

Sources: [demo/README.md:7-23]()

## Customizing the Web Demo

The web demo can be customized by replacing the image, embedding, and model files. The process involves:

1. Exporting new image embeddings
2. Updating file paths in the application

### Exporting New Image Embeddings

Using the SAM Python API, you can generate embeddings for new images:

1. Initialize the predictor:
   ```python
   sam = sam_model_registry[model_type](checkpoint=checkpoint)
   sam.to(device='cuda')
   predictor = SamPredictor(sam)
   ```

2. Set your image and export the embedding:
   ```python
   image = cv2.imread('your_image.jpg')
   predictor.set_image(image)
   image_embedding = predictor.get_image_embedding().cpu().numpy()
   np.save("your_embedding.npy", image_embedding)
   ```

Sources: [demo/README.md:25-46]()

### Updating File Paths

Update the following constants in `App.tsx`:

```typescript
const IMAGE_PATH = "/assets/data/your_image.jpg";
const IMAGE_EMBEDDING = "/assets/data/your_embedding.npy";
const MODEL_DIR = "/model/sam_onnx_quantized_example.onnx";
```

Sources: [demo/README.md:73-81](), [demo/src/App.tsx:21-23]()

## Technical Requirements

### ONNX Multithreading with SharedArrayBuffer

The web demo uses multithreading for performance, which requires specific HTTP headers for cross-origin isolation:

```
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Embedder-Policy: credentialless
```

These headers enable the use of `SharedArrayBuffer` which is necessary for multithreaded WebAssembly execution.

Sources: [demo/README.md:83-94]()

## Implementation Details

### Image Scaling

The demo rescales input images to have their longest side at 1024 pixels, which is the expected input size for the SAM model:

```typescript
const { height, width, samScale } = handleImageScale(img);
setModelScale({
  height: height,  // original image height
  width: width,    // original image width
  samScale: samScale, // scaling factor for image with longest side 1024
});
```

Sources: [demo/src/App.tsx:64-78](), [demo/README.md:122-123]()

### Mask Generation Process

1. User moves cursor over the image
2. Click position is converted to model input coordinates
3. Model input is formatted with the click coordinates and image embedding
4. ONNX model runs inference to generate a mask
5. Output mask array is converted to an image for display

```mermaid
flowchart LR
    MouseMove["Mouse Move Event"] --> ClickCoords["Click Coordinates"]
    ClickCoords --> ModelInput["Format Model Input"]
    ImageEmbedding["Image Embedding"] --> ModelInput
    ModelInput --> ONNXRun["Run ONNX Model"]
    ONNXRun --> MaskArray["Mask Array Output"]
    MaskArray --> ImageConversion["Convert to Image"]
    ImageConversion --> DisplayMask["Display Mask Overlay"]
```

Sources: [demo/src/components/Stage.tsx:19-37](), [demo/src/App.tsx:97-125]()

## File Structure

| File | Purpose |
|------|---------|
| `App.tsx` | Main application component, handles model initialization and inference |
| `Stage.tsx` | Manages user interactions and click generation |
| `Tool.tsx` | Handles image and mask rendering |
| `helpers/maskUtils.tsx` | Converts model output to displayable image |
| `helpers/onnxModelAPI.tsx` | Formats inputs for the ONNX model |
| `helpers/scaleHelper.tsx` | Handles image scaling for SAM |

Sources: [demo/README.md:96-123]()

## Limitations and Considerations

1. The web demo only works with pre-computed image embeddings, which must be generated in advance.
2. It requires the appropriate HTTP headers for cross-origin isolation.
3. Performance depends on the client device's capabilities, as the model runs entirely in the browser.
4. The demo uses a quantized ONNX model for better performance in the browser environment.

Sources: [demo/README.md:3](), [demo/README.md:83-94]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/amg.py](scripts/amg.py)
- [scripts/export_onnx_model.py](scripts/export_onnx_model.py)
- [segment_anything/build_sam.py](segment_anything/build_sam.py)

</details>



This page documents the command-line tools available in the Segment Anything Model (SAM) repository. These tools provide convenient ways to perform batch processing with SAM without writing custom code. For information about using SAM programmatically, see [Core Components](#3).

The repository provides two main command-line tools:
1. **Automatic Mask Generator** (`amg.py`) - Generates segmentation masks for all objects in images
2. **ONNX Export** (`export_onnx_model.py`) - Exports SAM models to ONNX format for deployment

## Overview

```mermaid
flowchart TD
    subgraph "Command Line Tools"
        direction LR
        AMG["amg.py\n(Automatic Mask Generator)"]
        ONNX["export_onnx_model.py\n(ONNX Exporter)"]
    end
    
    subgraph "Core SAM Components"
        SAM["Sam Model"]
        SamAMG["SamAutomaticMaskGenerator"]
        SamOnnx["SamOnnxModel"]
    end
    
    AMG --> SamAMG --> SAM
    ONNX --> SamOnnx --> SAM
    
    subgraph "Outputs"
        PNG["PNG Masks"]
        CSV["Metadata CSV"]
        JSON["JSON Masks (RLE)"]
        ONNX_FILE["ONNX Model"]
        QUANT["Quantized ONNX Model"]
    end
    
    AMG --> PNG
    AMG --> CSV
    AMG --> JSON
    ONNX --> ONNX_FILE
    ONNX --> QUANT
```

**Diagram: Command Line Tools System Overview**

Sources: [scripts/amg.py](), [scripts/export_onnx_model.py]()

## Automatic Mask Generator (amg.py)

The `amg.py` script runs SAM's automatic mask generator on images to produce segmentation masks without requiring user prompts. It can process individual images or entire directories, and can output masks in either PNG or COCO RLE format.

### Usage

```
python scripts/amg.py --input <input_path> --output <output_path> --model-type <model_type> --checkpoint <checkpoint_path> [options]
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `--input` | Path to an image or folder of images |
| `--output` | Directory where masks will be saved |
| `--model-type` | Model type: `default`, `vit_h`, `vit_l`, or `vit_b` |
| `--checkpoint` | Path to the SAM model checkpoint file |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--device` | `cuda` | Device to run inference on (`cuda` or `cpu`) |
| `--convert-to-rle` | `False` | Save masks as COCO RLEs in JSON format instead of PNGs |

Sources: [scripts/amg.py:16-64]()

### Automatic Mask Generator Settings

The following parameters control the behavior of the automatic mask generation:

| Parameter | Description |
|-----------|-------------|
| `--points-per-side` | Number of points to sample along each side of the image |
| `--points-per-batch` | Number of points to process simultaneously |
| `--pred-iou-thresh` | Minimum predicted IoU for a mask to be kept |
| `--stability-score-thresh` | Minimum stability score for a mask to be kept |
| `--stability-score-offset` | Offset applied when calculating stability score |
| `--box-nms-thresh` | NMS threshold for removing duplicate masks |
| `--crop-n-layers` | Number of crop layers for hierarchical mask generation |
| `--crop-nms-thresh` | NMS threshold across different crop layers |
| `--crop-overlap-ratio` | Overlap ratio between adjacent crops |
| `--crop-n-points-downscale-factor` | Factor to reduce points-per-side for each crop layer |
| `--min-mask-region-area` | Minimum area for mask regions in pixels |

Sources: [scripts/amg.py:66-149]()

### Output Format

When running in the default mode (without `--convert-to-rle`), the script creates a directory for each input image containing:

1. PNG files for each generated mask (one file per mask)
2. A `metadata.csv` file with information about each mask, including:
   - Mask ID
   - Area in pixels
   - Bounding box coordinates
   - Point coordinates used as prompt
   - Predicted IoU score
   - Stability score
   - Crop box coordinates

When using `--convert-to-rle`, a single JSON file is created for each input image containing the masks in COCO RLE format.

Sources: [scripts/amg.py:152-174](), [scripts/amg.py:211-232]()

### Workflow

```mermaid
flowchart TD
    START["Script Start"] --> LOAD["Load SAM Model\n(sam_model_registry)"]
    LOAD --> INIT["Initialize Automatic\nMask Generator"]
    INIT --> CHECK["Check Input Path"]
    
    CHECK -->|"Directory"| LIST["List Image Files"]
    CHECK -->|"Single File"| PROC["Process Single Image"]
    LIST --> FOREACH["For Each Image"]
    
    FOREACH --> READ["Read Image (CV2)"]
    READ --> GENERATE["Generate Masks\n(SamAutomaticMaskGenerator)"]
    
    GENERATE -->|"binary_mask mode"| PNG["Write PNG Files"]
    GENERATE -->|"coco_rle mode"| JSON["Write JSON File"]
    
    PNG --> NEXT["Process Next Image"]
    JSON --> NEXT
    
    NEXT --> |"More Images"| FOREACH
    NEXT --> |"Done"| END["End"]
    
    PROC --> READ
```

**Diagram: Automatic Mask Generator Workflow**

Sources: [scripts/amg.py:195-233]()

## ONNX Export Tool (export_onnx_model.py)

The `export_onnx_model.py` script exports SAM models to ONNX format, which enables deployment across various platforms and runtime environments. For more information about the ONNX format and its benefits, see [ONNX Export](#5.1).

### Usage

```
python scripts/export_onnx_model.py --checkpoint <checkpoint_path> --output <output_path> --model-type <model_type> [options]
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `--checkpoint` | Path to the SAM model checkpoint |
| `--output` | Path to save the ONNX model |
| `--model-type` | Model type: `default`, `vit_h`, `vit_l`, or `vit_b` |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--return-single-mask` | `False` | Export model that returns only the best mask instead of multiple masks |
| `--opset` | `17` | ONNX opset version (must be ≥11) |
| `--quantize-out` | `None` | If set, saves a quantized model at the specified path |
| `--gelu-approximate` | `False` | Use GELU approximation with tanh (useful for runtimes with slow/missing erf ops) |
| `--use-stability-score` | `False` | Use stability score instead of predicted mask quality |
| `--return-extra-metrics` | `False` | Return additional metrics (stability scores, areas, etc.) |

Sources: [scripts/export_onnx_model.py:22-94]()

### Export Process

```mermaid
flowchart TD
    START["Script Start"] --> LOAD["Load SAM Model\n(sam_model_registry)"]
    LOAD --> WRAP["Wrap with SamOnnxModel"]
    
    WRAP --> GELU{{"Use GELU\nApproximate?"}}
    GELU -->|"Yes"| REPLACE["Replace GELU with\nTanh Approximation"]
    GELU -->|"No"| DUMMY["Create Dummy Inputs"]
    REPLACE --> DUMMY
    
    DUMMY --> TEST["Test Model with\nDummy Inputs"]
    TEST --> EXPORT["Export to ONNX\n(torch.onnx.export)"]
    
    EXPORT --> VALIDATE["Validate with\nONNXRuntime"]
    
    VALIDATE --> QUANTIZE{{"Quantize?"}}
    QUANTIZE -->|"Yes"| QUANT["Quantize Model\n(quantize_dynamic)"]
    QUANTIZE -->|"No"| END["End"]
    QUANT --> END
```

**Diagram: ONNX Export Process Workflow**

Sources: [scripts/export_onnx_model.py:97-200]()

### Code Entity Relationships

```mermaid
classDiagram
    class export_onnx_model {
        +run_export()
        +to_numpy()
        +main()
    }
    
    class SamOnnxModel {
        +forward()
        +mask_decoder
        +model
    }
    
    class Sam {
        +image_encoder
        +prompt_encoder
        +mask_decoder
    }
    
    class sam_model_registry {
        +build_sam_vit_h
        +build_sam_vit_l
        +build_sam_vit_b
    }
    
    export_onnx_model --> sam_model_registry : uses
    export_onnx_model --> SamOnnxModel : creates
    SamOnnxModel --> Sam : wraps
    sam_model_registry --> Sam : builds
```

**Diagram: ONNX Export Code Entity Relationships**

Sources: [scripts/export_onnx_model.py:97-115](), [segment_anything/build_sam.py:47-52]()

## Common Examples

### Generating Masks for a Directory of Images

To generate masks for all images in a directory:

```bash
python scripts/amg.py \
  --input ./my_images/ \
  --output ./my_masks/ \
  --model-type vit_h \
  --checkpoint sam_vit_h_4b8939.pth \
  --device cuda
```

### Exporting a Model to ONNX Format

To export a SAM model to ONNX format:

```bash
python scripts/export_onnx_model.py \
  --checkpoint sam_vit_h_4b8939.pth \
  --output sam_onnx.onnx \
  --model-type vit_h
```

To also create a quantized version of the model:

```bash
python scripts/export_onnx_model.py \
  --checkpoint sam_vit_h_4b8939.pth \
  --output sam_onnx.onnx \
  --model-type vit_h \
  --quantize-out sam_onnx_quantized.onnx
```

Sources: [scripts/amg.py:236-238](), [scripts/export_onnx_model.py:174-201]()

## Integration with Overall System

The command line tools serve as high-level interfaces to the core SAM components. They provide convenient access to the functionality exposed by the Python API classes.

```mermaid
flowchart TD
    subgraph "Command Line Interfaces"
        AMG["amg.py"]
        ONNX["export_onnx_model.py"]
    end
    
    subgraph "High-Level Python API"
        SamAMG["SamAutomaticMaskGenerator"]
        SamOnnxModel["SamOnnxModel"]
    end
    
    subgraph "Core Model"
        SAM["Sam"]
        ImgEnc["ImageEncoderViT"]
        PromptEnc["PromptEncoder"]
        MaskDec["MaskDecoder"]
        SAM --- ImgEnc
        SAM --- PromptEnc
        SAM --- MaskDec
    end
    
    AMG --> SamAMG --> SAM
    ONNX --> SamOnnxModel --> SAM
    
    subgraph "Model Registry"
        registry["sam_model_registry"]
    end
    
    AMG --> registry --> SAM
    ONNX --> registry --> SAM
```

**Diagram: Command Line Tools Integration with Overall System**

Sources: [scripts/amg.py:195-201](), [scripts/export_onnx_model.py:107-115](), [segment_anything/build_sam.py:47-52]()

## Limitations and Considerations

1. **Memory Requirements**: The SAM model, especially the larger variants like `vit_h`, requires significant GPU memory. When processing high-resolution images, consider using a machine with adequate memory or switching to CPU execution with the `--device cpu` flag.

2. **Processing Speed**: Automatic mask generation can be time-consuming for large images or directories. Consider using the `--points-per-batch` parameter to optimize memory usage and speed.

3. **ONNX Compatibility**: When exporting to ONNX, certain operations might not be supported by all ONNX runtimes. The `--gelu-approximate` flag can help in some cases.

4. **Output Size**: The automatic mask generator can produce many masks per image. Consider using the filtering parameters like `--pred-iou-thresh` and `--stability-score-thresh` to reduce the number of masks.

Sources: [scripts/amg.py:67-149](), [scripts/export_onnx_model.py:69-84]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segment_anything/automatic_mask_generator.py](segment_anything/automatic_mask_generator.py)
- [segment_anything/modeling/image_encoder.py](segment_anything/modeling/image_encoder.py)
- [segment_anything/utils/onnx.py](segment_anything/utils/onnx.py)

</details>



This page covers advanced features and customization options for the Segment Anything Model (SAM), focusing on details that allow users to tune the model's behavior for specific use cases. For basic usage, refer to the [Getting Started](#2) page. For details about the core components, see [Core Components](#3).

## 1. Customizing Automatic Mask Generation

The `SamAutomaticMaskGenerator` class provides numerous parameters that can be fine-tuned to control mask generation behavior. Understanding these parameters is crucial for optimizing SAM's performance for specific applications.

```mermaid
flowchart TD
    subgraph "SamAutomaticMaskGenerator Workflow"
        A["Input Image"] --> B["Generate Point Grid"]
        B --> C["Process Points in Batches"]
        C --> D["Filter by Predicted IoU"]
        D --> E["Filter by Stability Score"]
        E --> F["Remove Duplicates via NMS"]
        F --> G["Process Image Crops"] 
        G --> H["Merge Results"]
        H --> I["Remove Small Regions"]
        I --> J["Final Masks"]
    end

    subgraph "Key Parameters"
        P1["points_per_side"] --> B
        P2["points_per_batch"] --> C
        P3["pred_iou_thresh"] --> D
        P4["stability_score_thresh"] --> E
        P5["box_nms_thresh"] --> F
        P6["crop_n_layers"] --> G
        P7["crop_nms_thresh"] --> H
        P8["min_mask_region_area"] --> I
    end
```

Sources: [segment_anything/automatic_mask_generator.py:34-136]()

### 1.1 Point Grid Generation

The automatic mask generator creates a grid of points across the image which are used as prompts:

- `points_per_side`: Controls density of the sampling grid (default: 32)
- `point_grids`: Allows explicit specification of custom point grids

```python
# Example initialization with custom point density
mask_generator = SamAutomaticMaskGenerator(
    model,
    points_per_side=64,  # Denser grid than default
    points_per_batch=64
)
```

Sources: [segment_anything/automatic_mask_generator.py:35-110]()

### 1.2 Mask Quality Filtering

SAM provides two primary methods for filtering mask quality:

| Parameter | Description | Default | Recommended Range |
|-----------|-------------|---------|------------------|
| `pred_iou_thresh` | Minimum predicted IoU for a mask to be kept | 0.88 | 0.80-0.95 |
| `stability_score_thresh` | Minimum stability score (mask consistency under threshold variation) | 0.95 | 0.90-0.97 |
| `stability_score_offset` | Offset for threshold when calculating stability | 1.0 | 0.8-1.2 |

Increasing these thresholds produces fewer but higher-quality masks.

Sources: [segment_anything/automatic_mask_generator.py:42-44](), [segment_anything/automatic_mask_generator.py:295-306]()

### 1.3 Multi-scale Crop Processing

For high-resolution images, SAM can process the image in crops at multiple scales:

```mermaid
flowchart LR
    subgraph "Crop Processing"
        A["Original Image"] --> B["Layer 1 Crops"]
        A --> C["Layer 2 Crops (more crops)"]
        A --> D["Layer N Crops (many crops)"]
        B --> E["Process Each Crop"]
        C --> E
        D --> E
        E --> F["Merge Results with NMS"]
        F --> G["Final Masks"]
    end
```

Key parameters:
- `crop_n_layers`: Number of crop layers (0 = no crops)
- `crop_nms_thresh`: NMS threshold for filtering duplicates between crops
- `crop_overlap_ratio`: Overlap between adjacent crops
- `crop_n_points_downscale_factor`: Reduction factor for point density in deeper layers

Sources: [segment_anything/automatic_mask_generator.py:45-48](), [segment_anything/automatic_mask_generator.py:197-221]()

### 1.4 Post-processing

SAM can clean up small disconnected regions and holes in masks:

- `min_mask_region_area`: Minimum area (in pixels) for mask regions and holes
- `output_mode`: Format for mask output (`binary_mask`, `uncompressed_rle`, or `coco_rle`)

Sources: [segment_anything/automatic_mask_generator.py:50-51](), [segment_anything/automatic_mask_generator.py:166-171](), [segment_anything/automatic_mask_generator.py:323-372]()

## 2. Working with Different Model Sizes

SAM is available in three model sizes, each with different performance and resource requirements.

```mermaid
graph TD
    subgraph "SAM Model Variants"
        A["SAM (Segment Anything Model)"] --> B["ViT-B (Base)"]
        A --> C["ViT-L (Large)"]
        A --> D["ViT-H (Huge)"]
    end

    subgraph "ImageEncoderViT Parameters"
        E["embed_dim"] --> Complexity
        F["depth"] --> Complexity
        G["num_heads"] --> Complexity
        Complexity --> Memory
        Complexity --> Speed
        Complexity --> Quality
    end
```

### 2.1 Model Size Comparison

| Model | Encoder | Parameters | Memory | Inference Speed | Typical Use Cases |
|-------|---------|------------|--------|----------------|------------------|
| ViT-H | 632M params | 636M | High | Slowest | Highest quality segmentation |
| ViT-L | 307M params | 311M | Medium | Medium | Good quality-performance tradeoff |
| ViT-B | 91M params | 94M | Low | Fastest | Resource-constrained environments |

Sources: [segment_anything/modeling/image_encoder.py:16-117]()

### 2.2 Key Architectural Parameters

The Vision Transformer architecture has several parameters that determine model size and capability:

```python
# Example of parameters for different model sizes
ViT_B = {
    "embed_dim": 768,
    "depth": 12,
    "num_heads": 12,
}

ViT_L = {
    "embed_dim": 1024,
    "depth": 24,
    "num_heads": 16,
}

ViT_H = {
    "embed_dim": 1280,
    "depth": 32,
    "num_heads": 16,
}
```

These parameters affect:
- `embed_dim`: Size of the embedding dimension
- `depth`: Number of transformer blocks
- `num_heads`: Number of attention heads

Sources: [segment_anything/modeling/image_encoder.py:16-66]()

### 2.3 Memory Requirements and Optimization

The memory requirements of SAM grow significantly with:
1. Model size (ViT-B, ViT-L, ViT-H)
2. Input image resolution
3. Number of prompts processed simultaneously

For memory-constrained environments:
- Use a smaller model (ViT-B)
- Reduce image size with `ResizeLongestSide`
- Process fewer points per batch in `SamAutomaticMaskGenerator`
- Use ONNX export with optimizations

Sources: [segment_anything/modeling/image_encoder.py:16-117]()

## 3. Advanced ONNX Export Options

The SAM model can be exported to ONNX format for deployment in various environments with specific optimizations.

```mermaid
flowchart TD
    subgraph "ONNX Export Components"
        A["SamOnnxModel"] --> B["Prompt Encoder"]
        A --> C["Mask Decoder"]
        A --> D["Mask Post-processing"]
    end

    subgraph "Export Options"
        E["return_single_mask"] --> A
        F["use_stability_score"] --> A
        G["return_extra_metrics"] --> A
    end

    subgraph "Usage Models"
        H["Separate Image Encoder"] --> I["Pre-computed Embeddings"]
        I --> A
        A --> J["Output Masks"]
    end
```

Sources: [segment_anything/utils/onnx.py:17-144]()

### 3.1 Customizing the ONNX Model

When exporting SAM to ONNX, several options are available to customize the model's behavior:

| Option | Description | Use Case |
|--------|-------------|----------|
| `return_single_mask` | Returns only the best mask instead of all mask candidates | Interactive applications |
| `use_stability_score` | Uses stability score instead of IoU prediction for ranking | Applications requiring more stable masks |
| `return_extra_metrics` | Returns additional metrics such as stability scores and areas | Advanced filtering workflows |

Sources: [segment_anything/utils/onnx.py:25-39](), [segment_anything/utils/onnx.py:107-144]()

### 3.2 Model Splitting for Efficiency

A key optimization is separating the image encoder from the rest of the model:

1. **Pre-computation**: The image encoder is computationally intensive but only needs to run once per image
2. **Interactive use**: The prompt encoder and mask decoder run for each user interaction
3. **Reduced latency**: This split architecture significantly improves responsiveness in interactive applications

Sources: [segment_anything/utils/onnx.py:107-126]()

### 3.3 Mask Selection and Post-processing

The ONNX export includes advanced mask selection and post-processing capabilities:

- Automatic selection of the best mask based on various metrics
- Mask upscaling to the original image dimensions
- Resolution handling and interpolation

Sources: [segment_anything/utils/onnx.py:76-106]()

## 4. Batch Processing Strategies

For applications that need to process multiple prompts or images efficiently, several batching strategies can be employed.

```mermaid
flowchart TD
    subgraph "Point Batch Processing"
        A["All Points"] --> B["Batch 1"]
        A --> C["Batch 2"]
        A --> D["Batch N"]
        B --> E["Process Batch"]
        C --> E
        D --> E
        E --> F["Merge Results"]
    end

    subgraph "Image Crop Batch Processing"
        G["Full Image"] --> H["Crop 1"]
        G --> I["Crop 2"]
        G --> J["Crop N"]
        H --> K["Process Crops"]
        I --> K
        J --> K
        K --> L["Combine Results"]
    end
```

Sources: [segment_anything/automatic_mask_generator.py:242-248](), [segment_anything/automatic_mask_generator.py:197-221]()

### 4.1 Processing Points in Batches

The `SamAutomaticMaskGenerator` processes points in batches to improve efficiency:

```python
# Relevant code from automatic_mask_generator.py
for (points,) in batch_iterator(self.points_per_batch, points_for_image):
    batch_data = self._process_batch(points, cropped_im_size, crop_box, orig_size)
    data.cat(batch_data)
```

The `points_per_batch` parameter controls the number of points processed simultaneously and can be adjusted based on available GPU memory.

Sources: [segment_anything/automatic_mask_generator.py:242-248]()

### 4.2 Processing Image Crops

For high-resolution images, processing in crops can be more memory-efficient:

1. The image is divided into overlapping crops
2. Each crop is processed independently
3. Results are merged with non-maximum suppression (NMS)

The crop processing pipeline allows handling images of arbitrary size with limited memory.

Sources: [segment_anything/automatic_mask_generator.py:197-221](), [segment_anything/automatic_mask_generator.py:225-263]()

## 5. Advanced Prompt Engineering

Effective use of SAM requires understanding how to optimize prompts for different scenarios.

```mermaid
flowchart TD
    subgraph "Prompt Types"
        A["Points"] --> D["SAM Model"]
        B["Boxes"] --> D
        C["Masks"] --> D
        D --> E["Segmentation Masks"]
    end

    subgraph "Point Prompt Strategies"
        F["Center Points"] --> G["Object Detection"]
        H["Boundary Points"] --> I["Refining Boundaries"]
        J["Foreground/Background Points"] --> K["Disambiguation"]
    end
```

### 5.1 Strategic Point Placement

Points can be strategically placed to improve segmentation quality:

- **Center points** (label=1): Most effective for well-defined objects
- **Boundary points** (label=1): Help define the extent of ambiguous objects
- **Background points** (label=0): Useful to exclude specific areas from a mask
- **Multiple points**: Can be used to refine complex shapes

### 5.2 Combining Different Prompt Types

For complex segmentation tasks, combining different prompt types can yield better results:

1. Use a box prompt to define the rough region of interest
2. Add point prompts to refine the segmentation within the box
3. For iterative refinement, use previous mask outputs as mask prompts

### 5.3 Prompt Density Considerations

When using the automatic mask generator, the density of prompts affects the quality and number of masks:

- Higher `points_per_side` values produce more masks and capture more details
- Lower values are more efficient but may miss smaller objects
- For large images, using crops with appropriate point density settings is more effective than simply increasing global point density

Sources: [segment_anything/automatic_mask_generator.py:98-110]()

## 6. Dealing with Large Images

Processing high-resolution images presents specific challenges that can be addressed with advanced techniques.

```mermaid
flowchart TD
    subgraph "Large Image Strategies"
        A["High Resolution Image"] --> B["Resize"]
        A --> C["Crop Processing"]
        B --> D["Single Pass"] --> F["Upscale Masks"]
        C --> E["Multi-scale Processing"] --> G["Merge Results"]
        F --> H["Final Masks"]
        G --> H
    end
```

### 6.1 Multi-scale Processing

For detailed segmentation of large images, multi-scale processing is effective:

- Use `crop_n_layers > 0` to process the image at multiple scales
- Smaller crops capture fine details, while larger areas provide context
- Set `crop_overlap_ratio` appropriately to ensure objects at crop boundaries are properly segmented

Sources: [segment_anything/automatic_mask_generator.py:45-48](), [segment_anything/automatic_mask_generator.py:197-221]()

### 6.2 Memory Optimization Techniques

Several techniques can be used to optimize memory usage:

1. Process points in smaller batches (`points_per_batch`)
2. Use crop-based processing (`crop_n_layers`)
3. Resize the input image while maintaining aspect ratio
4. Use ONNX export with the image encoder separated
5. Consider using a smaller model variant (ViT-B or ViT-L)

Sources: [segment_anything/automatic_mask_generator.py:65-66]()

### 6.3 Handling Objects at Crop Boundaries

When using crops, objects at boundaries require special handling:

- The `crop_overlap_ratio` parameter controls overlap between adjacent crops
- Higher overlap values increase the chance of capturing whole objects
- The mask generator automatically filters masks that touch crop boundaries to avoid truncated objects

Sources: [segment_anything/automatic_mask_generator.py:47](), [segment_anything/automatic_mask_generator.py:312-314]()

## 7. Fine-tuning SAM for Specific Domains

While SAM is designed as a foundation model, it can be optimized for specific domains through prompt engineering and parameter tuning.

### 7.1 Domain-specific Parameter Sets

Different domains may benefit from different parameter settings:

| Domain | Recommended Parameters | Rationale |
|--------|------------------------|-----------|
| Medical Imaging | Higher `stability_score_thresh`, lower `pred_iou_thresh` | Prioritize stability in organ/lesion masks |
| Aerial/Satellite | Higher `points_per_side`, higher `crop_n_layers` | Capture small objects and handle large images |
| Document Analysis | Lower `stability_score_thresh`, higher `min_mask_region_area` | Capture text blocks while avoiding noise |
| Industrial Inspection | Higher `pred_iou_thresh`, lower `crop_overlap_ratio` | Focus on precision of defect boundaries |

Sources: [segment_anything/automatic_mask_generator.py:42-51]()

### 7.2 Post-Processing for Domain Adaptation

Domain-specific post-processing can significantly improve results:

- Use `min_mask_region_area` to filter out noise or artifacts
- Apply the `postprocess_small_regions` method to clean up disconnected regions and holes
- Implement custom filtering based on mask shape, size, or location for domain-specific requirements

Sources: [segment_anything/automatic_mask_generator.py:323-372]()

## Summary

This page covered advanced topics for using the Segment Anything Model, including:

1. Customizing automatic mask generation parameters
2. Working with different model sizes and their trade-offs
3. Advanced ONNX export options for efficient deployment
4. Batch processing strategies for points and image crops
5. Advanced prompt engineering techniques
6. Strategies for handling large images
7. Domain-specific fine-tuning approaches

For more specific details on customizing mask generation parameters, see [Customizing Mask Generation](#7.1). For further information about model size selection, refer to [Working with Different Model Sizes](#7.2).

---

# Page: Customizing Mask Generation

# Customizing Mask Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segment_anything/automatic_mask_generator.py](segment_anything/automatic_mask_generator.py)
- [segment_anything/utils/amg.py](segment_anything/utils/amg.py)

</details>



## Purpose and Scope

This document explains how to customize the automatic mask generation process in the Segment Anything Model (SAM). It covers the configuration parameters available in the `SamAutomaticMaskGenerator` class, which provides a prompt-free approach to generating segmentation masks for all potential objects in an image. For information about interactive mask generation using prompts, see [SamPredictor](#3.2).

## Overview of Automatic Mask Generation

The automatic mask generation system in SAM works by strategically placing grid points across the image, generating masks at each point, and then filtering and post-processing them to produce a comprehensive set of high-quality segmentation masks.

```mermaid
flowchart TD
    A["Input Image"] --> B["Point Grid Generation"]
    B --> C["Image Embedding Computation"]
    C --> D["Process Points in Batches"]
    D --> E["Generate Masks for Each Point"]
    E --> F["Filter by Predicted IoU"]
    F --> G["Filter by Stability Score"]
    G --> H["Non-maximum Suppression"]
    H --> I["Post-processing (Optional)"]
    I --> J["Output Masks"]

    classDef default font-family:sans-serif;
```

Sources: [segment_anything/automatic_mask_generator.py:137-195]()

## Configuration Parameters

The `SamAutomaticMaskGenerator` constructor accepts numerous parameters that allow customization of each stage of the mask generation pipeline.

```mermaid
classDiagram
    class SamAutomaticMaskGenerator {
        +points_per_side: Optional[int]
        +points_per_batch: int
        +pred_iou_thresh: float
        +stability_score_thresh: float
        +stability_score_offset: float
        +box_nms_thresh: float
        +crop_n_layers: int
        +crop_nms_thresh: float
        +crop_overlap_ratio: float
        +crop_n_points_downscale_factor: int
        +point_grids: Optional[List[np.ndarray]]
        +min_mask_region_area: int
        +output_mode: str
        +__init__()
        +generate()
    }

    classDef default font-family:sans-serif;
```

Sources: [segment_anything/automatic_mask_generator.py:35-135]()

### Parameter Default Values and Purposes

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `points_per_side` | 32 | Number of points to sample along each side of the image |
| `points_per_batch` | 64 | Number of points to process simultaneously |
| `pred_iou_thresh` | 0.88 | Filtering threshold based on predicted mask quality |
| `stability_score_thresh` | 0.95 | Filtering threshold based on mask stability |
| `stability_score_offset` | 1.0 | Offset for stability score calculation |
| `box_nms_thresh` | 0.7 | IoU threshold for non-maximum suppression |
| `crop_n_layers` | 0 | Number of crop layers (0 = no crops) |
| `crop_nms_thresh` | 0.7 | IoU threshold for NMS between different crops |
| `crop_overlap_ratio` | 512/1500 | Degree to which crops overlap |
| `crop_n_points_downscale_factor` | 1 | Factor to reduce points for deeper crop layers |
| `point_grids` | None | Explicit point grids to use (alternative to `points_per_side`) |
| `min_mask_region_area` | 0 | Minimum area for mask regions and holes (0 = no filtering) |
| `output_mode` | "binary_mask" | Output format for masks (binary_mask, uncompressed_rle, coco_rle) |

Sources: [segment_anything/automatic_mask_generator.py:36-52]()

## Customizing Point Sampling

Points are sampled in a grid pattern across the image, with each point serving as a prompt for mask generation. You can customize this process through `points_per_side` or `point_grids`.

### Setting Points Per Side

The `points_per_side` parameter determines how many points are sampled along each dimension of the image. The total number of points is `points_per_side^2`. A higher value generates more masks but increases computation time.

```mermaid
graph TD
    subgraph "Points Per Side = 4 (Total: 16 Points)"
        A1["Image"] --- B1["Grid: 4×4"]
    end
    
    subgraph "Points Per Side = 8 (Total: 64 Points)"
        A2["Image"] --- B2["Grid: 8×8"]
    end
    
    classDef default font-family:sans-serif;
```

Sources: [segment_anything/automatic_mask_generator.py:61-64](), [segment_anything/utils/amg.py:179-186]()

### Using Custom Point Grids

For more control, you can provide custom point grids using the `point_grids` parameter. This allows for non-uniform sampling, with points concentrated in regions of interest.

```python
# Example: Custom point grids
custom_grids = [np.array([[0.25, 0.25], [0.25, 0.75], [0.75, 0.25], [0.75, 0.75]])]
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    points_per_side=None,  # Must be None when using point_grids
    point_grids=custom_grids
)
```

Sources: [segment_anything/automatic_mask_generator.py:86-89](), [segment_anything/utils/amg.py:189-197]()

## Customizing Batch Processing

The `points_per_batch` parameter controls how many points are processed simultaneously. Higher values may be faster but require more GPU memory.

```mermaid
flowchart LR
    A["All Points"] --> B["Batch 1"]
    A --> C["Batch 2"]
    A --> D["..."]
    A --> E["Batch N"]
    
    B --> F["Predict Masks"]
    C --> F
    D --> F
    E --> F
    
    classDef default font-family:sans-serif;
```

Sources: [segment_anything/automatic_mask_generator.py:65-66](), [segment_anything/automatic_mask_generator.py:244-247]()

## Filtering by Quality Metrics

SAM provides two quality metrics for filtering masks:

### Predicted IoU Threshold

The `pred_iou_thresh` parameter (default: 0.88) sets a threshold on the model's predicted IoU (Intersection over Union) score. Masks with scores below this threshold are discarded.

```python
# Example: More permissive IoU threshold
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    pred_iou_thresh=0.7  # Accept more masks of lower quality
)
```

Sources: [segment_anything/automatic_mask_generator.py:67-69](), [segment_anything/automatic_mask_generator.py:295-297]()

### Stability Score Threshold

The stability score measures how consistent a mask is when changing the threshold used to binarize the model's mask predictions. The `stability_score_thresh` parameter (default: 0.95) determines the minimum acceptable stability score.

The `stability_score_offset` parameter (default: 1.0) controls the amount to shift the threshold when calculating stability.

```python
# Example: More strict stability requirements
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    stability_score_thresh=0.97,  # Require more stable masks
    stability_score_offset=1.0
)
```

Sources: [segment_anything/automatic_mask_generator.py:69-74](), [segment_anything/automatic_mask_generator.py:300-305](), [segment_anything/utils/amg.py:156-176]()

## Customizing Multi-scale Processing with Crops

For high-resolution images, SAM can process the image at multiple scales by using crops. This helps capture both large and small objects.

```mermaid
flowchart TD
    A["Input Image"] --> B["Full Image (Layer 0)"]
    A --> C["2×2 Crops (Layer 1)"]
    A --> D["4×4 Crops (Layer 2)"]
    
    B --> E["Masks from Layer 0"]
    C --> F["Masks from Layer 1"]
    D --> G["Masks from Layer 2"]
    
    E --> H["NMS Across Layers"]
    F --> H
    G --> H
    
    H --> I["Final Masks"]
    
    classDef default font-family:sans-serif;
```

### Crop-Related Parameters

- `crop_n_layers`: Number of crop layers (0 = no crops)
- `crop_nms_thresh`: IoU threshold for removing duplicates between crops
- `crop_overlap_ratio`: How much crops should overlap
- `crop_n_points_downscale_factor`: Factor to reduce the number of points in deeper crop layers

```python
# Example: Enable multi-scale processing
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    crop_n_layers=3,  # Use 3 layers of crops
    crop_overlap_ratio=0.5,  # 50% overlap between crops
    crop_n_points_downscale_factor=2  # Reduce points by factor of 2 at each layer
)
```

Sources: [segment_anything/automatic_mask_generator.py:76-86](), [segment_anything/automatic_mask_generator.py:197-220](), [segment_anything/utils/amg.py:199-234]()

## Non-maximum Suppression

SAM uses non-maximum suppression (NMS) to remove duplicate masks:

- `box_nms_thresh`: IoU threshold for NMS within a single crop
- `crop_nms_thresh`: IoU threshold for NMS between different crops

Lower values result in fewer overlapping masks but might remove distinct objects that partially overlap.

```python
# Example: More aggressive duplicate removal
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    box_nms_thresh=0.5,  # Lower threshold = less overlap allowed
    crop_nms_thresh=0.5
)
```

Sources: [segment_anything/automatic_mask_generator.py:74-76](), [segment_anything/automatic_mask_generator.py:251-257](), [segment_anything/automatic_mask_generator.py:210-220]()

## Post-processing Small Regions

The `min_mask_region_area` parameter controls post-processing to remove small disconnected regions and fill small holes in masks. Setting it to 0 (default) disables this post-processing.

```mermaid
flowchart LR
    A["Raw Masks"] --> B["Remove Small Islands"]
    B --> C["Fill Small Holes"]
    C --> D["Re-apply NMS"]
    D --> E["Final Masks"]
    
    classDef default font-family:sans-serif;
```

```python
# Example: Remove small regions
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    min_mask_region_area=100  # Remove regions smaller than 100 pixels
)
```

Sources: [segment_anything/automatic_mask_generator.py:90-92](), [segment_anything/automatic_mask_generator.py:166-171](), [segment_anything/automatic_mask_generator.py:323-372](), [segment_anything/utils/amg.py:267-291]()

## Output Format Configuration

The `output_mode` parameter determines the format of the output masks:

- `"binary_mask"`: Boolean numpy arrays (default)
- `"uncompressed_rle"`: Run-length encoding in uncompressed format
- `"coco_rle"`: COCO RLE format (requires pycocotools)

```python
# Example: Use COCO RLE format for smaller memory footprint
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    output_mode="coco_rle"  # More memory-efficient for large images
)
```

Sources: [segment_anything/automatic_mask_generator.py:92-95](), [segment_anything/automatic_mask_generator.py:174-179]()

## Integration with the Code Pipeline

The following diagram shows how the customization parameters influence different stages of the automatic mask generation pipeline:

```mermaid
flowchart TD
    I["Input Image"] --> PRED["SamPredictor.set_image()"]
    
    subgraph "Point Grid Generation"
        PG["build_all_layer_point_grids()"]
        PPS["points_per_side"] --> PG
        CNL["crop_n_layers"] --> PG
        CNPDF["crop_n_points_downscale_factor"] --> PG
        PGR["point_grids"] -.-> |"Alternative to points_per_side"| PG
    end
    
    subgraph "Crop Generation"
        CG["generate_crop_boxes()"]
        CNL --> CG
        COR["crop_overlap_ratio"] --> CG
    end
    
    I --> CG
    CG --> PC["_process_crop()"]
    PG --> PC
    
    subgraph "Batch Processing"
        PPB["points_per_batch"] --> BI["batch_iterator()"]
        BI --> PB["_process_batch()"]
    end
    
    PC --> PB
    
    subgraph "Quality Filtering"
        PIOT["pred_iou_thresh"] --> FI["Filter by IoU"]
        SST["stability_score_thresh"] --> FS["Filter by Stability"]
        SSO["stability_score_offset"] --> FS
        PB --> FI --> FS
    end
    
    subgraph "NMS"
        BNMS["box_nms_thresh"] --> NMS1["batched_nms() within crop"]
        CNMS["crop_nms_thresh"] --> NMS2["batched_nms() between crops"]
        FS --> NMS1 --> NMS2
    end
    
    subgraph "Post-processing"
        MMRA["min_mask_region_area"] --> RSR["remove_small_regions()"]
        NMS2 --> RSR
    end
    
    subgraph "Output Format"
        OM["output_mode"] --> OF["Format masks"]
        RSR --> OF
    end
    
    OF --> R["Return masks"]
    
    classDef default font-family:sans-serif;
```

Sources: [segment_anything/automatic_mask_generator.py:137-195](), [segment_anything/automatic_mask_generator.py:197-322]()

## Common Customization Scenarios

### High-quality Masks for Precision Tasks

```python
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    points_per_side=64,  # More points for more coverage
    pred_iou_thresh=0.92,  # Higher threshold for better quality
    stability_score_thresh=0.97,  # More stable masks
    min_mask_region_area=100  # Remove small noise
)
```

### Memory-efficient Processing for Large Images

```python
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    points_per_side=16,  # Fewer points to save memory
    points_per_batch=32,  # Smaller batches
    crop_n_layers=3,  # Process in multiple scales
    output_mode="coco_rle"  # Memory-efficient output format
)
```

### Capturing Small Objects

```python
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    pred_iou_thresh=0.78,  # Lower threshold to accept smaller objects
    stability_score_thresh=0.9,  # More permissive stability
    crop_n_layers=2,  # Use crops to focus on smaller areas
    min_mask_region_area=0  # Don't remove small regions
)
```

## Implementation Details

The implementation of these customization options can be found in:

1. `SamAutomaticMaskGenerator.__init__()` - [segment_anything/automatic_mask_generator.py:36-134]()
2. `SamAutomaticMaskGenerator.generate()` - [segment_anything/automatic_mask_generator.py:137-195]()
3. `SamAutomaticMaskGenerator._generate_masks()` - [segment_anything/automatic_mask_generator.py:197-223]()
4. `SamAutomaticMaskGenerator._process_crop()` - [segment_anything/automatic_mask_generator.py:225-264]()
5. `SamAutomaticMaskGenerator._process_batch()` - [segment_anything/automatic_mask_generator.py:266-321]()
6. `SamAutomaticMaskGenerator.postprocess_small_regions()` - [segment_anything/automatic_mask_generator.py:323-372]()

---

# Page: Working with Different Model Sizes

# Working with Different Model Sizes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/amg.py](scripts/amg.py)
- [segment_anything/build_sam.py](segment_anything/build_sam.py)

</details>



This document provides technical information about the three different model sizes available in the Segment Anything Model (SAM) repository, their architectural differences, performance trade-offs, and implementation details. For customizing mask generation parameters, see [Customizing Mask Generation](#7.1).

## Model Variants Overview

SAM offers three pre-trained model variants with different size-performance trade-offs, all based on Vision Transformer (ViT) architectures:

```mermaid
graph LR
    subgraph "sam_model_registry"
        default["default / vit_h"] --> build_sam_vit_h
        vit_l --> build_sam_vit_l
        vit_b --> build_sam_vit_b
    end
    
    build_sam_vit_h --> sam_h["Sam(image_encoder=ImageEncoderViT(...))"]
    build_sam_vit_l --> sam_l["Sam(image_encoder=ImageEncoderViT(...))"]
    build_sam_vit_b --> sam_b["Sam(image_encoder=ImageEncoderViT(...))"]
```

Sources: [segment_anything/build_sam.py:46-52]()

## Architectural Differences

The key differences between model variants are in the image encoder architecture parameters, while the prompt encoder and mask decoder components remain largely the same across all variants.

| Parameter | ViT-H (Huge) | ViT-L (Large) | ViT-B (Base) |
|-----------|--------------|---------------|--------------|
| Embedding Dimension | 1280 | 1024 | 768 |
| Transformer Depth | 32 layers | 24 layers | 12 layers |
| Attention Heads | 16 | 16 | 12 |
| Global Attention Indexes | [7, 15, 23, 31] | [5, 11, 17, 23] | [2, 5, 8, 11] |
| Parameter Count | Largest | Medium | Smallest |
| Checkpoint File Size | ~2.4GB | ~1.2GB | ~375MB |

Sources: [segment_anything/build_sam.py:14-44]()

## Code Implementation Details

This diagram shows how the model variants are created in the codebase:

```mermaid
flowchart TD
    subgraph "Model Registry System"
        registry["sam_model_registry dictionary"]
        registry -->|"key: 'default' or 'vit_h'"| build_vit_h["build_sam_vit_h()"]
        registry -->|"key: 'vit_l'"| build_vit_l["build_sam_vit_l()"]
        registry -->|"key: 'vit_b'"| build_vit_b["build_sam_vit_b()"]
    end
    
    subgraph "Builder Implementation"
        build_vit_h -->|encoder params| build_sam["_build_sam()"]
        build_vit_l -->|encoder params| build_sam
        build_vit_b -->|encoder params| build_sam
        
        build_sam --> sam["Sam object"]
    end
    
    subgraph "Model Parameters"
        sam --> img_encoder["ImageEncoderViT(
                depth=encoder_depth,
                embed_dim=encoder_embed_dim,
                num_heads=encoder_num_heads,
                global_attn_indexes=encoder_global_attn_indexes)"]
        sam --> prompt_encoder["PromptEncoder(
                embed_dim=prompt_embed_dim)"]
        sam --> mask_decoder["MaskDecoder(
                transformer=TwoWayTransformer())"]
    end
```

Sources: [segment_anything/build_sam.py:54-107]()

## Using Different Model Sizes

Here's how to load the different model variants:

```python
from segment_anything import sam_model_registry

# Load ViT-H (default) model
sam_h = sam_model_registry["vit_h"](checkpoint="path/to/sam_vit_h_4b8939.pth")
# or equivalently 
sam_h = sam_model_registry["default"](checkpoint="path/to/sam_vit_h_4b8939.pth")

# Load ViT-L model
sam_l = sam_model_registry["vit_l"](checkpoint="path/to/sam_vit_l_0b3195.pth")

# Load ViT-B model
sam_b = sam_model_registry["vit_b"](checkpoint="path/to/sam_vit_b_01ec64.pth")
```

The loaded model can then be used with `SamPredictor` or `SamAutomaticMaskGenerator` as with any other SAM model.

Sources: [README.md:102-114](), [segment_anything/build_sam.py:46-52]()

## Checkpoint Files

The official checkpoint files are referenced in the repository:

- ViT-H (Huge): [sam_vit_h_4b8939.pth](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth)
- ViT-L (Large): [sam_vit_l_0b3195.pth](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_l_0b3195.pth)
- ViT-B (Base): [sam_vit_b_01ec64.pth](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth)

Sources: [README.md:102-114]()

## Performance Trade-offs

When selecting a model variant, consider these performance characteristics:

| Model | Relative Quality | Memory Requirements | Inference Speed | Suitable Use Cases |
|-------|------------------|---------------------|-----------------|-------------------|
| ViT-H | Highest | Highest (~2.5GB+ model, high VRAM for inference) | Slowest | High-accuracy requirements, powerful GPUs available |
| ViT-L | Medium-High | Medium (~1.2GB model) | Medium | Balance between quality and performance |
| ViT-B | Lower | Lowest (~375MB model) | Fastest | Resource-constrained environments, real-time applications |

## Command Line Usage

When using the automatic mask generator script, specify the model type with the `--model-type` parameter:

```bash
python scripts/amg.py --checkpoint path/to/checkpoint --model-type vit_b --input input_image.jpg --output output_dir
```

Sources: [scripts/amg.py:41-46](), [scripts/amg.py:196-201]()

## Model Selection Guidelines

```mermaid
flowchart TD
    start["Select SAM Model Size"] --> q1{"Hardware constraints?"}
    q1 -->|"Limited (CPU/mobile/edge)"| vitB["vit_b: Smallest model
                               Fastest inference
                               ~375MB checkpoint"]
    q1 -->|"Mid-range GPU"| vitL["vit_l: Medium model
                           Good compromise
                           ~1.2GB checkpoint"]
    q1 -->|"High-end GPU"| q2{"Is highest quality critical?"}
    
    q2 -->|"Yes"| vitH["vit_h: Largest model
                  Highest quality
                  ~2.4GB checkpoint"]
    q2 -->|"No"| vitL
```

## ONNX Export Considerations

When exporting to ONNX for deployment (particularly for web/mobile/edge), the model size becomes especially important:

```bash
python scripts/export_onnx_model.py --checkpoint path/to/checkpoint --model-type vit_b --output path/to/output
```

For web demos and resource-constrained environments, the ViT-B model is recommended as it provides a better user experience with faster loading times and lower memory usage.

Sources: [README.md:87-96]()

## Real-world Impact

The choice of model size affects:

1. **Inference time**: Critical for interactive applications
2. **Memory usage**: Important for deployment on consumer hardware
3. **Quality of masks**: More noticeable in complex scenes with fine details
4. **Download/loading time**: Affects user experience in web applications

## Implementation Note

The SAM architecture remains consistent across all three model variants, with only the image encoder parameters changing. This means that the API for working with any of the models is identical - the only difference is in the initialization.

Sources: [segment_anything/build_sam.py:54-107]()