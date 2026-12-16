<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/segment-anything · page 2 Getting Started · fetched 2026-11-19 -->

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

