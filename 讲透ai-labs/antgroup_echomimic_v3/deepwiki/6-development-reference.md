<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · page 6 Development Reference · fetched 2026-11-19 -->

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/face_detect.py](src/face_detect.py)
- [src/utils.py](src/utils.py)

</details>



This document provides technical reference information for developers working with the EchoMimicV3 codebase. It covers utility functions, helper components, and internal tools used for data preparation, image processing, and video generation workflows.

For distributed training setup and optimization, see [Distributed Training](#5). For inference configuration and usage patterns, see [Inference and Usage](#4).

## Core Utility Functions

EchoMimicV3 provides a comprehensive set of utility functions for handling multi-modal data processing, image manipulation, and video generation workflows. These utilities form the foundation layer that supports the main pipeline operations.

### Utility Function Categories

```mermaid
graph TD
    subgraph "Core Utilities"
        FilterKwargs["`filter_kwargs`<br/>Function Parameter Filtering"]
        ImageRes["`get_width_and_height_from_image_and_base_resolution`<br/>Resolution Calculation"]
    end
    
    subgraph "Image Processing"
        ColorTransfer["`color_transfer`<br/>Color Distribution Transfer"]
        GetImageLatent["`get_image_latent`<br/>Single Image Processing"]
    end
    
    subgraph "Video Processing" 
        SaveVideoGrid["`save_videos_grid`<br/>Video Grid Export"]
        SaveVideoGrid2["`save_videos_grid2`<br/>Alternative Grid Export"]
        GetVideoLatent["`get_video_to_video_latent`<br/>Video Input Processing"]
    end
    
    subgraph "Latent Generation"
        ImageToVideo["`get_image_to_video_latent`<br/>Image Animation Setup"]
        ImageToVideo2["`get_image_to_video_latent2`<br/>Enhanced Processing"]
        ImageToVideo3["`get_image_to_video_latent3`<br/>List Input Support"]
    end
    
    subgraph "Face Detection"
        FaceDetect["`get_mask_coord`<br/>RetinaFace Detection"]
    end
    
    FilterKwargs --> ImageRes
    ColorTransfer --> SaveVideoGrid
    ColorTransfer --> SaveVideoGrid2
    
    ImageToVideo --> GetVideoLatent
    ImageToVideo2 --> GetVideoLatent  
    ImageToVideo3 --> GetVideoLatent
    
    GetImageLatent --> ImageToVideo
    FaceDetect --> ImageToVideo
```

**Sources:** [src/utils.py:12-16](), [src/utils.py:18-24](), [src/face_detect.py:8-25]()

## Face Detection System

The face detection system uses RetinaFace for extracting facial coordinates from input images, which are essential for generating face masks used in the animation pipeline.

### Face Detection Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        ImagePath["`image_path`<br/>String Path"]
        PILImage["`Image.open()`<br/>PIL RGB Conversion"]
        NumpyArray["`np.array()`<br/>BGR Format"]
    end
    
    subgraph "RetinaFace Detection"
        RetinaDetect["`RetinaFace.detect_faces()`<br/>Facial Area Detection"]
        FaceAreas["`facial_areas`<br/>Detection Results"]
        FaceCoords["`face['facial_area']`<br/>Coordinate Extraction"]
    end
    
    subgraph "Output Format"
        MaskCoords["`y, y2, x, x2, height, width`<br/>Mask Coordinates"]
    end
    
    ImagePath --> PILImage
    PILImage --> NumpyArray
    NumpyArray --> RetinaDetect
    RetinaDetect --> FaceAreas
    FaceAreas --> FaceCoords
    FaceCoords --> MaskCoords
```

The `get_mask_coord` function processes images to extract facial bounding boxes:

| Parameter | Type | Description |
|-----------|------|-------------|
| `image_path` | str | Path to input image file |
| **Returns** | tuple | `(y, y2, x, x2, height, width)` coordinates |

**Sources:** [src/face_detect.py:8-25](), [src/face_detect.py:17-24]()

## Image and Video Processing Utilities

### Color Transfer System

The color transfer functionality maintains visual consistency across video frames by transferring color distributions between images.

```mermaid
graph TD
    subgraph "Color Transfer Process"
        SourceImg["`sc`<br/>Source Image"]
        DestImg["`dc`<br/>Destination Image"]
        
        subgraph "LAB Conversion"
            RGB2LAB1["`cv2.cvtColor(sc, COLOR_RGB2LAB)`"]
            RGB2LAB2["`cv2.cvtColor(dc, COLOR_RGB2LAB)`"]
        end
        
        subgraph "Statistics Calculation"
            GetStats1["`get_mean_and_std(sc)`<br/>s_mean, s_std"]
            GetStats2["`get_mean_and_std(dc)`<br/>t_mean, t_std"]
        end
        
        subgraph "Transfer Application"
            Transfer["`((sc - s_mean) * (t_std / s_std)) + t_mean`"]
            Clamp["`np.putmask() clamping [0,255]`"]
            LAB2RGB["`cv2.cvtColor(COLOR_LAB2RGB)`"]
        end
    end
    
    SourceImg --> RGB2LAB1
    DestImg --> RGB2LAB2
    RGB2LAB1 --> GetStats1
    RGB2LAB2 --> GetStats2
    GetStats1 --> Transfer
    GetStats2 --> Transfer
    Transfer --> Clamp
    Clamp --> LAB2RGB
```

**Sources:** [src/utils.py:26-52](), [src/utils.py:38-47]()

### Video Grid Export Functions

Two main functions handle video grid export with different color transfer strategies:

| Function | Color Reference | Use Case |
|----------|----------------|----------|
| `save_videos_grid` | First frame (`outputs[0]`) | Standard video export |
| `save_videos_grid2` | Second-to-last frame (`outputs[-2]`) | Alternative reference |

Both functions support:
- Configurable grid layout via `n_rows` parameter
- Frame rate control via `fps` parameter  
- Multiple output formats (MP4, GIF)
- Optional rescaling from `[-1,1]` to `[0,1]` range

**Sources:** [src/utils.py:54-78](), [src/utils.py:80-104]()

## Latent Generation System

The latent generation system prepares input data for the diffusion pipeline by converting images and videos into the appropriate tensor format with corresponding masks.

### Image-to-Video Latent Generation

```mermaid
graph TD
    subgraph "Input Validation"
        StartImg["`validation_image_start`<br/>PIL Image or Path"]
        EndImg["`validation_image_end`<br/>PIL Image or Path"]
        VideoLen["`video_length`<br/>Frame Count"]
        SampleSize["`sample_size`<br/>[height, width]"]
    end
    
    subgraph "Image Processing"
        LoadResize["`Image.open().resize()`<br/>Load and Resize"]
        TensorConv["`torch.from_numpy()`<br/>Tensor Conversion"]
        TileVideo["`torch.tile()`<br/>Video Tensor Creation"]
    end
    
    subgraph "Mask Generation"
        ZeroMask["`torch.zeros_like()`<br/>Base Mask"]
        MaskFill["`mask[:, :, 1:] = 255`<br/>Animation Region"]
    end
    
    subgraph "Output Tensors"
        InputVideo["`input_video`<br/>[1, 3, T, H, W]"]
        InputMask["`input_video_mask`<br/>[1, 1, T, H, W]"]
        ClipImage["`clip_image`<br/>PIL Reference"]
    end
    
    StartImg --> LoadResize
    EndImg --> LoadResize
    LoadResize --> TensorConv
    TensorConv --> TileVideo
    TileVideo --> InputVideo
    
    TileVideo --> ZeroMask
    ZeroMask --> MaskFill
    MaskFill --> InputMask
    
    LoadResize --> ClipImage
```

The system provides three variants of image-to-video latent generation:

| Function | Key Features |
|----------|-------------|
| `get_image_to_video_latent` | Basic implementation with single/multi-image support |
| `get_image_to_video_latent2` | Enhanced with Lanczos resampling |
| `get_image_to_video_latent3` | Improved list handling and validation |

**Sources:** [src/utils.py:106-200](), [src/utils.py:278-372](), [src/utils.py:377-475]()

### Video-to-Video Processing

The `get_video_to_video_latent` function handles video input processing:

```mermaid
graph LR
    subgraph "Video Input"
        VideoPath["`input_video_path`<br/>String Path"]
        VideoFPS["`fps`<br/>Target Frame Rate"]
        OriginalFPS["`cap.get(CAP_PROP_FPS)`<br/>Source Frame Rate"]
    end
    
    subgraph "Frame Processing"
        FrameSkip["`frame_skip = max(1, int(original_fps // fps))`"]
        FrameResize["`cv2.resize(frame, sample_size)`"]
        ColorConvert["`cv2.cvtColor(BGR2RGB)`"]
    end
    
    subgraph "Tensor Preparation"
        TensorConv["`torch.from_numpy()`"]
        Permute["`permute([3, 0, 1, 2])`"]
        Normalize["`/ 255`"]
    end
    
    VideoPath --> OriginalFPS
    VideoFPS --> FrameSkip
    OriginalFPS --> FrameSkip
    FrameSkip --> FrameResize
    FrameResize --> ColorConvert
    ColorConvert --> TensorConv
    TensorConv --> Permute
    Permute --> Normalize
```

**Sources:** [src/utils.py:202-261](), [src/utils.py:204-229]()

## Function Parameter Filtering

The `filter_kwargs` utility provides dynamic parameter filtering for class initialization:

```python
def filter_kwargs(cls, kwargs):
    sig = inspect.signature(cls.__init__)
    valid_params = set(sig.parameters.keys()) - {'self', 'cls'}
    filtered_kwargs = {k: v for k, v in kwargs.items() if k in valid_params}
    return filtered_kwargs
```

This function is used throughout the codebase to safely pass parameters to various model constructors by filtering out invalid arguments based on method signatures.

**Sources:** [src/utils.py:12-16]()

## Resolution Calculation

The `get_width_and_height_from_image_and_base_resolution` function maintains aspect ratio while scaling to target pixel counts:

```python
def get_width_and_height_from_image_and_base_resolution(image, base_resolution):
    target_pixels = int(base_resolution) * int(base_resolution)
    original_width, original_height = Image.open(image).size
    ratio = (target_pixels / (original_width * original_height)) ** 0.5
    width_slider = round(original_width * ratio)
    height_slider = round(original_height * ratio)
    return height_slider, width_slider
```

This utility ensures consistent image scaling across the pipeline while preserving original aspect ratios.

**Sources:** [src/utils.py:18-24]()

---

