<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 5 Using SAM2 for Image Segmentation · fetched 2026-11-19 -->

# Using SAM2 for Image Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/image_predictor_example.ipynb](notebooks/image_predictor_example.ipynb)
- [sam2/sam2_image_predictor.py](sam2/sam2_image_predictor.py)

</details>



## Introduction and Purpose

This document provides a comprehensive guide to using SAM2 for image segmentation tasks. SAM2 (Segment Anything Model 2) is capable of segmenting objects in both images and videos, but this page focuses specifically on still image segmentation workflows. For video segmentation, see [Using SAM2 for Video Segmentation](#6).

The `SAM2ImagePredictor` class serves as the primary interface for all image segmentation tasks, providing methods to load images, apply different types of prompts, and generate segmentation masks.

Sources: [README.md:76-97]()

## Image Segmentation Workflow

The typical workflow for using SAM2 for image segmentation follows these steps:

```mermaid
flowchart LR
    A["Load SAM2 Model"] --> B["Set Image"]
    B --> C["Provide Prompts"]
    C --> D["Generate Masks"]
    
    subgraph "Prompt Types"
        E["Point Prompts"]
        F["Box Prompts"]
        G["Mask Prompts"]
    end
    
    C --- E
    C --- F
    C --- G
    
    D --> H["Post-process Results"]
```

Sources: [README.md:77-95](), [sam2/sam2_image_predictor.py:237-303]()

## Setting Up the SAM2ImagePredictor

### Loading a Model

There are two primary methods for loading a SAM2 model for image segmentation:

#### 1. Local Checkpoint Loading

```python
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))
```

#### 2. Hugging Face Loading

```python
from sam2.sam2_image_predictor import SAM2ImagePredictor

predictor = SAM2ImagePredictor.from_pretrained("facebook/sam2-hiera-large")
```

Sources: [README.md:84-93](), [README.md:132-138](), [sam2/sam2_image_predictor.py:68-83]()

### SAM2ImagePredictor Architecture

```mermaid
classDiagram
    class SAM2ImagePredictor {
        +SAM2Base model
        +SAM2Transforms _transforms
        +set_image(image)
        +set_image_batch(image_list)
        +predict(point_coords, point_labels, box, mask_input)
        +predict_batch(point_coords_batch, point_labels_batch, box_batch, mask_input_batch)
        -_prep_prompts(point_coords, point_labels, box, mask_logits, normalize_coords)
        -_predict(point_coords, point_labels, boxes, mask_input, multimask_output)
        +reset_predictor()
    }
    
    class SAM2Base {
        +image_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
        +forward_image()
    }
    
    class SAM2Transforms {
        +transform_coords()
        +transform_boxes()
        +postprocess_masks()
    }
    
    SAM2ImagePredictor --> SAM2Base : contains
    SAM2ImagePredictor --> SAM2Transforms : uses
```

Sources: [sam2/sam2_image_predictor.py:20-43]()

## Basic Usage

### Setting an Image

Before making any predictions, you need to set an image to generate embeddings:

```python
# Using a numpy array (HxWxC format, RGB)
predictor.set_image(np_image)

# Using a PIL Image
predictor.set_image(pil_image)
```

The `set_image` method:
1. Transforms the image to the format expected by the model
2. Computes image embeddings using the model's backbone
3. Prepares feature maps for mask prediction

Sources: [sam2/sam2_image_predictor.py:85-130]()

### Making Predictions

After setting an image, you can make predictions using various prompts:

```python
# Make prediction with prompts
masks, iou_predictions, low_res_masks = predictor.predict(
    point_coords=points,      # Nx2 array of (x,y) point coordinates
    point_labels=labels,      # N array of labels (1=foreground, 0=background)
    box=box,                  # 4-element array [x1, y1, x2, y2] of box coordinates
    mask_input=prev_mask,     # Optional mask from previous prediction
    multimask_output=True,    # Whether to return multiple mask options
    return_logits=False       # Whether to return logits or binary masks
)
```

The output from `predict` includes:
- `masks`: Segmentation masks in CxHxW format (binary or logits based on `return_logits`)
- `iou_predictions`: Quality scores for each mask (useful when `multimask_output=True`)
- `low_res_masks`: Low-resolution mask logits that can be used in subsequent predictions

Sources: [sam2/sam2_image_predictor.py:237-303]()

## Prompt Types and Examples

SAM2 supports three types of prompts that can be used individually or in combination:

### 1. Point Prompts

Points indicate foreground or background locations:

```python
points = np.array([[500, 375], [250, 200]])  # Coordinates in (x,y) format
labels = np.array([1, 0])                    # 1=foreground, 0=background
masks, scores, _ = predictor.predict(point_coords=points, point_labels=labels)
```

### 2. Box Prompts

Bounding boxes indicate the region containing the object:

```python
box = np.array([100, 100, 400, 400])  # [x1, y1, x2, y2] format
masks, scores, _ = predictor.predict(box=box)
```

### 3. Mask Prompts

Previous masks can refine segmentation:

```python
# Use low_res_masks from a previous prediction
masks, scores, low_res_masks = predictor.predict(point_coords=points, point_labels=labels)
refined_masks, refined_scores, _ = predictor.predict(mask_input=low_res_masks)
```

Sources: [sam2/sam2_image_predictor.py:237-303](), [sam2/sam2_image_predictor.py:305-334](), [sam2/sam2_image_predictor.py:337-438]()

## Data Flow in Image Segmentation

```mermaid
sequenceDiagram
    participant User
    participant SAM2ImagePredictor
    participant SAM2Base
    participant SAM2Transforms
    
    User->>SAM2ImagePredictor: set_image(image)
    SAM2ImagePredictor->>SAM2Transforms: Transform image
    SAM2ImagePredictor->>SAM2Base: forward_image()
    SAM2Base-->>SAM2ImagePredictor: Return image embeddings
    SAM2ImagePredictor->>SAM2ImagePredictor: Store embeddings
    
    User->>SAM2ImagePredictor: predict(prompts)
    SAM2ImagePredictor->>SAM2ImagePredictor: _prep_prompts()
    SAM2ImagePredictor->>SAM2Base: sam_prompt_encoder(prompts)
    SAM2Base-->>SAM2ImagePredictor: Return prompt embeddings
    SAM2ImagePredictor->>SAM2Base: sam_mask_decoder(embeddings)
    SAM2Base-->>SAM2ImagePredictor: Return masks and scores
    SAM2ImagePredictor->>SAM2Transforms: postprocess_masks()
    SAM2ImagePredictor-->>User: Return processed masks
```

Sources: [sam2/sam2_image_predictor.py:337-438]()

## Working with Batches

SAM2 supports processing batches of images for improved efficiency:

### Setting a Batch of Images

```python
# List of numpy arrays (HxWxC format, RGB)
predictor.set_image_batch([image1, image2, image3])
```

### Predicting on Batches

```python
# Lists of prompts for each image in the batch
masks, scores, low_res_masks = predictor.predict_batch(
    point_coords_batch=[points1, points2, points3],
    point_labels_batch=[labels1, labels2, labels3],
    box_batch=[box1, box2, box3],
    mask_input_batch=[mask1, mask2, mask3]
)
```

The output is a list of masks, scores, and low-resolution masks for each image in the batch.

Sources: [sam2/sam2_image_predictor.py:132-173](), [sam2/sam2_image_predictor.py:175-235]()

## Performance Optimization

For optimal performance:

1. Use inference mode and autocast:
```python
with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(image)
    masks, _, _ = predictor.predict(prompts)
```

2. Consider batch processing for multiple images

3. Reuse the predictor instance across multiple images by calling `reset_predictor()` between images instead of creating new instances

Sources: [README.md:90-92](), [sam2/sam2_image_predictor.py:459-466]()

## Advanced Features

### Controlling Mask Thresholding

You can control how mask logits are converted to binary masks:

```python
# Set threshold during initialization (default is 0.0)
predictor = SAM2ImagePredictor(model, mask_threshold=0.3)

# Get logits and threshold manually
masks, _, _ = predictor.predict(prompts, return_logits=True)
custom_masks = masks > custom_threshold
```

### Post-processing Options

The predictor includes options for cleaning up masks:

```python
# Fill small holes in masks
predictor = SAM2ImagePredictor(model, max_hole_area=100)

# Remove small disconnected regions
predictor = SAM2ImagePredictor(model, max_sprinkle_area=100)
```

Sources: [sam2/sam2_image_predictor.py:20-49]()

## Automatic Mask Generation

For automatic segmentation without user prompts, see [Automatic Mask Generation](#5.1).

Sources: [README.md:97-98]()

---

