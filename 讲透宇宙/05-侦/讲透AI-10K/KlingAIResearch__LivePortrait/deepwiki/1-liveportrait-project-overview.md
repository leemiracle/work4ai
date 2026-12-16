<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 1 LivePortrait Project Overview · fetched 2026-11-19 -->

# LivePortrait Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the LivePortrait repository, summarizing its core purpose, key capabilities, and primary system components. It is intended to orient developers and users to the project's architecture and functionality.

For detailed setup instructions, see [Installation and Setup](#1.1). For explanations of key terminology, see [Core Concepts and Terminology](#1.2). For information about command-line interfaces, see [Command-Line Interfaces](#2). For web-based interfaces, see [Gradio Web Interfaces](#3). For the internal animation pipeline, see [Core Animation Pipeline](#4). For configuration details, see [Configuration System](#5). For utility modules, see [Utility Modules](#6). For performance optimization strategies, see [Performance and Optimization](#7).

---

## What is LivePortrait?

LivePortrait is an efficient portrait animation system that generates realistic animated videos from static portrait images or videos using a driving video as motion guidance. The system supports both human and animal subjects, with specialized models and pipelines for each.

**Key capabilities:**

- **Portrait animation**: Generate animated videos from static images or video sources
- **Dual-mode support**: Separate optimized pipelines for human and animal subjects
- **Motion control**: Use driving videos or pre-computed motion templates to control animation
- **Advanced retargeting**: Selective control over eye and lip movements in human mode
- **Stitching**: Seamless blending of generated content with source backgrounds
- **Privacy-preserving templates**: Motion templates (`.pkl` files) allow animation without exposing driving video content
- **Multi-platform support**: Linux, Windows, and macOS (with Apple Silicon support)
- **Multiple interfaces**: Command-line tools and Gradio-based web UIs

**Adoption**: As of 2025, LivePortrait has been adopted by major video platforms including Kuaishou, Douyin, Jianying, and WeChat Channels, as well as numerous startups and creators.

Sources: [readme.md:1-76]()

---

## System Architecture Overview

The LivePortrait system is organized into several interconnected layers:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI_H["inference.py<br/>(Human CLI)"]
        CLI_A["inference_animals.py<br/>(Animal CLI)"]
        Gradio_H["app.py<br/>(Human Gradio)"]
        Gradio_A["app_animals.py<br/>(Animal Gradio)"]
        Windows["Windows Installer"]
    end

    subgraph "Configuration Layer"
        ArgConfig["ArgumentConfig<br/>(All CLI/UI params)"]
        InfConfig["InferenceConfig<br/>(Model & runtime)"]
        CropConfig["CropConfig<br/>(Face detection)"]
    end

    subgraph "Core Pipeline Layer"
        LP_H["LivePortraitPipeline<br/>(Human)"]
        LP_A["LivePortraitPipelineAnimal<br/>(Animal)"]
    end

    subgraph "Model & Processing Layer"
        Wrapper_H["LivePortraitWrapper<br/>(Human models)"]
        Wrapper_A["LivePortraitWrapperAnimal<br/>(Animal models)"]
        Cropper["Cropper<br/>(Face detection)"]
    end

    subgraph "External Dependencies"
        PyTorch["PyTorch"]
        ONNX["ONNX Runtime"]
        FFmpeg["FFmpeg"]
        XPose["X-Pose<br/>(Animal keypoints)"]
    end

    CLI_H --> ArgConfig
    CLI_A --> ArgConfig
    Gradio_H --> ArgConfig
    Gradio_A --> ArgConfig
    Windows --> Gradio_H
    Windows --> Gradio_A

    ArgConfig --> InfConfig
    ArgConfig --> CropConfig

    InfConfig --> Wrapper_H
    InfConfig --> Wrapper_A
    CropConfig --> Cropper

    LP_H --> Wrapper_H
    LP_H --> Cropper
    LP_A --> Wrapper_A
    LP_A --> Cropper

    CLI_H --> LP_H
    CLI_A --> LP_A
    Gradio_H --> LP_H
    Gradio_A --> LP_A

    Wrapper_H --> PyTorch
    Wrapper_H --> ONNX
    Wrapper_A --> PyTorch
    Wrapper_A --> ONNX

    LP_H --> FFmpeg
    LP_A --> FFmpeg
    Cropper --> XPose
```

**Diagram: LivePortrait System Architecture**

The system is organized into five layers:

1. **User Interfaces**: Entry points for users (CLI scripts and Gradio web apps)
2. **Configuration Layer**: Unified configuration objects that consolidate all parameters
3. **Core Pipeline Layer**: High-level orchestration classes that coordinate the animation process
4. **Model & Processing Layer**: Neural network wrappers and preprocessing utilities
5. **External Dependencies**: Third-party libraries for deep learning, video processing, and keypoint detection

Sources: [readme.md:74-250]()

---

## Dual-Mode Architecture: Humans vs. Animals

LivePortrait provides two distinct pipelines optimized for different subject types:

| Aspect | Humans Mode | Animals Mode |
|--------|------------|--------------|
| **Entry Points** | `inference.py`, `app.py` | `inference_animals.py`, `app_animals.py` |
| **Pipeline Class** | `LivePortraitPipeline` | `LivePortraitPipelineAnimal` |
| **Model Wrapper** | `LivePortraitWrapper` | `LivePortraitWrapperAnimal` |
| **Keypoint Detection** | InsightFace (face landmarks) | X-Pose (general animal keypoints) |
| **Stitching Support** | Yes | No (disabled by default) |
| **Retargeting (eyes/lips)** | Yes | No |
| **Platforms** | Linux, Windows, macOS | Linux, Windows only |
| **GPU Requirement** | Optional (CPU supported) | Required (NVIDIA GPU) |
| **Training Data** | Human faces | ~230K frames of cats and dogs |

**Key Difference**: The animal mode does not include trained stitching and retargeting modules due to technical constraints. Users are recommended to disable stitching with the `--no_flag_stitching` flag when running animal mode.

Sources: [readme.md:74-250](), [assets/docs/changelog/2024-08-02.md:18-48]()

---

## Data Flow: From Input to Output

The animation process follows a consistent pipeline regardless of mode:

```mermaid
graph LR
    subgraph "Input"
        SrcImg["Source Image/Video"]
        DrvVid["Driving Video<br/>or Motion Template"]
    end

    subgraph "Preprocessing"
        CropSrc["Cropper.crop_source_image<br/>or crop_source_video"]
        CropDrv["Cropper.crop_driving_video"]
        GenTemplate["Generate Motion Template<br/>if needed"]
    end

    subgraph "Feature Extraction"
        ExtractApp["LivePortraitWrapper<br/>.extract_feature_3d<br/>(Appearance)"]
        ExtractMot["LivePortraitWrapper<br/>.get_kp_info<br/>(Motion/Keypoints)"]
    end

    subgraph "Transformation & Control"
        TransformKP["LivePortraitWrapper<br/>.transform_keypoint<br/>(Pose/Exp/Scale)"]
        RetargetEye["LivePortraitWrapper<br/>.retarget_eye<br/>(Human only)"]
        RetargetLip["LivePortraitWrapper<br/>.retarget_lip<br/>(Human only)"]
        Stitch["LivePortraitWrapper<br/>.stitching<br/>(Human only)"]
    end

    subgraph "Generation"
        WarpDecode["LivePortraitWrapper<br/>.warp_decode<br/>(Warping & Synthesis)"]
    end

    subgraph "Postprocessing"
        ParseOut["LivePortraitWrapper<br/>.parse_output"]
        PasteBack["paste_back<br/>(Restore background)"]
        Concat["concat_frames<br/>(Video assembly)"]
        Video["images2video<br/>(MP4 encoding)"]
        Audio["add_audio_to_video"]
    end

    subgraph "Output"
        Final["Animated Video/Image"]
    end

    SrcImg --> CropSrc
    DrvVid --> CropDrv
    CropDrv --> GenTemplate

    CropSrc --> ExtractApp
    CropDrv --> ExtractMot
    GenTemplate --> ExtractMot

    ExtractApp --> WarpDecode
    ExtractMot --> TransformKP
    TransformKP --> RetargetEye
    RetargetEye --> RetargetLip
    RetargetLip --> Stitch
    Stitch --> WarpDecode

    WarpDecode --> ParseOut
    ParseOut --> PasteBack
    PasteBack --> Concat
    PasteBack --> Video
    Video --> Audio
    Audio --> Final
    Concat --> Final
```

**Diagram: Animation Data Flow (Human Mode)**

The pipeline processes source and driving inputs through several stages:

1. **Preprocessing**: Crop faces and detect landmarks
2. **Feature Extraction**: Extract appearance features and motion keypoints
3. **Transformation & Control**: Transform keypoints and optionally apply retargeting
4. **Generation**: Synthesize animated frames using warping and decoding
5. **Postprocessing**: Restore backgrounds, assemble video, and merge audio

Sources: [readme.md:150-220]()

---

## Key Components and Their Roles

### Configuration System

All user inputs (CLI arguments or Gradio UI selections) are consolidated into a unified configuration hierarchy:

- **`ArgumentConfig`**: Master configuration object containing all CLI/UI parameters
- **`InferenceConfig`**: Subset of `ArgumentConfig` containing model checkpoints, runtime flags (half-precision, `torch.compile`), and animation control parameters
- **`CropConfig`**: Subset of `ArgumentConfig` containing face detection thresholds, scaling factors, and positional adjustments

The `ArgumentConfig` is parsed using the `tyro` library (for CLI) or Gradio's UI components, then specialized configurations are extracted using `partial_fields` utility functions.

For detailed information, see [Configuration System](#5).

### Core Pipeline Classes

- **`LivePortraitPipeline`** (human mode): Orchestrates the complete animation workflow, managing input preprocessing, model inference, and output assembly
- **`LivePortraitPipelineAnimal`** (animal mode): Specialized variant with simplified feature set (no stitching/retargeting)

Both classes expose an `execute()` method that accepts `ArgumentConfig` and produces animated output.

For detailed information, see [Core Animation Pipeline](#4).

### Model Wrapper Classes

- **`LivePortraitWrapper`** (human mode): Manages loading and inference of core neural network modules:
  - Feature extractor (appearance encoding)
  - Motion extractor (keypoint detection)
  - Generator (frame synthesis)
  - Warping module (motion application)
  - Stitching module (background blending)
  - Retargeting modules (eye and lip control)

- **`LivePortraitWrapperAnimal`** (animal mode): Simplified variant without stitching and retargeting modules

For detailed information, see [Core Animation Pipeline](#4).

### Preprocessing: Cropper

The `Cropper` class handles face detection and landmark extraction:

- Uses InsightFace for human face detection
- Uses X-Pose for animal keypoint detection
- Provides methods: `crop_source_image()`, `crop_source_video()`, `crop_driving_video()`
- Configurable via `CropConfig` (detection thresholds, scaling, offsets)

For detailed information, see [Utility Modules](#6).

### Utility Modules

- **Video Processing** (`src/utils/video.py`): Frame-to-video conversion, audio merging, FPS handling
- **Cropping** (`src/utils/cropper.py`): Face detection and landmark extraction
- **Animal Landmarks** (`src/utils/animal_landmark_runner.py`): X-Pose integration for animal keypoint detection

For detailed information, see [Utility Modules](#6).

Sources: [readme.md:74-250]()

---

## User Interfaces

### Command-Line Interfaces

**Human mode:**
```bash
python inference.py -s <source_image_or_video> -d <driving_video_or_template>
```

**Animal mode:**
```bash
python inference_animals.py -s <source_image> -d <driving_video_or_template> --no_flag_stitching
```

For detailed CLI documentation, see [Command-Line Interfaces](#2).

### Gradio Web Interfaces

**Human mode:**
```bash
python app.py [--server_port 7860] [--flag_do_torch_compile]
```

**Animal mode:**
```bash
python app_animals.py [--server_port 7860]
```

For detailed Gradio documentation, see [Gradio Web Interfaces](#3).

### Windows Installer

A one-click installer is available for Windows users, bundling both human and animal modes with all dependencies pre-configured.

Sources: [readme.md:150-250]()

---

## Key Features and Capabilities

### Motion Templates

Motion templates (`.pkl` files) are pre-computed motion representations extracted from driving videos. They enable:

- **Privacy protection**: Share animations without exposing driving video content
- **Accelerated inference**: Reuse motion templates across multiple source images
- **Offline animation**: Generate animations without access to original driving videos

Motion templates are automatically generated during inference and can be reused by specifying them as the driving input.

### Retargeting and Control

**Human mode only:**

- **Eye retargeting**: Selective control over eye openness and gaze direction
- **Lip retargeting**: Selective control over mouth shape and openness
- **Pose editing**: Adjust head pose in source portraits
- **Expression control**: Modulate facial expressions

### Stitching

**Human mode only:**

Stitching seamlessly blends generated facial regions with the source background, preserving natural appearance and reducing artifacts. Can be disabled with `--no_flag_stitching`.

### Driving Options

**Human mode:**

- **Expression-friendly** (default): Reduces head wobbling but less effective with large head poses
- **Pose-friendly**: Prioritizes pose accuracy, equivalent to previous versions

### Acceleration Options

- **Half-precision inference**: Reduces memory usage and increases speed
- **`torch.compile`**: PyTorch graph compilation for 20-30% speedup (Linux/Windows only, first run ~1 minute)
- **Motion templates**: Reuse pre-computed motion for faster inference

Sources: [readme.md:150-250](), [assets/docs/changelog/2024-08-02.md:49-76]()

---

## Platform and Hardware Support

| Platform | CPU | GPU | Notes |
|----------|-----|-----|-------|
| **Linux** | ✓ | ✓ (NVIDIA) | Full support for both modes |
| **Windows** | ✓ | ✓ (NVIDIA) | Full support for both modes; CUDA 11.8 recommended |
| **macOS (Intel)** | ✓ | ✗ | Human mode only; ~20x slower than RTX 4090 |
| **macOS (Apple Silicon)** | ✓ | ✓ (MPS) | Human mode only; ~20x slower than RTX 4090 |

**Animal mode** is only tested and supported on Linux and Windows with NVIDIA GPUs.

Sources: [readme.md:74-130]()

---

## Project Metadata

- **License**: MIT (with restrictions on InsightFace models for commercial use)
- **Authors**: Jianzhu Guo, Dingyun Zhang, Xiaoqiang Liu, Zhizhou Zhong, Yuan Zhang, Pengfei Wan, Di Zhang
- **Affiliation**: Kuaishou Technology, University of Science and Technology of China, Fudan University
- **Paper**: [LivePortrait: Efficient Portrait Animation with Stitching and Retargeting Control](https://arxiv.org/pdf/2407.03168)
- **Project Homepage**: https://liveportrait.github.io
- **Repository**: https://github.com/KlingTeam/LivePortrait

Sources: [readme.md:1-76](), [LICENSE]()

---

## Next Steps

- To set up the environment and download models, see [Installation and Setup](#1.1)
- To understand key terminology, see [Core Concepts and Terminology](#1.2)
- To use the command-line tools, see [Command-Line Interfaces](#2)
- To use the web interface, see [Gradio Web Interfaces](#3)
- To understand the internal pipeline, see [Core Animation Pipeline](#4)
- To learn about configuration options, see [Configuration System](#5)
- To understand utility modules, see [Utility Modules](#6)
- To learn about performance optimization, see [Performance and Optimization](#7)

---

