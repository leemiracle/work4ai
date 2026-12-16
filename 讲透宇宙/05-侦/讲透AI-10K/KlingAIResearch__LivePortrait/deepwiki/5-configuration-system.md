<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 5 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app.py](app.py)
- [assets/gradio/gradio_description_upload.md](assets/gradio/gradio_description_upload.md)
- [inference.py](inference.py)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/config/crop_config.py](src/config/crop_config.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/utils/check_windows_port.py](src/utils/check_windows_port.py)
- [src/utils/filter.py](src/utils/filter.py)
- [src/utils/video.py](src/utils/video.py)

</details>



## Purpose and Scope

This page documents the configuration system that controls LivePortrait's behavior across all user interfaces and execution modes. The configuration system consists of three primary dataclasses that work together to manage parameters: `ArgumentConfig` (user-facing parameters), `InferenceConfig` (model and runtime parameters), and `CropConfig` (face detection and cropping parameters).

This page covers how these configuration objects are structured, instantiated, and used throughout the system. For information about how configurations are parsed from command-line arguments, see [Command-Line Interfaces (CLI)](#2). For details about how configurations are used within the animation pipeline, see [Core Animation Pipeline](#4).

---

## Overview of the Configuration Architecture

The configuration system follows a hierarchical design where user inputs flow through multiple specialized configuration objects:

```mermaid
graph TD
    A["User Input<br/>(CLI args or Gradio UI)"] --> B["ArgumentConfig<br/>(Complete parameter set)"]
    B --> C["partial_fields utility"]
    C --> D["InferenceConfig<br/>(Model & runtime params)"]
    C --> E["CropConfig<br/>(Face detection params)"]
    D --> F["LivePortraitWrapper<br/>or LivePortraitWrapperAnimal"]
    E --> G["Cropper"]
    F --> H["LivePortraitPipeline<br/>or LivePortraitPipelineAnimal"]
    G --> H
    B --> H
```

**Diagram: Configuration Flow from User Input to Pipeline Initialization**

Sources: [app.py:19-52](), [inference.py:17-62]()

The `partial_fields` utility function [app.py:19-20]() extracts only the relevant fields from `ArgumentConfig` to initialize the more specialized configuration objects. This approach ensures each component receives only the parameters it needs while maintaining a single source of truth for all user-provided values.

---

## ArgumentConfig

`ArgumentConfig` is the primary configuration dataclass that consolidates all user-facing parameters. It serves as the entry point for both CLI and Gradio interfaces and is parsed using the `tyro` library.

### Structure and Fields

`ArgumentConfig` is defined in [src/config/argument_config.py]() and contains the following field categories:

| Category | Purpose | Example Fields |
|----------|---------|-----------------|
| **Input Arguments** | Source and driving media paths, output directory | `source`, `driving`, `output_dir` |
| **Inference Arguments** | Model precision, device selection, animation control | `flag_use_half_precision`, `device_id`, `flag_stitching` |
| **Source Crop Arguments** | Face detection and cropping for source media | `det_thresh`, `scale`, `vx_ratio`, `vy_ratio` |
| **Driving Crop Arguments** | Face detection and cropping for driving media | `scale_crop_driving_video`, `vx_ratio_crop_driving_video` |
| **Gradio Arguments** | Web server configuration | `server_port`, `share`, `server_name` |

### Key Fields

**Input Parameters** [src/config/argument_config.py:15-18]():
- `source`: Path to source portrait (image or video)
- `driving`: Path to driving video or motion template (.pkl format)
- `output_dir`: Directory for saving output animations

**Inference Control** [src/config/argument_config.py:20-37]():
- `flag_use_half_precision`: Enable FP16 inference for faster computation
- `flag_crop_driving_video`: Whether to crop the driving video
- `flag_eye_retargeting`, `flag_lip_retargeting`: Enable facial feature retargeting (experimental)
- `flag_stitching`: Enable stitching for seamless blending
- `flag_relative_motion`: Use relative motion instead of absolute
- `flag_pasteback`: Paste animated face back to original image space
- `flag_do_crop`: Crop source to face region
- `driving_option`: "expression-friendly" or "pose-friendly" motion adaptation
- `driving_multiplier`: Scale factor for expression-friendly driving motion
- `animation_region`: Restrict animation to specific regions ("exp", "pose", "lip", "eyes", "all")

**Cropping Parameters** [src/config/argument_config.py:38-50]():
- `det_thresh`: Detection threshold for face detection (default 0.15)
- `scale`: Ratio controlling face crop size (larger = smaller crop)
- `vx_ratio`, `vy_ratio`: Horizontal and vertical offsets for face positioning
- `flag_do_rot`: Enable rotation correction during cropping
- `source_max_dim`: Maximum dimension for source media (default 1280)
- `source_division`: Ensure dimensions are divisible by this value

**Gradio Server Configuration** [src/config/argument_config.py:52-57]():
- `server_port`: Port for Gradio server (default 8890)
- `share`: Enable public sharing
- `server_name`: Server address (default "127.0.0.1")
- `flag_do_torch_compile`: Enable torch.compile optimization
- `gradio_temp_dir`: Directory for temporary Gradio files

### Tyro Integration

`ArgumentConfig` uses the `tyro` library for CLI parsing. Fields are annotated with `tyro.conf.arg()` to provide command-line aliases:

```python
source: Annotated[str, tyro.conf.arg(aliases=["-s"])] = make_abs_path('...')
driving: Annotated[str, tyro.conf.arg(aliases=["-d"])] = make_abs_path('...')
output_dir: Annotated[str, tyro.conf.arg(aliases=["-o"])] = 'animations/'
```

This allows users to invoke the CLI with short flags: `python inference.py -s source.jpg -d driving.mp4 -o output/`

Sources: [src/config/argument_config.py](), [app.py:33](), [inference.py:39]()

---

## InferenceConfig

`InferenceConfig` contains parameters specific to model loading and inference execution. It is instantiated from a subset of `ArgumentConfig` fields using the `partial_fields` utility.

### Structure and Fields

`InferenceConfig` is defined in [src/config/inference_config.py]() and includes:

| Field Category | Purpose |
|---|---|
| **Model Checkpoints (Human)** | Paths to pretrained weights for F, M, G, W, S modules |
| **Model Checkpoints (Animal)** | Paths to animal-specific model weights |
| **Exported Parameters** | Inference flags and animation control (subset of ArgumentConfig) |
| **Non-Exported Parameters** | Internal thresholds, input/output specifications |

### Human Model Checkpoints [src/config/inference_config.py:20-26]()

- `checkpoint_F`: Appearance feature extractor
- `checkpoint_M`: Motion extractor
- `checkpoint_G`: SPADE generator
- `checkpoint_W`: Warping module
- `checkpoint_S`: Stitching and retargeting module

### Animal Model Checkpoints [src/config/inference_config.py:28-35]()

- `checkpoint_F_animal`, `checkpoint_M_animal`, `checkpoint_G_animal`, `checkpoint_W_animal`: Animal-specific versions
- `version_animals`: Version string for model selection (default "_v1.1")
- `checkpoint_S_animal`: Currently uses human stitching module

### Exported Parameters [src/config/inference_config.py:37-57]()

These parameters are copied from `ArgumentConfig` and control inference behavior:
- `flag_use_half_precision`: FP16 inference
- `flag_crop_driving_video`: Crop driving video
- `device_id`: GPU device selection
- `flag_normalize_lip`, `flag_source_video_eye_retargeting`: Lip/eye normalization
- `flag_eye_retargeting`, `flag_lip_retargeting`: Retargeting flags
- `flag_stitching`, `flag_relative_motion`, `flag_pasteback`, `flag_do_crop`: Animation control
- `flag_do_rot`, `flag_force_cpu`, `flag_do_torch_compile`: Execution options
- `driving_option`, `driving_multiplier`: Motion adaptation
- `driving_smooth_observation_variance`: Kalman filter smoothing strength
- `source_max_dim`, `source_division`: Source media constraints
- `animation_region`: Animation region restriction

### Non-Exported Parameters [src/config/inference_config.py:59-71]()

- `lip_normalize_threshold`: Threshold for lip normalization (0.03)
- `source_video_eye_retargeting_threshold`: Eye retargeting threshold (0.18)
- `input_shape`: Model input resolution (256, 256)
- `output_format`: Output format ('mp4' or 'gif')
- `crf`: Video quality parameter (default 15)
- `output_fps`: Output frame rate (default 25)
- `mask_crop`: Preloaded mask template for cropping
- `lip_array`: Preloaded lip shape array
- `size_gif`: GIF output size (256)

### Instantiation Pattern

`InferenceConfig` is instantiated in both CLI and Gradio entry points:

```python
inference_cfg = partial_fields(InferenceConfig, args.__dict__)
```

The `partial_fields` function filters `ArgumentConfig.__dict__` to include only fields that exist in `InferenceConfig`, allowing safe initialization without requiring all fields to be present.

Sources: [src/config/inference_config.py](), [app.py:44](), [inference.py:53]()

---

## CropConfig

`CropConfig` contains parameters for face detection, landmark extraction, and image/video cropping operations. Like `InferenceConfig`, it is instantiated from `ArgumentConfig` using `partial_fields`.

### Structure and Fields

`CropConfig` is defined in [src/config/crop_config.py]() and includes:

| Field Category | Purpose |
|---|---|
| **Model Paths** | Paths to face detection and landmark models |
| **Device Configuration** | GPU device and CPU fallback settings |
| **Detection Parameters** | Face detection thresholds |
| **Source Cropping** | Crop size, scale, and positioning |
| **Driving Video Cropping** | Separate parameters for driving video cropping |

### Model and Resource Paths [src/config/crop_config.py:14-19]()

- `insightface_root`: Path to InsightFace model directory
- `landmark_ckpt_path`: Path to ONNX landmark detection model
- `xpose_config_file_path`: Path to X-Pose configuration (animal keypoint detection)
- `xpose_embedding_cache_path`: Path to CLIP embedding cache for X-Pose
- `xpose_ckpt_path`: Path to X-Pose model weights

### Device Configuration [src/config/crop_config.py:20-21]()

- `device_id`: GPU device ID (default 0)
- `flag_force_cpu`: Force CPU inference (experimental)

### Detection and Cropping Parameters [src/config/crop_config.py:22-35]()

**Face Detection:**
- `det_thresh`: Detection threshold (default 0.1)

**Source Image/Video Cropping:**
- `dsize`: Crop size in pixels (default 512)
- `scale`: Scale factor for crop region (default 2.3)
- `vx_ratio`, `vy_ratio`: Horizontal and vertical positioning offsets
- `max_face_num`: Maximum faces to detect (0 = unlimited)
- `flag_do_rot`: Enable rotation correction
- `animal_face_type`: Landmark type for animals ("animal_face_9" or "animal_face_68")

**Driving Video Cropping:**
- `scale_crop_driving_video`: Scale factor for driving video (default 2.2)
- `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video`: Positioning offsets
- `direction`: Cropping direction ("large-small")

### Instantiation Pattern

Like `InferenceConfig`, `CropConfig` is instantiated from `ArgumentConfig`:

```python
crop_cfg = partial_fields(CropConfig, args.__dict__)
```

Sources: [src/config/crop_config.py](), [app.py:45](), [inference.py:54]()

---

## Configuration Flow in Practice

### CLI Entry Point

The CLI entry point [inference.py]() demonstrates the complete configuration flow:

```
1. tyro.cli(ArgumentConfig)           # Parse CLI args into ArgumentConfig
2. partial_fields(InferenceConfig, ...)  # Extract inference-relevant fields
3. partial_fields(CropConfig, ...)       # Extract cropping-relevant fields
4. LivePortraitPipeline(...)             # Initialize pipeline with configs
5. live_portrait_pipeline.execute(args)  # Execute with full ArgumentConfig
```

Sources: [inference.py:36-62]()

### Gradio Entry Point

The Gradio entry point [app.py]() follows the same pattern:

```
1. tyro.cli(ArgumentConfig)           # Parse CLI args for server config
2. partial_fields(InferenceConfig, ...)  # Extract inference-relevant fields
3. partial_fields(CropConfig, ...)       # Extract cropping-relevant fields
4. GradioPipeline(...)                   # Initialize Gradio pipeline
5. User interactions trigger pipeline methods with updated parameters
```

Sources: [app.py:33-52]()

---

## Configuration Dataclass Hierarchy

```mermaid
graph TD
    A["PrintableConfig<br/>(base_config.py)"]
    B["ArgumentConfig<br/>(argument_config.py)"]
    C["InferenceConfig<br/>(inference_config.py)"]
    D["CropConfig<br/>(crop_config.py)"]
    
    A --> B
    A --> C
    A --> D
    
    B -->|partial_fields| C
    B -->|partial_fields| D
```

**Diagram: Configuration Class Hierarchy**

All three configuration dataclasses inherit from `PrintableConfig`, which provides a custom `__repr__` method for readable output. The `partial_fields` utility enables selective field extraction from `ArgumentConfig` to initialize the specialized configs.

Sources: [src/config/base_config.py](), [src/config/argument_config.py:13-14](), [src/config/inference_config.py:18-19](), [src/config/crop_config.py:12-13]()

---

## partial_fields Utility

The `partial_fields` function is a critical utility that enables safe field extraction between configuration objects:

```python
def partial_fields(target_class, kwargs):
    return target_class(**{k: v for k, v in kwargs.items() if hasattr(target_class, k)})
```

This function:
1. Accepts a target configuration class and a dictionary (typically `ArgumentConfig.__dict__`)
2. Filters the dictionary to include only keys that exist as fields in the target class
3. Instantiates the target class with the filtered dictionary

This pattern allows `ArgumentConfig` to be a superset of all parameters, with specialized configs extracting only their relevant fields. It prevents errors from unexpected fields and maintains loose coupling between configuration objects.

Sources: [app.py:19-20](), [inference.py:17-18]()

---

## Configuration Usage in Core Components

### LivePortraitWrapper Initialization

`InferenceConfig` is passed to `LivePortraitWrapper` to control model loading and inference behavior. The wrapper uses fields like `flag_use_half_precision`, `device_id`, and checkpoint paths to initialize neural network modules.

### Cropper Initialization

`CropConfig` is passed to `Cropper` to configure face detection thresholds, landmark extraction, and cropping parameters. The cropper uses `det_thresh`, `scale`, and positioning parameters to extract face regions.

### Pipeline Execution

The full `ArgumentConfig` is passed to `LivePortraitPipeline.execute()` to control the complete animation workflow, including animation region selection, retargeting options, and output formatting.

Sources: [src/live_portrait_pipeline.py](), [src/utils/cropper.py]()

---

## Configuration Differences: Human vs. Animal Modes

Both human and animal modes use the same configuration system, but with different model checkpoints and feature sets:

| Aspect | Human Mode | Animal Mode |
|--------|-----------|------------|
| **Pipeline Class** | `LivePortraitPipeline` | `LivePortraitPipelineAnimal` |
| **Wrapper Class** | `LivePortraitWrapper` | `LivePortraitWrapperAnimal` |
| **Model Checkpoints** | Human-specific weights | Animal-specific weights (v1.1) |
| **Landmark Detection** | InsightFace (68 points) | X-Pose (9 or 68 points) |
| **Stitching/Retargeting** | Fully supported | Limited/disabled |
| **Feature Set** | Full (stitching, retargeting, pose/exp control) | Reduced (basic animation only) |

The configuration system supports both modes through conditional logic in `InferenceConfig` and `CropConfig`, with animal-specific checkpoint paths and parameters.

Sources: [src/config/inference_config.py:20-35](), [src/config/crop_config.py:16-19]()

---

