<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 7 Image Processing Subsystem · fetched 2026-11-12 -->

# Image Processing Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- latentsync/utils/affine_transform.py
- latentsync/utils/image_processor.py

</details>



## Purpose and Scope

The Image Processing Subsystem handles the preprocessing of input images and videos for the LatentSync pipeline. This subsystem is responsible for face detection, alignment, affine transformations, masking, and video frame processing. It serves as the critical first stage in the inference pipeline, preparing visual data for the diffusion model.

For information about the core inference pipeline that consumes the output of this subsystem, see [Core Components](#2.1). For training-related image processing, see [Data Preprocessing Pipeline](#4).

## Architecture Overview

The subsystem consists of three main components that work together to transform raw images and videos into the format required by the LatentSync diffusion model:

```mermaid
graph TB
    subgraph "Input Sources"
        RAW_IMAGE["Raw Image/Video Frame"]
        RAW_VIDEO["Raw Video File"]
    end
    
    subgraph "Core Processing Components"
        FACE_DETECTOR["FaceDetector"]
        ALIGN_RESTORE["AlignRestore"]
        IMAGE_PROCESSOR["ImageProcessor"]
        VIDEO_PROCESSOR["VideoProcessor"]
    end
    
    subgraph "Processing Operations"
        FACE_DETECTION["Face Detection & Landmark Extraction"]
        AFFINE_TRANSFORM["Affine Transformation"]
        MASK_APPLICATION["Mask Application"]
        NORMALIZATION["Normalization & Resizing"]
    end
    
    subgraph "Outputs"
        PROCESSED_IMAGE["Processed Image Tensor"]
        MASKED_IMAGE["Masked Image Tensor"]
        MASK_TENSOR["Mask Tensor"]
        AFFINE_MATRIX["Affine Matrix"]
    end
    
    RAW_IMAGE --> IMAGE_PROCESSOR
    RAW_VIDEO --> VIDEO_PROCESSOR
    
    IMAGE_PROCESSOR --> FACE_DETECTOR
    IMAGE_PROCESSOR --> ALIGN_RESTORE
    VIDEO_PROCESSOR --> IMAGE_PROCESSOR
    
    FACE_DETECTOR --> FACE_DETECTION
    ALIGN_RESTORE --> AFFINE_TRANSFORM
    IMAGE_PROCESSOR --> MASK_APPLICATION
    IMAGE_PROCESSOR --> NORMALIZATION
    
    FACE_DETECTION --> AFFINE_TRANSFORM
    AFFINE_TRANSFORM --> PROCESSED_IMAGE
    MASK_APPLICATION --> MASKED_IMAGE
    MASK_APPLICATION --> MASK_TENSOR
    AFFINE_TRANSFORM --> AFFINE_MATRIX
    NORMALIZATION --> PROCESSED_IMAGE
```

**Sources:** [latentsync/utils/image_processor.py:1-123](), [latentsync/utils/affine_transform.py:1-146]()

## Core Components

### AlignRestore Class

The `AlignRestore` class handles face alignment and restoration using affine transformations. It is initialized with specific parameters for face template alignment and supports both alignment and restoration operations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `align_points` | int | 3 | Number of landmark points for alignment |
| `resolution` | int | 256 | Target resolution for face alignment |
| `device` | str | "cpu" | Device for tensor operations |
| `dtype` | torch.dtype | torch.float16 | Data type for computations |

The class maintains a face template with predefined landmark positions and scaling ratios based on the target resolution.

```mermaid
graph TB
    subgraph "AlignRestore Components"
        FACE_TEMPLATE["face_template<br/>np.array[[19-2, 30-10], [56+2, 30-10], [37.5, 45-5]]"]
        CROP_RATIO["crop_ratio<br/>resolution/256 * 2.8"]
        FACE_SIZE["face_size<br/>(75*ratio, 100*ratio)"]
        FILL_VALUE["fill_value<br/>[127, 127, 127]"]
    end
    
    subgraph "Main Operations"
        ALIGN_WARP["align_warp_face()"]
        RESTORE_IMG["restore_img()"]
        TRANSFORM_POINTS["transformation_from_points()"]
    end
    
    subgraph "Tensor Operations"
        KORNIA_WARP["kornia.geometry.transform.warp_affine()"]
        KORNIA_INVERT["kornia.geometry.transform.invert_affine_transform()"]
        KORNIA_EROSION["kornia.morphology.erosion()"]
        KORNIA_BLUR["kornia.filters.gaussian_blur2d()"]
    end
    
    FACE_TEMPLATE --> TRANSFORM_POINTS
    CROP_RATIO --> FACE_SIZE
    FACE_SIZE --> ALIGN_WARP
    FILL_VALUE --> KORNIA_WARP
    
    ALIGN_WARP --> KORNIA_WARP
    RESTORE_IMG --> KORNIA_INVERT
    RESTORE_IMG --> KORNIA_EROSION
    RESTORE_IMG --> KORNIA_BLUR
    TRANSFORM_POINTS --> ALIGN_WARP
```

**Sources:** [latentsync/utils/affine_transform.py:10-24](), [latentsync/utils/affine_transform.py:25-42](), [latentsync/utils/affine_transform.py:44-96]()

### ImageProcessor Class

The `ImageProcessor` class provides high-level image processing functionality, combining face detection, alignment, masking, and normalization operations.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `affine_transform()` | Align face to template | Image tensor | Aligned face, box, affine matrix |
| `preprocess_fixed_mask_image()` | Apply fixed mask | Image tensor | Pixel values, masked values, mask |
| `prepare_masks_and_masked_images()` | Batch process images | Image batch | Processed batch tensors |
| `process_images()` | Basic image processing | Image batch | Normalized pixel values |

**Sources:** [latentsync/utils/image_processor.py:34-101]()

### VideoProcessor Class

The `VideoProcessor` class extends image processing capabilities to handle video sequences, processing each frame individually while maintaining temporal consistency.

**Sources:** [latentsync/utils/image_processor.py:103-117]()

## Face Alignment and Transformation Process

The face alignment process uses a three-point landmark system to align faces to a predefined template, ensuring consistent face positioning across all processed images.

```mermaid
graph TB
    subgraph "Landmark Detection"
        INPUT_IMAGE["Input Image"]
        FACE_DETECTOR["FaceDetector.detect()"]
        LANDMARK_106["106 Facial Landmarks"]
    end
    
    subgraph "Key Point Extraction"
        LEFT_EYE["Left Eye Center<br/>landmarks[43,48,49,51,50]"]
        RIGHT_EYE["Right Eye Center<br/>landmarks[101:106]"]
        NOSE_CENTER["Nose Center<br/>landmarks[74,77,83,86]"]
    end
    
    subgraph "Affine Transformation"
        LANDMARKS_3["3 Key Points"]
        FACE_TEMPLATE["Face Template"]
        AFFINE_MATRIX["Affine Matrix Calculation"]
        KORNIA_WARP["kornia.warp_affine()"]
    end
    
    subgraph "Output"
        ALIGNED_FACE["Aligned Face"]
        BOUNDING_BOX["Bounding Box"]
        TRANSFORM_MATRIX["Transform Matrix"]
    end
    
    INPUT_IMAGE --> FACE_DETECTOR
    FACE_DETECTOR --> LANDMARK_106
    
    LANDMARK_106 --> LEFT_EYE
    LANDMARK_106 --> RIGHT_EYE
    LANDMARK_106 --> NOSE_CENTER
    
    LEFT_EYE --> LANDMARKS_3
    RIGHT_EYE --> LANDMARKS_3
    NOSE_CENTER --> LANDMARKS_3
    
    LANDMARKS_3 --> AFFINE_MATRIX
    FACE_TEMPLATE --> AFFINE_MATRIX
    AFFINE_MATRIX --> KORNIA_WARP
    
    KORNIA_WARP --> ALIGNED_FACE
    KORNIA_WARP --> BOUNDING_BOX
    AFFINE_MATRIX --> TRANSFORM_MATRIX
```

**Sources:** [latentsync/utils/image_processor.py:54-71](), [latentsync/utils/affine_transform.py:25-42](), [latentsync/utils/affine_transform.py:98-145]()

## Mask Processing

The subsystem uses a fixed mask image to define the lip region for processing. The mask is loaded once and applied consistently across all images.

### Fixed Mask Loading

The `load_fixed_mask()` function loads a predefined mask image and resizes it to match the target resolution:

```mermaid
graph LR
    subgraph "Mask Loading Process"
        MASK_FILE["mask.png<br/>latentsync/utils/mask.png"]
        CV2_LOAD["cv2.imread()"]
        COLOR_CONVERT["cv2.cvtColor(BGR2RGB)"]
        RESIZE["cv2.resize(resolution x resolution)"]
        NORMALIZE["/ 255.0"]
        REARRANGE["rearrange(h w c -> c h w)"]
        MASK_TENSOR["Mask Tensor"]
    end
    
    MASK_FILE --> CV2_LOAD
    CV2_LOAD --> COLOR_CONVERT
    COLOR_CONVERT --> RESIZE
    RESIZE --> NORMALIZE
    NORMALIZE --> REARRANGE
    REARRANGE --> MASK_TENSOR
```

**Sources:** [latentsync/utils/image_processor.py:26-31]()

### Mask Application

The mask is applied during preprocessing to create masked images that focus processing on the lip region:

| Processing Step | Operation | Formula |
|----------------|-----------|---------|
| Normalization | Convert to [-1, 1] range | `(pixel_values - 0.5) / 0.5` |
| Mask Application | Element-wise multiplication | `masked_values = pixel_values * mask_image` |
| Mask Extraction | Single channel | `mask = mask_image[0:1]` |

**Sources:** [latentsync/utils/image_processor.py:73-80]()

## Face Restoration Process

The restoration process reverses the affine transformation to place the processed face back into the original image context with proper blending.

```mermaid
graph TB
    subgraph "Restoration Inputs"
        ORIGINAL_IMG["Original Image"]
        PROCESSED_FACE["Processed Face"]
        AFFINE_MATRIX["Affine Matrix"]
    end
    
    subgraph "Inverse Transformation"
        INVERT_AFFINE["kornia.invert_affine_transform()"]
        WARP_FACE["kornia.warp_affine()"]
        WARP_MASK["kornia.warp_affine()"]
    end
    
    subgraph "Blending Operations"
        MASK_EROSION["kornia.morphology.erosion()"]
        GAUSSIAN_BLUR["kornia.filters.gaussian_blur2d()"]
        SOFT_BLEND["Soft Mask Blending"]
    end
    
    subgraph "Output"
        RESTORED_IMAGE["Restored Image"]
    end
    
    AFFINE_MATRIX --> INVERT_AFFINE
    PROCESSED_FACE --> WARP_FACE
    INVERT_AFFINE --> WARP_FACE
    INVERT_AFFINE --> WARP_MASK
    
    WARP_MASK --> MASK_EROSION
    MASK_EROSION --> GAUSSIAN_BLUR
    GAUSSIAN_BLUR --> SOFT_BLEND
    
    WARP_FACE --> SOFT_BLEND
    ORIGINAL_IMG --> SOFT_BLEND
    SOFT_BLEND --> RESTORED_IMAGE
```

**Sources:** [latentsync/utils/affine_transform.py:44-96]()

## Configuration and Usage

### Initialization Parameters

The subsystem components can be configured for different resolutions and devices:

```python
# ImageProcessor initialization
image_processor = ImageProcessor(
    resolution=512,        # Target resolution
    device="cuda",         # Processing device
    mask_image=None       # Optional custom mask
)

# VideoProcessor initialization  
video_processor = VideoProcessor(
    resolution=512,        # Target resolution
    device="cuda"         # Processing device
)
```

### Processing Pipeline Integration

The image processing subsystem integrates with the main inference pipeline through standardized tensor outputs:

| Output Tensor | Shape | Data Type | Range | Purpose |
|---------------|-------|-----------|--------|---------|
| `pixel_values` | (B, C, H, W) | float32 | [-1, 1] | Normalized images |
| `masked_pixel_values` | (B, C, H, W) | float32 | [-1, 1] | Masked lip region |
| `masks` | (B, 1, H, W) | float32 | [0, 1] | Binary masks |
| `affine_matrix` | (B, 2, 3) | float32 | - | Transformation matrices |

**Sources:** [latentsync/utils/image_processor.py:82-91](), [latentsync/utils/image_processor.py:93-100]()

---

