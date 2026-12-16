<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 6 Utility Modules · fetched 2026-11-19 -->

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/animal_landmark_runner.py](src/utils/animal_landmark_runner.py)
- [src/utils/cropper.py](src/utils/cropper.py)
- [src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu](src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu)
- [src/utils/video.py](src/utils/video.py)

</details>



## Purpose and Scope

This page documents the essential utility modules that support the LivePortrait animation pipeline. These utilities handle critical operations including video processing, face detection and cropping, and animal landmark detection. For information about the core animation pipeline itself, see [Core Animation Pipeline](#4). For configuration details, see [Configuration System](#5).

The utility modules are organized into three main categories:

1. **Video Processing** – frame-to-video conversion, audio merging, FPS handling
2. **Face Cropping and Detection** – the `Cropper` class for preprocessing images and videos
3. **Animal Landmark Detection** – the `XPoseRunner` class for detecting keypoints on animal subjects

---

## Video Processing Utilities

The `src/utils/video.py` module provides functions for manipulating video files and converting between image sequences and video formats. These utilities are used throughout the pipeline for input/output operations and frame concatenation.

### Core Functions

| Function | Purpose |
|----------|---------|
| `images2video()` | Convert a list of image arrays to a video file using FFmpeg |
| `video2gif()` | Convert a video file to an animated GIF with optional resizing |
| `get_fps()` | Extract the frames-per-second (FPS) value from a video file |
| `has_audio_stream()` | Check if a video file contains an audio stream using FFprobe |
| `add_audio_to_video()` | Merge audio from one video into a silent video |
| `concat_frames()` | Horizontally concatenate driving, source, and output frames for visualization |
| `change_video_fps()` | Re-encode a video at a different frame rate |
| `merge_audio_video()` | Legacy function to merge audio and video streams |
| `blend()` | Blend an image with a background color using a mask |

### VideoWriter Class

The `VideoWriter` class [src/utils/video.py:105-130]() provides a streaming interface for writing frames to video files without loading all frames into memory. This is useful for processing long videos or when memory is constrained.

**Key Methods:**
- `__init__(**kwargs)` – Initialize the writer with FPS, output path, codec, and pixel format
- `write(image)` – Append a single frame to the video
- `close()` – Finalize and close the video file

### FFmpeg Integration

All video operations rely on FFmpeg and FFprobe command-line tools. The `exec_cmd()` helper [src/utils/video.py:21-22]() wraps subprocess calls to execute FFmpeg commands. Key parameters for video encoding include:

- `fps` – frames per second (default: 30)
- `codec` – video codec (default: `libx264`)
- `crf` – quality parameter, lower is better (default: 18)
- `pixelformat` – pixel format (default: `yuv420p`)
- `macro_block_size` – macro block size for encoding (default: 2)

Sources: [src/utils/video.py]()

---

## Cropper Module

The `Cropper` class in [src/utils/cropper.py]() is responsible for detecting faces in images and videos, extracting facial landmarks, and cropping regions of interest. It supports both human and animal face detection.

### Initialization and Configuration

The `Cropper` is initialized with a `CropConfig` object and several runtime flags [src/utils/cropper.py:42-86]():

```
Cropper(
    crop_cfg=CropConfig(...),
    image_type='human_face' or 'animal_face',
    device_id=0,
    flag_force_cpu=False,
    flag_use_half_precision=True
)
```

**Key Components:**
- `face_analysis_wrapper` – InsightFace-based face detector for human faces
- `human_landmark_runner` – Landmark detector for human facial landmarks (106 points)
- `animal_landmark_runner` – XPose-based landmark detector for animal faces (9 or 68 points)

### Human Face Cropping

#### `crop_source_image()`

Crops a single source image and extracts facial landmarks [src/utils/cropper.py:93-151]():

1. Detects face using InsightFace's `buffalo_l` model
2. Extracts 106 facial landmarks
3. Crops the face region using `crop_image()` utility
4. Refines landmarks using `HumanLandmark` runner
5. Returns a dictionary with cropped image, landmarks, and transformation matrices

#### `crop_source_video()`

Processes a video frame-by-frame with landmark tracking [src/utils/cropper.py:172-223]():

1. Detects face in the first frame
2. Tracks landmarks in subsequent frames using the previous frame's landmarks as initialization
3. Crops each frame and stores results in a `Trajectory` object
4. Returns lists of cropped frames, landmarks, and transformation matrices

#### `crop_driving_video()`

Crops a driving video with a global bounding box [src/utils/cropper.py:225-282]():

1. Detects faces and landmarks in all frames
2. Computes a global bounding box that encompasses all frames
3. Crops all frames using this global box for consistency
4. Returns cropped frames and landmarks

### Animal Face Cropping

For animal subjects, the `Cropper` uses the `XPoseRunner` to detect landmarks instead of InsightFace. The `crop_source_image()` method automatically switches behavior based on the `image_type` parameter [src/utils/cropper.py:115-129]().

### Trajectory Data Structure

The `Trajectory` dataclass [src/utils/cropper.py:28-38]() stores intermediate results during video processing:

| Field | Type | Purpose |
|-------|------|---------|
| `start` | int | First frame index with detected face |
| `end` | int | Last frame index with detected face |
| `lmk_lst` | List[ndarray] | Landmarks in original image space |
| `bbox_lst` | List[ndarray] | Bounding boxes |
| `M_c2o_lst` | List[ndarray] | Transformation matrices (crop-to-original) |
| `frame_rgb_lst` | List[ndarray] | Original frames |
| `lmk_crop_lst` | List[ndarray] | Landmarks in cropped space |
| `frame_rgb_crop_lst` | List[ndarray] | Cropped frames |

### Configuration Updates

The `update_config()` method [src/utils/cropper.py:88-91]() allows runtime modification of crop parameters without reinitializing the `Cropper`.

Sources: [src/utils/cropper.py]()

---

## Animal Landmark Detection (XPose)

The `XPoseRunner` class in [src/utils/animal_landmark_runner.py]() provides animal keypoint detection using the X-Pose model. This is a specialized landmark detector for non-human subjects.

### Model Loading and Initialization

The `XPoseRunner` loads a pre-trained X-Pose model and cached CLIP text embeddings [src/utils/animal_landmark_runner.py:26-40]():

```
XPoseRunner(
    model_config_path='path/to/config.py',
    model_checkpoint_path='path/to/checkpoint.pth',
    embeddings_cache_path='path/to/embeddings',
    cpu_only=False,
    device_id=0,
    flag_use_half_precision=True
)
```

**Key Attributes:**
- `model` – The X-Pose neural network model
- `device` – CUDA or CPU device for inference
- `ins_text_embeddings_9` / `ins_text_embeddings_68` – Cached instance embeddings for 9 or 68 keypoint models
- `kpt_text_embeddings_9` / `kpt_text_embeddings_68` – Cached keypoint embeddings

### Inference Pipeline

#### `load_image()`

Preprocesses an image for model input [src/utils/animal_landmark_runner.py:51-59]():

1. Converts PIL Image to RGB
2. Resizes to 800 pixels (fixed size)
3. Normalizes using ImageNet statistics
4. Returns both PIL and tensor versions

#### `get_unipose_output()`

Runs the X-Pose model and post-processes outputs [src/utils/animal_landmark_runner.py:61-104]():

1. Selects appropriate cached embeddings based on keypoint count (9 or 68)
2. Constructs target dictionary with text prompts and embeddings
3. Runs model inference with optional half-precision (FP16)
4. Filters predictions by confidence threshold
5. Applies Non-Maximum Suppression (NMS) to remove duplicate detections
6. Returns filtered bounding boxes and keypoints

#### `run()`

Main entry point for landmark detection [src/utils/animal_landmark_runner.py:106-129]():

1. Loads the image
2. Calls `get_unipose_output()` to get raw predictions
3. Rescales keypoints from normalized coordinates to image space
4. Returns keypoints as an Nx2 array (N = 9 or 68)

### CUDA Acceleration

The X-Pose model includes a CUDA-accelerated `MultiScaleDeformableAttention` operator implemented in [src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu](). This operator:

- Performs multi-scale deformable attention on feature maps
- Supports both forward and backward passes for training
- Uses efficient im2col operations for GPU computation
- Handles batched processing with configurable `im2col_step`

### Warmup

The `warmup()` method [src/utils/animal_landmark_runner.py:131-138]() performs a dummy inference pass to initialize CUDA kernels and measure initialization time.

Sources: [src/utils/animal_landmark_runner.py](), [src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu]()

---

## Integration with the Pipeline

The following diagram shows how utility modules integrate with the core pipeline:

```mermaid
graph TD
    subgraph "User Input"
        SourceImg["Source Image/Video"]
        DrivingVid["Driving Video/Template"]
    end

    subgraph "Utility Modules"
        Cropper["Cropper<br/>(crop_source_image,<br/>crop_source_video,<br/>crop_driving_video)"]
        VideoUtils["Video Utils<br/>(images2video,<br/>get_fps,<br/>add_audio_to_video)"]
        XPose["XPoseRunner<br/>(run, load_image,<br/>get_unipose_output)"]
    end

    subgraph "Core Pipeline"
        Pipeline["LivePortraitPipeline<br/>or<br/>LivePortraitPipelineAnimal"]
    end

    subgraph "Output"
        AnimatedVideo["Animated Video"]
    end

    SourceImg --> Cropper
    DrivingVid --> Cropper
    Cropper --> Pipeline
    
    Cropper --> XPose
    XPose --> Cropper
    
    Pipeline --> VideoUtils
    VideoUtils --> AnimatedVideo
```

Sources: [src/utils/video.py](), [src/utils/cropper.py](), [src/utils/animal_landmark_runner.py]()

---

## Cropper Workflow Diagram

The following diagram details the internal workflow of the `Cropper` class for human face processing:

```mermaid
graph LR
    subgraph "Input"
        ImgOrVid["Image or Video Frames"]
    end

    subgraph "Face Detection"
        FaceAnalysis["FaceAnalysisDIY<br/>(InsightFace buffalo_l)"]
        Detect["Detect Face<br/>+ 106 Landmarks"]
    end

    subgraph "Landmark Refinement"
        HumanLM["HumanLandmark<br/>(ONNX Model)"]
        Refine["Refine 106<br/>Landmarks"]
    end

    subgraph "Cropping"
        CropImage["crop_image()<br/>utility"]
        Crop["Extract Face Region<br/>+ Transform Matrix"]
    end

    subgraph "Output"
        CropDict["Dictionary:<br/>img_crop,<br/>lmk_crop,<br/>M_c2o"]
    end

    ImgOrVid --> FaceAnalysis
    FaceAnalysis --> Detect
    Detect --> HumanLM
    HumanLM --> Refine
    Refine --> CropImage
    CropImage --> Crop
    Crop --> CropDict
```

Sources: [src/utils/cropper.py:93-151]()

---

## XPoseRunner Inference Workflow

The following diagram shows the inference pipeline for animal landmark detection:

```mermaid
graph LR
    subgraph "Input"
        PILImg["PIL Image"]
    end

    subgraph "Preprocessing"
        LoadImg["load_image()"]
        Resize["Resize to 800px"]
        Normalize["Normalize<br/>ImageNet Stats"]
        Tensor["Convert to Tensor"]
    end

    subgraph "Model Inference"
        SelectEmbed["Select Cached<br/>Embeddings<br/>9 or 68 kpts"]
        BuildTarget["Build Target Dict<br/>with Text Prompts"]
        Forward["Model Forward Pass<br/>with FP16 Optional"]
    end

    subgraph "Post-Processing"
        ExtractOut["Extract Logits,<br/>Boxes, Keypoints"]
        Filter["Filter by<br/>Confidence"]
        NMS["Apply NMS<br/>box_ops.box_cxcywh_to_xyxy"]
    end

    subgraph "Output"
        Rescale["Rescale to<br/>Image Space"]
        KptArray["Nx2 Keypoint Array"]
    end

    PILImg --> LoadImg
    LoadImg --> Resize
    Resize --> Normalize
    Normalize --> Tensor
    Tensor --> SelectEmbed
    SelectEmbed --> BuildTarget
    BuildTarget --> Forward
    Forward --> ExtractOut
    ExtractOut --> Filter
    Filter --> NMS
    NMS --> Rescale
    Rescale --> KptArray
```

Sources: [src/utils/animal_landmark_runner.py:51-129]()

---

## Key Dependencies and External Tools

| Tool/Library | Purpose | Used By |
|--------------|---------|---------|
| FFmpeg | Video encoding and frame extraction | `images2video()`, `change_video_fps()` |
| FFprobe | Video metadata extraction | `has_audio_stream()`, `get_fps()` |
| InsightFace | Human face detection and alignment | `Cropper` (human mode) |
| ONNX Runtime | Landmark model inference | `HumanLandmark`, `XPoseRunner` |
| PyTorch | Deep learning framework | `XPoseRunner` model loading and inference |
| OpenCV | Image processing | Cropping, resizing, color conversion |
| Pillow | Image I/O | `XPoseRunner.load_image()` |
| imageio | Video I/O | `images2video()`, `VideoWriter` |

Sources: [src/utils/video.py](), [src/utils/cropper.py](), [src/utils/animal_landmark_runner.py]()

---

