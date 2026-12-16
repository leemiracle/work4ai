<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 7 Utility Functions · fetched 2026-11-19 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam2/utils/misc.py](sam2/utils/misc.py)
- [sam2/utils/transforms.py](sam2/utils/transforms.py)

</details>



This page documents the utility functions provided in the SAM2 codebase that support various image and video processing operations, coordinate transformations, mask manipulations, and hardware optimizations. These utilities serve as the foundation for higher-level components like the image and video predictors.

For information about the core model architecture, see [Core Architecture](#3). For using the models for image and video segmentation, see [Using SAM2 for Image Segmentation](#5) and [Using SAM2 for Video Segmentation](#6).

## Overview of Utility Functions

SAM2 provides a comprehensive set of utility functions organized by their functionality:

```mermaid
flowchart TD
    subgraph "SAM2 Utility Functions"
        A["Hardware & GPU Utilities"]
        B["Mask Processing Utilities"]
        C["Image & Video Loading"]
        D["Coordinate Transformations"]
        E["SAM2 Transforms Pipeline"]
    end

    A -->|"get_sdpa_settings()"| A1["Flash Attention & GPU Capability Detection"]
    
    B -->|"get_connected_components()"| B1["Connected Component Analysis"]
    B -->|"mask_to_box()"| B2["Convert Masks to Bounding Boxes"]
    B -->|"fill_holes_in_mask_scores()"| B3["Post-process Masks"]
    
    C -->|"load_video_frames()"| C1["Video Frame Loading"]
    C -->|"AsyncVideoFrameLoader"| C2["Asynchronous Frame Loading"]
    
    D -->|"transform_coords()"| D1["Normalize/Unnormalize Coordinates"]
    D -->|"transform_boxes()"| D2["Transform Bounding Box Coordinates"]
    
    E -->|"SAM2Transforms"| E1["Image Preprocessing & Normalization"]
    E -->|"postprocess_masks()"| E2["Resize & Clean Predicted Masks"]
```

Sources: [sam2/utils/misc.py:1-350](). [sam2/utils/transforms.py:1-119]()

## Hardware and GPU Utilities

SAM2 includes utilities to detect hardware capabilities and optimize model performance accordingly.

### GPU Capability Detection

The function `get_sdpa_settings()` determines the optimal settings for scaled dot-product attention based on:

1. GPU architecture (for Flash Attention compatibility)
2. PyTorch version (for Flash Attention v2 support)
3. Available hardware

```mermaid
flowchart TD
    Start["get_sdpa_settings()"] --> A{CUDA Available?}
    A -->|Yes| B{GPU Major Version ≥ 8?}
    A -->|No| E["use_flash_attn = False\nmath_kernel_on = True"]
    
    B -->|Yes| C["use_flash_attn = True"]
    B -->|No| D["use_flash_attn = False\nWarning: Flash Attention disabled"]
    
    C --> F{PyTorch ≥ 2.2?}
    D --> G["math_kernel_on = True"]
    
    F -->|Yes| H["math_kernel_on = False\nUse Flash Attention v2"]
    F -->|No| I["math_kernel_on = True\nWarning: Consider upgrading PyTorch"]
    
    E --> End["Return settings"]
    G --> End
    H --> End
    I --> End
```

Sources: [sam2/utils/misc.py:17-44]()

## Mask Processing Utilities

SAM2 provides several utilities for processing and manipulating segmentation masks.

### Connected Component Analysis

The `get_connected_components()` function identifies connected regions in binary masks using 8-connectivity:

```python
# Input: binary mask tensor of shape (N, 1, H, W)
# Output: labels and counts of connected components
labels, counts = get_connected_components(mask)
```

Sources: [sam2/utils/misc.py:47-63]()

### Mask to Bounding Box Conversion

The `mask_to_box()` function computes bounding box coordinates from binary masks:

```mermaid
flowchart LR
    A["Input Mask\n(B, 1, H, W)"] --> B["mask_to_box()"]
    B --> C["Create Coordinate Grid"]
    C --> D["Find Min/Max X,Y\nWhere Mask is True"]
    D --> E["Return Box Coordinates\n(B, 1, 4)"]
```

Sources: [sam2/utils/misc.py:66-89]()

### Mask Post-Processing

Two functions handle mask post-processing:

1. `fill_holes_in_mask_scores()` - Fills small holes in mask scores based on area threshold
2. `SAM2Transforms.postprocess_masks()` - Performs both hole filling and small region removal

```mermaid
flowchart TD
    subgraph "Mask Post-Processing"
        A["Input Mask"] --> B["Find Connected\nComponents in Background"]
        B --> C{"Is Area ≤ Threshold?"}
        C -->|Yes| D["Fill Hole with\nPositive Mask Score"]
        C -->|No| E["Keep Original Score"]
        D --> F["Final Processed Mask"]
        E --> F
    end
```

Sources: [sam2/utils/misc.py:312-338]() [sam2/utils/transforms.py:76-118]()

## Image and Video Loading Utilities

SAM2 provides utilities for loading and preprocessing images and videos for inference.

### Video Frame Loading

The system supports loading video frames from:
- MP4 video files (using Decord library)
- Directories of JPEG images

```mermaid
flowchart TD
    A["load_video_frames()"] --> B{"Input Type?"}
    
    B -->|MP4 File| C["load_video_frames_from_video_file()"]
    B -->|JPEG Directory| D["load_video_frames_from_jpg_images()"]
    
    C --> E["Decord Video Reader"]
    D --> F{"async_loading_frames?"}
    
    F -->|Yes| G["AsyncVideoFrameLoader"]
    F -->|No| H["Load All Frames"]
    
    E --> I["Normalize Images"]
    G --> I
    H --> I
    
    I --> J["Return Frames, Height, Width"]
```

Sources: [sam2/utils/misc.py:172-309]()

### Asynchronous Video Loading

For better user experience, SAM2 provides `AsyncVideoFrameLoader` to load video frames in a background thread:

```mermaid
classDiagram
    class AsyncVideoFrameLoader {
        -img_paths
        -image_size
        -offload_video_to_cpu
        -img_mean
        -img_std
        -images
        -thread
        +__init__()
        +__getitem__(index)
        +__len__()
    }
```

Key features:
- First frame loaded immediately (to get video dimensions)
- Remaining frames loaded asynchronously in background
- Thread-based loading with progress bar
- Exception handling for thread safety

Sources: [sam2/utils/misc.py:104-169]()

## SAM2 Transforms Pipeline

SAM2 provides a dedicated transforms class for preprocessing images and handling coordinate transformations.

### SAM2Transforms

The `SAM2Transforms` class handles:
1. Image resizing and normalization
2. Coordinate transformation between different spaces
3. Mask post-processing

```mermaid
classDiagram
    class SAM2Transforms {
        +resolution
        +mask_threshold
        +max_hole_area
        +max_sprinkle_area
        +mean
        +std
        +__call__(x)
        +forward_batch(img_list)
        +transform_coords(coords, normalize, orig_hw)
        +transform_boxes(boxes, normalize, orig_hw)
        +postprocess_masks(masks, orig_hw)
    }
```

Sources: [sam2/utils/transforms.py:15-118]()

### Coordinate Transformations

The transforms pipeline includes functions to handle coordinate conversions between:
- Absolute image coordinates
- Normalized coordinates (0-1)
- Model input resolution coordinates

This is critical for correctly processing point prompts and bounding boxes:

```mermaid
flowchart LR
    A["Input Coordinates\n(Image Space)"] --> B["transform_coords()"]
    B --> C{"normalize?"}
    C -->|Yes| D["Divide by Image\nDimensions"]
    C -->|No| E["Use Normalized\nCoordinates"]
    D --> F["Multiply by\nModel Resolution"]
    E --> F
    F --> G["Output Coordinates\n(Model Space)"]
```

Sources: [sam2/utils/transforms.py:46-74]()

## Helper Functions

Several helper functions support the main utilities:

1. `_load_img_as_tensor()` - Low-level image loading utility
2. `concat_points()` - Function to concatenate new and existing point prompts

```python
# Example: Adding new points to existing prompts
new_prompt = concat_points(
    old_point_inputs,  # Existing points and labels (or None)
    new_points,        # New point coordinates
    new_labels         # New point labels
)
```

Sources: [sam2/utils/misc.py:92-101]() [sam2/utils/misc.py:341-349]()

## Usage Examples

### Loading Video Frames

```python
# Load frames from a video file
frames, height, width = load_video_frames(
    video_path="path/to/video.mp4",
    image_size=1024,              # Target resolution
    offload_video_to_cpu=False,   # Keep frames on GPU
    compute_device=torch.device("cuda")
)

# Load frames from a directory of JPEGs (with async loading)
frames, height, width = load_video_frames(
    video_path="path/to/frames/", 
    image_size=1024,
    offload_video_to_cpu=True,    # Store frames on CPU to save GPU memory
    async_loading_frames=True     # Load in background
)
```

### Image Transformation

```python
# Create transforms pipeline
transforms = SAM2Transforms(
    resolution=1024,         # Model resolution
    mask_threshold=0.0,      # Threshold for binary mask
    max_hole_area=100.0      # Max area for hole filling
)

# Process a single image
transformed_img = transforms(pil_image)

# Process a batch of images
transformed_batch = transforms.forward_batch([pil_image1, pil_image2])
```

### Coordinate Transformation

```python
# Transform click coordinates from image space to model space
model_coords = transforms.transform_coords(
    coords=click_coords,        # Shape: (..., 2)
    normalize=True,             # Coordinates need normalization
    orig_hw=(image_h, image_w)  # Original image dimensions
)

# Transform bounding box from image space to model space
model_boxes = transforms.transform_boxes(
    boxes=box_coords,           # Shape: (B, 4) [x1, y1, x2, y2]
    normalize=True,
    orig_hw=(image_h, image_w)
)
```

---

